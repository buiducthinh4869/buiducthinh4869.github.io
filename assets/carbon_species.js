/* Carbon atlas: Act III, section 7 (EU ETS daily price, events, surprises, brush). Sections 8 and 9 are in carbon_match.js.
   Its text table also holds the strings of sections 8 and 9.
   Uses C.seg, C.opt, C.axisTitle from carbon_price.js and C.mark from carbon_scope.js. Text in CP.TX (EN, VI); numbers from the JSON files. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3 || !C.seg) return;
  C.add({
    eu_take: "{n} regulatory events between {a} and {b}. The price ranged from €{lo} to €{hi} a tonne.", eu_y: "€ a tonne",
    eu_sur: "Price surprise on event days (%)", eu_all: "All years", eu_ph: "Phase {p}", eu_ev: "Surprise: {v}%", eu_brush: "Drag here to zoom",
    fl_tax: "Carbon taxes in force", fl_ets: "Trading systems in force", fl_key: "How to read a flower", s0: "Electricity and heat", s1: "Industry",
    s2: "Mining and extraction", s3: "Transport", s4: "Aviation", s5: "Buildings", s6: "Agriculture fuel use", s7: "Agricultural emissions",
    s8: "Waste", s9: "Land use and forestry", r0: "Point of regulation", r1: "Allocation", r2: "Price or supply controls", r3: "Offsets",
    upstream: "upstream (fuel suppliers)", downstream: "downstream (emitters)", mixed: "mixed", unknown: "not stated", na: "not applicable",
    free: "mostly free", auction: "mostly auctioned", yes: "yes", no: "no", fl_cov: "Sectors covered: {v}", fl_nocov: "No sector listed",
    ht_title: "Which sectors of {c} have paid a carbon price, {a} to {b}?", power: "Electricity and heat", energy: "Other energy industries",
    manuf: "Manufacturing", transport: "Transport", buildings: "Buildings", agri: "Farming and fishing (fuel)", process: "Industrial processes",
    ht_c0: "No price",
    fx_take: "In {y}, {n} countries used both a tax and trading at the national level (counting the EU ETS for its members). In {c} of them, one part of the effective price was at most twice the other.",
    fx_x: "Effective price from taxes, 2021 US$", fx_y: "Effective price from trading, 2021 US$", fx_eq: "Same price from both", fx_t: "From taxes:",
    fx_e: "From trading:", im_x: "Listed price, US$ a tonne (2021 dollars, log scale)", im_y: "Price implied by revenue, US$ a tonne (log scale)", im_eq: "Revenue matches the listed price",
    im_note: "Median ratio of implied to listed price: taxes {t}%, trading systems {e}% ({n} instruments, latest year with revenue).",
    im_r: "Implied / listed: {v}%",
    eu_title: "On regulatory event days the EU permit price changed by up to {v}% in a day; over {a}–{b} it ranged from €{lo} to €{hi} a tonne",
    eu_k1: "Daily permit price", eu_k2: "Regulatory event", eu_k3: "Price up on the event day", eu_k4: "Price down", eu_k5: "Whole period (drag to zoom)",
    eu_cap: "Bars are cut at ±{c}%; {n} events go beyond (largest {v}%), marked ▲ or ▼.", eu_ann: "{d}: {v}%"
  }, {
    eu_take: "Có {n} sự kiện điều tiết từ {a} đến {b}. Giá dao động từ {lo} đến {hi} euro mỗi tấn.", eu_y: "Euro mỗi tấn",
    eu_sur: "Cú sốc giá trong ngày sự kiện (%)", eu_all: "Mọi năm", eu_ph: "Giai đoạn {p}", eu_ev: "Cú sốc: {v}%", eu_brush: "Kéo ở đây để phóng to",
    fl_tax: "Thuế carbon đang áp dụng", fl_ets: "Thị trường carbon đang áp dụng", fl_key: "Cách đọc một bông hoa", s0: "Điện và nhiệt",
    s1: "Công nghiệp", s2: "Khai khoáng", s3: "Giao thông", s4: "Hàng không", s5: "Tòa nhà", s6: "Nhiên liệu nông nghiệp",
    s7: "Phát thải nông nghiệp", s8: "Chất thải", s9: "Đất và rừng", r0: "Khâu thu", r1: "Phân bổ hạn ngạch", r2: "Kiểm soát giá hoặc nguồn cung",
    r3: "Tín chỉ bù trừ", upstream: "thượng nguồn (nhà cung cấp nhiên liệu)", downstream: "hạ nguồn (nguồn phát thải)", mixed: "hỗn hợp",
    unknown: "không nêu", na: "không áp dụng", free: "phần lớn miễn phí", auction: "phần lớn đấu giá", yes: "có", no: "không",
    fl_cov: "Ngành chịu giá: {v}", fl_nocov: "Không nêu ngành", ht_title: "Những ngành nào của {c} đã chịu giá carbon, {a} đến {b}?",
    power: "Điện và nhiệt", energy: "Năng lượng khác", manuf: "Chế biến, chế tạo", transport: "Giao thông", buildings: "Tòa nhà",
    agri: "Nông, thủy sản (nhiên liệu)", process: "Quy trình công nghiệp", ht_c0: "Chưa có giá",
    fx_take: "Năm {y}, {n} nước dùng cả thuế và thị trường carbon ở cấp quốc gia (tính cả EU ETS cho các nước thành viên). Ở {c} nước trong số đó, phần giá hiệu dụng này không lớn hơn hai lần phần kia.",
    fx_x: "Giá hiệu dụng từ thuế, USD năm 2021", fx_y: "Giá hiệu dụng từ thị trường carbon, USD năm 2021", fx_eq: "Hai công cụ cho cùng mức giá",
    fx_t: "Từ thuế:", fx_e: "Từ thị trường carbon:", im_x: "Giá niêm yết, US$ mỗi tấn (USD năm 2021, thang log)", im_y: "Giá suy ra từ số thu, US$ mỗi tấn (thang log)",
    im_eq: "Số thu khớp với giá niêm yết",
    im_note: "Tỷ lệ trung vị giữa giá suy ra và giá niêm yết: thuế {t}%, thị trường carbon {e}% ({n} công cụ, năm gần nhất có số thu).",
    im_r: "Suy ra / niêm yết: {v}%",
    eu_title: "Trong các ngày có sự kiện điều tiết, giá giấy phép EU thay đổi tới {v}% trong một ngày; giai đoạn {a}–{b} giá dao động từ {lo} đến {hi} euro mỗi tấn",
    eu_k1: "Giá giấy phép hằng ngày", eu_k2: "Sự kiện điều tiết", eu_k3: "Giá tăng trong ngày sự kiện", eu_k4: "Giá giảm", eu_k5: "Toàn giai đoạn (kéo để phóng to)",
    eu_cap: "Cột bị cắt ở ±{c}%; {n} sự kiện vượt quá (lớn nhất {v}%), đánh dấu ▲ hoặc ▼.", eu_ann: "{d}: {v}%"
  });
  var seg = C.seg, opt = C.opt, axisTitle = C.axisTitle;

  // ------------------------------------------------------------------ 7. EU ETS daily price, events, surprises, brush
  C.mount("euets", ["euets"], function (fig, E) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), f = C.meta.facts;
    var t0 = new Date(E.t0 + "T00:00:00Z"), day = function (d) { return new Date(t0.getTime() + d * 864e5); };
    var pts = E.d.map(function (d, i) { return { t: day(d), p: E.p[i] }; });
    var ev = E.ev.map(function (e) { return { t: day(e[0]), s: e[1], v: e[2] }; });
    var m = { t: 18, r: 12, l: 40 }, h1 = nar ? 220 : 280, h2 = 90, h3 = 44, gap = 44, H = m.t + h1 + gap + h2 + gap + h3 + 22;
    var full = d3.extent(pts, function (q) { return q.t; });
    var x = d3.scaleUtc().domain(fig._dom || full).range([m.l, w - m.r]), xc = d3.scaleUtc().domain(full).range([m.l, w - m.r]);
    var y = d3.scaleLinear().range([m.t + h1, m.t]);
    // the surprise strip is cut at a round number above 1.6 times the 95th percentile, so one event does not flatten it
    var absv = ev.map(function (e) { return Math.abs(e.v); }).sort(d3.ascending);
    var cap = Math.max(5, Math.ceil(1.6 * d3.quantile(absv, 0.95) / 5) * 5), over = ev.filter(function (e) { return Math.abs(e.v) > cap; });
    var ys = d3.scaleLinear().domain([-cap, cap]).range([m.t + h1 + gap + h2, m.t + h1 + gap]).clamp(true);
    var yc = d3.scaleLinear().domain([0, d3.max(pts, function (q) { return q.p; })]).range([H - 22, H - 22 - h3]);
    var svg = C.svg(plot, w, H, "EU ETS");
    var cid = "cp-eu-clip";
    svg.append("defs").append("clipPath").attr("id", cid).append("rect").attr("x", m.l).attr("y", 0).attr("width", w - m.l - m.r).attr("height", H);
    var gAx = svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (m.t + h1) + ")");
    var gAy = svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)");
    var gS = svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)");
    axisTitle(svg, m.l + 4, m.t - 6, C.t("eu_y"));
    axisTitle(svg, m.l + 4, m.t + h1 + gap - 4, C.t("eu_sur"));
    var body = svg.append("g").attr("clip-path", "url(#" + cid + ")");
    var line = body.append("path").attr("fill", "none").attr("stroke", C.KEY.ets).attr("stroke-width", 1.2);
    var gT = body.append("g"), gB = body.append("g"), gA = svg.append("g");
    var isoD = function (q) { var d = String(q).split("-"); return C.vi() ? +d[2] + "/" + +d[1] + "/" + d[0] : C.month(+d[1]) + " " + +d[2] + ", " + d[0]; };
    svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", ys(0)).attr("y2", ys(0)).attr("stroke", C.RULE);
    svg.append("path").attr("d", d3.area().x(function (q) { return xc(q.t); }).y0(yc(0)).y1(function (q) { return yc(q.p); })(pts.filter(function (q, i) { return i % 3 === 0; })))
      .attr("fill", C.RAMP.ets[1]);
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (H - 22) + ")").call(d3.axisBottom(xc).ticks(nar ? 4 : 10).tickSizeOuter(0));
    axisTitle(svg, w - m.r, H - 22 - h3 - 4, C.t("eu_brush"), "end").style("font-size", "11px");
    var focus = svg.append("g").style("display", "none");
    focus.append("line").attr("y1", m.t).attr("y2", m.t + h1).attr("stroke", C.MUTED).attr("stroke-dasharray", "2 2");
    focus.append("circle").attr("r", 3.5).attr("fill", C.KEY.ets);
    var fmt = d3.utcFormat("%Y-%m-%d"), bisect = d3.bisector(function (q) { return q.t; }).left;
    function draw(anim) {
      var dom = x.domain(), vis = pts.filter(function (q) { return q.t >= dom[0] && q.t <= dom[1]; });
      y.domain([0, (d3.max(vis, function (q) { return q.p; }) || 1) * 1.08]).nice();
      var tt = anim ? svg.transition().duration(C.dur(450)) : null;
      function ap(s) { return tt ? s.transition(tt) : s; }
      ap(gAx).call(d3.axisBottom(x).ticks(nar ? 4 : 10).tickSizeOuter(0));
      ap(gAy).call(d3.axisLeft(y).ticks(5));
      ap(gS).call(d3.axisLeft(ys).ticks(3).tickFormat(function (v) { return v + "%"; }));
      var step = Math.max(1, Math.floor(vis.length / (w * 1.5)));
      ap(line).attr("d", d3.line().x(function (q) { return x(q.t); }).y(function (q) { return y(q.p); })(vis.filter(function (q, i) { return i % step === 0; })));
      var vev = ev.filter(function (e) { return e.t >= dom[0] && e.t <= dom[1]; });
      var tk = gT.selectAll("line").data(vev, function (e) { return +e.t + e.s; }).join("line")
        .attr("y1", m.t + h1 - 7).attr("y2", m.t + h1).attr("stroke", C.INK).attr("stroke-width", 1);
      ap(tk).attr("x1", function (e) { return x(e.t); }).attr("x2", function (e) { return x(e.t); });
      var bw = Math.max(1.5, Math.min(6, (w - m.l - m.r) / Math.max(40, vev.length * 2.2)));
      var bars = gB.selectAll("rect").data(vev, function (e) { return +e.t + e.s; }).join("rect").attr("width", bw).attr("tabindex", 0)
        .attr("fill", function (e) { return e.v >= 0 ? C.KEY.ets : C.KEY.tax; }).attr("aria-label", function (e) { return fmt(e.t) + ": " + e.s; });
      ap(bars).attr("x", function (e) { return x(e.t) - bw / 2; }).attr("y", function (e) { return Math.min(ys(0), ys(e.v)); }).attr("height", function (e) { return Math.max(1, Math.abs(ys(e.v) - ys(0))); });
      var mk = gB.selectAll("text").data(vev.filter(function (e) { return Math.abs(e.v) > cap; }), function (e) { return +e.t + e.s; }).join("text")
        .attr("text-anchor", "middle").style("font-size", "9px").attr("fill", function (e) { return e.v >= 0 ? C.KEY.ets : C.KEY.tax; }).text(function (e) { return e.v > 0 ? "▲" : "▼"; });
      ap(mk).attr("x", function (e) { return x(e.t); }).attr("y", function (e) { return e.v > 0 ? ys(cap) - 2 : ys(-cap) + 9; });
      // annotations: the largest events inside the shown dates, on the price line
      gA.selectAll("*").remove();
      // full text, wrapped in a box of at most maxW px; boxes never overlap (Thinh, 2026-12-10: no cut descriptions)
      var top = vev.slice().sort(function (a, b) { return Math.abs(b.v) - Math.abs(a.v); }).slice(0, nar ? 2 : 3), used = [], boxes = [], legs = [];
      var maxW = nar ? Math.min(210, w - m.l - m.r - 10) : 250, LH = 13;
      top.sort(function (a, b) { return a.t - b.t; }).forEach(function (e) {
        var i = Math.min(pts.length - 1, bisect(pts, e.t)), q = pts[i], ax = x(q.t), ay = y(q.p);
        var tx = gA.append("text").attr("class", "k halo cp-ann");
        var hd = tx.append("tspan").style("font-weight", 600).text(C.t("eu_ann", { d: isoD(fmt(e.t)), v: (e.v > 0 ? "+" : "") + C.nf(e.v, 0) }));
        var lines = [hd], cur = tx.append("tspan").attr("lang", "en"), words = String(e.s).split(/\s+/), ln = "";
        lines.push(cur);
        words.forEach(function (wd) {
          var t2 = ln ? ln + " " + wd : wd; cur.text(t2);
          if (cur.node().getComputedTextLength() > maxW && ln) { cur.text(ln); cur = tx.append("tspan").attr("lang", "en").text(wd); lines.push(cur); ln = wd; } else ln = t2;
        });
        var tw = d3.max(lines, function (t) { return t.node().getComputedTextLength(); }), th = lines.length * LH;
        // the box must clear other boxes and the price line under it; try right of the event, then left of it
        var ty = null, x0 = null, cands = [ax - 6, ax - tw + 6].map(function (v) { return Math.max(m.l + 2, Math.min(w - m.r - tw - 2, v)); });
        if (ax > w * 0.6) cands.reverse();
        cands.some(function (cx) {
          var t0 = x.invert(cx - 4), t1 = x.invert(cx + tw + 4), pmax = d3.max(vis, function (q2) { return q2.t >= t0 && q2.t <= t1 ? q2.p : null; }), lineTop = pmax == null ? Infinity : y(pmax);
          for (var yy = m.t + 4; yy + th <= m.t + h1 - 10; yy += 4) {
            var bb = { x0: cx - 4, x1: cx + tw + 4, y0: yy, y1: yy + th + 2 };
            if (bb.y1 + 4 > lineTop) break;
            var free = boxes.every(function (z) { return bb.x1 < z.x0 || bb.x0 > z.x1 || bb.y1 < z.y0 || bb.y0 > z.y1; })
              && legs.every(function (l) { return l.x < bb.x0 || l.x > bb.x1 || l.y1 < bb.y0 || l.y0 > bb.y1; })   // no leader through the box
              && boxes.every(function (z) { return ax < z.x0 || ax > z.x1 || z.y1 < bb.y1 || z.y0 > ay; });         // its leader through no box
            if (free && (ay > bb.y1 + 6 || ax < bb.x0 || ax > bb.x1)) { ty = yy; x0 = cx; boxes.push(bb); return true; }
          }
          return false;
        });
        if (ty == null) { tx.remove(); return; }
        lines.forEach(function (t, k) { t.attr("x", x0).attr("y", ty + 10 + k * LH); });
        var ly = ty + th + 1;
        legs.push({ x: ax, y0: ax >= x0 && ax <= x0 + tw ? ly : ty + 6, y1: ay });
        gA.append("line").attr("x1", ax).attr("x2", ax).attr("y1", ax >= x0 && ax <= x0 + tw ? ly : ty + 6).attr("y2", ay - 4).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
        gA.append("circle").attr("cx", ax).attr("cy", ay).attr("r", 3).attr("fill", "none").attr("stroke", C.INK);
        used.push(e);
      });
      var card = function (e) { return C.card({ h: fmt(e.t), sw: e.v >= 0 ? C.KEY.ets : C.KEY.tax, rows: [["", e.s]], m: [C.t("eu_ev", { v: (e.v > 0 ? "+" : "") + C.nf(e.v, 2) })] }); };
      C.hover(bars, card); C.hover(tk, card);
    }
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h1 - 8).attr("fill", "transparent").lower()
      .on("pointermove", function (evt) {
        var t = x.invert(d3.pointer(evt, svg.node())[0]), i = Math.min(pts.length - 1, bisect(pts, t)), q = pts[i];
        focus.style("display", null).attr("transform", "translate(" + x(q.t) + ",0)"); focus.select("circle").attr("cy", y(q.p));
        C.tip.show(evt, C.card({ h: fmt(q.t), sw: C.KEY.ets, rows: [["EU ETS:", C.t("eur", { v: C.nf(q.p, 2) })]] }));
      }).on("pointerleave", function () { focus.style("display", "none"); C.tip.hide(); });
    var brush = d3.brushX().extent([[m.l, H - 22 - h3], [w - m.r, H - 22]]).on("end", function (evt) {
      if (!evt.sourceEvent) return;
      var s = evt.selection;
      fig._dom = s ? [xc.invert(s[0]), xc.invert(s[1])] : null;
      x.domain(fig._dom || full); draw(true); mark();
    });
    var gBr = svg.append("g").attr("class", "cp-brush").call(brush);
    function mark() { gBr.call(brush.move, fig._dom ? [xc(fig._dom[0]), xc(fig._dom[1])] : null); }
    if (fig._dom) mark();
    draw(false);
    var kb = C.key(null, [{ k: "line", c: C.KEY.ets, t: C.t("eu_k1"), w: 1.4 }, { k: "box", c: C.INK, t: C.t("eu_k2") }, { k: "box", c: C.KEY.ets, t: C.t("eu_k3") },
      { k: "box", c: C.KEY.tax, t: C.t("eu_k4") }, { k: "box", c: C.RAMP.ets[1], t: C.t("eu_k5") }]);
    plot.insertBefore(kb, plot.firstChild);
    if (over.length) { var big0 = over.slice().sort(function (a, b) { return Math.abs(b.v) - Math.abs(a.v); })[0];
      plot.appendChild(C.el("p", "cp-src", C.t("eu_cap", { c: cap, n: over.length, v: (big0.v > 0 ? "+" : "") + C.nf(big0.v, 0) }))); }
    C.title(fig, C.t("eu_title", { v: C.nf(d3.max(ev, function (e) { return Math.abs(e.v); }), 0), a: f.eu_first.slice(0, 4), b: f.eu_last.slice(0, 4), lo: C.nf(f.eu_min, 2), hi: C.nf(f.eu_max, 2) }));
    // keyboard and touch alternative to the brush: the phases of the system
    var bar = fig.querySelector(".cp-eu-ph");
    if (!bar) { bar = C.el("div", "cp-bar se-text"); bar.classList.add("cp-eu-ph"); var sg = C.el("span", "se-seg"); sg.setAttribute("role", "group"); bar.appendChild(sg); fig.insertBefore(bar, fig.querySelector(".cp-plot")); }
    var ph = [["all", C.t("eu_all"), null], ["1", C.t("eu_ph", { p: "I" }) + " 2005–07", ["2005-01-01", "2007-12-31"]], ["2", C.t("eu_ph", { p: "II" }) + " 2008–12", ["2008-01-01", "2012-12-31"]],
      ["3", C.t("eu_ph", { p: "III" }) + " 2013–20", ["2013-01-01", "2020-12-31"]], ["4", C.t("eu_ph", { p: "IV" }) + " 2021–", ["2021-01-01", null]]];
    seg(bar.firstChild, ph.map(function (q) { return [q[0], q[1]]; }), fig._ph || "all", function (k) {
      fig._ph = k; var q = ph.filter(function (z) { return z[0] === k; })[0][2];
      fig._dom = q ? [new Date(q[0] + "T00:00:00Z"), q[1] ? new Date(q[1] + "T00:00:00Z") : full[1]] : null;
      x.domain(fig._dom || full); draw(true); mark();
    });
    var big = ev.slice().sort(function (a, b) { return Math.abs(b.v) - Math.abs(a.v); })[0];
    C.take(fig, C.t("eu_take", { n: f.eu_n_ev, a: isoD(f.eu_first), b: isoD(f.eu_last), lo: C.nf(f.eu_min, 2), hi: C.nf(f.eu_max, 2) }) + (big ? " " + (C.vi() ? "Cú sốc lớn nhất: " : "The largest surprise: ") + (big.v > 0 ? "+" : "") + C.nf(big.v, 1) + "%, " + isoD(fmt(big.t)) + " (" + big.s + ")." : ""));
  });

})();
