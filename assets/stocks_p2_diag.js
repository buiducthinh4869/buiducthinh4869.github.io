/* Stock atlas, part II, sections 2 to 4: waterfall of one stock's estimate (the stock pinned last, else the one ranked first),
   failure map (IC by year x signal group, then by sector), calibration in ten groups. Data: top_bottom, scoreboard, diag,
   stock/SYM. Follows SA.st.h, SA.st.m and the pins. A result that fails its gate is drawn in SA.C.none. */
(function () {
  "use strict";
  var S = window.SA, P = S && S.P; if (!P) return;
  S.add({
    w_take: "{s}, {h}: raw estimate {mu} over the market, {mc} after calibration, rank {r} of {n}. The largest part is {g} ({v} points).",
    w_take0: "{v} at this horizon, so the calibrated estimate is drawn in grey.", w_hint: "Showing the stock ranked first. Pin a stock in the bar above to see its own.",
    w_note: "Parts are the raw estimate by signal group (fm-0.9). The calibrated estimate multiplies the raw one by b_within, the share of the gap between two stocks' estimates that came true on the same date in the validation years.",
    w_base: "base", w_missing: "missing data", w_total: "raw estimate", w_calv: "calibrated",
    f_take: "{m}, {h}: IC was {a} in 2020–2021 and {b} in 2022. In 2022 the {g} group had the lowest IC ({c}).",
    f_take0: "{v} at this horizon, so the map is drawn in grey. The signs still show where the order was reversed.",
    f_note: "Each cell: rank agreement (IC) between a group's part of the estimate and the outcome, mean over the formation dates of the year, ×100. Brown: higher estimates went with higher outcomes. Slate: the reverse. Up to 2019 the check is pseudo out of sample: payoffs use only finished periods, but the settings were chosen on 2020–2022, and there are no financial statements before 2018 (empty cells).",
    f_all: "All signals", f_g_trend: "Trend", f_g_liquidity: "Liquidity, risk", f_g_flows: "Flows", f_g_fundamentals: "Fundamentals", f_g_A: "Value (A)", f_g_B: "Short-term (B)",
    f_year: "Year", f_sh: "By sector, 2020–2022 and 2022",
    s_take: "In 2020–2022 IC within sectors ranged from {lo} ({a}) to {hi} ({b}).", s_t22: " {n} of {k} sectors were below zero in 2022.",
    s_note: "Filled dot: IC within the sector, 2020–2022. Hollow dot: 2022 only. Few stocks per sector, so single values move a lot. The year horizon has no 2022 outcomes yet.",
    k_take: "{m}, {h}, 2020–2022: the lowest tenth of estimates came out {a} against the average of all tenths and the highest tenth {b}.",
    k_take0: "{v} at this horizon: the pattern is drawn in grey.",
    k_note: "Across: stocks sorted into ten groups by estimate on each date (1 = lowest). Dash: average estimate. Dot and line: average outcome over the market with its 90% range. Both are relative to the average of the ten groups.",
    k_hdr: "Estimate and outcome by tenth"
  }, {
    w_take: "{s}, {h}: ước lượng thô {mu} so với thị trường, {mc} sau hiệu chỉnh, hạng {r} trên {n}. Phần lớn nhất là {g} ({v} điểm).",
    w_take0: "{v} ở tầm này, nên ước lượng hiệu chỉnh vẽ màu xám.", w_hint: "Đang hiện mã xếp hạng 1. Hãy ghim một mã ở thanh phía trên để xem mã đó.",
    w_note: "Các phần là ước lượng thô theo nhóm tín hiệu (fm-0.9). Ước lượng hiệu chỉnh bằng ước lượng thô nhân b_within, tức phần chênh lệch ước lượng giữa hai mã đã thành hiện thực trong cùng một ngày ở các năm kiểm định.",
    w_base: "nền", w_missing: "thiếu dữ liệu", w_total: "ước lượng thô", w_calv: "đã hiệu chỉnh",
    f_take: "{m}, {h}: IC là {a} trong 2020–2021 và {b} trong 2022. Năm 2022, nhóm {g} có IC thấp nhất ({c}).",
    f_take0: "{v} ở tầm này, nên bản đồ vẽ màu xám. Dấu của từng ô vẫn cho thấy nơi thứ tự bị đảo.",
    f_note: "Mỗi ô: mức khớp thứ tự (IC) giữa phần ước lượng của một nhóm và kết quả, trung bình các ngày lập trong năm, ×100. Nâu: ước lượng cao hơn đi cùng kết quả cao hơn. Xám xanh: ngược lại. Đến 2019 là kiểm tra giả ngoài mẫu: phần bù chỉ dùng kỳ đã kết thúc, nhưng cấu hình chọn trên 2020–2022 và không có báo cáo tài chính trước 2018 (ô trống).",
    f_all: "Mọi tín hiệu", f_g_trend: "Đà giá", f_g_liquidity: "Thanh khoản, rủi ro", f_g_flows: "Dòng tiền", f_g_fundamentals: "Cơ bản", f_g_A: "Giá trị (A)", f_g_B: "Ngắn hạn (B)",
    f_year: "Năm", f_sh: "Theo ngành, 2020–2022 và 2022",
    s_take: "Trong 2020–2022, IC trong từng ngành từ {lo} ({a}) đến {hi} ({b}).", s_t22: " {n} trên {k} ngành dưới 0 trong năm 2022.",
    s_note: "Chấm đặc: IC trong ngành, 2020–2022. Chấm rỗng: riêng 2022. Mỗi ngành ít mã, nên từng giá trị dao động nhiều. Tầm năm chưa có kết quả 2022.",
    k_take: "{m}, {h}, 2020–2022: nhóm ước lượng thấp nhất có kết quả {a} so với trung bình mười nhóm, nhóm cao nhất {b}.",
    k_take0: "{v} ở tầm này: dạng này vẽ màu xám.",
    k_note: "Trục ngang: các mã chia thành mười nhóm theo ước lượng trong từng ngày (1 = thấp nhất). Gạch: ước lượng trung bình. Chấm và đoạn: kết quả trung bình so với thị trường, kèm khoảng 90%. Cả hai so với trung bình của mười nhóm.",
    k_hdr: "Ước lượng và kết quả theo từng nhóm"
  });

  // ------------------------------------------------------------------ waterfall
  var token = 0;
  P.mount("waterfall", ["top_bottom", "scoreboard"], function (fig, D) {
    var q = P.parts(fig), model = "fm-0.9", hzI = P.hzI(), hz = S.HZ[hzI], rows = P.rows(D, model), sb = D.scoreboard;
    var first = rows.filter(function (r) { return r.r[hzI] === 1; })[0] || rows[0], pinned = S.st.s.length > 0, sym = pinned ? S.active(first.s) : first.s;
    var row = P.by(rows, sym) || first, my = ++token, ok = P.ok(P.vd(sb, model, hz));
    var who = P.el("span", "sa-wf-who", null, q.bar), sw = P.el("span", "sa-sw", null, who); sw.style.background = S.pinCol(row.s) || S.C.ink;
    P.el("span", null, S.name(row) + " (" + row.s + ")", who);
    if (!pinned) P.el("span", "sa-bl", S.t("w_hint"), q.bar);
    S.stock(row.s).then(function (st) {
      if (my !== token) return;
      var h = st.horizons && st.horizons[hz]; if (!h || !h.groups) { S.fail(q.plot); return; }
      var fr = (sb.raw[model] || {})[hz] || 1, fc = (sb.calib[model] || {})[hz] || 1, order = ["base", "trend", "liquidity", "flows", "fundamentals", "missing"];
      var parts = order.filter(function (g) { return h.groups[g] != null; }).map(function (g) { return [g, h.groups[g] * fr]; });
      var w = { parts: parts, mu: h.mu * fr, mu_cal: h.mu * fc };
      var W = Math.min(P.W(q.plot, 280), 640), big = parts.slice().filter(function (p) { return p[0] !== "base" && p[0] !== "missing"; }).sort(function (a, b) { return Math.abs(b[1]) - Math.abs(a[1]); })[0];
      q.take.textContent = P.fill(S.t("w_take"), { s: row.s, h: S.t("hz_" + hz), mu: P.pp(w.mu), mc: P.pp(w.mu_cal), r: S.nf(row.r[hzI]), n: S.nf(rows.length), g: big ? S.t("st_g_" + big[0]) : "–", v: big ? S.nf(big[1] * 100, 1).replace(/^(?=\d)/, "+") : "–" })
        + (ok ? "" : " " + P.fill(S.t("w_take0"), { v: P.cap1(P.vlab(P.vd(sb, model, hz))) }));
      P.waterfall(q.plot, w, W, ok ? (w.mu_cal >= 0 ? S.C.up : S.C.down) : S.C.none);
      q.note.textContent = S.t("w_note");
    }).catch(function (e) { S.fail(q.plot, e); });
  }, ["h", "s", "focus"]);

  // ------------------------------------------------------------------ failure map and sectors
  function failmap(fig, D) {
    var q = P.parts(fig), sb = D.scoreboard, dg = D.diag, model = S.st.m, hzI = P.hzI(), hz = S.HZ[hzI], F = (dg.failmap[model] || {})[hz];
    P.modelPills(q.bar);
    if (!F) { q.take.textContent = S.t("nodata"); return; }
    var ok = P.ok(P.vd(sb, model, hz)), years = dg.years, yi = {}, gi = {};
    F.rows.forEach(function (r) { yi[r[0]] = r; }); F.group_ic.forEach(function (r) { gi[r[0]] = r; });
    var rows = [["all"].concat(years.map(function (y) { return yi[y] ? yi[y][1] : null; }))];
    F.groups.forEach(function (g, j) { rows.push([g].concat(years.map(function (y) { return gi[y] ? gi[y][j + 1] : null; }))); });
    var W = P.W(q.plot, 280), sm = W < 520, lw = sm ? 88 : 138, cw = (W - lw) / years.length, rh = sm ? 32 : 36, H = 24 + rows.length * rh + 4;
    var col = function (v) { return ok ? S.heat(v, 0.15) : P.heatG(v, 0.15); };
    var svg = P.svg(q.plot, W, H, S.t("f_year"));
    years.forEach(function (y, i) { svg.append("text").attr("x", lw + i * cw + cw / 2).attr("y", 14).attr("text-anchor", "middle").attr("font-size", 11).attr("fill", y <= dg.pseudo_until ? S.C.muted : S.C.ink).text(sm ? "’" + String(y).slice(2) : y); });
    rows.forEach(function (r, j) {
      var y0 = 24 + j * rh, lab = S.t("f_" + (r[0] === "all" ? "all" : "g_" + r[0]));
      svg.append("text").attr("x", lw - 6).attr("y", y0 + rh / 2).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", sm ? 10 : 12).attr("font-weight", j ? 400 : 500).attr("fill", S.C.ink).text(lab);
      years.forEach(function (yy, i) {
        var v = r[i + 1], x0 = lw + i * cw, g = svg.append("g"), bg = v == null ? "none" : col(v);
        g.append("rect").attr("x", x0 + 1).attr("y", y0 + 1).attr("width", cw - 2).attr("height", rh - 2).attr("fill", bg).attr("stroke", v == null ? S.C.rule : "none");
        if (v != null) {
          g.append("text").attr("x", x0 + cw / 2).attr("y", y0 + rh / 2).attr("dy", "0.35em").attr("text-anchor", "middle").attr("font-size", sm ? 9.5 : 11).attr("fill", P.heatTx(bg)).text(S.nf(Math.round(v * 100) || 0, 0));
          P.tipOn(g.node(), lab + " · " + yy, [["IC", P.ic(v)], yy <= dg.pseudo_until ? S.t("st_pseudo").split(" (")[0] : ""].filter(Boolean));
        }
      });
    });
    var a = d3.mean(F.rows.filter(function (r) { return r[0] === 2020 || r[0] === 2021; }), function (r) { return r[1]; }), b = (yi[2022] || [])[1], g22 = gi[2022], worst = null;
    if (g22) F.groups.forEach(function (g, j) { var v = g22[j + 1]; if (v != null && (worst == null || v < worst[1])) worst = [g, v]; });
    q.take.textContent = P.fill(S.t("f_take"), { m: model, h: S.t("hz_" + hz), a: P.ic(a), b: P.ic(b), g: worst ? S.t("f_g_" + worst[0]).toLowerCase() : "–", c: worst ? P.ic(worst[1]) : "–" })
      + (ok ? "" : " " + P.fill(S.t("f_take0"), { v: P.cap1(P.vlab(P.vd(sb, model, hz))) }));
    q.note.textContent = S.t("f_note");
  }

  function sectors(fig, D) {
    var q = P.parts(fig), dg = D.diag, model = S.st.m, hz = S.st.h, R = (dg.sectors[model] || {})[hz] || [], ok = P.ok(P.vd(D.scoreboard, model, hz)), vi = S.vi();
    P.el("h3", "sa-h3", S.t("f_sh"), q.plot);
    if (!R.length) { q.take.textContent = S.t("nodata"); return; }
    var W = P.W(q.plot, 280), sm = W < 520, lw = sm ? 130 : 220, rh = 26, H = R.length * rh + 28;
    var e = Math.max(0.1, d3.max(R, function (r) { return Math.max(Math.abs(r[3] || 0), Math.abs(r[4] || 0)); }));
    var x = d3.scaleLinear().domain([-e, e]).nice().range([lw, W - 12]), svg = P.svg(q.plot, W, H, S.t("f_sh"));
    x.ticks(4).forEach(function (v) {
      svg.append("line").attr("x1", x(v)).attr("x2", x(v)).attr("y1", 4).attr("y2", H - 22).attr("stroke", v === 0 ? S.C.ink : S.C.rule);
      svg.append("text").attr("x", x(v)).attr("y", H - 8).attr("text-anchor", "middle").attr("font-size", 10).attr("fill", S.C.muted).text(S.nf(v, 2));
    });
    R.forEach(function (r, i) {
      var y = 6 + i * rh + rh / 2, nm = vi ? r[2] : r[1], g = svg.append("g"), c = function (v) { return ok ? (v >= 0 ? S.C.up : S.C.down) : S.C.none; };
      g.append("rect").attr("x", 0).attr("y", y - rh / 2).attr("width", W).attr("height", rh).attr("fill", "transparent");
      g.append("circle").attr("cx", 5).attr("cy", y).attr("r", 4).attr("fill", S.secCol(r[0]));
      g.append("text").attr("x", 14).attr("y", y).attr("dy", "0.35em").attr("font-size", sm ? 10 : 12).attr("fill", S.C.ink).text(sm && nm.length > 20 ? nm.slice(0, 19) + "…" : nm);
      if (r[3] != null && r[4] != null) g.append("line").attr("x1", x(r[3])).attr("x2", x(r[4])).attr("y1", y).attr("y2", y).attr("stroke", S.C.rule).attr("stroke-width", 2);
      if (r[4] != null) g.append("circle").attr("cx", x(r[4])).attr("cy", y).attr("r", 4).attr("fill", S.C.paper).attr("stroke", c(r[4])).attr("stroke-width", 1.6);
      if (r[3] != null) g.append("circle").attr("cx", x(r[3])).attr("cy", y).attr("r", 4.6).attr("fill", c(r[3]));
      P.tipOn(g.node(), nm, [["IC 2020–2022", P.ic(r[3])], ["IC 2022", P.ic(r[4])]]);
    });
    var v = R.filter(function (r) { return r[3] != null; }), lo = v[v.length - 1], hi = v[0], n22 = R.filter(function (r) { return r[4] != null; });
    q.take.textContent = P.fill(S.t("s_take"), { lo: P.ic(lo[3]), a: vi ? lo[2] : lo[1], hi: P.ic(hi[3]), b: vi ? hi[2] : hi[1] }) + (n22.length ? P.fill(S.t("s_t22"), { n: S.nf(n22.filter(function (r) { return r[4] < 0; }).length), k: S.nf(n22.length) }) : "");
    q.note.textContent = S.t("s_note");
  }
  P.mount("failmap", ["scoreboard", "diag"], failmap, ["h", "m"]);
  P.mount("fsec", ["scoreboard", "diag"], sectors, ["h", "m"]);

  // ------------------------------------------------------------------ calibration in ten groups
  P.mount("calib", ["scoreboard", "diag"], function (fig, D) {
    var q = P.parts(fig), model = S.st.m, hzI = P.hzI(), hz = S.HZ[hzI], rows = ((D.diag.deciles[model] || {})[hz]) || [], ok = P.ok(P.vd(D.scoreboard, model, hz));
    P.modelPills(q.bar);
    if (!rows.length) { q.take.textContent = S.t("nodata"); return; }
    var W = P.W(q.plot, 280), Q = P.dec10(q.plot, rows, W, Math.min(300, Math.max(220, Math.round(W * 0.42))), ok, false);
    q.take.textContent = P.fill(S.t("k_take"), { m: model, h: S.t("hz_" + hz), a: P.pp(Q[0].y, 1), b: P.pp(Q[9].y, 1) }) + (ok ? "" : " " + P.fill(S.t("k_take0"), { v: P.cap1(P.vlab(P.vd(D.scoreboard, model, hz))) }));
    d3.select(q.plot).select("svg").attr("aria-label", S.t("k_hdr"));
    q.note.textContent = S.t("k_note");
  }, ["h", "m"]);
})();
