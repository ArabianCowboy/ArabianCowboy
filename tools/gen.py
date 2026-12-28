#!/usr/bin/env python3
"""Generates every SVG used by the profile README.

All assets are self-contained (no external fonts, scripts or requests), so the
profile never depends on a third-party service being up.
Run:  python3 tools/gen.py   (writes into ./assets)
"""
import os
import sys
from html import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,'Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

BG0, BG1, PANEL, LINE = "#07090d", "#0e1117", "#0f141d", "#1e2632"
TEXT, MUTE, DIM = "#e6edf3", "#93a1b3", "#5b6778"
TEAL, SKY, VIOLET, GOLD = "#2dd4bf", "#38bdf8", "#a78bfa", "#e3b341"
TRI = [TEAL, SKY, VIOLET]

BASE_CSS = f"""
text{{font-family:{SANS}}}
.m{{font-family:{MONO}}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
"""
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def write(name, body):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(body.strip() + "\n")
    print("wrote", name, len(body))


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def svg(w, h, title, inner, css="", desc=""):
    d = f"<desc>{esc(desc)}</desc>" if desc else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>{d}
<style>{BASE_CSS}{css}{REDUCED}</style>
{inner}
</svg>"""


# ───────────────────────────── HERO ─────────────────────────────
def hero():
    W, H = 900, 340
    vx, vy = 450, 226
    vlines = "".join(f'<line x1="{vx}" y1="{vy}" x2="{xb}" y2="{H}"/>' for xb in range(-1470, 2371, 120))
    ys = [vy + 124 * (0.74 ** (8 - k)) for k in range(0, 10)]
    hlines = "".join(
        f'<line x1="0" x2="{W}" y1="0" y2="0"><animateTransform attributeName="transform" type="translate" '
        f'from="0 {ys[k]:.2f}" to="0 {ys[k+1]:.2f}" dur="2.8s" repeatCount="indefinite"/></line>'
        for k in range(0, 9)
    )

    # signal field
    fx0, fy0, cols, rows, sp, T = 604, 86, 12, 7, 20, 6.0
    travel = (cols - 1) * sp + 24
    flagged = {(3, 2), (8, 4), (10, 1)}
    field = ""
    for c in range(cols):
        delay = (12 + sp * c) / travel * T
        dots = "".join(
            f'<circle cx="{fx0 + c*sp}" cy="{fy0 + r*sp}" r="2.3"/>' for r in range(rows) if (c, r) not in flagged
        )
        field += f'<g class="col" style="animation-delay:{delay:.2f}s">{dots}</g>'
    flags = ""
    for (c, r) in sorted(flagged):
        delay = (12 + sp * c) / travel * T
        x, y = fx0 + c * sp, fy0 + r * sp
        flags += (
            f'<circle cx="{x}" cy="{y}" r="2.1" fill="{DIM}" opacity=".5"/>'
            f'<g class="flag" style="animation-delay:{delay:.2f}s">'
            f'<circle class="ring" cx="{x}" cy="{y}" r="4" fill="none" stroke="{GOLD}" stroke-width="1.2"/>'
            f'<circle class="ring r2" cx="{x}" cy="{y}" r="4" fill="none" stroke="{GOLD}" stroke-width="1"/>'
            f'<circle cx="{x}" cy="{y}" r="3.4" fill="{GOLD}"/></g>'
        )
    bx0, by0, bx1, by1 = 586, 68, 842, 224
    k = 12
    brackets = (
        f'<path d="M{bx0} {by0+k}V{by0}H{bx0+k} M{bx1-k} {by0}H{bx1}V{by0+k} '
        f'M{bx1} {by1-k}V{by1}H{bx1-k} M{bx0+k} {by1}H{bx0}V{by1-k}" fill="none" stroke="{DIM}" stroke-width="1.2"/>'
    )

    roles = [
        "Director, Medication Error Department · SFDA",
        "Head of the AI Team, Drug Sector · SFDA",
        "Chair, ISoP AI in Pharmacovigilance SIG",
        "Member, ICMRA AI Steering Committee",
    ]
    role_el = "".join(
        f'<text class="m role r{i}" x="76" y="214" font-size="13.5" fill="{MUTE}" style="animation-delay:{i*4}s">{esc(t)}</text>'
        for i, t in enumerate(roles)
    )

    chips, cx = "", 56
    for label, col in [("PharmD", TEAL), ("MSc Applied AI", SKY), ("PhD Computing · in progress", VIOLET)]:
        w = int(len(label) * 7.3 + 34)
        chips += (
            f'<g transform="translate({cx} 240)"><rect width="{w}" height="28" rx="14" fill="{BG1}" fill-opacity=".85" stroke="{LINE}"/>'
            f'<circle cx="15" cy="14" r="3" fill="{col}"/>'
            f'<text class="m" x="26" y="18.5" font-size="11.5" fill="{TEXT}">{esc(label)}</text></g>'
        )
        cx += w + 10

    css = f"""
