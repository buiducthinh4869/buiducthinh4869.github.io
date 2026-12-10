/* Carbon atlas: Act IV (10 Kaya decomposition in event time, 11 price change and CO2 change, binned).
   Descriptive only. Uses C.seg, C.key, C.spread and C.title from carbon_core.js. Text in CP.TX (EN, VI); numbers from the JSON files. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    l: "CO₂", lg: "Output (GDP)", le: "Energy per unit of GDP", lc: "CO₂ per unit of energy", ky_all: "All parts",
    l_s: "CO₂", lg_s: "Output", le_s: "Energy / GDP", lc_s: "CO₂ / energy",
    ky_tax: "Tax first", ky_ets: "Trading first", ky_x: "Years since the first national instrument", ky_y: "Log change × 100 since year −1",
    ky_band: "Countries that never priced carbon, same calendar years: middle half", ky_bandm: "Countries that never priced carbon: mean",
    ky_take: "Five years after the first national instrument, CO₂ in the tax-first group had changed by {tc} log points from the year before, against {tn} in countries without a price over the same years. In the trading-first group the figures were {ec} and {en}. The two kinds of country differ in many ways, so the gap cannot be read as an effect.",
    ky_note: "Tax first: {nt} countries; trading first: {ne} countries; {nv} countries never priced carbon. Countries below {m} million tonnes of CO₂ a year are left out, as are {dr}, which have no data in the year before their first national instrument. Where a tax and a trading system came into force in the same year, the country goes with the one that first had a positive price. The number of countries with data falls at the ends of the window.",
    ky_n: "Countries with data: {n}", ky_c: "Comparison: {v} (middle half {a} to {b})",
    ds_tax: "From taxes", ds_ets: "From trading", ds_x: "5-year change in effective price, 2021 US$", ds_y: "5-year change in CO₂ vs. never-priced (log × 100)",
    ds_slope: "Slope {b} (standard error {s}) · {n} observations, {c} countries",
    ds_take: "Across country-years, one more dollar of effective price from taxes goes with a five-year change in CO₂ of {t} log points (standard error {ts}); for trading the figure is {e} ({es}). Both bands include zero.",
    ds_take2: "Across country-years, one more dollar of effective price from taxes goes with a five-year change in CO₂ of {t} log points (standard error {ts}); for trading the figure is {e} ({es}).",
    ds_note: "Countries below {m} million tonnes of CO₂ a year are left out. The comparison is the mean change in {n} countries that never priced carbon, in the same years. Bigger points hold more observations.",
    ds_bin: "{n} observations", ds_px: "Price change: US$ {v}", ds_py: "CO₂ change: {v} log points",
    ky_title: "Five years after the first instrument, CO₂ had changed by {tc} log points in tax-first countries and {ec} in trading-first ones",
    ky_tsub: "; {tn} and {en} in countries without a price over the same years",
    ds_title: "A larger rise in the effective price went with no clear difference in CO₂ change, for taxes or for trading",
    ds_title2: "Each extra dollar of effective price went with a CO₂ change of {t} log points for taxes and {e} for trading",
    ds_k1: "Bin average (carbon tax)", ds_k2: "Bin average (trading)", ds_k3: "Fitted line", ds_k4: "95% band", ds_k5: "Number: observations in the bin",
    ds_ann: "Slope {b} per US$ (±{c})", ky_k: "Hover a year to see all four parts"
  }, {
    l: "CO₂", lg: "Sản lượng (GDP)", le: "Năng lượng trên mỗi đơn vị GDP", lc: "CO₂ trên mỗi đơn vị năng lượng", ky_all: "Mọi thành phần",
    l_s: "CO₂", lg_s: "Sản lượng", le_s: "Năng lượng / GDP", lc_s: "CO₂ / năng lượng",
    ky_tax: "Thuế trước", ky_ets: "Thị trường carbon trước", ky_x: "Số năm kể từ khi có công cụ cấp quốc gia", ky_y: "Thay đổi log × 100 so với năm −1",
    ky_band: "Các nước chưa bao giờ định giá carbon, cùng năm dương lịch: nửa giữa", ky_bandm: "Các nước chưa bao giờ định giá carbon: trung bình",
    ky_take: "Năm năm sau khi có công cụ cấp quốc gia đầu tiên, CO₂ của nhóm thuế trước thay đổi {tc} điểm log so với năm liền trước, so với {tn} ở các nước không có giá trong cùng các năm. Ở nhóm thị trường carbon trước, hai con số này là {ec} và {en}. Hai nhóm nước khác nhau ở nhiều mặt, nên không thể đọc khoảng cách này là tác động.",
    ky_note: "Thuế trước: {nt} nước; thị trường carbon trước: {ne} nước; {nv} nước chưa bao giờ định giá carbon. Bỏ ra các nước phát thải dưới {m} triệu tấn CO₂ mỗi năm, và {dr}, vì không có dữ liệu ở năm liền trước năm có công cụ cấp quốc gia đầu tiên. Nếu thuế và thị trường carbon có hiệu lực cùng năm, nước đó theo công cụ có giá dương trước. Số nước có dữ liệu giảm dần ở hai đầu cửa sổ.",
    ky_n: "Số nước có dữ liệu: {n}", ky_c: "Nhóm so sánh: {v} (nửa giữa từ {a} đến {b})",
    ds_tax: "Từ thuế", ds_ets: "Từ thị trường carbon", ds_x: "Thay đổi giá hiệu dụng trong 5 năm, USD năm 2021", ds_y: "Thay đổi CO₂ trong 5 năm so với nhóm chưa định giá (log × 100)",
    ds_slope: "Độ dốc {b} (sai số chuẩn {s}) · {n} quan sát, {c} nước",
    ds_take: "Trên các cặp nước và năm, thêm một đô la giá hiệu dụng từ thuế đi cùng thay đổi CO₂ trong năm năm là {t} điểm log (sai số chuẩn {ts}); với thị trường carbon con số này là {e} ({es}). Cả hai dải tin cậy đều chứa 0.",
    ds_take2: "Trên các cặp nước và năm, thêm một đô la giá hiệu dụng từ thuế đi cùng thay đổi CO₂ trong năm năm là {t} điểm log (sai số chuẩn {ts}); với thị trường carbon con số này là {e} ({es}).",
    ds_note: "Bỏ ra các nước phát thải dưới {m} triệu tấn CO₂ mỗi năm. Nhóm so sánh là thay đổi trung bình của {n} nước chưa bao giờ định giá carbon trong cùng các năm. Điểm càng lớn càng gộp nhiều quan sát.",
    ds_bin: "{n} quan sát", ds_px: "Thay đổi giá: {v} US$", ds_py: "Thay đổi CO₂: {v} điểm log",
    ky_title: "Năm năm sau công cụ đầu tiên, CO₂ thay đổi {tc} điểm log ở các nước thuế trước và {ec} ở các nước thị trường carbon trước",
    ky_tsub: "; {tn} và {en} ở các nước không có giá trong cùng các năm",
    ds_title: "Giá hiệu dụng tăng nhiều hơn không đi cùng khác biệt rõ về thay đổi CO₂, với cả thuế lẫn thị trường carbon",
    ds_title2: "Mỗi đô la giá hiệu dụng tăng thêm đi cùng thay đổi CO₂ {t} điểm log với thuế và {e} với thị trường carbon",
    ds_k1: "Trung bình khoảng (thuế carbon)", ds_k2: "Trung bình khoảng (thị trường carbon)", ds_k3: "Đường khớp", ds_k4: "Dải 95%", ds_k5: "Con số: số quan sát trong khoảng",
    ds_ann: "Độ dốc {b} mỗi US$ (±{c})", ky_k: "Rê chuột vào một năm để xem cả bốn thành phần"
  });
  var MC = { l: C.INK, lg: "#9a968c", le: "#5a4ac4", lc: "#179a6c" }, MS = ["l", "lg", "le", "lc"];
  C.KAYA = MC;

  // ------------------------------------------------------------------ 10. Kaya in event time
  C.mount("kaya", ["kaya"], function (fig, K) {
    var plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w), T = K.T, f = C.meta.facts;
    var st = fig._st || (fig._st = { m: "all" });
    C.seg(fig.querySelector("#cp-ky-m"), [["all", C.t("ky_all")]].concat(MS.map(function (m) { return [m, C.t(m)]; })), st.m, function (m) { st.m = m; fig._draw(); });
    var groups = ["tax", "ets"].filter(function (g) { return K.groups[g]; });
    var all = [];
    groups.forEach(function (g) { var G = K.groups[g]; MS.forEach(function (m) { all = all.concat(G.mean[m]); G.ctrl[m].forEach(function (q) { if (q) all.push(q[0], q[2]); }); }); });
    var ext = d3.extent(all.filter(function (v) { return v != null; }));
    var pw = nar ? w : (w - 40) / 2, ph = nar ? 254 : 314, m = { t: 40, r: nar ? 10 : 112, b: 36, l: 40 };
    function draw() {
      plot.textContent = "";
      plot.appendChild(C.key(null, (st.m === "all" ? MS : [st.m]).map(function (k) { return { k: k === "lg" ? "dash" : "line", c: MC[k], t: C.t(k), w: k === "l" ? 2.4 : 1.6, d: "5 3" }; })
        .concat([{ k: "box", c: "#d9d5cb", o: 0.8, t: C.t("ky_band") }, { k: "dash", c: "#8a8478", d: "1 3", w: 1.6, t: C.t("ky_bandm") }, { k: "text", t: C.t("ky_k") }])));
      var wrap = C.el("div", "cp-pair2"); plot.appendChild(wrap);
      groups.forEach(function (g) {
        var G = K.groups[g], box = C.el("div"); wrap.appendChild(box);
        var ms = st.m === "all" ? MS : [st.m], bm = st.m === "all" ? "l" : st.m;
        var x = d3.scaleLinear().domain([T[0], T[T.length - 1]]).range([m.l, pw - m.r]);
        var y = d3.scaleLinear().domain(ext).nice().range([ph - m.b, m.t]);
        var svg = C.svg(box, pw, ph, C.t("ky_" + g));
        svg.append("text").attr("x", m.l).attr("y", 12).attr("class", "k").style("font-size", "13px").text(C.t("ky_" + g) + " · " + G.countries.length);
        svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(pw - m.l - m.r)).tickFormat("")).select(".domain").remove();
        svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v; }));
        svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (ph - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 5 : 10).tickSizeOuter(0));
        svg.append("text").attr("x", pw - m.r).attr("y", ph - 4).attr("text-anchor", "end").text(C.t("ky_x"));
        svg.append("text").attr("x", m.l - 34).attr("y", m.t - 10).style("font-size", "11px").text(C.t("ky_y"));
        svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t).attr("y2", ph - m.b).attr("stroke", C.MUTED).attr("stroke-dasharray", "3 3");
        svg.append("line").attr("x1", m.l).attr("x2", pw - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
        var band = G.ctrl[bm];
        svg.append("path").attr("d", d3.area().x(function (q, i) { return x(T[i]); }).y0(function (q) { return y(q[0]); }).y1(function (q) { return y(q[2]); }).defined(function (q) { return q && q[0] != null; })(band))
          .attr("fill", "#d9d5cb").attr("fill-opacity", 0.55);
        svg.append("path").attr("d", d3.line().x(function (q, i) { return x(T[i]); }).y(function (q) { return y(q[1]); }).defined(function (q) { return q && q[1] != null; })(band))
          .attr("fill", "none").attr("stroke", "#8a8478").attr("stroke-width", 1.4).attr("stroke-dasharray", "1 3").attr("stroke-linecap", "round");
        var labs = [];
        ms.forEach(function (k) {
          var p = svg.append("path").attr("d", d3.line().x(function (v, i) { return x(T[i]); }).y(function (v) { return y(v); }).defined(function (v) { return v != null; })(G.mean[k]))
            .attr("fill", "none").attr("stroke", MC[k]).attr("stroke-width", k === "l" ? 2.4 : 1.6).attr("stroke-dasharray", k === "lg" ? "5 3" : null);
          if (!C.reduced()) { var L = p.node().getTotalLength(); p.attr("stroke-dasharray", L + " " + L).attr("stroke-dashoffset", L).transition().duration(C.dur(600)).attr("stroke-dashoffset", 0)
            .on("end", function () { d3.select(this).attr("stroke-dasharray", k === "lg" ? "5 3" : null); }); }
          var last = G.mean[k].length - 1; while (last > 0 && G.mean[k][last] == null) last--;
          labs.push({ k: k, x: x(T[last]), y: y(G.mean[k][last]) });
        });
        if (st.m === "all" && !nar) {
          C.spread(labs, 13, m.t, ph - m.b);
          // labels in the right margin, each joined to the end of its line
          labs.forEach(function (l) {
            svg.append("line").attr("x1", l.x + 2).attr("x2", pw - m.r + 6).attr("y1", l.y).attr("y2", l.ly).attr("stroke", MC[l.k]).attr("stroke-width", 0.6).attr("stroke-opacity", 0.6);
            svg.append("text").attr("x", pw - m.r + 8).attr("y", l.ly + 4).attr("class", "halo").style("font-size", "11px").attr("fill", MC[l.k]).text(C.t(l.k + "_s"));
          });
        }
        // hover: one column per event year
        var cols = svg.append("g").selectAll("rect").data(T).join("rect").attr("x", function (t) { return x(t) - (x(1) - x(0)) / 2; }).attr("width", x(1) - x(0))
          .attr("y", m.t).attr("height", ph - m.t - m.b).attr("fill", "transparent").attr("tabindex", function (t) { return t % 5 === 0 ? 0 : null; })
          .attr("aria-label", function (t) { return C.t("ky_" + g) + ", t = " + t; });
        var guide = svg.append("line").attr("y1", m.t).attr("y2", ph - m.b).attr("stroke", C.INK).attr("stroke-width", 0.6).style("display", "none");
        cols.on("pointerenter.g", function (ev, t) { guide.attr("x1", x(t)).attr("x2", x(t)).style("display", null); }).on("pointerleave.g", function () { guide.style("display", "none"); });
        C.hover(cols, function (t, i) {
          i = T.indexOf(t);
          return C.card({ h: C.t("ky_" + g) + " · t = " + (t > 0 ? "+" : "") + t, rows: MS.map(function (k) { return [C.t(k) + ":", G.mean[k][i] == null ? "–" : C.slog(G.mean[k][i])]; }),
            m: [C.t("ky_n", { n: G.n[i] }), G.ctrl[bm][i] ? C.t("ky_c", { v: C.slog(G.ctrl[bm][i][1]), a: C.nf(G.ctrl[bm][i][0], 1), b: C.nf(G.ctrl[bm][i][2], 1) }) : ""] });
        });
      });
    }
    fig._draw = draw;
    draw();
    var kt = f.kaya.tax, ke = f.kaya.ets;
    var sl = function (v) { return C.spct(v, 1).replace("%", ""); };
    C.title(fig, C.t("ky_title", { tc: sl(kt.co2_5), ec: sl(ke.co2_5) }) + C.t("ky_tsub", { tn: sl(kt.ctrl_co2_5), en: sl(ke.ctrl_co2_5) }));
    C.take(fig, C.t("ky_take", { tc: C.spct(kt.co2_5, 1).replace("%", ""), tn: C.spct(kt.ctrl_co2_5, 1).replace("%", ""), ec: C.spct(ke.co2_5, 1).replace("%", ""), en: C.spct(ke.ctrl_co2_5, 1).replace("%", "") }));
    fig.querySelector("#cp-ky-note").textContent = C.t("ky_note", { nt: kt.n, ne: ke.n, nv: K.never, m: C.nf(K.min_co2, 0), dr: K.dropped_no_pre.map(C.name).join(", ") });
  });

  // ------------------------------------------------------------------ 11. price change and CO2 change, binned
  C.mount("dose", ["ecp"], function (fig, E) {
    var D = E.dose, plot = C.plot(fig), w = plot.clientWidth, nar = C.narrow(w);
    var parts = ["tax", "ets"].filter(function (p) { return D[p]; });
    var ys = [];
    parts.forEach(function (p) { D[p].bins.forEach(function (b) { ys.push(b[1]); }); D[p].fit.forEach(function (q) { ys.push(q[1] - q[2], q[1] + q[2]); }); });
    var y0 = d3.scaleLinear().domain(d3.extent(ys)).nice();
    var pw = nar ? w : (w - 40) / 2, ph = nar ? 250 : 310, m = { t: 38, r: 12, b: 38, l: 42 };
    plot.appendChild(C.key(null, [{ k: "dot", t: C.t("ds_k1"), t2: "tax" }, { k: "ring", t: C.t("ds_k2") }, { k: "line", c: C.MUTED, w: 1.8, t: C.t("ds_k3") },
      { k: "box", c: C.MUTED, o: 0.25, t: C.t("ds_k4") }, { k: "text", t: C.t("ds_k5") }]));
    var wrap = C.el("div", "cp-pair2"); plot.appendChild(wrap);
    var nmax = d3.max(parts, function (p) { return d3.max(D[p].bins, function (b) { return b[2]; }); });
    var rr = d3.scaleSqrt().domain([0, nmax]).range([0, 9]);
    parts.forEach(function (p) {
      var R = D[p], col = C.KEY[p], box = C.el("div"); wrap.appendChild(box);
      var xs = R.bins.map(function (b) { return b[0]; }).concat(R.fit.map(function (q) { return q[0]; }));
      var x = d3.scaleLinear().domain(d3.extent(xs.concat([0]))).nice().range([m.l, pw - m.r]), y = y0.copy().range([ph - m.b, m.t]);
      var svg = C.svg(box, pw, ph, C.t("ds_" + p));
      svg.append("text").attr("x", m.l).attr("y", 12).attr("class", "k").style("font-size", "13px").text(C.t("ds_" + p));
      svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickSize(-(pw - m.l - m.r)).tickFormat("")).select(".domain").remove();
      svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(5).tickFormat(function (v) { return v; }));
      svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (ph - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 6).tickSizeOuter(0));
      svg.append("text").attr("x", pw - m.r).attr("y", ph - 4).attr("text-anchor", "end").text(C.t("ds_x"));
      if (y.domain()[0] < 0 && y.domain()[1] > 0) svg.append("line").attr("x1", m.l).attr("x2", pw - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
      svg.append("text").attr("x", nar ? 0 : m.l).attr("y", m.t - 8).style("font-size", nar ? "10.5px" : "11px").text(C.t("ds_y"));
      svg.append("path").attr("d", d3.area().x(function (q) { return x(q[0]); }).y0(function (q) { return y(q[1] - q[2]); }).y1(function (q) { return y(q[1] + q[2]); })(R.fit))
        .attr("fill", col).attr("fill-opacity", 0.14);
      svg.append("path").attr("d", d3.line().x(function (q) { return x(q[0]); }).y(function (q) { return y(q[1]); })(R.fit)).attr("fill", "none").attr("stroke", col).attr("stroke-width", 1.8);
      var dots = svg.append("g").selectAll("circle").data(R.bins).join("circle").attr("cx", function (b) { return x(b[0]); }).attr("cy", function (b) { return y(b[1]); })
        .attr("r", function (b) { return Math.max(3, rr(b[2])); }).attr("tabindex", 0).attr("aria-label", function (b) { return C.t("ds_bin", { n: b[2] }); });
      dots.each(function (b) { C.mark(d3.select(this), p, Math.max(3, rr(b[2]))); });
      // observations per bin, above each point
      svg.append("g").selectAll("text").data(R.bins).join("text").attr("x", function (b) { return x(b[0]); }).attr("y", function (b) { return y(b[1]) - Math.max(3, rr(b[2])) - 3; })
        .attr("text-anchor", "middle").attr("class", "halo").style("font-size", "10px").text(function (b) { return C.nf(b[2], 0); });
      // slope on the chart, at the end of the fitted line
      var fe = R.fit[R.fit.length - 1];
      svg.append("text").attr("x", x(fe[0]) - 2).attr("y", y(fe[1] + fe[2]) - 6).attr("text-anchor", "end").attr("class", "k halo").style("font-size", "11px").style("font-weight", 500)
        .text(C.t("ds_ann", { b: C.nf(R.slope, 2), c: C.nf(1.96 * R.se, 2) }));
      dots.on("pointerenter.dim", function (ev, b) { dots.attr("opacity", function (q) { return q === b ? 1 : 0.35; }); }).on("pointerleave.dim", function () { dots.attr("opacity", 1); });
      C.hover(dots, function (b) { return C.card({ h: C.t("ds_" + p), sw: col, rows: [["", C.t("ds_px", { v: C.nf(b[0], 1) })], ["", C.t("ds_py", { v: C.nf(b[1], 1) })]], m: [C.t("ds_bin", { n: b[2] })] }); });
      box.appendChild(C.el("p", "cp-src", C.t("ds_slope", { b: C.nf(R.slope, 3), s: C.nf(R.se, 3), n: R.n, c: R.countries })));
    });
    if (!D.tax || !D.ets) return;
    var zero = parts.every(function (p) { return Math.abs(D[p].slope) < 1.96 * D[p].se; });
    C.title(fig, zero ? C.t("ds_title") : C.t("ds_title2", { t: C.nf(D.tax.slope, 2), e: C.nf(D.ets.slope, 2) }));
    C.take(fig, C.t(zero ? "ds_take" : "ds_take2", { t: C.nf(D.tax.slope, 2), ts: C.nf(D.tax.se, 2), e: C.nf(D.ets.slope, 2), es: C.nf(D.ets.se, 2) }));
    fig.querySelector("#cp-ds-note").textContent = C.t("ds_note", { m: C.nf(D.min_co2, 0), n: D.n_never });
  });
})();
