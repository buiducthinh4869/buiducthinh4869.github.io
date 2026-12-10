/* Trade atlas 1.1, section 11 in Imports mode (TA.toolImp, called by trade_tool.js, which draws the name block,
   the industry areas and the mix from ci/<iso3>.json with the same code as for exports): headline numbers (imports,
   rank by imports, suppliers with 1% or more, trade balance), the ten largest imports with their main supplier,
   the imports most dependent on one supplier (one supplier country sells at least half), and the main suppliers
   (country bars in TA.ccol; a click brings a country forward, TA.toggleFocus). In both modes: exports and imports
   2012-2024 with the balance shaded (surplus / deficit). Products in TA.CH and TA.ink, as in the export panels.
   Text in TA.add (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    u_area_i: "What {c} imports, {y0} to {y1}, by industry", u_area_s_i: "Stacked areas: import value of each industry group (current US$).",
    u_mix_i: "Import mix of {c}, {y}", u_mix_c_i: "imports", u_sh_c_i: "Share of the country's imports:",
    ui_m: "Imports", ui_r: "Rank by imports", ui_ns: "Suppliers with 1% or more", ui_ns_s: "of the country's imports", ui_bal: "Trade balance",
    ui_sur: "surplus", ui_def: "deficit", ui_top: "{c}: ten largest imports, {y}", ui_top_s: "Bar = value; label = the largest supplier and its share of these purchases. Click a bar to see the product on the map.",
    ui_from: "mainly from {c} ({p})", ui_dep: "{c}: largest imports that rest on one supplier, {y}",
    ui_dep_s: "Products bought for US$ {v} m or more in which one supplier country sold at least half ({n} products). Bar = that supplier's share; the dashed line marks one half.",
    ui_dep0: "In {y}, no product bought by {c} for US$ {v} m or more came at least half from one supplier.",
    ui_sup: "{c}: main suppliers, {y}", ui_sup_s: "Bar = value bought from each country; label = share of the country's imports.",
    ub_t: "{c}: exports and imports, {y0} to {y1}", ub_s: "Two lines; the band between them is the trade balance: surplus where exports are above imports, deficit where they are below.",
    ub_x: "Exports", ub_m: "Imports", ub_sur: "Surplus", ub_def: "Deficit"
  }, {
    u_area_i: "{c} nhập khẩu gì, {y0} đến {y1}, theo ngành", u_area_s_i: "Các vùng chồng lên nhau: giá trị nhập khẩu của từng nhóm ngành (US$ hiện hành).",
    u_mix_i: "Cơ cấu nhập khẩu của {c}, năm {y}", u_mix_c_i: "nhập khẩu", u_sh_c_i: "Tỷ trọng trong nhập khẩu của nước:",
    ui_m: "Nhập khẩu", ui_r: "Hạng theo nhập khẩu", ui_ns: "Số nhà cung cấp từ 1% trở lên", ui_ns_s: "nhập khẩu của nước này", ui_bal: "Cán cân thương mại",
    ui_sur: "thặng dư", ui_def: "thâm hụt", ui_top: "{c}: mười mặt hàng nhập khẩu lớn nhất, năm {y}", ui_top_s: "Thanh = giá trị; nhãn = nhà cung cấp lớn nhất và tỷ trọng của nước đó trong lượng mua này. Bấm vào một thanh để xem sản phẩm trên bản đồ.",
    ui_from: "chủ yếu từ {c} ({p})", ui_dep: "{c}: các mặt hàng nhập khẩu lớn phụ thuộc một nhà cung cấp, năm {y}",
    ui_dep_s: "Sản phẩm mua từ {v} triệu US$ trở lên mà một nước cung cấp bán từ một nửa trở lên ({n} sản phẩm). Thanh = tỷ trọng của nước cung cấp đó; đường nét đứt là mốc một nửa.",
    ui_dep0: "Năm {y}, không sản phẩm nào {c} mua từ {v} triệu US$ trở lên có từ một nửa đến từ một nhà cung cấp.",
    ui_sup: "{c}: các nhà cung cấp chính, năm {y}", ui_sup_s: "Thanh = giá trị mua từ mỗi nước; nhãn = tỷ trọng trong nhập khẩu của nước này.",
    ub_t: "{c}: xuất khẩu và nhập khẩu, {y0} đến {y1}", ub_s: "Hai đường; dải giữa hai đường là cán cân thương mại: thặng dư khi xuất khẩu cao hơn nhập khẩu, thâm hụt khi thấp hơn.",
    ub_x: "Xuất khẩu", ub_m: "Nhập khẩu", ub_sur: "Thặng dư", ub_def: "Thâm hụt"
  });
  var CX = "#2a6fc0", CM = "#d9632e";   // exports, imports (the validated pair of the Section 301 figures)
  function bn(v) { return T.usd(v); }
  function sgn(v) { return v == null ? "–" : (v < 0 ? "−" : "+") + T.usd(Math.abs(v)); }
  function axisStyle(g) { g.selectAll("path").attr("stroke", T.RULE); g.selectAll("line").attr("stroke", T.RULE); g.selectAll("text").attr("fill", T.MUTED).attr("font-size", 11); }
  T.toolImp = {
    heads: function (iso, y, j, cf) {
      var M = T.C.M[iso] || [], X = T.C.X[iso] || [], i0 = M.findIndex(function (v) { return v != null; });
      var rk = Object.keys(T.C.M).filter(function (c) { return T.C.M[c][j] != null; }).sort(function (a, b) { return T.C.M[b][j] - T.C.M[a][j]; });
      var sup = (cf.sup || {})[String(y)] || [], n1 = sup.filter(function (q) { return q[2] >= 0.01; }).length;
      var bal = X[j] != null && M[j] != null ? X[j] - M[j] : null;
      return [[T.t("ui_m") + " " + y, M[j] == null ? "–" : bn(M[j]), M[j] != null && i0 >= 0 && i0 < j ? T.t("u_xch", { p: T.pp(M[j] / M[i0] - 1, 0) + "%", y0: T.Y[i0] }) : ""],
        [T.t("ui_r"), M[j] == null ? "–" : String(rk.indexOf(iso) + 1), T.t("u_of", { n: rk.length })],
        [T.t("ui_ns"), sup.length ? (n1 >= 15 ? "15+" : String(n1)) : "–", T.t("ui_ns_s")],
        [T.t("ui_bal") + " " + y, sgn(bal), bal == null ? "" : T.t(bal >= 0 ? "ui_sur" : "ui_def")]];
    },
    rest: function (c) {
      var y = c.y, cn = c.cn, iso = c.iso, v = T.nf((c.cf.thr || 1e4) / 1000, 0);
      function card(r) { return T.impCard(iso, r.k, y, r, T.CH(r.k)); }
      var pt = c.panel("", T.t("ui_top", { c: cn, y: y }), T.t("ui_top_s"));
      c.hbars(pt, c.rows.slice(0, 10), function (r) { return r.x; }, function (r) { return bn(r.x); },
        function (r) { return r.sup ? T.t("ui_from", { c: T.cname(r.sup), p: T.pct(r.dep, 0) }) : ""; }, null, card, 170);
      var dd = c.rows.filter(function (r) { return r.dep >= 0.5; });
      var pd = c.panel("", T.t("ui_dep", { c: cn, y: y }), dd.length ? T.t("ui_dep_s", { v: v, n: dd.length }) : null);
      if (!dd.length) c.none(pd, T.t("ui_dep0", { c: cn, y: y, v: v }));
      else c.hbars(pd, dd.slice(0, 10), function (r) { return r.dep; }, function (r) { return T.pct(r.dep, 0) + " " + T.cname(r.sup); },
        function (r) { return bn(r.x); }, [0, 1], card, 150);
      // main suppliers: country bars in identity colours, faded unless in focus
      var sup = ((c.cf.sup || {})[String(y)] || []).map(function (q) { return { i: q[0], v: q[1], s: q[2] }; });
      var ps = c.panel("ta-wide", T.t("ui_sup", { c: cn, y: y }), T.t("ui_sup_s"));
      if (!sup.length) { c.none(ps); return; }
      var W = Math.max(280, ps.clientWidth || 600), nar = T.narrow(W), lw = nar ? 104 : 150, rh = 22, H = sup.length * rh + 4;
      var xs = d3.scaleLinear().domain([0, d3.max(sup, function (d) { return d.v; })]).range([lw + 8, W - (nar ? 112 : 150)]);
      var lit = T.lit(sup.map(function (d) { return d.i; }));
      var sv = T.svg(ps, W, H, ps.querySelector("h3").textContent);
      var g = sv.append("g").selectAll("g").data(sup).join("g").attr("transform", function (d, n) { return "translate(0," + (n * rh + 2) + ")"; })
        .style("cursor", "pointer").attr("opacity", function (d) { return lit(d.i) ? 1 : 0.35; }).on("click", function (ev, d) { T.toggleFocus(d.i); });
      g.append("text").attr("x", lw).attr("y", 9).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 11.5)
        .attr("font-weight", function (d) { return T.inFocus(d.i) ? 600 : 400; }).attr("fill", function (d) { return T.ink(T.ccol(d.i)); })
        .text(function (d) { var t = T.cname(d.i), n = Math.floor(lw / 6.2); return t.length > n ? t.slice(0, n - 1) + "…" : t; });
      g.append("rect").attr("x", xs.range()[0]).attr("y", 2).attr("height", 14).attr("rx", 2).attr("tabindex", 0)
        .attr("width", function (d) { return Math.max(2, xs(d.v) - xs.range()[0]); }).attr("fill", function (d) { return T.ccol(d.i); });
      g.append("text").attr("x", function (d) { return xs(d.v) + 5; }).attr("y", 9).attr("dy", "0.35em").attr("font-size", 11).attr("fill", T.INK)
        .text(function (d) { return bn(d.v) + " · " + T.pct(d.s, 1); });
      T.hover(g, function (d) { return T.card({ h: T.cname(d.i) + " → " + cn + " · " + y, sw: T.ccol(d.i), rows: [[T.t("value"), bn(d.v)], [T.t("u_sh_c_i"), T.pct(d.s, 1)]] }); });
      T.key(ps, [{ k: "text", t: T.t("focus_h") }]);
    },
    bal: function (panel, iso, cn, ysel) {
      var X = T.C.X[iso] || [], M = (T.C.M || {})[iso] || [];
      var d = T.Y.map(function (y, n) { return { y: y, x: X[n], m: M[n] }; }).filter(function (q) { return q.x != null && q.m != null; });
      var p = panel("ta-wide", T.t("ub_t", { c: cn, y0: d.length ? d[0].y : "", y1: d.length ? d[d.length - 1].y : "" }), T.t("ub_s"));
      if (d.length < 2) { p.appendChild(T.el("p", "cp-note", T.t("u_none"))); return; }
      var W = Math.max(280, p.clientWidth || 600), nar = T.narrow(W), H = nar ? 200 : 240, m = { l: 64, r: nar ? 64 : 76, t: 10, b: 24 };
      var xs = d3.scaleLinear().domain(d3.extent(d, function (q) { return q.y; })).range([m.l, W - m.r]);
      var ys = d3.scaleLinear().domain([0, d3.max(d, function (q) { return Math.max(q.x, q.m); })]).nice().range([H - m.b, m.t]);
      var sv = T.svg(p, W, H, p.querySelector("h3").textContent);
      sv.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(xs).ticks(nar ? 4 : 7).tickFormat(d3.format("d")).tickSizeOuter(0)).call(axisStyle);
      sv.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(ys).ticks(4).tickFormat(function (v) { return v ? bn(v).replace("US$ ", "") : "0"; }).tickSizeOuter(0)).call(axisStyle).call(function (g) { g.select(".domain").remove(); });
      // the band between the lines, split where they cross, tinted by sign
      var pts = [];
      d.forEach(function (q, n) {
        if (n) { var a = d[n - 1], da = a.x - a.m, db = q.x - q.m; if (da * db < 0) { var t = da / (da - db); pts.push({ y: a.y + t, x: a.x + t * (q.x - a.x), m: a.m + t * (q.m - a.m) }); } }
        pts.push(q);
      });
      var runs = [], cur = null;
      pts.forEach(function (q, n) {
        var sg = q.x - q.m > 0 ? 1 : q.x - q.m < 0 ? -1 : 0;
        if (!cur || (sg && cur.s && sg !== cur.s)) { cur = { s: sg, p: cur ? [cur.p[cur.p.length - 1]] : [] }; runs.push(cur); }
        if (!cur.s) cur.s = sg;
        cur.p.push(q);
      });
      var ar = d3.area().x(function (q) { return xs(q.y); }).y0(function (q) { return ys(q.m); }).y1(function (q) { return ys(q.x); });
      sv.append("g").selectAll("path").data(runs.filter(function (r) { return r.p.length > 1; })).join("path").attr("d", function (r) { return ar(r.p); })
        .attr("fill", function (r) { return T.light(r.s >= 0 ? CX : CM, 0.7); });
      var ln = d3.line().x(function (q) { return xs(q.y); });
      sv.append("path").attr("d", ln.y(function (q) { return ys(q.x); })(d)).attr("fill", "none").attr("stroke", CX).attr("stroke-width", 2);
      sv.append("path").attr("d", ln.y(function (q) { return ys(q.m); })(d)).attr("fill", "none").attr("stroke", CM).attr("stroke-width", 2);
      var e = d[d.length - 1], la = ys(e.x), lb = ys(e.m);
      if (Math.abs(la - lb) < 14) { var mid = (la + lb) / 2, s = la <= lb ? -1 : 1; la = mid + s * 7; lb = mid - s * 7; }
      sv.append("text").attr("x", xs(e.y) + 6).attr("y", la).attr("dy", "0.35em").attr("font-size", 11).attr("fill", T.INK).text(T.t("ub_x"));
      sv.append("text").attr("x", xs(e.y) + 6).attr("y", lb).attr("dy", "0.35em").attr("font-size", 11).attr("fill", T.INK).text(T.t("ub_m"));
      if (ysel && d.some(function (q) { return q.y === ysel; })) sv.append("line").attr("x1", xs(ysel)).attr("x2", xs(ysel)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("stroke-dasharray", "4 3").attr("stroke-width", 1.2);
      var vl = sv.append("line").attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("opacity", 0);
      sv.append("rect").attr("x", m.l).attr("y", m.t).attr("width", W - m.l - m.r).attr("height", H - m.t - m.b).attr("fill", "transparent")
        .on("pointermove", function (ev) {
          var yy = Math.round(xs.invert(d3.pointer(ev)[0])), q = d.filter(function (z) { return z.y === yy; })[0]; if (!q) return;
          vl.attr("x1", xs(yy)).attr("x2", xs(yy)).attr("opacity", 0.5);
          T.tip.show(ev, T.card({ h: cn + " · " + yy, rows: [[T.t("ub_x"), bn(q.x)], [T.t("ub_m"), bn(q.m)], [T.t("ui_bal"), sgn(q.x - q.m)]] }));
        }).on("pointerleave", function () { vl.attr("opacity", 0); T.tip.hide(); });
      T.key(p, [{ k: "line", c: CX, t: T.t("ub_x") }, { k: "line", c: CM, t: T.t("ub_m") }, { k: "box", c: T.light(CX, 0.7), t: T.t("ub_sur") }, { k: "box", c: T.light(CM, 0.7), t: T.t("ub_def") }]);
    }
  };
})();
