/* Stock atlas, part II, sections 5 and 6: how struct-1.0 updates its beliefs (prior to posterior of the payoffs kappa and
   beta, and the path through 2015-2022; struct-1.0 only) and block D, input-output tier 1 (tier1.json): exploratory, not past
   its gate. Nothing after 2022 is shown as an outcome. Follows SA.st.h. */
(function () {
  "use strict";
  var S = window.SA, P = S && S.P; if (!P) return;
  S.add({
    b_kappa: "κ (value signal)", b_beta: "β (short-term signals)", b_prior: "Jan 2015", b_post: "end 2022", b_ppos: "P(>0) {p}",
    b_take: "struct-1.0 starts in January 2015 with κ at {k0} and ends 2022 at {k1} at the month horizon. P(κ > 0) = {p}. This is the belief about a payoff, not a test of the stock ranking.",
    b_take2: "The model struct-1.0 itself has {v} at the {h} horizon.",
    b_note: "Model struct-1.0 only. Grey: belief before the validation years (prior). Orange: belief at the end of 2022 (posterior). Each with its 90% interval; each row has its own scale and the vertical line is zero. κ is the payoff to the value signal (ICC), β the payoff to the short-term signals. Not updated after 2022, because the holdout is still closed.",
    b_path: "Belief through time, {h} horizon (mean and 90% interval)", b_hz_month: "month", b_hz_quarter: "quarter", b_hz_year: "year",
    io_tag: "Exploratory", io_take: "Over {w}, a forecast built from input costs agreed in direction with the change in gross margin on average in {h} of firms per quarter, short of the {need} set in advance. It has not passed its gate.",
    io_take2: "By sector it reached the bar in {s}. In the other {n} it did not.", io_take2n: "In no sector did it reach the bar.",
    io_need: "55%", io_nest: "The nested layer, which puts the cost shock into the return equation, was not run, because the first layer did not pass its gate. No result is shown for it.",
    io_hit: "Right direction, by sector", io_rho: "Rank correlation, by sector", io_q: "Right direction, by quarter", io_firms: "{n} firms",
    io_nums_h: "Right direction", io_nums_r: "Rank correlation", io_nums_s: "Sectors with a positive correlation", io_need_l: "bar {v}",
    io_note: "Each row is a group of sectors with the firms that have a mapped input cost. Grey: has not reached the bar, or the rank correlation is not positive. Colour: both hold. A firm-quarter is right when the sign of the forecast change in gross margin matches the sign of the change that came true. Window {w}. Financial and real estate firms are outside this block. Exploratory: the real test is the holdout, which is still closed.",
    io_det: "Numbers behind the gate", io_det_t: "Forecast against outcome, mean over {n} quarters: rank correlation {r} (90% range {lo} … {hi}); right direction {h} (90% range {hlo} … {hhi}); rank correlation of the growth variant {g}. Sectors with a positive correlation: {sp} of {sn}. Rules fixed before the results: mean rank correlation at least 0.15 with t at least 2; direction right in 55% or more, with the lower end of the 90% range above 50%; and at least half of the sectors with a positive correlation. The direction rule was missed, so the layer does not pass.",
    io_of: "{a} of {b}"
  }, {
    b_kappa: "κ (tín hiệu giá trị)", b_beta: "β (tín hiệu ngắn hạn)", b_prior: "01/2015", b_post: "cuối 2022", b_ppos: "P(>0) {p}",
    b_take: "struct-1.0 bắt đầu từ 01/2015 với κ ở {k0} và kết thúc 2022 ở {k1} ở tầm tháng. P(κ > 0) = {p}. Đây là niềm tin về một phần bù, không phải phép thử bảng xếp hạng.",
    b_take2: "Bản thân mô hình struct-1.0 ở tầm {h}: {v}.",
    b_note: "Chỉ mô hình struct-1.0. Xám: niềm tin trước các năm kiểm định (tiên nghiệm). Cam: niềm tin cuối 2022 (hậu nghiệm). Mỗi niềm tin kèm khoảng 90%; mỗi dòng một thang, vạch đứng là 0. κ là phần bù của tín hiệu giá trị (ICC), β là phần bù của các tín hiệu ngắn hạn. Chưa cập nhật sau 2022 vì holdout còn đóng.",
    b_path: "Niềm tin theo thời gian, tầm {h} (trung bình và khoảng 90%)", b_hz_month: "tháng", b_hz_quarter: "quý", b_hz_year: "năm",
    io_tag: "Thăm dò", io_take: "Trong {w}, dự báo dựa trên chi phí đầu vào cùng chiều với thay đổi biên lợi nhuận gộp ở {h} số mã-quý, chưa tới mức {need} đã đặt trước. Phần này chưa qua cổng.",
    io_take2: "Theo ngành, mức đó đạt ở {s}. Ở {n} ngành còn lại thì chưa.", io_take2n: "Không ngành nào đạt mức đó.",
    io_need: "55%", io_nest: "Tầng lồng nhau, đưa cú sốc chi phí vào phương trình lợi suất, chưa được chạy vì tầng đầu không qua cổng. Không có kết quả nào cho tầng này.",
    io_hit: "Đúng chiều, theo ngành", io_rho: "Tương quan thứ hạng, theo ngành", io_q: "Đúng chiều, theo quý", io_firms: "{n} mã",
    io_nums_h: "Đúng chiều", io_nums_r: "Tương quan thứ hạng", io_nums_s: "Ngành có tương quan dương", io_need_l: "mức {v}",
    io_note: "Mỗi dòng là một nhóm ngành cùng các mã có chi phí đầu vào đã ánh xạ. Xám: chưa tới mức đặt trước, hoặc tương quan thứ hạng không dương. Có màu: cả hai đều đạt. Một mã-quý được tính là đúng khi dấu thay đổi biên lợi nhuận gộp dự báo trùng dấu thay đổi đã xảy ra. Giai đoạn {w}. Ngân hàng, tài chính và bất động sản nằm ngoài khối này. Thăm dò: phép thử thật là holdout, hiện vẫn đóng.",
    io_det: "Các số sau cổng", io_det_t: "Dự báo so với kết quả, trung bình {n} quý: tương quan thứ hạng {r} (khoảng 90% {lo} … {hi}); đúng chiều {h} (khoảng 90% {hlo} … {hhi}); tương quan thứ hạng của biến thể tăng trưởng {g}. Ngành có tương quan dương: {sp} trên {sn}. Quy tắc đặt trước khi có kết quả: tương quan thứ hạng trung bình từ 0,15 trở lên với t từ 2 trở lên; đúng chiều từ 55% trở lên, với cận dưới khoảng 90% trên 50%; và ít nhất một nửa số ngành có tương quan dương. Quy tắc đúng chiều không đạt, nên tầng này không qua cổng.",
    io_of: "{a} trên {b}"
  });

  // ------------------------------------------------------------------ belief: prior and posterior
  function bayes(fig, D) {
    var q = P.parts(fig), po = D.diag.posterior, pa = D.posterior.path, hzI = P.hzI(), hz = S.HZ[hzI], sb = D.scoreboard, mc = S.MC["struct-1.0"];
    var W = P.W(q.plot, 280), cols = W < 560 ? 1 : 2, pw = Math.floor((W - (cols - 1) * 28) / cols), rh = 48, lw = 66, grid = P.el("div", "sa-by", null, q.plot);
    ["kappa", "beta"].forEach(function (par) {
      var cell = P.el("div", null, null, grid); P.el("h3", "sa-h3", S.t("b_" + par), cell);
      var svg = P.svg(cell, pw, S.HZ.length * rh + 8, S.t("b_" + par)), lab = [];
      S.HZ.forEach(function (h, i) {
        var d = (po[h] || {})[par]; if (!d) return;
        var y = 6 + i * rh, e = d3.max([d.prior, d.post], function (v) { return Math.abs(v[0]) + 1.645 * v[1]; }) || 0.1, x = d3.scaleLinear().domain([-e, e]).range([lw, pw - 96]);
        var g = svg.append("g"); g.append("rect").attr("x", 0).attr("y", y).attr("width", pw).attr("height", rh - 6).attr("fill", "transparent");
        g.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", y + 2).attr("y2", y + 36).attr("stroke", S.C.ink);
        g.append("text").attr("x", 0).attr("y", y + 14).attr("font-size", 12).attr("fill", h === hz ? S.C.ink : S.C.muted).attr("font-weight", h === hz ? 500 : 400).text(P.hzName(i));
        g.append("text").attr("x", 0).attr("y", y + 30).attr("font-size", 10).attr("fill", S.C.muted).text(P.fill(S.t("b_ppos"), { p: S.nf(d.p_pos * 100) + "%" }));
        [["prior", d.prior, S.C.none, y + 10], ["post", d.post, mc, y + 26]].forEach(function (z) {
          g.append("line").attr("x1", x(z[1][0] - 1.645 * z[1][1])).attr("x2", x(z[1][0] + 1.645 * z[1][1])).attr("y1", z[3]).attr("y2", z[3]).attr("stroke", z[2]).attr("stroke-width", 3).attr("stroke-linecap", "round");
          g.append("circle").attr("cx", x(z[1][0])).attr("cy", z[3]).attr("r", 4).attr("fill", z[2]);
          g.append("text").attr("x", pw - 2).attr("y", z[3]).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 10).attr("fill", z[0] === "post" ? S.C.ink : S.C.muted).text(S.t("b_" + z[0]) + " " + S.nf(z[1][0], 3));
        });
        lab.push(P.hzName(i) + ": " + S.t("b_prior") + " " + S.nf(d.prior[0], 3) + ", " + S.t("b_post") + " " + S.nf(d.post[0], 3));
        P.tipOn(g.node(), P.hzName(i) + " · " + S.t("b_" + par), [[S.t("b_prior"), S.nf(d.prior[0], 3) + " ± " + S.nf(1.645 * d.prior[1], 3)], [S.t("b_post"), S.nf(d.post[0], 3) + " ± " + S.nf(1.645 * d.post[1], 3)], P.fill(S.t("b_ppos"), { p: S.nf(d.p_pos * 100) + "%" })]);
      });
      svg.attr("aria-label", S.t("b_" + par) + ". " + lab.join("; "));
    });
    // path through time at the chosen horizon
    var rows = (pa[hz] || []).filter(function (r) { return r[0] <= "2022-12-31"; }), ph = 170, m = { l: 50, r: 10, t: 10, b: 22 };
    if (rows.length) {
      P.el("p", "sa-cap", P.fill(S.t("b_path"), { h: S.t("b_hz_" + hz) }), q.plot);
      var pg = P.el("div", "sa-by", null, q.plot);
      [["kappa", 1], ["beta", 3]].forEach(function (pp) {
        var cell = P.el("div", null, null, pg), i = pp[1], svg = P.svg(cell, pw, ph, S.t("b_" + pp[0]));
        var ser = rows.filter(function (r) { return r[i] != null; }), ext = d3.extent(ser.reduce(function (a, r) { return a.concat([r[i] - 1.645 * r[i + 1], r[i] + 1.645 * r[i + 1]]); }, [0]));
        var x = d3.scaleTime().domain([new Date(ser[0][0]), new Date(ser[ser.length - 1][0])]).range([m.l, pw - m.r]), y = d3.scaleLinear().domain(ext).nice(4).range([ph - m.b, m.t]);
        P.yGrid(svg, y, m.l, pw - m.r, function (v) { return S.nf(v, Math.abs(ext[1] - ext[0]) < 0.2 ? 2 : 1); }, 4);
        svg.append("path").attr("d", d3.area().x(function (r) { return x(new Date(r[0])); }).y0(function (r) { return y(r[i] - 1.645 * r[i + 1]); }).y1(function (r) { return y(r[i] + 1.645 * r[i + 1]); })(ser)).attr("fill", mc).attr("opacity", 0.18);
        svg.append("path").attr("d", d3.line().x(function (r) { return x(new Date(r[0])); }).y(function (r) { return y(r[i]); })(ser)).attr("fill", "none").attr("stroke", mc).attr("stroke-width", 1.6);
        [2015, 2018, 2021].forEach(function (yr) { svg.append("text").attr("x", x(new Date(yr + "-01-01"))).attr("y", ph - 6).attr("font-size", 10.5).attr("fill", S.C.muted).text(yr); });
        P.el("p", "hs-note", S.t("b_" + pp[0]), cell);
      });
    }
    var k = (po.month || {}).kappa || {}, v = P.vd(sb, "struct-1.0", hz);
    q.take.textContent = P.fill(S.t("b_take"), { k0: S.nf((k.prior || [])[0], 3), k1: S.nf((k.post || [])[0], 3), p: k.p_pos == null ? "–" : S.nf(k.p_pos * 100) + "%" })
      + (P.ok(v) ? "" : " " + P.fill(S.t("b_take2"), { h: S.t("hz_" + hz).replace(/^next /, ""), v: P.vlab(v).toLowerCase() }));
    q.note.textContent = S.t("b_note");
  }
  P.mount("bayes", ["scoreboard", "diag", "posterior"], bayes, ["h"]);

  // ------------------------------------------------------------------ block D, tier 1
  function io(fig, D) {
    var q = P.parts(fig), T = D.tier1, g = T.gate, vi = S.vi(), W = P.W(q.plot, 280), w = S.qlab(T.window[0]) + " – " + S.qlab(T.window[1]);
    var need = S.t("io_need"), bar = 0.55;
    var hitS = T.sectors.filter(function (s) { return s.hit >= bar && s.rho > 0; }), nm = function (s) { return vi ? s.vi : s.en; };
    q.take.textContent = P.fill(S.t("io_take"), { w: w, h: S.pct(g.hit_dgm.mean, 0), need: need }) + " " +
      (!g.pass ? "" : hitS.length ? P.fill(S.t("io_take2"), { s: hitS.map(nm).join(", ").toLowerCase(), n: S.nf(T.sectors.length - hitS.length) }) : S.t("io_take2n"));
    P.el("span", "sa-io-tag", S.t("io_tag") + " · " + P.vlab("none").toLowerCase(), q.plot);
    var nums = P.el("div", "sa-io-nums", null, q.plot);
    [[S.t("io_nums_h"), S.pct(g.hit_dgm.mean, 0), S.t("io_need_l", { v: need }), !g.pass_hit], [S.t("io_nums_r"), S.nf(g.rho_dgm.mean, 2), "", !g.pass_rho],
     [S.t("io_nums_s"), S.t("io_of", { a: S.nf(g.n_sectors_pos), b: S.nf(g.n_sectors) }), "", !g.pass_sectors]].forEach(function (n) {
      var d = P.el("div", n[3] ? "sa-no" : null, null, nums); P.el("b", null, n[1], d); P.el("span", null, n[0] + (n[2] ? " · " + n[2] : ""), d);
    });
    var grid = P.el("div", "sa-io-grid", null, q.plot), a = P.el("div", null, null, grid), b = P.el("div", null, null, grid);
    // sectors: dot of the hit rate, ring of the rank correlation shown in the tooltip and the label
    P.el("h3", "sa-h3", S.t("io_hit"), a);
    var sm = W < 520, lw = sm ? 120 : 170, pw = sm ? W : Math.floor((W - 40) / 2), rh = 26, rows = T.sectors.slice().sort(function (p, r) { return r.hit - p.hit; }), H = rows.length * rh + 30;
    var x = d3.scaleLinear().domain([0.3, 0.8]).range([lw, pw - 12]), svg = P.svg(a, pw, H, S.t("io_hit"));
    [0.4, 0.5, 0.6, 0.7].forEach(function (v) { svg.append("line").attr("x1", x(v)).attr("x2", x(v)).attr("y1", 4).attr("y2", H - 22).attr("stroke", v === 0.5 ? S.C.ink : S.C.rule).attr("stroke-dasharray", v === 0.5 ? "3 3" : null);
      svg.append("text").attr("x", x(v)).attr("y", H - 8).attr("text-anchor", "middle").attr("font-size", 10).attr("fill", S.C.muted).text(S.pct(v, 0)); });
    svg.append("line").attr("x1", x(bar)).attr("x2", x(bar)).attr("y1", 4).attr("y2", H - 22).attr("stroke", S.C.muted).attr("stroke-width", 1.2);
    rows.forEach(function (s, i) {
      var y = 6 + i * rh + rh / 2, ok = s.hit >= bar && s.rho > 0, c = ok && T.gate.pass ? S.C.up : S.C.none, gg = svg.append("g");
      gg.append("rect").attr("x", 0).attr("y", y - rh / 2).attr("width", pw).attr("height", rh).attr("fill", "transparent");
      gg.append("text").attr("x", lw - 8).attr("y", y).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", sm ? 10.5 : 12).attr("fill", S.C.ink).text(sm && nm(s).length > 17 ? nm(s).slice(0, 16) + "…" : nm(s));
      gg.append("line").attr("x1", x(0.3)).attr("x2", x(s.hit)).attr("y1", y).attr("y2", y).attr("stroke", S.C.rule);
      gg.append("circle").attr("cx", x(s.hit)).attr("cy", y).attr("r", 5).attr("fill", ok ? c : S.C.paper).attr("stroke", c).attr("stroke-width", 1.8);
      P.tipOn(gg.node(), nm(s), [[S.t("io_nums_h"), S.pct(s.hit, 0)], [S.t("io_nums_r"), S.nf(s.rho, 2)], S.t("io_firms", { n: S.nf(s.n_firms) }), (ok ? "" : P.vlab("none") + " · ") + S.t("p_expl")]);
    });
    // quarters
    P.el("h3", "sa-h3", S.t("io_q"), b);
    var qs = T.quarters, qh = 190, mm = { l: 40, r: 6, t: 10, b: 22 }, sv = P.svg(b, pw, qh, S.t("io_q"));
    var xq = d3.scaleBand().domain(qs.map(function (r) { return r[0]; })).range([mm.l, pw - mm.r]).padding(0.25), yq = d3.scaleLinear().domain([0.2, 0.8]).range([qh - mm.b, mm.t]);
    [0.3, 0.5, 0.7].forEach(function (v) { sv.append("line").attr("x1", mm.l).attr("x2", pw - mm.r).attr("y1", yq(v)).attr("y2", yq(v)).attr("stroke", v === 0.5 ? S.C.ink : S.C.rule).attr("stroke-dasharray", v === 0.5 ? "3 3" : null);
      sv.append("text").attr("x", mm.l - 5).attr("y", yq(v)).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 10).attr("fill", S.C.muted).text(S.pct(v, 0)); });
    qs.forEach(function (r, i) {
      var gq = sv.append("g");
      gq.append("rect").attr("x", xq(r[0])).attr("width", xq.bandwidth()).attr("y", Math.min(yq(0.5), yq(r[2]))).attr("height", Math.max(1, Math.abs(yq(r[2]) - yq(0.5)))).attr("fill", S.C.none);
      gq.append("rect").attr("x", xq(r[0])).attr("width", xq.bandwidth()).attr("y", mm.t).attr("height", qh - mm.t - mm.b).attr("fill", "transparent");
      if (i % 4 === 0) gq.append("text").attr("x", xq(r[0])).attr("y", qh - 6).attr("font-size", 10).attr("fill", S.C.muted).text(r[0].slice(0, 4));
      P.tipOn(gq.node(), S.qlab(r[0]), [[S.t("io_nums_h"), S.pct(r[2], 0)], [S.t("io_nums_r"), S.nf(r[1], 2)], S.t("io_firms", { n: S.nf(r[3]) })]);
    });
    P.el("p", "hs-note", S.t("io_nest"), q.plot).style.marginTop = "1rem";
    var det = P.el("details", "sa-det", null, q.plot); P.el("summary", null, S.t("io_det"), det);
    P.el("p", "small", P.fill(S.t("io_det_t"), { n: S.nf(g.rho_dgm.n_q), r: S.nf(g.rho_dgm.mean, 2), lo: S.nf(g.rho_dgm.lo90, 2), hi: S.nf(g.rho_dgm.hi90, 2), h: S.pct(g.hit_dgm.mean, 1), hlo: S.pct(g.hit_dgm.lo90, 1), hhi: S.pct(g.hit_dgm.hi90, 1), g: S.nf(g.rho_gr.mean, 2), sp: S.nf(g.n_sectors_pos), sn: S.nf(g.n_sectors) }), det);
    q.note.textContent = P.fill(S.t("io_note"), { w: w });
  }
  P.mount("io", ["tier1"], io, []);
})();
