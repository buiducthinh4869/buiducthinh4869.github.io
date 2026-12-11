/* Trade atlas, acts I to III: 1 export basket (treemap), 2 RCA over time (small multiples), 3 chokepoint products
   (stacked columns), 4 market concentration by end use (dot strips), 5 Fitness ranks (bump chart),
   6 Fitness and diversification over time (two panels). Countries from the bar at the top (TA.st.cs, active TA.st.c); year from TA.year().
   Text in TA.add (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    bi_title: "In {y}, {c} imported {X}; products with import RCA of 1 or more made up {p} of it",
    bi_take: "Largest import in {y}: {k} ({p} of the country's imports, {s} of world imports); largest supplier {sup} ({d}).",
    bi_sh: "Share of the country's imports:", bi_shade: "Each chapter has its own shade of its industry's colour. Full colour: import RCA of 1 or more; light: below 1; pale: small products grouped by chapter",
    cfind: "Country: type a name or code", b_title: "In {y}, {c} exported {X}; products with RCA of 1 or more made up {p} of it",
    b_take: "Largest export in {y}: {k} ({p} of the country's exports, {s} of the world market).", b_rest: "Smaller products, chapter {h}",
    b_n: "{n} products", b_sh: "Share of the country's exports:", b_spec: "RCA of 1 or more", b_nspec: "RCA below 1", b_restk: "Products below the threshold", b_shade: "Each chapter has its own shade of its industry's colour. Full colour: RCA of 1 or more; light: RCA below 1; pale: small products grouped by chapter",
    b_thr: "Products below US$ {v} m are grouped by chapter for this country.", ch: "Chapter",
    r_title: "{c}'s ten largest exports of {y}: RCA from {y0} to {y1}", r_take: "RCA of 1 or more: {a} of the {n0} with data in {y0}; {b} of {n1} in {y1}.",
    q_title: "In {y}, {n} products had one country selling at least half of world exports; {c} held {m} of them",
    q_take: "{c} held {m} chokepoint products in {y} ({m0} in {y0}).", q_take0: "{c} held no chokepoint product in {y}.", q_other: "Other countries",
    q_card: "{n} products with {s} or more of world exports", h_title: "In {y}, the median market for parts and materials had an HHI of {a}, against {b} for consumer goods",
    h_take: "{c} was the largest seller of {n} products in {y}; {m} of them parts and materials.", h_ring: "Largest seller: {c}", h_world: "All world",
    h_vx: "{c} exports:", h_vi: "{c} imports:", h_rcax: "{c} RCA:", h_rcai: "{c} import RCA:", h_ofw: "{p} of the world", h_hhiw: "World market HHI:",
    h_1x: "Largest exporter, {c}:", h_2x: "Second largest exporter, {c}:", h_1i: "Largest buyer, {c}:", h_2i: "Second largest buyer, {c}:", h_wait: "Loading the largest exporter…", h_waiti: "Loading the largest buyer…",
    h_from: "{c} buys {p} of it from {s}.", h_titlei: "In {y}, {c} bought a large share (import RCA of 1 or more) of {n} products; the median HHI of their sellers' markets was {a} for parts and materials and {b} for consumer goods",
    h_takei: "In {y}, one supplier gave {c} half or more of its purchases of {n} of these products; {m} of them parts and materials.", h_ringi: "One supplier gives {c} half or more", h_sizei: "Dot area: imports of the product by {c}; only products with import RCA of 1 or more.",
    h_takew: "In {y}, {n} products: each dot is a world market.", h_titlec: "In {y}, {c} specialised in {n} products; their median market HHI was {a} for parts and materials and {b} for consumer goods",
    h_none: "{c}: no product with RCA of 1 or more in {y}.", h_size: "Dot area: exports of the product by {c}; only products with RCA of 1 or more.",
    h_med: "Median", h_dotcol: "Dot colour: the product's chapter, as in section 1.", h_lead: "Largest seller:", h_hhi: "HHI:", h_axis: "Market concentration (HHI), log scale: fewer sellers to the right",
    f_title: "Fitness ranks from {y0} to {y1}: the {n} highest of {y1}, and {c}", f_title0: "Fitness ranks from {y0} to {y1}: the {n} highest of {y1}", f_take: "{c} ranked {a} of {n} in {y0} and {b} of {m} in {y1}.",
    f_rank: "Fitness rank:", f_of: "{r} of {n}", f_none: "not ranked (exports below US$ 1 billion)",
    t_title: "{c}: Fitness rank {a} in {y0}, {b} in {y1}", t_add: "Add a country to compare", t_lf: "Fitness (log)", t_nr: "Products with RCA of 1 or more",
    t_take: "{c} exported {a} products with RCA of 1 or more in {y0} and {b} in {y1}.", t_rm: "Remove {c}"
  }, {
    bi_title: "Năm {y}, {c} nhập khẩu {X}; các sản phẩm có RCA nhập khẩu từ 1 trở lên chiếm {p}",
    bi_take: "Mặt hàng nhập khẩu lớn nhất năm {y}: {k} ({p} nhập khẩu của nước này, {s} nhập khẩu thế giới); nhà cung cấp lớn nhất {sup} ({d}).",
    bi_sh: "Tỷ trọng trong nhập khẩu của nước:", bi_shade: "Mỗi chương có một sắc riêng trong tông màu của ngành. Màu đậm: RCA nhập khẩu từ 1 trở lên; màu nhạt: dưới 1; màu rất nhạt: sản phẩm nhỏ gộp theo chương",
    cfind: "Quốc gia: gõ tên hoặc mã", b_title: "Năm {y}, {c} xuất khẩu {X}; các sản phẩm có RCA từ 1 trở lên chiếm {p}",
    b_take: "Mặt hàng xuất khẩu lớn nhất năm {y}: {k} ({p} xuất khẩu của nước này, {s} thị trường thế giới).", b_rest: "Sản phẩm nhỏ, chương {h}",
    b_n: "{n} sản phẩm", b_sh: "Tỷ trọng trong xuất khẩu của nước:", b_spec: "RCA từ 1 trở lên", b_nspec: "RCA dưới 1", b_restk: "Sản phẩm dưới ngưỡng", b_shade: "Mỗi chương có một sắc riêng trong tông màu của ngành. Màu đậm: RCA từ 1 trở lên; màu nhạt: RCA dưới 1; màu rất nhạt: sản phẩm nhỏ gộp theo chương",
    b_thr: "Với nước này, các sản phẩm dưới {v} triệu US$ được gộp theo chương.", ch: "Chương",
    r_title: "Mười mặt hàng xuất khẩu lớn nhất năm {y} của {c}: RCA từ {y0} đến {y1}", r_take: "RCA từ 1 trở lên: {a} trong {n0} mặt hàng có số liệu năm {y0}; {b} trong {n1} năm {y1}.",
    q_title: "Năm {y}, {n} sản phẩm có một nước bán từ một nửa xuất khẩu thế giới trở lên; {c} nắm {m} sản phẩm trong số đó",
    q_take: "{c} nắm {m} sản phẩm điểm nghẽn năm {y} ({m0} năm {y0}).", q_take0: "{c} không nắm sản phẩm điểm nghẽn nào năm {y}.", q_other: "Các nước khác",
    q_card: "{n} sản phẩm có từ {s} xuất khẩu thế giới", h_title: "Năm {y}, thị trường linh kiện và nguyên liệu ở mức trung vị có HHI {a}, so với {b} của hàng tiêu dùng",
    h_take: "{c} là nước bán lớn nhất của {n} sản phẩm năm {y}; {m} trong số đó là linh kiện và nguyên liệu.", h_ring: "Nước bán lớn nhất: {c}", h_world: "Toàn thế giới",
    h_vx: "Xuất khẩu của {c}:", h_vi: "Nhập khẩu của {c}:", h_rcax: "RCA của {c}:", h_rcai: "RCA nhập khẩu của {c}:", h_ofw: "{p} của thế giới", h_hhiw: "HHI của thị trường thế giới:",
    h_1x: "Nước xuất khẩu lớn nhất, {c}:", h_2x: "Nước xuất khẩu lớn thứ hai, {c}:", h_1i: "Nước mua lớn nhất, {c}:", h_2i: "Nước mua lớn thứ hai, {c}:", h_wait: "Đang tải nước xuất khẩu lớn nhất…", h_waiti: "Đang tải nước mua lớn nhất…",
    h_from: "{c} mua {p} mặt hàng này từ {s}.", h_titlei: "Năm {y}, {c} mua tỷ trọng lớn (RCA nhập khẩu từ 1 trở lên) ở {n} sản phẩm; HHI trung vị của thị trường người bán các sản phẩm đó là {a} với linh kiện và nguyên liệu, {b} với hàng tiêu dùng",
    h_takei: "Năm {y}, một nhà cung cấp chiếm từ một nửa lượng mua của {c} ở {n} sản phẩm trong số này; {m} trong số đó là linh kiện và nguyên liệu.", h_ringi: "Một nhà cung cấp chiếm từ một nửa lượng mua của {c}", h_sizei: "Diện tích chấm: nhập khẩu sản phẩm đó của {c}; chỉ các sản phẩm có RCA nhập khẩu từ 1 trở lên.",
    h_takew: "Năm {y}, {n} sản phẩm: mỗi chấm là một thị trường thế giới.", h_titlec: "Năm {y}, {c} chuyên môn hóa vào {n} sản phẩm; HHI trung vị của các thị trường đó là {a} với linh kiện và nguyên liệu, {b} với hàng tiêu dùng",
    h_none: "{c}: không có sản phẩm nào có RCA từ 1 trở lên năm {y}.", h_size: "Diện tích chấm: xuất khẩu sản phẩm đó của {c}; chỉ các sản phẩm có RCA từ 1 trở lên.",
    h_med: "Trung vị", h_dotcol: "Màu chấm: chương của sản phẩm, như ở mục 1.", h_lead: "Nước bán lớn nhất:", h_hhi: "HHI:", h_axis: "Mức tập trung thị trường (HHI), thang logarit: càng sang phải càng ít người bán",
    f_title: "Thứ hạng Fitness từ {y0} đến {y1}: {n} nước cao nhất năm {y1}, và {c}", f_title0: "Thứ hạng Fitness từ {y0} đến {y1}: {n} nước cao nhất năm {y1}", f_take: "{c} xếp hạng {a} trên {n} năm {y0} và {b} trên {m} năm {y1}.",
    f_rank: "Hạng Fitness:", f_of: "{r} trên {n}", f_none: "không xếp hạng (xuất khẩu dưới 1 tỷ US$)",
    t_title: "{c}: hạng Fitness {a} năm {y0}, {b} năm {y1}", t_add: "Thêm một nước để so sánh", t_lf: "Fitness (logarit)", t_nr: "Số sản phẩm có RCA từ 1 trở lên",
    t_take: "{c} xuất khẩu {a} sản phẩm có RCA từ 1 trở lên năm {y0} và {b} năm {y1}.", t_rm: "Bỏ {c}"
  });
  var GREY = "#b9b5aa";
  function yi(y) { return T.Y.indexOf(+y); }
  function cX(iso, y) { var a = T.C.X[iso]; return a ? a[yi(y)] : null; }
  function onC(fig) { if (fig._onc) return; fig._onc = 1; T.on("c", function () { if (fig._redraw) fig._redraw(); }); }
  function axisStyle(g) { g.selectAll("path").attr("stroke", T.RULE); g.selectAll("line").attr("stroke", T.RULE); g.selectAll("text").attr("fill", T.MUTED).attr("font-size", 11); }

  // ------------------------------------------------------------------ 1. export basket (treemap)
  T.mount("basket", [], function (fig) {
    onC(fig); T.ctabs(fig);
    if (!fig._ontm && T.on) { fig._ontm = 1; T.on("tm", function () { draw(); }); }   // Exports | Imports switch
    var tb = T.timebar(fig, { id: "basket", min: T.Y[0], max: T.YL, onChange: function () { draw(); } });
    function draw() {
      var iso = T.st.c, y = tb.st.y, im = !!(T.imp && T.imp());
      (im ? T.loadCI(iso) : T.loadC(iso)).then(function (cf) {
        if (iso !== T.st.c || im !== !!(T.imp && T.imp())) return;
        var plot = T.plot(fig), W = plot.clientWidth, H = T.narrow(W) ? 380 : 460, rows = (cf.y[String(y)] || []).map(im ? T.icrow : T.crow);
        var tot = im ? (T.C.M[iso] || [])[yi(y)] : cX(iso, y), note = fig.querySelector(".cp-note");
        note.textContent = cf.thr > 1000 ? T.t("b_thr", { v: T.nf(cf.thr / 1000, 0) }) : "";
        if (!rows.length || !tot) { plot.appendChild(T.el("p", "cp-note", T.t("nodata"))); T.title(fig, T.cname(iso) + " · " + y); T.take(fig, ""); return; }
        var spec = d3.sum(rows, function (r) { return r.rca >= 1 ? r.x : 0; });
        // colour = industry group; full colour for RCA of 1 or more, a light tint below 1, a pale tint for grouped small products
        function fillOf(r) { var s = T.CH(r.rest ? r.h : r.k); return r.rest ? T.light(s, 0.78) : r.rca >= 1 ? s : T.light(s, 0.62); }
        T.title(fig, T.t(im ? "bi_title" : "b_title", { y: y, c: T.cname(iso), X: T.usd(tot), p: T.pct(spec / tot, 0) }));
        T.take(fig, T.t(im ? "bi_take" : "b_take", { y: y, k: T.pshort(rows[0].k, 50) + " (HS " + rows[0].k + ")", p: T.pct(rows[0].x / tot, 1), s: T.pct(rows[0].s, 1),
          sup: rows[0].sup ? T.cname(rows[0].sup) : "–", d: T.pct(rows[0].dep, 0) }));
        var byCh = {};
        rows.forEach(function (r) { var h = r.k.slice(0, 2); (byCh[h] = byCh[h] || []).push(r); });
        ((cf.rest || {})[String(y)] || []).forEach(function (q) { if (q[1] > 0) (byCh[q[0]] = byCh[q[0]] || []).push({ rest: 1, h: q[0], x: q[1], n: q[2] }); });
        var bySe = {};
        Object.keys(byCh).forEach(function (h) { var s = T.sect(h); (bySe[s[0]] = bySe[s[0]] || { s: s, c: [] }).c.push({ h: h, c: byCh[h] }); });
        var root = d3.hierarchy({ c: Object.keys(bySe).map(function (k) { return bySe[k]; }) }, function (d) { return d.c; })
          .sum(function (d) { return d.c ? 0 : d.x; }).sort(function (a, b) { return b.value - a.value; });
        d3.treemap().size([W, H]).paddingOuter(function (d) { return d.depth === 1 ? 1 : 0; }).paddingInner(function (d) { return d.depth === 0 ? 5 : d.depth === 1 ? 2 : 1; }).round(true)(root);
        var svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
        svg.append("g").selectAll("rect").data(root.children).join("rect").attr("x", function (d) { return d.x0; }).attr("y", function (d) { return d.y0; })
          .attr("width", function (d) { return d.x1 - d.x0; }).attr("height", function (d) { return d.y1 - d.y0; }).attr("fill", T.PAPER);
        var leaf = svg.append("g").selectAll("g").data(root.leaves()).join("g").attr("transform", function (d) { return "translate(" + d.x0 + "," + d.y0 + ")"; });
        leaf.append("rect").attr("width", function (d) { return Math.max(0, d.x1 - d.x0); }).attr("height", function (d) { return Math.max(0, d.y1 - d.y0); })
          .attr("fill", function (d) { return fillOf(d.data); }).attr("tabindex", function (d) { return d.value / tot > 0.01 ? 0 : null; });
        leaf.filter(function (d) { return d.x1 - d.x0 > 64 && d.y1 - d.y0 > 30; }).each(function (d) {
          var g = d3.select(this), w = d.x1 - d.x0, col = T.onDark(fillOf(d.data)) ? T.PAPER : T.INK;
          var name = d.data.rest ? T.ch(d.data.h) : T.pshort(d.data.k, 40), n = Math.floor((w - 8) / 6.2);
          g.append("text").attr("x", 4).attr("y", 14).attr("font-size", 11).attr("fill", col).attr("font-weight", 500).text(name.length > n ? name.slice(0, n - 1) + "…" : name);
          g.append("text").attr("x", 4).attr("y", 27).attr("font-size", 11).attr("fill", col).attr("opacity", 0.85).text(T.pct(d.value / tot, 1));
        });
        T.hover(leaf, function (d) {
          var r = d.data;
          if (r.rest) return T.card({ h: T.t("b_rest", { h: r.h + " " + T.ch(r.h) }), rows: [[T.t(im ? "ivalue" : "value"), T.usd(r.x)], [T.t(im ? "bi_sh" : "b_sh"), T.pct(r.x / tot, 1)]], m: [T.t("b_n", { n: r.n })] });
          if (im) return T.card({ h: T.pshort(r.k, 60) + " (HS " + r.k + ")", sw: fillOf(r),
            rows: [[T.t("ivalue"), T.usd(r.x)], [T.t("bi_sh"), T.pct(r.x / tot, 1)], [T.t("ishare"), T.pct(r.s, 1)], [T.t("ircam"), T.rca(r.rca)],
              [T.t("idep"), r.sup ? T.t("idep_v", { c: T.cname(r.sup), p: T.pct(r.dep, 0) }) : T.t("nodata")]],
            m: [T.sname(T.sect(r.k)) + " · " + T.t("ch") + " " + r.k.slice(0, 2) + ": " + T.ch(r.k.slice(0, 2))] });
          return T.card({ h: T.pshort(r.k, 60) + " (HS " + r.k + ")", sw: fillOf(r),
            rows: [[T.t("value"), T.usd(r.x)], [T.t("b_sh"), T.pct(r.x / tot, 1)], [T.t("share"), T.pct(r.s, 1)], [T.t("rca"), T.rca(r.rca)], [T.t("spp"), r.pct == null ? T.t("nodata") : T.nf(r.pct, 0)]],
            m: [T.sname(T.sect(r.k)) + " · " + T.t("ch") + " " + r.k.slice(0, 2) + ": " + T.ch(r.k.slice(0, 2))] });
        });
        // key: the industry groups present, largest first, then how the shade reads
        var gs = root.children.map(function (d) { return d.data.s; });
        T.key(plot, gs.map(function (s) { return { k: "box", c: s[3], t: T.sname(s), tone: 1 }; }).concat([{ k: "text", t: T.t(im ? "bi_shade" : "b_shade") }]));
      }).catch(function (e) { T.fail(fig, e); });
    }
    draw();
  });

  // ------------------------------------------------------------------ 2. RCA over time, small multiples
  T.mount("rcatime", [], function (fig) {
    onC(fig); T.ctabs(fig);
    // a whole-period figure: it does not follow the page year (Thinh, 2026-12-10); section 3 compares countries year by year
    var iso = T.st.c, yc = T.YL;
    T.loadC(iso).then(function (cf) {
      if (iso !== T.st.c) return;
      var plot = T.plot(fig), W = plot.clientWidth, cols = W < 420 ? 2 : W < 760 ? 3 : 5, Y = T.Y;
      var last = (cf.y[String(yc)] || []).slice(0, 10).map(function (r) { return r[0]; });
      if (!last.length) { plot.appendChild(T.el("p", "cp-note", T.t("nodata"))); return; }
      var ser = last.map(function (k) {
        return { k: k, v: Y.map(function (y) { var r = (cf.y[String(y)] || []).filter(function (q) { return q[0] === k; })[0]; return r ? r[3] : null; }) };
      });
      T.title(fig, T.t("r_title", { c: T.cname(iso), y: yc, y0: Y[0], y1: T.YL }));
      var h0 = ser.filter(function (s) { return s.v[0] != null; }), a = h0.filter(function (s) { return s.v[0] >= 1; }).length, b = ser.filter(function (s) { return s.v[Y.length - 1] >= 1; }).length;
      T.take(fig, T.t("r_take", { a: a, n0: h0.length, b: b, n1: ser.length, y0: Y[0], y1: T.YL }));
      var all = [].concat.apply([], ser.map(function (s) { return s.v; })).filter(function (v) { return v > 0; });
      var lo = Math.min(0.5, d3.min(all)), hi = Math.max(2, d3.max(all));
      var cw = Math.floor(W / cols), ch = 128, rowsN = Math.ceil(ser.length / cols), m = { l: 34, r: 16, t: 34, b: 20 };
      var svg = T.svg(plot, W, rowsN * ch, fig.querySelector(".cp-ftitle").textContent);
      var x = d3.scaleLinear().domain([Y[0], T.YL]).range([m.l, cw - m.r]), yS = d3.scaleLog().domain([lo, hi]).range([ch - m.b, m.t]).nice();
      ser.forEach(function (s, i) {
        var g = svg.append("g").attr("transform", "translate(" + (i % cols) * cw + "," + Math.floor(i / cols) * ch + ")");
        var nm = T.pshort(s.k, Math.floor((cw - 8) / 6)), nmax = Math.floor((cw - 8) / 6.2);
        g.append("text").attr("x", 4).attr("y", 13).attr("font-size", 11).attr("fill", T.ink(T.CH(s.k))).attr("font-weight", 500).text(nm.length > nmax ? nm.slice(0, nmax - 1) + "…" : nm);
        g.append("text").attr("x", 4).attr("y", 26).attr("font-size", 10).attr("fill", T.MUTED).text("HS " + s.k);
        g.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(yS).tickValues([0.1, 1, 10, 100].filter(function (v) { return v >= yS.domain()[0] && v <= yS.domain()[1]; })).tickFormat(function (v) { return T.nf(v, v < 1 ? 1 : 0); }).tickSize(3)).call(axisStyle);
        g.append("g").attr("transform", "translate(0," + (ch - m.b) + ")").call(d3.axisBottom(x).tickValues([Y[0], T.YL]).tickFormat(String).tickSize(3)).call(axisStyle);
        g.append("line").attr("x1", m.l).attr("x2", cw - m.r).attr("y1", yS(1)).attr("y2", yS(1)).attr("stroke", T.MUTED).attr("stroke-dasharray", "3 3");
        var pts = Y.map(function (y, j) { return { y: y, v: s.v[j] }; });
        g.append("path").datum(pts).attr("fill", "none").attr("stroke", T.CH(s.k)).attr("stroke-width", 2)
          .attr("d", d3.line().defined(function (d) { return d.v > 0; }).x(function (d) { return x(d.y); }).y(function (d) { return yS(Math.max(lo, d.v)); }));
        var dots = g.selectAll("circle").data(pts.filter(function (d) { return d.v > 0; })).join("circle").attr("cx", function (d) { return x(d.y); })
          .attr("cy", function (d) { return yS(Math.max(lo, d.v)); }).attr("r", 3).attr("fill", T.CH(s.k)).attr("stroke", T.PAPER).attr("stroke-width", 1);
        T.hover(dots, function (d) { return T.card({ h: T.pshort(s.k, 50) + " · " + d.y, rows: [[T.t("rca"), T.rca(d.v)]] }); });
      });
    }).catch(function (e) { T.fail(fig, e); });
  });

  // ------------------------------------------------------------------ 3. chokepoint products by holder
  T.mount("choke", ["choke"], function (fig, CH) {
    onC(fig);
    if (T.onYear) T.onYear(fig, function () { fig._redraw(); });
    var plot = T.plot(fig), W = plot.clientWidth, Y = T.Y, iso = T.st.c, nar = T.narrow(W), yc = T.year ? T.year() : T.YL;
    var last = CH.count[String(T.YL)], top = Object.keys(last).sort(function (a, b) { return last[b] - last[a]; }).slice(0, 4);
    T.st.cs.forEach(function (c) { if (top.indexOf(c) < 0) top.push(c); });
    var keys = top.concat(["_o"]), col = {}, lit = T.lit(top);
    top.forEach(function (c) { col[c] = T.ccol(c); });   // each country in its identity colour
    col._o = GREY;
    var data = Y.map(function (y) {
      var c = CH.count[String(y)] || {}, o = { y: y, n: d3.sum(Object.values(c)) };
      top.forEach(function (k) { o[k] = c[k] || 0; });
      o._o = o.n - d3.sum(top, function (k) { return o[k]; });
      return o;
    });
    var dl = data[data.length - 1], d0 = data[0], dc = data[Y.indexOf(yc)] || dl;
    var lead = top.slice().sort(function (a, b) { return dc[b] - dc[a]; })[0];
    T.title(fig, T.t("q_title", { y: yc, n: dc.n, c: T.cname(lead), m: dc[lead] }));
    T.take(fig, T.st.cs.map(function (c) { return dc[c] ? T.t("q_take", { c: T.cname(c), m: dc[c], y: yc, m0: d0[c], y0: Y[0] }) : T.t("q_take0", { c: T.cname(c), y: yc }); }).join(" "));
    var m = { l: 40, r: nar ? 8 : 120, t: 10, b: 24 }, H = 320;
    var svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
    var x = d3.scaleBand().domain(Y).range([m.l, W - m.r]).padding(0.25), yS = d3.scaleLinear().domain([0, d3.max(data, function (d) { return d.n; })]).nice().range([H - m.b, m.t]);
    svg.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(yS).ticks(5).tickSize(-(W - m.l - m.r))).call(axisStyle).call(function (g) { g.select(".domain").remove(); });
    svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues(Y.filter(function (y, i) { return !nar || i % 3 === 0 || y === T.YL; })).tickSize(0)).call(axisStyle);
    var st = d3.stack().keys(keys)(data);
    var seg = svg.append("g").selectAll("g").data(st).join("g").attr("fill", function (s) { return col[s.key]; })
      .selectAll("rect").data(function (s) { return s.map(function (d) { return { k: s.key, d: d }; }); }).join("rect")
      .attr("x", function (q) { return x(q.d.data.y); }).attr("width", x.bandwidth()).attr("y", function (q) { return yS(q.d[1]); })
      .attr("height", function (q) { return Math.max(0, yS(q.d[0]) - yS(q.d[1]) - (q.d[1] > q.d[0] ? 1 : 0)); }).attr("stroke", T.PAPER).attr("stroke-width", 0.5)
      .attr("opacity", function (q) { return (q.k === "_o" || lit(q.k) ? 1 : 0.35) * (q.d.data.y === yc ? 1 : 0.62); }).style("cursor", "pointer").on("click", function (ev, q) { T.toggleFocus(q.k); });
    T.hover(seg, function (q) { var n = q.d[1] - q.d[0]; return T.card({ h: (q.k === "_o" ? T.t("q_other") : T.cname(q.k)) + " · " + q.d.data.y, sw: col[q.k], rows: [["", T.t("q_card", { n: n, s: "50%" })]] }); });
    if (!nar) {
      var lab = keys.map(function (k) { return { k: k, y: (yS(st[keys.indexOf(k)][Y.length - 1][0]) + yS(st[keys.indexOf(k)][Y.length - 1][1])) / 2 }; });
      T.spread(lab, 14, m.t + 6, H - m.b);
      svg.append("g").selectAll("text").data(lab).join("text").attr("x", W - m.r + 6).attr("y", function (d) { return d.ly + 4; }).attr("font-size", 11)
        .attr("fill", function (d) { return d.k !== "_o" && lit(d.k) ? T.ink(col[d.k]) : T.MUTED; }).attr("font-weight", function (d) { return d.k !== "_o" && lit(d.k) ? 600 : 400; })
        .style("cursor", "pointer").on("click", function (ev, d) { T.toggleFocus(d.k); })
        .text(function (d) { return (d.k === "_o" ? T.t("q_other") : T.cname(d.k)) + " " + dl[d.k]; });
    }
    T.key(plot, keys.map(function (k) { return { k: "box", c: col[k], t: k === "_o" ? T.t("q_other") : T.cname(k) }; }).concat([{ k: "text", t: T.t("focus_h") }]));
  });

  // ------------------------------------------------------------------ 4. concentration by end use (dot strips)
  // Section 5 (Thinh, 2026-12-11): tabs "All world" (every product, as before) and one per chosen country (only the
  // products the country specialises in, RCA of 1 or more, at their world HHI; dot area = the country's export value;
  // ringed where it is the largest seller; medians of its products). The tab lives in fig._hv ("world" or ISO3).
  T.mount("hhi", ["hhi"], function (fig, HH) {
    onC(fig);
    var tb = T.timebar(fig, { id: "hhi", min: T.Y[0], max: T.YL, onChange: function () { draw(); } });
    var G = ["int", "cap", "cons", "mix"];
    if (!fig._hv || (fig._hv !== "world" && !T.chosen(fig._hv))) fig._hv = "world";
    function hash(s) { var h = 0; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973; return h / 9973; }
    function tabs() {
      var box = fig.querySelector(".ta-htabs");
      if (!box) { box = T.el("div", "ta-ctabs ta-htabs se-text"); box.setAttribute("role", "group"); fig.insertBefore(box, fig.querySelector(".cp-ftitle")); }
      box.textContent = "";
      ["world"].concat(T.st.cs).forEach(function (v) {
        var b = T.el("button", "ta-ctab"), col = v === "world" ? T.INK : T.ccol(v); b.type = "button";
        b.setAttribute("aria-pressed", String(v === fig._hv)); b.style.setProperty("--cc", col);
        if (v !== "world") { var sw = T.el("span", "ta-chip-sw"); sw.style.background = col; b.appendChild(sw); }
        var nm = T.el("span", null, v === "world" ? T.t("h_world") : T.cname(v)); nm.style.color = v === "world" ? T.INK : T.ink(col); b.appendChild(nm);
        b.addEventListener("click", function () { fig._hv = v; tabs(); draw(); });
        box.appendChild(b);
      });
    }
    tabs();
    function draw() {
      var v = fig._hv, y = tb.st.y;
      if (v === "world") { paint(y, null, null); return; }
      var im = T.imp && T.imp();   // Imports: the country's purchases (Thinh, 2026-12-11: "the same for imports")
      (im ? T.loadCI(v) : T.loadC(v)).then(function (cf) { if (fig._hv === v && tb.st.y === y && im === (T.imp && T.imp())) paint(y, v, cf, im); }).catch(function (e) { T.fail(fig, e); });
    }
    // the hover card (Thinh, 2026-12-11): the country's value (share of the world) and RCA, the same for the largest
    // exporter (buyer, with Imports) of the product, or for the second largest when the country itself is first; then
    // the world market's HHI. Peer numbers come from p/<hs4>.json or pi/<hs4>.json, loaded on first hover.
    var peer = {}, cur = null;
    function key(k, im) { return (im ? "i" : "e") + k; }
    function peers(k, im) { return (im ? T.loadKI(k) : T.loadK(k)).then(function (f) { peer[key(k, im)] = f || { y: {} }; }, function () { peer[key(k, im)] = { y: {} }; }); }
    function vs(x, s) { return T.usd(x) + " (" + T.t("h_ofw", { p: T.pct(s, 1) }) + ")"; }
    function card(d, iso, y, im) {
      if (!iso) return T.card({ h: T.pshort(d.k, 56) + " (HS " + d.k + ")", sw: T.CH(d.k), rows: [[T.t("h_hhi"), T.nf(d.h, 3)], [T.t("h_lead"), d.lead == null ? "–" : T.C.rows[d.lead][T.vi() ? 2 : 1] + " (" + T.pct(d.ls, 0) + ")"]], m: [T.t(d.g)] });
      var c = T.cname(iso), rows = [[T.t(im ? "h_vi" : "h_vx", { c: c }), vs(d.x, d.s)], [T.t(im ? "h_rcai" : "h_rcax", { c: c }), T.rca(d.rca)]];
      var f = peer[key(d.k, im)], m = [];
      if (f) {
        var list = ((f.y || {})[String(y)] || []).map(im ? T.irow : T.prow || function (r) { return { i: r[0], x: r[1], s: r[2], rca: r[3] }; });
        var first = list[0], o = first && first.i === iso ? list[1] : first, lab = first && first.i === iso ? (im ? "h_2i" : "h_2x") : (im ? "h_1i" : "h_1x");
        if (o) { var n = T.cname(o.i); rows.push([T.t(lab, { c: n }), vs(o.x, o.s)]); rows.push([T.t(im ? "h_rcai" : "h_rcax", { c: n }), T.rca(o.rca)]); }
      } else m.push(T.t(im ? "h_waiti" : "h_wait"));
      rows.push([T.t("h_hhiw"), T.nf(d.h, 3)]);
      if (im && d.sup) m.unshift(T.t("h_from", { s: T.cname(d.sup), p: T.pct(d.dep, 0), c: c }));
      m.push(T.t(d.g));
      return T.card({ h: T.pshort(d.k, 56) + " (HS " + d.k + ")", sw: T.CH(d.k), rows: rows, m: m });
    }
    function paint(y, iso, cf, im) {
      var j = yi(y), plot = T.plot(fig), W = plot.clientWidth, nar = T.narrow(W), ci = iso ? T.cix[iso] : -1, pts = [], mine;
      if (!iso) {
        T.P.rows.forEach(function (p, n) { var h = HH.hhi[n][j]; if (h != null && h > 0 && p[3]) pts.push({ k: p[0], g: p[3], h: h, lead: HH.lead[n][j], ls: HH.lead_s[n][j], u: hash(p[0]) }); });
      } else {
        (cf.y[String(y)] || []).map(im ? T.icrow : T.crow).forEach(function (r) {
          var n = T.kix[r.k], p = T.P.rows[n]; if (n == null || !(r.rca >= 1) || !p[3]) return;
          var h = HH.hhi[n][j]; if (h == null || !(h > 0)) return;
          pts.push({ k: r.k, g: p[3], h: h, lead: HH.lead[n][j], ls: HH.lead_s[n][j], u: hash(r.k), x: r.x, rca: r.rca, s: r.s, dep: r.dep, sup: r.sup });
        });
      }
      var med = {}; G.forEach(function (g) { med[g] = d3.median(pts.filter(function (d) { return d.g === g; }), function (d) { return d.h; }); });
      // rings: exports, the country is the world's largest seller; imports, one supplier gives half or more of its purchases
      mine = iso ? pts.filter(function (d) { return im ? d.dep >= 0.5 : d.lead === ci; }) : [];
      if (!iso) {
        T.title(fig, T.t("h_title", { y: y, a: T.nf(med.int, 3), b: T.nf(med.cons, 3) }));
        T.take(fig, T.t("h_takew", { y: y, n: pts.length }));
      } else {
        T.title(fig, pts.length ? T.t(im ? "h_titlei" : "h_titlec", { c: T.cname(iso), y: y, n: pts.length, a: med.int == null ? "–" : T.nf(med.int, 3), b: med.cons == null ? "–" : T.nf(med.cons, 3) }) : T.t("h_none", { c: T.cname(iso), y: y }));
        T.take(fig, T.t(im ? "h_takei" : "h_take", { c: T.cname(iso), n: mine.length, y: y, m: mine.filter(function (d) { return d.g === "int"; }).length }));
      }
      if (!pts.length) return;
      var m = { l: nar ? 8 : 150, r: 12, t: nar ? 22 : 8, b: 24 }, band = nar ? 112 : 86, H = m.t + band * G.length + m.b;
      var svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
      var lo = iso ? Math.min(0.02, d3.min(pts, function (d) { return d.h; }) * 0.9) : d3.min(pts, function (d) { return d.h; }) * 0.9;
      var x = d3.scaleLog().domain([lo, 1]).range([m.l, W - m.r]);
      svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).tickValues([0.01, 0.03, 0.1, 0.3, 1].filter(function (q) { return q >= x.domain()[0]; })).tickFormat(function (q) { return T.nf(q, q < 0.1 ? 2 : 1); })).call(axisStyle);
      plot.appendChild(T.el("p", "cp-note ta-axt", T.t("h_axis")));
      var rS = iso ? d3.scaleSqrt().domain([0, d3.max(pts, function (d) { return d.x; }) || 1]).range([1.6, nar ? 9 : 12]) : null;
      G.forEach(function (g, i) {
        var y0 = m.t + i * band;
        svg.append("text").attr("x", nar ? m.l : m.l - 10).attr("y", nar ? y0 - 6 : y0 + band / 2 + 4).attr("text-anchor", nar ? "start" : "end").attr("font-size", 12).attr("fill", T.INK).text(T.t(g));
        if (med[g] == null) return;
        svg.append("line").attr("x1", x(med[g])).attr("x2", x(med[g])).attr("y1", y0 + 4).attr("y2", y0 + band - (nar ? 26 : 10)).attr("stroke", T.INK).attr("stroke-width", 2);
        svg.append("text").attr("class", "halo").attr("x", x(med[g]) + 4).attr("y", y0 + 12).attr("font-size", 10).attr("fill", T.INK).text(T.t("h_med") + " " + T.nf(med[g], 3));
      });
      pts.forEach(function (d) { d.cx = x(d.h); d.cy = m.t + G.indexOf(d.g) * band + 18 + d.u * (band - (nar ? 44 : 30)); d.r = iso ? rS(d.x) : 1.9; });
      if (iso) pts.sort(function (a, b) { return b.r - a.r; });   // small dots on top of large ones
      svg.append("g").selectAll("circle").data(pts).join("circle").attr("cx", function (d) { return d.cx; }).attr("cy", function (d) { return d.cy; })
        .attr("r", function (d) { return d.r; }).attr("fill", function (d) { return T.CH(d.k); }).attr("opacity", iso ? 0.8 : 0.55).attr("stroke", iso ? T.PAPER : "none").attr("stroke-width", 0.6);
      if (iso) svg.append("g").selectAll("circle").data(mine).join("circle").attr("cx", function (d) { return d.cx; }).attr("cy", function (d) { return d.cy; })
        .attr("r", function (d) { return d.r + 2.5; }).attr("fill", "none").attr("stroke", T.ink(T.ccol(iso))).attr("stroke-width", 1.6);
      var del = d3.Delaunay.from(pts, function (d) { return d.cx; }, function (d) { return d.cy; }), hl = svg.append("circle").attr("r", 5).attr("fill", "none").attr("stroke", T.INK).attr("stroke-width", 2).attr("visibility", "hidden");
      svg.on("pointermove", function (ev) {
        var p = d3.pointer(ev), d = pts[del.find(p[0], p[1])];
        if (!d || Math.hypot(d.cx - p[0], d.cy - p[1]) > 14) { hl.attr("visibility", "hidden"); T.tip.hide(); return; }
        hl.attr("cx", d.cx).attr("cy", d.cy).attr("r", d.r + 3).attr("visibility", "visible");
        T.tip.show(ev, card(d, iso, y, im));
        if (iso && !peer[key(d.k, im)]) peers(d.k, im).then(function () { if (cur === d) T.tip.show(ev, card(d, iso, y, im)); });
        cur = d;
      }).on("pointerleave", function () { cur = null; hl.attr("visibility", "hidden"); T.tip.hide(); });
      T.key(plot, iso ? [{ k: "ring", c: T.ink(T.ccol(iso)), t: T.t(im ? "h_ringi" : "h_ring", { c: T.cname(iso) }) }, { k: "text", t: T.t(im ? "h_sizei" : "h_size", { c: T.cname(iso) }) }, { k: "text", t: T.t("h_dotcol") }]
        : [{ k: "text", t: T.t("h_dotcol") }]);
    }
    if (!fig._ht) {
      fig._ht = 1;
      T.on("cs", function () { if (fig._hv !== "world" && !T.chosen(fig._hv)) fig._hv = "world"; tabs(); draw(); });
      if (T.on && T.imp) T.on("tm", function () { if (fig._hv !== "world") T.whenSeen(fig, draw); });
    }
    draw();
  });

  // ------------------------------------------------------------------ 5. Fitness ranks (bump chart)
  T.mount("bump", ["fitness"], function (fig, FI) {
    onC(fig);
    if (T.onYear) T.onYear(fig, function () { fig._redraw(); });
    var plot = T.plot(fig), W = plot.clientWidth, nar = T.narrow(W), Y = T.Y, iso = T.st.c, yc = T.year ? T.year() : T.YL, jc = Y.indexOf(yc);
    var rk = {}; Y.forEach(function (y, j) { (FI.countries[String(y)] || []).forEach(function (r) { (rk[r[0]] = rk[r[0]] || [])[j] = r[2]; }); });
    var lastL = FI.countries[String(T.YL)], show = lastL.slice(0, nar ? 15 : 30).map(function (r) { return r[0]; });
    T.st.cs.forEach(function (c) { if (rk[c] && show.indexOf(c) < 0) show.push(c); });
    var n0 = (FI.countries[String(Y[0])] || []).length, n1 = (FI.countries[String(yc)] || lastL).length;
    var nTop = nar ? 15 : 30;
    T.title(fig, rk[iso] ? T.t("f_title", { y0: Y[0], y1: T.YL, c: T.cname(iso), n: nTop }) : T.t("f_title0", { y0: Y[0], y1: T.YL, n: nTop }));
    T.take(fig, T.st.cs.map(function (c) { return rk[c] ? T.t("f_take", { c: T.cname(c), a: rk[c][0] || "–", n: n0, b: rk[c][jc] || "–", m: n1, y0: Y[0], y1: yc }) : T.cname(c) + ": " + T.t("f_none"); }).join(" "));
    var maxR = d3.max(show, function (c) { return d3.max(rk[c].filter(Boolean)); });
    var m = { l: 30, r: nar ? 118 : 140, t: 10, b: 24 }, H = Math.max(320, Math.min(maxR, 70) * (nar ? 9 : 11) + m.t + m.b);
    var svg = T.svg(plot, W, H, fig.querySelector(".cp-ftitle").textContent);
    var x = d3.scaleLinear().domain([Y[0], T.YL]).range([m.l, W - m.r]), yS = d3.scaleLinear().domain([1, Math.min(maxR, 70)]).range([m.t, H - m.b]);
    svg.append("g").attr("transform", "translate(0," + (H - m.b + 6) + ")").call(d3.axisBottom(x).tickValues(Y.filter(function (y, i) { return !nar || i % 3 === 0 || y === T.YL; })).tickFormat(String).tickSize(0)).call(axisStyle).call(function (g) { g.select(".domain").remove(); });
    svg.append("g").attr("transform", "translate(" + (m.l - 6) + ",0)").call(d3.axisLeft(yS).tickValues([1, 10, 20, 30, 40, 50, 60, 70].filter(function (v) { return v <= yS.domain()[1]; })).tickSize(0)).call(axisStyle).call(function (g) { g.select(".domain").remove(); });
    function on(c) { return T.inFocus(c); }   // the chosen countries and any country clicked into focus
    function colr(c) { return on(c) ? T.ccol(c) : GREY; }
    var line = d3.line().defined(function (d) { return d.r != null && d.r <= yS.domain()[1]; }).x(function (d) { return x(d.y); }).y(function (d) { return yS(d.r); });
    if (jc >= 0) svg.append("line").attr("x1", x(yc)).attr("x2", x(yc)).attr("y1", m.t - 4).attr("y2", H - m.b + 2).attr("stroke", T.INK).attr("stroke-opacity", 0.45).attr("stroke-width", 1.5);
    var order = show.slice().sort(function (a, b) { return on(a) - on(b); });
    var g = svg.append("g").selectAll("g").data(order).join("g").attr("class", "ta-bump");
    g.append("path").attr("fill", "none").attr("stroke", colr).attr("stroke-width", function (c) { return on(c) ? 2.75 : 1.25; }).attr("opacity", function (c) { return on(c) ? 1 : 0.5; })
      .attr("d", function (c) { return line(Y.map(function (y, j) { return { y: y, r: rk[c][j] }; })); });
    g.append("path").attr("fill", "none").attr("stroke", "transparent").attr("stroke-width", 10).attr("d", function (c) { return line(Y.map(function (y, j) { return { y: y, r: rk[c][j] }; })); });
    var labs = show.filter(function (c) { return rk[c][Y.length - 1] != null && rk[c][Y.length - 1] <= yS.domain()[1]; }).map(function (c) { return { c: c, y: yS(rk[c][Y.length - 1]) }; });
    T.spread(labs, nar ? 9 : 11, m.t, H - m.b);
    svg.append("g").selectAll("text").data(labs).join("text").attr("x", W - m.r + 6).attr("y", function (d) { return d.ly + 4; }).attr("font-size", nar ? 9.5 : 11)
      .attr("fill", function (d) { return on(d.c) ? T.ink(T.ccol(d.c)) : T.MUTED; }).attr("font-weight", function (d) { return on(d.c) ? 600 : 400; })
      .style("cursor", "pointer").on("click", function (ev, d) { T.toggleFocus(d.c); })
      .text(function (d) { return rk[d.c][Y.length - 1] + " " + T.cname(d.c); });
    g.on("pointerenter pointermove", function (ev, c) {
      d3.select(this).raise().select("path").attr("stroke", T.ccol(c)).attr("stroke-width", 2.75).attr("opacity", 1);
      var j = Math.max(0, Math.min(Y.length - 1, Math.round(x.invert(d3.pointer(ev, svg.node())[0]) - Y[0])));
      T.tip.show(ev, T.card({ h: T.cname(c) + " · " + Y[j], rows: [[T.t("f_rank"), rk[c][j] ? T.t("f_of", { r: rk[c][j], n: (FI.countries[String(Y[j])] || []).length }) : T.t("f_none")]] }));
    }).on("pointerleave", function (ev, c) { d3.select(this).select("path").attr("stroke", colr(c)).attr("stroke-width", on(c) ? 2.75 : 1.25).attr("opacity", on(c) ? 1 : 0.5); T.tip.hide(); })
      .style("cursor", "pointer").on("click", function (ev, c) { T.toggleFocus(c); });
    T.key(plot, [{ k: "text", t: T.t("focus_h") }]);
  });

  // ------------------------------------------------------------------ 6. Fitness and number of RCA products, two panels
  T.mount("traj", [], function (fig) {
    onC(fig);
    if (T.onYear) T.onYear(fig, function () { fig._redraw(); });
    // every chosen country in its colour; with only one chosen, four neighbours of the region are drawn beside it
    var iso = T.st.c, Y = T.Y, yc = T.year ? T.year() : T.YL, jc = Y.indexOf(yc), sel = T.st.cs.slice();
    var peers = T.st.cs.length > 1 ? [] : ["THA", "MYS", "IDN", "CHN", "IND", "MEX"].filter(function (c) { return sel.indexOf(c) < 0; }).slice(0, 4);
    var all = sel.concat(peers), col = {};
    all.forEach(function (c) { col[c] = T.ccol(c); });
    var rk = T.C.rankF[iso] || [], nr = T.C.n_rca1[iso] || [];
    T.title(fig, rk.some(Boolean) ? T.t("t_title", { c: T.cname(iso), a: rk[0] || "–", y0: Y[0], b: rk[jc] || "–", y1: yc }) : T.cname(iso) + ": " + T.t("f_none"));
    T.take(fig, sel.map(function (c) { var n = T.C.n_rca1[c] || []; return T.t("t_take", { c: T.cname(c), a: n[0] == null ? "–" : T.nf(n[0], 0), y0: Y[0], b: n[jc] == null ? "–" : T.nf(n[jc], 0), y1: yc }); }).join(" "));
    var plot = T.plot(fig), W = plot.clientWidth, two = W >= 640, pw = two ? Math.floor((W - 16) / 2) : W, H = 260;
    [["logF", T.t("t_lf"), 2], ["n_rca1", T.t("t_nr"), 0]].forEach(function (P, pi) {
      var box = T.el("div", "ta-panel"); box.style.display = two ? "inline-block" : "block"; box.style.width = pw + "px"; if (two && pi) box.style.marginLeft = "16px";
      plot.appendChild(box);
      box.appendChild(T.el("p", "ta-ptitle", P[1]));
      var src = T.C[P[0]], m = { l: 44, r: 70, t: 8, b: 24 };
      var vals = [].concat.apply([], all.map(function (c) { return (src[c] || []).filter(function (v) { return v != null; }); }));
      var svg = T.svg(box, pw, H, P[1]);
      var x = d3.scaleLinear().domain([Y[0], T.YL]).range([m.l, pw - m.r]), yS = d3.scaleLinear().domain(d3.extent(vals.length ? vals : [0, 1])).nice().range([H - m.b, m.t]);
      svg.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(yS).ticks(5).tickSize(-(pw - m.l - m.r)).tickFormat(function (v) { return T.nf(v, P[2] ? 1 : 0); })).call(axisStyle).call(function (g) { g.select(".domain").remove(); });
      svg.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(x).ticks(4).tickFormat(String).tickSize(3)).call(axisStyle);
      var labs = [];
      if (jc >= 0) svg.append("line").attr("x1", x(yc)).attr("x2", x(yc)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("stroke-opacity", 0.45).attr("stroke-width", 1.5);
      all.slice().reverse().forEach(function (c) {
        var v = src[c]; if (!v) return;
        var pts = Y.map(function (y, j) { return { y: y, v: v[j] }; });
        svg.append("path").datum(pts).attr("fill", "none").attr("stroke", col[c]).attr("stroke-width", sel.indexOf(c) >= 0 ? 2.5 : 1.5).attr("stroke-dasharray", sel.indexOf(c) >= 0 ? null : "4 3")
          .attr("d", d3.line().defined(function (d) { return d.v != null; }).x(function (d) { return x(d.y); }).y(function (d) { return yS(d.v); }));
        var dots = svg.append("g").selectAll("circle").data(pts.filter(function (d) { return d.v != null; })).join("circle").attr("cx", function (d) { return x(d.y); }).attr("cy", function (d) { return yS(d.v); })
          .attr("r", 3).attr("fill", col[c]).attr("stroke", T.PAPER);
        T.hover(dots, function (d) { return T.card({ h: T.cname(c) + " · " + d.y, sw: col[c], rows: [[P[1] + ":", T.nf(d.v, P[2])]] }); });
        var lv = v[Y.length - 1]; if (lv != null) labs.push({ c: c, y: yS(lv) });
      });
      T.spread(labs, 13, m.t, H - m.b);
      svg.append("g").selectAll("text").data(labs).join("text").attr("x", pw - m.r + 6).attr("y", function (d) { return d.ly + 4; }).attr("font-size", 11).attr("fill", function (d) { return T.ink(col[d.c]); }).attr("font-weight", function (d) { return sel.indexOf(d.c) >= 0 ? 600 : 400; }).text(function (d) { return T.cname(d.c); });
    });
  });
})();
