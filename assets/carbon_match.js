/* Carbon atlas, Act III (version 1.2): 8 dot matrix of the sectors and design of each instrument in force, with the WCPD
   sector x year grid of a country (time bar); 9 stacked effective prices of the countries that use both instruments
   (time bar) and the revenue-implied price. Uses strings s0-s9, r0-r3, the WCPD groups, fx_* and im_* of carbon_species.js. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    mx_title: "Taxes reach {a} and {b} more often; trading systems reach {c} and {d} more often",
    mx_title0: "Which sectors and design choices each instrument in force covers",
    mx_pt: "% of taxes covering it", mx_pe: "% of trading systems covering it", mx_sec: "Sectors covered", mx_des: "Design",
    mx_tax: "Carbon taxes in force ({n})", mx_ets: "Trading systems in force ({n})",
    q0: "Power", q1: "Industry", q2: "Mining", q3: "Transport", q4: "Aviation", q5: "Buildings", q6: "Farm fuel", q7: "Farm emissions", q8: "Waste", q9: "Land use",
    d0: "Upstream", d1: "Auctioned", d2: "Price controls", d3: "Offsets",
    mx_k1: "Yes, covered", mx_k2: "No", mx_k3: "Partly (mixed)", mx_k4: "Not stated", mx_k5: "Click a row to see the country's sectors year by year (below)",
    mx_k6: "Small bars on top: % of instruments of the type that cover the sector, among those that state it", mx_d0: "Price collected from fuel suppliers (upstream)", mx_d1: "Permits mostly auctioned", mx_d2: "Price or supply controls", mx_d3: "Offsets allowed",
    ht_t2: "In {y}, {n} of {m} sector groups in {c} paid a carbon price",
    st_title: "In {y}, taxes and trading added similar amounts to the effective price in {c} of {n} countries that used both",
    st_x: "Effective price over all CO₂, US$ a tonne (2021 dollars)", st_sim: "Similar: one part at most twice the other", st_tot: "Total",
    im_title: "Revenue implies a lower price than the listed rate: a median of {t}% of it for taxes and {e}% for trading systems",
    im_below: "Below the line: revenue implies a lower price"
  }, {
    mx_title: "Thuế chạm tới {a} và {b} thường hơn; thị trường carbon chạm tới {c} và {d} thường hơn",
    mx_title0: "Các ngành và lựa chọn thiết kế của từng công cụ đang áp dụng",
    mx_pt: "% số thuế phủ ngành này", mx_pe: "% số thị trường carbon phủ ngành này", mx_sec: "Ngành được phủ", mx_des: "Thiết kế",
    mx_tax: "Thuế carbon đang áp dụng ({n})", mx_ets: "Thị trường carbon đang áp dụng ({n})",
    q0: "Điện", q1: "Công nghiệp", q2: "Khai khoáng", q3: "Giao thông", q4: "Hàng không", q5: "Tòa nhà", q6: "Nhiên liệu nông nghiệp", q7: "Phát thải nông nghiệp", q8: "Chất thải", q9: "Đất và rừng",
    d0: "Thượng nguồn", d1: "Đấu giá", d2: "Kiểm soát giá", d3: "Tín chỉ bù trừ",
    mx_k1: "Có, được phủ", mx_k2: "Không", mx_k3: "Một phần (hỗn hợp)", mx_k4: "Không nêu", mx_k5: "Bấm vào một hàng để xem các ngành của nước đó qua từng năm (bên dưới)",
    mx_k6: "Cột nhỏ trên cùng: % số công cụ cùng loại phủ ngành đó, trong số công cụ có nêu", mx_d0: "Giá thu ở nhà cung cấp nhiên liệu (thượng nguồn)", mx_d1: "Hạn ngạch phần lớn được đấu giá", mx_d2: "Có kiểm soát giá hoặc nguồn cung", mx_d3: "Cho dùng tín chỉ bù trừ",
    ht_t2: "Năm {y}, {n} trong {m} nhóm ngành của {c} chịu giá carbon",
    st_title: "Năm {y}, thuế và thị trường carbon đóng góp tương đương vào giá hiệu dụng ở {c} trong {n} nước dùng cả hai",
    st_x: "Giá hiệu dụng trên toàn bộ CO₂, US$ mỗi tấn (USD năm 2021)", st_sim: "Tương đương: phần này không lớn hơn hai lần phần kia", st_tot: "Tổng",
    im_title: "Số thu ngụ ý mức giá thấp hơn giá niêm yết: trung vị bằng {t}% giá niêm yết với thuế và {e}% với thị trường carbon",
    im_below: "Dưới đường này: số thu ngụ ý giá thấp hơn"
  });

  // ------------------------------------------------------------------ 8. dot matrix
  // design columns as yes / no / mixed questions: 1 yes, 0 no, 0.5 mixed, null not stated, "na" not applicable
  function design(ins) {
    var c = ins.cl;
    var up = { upstream: 1, mixed: 0.5, downstream: 0 }[c[0]], au = { auction: 1, mixed: 0.5, free: 0 }[c[1]];
    var pc = { yes: 1, no: 0 }[c[2]], of = { yes: 1, no: 0 }[c[3]];
    return [up == null ? null : up, c[1] === "na" ? "na" : (au == null ? null : au), c[2] === "na" ? "na" : (pc == null ? null : pc), of == null ? null : of];
  }
  function glyph(g, v, col, r) {
    if (v === "na") return;
    if (v == null) { g.append("line").attr("x1", -r).attr("x2", r).attr("stroke", "#b9b3a6").attr("stroke-width", 1.2); return; }
    if (v === 1) { g.append("circle").attr("r", r).attr("fill", col); return; }
    if (v === 0.5) {
      g.append("circle").attr("r", r - 0.6).attr("fill", C.PAPER).attr("stroke", col).attr("stroke-width", 1.1);
      g.append("path").attr("d", "M0," + (-r + 0.6) + "A" + (r - 0.6) + "," + (r - 0.6) + " 0 0,0 0," + (r - 0.6) + "Z").attr("fill", col);
      return;
    }
    g.append("circle").attr("r", r - 0.6).attr("fill", C.PAPER).attr("stroke", "#b9b3a6").attr("stroke-width", 1.1);
  }
  function flCard(ins) {
    var cov = ins.sec.map(function (v, i) { return v === 1 ? C.t("s" + i) : null; }).filter(Boolean);
    return C.card({ h: C.iname(ins) + " · " + C.jname(ins), sw: C.KEY[ins.t],
      rows: ins.cl.map(function (c, k) { return [C.t("r" + k) + ":", C.t(c)]; }),
      m: [cov.length ? C.t("fl_cov", { v: cov.join(", ") }) : C.t("fl_nocov")] });
  }
  C.mount("finger", ["instruments", "wcpd"], function (fig, W, P) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var ins = W.ins.filter(function (d) { return d.s === "I" && !d.same && (d.t === "tax" || d.t === "ets"); });
    var nsec = function (d) { return d.sec.filter(function (v) { return v === 1; }).length; };
    var share = {};
    ["tax", "ets"].forEach(function (t) {
      var s = ins.filter(function (d) { return d.t === t; });
      // shares among the instruments of the type that state it (a dash in the matrix is left out); mixed counts as half
      share[t] = d3.range(10).map(function (i) {
        var k = s.filter(function (d) { return d.sec[i] != null; });
        return k.length ? 100 * k.filter(function (d) { return d.sec[i] === 1; }).length / k.length : null;
      }).concat(d3.range(4).map(function (k) {
        var v = s.map(function (d) { return design(d)[k]; }).filter(function (q) { return q !== "na" && q != null; });
        return v.length ? 100 * d3.sum(v) / v.length : null;
      }));
    });
    // title from the data: the two sectors where taxes lead most, the two where trading leads most
    var diff = d3.range(10).filter(function (i) { return share.tax[i] != null && share.ets[i] != null; }).map(function (i) { return { i: i, d: share.tax[i] - share.ets[i] }; });
    var tl = diff.filter(function (q) { return q.d > 0; }).sort(function (a, b) { return b.d - a.d; }), el = diff.filter(function (q) { return q.d < 0; }).sort(function (a, b) { return a.d - b.d; });
    var nm = function (i) { return C.t("s" + i).toLowerCase(); };
    C.title(fig, tl.length >= 2 && el.length >= 2 ? C.t("mx_title", { a: nm(tl[0].i), b: nm(tl[1].i), c: nm(el[0].i), d: nm(el[1].i) }) : C.t("mx_title0"));
    plot.appendChild(C.key(null, [{ k: "filled", c: C.KEY.tax, t: C.t("mx_k1") + " (" + C.t("tax").toLowerCase() + ")" }, { k: "filled", c: C.KEY.ets, t: C.t("mx_k1") + " (ETS)" },
      { k: "open", c: "#b9b3a6", t: C.t("mx_k2") }, { k: "text", t: "◐ " + C.t("mx_k3") }, { k: "dash", c: "#b9b3a6", w: 1.2, d: "none", t: C.t("mx_k4") }]
      .concat(nar ? [{ k: "text", t: C.t("mx_k6") }] : []).concat([{ k: "text", t: C.t("mx_k5") }])));
    var wrap = C.el("div", "cp-pair2 cp-mx"); plot.appendChild(wrap);
    var cur = fig._c || "SWE";
    // phones: narrower columns and room on the right for the turned headings
    var pw = nar ? w : (w - 40) / 2, cw = nar ? Math.min(16, (w - 140) / 14) : Math.min(22, (pw - 130) / 15), lw = nar ? 90 : pw - cw * 15 - 6, rh = nar ? 15 : 16, R = Math.min(nar ? 4.2 : 4.8, cw * 0.3);
    var headH = nar ? 84 : 96, barH = 30;
    ["tax", "ets"].forEach(function (t) {
      var rows = ins.filter(function (d) { return d.t === t; }).sort(function (a, b) { return nsec(b) - nsec(a) || d3.ascending(C.jname(a), C.jname(b)); });
      var box = C.el("div"); wrap.appendChild(box);
      var h = 22 + headH + barH + 14 + rh * rows.length + 6;
      var svg = C.svg(box, pw, h, C.t("mx_" + t, { n: rows.length }));
      svg.append("text").attr("x", 0).attr("y", 14).attr("class", "k").style("font-size", "13px").style("font-weight", 500).text(C.t("mx_" + t, { n: rows.length }));
      var cx = function (j) { return lw + cw * (j + 0.5) + (j >= 10 ? 6 : 0); };
      var y0 = 22 + headH;
      // column heads, turned
      d3.range(14).forEach(function (j) {
        svg.append("text").attr("transform", "translate(" + (cx(j) + 3) + "," + (y0 - 4) + ") rotate(" + (nar ? -68 : -55) + ")").style("font-size", nar ? "10px" : "11px")
          .attr("class", j >= 10 ? null : "k").text(C.t(j < 10 ? "q" + j : "d" + (j - 10)));
      });
      svg.append("line").attr("x1", cx(10) - cw / 2 - 3).attr("x2", cx(10) - cw / 2 - 3).attr("y1", y0 - 6).attr("y2", h - 4).attr("stroke", C.RULE);
      // summary bars: share of instruments of this type
      var sb = svg.append("g").attr("transform", "translate(0," + y0 + ")");
      if (!nar) sb.append("text").attr("x", lw - 6).attr("y", barH - 4).attr("text-anchor", "end").style("font-size", "10px").text(C.t(t === "tax" ? "mx_pt" : "mx_pe"));
      share[t].forEach(function (v, j) {
        if (v == null) return;
        var bh = (barH - 10) * v / 100;
        sb.append("rect").attr("x", cx(j) - cw * 0.32).attr("width", cw * 0.64).attr("y", barH - bh).attr("height", Math.max(0.5, bh)).attr("fill", C.KEY[t]).attr("fill-opacity", 0.75);
        sb.append("text").attr("x", cx(j)).attr("y", barH - bh - 2).attr("text-anchor", "middle").style("font-size", "8.5px").text(C.nf(v, 0));
      });
      sb.append("line").attr("x1", lw).attr("x2", pw).attr("y1", barH + 0.5).attr("y2", barH + 0.5).attr("stroke", C.RULE);
      var ry = y0 + barH + 14;
      var g = svg.append("g").selectAll("g").data(rows).join("g").attr("transform", function (d, i) { return "translate(0," + (ry + rh * i) + ")"; })
        .attr("tabindex", 0).attr("role", "button").attr("aria-label", function (d) { return d.n; })
        .style("cursor", function (d) { return d.iso && d.iso.length === 3 && P.c[d.iso] ? "pointer" : "default"; });
      g.append("rect").attr("x", 0).attr("y", 0).attr("width", pw).attr("height", rh).attr("fill", function (d, i) { return i % 2 ? "transparent" : "rgba(228,225,216,0.25)"; });
      g.append("text").attr("x", lw - 6).attr("y", rh / 2 + 4).attr("text-anchor", "end").style("font-size", "11px").attr("class", "k")
        .style("font-weight", function (d) { return d.iso === cur ? 600 : null; }).text(function (d) { return C.jname(d); })
        .each(function () { var el = this, s = el.textContent; while (s.length > 3 && el.getComputedTextLength() > lw - 10) { s = s.slice(0, -1); el.textContent = s + "…"; } });
      g.each(function (d) {
        var gg = d3.select(this), des = design(d);
        d.sec.forEach(function (v, j) { glyph(gg.append("g").attr("transform", "translate(" + cx(j) + "," + rh / 2 + ")"), v == null ? null : v, C.KEY[d.t], R); });
        des.forEach(function (v, k) { glyph(gg.append("g").attr("transform", "translate(" + cx(10 + k) + "," + rh / 2 + ")"), v, "#6b6f72", R); });
      });
      g.on("pointerenter.dim", function (ev, d) { g.attr("opacity", function (q) { return q === d ? 1 : 0.45; }); }).on("pointerleave.dim", function () { g.attr("opacity", 1); });
      C.hover(g, flCard);
      function pick(d) {
        if (!(d.iso && d.iso.length === 3 && P.c[d.iso])) return;
        fig._c = d.iso;
        var hf = document.querySelector('figure[data-cp="heat"]'); if (hf && hf._set) hf._set(d.iso, true);
      }
      g.on("click", function (ev, d) { pick(d); }).on("keydown", function (ev, d) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pick(d); } });
    });
    var cnt = function (t, fn) { var s = ins.filter(function (d) { return d.t === t; }); return [s.filter(fn).length, s.length]; };
    var de = cnt("ets", function (d) { return d.cl[0] === "downstream"; }), dt = cnt("tax", function (d) { return d.cl[0] === "downstream"; }),
      ut = cnt("tax", function (d) { return d.cl[0] === "upstream"; }), be = cnt("ets", function (d) { return d.sec[5] === 1; }), bt = cnt("tax", function (d) { return d.sec[5] === 1; });
    C.take(fig, C.vi() ? de[0] + " trong " + de[1] + " thị trường carbon đang áp dụng điều tiết trực tiếp nguồn phát thải; với thuế là " + dt[0] + " trong " + dt[1] + ", và " + ut[0] + " thuế thu ở nhà cung cấp nhiên liệu. " + bt[0] + " thuế và " + be[0] + " thị trường carbon phủ tòa nhà."
      : de[0] + " of " + de[1] + " trading systems in force regulate emitters directly; for taxes it is " + dt[0] + " of " + dt[1] + ", and " + ut[0] + " taxes are collected from fuel suppliers. " + bt[0] + " taxes and " + be[0] + " trading systems cover buildings.");
  });

  // the WCPD sector x year grid of one country (time bar over a range; the year shown is outlined)
  C.mount("heat", ["wcpd"], function (fig, P) {
    var cs = Object.keys(P.c).sort(function (a, b) { return C.name(a).localeCompare(C.name(b)); });
    var st = fig._st || (fig._st = { c: P.c.SWE ? "SWE" : cs[0] });
    var sel = fig.querySelector("#cp-heat-c");
    C.opt(sel, cs.map(function (k) { return [k, C.name(k)]; }), st.c);
    if (!fig._bound) { fig._bound = true; sel.addEventListener("change", function () { st.c = sel.value; fig._draw(); }); }
    var plot = fig.querySelector(".cp-plot"), nar = C.narrow(plot.clientWidth);
    var cf = [C.NONE, C.RAMP.tax[3], C.RAMP.ets[3], C.RAMP.both[4]], cn = ["ht_c0", "tax", "ets", "both"];
    var tb = C.timebar(fig, { id: "heat", min: P.y0, max: P.y1, since: 2005, onChange: function () { draw(); } });
    function draw() {
      plot.textContent = ""; sel.value = st.c;
      var w = plot.clientWidth, s = tb.st, ny = s.b - s.a + 1;
      plot.appendChild(C.key(null, [1, 2, 3, 0].map(function (v) { return { k: "box", c: cf[v], t: C.t(cn[v]) }; })));
      var m = { t: 6, r: 16, b: 24, l: nar ? 150 : 190 }, ch = nar ? 18 : 22, h = m.t + ch * P.groups.length + m.b;
      var x = d3.scaleBand().domain(d3.range(s.a, s.b + 1)).range([m.l, w - m.r]).paddingInner(ny > 20 ? 0.08 : 0.12);
      var svg = C.svg(plot, w, h, C.t("ht_title", { c: C.name(st.c), a: s.a, b: s.b })), rows = P.c[st.c];
      var on = 0;
      P.groups.forEach(function (g, r) {
        svg.append("text").attr("x", m.l - 8).attr("y", m.t + ch * r + ch / 2 + 4).attr("text-anchor", "end").attr("class", "k").style("font-size", nar ? "10px" : "11px").text(C.t(g));
        var cells = [];
        for (var yy = s.a; yy <= s.b; yy++) cells.push({ g: g, y: yy, v: +rows[r][yy - P.y0] });
        if (+rows[r][s.y - P.y0] > 0) on++;
        var cc = svg.append("g").selectAll("rect").data(cells).join("rect").attr("x", function (d) { return x(d.y); }).attr("y", m.t + ch * r + 1)
          .attr("width", x.bandwidth()).attr("height", ch - 2).attr("fill", function (d) { return cf[d.v]; });
        C.hover(cc, function (d) { return C.card({ h: C.name(st.c) + " · " + d.y, sw: d.v ? cf[d.v] : null, rows: [[C.t(d.g) + ":", C.t(cn[d.v])]] }); });
      });
      svg.append("rect").attr("x", x(s.y) - 1.5).attr("y", m.t - 2).attr("width", x.bandwidth() + 3).attr("height", ch * P.groups.length + 3).attr("fill", "none").attr("stroke", C.INK).attr("stroke-width", 1.5);
      // year ticks: every 5 or 10 years plus the year shown, dropping a regular tick that would touch it
      var every = ny > 24 ? (nar ? 10 : 5) : ny > 10 ? (nar ? 5 : 2) : 1, gapY = Math.ceil(34 / x.step());
      svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")")
        .call(d3.axisBottom(x).tickValues(x.domain().filter(function (yy) { return yy === s.y || (yy % every === 0 && Math.abs(yy - s.y) >= gapY); })).tickSizeOuter(0));
      C.title(fig, C.t("ht_t2", { y: s.y, n: on, m: P.groups.length, c: C.name(st.c) }));
    }
    fig._set = function (iso, scroll) { st.c = iso; draw(); if (scroll) fig.scrollIntoView({ behavior: C.reduced() ? "auto" : "smooth", block: "center" }); };
    fig._draw = draw;
    draw();
  });

  // ------------------------------------------------------------------ 9. stacked effective prices of the countries with both
  C.mount("fix", ["ecp"], function (fig, E) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), f = C.meta.facts, Y = E.years, B = f.bounds.fix;
    var keys = Object.keys(E.c);
    var mxAll = d3.max(keys, function (k) { return d3.max(E.c[k][0].map(function (v, i) { return (E.c[k][1][i] || 0) > 0 && (E.c[k][2][i] || 0) > 0 ? v : 0; })); }) || 10;
    var maxN = d3.max(Y, function (yy, i) { return keys.filter(function (k) { return (E.c[k][1][i] || 0) > 0 && (E.c[k][2][i] || 0) > 0; }).length; });
    plot.appendChild(C.key(null, [{ k: "box", c: C.KEY.tax, t: C.t("fx_t").replace(":", "") }, { k: "box", c: C.KEY.ets, t: C.t("fx_e").replace(":", "") },
      { k: "text", t: "≈ " + C.t("st_sim") }]));
    var rh = nar ? 20 : 22, m = { t: 8, r: nar ? 44 : 56, b: 36, l: nar ? 96 : 120 }, h = m.t + rh * maxN + m.b;
    var x = d3.scaleLinear().domain([0, mxAll * 1.05]).nice().range([m.l, w - m.r]);
    var svg = C.svg(plot, w, h, C.t("st_x"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 6).tickSize(-(h - m.t - m.b)).tickFormat("")).select(".domain").remove();
    var gx = svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 6).tickSizeOuter(0));
    svg.append("text").attr("x", nar ? 0 : w - m.r).attr("y", h - 4).attr("text-anchor", nar ? "start" : "end").style("font-size", nar ? "10.5px" : null).text(C.t("st_x"));
    var gR = svg.append("g");
    function draw(anim) {
      var yy = tb.st.y, i = Y.indexOf(yy), t = anim ? d3.transition().duration(C.dur(500)) : null;
      function ap(q) { return t ? q.transition(t) : q; }
      var data = keys.map(function (k) { var c = E.c[k], tx = c[1][i] || 0, et = c[2][i] || 0; return tx > 0 && et > 0 ? { k: k, t: tx, e: et, a: tx + et, sim: tx / et >= 0.5 && tx / et <= 2 } : null; })
        .filter(Boolean).sort(function (p, q) { return q.a - p.a; });
      var row = gR.selectAll("g.r").data(data, function (d) { return d.k; });
      row.exit().transition().duration(C.dur(300)).attr("opacity", 0).remove();
      var en = row.enter().append("g").attr("class", "r").attr("opacity", 0).attr("transform", function (d, j) { return "translate(0," + (m.t + rh * j) + ")"; }).attr("tabindex", 0);
      en.append("rect").attr("class", "bg").attr("x", 0).attr("width", w).attr("height", rh).attr("fill", "transparent");
      en.append("text").attr("class", "nm k").attr("x", m.l - 8).attr("y", rh / 2 + 4).attr("text-anchor", "end").style("font-size", "11px");
      en.append("rect").attr("class", "bt").attr("y", 3).attr("height", rh - 6).attr("fill", C.KEY.tax).attr("x", m.l).attr("width", 0);
      en.append("rect").attr("class", "be").attr("y", 3).attr("height", rh - 6).attr("fill", C.KEY.ets).attr("x", m.l).attr("width", 0);
      en.append("text").attr("class", "v k").attr("y", rh / 2 + 4).style("font-size", "11px").style("font-variant-numeric", "tabular-nums").attr("x", m.l);
      var all = en.merge(row).attr("aria-label", function (d) { return C.name(d.k); });
      ap(all).attr("opacity", 1).attr("transform", function (d, j) { return "translate(0," + (m.t + rh * j) + ")"; });
      all.select(".nm").text(function (d) { return (d.sim ? "≈ " : "") + C.name(d.k); }).style("font-weight", function (d) { return d.sim ? 600 : null; })
        .each(function () { var el = this, t = el.textContent; while (t.length > 4 && el.getComputedTextLength() > m.l - 10) { t = t.slice(0, -1); el.textContent = t + "…"; } });
      ap(all.select(".bt")).attr("x", x(0)).attr("width", function (d) { return x(d.t) - x(0); });
      ap(all.select(".be")).attr("x", function (d) { return x(d.t); }).attr("width", function (d) { return x(d.a) - x(d.t); });
      ap(all.select(".v")).attr("x", function (d) { return x(d.a) + 4; });
      all.select(".v").text(function (d) { return C.price(d.a); });
      all.on("pointerenter.dim", function (ev, d) { all.attr("opacity", function (q) { return q === d ? 1 : 0.4; }); }).on("pointerleave.dim", function () { all.attr("opacity", 1); });
      C.hover(all, function (d) {
        var c = E.c[d.k];
        return C.card({ h: C.name(d.k) + " · " + yy, sw: C.KEY.both, rows: [[C.t("fx_t"), C.t("usd", { v: C.price(d.t) })], [C.t("fx_e"), C.t("usd", { v: C.price(d.e) })],
          [C.t("st_tot") + ":", C.t("usd", { v: C.price(c[0][i]) })]],
          spark: { years: [Y[0], Y[Y.length - 1]], series: [{ vals: c[1], color: C.KEY.tax }, { vals: c[2], color: C.KEY.ets }] } });
      });
      all.on("click", function (ev, d) { if (C.meta.names[d.k]) C.setCountry(d.k, true); });
      C.title(fig, C.t("st_title", { y: yy, c: data.filter(function (d) { return d.sim; }).length, n: data.length }));
    }
    var tb = C.timebar(fig, { id: "fix", min: B[0], max: B[1], since: 2013, onChange: function () { draw(true); } });
    draw(false);
    C.take(fig, C.t("fx_take", { y: f.ecp_last, n: f.n_both, c: f.n_close }));
  });

  C.mount("implied", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var pts = W.ins.filter(function (d) { return (d.t === "tax" || d.t === "ets") && !d.same && d.imp; }).map(function (d) {
      for (var i = d.imp.length - 1; i >= 0; i--) if (d.imp[i] > 0 && d.p[i] > 0) return { d: d, i: i, p: d.p[i], q: d.imp[i] };
      return null;
    }).filter(Boolean);
    if (!pts.length) throw new Error("no implied prices");
    function med(t) { return d3.median(pts.filter(function (p) { return p.d.t === t; }), function (p) { return 100 * p.q / p.p; }); }
    C.title(fig, C.t("im_title", { t: C.nf(med("tax"), 0), e: C.nf(med("ets"), 0) }));
    plot.appendChild(C.key(null, [{ k: "dot", t: C.t("tax"), t2: "tax" }, { k: "ring", t: C.t("ets") }, { k: "dash", c: C.MUTED, t: C.t("im_eq"), w: 1.2 }]));
    var lo = d3.min(pts, function (p) { return Math.min(p.p, p.q); }) * 0.8, hi = d3.max(pts, function (p) { return Math.max(p.p, p.q); }) * 1.2;
    var s = Math.min(w, nar ? w : 440), m = { t: 22, r: 14, b: 40, l: 46 };
    var x = d3.scaleLog().domain([lo, hi]).range([m.l, s - m.r]), y = d3.scaleLog().domain([lo, hi]).range([s - m.b, m.t]);
    var tv = C.logTicks(lo, hi), tf = C.logFmt;
    var svg = C.svg(plot, s, s, C.t("im_y"));
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(tv).tickSize(-(s - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (s - m.b) + ")").call(d3.axisBottom(x).tickValues(tv).tickFormat(tf));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(tv).tickFormat(tf));
    C.axisTitle(svg, s - m.r, s - 6, C.t("im_x"), "end");
    C.axisTitle(svg, m.l, 12, C.t("im_y"));
    svg.append("line").attr("x1", x(lo)).attr("y1", y(lo)).attr("x2", x(hi)).attr("y2", y(hi)).attr("stroke", C.MUTED).attr("stroke-dasharray", "4 3");
    // labels where there are no dots: the diagonal's name low on the line, the reading of the lower half in its empty corner
    var lp = lo * 4, ang = -45;
    svg.append("text").attr("transform", "translate(" + x(lp) + "," + (y(lp) - 6) + ") rotate(" + ang + ")").attr("class", "k halo").style("font-size", "11px").text(C.t("im_eq"));
    svg.append("text").attr("x", s - m.r - 2).attr("y", y(lo) - 8).attr("text-anchor", "end").attr("class", "halo").style("font-size", "11px").text(C.t("im_below"));
    var dots = svg.append("g").selectAll("circle").data(pts).join("circle").attr("cx", function (p) { return x(p.p); }).attr("cy", function (p) { return y(p.q); }).attr("tabindex", 0)
      .attr("aria-label", function (p) { return p.d.n; });
    dots.each(function (p) { C.mark(d3.select(this), p.d.t, 4); });
    dots.on("pointerenter.dim", function (ev, p) { dots.attr("opacity", function (q) { return q === p ? 1 : 0.3; }); }).on("pointerleave.dim", function () { dots.attr("opacity", 1); });
    C.hover(dots, function (p) {
      return C.card({ h: C.iname(p.d) + " · " + C.jname(p.d) + " · " + (W.years[0] + p.i), sw: C.KEY[p.d.t],
        rows: [[C.vi() ? "Giá niêm yết:" : "Listed:", C.t("usd", { v: C.price(p.p) })], [C.vi() ? "Giá suy ra:" : "Implied:", C.t("usd", { v: C.price(p.q) })]],
        m: [C.t("im_r", { v: C.nf(100 * p.q / p.p, 0) })] });
    });
    plot.appendChild(C.el("p", "cp-src", C.t("im_note", { t: C.nf(med("tax"), 0), e: C.nf(med("ets"), 0), n: pts.length })));
  });
})();
