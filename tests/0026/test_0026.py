"""Question 0026 (four friends, one bicycle) has no code on the page; these tests replay the
plans as motion on the road (exact fractions), check every number the page states, its
proofs' arithmetic, the box's models against the Python reference, and that the figures and
tables are the generator's output."""

import sys
from fractions import Fraction as Fr

from extract_code import ROOT

sys.path.insert(0, str(ROOT / "tools" / "figures"))
import q0026  # noqa: E402

PAGE = ROOT / "docs" / "questions" / "junior" / "0026-four-friends-one-bicycle.md"

# Units: AB = 1, ride time 1 (t1 = 1), on foot 1 / alpha. The page: ride 30 minutes,
# walk 150 (alpha = 5), run 75 (alpha = 5/2).
WALK, RUN = Fr(5), Fr(5, 2)


def meet(bike, walker, alpha):
    """Time until a bicycle riding back from `bike` meets a walker coming from `walker`."""
    return (bike - walker) / (1 + Fr(1, 1) / alpha)


def shuttle(alpha, k, ride):
    """k friends need a ride; each rides `ride` forward from the pick-up point, then walks.
    The bicycle never waits: forward with one, back to the walking group, again.
    Returns the arrival time of each friend and of the bicycle, and the drop points."""
    a = Fr(alpha)
    t, group = Fr(0), Fr(0)
    arrivals, drops = [], []
    for i in range(k):
        start = group
        t += ride
        group += ride / a
        drop = start + ride
        drops.append(drop)
        arrivals.append(t + (1 - drop) * a)
        if i < k - 1:
            dt = meet(drop, group, alpha)
            t += dt
            group += dt / a
    return arrivals, t, drops


def drop_plan(alpha, k, d):
    """The proof panel's plans: friends 1 .. k - 1 ride d and walk on, the bicycle goes
    back to the group each time and takes friend k from where it meets him to B.
    Returns (the arrival of the friends who walk at the end, the arrival of friend k)."""
    a = Fr(alpha)
    t, group, firsts = Fr(0), Fr(0), []
    for _ in range(k - 1):
        drop, t = group + d, t + d
        group += d / a
        firsts.append(t + (1 - drop) * a)
        dt = meet(drop, group, a)
        t, group = t + dt, group + dt / a
    last = t + (1 - group)
    return firsts, last


def best_ride(alpha, k):
    a = Fr(alpha)
    return (a + 1) / (a + 2 * k - 1)


def formula(alpha, k=3):
    a = Fr(alpha)
    return ((2 * k - 1) * a + 1) / (a + 2 * k - 1)


def text():
    return PAGE.read_text(encoding="utf-8")


def test_part_a_numbers():
    """Part A: d = 3/5, T = 78 minutes, from both sides of the equation."""
    d = Fr(3, 5)
    assert 150 - 120 * d == 180 * d - 30 == 78
    assert 30 * d + 150 * (1 - d) == 30 * (6 * d - 1) == 78
    assert (3 * d, 3 * d - 1) == (Fr(9, 5), Fr(4, 5))             # forward 9 fifths, back 4
    assert best_ride(WALK, 3) == d and formula(WALK) * 30 == 78
    assert q0026.t_shuttle(WALK) * 30 == 78 and q0026.shuttle_ride(WALK, 3) == d
    arrivals, bike, drops = shuttle(WALK, 3, d)
    assert arrivals == [Fr(13, 5)] * 3 and bike == Fr(13, 5)
    assert [x * 5 for x in drops] == [3, 4, 5]
    # the check: 13 fifths by bicycle at 6 minutes each; 3 ridden and 2 walked per friend
    assert (9 + 4) * 6 == 3 * 6 + 2 * 30 == 78
    # the trips table: 0 -> 3, 3 -> 1, 1 -> 4, 4 -> 2, 2 -> 5, ending 0:18 .. 1:18
    trips = q0026.trips(WALK)
    assert [(a * 5, b * 5) for _, a, b, _, _ in trips] == [(0, 3), (3, 1), (1, 4), (4, 2), (2, 5)]
    assert [t * 30 for *_, t, _ in trips] == [18, 30, 48, 60, 78]
    # the walkers reach point 1 at minute 30 and point 2 at minute 60
    assert Fr(1, 5) * WALK * 30 == 30 and Fr(2, 5) * WALK * 30 == 60
    assert 3 - 1 == 4 - 2 == 2


