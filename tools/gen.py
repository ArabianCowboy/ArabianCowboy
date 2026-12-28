#!/usr/bin/env python3
"""Generates every SVG used by the profile README.

Design: a regulatory-document look. Navy ground, vellum type, ruled tables
instead of cards, a three-colour bar as the only recurring mark, and one
animation (the screening matrix in the banner).

Type is converted to outlines, so it looks the same on every device and no
font has to load: Besley (headings), Atkinson Hyperlegible Next (text) and
Amiri (Arabic). All three are SIL Open Font License 1.1.

Setup (once):   cd tools && npm install @fontsource/besley \
                    @fontsource/atkinson-hyperlegible-next @fontsource/amiri
                pip install fonttools brotli uharfbuzz
Run:            python3 tools/gen.py        (writes into ./assets)
"""
import os
import random
import sys
from html import escape as esc
from io import BytesIO

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(HERE, "node_modules", "@fontsource"))

NAVY, RULE = "#0A1A33", "#2B4068"
VEL, SLATE = "#EFE8D8", "#9DABC4"
BRASS, MAL, CAR = "#CDA349", "#2E9C74", "#C4473F"

FONT_FILES = {
    "d5i": "besley/files/besley-latin-500-italic.woff2",
    "d6": "besley/files/besley-latin-600-normal.woff2",
    "d7": "besley/files/besley-latin-700-normal.woff2",
    "t4": "atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-400-normal.woff2",
    "t4i": "atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-400-italic.woff2",
    "t5": "atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-500-normal.woff2",
    "t6": "atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-600-normal.woff2",
    "t7": "atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-700-normal.woff2",
    "ar": "amiri/files/amiri-arabic-700-normal.woff2",
    "arl": "amiri/files/amiri-latin-700-normal.woff2",
}


class Face:
    def __init__(self, path):
        tt = TTFont(path)
        tt.flavor = None
        buf = BytesIO()
        tt.save(buf)
        data = buf.getvalue()
        self.tt = TTFont(BytesIO(data))
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.font = hb.Font(hb.Face(data))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf)
        out = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            if info.codepoint == 0:
                raise ValueError(f"missing glyph for {text!r}")
            out.append((info.codepoint, pos.x_advance, pos.x_offset, pos.y_offset))
        return out


FACES = {k: Face(os.path.join(FONT_DIR, v)) for k, v in FONT_FILES.items()}


class Doc:
    """One SVG file. Glyph outlines are defined once and reused."""

    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.defs, self.ids, self.body, self.css = [], {}, [], ""

    def _glyph(self, fk, gid):
        key = (fk, gid)
        if key not in self.ids:
            face = FACES[fk]
            pen = SVGPathPen(face.glyphs)
            face.glyphs[face.order[gid]].draw(pen)
            self.ids[key] = f"g{len(self.ids)}"
            self.defs.append(f'<path id="{self.ids[key]}" d="{pen.getCommands()}"/>')
        return self.ids[key]

    def measure(self, text, fk, size, track=0):
        face = FACES[fk]
        s = size / face.upm
        return sum(adv for _, adv, _, _ in face.shape(text)) * s + track * len(text)

    def text(self, text, x, y, fk, size, fill=VEL, anchor="start", track=0, opacity=None, cls=None):
        face = FACES[fk]
        s = size / face.upm
        shaped = face.shape(text)
        width = sum(a for _, a, _, _ in shaped) * s + track * len(text)
        if anchor == "end":
            x -= width
        elif anchor == "middle":
            x -= width / 2
        uses, pen_x = [], 0.0
        for gid, adv, xo, yo in shaped:
            if face.order[gid] not in ("space", "uni00A0"):
                gx = pen_x + xo
                yy = f' y="{yo}"' if yo else ""
                uses.append(f'<use href="#{self._glyph(fk, gid)}" x="{gx:.0f}"{yy}/>')
            pen_x += adv + track / s
        extra = (f' opacity="{opacity}"' if opacity is not None else "") + (f' class="{cls}"' if cls else "")
        self.body.append(f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f} -{s:.5f})" fill="{fill}"{extra}>{"".join(uses)}</g>')
        return width

    def wrap(self, text, fk, size, maxw):
        lines, cur = [], ""
        for w in text.split():
            trial = (cur + " " + w).strip()
            if cur and self.measure(trial, fk, size) > maxw:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def add(self, s):
        self.body.append(s)

    def panel(self, radius=4):
        self.add(f'<rect x=".5" y=".5" width="{self.w-1}" height="{self.h-1}" rx="{radius}" fill="{NAVY}" stroke="{RULE}"/>')

    def tribar(self, x, y, seg=26, h=5):
        for i, c in enumerate((MAL, BRASS, CAR)):
            self.add(f'<rect x="{x+i*seg}" y="{y}" width="{seg}" height="{h}" fill="{c}"/>')

    def hair(self, x1, x2, y, heavy=False):
        if heavy:
            self.add(f'<rect x="{x1}" y="{y}" width="{x2-x1}" height="2" fill="{VEL}"/>')
        else:
            self.add(f'<rect x="{x1}" y="{y}" width="{x2-x1}" height="1" fill="{RULE}"/>')

    def save(self, name):
        css = f"<style>{self.css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if self.css else ""
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
               f'role="img" aria-label="{esc(self.title)}">\n<title>{esc(self.title)}</title>\n{css}\n'
               f'<defs>{"".join(self.defs)}</defs>\n' + "\n".join(self.body) + "\n</svg>\n")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(out)
        print(f"{name:34s}{len(out)/1024:6.1f} kB")