.col{{fill:{MUTE};opacity:.36;animation:scan {T}s linear infinite}}
@keyframes scan{{0%{{opacity:1}}14%{{opacity:.36}}100%{{opacity:.36}}}}
.flag{{opacity:0;animation:flag {T}s linear infinite}}
@keyframes flag{{0%{{opacity:0}}2%{{opacity:1}}86%{{opacity:1}}100%{{opacity:0}}}}
.ring{{transform-box:fill-box;transform-origin:center;animation:ring 1.8s ease-out infinite}}
.r2{{animation-delay:.9s}}
@keyframes ring{{from{{transform:scale(1);opacity:.9}}to{{transform:scale(4.4);opacity:0}}}}
.beam{{animation:beam {T}s linear infinite}}
@keyframes beam{{from{{transform:translateX(0)}}to{{transform:translateX({travel}px)}}}}
.role{{opacity:0;animation:role 16s infinite}}
@keyframes role{{0%{{opacity:0;transform:translateY(8px)}}3%,22%{{opacity:1;transform:none}}25%,100%{{opacity:0;transform:translateY(-8px)}}}}
.g1{{animation:drift 16s ease-in-out infinite alternate}}
.g2{{animation:drift 20s ease-in-out infinite alternate-reverse}}
@keyframes drift{{from{{transform:translate(-18px,8px)}}to{{transform:translate(22px,-10px)}}}}
.in1{{animation:up .9s cubic-bezier(.2,.7,.2,1) both}}
.in2{{animation:up .9s .15s cubic-bezier(.2,.7,.2,1) both}}
.in3{{animation:up .9s .3s cubic-bezier(.2,.7,.2,1) both}}
.in4{{animation:up .9s .45s cubic-bezier(.2,.7,.2,1) both}}
.live{{animation:blink 1.6s ease-in-out infinite}}
.sheen{{animation:sheen 5s linear infinite}}
@keyframes sheen{{from{{transform:translateX(-200px)}}to{{transform:translateX({W+200}px)}}}}
@media (prefers-reduced-motion:reduce){{.r0{{opacity:1}}.flag{{opacity:1}}}}
"""
    inner = f"""
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f1522"/><stop offset=".55" stop-color="{BG1}"/><stop offset="1" stop-color="{BG0}"/></linearGradient>
<linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SKY}"/><stop offset=".55" stop-color="#818cf8"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<radialGradient id="gt"><stop offset="0" stop-color="{TEAL}" stop-opacity=".26"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
<radialGradient id="gv"><stop offset="0" stop-color="#6366f1" stop-opacity=".26"/><stop offset="1" stop-color="#6366f1" stop-opacity="0"/></radialGradient>
<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset=".66" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="floor"><rect width="{W}" height="{H}" fill="url(#fl)"/></mask>
<linearGradient id="bm" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset="1" stop-color="{TEAL}" stop-opacity=".22"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<clipPath id="fclip"><rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}"/></clipPath>
</defs>
<g clip-path="url(#clip)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<circle class="g1" cx="770" cy="300" r="300" fill="url(#gt)"/>
<circle class="g2" cx="90" cy="10" r="280" fill="url(#gv)"/>
<g mask="url(#floor)" stroke="{TEAL}" stroke-width="1" opacity=".22">{vlines}{hlines}</g>

<g class="in4">
<text class="m" x="{bx0}" y="{by0-10}" font-size="9.5" letter-spacing="1.6" fill="{DIM}">SIGNAL DETECTION</text>
<circle class="live" cx="{bx1-38}" cy="{by0-13.5}" r="2.6" fill="{TEAL}"/>
<text class="m" x="{bx1}" y="{by0-10}" font-size="9.5" letter-spacing="1.6" fill="{TEAL}" text-anchor="end">LIVE</text>
{brackets}
{field}
<g clip-path="url(#fclip)"><g class="beam">
<rect x="{fx0-12-46}" y="{by0+6}" width="46" height="{by1-by0-12}" fill="url(#bm)"/>
<rect x="{fx0-12}" y="{by0+6}" width="1.4" height="{by1-by0-12}" fill="{TEAL}"/>
</g></g>
{flags}
</g>

<g class="in1">
<circle class="live" cx="60" cy="69.5" r="3.2" fill="{TEAL}"/>
<text class="m" x="74" y="74" font-size="12" letter-spacing="3.2" fill="{TEAL}">AI &amp; HEALTHCARE ARCHITECT</text>
</g>
<text class="in2" x="54" y="136" font-size="52" font-weight="700" letter-spacing="-1.3" fill="#f4f7fb">Mohammed Fouda</text>
<text class="in3" x="56" y="176" font-size="21" font-weight="600" fill="url(#hl)">AI in Pharmacovigilance &amp; Drug Safety</text>
<g class="in4">
<text class="m" x="56" y="214" font-size="13.5" fill="{TEAL}">›</text>
{role_el}
{chips}
<text class="m" x="56" y="312" font-size="11.5" letter-spacing=".6" fill="{MUTE}">aifoudahub.com</text>
<text x="844" y="313" font-size="16" fill="{MUTE}" text-anchor="end">د. محمد فودة</text>
</g>

<rect x="0" y="{H-4}" width="{W/3}" height="4" fill="{TEAL}"/>
<rect x="{W/3}" y="{H-4}" width="{W/3}" height="4" fill="{SKY}"/>
<rect x="{2*W/3}" y="{H-4}" width="{W/3}" height="4" fill="{VIOLET}"/>
<rect class="sheen" x="0" y="{H-4}" width="200" height="4" fill="url(#sh)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="17.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
"""
    write("hero.svg", svg(W, H, "Mohammed Fouda — AI in Pharmacovigilance & Drug Safety", inner, css,
                          "Animated banner: a dot matrix of case reports is scanned for safety signals; flagged signals pulse in gold."))


# ───────────────────────────── LINK PILLS ─────────────────────────────
def pills():
    items = [("portfolio", "Portfolio", TEAL), ("linkedin", "LinkedIn", SKY), ("scholar", "Google Scholar", VIOLET),
             ("orcid", "ORCID", TEAL), ("x", "X / Twitter", SKY), ("email", "Email", VIOLET)]
    for slug, label, col in items:
        w = int(len(label) * 7.9 + 58)
        inner = f"""
<rect x=".5" y=".5" width="{w-1}" height="35" rx="17.5" fill="{BG1}" stroke="{LINE}"/>
<circle class="d" cx="18" cy="18" r="3.2" fill="{col}"/>
<text class="m" x="30" y="22.5" font-size="12.5" fill="{TEXT}">{esc(label)}</text>
<text class="m a" x="{w-22}" y="22.5" font-size="12.5" fill="{col}">↗</text>
"""
        css = ".d{animation:blink 2.4s ease-in-out infinite}"
        write(f"link-{slug}.svg", svg(w, 36, label, inner, css))


# ───────────────────────────── METRICS ─────────────────────────────
def metrics():
    W, H, gap = 900, 118, 14
    data = [("9", "AI tools shipped", TEAL), ("8+", "Publications", SKY), ("17", "Years experience", VIOLET), ("15+", "AI team members led", GOLD)]
    tw = (W - gap * 3) / 4
    tiles = ""
    for i, (num, label, col) in enumerate(data):
        x = i * (tw + gap)
        tiles += f"""
<g transform="translate({x:.1f} 0)">
<rect x=".5" y=".5" width="{tw-1:.1f}" height="{H-1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>
<g class="n" style="animation-delay:{i*.12:.2f}s">
<text x="22" y="62" font-size="42" font-weight="700" letter-spacing="-1" fill="{col}">{esc(num)}</text>
<text class="m" x="22" y="90" font-size="10.5" letter-spacing="1.4" fill="{MUTE}">{esc(label.upper())}</text>
</g>
<rect class="u" style="animation-delay:{.3+i*.12:.2f}s" x="22" y="100" width="{tw-44:.1f}" height="2" rx="1" fill="{col}" opacity=".55"/>
<circle class="p" style="animation-delay:{i*.5:.1f}s" cx="{tw-24:.1f}" cy="24" r="3" fill="{col}"/>
</g>"""
    css = """
.n{animation:up .8s cubic-bezier(.2,.7,.2,1) both}
.u{transform-box:fill-box;transform-origin:left center;animation:draw 1.1s cubic-bezier(.2,.7,.2,1) both}
@keyframes draw{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.p{animation:blink 2.2s ease-in-out infinite}
"""
    write("metrics.svg", svg(W, H, "9 AI tools shipped · 8+ publications · 17 years experience · 15+ person AI team led", tiles, css))


# ───────────────────────────── SECTION HEADERS ─────────────────────────────
def headers():
    items = [("about", "01", "The intersection of compliance & code", TEAL),
             ("tools", "02", "Regulatory AI, shipped", SKY),
             ("oss", "03", "Open source", VIOLET),
             ("research", "04", "Selected research", TEAL),
             ("recognition", "05", "Where the work has been tested", SKY),
             ("stack", "06", "Trusted stack", VIOLET)]
    W, H = 900, 60
    for slug, idx, title, col in items:
        inner = f"""
<defs><linearGradient id="l" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{col}" stop-opacity=".9"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>
<radialGradient id="r"><stop offset="0" stop-color="{col}" stop-opacity=".16"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BG1}"/>
<circle cx="40" cy="30" r="150" fill="url(#r)"/>
<rect x="0" y="{H-2}" width="{W}" height="2" fill="url(#l)"/>
<rect class="gl" x="0" y="{H-2}" width="160" height="2" fill="url(#g)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="11.5" fill="none" stroke="{LINE}"/>
<rect x="18" y="17" width="44" height="26" rx="6" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".55"/>
<text class="m" x="40" y="34.5" font-size="12.5" font-weight="700" fill="{col}" text-anchor="middle">{idx}</text>
<text x="78" y="37.5" font-size="21" font-weight="700" letter-spacing="-.3" fill="#f4f7fb">{esc(title)}</text>
<text class="m" x="{W-22}" y="35" font-size="10" letter-spacing="2" fill="{DIM}" text-anchor="end">{idx} / 06</text>
"""
        css = f".gl{{animation:gl 4.5s linear infinite}}@keyframes gl{{from{{transform:translateX(-160px)}}to{{transform:translateX({W}px)}}}}"
        write(f"h-{slug}.svg", svg(W, H, title, inner, css))


# ───────────────────────────── PROJECT CARDS ─────────────────────────────
def icon(kind, col):
    def st(stroke=col, fill="none"):
        return f'fill="{fill}" stroke="{stroke}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    s = st()
    if kind == "bars":
        return "".join(
            f'<rect class="ic gr" style="animation-delay:{i*.25}s" x="2" y="{6+i*11}" width="{w}" height="6" rx="3" fill="{col}" opacity="{o}"/>'
            for i, (w, o) in enumerate([(36, 1), (26, .7), (15, .45)]))
    if kind == "docs":
        return (f'<rect x="3" y="5" width="17" height="24" rx="3" {s} opacity=".55"/>'
                f'<rect x="17" y="11" width="17" height="24" rx="3" {st(fill=PANEL)}/>'
                f'<path class="ic dr" d="M21.5 23.5l3.5 3.5 6-7" {st(GOLD)} pathLength="1" stroke-dasharray="1"/>')
    if kind == "radar":
        return (f'<circle cx="20" cy="20" r="2.6" fill="{col}"/>' + "".join(
            f'<circle class="ic rp" style="animation-delay:{i*.5}s" cx="20" cy="20" r="{r}" {s}/>' for i, r in enumerate([7, 12, 17])))
    if kind == "pulse":
        return (f'<path class="ic dr2" d="M1 24h8l5-15 6 24 5-14 3 5h11" {s} pathLength="1" stroke-dasharray="1"/>'
                f'<circle class="ic bl" cx="14" cy="9" r="2.8" fill="{GOLD}"/>')
    if kind == "chat":
        return (f'<path d="M5 8h30a3 3 0 013 3v15a3 3 0 01-3 3H17l-8 7v-7H5a3 3 0 01-3-3V11a3 3 0 013-3z" {s}/>' + "".join(
            f'<circle class="ic bl" style="animation-delay:{i*.3}s" cx="{12+i*8}" cy="18.5" r="2" fill="{col}"/>' for i in range(3)))
    if kind == "packs":
        return (f'<rect x="3" y="6" width="14" height="28" rx="3" {s}/><rect x="23" y="6" width="14" height="28" rx="3" {s}/>'
                f'<path d="M7 14h6M27 14h6" {s} opacity=".6"/>'
                f'<rect class="ic sc" x="0" y="6" width="40" height="1.6" fill="{GOLD}"/>')
    if kind == "feed":
        return (f'<path d="M3 11h24M3 20h30M3 29h18" {s}/>'
                f'<circle class="ic bl" cx="35" cy="11" r="2.8" fill="{GOLD}"/>')
    if kind == "cite":
        return (f'<path d="M3 10h20M3 19h14M3 28h24" {s} opacity=".6"/>'
                f'<g class="ic bl"><rect x="21" y="12.5" width="17" height="13" rx="3" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="1.2"/>'
                f'<text class="m" x="29.5" y="22.6" font-size="9" font-weight="700" fill="{col}" text-anchor="middle">1</text></g>')
    if kind == "lens":
        return (f'<path d="M3 10h34M3 19h34M3 28h34" {s} opacity=".45"/>'
                f'<g class="ic ln"><circle cx="12" cy="19" r="8" fill="{PANEL}" stroke="{col}" stroke-width="1.7"/>'
                f'<path d="M18 25l5 5" {s}/><path d="M8 19h8" {st(GOLD)}/></g>')
    return ""


ICON_CSS = """
.gr{transform-box:fill-box;transform-origin:left center;animation:gr 3.6s ease-in-out infinite}
@keyframes gr{0%,100%{transform:scaleX(.35)}50%{transform:scaleX(1)}}
.dr{animation:dr 3.2s ease-in-out infinite}
@keyframes dr{0%,15%{stroke-dashoffset:1}50%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:1}}
.dr2{animation:dr2 3.4s linear infinite}
@keyframes dr2{0%{stroke-dashoffset:1}60%,90%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}
.rp{animation:rp 2s ease-in-out infinite}
@keyframes rp{0%,100%{opacity:.2}40%{opacity:1}}
.bl{animation:blink 1.5s ease-in-out infinite}
.sc{animation:sc 2.6s ease-in-out infinite alternate}
@keyframes sc{from{transform:translateY(0)}to{transform:translateY(27px)}}
.ln{animation:ln 4s ease-in-out infinite alternate}
@keyframes ln{from{transform:translateX(0)}to{transform:translateX(14px)}}
.top{animation:top 4s linear infinite}
@keyframes top{from{transform:translateX(-90px)}to{transform:translateX(290px)}}
"""

PROJECTS = [
    ("aiprio", "AiPrio", "Ranks requests for AI automation by weighted priority, with heat maps and PDF reports.", "Flask · Data Viz", "bars", True),
    ("benchvision", "BenchVision", "Accelerated benchmarking of regulatory documents against gold standards.", "PDF · Flask", "docs", False),
    ("falconreg", "FalconReg", "Instant similarity search across thousands of SPC documents.", "FAISS · TF-IDF · SPC", "radar", False),
    ("signal-sight", "Signal Sight", "Streamlined signal detection with multi-agent analysis and visualization.", "Flask · LangChain", "pulse", True),
    ("qppv", "QPPV Smart Assistance", "Intelligent support for QPPVs with historical context retrieval.", "FAISS · Hybrid", "chat", False),
    ("artguard", "ArtGuard", "AI-powered detection of look-alike medication packaging errors.", "Vision · Dropzone", "packs", True),
    ("sfda-scraper", "SFDA Scraper", "Real-time intelligence dashboard for monitoring regulatory updates.", "FastAPI · SQLite", "feed", False),
    ("sfda-copilot", "SFDA Copilot", "Smart AI assistant for SFDA regulations and guidance, with a source for every answer.", "Flask · RAG", "cite", True),
    ("spc-insightlens", "SPC InsightLens", "Automated comparison of product characteristics to ensure consistency.", "Flask · TF-IDF · PDF", "lens", True),
]


def cards():
    W, H = 290, 178
    for i, (slug, name, desc, stack, ic, live) in enumerate(PROJECTS):
        col = TRI[i % 3]
        lines = wrap(desc, 37)
        dl = "".join(f'<text x="20" y="{96+j*18}" font-size="12.5" fill="{MUTE}">{esc(l)}</text>' for j, l in enumerate(lines))
        foot = (f'<circle class="bl" cx="23.5" cy="153.5" r="3" fill="{TEAL}"/><text class="m" x="33" y="157.5" font-size="10.5" letter-spacing=".8" fill="{TEXT}">LIVE DEMO</text>'
                if live else f'<circle cx="23.5" cy="153.5" r="3" fill="{DIM}"/><text class="m" x="33" y="157.5" font-size="10.5" letter-spacing=".8" fill="{MUTE}">IN PORTFOLIO</text>')
        inner = f"""
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<linearGradient id="s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="g"><stop offset="0" stop-color="{col}" stop-opacity=".2"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{PANEL}"/>
<circle cx="252" cy="30" r="110" fill="url(#g)"/>
<rect width="{W}" height="2.5" fill="{col}"/>
<rect class="top" style="animation-delay:{i*.35:.2f}s" width="90" height="2.5" fill="url(#s)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="13.5" fill="none" stroke="{LINE}"/>
<text class="m" x="20" y="36" font-size="10" letter-spacing="1.3" fill="{col}">{esc(stack.upper())}</text>
<text x="20" y="68" font-size="19" font-weight="700" letter-spacing="-.2" fill="#f4f7fb">{esc(name)}</text>
{dl}
{foot}
<text class="m" x="{W-20}" y="158" font-size="13" fill="{col}" text-anchor="end">↗</text>
<g transform="translate(232 16) scale(.95)">{icon(ic, col)}</g>
"""
        write(f"card-{slug}.svg", svg(W, H, f"{name} — {desc}", inner, ICON_CSS))


# ───────────────────────────── OPEN SOURCE FEATURE ─────────────────────────────
def oss():
    W, H = 900, 168
    col = VIOLET
    desc = wrap("A bilingual, drafting-first Agent Skill for ready-to-send executive correspondence in Arabic and English, "
                "using Minto Pyramid rigor scaled to message weight.", 84)
    dl = "".join(f'<text x="28" y="{92+j*20}" font-size="14" fill="{MUTE}">{esc(l)}</text>' for j, l in enumerate(desc))
    chips, cx = "", 28
    for label in ["Arabic + English", "Claude Skills", "Codex", "OpenCode", "Antigravity", "MIT"]:
        w = int(len(label) * 6.9 + 22)
        chips += (f'<g transform="translate({cx} 132)"><rect width="{w}" height="22" rx="11" fill="{BG1}" stroke="{LINE}"/>'
                  f'<text class="m" x="{w/2}" y="15" font-size="10.5" fill="{TEXT}" text-anchor="middle">{esc(label)}</text></g>')
        cx += w + 8
    # Minto pyramid motif
    pyr = ""
    px, py = 772, 30
    rows = [[(46, 0, 28)], [(20, 34, 36), (62, 34, 36)], [(0, 68, 32), (36, 68, 32), (72, 68, 32)]]
    for r, row in enumerate(rows):
        for (x, y, w) in row:
            pyr += (f'<rect class="t t{r}" x="{px+x}" y="{py+y}" width="{w}" height="22" rx="5" '
                    f'fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="1.3"/>')
    links = (f'<path d="M{px+60} {py+22}V{py+28}M{px+38} {py+34}V{py+28}H{px+80}V{py+34}'
             f'M{px+38} {py+56}V{py+62}M{px+16} {py+68}V{py+62}H{px+52}V{py+68}M{px+80} {py+56}V{py+62}H{px+88}V{py+68}" '
             f'fill="none" stroke="{col}" stroke-opacity=".55" stroke-width="1.2"/>')
    inner = f"""
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<radialGradient id="g"><stop offset="0" stop-color="{col}" stop-opacity=".2"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>
<linearGradient id="s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{PANEL}"/><circle cx="820" cy="70" r="200" fill="url(#g)"/>
<rect width="{W/3}" height="2.5" fill="{TEAL}"/><rect x="{W/3}" width="{W/3}" height="2.5" fill="{SKY}"/><rect x="{2*W/3}" width="{W/3}" height="2.5" fill="{VIOLET}"/>
<rect class="sw" width="160" height="2.5" fill="url(#s)"/></g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="13.5" fill="none" stroke="{LINE}"/>
<text class="m" x="28" y="36" font-size="10.5" letter-spacing="1.6" fill="{col}">AGENT SKILL · PUBLIC REPOSITORY</text>
<text class="m" x="28" y="66" font-size="20" font-weight="700" fill="#f4f7fb">minto-executive-communication</text>
{dl}
{chips}
{links}{pyr}
<text class="m" x="{W-28}" y="148" font-size="11" letter-spacing=".8" fill="{col}" text-anchor="end">VIEW REPO ↗</text>
"""
    css = f"""
