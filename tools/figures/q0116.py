#!/usr/bin/env python3
"""Figures of question 0116 (trading several stocks with a capital gains tax, cash interest and a short).

    python tools/figures/fill.py 116        # put the blocks on the page

plan() is the reference of the tests: the best cash per day in exact arithmetic, and the
trades, each (stock, buy, sell, cover or None). blocks() draws the page example twice: part
a's plan with the move that pays only without a tax, and part b's plan with the short.
"""

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from charts import Chart, legend  # noqa: E402

STOCKS = [[100, 130, 100, 95, 160], [80, 70, 40, 60, 100]]
TAX, RATE = Fraction(25, 100), Fraction(1, 100)


def after_tax(gain, tax):
    return gain - tax * max(0, gain)


def share_value(prices, tax, rate, buy, sell, cover=None):
    """The cash one share leaves: bought on `buy`, sold on `sell`, with a short to `cover`."""
    own = prices[buy] + after_tax(prices[sell] - prices[buy], tax)
    if cover is None:
        return own
    return own * (1 + rate) ** (cover - sell) + after_tax(prices[sell] - prices[cover], tax)


def plan(stocks, tax, rate, short):
    """(the best cash on every day per 1 on day 0, the trades)."""
    cash, how = [Fraction(1)], [None]
    for j in range(1, len(stocks[0])):
        best, via = cash[j - 1] * (1 + rate), None
        for s, prices in enumerate(stocks):
            for i in range(j):
                deals = [(i, j, None)] + ([(i, m, j) for m in range(i + 1, j)] if short else [])
                for deal in deals:
                    v = cash[i] * share_value(prices, tax, rate, *deal) / prices[i]
                    if v > best:
                        best, via = v, (s, *deal)
        cash.append(best)
        how.append(via)
    trades, j = [], len(cash) - 1
    while j > 0:
        if how[j] is None:
            j -= 1
        else:
            trades.append(how[j])
            j = how[j][1]
    return cash, trades[::-1]


def run(trades, stocks, tax, rate):
    """The cash of a given plan on the last day, waiting with interest between its trades."""
    cash, day = Fraction(1), 0
    for s, buy, sell, cover in trades:
        cash *= (1 + rate) ** (buy - day)
        cash = cash * share_value(stocks[s], tax, rate, buy, sell, cover) / stocks[s][buy]
        day = sell if cover is None else cover
    return cash * (1 + rate) ** (len(stocks[0]) - 1 - day)


def percent(cash):
    """The return as the page writes it: one digit, without a trailing zero."""
    return f"{round(float(cash - 1) * 100, 1):g}%"


def chart(label, segments, cash_days, notes):
    """The two price lines, thick (stock, from, to, class, dash) segments of the plan, and
    the days in cash along the axis."""
    c = Chart(label, w=640, h=290, x0=46, right=40, top=22, base=250, x_min=-0.25, x_max=4, y_max=200)
    c.grid_y(range(0, 201, 50))
    for d in range(len(STOCKS[0])):
        c.add(f'<text class="tick" x="{c.X(d):.1f}" y="{c.base + 24}" text-anchor="middle" direction="rtl">יום {d}</text>')
    line = '<line class="{}" x1="{:.1f}" y1="{:.1f}" x2="{:.1f}" y2="{:.1f}" stroke-width="{}" stroke-linecap="round"{}/>'
    for s, prices in enumerate(STOCKS):
        for d in range(len(prices) - 1):
            c.add(line.format(f"s{s + 1}-line", c.X(d), c.Y(prices[d]), c.X(d + 1), c.Y(prices[d + 1]), 1.5, ""))
    for s, a, b, cls, dash in segments:
        for d in range(a, b):
            c.add(line.format(cls, c.X(d), c.Y(STOCKS[s][d]), c.X(d + 1), c.Y(STOCKS[s][d + 1]), 6, dash))
    for a, b in cash_days:
        c.add(line.format("s3-line", c.X(a), c.base, c.X(b), c.base, 6, ""))
    for s, prices in enumerate(STOCKS):
        for d, p in enumerate(prices):
            c.dot(d, p, "ink", r=5, title=f"מניה {s + 1}, יום {d}\u00a0: מחיר {p}", label=p, dy=24 if s else -13, label_size=13)
    c.axis()
    return c.svg() + "\n\n" + legend(notes)


def blocks():
    """The generated blocks, in page order."""
    cash, trades = plan(STOCKS, TAX, RATE, False)
    free = plan(STOCKS, Fraction(0), RATE, False)[1]
    assert trades == [(0, 0, 1, None), (1, 2, 4, None)]
    assert free == [(0, 0, 1, None), (1, 2, 3, None), (0, 3, 4, None)]
    short, with_short = plan(STOCKS, TAX, RATE, True)
    assert with_short == [(0, 0, 1, 2), (1, 2, 4, None)]
    held = [(0, 0, 1, "s1-line", ""), (1, 2, 4, "s2-line", "")]
    names = "מחירי מניה 1\u00a0: 100, 130, 100, 95, 160. מחירי מניה 2\u00a0: 80, 70, 40, 60, 100. "
    return [
        chart(names + "עם מס\u00a0: מניה 1 עד יום 1, מזומן עד יום 2, ומניה 2 עד הסוף. בלי מס כדאי לעבור ביום 3 בחזרה למניה 1",
              [*held, (0, 3, 4, "ink-line", ' stroke-dasharray="1 10"')], [(1, 2)],
              [("s1", "מניה 1"), ("s2", "מניה 2"), ("s3", "במזומן"),
               ("ink", f"הנקודות : המעבר שכדאי רק בלי מס, {percent(run(free, STOCKS, TAX, RATE))} במקום {percent(cash[-1])}")]),
        chart(names + "עם שורט\u00a0: מניה 1 עד יום 1, שורט עליה עד יום 2, ומניה 2 עד הסוף",
              [*held, (0, 1, 2, "s1-line", ' stroke-dasharray="7 11"')], [],
              [("s1", "מניה 1"), ("s2", "מניה 2"), ("cg-key-short", "מקווקו : שורט על מניה 1"),
               ("ink", f"ביחד : {percent(short[-1])} אחרי מס")]),
    ]


if __name__ == "__main__":
    print("\n\n".join(blocks()))
