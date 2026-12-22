"""MkDocs hook for the DV interview questions site.

Responsibilities:
- Validate the front matter of every question file (fails the build on errors).
- Build the navigation: one section per position level, questions sorted by id.
- Turn level / difficulty / topic fields into Material tags and a header card.
- Replace the ``<!-- questions-table -->`` placeholder with a filterable table (cards on phones).
- Append "related questions" (by shared tags) and an in-browser "run" panel to questions
  that have ``tests/<id>/demo.py``.
- Study paths (``docs/paths/*.md``): validate the steps, add them to the navigation, render
  the step list and the path cards, and put a previous / next bar on every question of a path.
- Add the explorer scripts to the pages that have explorer boxes: the shared core and the
  file of each kind on the page (on_post_page).
- The home page's "continue" card and "recently added" strip, and the "what's new" page
  (``<!-- home-continue -->``, ``<!-- recent -->``, ``<!-- whats-new -->``).
- The tutorial video of a question (front matter ``video`` and ``video_parts``, notes/VIDEOS.md):
  a "סרטון הסבר" page tool and a "לפרק בסרטון" link at the top of each part's solution;
  docs/javascripts/video.js opens the video in a dialog.
- Keep only the questions in the search index, each with its statement and its parts'
  statements (math in plain symbols, tools/build/search_text.py), and add the prefix-stripped
  Hebrew words, and the id, level, difficulty and kind to the result of a question page
  (on_post_build).
- Render the math at build time (MathJax in Node, tools/build/mathjax/render.js) and write the
  two stylesheet bundles of the shared parts, each with the rules its pages can use
  (on_post_build).
"""

from __future__ import annotations

import datetime as dt
import gzip
import html
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from mkdocs.exceptions import PluginError
from mkdocs.utils.meta import get_data

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "tools" / d) for d in ("", "checks", "build")]
import extract_code  # noqa: E402
from check_videos import part_letters, video_problems  # noqa: E402
from search_text import STATEMENT, statement_sections  # noqa: E402

LEVELS = {
    "student": "סטודנט",
    "junior": "ג'וניור",
    "senior": "סניור",
}

LEVEL_DESC = {
    "student": "יסודות לוגיקה ספרתית, HDL בסיסי, תכנות בסיסי, מתמטיקה וחידות היגיון",
    "junior": "אלגוריתמים, מתמטיקה והוכחות, חידות, ויסודות תכן ואימות : FIFO, SVA, כיסוי ו-UVM",
    "senior": "מודלי ייחוס לפרוטוקולים, scoreboard, תכן חומרה, ואלגוריתמים והוכחות מתקדמים",
}

DIFFICULTIES = {
    "easy": "קל",
    "medium": "בינוני",
    "hard": "קשה",
}

# The kind of a question (front matter `kind:`), one per question: a filter group in the
# tables and a chip in the header card.
KINDS = {
    "puzzle": "חידה",
    "code": "קוד ואלגוריתם",
    "design": "תכן חומרה",
    "math": "מתמטיקה והוכחה",
    "dv": "אימות ופרוטוקולים",
}

NEW_DAYS = 7    # a question added within this many days of the build gets a "new" chip,
NEW_MAX = 5     # and at most this many (the newest), so the chip stays rare (UI322)

# The topics (front matter `tags:`) as the site shows them (UI322): Hebrew, or the term as
# DV engineers say it. The tag itself stays in the files, the URLs and the anchors; a tag
# without a name here shows as written, and `tools/checks/lint_pages.py` warns about it.
TOPICS = {
    "algorithms": "אלגוריתמים",
    "assertions": "Assertions",
    "bfs": "BFS",
    "binary-search": "חיפוש בינארי",
    "bitwise": "פעולות על ביטים",
    "cdc": "CDC",
    "clocks": "שעונים",
    "combinatorics": "קומבינטוריקה",
    "constraints": "אילוצים",
    "coverage": "כיסוי",
    "debug": "דיבאג",
    "digital-design": "תכן דיגיטלי",
    "digital-logic": "לוגיקה ספרתית",
    "digits": "ספרות",
    "dijkstra": "Dijkstra",
    "dynamic-programming": "תכנות דינמי",
    "fifo": "FIFO",
    "fsm": "מכונת מצבים",
    "game-theory": "תורת המשחקים",
    "geometry": "גאומטריה",
    "graphs": "גרפים",
    "gray-code": "קוד Gray",
    "greedy": "אלגוריתם חמדן",
    "heap": "ערימה",
    "lfsr": "LFSR",
    "logic": "לוגיקה",
    "logic-puzzles": "חידות היגיון",
    "math": "מתמטיקה",
    "matrices": "מטריצות",
    "methodology": "מתודולוגיה",
    "number-bases": "בסיסי ספירה",
    "number-theory": "תורת המספרים",
    "optimization": "אופטימיזציה",
    "pcie": "PCIe",
    "permutations": "תמורות",
    "probability": "הסתברות",
    "proof": "הוכחה",
    "protocols": "פרוטוקולים",
    "python": "Python",
    "randomization": "רנדומיזציה",
    "recursion": "רקורסיה",
    "scoreboard": "Scoreboard",
    "sequences": "סדרות",
    "sliding-window": "חלון נע",
    "sorting": "מיון",
    "stack": "מחסנית",
    "sva": "SVA",
    "systemverilog": "SystemVerilog",
    "topological-sort": "מיון טופולוגי",
    "trie": "עץ תחיליות",
    "two-pointers": "שני מצביעים",
    "usb4": "USB4",
    "uvm": "UVM",
}


def topic_name(tag: str) -> str:
    return TOPICS.get(tag, tag)


# Tags that almost every question carries; they do not make two questions "related".
GENERIC_TAGS = {"python", "systemverilog"}
RELATED_MAX = 3

REQUIRED_FIELDS = ("id", "title", "level", "difficulty", "kind", "tags")
PLACEHOLDER = re.compile(r"<!--\s*questions-table(?:\s+level=(\w+))?\s*-->")
CARDS = re.compile(r"<!--\s*level-cards\s*-->")
HERO = re.compile(r"<!--\s*hero\s*-->(.*?)<!--\s*/hero\s*-->", re.S)
PATH_STEPS = re.compile(r"<!--\s*path-steps\s*-->")
PATH_CARDS = re.compile(r"<!--\s*path-cards(\s+featured)?\s*-->")
HOW_IT_WORKS = re.compile(r"<!--\s*how-it-works\s*-->")
CONTINUE = re.compile(r"<!--\s*home-continue\s*-->")
MY_MAP = re.compile(r"<!--\s*my-map\s*-->")
# A part of a question: a "### סעיף א – ..." heading (interview mode's time target counts them).
PART_HEADING = re.compile(r"^###\s+סעיף\s+[א-ת]", re.M)
# The question index for the quick jump and the interview builder (questions.json at the
# site root, written in on_post_build; quick-jump.js and home.js fetch it).
INDEX_FILE = "questions.json"
RECENT = re.compile(r"<!--\s*recent\s*-->")
WHATS_NEW = re.compile(r"<!--\s*whats-new\s*-->")
RECENT_MAX = 5
MONTHS = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי", "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]
QUESTIONS_DIR = "questions"
PATHS_DIR = "paths"
LEVEL_RANK = {level: i for i, level in enumerate(LEVELS)}
DIFF_RANK = {d: i for i, d in enumerate(DIFFICULTIES)}

# Hebrew search. The lunr index splits on whitespace only and has no Hebrew stemmer (the
# bundled lunr.he only rewrites final letters), so "טבלה" does not find "בטבלה" and
# "(לולאה" hides "לולאה". on_post_build adds a hidden field to every search document with
# the clean words and their forms without the prefix letters ו ה ב כ ל מ ש.
SEARCH_FIELD = "alt"
ID_FIELD = "qid"      # a question page's id, "0021 21", ranked above every other field
PREFIX_LETTERS = set("והבכלמש")
WORD = re.compile(r"[\u05d0-\u05ea]+|[A-Za-z0-9_]+")

# Search words (round 11.2). The quick jump matched titles and Hebrew topic names only, so
# "coverage", "fsm", "josephus" (in the page's own address) or "פיפו" found nothing. Each row
# of questions.json gains the English words of its address and of its tags, and the words of
# every group below that the question touches (by those words, its title or its topics); the
# site search gets the same groups in its hidden field. A group is one idea in the ways a
# reader may type it: English, Hebrew, a transliteration.
SYNONYMS = [
    ("fifo", "פיפו"), ("gray", "גריי", "גרי"), ("lfsr", "לפסר"),
    ("metastability", "metastable", "מטאסטביליות", "מטסטביליות", "synchronizer", "סינכרונייזר", "cdc",
     "clock-domain-crossing", "חציית-שעונים"),   # joined: a river crossing (0032) is not one
    ("race", "races", "racing", "מרוץ", "מרוצים"), ("deadlock", "קיפאון"),
    ("debug", "bug", "bugs", "דיבאג", "באג", "באגים"), ("coverage", "covergroup", "כיסוי", "קאברג"),
    ("fsm", "state", "מצבים", "מכונת"), ("probability", "הסתברות"),
    ("constraint", "constraints", "randomize", "אילוץ", "אילוצים"), ("handshake", "valid", "ready", "לחיצת"),
    ("josephus", "יוספוס"), ("scoreboard", "סקורבורד"), ("assertion", "assertions", "sva", "אסרשן"),
    ("arbiter", "ארביטר"), ("clock", "clk", "שעון", "שעונים"), ("reset", "ריסט", "איפוס"),
    ("counter", "מונה"), ("dp", "dynamic", "דינמי"), ("factory", "פקטורי"),
]
_SYN_INDEX = {w: g for g in SYNONYMS for w in g}
SLUG_WORD = re.compile(r"[a-z][a-z0-9]+")


def search_words(q: dict) -> str:
    """The extra words of a question's row in questions.json: its address and tags in
    English, and every synonym group it touches (SYNONYMS)."""
    own = set(SLUG_WORD.findall(Path(q["src_uri"]).stem.lower()))
    for t in q["tags"]:
        own |= set(SLUG_WORD.findall(t)) | {t}
    seen = own | {w.lower() for w in WORD.findall(" ".join([str(q["title"]), *(topic_name(t) for t in q["tags"])]))}
    words = set(own)
    for w in seen:
        words |= set(_SYN_INDEX.get(w, ()))
    return " ".join(sorted(words))


# Explorer boxes: docs/javascripts/explorer/core.js and one file per kind, whose first line
# names the kinds it registers ("// kinds: cake-arith cake-geo").
EXPLORER_DIR = "javascripts/explorer"
EXPLORER_BOX = re.compile(r"<div\b[^>]*\bclass=\"explorer\"[^>]*>")
EXPLORER_KIND = re.compile(r"\bdata-kind=\"([\w-]+)\"")
KINDS_LINE = re.compile(r"^// kinds: ([\w -]+)$")
# Page weight (S423): WaveDrom loads only on the pages that draw a ```wavedrom block, and
# the stylesheet parts of extra_css reach the browser as one file, written at the end of the
# build; the 404 page (a template, not a page) gets the same link in on_post_build.
WAVEDROM_CDN = ["https://cdn.jsdelivr.net/npm/wavedrom@3.5.0/skins/default.js",
                "https://cdn.jsdelivr.net/npm/wavedrom@3.5.0/wavedrom.min.js"]
WAVEDROM_INIT = "javascripts/wavedrom-init.js"
WAVE_VIEWER = "javascripts/wave-viewer.js"     # measure and play under each diagram (session 31)
WAVEDROM_BLOCK = '<pre class="wavedrom">'
# Page weight by what a page holds (round 4: N2.2, N2.3). The shared parts of extra_css
# (stylesheets/NN-name.css) reach a page as one of two minified bundles, the question pages'
# and the other pages': each holds the rules of the parts that can match on such a page, in
# the parts' order. A question's sheet (stylesheets/questions/) is linked, after the bundle,
# only on the pages it can style, and a script of PAGE_SCRIPTS loads only on the pages that
# hold one of its marks. "Can match" is read from the built pages (page_marks): the class
# and id names of the HTML, its boxes' data-kind, and every word of the scripts the page
# loads, since a script builds classes too (also from a prefix, as in `ex-${name}`).
CSS_BUNDLES = {True: "stylesheets/site-question.css", False: "stylesheets/site.css"}
# Math rendered at build time (N9.1): every formula of the built pages goes through MathJax
# in Node (tools/build/mathjax/render.js, the npm package mathjax@3.2.2, the components the
# CDN served before), and its CHTML replaces the TeX in the page; one stylesheet with the
# characters of the whole site, linked at the end of the head as MathJax put its own, makes
# the pages need no MathJax at all. The fonts still come from the CDN, as before.
MATH_RENDER = Path(__file__).resolve().parent.parent / "tools" / "build" / "mathjax" / "render.js"
MATH_CSS = "stylesheets/math.css"
# The site's own scripts are minified in the built site (N11.3): esbuild (pinned in
# tools/build/mathjax/package.json, installed by the same npm ci) rewrites every script of
# site/javascripts/ in place, whitespace and comments only (no renaming), and leaves the
# vendored and already minified files alone. docs/javascripts/ stays readable, and the Node
# tests run the sources; the browser checks run the minified copies. Without esbuild (a
# local build without npm ci) the scripts stay as written; in CI that is an error.
ESBUILD = Path(__file__).resolve().parent.parent / "tools" / "build" / "mathjax" / "node_modules" / ".bin" / "esbuild"
MATH_SPAN = re.compile(r'<(span|div) class="arithmatex">(.*?)</\1>', re.S)
PAGE_SCRIPTS = {   # script -> the class names (or data- attributes) it acts on; it does nothing elsewhere
    "javascripts/question-filter.js": ("question-filter",),
    "javascripts/run-python.js": ("py-runner",),
    "javascripts/home.js": ("home-hero", "level-cards"),
    "javascripts/hero-board.js": ("home-hero",),
    "javascripts/home-extras.js": ("home-band", "my-map"),
    "javascripts/maps.js": ("metro", "tag-graph", "pr-progress"),
    "javascripts/level-page.js": ("list-band",),
    "javascripts/question-page.js": ("qp-parts", "steps-fig", "data-box-go", "q-end", "question-tools"),
    "javascripts/video.js": ("data-video",),
    "javascripts/circuit.js": ("home-hero", "list-band"),
    "javascripts/dotgrid.js": ("home-hero", "list-band"),
}
CSS_PIECE = re.compile(r'("(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\')|/\*.*?\*/|\s+', re.S)
CSS_PUNCT = re.compile(r" ?([{};,]) ?")


def minify_css(css: str) -> str:
    """The joined stylesheet without its comments and spare white space (N2.1): strings are
    kept as written, every other run of white space or comment becomes one space, and the
    spaces next to { } ; , go, as does the last ; of a block. Spaces around : > + - stay
    (a descendant combinator, "a :hover", calc()), so the rules mean exactly what they did."""
    pieces = []
    for m in CSS_PIECE.finditer(css):
        pieces.append((m.start(), m.end(), m.group(1)))
    out, at, strings = [], 0, []
    for start, end, string in pieces:
        out.append(css[at:start])
        if string is not None:
            strings.append(string)
            out.append(f"\0{len(strings) - 1}\0")
        else:
            out.append(" ")
        at = end
    out.append(css[at:])
    text = CSS_PUNCT.sub(r"\1", re.sub(r" {2,}", " ", "".join(out))).replace(";}", "}").strip()
    return re.sub(r"\0(\d+)\0", lambda m: strings[int(m.group(1))], text) + "\n"


CSS_LINK = re.compile(r'<link rel="stylesheet" href="([^"]*?)stylesheets/(?:\d\d|questions/\d{4})-[\w-]+\.css">\n?')
CLASS_ATTR = re.compile(r'\sclass=(?:"([^"]*)"|\'([^\']*)\')')
ID_ATTR = re.compile(r'\sid="([^"]+)"')
KIND_ATTR = re.compile(r'\sdata-kind="([\w-]+)"')
SCRIPT_TAG = re.compile(r'<script src="([^"]+)"></script>')
INLINE_SCRIPT = re.compile(r"<script(?![^>]*\ssrc=)[^>]*>(.*?)</script>", re.S)
JS_WORD = re.compile(r"[A-Za-z_][\w-]*")
# a class built from a prefix: `il-i${k}`, `c${n}`, "is-" + state
JS_PREFIX = re.compile(r"([A-Za-z_][\w-]*)(?:\$\{|[\"']\s*\+)")
JS_FILE = re.compile(r"[\"']([\w./-]+\.js)[\"']")    # a script that a script loads itself (CodeMirror)
CSS_GROUPS = ("media", "supports", "container", "layer", "scope")   # at-rules that hold rules
SEL_GROUP = re.compile(r":(?:is|where|matches|has)\(")
SEL_TOKEN = re.compile(r'\.(-?[A-Za-z_][\w-]*)|#(-?[A-Za-z_][\w-]*)|\[data-kind="([\w-]+)"\]')
_css_parts: list[str] = []      # the parts of extra_css, in order; filled in on_config
_sheet_needs: dict[str, list[frozenset]] = {}   # a question sheet -> what each of its selectors needs
_script_words: dict[Path, tuple[set, tuple]] = {}   # a built script -> its words and class prefixes
# The cost chips of a solution (A183): one comment line under its answer block,
# "<!-- cost: זמן \( O(n) \) | זיכרון \( O(1) \) -->", each chip a label word and a value.
COST_LINE = re.compile(r"^([ \t]*)<!--\s*cost:\s*(.+?)\s*-->[ \t]*$", re.M)

# Question metadata keyed by src_uri, and the study paths in order; filled in on_config.
_questions: dict[str, dict] = {}
_paths: list[dict] = []
_comments: dict = {}
_kind_files: dict[str, str] = {}   # explorer kind -> its file name in EXPLORER_DIR
_statements: dict[str, list] = {}  # question page url -> its statement and parts (search)
_page_dates: dict[str, str] = {}   # page source under docs/ -> date of its last commit (sitemap)
_site_date = ""                    # the site's last commit date, for the pages that list questions


def _load_questions(docs_dir: Path) -> dict[str, dict]:
    questions: dict[str, dict] = {}
    errors: list[str] = []
    seen_ids: dict[str, str] = {}

    for path in sorted((docs_dir / QUESTIONS_DIR).glob("*/*.md")):
        if path.name == "index.md":
            continue
        src_uri = path.relative_to(docs_dir).as_posix()
        body, meta = get_data(path.read_text(encoding="utf-8"))

        missing = [f for f in REQUIRED_FIELDS if f not in meta]
        if missing:
            errors.append(f"{src_uri}: missing front-matter fields {missing}")
            continue

        qid = f"{int(meta['id']):04d}"
        level = meta["level"]
        folder = path.parent.name
        if level not in LEVELS:
            errors.append(f"{src_uri}: unknown level '{level}'")
        elif level != folder:
            errors.append(f"{src_uri}: level '{level}' does not match folder '{folder}'")
        if meta["difficulty"] not in DIFFICULTIES:
            errors.append(f"{src_uri}: unknown difficulty '{meta['difficulty']}'")
        if meta["kind"] not in KINDS:
            errors.append(f"{src_uri}: unknown kind '{meta['kind']}' (one of {', '.join(KINDS)})")
        if not isinstance(meta["tags"], list):
            errors.append(f"{src_uri}: 'tags' must be a list")
        if not path.name.startswith(qid + "-"):
            errors.append(f"{src_uri}: file name must start with '{qid}-'")
        if qid in seen_ids:
            errors.append(f"{src_uri}: duplicate id {qid} (also in {seen_ids[qid]})")
        seen_ids[qid] = src_uri
        errors += [f"{src_uri}: {p}" for p in video_problems(meta, body)]

        has_code = any(extract_code.blocks_from_text(body, f) for f in ("systemverilog", "python"))
        interactive = 'class="explorer"' in body or 'class="stepper"' in body or "<iframe" in body
        questions[src_uri] = {**meta, "id": qid, "src_uri": src_uri, "has_code": has_code,
                              "interactive": interactive, "boxes": body.count('class="explorer"'),
                              "parts": len(PART_HEADING.findall(body))}
        if meta.get("video"):
            letters = part_letters(body)
            # a chapter per part when video_parts gives their starts, else one link to the video
            parts = meta.get("video_parts")
            questions[src_uri]["video_chapters"] = list(zip(letters or [""], parts)) if parts else [("", 0)]

    if errors:
        raise PluginError("Invalid question files:\n  " + "\n  ".join(errors))
    return questions


