// kinds: capgain
//   capgain                0116        prices to type or drag, the tax and the rate as sliders, and the DP day by day: the most cash on every day, the plan that reaches it on the chart, and the plan of the end beside the one that ignores the tax; data-mode="short" (part b) also shorts
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests.
(() => {
  const { arrowStep, autoplay, f, ltr, seedControls, speedSel } = dvqExplorers.lib;
  const NMIN = 2, NMAX = 12, PMIN = 1, PMAX = 400, EPS = 1e-9;

  // --- the model: tools/figures/q0116.py in floating point ---------------------------------
  const net = (gain, tax) => gain - tax * Math.max(0, gain);
  // The cash one share leaves: bought on day i, sold on day m, with a short up to day j.
  const cgShare = (p, tax, rate, [i, m, j]) => {
    const own = p[i] + net(p[m] - p[i], tax);
    return j === null ? own : own * (1 + rate) ** (j - m) + net(p[m] - p[j], tax);
  };
  // Every day: the most cash per 1 on day 0 and the best of each way to reach it (wait, a
  // long that ends today, a short covered today); then the trades of the best plan.
  const cgSolve = (p, tax, rate, short) => {
    const days = [{ cash: 1, wait: null, long: null, short: null, via: null }];
    for (let j = 1; j < p.length; j++) {
      const d = { wait: days[j - 1].cash * (1 + rate), long: null, short: null, via: null };
      d.cash = d.wait;
      const offer = (kind, deal) => {
        const v = days[deal[0]].cash * cgShare(p, tax, rate, deal) / p[deal[0]];
        if (!d[kind] || v > d[kind].v + EPS) d[kind] = { v, deal };
        if (v > d.cash + EPS) { d.cash = v; d.via = kind; }
      };
      for (let i = 0; i < j; i++) {
        offer("long", [i, j, null]);
        if (short) for (let m = i + 1; m < j; m++) offer("short", [i, m, j]);
      }
      days.push(d);
    }
    return days;
  };
  const cgTrades = (days, last = days.length - 1) => {
    const out = [];
    for (let j = last; j > 0;) {
      const d = days[j];
      if (!d.via) j -= 1; else { out.unshift(d[d.via].deal); j = d[d.via].deal[0]; }
    }
    return out;
  };
  // The cash of a given plan on the last day, waiting with interest between its trades.
  const cgRun = (trades, p, tax, rate) => {
    let cash = 1, day = 0;
    trades.forEach((deal) => {
      cash *= (1 + rate) ** (deal[0] - day) * cgShare(p, tax, rate, deal) / p[deal[0]];
      day = deal[2] === null ? deal[1] : deal[2];
    });
    return cash * (1 + rate) ** (p.length - 1 - day);
  };
  // The plans the box compares, each before the tax and after it.
  const cgPlans = (p, tax, rate, short) => {
    const plan = (key, trades) => ({ key, trades, gross: cgRun(trades, p, 0, rate) - 1, net: cgRun(trades, p, tax, rate) - 1 });
    const out = [plan("best", cgTrades(cgSolve(p, tax, rate, short))), plan("notax", cgTrades(cgSolve(p, 0, rate, short)))];
    if (short) out.push(plan("noshort", cgTrades(cgSolve(p, tax, rate, false))));
    out.push(plan("hold", [[0, p.length - 1, null]]), plan("cash", []));
    return out;
  };
  // A random walk: every day up or down by at most a fifth. The first days do not depend
  // on n, so a longer array of the same seed continues the shorter one.
  const cgRandom = (rnd, n = 7) => {
    const p = [100];
    while (p.length < n) p.push(Math.max(20, Math.min(PMAX, Math.round(p[p.length - 1] * (0.8 + 0.42 * rnd())))));
    return p;
  };
  const cgParse = (text) => {
    const parts = String(text).split(/[\s,،]+/).filter(Boolean);
    if (parts.some((v) => !/^\d+$/.test(v))) return "יש בשדה משהו שהוא לא מספר שלם.";
    const v = parts.map(Number);
    if (v.length < NMIN || v.length > NMAX) return `צריך ${NMIN} עד ${NMAX} מחירים, וכתובים ${v.length}.`;
    if (v.some((x) => x < PMIN || x > PMAX)) return `כל מחיר הוא מספר שלם מ-${PMIN} עד ${PMAX}.`;
    return v;
  };
  // The examples of each box: prices, tax and rate in percent.
  const PAGE = { name: "דוגמת העמוד", prices: [100, 200, 196, 300], tax: 25, rate: 1, title: "הדוגמה של השאלה" };
  const EXAMPLES = {
    tax: {
      page: PAGE,
      sell: { name: "מחיר אחרון 206", prices: [100, 200, 196, 206], tax: 25, rate: 1, title: "אותם שלושה ימים, ועכשיו כדאי למכור באמצע" },
      rate: { name: "הריבית מנצחת", prices: [100, 103, 106, 109], tax: 25, rate: 2.5, title: "המניה עולה יותר מהריבית, אבל לא אחרי מס" },
      deep: { name: "ירידה עמוקה", prices: [100, 200, 100, 300], tax: 25, rate: 1, title: "הירידה גדולה מספיק כדי להצדיק את המס" },
      high: { name: "מס גבוה", prices: [100, 140, 136, 180, 175, 230], tax: 50, rate: 1, title: "בלי מס יש שלוש עסקאות, ועם מס אחת" },
    },
    short: {
      page: PAGE,
      deep: { name: "ירידה עמוקה", prices: [100, 200, 100, 300], tax: 25, rate: 0, title: "הדוגמה מהטבלה, בלי ריבית" },
      lose: { name: "קונים כדי לשרט", prices: [100, 98, 60, 90], tax: 25, rate: 1, title: "קונים ומוכרים בהפסד, רק כדי שיהיה מותר לפתוח שורט" },
      skip: { name: "שורט לא כדאי", prices: [100, 80, 70, 65], tax: 25, rate: 2, title: "ההפסד בדרך לשורט גדול מהרווח שלו" },
      early: { name: "הריבית מקדימה מכירה", prices: [100, 200, 201, 100], tax: 25, rate: 5, title: "מוכרים ב-200 ולא ב-201, כי הכסף צובר ריבית יום נוסף" },
    },
  };
  const PLAN_NAMES = {
    best: "הטובה ביותר אחרי מס", notax: "הטובה ביותר אם שוכחים מהמס", noshort: "הטובה ביותר בלי שורט",
    hold: "לקנות ביום 0 ולהחזיק", cash: "להישאר במזומן",
  };
  const pct = (v) => ltr(`${(v * 100 + 1e-7).toFixed(1).replace(/\.0$/, "").replace(/^-0$/, "0").replace("-", "−")}%`);
  const money = (v) => ltr((v * 100).toFixed(2).replace(/\.?0+$/, ""));

  const capgainView = () => ({
    mount(box) {
      const short = box.dataset.mode === "short", ex = EXAMPLES[short ? "short" : "tax"];
      const st = { prices: PAGE.prices.slice(), k: PAGE.prices.length - 1, top: 0 };
      const slider = (cls, label, max, step, value) =>
        `<label>${label} <input type="range" class="${cls}" min="0" max="${max}" step="${step}" value="${value}" dir="ltr" aria-label="${label} באחוזים"><output class="${cls}-out">${value}%</output></label>`;
      box.innerHTML =
        `<div class="ex-controls">` + slider("cg-tax", "מס על רווח", 60, 1, PAGE.tax) + slider("cg-rate", "ריבית ליום", 10, 0.5, PAGE.rate) +
        `<label>אורך המערך <input type="range" class="cg-len" min="${NMIN}" max="${NMAX}" step="1" value="${PAGE.prices.length}" dir="ltr" aria-label="אורך המערך, ${NMIN} עד ${NMAX}. שינוי מגריל מחירים באורך הזה"><output class="cg-len-out"></output></label>` +
        `<button type="button" class="md-button cg-draw">מערך אקראי</button></div>` +
        `<div class="ex-controls"><label class="st-plab">המחירים <input type="text" class="ex-num st-prices" value="${PAGE.prices.join(" ")}" dir="ltr" spellcheck="false" autocomplete="off" aria-label="המחירים לפי יום, ${NMIN} עד ${NMAX} מספרים שלמים מ-${PMIN} עד ${PMAX}, מופרדים ברווחים או בפסיקים"></label><p class="fl-err st-err" aria-live="polite"></p></div>` +
        `<div class="ex-controls"><span class="wv-presets">דוגמאות\u00a0: ` + Object.entries(ex).map(([k, t]) =>
          `<button type="button" class="md-button ex-preset" data-p="${k}" title="${t.title}">${t.name}</button>`).join(" ") + `</span></div>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button md-button--primary ex-next">היום הבא</button>` +
        `<button type="button" class="md-button ex-prev">היום הקודם</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` + speedSel(1800, 1100, 450) +
        `<button type="button" class="md-button ex-start">להתחלה</button>` +
        `<button type="button" class="md-button ex-end">לסוף</button><span class="ex-pos"></span></div>` +
        `<div class="st-chart cg-chart"></div>` +
        `<span class="viz-legend cg-key"><span><i class="s1"></i>מחזיקים במניה</span>${short ? `<span><i class="s2"></i>שורט</span>` : ""}<span><i class="cg-key-cash"></i>במזומן, עם ריבית</span></span>` +
        `<p class="wv-step" aria-live="polite"></p>` +
        `<div class="cg-days" data-steady tabindex="0" role="region" aria-label="הסכום הגדול ביותר במזומן בכל יום"></div>` +
        `<div class="cg-plans" data-steady></div>` +
        `<p class="ex-summary wv-sum"></p>`;
      const $ = (sel) => box.querySelector(sel);
      const taxEl = $(".cg-tax"), rateEl = $(".cg-rate"), lenEl = $(".cg-len"), pField = $(".st-prices"), err = $(".st-err"), chart = $(".cg-chart");
      const W = 640, H = 270, X0 = 44, X1 = W - 18, Y0 = 26, Y1 = H - 32;
      const X = (i) => X0 + ((i + 0.5) / st.prices.length) * (X1 - X0);
      const Y = (p) => Y1 - (p / st.top) * (Y1 - Y0);
      const steps = [5, 10, 20, 25, 50, 100];
      // the scale: five to eight lines, kept while a point is dragged
      const scale = () => {
        const hi = Math.max(...st.prices) * 1.08;
        st.tick = steps.find((s) => hi / s <= 8) || 100;
        st.top = Math.ceil(hi / st.tick) * st.tick;
      };
      const deal = ([i, m, j]) => `קנייה ביום ${ltr(i)}, מכירה ביום ${ltr(m)}` + (j === null ? "" : ` ושורט עד יום ${ltr(j)}`);
      const deals = (trades) => (trades.length ? trades.map(deal).join("; ") : "בלי עסקאות");

      const drawChart = (days, upto) => {
        const p = st.prices, n = p.length, trades = cgTrades(days, upto);
        let s = `<svg class="perf-chart st-live" viewBox="0 0 ${W} ${H}" role="group" aria-label="גרף המחירים לפי יום, עם התוכנית הטובה ביותר עד יום ${upto}">`;
        for (let v = 0; v <= st.top; v += st.tick) s += `<line class="grid" x1="${X0}" x2="${X1}" y1="${f(Y(v))}" y2="${f(Y(v))}"/><text class="tick" x="${X0 - 8}" y="${f(Y(v) + 4)}" text-anchor="end">${v}</text>`;
        s += `<rect class="st-cursor" x="${f(X(upto) - (X1 - X0) / n / 2)}" y="${Y0}" width="${f((X1 - X0) / n)}" height="${Y1 - Y0}"/>`;
        s += `<polyline class="st-price" points="${p.map((v, i) => `${f(X(i))},${f(Y(v))}`).join(" ")}"/>`;
        // the plan along the price line, day by day: in the stock, in a short, or in cash
        const mode = Array(n).fill(null);
        trades.forEach(([i, m, j]) => { for (let d = i; d < m; d++) mode[d] = "st-min"; if (j !== null) for (let d = m; d < j; d++) mode[d] = "st-max"; });
        for (let d = 0; d < upto; d++) {
          s += mode[d] ? `<line class="st-trade ${mode[d]}" x1="${f(X(d))}" y1="${f(Y(p[d]))}" x2="${f(X(d + 1))}" y2="${f(Y(p[d + 1]))}"/>`
            : `<line class="cg-cash" x1="${f(X(d))}" y1="${Y1}" x2="${f(X(d + 1))}" y2="${Y1}"/>`;
        }
        p.forEach((v, i) => {
          s += `<g class="st-pt${i === upto ? " is-cur" : ""}${i <= upto ? " is-seen" : ""}" data-i="${i}" tabindex="0" role="slider" aria-label="יום ${i}\u00a0: מחיר ${v}, גרירה או חיצים משנים" aria-valuemin="${PMIN}" aria-valuemax="${PMAX}" aria-valuenow="${v}"><circle cx="${f(X(i))}" cy="${f(Y(v))}" r="7"/><text x="${f(X(i))}" y="${f(Y(v) - 12)}" text-anchor="middle">${v}</text></g>` +
            `<text class="tick" x="${f(X(i))}" y="${Y1 + 20}" text-anchor="middle">${i}</text>`;
        });
        chart.innerHTML = s + `<line class="axis" x1="${X0}" x2="${X1}" y1="${Y1}" y2="${Y1}"/></svg>`;
      };
      const drawDays = (days) => {
        const cell = (d, kind, seen) => {
          if (!seen) return `<td></td>`;
          const v = kind === "wait" ? d.wait : d[kind] && d[kind].v;
          return `<td${(d.via || "wait") === kind ? ` class="is-best"` : ""}>${v === null || v === undefined ? "–" : money(v)}</td>`;
        };
        $(".cg-days").innerHTML = `<table><thead><tr><th>יום</th><th>מחיר</th><th>לחכות</th><th>לסיים לונג</th>${short ? "<th>לסיים שורט</th>" : ""}</tr></thead><tbody>` +
          days.map((d, j) => (j ? `<tr${j === st.k ? ` class="is-now"` : ""}><td>${ltr(j)}</td><td>${ltr(st.prices[j])}</td>${cell(d, "wait", j <= st.k)}${cell(d, "long", j <= st.k)}${short ? cell(d, "short", j <= st.k) : ""}</tr>` : "")).join("") + `</tbody></table>`;
      };
      const drawPlans = (plans) => {
        const hi = Math.max(0.0001, ...plans.map((q) => Math.max(q.gross, q.net)));
        const bar = (v, cls) => `<span class="cg-track"><span class="cg-bar ${cls}" style="width:${f(Math.max(0, v) / hi * 100)}%"></span></span>`;
        $(".cg-plans").innerHTML = `<p class="cg-title">התוכניות, לפני מס ואחריו</p>` + plans.map((q) =>
          `<div class="cg-plan${q.net >= plans[0].net - EPS ? " is-best" : ""}"><p class="cg-name"><b>${PLAN_NAMES[q.key]}</b> <span>${deals(q.trades)}</span></p>` +
          `<p class="cg-row"><span class="cg-lab">לפני מס</span>${bar(q.gross, "is-gross")}<span class="cg-val">${pct(q.gross)}</span></p>` +
          `<p class="cg-row"><span class="cg-lab">אחרי מס</span>${bar(q.net, "is-net")}<span class="cg-val">${pct(q.net)}</span></p></div>`).join("");
      };
      const stepText = (days) => {
        const j = st.k, d = days[j];
        if (!j) return `יום 0\u00a0: מתחילים עם ${ltr(100)} ₪ במזומן. המחיר ${ltr(st.prices[0])}.`;
        const mark = (kind) => ((d.via || "wait") === kind ? ` <span class="wv-ok">✅</span>` : "");
        let s = `יום ${j}, מחיר ${ltr(st.prices[j])}. לחכות עם ריבית\u00a0: ${money(d.wait)} ₪${mark("wait")}. לסיים לונג (${deal(d.long.deal)})\u00a0: ${money(d.long.v)} ₪${mark("long")}.`;
        if (short) s += d.short ? ` לסיים שורט (${deal(d.short.deal)})\u00a0: ${money(d.short.v)} ₪${mark("short")}.` : ` שורט עוד לא אפשרי, צריך קודם להחזיק במניה.`;
        return s;
      };
      const draw = () => {
        const n = st.prices.length, tax = Number(taxEl.value) / 100, rate = Number(rateEl.value) / 100;
        st.k = Math.min(st.k, n - 1);
        $(".cg-tax-out").textContent = `${taxEl.value}%`;
        $(".cg-rate-out").textContent = `${rateEl.value}%`;
        $(".cg-len-out").textContent = lenEl.value = n;
        const days = cgSolve(st.prices, tax, rate, short), plans = cgPlans(st.prices, tax, rate, short);
        drawChart(days, st.k);
        drawDays(days);
        drawPlans(plans);
        $(".ex-pos").textContent = `יום ${st.k} מתוך ${n - 1}`;
        $(".wv-step").innerHTML = stepText(days);
        const best = plans[0], other = plans[1];
        if (st.k < n - 1) { $(".wv-sum").innerHTML = `עד יום ${ltr(st.k)}\u00a0: ${money(days[st.k].cash)} ₪ על כל ${ltr(100)} ₪, ${deals(cgTrades(days, st.k))}.`; return; }
        const lost = best.net - other.net;
        $(".wv-sum").innerHTML = `<span class="wv-ok">התשובה\u00a0: תשואה ${pct(best.net)}.</span> ${deals(best.trades)}. ` +
          (short ? (best.net - plans[2].net > EPS ? `בלי שורט התשואה הייתה ${pct(plans[2].net)}.` : `כאן השורט לא מוסיף כלום.`)
            : lost > EPS ? `מי ששוכח מהמס בוחר תוכנית אחרת\u00a0: ${pct(other.gross)} לפני מס, ורק ${pct(other.net)} אחריו.` : `כאן המס לא משנה את הבחירה.`);
      };
      const stop = autoplay($(".ex-play"), $(".ex-speed"), {
        step: () => { st.k += 1; draw(); }, done: () => st.k >= st.prices.length - 1, restart: () => { st.k = 0; draw(); },
      });
      const setPrices = (p) => { stop(); err.textContent = ""; st.prices = p.slice(); st.k = p.length - 1; pField.value = p.join(" "); scale(); draw(); };
      const seed = seedControls(box, $(".cg-draw"), (rng) => setPrices(cgRandom(rng, Number(lenEl.value))));
      // prices that did not come from the draw: the link and the saved state take the field
      const ownPrices = () => { box.dvqSeed.input.value = ""; box.dvqSeedAt = 0; };
      $(".cg-draw").addEventListener("click", () => seed.draw());
      lenEl.addEventListener("input", () => { const v = Number(box.dvqSeed.input.value); if (v) box.dvqSeed.runSeed(v); else seed.draw(); });
      [taxEl, rateEl].forEach((el) => el.addEventListener("input", () => { stop(); draw(); }));
      pField.addEventListener("change", () => {
        const v = cgParse(pField.value);
        if (typeof v === "string") { err.textContent = `המחירים\u00a0: ${v}`; return; }
        ownPrices(); setPrices(v);
      });
      box.querySelectorAll(".ex-preset").forEach((b) => b.addEventListener("click", () => {
        const t = ex[b.dataset.p];
        taxEl.value = t.tax; rateEl.value = t.rate; ownPrices(); setPrices(t.prices);
      }));
      const go = (k) => { stop(); st.k = Math.max(0, Math.min(st.prices.length - 1, k)); draw(); };
      $(".ex-next").addEventListener("click", () => go(st.k + 1));
      $(".ex-prev").addEventListener("click", () => go(st.k - 1));
      $(".ex-start").addEventListener("click", () => go(0));
      $(".ex-end").addEventListener("click", () => go(st.prices.length - 1));

      // a point of the chart is dragged, or moved with the up and down keys
      let drag = null;
      const move = (i, v) => {
        const p = Math.max(PMIN, Math.min(PMAX, v));
        if (p === st.prices[i]) return;
        stop(); ownPrices(); err.textContent = ""; st.prices[i] = p; pField.value = st.prices.join(" "); draw();
        chart.querySelector(`.st-pt[data-i="${i}"]`).focus({ preventScroll: true });
      };
      chart.addEventListener("pointerdown", (e) => {
        const g = e.target.closest(".st-pt");
        if (!g) return;
        drag = Number(g.dataset.i);
        chart.setPointerCapture(e.pointerId);
        chart.classList.add("is-dragging");
        e.preventDefault();
      });
      chart.addEventListener("pointermove", (e) => {
        if (drag === null) return;
        const r = chart.querySelector("svg").getBoundingClientRect(), y = ((e.clientY - r.top) / r.height) * H;
        move(drag, Math.round(((Y1 - y) / (Y1 - Y0)) * st.top));
      });
      const end = () => { if (drag === null) return; drag = null; chart.classList.remove("is-dragging"); scale(); draw(); };
      chart.addEventListener("pointerup", end);
      chart.addEventListener("pointercancel", end);
      chart.addEventListener("keydown", (e) => {
        const g = e.target.closest(".st-pt");
        if (!g || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
        e.preventDefault(); e.stopPropagation();
        const i = Number(g.dataset.i), v = st.prices[i] + arrowStep(e);
        if (v > st.top || v < st.top / 3) { ownPrices(); st.prices[i] = Math.max(PMIN, Math.min(PMAX, v)); scale(); pField.value = st.prices.join(" "); draw(); chart.querySelector(`.st-pt[data-i="${i}"]`).focus({ preventScroll: true }); } else move(i, v);
      });
      scale();
      draw();
    },
  });

  dvqExplorers.register({
    views: { capgain: capgainView },
    cols: { capgain: { side: ".cg-plans" } },
    help: {
      capgain: "קובעים את המס ואת הריבית, ומקלידים מחירים, גוררים אותם על הגרף או בוחרים דוגמה. המחוון של האורך והכפתור ״מערך אקראי״ מגרילים מחירים. כל צעד הוא יום אחד\u00a0: הטבלה מראה כמה כסף יש על כל 100 ₪ בכל דרך להגיע למזומן, והירוק הוא הטוב ביותר. הגרף מראה את התוכנית שמגיעה לסכום הזה. ליד הגרף יש השוואה בין תוכניות, לפני מס ואחריו.",
    },
    models: { cgSolve, cgTrades, cgRun, cgPlans, cgRandom, cgParse, cgExamples: EXAMPLES },
  });
})();
