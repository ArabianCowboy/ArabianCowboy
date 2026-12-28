"""Draws the activity matrix in the profile banner. Standard library only,
so the daily refresh job needs nothing installed.

One cell is one day. Days run top to bottom, then left to right; the last
cell is today. The three busiest days are flagged in brass.
"""
import random

VEL, BRASS = "#EFE8D8", "#CDA349"
COLS, ROWS, CELL, PITCH, T = 16, 9, 12, 16, 7.0
X0, Y0 = 602, 40
DAYS = COLS * ROWS
START, END = "<!--matrix:start-->", "<!--matrix:end-->"
SHADES = [0.05, 0.12, 0.20, 0.30, 0.42]


def sample_counts():
    rnd = random.Random(7)
    return [rnd.choice([0, 0, 1, 2, 3, 5, 8, 13]) for _ in range(DAYS)]


def shade(count, cuts):
    if count <= 0:
        return SHADES[0]
    return SHADES[1 + sum(count > c for c in cuts)]


def render(counts):
    counts = ([0] * DAYS + [max(0, int(c)) for c in counts])[-DAYS:]
    active = sorted(c for c in counts if c > 0)
    cuts = [active[len(active) * q // 4] for q in (1, 2, 3)] if active else [0, 0, 0]
    # busiest three days; a tie goes to the more recent day
    ranked = sorted(range(DAYS), key=lambda i: (counts[i], i), reverse=True)
    flagged = {i for i in ranked[:3] if counts[i] > 0}
    travel = COLS * PITCH
    out = []
    for c in range(COLS):
        delay = (c * PITCH + CELL / 2) / travel * T
        cells = "".join(
            f'<rect x="{X0+c*PITCH}" y="{Y0+r*PITCH}" width="{CELL}" height="{CELL}" fill="{VEL}" '
            f'fill-opacity="{shade(counts[c*ROWS+r], cuts)}"/>'
            for r in range(ROWS) if c * ROWS + r not in flagged)
        out.append(f'<g class="col" style="animation-delay:{delay:.2f}s">{cells}</g>')
    for i in sorted(flagged):
        c, r = divmod(i, ROWS)
        delay = (c * PITCH + CELL / 2) / travel * T
        x, y = X0 + c * PITCH, Y0 + r * PITCH
        out.append(
            f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="{VEL}" fill-opacity=".1"/>'
            f'<g class="flag" style="animation-delay:{delay:.2f}s">'
            f'<rect class="ping" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{CELL}" height="{CELL}" '
            f'fill="none" stroke="{BRASS}" stroke-width="1.2"/>'
            f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="{BRASS}"/></g>')
    h = ROWS * PITCH - (PITCH - CELL)
    out.append(f'<g class="beam"><rect x="{X0-22}" y="{Y0-4}" width="22" height="{h+8}" fill="{VEL}" fill-opacity=".05"/>'
               f'<rect x="{X0-1}" y="{Y0-4}" width="1.5" height="{h+8}" fill="{VEL}"/></g>')
    return "\n".join(out)


def splice(svg, block):
    a, b = svg.index(START), svg.index(END)
    return svg[:a + len(START)] + "\n" + block + "\n" + svg[b:]