def _load_paths(docs_dir: Path) -> list[dict]:
    by_id = {q["id"]: q for q in _questions.values()}
    paths, errors = [], []
    for path in sorted((docs_dir / PATHS_DIR).glob("*.md")):
        if path.name == "index.md":
            continue
        src_uri = path.relative_to(docs_dir).as_posix()
        _, meta = get_data(path.read_text(encoding="utf-8"))
        steps = []
        for step in meta.get("steps") or []:
            qid = f"{int(step['id']):04d}"
            if qid not in by_id:
                errors.append(f"{src_uri}: step {qid} is not a question")
                continue
            steps.append({"q": by_id[qid], "note": str(step.get("note", ""))})
        if not meta.get("title") or len(steps) < 2:
            errors.append(f"{src_uri}: a path needs a title and at least two steps")
        paths.append({"src_uri": src_uri, "title": str(meta.get("title", "")),
                      "description": str(meta.get("description", "")),
                      "order": meta.get("order", 99), "featured": bool(meta.get("featured")),
                      "next": str(meta.get("next") or ""), "steps": steps})
    # the `next` keys (round 22.2): each names another path, and following them from any
    # path visits every path once before it comes back (one ring)
    slugs = {posixpath.basename(p["src_uri"])[: -len(".md")]: p for p in paths}
    for p in paths:
        if p["next"] and p["next"] not in slugs:
            errors.append(f'{p["src_uri"]}: next: {p["next"]} is not a path')
    if all(p["next"] in slugs for p in paths) and paths:
        seen, at = [], paths[0]
        while at["src_uri"] not in seen:
            seen.append(at["src_uri"])
            at = slugs[at["next"]]
        if len(seen) != len(paths) or at is not paths[0]:
            errors.append("the next keys of the paths must form one ring through every path")
    elif paths:
        errors.append("every path needs a next key (the path its finish card offers)")
    if errors:
        raise PluginError("Invalid study paths:\n  " + "\n  ".join(errors))
    return sorted(paths, key=lambda p: (p["order"], p["src_uri"]))


def _load_kind_files(docs_dir: Path) -> dict[str, str]:
    """Map every explorer kind to the file that registers it (its "// kinds:" first line)."""
    kinds: dict[str, str] = {}
    for path in sorted((docs_dir / EXPLORER_DIR).glob("*.js")):
        if path.name == "core.js":
            continue
        first = path.read_text(encoding="utf-8").split("\n", 1)[0]
        m = KINDS_LINE.match(first)
        if not m:
            raise PluginError(f"{EXPLORER_DIR}/{path.name}: the first line must be '// kinds: <kind> ...'")
        for kind in m.group(1).split():
            if kind in kinds:
                raise PluginError(f"explorer kind {kind!r} is registered by {kinds[kind]} and {path.name}")
            kinds[kind] = path.name
    return kinds


def on_config(config, **kwargs):
    global _questions, _paths, _comments, _kind_files, _css_parts, _page_dates, _site_date, _sheet_needs
    _questions = _load_questions(Path(config["docs_dir"]))
    _page_dates = _git_dates(Path(config["docs_dir"]))
    _site_date = _revision_date(Path(config["docs_dir"])).isoformat()
    _css_parts = [str(c) for c in (config.get("extra_css") or [])]
    if any(not CSS_LINK.match(f'<link rel="stylesheet" href="{c}">') for c in _css_parts):
        raise PluginError(f"extra_css must be the parts stylesheets/NN-name.css or stylesheets/questions/<id>-name.css, got {_css_parts}")
    _paths = _load_paths(Path(config["docs_dir"]))
    _comments = dict(config["extra"].get("comments") or {})
    _kind_files = _load_kind_files(Path(config["docs_dir"]))
    _sheet_needs = _load_sheet_needs(Path(config["docs_dir"]), _css_parts)
    _script_words.clear()
    scripts = {str(s) for s in (config.get("extra_javascript") or [])}
    if set(PAGE_SCRIPTS) - scripts:
        raise PluginError(f"PAGE_SCRIPTS names scripts not in extra_javascript: {sorted(set(PAGE_SCRIPTS) - scripts)}")

    nav: list = [{"ראשי": "index.md"}, {"כל השאלות": "all.md"}]
    for level, label in LEVELS.items():
        pages = sorted(
            (q for q in _questions.values() if q["level"] == level),
            key=lambda q: q["id"],
        )
        nav.append(
            {label: [f"{QUESTIONS_DIR}/{level}/index.md"]
             + [{f"{q['id']} · {q['title']}": q["src_uri"]} for q in pages]}
        )
    if _paths:
        nav.append({"מסלולים": [f"{PATHS_DIR}/index.md"]
                    + [{p["title"]: p["src_uri"]} for p in _paths]})
    nav.append({"תגיות": "tags.md"})
    nav.append({"מה חדש": "new.md"})
    config["nav"] = nav
    # the social cards (tools/build/social/dvq.yml) read the kind names and the counts from here
    config["extra"]["dvq_cards"] = {
        "kinds": KINDS,
        "levels": LEVELS,
        "counts": {lv: sum(q["level"] == lv for q in _questions.values()) for lv in LEVELS},
        "total": len(_questions),
        "boxes": sum(q.get("boxes", 0) for q in _questions.values()),
        "rev": _revision_date(Path(config["docs_dir"])).strftime("%Y.%m.%d"),
    }
    # the 404 page (overrides/404.html) offers the question whose id or slug is in the
    # missing address: [id, title, path from the site root]
    config["extra"]["dvq_404"] = [[q["id"], str(q["title"]), q["src_uri"][: -len(".md")] + "/"]
                                  for q in sorted(_questions.values(), key=lambda q: q["id"])]
    return config


