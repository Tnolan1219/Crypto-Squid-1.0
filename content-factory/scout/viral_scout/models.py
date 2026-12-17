from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any


@dataclass
class Post:
    """One piece of public short-form content (or one Q&A topic, for Reddit-style sources)."""

    platform: str
    id: str
    url: str
    author: str
    title: str
    published_at: datetime
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    duration_s: float | None = None
    author_followers: int | None = None
    author_median_views: float | None = None  # baseline: what this author normally gets
    text: str = ""
    tags: list[str] = field(default_factory=list)
    pillar: str = ""
    source: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    def reach(self) -> int:
        """Views when the platform exposes them, otherwise upvotes/likes (Reddit has no views)."""
        return self.views if self.views else self.likes

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["published_at"] = self.published_at.astimezone(timezone.utc).isoformat()
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Post":
        d = dict(d)
        ts = d.get("published_at")
        if isinstance(ts, str):
            d["published_at"] = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if d["published_at"].tzinfo is None:
            d["published_at"] = d["published_at"].replace(tzinfo=timezone.utc)
        return cls(**d)


@dataclass
class Scored:
    post: Post
    score: float
    velocity: float  # reach per hour since publish
    outlier: float | None  # reach / author baseline
    engagement: float  # weighted interactions per view
    niche_fit: float  # 0..1
    hooks: list[str]
    reasons: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "score": round(self.score, 1),
            "velocity_per_hr": round(self.velocity, 1),
            "outlier_x": None if self.outlier is None else round(self.outlier, 2),
            "engagement": round(self.engagement, 4),
            "niche_fit": round(self.niche_fit, 2),
            "hooks": self.hooks,
            "reasons": self.reasons,
            **{k: v for k, v in self.post.to_dict().items() if k != "extra"},
        }
