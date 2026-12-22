#!/usr/bin/env python3
"""A keyboard pass over the built site (S425): the tab order and the keys of the components.

    mkdocs build --strict && python tools/checks/check_keyboard.py [site] [--only REGEX]

Serves the site locally and, on a few pages (the home page, the all-questions table, the
tags page, a study path and one question page with a box, a figure and the
run panel), walks the whole page with Tab at 1200 px. Every stop must be visible, every
interactive stop must have a name (aria-label, a label, its text, a title) and must show a
focus ring (an outline or a shadow while :focus-visible), the first stop must be the skip
link, and the walk must end (no trap); the navigation drawer's button (the page is in the
drawer's widths) must be a named button that opens the drawer with Enter and closes it with
Escape; the theme's own header, drawer, search and footer are
walked but not judged (axe covers them in the phone check). On the question page it then presses the keys of the
components: Enter opens a hint and toggles a fold of a box, the arrow keys step a focused
box, Enter on the enlarge button opens the lightbox and Escape closes it and gives the
focus back, Enter on "▶ להרצה"
opens the run panel, whose editor keeps Tab for indenting and lets go after Esc (the
textarea it replaces is tried on a second load, with the editor's bundle cut off), "/" opens the quick jump (session 30): typing finds a question, Tab
stays in the window, Escape closes it and gives the focus back, and Ctrl+K opens it again,
whose last row (the up arrow wraps to it) sends the words to the site search, which finds
them; Enter on the interview tool starts interview mode (its bar shows) and Enter on the
bar's "end" shows the summary with the focus on it. On a page with a question table the
dropdown filters are pressed too (filter_keys). The first question page with a tutorial video (``video:``, notes/VIDEOS.md) is walked too, and
its dialog is checked as a component: Enter on the "סרטון הסבר" tool opens it with the focus
inside, Tab and Shift+Tab stay in it, every button in it has a name, Escape closes it and
gives the focus back; play makes a titled player (the request to YouTube is cut off, so the
check stays offline) and the close button removes it. A failure in any of these fails the
check. --offline, --route, --browser and --local-cdn
are the phone check's.
"""

from __future__ import annotations

import argparse
import functools
import re
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from check_phone import local_cdn_routes, serve  # noqa: E402

WIDTH, HEIGHT = 1200, 900
MAX_STOPS = 900
DEFAULT_PAGES = r"^index\.html$|^all/|^tags/|^paths/coding/|0061-longest-ones"
QUESTION = r"0061-longest-ones"

# the focused element: where it is, whether it can be seen, its name, and its focus ring
DESCRIBE = """() => {
  const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return null;
  // a content tab's radio input is hidden by design: its label is what the reader sees,
  // and the label carries the focus ring (26-ui-round.css)
  const shown = el.matches(".tabbed-set > input") && document.querySelector(`label[for="${CSS.escape(el.id)}"]`) || el;
  const r = shown.getBoundingClientRect(), cs = getComputedStyle(shown);
  const clean = (s) => (s || "").replace(/\\s+/g, " ").trim();
  const visible = r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none";
  let name = clean(el.getAttribute("aria-label"));
  const by = el.getAttribute("aria-labelledby");
  if (!name && by) name = clean(by.split(/\\s+/).map((id) => (document.getElementById(id) || {}).textContent || "").join(" "));
  if (!name && el.id) { const l = document.querySelector(`label[for="${CSS.escape(el.id)}"]`); if (l) name = clean(l.textContent); }
  if (!name && el.closest("label")) name = clean(el.closest("label").textContent);
  if (!name) name = clean(el.textContent) || clean(el.getAttribute("title")) || clean(el.getAttribute("placeholder")) || clean(el.getAttribute("alt"));
  if (!name) { const t = el.querySelector("img[alt], svg title"); if (t) name = clean(t.alt || t.textContent); }
  let ring = (cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) > 0) || cs.boxShadow !== "none";
  // an SVG control draws its ring as a stroke in the focus colour on a shape inside it
  if (!ring && el instanceof SVGElement) {
    const probe = document.createElement("span");
    probe.style.color = "var(--site-focus-ring)";
    document.body.append(probe);
    const focusColour = getComputedStyle(probe).color;
    probe.remove();
    ring = [el, ...el.querySelectorAll("*")].some((n) => { const c = getComputedStyle(n); return c.stroke === focusColour && parseFloat(c.strokeWidth) > 0; });
  }
  const cls = typeof el.className === "string" ? el.className.trim().split(/\\s+/).slice(0, 2).join(".") : "";
  window.__kbStops = window.__kbStops || new Map();
  if (!window.__kbStops.has(el)) window.__kbStops.set(el, window.__kbStops.size + 1);
  return { id: window.__kbStops.get(el), path: el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (cls ? "." + cls : ""), visible, name: name.slice(0, 40),
           focusVisible: el.matches(":focus-visible"), ring, theme: !!el.closest(".md-header, .md-search, .md-sidebar, .md-footer"),
           interactive: el.matches("a[href], button, input, select, textarea, summary, [role=button], [role=link]") };
}"""