def _revision_date(docs_dir: Path) -> dt.date:
    """The date of the site's last commit in Israel, for the footer's board line (REV): the
    same for every build of one commit; the build day when git or the history is not there."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%ct"], cwd=docs_dir, capture_output=True,
                             text=True, timeout=10, check=True).stdout.strip()
        return dt.datetime.fromtimestamp(int(out), ZoneInfo("Asia/Jerusalem")).date()
    except (OSError, ValueError, subprocess.SubprocessError):
        return dt.date.today()


def _git_dates(docs_dir: Path) -> dict[str, str]:
    """The date in Israel of the last commit that touched each file under docs/, by its
    path there ("questions/junior/0102-topological-sort.md"), for the sitemap's lastmod. One
    `git log` over the whole history (the build job checks out all of it); empty when git
    is not there, and in a shallow clone every file gets the one commit's date."""
    try:
        out = subprocess.run(["git", "-c", "core.quotepath=off", "log", "--format=@%ct", "--name-only",
                              "--relative", "--", "."], cwd=docs_dir, capture_output=True, text=True,
                             timeout=60, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    dates: dict[str, str] = {}
    day = ""
    for line in out.splitlines():
        if line.startswith("@"):
            day = dt.datetime.fromtimestamp(int(line[1:]), ZoneInfo("Asia/Jerusalem")).date().isoformat()
        elif line:
            dates.setdefault(line, day)   # newest first: the first date seen is the last commit
    return dates


def _added_date(q: dict) -> dt.date | None:
    """The date in the front matter's `added`: YAML gives a date, or a string when the
    date is quoted ("2026-10-28"), which counts the same."""
    added = q.get("added")
    if isinstance(added, dt.datetime):
        return added.date()
    if isinstance(added, dt.date):
        return added
    return dt.date.fromisoformat(added.strip()) if isinstance(added, str) and added.strip() else None


def _new_ids() -> set[str]:
    """The questions that get the "new" chip: added within NEW_DAYS of the build, the
    newest NEW_MAX of them (the later id first on the same day)."""
    today = dt.date.today()
    recent = [q for q in _questions.values() if _added_date(q) and (today - _added_date(q)).days <= NEW_DAYS]
    recent.sort(key=lambda q: (_added_date(q), q["id"]), reverse=True)
    return {q["id"] for q in recent[:NEW_MAX]}


def _is_new(q: dict) -> bool:
    return q["id"] in _new_ids()


def new_chip(q: dict) -> str:
    return '<span class="chip chip-new">חדש</span>' if _is_new(q) else ""


# A chip in a list of questions (a path, related questions, what's new) is left out of the
# site search (quiet=True): the search shows a section's text with the tags stripped, and
# the chips glued to the title ("…ומחסריםסטודנטבינוני") only made the result harder to read.
QUIET = " data-search-exclude"


def level_chip(level: str, quiet: bool = False, href: str = "") -> str:
    """The chip of a position level; with href, a link to the level's list (the header card)."""
    if href:
        n = sum(1 for q in _questions.values() if q["level"] == level)
        return f'<a class="chip chip-level" href="{href}" title="לכל {n} השאלות ברמה">{LEVELS[level]}</a>'
    return f'<span class="chip chip-level"{QUIET if quiet else ""}>{LEVELS[level]}</span>'


def difficulty_chip(difficulty: str, quiet: bool = False) -> str:
    return f'<span class="chip chip-diff chip-diff-{difficulty}"{QUIET if quiet else ""}>{DIFFICULTIES[difficulty]}</span>'


def _n(v: float) -> str:
    """A coordinate for an SVG path, short (no trailing zeros)."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def question_chip(qid: str, parts: int, cls: str = "qchip") -> str:
    """A question's own chip (session 32, 22-circuit.css): a package with one pin a side per
    part (one at least, six at most) and a 4 x 4 die of the id's 16 bits, the most significant
    bit at the top left, a lit cell for a 1 (the zeros are the die's own quiet square). The same id and parts always give the same chip,
    so it works as the question's face in the lists and its header. Colours come from the
    stylesheet (qc-*), the shape only from here; it is decoration (aria-hidden)."""
    n = max(1, min(int(parts or 0), 6))
    bits = int(qid) & 0xFFFF
    top, height = 4, 32
    pitch = height / (n + 1)
    pins = "".join(f"M{x}{_n(top + pitch * (i + 1) - 1.2)}h5v2.4h-5z" for i in range(n) for x in ("3 ", "32 "))
    on = [f"M{_n(11.6 + c * 4.4)} {_n(8 + r * 4.4)}h3v3h-3z"
          for r in range(4) for c in range(4) if bits >> (15 - (r * 4 + c)) & 1]
    on_path = f'<path class="qc-on" d="{"".join(on)}"/>' if on else ""
    return (f'<svg class="{cls}" viewBox="0 0 40 40" aria-hidden="true" focusable="false">'
            f'<path class="qc-pins" d="{pins}"/><rect class="qc-body" x="8" y="{top}" width="24" height="{height}" rx="2.5"/>'
            f'<rect class="qc-die" x="11.1" y="7.5" width="17.7" height="17.7" rx="0.8"/>'
            f'{on_path}<circle class="qc-dot" cx="12.6" cy="31.4" r="1.6"/></svg>')


def part_number(qid: str) -> str:
    """The chip's silkscreen label: DVQ, a non-breaking hyphen, the id."""
    return f"DVQ‑{qid}"


def kind_icon(kind: str) -> str:
    """The icon of a question kind (round V: thin strokes like the site mark, 19-details.css)."""
    return f'<i class="kind-ico kind-ico-{kind}" aria-hidden="true"></i>'


def level_icon(level: str) -> str:
    """The icon of a level (student, junior, senior), in the family of kind_icon."""
    return f'<i class="kind-ico lvl-ico lvl-ico-{level}" aria-hidden="true"></i>'


# The study paths with an icon of their own in 19-details.css (.path-ico-<slug>); any other
# path shows the icon of the kind most of its questions have.
PATH_ICONS = {"advanced-algorithms", "cake", "cdc-verification", "coding", "constraints", "digits",
              "geometry-motion", "logic-design", "logic-puzzles", "optimization-puzzles", "pcie",
              "probability", "testbench"}


def path_icon(p: dict) -> str:
    """The icon of a study path (an entry of _paths)."""
    slug = posixpath.basename(p["src_uri"])[: -len(".md")]
    if slug in PATH_ICONS:
        return f'<i class="kind-ico path-ico path-ico-{slug}" aria-hidden="true"></i>'
    kinds = [s["q"]["kind"] for s in p["steps"]]
    return kind_icon(max(KINDS, key=kinds.count))


def path_colour(p: dict) -> int:
    """The line colour of a study path (1..13), as on the metro map: its place in the order."""
    return _paths.index(p) % MAPS_COLOURS + 1


def next_paths(p: dict) -> list[dict]:
    """The paths after p along the `next` keys, until the ring comes back to p: the finish
    card and the "path done" message offer the first of them the reader has not finished."""
    slugs = {posixpath.basename(o["src_uri"])[: -len(".md")]: o for o in _paths}
    out, at = [], slugs.get(p["next"])
    while at is not None and at is not p and at not in out:
        out.append(at)
        at = slugs.get(at["next"])
    return out


def _next_data(p: dict, page_url: str) -> list[dict]:
    return [{"title": o["title"], "href": _href(o["src_uri"], page_url), "ids": [s["q"]["id"] for s in o["steps"]]}
            for o in next_paths(p)]


def kind_chip(kind: str, quiet: bool = False, title: bool = False) -> str:
    """The chip of a question's kind: its icon and its name. With title the name is the
    chip's tooltip too (the question header, where a phone shows the icon alone)."""
    tip = f' title="{html.escape(KINDS[kind])}"' if title else ""
    return f'<span class="chip chip-kind chip-kind-{kind}"{tip}{QUIET if quiet else ""}>{kind_icon(kind)}{KINDS[kind]}</span>'


def _base(page_url: str) -> str:
    """Directory of a page URL, for relative links (page URLs end with '/')."""
    return page_url if page_url.endswith("/") or not page_url else posixpath.dirname(page_url) + "/"


def _href(src_uri: str, page_url: str) -> str:
    """Relative link from the page at page_url to the page built from src_uri."""
    target = src_uri[: -len(".md")] + "/"
    if target.endswith("/index/"):
        target = target[: -len("index/")]
    return posixpath.relpath(target or ".", _base(page_url) or ".") + "/"


def _tag_link(tag: str, base: str, cls: str = "") -> str:
    href = posixpath.relpath("tags/", base or ".") + "/#tag:" + tag
    attr = f' class="{cls}"' if cls else ""
    return f'<a{attr} href="{html.escape(href)}">{html.escape(topic_name(tag))}</a>'


def ui_icon(name: str) -> str:
    return f'<i class="ui-ico ui-ico-{name}" aria-hidden="true"></i>'


def _badge(icon: str, text: str, title: str, cls: str = "") -> str:
    return f'<span class="qh-badge{cls}" title="{html.escape(title)}">{ui_icon(icon)}{text}</span>'


def split_title(title: str) -> tuple[str, str]:
    """A title is "main – subtitle": the words before the first " – ", and the rest ("" when
    the title has no subtitle). The question header and the lists of questions both use it."""
    main, _, rest = str(title).partition(" – ")
    return main, rest


# The header's chip of a page with an explorer box (session 34): a button, not a label.
BOX_CHIP = ('<button type="button" class="qh-badge qh-badge-play qh-box-go" data-box-go '
            'title="לתיבה האינטראקטיבית של הדף\u00a0: נפתחת ונגללת אליה">'
            f'{ui_icon("interactive")}<span class="qh-box-text">תיבה אינטראקטיבית</span>'
            '<span class="qh-box-arrow" aria-hidden="true">↓</span></button>')
# The row under the statement of a page whose first box sits inside a closed block.
BOX_TEASER = ('<button type="button" class="box-teaser" data-box-go data-search-exclude>'
              f'<span class="bt-ico" aria-hidden="true">{ui_icon("interactive")}</span>'
              '<span class="bt-text"><span class="bt-go">לשחק עם התיבה</span>'
              '<span class="bt-note">חושף חלק מהפתרון</span></span>'
              '<span class="bt-arrow" aria-hidden="true">↓</span></button>\n')
DETAILS_TAG = re.compile(r"<(/?)details\b")
TEASER_BEFORE = re.compile(r'<details class="interviewer"|<div class="qp-parts"|<h3 id=|<details class="(?:tip|success)"')


def _details_depth(output: str, start: int, end: int) -> int:
    """How many <details> are open at `end`, counted from `start` (a point outside any)."""
    return sum(-1 if m.group(1) else 1 for m in DETAILS_TAG.finditer(output, start, end))


FIG_CAP = re.compile(r'<p class="fig-cap">')


def fig_numbers(output: str) -> str:
    """Number a page's figure captions in page order (round 21.2): the number goes in
    data-n and the stylesheet writes "איור N" before the caption. Numbered here rather than
    by a CSS counter, which skips the captions inside a closed fold, so the numbers would
    change as folds open; the prose cites a figure as "איור N" (lint_pages.py checks N)."""
    n = 0

    def number(_m):
        nonlocal n
        n += 1
        return f'<p class="fig-cap" data-n="{n}">'
    return FIG_CAP.sub(number, output)


def box_teaser(output: str) -> str:
    """The teaser row of a built question page (session 34): when the page's first explorer
    box sits inside a closed block (a solution, usually), a slim button right under the
    statement, before the interviewer block or the first part, opens the blocks around the
    box and scrolls to it (question-page.js). A page whose first box is in the open, or that
    has no box, is left as it is (the header's chip still scrolls to the box)."""
    box = EXPLORER_BOX.search(output)
    art = output.find("<article")
    if not box or art < 0 or _details_depth(output, art, box.start()) <= 0:
        return output
    at = TEASER_BEFORE.search(output, art, box.start())
    if not at or _details_depth(output, art, at.start()) != 0:
        return output
    return output[:at.start()] + BOX_TEASER + output[at.start():]


SOLUTION_SUMMARY = re.compile(r'(<details class="success"[^>]*>\s*<summary>)(פתרון)( סעיף [א-ת])?(?=[ <])')


def solution_summaries(output: str) -> str:
    """A closed solution reads "הצג פתרון · סעיף א" (session 34, 29-question-ux.css draws it
    as an outlined button) and an open one "פתרון סעיף א" as before: the two added words sit
    in spans that the stylesheet hides in an open block, so the summary keeps one text."""
    def one(m: re.Match) -> str:
        dot = '<span class="sol-closed"> ·</span>' if m.group(3) else ""
        return f'{m.group(1)}<span class="sol-closed">הצג </span>{m.group(2)}{dot}{m.group(3) or ""}'
    return SOLUTION_SUMMARY.sub(one, output)


def _title_html(title: str) -> str:
    """The title as the header shows it (session 33): the words before the first " – " as the
    title, the rest as a smaller subtitle line under it. A hidden " – " keeps the heading's
    text whole for screen readers and for the scripts that read it (marks.js, video.js)."""
    main, rest = split_title(title)
    if not rest:
        return html.escape(title)
    return (f'<span class="qh-main">{html.escape(main)}</span><span class="qh-dash"> – </span>'
            f'<span class="qh-subtitle">{html.escape(rest)}</span>')


def _source_line(q: dict) -> str:
    """The source of the question at the end of the page (session 33: out of the header)."""
    if not q.get("source"):
        return ""
    return f'\n\n<p class="q-source" data-search-exclude>מקור\u00a0: {html.escape(str(q["source"]))}</p>\n\n'


def _header(q: dict, markdown: str, page_url: str, tools: str = "") -> str:
    """Header card (UI324): the title first with the page tools beside it, then one row of
    chips (id, level, difficulty, kind) and small badges (interactive, tested code, new),
    and one quiet line of topics and date (the source closes the page). On a phone the tools go under the
    chips, so the title opens the page."""
    base = _base(page_url)
    langs = [name for name, fence in (("SV", "systemverilog"), ("Python", "python"))
             if extract_code.blocks_from_text(markdown, fence)]
    badges = []
    if EXPLORER_BOX.search(markdown):    # a button that opens and shows the page's first box (question-page.js)
        badges.append(BOX_CHIP)
    elif q.get("interactive"):
        badges.append(_badge("interactive", "אינטראקטיבי", "יש בדף ממשק אינטראקטיבי : סליידרים, אנימציה או איור צעד-צעד", " qh-badge-play"))
    if langs:
        full = " ו-".join("SystemVerilog" if n == "SV" else n for n in langs)
        if _has_tests(q):    # one badge for the code and its tests
            badges.append(_badge("tested", "קוד נבדק", f"פתרון בקוד {full}, שרץ ונבדק אוטומטית בכל עדכון של האתר", " qh-badge-ok"))
        else:
            badges.append(_badge("code", f'<bdi dir="ltr">{" + ".join(langs)}</bdi>', f"פתרון בקוד {full}"))
    if _is_new(q):
        badges.append(_badge("new", "חדש", "מהשאלות החדשות ביותר באתר : נוספה בשבוע האחרון", " qh-badge-new"))
    topics = "".join(_tag_link(t, base, "qh-tag") for t in q["tags"])     # M5: the topics as chips
    pn = (f'<span class="qh-pn">{question_chip(q["id"], q.get("parts", 0), "qchip qchip-s")}'
          f'<bdi dir="ltr">{part_number(q["id"])}</bdi></span>')    # the chip's label opens the meta line
    bottom = [pn, f'<span class="qh-topics"><span class="qh-topics-name">נושאים :</span>{topics}</span>']
    added = _added_date(q)
    if added:
        bottom.append(f'<span class="qh-sep"></span><span class="qh-date">נוספה ב-{_date_he(added)}</span>')
    # the meta line is one clipped line (29-question-ux.css): its whole text is the tooltip
    meta = " · ".join([part_number(q["id"]), *(topic_name(t) for t in q["tags"]), *([f"נוספה ב-{_date_he(added)}"] if added else [])])
    # V11: the card carries its difficulty and kind (18-question.css tints a quiet trace
    # pattern along its top edge by the difficulty); its corner shows the question's own
    # chip (session 32, question_chip), and the meta line its label DVQ-<id>
    return (
        f'<div class="question-header qh-diff-{q["difficulty"]} qh-kind-{q["kind"]}{HAS_PART_ROW if q.get("parts", 0) >= 2 else ""}">\n'
        f'<span class="qh-emblem qh-emblem-chip" aria-hidden="true">{question_chip(q["id"], q.get("parts", 0))}</span>\n'
        f'<h1>{_title_html(str(q["title"]))}</h1>\n'
        f'<div class="qh-top"><span class="qh-id"><span class="qh-id-w">שאלה </span>{q["id"]}</span>'
        f'{level_chip(q["level"], href=_href("questions/" + q["level"] + "/index.md", page_url))}{difficulty_chip(q["difficulty"])}{kind_chip(q["kind"], title=True)}{"".join(badges)}</div>\n'
        f'{tools}\n'
        f'<div class="qh-bottom" title="{html.escape(meta)}">{"".join(bottom)}</div>\n'
        '</div>\n\n'
    )


def _tool(cls: str, icon: str, tip: str, extra: str = "", name: str = "") -> str:
    """An icon button; its short name shows under the icon on a touch screen (S420), where
    there is no hover tooltip."""
    label = f'<span class="qt-name" aria-hidden="true">{name}</span>' if name else ""
    return (f'<button type="button" class="qt-btn {cls}" aria-label="{tip}" data-tip="{tip}"{extra}>'
            f'{ui_icon(icon)}{label}</button>')


def _tools(q: dict, page_url: str) -> str:
    """The page tools as icon buttons (UI324): open or close every block (one toggle),
    interview mode (question-tools.js: a clock against the difficulty's target, hints and
    the hints counted, the confidence before a solution), solved / favourite marks (kept in the browser) and a
    random question of the same level. They sit beside the header's chip row; the toolbar
    carries the level's ids and links for the message shown when a question is marked
    solved."""
    others = [o for o in _questions.values() if o["id"] != q["id"]]
    same = [o for o in others if o["level"] == q["level"]] or others
    random_btn = ""
    if same:
        hrefs = json.dumps([_href(o["src_uri"], page_url) for o in sorted(same, key=lambda o: o["id"])])
        random_btn = _tool("qt-random", "random", "שאלה אקראית מאותה רמה", f' data-hrefs="{html.escape(hrefs)}"', "אקראית")
    # the level's questions in order, for the "solved n of m" message (UI326)
    level = sorted((o for o in _questions.values() if o["level"] == q["level"]), key=lambda o: o["id"])
    level_data = (f' data-level-name="{html.escape(LEVELS[q["level"]])}" data-level-ids="{" ".join(o["id"] for o in level)}"'
                  f' data-level-hrefs="{html.escape(json.dumps([_href(o["src_uri"], page_url) for o in level]))}"'
                  f' data-level-page="{_href("questions/" + q["level"] + "/index.md", page_url)}"')
    # the study paths of the question, for the message when one of them is completed (W348)
    paths = []
    for i, p in enumerate(_paths):
        ids = [s["q"]["id"] for s in p["steps"]]
        if q["id"] in ids:
            paths.append({"title": p["title"], "ids": ids, "href": _href(p["src_uri"], page_url),
                          "next": _next_data(p, page_url)})
    if paths:
        level_data += f' data-paths="{html.escape(json.dumps(paths, ensure_ascii=False))}"'
    level_data += f' data-difficulty="{q["difficulty"]}" data-parts="{q.get("parts", 0)}"'
    return (f'<div class="question-tools" role="toolbar" aria-label="כלי השאלה" data-search-exclude data-qid="{q["id"]}"{level_data}>'
            + _video_tool(q)
            + _tool("qt-fold", "unfold-more", "פתח הכל", "", "פתח הכל")
            + _tool("qt-practice", "timer", "מצב ראיון", ' aria-pressed="false"', "ראיון")
            + _tool("qt-mark qt-solved", "solved", "פתרתי : לסמן כפתורה", ' data-mark="solved" aria-pressed="false"', "פתרתי")
            + _tool("qt-mark qt-star", "star", "מועדף : להוסיף למועדפים", ' data-mark="star" aria-pressed="false"', "מועדף")
            + random_btn
            + '</div>')


def video_clock(seconds: int) -> str:
    """A chapter's start as the player shows it: 0:00, 1:35, 1:02:05."""
    h, rest = divmod(int(seconds), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _video_attrs(q: dict) -> str:
    """The data video.js reads: the YouTube id and the chapters as [letter, start] pairs."""
    chapters = json.dumps(q["video_chapters"], ensure_ascii=False)
    return f' data-video="{html.escape(q["video"])}" data-video-chapters="{html.escape(chapters)}" aria-haspopup="dialog"'


def _video_tool(q: dict) -> str:
    """The "סרטון הסבר" page tool (V3), or "" for a question without a video."""
    if not q.get("video"):
        return ""
    return _tool("qt-video", "play", "סרטון הסבר", _video_attrs(q), "סרטון")


VIDEO_SOLUTION = re.compile(r'<details class="success"[^>]*>\s*<summary>.*?</summary>\n?', re.S)


def _video_link(q: dict, letter: str, start: int) -> str:
    """The link at the top of a part's solution: it opens the video's dialog at the part's
    chapter (video.js), or YouTube itself at that time without the script. A div, not a
    paragraph: the pill's border marks it as a link, without the underline of a link in
    running text."""
    href = f"https://www.youtube.com/watch?v={q['video']}&t={int(start)}s"
    label = ("לפרק בסרטון" + f'<span class="vc-time" dir="ltr">{video_clock(start)}</span>') if letter else "לסרטון ההסבר"
    return (f'<div class="video-chapter" data-search-exclude><a class="vc-link" href="{html.escape(href)}"'
            f'{_video_attrs(q)} data-video-start="{int(start)}" data-video-part="{letter}">'
            f'{ui_icon("play")}{label}</a></div>\n')


def video_links(output: str, q: dict) -> str:
    """A "לפרק בסרטון" link at the top of the first solution of every part (V3); on a page
    without parts, a "לסרטון ההסבר" link at the top of its first solution."""
    chapters = q.get("video_chapters")
    if not chapters:
        return output
    heads = list(QP_PART.finditer(output))
    if chapters[0][0] and len(heads) != len(chapters):
        raise PluginError(f'{q["src_uri"]}: {len(heads)} part headings in the built page, {len(chapters)} video chapters')
    starts = [h.end() for h in heads] if chapters[0][0] else [0]
    ends = starts[1:] + [len(output)]
    out, at = [], 0
    for (letter, start), lo, hi in zip(chapters, starts, ends):
        m = VIDEO_SOLUTION.search(output, lo, hi)
        if not m:
            raise PluginError(f'{q["src_uri"]}: no solution block for the video link of part {letter or "the question"}')
        out += [output[at:m.end()], _video_link(q, letter, start)]
        at = m.end()
    return "".join(out) + output[at:]


def _progress(ids) -> str:
    """Placeholder for the "solved n of m" bar; marks.js fills it from the browser's marks."""
    return (f'<div class="mark-progress" data-ids="{" ".join(ids)}" hidden>'
            '<span class="mp-bar"><i></i></span><span class="mp-text"></span></div>')


def _path_nav(q: dict, page_url: str) -> str:
    """One block per study path that contains the question: the path and step n of m, then
    the previous and the next step with their ids and titles (S419; a long title is cut
    with an ellipsis, the full one in the tooltip)."""
    lines = []
    for p in _paths:
        ids = [s["q"]["id"] for s in p["steps"]]
        if q["id"] not in ids:
            continue
        i = ids.index(q["id"])
        parts = [f'<span class="pn-path">מסלול <a href="{_href(p["src_uri"], page_url)}">{html.escape(p["title"])}</a></span>'
                 f'<span class="pn-step"><span class="pn-step-long">שלב {i + 1} מתוך {len(ids)}</span>'
                 f'<span class="pn-step-short" dir="ltr" aria-hidden="true">{i + 1}/{len(ids)}</span></span>']
        links = []
        for label, cls, k in (("הקודם", "pn-prev", i - 1), ("הבא", "pn-next", i + 1)):
            if 0 <= k < len(ids):
                other = p["steps"][k]["q"]
                title = html.escape(str(other["title"]))
                links.append(f'<a class="{cls}" href="{_href(other["src_uri"], page_url)}" title="{title}">'
                             f'<span class="pn-label">{label}<span class="pn-colon">\u00a0:</span></span> <span class="pn-id">{other["id"]}</span> '
                             f'<span class="pn-title">{title}</span></a>')
        if links:
            parts.append(f'<span class="pn-links">{"".join(links)}</span>')
        lines.append(f'<div class="path-nav-line mm-c{path_colour(p)}">' + "".join(parts) + "</div>")
    if not lines:
        return ""
    return '<div class="path-nav" data-search-exclude>' + "".join(lines) + "</div>\n\n"


def _inline_code(text: str) -> str:
    """Escape a note and turn `x` into <code>x</code> (keeps "f()" from being mirrored)."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


def _path_steps(page) -> str:
    p = next((p for p in _paths if p["src_uri"] == page.file.src_uri), None)
    if p is None:
        return ""
    items = []
    for n, s in enumerate(p["steps"], 1):
        q = s["q"]
        items.append(
            f'<li class="path-step" data-id="{q["id"]}"><span class="ps-num" data-search-exclude>{n}</span>'
            f'<div class="ps-body"><div class="ps-head">{question_chip(q["id"], q.get("parts", 0))}<span class="ps-id">{q["id"]}</span> '
            f'<a class="ps-title" href="{_href(q["src_uri"], page.url)}">{html.escape(str(q["title"]))}</a>'
            f'{level_chip(q["level"], True)}{difficulty_chip(q["difficulty"], True)}<span class="ps-mark"></span></div>'
            f'<p class="ps-note">{_inline_code(s["note"])}</p></div></li>')
    ids = [s["q"]["id"] for s in p["steps"]]
    c, n = path_colour(p), len(ids)
    qs = [s["q"] for s in p["steps"]]
    # the band of the path (round 22.1): its line's colour and icon, as on the map
    band = (f'<div class="path-band mm-c{c}" data-search-exclude><span class="pb-num" aria-hidden="true">{_paths.index(p) + 1}</span>'
            f'{path_icon(p)}<span class="pb-text">מסלול {_paths.index(p) + 1} מתוך {len(_paths)} · {n} שאלות</span></div>')
    # the finish card (round 22.2), shown by maps.js once every step is solved; it offers
    # the first unfinished path along the next keys
    finish = (f'<div class="path-finish mm-c{c}" data-ids="{" ".join(ids)}" '
              f'data-next="{html.escape(json.dumps(_next_data(p, page.url), ensure_ascii=False))}" data-search-exclude hidden>'
              f'<p class="pf-title">{path_icon(p)}סיימת את המסלול<span class="pf-n" dir="ltr">{n}/{n}</span></p>'
              f'<p class="pf-mix">{_diff_chips(qs)}</p>'
              '<p class="pf-next"><a class="md-button md-button--primary pf-go" href=""></a></p></div>')
    return band + _progress(ids) + f'<ol class="path-steps mm-c{c}">' + "".join(items) + "</ol>" + finish


def _diff_chips(qs) -> str:
    """The difficulty mix of some questions as chips ("2 קל", "3 בינוני")."""
    counts = {d: sum(q["difficulty"] == d for q in qs) for d in DIFFICULTIES}
    return "".join(f'<span class="chip chip-diff chip-diff-{d}">{n} {DIFFICULTIES[d]}</span>'
                   for d, n in counts.items() if n)


def _path_cards(page_url: str, featured: bool = False) -> str:
    """A card per study path (only the paths marked `featured` on the home page, W342): the
    title on its own line, the description, then the count and the difficulty mix; the "solved" bar shows once a
    question of the path is solved (marks.js, `.is-empty` hides it before)."""
    cards = []
    for p in _paths:
        if featured and not p["featured"]:
            continue
        ids = [s["q"]["id"] for s in p["steps"]]
        cards.append(
            f'<a class="level-card path-card" href="{_href(p["src_uri"], page_url)}">'
            f'<div class="lc-head"><span class="lc-name">{path_icon(p)}{html.escape(p["title"])}</span></div>'
            f'<p class="lc-desc">{html.escape(p["description"])}</p>'
            f'<div class="lc-diff"><span class="lc-count">{len(ids)} שאלות</span>'
            f'{_diff_chips([s["q"] for s in p["steps"]])}</div>'
            f'{_progress(ids)}</a>')
    return '<div class="level-cards path-cards">' + "".join(cards) + "</div>"


def _path_rows(page_url: str) -> str:
    """A row per study path (the paths page, session 34): the line's square with its number
    as on the metro map, the name (the link to the path's page, stretched over the row by
    31-maps-ux.css) over a one-line description (cut with an ellipsis, whole in the title),
    the count and the difficulty mix, and at the row's end the reader's progress: a thin
    bar with "n/m" and a link to the first question still unsolved ("להתחיל" before any is
    solved, then "להמשיך"; a check mark when all are). maps.js fills the progress from the
    solved marks (data-ids and data-hrefs, in the path's order); without it the link stays
    "להתחיל" at the first question."""
    rows = []
    for n, p in enumerate(_paths):
        qs = [s["q"] for s in p["steps"]]
        hrefs = [_href(q["src_uri"], page_url) for q in qs]
        title, desc = html.escape(p["title"]), html.escape(p["description"])
        rows.append(
            f'<li class="path-row"><span class="mm-num mm-c{n % MAPS_COLOURS + 1}" aria-hidden="true">{n + 1}</span>'
            f'<span class="pr-main"><a class="pr-name" href="{_href(p["src_uri"], page_url)}" title="{desc}">{title}</a>'
            f'<span class="pr-desc" title="{desc}">{desc}</span></span>'
            f'<span class="pr-mix"><span class="pr-count">{len(qs)} שאלות</span>{_diff_chips(qs)}</span>'
            f'<span class="pr-progress" data-name="{title}" data-ids="{" ".join(q["id"] for q in qs)}" data-hrefs="{" ".join(hrefs)}">'
            '<span class="pr-bar" aria-hidden="true" hidden><i></i></span><span class="pr-n" hidden></span>'
            f'<a class="pr-go" href="{hrefs[0]}" aria-label="להתחיל את המסלול {title}">להתחיל<span aria-hidden="true">←</span></a>'
            '<span class="pr-done" hidden>הושלם<span aria-hidden="true">✓</span></span></span></li>')
    return '<ol class="path-rows" data-search-exclude>' + "".join(rows) + "</ol>"


HOW_STEPS = [("search", "בוחרים שאלה"), ("timer", "פותרים לבד עם רמזים"), ("play", "בודקים מול פתרון מלא")]


def _how_it_works() -> str:
    """The home page's three steps as one compact line under the hero (session 34; three
    short lines on a phone), each with its small icon. It replaced the three cards of W340."""
    items = "".join(f'<li>{ui_icon(icon)}{text}</li>' for icon, text in HOW_STEPS)
    return f'<ol class="how-line" data-search-exclude>{items}</ol>'


def _has_tests(q: dict) -> bool:
    return (extract_code.ROOT / "tests" / q["id"]).exists()


# The level cards' pictures (round V, 15-home.css): drawn still, and moving only while a
# card is hovered or focused (home-extras.js turns the motion on outside an automated
# browser and reduced motion). student: an AND gate whose inputs count 00 to 11; junior: a
# FIFO that fills and drains; senior: a four-stage pipeline with two tokens in flight. The
# data flows right to left, the reading direction of the page.
HOME_LEVEL_ART = {
    "student": (
        '<g class="la-in la-a"><line x1="10" y1="18" x2="44" y2="18"/><rect x="2" y="14" width="8" height="8" rx="2"/></g>'
        '<g class="la-in la-b"><line x1="10" y1="38" x2="44" y2="38"/><rect x="2" y="34" width="8" height="8" rx="2"/></g>'
        '<path class="la-gate" d="M44 8h18a20 20 0 0 1 0 40h-18z"/>'
        '<g class="la-in la-y"><line x1="82" y1="28" x2="108" y2="28"/><circle cx="113" cy="28" r="5"/></g>'),
    "junior": (
        '<path class="la-wire" d="M118 28h-8M8 28H2"/><path class="la-head" d="M2 28l5-3.5v7z"/>'
        + "".join(f'<rect class="la-slot{" is-full" if i < 3 else ""}" style="--i:{i}" x="{93 - 16 * i}" y="16" width="13" height="24" rx="2"/>'
                  for i in range(6))
        + '<rect class="la-box" x="10" y="12" width="100" height="32" rx="4"/>'),
    "senior": (
        '<path class="la-wire" d="M118 28h-4M92 28h-7M63 28h-7M34 28h-7M5 28H2"/>'
        + "".join(f'<rect class="la-stage{" is-lit" if i in (1, 3) else ""}" style="--i:{i}" x="{92 - 29 * i}" y="17" width="22" height="22" rx="3"/>'
                  for i in range(4))
        + '<circle class="la-token la-t1" cx="103" cy="28" r="5"/><circle class="la-token la-t2" cx="103" cy="28" r="5"/>'),
}


def home_level_art(level: str) -> str:
    return (f'<svg class="lc-art lc-art-{level}" viewBox="0 0 120 56" aria-hidden="true" focusable="false">'
            f'{HOME_LEVEL_ART[level]}</svg>')


def home_diff_mix(qs) -> str:
    """The difficulty mix of a level as one stacked bar (easy, medium, hard shares, the
    --diff-* colours) and a legend of counts under it, which is what a screen reader reads."""
    counts = {d: sum(q["difficulty"] == d for q in qs) for d in DIFFICULTIES}
    bar = "".join(f'<i class="lc-seg lc-seg-{d}" style="flex-grow:{n}"></i>' for d, n in counts.items() if n)
    legend = "".join(f'<span class="lc-leg lc-leg-{d}"><b>{n}</b> {DIFFICULTIES[d]}</span>'
                     for d, n in counts.items() if n)
    return (f'<div class="lc-mix"><span class="lc-bar" aria-hidden="true">{bar}</span>'
            f'<span class="lc-legend"><span class="lc-sr">לפי קושי : </span>{legend}</span></div>')


def _level_cards(page_url: str) -> str:
    """A card per level: its name and count, a small moving picture (still until hovered or
    focused), the description, the difficulty mix as a stacked bar, and the "solved" bar."""
    base = _base(page_url)
    cards = []
    for level, label in LEVELS.items():
        qs = [q for q in _questions.values() if q["level"] == level]
        href = posixpath.relpath(f"{QUESTIONS_DIR}/{level}/", base or ".") + "/"
        mix = home_diff_mix(qs) if qs else '<span class="lc-empty">עדיין אין שאלות ברמה הזו</span>'
        cards.append(
            f'<a class="level-card" href="{href}">'
            f'<div class="lc-head"><span class="lc-title"><span class="lc-name">{label}</span>'
            f'<span class="lc-count">{len(qs)} שאלות</span></span>{home_level_art(level)}</div>'
            f'<p class="lc-desc">{LEVEL_DESC[level]}</p>'
            f'<div class="lc-diff">{mix}</div>'
            f'{_progress(sorted(q["id"] for q in qs)) if qs else ""}</a>'
        )
    return '<div class="level-cards">' + "".join(cards) + "</div>"


# The home page's dark band (round V): the level cards and the question of the day on a
# navy card like the hero, over a quiet pattern of board traces that ends in hexagonal pads.
# A few amber pulses run along the traces while the band is on screen (home-extras.js
# adds .is-live, never in an automated browser or under reduced motion).
HOME_BAND = re.compile(r"<!--\s*home-band\s*-->(.*?)<!--\s*/home-band\s*-->", re.S)
HOME_DAILY = re.compile(r"<!--\s*home-daily\s*-->")
HOME_TRACES = [
    "M0 40h180l30 30h170l20-20h120",
    "M0 120h90l40-40h110l30 30h60",
    "M1200 60h-160l-30 30h-140l-25-25h-95",
    "M1200 150h-90l-40 40h-150l-30-30h-70",
    "M0 250h140l35-35h120l25 25h90",
    "M1200 270h-200l-30-30h-110l-20 20h-60",
    "M560 0v40l30 30v60",
    "M700 320v-50l-30-30v-40",
]


def _hex(x: float, y: float, r: float = 7) -> str:
    pts = " ".join(f"{x + r * c:.1f},{y + r * s:.1f}" for c, s in
                   ((1, 0), (0.5, 0.866), (-0.5, 0.866), (-1, 0), (-0.5, -0.866), (0.5, -0.866)))
    return f'<polygon class="hb-pad" points="{pts}"/>'


def _trace_end(d: str) -> tuple[float, float]:
    """The last point of a trace written as M x y then h, v and l steps."""
    tokens = re.findall(r"[MhvlHVL]|-?\d+(?:\.\d+)?", d)
    x = y = 0.0
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == "M":
            x, y = float(tokens[i + 1]), float(tokens[i + 2]); i += 3
        elif t == "h":
            x += float(tokens[i + 1]); i += 2
        elif t == "v":
            y += float(tokens[i + 1]); i += 2
        elif t == "l":
            x += float(tokens[i + 1]); y += float(tokens[i + 2]); i += 3
        else:
            i += 1
    return x, y


def home_band_bg() -> str:
    traces = "".join(f'<path class="hb-trace" d="{d}"/>' for d in HOME_TRACES)
    pads = "".join(_hex(*_trace_end(d)) for d in HOME_TRACES)
    pulses = "".join(f'<path class="hb-pulse" style="--k:{k}" pathLength="1" d="{HOME_TRACES[i]}"/>'
                     for k, i in enumerate((0, 3, 4, 6)))
    svg = ('<svg class="hb-{}" viewBox="0 0 1200 320" preserveAspectRatio="xMidYMin slice" focusable="false">'
           f'{traces}{pads}{pulses}</svg>')
    return f'<div class="hb-bg" aria-hidden="true">{svg.format("top")}{svg.format("bottom")}</div>'


def home_band(output: str) -> str:
    """The band around a built page's part between <!-- home-band --> and <!-- /home-band -->
    (on_post_page: the cards are raw HTML, which a Markdown div would parse again)."""
    return HOME_BAND.sub(lambda m: f'<div class="home-band">{home_band_bg()}{m.group(1)}</div>', output)


HOME_EPOCH = dt.date(2026, 1, 1)   # day 0 of the question of the day (home-extras.js)
_home_teasers: dict[str, str] = {}


def home_teaser(q: dict, limit: int = 170) -> str:
    """The first sentence of a question's statement ("## השאלה") as plain text: math in
    plain symbols, no Markdown marks; cut at a word with "…" past `limit` characters."""
    if q["src_uri"] in _home_teasers:
        return _home_teasers[q["src_uri"]]
    from search_text import tex_to_text   # noqa: PLC0415 (the round V teaser only)
    text = (extract_code.ROOT / "docs" / q["src_uri"]).read_text(encoding="utf-8")
    para, inside = [], False
    for line in text.split("\n"):
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip() == STATEMENT
            continue
        if not inside:
            continue
        if not line.strip():
            if para:
                break
            continue
        if not para and re.match(r"\s|[<!?{|*`-]|\d+\.", line.replace("‏", "")):
            continue
        para.append(line.strip())
    s = " ".join(para).replace("‏", "")
    s = re.sub(r"\\\((.+?)\\\)", lambda m: tex_to_text(m.group(1)), s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\*\*|`", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    m = re.search(r"[.?!](?=\s|$)", s)
    if m and m.end() >= 40:
        s = s[: m.end()]
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(",;:  ") + "…"
    if s and not re.match(r"[א-ת]", s):
        s = "‏" + s
    _home_teasers[q["src_uri"]] = s
    return s


def _home_daily_list() -> list[dict]:
    return sorted(_questions.values(), key=lambda q: q["id"])


def home_daily_stride(n: int) -> int:
    """A step coprime with n near 0.618 n, so day after day jumps across the list and
    still visits every question once in n days."""
    import math   # noqa: PLC0415
    k = max(1, round(n * 0.618))
    while math.gcd(k, n) != 1:
        k += 1
    return k


def home_daily_index(day: dt.date, n: int) -> int:
    return ((day - HOME_EPOCH).days * home_daily_stride(n)) % n


def _home_daily_inner(q: dict, page_url: str) -> str:
    href = _href(q["src_uri"], page_url)
    box = '<span class="dc-box">תיבה אינטראקטיבית</span>' if q.get("interactive") else ""
    return (f'<div class="dc-art">{kind_icon(q["kind"])}{box}</div>'
            '<div class="dc-body">'
            '<p class="dc-label"><span class="dc-kicker">שאלת היום</span><span class="dc-date"></span><span class="dc-solved" hidden>✓ פתרת</span></p>'
            f'<p class="dc-title"><span class="dc-id">{q["id"]}</span> <a href="{href}">{html.escape(str(q["title"]))}</a></p>'
            f'<p class="dc-chips">{level_chip(q["level"])}{difficulty_chip(q["difficulty"])}{kind_chip(q["kind"])}</p>'
            f'<p class="dc-teaser">{html.escape(home_teaser(q))}</p>'
            '</div>'
            f'<a class="md-button md-button--primary dc-go" href="{href}">לפתור עכשיו</a>')


def home_daily(page_url: str) -> str:
    """The question of the day: the same for every reader, picked in the browser from the
    reader's local date (home-extras.js, the list is in the page as JSON); the page holds
    the pick of the build day, so it shows a valid question without the script."""
    qs = _home_daily_list()
    if not qs:
        return ""
    q = qs[home_daily_index(dt.date.today(), len(qs))]
    data = {
        "epoch": HOME_EPOCH.isoformat(), "stride": home_daily_stride(len(qs)),
        "levels": LEVELS, "diffs": DIFFICULTIES, "kinds": KINDS,
        "icons": {k: kind_icon(k) for k in KINDS},
        "qs": [[o["id"], str(o["title"]), o["level"], o["difficulty"], o["kind"], home_teaser(o),
                _href(o["src_uri"], page_url), int(bool(o.get("interactive")))] for o in qs],
    }
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<div class="daily-card" data-id="{q["id"]}" data-search-exclude>{_home_daily_inner(q, page_url)}'
            f'<script type="application/json" class="dc-data">{payload}</script></div>')


HERO_SEARCHES = ["FIFO", "PCIe", "SVA", "הסתברות", "חידות", "Gray"]

# The hero's background (session 30, in place of the rolling waves): a canvas that
# hero-board.js fills with a chip and its fan-out, electrons running on the wires; the chip
# sits in .hh-chip-slot, a column between the text and the builder on a wide screen and a
# strip under the numbers otherwise (21-interview.css).
HERO_BOARD = '<canvas class="hh-board" aria-hidden="true"></canvas>'

# The interview builder beside the hero's text (session 30, replacing the live example of
# M2): the reader picks a level, a length and kinds, and home.js fills a series of
# questions that fits the time (dvqInterview.buildPlan, from questions.json); "start"
# keeps the series in the browser, and interview mode walks through it question by
# question. It is in the page from the start, with the room of its series kept
# (33-steady-load.css): shown only once the script had filled it, it pushed the page under
# it down by 550 px on a tablet (session 35). Without scripts it does not show (.dvq-js).
INTERVIEW_LENGTHS = (20, 40, 60)


def _hero_builder() -> str:
    def seg(name: str, label: str, items, pressed) -> str:
        buttons = "".join(f'<button type="button" class="hb-opt" data-{name}="{v}" aria-pressed="{str(v == pressed).lower()}">{html.escape(t)}</button>'
                          for v, t in items)
        return (f'<div class="hb-group" role="group" aria-labelledby="hb-{name}"><span class="hb-label" id="hb-{name}">{label}</span>'
                f'<span class="hb-seg">{buttons}</span></div>')
    kinds = "".join(f'<button type="button" class="hb-topic" data-kind="{k}" aria-pressed="true">{html.escape(t)}</button>'
                    for k, t in KINDS.items())
    return ('<div class="hh-builder" data-search-exclude>'
            '<p class="hb-title">להרכיב ראיון</p>'
            '<p class="hb-note">בוחרים רמה, אורך ונושאים, ומקבלים סדרת שאלות שמתאימה לזמן.</p>'
            + seg("level", "רמה", LEVELS.items(), "junior")
            + seg("minutes", "אורך", [(m, f"{m} דקות") for m in INTERVIEW_LENGTHS], 40)
            + f'<div class="hb-group" role="group" aria-labelledby="hb-kinds"><span class="hb-label" id="hb-kinds">נושאים</span><span class="hb-topics">{kinds}</span></div>'
            '<ol class="hb-plan" aria-live="polite"></ol>'
            '<p class="hb-peek" aria-hidden="true"></p>'
            '<p class="hb-sum"></p>'
            '<div class="hb-actions"><a class="md-button hb-start" href="#">להתחיל את הראיון</a>'
            '<button type="button" class="hb-shuffle">סדרה אחרת</button></div>'
            '</div>')


def _hero(inner: str, page_url: str) -> str:
    """The home page's hero (UI319): the title and the lead from the page, on a navy card
    with a waveform pattern; "start practising" (marks.js points it at the first question
    not marked solved, student to senior), a random question, a large search field that
    opens the site search, a few ready searches, and one slim line of numbers."""
    order = sorted(_questions.values(), key=lambda q: (list(LEVELS).index(q["level"]), q["id"]))
    hrefs = [_href(q["src_uri"], page_url) for q in order]
    ids = [q["id"] for q in order]
    qs = list(_questions.values())
    tested = sum(q["has_code"] and _has_tests(q) for q in qs)
    boxes = sum(q.get("boxes", 0) for q in qs)
    stats = [("help", len(qs), "שאלות עם פתרון מלא"), ("tested", tested, "עם קוד שנבדק אוטומטית"),
             ("interactive", boxes, "תיבות אינטראקטיביות")]
    searches = "".join(f'<button type="button" class="hh-chip" data-q="{html.escape(t)}">{html.escape(t)}</button>' for t in HERO_SEARCHES)
    return (
        '<div class="home-hero" markdown>\n'
        f'<div class="hh-bg" aria-hidden="true">{HERO_BOARD}</div>\n'
        f'{inner.strip()}\n\n'
        '<div class="hh-tools" data-search-exclude>'
        '<div class="hh-actions">'
        f'<a class="md-button md-button--primary hh-start" href="{hrefs[0]}" data-hrefs="{html.escape(json.dumps(hrefs))}" data-ids="{" ".join(ids)}">להתחיל לתרגל</a>'
        f'<a class="md-button hh-random" href="{hrefs[0]}" data-hrefs="{html.escape(json.dumps(hrefs))}">{ui_icon("random")}שאלה אקראית</a></div>'
        '<div class="hh-find">'      # the search and its ready queries, a row of their own under the one yellow button
        f'<button type="button" class="hh-search">{ui_icon("search")}<span>חיפוש לפי מספר שאלה, שם או נושא</span><kbd>/</kbd></button>'
        f'<div class="hh-suggest"><span>למשל\u00a0:</span>{searches}</div></div>'
        '<div class="hh-stats">' + "".join(f'<span>{ui_icon(i)}<b>{n}</b> {label}</span>' for i, n, label in stats) + '</div>'
        '</div>\n'
        '<div class="hh-chip-slot" aria-hidden="true"></div>\n'
        f'{_hero_builder()}\n'
        '</div>\n'
    )


def _end_card(q: dict, page_url: str, next_page=None) -> str:
    """The card at the end of a question page (session 34), shown by question-page.js only
    while the question is marked solved: "פתרת את השאלה", then, for a question of a study
    path (the first one, the one the path strip shows first), its step with a thin bar and a
    large button to the path's next question (after the last one: a line and a link to the
    paths page); for a question of no path, the page's own next question. The wrapper is a
    polite live region, so the card is read when it appears after the click."""
    def button(label: str, other: dict) -> str:
        return (f'<a class="qe-next" href="{_href(other["src_uri"], page_url)}"><span class="qe-nb">'
                f'<span class="qe-nl">{label}</span><span class="qe-nt"><span class="qe-nid">{other["id"]}</span> '
                f'{html.escape(str(other["title"]))}</span></span><span class="qe-arrow" aria-hidden="true">←</span></a>')
    body = ""
    path = next((p for p in _paths if q["id"] in [s["q"]["id"] for s in p["steps"]]), None)
    if path:
        ids = [s["q"]["id"] for s in path["steps"]]
        i = ids.index(q["id"])
        body = (f'<p class="qe-prog"><span>שלב {i + 1} מתוך {len(ids)} במסלול '
                f'<a href="{_href(path["src_uri"], page_url)}">{html.escape(path["title"])}</a></span>'
                f'<span class="qe-bar" aria-hidden="true"><i style="--p: {(i + 1) / len(ids):.4f}"></i></span></p>')
        if i + 1 < len(ids):
            body += button("השאלה הבאה במסלול", path["steps"][i + 1]["q"])
        else:
            body += (f'<p class="qe-done">זו השאלה האחרונה במסלול\u00a0: סיימת אותו. '
                     f'<a href="{_href(PATHS_DIR + "/index.md", page_url)}">לכל המסלולים</a></p>')
    else:
        other = _questions.get(next_page.file.src_uri) if next_page is not None else None
        if other:
            body = button("השאלה הבאה", other)
        else:
            body = (f'<p class="qe-done">זו השאלה האחרונה ברמה. <a href="{_href("questions/" + q["level"] + "/index.md", page_url)}">'
                    f'לכל שאלות {html.escape(LEVELS[q["level"]])}</a></p>')
    return ('\n\n<div class="q-end-slot" aria-live="polite" data-search-exclude>'
            f'<section class="q-end" aria-label="פתרת את השאלה" hidden><p class="qe-h">{ui_icon("solved-on")}פתרת את השאלה</p>'
            f'{body}</section></div>\n\n')


def _about(q: dict, page_url: str) -> str:
    """"About the question", at the end of the page on a phone only (34-room.css): the topics,
    the date and the study paths, which on a computer sit in the header card and in the strip
    under it. On a phone they pushed the statement down to 65% of the first screen, so there
    they are hidden at the top and shown here, with the titles of the path's neighbours."""
    topics = "".join(_tag_link(t, _base(page_url), "qa-tag") for t in q["tags"])
    added = _added_date(q)
    lines = [f'<p class="qa-topics">{topics}</p>'] if topics else []
    for p in _paths:
        ids = [s["q"]["id"] for s in p["steps"]]
        if q["id"] not in ids:
            continue
        i = ids.index(q["id"])
        links = "".join(
            f'<a class="qa-step" href="{_href(p["steps"][k]["q"]["src_uri"], page_url)}"><span class="qa-label">{label}</span> '
            f'<span>{html.escape(str(p["steps"][k]["q"]["title"]))}</span></a>'
            for label, k in (("הקודמת", i - 1), ("הבאה", i + 1)) if 0 <= k < len(ids))
        lines.append(f'<div class="qa-path mm-c{path_colour(p)}"><p>מסלול <a href="{_href(p["src_uri"], page_url)}">{html.escape(p["title"])}</a>, '
                     f'שלב {i + 1} מתוך {len(ids)}</p>{links}</div>')
    if added:
        lines.append(f'<p class="qa-date">נוספה ב-{_date_he(added)}</p>')
    return f'\n\n<section class="q-about" aria-label="על השאלה" data-search-exclude>{"".join(lines)}</section>\n\n'


def _related(q: dict, page_url: str) -> str:
    """Up to RELATED_MAX other questions that share the most (non-generic) tags."""
    mine = set(q["tags"]) - GENERIC_TAGS
    scored = []
    for other in _questions.values():
        if other["id"] == q["id"]:
            continue
        shared = mine & set(other["tags"])
        if shared:
            same_level = other["level"] == q["level"]
            scored.append((-len(shared), not same_level, abs(int(other["id"]) - int(q["id"])), other))
    scored.sort(key=lambda t: t[:3])
    if not scored:
        return ""
    items = []
    for *_, other in scored[:RELATED_MAX]:
        href = _href(other["src_uri"], page_url)
        items.append(
            f'<li><span class="rq-id">{other["id"]}</span> '
            f'<a class="rq-title" href="{href}">{html.escape(str(other["title"]))}</a>'
            f'{level_chip(other["level"], True)}{difficulty_chip(other["difficulty"], True)}</li>'
        )
    return "\n\n## שאלות קשורות\n\n<ul class=\"related-questions\">\n" + "\n".join(items) + "\n</ul>\n"


def _by_added() -> list[dict]:
    """The questions with an added date, the newest first (a later id first on one day)."""
    return sorted((q for q in _questions.values() if _added_date(q)), key=lambda q: (_added_date(q), q["id"]), reverse=True)


def _date_he(d: dt.date) -> str:
    return f"{d.day} ב{MONTHS[d.month - 1]} {d.year}"


def _question_item(q: dict, page_url: str) -> str:
    return (f'<li>{question_chip(q["id"], q.get("parts", 0))}<span class="rq-id">{q["id"]}</span> '
            f'<a class="rq-title" href="{_href(q["src_uri"], page_url)}">{html.escape(str(q["title"]))}</a>'
            f'{level_chip(q["level"], True)}{difficulty_chip(q["difficulty"], True)}{kind_chip(q["kind"], True)}</li>')


def _continue_card() -> str:
    """Filled by marks.js from the last question this browser opened; hidden until then."""
    return '<div class="continue-card" hidden data-search-exclude></div>'


def _my_map(page_url: str) -> str:
    """My map (session 30): a square per question, a row per level, painted by home-extras.js
    from this browser's marks (solved, started: an interview done);
    hidden until the reader has marked or started a question."""
    rows = []
    for lv, name in LEVELS.items():
        qs = sorted((q for q in _questions.values() if q["level"] == lv), key=lambda q: q["id"])
        cells = "".join(f'<a class="mm-cell" href="{_href(q["src_uri"], page_url)}" data-id="{q["id"]}" tabindex="-1" '
                        f'aria-label="{q["id"]} {html.escape(str(q["title"]))}"></a>' for q in qs)
        rows.append(f'<div class="mm-row"><span class="mm-level">{name}</span><div class="mm-cells">{cells}</div></div>')
    legend = ('<p class="mm-legend" aria-hidden="true"><span><i class="mm-k-solved"></i>פתרתם</span>'
              '<span><i class="mm-k-started"></i>התחלתם</span><span><i></i>עוד לא</span></p>')
    return ('<section class="my-map" hidden data-search-exclude aria-labelledby="my-map-title">'
            '<h2 id="my-map-title">המפה שלי</h2>'
            '<p class="mm-stats"></p>'
            f'<div class="mm-grid" role="group" aria-label="השאלות לפי רמה">{"".join(rows)}</div>'
            f'{legend}<p class="mm-peek" aria-live="polite"><span class="mm-hint-keys">החצים עוברים בין הריבועים, ו-Enter פותח שאלה.</span><span class="mm-hint-touch">נגיעה בריבוע פותחת את השאלה.</span></p></section>')


def _recent(page_url: str) -> str:
    qs = _by_added()[:RECENT_MAX]
    if not qs:
        return ""
    href = posixpath.relpath("new/", _base(page_url) or ".") + "/"
    # the way into the catalog page (W341) sits here since session 34, beside the link to the dates
    return ('<ul class="related-questions recent-questions">\n' + "\n".join(_question_item(q, page_url) for q in qs)
            + f'\n</ul>\n<p class="recent-more"><a class="md-button md-button--primary" href="{_href("all.md", page_url)}">'
            f'לכל {len(_questions)} השאלות</a><a href="{href}">כל השאלות לפי תאריך ההוספה</a></p>')


def _whats_new(page_url: str) -> str:
    """Every question by the day it was added, the newest day first."""
    out, day = [], None
    for q in _by_added():
        if _added_date(q) != day:
            if day is not None:
                out.append("</ul>")
            day = _added_date(q)
            n = sum(_added_date(o) == day for o in _questions.values())
            out.append(f'<h2 class="new-day" id="d{day.isoformat()}">\u200f{_date_he(day)} '
                       f'<span class="new-count">{n} {"שאלה" if n == 1 else "שאלות"}</span></h2>\n<ul class="related-questions">')
        out.append(_question_item(q, page_url))
    if out:
        out.append("</ul>")
    return "\n".join(out)


CHEVRON = '<svg class="dd-chev" viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>'
TOPICS_SEARCH_MIN = 9   # the topics popover gets its own search field from this many topics


def _table(level: str | None, page_url: str) -> str:
    """A filterable question table (UI322, UI323; one row of filters and one-line rows since
    session 34, 30-lists-ux.css). The bar: a search field (title, topics in both names, id),
    a dropdown button per filter (level on the all-questions table, difficulty, kind, the
    reader's marks, topic), each opening a small popover of single choices, the sort select
    of phones and "random question"; under it the active filters as removable chips with
    the count. Each row has the id, the kind's icon, the title and its subtitle (the part
    after " – ", muted), the reader's marks, the level on the all-questions table, and the
    difficulty; on a phone a row is a two-line card. The topics are not shown in a row
    (the owner's choice), only filtered and searched by. question-filter.js opens the
    popovers, keeps the filters in the address and says what to do when no row is left."""
    rows = sorted(
        (q for q in _questions.values() if level is None or q["level"] == level),
        key=lambda q: q["id"],
    )
    if not rows:
        return '<p class="questions-empty">עדיין אין שאלות בקטגוריה הזו.</p>'

    count = {}
    for q in rows:
        for t in q["tags"]:
            count[t] = count.get(t, 0) + 1
    tags = sorted(count, key=lambda t: (-count[t], topic_name(t)))   # the most common first
    base_id = f"qf-{level or 'all'}"

    def chip(name: str, value: str, label: str, extra: str = "") -> str:
        icon = kind_icon(value) if name == "kind" and value else ""
        pressed = "true" if not value else "false"
        return (f'<button type="button" class="filter-chip{" is-active" if not value else ""}" data-value="{html.escape(value)}" '
                f'aria-pressed="{pressed}"{extra}>{icon}{html.escape(label)}</button>')

    def group(name: str, label: str, chips: str, cls: str = "", head: str = "", tail: str = "") -> str:
        pop = f"{base_id}-{name}"
        return (f'<div class="filter-group filter-dd{cls}" data-filter="{name}" data-value="">'
                f'<button type="button" class="dd-btn" aria-expanded="false" aria-controls="{pop}">'
                f'<span class="filter-label">{label}</span><span class="dd-val"></span>{CHEVRON}</button>'
                f'<div class="dd-pop" id="{pop}" role="group" aria-label="{label}" hidden>{head}'
                f'<div class="dd-list">{chips}</div>{tail}</div></div>')

    def seg(name: str, label: str, values) -> str:
        return group(name, label, chip(name, "", "הכל") + "".join(chip(name, v, l) for v, l in values))

    topic_chips = chip("tag", "", "הכל") + "".join(
        chip("tag", t, topic_name(t), f' data-count="{count[t]}" data-en="{html.escape(t)}"') for t in tags)
    find = ('<input type="search" class="topics-search" placeholder="חיפוש נושא" aria-label="חיפוש נושא">'
            if len(tags) >= TOPICS_SEARCH_MIN else "")
    topics = group("tag", "נושא", topic_chips, " filter-topics", find, '<p class="topics-none" hidden>אין נושא כזה.</p>')

    sorts = [("id", "מספר"), ("title", "שם")] + ([("level", "משרה")] if level is None else []) + [("difficulty", "קושי")]
    # The filter and the table stay out of the site search, under one <section>: the search
    # plugin of Material ends an exclusion at the first closing tag of the same name inside
    # it (a nested </div>), so the excluded element must be a tag that is not nested in it.
    out = ['<section class="q-noindex" markdown="0" data-search-exclude>',
           '<div class="question-filter" markdown="0">']
    out.append('<div class="filter-bar">'
               '<label class="filter-search"><span class="filter-search-label">חיפוש</span>'
               '<input type="search" data-filter="text" placeholder="שם, נושא או מספר"></label>'
               '<div class="filter-dds">')
    if level is None:
        out.append(seg("level", "משרה", LEVELS.items()))
    out.append(seg("difficulty", "קושי", DIFFICULTIES.items()))
    out.append(seg("kind", "סוג", [(k, v) for k, v in KINDS.items() if any(q["kind"] == k for q in rows)]))
    out.append(seg("mark", "סימון", [("star", "מועדפים"), ("solved", "פתורות"), ("unsolved", "לא פתורות")]))
    out.append(topics)
    out.append('</div><button type="button" class="filter-random">שאלה אקראית</button></div>')
    out.append('<div class="filter-status"><div class="filter-active" aria-live="polite"><span class="filter-count"></span></div>'
               '<label class="filter-sort">מיון <select>'
               + "".join(f'<option value="{k}">{l}</option>' for k, l in sorts)
               + '</select></label></div>')
    out.append("</div>")

    def th(key: str, label: str) -> str:
        return f'<th data-sort="{key}"><button type="button" class="th-sort">{label}</button></th>'

    level_col = th("level", "משרה") if level is None else ""
    new = _new_ids()
    # The table itself has no class, so Material styles it and wraps it for scrolling
    out.append('<div class="questions-wrap"><table><thead><tr>'
               f'{th("id", "#")}{th("title", "שאלה")}{level_col}{th("difficulty", "קושי")}'
               "</tr></thead><tbody>")
    for q in rows:
        href = _href(q["src_uri"], page_url)
        main, sub = split_title(q["title"])
        sub_html = f'<span class="q-sub">{html.escape(sub)}</span>' if sub else ""
        level_td = f'<td class="q-level">{level_chip(q["level"])}</td>' if level is None else ""
        # the words the quick jump finds a question by (search_words) and its study paths
        search = " ".join([q["id"], str(int(q["id"])), str(q["title"]), *q["tags"], *(topic_name(t) for t in q["tags"]),
                           search_words(q), *(p["title"] for p in _paths if any(s["q"]["id"] == q["id"] for s in p["steps"]))])
        out.append(
            f'<tr data-id="{q["id"]}" data-level="{q["level"]}" data-difficulty="{q["difficulty"]}" data-kind="{q["kind"]}" '
            f'data-level-rank="{LEVEL_RANK[q["level"]]}" data-diff-rank="{DIFF_RANK[q["difficulty"]]}" '
            f'data-tags="{html.escape(" ".join(q["tags"]))}" data-search="{html.escape(search.lower())}">'
            f'<td class="q-id"><span class="q-idn">{q["id"]}</span></td>'
            f'<td class="q-title"><div class="q-line"><span class="q-kind q-kind-{q["kind"]}" title="{KINDS[q["kind"]]}">{kind_icon(q["kind"])}</span>'
            f'<a href="{href}" title="{html.escape(str(q["title"]))}">{html.escape(main)}</a>'
            f'{new_chip(q) if q["id"] in new else ""}<span class="q-marks"></span>{sub_html}</div></td>'
            f"{level_td}"
            f'<td class="q-diff">{difficulty_chip(q["difficulty"])}</td>'
            "</tr>"
        )
    out.append("</tbody></table></div>")
    out.append('<div class="questions-none" hidden></div>')
    out.append('</section>')
    return "\n".join(out)


# The header band of a level page and of the all-questions page (round V, 17-lists.css,
# level-page.js): the page's own title and lead on a navy band with a quiet circuit-trace
# background, the level's icon, the number of questions, the difficulty mix as a stacked
# bar and the reader's progress. The pattern is there twice, side by side, so the stylesheet
# can roll it along one width without a seam (only while level-page.js sets .is-live).
LISTS_TOP = re.compile(r"^# (?P<title>[^\n]+)\n\n(?P<lead>(?:(?!<!--)[^\n]+\n)+)\n*"
                       r"(?P<ph><!--\s*questions-table(?:\s+level=(?P<level>\w+))?\s*-->)", re.M)
LISTS_TRACE_PATHS = (
    '<path d="M0 20h90l12 12h120l12-12h110l12 12h70l12-12h42M400 32v14"/>'
    '<path class="lb-t2" d="M0 60h40l14-14h80l14 14h150l14 14h60l14-14h94"/>'
    '<path d="M0 100h130l12-12h90l12 12h236M260 100v-18M70 60v18"/>'
    '<circle cx="400" cy="46" r="3"/><circle cx="260" cy="82" r="3"/><circle cx="70" cy="78" r="3"/>'
    '<circle cx="222" cy="32" r="2.5"/><circle cx="298" cy="60" r="2.5"/><circle cx="142" cy="88" r="2.5"/>')
LISTS_TRACES = (
    '<svg class="lb-traces" viewBox="0 0 480 120" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
    f'<g class="lb-roll"><g>{LISTS_TRACE_PATHS}</g><g transform="translate(480 0)">{LISTS_TRACE_PATHS}</g></g></svg>')


def _lists_band(level: str | None, title: str, lead: str) -> str:
    qs = [q for q in _questions.values() if level is None or q["level"] == level]
    ids = sorted(q["id"] for q in qs)
    counts = {d: sum(q["difficulty"] == d for q in qs) for d in DIFFICULTIES}
    segs = "".join(f'<i class="lb-seg lb-seg-{d}" style="flex-grow:{n}"></i>' for d, n in counts.items() if n)
    legend = "".join(f'<span class="lb-key lb-key-{d}"><i aria-hidden="true"></i>{DIFFICULTIES[d]} <b>{n}</b></span>'
                     for d, n in counts.items() if n)
    icon = level or "all"
    kind = "lb-level" if level else "lb-all"
    return (
        f'<div class="list-band {kind}" markdown>\n'
        f'<div class="lb-bg" aria-hidden="true">{LISTS_TRACES}</div>\n'
        f'<div class="lb-icon" aria-hidden="true"><span class="lvl-icon lvl-icon-{icon}"></span></div>\n\n'
        f'# {title}\n\n{lead.strip()}\n{{ .lb-lead }}\n\n'
        '<div class="lb-side" data-search-exclude>'
        f'<p class="lb-count">\u200f<b>{len(qs)}</b> שאלות</p>'
        f'<div class="lb-diff"><span class="lb-bar" aria-hidden="true">{segs}</span>'
        f'<span class="lb-legend">{legend}</span></div>'
        f'<div class="lb-progress is-empty" data-ids="{" ".join(ids)}">'
        '<span class="lb-ptext">עוד לא סימנת שאלות כפתורות</span>'
        '<span class="lb-pbar" aria-hidden="true"><i></i></span></div>'
        '</div>\n'
        '</div>\n\n'
        f'{"<!-- questions-table" + (" level=" + level if level else "") + " -->"}'
    )


def _lists_top(markdown: str, page=None) -> str:
    """The title and the lead right before a questions table become its header band. The
    band wraps the page's "# title", and MkDocs takes a page's title only from a heading
    that opens the page: a level page (no title in its front matter, no nav entry) was then
    named after its file, "Index", in the browser tab and in the header. So the title goes
    into the page's meta here, unless the page already gives one."""
    def band(m: re.Match) -> str:
        if page is not None:
            page.meta.setdefault("title", m.group("title").strip())
        return _lists_band(m.group("level"), m.group("title"), m.group("lead"))
    return LISTS_TOP.sub(band, markdown, count=1)


def _run_panel(q: dict, markdown: str) -> str:
    """HTML for the in-browser Python runner, or "" when the question has no demo."""
    tests = extract_code.ROOT / "tests" / q["id"]
    demo = tests / "demo.py"
    if not demo.exists():
        return ""
    page_code = "\n".join(extract_code.blocks_from_text(markdown, "python"))
    demo_code = demo.read_text(encoding="utf-8")

    sv_note = ""
    tb = tests / "tb.sv"
    if tb.exists():
        translated = "//@translation-of" in tb.read_text(encoding="utf-8")
        sv_note = ("<p class=\"py-runner-note\">קוד ה-SystemVerilog בשאלה נבדק אוטומטית ב-Verilator "
                   "בכל עדכון של האתר"
                   + (" (בגרסת בדיקה שמותאמת למגבלות הסימולטור)" if translated else "")
                   + ".</p>")

    return f"""

## הרצה בדפדפן

<details class="example py-runner">
<summary>▶ הרצת קוד ה-Python של השאלה</summary>
<p class="py-runner-note">הפונקציות מהפתרון כבר טעונות. אפשר לשנות את הקוד שבתיבה ולהריץ שוב
(Ctrl+Enter). ליד כל <code>print</code> שבהערה שלו כתוב הערך הצפוי מופיע סימן אחרי ההרצה.</p>
<p class="py-runner-note py-keys" id="py-keys">בתוך העורך המקש Tab מזיח את הקוד. כדי לצאת ממנו במקלדת לוחצים Esc ואז Tab.</p>
<script type="application/json" class="py-page-code">{json.dumps(page_code).replace("</", "<\\/")}</script>
<div class="py-editor-wrap"><textarea class="py-editor" aria-label="הקוד להרצה (Python)" aria-describedby="py-keys" spellcheck="false" dir="ltr" rows="{min(max(demo_code.count(chr(10)) + 1, 6), 22)}">{html.escape(demo_code)}</textarea></div>
<div class="py-buttons">
<button type="button" class="md-button md-button--primary py-run">▶ הרץ</button>
<button type="button" class="md-button py-stop" disabled>עצור</button>
<button type="button" class="md-button py-reset">איפוס</button>
<span class="py-status" role="status" aria-live="polite"></span>
</div>
<ol class="py-stages" hidden aria-hidden="true"><li data-stage="download">מוריד את Python (פעם אחת)</li><li data-stage="run">טוען את הפתרון ומריץ</li></ol>
<div class="py-output-wrap" hidden><button type="button" class="py-copy" title="העתקת הפלט" aria-label="העתקת הפלט"></button><pre class="py-output" dir="ltr"></pre></div>
<div class="py-checks" hidden></div>
{sv_note}
</details>
"""


def _comments_block() -> str:
    """The giscus comments section (GitHub Discussions), or "" until the repository and
    category ids are set in mkdocs.yml (extra.comments)."""
    c = _comments
    if not (c.get("repo") and c.get("repo_id") and c.get("category_id")):
        return ""
    attrs = {"data-repo": c["repo"], "data-repo-id": c["repo_id"], "data-category": c.get("category", ""),
             "data-category-id": c["category_id"], "data-mapping": "pathname", "data-strict": "1",
             "data-reactions-enabled": "1", "data-emit-metadata": "0", "data-input-position": "top",
             "data-theme": "preferred_color_scheme", "data-lang": "he", "data-loading": "lazy"}
    attr_text = " ".join(f'{k}="{html.escape(v)}"' for k, v in attrs.items())
    return ("\n\n## דיון\n\n"
            '<p class="comments-note">שאלות, תיקונים ופתרונות אחרים : הדיון נשמר ב-GitHub Discussions של המאגר, '
            "וכדי לכתוב צריך להתחבר עם חשבון GitHub.</p>\n"
            f'<div class="comments"><script src="https://giscus.app/client.js" {attr_text} crossorigin="anonymous" async></script></div>\n')


def _cost_chip(text: str) -> str:
    """One chip: the label in bold, then the value (arithmatex wraps its \\( \\) math)."""
    label, _, value = text.strip().partition(" ")
    return f'<span class="cost-chip"><b>{html.escape(label)}</b> {html.escape(value.strip())}</span>'


def _cost_chips(m: re.Match) -> str:
    """A cost comment line as a row of chips, at the indentation of the comment."""
    chips = "".join(_cost_chip(c) for c in m.group(2).split(" | "))
    return f'{m.group(1)}<div class="cost-chips" role="note" aria-label="סיבוכיות" data-search-exclude>{chips}</div>'


def on_page_markdown(markdown, page, config, files, **kwargs):
    q = _questions.get(page.file.src_uri)
    # the sitemap's lastmod: a question's own last commit; a page that lists questions
    # changes with them, so it gets the site's
    page.update_date = (_page_dates.get(page.file.src_uri) if q else None) or _site_date or page.update_date
    if q:
        page.meta["tags"] = [LEVELS[q["level"]], DIFFICULTIES[q["difficulty"]], *q["tags"]]
        # the header card shows the tags; the side navigation held one link beside the page
        # (the level's list, now the card's level chip) and took a fifth of its width from
        # the code, so it stays only as the drawer of a small screen
        page.meta.setdefault("hide", []).extend(["tags", "navigation"])
        markdown = (_header(q, markdown, page.url, _tools(q, page.url)) + _path_nav(q, page.url) + _part_row(q) + markdown
                    + _run_panel(q, markdown) + _source_line(q) + _end_card(q, page.url, page.next_page) + _about(q, page.url) + _related(q, page.url) + _comments_block())

    markdown = COST_LINE.sub(_cost_chips, markdown)
    markdown = CARDS.sub(lambda m: _level_cards(page.url), markdown)
    markdown = HOME_DAILY.sub(lambda m: home_daily(page.url), markdown)
    markdown = HERO.sub(lambda m: _hero(m.group(1), page.url), markdown)
    markdown = PATH_STEPS.sub(lambda m: _path_steps(page), markdown)
    markdown = PATH_CARDS.sub(lambda m: _path_cards(page.url, True) if m.group(1) else _path_rows(page.url), markdown)
    markdown = MAPS_METRO.sub(lambda m: maps_metro(page.url, bool(m.group(1))), markdown)
    markdown = HOW_IT_WORKS.sub(lambda m: _how_it_works(), markdown)
    markdown = CONTINUE.sub(lambda m: _continue_card(), markdown)
    markdown = MY_MAP.sub(lambda m: _my_map(page.url), markdown)
    markdown = RECENT.sub(lambda m: _recent(page.url), markdown)
    markdown = WHATS_NEW.sub(lambda m: _whats_new(page.url), markdown)
    markdown = _lists_top(markdown, page)
    return PLACEHOLDER.sub(lambda m: _table(m.group(1), page.url), markdown)


def explorer_scripts(output: str, page_url: str) -> str:
    """The script tags for the explorer boxes in a built page: the core, then the file of
    every kind on the page (each once), or "" when the page has no box."""
    files: list[str] = []
    for tag in EXPLORER_BOX.findall(output):
        m = EXPLORER_KIND.search(tag)
        if not m:
            raise PluginError(f"{page_url}: an explorer box without data-kind: {tag[:80]}")
        kind = m.group(1)
        if kind not in _kind_files:
            raise PluginError(f"{page_url}: no file in docs/{EXPLORER_DIR}/ registers the explorer kind {kind!r}")
        if _kind_files[kind] not in files:
            files.append(_kind_files[kind])
    if not files:
        return ""
    base = _base(page_url) or "."
    return "".join(f'<script src="{posixpath.relpath(f"{EXPLORER_DIR}/{name}", base)}"></script>'
                   for name in ["core.js", *files])


def wavedrom_scripts(output: str, page_url: str) -> str:
    """The WaveDrom scripts, the waveform viewer and the init script for a built page with a
    ```wavedrom block, or "" for every other page."""
    if WAVEDROM_BLOCK not in output:
        return ""
    base = _base(page_url) or "."
    local = [posixpath.relpath(WAVE_VIEWER, base), posixpath.relpath(WAVEDROM_INIT, base)]
    return "".join(f'<script src="{src}"></script>' for src in [*WAVEDROM_CDN, *local])


def _top_split(text: str, sep: str = ",") -> list[str]:
    """Text split at its top-level separators: not inside parentheses (:is(a, b), url()) or
    strings."""
    parts, depth, quote, cur, i = [], 0, None, [], 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                cur.append(ch)
                i += 1
                ch = text[i] if i < len(text) else ""
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch in "()":
            depth += 1 if ch == "(" else -1
        elif ch == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    parts.append("".join(cur))
    return [p.strip() for p in parts if p.strip()]


def css_items(css: str) -> list[tuple[str, str | None]]:
    """The top-level items of minified CSS, in order: (prelude, block) for a rule or an
    at-rule with a block (the text between its braces), (statement, None) for an at-rule that
    ends with ";". Strings and parentheses are skipped over, so a brace or a ";" inside them
    does not count; the items joined back give the text again."""
    items, i, n = [], 0, len(css)
    while i < n:
        start, depth, quote = i, 0, None
        while i < n:
            c = css[i]
            if quote:
                if c == "\\":
                    i += 1
                elif c == quote:
                    quote = None
            elif c in "\"'":
                quote = c
            elif c in "()":
                depth += 1 if c == "(" else -1
            elif depth == 0 and c in "{;":
                break
            i += 1
        if i >= n:
            if css[start:].strip():
                items.append((css[start:].strip(), None))
            break
        if css[i] == ";":
            items.append((css[start:i + 1].strip(), None))
            i += 1
            continue
        brace, level = i, 0
        while i < n:
            c = css[i]
            if quote:
                if c == "\\":
                    i += 1
                elif c == quote:
                    quote = None
            elif c in "\"'":
                quote = c
            elif c == "{":
                level += 1
            elif c == "}":
                level -= 1
                if level == 0:
                    break
            i += 1
        items.append((css[start:brace].strip(), css[brace + 1:i]))
        i += 1
    return items


def _group(prelude: str) -> bool:
    """Whether an item is an at-rule that holds rules (@media, @supports ...)."""
    m = re.match(r"@([\w-]+)", prelude)
    return bool(m) and m.group(1).lower() in CSS_GROUPS


def _alternatives(sel: str) -> list[str]:
    """A selector with every :is(), :where() and :has() replaced by each of its arguments in
    turn: the selector matches only where one of these could."""
    m = SEL_GROUP.search(sel)
    if not m:
        return [sel]
    i, depth = m.end(), 1
    while depth:
        depth += (sel[i] == "(") - (sel[i] == ")")
        i += 1
    return [alt for arg in _top_split(sel[m.end():i - 1]) for alt in _alternatives(sel[:m.start()] + " " + arg + " " + sel[i:])]


def selector_needs(selectors: str) -> list[frozenset]:
    """What each alternative of a selector list needs on a page: its class names (".x"), ids
    ("#x") and box kinds ("k:x"), outside :not() and the other functional pseudo-classes. An
    empty set (an element or attribute selector) can match on any page."""
    needs = []
    for sel in _top_split(selectors):
        for alt in _alternatives(sel):
            flat, depth = [], 0
            for ch in alt:                    # drop the arguments of :not(), :nth-child() ...
                depth += (ch == "(") - (ch == ")")
                if depth == 0 and ch != ")":
                    flat.append(ch)
            # an attribute selector needs nothing but a box's data-kind ([href$=".svg"] names no class)
            text = re.sub(r'\[(?!data-kind="[\w-]+"\])[^\]]*\]', "", "".join(flat))
            tokens = SEL_TOKEN.findall(text)
            needs.append(frozenset("." + c if c else "#" + i if i else "k:" + k for c, i, k in tokens))
    return needs


def _own_vars(block: str, others: str) -> bool:
    """A rule that only sets custom properties no other stylesheet reads (a sheet's colours
    set on .md-typeset): it does not decide where its sheet is needed."""
    names = [d.split(":", 1)[0].strip() for d in _top_split(block, ";")]
    return bool(names) and all(n.startswith("--") and f"var({n}" not in others for n in names)


def _load_sheet_needs(docs_dir: Path, parts: list[str]) -> dict[str, list[frozenset]]:
    """What each selector of each question sheet needs on a page (see selector_needs)."""
    texts = {part: (docs_dir / part).read_text(encoding="utf-8") for part in parts}
    needs: dict[str, list[frozenset]] = {}
    for sheet in (p for p in parts if "/questions/" in p):
        others = "".join(text for part, text in texts.items() if part != sheet)
        out: list[frozenset] = []

        def walk(css: str) -> None:
            for prelude, block in css_items(css):
                if block is None or (prelude.startswith("@") and not _group(prelude)):
                    continue
                if _group(prelude):
                    walk(block)
                elif not _own_vars(block, others):
                    out.extend(selector_needs(prelude))

        walk(minify_css(texts[sheet]))
        needs[sheet] = out
    return needs


def _words_of(path: Path) -> tuple[set, tuple]:
    """The words of a built script and the class prefixes it builds names from, with those of
    a local script it loads itself (run-python.js loads vendor/codemirror.min.js); cached."""
    if path not in _script_words:
        text = path.read_text(encoding="utf-8", errors="ignore") if path.is_file() else ""
        for name in JS_FILE.findall(text):
            loaded = path.parent / name
            if loaded.is_file() and loaded != path:
                text += "\n" + loaded.read_text(encoding="utf-8", errors="ignore")
        _script_words[path] = (set(JS_WORD.findall(text)), tuple(set(JS_PREFIX.findall(text))))
    return _script_words[path]


def page_marks(output: str, page_file: Path, site_dir: Path, site_path: str) -> tuple[set, tuple]:
    """What a built page holds that a selector can need: ".class", "#id" and "k:kind" from
    its HTML, and every word of its inline scripts and of the scripts it loads (as a class
    and as an id), with the prefixes those scripts build class names from. page_file is the
    page's file in site_dir (it may not be written yet); site_path is the site's own path
    ("/DV-Interview-Questions/"), for the 404 page's absolute links."""
    marks = {"." + c for m in CLASS_ATTR.finditer(output) for c in (m.group(1) or m.group(2) or "").split()}
    marks |= {"#" + i for i in ID_ATTR.findall(output)} | {"k:" + k for k in KIND_ATTR.findall(output)}
    words, prefixes = set(), set()
    for code in INLINE_SCRIPT.findall(output):
        words |= set(JS_WORD.findall(code))
        prefixes |= set(JS_PREFIX.findall(code))
    for src in SCRIPT_TAG.findall(output):
        if "://" in src:
            continue
        path = (site_dir / src[len(site_path):] if src.startswith(site_path) else page_file.parent / src).resolve()
        w, p = _words_of(path)
        words |= w
        prefixes |= set(p)
    marks |= {"." + w for w in words} | {"#" + w for w in words}
    # a prefix with a hyphen ("il-i", "is-") may go on with anything; a bare one ("c" of
    # `c${n}`, or the "M" of an SVG path) only with a number
    marks |= {f".{p}{n}" for p in prefixes if "-" not in p for n in range(100)}
    return marks, tuple("." + p for p in prefixes if "-" in p)


def can_match(needs: list[frozenset], marks: set, prefixes: tuple) -> bool:
    """Whether one alternative of a selector has everything it needs among a page's marks."""
    return any(all(t in marks or (t[0] == "." and t.startswith(prefixes)) for t in need) for need in needs)


def page_scripts(output: str) -> str:
    """The page's script tags without those of PAGE_SCRIPTS whose marks it does not hold."""
    classes = {c for m in CLASS_ATTR.finditer(output) for c in (m.group(1) or m.group(2) or "").split()}

    def holds(mark: str) -> bool:
        return re.search(rf"\s{mark}[\s=>]", output) is not None if mark.startswith("data-") else mark in classes

    def keep(m: re.Match) -> str:
        name = next((s for s in PAGE_SCRIPTS if m.group(1).endswith("/" + s) or m.group(1) == s), None)
        return m.group(0) if name is None or any(holds(k) for k in PAGE_SCRIPTS[name]) else ""

    return SCRIPT_TAG.sub(keep, output)


def page_styles(output: str, question: bool, marks: set, prefixes: tuple) -> str:
    """The links of the stylesheet parts replaced by the page type's bundle and the question
    sheets the page can use (in extra_css order), in the place of the first link and with
    its base."""
    m = CSS_LINK.search(output)
    if not m:
        return output
    output = CSS_LINK.sub("", output)
    links = [CSS_BUNDLES[question]] + [s for s, needs in _sheet_needs.items() if can_match(needs, marks, prefixes)]
    return output[:m.start()] + "".join(f'<link rel="stylesheet" href="{m.group(1)}{link}">\n' for link in links) + output[m.start():]


def css_bundle(css: str, marks: set, prefixes: tuple) -> str:
    """The stylesheet minified, with only the rules that can match on a page with these
    marks, in their order (inside @media and the other group rules too, which go when they
    are left empty; every other at-rule is kept)."""
    def walk(text: str) -> str:
        out = []
        for prelude, block in css_items(text):
            if block is None:
                out.append(prelude)
            elif _group(prelude):
                inner = walk(block)
                if inner:
                    out.append(f"{prelude}{{{inner}}}")
            elif prelude.startswith("@") or can_match(selector_needs(prelude), marks, prefixes):
                out.append(f"{prelude}{{{block}}}")
        return "".join(out)

    return walk(minify_css(css).strip()) + "\n"


def _site_path(config) -> str:
    from urllib.parse import urlsplit
    path = urlsplit(config.get("site_url") or "").path or "/"
    return path if path.endswith("/") else path + "/"


TAG_CHIP = re.compile(r'(<span class="md-tag">)([^<]+)(</span>)')
TAG_TOC = re.compile(r'(href="#tag:([^"]+)" class="md-nav__link">\s*<span class="md-ellipsis">\s*)([^<]+?)(\s*</span>)')


def _tag_names(output: str) -> str:
    """The tags page with the topics' Hebrew names, in its headings and its contents list
    (the anchors keep the tags as written), the lists as folds (_tag_grid) and the relation
    graph under them (above them, the lists began a screen and a half down a phone)."""
    output = TAG_CHIP.sub(lambda m: m.group(1) + html.escape(topic_name(html.unescape(m.group(2).strip()))) + m.group(3), output)
    output = TAG_TOC.sub(lambda m: m.group(1) + html.escape(topic_name(m.group(2))) + m.group(4), output)
    return _tag_grid(output)


TAG_SECTION = re.compile(r'(<h2 id="tag:([^"]+)">.*?<span class="md-tag">([^<]+)</span>.*?</h2>\s*)<ul>(.*?)</ul>', re.S)


def _tag_grid(output: str) -> str:
    """The lists of the tags page (session 34), each a fold with the anchor "tag:<tag>" that
    a link opens (reading-tools.js): first a short row of the level and difficulty tags
    with their counts (.tag-levels), then one list of the topics, the most questions first
    and ties by name (.tag-rows): the name, a thin bar in proportion to the count, the
    count. A fold opens its questions in place, in columns (ul.tag-list)."""
    found = []

    def section(m: re.Match) -> str:
        # by the name shown: the anchor of a level may differ from it ("ג'וניור" loses its apostrophe)
        found.append((html.unescape(m.group(3)).strip(), m.group(2), m.group(3), m.group(4).count("<li>"), m.group(4)))
        return "\0" if len(found) == 1 else ""

    output = TAG_SECTION.sub(section, output)
    if not found:
        return output

    def fold(tag_id, name, count, items, cls, bar=""):
        return (f'<details class="tag-section {cls}" id="tag:{tag_id}"><summary>{name}{bar}'
                f'<span class="tag-count" aria-label="{count} שאלות">{count}</span></summary>\n'
                f'<ul class="tag-list">{items}</ul></details>\n')

    chips = {**{LEVELS[k]: level_chip(k) for k in LEVELS}, **{DIFFICULTIES[k]: difficulty_chip(k) for k in DIFFICULTIES}}
    by_tag = {f[0]: f for f in found}
    levels = [fold(by_tag[t][1], chips[t].replace('class="chip ', 'class="tr-name chip '), by_tag[t][3], by_tag[t][4], "tag-level")
              for t in chips if t in by_tag]
    topics = sorted((f for f in found if f[0] not in chips), key=lambda f: (-f[3], f[2]))
    most = max((f[3] for f in topics), default=1)
    rows = [fold(f[1], f'<span class="tr-name">{f[2]}</span>', f[3], f[4], "tag-row",
                 f'<span class="tr-bar" aria-hidden="true"><i style="--p:{f[3] / most:.3f}"></i></span>') for f in topics]
    out = '<div class="tag-index">'
    if levels:
        out += f'<h2 class="tag-head" id="tag-levels">רמה וקושי</h2>\n<div class="tag-levels">{"".join(levels)}</div>\n'
    if rows:
        out += (f'<h2 class="tag-head" id="tag-topics">נושאים <span class="tag-head-note">{len(rows)} נושאים, לפי מספר השאלות</span></h2>\n'
                f'<div class="tag-rows">{"".join(rows)}</div>\n')
    graph = maps_tag_graph()                        # V10: the relation graph
    if graph:
        # the line that says which topic the graph chose sits over the lists it filters
        out = ('<p class="tg-status" hidden><span class="tg-status-text"></span> '
               '<button type="button" class="tg-reset">הצג את כל התגיות</button></p>\n') + out
        graph = '<h2 class="tag-head" id="tag-map">הקשרים בין הנושאים</h2>\n' + graph
    return output.replace("\0", out + "</div>\n" + graph, 1)



# Round V: the study-path metro map (paths page and home page) and the tag graph (tags
# page). Both layouts are computed here at build time, deterministically; maps.js only adds
# the solved marks, the tooltip and the highlight on hover / focus (16-maps.css).
MAPS_METRO = re.compile(r"<!--\s*metro-map(\s+compact)?\s*-->")
MAPS_COLOURS = 13     # line colour tokens --mm-1 .. --mm-13 in 16-maps.css (both schemes)


def maps_metro_layout(paths: list[dict]) -> dict:
    """Lay the study paths out as metro lines on a grid: {"cols", "rows", "lines": [{"path",
    "cells": [(col, row) per station], "badge": (col, row)}], "shared": {ids on two or more
    lines}}, a line's "n" being its index in paths. Column 0 is the right edge (RTL) and columns grow
    to the left, rows grow downwards. A component of lines that share questions is laid out
    from its longest line, horizontal; a line that crosses a placed line goes through the
    shared station on a 45-degree diagonal (one station either side of it) and then
    vertically, so it bends like a metro line. A line that would land on a placed station
    tries the other diagonal, then a straight vertical, else it stands apart (its shared
    station drawn again, still as an interchange). Components are packed in shelves."""
    ids_of = [[s["q"]["id"] for s in p["steps"]] for p in paths]
    count: dict[str, int] = {}
    for ids in ids_of:
        for i in set(ids):
            count[i] = count.get(i, 0) + 1
    shared = {i for i, n in count.items() if n > 1}

    def shape(ids, k, anchor, mode):
        """Cells of a line whose station k sits at anchor; mode h, d (diagonal to the
        reading direction), e (the other diagonal) or v (vertical)."""
        c0, r0 = anchor
        cells = []
        for j in range(len(ids)):
            t = j - k
            if mode == "h":
                cells.append((c0 + t, r0))
            else:
                step = 0 if mode == "v" else max(-1, min(1, t))
                cells.append((c0 + (step if mode == "d" else -step), r0 + t))
        return cells

    def badge_of(cells, mode):
        (c, r), (c2, r2) = cells[0], cells[1]
        return (c - (c2 - c), r - (r2 - r)) if mode == "h" else (c, r - 1)

    comps: list[list[int]] = []    # line indexes, union by shared stations, in path order
    for n, ids in enumerate(ids_of):
        joined = [c for c in comps if any(set(ids) & set(ids_of[m]) for m in c)]
        merged = sorted([n] + [m for c in joined for m in c])
        comps = [c for c in comps if c not in joined] + [merged]
    comps.sort(key=lambda c: c[0])

    placed = []    # (component lines, {id: cell}, occupied cells)
    for comp in comps:
        todo = sorted(comp, key=lambda m: (-len(ids_of[m]), m))
        root = todo.pop(0)
        cells = shape(ids_of[root], 0, (1, 0), "h")
        lines = {root: (cells, badge_of(cells, "h"), "h")}
        where = dict(zip(ids_of[root], cells))
        busy = set(cells) | {lines[root][1]}
        apart = []
        while todo:
            m = next((m for m in todo if set(ids_of[m]) & set(where)), todo[0])
            todo.remove(m)
            ids = ids_of[m]
            k = next((j for j, i in enumerate(ids) if i in where), None)
            fit = None
            if k is not None:
                host = next(h for h in lines if ids[k] in ids_of[h])
                modes = ("d", "e", "v") if lines[host][2] == "h" else ("h",)
                for mode in modes:
                    cs = shape(ids, k, where[ids[k]], mode)
                    bd = badge_of(cs, mode)
                    own = {c for j, c in enumerate(cs) if j != k}
                    if len(own | {bd}) == len(ids) and not (own | {bd}) & busy:
                        fit = (cs, bd, mode)
                        break
            if fit is None:
                apart.append(m)
                continue
            lines[m] = fit
            busy |= set(fit[0]) | {fit[1]}
            for i, c in zip(ids, fit[0]):
                where.setdefault(i, c)
        placed.append((lines, busy))
        for m in apart:      # a line that did not fit stands as a component of its own
            cs = shape(ids_of[m], 0, (1, 0), "h")
            placed.append(({m: (cs, badge_of(cs, "h"), "h")}, set(cs) | {badge_of(cs, "h")}))

    # packing: the largest component first, each at the first place (top row, then the
    # right) where its cells keep two free columns and one free row from every placed cell
    width = max(max(c for c, _ in busy) - min(c for c, _ in busy) + 1 for _, busy in placed)
    order = sorted(range(len(placed)), key=lambda b: (-len(placed[b][1]), min(placed[b][0])))
    taken: set = set()
    out_lines = []
    for b in order:
        lines, busy = placed[b]
        cmin, rmin = min(c for c, _ in busy), min(r for _, r in busy)
        cells = {(c - cmin, r - rmin) for c, r in busy}
        w = max(c for c, _ in cells) + 1
        dr = 0
        while True:
            dc = next((dc for dc in range(width - w + 1)
                       if not any((c + dc + i, r + dr + j) in taken for c, r in cells for i in (-2, -1, 0, 1, 2) for j in (-1, 0, 1))), None)
            if dc is not None:
                break
            dr += 1
        taken |= {(c + dc, r + dr) for c, r in cells}
        for m in sorted(lines):
            cs, bd, _ = lines[m]
            out_lines.append({"n": m, "cells": [(c - cmin + dc, r - rmin + dr) for c, r in cs],
                              "badge": (bd[0] - cmin + dc, bd[1] - rmin + dr)})
    rows = max(r for _, r in taken) + 1
    out_lines.sort(key=lambda ln: ln["n"])
    return {"cols": width, "rows": rows, "lines": out_lines, "shared": shared}


def maps_metro_rows(paths: list[dict]) -> dict:
    """The compact map of the home page (round 22.3): every line on a row of its own, its
    square at the right edge and its stations to the left, in the layout of
    maps_metro_layout. A question on two lines is drawn on both, as an interchange."""
    ids_of = [[s["q"]["id"] for s in p["steps"]] for p in paths]
    count: dict[str, int] = {}
    for ids in ids_of:
        for i in set(ids):
            count[i] = count.get(i, 0) + 1
    lines = [{"n": n, "cells": [(1 + j, n) for j in range(len(ids))], "badge": (0, n)} for n, ids in enumerate(ids_of)]
    return {"cols": 1 + max(len(ids) for ids in ids_of), "rows": len(ids_of), "lines": lines,
            "shared": {i for i, k in count.items() if k > 1}}


MAPS_ROW_PITCH = 58      # from one row of the compact map to the next (a name fits between)
MAPS_NAME_PX = 12.5      # the size of a line's name on the map (.mm-lname in 31-maps-ux.css)
MAPS_NAME_LEAD = 15      # from one line of a broken name to the next
MAPS_NAME_TOP = 34       # how far above the grid a name may stand (the map grows by it)
MAPS_NAME_SIDE = 60      # and how far past its sides


def maps_text_width(text: str, size: float = MAPS_NAME_PX) -> float:
    """An upper estimate of the width of a bold label in the site's font: the generator
    has no font metrics, so every letter counts as a wide one (measured on a built page
    with the fallback font, the paths' names are 15 to 25 percent narrower)."""
    em = 0.0
    for ch in text:
        if ch == " ":
            em += 0.3
        elif ch in "-‑.,:'\"()":
            em += 0.42
        elif ch.isupper() or ch in "mw":
            em += 0.76
        else:
            em += 0.6
    return em * size


def maps_metro_px(lay: dict, g: int, pad: int, gy: int | None = None) -> dict:
    """The layout of maps_metro_layout in pixels: {"width", "height", "lines": [{"n", "pts":
    [a station's centre per cell], "badge": the centre of the line's square}]}. gy: the
    distance between rows, when it is not g (the rows of maps_metro_rows leave room for a
    name between them)."""
    gy = gy or g

    def xy(cell):
        return pad + (lay["cols"] - 1 - cell[0]) * g, pad + cell[1] * gy

    return {"width": pad * 2 + (lay["cols"] - 1) * g, "height": pad * 2 + (lay["rows"] - 1) * gy,
            "lines": [{"n": ln["n"], "pts": [xy(c) for c in ln["cells"]], "badge": xy(ln["badge"])}
                      for ln in lay["lines"]]}


def _maps_cuts(a, b, box) -> bool:
    """Does the segment a-b pass through the box (x0, y0, x1, y1)?"""
    t0, t1 = 0.0, 1.0
    for p, d, lo, hi in ((a[0], b[0] - a[0], box[0], box[2]), (a[1], b[1] - a[1], box[1], box[3])):
        if d == 0:
            if p < lo or p > hi:
                return False
            continue
        ta, tb = sorted(((lo - p) / d, (hi - p) / d))
        t0, t1 = max(t0, ta), min(t1, tb)
        if t0 > t1:
            return False
    return True


def maps_metro_names(px: dict, titles: dict[int, str], r: int) -> dict:
    """Where each line's name is written, at the line's start: {n: {"rows": [(text, y)],
    "x", "anchor", "box": (x0, y0, x1, y1)}}. anchor "start": the rows end at x, their right
    edge (the text is right-to-left); "end": they begin at x, their left edge. The rule,
    per line in order, the first place that is free: a line that leaves its square sideways
    has its name above its first segment, flush with the square's outer edge, then slid
    outwards in steps, then the same below; a line that leaves it downwards has the name
    beside the square (to its left, then to its right), then above it. At every place the
    name is tried on one line, then broken in two at the space nearest its middle. Free
    means inside the map (or a little past its top or sides: the map grows) and clear of every station, every line and stub, every square and
    every name already placed (widths from maps_text_width). A line with no free place gets
    no name on the map (the legend has it)."""
    import math

    clear, half, sq, rise = 3, 7, 12, 26     # rise: from the square's centre to a name above it
    dots = [p for ln in px["lines"] for p in ln["pts"]]
    segs = [s for ln in px["lines"] for s in zip([ln["badge"]] + ln["pts"], ln["pts"])]
    squares = [ln["badge"] for ln in px["lines"]]
    placed: list[tuple] = []

    def free(box) -> bool:
        x0, y0, x1, y1 = box
        if x0 < -MAPS_NAME_SIDE or x1 > px["width"] + MAPS_NAME_SIDE or y0 < -MAPS_NAME_TOP or y1 > px["height"] - 2:
            return False
        if any(x0 < b[2] + 2 and b[0] - 2 < x1 and y0 < b[3] + 2 and b[1] - 2 < y1 for b in placed):
            return False
        for cx, cy in dots:
            if math.hypot(max(x0 - cx, 0, cx - x1), max(y0 - cy, 0, cy - y1)) < r + 4 + clear - 2:      # r + 4: an interchange with its ring
                return False
        for bx, by in squares:
            if x0 < bx + sq + clear and bx - sq - clear < x1 and y0 < by + sq + clear and by - sq - clear < y1:
                return False
        grown = (x0 - 3.5 - clear, y0 - 3.5 - clear, x1 + 3.5 + clear, y1 + 3.5 + clear)
        return not any(_maps_cuts(a, b, grown) for a, b in segs)

    def forms(title):
        yield [title]
        words = title.split(" ")
        if len(words) > 1:
            k = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
            yield [" ".join(words[:k]), " ".join(words[k:])]

    def places(ln):
        """(x of the name's fixed edge, the side the name grows to, where its rows stand)"""
        (bx, by), (x0, y0) = ln["badge"], ln["pts"][0]
        slides = range(0, px["width"], 9)
        if by == y0:
            out = 1 if bx > x0 else -1
            for where in ("above", "below"):
                for s in slides:
                    yield bx + out * (sq + s), -out, where
        else:
            yield bx - sq - 8, -1, "beside"
            yield bx + sq + 8, 1, "beside"
            for s in slides:
                yield bx + sq + s, -1, "above"

    names = {}
    for ln in px["lines"]:
        by = ln["badge"][1]
        for (x, grow, where), rows in ((p, f) for p in places(ln) for f in forms(titles[ln["n"]])):
            k = len(rows)
            first = {"above": by - rise - (k - 1) * MAPS_NAME_LEAD, "below": by + rise,
                     "beside": by - (k - 1) * MAPS_NAME_LEAD / 2}[where]
            ys = [first + i * MAPS_NAME_LEAD for i in range(k)]
            w = max(maps_text_width(t) for t in rows)
            box = (min(x, x + grow * w), ys[0] - half, max(x, x + grow * w), ys[-1] + half)
            if free(box):
                placed.append(box)
                names[ln["n"]] = {"rows": list(zip(rows, ys)), "x": x, "anchor": "start" if grow < 0 else "end", "box": box}
                break
    return names


def maps_metro(page_url: str, compact: bool = False) -> str:
    """The metro map of the study paths (V7): an SVG of coloured lines with a station per
    question (its number inside; a link to the question, named by its id and title), a
    square with the line's number at its start and the line's name by it (maps_metro_names),
    a ring at its end that fills when every station of the line is solved, and a legend of the lines (links to the path pages). compact: the featured paths only
    (the home page) on a tighter grid. The box scrolls sideways when the map is wider than
    it (maps.js shows a fade and a "the map goes on" button on the cut edge); the page
    itself does not. A station carries what its card shows (maps.js, .mm-card): the kind,
    level, difficulty and title; the names of those are on the box (data-names)."""
    import math

    chosen = [(n, p) for n, p in enumerate(_paths) if not compact or p["featured"]]
    if not chosen:
        return ""
    lay = maps_metro_rows([p for _, p in chosen]) if compact else maps_metro_layout([p for _, p in chosen])
    g, pad, r = (46, 26, 12) if compact else (54, 30, 13)
    px = maps_metro_px(lay, g, pad, MAPS_ROW_PITCH if compact else None)
    width, height = px["width"], px["height"]
    names = maps_metro_names(px, {k: p["title"] for k, (_, p) in enumerate(chosen)}, r)
    top = max([0] + [math.ceil(2 - nm["box"][1]) for nm in names.values()])       # the map grows for a name past its edge
    left = max([0] + [math.ceil(2 - nm["box"][0]) for nm in names.values()])
    right = max([0] + [math.ceil(nm["box"][2] + 2 - width) for nm in names.values()])

    tracks, stops, badges, legend, seen = [], [], [], [], set()
    for ln in px["lines"]:
        n, p = chosen[ln["n"]]
        colour = n % MAPS_COLOURS + 1
        pts = ln["pts"]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        tracks.append(f'<path class="mm-line mm-c{colour}" data-line="{n + 1}" d="{d}"/>')
        ex, ey = pts[-1]      # the terminus: a ring round the last station, filled when the line is done (maps.js)
        tracks.append(f'<circle class="mm-term mm-c{colour}" data-line="{n + 1}" '
                      f'data-ids="{" ".join(s["q"]["id"] for s in p["steps"])}" cx="{ex}" cy="{ey}" r="{r + 7}"/>')
        bx, by = ln["badge"]
        x0, y0 = pts[0]
        href = _href(p["src_uri"], page_url)
        nm = names.get(ln["n"])
        name = "".join(f'<text class="mm-lname mm-c{colour}{" is-end" if nm["anchor"] == "end" else ""}" '
                       f'x="{_n(nm["x"])}" y="{_n(y)}" direction="rtl">{html.escape(t)}</text>'
                       for t, y in nm["rows"]) if nm else ""
        badges.append(f'<path class="mm-stub mm-c{colour}" data-line="{n + 1}" d="M{bx},{by} L{x0},{y0}"/>'
                      f'<a class="mm-badge" href="{href}" tabindex="-1" aria-hidden="true" data-line="{n + 1}">'
                      f'<rect class="mm-c{colour}" x="{bx - 12}" y="{by - 12}" width="24" height="24" rx="6"/>'
                      f'<text x="{bx}" y="{by}">{n + 1}</text>{name}</a>')
        for (x, y), s in zip(pts, p["steps"]):
            q = s["q"]
            key = (q["id"], x, y)
            if key in seen:          # an interchange is drawn once, by its first line
                continue
            seen.add(key)
            inter = q["id"] in lay["shared"]
            label = f'שאלה {int(q["id"])} : {q["title"]}'   # with the number it shows (axe)
            lines_of = " ".join(str(m + 1) for m, o in chosen if q["id"] in [t["q"]["id"] for t in o["steps"]])
            stops.append(f'<a class="mm-st{" is-x" if inter else ""}" href="{_href(q["src_uri"], page_url)}" '
                         f'data-id="{q["id"]}" data-lines="{lines_of}" data-kind="{q["kind"]}" data-level="{q["level"]}" '
                         f'data-diff="{q["difficulty"]}" data-title="{html.escape(str(q["title"]))}" '
                         f'aria-label="{html.escape(label)}">'
                         f'<circle class="mm-dot mm-c{colour}" cx="{x}" cy="{y}" r="{r + 2 if inter else r}"/>'
                         f'<text x="{x}" y="{y}">{int(q["id"])}</text></a>')
        ids = " ".join(s["q"]["id"] for s in p["steps"])
        legend.append(f'<li><a class="mm-key" href="{href}" data-line="{n + 1}">'
                      f'<span class="mm-num mm-c{colour}" aria-hidden="true">{n + 1}</span>'
                      f'<span class="mm-name">{html.escape(p["title"])}</span>'
                      f'<span class="mm-count" data-ids="{ids}">{len(ids.split())} שאלות</span></a></li>')
    label = "מפת מסלולי הלימוד" + (" המומלצים" if compact else "")
    svg = (f'<svg class="mm-svg" viewBox="{-left} {-top} {left + width + right} {height + top}" width="{left + width + right}" height="{height + top}" '
           f'role="group" aria-label="{label}">' + "".join(tracks + badges + stops) + "</svg>")
    words = html.escape(json.dumps({"level": LEVELS, "diff": DIFFICULTIES, "kind": KINDS}, ensure_ascii=False))
    return (f'<div class="metro{" metro-compact" if compact else ""}" data-search-exclude data-names="{words}">'
            f'<div class="mm-view"><div class="mm-scroll" style="--mm-w:{left + width + right}px;--mm-h:{height + top}px">{svg}</div>'
            '<span class="mm-fade mm-fade-start" aria-hidden="true" hidden></span>'
            '<span class="mm-fade mm-fade-end" aria-hidden="true" hidden></span>'
            '<button type="button" class="mm-more" hidden>המפה ממשיכה'
            '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M7.5 2.5 4 6l3.5 3.5"/></svg></button></div>'
            f'<div class="mm-card" id="mm-card{"-compact" if compact else ""}" role="tooltip" hidden></div>'
            f'<ol class="mm-legend" aria-label="קווי המפה">{"".join(legend)}</ol></div>')


def maps_tag_layout(nodes: dict[str, int], edges: dict[tuple, int], w: int, h: int, seed: int = 7) -> dict:
    """A force layout of the tag graph in a w by h box (Fruchterman-Reingold with a fixed
    seed, then a pass that pulls apart the circles and their labels): {tag: (x, y, radius)}."""
    import math
    import random

    rnd = random.Random(seed)
    tags = sorted(nodes)
    rad = {t: 9 + 3.2 * math.sqrt(nodes[t]) for t in tags}
    label = {t: max(2 * rad[t], 7.2 * len(topic_name(t)) + 6) for t in tags}
    pos = {t: [w / 2 + (rnd.random() - 0.5) * w * 0.8, h / 2 + (rnd.random() - 0.5) * h * 0.8] for t in tags}
    k = math.sqrt(w * h / max(1, len(tags))) * 0.8
    heavy = max(edges.values(), default=1)
    steps = 420
    for it in range(steps):
        temp = (w / 8) * (1 - it / steps) + 0.5
        disp = {t: [0.0, 0.0] for t in tags}
        for i, a in enumerate(tags):
            for b in tags[i + 1:]:
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                dist = math.hypot(dx, dy) or 0.01
                f = k * k / dist
                disp[a][0] += dx / dist * f; disp[a][1] += dy / dist * f
                disp[b][0] -= dx / dist * f; disp[b][1] -= dy / dist * f
        for (a, b), wt in edges.items():
            dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
            dist = math.hypot(dx, dy) or 0.01
            f = dist * dist / k * (0.6 + 0.8 * wt / heavy)
            disp[a][0] -= dx / dist * f; disp[a][1] -= dy / dist * f
            disp[b][0] += dx / dist * f; disp[b][1] += dy / dist * f
        for t in tags:      # a weak pull to the centre keeps the lone tags in the box
            disp[t][0] += (w / 2 - pos[t][0]) * 0.012 * k
            disp[t][1] += (h / 2 - pos[t][1]) * 0.012 * k
            dx, dy = disp[t]
            dist = math.hypot(dx, dy) or 0.01
            pos[t][0] += dx / dist * min(dist, temp)
            pos[t][1] += dy / dist * min(dist, temp)
            pos[t][0] = min(w - label[t] / 2 - 4, max(label[t] / 2 + 4, pos[t][0]))
            pos[t][1] = min(h - rad[t] - 22, max(rad[t] + 4, pos[t][1]))

    def box(t):      # the circle and the name under it
        x, y = pos[t]
        return x - label[t] / 2 - 3, y - rad[t] - 3, x + label[t] / 2 + 3, y + rad[t] + 19

    for _ in range(300):
        moved = False
        for i, a in enumerate(tags):
            for b in tags[i + 1:]:
                ax0, ay0, ax1, ay1 = box(a)
                bx0, by0, bx1, by1 = box(b)
                ox, oy = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
                if ox <= 0 or oy <= 0:
                    continue
                moved = True
                if ox < oy:
                    s = 1 if pos[a][0] >= pos[b][0] else -1
                    pos[a][0] += s * ox / 2; pos[b][0] -= s * ox / 2
                else:
                    s = 1 if pos[a][1] >= pos[b][1] else -1
                    pos[a][1] += s * oy / 2; pos[b][1] -= s * oy / 2
        for t in tags:
            pos[t][0] = min(w - label[t] / 2 - 4, max(label[t] / 2 + 4, pos[t][0]))
            pos[t][1] = min(h - rad[t] - 22, max(rad[t] + 4, pos[t][1]))
        if not moved:
            break
    return {t: (round(pos[t][0], 1), round(pos[t][1], 1), round(rad[t], 1)) for t in tags}


def maps_tag_graph() -> str:
    """The relation graph of the topics (V10): a circle per topic sized by its number of
    questions (the number inside, the Hebrew name under it), and a line between two topics
    that share questions, wider for more. Only the links of two or more shared questions
    are kept, and a topic left without one keeps its strongest; python and systemverilog
    (on almost every question) stay out. Each circle links to its list below; maps.js
    turns the click into a filter of that list. Two layouts, wide and narrow; the CSS shows
    the one that fits the column."""
    nodes: dict[str, int] = {}
    pairs: dict[tuple, int] = {}
    for q in _questions.values():
        ts = sorted(set(q["tags"]) - GENERIC_TAGS)
        for t in ts:
            nodes[t] = nodes.get(t, 0) + 1
        for i, a in enumerate(ts):
            for b in ts[i + 1:]:
                pairs[(a, b)] = pairs.get((a, b), 0) + 1
    if len(nodes) < 2:
        return ""
    edges = {e: n for e, n in pairs.items() if n >= 2}
    for t in sorted(nodes):
        if not any(t in e for e in edges):
            best = min(((-n, e) for e, n in pairs.items() if t in e), default=None)
            if best:
                edges[best[1]] = -best[0]
    nb = {t: sorted({b if a == t else a for a, b in edges if t in (a, b)}) for t in nodes}

    def one(w, h, cls):
        pos = maps_tag_layout(nodes, edges, w, h)
        lines = [f'<line class="tg-edge" data-a="{a}" data-b="{b}" x1="{pos[a][0]}" y1="{pos[a][1]}" '
                 f'x2="{pos[b][0]}" y2="{pos[b][1]}" stroke-width="{min(8, 1 + 0.9 * (n - 1)):.1f}"/>'
                 for (a, b), n in sorted(edges.items())]
        dots = []
        for t in sorted(nodes, key=lambda t: (-nodes[t], t)):
            x, y, r = pos[t]
            name = html.escape(topic_name(t))
            dots.append(f'<a class="tg-node" href="#tag:{t}" data-tag="{t}" data-nb="{" ".join(nb[t])}" '
                        '>'      # named by its texts, the name and the count (axe: no label that differs)
                        f'<circle cx="{x}" cy="{y}" r="{r}"/>'
                        f'<text class="tg-name" x="{x}" y="{y + r + 13}" direction="rtl">{name}</text>'
                        f'<text class="tg-n" x="{x}" y="{y}">{nodes[t]}</text></a>')
        return (f'<svg class="tg-svg {cls}" viewBox="0 0 {w} {h}" role="group" aria-label="קשרים בין התגיות">'
                + "".join(lines + dots) + "</svg>")

    return ('<div class="tag-graph" data-search-exclude>'
            + one(920, 560, "tg-wide") + one(360, 760, "tg-narrow")
            + '<p class="tg-help">כל עיגול הוא נושא, וגודלו לפי מספר השאלות. קו מחבר שני נושאים שיש להם שאלות משותפות, ועובי הקו לפי מספרן. '
              'לחיצה על נושא מסננת את רשימת הנושאים שלמעלה.</p></div>\n')


TRAP_RUN = re.compile(r'(?:<details class="trap">.*?</details>\s*)+', re.S)
TRAP_PREFIX = "<summary>מלכודת\u00a0: "


def _trap_group(m: re.Match) -> str:
    """A run of trap blocks as one group (W337): a title with the count, then the traps,
    each still folding on its own, without the "מלכודת :" prefix the title now carries."""
    run = m.group(0)
    count = run.count('<details class="trap">')
    title = "מלכודת נפוצה" if count == 1 else f"מלכודות נפוצות ({count})"
    return (f'<div class="trap-group" role="group" aria-label="{title}">'
            f'<p class="trap-group-title">{title}</p>\n'
            f'{run.replace(TRAP_PREFIX, "<summary>").rstrip()}</div>\n')


TOC_COLON = re.compile(r'(<span class="md-ellipsis">[^<]*?[\u05d0-\u05ea\)]) :')

# A short LTR span of a page's prose (a tuple, a short formula: "(3, 1)") never breaks across
# lines, where its parts would read in the wrong order: it gets the class ltr-nw (nowrap in
# 01-base.css, but in a table cell), as ltr() does in the boxes (core.js, 24 characters).
LTR_SPAN = re.compile(r'<span dir="ltr">((?:(?!</?span)[^\n])*?)</span>')
LTR_KEEP = 24


def ltr_keep(output: str) -> str:
    def keep(m: re.Match) -> str:
        plain = html.unescape(re.sub(r"<[^>]*>", "", m.group(1)))
        if " " not in plain.strip() or len(plain) > LTR_KEEP:
            return m.group(0)
        return f'<span dir="ltr" class="ltr-nw">{m.group(1)}</span>'
    return LTR_SPAN.sub(keep, output)


# A quantity with a Latin unit in a Hebrew line ("100 MHz"): the browser takes the number to
# the right-to-left run and the unit to a left-to-right one, so the line showed "MHz 100". An
# LRM (U+200E) before the number makes them one left-to-right run, in the page and in the
# search results, and the space between them does not break. A count of things ("16 tags")
# stays as it is: read from the right, the number comes first there as it should.
UNITS = "GT/s|Gb/s|GB/s|MB/s|Mb/s|KB/s|Gbps|Mbps|GHz|MHz|KHz|kHz|Hz|fs|ps|ns|us|\u00b5s|\u03bcs|ms|KiB|MiB|GiB|KB|kB|MB|GB|TB|mV|mW|mA|pF"
QUANTITY = re.compile(rf"(?<![\w.,/\u200e])(\d[\d.,]*)[ \u00a0]({UNITS})(?![\w/])")
QUANTITY_SKIP = re.compile(r"(<(code|pre|script|style|svg|textarea|title)\b.*?</\2>|<[^>]+>)", re.S)


def ltr_quantities(output: str) -> str:
    parts = QUANTITY_SKIP.split(output)          # text, tag or skipped block, its name, text, ...
    parts[::3] = [QUANTITY.sub("\u200e\\1\u00a0\\2", t) for t in parts[::3]]
    return "".join(p for i, p in enumerate(parts) if i % 3 != 2)


def on_page_content(output, page, config, files, **kwargs):
    return ltr_quantities(output)


def toc_colons(output: str) -> str:
    """The table of contents writes a heading's text with its whitespace collapsed, so the
    U+00A0 before a colon ("סעיף ד – ההתפלגות כולה : ...") becomes a plain space there and the
    colon can wrap to the start of a line in the sidebar; put it back."""
    return TOC_COLON.sub(lambda m: m.group(1) + "\u00a0:", output)


LINE_LINK = '<a href="#__codelineno-'


def line_links(output: str) -> str:
    """`anchor_linenums` makes every line number of a code block a link to its line, and so
    a tab stop: 48 more stops on 0033, 101 on 0023, each 16 by 18 px. The links stay (a click
    still gives the line's address, and the boxes find the lines by their anchors, core.js)
    but leave the tab order."""
    return output.replace(LINE_LINK, '<a tabindex="-1" href="#__codelineno-')


PART_ROW = ('<nav class="part-nav" aria-label="סעיפי השאלה" data-search-exclude><span class="pn-chips"></span>'
            '<span class="pn-sol"></span><span class="pn-progress"><i></i></span></nav>')
HAS_PART_ROW = " qh-parts"      # on the header card of a page with the row (33-steady-load.css)
PART_H3 = re.compile(r'<h3 id="([^"]+)"[^>]*>(סעיף\s+[א-ת].*?)</h3>', re.S)
HEADERLINK = re.compile(r'<a class="headerlink".*?</a>', re.S)
TAG = re.compile(r"<[^>]+>")


def _part_row(q: dict) -> str:
    """The sticky row of part chips, for a question of two parts or more: an empty row in
    the page's markdown, under the header card and the path strip; part_row fills it in the
    built page. reading-tools.js built the row after the page had loaded, and everything
    under it jumped down by its height (67 px, session 35); now the script only wires it."""
    return PART_ROW + "\n\n" if q.get("parts", 0) >= 2 else ""


def part_row(output: str) -> str:
    """Fills the part row of _part_row with a chip per part heading ("סעיף א", the whole
    heading as its tooltip), as reading-tools.js wrote them; a page whose built headings do
    not give two parts loses the row (and its header card the class that tells of it), and
    the script makes its own."""
    if PART_ROW not in output:
        return output
    chips = []
    for m in PART_H3.finditer(output):
        text = html.unescape(TAG.sub("", HEADERLINK.sub("", m.group(2)))).replace("¶", "")
        text = " ".join(text.split())
        chips.append(f'<a href="#{m.group(1)}" class="part-nav__chip" title="{html.escape(text)}">'
                     f'{html.escape(text.split("–")[0].strip())}</a>')
    if len(chips) < 2:
        return output.replace(PART_ROW, "").replace(HAS_PART_ROW + '">', '">', 1)
    return output.replace(PART_ROW, PART_ROW.replace('<span class="pn-chips"></span>', f'<span class="pn-chips">{"".join(chips)}</span>'))


NAV_SECTION = re.compile(r'(<li class="md-nav__item md-nav__item--active md-nav__item--section[^"]*">.*?<nav class="md-nav)'
                         r'(" data-md-level="1"[^>]*>.*?)<ul class="md-nav__list"', re.S)


def nav_fold(output: str, page) -> str:
    """The side navigation lists every question of the page's level (69 for junior) and
    layout.js folded the list to the page's own question after the load: the column jumped,
    and with it the page's layout-shift score (0.11 on 0033 at 1440 px). The built page now
    has the list folded and its button, as foldLevel made them; the script wires the button
    and opens the list for a reader who left it open. Both show on a computer only
    (14-layout.css), so the drawer of a phone is not changed."""
    section = page.parent
    # the section's own index page is its heading's link, not an item of the list
    n = sum(1 for c in section.children if not (c.is_page and c.is_index)) if section is not None else 0
    if n < 2:
        return output
    paths = page.file.src_uri.startswith("paths/")
    button = ('<button type="button" class="nav-fold" aria-controls="dvq-level-list" aria-expanded="false" '
              f'title="{"לפרוס את כל המסלולים" if paths else "לפרוס את כל השאלות של המשרה"}">'
              f'<span class="nav-fold__text">{"כל המסלולים" if paths else "כל השאלות במשרה"}</span> '
              f'<span class="nav-fold__n">{n}</span><span class="nav-fold__arrow" aria-hidden="true"></span></button>')
    return NAV_SECTION.sub(lambda m: f'{m.group(1)} is-folded{m.group(2)}{button}<ul class="md-nav__list" id="dvq-level-list"', output, count=1)


DESC_MAX = 155   # characters of a page's description: what a search result shows
META_DESC = re.compile(r'(<meta (?:name="description"|property="(?:og|twitter):description") content=")[^"]*(")')


def _description(sections: list) -> str:
    """A question page's description for search engines and link previews: its statement
    as plain text (math in plain symbols, search_text.py, kept in its LTR isolates), up to
    DESC_MAX: whole sentences when they fill most of it, else cut at a word with "…"."""
    text = next((t for _, title, t in sections if title == STATEMENT), "")
    plain = html.unescape(re.sub(r"<[^>]+>", " ", text)).replace("‏", "").replace("‎", "")
    plain = re.sub(r"[ \t\r\n]+", " ", plain).strip()          # NBSP before a colon stays
    plain = re.sub(r" ([,.;?!)])", r"\1", plain).replace("( ", "(")
    if len(plain) <= DESC_MAX:
        return plain
    ends = [m.end() for m in re.finditer(r"[.?!](?= )", plain[: DESC_MAX + 1])]
    if ends and ends[-1] >= DESC_MAX * 0.6:
        return plain[: ends[-1]]
    cut = plain[: DESC_MAX - 1]
    cut = cut[: cut.rfind(" ")] if " " in cut else cut
    if cut.count("⁦") > cut.count("⁩"):               # never cut inside a math isolate
        cut = cut[: cut.rfind("⁦")]
    return cut.rstrip("  ,;:–-") + "…"


def page_description(output: str, desc: str) -> str:
    """The page's own description in the description, og:description and
    twitter:description meta tags (the theme and the social plugin write the site's)."""
    if not desc:
        return output
    return META_DESC.sub(lambda m: m.group(1) + html.escape(desc, quote=True) + m.group(2), output)


def json_ld(output: str, q: dict, page, config) -> str:
    """Structured data for search engines on a question page: a LearningResource (title,
    description, level, topics, Hebrew, dates) and its breadcrumb (home, level, question)."""
    site = config["site_url"] or ""
    url = page.canonical_url or page.abs_url
    desc = (META_DESC.search(output) or [None, ""])[0]
    desc = html.unescape(re.search(r'content="([^"]*)"', desc).group(1)) if desc else ""
    level_url = posixpath.join(site, QUESTIONS_DIR, q["level"], "")
    resource = {
        "@type": "LearningResource",
        "@id": url + "#question",
        "name": str(q["title"]),
        "headline": f'{q["id"]} · {q["title"]}',
        "description": desc,
        "url": url,
        "inLanguage": "he",
        "learningResourceType": "שאלת ראיון עבודה",
        "educationalLevel": LEVELS[q["level"]],
        "keywords": ", ".join([KINDS[q["kind"]], DIFFICULTIES[q["difficulty"]], *[topic_name(t) for t in q["tags"]]]),
        "isAccessibleForFree": True,
        "isPartOf": {"@type": "WebSite", "name": config["site_name"], "url": site},
    }
    added = _added_date(q)
    if added:
        resource["datePublished"] = added.isoformat()
    if page.update_date:
        resource["dateModified"] = page.update_date
    crumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": item}
            for i, (name, item) in enumerate([("ראשי", site), (LEVELS[q["level"]], level_url), (str(q["title"]), url)], 1)
        ],
    }
    data = json.dumps({"@context": "https://schema.org", "@graph": [resource, crumbs]}, ensure_ascii=False,
                      separators=(",", ":")).replace("</", "<\\/")
    at = output.find("</head>")
    tag = f'<script type="application/ld+json">{data}</script>\n'
    return output[:at] + tag + output[at:] if at >= 0 else output


