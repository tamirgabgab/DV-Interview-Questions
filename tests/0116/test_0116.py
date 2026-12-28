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
EX = q0116.STOCKS
T, R = F(25, 100), F(1, 100)
FREE = [(0, 0, 1, None), (1, 2, 3, None), (0, 3, 4, None)]
BEST = [(0, 0, 1, None), (1, 2, 4, None)]


def exact(stocks):
    return [[F(p) for p in prices] for prices in stocks]


def market(rng, k, n, lo, hi):
    return [[rng.randint(lo, hi) for _ in range(n)] for _ in range(k)]


def pct(cash):
    return round(float(cash - 1) * 100, 1)


def search(stocks, tax, rate, short, parts):
    """Every plan of the rules day by day, with the given parts of the money and of every
    lot: sell lots of any stock, cover, open a short of at most the shares of a stock sold
    today, split the money between stocks when no short is open."""
    n, net = len(stocks[0]), q0116.after_tax

    def go(d, cash, lots, shorts):
        x = [prices[d] for prices in stocks]
        if d == n - 1:
            return (cash + sum(q * (b + net(x[s] - b, tax)) for s, q, b in lots)
                    + sum(q * net(b - x[s], tax) for s, q, b in shorts))
        best = F(0)
        for part in itertools.product(parts, repeat=len(lots)):
            sold = [sum(k * q for k, (s, q, _) in zip(part, lots) if s == t) for t in range(len(stocks))]
            own = cash + sum(k * q * (b + net(x[s] - b, tax)) for k, (s, q, b) in zip(part, lots))
            kept = tuple((s, (1 - k) * q, b) for k, (s, q, b) in zip(part, lots) if k < 1)
            for cover in itertools.product((0, 1), repeat=len(shorts)):
                money = own + sum(q * net(b - x[s], tax) for k, (s, q, b) in zip(cover, shorts) if k)
                still = tuple(z for k, z in zip(cover, shorts) if not k)
                if money < 0:
                    continue
                for g in itertools.product(*[parts if q and short else (F(0),) for q in sold]):
                    now = still + tuple((s, q * h, x[s]) for s, (q, h) in enumerate(zip(sold, g)) if q * h)
                    for buy in itertools.product(parts, repeat=len(stocks)):
                        if sum(buy) > 1 or (sum(buy) and (now or not money)):
                            continue
                        new = tuple((s, money * k / x[s], x[s]) for s, k in enumerate(buy) if k)
                        best = max(best, go(d + 1, money * (1 - sum(buy)) * (1 + rate), kept + new, now))
        return best

    return go(0, F(1), (), ())


def test_figures_up_to_date():
    assert_figures_match(116)


def test_reference_against_every_plan():
    rng = random.Random(116)
    halves, whole = (F(0), F(1, 2), F(1)), (F(0), F(1))
    for t in range(120):
        k, n, parts = [(1, 4, halves), (2, 3, halves), (2, 4, whole), (3, 3, whole)][t % 4]
        stocks = exact(market(rng, k, n, 3, 14))
        tax, rate, short = F(rng.randint(0, 4), 4), F(rng.choice([0, 3, 10]), 100), t % 3 != 0
        assert search(stocks, tax, rate, short, parts) == q0116.plan(stocks, tax, rate, short)[0][-1], (stocks, tax, rate)


def test_page_code_against_the_reference():
    rng = random.Random(1160)
    for _ in range(900):
        lo, hi = rng.choice([(1, 4), (1, 14), (180, 300)])
        stocks = exact(market(rng, rng.randint(1, 3), rng.randint(1, 9), lo, hi))
        tax, rate = F(rng.randint(0, 10), 10), F(rng.choice([0, 1, 5, 20, 50]), 100)
        a, b = (q0116.plan(stocks, tax, rate, s)[0][-1] - 1 for s in (False, True))
        assert ns["best_return"](stocks, tax, rate) == a
        assert ns["best_return_short"](stocks, tax, rate) == b >= a
        assert ns["best_return_short_fast"](stocks, tax, rate) == b
        assert ns["best_return_no_tax"](stocks, rate) == ns["best_return"](stocks, F(0), rate)
    long = market(rng, 2, 50, 50, 300)
    assert abs(ns["best_return_short_fast"](long, 0.25, 0.001) / ns["best_return_short"](long, 0.25, 0.001) - 1) < 1e-9


