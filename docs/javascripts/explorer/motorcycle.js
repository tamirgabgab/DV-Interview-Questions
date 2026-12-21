// kinds: motorcycle
//   motorcycle             0026        the bicycle box: sliders for the walking (or running) and riding times in minutes, 1 to 5 riders, four plans (the riders wait, walk meanwhile, the shuttle, the relay) played on the road and the chart, a km field, a second plan dashed; the proof panel: how far each rider rides against the arrival times
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests. The kind keeps its old name (the question was three
// people and a motorcycle until 2026-12-17).
(() => {
  const { EPS, f, fmt, ltr, counted } = dvqExplorers.lib;
  const NB = "\u00a0";

  // Two riders (k = 2), units AB = 1 and ride time 1: the segments, points and phase ends of
  // the shuttle (Q: the walker when the passenger drops, C: the pick-up, D: the drop, E: the
  // passenger at the pick-up).
  const motorcyclePlan = (alpha) => {
    const x = (alpha - 1) / (alpha * (alpha + 3));
    const y = (alpha + 1) / (alpha * (alpha + 3));
    const z = alpha * x;
    const Q = y, C = y + x, D = C + z, E = D + x;
    const t1 = D, t2 = D + z, T = t2 + (1 - C);
    return { x, y, z, r: y, Q, C, D, E, t1, t2, T };
  };

  // k friends who need a ride and one rider: the plans as knots [time, position] per
  // traveller, in units of AB = 1 and t1 = 1 (on foot 1 / alpha). "optimal" is the shuttle
  // (every rider rides the same stretch, nobody waits, all arrive together at
  // ((2k - 1) alpha + 1) / (alpha + 2k - 1)); "wait": the riders wait at A and are driven one
  // by one; "meanwhile": they walk and the returning bicycle picks them up one by one and
  // drives each to B; "relay": the k + 1 friends in groups of two (at most), group g walks to
  // g/m, rides one m-th of the road, leaves the bicycle there and walks on. `driver` is the
  // rider's knots: the bicycle's, except in the relay, where he walks on after it.
  const motorcycleRiders = (strategy, alpha, k) => {
    const a = alpha, bike = [[0, 0]], riders = Array.from({ length: k }, () => [[0, 0]]);
    const meet = (bikePos, walker, t) => t + (bikePos - walker) / (1 + 1 / a);   // the time the returning bicycle meets the walking group
    let t = 0, T, driver = null;
    if (strategy === "relay") {
      const m = Math.ceil((k + 1) / 2);
      T = 1 / m + (1 - 1 / m) * a;
      const all = [];
      for (let g = 0; g < m; g++) {
        const s = (g * a) / m, x0 = g / m, x1 = (g + 1) / m;
        if (g > 0) bike.push([s, x0]);
        bike.push([s + 1 / m, x1]);
        for (let p = 0; p < (2 * g + 2 <= k + 1 ? 2 : 1); p++) {
          const kn = [[0, 0]];
          if (g > 0) kn.push([s, x0]);
          kn.push([s + 1 / m, x1]);
          if (x1 < 1 - 1e-12) kn.push([T, 1]);
          all.push(kn);
        }
      }
      if (bike[bike.length - 1][0] < T - 1e-12) bike.push([T, 1]);
      driver = all[0];
      all.slice(1).forEach((kn, i) => { riders[i] = kn; });
    } else if (strategy === "wait") {
      for (let i = 0; i < k; i++) {
        riders[i].push([t, 0], [t + 1, 1]);
        bike.push([t + 1, 1]);
        if (i < k - 1) bike.push([t + 2, 0]);
        t += i < k - 1 ? 2 : 1;
      }
      T = t;
    } else if (strategy === "meanwhile") {
      for (let i = 0; i < k; i++) {
        const P = t / a;                             // the group walks from A at 1 / alpha
        riders[i].push([t, P], [t + 1 - P, 1]);
        bike.push([t + 1 - P, 1]);
        const tb = t + 1 - P;
        if (i < k - 1) { const tm = meet(1, tb / a, tb); bike.push([tm, tm / a]); t = tm; } else t = tb;
      }
      T = t;
    } else {
      const ride = (a + 1) / (a + 2 * k - 1);
      for (let i = 0; i < k; i++) {
        const P = t / a, D = P + ride, q = t + ride;
        riders[i].push([t, P], [q, D]);
        bike.push([q, D]);
        if (i < k - 1) { const tm = meet(D, q / a, q); bike.push([tm, tm / a]); t = tm; } else t = q;
      }
      T = t;
      riders.forEach((r) => { const [q, D] = r[r.length - 1]; if (D < 1 - 1e-12) r.push([q + (1 - D) * a, 1]); });
    }
    riders.forEach((r) => { if (r[r.length - 1][0] < T - 1e-12) r.push([T, r[r.length - 1][1]]); });
    if (!driver) driver = bike;
    const times = [...new Set([...bike, ...driver, ...riders.flat()].map(([u]) => Math.round(u * 1e9) / 1e9))].sort((u, v) => u - v);
    return { T, bike, driver, riders, times, ride: strategy === "optimal" ? (a + 1) / (a + 2 * k - 1) : strategy === "relay" ? 1 / Math.ceil((k + 1) / 2) : null };
  };
  const motorcycleInterp = (knots, t) => {
    if (t <= knots[0][0]) return knots[0][1];
    for (let i = 1; i < knots.length; i++) {
      const [t0, x0] = knots[i - 1], [t1, x1] = knots[i];
      if (t <= t1 + 1e-12) return t1 - t0 < 1e-12 ? x1 : x0 + ((t - t0) / (t1 - t0)) * (x1 - x0);
    }
    return knots[knots.length - 1][1];
  };
  // [bicycle, rider 1 .. rider k, the rider] at time t
  const motorcycleAt = (plan, t) => [motorcycleInterp(plan.bike, t), ...plan.riders.map((r) => motorcycleInterp(r, t)), motorcycleInterp(plan.driver, t)];
  const motorcycleTimeK = (alpha, k) => ((2 * k - 1) * alpha + 1) / (alpha + 2 * k - 1);
  const motorcycleTimeRelay = (alpha, k) => { const m = Math.ceil((k + 1) / 2); return 1 / m + (1 - 1 / m) * alpha; };
  // When each rider of a plan reaches B and how long he then waits there for the last one.
  const motorcycleWaits = (plan) => plan.riders.map((r) => {
    const at = r.find(([, v]) => v >= 1 - 1e-12)[0];
    return { at, wait: plan.T - at };
  });
  // A number for the reader: a fraction with a denominator up to 16 when it is one (3/5 as
  // on the page), otherwise three decimals without trailing zeros.
  const motorcycleExact = (v) => {
    for (let q = 1; q <= 16; q++) {
      const p = Math.round(v * q);
      if (Math.abs(p / q - v) < 1e-9) return q === 1 ? String(p) : `${p}/${q}`;
    }
    return String(Number(v.toFixed(3)));
  };
  // The proof panel: every rider but the last rides d and walks on; the bicycle rides back to
  // the walking group each time, and takes the last rider from where it meets him to B. Every
  // rider who walks at the end reaches B at d + alpha (1 - d) (falling in d: the group walks
  // all the time it is not riding); the last rider, with the rider, at
  // 1 + 2 (k - 1) (alpha - 1) d / (alpha + 1) (rising in d: each trip back is longer). So the
  // latest is smallest where they are equal, d = (alpha + 1) / (alpha + 2k - 1). The drops
  // stay before B for d up to (alpha + 1) / (alpha + 2k - 3). C and meet: the pick-up of the
  // second rider and its time.
  const motorcycleDrop = (alpha, d, k = 2) => {
    const meet = d + (d - d / alpha) / (1 + 1 / alpha), C = meet / alpha;
    const passenger = d + (1 - d) * alpha, walker = 1 + (2 * (k - 1) * (alpha - 1) * d) / (alpha + 1);
    return { meet, C, passenger, walker, T: Math.max(passenger, walker) };
  };
  const motorcycleDropMax = (alpha, k) => (k <= 2 ? 1 : (alpha + 1) / (alpha + 2 * k - 3));

  // Josephus (0016): person 0 stays, the next L - 1 leave, and so on around.
  const josephusRun = (n, L) => {
    const circle = Array.from({ length: n }, (_, i) => i);
    let i = 0;
    while (circle.length > 1) {
      const leave = Math.min(L - 1, circle.length - 1);   // fixed before anyone leaves
      for (let s = 0; s < leave; s++) {
        const j = (i + 1) % circle.length;
        circle.splice(j, 1);
        if (j < i) i -= 1;
      }
      i = (i + 1) % circle.length;
    }
    return circle[0];
  };
  const motorcycleView = () => ({
    mount(box) {
      const defaults = { t0: Number(box.dataset.t0 || 150), t1: Number(box.dataset.t1 || 30), k: Number(box.dataset.k || 3), km: null, cmp: "none" };
      const st = { ...defaults, strategy: "optimal", t: 0, drop: null };   // drop: the proof's d, null = the plan's
      const NAMES = { wait: "השאר מחכים ב-A", meanwhile: "השאר הולכים בינתיים", optimal: "הלוך-חזור", relay: "שליחים" };
      const CLS = ["s1", "s2", "s3", "s4", "s5"];
      const name = (s) => NAMES[s];
      box.innerHTML =
        `<div class="ex-controls">` +
        `<label><span>ברגל, כל הדרך t0 (דקות)</span><input type="range" class="ex-t0" min="30" max="600" step="15" value="${st.t0}" dir="ltr"><output class="out-t0"></output></label>` +
        `<label><span>ברכיבה, כל הדרך t1 (דקות)</span><input type="range" class="ex-t1" min="10" max="120" step="5" value="${st.t1}" dir="ltr"><output class="out-t1"></output></label>` +
        `<label><span>כמה צריכים הסעה</span><input type="range" class="ex-k" min="1" max="5" step="1" value="${st.k}" dir="ltr" aria-label="כמה חברים צריכים הסעה"><output class="out-k">${st.k}</output></label>` +
        `<label>המרחק AB (ק"מ, ריק = בלי יחידות) <input type="number" class="ex-num ex-km" min="1" max="10000" step="any" dir="ltr" placeholder="–" aria-label="המרחק מ-A ל-B בקילומטרים"></label>` +
        `<label>התוכנית <select class="ex-strategy">` + Object.keys(NAMES).map((k) => `<option value="${k}"${k === "optimal" ? " selected" : ""}>${NAMES[k]}</option>`).join("") + `</select></label>` +
        `<label>להשוואה עם <select class="ex-cmp" aria-label="תוכנית שנייה על הגרף"><option value="none">ללא</option>` + Object.keys(NAMES).map((k) => `<option value="${k}">${NAMES[k]}</option>`).join("") + `</select></label>` +
        `<button type="button" class="md-button ex-reset">חזרה לערכים של השאלה</button></div>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button md-button--primary ex-play">הפעלה</button>` +
        `<label>הקצב <select class="ex-speed"><option value="5">5 דקות בשנייה</option><option value="10" selected>10 דקות בשנייה</option><option value="20">20 דקות בשנייה</option><option value="40">40 דקות בשנייה</option></select></label>` +
        `<label class="ex-scrub"><span>הזמן</span><input type="range" class="ex-t" min="0" max="1" step="0.001" value="0" dir="ltr"><output class="out-t" dir="ltr"></output></label></div>` +
        `<div class="road-box"></div>` +
        `<div class="road-sum"><p class="ex-summary" aria-live="polite"></p></div>` +
        `<p class="ex-title road-title"></p><div class="road-chart"></div>` +
        `<span class="viz-legend road-legend"></span>` +
        `<section class="ex-proof road-proof"><p class="ex-proof-title">שלב ההוכחה${NB}: כמה כל נוסע רוכב</p>` +
        `<div class="ex-controls"><label><span>הנוסע הראשון יורד אחרי d</span><input type="range" class="ex-drop" min="0" max="1" step="0.005" value="0.6" dir="ltr" aria-label="כמה כל נוסע רוכב, חלק מהדרך"><output class="out-drop"></output></label>` +
        `<button type="button" class="md-button ex-drop-best">ה-d של התוכנית</button></div>` +
        `<p class="ex-title road-drop-title"></p><div class="road-drop"></div>` +
        `<span class="viz-legend road-drop-legend"></span>` +
        `<p class="road-drop-text"></p></section>`;
      const $ = (sel) => box.querySelector(sel);
      const play = $(".ex-play"), speed = $(".ex-speed"), scrub = $(".ex-t"), summary = $(".ex-summary");
      const road = $(".road-box"), chart = $(".road-chart"), strategy = $(".ex-strategy"), cmpSel = $(".ex-cmp");
      let running = false, last = 0;
      const alpha = () => st.t0 / st.t1;
      const planOf = (s) => motorcycleRiders(s, alpha(), st.k);
      const plan = () => planOf(st.strategy);
      const relayOn = () => st.strategy === "relay";
      const who = (i) => (i === 0 ? "האופניים" : i > st.k ? "הרוכב" : `חבר ${i}`);
      // the walkers of the proof panel: every rider but the last, and the last one
      const firsts = () => (st.k === 2 ? "חבר 1" : `חברים 1 עד ${st.k - 1}`);
      // a live position (three fixed decimals, so the text keeps its width while it plays),
      // a point of the plan (3/5 as on the page), and minutes (78, 52.5)
      const dist = (v) => (st.km === null ? fmt(v, 3) : `${fmt(v * st.km, 1)} ק"מ`);
      const exact = (v) => (st.km === null ? motorcycleExact(v) : `${fmt(v * st.km, 1)} ק"מ`);
      const hr = (t) => String(Number((t * st.t1).toFixed(1)));
      const mins = (t) => (hr(t) === "1" ? "דקה" : `${hr(t)} דקות`);
      const step = (m) => (m <= 120 ? 15 : m <= 300 ? 30 : 60);
      const roadSvg = (pos, pl) => {
        const w = 640, h = 96, x0 = 36, x1 = 604, yr = 58;
        const X = (v) => x0 + v * (x1 - x0);
        let s = `<svg class="figure road-live" viewBox="0 0 ${w} ${h}" role="img" aria-label="הדרך מ-A ל-B עם האופניים והחברים במקומם בזמן הנוכחי">` +
          `<line class="axis-c" x1="${x0}" x2="${x1}" y1="${yr}" y2="${yr}" stroke-width="3"/>` +
          `<text class="legend" x="${x0 - 18}" y="${yr + 5}" text-anchor="middle">A</text><text class="legend" x="${x1 + 18}" y="${yr + 5}" text-anchor="middle">B</text>`;   // beside the road, clear of the travellers
        const marks = [];
        if (relayOn()) pl.bike.forEach(([, v], i) => { if (i > 0 && v > 1e-9 && v < 1 - 1e-9 && Math.abs(pl.bike[i - 1][1] - v) > 1e-9) marks.push([`P${marks.length + 1}`, v]); });
        else if (st.strategy !== "wait") pl.riders.forEach((r, i) => { if (r[1][1] > 1e-9) marks.push([`P${i + 1}`, r[1][1]]); if (r[2] && r[2][1] < 1 - 1e-9) marks.push([`D${i + 1}`, r[2][1]]); });
        marks.forEach(([n, v]) => {
          s += `<line class="grid" x1="${f(X(v))}" x2="${f(X(v))}" y1="${yr - 8}" y2="${yr + 8}" stroke-width="1.5"/>` +
               `<text class="tick" x="${f(X(v))}" y="${yr + 24}" text-anchor="middle">${n}</text>`;
        });
        const bike = pos[0], drv = pos[pos.length - 1];
        s += `<circle class="ink-dot" cx="${f(X(bike))}" cy="${yr}" r="9" fill-opacity="0.45"><title>האופניים${NB}: ${dist(bike)}</title></circle>`;
        if (Math.abs(drv - bike) > 1e-9) s += `<circle class="ink-dot" cx="${f(X(drv))}" cy="${yr - 14}" r="5"><title>הרוכב${NB}: ${dist(drv)} (ברגל)</title></circle>`;
        pos.slice(1, -1).forEach((v, i) => {
          const onBike = Math.abs(v - bike) < 1e-9, side = i % 2 ? 1 : -1, lift = onBike ? (14 + 8 * Math.floor(i / 2)) * side : 0;
          s += `<circle class="${CLS[i]}-dot" cx="${f(X(v))}" cy="${f(yr + lift)}" r="6"><title>${who(i + 1)}${NB}: ${dist(v)}${onBike ? " (על האופניים)" : ""}</title></circle>`;
        });
        return s + "</svg>";
      };
      const chartSvg = (pl, pos, other) => {
        const w = 640, h = 280, x0 = 52, right = 24, top = 30, base = 246;
        const Tmax = Math.max(pl.T, other ? other.T : 0);
        const X = (t) => x0 + (t / Tmax) * (w - x0 - right);
        const Y = (v) => base - v * (base - top);
        let s = `<svg class="perf-chart" viewBox="0 0 ${w} ${h}" role="img" aria-label="המקום של האופניים ושל החברים לאורך הזמן, עד הזמן הנוכחי${other ? ", והתוכנית להשוואה בקו מקווקו" : ""}">`;
        const yt = [[0, "0"], [1, st.km === null ? "1" : `${st.km}`]];
        if (st.strategy === "optimal" && st.k <= 3) pl.riders.slice(0, -1).forEach((r) => { if (r[2]) yt.push([r[2][1], exact(r[2][1])]); });
        if (relayOn()) pl.bike.forEach(([, v]) => { if (v > 1e-9 && v < 1 - 1e-9 && !yt.some(([u]) => Math.abs(u - v) < 1e-9)) yt.push([v, exact(v)]); });
        yt.forEach(([v, lab]) => {
          s += `<line class="grid" x1="${x0}" x2="${w - right}" y1="${f(Y(v))}" y2="${f(Y(v))}"/>` +
               `<text class="tick" x="${x0 - 8}" y="${f(Y(v) + 4)}" text-anchor="end">${lab}</text>`;
        });
        // the knots as ticks when they are few; steps of 15, 30 or 60 minutes otherwise
        const sm = step(Tmax * st.t1);
        const xt = pl.times.length <= 8 ? pl.times : Array.from({ length: Math.floor((Tmax * st.t1) / sm) + 1 }, (_, i) => (i * sm) / st.t1).filter((t) => Math.abs(t - pl.T) * st.t1 > sm * 0.4).concat([pl.T]);
        xt.forEach((t) => {
          s += `<line class="grid" x1="${f(X(t))}" x2="${f(X(t))}" y1="${top - 6}" y2="${base}" stroke-dasharray="4 4"/>` +
               `<text class="tick" x="${f(X(t))}" y="${base + 18}" text-anchor="middle">${hr(t)}</text>`;
        });
        const poly = (knots, cls, width, upTo, extra = "") => {
          const ts = knots.map(([u]) => u).filter((u) => u < upTo - 1e-12).concat([upTo]);
          const pts = ts.map((u) => `${f(X(u))},${f(Y(motorcycleInterp(knots, u)))}`).join(" ");
          return `<polyline class="${cls}" points="${pts}" fill="none" stroke-width="${width}" stroke-linejoin="round"${extra}/>`;
        };
        if (other) {
          s += poly(other.bike, "ink-line", 4, other.T, ' stroke-opacity="0.35" stroke-dasharray="7 5"');
          other.riders.forEach((r, i) => { s += poly(r, `${CLS[i]}-line`, 2, other.T, ' stroke-opacity="0.7" stroke-dasharray="7 5"'); });
          s += `<line class="ink-line" x1="${f(X(other.T))}" x2="${f(X(other.T))}" y1="${top - 6}" y2="${base}" stroke-width="1.5" stroke-dasharray="3 3"/>` +
               `<text class="legend" x="${f(X(other.T) - 5)}" y="${base - 8}" text-anchor="end">${hr(other.T)}</text>`;
        }
        s += poly(pl.bike, "ink-line", 7, pl.T, ' stroke-opacity="0.1"');
        if (pl.driver !== pl.bike) s += poly(pl.driver, "ink-line", 2, pl.T, ' stroke-opacity="0.25"');
        pl.riders.forEach((r, i) => { s += poly(r, `${CLS[i]}-line`, 2.5, pl.T, ' stroke-opacity="0.2"'); });
        if (st.t > 0) {
          s += poly(pl.bike, "ink-line", 7, st.t, ' stroke-opacity="0.28"');
          if (pl.driver !== pl.bike) s += poly(pl.driver, "ink-line", 2, st.t);
          pl.riders.forEach((r, i) => { s += poly(r, `${CLS[i]}-line`, 2.5, st.t); });
        }
        s += `<line class="axis-c" x1="${f(X(st.t))}" x2="${f(X(st.t))}" y1="${top - 6}" y2="${base}" stroke-width="1"/>`;
        s += `<circle class="ink-dot" cx="${f(X(st.t))}" cy="${f(Y(pos[0]))}" r="7"/>`;
        if (pl.driver !== pl.bike) s += `<circle class="ink-dot" cx="${f(X(st.t))}" cy="${f(Y(pos[pos.length - 1]))}" r="4"/>`;
        pos.slice(1, -1).forEach((v, i) => { s += `<circle class="${CLS[i]}-dot" cx="${f(X(st.t))}" cy="${f(Y(v))}" r="5"/>`; });
        s += `<line class="axis" x1="${x0}" x2="${w - right}" y1="${base}" y2="${base}"/></svg>`;
        return s;
      };
      // the proof panel: both arrival times against d, their maximum, the plan's d marked
      const dropSvg = (a, d, best, dmax) => {
        const k = st.k, w = 640, h = 240, x0 = 52, right = 24, top = 16, base = 206;
        const D = (u) => motorcycleDrop(a, u, k);
        // the height follows the dragged point, so both of its dots stay on the chart
        const opt = D(best).T, ymax = Math.ceil(Math.max(opt * 1.6, D(dmax).T * 1.15, D(d).T * 1.08) * st.t1) / st.t1;
        const X = (v) => x0 + (v / dmax) * (w - x0 - right), Y = (t) => base - (t / ymax) * (base - top);
        // a straight line from d = u0 to d = u1, cut where it leaves the chart at the top
        const seg = (g, u0, u1) => {
          const t0 = g(u0), t1 = g(u1);
          if (t0 > ymax && t1 > ymax) return "";
          const cut = (u, t, uo, to) => (t <= ymax ? [u, t] : [u + ((ymax - t) / (to - t)) * (uo - u), ymax]);
          const [ua, ta] = cut(u0, t0, u1, t1), [ub, tb] = cut(u1, t1, u0, t0);
          return `${f(X(ua))},${f(Y(ta))} ${f(X(ub))},${f(Y(tb))}`;
        };
        const pas = (u) => D(u).passenger, wal = (u) => D(u).walker, both = (u) => D(u).T;
        let s = `<svg class="perf-chart" viewBox="0 0 ${w} ${h}" role="img" aria-label="זמני ההגעה מול d${NB}: מי שיורד בדרך מגיע מוקדם יותר ככל ש-d גדל, הנוסע האחרון מאוחר יותר, והמאוחר מהם הכי קטן כשהם שווים">`;
        const sm = step(ymax * st.t1);
        for (let t = 0; t <= ymax * st.t1 + 1e-9; t += sm) {
          s += `<line class="grid" x1="${x0}" x2="${w - right}" y1="${f(Y(t / st.t1))}" y2="${f(Y(t / st.t1))}"/>` +
               `<text class="tick" x="${x0 - 8}" y="${f(Y(t / st.t1) + 4)}" text-anchor="end">${fmt(t, 0)}</text>`;
        }
        [0, 0.25, 0.5, 0.75, 1].map((v) => v * dmax).forEach((v) => { s += `<text class="tick" x="${f(X(v))}" y="${base + 18}" text-anchor="middle">${v === 0 ? "0" : fmt(v, 2)}</text>`; });
        const maxPts = [seg(both, 0, best), seg(both, best, dmax)].filter(Boolean).join(" ");
        s += `<polyline class="ink-line" points="${maxPts}" fill="none" stroke-width="8" stroke-opacity="0.18" stroke-linejoin="round"/>`;
        s += `<polyline class="s1-line" points="${seg(pas, 0, dmax)}" fill="none" stroke-width="2.5"/><polyline class="s2-line" points="${seg(wal, 0, dmax)}" fill="none" stroke-width="2.5"/>`;
        s += `<line class="ink-line" x1="${f(X(best))}" x2="${f(X(best))}" y1="${f(Y(opt))}" y2="${base}" stroke-width="1" stroke-dasharray="3 3"/>` +
             `<circle class="ink-dot" cx="${f(X(best))}" cy="${f(Y(opt))}" r="4"><title>המינימום${NB}: d = ${exact(best)}, כולם מגיעים אחרי ${mins(opt)}</title></circle>` +
             `<text class="legend" x="${f(X(best) - 6)}" y="${f(Y(opt) + 18)}" text-anchor="end">${hr(opt)}</text>`;
        const cur = D(d);
        s += `<line class="axis-c" x1="${f(X(d))}" x2="${f(X(d))}" y1="${top}" y2="${base}" stroke-width="1"/>`;
        [["s1", cur.passenger], ["s2", cur.walker]].forEach(([c, t]) => { if (t <= ymax) s += `<circle class="${c}-dot" cx="${f(X(d))}" cy="${f(Y(t))}" r="5.5"/>`; });
        return s + `<line class="axis" x1="${x0}" x2="${w - right}" y1="${base}" y2="${base}"/></svg>`;
      };
      const drawDrop = () => {
        const a = alpha(), k = st.k, panel = $(".road-proof");
        panel.hidden = k < 2 || a <= 1 + EPS;
        if (panel.hidden) return;
        const best = (a + 1) / (a + 2 * k - 1), dmax = motorcycleDropMax(a, k);
        if (st.drop !== null && st.drop > dmax) st.drop = dmax;
        const d = st.drop === null ? best : st.drop;
        const slider = $(".ex-drop");
        slider.max = dmax; slider.value = d;
        $(".out-drop").textContent = fmt(d);
        $(".road-drop-title").textContent = `זמן ההגעה בדקות מול d, החלק מהדרך שכל נוסע רוכב${st.km === null ? "" : ` (מתוך ${st.km} ק"מ)`}`;
        $(".road-drop-legend").innerHTML = `<span><i class="s1"></i>${firsts()} מגיע${k === 2 ? "" : "ים"} (יורד${k === 2 ? "" : "ים"} בדרך)</span><span><i class="s2"></i>חבר ${k} והרוכב מגיעים</span><span><i class="ink" style="opacity:0.35"></i>כולם מגיעים${NB}: המאוחר מהם</span>`;
        $(".road-drop").innerHTML = dropSvg(a, d, best, dmax);
        const cur = motorcycleDrop(a, d, k), opt = motorcycleDrop(a, best, k).T;
        const at = Math.abs(d - best) < 1e-9;
        const late = cur.passenger > cur.walker + 1e-9 ? firsts() : `חבר ${k}`;
        $(".road-drop-text").innerHTML = (at
          ? `ב-d = ${ltr(exact(best))} כולם מגיעים יחד, אחרי ${mins(opt)}${NB}: זה המינימום. `
          : `ב-d = ${ltr(dist(d))} ${firsts()} מגיע${k === 2 ? "" : "ים"} אחרי ${mins(cur.passenger)}, וחבר ${k} והרוכב אחרי ${mins(cur.walker)}. ${late} מאחר${k === 2 || late.startsWith("חבר ") ? "" : "ים"}, ולכן כולם מגיעים אחרי ${mins(cur.T)}, ${mins(cur.T - opt)} יותר מהתוכנית. `) +
          `כש-d גדל, מי שיורד בדרך הולך פחות, אבל כל חזרה של האופניים ארוכה יותר, וחבר ${k} מגיע מאוחר יותר. קו אחד יורד והשני עולה, ולכן המאוחר מהם הכי קטן בדיוק כשהם שווים, ב-d = ${ltr(exact(best))}.`;
      };
      const draw = () => {
        drawDrop();
        $(".out-t0").textContent = String(st.t0); $(".out-t1").textContent = String(st.t1); $(".out-k").textContent = String(st.k);
        $(".road-title").textContent = st.km === null ? "המקום על הדרך (0 הוא A ו-1 הוא B) מול הזמן בדקות" : `המקום על הדרך בק"מ (0 הוא A ו-${st.km} הוא B) מול הזמן בדקות`;
        $(".road-legend").innerHTML = `<span><i class="ink" style="opacity:0.4"></i>האופניים</span>` + (relayOn() ? `<span><i class="ink"></i>הרוכב</span>` : "") +
          Array.from({ length: st.k }, (_, i) => `<span><i class="${CLS[i]}"></i>${who(i + 1)}</span>`).join("") +
          (st.cmp !== "none" ? `<span><i class="ink-dash"></i>להשוואה${NB}: ${name(st.cmp)}</span>` : "");
        const a = alpha();
        if (a <= 1 + EPS) {
          road.innerHTML = ""; chart.innerHTML = "";
          summary.innerHTML = `יחס המהירויות ${ltr(`α = ${f(a, 2)}`)}${NB}: האופניים לא מהירים מההליכה, ולכן כולם פשוט הולכים, ${fmt(st.t0, 2)} דקות.`;
          return;
        }
        const pl = plan(), other = st.cmp === "none" ? null : planOf(st.cmp);
        st.t = Math.min(st.t, pl.T);
        scrub.max = pl.T; scrub.value = st.t;
        $(".out-t").textContent = `${fmt(st.t * st.t1, 1)} / ${fmt(pl.T * st.t1, 1)}`;
        const pos = motorcycleAt(pl, st.t);
        road.innerHTML = roadSvg(pos, pl);
        chart.innerHTML = chartSvg(pl, pos, other);
        const T = Object.fromEntries(Object.keys(NAMES).map((s) => [s, planOf(s).T]));
        const people = st.k === 1 ? "שניהם" : st.k === 2 ? "שלושתם" : st.k === 3 ? "ארבעתם" : `כל ${ltr(st.k + 1)}`;
        const fastest = Object.keys(NAMES).reduce((b, s) => (T[s] < T[b] - 1e-12 ? s : b), "optimal");
        let text = `יחס המהירויות ${ltr(`α = ${f(a, 2)}`)}, ${counted(st.k, "אדם אחד צריך", "צריכים")} הסעה. בתוכנית "${name(st.strategy)}" ${people} מגיעים אחרי ${mins(T[st.strategy])} ` +
          `(להשוואה${NB}: ${Object.keys(NAMES).map((s) => `${name(s)}\u200f ${hr(T[s])}`).join(", ")}; כולם ברגל ${hr(a)}). ` +
          (T[fastest] < T[st.strategy] - 1e-12 ? `"${name(fastest)}" מהירה יותר כאן. ` : "");
        if (st.strategy === "optimal")
          text += `הנוסחה${NB}: ${ltr(`((2n − 1)α + 1) / (α + 2n − 1) · t1 = ${hr(motorcycleTimeK(a, st.k))}`)} דקות עם ${ltr(`n = ${st.k}`)}; כל נוסע רוכב ${ltr(exact(pl.ride))} מהדרך והולך ${ltr(exact(1 - pl.ride))}. `;
        if (relayOn())
          text += `${ltr(Math.ceil((st.k + 1) / 2))} קבוצות, וכל אחת רוכבת ${ltr(exact(pl.ride))} מהדרך, משאירה את האופניים ומתקדמת ברגל${NB}: ${ltr(`(1/m) t1 + (1 − 1/m) t0 = ${hr(motorcycleTimeRelay(a, st.k))}`)} דקות. `;
        if (st.km !== null) text += `מהירויות${NB}: ברגל ${ltr(fmt(st.km / (st.t0 / 60), 1))} קמ"ש, ברכיבה ${ltr(fmt(st.km / (st.t1 / 60), 1))} קמ"ש. `;
        if (other) {
          // who reaches B early in the compared plan, and how long he waits there
          const waits = motorcycleWaits(other).map((w, i) => ({ ...w, i })).filter((w) => w.wait > 1e-9);
          text += `בתוכנית להשוואה (מקווקו) ${people} מגיעים אחרי ${mins(other.T)}, ${other.T > pl.T + 1e-12 ? `${mins(other.T - pl.T)} יותר` : other.T < pl.T - 1e-12 ? `${mins(pl.T - other.T)} פחות` : "אותו זמן"}; ` +
            (waits.length ? waits.map((w) => `${who(w.i + 1)} מגיע ל-B אחרי ${mins(w.at)} ומחכה שם ${mins(w.wait)}`).join(", ") : "אף אחד לא מחכה ב-B") + ". ";
        }
        const seg = pl.times.filter((u) => u <= st.t + 1e-12).length;
        const posText = pos.slice(0, -1).map((v, i) => `${who(i)} ב-${ltr(dist(v))}`);
        if (pl.driver !== pl.bike) posText.push(`הרוכב ב-${ltr(dist(pos[pos.length - 1]))}`);
        text += `עכשיו (שלב ${ltr(Math.max(1, Math.min(seg, pl.times.length - 1)))})${NB}: ${posText.join(", ")}.`;
        summary.innerHTML = text;
      };
      const stop = () => { running = false; play.textContent = "הפעלה"; summary.setAttribute("aria-live", "polite"); };
      const tick = (now) => {
        if (!running) return;
        const pl = plan();
        st.t = Math.min(st.t + ((now - last) / 1000) * Number(speed.value) / st.t1, pl.T);
        last = now;
        draw();
        if (st.t >= pl.T) stop(); else requestAnimationFrame(tick);
      };
      play.addEventListener("click", () => {
        if (running) { stop(); return; }
        if (alpha() <= 1 + EPS) return;
        if (st.t >= plan().T - 1e-9) st.t = 0;
        running = true;
        play.textContent = "עצירה";
        summary.setAttribute("aria-live", "off");
        last = performance.now();
        requestAnimationFrame(tick);
      });
      scrub.addEventListener("input", () => { stop(); st.t = Number(scrub.value); draw(); });
      ["t0", "t1"].forEach((k) => $(`.ex-${k}`).addEventListener("input", () => { st[k] = Number($(`.ex-${k}`).value); draw(); }));
      $(".ex-k").addEventListener("input", () => { stop(); st.k = Number($(".ex-k").value); st.t = 0; st.drop = null; draw(); });
      $(".ex-km").addEventListener("change", () => { const v = Number($(".ex-km").value); st.km = $(".ex-km").value.trim() === "" || !Number.isFinite(v) || v <= 0 ? null : v; $(".ex-km").value = st.km === null ? "" : st.km; draw(); });
      $(".ex-km").addEventListener("keydown", (e) => { if (e.key === "Enter") $(".ex-km").blur(); });
      $(".ex-drop").addEventListener("input", () => { st.drop = Number($(".ex-drop").value); drawDrop(); });
      $(".ex-drop-best").addEventListener("click", () => { st.drop = null; drawDrop(); });
      strategy.addEventListener("change", () => { st.strategy = strategy.value; draw(); });
      cmpSel.addEventListener("change", () => { st.cmp = cmpSel.value; draw(); });
      $(".ex-reset").addEventListener("click", () => {
        stop(); Object.assign(st, defaults, { strategy: "optimal", t: 0, drop: null });
        $(".ex-t0").value = st.t0; $(".ex-t1").value = st.t1; $(".ex-k").value = st.k; $(".ex-km").value = ""; strategy.value = "optimal"; cmpSel.value = "none"; draw();
      });
      draw();
    },
  });

  dvqExplorers.register({
    views: { motorcycle: motorcycleView },
    help: {
      motorcycle: `הציור מראה את החברים ואת האופניים על הדרך, והגרף את מקומם בזמן. הסליידרים קובעים את הזמן ברגל וברכיבה ואת מספר החברים שצריכים הסעה, ובורר התוכנית בוחר בין ארבע תוכניות${NB}: השאר מחכים, השאר הולכים בינתיים, הלוך-חזור ושליחים. ״הפעלה״ מריץ את התוכנית, ו״להשוואה עם״ מצייר תוכנית שנייה בקו מקווקו. בשלב ההוכחה מזיזים את d, החלק שכל נוסע רוכב, ורואים את זמני ההגעה${NB}: המאוחר מהם הכי קטן כשהם שווים.`,
    },
    models: { motorcyclePlan, motorcycleRiders, motorcycleAt, motorcycleTimeK, motorcycleTimeRelay, motorcycleWaits, motorcycleExact, motorcycleDrop, motorcycleDropMax, josephusRun },
    cols: { motorcycle: { main: ".road-box, .road-sum, .road-title, .road-chart, .road-legend", side: ".road-proof" } },   // the road, the summary (in a wrapper, so it can leave the top) and the position chart beside the proof
  });
})();
