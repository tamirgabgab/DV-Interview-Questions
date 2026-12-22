import random

from extract_code import load_python

ns = load_python(6)


def best_long(prices):
    """The best long alone, first pair of days first (the page has no function for it)."""
    best = (0, None, None)
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            if prices[j] - prices[i] > best[0]:
                best = (prices[j] - prices[i], i, j)
    return best


def check_trade(prices, result):
    profit, kind, first, second = result
    if kind is None:
        assert profit == 0 and first is None and second is None
        return
    assert first < second
    gain = prices[second] - prices[first]
    assert profit == (gain if kind == "long" else -gain) and profit > 0


def test_page_example():
    prices = [5, 8, 3, 9, 2, 6]
    assert ns["max_profit_fast"](prices) == (7, "short", 3, 4)
    assert ns["max_profit_brute"](prices) == (7, "short", 3, 4)
    assert best_long(prices) == (6, 2, 3)


def test_fast_matches_brute():
    rng = random.Random(6)
    for _ in range(3000):
        prices = [rng.randint(1, 20) for _ in range(rng.randint(0, 10))]
        brute, fast = ns["max_profit_brute"](prices), ns["max_profit_fast"](prices)
        assert brute[0] == fast[0], prices
        check_trade(prices, brute)
        check_trade(prices, fast)


def test_chart_trades_match_page_code():
    import sys

    from extract_code import ROOT

    sys.path.insert(0, str(ROOT / "tools" / "figures"))
    import q0006

    (lp, lb, ls), (sp, ss, sb) = q0006.best_trades()
    assert (lp, lb, ls) == best_long(q0006.PRICES)
    assert (sp, "short", ss, sb) == tuple(ns["max_profit_fast"](q0006.PRICES))


def test_figures_up_to_date():
    from page_tests import assert_figures_match

    assert_figures_match(6)


def test_explorer_matches_page_code():
    """The stock explorer: its scan against a brute-force long and the page's max_profit_fast
    on the page example, short arrays and random prices."""
    import json

    from page_tests import explorer_require, node_json

    rng = random.Random(6)
    cases = [[5, 8, 3, 9, 2, 6], [], [7], [9, 1], [1, 9], [4, 4, 4], [3, 4, 6, 7, 9, 11, 12, 14, 16, 18], [18, 16, 15, 13, 12, 10, 8, 7, 5, 3]]
    cases += [[rng.randint(1, 20) for _ in range(rng.randint(0, 12))] for _ in range(300)]
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify({json.dumps(cases)}.map((p) => m.stockScan(p))));""")
    for prices, sc in zip(cases, got):
        long = sc["long"]
        assert long["best"] == best_long(prices)[0], prices
        assert long["best"] == 0 or prices[long["close"]] - prices[long["open"]] == long["best"], prices
        profit, kind, first, second = ns["max_profit_fast"](prices)
        side = sc["short"] if kind == "short" else sc["long"] if kind == "long" else None
        assert sc["kind"] == kind, prices
        if side:
            assert (side["best"], side["open"], side["close"]) == (profit, first, second), prices
        else:
            assert profit == 0
        # the frames replay the loop: the running minimum and maximum before each day
        for i, fr in enumerate(sc["frames"]):
            assert fr["minP"] == min(prices[:i + 1]) if i == 0 else fr["minP"] == min(prices[:i])
            assert fr["maxP"] == max(prices[:i + 1]) if i == 0 else fr["maxP"] == max(prices[:i])
            assert fr["longToday"] == prices[i] - fr["minP"] and fr["shortToday"] == fr["maxP"] - prices[i]


def test_explorer_state_link():
    """The copy link of the box carries the prices, the day reached and, in part b's box, the
    value of the shares and the budget as `#state-stock.<payload>`: the codec round-trips
    random boxes, clamps the day to the number of prices, opens a link of the old long-only
    box as part a's, and rejects a malformed or out-of-range payload."""
    import json

    from page_tests import explorer_require, node_json

    rng = random.Random(60)
    states = [{"prices": [5, 8, 3, 9, 2, 6], "k": 3, "money": None}, {"prices": [5, 8, 3, 9, 2, 6], "k": 3, "money": [50, 40]}]
    states += [{"prices": [rng.randint(1, 20) for _ in range(rng.randint(2, 30))], "k": rng.randint(0, 30),
                "money": rng.choice([None, [rng.randint(0, 500), rng.randint(0, 500)]])} for _ in range(40)]
    bad = ["5.8.0-1-both", "5.8.21-1-both", "5-1-both", "5.8-1-short", "5.8-x-both", "", "5.8.3.9.2.6-3", "5..8-1-both",
           ".".join(["5"] * 31) + "-1-both", "5.8-1-m50", "5.8-1-m50.501", "5.8-1-m50.40.1", "5.8-1-m"]
    got = node_json(f"""
      const m = {explorer_require()};
      const C = m.STATE_CODECS.stock;
      console.log(JSON.stringify({{ trip: {json.dumps(states)}.map((s) => [C.enc(s), C.dec(C.enc(s))]), old: C.dec("3.9.1.2-2-long"), bad: {json.dumps(bad)}.map((t) => C.dec(t)) }}));""")
    for s, (payload, back) in zip(states, got["trip"]):
        money = s["money"]
        assert payload == ".".join(map(str, s["prices"])) + f"-{s['k']}-" + (f"m{money[0]}.{money[1]}" if money else "both")
        assert back == {"prices": s["prices"], "k": min(s["k"], len(s["prices"])), "money": money}, s
    assert got["old"] == {"prices": [3, 9, 1, 2], "k": 2, "money": None}
    assert got["bad"] == [None] * len(bad)


