#!/usr/bin/env python3
"""Check every page of the built site at phone width.

    mkdocs build --strict && python tools/checks/check_phone.py [site] [--shots DIR]

Serves the site locally, opens each page in Chromium at 390 x 844 px with every collapsible
block open (hints and solutions included), and fails when the page scrolls sideways or a
script throws. A full-page screenshot of each page goes to --shots (CI uploads them as an
artifact). Needs Playwright: pip install -r requirements/dev.txt and
python -m playwright install chromium (or --browser PATH to an installed Chromium).

It also warns (without failing) about display math wider than its column: such an
equation scrolls sideways on its own, which is easy to miss on a phone; split it with
`aligned`. It warns, too, about SVG text drawn smaller than 9 px at this width (figures
and explorer boxes that shrink to fit the phone): one line per figure with its smallest
size. --scheme dark runs the same check in dark mode (CI runs it on manual request).

It fails when the enlarge button of a figure covers SVG text: reading-tools.js moves the
button above a drawing whose corner holds text (see `fig-wrap--above` in docs/stylesheets/), and
this check runs the same test on every figure of the open page, the live figures of the
explorer boxes included, one line per covered figure.

In a sandbox without access to the CDNs, --offline ignores errors of external scripts and
--route REGEX=FILE serves a CDN file from a local copy (e.g. a font of the math, so math is
laid out as on the live site). --local-cdn does both for the copies tools/dev_setup.sh keeps
in .cache/cdn (MathJax's fonts, Mermaid, WaveDrom) and runs axe-core from there unless --axe
is given.

With --touch it also fails a control of a box (a button, a field, a slider) lower than
TARGET_MIN px (24), one line per kind of control: a finger misses a smaller one.

Every page is also measured again with its text enlarged 1.3 times (--font-scale), as a
phone's font-size setting enlarges it: a row that then widens the page fails, since Android
Chrome zooms such a page out and shows the navigation drawer beside it.

Every page's line also gives its weight: the HTML in KB, and what the browser fetched for it
in all (the HTML, the styles, the scripts, the fonts) in KB and requests, so a page that
grows heavy is seen; a page whose HTML is over --weight-warn KB (400) gets a warning, and the
summary names the three heaviest pages. The math, rendered into the page at build time, is
given apart ("+250 KB math") and left out of the warning: it is the markup MathJax used to
build in the browser, about 5 KB per 100 KB once compressed. The line also gives the site's
own styles and scripts that the page fetched (Material's and the site's stylesheets,
Material's script and the site's, the boxes' and CodeMirror once a run panel opens), and a
page whose styles and scripts together are over --code-warn KB (1400, a little above what
round 4 left: about 535 KB of styles and 800 KB of scripts on the heaviest question page)
gets a warning, so a rule or a script that starts loading everywhere is seen.

The line also gives the page's elements once it has loaded (before any block is opened), as
Lighthouse counts its DOM size: every script that walks the page, and every layout, costs in
proportion, about 4 s of style and layout at 21,000 elements on a slow phone (N11.1). A page
over --dom-warn (8,000) gets a warning and one over --dom-fail (12,000) fails; most of a
heavy page is its math (each formula is several elements per symbol), its tables and its
figures, so a page that grows past the line gets fewer formulas (a plain number or a single
letter as text), shorter tables or a smaller example.

--axe PATH runs axe-core (its axe.min.js, e.g. from npm) on every page and warns about
serious and critical violations without failing: the count per page is printed with the
rule id and the first element, so the next accessibility regression is visible in the CI
log. --axe-fail turns those warnings into failures, and --small-fail does the same for SVG
text under MIN_TEXT px (CI runs with both).
"""

from __future__ import annotations

import argparse
import functools
import http.server
import re
import sys
import threading
from pathlib import Path
from urllib.parse import urlsplit

WIDTH, HEIGHT = 390, 844

# Elements that are allowed to be wider than the screen because they scroll on their own
SCROLLERS = "pre, .highlight, .md-typeset__scrollwrap, .tabbed-labels, mjx-container[display='true'], .stepper"

