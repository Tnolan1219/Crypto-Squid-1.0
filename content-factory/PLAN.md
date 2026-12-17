# Content Factory — system plan

Status: **plan + integration** (2026-12-17). Nothing here has been published, scheduled or rendered.

## 1. What we are building

A repeatable line that turns "what is already going viral in finance" into finished vertical explainers (Kurzgesagt-style
mechanics, 30-55 s) for TikTok, Instagram Reels and YouTube Shorts — and feeds our own results back into what we make next.

```
 SCOUT ──▶ ANGLE ──▶ SCRIPT ──▶ STORYBOARD ──▶ STILLS ──▶ BUILD ──▶ RETENTION ──▶ VO+CAPTIONS ──▶ RENDER ──▶ QA ──▶ PUBLISH ──▶ ANALYTICS
  │          ▲G1       ▲G2                     ▲G3                                                         ▲G4         ▲G5         │
  └──────────────────────────────────────────── learning loop (scout/analytics → next week's scout) ◀────────────────────────────────┘
```
`G1-G5` are the only places a human has to look. Everything else Claude does.

## 2. Two accounts, one pipeline

| | **Thomas Nolan Finance** | **Explainer account** (name TBD) |
|---|---|---|
| Role | The expert. Credibility + deal flow | The reach engine. Evergreen "how does X actually work" |
| Faces/voice | Thomas (on camera or his own voice) | Faceless: synthetic narrator + mascot |
| Pillars | PE & deal mechanics · real-estate underwriting · investing · finance careers · military personal finance | Same topics, framed as concept explainers, never personal opinion |
| Mix per week | 2 explainers (best of the explainer account, re-voiced/intro'd by Thomas) + 2-3 talking-head/deal breakdowns | 4 explainers |
| Style | Mostly `kurzgesagt`, some `blueprint` | All four styles, rotated for testing (see `STYLES.md`) |
| Guardrail | Opinion allowed, labelled as opinion; no individualised advice | Facts only; every number sourced or marked ILLUSTRATIVE |

**Why two accounts:** the explainer account can test styles, hooks and topics aggressively without diluting Thomas's brand;
winners get promoted. Both share one scout, one script template, one asset library and one analytics table (column `account`).

Existing system this must not collide with: `weekly-content-engine` (Sunday run: 3 NotebookLM infographics + 2 carousels for
Valentor Financial / Valentor RE / Personal Brand). **The factory is the video lane next to it.** They share one rule:
check `topic-history.md` before choosing a topic, and append to it after (otherwise we repeat ourselves across formats).

## 3. Stage by stage

| # | Stage | Owner | Tool / skill | Output | Done when |
|---|---|---|---|---|---|
| 0 | **Scout** | Claude | `viral-scout` → `viral_scout scan/rank` | ranked outliers, hook patterns | top refs are outliers (>=5x author baseline), not just big accounts |
| 1 | **Angle** | Claude → **G1 Thomas** | `viral_scout brief` | `brief.md` §3 filled | one-sentence promise + the single mechanism the visual shows |
| 2 | **Script** | Claude → **G2 Thomas** | `video-skill` Phase 1.5 with the Shorts rules below | `script.md` | 105-130 words/45 s; every fact has a source; numbers computed in Python, not recalled |
| 3 | Storyboard | Claude | `video-skill` Phase 2 + `story-frame` | `storyboard.md` | one visual change per beat; VO sync points marked |
| 4 | **Stills** | Claude → **G3 Thomas** | `shorts-factory` stills | 1080x1920 frames per scene | approved before any animation (cheap to change here, expensive later) |
| 5 | Assets | Claude | `explainer-assets` | prop/character library | silhouette test at thumbnail size passes; semantic colours respected |
| 6 | Build | Claude | `gsap-explainer` (vertical scaffold) | `build/<slug>.html` | plays untouched; every `ACTS` resets; 0 console errors |
| 7 | Retention | Claude | `retention-pass` (Shorts thresholds) | tightened timing | first beat <=0.3 s; change every <=2.5 s; peak rhymes with hook |
| 8 | VO + captions | Claude | `npx hyperframes tts` (Kokoro) + Whisper word times | `vo.wav`, `words.json` | each named object moves within +-0.4 s of its word |
| 9 | Render | Claude | HyperFrames (see §6 spike) + ffmpeg | `out/<slug>.mp4` 1080x1920 | loudnorm -14 LUFS; contact-sheet snapshot read |
| 10 | QA | Claude → **G4 Thomas** | overlap audit, safe-zone check, compliance gate | pass report | Thomas watches full video, sound on |
| 11 | **Publish** | **G5 Thomas approves** → Claude | Buffer (connected) | scheduled posts | nothing posts without explicit approval of that post |
| 12 | Analytics | Claude | `viral_scout analytics` | weekly report | decisions logged: keep / change / kill per style, hook, topic |

### Shorts rules that override the vendored long-form defaults
- **Length 30-55 s**, 6-9 scenes of 3-8 s. Word budget 2.5 words/s -> 45 s = ~112 words.
- **Hook <= 1.5 s**, first visual beat <= 0.3 s, hook is a *question* and its visual rhymes with the peak scene.
- **A new visual change at least every 2.5 s** (vendored rule is 4 s — too slow for Shorts).
- Last content beat at **85-95 %** of each scene (vendored 70-85 % assumes 20-30 s scenes).
- Payoff number at ~60-70 % of runtime; the final 15-20 % is the catch/risk + CTA, not a recap.
- Captions burned in, word-highlighted, <= 4 words on screen, always in the caption band.
- Loop-friendly ending: last frame should flow into the first (rewatches count).

### Finance compliance gate (stage 10, blocking)
Educational framing; no personalised advice; no promised returns; illustrative numbers labelled ILLUSTRATIVE **on the frame**
(not only the caption); date-sensitive figures carry an "as of"; named companies/people cited or cut; affiliations disclosed;
"not financial advice" in caption as a supplement, not a substitute. Platform AI-content/synthetic-voice disclosure
toggles set per platform rules (verify current rules at publish time — they change).

## 4. Weekly cadence (proposal)

| Day | What |
|---|---|
| **Sun** | `weekly-content-engine` runs (carousels). Factory: `scan` all pillars, pick 5 topics (check `topic-history.md`), write 5 briefs |
| **Mon** | G1+G2: Thomas approves angles and scripts (10 min each). Storyboards + stills for all 5 |
| **Tue** | G3: Thomas approves stills. Claude builds videos 1-3 |
| **Wed** | Builds 4-5. Retention passes. VO + captions for 1-3 |
| **Thu** | Renders + QA. G4: Thomas watches 1-3 |
| **Fri** | G4 for 4-5. G5: approve schedule. Analytics report for the previous week |
Throughput target after warm-up: **5 videos/week** (4 explainer account, 1-2 promoted to Thomas). Start at 3/week until the pipeline is boring.

## 5. KPIs and decisions

Judge a *group* (style, hook type, topic) only at **n >= 3 posts** and a >= 15 % gap vs our own average — `viral_scout analytics` encodes this.

| Metric | Target for a 45 s short | Why |
|---|---|---|
| 3-second hold | >= 70 % | the hook worked |
| Average % viewed | >= 70 % | the pacing worked |
| Shares per 1k views | trend up | strongest distribution signal for explainers |
| Follows per 1k views | trend up | are we building an audience, not just views |
Kill rule: a style/hook that is >= 20 % below average on % viewed after 3 posts gets dropped for 4 weeks.
Every video gets `manifest.json` (account, pillar, topic, hook_type, style, length_s, refs, post ids) — that join is what makes the analytics actionable.

## 6. Build phases

| Phase | Deliverable | Needs from Thomas | Risk |
|---|---|---|---|
| **P0 spike (1 session)** | Prove the render path: take `gsap-explainer/scaffold.html`, make a 1080x1920 variant, render 5 s through HyperFrames with a Kokoro VO line | nothing | HyperFrames' timeline contract vs. our GSAP seek model is **unverified** — the `vo-explainer-short` skill proves HyperFrames renders vertical finance explainers, not that it can drive this scaffold. Fallback: Playwright frame capture + ffmpeg (Playwright + ffmpeg are available in the cloud sandbox) |
| **P1 vertical scaffold** | `shorts-factory/scaffold-vertical.html`: 540x960 stage x2, vertical parallax, caption band, safe-zone debug overlay, `?render=1` mode (no chrome, deterministic seek) | style for the host/mascot | Host-flight plans (`FL`) are authored in landscape coordinates; need re-authoring, not scaling |
| **P2 first real video** | LBO short, end to end, from the stills in `storyboards/lbo-short/` | G1-G5 | — |
| **P3 scout live** | YouTube + Reddit scan on real keys; TikTok/IG via a scraper actor or **your existing scraper** through the CSV bridge | API keys / existing scraper's export | Platform ToS (see §7) |
| **P4 loop closed** | First weekly analytics report from real posts; first keep/kill decisions | account handles + exports | needs ~3 weeks of posts for n >= 3 groups |
| **P5 scale** | 5/week, style rotation, Buffer scheduling | approvals | quality drift — keep the QA gate blocking |

## 7. Risks and honest limits

- **Scraping.** TikTok and Instagram restrict automated collection in their terms, and have no public search API. The scout uses official APIs where they exist (YouTube Data API, Reddit) and hosted-actor providers (Apify) for the rest, public metrics only, and treats results as *inspiration for format and demand — never as material to copy*. Which provider and whether that is acceptable for the accounts is Thomas's call.
- **Scraper that "we already have".** Not in this repo and not reachable from the cloud session. `viral_scout rank <file>` accepts its CSV/JSON export (column names are aliased), so nothing needs rewriting if it exports.
- **Live calls unverified.** Cloud sandbox blocks TikTok, Reddit, Apify and Algolia hosts; the YouTube API host is reachable but needs a key. Parsers are tested against canned payloads only. First live run must use `--raw`/a small `--limit` and be checked by eye.
- **Apify actor field names** change; mappers are tolerant but must be verified on the first real run.
- **Numbers.** The LBO example uses ILLUSTRATIVE numbers computed by hand (1.4x vs 2.75x, ~22 % IRR); the real build must compute them in a script that is saved next to `script.md`.
- **Synthetic voice / AI visuals** may require disclosure toggles; music must be generated or licensed.
- **Style claims.** Whether Kurzgesagt-style beats other styles *for us* is unknown until n >= 3 per style. The sample analytics data in `scout/tests/fixtures` is **synthetic** and says nothing about reality.

## 8. Open questions for Thomas

1. Explainer account name + handle, and the mascot (placeholder in the stills is a generic coin character).
2. Brand kits: palette/logo for `thomas-nolan-finance` (TKN standards?) and the explainer account.
3. Narrator: Kokoro `am_adam` (as in `vo-explainer-short`), your own cloned voice, or ElevenLabs?
4. Where is the existing scraper, what does it export, and which platforms does it cover?
5. Do TikTok/IG scraping providers (Apify etc.) fit your risk tolerance, or YouTube + Reddit + manual CSVs only to start?
6. Keep this in the Crypto Squid repo or move to its own (the trading bot's CLAUDE.md rules do not apply to it)?
