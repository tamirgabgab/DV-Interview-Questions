#!/usr/bin/env python3
"""Figures and tables of question 0026 (four friends, one bicycle, minimum arrival time).

    python tools/figures/q0026.py > /tmp/q0026.html

Units: AB = 1 and t1 = 1 (the ride time of the whole road), so on foot a friend moves at
1 / alpha. The page's numbers: riding 30 minutes, walking 150 (alpha = 5, part A) and
running 75 (alpha = 5/2, part B). Prints, in page order: part A's strategy table and bar
chart, the road in fifths with the five trips, the trips table, the position-time chart of
the shuttle; part B's relay table and position-time chart; the summary table of both parts.
tests/0026 checks that the page copies match.
"""

import sys
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from charts import Chart  # noqa: E402

RIDE = 30            # minutes to ride the whole road
WALK = 150           # minutes to walk it (part A)
RUN = 75             # minutes to run it (part B)
RIDERS = 3           # four friends: one rides the bicycle, three need a ride


def alpha_of(foot):
    return Fr(foot, RIDE)


# --- the plans (knots [time, position], AB = 1, t1 = 1) --------------------------------------

def shuttle_ride(alpha, k):
    """The stretch every rider rides in the symmetric shuttle."""
    a = Fr(alpha)
    return (a + 1) / (a + 2 * k - 1)


def t_shuttle(alpha, k=RIDERS):
    a = Fr(alpha)
    return ((2 * k - 1) * a + 1) / (a + 2 * k - 1)


def shuttle(alpha, k=RIDERS):
    """The shuttle: the rider takes each friend `ride` forward, drops him to walk on and
    rides back to meet the next one, who walked meanwhile. Returns the knots of the bicycle
    and of the k friends who need a ride, and the time T when everyone is at B."""
    a, d = Fr(alpha), shuttle_ride(alpha, k)
    t, P = Fr(0), Fr(0)                        # time, where the friends still waiting are
    bike, riders = [(t, P)], [[(Fr(0), Fr(0))] for _ in range(k)]
    for i in range(k):
        riders[i].append((t, P))
        t, D = t + d, P + d
        bike.append((t, D))
        riders[i].append((t, D))
        if i < k - 1:                          # back to the walking group
            group = t / a
            dt = (D - group) / (1 + 1 / a)
            t, P = t + dt, group + dt / a
            bike.append((t, P))
    T = t
    for r in riders:
        tq, D = r[-1]
        if D < 1:
            r.append((tq + (1 - D) * a, 1))
    return {"bike": bike, "riders": [dedupe(r) for r in riders], "T": T, "ride": d}


def relay_groups(people):
    return (people + 1) // 2


def t_relay(alpha, people=RIDERS + 1):
    """The relay: the friends in groups of two (at most); group g walks to g/m, rides one
    m-th of the road, leaves the bicycle there and walks on. Nobody rides back."""
    a, m = Fr(alpha), relay_groups(people)
    return Fr(1, m) + (1 - Fr(1, m)) * a


def relay(alpha, people=RIDERS + 1):
    """The relay as knots: the bicycle and every friend (friend 0 rides first)."""
    a, m = Fr(alpha), relay_groups(people)
    T = t_relay(alpha, people)
    bike, friends = [(Fr(0), Fr(0))], []
    for g in range(m):
        s, x0, x1 = g * a / m, Fr(g, m), Fr(g + 1, m)
        bike += [(s, x0), (s + Fr(1, m), x1)]
        for _ in range(2 if 2 * g + 2 <= people else 1):
            k = [(Fr(0), Fr(0)), (s, x0), (s + Fr(1, m), x1)]
            if x1 < 1:
                k.append((T, Fr(1)))
            friends.append(dedupe(k))
    if bike[-1][0] < T:
        bike.append((T, Fr(1)))
    return {"bike": dedupe(bike), "friends": friends, "T": T}


def dedupe(knots):
    out = []
    for p in knots:
        if not out or out[-1] != p:
            out.append(p)
    return out


def t_wait(k=RIDERS):
    """Ride each friend to B and back; the others wait at A: 2k - 1 rides."""
    return Fr(2 * k - 1)


