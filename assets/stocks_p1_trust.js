/* Stock atlas, part I, sections 2 and 3: "How far can the estimates be trusted?" (table per horizon from scoreboard.json and the
   realised beat rate of each rank group) and the comparison of fm-0.9 and struct-1.0 (model_compare.json). A result that fails
   the pre-registered rule is drawn in SA.C.none and said so. Follows SA.st.h and SA.st.m. */
(function () {
  "use strict";
  var S = window.SA, P = S && S.P; if (!P) return;
  S.add({
    r_h: "Horizon", r_ic: "Rank agreement (IC)", r_wins: "Periods won, after costs", r_sp: "Top − bottom fifth, after costs (90% range)", r_ind: "Independent periods",
    r_inf: "Estimates too wide by", r_v: "Verdict", r_na: "no range: under five independent periods", r_narrow: "narrower (×{x})",
    r_take1: "{m}, validation {seg}: {n} of 3 horizons show a signal under the rule set before the test.",
    r_take2: "The {h} horizon rests on about {k} independent periods, so it is read with care.",
    r_take3: "The {h} horizon rests on about {k} independent period.",
    r_rule_s: "How the verdict is set",
    r_rule: "Rule, set before the test: no clear difference yet if |t| < 1 or fewer than 5 independent periods; weak signal if 1 ≤ t < 2 (or t ≥ 2 with fewer than 10 independent periods); signal if t ≥ 2 with at least 10 independent periods; reversed if t ≤ −1 with at least 5 independent periods. t is the top − bottom fifth after costs divided by its standard error (Newey–West or block bootstrap, the smaller |t|). Independent periods are formation dates whose outcome windows overlap by at most 10%. Costs: 0.4% per round trip times the share of new names. Estimates too wide by 1 / b_within: how many times the gap between two stocks' estimates exceeds the gap that came true on the same date. The validation years also served to choose the settings, so these results are optimistic.",
    r_bh: "How often each rank group beat the market", r_bl: "Lowest five", r_bhh: "Highest five", r_b_lo: "lowest tenth", r_b_lo2: "lowest", r_b_hi2: "highest", r_b_hi: "highest tenth",
    r_btake: "At the {h} horizon the five highest-ranked stocks beat the market in {a} of periods and the five lowest in {b} ({seg}). {v}.",
    r_bnote: "Each dot is the share of dates on which the stocks of a rank group ended above the market. Ten tenths from the lowest to the highest estimate, with the highest five and lowest five at the ends. Grey: no clear difference yet.",
    r_dates: "{n} dates", r_half: "half",
    c_take1: "{h}: the highest fifth over the lowest fifth gave {a} per period after costs for fm-0.9 ({va}) and {b} for struct-1.0 ({vb}).",
    c_take2: "Both models were tuned on the same {seg} years, so these numbers are optimistic.",
    c_rng: "Top − bottom fifth, after costs, with 90% range", c_ts: "Through time at the {h} horizon: top − bottom fifth per formation date, after costs",
    c_ts_n: "Longer horizons overlap, so neighbouring dates are not independent. Dots are single dates.", c_nr: "under five independent periods",
    c_model: "struct-1.0 sets the weight of each signal by Bayesian updating from a prior fixed before the data."
  }, {
    r_h: "Tầm", r_ic: "Mức khớp thứ tự (IC)", r_wins: "Số kỳ thắng, sau phí", r_sp: "Nhóm đỉnh − nhóm đáy, sau phí (khoảng 90%)", r_ind: "Số kỳ độc lập",
    r_inf: "Ước lượng rộng hơn thực tế", r_v: "Nhận định", r_na: "không tính khoảng: dưới năm kỳ độc lập", r_narrow: "hẹp hơn (×{x})",
    r_take1: "{m}, kiểm định {seg}: {n} trên 3 tầm có tín hiệu theo quy tắc ghi trước khi kiểm định.",
    r_take2: "Tầm {h} chỉ dựa trên khoảng {k} kỳ độc lập, nên cần đọc thận trọng.",
    r_take3: "Tầm {h} chỉ dựa trên khoảng {k} kỳ độc lập.",
    r_rule_s: "Nhận định được đặt ra thế nào",
    r_rule: "Quy tắc ghi trước khi kiểm định: chưa thấy khác biệt rõ khi |t| < 1 hoặc dưới 5 kỳ độc lập; tín hiệu yếu khi 1 ≤ t < 2 (hoặc t ≥ 2 nhưng dưới 10 kỳ độc lập); có tín hiệu khi t ≥ 2 và ít nhất 10 kỳ độc lập; ngược chiều khi t ≤ −1 với ít nhất 5 kỳ độc lập. t là chênh lệch nhóm đỉnh − nhóm đáy sau phí chia cho sai số chuẩn (Newey–West hoặc bootstrap khối, lấy |t| nhỏ hơn). Kỳ độc lập là các ngày lập có khoảng kết quả chồng nhau không quá 10%. Phí: 0,4% mỗi vòng mua bán nhân tỷ lệ mã mới. Ước lượng rộng hơn thực tế 1 / b_within: chênh lệch ước lượng giữa hai mã lớn gấp mấy lần chênh lệch đã xảy ra trong cùng ngày. Các năm kiểm định cũng dùng để chọn cấu hình, nên kết quả này lạc quan.",
    r_bh: "Mỗi nhóm hạng đã vượt thị trường bao nhiêu lần", r_bl: "Năm mã thấp nhất", r_bhh: "Năm mã cao nhất", r_b_lo: "mười phần thấp nhất", r_b_lo2: "thấp nhất", r_b_hi2: "cao nhất", r_b_hi: "mười phần cao nhất",
    r_btake: "Ở tầm {h}, năm mã xếp cao nhất vượt thị trường trong {a} số kỳ và năm mã thấp nhất trong {b} ({seg}). {v}.",
    r_bnote: "Mỗi chấm là tỷ lệ ngày mà các mã của một nhóm hạng kết thúc trên thị trường. Mười nhóm từ ước lượng thấp nhất đến cao nhất, hai đầu là năm mã cao nhất và năm mã thấp nhất. Màu xám: chưa thấy khác biệt rõ.",
    r_dates: "{n} ngày", r_half: "một nửa",
    c_take1: "{h}: nhóm một phần năm cao nhất so với nhóm thấp nhất cho {a} mỗi kỳ sau phí với fm-0.9 ({va}) và {b} với struct-1.0 ({vb}).",
    c_take2: "Cả hai mô hình được chỉnh trên cùng các năm {seg}, nên các số này lạc quan.",
    c_rng: "Nhóm đỉnh − nhóm đáy, sau phí, kèm khoảng 90%", c_ts: "Theo thời gian ở tầm {h}: nhóm đỉnh − nhóm đáy mỗi ngày lập, sau phí",
    c_ts_n: "Các tầm dài chồng lên nhau, nên các ngày kề nhau không độc lập. Mỗi chấm là một ngày.", c_nr: "dưới năm kỳ độc lập",
    c_model: "struct-1.0 đặt trọng số mỗi tín hiệu bằng cập nhật Bayes từ một tiên nghiệm cố định trước khi có dữ liệu."
  });

  // ------------------------------------------------------------------ section 2: the table
  function rangeSvg(td, r, lo, hi, ok) {
    var W = 150, H = 22, x = d3.scaleLinear().domain([lo, hi]).range([4, W - 4]);
    var s = d3.select(td).append("svg").attr("class", "sa-svg sa-rng").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H).attr("aria-hidden", "true");
    s.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", 2).attr("y2", H - 2).attr("stroke", S.C.ink).attr("stroke-width", 1);
    var c = ok ? (r.q5q1 >= 0 ? S.C.up : S.C.down) : S.C.none;
    if (r.n_ind >= 5) s.append("line").attr("x1", x(r.lo90)).attr("x2", x(r.hi90)).attr("y1", H / 2).attr("y2", H / 2).attr("stroke", c).attr("stroke-width", 2).attr("opacity", 0.55);
    s.append("circle").attr("cx", x(r.q5q1)).attr("cy", H / 2).attr("r", 4).attr("fill", ok ? c : S.C.paper).attr("stroke", c).attr("stroke-width", 1.6);
  }
  function trust(fig, D) {
    var q = P.parts(fig), sb = D.scoreboard, model = S.st.m, R = sb.rows[model], H = S.HZ;
    P.modelPills(q.bar);
    var ns = H.filter(function (h) { return R[h].verdict === "signal"; }).length;
    var low = H.map(function (h) { return [h, R[h].n_ind]; }).sort(function (a, b) { return a[1] - b[1]; })[0];
    var tk = P.fill(S.t("r_take1"), { m: model, seg: P.seg(sb), n: S.nf(ns) });
    if (low[1] < 5) tk += " " + P.fill(S.t(low[1] === 1 ? "r_take3" : "r_take2"), { h: P.hzName(low[0]).toLowerCase(), k: S.nf(low[1]) });
    q.take.textContent = tk;
    var lo = d3.min(H, function (h) { return R[h].n_ind >= 5 ? R[h].lo90 : R[h].q5q1; }), hi = d3.max(H, function (h) { return R[h].n_ind >= 5 ? R[h].hi90 : R[h].q5q1; });
    lo = Math.min(lo, 0); hi = Math.max(hi, 0);
    var tb = P.el("table", "sa-tbl", null, q.plot), hd = tb.createTHead().insertRow();
    ["r_h", "r_ic", "r_wins", "r_sp", "r_ind", "r_inf", "r_v"].forEach(function (k) { var h = P.el("th", null, S.t(k), hd); h.scope = "col"; });
    var body = tb.createTBody();
    H.forEach(function (h, k) {
      var r = R[h], ok = P.ok(r.verdict), tr = body.insertRow();
      tr.tabIndex = 0;
      var th = P.el("th", null, P.hzName(k), tr); th.scope = "row";
      var cells = [
        [P.ic(r.ic), "r_ic"], [S.t("p_win", { w: S.nf(r.wins), n: S.nf(r.n) }), "r_wins"], [null, "r_sp"], [S.nf(r.n_ind), "r_ind"],
        [r.b_within > 0 ? (r.inflation < 1 ? S.t("r_narrow", { x: S.nf(r.inflation, 1) }) : "×" + S.nf(r.inflation, 1)) : "–", "r_inf"], [P.vlab(r.verdict), "r_v"]];
      cells.forEach(function (c) {
        var td = tr.insertCell(); td.setAttribute("data-label", S.t(c[1])); td.className = c[1] === "r_v" ? "sa-vd sa-vd-" + (ok ? "ok" : "none") : "num";
        if (c[1] === "r_sp") {
          var sp = P.el("span", "sa-rng-t", P.pp(r.q5q1), td); sp.style.color = ok ? S.C.ink : S.C.muted;
          if (r.n_ind >= 5) P.el("span", "sa-rng-r", "(" + P.pp(r.lo90) + " … " + P.pp(r.hi90) + ")", td); else P.el("span", "sa-rng-r", S.t("r_na"), td);
          rangeSvg(td, r, lo, hi, ok);
        } else td.textContent = c[0];
      });
    });
    var det = P.el("details", "sa-det", null, q.plot); P.el("summary", null, S.t("r_rule_s"), det); P.el("p", "small", S.t("r_rule"), det);
    q.note.textContent = "";
  }

  // ------------------------------------------------------------------ section 2b: beat rate of rank groups
  function beat(fig, D) {
    var q = P.parts(fig), sb = D.scoreboard, model = S.st.m, B = sb.beat[model], H = S.HZ, hzI = P.hzI(), hz = H[hzI];
    P.modelPills(q.bar);
    q.take.textContent = P.fill(S.t("r_btake"), { h: P.hzName(hzI).toLowerCase(), a: P.pc(B[hz].top5), b: P.pc(B[hz].bottom5), seg: P.seg(sb), v: P.cap1(P.vlab(P.vd(sb, model, hz))) });
    var vals = []; H.forEach(function (h) { vals = vals.concat(B[h].dec, [B[h].top5, B[h].bottom5]); });
    var lo = Math.min(0.4, Math.floor(d3.min(vals) * 20) / 20), hi = Math.max(0.6, Math.ceil(d3.max(vals) * 20) / 20);
    var W = P.W(q.plot, 280), cols = W >= 640 ? 3 : 1, gap = 18, pw = Math.floor((W - gap * (cols - 1)) / cols), ph = cols === 1 ? 200 : 230;
    var row = P.el("div", "sa-panels", null, q.plot);
    H.forEach(function (h, k) {
      var box = P.el("div", "sa-panel", null, row), v = P.vd(sb, model, h), ok = P.ok(v), b = B[h];
      var hh = P.el("h3", "sa-h3", P.hzName(k) + " · " + P.vlab(v), box); if (!ok) hh.className += " sa-grey";
      var m = { l: 40, r: 6, t: 8, b: 40 }, svg = P.svg(box, pw, ph, P.hzName(k));
      var cats = ["b"].concat(d3.range(1, 11), ["t"]), x = d3.scalePoint().domain(cats).range([m.l + 8, pw - m.r - 8]).padding(0.2), y = d3.scaleLinear().domain([lo, hi]).range([ph - m.b, m.t]);
      d3.range(lo, hi + 0.001, 0.05).forEach(function (t) { var yy = y(t);
        svg.append("line").attr("x1", m.l).attr("x2", pw - m.r).attr("y1", yy).attr("y2", yy).attr("stroke", Math.abs(t - 0.5) < 1e-6 ? S.C.ink : S.C.rule).attr("stroke-width", Math.abs(t - 0.5) < 1e-6 ? 1 : 0.7).attr("stroke-dasharray", Math.abs(t - 0.5) < 1e-6 ? "3 3" : null);
        if (Math.round(t * 100) % 10 === 0) svg.append("text").attr("x", m.l - 5).attr("y", yy).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 10.5).attr("fill", S.C.muted).text(S.pct(t)); });
      function dot(c, val, big, lab, key, sx) {
        var col = ok ? (val >= 0.5 ? S.C.up : S.C.down) : S.C.none;
        var g = svg.append("g").attr("tabindex", 0).attr("role", "img").attr("aria-label", lab + ": " + S.pct(val, 1)).style("outline-offset", "2px");
        g.append("circle").attr("cx", x(c)).attr("cy", y(val)).attr("r", big ? 6 : 4.2).attr("fill", big ? S.C.paper : col).attr("stroke", col).attr("stroke-width", big ? 2.2 : 1);
        var show = function (ev) { S.tip.show(ev, lab, [[S.t("beat"), S.pct(val, 1)], S.t("r_dates", { n: S.nf(b.n_dates) })]); };
        g.on("mouseenter", show).on("mousemove", function (ev) { S.tip.move(ev); }).on("mouseleave blur", function () { S.tip.hide(); }).on("focus", show);
      }
      dot("b", b.bottom5, true, S.t("r_bl")); dot("t", b.top5, true, S.t("r_bhh"));
      b.dec.forEach(function (v, i) { dot(i + 1, v, false, S.t("r_b_lo") + (i ? " +" + i : "")); });
      svg.append("text").attr("x", x("b")).attr("y", ph - m.b + 16).attr("text-anchor", "start").attr("font-size", 10.5).attr("fill", S.C.muted).attr("dx", -8).text(S.t("r_bl"));
      svg.append("text").attr("x", x("t")).attr("y", ph - m.b + 16).attr("text-anchor", "end").attr("font-size", 10.5).attr("fill", S.C.muted).attr("dx", 8).text(S.t("r_bhh"));
      if (pw >= 300) {
        svg.append("text").attr("x", x(1)).attr("y", ph - m.b + 31).attr("text-anchor", "start").attr("font-size", 10).attr("fill", S.C.muted).text("◂ " + S.t("r_b_lo2"));
        svg.append("text").attr("x", x(10)).attr("y", ph - m.b + 31).attr("text-anchor", "end").attr("font-size", 10).attr("fill", S.C.muted).text(S.t("r_b_hi2") + " ▸");
      } else {
        svg.append("text").attr("x", x(1)).attr("y", ph - m.b + 31).attr("text-anchor", "start").attr("font-size", 10).attr("fill", S.C.muted).text("◂");
        svg.append("text").attr("x", x(10)).attr("y", ph - m.b + 31).attr("text-anchor", "end").attr("font-size", 10).attr("fill", S.C.muted).text("▸");
      }
    });
    q.note.textContent = S.t("r_bnote");
  }

  // ------------------------------------------------------------------ section 3: fm-0.9 against struct-1.0
  function compare(fig, D) {
    var q = P.parts(fig), sb = D.scoreboard, mc = D.model_compare, H = S.HZ, hzI = P.hzI(), hz = H[hzI], M = ["fm-0.9", "struct-1.0"];
    P.modelPills(q.bar);
    var a = sb.rows["fm-0.9"][hz], b = sb.rows["struct-1.0"][hz];
    q.take.textContent = P.fill(S.t("c_take1"), { h: P.hzName(hzI), a: P.pp(a.q5q1), b: P.pp(b.q5q1), va: P.vlab(a.verdict).toLowerCase(), vb: P.vlab(b.verdict).toLowerCase() }) + " " + P.fill(S.t("c_take2"), { seg: P.seg(sb) });
    var W = P.W(q.plot, 280), narrow = W < 520, lw = narrow ? 92 : 150, rw = narrow ? 0 : 150, rh = 26, gp = 12, m = { t: 22, b: 22 };
    var cap = P.el("p", "sa-cap", S.t("c_rng"), q.plot);
    var Hh = m.t + 3 * (2 * rh + gp) + m.b - gp;
    var svg = P.svg(q.plot, W, Hh, S.t("c_rng"));
    var all = []; H.forEach(function (h) { M.forEach(function (md) { var r = sb.rows[md][h]; all.push(r.q5q1); if (r.n_ind >= 5) all.push(r.lo90, r.hi90); }); });
    var lo = Math.min(0, d3.min(all)), hi = Math.max(0, d3.max(all)), x = d3.scaleLinear().domain([lo, hi]).nice(5).range([lw, W - rw - 10]);
    x.ticks(5).forEach(function (t) {
      svg.append("line").attr("x1", x(t)).attr("x2", x(t)).attr("y1", m.t - 6).attr("y2", Hh - m.b + 4).attr("stroke", t === 0 ? S.C.ink : S.C.rule);
      svg.append("text").attr("x", x(t)).attr("y", Hh - 6).attr("text-anchor", "middle").attr("font-size", 10.5).attr("fill", S.C.muted).text(S.sp(t * 100, 0));
    });
    H.forEach(function (h, k) {
      var y0 = m.t + k * (2 * rh + gp);
      svg.append("text").attr("x", 0).attr("y", y0 + rh - 4).attr("font-size", 12).attr("font-weight", 500).attr("fill", S.C.ink).text(P.hzName(k));
      M.forEach(function (md, j) {
        var r = sb.rows[md][h], ok = P.ok(r.verdict), c = ok ? S.MC[md] : S.C.none, yy = y0 + j * rh + rh / 2;
        var g = svg.append("g").attr("tabindex", 0).attr("role", "img").attr("aria-label", md + ", " + P.hzName(k) + ": " + P.pp(r.q5q1) + ", " + P.vlab(r.verdict));
        g.append("text").attr("x", lw - 8).attr("y", yy).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 11).attr("fill", S.C.muted).text(md);
        if (r.n_ind >= 5) g.append("line").attr("x1", x(r.lo90)).attr("x2", x(r.hi90)).attr("y1", yy).attr("y2", yy).attr("stroke", c).attr("stroke-width", 2.4).attr("opacity", 0.55);
        g.append("circle").attr("cx", x(r.q5q1)).attr("cy", yy).attr("r", 5).attr("fill", ok ? c : S.C.paper).attr("stroke", c).attr("stroke-width", 1.8);
        if (!narrow) g.append("text").attr("x", W - rw + 6).attr("y", yy).attr("dy", "0.35em").attr("font-size", 11).attr("fill", ok ? S.C.ink : S.C.muted).text(P.vlab(r.verdict));
        var show = function (ev) { S.tip.show(ev, md + " · " + P.hzName(k), [[S.t("r_sp"), P.pp(r.q5q1)], r.n_ind >= 5 ? [S.t("r_sp").replace(/ \(.*/, ""), P.pp(r.lo90) + " … " + P.pp(r.hi90)] : S.t("c_nr"), [S.t("r_ind"), S.nf(r.n_ind)], [S.t("r_v"), P.vlab(r.verdict)]]); };
        g.on("mouseenter", show).on("mousemove", function (ev) { S.tip.move(ev); }).on("mouseleave blur", function () { S.tip.hide(); }).on("focus", show);
      });
    });
    // through time
    P.el("p", "sa-cap", P.fill(S.t("c_ts"), { h: P.hzName(hzI).toLowerCase() }), q.plot);
    var ph = 220, mm = { l: 46, r: narrow ? 62 : 84, t: 10, b: 24 }, ts = P.svg(q.plot, W, ph, S.t("c_ts", { h: "" }));
    var ser = M.map(function (md) { return (mc.valid_spread[md][hz] || []).map(function (p) { return [+new Date(p[0]), p[1] * 100]; }); });
    var vals = []; ser.forEach(function (s) { s.forEach(function (p) { vals.push(p[1]); }); });
    var xt = d3.scaleTime().domain(d3.extent([].concat.apply([], ser.map(function (s) { return s.map(function (p) { return p[0]; }); })))).range([mm.l, W - mm.r]);
    var yv = d3.scaleLinear().domain(d3.extent(vals.concat([0]))).nice(4).range([ph - mm.b, mm.t]);
    P.yGrid(ts, yv, mm.l, W - mm.r, function (v) { return S.sp(v, 0); }, 4);
    d3.timeYear.range(new Date(xt.domain()[0]), new Date(+xt.domain()[1] + 1)).forEach(function (d, i) {
      ts.append("text").attr("x", xt(d)).attr("y", ph - 6).attr("font-size", 10.5).attr("fill", S.C.muted).attr("text-anchor", "start").text(d.getFullYear());
    });
    var ly = [];
    M.forEach(function (md, j) {
      var ok = P.ok(sb.rows[md][hz].verdict), c = ok ? S.MC[md] : S.C.none, s = ser[j];
      if (!s.length) return;
      ts.append("path").attr("d", d3.line().x(function (p) { return xt(p[0]); }).y(function (p) { return yv(p[1]); })(s)).attr("fill", "none").attr("stroke", c)
        .attr("stroke-width", 1.6).attr("stroke-dasharray", j ? "5 3" : null);
      ly.push([md, yv(s[s.length - 1][1]), c]);
    });
    var pos = P.spread(ly.map(function (l) { return l[1]; }), 13, mm.t + 6, ph - mm.b);
    ly.forEach(function (l, i) { ts.append("text").attr("x", W - mm.r + 6).attr("y", pos[i]).attr("dy", "0.35em").attr("font-size", 11.5).attr("fill", S.C.ink).text(l[0]); });
    q.note.textContent = S.t("c_ts_n") + " " + S.t("c_model");
  }

  P.mount("trust", ["scoreboard"], trust, ["m", "h"]);
  P.mount("beat", ["scoreboard"], beat, ["m", "h"]);
  P.mount("compare", ["scoreboard", "model_compare"], compare, ["m", "h"]);
})();