SEARCH_LABEL = re.compile(r'<label class="md-header__button md-icon" for="__search">\s*(<svg.*?</svg>)\s*</label>', re.S)


def header_search(output: str) -> str:
    """One search in the site's header. The theme's own field and magnifier stood beside a
    "#" button for the quick jump, and nothing told the two apart. One button now opens the
    quick jump (quick-jump.js), a field with its words on a computer and the magnifier on a
    phone; the quick jump's last row sends the words to the theme's search over the whole
    text, which shows only while it is open (34-room.css). The link to the repository loses
    the theme's component, which fetched its stars and forks ("0", "0") from GitHub."""
    output, n = SEARCH_LABEL.subn(lambda m: (
        '<button type="button" class="md-header__button qj-btn" aria-haspopup="dialog" aria-keyshortcuts="Control+K /">'
        f'{m.group(1)}<span class="qj-btn-text">חיפוש שאלה או נושא</span><kbd aria-hidden="true">/</kbd></button>'), output, count=1)
    if not n:
        raise PluginError("header_search: the theme's search button was not found in the header")
    return output.replace(' class="md-source" data-md-component="source"', ' class="md-source"')


def on_post_page(output, page, config, **kwargs):
    output = header_search(nav_fold(line_links(toc_colons(output)), page))
    if page.file.src_uri == "tags.md":
        output = _tag_names(output)
    if "home-band" in output:
        output = home_band(output)
    if page.file.src_uri in _questions:
        output = TRAP_RUN.sub(_trap_group, output)
        try:
            _statements[page.url] = statement_sections(output)
        except Exception as e:                       # name the page, not only the TeX
            raise RuntimeError(f"{page.file.src_uri}: the search text of the statement failed: {e!r}") from e
        output = qp_parts(video_links(part_row(ltr_keep(output)), _questions[page.file.src_uri]))
        output = fig_numbers(box_teaser(solution_summaries(output)))
        output = page_description(output, _description(_statements[page.url]))
        output = json_ld(output, _questions[page.file.src_uri], page, config)
    elif page.file.src_uri.endswith("/index.md") and page.file.src_uri.split("/")[-2] in LEVEL_DESC:
        level = page.file.src_uri.split("/")[-2]
        output = page_description(output, f"שאלות ראיון ב־Design Verification ברמת {LEVELS[level]} : {LEVEL_DESC[level]}")
    scripts = wavedrom_scripts(output, page.url) + explorer_scripts(output, page.url)
    if scripts:
        at = output.rfind("</body>")
        output = output[:at] + scripts + output[at:] if at >= 0 else output + scripts
    output = page_scripts(output)
    site = Path(config["site_dir"])
    marks, prefixes = page_marks(output, site / page.file.dest_uri, site, _site_path(config))
    return page_styles(output, page.file.src_uri in _questions, marks, prefixes)


