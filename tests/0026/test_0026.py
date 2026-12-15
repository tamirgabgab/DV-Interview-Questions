"""Question 0026 has no code on the page; these tests replay the plans as motion on the road
(exact fractions), check every number the page states, and check that the figures and the
tables are the generator's output."""

import sys
from fractions import Fraction as Fr

from extract_code import ROOT

sys.path.insert(0, str(ROOT / "tools" / "figures"))
import q0026  # noqa: E402

# Units: AB = 1, ride speed 1 (t1 = 1), walking speed 1 / alpha.


def meet(bike, walker, alpha):
    """Time until a motorcycle riding back from `bike` meets a walker coming from `walker`."""
    return (bike - walker) / (1 + Fr(1, alpha))


def shuttle(alpha, k, ride):
    """k people need a ride; each rides `ride` forward from the pick-up point, then walks.
    The motorcycle never waits: forward with one person, back to the walking group, again.
    Returns the arrival time of each person and of the motorcycle, and the drop points."""
    a = Fr(alpha)
    t, group = Fr(0), Fr(0)         # time, position of the people still waiting for a ride
    arrivals, drops = [], []
    for i in range(k):
        start = group
        t += ride                   # ride forward
        group += ride / a
        drop = start + ride
        drops.append(drop)
        arrivals.append(t + (1 - drop) * a)
        if i < k - 1:               # ride back to the group
            dt = meet(drop, group, alpha)
            t += dt
            group += dt / a
    return arrivals, t, drops


def best_ride(alpha, k):
    a = Fr(alpha)
    return (a + 1) / (a + 2 * k - 1)


def formula(alpha, k=2):
    a = Fr(alpha)
    return ((2 * k - 1) * a + 1) / (a + 2 * k - 1)


def test_plan_segments():
    for alpha in [Fr(n, 2) for n in range(3, 60)]:
        p = q0026.plan(alpha)
        x, y, z, r = p["x"], p["y"], p["z"], p["r"]
        assert min(x, y, z, r) > 0
        assert 2 * x + y + z + r == 1                       # (4)
        assert alpha * y == y + x + z                       # (1)
        assert z == alpha * x                               # (2)
        assert alpha * r == z + x + r                       # (3)
        assert y == r and y + x == 2 / (alpha + 3)
        assert p["T"] == q0026.t_optimal(alpha) == formula(alpha)
        # through the motorcycle: 2x + 2y + 3z; through the walker: walk y + x, ride the rest
        assert 2 * x + 2 * y + 3 * z == p["T"]
        assert (y + x) * alpha + (1 - y - x) == p["T"]
        # in t0 and t1 only: (3 t0 + t1) / (t0 + 3 t1) * t1
        t1 = Fr(7, 3)
        t0 = alpha * t1
        assert (3 * t0 + t1) / (t0 + 3 * t1) * t1 == p["T"] * t1


def test_plan_as_motion():
    """Replay the three phases and check who is where at each phase end."""
    for alpha in (Fr(3, 2), 2, 4, 13, 100):
        p = q0026.plan(alpha)
        a = Fr(alpha)
        t1 = p["D"]                                  # motorcycle with the passenger to D
        walker = t1 / a
        assert walker == p["Q"]
        dt = meet(p["D"], walker, alpha)             # back to the walker
        assert p["D"] - dt == walker + dt / a == p["C"]
        assert t1 + dt == p["t2"]
        assert p["D"] + dt / a == p["E"]             # the passenger walked meanwhile
        assert p["t2"] + (1 - p["C"]) == p["T"]      # walker on the motorcycle to B
        assert p["t2"] + (1 - p["E"]) * a == p["T"]  # passenger on foot to B
        arrivals, bike, drops = shuttle(alpha, 2, best_ride(alpha, 2))
        assert arrivals == [p["T"], p["T"]] and bike == p["T"] and drops[0] == p["D"]
        assert drops[1] == 1