def test_explorer_typed_prices():
    """The box's price field: whole numbers split by spaces or commas, 2 to 30 of them,
    each 1..20; anything else is refused with a Hebrew reason (a string)."""
    import json

    from page_tests import explorer_require, node_json

    ok = {"7 1 5 3 6 4": [7, 1, 5, 3, 6, 4], " 5,8, 3 ,9  2,6 ": [5, 8, 3, 9, 2, 6], "1 20": [1, 20],
          " ".join(["3"] * 30): [3] * 30}
    bad = ["", "7", "7 x 5", "7 1.5", "7 -1", "0 5", "5 21", " ".join(["3"] * 31), "7;1"]
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify({json.dumps(list(ok) + bad)}.map((t) => m.stockParse(t))));""")
    assert got[:len(ok)] == list(ok.values())
    assert all(isinstance(r, str) and r for r in got[len(ok):]), got[len(ok):]


def _long_update_first(prices, update_first):
    """The long of part a's loop, with the minimum updated before or after the check."""
    best, buy, sell = 0, None, None
    if not prices:
        return best, buy, sell
    min_p, min_i = prices[0], 0
    for i, p in enumerate(prices):
        if update_first and p < min_p:
            min_p, min_i = p, i
        if p - min_p > best:
            best, buy, sell = p - min_p, min_i, i
        if not update_first and p < min_p:
            min_p, min_i = p, i
    return best, buy, sell


def _must_trade(prices, update_first=False):
    """The follow-up "a trade is a must": the best starts at day 1 minus day 0."""
    min_p, min_i = prices[0], 0
    best, buy, sell = prices[1] - prices[0], 0, 1
    for i in range(1, len(prices)):
        p = prices[i]
        if update_first and p < min_p:
            min_p, min_i = p, i
        if p - min_p > best:
            best, buy, sell = p - min_p, min_i, i
        if not update_first and p < min_p:
            min_p, min_i = p, i
    return best, buy, sell


def test_loop_order_claims():
    """Part a's proof: with the strict > and a best that starts at 0 the order of the check
    and the update changes neither the profit nor the days. The must-trade follow-up: there
    the order decides ({9, 7, 4, 1} gives -2 on days 0 and 1, the swapped order 0 on day 1)."""
    rng = random.Random(61)
    for _ in range(5000):
        prices = [rng.randint(1, 20) for _ in range(rng.randint(0, 10))]
        assert _long_update_first(prices, True) == _long_update_first(prices, False), prices
        if len(prices) >= 2:
            best = max(prices[j] - prices[i] for i in range(len(prices)) for j in range(i + 1, len(prices)))
            got = _must_trade(prices)
            assert got[0] == best and got[1] < got[2] and prices[got[2]] - prices[got[1]] == best, prices
    assert _must_trade([9, 7, 4, 1]) == (-2, 0, 1)
    assert _must_trade([9, 7, 4, 1], update_first=True) == (0, 1, 1)


