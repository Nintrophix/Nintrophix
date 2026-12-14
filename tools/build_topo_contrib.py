"""Contribution graph drawn as terrain: the last year of contributions becomes
a height field, surveyed with contour lines. Busy weeks rise into hills and
the busiest day is marked as the summit.

Data comes from the GraphQL API when GITHUB_TOKEN is set (the GitHub Action),
otherwise from the public contributions page.

    python tools/build_topo_contrib.py [login]
"""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from topo import BG, BONE, FAINT, LINE, LINE_HI, SAGE, SAND, SERIF, T, label, neatline, terrain  # noqa: E402

LOGIN = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PROFILE_LOGIN", "Nintrophix")
OUT = Path(__file__).resolve().parent.parent / "assets" / "topo" / "contributions.svg"
DOT = ["#2c322f", "#5d6a5a", "#8f9e84", "#b8b08e", "#d9cba6"]
GQL_LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
UA = {"User-Agent": "profile-contrib-builder"}


# ----------------------------------------------------------------------------- data
def fetch_graphql(token):
    q = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
           totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": q, "variables": {"login": LOGIN}}).encode(),
                                 headers={"Authorization": f"bearer {token}", **UA})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"], GQL_LEVEL[d["contributionLevel"]])
            for w in cal["weeks"] for d in w["contributionDays"]]
    return days, cal["totalContributions"]


def fetch_html():
    req = urllib.request.Request(f"https://github.com/users/{LOGIN}/contributions", headers=UA)
    html = urllib.request.urlopen(req).read().decode()
    counts = {}
    for cid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"\s*(\d+) contribution", text)
        counts[cid] = int(m.group(1)) if m else 0
    days = []
    for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        date = re.search(r'data-date="([^"]+)"', td)
        level = re.search(r'data-level="(\d)"', td)
        cid = re.search(r'id="([^"]+)"', td)
        if date and level:
            days.append((date.group(1), counts.get(cid.group(1) if cid else "", 0), int(level.group(1))))
    days.sort()
    m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    total = int(m.group(1).replace(",", "")) if m else sum(c for _, c, _ in days)
    return days, total


def longest_streak(days):
    best = cur = 0
    for _, c, _ in days:
        cur = cur + 1 if c > 0 else 0
        best = max(best, cur)
    return best


def current_streak(days):
    n = 0
    for k, (_, c, _) in enumerate(reversed(days)):
        if c > 0:
            n += 1
        elif k > 0:  # today may still be empty
            break
    return n


def build(days, total):
    W, H = 1000, 380
    px, py = 16, 24                # pitch of the day grid
    x0, y0 = 72, 150
    step = 4

    first = dt.date.fromisoformat(days[0][0])
    first_sunday = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    pts = []
    for date_s, count, level in days:
        d = dt.date.fromisoformat(date_s)
        col, row = (d - first_sunday).days // 7, (d.weekday() + 1) % 7
        pts.append((x0 + col * px, y0 + row * py, count, level, d))
    cols = max(p[0] for p in pts)
    gw, gh = cols - x0, 6 * py

    # height field: one soft hill per active day, padded so every contour closes
    ox, oy = x0 - 40, y0 - 40
    nx, ny = int((gw + 80) / step) + 1, int((gh + 80) / step) + 1
    active = [(x, y, lv) for x, y, _, lv, _ in pts if lv]
    field = [[0.0] * nx for _ in range(ny)]
    s2 = 2 * 15.0 ** 2
    for x, y, lv in active:
        ci, cj = int((x - ox) / step), int((y - oy) / step)
        for j in range(max(1, cj - 12), min(ny - 1, cj + 13)):
            yy = oy + j * step
            for i in range(max(1, ci - 12), min(nx - 1, ci + 13)):
                xx = ox + i * step
                field[j][i] += lv * math.exp(-((xx - x) ** 2 + (yy - y) ** 2) / s2)
    peak = max(max(r) for r in field) or 1
    levels = [peak * k / 9 for k in range(1, 9)] if active else []

    o = [f'<rect width="{W}" height="{H}" fill="{BG}"/>', neatline(16, 16, W - 32, H - 32, LINE, ticks=40)]
    if levels:
        o.append(terrain(field, step, levels, ox, oy, color="#46514b", index_color=SAGE, index_every=3,
                         tint=SAGE, tint_opacity=.06, min_pts=3))
    for x, y, count, level, d in pts:
        r = 1.5 + level * .7
        o.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{DOT[level]}">'
                 f'<title>{count} contribution{"s" if count != 1 else ""} on {d.isoformat()}</title></circle>')

    last_m = None
    for x, y, _, _, d in pts:
        if y == y0 and d.month != last_m:
            last_m = d.month
            if x < x0 + gw - 20:
                o.append(f'<path d="M{x} {y0 - 30}v6" stroke="{LINE_HI}"/>' + label(x + 3, y0 - 36, d.strftime("%b"), 8.5, FAINT, spacing=1.2))
    for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        o.append(label(x0 - 18, y0 + r * py + 3, n, 8, FAINT, "end", 1))

    if active:
        top = max(pts, key=lambda p: p[2])
        sx, sy, sc, _, sd = top
        o.append(f'<path d="M{sx} {sy - 9} l7 12 h-14 z" fill="{SAND}" stroke="{BG}"/>')
        for k in range(2):
            o.append(f'<circle cx="{sx}" cy="{sy}" r="6" fill="none" stroke="{SAND}" opacity="0">'
                     f'<animate attributeName="r" values="6;26" dur="3s" begin="{1.5 * k}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".8;0" dur="3s" begin="{1.5 * k}s" repeatCount="indefinite"/></circle>')
        o.append(label(W - 48, H - 32, f"▲ summit · {sd.strftime('%d %b %Y')} · {sc} contributions", 9, SAND, "end", 1.6))

    stats = [(f"{total}", "contributions"), (f"{longest_streak(days)} d", "longest streak"),
             (f"{current_streak(days)} d", "current streak"), (f"{sum(1 for p in pts if p[2])}", "active days")]
    sx = 560
    for k, (v, name) in enumerate(stats):
        x = sx + k * 104
        o.append(T(x, 76, v, 24, BONE, SERIF) + label(x, 94, name, 8, FAINT, spacing=1.2))
    o += [label(48, 54, "Contribution terrain", 10, SAND),
          T(48, 84, "A year of commits, surveyed", 26, BONE, SERIF, extra='font-style="italic"'),
          label(48, H - 32, f"@{LOGIN} · surveyed {dt.date.today().strftime('%d %b %Y')}", 8, FAINT, spacing=1.4)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
            f'<title>{escape(LOGIN)}: {total} contributions in the last year, drawn as a contour map</title>{"".join(o)}</svg>')


def main():
    token = os.environ.get("GITHUB_TOKEN")
    try:
        days, total = fetch_graphql(token) if token else fetch_html()
    except Exception as e:  # GraphQL can refuse the Actions token; the public page still works
        print(f"primary source failed ({e}); falling back to the contributions page")
        days, total = fetch_html()
    if not days:
        sys.exit("no contribution data found")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(days, total), encoding="utf-8")
    print(f"wrote {OUT} ({len(days)} days, {total} contributions)")


if __name__ == "__main__":
    main()