def walk(page) -> tuple[int, list[str]]:
    """Tab through the page; the number of stops and the problems found."""
    problems: list[str] = []
    seen: set[int] = set()
    first = None
    stops = 0
    page.evaluate("() => { window.__kbStops = new Map(); document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); }")
    for _ in range(MAX_STOPS):
        page.keyboard.press("Tab")
        d = page.evaluate(DESCRIBE)
        if d is None:
            break                                   # back to the document: the walk is over
        if first is None:
            first = d
        elif d["id"] == first["id"]:
            break                                   # around the page once
        elif d["id"] in seen:
            problems.append(f"the focus comes back to {d['path']} \"{d['name']}\" before the walk is over (a trap?)")
            break
        stops += 1
        seen.add(d["id"])
        if d["theme"]:
            continue                                # the theme's own header, drawer and search (axe checks them)
        if not d["visible"]:
            problems.append(f"an invisible stop: {d['path']}")
        if d["interactive"] and not d["name"]:
            problems.append(f"no name: {d['path']}")
        if d["focusVisible"] and not d["ring"]:
            problems.append(f"no focus ring: {d['path']} \"{d['name']}\"")
    else:
        problems.append(f"the walk did not end in {MAX_STOPS} stops")
    if first is None:
        problems.append("nothing takes the focus")
    elif "md-skip" not in first["path"]:
        problems.append(f"the first stop is not the skip link: {first['path']}")
    return stops, list(dict.fromkeys(problems))


