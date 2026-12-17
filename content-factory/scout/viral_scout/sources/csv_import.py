"""Bridge for *any* other scraper (including the one we already have): drop its CSV/JSON export in and rank it."""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from ..models import Post

ALIASES = {
    "platform": ["platform", "network", "site"],
    "url": ["url", "link", "video_url", "webVideoUrl"],
    "id": ["id", "video_id", "post_id", "shortCode"],
    "author": ["author", "username", "channel", "creator", "owner", "account"],
    "title": ["title", "caption", "text", "description", "desc", "hook"],
    "published_at": ["published_at", "published", "date", "created", "createTimeISO", "timestamp", "posted_at"],
    "views": ["views", "plays", "play_count", "playCount", "view_count", "videoPlayCount"],
    "likes": ["likes", "like_count", "diggCount", "likesCount"],
    "comments": ["comments", "comment_count", "commentCount", "commentsCount"],
    "shares": ["shares", "share_count", "shareCount"],
    "saves": ["saves", "collectCount", "bookmarks"],
    "duration_s": ["duration_s", "duration", "length_s", "length"],
    "author_followers": ["followers", "author_followers", "fans", "subscribers"],
    "author_median_views": ["author_median_views", "median_views", "baseline"],
}


def _get(row: dict, field: str):
    low = {k.lower(): v for k, v in row.items()}
    for a in ALIASES[field]:
        v = low.get(a.lower())
        if v not in (None, ""):
            return v
    return None


def _num(v, default=0):
    if v in (None, ""):
        return default
    s = str(v).strip().lower().replace(",", "")
    mult = 1
    if s.endswith("k"):
        mult, s = 1_000, s[:-1]
    elif s.endswith("m"):
        mult, s = 1_000_000, s[:-1]
    try:
        return int(float(s) * mult)
    except ValueError:
        return default


def _when(v) -> datetime:
    if v is None:
        return datetime.now(timezone.utc)
    s = str(v).strip()
    if s.replace(".", "", 1).isdigit():
        n = float(s)
        return datetime.fromtimestamp(n / 1000 if n > 1e11 else n, tz=timezone.utc)
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def row_to_post(row: dict, default_platform: str = "unknown", pillar: str = "") -> Post:
    dur = _get(row, "duration_s")
    med = _get(row, "author_median_views")
    fol = _get(row, "author_followers")
    url = _get(row, "url") or ""
    return Post(
        platform=(_get(row, "platform") or default_platform).lower(), id=str(_get(row, "id") or url), url=url,
        author=str(_get(row, "author") or ""), title=str(_get(row, "title") or ""), published_at=_when(_get(row, "published_at")),
        views=_num(_get(row, "views")), likes=_num(_get(row, "likes")), comments=_num(_get(row, "comments")),
        shares=_num(_get(row, "shares")), saves=_num(_get(row, "saves")), duration_s=float(_num(dur)) if dur else None,
        author_followers=_num(fol) or None, author_median_views=float(_num(med)) or None, pillar=pillar, source="import",
    )


def load(path: str | Path, default_platform: str = "unknown", pillar: str = "") -> list[Post]:
    p = Path(path)
    if p.suffix.lower() == ".json":
        data = json.loads(p.read_text())
        rows = data if isinstance(data, list) else data.get("items", [])
    else:
        with p.open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    return [row_to_post(r, default_platform, pillar) for r in rows]