def test_part_a_numbers():
    p = exact(EX)
    cash, trades = q0116.plan(p, T, R, False)
    assert trades == BEST and pct(cash[-1]) == 162.9 == round(float(ns["best_return"](p, T, R)) * 100, 1)
    # the table of the example, per 100: waiting, and the best buy day of every stock
    rows = []
    for j in range(1, 5):
        offers = [max((cash[i] * q0116.share_value(q, T, R, i, j) / q[i] * 100, i) for i in range(j)) for q in p]
        rows.append((round(float(cash[j - 1] * (1 + R) * 100), 1), *[(round(float(v), 1), i) for v, i in offers]))
    assert rows == [(101.0, (122.5, 0), (87.5, 0)), (123.7, (100.0, 0), (70.0, 1)),
                    (125.0, (117.5, 2), (170.1, 2)), (171.8, (257.4, 3), (262.9, 2))]
    # the plan chosen without the tax, before the tax and after it (the first trap)
    assert q0116.plan(p, F(0), R, False)[1] == FREE
    assert (pct(q0116.run(FREE, p, F(0), R)), pct(q0116.run(BEST, p, F(0), R)), pct(q0116.run(FREE, p, T, R))) == (231.7, 228.3, 157.4)


def test_one_stock_after_the_same_three_days():
    hold, twice = [(0, 0, 3, None)], [(0, 0, 1, None), (0, 2, 3, None)]
    for last, held, trade in ((300, 250, 247.1), (206, 179.5, 183.5)):
        q = exact([[100, 200, 196, last]])
        assert float(q0116.run(hold, q, T, R) * 100) == held
        assert round(float(q0116.run(twice, q, T, R) * 100), 1) == trade


def test_best_tomorrow_trap():
    """Every day the money goes where it grows most until tomorrow: optimal without a tax."""
    def greedy(stocks, rate):
        cash = F(1)
        for d in range(len(stocks[0]) - 1):
            cash *= max(1 + rate, *[q[d + 1] / q[d] for q in stocks])
        return cash
    rng = random.Random(3)
    for _ in range(300):
        p = exact(market(rng, 2, 6, 5, 20))
        assert greedy(p, R) == q0116.plan(p, F(0), R, False)[0][-1]
    p, where = exact(EX), []
    for d in range(4):
        up = [q[d + 1] / q[d] for q in p]
        where.append(None if max(up) < 1 + R else up.index(max(up)))
    assert where == [0, None, 1, 0]      # the plan FREE


def two_states(prices, tax, rate):
    """The trap: the known DP with a tax, one holding, the one with the most shares."""
    cash, shares, paid = F(1), F(1) / prices[0], prices[0]
    for x in prices[1:]:
        cash = max(cash * (1 + rate), shares * (paid + q0116.after_tax(x - paid, tax)))
        if cash / x > shares:
            shares, paid = cash / x, x
    return cash


def test_two_states_trap():
    p = exact([[100, 200, 196, 206]])
    assert pct(two_states(p[0], T, R)) == 79.5 and round(float(ns["best_return"](p, T, R) * 100), 1) == 83.5


def test_part_b_numbers():
    p = exact(EX)
    cash, trades = q0116.plan(p, T, R, True)
    assert pct(cash[-1]) == 210.7 and trades == [(0, 0, 1, 2), (1, 2, 4, None)]
    assert cash[1] * 100 == 122.5 and round(float(cash[2] * 100), 1) == 146.2
    # the ledger: 100, one share, a short of one share, no interest
    deep = exact([[100, 200, 100, 300]])
    assert 200 - T * 100 == 175 and 175 + 100 - T * 100 == 250 and F(250, 100) == F(5, 2)
    assert F(5, 2) * 300 - T * F(5, 2) * 200 == 625 and T * F(5, 2) * 200 == 125
    assert ns["best_return_short"](deep, T, F(0)) == F(525, 100)
    assert ns["best_return"](deep, T, F(0)) == F(3375, 1000) and F(175, 100) == F(7, 4)
    # selling at a loss to be allowed to short
    lose = exact([[100, 98, 60, 90]])
    cash, trades = q0116.plan(lose, T, R, True)
    assert pct(cash[-1]) == 75.3 and trades == [(0, 0, 1, 2), (0, 2, 3, None)]
    assert round(float(ns["best_return"](lose, T, R) * 100), 1) == 40.3
    # the same plan with the loss taken off the short's gain
    offset = (98 * (1 + R) + 38 - T * (38 - 2)) * (60 + 30 - T * 30) / 60 / 100
    assert round(float(offset - 1) * 100) == 76


def test_without_interest_the_dearest_sell_day_wins():
    rng = random.Random(7)
    for _ in range(300):
        p = exact([[rng.randint(1, 20) for _ in range(rng.randint(3, 8))]])[0]
        tax, j = F(rng.randint(0, 10), 10), len(p) - 1
        values = [q0116.share_value(p, tax, F(0), 0, m, j) for m in range(1, j)]
        assert max(values) == values[p[1:j].index(max(p[1:j]))]


