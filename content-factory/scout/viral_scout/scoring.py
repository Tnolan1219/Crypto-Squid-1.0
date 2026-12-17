"""Ranking. Pure functions, no network. The point is to surface *outliers*, not just big accounts.

score = 100 * (0.40*pct(outlier) + 0.30*pct(velocity) + 0.15*pct(engagement) + 0.15*niche_fit)
  outlier    reach / the author's own median reach  (a 40k-follower account doing 900k is the signal)
  velocity   reach per hour since publish           (what is working *now*)
  engagement (likes + 2*comments + 3*shares + 2*saves) / reach
Percentiles are taken within each platform so TikTok views never get compared with Reddit upvotes.
"""
from __future__ import annotations

import math
import re
import statistics
from collections import defaultdict
from datetime import datetime, timezone

from .models import Post, Scored

W_OUTLIER, W_VELOCITY, W_ENGAGEMENT, W_NICHE = 0.40, 0.30, 0.15, 0.15

HOOK_PATTERNS: dict[str, re.Pattern[str]] = {
    "question": re.compile(r"\?|^(how|why|what|who|can|does|is|are|should)\b", re.I),
    "number_list": re.compile(r"\b(\d+|one|two|three|four|five|seven|ten)\s+(ways?|things?|reasons?|rules?|mistakes?|steps?|tips?|signs?|secrets?)\b", re.I),
    "money_figure": re.compile(r"[$€£]\s?\d|\b\d+(\.\d+)?\s?(k|m|mm|bn|b|million|billion|%)\b", re.I),
    "contrarian": re.compile(r"\b(stop|never|wrong|myth|lie|don'?t|nobody|scam|trap|mistake|overrated)\b", re.I),
    "how_it_works": re.compile(r"\bhow\b.*\b(works?|make[s]?|buy[s]?|build[s]?|get[s]?|pay[s]?)\b|\bexplained\b|\bin \d+ (seconds|minutes)\b", re.I),
    "versus": re.compile(r"\bvs\.?\b|\bversus\b|\binstead of\b|\bor\b.*\?", re.I),
    "reveal": re.compile(r"\b(secret|truth|really|actually|they don'?t (want|tell)|hidden|behind)\b", re.I),
    "story_i": re.compile(r"^(i|we|my)\b|\bhow i\b", re.I),
}


def classify_hook(text: str) -> list[str]:
    return [name for name, pat in HOOK_PATTERNS.items() if pat.search(text.strip())]


def age_hours(post: Post, now: datetime) -> float:
    return max((now - post.published_at).total_seconds() / 3600.0, 1.0)


def velocity(post: Post, now: datetime) -> float:
    return post.reach() / age_hours(post, now)


def outlier(post: Post, fallback_baseline: float | None = None) -> float | None:
    base = post.author_median_views or fallback_baseline
    if not base:
        return None
    return post.reach() / base


def engagement(post: Post) -> float:
    r = post.reach()
    if r <= 0:
        return 0.0
    return (post.likes + 2 * post.comments + 3 * post.shares + 2 * post.saves) / r


def niche_fit(post: Post, keywords: list[str]) -> float:
    if not keywords:
        return 1.0
    hay = f"{post.title} {post.text} {' '.join(post.tags)}".lower()
    hits = sum(1 for k in keywords if k.lower() in hay)
    return min(1.0, hits / 2.0)  # two keyword hits = full fit


def _pct(values: list[float]) -> list[float]:
    n = len(values)
    if n == 1:
        return [1.0]
    order = sorted(values)
    return [sum(1 for o in order if o <= v) / n for v in values]


def rank(
    posts: list[Post],
    keywords: list[str] | None = None,
    now: datetime | None = None,
    max_duration_s: float | None = 180.0,
    min_reach: int = 0,
) -> list[Scored]:
    now = now or datetime.now(timezone.utc)
    keywords = keywords or []
    seen: set[str] = set()
    pool: list[Post] = []
    for p in posts:
        key = p.url or f"{p.platform}:{p.id}"
        if key in seen:
            continue
        seen.add(key)
        if max_duration_s and p.duration_s and p.duration_s > max_duration_s:
            continue
        if p.reach() < min_reach:
            continue
        pool.append(p)

    by_platform: dict[str, list[Post]] = defaultdict(list)
    for p in pool:
        by_platform[p.platform].append(p)

    out: list[Scored] = []
    for plat, group in by_platform.items():
        reaches = [p.reach() for p in group if p.reach() > 0]
        fallback = statistics.median(reaches) if reaches else None
        vel = [velocity(p, now) for p in group]
        eng = [engagement(p) for p in group]
        outl = [outlier(p, fallback) for p in group]
        outl_log = [math.log(o) if o and o > 0 else -math.inf for o in outl]
        finite = [o for o in outl_log if o != -math.inf]
        floor = (min(finite) - 1.0) if finite else 0.0
        p_out = _pct([floor if o == -math.inf else o for o in outl_log])
        p_vel, p_eng = _pct(vel), _pct(eng)
        for i, p in enumerate(group):
            nf = niche_fit(p, keywords)
            score = 100 * (W_OUTLIER * p_out[i] + W_VELOCITY * p_vel[i] + W_ENGAGEMENT * p_eng[i] + W_NICHE * nf)
            reasons = []
            if outl[i]:
                label = "its author's median" if p.author_median_views else f"the {plat} batch median"
                reasons.append(f"{outl[i]:.1f}x {label}")
            reasons.append(f"{vel[i]:,.0f} reach/hr")
            reasons.append(f"{eng[i]*100:.1f}% weighted engagement")
            if nf >= 1.0:
                reasons.append("strong niche fit")
            out.append(Scored(p, score, vel[i], outl[i], eng[i], nf, classify_hook(p.title or p.text), reasons))
    out.sort(key=lambda s: s.score, reverse=True)
    return out


def hook_summary(scored: list[Scored], top_n: int = 20) -> list[tuple[str, int]]:
    counts: dict[str, int] = defaultdict(int)
    for s in scored[:top_n]:
        for h in s.hooks:
            counts[h] += 1
    return sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
