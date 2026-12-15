/* E-commerce atlas, Amazon chapter: small helpers shared by the chapter's scripts (EC.am).
   Data: data/ecommerce/amazon/{meta,cols,layers,mini,seller,slots,research}.json through EC.data.
   v2.1: A.hero() loads meta + layers + cols and sorts the per-page prices for empirical shares (palettes: ecom_amazon_scene.js). Text tables in EC.add(en, vi);
   every number shown comes from those files. Tooltips are built with textContent only. */
(function () {
  "use strict";
  var E = window.EC;
  if (!E) return;
  var A = E.am = E.am || {};
  var doc = document, SVGNS = "http://www.w3.org/2000/svg";

  E.add({
    am_few: "not enough pages", am_few_n: "{n} pages, too few to read", am_med_only: "{n} pages, median only", am_n: "{n} pages",
    am_cat_other: "Other categories", am_zero_yes: "Import fee: zero", am_zero_no: "Import fee: charged",
    c_price: "Price", c_ship: "Shipping to Vietnam", c_imp: "Import fee", c_landed: "Landed total", c_ratio: "Landed / price", c_cat: "Category",
    am_loadfail: "The data for this figure could not be loaded."
  }, {
    am_few: "chưa đủ trang", am_few_n: "{n} trang, quá ít để đọc", am_med_only: "{n} trang, chỉ có trung vị", am_n: "{n} trang",
    am_cat_other: "Các nhóm khác", am_zero_yes: "Phí nhập khẩu: bằng không", am_zero_no: "Phí nhập khẩu: có thu",
    c_price: "Giá", c_ship: "Phí gửi về Việt Nam", c_imp: "Phí nhập khẩu", c_landed: "Tổng khi hàng tới nơi", c_ratio: "Tổng / giá", c_cat: "Nhóm hàng",
    am_loadfail: "Không tải được dữ liệu cho hình này."
  });


  // ------------------------------------------------------------------ v2.1: hero data (palettes, layer names and tick helpers live in ecom_amazon_scene.js,
  // which the overview page loads on its own)
  // share of sorted values below x
  A.below = function (arr, x) {
    var lo = 0, hi = arr.length;
    while (lo < hi) { var m = (lo + hi) >> 1; if (arr[m] < x) lo = m + 1; else hi = m; }
    return arr.length ? lo / arr.length : 0;
  };
  // hero data: {M: meta, L: layers, K: cols, G: groups by k (with .v = sorted per-page values by layer, .pts = per-page [p, ps, pi, psi]), ALL}
  A.hero = function () {
    return Promise.all([A.get("meta.json"), A.get("layers.json"), A.get("cols.json")]).then(function (r) {
      var M = r[0], L = r[1], K = r[2], n = K.p.length, i, k, ly, by = {};
      var g = L.groups.slice(); g.push(L.all);
      g.forEach(function (o) { by[o.k] = o; o.pts = []; });
      for (i = 0; i < n; i++) {
        var P = K.p[i], S = K.s[i], I = K.i[i], T = K.t[i], row = [P, P + S, P + I, T];
        by[K.c[i]].pts.push(row); L.all.pts.push(row);
      }
      g.forEach(function (o) {
        o.v = {};
        A.LAYERS.forEach(function (l, j) { o.v[l] = Float64Array.from(o.pts.map(function (q) { return q[j]; })).sort(); });
      });
      return { M: M, L: L, K: K, G: L.groups, ALL: L.all, by: by, grid: L.grid, axis: L.axis };
    });
  };

  A.el = function (tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  A.svg = function (tag, attrs, text) {
    var e = doc.createElementNS(SVGNS, tag), k;
    if (attrs) for (k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  };
  A.get = function (name) { return E.data("amazon", name); };
  A.all = function () { return Promise.all([A.get("meta.json"), A.get("cols.json")]); };
  // category label: full or short, by language
  A.cl = function (c, short) { return E.vi() ? (short ? c.sh_vi : c.vi) : (short ? c.sh_en : c.en); };
  A.sl = function (s) { return E.vi() ? s.vi : s.en; };
  A.col = { price: "#2a6fc0", ship: "#cfa75d", imp: "#9a3f86", ink: "#23272b", muted: "#6b6f72", rule: "#e4e1d8" };
  A.colDark = { price: "#3b82d1", ship: "#e3c48c", imp: "#b5589f" };
  A.fail = function (host) {
    var f = host.closest ? host.closest("figure, section") : null;
    if (f) f.classList.add("ec-failed");
  };
  // a text node from a template with {vars}
  A.p = function (cls, key, vars) { return A.el("p", cls, E.t(key, vars)); };
  A.redraw = function (fn) { E.onLang(fn); E.onWidth(fn); };
  A.width = function (el, min) { return Math.max(min || 280, Math.floor(el.getBoundingClientRect().width || el.clientWidth || 320)); };
  // cell rule for a category: n >= 30 full, 10-29 median only, below 10 too few
  A.cellNote = function (c) {
    var t = c.status;
    return t === "full" ? E.t("am_n", { n: E.int(c.n) }) : t === "median" ? E.t("am_med_only", { n: E.int(c.n) }) : E.t("am_few_n", { n: E.int(c.n) });
  };
  A.hide = function (e) { e.style.display = "none"; };
  // figure mount: A.mount("a1", ["seller.json","slots.json"], function (plot, take, data, fig) {...}); data is the list of JSON files.
  // Loads when the figure is near the screen, redraws on language, width and tab changes, and marks the figure failed on error.
  A.mount = function (name, files, draw, opt) {
    var fig = doc.querySelector('figure[data-am="' + name + '"]');
    if (!fig) return function () {};
    var plot = fig.querySelector(".ec-plot"), sec = fig.closest("section"), take = sec ? sec.querySelector(".ec-take") : null, data = null;
    function go() {
      if (!data || !fig.offsetWidth) return;
      plot.textContent = ""; if (take) take.textContent = "";
      E.hideCard();
      try { draw(plot, take, data, fig); } catch (e) { E.warn(e); A.fail(fig); }
    }
    E.whenSeen(fig, function () {
      Promise.all(files.map(A.get)).then(function (r) {
        data = r; go(); A.redraw(go); window.addEventListener("ec-tab", go);
      }).catch(function (e) { E.warn(e); A.fail(fig); });
    });
    return go;
  };
  // hover / tap card on an SVG element
  A.tip = function (el, title, rows, colour, nofocus) {
    function show(ev) { E.card(ev.clientX, ev.clientY, title(), rows(), colour); }
    el.addEventListener("mousemove", show); el.addEventListener("click", show);
    el.addEventListener("mouseleave", E.hideCard);
    if (nofocus) return;
    el.addEventListener("focus", function () { var r = el.getBoundingClientRect(); E.card(r.left + r.width / 2, r.top, title(), rows(), colour); });
    el.addEventListener("blur", E.hideCard);
    el.setAttribute("tabindex", "0");
  };
  // "1,000+" style lower-bound label of a "bought in past month" step
  A.bin = function (v) { return (v >= 1000 ? E.int(v / 1000) + "K" : E.int(v)) + "+"; };
  A.svgBox = function (w, h) { return A.svg("svg", { "class": "am-svg", viewBox: "0 0 " + w + " " + h, width: w, height: h, role: "img" }); };
})();
