/* E-commerce atlas v2.0, overview sections O3 (reference prices and discounts), O4 (price endings) and O5 (badges).
   Data: data/ecommerce/overview/{o3,o4,o5,meta}.json. D3 7.9.0. Descriptive wording only. */
(function () {
  "use strict";
  var E = window.EC, doc = document;
  E.add({
    o3_ref: "shows a reference price", o3_disc: "price below the reference", o3_depth: "median discount when below",
    o3_etsy: "Etsy search pages carry no reference price, so Etsy has no bar here.",
    o3_unit_shopify: "Shopify: a product counts when any variant sits below its compare-at price.",
    o3_unit_amz: "Amazon has two kinds of reference, never pooled: “List” (the maker's list price) and “Typical” (Amazon's recent typical price).",
    o3_take: "A crossed-out reference price is common on Lazada ({l}) and Amazon ({a}), rarer on Tiki ({t}) and Shopify ({s}). When the price is below it, the median gap is {dl} on Lazada, {da} on Amazon, {dt} on Tiki and {ds} on Shopify.",
    o3_amz: "Amazon “List” references go with deeper gaps (median {l}) than “Typical” references ({t}).",
    o3_eu: "Shopify stores in the EU, where the Omnibus rule ties a shown reference to the lowest price of the last 30 days, mark {e} of products on sale; other stores mark {o}. The median gap is {de} and {do}.",
    o3_panel: "Tiki was seen on {d} days ({days}). Of {n} items seen twice or more, the reference price changed for {oc} and the selling price for {pc}; for {ch} items an earlier or later reference was itself charged as the selling price.",
    o3_x: "share of items", o3_amz_l: "Amazon, List", o3_amz_t: "Amazon, Typical",
    o4_take: "In US$, {a} of Amazon prices end in 9 (a small sample), against {e} on Etsy; in đồng, {t} on Tiki and {l} on Lazada. Ending in .99 differs by currency even within Shopify: {s99} of its US$ prices against {eu99} of its EUR prices.",
    o4_x: "share of prices ending in 9", o4_x99: "ending in .99", o4_small: "below the table's minimum count; shown for reference",
    o4_vnd: "VND prices: last significant digit 9 (e.g. 199.000 ₫)", o4_amz: "Amazon: US$ prices from detail pages and variants; VND search prices are conversions and left out",
    o4_card: "{n} prices", o5_take: "On Tiki, an “official” badge is held by {o} of items, “verified” by {v} and “authentic” by {a}. Within the same review band, badge holders' prices sit close to the rest: the ratio of medians stays between {lo} and {hi}.",
    o5_amz: "Amazon's “Amazon's Choice” ({c}) and “Best Seller” ({b}) badges appear almost only on items with 100 or more reviews, so there is no fair comparison within bands.",
    o5_x: "median price of badge holders ÷ rest, same search term and review band", o5_band: "reviews",
    o5_b_none: "no reviews", o5_b_1: "1 to 9", o5_b_10: "10 to 99", o5_b_100: "100 or more", o5_few: "fewer than 20 items on one side",
    badge_official: "official", badge_verified: "verified", badge_authentic: "authentic", badge_choice: "Amazon's Choice", badge_bestseller: "Best Seller",
    pen_take: "Tiki's search responses carry a field named “is_high_price_penalty”. In {rows} rows of Tiki data it is set for {items} items ({frows} rows); the field for how far a high price moved an item down the list is zero in every row we saw. A flag field is not evidence of how ranking works."
  }, {
    o3_ref: "có giá tham chiếu", o3_disc: "giá thấp hơn giá tham chiếu", o3_depth: "mức giảm trung vị khi thấp hơn",
    o3_etsy: "Trang tìm kiếm Etsy không có giá tham chiếu, nên Etsy không có thanh ở đây.",
    o3_unit_shopify: "Shopify: một sản phẩm được tính khi có biến thể nào đó thấp hơn giá so sánh (compare-at).",
    o3_unit_amz: "Amazon có hai loại tham chiếu, không bao giờ gộp: “List” (giá niêm yết của nhà sản xuất) và “Typical” (giá thường gặp gần đây của Amazon).",
    o3_take: "Giá tham chiếu bị gạch phổ biến trên Lazada ({l}) và Amazon ({a}), ít hơn trên Tiki ({t}) và Shopify ({s}). Khi giá thấp hơn tham chiếu, mức chênh trung vị là {dl} trên Lazada, {da} trên Amazon, {dt} trên Tiki và {ds} trên Shopify.",
    o3_amz: "Tham chiếu “List” của Amazon đi kèm mức chênh sâu hơn (trung vị {l}) so với tham chiếu “Typical” ({t}).",
    o3_eu: "Cửa hàng Shopify ở EU, nơi quy định Omnibus gắn giá tham chiếu hiển thị với giá thấp nhất trong 30 ngày, đánh dấu giảm giá {e} sản phẩm; các cửa hàng khác {o}. Mức chênh trung vị là {de} và {do}.",
    o3_panel: "Tiki được quan sát trong {d} ngày ({days}). Trong {n} sản phẩm thấy từ hai lần, giá tham chiếu thay đổi ở {oc} sản phẩm và giá bán ở {pc}; với {ch} sản phẩm, một giá tham chiếu trước hoặc sau đó chính là giá bán.",
    o3_x: "tỷ lệ sản phẩm", o3_amz_l: "Amazon, List", o3_amz_t: "Amazon, Typical",
    o4_take: "Với US$, {a} giá trên Amazon kết thúc bằng 9 (mẫu nhỏ), so với {e} trên Etsy; với đồng, {t} trên Tiki và {l} trên Lazada. Đuôi .99 khác nhau theo loại tiền ngay trong Shopify: {s99} giá US$ so với {eu99} giá EUR.",
    o4_x: "tỷ lệ giá kết thúc bằng 9", o4_x99: "đuôi .99", o4_small: "dưới số lượng tối thiểu của bảng; chỉ để tham khảo",
    o4_vnd: "Giá VND: chữ số có nghĩa cuối là 9 (vd 199.000 ₫)", o4_amz: "Amazon: giá US$ từ trang chi tiết và biến thể; giá VND trên trang tìm kiếm là giá quy đổi nên bị loại",
    o4_card: "{n} giá", o5_take: "Trên Tiki, nhãn “chính hãng” (official) có ở {o} sản phẩm, “đã xác minh” (verified) ở {v} và “hàng thật” (authentic) ở {a}. Trong cùng nhóm số đánh giá, giá của sản phẩm có nhãn gần với phần còn lại: tỷ số trung vị nằm trong khoảng {lo} đến {hi}.",
    o5_amz: "Nhãn “Amazon's Choice” ({c}) và “Best Seller” ({b}) của Amazon hầu như chỉ có ở sản phẩm từ 100 đánh giá trở lên, nên không có so sánh công bằng trong từng nhóm.",
    o5_x: "giá trung vị của sản phẩm có nhãn ÷ phần còn lại, cùng từ khóa và nhóm đánh giá", o5_band: "đánh giá",
    o5_b_none: "chưa có đánh giá", o5_b_1: "1 đến 9", o5_b_10: "10 đến 99", o5_b_100: "100 trở lên", o5_few: "một bên có dưới 20 sản phẩm",
    badge_official: "chính hãng", badge_verified: "đã xác minh", badge_authentic: "hàng thật", badge_choice: "Amazon's Choice", badge_bestseller: "Best Seller",
    pen_take: "Phản hồi tìm kiếm của Tiki có một trường tên “is_high_price_penalty”. Trong {rows} dòng dữ liệu Tiki, trường này được bật ở {items} sản phẩm ({frows} dòng); trường cho biết giá cao đẩy sản phẩm xuống bao nhiêu bậc bằng 0 ở mọi dòng chúng tôi thấy. Một trường cờ không phải bằng chứng về cách xếp hạng vận hành."
  });

  function fig(id) { var f = doc.querySelector('[data-ov="' + id + '"]'); if (f) f.textContent = ""; return f; }
  function take(id, txt) { var t = doc.querySelector('[data-ov-take="' + id + '"]'); if (t) { t.textContent = txt || ""; t.hidden = !txt; } }
  function byP(rows) { var o = {}; rows.forEach(function (r) { o[r.p] = r; }); return o; }
  function w(f) { return f.clientWidth || 640; }

  // ------------------------------------------------------------------ O3: three measures per platform, Amazon by label
  function o3(d) {
    var f = fig("o3"); if (!f) return;
    var P = byP(d.platforms), W = w(f), ph = W < 600, L = ph ? 110 : 150, R = 54, bh = 9, gap = 3;
    var rows = [];
    ["shopify", "amazon", "lazada", "tiki"].forEach(function (k) {
      var r = P[k]; rows.push({ k: k, lab: E.pname(k), ref: r.ref_share, disc: r.disc_share, depth: r.depth && r.depth.p50 });
      if (k === "amazon") (r.by_label || []).forEach(function (b) {
        rows.push({ k: k, sub: true, lab: E.t(b.label === "List" ? "o3_amz_l" : "o3_amz_t"), ref: b.share_of_items, disc: b.share_of_items, depth: b.depth.p50 });
      });
    });
    var x = d3.scaleLinear().domain([0, 1]).range([L, W - R]), rowH = 3 * bh + 2 * gap + 16, top = 26, H = top + rows.length * rowH + 30;
    var svg = d3.select(f).append("svg").attr("class", "ov-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H);
    [0, 0.25, 0.5, 0.75, 1].forEach(function (t) {
      svg.append("line").attr("class", "ov-grid").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top - 6).attr("y2", H - 26);
      svg.append("text").attr("class", "ov-tk").attr("x", x(t)).attr("y", H - 12).attr("text-anchor", "middle").text(E.pct(t));
    });
    var leg = [["o3_ref", 0.35], ["o3_disc", 0.7], ["o3_depth", 1]], lx = L;
    leg.forEach(function (l) {
      var gg = svg.append("g").attr("transform", "translate(" + lx + ",8)");
      gg.append("rect").attr("width", 12).attr("height", 8).attr("rx", 2).attr("fill", "#6b6f72").attr("opacity", l[1]);
      var t = gg.append("text").attr("class", "ov-tk").attr("x", 16).attr("y", 7).text(E.t(l[0]));
      lx += 26 + t.node().getComputedTextLength() + 10;
      if (ph && lx > W - 60) lx = L;
    });
    rows.forEach(function (r, i) {
      var y = top + i * rowH, g = svg.append("g").attr("transform", "translate(0," + y + ")"), col = E.pcol(r.k);
      g.append("text").attr("class", r.sub ? "ov-rlab ov-sub" : "ov-rlab").attr("x", L - 8).attr("y", bh * 1.5 + gap).attr("dy", "0.32em").attr("text-anchor", "end").text(r.lab);
      [["ref", 0.35, "o3_ref"], ["disc", 0.7, "o3_disc"], ["depth", 1, "o3_depth"]].forEach(function (m, j) {
        var v = r[m[0]]; if (v == null) return;
        var yy = j * (bh + gap);
        g.append("rect").attr("x", x(0)).attr("y", yy).attr("height", bh).attr("width", Math.max(1, x(v) - x(0))).attr("rx", 2)
          .attr("fill", col).attr("opacity", m[1])
          .on("pointerenter pointermove", function (ev) { E.card(ev.clientX, ev.clientY, r.lab, [[E.t(m[2]), E.pct(v)]], col); }).on("pointerleave", E.hideCard);
        g.append("text").attr("class", "ov-vl").attr("x", x(v) + 4).attr("y", yy + bh / 2).attr("dy", "0.32em").text(E.pct(v));
      });
    });
    var s = P.shopify, a = P.amazon, l = P.lazada, t = P.tiki;
    take("o3", E.t("o3_take", { l: E.pct(l.disc_share), a: E.pct(a.disc_share), t: E.pct(t.disc_share), s: E.pct(s.disc_share),
      dl: E.pct(l.depth.p50), da: E.pct(a.depth.p50), dt: E.pct(t.depth.p50), ds: E.pct(s.depth.p50) }));
    var bl = {}; (a.by_label || []).forEach(function (b) { bl[b.label] = b; });
    take("o3a", bl.List && bl.Typical && bl.List.depth.p50 > bl.Typical.depth.p50 ? E.t("o3_amz", { l: E.pct(bl.List.depth.p50), t: E.pct(bl.Typical.depth.p50) }) : "");
    var eu = {}; d.shopify_eu.forEach(function (r) { eu[r.eu ? "e" : "o"] = r; }); var ed = {}; d.shopify_eu_depth.forEach(function (r) { ed[r.eu ? "e" : "o"] = r; });
    take("o3e", E.t("o3_eu", { e: E.pct(eu.e.on_sale), o: E.pct(eu.o.on_sale), de: E.pct(ed.e.p50), "do": E.pct(ed.o.p50) }));
    var tp = d.tiki_panel;
    take("o3p", E.t("o3_panel", { d: tp.n_days, days: tp.days.map(function (x) { return E.date(x); }).join(", "), n: E.int(tp.items_2plus),
      oc: E.int(tp.orig_changed), pc: E.int(tp.price_changed), ch: E.int(tp.orig_charged) }));
    take("o3u", E.t("o3_unit_shopify") + " " + E.t("o3_unit_amz") + " " + E.t("o3_etsy"));
  }

  // ------------------------------------------------------------------ O4: dot plot, share ending in 9 and in .99
  function o4(d) {
    var f = fig("o4"); if (!f) return;
    var W = w(f), ph = W < 600, L = ph ? 112 : 150, R = 16, rowH = 22, top = 30;
    var rows = d.rows.slice().filter(function (r) { return r.p !== "shopify" || r.n >= d.min_n_shopify; });
    var H = top + rows.length * rowH + 36;
    var x = d3.scaleLinear().domain([0, 1]).range([L, W - R]);
    var svg = d3.select(f).append("svg").attr("class", "ov-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H);
    [0, 0.25, 0.5, 0.75, 1].forEach(function (t) {
      svg.append("line").attr("class", "ov-grid").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top - 8).attr("y2", H - 30);
      svg.append("text").attr("class", "ov-tk").attr("x", x(t)).attr("y", H - 16).attr("text-anchor", "middle").text(E.pct(t));
    });
    var lg = svg.append("g").attr("transform", "translate(" + L + ",10)");
    lg.append("circle").attr("cx", 5).attr("cy", 4).attr("r", 5).attr("fill", "#6b6f72");
    var t1 = lg.append("text").attr("class", "ov-tk").attr("x", 14).attr("y", 8).text(E.t("o4_x"));
    var ox = 30 + t1.node().getComputedTextLength();
    lg.append("circle").attr("cx", ox).attr("cy", 4).attr("r", 4.5).attr("fill", "#faf9f5").attr("stroke", "#6b6f72").attr("stroke-width", 1.5);
    lg.append("text").attr("class", "ov-tk").attr("x", ox + 9).attr("y", 8).text(E.t("o4_x99"));
    rows.forEach(function (r, i) {
      var y = top + i * rowH + rowH / 2, col = E.pcol(r.p), small = r.n < d.min_n, g = svg.append("g").attr("opacity", small ? 0.55 : 1);
      g.append("text").attr("class", "ov-rlab").attr("x", L - 8).attr("y", y).attr("dy", "0.32em").attr("text-anchor", "end").text(E.pname(r.p) + " " + r.currency + (small ? " *" : ""));
      if (r.c99 != null) g.append("line").attr("class", "ov-range").attr("x1", x(Math.min(r.c99, r.end9))).attr("x2", x(Math.max(r.c99, r.end9))).attr("y1", y).attr("y2", y);
      var cardf = function (ev) {
        var rr = [[E.t("o4_x"), E.pct(r.end9)]]; if (r.c99 != null) rr.push([E.t("o4_x99"), E.pct(r.c99)]); rr.push(E.t("o4_card", { n: E.int(r.n) }));
        if (small) rr.push(E.t("o4_small")); E.card(ev.clientX, ev.clientY, E.pname(r.p) + " · " + r.currency, rr, col);
      };
      g.append("circle").attr("cx", x(r.end9)).attr("cy", y).attr("r", 5.5).attr("fill", col).attr("stroke", "#faf9f5").attr("stroke-width", 1.5)
        .on("pointerenter pointermove", cardf).on("pointerleave", E.hideCard);
      if (r.c99 != null) g.append("circle").attr("cx", x(r.c99)).attr("cy", y).attr("r", 4.5).attr("fill", "#faf9f5").attr("stroke", col).attr("stroke-width", 1.8)
        .on("pointerenter pointermove", cardf).on("pointerleave", E.hideCard);
    });
    var R0 = {}; d.rows.forEach(function (r) { R0[r.p + r.currency] = r; });
    take("o4", E.t("o4_take", { a: E.pct(R0.amazonUSD.end9), e: E.pct(R0.etsyUSD.end9), t: E.pct(R0.tikiVND.end9), l: E.pct(R0.lazadaVND.end9), s99: E.pct(R0.shopifyUSD.c99), eu99: E.pct(R0.shopifyEUR.c99) }));
    take("o4c", E.t("o4_vnd") + ". " + E.t("o4_amz") + ". * " + E.t("o4_small") + ".");
  }

  // ------------------------------------------------------------------ O5: ratio by review band
  function o5(d) {
    var f = fig("o5"); if (!f) return;
    var W = w(f), ph = W < 600, L = ph ? 96 : 130, R = 16;
    var tiki = d.rows.filter(function (r) { return r.p === "tiki"; }), amz = d.rows.filter(function (r) { return r.p === "amazon"; });
    var bands = d.bands, bl = { none: "o5_b_none", "1-9": "o5_b_1", "10-99": "o5_b_10", "100+": "o5_b_100" };
    var all = []; tiki.forEach(function (r) { r.bands.forEach(function (b) { if (b.ratio) all.push(b.ratio); }); });
    var lo = Math.min(0.8, d3.min(all) * 0.95), hi = Math.max(1.25, d3.max(all) * 1.05);
    var x = d3.scaleLog().domain([lo, hi]).range([L, W - R]), rowH = 20, top = 22, blockH = bands.length * rowH + 22;
    var H = top + tiki.length * blockH + 34;
    var svg = d3.select(f).append("svg").attr("class", "ov-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H);
    [0.8, 0.9, 1, 1.1, 1.25].filter(function (t) { return t >= lo && t <= hi; }).forEach(function (t) {
      svg.append("line").attr("class", t === 1 ? "ov-one" : "ov-grid").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top - 10).attr("y2", H - 28);
      svg.append("text").attr("class", "ov-tk").attr("x", x(t)).attr("y", H - 14).attr("text-anchor", "middle").text(E.nf(t, 2) + "×");
    });
    var col = E.pcol("tiki");
    tiki.forEach(function (r, i) {
      var y0 = top + i * blockH;
      svg.append("text").attr("class", "ov-bh").attr("x", 0).attr("y", y0 + 4).text("Tiki · " + E.t("badge_" + r.badge) + " (" + E.pct(r.share) + ")");
      bands.forEach(function (bn, j) {
        var b = r.bands.filter(function (q) { return q.band === bn; })[0], y = y0 + 18 + j * rowH;
        svg.append("text").attr("class", "ov-rlab ov-sub").attr("x", L - 8).attr("y", y).attr("dy", "0.32em").attr("text-anchor", "end").text(E.t(bl[bn]));
        if (!b || !b.ratio) { svg.append("text").attr("class", "ov-tk").attr("x", L + 4).attr("y", y).attr("dy", "0.32em").text(E.t("o5_few")); return; }
        svg.append("line").attr("class", "ov-range").attr("x1", x(1)).attr("x2", x(b.ratio)).attr("y1", y).attr("y2", y);
        svg.append("circle").attr("cx", x(b.ratio)).attr("cy", y).attr("r", 5).attr("fill", col).attr("stroke", "#faf9f5").attr("stroke-width", 1.5)
          .on("pointerenter pointermove", function (ev) {
            E.card(ev.clientX, ev.clientY, "Tiki · " + E.t("badge_" + r.badge) + " · " + E.t(bl[bn]) + " " + E.t("o5_band"),
              [[E.t("o5_x"), E.nf(b.ratio, 2) + "×"], [E.t("badge_" + r.badge), E.int(b.n_badge)], ["—", E.int(b.n_other)]], col);
          }).on("pointerleave", E.hideCard);
      });
    });
    var cap = document.createElement("p"); cap.className = "ov-cav"; cap.textContent = E.t("o5_x"); f.appendChild(cap);
    var sh = {}; tiki.forEach(function (r) { sh[r.badge] = r.share; });
    take("o5", E.t("o5_take", { o: E.pct(sh.official), v: E.pct(sh.verified), a: E.pct(sh.authentic), lo: E.nf(d3.min(all), 2) + "×", hi: E.nf(d3.max(all), 2) + "×" }));
    var ash = {}; amz.forEach(function (r) { ash[r.badge] = r.share; });
    take("o5a", ash.choice != null ? E.t("o5_amz", { c: E.pct(ash.choice, 1), b: E.pct(ash.bestseller, 1) }) : "");
  }

  function pen(m) {
    var p = m.penalty; if (!p) return;
    take("pen", E.t("pen_take", { rows: E.int(p.tiki_rows), items: E.int(p.flagged_items), frows: E.int(p.flagged_rows) }));
  }

  var D = {};
  function drawAll() { if (!D.o3) return; o3(D.o3); o4(D.o4); o5(D.o5); pen(D.meta); }
  function init() {
    var f = doc.querySelector('[data-ov="o3"]'); if (!f) return;
    E.whenSeen(f, function () {
      Promise.all(["o3.json", "o4.json", "o5.json", "meta.json"].map(function (n) { return E.data("overview", n); })).then(function (a) {
        D.o3 = a[0]; D.o4 = a[1]; D.o5 = a[2]; D.meta = a[3]; drawAll(); E.onLang(drawAll); E.onWidth(drawAll);
      }).catch(function (e) { E.warn(e); f.textContent = E.t("fail"); });
    });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