.t{{animation:t 3.6s ease-in-out infinite}}
.t1{{animation-delay:.5s}}.t2{{animation-delay:1s}}
@keyframes t{{0%,100%{{fill-opacity:.1}}25%{{fill-opacity:.6}}55%{{fill-opacity:.1}}}}
.sw{{animation:sw 5s linear infinite}}@keyframes sw{{from{{transform:translateX(-160px)}}to{{transform:translateX({W}px)}}}}
"""
    write("card-minto.svg", svg(W, H, "minto-executive-communication — a bilingual, drafting-first Agent Skill for executive correspondence in Arabic and English", inner, css))


# ───────────────────────────── PUBLICATIONS ─────────────────────────────
PUBS = [
    ("signal-detection", "2025", "Signal Detection at SFDA: A Comprehensive Analysis of Current Practices and Future Directions",
     "Journal of Evaluation in Clinical Practice · 31(3):e70062 · First author", "10.1111/jep.70062"),
    ("adr-patterns", "2025", "Descriptive Study of Adverse Drug Reaction Patterns with Antineoplastic and Immunomodulating Agents "
     "Reported to the National Pharmacovigilance Centre in Saudi Arabia (2018–2020)", "Medicine", "10.1097/MD.0000000000046290"),
    ("isop-24", "2026", "Global Perspective on the Evolution and Future of Pharmacovigilance: Deliverables from the 24th Annual "
     "Meeting of the International Society of Pharmacovigilance", "Drug Safety", "10.1007/s40264-026-01680-8"),
    ("isop-boston", "2026", "9th ISoP Intelligent Automation Boston Seminar — From Innovation to Impact: Building Trustworthy AI "
     "in Pharmacovigilance", "Drug Safety", "10.1007/s40264-026-01660-y"),
]


def pubs():
    W = 900
    for i, (slug, year, title, venue, doi) in enumerate(PUBS):
        col = TRI[i % 3]
        lines = wrap(title, 84)
        H = 66 + len(lines) * 21
        tl = "".join(f'<text x="130" y="{33+j*21}" font-size="15" font-weight="600" fill="{TEXT}">{esc(l)}</text>' for j, l in enumerate(lines))
        vy = 33 + len(lines) * 21 + 6
        inner = f"""
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{PANEL}"/><rect width="3" height="{H}" fill="{col}"/>
<rect class="rn" width="3" height="26" fill="#fff" opacity=".9"/></g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="11.5" fill="none" stroke="{LINE}"/>
<text class="m" x="28" y="36" font-size="19" font-weight="700" fill="{col}">{year}</text>
<text class="m" x="28" y="56" font-size="9" letter-spacing="1" fill="{DIM}">PUBLISHED</text>
{tl}
<text x="130" y="{vy}" font-size="12.5" font-style="italic" fill="{MUTE}">{esc(venue)}</text>
<text class="m" x="{W-24}" y="{vy}" font-size="11" fill="{col}" text-anchor="end">doi:{esc(doi)} ↗</text>
"""
        css = f".rn{{animation:rn 3.4s {i*.4:.1f}s ease-in-out infinite}}@keyframes rn{{from{{transform:translateY(-26px)}}to{{transform:translateY({H}px)}}}}"
        write(f"pub-{slug}.svg", svg(W, H, f"{title}. {venue}, {year}. doi:{doi}", inner, css))


# ───────────────────────────── RECOGNITION ─────────────────────────────
def recognition():
    W, gap = 900, 14
    tw, th = (W - gap) / 2, 104
    H = th * 2 + gap
    data = [
        ("Global AI governance", ["Member, ICMRA AI Steering Committee", "Chair, ISoP AI in Pharmacovigilance SIG"], TEAL),
        ("Medication safety leadership", ["Director, SFDA Medication Error Department", "Names, labeling and packaging — look-alike / sound-alike risk"], SKY),
        ("Award-winning applied AI", ["SDAIA × Stanford Hackathon Champion (first-place ML model)", "The Eye Hackathon — Top 4 Finalist"], VIOLET),
        ("Research & peer review", ["Distinguished project, SFDA Regulatory Research Day 2024", "Reviewer — Pharmacoepidemiology & Drug Safety, Vaccine"], GOLD),
    ]
    tiles = ""
    for i, (title, lines, col) in enumerate(data):
        x, y = (i % 2) * (tw + gap), (i // 2) * (th + gap)
        ll = "".join(
            f'<circle cx="26" cy="{57+j*21}" r="2" fill="{col}"/><text x="38" y="{61.5+j*21}" font-size="12.8" fill="{MUTE}">{esc(l)}</text>'
            for j, l in enumerate(lines))
        tiles += f"""