def press_keys(page) -> list[str]:
    """The keys of the components on a question page."""
    out: list[str] = []
    page.evaluate("async () => { if (window.dvqExplorers) await window.dvqExplorers.ready(); }")
    # a hint opens with Enter on its summary
    s = page.locator("details.tip > summary").first
    if s.count():
        s.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(150)
        if not page.evaluate("() => document.querySelector('details.tip').open"):
            out.append("Enter on a hint's summary does not open it")
    # every solution open, for the components inside
    page.evaluate("() => document.querySelectorAll('details').forEach((d) => (d.open = true))")
    page.wait_for_timeout(300)
    # the line numbers of a code block are links, and not tab stops (dozens a page)
    n = page.evaluate("() => [...document.querySelectorAll('.highlighttable .linenos a')].filter((a) => a.tabIndex >= 0).length")
    if n:
        out.append(f"{n} line numbers of the code blocks are tab stops")
    # a box steps with the arrow keys
    box = page.locator(".explorer").first
    if box.count():
        box.scroll_into_view_if_needed()
        page.evaluate("async () => { if (window.dvqExplorers) await window.dvqExplorers.ready(); }")
        box.focus()
        before = box.locator(".ex-pos").first.text_content() if box.locator(".ex-pos").count() else ""
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(150)
        after = box.locator(".ex-pos").first.text_content() if box.locator(".ex-pos").count() else ""
        if before and before == after:
            out.append(f"the arrow key did not step the box ({before!r})")
        fold = box.locator(".ex-fold-btn:not(.ex-set-btn)").first   # the settings button shows on a phone only
        if fold.count():
            fold.scroll_into_view_if_needed()
            was = fold.get_attribute("aria-expanded")
            fold.focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(150)
            if fold.get_attribute("aria-expanded") == was:
                out.append("Enter on a fold's button does not toggle it")
    # the enlarge button opens the lightbox; Escape closes it and gives the focus back
    btn = page.locator(".fig-enlarge").first
    if btn.count():
        btn.scroll_into_view_if_needed()
        btn.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(300)
        if not page.locator(".fig-lightbox.is-open").count():
            out.append("Enter on the enlarge button does not open the lightbox")
        else:
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
            if page.locator(".fig-lightbox.is-open").count():
                out.append("Escape does not close the lightbox")
            elif not page.evaluate("() => document.activeElement && document.activeElement.classList.contains('fig-enlarge')"):
                out.append("the focus does not come back to the enlarge button after the lightbox")
    # the run panel opens from the code's button
    run = page.locator(".py-from-code").first
    if run.count():
        run.scroll_into_view_if_needed()
        run.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(600)
        if not page.locator("details.py-runner[open]").count():
            out.append("Enter on the run button does not open the run panel")
        else:
            out += editor_keys(page, ".py-runner .cm-content")
    # the quick jump: "/" opens it, typing finds a question, Tab stays inside, Escape
    # closes it; Ctrl+K opens it again and its last row opens the site search with the words
    focused = lambda cls: page.evaluate(f"() => !!document.activeElement && document.activeElement.classList.contains('{cls}')")  # noqa: E731
    page.evaluate("() => { document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); }")
    page.keyboard.press("/")
    page.wait_for_timeout(200)
    if not focused("qj-input"):
        out.append("\"/\" does not open the quick jump")
    else:
        page.keyboard.type("0046")
        try:
            page.wait_for_selector(".qj-list li.qj-q", timeout=10_000)
        except Exception:
            out.append("typing in the quick jump finds nothing")
        page.keyboard.press("Tab")
        page.keyboard.press("Tab")
        if not focused("qj-input"):
            out.append("Tab leaves the quick jump")
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        if focused("qj-input") or page.locator(".qj:not([hidden])").count():
            out.append("Escape does not close the quick jump")
        page.keyboard.press("Control+k")
        page.wait_for_timeout(200)
        if not focused("qj-input"):
            out.append("Ctrl+K does not open the quick jump")
        else:
            page.keyboard.type("FIFO")
            page.wait_for_timeout(200)
            page.keyboard.press("ArrowUp")
            page.keyboard.press("Enter")
            page.wait_for_timeout(300)
            if not focused("md-search__input"):
                out.append("the quick jump's last row does not open the site search")
            else:
                try:
                    page.wait_for_selector(".md-search-result__item", timeout=10_000)
                except Exception:
                    out.append("the site search finds nothing")
                page.keyboard.press("Escape")
                page.wait_for_timeout(200)
                if focused("md-search__input"):
                    out.append("Escape does not leave the search")
    # interview mode: Enter on the tool starts it, Enter on "end" shows the summary
    tool = page.locator(".question-tools .qt-practice").first
    if tool.count():
        tool.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(300)
        if not page.locator(".iv-bar:not([hidden])").count():
            out.append("Enter on the interview tool does not start interview mode")
        else:
            page.locator(".iv-bar .iv-end").focus()
            page.keyboard.press("Enter")
            page.wait_for_timeout(400)
            if not page.evaluate("() => !!document.activeElement && document.activeElement.classList.contains('iv-summary')"):
                out.append("ending the interview does not show its summary with the focus on it")
    return out


