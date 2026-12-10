/* Trade atlas, act V and the lookup: 9 RCA against SPP percentile (sampled grey cloud plus the chosen country),
   10 the three SPP components of one position (bars), 11 one country up close (summary, largest exports, strongest
   positions, chokepoint products, US market share). Missing values read "no data"; nothing is filled in.
   Text in TA.add (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    s_title: "In {y}, {a} of {c}'s products had RCA below 1 but an SPP percentile above 50; {b} had RCA of 1 or more and a percentile below 50",
    s_take: "Across all positions of {y}, the rank correlation between RCA and SPP was {r}.", s_cloud: "Positions of all countries (sample)", s_mine: "{c}",
    s_x: "RCA (log scale)", s_y: "SPP percentile", s_q1: "Low RCA, strong position", s_q2: "High RCA, weak position",
    p_title: "{c} in {k}, {y}: SPP percentile {p}", p_title0: "{c} in {k}, {y}: no SPP (fewer than two parts)", p_spp: "SPP (average)", p_none: "no data",
    p_take: "Strongest part: {a}; weakest: {b}.", p_two: "This exporter is not in the OECD tables, so embeddedness is missing and the SPP rests on two parts.",
    u_sum: "Summary, {y}", u_x: "Exports", u_xr: "Rank by exports", u_f: "Fitness rank", u_n: "Products with RCA of 1 or more", u_top: "Largest exports, {y}",
    u_pos: "Strongest positions, {y} (SPP percentile)", u_ch: "Chokepoint products held, {y} (share of world exports)", u_us: "Share of US imports, 2017 to {y}",
    u_none: "None.", u_not: "Not ranked (exports below US$ 1 billion).", u_trend: "Exports, {y0} to {y1}", u_reex: "Part of this country's exports are re-exports of goods made elsewhere.",
    u_d: "Change (points)", u_wx: "World exports", u_prod: "Product", u_val: "Value", u_sh: "World share", u_pc: "SPP", u_go: "Show on the map"
  }, {
    s_title: "Năm {y}, {a} sản phẩm của {c} có RCA dưới 1 nhưng phân vị SPP trên 50; {b} sản phẩm có RCA từ 1 trở lên nhưng phân vị dưới 50",
    s_take: "Trên mọi vị thế năm {y}, tương quan thứ hạng giữa RCA và SPP là {r}.", s_cloud: "Vị thế của mọi nước (mẫu)", s_mine: "{c}",
    s_x: "RCA (thang logarit)", s_y: "Phân vị SPP", s_q1: "RCA thấp, vị thế mạnh", s_q2: "RCA cao, vị thế yếu",
    p_title: "{c} ở {k}, năm {y}: phân vị SPP {p}", p_title0: "{c} ở {k}, năm {y}: không có SPP (ít hơn hai thành phần)", p_spp: "SPP (trung bình)", p_none: "không có dữ liệu",
    p_take: "Thành phần mạnh nhất: {a}; yếu nhất: {b}.", p_two: "Nước xuất khẩu này không có trong bảng OECD, nên thành phần gắn kết chuỗi giá trị để trống và SPP dựa trên hai thành phần.",
    u_sum: "Tóm tắt, năm {y}", u_x: "Xuất khẩu", u_xr: "Hạng theo xuất khẩu", u_f: "Hạng Fitness", u_n: "Số sản phẩm có RCA từ 1 trở lên", u_top: "Mặt hàng xuất khẩu lớn nhất, năm {y}",
    u_pos: "Các vị thế mạnh nhất, năm {y} (phân vị SPP)", u_ch: "Sản phẩm điểm nghẽn nắm giữ, năm {y} (thị phần thế giới)", u_us: "Thị phần nhập khẩu của Mỹ, 2017 đến {y}",
    u_none: "Không có.", u_not: "Không xếp hạng (xuất khẩu dưới 1 tỷ US$).", u_trend: "Xuất khẩu, {y0} đến {y1}", u_reex: "Một phần xuất khẩu của nước này là tái xuất hàng làm ở nơi khác.",
    u_d: "Thay đổi (điểm)", u_wx: "Xuất khẩu thế giới", u_prod: "Sản phẩm", u_val: "Giá trị", u_sh: "Thị phần thế giới", u_pc: "SPP", u_go: "Xem trên bản đồ"
  });
  function axisStyle(g) { g.selectAll("path").attr("stroke", T.RULE); g.selectAll("line").attr("stroke", T.RULE); g.selectAll("text").attr("fill", T.MUTED).attr("font-size", 11); }
  function onC(fig) { if (fig._onc) return; fig._onc = 1; T.on("c", function () { if (fig._redraw) fig._redraw(); }); }
  function yi(y) { return T.Y.indexOf(+y); }

  // ------------------------------------------------------------------ 9. RCA vs SPP percentile
  T.mount("scatter", ["divergence"], function (fig, DV) {
    onC(fig);
    var tb = T.timebar(fig, { id: "scatter", min: T.Y[0], max: T.YL, onChange: function () { draw(); } });
    function draw() {
      var y = tb.st.y, iso = T.st.c;
      Promise.all([T.load("sc/" + y), T.loadC(iso)]).then(function (a) {
        if (y !== tb.st.y || iso !== T.st.c) return;
        var sc = a[0], mine = (a[1].y[String(y)] || []).map(T.crow).filter(function (r) { return r.rca > 0 && r.pct != null; });
        var plot = T.plot(fig), W = plot.clientWidth, nar = T.narrow(W), H = nar ? 340 : 420, m = { l: 44, r: 14, t: 12, b: 40 };
        var n1 = mine.filter(function (r) { return r.rca < 1 && r.pct > 50; }).length, n2 = mine.filter(function (r) { return r.rca >= 1 && r.pct < 50; }).length;
        T.title(fig, T.t("s_title", { y: y, a: T.nf(n1, 0), b: T.nf(n2, 0), c: T.cname(iso) }));
        var cr = DV.corr.filter(function (q) { return q[0] === y; })[0];
        T.take(fig, cr ? T.t("s_take", { y: y, r: T.nf(cr[1], 2) }) : "");
        var cloud = sc.pts.filter(function (p) { return p[2] > 0 && p[3] != null; });
        var xs = cloud.map(function (p) { return p[2]; }).concat(mine.map(function (r) { return r.rca; }));
        var x = d3.scaleLog().domain([Math.max(1e-3, d3.min(xs)), d3.max(xs)]).range([m.l, W - m.r]).clamp(true), yS = d3.scaleLinear().domain([0, 100]).range([H - m.b, m.t]);
        var svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
        svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues([0.001, 0.01, 0.1, 1, 10, 100, 1000].filter(function (v) { return v >= x.domain()[0] && v <= x.domain()[1]; })).tickFormat(function (v) { return T.nf(v, v < 1 ? (v < 0.01 ? 3 : v < 0.1 ? 2 : 1) : 0); })).call(axisStyle);
        svg.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(yS).tickValues([0, 25, 50, 75, 100]).tickSize(-(W - m.l - m.r))).call(axisStyle).call(function (q) { q.select(".domain").remove(); });
        svg.append("text").attr("x", W - m.r).attr("y", H - 6).attr("text-anchor", "end").attr("font-size", 11).attr("fill", T.MUTED).text(T.t("s_x"));
        svg.append("text").attr("x", m.l + 4).attr("y", m.t + 10).attr("font-size", 11).attr("fill", T.MUTED).text(T.t("s_y"));
        svg.append("line").attr("x1", x(1)).attr("x2", x(1)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.MUTED).attr("stroke-dasharray", "3 3");
        svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", yS(50)).attr("y2", yS(50)).attr("stroke", T.MUTED).attr("stroke-dasharray", "3 3");
        svg.append("g").selectAll("circle").data(cloud).join("circle").attr("cx", function (p) { return x(p[2]); }).attr("cy", function (p) { return yS(p[3]); })
          .attr("r", 1.6).attr("fill", "#b9b5aa").attr("opacity", 0.5);
        mine.forEach(function (r) { r.cx = x(r.rca); r.cy = yS(r.pct); });
        svg.append("g").selectAll("circle").data(mine).join("circle").attr("cx", function (r) { return r.cx; }).attr("cy", function (r) { return r.cy; })
          .attr("r", 2.6).attr("fill", T.sppCol(100)).attr("stroke", T.PAPER).attr("stroke-width", 0.6).attr("opacity", 0.85);
        svg.append("text").attr("class", "halo").attr("x", x(1) - 6).attr("y", m.t + 24).attr("text-anchor", "end").attr("font-size", 11).attr("fill", T.INK).attr("font-weight", 500).text(T.t("s_q1"));
        svg.append("text").attr("class", "halo").attr("x", x(1) + 6).attr("y", H - m.b - 8).attr("font-size", 11).attr("fill", T.INK).attr("font-weight", 500).text(T.t("s_q2"));
        if (mine.length) {
          var del = d3.Delaunay.from(mine, function (r) { return r.cx; }, function (r) { return r.cy; }), hl = svg.append("circle").attr("r", 5).attr("fill", "none").attr("stroke", T.INK).attr("stroke-width", 2).attr("visibility", "hidden");
          svg.on("pointermove", function (ev) {
            var p = d3.pointer(ev), r = mine[del.find(p[0], p[1])];
            if (!r || Math.hypot(r.cx - p[0], r.cy - p[1]) > 14) { hl.attr("visibility", "hidden"); T.tip.hide(); return; }
            hl.attr("cx", r.cx).attr("cy", r.cy).attr("visibility", "visible"); T.tip.show(ev, T.posCard(iso, r.k, y, r));
          }).on("pointerleave", function () { hl.attr("visibility", "hidden"); T.tip.hide(); });
        }
        T.key(plot, [{ k: "dot", c: "#b9b5aa", t: T.t("s_cloud") }, { k: "dot", c: T.sppCol(100), t: T.t("s_mine", { c: T.cname(iso) }) }]);
      }).catch(function (e) { T.fail(fig, e); });
    }
    draw();
  });

  // ------------------------------------------------------------------ 10. components of one position
  T.mount("comps", [], function (fig) {
    onC(fig);
    var sel = fig.querySelector(".ta-psel select");
    var tb = T.timebar(fig, { id: "comps", min: T.Y[0], max: T.YL, onChange: function () { draw(); } });
    if (!sel._s) { sel._s = 1; sel.addEventListener("change", function () { fig._k = sel.value; draw(); }); T.on("k", function (k) { fig._k = k; draw(); }); }
    function draw() {
      var y = tb.st.y, iso = T.st.c;
      T.loadC(iso).then(function (cf) {
        if (iso !== T.st.c) return;
        var rows = (cf.y[String(y)] || []).map(T.crow), opts = rows.slice(0, 40);
        var k = fig._k || T.st.k, r = rows.filter(function (q) { return q.k === k; })[0];
        if (!r) { r = rows[0]; k = r && r.k; }
        if (r && opts.indexOf(r) < 0) opts.push(r);
        sel.textContent = "";
        opts.forEach(function (q) { var o = T.el("option", null, q.k + " · " + T.pshort(q.k, 48)); o.value = q.k; if (q.k === k) o.selected = true; sel.appendChild(o); });
        var plot = T.plot(fig);
        if (!r) { plot.appendChild(T.el("p", "cp-note", T.t("nodata"))); T.title(fig, T.cname(iso) + " · " + y); return; }
        var name = T.pshort(k, 50);
        T.title(fig, r.pct == null ? T.t("p_title0", { c: T.cname(iso), k: name, y: y }) : T.t("p_title", { c: T.cname(iso), k: name, y: y, p: T.nf(r.pct, 0) }));
        var parts = [["c_conc", T.t("c_conc")], ["c_ind", T.t("c_ind")], ["c_cap", T.t("c_cap")], ["spp", T.t("p_spp")]];
        var have = parts.slice(0, 3).filter(function (p) { return r[p[0]] != null; }).sort(function (a, b) { return r[b[0]] - r[a[0]]; });
        T.take(fig, have.length >= 2 ? T.t("p_take", { a: have[0][1], b: have[have.length - 1][1] }) : "");
        var W = plot.clientWidth, nar = T.narrow(W), m = { l: nar ? 142 : 190, r: 40, t: 8, b: 30 }, rh = 38, H = m.t + rh * 4 + m.b;
        var vals = parts.map(function (p) { return r[p[0]]; }).filter(function (v) { return v != null; }), lim = Math.max(3, d3.max(vals.map(Math.abs)) * 1.1);
        var x = d3.scaleLinear().domain([-lim, lim]).range([m.l, W - m.r]), svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
        svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues(d3.range(-Math.floor(lim), Math.floor(lim) + 1, nar && lim > 4 ? 2 : 1)).tickFormat(function (v) { return (v > 0 ? "+" : "") + T.nf(v, 0); }).tickSize(-(H - m.t - m.b))).call(axisStyle).call(function (q) { q.select(".domain").remove(); });
        svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.MUTED);
        parts.forEach(function (p, i) {
          var v = r[p[0]], cy = m.t + i * rh + rh / 2, isS = p[0] === "spp";
          svg.append("text").attr("x", m.l - 8).attr("y", cy + 4).attr("text-anchor", "end").attr("font-size", nar ? 11 : 12).attr("fill", T.INK).attr("font-weight", isS ? 500 : 400).text(p[1]);
          if (v == null) { svg.append("text").attr("x", x(0) + 6).attr("y", cy + 4).attr("font-size", 11).attr("fill", T.MUTED).text(T.t("p_none")); return; }
          var bar = svg.append("rect").attr("x", Math.min(x(0), x(v))).attr("width", Math.max(1, Math.abs(x(v) - x(0)))).attr("y", cy - 9).attr("height", 18)
            .attr("fill", isS ? T.INK : T.RAMP[4]).attr("rx", 2);
          svg.append("text").attr("class", "halo").attr("x", v >= 0 ? Math.min(x(v) + 5, W - 36) : x(0) + 5).attr("y", cy + 4).attr("text-anchor", "start").attr("font-size", 11).attr("fill", T.INK).text(T.z(v));
          T.hover(bar, function () { return T.posCard(iso, k, y, r); });
        });
        if (r.c_ind == null && T.C.logF && iso) plot.appendChild(T.el("p", "cp-note", T.t("p_two")));
      }).catch(function (e) { T.fail(fig, e); });
    }
    fig._redraw = draw;
    draw();
  });

  // ------------------------------------------------------------------ 11. one country up close
  T.mount("tool", ["choke", "shock"], function (fig, CH, SH) {
    onC(fig);
    var fb = fig.querySelector(".ta-tfind");
    if (!fb._s) {
      fb._s = 1;
      var w = T.search(fb, { ph: function () { return T.t("cfind"); }, find: function (q) { return T.findC(q, 8); },
        label: function (c) { return T.cname(c) + " (" + c + ")"; }, pick: function (c) { T.setCountry(c); } });
      T.onLang(w._relabel);
    }
    var iso = T.st.c, y = T.YL, j = yi(y);
    T.loadC(iso).then(function (cf) {
      if (iso !== T.st.c) return;
      var out = T.plot(fig), grid = T.el("div", "ta-tool"); out.appendChild(grid);
      out.classList.add("ta-drawn");
      function panel(h) { var p = T.el("div", "ta-tp"); p.appendChild(T.el("h3", null, h)); grid.appendChild(p); return p; }
      function table(p, cols, rows) {
        if (!rows.length) { p.appendChild(T.el("p", "cp-note", T.t("u_none"))); return; }
        var t = T.el("table", "ta-tt"), tr = T.el("tr"); cols.forEach(function (c, i) { var th = T.el("th", i ? "num" : null, c); tr.appendChild(th); });
        var th0 = T.el("thead"); th0.appendChild(tr); t.appendChild(th0);
        var tb = T.el("tbody");
        rows.forEach(function (r) {
          var q = T.el("tr");
          r.forEach(function (c, i) {
            var td = T.el("td", i ? "num" : null);
            if (i === 0 && c.k) { var b = T.el("button", "ta-link", c.t); b.type = "button"; b.title = "HS " + c.k + " · " + T.pname(c.k) + " · " + T.t("u_go"); b.addEventListener("click", function () { T.setProduct(c.k); var s = document.querySelector('[data-ta="sky"]'); if (s) s.scrollIntoView({ behavior: T.reduced() ? "auto" : "smooth" }); }); td.appendChild(b); }
            else td.textContent = c;
            q.appendChild(td);
          });
          tb.appendChild(q);
        });
        t.appendChild(tb); p.appendChild(t);
      }
      var X = T.C.X[iso] || [], rkx = Object.keys(T.C.X).filter(function (c) { return T.C.X[c][j] != null; }).sort(function (a, b) { return T.C.X[b][j] - T.C.X[a][j]; });
      var p1 = panel(T.cname(iso) + " · " + T.t("u_sum", { y: y })), dl = T.el("dl", "ta-dl");
      [[T.t("u_x"), T.usd(X[j])], [T.t("u_xr"), X[j] == null ? "–" : (rkx.indexOf(iso) + 1) + " / " + rkx.length],
        [T.t("u_f"), (T.C.rankF[iso] || [])[j] ? T.C.rankF[iso][j] + " / " + T.C.nF[j] : T.t("u_not")],
        [T.t("u_n"), (T.C.n_rca1[iso] || [])[j] == null ? "–" : T.nf(T.C.n_rca1[iso][j], 0)]].forEach(function (q) { dl.appendChild(T.el("dt", null, q[0])); dl.appendChild(T.el("dd", null, q[1])); });
      p1.appendChild(dl);
      if (X.some(function (v) { return v != null; })) {
        p1.appendChild(T.el("p", "ta-ptitle", T.t("u_trend", { y0: T.Y[0], y1: y })));
        var sw = 220, sh = 46, sv = T.svg(p1, sw, sh, T.t("u_trend", { y0: T.Y[0], y1: y })), sx = d3.scaleLinear().domain([T.Y[0], y]).range([4, sw - 4]), sy = d3.scaleLinear().domain([0, d3.max(X)]).range([sh - 4, 4]);
        sv.append("path").attr("fill", "none").attr("stroke", T.INK).attr("stroke-width", 2).attr("d", d3.line().defined(function (v) { return v != null; }).x(function (v, i) { return sx(T.Y[i]); }).y(function (v) { return sy(v); })(X));
      }
      if (T.C.reexport.indexOf(iso) >= 0) p1.appendChild(T.el("p", "cp-note", T.t("u_reex")));
      var rows = (cf.y[String(y)] || []).map(T.crow);
      table(panel(T.t("u_top", { y: y })), [T.t("u_prod"), T.t("u_val"), T.t("u_sh")], rows.slice(0, 10).map(function (r) { return [{ k: r.k, t: T.pshort(r.k, 44) }, T.usd(r.x), T.pct(r.s, 1)]; }));
      var best = rows.filter(function (r) { return r.pct != null; }).sort(function (a, b) { return b.pct - a.pct; }).slice(0, 10);
      table(panel(T.t("u_pos", { y: y })), [T.t("u_prod"), T.t("u_pc"), T.t("u_sh")], best.map(function (r) { return [{ k: r.k, t: T.pshort(r.k, 44) }, T.nf(r.pct, 1), T.pct(r.s, 1)]; }));
      var ch = (CH.y[String(y)] || []).filter(function (r) { return r[1] === iso; }).sort(function (a, b) { return b[4] - a[4]; });
      table(panel(T.t("u_ch", { y: y }) + " · " + ch.length), [T.t("u_prod"), T.t("u_sh"), T.t("u_wx")], ch.slice(0, 10).map(function (r) { return [{ k: r[0], t: T.pshort(r[0], 44) }, T.pct(r[2], 0), T.usd(r[4])]; }));
      var us = SH.share_change.rows.filter(function (r) { return r[0] === iso; })[0], p5 = panel(T.t("u_us", { y: y }));
      if (!us) p5.appendChild(T.el("p", "cp-note", T.t("nodata")));
      else table(p5, ["", "2017", String(y), T.t("u_d")], [[T.t("d_tr"), T.pct(us[1], 2), T.pct(us[2], 2), T.pp(us[2] - us[1], 2)], [T.t("d_un"), T.pct(us[3], 2), T.pct(us[4], 2), T.pp(us[4] - us[3], 2)]]);
    }).catch(function (e) { T.fail(fig, e); });
  });
})();
