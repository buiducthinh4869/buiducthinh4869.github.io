/* E-commerce atlas v2.1, overview section 4, part (c): the button "Show all 33 terms" opens a heat table (EC.spHeat, called by
   ecom_ov_sec1.js). Rows = search terms, columns = platforms in design order, cells coloured by the spread (90th / 10th
   percentile) on one sequential ramp per theme with the value printed; cells under the threshold (fewer than 30 items) are
   blank "–". Sort by term name or by the median of the row across platforms. Data: hero.json cells (no extra file). */
(function () {
  "use strict";
  var E = window.EC, doc = document, open = false, sortBy = "name";
  E.add({
    hm_show: "Show all {n} terms", hm_hide: "Hide the table", hm_h: "Spread by search term and platform",
    hm_how: "Each cell is the spread (90th ÷ 10th percentile) of one platform for one search term; a darker or brighter cell is a wider spread. A dash means the platform has fewer than 30 matching items for the term.",
    hm_term: "Search term", hm_med: "Median", hm_sort: "Sort by", hm_s_name: "term name", hm_s_med: "median across platforms",
    hm_leg: "narrower", hm_leg2: "wider"
  }, {
    hm_show: "Hiện cả {n} từ khóa", hm_hide: "Ẩn bảng", hm_h: "Độ phân tán theo từ khóa và nền tảng",
    hm_how: "Mỗi ô là độ phân tán (phân vị 90 ÷ phân vị 10) của một nền tảng với một từ khóa; ô đậm hơn hoặc sáng hơn là độ phân tán rộng hơn. Dấu gạch nghĩa là nền tảng có dưới 30 sản phẩm khớp với từ khóa.",
    hm_term: "Từ khóa", hm_med: "Trung vị", hm_sort: "Sắp xếp theo", hm_s_name: "tên từ khóa", hm_s_med: "trung vị qua các nền tảng",
    hm_leg: "hẹp hơn", hm_leg2: "rộng hơn"
  });
  // sequential ramps, light to strong for Light (paper), dark to bright for Dark (navy); ink picked by luminance
  var RAMP = {
    light: ["#f4efe2", "#ecdcb8", "#e3c184", "#d5a05a", "#bd7a35", "#9a5622", "#733a14"],
    dark: ["#1b2733", "#2f3a3a", "#4c4a30", "#70602e", "#9a7c30", "#c9a043", "#f0c878"]
  };
  function lum(h) { var n = parseInt(h.slice(1), 16), c = [n >> 16 & 255, n >> 8 & 255, n & 255].map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; }
  function inkOn(h) { return lum(h) > 0.34 ? "#23272b" : "#f4f1e8"; }
  function colour(th, v, lo, hi) {
    var t = (Math.log(v) - Math.log(lo)) / (Math.log(hi) - Math.log(lo)); t = Math.max(0, Math.min(0.9999, t));
    return RAMP[th][Math.floor(t * RAMP[th].length)];
  }
  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

  E.spHeat = function (host, D) {
    host.textContent = "";
    var n = D.hero.slots.length, btn = el("button", "se-btn sp-btn", E.t(open ? "hm_hide" : "hm_show", { n: E.int(n) }));
    btn.type = "button"; btn.setAttribute("aria-expanded", String(open)); host.appendChild(btn);
    btn.addEventListener("click", function () { open = !open; E.spHeat(host, D); });
    if (!open) return;
    var th = E.theme(), P = E.PLAT.map(function (p) { return p.k; });
    host.appendChild(el("h3", "ov-h3 sp-h", E.t("hm_h"))); host.appendChild(el("p", "sp-how", E.t("hm_how")));
    var by = {}; D.hero.cells.forEach(function (c) { if (c.status === "full" && c.spread) by[c.p + ":" + c.slot] = c.spread; });
    var rows = D.hero.slots.map(function (r) {
      var v = P.map(function (k) { return by[k + ":" + r.slot]; }), ok = v.filter(function (x) { return x; }).sort(function (a, b) { return a - b; });
      return { r: r, v: v, med: ok.length ? (ok.length % 2 ? ok[(ok.length - 1) / 2] : (ok[ok.length / 2 - 1] + ok[ok.length / 2]) / 2) : null };
    });
    var all = []; rows.forEach(function (r) { r.v.forEach(function (x) { if (x) all.push(x); }); }); all.sort(function (a, b) { return a - b; });
    var lo = all[Math.floor(all.length * 0.02)], hi = all[Math.floor(all.length * 0.98)];
    var sb = el("p", "sp-sort"); sb.appendChild(el("span", null, E.t("hm_sort") + " "));
    [["name", "hm_s_name"], ["med", "hm_s_med"]].forEach(function (s) {
      var b = el("button", "ec-cchip sp-chip", E.t(s[1])); b.type = "button"; b.setAttribute("aria-pressed", String(sortBy === s[0]));
      b.addEventListener("click", function () { sortBy = s[0]; E.spHeat(host, D); }); sb.appendChild(b);
    });
    host.appendChild(sb);
    // legend: the ramp
    var lg = el("p", "sp-key"); lg.appendChild(el("span", null, E.t("hm_leg") + " "));
    RAMP[th].forEach(function (c) { var i = el("i", "sp-sw"); i.style.background = c; lg.appendChild(i); });
    lg.appendChild(el("span", null, " " + E.t("hm_leg2"))); host.appendChild(lg);
    rows.sort(function (a, b) {
      if (sortBy === "med") return (b.med == null ? -1 : b.med) - (a.med == null ? -1 : a.med);
      var la = E.vi() ? a.r.label_vi : a.r.label_en, lb = E.vi() ? b.r.label_vi : b.r.label_en; return la.localeCompare(lb, E.vi() ? "vi" : "en");
    });
    var wrap = el("div", "sp-hwrap"), t = el("table", "sp-heat"), tr = el("tr"); t.appendChild(el("caption", "sp-cap", E.t("hm_h")));
    var thd = el("thead"); thd.appendChild(tr); t.appendChild(thd);
    [E.t("hm_term")].concat(P.map(function (k) { return E.pname(k); })).concat([E.t("hm_med")]).forEach(function (h, i) {
      var c = el("th", i === 0 ? "sp-th0" : "sp-thn", h); c.scope = "col"; if (i > 0 && i <= P.length) { var d = el("i", "sp-dot"); d.style.background = E.pcol(P[i - 1], th); c.insertBefore(d, c.firstChild); } tr.appendChild(c);
    });
    var tb = el("tbody");
    rows.forEach(function (r) {
      var row = el("tr"), h = el("th", "sp-th0", E.vi() ? r.r.label_vi : r.r.label_en); h.scope = "row"; row.appendChild(h);
      r.v.concat([r.med]).forEach(function (x, i) {
        var c = el("td", "sp-td", x ? E.times(x) : "–");
        if (x) { var bg = colour(th, x, lo, hi); c.style.background = bg; c.style.color = inkOn(bg); } else c.classList.add("sp-blank");
        if (i === P.length) c.classList.add("sp-medc");
        row.appendChild(c);
      });
      tb.appendChild(row);
    });
    t.appendChild(tb); wrap.appendChild(t); host.appendChild(wrap);
  };
})();
