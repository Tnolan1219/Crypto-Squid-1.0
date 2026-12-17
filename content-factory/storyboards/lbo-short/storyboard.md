# Storyboard — LBO short (6 scenes, 1080x1920)

**48 s · 116 spoken words (2.41 w/s) · longest gap between visual changes 2.5 s (limit 2.5)**

Stills are masters in `stills/*.svg` (PNG renders alongside); rebuild with `python3 build_stills.py && node render_png.js`. Open `storyboard.html` for the contact sheet with safe-zone overlay.

## S1 · Hook · 0.0-5.2 s

![S1](stills/01_hook.png)

- **Visual:** Office building, $100M price tag, small coin stack ($40M), curious coin host.
- **On-screen:** HOW DO THEY BUY A $100M COMPANY WITH ONLY $40M?
- **VO (13 words, 100% fill):** How do investors buy a hundred-million-dollar company with only forty million?
- **Beats (animation intent):**
  - 0.0 s — Headline + building pop in (first beat inside 0.3 s)
  - 1.2 s — $100M tag swings onto the roof corner
  - 2.6 s — $40M coin stack thumps down (drop-with-weight)
  - 3.6 s — Host raises brow, '?' pops
- **VO sync (named object moves on its word):** "hundred-million-dollar" → tag swings in; "forty million" → coin stack lands

## S2 · The recipe · 5.2-13.2 s

![S2](stills/02_recipe.png)

- **Visual:** One price bar splits 40/60: teal equity, rose debt. Coins under teal, bank under rose.
- **On-screen:** 40% THEIR CASH · 60% A BANK LOAN · $100M PRICE
- **VO (18 words, 90% fill):** They don't. Forty percent is their own cash. The other sixty is a loan. That's a leveraged buyout.
- **Beats (animation intent):**
  - 5.2 s — Cut; headline lines slam in
  - 7.0 s — Price bar wipes open and splits 40/60
  - 9.1 s — Coin stack and bank drop in under their segments
  - 11.1 s — 'sixty' lands: rose segment and bank pulse
  - 12.5 s — Chip: = LEVERAGED BUYOUT
- **VO sync (named object moves on its word):** "forty percent" → teal segment fills; "sixty" → rose segment + bank pulse; "leveraged buyout" → term chip

## S3 · The twist · 13.2-22.2 s

![S3](stills/03_twist.png)

- **Visual:** Debt weight falls onto the building roof; profit coins stream from building to bank.
- **On-screen:** THE LOAN LANDS ON THE COMPANY
- **VO (22 words, 98% fill):** Here's the twist. Once they own it, the loan lands on the company itself. The company's own profits pay the bank back.
- **Beats (animation intent):**
  - 13.2 s — 'THE TWIST' kicker slams
  - 14.7 s — $60M debt weight drops on the roof, squash-and-stretch
  - 16.9 s — Building compresses and settles; buyer briefcase steps back
  - 18.5 s — Profit coins stream building to bank
  - 20.5 s — Arrow loop pulses: profits pay the loan
- **VO sync (named object moves on its word):** "lands on the company" → weight impact; "profits pay the bank" → coin stream starts

## S4 · Five years later · 22.2-31.2 s

![S4](stills/04_five_years.png)

- **Visual:** Two stacked columns, today vs year 5: debt 60 -> 30, equity 40 -> 110.
- **On-screen:** DEBT SHRINKS. VALUE GROWS. $100M -> $140M
- **VO (22 words, 98% fill):** Five years later, the business has grown, and half the debt is gone. Same company, now worth a hundred and forty million.
- **Beats (animation intent):**
  - 22.2 s — Today column builds
  - 24.2 s — Time arrow; '5 YEARS' counter ticks
  - 26.2 s — Rose debt segment shrinks 60 -> 30, coins flow to bank
  - 28.3 s — Whole column grows 100 -> 140
  - 29.9 s — Teal equity glows: $110M
- **VO sync (named object moves on its word):** "half the debt is gone" → debt segment halves; "hundred and forty million" → column tops out

## S5 · The payoff · 31.2-41.1 s

![S5](stills/05_payoff.png)

- **Visual:** Two bars race: all-cash 1.4x vs with-debt 2.75x. The peak rhymes with the hook's $100M/$40M.
- **On-screen:** SAME COMPANY. SAME GROWTH. 1.4x vs 2.75x
- **VO (24 words, 97% fill):** Sell, repay thirty, keep a hundred and ten. On forty invested: two-point-seven-five times their money. All cash? Just one-point-four.
- **Beats (animation intent):**
  - 31.2 s — Headline slams
  - 32.7 s — 'Keep $110M' teal bar starts rising
  - 34.7 s — Teal bar overtakes, counts to 2.75x
  - 37.2 s — Grey all-cash bar rises to 1.4x for contrast
  - 38.9 s — Host cheers
- **VO sync (named object moves on its word):** "two-point-seven-five" → count-up lands; "one-point-four" → grey bar lands

## S6 · The catch + CTA · 41.1-48.1 s

![S6](stills/06_catch_cta.png)

- **Visual:** Building goes dark with the debt weight still on; key slides to the bank; CTA pill.
- **On-screen:** IF PROFITS DRY UP, LENDERS TAKE THE KEYS · FOLLOW
- **VO (17 words, 97% fill):** The catch: if profits dry up, the lenders take the keys. Follow for how deals really work.
- **Beats (animation intent):**
  - 41.1 s — 'THE CATCH' kicker; lights flicker
  - 42.7 s — Windows go dark one by one
  - 44.3 s — Key slides from building to bank
  - 46.1 s — CTA pill pops
  - 47.3 s — Wipe back to the hook frame (loop)
- **VO sync (named object moves on its word):** "take the keys" → key slides; "Follow" → CTA pill pops

## Style alternatives (same hook frame)

| kurzgesagt (default) | blueprint | pixel | papercut |
|---|---|---|---|
| ![](stills/01_hook.png) | ![](stills/hook_alt_blueprint.png) | ![](stills/hook_alt_pixel.png) | ![](stills/hook_alt_papercut.png) |

Use guide: `content-factory/STYLES.md`. Which style retains best for us is unknown until n>=3 posts per style.