def test_part_a_with_distance_and_speeds():
    """The long way of part A: any distance gives v = 5w, D = 3X/5 and 13/10 hours."""
    for x in (Fr(1), Fr(25, 2), Fr(40)):
        v, w = x / Fr(1, 2), x / Fr(5, 2)
        assert v == 5 * w
        big = Fr(3, 5) * x
        assert 6 * big - x == big + 5 * (x - big)
        assert big / v + (x - big) / w == (6 * big - x) / v == Fr(13, 10)
        for d in (Fr(1, 2), Fr(3, 5), Fr(1)):
            assert d * x / v + (x - d * x) / w == x / w * (1 - 4 * d / 5)
            assert (6 * d * x - x) / v == x / w * (6 * d / 5 - Fr(1, 5))
    assert Fr(13, 10) * 60 == 78
    assert r"\frac{6d}{5} - \frac15 &= 1 - \frac{4d}{5}" in text()


def test_part_a_strategies():
    assert q0026.t_wait() * 30 == 150 == WALK * 30
    assert q0026.t_meanwhile(WALK) * 30 == Fr(290, 3) and round(float(Fr(290, 3)), 1) == 96.7
    for alpha in (2, 4, 5, 13, 50):
        a = Fr(alpha)
        assert q0026.t_shuttle(a) < q0026.t_meanwhile(a) < q0026.t_wait()


def test_part_a_bound():
    """Progress in fifths per 30 minutes: forward 12, back -2, parked 4. The forward ride
    without a return lasts at most 30 minutes; after it, a pair (back, forward) gives 5 per
    30 minutes, parking 4. So T >= 30 + 8/5 * 30 = 78; in general the same chain gives the
    shuttle's time for every alpha >= 3."""
    fwd, back, park = 5 + 5 + 1 + 1, -5 + 1 + 1 + 1, 1 + 1 + 1 + 1
    assert (fwd, back, park) == (12, -2, 4)
    assert (fwd + back) / 2 == 5 > park
    assert 20 - fwd == 8 and Fr(8, 5) * 30 == 48 and 30 + 48 == 78
    for alpha in (3, 4, 5, Fr(13, 2), 13, 50):
        a = Fr(alpha)
        # per ride time: forward 2 + 2/a, back -1 + 3/a, parked 4/a; need 4
        F, Bk, P = 2 + 2 / a, -1 + 3 / a, 4 / a
        assert ((F + Bk) / 2 >= P) == (a >= 3)
        T = 1 + (4 - F) / ((F + Bk) / 2)
        assert T == formula(a)


def test_part_b_numbers():
    """Part B: the relay (p = 1/2, 52.5 minutes) and the shuttle with running (d = 7/15, 54)."""
    p = Fr(1, 2)
    assert 75 - 45 * p == 30 + 45 * p == Fr(105, 2)
    assert 30 * p + 75 * (1 - p) == 75 * p + 30 * (1 - p)
    assert q0026.t_relay(RUN) * 30 == Fr(105, 2) and q0026.t_relay(WALK) * 30 == 90
    pl = q0026.relay(RUN)
    assert pl["bike"] == [(0, 0), (Fr(1, 2), Fr(1, 2)), (Fr(5, 4), Fr(1, 2)), (Fr(7, 4), 1)]
    assert [k[-1] for k in pl["friends"]] == [(Fr(7, 4), 1)] * 4
    assert [t * 30 for t, _ in pl["bike"]] == [0, 15, Fr(75, 2), Fr(105, 2)]
    d = Fr(7, 15)
    assert 180 * d - 30 == 75 - 45 * d == 54 and best_ride(RUN, 3) == d and formula(RUN) * 30 == 54
    # each rides half (15 minutes) and runs half (37.5)
    assert Fr(1, 2) * 30 + Fr(1, 2) * 75 == Fr(105, 2)


def test_part_b_factor_three_and_bound():
    """(2v + 2w) + (-v + 3w) >= 8w <=> v >= 3w; 150/30 = 5 >= 3 and 75/30 = 2.5 < 3. The
    bound in fifths per 15 minutes: forward 7, back 0.5, parked 4; 30 minutes of forward
    give 14, the rest needs 6 at 4 per 15 minutes (parking beats 7.5 per 30), 22.5 more."""
    for v in (1, 2, 3, 4, 7):
        for w in (1, 2, 3):
            assert ((2 * v + 2 * w) + (-v + 3 * w) >= 8 * w) == (v >= 3 * w)
    assert Fr(150, 30) == 5 and Fr(75, 30) == Fr(5, 2)
    fwd, back, park = Fr(5, 2) * 2 + 2, Fr(-5, 2) + 3, 4
    assert (fwd, back, park) == (7, Fr(1, 2), 4)
    assert 2 * fwd == 14 and 20 - 14 == 6 and back + fwd == Fr(15, 2) < 2 * park == 8
    assert Fr(6, 4) * 15 == Fr(45, 2) and 30 + Fr(45, 2) == Fr(105, 2)
    # the relay meets the bound for any even number n of friends and alpha <= 3:
    # T = 1 + (n - 2)(alpha - 1) / n, with n / 2 groups each riding 2 / n of the road
    for n in (2, 4, 6, 8):
        for alpha in (Fr(11, 10), Fr(3, 2), 2, Fr(5, 2), 3):
            a = Fr(alpha)
            F, P = 2 + (n - 2) / a, n / a                       # per ride time
            T = 1 + (n - F) / P
            assert T == 1 + Fr(n - 2) * (a - 1) / n == q0026.t_relay(a, n)
            back = -1 + (n - 1) / a
            assert (F + back) / 2 <= P                          # parking is no worse below 3


