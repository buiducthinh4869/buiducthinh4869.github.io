/* Carbon atlas: cover (ridgeline of prices) and Act I: 1 map, 2 income swarm, 3 coverage tide, 4 price-coverage bubbles.
   Marks: tax = solid dot, ETS = ring, both = plum. Text in CP.TX (EN, VI); all numbers from the JSON files. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    cv_take: "Across instruments with at least four priced years, the typical yearly swing in price is {e}% for trading systems and {t}% for taxes.",
    cv_vol: "Yearly swing", cv_first: "First priced year {y}", cv_last: "Price in {y}",
    mp_take: "In {y}, carbon prices covered {c}% of global greenhouse gases: {e}% under trading systems and {t}% under taxes.",
    mp_cnt: "of global greenhouse gases under a carbon price", mp_ecp: "effective price over all CO₂, 2021 US$ a tonne",
    mp_eff: "Effective price, all CO₂", mp_taxp: "from taxes", mp_etsp: "from trading", mp_nodata: "Effective prices are available up to {y}.",
    mp_none: "No instrument in force", mp_planned: "Planned: {n}",
    in_take: "{h} of the {n} instruments with a price in 2026 are in high-income jurisdictions; their median price is US$ {m}, against US$ {u} in upper-middle-income ones.",
    in_row: "{g} · {n} · median US$ {m}", in_x: "Price in 2026, 2021 US$ a tonne (log scale)",
    "High income": "High income", "Upper middle income": "Upper middle income", "Lower middle income": "Lower middle income", "Low income": "Low income",
    td_take: "In 2026, {nt} taxes and {ne} trading systems had a price. Trading systems covered {ce}% of global greenhouse gases, taxes {ct}%. The three largest instruments hold {b}% of all priced emissions.",
    td_y: "% of global greenhouse gases covered",
    gx_take: "In 2026, {n} instruments were priced above the €60 benchmark (US$ {b} in 2021 dollars). They covered {s}% of the emissions under a price.",
    gx_x: "Share of the jurisdiction's emissions covered (%)", gx_y: "Price, 2021 US$ a tonne (log)", gx_cov: "Covers {v}% of the jurisdiction's emissions"
  }, {
    cv_take: "Trong các công cụ có ít nhất bốn năm có giá, mức dao động giá điển hình mỗi năm là {e}% với thị trường carbon và {t}% với thuế.",
    cv_vol: "Dao động mỗi năm", cv_first: "Năm đầu có giá {y}", cv_last: "Giá năm {y}",
    mp_take: "Năm {y}, giá carbon bao phủ {c}% khí nhà kính toàn cầu: {e}% thuộc thị trường carbon và {t}% thuộc thuế.",
    mp_cnt: "khí nhà kính toàn cầu chịu giá carbon", mp_ecp: "giá hiệu dụng trên toàn bộ CO₂, USD năm 2021 mỗi tấn",
    mp_eff: "Giá hiệu dụng, toàn bộ CO₂", mp_taxp: "từ thuế", mp_etsp: "từ thị trường carbon", mp_nodata: "Giá hiệu dụng chỉ có đến năm {y}.",
    mp_none: "Chưa có công cụ nào áp dụng", mp_planned: "Dự kiến: {n}",
    in_take: "{h} trong {n} công cụ có giá năm 2026 thuộc các vùng tài phán thu nhập cao; giá trung vị của chúng là {m} US$, so với {u} US$ ở nhóm thu nhập trung bình cao.",
    in_row: "{g} · {n} · trung vị {m} US$", in_x: "Giá năm 2026, USD năm 2021 mỗi tấn (thang log)",
    "High income": "Thu nhập cao", "Upper middle income": "Thu nhập trung bình cao", "Lower middle income": "Thu nhập trung bình thấp", "Low income": "Thu nhập thấp",
    td_take: "Năm 2026 có {nt} thuế và {ne} thị trường carbon đang có giá. Thị trường carbon bao phủ {ce}% khí nhà kính toàn cầu, thuế {ct}%. Ba công cụ lớn nhất chiếm {b}% toàn bộ phát thải chịu giá.",
    td_y: "% khí nhà kính toàn cầu được bao phủ",
    gx_take: "Năm 2026 có {n} công cụ có giá trên mức tham chiếu 60 euro ({b} US$ theo giá năm 2021). Chúng bao phủ {s}% lượng phát thải chịu giá.",
    gx_x: "Tỷ trọng phát thải của vùng tài phán được bao phủ (%)", gx_y: "Giá, USD năm 2021 mỗi tấn (log)", gx_cov: "Bao phủ {v}% phát thải của vùng tài phán"
  });

  var Y0 = 1990;
  function live(ins) { return (ins.t === "tax" || ins.t === "ets") && !ins.same; }
  function mark(sel, t, r) {   // tax: solid dot; ETS: ring; both: plum
    sel.attr("r", r).attr("fill", t === "ets" ? "#e9f0f3" : C.KEY[t]).attr("stroke", C.KEY[t]).attr("stroke-width", t === "ets" ? Math.max(1.5, r * 0.38) : 0.8);
  }
  C.mark = mark;
  function insCard(ins, yi, extra) {
    var rows = [[C.t(ins.t) + ",", C.t(ins.s)]];
    if (yi != null && ins.p[yi] != null) rows.push([C.vi() ? "Giá:" : "Price:", C.t("usd21", { v: C.price(ins.p[yi]) })]);
    if (yi != null && ins.c && ins.c[yi]) rows.push([C.vi() ? "Độ phủ:" : "Coverage:", C.t("gghg", { v: C.nf(ins.c[yi], 2) })]);
    return C.card({ h: C.iname(ins) + " · " + C.jname(ins), sw: C.KEY[ins.t], rows: rows.concat(extra || []),
      spark: { years: [Y0, Y0 + ins.p.length - 1], series: [{ vals: ins.p, color: C.KEY[ins.t] }] } });
  }

  // ------------------------------------------------------------------ cover: ridgeline
  C.mount("cover", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years;
    var ins = W.ins.filter(function (x) { return live(x) && x.y0; }).sort(function (a, b) { return a.y0 - b.y0 || d3.ascending(a.n, b.n); });
    var step = nar ? 5.2 : 7.5, amp = step * (nar ? 7 : 8), m = { t: amp + 18, r: nar ? 44 : 90, b: 28, l: nar ? 16 : 150 };
    var h = m.t + step * (ins.length - 1) + m.b;
    var x = d3.scaleLinear().domain([Y[0], Y[Y.length - 1]]).range([m.l, w - m.r]);
    var maxP = d3.max(ins, function (d) { return d3.max(d.p); });
    var a = d3.scaleLog().domain([1, 1 + maxP]).range([0, amp]);
    var svg = C.svg(plot, w, h, C.vi() ? "Dãy núi giá carbon" : "Ridgeline of carbon prices");
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b + 4) + ")")
      .call(d3.axisBottom(x).ticks(nar ? 4 : 8).tickFormat(d3.format("d")).tickSizeOuter(0));
    var vmax = d3.max(ins, function (d) { return d.vol || 0; }) || 1, vx = d3.scaleLinear().domain([0, vmax]).range([0, m.r - (nar ? 10 : 20)]);
    var hi = {};
    // label the instruments with the highest price in the last year, per type, and the two largest systems
    ["tax", "ets"].forEach(function (t) {
      ins.filter(function (d) { return d.t === t && d.p[Y.length - 1]; }).sort(function (p, q) { return q.p[Y.length - 1] - p.p[Y.length - 1]; })
        .slice(0, 3).forEach(function (d) { hi[d.id] = 1; });
    });
    hi.ETS_EU = hi.ETS_CN = 1;
    var g = svg.append("g");
    var rows = g.selectAll("g.row").data(ins).join("g").attr("class", "row")
      .attr("transform", function (d, i) { return "translate(0," + (m.t + i * step) + ")"; });
    rows.append("path").attr("d", function (d) {
      var pts = [[x(Math.max(Y[0], d.y0 - 0.7)), 0]];
      d.p.forEach(function (v, i) { if (Y[i] >= d.y0) pts.push([x(Y[i]), -a(1 + (v > 0 ? v : 0))]); });
      return d3.area().x(function (q) { return q[0]; }).y0(0).y1(function (q) { return q[1]; }).curve(d3.curveMonotoneX)(pts);
    }).attr("fill", function (d) { return d.t === "ets" ? "#e8f0f3" : "#f5ede0"; }).attr("fill-opacity", 0.97).attr("stroke", function (d) { return C.KEY[d.t]; }).attr("stroke-width", 1);
    rows.append("line").attr("x1", function (d) { return x(d.y0); }).attr("x2", x(Y[Y.length - 1])).attr("stroke", function (d) { return C.KEY[d.t]; }).attr("stroke-opacity", 0.35);
    rows.filter(function (d) { return d.vol != null; }).append("rect").attr("x", w - m.r + 8).attr("y", -step * 0.8).attr("height", Math.max(2, step * 0.6))
      .attr("width", function (d) { return vx(d.vol); }).attr("fill", function (d) { return C.KEY[d.t]; }).attr("fill-opacity", 0.55);
    var lastY = -99;
    ins.forEach(function (d, i) { if (hi[d.id]) { if (m.t + i * step - lastY < 13) delete hi[d.id]; else lastY = m.t + i * step; } });
    if (!nar) rows.filter(function (d) { return hi[d.id]; }).append("text").attr("x", m.l - 8).attr("y", -1).attr("text-anchor", "end")
      .attr("class", "k").style("font-size", "11px").text(function (d) { return C.iname(d); });
    svg.append("text").attr("x", nar ? w : w - m.r + 8).attr("y", 12).attr("text-anchor", nar ? "end" : "start").style("font-size", "11px").text(C.t("cv_vol"));
    rows.append("rect").attr("x", m.l).attr("y", -step).attr("width", w - m.l).attr("height", step).attr("fill", "transparent")
      .attr("tabindex", 0).attr("aria-label", function (d) { return d.n; });
    rows.on("pointerenter", function () { d3.select(this).select("path").attr("stroke-width", 2.2); })
      .on("pointerleave", function () { d3.select(this).select("path").attr("stroke-width", 1); });
    C.hover(rows, function (d) {
      return insCard(d, Y.length - 1, [[C.t("cv_first", { y: d.y0 }), ""]].concat(d.vol != null ? [[C.t("cv_vol") + ":", C.nf(100 * d.vol, 0) + "%"]] : []));
    });
    var f = C.meta.facts, tk = fig.parentNode.querySelector(".cp-cover-take");
    if (tk) tk.textContent = C.t("cv_take", { e: C.nf(100 * f.vol_ets, 0), t: C.nf(100 * f.vol_tax, 0) });
  });

  // ------------------------------------------------------------------ 1. map
  function rewind(f) {   // safety: a ring that covers more than half the sphere is wound the wrong way for d3-geo
    var g = f.geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
    polys.forEach(function (rings) {
      if (d3.geoArea({ type: "Polygon", coordinates: rings }) > 2 * Math.PI) rings.forEach(function (r) { r.reverse(); });
    });
    return f;
  }
  C.mount("map", ["instruments", "geo", "ecp"], function (fig, W, G, E) {
    var plot = C.plot(fig), w = plot.clientWidth, h = Math.round(w * 0.5), Y = W.years;
    var feats = topojson.feature(G, G.objects.geo).features.map(rewind);
    var countries = feats.filter(function (f) { return f.properties.t === "c"; }), subs = feats.filter(function (f) { return f.properties.t === "s"; });
    var proj = d3.geoEqualEarth().fitSize([w, h], { type: "FeatureCollection", features: countries });
    var path = d3.geoPath(proj);
    var box = C.el("div", "cp-mapbox"); plot.appendChild(box);
    var svg = C.svg(box, w, h, C.vi() ? "Bản đồ giá carbon" : "Map of carbon prices");
    var defs = svg.append("defs");
    defs.append("pattern").attr("id", "cp-hatch").attr("patternUnits", "userSpaceOnUse").attr("width", 4).attr("height", 4)
      .attr("patternTransform", "rotate(45)").append("line").attr("x1", 0).attr("y1", 0).attr("x2", 0).attr("y2", 4).attr("stroke", "#9a968c").attr("stroke-width", 1);
    var gC = svg.append("g"), gS = svg.append("g"), gP = svg.append("g");
    var pc = gC.selectAll("path").data(countries).join("path").attr("d", path).attr("stroke", C.PAPER).attr("stroke-width", 0.5).attr("tabindex", -1);
    var ps = gS.selectAll("path").data(subs).join("path").attr("d", path).attr("stroke", C.PAPER).attr("stroke-width", 0.4);
    var cities = Object.keys(W.cities).map(function (k) { var c = W.cities[k]; return { k: "CITY-" + k, xy: proj([c[0], c[1]]), name: [k, c[2]] }; });
    var pd = gP.selectAll("circle").data(cities).join("circle").attr("cx", function (d) { return d.xy[0]; }).attr("cy", function (d) { return d.xy[1]; })
      .attr("r", Math.max(2.5, w / 260)).attr("stroke", C.PAPER).attr("stroke-width", 0.8);
    var cnt = C.el("div", "cp-counter"), cntN = C.el("strong"), cntL = C.el("span");
    cnt.appendChild(cntN); cnt.appendChild(cntL); box.appendChild(cnt);
    var nod = C.el("div", "cp-nodata"); nod.appendChild(C.el("span", null, C.t("mp_nodata", { y: E.years[E.years.length - 1] }))); nod.hidden = true; box.appendChild(nod);
    C.legend(plot, { planned: true });

    // instruments by map key, in force in a year
    var byKey = {};
    function add(k, ins, a, b) { (byKey[k] = byKey[k] || []).push({ ins: ins, a: a || 0, b: b || 9999 }); }
    W.ins.forEach(function (ins) {
      if (!live(ins)) return;
      if (ins.k === "EU") Object.keys(W.memb.EU).forEach(function (k) { add(k, ins, W.memb.EU[k][0], W.memb.EU[k][1]); });
      else if (ins.k === "RGGI") Object.keys(W.memb.RGGI).forEach(function (k) { add(k.split("#")[0], ins, W.memb.RGGI[k][0], W.memb.RGGI[k][1]); });
      else ins.k.forEach(function (k) { add(k, ins); });
    });
    var planned = {};
    W.ins.forEach(function (ins) { if ((ins.s === "D" || ins.s === "C") && Array.isArray(ins.k)) ins.k.forEach(function (k) { (planned[k] = planned[k] || []).push(ins); }); });
    var st = fig._st || (fig._st = { mode: "wb", y: +fig.querySelector("#cp-map-year").value });
    // a state, province or city also pays its country's national instruments. Canada is left out: the federal
    // backstop applied only in some provinces and years (see the note under the map).
    var PAR = { CN: "CHN", ES: "ESP", JP: "JPN", MX: "MEX", RU: "RUS", US: "USA", "CITY-Shenzhen": "CHN", "CITY-Minneapolis": "USA" };
    function keysOf(k) { var q = PAR[k] || (k.length > 3 && PAR[k.slice(0, 2)]); return q ? [k, q] : [k]; }
    function stateOf(k, y) {
      var yi = y - Y0, on = [];
      keysOf(k).forEach(function (q) { (byKey[q] || []).forEach(function (e) { if (y >= e.a && y <= e.b && e.ins.p[yi] > 0) on.push(e); }); });
      if (!on.length) return null;
      var types = {}, p = 0;
      on.forEach(function (e) { types[e.ins.t] = 1; p = Math.max(p, e.ins.p[yi]); });
      return { t: types.tax && types.ets ? "both" : (types.tax ? "tax" : "ets"), p: p, on: on };
    }
    function ecpOf(k, y) {
      var i = E.years.indexOf(y), c = E.c[k];
      if (i < 0) return { nd: true };
      if (!c) return E.z.indexOf(k) >= 0 ? { p: 0 } : { nd: true };
      var a = c[0][i] || 0, t = c[1][i] || 0, e = c[2][i] || 0;
      return { p: a, t: t > 0 && e > 0 ? "both" : (t > 0 ? "tax" : "ets"), tx: t, et: e };
    }
    function fillOf(k) {
      if (st.mode === "ecp") { var q = ecpOf(k, st.y); return q.nd ? "#f1efe9" : C.fill(q.t || "tax", q.p); }
      var s = stateOf(k, st.y);
      if (s) return C.fill(s.t, s.p);
      return st.y === Y[Y.length - 1] && planned[k] ? "url(#cp-hatch)" : null;
    }
    function draw(anim) {
      var t = anim ? d3.transition().duration(C.dur(350)) : null;
      function ap(sel) { return t ? sel.transition(t) : sel; }
      ap(pc).attr("fill", function (d) { return fillOf(d.properties.k) || C.NONE; });
      ap(ps).attr("fill", function (d) { return st.mode === "ecp" ? "none" : (fillOf(d.properties.k) || "none"); })
        .attr("stroke-opacity", st.mode === "ecp" ? 0 : 1);
      pd.attr("fill", function (d) { var f = st.mode === "ecp" ? null : fillOf(d.k); return f || "none"; })
        .attr("stroke", function (d) { return st.mode === "ecp" || !fillOf(d.k) ? "none" : C.PAPER; });
      var nd = st.mode === "ecp" && E.years.indexOf(st.y) < 0;
      nod.hidden = !nd;
      cntN.textContent = st.y + " · " + C.pct(W.cov_total[st.y], 1);
      cntL.textContent = C.t("mp_cnt");
      C.take(fig, C.t("mp_take", { y: st.y, c: C.nf(W.cov_total[st.y], 1), e: C.nf(W.cov_type[st.y][1], 1), t: C.nf(W.cov_type[st.y][0], 1) }));
    }
    function card(k, name) {
      if (st.mode === "ecp") {
        var q = ecpOf(k, st.y);
        if (q.nd) return C.card({ h: name, m: [C.t("mp_nodata", { y: E.years[E.years.length - 1] })] });
        var c = E.c[k];
        return C.card({ h: name, sw: q.p > 0 ? C.KEY[q.t] : null, rows: [[C.t("mp_eff") + ":", C.t("usd21", { v: C.price(q.p) })],
          [C.t("mp_taxp") + ":", C.price(q.tx || 0)], [C.t("mp_etsp") + ":", C.price(q.et || 0)]],
          spark: c ? { years: [E.years[0], E.years[E.years.length - 1]], series: [{ vals: c[0], color: C.INK }] } : null });
      }
      var s = stateOf(k, st.y), all = [].concat.apply([], keysOf(k).map(function (q) { return byKey[q] || []; }));
      var rows = (s ? s.on : []).map(function (e) { return [C.iname(e.ins) + ":", C.price(e.ins.p[st.y - Y0]) + " US$" + (e.ins.c && e.ins.c[st.y - Y0] ? " · " + C.nf(e.ins.c[st.y - Y0], 2) + "% GHG" : "")]; });
      var m = s ? [] : [C.t("mp_none")];
      if (planned[k] && st.y === Y[Y.length - 1]) m.push(C.t("mp_planned", { n: planned[k].map(function (i) { return C.iname(i) + " (" + C.t(i.s) + ")"; }).join(", ") }));
      var uniq = []; all.forEach(function (e) { if (uniq.indexOf(e.ins) < 0) uniq.push(e.ins); });
      return C.card({ h: name + " · " + st.y, sw: s ? C.KEY[s.t] : null, rows: rows, m: m,
        spark: uniq.length ? { years: [Y[0], Y[Y.length - 1]], series: uniq.map(function (i) { return { vals: i.p, color: C.KEY[i.t] }; }) } : null });
    }
    var subName = {};
    W.ins.forEach(function (i) { if (Array.isArray(i.k) && i.k[0] && i.k[0].length > 3) subName[i.k[0]] = i; });
    C.hover(pc, function (d) { return card(d.properties.k, C.name(d.properties.k)); });
    C.hover(ps, function (d) { var i = subName[d.properties.k]; return card(d.properties.k, i ? C.jname(i) : d.properties.k); });
    C.hover(pd, function (d) { return card(d.k, d.name[C.vi() ? 1 : 0]); });
    pc.on("click", function (ev, d) { if (C.meta.names[d.properties.k]) C.setCountry(d.properties.k, true); });
    draw(false);

    // controls (bound once per figure)
    if (!fig._bound) {
      fig._bound = true;
      var yr = fig.querySelector("#cp-map-year"), play = fig.querySelector("#cp-map-play"), timer = null;
      yr.addEventListener("input", function () { st.y = +yr.value; fig._draw(true); });
      fig.querySelectorAll("#cp-map-mode button").forEach(function (b) {
        b.addEventListener("click", function () {
          st.mode = b.getAttribute("data-mode");
          var el = E.years[E.years.length - 1];
          if (st.mode === "ecp" && st.y > el) { st.y = el; yr.value = el; }
          fig.querySelectorAll("#cp-map-mode button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
          fig._draw(true);
        });
      });
      function stop() { clearInterval(timer); timer = null; play.querySelector("[data-l=en]").textContent = "Play"; play.querySelector("[data-l=vi]").textContent = "Chạy"; }
      play.addEventListener("click", function () {
        if (timer) { stop(); return; }
        if (+yr.value >= +yr.max) yr.value = yr.min;
        play.querySelector("[data-l=en]").textContent = "Pause"; play.querySelector("[data-l=vi]").textContent = "Dừng";
        timer = setInterval(function () {
          if (+yr.value >= +yr.max) { stop(); return; }
          yr.value = +yr.value + 1; st.y = +yr.value; fig._draw(true);
        }, 650);
      });
    }
    fig._draw = draw;
  });

  // ------------------------------------------------------------------ 2. income swarm
  C.mount("income", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), yi = W.years.length - 1;
    var ins = W.ins.filter(function (d) { return live(d) && d.p[yi] > 0 && d.inc; });
    var groups = ["High income", "Upper middle income", "Lower middle income", "Low income"].filter(function (g) { return ins.some(function (d) { return d.inc === g; }); });
    var rowH = nar ? 120 : 130, m = { t: 26, r: 14, b: 40, l: 10 }, h = m.t + rowH * groups.length + m.b;
    var x = d3.scaleLog().domain([d3.min(ins, function (d) { return d.p[yi]; }) * 0.8, d3.max(ins, function (d) { return d.p[yi]; }) * 1.15]).range([m.l, w - m.r]);
    var rr = d3.scaleSqrt().domain([0, d3.max(ins, function (d) { return d.c[yi] || 0; })]).range([nar ? 2.6 : 3.2, nar ? 11 : 16]);
    var svg = C.svg(plot, w, h, C.vi() ? "Giá theo nhóm thu nhập" : "Prices by income group");
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")")
      .call(d3.axisBottom(x).tickValues((nar ? [0.1, 1, 10, 100] : [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200]).filter(function (v) { return v >= x.domain()[0] && v <= x.domain()[1]; }))
      .tickFormat(function (v) { return C.nf(v, v < 1 ? 1 : 0); }).tickSizeOuter(0));
    svg.append("text").attr("x", w - m.r).attr("y", h - 6).attr("text-anchor", "end").text(C.t("in_x"));
    var nodes = ins.map(function (d) { return { d: d, x: x(d.p[yi]), y: m.t + rowH * (groups.indexOf(d.inc) + 0.55), r: rr(d.c[yi] || 0), gy: m.t + rowH * (groups.indexOf(d.inc) + 0.55) }; });
    var sim = d3.forceSimulation(nodes).force("x", d3.forceX(function (n) { return x(n.d.p[yi]); }).strength(0.9))
      .force("y", d3.forceY(function (n) { return n.gy; }).strength(0.08)).force("c", d3.forceCollide(function (n) { return n.r + 1; })).stop();
    for (var i = 0; i < 220; i++) sim.tick();
    groups.forEach(function (g, k) {
      var s = ins.filter(function (d) { return d.inc === g; });
      svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", m.t + rowH * k).attr("y2", m.t + rowH * k).attr("stroke", C.RULE);
      svg.append("text").attr("x", m.l).attr("y", m.t + rowH * k + 15).attr("class", "k")
        .text(C.t("in_row", { g: C.t(g), n: s.length, m: C.price(d3.median(s, function (d) { return d.p[yi]; })) }));
    });
    var dots = svg.append("g").selectAll("circle").data(nodes).join("circle").attr("cx", function (n) { return n.x; }).attr("cy", function (n) { return n.y; })
      .attr("tabindex", 0).attr("aria-label", function (n) { return n.d.n; });
    dots.each(function (n) { mark(d3.select(this), n.d.t, n.r); });
    C.hover(dots, function (n) { return insCard(n.d, yi); });
    var lg = C.el("div", "cp-legend");
    ["tax", "ets"].forEach(function (t) {
      var s = C.el("span", "cp-lg-row"), sv = d3.select(s).append("svg").attr("width", 14).attr("height", 14);
      mark(sv.append("circle").attr("cx", 7).attr("cy", 7), t, 5);
      s.appendChild(C.el("span", "cp-lg-name", C.t(t))); lg.appendChild(s);
    });
    lg.appendChild(C.el("span", "cp-lg-row", C.vi() ? "Chấm lớn hơn: bao phủ nhiều phát thải toàn cầu hơn" : "Larger: more of global emissions"));
    plot.appendChild(lg);
    var f = C.meta.facts, hi = f.inc["High income"] || [0, 0], um = f.inc["Upper middle income"] || [0, 0];
    C.take(fig, C.t("in_take", { h: hi[0], n: f.n_priced, m: C.price(hi[1]), u: C.price(um[1]) }));
  });

  // ------------------------------------------------------------------ 3. coverage tide
  C.mount("tide", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years;
    var ins = W.ins.filter(function (d) { return live(d) && d.c && d.c.some(function (v) { return v > 0; }); });
    ins.sort(function (a, b) { return (a.t === b.t ? 0 : a.t === "tax" ? -1 : 1) || (a.y0 || 9999) - (b.y0 || 9999); });
    var rows = Y.map(function (y, i) { var o = { y: y }; ins.forEach(function (d) { o[d.id] = d.c[i] || 0; }); return o; });
    var stack = d3.stack().keys(ins.map(function (d) { return d.id; }))(rows);
    var h = nar ? 300 : 380, m = { t: 14, r: nar ? 8 : 150, b: 28, l: 34 };
    var x = d3.scaleLinear().domain([Y[0], Y[Y.length - 1]]).range([m.l, w - m.r]);
    var y = d3.scaleLinear().domain([0, Math.max(5, d3.max(Y, function (yy) { return W.cov_total[yy]; }) * 1.08)]).range([h - m.b, m.t]).nice();
    var svg = C.svg(plot, w, h, C.vi() ? "Độ phủ theo năm" : "Coverage by year");
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 8).tickFormat(d3.format("d")).tickSizeOuter(0));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v + "%"; }));
    var area = d3.area().x(function (d) { return x(d.data.y); }).y0(function (d) { return y(d[0]); }).y1(function (d) { return y(d[1]); });
    var byId = {}; ins.forEach(function (d) { byId[d.id] = d; });
    var lay = svg.append("g").selectAll("path").data(stack).join("path").attr("d", area)
      .attr("fill", function (s, i) { var t = byId[s.key].t; return C.RAMP[t][2 + (i % 2)]; }).attr("stroke", C.PAPER).attr("stroke-width", 0.3);
    lay.on("pointermove", function (ev, s) {
      var yy = Math.round(x.invert(d3.pointer(ev, svg.node())[0])), i = Math.max(0, Math.min(Y.length - 1, yy - Y[0]));
      C.tip.show(ev, insCard(byId[s.key], i));
    }).on("pointerleave", C.tip.hide);
    // labels of the largest single jumps (from the data)
    var labs = W.jumps.slice(0, nar ? 3 : 5).map(function (j) {
      var s = stack.find(function (q) { return q.key === j[0]; }), i = j[1] - Y[0];
      if (!s) return null;
      // on wide screens the label sits beside the layer at the right edge (no line across other layers),
      // unless the layer has ended by then
      var e = s[Y.length - 1], endOk = !nar && e && e[1] - e[0] > 0.0004;
      return { id: j[0], yr: j[1], px: endOk ? x(Y[Y.length - 1]) : x(j[1]), py: y(endOk ? (e[0] + e[1]) / 2 : (s[i][0] + s[i][1]) / 2), ins: byId[j[0]] };
    }).filter(Boolean).sort(function (a, b) { return a.py - b.py; });
    var last = -99;
    labs.forEach(function (l) { l.ly = Math.max(l.py, last + 15); last = l.ly; });
    var gl = svg.append("g");
    labs.forEach(function (l) {
      var lx = nar ? Math.max(m.l + 4, l.px - 120) : w - m.r + 8;
      if (nar) { l.ly = Math.min(l.ly, h - m.b - 4); }
      gl.append("line").attr("x1", l.px).attr("y1", l.py).attr("x2", nar ? l.px - 4 : lx - 3).attr("y2", nar ? l.py : l.ly).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
      gl.append("text").attr("x", nar ? l.px - 6 : lx).attr("y", (nar ? l.py : l.ly) + 4).attr("text-anchor", nar ? "end" : "start")
        .attr("class", "k halo").style("font-size", "11px").text(C.iname(l.ins) + ", " + l.yr);
    });
    svg.append("text").attr("x", m.l + 4).attr("y", m.t + 10).text(C.t("td_y"));
    var f = C.meta.facts;
    C.take(fig, C.t("td_take", { nt: f.n_tax_priced, ne: f.n_ets_priced, ce: C.nf(f.cov_ets, 1), ct: C.nf(f.cov_tax, 1), b: C.nf(f.big3_share, 0) }));
  });

  // ------------------------------------------------------------------ 4. price-coverage bubbles
  C.mount("galaxy", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years, ECPL = 2022;
    var yrs = []; for (var yy = Y[0]; yy <= ECPL; yy++) yrs.push(yy); yrs.push(Y[Y.length - 1]);
    var ins = W.ins.filter(live);
    function pts(y) {
      var i = y - Y[0], last = y === Y[Y.length - 1];
      return ins.map(function (d) {
        var p = d.p[i], cx = last ? d.cj : (d.cx ? d.cx[i] : null);
        return p > 0 && cx > 0 ? { d: d, p: p, x: Math.min(cx, 100), s: d.c[i] || 0 } : null;
      }).filter(Boolean);
    }
    var h = nar ? 320 : 420, m = { t: 12, r: 16, b: 40, l: 44 };
    var x = d3.scaleLinear().domain([0, 100]).range([m.l, w - m.r]);
    var y = d3.scaleLog().domain([0.3, 300]).range([h - m.b, m.t]);
    var smax = d3.max(ins, function (d) { return d3.max(d.c || [0]); }) || 1;
    var rr = d3.scaleSqrt().domain([0, smax]).range([2, nar ? 18 : 26]);
    var svg = C.svg(plot, w, h, C.vi() ? "Giá và độ phủ" : "Price and coverage");
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(5).tickFormat(function (v) { return v + "%"; }));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues([1, 3, 10, 30, 100, 300]).tickFormat(d3.format("d")));
    svg.append("text").attr("x", w - m.r).attr("y", h - 6).attr("text-anchor", "end").text(C.t("gx_x"));
    svg.append("text").attr("x", m.l + 4).attr("y", m.t + 4).text(C.t("gx_y"));
    W.bench.forEach(function (b, k) {
      svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(b)).attr("y2", y(b)).attr("stroke", C.MUTED).attr("stroke-dasharray", "4 3").attr("stroke-opacity", 0.6);
      svg.append("text").attr("x", w - m.r).attr("y", y(b) - 4).attr("text-anchor", "end").attr("class", "halo").style("font-size", "11px").text("€" + [30, 60, 120][k]);
    });
    var yearLab = svg.append("text").attr("x", m.l + 8).attr("y", h - m.b - 10).attr("class", "k").style("font-size", nar ? "26px" : "38px").style("font-family", "var(--serif)").attr("fill-opacity", 0.25);
    var g = svg.append("g");
    var sl = fig.querySelector("#cp-gal-year"), out = fig.querySelector("#cp-gal-out");
    sl.max = yrs.length - 1;
    if (!fig._yi && fig._yi !== 0) fig._yi = yrs.length - 1;
    function draw(anim) {
      var yv = yrs[fig._yi], data = pts(yv);
      sl.value = fig._yi; out.textContent = yv; yearLab.text(yv);
      var sel = g.selectAll("circle").data(data.sort(function (a, b) { return b.s - a.s; }), function (q) { return q.d.id; });
      sel.exit().remove();
      var en = sel.enter().append("circle").attr("tabindex", 0).attr("cx", function (q) { return x(q.x); }).attr("cy", function (q) { return y(q.p); });
      var all = en.merge(sel);
      all.each(function (q) { mark(d3.select(this), q.d.t, rr(q.s)); d3.select(this).attr("fill-opacity", q.d.t === "ets" ? 0.55 : 0.75); });
      (anim ? all.transition().duration(C.dur(450)) : all).attr("cx", function (q) { return x(q.x); }).attr("cy", function (q) { return y(Math.max(0.3, q.p)); });
      C.hover(all, function (q) { return insCard(q.d, yv - Y[0], [[C.t("gx_cov", { v: C.nf(q.x, 0) }), ""]]); });
    }
    draw(false);
    if (!fig._bound) {
      fig._bound = true;
      var play = fig.querySelector("#cp-gal-play"), timer = null;
      sl.addEventListener("input", function () { fig._yi = +sl.value; fig._draw(true); });
      function stop() { clearInterval(timer); timer = null; play.querySelector("[data-l=en]").textContent = "Play"; play.querySelector("[data-l=vi]").textContent = "Chạy"; }
      play.addEventListener("click", function () {
        if (timer) { stop(); return; }
        if (fig._yi >= yrs.length - 1) fig._yi = 0;
        play.querySelector("[data-l=en]").textContent = "Pause"; play.querySelector("[data-l=vi]").textContent = "Dừng";
        timer = setInterval(function () { if (fig._yi >= yrs.length - 1) { stop(); return; } fig._yi++; fig._draw(true); }, 600);
      });
    }
    fig._draw = draw;
    var lg = C.el("div", "cp-legend");
    ["tax", "ets"].forEach(function (t) {
      var s = C.el("span", "cp-lg-row"), sv = d3.select(s).append("svg").attr("width", 14).attr("height", 14);
      mark(sv.append("circle").attr("cx", 7).attr("cy", 7), t, 5);
      s.appendChild(C.el("span", "cp-lg-name", C.t(t))); lg.appendChild(s);
    });
    lg.appendChild(C.el("span", "cp-lg-row", C.vi() ? "Kích thước: phát thải được bao phủ" : "Size: emissions covered"));
    plot.appendChild(lg);
    var f = C.meta.facts;
    C.take(fig, C.t("gx_take", { n: f.n_above60, b: C.nf(f.b60, 0), s: C.nf(f.share_cov_above60, 1) }));
  });
})();
