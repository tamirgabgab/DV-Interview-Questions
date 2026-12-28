"""Question 0116: the page's Python against q0116.plan() (exact arithmetic) and against an
exhaustive search of the rules with partial trades; every number of the page; the box."""

import itertools
import json
import random
import sys
from fractions import Fraction as F

from extract_code import ROOT, load_python
from page_tests import assert_figures_match, explorer_require, node_json

sys.path.insert(0, str(ROOT / "tools" / "figures"))
import q0116  # noqa: E402

ns = load_python(116)
EX = [100, 200, 196, 300]
T, R = F(25, 100), F(1, 100)


def exact(prices):
    return [F(p) for p in prices]


def pct(cash):
    return round(float(cash - 1) * 100, 1)


def search(prices, tax, rate, short):
    """Every plan of the rules day by day, with halves of the money and of the shares too:
    sell some lots, cover, open a short of at most the shares sold today, buy when no short
    is open. The page says that the parts never help."""
    half, n = (F(0), F(1, 2), F(1)), len(prices)
    net = q0116.after_tax

    def go(d, cash, lots, shorts):
        x = prices[d]
        if d == n - 1:
            return cash + sum(q * (b + net(x - b, tax)) for q, b in lots) + sum(q * net(s - x, tax) for q, s in shorts)
        best = F(0)
        for part in itertools.product(half, repeat=len(lots)):
            sold = sum(k * q for k, (q, _) in zip(part, lots))
            own = cash + sum(k * q * (b + net(x - b, tax)) for k, (q, b) in zip(part, lots))
            kept = tuple(((1 - k) * q, b) for k, (q, b) in zip(part, lots) if k < 1)
            for cover in itertools.product((0, 1), repeat=len(shorts)):
                money = own + sum(q * net(s - x, tax) for k, (q, s) in zip(cover, shorts) if k)
                still = tuple(z for k, z in zip(cover, shorts) if not k)
                if money < 0:
                    continue
                for g in (half if sold and short else half[:1]):
                    now = still + (((sold * g, x),) if g else ())
                    for k in (half if money and not now else half[:1]):
                        lot = ((money * k / x, x),) if k else ()
                        best = max(best, go(d + 1, money * (1 - k) * (1 + rate), kept + lot, now))
        return best

    return go(0, F(1), (), ())


def test_figures_up_to_date():
    assert_figures_match(116)


def test_reference_against_every_plan():
    rng = random.Random(116)
    for t in range(90):
        prices = [rng.randint(3, 14) for _ in range(rng.choice([2, 3, 4]))]
        tax, rate, short = F(rng.randint(0, 4), 4), F(rng.choice([0, 3, 10]), 100), t % 3 != 0
        assert search(exact(prices), tax, rate, short) == q0116.plan(exact(prices), tax, rate, short)[0][-1], (prices, tax, rate)


def test_page_code_against_the_reference():
    rng = random.Random(1160)
    for _ in range(1500):
        hi = rng.choice([4, 14, 300])
        prices = exact(rng.randint(180 if hi == 300 else 1, hi) for _ in range(rng.randint(1, 10)))
        tax, rate = F(rng.randint(0, 10), 10), F(rng.choice([0, 1, 5, 20, 50]), 100)
        a, b = (q0116.plan(prices, tax, rate, s)[0][-1] - 1 for s in (False, True))
        assert ns["best_return"](prices, tax, rate) == a
        assert ns["best_return_short"](prices, tax, rate) == b >= a
        assert ns["best_return_short_fast"](prices, tax, rate) == b
        assert ns["best_return_no_tax"](prices, rate) == ns["best_return"](prices, F(0), rate)
    long = [rng.randint(50, 300) for _ in range(60)]
    assert abs(ns["best_return_short_fast"](long, 0.25, 0.001) / ns["best_return_short"](long, 0.25, 0.001) - 1) < 1e-9


