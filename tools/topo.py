"""Shared helpers for the topographic ("field survey") profile theme.

Muted palette, marching-squares contour lines, and small SVG text helpers.
Every asset paints its own dark background, so it reads the same in
GitHub's light and dark themes.
"""
import math
from collections import defaultdict
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- palette
BG = "#1b1e1c"        # map ground
PANEL = "#202422"     # plate paper
LINE = "#343b37"      # contour / neatline
LINE_HI = "#4b5650"   # index contour
BONE = "#e4dccb"      # primary text
MUTED = "#9a9585"     # secondary text
FAINT = "#6b6a60"     # tertiary text
SAGE = "#8f9e84"
SAND = "#c9b78f"
CLAY = "#b5806a"
SLATE = "#7f93a3"
MAUVE = "#9c8597"
TEAL = "#6f9590"

SERIF = "Georgia,'Iowan Old Style','Palatino Linotype','Times New Roman',serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def T(x, y, s, size=14, fill=BONE, family=SANS, weight=400, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def label(x, y, s, size=10, fill=MUTED, anchor="start", spacing=2.2, extra=""):
    """Small caps mono label, the voice of the map's annotations."""
    return T(x, y, s.upper(), size, fill, MONO, 400, anchor, f'letter-spacing="{spacing}" {extra}')


