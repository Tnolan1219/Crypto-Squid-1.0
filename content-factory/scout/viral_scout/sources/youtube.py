"""YouTube Shorts via the official Data API v3 (needs YOUTUBE_API_KEY).

Quota (default 10,000 units/day): search.list = 100, everything else = 1.
So one query + stats + baselines for ~30 channels ≈ 100 + 1 + 1 + 60 ≈ 160 units. Budget ~50 queries/day.
"""
from __future__ import annotations

import os
import re
import statistics
from datetime import datetime, timedelta, timezone

from ..http import get_json
from ..models import Post

API = "https://www.googleapis.com/youtube/v3"
_DUR = re.compile(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")


def parse_duration(iso: str) -> float:
    m = _DUR.fullmatch(iso or "")
    if not m:
        return 0.0
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def video_to_post(item: dict, channel: dict | None = None, baseline: float | None = None) -> Post:
    sn, st, cd = item["snippet"], item.get("statistics", {}), item.get("contentDetails", {})
    vid = item["id"]
    subs = int((channel or {}).get("statistics", {}).get("subscriberCount", 0) or 0) or None
    return Post(
        platform="youtube", id=vid, url=f"https://www.youtube.com/shorts/{vid}",
        author=sn.get("channelTitle", ""), title=sn.get("title", ""), text=sn.get("description", "")[:500],
        published_at=_ts(sn["publishedAt"]), views=int(st.get("viewCount", 0)), likes=int(st.get("likeCount", 0)),
        comments=int(st.get("commentCount", 0)), duration_s=parse_duration(cd.get("duration", "")),
        author_followers=subs, author_median_views=baseline, tags=sn.get("tags", [])[:15], source="youtube-api",
        extra={"channel_id": sn.get("channelId")},
    )


class YouTubeSource:
    def __init__(self, api_key: str | None = None, with_baselines: bool = True):
        self.key = api_key or os.environ.get("YOUTUBE_API_KEY", "")
        if not self.key:
            raise RuntimeError("YOUTUBE_API_KEY not set")
        self.with_baselines = with_baselines
        self._baseline_cache: dict[str, float | None] = {}

    def _get(self, path: str, **params):
        return get_json(f"{API}/{path}", {**params, "key": self.key})

    def fetch(self, query: str, limit: int = 25, since_days: int = 14, max_duration_s: float = 180) -> list[Post]:
        after = (datetime.now(timezone.utc) - timedelta(days=since_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        found = self._get("search", part="snippet", type="video", videoDuration="short", order="viewCount",
                          publishedAfter=after, q=query, maxResults=min(limit * 2, 50))
        ids = [i["id"]["videoId"] for i in found.get("items", [])]
        if not ids:
            return []
        vids = self._get("videos", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", [])
        vids = [v for v in vids if 0 < parse_duration(v["contentDetails"]["duration"]) <= max_duration_s][:limit]
        chans = {c["id"]: c for c in self._get(
            "channels", part="statistics,contentDetails",
            id=",".join({v["snippet"]["channelId"] for v in vids})).get("items", [])} if vids else {}
        posts = []
        for v in vids:
            ch = chans.get(v["snippet"]["channelId"])
            base = self._baseline(ch) if (self.with_baselines and ch) else None
            posts.append(video_to_post(v, ch, base))
        return posts

    def _baseline(self, channel: dict) -> float | None:
        cid = channel["id"]
        if cid in self._baseline_cache:
            return self._baseline_cache[cid]
        try:
            uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]
            items = self._get("playlistItems", part="contentDetails", playlistId=uploads, maxResults=20).get("items", [])
            ids = [i["contentDetails"]["videoId"] for i in items]
            stats = self._get("videos", part="statistics", id=",".join(ids)).get("items", []) if ids else []
            views = [int(s["statistics"].get("viewCount", 0)) for s in stats]
            base = statistics.median(views) if len(views) >= 5 else None
        except Exception:  # baseline is a nice-to-have; never fail the scan over it
            base = None
        self._baseline_cache[cid] = base
        return base