INSPECT = """(width) => {
  const scrollers = %r;
  const out = [];
  for (const el of document.querySelectorAll(".md-container *")) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || (r.right <= width + 1 && r.left >= -1)) continue;
    if (el.closest(scrollers) || el.closest(".md-sidebar")) continue;   // the menu drawer sits off screen
    const parent = el.parentElement && el.parentElement.getBoundingClientRect();
    if (parent && (parent.right > width + 1 || parent.left < -1) && !el.parentElement.matches(scrollers)) continue;
    out.push(`${el.tagName.toLowerCase()}.${String(el.className).trim().replace(/\\s+/g, ".").slice(0, 40)}`
             + ` [${Math.round(r.left)}..${Math.round(r.right)}] "${(el.textContent || "").trim().slice(0, 40)}"`);
    if (out.length >= 3) break;
  }
  return { scrollWidth: document.documentElement.scrollWidth, wide: out };
}""" % SCROLLERS

# The math the build rendered into a page (hooks/questions.py, write_math).
MATH_MARKUP = re.compile(r"<mjx-container\b.*?</mjx-container>", re.S)

# Display math that is wider than its column (it scrolls inside the page); the warning shows
# the start of the equation as text.
WIDE_MATH = """async () => {
  if (document.fonts) await document.fonts.ready;          // the math's width is its fonts'
  const out = [];
  for (const el of document.querySelectorAll("mjx-container[display='true']")) {
    const box = el.parentElement;            // div.arithmatex, the width of the column
    const over = el.getBoundingClientRect().width - box.clientWidth;
    if (box.clientWidth === 0 || over <= 1) continue;
    const text = (el.getAttribute("aria-label") || el.textContent).replace(/\\s+/g, " ").trim();
    out.push(`+${Math.round(over)} px: ${text.slice(0, 60)}`);
  }
  return out;
}"""

# SVG text smaller than MIN_TEXT px on screen: the font size times the scale of the figure
# (a viewBox wider than the phone shrinks every label). One entry per figure, its smallest
# text; the figure is named by its aria-label, else by its first text.
MIN_TEXT = 9
SMALL_TEXT = """(min) => {
  const out = [];
  for (const svg of document.querySelectorAll(".md-content svg")) {
    if (svg.closest("mjx-container") || svg.parentElement.closest(".md-content svg")) continue;
    let small = Infinity, sample = "";
    for (const t of svg.querySelectorAll("text")) {
      const r = t.getBoundingClientRect();
      const m = t.getScreenCTM();
      if (!m || r.width === 0 || !t.textContent.trim()) continue;
      const px = parseFloat(getComputedStyle(t).fontSize) * Math.hypot(m.a, m.b);
      if (px < small) { small = px; sample = t.textContent.trim(); }
    }
    if (small >= min) continue;
    const name = svg.getAttribute("aria-label") || (svg.querySelector("text") || {}).textContent || "";
    const box = svg.closest(".explorer");
    out.push(`${small.toFixed(1)} px ("${sample.slice(0, 20)}") in ${box ? "box " + box.dataset.kind + ": " : ""}`
             + name.trim().replace(/\\s+/g, " ").slice(0, 60));
  }
  return out;
}"""

# The enlarge button of a figure over its SVG text (reading-tools.js should have moved the
# button above the drawing): one entry per covered figure, named like SMALL_TEXT names them.
ENLARGE_COVERS = """() => {
  const out = [];
  if (!window.dvqFigCovers) return out;
  for (const wrap of document.querySelectorAll(".md-content .fig-wrap")) {
    if (wrap.closest(".fig-lightbox") || !window.dvqFigCovers(wrap)) continue;
    const svg = wrap.querySelector("svg");
    const name = svg.getAttribute("aria-label") || (svg.querySelector("text") || {}).textContent || "";
    const box = svg.closest(".explorer");
    out.push(`${box ? "box " + box.dataset.kind + ": " : ""}` + name.trim().replace(/\\s+/g, " ").slice(0, 60));
  }
  return out;
}"""