def test_numbers_on_the_page():
    p = q0026.plan(13)
    assert p["T"] == Fr(5, 2)
    assert (p["x"], p["y"], p["z"]) == (Fr(3, 52), Fr(7, 104), Fr(3, 4))
    assert (p["Q"], p["C"], p["D"], p["E"]) == (Fr(7, 104), Fr(1, 8), Fr(7, 8), Fr(97, 104))
    assert (p["t1"], p["t2"]) == (Fr(7, 8), Fr(13, 8))
    assert p["y"] + p["x"] == Fr(1, 8) and Fr(1, 8) * 13 == Fr(13, 8)    # 1 h 37.5 min on foot
    assert (1 - Fr(1, 8)) * 60 == Fr(105, 2)                             # 52.5 min riding
    assert Fr(3 * 13 + 1, 13 + 3) == Fr(40, 16)
    assert q0026.t_optimal(13) == best_ride(13, 2) * 1 + (1 - best_ride(13, 2)) * 13
    assert best_ride(13, 2) == Fr(7, 8)
    # second example: AB = 360 km, 60 and 15 km/h, alpha = 4, t1 = 6 h
    assert q0026.t_optimal(Fr(60, 15)) * Fr(360, 60) == Fr(78, 7)
    assert q0026.t_optimal(4) == Fr(13, 7)
    # follow-ups: 52 km, so 52 and 4 km/h; each walks 1/8 of the way
    assert Fr(52, 8) == Fr(13, 2)
    assert formula(13, 3) == Fr(11, 3)


def test_other_strategies():
    for alpha in (2, 4, 13, 50):
        a = Fr(alpha)
        # ride to B, ride back to the walker who left at time 0, ride to B
        dt = meet(1, 1 / a, alpha)
        assert 1 + 2 * dt == q0026.t_walk_meanwhile(alpha)
        assert q0026.t_optimal(alpha) < q0026.t_walk_meanwhile(alpha) < q0026.t_wait(alpha)
    assert q0026.t_walk_meanwhile(13) == Fr(19, 7)


def test_drop_point_is_best():
    """Among plans "drop the passenger at d, go back for the walker, ride to B", the latest
    arrival is smallest at the page's drop point."""
    alpha = 13

    def latest(d):
        dt = meet(d, d / alpha, alpha)
        bike = d + dt + (1 - (d - dt))
        passenger = d + (1 - d) * alpha
        return max(bike, passenger)

    grid = [Fr(i, 1000) for i in range(1, 1001)]
    best = min(grid, key=latest)
    assert best == Fr(7, 8) and latest(best) == Fr(5, 2)


def test_explorer_drop_point():
    """The proof panel of the box: both arrival times against the drop point d, against the
    exact replay above, and the latest of them smallest at the plan's D for every alpha."""
    from page_tests import explorer_require, node_json

    cases = [(a, i / 40) for a in (2, 4, 13, 30) for i in range(41)]
    got = node_json(f"const m = {explorer_require()};"
                    f"console.log(JSON.stringify({[list(c) for c in cases]}.map(([a, d]) => m.motorcycleDrop(a, d))));")
    for (alpha, d), out in zip(cases, got):
        d = Fr(d).limit_denominator(40)
        dt = meet(d, d / alpha, alpha)
        assert abs(out["passenger"] - float(d + (1 - d) * alpha)) < 1e-12
        assert abs(out["walker"] - float(1 + 2 * dt)) < 1e-12
        assert abs(out["C"] - float(d - dt)) < 1e-12
    for alpha in (2, 4, 13, 30):
        D = q0026.plan(Fr(alpha))["D"]
        best = node_json(f"const m = {explorer_require()}; const r = m.motorcycleDrop({alpha}, {float(D)});"
                         "console.log(JSON.stringify(r));")
        assert abs(best["passenger"] - best["walker"]) < 1e-12
        assert abs(best["T"] - float(formula(alpha))) < 1e-12


def test_more_people_follow_up():
    for alpha in (2, 4, 13):
        for k in range(1, 7):
            arrivals, bike, drops = shuttle(alpha, k, best_ride(alpha, k))
            T = formula(alpha, k)
            assert arrivals == [T] * k and bike == T and drops[-1] == 1


def test_limits():
    assert abs(float(q0026.t_optimal(Fr(1) + Fr(1, 10 ** 9))) - 1) < 1e-8
    assert abs(float(q0026.t_optimal(10 ** 9)) - 3) < 1e-8
    for alpha in (Fr(11, 10), 2, 13, 1000):
        assert q0026.t_optimal(alpha) < alpha