def test_followups():
    """Part a as lines: with the max(0, ·) dropped every buy day of a stock is a line in its
    sell price and the best line is the answer; no losing trade in part a's plan."""
    rng = random.Random(9)
    for _ in range(300):
        p = exact(market(rng, rng.randint(1, 3), rng.randint(2, 8), 1, 20))
        tax, rate = F(rng.randint(0, 10), 10), F(rng.choice([0, 2, 10]), 100)
        cash = [F(1)]
        for j in range(1, len(p[0])):
            cash.append(max([cash[-1] * (1 + rate)] + [c * (tax + (1 - tax) * q[j] / b) for q in p for c, b in zip(cash, q)]))
        best, trades = q0116.plan(p, tax, rate, False)
        assert cash == best and all(p[s][sell] > p[s][buy] for s, buy, sell, _ in trades)


def test_box_model():
    rng = random.Random(1161)
    cases = [[EX, .25, .01, True], [EX, .25, .01, False]]
    cases += [[market(rng, rng.randint(1, 3), rng.randint(2, 12), 1, 400), rng.randint(0, 60) / 100, rng.randint(0, 20) / 200, bool(rng.randint(0, 1))]
              for _ in range(200)]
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
        hold = {q["key"]: q for q in plans}["hold"]
        single = [float(q0116.run([(s, 0, len(p[0]) - 1, None)], exact(p), t, r) - 1) for s in range(len(p))]
        assert abs(hold["net"] - max(single)) < 1e-9 * (1 + max(single))
    # what the examples' names say
    ex = got["ex"]

    def trades(mode, key, tax=None):
        e = ex[mode][key]
        return q0116.plan(exact(e["stocks"]), F(e["tax"] if tax is None else tax, 100), F(str(e["rate"])) / 100, mode == "short")[1]

    assert ex["tax"]["page"]["stocks"] == EX and trades("tax", "page") == BEST
    assert trades("tax", "one") == [(0, 0, 3, None)] and len(trades("tax", "one", 0)) == 2
    assert trades("tax", "rate") == [] and trades("tax", "rate", 0) != []
    daily = trades("tax", "daily")
    assert [(b, c) for _, b, c, _ in daily] == [(0, 1), (1, 2), (2, 3), (3, 4)] and [s for s, *_ in daily] == [0, 1, 0, 1]
    assert (len(trades("tax", "high", 0)), trades("tax", "high")) == (5, [(0, 0, 5, None)])
    assert trades("short", "page") == [(0, 0, 1, 2), (1, 2, 4, None)]
    assert trades("short", "lose") == [(0, 0, 1, 2), (0, 2, 3, None)] and trades("short", "skip") == []
    assert trades("short", "early") == [(0, 0, 1, 3)] and trades("short", "deep") == [(0, 0, 1, 2), (0, 2, 3, None)]


def test_box_task_tax_threshold():
    """Part a's task: the tax from which going back to stock 1 on day 3 stops paying."""
    p = exact(EX)
    plans = [q0116.plan(p, F(t, 100), R, False)[1] for t in range(61)]
    assert plans[:8] == [FREE] * 8 and plans[8:] == [BEST] * 53


def test_box_typed_prices():
    ok = {"100 200, 196": [100, 200, 196], "1 400": [1, 400]}
    bad = ["", "7", "7 x", "0 5", "5 401", " ".join(["3"] * 13)]
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify({json.dumps(list(ok) + bad)}.map((t) => m.cgParse(t))));""")
    assert got[:2] == list(ok.values()) and all(isinstance(r, str) for r in got[2:])


def test_box_random_arrays():
    """Every length has that many legal prices in each of the three stocks, and a longer
    draw continues a shorter one."""
    got = node_json(f"""
      const m = {explorer_require()};
      const rng = (s) => () => {{ s = (s * 16807) % 2147483647; return s / 2147483647; }};
      const out = [];
      for (let seed = 1; seed <= 60; seed++) out.push(Array.from({{ length: 11 }}, (_, k) => m.cgRandom(rng(seed * 7919), k + 2)));
      console.log(JSON.stringify(out));""")
    for draws in got:
        for n, stocks in enumerate(draws, 2):
            assert [len(p) for p in stocks] == [n] * 3 and all(1 <= x <= 400 for p in stocks for x in p)
        assert all([p[:-1] for p in b] == a for a, b in zip(draws, draws[1:]))
    assert len({str(draws[-1]) for draws in got}) == 60