# axe-core on the open page; only the rules whose impact is serious or critical are reported.
# Material's own markup is excluded (the header, drawer, footer and search); the check is
# about the question content and the site's components.
AXE = """async () => {
  const r = await axe.run({ exclude: [[".md-header"], [".md-sidebar"], [".md-footer"], [".md-search"]] }, {
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"] },
    resultTypes: ["violations"],
  });
  return r.violations
    .filter((v) => v.impact === "serious" || v.impact === "critical")
    .map((v) => ({ id: v.id, impact: v.impact, count: v.nodes.length,
                   first: v.nodes[0] ? v.nodes[0].target.join(" ").slice(0, 70) : "",
                   help: v.help.slice(0, 70) }));
}"""

# A slider of a box and its value on one row (the slider shrinks first; a long label wraps its
# own words): one entry per slider whose value sits on another row, or
# whose label is wider than its room (a part of it cut off at the box's edge).
SLIDER_ROWS = """() => {
  const out = [];
  for (const r of document.querySelectorAll(".md-content .explorer input[type='range']")) {
    const v = r.nextElementSibling;
    const a = r.getBoundingClientRect();
    if (a.width === 0 || !v || v.tagName !== "OUTPUT" || !v.getBoundingClientRect().width) continue;
    const b = v.getBoundingClientRect();
    const label = r.closest("label");
    const spill = label && label.scrollWidth > label.clientWidth + 1;               // a part cut off at the label's edge
    if (!spill && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0) continue;   // the rows overlap
    const box = r.closest(".explorer");
    out.push(`box ${box.dataset.kind}${spill ? ", cut off" : ""}: "${(label ? label.textContent : "").trim().replace(/\\s+/g, " ").slice(0, 40)}"`);
  }
  return out;
}"""

# The controls of a box, a timing strip's copy row and a stepper on a touch screen (11.4): one
# entry per kind of control lower than TARGET_MIN px (WCAG 2.5.8 asks 24; a box's buttons are
# 36 on a touch screen, 32-access.css). Run with --touch, where the (pointer: coarse) rules apply.
TARGET_MIN = 24
SMALL_TARGETS = """(min) => {
  const seen = new Map();
  for (const el of document.querySelectorAll(".md-content :is(.explorer, .wv-export, .stepper) :is(button, input:not([type='checkbox'], [type='radio']), select)")) {
    const r = el.getBoundingClientRect();
    if (!r.width || r.height >= min || getComputedStyle(el).visibility === "hidden") continue;
    const box = el.closest(".explorer");
    const name = `${box ? "box " + box.dataset.kind : "page"}: ${el.tagName.toLowerCase()}.${[...el.classList].join(".")}`;
    if (!seen.has(name)) seen.set(name, `${name} ${Math.round(r.height)} px high`);
  }
  return [...seen.values()];
}"""

# The text enlarged, as a phone's font-size setting enlarges it (Android Chrome scales the
# font sizes, so a row that fits at 1x can widen the page at 1.3x, and the browser then
# zooms out and shows the navigation drawer beside the page): the root font size times s,
# set before the page's scripts lay anything out, as the phone does.
def scale_text_script(s: float) -> str:
    css = f"html {{ font-size: calc(125% * {s}) !important; }}"
    return ("new MutationObserver((m, o) => { if (document.head) { const st = document.createElement('style'); "
            f"st.textContent = {css!r}; document.head.prepend(st); o.disconnect(); }} }}).observe(document, {{ childList: true, subtree: true }})")

# Every collapsible block open, and every explorer box built (they are built lazily, when
# they near the viewport) with its folds open (closed on a phone at first).
OPEN_ALL = """async () => {
  document.querySelectorAll("details").forEach((d) => (d.open = true));
  document.querySelectorAll(".hint-locked").forEach((d) => d.classList.remove("hint-locked"));
  if (window.dvqExplorers) await window.dvqExplorers.ready();
  document.querySelectorAll(".explorer").forEach((box) => box.querySelectorAll(".is-folded > .ex-proof-title .ex-fold-btn, .is-folded > .ex-fold-title .ex-fold-btn, .ex-set-btn[aria-expanded=false]").forEach((f) => f.click()));
}"""