# ───────────────────────────── banner ─────────────────────────────
def hero():
    W, H = 900, 366
    d = Doc(W, H, "Mohammed Fouda. AI in pharmacovigilance and drug safety.")
    d.panel()
    d.tribar(44, 40)
    d.text("Mohammed Fouda", 42, 110, "d7", 51)
    # "د. محمد فودة" drawn in visual order; the Arabic subset has no full stop, so it comes from the Latin one
    ax = 44 + d.text("محمد فودة", 44, 154, "ar", 29, BRASS) + d.measure(" ", "ar", 29)
    ax += d.text(".", ax, 154, "arl", 29, BRASS)
    d.text("د", ax, 154, "ar", 29, BRASS)
    d.text("AI in pharmacovigilance and drug safety", 44, 200, "t5", 20)

    L0, L1, R0, R1 = 44, 556, 602, 854
    d.hair(L0, L1, 228, heavy=True)
    d.hair(R0, R1, 228, heavy=True)
    roles = [("Director, Medication Error Department", "SFDA"), ("Head of the AI Team, Drug Sector", "SFDA"),
             ("Chair, AI in Pharmacovigilance SIG", "ISoP"), ("Member, AI Steering Committee", "ICMRA")]
    facts = [("Experience", "17 years"), ("AI tools shipped", "9"), ("Publications", "8+"), ("AI team led", "15+ people")]
    for i in range(4):
        y = 255 + i * 28
        d.text(roles[i][0], L0, y, "t5", 14.5)
        d.text(roles[i][1], L1, y, "t4", 14.5, SLATE, "end")
        d.text(facts[i][0], R0, y, "t4", 14.5, SLATE)
        d.text(facts[i][1], R1, y, "t6", 14.5, VEL, "end")
        if i < 3:
            d.hair(L0, L1, y + 9)
            d.hair(R0, R1, y + 9)

    # screening matrix: every cell is a drug-event pair, three get flagged
    cols, rows, cell, pitch, T = 16, 9, 12, 16, 7.0
    x0, y0 = R0, 40
    travel = cols * pitch
    rnd = random.Random(7)
    flagged = {(4, 2): 0, (9, 6): 1, (13, 3): 2}
    for c in range(cols):
        delay = (c * pitch + cell / 2) / travel * T
        cells = ""
        for r in range(rows):
            if (c, r) in flagged:
                continue
            o = rnd.choice([.07, .07, .10, .10, .14, .18, .24])
            cells += f'<rect x="{x0+c*pitch}" y="{y0+r*pitch}" width="{cell}" height="{cell}" fill="{VEL}" fill-opacity="{o}"/>'
        d.add(f'<g class="col" style="animation-delay:{delay:.2f}s">{cells}</g>')
    for (c, r) in flagged:
        delay = (c * pitch + cell / 2) / travel * T
        x, y = x0 + c * pitch, y0 + r * pitch
        d.add(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{VEL}" fill-opacity=".1"/>'
              f'<g class="flag" style="animation-delay:{delay:.2f}s">'
              f'<rect class="ping" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{cell}" height="{cell}" fill="none" stroke="{BRASS}" stroke-width="1.2"/>'
              f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{BRASS}"/></g>')
    mh = rows * pitch - (pitch - cell)
    d.add(f'<g class="beam"><rect x="{x0-22}" y="{y0-4}" width="22" height="{mh+8}" fill="{VEL}" fill-opacity=".05"/>'
          f'<rect x="{x0-1}" y="{y0-4}" width="1.5" height="{mh+8}" fill="{VEL}"/></g>')
    d.text("Screening drug–event pairs", R0, 206, "t4", 12.5, SLATE)
    d.add(f'<rect x="{R1-70}" y="197" width="9" height="9" fill="{BRASS}"/>')
    d.text("3 flagged", R1, 206, "t5", 12.5, VEL, "end")

    d.css = f"""
.col{{opacity:.6;animation:scan {T}s linear infinite}}
@keyframes scan{{0%{{opacity:1}}10%{{opacity:.6}}100%{{opacity:.6}}}}
.flag{{opacity:0;animation:flag {T}s linear infinite}}
@keyframes flag{{0%{{opacity:0}}1.5%{{opacity:1}}90%{{opacity:1}}100%{{opacity:0}}}}
.ping{{transform-box:fill-box;transform-origin:center;opacity:0;animation:ping {T}s ease-out infinite}}
@keyframes ping{{0%{{opacity:.9;transform:scale(1)}}14%{{opacity:0;transform:scale(2.6)}}100%{{opacity:0;transform:scale(2.6)}}}}
.beam{{animation:beam {T}s linear infinite}}
@keyframes beam{{from{{transform:translateX(0)}}to{{transform:translateX({travel}px)}}}}
@media (prefers-reduced-motion:reduce){{.flag{{opacity:1}}.beam{{opacity:0}}}}
"""
    d.save("hero.svg")


# ───────────────────────────── link buttons ─────────────────────────────
def links():
    for slug, label in [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("scholar", "Google Scholar"),
                        ("orcid", "ORCID"), ("x", "X"), ("email", "Email")]:
        probe = Doc(10, 10, label)
        w = int(round(probe.measure(label, "t5", 14.5) + 40))
        d = Doc(w, 38, label)
        d.panel(3)
        d.text(label, w / 2, 24, "t5", 14.5, VEL, "middle")
        d.save(f"link-{slug}.svg")


# ───────────────────────────── section headings ─────────────────────────────
def headings():
    for slug, title in [("about", "The intersection of compliance and code"), ("tools", "Tools built for regulators"),
                        ("oss", "Open source"), ("research", "Selected research"),
                        ("recognition", "Where the work has been tested")]:
        d = Doc(900, 58, title)
        d.panel()
        d.text(title, 27, 37, "d6", 23)
        d.tribar(872 - 78, 27)
        d.save(f"h-{slug}.svg")


# ───────────────────────────── Thaqib feature ─────────────────────────────
def thaqib():
    W, H = 900, 184
    d = Doc(W, H, "Thaqib (ثاقب). Screens a proposed drug name against the names registered in Saudi Arabia and the "
                  "products under study, to find names that look or sound alike. Live, in beta.")
    d.panel()
    w = d.text("Thaqib", 27, 56, "d7", 32)
    d.text("ثاقب", 27 + w + 16, 56, "ar", 32, BRASS)
    desc = d.wrap("Screens a proposed drug name against the names registered in Saudi Arabia and the products under "
                  "study, to find names that look or sound alike.", "t4", 15.5, 470)
    for i, line in enumerate(desc):
        d.text(line, 28, 88 + i * 22, "t4", 15.5, SLATE)
    d.add(f'<rect x="28" y="148" width="9" height="9" fill="{MAL}"/>')
    w = d.text("Live, in beta", 44, 157, "t5", 13.5)
    d.text("thaqib.aifoudahub.com", 44 + w + 18, 157, "t4", 13.5, SLATE)

    # tall-man lettering: the look-alike pair, with the part that differs set apart
    mx, size = 566, 38
    d.add(f'<rect x="{mx-30}" y="28" width="1" height="{H-56}" fill="{RULE}"/>')
    for row, mid in enumerate(("OXY", "ALA")):
        y = 76 + row * 50
        x = mx
        x += d.text("hydr", x, y, "t7", size, VEL, opacity=.5)
        wm = d.text(mid, x, y, "t7", size, BRASS)
        d.add(f'<rect x="{x:.1f}" y="{y+8}" width="{wm:.1f}" height="2" fill="{BRASS}"/>')
        x += wm
        d.text("zine", x, y, "t7", size, VEL, opacity=.5)
    d.text("Two names that are easy to confuse", mx, 158, "t4", 12.5, SLATE)
    d.save("feature-thaqib.svg")


# ───────────────────────────── tool register ─────────────────────────────
def pictogram(kind):
    def st(w=1.8):
        return f'fill="none" stroke="{BRASS}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    s = st()
    return {
        "bars": f'<path d="M3 9h34M3 20h24M3 31h13" {st(5)}/>',
        "docs": f'<rect x="3" y="4" width="18" height="25" rx="2" {s} opacity=".55"/><rect x="17" y="11" width="18" height="25" rx="2" fill="{NAVY}" stroke="{BRASS}" stroke-width="1.8"/><path d="M21.5 24l3.5 3.5 6-7" {s}/>',
        "radar": f'<circle cx="20" cy="20" r="2.6" fill="{BRASS}"/><circle cx="20" cy="20" r="8" {s}/><circle cx="20" cy="20" r="14" {s} opacity=".6"/><circle cx="20" cy="20" r="18.5" {s} opacity=".3"/>',
        "pulse": f'<path d="M1 24h8l5-15 6 24 5-14 3 5h11" {s}/>',
        "chat": f'<path d="M5 7h30a3 3 0 013 3v15a3 3 0 01-3 3H17l-8 7v-7H5a3 3 0 01-3-3V10a3 3 0 013-3z" {s}/><path d="M11 17.5h18" {st(3.4)} stroke-dasharray=".1 8"/>',
        "packs": f'<rect x="3" y="5" width="14" height="30" rx="2" {s}/><rect x="23" y="5" width="14" height="30" rx="2" {s}/><path d="M7 13h6M27 13h6" {s} opacity=".6"/><path d="M0 22h40" {st(1.2)}/>',
        "feed": f'<path d="M3 10h24M3 20h34M3 30h18" {s}/><circle cx="35" cy="10" r="2.6" fill="{BRASS}"/>',
        "cite": f'<path d="M3 10h14M3 20h10M3 30h22" {s} opacity=".6"/><rect x="22" y="6" width="15" height="15" rx="2" {s}/><path d="M28.5 10.5l1.5-1v8" {st(1.5)}/>',
        "lens": f'<path d="M3 9h34M3 31h34" {s} opacity=".5"/><circle cx="17" cy="20" r="8.5" fill="{NAVY}" stroke="{BRASS}" stroke-width="1.8"/><path d="M23.5 26.5l6 6" {s}/><path d="M13 20h8" {s}/>',
    }[kind]


TOOLS = [
    ("aiprio", "AiPrio", "Ranks requests for AI automation by weighted priority, with heat maps and PDF reports.", "Flask, data viz", "bars", True),
    ("benchvision", "BenchVision", "Accelerated benchmarking of regulatory documents against gold standards.", "PDF, Flask", "docs", False),
    ("falconreg", "FalconReg", "Instant similarity search across thousands of SPC documents.", "FAISS, TF-IDF", "radar", False),
    ("signal-sight", "Signal Sight", "Streamlined signal detection with multi-agent analysis and visualization.", "Flask, LangChain", "pulse", True),
    ("qppv", "QPPV Smart Assistance", "Intelligent support for QPPVs with historical context retrieval.", "FAISS, hybrid retrieval", "chat", False),
    ("artguard", "ArtGuard", "AI-powered detection of look-alike medication packaging errors.", "Computer vision", "packs", True),
    ("sfda-scraper", "SFDA Scraper", "Real-time intelligence dashboard for monitoring regulatory updates.", "FastAPI, SQLite", "feed", False),
    ("sfda-copilot", "SFDA Copilot", "Smart AI assistant for SFDA regulations and guidance, with a source for every answer.", "Flask, RAG", "cite", True),
    ("spc-insightlens", "SPC InsightLens", "Automated comparison of product characteristics to ensure consistency.", "Flask, TF-IDF, PDF", "lens", True),
]


def tools():
    W, H = 900, 72
    for slug, name, desc, method, pic, live in TOOLS:
        d = Doc(W, H, f"{name}. {desc} {'Live demo.' if live else 'In the portfolio.'}")
        d.panel(0)
        d.add(f'<g transform="translate(28 20) scale(.8)">{pictogram(pic)}</g>')
        d.text(name, 80, 31, "d6", 18.5)
        d.text(desc, 80, 54, "t4", 14, SLATE)
        if live:
            w = d.measure("Live demo", "t5", 13.5)
            d.add(f'<rect x="{872-w-15:.1f}" y="22" width="9" height="9" fill="{MAL}"/>')
            d.text("Live demo", 872, 31, "t5", 13.5, VEL, "end")
        else:
            d.text("In portfolio", 872, 31, "t4", 13.5, SLATE, "end")
        d.text(method, 872, 54, "t4i", 13.5, SLATE, "end")
        d.save(f"tool-{slug}.svg")


# ───────────────────────────── open source ─────────────────────────────
def minto():
    W, H = 900, 172
    d = Doc(W, H, "minto-executive-communication. A bilingual, drafting-first Agent Skill for ready-to-send executive "
                  "correspondence in Arabic and English, using Minto Pyramid rigor scaled to message weight.")
    d.panel()
    d.text("minto-executive-communication", 27, 50, "d6", 24)
    desc = d.wrap("A bilingual, drafting-first Agent Skill for ready-to-send executive correspondence in Arabic and "
                  "English, using Minto Pyramid rigor scaled to message weight.", "t4", 15.5, 600)
    for i, line in enumerate(desc):
        d.text(line, 28, 82 + i * 22, "t4", 15.5, SLATE)
    d.text("Works with Claude Skills, Codex, OpenCode and Antigravity. MIT licence.", 28, 146, "t4", 13.5, VEL)
    # the Minto pyramid: one answer, the arguments under it, the evidence under those
    px, py = 728, 34
    s = f'fill="none" stroke="{BRASS}" stroke-width="1.6"'
    d.add(f'<rect x="{px+54}" y="{py}" width="36" height="22" {s}/>'
          f'<rect x="{px+24}" y="{py+40}" width="36" height="22" {s}/><rect x="{px+84}" y="{py+40}" width="36" height="22" {s}/>'
          + "".join(f'<rect x="{px+i*38-4}" y="{py+80}" width="30" height="22" {s} opacity=".7"/>' for i in range(4))
          + f'<path d="M{px+72} {py+22}v9M{px+42} {py+40}v-9h60v9M{px+42} {py+62}v9M{px+11} {py+80}v-9h38v9M{px+102} {py+62}v9M{px+87} {py+80}v-9h38v9" {s} opacity=".7"/>')
    d.save("feature-minto.svg")


# ───────────────────────────── research ─────────────────────────────
PUBS = [
    ("signal-detection", "2025", "Signal Detection at SFDA: A Comprehensive Analysis of Current Practices and Future Directions",
     "Journal of Evaluation in Clinical Practice, 31(3):e70062. First author.", "10.1111/jep.70062"),
    ("adr-patterns", "2025", "Descriptive Study of Adverse Drug Reaction Patterns with Antineoplastic and Immunomodulating Agents "
     "Reported to the National Pharmacovigilance Centre in Saudi Arabia (2018–2020)", "Medicine", "10.1097/MD.0000000000046290"),
    ("isop-24", "2026", "Global Perspective on the Evolution and Future of Pharmacovigilance: Deliverables from the 24th Annual "
     "Meeting of the International Society of Pharmacovigilance", "Drug Safety", "10.1007/s40264-026-01680-8"),
    ("isop-boston", "2026", "9th ISoP Intelligent Automation Boston Seminar — From Innovation to Impact: Building Trustworthy AI "
     "in Pharmacovigilance", "Drug Safety", "10.1007/s40264-026-01660-y"),
]


def pubs():
    for slug, year, title, venue, doi in PUBS:
        probe = Doc(900, 10, "")
        lines = probe.wrap(title, "t6", 15.5, 720)
        H = 62 + len(lines) * 22
        d = Doc(900, H, f"{title}. {venue} {year}. doi:{doi}")
        d.panel(0)
        d.text(year, 27, 37, "d6", 20)
        for i, line in enumerate(lines):
            d.text(line, 112, 36 + i * 22, "t6", 15.5)
        vy = 36 + len(lines) * 22 + 4
        d.text(venue, 112, vy, "t4i", 13.5, SLATE)
        d.text("doi:" + doi, 872, vy, "t4", 13, SLATE, "end")
        d.save(f"pub-{slug}.svg")


# ───────────────────────────── recognition and stack ─────────────────────────────
def recognition():
    rows = [
        ("Global AI governance", ["Member, ICMRA AI Steering Committee", "Chair, ISoP AI in Pharmacovigilance SIG"]),
        ("Medication safety leadership", ["Director, SFDA Medication Error Department: national evaluation of medication",
                                          "names, labeling and packaging to reduce look-alike and sound-alike risk"]),
        ("Award-winning applied AI", ["SDAIA × Stanford Hackathon Champion, first-place ML model", "The Eye Hackathon, top 4 finalist"]),
        ("Research and peer review", ["Distinguished project, SFDA Regulatory Research Day 2024",
                                      "Reviewer for Pharmacoepidemiology & Drug Safety and for Vaccine"]),
    ]
    rh = 68
    d = Doc(900, rh * len(rows), "Recognition. " + " ".join(f"{t}: {'; '.join(l)}." for t, l in rows))
    d.panel()
    for i, (term, lines) in enumerate(rows):
        y = i * rh
        d.text(term, 27, y + 30, "d6", 16.5)
        for j, line in enumerate(lines):
            d.text(line, 318, y + 29 + j * 21, "t4", 14.5, SLATE if j or i != 1 else SLATE)
        if i < len(rows) - 1:
            d.hair(28, 872, y + rh - 1)
    d.save("recognition.svg")


def stack():
    items = "Python, Flask, FastAPI, RAG, LangChain, FAISS, machine learning, deep learning, CNNs, SQLite"
    d = Doc(900, 82, "Stack: " + items)
    d.panel()
    d.text("Stack", 27, 36, "d6", 16.5)
    for j, line in enumerate(d.wrap(items, "t4", 14.5, 540)):
        d.text(line, 318, 35 + j * 21, "t4", 14.5, SLATE)
    d.save("stack.svg")


# ───────────────────────────── closing ─────────────────────────────
def footer():
    d = Doc(900, 136, "Make medications safer—one algorithm at a time.")
    d.panel()
    d.tribar(44, 36)
    d.text("Make medications safer—one algorithm at a time.", 43, 86, "d5i", 27)
    d.text("aifoudahub.com", 44, 112, "t4", 13.5, SLATE)
    d.save("footer.svg")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".svg"):
            os.remove(os.path.join(OUT, f))
    hero(); links(); headings(); thaqib(); tools(); minto(); pubs(); recognition(); stack(); footer()
