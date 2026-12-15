/* Stock atlas, Part IV (one stock), the two cost panels of block D tier 1: cost structure sigma with the input weights of
   the stock's group, and the cost shock of the latest quarter with data with the exchange-rate move and the history of
   the forecast margin change against the reported one (to 2022Q3). Exploratory: the block did not pass its gate, so the
   model's forecasts are drawn in SA.C.none. P.cost(grid, ctx) with ctx = {sym, row, hero, t1}. Text in SA.add. */
(function () {
  "use strict";
  var SA = window.SA, d3 = window.d3, P = SA && SA.Q;
  if (!SA || !d3 || !P) return;
  var C = SA.C;

  SA.add({
    c_str: "What the costs of {s} are made of", c_strs: "Bar: share of raw materials in the costs by element of the latest annual report (σ). Rows: the inputs of its group, as a share of all costs.",
    c_sig: "Raw materials, share of costs (σ)", c_rest: "Labour, depreciation, services, other", c_grp: "Group: {g}", c_miss: "No σ of its own in the annual report: the median of its group is used.",
    c_noin: "This group has no priced input in the block; only the price of its output enters.", c_in: "Weight among the group's inputs",
    c_sh: "Cost shock and exchange rate", c_shs: "Year-on-year moves of the latest quarter with data. Bars: the margin change the block forecast and the one reported, in points.",
    c_dcin: "Input prices of the group, year on year", c_dc: "Cost shock (σ times the input move)", c_fx: "Exchange rate, year on year", c_q: "Input prices to {q}, exchange rate to {fx} (latest quarters with data)",
    c_fc: "Forecast", c_act: "Reported", c_dgm: "Change in gross margin from a year earlier, points", c_nohist: "No forecast history for this stock in the test window.",
    c_take: "Block D reads a cost shock of {a} for {q} (input prices {b}, weighted by σ). Exploratory: no clear difference yet in the test window.",
    c_out: "Not in the input–output block: {r}.",
    r_steel: "it distributes steel and has no input of its own", r_cong: "it is a conglomerate", r_dairy: "dairy has no priced input in the block",
    r_masan: "it is a Masan subsidiary", r_npk: "NPK blending has no mapped input", r_bf: "its blast furnace is not verified in the annual report",
    r_bill: "its bought-in billet is not verified", r_apa: "self-mined apatite and NPK have no mapped input",
    c_hit: "{k} of {n} quarters had the margin move in the forecast direction.", c_hist_t: "{q}: forecast {a}; reported {b}"
  }, {
    c_str: "Chi phí của {s} gồm những gì", c_strs: "Thanh: tỷ trọng nguyên vật liệu trong chi phí theo yếu tố của báo cáo năm gần nhất (σ). Các dòng: đầu vào của nhóm, tính theo tỷ trọng trong toàn bộ chi phí.",
    c_sig: "Nguyên vật liệu, tỷ trọng trong chi phí (σ)", c_rest: "Nhân công, khấu hao, dịch vụ, khác", c_grp: "Nhóm: {g}", c_miss: "Báo cáo năm không có σ riêng của mã: dùng trung vị của nhóm.",
    c_noin: "Nhóm này không có đầu vào có giá trong khối; chỉ giá đầu ra được dùng.", c_in: "Trọng số trong đầu vào của nhóm",
    c_sh: "Cú sốc chi phí và tỷ giá", c_shs: "Biến động so với cùng kỳ năm trước của quý gần nhất có số liệu. Cột: thay đổi biên lợi nhuận gộp mà khối dự báo và con số đã báo cáo, tính bằng điểm.",
    c_dcin: "Giá đầu vào của nhóm, so với cùng kỳ", c_dc: "Cú sốc chi phí (σ nhân biến động đầu vào)", c_fx: "Tỷ giá, so với cùng kỳ", c_q: "Giá đầu vào đến quý {q}, tỷ giá đến quý {fx} (các quý gần nhất có số liệu)",
    c_fc: "Dự báo", c_act: "Đã báo cáo", c_dgm: "Thay đổi biên lợi nhuận gộp so với một năm trước, điểm", c_nohist: "Mã này không có lịch sử dự báo trong giai đoạn kiểm tra.",
    c_take: "Khối D đọc cú sốc chi phí {a} cho {q} (giá đầu vào {b}, nhân với σ). Thăm dò: chưa thấy khác biệt rõ trong giai đoạn kiểm tra.",
    c_out: "Không nằm trong khối đầu vào–đầu ra: {r}.",
    r_steel: "mã phân phối thép và không có đầu vào riêng", r_cong: "mã là tập đoàn đa ngành", r_dairy: "ngành sữa không có đầu vào có giá trong khối",
    r_masan: "mã là công ty con của Masan", r_npk: "phối trộn NPK chưa có đầu vào được ánh xạ", r_bf: "lò cao chưa được kiểm chứng trong báo cáo năm",
    r_bill: "phôi mua ngoài chưa được kiểm chứng", r_apa: "apatit tự khai thác và NPK chưa có đầu vào được ánh xạ",
    c_hit: "{k} trên {n} quý có biên đổi theo chiều dự báo.", c_hist_t: "{q}: dự báo {a}; đã báo cáo {b}"
  });
  var RS = { "steel distribution": "r_steel", "conglomerate": "r_cong", "dairy: no priced input": "r_dairy", "Masan subsidiary": "r_masan",
    "NPK blender: no mapped input in approved draft": "r_npk", "blast furnace not verified in annual report": "r_bf", "bought-in billet not verified": "r_bill",
    "self-mined apatite, NPK: no mapped input": "r_apa" };

  function why(ctx) {
    var t1 = ctx.t1, ex = t1.excluded && t1.excluded[ctx.sym];
    if (ex) return SA.t("c_out", { r: RS[ex] ? SA.t(RS[ex]) : ex });
    return SA.t(P.FIN[ctx.row && ctx.row.sec] ? "p3_fin" : "p3_nob2");
  }

  function structure(pn, f, ctx) {
    var g = ctx.t1.groups[f.group], sig = f.sigma, col = P.lcol(ctx.row.sec);
    pn.appendChild(P.el("p", "sa-note", SA.t("c_grp", { g: SA.vi() ? g.vi : g.en })));
    if (sig == null) return P.note(pn);
    var W = P.width(pn), svg = P.svg(W, 40, SA.t("c_sig") + ": " + SA.pct(sig));
    svg.appendChild(P.sv("rect", { x: 0, y: 6, width: W, height: 16, fill: "#f2efe8" }));
    var bw = W * Math.max(0, Math.min(1, sig));
    var b = P.sv("rect", { x: 0, y: 6, width: bw, height: 16, fill: P.scol(ctx.row.sec) === C.none ? C.muted : col });
    svg.appendChild(b);
    P.axisText(svg, 0, 38, SA.t("c_sig") + ": " + SA.pct(sig, 0), "start", C.ink);
    P.tip(b, SA.t("c_sig"), [[SA.t("c_sig"), SA.pct(sig, 1)], [SA.t("c_rest"), SA.pct(1 - sig, 1)], SA.t("pp_explo")]);
    pn.appendChild(svg);
    if (f.sigma_miss) pn.appendChild(P.el("p", "sa-note", SA.t("c_miss")));
    var CVI = {"Aluminum": "Nhôm", "Barley": "Lúa mạch", "Coal, Australian": "Than, Úc", "Cotton, A Index": "Bông, chỉ số A", "Crude oil, Brent": "Dầu thô Brent", "Fish meal": "Bột cá", "Iron ore, cfr spot": "Quặng sắt, giao ngay CFR", "Maize": "Ngô", "Natural gas index": "Chỉ số khí tự nhiên", "Palm oil": "Dầu cọ", "Phosphate rock": "Quặng phốt phát", "Soybean meal": "Khô đậu tương", "Sugar, world": "Đường, thế giới", "Zinc": "Kẽm"}, cn = function (k) { return SA.lang() === "vi" && CVI[k] ? CVI[k] : k; };
    var ws = Object.keys(g.w || {});
    if (!ws.length) return pn.appendChild(P.el("p", "sa-note", SA.t("c_noin")));
    var list = P.el("div", "sa-list"), vmax = 0;
    ws.forEach(function (k) { vmax = Math.max(vmax, g.w[k] * sig); });
    ws.sort(function (a, c) { return g.w[c] - g.w[a]; }).forEach(function (k) {
      list.appendChild(P.row({ name: cn(k), v: g.w[k] * sig, vmax: vmax * 2, col: C.none, txt: SA.pct(g.w[k] * sig, 0),
        tipT: cn(k), tipL: [[SA.t("c_in"), SA.pct(g.w[k], 0)], [SA.t("c_sig"), SA.pct(sig, 0)], SA.t("pp_explo")] }));
    });
    pn.appendChild(list);
  }

  function shock(pn, f, ctx) {
    var heads = P.el("div", "sa-heads");
    function hd(l, v) { var d = P.el("div", "sa-head"); d.appendChild(P.el("span", "sa-head-l", l)); d.appendChild(P.el("span", "sa-head-v", v)); heads.appendChild(d); }
    hd(SA.t("c_dcin"), f.dc_in == null ? SA.t("pp_na") : SA.sp(f.dc_in, 1));
    hd(SA.t("c_dc"), f.dc == null ? SA.t("pp_na") : SA.sp(f.dc, 1));
    hd(SA.t("c_fx"), f.dfx == null ? SA.t("pp_na") : SA.sp(f.dfx, 1));
    pn.appendChild(heads);
    if (f.live_q) pn.appendChild(P.el("p", "sa-note", SA.t("c_q", { q: SA.qlab(f.live_q), fx: f.fx_q ? SA.qlab(f.fx_q) : SA.t("pp_na") }) + (f.dc != null ? ". " + SA.t("c_take", { a: SA.sp(f.dc, 1), q: SA.qlab(f.live_q), b: SA.sp(f.dc_in, 1) }) : "")));
    var h = (f.hist || []).filter(function (r) { return r[1] != null || r[2] != null; });
    if (!h.length) return pn.appendChild(P.el("p", "sa-note", SA.t("c_nohist")));
    var W = P.width(pn), nar = W < 520, ml = 34, mr = 6, mt = 8, mb = 26, H = nar ? 170 : 190;
    var svg = P.svg(W, H, SA.t("c_dgm"));
    var vals = []; h.forEach(function (r) { if (r[1] != null) vals.push(r[1]); if (r[2] != null) vals.push(r[2]); });
    var lo = Math.min(0, d3.min(vals)), hi = Math.max(0, d3.max(vals));
    var y = d3.scaleLinear().domain([lo, hi]).nice().range([H - mb, mt]);
    var x = d3.scaleBand().domain(h.map(function (r) { return r[0]; })).range([ml, W - mr]).paddingInner(0.18);
    y.ticks(4).forEach(function (v) { svg.appendChild(P.sv("line", { x1: ml, x2: W - mr, y1: y(v), y2: y(v), stroke: v === 0 ? C.muted : C.rule })); P.axisText(svg, ml - 4, y(v) + 4, SA.nf(v, 0), "end"); });
    var bw = x.bandwidth() / 2, hit = 0, nn = 0;
    h.forEach(function (r, i) {
      var g = P.sv("g", { "aria-label": SA.t("c_hist_t", { q: SA.qlab(r[0]), a: P.sg(r[1], 1), b: P.sg(r[2], 1) }) });
      [[r[1], C.none, 0], [r[2], C.ink, 1]].forEach(function (a) {
        if (a[0] == null) return;
        g.appendChild(P.sv("rect", { x: x(r[0]) + a[2] * bw, width: Math.max(1, bw - 0.5), y: Math.min(y(0), y(a[0])), height: Math.max(0.5, Math.abs(y(a[0]) - y(0))), fill: a[1] }));
      });
      if (r[1] != null && r[2] != null) { nn++; if (r[1] * r[2] > 0) hit++; }
      g.appendChild(P.sv("rect", { x: x(r[0]), width: x.bandwidth(), y: mt, height: H - mt - mb, fill: "transparent" }));
      P.tip(g, SA.qlab(r[0]), [[SA.t("c_fc"), P.sg(r[1], 1)], [SA.t("c_act"), P.sg(r[2], 1)], SA.t("pp_explo") + " · " + SA.t("pp_none")]);
      svg.appendChild(g);
      if (i % (nar ? 4 : 2) === 0) P.axisText(svg, x(r[0]) + x.bandwidth() / 2, H - 8, r[0].slice(2, 4) + "Q" + r[0].slice(5), "middle");
    });
    pn.appendChild(svg);
    var lg = P.el("p", "sa-legend");
    [[C.none, SA.t("c_fc")], [C.ink, SA.t("c_act")]].forEach(function (a) { var k = P.el("span", "sa-key", a[1]); k.style.setProperty("--k", a[0]); lg.appendChild(k); });
    pn.appendChild(lg);
    pn.appendChild(P.el("p", "sa-note", SA.t("c_dgm") + ". " + (nn ? SA.t("c_hit", { k: SA.nf(hit), n: SA.nf(nn) }) + " " : "") + SA.t("pp_none") + "."));
  }

  P.cost = function (grid, ctx) {
    var f = ctx.t1.firms[ctx.sym], p1 = P.panel(grid, "", SA.t("c_str", { s: ctx.sym }), f ? SA.t("c_strs") : "");
    var p2 = P.panel(grid, "", SA.t("c_sh"), f ? SA.t("c_shs") : "");
    if (!f) { p1.appendChild(P.el("p", "sa-note", why(ctx))); p2.appendChild(P.el("p", "sa-note", why(ctx))); return; }
    [p1, p2].forEach(function (p) { var h = p.querySelector(".sa-ph"); h.appendChild(document.createTextNode(" ")); h.appendChild(P.tag()); });
    structure(p1, f, ctx); shock(p2, f, ctx);
    p2.appendChild(P.gateNote(ctx.t1));
  };
})();
