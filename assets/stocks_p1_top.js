/* Stock atlas, part I, section 1: the five stocks the model places highest and the five lowest at the chosen horizon.
   Term curves across month, quarter, year (calibrated by default), a stock x horizon matrix, small multiples of the
   past monthly estimate (to 2022 with outcomes closed afterwards). Data: top_bottom, scoreboard, hero. Follows SA.st.h, m, pins. */
(function () {
  "use strict";
  var S = window.SA, P = S && S.P; if (!P) return;
  S.add({
    t_up: "Highest", t_dn: "Lowest", t_pin: "Pinned", t_stock: "Stock",
    t_take1: "{hz}: the model places {a} highest ({av}, {view}) and {b} lowest ({bv}).",
    t_take2: "{v} at this horizon: of the five ranked highest {x} beat the market in {seg}, of the five ranked lowest {y}.",
    t_note: "Estimates are returns over the market in percentage points, {view}. A dashed grey segment or an open dot marks a horizon where the estimate has not shown a clear difference yet. Matrix colour is scaled within each column. Click a stock to pin it.",
    t_view_cal: "calibrated", t_view_raw: "raw", t_axis: "Over the market",
    t_sm: "Monthly estimate of fm-0.9 since {y} (raw, shared scale). Dashed line: from {y2} on only estimates exist, outcomes stay closed.",
    t_sm_h: "How these stocks were placed in the past", t_rank: "rank {r}", t_nopast: "no history"
  }, {
    t_up: "Cao nhất", t_dn: "Thấp nhất", t_pin: "Đã ghim", t_stock: "Mã",
    t_take1: "{hz}: mô hình xếp {a} cao nhất ({av}, {view}) và {b} thấp nhất ({bv}).",
    t_take2: "{v} ở tầm này: trong năm mã xếp cao nhất có {x} vượt thị trường giai đoạn {seg}, trong năm mã xếp thấp nhất có {y}.",
    t_note: "Ước lượng là mức vượt thị trường, tính bằng điểm phần trăm, {view}. Đoạn xám đứt nét hoặc chấm rỗng đánh dấu tầm chưa thấy khác biệt rõ. Màu ma trận chia theo từng cột. Bấm vào một mã để ghim.",
    t_view_cal: "đã hiệu chỉnh", t_view_raw: "thô", t_axis: "So với thị trường",
    t_sm: "Ước lượng tháng của fm-0.9 từ {y} (thô, cùng thang). Đường đứt: từ {y2} chỉ có ước lượng, kết quả vẫn đóng.",
    t_sm_h: "Các mã này đã được xếp thế nào trước đây", t_rank: "hạng {r}", t_nopast: "chưa có lịch sử"
  });

  var pastCache = null;
  function pastOf(hero) {
    if (pastCache && pastCache.h === hero) return pastCache.m;
    var m = {};
    (hero.past || []).forEach(function (e) { e.s.forEach(function (s, i) { (m[s] = m[s] || []).push([e.d, e.m[i]]); }); });
    var idx = {}; hero.stocks.forEach(function (h, i) { idx[h.s] = i; });
    ((hero.past_live || {}).dates || []).forEach(function (e) {
      for (var s in idx) { var v = e.m[idx[s]]; if (v != null) (m[s] = m[s] || []).push([e.d, v]); }
    });
    pastCache = { h: hero, m: m };
    return m;
  }

  function items(rows, hzI) {
    var n = rows.length, ok = rows.filter(function (r) { return r.r[hzI] != null; }).sort(function (a, b) { return a.r[hzI] - b.r[hzI]; });
    var out = [], seen = {};
    ok.slice(0, 5).forEach(function (r, i) { out.push({ r: r, kind: "up", col: S.UPS[i], g: S.t("t_up") }); seen[r.s] = 1; });
    ok.slice(-5).reverse().forEach(function (r, i) { if (!seen[r.s]) out.push({ r: r, kind: "dn", col: S.DNS[i], g: S.t("t_dn") }); seen[r.s] = 1; });
    S.st.s.forEach(function (s, i) { var r = P.by(rows, s); if (r && !seen[s]) { out.push({ r: r, kind: "pin", col: S.PINC[i], g: S.t("t_pin") }); } else if (r) { var it = out.filter(function (o) { return o.r.s === s; })[0]; if (it) it.pin = S.PINC[i]; } });
    return out;
  }

  function curves(box, D, model, its, key, oks) {
    var W = P.W(box, 280), narrow = W < 520, H = narrow ? 300 : 340, m = { l: 46, r: narrow ? 58 : 72, t: 16, b: 46 };
    var all = []; its.forEach(function (it) { it.r[key].forEach(function (v) { all.push(v); }); });
    var e = Math.max(Math.abs(d3.min(all)), Math.abs(d3.max(all)), 0.5), lo = Math.min(0, d3.min(all)), hi = Math.max(0, d3.max(all));
    var y = d3.scaleLinear().domain([lo, hi]).nice(5).range([H - m.b, m.t]);
    var xs = [0, 1, 2].map(function (k) { return m.l + 14 + k * (W - m.l - m.r - 28) / 2; });
    var svg = P.svg(box, W, H, S.t("t_axis")), g = svg.append("g");
    P.yGrid(g, y, m.l, W - m.r, function (v) { return S.sp(v, Math.abs(y.domain()[1] - y.domain()[0]) < 4 ? 1 : 0); }, 5);
    [0, 1, 2].forEach(function (k) {
      g.append("text").attr("x", xs[k]).attr("y", H - m.b + 18).attr("text-anchor", "middle").attr("fill", S.C.ink).attr("font-size", 12).text(P.hzName(k));
      g.append("text").attr("x", xs[k]).attr("y", H - m.b + 33).attr("text-anchor", "middle").attr("fill", oks[k] ? S.C.muted : S.C.none).attr("font-size", 10.5).text(P.vlab(D.scoreboard.rows[model][S.HZ[k]].verdict));
    });
    var ends = its.map(function (it) { return y(it.r[key][2]); }), ly = P.spread(ends, 12, m.t + 4, H - m.b);
    var gs = g.selectAll("g.sa-item").data(its).enter().append("g").attr("class", "sa-item").style("cursor", "pointer");
    gs.each(function (it, i) {
      var n = d3.select(this), v = it.r[key], w = it.kind === "pin" || it.pin ? 2.4 : 1.7, pc = it.kind === "pin" ? it.col : it.pin || it.col;
      [0, 1].forEach(function (k) {
        var both = oks[k] && oks[k + 1];
        n.append("line").attr("x1", xs[k]).attr("x2", xs[k + 1]).attr("y1", y(v[k])).attr("y2", y(v[k + 1])).attr("stroke", both ? it.col : S.C.none)
          .attr("stroke-width", w).attr("stroke-dasharray", both ? null : "4 3");
      });
      [0, 1, 2].forEach(function (k) {
        n.append("circle").attr("cx", xs[k]).attr("cy", y(v[k])).attr("r", 3.6).attr("fill", oks[k] ? it.col : S.C.paper).attr("stroke", oks[k] ? it.col : S.C.none).attr("stroke-width", 1.6);
      });
      n.append("line").attr("class", "sa-hit").attr("x1", xs[0]).attr("x2", xs[2]).attr("y1", y(v[0])).attr("y2", y(v[2])).attr("stroke", "transparent").attr("stroke-width", 16);
      if (it.pin || it.kind === "pin") n.append("circle").attr("cx", W - m.r + 3).attr("cy", ly[i]).attr("r", 3).attr("fill", pc);
      n.append("text").attr("x", W - m.r + (it.pin || it.kind === "pin" ? 9 : 6)).attr("y", ly[i]).attr("dy", "0.35em").attr("font-size", 11.5).attr("font-weight", it.kind === "pin" ? 500 : 400)
        .attr("fill", S.C.ink).text(it.r.s);
      P.bindStock(this, D, model, it.r, function (on) { gs.attr("opacity", function (o) { return !on || o === it ? 1 : 0.22; }); });
    });
  }

  function matrix(box, D, model, its, key, oks) {
    var tb = P.el("table", "sa-mx", null, box), hd = tb.createTHead().insertRow(), vmax = [0, 1, 2].map(function (k) {
      return d3.max(its, function (it) { return Math.abs(it.r[key][k]); }) || 1; });
    var th = P.el("th", null, S.t("t_stock"), hd); th.scope = "col";
    [0, 1, 2].forEach(function (k) { var h = P.el("th", "num", P.hzName(k), hd); h.scope = "col"; });
    var body = tb.createTBody(), last = "";
    its.forEach(function (it) {
      if (it.g !== last) { last = it.g; var sr = body.insertRow(); sr.className = "sa-mx-g"; var c = P.el("th", null, it.g, sr); c.colSpan = 4; c.scope = "colgroup"; }
      var tr = body.insertRow(), r = it.r;
      var h = P.el("th", "sa-mx-s", null, tr); h.scope = "row";
      var b = P.el("button", "sa-sym", null, h); b.type = "button";
      var sw = P.el("span", "sa-sw", null, b); sw.style.background = S.secCol(r.sec);
      P.el("span", "sa-sy", r.s, b); P.el("span", "sa-nm", S.name(r), h);
      b.setAttribute("aria-label", S.t("p_open", { s: r.s })); b.addEventListener("click", function () { S.pin(r.s); });
      tr.addEventListener("mouseenter", function (ev) { var t = P.tipRow(D, model, r); S.tip.show(ev, t[0], t[1]); });
      tr.addEventListener("mousemove", S.tip.move); tr.addEventListener("mouseleave", S.tip.hide);
      b.addEventListener("focus", function (ev) { var t = P.tipRow(D, model, r); S.tip.show(ev, t[0], t[1]); }); b.addEventListener("blur", S.tip.hide);
      [0, 1, 2].forEach(function (k) {
        var v = r[key][k], td = tr.insertCell(); td.className = "num";
        var bg = oks[k] ? S.heat(v, vmax[k]) : P.heatG(v, vmax[k]); td.style.background = bg; td.style.color = P.heatTx(bg);
        P.el("span", "sa-v", S.sp(v, 1), td); P.el("span", "sa-r", "#" + r.r[k], td);
      });
    });
  }

  function smalls(box, D, model, its) {
    var past = pastOf(D.hero), ok = P.ok(P.vd(D.scoreboard, "fm-0.9", "month")), vals = [];
    its.forEach(function (it) { (past[it.r.s] || []).forEach(function (p) { vals.push(p[1]); }); });
    if (!vals.length) return null;
    var e = Math.max(Math.abs(d3.min(vals)), Math.abs(d3.max(vals)), 0.5), hzI = P.hzI();
    var all = []; D.hero.past.forEach(function (p) { all.push(p.d); }); ((D.hero.past_live || {}).dates || []).forEach(function (p) { all.push(p.d); });
    all.sort(); var t0 = +new Date(all[0]), t1 = +new Date(all[all.length - 1]);
    var x = d3.scaleLinear().domain([t0, t1]).range([2, 118]), y = d3.scaleLinear().domain([-e, e]).range([42, 2]);
    var live = ((D.hero.past_live || {}).dates || [])[0], cutd = live ? live.d : all[all.length - 1], cutx = x(+new Date(cutd.slice(0, 7) + "-01"));
    its.forEach(function (it) {
      var c = P.el("div", "sa-sm", null, box), s = past[it.r.s] || [];
      var head = P.el("div", "sa-sm-h", null, c), bt = P.el("button", "sa-sym", null, head); bt.type = "button";
      P.el("span", "sa-sw", null, bt).style.background = S.secCol(it.r.sec); P.el("span", "sa-sy", it.r.s, bt);
      bt.addEventListener("click", function () { S.pin(it.r.s); }); bt.setAttribute("aria-label", S.t("p_open", { s: it.r.s }));
      P.el("span", "sa-sm-r", S.t("t_rank", { r: S.nf(it.r.r[hzI]) }), head);
      if (!s.length) { P.el("span", "sa-sm-n", S.t("t_nopast"), c); return; }
      var sv = d3.select(c).append("svg").attr("class", "sa-svg sa-spark").attr("viewBox", "0 0 120 44").attr("preserveAspectRatio", "none").attr("aria-hidden", "true");
      sv.append("line").attr("x1", 0).attr("x2", 120).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", S.C.ink).attr("stroke-width", 0.8).attr("vector-effect", "non-scaling-stroke");
      sv.append("line").attr("x1", cutx).attr("x2", cutx).attr("y1", 0).attr("y2", 44).attr("stroke", S.C.muted).attr("stroke-dasharray", "2 2").attr("stroke-width", 0.8).attr("vector-effect", "non-scaling-stroke");
      sv.append("path").attr("d", d3.line().x(function (p) { return x(+new Date(p[0])); }).y(function (p) { return y(p[1]); }).defined(function (p) { return p[1] != null; })(s))
        .attr("fill", "none").attr("stroke", ok ? it.col : S.C.none).attr("stroke-width", 1.3).attr("vector-effect", "non-scaling-stroke");
    });
    return { y: all[0].slice(0, 4), y2: cutd.slice(0, 4) };
  }

  P.mount("top", ["top_bottom", "scoreboard", "hero"], function (fig, D) {
    var q = P.parts(fig), model = S.st.m, hzI = P.hzI(), hz = S.HZ[hzI], key = P.raw ? "raw" : "cal", sb = D.scoreboard;
    var rows = P.rows(D, model), its = items(rows, hzI);
    var oks = S.HZ.map(function (h) { return P.ok(P.vd(sb, model, h)); });
    P.modelPills(q.bar); P.rawPills(q.bar);
    var top = its.filter(function (i) { return i.kind === "up"; }), dn = its.filter(function (i) { return i.kind === "dn"; });
    var vv = P.vd(sb, model, hz), bt = sb.beat[model][hz], view = S.t(P.raw ? "t_view_raw" : "t_view_cal");
    if (top.length && dn.length) {
      q.take.textContent = P.fill(S.t("t_take1"), { hz: P.cap1(S.t("hz_" + hz)), a: top[0].r.s, av: S.sp(top[0].r[key][hzI]), b: dn[0].r.s, bv: S.sp(dn[0].r[key][hzI]), view: view }) + " " +
        P.fill(S.t("t_take2"), { v: P.cap1(P.vlab(vv)), x: P.pc(bt.top5), y: P.pc(bt.bottom5), seg: P.seg(sb) });
    }
    var wrap = P.el("div", "sa-two", null, q.plot), a = P.el("div", "sa-curves", null, wrap), b = P.el("div", "sa-matrix", null, wrap);
    curves(a, D, model, its, key, oks);
    matrix(b, D, model, its, key, oks);
    var sm = P.el("div", "sa-smwrap", null, q.plot); P.el("h3", "sa-h3", S.t("t_sm_h"), sm);
    var yy = smalls(P.el("div", "sa-smalls", null, sm), D, model, its);
    if (yy) P.el("p", "hs-note", P.fill(S.t("t_sm"), yy), sm); else sm.remove();
    q.note.textContent = P.fill(S.t("t_note"), { view: view });
  });
})();
