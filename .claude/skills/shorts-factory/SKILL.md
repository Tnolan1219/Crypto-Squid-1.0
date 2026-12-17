---
name: shorts-factory
description: 'Orchestrates vertical (9:16) Kurzgesagt-style finance explainers for TikTok, Reels and YouTube Shorts for the Thomas Nolan Finance and explainer accounts: scout -> angle -> script -> storyboard -> stills -> build -> retention -> VO/captions -> render -> compliance QA -> publish -> analytics. Use for any short-form explainer on finance, real estate, investing or private equity, or to plan/storyboard one.'
user-invocable: true
---

# Shorts factory — vertical explainers, end to end

This skill is the **conductor**. It owns the 9:16 geometry, Shorts pacing, captions, compliance gate and manifest;
it delegates the craft to the vendored skills, which it never edits (see `content-factory/third_party/PROVENANCE.md`).
Read `content-factory/PLAN.md` for the system and `content-factory/STYLES.md` for the styles and safe zones **first**.

## Hard rules
1. Work in `content-factory/videos/<YYYY-MM-DD>-<slug>/` (brief.md, script.md, storyboard.md, stills/, manifest.json, build/, out/).
2. **Never publish, schedule or post anything** without Thomas approving that specific post (gate G5). Buffer is connected; the gate still applies.
3. **Never skip a gate.** G1 angle, G2 script+facts, G3 stills, G4 full watch-through, G5 publish. Stop and ask at each.
4. **Numbers are computed, not recalled.** Put the model in `script-numbers.py` next to `script.md`; the script quotes its output. Mark illustrative figures ILLUSTRATIVE *on the frame*.
5. One style per video (`kurzgesagt` default | `blueprint` | `pixel` | `papercut`), recorded in `manifest.json`.
6. Reference videos from the scout are inspiration for **format and demand only** — never reuse their script, footage or art.
7. Check `topic-history.md` (shared with `weekly-content-engine`) before choosing a topic; append after publishing.

## Stage -> skill map
| Stage | Do this |
|---|---|
| Scout, angle | `viral-scout` skill -> `brief.md`. Stop at **G1** |
| Script | `video-skill` Phase 1 + 1.5, with the **Shorts overrides** below. Stop at **G2** |
| Storyboard | `video-skill` Phase 2 (`references/storyboard-template.md`, Quick template). One row per scene; mark VO sync words |
| Stills | One 1080x1920 SVG->PNG per scene, same style/palette, safe zones respected. Reference implementation: `content-factory/storyboards/lbo-short/build_stills.py`. Stop at **G3** |
| Assets | `explainer-assets` build order. Semantic colours are fixed: debt rose, equity teal, value blue, key number yellow |
| Build | `explainer-studio` phases 2-5 using `gsap-explainer`, **with the vertical adaptations below** |
| Retention | `retention-pass` with the Shorts thresholds below |
| VO + captions | `npx hyperframes tts script.txt -v am_adam -s 1.0 -o assets/vo.wav`, then Whisper word times (`vo-explainer-short` skill documents the exact commands). Captions <= 4 words, highlight the spoken word |
| Render | HyperFrames or Playwright+ffmpeg (decide in the P0 spike), then `loudnorm I=-14:TP=-1.5:LRA=11`. Read a snapshot contact sheet of every beat |
| QA | Overlap audit at 0.5 s, safe-zone check, compliance gate. Then **G4** |
| Publish | Only after **G5**. Buffer scheduling; set platform AI/synthetic-voice disclosure per current platform rules |
| Analytics | `viral-scout` skill -> `viral_scout analytics`; log keep/change/kill decisions |

## Shorts overrides to the vendored long-form rules
- Length 30-55 s; 6-9 scenes of 3-8 s; 2.5 words/s (45 s ~ 112 words).
- Hook <= 1.5 s, a *question*; first visual beat <= 0.3 s; the hook's visual rhymes with the peak scene.
- A visual change at least every 2.5 s (retention-pass's 4 s dead-zone rule is too slow); last content beat at 85-95 % of each scene.
- Payoff number at 60-70 % of runtime; final 15-20 % = the catch + CTA. No recap scene. Last frame should loop into the first.

## Vertical adaptation of `gsap-explainer` (the vendored scaffold is 800x500 landscape)
Do this in a **copy** (`scaffold-vertical.html`, to be created in P1), not in the vendored folder:
- Stage 540x960 coordinate space scaled 2x at render (1080x1920). Update every constant derived from 800x500, including the scale-to-fit code.
- Re-author host flight plans `FL` and parallax layers for a tall frame (layers stack vertically; near-layer foliage in the *side* corners, never the caption band).
- Add the caption band (y 1290-1480 at 1080x1920) and a `?safe=1` debug overlay drawing the zones in STYLES.md.
- `?render=1`: no player chrome, no autoplay-on-scroll, deterministic seek (`__xpl.goto(i)` + timeline `.time(t)`), fixed 30 fps clock.
- Keep every gotcha in `gsap-explainer/SKILL.md` (resets at the top of every `ACTS[i]`, one owner per element, `svgOrigin` pivots, `<meta charset>`).

## manifest.json (written at stage 1, completed at publish)
```json
{"slug":"lbo-debt","account":"explainer","pillar":"private-equity","topic":"...","hook_type":"how_it_works",
 "style":"kurzgesagt","length_s":45,"refs":["<urls from the brief>"],"facts_verified":false,
 "gates":{"G1":null,"G2":null,"G3":null,"G4":null,"G5":null},"posts":[{"platform":"tiktok","id":"","published_at":""}]}
```
`hook_type`/`style`/`topic` use the same vocabulary as `viral_scout` so analytics can join on them.

## Compliance gate (blocking, stage QA)
Educational framing · no individualised advice · no promised returns · ILLUSTRATIVE labelled on-frame · "as of" dates on rates/limits ·
every named company/person/law cited or cut · affiliations disclosed · caption disclaimer is a supplement, not a substitute.
Report any item you could not verify as unverified — never smooth it over.
