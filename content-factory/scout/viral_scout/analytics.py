"""Learn from OUR posts. Input is a CSV we assemble from each platform's export + the factory's production manifest
(hook_type, style, topic come from the manifest — that join is what makes the analysis actionable).

Required columns : account, platform, title, views
Useful columns   : post_id, published_at, hook_type, topic, style, length_s, avg_view_pct, hold_3s_pct,
                   likes, comments, shares, saves, follows
Rules of thumb it encodes: judge a *group* only with n>=3 posts; compare to our own average, not to other creators.
"""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

GROUP_FIELDS = ["hook_type", "style", "topic", "account", "length_bucket"]
MIN_N = 3


def _f(v, default=None):
    try:
        return float(str(v).replace(",", "").replace("%", "")) if v not in (None, "") else default
    except ValueError:
        return default


def load(path: str | Path) -> list[dict]:
    with Path(path).open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        length = _f(r.get("length_s"))
        r["length_bucket"] = "" if length is None else ("<=20s" if length <= 20 else "21-35s" if length <= 35 else "36-50s" if length <= 50 else "51s+")
        for k in ("views", "likes", "comments", "shares", "saves", "follows", "avg_view_pct", "hold_3s_pct"):
            r[k] = _f(r.get(k))
    return rows


def _mean(vals):
    vals = [v for v in vals if v is not None]
    return statistics.fmean(vals) if vals else None


def _per_k(rows, field):
    num = sum(r[field] or 0 for r in rows)
    den = sum(r["views"] or 0 for r in rows)
    return 1000 * num / den if den else None


def summarize(rows: list[dict]) -> dict:
    return {
        "posts": len(rows),
        "median_views": statistics.median([r["views"] or 0 for r in rows]) if rows else 0,
        "avg_view_pct": _mean([r["avg_view_pct"] for r in rows]),
        "hold_3s_pct": _mean([r["hold_3s_pct"] for r in rows]),
        "shares_per_1k": _per_k(rows, "shares"),
        "saves_per_1k": _per_k(rows, "saves"),
        "follows_per_1k": _per_k(rows, "follows"),
    }


def by_group(rows: list[dict], field: str) -> list[dict]:
    groups = defaultdict(list)
    for r in rows:
        if r.get(field):
            groups[r[field]].append(r)
    out = [{"group": g, **summarize(rs)} for g, rs in groups.items()]
    out.sort(key=lambda d: (d["median_views"], d["posts"]), reverse=True)
    return out


def insights(rows: list[dict]) -> list[str]:
    """Plain-English findings. Conservative on purpose: small samples produce no verdicts."""
    base = summarize(rows)
    notes: list[str] = []
    for field in GROUP_FIELDS:
        for g in by_group(rows, field):
            if g["posts"] < MIN_N:
                continue
            for metric, label in (("avg_view_pct", "average % viewed"), ("hold_3s_pct", "3-second hold"), ("follows_per_1k", "follows per 1k views")):
                b, v = base[metric], g[metric]
                if b and v and abs(v - b) / b >= 0.15:
                    direction = "above" if v > b else "below"
                    notes.append(f"{field}={g['group']} (n={g['posts']}): {label} {v:.1f} is {abs(v-b)/b*100:.0f}% {direction} our average {b:.1f}")
    if not notes:
        notes.append(f"No group has >= {MIN_N} posts and a >=15% gap yet — keep tagging every post with hook_type/style/topic and revisit.")
    return notes


def flagged(rows: list[dict], n: int = 3) -> tuple[list[dict], list[dict]]:
    ranked = sorted([r for r in rows if r["views"] is not None], key=lambda r: r["views"], reverse=True)
    return ranked[:n], ranked[-n:][::-1] if len(ranked) > n else []


def report_md(rows: list[dict]) -> str:
    s = summarize(rows)
    top, bottom = flagged(rows)
    fmt = lambda v, p=1: "–" if v is None else f"{v:,.{p}f}"
    lines = ["# Content analytics report", "",
             f"**Posts:** {s['posts']} · **Median views:** {s['median_views']:,.0f} · **Avg % viewed:** {fmt(s['avg_view_pct'])} · "
             f"**3s hold:** {fmt(s['hold_3s_pct'])} · **Shares/1k:** {fmt(s['shares_per_1k'])} · **Follows/1k:** {fmt(s['follows_per_1k'])}", "",
             "## What the data says", ""]
    lines += [f"- {i}" for i in insights(rows)]
    for field in GROUP_FIELDS:
        gs = by_group(rows, field)
        if len(gs) < 2:
            continue
        lines += ["", f"## By {field}", "", "| group | n | median views | avg % viewed | 3s hold | shares/1k | follows/1k |", "|---|---|---|---|---|---|---|"]
        for g in gs:
            lines.append(f"| {g['group']} | {g['posts']} | {g['median_views']:,.0f} | {fmt(g['avg_view_pct'])} | {fmt(g['hold_3s_pct'])} | {fmt(g['shares_per_1k'])} | {fmt(g['follows_per_1k'])} |")
    lines += ["", "## Top posts (study the hook + first 3 seconds)", ""] + [f"- {r['views']:,.0f} views — {r['title']} ({r.get('account','')}/{r.get('platform','')})" for r in top]
    if bottom:
        lines += ["", "## Bottom posts (do not repeat; check the first frame)", ""] + [f"- {r['views']:,.0f} views — {r['title']}" for r in bottom]
    return "\n".join(lines) + "\n"