def test_figures_up_to_date():
    from page_tests import assert_figures_match

    assert_figures_match(26)


def test_explorer_matches_python():
    from page_tests import explorer_require, node_json

    alphas = [1.5, 2, 4, 13, 30]
    got = node_json(f"const m = {explorer_require()};"
                    f"console.log(JSON.stringify({alphas}.map((a) => m.motorcyclePlan(a))));")
    for alpha, plan in zip(alphas, got):
        ref = q0026.plan(Fr(alpha).limit_denominator(100))
        for key in ("x", "y", "z", "Q", "C", "D", "E", "t1", "t2", "T"):
            assert abs(plan[key] - float(ref[key])) < 1e-12, (alpha, key)
    times = node_json(f"const m = {explorer_require()};"
                      "console.log(JSON.stringify([m.motorcycleTime(13, 1), m.motorcycleTime(24, 6)]));")
    assert abs(times[0] - 2.5) < 1e-12 and abs(times[1] - 78 / 7) < 1e-12


def test_explorer_motion_matches_python():
    """The animated strategies of the explorer: the phase times and the positions of the
    motorcycle, the passenger and the walker, against the plan and the strategy formulas."""
    from page_tests import explorer_require, node_json

    alphas = [1.5, 2, 4, 13, 30]
    got = node_json(f"const m = {explorer_require()}; const out = [];"
                    f"for (const a of {alphas}) for (const s of ['wait', 'meanwhile', 'optimal']) {{"
                    "  const ph = m.motorcyclePhases(s, a); const ts = [];"
                    "  for (let i = 0; i <= 200; i++) ts.push(ph.T * i / 200);"
                    "  out.push({ a, s, ph, pos: ts.map((t) => [t, ...m.motorcyclePositions(s, a, t)]), at2: m.motorcyclePositions(s, a, ph.t2) }); }"
                    "console.log(JSON.stringify(out));")
    for r in got:
        a = Fr(r["a"]).limit_denominator(100)
        T = {"wait": q0026.t_wait(a), "meanwhile": q0026.t_walk_meanwhile(a), "optimal": q0026.t_optimal(a)}[r["s"]]
        assert abs(r["ph"]["T"] - float(T)) < 1e-12, r["s"]
        if r["s"] == "optimal":
            pl = q0026.plan(a)
            assert abs(r["ph"]["t1"] - float(pl["t1"])) < 1e-12 and abs(r["ph"]["t2"] - float(pl["t2"])) < 1e-12
        pos = r["pos"]
        assert pos[0][1:] == [0, 0, 0] and all(abs(v - 1) < 1e-9 for v in pos[-1][1:])   # all at A, then all at B
        for (t, b0, p0, w0), (u, b1, p1, w1) in zip(pos, pos[1:]):
            dt = u - t
            for v0, v1, who in ((b0, b1, "bike"), (p0, p1, "pass"), (w0, w1, "walk")):
                assert -1e-9 <= v0 <= 1 + 1e-9
                speed = (v1 - v0) / dt
                # a speed is 0 (waiting), 1 / alpha (walking) or +-1 (riding), or a knot between two
                legal = any(abs(speed - s) < 1e-6 for s in (0, 1 / float(a), 1, -1))
                knot = any(t < k < u + 1e-12 for k in (r["ph"]["t1"], r["ph"]["t2"]))
                assert legal or knot, (r["s"], r["a"], who, t, speed)
            # a rider is on the motorcycle whenever he moves at the motorcycle's speed
            if abs((p1 - p0) / dt - 1) < 1e-6: assert abs(p0 - b0) < 1e-9 or any(t < k < u + 1e-12 for k in (r["ph"]["t1"], r["ph"]["t2"]))
        # the walker is picked up exactly where the motorcycle meets him
        b, _, w = r["at2"]
        assert abs(b - w) < 1e-9


