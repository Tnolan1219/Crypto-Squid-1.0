---
name: viral-scout
description: 'Find short-form videos and topics that are outperforming in finance, real estate, investing and private equity (TikTok, Reels, YouTube Shorts, Reddit), rank them by outlier score, write the research brief and script skeleton, and analyse our own post analytics. Use when asked what is going viral, for topic research, a content brief, or a weekly performance review.'
user-invocable: true
---

# Viral scout — research in, decisions out

Code: `content-factory/scout/` (stdlib Python, run from that folder as `python3 -m viral_scout ...`). Docs: `scout/README.md`.
Topics live only in `scout/config/niches.json` (pillars -> queries, keywords, subreddits, accounts).

## Workflow
1. **Get data** — pick the cheapest source that works:
   - `scan --pillar <p> --sources youtube reddit [tiktok instagram]` — live; needs `YOUTUBE_API_KEY` / `APIFY_TOKEN` (+ actor ids in config). Missing keys skip that source with a warning; they never crash the scan.
   - `rank <export.csv|json> --platform tiktok --pillar <p>` — any other scraper's export, including the one Thomas already has (columns are aliased: plays/playCount/views, caption/text/title, ...). Prefer this when live access is unavailable.
2. **Read the ranking critically.** Score = outlier vs the author's own median (40 %) + velocity (30 %) + engagement (15 %) + niche fit (15 %).
   A 40k-follower account at 50x its median beats a 2M-follower account at 1x. Treat any row without `outlier_x` as weaker evidence.
3. **Brief** — `brief <export> --topic "..." --account explainer|thomas-nolan-finance --pillar <p> --out content-factory/videos/<date>-<slug>/brief.md`.
   Then *you* fill §3 (angle), propose 3 hook options in the winning patterns, and list §4 facts with primary sources. Stop at **G1**.
4. **Script** — hand the approved brief to `shorts-factory` / `video-skill`. Scripts must be original; reuse the *structure and demand*, never the words.
5. **Analytics** — `analytics <our-posts.csv> --out reports/content-<week>.md`. The CSV is each platform's export joined with `manifest.json`
   (`hook_type, topic, style, length_s`). Report only what the tool's n>=3 / 15 % rule supports; say "not enough data" otherwise.

## Honesty rules
- Never describe a number as live data when it came from a fixture. Files named `*_SYNTHETIC*` are tests only.
- Never claim a source worked if it was skipped or errored — surface the `!` warnings from the scan.
- Apify field names drift: on a new actor, run once with a small limit, inspect the raw items, then trust the mapping.
- Scraping TikTok/Instagram sits in a terms-of-service grey zone; use public metrics only, no logins, no personal data, and ask Thomas before adding a provider.
- Reddit gives *demand* (questions, arguments), not video performance: use it to find angles, not to benchmark.
