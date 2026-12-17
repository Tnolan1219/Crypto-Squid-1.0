# Vendored skills

Copied unmodified into `.claude/skills/` so they can be diffed against upstream. Shallow clones taken 2026-12-17.

| Skills | Upstream | Commit | Licence |
|---|---|---|---|
| `explainer-studio`, `explainer-assets`, `gsap-explainer`, `retention-pass` | https://github.com/BusyBee3333/animated-explainer-skills | `c1dd704921b6a7587efd8d611dbbb4838012760c` | MIT (`LICENSE.animated-explainer-skills`) |
| `video-skill` | https://github.com/pronovahq/video-skill (plugin manifest says promptmetrics/video-skill) | `544723f3c185ffa67d158958eb1d0fee128a1781` | MIT (`LICENSE.video-skill`); adapted in part from skindhu/skind-skills — see `NOTICE.video-skill.md` |

Rules for editing: do **not** edit the vendored folders. Put every vertical/finance adaptation in `shorts-factory`
so upstream updates can be re-pulled with a plain copy. GSAP itself is not vendored: `gsap-explainer/inline-gsap.py`
fetches it at build time.

What the vendored skills do **not** cover (and `shorts-factory` therefore supplies): 9:16 geometry, Shorts pacing,
burned-in word-timed captions, platform safe zones, a finance compliance gate, multi-style support, and the render step.
`video-skill` stops at a design package; `gsap-explainer` targets 800x500 landscape and is screen-recorded.
