/* E-commerce atlas v2.1, overview section 4 "How wide do prices spread within one search?" (parts a and b; the heat table of
   part c is ecom_ov_sec1c.js). Data: data/ecommerce/overview/{meta,hero,spread.json,spread.bin}. D3 7.9.0.
   (a) For one search term (selector; default the hero's term), five horizontal price strips on one shared log US$ axis, one per
       platform in design order: the items between the 1st and 99th percentile as small dots (thinned to at most 300 per strip
       in the build), a shaded band from the 10th to the 90th percentile with ticks and prices at both ends, the median dot, and
       the spread (90th / 10th percentile) in large type at the right.
   (b) One row per platform: a box from the 25th to the 75th percentile of the spreads across the terms kept, a thick median mark
       with its value in large type, one faint dot per term. The take sentence is computed from the medians (it says whether they
       narrow along the design order).
   Both themes: the panel is a themed block (paper in Light, the navy stage in Dark); marks use EC.pcol(k, theme). */
(function () {
  "use strict";
  var E = window.EC, doc = document, D = {}, SL = null;
  E.add({
    sp_a_h: "One search term, five platforms", sp_a_ctl: "Search term",
    sp_how: "How to read: the spread compares the dearest tenth with the cheapest tenth. If the 10th percentile is US$5 and the 90th is US$50, the spread is 10×: the dearest items cost at least ten times the cheapest. Each dot is one item; the shaded band runs from the 10th to the 90th percentile; the large dot is the median.",
    sp_axis: "price per item, US$ (log scale)", sp_dots: "one dot = one item (between the 1st and 99th percentile)", sp_band: "10th to 90th percentile", sp_med: "median",
    sp_few: "not enough items", sp_median_only: "median only (10 to 29 items)", sp_n: "Items", sp_spread: "Spread", sp_p: "Percentiles 10 · 50 · 90",
    sp_open: "Click to open the chapter at this term",
    sp_b_h: "Typical spread by platform", sp_b_how: "Each row summarises one platform's spreads over the search terms it has enough items for: the box runs from the 25th to the 75th percentile of those spreads, the thick mark is their median, each faint dot is one term.",
    sp_b_axis: "spread: 90th-percentile price ÷ 10th-percentile price (log scale)", sp_b_terms: "{n} terms",
    sp_take: "Across {k} search terms, the median spread is {list}. {order}",
    sp_rules: "Every spread in this section uses the {k} search terms shared by the five platforms and the overview's rule of at least {n} items per platform and term.",
    sp_cmp: " The {p} chapter's headline ({c}) is computed over its own {t} search terms with that chapter's rules, so it differs from the {v} here.",
    sp_yes: "The medians narrow steadily along the design order, from {a} to {b}.",
    sp_no: "The medians do not narrow along the design order: {low} is the narrowest ({lv}), and the median rises again from {r1} ({v1}) to {r2} ({v2}).",
    sp_no2: " {top} has the widest median ({tv}).",
    sp_cav: "A spread within a search term mixes different goods (a cheap and a costly mug are both “coffee mug”): it measures the range of what a search returns, not the price gap for one product.",
    sp_card_term: "Search term"
  }, {
    sp_a_h: "Một từ khóa, năm nền tảng", sp_a_ctl: "Từ khóa",
    sp_how: "Cách đọc: độ phân tán so một phần mười đắt nhất với một phần mười rẻ nhất. Nếu phân vị 10 là US$5 và phân vị 90 là US$50 thì độ phân tán là 10×: các sản phẩm đắt nhất có giá ít nhất gấp mười lần các sản phẩm rẻ nhất. Mỗi chấm là một sản phẩm; dải tô màu chạy từ phân vị 10 tới phân vị 90; chấm lớn là trung vị.",
    sp_axis: "giá mỗi sản phẩm, US$ (thang log)", sp_dots: "một chấm = một sản phẩm (từ phân vị 1 tới phân vị 99)", sp_band: "phân vị 10 tới 90", sp_med: "trung vị",
    sp_few: "chưa đủ sản phẩm", sp_median_only: "chỉ có trung vị (10 đến 29 sản phẩm)", sp_n: "Sản phẩm", sp_spread: "Độ phân tán", sp_p: "Phân vị 10 · 50 · 90",
    sp_open: "Bấm để mở chương ở từ khóa này",
    sp_b_h: "Độ phân tán điển hình theo nền tảng", sp_b_how: "Mỗi hàng tóm tắt độ phân tán của một nền tảng qua các từ khóa có đủ sản phẩm: hộp chạy từ phân vị 25 tới phân vị 75 của các độ phân tán đó, vạch đậm là trung vị, mỗi chấm mờ là một từ khóa.",
    sp_b_axis: "độ phân tán: giá phân vị 90 ÷ giá phân vị 10 (thang log)", sp_b_terms: "{n} từ khóa",
    sp_take: "Qua {k} từ khóa, độ phân tán trung vị là {list}. {order}",
    sp_rules: "Mọi độ phân tán trong phần này dùng {k} từ khóa chung của năm nền tảng và quy tắc của trang tổng quan: ít nhất {n} sản phẩm cho mỗi nền tảng và từ khóa.",
    sp_cmp: " Con số chính của chương {p} ({c}) được tính trên {t} từ khóa riêng của chương đó theo quy tắc của chương, nên khác với {v} ở đây.",
    sp_yes: "Các trung vị hẹp dần theo thứ tự thiết kế, từ {a} tới {b}.",
    sp_no: "Các trung vị không hẹp dần theo thứ tự thiết kế: {low} hẹp nhất ({lv}), rồi trung vị tăng lại từ {r1} ({v1}) lên {r2} ({v2}).",
    sp_no2: " {top} có trung vị rộng nhất ({tv}).",
    sp_cav: "Độ phân tán trong một từ khóa gộp nhiều mặt hàng khác nhau (một chiếc cốc rẻ và một chiếc đắt đều là “cốc sứ”): nó đo khoảng giá của những gì một tìm kiếm trả về, không phải chênh lệch giá của một sản phẩm.",
    sp_card_term: "Từ khóa"
  });
  var K = { light: { ink: "#23272b", mut: "#5d6266", grid: "#e1dccf", bg: "#faf9f5" }, dark: { ink: "#f4f1e8", mut: "#a9b8c4", grid: "#2c3c49", bg: "#0b1620" } };
  E.spK = K;
  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function take(id, txt) { var t = doc.querySelector('[data-ov-take="' + id + '"]'); if (t) { t.textContent = txt || ""; t.hidden = !txt; } }
  function slotLabel(s) { var r = D.hero.slots[s]; return E.vi() ? r.label_vi : r.label_en; }
  function cellOf(k, s) { for (var i = 0; i < D.hero.cells.length; i++) { var c = D.hero.cells[i]; if (c.p === k && c.slot === s) return c; } return null; }
  function ptsOf(k, s) {
    var m = D.byCell[k + ":" + s]; if (!m) return [];
    var a = []; for (var i = 0; i < m.n; i++) a.push(Math.pow(10, D.pts[m.off + i] / 1000)); return a;
  }
  function jit(i, s) { var h = Math.sin((i + 1) * 12.9898 + s * 78.233) * 43758.5453; return h - Math.floor(h) - 0.5; }
  E.spJit = jit;
  function ticksFor(lo, hi, W) {
    var all = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000], out = [], lastX = -99, x = d3.scaleLog().domain([lo, hi]).range([0, W]);
    all.forEach(function (t) { if (t >= lo && t <= hi && x(t) - lastX >= 46) { out.push(t); lastX = x(t); } });
    return out;
  }

  // ------------------------------------------------------------------ (a) the five strips
  function partA(host) {
    var th = E.theme(), C = K[th], ph = doc.documentElement.clientWidth < 600;
    var W = Math.max(300, host.clientWidth || 640), L = ph ? 70 : 104, R = ph ? 62 : 100, rowH = ph ? 76 : 82, top = 14;
    var P = E.PLAT.map(function (p) { return p.k; }), s = D.slot;
    var cells = P.map(function (k) { return cellOf(k, s); });
    var lo = 1e9, hi = 0;
    cells.forEach(function (c, i) { if (c && c.status === "full") { var a = ptsOf(P[i], s); a.forEach(function (v) { lo = Math.min(lo, v); hi = Math.max(hi, v); }); lo = Math.min(lo, c.p10); hi = Math.max(hi, c.p90); } });
    if (!(hi > lo)) { lo = 1; hi = 100; }
    var x = d3.scaleLog().domain([lo / 1.2, hi * 1.2]).range([L, W - R]).clamp(true);
    var H = top + 5 * rowH + 52;
    var svg = d3.select(host).append("svg").attr("class", "ov-svg sp-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H).attr("role", "img").attr("aria-label", E.t("sp_a_h") + ": " + slotLabel(s));
    ticksFor(x.domain()[0], x.domain()[1], W - L - R).forEach(function (t) {
      svg.append("line").attr("class", "sp-grid").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top).attr("y2", H - 40);
      svg.append("text").attr("class", "sp-tk").attr("x", x(t)).attr("y", H - 25).attr("text-anchor", "middle").text(E.usd(t, t < 10 ? (t < 1 ? 2 : 0) : 0));
    });
    svg.append("text").attr("class", "sp-axt").attr("x", (L + W - R) / 2).attr("y", H - 6).attr("text-anchor", "middle").text(E.t("sp_axis"));
    P.forEach(function (k, i) {
      var c = cells[i], y = top + i * rowH + rowH / 2, col = E.pcol(k, th), g = svg.append("g").attr("class", "sp-row");
      g.append("circle").attr("cx", 6).attr("cy", y).attr("r", 4.5).attr("fill", col);
      g.append("text").attr("class", "sp-rn").attr("x", 16).attr("y", y).attr("dy", "0.34em").text(E.pname(k));
      var hit = g.append("rect").attr("x", 0).attr("y", y - rowH / 2).attr("width", W).attr("height", rowH).attr("fill", "transparent").style("cursor", "pointer");
      g.append("line").attr("class", "sp-base").attr("x1", L).attr("x2", W - R).attr("y1", y).attr("y2", y);
      var big = "–";
      if (c && c.status === "full") {
        var a = ptsOf(k, s), x10 = x(c.p10), x90 = x(c.p90);
        g.append("rect").attr("x", x10).attr("y", y - 18).attr("width", Math.max(2, x90 - x10)).attr("height", 36).attr("rx", 3).attr("fill", col).attr("opacity", th === "dark" ? 0.28 : 0.2);
        a.forEach(function (v, j) { g.append("circle").attr("cx", x(v)).attr("cy", y + jit(j, i) * 26).attr("r", ph ? 1.6 : 1.9).attr("fill", col).attr("opacity", th === "dark" ? 0.6 : 0.5); });
        [[x10, c.p10, "end"], [x90, c.p90, "start"]].forEach(function (e) {
          g.append("line").attr("class", "sp-tick").attr("x1", e[0]).attr("x2", e[0]).attr("y1", y - 22).attr("y2", y + 22);
          g.append("text").attr("class", "sp-pl").attr("x", e[0] + (e[2] === "end" ? -3 : 3)).attr("y", y - 26).attr("text-anchor", e[2]).text(E.usd(e[1]));
        });
        g.append("circle").attr("cx", x(c.p50)).attr("cy", y).attr("r", 5.5).attr("fill", C.ink).attr("stroke", col).attr("stroke-width", 2);
        big = E.times(c.spread);
      } else if (c && c.status === "median") {
        g.append("circle").attr("cx", x(c.p50)).attr("cy", y).attr("r", 5.5).attr("fill", C.ink).attr("stroke", col).attr("stroke-width", 2);
        g.append("text").attr("class", "sp-pl").attr("x", x(c.p50)).attr("y", y - 14).attr("text-anchor", "middle").text(E.t("sp_median_only"));
      } else g.append("text").attr("class", "sp-pl").attr("x", L + 6).attr("y", y).attr("dy", "0.34em").text(c && c.status === "out" ? E.t("few") : E.t("sp_few") + (c && c.n ? " (" + E.int(c.n) + ")" : ""));
      g.append("text").attr("class", "sp-big").attr("x", W - 4).attr("y", y).attr("dy", "0.36em").attr("text-anchor", "end").text(big);
      function cardf(ev) {
        var rows = [[E.t("sp_card_term"), slotLabel(s)]];
        if (!c || c.status === "few" || c.status === "out") rows.push(E.t("sp_few") + (c && c.n ? " (" + E.int(c.n) + ")" : ""));
        else {
          rows.push([E.t("sp_n"), E.int(c.n)]);
          if (c.status === "full") { rows.push([E.t("sp_p"), E.usd(c.p10) + " · " + E.usd(c.p50) + " · " + E.usd(c.p90)], [E.t("sp_spread"), E.times(c.spread)]); }
          else rows.push([E.t("sp_med"), E.usd(c.p50)], E.t("sp_median_only"));
        }
        rows.push(E.t("sp_open"));
        E.card(ev.clientX, ev.clientY, E.pname(k), rows, col);
      }
      hit.on("pointerenter pointermove", cardf).on("pointerleave", E.hideCard).on("click", function () { location.href = E.chPage(E.PLAT[i].ch) + "#kw=" + s; });
    });
  }

  // ------------------------------------------------------------------ (b) typical spread by platform
  function termSpreads() {
    var out = {}; E.PLAT.forEach(function (p) { out[p.k] = []; });
    D.hero.slots.forEach(function (r) { if (!r.ok) return; D.hero.cells.forEach(function (c) { if (c.slot === r.slot && c.status === "full" && c.spread) out[c.p].push({ v: c.spread, s: r.slot }); }); });
    return out;
  }
  function partB(host) {
    var th = E.theme(), C = K[th], ph = doc.documentElement.clientWidth < 600, ts = termSpreads();
    var W = Math.max(300, host.clientWidth || 640), L = ph ? 70 : 104, R = ph ? 70 : 104, rowH = ph ? 50 : 56, top = 8, H = top + 5 * rowH + 50;
    var all = []; E.PLAT.forEach(function (p) { ts[p.k].forEach(function (d) { all.push(d.v); }); });
    var x = d3.scaleLog().domain([Math.max(1.2, d3.min(all) / 1.15), d3.max(all) * 1.15]).range([L, W - R]).clamp(true);
    var svg = d3.select(host).append("svg").attr("class", "ov-svg sp-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H).attr("role", "img").attr("aria-label", E.t("sp_b_h"));
    [1.5, 2, 3, 5, 10, 20, 50].filter(function (t) { return t >= x.domain()[0] && t <= x.domain()[1]; }).forEach(function (t) {
      svg.append("line").attr("class", "sp-grid").attr("x1", x(t)).attr("x2", x(t)).attr("y1", top).attr("y2", H - 40);
      svg.append("text").attr("class", "sp-tk").attr("x", x(t)).attr("y", H - 25).attr("text-anchor", "middle").text(E.times(t));
    });
    svg.append("text").attr("class", "sp-axt").attr("x", (L + W - R) / 2).attr("y", H - 6).attr("text-anchor", "middle").text(E.t("sp_b_axis"));
    E.PLAT.forEach(function (p, i) {
      var v = ts[p.k].map(function (d) { return d.v; }).sort(d3.ascending), y = top + i * rowH + rowH / 2, col = E.pcol(p.k, th);
      var q1 = d3.quantile(v, 0.25), md = d3.median(v), q3 = d3.quantile(v, 0.75), g = svg.append("g");
      g.append("circle").attr("cx", 6).attr("cy", y).attr("r", 4.5).attr("fill", col);
      g.append("text").attr("class", "sp-rn").attr("x", 16).attr("y", y).attr("dy", "0.34em").text(E.pname(p.k));
      v.forEach(function (d, j) { g.append("circle").attr("cx", x(d)).attr("cy", y + jit(j, i + 9) * 22).attr("r", 2.4).attr("fill", col).attr("opacity", th === "dark" ? 0.4 : 0.32); });
      g.append("rect").attr("x", x(q1)).attr("y", y - 13).attr("width", Math.max(2, x(q3) - x(q1))).attr("height", 26).attr("rx", 3).attr("fill", col).attr("opacity", th === "dark" ? 0.3 : 0.22).attr("stroke", col).attr("stroke-width", 1.2);
      g.append("line").attr("x1", x(md)).attr("x2", x(md)).attr("y1", y - 17).attr("y2", y + 17).attr("stroke", C.ink).attr("stroke-width", 4).attr("stroke-linecap", "round");
      g.append("text").attr("class", "sp-big").attr("x", W - 4).attr("y", y).attr("dy", "0.36em").attr("text-anchor", "end").text(E.times(md));
      g.append("rect").attr("x", 0).attr("y", y - rowH / 2).attr("width", W).attr("height", rowH).attr("fill", "transparent")
        .on("pointerenter pointermove", function (ev) {
          E.card(ev.clientX, ev.clientY, E.pname(p.k), [[E.t("sp_b_terms", { n: E.int(v.length) }), ""], [E.t("sp_med"), E.times(md)], ["25th · 75th", E.times(q1) + " · " + E.times(q3)], ["min · max", E.times(v[0]) + " · " + E.times(v[v.length - 1])]], col);
        }).on("pointerleave", E.hideCard);
    });
    return ts;
  }
  // the take sentence, computed from the medians (design order = platform order)
  function takeText(ts) {
    var P = E.PLAT.map(function (p) { return p.k; }), m = P.map(function (k) { return d3.median(ts[k].map(function (d) { return d.v; })); });
    var list = P.map(function (k, i) { return E.pname(k) + " " + E.times(m[i]); }).join(", ");
    var narrows = m.every(function (v, i) { return i === 0 || v <= m[i - 1] + 1e-9; }), order;
    if (narrows) order = E.t("sp_yes", { a: E.pname(P[0]), b: E.pname(P[P.length - 1]) });
    else {
      var lo = m.indexOf(d3.min(m)), hiI = m.indexOf(d3.max(m)), r = -1;
      for (var i = 0; i < m.length - 1; i++) if (m[i + 1] > m[i] + 1e-9) { r = i; break; }
      if (r < 0) r = lo;
      order = E.t("sp_no", { low: E.pname(P[lo]), lv: E.times(m[lo]), r1: E.pname(P[r]), v1: E.times(m[r]), r2: E.pname(P[Math.min(P.length - 1, r + 1)]), v2: E.times(m[Math.min(P.length - 1, r + 1)]) }) +
        E.t("sp_no2", { top: E.pname(P[hiI]), tv: E.times(m[hiI]) });
    }
    // chapters whose own headline is a median spread (Etsy): say why it differs from the number here
    var cmp = "", ch = D.meta.chapters || {};
    P.forEach(function (k, i) {
      var c = ch[k] || {}, v = c.median_spread;
      if (typeof v === "number" && E.times(v) !== E.times(m[i])) cmp += E.t("sp_cmp", { p: E.pname(k), c: E.times(v), t: c.terms != null ? E.int(c.terms) : "", v: E.times(m[i]) });
    });
    return E.t("sp_take", { k: E.int(D.meta.slots_ok), list: list, order: order }) + cmp;
  }

  function draw() {
    var host = doc.querySelector('[data-ov="o1"]'); if (!host || !D.meta) return;
    host.textContent = "";
    var th = E.theme(); host.classList.toggle("ec-light", th === "light"); host.classList.toggle("ec-dark", th === "dark");
    var bar = el("div", "sp-bar"), lab = el("label", "sp-lab"); lab.appendChild(el("span", null, E.t("sp_a_ctl")));
    host.appendChild(el("h3", "ov-h3 sp-h", E.t("sp_a_h"))); host.appendChild(bar); bar.appendChild(lab);
    SL = E.slotSelect(lab, D.opts, D.slot, function (v) { D.slot = v; draw(); });
    host.appendChild(el("p", "sp-how", E.t("sp_how")));
    var key = el("p", "sp-key");
    [["sp-k-dot", "sp_dots"], ["sp-k-band", "sp_band"], ["sp-k-med", "sp_med"]].forEach(function (a) { key.appendChild(el("span", "sp-ki " + a[0], E.t(a[1]))); });
    host.appendChild(key);
    var a = el("div", "sp-a"); host.appendChild(a); partA(a);
    host.appendChild(el("h3", "ov-h3 sp-h", E.t("sp_b_h")));
    host.appendChild(el("p", "sp-how", E.t("sp_b_how") + " " + E.t("sp_rules", { k: E.int(D.meta.slots_ok), n: E.int(D.meta.thresholds.n_cell) })));
    var b = el("div", "sp-b"); host.appendChild(b); var ts = partB(b);
    take("o1", takeText(ts)); take("o1c", E.t("sp_cav"));
    var c = el("div", "sp-c"); host.appendChild(c);
    if (E.spHeat) E.spHeat(c, D);
  }

  function init() {
    var host = doc.querySelector('[data-ov="o1"]'); if (!host) return;
    E.whenSeen(host, function () {
      Promise.all([E.data("overview", "meta.json"), E.data("overview", "hero.json"), E.data("overview", "spread.json"), E.data("overview", "spread.bin")]).then(function (a) {
        D.meta = a[0]; D.hero = a[1]; D.sp = a[2]; D.pts = new Int16Array(a[3]); D.byCell = {};
        D.sp.cells.forEach(function (c) { D.byCell[c.p + ":" + c.slot] = c; });
        D.opts = D.hero.slots.map(function (r) { return { slot: r.slot, label_en: r.label_en, label_vi: r.label_vi, ok: r.ok, why_en: "fewer than 3 platforms with 30 items", why_vi: "dưới 3 nền tảng có 30 sản phẩm" }; });
        var k = E.kw(); D.slot = k != null && D.hero.slots[k] && D.hero.slots[k].ok ? k : D.meta.default_slot;
        draw(); E.onLang(draw); E.onWidth(draw); E.onTheme(draw);
        E.onHash(function () { var k2 = E.kw(); if (k2 != null && k2 !== D.slot && D.hero.slots[k2] && D.hero.slots[k2].ok) { D.slot = k2; draw(); } });
      }).catch(function (e) { E.warn(e); host.textContent = E.t("fail"); });
    });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
