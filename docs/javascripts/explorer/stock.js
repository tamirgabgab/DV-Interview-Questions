// kinds: stock
//   stock                  0006        prices to drag, type or draw, the scan played day by day: the cheapest and dearest day so far, the best long and short; data-mode="money" (part b) counts the final sum, the shares held and the cash; the copy link carries the prices, the day and the money
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests.
(() => {
  const { H, STATE_CODECS, W, X0, arrowStep, counted, f, ltr, seedControls } = dvqExplorers.lib;

  // Stock (0006): the page's single scan, day by day: the cheapest and the dearest day so
  // far (before today), the long and the short that would close today, the best of each
  // so far, and the page's verdict (a short wins only when strictly better).
  const stockScan = (prices) => {
    const frames = [];
    let minP = null, minI = null, maxP = null, maxI = null;
    let lb = 0, lo = null, lc = null, sb = 0, so = null, sc = null;
    prices.forEach((p, i) => {
      if (i === 0) { minP = p; minI = 0; maxP = p; maxI = 0; }
      const longToday = p - minP, shortToday = maxP - p;
      const impL = longToday > lb, impS = shortToday > sb;
      if (impL) { lb = longToday; lo = minI; lc = i; }
      if (impS) { sb = shortToday; so = maxI; sc = i; }
      const fr = { i, p, minP, minI, maxP, maxI, longToday, shortToday, impL, impS, lb, lo, lc, sb, so, sc };
      if (p < minP) { minP = p; minI = i; }
      if (p > maxP) { maxP = p; maxI = i; }
      fr.minAfter = minP; fr.minIAfter = minI; fr.maxAfter = maxP; fr.maxIAfter = maxI;
      frames.push(fr);
    });
    const kind = sb > lb ? "short" : lb > 0 ? "long" : null;
    return { frames, long: { best: lb, open: lo, close: lc }, short: { best: sb, open: so, close: sc }, kind };
  };
  // Part b (best_sum_fast): the same scan on [value of the shares at day 0, budget], where
  // each trade is worth the final sum it leaves. A long that closes today buys with the cash
  // at the minimum so far; a short sold every share at the maximum so far, and buys today
  // with all the money only when the last price is higher (sq = 0: it stays with the cash).
  // Day 0 closes nothing. lb and sb are the best sums so far, `hold` (no trade) at first.
  const moneyScan = (prices, [value, budget]) => {
    const start = value + budget, owned = Math.floor(value / prices[0]), cash = start - owned * prices[0];
    const last = prices[prices.length - 1], hold = cash + owned * last;
    const frames = [];
    let minP = prices[0], minI = 0, maxP = prices[0], maxI = 0;
    let lb = hold, lo = null, lc = null, lq = 0, sb = hold, so = null, sc = null, sq = 0;
    prices.forEach((p, i) => {
      const qty = Math.floor(cash / minP), money = cash + owned * maxP, buy = last > p ? Math.floor(money / p) : 0;
      const longToday = hold + qty * (p - minP), shortToday = money + buy * (last - p);
      const impL = i > 0 && longToday > lb, impS = i > 0 && shortToday > sb;
      if (impL) { lb = longToday; lo = minI; lc = i; lq = qty; }
      if (impS) { sb = shortToday; so = maxI; sc = buy ? i : null; sq = buy; }
      const fr = { i, p, minP, minI, maxP, maxI, qty, money, buy, longToday, shortToday, impL, impS, lb, lo, lc, lq, sb, so, sc, sq };
      if (p < minP) { minP = p; minI = i; }
      if (p > maxP) { maxP = p; maxI = i; }
      fr.minAfter = minP; fr.maxAfter = maxP;
      frames.push(fr);
    });
    const kind = sb > lb ? "short" : lb > hold ? "long" : null;
    return { frames, start, owned, cash, last, hold, kind, final: Math.max(lb, sb),
      long: { best: lb, open: lo, close: lc, qty: lq }, short: { best: sb, open: so, close: sc, qty: sq } };
  };
  // The box's bounds: 2 to 30 days, each price a whole number from 1 to 20 (the chart's
  // y scale is fixed at 0..20, so a dragged point and a typed price share one scale).
  const NMIN = 2, NMAX = 30, PMAX = 20;
  // The trap cases the box loads (the page's example stays its default): the cheapest day
  // after the dearest (max − min of the array is a short, not a long) and a long and a
  // short of the same profit (the page answers the long).
  const TRAPS = {
    peak: { name: "שפל מאוחר", prices: [3, 9, 1, 2], title: "המחיר הנמוך בא אחרי הגבוה" },
    tie: { name: "תיקו", prices: [1, 5, 1], title: "לונג ושורט באותו רווח" },
  };
  // Part b's: a fall after the sale (no buying back), the best long per share that is not
  // the best in money (the page's traps), and one that the long wins.
  const MONEY = [50, 40], MMAX = 500;
  const MONEY_TRAPS = {
    fall: { name: "יורד בסוף", prices: [5, 8, 3, 9, 2, 1], money: [50, 40], title: "אחרי המכירה המניה ממשיכה לרדת, ולא כדאי לקנות בחזרה" },
    diff: { name: "ההפרש מטעה", prices: [4, 8, 2, 5], money: [0, 20], title: "הלונג הטוב למניה הוא לא הלונג הטוב בכסף" },
    rise: { name: "הלונג מנצח", prices: [2, 8, 3], money: [10, 40], title: "הרבה מזומן ומעט מניות" },
  };
  const stockRandom = (n, rnd = Math.random) => Array.from({ length: n }, () => 1 + Math.floor(rnd() * PMAX));
  // The typed prices: whole numbers separated by spaces or commas. Returns the array, or
  // the Hebrew reason it is refused.
  const stockParse = (text) => {
    const parts = String(text).split(/[\s,،]+/).filter(Boolean);
    if (parts.some((v) => !/^\d+$/.test(v))) return "יש בשדה משהו שהוא לא מספר שלם.";
    const v = parts.map(Number);
    if (v.length < NMIN || v.length > NMAX) return `צריך ${NMIN} עד ${NMAX} מחירים, וכתובים ${v.length}.`;
    if (v.some((x) => x < 1 || x > PMAX)) return `כל מחיר הוא מספר שלם מ-1 עד ${PMAX}.`;
    return v;
  };
  // The stock box (0006): prices to drag (or draw at random, or the page's example), the
  // page's scan played day by day with the cheapest day so far (the long) and the dearest
  // day so far (the short); the best trade of each kind. data-mode="money" is part b's box.
  const stockView = () => ({
    mount(box) {
      const PAGE = [5, 8, 3, 9, 2, 6];
      const inMoney = box.dataset.mode === "money", traps = inMoney ? MONEY_TRAPS : TRAPS;
      const st = { prices: PAGE.slice(), k: PAGE.length, money: inMoney ? MONEY.slice() : null, n: PAGE.length };
      const moneyField = (cls, label, i, name) =>
        `<label>${label} <input type="number" class="ex-num st-m ${cls}" data-m="${i}" min="0" max="${MMAX}" step="1" value="${MONEY[i]}" dir="ltr" inputmode="numeric" aria-label="${name}, 0 עד ${MMAX}"></label>`;
      box.innerHTML =
        `<div class="ex-controls">` +
        (inMoney ? moneyField("st-value", "שווי המניות", 0, "שווי המניות לפי המחיר ביום 0") + moneyField("st-budget", "התקציב", 1, "התקציב, המזומן בהתחלה") : "") +
        `<label>מספר ימים <input type="number" class="ex-num st-n" min="${NMIN}" max="${NMAX}" step="1" value="${PAGE.length}" dir="ltr" inputmode="numeric" aria-label="מספר הימים, ${NMIN} עד ${NMAX} : ״אקראי״ מגריל כמה מחירים"></label>` +
        `<label class="st-plab">המחירים <input type="text" class="ex-num st-prices" value="${PAGE.join(" ")}" dir="ltr" spellcheck="false" autocomplete="off" aria-label="המחירים לפי יום, מספרים מ-1 עד ${PMAX} מופרדים ברווחים או בפסיקים"></label></div>` +
        `<div class="ex-controls">` +
        `<span class="wv-presets">דוגמאות : <button type="button" class="md-button ex-preset" data-p="page">דוגמת העמוד</button> ` +
        `<button type="button" class="md-button ex-preset" data-p="down">יורד</button> ` +
        `<button type="button" class="md-button ex-preset" data-p="random">אקראי</button></span>` +
        `<span class="wv-presets st-traps">מלכודות : ` + Object.entries(traps).map(([k, t]) =>
          `<button type="button" class="md-button ex-preset" data-p="${k}" title="${t.title}">${t.name}</button>`).join(" ") + `</span></div>` +
        `<p class="fl-err st-err" aria-live="polite"></p>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button md-button--primary ex-next">היום הבא</button>` +
        `<button type="button" class="md-button ex-prev">היום הקודם</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` +
        `<label>הקצב <select class="ex-speed"><option value="1200">איטי</option><option value="700" selected>בינוני</option><option value="250">מהיר</option></select></label>` +
        `<button type="button" class="md-button ex-start">להתחלה</button>` +
        `<button type="button" class="md-button ex-end">לסוף</button><span class="ex-pos"></span></div>` +
        (inMoney ? "" : `<p class="wv-hint">גוררים נקודה למעלה או למטה כדי לשנות את המחיר של אותו יום (או חיצים במקלדת על נקודה מסומנת).</p>`) +   // part b: the help says it, and the box stays under one screen
        `<div class="st-chart"></div><p class="wv-step" aria-live="polite"></p><p class="ex-summary wv-sum"></p>`;
      const $ = (sel) => box.querySelector(sel);
      const play = $(".ex-play"), speed = $(".ex-speed"), chart = $(".st-chart");
      let timer = null, drag = null, shown = null;
      const err = $(".st-err"), nField = $(".st-n"), pField = $(".st-prices");
      const W = 640, H = 300, X0 = 44, X1 = W - 16, Y0 = 24, Y1 = H - 36;
      const X = (i) => X0 + ((i + 0.5) / st.prices.length) * (X1 - X0);
      const Y = (p) => Y1 - (p / PMAX) * (Y1 - Y0);
      const dayName = (i) => `יום ${i}`;
      const draw = () => {
        const prices = st.prices, n = prices.length, sc = inMoney ? moneyScan(prices, st.money) : stockScan(prices);
        // the fields follow the prices (a drag, a draw, a preset, a link), not a play step,
        // so a field being typed into is only rewritten when the prices change
        const text = prices.join(" ");
        if (text !== shown) { shown = text; pField.value = text; nField.value = String(n); st.n = n; }
        const R = n > 20 ? 6 : n > 14 ? 7.5 : 9;
        st.k = Math.min(st.k, n);
        const seen = sc.frames.slice(0, st.k), fr = st.k ? seen[st.k - 1] : null;
        let s = `<svg class="perf-chart st-live" viewBox="0 0 ${W} ${H}" role="group" aria-label="גרף המחירים לפי יום, עם המינימום והמקסימום עד כה והעסקאות הטובות">`;
        for (let v = 0; v <= PMAX; v += 5) s += `<line class="grid" x1="${X0}" x2="${X1}" y1="${f(Y(v))}" y2="${f(Y(v))}"/><text class="tick" x="${X0 - 8}" y="${f(Y(v) + 4)}" text-anchor="end">${v}</text>`;
        if (fr) s += `<rect class="st-cursor" x="${f(X(st.k - 1) - (X1 - X0) / n / 2)}" y="${Y0}" width="${f((X1 - X0) / n)}" height="${Y1 - Y0}"/>`;
        s += `<polyline class="st-price" points="${prices.map((p, i) => `${f(X(i))},${f(Y(p))}`).join(" ")}"/>`;
        // the cheapest and the dearest day so far, as steps, over the days scanned
        const stepLine = (key, cls) => {
          if (!seen.length) return "";
          const half = (X1 - X0) / n / 2;
          let d = "";
          seen.forEach((g, i) => { const v = g[key]; d += `${i ? " V" + f(Y(v)) : "M" + f(X(i) - half) + "," + f(Y(v))} H${f(X(i) + half)}`; });
          return `<path class="st-run ${cls}" d="${d}"/>`;
        };
        s += stepLine("minP", "st-min");
        s += stepLine("maxP", "st-max");
        const seg = (o, c, cls) => (o === null || c === null ? "" : `<line class="st-trade ${cls}" x1="${f(X(o))}" y1="${f(Y(prices[o]))}" x2="${f(X(c))}" y2="${f(Y(prices[c]))}"/>`);
        if (fr) { s += seg(fr.lo, fr.lc, "st-min"); s += seg(fr.so, fr.sc, "st-max"); }
        prices.forEach((p, i) => {
          const cur = i === st.k - 1;
          s += `<g class="st-pt${cur ? " is-cur" : ""}${i < st.k ? " is-seen" : ""}" data-i="${i}" tabindex="0" role="slider" aria-label="${dayName(i)} : מחיר ${p}, גרירה או חיצים משנים" aria-valuemin="1" aria-valuemax="${PMAX}" aria-valuenow="${p}"><circle cx="${f(X(i))}" cy="${f(Y(p))}" r="${R}"/><text x="${f(X(i))}" y="${f(Y(p) - R - 4)}" text-anchor="middle">${p}</text></g>`;
          s += `<text class="tick" x="${f(X(i))}" y="${Y1 + 18}" text-anchor="middle">${i}</text>`;
        });
        s += `<line class="axis" x1="${X0}" x2="${X1}" y1="${Y1}" y2="${Y1}"/></svg>`;
        chart.innerHTML = s;
        $(".ex-pos").textContent = `יום ${st.k} מתוך ${n}`;
        if (inMoney) { moneyText(sc, fr, st.k >= n); return; }
        const gain = (a, b, v) => ltr(`${a} − ${b} = ${v}`);
        let step;
        if (!fr) step = `לפני היום הראשון : המינימום והמקסימום עד כה הם המחיר של יום 0, והעסקה הטובה ביותר היא 0.`;
        else {
          step = `${dayName(fr.i)} : המחיר ${ltr(fr.p)}. לונג שנסגר היום : ${gain(fr.p, fr.minP, fr.longToday)} (קנייה ב${dayName(fr.minI)})` +
            (fr.impL ? ` <span class="wv-ok">✅ הלונג הטוב ביותר עד כה</span>` : fr.longToday <= 0 ? `, לא מרוויח` : `, לא עובר את ${ltr(fr.lb)}`) + `.`;
          step += ` שורט שנסגר היום : ${gain(fr.maxP, fr.p, fr.shortToday)} (מכירה ב${dayName(fr.maxI)})` +
            (fr.impS ? ` <span class="wv-ok">✅ השורט הטוב ביותר עד כה</span>` : fr.shortToday <= 0 ? `, לא מרוויח` : `, לא עובר את ${ltr(fr.sb)}`) + `.`;
          const upd = [];
          if (fr.minAfter !== fr.minP) upd.push(`המינימום עד כה הופך ל-${ltr(fr.minAfter)}`);
          if (fr.maxAfter !== fr.maxP) upd.push(`המקסימום עד כה הופך ל-${ltr(fr.maxAfter)}`);
          step += upd.length ? ` אחרי היום : ${upd.join(", ")}.` : ` המינימום והמקסימום עד כה לא משתנים.`;
        }
        $(".wv-step").innerHTML = step;
        const L = fr ? { best: fr.lb, open: fr.lo, close: fr.lc } : sc.long, S = fr ? { best: fr.sb, open: fr.so, close: fr.sc } : sc.short;
        let sum = L.best > 0 ? `הלונג הטוב ביותר : רווח ${ltr(L.best)}, קנייה ביום ${ltr(L.open)} ומכירה ביום ${ltr(L.close)}.` : `אין לונג שמרוויח.`;
        sum += S.best > 0 ? ` השורט הטוב ביותר : רווח ${ltr(S.best)}, מכירה ביום ${ltr(S.open)} וקנייה בחזרה ביום ${ltr(S.close)}.` : ` אין שורט שמרוויח.`;
        if (st.k >= n) {
          const T = S.best > L.best ? S : L, name = S.best > L.best ? "שורט" : "לונג";
          const trade = T.best > 0 ? `${name} ברווח ${ltr(T.best)}, ימים ${ltr(T.open)} ו-${ltr(T.close)}` : "רווח 0, בלי עסקה";
          sum += ` <span class="wv-ok">התשובה : ${trade}.</span>`;
          if (inMoney) sum += ` הסכום ההתחלתי ${ltr(sc.start)}, ההחזקה (${counted(sc.owned, "מניה אחת", "מניות")}) ${sc.hold < 0 ? "מורידה" : "מוסיפה"} ${ltr(Math.abs(sc.hold))} והעסקה מוסיפה ${ltr(T.best)} : <span class="wv-ok">הסכום הסופי ${ltr(sc.final)}, רווח ${ltr(sc.final - sc.start)}.</span>`;
        }
        $(".wv-sum").innerHTML = sum;
      };
      // part b's step line and summary: the final sum of the trade that ends today, and the
      // best so far; at the end, the answer with its money, day by day
      const moneyText = (sc, fr, done) => {
        const best = () => ` <span class="wv-ok">✅ הסכום הטוב ביותר עד כה</span>`;
        const shares = (q) => counted(q, "מניה אחת", "מניות");
        const over = (x) => `, לא עובר את ${ltr(x)}`;
        let step;
        if (!fr) step = `בהתחלה יש ${shares(sc.owned)} ו-${ltr(sc.cash)} במזומן, ביחד ${ltr(sc.start)}. בלי עסקה הסכום ביום האחרון, במחיר ${ltr(sc.last)}, הוא ${ltr(sc.hold)}.`;
        else if (fr.i === 0) step = `יום 0 : המחיר ${ltr(fr.p)}. עוד אין יום קודם, ולכן אין עסקה שנסגרת היום. המינימום והמקסימום עד כה הם ${ltr(fr.p)}.`;
        else {
          const diff = fr.p - fr.minP, was = sc.frames[fr.i - 1], top = Math.max(was.lb, was.sb);
          step = `יום ${fr.i} : המחיר ${ltr(fr.p)}. לונג שנסגר היום : ${ltr(`${sc.hold} ${diff < 0 ? "−" : "+"} ${fr.qty} × ${Math.abs(diff)} = ${fr.longToday}`)}` +
            (fr.longToday > top && fr.longToday >= fr.shortToday ? best() : over(top)) + `.` +
            ` שורט : מוכרים ביום ${ltr(fr.maxI)} ויש ${ltr(fr.money)} במזומן. ` +
            (fr.buy ? `המחיר האחרון ${ltr(sc.last)} גבוה מ-${ltr(fr.p)}, ולכן קונים ${shares(fr.buy)} : ${ltr(`${fr.money} + ${fr.buy} × ${sc.last - fr.p} = ${fr.shortToday}`)}`
              : `המחיר האחרון ${ltr(sc.last)} לא גבוה מ-${ltr(fr.p)}, ולכן נשארים עם ${ltr(fr.money)}`) +
            (fr.shortToday > top && fr.shortToday > fr.longToday ? best() : over(top)) + `.`;
        }
        $(".wv-step").innerHTML = step;
        const B = fr || { lb: sc.hold, sb: sc.hold };
        const short = B.sb > B.lb, sum = Math.max(B.lb, B.sb);
        const deal = sum === sc.hold ? "בלי עסקה"
          : short ? `שורט, מוכרים ${shares(sc.owned)} ביום ${ltr(B.so)} ` + (B.sq ? `וקונים ${ltr(B.sq)} ביום ${ltr(B.sc)}` : `ונשארים עם המזומן`)
            : `לונג, קונים ${shares(B.lq)} ביום ${ltr(B.lo)} ומוכרים אותן ביום ${ltr(B.lc)}`;
        $(".wv-sum").innerHTML = done
          ? `<span class="wv-ok">התשובה : סכום סופי ${ltr(sum)}, רווח ${ltr(sum - sc.start)}.</span> העסקה : ${deal}. התחלנו מ-${ltr(sc.start)}.`
          : `הטוב ביותר עד כה : ${deal}, סכום סופי ${ltr(sum)}.`;
      };
      const stop = () => { if (timer) clearInterval(timer); timer = null; play.textContent = "הפעלה"; };
      const setPrices = (p, k) => { stop(); err.textContent = ""; shown = null; st.prices = p; st.k = k === undefined ? p.length : k; draw(); };
      const priceAt = (e) => {
        const svg = chart.querySelector("svg"), r = svg.getBoundingClientRect();
        const y = ((e.clientY - r.top) / r.height) * H;
        return Math.max(1, Math.min(PMAX, Math.round(((Y1 - y) / (Y1 - Y0)) * PMAX)));
      };
      chart.addEventListener("pointerdown", (e) => {
        const g = e.target.closest(".st-pt");
        if (!g) return;
        stop(); drag = Number(g.dataset.i);
        chart.querySelector("svg").setPointerCapture(e.pointerId);
        chart.classList.add("is-dragging");
        e.preventDefault();
      });
      chart.addEventListener("pointermove", (e) => {
        if (drag === null) return;
        const p = priceAt(e);
        if (p === st.prices[drag]) return;
        const next = [...st.prices]; next[drag] = p; st.prices = next; err.textContent = ""; draw();
        const g = chart.querySelector(`.st-pt[data-i="${drag}"]`); if (g) g.focus({ preventScroll: true });
      });
      const end = () => { drag = null; chart.classList.remove("is-dragging"); };
      chart.addEventListener("pointerup", end);
      chart.addEventListener("pointercancel", end);
      chart.addEventListener("keydown", (e) => {
        const g = e.target.closest(".st-pt");
        if (!g) return;
        const d = e.key === "ArrowUp" || e.key === "ArrowDown" ? Math.sign(arrowStep(e)) * (e.shiftKey ? 5 : 1) : 0;
        if (!d) return;
        e.preventDefault(); e.stopPropagation(); stop();
        const i = Number(g.dataset.i), next = [...st.prices];
        next[i] = Math.max(1, Math.min(PMAX, next[i] + d)); st.prices = next; draw();
        chart.querySelector(`.st-pt[data-i="${i}"]`).focus({ preventScroll: true });
      });
      const mFields = [...box.querySelectorAll(".st-m")];
      const setMoney = (m) => { st.money = m.slice(); mFields.forEach((el, i) => { el.value = String(m[i]); }); };
      mFields.forEach((el, i) => el.addEventListener("change", () => {
        const t = el.value.trim(), v = Number(t);
        if (!t || !Number.isInteger(v) || v < 0 || v > MMAX) {
          err.textContent = `הסכום : מספר שלם מ-0 עד ${MMAX}.`;
          el.value = String(st.money[i]);
          return;
        }
        stop(); err.textContent = ""; st.money[i] = v; draw();
      }));
      const seed = seedControls(box, $(".st-traps"), (rng) => setPrices(stockRandom(st.n, rng), 0), { state: {
        get: () => STATE_CODECS.stock.enc({ prices: st.prices, k: st.k, money: st.money }),
        set: (p) => { const d = STATE_CODECS.stock.dec(p); if (!d || Boolean(d.money) !== inMoney) return false; if (inMoney) setMoney(d.money); setPrices(d.prices, d.k); return true; },
      } });
      // the typed fields (core.js applies them on Enter, an input method's Enter and blur):
      // a new day count draws that many prices; a refused value changes nothing
      nField.addEventListener("change", () => {
        const t = nField.value.trim(), v = Number(t);
        if (!t || !Number.isInteger(v) || v < NMIN || v > NMAX) {
          err.textContent = `מספר הימים : מספר שלם מ-${NMIN} עד ${NMAX}.`;
          nField.value = String(st.prices.length);
          return;
        }
        st.n = v; err.textContent = ""; seed.draw();
      });
      pField.addEventListener("change", () => {
        const v = stockParse(pField.value);
        if (typeof v === "string") { err.textContent = `המחירים : ${v}`; return; }
        setPrices(v, 0);
      });
      box.querySelectorAll(".ex-preset").forEach((b) => b.addEventListener("click", () => {
        const p = b.dataset.p;
        if (inMoney && (p === "page" || traps[p])) setMoney(p === "page" ? MONEY : traps[p].money);
        if (p === "page") setPrices(PAGE.slice(), 0);
        else if (p === "down") setPrices([18, 16, 15, 13, 12, 10, 8, 7, 5, 3], 0);
        else if (traps[p]) setPrices(traps[p].prices.slice(), 0);
        else seed.draw();
      }));
      $(".ex-next").addEventListener("click", () => { stop(); st.k = Math.min(st.k + 1, st.prices.length); draw(); });
      $(".ex-prev").addEventListener("click", () => { stop(); st.k = Math.max(st.k - 1, 0); draw(); });
      $(".ex-start").addEventListener("click", () => { stop(); st.k = 0; draw(); });
      $(".ex-end").addEventListener("click", () => { stop(); st.k = st.prices.length; draw(); });
      play.addEventListener("click", () => {
        if (timer) { stop(); return; }
        if (st.k >= st.prices.length) st.k = 0;
        play.textContent = "עצירה";
        timer = setInterval(() => { st.k++; draw(); if (st.k >= st.prices.length) stop(); }, Number(speed.value));
      });
      speed.addEventListener("change", () => { if (timer) { stop(); play.click(); } });
      draw();
    },
  });

  dvqExplorers.register({
    views: { stock: stockView },
    help: {
      stock: "גוררים מחירים, מקלידים אותם או מגרילים כמה ימים שרוצים : ״היום הבא״ ו״הפעלה״ מריצים את הסריקה יום אחרי יום עם המינימום והמקסימום עד כה והעסקה הטובה ביותר. ״מלכודות״ טוענים מקרים שמפילים פתרון כמעט נכון. בתיבה של סעיף ב יש גם שווי מניות ותקציב, ולכל עסקה מחשבים את הסכום הסופי.",
    },
    models: { stockScan, moneyScan, stockRandom, stockParse, stockTraps: TRAPS, stockMoneyTraps: MONEY_TRAPS },
  });
})();
