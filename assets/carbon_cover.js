/* Carbon atlas, cover (version 1.2): C0a price lines with the yearly medians of taxes and trading systems (time bar,
   filter All / Taxes / Trading); C0b stable or volatile: mean price level against the yearly swing of each instrument.
   Text in CP.TX (EN, VI); every number from instruments.json and meta.json. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    lt_title: "In {y}, half of carbon prices were below US$ {m} a tonne; {n} were at US$ 100 or more",
    lt_title0: "In {y}, half of carbon prices were below US$ {m} a tonne; none was at US$ 100 or more",
    lt_titlet: "In {y}, half of carbon taxes were below US$ {m} a tonne; {n} were at US$ 100 or more",
    lt_titlet0: "In {y}, half of carbon taxes were below US$ {m} a tonne; none was at US$ 100 or more",
    lt_titlee: "In {y}, half of trading prices were below US$ {m} a tonne; {n} were at US$ 100 or more",
    lt_titlee0: "In {y}, half of trading prices were below US$ {m} a tonne; none was at US$ 100 or more",
    lt_y: "Price, US$ a tonne (2021 dollars, log scale)", lt_medt: "Median tax", lt_mede: "Median trading price",
    lt_one_t: "One carbon tax", lt_one_e: "One trading system", f_all: "All", f_tax: "Taxes", f_ets: "Trading",
    lt_first100: "{n} passes US$ 100 ({y})", lt_eulow: "EU ETS falls to US$ {v} ({y})", lt_n: "{n} instruments with a price",
    sc_title: "Trading prices swing about {r} times as much as tax rates from year to year",
    sc_x: "Average price over its priced years, US$ a tonne (2021 dollars, log scale)", sc_xs: "Average price, US$ a tonne (2021 dollars, log scale)", sc_y: "Year-to-year price variability (%)",
    sc_med: "Median, {t}: {v}%", sc_tax: "taxes", sc_ets: "trading", sc_avg: "Average price:", sc_sw: "Year-to-year variability:", sc_ny: "Years with a price:",
    sc_take: "The median year-to-year variability is {e}% for {ne} trading systems and {t}% for {nt} taxes with at least five priced years. Among instruments with an average price between US$ 10 and US$ 100, it is {me}% against {mt}%.",
    sc_ann: "{n}: {v}% a year"
  }, {
    lt_title: "Năm {y}, một nửa số giá carbon thấp hơn {m} US$ mỗi tấn; {n} mức giá từ 100 US$ trở lên",
    lt_title0: "Năm {y}, một nửa số giá carbon thấp hơn {m} US$ mỗi tấn; không mức giá nào từ 100 US$ trở lên",
    lt_titlet: "Năm {y}, một nửa số thuế carbon thấp hơn {m} US$ mỗi tấn; {n} mức thuế từ 100 US$ trở lên",
    lt_titlet0: "Năm {y}, một nửa số thuế carbon thấp hơn {m} US$ mỗi tấn; không mức thuế nào từ 100 US$ trở lên",
    lt_titlee: "Năm {y}, một nửa số giá trên thị trường carbon thấp hơn {m} US$ mỗi tấn; {n} mức giá từ 100 US$ trở lên",
    lt_titlee0: "Năm {y}, một nửa số giá trên thị trường carbon thấp hơn {m} US$ mỗi tấn; không mức giá nào từ 100 US$ trở lên",
    lt_y: "Giá, US$ mỗi tấn (USD năm 2021, thang log)", lt_medt: "Trung vị thuế", lt_mede: "Trung vị giá thị trường carbon",
    lt_one_t: "Một thuế carbon", lt_one_e: "Một thị trường carbon", f_all: "Tất cả", f_tax: "Thuế", f_ets: "Thị trường carbon",
    lt_first100: "{n} vượt 100 US$ ({y})", lt_eulow: "EU ETS giảm còn {v} US$ ({y})", lt_n: "{n} công cụ có giá",
    sc_title: "Giá trên thị trường carbon dao động mỗi năm mạnh gấp khoảng {r} lần thuế suất carbon",
    sc_x: "Giá trung bình qua các năm có giá, US$ mỗi tấn (USD năm 2021, thang log)", sc_xs: "Giá trung bình, US$ mỗi tấn (USD 2021, thang log)", sc_y: "Độ dao động giá giữa các năm (%)",
    sc_med: "Trung vị, {t}: {v}%", sc_tax: "thuế", sc_ets: "thị trường carbon", sc_avg: "Giá trung bình:", sc_sw: "Độ dao động giữa các năm:", sc_ny: "Số năm có giá:",
    sc_take: "Độ dao động trung vị giữa các năm là {e}% với {ne} thị trường carbon và {t}% với {nt} thuế có ít nhất năm năm có giá. Trong các công cụ có giá trung bình từ 10 đến 100 US$, con số này là {me}% so với {mt}%.",
    sc_ann: "{n}: {v}% mỗi năm"
  });
  function live(x) { return (x.t === "tax" || x.t === "ets") && !x.same; }
  function lastIdx(a, lo, hi) { for (var i = hi; i >= lo; i--) if (a[i] != null && a[i] > 0) return i; return -1; }

  // ------------------------------------------------------------------ C0a. price lines
  C.mount("lines", ["instruments"], function (fig, W) {
    var Y = W.years, Y0 = Y[0], f = C.meta.facts, B = f.bounds.cover;
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var st = fig._st || (fig._st = { f: C.hs.get("lf") || "all" });
    // filter (bound once)
    var fb = fig.querySelector(".cp-filter");
    C.seg(fb, [["all", C.t("f_all")], ["tax", C.t("f_tax")], ["ets", C.t("f_ets")]], st.f, function (k) {
      st.f = k; C.hs.set("lf", k === "all" ? null : k); paint(true);
    });
    var ins = W.ins.filter(function (x) { return live(x) && x.p.some(function (v) { return v > 0; }); });
    // highlighted: per type the two largest by coverage and the highest price in the last year
    var hi = {};
    ["tax", "ets"].forEach(function (t) {
      var s = ins.filter(function (x) { return x.t === t; });
      s.slice().sort(function (a, b) { return d3.max(b.c || [0]) - d3.max(a.c || [0]); }).slice(0, 2).forEach(function (x) { hi[x.id] = 1; });
      var top = s.filter(function (x) { return !hi[x.id] && x.p[Y.length - 1] > 0; }).sort(function (a, b) { return b.p[Y.length - 1] - a.p[Y.length - 1]; })[0];
      if (top) hi[top.id] = 1;
    });
    var all = []; ins.forEach(function (x) { x.p.forEach(function (v) { if (v > 0) all.push(v); }); });
    var lo = Math.max(0.01, d3.min(all)), mx = d3.max(all);
    var h = nar ? 360 : 460, m = { t: 30, r: nar ? 12 : 168, b: 34, l: 46 };
    var x = d3.scaleLinear().range([m.l, w - m.r]), y = d3.scaleLog().domain([lo * 0.9, mx * 1.15]).range([h - m.b, m.t]);
    var svg = C.svg(plot, w, h, C.t("lt_y"));
    var gGrid = svg.append("g").attr("class", "grid"), gX = svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")");
    gGrid.attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(C.logTicks(lo, mx * 1.15)).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(C.logTicks(lo, mx * 1.15)).tickFormat(C.logFmt));
    svg.append("text").attr("x", m.l).attr("y", 12).text(C.t("lt_y"));
    svg.append("defs").append("clipPath").attr("id", "cp-lt-clip").append("rect").attr("x", m.l - 1).attr("y", 0).attr("width", w - m.l - m.r + 2).attr("height", h);
    var body = svg.append("g").attr("clip-path", "url(#cp-lt-clip)");
    var ln = d3.line().defined(function (v) { return v != null && v > 0; }).x(function (v, i) { return x(Y0 + i); }).y(function (v) { return y(v); });
    var paths = body.append("g").selectAll("path").data(ins).join("path").attr("fill", "none").attr("stroke", function (d) { return C.KEY[d.t]; })
      .attr("stroke-width", function (d) { return hi[d.id] ? 1.6 : 1; }).attr("stroke-opacity", function (d) { return hi[d.id] ? 0.85 : 0.22; });
    // yearly medians, drawn where at least three instruments of the type had a price
    var meds = ["tax", "ets"].map(function (t) { return { t: t, v: W.med[t].map(function (v, i) { return W.nmed[t][i] >= 3 ? v : null; }) }; });
    var mpaths = body.append("g").selectAll("path").data(meds).join("path").attr("fill", "none").attr("stroke", function (d) { return C.KEY[d.t]; })
      .attr("stroke-width", 3).attr("stroke-linejoin", "round");
    mpaths.clone(true).lower().attr("stroke", C.PAPER).attr("stroke-width", 6).attr("class", "cp-mhalo");
    var halo = body.selectAll(".cp-mhalo");
    var gLab = svg.append("g"), gAnn = svg.append("g"), gCur = svg.append("g");
    var curLine = gCur.append("line").attr("class", "cp-yline").attr("y1", m.t - 6).attr("y2", h - m.b);
    var curTxt = gCur.append("text").attr("class", "cp-ylab").attr("y", m.t - 10).attr("text-anchor", "middle");
    var curDots = gCur.append("g");
    // annotations from the data: first instrument at or above US$ 100; lowest EU ETS price after its first year
    var ann = [];
    var f100 = null;
    ins.forEach(function (d) { var i = d.p.findIndex(function (v) { return v >= 100; }); if (i >= 0 && (!f100 || i < f100.i)) f100 = { d: d, i: i }; });
    if (f100) ann.push({ yr: Y0 + f100.i, v: f100.d.p[f100.i], txt: function () { return C.t("lt_first100", { n: C.iname(f100.d), y: Y0 + f100.i }); }, dy: -1 });
    var eu = ins.filter(function (d) { return d.id === "ETS_EU"; })[0];
    if (eu) {
      var j0 = eu.p.findIndex(function (v) { return v > 0; }), jm = -1;
      eu.p.forEach(function (v, i) { if (i > j0 && v > 0 && (jm < 0 || v < eu.p[jm])) jm = i; });
      if (jm > 0) ann.push({ yr: Y0 + jm, v: eu.p[jm], txt: function () { return C.t("lt_eulow", { v: C.price(eu.p[jm]), y: Y0 + jm }); }, dy: 1 });
    }
    var hovered = null;
    function vis(d) { return st.f === "all" || d.t === st.f; }
    function paint(anim) {
      var s = fig._tb.lines.st, t = anim ? d3.transition().duration(C.dur(450)) : null;
      function ap(q) { return t ? q.transition(t) : q; }
      x.domain([s.a, s.b === s.a ? s.a + 1 : s.b]);
      ap(gX).call(d3.axisBottom(x).ticks(nar ? 4 : Math.min(10, s.b - s.a)).tickFormat(d3.format("d")).tickSizeOuter(0));
      ap(paths).attr("d", function (d) { return ln(d.p); });
      // phones get a simpler chart: only the highlighted instruments besides the medians
      paths.attr("display", function (d) { return vis(d) && (!nar || hi[d.id] || d === hovered) ? null : "none"; })
        .attr("stroke-opacity", function (d) { return hovered ? (d === hovered ? 1 : 0.06) : (hi[d.id] ? 0.85 : 0.22); })
        .attr("stroke-width", function (d) { return d === hovered ? 2.4 : hi[d.id] ? 1.6 : 1; });
      if (hovered) paths.filter(function (d) { return d === hovered; }).raise();
      ap(mpaths).attr("d", function (d) { return ln(d.v); });
      ap(halo).attr("d", function (d) { return ln(d.v); });
      mpaths.attr("display", function (d) { return vis(d) ? null : "none"; }).attr("stroke-opacity", hovered ? 0.35 : 1);
      halo.attr("display", function (d) { return vis(d) ? null : "none"; });
      // labels at the right ends: medians and the highlighted instruments (fewer on phones)
      gLab.selectAll("*").remove();
      var i0 = s.a - Y0, i1 = s.b - Y0, labs = [];
      meds.forEach(function (q) {
        if (!vis(q)) return; var i = lastIdx(q.v, i0, i1);
        if (i >= 0) labs.push({ y: y(q.v[i]), px: x(Y0 + i), py: y(q.v[i]), t: C.t(q.t === "tax" ? "lt_medt" : "lt_mede") + (Y0 + i === s.y ? ": US$ " + C.price(q.v[i]) : ""), c: C.KEY[q.t], b: 1 });
      });
      if (!nar) ins.forEach(function (d) {
        if (!hi[d.id] || !vis(d)) return; var i = lastIdx(d.p, i0, i1);
        if (i >= 0) labs.push({ y: y(d.p[i]), px: x(Y0 + i), py: y(d.p[i]), t: C.iname(d), c: C.KEY[d.t] });
      });
      if (!nar) {
        C.spread(labs, 13, m.t, h - m.b);
        labs.forEach(function (l) {
          gLab.append("line").attr("x1", l.px + 3).attr("x2", w - m.r + 6).attr("y1", l.py).attr("y2", l.ly).attr("stroke", l.c).attr("stroke-width", 0.6).attr("stroke-opacity", 0.7);
          gLab.append("text").attr("x", w - m.r + 9).attr("y", l.ly + 4).attr("class", l.b ? "k" : null).style("font-size", "11px").style("font-weight", l.b ? 500 : null)
            .attr("fill", l.c).text(l.t);
        });
      }   // phones: the key names the medians; their values sit at the year line
      // annotations inside the shown years
      gAnn.selectAll("*").remove();
      if (!nar) ann.forEach(function (a) {
        if (a.yr < s.a || a.yr > s.b) return;
        var ax = x(a.yr), ay = y(a.v), ty = ay + a.dy * 34;
        ty = Math.max(m.t + 8, Math.min(h - m.b - 6, ty));
        gAnn.append("line").attr("x1", ax).attr("x2", ax).attr("y1", ay + a.dy * 4).attr("y2", ty - a.dy * 10).attr("stroke", C.MUTED).attr("stroke-width", 0.7);
        gAnn.append("circle").attr("cx", ax).attr("cy", ay).attr("r", 2.5).attr("fill", "none").attr("stroke", C.INK);
        var anchor = ax > (w - m.r) * 0.8 ? "end" : ax < m.l + 80 ? "start" : "middle";
        gAnn.append("text").attr("x", ax).attr("y", ty + (a.dy > 0 ? 4 : -2)).attr("text-anchor", anchor).attr("class", "k halo cp-ann").text(a.txt());
      });
      // the year shown: a thin line, the medians' values
      var cx = x(s.y);
      ap(curLine).attr("x1", cx).attr("x2", cx);
      curTxt.text(s.y).attr("text-anchor", cx > w - 24 ? "end" : "middle"); ap(curTxt).attr("x", cx);
      curDots.selectAll("*").remove();
      var yi = s.y - Y0, vs = [];
      meds.forEach(function (q) { if (vis(q) && q.v[yi] > 0) vs.push({ y: y(q.v[yi]), py: y(q.v[yi]), v: q.v[yi], c: C.KEY[q.t] }); });
      C.spread(vs, 14);
      vs.forEach(function (q) {
        curDots.append("circle").attr("cx", cx).attr("cy", q.py).attr("r", 3.5).attr("fill", q.c).attr("stroke", C.PAPER);
        if (s.y === s.b && !nar) return;   // the value is in the label at the right end
        var right = cx < w - m.r - 70;
        curDots.append("text").attr("x", cx + (right ? 7 : -7)).attr("y", q.ly + 4).attr("text-anchor", right ? "start" : "end").attr("class", "halo").style("font-size", "11px")
          .style("font-weight", 500).attr("fill", q.c).text("US$ " + C.price(q.v));
      });
      // title from the data at the year shown
      var arr = ins.filter(vis).map(function (d) { return d.p[yi]; }).filter(function (v) { return v > 0; });
      var md = st.f === "all" ? W.med.all[yi] : W.med[st.f][yi], n100 = arr.filter(function (v) { return v >= 100; }).length;
      var suf = st.f === "tax" ? "t" : st.f === "ets" ? "e" : "";
      C.title(fig, md == null ? C.t("lt_n", { n: 0 }) : C.t("lt_title" + suf + (n100 ? "" : "0"), { y: s.y, m: C.price(md), n: n100 }));
    }
    // hover: the line nearest to the pointer at the pointer's year
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b).attr("fill", "transparent")
      .on("pointermove", function (ev) {
        var pt = d3.pointer(ev, svg.node()), yr = Math.round(x.invert(pt[0])), i = yr - Y0, best = null, bd = 28;
        ins.forEach(function (d) { if (!vis(d) || !(d.p[i] > 0)) return; var dd = Math.abs(y(d.p[i]) - pt[1]); if (dd < bd) { bd = dd; best = d; } });
        if (best !== hovered) { hovered = best; paint(false); }
        if (best) C.tip.show(ev, C.insCard(best, i, null, Y0)); else C.tip.hide();
      })
      .on("pointerleave", function () { hovered = null; paint(false); C.tip.hide(); });
    var key = C.key(null, [{ k: "line", c: C.KEY.tax, t: C.t("lt_one_t"), w: 1, o: 0.5 }, { k: "line", c: C.KEY.ets, t: C.t("lt_one_e"), w: 1, o: 0.5 },
      { k: "line", c: C.KEY.tax, t: C.t("lt_medt"), w: 3 }, { k: "line", c: C.KEY.ets, t: C.t("lt_mede"), w: 3 }]);
    plot.insertBefore(key, plot.firstChild);
    C.timebar(fig, { id: "lines", min: B[0], max: B[1], since: 2005, onChange: function (s, why) { paint(why !== "play" && why !== "y"); } });
    paint(false);
  });

  // ------------------------------------------------------------------ C0b. stable or volatile
  C.mount("swing", ["instruments"], function (fig, W) {
    var f = C.meta.facts, plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var pts = W.ins.filter(function (x) { return live(x) && x.ny >= 5 && x.vol != null; }).map(function (x) { return { d: x, x: x.pm, y: 100 * x.vol }; });
    var h = nar ? 340 : 420, m = { t: 26, r: nar ? 14 : 24, b: 40, l: 46 };
    var xd = [d3.min(pts, function (p) { return p.x; }) * 0.8, d3.max(pts, function (p) { return p.x; }) * 1.25];
    var x = d3.scaleLog().domain(xd).range([m.l, w - m.r]), y = d3.scaleLinear().domain([0, d3.max(pts, function (p) { return p.y; }) * 1.08]).nice().range([h - m.b, m.t]);
    var svg = C.svg(plot, w, h, C.t("sc_y"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v + "%"; }));
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).tickValues(C.logTicks(xd[0], xd[1])).tickFormat(C.logFmt).tickSizeOuter(0));
    svg.append("text").attr("x", nar ? 0 : w - m.r).attr("y", h - 4).attr("text-anchor", nar ? "start" : "end").style("font-size", nar ? "10.5px" : null).text(C.t(nar ? "sc_xs" : "sc_x"));
    svg.append("text").attr("x", m.l).attr("y", 12).text(C.t("sc_y"));
    // medians of each type: dashed lines with labels
    [["tax", f.v5_tax], ["ets", f.v5_ets]].forEach(function (q) {
      svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(q[1])).attr("y2", y(q[1])).attr("stroke", C.KEY[q[0]]).attr("stroke-dasharray", "5 4").attr("stroke-width", 1.2);
      if (!nar) svg.append("text").attr("x", m.l + 40).attr("y", y(q[1]) - 5).attr("class", "halo").style("font-size", "11px").style("font-weight", 500)
        .attr("fill", C.KEY[q[0]]).text(C.t("sc_med", { t: C.t(q[0] === "tax" ? "sc_tax" : "sc_ets"), v: C.nf(q[1], 0) }));
    });
    var dots = svg.append("g").selectAll("circle").data(pts).join("circle").attr("cx", function (p) { return x(p.x); }).attr("cy", function (p) { return y(p.y); })
      .attr("tabindex", 0).attr("aria-label", function (p) { return p.d.n; });
    dots.each(function (p) { C.mark(d3.select(this), p.d.t, nar ? 4 : 5); });
    // labels: per type the largest swing, the highest average price and the largest coverage
    var lab = {};
    ["tax", "ets"].forEach(function (t) {
      var s = pts.filter(function (p) { return p.d.t === t; });
      [function (p) { return p.y; }, function (p) { return p.x; }, function (p) { return d3.max(p.d.c || [0]); }].forEach(function (fn) {
        var b = s.slice().sort(function (a, c) { return fn(c) - fn(a); })[0]; if (b) lab[b.d.id] = b;
      });
    });
    var placed = [];
    Object.keys(lab).map(function (k) { return lab[k]; }).sort(function (a, b) { return b.y - a.y; }).forEach(function (p) {
      var nm = C.iname(p.d), px = x(p.x), py = y(p.y), tw = nm.length * 6.4, right = px + 9 + tw < w - m.r;
      var x0 = right ? px + 8 : px - 8 - tw, bb = { x0: x0, x1: x0 + tw, y0: py - 9, y1: py + 4 };
      if (nar && placed.length >= 2) return;   // phones: the two highest only
      if (placed.some(function (q) { return bb.x0 < q.x1 && q.x0 < bb.x1 && bb.y0 < q.y1 && q.y0 < bb.y1; })) return;
      placed.push(bb);
      svg.append("text").attr("x", right ? px + 8 : px - 8).attr("y", py + 4).attr("text-anchor", right ? "start" : "end").attr("class", "k halo").style("font-size", "11px").text(nm);
    });
    dots.on("pointerenter", function (ev, p) { dots.attr("opacity", function (q) { return q === p ? 1 : 0.25; }); })
      .on("pointerleave", function () { dots.attr("opacity", 1); });
    C.hover(dots, function (p) {
      return C.card({ h: C.iname(p.d) + " · " + C.jname(p.d), sw: C.KEY[p.d.t], rows: [[C.t("sc_avg"), C.t("usd21", { v: C.price(p.x) })],
        [C.t("sc_sw"), C.nf(p.y, 0) + "%"], [C.t("sc_ny"), String(p.d.ny)]] });
    });
    var key = C.key(null, [{ k: "dot", t: C.t("tax"), t2: "tax" }, { k: "ring", t: C.t("ets") },
      { k: "dash", c: C.KEY.tax, t: C.t("sc_med", { t: C.t("sc_tax"), v: C.nf(f.v5_tax, 0) }) }, { k: "dash", c: C.KEY.ets, t: C.t("sc_med", { t: C.t("sc_ets"), v: C.nf(f.v5_ets, 0) }) }]);
    plot.insertBefore(key, plot.firstChild);
    C.title(fig, C.t("sc_title", { r: C.nf(f.v5_ratio, 1) }));
    C.take(fig, C.t("sc_take", { e: C.nf(f.v5_ets, 0), ne: f.v5_ne, t: C.nf(f.v5_tax, 0), nt: f.v5_nt, me: C.nf(f.v5m_ets, 0), mt: C.nf(f.v5m_tax, 0) }));
  });
})();
