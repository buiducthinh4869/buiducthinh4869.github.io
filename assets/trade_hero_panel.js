/* Trade atlas hero, part 6 of 6: Explore (step 6 of the hero figure, data-ta="sky" so section 11's product links
   still land here; a product picked there opens this step). The left column holds the product picker, the range of
   years, the ten largest shares plus the chosen countries (bars slide when the year changes, colour = SPP percentile;
   export-weighted over products for all goods) and the share of China, the chosen countries and the rest over the
   range with the four shocks marked. One-product mode reads the site's fl/, p/ and pi/ files and colours countries by
   share in one light tone. The year, the countries and Exports | Imports come from the page bar (trade_bar.js).
   Also here: hover and tap on the globe for every step. Hover never hides a flow: over a flow or a country with data
   for the year shown, a tooltip with numbers; elsewhere nothing. A click on a country brings its flows forward. */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  T.add({
    ex_all: "All goods", ex_find: "Find a product: HS code or name", ex_prod: "Product:",
    ex_rank: "Largest shares of world exports, {y}", ex_irank: "Largest shares of world imports, {y}",
    ex_line: "Share of world exports", ex_iline: "Share of world imports", ex_rest: "All others", ex_log: "log scale",
    ex_marks: "1 Section 301 · 2 COVID-19 · 3 Russia · 4 Chips", ex_bar: "Bar colour: SPP percentile ({w})", ex_barw: "export-weighted over products",
    ex_bari: "Bar colour: grey; SPP describes sellers, not buyers",
    ex_sum: "In {y}, {c} had the largest share of world exports ({s}).",
    ex_sumk: "In {y}, {c} sold {s} of world exports of {p}.",
    ex_isum: "In {y}, {c} had the largest share of world imports ({s}).",
    ex_isumk: "In {y}, {c} bought {s} of world imports of {p}.",
    ex_rk: " {n} ranked {r} with {v}.", ex_novn: " {n} was not among the countries listed.",
    ex_from: "Years", ex_to: "to", ex_fromh: "First year of the range", ex_toh: "Last year of the range",
    ex_noflow: "None of {c}'s sales of this product is among its largest flows; the globe shows the product's largest flows.",
    ex_clk: "Click to bring its flows forward.", ex_tap: "Tap again elsewhere to close."
  }, {
    ex_all: "Tất cả hàng hóa", ex_find: "Tìm sản phẩm: mã HS hoặc tên", ex_prod: "Sản phẩm:",
    ex_rank: "Thị phần xuất khẩu thế giới lớn nhất, {y}", ex_irank: "Thị phần nhập khẩu thế giới lớn nhất, {y}",
    ex_line: "Thị phần xuất khẩu thế giới", ex_iline: "Thị phần nhập khẩu thế giới", ex_rest: "Các nước khác", ex_log: "thang log",
    ex_marks: "1 Section 301 · 2 COVID-19 · 3 Nga · 4 Chip", ex_bar: "Màu thanh: phân vị SPP ({w})", ex_barw: "bình quân theo giá trị xuất khẩu các sản phẩm",
    ex_bari: "Màu thanh: xám; SPP mô tả người bán, không mô tả người mua",
    ex_sum: "Năm {y}, {c} có thị phần xuất khẩu thế giới lớn nhất ({s}).",
    ex_sumk: "Năm {y}, {c} chiếm {s} xuất khẩu {p} của thế giới.",
    ex_isum: "Năm {y}, {c} có thị phần nhập khẩu thế giới lớn nhất ({s}).",
    ex_isumk: "Năm {y}, {c} mua {s} nhập khẩu {p} của thế giới.",
    ex_rk: " {n} đứng thứ {r} với {v}.", ex_novn: " {n} không có trong danh sách các nước.",
    ex_from: "Khoảng năm", ex_to: "đến", ex_fromh: "Năm đầu của khoảng", ex_toh: "Năm cuối của khoảng",
    ex_noflow: "Không dòng hàng nào của {c} ở sản phẩm này nằm trong các luồng lớn nhất; quả cầu cho thấy các luồng lớn nhất của sản phẩm.",
    ex_clk: "Bấm để làm nổi các luồng của nước này.", ex_tap: "Chạm vào chỗ khác để đóng."
  });
  var fig = X.fig || document.querySelector(".th-fig");
  if (!fig) return;
  var side = fig.querySelector(".th-side"), sumEl = fig.querySelector(".th-sum"), prodEl = fig.querySelector(".th-prod"), rangeEl = fig.querySelector(".th-range");
  var Pn = { k: null, on: false, built: false, tb: null, y: X.Y1, a: X.Y0, b: X.Y1, G: null };
  X.panel = Pn;
  X.gOf = function (k) {
    var c = +String(k).slice(0, 2);
    return c <= 24 ? 0 : c <= 40 ? 1 : c <= 43 ? 2 : c <= 49 ? 6 : c <= 67 ? 2 : c <= 83 ? 3 : c <= 85 ? 4 : c <= 89 ? 5 : 6;
  };
  X.nice = function (v) {
    var e = Math.pow(10, Math.floor(Math.log10(v))), c = [1, 1.5, 2, 2.5, 3, 4, 5, 10].map(function (m) { return m * e; });
    return c.reduce(function (a, b) { return Math.abs(Math.log(b / v)) < Math.abs(Math.log(a / v)) ? b : a; });
  };
  function imp() { return T.st.tm === "imp"; }
  function act() { return T.st.c || "VNM"; }                 // the active country of the page bar (Vietnam by default)
  function chosen() { return (T.st.cs && T.st.cs.length ? T.st.cs : ["VNM"]).slice(); }
  X.act = act;

  // ---------------------------------------------------------------- one product on the globe
  var unitK = {};
  X.showK = function (G, spec) {
    var k = spec.k, y = spec.y, h4 = k.slice(0, 4);
    return Promise.all([T.load("fl/" + h4), T.loadK(k), imp() ? T.loadKI(k) : null, X.moreRoutes()]).then(function (a) {
      if (!X.scene || X.scene.k !== k || X.scene.y !== y) return;
      var fl = a[0][k] || {}, g = X.gOf(k);
      if (!unitK[k]) {
        var mx = 0; Object.keys(fl).forEach(function (yy) { mx = Math.max(mx, d3.sum(fl[yy], function (r) { return r[2]; })); });
        unitK[k] = X.nice(Math.max(mx / 1e3, 0.01) / 1500);
      }
      var u = X.unit(unitK[k]);
      var items = (fl[y] || []).map(function (r) { return { key: r[0] + "-" + r[1] + "|k" + k, e: r[0], i: r[1], g: g, v: r[2] / 1e3, route: X.route(r[0], r[1]), role: 0 }; });
      G.setItems(items, u, spec.ms); G.setArcs([]);
      var rows = imp() ? ((a[2] && a[2].y[y]) || []).map(T.irow) : ((a[1] && a[1].y[y]) || []).map(T.row), sh = {};
      rows.forEach(function (r) { sh[r.i] = r.s; });
      G.setShare(sh);
      var top = rows.slice().sort(function (p, q) { return q.s - p.s; }).filter(function (r) { return r.i !== act(); }).slice(0, 3);
      var vn = rows.filter(function (r) { return r.i === act(); });
      G.setLabels(top.concat(vn).map(function (r) { return { iso: r.i, h: T.cname(r.i), s: T.pct(r.s, 1) }; }));
      X.setKey([["dot", X.GCOL[g], X.gname(g)]].concat(G.land() === "exp" ? [] : [["grad", [X.LAND, X.SHARE], [], T.t(imp() ? "ex_iline" : "ex_line")]]).concat([["p", T.t("h_unitk", { u: X.m(u) }), 1]]));
      X.flK = fl;
    }).catch(function (e) { T.warn(e); });
  };

  // ---------------------------------------------------------------- panel: data for year y
  function rowsFor(y) {
    var yi = y - X.Y0;
    if (!Pn.k) {
      var src = imp() ? T.C.M : T.C.X, w = X.CT.world[yi] * 1e3;
      return Promise.resolve(Object.keys(src).filter(function (c) { return T.cix[c] != null && src[c][yi] > 0; }).map(function (c) {
        return { i: c, s: src[c][yi] / w, x: src[c][yi], pct: imp() ? null : (X.CT.spp[c] || [])[yi] };
      }));
    }
    return (imp() ? T.loadKI(Pn.k) : T.loadK(Pn.k)).then(function (f) {
      return ((f && f.y[y]) || []).map(imp() ? T.irow : T.row).map(function (r) { return { i: r.i, s: r.s, x: r.x, pct: imp() ? null : r.pct }; });
    });
  }
  function seriesFor() {
    var cs = ["CHN"].concat(chosen().filter(function (c) { return c !== "CHN"; })), out = { rest: [], cs: cs };
    cs.forEach(function (c) { out[c] = []; });
    return Promise.all(d3.range(Pn.a, Pn.b + 1).map(function (y) { return rowsFor(y).then(function (rs) { return [y, rs]; }); })).then(function (all) {
      all.forEach(function (q) {
        var sum = 0;
        cs.forEach(function (c) { var r = q[1].find(function (z) { return z.i === c; }), v = r ? r.s : null; out[c].push([q[0], v]); sum += v || 0; });
        out.rest.push([q[0], 1 - sum]);
      });
      return out;
    });
  }
  var rankBox, rankH, lineH, lineSvg, noteEl, barNote;
  function build() {
    if (Pn.built) return; Pn.built = true;
    side.textContent = "";
    rankH = T.el("h4", "th-sh"); rankBox = T.el("div", "th-rank"); barNote = T.el("p", "th-note");
    lineH = T.el("h4", "th-sh"); lineSvg = d3.select(side).append("svg").attr("class", "ta-svg th-line").node();
    side.insertBefore(barNote, lineSvg); side.insertBefore(rankBox, barNote); side.insertBefore(rankH, rankBox); side.insertBefore(lineH, lineSvg);
    noteEl = T.el("p", "th-note"); side.appendChild(noteEl);
    // product picker: All goods | search
    prodEl.textContent = "";
    var all = T.el("button", "se-btn th-allb"); all.type = "button"; prodEl.appendChild(all);
    var srch = T.search(prodEl, { ph: function () { return T.t("ex_find"); }, find: function (q) { return T.findK(q, 10); },
      label: function (k) { return k + " · " + T.pshort(k, 70); },
      pick: function (k) { if (k === T.st.k) { Pn.k = k; T.hs.set("k", k); refresh(true); } else T.setProduct(k); } });   // the page product again after All goods
    var cur = T.el("span", "th-cur"); prodEl.appendChild(cur);
    all.addEventListener("click", function () { Pn.k = null; T.hs.set("k", null); refresh(true); });
    function lab() { all.textContent = T.t("ex_all"); all.setAttribute("aria-pressed", String(!Pn.k)); cur.textContent = Pn.k ? Pn.k + " · " + T.pshort(Pn.k, 60) : ""; if (srch._relabel) srch._relabel(); }
    Pn.lab = lab; lab();
    T.onLang(function () { lab(); refresh(true); });
    T.on("k", function (k) { Pn.k = k; refresh(true); });
    T.on("tm", function () { refresh(true); });
    T.on("cs", function () { refresh(true); }); T.on("c", function () { refresh(true); });
    Pn.tb = T.timebar(fig, { id: "sky", min: X.Y0, max: X.Y1, onChange: function (st, why) {
      if (Pn.y === st.y && why !== "range") return;
      Pn.y = st.y; refresh(false);
    } });
    Pn.y = Pn.tb.st.y;
    rangeUI();
  }
  // the figure's own range of years (the page bar has one year only): hash hr=a,b when not 2012 to 2024
  function rangeUI() {
    var h = String(T.hs.get("hr") || "").split(",").map(Number);
    if (h.length === 2 && h[0] >= X.Y0 && h[1] <= X.Y1 && h[0] < h[1]) { Pn.a = h[0]; Pn.b = h[1]; }
    function draw() {
      rangeEl.textContent = "";
      rangeEl.appendChild(T.el("span", null, T.t("ex_from")));
      [["a", "ex_fromh"], ["b", "ex_toh"]].forEach(function (q, n) {
        if (n) rangeEl.appendChild(T.el("span", null, T.t("ex_to")));
        var sel = T.el("select"); sel.setAttribute("aria-label", T.t(q[1]));
        X.YEARS.forEach(function (y) { if (n ? y > Pn.a : y < Pn.b) { var o = T.el("option", null, String(y)); o.value = y; sel.appendChild(o); } });
        sel.value = Pn[q[0]];
        sel.addEventListener("change", function () {
          Pn[q[0]] = +sel.value;
          T.hs.set("hr", Pn.a === X.Y0 && Pn.b === X.Y1 ? null : Pn.a + "," + Pn.b);
          if (X.look) X.look.setRange(Pn.a, Pn.b);
          draw(); refresh(true);
        });
        rangeEl.appendChild(sel);
      });
    }
    draw(); T.onLang(draw);
  }
  function drawRank(rs) {
    var y = Pn.y, W = side.clientWidth || 300, top = rs.slice().sort(function (a, b) { return b.s - a.s; });
    var cs = chosen(), list = top.slice(0, 10), vn = top.findIndex(function (r) { return r.i === act(); });
    top.forEach(function (r) { if (cs.indexOf(r.i) >= 0 && list.indexOf(r) < 0) list.push(r); });
    var mx = d3.max(list, function (r) { return r.s; }) || 1;
    rankH.textContent = T.t(imp() ? "ex_irank" : "ex_rank", { y: y }) + (Pn.k ? " · " + Pn.k : "");
    var RH = 24;
    rankBox.style.height = (list.length * RH) + "px";
    var have = {}; [].forEach.call(rankBox.children, function (e) { have[e.getAttribute("data-i")] = e; });
    list.forEach(function (r, n) {
      var e = have[r.i];
      if (!e) {
        e = T.el("div", "th-rr"); e.setAttribute("data-i", r.i);
        e.appendChild(T.el("span", "th-rn")); var tr = T.el("span", "th-rt"); tr.appendChild(T.el("span", "th-rb")); e.appendChild(tr); e.appendChild(T.el("span", "th-rv"));
        e.style.transform = "translateY(" + (list.length * RH) + "px)"; rankBox.appendChild(e);
        e.addEventListener("pointerenter", function () { if (X.gl) X.gl.hover(r.i); }); e.addEventListener("pointerleave", function () { if (X.gl) X.gl.hover(null); });
      }
      delete have[r.i];
      e.classList.toggle("th-vn", cs.indexOf(r.i) >= 0);
      var rank = top.indexOf(r) + 1;
      e.querySelector(".th-rn").textContent = rank + ". " + T.cname(r.i);
      var b = e.querySelector(".th-rb"); b.style.width = (100 * r.s / mx) + "%"; b.style.background = imp() ? "#8a8f93" : T.sppCol(r.pct);
      e.querySelector(".th-rv").textContent = T.pct(r.s, r.s < 0.01 ? 2 : 1);
      requestAnimationFrame(function () { e.style.transform = "translateY(" + (n * RH) + "px)"; });
    });
    Object.keys(have).forEach(function (i) { have[i].remove(); });
    barNote.textContent = imp() ? T.t("ex_bari") : T.t("ex_bar", { w: Pn.k ? "SPP" : T.t("ex_barw") });
    // summary sentence
    var c0 = top[0], vr = vn >= 0 ? top[vn] : null, p = Pn.k ? T.lc(T.pshort(Pn.k, 60)) : "";
    if (!c0) { sumEl.textContent = ""; return; }
    var t = T.t((imp() ? "ex_isum" : "ex_sum") + (Pn.k ? "k" : ""), { y: y, c: T.cname(c0.i), s: T.pct(c0.s, 1), p: p });
    if (!vr) t += T.t("ex_novn", { n: T.cname(act()) });
    else if (vn > 0) t += T.t("ex_rk", { n: T.cname(act()), r: vn + 1, v: T.pct(vr.s, vr.s < 0.01 ? 2 : 1) });
    sumEl.textContent = t;
  }
  // year ticks at least 40 px apart (a four-digit year is about 28 px wide): first and last year always, an even step from the first
  function yTicks(a, b, w) {
    var n = Math.max(1, Math.floor(w / 40)), st = [1, 2, 4, 5, 10].find(function (k) { return (b - a) / k <= n; }) || 10, v = [a];
    for (var y = a + st; y < b; y += st) if ((y - a) / (b - a) * w >= 40 && (b - y) / (b - a) * w >= 40) v.push(y);
    v.push(b); return v;
  }
  function drawLine(se) {
    var W = Math.max(260, side.clientWidth || 300), H = 190, m = { l: 44, r: 138, t: 22, b: 26 };
    var s = d3.select(lineSvg).attr("width", W).attr("height", H).attr("viewBox", "0 0 " + W + " " + H); s.selectAll("*").remove();
    lineH.textContent = T.t(imp() ? "ex_iline" : "ex_line") + " (" + T.t("ex_log") + ")";
    var vals = se.cs.reduce(function (a, c) { return a.concat(se[c]); }, se.rest.slice()).map(function (q) { return q[1]; }).filter(function (v) { return v > 0; });
    var lo = Math.max(1e-4, (d3.min(vals) || 0.001) * 0.7), x = d3.scaleLinear().domain([Pn.a, Math.max(Pn.b, Pn.a + 1)]).range([m.l, W - m.r]);
    var yv = d3.scaleLog().domain([lo, 1]).range([H - m.b, m.t]).clamp(true);
    s.append("g").attr("class", "th-lax").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues(yTicks(Pn.a, Math.max(Pn.b, Pn.a + 1), W - m.l - m.r)).tickFormat(d3.format("d")));
    s.append("g").attr("class", "th-lax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(yv).ticks(4, function (v) { return T.pct(v, v < 0.01 ? 1 : 0); }));
    [["s301", 1], ["covid", 2], ["rus", 3], ["chip", 4]].forEach(function (q) {
      var t = X.SHOCKY[q[0]]; if (t < Pn.a || t > Pn.b) return;
      s.append("line").attr("class", "th-mark").attr("x1", x(t)).attr("x2", x(t)).attr("y1", m.t - 4).attr("y2", H - m.b);
      s.append("text").attr("class", "th-markl").attr("x", x(t) + (q[1] === 4 ? 3 : -3)).attr("y", m.t - 8).attr("text-anchor", q[1] === 4 ? "start" : "end").text(q[1]);
    });
    var lines = se.cs.map(function (c) { return [c, T.ccol(c), T.cname(c)]; }).concat([["rest", T.MUTED, T.t("ex_rest")]]), labs = [];
    lines.forEach(function (l) {
      var pts = se[l[0]].filter(function (q) { return q[1] > 0; });
      if (!pts.length) return;
      s.append("path").attr("fill", "none").attr("stroke", l[1]).attr("stroke-width", l[0] === act() ? 2.4 : 1.8)
        .attr("d", d3.line().x(function (q) { return x(q[0]); }).y(function (q) { return yv(q[1]); })(pts));
      var last = pts[pts.length - 1]; labs.push({ y: yv(last[1]), t: l[2] + " " + T.pct(last[1], last[1] < 0.01 ? 2 : 1), c: T.ink(l[1]) });
      if (Pn.y >= Pn.a && Pn.y <= Pn.b) s.append("circle").attr("cx", x(Pn.y)).attr("cy", yv((se[l[0]].find(function (q) { return q[0] === Pn.y; }) || [0, lo])[1] || lo)).attr("r", 3).attr("fill", l[1]);
    });
    T.spread(labs, 13, m.t, H - m.b).forEach(function (o) { s.append("text").attr("class", "th-ll").attr("x", W - m.r + 6).attr("y", o.ly + 4).attr("fill", o.c).text(o.t); });
    noteEl.textContent = T.t("ex_marks");
  }
  var rq = 0;
  function refresh(full) {
    if (!Pn.on) return;
    var my = ++rq;
    if (Pn.lab) Pn.lab();
    if (X.gl && X.step === 6) X.show(Pn.k ? { kind: "k", k: Pn.k, y: Pn.y, ms: 500 } : { kind: "all", y: Pn.y, ms: 500 });
    rowsFor(Pn.y).then(function (rs) { if (my === rq) drawRank(rs); }).catch(T.warn);
    seriesFor().then(function (se) { if (my === rq) drawLine(se); }).catch(T.warn);
  }
  Pn.enter = function (G) {
    Pn.G = G; Pn.on = true;
    if (!Pn.k && T.hs.get("k")) Pn.k = T.st.k;
    X.ready.then(function () { build(); refresh(true); });
  };
  Pn.leave = function () { /* the panel stays drawn */ };
  // from a point of the look back: Explore on that product, the exporter's flows brought forward
  Pn.openPair = function (iso, k, y) {
    Pn.k = k; T.hs.set("k", k);
    if (X.go) X.go(6);
    if (Pn.tb) Pn.tb.set({ y: y }, "y");
    Pn.y = y;
    if (!X.gl) return;
    X.show({ kind: "k", k: k, y: Pn.y, ms: 300 }).then(function () {
      X.gl.focus(iso);
      var has = X.flK && (X.flK[Pn.y] || []).some(function (r) { return r[0] === iso; });
      sumEl.textContent = has ? T.t("h_focus", { c: T.cname(iso) }) : T.t("ex_noflow", { c: T.cname(iso) });
    });
  };

  // ---------------------------------------------------------------- hover and tap on the globe
  // rows of a flow's tooltip: always numbers, never a dash; a row without a number is left out
  function flowCard(it) {
    if (it.tip) return Promise.resolve(it.tip);
    var f = X.flowYear, sc = X.scene || {}, y = sc.y || Pn.y, head = { h: T.t("h_flow", { e: T.cname(it.e), i: T.cname(it.i) }) };
    var rows = [[T.t("h_val"), X.m(it.v)]], a = X.step === 6 ? Pn.a : X.Y0;
    if (sc.kind === "k") {
      head.m = Pn.k + " · " + T.pshort(Pn.k, 50);
      var r0 = ((X.flK && X.flK[a]) || []).find(function (r) { return r[0] === it.e && r[1] === it.i; });
      return T.loadKI(Pn.k).then(function (pi) {
        var b = pi && (pi.y[y] || []).map(T.irow).find(function (r) { return r.i === it.i; });
        if (b && b.x > 0) rows.push([T.t("h_shrk", { i: T.cname(it.i) }), T.pct(it.v * 1e3 / b.x, 1)]);
        if (a !== y) rows.push([T.t("h_chg", { a: a }), r0 ? X.sg(it.v / (r0[2] / 1e3) - 1) : T.t("h_new", { a: a })]);
        head.rows = rows; return head;
      });
    }
    head.m = X.gname(it.g);
    var im = f && f.imp[it.i] && f.imp[it.i][it.g];
    if (im > 0 && !(it.a < 1)) rows.push([T.t("h_shr", { i: T.cname(it.i) }), T.pct(it.v / im, 1)]);
    head.rows = rows;
    if (sc.kind !== "all" || a === y) return Promise.resolve(head);
    return X.flows(a).then(function (fa) {
      var r = fa.f.find(function (q) { return q[0] === it.e && q[1] === it.i; }), v0 = r ? r[2 + it.g] : 0;
      rows.push([T.t("h_chg", { a: a }), v0 > 0 ? X.sg(it.v / v0 - 1) : T.t("h_new", { a: a })]);
      return head;
    });
  }
  var tipFor = null;
  function showFlow(it, ev) {
    var e = { clientX: ev.clientX, clientY: ev.clientY }; tipFor = it;
    flowCard(it).then(function (o) {
      if (tipFor !== it) return;
      T.tip.show(e, T.card({ h: o.h, sw: it.col || X.GCOL[it.g], rows: o.rows, m: [o.m] }));
    }).catch(T.warn);
  }
  // a country: a tooltip only when it has exports or imports in the year shown
  function showC(iso, ev) {
    var y = X.scene ? X.scene.y : Pn.y, yi = y - X.Y0, x = T.C.X[iso], mm = T.C.M && T.C.M[iso], rows = [];
    if (x && x[yi] > 0) rows.push([T.t("h_x"), T.usd(x[yi])]);
    if (mm && mm[yi] > 0) rows.push([T.t("h_m"), T.usd(mm[yi])]);
    tipFor = iso;
    if (!rows.length) { T.tip.hide(); return false; }
    T.tip.show(ev, T.card({ h: T.t("h_cty", { c: T.cname(iso), y: y }), rows: rows, m: [T.t(X.touch() ? "ex_tap" : "ex_clk")] }));
    return true;
  }
  X.onPick = function (p, ev) {
    if (!X.gl) return;
    if (p.flow) { X.gl.hover(null); showFlow(p.flow, ev); return; }
    if (p.iso) { X.gl.hover(p.iso); showC(p.iso, ev); return; }
    X.gl.hover(null); tipFor = null; T.tip.hide();
  };
  // click or tap: a country is brought forward (again: all flows back); a flow shows its numbers
  X.onTap = function (p, ev) {
    if (!X.gl) return;
    if (p.iso) {
      X.gl.focus(X.gl.focused() === p.iso ? null : p.iso);
      if (ev.pointerType !== "mouse") { X.gl.hover(p.iso); showC(p.iso, ev); }
      return;
    }
    if (p.flow) { showFlow(p.flow, ev); return; }
    X.gl.hover(null); T.tip.hide();
  };
})();
