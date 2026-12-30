/* Stock atlas: "The final test, 2023 to November 2026" (#sa-test). The holdout was opened once on 30/12/2026 after the
   configurations were frozen; data/stocks/holdout.json holds aggregates only (no stock codes, no per-stock outcomes).
   Figures: summary table, IC by year, signals before and after, where the monthly portfolio error came from, and what
   was learned. Numbers come from the JSON; text via SA.add; tooltips via SA.tip (textContent). Follows SA.st.h. */
(function () {
  "use strict";
  var S = window.SA, P = S && S.P; if (!P) return;
  var GR = ["liquidity", "flows", "trend", "fundamentals"];
  S.add({
    ht_take: "Over {w}, months the models never saw while they were built, fm-0.9 still ranked in the right direction at the {h} horizon (IC {ic}, t {t}), {cmp} the {v} of 2020–2022. struct-1.0 ranked in the wrong direction (IC {sic}, t {st}).",
    ht_weaker: "weaker than", ht_stronger: "stronger than", ht_same: "about the same as",
    ht_c_h: "Horizon", ht_c_v: "IC 2020–2022", ht_c_ho: "IC 2023–2026 (t)", ht_c_sl: "Calibration slope", ht_c_t5: "Top five beat the market", ht_c_sh: "Portfolio of ten, Sharpe after costs", ht_c_vd: "Reading",
    ht_vd_signal: "right direction", ht_vd_weak: "weak", ht_vd_none: "no clear difference", ht_vd_reverse: "wrong direction",
    ht_note: "IC: rank correlation between the estimate and the excess return that followed, mean over formation dates. Reading by the t of the IC with the thresholds of the scoreboard rule (signal: t ≥ 2 with at least 10 independent periods; weak: 1 ≤ t < 2; wrong direction: t ≤ −1 with at least 5; otherwise no clear difference). Calibration slope 1: the estimates were as wide as what came true; below 1: too confident. Frozen before opening; results recorded as run.",
    ht_year: "IC by year, {h} horizon", ht_year_n: "Bars: fm-0.9 by year of the formation date. Years to 2019 were used to fit the model, 2020–2022 to choose its settings, 2023–2026 were unseen. Hollow: struct-1.0 in the unseen years.",
    ht_ph_t: "fitting", ht_ph_v: "choosing", ht_ph_h: "unseen",
    ht_sig: "Which signals kept working", ht_sig_n: "IC of each group's score (each signal times the direction expected before the data), 2020–2022 (hollow) and 2023–2026 (filled). A group whose filled dot sits left of zero went the other way.",
    ht_sig_g: "Groups", ht_sig_f: "Single signals", ht_sig_fq: "Single signals are shown for the month and quarter horizons.",
    g_liquidity: "Liquidity, size, risk", g_flows: "Foreign and proprietary flows", g_trend: "Trend", g_fundamentals: "Fundamentals",
    f_MOM: "Momentum", f_REV: "Short-term reversal", f_ILLIQ: "Illiquidity", f_SIZE: "Small size", f_BETA: "Beta", f_MAX: "Avoid lottery-like days", f_LIMIT: "Price-limit hits",
    f_FFLOW: "Foreign net buying", f_ROOM: "Foreign room", f_ROOMFULL: "Foreign room full", f_PROP: "Proprietary buying", f_BM: "Book to price", f_EP: "Earnings to price",
    f_ROE: "Return on equity", f_INV: "Low asset growth", f_ACC: "Low accruals",
    ht_dec: "Where the monthly portfolio's gap came from", ht_dec_n: "The ten stocks ranked highest each month, 2023–2026: what fm-0.9 expected, what came true, and the parts of the gap (points per month). A part below zero lowered the result against the estimate.",
    ht_dec_take: "The model expected {f} per month for its top ten and {r} came true. The largest part was size: {s}.",
    d_forecast: "Expected", d_realized: "Came true", d_const: "Market-wide part", d_event: "Around results dates", d_idio: "Stock-specific", d_cost: "Trading costs",
    ht_learn: "What was learned", ht_l1: "Large stocks led. The average liquid stock trailed the value-weighted market by {a} per month over the unseen months ({y}: {b}), so even right-direction rankings left most top picks below the market: the top five beat it on {c} of dates.",
    ht_l2: "The size and liquidity signals went the other way: their group IC was {a} at the quarter horizon, against {b} in 2020–2022. Leaving them out (hypothesis H1, set in advance) raised the IC from {c} to {d} at the month horizon and from {e} to {f} at the quarter horizon (t {t}).",
    ht_l3: "Fundamentals kept working at the quarter horizon (group IC {a}, t {t}): earnings to price, return on equity and low accruals held, while book to price turned (IC {bm}).",
    ht_l4: "The month ranking worked in falling months (IC {a}, t {t}) and not in rising ones (IC {b}).",
    ht_l5: "The estimates were too confident: each point of estimate became about {s} of a point in outcome at the month horizon.",
    ht_l6: "Next: fm-0.9 without the size, liquidity and risk group is tested on live weekly rankings from December 2026 on; struct-1.0 is not used for rankings. These are proposals until confirmed.",
    ht_sec: "By sector, quarter horizon", ht_sec_n: "IC inside each sector with at least 8 stocks on a date and 30 such dates, 2020–2022 (hollow) and 2023–2026 (filled). Few stocks per sector: read as a rough guide."
  }, {
    ht_take: "Trong {w}, những tháng mô hình chưa từng thấy khi được xây dựng, fm-0.9 vẫn xếp đúng chiều ở tầm {h} (IC {ic}, t {t}), {cmp} mức {v} của 2020–2022. struct-1.0 xếp ngược chiều (IC {sic}, t {st}).",
    ht_weaker: "yếu hơn", ht_stronger: "mạnh hơn", ht_same: "gần bằng",
    ht_c_h: "Tầm", ht_c_v: "IC 2020–2022", ht_c_ho: "IC 2023–2026 (t)", ht_c_sl: "Dốc hiệu chỉnh", ht_c_t5: "Năm mã đầu vượt thị trường", ht_c_sh: "Danh mục mười mã, Sharpe sau phí", ht_c_vd: "Đọc là",
    ht_vd_signal: "đúng chiều", ht_vd_weak: "yếu", ht_vd_none: "chưa thấy khác biệt rõ", ht_vd_reverse: "ngược chiều",
    ht_note: "IC: tương quan thứ hạng giữa ước lượng và lợi suất vượt thị trường sau đó, trung bình theo ngày lập. Cách đọc theo t của IC với các ngưỡng của quy tắc bảng điểm (đúng chiều: t ≥ 2 và ít nhất 10 kỳ độc lập; yếu: 1 ≤ t < 2; ngược chiều: t ≤ −1 với ít nhất 5 kỳ; còn lại chưa thấy khác biệt rõ). Dốc hiệu chỉnh bằng 1: ước lượng rộng đúng bằng thực tế; dưới 1: quá tự tin. Cấu hình đóng băng trước khi mở; kết quả ghi nguyên như lúc chạy.",
    ht_year: "IC theo năm, tầm {h}", ht_year_n: "Cột: fm-0.9 theo năm của ngày lập. Các năm đến 2019 dùng để ước lượng mô hình, 2020–2022 để chọn cấu hình, 2023–2026 chưa từng thấy. Cột rỗng: struct-1.0 trong các năm chưa thấy.",
    ht_ph_t: "ước lượng", ht_ph_v: "chọn cấu hình", ht_ph_h: "chưa thấy",
    ht_sig: "Tín hiệu nào còn giữ được", ht_sig_n: "IC của điểm từng nhóm (mỗi tín hiệu nhân chiều kỳ vọng trước khi có dữ liệu), 2020–2022 (chấm rỗng) và 2023–2026 (chấm đặc). Nhóm có chấm đặc bên trái số 0 là đã đi ngược.",
    ht_sig_g: "Nhóm", ht_sig_f: "Từng tín hiệu", ht_sig_fq: "Từng tín hiệu chỉ có cho tầm tháng và tầm quý.",
    g_liquidity: "Thanh khoản, quy mô, rủi ro", g_flows: "Dòng tiền ngoại và tự doanh", g_trend: "Xu hướng", g_fundamentals: "Cơ bản",
    f_MOM: "Quán tính", f_REV: "Đảo chiều ngắn hạn", f_ILLIQ: "Kém thanh khoản", f_SIZE: "Quy mô nhỏ", f_BETA: "Beta", f_MAX: "Tránh ngày lợi suất cực đại", f_LIMIT: "Chạm trần, sàn",
    f_FFLOW: "Khối ngoại mua ròng", f_ROOM: "Room ngoại", f_ROOMFULL: "Hết room ngoại", f_PROP: "Tự doanh mua ròng", f_BM: "Giá trị sổ sách trên giá", f_EP: "Lợi nhuận trên giá",
    f_ROE: "Lợi nhuận trên vốn", f_INV: "Tài sản tăng chậm", f_ACC: "Dồn tích thấp",
    ht_dec: "Khoảng chênh của danh mục tháng đến từ đâu", ht_dec_n: "Mười mã xếp cao nhất mỗi tháng, 2023–2026: fm-0.9 kỳ vọng bao nhiêu, thực tế bao nhiêu, và các phần của khoảng chênh (điểm mỗi tháng). Phần dưới 0 kéo kết quả xuống so với ước lượng.",
    ht_dec_take: "Mô hình kỳ vọng {f} mỗi tháng cho mười mã đầu, thực tế là {r}. Phần lớn nhất là quy mô: {s}.",
    d_forecast: "Kỳ vọng", d_realized: "Thực tế", d_const: "Phần chung của thị trường", d_event: "Quanh ngày công bố", d_idio: "Riêng từng mã", d_cost: "Phí giao dịch",
    ht_learn: "Học được gì", ht_l1: "Mã lớn dẫn dắt. Mã thanh khoản trung bình kém thị trường theo vốn hóa {a} mỗi tháng trong các tháng chưa thấy ({y}: {b}), nên dù thứ hạng đúng chiều, phần lớn mã đứng đầu vẫn dưới thị trường: năm mã đầu vượt thị trường ở {c} số ngày.",
    ht_l2: "Tín hiệu quy mô và thanh khoản đi ngược: IC của nhóm là {a} ở tầm quý, so với {b} trong 2020–2022. Bỏ nhóm này (giả thuyết H1, đặt trước) làm IC tăng từ {c} lên {d} ở tầm tháng và từ {e} lên {f} ở tầm quý (t {t}).",
    ht_l3: "Nhóm cơ bản vẫn giữ ở tầm quý (IC nhóm {a}, t {t}): lợi nhuận trên giá, lợi nhuận trên vốn và dồn tích thấp vẫn đúng chiều, còn giá trị sổ sách trên giá đổi chiều (IC {bm}).",
    ht_l4: "Xếp hạng tầm tháng đúng ở các tháng thị trường giảm (IC {a}, t {t}) và không đúng ở các tháng thị trường tăng (IC {b}).",
    ht_l5: "Ước lượng quá tự tin: mỗi điểm ước lượng chỉ thành khoảng {s} điểm kết quả ở tầm tháng.",
    ht_l6: "Tiếp theo: fm-0.9 bỏ nhóm thanh khoản, quy mô, rủi ro được kiểm trên xếp hạng sống hằng tuần từ tháng 12/2026; không dùng struct-1.0 để xếp hạng. Đây là đề xuất cho đến khi được xác nhận.",
    ht_sec: "Theo ngành, tầm quý", ht_sec_n: "IC trong từng ngành có ít nhất 8 mã mỗi ngày lập và 30 ngày như vậy, 2020–2022 (chấm rỗng) và 2023–2026 (chấm đặc). Mỗi ngành ít mã: chỉ nên đọc như gợi ý."
  });

  function vd(t, n, hz) {
    var ind = hz === "year" ? n / 12 : hz === "quarter" ? n / 3 : n;
    if (t == null || ind < 5) return "none";
    if (t <= -1) return "reverse";
    if (t >= 2 && ind >= 10) return "signal";
    if (t >= 1) return "weak";
    return "none";
  }
  function col(v, ok) { return !ok ? S.C.none : v >= 0 ? S.C.up : S.C.down; }
  function per(x, dp) { return x == null ? "–" : S.sp(x * 100, dp == null ? 2 : dp); }
  function ab(x) { return x == null ? "–" : S.nf(Math.abs(x) * 100, 2) + "%"; }
  function win(H) { return S.date(H.window[0], true) + " – " + S.date(H.window[1], true); }

  // ------------------------------------------------------------------ 1 summary
  function sum(fig, D) {
    var q = P.parts(fig), H = D.holdout, hz = S.st.h, f = H.fm[hz], s = H.struct[hz] || {};
    var d = f.ic - f.ic_valid, cmp = Math.abs(d) < 0.005 ? "ht_same" : d < 0 ? "ht_weaker" : "ht_stronger";
    q.take.textContent = P.fill(S.t("ht_take"), { w: win(H), h: P.hzName(hz), ic: P.ic(f.ic), t: S.nf(f.t, 1), cmp: S.t(cmp), v: P.ic(f.ic_valid),
      sic: P.ic(s.ic), st: S.nf(s.t, 1) });
    var wrap = P.el("div", "sa-tscroll", null, q.plot), t = P.el("table", "sa-t3", null, wrap), th = P.el("tr", null, null, t);
    ["ht_c_h", "ht_c_v", "ht_c_ho", "ht_c_sl", "ht_c_t5", "ht_c_sh", "ht_c_vd"].forEach(function (k) { P.el("th", null, S.t(k), th); });
    [["fm-0.9", H.fm], ["struct-1.0", H.struct]].forEach(function (mm) {
      var g = P.el("tr", "sa-grp", null, t), c = P.el("td", null, mm[0], g); c.colSpan = 7; c.style.borderLeft = "4px solid " + (S.MC ? S.MC[mm[0]] : S.C.ink);
      S.HZ.forEach(function (h) {
        var r = mm[1][h]; if (!r) return;
        var v = vd(r.t, r.n, h), tr = P.el("tr", h === hz ? "is-h" : null, null, t);
        P.el("td", null, P.hzName(h), tr);
        P.el("td", "num", r.ic_valid == null ? "–" : P.ic(r.ic_valid), tr);
        var c2 = P.el("td", "num", P.ic(r.ic) + " (" + S.nf(r.t, 1) + ")", tr); c2.style.color = col(r.ic, v !== "none");
        P.el("td", "num", r.slope == null ? "–" : S.nf(r.slope, 2), tr);
        P.el("td", "num", r.top5 == null ? "–" : P.pc(r.top5), tr);
        P.el("td", "num", r.sharpe == null ? "–" : S.nf(r.sharpe, 2), tr);
        P.el("td", null, S.t("ht_vd_" + v), tr);
      });
    });
    q.note.textContent = S.t("ht_note");
  }

  // ------------------------------------------------------------------ 2 IC by year
  function year(fig, D) {
    var q = P.parts(fig), H = D.holdout, hz = S.st.h, a = (H.year["fm-0.9"] || {})[hz] || [], b = (H.year["struct-1.0"] || {})[hz] || [];
    q.take.textContent = P.fill(S.t("ht_year"), { h: P.hzName(hz) });
    var W = P.W(q.plot, 280), Hh = 230, m = { l: 40, r: 8, t: 22, b: 24 }, svg = P.svg(q.plot, W, Hh, S.t("ht_year", { h: P.hzName(hz) }));
    var yrs = a.map(function (r) { return r[0]; }), x = d3.scaleBand().domain(yrs).range([m.l, W - m.r]).padding(0.25);
    var all = a.concat(b).map(function (r) { return r[1] || 0; }), e = Math.max(0.05, d3.max(all, Math.abs) * 1.1);
    var y = d3.scaleLinear().domain([-e, e]).range([Hh - m.b, m.t]);
    [["ht_ph_t", 2016, 2019], ["ht_ph_v", 2020, 2022], ["ht_ph_h", 2023, 2026]].forEach(function (p) {
      if (x(p[1]) == null) return;
      var x0 = x(p[1]), x1 = (x(p[2]) == null ? W - m.r : x(p[2]) + x.bandwidth());
      if (p[0] === "ht_ph_h") svg.append("rect").attr("x", x0 - 3).attr("y", m.t - 4).attr("width", x1 - x0 + 6).attr("height", Hh - m.b - m.t + 4).attr("fill", S.C.rule).attr("opacity", 0.5);
      svg.append("text").attr("x", (x0 + x1) / 2).attr("y", 12).attr("text-anchor", "middle").attr("font-size", 10.5).attr("fill", S.C.muted).text(S.t(p[0]));
    });
    y.ticks(4).forEach(function (v) {
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(v)).attr("y2", y(v)).attr("stroke", v === 0 ? S.C.ink : S.C.rule);
      svg.append("text").attr("x", m.l - 5).attr("y", y(v)).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 10).attr("fill", S.C.muted).text(S.nf(v, 2));
    });
    var bw = x.bandwidth(), bm = {}; b.forEach(function (r) { bm[r[0]] = r[1]; });
    a.forEach(function (r) {
      var v = r[1] || 0, g = svg.append("g"), w2 = bm[r[0]] != null ? bw / 2 : bw;
      g.append("rect").attr("x", x(r[0])).attr("y", Math.min(y(0), y(v))).attr("width", Math.max(1, w2 - 1)).attr("height", Math.max(1, Math.abs(y(v) - y(0)))).attr("rx", 2).attr("fill", col(v, true));
      if (bm[r[0]] != null) {
        var u = bm[r[0]];
        g.append("rect").attr("x", x(r[0]) + w2 + 1).attr("y", Math.min(y(0), y(u))).attr("width", Math.max(1, w2 - 2)).attr("height", Math.max(1, Math.abs(y(u) - y(0)))).attr("rx", 2)
          .attr("fill", S.C.paper).attr("stroke", col(u, true)).attr("stroke-width", 1.5);
      }
      svg.append("text").attr("x", x(r[0]) + bw / 2).attr("y", Hh - 8).attr("text-anchor", "middle").attr("font-size", 10).attr("fill", S.C.muted).text(W < 420 ? "'" + String(r[0]).slice(2) : r[0]);
      var L = [["fm-0.9", P.ic(v)]]; if (bm[r[0]] != null) L.push(["struct-1.0", P.ic(bm[r[0]])]);
      P.tipOn(g.node(), String(r[0]), L);
    });
    q.note.textContent = S.t("ht_year_n");
  }

  // ------------------------------------------------------------------ 3 signals (dumbbells)
  var sigMode = "g";
  function dumb(box, rows, W, label) {
    var nar = W < 520, rh = nar ? 36 : 24, lw = nar ? 10 : Math.min(170, W * 0.44), Hh = rows.length * rh + 26, svg = P.svg(box, W, Hh, label);
    var e = Math.max(0.05, d3.max(rows, function (r) { return Math.max(Math.abs(r[1] || 0), Math.abs(r[2] || 0)); }) * 1.1);
    var x = d3.scaleLinear().domain([-e, e]).range([lw, W - 10]);
    x.ticks(4).forEach(function (v) {
      svg.append("line").attr("x1", x(v)).attr("x2", x(v)).attr("y1", 4).attr("y2", Hh - 20).attr("stroke", v === 0 ? S.C.ink : S.C.rule);
      svg.append("text").attr("x", x(v)).attr("y", Hh - 6).attr("text-anchor", "middle").attr("font-size", 10).attr("fill", S.C.muted).text(S.nf(v, 2));
    });
    rows.forEach(function (r, i) {
      var yy = 8 + i * rh + (nar ? rh - 10 : rh / 2), g = svg.append("g"), ok = r[3] == null || Math.abs(r[3]) >= 1, c = col(r[2], ok);
      g.append("rect").attr("x", 0).attr("y", 8 + i * rh).attr("width", W).attr("height", rh).attr("fill", "transparent");
      if (nar) g.append("text").attr("x", 0).attr("y", yy - 13).attr("font-size", 11).attr("fill", S.C.ink).text(r[0]);
      else g.append("text").attr("x", lw - 8).attr("y", yy).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 11).attr("fill", S.C.ink).text(r[0]);
      if (r[1] != null && r[2] != null) g.append("line").attr("x1", x(r[1])).attr("x2", x(r[2])).attr("y1", yy).attr("y2", yy).attr("stroke", S.C.muted).attr("stroke-width", 1.5);
      if (r[1] != null) g.append("circle").attr("cx", x(r[1])).attr("cy", yy).attr("r", 5).attr("fill", S.C.paper).attr("stroke", S.C.muted).attr("stroke-width", 1.5);
      if (r[2] != null) g.append("circle").attr("cx", x(r[2])).attr("cy", yy).attr("r", 5.5).attr("fill", c);
      P.tipOn(g.node(), r[0], [["2020–2022", P.ic(r[1])], ["2023–2026", P.ic(r[2]) + (r[3] == null ? "" : " (t " + S.nf(r[3], 1) + ")")]]);
    });
  }
  function sig(fig, D) {
    var q = P.parts(fig), H = D.holdout, hz = S.st.h, f = H.fm[hz], W = P.W(q.plot, 280);
    P.pills(q.bar, [{ k: "g", label: S.t("ht_sig_g") }, { k: "f", label: S.t("ht_sig_f") }], sigMode, function (k) { sigMode = k; sig(fig, D); }, "ht-sig");
    q.take.textContent = S.t("ht_sig");
    if (sigMode === "g") dumb(q.plot, GR.map(function (g) { var r = f.groups[g]; return [S.t("g_" + g), r[0], r[1], r[2]]; }), W, S.t("ht_sig"));
    else {
      var fs = H.features[hz] || H.features.quarter;
      if (!H.features[hz]) P.el("p", "sa-note", S.t("ht_sig_fq"), q.plot);
      var rows = fs.slice().sort(function (a, b) { return GR.indexOf(a[1]) - GR.indexOf(b[1]) || (a[3] - b[3]); });
      dumb(q.plot, rows.map(function (r) { return [S.t("f_" + r[0]), r[2], r[3], r[4]]; }), W, S.t("ht_sig"));
    }
    q.note.textContent = S.t("ht_sig_n");
  }

  // ------------------------------------------------------------------ 4 decomposition
  function dec(fig, D) {
    var q = P.parts(fig), H = D.holdout, dm = {}; H.decomp.forEach(function (r) { dm[r[0]] = r[1]; });
    q.take.textContent = P.fill(S.t("ht_dec_take"), { f: per(dm.forecast), r: per(dm.realized), s: per(dm.SIZE) });
    var nm = function (k) { return S.t("d_" + k) !== "d_" + k ? S.t("d_" + k) : S.t("f_" + k) !== "f_" + k ? S.t("f_" + k) : k; };
    var parts = H.decomp.filter(function (r) { return r[0] !== "forecast" && r[0] !== "realized"; }).sort(function (a, b) { return Math.abs(b[1]) - Math.abs(a[1]); }).slice(0, 9);
    var rows = [["forecast", dm.forecast], ["realized", dm.realized]].concat(parts).map(function (r) {
      var k = r[0], v = r[1] * 100, main = k === "forecast" || k === "realized";
      return [nm(k), v, main ? S.C.ink : v >= 0 ? S.C.up : S.C.down, k === "forecast", [[S.t("pp_pts") || "pts", S.sp(v, 2)]]];
    });
    var W = P.W(q.plot, 280);
    if (W >= 520) P.hbars(q.plot, rows, W, function (v) { return S.sp(v, 2); }, S.t("ht_dec"));
    else {
      var rh = 34, Hh = rows.length * rh + 4, svg = P.svg(q.plot, W, Hh, S.t("ht_dec"));
      var lo = Math.min(0, d3.min(rows, function (r) { return r[1]; })), hi = Math.max(0, d3.max(rows, function (r) { return r[1]; })), x = d3.scaleLinear().domain([lo, hi]).range([2, W - 52]);
      rows.forEach(function (r, i) {
        var y = 2 + i * rh, g = svg.append("g");
        g.append("rect").attr("x", 0).attr("y", y).attr("width", W).attr("height", rh).attr("fill", "transparent");
        g.append("text").attr("x", 0).attr("y", y + 11).attr("font-size", 11).attr("fill", S.C.ink).text(r[0]);
        g.append("rect").attr("x", Math.min(x(0), x(r[1]))).attr("y", y + 16).attr("width", Math.max(1, Math.abs(x(r[1]) - x(0)))).attr("height", 12)
          .attr("fill", r[3] ? S.C.paper : r[2]).attr("stroke", r[2]).attr("stroke-width", r[3] ? 1.5 : 0);
        g.append("text").attr("x", Math.max(x(0), x(r[1])) + 4).attr("y", y + 22).attr("dy", "0.35em").attr("font-size", 10.5).attr("fill", S.C.muted).text(S.sp(r[1], 2));
        P.tipOn(g.node(), r[0], r[4]);
      });
      svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", 14).attr("y2", Hh).attr("stroke", S.C.ink);
    }
    q.note.textContent = S.t("ht_dec_n");
  }

  // ------------------------------------------------------------------ 5 sectors
  function sec(fig, D) {
    var q = P.parts(fig), H = D.holdout, W = P.W(q.plot, 280);
    q.take.textContent = S.t("ht_sec");
    var rows = H.sectors.slice().sort(function (a, b) { return b[2] - a[2]; }).map(function (r) {
      var s = S.SECT && S.SECT[r[0]], n = s ? (S.vi() ? s.vi : s.en) : r[0]; return [n, r[1], r[2], null];
    });
    dumb(q.plot, rows, W, S.t("ht_sec"));
    q.note.textContent = S.t("ht_sec_n");
  }

  // ------------------------------------------------------------------ 6 lessons
  function learn(fig, D) {
    var q = P.parts(fig), H = D.holdout, f = H.fm, by = H.universe.by_year, worst = by.slice().sort(function (a, b) { return a[1] - b[1]; })[0];
    var h1 = {}; H.h1.forEach(function (r) { h1[r["tầm"]] = r; });
    var bm = (H.features.quarter || []).filter(function (r) { return r[0] === "BM"; })[0];
    q.take.textContent = S.t("ht_learn");
    var ul = P.el("ol", "sa-learn", null, q.plot);
    [P.fill(S.t("ht_l1"), { a: ab(H.universe.all), y: worst[0], b: ab(worst[1]), c: P.pc(f.month.top5) }),
     P.fill(S.t("ht_l2"), { a: P.ic(f.quarter.groups.liquidity[1]), b: P.ic(f.quarter.groups.liquidity[0]), c: P.ic(h1.month["IC hiện tại"]), d: P.ic(h1.month["IC bỏ ba nhóm"]),
       e: P.ic(h1.quarter["IC hiện tại"]), f: P.ic(h1.quarter["IC bỏ ba nhóm"]), t: S.nf(h1.quarter["t NW"], 1) }),
     P.fill(S.t("ht_l3"), { a: P.ic(f.quarter.groups.fundamentals[1]), t: S.nf(f.quarter.groups.fundamentals[2], 1), bm: bm ? P.ic(bm[3]) : "–" }),
     P.fill(S.t("ht_l4"), { a: P.ic(f.month.regime.market_down[0]), t: S.nf(f.month.regime.market_down[1], 1), b: P.ic(f.month.regime.market_up[0]) }),
     P.fill(S.t("ht_l5"), { s: S.nf(f.month.slope, 2) }), S.t("ht_l6")].forEach(function (s) { P.el("li", null, s, ul); });
  }

  P.mount("ho_sum", ["holdout"], sum, ["h"]);
  P.mount("ho_year", ["holdout"], year, ["h"]);
  P.mount("ho_sig", ["holdout"], sig, ["h"]);
  P.mount("ho_dec", ["holdout"], dec, []);
  P.mount("ho_sec", ["holdout"], sec, []);
  P.mount("ho_learn", ["holdout"], learn, []);
})();
