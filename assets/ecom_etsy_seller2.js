/* E-commerce atlas, Seller insights tab, part two: S5 seller countries (map and table), S6 shop size (Lorenz curve),
   S7 unhappy-buyer themes. Needs ecom_core.js, ecom_seller.js (helpers in EC.sx) and D3 7.9.0. Descriptive wording only. */
(function () {
  "use strict";
  var EC = window.EC, d3 = window.d3, X = EC && EC.sx;
  if (!EC || !d3 || !X) return;
  var INK = X.INK, MUTED = X.MUTED, RULE = X.RULE, PAPER = X.PAPER, GREY = X.GREY, RAMP = X.RAMP, LAND = "#ebe8df";
  var T = X.T, ph = X.ph, pct0 = X.pct0, mk = X.mk, tx = X.tx, ln = X.ln, sub = X.sub, figure = X.figure, sellerOnly = X.sellerOnly;
  var MIN_LOW = 100, MIN_SHOPS = 100, TOP_ROWS = 20;

  EC.add({
    s5_list: "Listings", s5_shops: "Shops", s5_med: "Median price", s5_pos: "Median search position", s5_pval: "top {p}", s5_country: "Country",
    s5_all: "Show all {n} countries", s5_less: "Show fewer", s5_grey: "Grey: fewer than {n} listings, so medians rest on few listings.",
    s5_size: "Circle area: listings", s5_vn: "Vietnam ringed", s5_fewk: "grey: few listings",
    s5_take: "{a} accounts for {sa} of listings with a known seller country, then {b} ({sb}) and {c} ({sc}).",
    s5_take2: " Vietnam has {n} listings from {k} shops, with a median price of {p}.",
    s5_note: "All search terms together; the map does not follow the chosen term. Country is where the listing ships from, else the shop's location; {u} listings without a known country are left out. Circles are shown for countries with at least {dn} listings. A small search position means the typical listing sits near the top of its term's results.",
    s6_x: "Shops, from smallest to largest (share)", s6_y: "Cumulative share of lifetime sales", s6_l1: "Top {p} of shops", s6_l2: "hold {s} of sales",
    s6_hx: "Smallest shops", s6_hy: "Their share of lifetime sales", s6_diag: "equality", s6_tab: "Typical shop sizes", s6_pc: "Percentile of shops",
    s6_act: "Active listings", s6_sales: "Lifetime sales",
    s6_take: "The top {p1} of shops hold {a} of lifetime sales and the top {p2} hold {b} (Gini {g}). Shops enter through search results, so large shops are over-represented; sales are lifetime totals.",
    s6_note: "{n} shops in the data, ordered by lifetime sales (transaction_sold_count) as shown on their Etsy pages. Percentiles are across shops.",
    s7_rate: "Star ratings of all reviews in the data", s7_low: "One- and two-star reviews with text, by theme", s7_star: "{n} stars", s7_star1: "{n} star",
    s7_n: "{n} reviews", s7_take: "{s5} of the {n} reviews in the data are five-star. Among the {m} one- and two-star reviews with text, {a} is mentioned in {sa} and {b} in {sb}.",
    s7_note: "A review can count in more than one theme; the shares are of one- and two-star reviews with text. Themes are keyword rules in English, German and French. Shipping or delay: ship, deliver, arrive, late, delay, tracking, customs, Lieferung, livraison. Size or fit: size, fit, too small, too big, Größe, taille. Quality or broken: quality, cheap, broke, damaged, defect, Qualität, cassé. Not as described or wrong item: not as described, wrong, different, falsch, pas conforme. Seller communication: seller, reply, message, refund, Verkäufer, vendeur, remboursement. Other means no rule matched. Reviews cover a small, non-random slice: listings with reviews are {sp} of the panel's listings, and {s5} of reviews are five-star. Counts only, no review text is shown."
  }, {
    s5_list: "Tin đăng", s5_shops: "Cửa hàng", s5_med: "Giá trung vị", s5_pos: "Vị trí tìm kiếm trung vị", s5_pval: "{p} đầu", s5_country: "Quốc gia",
    s5_all: "Hiện cả {n} quốc gia", s5_less: "Thu gọn", s5_grey: "Màu xám: dưới {n} tin đăng, nên giá trung vị dựa trên ít tin.",
    s5_size: "Diện tích hình tròn: số tin đăng", s5_vn: "Việt Nam có vòng viền", s5_fewk: "xám: ít tin đăng",
    s5_take: "{a} chiếm {sa} số tin đăng có quốc gia người bán xác định, tiếp theo là {b} ({sb}) và {c} ({sc}).",
    s5_take2: " Việt Nam có {n} tin đăng từ {k} cửa hàng, giá trung vị {p}.",
    s5_note: "Gộp mọi từ khóa tìm kiếm; bản đồ không đổi theo từ khóa đã chọn. Quốc gia là nơi tin đăng gửi hàng đi, nếu không có thì là nơi đặt cửa hàng; {u} tin không rõ quốc gia bị loại. Hình tròn chỉ vẽ cho quốc gia có ít nhất {dn} tin đăng. Vị trí tìm kiếm nhỏ nghĩa là tin điển hình nằm gần đầu kết quả của từ khóa đó.",
    s6_x: "Cửa hàng, từ nhỏ nhất đến lớn nhất (tỷ lệ)", s6_y: "Tỷ lệ tích lũy trong tổng doanh số", s6_l1: "{p} cửa hàng lớn nhất", s6_l2: "nắm {s} doanh số",
    s6_hx: "Các cửa hàng nhỏ nhất", s6_hy: "Phần của họ trong doanh số tích lũy", s6_diag: "bình đẳng", s6_tab: "Quy mô cửa hàng điển hình", s6_pc: "Phân vị của cửa hàng",
    s6_act: "Tin đang bán", s6_sales: "Doanh số tích lũy",
    s6_take: "{p1} cửa hàng lớn nhất nắm {a} doanh số tích lũy và {p2} lớn nhất nắm {b} (hệ số Gini {g}). Cửa hàng vào dữ liệu qua kết quả tìm kiếm nên cửa hàng lớn được đại diện quá mức; doanh số là tổng từ trước đến nay.",
    s6_note: "{n} cửa hàng trong dữ liệu, xếp theo doanh số tích lũy (transaction_sold_count) hiển thị trên trang Etsy của họ. Các phân vị tính trên các cửa hàng.",
    s7_rate: "Điểm sao của mọi đánh giá trong dữ liệu", s7_low: "Đánh giá một và hai sao có nội dung, theo chủ đề", s7_star: "{n} sao", s7_star1: "{n} sao",
    s7_n: "{n} đánh giá", s7_take: "{s5} trong {n} đánh giá của dữ liệu là năm sao. Trong {m} đánh giá một và hai sao có nội dung, “{a}” được nhắc ở {sa} và “{b}” ở {sb}.",
    s7_note: "Một đánh giá có thể thuộc nhiều chủ đề; tỷ lệ tính trên các đánh giá một và hai sao có nội dung. Chủ đề là các quy tắc từ khóa bằng tiếng Anh, Đức và Pháp. Giao hàng hoặc chậm trễ: ship, deliver, arrive, late, delay, tracking, customs, Lieferung, livraison. Kích cỡ hoặc vừa vặn: size, fit, too small, too big, Größe, taille. Chất lượng hoặc hỏng: quality, cheap, broke, damaged, defect, Qualität, cassé. Không như mô tả hoặc sai hàng: not as described, wrong, different, falsch, pas conforme. Liên lạc với người bán: seller, reply, message, refund, Verkäufer, vendeur, remboursement. Khác nghĩa là không quy tắc nào khớp. Đánh giá chỉ phủ một lát cắt nhỏ, không ngẫu nhiên: tin có đánh giá chiếm {sp} số tin của mẫu, và {s5} đánh giá là năm sao. Chỉ có số đếm, không hiển thị nội dung đánh giá."
  });

  // ------------------------------------------------------------------ S5 map of seller countries
  var landP = null;
  function land() {
    if (!landP) landP = fetch((EC.D.indexOf("/E-commerce/") === 0 ? "/buiducthinh4869.github.io/" : "") + "assets/data/globe/land.json").then(function (r) { if (!r.ok) throw new Error("land"); return r.json(); });
    landP.catch(function () { landP = null; });
    return landP;
  }
  var showAll = false;
  function drawS5(P) {
    var th = EC.meta.thresholds, w = P.w, phn = ph(), cs = EC.countries.filter(function (c) { return c.lon != null && c.listings >= th.dot_n; });
    var solid = cs.filter(function (c) { return c.listings >= th.grey_below; }), col = d3.scaleQuantile(solid.map(function (c) { return c.median_usd; }), RAMP);
    function fill(c) { return c.listings < th.grey_below ? GREY : col(c.median_usd); }
    function posTxt(c) { return c.n_pos >= th.dot_n && c.median_pos != null ? EC.t("s5_pval", { p: pct0(c.median_pos) }) : "–"; }
    function cardOf(c) {
      return { h: EC.cname(c.iso2), rows: [[EC.t("s5_list"), EC.nf(c.listings)], [EC.t("s5_shops"), EC.nf(c.shops)], [EC.t("s5_med"), EC.usd(c.median_usd)], [EC.t("s5_pos"), posTxt(c)]],
        m: c.listings < th.grey_below ? [EC.t("s5_grey", { n: EC.nf(th.grey_below) })] : [] };
    }
    var labs = cs.slice(0, phn ? 3 : 6).map(function (c) { return c.iso2; }); if (labs.indexOf("VN") < 0 && EC.cByIso.VN) labs.push("VN");
    var vn = EC.cByIso.VN, is3d = EC.map3d && EC.map3d(P.plot, { cs: cs, fill: fill, card: cardOf, labels: labs });
    if (!is3d) {
    var proj = d3.geoEqualEarth().fitWidth(w, { type: "Sphere" }), yt = proj([0, 83])[1], yb = proj([0, -57])[1], tr = proj.translate();
    proj.translate([tr[0], tr[1] - yt + 6]);
    var h = Math.ceil(yb - yt + 12), svg = mk(P.plot, w, h, EC.t("s5_size"));
    svg.append("path").attr("d", d3.geoPath(proj)(P.land)).attr("fill", LAND);
    var rmax = phn ? 16 : 34, r = d3.scaleSqrt([0, d3.max(cs, function (c) { return c.listings; })], [0, rmax]);
    var rad = function (c) { return Math.max(1.8, r(c.listings)); };
    var dots = svg.selectAll("circle.c").data(cs.slice().sort(function (a, b) { return b.listings - a.listings; })).enter().append("circle").attr("class", "c")
      .attr("cx", function (c) { return proj([c.lon, c.lat])[0]; }).attr("cy", function (c) { return proj([c.lon, c.lat])[1]; }).attr("r", rad)
      .attr("fill", fill).attr("fill-opacity", 0.88).attr("stroke", PAPER).attr("stroke-width", 0.8);
    EC.hover(dots, cardOf);
    if (vn && vn.lon != null && vn.listings >= th.dot_n) {
      var p = proj([vn.lon, vn.lat]);
      svg.append("circle").attr("cx", p[0]).attr("cy", p[1]).attr("r", rad(vn) + 2.5).attr("fill", "none").attr("stroke", INK).attr("stroke-width", 1.5).attr("pointer-events", "none");
      tx(svg, p[0] + rad(vn) + 6, p[1] + 14, EC.cname("VN"), { c: INK, w: 500, halo: 1 });
    }
    (phn ? [] : cs.slice(0, 2)).forEach(function (c) {
      var p = proj([c.lon, c.lat]); tx(svg, p[0] - rad(c) - 4, p[1] - (c.iso2 === "US" ? 0 : 6), EC.cname(c.iso2), { a: "end", c: INK, halo: 1 });
    });
    }
    // key
    var kh = 60, key = mk(P.plot, w, kh, ""), sw = phn ? 32 : 54, q = col.quantiles(), k0 = 2;
    RAMP.forEach(function (c, i) { key.append("rect").attr("x", k0 + i * sw).attr("y", 4).attr("width", sw - 1).attr("height", 8).attr("fill", c); });
    q.forEach(function (v, i) { if (!phn || i % 2 === 1) tx(key, k0 + (i + 1) * sw - 0.5, 26, EC.usd(v, 0), { a: "middle" }); });
    tx(key, k0, 40, EC.t("s5_med"));
    var gx = k0 + RAMP.length * sw + 10;
    key.append("rect").attr("x", gx).attr("y", 4).attr("width", sw - 1).attr("height", 8).attr("fill", GREY);
    tx(key, gx, 26, EC.t("s5_fewk"));
    if (!is3d) tx(key, k0, 56, EC.t("s5_size") + " · " + EC.t("s5_vn"));
    // table
    var box = EC.el("div", "ec-tabwrap"); P.plot.appendChild(box);
    function fillTable() {
      box.textContent = "";
      var rows = showAll ? cs : cs.slice(0, TOP_ROWS), tb = EC.el("table", "ec-tab"), hd = EC.el("tr");
      [EC.t("s5_country"), EC.t("s5_list"), EC.t("s5_shops"), EC.t("s5_med"), EC.t("s5_pos")].forEach(function (s, i) { var c = EC.el("th", i ? "n" : null, s); c.scope = "col"; hd.appendChild(c); });
      var th0 = EC.el("thead"); th0.appendChild(hd); tb.appendChild(th0);
      var body = EC.el("tbody");
      rows.forEach(function (c) {
        var tr0 = EC.el("tr", c.listings < th.grey_below ? "ec-grey" : null);
        [EC.cname(c.iso2), EC.nf(c.listings), EC.nf(c.shops), EC.usd(c.median_usd), posTxt(c)].forEach(function (s, i) { tr0.appendChild(EC.el("td", i ? "n" : null, s)); });
        body.appendChild(tr0);
      });
      tb.appendChild(body); box.appendChild(tb);
      if (cs.length > TOP_ROWS) {
        var b = EC.el("button", "ec-more", showAll ? EC.t("s5_less") : EC.t("s5_all", { n: EC.nf(cs.length) })); b.type = "button";
        b.onclick = function () { showAll = !showAll; fillTable(); }; box.appendChild(b);
      }
      if (rows.some(function (c) { return c.listings < th.grey_below; })) box.appendChild(EC.el("p", "ec-grey-note", EC.t("s5_grey", { n: EC.nf(th.grey_below) })));
    }
    fillTable();
    var tot = d3.sum(EC.countries, function (c) { return c.listings; }), a = cs[0], b = cs[1], c3 = cs[2];
    var take = EC.t("s5_take", { a: EC.cname(a.iso2), sa: pct0(a.listings / tot), b: EC.cname(b.iso2), sb: pct0(b.listings / tot), c: EC.cname(c3.iso2), sc: pct0(c3.listings / tot) });
    if (vn && vn.listings >= th.dot_n) take += EC.t("s5_take2", { n: EC.nf(vn.listings), k: EC.nf(vn.shops), p: EC.usd(vn.median_usd) });
    return { take: take, note: EC.t("s5_note", { u: EC.nf(EC.meta.counts.country_unknown), dn: EC.nf(th.dot_n) }) };
  }

  // ------------------------------------------------------------------ S6 Lorenz curve
  function drawS6(P) {
    var D = P.D.s6, box = EC.el("div", "ec-s6"), a = EC.el("div", "ec-s6a"), b = EC.el("div", "ec-s6b");
    box.appendChild(a); box.appendChild(b); P.plot.appendChild(box);
    var w = Math.max(240, Math.min(a.clientWidth || P.w, 440)), phn = ph(), h = Math.round(w * (phn ? 0.9 : 0.8)), m = { l: 38, r: 12, t: 22, b: 36 };
    var svg = mk(a, w, h, EC.t("s6_y")), x = d3.scaleLinear([0, 100], [m.l, w - m.r]), y = d3.scaleLinear([0, 1], [h - m.b, m.t]), L = D.lorenz;
    [0, 25, 50, 75, 100].forEach(function (v) {
      ln(svg, m.l, y(v / 100), w - m.r, y(v / 100), RULE, 0.7); tx(svg, m.l - 5, y(v / 100) + 4, pct0(v / 100), { a: "end" });
      tx(svg, x(v), h - m.b + 14, pct0(v / 100), { a: "middle" });
    });
    tx(svg, m.l, 10, EC.t("s6_y")); tx(svg, (m.l + w - m.r) / 2, h - 5, EC.t("s6_x"), { a: "middle" });
    svg.append("path").attr("d", d3.area().x(function (p) { return x(p[0]); }).y0(function (p) { return y(p[0] / 100); }).y1(function (p) { return y(p[1]); })(L)).attr("fill", "#efece3");
    ln(svg, x(0), y(0), x(100), y(1), MUTED, 1, "4 3");
    svg.append("path").attr("d", d3.line().x(function (p) { return x(p[0]); }).y(function (p) { return y(p[1]); })(L)).attr("fill", "none").attr("stroke", INK).attr("stroke-width", 1.6);
    [[99, 0.01, D.top1], [90, 0.1, D.top10]].forEach(function (q) {
      var p = L[q[0]], px = x(p[0]), py = y(p[1]);
      svg.append("circle").attr("cx", px).attr("cy", py).attr("r", 3.8).attr("fill", INK);
      tx(svg, px - 7, py - 20, EC.t("s6_l1", { p: pct0(q[1]) }), { a: "end", c: INK, halo: 1 });
      tx(svg, px - 7, py - 7, EC.t("s6_l2", { s: pct0(q[2]) }), { a: "end", c: INK, halo: 1 });
    });
    var cur = ln(svg, 0, m.t, 0, h - m.b, INK, 0.7).style("display", "none");
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b).attr("fill", "transparent")
      .on("pointermove pointerenter", function (ev) {
        var k = Math.max(0, Math.min(100, Math.round(x.invert(d3.pointer(ev)[0])))); cur.style("display", null).attr("x1", x(k)).attr("x2", x(k));
        EC.tip.show(ev, EC.tcard({ h: EC.t("s6_hx") + " " + pct0(k / 100), rows: [[EC.t("s6_hy"), EC.pct(L[k][1], 1)]] }));
      }).on("pointerleave", function () { cur.style("display", "none"); EC.tip.hide(); });
    sub(b, EC.t("s6_tab"));
    var tb = EC.el("table", "ec-tab"), hd = EC.el("tr");
    [EC.t("s6_pc"), EC.t("s6_act"), EC.t("s6_sales")].forEach(function (s, i) { var c = EC.el("th", i ? "n" : null, s); c.scope = "col"; hd.appendChild(c); });
    var th0 = EC.el("thead"); th0.appendChild(hd); tb.appendChild(th0); var body = EC.el("tbody");
    D.qs.forEach(function (q, i) {
      var r = EC.el("tr");
      [EC.t("pth", { n: q }), EC.nf(D.q_active[i]), EC.nf(D.q_sales[i])].forEach(function (s, j) { r.appendChild(EC.el("td", j ? "n" : null, s)); });
      body.appendChild(r);
    });
    tb.appendChild(body); b.appendChild(tb);
    var take = D.n_shops >= MIN_SHOPS ? EC.t("s6_take", { p1: pct0(0.01), a: pct0(D.top1), p2: pct0(0.1), b: pct0(D.top10), g: EC.nf(D.gini, 2) }) : "";
    return { take: take, note: EC.t("s6_note", { n: EC.nf(D.n_shops) }) };
  }

  // ------------------------------------------------------------------ S7 ratings and themes
  function drawS7(P) {
    var D = P.D.s7, w = P.w, tot = d3.sum(D.ratings, function (r) { return r[1]; }), phn = ph();
    sub(P.plot, EC.t("s7_rate") + " (" + EC.t("s7_n", { n: EC.nf(D.n_reviews) }) + ")");
    var rh = 24, vw = phn ? 100 : 130, lw = 56, h = D.ratings.length * rh + 4, svg = mk(P.plot, w, h, EC.t("s7_rate")), bw = w - lw - vw - 6;
    var mx = d3.max(D.ratings, function (r) { return r[1]; }), x = d3.scaleLinear([0, mx], [0, bw]);
    var rt = D.ratings.slice().sort(function (a, b) { return b[0] - a[0]; });
    rt.forEach(function (r, i) {
      var yy = i * rh + 2;
      tx(svg, lw - 8, yy + 15, EC.t(r[0] === 1 ? "s7_star1" : "s7_star", { n: r[0] }), { a: "end", c: INK });
      svg.append("rect").attr("x", lw).attr("y", yy + 6).attr("width", Math.max(1, x(r[1]))).attr("height", 10).attr("fill", r[0] <= 2 ? "#ad7a45" : GREY);
      tx(svg, w, yy + 15, EC.nf(r[1]) + " · " + EC.pct(r[1] / tot, r[1] / tot < 0.1 ? 1 : 0), { a: "end", c: INK });
    });
    var hit = svg.selectAll("rect.q").data(rt).enter().append("rect").attr("class", "q").attr("x", 0).attr("y", function (_, i) { return i * rh + 2; }).attr("width", w).attr("height", rh).attr("fill", "transparent");
    EC.hover(hit, function (r) { return { h: EC.t(r[0] === 1 ? "s7_star1" : "s7_star", { n: r[0] }), rows: [[EC.t("rv_l"), EC.nf(r[1])], [EC.t("share_l"), EC.pct(r[1] / tot, 1)]] }; });
    var sp = EC.el("div", "ec-gap"); P.plot.appendChild(sp);
    sub(P.plot, EC.t("s7_low") + " (" + EC.t("s7_n", { n: EC.nf(D.n_low_text) }) + ")");
    var th = D.themes.filter(function (a) { return a.id !== "other"; }).sort(function (a, b) { return b.n - a.n; }).concat(D.themes.filter(function (a) { return a.id === "other"; }));
    var rh2 = 36, h2 = th.length * rh2 + 2, s2 = mk(P.plot, w, h2, EC.t("s7_low")), x2 = d3.scaleLinear([0, d3.max(th, function (a) { return a.n; }) / D.n_low_text], [0, w]);
    th.forEach(function (a, i) {
      var yy = i * rh2, lab = EC.vi() ? a.vi : a.en, s = a.n / D.n_low_text;
      tx(s2, 0, yy + 13, lab, { c: INK });
      tx(s2, w, yy + 13, EC.nf(a.n) + " · " + pct0(s), { a: "end", c: INK });
      s2.append("rect").attr("x", 0).attr("y", yy + 19).attr("width", Math.max(1, x2(s))).attr("height", 8).attr("fill", a.id === "other" ? GREY : "#ad7a45");
    });
    var hit2 = s2.selectAll("rect.q").data(th).enter().append("rect").attr("class", "q").attr("x", 0).attr("y", function (_, i) { return i * rh2; }).attr("width", w).attr("height", rh2).attr("fill", "transparent");
    EC.hover(hit2, function (a) { return { h: EC.vi() ? a.vi : a.en, rows: [[EC.t("rv_l"), EC.nf(a.n)], [EC.t("share_l"), EC.pct(a.n / D.n_low_text, 1)]], m: [EC.t("s7_low")] }; });
    var top2 = th.filter(function (a) { return a.id !== "other"; }), take = "";
    if (D.n_low_text >= MIN_LOW && top2.length > 1)
      take = EC.t("s7_take", { s5: pct0(D.share5), n: EC.nf(D.n_reviews), m: EC.nf(D.n_low_text), a: (EC.vi() ? top2[0].vi : top2[0].en).toLowerCase(), sa: pct0(top2[0].n / D.n_low_text), b: (EC.vi() ? top2[1].vi : top2[1].en).toLowerCase(), sb: pct0(top2[1].n / D.n_low_text) });
    return { take: take, note: EC.t("s7_note", { sp: EC.pct(D.share_panel, 1), s5: pct0(D.share5) }) };
  }

  // ------------------------------------------------------------------ wiring
  figure("s5", function () { return Promise.all([EC.core(), land()]).then(function (a) { return { land: a[1] }; }); },
    function (P) { P.land = P.D.land; return drawS5(P); }, false);
  figure("s6", sellerOnly, drawS6, false);
  figure("s7", sellerOnly, drawS7, false);
})();
