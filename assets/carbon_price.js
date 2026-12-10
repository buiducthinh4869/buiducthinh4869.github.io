/* Carbon atlas: Act II (5 OECD waterfall, 6 free permits); shares C.opt, C.seg, C.axisTitle with carbon_species.js. Text in CP.TX (EN, VI); all numbers from the JSON files. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    FUETAX: "Fuel excise tax", CARBTAX: "Carbon tax", MPERPRI: "Permit price", SUBSID: "Fossil fuel subsidy", NETECR: "Net effective carbon rate",
    ENE: "All energy use", ELEC: "Electricity", INDUSTRY: "Industry", ROAD: "Road transport", OFFROAD: "Off-road transport", RESCOM: "Buildings",
    AGRIFISH: "Agriculture and fishing", FUETAX_s: "Fuel tax", CARBTAX_s: "Carbon tax", MPERPRI_s: "Permits", SUBSID_s: "Subsidy", NETECR_s: "Net rate",
    eur: "€{v} a tonne", wf_y: "Euros per tonne of CO₂ (2023 prices)",
    wf_take: "In {y}, fuel excise taxes were larger than carbon taxes and permit prices together in {n} of {m} country-sectors. In {neg} the net rate was below zero.",
    wf_strip: "Net effective carbon rate, {s}, {y}, all countries (click a dot to choose a country)",
    wf_none: "No OECD data for this country, sector and year.",
    fr_take: "In {y}, in the median country, electricity paid on average {e}% of the permit price after free permits. In industry the figure was {i}%.",
    fr_mk: "Permit price", fr_av: "Average price paid after free permits", fr_share: "Average paid: {v}% of the permit price",
    fr_none: "No permit price in this sector.",
    wf_title: "{c}, {s}, {y}: a net rate of €{n} a tonne, of which €{x} from explicit carbon prices and €{f} from fuel taxes",
    wf_titlesub: "; subsidies take off €{v}", wf_key: "Each bar adds to (or takes from) the one before; the last bar is the total.",
    fr_title: "In {y}, the median country's {s} paid on average {v}% of the permit price after free permits",
    fr_paid: "% paid", fr_n: "{n} countries"
  }, {
    FUETAX: "Thuế tiêu thụ nhiên liệu", CARBTAX: "Thuế carbon", MPERPRI: "Giá giấy phép", SUBSID: "Trợ giá nhiên liệu hóa thạch",
    NETECR: "Giá carbon hiệu dụng ròng", ENE: "Toàn bộ năng lượng", ELEC: "Điện", INDUSTRY: "Công nghiệp", ROAD: "Giao thông đường bộ",
    OFFROAD: "Giao thông ngoài đường bộ", RESCOM: "Nhà ở và thương mại", AGRIFISH: "Nông nghiệp và thủy sản", FUETAX_s: "Thuế nhiên liệu", CARBTAX_s: "Thuế carbon", MPERPRI_s: "Giấy phép", SUBSID_s: "Trợ giá", NETECR_s: "Giá ròng",
    eur: "{v} euro mỗi tấn",
    wf_y: "Euro mỗi tấn CO₂ (giá năm 2023)",
    wf_take: "Năm {y}, thuế tiêu thụ nhiên liệu lớn hơn tổng thuế carbon và giá giấy phép ở {n} trong {m} cặp nước và ngành. Ở {neg} cặp, giá ròng thấp hơn 0.",
    wf_strip: "Giá carbon hiệu dụng ròng, {s}, {y}, mọi nước (bấm vào một chấm để chọn nước)",
    wf_none: "OECD không có dữ liệu cho nước, ngành và năm này.",
    fr_take: "Năm {y}, ở nước trung vị, ngành điện trả trung bình {e}% giá giấy phép sau khi tính hạn ngạch miễn phí. Trong công nghiệp, con số này là {i}%.",
    fr_mk: "Giá giấy phép", fr_av: "Giá trung bình thực trả sau hạn ngạch miễn phí", fr_share: "Trả trung bình: {v}% giá giấy phép",
    fr_none: "Ngành này không có giá giấy phép.",
    wf_title: "{c}, {s}, {y}: giá ròng {n} euro mỗi tấn, trong đó {x} euro từ giá carbon chính thức và {f} euro từ thuế nhiên liệu",
    wf_titlesub: "; trợ giá trừ đi {v} euro", wf_key: "Mỗi cột cộng thêm (hoặc trừ đi) vào cột trước; cột cuối là tổng.",
    fr_title: "Năm {y}, ngành {s} của nước trung vị trả trung bình {v}% giá giấy phép sau khi tính hạn ngạch miễn phí",
    fr_paid: "% trả", fr_n: "{n} nước"
  });
  var MCOL = { FUETAX: "#b7b2a6", CARBTAX: C.KEY.tax, MPERPRI: C.KEY.ets, SUBSID: "#9b5b4e", NETECR: C.INK };
  var opt = C.opt, seg = C.seg, axisTitle = C.axisTitle;
  function fit(el, wd) {   // shorten a label with an ellipsis to fit a width
    var s = el.textContent;
    while (s.length > 3 && el.getComputedTextLength() > wd) { s = s.slice(0, -1); el.textContent = s.replace(/\s+$/, "") + "…"; }
  }
  function oname(O, k) { return C.meta.names[k] ? C.name(k) : (O.names[k] || k); }


  // ------------------------------------------------------------------ 5. OECD waterfall
  C.mount("waterfall", ["oecd"], function (fig, O) {
    var f = C.meta.facts;
    var st = fig._st || (fig._st = { c: O.c.DEU ? "DEU" : Object.keys(O.c)[0], s: "ENE", y: String(f.oecd_year) });
    var cs = Object.keys(O.c).sort(function (a, b) { return oname(O, a).localeCompare(oname(O, b)); });
    opt(fig.querySelector("#cp-wf-c"), cs.map(function (k) { return [k, oname(O, k)]; }), st.c);
    opt(fig.querySelector("#cp-wf-s"), O.sectors.map(function (s) { return [s, C.t(s)]; }), st.s);
    var tb = C.timebar(fig, { id: "wf", min: O.years[0], max: O.years[O.years.length - 1], years: O.years.map(Number), y: +f.oecd_year,
      onChange: function (s2) { st.y = String(s2.y); fig._draw(); } });
    st.y = String(tb.st.y);
    if (!fig._bound) {
      fig._bound = true;
      fig.querySelector("#cp-wf-c").addEventListener("change", function (e) { st.c = e.target.value; fig._draw(); });
      fig.querySelector("#cp-wf-s").addEventListener("change", function (e) { st.s = e.target.value; fig._draw(); });
    }
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    function val(c, s, y) { var q = O.c[c] && O.c[c][s] && O.c[c][s][y]; return q || null; }
    function draw() {
      plot.textContent = "";
      fig.querySelector("#cp-wf-c").value = st.c;
      var v = val(st.c, st.s, st.y), h = nar ? 250 : 300, m = { t: 26, r: 10, b: nar ? 40 : 30, l: 44 };
      plot.appendChild(C.key(null, ["FUETAX", "CARBTAX", "MPERPRI", "SUBSID", "NETECR"].map(function (k) { return { k: "box", c: MCOL[k], t: C.t(k) }; })
        .concat([{ k: "text", t: C.t("wf_key") }])));
      if (!v) { plot.appendChild(C.el("p", "cp-src", C.t("wf_none"))); C.title(fig, C.t("wf_none")); }
      else {
        var steps = [], run = 0;
        ["FUETAX", "CARBTAX", "MPERPRI", "SUBSID"].forEach(function (k, i) { var a = run; run += v[i]; steps.push({ k: k, a: a, b: run, v: v[i] }); });
        steps.push({ k: "NETECR", a: 0, b: v[4], v: v[4], tot: 1 });
        var lo = Math.min(0, d3.min(steps, function (d) { return Math.min(d.a, d.b); })), hi = Math.max(1, d3.max(steps, function (d) { return Math.max(d.a, d.b); }));
        var x = d3.scaleBand().domain(steps.map(function (d) { return d.k; })).range([m.l, w - m.r]).padding(0.28);
        var y = d3.scaleLinear().domain([lo, hi * 1.12]).nice().range([h - m.b, m.t]);
        var svg = C.svg(plot, w, h, C.t("NETECR"));
        svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
        svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5));
        svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", C.INK).attr("stroke-width", 0.8);
        var g = svg.append("g").selectAll("g").data(steps).join("g").attr("tabindex", 0).attr("aria-label", function (d) { return C.t(d.k) + ": " + C.nf(d.v, 1); });
        g.append("rect").attr("x", function (d) { return x(d.k); }).attr("width", x.bandwidth())
          .attr("y", function (d) { return y(Math.max(d.a, d.b)); }).attr("height", function (d) { return Math.max(d.v ? 1 : 0, Math.abs(y(d.a) - y(d.b))); })
          .attr("fill", function (d) { return MCOL[d.k]; });
        g.filter(function (d) { return !d.tot; }).append("line").attr("x1", function (d) { return x(d.k) + x.bandwidth(); }).attr("x2", function (d) { return x(d.k) + x.step(); })
          .attr("y1", function (d) { return y(d.b); }).attr("y2", function (d) { return y(d.b); }).attr("stroke", C.MUTED).attr("stroke-dasharray", "2 2");
        g.append("text").attr("x", function (d) { return x(d.k) + x.bandwidth() / 2; }).attr("y", function (d) { return y(Math.max(d.a, d.b)) - 5; })
          .attr("text-anchor", "middle").attr("class", "k").text(function (d) { return (d.v < 0 ? "−" : d.tot ? "" : "+") + "€" + C.nf(Math.abs(d.v), 1); });
        svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).tickSize(0).tickFormat(function (k) { return C.t(nar ? k + "_s" : k); }))
          .call(function (s) { s.select(".domain").remove(); if (nar) s.selectAll("text").call(wrap, x.bandwidth() + 6); });
        axisTitle(svg, m.l + 4, m.t - 8, C.t("wf_y"));
        g.on("pointerenter.dim", function (ev, d) { g.attr("opacity", function (q) { return q === d ? 1 : 0.35; }); }).on("pointerleave.dim", function () { g.attr("opacity", 1); });
        C.hover(g, function (d) { return C.card({ h: oname(O, st.c) + " · " + C.t(st.s) + " · " + st.y, sw: MCOL[d.k], rows: [[C.t(d.k) + ":", C.t("eur", { v: C.nf(d.v, 2) })]] }); });
        C.title(fig, C.t("wf_title", { c: oname(O, st.c), s: C.t(st.s).toLowerCase(), y: st.y, n: C.nf(v[4], 1), x: C.nf(v[1] + v[2], 1), f: C.nf(v[0], 1) })
          + (v[3] < -0.05 ? C.t("wf_titlesub", { v: C.nf(-v[3], 1) }) : ""));
      }
      strip();
    }
    function strip() {   // every country's net rate for the sector and year
      var pts = cs.map(function (c) { var q = val(c, st.s, st.y); return q ? { c: c, v: q[4] } : null; }).filter(Boolean);
      if (!pts.length) return;
      // v1.3 (Thinh, 2026-12-10): a beeswarm with larger dots, coloured by the rate, as the storm timeline
      var r0 = nar ? 5 : 6.5, h = nar ? 140 : 160, m = { t: 16, r: 14, b: 26, l: 14 };
      var x = d3.scaleLinear().domain(d3.extent(pts.map(function (p) { return p.v; }).concat([0]))).nice().range([m.l + r0, w - m.r - r0]);
      var SC = [0, 30, 60, 120], RC = ["#e2cfa6", "#c49a62", "#9c6a3c", "#5f3522"], NEG = "#8496ad";
      var colr = function (v) { if (v < 0) return NEG; var i = 0; while (i < SC.length - 1 && v >= SC[i + 1]) i++; return RC[i]; };
      plot.appendChild(C.el("p", "cp-src cp-strip-t", C.t("wf_strip", { s: C.t(st.s), y: st.y })));
      plot.appendChild(C.key(null, [{ k: "filled", c: NEG, t: C.vi() ? "Âm (trợ giá lớn hơn thuế)" : "Below zero (subsidy above taxes)" }, { k: "filled", c: RC[0], t: "€ 0–30" },
        { k: "filled", c: RC[1], t: "€ 30–60" }, { k: "filled", c: RC[2], t: "€ 60–120" }, { k: "filled", c: RC[3], t: C.vi() ? "Từ € 120" : "€ 120 or more" }], "cp-key-sm"));
      var svg = C.svg(plot, w, h, C.t("wf_strip", { s: C.t(st.s), y: st.y }));
      var cy = m.t + (h - m.t - m.b) / 2;
      svg.append("g").attr("class", "grid").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 8).tickSize(-(h - m.t - m.b)).tickFormat("")).select(".domain").remove();
      svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t - 4).attr("y2", h - m.b).attr("stroke", C.MUTED).attr("stroke-width", 1);
      [60].forEach(function (b) { if (x.domain()[1] > b) {
        svg.append("line").attr("x1", x(b)).attr("x2", x(b)).attr("y1", m.t - 4).attr("y2", h - m.b).attr("stroke", C.INK).attr("stroke-dasharray", "4 3").attr("stroke-opacity", 0.55);
        svg.append("text").attr("x", x(b) + 4).attr("y", m.t + 4).attr("class", "k").style("font-size", "11px").text(C.vi() ? "Mốc OECD € 60" : "OECD € 60 benchmark"); } });
      svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 8).tickFormat(function (v) { return "€ " + v; }).tickSizeOuter(0));
      var nodes = pts.map(function (p) { return { p: p, x: x(p.v), y: cy, r: p.c === st.c ? r0 + 2.5 : r0 }; });
      var sim = d3.forceSimulation(nodes).force("x", d3.forceX(function (n) { return x(n.p.v); }).strength(1)).force("y", d3.forceY(cy).strength(0.06))
        .force("c", d3.forceCollide(function (n) { return n.r + 0.8; })).stop();
      for (var i = 0; i < 220; i++) sim.tick();
      nodes.forEach(function (n) { n.y = Math.max(m.t + n.r, Math.min(h - m.b - n.r - 2, n.y)); });
      var dots = svg.append("g").selectAll("circle").data(nodes).join("circle").attr("cx", function (n) { return n.x; }).attr("cy", function (n) { return n.y; })
        .attr("r", function (n) { return n.r; }).attr("fill", function (n) { return colr(n.p.v); })
        .attr("stroke", function (n) { return n.p.c === st.c ? C.INK : C.PAPER; }).attr("stroke-width", function (n) { return n.p.c === st.c ? 2.2 : 1.2; })
        .attr("tabindex", 0).attr("aria-label", function (n) { return oname(O, n.p.c); }).style("cursor", "pointer");
      dots.filter(function (n) { return n.p.c === st.c; }).raise();
      // names: the chosen country, the lowest and the highest
      var srt = nodes.slice().sort(function (a2, b2) { return a2.p.v - b2.p.v; }), lab = [nodes.find(function (n) { return n.p.c === st.c; })].concat(nar ? [] : [srt[0], srt[srt.length - 1]]);   // phones: the chosen country only
      var seen = {};
      lab.forEach(function (n, k) {
        if (!n || seen[n.p.c]) return; seen[n.p.c] = 1;
        var right = n.x < w * 0.75, t = oname(O, n.p.c) + " " + C.nf(n.p.v, 0);
        svg.append("text").attr("x", n.x + (right ? n.r + 4 : -n.r - 4)).attr("y", n.y - n.r - 2).attr("text-anchor", right ? "start" : "end")
          .attr("class", "k halo").style("font-size", "12px").style("font-weight", k ? 400 : 600).text(t);
      });
      C.hover(dots, function (n) { return C.card({ h: oname(O, n.p.c), sw: colr(n.p.v), rows: [[C.t("NETECR") + ":", C.t("eur", { v: C.nf(n.p.v, 1) })]] }); });
      dots = dots.each(function (n) { n.c = n.p.c; });
      dots.on("click", function (ev, n) { st.c = n.p.c; draw(); }).on("keydown", function (ev, n) { if (ev.key === "Enter") { st.c = n.p.c; draw(); } });
    }
    fig._draw = draw;
    draw();
    C.take(fig, C.t("wf_take", { y: f.oecd_year, n: f.oecd_fuel_bigger, m: f.oecd_n, neg: f.oecd_neg }));
  });
  function wrap(texts, width) {   // break axis labels on spaces
    texts.each(function () {
      var t = d3.select(this), words = t.text().split(" "), line = [], tsp = t.text(null).append("tspan").attr("x", 0).attr("dy", "0.9em"), k = 0;
      words.forEach(function (wd) {
        line.push(wd); tsp.text(line.join(" "));
        if (tsp.node().getComputedTextLength() > width && line.length > 1) { line.pop(); tsp.text(line.join(" ")); line = [wd]; k++; tsp = t.append("tspan").attr("x", 0).attr("dy", "1.1em").text(wd); }
      });
    });
  }

  // ------------------------------------------------------------------ 6. free permits: dumbbells
  C.mount("free", ["oecd"], function (fig, O) {
    var f = C.meta.facts, M = O.measures.indexOf("MPERPRI"), A = O.measures.indexOf("AVPERPRI"), Y;
    var tb = C.timebar(fig, { id: "fr", min: O.years[0], max: O.years[O.years.length - 1], years: O.years.map(Number), y: +f.oecd_year,
      onChange: function () { fig._draw(); } });
    var secs = O.sectors.filter(function (s) { return Object.keys(O.c).some(function (c) { return O.years.some(function (yy) { var q = O.c[c][s] && O.c[c][s][yy]; return q && q[M] > 1; }); }); });
    var st = fig._st || (fig._st = { s: secs.indexOf("INDUSTRY") >= 0 ? "INDUSTRY" : secs[0] });
    seg(fig.querySelector("#cp-fr-s"), secs.map(function (s) { return [s, C.t(s)]; }), st.s, function (s) { st.s = s; draw(); });
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    function draw() {
      plot.textContent = ""; Y = String(tb.st.y);
      plot.appendChild(C.key(null, [{ k: "open", c: C.KEY.ets, t: C.t("fr_mk") }, { k: "filled", c: C.KEY.ets, t: C.t("fr_av") }]));
      var rows = Object.keys(O.c).map(function (c) { var q = O.c[c][st.s] && O.c[c][st.s][Y]; return q && q[M] > 1 ? { c: c, m: q[M], a: Math.min(q[A] || 0, q[M]) } : null; })
        .filter(Boolean).sort(function (p, q) { return q.m - p.m || q.a - p.a; });
      if (!rows.length) { plot.appendChild(C.el("p", "cp-src", C.t("fr_none"))); C.title(fig, C.t("fr_none")); return; }
      var rh = 17, m = { t: 26, r: nar ? 46 : 64, b: 28, l: nar ? 96 : 150 }, h = m.t + rh * rows.length + m.b;
      var x = d3.scaleLinear().domain([0, d3.max(rows, function (r) { return r.m; }) * 1.05]).nice().range([m.l, w - m.r]);
      var svg = C.svg(plot, w, h, C.t("fr_mk"));
      svg.append("g").attr("class", "grid").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 8).tickSize(-(h - m.t - m.b)).tickFormat("")).select(".domain").remove();
      svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 8).tickSizeOuter(0));
      axisTitle(svg, m.l, m.t - 10, C.t("wf_y"));
      axisTitle(svg, w - 2, m.t - 10, C.t("fr_paid"), "end").attr("class", "k").style("font-weight", 500);
      var g = svg.append("g").selectAll("g").data(rows).join("g").attr("transform", function (r, i) { return "translate(0," + (m.t + rh * (i + 0.5)) + ")"; })
        .attr("tabindex", 0).attr("aria-label", function (r) { return oname(O, r.c); });
      g.append("rect").attr("x", 0).attr("y", -rh / 2).attr("width", w).attr("height", rh).attr("fill", "transparent");
      g.append("text").attr("x", m.l - 8).attr("y", 4).attr("text-anchor", "end").attr("class", "k").style("font-size", "11px").text(function (r) { return oname(O, r.c); }).each(function () { fit(this, m.l - 12); });
      g.append("line").attr("x1", function (r) { return x(r.a); }).attr("x2", function (r) { return x(r.m); }).attr("stroke", C.KEY.ets).attr("stroke-opacity", 0.5).attr("stroke-width", 2);
      g.append("circle").attr("cx", function (r) { return x(r.m); }).attr("r", 4.5).attr("fill", C.PAPER).attr("stroke", C.KEY.ets).attr("stroke-width", 1.6);
      g.append("circle").attr("cx", function (r) { return x(r.a); }).attr("r", 4.5).attr("fill", C.KEY.ets);
      g.append("text").attr("x", w - 2).attr("y", 4).attr("text-anchor", "end").attr("class", "k").style("font-size", "11px").style("font-variant-numeric", "tabular-nums")
        .text(function (r) { return C.nf(100 * r.a / r.m, 0) + "%"; });
      g.on("pointerenter.dim", function (ev, r) { g.attr("opacity", function (q) { return q === r ? 1 : 0.35; }); }).on("pointerleave.dim", function () { g.attr("opacity", 1); });
      C.hover(g, function (r) {
        return C.card({ h: oname(O, r.c) + " · " + C.t(st.s) + " · " + Y, sw: C.KEY.ets, rows: [[C.t("fr_mk") + ":", C.t("eur", { v: C.nf(r.m, 1) })],
          [C.t("fr_av") + ":", C.t("eur", { v: C.nf(r.a, 1) })]], m: [C.t("fr_share", { v: C.nf(100 * r.a / r.m, 0) })] });
      });
      C.title(fig, C.t("fr_title", { y: Y, s: C.t(st.s).toLowerCase(), v: C.nf(100 * d3.median(rows, function (r) { return r.a / r.m; }), 0) }));
    }
    fig._draw = draw;
    draw();
    C.take(fig, C.t("fr_take", { y: f.oecd_year, e: f.ratio_elec, i: f.ratio_ind }));
  });

})();
