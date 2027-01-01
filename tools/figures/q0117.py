#!/usr/bin/env python3
"""Figures of question 0117: a long division written in letters.

    python tools/figures/fill.py 117        # put the blocks on the page

blocks() returns them in page order: per part the division in letters, its subtractions one
by one, the rows of PICTURES for the steps of the solution, and the solved division with the
key of the letters. A picture is a whole subtraction with the letters known so far as digits,
the columns of the step tinted, "+10" over a column that borrowed and "-1" over one that
lent; for a choice there is one per option, with the tried digits and a verdict.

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

# the pictures of the steps, a list of rows per part: (step, cases) or (step, options).
# A case: the subtraction (from 0), the tinted columns, the columns that lent, the tried
# letters, the verdict (True, False, None for a plain picture), the words after its name.
# An option: the letters with their digits, and why it is out ("" when it is still in).
PAIRS = [(v, 10 - v) for v in range(1, 10)]
PICTURES = {
    "a": [
        (0, [(2, (3, 2), (), {}, None, "")]),
        (1, [(0, (0,), (1,), {}, None, "")]),
        (1, [({"ו": v, "ג": g}, "אותה ספרה" if v == g else "") for v, g in PAIRS]),
        (2, [(0, (1,), (1,), {"ת": 11}, False, ", העשרות לא לוו"), (0, (1,), (1, 2), {"ת": 1}, True, ", העשרות לוו 10")]),
        (2, [({"ו": v, "ג": g}, "1 תפוסה" if 1 in (v, g) else "") for v, g in PAIRS if v != g]),
        (3, [(1, (3, 2), (), {}, None, "")]),
        (3, [(1, (1,), (2,), {"ו": 3, "ג": 7}, False, ""), (1, (1,), (), {"ו": 2, "ג": 8}, True, "")]),
        (4, [(1, (1,), (), {"ק": 6}, None, ", העשרות לא הלוו"), (1, (1,), (1,), {"ק": 5}, None, ", העשרות הלוו 1")]),
        (4, [(2, (0,), (), {"ק": 6, "ה": 8}, False, ""), (2, (0,), (), {"ק": 5, "ה": 7}, True, "")]),
        (5, [(1, (0,), (1,), {}, None, "")]),
        (5, [({"ע": 3, "צ": 6}, ""), ({"ע": 4, "צ": 7}, "7 תפוסה"), ({"ע": 6, "צ": 9}, ""), ({"ע": 9, "צ": 12}, "לא ספרה")]),
        (5, [(0, (2,), (1, 2, 3), {"ע": 6, "צ": 9}, False, ""), (0, (2,), (1, 2, 3), {"ע": 3, "צ": 6}, True, "")]),
        (6, [(0, (3,), (1, 2, 3), {"ם": 9}, False, ""), (0, (3,), (1, 2, 3), {"ם": 4}, True, "")]),
    ],
    "b": [
        (1, [(2, (3, 2), (), {}, None, "")]),
        (2, [(0, (1,), (), {"ד": 0}, False, ""), (0, (1,), (1, 2), {"ד": 9}, True, "")]),
        (3, [(3, (0,), (), {"י": 18}, False, ", האחדות לא לוו"), (3, (0,), (1,), {"י": 8}, True, ", האחדות לוו 10")]),
        (4, [(2, (1,), (1,), {"ג": 6}, None, ", העשרות הלוו 1"), (2, (1,), (), {"ג": 7}, None, ", העשרות לא הלוו")]),
        (4, [(3, (1,), (1, 2), {"ג": 6, "ו": 3}, None, ""), (3, (1,), (1, 2), {"ג": 7, "ו": 5}, None, "")]),
        (4, [(2, (0,), (1,), {"ג": 6, "ו": 3, "נ": 15}, False, ""), (2, (0,), (), {"ג": 7, "ו": 5, "נ": 3}, True, "")]),
        (5, [(0, (0,), (1, 2), {}, None, "")]),
        (6, [(4, (1, 0), (), {}, None, "")]),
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


PLACES = ["אחדות", "עשרות", "מאות", "אלפים"]


def equation(c, v):
    return f'<bdo dir="ltr">{c} = {v}</bdo>'


def known_before(part, step):
    """The digits the steps before this one found."""
    full = key(part)
    return {c: full[c] for _, found in STEPS[part][:step] for c in found}


def small(part, k, on, lent, known, tried=None, verdict=None, words=""):
    """One subtraction under the names of its columns: the columns of the step tinted, the
    loans over them, the tried digits in their own colour, and the verdict in its frame."""
    tried = tried or {}
    top, low, rest = subtractions(part)[k]
    n = len(top)
    out = "".join(cell(1, 2 + n - 1 - c, PLACES[c], "cry-place") for c in range(n))
    for c in range(n):
        marks = [m for m, here in (("+10", c + 1 in lent), ("−1", c in lent)) if here]
        if marks:
            out += cell(2, 2 + n - 1 - c, "<br>".join(marks), "cry-lent")
    for row, word in ((3, top), (4, low), (5, rest)):
        for c in range(n):
            x = word[-1 - c] if c < len(word) else ""
            cls = ["is-try" if x in tried else "is-known" if x in known else "", "is-on" if c in on else ""]
            if x or c in on:
                out += cell(row, 2 + n - 1 - c, tried.get(x, known.get(x, x)), " ".join(m for m in cls if m))
    out += cell(4, 1, "−", "cry-sign") + f'<span class="cry-line" style="grid-area:4/2/auto/span {n}"></span>'
    name = f"חיסור {k + 1}{words}"
    if tried and not words:
        name += ", אם " + " ו-".join(equation(*kv) for kv in tried.items())
    mark = {None: "", True: "<b>✓ מתאים</b>", False: "<b>✗ נפסל</b>"}[verdict]
    frame = {None: "", True: " is-ok", False: " is-bad"}[verdict]
    return (f'<div class="cry-case{frame}"><span class="cry-name"><span>{name}</span>{mark}</span>'
            f'<div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור {k + 1}, עמודה אחרי עמודה">{out}</div></div>')


def options(items):
    """The options of a letter or a pair; the ones already out are struck, with the reason."""
    out = "".join(f'<span class="cry-o{" is-out" if why else ""}">' + "".join(equation(*kv) for kv in digits.items())
                  + (f"<i>{why}</i>" if why else "") + "</span>" for digits, why in items)
    return f'<div class="cry-opts">{out}</div>'


def picture(part, step, items):
    if isinstance(items[0][0], dict):
        return options(items)
    known = known_before(part, step)
    return '<div class="cry-row">' + "".join(small(part, k, on, lent, known, *more) for k, on, lent, *more in items) + "</div>"


def key_row(part):
    """The ten digits and their letters; the missing one is framed."""
    out = "".join(f'<span class="cry-k{" is-miss" if c == "?" else ""}"><b>{d}</b><i>{c if c != "?" else "–"}</i></span>'
                  for d, c in enumerate(SOLUTION[part]))
    return f'<div class="cry-keys" dir="ltr" role="img" aria-label="האות של כל ספרה. הספרה החסרה היא {missing(part)}">{out}</div>'


def blocks():
    out = []
    for part in "ab":
        out.append(division(part))
        out.append('<div class="cry-row">' + "".join(small(part, k, (), (), {}) for k in range(len(subtractions(part)))) + "</div>")
        out += [picture(part, step, items) for step, items in PICTURES[part]]
        out.append(division(part, key(part)) + "\n\n" + key_row(part))
    return out


if __name__ == "__main__":
    for p in "ab":
        n, d, q, r = rows(p)
        print(p, *(number(w, key(p)) for w in (n, d, q, *r)), "missing", missing(p))
    print(len(blocks()), "blocks")