def test_part_a_numbers():
    p = exact(EX)
    assert ns["best_return"](p, T, R) == F(3, 2) and q0116.plan(p, T, R, False)[1] == [(0, 3, None)]
    sv = q0116.share_value
    # the table of the example, per 100
    cash = q0116.plan(p, T, R, False)[0]
    rows = [[round(float(cash[j - 1] * (1 + R) * 100), 2)] + [round(float(cash[i] * sv(p, T, R, i, j) / p[i] * 100), 2) for i in range(j)] for j in (1, 2, 3)]
    assert rows[:2] == [[101.0, 175.0], [176.75, 172.0, 171.5]]
    assert [round(v, 1) for v in rows[2]] == [178.5, 250.0, 240.6, 247.1]
    # the two offers after the same three days
    twice = [(0, 1, None), (2, 3, None)]
    for last, hold, trade in ((300, 250, 247.1), (206, 179.5, 183.5)):
        q = exact([100, 200, 196, last])
        assert float(q0116.run([(0, 3, None)], q, T, R) * 100) == hold
        assert round(float(q0116.run(twice, q, T, R) * 100), 1) == trade
    # the trap of the plan chosen without the tax
    assert q0116.plan(p, F(0), R, False)[1] == twice
    assert (pct(q0116.run(twice, p, F(0), R)), pct(q0116.run([(0, 3, None)], p, F(0), R)), pct(q0116.run(twice, p, T, R))) == (209.2, 200.0, 147.1)


def two_states(prices, tax, rate):
    """The trap: the known DP with a tax, one holding, the one with the most shares."""
    cash, shares, paid = F(1), F(1) / prices[0], prices[0]
    for x in prices[1:]:
        cash = max(cash * (1 + rate), shares * (paid + q0116.after_tax(x - paid, tax)))
        if cash / x > shares:
            shares, paid = cash / x, x
    return cash


def test_two_states_trap():
    p = exact([100, 200, 196, 206])
    assert pct(two_states(p, T, R)) == 79.5 and round(float(ns["best_return"](p, T, R) * 100), 1) == 83.5


def test_part_b_numbers():
    p = exact(EX)
    cash, trades = q0116.plan(p, T, R, True)
    assert pct(cash[-1]) == 151.3 and trades == [(0, 1, 2), (2, 3, None)]
    # the ledger: 100, one share, a short of one share, no interest
    deep = exact([100, 200, 100, 300])
    assert 200 - T * 100 == 175 and 175 + 100 - T * 100 == 250 and F(250, 100) == F(5, 2)
    assert F(5, 2) * 300 - T * F(5, 2) * 200 == 625 and T * F(5, 2) * 200 == 125
    assert ns["best_return_short"](deep, T, F(0)) == F(525, 100)
    assert ns["best_return"](deep, T, F(0)) == F(3375, 1000) and F(175, 100) == F(7, 4)
    # selling at a loss to be allowed to short
    lose = exact([100, 98, 60, 90])
    cash, trades = q0116.plan(lose, T, R, True)
    assert pct(cash[-1]) == 75.3 and trades == [(0, 1, 2), (2, 3, None)]
    assert round(float(ns["best_return"](lose, T, R) * 100), 1) == 40.3
    # the same plan with the loss taken off the short's gain
    offset = (98 * (1 + R) + 38 - T * (38 - 2)) * (60 + 30 - T * 30) / 60 / 100
    assert round(float(offset - 1) * 100) == 76


def test_without_interest_the_dearest_sell_day_wins():
    rng = random.Random(7)
    for _ in range(300):
        p = exact(rng.randint(1, 20) for _ in range(rng.randint(3, 8)))
        tax, j = F(rng.randint(0, 10), 10), len(p) - 1
        values = [q0116.share_value(p, tax, F(0), 0, m, j) for m in range(1, j)]
        assert max(values) == values[p[1:j].index(max(p[1:j]))]


def test_followups():
    """Part a in O(n log n) in principle: with the max(0, ·) dropped every buy day is a line
    in the sell price and the best line is the answer; no losing trade in part a's plan."""
    rng = random.Random(9)
    for _ in range(300):
        p = exact(rng.randint(1, 20) for _ in range(rng.randint(2, 9)))
        tax, rate = F(rng.randint(0, 10), 10), F(rng.choice([0, 2, 10]), 100)
        cash = [F(1)]
        for j in range(1, len(p)):
            cash.append(max([cash[-1] * (1 + rate)] + [c * (tax + (1 - tax) * p[j] / b) for c, b in zip(cash, p)]))
        best, trades = q0116.plan(p, tax, rate, False)
        assert cash == best and all(p[sell] > p[buy] for buy, sell, _ in trades)