# The CDN files the pages load and their copies in .cache/cdn (tools/dev_setup.sh), as
# --route specs for --local-cdn: the scripts, and the fonts of the math (math.css, written at
# build time, names each of MathJax's fonts on the CDN).
CDN_DIR = Path(__file__).resolve().parents[2] / ".cache" / "cdn"
MATH_FONTS = "mathjax/es5/output/chtml/fonts/woff-v2"
LOCAL_CDN = [
    (r"unpkg\.com/mermaid@11/dist/mermaid\.min\.js", "mermaid/dist/mermaid.min.js"),
    (r"wavedrom@3\.5\.0/skins/default\.js", "wavedrom/skins/default.js"),
    (r"wavedrom@3\.5\.0/wavedrom\.min\.js", "wavedrom/wavedrom.min.js"),
]


def local_cdn_routes() -> list[str]:
    """The --route specs of the local CDN copies; exits when a copy is missing."""
    specs = []
    fonts = sorted(f.name for f in (CDN_DIR / MATH_FONTS).glob("*.woff"))
    if not fonts:
        sys.exit(f"--local-cdn: no fonts in {CDN_DIR / MATH_FONTS}; run tools/dev_setup.sh")
    for pattern, rel in LOCAL_CDN + [(r"mathjax@3\.2\.2/es5/output/chtml/fonts/woff-v2/" + re.escape(f), f"{MATH_FONTS}/{f}") for f in fonts]:
        if not (CDN_DIR / rel).is_file():
            sys.exit(f"--local-cdn: {CDN_DIR / rel} is missing; run tools/dev_setup.sh")
        specs.append(f"{pattern}={CDN_DIR / rel}")
    return specs


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(site: Path) -> tuple[http.server.ThreadingHTTPServer, str]:
    handler = functools.partial(QuietHandler, directory=str(site))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}/"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("site", nargs="?", default="site")
    ap.add_argument("--shots", default=".cache/phone", help="screenshot directory")
    ap.add_argument("--browser", help="path to a Chromium executable")
    ap.add_argument("--offline", action="store_true", help="ignore errors of external scripts")
    ap.add_argument("--route", action="append", default=[], metavar="REGEX=FILE",
                    help="serve requests matching REGEX from a local file")
    ap.add_argument("--only", help="check only pages whose path matches this regex")
    ap.add_argument("--scheme", choices=["light", "dark"], default="light",
                    help="colour scheme of the browser (the site follows it)")
    ap.add_argument("--axe", metavar="AXE_MIN_JS", help="run axe-core from this file and warn about violations")
    ap.add_argument("--axe-fail", action="store_true", help="count axe violations as failures")
    ap.add_argument("--small-fail", action="store_true", help=f"count SVG text under {MIN_TEXT} px as a failure")
    ap.add_argument("--local-cdn", action="store_true",
                    help="--offline with the CDN copies of .cache/cdn (tools/dev_setup.sh), axe-core included")
    ap.add_argument("--weight-warn", type=int, default=400, metavar="KB", help="warn about a page whose HTML is heavier than this (400)")
    ap.add_argument("--dom-warn", type=int, default=8000, metavar="N", help="warn about a page with more elements than this once loaded (8000)")
    ap.add_argument("--dom-fail", type=int, default=12000, metavar="N", help="fail a page with more elements than this once loaded (12000)")
    ap.add_argument("--code-warn", type=int, default=1400, metavar="KB",
                    help="warn about a page whose own styles and scripts together are heavier than this (1400)")
    ap.add_argument("--touch", action="store_true",
                    help="a touch screen, as a phone has: the pages get their (pointer: coarse) and (hover: none) rules")
    ap.add_argument("--font-scale", type=float, default=1.3, metavar="S", help="also measure the width with the text enlarged S times, as a phone's font setting does (1.3; 0 skips it)")
    args = ap.parse_args(argv)
    if args.local_cdn:
        args.offline = True
        args.route += local_cdn_routes()
        if not args.axe and (CDN_DIR / "axe-core" / "axe.min.js").is_file():
            args.axe = str(CDN_DIR / "axe-core" / "axe.min.js")

    from playwright.sync_api import sync_playwright

    site = Path(args.site).resolve()
    if not site.is_dir():
        print(f"site directory not found: {site}")
        return 1
    pages = sorted(p.relative_to(site).as_posix() for p in site.rglob("index.html")
                   if 'http-equiv="refresh"' not in p.read_text(encoding="utf-8"))   # not the moved pages' redirects
    if args.only:
        pages = [p for p in pages if re.search(args.only, p)]
    shots = Path(args.shots)
    shots.mkdir(parents=True, exist_ok=True)
    server, base = serve(site)

    failures = warned = axe_pages = small_pages = heavy = heavy_code = dom_warned = 0
    doms: list[tuple[int, str]] = []
    weights: list[tuple[float, str]] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser) if args.browser else pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1, service_workers="block",
                                  color_scheme=args.scheme, has_touch=args.touch)
        for spec in args.route:
            pattern, file = spec.split("=", 1)
            ctx.route(re.compile(pattern), functools.partial(lambda file, route: route.fulfill(path=file), file))
        big_ctx = None
        if args.font_scale and args.font_scale != 1:
            big_ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1, service_workers="block",
                                          color_scheme=args.scheme, has_touch=args.touch)
            big_ctx.add_init_script(scale_text_script(args.font_scale))
            for spec in args.route:
                pattern, file = spec.split("=", 1)
                big_ctx.route(re.compile(pattern), functools.partial(lambda file, route: route.fulfill(path=file), file))
        for rel in pages:
            url = base + rel[: -len("index.html")]
            page = ctx.new_page()
            errors: list[str] = []
            fetched: list[tuple[str, int]] = []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            page.on("response", lambda r, fetched=fetched: fetched.append((r.url, int(r.headers.get("content-length") or 0))))
            try:
                page.goto(url, wait_until="networkidle", timeout=60_000)
            except Exception as e:   # a CDN that never answers: check what has loaded
                errors.append(f"load: {e}")
            elements = page.evaluate("document.getElementsByTagName('*').length")
            page.evaluate(OPEN_ALL)
            page.wait_for_timeout(800)
            info = page.evaluate(INSPECT, WIDTH)
            wide_math = page.evaluate(WIDE_MATH)
            small_text = page.evaluate(SMALL_TEXT, MIN_TEXT)
            covered = page.evaluate(ENLARGE_COVERS)
            split = page.evaluate(SLIDER_ROWS)
            small_targets = page.evaluate(SMALL_TARGETS, TARGET_MIN) if args.touch else []
            big = None
            if big_ctx:                          # the same page loaded with the text enlarged
                bp = big_ctx.new_page()
                try:
                    bp.goto(url, wait_until="networkidle", timeout=60_000)
                    bp.evaluate(OPEN_ALL)
                    bp.wait_for_timeout(800)
                    big = bp.evaluate(INSPECT, WIDTH)
                    split += [f"{w} (the text x{args.font_scale:g})" for w in bp.evaluate(SLIDER_ROWS)]
                except Exception as e:
                    errors.append(f"load with the text enlarged: {e}")
                bp.close()
            axe = []
            if args.axe:
                page.add_script_tag(path=args.axe)
                axe = page.evaluate(AXE)
            if args.offline:
                errors = [e for e in errors if not re.search(r"https?://(?!127\.0\.0\.1)", e)]
            name = rel[: -len("/index.html")].replace("/", "__") or "home"
            page.screenshot(path=str(shots / f"{name}.png"), full_page=True)
            page.close()

            too_big = big is not None and big["scrollWidth"] > WIDTH + 1
            too_many = elements > args.dom_fail
            bad = too_many or info["scrollWidth"] > WIDTH + 1 or too_big or errors or covered or split or small_targets or (args.axe_fail and axe) or (args.small_fail and small_text)
            failures += bool(bad)
            status = "FAIL" if bad else "ok"
            html = (site / rel).read_text(encoding="utf-8")
            math_kb = sum(len(m.encode("utf-8")) for m in MATH_MARKUP.findall(html)) / 1024
            html_kb = len(html.encode("utf-8")) / 1024 - math_kb      # the page apart from its math
            weights.append((html_kb, rel[: -len("/index.html")] or "/"))
            own = [(urlsplit(u).path, n) for u, n in fetched if u.startswith(base)]
            css_kb = sum(n for path, n in own if path.endswith(".css")) / 1024
            js_kb = sum(n for path, n in own if path.endswith(".js")) / 1024
            print(f"{status:4}  {rel[: -len('index.html')] or '/'}  width {info['scrollWidth']}  "
                  f"{html_kb:.0f} KB html{f' (+{math_kb:.0f} KB math)' if math_kb else ''}, "
                  f"{sum(n for _, n in fetched) / 1024:.0f} KB in {len(fetched)} requests "
                  f"(styles {css_kb:.0f} KB, scripts {js_kb:.0f} KB), {elements} elements")
            doms.append((elements, rel[: -len("/index.html")] or "/"))
            if too_many:
                print(f"        too many elements: {elements}, over {args.dom_fail} (fewer formulas, shorter tables)")
            elif elements > args.dom_warn:
                dom_warned += 1
                print(f"        warn many elements: {elements}, over {args.dom_warn}")
            if html_kb > args.weight_warn:
                heavy += 1
                print(f"        warn heavy page: {html_kb:.0f} KB of HTML, over {args.weight_warn} KB")
            if css_kb + js_kb > args.code_warn:
                heavy_code += 1
                print(f"        warn heavy code: {css_kb:.0f} KB of styles and {js_kb:.0f} KB of scripts, over {args.code_warn} KB")
            if info["scrollWidth"] > WIDTH + 1:
                for w in info["wide"] or ["(no single element found; check the screenshot)"]:
                    print(f"        too wide: {w}")
            if too_big:
                for w in big["wide"] or ["(no single element found)"]:
                    print(f"        too wide with the text x{args.font_scale:g} ({big['scrollWidth']} px): {w}")
            for e in errors:
                print(f"        script error: {e[:200]}")
            for w in covered:
                print(f"        enlarge button covers text: {w}")
            for w in split:
                print(f"        a slider's value on another row: {w}")
            for w in small_targets:
                print(f"        a control too small to touch (under {TARGET_MIN} px): {w}")
            for w in wide_math:
                print(f"        warn wide math {w}")
            for w in small_text:
                print(f"        {'small text' if args.small_fail else 'warn small text'} {w}")
            for v in axe:
                print(f"        {'axe' if args.axe_fail else 'warn axe'} {v['impact']} {v['id']} x{v['count']}: "
                      f"{v['help']} ({v['first']})")
            warned += bool(wide_math)
            small_pages += bool(small_text)
            axe_pages += bool(axe)
        browser.close()
    server.shutdown()
    heaviest = ", ".join(f"{name} ({kb:.0f} KB)" for kb, name in sorted(weights, reverse=True)[:3])
    print(f"{len(pages)} pages checked at {WIDTH} px ({args.scheme}), {failures} with problems, "
          f"{warned} with wide math warnings, {small_pages} with text under {MIN_TEXT} px, {axe_pages} with axe violations, "
          f"{heavy} over {args.weight_warn} KB of HTML (the heaviest: {heaviest}), "
          f"{heavy_code} over {args.code_warn} KB of styles and scripts, {dom_warned} over {args.dom_warn} elements "
          f"(the most: {', '.join(f'{name} ({n})' for n, name in sorted(doms, reverse=True)[:3])}); screenshots in {shots}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
