/* Stock atlas, part II, section 1: six cards from data to result (data, signals, payoffs lambda, estimate, calibration,
   result) for fm-0.9 at the horizon chosen in the page bar. Each card: one sentence, one figure, a verdict with numbers,
   the equation folded. Data: diag.json, scoreboard.json. A result that fails its gate is drawn in SA.C.none. */
(function () {
  "use strict";
  var S = window.SA, P = S && S.P; if (!P) return;
  S.add({
    st_take: "{h}: {v} in {seg}. Each card below says what the model did at this horizon and what the numbers were.", st_t1: "Data", st_t2: "Signals", st_t3: "Payoffs (λ)", st_t4: "Estimate", st_t5: "Calibration", st_t6: "Result",
    st_d1: "Daily trading data feed the signals and are never published. Quarterly financial statements are used only from the session after their release.",
    st_d2: "{n} signals in four groups describe each stock on each date: trend, liquidity and risk, investor flows, fundamentals.",
    st_d3: "Every period a cross-section regression gives the payoff to each signal. The model smooths the payoffs over time and pulls them toward a sign set in advance.",
    st_d4: "A stock's estimate is the sum of its signals times their payoffs. Example: the stock ranked first at the quarter horizon.",
    st_d5: "On each date the estimates are compared with the outcomes. The slope says how much of the gap between two stocks' estimates came true.",
    st_d6: "Every period the highest fifth is compared with the lowest fifth after costs. IC measures how well the order matched, year by year.",
    st_c1: "Revenue is present in {a}–{b} of annual reports from {y0} to {y1}, short-term debt in {c}–{d}, interest expense in {e}–{f}. There are no statements before {y0}.",
    st_c2: "In {seg} the {g} group lined up with outcomes most closely (IC {ic}). {k} of {n} groups were clearly different from zero.",
    st_c3: "{n} of {m} payoffs were clearly different from zero in {seg}. Turned against their earlier sign in 2022: {f}.",
    st_c3n: "{n} of {m} payoffs were clearly different from zero in {seg}. None turned against its earlier sign in 2022.",
    st_c4: "{s} on {d}: raw estimate {mu} over the market for the quarter, {mc} after calibration (× {b}). Fundamentals add {f} points{k}.", st_led: ", led by {k}",
    st_c5: "The share of the estimated gap that came true is {b}. The estimates on this page are multiplied by it.",
    st_c5n: "It rests on about {k} independent periods, so it is read with care.",
    st_c6: "{v}: top − bottom fifth {q} per period after costs, {n} independent periods. IC by year: 2020 {a}, 2021 {b}, 2022 {c}.",
    st_g_trend: "trend", st_g_liquidity: "liquidity, risk", st_g_flows: "flows", st_g_fundamentals: "fundamentals", st_g_A: "value (A)", st_g_B: "short-term (B)",
    st_base: "base", st_missing: "missing data", st_total: "raw estimate", st_calv: "calibrated", st_rev: "revenue", st_std: "short-term debt", st_int: "interest",
    st_eq: "How it is computed", st_pseudo: "Up to 2019: pseudo out of sample (lighter bars). Grey: no clear difference yet.", st_note: "The cards describe fm-0.9 at the horizon in the bar above. Bars are grey where a result has not passed its test.",
    st_ex: "Example: {s}", st_cov: "Share of annual reports with the item, {y}",
    st_e1: "y(i,t) = return of stock i − return of the market from the open of the session after date t, over the horizon (21, 63 or 252 sessions). A statement counts from the session after the latest of its release, creation and update dates.",
    st_e2: "z(i,k,t) is signal k of stock i, ranked across stocks on date t and scaled to [−0.5, 0.5]. Clearly different from zero means |t| ≥ 2. Groups: trend (MOM, REV, MAX, LIMIT), liquidity and risk (ILLIQ, SIZE, BETA), flows (FFLOW, ROOM, ROOMFULL, PROP), fundamentals (BM, EP, ROE, INV, ACC).",
    st_e3: "λ(k,t) comes from regressing y on z across stocks, one period at a time (Fama–MacBeth). The payoff used at date T is w · EWMA of λ(k,s) over periods s whose outcome ended before T, plus (1 − w) · a prior of known sign. Only finished periods enter.",
    st_e4: "μ(i,T) = Σ_k λ(k,T) · z(i,k,T). A group's part is the sum over its signals. Last bar: calibrated estimate b_within · μ.",
    st_e5: "y(i,t) − ȳ(t) = b_within · (μ(i,t) − μ̄(t)) + e(i,t), with a standard error clustered by date ({se}). Calibrated estimate = b_within · μ. Tenths: stocks sorted by μ on each date.",
    st_e6: "Q5 − Q1 = mean y of the top fifth − mean y of the bottom fifth − 0.4% × share of new names. 90% range: moving-block bootstrap, 2,000 draws, block = horizon."
  }, {
    st_take: "{h}: {v} trong {seg}. Mỗi thẻ dưới đây nói mô hình làm gì ở tầm này và các con số ra sao.", st_t1: "Dữ liệu", st_t2: "Tín hiệu", st_t3: "Phần bù (λ)", st_t4: "Ước lượng", st_t5: "Hiệu chỉnh", st_t6: "Kết quả",
    st_d1: "Dữ liệu giao dịch hằng ngày dùng để tính tín hiệu và không được công bố. Báo cáo tài chính quý chỉ được dùng từ phiên sau ngày công bố.",
    st_d2: "{n} tín hiệu trong bốn nhóm mô tả mỗi mã ở mỗi ngày: đà giá, thanh khoản và rủi ro, dòng tiền nhà đầu tư, cơ bản.",
    st_d3: "Mỗi kỳ, một hồi quy theo mặt cắt cho phần bù của từng tín hiệu. Mô hình làm mượt phần bù theo thời gian và kéo về dấu đã định trước.",
    st_d4: "Ước lượng của một mã là tổng các tín hiệu nhân phần bù. Ví dụ: mã xếp hạng 1 ở tầm quý.",
    st_d5: "Trong từng ngày, ước lượng được so với kết quả. Độ dốc cho biết bao nhiêu phần chênh lệch ước lượng giữa hai mã đã thành hiện thực.",
    st_d6: "Mỗi kỳ, nhóm một phần năm cao nhất được so với nhóm thấp nhất sau phí. IC đo thứ tự khớp đến đâu, theo từng năm.",
    st_c1: "Doanh thu có ở {a}–{b} báo cáo năm từ {y0} đến {y1}, vay ngắn hạn ở {c}–{d}, chi phí lãi vay ở {e}–{f}. Không có báo cáo trước {y0}.",
    st_c2: "Trong {seg}, nhóm {g} khớp với kết quả sát nhất (IC {ic}). {k} trên {n} nhóm khác 0 rõ ràng.",
    st_c3: "{n} trên {m} phần bù khác 0 rõ ràng trong {seg}. Đổi dấu so với trước trong năm 2022: {f}.",
    st_c3n: "{n} trên {m} phần bù khác 0 rõ ràng trong {seg}. Không phần bù nào đổi dấu năm 2022.",
    st_c4: "{s} ngày {d}: ước lượng thô tầm quý {mu} so với thị trường, {mc} sau hiệu chỉnh (× {b}). Nhóm cơ bản góp {f} điểm{k}.", st_led: ", lớn nhất là {k}",
    st_c5: "Phần chênh lệch ước lượng đã thành hiện thực là {b}. Các ước lượng trên trang này được nhân với hệ số đó.",
    st_c5n: "Hệ số dựa trên khoảng {k} kỳ độc lập, nên cần đọc thận trọng.",
    st_c6: "{v}: nhóm đỉnh − nhóm đáy {q} mỗi kỳ sau phí, {n} kỳ độc lập. IC theo năm: 2020 {a}, 2021 {b}, 2022 {c}.",
    st_g_trend: "đà giá", st_g_liquidity: "thanh khoản, rủi ro", st_g_flows: "dòng tiền", st_g_fundamentals: "cơ bản", st_g_A: "giá trị (A)", st_g_B: "ngắn hạn (B)",
    st_base: "nền", st_missing: "thiếu dữ liệu", st_total: "ước lượng thô", st_calv: "đã hiệu chỉnh", st_rev: "doanh thu", st_std: "vay ngắn hạn", st_int: "lãi vay",
    st_eq: "Cách tính", st_pseudo: "Đến 2019: giả ngoài mẫu (thanh nhạt hơn). Màu xám: chưa thấy khác biệt rõ.", st_note: "Các thẻ mô tả fm-0.9 ở tầm đã chọn trên thanh phía trên. Thanh màu xám là kết quả chưa qua phép thử.",
    st_ex: "Ví dụ: {s}", st_cov: "Tỷ lệ báo cáo năm có khoản mục, {y}",
    st_e1: "y(i,t) = lợi suất mã i − lợi suất thị trường, tính từ giá mở cửa phiên sau ngày t, trong tầm (21, 63 hoặc 252 phiên). Báo cáo được tính từ phiên sau ngày muộn nhất trong ngày công bố, ngày tạo và ngày cập nhật.",
    st_e2: "z(i,k,t) là tín hiệu k của mã i, xếp hạng giữa các mã trong ngày t và quy về [−0,5; 0,5]. Khác 0 rõ ràng nghĩa là |t| ≥ 2. Nhóm: đà giá (MOM, REV, MAX, LIMIT), thanh khoản và rủi ro (ILLIQ, SIZE, BETA), dòng tiền (FFLOW, ROOM, ROOMFULL, PROP), cơ bản (BM, EP, ROE, INV, ACC).",
    st_e3: "λ(k,t) từ hồi quy y lên z giữa các mã, từng kỳ một (Fama–MacBeth). Phần bù dùng ở ngày T là w · EWMA của λ(k,s) qua các kỳ s đã kết thúc trước T, cộng (1 − w) · tiên nghiệm có dấu định trước. Chỉ kỳ đã kết thúc được dùng.",
    st_e4: "μ(i,T) = Σ_k λ(k,T) · z(i,k,T). Phần của một nhóm là tổng các tín hiệu trong nhóm. Thanh cuối: ước lượng hiệu chỉnh b_within · μ.",
    st_e5: "y(i,t) − ȳ(t) = b_within · (μ(i,t) − μ̄(t)) + e(i,t), sai số chuẩn gom theo ngày ({se}). Ước lượng hiệu chỉnh = b_within · μ. Nhóm mười phần: xếp mã theo μ trong từng ngày.",
    st_e6: "Q5 − Q1 = y trung bình nhóm đỉnh − y trung bình nhóm đáy − 0,4% × tỷ lệ mã mới. Khoảng 90%: bootstrap khối trượt, 2.000 lần, khối dài bằng tầm."
  });

  var GC = function (g) { return S.C.groups[g] || (g === "A" ? "#2a6fc0" : g === "B" ? "#d9632e" : S.C.muted); };
  var rng = function (cv, i) { var v = cv.map(function (c) { return c[i]; }); return [S.pct(d3.min(v)), S.pct(d3.max(v))]; };
  var sgn = function (v) { return S.sp(v * 100, 1); };

  function waterfall(box, w, W, col) {
    var parts = w.parts.filter(function (p) { return p[1] != null; }), acc = 0, steps = [];
    parts.forEach(function (p) { steps.push([p[0], acc, acc + p[1]]); acc += p[1]; });
    steps.push(["total", 0, w.mu]); if (w.mu_cal != null) steps.push(["calv", 0, w.mu_cal]);
    var rh = 22, lw = Math.min(118, W * 0.4), H = steps.length * rh + 6, svg = P.svg(box, W, H, "");
    var lo = d3.min(steps, function (d) { return Math.min(d[1], d[2]); }), hi = d3.max(steps, function (d) { return Math.max(d[1], d[2]); });
    var x = d3.scaleLinear().domain([Math.min(0, lo), Math.max(0, hi)]).nice().range([lw, W - 50]);
    steps.forEach(function (d, i) {
      var y = 3 + i * rh, g = d[0], c = g === "total" ? S.C.ink : g === "calv" ? col : (S.C.groups[g] || S.C.muted), end = g === "total" || g === "calv";
      var lab = end || g === "base" || g === "missing" ? S.t("st_" + g) : S.t("st_g_" + g), val = end ? P.pp(d[2], 1) : sgn(d[2] - d[1]);
      var gg = svg.append("g");
      gg.append("text").attr("x", lw - 6).attr("y", y + rh / 2).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 11).attr("fill", S.C.ink).text(lab);
      gg.append("rect").attr("x", x(Math.min(d[1], d[2]))).attr("y", y + 4).attr("width", Math.max(1, Math.abs(x(d[2]) - x(d[1])))).attr("height", rh - 8).attr("fill", c);
      gg.append("text").attr("x", x(Math.max(d[1], d[2])) + 4).attr("y", y + rh / 2).attr("dy", "0.35em").attr("font-size", 10.5).attr("fill", S.C.muted).text(val);
      P.tipOn(gg.node(), lab, [[S.t("p_est"), val]]);
    });
    svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", 2).attr("y2", H - 2).attr("stroke", S.C.ink);
  }
  P.waterfall = waterfall;

  function vbars(box, rows, W, until, ok) {
    var H = 128, m = { l: 36, r: 4, t: 8, b: 18 }, svg = P.svg(box, W, H, "");
    var e = Math.max(0.05, d3.max(rows, function (r) { return Math.abs(r[1] || 0); })), y = d3.scaleLinear().domain([-e, e]).range([H - m.b, m.t]);
    var x = d3.scaleBand().domain(rows.map(function (r) { return r[0]; })).range([m.l, W - m.r]).padding(0.2);
    rows.forEach(function (r) {
      if (r[1] == null) return;
      var c = ok ? (r[1] >= 0 ? S.C.up : S.C.down) : S.C.none, g = svg.append("g");
      g.append("rect").attr("x", x(r[0])).attr("width", x.bandwidth()).attr("y", Math.min(y(0), y(r[1]))).attr("height", Math.max(1, Math.abs(y(r[1]) - y(0)))).attr("fill", c).attr("opacity", r[0] <= until ? 0.45 : 1);
      g.append("rect").attr("x", x(r[0])).attr("width", x.bandwidth()).attr("y", m.t).attr("height", H - m.t - m.b).attr("fill", "transparent");
      g.append("text").attr("x", x(r[0]) + x.bandwidth() / 2).attr("y", H - 4).attr("text-anchor", "middle").attr("font-size", 10).attr("fill", S.C.muted).text(W < 260 ? "’" + String(r[0]).slice(2) : r[0]);
      P.tipOn(g.node(), String(r[0]), [["IC", P.ic(r[1])]]);
    });
    svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", S.C.ink);
    [e, -e].forEach(function (v) { svg.append("text").attr("x", m.l - 5).attr("y", y(v)).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 10).attr("fill", S.C.muted).text(S.nf(v, 2)); });
  }

  P.mount("steps", ["scoreboard", "diag"], function (fig, D) {
    var q = P.parts(fig), sb = D.scoreboard, dg = D.diag, hzI = P.hzI(), hz = S.HZ[hzI], m = "fm-0.9", r = sb.rows[m][hz], ok = P.ok(r.verdict), seg = P.seg(sb);
    var cv = dg.coverage || [], sg = dg.signals[hz] || [], gv = (dg.group_valid[m] || {})[hz] || [], fm = ((dg.failmap[m] || {})[hz]) || { rows: [] };
    var dc = ((dg.deciles[m] || {})[hz]) || [], w = dg.waterfall, last = cv[cv.length - 1] || [0, 0, 0, 0, 0];
    var best = gv.slice().sort(function (a, b) { return b[1] - a[1]; })[0] || [];
    var fl = sg.filter(function (s) { return s.flip22; }).map(function (s) { return s.k; });
    var n2 = sg.filter(function (s) { return Math.abs(s.t_va || 0) >= 2; }).length;
    var iy = function (y) { var z = fm.rows.filter(function (x) { return x[0] === y; })[0]; return z ? P.ic(z[1]) : "–"; };
    var fu = w ? (w.parts.filter(function (p) { return p[0] === "fundamentals"; })[0] || [])[1] : null;
    var fs = sg.filter(function (x) { return x.g === "fundamentals"; }).map(function (x) { return x.k; }), kf = w ? (w.k || []).filter(function (x) { return fs.indexOf(x[0]) >= 0; })[0] : null;
    var c5 = P.fill(S.t("st_c5"), { b: S.nf(r.b_within, 2) }) + (r.n_ind < 5 ? " " + P.fill(S.t("st_c5n"), { k: S.nf(r.n_ind) }) : "");
    q.take.textContent = P.fill(S.t("st_take"), { h: P.cap1(S.t("hz_" + hz)), v: P.vlab(r.verdict).toLowerCase(), seg: seg });
    var ol = P.el("ol", "sa-steps", null, q.plot);
    function card(k, desc, verdict, eq, draw) {
      var li = P.el("li", "sa-card", null, ol);
      P.el("h3", null, k + ". " + S.t("st_t" + k), li); P.el("p", "sa-cd", desc, li);
      var f = P.el("div", "sa-cf", null, li); P.el("p", "sa-cv", verdict, li);
      var det = P.el("details", "sa-det", null, li); P.el("summary", null, S.t("st_eq"), det); P.el("p", "sa-eq", eq, det);
      var Wd = Math.max(220, Math.floor(f.getBoundingClientRect().width)); draw(f, Wd);
    }
    var tv = function (v) { return S.pct(v, 0); };
    card(1, S.t("st_d1"), P.fill(S.t("st_c1"), { y0: (cv[0] || [""])[0], y1: last[0], a: rng(cv, 2)[0], b: rng(cv, 2)[1], c: rng(cv, 3)[0], d: rng(cv, 3)[1], e: rng(cv, 4)[0], f: rng(cv, 4)[1] }), S.t("st_e1"), function (f, Wd) {
      P.el("p", "sa-cn", P.fill(S.t("st_cov"), { y: last[0] }), f);
      P.hbars(f, [[S.t("st_rev"), last[2], S.C.ink], [S.t("st_std"), last[3], S.C.ink], [S.t("st_int"), last[4], S.C.ink]], Wd, tv, S.t("st_t1"));
    });
    card(2, P.fill(S.t("st_d2"), { n: S.nf(sg.length) }), P.fill(S.t("st_c2"), { seg: seg, g: best[0] ? S.t("st_g_" + best[0]) : "–", ic: P.ic(best[1]), k: S.nf(gv.filter(function (g) { return Math.abs(g[2] || 0) >= 2; }).length), n: S.nf(gv.length) }), S.t("st_e2"), function (f, Wd) {
      P.hbars(f, gv.map(function (g) { var cl = g[2] != null && Math.abs(g[2]) >= 2; return [S.t("st_g_" + g[0]), g[1], cl ? GC(g[0]) : S.C.none, !cl, [["IC", P.ic(g[1])], ["t", g[2] == null ? "–" : S.nf(g[2], 1)]]]; }), Wd, P.ic, S.t("st_t2"));
    });
    card(3, S.t("st_d3"), P.fill(S.t(fl.length ? "st_c3" : "st_c3n"), { n: S.nf(n2), m: S.nf(sg.length), seg: seg, f: fl.join(", ") }), S.t("st_e3"), function (f, Wd) {
      P.hbars(f, sg.map(function (s) { var cl = Math.abs(s.t_va || 0) >= 2; return [s.k, s.t_va, cl ? GC(s.g) : S.C.none, !!s.flip22, [["t", S.nf(s.t_va, 1)], [S.t("st_t3"), S.nf(s.lam_va, 3)]]]; }), Wd, function (v) { return "t " + S.nf(v, 1); }, S.t("st_t3"));
    });
    if (w) card(4, S.t("st_d4"), P.fill(S.t("st_c4"), { s: w.s, d: S.date(w.date), mu: P.pp(w.mu), mc: w.mu_cal == null ? "–" : P.pp(w.mu_cal), b: S.nf(w.b_within, 2), f: fu == null ? "–" : sgn(fu).replace("%", ""), k: kf ? P.fill(S.t("st_led"), { k: kf[0] }) : "" }), S.t("st_e4"), function (f, Wd) {
      P.el("p", "sa-cn", P.fill(S.t("st_ex"), { s: w.s }), f); waterfall(f, w, Wd, S.C.up);
    });
    card(5, S.t("st_d5"), c5, P.fill(S.t("st_e5"), { se: S.nf(r.b_se, 2) }), function (f, Wd) { if (dc.length) P.dec10(f, dc, Wd, 140, ok, true); });
    card(6, S.t("st_d6"), P.fill(S.t("st_c6"), { v: P.vlab(r.verdict), q: P.pp(r.q5q1), n: S.nf(r.n_ind), a: iy(2020), b: iy(2021), c: iy(2022) }), S.t("st_e6"), function (f, Wd) {
      vbars(f, fm.rows.map(function (x) { return [x[0], x[1]]; }), Wd, dg.pseudo_until, ok); P.el("p", "sa-cn", S.t("st_pseudo"), f);
    });
    q.note.textContent = S.t("st_note");
  }, ["h"]);
})();
