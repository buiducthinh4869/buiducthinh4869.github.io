/* E-commerce atlas, chapter "Tiki and Lazada" (window.VN): helpers shared by the chapter's scripts: DOM and SVG builders,
   data loading (meta, points, lanes, seller, research), search-term labels, discount bands, lane statistics for the hover
   card, number helpers. Text lives in EC.add(en, vi) tables; tooltips use textContent only (EC.card). */
(function () {
  "use strict";
  var E = window.EC, V = window.VN = window.VN || {}, doc = document, NS = "http://www.w3.org/2000/svg";
  V.el = function (tag, cls, text) { var e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  V.sv = function (tag, attrs, text) {
    var e = doc.createElementNS(NS, tag), k;
    for (k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  };
  V.PL = ["lazada", "tiki"];
  V.PCOL = { lazada: "#e0608f", tiki: "#b83232" };
  V.BAND = ["#f2e4b8", "#e8b45e", "#d9782f", "#b8281f", "#6f7d88"];   // the hero's warm ramp on the dark stage
  V.BANDP = ["#e3cf98", "#d19a45", "#c0601f", "#a3211a", "#8b9399"];  // same ramp for figures on paper
  E.add({
    b0: "under 10%", b1: "10 to 25%", b2: "25 to 50%", b3: "50% or more", b4: "no discount",
    all_terms: "All search terms", vi_kw: "Vietnamese search word", items_n: "Items", med_price: "Median price", med_sold: "Median sold",
    share_sold: "Items showing sales", lz_round: "Lazada shows rounded counts (for example 1.1K).", few_items: "not enough items",
    v_band: "Price band of this dot", v_band_n: "Items in that band", v_disc: "By discount depth", n_a: "–", ph_item: "{n} items"
  }, {
    b0: "dưới 10%", b1: "10 đến 25%", b2: "25 đến 50%", b3: "từ 50% trở lên", b4: "không giảm giá",
    all_terms: "Mọi từ khóa", vi_kw: "Từ khóa tiếng Việt", items_n: "Sản phẩm", med_price: "Giá trung vị", med_sold: "Số đã bán trung vị",
    share_sold: "Sản phẩm có hiển thị số đã bán", lz_round: "Lazada hiển thị số đã làm tròn (ví dụ 1,1K).", few_items: "chưa đủ sản phẩm",
    v_band: "Khoảng giá của chấm này", v_band_n: "Sản phẩm trong khoảng đó", v_disc: "Theo mức giảm giá", n_a: "–", ph_item: "{n} sản phẩm"
  });
  V.bandName = function (i) { return E.t("b" + i); };
  V.slots = null;
  V.slotLabel = function (i, vi) { var s = V.slots[i]; return (vi == null ? E.vi() : vi) ? s.label_vi : s.label_en; };
  var P = {};
  V.load = function (name) { return P[name] || (P[name] = E.data("vn", name)); };
  V.meta = function () { return V.load("meta.json").then(function (m) { V.slots = m.slots; return m; }); };
  V.usdS = function (x) { var d = x < 1 ? 2 : x < 10 ? (Math.abs(x - Math.round(x)) < 1e-9 ? 0 : 1) : 0; return E.usd(x, d); };
  V.vndS = function (x) {   // compact VND: 26 nghìn / 2,6 triệu on the VI page, 26k / 2.6m on the EN page
    var vi = E.vi(), a = Math.abs(x), s;
    if (a >= 1e6) { s = E.nf(x / 1e6, a >= 1e7 ? 0 : 1) + (vi ? " triệu" : "m"); } else if (a >= 1e3) { s = E.nf(x / 1e3, 0) + (vi ? " nghìn" : "k"); } else s = E.nf(x, 0);
    return s + " ₫";
  };
  // price (US$) -> "US$12 (310 nghìn ₫)" on the VI page
  V.priceBoth = function (usd, rate) { return E.vi() ? V.usdS(usd) + " (" + V.vndS(usd * rate) + ")" : V.usdS(usd); };
  V.median = function (a) { if (!a.length) return null; var s = a.slice().sort(function (x, y) { return x - y; }), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
  // lane statistics from the hero's points: {n, bands[5], ls[], sd[]}
  var lanes = null;
  V.lane = function (pts, pl, slot) {
    if (!lanes) {
      lanes = [{}, {}]; var c = pts.cols, i;
      for (i = 0; i < pts.n; i++) {
        var L = lanes[c.plat[i]][c.slot[i]] || (lanes[c.plat[i]][c.slot[i]] = { n: 0, bands: [0, 0, 0, 0, 0], ls: [], sd: [] });
        L.n++; L.bands[c.band[i]]++; L.ls.push(c.ls[i]); if (c.sd[i] > 0) L.sd.push(c.sd[i]);
      }
    }
    return lanes[pl][slot] || { n: 0, bands: [0, 0, 0, 0, 0], ls: [], sd: [] };
  };
  V.EDGES = [0.1, 0.3, 1, 3, 10, 30, 100, 300, 1000, 3000, 10000];
  V.priceBand = function (usd) { var b = 0; for (var k = 0; k < V.EDGES.length - 1; k++) if (usd >= V.EDGES[k]) b = k; return b; };
  // slot select shared by the hero's explore row and the tabs below (hash kw)
  V.onKw = [];
  V.fail = function (fig) { if (fig) fig.classList.add("ec-failed"); };
  V.take = function (fig, txt) {
    var sec = fig.closest("section"), p = sec && sec.querySelector(".ec-take");
    if (p) p.textContent = txt || "";
  };
  V.table = function (host, head, rows, cls) {
    var t = V.el("table", "ec-tab" + (cls ? " " + cls : "")), tr = V.el("tr"), th;
    head.forEach(function (h, i) { th = V.el("th", i ? "n" : null, h); tr.appendChild(th); }); t.appendChild(tr);
    rows.forEach(function (r) { var x = V.el("tr"); r.forEach(function (c, i) { x.appendChild(V.el("td", i ? "n" : null, c)); }); t.appendChild(x); });
    host.appendChild(t); return t;
  };
})();
