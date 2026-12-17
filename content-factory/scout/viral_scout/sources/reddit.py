"""Reddit as a *demand* source: what are people asking / arguing about? (No views exposed, so reach = upvotes.)

Uses the public JSON listing. Reddit rate-limits anonymous clients hard; for anything regular register an app
and pass an OAuth bearer in REDDIT_TOKEN (then the oauth.reddit.com host is used).
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from ..http import get_json
from ..models import Post


def child_to_post(child: dict, pillar: str = "") -> Post:
    d = child["data"]
    return Post(
        platform="reddit", id=d["id"], url=f"https://www.reddit.com{d.get('permalink', '')}", author=d.get("author", ""),
        title=d.get("title", ""), text=(d.get("selftext") or "")[:500],
        published_at=datetime.fromtimestamp(d["created_utc"], tz=timezone.utc), likes=int(d.get("score", 0)),
        comments=int(d.get("num_comments", 0)), shares=int(d.get("num_crossposts", 0)), pillar=pillar,
        source=f"r/{d.get('subreddit', '')}", extra={"subreddit": d.get("subreddit")},
    )


class RedditSource:
    def __init__(self, token: str | None = None):
        self.token = token or os.environ.get("REDDIT_TOKEN", "")

    def fetch(self, subreddit: str, limit: int = 50, window: str = "week", pillar: str = "") -> list[Post]:
        host = "oauth.reddit.com" if self.token else "www.reddit.com"
        headers = {"Authorization": f"bearer {self.token}"} if self.token else None
        data = get_json(f"https://{host}/r/{subreddit}/top.json", {"t": window, "limit": min(limit, 100)}, headers)
        return [child_to_post(c, pillar) for c in data.get("data", {}).get("children", []) if c.get("kind") == "t3"]
