/* Stock atlas, Part IV "One stock" (stocks_p4.js), laid out like section 12 of the Trade atlas (.sa-grid of panels):
   first sentence from the data, the two-model card (realised beat rate of the rank group instead of P(beat)), what adds
   to the estimate by block, valuation gap (ICC) against the sector, past estimates against outcomes (to 2022 only),
   cost panels of block D (stocks_p4_cost.js, exploratory) and the pinned stocks side by side. Follows SA.active("HPG")
   and the "focus" event. Text in SA.add (EN, VI); tooltips by SA.tip. Needs stocks_p3_util.js (SA.Q). */
(function () {
  "use strict";
  var SA = window.SA, d3 = window.d3, P = SA && SA.Q;
  if (!SA || !d3 || !P) return;
  var doc = document, C = SA.C, HZ4 = ["month", "quarter", "year"], LAST_OUT = "2022-11-30";

  SA.add({
    p4_week: "Week", p4_find: "Stock", p4_nodata: "{s} has no ranking in this edition: too little data.",
    p4_take: "{s} is ranked {r} of {n} for {h} by fm-0.9, with a calibrated estimate of {e} against the market. In 2020–2022, {b} of the stocks in this rank group beat the market; at this horizon: {v}.",
    p4_take2: "{s} is ranked {r} of {n} for {h} by fm-0.9, with a calibrated estimate of {e} against the market. At this horizon: {v}.",
    p4_who: "{n} · {c}", p4_full: "Four stocks are pinned already: showing {s} without pinning it.", p4_notrk: "not ranked",
    p4_card: "The two models side by side", p4_cards: "Rank, estimate against the market, the range that holds 80% of the time, and the share of the stock's rank group that beat the market in 2020–2022 (realised). Grey: no clear difference yet. The beat share is kept for fm-0.9 only.",
    p4_hz: "Horizon", p4_rk: "Rank", p4_est: "Calibrated estimate", p4_rng: "80% range", p4_bt: "Beat share", p4_nov3: "No estimate of either model for this stock.",
    p4_gate: "{m}, {h}: {v}", p4_cell: "{a} of {b}",
    p4_blk: "What adds to the estimate, {h}", p4_blks: "fm-0.9, points of the calibrated estimate (as in Part I) by block of signals. The bars add up to the total.",
    p4_tot: "Total", p4_base: "Base", p4_miss: "Missing data", p4_trend: "Trend", p4_liq: "Liquidity", p4_flow: "Flows", p4_fund: "Fundamentals",
    p4_icc: "Valuation gap against the sector", p4_iccs: "ICC, the discount rate that makes the price match the value of expected earnings, in points above the market median. Line: the stock; dashed: the sector median.",
    p4_sec: "sector median", p4_icct: "On {d}, the ICC of {s} was {a} points from the market median; the sector median was {b}.",
    p4_past: "Past estimates against what happened", p4_pasts: "Line: the month estimate of the validation run, points. Dots: the excess return of the next month, known only to 2022; none is shown or used from 2023.",
    p4_est2: "Estimate", p4_out: "Outcome", p4_nopast: "No past estimate with an outcome for this stock.", p4_sealed: "from 2023 no outcome",
    p4_hit: "In {k} of {n} months the estimate and the outcome had the same sign; the model shows no clear difference yet at this horizon.",
    p4_hit2: "In {k} of {n} months the estimate and the outcome had the same sign.",
    p4_cmp: "The pinned stocks side by side", p4_cmps: "Calibrated estimate for the chosen horizon, in points; the table adds rank and the realised beat share of the rank group. Pin up to four stocks.",
    p4_cmp0: "Pin two or more stocks in the bar above or from the lists to compare them here.", p4_pe: "P/E · P/B · ROE", p4_x: "Remove {s}",
    p4_a11: "Estimate and outcome by month for {s}", p4_a11i: "ICC of {s} and of its sector", p4_unr: "n/a"
  }, {
    p4_week: "Tuần", p4_find: "Mã", p4_nodata: "{s} chưa có xếp hạng trong bản này: thiếu dữ liệu.",
    p4_take: "{s} xếp hạng {r} trên {n} cho {h} theo fm-0.9, với ước lượng đã hiệu chỉnh là {e} so với thị trường. Trong 2020–2022, {b} số mã cùng nhóm hạng vượt thị trường; ở tầm này: {v}.",
    p4_take2: "{s} xếp hạng {r} trên {n} cho {h} theo fm-0.9, với ước lượng đã hiệu chỉnh là {e} so với thị trường. Ở tầm này: {v}.",
    p4_who: "{n} · {c}", p4_full: "Đã ghim đủ bốn mã: đang xem {s} mà không ghim.", p4_notrk: "chưa xếp hạng",
    p4_card: "Hai mô hình cạnh nhau", p4_cards: "Hạng, ước lượng so với thị trường, khoảng chứa 80% khả năng, và tỷ lệ mã cùng nhóm hạng đã vượt thị trường trong 2020–2022 (thực tế). Màu xám: chưa thấy khác biệt rõ. Tỷ lệ vượt chỉ có cho fm-0.9.",
    p4_hz: "Tầm", p4_rk: "Hạng", p4_est: "Ước lượng đã hiệu chỉnh", p4_rng: "Khoảng 80%", p4_bt: "Tỷ lệ vượt", p4_nov3: "Mã này chưa có ước lượng của mô hình nào.",
    p4_gate: "{m}, {h}: {v}", p4_cell: "{a} trên {b}",
    p4_blk: "Điều gì góp vào ước lượng, {h}", p4_blks: "fm-0.9, điểm của ước lượng đã hiệu chỉnh (như Phần I) theo từng khối tín hiệu. Các thanh cộng lại bằng tổng.",
    p4_tot: "Tổng", p4_base: "Nền", p4_miss: "Thiếu dữ liệu", p4_trend: "Xu hướng", p4_liq: "Thanh khoản", p4_flow: "Dòng tiền", p4_fund: "Cơ bản",
    p4_icc: "Khoảng cách định giá so với ngành", p4_iccs: "ICC, tỷ lệ chiết khấu làm giá khớp với giá trị lợi nhuận kỳ vọng, tính bằng điểm trên trung vị thị trường. Đường liền: mã; nét đứt: trung vị ngành.",
    p4_sec: "trung vị ngành", p4_icct: "Ngày {d}, ICC của {s} lệch {a} điểm so với trung vị thị trường; trung vị ngành là {b}.",
    p4_past: "Ước lượng trước đây so với điều đã xảy ra", p4_pasts: "Đường: ước lượng tầm tháng của bản kiểm định, điểm. Chấm: lợi suất vượt thị trường của tháng sau, chỉ biết đến 2022; từ 2023 không hiển thị và không dùng.",
    p4_est2: "Ước lượng", p4_out: "Kết quả", p4_nopast: "Mã này chưa có ước lượng cũ nào có kết quả.", p4_sealed: "từ 2023 không có kết quả",
    p4_hit: "Trong {k} trên {n} tháng, ước lượng và kết quả cùng dấu; ở tầm này mô hình chưa thấy khác biệt rõ.",
    p4_hit2: "Trong {k} trên {n} tháng, ước lượng và kết quả cùng dấu.",
    p4_cmp: "Các mã đã ghim cạnh nhau", p4_cmps: "Ước lượng đã hiệu chỉnh ở tầm đang chọn, tính bằng điểm; bảng thêm hạng và tỷ lệ vượt thực tế của nhóm hạng. Ghim tối đa bốn mã.",
    p4_cmp0: "Hãy ghim từ hai mã trở lên ở thanh phía trên hoặc từ các bảng để so sánh ở đây.", p4_pe: "P/E · P/B · ROE", p4_x: "Bỏ {s}",
    p4_a11: "Ước lượng và kết quả theo tháng của {s}", p4_a11i: "ICC của {s} và của ngành", p4_unr: "chưa có"
  });

  var S4 = { fig: null, D: null, sym: null, stock: {}, full: false };
  function cur() { return S4.sym || SA.active("HPG"); }
  function verdict(sb, m, h) { var r = sb.rows[m] && sb.rows[m][h]; return r ? r.verdict : "none"; }
  function cf(sb, m, h) { var c = sb.calib && sb.calib[m]; return c && c[h] != null ? c[h] : 1; }
  function ink(v, verd) { return verd === "none" || verd === "reverse" ? C.none : v >= 0 ? C.up : C.down; }

  // ------------------------------------------------------------------ line chart with a keyboard scrub (ICC, estimates)
  function lines(box, o) {
    P.clear(box);
    var W = P.width(box), nar = W < 520, ml = 38, mr = 10, mt = 8, mb = 24, H = o.H || (nar ? 190 : 220);
    var svg = P.svg(W, H, o.label), all = [];
    o.series.forEach(function (s) { s.d.forEach(function (r) { if (r[1] != null) all.push(r[1]); }); });
    (o.dots || []).forEach(function (r) { all.push(r[1]); });
    if (!all.length) return P.note(box);
    var t0 = o.series[0].d[0][0], t1 = o.series[0].d[o.series[0].d.length - 1][0];
    var x = d3.scaleTime().domain([new Date(t0), new Date(t1)]).range([ml, W - mr]);
    var dom = o.yd || [Math.min(0, d3.min(all)), Math.max(0, d3.max(all))];
    var y = d3.scaleLinear().domain(dom).nice().range([H - mb, mt]).clamp(true);
    y.ticks(4).forEach(function (v) { svg.appendChild(P.sv("line", { x1: ml, x2: W - mr, y1: y(v), y2: y(v), stroke: v === 0 ? C.muted : C.rule })); P.axisText(svg, ml - 4, y(v) + 4, SA.nf(v, o.dp || 0), "end"); });
    var spanY = (new Date(t1) - new Date(t0)) / 31557600000;
    (spanY >= 3 ? x.ticks(d3.timeYear.every(nar ? 2 : 1)) : x.ticks(d3.timeMonth.every(nar ? 6 : 3))).forEach(function (d) {
      var iso = d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-01";
      P.axisText(svg, x(d), H - 6, spanY >= 3 ? String(d.getFullYear()) : SA.date(iso, true), "middle");
    });
    if (o.split) {
      var xs = x(new Date(o.split));
      if (xs > ml && xs < W - mr) {
        svg.appendChild(P.sv("line", { x1: xs, x2: xs, y1: mt, y2: H - mb, stroke: C.muted, "stroke-dasharray": "2 3" }));
        if (o.splitTxt) P.axisText(svg, xs - 4, mt + 10, o.splitTxt, "end");
      }
    }
    o.series.forEach(function (s) {
      var d = d3.line().defined(function (r) { return r[1] != null; }).x(function (r) { return x(new Date(r[0])); }).y(function (r) { return y(r[1]); })(s.d);
      svg.appendChild(P.sv("path", { d: d, fill: "none", stroke: s.c, "stroke-width": s.w || 1.8, "stroke-dasharray": s.dash || null, "stroke-linejoin": "round" }));
    });
    (o.dots || []).forEach(function (r) { svg.appendChild(P.sv("circle", { cx: x(new Date(r[0])), cy: y(r[2] == null ? r[1] : r[2]), r: 2.6, fill: C.ink, "fill-opacity": 0.55 })); });
    var mark = P.sv("line", { y1: mt, y2: H - mb, stroke: C.ink, visibility: "hidden" }); svg.appendChild(mark);
    var ov = P.sv("rect", { x: ml, y: mt, width: W - ml - mr, height: H - mt - mb, fill: "transparent", tabindex: 0 });
    var base = o.series[0].d, at = base.length - 1;
    function show(i, ev) {
      at = Math.max(0, Math.min(base.length - 1, i)); var xx = x(new Date(base[at][0]));
      mark.setAttribute("x1", xx); mark.setAttribute("x2", xx); mark.setAttribute("visibility", "visible");
      var rr = ov.getBoundingClientRect();
      SA.tip.show(ev || { clientX: rr.left + xx, clientY: rr.top + 24 }, SA.date(base[at][0]), o.tip(at));
    }
    ov.addEventListener("mousemove", function (e) {
      var r = svg.getBoundingClientRect(), dt = x.invert((e.clientX - r.left) * W / r.width).getTime(), b = 0;
      base.forEach(function (q, i) { if (Math.abs(+new Date(q[0]) - dt) < Math.abs(+new Date(base[b][0]) - dt)) b = i; }); show(b, e);
    });
    ov.addEventListener("mouseleave", function () { SA.tip.hide(); mark.setAttribute("visibility", "hidden"); });
    ov.addEventListener("focus", function () { show(at); });
    ov.addEventListener("blur", function () { SA.tip.hide(); mark.setAttribute("visibility", "hidden"); });
    ov.addEventListener("keydown", function (e) { if (e.key === "ArrowLeft") { e.preventDefault(); show(at - 1); } else if (e.key === "ArrowRight") { e.preventDefault(); show(at + 1); } });
    svg.appendChild(ov); box.appendChild(svg);
    var lg = P.el("p", "sa-legend");
    o.keys.forEach(function (k) { var e = P.el("span", "sa-key" + (k[2] ? " sa-key-dot" : ""), k[1]); e.style.setProperty("--k", k[0]); lg.appendChild(e); });
    box.appendChild(lg);
  }

  // ------------------------------------------------------------------ panels
  function cardPanel(grid, ctx) {
    var pn = P.panel(grid, "sa-wide", SA.t("p4_card"), SA.t("p4_cards")), now = ctx.v3 && ctx.v3.now;
    if (!now || !(now["fm-0.9"] || now["struct-1.0"])) return P.note(pn, SA.t("p4_nov3"));
    var t = P.el("table", "sa-t3 sa-t3c"), th = P.el("tr");
    ["p4_hz", "p4_rk", "p4_est", "p4_rng", "p4_bt"].forEach(function (k) { th.appendChild(P.el("th", null, SA.t(k))); }); t.appendChild(th);
    ["fm-0.9", "struct-1.0"].forEach(function (m) {
      var g = P.el("tr", "sa-grp"), c = P.el("td", null, m); c.colSpan = 5; c.style.borderLeft = "4px solid " + SA.MC[m]; g.appendChild(c); t.appendChild(g);
      HZ4.forEach(function (h) {
        var r = (now[m] || {})[h], tr = P.el("tr"), vd = verdict(ctx.sb, m, h), e = r ? r[2] * cf(ctx.sb, m, h) : null;
        var hc = P.el("td", null, h === "week" ? SA.t("p4_week") : SA.t(h));
        if (h === SA.st.h) hc.className = "is-h";
        tr.appendChild(hc);
        var beat = m === "fm-0.9" && r && h !== "week" ? SA.beatOf(ctx.hero, r[0], h) : null;
        [r ? SA.t("p4_cell", { a: SA.nf(r[0]), b: SA.nf(r[1]) }) : "–", r ? SA.sp(e * 100, 2) : "–",
         r ? SA.sp(r[3] * 100, 0) + " … " + SA.sp(r[4] * 100, 0) : "–", beat != null ? SA.pct(beat) : "–"].forEach(function (v, j) {
          var td = P.el("td", "num", v); if (j === 1 && r) td.style.color = ink(e, vd); tr.appendChild(td);
        });
        tr.className = vd === "none" ? "is-none" : "";
        if (r) P.tip(tr, m + " · " + (h === "week" ? SA.t("p4_week") : SA.t(h)), [[SA.t("p4_est"), SA.sp(e * 100, 2)], [SA.t("p4_rng"), SA.sp(r[3] * 100, 0) + " … " + SA.sp(r[4] * 100, 0)], SA.t("v_" + vd)]);
        t.appendChild(tr);
      });
    });
    pn.appendChild(t);
  }

  function blocksPanel(grid, ctx) {
    var h = SA.st.h, pn = P.panel(grid, "", SA.t("p4_blk", { h: SA.t("hz_" + h) }), SA.t("p4_blks")), r = ctx.st.horizons && ctx.st.horizons[h], f = cf(ctx.sb, "fm-0.9", h);
    if (!r) return P.note(pn);
    var vd = verdict(ctx.sb, "fm-0.9", h), keys = [["trend", "p4_trend", C.groups.trend], ["liquidity", "p4_liq", C.groups.liquidity], ["flows", "p4_flow", C.groups.flows],
      ["fundamentals", "p4_fund", C.groups.fundamentals], ["missing", "p4_miss", C.muted], ["base", "p4_base", C.muted]];
    var vmax = 0.0001; keys.forEach(function (k) { vmax = Math.max(vmax, Math.abs((r.groups[k[0]] || 0) * f)); }); vmax = Math.max(vmax, Math.abs(r.mu * f));
    var ul = P.el("div", "sa-list");
    keys.concat([["mu", "p4_tot", C.ink]]).forEach(function (k) {
      var v = (k[0] === "mu" ? r.mu : r.groups[k[0]] || 0) * f * 100;
      var row = P.row({ name: SA.t(k[1]), v: v, vmax: vmax * 100, col: vd === "none" ? C.none : k[2], txt: P.sg(v, 2), tipT: SA.t(k[1]), tipL: [[SA.t("p4_est"), P.sg(v, 2) + " " + SA.t("pp_pts")], SA.t("v_" + vd)] });
      if (k[0] === "mu") row.classList.add("is-total"); ul.appendChild(row);
    });
    pn.appendChild(ul);
    if (vd === "none") pn.appendChild(P.el("p", "sa-note", SA.t("v_none") + "."));
  }

  function iccPanel(grid, ctx) {
    var pn = P.panel(grid, "", SA.t("p4_icc"), SA.t("p4_iccs")), ic = ctx.v3 && ctx.v3.icc;
    if (!ic || !ic.length) return P.note(pn);
    var l = ic[ic.length - 1], box = P.el("div"); pn.appendChild(box);
    pn.appendChild(P.el("p", "sa-note", SA.t("p4_icct", { d: SA.date(l[0]), s: ctx.sym, a: P.sg(l[1], 1), b: P.sg(l[2], 1) })));
    var col = SA.pinCol(ctx.sym) || C.ink;
    lines(box, { label: SA.t("p4_a11i", { s: ctx.sym }), dp: 0, tip: function (i) { return [[ctx.sym, P.sg(ic[i][1], 1)], [SA.t("p4_sec"), P.sg(ic[i][2], 1)]]; },
      series: [{ d: ic.map(function (r) { return [r[0], r[1]]; }), c: col }, { d: ic.map(function (r) { return [r[0], r[2]]; }), c: C.muted, dash: "4 3", w: 1.4 }],
      keys: [[col, ctx.sym], [C.muted, SA.t("p4_sec")]] });
  }

  function pastPanel(grid, ctx) {
    var pn = P.panel(grid, "sa-wide", SA.t("p4_past"), SA.t("p4_pasts")), past = ctx.v3 && ctx.v3.past;
    if (!past || !past.length) return P.note(pn, SA.t("p4_nopast"));
    var due = past.filter(function (r) { return r[2] != null && r[0] <= LAST_OUT; });
    if (!due.length) return P.note(pn, SA.t("p4_nopast"));
    var vd = verdict(ctx.sb, "struct-1.0", "month"), ec = vd === "none" ? C.none : SA.MC["struct-1.0"];
    var ov = due.map(function (r) { return r[2]; }).sort(d3.ascending), ev = past.map(function (r) { return r[1]; });
    var pad = function (lo, hi) { var m = (hi - lo) * 0.08 || 0.5; return [lo - m, hi + m]; };
    var ye = pad(Math.min(0, d3.min(ev)), Math.max(0, d3.max(ev))), yo = pad(Math.min(0, d3.quantile(ov, 0.03)), Math.max(0, d3.quantile(ov, 0.97)));
    var k = due.filter(function (r) { return r[1] * r[2] > 0; }).length, boxA = P.el("div"), boxB = P.el("div");
    pn.appendChild(P.el("p", "hs-take", SA.t(vd === "none" ? "p4_hit" : "p4_hit2", { k: SA.nf(k), n: SA.nf(due.length) })));
    pn.appendChild(boxA); pn.appendChild(boxB);
    var tip = function (i) { var r = past[i], o = r[0] <= LAST_OUT ? r[2] : null; return [[SA.t("p4_est2"), P.sg(r[1], 2)], [SA.t("p4_out"), o == null ? "–" : P.sg(o, 1)]]; };
    var est = past.map(function (r) { return [r[0], r[1]]; });
    lines(boxA, { label: SA.t("p4_a11", { s: ctx.sym }), yd: ye, dp: 1, H: 150, split: "2023-01-01", splitTxt: SA.t("p4_sealed"), tip: tip,
      series: [{ d: est, c: ec }], keys: [[ec, SA.t("p4_est2") + (vd === "none" ? " · " + SA.t("v_none") : "")]] });
    lines(boxB, { label: SA.t("p4_a11", { s: ctx.sym }), yd: yo, dp: 0, H: 190, split: "2023-01-01", tip: tip,
      series: [{ d: est, c: "none" }], dots: due, keys: [[C.ink, SA.t("p4_out"), true]] });
  }

  function cmpPanel(grid, ctx) {
    var pn = P.panel(grid, "sa-wide", SA.t("p4_cmp"), SA.t("p4_cmps")), pins = SA.st.s, k = P.hzIdx(), hz = SA.st.h;
    var rows = pins.map(function (s) { return P.bySym(ctx.hero)[s]; }).filter(Boolean);
    if (rows.length < 2) return pn.appendChild(P.el("p", "sa-note", SA.t("p4_cmp0")));
    var vd = ctx.hero.verdict[hz], vmax = 0.01; rows.forEach(function (r) { vmax = Math.max(vmax, Math.abs(r.cal[k])); });
    var ul = P.el("div", "sa-list");
    rows.forEach(function (r) {
      var v = r.cal[k], b = SA.beatOf(ctx.hero, r.r[k], hz);
      ul.appendChild(P.row({ lead: SA.nf(r.r[k]), name: r.s, sub: SA.name(r), edge: SA.pinCol(r.s), v: v, vmax: vmax, col: ink(v, vd), txt: SA.sp(v),
        on: function () { SA.emit("focus", r.s); }, tipT: r.s + " · " + SA.name(r), tipL: SA.stockLines(r, hz, ctx.hero) }));
    });
    pn.appendChild(ul);
    var t = P.el("table", "sa-t3"), th = P.el("tr");
    ["p4_find", "p4_rk", "p4_bt", "p4_pe"].forEach(function (c) { th.appendChild(P.el("th", null, SA.t(c))); }); t.appendChild(th);
    rows.forEach(function (r) {
      var tr = P.el("tr"), b = SA.beatOf(ctx.hero, r.r[k], hz), c0 = P.el("td", null, r.s); c0.style.borderLeft = "4px solid " + SA.pinCol(r.s); tr.appendChild(c0);
      [SA.nf(r.r[k]), b == null ? "–" : SA.pct(b), r.pe == null ? "–" : SA.nf(r.pe, 1) + " · " + SA.nf(r.pb, 2) + " · " + SA.nf(r.roe, 1) + "%"].forEach(function (v, j) { tr.appendChild(P.el("td", j < 2 ? "num" : "", v)); });
      t.appendChild(tr);
    });
    pn.appendChild(t);
    if (vd === "none") pn.appendChild(P.el("p", "sa-note", SA.t("v_none") + "."));
  }

  // ------------------------------------------------------------------ one render
  function render() {
    var fig = S4.fig, D = S4.D; if (!fig || !D) return;
    var hero = D[0], t1 = D[2], sb = D[3], sym = cur(), out = fig.querySelector(".sa-out");
    var row = P.bySym(hero)[sym], h = SA.st.h, k = P.hzIdx();
    function go(st) {
      if (sym !== cur()) return;
      P.clear(out);
      var bar = P.el("div", "hs-bar sa-bar"); out.appendChild(bar);
      bar.appendChild(P.search(hero, function (s) { S4.full = false; S4.sym = s; if (!SA.pin(s)) { S4.full = true; render(); } }));
      var pinned = SA.st.s.indexOf(sym) >= 0;
      if (!pinned) bar.appendChild(P.btn(SA.t("pp_pin"), false, function () { if (SA.pin(sym)) S4.sym = null; else { S4.full = true; render(); } }));
      else bar.appendChild(P.el("span", "sa-pinned", SA.t("pp_pinned")));
      if (S4.full) bar.appendChild(P.el("span", "sa-note sa-inline", SA.t("p4_full", { s: sym })));
      var who = P.el("div", "sa-who"); who.style.borderLeftColor = SA.pinCol(sym) || (row ? P.lcol(row.sec) : C.rule); out.appendChild(who);
      who.appendChild(P.el("span", "sa-who-s", sym));
      who.appendChild(P.el("span", "sa-who-n", (SA.name(st.name_vi ? { n_vi: st.name_vi, n_en: st.name_en } : (row || {})) || "") + (row ? " · " + SA.secName(row) : "")));
      if (row && row.cap != null) who.appendChild(P.el("span", "sa-who-c", SA.cap(row.cap)));
      var ctx = { sym: sym, st: st, v3: st.v3, row: row, hero: hero, t1: t1, sb: sb };
      var take;
      if (!row) take = SA.t("p4_nodata", { s: sym });
      else {
        var vd = hero.verdict[h], b = SA.beatOf(hero, row.r[k], h), v = SA.t("v_" + vd);
        take = SA.t(b == null ? "p4_take2" : "p4_take", { s: sym, r: SA.nf(row.r[k]), n: SA.nf(hero.n), h: SA.t("hz_" + h), e: SA.sp(row.cal[k]), b: b == null ? "" : SA.pct(b), v: v });
      }
      out.appendChild(P.el("p", "hs-take", take));
      var grid = P.el("div", "sa-grid"); out.appendChild(grid);
      if (row) {
        cardPanel(grid, ctx); blocksPanel(grid, ctx); iccPanel(grid, ctx); pastPanel(grid, ctx); P.cost(grid, ctx);
      }
      cmpPanel(grid, ctx);
    }
    if (S4.stock[sym]) return go(S4.stock[sym]);
    SA.stock(sym).then(function (st) { S4.stock[sym] = st; go(st); }).catch(function (e) { SA.fail(out, e); });
  }

  function mount(fig) {
    S4.fig = fig;
    return P.data().then(function (D) { S4.D = D; render(); });
  }
  doc.addEventListener("DOMContentLoaded", function () {
    var fig = doc.querySelector('[data-sa="one"]'); if (!fig) return;
    SA.lazy(fig, mount);
    SA.onLang(render); SA.onResize(render);
    SA.on("h", render); SA.on("m", render);
    SA.on("s", function () { S4.sym = null; S4.full = false; render(); });
    SA.on("focus", function (s) { S4.sym = s; S4.full = false; render(); });
    SA.on("full", function (s) { S4.sym = s; S4.full = true; render(); });
  });
})();
