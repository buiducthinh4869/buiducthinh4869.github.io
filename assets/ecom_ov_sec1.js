/* E-commerce atlas v2.0, overview sections O1 (spread by platform and search term) and O2 (same item, several prices).
   Data: data/ecommerce/overview/{meta,hero,o2}.json. D3 7.9.0. Takes are built from JSON and dropped when a gate fails. */
(function () {
  "use strict";
  var E = window.EC, doc = document;
  E.add({
    o1_take: "Across {k} search terms, the median spread is {list}. {order}",
    o1_order_not: "It does not fall steadily from Shopify to Tiki: it is lowest on Amazon and rises again on Lazada and Tiki.",
    o1_order_yes: "It falls along the design order, from Shopify to Tiki.",
    o1_caveat: "A spread within a search term mixes different goods (a cheap and a costly mug are both “coffee mug”), so it measures the range of what a search returns, not the price gap for one item.",
    o1_x: "spread: 90th-percentile price ÷ 10th-percentile price (log scale)", o1_med: "median of terms",
    o1_card_s: "Spread", o1_card_n: "Items", o1_sorted: "Search terms sorted by their median spread across platforms",
    o2_amazon: "Amazon: priced variants of one product (size, colour…), highest ÷ lowest", o2_shopify: "Shopify: the same brand and title in two or more stores, one currency, highest ÷ lowest",
    o2_tiki: "Tiki: the same normalised name under two or more item numbers, highest ÷ lowest",
    o2_unit: "{n} groups · median {m} · {e} identical", o2_x: "highest ÷ lowest price in a group",
    o2_take: "For the same item, prices sit much closer than within a search: the median group ratio is {a} for Amazon variants, {s} for Shopify stores selling the same brand and title, and {t} for Tiki items with the same name.",
    o2_caveat: "Variants are priced by option, so part of their gap is a different product; cross-store groups include one merchant's regional stores.",
    o2_card: "{n} groups with a ratio between {a} and {b}"
  }, {
    o1_take: "Qua {k} từ khóa, độ phân tán trung vị là {list}. {order}",
    o1_order_not: "Nó không giảm đều từ Shopify tới Tiki: thấp nhất ở Amazon rồi tăng lại ở Lazada và Tiki.",
    o1_order_yes: "Nó giảm theo thứ tự thiết kế, từ Shopify tới Tiki.",
    o1_caveat: "Độ phân tán trong một từ khóa gộp nhiều mặt hàng khác nhau (một chiếc cốc rẻ và một chiếc đắt đều là “cốc sứ”), nên nó đo khoảng giá của những gì một tìm kiếm trả về, không phải chênh lệch giá của một món hàng.",
    o1_x: "độ phân tán: giá phân vị 90 ÷ giá phân vị 10 (thang log)", o1_med: "trung vị các từ khóa",
    o1_card_s: "Độ phân tán", o1_card_n: "Sản phẩm", o1_sorted: "Từ khóa xếp theo độ phân tán trung vị qua các nền tảng",
    o2_amazon: "Amazon: các biến thể có giá của một sản phẩm (cỡ, màu…), cao nhất ÷ thấp nhất", o2_shopify: "Shopify: cùng thương hiệu và tên ở hai cửa hàng trở lên, cùng đơn vị tiền, cao nhất ÷ thấp nhất",
    o2_tiki: "Tiki: cùng tên đã chuẩn hóa dưới hai mã sản phẩm trở lên, cao nhất ÷ thấp nhất",
    o2_unit: "{n} nhóm · trung vị {m} · {e} giống hệt", o2_x: "giá cao nhất ÷ thấp nhất trong nhóm",
    o2_take: "Với cùng một món hàng, giá gần nhau hơn nhiều so với trong một tìm kiếm: tỷ số trung vị của nhóm là {a} với biến thể Amazon, {s} với các cửa hàng Shopify bán cùng thương hiệu và tên, và {t} với sản phẩm Tiki cùng tên.",
    o2_caveat: "Biến thể được định giá theo lựa chọn, nên một phần chênh lệch là do sản phẩm khác nhau; nhóm liên cửa hàng gồm cả các cửa hàng theo vùng của cùng một thương nhân.",
    o2_card: "{n} nhóm có tỷ số từ {a} đến {b}"
  });

  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function fig(id) { var f = doc.querySelector('[data-ov="' + id + '"]'); if (f) f.textContent = ""; return f; }
  function take(id, txt) { var t = doc.querySelector('[data-ov-take="' + id + '"]'); if (t) { t.textContent = txt || ""; t.hidden = !txt; } }

  // ------------------------------------------------------------------ O1
  function o1(meta, hero) {
    var f = fig("o1"); if (!f) return;
    var W = f.clientWidth || 640, ph = W < 600, L = ph ? 104 : 150, R = 14, rowH = ph ? 17 : 19;
    var P = E.PLAT.map(function (p) { return p.k; });
    var rows = hero.slots.filter(function (s) { return s.ok; }).map(function (s) {
      var c = {}; hero.cells.forEach(function (x) { if (x.slot === s.slot && x.status === "full") c[x.p] = x; });
      var v = P.map(function (k) { return c[k] && c[k].spread; }).filter(function (x) { return x; }).sort(d3.ascending);
      return { s: s, c: c, med: d3.median(v) };
    }).sort(function (a, b) { return b.med - a.med; });
    var all = []; rows.forEach(function (r) { P.forEach(function (k) { if (r.c[k]) all.push(r.c[k].spread); }); });
    var x = d3.scaleLog().domain([Math.min(1.5, d3.min(all)), d3.max(all) * 1.05]).range([L, W - R]);
    var top = 70, H = top + rows.length * rowH + 40;
    var svg = d3.select(f).append("svg").attr("class", "ov-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H)
      .attr("role", "img").attr("aria-label", E.t("o1_x"));
    var ticks = [2, 3, 5, 10, 20, 50].filter(function (t) { return t >= x.domain()[0] && t <= x.domain()[1]; });
    svg.append("g").selectAll("line").data(ticks).join("line").attr("x1", x).attr("x2", x).attr("y1", top - 8).attr("y2", H - 34).attr("class", "ov-grid");
    svg.append("g").selectAll("text").data(ticks).join("text").attr("class", "ov-tk").attr("x", x).attr("y", H - 20).attr("text-anchor", "middle").text(function (t) { return E.times(t); });
    svg.append("text").attr("class", "ov-axt").attr("x", (L + W - R) / 2).attr("y", H - 4).attr("text-anchor", "middle").text(E.t("o1_x"));
    // summary strip: median spread by platform
    svg.append("text").attr("class", "ov-rlab").attr("x", L - 8).attr("y", 22).attr("text-anchor", "end").text(E.t("o1_med"));
    svg.append("line").attr("class", "ov-sep").attr("x1", 0).attr("x2", W).attr("y1", top - 14).attr("y2", top - 14);
    var ms = P.map(function (k, i) { return { k: k, v: meta.median_spread[k].median, i: i }; }).sort(function (a, b) { return a.v - b.v; });
    ms.forEach(function (m, j) {
      var cx = x(m.v), cy = 18;
      svg.append("circle").attr("cx", cx).attr("cy", cy).attr("r", 6).attr("fill", E.pcol(m.k)).attr("stroke", "#faf9f5").attr("stroke-width", 2);
      svg.append("text").attr("class", "ov-dl").attr("x", cx).attr("y", cy + 18 + (j % 2) * 14).attr("text-anchor", "middle")
        .text(E.pname(m.k) + " " + E.times(m.v));
    });
    var g = svg.append("g").attr("transform", "translate(0," + top + ")");
    rows.forEach(function (r, i) {
      var y = i * rowH + rowH / 2, row = g.append("g");
      row.append("text").attr("class", "ov-rlab").attr("x", L - 8).attr("y", y).attr("dy", "0.32em").attr("text-anchor", "end")
        .text(E.vi() ? r.s.label_vi : r.s.label_en);
      var vs = P.filter(function (k) { return r.c[k]; }).map(function (k) { return r.c[k].spread; });
      row.append("line").attr("class", "ov-range").attr("x1", x(d3.min(vs))).attr("x2", x(d3.max(vs))).attr("y1", y).attr("y2", y);
      P.forEach(function (k) {
        var c = r.c[k]; if (!c) return;
        row.append("circle").attr("cx", x(c.spread)).attr("cy", y).attr("r", ph ? 3.6 : 4.2).attr("fill", E.pcol(k))
          .attr("stroke", "#faf9f5").attr("stroke-width", 1)
          .on("pointerenter pointermove", function (ev) {
            E.card(ev.clientX, ev.clientY, E.pname(k) + " · " + (E.vi() ? r.s.label_vi : r.s.label_en),
              [[E.t("o1_card_s"), E.times(c.spread)], [E.t("o1_card_n"), E.int(c.n)], ["p10 – p90", E.usd(c.p10) + " – " + E.usd(c.p90)]], E.pcol(k));
          }).on("pointerleave", E.hideCard)
          .on("click", function () { location.href = E.chPage(E.PLAT[P.indexOf(k)].ch) + "#kw=" + r.s.slot; });
      });
    });
    var key = el("p", "ov-key"); E.PLAT.forEach(function (p) { var s = el("span", "ec-pchip", E.pname(p.k)); s.style.setProperty("--pc", p.col); key.appendChild(s); });
    f.insertBefore(key, f.firstChild);
    var list = E.PLAT.map(function (p) { return E.pname(p.k) + " " + E.times(meta.median_spread[p.k].median); }).join(", ");
    take("o1", E.t("o1_take", { k: E.int(meta.slots_ok), list: list, order: E.t(meta.spread_narrows_along_design ? "o1_order_yes" : "o1_order_not") }));
    take("o1c", E.t("o1_caveat"));
  }

  // ------------------------------------------------------------------ O2: small multiples of max/min ratios
  function o2(d) {
    var f = fig("o2"); if (!f) return;
    var W = f.clientWidth || 640, ph = W < 600, n = 3, gap = 18, pw = ph ? W : (W - gap * (n - 1)) / n, ph2 = 150;
    var wrap = el("div", "ov-sm"); f.appendChild(wrap);
    var maxF = 0; ["amazon", "shopify", "tiki"].forEach(function (k) { var c = d[k].hist.counts, s = d3.sum(c); maxF = Math.max(maxF, d3.max(c) / s); });
    ["amazon", "shopify", "tiki"].forEach(function (k) {
      var o = d[k], h = o.hist, tot = d3.sum(h.counts);
      var box = el("div", "ov-smi"); box.style.width = pw + "px"; wrap.appendChild(box);
      box.appendChild(el("p", "ov-smt", E.t("o2_" + k)));
      box.appendChild(el("p", "ov-smu", E.t("o2_unit", { n: E.int(o.groups), m: E.times(o.p50), e: E.pct(o.equal) })));
      var x = d3.scaleLinear().domain([h.lo, h.hi]).range([16, pw - 20]), y = d3.scaleLinear().domain([0, maxF]).range([ph2 - 26, 6]);
      var svg = d3.select(box).append("svg").attr("class", "ov-svg").attr("viewBox", "0 0 " + pw + " " + ph2).attr("width", pw).attr("height", ph2);
      var bw = x(h.lo + h.step) - x(h.lo);
      svg.selectAll("rect").data(h.counts).join("rect").attr("x", function (c, i) { return x(h.lo + i * h.step) + 1; }).attr("width", Math.max(1, bw - 2))
        .attr("y", function (c) { return y(c / tot); }).attr("height", function (c) { return y(0) - y(c / tot); })
        .attr("fill", k === "tiki" ? E.pcol("tiki") : E.pcol(k)).attr("rx", 1)
        .on("pointerenter pointermove", function (ev, c) {
          var i = h.counts.indexOf(c); E.card(ev.clientX, ev.clientY, E.pname(k), [E.t("o2_card", { n: E.int(c), a: E.times(Math.pow(10, h.lo + i * h.step)), b: E.times(Math.pow(10, h.lo + (i + 1) * h.step)) })]);
        }).on("pointerleave", E.hideCard);
      var mx = x(Math.min(h.hi, Math.log10(o.p50)));
      svg.append("line").attr("class", "ov-medl").attr("x1", mx).attr("x2", mx).attr("y1", 4).attr("y2", ph2 - 26);
      [1, 2, 5, 10].forEach(function (t) {
        var lt = Math.log10(t); if (lt < h.lo || lt > h.hi + 1e-9) return;
        svg.append("text").attr("class", "ov-tk").attr("x", x(lt)).attr("y", ph2 - 10).attr("text-anchor", "middle").text(E.times(t) + (lt >= h.hi ? "+" : ""));
      });
    });
    take("o2", E.t("o2_take", { a: E.times(d.amazon.p50), s: E.times(d.shopify.p50), t: E.times(d.tiki.p50) }));
    take("o2c", E.t("o2_caveat"));
  }

  var D = {};
  function drawAll() { if (D.meta) { o1(D.meta, D.hero); o2(D.o2); } }
  function init() {
    if (!doc.querySelector('[data-ov="o1"]')) return;
    E.whenSeen(doc.querySelector('[data-ov="o1"]'), function () {
      Promise.all(["meta.json", "hero.json", "o2.json"].map(function (n) { return E.data("overview", n); })).then(function (a) {
        D.meta = a[0]; D.hero = a[1]; D.o2 = a[2]; drawAll(); E.onLang(drawAll); E.onWidth(drawAll);
      }).catch(function (e) { E.warn(e); var f = doc.querySelector('[data-ov="o1"]'); if (f) f.textContent = E.t("fail"); });
    });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
