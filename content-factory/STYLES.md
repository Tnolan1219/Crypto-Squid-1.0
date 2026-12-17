# Visual style library (9:16)

**Rule: one style per video, recorded in `manifest.json` as `style`** — analytics later tells us which style earns retention.
Default is `kurzgesagt`. Never mix two styles inside one video.

## Canvas and safe zones (1080 x 1920)

| Zone | y / x | Rule |
|---|---|---|
| Top UI | y 0-230 | Nothing critical (platform search/tabs/progress bar) |
| Headline band | y 240-520 | Hook text, <= 3 lines, 100-120 px, 8 words max |
| Hero art | y 520-1250 | The one thing the scene teaches. Full-bleed art may extend behind it |
| Caption band | y 1290-1480 | Burned-in, word-highlighted captions, <= 4 words at a time |
| Bottom UI | y 1500-1920 | Username, description, music ticker. Decorative only |
| Right rail | x 940-1080 | Like/comment/share buttons. No text here |

Type: Inter ExtraBold/Black for headlines and numerals, Inter Bold for captions; minimum 56 px for anything meant to be read.
Light comes from the top-left in every style. Every scene has exactly one focal object.

## 1. `kurzgesagt` — default, the "how does that actually work" look
- Deep navy-to-indigo background (`#1a1a2e` -> `#16213e`), sparse stars/dust for depth.
- Flat geometric shapes, rounded corners, **two-tone shading** (base + darker right/bottom face + lighter top edge), no outlines.
- Accents, max three per scene: rose `#e94560` (debt / danger), teal `#00b8a9` (equity / cash / good), yellow `#f9ed69` (the number that matters), blue `#4facfe` (value).
- Semantic colour is fixed across the whole channel: **debt = rose, equity = teal, value = blue, the key number = yellow.**
- One host character (round, dot eyes) reacts to the beat. Mascot is a placeholder until you pick one.
- Best for: mechanisms and flows (LBOs, leverage, how funds work).

## 2. `blueprint` — cutaways and structures
- Blueprint blue `#0b2a4a`, 1.5-3 px white/cyan line art, grid, **dimension lines, hatching, numbered callouts**, a title block.
- Best for: "what's inside" views — a REIT's structure, a rental's cash-flow stack, a capital stack, a closing-cost breakdown.

## 3. `pixel` — game-style series and career paths
- Hard 8-bit edges (render at 1/8 scale and nearest-neighbour upscale), <= 12-colour palette, stepped (non-eased) animation, chunky HUD frames.
- Best for: "levels"/progression content (career ladders, net-worth milestones), recurring series branding.

## 4. `papercut` — people and place stories
- Layered cut paper with soft drop shadows, warm off-white `#f4ead8` ground, muted terracotta/teal/mustard.
- Best for: neighbourhood and landlord stories, human-scale real estate, anything that needs to feel less "institutional".

## Style x content cheat sheet

| Content | Style |
|---|---|
| Money flowing between parties (LBO, leverage, fees) | kurzgesagt |
| Anatomy of an asset or structure | blueprint |
| Careers, levels, milestones | pixel |
| Real-estate human stories | papercut |

## Brand kits

Two palettes layered on top of a style, defined in `brand/<account>.json` (not yet created — needs your logos/colours):
`thomas-nolan-finance` (institutional, uses your TKN standards) and `explainer` (channel name + mascot TBD).
