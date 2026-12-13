/* Trade atlas hero, part 4 of 5: Look back (step 5). The dots leave the globe and gather into a scatter chart.
   One point = one exporter x HS6 product of the set tied to the chosen shock (hero_lookback.json, at most 2,000, the
   largest exports in the year before). x = SPP percentile before the shock (window average, re-standardised on the
   pre-shock years only); y = change in the exporter's share of world exports of the product, percentage points, year
   before to year after (symmetric log scale); size = exports in the year before; colour = product group; Vietnam ringed.
   No fit line, no regression: the caption only counts points. A click on a point opens the explore view on that
   product with the exporter's flows. */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  T.add({
    lk_s301: "Section 301", lk_covid: "COVID-19", lk_rus: "Russia", lk_chip: "Chips", lk_tabs: "Shock",
    lk_pre: "Year before", lk_post: "Year after",
    lk_cap: "Of the {n} positions shown, {k} gained world export share between {a} and {b}. Of Vietnam's {nv}, {kv} gained.",
    lk_cap0: "Of the {n} positions shown, {k} gained world export share between {a} and {b}. None of them is Vietnam's.",
    lk_x: "SPP percentile before the shock (average {w0}–{w1})", lk_y: "Change in world export share, {a} to {b} (percentage points, compressed scale)",
    lk_size: "Size: exports in {a}; only positions worth US$ 1 million or more", lk_vn: "Ringed: Vietnam", lk_click: "Click a point to see its flows on the globe.",
    lk_tap: "Tap a point to see its name. Tap it again to see its flows on the globe.",
    lk_tip_s: "SPP percentile before:", lk_tip_x: "Exports in {a}:", lk_tip_d: "World share {a} → {b}:"
  }, {
    lk_s301: "Section 301", lk_covid: "COVID-19", lk_rus: "Nga", lk_chip: "Chip", lk_tabs: "Cú sốc",
    lk_pre: "Năm trước", lk_post: "Năm sau",
    lk_cap: "Trong {n} vị thế trên hình, {k} vị thế tăng thị phần xuất khẩu thế giới từ {a} đến {b}. Với Việt Nam là {kv} trên {nv}.",
    lk_cap0: "Trong {n} vị thế trên hình, {k} vị thế tăng thị phần xuất khẩu thế giới từ {a} đến {b}. Không vị thế nào là của Việt Nam.",
    lk_x: "Phân vị SPP trước cú sốc (trung bình {w0}–{w1})", lk_y: "Thay đổi thị phần xuất khẩu thế giới, {a} đến {b} (điểm phần trăm, thang nén)",
    lk_size: "Kích thước: xuất khẩu năm {a}; chỉ các vị thế từ 1 triệu US$ trở lên", lk_vn: "Có viền: Việt Nam", lk_click: "Bấm vào một điểm để xem các luồng của nó trên quả cầu.",
    lk_tap: "Chạm vào một điểm để xem tên. Chạm lần nữa để xem các luồng của nó trên quả cầu.",
    lk_tip_s: "Phân vị SPP trước cú sốc:", lk_tip_x: "Xuất khẩu năm {a}:", lk_tip_d: "Thị phần thế giới {a} → {b}:"
  });
  var hero = document.querySelector(".th-hero"), card = hero && hero.querySelector('.th-step[data-step="5"]');
  if (!card) return;
  var L = { id: "s301", on: false, data: null, pts: [], yrs: {} }, svg = null, G = null;
  X.look = L;
  var tabs = card.querySelector(".th-tabs"), yrs = card.querySelector(".th-yrs"), capEl = card.querySelector(".th-cap");

  function rect() {
    var W = G.box.clientWidth, H = G.box.clientHeight, ph = W < 700;
    return ph ? { x0: 46, x1: W - 14, y0: 150, y1: Math.round(H * 0.6), W: W, H: H } : { x0: Math.round(W * 0.42), x1: W - 28, y0: 116, y1: H - 92, W: W, H: H };
  }
  function build() {
    if (!L.on || !L.data) return;
    var S = L.data.shocks[L.id], yi = function (y) { return y - X.Y0; }, a = L.yrs[L.id][0], b = L.yrs[L.id][1], sc = L.data.scale / 100;
    var R = rect();
    var dy = S.pts.map(function (p) { return (p[5][yi(b)] - p[5][yi(a)]) / sc; });
    var m = Math.max(1, d3.max(dy, Math.abs));
    var xlo = Math.max(0, Math.floor((d3.min(S.pts, function (p) { return p[3]; }) || 0) / 10) * 10), xs = d3.scaleLinear().domain([xlo, 100]).range([R.x0, R.x1]), ys = d3.scaleSymlog().constant(0.05).domain([-m, m]).range([R.y1, R.y0]);
    var rs = d3.scaleSqrt().domain([0, d3.max(S.pts, function (p) { return p[4]; }) || 1]).range([1.4, R.W < 700 ? 7 : 10]);
    L.pts = S.pts.map(function (p, i) {
      var o = X.PTS[p[0]] || [0, 0];
      return { lon: o[0], lat: o[1], x: xs(p[3]), y: ys(dy[i]), r: rs(p[4]), col: X.GCOL[p[2]], del: 0.6 * i / S.pts.length, p: p, dy: dy[i] };
    });
    G.setScatter(L.pts);
    // axes and Vietnam rings
    var s = d3.select(svg).attr("width", R.W).attr("height", R.H);
    s.selectAll("*").remove();
    var ax = s.append("g").attr("class", "th-ax");
    ax.append("g").attr("transform", "translate(0," + R.y1 + ")").call(d3.axisBottom(xs).ticks(5).tickFormat(function (v) { return T.nf(v, 0); }));
    var tv = [-50, -10, -1, -0.1, 0, 0.1, 1, 10, 50].filter(function (v) { return Math.abs(v) <= m; });
    ax.append("g").attr("transform", "translate(" + R.x0 + ",0)").call(d3.axisLeft(ys).tickValues(tv).tickFormat(function (v) { return (v > 0 ? "+" : "") + T.nf(v, Math.abs(v) < 1 && v ? 1 : 0); }));
    ax.append("line").attr("class", "th-zero").attr("x1", R.x0).attr("x2", R.x1).attr("y1", ys(0)).attr("y2", ys(0));
    ax.append("text").attr("class", "th-axl").attr("x", R.x0).attr("y", R.y1 + 34).text(T.t("lk_x", { w0: S.win[0], w1: S.win[1] }));
    ax.append("text").attr("class", "th-axl").attr("x", R.x0 - 36).attr("y", R.y0 - 22).text(T.t("lk_y", { a: a, b: b }));
    ax.append("text").attr("class", "th-axl th-axs").attr("x", R.x0 - 36).attr("y", R.y0 - 8).text(T.t("lk_size", { a: S.pre }) + " · " + T.t("lk_vn"));
    var vn = L.pts.filter(function (q) { return q.p[0] === "VNM"; });
    s.append("g").attr("class", "th-vnr").selectAll("circle").data(vn).join("circle")
      .attr("cx", function (q) { return q.x; }).attr("cy", function (q) { return q.y; }).attr("r", function (q) { return q.r + 2.5; })
      .style("opacity", 0).transition().delay(X.reduced() ? 0 : 1300).duration(X.reduced() ? 0 : 300).style("opacity", 1);
    var k = dy.filter(function (v) { return v > 0; }).length, nv = vn.length, kv = vn.filter(function (q) { return q.dy > 0; }).length;
    capEl.textContent = T.t(nv ? "lk_cap" : "lk_cap0", { n: T.nf(L.pts.length, 0), k: T.nf(k, 0), a: a, b: b, kv: T.nf(kv, 0), nv: T.nf(nv, 0) });
    G.year.textContent = a + "–" + b;
    G.key.textContent = ""; G.key.appendChild(T.el("p", "th-kh", T.t("h_col")));
    X.G.forEach(function (g, i) { var sp = T.el("span", "th-ki"), d = T.el("i"); d.style.background = X.GCOL[i]; sp.appendChild(d); sp.appendChild(document.createTextNode(X.gname(i))); G.key.appendChild(sp); });
    G.key.appendChild(T.el("p", "th-ku", T.t(X.touch() ? "lk_tap" : "lk_click")));
    G.setLabels([]);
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
      var lb = T.el("label", "th-sel"), sel = T.el("select");
      lb.appendChild(T.el("span", null, T.t(q[0]) + " "));
      var pre = L.data.shocks[L.id].pre;
      X.YEARS.forEach(function (y) {
        if (q[1] === 0 ? y > pre : y <= L.yrs[L.id][0]) return;
        var o = T.el("option", null, String(y)); o.value = y; sel.appendChild(o);
      });
      sel.value = L.yrs[L.id][q[1]];
      sel.addEventListener("change", function () {
        var v = +sel.value, c = L.yrs[L.id].slice(); c[q[1]] = v;
        if (c[0] >= c[1]) c[1] = Math.min(X.Y1, c[0] + 1);
        L.yrs[L.id] = c; years(); build();
      });
      lb.appendChild(sel); yrs.appendChild(lb);
    });
  }
  // a range set by hand on the explore time bar becomes the look back's before and after years
  L.setRange = function (a, b) {
    if (!(a < b) || !L.data) return;
    X.SHOCKS.forEach(function (s) { var pre = L.data.shocks[s].pre, a1 = Math.min(a, pre); L.yrs[s] = [a1, Math.max(b, a1 + 1)]; });
    if (L.on) { controls(); build(); }
  };
  L.enter = function (g) {
    G = g; L.on = true;
    if (!svg) { svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); svg.setAttribute("class", "th-axes"); svg.setAttribute("aria-hidden", "true"); }
    G.box.appendChild(svg); svg.style.display = "";
    X.load("hero_lookback").then(function (d) {
      L.data = d;
      X.SHOCKS.forEach(function (s) { if (!L.yrs[s]) L.yrs[s] = [d.shocks[s].pre, d.shocks[s].post]; });
      if (!L.on) return;
      controls(); build(); G.fly(true);
      G.onResize = function () { if (L.on) build(); };
    }).catch(T.warn);
    G.pickScatter = function (mx, my) {
      var best = -1, bd = Infinity;
      L.pts.forEach(function (q, i) { var d = (q.x - mx) * (q.x - mx) + (q.y - my) * (q.y - my); if (d < Math.max(100, (q.r + 3) * (q.r + 3)) && d < bd) { bd = d; best = i; } });
      return best;
    };
  };
  L.leave = function (g) {
    L.on = false; if (!g) return;
    g.fly(false); g.select(null); if (svg) svg.style.display = "none";
    setTimeout(function () { if (!L.on) g.setScatter(null); }, X.reduced() ? 0 : 1100);
  };
  L.hover = function (i, ev) {
    if (i == null || i < 0) { G.select(null); T.tip.hide(); return; }
    var q = L.pts[i], p = q.p, a = L.yrs[L.id][0], b = L.yrs[L.id][1], sc = L.data.scale;
    G.select(i);
    T.tip.show(ev, T.card({ h: T.cname(p[0]) + " · " + p[1] + " " + T.pshort(p[1], 40), sw: X.GCOL[p[2]], rows: [
      [T.t("lk_tip_s"), T.nf(p[3], 0)], [T.t("lk_tip_x", { a: L.data.shocks[L.id].pre }), X.m(p[4])],
      [T.t("lk_tip_d", { a: a, b: b }), T.nf(p[5][a - X.Y0] / sc * 100, 2) + "% → " + T.nf(p[5][b - X.Y0] / sc * 100, 2) + "% (" + (q.dy > 0 ? "+" : "") + T.nf(q.dy, 2) + ")"]],
      m: [X.gname(p[2]), T.t("lk_click")] }));
  };
  L.click = function (i) {
    if (i == null || i < 0) return;
    var p = L.pts[i].p;
    T.tip.hide();
    if (X.panel) X.panel.openPair(p[0], p[1], L.yrs[L.id][1]);
  };
  T.onLang(function () { if (L.on && L.data) { controls(); build(); } });
})();
