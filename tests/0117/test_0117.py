"""Question 0117: the two long divisions (every row, the remainder, the missing digit), the
page's solver (one map each, against an independent search over the multiplications), every
step of the deduction (what it finds is forced by the columns it looks at and the steps before
it), the explorer's model against the generator, and the page copies of the blocks."""

import json
import random
import sys
from itertools import permutations, product

import pytest

from extract_code import ROOT, load_python, question_path
from page_tests import explorer_require, node_json

sys.path.insert(0, str(ROOT / "tools" / "figures"))
import q0117 as q  # noqa: E402

ns = load_python(117)
solve = ns["solve"]
PARTS = {"a": ns["PART_A"], "b": ns["PART_B"]}
NUMBERS = {"a": (401037, 526, 762, 225, 9), "b": (15230886, 897, 16979, 723, 4)}


def written(n, d):
    """The rows of the long division n : d, when no digit of the quotient is 0."""
    s, rows, r = str(n), [], 0
    for i, c in enumerate(s):
        r = 10 * r + int(c)
        if not rows and r < d:
            continue
        if rows:
            rows[-1] = r
        k = r // d
        assert k
        rows += [k * d, r - k * d]
        r -= k * d
    return rows


@pytest.mark.parametrize("part", "ab")
def test_numbers(part):
    n, d, quo, rem, miss = NUMBERS[part]
    digits = q.key(part)
    words = PARTS[part]
    assert words == q.WORDS[part]
    got = [q.number(w[::-1], digits) for w in words]
    assert got == [n, d, quo, *written(n, d)] and got[-1] == rem and n == d * quo + rem
    assert q.missing(part) == miss and len(digits) == 9
    page = question_path(117).read_text(encoding="utf-8")
    for v in (n, d, quo, rem):
        assert str(v) in page


@pytest.mark.parametrize("part", "ab")
def test_the_solution_is_unique(part):
    """The page's solver, and a search that only multiplies: the divisor and the quotient give the rest."""
    assert solve(PARTS[part]) == [q.key(part)]
    dividend, divisor, quotient, *rows = (w[::-1] for w in PARTS[part])
    letters = list(dict.fromkeys(divisor + quotient))
    found = set()
    for values in permutations(range(10), len(letters)):
        digits = dict(zip(letters, values))
        d, quo = q.number(divisor, digits), q.number(quotient, digits)
        if d < 100 or len(str(quo)) < len(quotient):
            continue
        if not all(fits(row, d * digits[c], digits) for row, c in zip(rows[::2], quotient)):
            continue
        for rest in range(d):
            full = dict(digits)
            n = d * quo + rest
            if "0" in str(quo) or not fits(dividend, n, full):
                continue
            if all(fits(w, v, full) for w, v in zip(rows, written(n, d))):
                found.add(tuple(sorted(full.items())))
    assert found == {tuple(sorted(q.key(part).items()))}


def fits(word, value, digits):
    """Match a word to a number, extending digits; False when a letter or a digit repeats wrongly."""
    s = str(value)
    if len(s) != len(word):
        return False
    for c, v in zip(word, map(int, s)):
        if digits.get(c, v) != v or any(o != c and w == v for o, w in digits.items()):
            return False
        digits[c] = v
    return True


def allowed(part, k, known):
    """Every (letters, lent columns) that the columns of step k allow after the steps before it."""
    subs = q.STEPS[part][k][0]
    words = q.subtractions(part)
    first = {w[-1] for w in PARTS[part]}
    cols = []
    for s, on, _ in subs:
        top, low, rest = words[s]
        for c in on:
            cols.append((s, c, *(w[-1 - c] if c < len(w) else None for w in (top, low, rest)), c == len(top) - 1))
    letters = sorted({x for col in cols for x in col[2:5] if x} - set(known))
    edges = sorted({e for s, c, *_ in cols for e in ((s, c), (s, c + 1))})
    free = [v for v in range(10) if v not in known.values()]
    for values in permutations(free, len(letters)):
        digits = {**known, **dict(zip(letters, values)), None: 0}
        if any(digits[x] == 0 and x in first for x in letters):
            continue
        for lend in product((0, 1), repeat=len(edges)):
            b = dict(zip(edges, lend))
            if any(b[e] for e in edges if e[1] == 0) or any(b[s, c + 1] for s, c, *_, last in cols if last):
                continue
            if all(digits[x] - digits[y] - b[s, c] + 10 * b[s, c + 1] == digits[z] for s, c, x, y, z, _ in cols):
                yield {x: digits[x] for x in letters}, b


