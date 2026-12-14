"""Builds the "field survey" SVGs for the profile README.

A muted topographic-map theme: generated contour lines, a trail that links
projects like summits, survey "plates" for each piece of work, and a map
legend for the skills. Original line art only.

    python tools/build_topo_assets.py
"""
import math
from pathlib import Path
from textwrap import wrap

from topo import (BG, BONE, CLAY, FAINT, LINE, LINE_HI, MAUVE, MONO, MUTED, PANEL, SAGE, SAND, SANS, SERIF,
                  SLATE, TEAL, T, chips, gauss_field, label, neatline, svg, terrain)

OUT = Path(__file__).resolve().parent.parent / "assets" / "topo"
ITALIC = 'font-style="italic"'


# ======================================================================= header
def header():
    W, H, step = 1000, 380, 8
    peaks = [  # x, y, name, date
        (560, 252, "Irontronics", "May 2026"),
        (680, 118, "Friday", "Aug 2026"),
        (800, 246, "Debug Odyssey", "Sep 2026"),
        (905, 124, "Lost & Found", "Nov 2026"),
    ]
    hills = [(x, y, 0.95 + 0.15 * k, 52) for k, (x, y, *_ ) in enumerate(peaks)] + [
        (430, 80, .55, 70), (300, 330, .45, 80), (990, 335, .6, 60), (720, 370, .45, 55),
        (620, 20, .4, 45), (140, 50, .35, 90), (90, 330, .3, 70), (735, 185, -.3, 34), (470, 370, .3, 50)]
    field = gauss_field(W // step + 2, H // step + 2, step, hills)
    levels = [0.1 + 0.11 * k for k in range(15)]

    trail = "M560 252 C600 205 636 140 680 118 S760 262 800 246 S868 112 905 124"
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         terrain(field, step, levels, color=LINE, index_color=LINE_HI, tint=SAGE, tint_opacity=.035),
         f'<rect width="600" height="{H}" fill="url(#fade)"/>',
         neatline(16, 16, W - 32, H - 32, LINE_HI, ticks=40),
         f'<path d="{trail}" fill="none" stroke="{CLAY}" stroke-width="1.6" stroke-dasharray="5 5" stroke-linecap="round"/>',
         # traveller on the trail
         f'<g><circle r="9" fill="{SAND}" opacity=".18"/><circle r="3.4" fill="{SAND}"/>'
         f'<animateMotion dur="11s" repeatCount="indefinite" path="{trail}" '
         f'keyPoints="0;1;1" keyTimes="0;.85;1" calcMode="linear"/></g>']
    for x, y, name, date in peaks:
        o.append(f'<path d="M{x} {y - 6} l6 10 h-12 z" fill="{BONE}"/>')
        o.append(label(x, y - 14, name, 9.5, BONE, "middle", 1.8))
        o.append(label(x, y + 21, date, 8.5, FAINT, "middle", 1.5))
    # "you are here" pulse at the latest summit
    px, py = peaks[-1][:2]
    for k in range(2):
        o.append(f'<circle cx="{px}" cy="{py}" r="8" fill="none" stroke="{SAND}" stroke-width="1.2" opacity="0">'
                 f'<animate attributeName="r" values="8;30" dur="3s" begin="{1.5 * k}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".8;0" dur="3s" begin="{1.5 * k}s" repeatCount="indefinite"/></circle>')

    # compass rose
    cx, cy = 936, 318
    o.append(f'<g transform="translate({cx} {cy})"><circle r="22" fill="{BG}" stroke="{LINE_HI}"/>'
             f'<circle r="16" fill="none" stroke="{LINE}" stroke-dasharray="1 3"/>'
             f'<g><path d="M0 -18 L4.5 0 L0 3 L-4.5 0 Z" fill="{SAND}"/><path d="M0 18 L4.5 0 L0 -3 L-4.5 0 Z" fill="{LINE_HI}"/>'
             f'<animateTransform attributeName="transform" type="rotate" values="-6;4;-2;1;-6" dur="9s" repeatCount="indefinite"/></g>'
             + T(0, -27, "N", 10, SAND, SERIF, 700, "middle") + '</g>')

    # text block
    o += [label(48, 64, "Field survey  ·  sheet 01  ·  @Nintrophix", 10, SAND),
          T(44, 152, "Krithiv", 82, BONE, SERIF, 400, extra='letter-spacing="1"'),
          T(44, 232, "Shankar.", 82, SAND, SERIF, 400, extra=f'{ITALIC} letter-spacing="1"'),
          label(48, 272, "B.Tech CSE  ·  SRM IST Ramapuram  ·  CGPA 8.88", 10.5, MUTED, spacing=1.8),
          T(48, 306, "I build software that sees, listens and teaches.", 18, BONE, SERIF, extra=ITALIC),
          label(48, 346, "13.03° N   80.18° E   ·   Chennai, IN", 9, FAINT, spacing=2),
          label(W - 40, 46, "contour interval: one project", 8.5, FAINT, anchor="end", spacing=1.6)]
    defs = (f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".94"/>'
            f'<stop offset=".7" stop-color="{BG}" stop-opacity=".75"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>')
    return svg(W, H, "".join(o), "Krithiv Shankar: I build software that sees, listens and teaches", defs)