def test_summary_and_threshold():
    """The summary table (48% and 30%), and alpha = 3 (90 minutes on foot): both plans 60."""
    assert round(float((150 - 78) / Fr(150) * 100)) == 48
    assert round(float((75 - Fr(105, 2)) / Fr(75) * 100)) == 30
    assert formula(3) * 30 == q0026.t_relay(3) * 30 == 60
    for alpha in (Fr(11, 10), 2, Fr(5, 2), 3, 4, 5, 13):
        a = Fr(alpha)
        assert formula(a) - (a + 1) / 2 == -(a - 1) * (a - 3) / (2 * (a + 5))
    assert "‏**78**" in text() and "‏**52.5**" in text()


def test_follow_ups():
    # 12.5 km: walk 5, run 10, ride 25 km/h; part A rides 7.5 km and walks 5; part B 6.25 each
    km = Fr(25, 2)
    assert (km / Fr(150, 60), km / Fr(75, 60), km / Fr(30, 60)) == (5, 10, 25)
    assert km * Fr(3, 5) == Fr(15, 2) and km * Fr(2, 5) == 5 and km / 2 == Fr(25, 4)
    # six friends running: three pairs, each rides a third, 10 + 50 = 60; the bound in fifths
    # per 15 minutes: forward 2 * 2.5 + 4 = 9 (18 in 30 minutes), parked 6, needed 30
    assert q0026.t_relay(RUN, 6) * 30 == 60 and Fr(1, 3) * 30 == 10 and Fr(2, 3) * 75 == 50
    assert 2 * 5 + 4 * 2 == 18 and 30 - 18 == 12 and Fr(12, 6) * 15 == 30
    assert (-Fr(5, 2) + 5) + 9 < 2 * 6                          # parking beats back and forth
    assert round(float(formula(RUN, 5) * 30), 1) == 61.3
    # the fixed rider: min over r of max(6r - 1, r + alpha (1 - r)) is the formula
    for alpha in (Fr(11, 10), 2, Fr(5, 2), 5, 13):
        a = Fr(alpha)
        r = best_ride(a, 3)
        assert 6 * r - 1 == r + a * (1 - r) == formula(a)
        grid = [Fr(i, 300) for i in range(301)]
        assert min(max(6 * u - 1, u + a * (1 - u)) for u in grid) >= formula(a)


def test_box_tasks():
    """The page's box tasks: d = 0.5 gives 90 and 70 minutes, d = 0.7 gives 66 and 86; in
    "the others walk meanwhile" friend 1 reaches B after 30 minutes."""
    for d, firsts, last in ((Fr(1, 2), 90, 70), (Fr(7, 10), 66, 86), (Fr(3, 5), 78, 78)):
        f, l = drop_plan(WALK, 3, d)
        assert [x * 30 for x in f] == [firsts, firsts] and l * 30 == last
    assert q0026.t_meanwhile(RUN) > q0026.t_shuttle(RUN) > q0026.t_relay(RUN)
    assert formula(Fr(90, 30)) * 30 == 60