def t_meanwhile(alpha, k=RIDERS):
    """As t_wait, but the friends walk towards B while the bicycle is away, and the
    returning bicycle meets them and rides each to B."""
    a, t = Fr(alpha), Fr(0)
    for i in range(k):
        P = t / a
        tb = t + 1 - P
        t = tb + (1 - tb / a) / (1 + 1 / a) if i < k - 1 else tb
    return t


def minutes(v):
    """Minutes (v in units of the ride time) as '78', '52.5' or '96.7'."""
    m = Fr(v) * RIDE
    return f"{float(m):.1f}".rstrip("0").rstrip(".")


def hm(v):
    """A clock time from the start, '1:18' (whole minutes)."""
    m = Fr(v) * RIDE
    assert m.denominator == 1, m
    return f"{int(m) // 60}:{int(m) % 60:02d}"


def mins_text(v):
    m = Fr(v) * RIDE
    return f"\\( {minutes(v)} \\)" if (m * 10).denominator == 1 else f"\\( \\approx {minutes(v)} \\)"


# --- part A: the strategies ---------------------------------------------------------------

A = alpha_of(WALK)
STRATEGIES = [
    ("by-multiples", "הסעות רגילות : השאר מחכים ב-\\( A \\)", lambda a: t_wait()),
    ("by-enum", "השאר הולכים בינתיים", lambda a: t_meanwhile(a)),
    ("by-bfs", "הלוך-חזור : הנוסעים יורדים בדרך", lambda a: t_shuttle(a)),
]


def strategies_table(alpha=A):
    lines = ["| התוכנית | הזמן בדקות |", "|---|---|"]
    for _, name, f in STRATEGIES:
        lines.append(f"| {name} | ‏{mins_text(f(alpha))} |")
    return "\n".join(lines)


def strategies_chart(alpha=A):
    w, h, x0, right, top, bh, gap = 560, 150, 24, 60, 10, 28, 12
    tmax = 150
    sx = (w - x0 - right) / tmax
    p = [f'<svg class="perf-chart" viewBox="0 0 {w} {h}" style="max-width:{w / 16:.0f}rem" role="img" '
         'aria-label="הזמן של שלוש התוכניות : 150 דקות כשהשאר מחכים, כ-96.7 דקות כשהם הולכים בינתיים, '
         'ו-78 דקות בהלוך-חזור">']
    base = top + 3 * (bh + gap)
    for t in range(0, tmax + 1, 30):
        X = x0 + t * sx
        p.append(f'<line class="grid" x1="{X:.1f}" x2="{X:.1f}" y1="{top - 4}" y2="{base}"/>'
                 f'<text class="tick" x="{X:.1f}" y="{base + 16}" text-anchor="middle">{t}</text>')
    for i, (cls, _, f) in enumerate(STRATEGIES):
        v = float(f(alpha) * RIDE)
        y = top + i * (bh + gap)
        p.append(f'<rect class="bar {cls}" x="{x0}" y="{y}" width="{v * sx:.1f}" height="{bh}" rx="3">'
                 f'<title>{minutes(f(alpha))}</title></rect>'
                 f'<text class="legend" x="{x0 + v * sx + 8:.1f}" y="{y + bh / 2 + 5:.0f}">{minutes(f(alpha))}</text>')
    p.append(f'<line class="axis" x1="{x0}" x2="{w - right + 10}" y1="{base}" y2="{base}"/>'
             f'<text class="tick" x="{w - right + 24}" y="{base + 16}" text-anchor="middle">דק\'</text></svg>')
    return "".join(p)


def strategies_legend():
    return ('<span class="viz-legend">'
            + "".join(f'<span><i class="{cls}"></i>{name}</span>' for cls, name, _ in STRATEGIES)
            + "</span>")


# --- part A: the road in fifths -------------------------------------------------------------

DEFS = ('<defs>' + "".join(
    f'<marker id="q26-{c}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="{m}" markerHeight="{m}" '
    f'orient="auto-start-reverse"><path class="{c}-fill" d="M0,0 L10,5 L0,10 z"/></marker>'
    for c, m in (("ink", 4), ("s1", 6), ("s2", 6), ("s3", 6))) + '</defs>')


def trips(alpha=A):
    """The bicycle's trips of the shuttle: (forward?, from, to, end time, rider index)."""
    pl = shuttle(alpha)
    out, rider = [], 0
    for (t0, x0), (t1, x1) in zip(pl["bike"], pl["bike"][1:]):
        fwd = x1 > x0
        out.append((fwd, x0, x1, t1, rider if fwd else None))
        rider += fwd
    return out


