/* Trade atlas, act IV: 7 US imports by source, index 2017 = 100, products on the Section 301 lists and products
   left off (two panels, one scale); 8 change in share of US imports 2017 to latest year (dumbbell).
   Descriptive only: titles state what the lines show. Text in TA.add (EN, VI). */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    i_title: "By {y}, US imports from China of listed products stood at {a} (2017 = 100); from Vietnam at {b}",
    i_take: "Products left off the lists: China {a}, Vietnam {b}, all sources {c} (2017 = 100, {y}).",
    i_tr: "Products on the tariff lists", i_un: "Products left off the lists", i_all: "All sources", i_rest: "All other sources",
    i_idx: "Index (2017 = 100):", i_val: "Imports:", i_wave: "Tariff lists",
    d_title: "{c} gained the most US market share in listed products: {v} percentage points from 2017 to {y}",
    d_take: "China's share of US imports of listed products moved by {a} points; of products left off, by {b} points.",
    d_tr: "Listed products", d_un: "Products left off", d_axis: "Change in share of US imports, percentage points, 2017 to {y}",
    d_17: "Share in 2017:", d_24: "Share in {y}:", d_ch: "Change:"
  }, {
    i_title: "Đến năm {y}, nhập khẩu của Mỹ từ Trung Quốc ở các sản phẩm trong danh sách đạt {a} (2017 = 100); từ Việt Nam đạt {b}",
    i_take: "Sản phẩm không bị đánh thuế: Trung Quốc {a}, Việt Nam {b}, mọi nguồn {c} (2017 = 100, năm {y}).",
    i_tr: "Sản phẩm trong danh sách thuế", i_un: "Sản phẩm không bị đánh thuế", i_all: "Mọi nguồn", i_rest: "Các nguồn khác",
    i_idx: "Chỉ số (2017 = 100):", i_val: "Nhập khẩu:", i_wave: "Danh sách thuế",
    d_title: "{c} tăng thị phần tại Mỹ nhiều nhất ở các sản phẩm trong danh sách: {v} điểm phần trăm từ 2017 đến {y}",
    d_take: "Thị phần của Trung Quốc trong nhập khẩu của Mỹ thay đổi {a} điểm ở các sản phẩm trong danh sách và {b} điểm ở các sản phẩm không bị đánh thuế.",
    d_tr: "Sản phẩm trong danh sách", d_un: "Sản phẩm không bị đánh thuế", d_axis: "Thay đổi thị phần nhập khẩu của Mỹ, điểm phần trăm, 2017 đến {y}",
    d_17: "Thị phần năm 2017:", d_24: "Thị phần năm {y}:", d_ch: "Thay đổi:"
  });
  var SHOW = ["CHN", "VNM", "MEX", "TWN", "KOR", "IND"], GREY = "#b9b5aa";
  function col(c) { return c === "all" ? T.MUTED : T.ccol(c); }   // country identity colours (trade_core.js)
  function nm(c) { return c === "all" ? T.t("i_all") : c === "rest" ? T.t("i_rest") : T.cname(c); }
  function axisStyle(g) { g.selectAll("path").attr("stroke", T.RULE); g.selectAll("line").attr("stroke", T.RULE); g.selectAll("text").attr("fill", T.MUTED).attr("font-size", 11); }

  // ------------------------------------------------------------------ 7. index lines, two panels
  T.mount("imports", ["shock"], function (fig, S) {
    var Y = S.years, L = Y.length - 1, plot = T.plot(fig), W = plot.clientWidth, two = W >= 700, pw = two ? Math.floor((W - 20) / 2) : W, H = 300;
    var tr = S.series.treated, un = S.series.untreated;
    T.title(fig, T.t("i_title", { y: Y[L], a: T.nf(tr.CHN.idx[L], 0), b: T.nf(tr.VNM.idx[L], 0) }));
    T.take(fig, T.t("i_take", { a: T.nf(un.CHN.idx[L], 0), b: T.nf(un.VNM.idx[L], 0), c: T.nf(un.all.idx[L], 0), y: Y[L] }));
    if (T.onYear) T.onYear(fig, function () { fig._redraw(); });
    var yc = T.year ? T.year() : Y[L], show = SHOW.slice();
    T.st.cs.forEach(function (c) { if (tr[c] && show.indexOf(c) < 0) show.push(c); });   // chosen countries with a series
    var keys = show.concat(["all"]), vals = [], lit = T.lit(show);
    [tr, un].forEach(function (g) { keys.forEach(function (k) { g[k].idx.forEach(function (v) { if (v != null) vals.push(v); }); }); });
    var yS = d3.scaleLog().domain([Math.min(40, d3.min(vals)), Math.max(200, d3.max(vals))]).nice();
    [["treated", T.t("i_tr")], ["untreated", T.t("i_un")]].forEach(function (P, pi) {
      var box = T.el("div", "ta-panel"); box.style.display = two ? "inline-block" : "block"; box.style.width = pw + "px"; if (two && pi) box.style.marginLeft = "20px";
      plot.appendChild(box); box.appendChild(T.el("p", "ta-ptitle", P[1]));
      var g = S.series[P[0]], m = { l: 40, r: 116, t: 10, b: 24 };
      var svg = T.svg(box, pw, H, P[1]), x = d3.scaleLinear().domain([Y[0], Y[L]]).range([m.l, pw - m.r]);
      yS.range([H - m.b, m.t]);
      svg.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(yS).tickValues([25, 50, 100, 200, 400, 800].filter(function (v) { return v >= yS.domain()[0] && v <= yS.domain()[1]; })).tickFormat(function (v) { return T.nf(v, 0); }).tickSize(-(pw - m.l - m.r))).call(axisStyle).call(function (q) { q.select(".domain").remove(); });
      svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues(pw < 480 ? [2012, 2016, 2020, 2024] : d3.range(Y[0], Y[L] + 1, 2)).tickFormat(String).tickSize(3)).call(axisStyle);
      svg.append("line").attr("x1", m.l).attr("x2", pw - m.r).attr("y1", yS(100)).attr("y2", yS(100)).attr("stroke", T.MUTED).attr("stroke-width", 1);
      // tariff waves: lists 1-3 in 2018, list 4A in 2019 (annual data: a band over each year)
      [[2018, "1–3", -1], [2019, "4A", 1]].forEach(function (w) {
        svg.append("line").attr("x1", x(w[0])).attr("x2", x(w[0])).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.MUTED).attr("stroke-dasharray", "2 3");
        svg.append("text").attr("x", x(w[0]) + 3 * w[2]).attr("text-anchor", w[2] < 0 ? "end" : "start").attr("y", m.t + 10).attr("font-size", 10).attr("fill", T.MUTED).text(w[1]);
      });
      var labs = [];
      if (yc >= Y[0] && yc <= Y[L]) svg.append("line").attr("x1", x(yc)).attr("x2", x(yc)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("stroke-opacity", 0.45).attr("stroke-width", 1.5);
      keys.slice().reverse().forEach(function (k) {
        var pts = Y.map(function (y, j) { return { y: y, v: g[k].idx[j] }; });
        var on = k === "all" || lit(k);
        svg.append("path").datum(pts).attr("fill", "none").attr("stroke", col(k)).attr("stroke-width", k === "all" ? 1.5 : on ? 2.75 : 1.25)
          .attr("opacity", on ? 1 : 0.22).attr("stroke-dasharray", k === "all" ? "5 3" : null)
          .attr("d", d3.line().defined(function (d) { return d.v > 0; }).x(function (d) { return x(d.y); }).y(function (d) { return yS(d.v); }));
        labs.push({ k: k, y: yS(g[k].idx[L]) });
      });
      T.spread(labs, 13, m.t, H - m.b);
      svg.append("g").selectAll("text").data(labs).join("text").attr("x", pw - m.r + 6).attr("y", function (d) { return d.ly + 4; }).attr("font-size", 11)
        .attr("fill", function (d) { return d.k === "all" ? T.MUTED : lit(d.k) ? T.ink(col(d.k)) : T.MUTED; }).attr("font-weight", function (d) { return d.k !== "all" && lit(d.k) ? 500 : 400; })
        .attr("opacity", function (d) { return d.k === "all" || lit(d.k) ? 1 : 0.6; }).style("cursor", "pointer").on("click", function (ev, d) { T.toggleFocus(d.k); })
        .text(function (d) { return nm(d.k) + " " + T.nf(g[d.k].idx[L], 0); });
      // hover: a band per year, the card lists every source
      var hl = svg.append("line").attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("visibility", "hidden");
      svg.append("g").selectAll("rect").data(Y).join("rect").attr("x", function (y) { return x(y) - (x(Y[1]) - x(Y[0])) / 2; }).attr("width", x(Y[1]) - x(Y[0]))
        .attr("y", m.t).attr("height", H - m.t - m.b).attr("fill", "transparent")
        .on("pointerenter pointermove", function (ev, y) {
          var j = Y.indexOf(y); hl.attr("x1", x(y)).attr("x2", x(y)).attr("visibility", "visible");
          T.tip.show(ev, T.card({ h: P[1] + " · " + y, rows: keys.map(function (k) { return [nm(k) + ":", T.nf(g[k].idx[j], 0) + " · " + T.usd(g[k].v[j])]; }), m: [T.t("i_idx")] }));
        }).on("pointerleave", function () { hl.attr("visibility", "hidden"); T.tip.hide(); })
        .on("click", function (ev, y) {   // the nearest line under the pointer goes in or out of focus
          var j = Y.indexOf(y), py = d3.pointer(ev)[1], best = null, bd = 14;
          show.forEach(function (k) { var v = g[k].idx[j]; if (v > 0 && Math.abs(yS(v) - py) < bd) { bd = Math.abs(yS(v) - py); best = k; } });
          if (best) T.toggleFocus(best);
        });
    });
    T.key(plot, keys.map(function (k) { return { k: k === "all" ? "dash" : "line", c: col(k), t: nm(k) }; }).concat([{ k: "dash", c: T.MUTED, w: 1, t: T.t("i_wave") }, { k: "text", t: T.t("focus_h") }]));
  });

  // ------------------------------------------------------------------ 8. dumbbell: change in share of US imports
  T.mount("dumbbell", ["shock"], function (fig, S) {
    var Y = S.years, yl = Y[Y.length - 1], plot = T.plot(fig), W = plot.clientWidth, nar = T.narrow(W);
    var rows = S.share_change.rows.map(function (r) { return { c: r[0], t17: r[1], t24: r[2], u17: r[3], u24: r[4], dt: r[2] - r[1], du: r[4] - r[3] }; });
    var top = rows.slice().sort(function (a, b) { return b.dt - a.dt; }).slice(0, nar ? 12 : 20);
    ["CHN"].concat(T.st.cs).forEach(function (c) { var r = rows.filter(function (q) { return q.c === c; })[0]; if (r && top.indexOf(r) < 0) top.push(r); });
    top.sort(function (a, b) { return b.dt - a.dt; });
    var chn = rows.filter(function (q) { return q.c === "CHN"; })[0];
    T.title(fig, T.t("d_title", { c: T.cname(top[0].c), v: T.pp(top[0].dt, 1), y: yl }));
    if (chn) T.take(fig, T.t("d_take", { a: T.pp(chn.dt, 1), b: T.pp(chn.du, 1) }));
    var m = { l: nar ? 104 : 130, r: 16, t: 8, b: 26 }, rh = 22, H = m.t + rh * top.length + m.b, lit = T.lit(top.map(function (d) { return d.c; }));
    var ext = d3.extent([].concat(top.map(function (d) { return d.dt; }), top.map(function (d) { return d.du; }), [0]));
    var x = d3.scaleLinear().domain(ext).nice().range([m.l, W - m.r]), svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
    svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 7).tickFormat(function (v) { return (v > 0 ? "+" : "") + T.nf(v * 100, 0); }).tickSize(-(H - m.t - m.b))).call(axisStyle).call(function (q) { q.select(".domain").remove(); });
    svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.MUTED);
    plot.appendChild(T.el("p", "cp-note ta-axt", T.t("d_axis", { y: yl })));
    var g = svg.append("g").selectAll("g").data(top).join("g").attr("transform", function (d, i) { return "translate(0," + (m.t + i * rh + rh / 2) + ")"; }).attr("tabindex", 0)
      .attr("opacity", function (d) { return lit(d.c) ? 1 : 0.35; }).style("cursor", "pointer").on("click", function (ev, d) { T.toggleFocus(d.c); });
    g.append("text").attr("x", m.l - 8).attr("y", 4).attr("text-anchor", "end").attr("font-size", 11.5).attr("fill", function (d) { return lit(d.c) ? T.ink(T.ccol(d.c)) : T.INK; }).attr("font-weight", function (d) { return lit(d.c) ? 600 : 400; }).text(function (d) { return T.cname(d.c); });
    g.append("line").attr("x1", function (d) { return x(Math.min(d.dt, d.du)); }).attr("x2", function (d) { return x(Math.max(d.dt, d.du)); }).attr("stroke", T.RULE).attr("stroke-width", 2.5);
    g.append("circle").attr("cx", function (d) { return x(d.du); }).attr("r", 5).attr("fill", T.UNTREAT).attr("stroke", T.PAPER).attr("stroke-width", 2);
    g.append("circle").attr("cx", function (d) { return x(d.dt); }).attr("r", 5).attr("fill", T.TREAT).attr("stroke", T.PAPER).attr("stroke-width", 2);
    g.append("rect").attr("x", 0).attr("y", -rh / 2).attr("width", W).attr("height", rh).attr("fill", "transparent");
    T.hover(g, function (d) {
      return T.card({ h: T.cname(d.c), rows: [[T.t("d_tr") + " · " + T.t("d_17"), T.pct(d.t17, 2)], [T.t("d_24", { y: yl }), T.pct(d.t24, 2)], [T.t("d_ch"), T.pp(d.dt, 2)],
        [T.t("d_un") + " · " + T.t("d_17"), T.pct(d.u17, 2)], [T.t("d_24", { y: yl }), T.pct(d.u24, 2)], [T.t("d_ch"), T.pp(d.du, 2)]] });
    });
    T.key(plot, [{ k: "dot", c: T.TREAT, t: T.t("d_tr") }, { k: "dot", c: T.UNTREAT, t: T.t("d_un") }, { k: "text", t: T.t("focus_h") }]);
  });
})();