def test_box_model():
    rng = random.Random(1161)
    cases = [[EX, .25, .01, True], [EX, .25, .01, False]]
    cases += [[[rng.randint(1, 400) for _ in range(rng.randint(2, 12))], rng.randint(0, 60) / 100, rng.randint(0, 20) / 200, bool(rng.randint(0, 1))] for _ in range(250)]
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify({{ ex: m.cgExamples, r: {json.dumps(cases)}.map(([p, t, r, s]) => {{
        const d = m.cgSolve(p, t, r, s); return [d.map((x) => x.cash), m.cgPlans(p, t, r, s)]; }}) }}));""")
    for (p, tax, rate, short), (cash, plans) in zip(cases, got["r"]):
        t, r = F(tax).limit_denominator(1000), F(rate).limit_denominator(1000)
        want, _ = q0116.plan(exact(p), t, r, short)
        assert all(abs(a / float(b) - 1) < 1e-9 for a, b in zip(cash, want)), p
        assert abs(plans[0]["net"] - float(want[-1] - 1)) < 1e-6 * float(want[-1])
        for q in plans:
            trades = [tuple(d) for d in q["trades"]]
            assert abs(q["net"] - float(q0116.run(trades, exact(p), t, r) - 1)) < 1e-6 * (1 + abs(q["net"]))
            assert q["net"] <= plans[0]["net"] + 1e-6 * (1 + abs(q["net"])) and q["net"] <= q["gross"] + 1e-9
    # what the examples' names say
    ex = got["ex"]

    def trades(mode, key, short, tax=None):
        e = ex[mode][key]
        return q0116.plan(exact(e["prices"]), F(e["tax"] if tax is None else tax, 100), F(str(e["rate"])) / 100, short)[1]

    hold, twice = [(0, 3, None)], [(0, 1, None), (2, 3, None)]
    assert (trades("tax", "page", False), trades("tax", "sell", False), trades("tax", "deep", False)) == (hold, twice, twice)
    assert trades("tax", "rate", False) == [] and trades("tax", "rate", False, 0) == [(0, 3, None)]
    assert (len(trades("tax", "high", False, 0)), trades("tax", "high", False)) == (3, [(0, 5, None)])
    assert trades("short", "lose", True) == [(0, 1, 2), (2, 3, None)] and trades("short", "skip", True) == []
    assert trades("short", "early", True) == [(0, 1, 3)]


def test_box_task_tax_threshold():
    """Part a's task: the tax from which holding beats selling at 200 and buying at 196."""
    p = exact(EX)
    kinds = [len(q0116.plan(p, F(t, 100), R, False)[1]) for t in range(0, 61)]
    assert kinds == sorted(kinds, reverse=True) and kinds[0] == 2 and kinds[25] == 1
    assert kinds.index(1) == TASK_TAX


TASK_TAX = 18


def test_box_typed_prices():
    ok = {"100 200, 196": [100, 200, 196], "1 400": [1, 400]}
    bad = ["", "7", "7 x", "0 5", "5 401", " ".join(["3"] * 13)]
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify({json.dumps(list(ok) + bad)}.map((t) => m.cgParse(t))));""")
    assert got[:2] == list(ok.values()) and all(isinstance(r, str) for r in got[2:])


def test_box_random_arrays():
    """Every length has that many legal prices, and a longer array continues a shorter one."""
    got = node_json(f"""
      const m = {explorer_require()};
      const rng = (s) => () => {{ s = (s * 16807) % 2147483647; return s / 2147483647; }};
      const out = [];
      for (let seed = 1; seed <= 60; seed++) out.push(Array.from({{ length: 11 }}, (_, k) => m.cgRandom(rng(seed * 7919), k + 2)));
      console.log(JSON.stringify(out));""")
    for arrays in got:
        assert [len(p) for p in arrays] == list(range(2, 13))
        assert all(1 <= x <= 400 for p in arrays for x in p)
        assert all(b[:-1] == a for a, b in zip(arrays, arrays[1:]))
    assert len({tuple(arrays[-1]) for arrays in got}) == 60