def road_svg(alpha=A):
    """The road A..B in fifths (5 = B) and one row per trip of the bicycle: forward with a
    friend (in his colour), back alone (ink, dashed)."""
    w, x0, x1 = 640, 40, 610
    X = lambda v: x0 + float(v) * (x1 - x0)
    ya, row0, rh = 34, 74, 34
    rows = trips(alpha)
    h = row0 + len(rows) * rh - 10
    p = [f'<svg class="figure" viewBox="0 0 {w} {h}" style="max-width:{w / 16:.0f}rem" role="img" '
         'aria-label="הדרך מ-A ל-B בחמישה קטעים, ומתחתיה חמש הנסיעות של האופניים : קדימה מ-0 עד 3, '
         'אחורה מ-3 עד 1, קדימה מ-1 עד 4, אחורה מ-4 עד 2, וקדימה מ-2 עד 5">', DEFS]
    p.append(f'<line class="ink-line" x1="{X(0)}" y1="{ya}" x2="{X(1)}" y2="{ya}" stroke-width="2"/>')
    for i in range(6):
        v = Fr(i, 5)
        p.append(f'<line class="axis-c" x1="{X(v):.1f}" y1="{ya - 7}" x2="{X(v):.1f}" y2="{ya + 7}"/>'
                 f'<text class="legend" x="{X(v):.1f}" y="{ya - 13}" text-anchor="middle" style="font-size:18px">{i}</text>')
    p.append(f'<text class="legend" x="{X(0) - 22:.1f}" y="{ya + 6}" text-anchor="middle" style="font-size:18px">A</text>'
             f'<text class="legend" x="{X(1) + 20:.1f}" y="{ya + 6}" text-anchor="middle" style="font-size:18px">B</text>')
    for j, (fwd, a, b, _, rider) in enumerate(rows):
        yc = row0 + j * rh
        cls = f"s{rider + 1}" if fwd else "ink"
        sgn = 1 if b > a else -1
        dash = "" if fwd else ' stroke-dasharray="6 4"'
        p.append(f'<line class="{cls}-line" x1="{X(a) + sgn * 2:.1f}" y1="{yc}" x2="{X(b) - sgn * 2:.1f}" y2="{yc}" '
                 f'stroke-width="3"{dash} marker-end="url(#q26-{cls})"/>')
    p.append("</svg>")
    return "".join(p)


def road_legend():
    return ('<span class="viz-legend"><span><i class="s1"></i>עם חבר 1</span><span><i class="s2"></i>עם חבר 2</span>'
            '<span><i class="s3"></i>עם חבר 3</span><span><i class="ink-dash"></i>הרוכב חוזר לבד</span></span>')


def trips_table(alpha=A):
    names = ["קדימה עם חבר 1", "קדימה עם חבר 2", "קדימה עם חבר 3"]
    lines = ["| הנסיעה | מ- | עד | השעה בסוף |", "|---|---|---|---|"]
    for fwd, a, b, t, rider in trips(alpha):
        what = names[rider] if fwd else "אחורה, הרוכב לבד"
        lines.append(f"| {what} | ‏{a * 5} | ‏{b * 5} | ‏{hm(t)} |")
    return "\n".join(lines)


# --- position over time -----------------------------------------------------------------------

def spacetime(pl, people, aria, marks=()):
    """Position (0 = A, 1 = B) against minutes for the bicycle and the friends."""
    T = pl["T"]
    c = Chart(aria, h=300, x0=52, right=24, top=22, base=266, x_max=float(T * RIDE), y_max=1)
    c.add(DEFS)
    ys = sorted({v for _, v in pl["bike"]} | {0, 1})
    c.grid_y(ys, labels=[f"{float(v * 5):g}" for v in ys])
    ts = sorted({t for t, _ in pl["bike"]} | {T})
    c.grid_x([float(t * RIDE) for t in ts], [minutes(t) for t in ts])
    c.path([(float(t * RIDE), v) for t, v in pl["bike"]], "ink-line", width=7,
           extra=' stroke-opacity="0.28" stroke-linejoin="round"')
    for i, knots in enumerate(people):
        c.path([(float(t * RIDE), v) for t, v in knots], f"s{i + 1}-line", width=2.5)
    for name, t, v, cls, dx, dy, title in marks:
        c.dot(float(t * RIDE), v, cls, r=5, title=title, label=name, dx=dx, dy=dy, label_size=16)
    c.add(f'<line class="axis" x1="{c.x0}" x2="{c.x1}" y1="{c.base}" y2="{c.base}"/>'
          f'<text class="tick" x="{c.x1 + 12}" y="{c.base + 4}" text-anchor="middle">t</text>')
    return c.svg()


