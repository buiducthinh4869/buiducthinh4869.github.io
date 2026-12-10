/* Carbon atlas, Act I (version 1.2): 1 map (listed or effective price, time bar), 2 income swarm (time bar),
   3 coverage tide (time bar over a range), 4 coverage by price band (stacked areas, time bar).
   Marks: tax = solid dot, ETS = ring, both = plum. Text in CP.TX (EN, VI); all numbers from the JSON files. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    mp_title: "In {y}, {c}% of global greenhouse gases had a carbon price",
    mp_titlee: "In {y}, the effective price over all CO₂ was above US$ {v} a tonne in {n} countries",
    mp_take: "In {y}, carbon prices covered {c}% of global greenhouse gases: {e}% under trading systems and {t}% under taxes.",
    mp_cnt: "of global greenhouse gases had a carbon price in {y}",
    mp_eff: "Effective price, all CO₂", mp_taxp: "from taxes", mp_etsp: "from trading", mp_ecpnote: "Effective prices run to {y}.",
    mp_none: "No instrument in force", mp_planned: "Planned: {n}", mp_nd: "No data", mp_zero: "Zero",
    mp_unit: "Listed price, US$ a tonne (2021 dollars)", mp_unite: "Effective price over all CO₂, US$ a tonne (2021)",
    mp_plan: "Instrument under development or consideration (2026)", mp_ecp_t: "Effective price from taxes", mp_ecp_e: "from trading", mp_ecp_b: "from both",
    in_title: "In {y}, the median price was US$ {h} in high-income jurisdictions and US$ {u} in upper-middle-income ones",
    in_title1: "In {y}, {n} instruments had a price; {h} of them were in high-income jurisdictions",
    in_take: "In {y}, {h} of the {n} instruments with a price are in high-income jurisdictions; their median price is US$ {m}, against US$ {u} in upper-middle-income ones.",
    in_med: "median US$ {m}", in_x: "Price, US$ a tonne (2021 dollars, log scale)", in_size: "Larger dot: more of global emissions covered",
    in_medk: "Median of the row", in_n: "{g} · {n}",
    "High income": "High income", "Upper middle income": "Upper middle income", "Lower middle income": "Lower middle income", "Low income": "Low income",
    td_title: "In {y}, carbon prices covered {c}% of global greenhouse gases; trading systems held {s}% of that",
    td_take: "In {y}, {nt} taxes and {ne} trading systems had a price. Trading systems covered {ce}% of global greenhouse gases, taxes {ct}%. The three largest instruments hold {b}% of all priced emissions.",
    td_y: "Share of global greenhouse gases covered (%)", td_tot: "All: {v}%",
    bd_title: "Coverage rose from {c0}% of global emissions in {y0} to {c1}% in {y}; {s}% of the covered emissions with a price paid under US$ 30 a tonne",
    bd_titled: "Coverage fell from {c0}% of global emissions in {y0} to {c1}% in {y}; {s}% of the covered emissions with a price paid under US$ 30 a tonne",
    bd_title1: "In {y}, {c1}% of global emissions had a carbon price; {s}% of the covered emissions with a price paid under US$ 30 a tonne",
    bd_y: "Share of global greenhouse gases covered (%)", bd_b0: "Under US$ 10", bd_b1: "US$ 10–30", bd_b2: "US$ 30–60", bd_b3: "US$ 60–100", bd_b4: "US$ 100 or more",
    bd_b5: "No price reported", bd_bench: "At or above €60 (US$ {b}): {v}%", bd_benchk: "At or above €60 (US$ {b}): the part below this mark",
    bd_tot: "All covered: {v}%", bd_unit: "Price band, US$ a tonne (2021 dollars)"
  }, {
    mp_title: "Năm {y}, {c}% khí nhà kính toàn cầu chịu giá carbon",
    mp_titlee: "Năm {y}, giá hiệu dụng trên toàn bộ CO₂ cao hơn {v} US$ mỗi tấn ở {n} nước",
    mp_take: "Năm {y}, giá carbon bao phủ {c}% khí nhà kính toàn cầu: {e}% thuộc thị trường carbon và {t}% thuộc thuế.",
    mp_cnt: "khí nhà kính toàn cầu chịu giá carbon năm {y}",
    mp_eff: "Giá hiệu dụng, toàn bộ CO₂", mp_taxp: "từ thuế", mp_etsp: "từ thị trường carbon", mp_ecpnote: "Giá hiệu dụng có đến {y}.",
    mp_none: "Chưa có công cụ nào áp dụng", mp_planned: "Dự kiến: {n}", mp_nd: "Không có dữ liệu", mp_zero: "Bằng 0",
    mp_unit: "Giá niêm yết, US$ mỗi tấn (USD năm 2021)", mp_unite: "Giá hiệu dụng trên toàn bộ CO₂, US$ mỗi tấn (USD năm 2021)",
    mp_plan: "Công cụ đang xây dựng hoặc cân nhắc (2026)", mp_ecp_t: "Giá hiệu dụng từ thuế", mp_ecp_e: "từ thị trường carbon", mp_ecp_b: "từ cả hai",
    in_title: "Năm {y}, giá trung vị là {h} US$ ở các vùng tài phán thu nhập cao và {u} US$ ở nhóm thu nhập trung bình cao",
    in_title1: "Năm {y} có {n} công cụ có giá; {h} công cụ thuộc vùng tài phán thu nhập cao",
    in_take: "Năm {y}, {h} trong {n} công cụ có giá thuộc các vùng tài phán thu nhập cao; giá trung vị của chúng là {m} US$, so với {u} US$ ở nhóm thu nhập trung bình cao.",
    in_med: "trung vị {m} US$", in_x: "Giá, US$ mỗi tấn (USD năm 2021, thang log)", in_size: "Chấm lớn hơn: phủ nhiều phát thải toàn cầu hơn",
    in_medk: "Trung vị của hàng", in_n: "{g} · {n}",
    "High income": "Thu nhập cao", "Upper middle income": "Thu nhập trung bình cao", "Lower middle income": "Thu nhập trung bình thấp", "Low income": "Thu nhập thấp",
    td_title: "Năm {y}, giá carbon phủ {c}% khí nhà kính toàn cầu; thị trường carbon chiếm {s}% phần đó",
    td_take: "Năm {y} có {nt} thuế và {ne} thị trường carbon đang có giá. Thị trường carbon bao phủ {ce}% khí nhà kính toàn cầu, thuế {ct}%. Ba công cụ lớn nhất chiếm {b}% toàn bộ phát thải chịu giá.",
    td_y: "Tỷ trọng khí nhà kính toàn cầu được bao phủ (%)", td_tot: "Tổng: {v}%",
    bd_title: "Độ phủ tăng từ {c0}% phát thải toàn cầu năm {y0} lên {c1}% năm {y}; {s}% lượng phát thải được phủ có giá trả dưới 30 US$ mỗi tấn",
    bd_titled: "Độ phủ giảm từ {c0}% phát thải toàn cầu năm {y0} xuống {c1}% năm {y}; {s}% lượng phát thải được phủ có giá trả dưới 30 US$ mỗi tấn",
    bd_title1: "Năm {y}, {c1}% phát thải toàn cầu chịu giá carbon; {s}% lượng phát thải được phủ có giá chỉ trả dưới 30 US$ mỗi tấn",
    bd_y: "Tỷ trọng khí nhà kính toàn cầu được bao phủ (%)", bd_b0: "Dưới 10 US$", bd_b1: "10–30 US$", bd_b2: "30–60 US$", bd_b3: "60–100 US$", bd_b4: "Từ 100 US$",
    bd_b5: "Chưa báo cáo giá", bd_bench: "Từ 60 euro ({b} US$): {v}%", bd_benchk: "Từ 60 euro ({b} US$): phần dưới vạch này",
    bd_tot: "Tổng được phủ: {v}%", bd_unit: "Dải giá, US$ mỗi tấn (USD năm 2021)"
  });

  function live(ins) { return (ins.t === "tax" || ins.t === "ets") && !ins.same; }
  var ECPB = [2, 5, 10, 20, 40];   // effective price classes, US$ 2021 a tonne of all CO2
  function ecpFill(t, p) { if (p == null || p <= 0) return C.NONE; var i = 0; while (i < ECPB.length && p >= ECPB[i]) i++; return C.RAMP[t][i]; }

  // ------------------------------------------------------------------ 1. map
  function rewind(f) {   // safety: a ring that covers more than half the sphere is wound the wrong way for d3-geo
    var g = f.geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
    polys.forEach(function (rings) {
      if (d3.geoArea({ type: "Polygon", coordinates: rings }) > 2 * Math.PI) rings.forEach(function (r) { r.reverse(); });
    });
    return f;
  }
  C.mount("map", ["instruments", "geo", "ecp"], function (fig, W, G, E) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), h = Math.round(w * 0.5), Y = W.years, f = C.meta.facts;
    var st = fig._st || (fig._st = { mode: C.hs.get("mm") === "ecp" ? "ecp" : "wb" });
    var keyBox = C.el("div", "cp-key-col"); plot.appendChild(keyBox);
    var feats = topojson.feature(G, G.objects.geo).features.map(rewind);
    var countries = feats.filter(function (q) { return q.properties.t === "c"; }), subs = feats.filter(function (q) { return q.properties.t === "s"; });
    var proj = d3.geoEqualEarth().fitSize([w, h], { type: "FeatureCollection", features: countries });
    var path = d3.geoPath(proj);
    var box = C.el("div", "cp-mapbox"); plot.appendChild(box);
    var svg = C.svg(box, w, h, C.vi() ? "Bản đồ giá carbon" : "Map of carbon prices");
    svg.append("defs").append("pattern").attr("id", "cp-hatch").attr("patternUnits", "userSpaceOnUse").attr("width", 4).attr("height", 4)
      .attr("patternTransform", "rotate(45)").append("line").attr("x1", 0).attr("y1", 0).attr("x2", 0).attr("y2", 4).attr("stroke", "#9a968c").attr("stroke-width", 1);
    var gC = svg.append("g"), gS = svg.append("g"), gP = svg.append("g");
    var pc = gC.selectAll("path").data(countries).join("path").attr("d", path).attr("stroke", C.PAPER).attr("stroke-width", 0.5);
    var ps = gS.selectAll("path").data(subs).join("path").attr("d", path).attr("stroke", C.PAPER).attr("stroke-width", 0.4);
    var cities = Object.keys(W.cities).map(function (k) { var c = W.cities[k]; return { k: "CITY-" + k, xy: proj([c[0], c[1]]), name: [k, c[2]] }; });
    var pd = gP.selectAll("circle").data(cities).join("circle").attr("cx", function (d) { return d.xy[0]; }).attr("cy", function (d) { return d.xy[1]; })
      .attr("r", Math.max(2.5, w / 260)).attr("stroke", C.PAPER).attr("stroke-width", 0.8);
    var cnt = C.el("div", "cp-counter"); box.insertBefore(cnt, box.firstChild);   // the counter sits above the map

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
    // a state, province or city also pays its country's national instruments. Canada is left out: the federal
    // backstop applied only in some provinces and years (see the note under the map).
    var PAR = { CN: "CHN", ES: "ESP", JP: "JPN", MX: "MEX", RU: "RUS", US: "USA", "CITY-Shenzhen": "CHN", "CITY-Minneapolis": "USA" };
    function keysOf(k) { var q = PAR[k] || (k.length > 3 && PAR[k.slice(0, 2)]); return q ? [k, q] : [k]; }
    function stateOf(k, y) {
      var yi = y - Y[0], on = [];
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
    var ND = "#f4f2ec";
    function fillOf(k, y) {
      if (st.mode === "ecp") { var q = ecpOf(k, y); return q.nd ? ND : ecpFill(q.t || "tax", q.p); }
      var s = stateOf(k, y);
      if (s) return C.fill(s.t, s.p);
      return y === Y[Y.length - 1] && planned[k] ? "url(#cp-hatch)" : null;
    }
    function keys() {
      keyBox.textContent = "";
      var types = [[C.t("tax"), C.RAMP.tax], [C.t("ets"), C.RAMP.ets], [C.t("both"), C.RAMP.both]];
      if (st.mode === "ecp") {
        keyBox.appendChild(C.rampKey([[C.t("mp_ecp_t"), C.RAMP.tax], [C.t("mp_ecp_e"), C.RAMP.ets], [C.t("mp_ecp_b"), C.RAMP.both]],
          [""].concat(ECPB.map(String)), C.t("mp_unite")));
        keyBox.appendChild(C.key(null, [{ k: "box", c: C.NONE, t: C.t("mp_zero") }, { k: "box", c: ND, s: "#d9d5cb", t: C.t("mp_nd") }]));
      } else {
        keyBox.appendChild(C.rampKey(types, [""].concat(C.BREAKS.map(String)), C.t("mp_unit")));
        keyBox.appendChild(C.key(null, [{ k: "box", c: C.NONE, t: C.t("none") }, { k: "hatch", t: C.t("mp_plan") }]));
      }
    }
    var hov = null;
    function draw(anim) {
      var y = tb.st.y, t = anim ? d3.transition().duration(C.dur(400)) : null;
      function ap(sel) { return t ? sel.transition(t) : sel; }
      ap(pc).attr("fill", function (d) { return fillOf(d.properties.k, y) || C.NONE; });
      ap(ps).attr("fill", function (d) { return st.mode === "ecp" ? "none" : (fillOf(d.properties.k, y) || "none"); })
        .attr("stroke-opacity", st.mode === "ecp" ? 0 : 1);
      pd.attr("fill", function (d) { var q = st.mode === "ecp" ? null : fillOf(d.k, y); return q || "none"; })
        .attr("stroke", function (d) { return st.mode === "ecp" || !fillOf(d.k, y) ? "none" : C.PAPER; });
      cnt.textContent = "";
      cnt.appendChild(C.el("strong", null, C.pct(W.cov_total[y], 1)));
      cnt.appendChild(C.el("span", null, C.t("mp_cnt", { y: y })));
      if (st.mode === "ecp") {
        var lim = 10, n = Object.keys(E.c).filter(function (k) { var q = ecpOf(k, y); return q.p > lim; }).length;
        C.title(fig, C.t("mp_titlee", { y: y, v: lim, n: n }));
      } else C.title(fig, C.t("mp_title", { y: y, c: C.nf(W.cov_total[y], 1) }));
      C.take(fig, C.t("mp_take", { y: y, c: C.nf(W.cov_total[y], 1), e: C.nf(W.cov_type[y][1], 1), t: C.nf(W.cov_type[y][0], 1) }));
    }
    function card(k, name) {
      var y = tb.st.y;
      if (st.mode === "ecp") {
        var q = ecpOf(k, y);
        if (q.nd) return C.card({ h: name + " · " + y, m: [C.t("mp_nd")] });
        var c = E.c[k];
        return C.card({ h: name + " · " + y, sw: q.p > 0 ? C.KEY[q.t] : null, rows: [[C.t("mp_eff") + ":", C.t("usd21", { v: C.price(q.p) })],
          [C.t("mp_taxp") + ":", C.price(q.tx || 0)], [C.t("mp_etsp") + ":", C.price(q.et || 0)]],
          spark: c ? { years: [E.years[0], E.years[E.years.length - 1]], series: [{ vals: c[0], color: C.INK }] } : null });
      }
      var s = stateOf(k, y), all = [].concat.apply([], keysOf(k).map(function (q) { return byKey[q] || []; }));
      var rows = (s ? s.on : []).map(function (e) { var yi = y - Y[0]; return [C.iname(e.ins) + ":", C.price(e.ins.p[yi]) + " US$" + (e.ins.c && e.ins.c[yi] ? " · " + C.nf(e.ins.c[yi], 2) + "% GHG" : "")]; });
      var m = s ? [] : [C.t("mp_none")];
      if (planned[k] && y === Y[Y.length - 1]) m.push(C.t("mp_planned", { n: planned[k].map(function (i) { return C.iname(i) + " (" + C.t(i.s) + ")"; }).join(", ") }));
      var uniq = []; all.forEach(function (e) { if (uniq.indexOf(e.ins) < 0) uniq.push(e.ins); });
      return C.card({ h: name + " · " + y, sw: s ? C.KEY[s.t] : null, rows: rows, m: m,
        spark: uniq.length ? { years: [Y[0], Y[Y.length - 1]], series: uniq.map(function (i) { return { vals: i.p, color: C.KEY[i.t] }; }) } : null });
    }
    var subName = {};
    W.ins.forEach(function (i) { if (Array.isArray(i.k) && i.k[0] && i.k[0].length > 3) subName[i.k[0]] = i; });
    function lift(sel) {
      sel.on("pointerenter.lift", function () { hov = this; d3.select(this).raise().attr("stroke", C.INK).attr("stroke-width", 1.2); })
        .on("pointerleave.lift", function () { hov = null; d3.select(this).attr("stroke", C.PAPER).attr("stroke-width", 0.5); });
    }
    lift(pc); lift(ps);
    C.hover(pc, function (d) { return card(d.properties.k, C.name(d.properties.k)); });
    C.hover(ps, function (d) { var i = subName[d.properties.k]; return card(d.properties.k, i ? C.jname(i) : d.properties.k); });
    C.hover(pd, function (d) { return card(d.k, d.name[C.vi() ? 1 : 0]); });
    pc.on("click", function (ev, d) { if (C.meta.names[d.properties.k]) C.setCountry(d.properties.k, true); });

    var B = st.mode === "ecp" ? f.bounds.map_ecp : f.bounds.map_wb;
    var tb = C.timebar(fig, { id: "map", min: B[0], max: B[1], since: 2005, onChange: function (s, why) { draw(why !== "bounds" || true); } });
    tb.setBounds(B[0], B[1], st.mode === "ecp" ? C.t("mp_ecpnote", { y: f.bounds.map_ecp[1] }) : "");
    // mode buttons: usable once the data are here
    fig.querySelectorAll("#cp-map-mode button").forEach(function (b) {
      b.disabled = false;
      b.setAttribute("aria-pressed", String(b.getAttribute("data-mode") === st.mode));
      if (b._bound) return;
      b._bound = true;
      b.addEventListener("click", function () {
        var md = b.getAttribute("data-mode");
        if (md === st.mode) return;
        st.mode = md;
        C.hs.set("mm", md === "ecp" ? "ecp" : null);
        fig.querySelectorAll("#cp-map-mode button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        keys();
        var bb = md === "ecp" ? f.bounds.map_ecp : f.bounds.map_wb;
        var before = tb.st.y;
        tb.setBounds(bb[0], bb[1], md === "ecp" ? C.t("mp_ecpnote", { y: bb[1] }) : "");
        if (tb.st.y === before) draw(true);
      });
    });
    keys();
    draw(false);
  });

  // ------------------------------------------------------------------ 2. income swarm
  C.mount("income", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years, f = C.meta.facts, B = f.bounds.swarm;
    var pool = W.ins.filter(function (d) { return live(d) && d.inc && d.p.some(function (v) { return v > 0; }); });
    var groups = ["High income", "Upper middle income", "Lower middle income", "Low income"].filter(function (g) { return pool.some(function (d) { return d.inc === g; }); });
    var allp = [], allc = [];
    pool.forEach(function (d) { d.p.forEach(function (v, i) { if (v > 0 && Y[i] >= B[0]) { allp.push(v); allc.push(d.c[i] || 0); } }); });
    var rowH = nar ? 112 : 124, m = { t: 8, r: 16, b: 40, l: 12 }, h = m.t + rowH * groups.length + m.b;
    var x = d3.scaleLog().domain([d3.min(allp) * 0.8, d3.max(allp) * 1.2]).range([m.l, w - m.r]);
    var rr = d3.scaleSqrt().domain([0, d3.max(allc) || 1]).range([nar ? 2.6 : 3.2, nar ? 12 : 17]);
    plot.appendChild(C.key(null, [{ k: "dot", t: C.t("tax"), t2: "tax" }, { k: "ring", t: C.t("ets") }, { k: "text", t: C.t("in_size") },
      { k: "line", c: C.INK, t: C.t("in_medk"), w: 2 }]));
    var svg = C.svg(plot, w, h, C.vi() ? "Giá theo nhóm thu nhập" : "Prices by income group");
    svg.append("g").attr("class", "grid").attr("transform", "translate(0," + (h - m.b) + ")")
      .call(d3.axisBottom(x).tickValues(C.logTicks(x.domain()[0], x.domain()[1])).tickSize(-(h - m.t - m.b)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")")
      .call(d3.axisBottom(x).tickValues(C.logTicks(x.domain()[0], x.domain()[1])).tickFormat(C.logFmt).tickSizeOuter(0));
    svg.append("text").attr("x", w - m.r).attr("y", h - 6).attr("text-anchor", "end").text(C.t("in_x"));
    var gRow = svg.append("g"), gDot = svg.append("g"), gLab = svg.append("g");
    groups.forEach(function (g, k) {
      gRow.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", m.t + rowH * k).attr("y2", m.t + rowH * k).attr("stroke", C.RULE);
    });
    var prev = {};
    function draw(anim) {
      var y = tb.st.y, yi = y - Y[0];
      var ins = pool.filter(function (d) { return d.p[yi] > 0; });
      var nodes = ins.map(function (d) {
        var gy = m.t + rowH * (groups.indexOf(d.inc) + 0.58), p = prev[d.id];
        return { d: d, x: p ? p.x : x(d.p[yi]), y: p ? p.y : gy, r: rr(d.c[yi] || 0), gy: gy, tx: x(d.p[yi]) };
      });
      var sim = d3.forceSimulation(nodes).force("x", d3.forceX(function (n) { return n.tx; }).strength(0.9))
        .force("y", d3.forceY(function (n) { return n.gy; }).strength(0.08)).force("c", d3.forceCollide(function (n) { return n.r + 1; })).stop();
      for (var i = 0; i < 200; i++) sim.tick();
      nodes.forEach(function (n) { n.y = Math.max(n.gy - rowH * 0.4, Math.min(n.gy + rowH * 0.36, n.y)); prev[n.d.id] = { x: n.x, y: n.y }; });
      var t = anim ? d3.transition().duration(C.dur(500)) : null;
      var sel = gDot.selectAll("circle").data(nodes, function (n) { return n.d.id; });
      sel.exit().transition().duration(C.dur(300)).attr("r", 0).remove();
      var en = sel.enter().append("circle").attr("cx", function (n) { return n.x; }).attr("cy", function (n) { return n.y; }).attr("r", 0).attr("tabindex", 0);
      var all = en.merge(sel).attr("aria-label", function (n) { return n.d.n; });
      all.each(function (n) { C.mark(d3.select(this), n.d.t, n.r); });
      (t ? all.transition(t) : all).attr("cx", function (n) { return n.x; }).attr("cy", function (n) { return n.y; }).attr("r", function (n) { return n.r; });
      all.on("pointerenter.dim", function (ev, n) { all.attr("opacity", function (q) { return q === n ? 1 : 0.3; }); }).on("pointerleave.dim", function () { all.attr("opacity", 1); });
      C.hover(all, function (n) { return C.insCard(n.d, yi, null, Y[0]); });
      // rows: name and count, median tick with its value
      gLab.selectAll("*").remove();
      var placed = [];
      groups.forEach(function (g, k) {
        var s = ins.filter(function (d) { return d.inc === g; }), md = s.length ? d3.median(s, function (d) { return d.p[yi]; }) : null;
        gLab.append("text").attr("x", m.l).attr("y", m.t + rowH * k + 15).attr("class", "k").style("font-weight", 500).text(C.t("in_n", { g: C.t(g), n: s.length }));
        if (md == null) return;
        var mx = x(md), y0 = m.t + rowH * k + 22, y1 = m.t + rowH * (k + 1) - 4;
        gLab.append("line").attr("x1", mx).attr("x2", mx).attr("y1", y0).attr("y2", y1).attr("stroke", C.INK).attr("stroke-width", 1.5).attr("stroke-opacity", 0.7);
        var rgt = mx > w - 90;
        gLab.append("text").attr("x", mx + (rgt ? -4 : 4)).attr("y", y0 + 9).attr("text-anchor", rgt ? "end" : "start").attr("class", "k halo").style("font-size", "11px").text(C.t("in_med", { m: C.price(md) }));
        placed.push({ x0: rgt ? mx - 90 : mx + 2, x1: rgt ? mx - 2 : mx + 90, y0: y0 - 2, y1: y0 + 12 });
        // the most expensive and the largest of the row
        var cand = [s.slice().sort(function (a, b) { return b.p[yi] - a.p[yi]; })[0], s.slice().sort(function (a, b) { return (b.c[yi] || 0) - (a.c[yi] || 0); })[0]];
        if (nar) cand = cand.slice(0, 1);
        cand.forEach(function (d, j) {
          if (!d || (j && d === cand[0])) return;
          var n = nodes.filter(function (q) { return q.d === d; })[0]; if (!n) return;
          var nm = C.iname(d), tw = nm.length * 6, right = n.x + n.r + 4 + tw < w - m.r, lx = right ? n.x + n.r + 3 : n.x - n.r - 3, ly = n.y - n.r - 3;
          var bb = { x0: right ? lx : lx - tw, x1: right ? lx + tw : lx, y0: ly - 10, y1: ly + 2 };
          if (placed.some(function (q) { return bb.x0 < q.x1 && q.x0 < bb.x1 && bb.y0 < q.y1 && q.y0 < bb.y1; })) return;
          placed.push(bb);
          gLab.append("text").attr("x", lx).attr("y", ly).attr("text-anchor", right ? "start" : "end").attr("class", "k halo").style("font-size", "11px").text(nm);
        });
      });
      var hi = ins.filter(function (d) { return d.inc === "High income"; }), um = ins.filter(function (d) { return d.inc === "Upper middle income"; });
      var md2 = function (s) { return d3.median(s, function (d) { return d.p[yi]; }); };
      C.title(fig, hi.length && um.length ? C.t("in_title", { y: y, h: C.price(md2(hi)), u: C.price(md2(um)) }) : C.t("in_title1", { y: y, n: ins.length, h: hi.length }));
    }
    var tb = C.timebar(fig, { id: "inc", min: B[0], max: B[1], since: 2005, onChange: function (s, why) { draw(true); } });
    prev = {};
    draw(false);
    var hi = f.inc["High income"] || [0, 0], um = f.inc["Upper middle income"] || [0, 0];
    C.take(fig, C.t("in_take", { y: Y[Y.length - 1], h: hi[0], n: f.n_priced, m: C.price(hi[1]), u: C.price(um[1]) }));
  });

  // ------------------------------------------------------------------ 3. coverage tide
  C.mount("tide", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years, f = C.meta.facts, B = f.bounds.tide;
    var ins = W.ins.filter(function (d) { return live(d) && d.c && d.c.some(function (v) { return v > 0; }); });
    ins.sort(function (a, b) { return (a.t === b.t ? 0 : a.t === "tax" ? -1 : 1) || (a.y0 || 9999) - (b.y0 || 9999); });
    var rows = Y.map(function (y, i) { var o = { y: y }; ins.forEach(function (d) { o[d.id] = d.c[i] || 0; }); return o; });
    var stack = d3.stack().keys(ins.map(function (d) { return d.id; }))(rows);
    var byId = {}; ins.forEach(function (d) { byId[d.id] = d; });
    var h = nar ? 320 : 400, m = { t: 26, r: nar ? 12 : 168, b: 30, l: 40 };
    plot.appendChild(C.key(null, [{ k: "box", c: C.RAMP.tax[2], t: C.t("tax") + (C.vi() ? " (mỗi lớp một công cụ)" : " (one layer per instrument)") },
      { k: "box", c: C.RAMP.ets[2], t: C.t("ets") }]));
    var x = d3.scaleLinear().range([m.l, w - m.r]);
    var y = d3.scaleLinear().domain([0, Math.max(5, d3.max(Y, function (yy) { return W.cov_total[yy]; }) * 1.08)]).nice().range([h - m.b, m.t]);
    var svg = C.svg(plot, w, h, C.t("td_y"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v + "%"; }));
    var gX = svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")");
    svg.append("text").attr("x", m.l).attr("y", 12).text(C.t("td_y"));
    svg.append("defs").append("clipPath").attr("id", "cp-td-clip").append("rect").attr("x", m.l).attr("y", 0).attr("width", w - m.l - m.r).attr("height", h);
    var area = d3.area().x(function (d) { return x(d.data.y); }).y0(function (d) { return y(d[0]); }).y1(function (d) { return y(d[1]); });
    var lay = svg.append("g").attr("clip-path", "url(#cp-td-clip)").selectAll("path").data(stack).join("path")
      .attr("fill", function (s, i) { var t = byId[s.key].t; return C.RAMP[t][2 + (i % 2)]; }).attr("stroke", C.PAPER).attr("stroke-width", 0.3);
    var gl = svg.append("g"), gCur = svg.append("g");
    lay.on("pointermove", function (ev, s) {
      lay.attr("fill-opacity", function (q) { return q === s ? 1 : 0.35; });
      var yy = Math.round(x.invert(d3.pointer(ev, svg.node())[0])), i = Math.max(0, Math.min(Y.length - 1, yy - Y[0]));
      C.tip.show(ev, C.insCard(byId[s.key], i, null, Y[0]));
    }).on("pointerleave", function () { lay.attr("fill-opacity", 1); C.tip.hide(); });
    function draw(anim) {
      var s = tb.st, t = anim ? d3.transition().duration(C.dur(450)) : null;
      function ap(q) { return t ? q.transition(t) : q; }
      x.domain([s.a, s.b === s.a ? s.a + 1 : s.b]);
      ap(gX).call(d3.axisBottom(x).ticks(nar ? 4 : Math.min(10, s.b - s.a)).tickFormat(d3.format("d")).tickSizeOuter(0));
      ap(lay).attr("d", area);
      // labels of the largest single jumps inside the shown years (from the data)
      gl.selectAll("*").remove();
      var labs = W.jumps.filter(function (j) { return j[1] >= s.a && j[1] <= s.b; }).slice(0, nar ? 3 : 5).map(function (j) {
        var sk = stack.find(function (q) { return q.key === j[0]; }), i = j[1] - Y[0];
        if (!sk) return null;
        var e = sk[s.b - Y[0]], endOk = !nar && e && e[1] - e[0] > 0.0004;
        return { yr: j[1], px: endOk ? x(s.b) : x(j[1]), py: y(endOk ? (e[0] + e[1]) / 2 : (sk[i][0] + sk[i][1]) / 2), y: 0, ins: byId[j[0]], end: endOk };
      }).filter(Boolean);
      labs.forEach(function (l) { l.y = l.py; });
      C.spread(labs, 14, m.t, h - m.b - 4);
      labs.forEach(function (l) {
        if (!nar && l.end) {
          gl.append("line").attr("x1", l.px).attr("y1", l.py).attr("x2", w - m.r + 6).attr("y2", l.ly).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
          gl.append("text").attr("x", w - m.r + 9).attr("y", l.ly + 4).attr("class", "k").style("font-size", "11px").text(C.iname(l.ins) + ", " + l.yr);
        } else {
          gl.append("circle").attr("cx", l.px).attr("cy", l.py).attr("r", 2.5).attr("fill", "none").attr("stroke", C.INK);
          gl.append("text").attr("x", l.px - 6).attr("y", l.py + 4).attr("text-anchor", "end").attr("class", "k halo").style("font-size", "11px").text(C.iname(l.ins) + ", " + l.yr);
        }
      });
      // the year shown
      gCur.selectAll("*").remove();
      var cx = x(s.y), tot = W.cov_total[s.y] || 0, tx = W.cov_type[s.y] ? W.cov_type[s.y][0] : 0;
      gCur.append("line").attr("class", "cp-yline").attr("x1", cx).attr("x2", cx).attr("y1", m.t - 6).attr("y2", h - m.b);
      gCur.append("text").attr("class", "cp-ylab").attr("x", cx).attr("y", m.t - 10).attr("text-anchor", cx > w - 24 ? "end" : "middle").text(s.y);
      var right = cx < (w - m.r) - 90;
      [[tot, C.t("td_tot", { v: C.nf(tot, 1) }), C.INK], [tx, C.t("tax") + ": " + C.nf(tx, 1) + "%", C.KEY.tax]].forEach(function (q, k) {
        if (k && q[0] <= 0) return;
        var yy = y(q[0]) + (k ? 12 : -4);
        gCur.append("circle").attr("cx", cx).attr("cy", y(q[0])).attr("r", 3).attr("fill", q[2]).attr("stroke", C.PAPER);
        gCur.append("text").attr("x", cx + (right ? 6 : -6)).attr("y", yy).attr("text-anchor", right ? "start" : "end").attr("class", "halo")
          .style("font-size", "11px").style("font-weight", 500).attr("fill", q[2]).text(q[1]);
      });
      var e = W.cov_type[s.y] ? W.cov_type[s.y][1] : 0;
      C.title(fig, C.t("td_title", { y: s.y, c: C.nf(tot, 1), s: C.nf(tot > 0 ? 100 * e / tot : 0, 0) }));
    }
    var tb = C.timebar(fig, { id: "tide", min: B[0], max: B[1], since: 2005, onChange: function (s, why) { draw(why === "range" || why === "bounds"); } });
    draw(false);
    C.take(fig, C.t("td_take", { y: Y[Y.length - 1], nt: f.n_tax_priced, ne: f.n_ets_priced, ce: C.nf(f.cov_ets, 1), ct: C.nf(f.cov_tax, 1), b: C.nf(f.big3_share, 0) }));
  });

  // ------------------------------------------------------------------ 4. coverage by price band
  var BCOL = ["#e8e3d6", "#cdc3ab", "#a69a7f", "#776d58", "#46413a"], BNONE = "#f6f4ee";
  C.mount("bands", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years, f = C.meta.facts, B = f.bounds.bands, V = W.bands.v, b60 = W.bench[1];
    var order = [4, 3, 2, 1, 0, 5];   // bottom to top: highest price first, no price on top
    var rows = Y.map(function (y) { var o = { y: y }; V[y].forEach(function (v, i) { o["b" + i] = v; }); return o; });
    var stack = d3.stack().keys(order.map(function (i) { return "b" + i; }))(rows);
    var col = function (i) { return i === 5 ? BNONE : BCOL[i]; };
    var h = nar ? 320 : 400, m = { t: 26, r: nar ? 12 : 200, b: 30, l: 40 };
    plot.appendChild(C.key(null, [0, 1, 2, 3, 4, 5].map(function (i) { return { k: "box", c: col(i), s: i === 5 ? "#c9c4b8" : null, t: C.t("bd_b" + i) }; })
      .concat([{ k: "line", c: C.INK, t: C.t("bd_benchk", { b: C.nf(b60, 0) }), w: 1.6 }])));
    var x = d3.scaleLinear().range([m.l, w - m.r]);
    var y = d3.scaleLinear().domain([0, Math.max(5, d3.max(Y, function (yy) { return W.cov_total[yy]; }) * 1.08)]).nice().range([h - m.b, m.t]);
    var svg = C.svg(plot, w, h, C.t("bd_y"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v + "%"; }));
    var gX = svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")");
    svg.append("text").attr("x", m.l).attr("y", 12).text(C.t("bd_y"));
    svg.append("defs").append("clipPath").attr("id", "cp-bd-clip").append("rect").attr("x", m.l).attr("y", 0).attr("width", w - m.l - m.r).attr("height", h);
    var body = svg.append("g").attr("clip-path", "url(#cp-bd-clip)");
    // v1.3: one stacked column per year (an area made the bands look like spikes when an instrument's price crossed a band edge)
    var lay = body.selectAll("g.l").data(stack).join("g").attr("class", "l").attr("fill", function (s) { return col(+s.key.slice(1)); })
      .attr("stroke", function (s) { return s.key === "b5" ? "#c9c4b8" : "none"; }).attr("stroke-width", 0.5);
    var bench = body.append("g");
    var gLab = svg.append("g"), gCur = svg.append("g");
    var guide = svg.append("line").attr("stroke", C.MUTED).attr("stroke-width", 0.6).attr("y1", m.t).attr("y2", h - m.b).style("display", "none");
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b).attr("fill", "transparent")
      .on("pointermove", function (ev) {
        var yy = Math.round(x.invert(d3.pointer(ev, svg.node())[0])); yy = Math.max(tb.st.a, Math.min(tb.st.b, yy));
        guide.style("display", null).attr("x1", x(yy)).attr("x2", x(yy));
        var v = V[yy];
        C.tip.show(ev, C.card({ h: String(yy), rows: [4, 3, 2, 1, 0, 5].filter(function (i) { return v[i] > 0; }).map(function (i) { return [C.t("bd_b" + i) + ":", C.nf(v[i], 2) + "%"]; })
          .concat([[C.t("bd_tot", { v: "" }).replace(/\s*%?\s*$/, ""), C.nf(W.cov_total[yy], 2) + "%"]]) }));
      }).on("pointerleave", function () { guide.style("display", "none"); C.tip.hide(); });
    function draw(anim) {
      var s = tb.st, t = anim ? d3.transition().duration(C.dur(450)) : null;
      function ap(q) { return t ? q.transition(t) : q; }
      x.domain([s.a, s.b === s.a ? s.a + 1 : s.b]);
      ap(gX).call(d3.axisBottom(x).ticks(nar ? 4 : Math.min(10, s.b - s.a)).tickFormat(d3.format("d")).tickSizeOuter(0));
      var bw = Math.max(2, (x(s.a + 1) - x(s.a)) * 0.78);
      lay.each(function (sk) {
        var cells = sk.filter(function (d) { return d.data.y >= s.a && d.data.y <= s.b && d[1] > d[0]; });
        var r = d3.select(this).selectAll("rect").data(cells, function (d) { return d.data.y; });
        r.exit().remove();
        ap(r.enter().append("rect").merge(r)).attr("x", function (d) { return x(d.data.y) - bw / 2; }).attr("width", bw)
          .attr("y", function (d) { return y(d[1]); }).attr("height", function (d) { return Math.max(0, y(d[0]) - y(d[1])); })
          .attr("fill-opacity", function (d) { return d.data.y === s.y ? 1 : 0.72; });
      });
      var bt = bench.selectAll("line").data(d3.range(s.a, s.b + 1).filter(function (yy) { return (W.bands.ab60[yy] || 0) > 0; }), function (d) { return d; });
      bt.exit().remove();
      ap(bt.enter().append("line").merge(bt)).attr("x1", function (yy) { return x(yy) - bw / 2 - 1; }).attr("x2", function (yy) { return x(yy) + bw / 2 + 1; })
        .attr("y1", function (yy) { return y(W.bands.ab60[yy]); }).attr("y2", function (yy) { return y(W.bands.ab60[yy]); })
        .attr("stroke", C.INK).attr("stroke-width", 1.6);
      // right-edge labels of the bands at the last shown year (wide screens)
      gLab.selectAll("*").remove();
      if (!nar) {
        var ls = [];
        stack.forEach(function (sk) { var e = sk[s.b - Y[0]]; if (e && e[1] - e[0] > 0.15) ls.push({ y: y((e[0] + e[1]) / 2), py: y((e[0] + e[1]) / 2), t: C.t("bd_b" + sk.key.slice(1)) + ": " + C.nf(e[1] - e[0], 1) + "%" }); });
        var ab = W.bands.ab60[s.b] || 0;
        ls.push({ y: y(ab), py: y(ab), t: C.t("bd_bench", { b: C.nf(b60, 0), v: C.nf(ab, 1) }), dash: 1 });
        C.spread(ls, 13, m.t, h - m.b);
        ls.forEach(function (l) {
          gLab.append("line").attr("x1", w - m.r).attr("x2", w - m.r + 6).attr("y1", l.py).attr("y2", l.ly).attr("stroke", l.dash ? C.INK : C.MUTED)
            .attr("stroke-width", l.dash ? 1 : 0.6).attr("stroke-dasharray", l.dash ? "2 2" : null);
          gLab.append("text").attr("x", w - m.r + 9).attr("y", l.ly + 4).style("font-size", "11px").style("font-weight", l.dash ? 500 : null).attr("class", "k").text(l.t);
        });
      }
      // the year shown
      gCur.selectAll("*").remove();
      var cx = x(s.y), tot = W.cov_total[s.y] || 0;
      gCur.append("line").attr("class", "cp-yline").attr("x1", cx).attr("x2", cx).attr("y1", m.t - 6).attr("y2", h - m.b);
      gCur.append("text").attr("class", "cp-ylab").attr("x", cx).attr("y", m.t - 10).attr("text-anchor", cx > w - 24 ? "end" : "middle").text(s.y);
      gCur.append("circle").attr("cx", cx).attr("cy", y(tot)).attr("r", 3).attr("fill", C.INK).attr("stroke", C.PAPER);
      var right = cx < (w - m.r) - 90;
      gCur.append("text").attr("x", cx + (right ? 6 : -6)).attr("y", y(tot) - 6).attr("text-anchor", right ? "start" : "end").attr("class", "halo").style("font-size", "11px")
        .style("font-weight", 500).attr("fill", C.INK).text(C.t("bd_tot", { v: C.nf(tot, 1) }));
      // title: the year shown against ten years earlier (inside the range)
      var v = V[s.y], priced = v[0] + v[1] + v[2] + v[3] + v[4], sh = priced > 0 ? 100 * (v[0] + v[1]) / priced : 0;
      var y0 = Math.max(s.a, s.y - 10), c0 = W.cov_total[y0] || 0;
      // rose or fell from the sign at one decimal; unchanged at one decimal reads as the one-year title
      var r0 = Math.round(10 * c0), r1 = Math.round(10 * tot);
      C.title(fig, y0 < s.y && c0 > 0 && r0 !== r1 ? C.t(r1 > r0 ? "bd_title" : "bd_titled", { c0: C.nf(c0, 1), y0: y0, c1: C.nf(tot, 1), y: s.y, s: C.nf(sh, 0) }) : C.t("bd_title1", { y: s.y, c1: C.nf(tot, 1), s: C.nf(sh, 0) }));
    }
    var tb = C.timebar(fig, { id: "bands", min: B[0], max: B[1], since: 2005, onChange: function (s, why) { draw(why === "range" || why === "bounds"); } });
    draw(false);
  });
})();