def test_explorer_riders_follow_up():
    """The k-rider follow-up in the box: the symmetric shuttle of the explorer is the
    test's `shuttle` (everyone arrives at the formula's time, the last drop is B), two
    riders reproduce the page's motion for every strategy, the waiting plan takes
    2k - 1 rides, and the walking plan is a Python port of the same meeting rule."""
    from page_tests import explorer_require, node_json

    def meanwhile_T(alpha, k):
        a = Fr(alpha)
        t = Fr(0)
        for i in range(k):
            P = t / a
            tb = t + 1 - P
            t = tb + (1 - tb / a) / (1 + 1 / a) if i < k - 1 else tb
        return t

    alphas = [1.5, 2, 4, 13, 30]
    got = node_json(f"const m = {explorer_require()}; const out = [];"
                    f"for (const a of {alphas}) for (const k of [1, 2, 3, 4, 5]) for (const s of ['wait', 'meanwhile', 'optimal']) {{"
                    "  const p = m.motorcycleRiders(s, a, k); const ts = []; for (let i = 0; i <= 120; i++) ts.push(p.T * i / 120);"
                    "  out.push({ a, k, s, T: p.T, ride: p.ride, ends: p.riders.map((r) => r[r.length - 1]), bikeEnd: p.bike[p.bike.length - 1], Tk: m.motorcycleTimeK(a, k),"
                    "    pos: ts.map((t) => [t, ...m.motorcycleAt(p, t)]), two: k === 2 ? ts.map((t) => m.motorcyclePositions(s, a, t)) : null }); }"
                    "console.log(JSON.stringify(out));")
    for r in got:
        a, k, s = Fr(r["a"]).limit_denominator(100), r["k"], r["s"]
        if s == "optimal":
            arrivals, bike, drops = shuttle(a, k, best_ride(a, k))
            assert abs(r["T"] - float(formula(a, k))) < 1e-12 and abs(r["Tk"] - float(formula(a, k))) < 1e-12, (a, k)
            assert abs(r["ride"] - float(best_ride(a, k))) < 1e-12 and drops[-1] == 1
        elif s == "wait":
            assert abs(r["T"] - (2 * k - 1)) < 1e-12
        else:
            assert abs(r["T"] - float(meanwhile_T(a, k))) < 1e-9, (a, k)
        for t_end, x_end in r["ends"]:
            assert abs(t_end - r["T"]) < 1e-9 and abs(x_end - 1) < 1e-9, (a, k, s)
        assert abs(r["bikeEnd"][0] - r["T"]) < 1e-9 and abs(r["bikeEnd"][1] - 1) < 1e-9
        pos = r["pos"]
        assert all(abs(v) < 1e-9 for v in pos[0][1:]) and all(abs(v - 1) < 1e-9 for v in pos[-1][1:])
        for row in pos:
            assert all(-1e-9 <= v <= 1 + 1e-9 for v in row[1:])
        if r["two"] is not None:
            for row, ref in zip(pos, r["two"]):
                assert all(abs(u - v) < 1e-9 for u, v in zip(row[1:], ref)), (a, s)


def test_drop_point_in_the_text():
    """The proof's drop-point paragraph: with the drop at d the passenger arrives at
    d + alpha (1 - d) (falling in d), the walker at 1 + 2 (alpha - 1) d / (alpha + 1)
    (rising in d), and they meet at d = (alpha + 1) / (alpha + 3), 7/8 and 2.5 h for 13."""
    for alpha in (Fr(3, 2), 2, 4, 13, 30):
        a = Fr(alpha)
        for i in range(0, 41):
            d = Fr(i, 40)
            dt = meet(d, d / a, a)
            walker = d + dt + (1 - (d - dt))
            assert walker == 1 + 2 * (a - 1) / (a + 1) * d
        d = (a + 1) / (a + 3)
        assert d + a * (1 - d) == 1 + 2 * (a - 1) / (a + 1) * d == formula(a)
    assert (Fr(14, 16), formula(13)) == (Fr(7, 8), Fr(5, 2))


