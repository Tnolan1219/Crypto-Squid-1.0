"""Blueprint / pixel / papercut versions of the hook frame (same composition as 01_hook) — see content-factory/STYLES.md."""
from __future__ import annotations

import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
SANS = "Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'DejaVu Sans Mono', 'Courier New', monospace"


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")


def T(x, y, s, size, fill, w=800, anchor="middle", ls=0, font=SANS, stroke=None, fit=None, op=1):
    st = f'stroke="{stroke}" stroke-width="{size * 0.16:.1f}" paint-order="stroke" stroke-linejoin="round"' if stroke else ""
    if fit:
        fit = min(fit, 820)
        x = 520 if x == 540 else x
    tl = f'textLength="{fit}" lengthAdjust="spacingAndGlyphs"' if fit else ""
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" opacity="{op}" {st} {tl}>{esc(s)}</text>'


def R(x, y, s, size, parts, font=SANS, w=900, fit=None, anchor="middle"):
    if fit:
        fit = min(fit, 820)
        x = 520 if x == 540 else x
    tl = f'textLength="{fit}" lengthAdjust="spacingAndGlyphs"' if fit else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" {tl}>'
            + "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts) + "</text>")


def svg(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>{body}</svg>'


def caption(cx, y, words, hi, hi_color, fill="#fff", stroke="#05060f", font=SANS, size=78, max_w=840):
    chars = sum(len(w) for w in words) + len(words) - 1
    size = min(size, max_w / (chars * 0.70))
    spans = "".join(f'<tspan fill="{hi_color if i == hi else fill}">{esc(w)}{" " if i < len(words) - 1 else ""}</tspan>' for i, w in enumerate(words))
    return (f'<text x="{cx}" y="{y}" font-family="{font}" font-size="{size:.1f}" font-weight="900" text-anchor="middle" '
            f'stroke="{stroke}" stroke-width="{size * 0.2:.1f}" paint-order="stroke" stroke-linejoin="round">{spans}</text>')


# ─────────────────────────── blueprint ───────────────────────────
def hook_blueprint():
    BG, LINE, CY, GRID, MAJ, YEL = "#0b2a4a", "#e6f6ff", "#7fe7ff", "#12385f", "#1c5590", "#ffe66b"
    defs = (f'<pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="14" stroke="{CY}" stroke-width="2.5" opacity=".75"/></pattern>'
            f'<clipPath id="cut"><rect x="320" y="710" width="198" height="520"/></clipPath>')
    g = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{MAJ if x % 300 == 0 else GRID}" stroke-width="{2 if x % 300 == 0 else 1}"/>' for x in range(0, W + 1, 60))
    g += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{MAJ if y % 300 == 0 else GRID}" stroke-width="{2 if y % 300 == 0 else 1}"/>' for y in range(0, H + 1, 60))
    x0, x1, top, base = 320, 760, 710, 1230
    floors = "".join(f'<line x1="{x0}" y1="{top + k * 520 / 6:.1f}" x2="{x1}" y2="{top + k * 520 / 6:.1f}" stroke="{LINE}" stroke-width="2.5" opacity=".8"/>' for k in range(1, 6))
    wins = "".join(f'<rect x="{560 + c * 62}" y="{top + 26 + r * 520 / 6:.1f}" width="40" height="30" fill="none" stroke="{LINE}" stroke-width="2.5"/>' for r in range(5) for c in range(3))
    body = [g,
            f'<rect x="{x0}" y="{top}" width="440" height="520" fill="{BG}" stroke="{LINE}" stroke-width="6"/>',
            f'<rect x="{x0 - 16}" y="{top - 26}" width="472" height="26" fill="{BG}" stroke="{LINE}" stroke-width="5"/>',
            f'<rect x="{x0}" y="{top}" width="198" height="520" fill="url(#hatch)"/>', floors, wins,
            f'<rect x="{x0 + 160}" y="{base - 110}" width="120" height="110" fill="{BG}" stroke="{LINE}" stroke-width="5"/>',
            f'<rect x="{x0 - 90}" y="{base}" width="620" height="46" fill="url(#hatch)" stroke="{LINE}" stroke-width="4"/>',
            # dimension line
            f'<g stroke="{YEL}" stroke-width="3" fill="none"><line x1="{x1 + 30}" y1="{top - 26}" x2="{x1 + 86}" y2="{top - 26}" stroke-dasharray="8 6"/><line x1="{x1 + 30}" y1="{base}" x2="{x1 + 86}" y2="{base}" stroke-dasharray="8 6"/>'
            f'<line x1="{x1 + 70}" y1="{top - 26}" x2="{x1 + 70}" y2="{base}"/><line x1="{x1 + 58}" y1="{top - 14}" x2="{x1 + 82}" y2="{top - 38}"/><line x1="{x1 + 58}" y1="{base + 12}" x2="{x1 + 82}" y2="{base - 12}"/></g>',
            f'<g transform="translate({x1 + 112},{(top + base) / 2}) rotate(-90)">{T(0, 0, "$100M", 64, YEL, 800, font=MONO, ls=2)}</g>',
            # coin stack, outline only
            "".join(f'<ellipse cx="200" cy="{1230 - i * 26}" rx="74" ry="22" fill="{BG}" stroke="{CY}" stroke-width="4"/>' for i in range(5)),
            f'<line x1="126" y1="{1230 - 4 * 26}" x2="126" y2="{1230}" stroke="{CY}" stroke-width="4"/><line x1="274" y1="{1230 - 4 * 26}" x2="274" y2="{1230}" stroke="{CY}" stroke-width="4"/>',
            f'<line x1="200" y1="{1230 - 4 * 26 - 22}" x2="200" y2="1030" stroke="{CY}" stroke-width="3"/><circle cx="200" cy="1008" r="26" fill="{BG}" stroke="{CY}" stroke-width="4"/>{T(200, 1020, "2", 34, CY, 800, font=MONO)}',
            T(200, 960, "$40M", 54, CY, 800, font=MONO),
            f'<circle cx="270" cy="680" r="26" fill="{BG}" stroke="{LINE}" stroke-width="4"/>{T(270, 692, "1", 34, LINE, 800, font=MONO)}<line x1="296" y1="680" x2="330" y2="700" stroke="{LINE}" stroke-width="3"/>',
            R(540, 360, "", 84, [("HOW DO THEY BUY A", LINE)], font=MONO, w=800, fit=880),
            R(540, 478, "", 108, [("$100M", YEL), (" COMPANY", LINE)], font=MONO, w=800, fit=880),
            R(540, 580, "", 84, [("WITH ONLY ", LINE), ("$40M", CY), ("?", LINE)], font=MONO, w=800, fit=720),
            T(540, 1312, "FIG. 01 · ILLUSTRATIVE · NOT TO SCALE", 26, LINE, 700, ls=3, font=MONO, op=.7),
            caption(520, 1385, ["ONLY", "FORTY", "MILLION?"], 1, CY, font=MONO),
            # title block (decorative, sits in the bottom UI zone)
            f'<g stroke="{LINE}" stroke-width="3" fill="none"><rect x="520" y="1560" width="470" height="150"/><line x1="520" y1="1610" x2="990" y2="1610"/><line x1="760" y1="1610" x2="760" y2="1710"/></g>',
            T(540, 1596, "LEVERAGED BUYOUT — SOURCES", 24, LINE, 700, anchor="start", font=MONO), T(540, 1648, "SHEET 1/6", 24, CY, 700, anchor="start", font=MONO), T(780, 1648, "REV A", 24, CY, 700, anchor="start", font=MONO),
            T(540, 1690, "STYLE: BLUEPRINT", 22, LINE, 700, anchor="start", font=MONO, op=.6)]
    return svg(f'<rect width="{W}" height="{H}" fill="{BG}"/>' + "".join(body), defs)


# ─────────────────────────── pixel ───────────────────────────
class Grid:
    def __init__(self, gw, gh, bg):
        self.gw, self.gh = gw, gh
        self.px = [[bg] * gw for _ in range(gh)]

    def rect(self, x, y, w, h, c):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                if 0 <= xx < self.gw and 0 <= yy < self.gh:
                    self.px[yy][xx] = c

    def disc(self, cx, cy, r, c):
        for yy in range(int(cy - r), int(cy + r) + 1):
            for xx in range(int(cx - r), int(cx + r) + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r + 1 and 0 <= xx < self.gw and 0 <= yy < self.gh:
                    self.px[yy][xx] = c

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            for xx in range(int(cx - rx), int(cx + rx) + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0 and 0 <= xx < self.gw and 0 <= yy < self.gh:
                    self.px[yy][xx] = c

    def text(self, cx, y, s, size, c, outline=None, bold="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", parts=None):
        """1-bit text (no antialiasing). `parts` = [(txt, colour)] to colour runs; otherwise s in colour c."""
        font = ImageFont.truetype(bold, size)
        parts = parts or [(s, c)]
        full = "".join(t for t, _ in parts)
        tw = int(font.getlength(full))
        x = int(cx - tw / 2)
        for t, col in parts:
            im = Image.new("L", (int(font.getlength(t)) + 4, size + 6), 0)
            d = ImageDraw.Draw(im)
            d.fontmode = "1"
            d.text((1, 1), t, font=font, fill=255)
            if outline:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
                    for yy in range(im.height):
                        for xx in range(im.width):
                            if im.getpixel((xx, yy)) and 0 <= x + xx + dx < self.gw and 0 <= y + yy + dy < self.gh:
                                self.px[y + yy + dy][x + xx + dx] = outline
            for yy in range(im.height):
                for xx in range(im.width):
                    if im.getpixel((xx, yy)) and 0 <= x + xx < self.gw and 0 <= y + yy < self.gh:
                        self.px[y + yy][x + xx] = col
            x += int(font.getlength(t))

    def svg(self, scale):
        out = []
        for y, row in enumerate(self.px):
            x = 0
            while x < self.gw:
                c, x2 = row[x], x
                while x2 < self.gw and row[x2] == c:
                    x2 += 1
                out.append(f'<rect x="{x * scale}" y="{y * scale}" width="{(x2 - x) * scale}" height="{scale}" fill="{c}"/>')
                x = x2
        return f'<g shape-rendering="crispEdges">{"".join(out)}</g>'


def hook_pixel():
    S, GW, GH = 6, 180, 320
    BGc, NAVY, BL, BLD, BLL = "#1a1033", "#0f0a24", "#3f8cff", "#2a66c9", "#8ccaff"
    YEL, YELD, GOLD, GOLDD, TEAL, WHITE, INK, ROSE = "#ffe66b", "#c9a82e", "#ffd23f", "#c98f00", "#00d3c0", "#ffffff", "#0d0f24", "#e94560"
    g = Grid(GW, GH, BGc)
    rnd = random.Random(7)
    for _ in range(60):
        g.rect(rnd.randrange(GW), rnd.randrange(GH), 1, 1, rnd.choice(["#3a2a6b", "#5a45a0", "#8a79d6"]))
    g.text(90, 50, "", 13, WHITE, parts=[("HOW DO THEY BUY A", WHITE)])
    g.text(90, 70, "", 16, WHITE, parts=[("$100M", YEL), (" COMPANY", WHITE)])
    g.text(90, 93, "", 13, WHITE, parts=[("WITH ONLY ", WHITE), ("$40M", TEAL), ("?", WHITE)])
    # ground
    g.rect(6, 205, 168, 4, "#2b2060"); g.rect(6, 205, 168, 1, "#4a3a9a")
    # building
    bx, by, bw, bh = 53, 118, 74, 87
    g.rect(bx - 2, by - 5, bw + 4, 6, BLD); g.rect(bx - 2, by - 5, bw - 20, 1, BLL)
    g.rect(bx, by, bw, bh, BL); g.rect(bx + int(bw * .7), by, bw - int(bw * .7), bh, BLD); g.rect(bx, by, int(bw * .7), 1, BLL)
    for r in range(6):
        for c in range(4):
            lit = (r * 7 + c * 3) % 5 != 0
            wx, wy = bx + 6 + c * 16, by + 7 + r * 12
            g.rect(wx, wy, 10, 7, YEL if lit else "#1d2a66")
            if lit:
                g.rect(wx, wy, 10, 1, "#fff6b0")
    g.rect(bx + 30, by + bh - 19, 14, 19, BLD); g.rect(bx + 40, by + bh - 10, 2, 2, YEL)
    # price tag
    g.rect(125, 123, 2, 12, "#c9cde8")
    g.rect(118, 134, 50, 22, YEL); g.rect(118, 152, 50, 4, YELD); g.rect(118, 134, 50, 1, "#fff6b0");     g.text(143, 140, "$100M", 11, INK)
    # coin stack
    for i in range(5):
        yb = 205 - i * 4
        g.ellipse(34, yb - 2, 13, 4, GOLDD); g.rect(21, yb - 6, 26, 5, GOLDD); g.rect(21, yb - 6, 10, 5, GOLD); g.ellipse(34, yb - 6, 13, 4, GOLD)
    g.ellipse(34, 205 - 20 - 6 + 4, 9, 2, GOLDD); g.rect(26, 182, 5, 1, "#fff6b0")
    g.text(34, 158, "$40M", 12, TEAL, outline=BGc)
    g.rect(21, 168, 26, 1, TEAL)
    # host (coin face)
    g.disc(150, 186, 12, GOLDD); g.disc(150, 185, 11, GOLD); g.rect(144, 182, 3, 4, WHITE); g.rect(153, 182, 3, 4, WHITE); g.rect(145, 184, 2, 2, INK); g.rect(154, 184, 2, 2, INK)
    g.rect(149, 191, 3, 3, INK); g.rect(137, 187, 2, 1, ROSE); g.rect(160, 187, 2, 1, ROSE)
    g.text(158, 162, "?", 14, YEL)
    # caption
    g.text(87, 222, "", 12, WHITE, outline=INK, parts=[("ONLY ", WHITE), ("FORTY", YEL), (" MILLION?", WHITE)])
    g.text(90, 242, "", 8, "#8a79d6", parts=[("ILLUSTRATIVE", "#8a79d6")])
    # HUD frame (bottom, decorative)
    g.rect(10, 286, 160, 24, "#2b2060"); g.rect(12, 288, 156, 20, NAVY)
    g.text(90, 292, "LEVEL 1 · BUYOUT", 9, YEL)
    return svg(g.svg(S))


# ─────────────────────────── papercut ───────────────────────────
def hook_papercut():
    CREAM, BROWN, TERRA, MUST, TEAL, TEALD, SAND = "#f4ead8", "#3a2a22", "#c8553d", "#e0a93b", "#2f7f79", "#1f5550", "#e6d3b3"
    defs = ('<filter id="ds" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="9" stdDeviation="8" flood-color="#3a2a22" flood-opacity=".32"/></filter>'
            '<filter id="ds2" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#3a2a22" flood-opacity=".35"/></filter>'
            '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .2  0 0 0 0 .15  0 0 0 0 .1  0 0 0 .09 0"/></filter>')
    hills = (f'<path d="M0,1010 C180,940 330,1060 540,990 S900,930 1080,1000 V1920 H0 Z" fill="{TERRA}" filter="url(#ds)"/>'
             f'<path d="M0,1110 C200,1050 360,1150 560,1090 S920,1040 1080,1100 V1920 H0 Z" fill="{MUST}" filter="url(#ds)"/>'
             f'<path d="M0,1200 C220,1150 380,1230 580,1180 S930,1140 1080,1190 V1920 H0 Z" fill="{TEAL}" filter="url(#ds)"/>')
    x0, top, bw, bh = 320, 700, 440, 530
    wins = "".join(f'<rect x="{x0 + 40 + c * 96}" y="{top + 46 + r * 76}" width="62" height="50" rx="6" fill="{TEALD}"/><rect x="{x0 + 40 + c * 96}" y="{top + 46 + r * 76}" width="62" height="10" rx="5" fill="#0f2f2c" opacity=".6"/>' for r in range(5) for c in range(4))
    building = (f'<g filter="url(#ds)"><rect x="{x0 + 22}" y="{top + 20}" width="{bw}" height="{bh}" rx="14" fill="{TEALD}"/></g>'
                f'<g filter="url(#ds2)"><rect x="{x0}" y="{top}" width="{bw}" height="{bh}" rx="14" fill="{TEAL}"/></g>'
                f'<g filter="url(#ds2)"><rect x="{x0 - 18}" y="{top - 34}" width="{bw + 36}" height="44" rx="12" fill="{MUST}"/></g>{wins}'
                f'<g filter="url(#ds2)"><rect x="{x0 + 170}" y="{top + bh - 120}" width="100" height="120" rx="10" fill="{TERRA}"/></g>')
    tag = (f'<path d="M742,684 Q790,700 800,770" stroke="{BROWN}" stroke-width="4" fill="none"/><g transform="translate(800,770) rotate(8)" filter="url(#ds2)"><rect x="-130" y="0" width="260" height="124" rx="20" fill="{MUST}"/>'
           f'<circle cx="0" cy="24" r="9" fill="{CREAM}"/>{T(0, 96, "$100M", 70, BROWN, 900)}</g>')
    coins = "".join(f'<g filter="url(#ds2)"><ellipse cx="200" cy="{1215 - i * 24}" rx="76" ry="24" fill="{"#f7d46b" if i % 2 == 0 else "#ffe9a3"}" stroke="{BROWN}" stroke-width="3" stroke-opacity=".35"/></g>' for i in range(5))
    body = [f'<rect width="{W}" height="{H}" fill="{CREAM}"/>', f'<g filter="url(#ds)"><circle cx="900" cy="760" r="120" fill="{MUST}" opacity=".0"/></g>', hills, building, tag, coins,
            T(200, 1040, "$40M", 60, TEALD, 900, stroke=CREAM),
            R(540, 360, "", 84, [("HOW DO THEY BUY A", BROWN)], fit=880), R(540, 478, "", 112, [("$100M", TERRA), (" COMPANY", BROWN)], fit=880),
            R(540, 580, "", 84, [("WITH ONLY ", BROWN), ("$40M", TEAL), ("?", BROWN)], fit=720),
            caption(520, 1385, ["ONLY", "FORTY", "MILLION?"], 1, TERRA, fill=BROWN, stroke=CREAM),
            T(540, 1290, "ILLUSTRATIVE NUMBERS", 24, BROWN, 700, ls=4, op=.6),
            f'<rect width="{W}" height="{H}" filter="url(#grain)"/>']
    return svg("".join(body), defs)


VARIANTS = {"hook_alt_blueprint": hook_blueprint, "hook_alt_pixel": hook_pixel, "hook_alt_papercut": hook_papercut}