def drawer_keys(page) -> list[str]:
    """The navigation drawer's button, where the page has one at this width: a named button
    in the tab order, Enter opens the drawer and the focus goes into it, Escape closes it
    and gives the focus back."""
    sel = "label.md-header__button[for='__drawer']"
    if not page.locator(sel).count() or not page.locator(sel).is_visible():
        return []
    info = page.evaluate("""(sel) => { const b = document.querySelector(sel);
      return { tab: b.tabIndex, role: b.getAttribute("role"), name: b.getAttribute("aria-label") || b.getAttribute("title") || "" }; }""", sel)
    if info["tab"] != 0 or info["role"] != "button" or not info["name"]:
        return ["the drawer's button is not a named button in the tab order"]
    out: list[str] = []
    page.evaluate("() => window.scrollTo(0, 0)")
    page.locator(sel).focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(400)
    if not page.evaluate("() => document.getElementById('__drawer').checked"):
        return ["Enter on the drawer's button does not open the drawer"]
    if not page.evaluate("() => !!document.activeElement && !!document.activeElement.closest('.md-sidebar--primary')"):
        out.append("the opened drawer does not take the focus")
    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    if page.evaluate("() => document.getElementById('__drawer').checked"):
        out.append("Escape does not close the drawer")
        page.evaluate("() => { const d = document.getElementById('__drawer'); d.checked = false; d.dispatchEvent(new Event('change', { bubbles: true })); }")
    elif not page.evaluate("(sel) => document.activeElement === document.querySelector(sel)", sel):
        out.append("the focus does not come back to the drawer's button after Escape")
    return out


def editor_keys(page, field: str) -> list[str]:
    """The run panel's code field (the editor, or the textarea it replaces): Tab indents and
    stays inside, Esc and then Tab leaves (WCAG 2.1.2), and a shown line says so."""
    out: list[str] = []
    what = "the run panel's editor" if "cm-" in field else "the run panel's textarea"
    try:
        page.wait_for_selector(field, state="visible", timeout=10_000)
    except Exception:
        return [f"{what} does not show"]
    inside = lambda: page.evaluate("(sel) => !!document.activeElement && document.activeElement.matches(sel)", field)  # noqa: E731
    page.locator(field).focus()
    page.keyboard.press("Tab")
    if not inside():
        out.append(f"Tab leaves {what} (it should indent)")
        page.locator(field).focus()
    page.keyboard.press("Escape")
    page.keyboard.press("Tab")
    if inside():
        out.append(f"Esc and then Tab do not leave {what}: the keyboard is held inside it")
    page.locator(field).focus()
    page.keyboard.press("Escape")
    page.keyboard.press("Shift+Tab")
    if inside():
        out.append(f"Esc and then Shift+Tab do not leave {what}")
    hint = page.evaluate("""(sel) => {
      const id = document.querySelector(sel).getAttribute("aria-describedby"), el = id && document.getElementById(id);
      return !!el && el.getClientRects().length > 0 && /Esc/.test(el.textContent);
    }""", field)
    if not hint:
        out.append(f"{what} has no shown line (aria-describedby) that names Esc as the way out")
    return out


def textarea_keys(ctx, url: str) -> list[str]:
    """The same keys on the textarea that stays when the editor's bundle does not load."""
    page = ctx.new_page()
    page.route(re.compile(r"/vendor/codemirror\.min\.js"), lambda route: route.abort())
    try:
        page.goto(url, wait_until="networkidle", timeout=60_000)
        page.evaluate("() => { const d = document.querySelector('details.py-runner'); if (d) d.open = true; }")
        if not page.locator("details.py-runner").count():
            return []
        try:
            page.wait_for_selector(".py-runner[data-editor=textarea]", timeout=10_000)
        except Exception:
            return ["the run panel does not fall back to its textarea when the editor cannot load"]
        return editor_keys(page, ".py-runner textarea.py-editor")
    finally:
        page.close()