def test_lower_bound_in_the_text():
    """The general bound of the proof (AB = 1, t1 = 1): per person T >= f + b + alpha (1 - f + b),
    sum f <= 2 Mf, sum b >= Mb >= Mf - 1, Mf + Mb <= T, so (alpha + 3) T >= 3 alpha + 1 for
    alpha >= 3. The chain is exact algebra, and the page's plan meets every step with equality."""
    for alpha in (3, Fr(7, 2), 4, 13, 30, 1000):
        a = Fr(alpha)
        p = q0026.plan(a)
        T = p["T"]
        # the chain at T: 3T >= 2 alpha - 1 + (3 - alpha) (T + 1) / 2  <=>  (alpha + 3) T >= 3 alpha + 1
        assert (3 * T - (2 * a - 1 + (3 - a) * (T + 1) / 2)) * 2 == (a + 3) * T - (3 * a + 1)
        assert (a + 3) * T == 3 * a + 1
        # who rides what in the plan: driver A -> D -> C -> B, passenger A -> D, walker C -> B
        f = {"driver": p["D"] + (1 - p["C"]), "passenger": p["D"], "walker": 1 - p["C"]}
        b = {"driver": p["D"] - p["C"], "passenger": 0, "walker": 0}
        Mf, Mb = p["D"] + (1 - p["C"]), p["D"] - p["C"]
        for who in f:
            assert T == f[who] + b[who] + a * (1 - f[who] + b[who]), who
        assert sum(f.values()) == 2 * Mf and sum(b.values()) == Mb == Mf - 1 and Mf + Mb == T
        assert 3 * T == 3 * a + (1 - a) * sum(f.values()) + (1 + a) * sum(b.values())
        assert 3 * T == 2 * a - 1 + (3 - a) * Mf and Mf == (T + 1) / 2


def test_explorer_waits_and_numbers():
    """The box's comparison text: who reaches B early in a plan and how long he waits there,
    and the plan's points written as 7/8 (a fraction up to sixteenths) or three decimals."""
    from page_tests import explorer_require, node_json

    alphas = [2, 4, 13, 30]
    got = node_json(f"const m = {explorer_require()}; const out = [];"
                    f"for (const a of {alphas}) for (const k of [1, 2, 3]) for (const s of ['wait', 'meanwhile', 'optimal'])"
                    "  out.push({ a, k, s, w: m.motorcycleWaits(m.motorcycleRiders(s, a, k)) });"
                    "console.log(JSON.stringify(out));")
    for r in got:
        a, k, s, w = Fr(r["a"]), r["k"], r["s"], r["w"]
        assert len(w) == k and abs(w[-1]["wait"]) < 1e-9          # the last rider never waits
        if s == "optimal":
            assert all(abs(x["wait"]) < 1e-9 for x in w)
        if s == "wait":                                           # rider i at 2i + 1, the last at 2k - 1
            assert [round(x["at"], 9) for x in w] == [2 * i + 1 for i in range(k)]
        if s == "meanwhile" and k == 2:
            assert abs(w[0]["at"] - 1) < 1e-12 and abs(w[0]["wait"] - float(2 * (a - 1) / (a + 1))) < 1e-12
    # 13: the passenger of "the second walks meanwhile" waits 12/7 h at B
    assert 2 * (Fr(13) - 1) / (13 + 1) == Fr(12, 7)
    nums = node_json(f"const m = {explorer_require()};"
                     "console.log(JSON.stringify([7 / 8, 1 / 8, 2 / 14, 31 / 41, 2.5, 1, 0, 19 / 7, 0.9876].map((v) => m.motorcycleExact(v))));")
    assert nums == ["7/8", "1/8", "1/7", "0.756", "5/2", "1", "0", "19/7", "0.988"]


def test_lower_bound_limits():
    """Where the proof's chain stops: for 1 < alpha < 3 its inequalities admit a shorter time
    than the formula (alpha = 2: T = 4/3 with f = 2/3, b = 0, Mf = 1, Mb = 0, against 7/5); the
    fixed-driver bound min over r of max(2k r - 1, r + alpha (1 - r)) is the formula for every
    alpha > 1; and with k + 1 people the chain ends in (alpha + 2k - 1) T >= (2k - 1) alpha + 1
    for alpha >= 3, met with equality by the symmetric shuttle."""
    a = Fr(2)
    T, f, b, Mf, Mb = Fr(4, 3), Fr(2, 3), Fr(0), Fr(1), Fr(0)
    assert T >= f + b + a * (1 - f + b) and 3 * f <= 2 * Mf and 3 * b >= Mb >= Mf - 1 and Mf + Mb <= T
    assert T < formula(a) == Fr(7, 5)
    for k in range(1, 7):
        for alpha in (Fr(11, 10), Fr(3, 2), 2, Fr(5, 2), 3, 13, 50):
            a = Fr(alpha)
            r = (a + 1) / (a + 2 * k - 1)
            assert 2 * k * r - 1 == r + a * (1 - r) == formula(a, k)
            grid = [Fr(i, 200) for i in range(201)]
            assert min(max(2 * k * u - 1, u + a * (1 - u)) for u in grid) >= formula(a, k)
        for alpha in (3, Fr(7, 2), 4, 13, 50):
            a = Fr(alpha)
            T = formula(a, k)
            # (k + 1) T >= k alpha - 1 + (3 - alpha) Mf with Mf <= (T + 1) / 2, rearranged
            assert (k + 1) * T == k * a - 1 + (3 - a) * (T + 1) / 2
            assert (a + 2 * k - 1) * T == (2 * k - 1) * a + 1
    assert (Fr(13) + 5) * formula(13, 3) == 5 * 13 + 1


