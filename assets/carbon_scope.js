/* Carbon atlas, Act I (version 1.3): 1 income swarm (time bar), 2 coverage tide and 3 coverage by price band (all years
   at once, no time bar; Thinh 2026-12-10). The flat map of the old section 1 was removed: the opening skyline shows the same.
   Marks: tax = solid dot, ETS = ring, both = plum. Text in CP.TX (EN, VI); all numbers from the JSON files. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    in_title: "In {y}, the median price was US$ {h} in high-income jurisdictions and US$ {u} in upper-middle-income ones",
    in_title1: "In {y}, {n} instruments had a price; {h} of them were in high-income jurisdictions",
    in_take: "In {y}, {h} of the {n} instruments with a price are in high-income jurisdictions; their median price is US$ {m}, against US$ {u} in upper-middle-income ones.",
    in_med: "median US$ {m}", in_x: "Price, US$ a tonne (2021 dollars, log scale)", in_size: "Larger dot: more of global emissions covered",
    in_medk: "Median of the row", in_n: "{g} · {n}",
    "High income": "High income", "Upper middle income": "Upper middle income", "Lower middle income": "Lower middle income", "Low income": "Low income",
    td_title: "In {y}, carbon prices covered {c}% of global greenhouse gases; trading systems held {s}% of that",
    td_take: "In {y}, {nt} taxes and {ne} trading systems had a price. Trading systems covered {ce}% of global greenhouse gases, taxes {ct}%. The three largest instruments hold {b}% of all priced emissions.",
    td_title2: "Carbon prices covered {c}% of global greenhouse gases in {y}, up from under 5% before {y0}; the {n} alone covered {v}%",
    td_y: "Share of global greenhouse gases covered (%)", td_tot: "All: {v}%",
    bd_title: "Coverage rose from {c0}% of global emissions in {y0} to {c1}% in {y}; {s}% of the covered emissions with a price paid under US$ 30 a tonne",
    bd_titled: "Coverage fell from {c0}% of global emissions in {y0} to {c1}% in {y}; {s}% of the covered emissions with a price paid under US$ 30 a tonne",
    bd_title1: "In {y}, {c1}% of global emissions had a carbon price; {s}% of the covered emissions with a price paid under US$ 30 a tonne",
    bd_y: "Share of global greenhouse gases covered (%)", bd_b0: "Under US$ 10", bd_b1: "US$ 10–30", bd_b2: "US$ 30–60", bd_b3: "US$ 60–100", bd_b4: "US$ 100 or more",
    bd_b5: "No price reported", bd_bench: "At or above €60 (US$ {b}): {v}%", bd_benchk: "At or above €60 (US$ {b}): the part below this mark",
    bd_tot: "All covered: {v}%", bd_unit: "Price band, US$ a tonne (2021 dollars)"
  }, {
    in_title: "Năm {y}, giá trung vị là {h} US$ ở các vùng tài phán thu nhập cao và {u} US$ ở nhóm thu nhập trung bình cao",
    in_title1: "Năm {y} có {n} công cụ có giá; {h} công cụ thuộc vùng tài phán thu nhập cao",
    in_take: "Năm {y}, {h} trong {n} công cụ có giá thuộc các vùng tài phán thu nhập cao; giá trung vị của chúng là {m} US$, so với {u} US$ ở nhóm thu nhập trung bình cao.",
    in_med: "trung vị {m} US$", in_x: "Giá, US$ mỗi tấn (USD năm 2021, thang log)", in_size: "Chấm lớn hơn: phủ nhiều phát thải toàn cầu hơn",
    in_medk: "Trung vị của hàng", in_n: "{g} · {n}",
    "High income": "Thu nhập cao", "Upper middle income": "Thu nhập trung bình cao", "Lower middle income": "Thu nhập trung bình thấp", "Low income": "Thu nhập thấp",
    td_title: "Năm {y}, giá carbon phủ {c}% khí nhà kính toàn cầu; thị trường carbon chiếm {s}% phần đó",
    td_take: "Năm {y} có {nt} thuế và {ne} thị trường carbon đang có giá. Thị trường carbon bao phủ {ce}% khí nhà kính toàn cầu, thuế {ct}%. Ba công cụ lớn nhất chiếm {b}% toàn bộ phát thải chịu giá.",
    td_title2: "Năm {y}, giá carbon phủ {c}% khí nhà kính toàn cầu, từ dưới 5% trước năm {y0}; riêng {n} đã phủ {v}%",
    td_y: "Tỷ trọng khí nhà kính toàn cầu được bao phủ (%)", td_tot: "Tổng: {v}%",
    bd_title: "Độ phủ tăng từ {c0}% phát thải toàn cầu năm {y0} lên {c1}% năm {y}; {s}% lượng phát thải được phủ có giá trả dưới 30 US$ mỗi tấn",
    bd_titled: "Độ phủ giảm từ {c0}% phát thải toàn cầu năm {y0} xuống {c1}% năm {y}; {s}% lượng phát thải được phủ có giá trả dưới 30 US$ mỗi tấn",
    bd_title1: "Năm {y}, {c1}% phát thải toàn cầu chịu giá carbon; {s}% lượng phát thải được phủ có giá chỉ trả dưới 30 US$ mỗi tấn",
    bd_y: "Tỷ trọng khí nhà kính toàn cầu được bao phủ (%)", bd_b0: "Dưới 10 US$", bd_b1: "10–30 US$", bd_b2: "30–60 US$", bd_b3: "60–100 US$", bd_b4: "Từ 100 US$",
    bd_b5: "Chưa báo cáo giá", bd_bench: "Từ 60 euro ({b} US$): {v}%", bd_benchk: "Từ 60 euro ({b} US$): phần dưới vạch này",
    bd_tot: "Tổng được phủ: {v}%", bd_unit: "Dải giá, US$ mỗi tấn (USD năm 2021)"
  });

  function live(ins) { return (ins.t === "tax" || ins.t === "ets") && !ins.same; }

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

  // ------------------------------------------------------------------ 2. coverage tide (v1.3, Thinh 2026-12-10)
  // all years at once, no time bar: the five largest instruments (peak share of global emissions) in their own colours,
  // labelled where they end; every other instrument goes into "other taxes" or "other trading systems".
  var TTAX = ["#d9632e", "#c98a00"], TETS = ["#2a6fc0", "#179a6c", "#5a4ac4", "#c95f8c"], TOTAX = "#ddc9a6", TOETS = "#b4cfd8";
  C.mount("tide", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years, f = C.meta.facts, B = f.bounds.tide;
    var ins = W.ins.filter(function (d) { return live(d) && d.c && d.c.some(function (v) { return v > 0; }); });
    var peak = function (d) { return d3.max(d.c, function (v) { return v || 0; }); };
    var big = ins.slice().sort(function (a, b) { return peak(b) - peak(a); }).slice(0, 5);
    big.sort(function (a, b) { return (a.t === b.t ? 0 : a.t === "tax" ? -1 : 1) || (a.y0 || 9999) - (b.y0 || 9999); });
    var col = {}, it = 0, ie = 0;   // warm hues for taxes, cool hues for trading systems
    big.forEach(function (d) { col[d.id] = d.t === "tax" ? TTAX[it++ % 2] : TETS[ie++ % 4]; });
    var isBig = function (d) { return !!col[d.id]; };
    var bt = big.filter(function (d) { return d.t === "tax"; }), be = big.filter(function (d) { return d.t === "ets"; });
    // layers from the bottom: named taxes, other taxes, named trading systems, other trading systems
    var L = bt.map(function (d) { return { key: d.id, d: d, c: col[d.id], n: C.iname(d) }; })
      .concat([{ key: "otax", c: TOTAX, n: C.vi() ? "Các thuế khác" : "Other taxes", t: "tax" }])
      .concat(be.map(function (d) { return { key: d.id, d: d, c: col[d.id], n: C.iname(d) }; }))
      .concat([{ key: "oets", c: TOETS, n: C.vi() ? "Các thị trường carbon khác" : "Other trading systems", t: "ets" }]);
    var byKey = {}; L.forEach(function (l) { byKey[l.key] = l; });
    var yrs = Y.filter(function (y) { return y >= B[0] && y <= B[1]; });
    var rows = yrs.map(function (y) {
      var i = y - Y[0], o = { y: y, otax: 0, oets: 0, nt: 0, ne: 0 };
      ins.forEach(function (d) {
        var v = d.c[i] || 0; if (!v) return;
        if (isBig(d)) o[d.id] = v; else o[d.t === "tax" ? "otax" : "oets"] += v;
        if (!isBig(d)) o[d.t === "tax" ? "nt" : "ne"]++;
      });
      L.forEach(function (l) { if (o[l.key] == null) o[l.key] = 0; });
      return o;
    });
    var stack = d3.stack().keys(L.map(function (l) { return l.key; }))(rows);
    var h = nar ? 330 : 420, m = { t: 26, r: nar ? 14 : 210, b: 30, l: 40 };
    if (nar) plot.appendChild(C.key(null, L.slice().reverse().map(function (l) { return { k: "box", c: l.c, t: l.n }; })));
    var x = d3.scaleLinear().domain([yrs[0], yrs[yrs.length - 1] + 1]).range([m.l, w - m.r]);   // each year is a step one year wide
    var tot = function (y) { return W.cov_total[y] || 0; };
    var y = d3.scaleLinear().domain([0, Math.max(5, d3.max(yrs, tot) * 1.08)]).nice().range([h - m.b, m.t]);
    var svg = C.svg(plot, w, h, C.t("td_y"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v + "%"; }));
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).tickValues(yrs.filter(function (yy) { return yy % (nar ? 10 : 5) === 0; }).map(function (yy) { return yy + 0.5; })).tickFormat(function (v) { return String(v - 0.5); }).tickSizeOuter(0));
    svg.append("text").attr("x", m.l).attr("y", 12).text(C.t("td_y"));
    var area = d3.area().x(function (d) { return x(d.data.y); }).y0(function (d) { return y(d[0]); }).y1(function (d) { return y(d[1]); }).curve(d3.curveStepAfter);
    var ext = function (s) { var e = s[s.length - 1], z = [e[0], e[1]]; z.data = { y: e.data.y + 1 }; return s.concat([z]); };
    var lay = svg.append("g").selectAll("path").data(stack).join("path").attr("d", function (s) { return area(ext(s)); })
      .attr("fill", function (s) { return byKey[s.key].c; }).attr("stroke", C.PAPER).attr("stroke-width", 0.6);
    // the total on top
    svg.append("path").attr("d", d3.line().x(function (yy) { return x(yy); }).y(function (yy) { return y(tot(Math.min(yy, yrs[yrs.length - 1]))); }).curve(d3.curveStepAfter)(yrs.concat([yrs[yrs.length - 1] + 1])))
      .attr("fill", "none").attr("stroke", C.INK).attr("stroke-width", 1.2);
    // labels: inside a layer where it is thick enough, else at the right edge with a leader
    var last = stack.map(function (s) { return s[s.length - 1]; }), yl = yrs[yrs.length - 1];
    var gL = svg.append("g"), out = [];
    stack.forEach(function (s, k) {
      var l = byKey[s.key], e = last[k], v = e[1] - e[0];
      if (nar) return;
      out.push({ y: y((e[0] + e[1]) / 2), py: y((e[0] + e[1]) / 2), t: l.n + ": " + C.nf(v, 1) + "%", c: l.c, z: v <= 0 });
    });
    if (!nar) {
      out = out.filter(function (o) { return !o.z; });
      C.spread(out, 15, m.t, h - m.b);
      out.forEach(function (o) {
        gL.append("line").attr("x1", w - m.r + 1).attr("x2", w - m.r + 8).attr("y1", o.py).attr("y2", o.ly).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
        gL.append("rect").attr("x", w - m.r + 11).attr("y", o.ly - 5).attr("width", 10).attr("height", 10).attr("fill", o.c);
        gL.append("text").attr("x", w - m.r + 25).attr("y", o.ly + 4).attr("class", "k").style("font-size", "12px").text(o.t);
      });
      gL.append("text").attr("x", w - m.r + 1).attr("y", y(tot(yl)) - 8).attr("class", "k").style("font-size", "12px").style("font-weight", 600)
        .text(C.t("td_tot", { v: C.nf(tot(yl), 1) }) + " (" + yl + ")");
    }
    // the start year of each named instrument, on the layer
    big.forEach(function (d) {
      var i = d.c.findIndex(function (v) { return v > 0; }), yy = Y[0] + i; if (i < 0 || yy < yrs[0]) return;
      var sk = stack.find(function (s) { return s.key === d.id; }), e = sk[yy - yrs[0]]; if (!e || y(e[0]) - y(e[1]) < 3) return;
      gL.append("circle").attr("cx", x(yy) + 1).attr("cy", y(e[1])).attr("r", 3).attr("fill", col[d.id]).attr("stroke", C.PAPER).attr("stroke-width", 1.2);
    });
    // hover: one year, every layer
    var guide = svg.append("line").attr("stroke", C.INK).attr("stroke-width", 0.8).attr("y1", m.t).attr("y2", h - m.b).style("display", "none");
    function card(yy) {
      var r = rows[yy - yrs[0]];
      return C.card({ h: String(yy), rows: [[C.t("td_tot", { v: "" }).replace(/\s*%?\s*$/, "").replace(/:$/, "") + ":", C.nf(tot(yy), 2) + "%"]]
        .concat(L.slice().reverse().filter(function (l) { return r[l.key] > 0; }).map(function (l) {
          var n = l.key === "otax" ? " (" + r.nt + ")" : l.key === "oets" ? " (" + r.ne + ")" : "";
          return [l.n + n + ":", C.nf(r[l.key], 2) + "%"]; })), m: [C.t("td_y")] });
    }
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b).attr("fill", "transparent")
      .on("pointermove", function (ev) {
        var p = d3.pointer(ev, svg.node()), yy = Math.max(yrs[0], Math.min(yl, Math.floor(x.invert(p[0])))), vy = y.invert(p[1]);
        guide.style("display", null).attr("x1", x(yy + 0.5)).attr("x2", x(yy + 0.5));
        var hit = stack.find(function (s) { var e = s[yy - yrs[0]]; return vy >= e[0] && vy <= e[1] && e[1] > e[0]; });
        lay.attr("fill-opacity", function (s) { return !hit || s === hit ? 1 : 0.35; });
        C.tip.show(ev, card(yy));
      }).on("pointerleave", function () { guide.style("display", "none"); lay.attr("fill-opacity", 1); C.tip.hide(); });
    var top = big.slice().sort(function (a, b) { return (b.c[yl - Y[0]] || 0) - (a.c[yl - Y[0]] || 0); })[0], tv = top.c[yl - Y[0]] || 0;
    var y5 = yrs.find(function (yy) { return tot(yy) >= 5; });
    C.title(fig, C.t("td_title2", { y: yl, c: C.nf(tot(yl), 1), y0: y5, n: C.iname(top), v: C.nf(tv, 1) }));
    C.take(fig, C.t("td_take", { y: yl, nt: f.n_tax_priced, ne: f.n_ets_priced, ce: C.nf(f.cov_ets, 1), ct: C.nf(f.cov_tax, 1), b: C.nf(f.big3_share, 0) }));
  });

  // ------------------------------------------------------------------ 3. coverage by price band (v1.3, Thinh 2026-12-10)
  // all years at once, no time bar; a yellow-to-red ramp (warmer = higher price) so the bands read apart; hover lights one year.
  var BCOL = ["#f7e3a8", "#efb764", "#dd7a3c", "#b5432c", "#6f2027"], BNONE = "#f6f4ee", BEDGE = "#c9c4b8";
  C.mount("bands", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), Y = W.years, f = C.meta.facts, B = f.bounds.bands, V = W.bands.v, b60 = W.bench[1];
    var order = [4, 3, 2, 1, 0, 5];   // bottom to top: highest price first, no price on top
    var yrs = Y.filter(function (yy) { return yy >= B[0] && yy <= B[1]; }), yl = yrs[yrs.length - 1];
    var rows = yrs.map(function (yy) { var o = { y: yy }; V[yy].forEach(function (v, i) { o["b" + i] = v; }); return o; });
    var stack = d3.stack().keys(order.map(function (i) { return "b" + i; }))(rows);
    var col = function (i) { return i === 5 ? BNONE : BCOL[i]; };
    var h = nar ? 330 : 420, m = { t: 26, r: nar ? 14 : 210, b: 30, l: 40 };
    plot.appendChild(C.key(null, [0, 1, 2, 3, 4, 5].map(function (i) { return { k: "box", c: col(i), s: i === 5 ? BEDGE : null, t: C.t("bd_b" + i) }; })
      .concat([{ k: "line", c: C.INK, t: C.t("bd_benchk", { b: C.nf(b60, 0) }), w: 2 }])));
    var x = d3.scaleBand().domain(yrs).range([m.l, w - m.r]).paddingInner(0.18);
    var y = d3.scaleLinear().domain([0, Math.max(5, d3.max(yrs, function (yy) { return W.cov_total[yy]; }) * 1.08)]).nice().range([h - m.b, m.t]);
    var svg = C.svg(plot, w, h, C.t("bd_y"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v + "%"; }));
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")")
      .call(d3.axisBottom(x).tickValues(yrs.filter(function (yy) { return yy % (nar ? 10 : 5) === 0; })).tickFormat(d3.format("d")).tickSizeOuter(0));
    svg.append("text").attr("x", m.l).attr("y", 12).text(C.t("bd_y"));
    var bw = x.bandwidth();
    var cols = svg.append("g").selectAll("g").data(rows).join("g").attr("transform", function (r) { return "translate(" + x(r.y) + ",0)"; });
    cols.each(function (r, k) {
      var g = d3.select(this);
      stack.forEach(function (sk) {
        var e = sk[k]; if (!(e[1] > e[0])) return;
        g.append("rect").attr("x", 0).attr("width", bw).attr("y", y(e[1])).attr("height", Math.max(0.5, y(e[0]) - y(e[1])))
          .attr("fill", col(+sk.key.slice(1))).attr("stroke", sk.key === "b5" ? BEDGE : "none").attr("stroke-width", 0.6);
      });
      var ab = W.bands.ab60[r.y] || 0;
      if (ab > 0) {
        g.append("line").attr("x1", -1.5).attr("x2", bw + 1.5).attr("y1", y(ab)).attr("y2", y(ab)).attr("stroke", C.PAPER).attr("stroke-width", 4);
        g.append("line").attr("x1", -1.5).attr("x2", bw + 1.5).attr("y1", y(ab)).attr("y2", y(ab)).attr("stroke", C.INK).attr("stroke-width", 2);
      }
    });
    // right-edge labels of the last year (wide screens)
    if (!nar) {
      var ls = [], k1 = rows.length - 1, gLab = svg.append("g");
      stack.forEach(function (sk) { var e = sk[k1]; if (e && e[1] - e[0] > 0.05) ls.push({ y: y((e[0] + e[1]) / 2), py: y((e[0] + e[1]) / 2), c: col(+sk.key.slice(1)), t: C.t("bd_b" + sk.key.slice(1)) + ": " + C.nf(e[1] - e[0], 1) + "%" }); });
      var ab1 = W.bands.ab60[yl] || 0;
      ls.push({ y: y(ab1), py: y(ab1), t: C.t("bd_bench", { b: C.nf(b60, 0), v: C.nf(ab1, 1) }), dash: 1 });
      C.spread(ls, 15, m.t, h - m.b);
      var x1 = w - m.r;
      ls.forEach(function (l) {
        gLab.append("line").attr("x1", x1 + 1).attr("x2", x1 + 8).attr("y1", l.py).attr("y2", l.ly).attr("stroke", l.dash ? C.INK : C.MUTED).attr("stroke-width", l.dash ? 1 : 0.6);
        if (l.c) gLab.append("rect").attr("x", x1 + 11).attr("y", l.ly - 5).attr("width", 10).attr("height", 10).attr("fill", l.c).attr("stroke", l.c === BNONE ? BEDGE : "none");
        gLab.append("text").attr("x", x1 + (l.c ? 25 : 11)).attr("y", l.ly + 4).style("font-size", "12px").style("font-weight", l.dash ? 600 : null).attr("class", "k").text(l.t);
      });
      gLab.append("text").attr("x", x1 + 1).attr("y", y(W.cov_total[yl]) - 8).attr("class", "k").style("font-size", "12px").style("font-weight", 600)
        .text(C.t("bd_tot", { v: C.nf(W.cov_total[yl], 1) }) + " (" + yl + ")");
    }
    // hover: light one column and show its numbers
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b).attr("fill", "transparent")
      .on("pointermove", function (ev) {
        var px = d3.pointer(ev, svg.node())[0], k = Math.max(0, Math.min(yrs.length - 1, Math.floor((px - m.l) / x.step()))), yy = yrs[k], v = V[yy];
        cols.attr("opacity", function (r) { return r.y === yy ? 1 : 0.45; });
        C.tip.show(ev, C.card({ h: String(yy), rows: [4, 3, 2, 1, 0, 5].filter(function (i) { return v[i] > 0; }).map(function (i) { return [C.t("bd_b" + i) + ":", C.nf(v[i], 2) + "%"]; })
          .concat([[C.t("bd_bench", { b: C.nf(b60, 0), v: "" }).replace(/:\s*%?\s*$/, "") + ":", C.nf(W.bands.ab60[yy] || 0, 2) + "%"],
            [C.t("bd_tot", { v: "" }).replace(/:\s*%?\s*$/, "") + ":", C.nf(W.cov_total[yy], 2) + "%"]]), m: [C.t("bd_y")] }));
      }).on("pointerleave", function () { cols.attr("opacity", 1); C.tip.hide(); });
    // title: the last year against ten years earlier
    var v = V[yl], priced = v[0] + v[1] + v[2] + v[3] + v[4], sh = priced > 0 ? 100 * (v[0] + v[1]) / priced : 0;
    var y0 = Math.max(yrs[0], yl - 10), c0 = W.cov_total[y0] || 0, tot = W.cov_total[yl] || 0;
    var r0 = Math.round(10 * c0), r1 = Math.round(10 * tot);
    C.title(fig, y0 < yl && c0 > 0 && r0 !== r1 ? C.t(r1 > r0 ? "bd_title" : "bd_titled", { c0: C.nf(c0, 1), y0: y0, c1: C.nf(tot, 1), y: yl, s: C.nf(sh, 0) }) : C.t("bd_title1", { y: yl, c1: C.nf(tot, 1), s: C.nf(sh, 0) }));
  });
})();
