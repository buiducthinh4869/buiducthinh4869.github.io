/* E-commerce atlas, chapter "Tiki and Lazada": seller figures V4 (Tiki delivery), V5 (origin and shop place) and V6 (price
   distribution of the chosen search term on each platform). Data: seller.json, lanes.json through ecom_vn_page.js. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN;
  if (!E || !V || !V.reg) return;
  var H48 = 48, INK = "#23272b", MUT = "#6b6f72", RULE = "#e4e1d8";
  E.add({
    v4_x: "hours from the search to the fastest delivery", v4_y: "share of items", v4_p10: "tenth percentile", v4_p50: "median", v4_p90: "ninetieth percentile",
    v4_card_h: "Hours", v4_card_s: "Share of items with a delivery time", v4_route: "How orders are routed", v4_tn: "TikiNow delivery",
    r_same_province: "Same province", r_hn_hcm: "Hanoi to Ho Chi Minh City", r_same_region: "Same region", r_far_region: "Far region", r_near_region: "Near region", r_missing: "Not shown",
    v4_take: "Of the {nh} Tiki items that show a delivery time, {w48} are promised within {h48} hours. The median is {p50} hours ({d} days); the tenth to the ninetieth percentile runs from {p10} to {p90} hours. TikiNow delivery covers {tn} of the {n} items, and {r1} of them route within one province.",
    v4_note: "The time is the date and hour of the fastest delivery Tiki shows for the collector's address, counted from the moment of the search. It is a promise shown on the search page, not a measured delivery. {h} of items show a time.",
    v5_tk: "Tiki: origin shown on the item", v5_lz: "Lazada: place shown for the shop", v5_other: "Other places", v5_none: "Not shown", v5_n: "Items", v5_sh: "Share",
    v5_take: "On Tiki, {a} of items show {an} as origin and {b} show {bn}; {imp} carry the imported flag. On Lazada, {la} of items have a shop in {lan}, {lb} in {lbn} and {lc} in {lcn}.",
    v5_note: "Origin and shop place are what each platform displays, not a customs record. In the category sample {ic} of Tiki items carry the imported flag. Shop places are not shown for {ln} of Lazada items.",
    v6_dong: "dong", v6_p10: "tenth", v6_p50: "median", v6_p90: "ninetieth", v6_few: "{n} items: not enough to draw a shape", v6_med: "{n} items: median only", v6_ax: "price in US$ (log scale)",
    v6_card_n: "Items", v6_card_m: "Median", v6_card_q: "Middle half", v6_card_t: "Tenth to ninetieth percentile", v6_card_s: "Spread (ninetieth ÷ tenth)",
    v6_take: "For {t}, the median price is {a} on Lazada and {b} on Tiki; the middle half of items lies between {al} and {ah} on Lazada and between {bl} and {bh} on Tiki.",
    v6_note: "Items under one search term are different goods, so the spread mixes goods as well as prices. Shapes are drawn without the cheapest and dearest hundredth. Rate: {r} dong per US$."
  }, {
    v4_x: "số giờ từ lúc tìm kiếm đến lúc giao nhanh nhất", v4_y: "tỷ lệ sản phẩm", v4_p10: "phân vị thứ mười", v4_p50: "trung vị", v4_p90: "phân vị thứ chín mươi",
    v4_card_h: "Số giờ", v4_card_s: "Tỷ lệ sản phẩm có thời gian giao", v4_route: "Cách đơn hàng được chuyển", v4_tn: "Giao TikiNow",
    r_same_province: "Cùng tỉnh", r_hn_hcm: "Hà Nội đến Thành phố Hồ Chí Minh", r_same_region: "Cùng vùng", r_far_region: "Vùng xa", r_near_region: "Vùng gần", r_missing: "Không hiển thị",
    v4_take: "Trong {nh} sản phẩm Tiki có hiển thị thời gian giao, {w48} được hẹn giao trong vòng {h48} giờ. Trung vị là {p50} giờ ({d} ngày); từ phân vị thứ mười đến thứ chín mươi chạy từ {p10} đến {p90} giờ. Giao TikiNow chiếm {tn} trong {n} sản phẩm, và {r1} đơn được chuyển trong cùng một tỉnh.",
    v4_note: "Thời gian là ngày và giờ giao nhanh nhất mà Tiki hiển thị cho địa chỉ của người thu thập, tính từ lúc tìm kiếm. Đó là lời hẹn hiển thị trên trang tìm kiếm, không phải thời gian giao đo được. {h} sản phẩm có hiển thị thời gian.",
    v5_tk: "Tiki: xuất xứ hiển thị trên sản phẩm", v5_lz: "Lazada: nơi hiển thị cho cửa hàng", v5_other: "Các nơi khác", v5_none: "Không hiển thị", v5_n: "Sản phẩm", v5_sh: "Tỷ lệ",
    v5_take: "Trên Tiki, {a} sản phẩm hiển thị xuất xứ {an} và {b} hiển thị {bn}; {imp} có cờ hàng nhập khẩu. Trên Lazada, {la} sản phẩm có cửa hàng ở {lan}, {lb} ở {lbn} và {lc} ở {lcn}.",
    v5_note: "Xuất xứ và nơi đặt cửa hàng là điều mỗi nền tảng hiển thị, không phải hồ sơ hải quan. Trong mẫu theo danh mục, {ic} sản phẩm Tiki có cờ hàng nhập khẩu. Nơi đặt cửa hàng không hiển thị ở {ln} sản phẩm Lazada.",
    v6_dong: "đồng", v6_p10: "thứ mười", v6_p50: "trung vị", v6_p90: "thứ chín mươi", v6_few: "{n} sản phẩm: chưa đủ để vẽ hình dạng", v6_med: "{n} sản phẩm: chỉ có trung vị", v6_ax: "giá bằng US$ (thang log)",
    v6_card_n: "Sản phẩm", v6_card_m: "Trung vị", v6_card_q: "Nửa giữa", v6_card_t: "Phân vị thứ mười đến thứ chín mươi", v6_card_s: "Độ phân tán (thứ chín mươi ÷ thứ mười)",
    v6_take: "Với {t}, giá trung vị là {a} trên Lazada và {b} trên Tiki; nửa giữa của các sản phẩm nằm giữa {al} và {ah} trên Lazada và giữa {bl} và {bh} trên Tiki.",
    v6_note: "Các sản phẩm của một từ khóa là những mặt hàng khác nhau, nên độ phân tán trộn lẫn cả hàng hóa lẫn giá. Hình dạng được vẽ sau khi bỏ một phần trăm rẻ nhất và đắt nhất. Tỷ giá: {r} đồng một US$."
  });

  // ---------------------------------------------------------------- V4
  V.reg("vn-v4", function (host, fig, X) {
    var D = X.S.v4, w = X.W, phone = w < 520, mL = 40, mR = 8, top = phone ? 48 : 34, h = 250, bot = 40, col = E.pcol("tiki");
    var bins = D.hist, nb = bins.length, bw = (w - mL - mR) / nb, mx = Math.max.apply(null, bins.map(function (b) { return b.share; })) * 1.12;
    function y(v) { return top + (1 - v / mx) * (h - top - bot); }
    function x(hours) { return mL + hours / 24 * bw; }
    var s = V.svg(host, w, h, E.t("v4_x")), g = V.sv("g"); s.appendChild(g);
    [0, 0.1, 0.2, 0.3, 0.4, 0.5].filter(function (t) { return t <= mx; }).forEach(function (t) {
      V.line(g, mL, y(t), w - mR, y(t), RULE, 1, "2 3"); V.txt(g, mL - 5, y(t) + 3.5, E.pct(t), "end").setAttribute("font-size", 10);
    });
    bins.forEach(function (b, i) {
      var r = V.sv("rect", { x: mL + i * bw + 1.5, y: y(b.share), width: bw - 3, height: Math.max(0, y(0) - y(b.share)), fill: col, "fill-opacity": 0.55 }); g.appendChild(r);
      if (!phone || i % 2 === 0) V.txt(g, mL + i * bw, h - bot + 14, E.int(b.lo), "middle").setAttribute("font-size", 10);
      var hit = V.sv("rect", { x: mL + i * bw, y: top, width: bw, height: h - top - bot, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () { return [E.t("v4_card_h") + " " + E.int(b.lo) + (b.hi == null ? "+" : " – " + E.int(b.hi)), [[E.t("v4_card_s"), E.pct(b.share, 1)]], col]; });
    });
    V.txt(g, w - mR, h - 6, E.t("v4_x"), "end").setAttribute("font-size", phone ? 9.5 : 10.5);
    [["p10", "v4_p10", -1], ["p50", "v4_p50", 0], ["p90", "v4_p90", 1]].forEach(function (m, k) {
      var xv = x(D[m[0]]); V.line(g, xv, top - 6, xv, y(0), INK, m[0] === "p50" ? 2 : 1.2, m[0] === "p50" ? null : "4 3");
      var t = V.txt(g, xv + (k === 0 ? -4 : 4), top - (phone && k === 1 ? 26 : 12), E.t(m[1]) + " " + E.nf(D[m[0]], 0), k === 0 ? "end" : "start", "k halo"); t.setAttribute("font-size", phone ? 9.5 : 11);
    });
    // route mix: one stacked bar and a table
    host.appendChild(V.el("p", "vn-pnl-h vn-gap", E.t("v4_route")));
    var rs = V.svg(host, w, 34, E.t("v4_route")), gg = V.sv("g"); rs.appendChild(gg);
    var shades = ["#b83232", "#d06a5e", "#e3a08f", "#eec7b6", "#f4ddd0", "#bfc3c6"], acc = 0;
    D.route.forEach(function (r, i) {
      var rw = r.share * (w - 2); gg.appendChild(V.sv("rect", { x: 1 + acc, y: 4, width: Math.max(0, rw - 1), height: 24, fill: shades[Math.min(i, shades.length - 1)] })); acc += rw;
      var hit = V.sv("rect", { x: 1 + acc - rw, y: 0, width: rw, height: 34, "class": "vn-hit", tabindex: 0 }); gg.appendChild(hit);
      V.tip(hit, function () { return [E.t("r_" + r.k), [[E.t("v5_n"), E.int(r.n)], [E.t("v5_sh"), E.pct(r.share, 1)]], col]; });
    });
    var rows = D.route.map(function (r) { return [E.t("r_" + r.k), E.int(r.n), E.pct(r.share, 1)]; });
    rows.push([E.t("v4_tn"), E.int(Math.round(D.tikinow * D.n)), E.pct(D.tikinow, 1)]);
    var rt = V.table(host, [E.t("v4_route"), E.t("v5_n"), E.t("v5_sh")], rows);
    D.route.forEach(function (r, i) { var sw = V.el("span", "ec-sw vn-sw"); sw.style.background = shades[Math.min(i, shades.length - 1)]; var c0 = rt.rows[i + 1].cells[0]; c0.insertBefore(sw, c0.firstChild); });
    var r1 = D.route.filter(function (r) { return r.k === "same_province"; })[0];
    if (D.n_hours >= 30) {
      V.take(fig, E.t("v4_take", { nh: E.int(D.n_hours), w48: E.pct(D.within48, 1), h48: E.int(H48), p50: E.nf(D.p50, 0), d: E.nf(D.p50 / 24, 1), p10: E.nf(D.p10, 0), p90: E.nf(D.p90, 0),
        tn: E.pct(D.tikinow, 1), n: E.int(D.n), r1: r1 ? E.pct(r1.share, 0) : "–" }));
    } else V.take(fig, "");
    V.note(fig, E.t("v4_note", { h: E.pct(D.has_fastest, 1) }));
  });

  // ---------------------------------------------------------------- V5
  function bars(host, w, title, rows, col) {
    host.appendChild(V.el("p", "vn-pnl-h", title));
    var phone = w < 420, lw = phone ? 104 : 150, rh = phone ? 26 : 22, h = rows.length * rh + 6, mx = Math.max.apply(null, rows.map(function (r) { return r.share; }));
    var s = V.svg(host, w, h, title), g = V.sv("g"); s.appendChild(g);
    rows.forEach(function (r, i) {
      var y = 3 + i * rh, bwid = Math.max(1, r.share / mx * (w - lw - 52)), lines = V.wrap(r.label, phone ? 15 : 24);
      lines.forEach(function (ln, k) { var t = V.txt(g, lw - 6, y + rh / 2 + (lines.length === 1 ? 4 : k ? 9 : -2), ln, "end", "k"); t.setAttribute("font-size", phone ? 9.5 : 11); });
      g.appendChild(V.sv("rect", { x: lw, y: y + 4, width: bwid, height: rh - 9, fill: col, "fill-opacity": r.grey ? 0.28 : 0.7 }));
      V.txt(g, lw + bwid + 5, y + rh / 2 + 4, E.pct(r.share, 1), "start").setAttribute("font-size", 10.5);
      var hit = V.sv("rect", { x: 0, y: y, width: w, height: rh, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () { return [r.label, [[E.t("v5_n"), E.int(r.n)], [E.t("v5_sh"), E.pct(r.share, 1)]], col]; });
    });
  }
  V.reg("vn-v5", function (host, fig, X) {
    var D = X.S.v5, w = X.W, two = w >= 640, pw = two ? Math.floor((w - 24) / 2) : w, wrap = V.el("div", "vn-2col vn-2col-n"), vi = E.vi();
    host.appendChild(wrap);
    var T = D.tiki, L = D.lazada;
    var tr = T.origin.map(function (o) { return { label: vi ? o.vi : o.en, n: o.n, share: o.share }; });
    tr.push({ label: E.t("v5_other"), n: T.other.n, share: T.other.share, grey: 1 }, { label: E.t("v5_none"), n: T.none.n, share: T.none.share, grey: 1 });
    var lr = L.loc.map(function (o) { return { label: vi ? o.vi : o.en, n: o.n, share: o.share }; });
    if (L.other.n > 0) lr.push({ label: E.t("v5_other"), n: L.other.n, share: L.other.share, grey: 1 });
    var c1 = V.el("div"), c2 = V.el("div"); wrap.appendChild(c1); wrap.appendChild(c2);
    bars(c1, pw, E.t("v5_tk"), tr, E.pcol("tiki")); bars(c2, pw, E.t("v5_lz"), lr, E.pcol("lazada"));
    if (T.n >= 30 && L.n >= 30 && tr.length > 2 && lr.length > 2) {
      V.take(fig, E.t("v5_take", { a: E.pct(tr[0].share, 0), an: tr[0].label, b: E.pct(tr[1].share, 0), bn: tr[1].label, imp: E.pct(T.imported, 0),
        la: E.pct(lr[0].share, 0), lan: lr[0].label, lb: E.pct(lr[1].share, 0), lbn: lr[1].label, lc: E.pct(lr[2].share, 0), lcn: lr[2].label }));
    } else V.take(fig, "");
    V.note(fig, E.t("v5_note", { ic: E.pct(T.imported_cat, 0), ln: E.pct(L.none.share, 1) }));
  });

  // ---------------------------------------------------------------- V6 (follows the shared search term)
  V.reg("vn-v6", function (host, fig, X) {
    var G = X.S.v6, k = X.kw, w = X.W, phone = w < 520, vi = E.vi(), rate = G.vnd_per_usd, mL = phone ? 30 : 34, mR = phone ? 30 : 34, rowH = 106, top = 8, bot = vi ? 46 : 32;
    var lo = -0.3, hi = 3.7;
    var cells = { lazada: G.cells.lazada[k], tiki: G.cells.tiki[k] }, grid = E.gridArr(G.grid);
    var dens = {}, mx = 0;
    ["lazada", "tiki"].forEach(function (p) { var c = cells[p]; if (c.status === "full") { dens[p] = E.dens(c.dens); for (var i = 0; i < dens[p].length; i++) mx = Math.max(mx, dens[p][i]); } });
    // widen the window to the data when a price is out of range
    ["lazada", "tiki"].forEach(function (p) { var c = cells[p]; if (c.p10 != null) { lo = Math.min(lo, Math.log10(c.p10) - 0.15); hi = Math.max(hi, Math.log10(c.p90) + 0.15); } });
    lo = Math.floor(lo * 2) / 2; hi = Math.ceil(hi * 2) / 2;
    function x(lp) { return mL + (lp - lo) / (hi - lo) * (w - mL - mR); }
    var h = top + 2 * rowH + bot, s = V.svg(host, w, h, V.slotLabel(k)), g = V.sv("g"); s.appendChild(g);
    for (var lp = Math.ceil(lo); lp <= hi; lp++) {
      V.line(g, x(lp), top, x(lp), top + 2 * rowH, RULE, 1, "2 3");
      var t = V.txt(g, x(lp), top + 2 * rowH + 13, V.usdS(Math.pow(10, lp)), "middle"); t.setAttribute("font-size", phone ? 9.5 : 10.5);
      if (vi) { var t2 = V.txt(g, x(lp), top + 2 * rowH + 26, V.vndS(Math.pow(10, lp) * rate), "middle"); t2.setAttribute("font-size", phone ? 9 : 10); t2.setAttribute("fill", MUT); }
    }
    V.txt(g, w - mR, h - 4, E.t("v6_ax"), "end").setAttribute("font-size", phone ? 9 : 10);
    ["lazada", "tiki"].forEach(function (p, j) {
      var c = cells[p], col = E.pcol(p), y0 = top + j * rowH, base = y0 + rowH - 14, ht = rowH - 52;
      V.txt(g, mL, y0 + 14, E.pname(p), "start", "k").setAttribute("font-size", phone ? 11 : 12.5);
      g.appendChild(V.sv("circle", { cx: mL + (E.pname(p).length * (phone ? 6.4 : 7.2)) + 14, cy: y0 + 10, r: 4, fill: col }));
      V.line(g, mL, base, w - mR, base, RULE, 1);
      if (c.status === "full" && dens[p]) {
        var d = "M" + x(grid[0]) + "," + base;
        for (var i = 0; i < grid.length; i++) d += "L" + x(grid[i]).toFixed(1) + "," + (base - dens[p][i] / mx * ht).toFixed(1);
        d += "L" + x(grid[grid.length - 1]) + "," + base + "Z";
        g.appendChild(V.sv("path", { d: d, fill: col, "fill-opacity": 0.3, stroke: col, "stroke-width": 1.2 }));
        [["p10", "v6_p10", 0], ["p50", "v6_p50", 1], ["p90", "v6_p90", 2]].forEach(function (m) {
          var xv = x(Math.log10(c[m[0]]));
          V.line(g, xv, base - ht * (m[0] === "p50" ? 1 : 0.75), xv, base, INK, m[0] === "p50" ? 2.2 : 1.2, m[0] === "p50" ? null : "3 2");
          var lb = V.txt(g, xv + (m[2] === 0 ? -4 : m[2] === 2 ? 4 : 0), base - ht * (m[0] === "p50" ? 1 : 0.75) - 4, (m[0] === "p50" || phone ? "" : E.t(m[1]) + " ") + V.usdS(c[m[0]]), m[2] === 0 ? "end" : m[2] === 2 ? "start" : "middle", "k halo"); lb.setAttribute("font-size", phone ? 9.5 : 10.5);
        });
      } else if (c.status === "median" && c.p50 != null) {
        var xm = x(Math.log10(c.p50)); V.line(g, xm, base - ht * 0.7, xm, base, INK, 2.2);
        V.txt(g, xm, base - ht * 0.7 - 4, V.usdS(c.p50), "middle", "k halo").setAttribute("font-size", 10.5);
        V.txt(g, mL, base - 8, E.t("v6_med", { n: E.int(c.n) }), "start").setAttribute("font-size", 10.5);
      } else V.txt(g, mL, base - 20, E.t("v6_few", { n: E.int(c.n) }), "start").setAttribute("font-size", 10.5);
      var hit = V.sv("rect", { x: 0, y: y0, width: w, height: rowH, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () {
        var rows = [[E.t("v6_card_n"), E.int(c.n)]];
        if (c.p50 != null) rows.push([E.t("v6_card_m"), V.priceBoth(c.p50, rate)]);
        if (c.status === "full") rows.push([E.t("v6_card_q"), V.usdS(c.p25) + " – " + V.usdS(c.p75)], [E.t("v6_card_t"), V.usdS(c.p10) + " – " + V.usdS(c.p90)], [E.t("v6_card_s"), E.times(c.spread)]);
        if (p === "lazada") rows.push(E.t("lz_round"));
        return [E.pname(p) + " · " + V.slotLabel(k), rows, col];
      });
    });
    var a = cells.lazada, b = cells.tiki;
    if (a.p50 != null && b.p50 != null && a.p25 != null && b.p25 != null) {
      V.take(fig, E.t("v6_take", { t: V.slotLabel(k), a: V.priceBoth(a.p50, rate), b: V.priceBoth(b.p50, rate), al: V.usdS(a.p25), ah: V.usdS(a.p75), bl: V.usdS(b.p25), bh: V.usdS(b.p75) }));
    } else V.take(fig, "");
    V.note(fig, E.t("v6_note", { r: E.int(rate) }));
  }, { kw: true });
})();
