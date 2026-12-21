/* E-commerce atlas, Seller insights tab (Etsy chapter): S1 price distribution, S2 search-rank deciles, S3 tags,
   S4 rank-views correlation (S5 to S7 are in ecom_seller2.js, which needs the helpers exported here as EC.sx).
   Needs ecom_core.js (window.EC) and D3 7.9.0. Data: seller.json (built by web/build_web_etsy.py), plus the shared core.
   Descriptive wording only. Per-term figures follow EC.st.term and redraw on EC.on("term"). Text goes through EC.add. */
(function () {
  "use strict";
  var EC = window.EC, d3 = window.d3;
  if (!EC || !d3) return;
  var INK = "#23272b", MUTED = "#6b6f72", RULE = "#e4e1d8", PAPER = "#faf9f5", GREY = "#c8c5bc", DOT = "#8a8f92",
    LAND = "#ebe8df", RAMP = ["#efe6cf", "#d3bb8f", "#c49a62", "#ad7a45", "#8f5a32", "#6b3c26", "#45231c"];
  // gates (constants; sentences are built from the JSON numbers)
  var MIN_DEC = 10, GAP = 0.05, MIN_TAG = 30, MIN_RHO_N = 30;

  EC.add({
    pth: "{n}th", median: "median", rv_l: "Reviews", share_l: "Share", s1_axis: "Price in US$, log scale", s1_below: "Share of listings at or below this price",
    s1_smooth: "Smoothed estimate from the density curve.", s1_strip: "Median price by personalisation",
    s1_p: "Personalisable", s1_np: "Not personalisable",
    s1_take: "Half the listings for “{term}” cost less than {p50}; the middle eight in ten cost {p10} to {p90}.",
    s1_take2: " Listings that can be personalised have a median price of {a}, against {b} for the others; this compares medians only.",
    s1_note: "Latest snapshot of each listing, in US$ at European Central Bank rates of {fx}. Percentiles are not trimmed. Medians for personalisable listings are shown only with enough listings.",
    s2_photos: "Median photos", s2_video: "Share with a video", s2_title: "Median title length", s2_tags: "Share using all tags",
    s2_top: "top", s2_bot: "bottom", s2_first: "Top tenth", s2_last: "Bottom tenth", s2_mid: "Tenth {n} from the top",
    s2_rows: "{a} search rows, {b} matched to a listing snapshot", s2_few: "too few listings",
    s2_take: "Among the results collected for “{term}”, the top tenth has a median of {a} photos and {v} of listings with a video; the bottom tenth has {b} photos and {w}.",
    s2_cav: " This is one date and Etsy's default order; a pattern here is descriptive, since placement also goes with listing age.",
    s2_note: "Photos and video come from the listing's own snapshot, which exists for {share} of search rows (shown only where a tenth has enough such rows); title length (in characters) and tags use every search row. Each small chart has its own vertical scale. Search date: {date}, Etsy's default order.",
    s3_top: "Top {n} results", s3_rest: "The rest", s3_diff: "Difference", s3_pp: "percentage points", s3_few: "Not enough search rows for this term.",
    s3_take: "For “{term}”, the tag with the largest gap is “{tag}”: {a} of the top {n} results use it, against {b} of the rest.",
    s3_note: "Tags are sellers' own words, shown as entered. Shares are of the {nt} listings in the top positions and the {nr} others, among the search results collected on {date}.",
    s4_left: "← higher up, more views", s4_right: "higher up, fewer views →", s4_rho: "Spearman correlation", s4_n: "Listings with views", s4_click: "Click to show this term in the other figures.",
    s4_take: "The correlations are weak: the median across search terms is {rho}, and {k} of {m} are negative, which means higher-placed listings have more views.",
    s4_take2: " For “{term}” it is {r}.",
    s4_note: "Spearman rank correlation of search placement (one date, Etsy's default order) with lifetime views. Views are lifetime totals, so older listings have had longer to collect them; placement and listing age go together."
  }, {
    pth: "P{n}", median: "trung vị", rv_l: "Đánh giá", share_l: "Tỷ lệ", s1_axis: "Giá tính bằng US$, thang logarit", s1_below: "Tỷ lệ tin đăng có giá bằng hoặc thấp hơn mức này",
    s1_smooth: "Ước lượng làm mượt từ đường mật độ.", s1_strip: "Giá trung vị theo khả năng cá nhân hóa",
    s1_p: "Có thể cá nhân hóa", s1_np: "Không cá nhân hóa",
    s1_take: "Một nửa số tin đăng cho “{term}” có giá dưới {p50}; tám trong mười tin ở giữa có giá từ {p10} đến {p90}.",
    s1_take2: " Các tin có thể cá nhân hóa có giá trung vị {a}, so với {b} ở các tin còn lại; đây chỉ là so sánh trung vị.",
    s1_note: "Ảnh chụp mới nhất của từng tin đăng, quy ra US$ theo tỷ giá của Ngân hàng Trung ương châu Âu ngày {fx}. Các phân vị không bị cắt đuôi. Giá trung vị của tin có thể cá nhân hóa chỉ hiện khi đủ số tin.",
    s2_photos: "Số ảnh trung vị", s2_video: "Tỷ lệ có video", s2_title: "Độ dài tiêu đề trung vị", s2_tags: "Tỷ lệ dùng đủ số thẻ",
    s2_top: "đầu", s2_bot: "cuối", s2_first: "Một phần mười đầu", s2_last: "Một phần mười cuối", s2_mid: "Phần mười thứ {n} từ đầu",
    s2_rows: "{a} dòng kết quả tìm kiếm, {b} dòng khớp với ảnh chụp tin đăng", s2_few: "quá ít tin đăng",
    s2_take: "Trong kết quả thu thập cho “{term}”, một phần mười đầu có số ảnh trung vị là {a} và {v} tin có video; một phần mười cuối có {b} ảnh và {w}.",
    s2_cav: " Đây là một ngày và thứ tự mặc định của Etsy; quy luật ở đây chỉ mang tính mô tả, vì vị trí xếp hạng cũng đi cùng tuổi của tin đăng.",
    s2_note: "Ảnh và video lấy từ ảnh chụp riêng của tin đăng, có ở {share} số dòng kết quả (chỉ hiện khi một phần mười có đủ dòng như vậy); độ dài tiêu đề (tính bằng ký tự) và thẻ dùng mọi dòng kết quả. Mỗi biểu đồ nhỏ có thang dọc riêng. Ngày tìm kiếm: {date}, thứ tự mặc định của Etsy.",
    s3_top: "{n} kết quả đầu", s3_rest: "Phần còn lại", s3_diff: "Chênh lệch", s3_pp: "điểm phần trăm", s3_few: "Chưa đủ dòng kết quả cho từ khóa này.",
    s3_take: "Với “{term}”, thẻ có chênh lệch lớn nhất là “{tag}”: {a} trong {n} kết quả đầu dùng thẻ này, so với {b} ở phần còn lại.",
    s3_note: "Thẻ là từ do chính người bán chọn, giữ nguyên như đã nhập. Tỷ lệ tính trên {nt} tin ở các vị trí đầu và {nr} tin còn lại, trong kết quả tìm kiếm thu thập ngày {date}.",
    s4_left: "← xếp cao hơn, nhiều lượt xem hơn", s4_right: "xếp cao hơn, ít lượt xem hơn →", s4_rho: "Tương quan Spearman", s4_n: "Số tin có lượt xem", s4_click: "Bấm để xem từ khóa này ở các hình khác.",
    s4_take: "Các tương quan đều yếu: trung vị giữa các từ khóa là {rho}, và {k} trên {m} từ khóa có giá trị âm, nghĩa là tin xếp cao hơn có nhiều lượt xem hơn.",
    s4_take2: " Với “{term}” là {r}.",
    s4_note: "Tương quan hạng Spearman giữa vị trí tìm kiếm (một ngày, thứ tự mặc định của Etsy) và lượt xem tích lũy. Lượt xem là tổng từ trước đến nay nên tin đăng cũ có nhiều thời gian hơn để tích lũy; vị trí xếp hạng và tuổi tin đăng đi cùng nhau."
  });

  // ------------------------------------------------------------------ helpers
  function T() { return EC.termById[EC.st.term]; }
  function ph() { return EC.phone(); }
  function pct0(x) { return EC.pct(x, 0); }
  function fdate(iso) { return new Date(iso + "T12:00:00Z").toLocaleDateString(EC.vi() ? "vi-VN" : "en-GB", { day: EC.vi() ? "2-digit" : "numeric", month: EC.vi() ? "2-digit" : "long", year: "numeric", timeZone: "UTC" }); }
  function num1(v) { return EC.nf(v, v % 1 ? 1 : 0); }
  function nl(n) { return EC.t("n_list", { n: EC.nf(n) }); }
  function trunc(s, w) { var m = Math.max(4, Math.floor(w / (ph() ? 5.3 : 5.8))); return s.length > m ? s.slice(0, m - 1) + "…" : s; }
  function mk(host, w, h, label) {
    return d3.select(host).append("svg").attr("width", w).attr("height", h).attr("viewBox", "0 0 " + w + " " + h).attr("role", "img")
      .attr("aria-label", label || "").style("display", "block").style("font-family", "var(--sans)").style("font-size", (ph() ? 10.5 : 11) + "px");
  }
  function tx(p, x, y, s, o) {
    o = o || {};
    var e = p.append("text").attr("x", x).attr("y", y).attr("text-anchor", o.a || "start").attr("fill", o.c || MUTED).text(s);
    if (o.w) e.style("font-weight", o.w);
    if (o.s) e.style("font-size", o.s + "px");
    if (o.halo) e.attr("stroke", PAPER).attr("stroke-width", 3.5).attr("paint-order", "stroke").attr("stroke-linejoin", "round");
    return e;
  }
  function ln(p, x1, y1, x2, y2, c, w, dash) {
    var e = p.append("line").attr("x1", x1).attr("y1", y1).attr("x2", x2).attr("y2", y2).attr("stroke", c || RULE).attr("stroke-width", w || 1);
    if (dash) e.attr("stroke-dasharray", dash);
    return e;
  }
  function sub(host, text) { host.appendChild(EC.el("p", "ec-sub", text)); }
  function sdiff(d) { return (d >= 0 ? "+" : "−") + EC.nf(Math.abs(d) * 100, 0); }

  // figure runner: draws on mount, on language, width and (per-term figures) term changes
  function figure(id, load, render, perTerm) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-ec-fig="' + id + '"]'), function (f) {
      EC.mount(f, function () {
        var plot = f.querySelector(".ec-plot"), sec = f.closest(".ec-sec") || f.parentNode, take = sec.querySelector(".ec-take"), note = f.querySelector(".ec-note");
        return load().then(function (D) {
          function go() {
            if (!plot.clientWidth) return;
            try {
              plot.textContent = "";
              var r = render({ plot: plot, w: plot.clientWidth, D: D }) || {};
              if (take) { take.textContent = r.take || ""; take.hidden = !r.take; if (perTerm) hlTerm(take); }
              if (perTerm) { var hd = sec.querySelector("h2"); if (hd) hd.style.removeProperty("color"); }
              if (note) note.textContent = r.note || "";
              f.classList.remove("ec-failed");
            } catch (e) { EC.warn(e); f.classList.add("ec-failed"); }
          }
          go(); EC.onLang(go); EC.fitWidth(plot, go);
          if (perTerm) EC.on("term", go);
        });
      });
    });
  }
  function hlTerm(el) {   // the chosen term's name in the take sentence, in its curve colour (2026-12-15)
    var t = T(); if (!t) return;
    var name = EC.tlabel(t), txt = el.textContent, i = txt.indexOf(name);
    if (i < 0) return;
    el.textContent = "";
    el.appendChild(document.createTextNode(txt.slice(0, i)));
    var sp = EC.el("span", "ec-term", name); sp.style.color = EC.tcol ? EC.tcol(t, "txt", "light") : t.dark; sp.style.textDecorationColor = t.line; el.appendChild(sp);
    el.appendChild(document.createTextNode(txt.slice(i + name.length)));
  }
  function seller() { return EC.load("seller.json"); }
  function sellerOnly() { return EC.core().then(seller); }

  EC.sx = { T: T, ph: ph, pct0: pct0, fdate: fdate, num1: num1, nl: nl, trunc: trunc, mk: mk, tx: tx, ln: ln, sub: sub, figure: figure,
    sellerOnly: sellerOnly, INK: INK, MUTED: MUTED, RULE: RULE, PAPER: PAPER, GREY: GREY, DOT: DOT, RAMP: RAMP };

  // ------------------------------------------------------------------ S1 price distribution
  function drawS1(P) {
    var t = T(), S = P.D.s1, w = P.w, phn = ph(), L = Math.log10, rd = EC.ridges.terms[t.i];
    if (!rd || rd.id !== t.id) rd = EC.ridges.terms.filter(function (r) { return r.id === t.id; })[0];
    var d = EC.dens(rd.d), g = EC.grid, dg = g[1] - g[0];
    var dm = d3.max(d), i0 = 0, i1 = d.length - 1;   // crop the empty tails of the density (the curve is drawn on its own grid)
    while (i0 < i1 && d[i0] < dm * 0.012) i0++;
    while (i1 > i0 && d[i1] < dm * 0.012) i1--;
    var lo = Math.max(g[0], Math.min(g[i0], L(t.p10) - 0.12)), hi = Math.min(g[g.length - 1], Math.max(g[i1], L(t.p90) + 0.12));
    var m = { l: 10, r: 10, t: 46 }, H0 = phn ? 140 : 180, base = m.t + H0;
    var rows = [[EC.t("s1_p"), S.terms[t.i].n_p, S.terms[t.i].med_p], [EC.t("s1_np"), S.terms[t.i].n_np, S.terms[t.i].med_np]]
      .filter(function (r) { return r[1] >= S.min_n && r[2] != null; });
    var sy = base + 46, h = rows.length ? sy + 22 + rows.length * 40 : base + 40;
    var svg = mk(P.plot, w, h, EC.tlabel(t)), x = d3.scaleLinear([lo, hi], [m.l, w - m.r]);
    var y = d3.scaleLinear([0, d3.max(d) * 1.04], [base, m.t]), tot = d3.sum(d) * dg, cum = [], c = 0;
    for (var i = 0; i < d.length; i++) { c += d[i] * dg; cum.push(c / tot); }
    function cdf(l) { var f = (l - g[0]) / dg; return f <= 0 ? 0 : f >= d.length - 1 ? 1 : cum[Math.floor(f)] + (cum[Math.ceil(f)] - cum[Math.floor(f)]) * (f % 1); }
    // axis (log scale)
    ln(svg, m.l, base, w - m.r, base, GREY);
    var lab = [];   // tick labels: US$1, 10, 100, 1,000 first, then 2 and 5 times those where there is room
    [1, 10, 100, 1000, 2, 20, 200, 5, 50, 500].forEach(function (v) {
      var l = L(v); if (l < lo || l > hi) return;
      var major = v === 1 || v === 10 || v === 100 || v === 1000, px = x(l);
      if (!major && lab.some(function (q) { return Math.abs(q - px) < 64; })) return;
      lab.push(px);
      tx(svg, px, base + 17, EC.usd(v, 0), { a: "middle" });
    });
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 2000].forEach(function (v) {
      var l = L(v); if (l >= lo && l <= hi) ln(svg, x(l), base, x(l), base + 3, GREY);
    });
    tx(svg, w - m.r, base + 31, EC.t("s1_axis"), { a: "end" });
    // density
    svg.append("path").attr("d", d3.area().x(function (_, i) { return x(g[i]); }).y0(base).y1(function (v) { return y(v); })(d)).attr("fill", t.light);
    svg.append("path").attr("d", d3.line().x(function (_, i) { return x(g[i]); }).y(function (v) { return y(v); })(d)).attr("fill", "none").attr("stroke", t.line).attr("stroke-width", 1.5);
    // percentile ticks with labels
    var items = [["p50", 50, 0, "middle"], ["p10", 10, 1, "end"], ["p90", 90, 1, "start"], ["p25", 25, 2, "end"], ["p75", 75, 2, "start"]].filter(function (a) { return !phn || a[2] < 2; });
    var all = [["p10", 10], ["p25", 25], ["p50", 50], ["p75", 75], ["p90", 90]].map(function (a) { return { k: a[0], q: a[1], v: t[a[0]], x: x(L(t[a[0]])) }; });
    var placed = [];   // label extents: the 10th and 25th end at their tick, the 75th and 90th start at theirs
    items.forEach(function (a) {
      var v = t[a[0]], px = x(L(v)), an = a[3], off = an === "end" ? -3 : an === "start" ? 3 : 0, wd = 54;
      var x0 = an === "end" ? px + off - wd : an === "start" ? px + off : px - wd / 2, x1 = x0 + wd;
      if (x0 < 0 || x1 > w || placed.some(function (q) { return x0 < q[1] + 2 && x1 > q[0] - 2; })) return;
      placed.push([x0, x1]);
      tx(svg, px + off, m.t - 25, a[1] === 50 ? EC.t("median") : EC.t("pth", { n: a[1] }), { a: an });
      tx(svg, px + off, m.t - 12, EC.usd(v), { a: an, c: INK, w: a[1] === 50 ? 500 : 400 });
    });
    all.forEach(function (a) { ln(svg, a.x, m.t - 6, a.x, base, INK, a.q === 50 ? 1.3 : 0.8, a.q === 50 ? null : "2 2"); });
    // hover: cursor price and smoothed share at or below, snapping to a percentile tick
    var cur = ln(svg, 0, m.t, 0, base, INK, 0.8).style("display", "none");
    svg.append("rect").attr("x", m.l).attr("y", m.t - 30).attr("width", w - m.l - m.r).attr("height", H0 + 30).attr("fill", "transparent").style("cursor", "crosshair")
      .on("pointermove pointerenter", function (ev) {
        var px = d3.pointer(ev)[0], near = all.filter(function (a) { return Math.abs(a.x - px) < 7; })[0];
        var l = near ? L(near.v) : x.invert(px), price = near ? near.v : Math.pow(10, l);
        cur.style("display", null).attr("x1", x(l)).attr("x2", x(l));
        EC.tip.show(ev, EC.tcard({ h: EC.usd(price), sub: near ? (near.q === 50 ? EC.t("median") : EC.t("pth", { n: near.q })) : null, rows: [[EC.t("s1_below"), pct0(near ? near.q / 100 : cdf(l))]], m: near ? [] : [EC.t("s1_smooth")] }));
      }).on("pointerleave", function () { cur.style("display", "none"); EC.tip.hide(); });
    // personalisable vs not
    if (rows.length) {
      tx(svg, m.l, sy, EC.t("s1_strip"), { c: INK });
      rows.forEach(function (r, i) {
        var yy = sy + 20 + i * 40, px = x(L(r[2]));
        tx(svg, m.l, yy, r[0] + " · " + EC.usd(r[2]) + " · " + nl(r[1]), { c: INK });
        ln(svg, m.l, yy + 14, w - m.r, yy + 14, RULE);
        var dot = svg.append("circle").attr("cx", px).attr("cy", yy + 14).attr("r", 5).attr("fill", i ? PAPER : t.dark).attr("stroke", t.dark).attr("stroke-width", 1.5);
        var hit = svg.append("rect").attr("x", m.l).attr("y", yy - 12).attr("width", w - m.l - m.r).attr("height", 30).attr("fill", "transparent").datum(r);
        EC.hover(hit, function (q) { return { h: q[0], rows: [[EC.t("median"), EC.usd(q[2])], [EC.t("s5_list"), EC.nf(q[1])]] }; });
        dot.attr("pointer-events", "none");
      });
    }
    var o = { p50: EC.usd(t.p50), p10: EC.usd(t.p10), p90: EC.usd(t.p90), term: EC.tlabel(t) };
    var take = EC.t("s1_take", o);
    if (rows.length === 2) take += EC.t("s1_take2", { a: EC.usd(rows[0][2]), b: EC.usd(rows[1][2]) });
    return { take: take, note: EC.note(t) + " · " + EC.t("t_count", { n: EC.nf(t.n) }) + ". " + EC.t("s1_note", { fx: fdate(EC.meta.fx.date) }) };
  }

  // ------------------------------------------------------------------ S2 search-rank deciles
  function drawS2(P) {
    var t = T(), D = P.D.s2, rows = D.terms[t.i], w = P.w, cols = w >= 600 ? 4 : 2, gap = 14, pw = Math.floor((w - gap * (cols - 1)) / cols), H = ph() ? 124 : 134;
    var M = [{ k: "photos", n: "n_lst", f: num1, l: "s2_photos" }, { k: "video", n: "n_lst", f: pct0, l: "s2_video" },
      { k: "title", n: "n", f: function (v) { return EC.nf(v, 0); }, l: "s2_title" }, { k: "tags13", n: "n", f: pct0, l: "s2_tags" }];
    var grid = EC.el("div", "ec-s2"); grid.style.gridTemplateColumns = "repeat(" + cols + ", " + pw + "px)"; grid.style.gap = "10px " + gap + "px"; P.plot.appendChild(grid);
    var ok = function (r, mm) { return r[mm.k] != null && r[mm.n] >= MIN_DEC; };
    function dec(i) { return i === 0 ? EC.t("s2_first") : i === rows.length - 1 ? EC.t("s2_last") : EC.t("s2_mid", { n: i + 1 }); }
    M.forEach(function (mm) {
      var host = EC.el("div"); grid.appendChild(host);
      var svg = mk(host, pw, H, EC.t(mm.l)), m = { l: 8, r: 8, t: 36, b: 26 }, val = [];
      rows.forEach(function (r, i) { if (ok(r, mm)) val.push({ i: i, v: r[mm.k] }); });
      tx(svg, 0, 11, EC.t(mm.l), { c: INK, s: ph() ? 10.5 : 11 }).call(function (s) { var n = s.node(); if (n.getComputedTextLength && n.getComputedTextLength() > pw) s.text(trunc(EC.t(mm.l), pw)); });
      var x = d3.scaleLinear([0, rows.length - 1], [m.l + 4, pw - m.r - 4]);
      ln(svg, m.l, H - m.b, pw - m.r, H - m.b, GREY);
      rows.forEach(function (_, i) { ln(svg, x(i), H - m.b, x(i), H - m.b + 3, GREY); });
      tx(svg, m.l, H - 6, EC.t("s2_top")); tx(svg, pw - m.r, H - 6, EC.t("s2_bot"), { a: "end" });
      if (val.length >= 2) {
        var e = d3.extent(val, function (a) { return a.v; }), pad = (e[1] - e[0]) * 0.3 || Math.abs(e[0]) * 0.1 || 1;
        var y = d3.scaleLinear([Math.max(mm.f === pct0 ? 0 : -1e9, e[0] - pad), e[1] + pad], [H - m.b - 4, m.t]);
        ln(svg, m.l, y(val[0].v), pw - m.r, y(val[0].v), GREY, 0.8, "2 3");
        svg.append("path").attr("d", d3.line().x(function (a) { return x(a.i); }).y(function (a) { return y(a.v); }).defined(function (a) { return a; })(val))
          .attr("fill", "none").attr("stroke", t.dark).attr("stroke-width", 1.4);
        svg.selectAll("circle").data(val).enter().append("circle").attr("cx", function (a) { return x(a.i); }).attr("cy", function (a) { return y(a.v); }).attr("r", 2.6).attr("fill", t.dark);
        var f = val[0], l = val[val.length - 1];
        [[f, "start"], [l, "end"]].forEach(function (q) {
          var yy = y(q[0].v), above = yy > m.t + 6;
          tx(svg, x(q[0].i) + (q[1] === "start" ? -3 : 3), above ? yy - 7 : yy + 14, mm.f(q[0].v), { a: q[1], c: INK, halo: 1 });
        });
      } else tx(svg, pw / 2, H / 2, EC.t("s2_few"), { a: "middle" });
      var bw = (pw - m.l - m.r) / (rows.length - 1), hit = svg.selectAll("rect.b").data(rows).enter().append("rect").attr("class", "b")
        .attr("x", function (_, i) { return x(i) - bw / 2; }).attr("y", 14).attr("width", bw).attr("height", H - 14).attr("fill", "transparent");
      EC.hover(hit, function (r) {
        var i = rows.indexOf(r);
        return { h: dec(i), sub: EC.tlabel(t), rows: M.map(function (q) { return [EC.t(q.l), ok(r, q) ? q.f(r[q.k]) : "–"]; }), m: [EC.t("s2_rows", { a: EC.nf(r.n), b: EC.nf(r.n_lst) })] };
      });
    });
    var a = rows[0], b = rows[rows.length - 1], take = "";
    if (ok(a, M[0]) && ok(b, M[0]) && ok(a, M[1]) && ok(b, M[1]))
      take = EC.t("s2_take", { term: EC.tlabel(t), a: num1(a.photos), v: pct0(a.video), b: num1(b.photos), w: pct0(b.video) });
    return { take: take + EC.t("s2_cav"), note: EC.t("s2_note", { share: pct0(D.share_with_listing_row), date: fdate(D.date) }) };
  }

  // ------------------------------------------------------------------ S3 tags, dumbbell
  function drawS3(P) {
    var t = T(), D = P.D.s3, d = D.terms[t.i], tags = d.tags, w = P.w, phn = ph();
    if (d.n_top < MIN_TAG || d.n_rest < MIN_TAG || !tags.length) { P.plot.appendChild(EC.el("p", "ec-empty", EC.t("s3_few"))); return {}; }
    var rh = phn ? 22 : 24, lw = phn ? Math.round(w * 0.42) : 180, m = { l: lw, r: 12, t: 30, b: 26 }, h = m.t + tags.length * rh + m.b;
    var svg = mk(P.plot, w, h, EC.tlabel(t)), xm = d3.max(tags, function (a) { return Math.max(a[1], a[2]); }) * 1.1;
    var x = d3.scaleLinear([0, xm], [m.l, w - m.r]), base = h - m.b;
    x.ticks(phn ? 3 : 5).forEach(function (v) {
      ln(svg, x(v), m.t - 4, x(v), base, RULE, 0.7); tx(svg, x(v), base + 15, pct0(v), { a: "middle" });
    });
    svg.append("circle").attr("cx", m.l + 4).attr("cy", 8).attr("r", 4.5).attr("fill", t.dark);
    tx(svg, m.l + 13, 12, EC.t("s3_top", { n: EC.nf(D.top) }), { c: INK });
    var lx = m.l + 13 + (phn ? 86 : 100);
    svg.append("circle").attr("cx", lx).attr("cy", 8).attr("r", 4).attr("fill", PAPER).attr("stroke", MUTED).attr("stroke-width", 1.4);
    tx(svg, lx + 9, 12, EC.t("s3_rest"), { c: INK });
    var best = null;
    tags.forEach(function (a, i) {
      var yy = m.t + i * rh + rh / 2, gp = a[1] - a[2];
      if (!best || Math.abs(gp) > Math.abs(best[0])) best = [gp, a];
      tx(svg, m.l - 8, yy + 4, trunc(a[0], lw - 12), { a: "end", c: INK });
      ln(svg, x(Math.min(a[1], a[2])), yy, x(Math.max(a[1], a[2])), yy, GREY, 2);
      svg.append("circle").attr("cx", x(a[2])).attr("cy", yy).attr("r", 4).attr("fill", PAPER).attr("stroke", MUTED).attr("stroke-width", 1.4);
      svg.append("circle").attr("cx", x(a[1])).attr("cy", yy).attr("r", 4.5).attr("fill", t.dark);
    });
    var hit = svg.selectAll("rect.r").data(tags).enter().append("rect").attr("class", "r").attr("x", 0).attr("y", function (_, i) { return m.t + i * rh; })
      .attr("width", w).attr("height", rh).attr("fill", "transparent");
    EC.hover(hit, function (a) {
      return { h: a[0], sub: EC.tlabel(t), rows: [[EC.t("s3_top", { n: EC.nf(D.top) }), pct0(a[1])], [EC.t("s3_rest"), pct0(a[2])], [EC.t("s3_diff"), sdiff(a[1] - a[2]) + " " + EC.t("s3_pp")]] };
    });
    var take = best && Math.abs(best[0]) >= GAP ? EC.t("s3_take", { term: EC.tlabel(t), tag: best[1][0], a: pct0(best[1][1]), n: EC.nf(d.n_top), b: pct0(best[1][2]) }) : "";
    return { take: take, note: EC.note(t) + ". " + EC.t("s3_note", { nt: EC.nf(d.n_top), nr: EC.nf(d.n_rest), date: fdate(P.D.s2.date) }) };
  }

  // ------------------------------------------------------------------ S4 rho per term
  function drawS4(P) {
    var D = P.D.s4, cur = T(), w = P.w, phn = ph();
    var list = EC.terms.map(function (t) { var s = D.terms[t.i]; return { t: t, rho: s.rho, n: s.n }; })
      .filter(function (a) { return a.rho != null && a.n >= MIN_RHO_N; }).sort(function (a, b) { return a.rho - b.rho; });
    var rh = phn ? 17 : 19, lw = phn ? 112 : 160, m = { l: lw, r: 14, t: 6, b: phn ? 58 : 44 }, h = m.t + list.length * rh + m.b, base = h - m.b;
    var e = d3.extent(list, function (a) { return a.rho; }), lo = Math.min(e[0], 0) - 0.04, hi = Math.max(e[1], 0) + 0.04;
    var svg = mk(P.plot, w, h, EC.t("s4_rho")), x = d3.scaleLinear([lo, hi], [m.l, w - m.r]);
    d3.ticks(lo, hi, phn ? 4 : 8).forEach(function (v) { ln(svg, x(v), m.t, x(v), base, RULE, 0.7); tx(svg, x(v), base + 14, EC.nf(v, 1), { a: "middle" }); });
    ln(svg, x(0), m.t, x(0), base, INK, 1.1);
    tx(svg, 4, h - (phn ? 20 : 6), EC.t("s4_left")); tx(svg, w - 4, h - 6, EC.t("s4_right"), { a: "end" });
    var g = svg.selectAll("g.r").data(list).enter().append("g").attr("class", "r").style("cursor", "pointer");
    g.each(function (a, i) {
      var s = d3.select(this), yy = m.t + i * rh + rh / 2, on = a.t.id === cur.id;
      ln(s, x(0), yy, x(a.rho), yy, on ? a.t.dark : RULE, on ? 1.4 : 1);
      s.append("circle").attr("cx", x(a.rho)).attr("cy", yy).attr("r", on ? 5 : 3.4).attr("fill", on ? a.t.dark : DOT);
      tx(s, m.l - 8, yy + 4, trunc(EC.tlabel(a.t), lw - 12), { a: "end", c: on ? INK : MUTED, w: on ? 500 : 400 });
      s.append("rect").attr("x", 0).attr("y", yy - rh / 2).attr("width", w).attr("height", rh).attr("fill", "transparent");
    });
    EC.hover(g, function (a) { return { h: EC.tlabel(a.t), rows: [[EC.t("s4_rho"), EC.nf(a.rho, 2)], [EC.t("s4_n"), EC.nf(a.n)]], m: [EC.t("s4_click")] }; });
    g.on("click", function (_, a) { EC.set("term", a.t.id); });
    var neg = list.filter(function (a) { return a.rho < 0; }).length, mine = list.filter(function (a) { return a.t.id === cur.id; })[0];
    var take = D.median_rho == null ? "" : EC.t("s4_take", { rho: EC.nf(D.median_rho, 2), k: EC.nf(neg), m: EC.nf(list.length) });
    if (take && mine) take += EC.t("s4_take2", { term: EC.tlabel(cur), r: EC.nf(mine.rho, 2) });
    return { take: take, note: EC.t("s4_note") };
  }

  // ------------------------------------------------------------------ wiring
  figure("s1", sellerOnly, drawS1, true);
  figure("s2", sellerOnly, drawS2, true);
  figure("s3", sellerOnly, drawS3, true);
  figure("s4", sellerOnly, drawS4, true);
})();
