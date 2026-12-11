// kinds: pancake
//   pancake                0090        a stack of pancakes to sort by flips (n from 3 to 8, or burnt pancakes up to 6): a click on a pancake turns it and every one above it over (the turn animated); a movie that plays the flips of a shortest sorting (a BFS from the sorted stack over every stack of n) or of the simple algorithm, from whatever stack is on the plate, step by step with the playback row and a note that says why each flip; the steps-and-code panel lights the algorithm's step and its lines; the flips counted against the fewest, a hint that marks the movie's next flip, the broken adjacencies counted (a lower bound), a random stack; burnt pancakes show their burnt side as a thick edge
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests (tests/0090 compares them with tools/figures/q0090.py and
// with the page's code).
(() => {
  const { answer, autoplay, explain, ltr, speedSel } = dvqExplorers.lib;
  const NB = " ";

  // --- the model ------------------------------------------------------------------------------

  // a stack is an array, its first item the top; a burnt pancake is a signed size, negative
  // when its burnt side faces up
  const pkFlip = (s, k, burnt) => s.slice(0, k).reverse().map((x) => (burnt ? -x : x)).concat(s.slice(k));
  const K0 = (burnt) => (burnt ? 1 : 2);   // a flip of one changes nothing on a plain stack
  // the fewest flips that sort every stack of n: a BFS from the sorted stack (a flip is its
  // own inverse), as { "3,1,2": d }
  const pkDist = (n, burnt) => {
    const start = Array.from({ length: n }, (_, i) => i + 1);
    const dist = { [start.join(",")]: 0 }, queue = [start];
    for (let h = 0; h < queue.length; h++) {
      const s = queue[h], d = dist[s.join(",")] + 1;
      for (let k = K0(burnt); k <= n; k++) {
        const t = pkFlip(s, k, burnt), key = t.join(",");
        if (!(key in dist)) { dist[key] = d; queue.push(t); }
      }
    }
    return dist;
  };
  // the k of a flip one closer to sorted (the smallest such k), or 0 when sorted
  const pkNext = (s, dist, burnt) => {
    const d = dist[s.join(",")];
    if (!d) return 0;
    for (let k = K0(burnt); k <= s.length; k++) if (dist[pkFlip(s, k, burnt).join(",")] === d - 1) return k;
    return 0;
  };
  // a shortest sorting: [k, ...]
  const pkBest = (s, dist, burnt) => {
    const out = [];
    for (let k = pkNext(s, dist, burnt); k; k = pkNext(s, dist, burnt)) { s = pkFlip(s, k, burnt); out.push(k); }
    return out;
  };
  // the simple algorithm of parts A and C (simple_sort, burnt_simple), its flips with their
  // reasons: { k: the flip, why: "up" | "turn" | "down", cake: the pancake of the round, p: its
  // place when the round began, skip: the pancakes found in place just before }. It looks
  // only at the stack, so the plan from a stack it reached is the rest of its plan.
  const pkSimplePlan = (s, burnt) => {
    const out = [];
    let skip = [];
    for (let k = s.length; k >= K0(burnt); k--) {
      const p = s.findIndex((x) => Math.abs(x) === k);
      if (p === k - 1 && (!burnt || s[p] > 0)) { skip.push(k); continue; }
      const flip = (f, why) => { out.push({ k: f, why, cake: k, p, skip }); skip = []; s = pkFlip(s, f, burnt); };
      if (p > 0) flip(p + 1, "up");
      if (burnt && s[0] > 0) flip(1, "turn");
      flip(k, "down");
    }
    return out;
  };
  // the broken adjacencies of the first follow-up: neighbours that are not consecutive sizes,
  // the plate counted as n + 1 under the stack (burnt: b - a !== 1, so the signs count too). A
  // flip changes only the pair at its cut, so it is a lower bound on the flips left
  const pkBreaks = (s, burnt) => {
    const t = s.concat([s.length + 1]);
    let out = 0;
    for (let i = 0; i + 1 < t.length; i++) if (burnt ? t[i + 1] - t[i] !== 1 : Math.abs(t[i + 1] - t[i]) !== 1) out++;
    return out;
  };
  // "3,1,5,4,2" -> the stack, or null unless it is 1..n once each (signed only when burnt)
  const pkParse = (text, burnt) => {
    const parts = String(text).split(/[\s,]+/).filter(Boolean);
    if (!parts.length || parts.length > 8 || parts.some((p) => !/^-?\d+$/.test(p))) return null;
    const s = parts.map(Number), n = s.length;
    if (!burnt && s.some((x) => x < 0)) return null;
    const seen = new Set(s.map(Math.abs));
    return seen.size === n && [...seen].every((v) => v >= 1 && v <= n) ? s : null;
  };
  const cache = {};
  const distOf = (n, burnt) => (cache[`${n}${burnt ? "b" : "p"}`] ||= pkDist(n, burnt));
  // the page's start for a size: plain, the first of the hardest stacks; burnt, the sorted
  // stack with every burnt side up (the hardest one up to 7)
  const pkHardest = (n, burnt) => {
    if (burnt) return Array.from({ length: n }, (_, i) => -(i + 1));
    const dist = distOf(n, false), worst = Math.max(...Object.values(dist));
    const keys = Object.keys(dist).filter((k) => dist[k] === worst).map((k) => k.split(",").map(Number));
    keys.sort((a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] - b[i]; return 0; });
    return keys[0];
  };

  // --- the box --------------------------------------------------------------------------------

  const N_MIN = 3, N_MAX = 8, BURNT_MAX = 6;
  const stackWords = (s) => `<code>[${s.join(`,${NB}`)}]</code>`;   // no-break spaces: it never wraps
  const words = (xs) => (xs.length === 1 ? ltr(xs[0]) : `${xs.slice(0, -1).map(ltr).join(", ")} ו-${ltr(xs[xs.length - 1])}`);
  const tops = (k) => (k === 1 ? "את העליון לבד" : `את ${ltr(k)} העליונים`);

  // the steps of the panel, per movie, and the code each one shows (the filename's last word)
  const STEPS = {
    bfs: [
      `חיפוש BFS אחד מהערימה הממוינת נותן לכל ערימה את המרחק שלה${NB}: הכי מעט הפיכות שממיינות אותה.`,
      `בערימה במרחק ${ltr("d")} בודקים את ההפיכות לפי הסדר, ומחפשים אחת שמביאה לערימה במרחק ${ltr("d − 1")}. תמיד יש כזו, כי ה-BFS הגיע לערימה משם.`,
      `הסרטון בוחר את ה-${ltr("k")} הקטן ביותר כזה, והופך את ${ltr("k")} העליונים.`,
      "במרחק 0 הערימה ממוינת, ומספר ההפיכות שווה למרחק שהיה בהתחלה.",
    ],
    simple: [
      `מהגדול לקטן${NB}: ${ltr("k = n, n − 1, ..., 2")}. כל מה שמתחת למקום של ${ltr("k")} כבר מסודר.`,
      `אם ${ltr("k")} כבר במקומו, מדלגים עליו.`,
      `מעלים${NB}: אם ${ltr("k")} לא בראש, הפיכה של ${ltr("p + 1")} מעלה אותו לראש.`,
      `מורידים${NB}: הפיכה של ${ltr("k")} מורידה אותו למקומו, מעל המסודרים.`,
      `בסוף הסיבובים הערימה ממוינת${NB}: לכל היותר ${ltr("2n − 3")} הפיכות.`,
    ],
    burnt: [
      `מהגדול לקטן${NB}: ${ltr("k = n, n − 1, ..., 1")}. כל מה שמתחת למקום של ${ltr("k")} כבר מסודר, עם הצד השרוף למטה.`,
      `אם ${ltr("k")} כבר במקומו והצד השרוף שלו למטה, מדלגים עליו.`,
      `מעלים${NB}: אם ${ltr("k")} לא בראש, הפיכה של ${ltr("p + 1")} מעלה אותו לראש.`,
      `מכוונים${NB}: אם בראש הצד השרוף שלו למטה, הפיכה של העליון לבד הופכת אותו.`,
      `מורידים${NB}: הפיכה של ${ltr("k")} מורידה אותו למקומו, והוא מתהפך ומגיע עם הצד השרוף למטה.`,
      `בסוף הסיבובים הערימה ממוינת${NB}: לכל היותר ${ltr("3n − 2")} הפיכות.`,
    ],
  };

  const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
  // the lines of each step in the page's code, from 1 (Python, SystemVerilog)
  const LINES = {
    bfsStart: { py: range(6, 15), sv: [9, 10, 11, 12, 13, 17, 18, 19, 20, 21, 22, 23] },
    bfsWalk: { py: [27, 28, 29, 30], sv: [] },
    bfsEnd: { py: [27, 31], sv: [] },
    burntBfsStart: { py: range(27, 36), sv: [] },
    simple: { start: { py: [9, 10], sv: [13, 14] }, skip: { py: [12, 13], sv: [16] }, up: { py: [10, 11, 14, 15, 16], sv: [14, 15, 17, 18, 19] },
      down: { py: [17, 18], sv: [21, 22] }, end: { py: [19], sv: [24] } },
    burnt: { start: { py: [9, 10], sv: [14, 15] }, skip: { py: [12, 13], sv: [17] }, up: { py: [10, 11, 14, 15, 16], sv: [15, 16, 18, 19, 20] },
      turn: { py: [17, 18, 19], sv: [22, 23, 24] }, down: { py: [20, 21], sv: [26, 27] }, end: { py: [22], sv: [29] } },
  };
  const join = (...ls) => ({ py: ls.flatMap((l) => l.py), sv: ls.flatMap((l) => l.sv) });
  const reducedMotion = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

  const pancakeView = () => ({
    mount(box) {
      const burnt0 = box.dataset.burnt === "1";
      const page = pkParse(box.dataset.stack || "", burnt0);
      const n0 = page ? page.length : Math.min(Math.max(Number(box.dataset.n) || 5, N_MIN), burnt0 ? BURNT_MAX : N_MAX);
      const st = { burnt: burnt0, start: page || pkHardest(n0, burnt0), flips: [], hint: 0, movie: "bfs" };
      const sizes = Array.from({ length: N_MAX - N_MIN + 1 }, (_, i) => N_MIN + i);
      box.dvqOwnPlace = true;   // an undo is a step back and a flip a step on: the counter keeps its own place
      box.innerHTML =
        `<div class="ex-controls">` +
        `<label><span>פנקייקים</span><select class="pk-n" aria-label="כמה פנקייקים בערימה">${sizes.map((n) => `<option value="${n}">${n}</option>`).join("")}</select></label>` +
        `<label><span>סוג</span><select class="pk-mode" aria-label="פנקייקים רגילים או שרופים"><option value="0">רגילים</option><option value="1">שרופים</option></select></label>` +
        `<button type="button" class="md-button pk-rand">הגרלה</button>` +
        `</div>` +
        `<div class="ex-controls">` +
        `<label><span>הסרטון</span><select class="pk-movie" aria-label="מה הסרטון מנגן"><option value="bfs">הדרך הקצרה ביותר</option><option value="simple">האלגוריתם הפשוט</option></select></label>` +
        `<button type="button" class="md-button pk-hintb">רמז</button>` +
        `</div>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button ex-start">מההתחלה</button>` +
        `<button type="button" class="md-button ex-prev">ביטול ההפיכה האחרונה</button>` +
        `<button type="button" class="md-button md-button--primary ex-next">ההפיכה הבאה בסרטון</button>` +
        `<button type="button" class="md-button ex-end">עד הסוף</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` + speedSel(1800, 1100, 550) +
        `<span class="ex-pos"></span></div>` +
        `<p class="ex-summary pk-sum" aria-live="polite"></p>` +
        `<div class="pk-stack" role="group" aria-label="הערימה, מלמעלה למטה. לחיצה על פנקייק הופכת אותו ואת כל מה שמעליו"></div>` +
        `<span class="viz-legend"><span><i class="pk-key-cake"></i>פנקייק, רחב כמו הגודל שלו</span>` +
        `<span class="pk-burntkey"><i class="pk-key-burnt"></i>הצד השרוף</span>` +
        `<span><i class="pk-key-flip"></i>ההפיכה האחרונה</span><span><i class="pk-key-hint"></i>ההפיכה הבאה (רמז)</span></span>` +
        `<p class="pk-note"></p>`;
      const show = explain(box, `הסבר${NB}: האלגוריתם צעד אחרי צעד, והקוד`);
      answer(box, NB); answer(box, null);           // the answer line keeps its place from the first step
      const $ = (q) => box.querySelector(q);
      const play = $(".ex-play"), speed = $(".ex-speed");
      const n = () => st.start.length;
      const after = (flips) => flips.reduce((s, k) => pkFlip(s, k, st.burnt), st.start);
      const now = () => after(st.flips);
      const dist = () => distOf(n(), st.burnt);
      const dOf = (s) => dist()[s.join(",")];
      // the movie's flips from a stack: the shortest sorting, or the simple algorithm
      const plan = (s) => (st.movie === "simple" ? pkSimplePlan(s, st.burnt).map((f) => f.k) : pkBest(s, dist(), st.burnt));
      let tick = 0;   // the time of the last redraw, for the length of the turn's animation

      // why the last flip: the note, the lit steps, the lines and the variables of the panel
      const story = (s, fut) => {
        const used = st.flips.length, B = st.burnt, d = dOf(s);
        const steps = st.movie === "bfs" ? STEPS.bfs : B ? STEPS.burnt : STEPS.simple;
        const code = st.movie === "bfs" && !B ? "pancake_distances" : B ? "burnt_simple" : "simple_sort";
        const next = fut.length ? ` הבא בסרטון${NB}: הופכים ${tops(fut[0])}.` : "";
        const sorted = !fut.length;
        if (!used) {
          const intro = st.movie === "bfs"
            ? `ה-BFS נותן לה מרחק ${ltr(d)}, ולכן אפשר למיין אותה ב-${ltr(d)} הפיכות ולא בפחות. הסרטון בוחר בכל צעד את ה-k הקטן ביותר שמקטין את המרחק ב-1.`
            : `האלגוריתם הפשוט יעשה עליה ${ltr(fut.length)} הפיכות, וה-BFS אומר שהמינימום ${ltr(d)}.`;
          const note = `הערימה ${stackWords(s)}, מלמעלה למטה${B ? ". מספר שלילי הוא פנקייק שהצד השרוף שלו למעלה" : ""}. ${sorted ? "היא כבר ממוינת." : `${intro}${next}`}`;
          if (st.movie === "bfs") {
            return { note, steps, code, lit: sorted ? [1, 4] : [1], lines: B ? LINES.burntBfsStart : LINES.bfsStart,
              vars: [ltr(`s = [${s.join(", ")}]`), ltr(`dist[s] = ${d}`)].join(" · ") };
          }
          const L = B ? LINES.burnt : LINES.simple;
          return { note, steps, code, lit: [1], lines: L.start, vars: [ltr(`s = [${s.join(", ")}]`), ltr(`flips = ${fut.length}`)].join(" · ") };
        }
        const k = st.flips[used - 1], from = after(st.flips.slice(0, -1)), d0 = dOf(from);
        const head = `הפיכה ${ltr(used)}${NB}: הופכים ${tops(k)}.`;
        const dvar = ltr(`dist: ${d0} → ${d}`);
        let why = "", lit = [], lines = { py: [], sv: [] }, vars = "";
        if (!d0) {
          why = `הערימה כבר הייתה ממוינת, וכל הפיכה רק מרחיקה ממנה${NB}: המרחק עלה ל-${ltr(d)}. הסרטון ממשיך מהערימה החדשה.`;
          vars = [ltr(`k = ${k}`), dvar, ltr(`s = [${s.join(", ")}]`)].join(" · ");
        } else if (st.movie === "bfs") {
          const best = pkNext(from, dist(), B);
          if (d === d0 - 1 && k === best) {
            const tried = range(K0(B), k - 1);
            why = `המרחק ירד מ-${ltr(d0)} ל-${ltr(d)}.` + (tried.length
              ? ` הפיכה של ${words(tried)} לא הייתה מקרבת, ולכן ${ltr(k)} הוא ה-k הקטן ביותר שמקרב.` : " זו ההפיכה הקטנה ביותר שאפשר, והיא מקרבת.");
            lit = [2, 3];
            lines = B ? { py: [], sv: [] } : LINES.bfsWalk;
          } else if (d === d0 - 1) {
            why = `גם היא מקרבת${NB}: המרחק ירד מ-${ltr(d0)} ל-${ltr(d)}. הסרטון היה בוחר בהפיכה של ${ltr(best)}, הקטנה ביותר שמקרבת.`;
            lit = [2];
          } else {
            why = `ההפיכה הזו לא מקרבת${NB}: המרחק ${d > d0 ? `עלה מ-${ltr(d0)} ל-${ltr(d)}` : `נשאר ${ltr(d)}`}. הסרטון היה הופך ${tops(best)}, ומכאן הוא ממשיך מהערימה החדשה.`;
          }
          if (sorted) { lit.push(4); if (!B) lines = join(lines, LINES.bfsEnd); }
          vars = [ltr(`k = ${k}`), dvar, ltr(`s = [${s.join(", ")}]`)].join(" · ");
        } else {
          const L = B ? LINES.burnt : LINES.simple;
          // the algorithm's flip before flip j of the history (from 0): it looks only at the stack
          const simpleAt = (j) => pkSimplePlan(after(st.flips.slice(0, j)), B)[0];
          const f = simpleAt(used - 1);
          if (f && f.k === k) {
            // back to the first flip of this round: its p and its skips are the round's
            let j0 = used - 1;
            for (let g = j0 > 0 ? simpleAt(j0 - 1) : null; g && g.k === st.flips[j0 - 1] && g.cake === f.cake; g = j0 > 0 ? simpleAt(j0 - 1) : null) j0--;
            const first = simpleAt(j0), before = j0 > 0 ? simpleAt(j0 - 1) : null;
            const prevCake = before && before.k === st.flips[j0 - 1] ? before.cake : Infinity;
            const opens = j0 === used - 1, skip = opens ? first.skip.filter((x) => x < prevCake) : [];
            const skipped = skip.length ? (skip.length === 1 ? `הפנקייק ${ltr(skip[0])} כבר במקומו` : `הפנקייקים ${words(skip)} כבר במקומם`) +
              `${B ? ", עם הצד השרוף למטה" : ""}, ולכן מדלגים ${skip.length === 1 ? "עליו" : "עליהם"}. ` : "";
            const round = `הסיבוב של ${ltr(f.cake)}${NB}: `;
            if (f.why === "up") why = `${skipped}${round}הוא במקום ${ltr(first.p + 1)} מלמעלה, ולכן ההפיכה מעלה אותו לראש${B ? ", והופכת אותו" : ""}.`;
            else if (f.why === "turn") why = `${skipped}${round}${opens ? "הוא כבר היה בראש, אבל " : "הוא בראש, אבל "}הצד השרוף שלו למטה. הפיכה של העליון לבד מעלה את הצד השרוף, כדי שבירידה הוא יתהפך שוב ויגיע עם הצד השרוף למטה.`;
            else {
              why = `${skipped}${round}${opens ? `הוא כבר היה בראש${B ? " עם הצד השרוף למעלה" : ""}. ` : ""}הפיכה של ${ltr(k)} מורידה אותו מהראש למקום ${ltr(f.cake)} מלמעלה${B ? ", עם הצד השרוף למטה" : ""}, מעל מה שכבר מסודר.`;
            }
            const stepOf = { up: 3, turn: 4, down: B ? 5 : 4 };
            lit = [...(skip.length ? [2] : []), stepOf[f.why]];
            lines = join(skip.length ? L.skip : { py: [], sv: [] }, L[f.why]);
            vars = [ltr(`k = ${f.cake}`), ltr(`p = ${first.p}`), ltr(`flip(s, ${k})`), ltr(`s = [${s.join(", ")}]`)].join(" · ");
          } else {
            why = `ההפיכה הזו לא של האלגוריתם הפשוט, שהיה הופך ${tops(f.k)}. מכאן הוא ממשיך מהערימה החדשה.`;
            vars = [ltr(`flip(s, ${k})`), ltr(`s = [${s.join(", ")}]`)].join(" · ");
          }
          if (sorted) { lit.push(B ? 6 : 5); lines = join(lines, L.end); }
          vars += ` · ${dvar}`;
        }
        const note = `${head} ${why} עכשיו ${stackWords(s)}${sorted ? ", ממוינת." : "."}${next}`;
        return { note, steps, code, lit, lines, vars };
      };

      const draw = (turned = 0) => {
        const s = now(), N = n(), fut = plan(s), used = st.flips.length, last = used ? st.flips[used - 1] : 0;
        // where each pancake was, for the animation of the turn
        const was = {};
        if (turned) box.querySelectorAll(".pk-cakeb").forEach((b) => { was[b.dataset.v] = b.getBoundingClientRect().top; });
        $(".pk-n").value = String(N);
        $(".pk-mode").value = st.burnt ? "1" : "0";
        $(".pk-movie").value = st.movie;
        [...$(".pk-n").options].forEach((o) => { o.disabled = st.burnt && Number(o.value) > BURNT_MAX; });
        $(".pk-burntkey").style.display = st.burnt ? "" : "none";   // the legend span is a flex item: [hidden] would not hide it
        const rows = s.map((v, i) => {
          const size = Math.abs(v), w = 30 + (70 * size) / N;
          const cls = ["pk-row"];
          if (i < last) cls.push("is-flip");
          if (st.hint && i === st.hint - 1) cls.push("is-hint");
          const side = st.burnt ? (v > 0 ? " pk-down" : " pk-up") : "";
          const dis = !st.burnt && i === 0 ? " disabled" : "";
          const name = i === 0 ? (st.burnt ? "הפיכה של העליון לבד" : "העליון, הפיכה שלו לבד לא משנה כלום")
            : `הפיכה של ${i + 1} העליונים, עד הפנקייק ${size}`;
          const sideWord = st.burnt ? (v > 0 ? ", הצד השרוף למטה" : ", הצד השרוף למעלה") : "";
          return `<div class="${cls.join(" ")}"><button type="button" class="pk-cakeb${side}" data-k="${i + 1}" data-v="${size}" style="width:${w.toFixed(1)}%"${dis} aria-label="${size}${sideWord}. ${name}">${size}</button></div>`;
        });
        $(".pk-stack").innerHTML = rows.join("") + `<div class="pk-platebar" aria-hidden="true"></div>`;
        box.querySelectorAll(".pk-cakeb").forEach((b) => b.addEventListener("click", () => {
          stop();
          st.flips = st.flips.concat([Number(b.dataset.k)]); st.hint = 0;
          draw(Number(b.dataset.k));
          const again = box.querySelector(`.pk-cakeb[data-k="${b.dataset.k}"]`);
          if (again && !again.disabled) again.focus();
        }));
        // the turn: the pancakes it moved slide from their old places, turning over on the way
        const t0 = performance.now(), gap = t0 - tick;
        tick = t0;
        if (turned && !reducedMotion()) {
          const ms = Math.max(160, Math.min(520, (play.textContent === "עצירה" ? Number(speed.value) : gap) * 0.55));
          box.querySelectorAll(".pk-cakeb").forEach((b) => {
            if (Number(b.dataset.k) > turned || !(b.dataset.v in was) || typeof b.animate !== "function") return;
            const dy = was[b.dataset.v] - b.getBoundingClientRect().top;
            b.animate([{ transform: `translateY(${dy.toFixed(1)}px) scaleY(-1)` }, { transform: "translateY(0) scaleY(1)" }],
              { duration: ms, easing: "cubic-bezier(.3,.7,.3,1)" });
          });
        }
        const left = dOf(s), start = dOf(st.start);
        $(".ex-pos").textContent = `הפיכה ${used} מתוך ${used + fut.length}`;
        $(".ex-prev").disabled = $(".ex-start").disabled = !used;
        $(".ex-next").disabled = $(".ex-end").disabled = !fut.length;
        $(".pk-hintb").disabled = !fut.length;
        $(".pk-sum").innerHTML = `הפיכות${NB}: ${ltr(used)}. מכאן צריך לפחות ${ltr(left)}, ומההתחלה המינימום הוא ${ltr(start)}. שכנויות שבורות${NB}: ${ltr(pkBreaks(s, st.burnt))}.`;
        const told = story(s, fut);
        $(".pk-note").innerHTML = st.hint ? `רמז${NB}: הסרטון הופך עכשיו ${tops(st.hint)}, הפנקייק המסומן. ${told.note}` : told.note;
        show({ code: told.code, steps: told.steps, lit: told.lit, lines: told.lines, vars: told.vars });
        if (!fut.length) {
          const how = used === start ? "זה המינימום." : used < start ? "" : `המינימום${NB}: ${ltr(start)}.`;
          answer(box, used ? `ממוין אחרי ${ltr(used)} הפיכות. ${how}` : "הערימה כבר ממוינת.", ".pk-sum");
        } else answer(box, null);
      };
      const forward = () => {
        const fut = plan(now());
        if (!fut.length) return;
        st.flips = st.flips.concat([fut[0]]); st.hint = 0;
        draw(fut[0]);
      };
      const stop = autoplay(play, speed, { step: forward, done: () => !plan(now()).length, restart: () => { st.flips = []; st.hint = 0; draw(); } });
      const restart = (start, burnt) => { stop(); st.start = start; st.burnt = burnt; st.flips = []; st.hint = 0; draw(); };
      $(".pk-n").addEventListener("change", () => {
        const N = Math.min(Number($(".pk-n").value) || 5, st.burnt ? BURNT_MAX : N_MAX);
        restart(pkHardest(N, st.burnt), st.burnt);
      });
      $(".pk-mode").addEventListener("change", () => {
        const burnt = $(".pk-mode").value === "1";
        restart(pkHardest(Math.min(n(), burnt ? BURNT_MAX : N_MAX), burnt), burnt);
      });
      $(".pk-movie").addEventListener("change", () => { stop(); st.movie = $(".pk-movie").value === "simple" ? "simple" : "bfs"; st.hint = 0; draw(); });
      $(".pk-hintb").addEventListener("click", () => { st.hint = plan(now())[0] || 0; draw(); });
      $(".ex-start").addEventListener("click", () => { stop(); st.flips = []; st.hint = 0; draw(); });
      $(".ex-prev").addEventListener("click", () => {
        stop();
        if (!st.flips.length) return;
        const k = st.flips[st.flips.length - 1];
        st.flips = st.flips.slice(0, -1); st.hint = 0;
        draw(k);
      });
      $(".ex-next").addEventListener("click", () => { stop(); forward(); });
      $(".ex-end").addEventListener("click", () => { stop(); st.flips = st.flips.concat(plan(now())); st.hint = 0; draw(); });
      $(".pk-rand").addEventListener("click", () => {
        const N = n();
        let s;
        do {
          s = Array.from({ length: N }, (_, i) => i + 1);
          for (let i = N - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [s[i], s[j]] = [s[j], s[i]]; }
          if (st.burnt) s = s.map((v) => (Math.random() < 0.5 ? -v : v));
        } while (!distOf(N, st.burnt)[s.join(",")]);
        restart(s, st.burnt);
      });
      // the start and the flips ride in the link: "3.1.5.4.2_3.5" (after the size, the kind and the movie)
      box.dvqExtra = {
        get: () => `${st.start.join(".")}_${st.flips.join(".")}`,
        set: (text) => {
          const r = /^(-?\d+(?:\.-?\d+)*)_((?:\d+(?:\.\d+)*)?)$/.exec(text);
          if (!r) return false;
          const start = pkParse(r[1].replace(/\./g, ","), st.burnt);
          const flips = r[2] ? r[2].split(".").map(Number) : [];
          if (!start || start.length !== n() || flips.length > 200 || flips.some((k) => k < K0(st.burnt) || k > start.length)) return false;
          stop();
          st.start = start; st.flips = flips; st.hint = 0;
          draw();
          return true;
        },
      };
      draw();
    },
  });

  dvqExplorers.register({
    views: { pancake: pancakeView },
    help: {
      pancake: "לוחצים על פנקייק כדי להפוך אותו ואת כל מה שמעליו. הסרטון מנגן מהערימה שעל הצלחת את ההפיכות של הדרך הקצרה ביותר (BFS מהערימה הממוינת על כל הערימות) או של האלגוריתם הפשוט : \"ההפיכה הבאה בסרטון\" מתקדמת הפיכה אחת, \"הפעלה\" מנגנת עד הסוף, \"ביטול ההפיכה האחרונה\" חוזר אחורה, ו\"מההתחלה\" חוזר לערימה שהתחלתם בה. אפשר לעצור בכל רגע, להפוך פנקייק בעצמכם, והסרטון ממשיך מהערימה החדשה. מתחת לערימה, הסבר של ההפיכה האחרונה, ובחלונית ההסבר השלב של האלגוריתם והשורות שלו בקוד. התיבה סופרת הפיכות מול המינימום, וסופרת שכנויות שבורות, זוגות סמוכים שאינם גדלים עוקבים (הצלחת היא n + 1) : הפיכה משנה את המספר הזה לכל היותר ב-1, ולכן הוא חסם תחתון. \"רמז\" מסמן את ההפיכה הבאה של הסרטון, ו\"הגרלה\" נותנת ערימה חדשה. בפנקייקים שרופים, הפס העבה הוא הצד השרוף, וצריך שכולם יהיו למטה.",
    },
    cols: { pancake: {} },   // the stack and the note of the flip beside the steps-and-code panel
    models: { pkFlip, pkDist, pkNext, pkBest, pkSimplePlan, pkBreaks, pkParse, pkHardest },
  });
})();