# ======================================================================= elevation profile
def noise(k):
    return math.sin(k * 12.9898) * 43758.5453 % 1


def profile():
    W, H = 1000, 404
    base = 258
    stops = [
        ("2022", "PCFL-KFI", "Class 10 · 88.8%"),
        ("2024", "Chinmaya Vidyalaya", "Class 12 · 82.8%"),
        ("Aug 2024", "SRM IST", "B.Tech CSE · CGPA 8.88"),
        ("May 2026", "Irontronics", "Summer intern"),
        ("Aug 2026", "Friday", "Voice assistant"),
        ("Sep 2026", "Debug Odyssey", "Celestia 2.0 finalist"),
        ("Nov 2026", "Lost & Found Hub", "Real-time campus portal"),
        ("Nov 2026", "Logic Play", "Core member"),
    ]
    xs = [96 + k * 115 for k in range(len(stops))]
    ys = [236, 220, 198, 178, 164, 150, 134, 120]

    def ridge(lift, jitter, seed, x_end=984):
        pts = [(16, base - 6 - lift)]
        anchors = [(16, base - 6 - lift)] + [(x, y - lift) for x, y in zip(xs, ys)] + [(x_end, ys[-1] - 6 - lift)]
        for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
            n = 6
            for s in range(1, n + 1):
                t = s / n
                x = x0 + (x1 - x0) * t
                y = y0 + (y1 - y0) * t
                if s < n:
                    y += (noise(seed + x) - .5) * jitter + math.sin(t * math.pi) * jitter * .35
                pts.append((x, y))
        return pts

    def line(pts):
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    def area(pts):
        return line(pts) + f" L{pts[-1][0]:.1f} {base} L{pts[0][0]:.1f} {base} Z"

    main = ridge(0, 14, 7)
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>', neatline(16, 16, W - 32, H - 32, LINE, ticks=40)]
    for gy in (110, 150, 190, 230):
        o.append(f'<path d="M30 {gy}H970" stroke="{LINE}" stroke-dasharray="2 6"/>')
    o += [f'<path d="{area(ridge(28, 18, 3))}" fill="{LINE}" opacity=".4"/>',
          f'<path d="{area(ridge(14, 14, 5))}" fill="{LINE}" opacity=".65"/>',
          f'<path d="{area(main)}" fill="url(#ground)"/>',
          f'<path d="{line(main)}" fill="none" stroke="{SAND}" stroke-width="1.8" stroke-linejoin="round" '
          f'pathLength="1" stroke-dasharray="1 0">'
          f'<animate attributeName="stroke-dasharray" values="0 1;1 0" dur="2.6s" fill="freeze"/></path>',
          f'<path d="M16 {base}H984" stroke="{LINE_HI}"/>']

    total = 3.2
    for k, ((date, name, note), x, y) in enumerate(zip(stops, xs, ys)):
        row = k % 2
        ty = 292 + row * 52
        f = min(.95, (0.3 + k * 0.3) / total)
        fade = (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{f:.3f};1" dur="{total}s" fill="freeze"/>')
        last = k == len(stops) - 1
        o.append(f'<g>'
                 f'<path d="M{x} {y + 6}V{ty - 26}" stroke="{FAINT}" stroke-dasharray="1 3"/>'
                 f'<circle cx="{x}" cy="{y}" r="5" fill="{BG}" stroke="{SAND if last else BONE}" stroke-width="1.6"/>'
                 f'<circle cx="{x}" cy="{y}" r="1.8" fill="{SAND if last else BONE}"/>'
                 + label(x, ty - 12, date, 8.5, SAND if k >= 3 else FAINT, "middle", 1.5)
                 + T(x, ty + 5, name, 14.5, BONE, SERIF, 400, "middle")
                 + T(x, ty + 21, note, 10.5, MUTED, SANS, 400, "middle")
                 + fade + '</g>')
    # flag at the end of the route
    fx, fy = xs[-1], ys[-1]
    o.append(f'<g transform="translate({fx} {fy - 6})"><path d="M0 0V-34" stroke="{BONE}" stroke-width="1.4"/>'
             f'<path d="M0 -34 L22 -28 L0 -21 Z" fill="{CLAY}">'
             f'<animate attributeName="d" values="M0 -34 L22 -28 L0 -21 Z;M0 -34 L20 -26 L0 -21 Z;M0 -34 L22 -28 L0 -21 Z" '
             f'dur="2.4s" repeatCount="indefinite"/></path>' + label(27, -24, "now", 8.5, CLAY, spacing=1.5) + '</g>')

    o += [label(40, 52, "Elevation profile", 10, SAND),
          T(40, 84, "The route so far", 26, BONE, SERIF, extra=ITALIC),
          label(300, 84, "2022 → today  ·  vertical exaggeration ×10", 8.5, FAINT, spacing=1.4)]
    defs = (f'<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SAGE}" stop-opacity=".32"/>'
            f'<stop offset="1" stop-color="{SAGE}" stop-opacity=".03"/></linearGradient>')
    return svg(W, H, "".join(o), "Elevation profile: education, internship and projects from 2022 to now", defs)


# ======================================================================= plate glyphs (original line art)
def g_irontronics(c):
    o = [f'<path d="M326 92 H442 Q452 92 452 102 V150 L432 170 H326 Q316 170 316 160 V102 Q316 92 326 92 Z" '
         f'fill="{c}" fill-opacity=".06" stroke="{c}" stroke-width="1.5"/>']
    for hx, hy in ((334, 110), (434, 110), (334, 152), (404, 152)):
        o.append(f'<circle cx="{hx}" cy="{hy}" r="6.5" fill="none" stroke="{c}" stroke-width="1.3"/>'
                 f'<path d="M{hx - 10} {hy}h20M{hx} {hy - 10}v20" stroke="{c}" stroke-opacity=".45" stroke-width=".8"/>')
    o.append(f'<path d="M316 188H452M316 183v10M452 183v10M322 185l-6 3 6 3M446 185l6 3-6 3" stroke="{MUTED}" fill="none" stroke-width="1"/>'
             + T(384, 204, "136.0 mm", 9, MUTED, MONO, 400, "middle")
             + f'<path d="M468 92V170M463 92h10M463 170h10" stroke="{MUTED}" stroke-width="1"/>'
             + T(480, 134, "78", 9, MUTED, MONO, 400, "middle", 'transform="rotate(90 480 134)"'))
    o.append(f'<g><path d="M0 84V178" stroke="{c}" stroke-width="1.4" opacity=".9"/>'
             f'<rect x="-14" y="84" width="14" height="94" fill="{c}" opacity=".1"/>'
             f'<animateTransform attributeName="transform" type="translate" values="316 0;452 0;316 0" dur="5s" repeatCount="indefinite"/></g>')
    return "".join(o)


def g_logic(c):
    o = [f'<path d="M330 92h20a18 18 0 0 1 0 36h-20z" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-width="1.5"/>',
         f'<path d="M326 146q12 18 0 36q34 0 46-18q-12-18-46-18z" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-width="1.5"/>',
         f'<path d="M410 118h22a18 18 0 0 1 0 36h-22z" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-width="1.5"/>',
         f'<circle cx="455" cy="136" r="3.5" fill="none" stroke="{c}" stroke-width="1.3"/>']
    wires = ["M300 101H330", "M300 119H330", "M300 155H330", "M300 173H330",
             "M368 110H390V128H410", "M372 164H390V146H410", "M459 136H482"]
    o += [f'<path d="{w}" fill="none" stroke="{MUTED}" stroke-width="1.1"/>' for w in wires]
    for k, (x, v) in enumerate(((300, "1"), (300, "0"), (300, "1"), (300, "1"))):
        o.append(T(292, [104, 122, 158, 176][k], v, 9, FAINT, MONO, 400, "end"))
    for k, p in enumerate(["M300 101H330H350V110H368H390V128H410H440V136H482", "M300 155H330H350V164H372H390V146H410H440V136H482"]):
        o.append(f'<circle r="2.6" fill="{c}"><animateMotion dur="3.2s" begin="{k * 1.6}s" repeatCount="indefinite" path="{p}"/></circle>')
    return "".join(o)


def g_friday(c):
    o = [f'<circle cx="390" cy="134" r="58" fill="none" stroke="{c}" stroke-opacity=".35" stroke-dasharray="2 6">'
         f'<animateTransform attributeName="transform" type="rotate" from="0 390 134" to="360 390 134" dur="40s" repeatCount="indefinite"/></circle>',
         f'<circle cx="390" cy="134" r="44" fill="{c}" fill-opacity=".05" stroke="{c}" stroke-width="1.4"/>']
    hs = [6, 12, 20, 30, 22, 34, 26, 16, 10, 5]
    for k, h in enumerate(hs):
        x = 354 + k * 8
        alt = [h, max(4, h * .35), h * 1.15, h * .6, h]
        vals_h = ";".join(f"{a:.1f}" for a in alt)
        vals_y = ";".join(f"{134 - a / 2:.1f}" for a in alt)
        o.append(f'<rect x="{x}" y="{134 - h / 2}" width="4" height="{h}" rx="2" fill="{c}">'
                 f'<animate attributeName="height" values="{vals_h}" dur="{1.6 + k % 3 * .3:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{vals_y}" dur="{1.6 + k % 3 * .3:.1f}s" repeatCount="indefinite"/></rect>')
    o.append(T(390, 208, "listening…", 9, MUTED, MONO, 400, "middle", 'letter-spacing="1.5"'))
    return "".join(o)


def g_debug(c):
    route = "M330 182 C350 160 320 140 352 128 S400 150 410 120 S380 90 448 84"
    o = [T(312, 150, "{", 70, LINE_HI, SERIF, 400, "middle"), T(468, 150, "}", 70, LINE_HI, SERIF, 400, "middle"),
         f'<path d="{route}" fill="none" stroke="{c}" stroke-width="1.5" stroke-dasharray="4 4"/>',
         f'<path d="M324 176l12 12M336 176l-12 12" stroke="{CLAY}" stroke-width="2" stroke-linecap="round"/>',
         f'<path d="M441 84l5 5 10-11" fill="none" stroke="{SAGE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
         f'<circle cx="352" cy="128" r="3" fill="{BG}" stroke="{c}"/><circle cx="410" cy="120" r="3" fill="{BG}" stroke="{c}"/>',
         T(345, 204, "error: ';' expected", 9, MUTED, MONO),
         f'<circle r="3.4" fill="{c}"><animateMotion dur="5s" repeatCount="indefinite" path="{route}"/></circle>']
    return "".join(o)


def g_lost(c):
    o = [f'<path d="M318 110H462M318 150H462M350 74V200M420 74V200" stroke="{LINE_HI}" stroke-width="1"/>',
         f'<path d="M330 186L376 128L432 170" fill="none" stroke="{LINE_HI}" stroke-width="3" stroke-linecap="round"/>']
    for k in range(3):
        o.append(f'<circle cx="390" cy="148" r="8" fill="none" stroke="{c}" stroke-width="1.2" opacity="0">'
                 f'<animate attributeName="r" values="8;56" dur="3.6s" begin="{k * 1.2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".7;0" dur="3.6s" begin="{k * 1.2}s" repeatCount="indefinite"/></circle>')
    o += [f'<path d="M390 150c-14-18-20-26-20-36a20 20 0 0 1 40 0c0 10-6 18-20 36z" fill="{BG}" stroke="{c}" stroke-width="1.6"/>',
          f'<circle cx="390" cy="114" r="6.5" fill="{c}"/>',
          f'<path d="M424 82h40q6 0 6 6v14q0 6-6 6h-26l-8 7v-7h-6q-6 0-6-6v-14q0-6 6-6z" fill="{PANEL}" stroke="{MUTED}"/>',
          f'<circle cx="436" cy="95" r="1.6" fill="{MUTED}"/><circle cx="444" cy="95" r="1.6" fill="{MUTED}"/><circle cx="452" cy="95" r="1.6" fill="{MUTED}"/>']
    return "".join(o)


def g_hack(c):
    o = [f'<path d="M310 194L350 130L378 168L408 98L470 194Z" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>',
         f'<path d="M392 124L408 98L424 124" fill="none" stroke="{BONE}" stroke-opacity=".5" stroke-width="1.2"/>',
         f'<path d="M408 98V62" stroke="{BONE}" stroke-width="1.4"/>',
         f'<path d="M408 62L434 69L408 77Z" fill="{CLAY}"><animate attributeName="d" '
         f'values="M408 62L434 69L408 77Z;M408 62L431 72L408 77Z;M408 62L434 69L408 77Z" dur="2.2s" repeatCount="indefinite"/></path>']
    return "".join(o)


def plate(num, kind, title, role, date, desc, stack, accent, glyph, hills):
    W, H, step = 490, 300, 10
    field = gauss_field(W // step + 2, H // step + 2, step, hills)
    o = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{PANEL}" stroke="{LINE}"/>',
         f'<g clip-path="url(#clip)" opacity=".85">{terrain(field, step, [.15 + .14 * k for k in range(9)], color="#2b312e", index_color=LINE, index_every=3)}</g>',
         label(24, 32, f"Plate {num:02d}  ·  {kind}", 9.5, accent),
         label(W - 24, 32, date, 9, FAINT, anchor="end", spacing=1.6),
         f'<path d="M24 44H{W - 24}" stroke="{LINE}"/>',
         glyph(accent),
         T(24, 92, title, 29, BONE, SERIF),
         T(24, 116, role, 13.5, accent, SERIF, extra=ITALIC)]
    for k, ln in enumerate(wrap(desc, 40)[:4]):
        o.append(T(24, 146 + k * 19, ln, 12.5, MUTED, SANS))
    ch, _ = chips(stack, 24, 240, W - 48, accent)
    o.append(ch)
    defs = f'<clipPath id="clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="6"/></clipPath>'
    return svg(W, H, "".join(o), f"Plate {num:02d}: {title}, {role}", defs)


PLATES = {
    "plate-irontronics": (1, "Experience", "Irontronics", "Summer intern", "May 2026 – now",
                          "Measuring metal parts from camera frames: contour tracing and binary segmentation "
                          "recover outlines and bolt holes to millimetre accuracy.",
                          ["React", "TypeScript", "Canvas API", "WebRTC", "Python"], CLAY, g_irontronics,
                          [(400, 140, 1.2, 60), (480, 280, .6, 50)]),
    "plate-logicplay": (2, "Experience", "Logic Play", "Core member", "Nov 2026 – now",
                        "Building interactive features, algorithms and logic systems for club projects and "
                        "event platforms, then testing and shipping them with the team.",
                        ["JavaScript", "Algorithms", "Testing", "Deployment"], SLATE, g_logic,
                        [(390, 120, 1.1, 55), (60, 290, .7, 60)]),
    "plate-friday": (3, "Project", "Friday", "Voice-controlled desktop assistant", "Aug 2026",
                     "A hands-free assistant, inspired by a famous movie AI, that turns spoken commands into "
                     "everyday computer tasks. Speech in, actions out.",
                     ["Python", "LLM API", "VOSK", "faster-whisper", "PySide6", "pyttsx3"], SAGE, g_friday,
                     [(390, 134, 1.3, 50), (470, 20, .6, 50)]),
    "plate-debugodyssey": (4, "Project", "Debug Odyssey", "Story-driven Ed-Tech platform", "Sep 2026",
                           "Teaches beginners to read, decode and fix compiler errors across five languages, one "
                           "quest at a time. Celestia 2.0 finalist.",
                           ["FastAPI", "Monaco", "Docker", "Cloud Run", "Vercel"], SAND, g_debug,
                           [(420, 110, 1.1, 60), (20, 280, .8, 70)]),
    "plate-lostfound": (5, "Project", "Lost & Found Hub", "Campus lost & found portal", "Nov 2026",
                        "Students report, search, claim and recover lost items, with real-time private chat "
                        "between whoever found it and whoever lost it.",
                        ["Node.js", "Express", "Socket.io", "PostgreSQL", "Supabase"], MAUVE, g_lost,
                        [(390, 148, 1.2, 55), (480, 290, .7, 45)]),
    "plate-hackathons": (6, "Field trips", "Hackathons", "Three events, one finalist run", "2026",
                         "Finalist at Celestia 2.0 with Debug Odyssey. Built AuthenSight, document verification "
                         "and fraud detection, at Sensora 2.0.",
                         ["Celestia 2.0", "Sensora 2.0", "Adobe Univ. 2026"], TEAL, g_hack,
                         [(408, 120, 1.3, 50), (30, 30, .6, 60)]),
}


# ======================================================================= field kit (skills)
KIT = [
    ("Languages", SAND, "tri", ["Python", "JavaScript", "TypeScript", "C", "Rust", "SQL", "HTML", "CSS"]),
    ("Frameworks", SAGE, "dot", ["FastAPI", "Django", "Flask", "Streamlit", "Node.js", "Express", "React", "Tailwind CSS"]),
    ("Data & ML", CLAY, "sq", ["NumPy", "Pandas", "Scikit-learn", "XGBoost", "CatBoost", "OpenCV", "Jupyter", "Colab"]),
    ("Systems", SLATE, "dia", ["REST APIs", "WebSockets", "Socket.io", "Agentic AI", "Full-text search",
                               "Auth", "Web security", "ntfy"]),
    ("Data stores", MAUVE, "ring", ["PostgreSQL", "Supabase", "SQLite", "MS SQL Server"]),
    ("Ship & tools", TEAL, "cross", ["Docker", "Git", "GitHub", "Vercel", "Render", "Netlify", "Cloud Run",
                                    "Vite", "VS Code", "Figma"]),
]


def symbol(kind, x, y, c):
    return {
        "tri": f'<path d="M{x} {y - 6} l6 10 h-12 z" fill="{c}"/>',
        "dot": f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>',
        "sq": f'<rect x="{x - 4.5}" y="{y - 4.5}" width="9" height="9" fill="{c}"/>',
        "dia": f'<path d="M{x} {y - 6} l6 6 -6 6 -6 -6 z" fill="{c}"/>',
        "ring": f'<circle cx="{x}" cy="{y}" r="4.5" fill="none" stroke="{c}" stroke-width="2"/>',
        "cross": f'<path d="M{x - 5} {y}h10M{x} {y - 5}v10" stroke="{c}" stroke-width="2"/>',
    }[kind]


def kit():
    W = 1000
    y = 128
    rows = []
    for name, c, sym, items in KIT:
        ch, bottom = chips(items, 250, y - 14, 700, c)
        rows.append(symbol(sym, 60, y - 4, c) + label(80, y, name, 10.5, BONE, spacing=2) + ch
                    + f'<path d="M48 {bottom + 14}H952" stroke="{LINE}" stroke-dasharray="1 4"/>')
        y = bottom + 42
    H = y - 4
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>', neatline(16, 16, W - 32, H - 32, LINE, ticks=40),
         label(48, 54, "Legend", 10, SAND), T(48, 84, "Field kit", 26, BONE, SERIF, extra=ITALIC),
         label(952, 54, "what goes in the pack", 9, FAINT, anchor="end"), *rows]
    return svg(W, H, "".join(o), "Field kit: languages, frameworks, data and ML, systems, data stores and tools")