@pytest.mark.parametrize("part", "ab")
def test_every_step_is_forced(part):
    """Each step finds its letters from its own columns, with what the earlier steps proved."""
    full, known = q.key(part), {}
    lent = {}                                                 # the columns known to lend, or known not to
    may = {}                                                  # the digits a step left for a letter
    for k, (subs, found) in enumerate(q.STEPS[part]):
        if subs:
            options = [(d, b) for d, b in allowed(part, k, known)
                       if all(b.get(e, v) == v for e, v in lent.items())
                       and all(v in may.get(c, range(10)) for c, v in d.items())]
            if part == "a" and k in (2, 3):                   # what step 2 found
                options = [(d, b) for d, b in options if d["ו"] + d["ג"] == 10]
            assert options, (part, k)
            for c in found:
                assert {d[c] for d, _ in options} == {full[c]}, (part, k, c)
            if part == "a" and k == 1:
                assert all(d["ו"] + d["ג"] == 10 for d, _ in options)
            may.update({c: {d[c] for d, _ in options} for c in options[0][0]})
            for e in options[0][1]:
                if len({b[e] for _, b in options}) == 1:
                    lent[e] = options[0][1][e]
            for s, _, cols in subs:                           # the "-1" marks of the drawing
                for c in cols:
                    assert lent.get((s, c)) == 1, (part, k, s, c)
        elif part == "b":
            assert PARTS[part][1] == PARTS[part][3]           # the first product is the divisor
        known.update({c: full[c] for c in found})
    assert known == full


def works(part, k, c, lent, digits):
    """Whether column c of subtraction k can come out: free digits for its unknown letters, and
    a loan from it that the picture does not draw left open."""
    words = q.subtractions(part)[k]
    x, y, z = (w[-1 - c] if c < len(w) else None for w in words)
    open_letters = [w for w in {x, y, z} - {None} if w not in digits]
    free = [v for v in range(10) if v not in digits.values()]
    for values in permutations(free, len(open_letters)):
        d = {**digits, **dict(zip(open_letters, values)), None: 0}
        for lend in {int(c in lent)} if c in lent or c == 0 else (0, 1):
            if d[x] - d[y] - lend + 10 * (c + 1 in lent) == d[z]:
                return True
    return False


@pytest.mark.parametrize("part", "ab")
def test_every_verdict_of_the_pictures(part):
    """A picture marked as out breaks a rule, one marked as fitting breaks none, and a pair of
    options that no verdict separates is two that both fit their column."""
    full, seen = q.key(part), 0
    for step, items in q.PICTURES[part]:
        known = q.known_before(part, step)
        for item in items:
            if isinstance(item[0], dict):
                digits, why = item
                legal = all(0 <= v <= 9 for v in digits.values()) and len({*digits.values()}) == len(digits)
                assert (not why) == (legal and not {*digits.values()} & {*known.values(), *({1} if why == "1 תפוסה" else ())})
                continue
            k, on, lent, tried, verdict, _ = item
            digits = {**known, **tried}
            legal = all(0 <= v <= 9 for v in tried.values()) and len({*digits.values()}) == len(digits)
            fits_all = legal and all(works(part, k, c, lent, digits) for c in on)
            assert fits_all == (verdict is not False), (part, step, item)
            if verdict:
                assert all(full[c] == v for c, v in tried.items())
            seen += verdict is not None
    assert seen == {"a": 10, "b": 6}[part]