QP_PART = re.compile(r'<h3 id="([^"]+)">(סעיף\s+([א-ת]))')
QP_END = re.compile(r'<h[23][\s>]')
QP_TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)\b(?:[^>"\']|"[^"]*"|\'[^\']*\')*?(/?)>')
QP_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def _qp_balanced(chunk: str) -> bool:
    """True when every element opened in chunk is closed in it (and none closed that was not
    opened), so the chunk can be wrapped in one element."""
    depth = 0
    for m in QP_TAG.finditer(chunk):
        if m.group(2).lower() in QP_VOID or m.group(3):
            continue
        depth += -1 if m.group(1) else 1
        if depth < 0:
            return False
    return depth == 0


def qp_parts(output: str) -> str:
    """The parts timeline (V12): on a question page with two or more parts ("### סעיף א –
    ..."), each part heading gets class qp-part and its letter in data-part (18-question.css
    draws it in a circle), and the parts, from the first heading to the heading that ends the
    last part, go into one <div class="qp-parts">, along whose start edge the stylesheet draws
    the line that question-page.js fills while reading. Done in the built page, so the circles
    and the line are there before any script runs; a page whose parts do not sit at one level
    of the article is left as it is."""
    parts = list(QP_PART.finditer(output))
    if len(parts) < 2:
        return output
    end = QP_END.search(output, parts[-1].end())
    if not end:
        return output
    start = parts[0].start()
    if not _qp_balanced(output[start:end.start()]):
        return output
    chunk = QP_PART.sub(lambda m: f'<h3 id="{m.group(1)}" class="qp-part" data-part="{m.group(3)}">{m.group(2)}',
                        output[start:end.start()])
    return (output[:start] + f'<div class="qp-parts" style="--qp-n: {len(parts)}">\n' + chunk
            + '</div>\n' + output[end.start():])


def _search_variants(raw_tokens: set[str], words: list[str], known: set[str]) -> set[str]:
    """Clean words that differ from the raw index tokens, and Hebrew words without their
    prefix letters: one letter always (when 3+ letters remain), two or three letters only
    when the rest is a word that appears somewhere on the site."""
    out = set()
    for w in words:
        out.add(w.lower())
        if not ("\u05d0" <= w[0] <= "\u05ea"):
            continue
        for k in (1, 2, 3):
            if len(w) - k < 3 or w[k - 1] not in PREFIX_LETTERS:
                break
            rest = w[k:]
            if k == 1 or rest in known:
                out.add(rest)
    return out - raw_tokens


def _search_question(doc: dict, q: dict) -> None:
    """A question page in the search results (E33): the id before the title (so "0021"
    ranks it first), the kind beside the level and difficulty in its tags (the results
    show them as chips under the title, with the topics by their Hebrew names), and the id
    as written and without its zeros ("0021 21") in its own field."""
    doc["title"] = f'{q["id"]} · {q["title"]}'
    doc["tags"] = [LEVELS[q["level"]], DIFFICULTIES[q["difficulty"]], KINDS[q["kind"]],
                   *[topic_name(t) for t in doc.get("tags", []) if t not in (LEVELS[q["level"]], DIFFICULTIES[q["difficulty"]])]]
    doc[ID_FIELD] = f'{q["id"]} {int(q["id"])}'
    doc[SEARCH_FIELD] = " ".join(filter(None, [doc.get(SEARCH_FIELD, ""), search_words(q)]))


def _question_docs(docs: list[dict], pages: dict) -> list[dict]:
    """The search finds the questions themselves (Y396): one document per question page,
    its text the statement, and one per part ("סעיף א ...") with the part's own statement.
    Hints, solutions, code, traps and follow-ups, and every page that is not a question
    (home, paths, catalog, tags, what's new), are left out; the math reads in plain symbols
    (search_text.py)."""
    out = []
    for doc in docs:
        if "#" in doc["location"] or doc["location"] not in pages:
            continue
        sections = _statements.get(doc["location"], [])
        doc["text"] = next((text for _, title, text in sections if title == STATEMENT), "")
        out.append(doc)
        out += [{"location": f'{doc["location"]}#{anchor}', "title": title, "text": text}
                for anchor, title, text in sections if title != STATEMENT]
    return out


def _math_tex(body: str) -> tuple[str, bool]:
    """The TeX of an arithmatex element and whether it is display math: \\( ... \\) or \\[ ... \\]."""
    body = html.unescape(body).strip()
    if body[:2] in ("\\(", "\\[") and body[-2:] in ("\\)", "\\]"):
        return body[2:-2].strip(), body[:2] == "\\["
    raise PluginError(f"an arithmatex element without \\( \\) or \\[ \\]: {body[:80]!r}")


def render_math(items: list[tuple[str, bool]]) -> tuple[list[str], str]:
    """The CHTML of every formula and the stylesheet of their characters, from one run of
    tools/build/mathjax/render.js; a TeX error stops the build with the formula."""
    if not items:
        return [], ""
    try:
        run = subprocess.run(["node", str(MATH_RENDER)], input=json.dumps(items), capture_output=True,
                             text=True, encoding="utf-8", check=False)
    except FileNotFoundError as e:
        raise PluginError("the math is rendered at build time with Node (tools/build/mathjax/render.js): node is not installed") from e
    if run.returncode:
        raise PluginError(f"tools/build/mathjax/render.js failed: {run.stderr.strip()[-600:]}")
    out = json.loads(run.stdout)
    if out["errors"]:
        bad = "; ".join(f"{items[int(i)][0][:60]!r}: {msg}" for i, msg in list(out["errors"].items())[:5])
        raise PluginError(f"{len(out['errors'])} formulas have a TeX error: {bad}")
    return out["html"], out["css"]


def write_math(site: Path, site_path: str) -> None:
    """Every formula of the built pages rendered (render_math) and put in place of its TeX,
    and the math stylesheet linked at the end of the head of the pages that have math."""
    pages = {}
    for page in site.rglob("*.html"):
        output = page.read_text(encoding="utf-8")
        if any(f'{bundle}">' in output for bundle in CSS_BUNDLES.values()) and 'class="arithmatex"' in output:
            pages[page] = output
    items: dict[tuple[str, bool], int] = {}
    for output in pages.values():
        for m in MATH_SPAN.finditer(output):
            items.setdefault(_math_tex(m.group(2)), len(items))
    rendered, css = render_math(list(items))
    (site / MATH_CSS).write_text("/* The stylesheet of the math, written by MathJax at build time "
                                 "(hooks/questions.py, tools/build/mathjax/render.js). */\n" + minify_css(css), encoding="utf-8")
    for page, output in pages.items():
        output = MATH_SPAN.sub(lambda m: f'<{m.group(1)} class="arithmatex">{rendered[items[_math_tex(m.group(2))]]}</{m.group(1)}>', output)
        href = site_path + MATH_CSS if page.name == "404.html" else posixpath.relpath(site / MATH_CSS, page.parent)
        at = output.find("</head>")
        output = output[:at] + f'<link rel="stylesheet" href="{href}">\n' + output[at:]
        page.write_text(output, encoding="utf-8")


def write_bundles(site: Path, docs: Path, site_path: str) -> None:
    """The two bundles of the shared parts, each with the rules that can match on a built page
    of its type (the pages link them already), and the question sheets minified in place."""
    marks: dict[bool, set] = {True: set(), False: set()}
    prefixes: dict[bool, set] = {True: set(), False: set()}
    for page in site.rglob("*.html"):
        output = page.read_text(encoding="utf-8")
        for question, bundle in CSS_BUNDLES.items():
            if f'{bundle}">' in output:
                m, p = page_marks(output, page, site, site_path)
                marks[question] |= m
                prefixes[question] |= set(p)
    shared = "".join((docs / part).read_text(encoding="utf-8") + "\n" for part in _css_parts if part not in _sheet_needs)
    for question, bundle in CSS_BUNDLES.items():
        kind = "question pages" if question else "pages that are not a question"
        (site / bundle).write_text(f"/* The site's styles for the {kind}: the rules of the parts of docs/stylesheets/ "
                                   "that can match there, in order, minified at build time (hooks/questions.py); "
                                   "edit the parts, never this file. */\n"
                                   + css_bundle(shared, marks[question], tuple(prefixes[question])), encoding="utf-8")
    for sheet in _sheet_needs:
        (site / sheet).write_text(minify_css((docs / sheet).read_text(encoding="utf-8")), encoding="utf-8")


def minify_scripts(site: Path) -> None:
    """Minify the site's own scripts in place with esbuild (see ESBUILD)."""
    root = site / "javascripts"
    files = sorted(str(f.relative_to(root)) for f in root.rglob("*.js")
                   if "vendor" not in f.relative_to(root).parts and not f.name.endswith(".min.js"))
    if not files:
        return
    if not ESBUILD.exists():
        if os.environ.get("CI"):
            raise PluginError("esbuild is missing: run npm ci --prefix tools/build/mathjax")
        print("questions hook: esbuild is not installed (npm ci --prefix tools/build/mathjax);"
              " the scripts are not minified", file=sys.stderr)
        return
    run = subprocess.run([str(ESBUILD), *files, f"--outdir={root}", "--allow-overwrite", "--minify-whitespace",
                          "--charset=utf8", "--legal-comments=none", "--log-level=error"],
                         cwd=root, capture_output=True, text=True, encoding="utf-8", check=False)
    if run.returncode:
        raise PluginError(f"esbuild failed on the site's scripts: {run.stderr.strip()[-600:]}")


# Files of docs/ that are pages to a reader but not to MkDocs, so its sitemap leaves them out:
# the question map (11.5), a standalone page that tools/build/graph.py writes.
SITEMAP_EXTRA = ["graph.html"]


def sitemap_extra(site: Path, site_url: str, lastmod: str) -> None:
    """Add SITEMAP_EXTRA to sitemap.xml and its .gz copy (once)."""
    path = site / "sitemap.xml"
    if not path.exists() or not site_url:
        return
    xml = path.read_text(encoding="utf-8")
    rows = "".join(f"    <url>\n         <loc>{site_url.rstrip('/')}/{name}</loc>\n         <lastmod>{lastmod}</lastmod>\n    </url>\n"
                   for name in SITEMAP_EXTRA if (site / name).exists() and f"/{name}</loc>" not in xml)
    if not rows:
        return
    xml = xml.replace("</urlset>", rows + "</urlset>", 1)
    path.write_text(xml, encoding="utf-8")
    (site / "sitemap.xml.gz").write_bytes(gzip.compress(xml.encode("utf-8"), mtime=0))


# Pages that moved: the old address gets a small page that sends the reader on (0026 was
# three people and a motorcycle until 2026-12-17).
REDIRECTS = {"questions/junior/0026-three-people-one-motorcycle/": "questions/junior/0026-four-friends-one-bicycle/"}


def write_redirects(site: Path) -> None:
    for old, new in REDIRECTS.items():
        target = posixpath.relpath(new, old) + "/"
        page = site / old / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text('<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">'
                        f'<title>הדף עבר</title><meta name="robots" content="noindex">'
                        f'<link rel="canonical" href="{target}"><meta http-equiv="refresh" content="0; url={target}">'
                        f'</head><body><p>הדף עבר לכתובת חדשה : <a href="{target}">{target}</a></p></body></html>\n'
                        .replace(" :", "\u00a0:"), encoding="utf-8")


def on_post_build(config, **kwargs):
    site, docs = Path(config["site_dir"]), Path(config["docs_dir"])
    write_redirects(site)
    not_found = site / "404.html"
    if not_found.exists():
        output = page_scripts(header_search(not_found.read_text(encoding="utf-8")))
        marks, prefixes = page_marks(output, not_found, site, _site_path(config))
        not_found.write_text(page_styles(output, False, marks, prefixes), encoding="utf-8")
    write_math(site, _site_path(config))
    sitemap_extra(site, config.get("site_url") or "", _page_dates.get("graph.html", _site_date))
    write_bundles(site, docs, _site_path(config))
    minify_scripts(site)
    order = sorted(_questions.values(), key=lambda q: q["id"])
    index_data = {"levels": LEVELS, "diffs": DIFFICULTIES, "kinds": KINDS,
                  "qs": [[q["id"], str(q["title"]), q["level"], q["difficulty"], q["kind"],
                          [topic_name(t) for t in q["tags"]], q["src_uri"][: -len(".md")] + "/", q.get("parts", 0),
                          search_words(q)]
                         for q in order],
                  # the quick jump's rows for the study paths and the topics (round 11.2)
                  "paths": [[p["title"], p["src_uri"][: -len(".md")] + "/", p["description"]] for p in _paths],
                  "topics": [[topic_name(t), f"tags/#tag:{t}", t.replace("-", " ")] for t in sorted(TOPICS)
                             if t not in GENERIC_TAGS]}
    (site / INDEX_FILE).write_text(json.dumps(index_data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    path = site / "search" / "search_index.json"
    if not path.exists():
        return
    index = json.loads(path.read_text(encoding="utf-8"))
    pages = {q["src_uri"][: -len(".md")] + "/": q for q in _questions.values()}
    index["docs"] = _question_docs(index["docs"], pages)
    sep = re.compile(index["config"].get("separator") or r"[\s\-]+")
    texts = []
    for doc in index["docs"]:
        plain = re.sub(r"<[^>]+>", " ", doc.get("title", "") + " " + doc.get("text", ""))
        texts.append((set(t.lower() for t in sep.split(plain) if t), WORD.findall(plain)))
    known = {w for _, words in texts for w in words}
    for doc, (raw, words) in zip(index["docs"], texts):
        extra = _search_variants(raw, words, known)
        if extra:
            doc[SEARCH_FIELD] = " ".join(sorted(extra))
    for doc in index["docs"]:
        if doc["location"] in pages:
            _search_question(doc, pages[doc["location"]])
    index["config"]["fields"][SEARCH_FIELD] = {"boost": 1.0}
    index["config"]["fields"][ID_FIELD] = {"boost": 1e7}
    path.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