def filter_keys(page) -> list[str]:
    """The dropdown filters of a question table (session 34): Enter on a button opens its
    popover with the focus on a choice, the arrows move through the choices, Escape closes
    and gives the focus back, a second button closes the first, Enter on a choice filters
    the table (the address and a removable chip show it) and removing the chip brings every
    row back."""
    out: list[str] = []
    state = lambda: page.evaluate(  # noqa: E731
        """() => ({ open: Array.from(document.querySelectorAll('.question-filter .dd-pop:not([hidden])')).map((p) => p.id),
                    expanded: Array.from(document.querySelectorAll('.question-filter .dd-btn[aria-expanded="true"]')).map((b) => b.getAttribute('aria-controls')),
                    focus: document.activeElement ? document.activeElement.className : '',
                    inPop: !!(document.activeElement && document.activeElement.closest('.dd-pop')),
                    text: document.activeElement ? document.activeElement.textContent.trim() : '',
                    rows: document.querySelectorAll('.questions-wrap tbody tr:not([hidden])').length,
                    chips: document.querySelectorAll('.filter-active .fa-chip').length, search: location.search })""")
    btns = page.locator(".question-filter .dd-btn")
    if btns.count() < 2:
        return ["the question table has no dropdown filters"]
    total = state()["rows"]
    first, second = btns.nth(0), btns.nth(1)
    first.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(150)
    a = state()
    if len(a["open"]) != 1 or a["open"] != a["expanded"] or not a["inPop"]:
        out.append(f"Enter on a filter button does not open its popover with the focus inside ({a['open']}, {a['focus']})")
        return out
    page.keyboard.press("ArrowDown")
    b = state()
    if not b["inPop"] or b["text"] == a["text"]:
        out.append("the down arrow does not move to the next choice of a filter")
    page.keyboard.press("Escape")
    page.wait_for_timeout(150)
    c = state()
    if c["open"] or c["expanded"] or "dd-btn" not in c["focus"]:
        out.append("Escape does not close a filter's popover and give the focus back to its button")
    first.click()
    second.click()
    page.wait_for_timeout(150)
    d = state()
    if len(d["open"]) != 1 or d["open"][0] != second.get_attribute("aria-controls"):
        out.append(f"opening a second filter does not close the first ({d['open']})")
    page.mouse.click(5, 400)
    page.wait_for_timeout(150)
    if state()["open"]:
        out.append("a click outside does not close a filter's popover")
    second.focus()
    page.keyboard.press("Enter")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    page.wait_for_timeout(200)
    e = state()
    if e["open"] or "dd-btn" not in e["focus"] or "is-on" not in e["focus"]:
        out.append("choosing a filter does not close the popover and mark its button")
    if e["chips"] != 1 or "=" not in e["search"] or not e["rows"] < total:
        out.append(f"choosing a filter does not filter the table ({e['rows']} of {total} rows, {e['chips']} chips, {e['search']!r})")
    chip = page.locator(".filter-active .fa-chip").first
    if chip.count():
        chip.focus()
        page.keyboard.press("Enter")
        page.wait_for_timeout(200)
        f = state()
        if f["rows"] != total or f["chips"] or f["search"]:
            out.append("removing the filter's chip does not bring every row back")
    return out