def svg(w, h, body, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{escape(title)}</title><defs>{defs}</defs>{body}</svg>')


# ---------------------------------------------------------------- terrain
def gauss_field(nx, ny, step, hills, tilt=(0.0, 0.0)):
    """Height field sampled every `step` px from a list of (x, y, amp, sigma) hills."""
    f = []
    for j in range(ny):
        y = j * step
        row = []
        for i in range(nx):
            x = i * step
            v = tilt[0] * x + tilt[1] * y
            for hx, hy, a, s in hills:
                v += a * math.exp(-((x - hx) ** 2 + (y - hy) ** 2) / (2 * s * s))
            row.append(v)
        f.append(row)
    return f


# corner bits: a=top-left 8, b=top-right 4, c=bottom-right 2, d=bottom-left 1
_CASES = {
    1: [("L", "B")], 2: [("B", "R")], 3: [("L", "R")], 4: [("T", "R")],
    5: [("T", "R"), ("L", "B")], 6: [("T", "B")], 7: [("T", "L")], 8: [("T", "L")],
    9: [("T", "B")], 10: [("T", "L"), ("B", "R")], 11: [("T", "R")], 12: [("L", "R")],
    13: [("B", "R")], 14: [("L", "B")],
}


def contour(field, level, step, ox=0.0, oy=0.0):
    """Marching squares. Returns a list of polylines (lists of (x, y))."""
    ny, nx = len(field), len(field[0])

    def lerp(v0, v1):
        return 0.5 if v1 == v0 else (level - v0) / (v1 - v0)

    def hpt(i, j):  # point on horizontal edge (i,j)-(i+1,j), computed left->right
        t = lerp(field[j][i], field[j][i + 1])
        return (round(ox + (i + t) * step, 2), round(oy + j * step, 2))

    def vpt(i, j):  # point on vertical edge (i,j)-(i,j+1), computed top->bottom
        t = lerp(field[j][i], field[j + 1][i])
        return (round(ox + i * step, 2), round(oy + (j + t) * step, 2))

    segs = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b = field[j][i], field[j][i + 1]
            c, d = field[j + 1][i + 1], field[j + 1][i]
            idx = (a > level) * 8 + (b > level) * 4 + (c > level) * 2 + (d > level)
            if idx in (0, 15):
                continue
            pts = {"T": lambda: hpt(i, j), "B": lambda: hpt(i, j + 1),
                   "L": lambda: vpt(i, j), "R": lambda: vpt(i + 1, j)}
            for e0, e1 in _CASES[idx]:
                segs.append((pts[e0](), pts[e1]()))

    # stitch segments into polylines
    ends = defaultdict(list)
    for k, (p, q) in enumerate(segs):
        ends[p].append(k)
        ends[q].append(k)
    used = [False] * len(segs)

    def grow(line):
        while True:
            tip = line[-1]
            nxt = next((k for k in ends[tip] if not used[k]), None)
            if nxt is None:
                return line
            used[nxt] = True
            p, q = segs[nxt]
            line.append(q if p == tip else p)

    lines = []
    for k, (p, q) in enumerate(segs):
        if used[k]:
            continue
        used[k] = True
        fwd = grow([p, q])
        back = grow([p])
        lines.append(back[::-1] + fwd[1:])
    return lines


def smooth_path(pts, closed=None):
    """Quadratic midpoint smoothing; tiny polylines are dropped."""
    if len(pts) < 3:
        return ""
    if closed is None:
        closed = pts[0] == pts[-1]
    if closed:
        pts = pts[:-1]
        m = [((pts[k][0] + pts[(k + 1) % len(pts)][0]) / 2, (pts[k][1] + pts[(k + 1) % len(pts)][1]) / 2)
             for k in range(len(pts))]
        d = [f"M{m[-1][0]:.1f} {m[-1][1]:.1f}"]
        for k in range(len(pts)):
            d.append(f"Q{pts[k][0]:.1f} {pts[k][1]:.1f} {m[k][0]:.1f} {m[k][1]:.1f}")
        return "".join(d) + "Z"
    d = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for k in range(1, len(pts) - 1):
        mx, my = (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2
        d.append(f"Q{pts[k][0]:.1f} {pts[k][1]:.1f} {mx:.1f} {my:.1f}")
    d.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return "".join(d)


def terrain(field, step, levels, ox=0.0, oy=0.0, color=LINE, index_color=LINE_HI, index_every=4,
            width=1.0, tint=None, tint_opacity=0.045, min_pts=4):
    """Contour lines for every level; optional hypsometric tint (stacked even-odd fills)."""
    out = []
    for n, lv in enumerate(levels):
        lines = [ln for ln in contour(field, lv, step, ox, oy) if len(ln) >= min_pts]
        if not lines:
            continue
        d = "".join(smooth_path(ln) for ln in lines)
        if tint:
            out.append(f'<path d="{d}" fill="{tint}" fill-opacity="{tint_opacity}" fill-rule="evenodd" stroke="none"/>')
        idx = index_every and n % index_every == index_every - 1
        out.append(f'<path d="{d}" fill="none" stroke="{index_color if idx else color}" '
                   f'stroke-width="{width * (1.5 if idx else 1):.2f}" stroke-linejoin="round"/>')
    return "".join(out)


def neatline(x, y, w, h, color=LINE, ticks=24, tick=5):
    """Map frame: border plus graticule ticks along the edges."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{color}" stroke-width="1"/>']
    for k in range(1, ticks):
        tx = x + w * k / ticks
        o.append(f'<path d="M{tx:.1f} {y}v{tick}M{tx:.1f} {y + h}v-{tick}" stroke="{color}" stroke-width="1"/>')
    vt = max(2, round(ticks * h / w))
    for k in range(1, vt):
        ty = y + h * k / vt
        o.append(f'<path d="M{x} {ty:.1f}h{tick}M{x + w} {ty:.1f}h-{tick}" stroke="{color}" stroke-width="1"/>')
    return "".join(o)


def chip_w(s, size=10.5):
    return len(s) * size * 0.62 + 18


def chips(items, x0, y0, maxw, color, size=10.5, gap=7, row_h=26, h=19):
    """Outlined mono chips that flow onto new rows. Returns (svg, bottom_y)."""
    o, x, y = [], x0, y0
    for s in items:
        w = chip_w(s, size)
        if x + w > x0 + maxw and x > x0:
            x, y = x0, y + row_h
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{color}" '
                 f'fill-opacity=".08" stroke="{color}" stroke-opacity=".55"/>')
        o.append(T(x + w / 2, y + h / 2 + size * 0.36, s, size, color, MONO, 400, "middle"))
        x += w + gap
    return "".join(o), y + h
