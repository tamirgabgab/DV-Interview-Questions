// kinds: divfsm winfsm
//   divfsm                 0055        divisible by m: one number fed digit by digit to one machine, chosen in a list: entering as the LSB (read from the MSB, the state is the remainder) or as the MSB (read from the LSB, x = remainder * B^-k); m, the base (k bits a cycle or decimal), digits typed, added or drawn; the ring shows the current state, the edges out of it and the edge just taken
//   winfsm                 0056        divisible by m over a window of the last L digits: a digit enters at the LSB (the highest leaves, any m) or at the MSB (the lowest leaves, m coprime to the base), chosen in a list; m, the base, L, the window after reset and the digits that enter; the data path (the window, the digit in, the digit out, the remainder updated), the moves of a window and, up to 16 windows, the machine with a state per window and the size of the smallest one
// Loaded after core.js on the pages that have this kind (hooks/questions.py adds the
// script tags); under Node tools/explorer_node.js loads every kind file and merges the
// models for the question tests.
(() => {
  const { answer, autoplay, code, f, ltr, seedControls, speedSel } = dvqExplorers.lib;

  // Divisible by m (0055), m and the base B coprime. From the MSB the state is the
  // remainder: r' = (B r + d) mod m. From the LSB it is x = remainder * B^-k: x' = (x + d) *
  // B^-1 mod m. divRun feeds the number's digits (written highest first) to one machine:
  // the MSB machine from the left end, the LSB machine from the right end; it returns the
  // states before the first digit and after each one.
  const divInv = (b, m) => { for (let y = 0; y < m; y++) if ((b * y) % m === 1 % m) return y; return null; };
  const divTable = (m, b, lsb) => {
    const inv = divInv(b % m, m);
    return Array.from({ length: m }, (_, s) => Array.from({ length: b }, (_, d) => (lsb ? ((s + d) * inv) % m : (s * b + d) % m)));
  };
  const divRun = (digits, m, b, lsb) => {
    const t = divTable(m, b, lsb), seq = lsb ? [...digits].reverse() : digits, out = [0];
    seq.forEach((d) => out.push(t[out[out.length - 1]][d]));
    return out;
  };
  const gcd = (a, b) => (b ? gcd(b, a % b) : a);

  // A window of the last L base-B digits (0056), its value w below B^L. A digit d enters at
  // the LSB: w' = (B w + d) mod B^L, the highest digit leaves; or at the MSB: w' = d B^(L-1)
  // + floor(w / B), the lowest leaves. The remainder r = w mod m follows without the
  // window's value: r' = (B r + d - out * (B^L mod m)) mod m at the LSB, and r' = ((r - out)
  // * B^-1 + d * (B^(L-1) mod m)) mod m at the MSB (gcd(B, m) = 1). winRun returns, before
  // the first digit and after each one, the window, the remainder and the digit that left.
  const winStep = (w, d, b, L, msb) => (msb ? d * b ** (L - 1) + Math.floor(w / b) : (w * b + d) % b ** L);
  const winRun = (digits, m, b, L, init, msb) => {
    const cl = b ** L % m, ch = b ** (L - 1) % m, inv = divInv(b % m, m);
    const out = [{ w: init, r: init % m, out: null }];
    digits.forEach((d) => {
      const { w, r } = out[out.length - 1];
      const gone = msb ? w % b : Math.floor(w / b ** (L - 1));
      const r2 = msb ? ((((r - gone) % m) + m) * inv + d * ch) % m : (((r * b + d - gone * cl) % m) + m) % m;
      out.push({ w: winStep(w, d, b, L, msb), r: r2, out: gone });
    });
    return out;
  };

  const MS = [3, 5, 7, 9, 11, 13, 15];
  const BASES = [[2, "ביט אחד (בסיס 2)"], [4, "2 ביטים (בסיס 4)"], [8, "3 ביטים (בסיס 8)"], [16, "4 ביטים (בסיס 16)"], [10, "ספרה עשרונית"]];
  const MAXD = 16;
  const DIG = "0123456789abcdef";
  const parse = (text, b, max = MAXD) => {
    const s = String(text).trim().toLowerCase();
    if (!s.length || s.length > max) return null;
    const ds = [...s].map((c) => DIG.indexOf(c));
    return ds.every((d) => d >= 0 && d < b) ? ds : null;
  };
  const big = (ds, b) => ds.reduce((v, d) => v * BigInt(b) + BigInt(d), 0n);
  const toDigits = (v, b, len = MAXD) => { const out = []; do { out.unshift(Number(v % BigInt(b))); v /= BigInt(b); } while (v > 0n); return out.slice(-len); };
  const digitText = (ds) => ds.map((d) => DIG[d]).join("") || "0";
  // the list of the two directions, the same in both boxes
  const DIR_LIST = (cls) => `<label>הכיוון <select class="${cls}" aria-label="איפה הספרה החדשה נכנסת">` +
    `<option value="lsb">שרשור ל-LSB : הספרה החדשה נכנסת מימין</option><option value="msb">שרשור ל-MSB : הספרה החדשה נכנסת משמאל</option></select></label>`;

  // A machine on a ring: state 0 on top, the current state lit, the edges out of it (one
  // per target, with the digits that lead there) and the edge just taken. o: { n, b, t
  // (next[s][d]), cur, prev, last (the digit just read), label(s), title(s), accept(s), mk,
  // aria, peek }. An edge out of the current state bends toward the centre, the edge just
  // taken away from it (or further in, on a ring of more than 6), so the two never overlap.
  // peek: a state clicked to see its edges, drawn dashed beside the current state's; with
  // o.peek defined every state is a button (role and tab stop) that box views listen to.
  const ring = (o) => {
    const { n, b, t, cur, prev, last, mk } = o, peek = o.peek ?? null, buttons = o.peek !== undefined;
    const R = n <= 5 ? 92 : n <= 9 ? 104 : 112, r = n <= 7 ? 22 : n <= 11 ? 18 : 19, loop = r + 34;
    const W = n > 11 ? 380 : 360, cx = W / 2, cy = loop + r + 22 + R, H = Math.round(cy + R + loop + 12);
    const pos = Array.from({ length: n }, (_, i) => [cx + R * Math.sin((2 * Math.PI * i) / n), cy - R * Math.cos((2 * Math.PI * i) / n)]);
    let s = `<svg class="figure dv-live" viewBox="0 0 ${W} ${H}" role="${buttons ? "group" : "img"}" aria-label="${o.aria}">` +
      `<defs><marker id="${mk}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" class="fs-arrowhead"/></marker></defs>`;
    const labels = [];
    const edge = (i, j, cls, lab, lcls, inward = true) => {
      const [x0, y0] = pos[i], [x1, y1] = pos[j];
      if (i === j) {
        const ux = (x0 - cx) / R, uy = (y0 - cy) / R, tx = -uy, ty = ux, out = loop;
        const a = [x0 + r * (ux * 0.8 - tx * 0.6), y0 + r * (uy * 0.8 - ty * 0.6)], c = [x0 + r * (ux * 0.8 + tx * 0.6), y0 + r * (uy * 0.8 + ty * 0.6)];
        s += `<path class="${cls}" d="M${f(a[0])},${f(a[1])} C${f(x0 + ux * out - tx * 22)},${f(y0 + uy * out - ty * 22)} ${f(x0 + ux * out + tx * 22)},${f(y0 + uy * out + ty * 22)} ${f(c[0])},${f(c[1])}" marker-end="url(#${mk})"/>`;
        labels.push([x0 + ux * (out + 6), y0 + uy * (out + 6) + 4, lab, lcls]);
        return;
      }
      const dx = x1 - x0, dy = y1 - y0, dist = Math.hypot(dx, dy), mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
      // on a large ring an outward edge would graze the states between its ends: the edge just
      // taken bends inward too, further than the edges out of the state
      const toward = (cx - mx) * dy - (cy - my) * dx >= 0 ? 1 : -1, sg = inward || n > 6 ? toward : -toward;
      const nx = (sg * dy) / dist, ny = (-sg * dx) / dist, bend = (inward || n <= 6 ? 0.22 : 0.4) * dist;
      const c = [(x0 + x1) / 2 + nx * bend, (y0 + y1) / 2 + ny * bend];
      const trim = (px, py, k) => { const vx = c[0] - px, vy = c[1] - py, l = Math.hypot(vx, vy); return [px + (vx / l) * k, py + (vy / l) * k]; };
      const a = trim(x0, y0, r), e = trim(x1, y1, r + 2);
      s += `<path class="${cls}" d="M${f(a[0])},${f(a[1])} Q${f(c[0])},${f(c[1])} ${f(e[0])},${f(e[1])}" marker-end="url(#${mk})"/>`;
      labels.push([0.25 * a[0] + 0.5 * c[0] + 0.25 * e[0] + nx * 11, 0.25 * a[1] + 0.5 * c[1] + 0.25 * e[1] + ny * 11 + 4, lab, lcls]);
    };
    const groups = new Map();
    for (let d = 0; d < b; d++) { const j = t[cur][d]; if (!groups.has(j)) groups.set(j, []); groups.get(j).push(d); }
    // a loop just taken is the loop out of the current state too: drawn once, as taken
    const loopTaken = prev !== null && prev === cur;
    groups.forEach((dg, j) => {
      const one = b === 2 && dg.length === 1 && dg[0] === 1, taken = loopTaken && j === cur;
      edge(cur, j, `fs-edge${one ? " is-found" : ""}${taken ? " is-taken" : ""}`, dg.map((d) => DIG[d]).join(","), `fs-label halo${one ? " is-found" : ""}${taken ? " is-taken" : ""}`);
    });
    if (prev !== null && !loopTaken) edge(prev, cur, "fs-edge is-taken", DIG[last], "fs-label halo is-taken", false);
    if (peek !== null && peek !== cur) {
      const pg = new Map();
      for (let d = 0; d < b; d++) { const j = t[peek][d]; if (!pg.has(j)) pg.set(j, []); pg.get(j).push(d); }
      pg.forEach((dg, j) => edge(peek, j, "fs-edge is-peek", dg.map((d) => DIG[d]).join(","), "fs-label halo is-peek"));
    }
    pos.forEach(([x, y], i) => {
      const acc = o.accept(i);
      const btn = buttons ? ` tabindex="0" role="button" aria-pressed="${i === peek}" aria-label="${o.title(i)} : להראות את המעברים שלו"` : "";
      s += `<g class="fs-node${i === cur ? " is-cur" : ""}${i === peek ? " is-peek" : ""}${acc ? " is-start" : ""}" data-s="${i}"${btn}><title>${o.title(i)}</title><circle cx="${f(x)}" cy="${f(y)}" r="${r}"/>` +
        (acc ? `<circle cx="${f(x)}" cy="${f(y)}" r="${r - 5}"/>` : "") +
        `<text x="${f(x)}" y="${f(y + 4.5)}" text-anchor="middle">${o.label(i)}</text></g>`;
    });
    labels.forEach(([x, y, lab, cls]) => { s += `<text class="${cls}" x="${f(x)}" y="${f(y)}" text-anchor="middle">${lab}</text>`; });
    return s + "</svg>";
  };
  const legendOf = (b, acc) => (b === 2
    ? `<span><i class="fs-key"></i>הביט 0</span><span><i class="fs-key-found"></i>הביט 1</span>`
    : `<span><i class="fs-key"></i>הספרות שמובילות לכל מצב</span>`) +
    `<span><i class="dv-key-taken"></i>המעבר האחרון</span><span><i class="dv-key-cur"></i>המצב הנוכחי</span><span><i class="dv-key-acc"></i>${acc}</span>`;

  // The way to a box's formula and the moves out of one state (0055, 0056): the steps as a
  // list with the box's numbers put in, and a table with a row per digit, the formula of
  // that digit with the numbers put in, the row of the next digit marked. peekRing makes
  // the states of a ring buttons: a click (or Enter / space) shows the moves of that state
  // in the table and its edges dashed on the ring, a second click goes back to the current
  // state, and any other change of the box (a step, a control) clears it.
  const stepsList = (items) => items.map((t) => `<li>${t}</li>`).join("");
  const movesTable = (head, rows, next) => `<table class="dv-moves-table"><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>` +
    rows.map((cells, d) => `<tr${d === next ? ' class="is-next"' : ""}>${cells.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("") + `</tbody></table>`;
  const peekRing = (holder, st, draw) => {
    const pick = (node) => {
      const s = Number(node.dataset.s);
      st.peek = st.peek === s ? null : s;
      draw(true);
      // the ring was drawn anew: the same state takes the focus back, once the box has settled
      const back = () => { const again = holder.querySelector(`.fs-node[data-s="${s}"]`); if (again && document.activeElement !== again) again.focus({ preventScroll: true }); };
      back();
      requestAnimationFrame(back);
    };
    holder.addEventListener("click", (e) => { const node = e.target.closest(".fs-node[role=button]"); if (node) pick(node); });
    holder.addEventListener("keydown", (e) => {
      const node = e.target.closest(".fs-node[role=button]");
      if (node && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); e.stopPropagation(); pick(node); }
    });
  };
  // "= 5 mod 3 = 2", or only "= 2" when the sum is already below m
  const modTail = (raw, m) => (raw === ((raw % m) + m) % m ? `= ${raw}` : `= ${raw} mod ${m} = ${((raw % m) + m) % m}`);
  const nextMark = (d, next) => `${ltr(DIG[d])}${d === next ? " <span class=\"dv-next\">הבאה</span>" : ""}`;

  // The box (0055): one number read by one machine, chosen in a list. Concatenated at the
  // LSB, each new digit is the number's new lowest digit: the number is read from its MSB
  // and the state is the remainder. Concatenated at the MSB, each new digit is the new
  // highest digit: the number is read from its LSB and the state is x = remainder * B^-k.
  // Under the ring the digits read, the number they spell and the state's meaning.
  const divfsmView = () => ({
    mount(box) {
      const d0 = { m: Number(box.dataset.m || 3), b: Number(box.dataset.base || 2), num: box.dataset.num || "1011", dir: box.dataset.dir === "msb" ? "msb" : "lsb" };
      const st = { m: d0.m, b: d0.b, ds: parse(d0.num, d0.b) || [1, 0, 1, 1], k: 0, dir: d0.dir, peek: null };
      box.innerHTML =
        `<div class="ex-controls">` +
        `<label>מחלקים ב-m <select class="dv-m" aria-label="המחלק m">${MS.map((v) => `<option value="${v}">${v}</option>`).join("")}</select></label>` +
        `<label>בכל מחזור <select class="dv-b" aria-label="הבסיס : כמה ביטים נכנסים בכל מחזור">${BASES.map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select></label>` +
        `<label><span>המספר</span><input type="text" class="ex-num dv-num" dir="ltr" maxlength="${MAXD}" spellcheck="false" aria-label="המספר בבסיס שנבחר, הספרה הגבוהה משמאל, עד ${MAXD} ספרות"></label>` +
        `<label>נכנסת <select class="dv-dir" aria-label="איפה הספרה החדשה נכנסת">` +
        `<option value="lsb">כ-LSB (מה-MSB)</option><option value="msb">כ-MSB (מה-LSB)</option></select></label>` +
        `<button type="button" class="md-button dv-rand">מספר אקראי</button><span class="dv-anchor"></span>` +
        `<button type="button" class="md-button ex-reset">חזרה לערכים של העמוד</button><span class="fl-err dv-err"></span></div>` +
        `<div class="ex-controls dv-add" data-keep></div>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button ex-start">לפני הספרה הראשונה</button>` +
        `<button type="button" class="md-button ex-prev">הספרה הקודמת</button>` +
        `<button type="button" class="md-button md-button--primary ex-next">הספרה הבאה</button>` +
        `<button type="button" class="md-button ex-end">כל הספרות</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` + speedSel(1400, 800, 350) +
        `<span class="ex-pos"></span></div>` +
        `<p class="ex-summary dv-sum" aria-live="polite"></p>` +
        `<ol class="dv-derive" data-steady></ol>` +
        `<div class="dv-digits"></div>` +
        `<div class="dv-pair"><div class="dv-side"><p class="ex-title dv-head"></p><div class="dv-ring"></div><p class="dv-read"></p></div></div>` +
        `<span class="viz-legend dv-legend"></span>` +
        `<div class="dv-moves"><p class="dv-moves-title"></p><div class="dv-moves-body"></div></div>`;
      const $ = (sel) => box.querySelector(sel);
      const play = $(".ex-play"), speed = $(".ex-speed");
      const n = () => st.ds.length;

      const draw = (keep = false) => {
        const m = st.m, b = st.b, N = n(), inv = divInv(b % m, m), lsb = st.dir === "msb";   // a digit at the MSB: read from the LSB
        st.k = Math.min(st.k, N);
        if (!keep) st.peek = null;
        $(".dv-m").value = String(m); $(".dv-b").value = String(b); $(".dv-dir").value = st.dir;
        [...$(".dv-m").options].forEach((o) => { o.disabled = gcd(Number(o.value), b) !== 1; });
        const states = divRun(st.ds, m, b, lsb), k = st.k;
        const read = lsb ? st.ds.slice(N - k) : st.ds.slice(0, k), v = big(read, b), all = big(st.ds, b);
        $(".ex-pos").textContent = `ספרה ${k} מתוך ${N}`;
        $(".ex-prev").disabled = $(".ex-start").disabled = k === 0;
        $(".ex-next").disabled = $(".ex-end").disabled = k === N;
        $(".dv-sum").innerHTML = `${code(digitText(st.ds))} בבסיס ${ltr(b)} הוא ${ltr(all.toLocaleString("en-US"))}. ` + (lsb
          ? "כל ספרה חדשה נכנסת כ-MSB, ולכן המכונה קוראת את המספר מה-LSB. הדרך לנוסחה של החצים :"
          : "כל ספרה חדשה נכנסת כ-LSB, ולכן המכונה קוראת את המספר מה-MSB. הדרך לנוסחה של החצים :");
        $(".dv-derive").innerHTML = stepsList(lsb ? [
          `אחרי ${ltr("k")} ספרות המספר הוא ${ltr("v")}. ספרה חדשה ${ltr("d")} נכנסת כ-MSB, במשקל ${ltr("B^k")} : ${ltr("v' = v + d·B^k")}.`,
          `המשקל משתנה עם ${ltr("k")}, ולכן שומרים ${ltr("x = v·B^(−k) mod m")} : ${ltr("x' = (v + d·B^k)·B^(−(k+1)) = (x + d)·B^(−1)")}.`,
          `כאן ${ltr(`B = ${b}`)} ו-${ltr(`m = ${m}`)}, ו-${ltr(`${b}⁻¹ mod ${m} = ${inv}`)}, כי ${ltr(`${b}·${inv} = ${b * inv} ≡ 1`)}. לכן כל חץ הוא ${ltr(`x' = (x + d)·${inv} mod ${m}`)}` + (inv === 1 ? " : המכונה רק מחברת ספרות." : "."),
          `מצב לכל ${ltr("x")} מ-0 עד ${ltr(m - 1)}. המספר מתחלק בדיוק כש-${ltr("x = 0")} (עיגול כפול), כי ${ltr("B^k")} הפיך מודולו ${ltr(m)}.`,
        ] : [
          `המספר עד עכשיו הוא ${ltr("v")}. ספרה חדשה ${ltr("d")} נכנסת כ-LSB, והמספר הופך ל-${ltr("v' = B·v + d")}.`,
          `את ${ltr("v")} אי אפשר לשמור, אבל מודולו ${ltr("m")} מספיקה השארית ${ltr("r = v mod m")} : ${ltr("(B·v + d) mod m = (B·r + d) mod m")}.`,
          `כאן ${ltr(`B = ${b}`)} ו-${ltr(`m = ${m}`)}, ולכן כל חץ הוא ${ltr(`r' = (${b}·r + d) mod ${m}`)}` + (b % m === 1 ? ` : ${ltr(`${b} ≡ 1`)}, והמכונה רק מחברת ספרות.` : "."),
          `מצב לכל שארית מ-0 עד ${ltr(m - 1)}, והמספר מתחלק כשהמצב 0 (עיגול כפול).`,
        ]);
        // the digits: the machine has read the k on the left (from the MSB) or on the right (from the LSB)
        $(".dv-digits").innerHTML = `<span class="dv-tag">MSB →</span><span class="dv-cells">` +
          st.ds.map((d, i) => `<span class="dv-cell${!lsb && i < k ? " is-msb" : ""}${lsb && i >= N - k ? " is-lsb" : ""}">${DIG[d]}</span>`).join("") +
          `</span><span class="dv-tag">← LSB</span>`;
        $(".dv-head").textContent = lsb ? "נכנסת כ-MSB : המצב הוא ‎x = r · B⁻ᵏ‎" : "נכנסת כ-LSB : המצב הוא השארית";
        const seq = lsb ? [...st.ds].reverse() : st.ds;
        $(".dv-ring").innerHTML = ring({
          n: m, b, t: divTable(m, b, lsb), cur: states[k], prev: k ? states[k - 1] : null, last: k ? seq[k - 1] : null, peek: st.peek,
          mk: `dv-arrow-${box.dataset.dvqIndex || 0}`, label: (i) => i, title: (i) => `${lsb ? "x" : "r"} = ${i}`, accept: (i) => i === 0,
          aria: `${lsb ? "המכונה של ספרה שנכנסת כ-MSB" : "המכונה של ספרה שנכנסת כ-LSB"} : ${m} מצבים, המצב הנוכחי ${states[k]}`,
        });
        const d = k ? seq[k - 1] : null;
        $(".dv-read").innerHTML = k === 0 ? `עוד לא נקראה ספרה : ${ltr(lsb ? "x = 0" : "r = 0")}.`
          : `נקראו ${code(digitText(read))} = ${ltr(v.toLocaleString("en-US"))}. ` + (lsb
            ? `הצעד האחרון ${ltr(`(${states[k - 1]} + ${d})·${inv} mod ${m} = ${states[k]}`)}; השארית ${ltr(`x·${b}^${k} mod ${m} = ${Number(v % BigInt(m))}`)}.`
            : `הצעד האחרון ${ltr(`(${b}·${states[k - 1]} + ${d}) mod ${m} = ${states[k]}`)}, וזו השארית.`) +
            (states[k] === 0 ? ` <span class="wv-ok">מתחלק ✓</span>` : "");
        $(".dv-legend").innerHTML = legendOf(b, "עיגול כפול : המספר מתחלק (ומשם מתחילים)") + (st.peek !== null ? `<span><i class="dv-key-peek"></i>המעברים של המצב שנבחר</span>` : "");
        // the moves out of the current state, or of a state clicked on the ring
        const from = st.peek ?? states[k], name = lsb ? "x" : "r", next = st.peek === null && k < N ? seq[k] : null;
        $(".dv-moves-title").innerHTML = `המעברים מהמצב ${ltr(`${name} = ${from}`)}` + (st.peek === null
          ? ` (המצב הנוכחי). לחיצה על מצב בגרף מראה את המעברים שלו.`
          : ` (נבחר בלחיצה). לחיצה נוספת עליו חוזרת למצב הנוכחי.`);
        $(".dv-moves-body").innerHTML = movesTable(["הספרה d", "הנוסחה עם המספרים", "המצב הבא"], Array.from({ length: b }, (_, dd) => {
          const raw = lsb ? (from + dd) * inv : b * from + dd;
          return [nextMark(dd, next), ltr(lsb ? `(${from} + ${dd})·${inv} mod ${m} ${modTail(raw, m)}` : `(${b}·${from} + ${dd}) mod ${m} ${modTail(raw, m)}`),
            ltr(`${name} = ${raw % m}`) + (raw % m === 0 ? " ✓" : "")];
        }), next);
        $(".dv-add").innerHTML = b <= 4
          ? `<span class="ex-title">${lsb ? "ספרה חדשה כ-MSB, משמאל :" : "ספרה חדשה כ-LSB, מימין :"}</span> ` + Array.from({ length: b }, (_, dd) => `<button type="button" class="md-button md-button--primary dv-push" data-d="${dd}">${dd}</button>`).join(" ") +
            ` <button type="button" class="md-button dv-pop">מחיקת הספרה האחרונה</button>`
          : `<span class="ex-note">בבסיס ${ltr(b)} מקלידים את המספר בשדה (${ltr(b === 16 ? "0-9, a-f" : "0-9")}).</span>`;
        if (k === N) {
          const rem = Number(all % BigInt(m));
          answer(box, `${ltr(all.toLocaleString("en-US"))} ${rem === 0 ? "מתחלק" : "לא מתחלק"} ב-${ltr(m)} (שארית ${ltr(rem)}) : המכונה ${rem === 0 ? "במצב 0" : `במצב ${ltr(`${lsb ? "x" : "r"} = ${states[N]}`)}, לא במצב 0`}.`,
            box.querySelectorAll(".fs-node.is-cur"));
        } else answer(box, null);
      };
      const setNum = (ds) => { st.ds = ds; $(".dv-num").value = digitText(ds); $(".dv-err").textContent = ""; };
      const stop = autoplay(play, speed, { step: () => { st.k = Math.min(n(), st.k + 1); draw(); }, done: () => st.k >= n(), restart: () => { st.k = 0; draw(); } });
      $(".dv-num").addEventListener("change", () => {
        const ds = parse($(".dv-num").value, st.b);
        if (!ds) { $(".dv-err").textContent = `המספר : 1 עד ${MAXD} ספרות בבסיס ${st.b}`; return; }
        stop(); setNum(ds); st.k = 0; draw();
      });
      $(".dv-num").addEventListener("keydown", (e) => { if (e.key === "Enter") $(".dv-num").blur(); });
      $(".dv-m").addEventListener("change", () => { stop(); st.m = Number($(".dv-m").value); st.k = 0; draw(); });
      $(".dv-dir").addEventListener("change", () => { stop(); st.dir = $(".dv-dir").value === "msb" ? "msb" : "lsb"; st.k = 0; draw(); });
      $(".dv-b").addEventListener("change", () => {
        stop();
        const nb = Number($(".dv-b").value), v = big(st.ds, st.b);
        st.b = nb; setNum(toDigits(v, nb));
        if (gcd(st.m, nb) !== 1) st.m = 3;
        st.k = 0; draw();
      });
      // a digit concatenated at the chosen end, and read at once: the machine's last step
      $(".dv-add").addEventListener("click", (e) => {
        const push = e.target.closest(".dv-push"), pop = e.target.closest(".dv-pop"), atMsb = st.dir === "msb";
        if (push && n() < MAXD) { stop(); const dd = Number(push.dataset.d); setNum(atMsb ? [dd, ...st.ds] : [...st.ds, dd]); st.k = n(); draw(); }
        if (pop && n() > 1) { stop(); setNum(atMsb ? st.ds.slice(1) : st.ds.slice(0, -1)); st.k = Math.min(st.k, n()); draw(); }
      });
      const seed = seedControls(box, $(".dv-anchor"), (rng) => {
        stop();
        const len = 6 + Math.floor(rng() * 5);
        setNum(Array.from({ length: len }, (_, i) => (i === 0 ? 1 + Math.floor(rng() * (st.b - 1)) : Math.floor(rng() * st.b))));
        st.k = 0; draw();
      }, { fresh: false });
      $(".dv-rand").addEventListener("click", () => seed.draw());
      $(".ex-start").addEventListener("click", () => { stop(); st.k = 0; draw(); });
      $(".ex-prev").addEventListener("click", () => { stop(); st.k = Math.max(0, st.k - 1); draw(); });
      $(".ex-next").addEventListener("click", () => { st.k = Math.min(n(), st.k + 1); draw(); });
      $(".ex-end").addEventListener("click", () => { stop(); st.k = n(); draw(); });
      $(".ex-reset").addEventListener("click", () => {
        stop(); Object.assign(st, { m: d0.m, b: d0.b, k: 0, dir: d0.dir }); setNum(parse(d0.num, d0.b) || [1, 0, 1, 1]); draw();
      });
      peekRing($(".dv-ring"), st, draw);
      setNum(st.ds);
      draw();
    },
  });

  // The box (0056): the digits that enter a window of L digits, one machine chosen in a
  // list (a digit at the LSB or at the MSB). The data path: the window's cells, the digit
  // that enters, the digit that leaves and the remainder's update; up to 16 windows also
  // the machine with a state per window (a double circle: the window divides by m), and the
  // number of states of the smallest machine. At the LSB any m works; at the MSB the update
  // divides by B, so m must be coprime to B (the others are disabled in the list).
  const WMAX = 16, LMAX = 8, FEWMAX = 4096;
  const WMS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15];
  // The states of the smallest machine that says whether the window divides by m: the
  // direct machine (a state per window) minimized by partition refinement, as
  // tools/figures/q0056.py's fewest_states; null above FEWMAX windows.
  const winFewest = (m, b, L, msb) => {
    const n = b ** L;
    if (n > FEWMAX) return null;
    let cls = Array.from({ length: n }, (_, w) => (w % m === 0 ? 1 : 0)), count = new Set(cls).size;
    for (;;) {
      const ids = new Map();
      const next = cls.map((c, w) => {
        const key = [c, ...Array.from({ length: b }, (_, d) => cls[winStep(w, d, b, L, msb)])].join(",");
        if (!ids.has(key)) ids.set(key, ids.size);
        return ids.get(key);
      });
      if (ids.size === count) return count;
      cls = next; count = ids.size;
    }
  };
  const fewMemo = new Map();
  const fewest = (m, b, L, msb) => {
    const key = `${m},${b},${L},${msb}`;
    if (!fewMemo.has(key)) fewMemo.set(key, winFewest(m, b, L, msb));
    return fewMemo.get(key);
  };
  const winfsmView = () => ({
    mount(box) {
      const d0 = { m: Number(box.dataset.m || 3), b: Number(box.dataset.base || 2), L: Number(box.dataset.len || 3), init: box.dataset.init || "000",
        bits: box.dataset.num || "1101", dir: box.dataset.dir === "msb" ? "msb" : "lsb" };
      const st = { m: d0.m, b: d0.b, L: d0.L, init: [], ds: [], k: 0, dir: d0.dir, peek: null, all: false };
      box.innerHTML =
        `<div class="ex-controls">` +
        `<label>מחלקים ב-m <select class="wf-m" aria-label="המחלק m">${WMS.map((v) => `<option value="${v}">${v}</option>`).join("")}</select></label>` +
        `<label>בכל מחזור <select class="wf-b" aria-label="הבסיס : כמה ביטים נכנסים בכל מחזור">${BASES.map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select></label>` +
        DIR_LIST("wf-dir") +
        `<label><span>אורך L</span><input type="range" class="wf-L" min="1" max="${LMAX}" step="1" value="${st.L}" dir="ltr" aria-label="אורך החלון, מ-1 עד ${LMAX} ספרות"><output class="wf-out-L">${st.L}</output></label>` +
        `<label><span>החלון בהתחלה</span><input type="text" class="ex-num wf-init" dir="ltr" maxlength="${LMAX}" spellcheck="false" aria-label="החלון אחרי reset, L ספרות, הגבוהה משמאל"></label>` +
        `<label><span>הספרות</span><input type="text" class="ex-num wf-num" dir="ltr" maxlength="${MAXD}" spellcheck="false" aria-label="הספרות שנכנסות לחלון, לפי סדר ההגעה, עד ${MAXD}"></label>` +
        `<button type="button" class="md-button wf-rand">ספרות אקראיות</button><span class="wf-anchor"></span>` +
        `<button type="button" class="md-button ex-reset">חזרה לערכים של העמוד</button><span class="fl-err wf-err" aria-live="polite"></span></div>` +
        `<div class="ex-controls ex-play-row">` +
        `<button type="button" class="md-button ex-start">לפני הספרה הראשונה</button>` +
        `<button type="button" class="md-button ex-prev">הספרה הקודמת</button>` +
        `<button type="button" class="md-button md-button--primary ex-next">הספרה הבאה</button>` +
        `<button type="button" class="md-button ex-end">כל הספרות</button>` +
        `<button type="button" class="md-button ex-play">הפעלה</button>` + speedSel(1400, 800, 350) +
        `<span class="ex-pos"></span><span class="wf-add" role="group"></span></div>` +
        `<div class="wf-path" data-steady></div><p class="wf-rule"></p><p class="wf-rem"></p>` +
        `<div class="dv-pair"><div class="dv-side"><p class="ex-title wf-head"></p><div class="dv-ring wf-ring"></div></div></div>` +
        `<span class="viz-legend dv-legend wf-legend"></span>` +
        `<div class="ex-fold wf-fold" data-fold="closed"><p class="ex-fold-title">הדרך לנוסחאות של החצים ושל השארית</p><ol class="dv-derive"></ol></div>` +
        `<div class="dv-moves"><div class="wf-moves-head"><p class="dv-moves-title"></p>` +
        `<button type="button" class="md-button wf-all" aria-pressed="false" hidden></button></div><div class="dv-moves-body"></div></div>`;
      const $ = (sel) => box.querySelector(sel);
      const play = $(".ex-play"), speed = $(".ex-speed");
      const n = () => st.ds.length;
      const fit = (ds) => { const pad = Array(Math.max(0, st.L - ds.length)).fill(0); return [...pad, ...ds].slice(-st.L); };
      const ok = (m, b, msb) => !msb || gcd(m, b) === 1;     // at the MSB the update needs B^-1 mod m
      // a change that leaves the MSB machine without B^-1 mod m: m goes back to 3 (coprime to
      // every base here); the list then shows the other m disabled, each with its reason
      const keepValid = () => { if (!ok(st.m, st.b, st.dir === "msb")) st.m = 3; };

      const draw = (keep = false) => {
        const { m, b, L } = st, N = n(), msb = st.dir === "msb", inv = divInv(b % m, m), size = b ** L;
        st.k = Math.min(st.k, N);
        if (!keep || size > WMAX) st.peek = null;
        $(".wf-m").value = String(m); $(".wf-b").value = String(b); $(".wf-dir").value = st.dir;
        $(".wf-L").value = String(L); $(".wf-out-L").textContent = String(L);
        [...$(".wf-m").options].forEach((o) => {
          o.disabled = !ok(Number(o.value), b, msb);
          o.title = o.disabled ? `בשרשור ל-MSB צריך ${b}⁻¹ mod ${o.value}, והוא לא קיים` : "";
        });
        const init = Number(big(st.init, b)), run = winRun(st.ds, m, b, L, init, msb), k = st.k, now = run[k];
        const cl = b ** L % m, ch = b ** (L - 1) % m;
        $(".ex-pos").textContent = `ספרה ${k} מתוך ${N}`;
        $(".ex-prev").disabled = $(".ex-start").disabled = k === 0;
        $(".ex-next").disabled = $(".ex-end").disabled = k === N;
        const wText = (w) => digitText(fit(toDigits(BigInt(w), b, L)));
        // the way to the formulas, folded: the general steps; this run's constants are in the rule line
        $(".dv-derive").innerHTML = stepsList(msb ? [
          `ספרה ${ltr("d")} נכנסת משמאל והנמוכה ${ltr("out = w mod B")} יוצאת : ${ltr("w' = d·B^(L−1) + ⌊w / B⌋")}.`,
          `מצב לכל חלון, ${ltr(`${b}^${L} = ${size.toLocaleString("en-US")}`)} מצבים, וכל חץ הוא ${ltr(`w' = d·${b ** (L - 1)} + ⌊w / ${b}⌋`)}.`,
          `מודולו ${ltr("m")} : ${ltr("⌊w / B⌋ = (w − out)·B⁻¹ ≡ (r − out)·B⁻¹")}, ולכן ${ltr("r' = ((r − out)·B⁻¹ + d·C) mod m")}, ${ltr("C = B^(L−1) mod m")}.`,
        ] : [
          `ספרה ${ltr("d")} נכנסת מימין והגבוהה ${ltr("out")} יוצאת : ${ltr("w' = B·w + d − out·B^L")}.`,
          `מצב לכל חלון, ${ltr(`${b}^${L} = ${size.toLocaleString("en-US")}`)} מצבים, וכל חץ הוא ${ltr(`w' = (${b}·w + d) mod ${size}`)}.`,
          `מודולו ${ltr("m")} לא צריך את החלון : ${ltr("r' = (B·r + d − out·C) mod m")}, כאשר ${ltr("C = B^L mod m")} הוא מה ששווה הספרה שיוצאת.`,
        ]);
        // the data path: the window's cells (the highest on the left), the digit in at one end, the digit out at the other
        const cells = toDigits(BigInt(now.w), b, L), pad = Array(L - cells.length).fill(0), win = [...pad, ...cells];
        const din = k ? st.ds[k - 1] : null, gone = k ? now.out : null;
        const inCell = k ? (msb ? 0 : L - 1) : -1;
        const out = `<span class="wf-io wf-out${k ? "" : " is-idle"}"><span class="dv-tag">יוצאת</span><span class="dv-cell is-gone">${k ? DIG[gone] : "·"}</span></span>`;
        const inn = `<span class="wf-io wf-in${k ? "" : " is-idle"}"><span class="dv-tag">נכנסת</span><span class="dv-cell is-in">${k ? DIG[din] : "·"}</span></span>`;
        const stream = `<span class="wf-stream" dir="ltr"><span class="dv-tag">הספרות</span><span class="dv-cells">` +
          st.ds.map((d, i) => `<span class="dv-cell${i < k ? " is-read" : ""}${i === k - 1 ? " is-now" : ""}">${DIG[d]}</span>`).join("") + `</span></span>`;
        $(".wf-path").innerHTML = stream +
          `<div class="wf-reg" dir="ltr">${msb ? inn : out}<span class="dv-tag">MSB</span><span class="dv-cells wf-win">` +
          win.map((d, i) => `<span class="dv-cell${i === inCell ? " is-in" : ""}">${DIG[d]}</span>`).join("") +
          `</span><span class="dv-tag">LSB</span>${msb ? out : inn}</div>`;
        // the rule with this run's constants, then this step with its numbers
        $(".wf-rule").innerHTML = msb
          ? `העדכון : ${ltr(`r' = ((r − out)·${inv} + d·${ch}) mod ${m}`)}, כי ${ltr(`${b}⁻¹ mod ${m} = ${inv}`)} ו-${ltr(`C = ${b}^${L - 1} mod ${m} = ${ch}`)}.`
          : `העדכון : ${ltr(`r' = (${b}·r + d − out·${cl}) mod ${m}`)}, כי ${ltr(`C = ${b}^${L} mod ${m} = ${cl}`)}.`;
        $(".wf-rem").innerHTML = (k === 0
            ? `אחרי reset : החלון ${code(digitText(win))} = ${ltr(init)}, ${ltr(`r = ${init} mod ${m} = ${now.r}`)}`
            : msb ? `${ltr(`r' = ((${run[k - 1].r} − ${gone})·${inv} + ${din}·${ch}) mod ${m} = ${now.r}`)}; החלון ${code(digitText(win))} = ${ltr(now.w)}, ${ltr(`${now.w} mod ${m} = ${now.w % m}`)}`
              : `${ltr(`r' = (${b}·${run[k - 1].r} + ${din} − ${gone}·${cl}) mod ${m} = ${now.r}`)}; החלון ${code(digitText(win))} = ${ltr(now.w)}, ${ltr(`${now.w} mod ${m} = ${now.w % m}`)}`) +
          (now.r === 0 ? `, <span class="wv-ok">מתחלק ב-${ltr(m)} ✓</span>` : `, לא מתחלק ב-${ltr(m)}`) + ".";
        const few = fewest(m, b, L, msb), fewText = few === null ? "" : `; המינימלית : ${few.toLocaleString("en-US")}`;
        $(".wf-head").textContent = `המכונה הישירה : ${size.toLocaleString("en-US")} מצבים${size <= WMAX ? "" : ", יותר מדי לציור"}${fewText}`;
        $(".wf-ring").innerHTML = size <= WMAX ? ring({
          n: size, b, t: Array.from({ length: size }, (_, w) => Array.from({ length: b }, (_, d) => winStep(w, d, b, L, msb))),
          cur: now.w, prev: k ? run[k - 1].w : null, last: din, mk: `wf-arrow-${box.dataset.dvqIndex || 0}`, peek: st.peek,
          label: wText, title: (w) => `${wText(w)} = ${w}`, accept: (w) => w % m === 0,
          aria: `המכונה של החלון : ${size} מצבים, החלון הנוכחי ${digitText(win)}`,
        }) : `<p class="ex-note">‏${ltr(`${b}^${L} = ${size.toLocaleString("en-US")}`)} חלונות. נתיב הנתונים הוא אותה מכונה : רגיסטר הזזה של ${ltr(L)} ספרות ורגיסטר שארית.</p>`;
        $(".wf-legend").innerHTML = size <= WMAX ? legendOf(b, "עיגול כפול : החלון מתחלק") + (st.peek !== null ? `<span><i class="dv-key-peek"></i>המעברים של החלון שנבחר</span>` : "") : "";
        // the moves out of the current window, or of a window clicked on the ring: the next
        // window and the remainder, each with the numbers put in; from base 4 only the row of
        // the next digit (of 0 when none is next), unless all are asked for
        const from = st.peek ?? now.w, fr = from % m, fo = msb ? from % b : Math.floor(from / b ** (L - 1)), next = st.peek === null && k < N ? st.ds[k] : null;
        const few1 = b > 2 && !st.all, shown = few1 ? [next ?? 0] : Array.from({ length: b }, (_, dd) => dd);
        $(".dv-moves-title").innerHTML = `המעברים מ${st.peek === null ? "החלון הנוכחי" : "החלון שנבחר"} ${code(wText(from))} = ${ltr(from)} (שארית ${ltr(fr)}, תצא ${ltr(DIG[fo])}).` + (size > WMAX ? ""
          : st.peek === null ? " לחיצה על חלון בגרף מראה את שלו." : " לחיצה נוספת חוזרת לנוכחי.");
        $(".dv-moves-body").innerHTML = movesTable(["הספרה d", "החלון הבא", "השארית הבאה"], shown.map((dd) => {
          const w2 = winStep(from, dd, b, L, msb), raw = msb ? (fr - fo) * inv + dd * ch : b * fr + dd - fo * cl, r2 = ((raw % m) + m) % m;
          return [nextMark(dd, next),
            ltr(msb ? `${dd}·${b ** (L - 1)} + ⌊${from} / ${b}⌋ = ${w2}` : `(${b}·${from} + ${dd}) mod ${size} = ${w2}`) + ` → ${code(wText(w2))}`,
            ltr(msb ? `((${fr} − ${fo})·${inv} + ${dd}·${ch}) mod ${m} ${modTail(raw, m)}` : `(${b}·${fr} + ${dd} − ${fo}·${cl}) mod ${m} ${modTail(raw, m)}`) + (r2 === 0 ? " ✓" : "")];
        }), few1 ? 0 : next);
        const all = $(".wf-all");
        all.hidden = b <= 2;
        all.textContent = st.all ? "רק הספרה הבאה" : `כל ${b} הספרות`;
        all.setAttribute("aria-pressed", String(st.all));
        // the digit buttons beside the playback bar: a digit enters at once, as the machine's last step
        const side = msb ? "משמאל" : "מימין";
        $(".wf-add").setAttribute("aria-label", `ספרה חדשה נכנסת ${side}`);
        $(".wf-add").innerHTML = b <= 4
          ? Array.from({ length: b }, (_, dd) => `<button type="button" class="md-button md-button--primary wf-push" data-d="${dd}" title="הספרה ${dd} נכנסת ${side}" aria-label="הספרה ${dd} נכנסת ${side}">${dd}</button>`).join(" ") +
            ` <button type="button" class="md-button wf-pop" title="מחיקה של הספרה האחרונה" aria-label="מחיקה של הספרה האחרונה">מחיקה</button>`
          : `<span class="ex-note">בבסיס ${ltr(b)} מקלידים בשדה (${ltr(b === 16 ? "0-9, a-f" : "0-9")}).</span>`;
        if (k === N && N) answer(box, `אחרי ${ltr(N)} ספרות החלון הוא ${code(digitText(win))} = ${ltr(now.w)}, ${now.r === 0 ? "ומתחלק" : "ולא מתחלק"} ב-${ltr(m)} (שארית ${ltr(now.r)}).`, box.querySelectorAll(".wf-win, .fs-node.is-cur"));
        else answer(box, null);
      };
      const setInit = (ds) => { st.init = fit(ds); $(".wf-init").value = digitText(st.init); };
      const setNum = (ds) => { st.ds = ds; $(".wf-num").value = ds.length ? digitText(ds) : ""; $(".wf-err").textContent = ""; };
      const stop = autoplay(play, speed, { step: () => { st.k = Math.min(n(), st.k + 1); draw(); }, done: () => st.k >= n(), restart: () => { st.k = 0; draw(); } });
      $(".wf-num").addEventListener("change", () => {
        const ds = parse($(".wf-num").value, st.b);
        if (!ds) { $(".wf-err").textContent = `הספרות : 1 עד ${MAXD} ספרות בבסיס ${st.b}`; return; }
        stop(); setNum(ds); st.k = 0; draw();
      });
      $(".wf-init").addEventListener("change", () => {
        const ds = parse($(".wf-init").value, st.b, LMAX);
        if (!ds) { $(".wf-err").textContent = `החלון : עד ${st.L} ספרות בבסיס ${st.b}`; setInit(st.init); return; }
        stop(); setInit(ds); $(".wf-err").textContent = ""; st.k = 0; draw();
      });
      [$(".wf-num"), $(".wf-init")].forEach((el) => el.addEventListener("keydown", (e) => { if (e.key === "Enter") el.blur(); }));
      $(".wf-m").addEventListener("change", () => { stop(); st.m = Number($(".wf-m").value); $(".wf-err").textContent = ""; st.k = 0; draw(); });
      $(".wf-dir").addEventListener("change", () => { stop(); st.dir = $(".wf-dir").value === "msb" ? "msb" : "lsb"; $(".wf-err").textContent = ""; keepValid(); st.k = 0; draw(); });
      $(".wf-L").addEventListener("input", () => { stop(); st.L = Number($(".wf-L").value); setInit(st.init); st.k = 0; draw(); });
      $(".wf-b").addEventListener("change", () => {
        stop();
        const nb = Number($(".wf-b").value), v = big(st.init, st.b);
        st.b = nb;
        setInit(toDigits(v % BigInt(nb) ** BigInt(st.L), nb));   // the window's value, as far as it fits
        setNum(st.ds.map((d) => d % nb));
        keepValid();
        st.k = 0; draw();
      });
      $(".wf-add").addEventListener("click", (e) => {
        const push = e.target.closest(".wf-push"), pop = e.target.closest(".wf-pop");
        if (push && n() < MAXD) { stop(); setNum([...st.ds, Number(push.dataset.d)]); st.k = n(); draw(); }
        if (pop && n() > 1) { stop(); setNum(st.ds.slice(0, -1)); st.k = Math.min(st.k, n()); draw(); }
      });
      $(".wf-all").addEventListener("click", () => { st.all = !st.all; draw(true); });
      const seed = seedControls(box, $(".wf-anchor"), (rng) => {
        stop();
        setNum(Array.from({ length: 6 + Math.floor(rng() * 5) }, () => Math.floor(rng() * st.b)));
        st.k = 0; draw();
      }, { fresh: false });
      $(".wf-rand").addEventListener("click", () => seed.draw());
      $(".ex-start").addEventListener("click", () => { stop(); st.k = 0; draw(); });
      $(".ex-prev").addEventListener("click", () => { stop(); st.k = Math.max(0, st.k - 1); draw(); });
      $(".ex-next").addEventListener("click", () => { st.k = Math.min(n(), st.k + 1); draw(); });
      $(".ex-end").addEventListener("click", () => { stop(); st.k = n(); draw(); });
      const reset = () => {
        Object.assign(st, { m: d0.m, b: d0.b, L: d0.L, k: 0, dir: d0.dir, all: false });
        setInit(parse(d0.init, d0.b, LMAX) || []); setNum(parse(d0.bits, d0.b) || [1, 1, 0, 1]);
      };
      $(".ex-reset").addEventListener("click", () => { stop(); reset(); draw(); });
      peekRing($(".wf-ring"), st, draw);
      reset();
      draw();
    },
  });

  dvqExplorers.register({
    views: { divfsm: divfsmView, winfsm: winfsmView },
    help: {
      divfsm: "בוחרים ברשימה איפה הספרה החדשה נכנסת : כ-LSB (המכונה קוראת את המספר מה-MSB, והמצב הוא השארית) או כ-MSB (המכונה קוראת מה-LSB). בכל צעד המכונה קוראת עוד ספרה, והגרף מראה את המצב הנוכחי, את המעבר האחרון ואת המעברים שיוצאים ממנו. בוחרים m ובסיס (כמה ביטים במחזור), מקלידים מספר, משרשרים ספרות בכפתורים או מגרילים. בסוף המכונה במצב 0 בדיוק כשהמספר מתחלק.",
      winfsm: "החלון שומר רק את L הספרות האחרונות. בוחרים ברשימה איפה ספרה חדשה נכנסת : מימין (שרשור ל-LSB, הספרה השמאלית יוצאת) או משמאל (שרשור ל-MSB, הימנית יוצאת). נתיב הנתונים מראה את החלון, את הספרה שנכנסת ואת זו שיוצאת, ואת עדכון השארית בלי לחשב את החלון מחדש. כשיש עד 16 חלונות מופיעה גם המכונה עם מצב לכל חלון, ובראשה מספר המצבים של המכונה הקטנה ביותר. בשרשור ל-LSB כל m עובד; בשרשור ל-MSB רק m זר לבסיס, כי העדכון מחלק בבסיס. הדרך לנוסחאות מקופלת ליד הגרף, וטבלת המעברים שמתחתיו מראה לאן מוביל כל ספרה מהחלון הנוכחי, או מחלון שלוחצים עליו.",
    },
    models: { divInv, divTable, divRun, winRun, winStep, winFewest },
    cols: {                                               // the machine beside the derivation, the digits and the moves
      divfsm: { side: ".dv-derive, .dv-digits, .dv-moves, .dv-legend", w: "minmax(0, 0.75fr)" },   // the legend under the moves
      winfsm: { main: ".dv-pair, .dv-legend", side: ".wf-path, .wf-rule, .wf-rem, .wf-fold", w: "minmax(0, 0.7fr)" },   // the ring and its legend beside the data path, the two lines and the folded derivation; the moves full width under them
    },
  });
})();
