#!/usr/bin/env python3
"""Single source of truth for the LBO short -> writes script.md, storyboard.md, storyboard.html and manifest.json.
Checks the Shorts rules (2.5 words/s, visual change <= 2.5 s) from the data instead of asserting them by hand."""
import json, re
from pathlib import Path

D = Path(__file__).parent
WPS, MAX_GAP = 2.5, 2.5
S = [
 dict(id="S1", name="Hook", t0=0.0, t1=4.5, still="01_hook",
  vo="How do investors buy a hundred-million-dollar company with only forty million?",
  text="HOW DO THEY BUY A $100M COMPANY WITH ONLY $40M?",
  visual="Office building, $100M price tag, small coin stack ($40M), curious coin host.",
  beats=[(0.0,"Headline + building pop in (first beat inside 0.3 s)"),(1.2,"$100M tag swings onto the roof corner"),(2.6,"$40M coin stack thumps down (drop-with-weight)"),(3.6,"Host raises brow, '?' pops")],
  sync=[("hundred-million-dollar","tag swings in"),("forty million","coin stack lands")]),
 dict(id="S2", name="The recipe", t0=4.5, t1=12.5, still="02_recipe",
  vo="They don't. Forty percent is their own cash. The other sixty is a loan. That's a leveraged buyout.",
  text="40% THEIR CASH · 60% A BANK LOAN · $100M PRICE",
  visual="One price bar splits 40/60: teal equity, rose debt. Coins under teal, bank under rose.",
  beats=[(4.5,"Cut; headline lines slam in"),(6.3,"Price bar wipes open and splits 40/60"),(8.4,"Coin stack and bank drop in under their segments"),(10.4,"'sixty' lands: rose segment and bank pulse"),(11.8,"Chip: = LEVERAGED BUYOUT")],
  sync=[("forty percent","teal segment fills"),("sixty","rose segment + bank pulse"),("leveraged buyout","term chip")]),
 dict(id="S3", name="The twist", t0=12.5, t1=21.5, still="03_twist",
  vo="Here's the twist. Once they own it, the loan lands on the company itself. The company's own profits pay the bank back.",
  text="THE LOAN LANDS ON THE COMPANY",
  visual="Debt weight falls onto the building roof; profit coins stream from building to bank.",
  beats=[(12.5,"'THE TWIST' kicker slams"),(14.0,"$60M debt weight drops on the roof, squash-and-stretch"),(16.2,"Building compresses and settles; buyer briefcase steps back"),(17.8,"Profit coins stream building to bank"),(19.8,"Arrow loop pulses: profits pay the loan")],
  sync=[("lands on the company","weight impact"),("profits pay the bank","coin stream starts")]),
 dict(id="S4", name="Five years later", t0=21.5, t1=30.5, still="04_five_years",
  vo="Five years later, the business has grown, and half the debt is gone. Same company, now worth a hundred and forty million.",
  text="DEBT SHRINKS. VALUE GROWS. $100M -> $140M",
  visual="Two stacked columns, today vs year 5: debt 60 -> 30, equity 40 -> 110.",
  beats=[(21.5,"Today column builds"),(23.5,"Time arrow; '5 YEARS' counter ticks"),(25.5,"Rose debt segment shrinks 60 -> 30, coins flow to bank"),(27.6,"Whole column grows 100 -> 140"),(29.2,"Teal equity glows: $110M")],
  sync=[("half the debt is gone","debt segment halves"),("hundred and forty million","column tops out")]),
 dict(id="S5", name="The payoff", t0=30.5, t1=40.0, still="05_payoff",
  vo="Sell, repay thirty, keep a hundred and ten. On forty invested: two-point-seven-five times their money. All cash? Just one-point-four.",
  text="SAME COMPANY. SAME GROWTH. 1.4x vs 2.75x",
  visual="Two bars race: all-cash 1.4x vs with-debt 2.75x. The peak rhymes with the hook's $100M/$40M.",
  beats=[(30.5,"Headline slams"),(32.0,"'Keep $110M' teal bar starts rising"),(34.0,"Teal bar overtakes, counts to 2.75x"),(36.5,"Grey all-cash bar rises to 1.4x for contrast"),(38.2,"Host cheers")],
  sync=[("two-point-seven-five","count-up lands"),("one-point-four","grey bar lands")]),
 dict(id="S6", name="The catch + CTA", t0=40.0, t1=47.0, still="06_catch_cta",
  vo="The catch: if profits dry up, the lenders take the keys. Follow for how deals really work.",
  text="IF PROFITS DRY UP, LENDERS TAKE THE KEYS · FOLLOW",
  visual="Building goes dark with the debt weight still on; key slides to the bank; CTA pill.",
  beats=[(40.0,"'THE CATCH' kicker; lights flicker"),(41.6,"Windows go dark one by one"),(43.2,"Key slides from building to bank"),(45.0,"CTA pill pops"),(46.2,"Wipe back to the hook frame (loop)")],
  sync=[("take the keys","key slides"),("Follow","CTA pill pops")]),
]
# Re-time scenes so VO fill is <= 100%: S1 and S5 were too short for their lines. Beats keep their offset inside the scene.
NEW_DUR = {"S1": 5.2, "S5": 9.9}
cur = 0.0
for sc_ in S:
    d = NEW_DUR.get(sc_["id"], sc_["t1"] - sc_["t0"]); old0 = sc_["t0"]
    sc_["beats"] = [(round(cur + (t - old0), 1), dsc) for t, dsc in sc_["beats"]]
    sc_["t0"], sc_["t1"] = cur, cur + d; cur += d