def test_new_numbers_on_the_page():
    """The derivation of the middle row, the alpha = 2 follow-up and the box tasks."""
    for alpha in (Fr(3, 2), Fr(2), Fr(4), Fr(13)):
        a = alpha
        back = (1 - 1 / a) / (1 + 1 / a)          # the motorcycle at B, the walker at 1 / alpha
        assert back == (a - 1) / (a + 1) and 1 + 2 * back == q0026.t_walk_meanwhile(a)
    assert 2 * (Fr(12, 14)) == Fr(12, 7) and q0026.t_walk_meanwhile(13) == Fr(19, 7)
    assert q0026.plan(Fr(2))["D"] == Fr(3, 5) and formula(2) == Fr(7, 5)
    assert best_ride(13, 3) == Fr(7, 9) and formula(13, 3) == Fr(11, 3)

    def arrivals(d, a=13):
        d = Fr(d)
        dt = meet(d, d / a, a)
        return d + (1 - d) * a, d + dt + (1 - (d - dt))
    assert arrivals(Fr(3, 4)) == (4, 1 + Fr(24, 14) * Fr(3, 4))
    assert round(float(arrivals(Fr(3, 4))[1]), 3) == 2.286
    p, w = arrivals(Fr(95, 100))
    assert w > p and round(float(w), 3) == 2.629


def test_quick_solution_in_the_text():
    """The owner's quick solution (symmetry, then the motorcycle's time, then a lower bound
    from the total progress of the three), recomputed exactly."""
    a = Fr(13)
    d = Fr(7, 8)
    assert 13 - 12 * d == 4 * d - 1 == Fr(5, 2)            # 13 - 12d = 4d - 1 at d = 7/8
    assert (1 - d, d) == (Fr(1, 8), Fr(7, 8))              # picked up after 1/8, dropped at 7/8
    fwd, back, stop = 2 + 1 / a, -1 + 2 / a, 3 / a
    assert (fwd, back) == (Fr(27, 13), Fr(-11, 13)) and (fwd + back) / 2 == Fr(8, 13) > stop
    T = Fr(5, 2)
    bound = lambda T: fwd * (T + 1) / 2 + back * (T - 1) / 2
    assert all(bound(T) == (16 * T + 38) / 26 for T in (Fr(0), Fr(1), Fr(5, 2), Fr(7)))
    assert bound(T) == 3 and bound(T - Fr(1, 1000)) < 3     # T >= 2.5, and 2.5 is reached
    # the general formula: d = (t0 + t1) / (t0 + 3 t1), T = t1 (3 t0 + t1) / (t0 + 3 t1), and
    # the same progress bound gives it for every alpha > 1 (stopping loses for alpha >= 3)
    for t0 in (Fr(13), Fr(4), Fr(3), Fr(7, 2)):
        t1 = Fr(1)
        dd = (t0 + t1) / (t0 + 3 * t1)
        assert dd * t1 + (1 - dd) * t0 == (4 * dd - 1) * t1 == t1 * (3 * t0 + t1) / (t0 + 3 * t1)
        v0, v1 = 1 / t0, 1 / t1
        Tg = t1 * (3 * t0 + t1) / (t0 + 3 * t1)
        assert (2 * v1 + v0) * (Tg + t1) / 2 + (2 * v0 - v1) * (Tg - t1) / 2 == 3
        assert ((2 * v1 + v0) + (2 * v0 - v1)) / 2 >= 3 * v0   # stopping does not help, t0 >= 3 t1
    assert (3 * 13 + 1, 13 + 3) == (40, 16) and Fr(40, 16) == Fr(5, 2)
    PAGE = (ROOT / "docs" / "questions" / "junior" / "0026-three-people-one-motorcycle.md").read_text(encoding="utf-8")
    for words in ["T = d \\cdot 1 + (1 - d) \\cdot 13 = 13 - 12d", "T = d + (2d - 1) + d = 4d - 1",
                  "\\tfrac{16T + 38}{26}", "\\frac{40}{16} = 2.5", "\\tfrac{8}{13}"]:
        assert words in PAGE, words


