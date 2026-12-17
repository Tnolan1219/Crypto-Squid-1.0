"""TikTok / Instagram Reels via Apify actors (needs APIFY_TOKEN). Public data only.

TikTok and Instagram have no usable public search API, so a hosted scraper is the pragmatic route. Actor ids and
their input schemas change; they live in config/niches.json, not here. The mappers below accept several common field
spellings — VERIFY against one real run's output before trusting a new actor (run with --raw to dump it).
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from ..http import get_json
from ..models import Post


def pick(d: dict, *paths: str, default: Any = None) -> Any:
    for path in paths:
        cur: Any = d
        for part in path.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                cur = None
                break
        if cur not in (None, ""):
            return cur
    return default


def _when(v: Any) -> datetime:
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, tz=timezone.utc)
    if isinstance(v, str):
        dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def tiktok_item(it: dict, pillar: str = "") -> Post:
    return Post(
        platform="tiktok", id=str(pick(it, "id", default="")), url=pick(it, "webVideoUrl", "url", default=""),
        author=pick(it, "authorMeta.name", "authorMeta.nickName", "author", default=""),
        title=pick(it, "text", "desc", default=""), published_at=_when(pick(it, "createTimeISO", "createTime")),
        views=int(pick(it, "playCount", "stats.playCount", default=0)), likes=int(pick(it, "diggCount", "stats.diggCount", default=0)),
        comments=int(pick(it, "commentCount", "stats.commentCount", default=0)), shares=int(pick(it, "shareCount", "stats.shareCount", default=0)),
        saves=int(pick(it, "collectCount", "stats.collectCount", default=0)), duration_s=pick(it, "videoMeta.duration", "video.duration"),
        author_followers=pick(it, "authorMeta.fans", "authorStats.followerCount"),
        tags=[h.get("name", h) if isinstance(h, dict) else h for h in (it.get("hashtags") or [])][:15], pillar=pillar, source="apify-tiktok",
    )


def instagram_item(it: dict, pillar: str = "") -> Post:
    return Post(
        platform="instagram", id=str(pick(it, "id", "shortCode", default="")), url=pick(it, "url", default=""),
        author=pick(it, "ownerUsername", "owner.username", default=""), title=pick(it, "caption", default="") or "",
        published_at=_when(pick(it, "timestamp", "takenAtTimestamp")),
        views=int(pick(it, "videoPlayCount", "videoViewCount", "playsCount", default=0)), likes=int(pick(it, "likesCount", default=0) or 0),
        comments=int(pick(it, "commentsCount", default=0) or 0), duration_s=pick(it, "videoDuration"),
        author_followers=pick(it, "ownerFollowersCount"), tags=list(it.get("hashtags") or [])[:15], pillar=pillar, source="apify-instagram",
    )


MAPPERS = {"tiktok": tiktok_item, "instagram": instagram_item}


class ApifySource:
    def __init__(self, token: str | None = None):
        self.token = token or os.environ.get("APIFY_TOKEN", "")
        if not self.token:
            raise RuntimeError("APIFY_TOKEN not set")

    def run(self, actor: str, actor_input: dict) -> list[dict]:
        """Run an actor synchronously and return its dataset items. `actor` looks like 'user/actor-name'."""
        url = f"https://api.apify.com/v2/acts/{actor.replace('/', '~')}/run-sync-get-dataset-items"
        return get_json(url, {"token": self.token}, method="POST", body=actor_input, timeout=300)

    def fetch(self, platform: str, actor: str, actor_input: dict, pillar: str = "", raw: bool = False):
        items = self.run(actor, actor_input)
        if raw:
            return items
        return [MAPPERS[platform](i, pillar) for i in items]