def words(s): return len(re.findall(r"[A-Za-z0-9'.]+", s.replace("-", " ")))
tot_w = 0; rows = []
for s in S:
    s["dur"] = s["t1"]-s["t0"]; s["words"] = words(s["vo"]); s["fill"] = s["words"]/WPS/s["dur"]; tot_w += s["words"]
allb = sorted(t for s in S for t,_ in s["beats"]) + [S[-1]["t1"]]
gaps = [(b-a, a, b) for a, b in zip(allb, allb[1:])]; worst = max(gaps)
total = S[-1]["t1"]
assert worst[0] <= MAX_GAP, f"beat gap {worst}"
head = f"{total:.0f} s · {tot_w} spoken words ({tot_w/total:.2f} w/s) · longest gap between visual changes {worst[0]:.1f} s (limit {MAX_GAP})"

sc = ["# Script — How PE buys a company with its own debt (LBO)", "",
 "*Account: explainer · pillar: private-equity · style: kurzgesagt · hook_type: how_it_works · DRAFT for gate G2 — not approved*", "", f"**{head}**", "",
 "| # | time | VO | words | fill @2.5 w/s |", "|---|---|---|---|---|"]
for s in S: sc.append(f"| {s['id']} | {s['t0']:.1f}-{s['t1']:.1f} | {s['vo']} | {s['words']} | {s['fill']:.0%} |")
sc += ["", "## Numbers (computed by `script-numbers.py` — ILLUSTRATIVE, not a real deal)", "",
 "Price $100M = $40M equity + $60M debt. Year 5: value $140M, debt $30M, equity $110M. Levered 2.75x (IRR 22.4%); all-cash 1.40x (IRR 7.0%). No interest, fees, taxes or exit-multiple change.", "",
 "## Accuracy / compliance checklist (all open until G2)", "",
 "- [ ] 'Leveraged buyout' = acquisition funded largely with borrowed money, serviced by the target's cash flow — confirm wording against a primary source",
 "- [ ] 'The loan lands on the company' simplifies the structure (acquisition debt usually sits in a vehicle that ends up serviced by the target) — keep or soften",
 "- [ ] 60/40 is an illustration, never claimed as typical; real leverage varies with markets — do not add 'typically/usually' without a cited range",
 "- [ ] 'Lenders take the keys' is figurative; real remedies depend on loan documents (covenants, collateral, restructuring) — consider 'lenders can take control'",
 "- [ ] ILLUSTRATIVE chip on every numeric frame (done in stills 01-05); frames 04-05 also state no interest/fees/taxes",
 "- [ ] Caption: educational, not financial advice; no returns promised", "- [ ] Narrator voice / AI-disclosure toggle per platform at publish time"]
(D/"script.md").write_text("\n".join(sc)+"\n")

sb = ["# Storyboard — LBO short (6 scenes, 1080x1920)", "", f"**{head}**", "",
 "Stills are masters in `stills/*.svg` (PNG renders alongside); rebuild with `python3 build_stills.py && node render_png.js`. Open `storyboard.html` for the contact sheet with safe-zone overlay.", ""]
