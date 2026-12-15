/* E-commerce atlas, chapter "Tiki and Lazada": research notes VR1 (price endings in dong), VR2 (Tiki's high-price penalty
   fields) and VR3 (the Tiki price panel). Data: research.json, meta.json through ecom_vn_page.js. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN;
  if (!E || !V || !V.reg) return;
  var INK = "#23272b", MUT = "#6b6f72", RULE = "#e4e1d8";
  E.add({
    r1_y: "share of prices", r1_x: "last significant digit of the price in dong", r1_s: "Search results", r1_c: "Category sample", r1_n: "Prices",
    r1_9: "Ending in nine", r1_99: "Ending in two nines", r1_5: "Ending in five", r1_one: "One significant digit", r1_d: "Digit {d}",
    r1_take: "In the search results {a9} of Lazada prices and {b9} of Tiki prices end in a nine, and {a99} and {b99} end in two nines; prices ending in five are {a5} and {b5}. In the larger category sample the shares ending in nine are {c9} (Lazada) and {d9} (Tiki). Examples of the patterns: {e9}, {e99}, {e5} dong.",
    r1_note: "The last significant digit is the last digit left after trailing zeros are dropped, so {e9} dong and {e99} dong both count as ending in nine, and {e5} as ending in five. {n} Tiki and {m} Lazada prices in the search; descriptive, one day of listings.",
    r2_tab: "Table", r2_rows: "Rows", r2_flag: "Rows with the flag set", r2_items: "Items flagged", r2_deb: "Rows with deboost position not zero", r2_all: "All Tiki tables",
    t_tiki_search: "Search results, 33 terms", t_tiki_listing: "Item pages of the search", t_tiki_cat_listing: "Category sample, item pages", t_tiki_cat_search: "Category sample, list pages", t_tiki_panel_search: "Price panel, search", t_tiki_panel_listing: "Price panel, item pages",
    r2_vars: "Fields used: api.is_high_price_penalty, api.visible_impression_info.amplitude.is_high_price_penalty (the two always agree: {ag} of {tr} rows) and api.visible_impression_info.amplitude.deboosted_high_price_diff_position (the position the item is pushed down by).",
    r2_take: "Tiki's search API carries a high-price penalty field. It is set on {fi} items in {fr} of {tr} Tiki rows, and the deboost position is not zero in {db} rows. So the data show no visible penalty threshold.",
    r2_rel: "The flagged items in the search are priced at {a} of their search term's median price; among unflagged items the median is one, the ninetieth percentile {p90} and the ninety-ninth {p99}. The flag does not mark the dearest items.",
    r2_note: "A field of this name may be used by Tiki in other places or at other times; this only describes what its search response contains for these items and days. {nm} of {sr} search rows have the field about not deboosting high prices left empty.",
    r3_days: "Days in the panel", r3_items: "Items seen on two or more days", r3_oc: "Original price changed", r3_pc: "Selling price changed", r3_ch: "Original price charged as the selling price",
    r3_take: "Over {nd} days ({days}), {i2} items were seen at least twice. The original price changed for {oc} of them and the selling price for {pc}; for {ch} an earlier or later original price was charged as the selling price.",
    r3_next: "A longer panel will test whether original prices that fall to the selling price later were ever the price paid, whether discounts come and go in step with campaign days, and how long a mark-down lasts.",
    r3_note: "The panel searches the same Tiki terms again on later days; {n} different items have appeared so far. The counts grow as days are added, and each rebuild of this page recomputes them."
  }, {
    r1_y: "tỷ lệ mức giá", r1_x: "chữ số có nghĩa cuối cùng của giá bằng đồng", r1_s: "Kết quả tìm kiếm", r1_c: "Mẫu theo danh mục", r1_n: "Mức giá",
    r1_9: "Kết thúc bằng chín", r1_99: "Kết thúc bằng hai chữ số chín", r1_5: "Kết thúc bằng năm", r1_one: "Một chữ số có nghĩa", r1_d: "Chữ số {d}",
    r1_take: "Trong kết quả tìm kiếm, {a9} giá của Lazada và {b9} giá của Tiki kết thúc bằng chín, và {a99} và {b99} kết thúc bằng hai chữ số chín; giá kết thúc bằng năm là {a5} và {b5}. Trong mẫu theo danh mục lớn hơn, tỷ lệ kết thúc bằng chín là {c9} (Lazada) và {d9} (Tiki). Ví dụ các kiểu giá: {e9}, {e99}, {e5} đồng.",
    r1_note: "Chữ số có nghĩa cuối cùng là chữ số cuối còn lại sau khi bỏ các số không ở cuối, nên {e9} đồng và {e99} đồng đều tính là kết thúc bằng chín, còn {e5} là kết thúc bằng năm. {n} giá Tiki và {m} giá Lazada trong kết quả tìm kiếm; mô tả, danh sách của một ngày.",
    r2_tab: "Bảng", r2_rows: "Số hàng", r2_flag: "Hàng có cờ", r2_items: "Sản phẩm có cờ", r2_deb: "Hàng có vị trí bị hạ khác không", r2_all: "Mọi bảng Tiki",
    t_tiki_search: "Kết quả tìm kiếm, các từ khóa", t_tiki_listing: "Trang sản phẩm của kết quả tìm kiếm", t_tiki_cat_listing: "Mẫu theo danh mục, trang sản phẩm", t_tiki_cat_search: "Mẫu theo danh mục, trang danh sách", t_tiki_panel_search: "Bảng theo dõi giá, tìm kiếm", t_tiki_panel_listing: "Bảng theo dõi giá, trang sản phẩm",
    r2_vars: "Các trường dùng: api.is_high_price_penalty, api.visible_impression_info.amplitude.is_high_price_penalty (hai trường luôn trùng nhau: {ag} trên {tr} hàng) và api.visible_impression_info.amplitude.deboosted_high_price_diff_position (vị trí mà sản phẩm bị đẩy xuống).",
    r2_take: "API tìm kiếm của Tiki có một trường phạt giá cao. Trường này được đặt ở {fi} sản phẩm trong {fr} trên {tr} hàng dữ liệu Tiki, và vị trí bị hạ khác không ở {db} hàng. Vì vậy dữ liệu không cho thấy ngưỡng phạt nào có thể nhìn thấy.",
    r2_rel: "Các sản phẩm có cờ trong kết quả tìm kiếm có giá bằng {a} giá trung vị của từ khóa của chúng; ở các sản phẩm không có cờ, trung vị là một, phân vị thứ chín mươi là {p90} và thứ chín mươi chín là {p99}. Cờ không đánh dấu những sản phẩm đắt nhất.",
    r2_note: "Trường mang tên này có thể được Tiki dùng ở nơi khác hoặc vào lúc khác; bảng chỉ mô tả những gì phản hồi tìm kiếm của Tiki chứa cho các sản phẩm và ngày này. {nm} trên {sr} hàng kết quả tìm kiếm để trống trường về việc không hạ giá cao.",
    r3_days: "Số ngày trong bảng theo dõi", r3_items: "Sản phẩm xuất hiện từ hai ngày trở lên", r3_oc: "Giá gốc thay đổi", r3_pc: "Giá bán thay đổi", r3_ch: "Giá gốc bị tính làm giá bán",
    r3_take: "Trong {nd} ngày ({days}), {i2} sản phẩm xuất hiện ít nhất hai lần. Giá gốc thay đổi ở {oc} sản phẩm và giá bán thay đổi ở {pc}; ở {ch} sản phẩm, một giá gốc trước hoặc sau đó bị tính làm giá bán.",
    r3_next: "Một bảng theo dõi dài hơn sẽ kiểm tra xem những giá gốc về sau giảm xuống giá bán có từng là giá phải trả hay không, giảm giá có đến và đi theo các ngày khuyến mãi hay không, và một đợt giảm giá kéo dài bao lâu.",
    r3_note: "Bảng theo dõi tìm lại các từ khóa Tiki vào những ngày sau; đến nay đã có {n} sản phẩm khác nhau. Số liệu tăng khi thêm ngày, và mỗi lần dựng lại trang này sẽ tính lại."
  });

  // ---------------------------------------------------------------- VR1
  V.reg("vn-r1", function (host, fig, X) {
    var R = X.R.vr1, w = X.W, phone = w < 520, mL = 38, mR = 6, top = 22, h = 230, bot = 54;
    var d = [0, 1].map(function (j) { return R.search[V.PL[j]].last_digit; });
    var mx = Math.max.apply(null, d[0].concat(d[1]).map(function (r) { return r.share; })) * 1.1;
    function y(v) { return top + (1 - v / mx) * (h - top - bot); }
    var cw = (w - mL - mR) / 9, s = V.svg(host, w, h, E.t("r1_x")), g = V.sv("g"); s.appendChild(g);
    [0, 0.1, 0.2, 0.3].filter(function (t) { return t <= mx; }).forEach(function (t) { V.line(g, mL, y(t), w - mR, y(t), RULE, 1, "2 3"); V.txt(g, mL - 5, y(t) + 3.5, E.pct(t), "end").setAttribute("font-size", 10); });
    for (var i = 0; i < 9; i++) {
      var cx = mL + cw * (i + 0.5), bw = Math.min(16, cw / 2 - 2);
      [0, 1].forEach(function (j) {
        var r = d[j][i], p = V.PL[j], col = E.pcol(p), x0 = cx + (j ? 1 : -bw - 1);
        g.appendChild(V.sv("rect", { x: x0, y: y(r.share), width: bw, height: Math.max(0, y(0) - y(r.share)), fill: col, "fill-opacity": 0.75 }));
      });
      V.txt(g, cx, h - bot + 14, String(i + 1), "middle").setAttribute("font-size", 11);
      (function (i, cx) {
        var hit = V.sv("rect", { x: cx - cw / 2, y: top, width: cw, height: h - top - bot, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
        V.tip(hit, function () { return [E.t("r1_d", { d: i + 1 }), [[E.pname("lazada"), E.pct(d[0][i].share, 1)], [E.pname("tiki"), E.pct(d[1][i].share, 1)]], null]; });
      })(i, cx);
    }
    V.txt(g, w - mR, h - bot + 32, E.t("r1_x"), "end").setAttribute("font-size", phone ? 9.5 : 10.5);
    [0, 1].forEach(function (j) {
      var p = V.PL[j], lx = mL + j * 110;
      g.appendChild(V.sv("rect", { x: lx, y: 4, width: 10, height: 10, fill: E.pcol(p), "fill-opacity": 0.75 }));
      V.txt(g, lx + 15, 13, E.pname(p), "start", "k").setAttribute("font-size", 11);
    });
    var rows = [];
    [["search", "r1_s"], ["cat", "r1_c"]].forEach(function (k) {
      V.PL.forEach(function (p) { var e = R[k[0]][p]; rows.push([E.pname(p) + ", " + E.t(k[1]), E.int(e.n), E.pct(e.end9, 1), E.pct(e.end99, 1), E.pct(e.end5, 1), E.pct(e.one_sig, 1)]); });
    });
    V.table(host, [E.t("r1_n"), E.t("r1_n"), E.t("r1_9"), E.t("r1_99"), E.t("r1_5"), E.t("r1_one")], rows).querySelector("th").textContent = "";
    var a = R.search.lazada, b = R.search.tiki, c = R.cat.lazada, e = R.cat.tiki, ex = R.examples;
    if (a.n >= 30 && b.n >= 30) {
      V.take(fig, E.t("r1_take", { a9: E.pct(a.end9, 0), b9: E.pct(b.end9, 0), a99: E.pct(a.end99, 0), b99: E.pct(b.end99, 0), a5: E.pct(a.end5, 0), b5: E.pct(b.end5, 0),
        c9: E.pct(c.end9, 0), d9: E.pct(e.end9, 0), e9: E.int(ex.end9), e99: E.int(ex.end99), e5: E.int(ex.end5) }));
    } else V.take(fig, "");
    V.note(fig, E.t("r1_note", { n: E.int(b.n), m: E.int(a.n), e9: E.int(ex.end9), e99: E.int(ex.end99), e5: E.int(ex.end5) }));
  });

  // ---------------------------------------------------------------- VR2
  V.reg("vn-r2", function (host, fig, X) {
    var D = X.R.vr2, M = X.M, P = M.penalty, rows = [];
    D.tables.forEach(function (t) { rows.push([E.t("t_" + t.table), E.int(t.rows), E.int(t.flagged), E.int(t.flagged_items), E.int(t.deboost_nonzero)]); });
    rows.push([E.t("r2_all"), E.int(P.tiki_rows), E.int(P.flagged_rows), E.int(P.flagged_items), E.int(P.deboost_positions_nonzero)]);
    var t = V.table(host, [E.t("r2_tab"), E.t("r2_rows"), E.t("r2_flag"), E.t("r2_items"), E.t("r2_deb")], rows, "vn-wide");
    t.lastChild.classList.add("vn-total");
    var ag = 0, tr = 0; D.tables.forEach(function (x) { ag += x.agree || 0; tr += x.agree != null ? x.rows : 0; });
    host.appendChild(V.el("p", "vn-note", E.t("r2_vars", { ag: E.int(ag), tr: E.int(tr) })));
    V.take(fig, E.t("r2_take", { fi: E.int(P.flagged_items), fr: E.int(P.flagged_rows), tr: E.int(P.tiki_rows), db: E.int(P.deboost_positions_nonzero) }) + " " +
      (D.flagged_rel_keyword_median.length ? E.t("r2_rel", { a: D.flagged_rel_keyword_median.map(function (v) { return E.nf(v, 2) + "×"; }).join(E.vi() ? " và " : " and "),
        p90: E.nf(D.unflagged_rel_p50_p90_p99.p90, 1) + "×", p99: E.nf(D.unflagged_rel_p50_p90_p99.p99, 1) + "×" }) : ""));
    V.note(fig, E.t("r2_note", { nm: E.int(D.other_flag.not_deboost_missing), sr: E.int(D.other_flag.search_rows) }));
  });

  // ---------------------------------------------------------------- VR3
  V.reg("vn-r3", function (host, fig, X) {
    var D = X.R.vr3, w = X.W, phone = w < 520, lw = phone ? 120 : 270, rh = phone ? 34 : 28, col = E.pcol("tiki");
    var bars = [["r3_oc", D.orig_changed], ["r3_pc", D.price_changed], ["r3_ch", D.orig_charged]], h = bars.length * rh + 6;
    host.appendChild(V.el("p", "vn-pnl-h", E.t("r3_items") + ": " + E.int(D.items_2plus)));
    var s = V.svg(host, w, h, E.t("r3_items")), g = V.sv("g"); s.appendChild(g);
    bars.forEach(function (b, i) {
      var y = 3 + i * rh, share = b[1] / D.items_2plus, bwid = Math.max(1.5, share * (w - lw - 90)), lines = V.wrap(E.t(b[0]), phone ? 20 : 48);
      lines.forEach(function (ln, k) { var t = V.txt(g, lw - 8, y + rh / 2 + (lines.length === 1 ? 4 : k ? 9 : -3), ln, "end", "k"); t.setAttribute("font-size", phone ? 9.5 : 11); });
      g.appendChild(V.sv("rect", { x: lw, y: y + 5, width: bwid, height: rh - 12, fill: col, "fill-opacity": 0.7 }));
      V.txt(g, lw + bwid + 6, y + rh / 2 + 4, E.int(b[1]) + " (" + E.pct(share, 1) + ")", "start").setAttribute("font-size", 10.5);
      var hit = V.sv("rect", { x: 0, y: y, width: w, height: rh, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () { return [E.t(b[0]), [[E.t("r3_items"), E.int(D.items_2plus)], [E.t("v5_n"), E.int(b[1])], [E.t("v5_sh"), E.pct(share, 1)]], col]; });
    });
    var days = D.days.map(function (x) { return E.date(x); }).join(", ");
    V.table(host, [E.t("r3_days"), "n"], [[days, E.int(D.n_days)], [E.t("r3_items"), E.int(D.items_2plus)]]);
    if (D.items_2plus >= 30) {
      V.take(fig, E.t("r3_take", { nd: E.int(D.n_days), days: days, i2: E.int(D.items_2plus), oc: E.int(D.orig_changed), pc: E.int(D.price_changed), ch: E.int(D.orig_charged) }));
    } else V.take(fig, "");
    V.note(fig, E.t("r3_next") + " " + E.t("r3_note", { n: E.int(D.items) }));
  });
})();