# ======================================================================= footer
def footer():
    W, H, step = 1000, 150, 8
    hills = [(120, 150, 1, 70), (380, 170, .9, 60), (640, 150, 1.1, 80), (900, 165, 1, 70), (500, -20, .5, 60)]
    field = gauss_field(W // step + 2, H // step + 2, step, hills)
    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         terrain(field, step, [.1 + .12 * k for k in range(9)], color=LINE, index_color=LINE_HI, tint=SAGE, tint_opacity=.03),
         f'<rect width="{W}" height="{H}" fill="url(#v)"/>',
         T(500, 66, "End of survey. Thanks for walking the trail.", 20, BONE, SERIF, 400, "middle", ITALIC),
         label(500, 94, "Krithiv Shankar  ·  2026  ·  map not to scale", 9, FAINT, anchor="middle")]
    defs = (f'<radialGradient id="v" cx=".5" cy=".45" r=".45"><stop offset="0" stop-color="{BG}" stop-opacity=".95"/>'
            f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>')
    return svg(W, H, "".join(o), "End of survey. Thanks for walking the trail.", defs)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"header.svg": header(), "profile.svg": profile(), "kit.svg": kit(), "footer.svg": footer()}
    files.update({f"{k}.svg": plate(*v) for k, v in PLATES.items()})
    for name, s in files.items():
        (OUT / name).write_text(s, encoding="utf-8")
        print(f"{name:28s} {len(s) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