def test_bus_part_in_the_text():
    """Part B (the owner's generalization): a vehicle with M seats and N people. With
    k = ceil((N-1)/(M-1)) groups the plan is the k-rider motorcycle plan; the progress bound
    meets it when (M-1) divides (N-1) and alpha >= (M+1)/(M-1)."""
    t1 = Fr(1)
    for alpha in (Fr(13), Fr(3), Fr(5, 2), Fr(7)):
        t0 = alpha * t1
        v0, v1 = 1 / t0, 1 / t1
        for k in range(1, 7):
            d = (t0 + t1) / (t0 + (2 * k - 1) * t1)
            T = t1 * ((2 * k - 1) * t0 + t1) / (t0 + (2 * k - 1) * t1)
            assert d == best_ride(alpha, k) and T == formula(alpha, k)
            assert d * t1 + (1 - d) * t0 == (2 * k * d - 1) * t1 == T    # rider = vehicle
            arrivals, t_vehicle, _ = shuttle(alpha, k, d)
            assert set(arrivals) == {T} and t_vehicle == T
        for M in range(2, 6):
            for N in range(2, 16):
                k = -(-(N - 1) // (M - 1))
                # forward full for f, back with the driver alone for b: f - b = t1, f + b = T
                full, back = M * v1 + (N - M) * v0, -v1 + (N - 1) * v0
                T = (N - (full - back) / 2 * t1) / ((full + back) / 2)    # the bound, solved
                assert (full + back) / 2 * T + (full - back) / 2 * t1 == N
                if N - 1 == k * (M - 1):
                    assert T == formula(alpha, k)
                    assert ((alpha + 2 * k - 1) * T == ((2 * k - 1) * alpha + 1) * t1)
                else:
                    assert T < formula(alpha, k)                      # empty seats: not tight
                # driving a pair beats standing exactly when (M-1) v1 >= (M+1) v0
                assert ((full + back) / 2 >= N * v0) == ((M - 1) * v1 >= (M + 1) * v0) \
                    == (alpha >= Fr(M + 1, M - 1))
    # a fixed driver (no one else walks along): v1 >= v0, i.e. t0 >= t1
    assert all((Fr(M + 1, M - 1) <= a) == ((M - 1) / Fr(1) >= (M + 1) / a)
               for M in range(2, 6) for a in (Fr(1), Fr(2), Fr(3), Fr(13)))
    # the page's numbers: alpha = 13 gives (13k - 6)/(k + 6); M = 4, N = 10: k = 3, 7/9, 11/3
    assert all(formula(13, k) == Fr(13 * k - 6, k + 6) for k in range(1, 8))
    assert formula(13, 2) == Fr(5, 2) and formula(13, 3) == Fr(11, 3) and best_ride(13, 3) == Fr(7, 9)
    assert -(-(10 - 1) // (4 - 1)) == 3 and formula(13, 1) == 1 and Fr(11, 3) * 60 == 220
    PAGE = (ROOT / "docs" / "questions" / "junior" / "0026-three-people-one-motorcycle.md").read_text(encoding="utf-8")
    for words in ["{ #part-a }", "{ #part-b }", "\\frac{13k - 6}{k + 6}", "\\tfrac79",
                  "\\left\\lceil \\frac{N - 1}{M - 1} \\right\\rceil", "T = (2kd - 1)\\, t_1"]:
        assert words in PAGE, words