for s in S:
    sb += [f"## {s['id']} · {s['name']} · {s['t0']:.1f}-{s['t1']:.1f} s", "", f"![{s['id']}](stills/{s['still']}.png)", "",
      f"- **Visual:** {s['visual']}", f"- **On-screen:** {s['text']}", f"- **VO ({s['words']} words, {s['fill']:.0%} fill):** {s['vo']}",
      "- **Beats (animation intent):**"] + [f"  - {t:.1f} s — {d}" for t, d in s["beats"]] + ["- **VO sync (named object moves on its word):** " + "; ".join(f'"{w}" → {a}' for w, a in s["sync"]), ""]
sb += ["## Style alternatives (same hook frame)", "", "| kurzgesagt (default) | blueprint | pixel | papercut |", "|---|---|---|---|",
       "| ![](stills/01_hook.png) | ![](stills/hook_alt_blueprint.png) | ![](stills/hook_alt_pixel.png) | ![](stills/hook_alt_papercut.png) |", "",
       "Use guide: `content-factory/STYLES.md`. Which style retains best for us is unknown until n>=3 posts per style."]
(D/"storyboard.md").write_text("\n".join(sb)+"\n")

esc = lambda x: x.replace("&","&amp;").replace("<","&lt;")
cards = "".join(f'''<article><div class="fr"><img src="stills/{s["still"]}.png" alt="{s["id"]} {esc(s["name"])}"><div class="zones"><i class="top"></i><i class="bot"></i><i class="rail"></i></div></div>
<h3>{s["id"]} · {esc(s["name"])} <small>{s["t0"]:.1f}–{s["t1"]:.1f}s</small></h3><p class="vo">“{esc(s["vo"])}”</p>
<ul>{"".join(f"<li><b>{t:.1f}s</b> {esc(d)}</li>" for t,d in s["beats"])}</ul></article>''' for s in S)
alts = "".join(f'<figure><img src="stills/{n}.png" alt="{l}"><figcaption>{l}</figcaption></figure>' for n,l in [("01_hook","Kurzgesagt flat (default)"),("hook_alt_blueprint","Blueprint"),("hook_alt_pixel","Pixel"),("hook_alt_papercut","Papercut")])
(D/"storyboard.html").write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LBO short storyboard</title>
<style>:root{{--bg:#101228;--card:#181b3a;--ink:#eef0ff;--mut:#9aa0cf;--acc:#f9ed69}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif;padding:24px}}
h1{{margin:0 0 4px}}p.sub{{color:var(--mut);margin:0 0 16px;max-width:70ch}}label{{display:inline-flex;gap:8px;margin-bottom:20px;cursor:pointer}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px}}article{{background:var(--card);border-radius:14px;padding:12px}}
.fr{{position:relative;aspect-ratio:9/16;border-radius:10px;overflow:hidden}}.fr img{{width:100%;height:100%;display:block}}
.zones{{position:absolute;inset:0;display:none;pointer-events:none}}body.safe .zones{{display:block}}.zones i{{position:absolute;background:rgba(233,69,96,.35);border:1px dashed #ff9aab}}
.top{{left:0;right:0;top:0;height:12%}}.bot{{left:0;right:0;bottom:0;height:22%}}.rail{{right:0;top:12%;bottom:22%;width:13%}}
h3{{margin:12px 0 4px;font-size:17px}}h3 small{{color:var(--mut);font-weight:500}}.vo{{color:var(--acc);margin:0 0 8px;font-size:14px}}ul{{margin:0;padding-left:18px;color:var(--mut);font-size:13px}}b{{color:var(--ink)}}
h2{{margin:36px 0 12px}}.alts{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}}figure{{margin:0}}figure img{{width:100%;border-radius:10px;display:block}}figcaption{{color:var(--mut);margin-top:6px;font-size:14px}}</style></head><body>
<h1>How PE buys a company with its own debt</h1><p class="sub">Draft storyboard for gate G3. {head}. Numbers are illustrative.</p>
<label><input type="checkbox" id="s" onchange="document.body.classList.toggle('safe',this.checked)"> Show platform safe zones (top UI, bottom UI, right button rail)</label>
<div class="grid">{cards}</div><h2>Same hook, four styles</h2><div class="alts">{alts}</div></body></html>''')
(D/"manifest.json").write_text(json.dumps({"slug":"lbo-debt","account":"explainer","pillar":"private-equity","topic":"How PE buys a company with its own debt (LBO)","hook_type":"how_it_works","style":"kurzgesagt","length_s":int(total),"refs":[],"facts_verified":False,"gates":{"G1":None,"G2":None,"G3":None,"G4":None,"G5":None},"posts":[]},indent=2)+"\n")
print(head)
for s in S: print(s["id"], s["words"], "words", f'{s["fill"]:.0%}')