def test_bus_part():
    """Part C (the owner's generalization): M seats and N people, k = ceil((N - 1)/(M - 1))
    groups; the progress bound meets the plan when (M - 1) divides (N - 1) and
    alpha >= (M + 1)/(M - 1)."""
    t1 = Fr(1)
    for alpha in (Fr(13), Fr(5), Fr(3), Fr(5, 2), Fr(7)):
        t0 = alpha * t1
        v0, v1 = 1 / t0, 1 / t1
        for k in range(1, 7):
            d = (t0 + t1) / (t0 + (2 * k - 1) * t1)
            T = t1 * ((2 * k - 1) * t0 + t1) / (t0 + (2 * k - 1) * t1)
            assert d == best_ride(alpha, k) and T == formula(alpha, k)
            assert d * t1 + (1 - d) * t0 == (2 * k * d - 1) * t1 == T
            arrivals, t_vehicle, _ = shuttle(alpha, k, d)
            assert set(arrivals) == {T} and t_vehicle == T
        for M in range(2, 6):
            for N in range(2, 16):
                k = -(-(N - 1) // (M - 1))
                full, back = M * v1 + (N - M) * v0, -v1 + (N - 1) * v0
                T = (N - (full - back) / 2 * t1) / ((full + back) / 2)
                if N - 1 == k * (M - 1):
                    assert T == formula(alpha, k)
                    assert (alpha + 2 * k - 1) * T == ((2 * k - 1) * alpha + 1) * t1
                else:
                    assert T < formula(alpha, k)
                assert ((full + back) / 2 >= N * v0) == ((M - 1) * v1 >= (M + 1) * v0) \
                    == (alpha >= Fr(M + 1, M - 1))
    # the page's numbers: 150 and 30 give (5k - 2)/(k + 2) * 30; 60 at k = 2, 78 at k = 3
    assert all(formula(5, k) == Fr(5 * k - 2, k + 2) for k in range(1, 8))
    assert formula(5, 2) * 30 == 60 and formula(5, 3) * 30 == 78
    assert -(-(10 - 1) // (4 - 1)) == 3 and best_ride(5, 3) == Fr(3, 5)
    for words in ["{ #part-a }", "{ #part-b }", "{ #part-c }", "\\frac{5k - 2}{k + 2} \\cdot 30",
                  "\\left\\lceil \\frac{N - 1}{M - 1} \\right\\rceil", "T = (2kd - 1)\\, t_1",
                  "\\[ T = 30d + 150\\,(1 - d) = 150 - 120d \\]", "\\[ T \\ge 30 + 22.5 = 52.5 \\]"]:
        assert words in text(), words


def test_figures_up_to_date():
    from page_tests import assert_figures_match

    assert_figures_match(26)


def test_explorer_plans_match_python():
    """The box's four plans against the Python reference: the shuttle and the relay knot by
    knot, the waiting and the walking plans by their times; everyone ends at B at T."""
    from page_tests import explorer_require, node_json

    alphas = [1.5, 2, 2.5, 3, 5, 13]
    got = node_json(f"const m = {explorer_require()}; const out = [];"
                    f"for (const a of {alphas}) for (const k of [1, 2, 3, 4, 5]) for (const s of ['wait', 'meanwhile', 'optimal', 'relay']) {{"
                    "  const p = m.motorcycleRiders(s, a, k); const ts = []; for (let i = 0; i <= 120; i++) ts.push(p.T * i / 120);"
                    "  out.push({ a, k, s, T: p.T, ride: p.ride, bike: p.bike, driver: p.driver, riders: p.riders, Tk: m.motorcycleTimeK(a, k), Tr: m.motorcycleTimeRelay(a, k),"
                    "    pos: ts.map((t) => [t, ...m.motorcycleAt(p, t)]) }); }"
                    "console.log(JSON.stringify(out));")
    close = lambda u, v: all(abs(float(x) - float(y)) < 1e-9 for x, y in zip(u, v))
    dd = lambda knots: [p for i, p in enumerate(knots) if i == 0 or not close(p, knots[i - 1])]
    for r in got:
        a, k, s = Fr(r["a"]).limit_denominator(100), r["k"], r["s"]
        if s == "optimal":
            ref = q0026.shuttle(a, k)
            assert abs(r["T"] - float(ref["T"])) < 1e-12 and abs(r["Tk"] - float(formula(a, k))) < 1e-12
            assert abs(r["ride"] - float(best_ride(a, k))) < 1e-12
            assert all(close(p, q) for p, q in zip(dd(r["bike"]), ref["bike"])) and len(dd(r["bike"])) == len(ref["bike"])
            for mine, theirs in zip(r["riders"], ref["riders"]):
                mine = dd(mine)
                assert len(mine) == len(theirs) and all(close(p, q) for p, q in zip(mine, theirs)), (a, k)
        elif s == "relay":
            ref = q0026.relay(a, k + 1)
            assert abs(r["T"] - float(ref["T"])) < 1e-12 and abs(r["Tr"] - float(ref["T"])) < 1e-12
            assert all(close(p, q) for p, q in zip(dd(r["bike"]), ref["bike"])) and len(dd(r["bike"])) == len(ref["bike"])
            people = [dd(x) for x in [r["driver"]] + r["riders"]]
            for mine, theirs in zip(people, ref["friends"]):
                assert len(mine) == len(theirs) and all(close(p, q) for p, q in zip(mine, theirs)), (a, k)
        elif s == "wait":
            assert abs(r["T"] - float(q0026.t_wait(k))) < 1e-12
        else:
            assert abs(r["T"] - float(q0026.t_meanwhile(a, k))) < 1e-9, (a, k)
        pos = r["pos"]
        assert all(abs(v) < 1e-9 for v in pos[0][1:]) and all(abs(v - 1) < 1e-9 for v in pos[-1][1:])
        for (t, *x0), (u, *x1) in zip(pos, pos[1:]):
            for v0, v1 in zip(x0, x1):
                assert -1e-9 <= v0 <= 1 + 1e-9
                speed = (v1 - v0) / (u - t)
                # a speed is 0, 1 / alpha (on foot) or +-1 (riding), or a knot falls between
                legal = any(abs(speed - c) < 1e-6 for c in (0, 1 / float(a), 1, -1))
                knot = any(t < kk < u + 1e-12 for kk in (q for q, _ in (r["bike"] + r["driver"] + sum(r["riders"], []))))
                assert legal or knot, (s, a, k, t, speed)


def test_explorer_proof_panel():
    """The proof panel: the two arrival times against d, against the exact replay
    drop_plan, their meeting point the plan's ride, and the largest d with every drop
    before B."""
    from page_tests import explorer_require, node_json

    cases = [(a, k, i / 40) for a in (2, 2.5, 5, 13) for k in (2, 3, 4) for i in range(41)]
    got = node_json(f"const m = {explorer_require()};"
                    f"console.log(JSON.stringify({[list(c) for c in cases]}.map(([a, k, d]) => [m.motorcycleDrop(a, d, k), m.motorcycleDropMax(a, k)])));")
    for (alpha, k, d), (out, dmax) in zip(cases, got):
        a, d = Fr(alpha).limit_denominator(10), Fr(d).limit_denominator(40)
        assert abs(dmax - float(1 if k <= 2 else (a + 1) / (a + 2 * k - 3))) < 1e-12
        if d > Fr(dmax).limit_denominator(1000):
            continue
        firsts, last = drop_plan(a, k, d)
        assert all(x == d + (1 - d) * a for x in firsts)
        assert abs(out["passenger"] - float(d + (1 - d) * a)) < 1e-12
        assert abs(out["walker"] - float(last)) < 1e-12, (alpha, k, d)
        if k == 2:
            assert abs(out["C"] - float(d - meet(d, d / a, a))) < 1e-12
    for alpha in (2, 5, 13):
        for k in (2, 3, 4):
            best = node_json(f"const m = {explorer_require()}; const r = m.motorcycleDrop({alpha}, {float(best_ride(alpha, k))}, {k});"
                             "console.log(JSON.stringify(r));")
            assert abs(best["passenger"] - best["walker"]) < 1e-12 and abs(best["T"] - float(formula(alpha, k))) < 1e-12


def test_explorer_two_riders_and_numbers():
    """The two-rider segments (motorcyclePlan) against the shuttle, the waits, and the
    numbers written as 3/5 (a fraction up to sixteenths) or three decimals."""
    from page_tests import explorer_require, node_json

    alphas = [1.5, 2, 4, 5, 13]
    got = node_json(f"const m = {explorer_require()};"
                    f"console.log(JSON.stringify({alphas}.map((a) => m.motorcyclePlan(a))));")
    for alpha, p in zip(alphas, got):
        a = Fr(alpha).limit_denominator(10)
        assert abs(p["T"] - float(formula(a, 2))) < 1e-12 and abs(p["D"] - float(best_ride(a, 2))) < 1e-12
    w = node_json(f"const m = {explorer_require()}; const out = [];"
                  "for (const a of [2, 5, 13]) for (const k of [1, 2, 3]) for (const s of ['wait', 'meanwhile', 'optimal', 'relay'])"
                  "  out.push({ a, k, s, w: m.motorcycleWaits(m.motorcycleRiders(s, a, k)) });"
                  "console.log(JSON.stringify(out));")
    for r in w:
        if r["s"] in ("optimal", "relay"):
            assert all(abs(x["wait"]) < 1e-9 for x in r["w"])
        if r["s"] == "wait":
            assert [round(x["at"], 9) for x in r["w"]] == [2 * i + 1 for i in range(r["k"])]
    nums = node_json(f"const m = {explorer_require()};"
                     "console.log(JSON.stringify([3 / 5, 7 / 15, 1 / 2, 31 / 41, 2.6, 1, 0, 0.9876].map((v) => m.motorcycleExact(v))));")
    assert nums == ["3/5", "7/15", "1/2", "0.756", "13/5", "1", "0", "0.988"]
