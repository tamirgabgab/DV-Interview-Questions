#!/usr/bin/env python3
"""Figures of question 0116 (trading one stock with a capital gains tax, cash interest and a short).

    python tools/figures/fill.py 116        # put the blocks on the page

plan() is the reference of the tests: the best cash per day in exact arithmetic, and the
trades. blocks() draws the page example twice: part a's two plans (hold to the end, or sell
at 200 and buy at 196), and part b's plan with the short.
"""

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from charts import Chart, legend  # noqa: E402

PRICES = [100, 200, 196, 300]
TAX, RATE = Fraction(25, 100), Fraction(1, 100)


def after_tax(gain, tax):
    return gain - tax * max(0, gain)


def share_value(prices, tax, rate, buy, sell, cover=None):
    """The cash one share leaves: bought on `buy`, sold on `sell`, with a short to `cover`."""
    own = prices[buy] + after_tax(prices[sell] - prices[buy], tax)
    if cover is None:
        return own
    return own * (1 + rate) ** (cover - sell) + after_tax(prices[sell] - prices[cover], tax)


def plan(prices, tax, rate, short):
    """(the best cash on every day per 1 on day 0, the trades (buy, sell, cover or None))."""
    cash, how = [Fraction(1)], [None]
    for j in range(1, len(prices)):
        best, via = cash[j - 1] * (1 + rate), None
        for i in range(j):
            deals = [(i, j, None)] + ([(i, m, j) for m in range(i + 1, j)] if short else [])
            for deal in deals:
                v = cash[i] * share_value(prices, tax, rate, *deal) / prices[i]
                if v > best:
                    best, via = v, deal
        cash.append(best)
        how.append(via)
    trades, j = [], len(prices) - 1
    while j > 0:
        if how[j] is None:
            j -= 1
        else:
            trades.append(how[j])
            j = how[j][0]
    return cash, trades[::-1]


def run(trades, prices, tax, rate):
    """The cash of a given plan on the last day, waiting with interest between its trades."""
    cash, day = Fraction(1), 0
    for buy, sell, cover in trades:
        cash *= (1 + rate) ** (buy - day)
        cash = cash * share_value(prices, tax, rate, buy, sell, cover) / prices[buy]
        day = sell if cover is None else cover
    return cash * (1 + rate) ** (len(prices) - 1 - day)


def percent(cash):
    """The return as the page writes it: one digit, without a trailing zero."""
    return f"{round(float(cash - 1) * 100, 1):g}%"


def chart(label, segments, notes):
    c = Chart(label, w=640, h=270, x0=46, right=40, top=22, base=232, x_min=-0.2, x_max=3, y_max=350)
    c.grid_y(range(0, 351, 50))
    for d in range(len(PRICES)):
        c.add(f'<text class="tick" x="{c.X(d):.1f}" y="{c.base + 24}" text-anchor="middle" direction="rtl">יום {d}</text>')
    for a, b, cls, dash in segments:
        c.add(f'<line class="{cls}" x1="{c.X(a):.1f}" y1="{c.Y(PRICES[a]):.1f}" x2="{c.X(b):.1f}" y2="{c.Y(PRICES[b]):.1f}" '
              f'stroke-width="5" stroke-linecap="round"{dash}/>')
    for d, p in enumerate(PRICES):
        c.dot(d, p, "ink", r=5, title=f"יום {d}\u00a0: מחיר {p}", label=p, dy=-13 if d != 2 else 24, label_size=13)
    c.axis()
    return c.svg() + "\n\n" + legend(notes)


def blocks():
    """The generated blocks, in page order."""
    hold = run([(0, 3, None)], PRICES, TAX, RATE)
    twice = run([(0, 1, None), (2, 3, None)], PRICES, TAX, RATE)
    cash, trades = plan(PRICES, TAX, RATE, True)
    assert trades == [(0, 1, 2), (2, 3, None)]
    dash = ' stroke-dasharray="2 9"'
    return [
        chart("מחיר המניה בארבעה ימים, 100, 200, 196, 300, ושתי תוכניות\u00a0: להחזיק מיום 0 עד יום 3, או למכור ביום 1 ולקנות שוב ביום 2",
              [(0, 3, "s1-line", ""), (0, 1, "s3-line", dash), (2, 3, "s3-line", dash)],
              [("s1", f"להחזיק עד הסוף : {percent(hold)} אחרי מס"),
               ("s3", f"למכור ב-200 ולקנות ב-196 : {percent(twice)} אחרי מס")]),
        chart("אותם מחירים עם שורט\u00a0: מניה מיום 0 עד יום 1, שורט מיום 1 עד יום 2, ומניה מיום 2 עד יום 3",
              [(0, 1, "s1-line", ""), (1, 2, "s2-line", ""), (2, 3, "s1-line", "")],
              [("s1", "מחזיקים במניה"), ("s2", "שורט, אחרי שמכרנו את המניות"),
               ("ink", f"ביחד : {percent(cash[-1])} אחרי מס")]),
    ]


if __name__ == "__main__":
    print("\n\n".join(blocks()))