def test_part_a_traps():
    """The box's trap cases: on {3, 9, 1, 2} max - min = 8 is the short, the best long 6; the
    tie {1, 5, 1} answers the long, and {2, 5, 1} (the page's task) the short."""
    import json

    from page_tests import explorer_require, node_json

    assert best_long([3, 9, 1, 2]) == (6, 0, 1)
    assert ns["max_profit_fast"]([3, 9, 1, 2]) == (8, "short", 1, 2)
    assert ns["max_profit_fast"]([1, 5, 1]) == (4, "long", 0, 1)
    assert ns["max_profit_brute"]([1, 5, 1]) == (4, "long", 0, 1)
    assert ns["max_profit_fast"]([2, 5, 1]) == (4, "short", 1, 2)   # the box task: day 0 -> 2
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify([m.stockTraps, m.stockMoneyTraps]));""")
    assert got[0]["peak"]["prices"] == [3, 9, 1, 2] and got[0]["tie"]["prices"] == [1, 5, 1]
    assert (got[1]["diff"]["prices"], got[1]["diff"]["money"]) == ([4, 8, 2, 5], [0, 20])
    assert got[1]["poor"]["money"] == [50, 1]


def ledger(prices, stock_value, budget, plan):
    """The money day by day: the shares and the cash of a plan, checked never to go below 0
    (the budget is all the cash there is), and the final sum at the last price."""
    shares = stock_value // prices[0]
    cash = budget + stock_value - shares * prices[0]
    spare = stock_value - shares * prices[0]
    rows = [(shares, cash)]
    if plan.kind:
        sign = 1 if plan.kind == "long" else -1
        for day, side in ((plan.open_i, sign), (plan.close_i, -sign)):
            shares += side * plan.qty
            cash -= side * plan.qty * prices[day]
            rows.append((shares, cash))
            assert shares >= 0 and cash >= spare, (prices, stock_value, budget, plan)
    return rows, cash + shares * prices[-1]


def test_part_b_example():
    """The example, its trace, the ledger table and the texts around them."""
    prices = [5, 8, 3, 9, 2, 6]
    for fn in ("best_plan_brute", "best_plan_fast"):
        assert tuple(ns[fn](prices, 50, 40)) == (90, 180, 90, "long", 4, 5, 20)
        assert ns[fn](prices, 50, 30)[2:] == (80, "short", 3, 4, 10)       # the box's task
        assert ns[fn]([4, 8, 2, 5], 0, 20)[2:] == (30, "long", 2, 3, 10)   # the trap
        assert ns[fn](prices, 50, 1).kind == "short"
        assert tuple(ns[fn]([], 50, 40)) == (90, 90, 0, None, None, None, 0)
    rows, final = ledger(prices, 50, 40, ns["best_plan_fast"](prices, 50, 40))
    assert rows == [(10, 40), (30, 0), (10, 120)] and final == 180
    mins, maxs = [5, 5, 5, 3, 3, 2], [5, 5, 8, 8, 9, 9]
    assert [40 // m for m in mins] == [8, 8, 8, 13, 13, 20]
    assert [40 // m * (p - m) for p, m in zip(prices, mins)] == [0, 24, -16, 78, -13, 80]
    assert [10 * (m - p) for p, m in zip(prices, maxs)] == [0, -30, 50, -10, 70, 30]
    assert (20 // 4) * (8 - 4) == 20 and best_long([4, 8, 2, 5]) == (4, 0, 1)


def test_part_b_fast_matches_brute():
    """Every pair of days and every quantity against the single pass, the ledger against the
    final sum, a profit that is never negative, and the two follow-ups on the same rules."""
    rng = random.Random(62)
    for _ in range(3000):
        prices = [rng.randint(1, 20) for _ in range(rng.randint(1, 8))]
        value, budget = rng.randint(0, 80), rng.randint(0, 80)
        brute, fast = ns["best_plan_brute"](prices, value, budget), ns["best_plan_fast"](prices, value, budget)
        assert brute[:3] == fast[:3], (prices, value, budget)
        for plan in (brute, fast):
            assert plan.start == value + budget and plan.final - plan.start == plan.profit >= 0
            assert ledger(prices, value, budget, plan)[1] == plan.final
            assert plan.kind is None or plan.open_i < plan.close_i and plan.qty > 0
        # selling the shares for good is the short that buys them back on the last day
        owned = value // prices[0]
        assert value + budget + owned * (max(prices) - prices[0]) <= fast.final


def test_part_b_followups():
    """One long and one short add up (80 + 70, and 10 of the holding); with parts of shares
    the longs 3 to 9 and 2 to 6 both give 80, and with whole shares 78 and 80."""
    from fractions import Fraction

    prices = [5, 8, 3, 9, 2, 6]
    assert max(40 // prices[i] * (prices[j] - prices[i]) for i in range(6) for j in range(i + 1, 6)) == 80
    assert 10 * ns["max_profit_fast"](prices)[0] == 70 and 80 + 70 + 10 * (6 - 5) == 160
    assert [40 * (Fraction(b, a) - 1) for a, b in ((3, 9), (2, 6))] == [80, 80]
    assert [40 // a * (b - a) for a, b in ((3, 9), (2, 6))] == [78, 80]


def test_explorer_money_matches_page_code():
    """Part b's box: its scan in money against best_plan_fast."""
    import json

    from page_tests import explorer_require, node_json

    rng = random.Random(63)
    cases = [([5, 8, 3, 9, 2, 6], [50, 40]), ([5, 8, 3, 9, 2, 6], [50, 30]), ([4, 8, 2, 5], [0, 20]), ([5, 8, 3, 9, 2, 6], [50, 1])]
    cases += [([rng.randint(1, 20) for _ in range(rng.randint(2, 12))], [rng.randint(0, 500), rng.randint(0, 500)]) for _ in range(300)]
    got = node_json(f"""
      const m = {explorer_require()};
      console.log(JSON.stringify({json.dumps(cases)}.map(([p, money]) => m.stockScan(p, money))));""")
    for (prices, (value, budget)), sc in zip(cases, got):
        plan = ns["best_plan_fast"](prices, value, budget)
        assert (sc["start"], sc["final"], sc["kind"]) == (plan.start, plan.final, plan.kind), prices
        if plan.kind:
            side = sc[plan.kind]
            assert (side["open"], side["close"], side["qty"]) == (plan.open_i, plan.close_i, plan.qty), prices


def test_followup_numbers():
    """The follow-ups on the page example: many trades 13; k = 1, 2, 3 trades 6, 10, 13;
    a fee of 2: one trade 7 - 2 = 5 (the short), many long trades 7 = 1 + 4 + 2."""
    ex = [5, 8, 3, 9, 2, 6]
    assert sum(max(0, b - a) for a, b in zip(ex, ex[1:])) == 13

    def k_trades(prices, k):
        hold, free = [float("-inf")] * (k + 1), [0] * (k + 1)
        for p in prices:
            for t in range(1, k + 1):
                hold[t] = max(hold[t], free[t - 1] - p)
                free[t] = max(free[t], hold[t] + p)
        return free[k]

    assert [k_trades(ex, k) for k in (1, 2, 3)] == [6, 10, 13]

    def many_with_fee(prices, fee):
        cash, hold = 0, float("-inf")
        for p in prices:
            cash, hold = max(cash, hold + p - fee), max(hold, cash - p)
        return cash

    assert ns["max_profit_fast"](ex)[0] - 2 == 5
    assert many_with_fee(ex, 2) == 7 == (8 - 5 - 2) + (9 - 3 - 2) + (6 - 2 - 2)
