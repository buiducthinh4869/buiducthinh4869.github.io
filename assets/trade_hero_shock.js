/* Trade atlas hero, part 4 of 6: steps 1 to 4, the four shocks (TA.H.SHK). Two linked parts, from hero_index.json
   (scripts/s17_hero_index.py; values in million US$):
   - left column: index chart of the shock's key flows, 2012 to 2024, index = 100 in the year before (pre); a dashed
     line at the shock's date; the pre and post years shaded; at the end of each line its name, its value in the post
     year and its change from pre to post. The headline names the one key flow with the largest change in US$.
   - globe: the key flows stand out, every other flow stays at 15%. Before | After | Change (default Change): Before
     and After draw dots and arc widths by that year's value and fade between them over 600 ms; Change draws each key
     pair as an arc as wide as its post value, over a faint halo as wide as its pre value, coloured by its % change
     (blue rose, orange fell). COVID-19: the key flows are the seven groups, so in Change every pair is coloured by
     its own change.
   The years come from the selects in the step's panel or from the page bar (a year after pre becomes post, a year up
   to pre becomes pre), and the chart and the globe follow together. */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  T.add({
    s_pre: "Before", s_post: "After", s_chg: "Change", s_mode: "What the globe shows", s_ypre: "Year before", s_ypost: "Year after",
    s_idx: "Index, {p} = 100 (log scale)", s_eu: "EU", s_us: "US", s_oth: ", other goods",
    s_up: "{s} rose from {a} in {p} to {b} in {q} ({c}).", s_dn: "{s} fell from {a} in {p} to {b} in {q} ({c}).",
    sj_s301: "Sales of goods on the lists from {e} to {i}", sj_rus: "Sales of fuels, minerals, chemicals and plastics from {e} to {i}",
    sj_chip: "Sales of semiconductor devices, chips and chip-making machines from {e} to {i}", sj_covid: "World trade in {g}",
    s_eul: "the EU (27 members)", s_chipall: "The five flows together went from {a} in {p} to {b} in {q} ({c}).",
    s_kpre: "Key flows (line colours as in the chart), {y}", s_kbg: "Other flows (faint)",
    s_kchg: "Change of each key flow, {p} to {q}", s_kw: "Line width: value in {q}; pale halo: value in {p}",
    s_kcov: "Change of each country pair, {p} to {q}", s_knew: "Pair not drawn in {p}", s_kgrey: "Other flows (grey, faint)",
    s_val: "Value, {y}:", s_ch: "Change, {p} to {q}:", s_pair: "(all goods of the pair)", s_shock: "{m}/{y}"
  }, {
    s_pre: "Trước", s_post: "Sau", s_chg: "Thay đổi", s_mode: "Quả cầu thể hiện", s_ypre: "Năm trước", s_ypost: "Năm sau",
    s_idx: "Chỉ số, {p} = 100 (thang log)", s_eu: "EU", s_us: "Mỹ", s_oth: ", hàng khác",
    s_up: "{s} tăng từ {a} năm {p} lên {b} năm {q} ({c}).", s_dn: "{s} giảm từ {a} năm {p} xuống {b} năm {q} ({c}).",
    sj_s301: "Các mặt hàng trong danh sách mà {e} bán sang {i}", sj_rus: "Nhiên liệu, khoáng sản, hóa chất và nhựa mà {e} bán sang {i}",
    sj_chip: "Linh kiện bán dẫn, chip và máy làm chip mà {e} bán sang {i}", sj_covid: "Thương mại thế giới nhóm {g}",
    s_eul: "EU (27 nước)", s_chipall: "Cộng cả năm luồng: từ {a} năm {p} đến {b} năm {q} ({c}).",
    s_kpre: "Các luồng chính (màu như trên biểu đồ), năm {y}", s_kbg: "Các luồng khác (mờ)",
    s_kchg: "Thay đổi của từng luồng chính, {p} đến {q}", s_kw: "Độ dày đường: giá trị năm {q}; viền nhạt: giá trị năm {p}",
    s_kcov: "Thay đổi của từng cặp nước, {p} đến {q}", s_knew: "Cặp nước không được vẽ năm {p}", s_kgrey: "Các luồng khác (xám, mờ)",
    s_val: "Giá trị năm {y}:", s_ch: "Thay đổi, {p} đến {q}:", s_pair: "(mọi mặt hàng của cặp nước)", s_shock: "{m}/{y}"
  });
  var SID = { 1: "s301", 2: "covid", 3: "rus", 4: "chip" };
  var DEFPOST = { s301: 2019, covid: 2020, rus: 2023, chip: 2023 };
  var LABS = { s301: ["CHN", "USA", "MEX", "VNM"], rus: ["RUS", "IND", "CHN", "DEU"], chip: ["CHN", "USA", "KOR", "TWN"] };
  var SHORT = { en: ["Food", "Fuels, chemicals", "Textiles", "Metals", "Machinery", "Transport", "Other"], vi: ["Nông sản", "Nhiên liệu, hóa chất", "Dệt may", "Kim loại", "Máy móc", "Vận tải", "Khác"] };
  var NEW = "#5b6773", BG = "#56616b";   // BG darker than the 0 % grey of the change scale
  var SH = X.SHK = { step: 0, id: null, mode: "chg", yrs: {} };
  var fig = X.fig || document.querySelector(".th-fig"), modeEl = fig && fig.querySelector(".th-mode");
  if (!fig) return;

  function S() { return X.IX.shocks[SH.id]; }
  function panel() { return fig.querySelector('.th-step[data-step="' + SH.step + '"]'); }
  function yi(y) { return y - X.Y0; }
  function lc(t) { return t.charAt(0).toLocaleLowerCase() + t.slice(1); }
  // a key line: colour, exporter, importer ("EU" for the 27), short name for the chart, subject for the headline
  function lines() {
    var n = 0;
    return S().lines.map(function (ln) {
      var o = { ln: ln, v: ln.v, ref: ln.ref };
      if (ln.g != null) { o.col = X.GCOL[ln.g]; o.name = SHORT[T.vi() ? "vi" : "en"][ln.g]; o.subj = T.t("sj_covid", { g: lc(X.gname(ln.g)) }); return o; }
      var e = ln.pairs[0].i, js = d3.groups(ln.pairs, function (p) { return p.j; }).map(function (q) { return q[0]; }), eu = js.length > 1;
      o.col = ln.ref ? X.REF : X.LCOL[n++ % X.LCOL.length];
      o.name = sn(e) + " → " + (eu ? T.t("s_eu") : sn(js[0])) + (ln.ref ? T.t("s_oth") : "");
      o.subj = T.t("sj_" + SH.id, { e: T.cname(e), i: eu ? T.t("s_eul") : T.cname(js[0]) });
      return o;
    });
  }
  function sn(c) { return c === "USA" ? T.t("s_us") : T.cname(c); }   // short names for the chart labels
  function chg(a, b) { return a > 0 ? b / a - 1 : null; }

  // ---------------------------------------------------------------- left column: years, headline, index chart
  function yearsUI() {
    var box = panel().querySelector(".th-yrs"), yr = SH.yrs[SH.id];
    box.textContent = "";
    [["s_ypre", 0], ["s_ypost", 1]].forEach(function (q) {
      var lb = T.el("label", "th-sel"), sel = T.el("select");
      lb.appendChild(T.el("span", null, T.t(q[0]) + " "));
      X.YEARS.forEach(function (y) {
        if (q[1] === 0 ? y >= yr[1] : y <= yr[0]) return;
        var o = T.el("option", null, String(y)); o.value = y; sel.appendChild(o);
      });
      sel.value = yr[q[1]];
      sel.addEventListener("change", function () { var c = yr.slice(); c[q[1]] = +sel.value; SH.yrs[SH.id] = c; draw(false); });
      lb.appendChild(sel); box.appendChild(lb);
    });
  }
  function modeUI() {
    var yr = SH.yrs[SH.id];
    T.seg(modeEl, [["pre", T.t("s_pre") + " " + yr[0]], ["post", T.t("s_post") + " " + yr[1]], ["chg", T.t("s_chg")]], SH.mode, function (v) { SH.mode = v; draw(false); });
    modeEl.setAttribute("aria-label", T.t("s_mode"));
  }
  function headline(L, p, q) {
    var best = null;
    L.forEach(function (o) { if (o.ref) return; var d = o.v[yi(q)] - o.v[yi(p)]; if (!best || Math.abs(d) > Math.abs(best.d)) best = { o: o, d: d }; });
    var a = best.o.v[yi(p)], b = best.o.v[yi(q)];
    var t = T.t(best.d >= 0 ? "s_up" : "s_dn", { s: best.o.subj, a: X.m(a), b: X.m(b), p: p, q: q, c: X.sg(chg(a, b), 0) });
    return t.charAt(0).toLocaleUpperCase() + t.slice(1);
  }
  function chart(L, p, q) {
    var box = panel().querySelector(".th-idx"); box.textContent = "";
    var W = Math.max(260, box.clientWidth || 300), H = L.length > 6 ? 270 : 230, m = { l: 34, r: 132, t: 22, b: 22 };
    var sv = d3.select(box).append("svg").attr("class", "th-isvg").attr("width", W).attr("height", H).attr("viewBox", "0 0 " + W + " " + H)
      .attr("role", "img").attr("aria-label", T.t("s_idx", { p: p }));
    var ix = function (o, y) { var b = o.v[yi(p)]; return b > 0 && o.v[yi(y)] > 0 ? o.v[yi(y)] / b * 100 : null; };
    var vals = []; L.forEach(function (o) { X.YEARS.forEach(function (y) { var v = ix(o, y); if (v) vals.push(v); }); });
    var lo = Math.min(90, d3.min(vals) * 0.9), hi = Math.max(112, d3.max(vals) * 1.1);
    var x = d3.scaleLinear().domain([X.Y0, X.Y1]).range([m.l, W - m.r]), y = d3.scaleLog().domain([lo, hi]).range([H - m.b, m.t]);
    sv.append("text").attr("class", "th-it").attr("x", 0).attr("y", 11).text(T.t("s_idx", { p: p }));
    [p, q].forEach(function (yy) { sv.append("rect").attr("class", "th-ib").attr("x", x(yy - 0.5)).attr("width", x(yy + 0.5) - x(yy - 0.5)).attr("y", m.t).attr("height", H - m.b - m.t); });
    var tv = [5, 10, 25, 50, 100, 200, 400, 1000, 2000].filter(function (v) { return v >= lo && v <= hi; });
    sv.append("g").attr("class", "th-iax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).tickValues(tv).tickFormat(d3.format("d")).tickSize(3));
    sv.append("g").attr("class", "th-iax").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues([2012, 2016, 2020, 2024]).tickFormat(d3.format("d")).tickSize(3));
    sv.append("line").attr("class", "th-i100").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(100)).attr("y2", y(100));
    var t0 = X.SH.shocks[SH.id].t0.split("-"), ts = +t0[0] + (+t0[1] - 0.5) / 12;
    sv.append("line").attr("class", "th-ishk").attr("x1", x(ts)).attr("x2", x(ts)).attr("y1", m.t).attr("y2", H - m.b);
    sv.append("text").attr("class", "th-ishl").attr("x", x(ts) - 3).attr("text-anchor", "end").attr("y", H - m.b - 4).text(T.t("s_shock", { m: +t0[1], y: t0[0] }));
    var labs = [];
    L.slice().sort(function (a, b) { return (a.ref ? 0 : 1) - (b.ref ? 0 : 1); }).forEach(function (o) {
      var pts = X.YEARS.map(function (yy) { return [yy, ix(o, yy)]; }).filter(function (d) { return d[1]; });
      sv.append("path").attr("class", "th-il" + (o.ref ? " th-iref" : "")).attr("stroke", o.col)
        .attr("d", d3.line().x(function (d) { return x(d[0]); }).y(function (d) { return y(d[1]); })(pts));
      var vq = ix(o, q); if (vq) sv.append("circle").attr("cx", x(q)).attr("cy", y(vq)).attr("r", 2.6).attr("fill", o.col);
      var last = pts[pts.length - 1];
      labs.push({ y: y(last[1]), o: o });
    });
    T.spread(labs, 23, m.t + 4, H - m.b + 6).forEach(function (L2) {
      var o = L2.o, a = o.v[yi(p)], b = o.v[yi(q)], g = sv.append("text").attr("class", "th-ilab").attr("x", W - m.r + 6).attr("y", L2.ly - 2);
      g.append("tspan").attr("fill", o.col).attr("class", "th-iln").text(o.name);
      g.append("tspan").attr("x", W - m.r + 6).attr("dy", 11).text(q + ": " + X.m(b).replace("US$ ", "$") + " · " + X.sg(chg(a, b), 0));
    });
  }
  function draw(flash) {
    var p = SH.yrs[SH.id][0], q = SH.yrs[SH.id][1], L = lines(), pn = panel();
    pn.querySelector(".th-cap").textContent = headline(L, p, q);
    var k2 = pn.querySelector(".th-kk2");
    if (k2) {   // chips: the five flows together (spec 2026-12-14: report the total next to the largest change)
      var A = d3.sum(L, function (o) { return o.v[yi(p)]; }), B = d3.sum(L, function (o) { return o.v[yi(q)]; });
      k2.textContent = T.t("s_chipall", { a: X.m(A), b: X.m(B), p: p, q: q, c: X.sg(chg(A, B), 0) });
    }
    yearsUI(); modeUI(); chart(L, p, q);
    var y = SH.mode === "pre" ? p : q;
    X.setBar(y);
    X.show({ kind: "shock", id: SH.id, pre: p, post: q, mode: SH.mode, y: y, flash: !!flash, ms: 600 });
  }
  SH.draw = draw;
  // hero_index.json loads with the first shock step (not on page load)
  var ixP = null;
  SH.enter = function (step) {
    SH.step = step; SH.id = SID[step];
    ixP = ixP || X.load("hero_index").then(function (d) { X.IX = d; });
    Promise.all([ixP, X.moreRoutes()]).then(function () {
      if (SH.step !== step || X.step !== step) return;
      if (!SH.yrs[SH.id]) SH.yrs[SH.id] = [S().pre, DEFPOST[SH.id]];
      draw(true);
    }, function (e) { T.warn(e); });   // the step stays empty and the failure goes to the console
  };
  // a year from the page bar: after pre -> the year after (shown as After unless Change), else the year before
  function ok() { return X.step >= 1 && X.step <= 4 && SH.id && X.IX && SH.yrs[SH.id]; }
  SH.onYear = function (y) {
    if (!ok()) return;
    var yr = SH.yrs[SH.id].slice();
    if (y > yr[0]) { yr[1] = y; if (SH.mode === "pre") SH.mode = "post"; } else { yr[0] = y; SH.mode = "pre"; }
    SH.yrs[SH.id] = yr; draw(false);
  };
  T.onLang(function () { if (ok()) draw(false); });
  window.addEventListener("resize", function () { if (ok()) chart(lines(), SH.yrs[SH.id][0], SH.yrs[SH.id][1]); });

  // ---------------------------------------------------------------- globe
  function arcW(v, u) { return Math.min(16, 1 + 0.55 * Math.sqrt(Math.max(0, v) / u)); }
  // colour of a change: blue rose, orange fell; the scale ends at +-60% (+-25% for COVID-19, whose changes are smaller)
  function divS(id) { var m = id === "covid" ? 0.25 : 0.6; return d3.scaleLinear().domain([-m, -m / 2, 0, m / 2, m]).range(X.DIV.range()).clamp(true); }
  function divTicks(id) { var m = id === "covid" ? 25 : 60; return [["−" + m + "%", 0], ["−" + m / 2 + "%", 25], ["0", 50], ["+" + m / 2 + "%", 75], ["+" + m + "%", 100]]; }
  var DIVC = X.DIV.range();
  SH.scene = function (G, spec, live) {
    var p = spec.pre, q = spec.post, y = spec.y, md = spec.mode, id = spec.id;
    X.yearText(md === "chg" ? p + " → " + q : String(y));
    var L = lines(), DV = divS(id);
    G.setLabels(LABS[id] ? LABS[id].map(function (c) { return { iso: c, h: T.cname(c) }; }) : X.labelsAll(y));
    return Promise.all([X.flows(p), X.flows(q)]).then(function (a) {
      if (!live()) return;
      var fp = a[0], fq = a[1], f = y === p ? fp : fq, u = X.unit(f.u), items = X.allItems(f), arcs = [];
      if (id === "covid") {
        if (md === "chg") {
          var pv = {}; fp.f.forEach(function (r) { var s = 0; for (var g = 0; g < 7; g++) s += r[2 + g]; pv[r[0] + "-" + r[1]] = s; });
          var tot = {}; fq.f.forEach(function (r) { var s = 0; for (var g = 0; g < 7; g++) s += r[2 + g]; tot[r[0] + "-" + r[1]] = s; });
          items.forEach(function (it) {
            var k = it.e + "-" + it.i, c = chg(pv[k], tot[k]); it.col = c == null ? NEW : DV(c);
            it.tip = { h: T.t("h_flow", { e: T.cname(it.e), i: T.cname(it.i) }), m: X.gname(it.g), rows: [[T.t("s_val", { y: q }), X.m(it.v)]].concat(c == null ? [] : [[T.t("s_ch", { p: p, q: q }) + " " + T.t("s_pair"), X.sg(c)]]) };
          });
          X.setKey([["grad", DIVC, divTicks(id), T.t("s_kcov", { p: p, q: q })], ["dot", NEW, T.t("s_knew", { p: p })], ["p", T.t("h_unit", { u: X.m(u) }), 1]]);
        } else X.keyGroups(u);
      } else {
        var sub = {}, keyIt = [];
        L.forEach(function (o, n) {
          o.ln.pairs.forEach(function (pr) {
            var ri = X.route(pr.i, pr.j), vp = d3.sum(pr.v[yi(p)]), vq = d3.sum(pr.v[yi(q)]), c = chg(vp, vq), vy = d3.sum(pr.v[yi(y)]);
            var tip = { h: T.t("h_flow", { e: T.cname(pr.i), i: T.cname(pr.j) }), m: o.name, rows: [[T.t("s_val", { y: y }), X.m(vy)]].concat(c == null ? [] : [[T.t("s_ch", { p: p, q: q }), X.sg(c)]]) };
            pr.v[yi(y)].forEach(function (v, g) {
              sub[pr.i + "-" + pr.j + "|" + g] = (sub[pr.i + "-" + pr.j + "|" + g] || 0) + v;
              if (v > 0 && ri >= 0) keyIt.push({ key: o.ln.id + "|" + pr.i + "-" + pr.j + "|" + g, e: pr.i, i: pr.j, g: g, v: v, route: ri, big: 1.15,
                a: o.ref ? 0.7 : 1, col: o.ref ? X.REF : md === "chg" ? (c == null ? NEW : DV(c)) : o.col, tip: tip });
            });
            if (o.ref || ri < 0 || Math.max(vp, vq) < u / 2) return;
            var info = { e: pr.i, i: pr.j, g: 0, v: vy, tip: tip };
            arcs.push(md === "chg" ? { key: o.ln.id + pr.i + pr.j, route: ri, e: pr.i, i: pr.j, w: arcW(vq, u), halo: arcW(vp, u) + 2, col: c == null ? NEW : DV(c), a: 0.95, info: info }
              : { key: o.ln.id + pr.i + pr.j, route: ri, e: pr.i, i: pr.j, w: arcW(vy, u), halo: 0, col: o.col, a: 0.5, info: info });
          });
        });
        items = items.map(function (it) {
          var v = Math.max(0, it.v - (sub[it.e + "-" + it.i + "|" + it.g] || 0));
          return Object.assign({}, it, { key: it.key + "|bg", v: v, a: 0.15, col: md === "chg" ? BG : null, rest: v < it.v });
        }).filter(function (it) { return it.v > 0; }).concat(keyIt);
        var rows = md === "chg" ? [["grad", DIVC, divTicks(id), T.t("s_kchg", { p: p, q: q })], ["p", T.t("s_kw", { p: p, q: q })], ["dot", BG, T.t("s_kgrey")]]
          : [["p", T.t("s_kpre", { y: y })]].concat(L.map(function (o) { return ["line", o.col, o.name]; })).concat([["dot", BG, T.t("s_kbg")]]);
        X.setKey(rows.concat([["p", T.t("h_unit", { u: X.m(u) }), 1]]));
      }
      G.setItems(items, u, spec.ms); G.setArcs(arcs, spec.ms);
      X.flowYear = f;
      if (spec.flash) {
        if (id === "covid") G.ring(20, 25);
        else G.flash(arcs.map(function (o) { return o.route; }));
      }
    });
  };
})();
