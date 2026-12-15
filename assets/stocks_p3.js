/* Stock atlas, Part III "By sector" (stocks_p3.js). One sector at a time: input-cost index beside the median gross margin
   (block D, tier 1, exploratory), the cost pass-through coefficient with its range, how the ranking model ordered the sector,
   and today's ranking of its stocks. Block D tier 1 did not pass its gate: everything from tier1.json is labelled exploratory
   and drawn in SA.C.none. Text in SA.add (EN, VI); tooltips by SA.tip (textContent). Needs stocks_p3_util.js (SA.Q). */
(function () {
  "use strict";
  var SA = window.SA, d3 = window.d3, P = SA && SA.Q;
  if (!SA || !d3 || !P) return;
  var doc = document, C = SA.C;
  // ------------------------------------------------------------------ Part III
  SA.add({
    p3_pick: "Sector", p3_model: "Model", p3_cost: "Input costs and gross margin, {s}", p3_costs: "Top: index of input costs (2019 = 100). Bottom: median gross margin of the firms, %. The shaded years are the exploratory window.",
    p3_idx: "Input-cost index", p3_gm: "Gross margin, median (%)", p3_sealed: "from 2023 not used", p3_win: "window of the test",
    p3_pi: "How much of a cost move the sector passes on", p3_pis: "Dot: pass-through coefficient π. Bar: its range. 1 means the whole move passes into selling prices. Click a row to see the sector.",
    p3_ic: "How the model ordered the stocks of each sector", p3_ics: "Bar: rank correlation between the estimate and the realised result, 2020–2022. Mark: 2022 alone. 0 is no ordering at all. Click a row to choose the sector.",
    p3_rank: "Ranking of the stocks in {s}", p3_ranks: "Sorted by the model's rank at the chosen horizon; bar is the calibrated estimate in points. Click a stock to pin it.",
    p3_nob: "{s} has {n} ranked stocks.",
    p3_t1: "The index of input costs of {t} was {v} in {q} (2019 = 100); the median gross margin of its firms was {g}% in {gq}, the last quarter used.",
    p3_t1b: "Exploratory: the block has not passed its gate.",
    p3_fin: "The input–output block is not yet applied to banks, insurance, financial services and real estate.",
    p3_nob2: "The input–output block has no group for this sector.",
    p3_nobi: "No input-cost chart for this sector.",
    p3_icl: "{m}, {h}: the rank correlation was {a} in 2020–2022 and {b} in 2022 ({n} dates).",
    p3_flip: " The sign changed in 2022.", p3_ictail: " There is no test of its own at sector level: no clear difference yet.",
    p3_icn: "Too few stocks in this sector for a rank correlation.",
    p3_hit: "Direction hit", p3_rho: "Rank correlation (cost shock)", p3_nf: "Firms", p3_no: "Observations", p3_mae: "Error: model | naive",
    p3_tbl: "Table: tier-1 results by sector (exploratory)", p3_mem: "In this sector: {m}", p3_pil: "Pass-through π", p3_rng: "Range", p3_mk: "Market-wide, {h}",
    p3_lat: "{q}: index {i}; margin {g}", p3_a11: "Cost index and gross margin by quarter for {s}",
    p3_all: "all"
  }, {
    p3_pick: "Ngành", p3_model: "Mô hình", p3_cost: "Chi phí đầu vào và biên lợi nhuận gộp, {s}", p3_costs: "Trên: chỉ số chi phí đầu vào (2019 = 100). Dưới: biên lợi nhuận gộp trung vị của các doanh nghiệp, %. Vùng tô là giai đoạn thăm dò.",
    p3_idx: "Chỉ số chi phí đầu vào", p3_gm: "Biên lợi nhuận gộp, trung vị (%)", p3_sealed: "từ 2023 chưa dùng", p3_win: "giai đoạn kiểm tra",
    p3_pi: "Ngành chuyển bao nhiêu biến động chi phí sang giá", p3_pis: "Chấm: hệ số chuyển chi phí π. Vạch: dải của hệ số. Mốc 1 nghĩa là chuyển hết biến động vào giá bán. Bấm một dòng để xem ngành.",
    p3_ic: "Mô hình xếp thứ tự các mã của từng ngành ra sao", p3_ics: "Thanh: tương quan hạng giữa ước lượng và kết quả thực, 2020–2022. Dấu: riêng năm 2022. 0 nghĩa là không xếp được thứ tự nào. Bấm một dòng để chọn ngành.",
    p3_rank: "Bảng xếp hạng các mã trong ngành {s}", p3_ranks: "Xếp theo hạng của mô hình ở tầm đang chọn; thanh là ước lượng đã hiệu chỉnh, tính bằng điểm. Bấm một mã để ghim.",
    p3_nob: "Ngành {s} có {n} mã được xếp hạng.",
    p3_t1: "Chỉ số chi phí đầu vào của nhóm {t} là {v} vào {q} (2019 = 100); biên lợi nhuận gộp trung vị của các doanh nghiệp là {g}% vào {gq}, quý cuối cùng được dùng.",
    p3_t1b: "Thăm dò: khối này chưa qua cổng.",
    p3_fin: "Khối đầu vào–đầu ra chưa áp dụng cho ngân hàng, bảo hiểm, dịch vụ tài chính và bất động sản.",
    p3_nob2: "Khối đầu vào–đầu ra chưa có nhóm nào trong ngành này.",
    p3_nobi: "Không có hình chi phí đầu vào cho ngành này.",
    p3_icl: "{m}, {h}: tương quan hạng là {a} trong 2020–2022 và {b} riêng năm 2022 ({n} ngày).",
    p3_flip: " Dấu đã đổi trong năm 2022.", p3_ictail: " Cấp ngành không có phép thử riêng: chưa thấy khác biệt rõ.",
    p3_icn: "Ngành này có quá ít mã để tính tương quan hạng.",
    p3_hit: "Tỷ lệ đúng chiều", p3_rho: "Tương quan hạng (cú sốc chi phí)", p3_nf: "Số doanh nghiệp", p3_no: "Số quan sát", p3_mae: "Sai số: mô hình | ngây thơ",
    p3_tbl: "Bảng: kết quả tầng 1 theo ngành (thăm dò)", p3_mem: "Trong ngành này: {m}", p3_pil: "Hệ số chuyển π", p3_rng: "Dải", p3_mk: "Toàn thị trường, {h}",
    p3_lat: "{q}: chỉ số {i}; biên {g}", p3_a11: "Chỉ số chi phí và biên lợi nhuận gộp theo quý của {s}",
    p3_all: "tất cả"
  });

  var S3 = { sec: null, t1k: null, all: false, fig: null, data: null };

  function t1Map(hero, t1) {   // ICB code -> tier-1 sector keys with firms in it (ranked stocks only)
    if (t1._map) return t1._map;
    var by = P.bySym(hero), m = {};
    Object.keys(t1.firms).forEach(function (sym) {
      var r = by[sym]; if (!r) return;
      var k = t1.groups[t1.firms[sym].group].sector;
      (m[r.sec] = m[r.sec] || {}); (m[r.sec][k] = m[r.sec][k] || []).push(sym);
    });
    t1._map = m; return m;
  }
  P.t1Map = t1Map;
  function lastVal(ser, j) { for (var i = ser.length - 1; i >= 0; i--) if (ser[i][j] != null) return ser[i]; return null; }

  function drawCost(box, t1, key, code, hero) {
    var ser = t1.series[key]; P.clear(box);
    if (!ser) return P.note(box, SA.t("p3_nobi"));
    var W = P.width(box), nar = W < 520, ml = nar ? 34 : 44, mr = 10, h1 = nar ? 110 : 128, h2 = nar ? 90 : 104, gap = 30, mt = 8, mb = 24;
    var H = mt + h1 + gap + h2 + mb, svg = P.svg(W, H, SA.t("p3_a11", { s: SA.vi() ? t1.sectors.filter(function (s) { return s.k === key; })[0].vi : t1.sectors.filter(function (s) { return s.k === key; })[0].en }));
    var q0 = P.qi("2016Q1"), q1 = P.qi("2026Q4"), x = d3.scaleLinear().domain([q0, q1]).range([ml, W - mr]);
    var ci = ser.filter(function (r) { return r[1] != null; }), gm = ser.filter(function (r) { return r[2] != null; });
    var y1 = d3.scaleLinear().domain([Math.min(60, d3.min(ci, function (r) { return r[1]; })), d3.max(ci, function (r) { return r[1]; })]).nice().range([mt + h1, mt]);
    var g0 = d3.min(gm, function (r) { return r[2]; }), g1 = d3.max(gm, function (r) { return r[2]; }), pad = (g1 - g0) * 0.12 || 1;
    var y2 = d3.scaleLinear().domain([g0 - pad, g1 + pad]).nice().range([mt + h1 + gap + h2, mt + h1 + gap]);
    var w0 = x(P.qi("2019Q1") - 0.5), w1 = x(P.qi("2022Q3") + 0.5);
    [[mt, h1], [mt + h1 + gap, h2]].forEach(function (a) { svg.appendChild(P.sv("rect", { x: w0, y: a[0], width: w1 - w0, height: a[1], fill: "#f2efe8" })); });
    function axis(y, top, ht, fmt) {
      y.ticks(nar ? 3 : 4).forEach(function (v) {
        svg.appendChild(P.sv("line", { x1: ml, x2: W - mr, y1: y(v), y2: y(v), stroke: C.rule }));
        P.axisText(svg, ml - 5, y(v) + 4, SA.nf(v, fmt), "end");
      });
    }
    axis(y1, mt, h1, 0); axis(y2, mt + h1 + gap, h2, 0);
    for (var yr = 2016; yr <= 2026; yr += nar ? 2 : 1) P.axisText(svg, x(yr * 4), H - 6, String(yr), "middle");
    svg.appendChild(P.sv("line", { x1: ml, x2: W - mr, y1: y1(100), y2: y1(100), stroke: C.muted, "stroke-dasharray": "3 3" }));
    var col = P.lcol(code);
    function path(rows, j, y, c, w) {
      var d = d3.line().defined(function (r) { return r[j] != null; }).x(function (r) { return x(P.qi(r[0])); }).y(function (r) { return y(r[j]); })(rows);
      svg.appendChild(P.sv("path", { d: d, fill: "none", stroke: c, "stroke-width": w || 1.8, "stroke-linejoin": "round" }));
    }
    path(ser, 1, y1, col); path(ser, 2, y2, C.ink, 1.8);
    P.axisText(svg, ml, mt + 10, SA.t("p3_idx"), "start", C.ink); svg.lastChild.setAttribute("dx", 4);
    P.axisText(svg, ml, mt + h1 + gap + 10, SA.t("p3_gm"), "start", C.ink); svg.lastChild.setAttribute("dx", 4);
    P.axisText(svg, x(P.qi("2022Q3") + 0.5) + 6, y2(g1 + pad * 0.2), SA.t("p3_sealed"), "start");
    var sx = x(P.qi("2022Q3") + 0.5) + 6; svg.lastChild.setAttribute("y", mt + h1 + gap + h2 / 2);
    if (W - mr - sx < 90) { svg.lastChild.setAttribute("text-anchor", "end"); svg.lastChild.setAttribute("x", W - mr); svg.lastChild.setAttribute("y", mt + h1 + gap + h2 - 6); }
    P.axisText(svg, (w0 + w1) / 2, mt + h1 - 5, SA.t("p3_win"), "middle");
    // hover and arrow keys over the quarters
    var mark = P.sv("line", { y1: mt, y2: mt + h1 + gap + h2, stroke: C.ink, "stroke-width": 1, visibility: "hidden" });
    svg.appendChild(mark);
    var ov = P.sv("rect", { x: ml, y: mt, width: W - mr - ml, height: h1 + gap + h2, fill: "transparent", tabindex: 0 });
    var qs = ser.map(function (r) { return r[0]; }), at = qs.length - 1;
    function show(i, ev) {
      at = Math.max(0, Math.min(qs.length - 1, i)); var r = ser[at], xx = x(P.qi(r[0]));
      mark.setAttribute("x1", xx); mark.setAttribute("x2", xx); mark.setAttribute("visibility", "visible");
      SA.tip.show(ev || { target: ov, clientX: ov.getBoundingClientRect().left + xx, clientY: ov.getBoundingClientRect().top + 20 }, SA.qlab(r[0]),
        [[SA.t("p3_idx"), r[1] == null ? "–" : SA.nf(r[1], 1)], [SA.t("p3_gm"), r[2] == null ? "–" : SA.nf(r[2], 1)]]);
    }
    ov.addEventListener("mousemove", function (e) { var r = svg.getBoundingClientRect(), xs = x.invert((e.clientX - r.left) * W / r.width); show(Math.round(xs) - q0, e); });
    ov.addEventListener("mouseleave", function () { SA.tip.hide(); mark.setAttribute("visibility", "hidden"); });
    ov.addEventListener("focus", function () { show(at); });
    ov.addEventListener("blur", function () { SA.tip.hide(); mark.setAttribute("visibility", "hidden"); });
    ov.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { e.preventDefault(); show(at - 1); } else if (e.key === "ArrowRight") { e.preventDefault(); show(at + 1); }
    });
    svg.appendChild(ov); box.appendChild(svg);
  }

  function drawPi(box, t1, hero, selKey) {
    P.clear(box);
    var rows = t1.sectors.slice().sort(function (a, b) { return b.pi - a.pi; });
    var W = P.width(box), nar = W < 520, ml = nar ? 92 : 130, mr = 8, rh = 30, mt = 6, mb = 24, H = mt + rows.length * rh + mb;
    var svg = P.svg(W, H, SA.t("p3_pi"));
    var lo = Math.min(0.8, d3.min(rows, function (r) { return r.pi_lo; })) - 0.03, hi = Math.max(1.1, d3.max(rows, function (r) { return r.pi_hi; })) + 0.03;
    var x = d3.scaleLinear().domain([lo, hi]).range([ml, W - mr]);
    x.ticks(nar ? 4 : 6).forEach(function (v) { svg.appendChild(P.sv("line", { x1: x(v), x2: x(v), y1: mt, y2: H - mb, stroke: C.rule })); P.axisText(svg, x(v), H - 8, SA.nf(v, 1)); });
    svg.appendChild(P.sv("line", { x1: x(1), x2: x(1), y1: mt, y2: H - mb, stroke: C.ink, "stroke-dasharray": "3 3" }));
    rows.forEach(function (r, i) {
      var y = mt + i * rh + rh / 2, sel = r.k === selKey, g = P.sv("g", { class: "sa-prow", role: "button", "aria-label": (SA.vi() ? r.vi : r.en) });
      g.appendChild(P.sv("rect", { x: 0, y: y - rh / 2, width: W, height: rh, fill: sel ? "#f2efe8" : "transparent" }));
      var nm = SA.vi() ? r.vi : r.en; if (nm.length > (nar ? 14 : 20)) nm = nm.slice(0, nar ? 13 : 19) + "…";
      g.appendChild(P.sv("text", { x: 4, y: y + 4, fill: C.ink, "font-size": 12, "font-weight": sel ? 600 : 400 }, nm));
      g.appendChild(P.sv("line", { x1: x(r.pi_lo), x2: x(r.pi_hi), y1: y, y2: y, stroke: sel ? C.ink : C.none, "stroke-width": 3, "stroke-linecap": "round" }));
      g.appendChild(P.sv("circle", { cx: x(r.pi), cy: y, r: 5, fill: sel ? C.ink : C.none, stroke: C.ink, "stroke-width": 1 }));
      P.tip(g, SA.vi() ? r.vi : r.en, [[SA.t("p3_pil"), SA.nf(r.pi, 2)], [SA.t("p3_rng"), SA.nf(r.pi_lo, 2) + " – " + SA.nf(r.pi_hi, 2)], [SA.t("p3_nf"), SA.nf(r.n_firms)], [SA.t("p3_hit"), SA.pct(r.hit)], [SA.t("p3_rho"), P.sg(r.rho, 2)], SA.t("pp_explo") + " · " + SA.t("pp_none")]);
      function go() { var codes = Object.keys(t1Map(hero, t1)).filter(function (c) { return t1Map(hero, t1)[c][r.k]; }); if (codes.length) { S3.sec = codes[0]; S3.t1k = r.k; render(); } }
      g.addEventListener("click", go); g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
      svg.appendChild(g);
    });
    box.appendChild(svg);
  }

  function drawTable(wrap, t1) {
    P.clear(wrap);
    var d = P.el("details", "sa-d3"), s = P.el("summary", null, SA.t("p3_tbl")); d.appendChild(s);
    var t = P.el("table", "sa-t3"), th = P.el("tr");
    ["p3_pick", "p3_pil", "p3_rng", "p3_hit", "p3_rho", "p3_nf", "p3_no", "p3_mae"].forEach(function (k) { th.appendChild(P.el("th", null, SA.t(k))); });
    t.appendChild(th);
    t1.sectors.forEach(function (r) {
      var tr = P.el("tr");
      [SA.vi() ? r.vi : r.en, SA.nf(r.pi, 2), SA.nf(r.pi_lo, 2) + " – " + SA.nf(r.pi_hi, 2), SA.pct(r.hit), P.sg(r.rho, 2), SA.nf(r.n_firms), SA.nf(r.n_obs), SA.nf(r.mae_model, 1) + " | " + SA.nf(r.mae_naive, 1)].forEach(function (v) { tr.appendChild(P.el("td", null, v)); });
      t.appendChild(tr);
    });
    var sc = P.el("div", "sa-scroll"); sc.appendChild(t); d.appendChild(sc); wrap.appendChild(d);
  }

  function drawIc(box, D, code) {
    var hero = D[0], diag = D[1], M = SA.st.m, h = SA.st.h;
    var rows = (diag.sectors[M] && diag.sectors[M][h]) || [], by = {};
    rows.forEach(function (r) { by[r[0]] = r; });
    var codes = {}; hero.stocks.forEach(function (s) { codes[s.sec] = 1; });
    var list = Object.keys(codes).map(function (c) { return { c: c, r: by[c] || null }; });
    list.sort(function (a, b) { return (b.r ? b.r[3] : -9) - (a.r ? a.r[3] : -9); });
    var vmax = 0.2; rows.forEach(function (r) { vmax = Math.max(vmax, Math.abs(r[3]), Math.abs(r[4])); }); vmax = Math.ceil(vmax * 20) / 20;
    P.clear(box); var ul = P.el("div", "sa-list");
    list.forEach(function (o) {
      var sel = o.c === code, nm = P.sname(o.c, hero);
      ul.appendChild(P.row({ dot: P.scol(o.c), name: nm, v: o.r ? o.r[3] : null, vmax: vmax, col: sel ? P.lcol(o.c) : C.none, tick: o.r ? o.r[4] : null,
        txt: o.r ? P.sg(o.r[3], 2) : SA.t("pp_na"), sel: sel, on: function () { S3.sec = o.c; S3.t1k = null; render(); },
        tipT: nm, tipL: o.r ? [["2020–2022", P.sg(o.r[3], 2)], ["2022", P.sg(o.r[4], 2)], [SA.vi() ? "Số ngày" : "Dates", SA.nf(o.r[5])], SA.t("pp_none")] : [SA.t("p3_icn")] }));
    });
    box.appendChild(ul);
  }

  function drawRank(box, hero, code) {
    var k = P.hzIdx(), all = hero.stocks.filter(function (r) { return r.sec === code; }).sort(function (a, b) { return a.r[k] - b.r[k]; });
    P.clear(box);
    var vmax = 0.01; all.forEach(function (r) { vmax = Math.max(vmax, Math.abs(r.cal[k])); });
    var show = S3.all ? all : all.slice(0, 8), ul = P.el("div", "sa-list sa-cols");
    show.forEach(function (r) {
      var pc = SA.pinCol(r.s), v = r.cal[k];
      ul.appendChild(P.row({ lead: SA.nf(r.r[k]), name: r.s, sub: SA.name(r), v: v, vmax: vmax, col: v >= 0 ? C.up : C.down, txt: SA.sp(v), sel: !!pc, edge: pc,
        on: function () { SA.pin(r.s); }, tipT: r.s + " · " + SA.name(r), tipL: SA.stockLines(r, SA.st.h, hero) }));
    });
    box.appendChild(ul);
    if (all.length > 8) {
      var b = P.el("button", "hs-btn sa-more", S3.all ? SA.t("pp_less") : SA.t("pp_all", { n: SA.nf(all.length) })); b.type = "button";
      b.addEventListener("click", function () { S3.all = !S3.all; drawRank(box, hero, code); }); box.appendChild(b);
    }
  }

  function render() {
    var fig = S3.fig, D = S3.data; if (!fig || !D) return;
    var hero = D[0], diag = D[1], t1 = D[2], sb = D[3], by = P.bySym(hero), M = SA.st.m, h = SA.st.h, k = P.hzIdx();
    var out = fig.querySelector(".sa-out"); P.clear(out);
    if (!S3.sec) S3.sec = (by[SA.active("HPG")] || hero.stocks[0]).sec;
    var code = S3.sec, map = t1Map(hero, t1), tk = Object.keys(map[code] || {});
    var fin = !!P.FIN[code];
    if (tk.indexOf(S3.t1k) < 0) S3.t1k = tk[0] || null;
    var sname = P.sname(code, hero), nS = hero.stocks.filter(function (r) { return r.sec === code; }).length;

    // controls
    var bar = P.el("div", "hs-bar sa-bar"); out.appendChild(bar);
    var lab = P.el("label", "sa-fl", SA.t("p3_pick")); lab.setAttribute("for", "sa-p3-sel"); bar.appendChild(lab);
    var sel = P.el("select", "sa-sel"); sel.id = "sa-p3-sel";
    var codes = {}; hero.stocks.forEach(function (s) { codes[s.sec] = 1; });
    Object.keys(codes).sort(function (a, b) { return P.sname(a, hero).localeCompare(P.sname(b, hero), SA.vi() ? "vi" : "en"); }).forEach(function (c) {
      var o = P.el("option", null, P.sname(c, hero)); o.value = c; if (c === code) o.selected = true; sel.appendChild(o);
    });
    sel.addEventListener("change", function () { S3.sec = sel.value; S3.t1k = null; S3.all = false; render(); });
    bar.appendChild(sel);
    var sw = P.el("span", "sa-dot sa-dot-l"); sw.style.background = P.scol(code); bar.appendChild(sw);
    var mg = P.el("span", "hs-group"); mg.setAttribute("role", "group"); mg.setAttribute("aria-label", SA.t("p3_model"));
    ["fm-0.9", "struct-1.0"].forEach(function (m) { mg.appendChild(P.btn(m, M === m, function () { SA.set("m", m); })); });
    bar.appendChild(mg);

    // take: at most two sentences, from the data
    var ts = tk.length ? t1.sectors.filter(function (s) { return s.k === S3.t1k; })[0] : null, take;
    if (ts) {
      var ser = t1.series[ts.k], lc = lastVal(ser, 1), lg = lastVal(ser, 2);
      take = SA.t("p3_t1", { t: SA.vi() ? ts.vi.toLowerCase() : ts.en.toLowerCase(), v: SA.nf(lc[1], 0), q: SA.qlab(lc[0]), g: SA.nf(lg[2], 1), gq: SA.qlab(lg[0]) }) + " " + SA.t("p3_t1b");
    } else take = SA.t("p3_nob", { s: sname, n: SA.nf(nS) }) + " " + SA.t(fin ? "p3_fin" : "p3_nob2");
    out.appendChild(P.el("p", "hs-take", take));

    var grid = P.el("div", "sa-grid"); out.appendChild(grid);
    // A: cost index and gross margin
    var pa = P.panel(grid, "sa-wide", ts ? SA.t("p3_cost", { s: SA.vi() ? ts.vi : ts.en }) : SA.t("p3_cost", { s: sname }), ts ? SA.t("p3_costs") : "");
    if (ts) {
      pa.querySelector(".sa-ph").appendChild(doc.createTextNode(" ")); pa.querySelector(".sa-ph").appendChild(P.tag());
      if (tk.length > 1) {
        var tb = P.el("div", "hs-bar"); tb.setAttribute("role", "group");
        tk.forEach(function (key) { var s = t1.sectors.filter(function (x) { return x.k === key; })[0]; tb.appendChild(P.btn(SA.vi() ? s.vi : s.en, key === S3.t1k, function () { S3.t1k = key; render(); })); });
        pa.appendChild(tb);
      }
      var cb = P.el("div", "sa-chart"); pa.appendChild(cb); drawCost(cb, t1, ts.k, code, hero);
      var mem = (map[code][ts.k] || []).join(", "); pa.appendChild(P.el("p", "sa-note", SA.t("p3_mem", { m: mem })));
    } else P.note(pa, SA.t(fin ? "p3_fin" : "p3_nob2"));
    // B: pass-through
    var pb = P.panel(grid, "", SA.t("p3_pi"), SA.t("p3_pis")); pb.querySelector(".sa-ph").appendChild(doc.createTextNode(" ")); pb.querySelector(".sa-ph").appendChild(P.tag());
    var bb = P.el("div", "sa-chart"); pb.appendChild(bb); drawPi(bb, t1, hero, S3.t1k);
    pb.appendChild(P.gateNote(t1)); var tw = P.el("div"); pb.appendChild(tw); drawTable(tw, t1);
    // C: model by sector
    var pc = P.panel(grid, "", SA.t("p3_ic"), SA.t("p3_ics")); var cbx = P.el("div"); pc.appendChild(cbx); drawIc(cbx, D, code);
    var row = ((diag.sectors[M] || {})[h] || []).filter(function (r) { return r[0] === code; })[0];
    var vh = sb.rows[M] && sb.rows[M][h] ? sb.rows[M][h].verdict : null;
    var ic = P.el("p", "sa-note");
    ic.textContent = (row ? SA.t("p3_icl", { m: M, h: P.hzName(h), a: P.sg(row[3], 2), b: P.sg(row[4], 2), n: SA.nf(row[5]) }) + (row[3] * row[4] < 0 ? SA.t("p3_flip") : "") + SA.t("p3_ictail") : SA.t("p3_icn"))
      + (vh ? " " + SA.t("p3_mk", { h: P.hzName(h) }) + ": " + SA.t("v_" + vh) + "." : "");
    pc.appendChild(ic);
    // D: ranking
    var pd = P.panel(grid, "sa-wide", SA.t("p3_rank", { s: sname }), SA.t("p3_ranks")); var rb = P.el("div"); pd.appendChild(rb); drawRank(rb, hero, code);
  }

  function mount(fig) {
    S3.fig = fig;
    P.data().then(function (D) {
      S3.data = D; render();
    }).catch(function (e) { SA.fail(fig.querySelector(".sa-out"), e); });
  }
  doc.addEventListener("DOMContentLoaded", function () {
    var fig = doc.querySelector('[data-sa="sector"]'); if (!fig) return;
    SA.lazy(fig, mount);
    SA.onLang(render); SA.onResize(render);
    ["h", "m", "s"].forEach(function (k) { SA.on(k, function () { render(); }); });
    SA.on("focus", function (sym) {
      if (!S3.data) return; var r = P.bySym(S3.data[0])[sym]; if (r && r.sec !== S3.sec) { S3.sec = r.sec; S3.t1k = null; S3.all = false; } render();
    });
  });
})();