<g transform="translate({x:.1f} {y:.1f})">
<rect x=".5" y=".5" width="{tw-1:.1f}" height="{th-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>
<rect x="22" y="0" width="54" height="2.5" rx="1" fill="{col}"/>
<text class="m" x="22" y="32" font-size="11" letter-spacing="1.5" fill="{col}">{esc(title.upper())}</text>
{ll}
<circle class="p" style="animation-delay:{i*.4:.1f}s" cx="{tw-22:.1f}" cy="26" r="3" fill="{col}"/>
</g>"""
    css = ".p{animation:blink 2.2s ease-in-out infinite}"
    write("recognition.svg", svg(W, int(H), "Recognition: ICMRA AI Steering Committee member; Chair, ISoP AI in Pharmacovigilance SIG; "
          "Director, SFDA Medication Error Department; SDAIA × Stanford Hackathon Champion; The Eye Hackathon Top 4 Finalist; "
          "Distinguished project, SFDA Regulatory Research Day 2024; Reviewer for Pharmacoepidemiology & Drug Safety and Vaccine", tiles, css))


# ───────────────────────────── STACK MARQUEE ─────────────────────────────
def stack():
    W, H = 900, 52
    items = ["Python", "Flask", "FastAPI", "RAG", "LangChain", "FAISS", "Machine Learning", "Deep Learning", "CNNs", "SQLite"]

    def run(x0):
        out, x = "", x0
        for i, label in enumerate(items):
            w = int(len(label) * 8.1 + 44)
            col = TRI[i % 3]
            out += (f'<g transform="translate({x} 8)"><rect x=".5" y=".5" width="{w-1}" height="35" rx="17.5" fill="{PANEL}" stroke="{LINE}"/>'
                    f'<circle cx="18" cy="18" r="3.2" fill="{col}"/>'
                    f'<text class="m" x="30" y="22.5" font-size="12.5" fill="{TEXT}">{esc(label)}</text></g>')
            x += w + 12
        return out, x - x0

    a, total = run(0)
    b, _ = run(total)
    c, _ = run(total * 2)
    inner = f"""
<defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#f)"/></mask></defs>
<g mask="url(#m)"><g class="mq">{a}{b}{c}</g></g>
"""
    css = f".mq{{animation:mq 30s linear infinite}}@keyframes mq{{from{{transform:translateX(0)}}to{{transform:translateX(-{total}px)}}}}"
    write("stack.svg", svg(W, H, "Stack: " + ", ".join(items), inner, css))


# ───────────────────────────── FOOTER ─────────────────────────────
def footer():
    W, H = 900, 150
    wave = "M0 92 H250 l12 -22 l14 38 l12 -26 l8 10 H520 l12 -22 l14 38 l12 -26 l8 10 H900"
    inner = f"""
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG0}"/></linearGradient>
<linearGradient id="hl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}"/><stop offset=".5" stop-color="{SKY}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<path d="{wave}" fill="none" stroke="{LINE}" stroke-width="1.4"/>
<path class="w" d="{wave}" fill="none" stroke="url(#hl)" stroke-width="1.8" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86"/>
<text x="450" y="52" font-size="23" font-weight="700" letter-spacing="-.3" fill="url(#hl)" text-anchor="middle">Make medications safer — one algorithm at a time.</text>
<text class="m" x="450" y="130" font-size="11" letter-spacing="2.4" fill="{MUTE}" text-anchor="middle">AIFOUDAHUB.COM  ·  SAFETY BY DESIGN</text>
<rect x="0" y="{H-4}" width="{W/3}" height="4" fill="{TEAL}"/><rect x="{W/3}" y="{H-4}" width="{W/3}" height="4" fill="{SKY}"/><rect x="{2*W/3}" y="{H-4}" width="{W/3}" height="4" fill="{VIOLET}"/>
<rect class="sheen" x="0" y="{H-4}" width="200" height="4" fill="url(#sh)"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="17.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
"""
    css = f"""
.w{{animation:w 5s linear infinite}}@keyframes w{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
.sheen{{animation:sheen 5s linear infinite}}@keyframes sheen{{from{{transform:translateX(-200px)}}to{{transform:translateX({W+200}px)}}}}
"""
    write("footer.svg", svg(W, H, "Make medications safer — one algorithm at a time.", inner, css))


if __name__ == "__main__":
    hero(); pills(); metrics(); headers(); cards(); oss(); pubs(); recognition(); stack(); footer()
