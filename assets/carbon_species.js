/* Carbon atlas: Act III (7 EU ETS daily price, 8 flowers and sector grid, 9 tax vs trading trails and revenue-implied price).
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
    fx_take: "By {y}, {n} countries used both a tax and trading at the national level (counting the EU ETS for its members). In {c} of them the two effective prices were within a factor of two.",
    fx_x: "Effective price from taxes, 2021 US$", fx_y: "Effective price from trading, 2021 US$", fx_eq: "Same price from both", fx_t: "From taxes:",
    fx_e: "From trading:", im_x: "Listed price, 2021 US$ (log)", im_y: "Price implied by revenue (log)", im_eq: "Revenue matches the listed price",
    im_note: "Median ratio of implied to listed price: taxes {t}%, trading systems {e}% ({n} instruments, latest year with revenue).",
    im_r: "Implied / listed: {v}%"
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
    fx_take: "Đến năm {y}, {n} nước dùng cả thuế và thị trường carbon ở cấp quốc gia (tính cả EU ETS cho các nước thành viên). Ở {c} nước trong số đó, hai mức giá hiệu dụng chênh nhau không quá hai lần.",
    fx_x: "Giá hiệu dụng từ thuế, USD năm 2021", fx_y: "Giá hiệu dụng từ thị trường carbon, USD năm 2021", fx_eq: "Hai công cụ cho cùng mức giá",
    fx_t: "Từ thuế:", fx_e: "Từ thị trường carbon:", im_x: "Giá niêm yết, USD năm 2021 (log)", im_y: "Giá suy ra từ số thu (log)",
    im_eq: "Số thu khớp với giá niêm yết",
    im_note: "Tỷ lệ trung vị giữa giá suy ra và giá niêm yết: thuế {t}%, thị trường carbon {e}% ({n} công cụ, năm gần nhất có số thu).",
    im_r: "Suy ra / niêm yết: {v}%"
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
    var smax = d3.max(ev, function (e) { return Math.abs(e.v); }) || 1;
    var ys = d3.scaleLinear().domain([-smax, smax]).range([m.t + h1 + gap + h2, m.t + h1 + gap]);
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
    var gT = body.append("g"), gB = body.append("g");
    svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", ys(0)).attr("y2", ys(0)).attr("stroke", C.RULE);
    svg.append("path").attr("d", d3.area().x(function (q) { return xc(q.t); }).y0(yc(0)).y1(function (q) { return yc(q.p); })(pts.filter(function (q, i) { return i % 3 === 0; })))
      .attr("fill", C.RAMP.ets[1]);
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (H - 22) + ")").call(d3.axisBottom(xc).ticks(nar ? 4 : 10).tickSizeOuter(0));
    axisTitle(svg, w - m.r, H - 22 - h3 - 4, C.t("eu_brush"), "end").style("font-size", "11px");
    var focus = svg.append("g").style("display", "none");
    focus.append("line").attr("y1", m.t).attr("y2", m.t + h1).attr("stroke", C.MUTED).attr("stroke-dasharray", "2 2");
    focus.append("circle").attr("r", 3.5).attr("fill", C.KEY.ets);
    var fmt = d3.utcFormat("%Y-%m-%d");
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
      var card = function (e) { return C.card({ h: fmt(e.t), sw: e.v >= 0 ? C.KEY.ets : C.KEY.tax, rows: [["", e.s]], m: [C.t("eu_ev", { v: (e.v > 0 ? "+" : "") + C.nf(e.v, 2) })] }); };
      C.hover(bars, card); C.hover(tk, card);
    }
    var bisect = d3.bisector(function (q) { return q.t; }).left;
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
    var isoD = function (q) { var d = String(q).split("-"); return C.vi() ? +d[2] + "/" + +d[1] + "/" + d[0] : C.month(+d[1]) + " " + +d[2] + ", " + d[0]; };
    C.take(fig, C.t("eu_take", { n: f.eu_n_ev, a: isoD(f.eu_first), b: isoD(f.eu_last), lo: C.nf(f.eu_min, 2), hi: C.nf(f.eu_max, 2) }) + (big ? " " + (C.vi() ? "Cú sốc lớn nhất: " : "The largest surprise: ") + (big.v > 0 ? "+" : "") + C.nf(big.v, 1) + "%, " + isoD(fmt(big.t)) + " (" + big.s + ")." : ""));
  });

  // ------------------------------------------------------------------ 8. flowers and the WCPD sector grid
  var RANK = [{ upstream: 3, mixed: 2, downstream: 1 }, { auction: 3, mixed: 2, free: 1 }, { yes: 3, no: 1 }, { yes: 3, no: 1 }];
  var RCOL = ["none", "#d9d5cb", "#9a968c", C.INK];
  function flower(svg, ins, R) {
    var t = ins.t, n = 10, g = svg.append("g").attr("transform", "translate(" + (R + 7) + "," + (R + 7) + ")");
    for (var i = 0; i < n; i++) {
      var a = (i / n) * 360, v = ins.sec[i];
      g.append("path").attr("d", "M0,0 C" + (R * 0.28) + "," + (-R * 0.35) + " " + (R * 0.22) + "," + (-R * 0.85) + " 0," + (-R) + " C" + (-R * 0.22) + "," + (-R * 0.85) + " " + (-R * 0.28) + "," + (-R * 0.35) + " 0,0Z")
        .attr("transform", "rotate(" + a + ")").attr("fill", v === 1 ? C.KEY[t] : "none").attr("fill-opacity", 0.85)
        .attr("stroke", v == null ? "#c9c4b8" : C.KEY[t]).attr("stroke-width", 0.7).attr("stroke-dasharray", v == null ? "1.5 1.5" : null);
    }
    var arc = d3.arc().innerRadius(R + 2.5).outerRadius(R + 5.5);
    ins.cl.forEach(function (c, k) {
      var r = (RANK[k] || {})[c] || 0;
      g.append("path").attr("d", arc({ startAngle: (k * 90 + 6) * Math.PI / 180, endAngle: (k * 90 + 84) * Math.PI / 180 }))
        .attr("fill", RCOL[r]).attr("stroke", r ? "none" : "#c9c4b8").attr("stroke-width", 0.5).attr("stroke-dasharray", r ? null : "1 1.5");
    });
    return g;
  }
  function flCard(ins) {
    var cov = ins.sec.map(function (v, i) { return v === 1 ? C.t("s" + i) : null; }).filter(Boolean);
    return C.card({ h: C.iname(ins) + " · " + C.jname(ins), sw: C.KEY[ins.t],
      rows: ins.cl.map(function (c, k) { return [C.t("r" + k) + ":", C.t(c === "free" && k === 1 ? "free" : c)]; }),
      m: [cov.length ? C.t("fl_cov", { v: cov.join(", ") }) : C.t("fl_nocov")] });
  }
  C.mount("finger", ["instruments", "wcpd"], function (fig, W, P) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), R = nar ? 22 : 26;
    // the key: one large flower with labels
    var kd = C.el("div", "cp-fgroup"); kd.appendChild(C.el("h4", null, C.t("fl_key"))); plot.appendChild(kd);
    var KR = nar ? 46 : 60, kw = Math.min(w, nar ? 360 : 640), kh = 2 * KR + (nar ? 70 : 100);
    var ks = C.svg(kd, kw, kh, C.t("fl_key"));
    var demo = { t: "tax", sec: [1, 1, 0, 1, null, 1, 0, 0, 0, 0], cl: ["upstream", "mixed", "no", "yes"] };
    var kg = flower(ks, demo, KR).attr("transform", "translate(" + (kw / 2) + "," + (kh / 2) + ")");
    for (var i = 0; i < 10; i++) {
      var a = (i / 10) * 2 * Math.PI, lx = Math.sin(a) * (KR + 14), ly = -Math.cos(a) * (KR + 14);
      kg.append("text").attr("x", lx).attr("y", ly + 3).attr("text-anchor", Math.abs(lx) < 4 ? "middle" : lx > 0 ? "start" : "end").style("font-size", nar ? "9px" : "10px").text(C.t("s" + i));
    }
    if (!nar) [[1, -1], [1, 1], [-1, 1], [-1, -1]].forEach(function (q, k) {
      kg.append("text").attr("x", q[0] * (KR + 24)).attr("y", q[1] * (KR + 34) + 3).attr("text-anchor", q[0] > 0 ? "start" : "end")
        .attr("class", "k").style("font-size", "10px").text(C.t("r" + k));
    });
    var note = C.el("p", "cp-src", C.vi() ? "Cánh tô màu: ngành chịu giá; cánh rỗng: không; cánh nét đứt: không nêu. Vòng ngoài, theo chiều kim đồng hồ từ góc trên bên phải: khâu thu, phân bổ, kiểm soát giá hoặc nguồn cung, tín chỉ bù trừ; đậm đến nhạt: thượng nguồn, hỗn hợp, hạ nguồn; đấu giá, hỗn hợp, miễn phí; có, không. Nét đứt: không áp dụng hoặc không nêu."
      : "Filled petal: covered; empty: not covered; dotted: not stated. Outer ring, clockwise from the top right: point of regulation, allocation, price or supply controls, offsets; dark to light: upstream, mixed, downstream; auctioned, mixed, free; yes, no. Dotted: not applicable or not stated.");
    kd.appendChild(note);
    var ins = W.ins.filter(function (d) { return d.s === "I" && !d.same && (d.t === "tax" || d.t === "ets"); })
      .sort(function (a, b) { return (a.y0 || 9999) - (b.y0 || 9999) || d3.ascending(a.n, b.n); });
    var cur = fig._c || "SWE";
    ["tax", "ets"].forEach(function (t) {
      var grp = C.el("div", "cp-fgroup"); grp.appendChild(C.el("h4", null, C.t(t === "tax" ? "fl_tax" : "fl_ets")));
      var box = C.el("div", "cp-flowers"); grp.appendChild(box); plot.appendChild(grp);
      ins.filter(function (d) { return d.t === t; }).forEach(function (d) {
        var b = C.el("button", "cp-flower"); b.type = "button";
        var nat = d.iso && d.iso.length === 3 && P.c[d.iso];
        b.setAttribute("aria-pressed", String(!!nat && d.iso === cur));
        b.setAttribute("aria-label", d.n);
        flower(d3.select(b).append("svg").attr("width", 2 * R + 14).attr("height", 2 * R + 14), d, R);
        b.appendChild(C.el("span", null, C.jname(d)));
        box.appendChild(b);
        d3.select(b).datum(d);
        C.hover(d3.select(b), flCard);
        if (nat) b.addEventListener("click", function () {
          fig._c = d.iso;
          fig.querySelectorAll(".cp-flower").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
          var hf = document.querySelector('figure[data-cp="heat"]'); if (hf && hf._set) hf._set(d.iso, true);
        });
        else b.style.cursor = "default";
      });
    });
    var cnt = function (t, f) { var s = ins.filter(function (d) { return d.t === t; }); return [s.filter(f).length, s.length]; };
    var de = cnt("ets", function (d) { return d.cl[0] === "downstream"; }), dt = cnt("tax", function (d) { return d.cl[0] === "downstream"; }),
      ut = cnt("tax", function (d) { return d.cl[0] === "upstream"; }), be = cnt("ets", function (d) { return d.sec[5] === 1; }), bt = cnt("tax", function (d) { return d.sec[5] === 1; });
    C.take(fig, C.vi() ? de[0] + " trong " + de[1] + " thị trường carbon đang áp dụng điều tiết trực tiếp nguồn phát thải; với thuế là " + dt[0] + " trong " + dt[1] + ", và " + ut[0] + " thuế thu ở nhà cung cấp nhiên liệu. " + bt[0] + " thuế và " + be[0] + " thị trường carbon phủ tòa nhà."
      : de[0] + " of " + de[1] + " trading systems in force regulate emitters directly; for taxes it is " + dt[0] + " of " + dt[1] + ", and " + ut[0] + " taxes are collected from fuel suppliers. " + bt[0] + " taxes and " + be[0] + " trading systems cover buildings.");
  });
  C.mount("heat", ["wcpd"], function (fig, P) {
    var cs = Object.keys(P.c).sort(function (a, b) { return C.name(a).localeCompare(C.name(b)); });
    var st = fig._st || (fig._st = { c: P.c.SWE ? "SWE" : cs[0] });
    var sel = fig.querySelector("#cp-heat-c");
    opt(sel, cs.map(function (k) { return [k, C.name(k)]; }), st.c);
    if (!fig._bound) { fig._bound = true; sel.addEventListener("change", function () { st.c = sel.value; fig._draw(); }); }
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), ny = P.y1 - P.y0 + 1;
    var m = { t: 6, r: 8, b: 24, l: nar ? 158 : 190 }, ch = nar ? 18 : 22, h = m.t + ch * P.groups.length + m.b;
    var x = d3.scaleBand().domain(d3.range(P.y0, P.y1 + 1)).range([m.l, w - m.r]).paddingInner(0.08);
    var cf = [C.NONE, C.RAMP.tax[3], C.RAMP.ets[3], C.RAMP.both[4]], cn = ["ht_c0", "tax", "ets", "both"];
    function draw() {
      plot.textContent = ""; sel.value = st.c;
      fig.querySelector("#cp-heat-title").textContent = C.t("ht_title", { c: C.name(st.c), a: P.y0, b: P.y1 });
      var svg = C.svg(plot, w, h, C.t("ht_title", { c: C.name(st.c), a: P.y0, b: P.y1 })), rows = P.c[st.c];
      P.groups.forEach(function (g, r) {
        svg.append("text").attr("x", m.l - 8).attr("y", m.t + ch * r + ch / 2 + 4).attr("text-anchor", "end").attr("class", "k").style("font-size", nar ? "10px" : "11px").text(C.t(g));
        var cells = [];
        for (var k = 0; k < ny; k++) cells.push({ g: g, y: P.y0 + k, v: +rows[r][k] });
        var cc = svg.append("g").selectAll("rect").data(cells).join("rect").attr("x", function (d) { return x(d.y); }).attr("y", m.t + ch * r + 1)
          .attr("width", x.bandwidth()).attr("height", ch - 2).attr("fill", function (d) { return cf[d.v]; });
        C.hover(cc, function (d) { return C.card({ h: C.name(st.c) + " · " + d.y, sw: d.v ? cf[d.v] : null, rows: [[C.t(d.g) + ":", C.t(cn[d.v])]] }); });
      });
      svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")")
        .call(d3.axisBottom(x).tickValues(x.domain().filter(function (y) { return y % (nar ? 10 : 5) === 0; })).tickSizeOuter(0));
      var lg = C.el("div", "cp-legend");
      [1, 2, 3, 0].forEach(function (v) { var s = C.el("span", "cp-lg-row"), sw = C.el("span", "cp-lg-sw"); sw.style.background = cf[v]; s.appendChild(sw); s.appendChild(C.el("span", "cp-lg-name", C.t(cn[v]))); lg.appendChild(s); });
      plot.appendChild(lg);
    }
    fig._set = function (iso, scroll) { st.c = iso; draw(); if (scroll) fig.scrollIntoView({ behavior: C.reduced() ? "auto" : "smooth", block: "center" }); };
    fig._draw = draw;
    draw();
  });

  // ------------------------------------------------------------------ 9. tax vs trading trails; revenue-implied price
  C.mount("fix", ["ecp"], function (fig, E) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), f = C.meta.facts, Y = E.years;
    var both = f.both || [];
    var data = Object.keys(E.c).map(function (k) {
      var c = E.c[k], pts = [];
      var bo = both.indexOf(k) >= 0;
      Y.forEach(function (y, i) { var t = c[1][i] || 0, e = c[2][i] || 0; if (bo ? t > 0 && e > 0 : t > 0 || e > 0) pts.push({ y: y, t: t, e: e }); });
      if (!bo) pts = pts.slice(-1);
      return pts.length ? { k: k, pts: pts, both: bo } : null;
    }).filter(Boolean);
    var mx = d3.max(data, function (d) { return d3.max(d.pts, function (p) { return Math.max(p.t, p.e); }); }) || 10;
    var s = Math.min(w, nar ? w : 520), m = { t: 14, r: 14, b: 40, l: 46 };
    var x = d3.scaleSymlog().constant(1).domain([0, mx * 1.1]).range([m.l, s - m.r]), y = d3.scaleSymlog().constant(1).domain([0, mx * 1.1]).range([s - m.b, m.t]);
    var tv = [0, 1, 3, 10, 30, 100].filter(function (v) { return v <= mx * 1.1; });
    var svg = C.svg(plot, s, s, C.t("fx_x") + " / " + C.t("fx_y"));
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (s - m.b) + ")").call(d3.axisBottom(x).tickValues(tv).tickFormat(d3.format("d")));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(tv).tickFormat(d3.format("d")));
    axisTitle(svg, s - m.r, s - 6, C.t("fx_x"), "end");
    axisTitle(svg, m.l + 4, m.t + 4, C.t("fx_y"));
    svg.append("line").attr("x1", x(0)).attr("y1", y(0)).attr("x2", x(mx * 1.1)).attr("y2", y(mx * 1.1)).attr("stroke", C.MUTED).attr("stroke-dasharray", "4 3");
    svg.append("text").attr("x", x(mx * 0.5)).attr("y", y(mx * 0.5) - 6).attr("text-anchor", "end").attr("class", "halo").style("font-size", "11px").text(C.t("fx_eq"));
    var ln = d3.line().x(function (p) { return x(p.t); }).y(function (p) { return y(p.e); });
    var g = svg.append("g").selectAll("g").data(data.sort(function (a, b) { return a.both - b.both; })).join("g").attr("tabindex", function (d) { return d.both ? 0 : null; })
      .attr("aria-label", function (d) { return C.name(d.k); });
    g.append("path").attr("d", function (d) { return ln(d.pts); }).attr("fill", "none").attr("stroke", function (d) { return d.both ? C.KEY.both : "#c9c4b8"; })
      .attr("stroke-width", 1.2).attr("stroke-opacity", 0.45);
    g.append("circle").attr("cx", function (d) { return x(d.pts[d.pts.length - 1].t); }).attr("cy", function (d) { return y(d.pts[d.pts.length - 1].e); })
      .attr("r", function (d) { return d.both ? 4 : 2.5; }).attr("fill", function (d) { var l = d.pts[d.pts.length - 1]; return d.both ? C.KEY.both : l.t > 0 ? C.KEY.tax : C.KEY.ets; });
    var lab = data.filter(function (d) { return d.both; }).map(function (d) { var l = d.pts[d.pts.length - 1]; return { d: d, px: x(l.t), py: y(l.e) }; }).sort(function (a, b) { return a.py - b.py; });
    var placed = [];
    // labels: estimated width, flipped to the left near the right edge, skipped when they would overlap one already placed
    lab.forEach(function (l) {
      var nm = C.name(l.d.k), tw = nm.length * 5.8, right = l.px + 6 + tw <= s - 2;
      l.x0 = right ? l.px + 6 : l.px - 6 - tw; l.x1 = l.x0 + tw;
      if (l.x0 < m.l) return;
      if (placed.some(function (q) { return Math.abs(q.py - l.py) < 12 && l.x0 < q.x1 + 4 && q.x0 < l.x1 + 4; })) return;
      placed.push(l);
      svg.append("text").attr("x", right ? l.px + 6 : l.px - 6).attr("y", l.py + 4).attr("text-anchor", right ? "start" : "end").attr("class", "k halo").style("font-size", "11px").text(nm);
    });
    g.on("pointerenter", function () { d3.select(this).raise().select("path").attr("stroke-width", 2.6); }).on("pointerleave", function () { d3.select(this).select("path").attr("stroke-width", 1.2); });
    C.hover(g, function (d) {
      var l = d.pts[d.pts.length - 1], c = E.c[d.k];
      return C.card({ h: C.name(d.k) + " · " + l.y, sw: d.both ? C.KEY.both : null, rows: [[C.t("fx_t"), C.t("usd", { v: C.price(l.t) })], [C.t("fx_e"), C.t("usd", { v: C.price(l.e) })]],
        spark: { years: [Y[0], Y[Y.length - 1]], series: [{ vals: c[1], color: C.KEY.tax }, { vals: c[2], color: C.KEY.ets }] } });
    });
    g.on("click", function (ev, d) { if (C.meta.names[d.k]) C.setCountry(d.k, true); });
    C.take(fig, C.t("fx_take", { y: f.ecp_last, n: f.n_both, c: f.n_close }));
  });
  C.mount("implied", ["instruments"], function (fig, W) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var pts = W.ins.filter(function (d) { return (d.t === "tax" || d.t === "ets") && !d.same && d.imp; }).map(function (d) {
      for (var i = d.imp.length - 1; i >= 0; i--) if (d.imp[i] > 0 && d.p[i] > 0) return { d: d, i: i, p: d.p[i], q: d.imp[i] };
      return null;
    }).filter(Boolean);
    if (!pts.length) throw new Error("no implied prices");
    var lo = d3.min(pts, function (p) { return Math.min(p.p, p.q); }) * 0.8, hi = d3.max(pts, function (p) { return Math.max(p.p, p.q); }) * 1.2;
    var s = Math.min(w, nar ? w : 420), m = { t: 14, r: 14, b: 40, l: 46 };
    var x = d3.scaleLog().domain([lo, hi]).range([m.l, s - m.r]), y = d3.scaleLog().domain([lo, hi]).range([s - m.b, m.t]);
    var tv = [0.001, 0.01, 0.1, 1, 10, 100, 1000].filter(function (v) { return v >= lo && v <= hi; }), tf = function (v) { return C.nf(v, v < 1 ? Math.round(-Math.log10(v)) : 0); };
    var svg = C.svg(plot, s, s, C.t("im_y"));
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (s - m.b) + ")").call(d3.axisBottom(x).tickValues(tv).tickFormat(tf));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(tv).tickFormat(tf));
    axisTitle(svg, s - m.r, s - 6, C.t("im_x"), "end");
    axisTitle(svg, m.l + 4, m.t + 4, C.t("im_y"));
    svg.append("line").attr("x1", x(lo)).attr("y1", y(lo)).attr("x2", x(hi)).attr("y2", y(hi)).attr("stroke", C.MUTED).attr("stroke-dasharray", "4 3");
    svg.append("text").attr("x", x(lo * 1.6) + 6).attr("y", y(lo * 1.6) + 4).attr("text-anchor", "start").attr("class", "halo").style("font-size", "11px").text(C.t("im_eq"));
    var dots = svg.append("g").selectAll("circle").data(pts).join("circle").attr("cx", function (p) { return x(p.p); }).attr("cy", function (p) { return y(p.q); }).attr("tabindex", 0)
      .attr("aria-label", function (p) { return p.d.n; });
    dots.each(function (p) { C.mark(d3.select(this), p.d.t, 4); });
    C.hover(dots, function (p) {
      return C.card({ h: C.iname(p.d) + " · " + C.jname(p.d) + " · " + (W.years[0] + p.i), sw: C.KEY[p.d.t],
        rows: [[C.vi() ? "Giá niêm yết:" : "Listed:", C.t("usd", { v: C.price(p.p) })], [C.vi() ? "Giá suy ra:" : "Implied:", C.t("usd", { v: C.price(p.q) })]],
        m: [C.t("im_r", { v: C.nf(100 * p.q / p.p, 0) })] });
    });
    // key: tax a solid dot, trading a ring (the same marks as the map and the swarm)
    var key = C.el("div", "cp-legend");
    ["tax", "ets"].forEach(function (t) {
      var row = C.el("span", "cp-lg-row"), sv = d3.select(row).append("svg").attr("width", 12).attr("height", 12);
      C.mark(sv.append("circle").attr("cx", 6).attr("cy", 6), t, 4);
      row.appendChild(C.el("span", "cp-lg-name", C.t(t))); key.appendChild(row);
    });
    plot.appendChild(key);
    function med(t) { return d3.median(pts.filter(function (p) { return p.d.t === t; }), function (p) { return 100 * p.q / p.p; }); }
    plot.appendChild(C.el("p", "cp-src", C.t("im_note", { t: C.nf(med("tax"), 0), e: C.nf(med("ets"), 0), n: pts.length })));
  });
})();
