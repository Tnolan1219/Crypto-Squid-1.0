# Content Factory

Short-form (9:16) finance, real-estate, investing and private-equity explainers for two accounts, built by Claude
from research → script → storyboard → animation → voiceover → QA, with a scout + analytics loop that decides what to make next.

> This folder is independent of the Crypto Squid trading bot (no `src/`, `core/`, `.env` or Layer 1–3 files are touched).
> It lives here only because this is the repo the session was attached to — it can move to its own repo unchanged.

| Doc / tool | What it is |
|---|---|
| [`PLAN.md`](PLAN.md) | The system: accounts, pipeline, human gates, cadence, KPIs, build phases, open questions |
| [`STYLES.md`](STYLES.md) | Visual style library (Kurzgesagt-flat default + blueprint / pixel / papercut) and the 9:16 safe-zone rules |
| [`scout/`](scout/README.md) | `viral_scout`: find outlier videos, rank them, write research briefs, analyse our own results |
| [`storyboards/lbo-short/`](storyboards/lbo-short/storyboard.md) | First worked example: script + 6 still frames + a 4-style comparison |
| [`third_party/`](third_party) | Licences + provenance for the two vendored skill sets |
| `../.claude/skills/` | `shorts-factory` + `viral-scout` (new) · `explainer-studio`, `explainer-assets`, `gsap-explainer`, `retention-pass` (BusyBee3333, MIT) · `video-skill` (PromptMetrics, MIT) |

## Status (2026-12-17)

Planning + integration only, as requested. **Not built yet:** the vertical GSAP scaffold, any animation, voiceover, or render.
**Verified:** scout logic (13 offline tests) and all six stills. **Not verified:** any live API call (no keys, and TikTok/Reddit/Apify hosts are blocked in the cloud sandbox).
