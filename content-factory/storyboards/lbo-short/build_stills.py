#!/usr/bin/env python3
"""Generate the LBO-short storyboard stills as 1080x1920 SVG (masters), then render PNGs with render_png.js.

Reference implementation of the `kurzgesagt` style in content-factory/STYLES.md: flat geometric shapes, two-tone shading,
light from the top-left, fixed semantic colours (debt=rose, equity=teal, value=blue, key number=yellow).
Numbers come from script-numbers.py (ILLUSTRATIVE).  Usage:  python3 build_stills.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import styles_alt  # blueprint / pixel / papercut variants of the hook frame

W, H = 1080, 1920
OUT = Path(__file__).parent / "stills"
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"

BG1, BG2, INK = "#1a1a2e", "#16213e", "#0d0f24"
ROSE, ROSE_D, ROSE_L = "#e94560", "#b32a45", "#ff7a90"
TEAL, TEAL_D, TEAL_L = "#00b8a9", "#008a7f", "#4fe3d4"
YEL, YEL_D = "#f9ed69", "#d9c93a"
BLUE, BLUE_D, BLUE_L = "#3f8cff", "#2a66c9", "#8ccaff"
GOLD, GOLD_D, GOLD_L = "#ffd23f", "#d9a400", "#fff1a8"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;")


def T(x, y, s, size=64, fill="#fff", w=800, anchor="middle", ls=0, stroke=None, op=1, fit=None, extra=""):
    st = f'stroke="{stroke}" stroke-width="{size * 0.14:.1f}" paint-order="stroke" stroke-linejoin="round"' if stroke else ""
    if fit:
        fit = min(fit, 820)
        x = 520 if x == 540 else x
    tl = f'textLength="{fit}" lengthAdjust="spacingAndGlyphs"' if fit else ""
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}" opacity="{op}" {st} {tl} {extra}>{esc(s)}</text>')


def rich(x, y, parts, size=64, w=800, anchor="middle", ls=0, fit=None):
    """parts = [(text, fill), ...] in one text run so alignment stays exact."""
    if fit:
        fit = min(fit, 820)
        x = 520 if x == 540 else x
    tl = f'textLength="{fit}" lengthAdjust="spacingAndGlyphs"' if fit else ""
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" '
            f'letter-spacing="{ls}" {tl}>{spans}</text>')


def svg(body: str, defs: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs>{body}</svg>')


def bg(glow=(540, 900, BLUE), seed=1, glow_op=0.28):
    rnd = random.Random(seed)
    stars = "".join(
        f'<circle cx="{rnd.randint(20, 1060)}" cy="{rnd.randint(20, 1900)}" r="{rnd.choice([1.5, 2, 2, 3])}" fill="#fff" opacity="{rnd.choice([.12, .2, .35])}"/>'
        for _ in range(80))
    gx, gy, gc = glow
    return (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f'<ellipse cx="{gx}" cy="{gy}" rx="520" ry="430" fill="{gc}" opacity="{glow_op}" filter="url(#blur60)"/>{stars}')


BASE_DEFS = (f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>'
             '<filter id="blur60" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>'
             '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="8"/></filter>')


# ───────────────────────────── props ─────────────────────────────
def ground(y=1230, w=1000):
    return f'<rect x="{(W - w) / 2}" y="{y}" width="{w}" height="22" rx="11" fill="#0d1230"/><rect x="{(W - w) / 2}" y="{y}" width="{w}" height="6" rx="3" fill="#25306a"/>'


def building(cx, base, w, h, dark=False, rows=6, cols=4):
    x, top = cx - w / 2, base - h
    face, hi, lo = (("#3b4058", "#59607f", "#2a2e45") if dark else (BLUE, BLUE_L, BLUE_D))
    on, off = ("#ffd86b", "#1d2a55") if not dark else ("#ffd86b", "#171b33")
    split = w * 0.70
    o = [f'<ellipse cx="{cx}" cy="{base + 8}" rx="{w * 0.62}" ry="20" fill="#000" opacity=".35"/>',
         f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="18" fill="{face}"/>',
         f'<path d="M{x + split},{top} H{x + w - 18} a18,18 0 0 1 18,18 V{base - 18} a18,18 0 0 1 -18,18 H{x + split} Z" fill="{lo}"/>',
         f'<rect x="{x + 12}" y="{top + 8}" width="{split - 24}" height="10" rx="5" fill="{hi}" opacity=".8"/>',
         f'<rect x="{x - 16}" y="{top - 30}" width="{w + 32}" height="40" rx="14" fill="{lo}"/>',
         f'<rect x="{x - 16}" y="{top - 30}" width="{(w + 32) * 0.70}" height="10" rx="5" fill="{hi}" opacity=".7"/>']
    gx0, gx1 = x + 40, x + w - 40
    gy0, gy1 = top + 56, base - 140
    cw, rh = (gx1 - gx0) / cols, (gy1 - gy0) / rows
    for r in range(rows):
        for c in range(cols):
            lit = ((r * 7 + c * 3) % 5 != 0) if not dark else ((r, c) == (2, 1))
            fill = on if lit else off
            o.append(f'<rect x="{gx0 + c * cw + 8:.1f}" y="{gy0 + r * rh + 8:.1f}" width="{cw - 16:.1f}" height="{rh - 18:.1f}" rx="7" fill="{fill}"/>')
            if lit and not dark:
                o.append(f'<rect x="{gx0 + c * cw + 8:.1f}" y="{gy0 + r * rh + 8:.1f}" width="{cw - 16:.1f}" height="7" rx="3" fill="#fff" opacity=".35"/>')
    o.append(f'<rect x="{cx - 46}" y="{base - 112}" width="92" height="112" rx="12" fill="{lo}"/>'
             f'<rect x="{cx - 46}" y="{base - 112}" width="46" height="112" rx="12" fill="{face}" opacity=".6"/>'
             f'<circle cx="{cx + 24}" cy="{base - 56}" r="7" fill="{YEL}"/>')
    return "".join(o)


def price_tag(x, y, txt="$100M", rot=9, w=270, h=128, hook=None):
    string = f'<path d="M{hook[0]},{hook[1]} Q{(hook[0] + x) / 2 + 18},{(hook[1] + y) / 2 - 6} {x},{y + 26}" stroke="#c9cde8" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="{hook[0]}" cy="{hook[1]}" r="9" fill="#c9cde8"/>' if hook else ""
    return (string + f'<g transform="translate({x},{y}) rotate({rot})">'
            f'<rect x="{-w / 2}" y="0" width="{w}" height="{h}" rx="24" fill="{YEL}"/>'
            f'<rect x="{-w / 2}" y="{h - 24}" width="{w}" height="24" rx="12" fill="{YEL_D}"/>'
            f'<rect x="{-w / 2 + 14}" y="10" width="{w * 0.55}" height="10" rx="5" fill="#fff" opacity=".6"/>'
            f'<circle cx="0" cy="26" r="10" fill="{BG1}"/>'
            f'{T(0, h - 36, txt, 74, INK, 900)}</g>')


def coin_stack(cx, base, n, rx=78, ry=24, th=24):
    o = [f'<ellipse cx="{cx}" cy="{base + 4}" rx="{rx + 14}" ry="{ry}" fill="#000" opacity=".35"/>']
    for i in range(n):
        yb = base - i * th
        o.append(f'<ellipse cx="{cx}" cy="{yb}" rx="{rx}" ry="{ry}" fill="{GOLD_D}"/>'
                 f'<rect x="{cx - rx}" y="{yb - th}" width="{2 * rx}" height="{th}" fill="{GOLD_D}"/>'
                 f'<rect x="{cx - rx}" y="{yb - th}" width="{rx * 0.7}" height="{th}" fill="{GOLD}" opacity=".55"/>'
                 f'<ellipse cx="{cx}" cy="{yb - th}" rx="{rx}" ry="{ry}" fill="{GOLD}"/>')
    ytop = base - n * th
    o.append(f'<ellipse cx="{cx}" cy="{ytop}" rx="{rx * 0.72}" ry="{ry * 0.72}" fill="none" stroke="{GOLD_D}" stroke-width="5"/>'
             f'<ellipse cx="{cx - rx * 0.3}" cy="{ytop - 4}" rx="{rx * 0.3}" ry="{ry * 0.2}" fill="{GOLD_L}" opacity=".85"/>')
    return "".join(o)


def host(cx, cy, r=72, mood="curious"):
    eye = lambda dx: (f'<circle cx="{cx + dx * r}" cy="{cy - 0.10 * r}" r="{0.22 * r}" fill="#fff"/>'
                      f'<circle cx="{cx + dx * r + 0.04 * r}" cy="{cy - 0.08 * r}" r="{0.11 * r}" fill="{INK}"/>'
                      f'<circle cx="{cx + dx * r + 0.08 * r}" cy="{cy - 0.13 * r}" r="{0.04 * r}" fill="#fff"/>')
    mouth = {"curious": f'<ellipse cx="{cx}" cy="{cy + 0.42 * r}" rx="{0.10 * r}" ry="{0.13 * r}" fill="{INK}"/>',
             "happy": f'<path d="M{cx - 0.28 * r},{cy + 0.30 * r} Q{cx},{cy + 0.62 * r} {cx + 0.28 * r},{cy + 0.30 * r}" stroke="{INK}" stroke-width="{0.07 * r}" fill="none" stroke-linecap="round"/>',
             "worried": f'<path d="M{cx - 0.26 * r},{cy + 0.48 * r} Q{cx - 0.1 * r},{cy + 0.36 * r} {cx},{cy + 0.48 * r} T{cx + 0.26 * r},{cy + 0.48 * r}" stroke="{INK}" stroke-width="{0.07 * r}" fill="none" stroke-linecap="round"/>'}[mood]
    brows = {"curious": (-8, -14), "happy": (6, -6), "worried": (-16, 16)}[mood]
    brow = lambda dx, a: (f'<line x1="{cx + dx * r - 0.16 * r}" y1="{cy - 0.46 * r}" x2="{cx + dx * r + 0.16 * r}" y2="{cy - 0.46 * r}" '
                          f'stroke="{INK}" stroke-width="{0.07 * r}" stroke-linecap="round" transform="rotate({a} {cx + dx * r} {cy - 0.46 * r})"/>')
    return (f'<ellipse cx="{cx}" cy="{cy + r + 8}" rx="{r * 0.8}" ry="{r * 0.16}" fill="#000" opacity=".3"/>'
            f'<line x1="{cx - r}" y1="{cy + 0.15 * r}" x2="{cx - r - 0.35 * r}" y2="{cy + 0.45 * r}" stroke="{GOLD_D}" stroke-width="{0.14 * r}" stroke-linecap="round"/>'
            f'<line x1="{cx + r}" y1="{cy + 0.15 * r}" x2="{cx + r + 0.35 * r}" y2="{cy - 0.1 * r}" stroke="{GOLD_D}" stroke-width="{0.14 * r}" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GOLD_D}"/><circle cx="{cx - 0.05 * r}" cy="{cy - 0.05 * r}" r="{0.94 * r}" fill="{GOLD}"/>'
            f'<circle cx="{cx - 0.1 * r}" cy="{cy - 0.1 * r}" r="{0.78 * r}" fill="none" stroke="{GOLD_L}" stroke-width="{0.05 * r}" opacity=".7"/>'
            f'{eye(-0.30)}{eye(0.30)}{brow(-0.30, brows[0])}{brow(0.30, brows[1])}{mouth}'
            f'<circle cx="{cx - 0.58 * r}" cy="{cy + 0.25 * r}" r="{0.1 * r}" fill="{ROSE}" opacity=".5"/><circle cx="{cx + 0.58 * r}" cy="{cy + 0.25 * r}" r="{0.1 * r}" fill="{ROSE}" opacity=".5"/>')


def bank(cx, base, w=200):
    x = cx - w / 2
    cols = "".join(f'<rect x="{x + 18 + i * (w - 36 - 26) / 3:.1f}" y="{base - 150}" width="26" height="110" rx="6" fill="{ROSE_L}"/>'
                   f'<rect x="{x + 18 + i * (w - 36 - 26) / 3 + 14:.1f}" y="{base - 150}" width="12" height="110" rx="5" fill="{ROSE}"/>' for i in range(4))
    return (f'<ellipse cx="{cx}" cy="{base + 6}" rx="{w * 0.62}" ry="16" fill="#000" opacity=".35"/>'
            f'<rect x="{x - 8}" y="{base - 40}" width="{w + 16}" height="40" rx="10" fill="{ROSE_D}"/>'
            f'<rect x="{x - 8}" y="{base - 40}" width="{(w + 16) * .7}" height="8" rx="4" fill="{ROSE_L}" opacity=".6"/>'
            f'{cols}'
            f'<rect x="{x - 4}" y="{base - 176}" width="{w + 8}" height="30" rx="8" fill="{ROSE_D}"/>'
            f'<path d="M{x - 10},{base - 172} L{cx},{base - 250} L{x + w + 10},{base - 172} Z" fill="{ROSE}"/>'
            f'<path d="M{x - 10},{base - 172} L{cx},{base - 250} L{cx},{base - 172} Z" fill="{ROSE_L}" opacity=".55"/>'
            f'<circle cx="{cx}" cy="{base - 200}" r="15" fill="{YEL}"/>{T(cx, base - 193, "$", 24, INK, 900)}')


def briefcase(cx, base, w=170):
    x, h = cx - w / 2, w * 0.68
    top = base - h
    return (f'<ellipse cx="{cx}" cy="{base + 6}" rx="{w * 0.6}" ry="14" fill="#000" opacity=".35"/>'
            f'<path d="M{cx - 30},{top} v-26 a10,10 0 0 1 10,-10 h40 a10,10 0 0 1 10,10 v26" fill="none" stroke="{TEAL_D}" stroke-width="12" stroke-linejoin="round"/>'
            f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="18" fill="{TEAL}"/>'
            f'<rect x="{x + w * 0.66}" y="{top}" width="{w * 0.34}" height="{h}" rx="14" fill="{TEAL_D}" opacity=".7"/>'
            f'<rect x="{x + 10}" y="{top + 8}" width="{w * 0.5}" height="9" rx="4" fill="{TEAL_L}" opacity=".8"/>'
            f'<rect x="{x}" y="{top + h * 0.45}" width="{w}" height="10" fill="{TEAL_D}"/>'
            f'<rect x="{cx - 14}" y="{top + h * 0.45 - 8}" width="28" height="26" rx="6" fill="{YEL}"/>')


def weight(cx, base, w=300, h=190, label1="$60M", label2="DEBT"):
    top = base - h
    ring = f'<path d="M{cx - 44},{top + 6} v-34 a44,44 0 0 1 88,0 v34" fill="none" stroke="{ROSE_D}" stroke-width="20" stroke-linecap="round"/>'
    body = (f'<path d="M{cx - w * 0.30},{top} H{cx + w * 0.30} L{cx + w / 2},{base - 22} Q{cx + w / 2},{base} {cx + w / 2 - 22},{base} H{cx - w / 2 + 22} Q{cx - w / 2},{base} {cx - w / 2},{base - 22} Z" fill="{ROSE}"/>'
            f'<path d="M{cx + w * 0.12},{top} H{cx + w * 0.30} L{cx + w / 2},{base - 22} Q{cx + w / 2},{base} {cx + w / 2 - 22},{base} H{cx + w * 0.02} Z" fill="{ROSE_D}" opacity=".85"/>'
            f'<rect x="{cx - w * 0.30 + 12}" y="{top + 10}" width="{w * 0.4}" height="10" rx="5" fill="{ROSE_L}" opacity=".9"/>')
    return (ring + body + T(cx, top + h * 0.56, label1, w * 0.26, "#fff", 900) + T(cx, top + h * 0.84, label2, w * 0.14, "#ffd0d8", 800, ls=6))


def arrow(x1, y1, x2, y2, cx, cy, color=YEL, wd=10, dash=None):
    ang = math.atan2(y2 - cy, x2 - cx)
    hl = 34
    p1 = (x2 - hl * math.cos(ang - 0.45), y2 - hl * math.sin(ang - 0.45))
    p2 = (x2 - hl * math.cos(ang + 0.45), y2 - hl * math.sin(ang + 0.45))
    d = f'stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M{x1},{y1} Q{cx},{cy} {x2 - 10 * math.cos(ang)},{y2 - 10 * math.sin(ang)}" stroke="{color}" stroke-width="{wd}" fill="none" stroke-linecap="round" {d}/>'
            f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{color}"/>')


def coin(cx, cy, r=26):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GOLD_D}"/><circle cx="{cx - 2}" cy="{cy - 2}" r="{r * .88}" fill="{GOLD}"/>'
            f'<circle cx="{cx - r * .25}" cy="{cy - r * .3}" r="{r * .22}" fill="{GOLD_L}" opacity=".9"/>' + T(cx, cy + r * .34, "$", r * 1.0, GOLD_D, 900))


def caption(words, hi, y=1385, size=78, hi_color=YEL, max_w=840, cx=520):
    chars = sum(len(wd) for wd in words) + len(words) - 1
    size = min(size, max_w / (chars * 0.70))  # Inter Black caps average ~0.70em; never overflow the safe width
    spans = "".join(f'<tspan fill="{hi_color if i == hi else "#fff"}">{esc(wd)}{" " if i < len(words) - 1 else ""}</tspan>' for i, wd in enumerate(words))
    return (f'<text x="{cx}" y="{y}" font-family="{FONT}" font-size="{size:.1f}" font-weight="900" text-anchor="middle" '
            f'stroke="#05060f" stroke-width="{size * 0.2:.1f}" paint-order="stroke" stroke-linejoin="round">{spans}</text>')


def chip(txt="ILLUSTRATIVE NUMBERS", y=1272):
    w = 40 + len(txt) * 20
    return (f'<rect x="{W / 2 - w / 2}" y="{y - 30}" width="{w}" height="46" rx="23" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="2"/>'
            + T(W / 2, y + 2, txt, 24, "#fff", 700, ls=4, op=.7))


def kicker(txt, color=YEL, y=290):
    return T(W / 2, y, txt, 38, color, 800, ls=9)


# ───────────────────────────── frames ─────────────────────────────
def f1():
    b = [bg((540, 930, BLUE)), ground(),
         rich(W / 2, 360, [("HOW DO THEY BUY A", "#fff")], 84, 900, fit=880),
         rich(W / 2, 478, [("$100M", YEL), (" COMPANY", "#fff")], 112, 900, fit=880),
         rich(W / 2, 580, [("WITH ONLY ", "#fff"), ("$40M", TEAL_L), ("?", "#fff")], 84, 900, fit=700),
         building(540, 1230, 440, 520), price_tag(780, 790, "$100M", hook=(748, 690)),
         coin_stack(205, 1230, 5), T(205, 1058, "$40M", 62, TEAL_L, 900),
         f'<rect x="125" y="1000" width="160" height="6" rx="3" fill="{TEAL}"/>',
         host(840, 1118, 70, "curious"), T(910, 985, "?", 90, YEL, 900),
         chip(), caption(["ONLY", "FORTY", "MILLION?"], 1)]
    return svg("".join(b), BASE_DEFS)


def f2():
    x0, bw, y0, bh = 140, 800, 700, 190
    tw, rw = bw * .4, bw * .6
    clip = f'<clipPath id="bar"><rect x="{x0}" y="{y0}" width="{bw}" height="{bh}" rx="34"/></clipPath>'
    b = [bg((540, 930, TEAL), 2, .22), ground(),
         kicker("THE RECIPE"),
         rich(W / 2, 395, [("40% ", TEAL_L), ("THEIR CASH", "#fff")], 88, 900, fit=820),
         rich(W / 2, 500, [("60% ", ROSE_L), ("A BANK LOAN", "#fff")], 88, 900, fit=820),
         f'<path d="M{x0},{y0 - 34} V{y0 - 56} H{x0 + bw} V{y0 - 34}" stroke="{YEL}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
         T(W / 2, y0 - 78, "$100M PRICE", 64, YEL, 900, ls=3),
         f'<g clip-path="url(#bar)"><rect x="{x0}" y="{y0}" width="{tw}" height="{bh}" fill="{TEAL}"/><rect x="{x0 + tw}" y="{y0}" width="{rw}" height="{bh}" fill="{ROSE}"/>'
         f'<rect x="{x0}" y="{y0}" width="{bw}" height="26" fill="#fff" opacity=".22"/><rect x="{x0}" y="{y0 + bh - 34}" width="{bw}" height="34" fill="#000" opacity=".16"/>'
         f'<rect x="{x0 + tw - 3}" y="{y0}" width="6" height="{bh}" fill="{BG1}"/></g>',
         T(x0 + tw / 2, y0 + 126, "$40M", 76, INK, 900), T(x0 + tw + rw / 2, y0 + 126, "$60M", 76, "#fff", 900),
         f'<line x1="{x0 + tw / 2}" y1="{y0 + bh + 14}" x2="{x0 + tw / 2}" y2="{y0 + bh + 90}" stroke="{TEAL_L}" stroke-width="5" stroke-dasharray="3 12" stroke-linecap="round"/>',
         f'<line x1="{x0 + tw + rw / 2}" y1="{y0 + bh + 14}" x2="{x0 + tw + rw / 2}" y2="{y0 + bh + 90}" stroke="{ROSE_L}" stroke-width="5" stroke-dasharray="3 12" stroke-linecap="round"/>',
         coin_stack(x0 + tw / 2, 1228, 4, 70, 22, 22), bank(x0 + tw + rw / 2, 1230, 190),
         chip(), caption(["SIXTY", "IS A LOAN"], 0)]
    return svg("".join(b), BASE_DEFS + clip)


def f3():
    cx = 470
    flow = "".join(coin(x, y, 23) for x, y in [(684, 962), (712, 1008)])
    b = [bg((470, 900, ROSE), 3, .2), ground(),
         kicker("THE TWIST"),
         rich(W / 2, 385, [("THE LOAN LANDS", "#fff")], 86, 900, fit=860),
         rich(W / 2, 480, [("ON THE ", "#fff"), ("COMPANY", BLUE_L)], 86, 900, fit=860),
         building(cx, 1230, 360, 420, rows=5, cols=3),
         f'<ellipse cx="{cx}" cy="{1230 - 420 - 34}" rx="150" ry="14" fill="#000" opacity=".28"/>',
         weight(cx, 1230 - 420 - 26, 300, 190),
         briefcase(150, 1230, 150),
         arrow(668, 905, 740, 1035, 725, 930, YEL, 10), flow,
         bank(815, 1230, 180), T(770, 868, "PROFITS", 40, YEL, 900, ls=6),
         chip("ILLUSTRATIVE NUMBERS", 1290), caption(["PAYS IT", "BACK"], 0, 1420)]
    return svg("".join(b), BASE_DEFS)


def f4():
    base, k = 1170, 4.6
    def col(x, wd, debt, eq, label_top, lab_d, lab_e, hot=False):
        dh, eh = debt * k, eq * k
        o = [f'<ellipse cx="{x + wd / 2}" cy="{base + 8}" rx="{wd * .68}" ry="16" fill="#000" opacity=".35"/>']
        if hot:
            o.append(f'<rect x="{x - 14}" y="{base - dh - eh - 14}" width="{wd + 28}" height="{eh + 28}" rx="30" fill="{TEAL}" opacity=".25" filter="url(#soft)"/>')
        o += [f'<rect x="{x}" y="{base - dh}" width="{wd}" height="{dh}" rx="0" fill="{ROSE}"/>',
              f'<rect x="{x + wd * .7}" y="{base - dh}" width="{wd * .3}" height="{dh}" fill="{ROSE_D}"/>',
              f'<rect x="{x}" y="{base - dh - eh}" width="{wd}" height="{eh}" fill="{TEAL}"/>',
              f'<rect x="{x + wd * .7}" y="{base - dh - eh}" width="{wd * .3}" height="{eh}" fill="{TEAL_D}"/>',
              f'<rect x="{x}" y="{base - dh - eh}" width="{wd}" height="14" rx="7" fill="{TEAL_L}" opacity=".7"/>',
              f'<rect x="{x}" y="{base - dh - 2}" width="{wd}" height="5" fill="{BG1}"/>',
              T(x + wd * .35, base - dh / 2 - 6, "DEBT", 30, "#ffd0d8", 800, ls=5), T(x + wd * .35, base - dh / 2 + 44, lab_d, 56, "#fff", 900),
              T(x + wd * .35, base - dh - eh / 2 - 8, "EQUITY", 30, "#04403b", 800, ls=5), T(x + wd * .35, base - dh - eh / 2 + 46, lab_e, 62, INK, 900),
              T(x + wd / 2, base - dh - eh - 28, label_top, 66, YEL, 900)]
        return "".join(o)
    b = [bg((540, 880, TEAL), 4, .2), f'<rect x="100" y="{base}" width="880" height="22" rx="11" fill="#0d1230"/><rect x="100" y="{base}" width="880" height="6" rx="3" fill="#25306a"/>',
         kicker("5 YEARS LATER"),
         rich(W / 2, 395, [("DEBT SHRINKS. ", ROSE_L), ("VALUE GROWS.", BLUE_L)], 72, 900, fit=860),
         col(130, 280, 60, 40, "$100M", "$60M", "$40M"),
         col(650, 280, 30, 110, "$140M", "$30M", "$110M", hot=True),
         arrow(436, 940, 626, 840, 540, 860, YEL, 10),
         T(535, 990, "5 YEARS", 34, YEL, 900, ls=3),
         T(270, 1222, "TODAY", 34, "#fff", 800, ls=5, op=.8), T(790, 1222, "YEAR 5", 34, "#fff", 800, ls=5, op=.8),
         chip("ILLUSTRATIVE · NO INTEREST, FEES OR TAXES", 1282), caption(["HALF THE", "DEBT", "IS GONE"], 1, 1420)]
    return svg("".join(b), BASE_DEFS)


def f5():
    base, per = 1170, 180
    def bar(x, wd, mult, c, cd, cl, label, sub):
        h = mult * per
        return (f'<ellipse cx="{x + wd / 2}" cy="{base + 8}" rx="{wd * .66}" ry="16" fill="#000" opacity=".35"/>'
                f'<rect x="{x}" y="{base - h}" width="{wd}" height="{h}" rx="22" fill="{c}"/>'
                f'<path d="M{x + wd * .7},{base - h} H{x + wd - 22} a22,22 0 0 1 22,22 V{base} H{x + wd * .7} Z" fill="{cd}"/>'
                f'<rect x="{x + 12}" y="{base - h + 10}" width="{wd * .55}" height="14" rx="7" fill="{cl}" opacity=".8"/>'
                + T(x + wd / 2, base - h - 26, label, 112 if mult > 2 else 92, YEL, 900)
                + T(x + wd / 2, base - h + 66, sub[0], 30, "#fff" if mult > 2 else INK, 800, ls=2) + T(x + wd / 2, base - h + 108, sub[1], 30, "#fff" if mult > 2 else INK, 800, ls=2))
    b = [bg((700, 800, TEAL), 5, .24), f'<rect x="100" y="{base}" width="880" height="22" rx="11" fill="#0d1230"/><rect x="100" y="{base}" width="880" height="6" rx="3" fill="#25306a"/>',
         kicker("THE PAYOFF"),
         rich(W / 2, 385, [("SAME COMPANY.", "#fff")], 80, 900, fit=820), rich(W / 2, 478, [("SAME GROWTH.", "#fff")], 80, 900, fit=760),
         bar(190, 270, 1.4, "#6c7aa6", "#4a577f", "#a8b3d6", "1.4x", ("$100M IN", "$140M OUT")),
         bar(570, 300, 2.75, TEAL, TEAL_D, TEAL_L, "2.75x", ("$40M IN", "$110M OUT")),
         T(325, 1228, "ALL CASH", 36, "#cdd3ee", 800, ls=4), T(720, 1228, "WITH DEBT", 36, TEAL_L, 800, ls=4),
         chip("ILLUSTRATIVE · NO INTEREST, FEES OR TAXES", 1282), caption(["2.75X", "THEIR MONEY"], 0, 1420)]
    return svg("".join(b), BASE_DEFS)


def f6():
    cx = 400
    pill_w = 800
    b = [bg((520, 900, ROSE), 6, .3), ground(1150),
         kicker("THE CATCH", ROSE_L),
         rich(W / 2, 385, [("IF PROFITS DRY UP,", "#fff")], 76, 900, fit=860),
         rich(W / 2, 478, [("LENDERS TAKE ", "#fff"), ("THE KEYS", ROSE_L)], 76, 900, fit=860),
         building(cx, 1150, 340, 370, dark=True, rows=5, cols=3),
         weight(cx, 1150 - 370 - 22, 240, 150, "$30M", "DEBT"),
         bank(830, 1150, 190),
         f'<g transform="translate(615,930) rotate(-24)"><circle cx="0" cy="0" r="46" fill="{GOLD_D}"/><circle cx="-3" cy="-3" r="40" fill="{GOLD}"/><circle cx="-4" cy="-4" r="16" fill="{BG1}"/>'
         f'<rect x="38" y="-12" width="150" height="24" rx="8" fill="{GOLD}"/><rect x="38" y="6" width="150" height="8" rx="4" fill="{GOLD_D}"/>'
         f'<rect x="130" y="12" width="20" height="36" rx="5" fill="{GOLD}"/><rect x="164" y="12" width="20" height="28" rx="5" fill="{GOLD}"/></g>',
         arrow(520, 1010, 700, 1060, 600, 1060, ROSE_L, 8, "2 14"),
         host(170, 1070, 62, "worried"),
         f'<rect x="{W / 2 - pill_w / 2}" y="1190" width="{pill_w}" height="84" rx="42" fill="{YEL}"/><rect x="{W / 2 - pill_w / 2}" y="1244" width="{pill_w}" height="30" rx="15" fill="{YEL_D}"/>'
         + T(W / 2, 1246, "FOLLOW · HOW DEALS REALLY WORK", 36, INK, 900, ls=1, fit=740),
         caption(["LENDERS", "TAKE THE", "KEYS"], 2, 1420)]
    return svg("".join(b), BASE_DEFS)


FRAMES = {"01_hook": f1, "02_recipe": f2, "03_twist": f3, "04_five_years": f4, "05_payoff": f5, "06_catch_cta": f6}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in FRAMES.items():
        (OUT / f"{name}.svg").write_text(fn())
        print("wrote", name)
    for name, fn in styles_alt.VARIANTS.items():
        (OUT / f"{name}.svg").write_text(fn())
        print("wrote", name)