def test_the_lists_of_pairs():
    """The pairs of step 2 add up to 10, those of step 6 are 3 apart, over the digits still free."""
    lists = [[i[0] for i in items] for _, items in q.PICTURES["a"] if isinstance(items[0][0], dict)]
    assert [(d["ו"], d["ג"]) for d in lists[0]] == [(v, 10 - v) for v in range(1, 10)]
    assert [d for d in lists[0] if d["ו"] != d["ג"]] == lists[1]
    free = sorted(set(range(10)) - set(q.known_before("a", 5).values()))
    assert [(d["ע"], d["צ"]) for d in lists[2]] == [(v, v + 3) for v in free]


def test_solver_on_random_divisions():
    """Random long divisions written in letters: the solver finds the one it was made from."""
    rng, done = random.Random(117), 0
    while done < 12:
        d, quo = rng.randint(100, 999), rng.randint(111, 999)
        n = d * quo + rng.randrange(d)
        if "0" in str(quo):
            continue
        numbers = [n, d, quo, *written(n, d)]
        names = dict(zip("0123456789", rng.sample("ABCDEFGHIJ", 10)))
        words = ["".join(names[c] for c in str(v))[::-1] for v in numbers]
        maps = solve(words)
        want = {names[c]: int(c) for v in numbers for c in str(v)}
        assert want in maps
        for m in maps:
            v = [int("".join(str(m[c]) for c in reversed(w))) for w in words]
            assert len(set(m.values())) == len(m) and v[3:] == written(v[0], v[1]) and v[2] == v[0] // v[1]
        done += 1


def test_followup_numbers():
    count = 1
    for v in range(2, 11):
        count *= v
    assert count == 3628800
    nine = [sum(map(int, str(v))) % 9 for v in (526, 762, 225, 401037)]
    assert nine == [4, 6, 0, 6] and (4 * 6 + 0) % 9 == 6


def test_figures_up_to_date():
    from page_tests import assert_figures_match

    assert_figures_match(117)


def test_explorer_matches_the_generator():
    got = node_json(f"const m = {explorer_require()}; const o = {{}};"
                    "for (const p of ['a', 'b']) { const z = m.ldPuzzles[p]; o[p] = { words: z.words, steps: z.steps.map((s) => [s.at, s.found]),"
                    " all: m.ldKnown(p, z.steps.length), parts: m.ldParts(p).subs,"
                    " known: z.steps.map((s, k) => m.ldCheck(p, m.ldKnown(p, k + 1))), none: m.ldCheck(p, {}),"
                    " hints: [m.ldHint(p, {}), m.ldHint(p, m.ldKnown(p, 2)), m.ldHint(p, m.ldKnown(p, 2), 1), m.ldHint(p, m.ldKnown(p, 99))] }; }"
                    "console.log(JSON.stringify(o));")
    for part in "ab":
        g, full = got[part], q.key(part)
        assert g["words"] == PARTS[part] and g["all"] == full
        assert [tuple(s) for s in g["parts"]] == q.subtractions(part)
        assert g["steps"] == [[json.loads(json.dumps(subs)), {c: full[c] for c in found}] for subs, found in q.STEPS[part]]
        assert all(c is not False for k in g["known"] for c in [*sum(k["cols"], []), *k["prods"]])
        assert [k["done"] for k in g["known"]] == [False] * 6 + [True]
        assert not any(c for c in sum(g["none"]["cols"], []))
    assert got["a"]["hints"] == [0, 1, 2, None] and got["b"]["hints"] == [0, 2, 2, None]


def test_box_finds_the_mistakes():
    """Wrong digits: a column that does not work, a product, two letters with one digit, a leading 0."""
    a = q.key("a")
    cases = [{**a, "ק": 9}, {**a, "ק": a["ה"]}, {**a, "י": 9, "ם": 0}]
    got = node_json(f"const m = {explorer_require()};console.log(JSON.stringify({json.dumps(cases)}.map((d) => m.ldCheck('a', d))));")
    assert got[0]["cols"][2][0] is False and got[0]["prods"][0] is False and not got[0]["done"]
    assert sorted(got[1]["twice"]) == sorted("קה") and not got[1]["done"]
    assert got[2]["lead"] and not got[2]["done"]
