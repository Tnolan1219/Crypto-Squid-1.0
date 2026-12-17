"""Turn ranked reference posts into a research brief + script skeleton. No LLM here — the brief is the structured
input Claude (viral-scout / shorts-factory skills) uses to write the real script and verify the facts."""
from __future__ import annotations

from datetime import date

from .models import Scored
from .scoring import hook_summary

WORDS_PER_SEC = 2.5

HOOK_TEMPLATES = {
    "question": "Open on the question the viewer secretly has ('How does X buy Y with only Z?').",
    "number_list": "Promise a countable payoff ('3 things...') and deliver each on screen as a numbered beat.",
    "money_figure": "Lead with one concrete figure on screen in the first frame ($ amount, %, multiple).",
    "contrarian": "State the common belief, then break it in <=2s ('You think X. It's actually Y.').",
    "how_it_works": "Name the mechanism + 'in 45 seconds'; the visual IS the mechanism.",
    "versus": "Split-screen A vs B from frame 1; the result is the payoff.",
    "reveal": "Tease the hidden mechanic; pay it off at ~70% of runtime, never earlier.",
    "story_i": "First-person stakes ('I ...'); only use when Thomas is on camera.",
}


def build(topic: str, account: str, scored: list[Scored], duration_s: int = 45, top_n: int = 8) -> str:
    refs = scored[:top_n]
    words = int(duration_s * WORDS_PER_SEC)
    hooks = hook_summary(scored, top_n=max(top_n, 10))
    L: list[str] = [f"# Research brief — {topic}", "", f"*{date.today().isoformat()} · account: **{account}** · target {duration_s}s (~{words} spoken words @ {WORDS_PER_SEC} w/s)*", "",
                    "> Reference posts are **inspiration for format and demand only**. Never copy their script, footage or visuals; our angle, numbers and art must be original.", "",
                    "## 1. Why this is worth making (reference outliers)", ""]
    if not refs:
        L.append("_No references supplied — run `scan` or `rank` first._")
    for i, s in enumerate(refs, 1):
        p = s.post
        L.append(f"{i}. **{p.title[:110] or '(no caption)'}** — {p.platform} · {p.author} · {p.reach():,} reach · score {s.score:.0f}")
        L.append(f"   - {'; '.join(s.reasons)}" + (f" · hooks: {', '.join(s.hooks)}" if s.hooks else ""))
        L.append(f"   - {p.url}")
    L += ["", "## 2. Hook patterns in the winners", ""]
    for name, n in hooks[:5] or [("(none detected)", 0)]:
        L.append(f"- **{name}** ×{n} — {HOOK_TEMPLATES.get(name, '')}")
    L += ["", "## 3. Our angle (fill in — this is the creative decision)", "",
          "- **One-sentence promise (a question, never the answer):** ",
          "- **The single mechanism the visual will show:** ",
          "- **What every reference got wrong / left out (our edge):** ",
          "- **Peak scene (must visually rhyme with the hook):** ", "",
          "## 4. Facts to verify before scripting (each needs a primary source)", "",
          "- [ ] Every number on screen (mark illustrative numbers as ILLUSTRATIVE on the frame)",
          "- [ ] Every causal claim ('X causes Y') and every 'always/never'",
          "- [ ] Any named company, fund, person or law — cite or cut",
          "- [ ] Date-sensitive figures (rates, limits, thresholds) carry an 'as of' date", "",
          "## 5. Script skeleton (fill every beat; one visual change per beat)", "", "| t | beat | VO budget | on-screen text | visual change |", "|---|---|---|---|---|"]
    beats = [("0-3s", "HOOK — question + first visual", 0.07), ("3-12s", "SETUP — the recipe / the players", 0.20),
             ("12-24s", "MECHANISM — the thing nobody shows", 0.27), ("24-36s", "PAYOFF — the number that lands", 0.27),
             ("36-" + str(duration_s) + "s", "CATCH + CTA — the risk, then follow", 0.19)]
    for t, name, frac in beats:
        L.append(f"| {t} | {name} | ~{int(words*frac)} words | | |")
    L += ["", "## 6. Compliance gate (finance content)", "",
          "- [ ] Educational framing; no personalized advice; no promise of returns",
          "- [ ] Illustrative figures labelled; sources noted in caption/comment",
          "- [ ] Affiliations / sponsorships disclosed; 'not financial advice' in caption (not as a substitute for the above)", "",
          "## 7. Visual direction", "", "- Style: Kurzgesagt-flat (default) · alt: blueprint / pixel / papercut — see `content-factory/STYLES.md`",
          "- Vertical 1080x1920, captions in the 60-75% height band, nothing critical in the top 12% or bottom 22%", ""]
    return "\n".join(L)
