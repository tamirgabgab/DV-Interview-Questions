// kinds: capgain
//   capgain                0116        one to three stocks with prices to type, drag or draw, the tax and the rate as sliders, and the DP day by day: the most cash on every day and the best way out of each stock, the plan that reaches it on the chart, and the plans compared before the tax and after it; data-mode="short" (part b) also shorts
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests.
(() => {
  const { arrowStep, autoplay, f, ltr, mulberry32, seedControls, speedSel } = dvqExplorers.lib;
  const KMAX = 3, NMIN = 2, NMAX = 12, PMIN = 1, PMAX = 400, EPS = 1e-9;

  // --- the model: tools/figures/q0116.py in floating point ---------------------------------
  // A trade is [stock, buy day, sell day, cover day or null].
  const net = (gain, tax) => gain - tax * Math.max(0, gain);
  // The cash one share leaves: bought on day i, sold on day m, with a short up to day j.
  const cgShare = (stocks, tax, rate, [s, i, m, j]) => {
    const p = stocks[s], own = p[i] + net(p[m] - p[i], tax);
    return j === null ? own : own * (1 + rate) ** (j - m) + net(p[m] - p[j], tax);
  };
  // Every day: the most cash per 1 on day 0, waiting, and the best way out of each stock
  // (a long that ends today, or a short covered today); via is the trade that gave the cash.
  const cgSolve = (stocks, tax, rate, short) => {
    const days = [{ cash: 1, wait: null, out: [], via: null }];
    for (let j = 1; j < stocks[0].length; j++) {
      const d = { wait: days[j - 1].cash * (1 + rate), out: [], via: null };
      d.cash = d.wait;
      stocks.forEach((p, s) => {
        let best = null;
        const offer = (deal) => {
          const v = days[deal[1]].cash * cgShare(stocks, tax, rate, deal) / p[deal[1]];
          if (!best || v > best.v + EPS) best = { v, deal };
        };
        for (let i = 0; i < j; i++) {
          offer([s, i, j, null]);
          if (short) for (let m = i + 1; m < j; m++) offer([s, i, m, j]);
        }
        d.out.push(best);
        if (best.v > d.cash + EPS) { d.cash = best.v; d.via = best.deal; }
      });
      days.push(d);
    }
    return days;
  };
  const cgTrades = (days, last = days.length - 1) => {
    const out = [];
    for (let j = last; j > 0;) {
      const { via } = days[j];
      if (!via) j -= 1; else { out.unshift(via); j = via[1]; }
    }
    return out;
  };
  // The cash of a given plan on the last day, waiting with interest between its trades.
  const cgRun = (trades, stocks, tax, rate) => {
    let cash = 1, day = 0;
    trades.forEach((deal) => {
      cash *= (1 + rate) ** (deal[1] - day) * cgShare(stocks, tax, rate, deal) / stocks[deal[0]][deal[1]];
      day = deal[3] === null ? deal[2] : deal[3];
    });
    return cash * (1 + rate) ** (stocks[0].length - 1 - day);
  };
  // The plans the box compares, each before the tax and after it.
  const cgPlans = (stocks, tax, rate, short) => {
    const plan = (key, trades) => ({ key, trades, gross: cgRun(trades, stocks, 0, rate) - 1, net: cgRun(trades, stocks, tax, rate) - 1 });
    const out = [plan("best", cgTrades(cgSolve(stocks, tax, rate, short))), plan("notax", cgTrades(cgSolve(stocks, 0, rate, short)))];
    if (short) out.push(plan("noshort", cgTrades(cgSolve(stocks, tax, rate, false))));
    const hold = stocks.map((p, s) => plan("hold", [[s, 0, p.length - 1, null]]));
    out.push(hold.reduce((a, b) => (b.net > a.net + EPS ? b : a)), plan("cash", []));
    return out;
  };
  // Three random walks: every day up or down by at most a fifth. The first days do not
  // depend on n, so a longer draw of the same seed continues the shorter one.
  const STARTS = [100, 60, 150];
  const cgRandom = (rnd, n = 7) => {
    const out = STARTS.map((p) => [p]);
    for (let d = 1; d < n; d++) out.forEach((p) => p.push(Math.max(20, Math.min(PMAX, Math.round(p[d - 1] * (0.8 + 0.42 * rnd()))))));
    return out;
  };
  const cgParse = (text) => {
    const parts = String(text).split(/[\s,،]+/).filter(Boolean);
    if (parts.some((v) => !/^\d+$/.test(v))) return "יש בשדה משהו שהוא לא מספר שלם.";
    const v = parts.map(Number);
    if (v.length < NMIN || v.length > NMAX) return `צריך ${NMIN} עד ${NMAX} מחירים, וכתובים ${v.length}.`;
    if (v.some((x) => x < PMIN || x > PMAX)) return `כל מחיר הוא מספר שלם מ-${PMIN} עד ${PMAX}.`;
    return v;
  };
  // The examples of each box: the prices of its stocks, tax and rate in percent.
  const PAGE = { name: "דוגמת העמוד", stocks: [[100, 130, 100, 95, 160], [80, 70, 40, 60, 100]], tax: 25, rate: 1, title: "הדוגמה של השאלה" };
  const EXAMPLES = {
    tax: {
      page: PAGE,
      daily: { name: "מחליפים כל יום", stocks: [[100, 150, 100, 150, 100], [80, 60, 90, 60, 100]], tax: 25, rate: 1, title: "כל יום מניה אחרת עולה, והעליות מצדיקות את המס" },
      high: { name: "מס גבוה", stocks: [[100, 140, 136, 180, 175, 230], [80, 80, 82, 82, 83, 83]], tax: 50, rate: 1, title: "בלי מס יש חמש עסקאות, ועם מס אחת" },
      rate: { name: "הריבית מנצחת", stocks: [[100, 103, 106, 109], [200, 203, 208, 214]], tax: 25, rate: 2.5, title: "המניות עולות, אבל אחרי מס הן נותנות פחות מהריבית" },
      one: { name: "מניה אחת", stocks: [[100, 200, 196, 300]], tax: 25, rate: 1, title: "הירידה קטנה מדי כדי להצדיק את המס" },
    },
    short: {
      page: PAGE,
      deep: { name: "ירידה עמוקה", stocks: [[100, 200, 100, 300]], tax: 25, rate: 0, title: "הדוגמה מהטבלה : מניה אחת, בלי ריבית" },
      lose: { name: "קונים כדי לשרט", stocks: [[100, 98, 60, 90]], tax: 25, rate: 1, title: "קונים ומוכרים בהפסד, רק כדי שיהיה מותר לפתוח שורט" },
      skip: { name: "שורט מיותר", stocks: [[100, 80, 70, 65]], tax: 25, rate: 2, title: "ההפסד בדרך לשורט גדול מהרווח שלו" },
      early: { name: "ריבית גבוהה", stocks: [[100, 200, 201, 100]], tax: 25, rate: 5, title: "מוכרים ב-200 ולא ב-201, כי הכסף צובר ריבית יום נוסף" },
    },
  };
  const PLAN_NAMES = {
    best: "הטובה ביותר אחרי מס", notax: "הטובה ביותר אם שוכחים מהמס", noshort: "הטובה ביותר בלי שורט",
    hold: "להחזיק מניה אחת עד הסוף", cash: "להישאר במזומן",
  };
  const pct = (v) => ltr(`${(v * 100 + 1e-7).toFixed(1).replace(/\.0$/, "").replace(/^-0$/, "0").replace("-", "−")}%`);
  const money = (v) => ltr((v * 100 + 1e-7).toFixed(1).replace(/\.0$/, ""));

  const capgainView = () => ({
    mount(box) {
      const short = box.dataset.mode === "short", ex = EXAMPLES[short ? "short" : "tax"], NB = "\u00a0";
      // st.all always holds three stocks of one length; the box shows and solves the first st.count
      const st = { all: [], count: PAGE.stocks.length, k: PAGE.stocks[0].length - 1, top: 0 };
      const days0 = PAGE.stocks[0].length;
      const slider = (cls, label, [min, max, step, value], unit, aria) =>
        `<label>${label} <input type="range" class="${cls}" min="${min}" max="${max}" step="${step}" value="${value}" dir="ltr" aria-label="${aria}"><output class="${cls}-out">${value}${unit}</output></label>`;
      box.innerHTML =
        `<div class="ex-controls">` + slider("cg-tax", "מס על רווח", [0, 60, 1, PAGE.tax], "%", "מס על רווח באחוזים") + slider("cg-rate", "ריבית ליום", [0, 10, 0.5, PAGE.rate], "%", "ריבית ליום באחוזים") +
        slider("cg-count", "מספר מניות", [1, KMAX, 1, st.count], "", `מספר המניות, 1 עד ${KMAX}`) +
        slider("cg-len", "מספר ימים", [NMIN, NMAX, 1, days0], "", `מספר הימים, ${NMIN} עד ${NMAX}. שינוי מגריל מחירים באורך הזה`) +
        `</div>` +
        `<div class="ex-controls cg-fields">` + STARTS.map((_, s) =>
          `<label class="st-plab cg-f${s}">מניה ${s + 1} <input type="text" class="ex-num st-prices" data-s="${s}" dir="ltr" spellcheck="false" autocomplete="off" aria-label="המחירים של מניה ${s + 1} לפי יום, ${NMIN} עד ${NMAX} מספרים שלמים מ-${PMIN} עד ${PMAX}, מופרדים ברווחים או בפסיקים"></label>`).join("") +
        `<p class="fl-err st-err" aria-live="polite"></p></div>` +
        `<div class="ex-controls"><span class="wv-presets">דוגמאות${NB}: ` + Object.entries(ex).map(([k, t]) =>
          `<button type="button" class="md-button ex-preset" data-p="${k}" title="${t.title}">${t.name}</button>`).join(" ") + `</span><button type="button" class="md-button cg-draw">מחירים אקראיים</button></div>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button md-button--primary ex-next">היום הבא</button>` +
        `<button type="button" class="md-button ex-prev">היום הקודם</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` + speedSel(1800, 1100, 450) +
        `<button type="button" class="md-button ex-start">להתחלה</button>` +
        `<button type="button" class="md-button ex-end">לסוף</button><span class="ex-pos"></span></div>` +
        `<div class="st-chart cg-chart"></div>` +
        `<span class="viz-legend cg-key"></span>` +
        `<p class="wv-step" aria-live="polite"></p>` +
        `<div class="cg-days" data-steady tabindex="0" role="region" aria-label="הסכום הגדול ביותר במזומן בכל יום"></div>` +
        `<div class="cg-plans" data-steady></div>` +
        `<p class="ex-summary wv-sum"></p>`;
      const $ = (sel) => box.querySelector(sel);
      const taxEl = $(".cg-tax"), rateEl = $(".cg-rate"), countEl = $(".cg-count"), lenEl = $(".cg-len");
      const fields = [...box.querySelectorAll(".st-prices")], err = $(".st-err"), chart = $(".cg-chart");
      const W = 640, H = 270, X0 = 44, X1 = W - 18, Y0 = 26, Y1 = H - 32;
      const stocks = () => st.all.slice(0, st.count), size = () => st.all[0].length;
      const X = (i) => X0 + ((i + 0.5) / size()) * (X1 - X0);
      const Y = (p) => Y1 - (p / st.top) * (Y1 - Y0);
      const steps = [5, 10, 20, 25, 50, 100];
      // the scale: five to eight lines, kept while a point is dragged
      const scale = () => {
        const hi = Math.max(...stocks().flat()) * 1.08;
        st.tick = steps.find((v) => hi / v <= 8) || 100;
        st.top = Math.ceil(hi / st.tick) * st.tick;
      };
      const deal = ([s, i, m, j]) => `מניה ${ltr(s + 1)} מיום ${ltr(i)} עד ${ltr(m)}` + (j === null ? "" : ` ושורט עד ${ltr(j)}`);
      const deals = (trades) => (trades.length ? trades.map(deal).join("; ") : "בלי עסקאות");

      // Where a price is written around its point: the dearest of the day above, the cheapest
      // below, and one in the middle on the side that has room (nowhere when neither has).
      const labelAt = (s, d) => {
        const y = Y(st.all[s][d]), rest = stocks().map((p, t) => ({ y: Y(p[d]), t })).filter((q) => q.t !== s);
        const above = rest.filter((q) => q.y < y || (q.y === y && q.t < s)), below = rest.filter((q) => !above.includes(q));
        if (!above.length) return -12;
        if (!below.length) return 21;
        if (Math.min(...above.map((q) => y - q.y)) >= 32) return -12;
        return Math.min(...below.map((q) => q.y - y)) >= 32 ? 21 : null;
      };
      const drawChart = (days, upto) => {
        const all = stocks(), n = size(), trades = cgTrades(days, upto);
        let s = `<svg class="perf-chart st-live" viewBox="0 0 ${W} ${H}" role="group" aria-label="גרף המחירים לפי יום, עם התוכנית הטובה ביותר עד יום ${upto}">`;
        for (let v = 0; v <= st.top; v += st.tick) s += `<line class="grid" x1="${X0}" x2="${X1}" y1="${f(Y(v))}" y2="${f(Y(v))}"/><text class="tick" x="${X0 - 8}" y="${f(Y(v) + 4)}" text-anchor="end">${v}</text>`;
        s += `<rect class="st-cursor" x="${f(X(upto) - (X1 - X0) / n / 2)}" y="${Y0}" width="${f((X1 - X0) / n)}" height="${Y1 - Y0}"/>`;
        all.forEach((p, t) => { s += `<polyline class="st-price cg-s${t}" points="${p.map((v, i) => `${f(X(i))},${f(Y(v))}`).join(" ")}"/>`; });
        // the plan along the price lines, day by day: in a stock, in a short of it, or in cash
        const mode = Array(n).fill(null), named = new Set();
        trades.forEach(([t, i, m, j]) => {
          for (let d = i; d < m; d++) mode[d] = [t, ""];
          if (j !== null) for (let d = m; d < j; d++) mode[d] = [t, " is-short"];
          [i, m, j].forEach((d) => named.add(`${t}.${d}`));
        });
        for (let d = 0; d < upto; d++) {
          if (!mode[d]) { s += `<line class="cg-cash" x1="${f(X(d))}" y1="${Y1}" x2="${f(X(d + 1))}" y2="${Y1}"/>`; continue; }
          const [t, cls] = mode[d], p = all[t];
          s += `<line class="st-trade cg-s${t}${cls}" x1="${f(X(d))}" y1="${f(Y(p[d]))}" x2="${f(X(d + 1))}" y2="${f(Y(p[d + 1]))}"/>`;
        }
        for (let i = 0; i < n; i++) s += `<text class="tick" x="${f(X(i))}" y="${Y1 + 20}" text-anchor="middle">${i}</text>`;
        // every price is written while there is room; then only those of the plan and of the day
        const few = all.length === 1 || all.length * n <= 12;
        all.forEach((p, t) => p.forEach((v, i) => {
          const dy = few || i === upto || named.has(`${t}.${i}`) ? labelAt(t, i) : null;
          s += `<g class="st-pt cg-p${t}${i === upto ? " is-cur" : ""}${i <= upto ? " is-seen" : ""}" data-s="${t}" data-i="${i}" tabindex="0" role="slider" aria-label="מניה ${t + 1}, יום ${i}${NB}: מחיר ${v}, גרירה או חיצים משנים" aria-valuemin="${PMIN}" aria-valuemax="${PMAX}" aria-valuenow="${v}">` +
            `<circle class="cg-hit" cx="${f(X(i))}" cy="${f(Y(v))}" r="15"/><circle cx="${f(X(i))}" cy="${f(Y(v))}" r="6"/>${dy === null ? "" : `<text x="${f(X(i))}" y="${f(Y(v) + dy)}" text-anchor="middle">${v}</text>`}</g>`;
        }));
        chart.innerHTML = s + `<line class="axis" x1="${X0}" x2="${X1}" y1="${Y1}" y2="${Y1}"/></svg>`;
      };
      const drawDays = (days) => {
        const cell = (v, best, tag = "") => `<td${best ? ` class="is-best"` : ""}>${money(v)}${tag}</td>`;
        $(".cg-days").innerHTML = `<table><thead><tr><th>יום</th><th>לחכות</th>${stocks().map((_, s) => `<th class="cg-h${s}">מניה ${s + 1}</th>`).join("")}</tr></thead><tbody>` +
          days.map((d, j) => {
            if (!j) return "";
            const seen = j <= st.k, cells = seen
              ? cell(d.wait, !d.via) + d.out.map((o) => cell(o.v, d.via === o.deal, o.deal[3] === null ? "" : ` <small aria-label="בשורט" role="img">↘</small>`)).join("")
              : `<td></td>`.repeat(1 + st.count);
            return `<tr${j === st.k ? ` class="is-now"` : ""}><td>${ltr(j)}</td>${cells}</tr>`;
          }).join("") + `</tbody></table>`;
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
        if (!j) return `יום 0${NB}: מתחילים עם ${ltr(100)} ₪ במזומן.`;
        const mark = (on) => (on ? ` <span class="wv-ok">✅</span>` : "");
        return `יום ${ltr(j)}. לחכות עם ריבית${NB}: ${money(d.wait)} ₪${mark(!d.via)}. ` + d.out.map((o) => {
          const [s, i, m, c] = o.deal;
          const what = c === null ? `למכור מניה ${ltr(s + 1)} שנקנתה ביום ${ltr(i)}` : `לסגור שורט על מניה ${ltr(s + 1)}, שנקנתה ביום ${ltr(i)} ונמכרה ביום ${ltr(m)}`;
          return `${what}${NB}: ${money(o.v)} ₪${mark(d.via === o.deal)}.`;
        }).join(" ");
      };
      const drawKey = () => {
        $(".cg-key").innerHTML = stocks().map((_, s) => `<span><i class="cg-k${s}"></i>מניה ${s + 1}</span>`).join("") +
          (short ? `<span><i class="cg-key-short"></i>מקווקו, ובטבלה ↘${NB}: שורט</span>` : "") + `<span><i class="cg-key-cash"></i>במזומן, עם ריבית</span>`;
      };
      const draw = () => {
        const n = size(), tax = Number(taxEl.value) / 100, rate = Number(rateEl.value) / 100, now = stocks();
        st.k = Math.min(st.k, n - 1);
        $(".cg-tax-out").textContent = `${taxEl.value}%`;
        $(".cg-rate-out").textContent = `${rateEl.value}%`;
        $(".cg-count-out").textContent = countEl.value = st.count;
        $(".cg-len-out").textContent = lenEl.value = n;
        fields.forEach((el, s) => { el.closest("label").hidden = s >= st.count; });
        const days = cgSolve(now, tax, rate, short), plans = cgPlans(now, tax, rate, short);
        drawChart(days, st.k);
        drawKey();
        drawDays(days);
        drawPlans(plans);
        $(".ex-pos").textContent = `יום ${st.k} מתוך ${n - 1}`;
        $(".wv-step").innerHTML = stepText(days);
        const best = plans[0], other = plans[1];
        if (st.k < n - 1) { $(".wv-sum").innerHTML = `עד יום ${ltr(st.k)}${NB}: ${money(days[st.k].cash)} ₪ על כל ${ltr(100)} ₪, ${deals(cgTrades(days, st.k))}.`; return; }
        const lost = best.net - other.net;
        $(".wv-sum").innerHTML = `<span class="wv-ok">התשובה${NB}: תשואה ${pct(best.net)}.</span> ${deals(best.trades)}. ` +
          (short ? (best.net - plans[2].net > EPS ? `בלי שורט התשואה הייתה ${pct(plans[2].net)}.` : `כאן השורט לא מוסיף כלום.`)
            : lost > EPS ? `מי ששוכח מהמס בוחר תוכנית אחרת${NB}: ${pct(other.gross)} לפני מס, ורק ${pct(other.net)} אחריו.` : `כאן המס לא משנה את הבחירה.`);
      };
      const stop = autoplay($(".ex-play"), $(".ex-speed"), {
        step: () => { st.k += 1; draw(); }, done: () => st.k >= size() - 1, restart: () => { st.k = 0; draw(); },
      });
      const show = () => fields.forEach((el, s) => { el.value = st.all[s].join(" "); });
      // new prices for the first stocks; the ones not given (and not shown) come from a fixed draw
      const setStocks = (given) => {
        const n = given[0].length, spare = cgRandom(mulberry32(7), n);
        stop(); err.textContent = "";
        st.all = spare.map((p, s) => (given[s] || p).slice());
        st.k = n - 1; show(); scale(); draw();
      };
      const seed = seedControls(box, $(".cg-draw"), (rng) => setStocks(cgRandom(rng, Number(lenEl.value))));
      // prices that did not come from the draw: the link and the saved state take the fields
      const ownPrices = () => { box.dvqSeed.input.value = ""; box.dvqSeedAt = 0; };
      $(".cg-draw").addEventListener("click", () => seed.draw());
      lenEl.addEventListener("input", () => { const v = Number(box.dvqSeed.input.value); if (v) box.dvqSeed.runSeed(v); else seed.draw(); });
      countEl.addEventListener("input", () => { stop(); err.textContent = ""; st.count = Number(countEl.value); show(); scale(); draw(); });
      [taxEl, rateEl].forEach((el) => el.addEventListener("input", () => { stop(); draw(); }));
      // the shown fields are taken together: each a legal list, and all of one length
      fields.forEach((el) => el.addEventListener("change", () => {
        const got = fields.map((x) => cgParse(x.value)), s = Number(el.dataset.s);
        if (s >= st.count) {   // a hidden stock, set by a link
          if (typeof got[s] !== "string" && got[s].length === size()) st.all[s] = got[s];
          return;
        }
        const bad = got.findIndex((v, t) => t < st.count && typeof v === "string");
        if (bad >= 0) { err.textContent = `מניה ${bad + 1}${NB}: ${got[bad]}`; return; }
        const odd = got.findIndex((v, t) => t < st.count && v.length !== got[0].length);
        if (odd >= 0) { err.textContent = `לכל המניות צריך אותו מספר ימים${NB}: במניה 1 כתובים ${got[0].length} מחירים, ובמניה ${odd + 1} כתובים ${got[odd].length}.`; return; }
        ownPrices();
        setStocks(got.map((v, t) => (t < st.count || (typeof v !== "string" && v.length === got[0].length) ? v : null)));
      }));
      box.querySelectorAll(".ex-preset").forEach((b) => b.addEventListener("click", () => {
        const t = ex[b.dataset.p];
        taxEl.value = t.tax; rateEl.value = t.rate; st.count = t.stocks.length;
        ownPrices(); setStocks(t.stocks);
      }));
      const go = (k) => { stop(); st.k = Math.max(0, Math.min(size() - 1, k)); draw(); };
      $(".ex-next").addEventListener("click", () => go(st.k + 1));
      $(".ex-prev").addEventListener("click", () => go(st.k - 1));
      $(".ex-start").addEventListener("click", () => go(0));
      $(".ex-end").addEventListener("click", () => go(size() - 1));

      // a point of the chart is dragged, or moved with the up and down keys
      let drag = null;
      const move = (s, i, v, rescale = false) => {
        const p = Math.max(PMIN, Math.min(PMAX, v));
        if (p === st.all[s][i]) return;
        stop(); ownPrices(); err.textContent = ""; st.all[s][i] = p; show();
        if (rescale) scale();
        draw();
        chart.querySelector(`.st-pt[data-s="${s}"][data-i="${i}"]`).focus({ preventScroll: true });
      };
      chart.addEventListener("pointerdown", (e) => {
        const g = e.target.closest(".st-pt");
        if (!g) return;
        drag = [Number(g.dataset.s), Number(g.dataset.i)];
        chart.setPointerCapture(e.pointerId);
        chart.classList.add("is-dragging");
        e.preventDefault();
      });
      chart.addEventListener("pointermove", (e) => {
        if (drag === null) return;
        const r = chart.querySelector("svg").getBoundingClientRect(), y = ((e.clientY - r.top) / r.height) * H;
        move(...drag, Math.round(((Y1 - y) / (Y1 - Y0)) * st.top));
      });
      const end = () => { if (drag === null) return; drag = null; chart.classList.remove("is-dragging"); scale(); draw(); };
      chart.addEventListener("pointerup", end);
      chart.addEventListener("pointercancel", end);
      chart.addEventListener("keydown", (e) => {
        const g = e.target.closest(".st-pt");
        if (!g || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
        e.preventDefault(); e.stopPropagation();
        const s = Number(g.dataset.s), i = Number(g.dataset.i), v = st.all[s][i] + arrowStep(e);
        move(s, i, v, v > st.top || Math.max(...stocks().flat()) < st.top / 3);
      });
      setStocks(PAGE.stocks);
    },
  });

  dvqExplorers.register({
    views: { capgain: capgainView },
    cols: { capgain: { side: ".cg-plans" } },
    help: {
      capgain: "קובעים את המס, את הריבית, כמה מניות וכמה ימים. את המחירים מקלידים, גוררים על הגרף, מגרילים או לוקחים מדוגמה; שינוי של מספר הימים מגריל מחירים חדשים. כל צעד הוא יום אחד\u00a0: הטבלה מראה כמה כסף יהיה במזומן על כל 100 ₪, אם מחכים או אם יוצאים היום מכל אחת מהמניות, והירוק הוא הטוב ביותר. הקו העבה בגרף הוא התוכנית שמגיעה לסכום הזה. לידו יש השוואה בין תוכניות, לפני מס ואחריו.",
    },
    models: { cgSolve, cgTrades, cgRun, cgPlans, cgRandom, cgParse, cgExamples: EXAMPLES },
  });
})();