def video_keys(page) -> list[str]:
    """The video dialog of a page with a tutorial video (video.js), by keyboard only."""
    out: list[str] = []
    inside = "() => !!(document.activeElement && document.activeElement.closest('dialog.vd'))"
    tool = page.locator(".question-tools .qt-video").first
    tool.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(400)
    if not page.evaluate("() => { const d = document.querySelector('dialog.vd'); return !!(d && d.open); }"):
        return ["Enter on the video tool does not open the dialog"]
    if not page.evaluate(inside):
        out.append("the focus does not move into the video dialog")
    if not page.evaluate("() => (document.getElementById(document.querySelector('dialog.vd').getAttribute('aria-labelledby')) || {}).textContent"):
        out.append("the video dialog has no title")
    unnamed = page.evaluate("() => Array.from(document.querySelectorAll('dialog.vd button')).filter((b) => !(b.getAttribute('aria-label') || b.textContent.trim())).length")
    if unnamed:
        out.append(f"{unnamed} buttons in the video dialog have no name")
    for key in ["Tab"] * 6 + ["Shift+Tab"] * 6:
        page.keyboard.press(key)
        if not page.evaluate(inside):
            out.append(f"{key} leaves the video dialog")
            break
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)
    if page.evaluate("() => document.querySelector('dialog.vd').open"):
        return out + ["Escape does not close the video dialog"]
    if not page.evaluate("() => document.activeElement && document.activeElement.classList.contains('qt-video')"):
        out.append("the focus does not come back to the video tool")
    page.route(re.compile(r"youtube|ytimg|googlevideo"), lambda route: route.abort())
    tool.focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(300)
    page.locator("dialog.vd .vd-poster").focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(300)
    if not page.evaluate("() => { const f = document.querySelector('dialog.vd iframe'); return !!(f && f.title.trim()); }"):
        out.append("play does not make a titled player")
    page.locator("dialog.vd .vd-close").focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(200)
    if page.evaluate("() => !!document.querySelector('dialog.vd iframe') || document.querySelector('dialog.vd').open"):
        out.append("the close button does not close the dialog and remove the player")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("site", nargs="?", default="site")
    ap.add_argument("--only", default=DEFAULT_PAGES, help="check the pages whose path matches this regex")
    ap.add_argument("--browser", help="path to a Chromium executable")
    ap.add_argument("--offline", action="store_true", help="ignore errors of external scripts")
    ap.add_argument("--route", action="append", default=[], metavar="REGEX=FILE", help="serve requests matching REGEX from a local file")
    ap.add_argument("--local-cdn", action="store_true", help="--offline with the CDN copies of .cache/cdn (tools/dev_setup.sh)")
    args = ap.parse_args(argv)
    if args.local_cdn:
        args.offline = True
        args.route += local_cdn_routes()

    from playwright.sync_api import sync_playwright

    site = Path(args.site).resolve()
    if not site.is_dir():
        print(f"site directory not found: {site}")
        return 1
    pages = sorted(p.relative_to(site).as_posix() for p in site.rglob("index.html") if re.search(args.only, p.relative_to(site).as_posix())
                   and 'http-equiv="refresh"' not in p.read_text(encoding="utf-8"))   # not the moved pages' redirects
    if args.only == DEFAULT_PAGES:      # and the first question page with a tutorial video, if any
        video = next((p.relative_to(site).as_posix() for p in sorted((site / "questions").rglob("index.html"))
                      if 'class="qt-btn qt-video"' in p.read_text(encoding="utf-8")), None)
        if video and video not in pages:
            pages.append(video)
    server, base = serve(site)
    failures = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.browser) if args.browser else pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1, service_workers="block")
        for spec in args.route:
            pattern, file = spec.split("=", 1)
            ctx.route(re.compile(pattern), functools.partial(lambda file, route: route.fulfill(path=file), file))
        for rel in pages:
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            try:
                page.goto(base + rel[: -len("index.html")], wait_until="networkidle", timeout=60_000)
            except Exception as e:
                errors.append(f"load: {e}")
            stops, problems = walk(page)
            problems += drawer_keys(page)
            keys = press_keys(page) if re.search(QUESTION, rel) else []
            if re.search(QUESTION, rel):
                keys += textarea_keys(ctx, base + rel[: -len("index.html")])
            if page.locator(".question-tools .qt-video").count():
                keys += video_keys(page)
            if page.locator(".question-filter").count():
                keys += filter_keys(page)
            if args.offline:
                errors = [e for e in errors if not re.search(r"https?://(?!127\.0\.0\.1)", e)]
            problems += keys + [f"script error: {e[:160]}" for e in errors]
            failures += bool(problems)
            print(f"{'FAIL' if problems else 'ok':4}  {rel[: -len('index.html')] or '/'}  {stops} tab stops{', the keys pressed' if keys == [] and re.search(QUESTION, rel) else ''}")
            for p in problems:
                print(f"        {p}")
            page.close()
        browser.close()
    server.shutdown()
    print(f"{len(pages)} pages walked with the keyboard at {WIDTH} px, {failures} with problems")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
