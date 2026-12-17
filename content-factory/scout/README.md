# viral_scout

Stdlib-only Python 3.11+. No installs. Run from this folder.

```bash
python3 -m unittest discover -s tests            # 13 offline tests
python3 -m viral_scout rank tests/fixtures/sample_scrape_SYNTHETIC.csv --pillar private-equity
python3 -m viral_scout brief tests/fixtures/sample_scrape_SYNTHETIC.csv --topic "How PE buys with debt" --account explainer --pillar private-equity
python3 -m viral_scout analytics tests/fixtures/sample_own_posts_SYNTHETIC.csv
python3 -m viral_scout scan --pillar real-estate --sources youtube reddit      # live; needs keys
```
**Everything under `tests/fixtures/*SYNTHETIC*` is invented test data.** Its "results" (e.g. kurzgesagt beats blueprint) mean nothing.

## Sources
| Source | Gives | Needs | Status |
|---|---|---|---|
| YouTube Data API v3 | Shorts <=180 s: views, likes, comments, channel subs + channel median (baseline) | `YOUTUBE_API_KEY`. ~160 quota units per query, 10k/day free | Parser tested on canned payload; **no live call made** |
| Reddit JSON | what people ask/argue about (reach = upvotes) | none for light use; `REDDIT_TOKEN` for regular use | Parser tested; **no live call made** (host blocked in sandbox) |
| Apify actors (TikTok, Instagram) | views/likes/shares/duration | `APIFY_TOKEN` + actor ids in `config/niches.json` | Mappers tested on guessed field names; **verify on first real run** |
| CSV/JSON import | anything another scraper exported | nothing | Tested. The bridge for the scraper Thomas already has |

## How ranking works (`scoring.py`)
`score = 100 * (0.40*pct(outlier) + 0.30*pct(velocity) + 0.15*pct(engagement) + 0.15*niche_fit)`, percentiles within each platform.
`outlier = reach / author's own median reach` (falls back to the batch median, and says so in the reasons). Dedupes by URL, drops >180 s,
tags hook patterns (question, number_list, money_figure, contrarian, how_it_works, versus, reveal, story_i).

## Own-post analytics CSV (`analytics`)
Required: `account, platform, title, views`. Useful: `published_at, hook_type, topic, style, length_s, avg_view_pct, hold_3s_pct, likes, comments, shares, saves, follows`.
Groups need n>=3 and a >=15 % gap vs our own average before it says anything.

## Not done
No scheduler, no database, no transcript/hook-text extraction from video audio, no comment mining. Add when a real scan proves the need.
