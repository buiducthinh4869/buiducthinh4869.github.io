/* Trade atlas hero, part 5 of 6: Look back (step 5), on a clean panel: the globe is hidden.
   One point = one exporter x HS6 product of the set tied to the chosen shock (hero_lookback.json: the 2,000 largest
   exports in the year before with an SPP). x = SPP percentile before the shock: each year's rank among ALL exporter x
   product positions with an SPP that year (not among the points drawn), averaged over the pre-shock window, with the
   three parts re-standardised on that window only. y = change in the exporter's share of world exports of the product,
   percentage points (symmetric log scale). Size = exports in the year before; colour = product group; Vietnam ringed.
   Above it, the main reading: five columns, one per fifth of the SPP percentile (0-20, ..., 80-100), each the share of
   its positions that gained world export share, with the count of positions. Description only: no fit, no regression.
   A click (or a second tap) on a point opens Explore (step 6) on that product. */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  T.add({
    lk_s301: "Section 301", lk_covid: "COVID-19", lk_rus: "Russia", lk_chip: "Chips", lk_tabs: "Shock",
    lk_pre: "Year before", lk_post: "Year after",
    lk_cap: "Of the {n} positions shown, {k} gained world export share between {a} and {b}. Of Vietnam's {nv}, {kv} gained.",
    lk_cap0: "Of the {n} positions shown, {k} gained world export share between {a} and {b}. None of them is Vietnam's.",
    lk_x: "SPP percentile before the shock, among all exporter–product positions with an SPP (yearly rank, average {w0}–{w1})",
    lk_y: "Change in world export share, {a} to {b} (percentage points, compressed scale)",
    lk_size: "Size: exports in {a} · Ringed: Vietnam", lk_click: "Click a point to see its flows on the globe.",
    lk_tap: "Tap a point to see its name. Tap it again to see its flows on the globe.",
    lk_tip_s: "SPP percentile before:", lk_tip_x: "Exports in {a}:", lk_tip_d: "World share {a} → {b}:",
    lk_q: "Share of positions that gained world export share, by fifth of SPP percentile", lk_qn: "n = {n}",
    lk_note: "{k} of the {n} points have an SPP percentile of 80 or more. Only the largest positions are drawn, at most 2,000, each with exports of US$ 1 million or more in {a}. The percentile is computed among all positions, so the five columns hold unequal numbers of points."
  }, {
    lk_s301: "Section 301", lk_covid: "COVID-19", lk_rus: "Nga", lk_chip: "Chip", lk_tabs: "Cú sốc",
    lk_pre: "Năm trước", lk_post: "Năm sau",
    lk_cap: "Trong {n} vị thế trên hình, {k} vị thế tăng thị phần xuất khẩu thế giới từ {a} đến {b}. Với Việt Nam là {kv} trên {nv}.",
    lk_cap0: "Trong {n} vị thế trên hình, {k} vị thế tăng thị phần xuất khẩu thế giới từ {a} đến {b}. Không vị thế nào là của Việt Nam.",
    lk_x: "Phân vị SPP trước cú sốc, xếp trong mọi vị thế nước–sản phẩm có SPP (hạng từng năm, trung bình {w0}–{w1})",
    lk_y: "Thay đổi thị phần xuất khẩu thế giới, {a} đến {b} (điểm phần trăm, thang nén)",
    lk_size: "Kích thước: xuất khẩu năm {a} · Có viền: Việt Nam", lk_click: "Bấm vào một điểm để xem các luồng của nó trên quả cầu.",
    lk_tap: "Chạm vào một điểm để xem tên. Chạm lần nữa để xem các luồng của nó trên quả cầu.",
    lk_tip_s: "Phân vị SPP trước cú sốc:", lk_tip_x: "Xuất khẩu năm {a}:", lk_tip_d: "Thị phần thế giới {a} → {b}:",
    lk_q: "Tỷ lệ vị thế tăng thị phần xuất khẩu thế giới, theo từng phần năm của phân vị SPP", lk_qn: "n = {n}",
    lk_note: "{k} trên {n} điểm có phân vị SPP từ 80 trở lên. Chỉ vẽ các vị thế lớn nhất, tối đa 2.000, mỗi vị thế xuất khẩu từ 1 triệu US$ trở lên năm {a}. Phân vị được tính trong toàn bộ vị thế, nên năm cột có số điểm khác nhau."
  });
  var fig = X.fig || document.querySelector(".th-fig"), card = fig && fig.querySelector('.th-step[data-step="5"]');
  if (!card) return;
  var L = { id: "s301", on: false, data: null, pts: [], yrs: {} }, box = null, cv = null, svg = null, dpr = Math.min(window.devicePixelRatio || 1, 2), R = null, sel = -1;
  X.look = L;
  var tabs = card.querySelector(".th-tabs"), yrs = card.querySelector(".th-yrs"), capEl = card.querySelector(".th-cap"), noteEl = card.querySelector(".th-lknote");
  var BINS = [0, 20, 40, 60, 80, 100];

  function mount() {
    if (box) return;
    box = T.el("div", "th-look"); cv = T.el("canvas", "th-lcv"); svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "th-axes"); svg.setAttribute("aria-hidden", "true");
    box.appendChild(cv); box.appendChild(svg); fig.querySelector(".th-slot").appendChild(box);
    cv.addEventListener("pointermove", function (ev) { if (ev.pointerType === "mouse") hover(near(ev), ev); });
    cv.addEventListener("pointerleave", function () { hover(-1); });
    var last = -1;
    cv.addEventListener("click", function (ev) {
      var i = near(ev);
      if (i < 0) { hover(-1); last = -1; return; }
      if (!X.touch() || last === i) { last = -1; L.click(i); return; }
      last = i; hover(i, ev);
    });
    if (window.ResizeObserver) new ResizeObserver(function () { if (L.on) build(); }).observe(box);
  }
  // an SVG label broken into lines no wider than w (px)
  function wrap(t, str, w, lh) {
    var words = str.split(" "), line = [], tsp = t.text(null).append("tspan").attr("x", t.attr("x")), n = 0;
    words.forEach(function (wd) {
      line.push(wd); tsp.text(line.join(" "));
      if (tsp.node().getComputedTextLength() > w && line.length > 1) {
        line.pop(); tsp.text(line.join(" ")); line = [wd]; n++;
        tsp = t.append("tspan").attr("x", t.attr("x")).attr("dy", lh).text(wd);
      }
    });
    return n;
  }
  function near(ev) {
    var r = cv.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top, best = -1, bd = Infinity;
    L.pts.forEach(function (q, i) { var d = (q.x - mx) * (q.x - mx) + (q.y - my) * (q.y - my); if (d < Math.max(64, (q.r + 3) * (q.r + 3)) && d < bd) { bd = d; best = i; } });
    return best;
  }
  function paint() {
    var c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, R.W, R.H);
    L.pts.forEach(function (q, i) {
      c.globalAlpha = sel < 0 ? 0.45 : i === sel ? 1 : 0.15; c.fillStyle = X.pc(q.col);
      c.beginPath(); c.arc(q.x, q.y, q.r, 0, 7); c.fill();
    });
    c.globalAlpha = 1; c.strokeStyle = X.INK; c.lineWidth = 1.4;
    L.pts.forEach(function (q, i) { if (q.p[0] === "VNM" || i === sel) { c.beginPath(); c.arc(q.x, q.y, q.r + 2, 0, 7); c.stroke(); } });
  }
  function build() {
    if (!L.on || !L.data || !box) return;
    var S = L.data.shocks[L.id], a = L.yrs[L.id][0], b = L.yrs[L.id][1], sc = L.data.scale / 100;
    var W = Math.max(280, box.clientWidth), H = Math.max(360, box.clientHeight), ph = W < 520;
    R = { W: W, H: H, x0: ph ? 44 : 64, x1: W - (ph ? 12 : 24), q0: 34, q1: ph ? 118 : 140 };
    R.y0 = R.q1 + (ph ? 88 : 76); R.y1 = H - (ph ? 64 : 52);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + "px"; cv.style.height = H + "px";
    var dy = S.pts.map(function (p) { return (p[5][b - X.Y0] - p[5][a - X.Y0]) / sc; });
    var m = Math.max(1, d3.max(dy, Math.abs));
    var xs = d3.scaleLinear().domain([0, 100]).range([R.x0, R.x1]), ys = d3.scaleSymlog().constant(0.05).domain([-m, m]).range([R.y1, R.y0]);
    var rs = d3.scaleSqrt().domain([0, d3.max(S.pts, function (p) { return p[4]; }) || 1]).range([1, ph ? 4.5 : 6]);
    L.pts = S.pts.map(function (p, i) { return { x: xs(p[3]), y: ys(dy[i]), r: rs(p[4]), col: X.GCOL[p[2]], p: p, dy: dy[i] }; });
    sel = -1; paint();
    var s = d3.select(svg).attr("width", W).attr("height", H); s.selectAll("*").remove();
    // the five columns: share of positions that gained, by fifth of the SPP percentile
    var qs = BINS.slice(0, 5).map(function (lo, j) {
      var hi = BINS[j + 1], inb = L.pts.filter(function (q) { return q.p[3] >= lo && (j === 4 ? q.p[3] <= hi : q.p[3] < hi); });
      return { lo: lo, hi: hi, n: inb.length, k: inb.filter(function (q) { return q.dy > 0; }).length };
    });
    L.q = qs;
    var qg = s.append("g").attr("class", "th-ax th-qb"), qh = d3.scaleLinear().domain([0, 1]).range([R.q1, R.q0 + 14]);
    wrap(qg.append("text").attr("class", "th-axl").attr("x", R.x0).attr("y", ph ? 10 : 14), T.t("lk_q"), R.x1 - R.x0, 13);
    qs.forEach(function (o) {
      var x0 = xs(o.lo) + 3, x1 = xs(o.hi) - 3, sh = o.n ? o.k / o.n : 0;
      qg.append("rect").attr("class", "th-qbg").attr("x", x0).attr("width", x1 - x0).attr("y", qh(1)).attr("height", qh(0) - qh(1));
      if (o.n) qg.append("rect").attr("class", "th-qbar").attr("x", x0).attr("width", x1 - x0).attr("y", qh(sh)).attr("height", qh(0) - qh(sh));
      qg.append("text").attr("class", "th-qv").attr("x", (x0 + x1) / 2).attr("y", (o.n ? qh(sh) : qh(0)) - 4).attr("text-anchor", "middle").text(o.n ? T.nf(sh * 100, 0) + "%" : "");
      var qn = qg.append("text").attr("class", "th-qn").attr("x", (x0 + x1) / 2).attr("y", R.q1 + 14).attr("text-anchor", "middle");
      qn.append("tspan").text(o.lo + "–" + o.hi);
      qn.append("tspan").attr("x", (x0 + x1) / 2).attr("dy", 12).text(T.t("lk_qn", { n: T.nf(o.n, 0) }));
    });
    var ax = s.append("g").attr("class", "th-ax");
    ax.append("g").attr("transform", "translate(0," + R.y1 + ")").call(d3.axisBottom(xs).tickValues(BINS).tickFormat(function (v) { return T.nf(v, 0); }));
    var tv = [-50, -10, -1, -0.1, 0, 0.1, 1, 10, 50].filter(function (v) { return Math.abs(v) <= m; });
    ax.append("g").attr("transform", "translate(" + R.x0 + ",0)").call(d3.axisLeft(ys).tickValues(tv).tickFormat(function (v) { return (v > 0 ? "+" : "") + T.nf(v, Math.abs(v) < 1 && v ? 1 : 0); }));
    ax.append("line").attr("class", "th-zero").attr("x1", R.x0).attr("x2", R.x1).attr("y1", ys(0)).attr("y2", ys(0));
    BINS.slice(1, 5).forEach(function (v) { ax.append("line").attr("class", "th-qsep").attr("x1", xs(v)).attr("x2", xs(v)).attr("y1", R.y0).attr("y2", R.y1); });
    var lx = R.x0 - (ph ? 36 : 56), lw = R.x1 - lx;
    wrap(ax.append("text").attr("class", "th-axl" + (ph ? " th-axs" : "")).attr("x", R.x0).attr("y", R.y1 + 30), T.t("lk_x", { w0: S.win[0], w1: S.win[1] }), R.x1 - R.x0, 13);
    var yl = ax.append("text").attr("class", "th-axl" + (ph ? " th-axs" : "")).attr("x", lx).attr("y", R.y0 - (ph ? 48 : 34)), nl = wrap(yl, T.t("lk_y", { a: a, b: b }), lw, 13);
    ax.append("text").attr("class", "th-axl th-axs").attr("x", lx).attr("y", R.y0 - (ph ? 48 : 34) + 13 * (nl + 1)).text(T.t("lk_size", { a: S.pre }));
    var k = dy.filter(function (v) { return v > 0; }).length, vn = L.pts.filter(function (q) { return q.p[0] === "VNM"; }), nv = vn.length, kv = vn.filter(function (q) { return q.dy > 0; }).length;
    capEl.textContent = T.t(nv ? "lk_cap" : "lk_cap0", { n: T.nf(L.pts.length, 0), k: T.nf(k, 0), a: a, b: b, kv: T.nf(kv, 0), nv: T.nf(nv, 0) });
    noteEl.textContent = T.t("lk_note", { k: T.nf(L.q[4].n, 0), n: T.nf(L.pts.length, 0), a: S.pre });
    X.yearText(a + " → " + b);
    X.setKey([["p", T.t("h_col")]].concat(X.G.map(function (g, i) { return ["dot", X.GCOL[i], X.gname(i)]; })).concat([["p", T.t(X.touch() ? "lk_tap" : "lk_click"), 1]]));
  }
  function controls() {
    tabs.textContent = "";
    T.seg(tabs, X.SHOCKS.map(function (s) { return [s, T.t("lk_" + s)]; }), L.id, function (v) { L.id = v; years(); build(); });
    tabs.setAttribute("aria-label", T.t("lk_tabs"));
    years();
  }
  function years() {
    yrs.textContent = "";
    [["lk_pre", 0], ["lk_post", 1]].forEach(function (q) {
      var lb = T.el("label", "th-sel"), sl = T.el("select");
      lb.appendChild(T.el("span", null, T.t(q[0]) + " "));
      var pre = L.data.shocks[L.id].pre;
      X.YEARS.forEach(function (y) {
        if (q[1] === 0 ? y > pre : y <= L.yrs[L.id][0]) return;
        var o = T.el("option", null, String(y)); o.value = y; sl.appendChild(o);
      });
      sl.value = L.yrs[L.id][q[1]];
      sl.addEventListener("change", function () {
        var v = +sl.value, c = L.yrs[L.id].slice(); c[q[1]] = v;
        if (c[0] >= c[1]) c[1] = Math.min(X.Y1, c[0] + 1);
        L.yrs[L.id] = c; years(); build();
      });
      lb.appendChild(sl); yrs.appendChild(lb);
    });
  }
  // a range set in Explore becomes the look back's before and after years
  L.setRange = function (a, b) {
    if (!(a < b) || !L.data) return;
    X.SHOCKS.forEach(function (s) { var pre = L.data.shocks[s].pre, a1 = Math.min(a, pre); L.yrs[s] = [a1, Math.max(b, a1 + 1)]; });
    if (L.on) { controls(); build(); }
  };
  L.enter = function () {
    L.on = true; mount(); box.hidden = false;
    X.load("hero_lookback").then(function (d) {
      L.data = d;
      X.SHOCKS.forEach(function (s) { if (!L.yrs[s]) L.yrs[s] = [d.shocks[s].pre, d.shocks[s].post]; });
      if (!L.on) return;
      controls(); build();
    }).catch(T.warn);
  };
  L.leave = function () { L.on = false; if (box) box.hidden = true; T.tip.hide(); };
  function hover(i, ev) {
    if (i == null || i < 0) { if (sel >= 0) { sel = -1; paint(); } T.tip.hide(); return; }
    var q = L.pts[i], p = q.p, a = L.yrs[L.id][0], b = L.yrs[L.id][1], sc = L.data.scale;
    if (sel !== i) { sel = i; paint(); }
    T.tip.show(ev, T.card({ h: T.cname(p[0]) + " · " + p[1] + " " + T.pshort(p[1], 40), sw: X.GCOL[p[2]], rows: [
      [T.t("lk_tip_s"), T.nf(p[3], 0)], [T.t("lk_tip_x", { a: L.data.shocks[L.id].pre }), X.m(p[4])],
      [T.t("lk_tip_d", { a: a, b: b }), T.nf(p[5][a - X.Y0] / sc * 100, 2) + "% → " + T.nf(p[5][b - X.Y0] / sc * 100, 2) + "% (" + (q.dy > 0 ? "+" : "") + T.nf(q.dy, 2) + ")"]],
      m: [X.gname(p[2]), T.t(X.touch() ? "lk_tap" : "lk_click")] }));
  }
  L.hover = hover;
  L.click = function (i) {
    if (i == null || i < 0) return;
    var p = L.pts[i].p;
    T.tip.hide();
    if (X.panel) X.panel.openPair(p[0], p[1], L.yrs[L.id][1]);
  };
  T.onLang(function () { if (L.on && L.data) { controls(); build(); } });
})();
