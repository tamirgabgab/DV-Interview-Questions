// kinds: letterdiv
//   letterdiv              0117        a long division in letters (data-part a or b): the reader gives the letters digits and every subtraction column and product that is known turns right or wrong, with a hint for the next step; or the page's deduction is walked step by step
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests.
(() => {
  const { autoplay, speedSel } = dvqExplorers.lib, NB = "\u00a0";
  const eq = (s) => `<bdo dir="ltr">${s}</bdo>`;
  // The dividend, the divisor, the quotient and the rows, as Hebrew words (the last letter is
  // the leading digit), and the deduction: the subtractions a step looks at with their
  // columns (0 is the units) and the columns known to have lent, what it finds, and why.
  // The same as WORDS and STEPS in tools/figures/q0117.py.
  const PUZZLES = {
    a: {
      words: "העיתים צוק וצה וגצע עגוע צקתע ההות וקית קוו".split(" "),
      steps: [
        { at: [[2, [3, 2], []]], found: { י: 0 }, text: `חיסור 3${NB}: באלפים ${eq("ת − ת = 0")}, ולכן המאות לא לוו. במאות ${eq("ו − י = ו")}, כלומר ${eq("י = 0")}.` },
        { at: [[0, [0], [1]]], found: {}, text: `חיסור 1, אחדות${NB}: מחסירים ו מ-0, ולכן לווים 10${NB}: ${eq("10 − ו = ג")}, כלומר ${eq("ו + ג = 10")}.` },
        { at: [[0, [1], [1, 2]]], found: { ת: 1 }, text: `חיסור 1, עשרות${NB}: ${eq("ת − 1 − ג")} מסתיים ב-ו. בלי הלוואה ת הייתה 11, ולכן לוו 10 ויוצא ${eq("ת = 1")}.` },
        { at: [[1, [2, 1], []]], found: { ו: 2, ג: 8 }, text: `חיסור 2, מאות${NB}: מ-ו מחסירים 1, ואולי עוד 1, ונשאר 1. לכן ו היא 2 או 3. אם היא 3, אז ג היא 7 והעשרות דורשות ק גדולה מ-9. לכן ${eq("ו = 2")} ו-${eq("ג = 8")}, ו-ק היא 5 או 6.` },
        { at: [[2, [1, 0], []]], found: { ה: 7, ק: 5 }, text: `חיסור 3, אחדות${NB}: ${eq("ה − 2 = ק")}, בלי הלוואה. אם ק היא 6, אז ה היא 8, וזו כבר ג. לכן ${eq("ק = 5")} ו-${eq("ה = 7")}.` },
        { at: [[1, [0], [1]], [0, [2], [1, 2, 3]]], found: { ע: 3, צ: 6 }, text: `חיסור 2, אחדות${NB}: ${eq("10 + ע − צ = 7")}. חיסור 1, מאות${NB}: ${eq("10 − 1 − צ = ע")}. ההפרש הוא 3 והסכום הוא 9, ולכן ${eq("ע = 3")} ו-${eq("צ = 6")}.` },
        { at: [[0, [3], [1, 2, 3]]], found: { ם: 4 }, text: `חיסור 1, אלפים${NB}: ${eq("ם − 1 − 3 = 0")}, ולכן ${eq("ם = 4")}. כל האותיות נמצאו, והספרה החסרה היא 9.` },
      ],
    },
    b: {
      words: "אייזנקוט גדי דגדאט גדי זאקא קינו ייגי נגזי יוטג דגקא אדגי נגזי נקג".split(" "),
      steps: [
        { at: [], found: { ט: 1 }, text: `המכפלה הראשונה שווה למחלק, ולכן הספרה הראשונה של המנה היא 1${NB}: ${eq("ט = 1")}.` },
        { at: [[2, [3, 2], []]], found: { ז: 0 }, text: `חיסור 3${NB}: באלפים ${eq("י − י = 0")}, ולכן המאות לא לוו. במאות ${eq("ג − ז = ג")}, כלומר ${eq("ז = 0")}.` },
        { at: [[0, [1], [1, 2]]], found: { ד: 9 }, text: `חיסור 1, עשרות${NB}: מתחילים מ-ק ומסיימים ב-ק, ולכן הוחסרו 0 או 10. ד היא לא 0, ולכן הוחסרו 10${NB}: ד ועוד 1 שהולווה. יוצא ${eq("ד = 9")}.` },
        { at: [[3, [0], [1]]], found: { י: 8 }, text: `חיסור 4, אחדות${NB}: מחסירים 9 ומקבלים 9. בלי הלוואה י הייתה 18, ולכן לוו 10${NB}: ${eq("י = 8")}.` },
        { at: [[2, [1, 0], []], [3, [1], [1, 2]]], found: { ג: 7, ו: 5, נ: 3 }, text: `חיסור 3, עשרות${NB}: ג היא 7 או 6. חיסור 4, עשרות${NB}: ו היא הספרה האחרונה של ${eq("2 · ג + 1")}, כלומר 5 או 3. אם ג היא 6, האחדות של חיסור 3 דורשות ש-נ תהיה 15. לכן ${eq("ג = 7")}, ${eq("ו = 5")} ו-${eq("נ = 3")}.` },
        { at: [[0, [0], [1, 2]]], found: { א: 6 }, text: `חיסור 1, אחדות${NB}: לוו 10, ולכן ${eq("10 + 3 − 7 = א")}, כלומר ${eq("א = 6")}.` },
        { at: [[4, [1, 0], []]], found: { ק: 2 }, text: `חיסור 5${NB}: באחדות ${eq("6 − 3 = 3")}, בלי הלוואה. בעשרות ${eq("9 − 7 = ק")}, ולכן ${eq("ק = 2")}. כל האותיות נמצאו, והספרה החסרה היא 4.` },
      ],
    },
  };
  const rev = (w) => [...w].reverse().join("");
  // The division as it is written: every word with the leading digit first.
  const ldParts = (part) => {
    const [n, d, q, ...r] = PUZZLES[part].words.map(rev), first = n.length - q.length + 1;
    const subs = [];
    for (let k = 0; k < q.length; k++) {
      const rest = r[2 * k + 1];
      subs.push([k ? r[2 * k - 1] : n.slice(0, first), r[2 * k], k === q.length - 1 ? rest : rest.slice(0, -1)]);
    }
    return { n, d, q, r, first, subs, letters: [...new Set(n + d + q + r.join(""))] };
  };
  // What the digits given so far say: cols[k][c] is true, false or null (a letter is missing
  // there or to its right) for column c of subtraction k, prods[k] the same for the k-th
  // product, twice the letters that share a digit.
  const ldCheck = (part, digits) => {
    const { d, q, r, subs, letters } = ldParts(part), has = (c) => c === undefined || digits[c] !== undefined;
    const val = (c) => (c === undefined ? 0 : digits[c]);
    const num = (w) => [...w].reduce((v, c) => 10 * v + digits[c], 0);
    const cols = subs.map(([top, low, rest]) => {
      let borrow = 0, known = true;
      return [...top].map((_, c) => {
        const [x, y, z] = [top, low, rest].map((w) => w[w.length - 1 - c]);
        known = known && has(x) && has(y) && has(z);
        if (!known) return null;
        const v = val(x) - val(y) - borrow;
        borrow = v < 0 ? 1 : 0;
        return (v + 10) % 10 === val(z) && !(borrow && c === top.length - 1);
      });
    });
    const prods = [...q].map((c, k) => ([...d, c, ...r[2 * k]].every(has) ? digits[c] * num(d) === num(r[2 * k]) : null));
    const twice = letters.filter((c) => digits[c] !== undefined && letters.some((o) => o !== c && digits[o] === digits[c]));
    const all = letters.every(has), lead = PUZZLES[part].words.some((w) => digits[w[w.length - 1]] === 0);
    return { cols, prods, twice, lead, done: all && !lead && !twice.length && cols.flat().every(Boolean) && prods.every(Boolean) };
  };
  const ldKnown = (part, k) => Object.assign({}, ...PUZZLES[part].steps.slice(0, k).map((s) => s.found));
  // The first step whose letters are not all given as it finds them, null when none is left. A
  // step that finds no letter comes before the one it prepares, unless it is the last hint.
  const ldHint = (part, digits, last = null) => {
    const { steps } = PUZZLES[part];
    const k = steps.findIndex((s) => Object.entries(s.found).some(([c, v]) => digits[c] !== v));
    if (k < 0) return null;
    return k && !Object.keys(steps[k - 1].found).length && last !== k - 1 && last !== k ? k - 1 : k;
  };

  const letterdivView = () => ({
    mount(box) {
      const part = PUZZLES[box.dataset.part] ? box.dataset.part : "a", { steps } = PUZZLES[part], P = ldParts(part);
      const st = { k: 0, hint: null };
      const opts = `<option value="">–</option>` + [...Array(10).keys()].map((v) => `<option value="${v}">${v}</option>`).join("");
      box.innerHTML =
        `<div class="ex-controls"><label>מצב <select class="ex-mode" aria-label="לפתור לבד, או לראות את הפתרון צעד אחרי צעד">` +
        `<option value="try">לפתור לבד</option><option value="steps">צעד אחרי צעד</option></select></label></div>` +
        `<div class="ex-controls cry-try" data-keep><button type="button" class="md-button md-button--primary cry-hint">רמז לצעד הבא</button>` +
        `<button type="button" class="md-button cry-clear">ניקוי הספרות</button></div>` +
        `<div class="ex-controls ex-play-row cry-play">` +
        `<button type="button" class="md-button md-button--primary ex-next">הצעד הבא</button>` +
        `<button type="button" class="md-button ex-prev">הצעד הקודם</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` + speedSel(5000, 3200, 1600) +
        `<button type="button" class="md-button ex-start">להתחלה</button>` +
        `<button type="button" class="md-button ex-end">לסוף</button><span class="ex-pos"></span></div>` +
        `<div class="cry-board" role="group" aria-label="החילוק הארוך, עם הספרות שכבר ידועות"></div>` +
        `<div class="cry-side"><p class="cry-title">הספרה של כל אות</p><div class="cry-cards">` + P.letters.map((c) =>
          `<label class="cry-card" data-c="${c}"><span>${c}</span><select class="cry-pick" aria-label="הספרה של האות ${c}">${opts}</select><b></b></label>`).join("") + `</div>` +
        `<span class="viz-legend"><span class="cry-l-steps"><i class="cry-key-on"></i>העמודה של הצעד</span><span class="cry-l-steps"><i class="cry-key-known"></i>ספרה ידועה</span>` +
        `<span class="cry-l-try"><i class="cry-key-ok"></i>עמודה או מכפלה נכונה</span><span class="cry-l-try"><i class="cry-key-bad"></i>לא מסתדר</span></span>` +
        `<p class="wv-step" aria-live="polite"></p></div>` +
        `<p class="ex-summary wv-sum" aria-live="polite"></p>`;
      const $ = (sel) => box.querySelector(sel), modeEl = $(".ex-mode"), picks = [...box.querySelectorAll(".cry-pick")];
      const given = () => Object.fromEntries(picks.map((el, i) => [P.letters[i], el.value]).filter(([, v]) => v !== "").map(([c, v]) => [c, Number(v)]));
      const board = (digits, mark) => {
        const cell = (row, col, text, cls) => `<span class="cry-c${cls ? ` ${cls}` : ""}" style="grid-area:${row}/${col}">${text}</span>`;
        // word id w, its first column; mark(w, place from the right) gives the class of a cell
        const word = (id, w, row, col) => [...w].map((c, i) => cell(row, col + i, digits[c] === undefined ? c : digits[c],
          [digits[c] === undefined ? "" : "is-known", mark(id, w.length - 1 - i, c)].filter(Boolean).join(" "))).join("");
        const side = P.n.length + 3;
        let s = word("n", P.n, 1, 2) + `<span class="cry-box" style="grid-area:1/${side}/auto/span ${Math.max(P.d.length, P.q.length)}"></span>` +
          word("d", P.d, 1, side) + word("q", P.q, 2, side);
        P.subs.forEach(([top, low, rest], k) => {
          const end = 2 + P.first + k;
          s += cell(2 * k + 2, end - top.length - 1, "−", "cry-sign") + word(`p${k}`, low, 2 * k + 2, end - low.length) +
            `<span class="cry-line" style="grid-area:${2 * k + 2}/${end - top.length}/auto/span ${top.length}"></span>` +
            word(`r${k}`, P.r[2 * k + 1], 2 * k + 3, end - rest.length);
        });
        $(".cry-board").innerHTML = `<div class="cry-fig" dir="ltr">${s}</div>`;
      };
      // the subtraction column a cell belongs to, as [subtraction, column] pairs
      const colsOf = (id, place) => {
        const k = Number(id.slice(1)), last = P.subs.length - 1, out = [];
        if (id === "n") { const c = place - (P.n.length - P.first); if (c >= 0) out.push([0, c]); }
        if (id[0] === "p") out.push([k, place]);
        if (id[0] === "r") { if (k === last) out.push([k, place]); else { if (place > 0) out.push([k, place - 1]); out.push([k + 1, place]); } }
        return out;
      };
      const draw = () => {
        const solo = modeEl.value === "try";
        box.classList.toggle("cry-solo", solo);
        $(".cry-try").hidden = !solo; $(".cry-play").hidden = solo;
        box.querySelectorAll(".cry-l-steps").forEach((el) => { el.hidden = solo; });
        box.querySelectorAll(".cry-l-try").forEach((el) => { el.hidden = !solo; });
        $(".ex-pos").textContent = `צעד ${st.k} מתוך ${steps.length}`;
        const digits = solo ? given() : ldKnown(part, st.k), got = ldCheck(part, digits);
        const cur = solo ? (st.hint === null ? null : steps[st.hint]) : steps[st.k - 1];
        const on = (id, place) => Boolean(cur) && (cur.at.length
          ? colsOf(id, place).some(([k, c]) => cur.at.some(([s, cols]) => s === k && cols.includes(c)))
          : id === "p0" || id === "d" || (id === "q" && place === P.q.length - 1));
        board(digits, (id, place) => {
          const cls = on(id, place) ? ["is-on"] : [];
          if (solo) {
            const own = colsOf(id, place).map(([k, c]) => got.cols[k][c]);
            if (id[0] === "p") own.push(got.prods[Number(id.slice(1))] === false ? false : null);
            if (own.includes(false)) cls.push("is-bad"); else if (own.includes(true)) cls.push("is-ok");
          }
          return cls.join(" ");
        });
        box.querySelectorAll(".cry-card").forEach((el) => {
          const c = el.dataset.c;
          el.querySelector("select").hidden = !solo;
          const b = el.querySelector("b");
          b.hidden = solo; b.textContent = digits[c] === undefined ? "–" : digits[c];
          el.classList.toggle("is-known", !solo && digits[c] !== undefined);
          el.classList.toggle("is-new", !solo && Boolean(cur) && c in cur.found);
          el.classList.toggle("is-bad", solo && got.twice.includes(c));
        });
        const free = [...Array(10).keys()].filter((v) => !Object.values(digits).includes(v));
        if (!solo) {
          $(".wv-step").innerHTML = st.k ? `<b>צעד ${st.k}.</b> ${cur.text}` : "עדיין לא ידועה אף ספרה. כל צעד מסתכל על עמודה אחת או שתיים.";
          const n = Object.keys(digits).length;
          $(".wv-sum").innerHTML = st.k === steps.length ? `<span class="wv-ok">התשובה${NB}: הספרה החסרה היא ${free[0]}.</span>` : `ידועות ${n} אותיות מתוך ${P.letters.length}.`;
          return;
        }
        $(".wv-step").innerHTML = cur ? `<b>רמז.</b> ${cur.text}` : "בחרו ספרה לכל אות. עמודה נבדקת כשכל האותיות שלה, וגם של העמודות שמימינה, ידועות.";
        const flat = [...got.cols.flat(), ...got.prods], good = flat.filter((v) => v === true).length, bad = flat.filter((v) => v === false).length;
        $(".wv-sum").innerHTML = got.done ? `<span class="wv-ok">פתרתם! הספרה החסרה היא ${free[0]}.</span>`
          : got.twice.length ? `לשתי אותיות יש אותה ספרה, וזה אסור.`
          : got.lead ? `ספרה ראשונה של מספר היא לא 0.`
          : `נכונות${NB}: ${good} בדיקות מתוך ${flat.length}. לא מסתדרות${NB}: ${bad}.`;
      };
      const stop = autoplay($(".ex-play"), $(".ex-speed"), {
        step: () => { st.k += 1; draw(); }, done: () => st.k >= steps.length, restart: () => { st.k = 0; draw(); },
      });
      const go = (k) => { stop(); st.k = Math.max(0, Math.min(steps.length, k)); draw(); };
      $(".ex-next").addEventListener("click", () => go(st.k + 1));
      $(".ex-prev").addEventListener("click", () => go(st.k - 1));
      $(".ex-start").addEventListener("click", () => go(0));
      $(".ex-end").addEventListener("click", () => go(steps.length));
      modeEl.addEventListener("change", () => { stop(); st.hint = null; draw(); });
      picks.forEach((el) => el.addEventListener("change", () => { st.hint = null; draw(); }));
      $(".cry-hint").addEventListener("click", () => { st.hint = ldHint(part, given(), st.hint); draw(); });
      $(".cry-clear").addEventListener("click", () => { picks.forEach((el) => { el.value = ""; }); st.hint = null; draw(); });
      draw();
    },
  });

  dvqExplorers.register({
    views: { letterdiv: letterdivView },
    cols: { letterdiv: { side: ".cry-side", w: "minmax(0, 1fr)" } },
    help: {
      letterdiv: `יש שני מצבים. ב"לפתור לבד" בוחרים ספרה לכל אות, והאות מתחלפת בה בכל התרגיל. עמודה שכל האותיות שלה ידועות נצבעת בירוק אם החיסור מסתדר, ובכתום אם לא, וכך גם המכפלות. הכפתור "רמז לצעד הבא" מראה את השיקול הבא ואת העמודה שלו. ב"צעד אחרי צעד" רואים את הפתרון המלא, עמודה אחרי עמודה.`,
    },
    models: { ldPuzzles: PUZZLES, ldParts, ldCheck, ldKnown, ldHint },
  });
})();