def shuttle_svg(alpha=A):
    pl = shuttle(alpha)
    return spacetime(pl, pl["riders"],
                     "המקום של האופניים ושל שלושת הנוסעים מול הזמן בדקות : האופניים נוסעים קדימה ואחורה "
                     "לסירוגין, וכולם מגיעים ל-B יחד אחרי 78 דקות",
                     marks=[("B", pl["T"], 1, "ink", -14, -6, "כולם ב-B, דקה 78")])


def shuttle_legend():
    return ('<span class="viz-legend"><span><i class="ink" style="opacity:0.4"></i>האופניים והרוכב</span>'
            '<span><i class="s1"></i>חבר 1</span><span><i class="s2"></i>חבר 2</span><span><i class="s3"></i>חבר 3</span></span>')


# --- part B: the relay ----------------------------------------------------------------------

B_ALPHA = alpha_of(RUN)


def relay_table(alpha=B_ALPHA):
    pl = relay(alpha)
    T, half, park = pl["T"], Fr(1, 2), alpha / 2
    rows = [(0, half, "רוכב עד האמצע", "רץ", "נוסעים"),
            (half, park, "רץ", "רץ עד האמצע", "חונים באמצע"),
            (park, T, "רץ עד \\( B \\)", "רוכב עד \\( B \\)", "נוסעים")]
    lines = ["| הזמן (דקות) | זוג א | זוג ב | האופניים |", "|---|---|---|---|"]
    for a, b, x, y, z in rows:
        lines.append(f"| ‏{minutes(a)} עד {minutes(b)} | {x} | {y} | {z} |")
    return "\n".join(lines)


def relay_svg(alpha=B_ALPHA):
    pl = relay(alpha)
    people = [pl["friends"][0], pl["friends"][2]]          # one of each pair (the other moves with him)
    return spacetime(pl, people,
                     "המקום של האופניים ושל שני הזוגות מול הזמן בדקות : זוג א רוכב עד האמצע ורץ, "
                     "האופניים חונים, זוג ב רץ עד האמצע ורוכב, וכולם ב-B אחרי 52.5 דקות",
                     marks=[("B", pl["T"], 1, "ink", -14, -6, "כולם ב-B, דקה 52.5")])


def relay_legend():
    return ('<span class="viz-legend"><span><i class="ink" style="opacity:0.4"></i>האופניים</span>'
            '<span><i class="s1"></i>זוג א</span><span><i class="s2"></i>זוג ב</span></span>')


# --- the summary ------------------------------------------------------------------------------

def summary_table():
    lines = ["| ברגל | הסעות רגילות | כולם ברגל | הלוך-חזור | שליחים | חיסכון מול הטובה מבין שתי הראשונות |",
             "|---|---|---|---|---|---|"]
    for name, foot in (("הולכים", WALK), ("רצים", RUN)):
        a = alpha_of(foot)
        plain = min(t_wait(), a)
        best = min(t_shuttle(a), t_relay(a))
        cells = [t_wait(), a, t_shuttle(a), t_relay(a)]
        out = [f"**{minutes(v)}**" if v == best else minutes(v) for v in cells]
        save = round(float((plain - best) / plain * 100))
        lines.append(f"| {name} | " + " | ".join(f"‏{c}" for c in out) + f" | ‏{save}% |")
    return "\n".join(lines)


def blocks():
    """The generated blocks, in page order (tools/figures/fill.py puts them on the page)."""
    return [
        strategies_table(),
        strategies_chart(),
        strategies_legend(),
        road_svg(),
        road_legend(),
        trips_table(),
        shuttle_svg(),
        shuttle_legend(),
        relay_table(),
        relay_svg(),
        relay_legend(),
        summary_table(),
    ]


if __name__ == "__main__":
    print("\n\n".join(blocks()))
