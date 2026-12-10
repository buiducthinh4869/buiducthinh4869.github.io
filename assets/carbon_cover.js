/* Carbon atlas, cover (version 1.2): C0a price lines with the yearly medians of taxes and trading systems (time bar,
   filter All / Taxes / Trading); C0b stable or volatile: mean price level against the yearly swing of each instrument.
   Text in CP.TX (EN, VI); every number from instruments.json and meta.json. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    lp_title: "In {y}, carbon prices covered {c}% of global emissions; only {h}% paid the OECD's €60 benchmark or more",
    lp_x: "Price per tonne, 2021 US dollars (log scale)", lp_bench: "OECD benchmarks (€ 2021)", lp_rown: "{n} with a price",
    lp_cov: "of global greenhouse gases had a carbon price", lp_n: "{n} instruments with a price: {t} taxes, {e} trading systems",
    lp_hi: "{v}% of global emissions under a price of €60 or more", lp_med: "Median price: US$ {v} a tonne",
    lp_ktax: "Carbon tax", lp_kets: "Emissions trading system", lp_kbench: "OECD benchmark", lp_ksize: "Circle area = share of global emissions covered",
    rg_eca: "Europe & Central Asia", rg_na: "North America", rg_eap: "East Asia & Pacific", rg_lac: "Latin America", rg_ame: "Africa & Middle East",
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
    lp_title: "Năm {y}, giá carbon phủ {c}% phát thải toàn cầu; chỉ {h}% chịu mức từ chuẩn €60 của OECD trở lên",
    lp_x: "Giá mỗi tấn, USD năm 2021 (thang log)", lp_bench: "Mốc chuẩn OECD (€ 2021)", lp_rown: "{n} có giá",
    lp_cov: "phát thải khí nhà kính toàn cầu đã có giá carbon", lp_n: "{n} công cụ có giá: {t} thuế, {e} thị trường carbon",
    lp_hi: "{v}% phát thải toàn cầu chịu giá từ €60 trở lên", lp_med: "Giá trung vị: {v} US$ mỗi tấn",
    lp_ktax: "Thuế carbon", lp_kets: "Thị trường carbon (ETS)", lp_kbench: "Mốc chuẩn OECD", lp_ksize: "Diện tích vòng tròn = tỷ trọng phát thải toàn cầu được phủ",
    rg_eca: "Châu Âu & Trung Á", rg_na: "Bắc Mỹ", rg_eap: "Đông Á & Thái Bình Dương", rg_lac: "Mỹ Latinh", rg_ame: "Châu Phi & Trung Đông",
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

  // ------------------------------------------------------------------ C0a. the carbon price landscape (v1.3)
  // One circle per instrument with a price in the year shown: across = price (log, 2021 US$), row = world region,
  // area = share of global greenhouse gases it covers, solid = tax, ring = trading. Dashed lines: the OECD benchmarks
  // (EUR 30, 60, 120). A side panel follows the year: share of global emissions priced (with its history), counts and
  // the share paying at least the EUR 60 benchmark. Play glides the circles year by year.
  C.mount("lines", ["instruments"], function (fig, W) {
    var Y = W.years, Y0 = Y[0], B = C.meta.facts.bounds.cover, I = C.meta.facts ? null : null;
    var D = W.raw || {};
    var bench = (D.bench || W.bench || [35.48, 70.96, 141.93]), covT = D.cov_total || W.cov_total || {};
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var bar = fig.querySelector(".cp-filter"); if (bar && bar.parentNode) bar.parentNode.style.display = "none";
    var ins = W.ins.filter(function (x) { return live(x) && x.p.some(function (v) { return v > 0; }); });
    var REG = [["Europe & Central Asia", "rg_eca"], ["North America", "rg_na"], ["East Asia & Pacific", "rg_eap"],
      ["Latin America & Caribbean", "rg_lac"], ["Africa and Middle East", "rg_ame"]];
    function rowOf(d) { var r = d.reg || ""; for (var k = 0; k < 4; k++) if (r === REG[k][0]) return k; return 4; }
    ins.forEach(function (d) { d._row = rowOf(d); });
    function cov(d, i) { return (d.c && d.c[i]) || 0; }
    var maxC = d3.max(ins, function (d) { return d3.max(d.c || [0]); }) || 1;
    // layout
    var stat = !nar && w >= 860, sw = stat ? 230 : 0, pw = w - sw - (stat ? 28 : 0);
    var rowH = nar ? 78 : 96, top = nar ? 40 : 34, lblW = nar ? 0 : 150, rowGap = nar ? 18 : 0;
    var m = { l: lblW + 8, r: 14 };
    var h = top + REG.length * (rowH + rowGap) + 34;
    var LO = 0.5, HI = 220;
    var x = d3.scaleLog().domain([LO, HI]).range([m.l, pw - m.r]).clamp(true);
    var rMax = Math.min(rowH * 0.46, nar ? 26 : 40), rs = d3.scaleSqrt().domain([0, maxC]).range([0, rMax]);
    function rad(d, i) { return Math.max(nar ? 2.5 : 3.2, rs(cov(d, i))); }
    var svg = C.svg(plot, pw, h, C.t("lp_x"));
    // rows
    var gRows = svg.append("g");
    REG.forEach(function (r, k) {
      var y0 = top + k * (rowH + rowGap);
      gRows.append("rect").attr("x", m.l).attr("y", y0).attr("width", pw - m.l - m.r).attr("height", rowH).attr("fill", k % 2 ? "transparent" : "#f3f1ea");
      gRows.append("text").attr("class", "cp-rowlab").attr("data-k", k).attr("x", nar ? m.l + 2 : m.l - 10).attr("y", nar ? y0 - 5 : y0 + rowH / 2 - 2)
        .attr("text-anchor", nar ? "start" : "end").style("font-size", "12px").style("font-weight", 500).attr("fill", C.INK);
      if (!nar) gRows.append("text").attr("class", "cp-rowcnt").attr("data-k", k).attr("x", m.l - 10).attr("y", y0 + rowH / 2 + 13)
        .attr("text-anchor", "end").style("font-size", "10.5px").attr("fill", C.MUTED);
    });
    // x axis, grid, benchmarks
    var ticks = nar ? [1, 10, 100] : [0.5, 1, 3, 10, 30, 100, 200];
    svg.append("g").attr("class", "grid").attr("transform", "translate(0," + top + ")")
      .call(d3.axisTop(x).tickValues(ticks).tickSize(-(REG.length * (rowH + rowGap) - rowGap)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (top + REG.length * (rowH + rowGap) - rowGap) + ")")
      .call(d3.axisBottom(x).tickValues(ticks).tickFormat(function (v) { return (nar ? "$" : "US$ ") + C.logFmt(v); }).tickSizeOuter(0));
    svg.append("text").attr("x", pw - m.r).attr("y", h - 2).attr("text-anchor", "end").style("font-size", "11px").attr("fill", C.MUTED).text(C.t("lp_x"));
    var gB = svg.append("g");
    bench.forEach(function (b, k) {
      var bx = x(b);
      gB.append("line").attr("x1", bx).attr("x2", bx).attr("y1", top - 6).attr("y2", top + REG.length * (rowH + rowGap) - rowGap)
        .attr("stroke", C.INK).attr("stroke-opacity", 0.45).attr("stroke-dasharray", "3 4");
      gB.append("text").attr("x", bx).attr("y", top - 10).attr("text-anchor", "middle").style("font-size", "10.5px").attr("fill", C.INK)
        .text(["€30", "€60", "€120"][k]);
    });
    if (!nar) gB.append("text").attr("x", x(bench[0]) - 14).attr("y", top - 10).attr("text-anchor", "end").style("font-size", "10.5px").attr("fill", C.MUTED).text(C.t("lp_bench"));
    var gD = svg.append("g"), gL = svg.append("g");
    // side panel
    var side = C.el("div", "cp-lp-side");
    function row(cls) { var e = C.el("div", cls); side.appendChild(e); return e; }
    var sYear = row("cp-lp-year"), sCov = row("cp-lp-big"), sCovT = row("cp-lp-lab"), sSpark = row("cp-lp-spark"),
      sN = row("cp-lp-line"), sHi = row("cp-lp-line"), sMed = row("cp-lp-line");
    var spW = stat ? 220 : Math.min(w, 320), spH = stat ? 54 : 34;
    var sp = d3.select(sSpark).append("svg").attr("width", spW).attr("height", spH + 14);
    var spx = d3.scaleLinear().domain([Y0, Y[Y.length - 1]]).range([2, spW - 2]);
    var cvals = Y.map(function (yr) { return covT[yr] || 0; });
    var spy = d3.scaleLinear().domain([0, d3.max(cvals) || 1]).range([spH, 4]);
    sp.append("path").attr("d", d3.area().x(function (v, i) { return spx(Y0 + i); }).y0(spH).y1(function (v) { return spy(v); })(cvals)).attr("fill", C.ACC || "#1f5f7a").attr("fill-opacity", 0.18);
    sp.append("path").attr("d", d3.line().x(function (v, i) { return spx(Y0 + i); }).y(function (v) { return spy(v); })(cvals)).attr("fill", "none").attr("stroke", "#1f5f7a").attr("stroke-width", 1.5);
    sp.append("text").attr("x", 2).attr("y", spH + 12).style("font-size", "10px").attr("fill", C.MUTED).text(Y0);
    sp.append("text").attr("x", spW - 2).attr("y", spH + 12).attr("text-anchor", "end").style("font-size", "10px").attr("fill", C.MUTED).text(Y[Y.length - 1]);
    var spCur = sp.append("g");
    var wrap = C.el("div", "cp-lp-wrap" + (stat ? "" : " cp-lp-stack"));
    if (stat) { wrap.appendChild(svg.node()); wrap.appendChild(side); } else { wrap.appendChild(side); wrap.appendChild(svg.node()); }
    plot.appendChild(wrap);
    // place the circles of one year: a beeswarm inside each row, largest first so big circles sit on the row's centre line
    function layout(i) {
      var pts = ins.filter(function (d) { return d.p[i] > 0; }).map(function (d) { return { d: d, x: x(d.p[i]), r: rad(d, i), k: d._row }; });
      var byRow = d3.group(pts, function (p) { return p.k; });
      byRow.forEach(function (arr, k) {
        var cy = top + k * (rowH + rowGap) + rowH / 2, placed = [];
        arr.sort(function (a, b) { return b.r - a.r; }).forEach(function (p) {
          var best = 0;
          for (var s = 0; s < 60; s++) {
            var off = (s % 2 ? 1 : -1) * Math.ceil(s / 2) * 2.5, ok = true;
            for (var q = 0; q < placed.length; q++) {
              var o = placed[q], dx = o.x - p.x, dy = o.y - (cy + off);
              if (dx * dx + dy * dy < (o.r + p.r + 1) * (o.r + p.r + 1)) { ok = false; break; }
            }
            if (ok) { best = off; break; }
            best = off;
          }
          p.y = Math.max(cy - rowH / 2 + p.r * 0.6, Math.min(cy + rowH / 2 - p.r * 0.6, cy + best));
          placed.push(p);
        });
      });
      return pts;
    }
    var hovered = null;
    function paint(why) {
      var s = fig._tb.lines.st, i = s.y - Y0, play = why === "play";
      var t = d3.transition().duration(C.dur(play ? 650 : why === "init" ? 0 : 450)).ease(play ? d3.easeLinear : d3.easeCubicOut);
      var pts = layout(i);
      var sel = gD.selectAll("circle").data(pts, function (p) { return p.d.id; });
      sel.exit().transition(t).attr("r", 0).remove();
      var en = sel.enter().append("circle").attr("cx", function (p) { return p.x; }).attr("cy", function (p) { return p.y; }).attr("r", 0)
        .attr("tabindex", 0).attr("aria-label", function (p) { return C.iname(p.d); })
        .on("pointerenter pointermove focus", function (ev, p) { hovered = p.d.id; style(); C.tip.show(ev, C.insCard(p.d, fig._tb.lines.st.y - Y0, null, Y0)); })
        .on("pointerleave blur", function () { hovered = null; style(); C.tip.hide(); });
      var all = en.merge(sel);
      all.transition(t).attr("cx", function (p) { return p.x; }).attr("cy", function (p) { return p.y; }).attr("r", function (p) { return p.r; });
      function style() {
        all.attr("fill", function (p) { return p.d.t === "tax" ? C.KEY.tax : "#e9f0f3"; })
          .attr("fill-opacity", function (p) { return p.d.t === "tax" ? (hovered && hovered !== p.d.id ? 0.25 : 0.82) : (hovered && hovered !== p.d.id ? 0.2 : 0.55); })
          .attr("stroke-opacity", function (p) { return hovered && hovered !== p.d.id ? 0.3 : 1; })
          .attr("stroke-width", function (p) { return p.d.t === "ets" ? (hovered === p.d.id ? 3 : 2) : (hovered === p.d.id ? 2 : 0.8); })
          .attr("stroke", function (p) { return p.d.t === "tax" ? C.PAPER : C.KEY.ets; });
      }
      style();
      // labels: the six largest circles and the highest price, skipped where they would overlap
      gL.selectAll("*").remove();
      var cand = pts.slice().sort(function (a, b) { return b.r - a.r; }).slice(0, nar ? 3 : 6);
      var top1 = pts.slice().sort(function (a, b) { return b.d.p[i] - a.d.p[i]; })[0];
      if (top1 && cand.indexOf(top1) < 0) cand.push(top1);
      var boxes = [];
      cand.forEach(function (p) {
        var txt = C.iname(p.d), tw = txt.length * 6.1 + 4, hh = 14;
        if (p.r >= 20 && tw < p.r * 2.1) {   // big circle: the name sits inside it
          boxes.push([p.x - tw / 2, p.y - hh / 2, tw]);
          gL.append("text").attr("x", p.x).attr("y", p.y + 4).attr("text-anchor", "middle").style("font-size", "11px").style("font-weight", 600)
            .attr("fill", C.KEY[p.d.t] === C.KEY.ets ? "#174a5f" : C.PAPER).attr("opacity", 0).text(txt).transition(t).attr("opacity", 1);
          return;
        }
        // try above, below, right, left of the circle; keep the first spot free of other labels and circles
        var spots = [[p.x - tw / 2, p.y - p.r - 4 - hh], [p.x - tw / 2, p.y + p.r + 4], [p.x + p.r + 5, p.y - hh / 2], [p.x - p.r - 5 - tw, p.y - hh / 2]];
        var ok = null;
        spots.some(function (sp) {
          var bx = sp[0], by = sp[1];
          if (bx < m.l || bx + tw > pw - m.r || by < top - 2) return false;
          if (boxes.some(function (b) { return bx < b[0] + b[2] && bx + tw > b[0] && by < b[1] + hh && by + hh > b[1]; })) return false;
          var hit = pts.some(function (q) { if (q === p) return false; var cx = Math.max(bx, Math.min(q.x, bx + tw)), cy = Math.max(by, Math.min(q.y, by + hh)), dx = q.x - cx, dy = q.y - cy; return dx * dx + dy * dy < q.r * q.r; });
          if (hit) return false;
          ok = sp; return true;
        });
        if (!ok && cand.indexOf(p) < 3) {   // the largest circles always get a name: above, else below, on a paper halo
          ok = spots[0][1] >= top - 2 ? spots[0] : spots[1];
          ok = [Math.max(m.l, Math.min(pw - m.r - tw, ok[0])), ok[1]];
        }
        if (!ok) return;
        boxes.push([ok[0], ok[1], tw]);
        gL.append("text").attr("x", ok[0] + 2).attr("y", ok[1] + 11).style("font-size", "11px").style("font-weight", 600)
          .attr("fill", C.KEY[p.d.t]).attr("stroke", C.PAPER).attr("stroke-width", 3).attr("paint-order", "stroke").attr("stroke-linejoin", "round")
          .attr("opacity", 0).text(txt).transition(t).attr("opacity", 1);
      });
      // row counts
      gRows.selectAll(".cp-rowlab").text(function () {
        var k = +this.getAttribute("data-k"), lab = C.t(REG[k][1]);
        return nar ? lab + " · " + pts.filter(function (p) { return p.k === k; }).length : lab;
      });
      gRows.selectAll(".cp-rowcnt").text(function () {
        var k = +this.getAttribute("data-k"), n = pts.filter(function (p) { return p.k === k; }).length; return C.t("lp_rown", { n: n });
      });
      // side panel
      var cv = covT[s.y] || 0, nT = pts.filter(function (p) { return p.d.t === "tax"; }).length, nE = pts.length - nT;
      var hiC = d3.sum(pts, function (p) { return p.d.p[i] >= bench[1] ? cov(p.d, i) : 0; });
      var md = W.med && W.med.all ? W.med.all[i] : null;
      sYear.textContent = s.y;
      sCov.textContent = C.nf(cv, 1) + "%";
      sCovT.textContent = C.t("lp_cov");
      sN.textContent = C.t("lp_n", { n: pts.length, t: nT, e: nE });
      sMed.textContent = md != null ? C.t("lp_med", { v: C.price(md) }) : "";
      sHi.textContent = C.t("lp_hi", { v: C.nf(Math.min(hiC, cv), 1) });
      spCur.selectAll("*").remove();
      spCur.append("line").attr("x1", spx(s.y)).attr("x2", spx(s.y)).attr("y1", 0).attr("y2", spH).attr("stroke", C.INK).attr("stroke-width", 1);
      spCur.append("circle").attr("cx", spx(s.y)).attr("cy", spy(cv)).attr("r", 3.5).attr("fill", "#1f5f7a").attr("stroke", C.PAPER);
      C.title(fig, C.t("lp_title", { y: s.y, c: C.nf(cv, 1), h: C.nf(Math.min(hiC, cv), 1) }));
    }
    var key = C.key(null, [
      { k: "dot", c: C.KEY.tax, t: C.t("lp_ktax") }, { k: "ring", c: C.KEY.ets, t: C.t("lp_kets") },
      { k: "dash", c: C.INK, t: C.t("lp_kbench") }, { k: "text", t: C.t("lp_ksize") }]);
    plot.insertBefore(key, plot.firstChild);
    C.timebar(fig, { id: "lines", min: B[0], max: B[1], since: 2005, onChange: function (s, why) { paint(why); } });
    paint("init");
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
