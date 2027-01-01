#!/usr/bin/env python3
"""Figures of question 0117: a long division written in letters.

    python tools/figures/fill.py 117        # put the blocks on the page

blocks() returns them in page order: per part the division in letters, a small subtraction
for every step of the solution (the letters known so far as digits, the columns of the step
tinted, a "-1" over a column that lent), and the solved division with the key of the letters.

The words are kept as the numbers are written, the most significant letter first; the page
and its code read them as Hebrew words, right to left. STEPS is the order of the deduction;
the box (docs/javascripts/explorer/letterdiv.js) has the same one and the test compares them.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# the dividend, the divisor, the quotient, then the rows under the dividend as Hebrew words
WORDS = {
    "a": "העיתים צוק וצה וגצע עגוע צקתע ההות וקית קוו".split(),
    "b": "אייזנקוט גדי דגדאט גדי זאקא קינו ייגי נגזי יוטג דגקא אדגי נגזי נקג".split(),
}
SOLUTION = {"a": "יתועםקצהג?", "b": "זטקנ?ואגיד"}          # the letter of every digit, "?" for the missing one

# the subtraction (from 0) and its columns (0 is the units) each step looks at, the columns
# known to have lent by then, and the letters the step finds
STEPS = {
    "a": [
        ([(2, (3, 2), ())], "י"),
        ([(0, (0,), (1,))], ""),
        ([(0, (1,), (1, 2))], "ת"),
        ([(1, (2, 1), ())], "וג"),
        ([(2, (1, 0), ())], "הק"),
        ([(1, (0,), (1,)), (0, (2,), (1, 2, 3))], "עצ"),
        ([(0, (3,), (1, 2, 3))], "ם"),
    ],
    "b": [
        ([], "ט"),
        ([(2, (3, 2), ())], "ז"),
        ([(0, (1,), (1, 2))], "ד"),
        ([(3, (0,), (1,))], "י"),
        ([(2, (1, 0), ()), (3, (1,), (1, 2))], "גונ"),
        ([(0, (0,), (1, 2))], "א"),
        ([(4, (1, 0), ())], "ק"),
    ],
}


# --- the model -----------------------------------------------------------------------------------

def key(part):
    return {c: d for d, c in enumerate(SOLUTION[part]) if c != "?"}


def missing(part):
    return (set(range(10)) - set(key(part).values())).pop()


def rows(part):
    """(dividend, divisor, quotient, [product, rest, product, ...]), most significant first."""
    n, d, q, *r = [w[::-1] for w in WORDS[part]]
    return n, d, q, r


def subtractions(part):
    """(minuend, subtrahend, difference) of every step, without the digit brought down."""
    n, _, q, r = rows(part)
    tops = [n[:len(n) - len(q) + 1]] + r[1:-1:2]
    return list(zip(tops, r[::2], [w[:-1] for w in r[1:-1:2]] + [r[-1]]))


def number(word, digits):
    return int("".join(str(digits[c]) for c in word))


# --- the drawing ---------------------------------------------------------------------------------

def cell(row, col, text, cls="", span=1):
    at = f"grid-area:{row}/{col}" + (f"/auto/span {span}" if span > 1 else "")
    return f'<span class="cry-c{" " + cls if cls else ""}" style="{at}">{text}</span>'


def word_cells(word, row, col, known, cls="", on=()):
    """The letters of a word from a column on, as digits where known."""
    out = []
    for k, c in enumerate(word):
        marks = [cls, "is-known" if c in known else "", "is-on" if len(word) - 1 - k in on else ""]
        out.append(cell(row, col + k, known.get(c, c), " ".join(m for m in marks if m)))
    return "".join(out)


def division(part, known=None):
    """The whole long division, in letters or with the known letters as digits."""
    known = known or {}
    n, d, q, r = rows(part)
    first = len(n) - len(q) + 1
    side = len(n) + 3                                              # a sign, the dividend, a gap
    out = word_cells(n, 1, 2, known)
    out += f'<span class="cry-box" style="grid-area:1/{side}/auto/span {max(len(d), len(q))}"></span>'
    out += word_cells(d, 1, side, known) + word_cells(q, 2, side, known)
    for k, (top, low, rest) in enumerate(subtractions(part)):
        end = 2 + first + k                                        # the column after the subtraction
        out += cell(2 * k + 2, end - len(top) - 1, "−", "cry-sign") + word_cells(low, 2 * k + 2, end - len(low), known)
        out += f'<span class="cry-line" style="grid-area:{2 * k + 2}/{end - len(top)}/auto/span {len(top)}"></span>'
        word = r[2 * k + 1]
        out += word_cells(word, 2 * k + 3, end - len(rest), known)
    state = "פתור, בספרות" if known else "באותיות"
    label = f"החילוק הארוך של סעיף {'א' if part == 'a' else 'ב'}, {state}"
    return f'<div class="cry-fig" dir="ltr" role="img" aria-label="{label}">{out}</div>'


def small(part, k, on, lent, known):
    """One subtraction: the columns of the step tinted, a -1 over every column that lent."""
    top, low, rest = subtractions(part)[k]
    n = len(top)
    out = "".join(cell(1, 2 + n - 1 - c, "−1", "cry-lent") for c in lent)
    for row, word in ((2, top), (3, low), (4, rest)):
        pad = [c for c in on if c >= len(word)]
        out += word_cells(word, row, 2 + n - len(word), known, on=on)
        out += "".join(cell(row, 2 + n - 1 - c, "", "is-on") for c in pad)
    out += cell(3, 1, "−", "cry-sign") + f'<span class="cry-line" style="grid-area:3/2/auto/span {n}"></span>'
    return (f'<div class="cry-fig cry-small" dir="ltr" role="img" aria-label="חיסור {k + 1}, העמודות של הצעד מודגשות">{out}</div>')


def key_row(part):
    """The ten digits and their letters; the missing one is framed."""
    out = "".join(f'<span class="cry-k{" is-miss" if c == "?" else ""}"><b>{d}</b><i>{c if c != "?" else "–"}</i></span>'
                  for d, c in enumerate(SOLUTION[part]))
    return f'<div class="cry-keys" dir="ltr" role="img" aria-label="האות של כל ספרה. הספרה החסרה היא {missing(part)}">{out}</div>'


def blocks():
    out = []
    for part in "ab":
        out.append(division(part))
        known, full = {}, key(part)
        for subs, found in STEPS[part]:
            if subs:
                out.append('<div class="cry-row">' + "".join(small(part, k, on, lent, known) for k, on, lent in subs) + "</div>")
            known = {**known, **{c: full[c] for c in found}}
        out.append(division(part, full) + "\n\n" + key_row(part))
    return out


if __name__ == "__main__":
    for p in "ab":
        n, d, q, r = rows(p)
        print(p, *(number(w, key(p)) for w in (n, d, q, *r)), "missing", missing(p))
    print(len(blocks()), "blocks")
