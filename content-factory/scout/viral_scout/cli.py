from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import analytics, brief
from .models import Post
from .scoring import rank, hook_summary
from .sources import csv_import

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CFG = ROOT / "config" / "niches.json"


def _cfg(path: str | None) -> dict:
    return json.loads(Path(path or DEFAULT_CFG).read_text())


def _print(scored, n):
    for i, s in enumerate(scored[:n], 1):
        p = s.post
        print(f"{i:>2}. [{s.score:5.1f}] {p.platform:<9} {p.reach():>10,}  {p.title[:70]!r}\n      {'; '.join(s.reasons)}  {p.url}")


def _make(cls, errors, label):
    try:
        return cls()
    except RuntimeError as e:  # usually a missing API key: skip that source, keep the rest
        errors.append(f"{label} skipped: {e}")
        return None


def cmd_scan(a):
    cfg = _cfg(a.config)
    pillar = cfg["pillars"][a.pillar]
    posts: list[Post] = []
    errors: list[str] = []

    def attempt(label, fn):
        try:
            posts.extend(fn())
        except Exception as e:  # one dead source must not kill the scan
            errors.append(f"{label}: {e}")

    if "youtube" in a.sources:
        from .sources.youtube import YouTubeSource
        yt = _make(YouTubeSource, errors, "youtube")
        for q in (pillar["queries"] if yt else []):
            attempt(f"youtube '{q}'", lambda q=q: [setattr(p, "pillar", a.pillar) or p for p in yt.fetch(q, a.limit, a.days)])
    if "reddit" in a.sources:
        from .sources.reddit import RedditSource
        rd = RedditSource()
        for sub in pillar.get("subreddits", []):
            attempt(f"reddit r/{sub}", lambda sub=sub: rd.fetch(sub, a.limit, "week", a.pillar))
    if {"tiktok", "instagram"} & set(a.sources):
        from .sources.apify import ApifySource
        ap = _make(ApifySource, errors, "apify (tiktok/instagram)")
        for plat in (("tiktok", "instagram") if ap else ()):
            if plat in a.sources and plat in cfg["apify"]:
                spec = cfg["apify"][plat]
                for q in pillar["queries"]:
                    inp = json.loads(json.dumps(spec["input"]).replace('"{limit}"', str(a.limit)).replace("{query}", q))
                    attempt(f"apify {plat} '{q}'", lambda plat=plat, spec=spec, inp=inp: ap.fetch(plat, spec["actor"], inp, a.pillar))
    for e in errors:
        print(f"! {e}", file=sys.stderr)
    scored = rank(posts, pillar["keywords"])
    out = Path(a.out)
    if not posts:
        print("No posts collected (see warnings above). Nothing written.", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps([s.to_dict() for s in scored], indent=2))
    print(f"{len(posts)} posts -> {len(scored)} ranked -> {out}")
    _print(scored, a.top)
    return 0


def cmd_rank(a):
    cfg = _cfg(a.config)
    kw = cfg["pillars"][a.pillar]["keywords"] if a.pillar else []
    posts = csv_import.load(a.input, a.platform, a.pillar or "")
    scored = rank(posts, kw, min_reach=a.min_reach)
    if a.out:
        Path(a.out).write_text(json.dumps([s.to_dict() for s in scored], indent=2))
    _print(scored, a.top)
    print("\nhook patterns in top 20:", hook_summary(scored))


def cmd_brief(a):
    cfg = _cfg(a.config)
    kw = cfg["pillars"][a.pillar]["keywords"] if a.pillar else []
    scored = rank(csv_import.load(a.input, a.platform, a.pillar or ""), kw)
    md = brief.build(a.topic, a.account, scored, a.duration)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(md)
        print(f"wrote {a.out}")
    else:
        print(md)


def cmd_analytics(a):
    rows = analytics.load(a.input)
    md = analytics.report_md(rows)
    if a.out:
        Path(a.out).write_text(md)
        print(f"wrote {a.out}")
    else:
        print(md)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="viral_scout", description=__doc__)
    ap.add_argument("--config")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scan", help="pull live posts from APIs and rank them")
    s.add_argument("--pillar", required=True)
    s.add_argument("--sources", nargs="+", default=["youtube", "reddit"], choices=["youtube", "reddit", "tiktok", "instagram"])
    s.add_argument("--limit", type=int, default=25)
    s.add_argument("--days", type=int, default=14)
    s.add_argument("--top", type=int, default=15)
    s.add_argument("--out", default=str(ROOT.parent / "research" / f"scan-{datetime.now(timezone.utc):%Y%m%d}.json"))
    s.set_defaults(fn=cmd_scan)

    r = sub.add_parser("rank", help="rank a CSV/JSON export from any scraper")
    r.add_argument("input")
    r.add_argument("--platform", default="unknown")
    r.add_argument("--pillar")
    r.add_argument("--min-reach", type=int, default=0)
    r.add_argument("--top", type=int, default=15)
    r.add_argument("--out")
    r.set_defaults(fn=cmd_rank)

    b = sub.add_parser("brief", help="research brief + script skeleton from an export")
    b.add_argument("input")
    b.add_argument("--topic", required=True)
    b.add_argument("--account", required=True, choices=["thomas-nolan-finance", "explainer"])
    b.add_argument("--pillar")
    b.add_argument("--platform", default="unknown")
    b.add_argument("--duration", type=int, default=45)
    b.add_argument("--out")
    b.set_defaults(fn=cmd_brief)

    n = sub.add_parser("analytics", help="report on OUR posts (CSV)")
    n.add_argument("input")
    n.add_argument("--out")
    n.set_defaults(fn=cmd_analytics)

    a = ap.parse_args(argv)
    return a.fn(a) or 0
