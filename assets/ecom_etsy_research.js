/* E-commerce atlas, Etsy chapter: "Research notes" tab (version 1.0). Three figures that do not follow the term selector:
   r1 spread of prices against the median price, one dot per search term; r2 cents endings of US-dollar prices, overall and
   by price band; r3 median price and median search position by seller country, with the US median as reference.
   Numbers come from seller.json (r1, r2, r3), terms.json, countries.json and meta.json through window.EC (ecom_core.js).
   Text lives in EC.add(en, vi); no digit appears in a string, numbers are placeholders. Descriptive wording only. */
(function () {
  "use strict";
  var E = window.EC;
  if (!E || !window.d3) return;
  var INK = "#23272b", MUTED = "#6b6f72", RULE = "#e4e1d8";
  var R1_NONE = 0.2;     // |rho| below this: "no clear pattern"
  var R1_MIN_N = 8;      // search terms needed before the take is written
  var R2_MIN_BAND = 200; // prices needed in a band before it is quoted in the take
  var R2_MIN_ALL = 500;  // prices needed before the take is written
  var R2_FIT = 0.2;      // share ending in .99 or .95 needed before the take mentions left-digit pricing
  var R3_MIN_C = 6;      // countries needed before the take is written

  E.add({
    h_med: "Median price", h_p: "{p}th percentile", h_spread: "Spread (times)", h_n: "Priced listings",
    r1_x: "Median price per listing, US$ (log scale)", r1_y: "Spread of prices (times, log scale)",
    r1_aria: "Spread of prices against median price, one dot per search term",
    r1_none: "Across the {n} search terms, the spread of prices shows no clear pattern with the median price (Spearman correlation {rho}).",
    r1_up: "Dearer search terms tend to have wider spreads: across the {n} terms, the spread rises with the median price (Spearman correlation {rho}).",
    r1_dn: "Dearer search terms tend to have narrower spreads: across the {n} terms, the spread falls as the median price rises (Spearman correlation {rho}).",
    r1_ends: "For {a}, prices are {x} apart; for {b}, only {y}.",
    r1_note: "{n} search terms with enough priced listings; the other {k} of the {a} terms have fewer than {min} and are left out. Prices per listing in US$ at the ECB reference rates of {fx}; medians and percentiles are not trimmed. Etsy returns different things for different terms, so the dots compare what Etsy returns, not the same good.",
    r2_legend: "Ends in", r2_other: "other", r2_all: "All prices set in US dollars", r2_n: "{n} prices", r2_by: "By price band",
    r2_under: "under {p}", r2_over: "{p} or more", r2_aria: "Shares of price endings, overall and by price band",
    r2_e: "Ends in {e}", r2_cnt: "{s} ({n})",
    r2_a: "Of the {n} prices set in US dollars, {c} end in {e1} or {e2} and {z} end in {e3}, whole dollars.",
    r2_b: "In the band {a}, {c1} end in {e1} or {e2}; in the band {b}, {c2} do, and {z2} are whole dollars.",
    r2_c: "This fits left-digit pricing: buyers read the left digit first, so a price such as {a} can look closer to {b} than to {c}.",
    r2_note: "Only listings priced in US dollars ({n}); the cents are those of the listed price, before any conversion. Bands use the listed price in US$.",
    r3_x: "Median price per listing, US$ (log scale)", r3_x2: "Median search position (left is the top)",
    r3_us: "US median {v}", r3_us2: "US {v}", r3_lst: "{n} priced listings", r3_vs: "Against the US median", r3_pos: "Median search position",
    r3_aria: "Median price and median search position by seller country",
    r3_take: "Of the {n} other countries shown, {a} have a median price above the US median of {m} and {b} below. These gaps mix the products each country's sellers list, so they are descriptive, not like-for-like price differences.",
    r3_note: "Seller country: where the listing ships from, else the shop location. Countries with fewer than {min} priced listings are left out ({k} of {t}), among them {c}, with {vn} listings. Prices per listing in US$ at the ECB reference rates of {fx}. Search position is within each listing's own search term, one date, Etsy's default order."
  }, {
    h_med: "Giá trung vị", h_p: "Phân vị {p}", h_spread: "Độ phân tán (lần)", h_n: "Tin đăng có giá",
    r1_x: "Giá trung vị mỗi tin đăng, US$ (thang log)", r1_y: "Độ phân tán giá (lần, thang log)",
    r1_aria: "Độ phân tán giá theo giá trung vị, mỗi chấm là một từ khóa tìm kiếm",
    r1_none: "Trên {n} từ khóa tìm kiếm, độ phân tán giá chưa cho thấy quy luật rõ với giá trung vị (tương quan Spearman {rho}).",
    r1_up: "Từ khóa đắt hơn thường có độ phân tán rộng hơn: trên {n} từ khóa, độ phân tán tăng cùng giá trung vị (tương quan Spearman {rho}).",
    r1_dn: "Từ khóa đắt hơn thường có độ phân tán hẹp hơn: trên {n} từ khóa, độ phân tán giảm khi giá trung vị tăng (tương quan Spearman {rho}).",
    r1_ends: "Ở {a}, giá cách nhau {x}; ở {b}, chỉ {y}.",
    r1_note: "{n} từ khóa tìm kiếm có đủ tin đăng có giá; {k} từ khóa còn lại trong {a} từ khóa có dưới {min} tin đăng nên được bỏ ra. Giá mỗi tin đăng tính bằng US$ theo tỷ giá tham chiếu ECB ngày {fx}; trung vị và phân vị không cắt đuôi. Etsy trả về những thứ khác nhau cho từng từ khóa, nên các chấm so sánh những gì Etsy trả về, không phải cùng một món hàng.",
    r2_legend: "Đuôi giá", r2_other: "khác", r2_all: "Mọi mức giá đặt bằng đô la Mỹ", r2_n: "{n} mức giá", r2_by: "Theo dải giá",
    r2_under: "dưới {p}", r2_over: "từ {p}", r2_aria: "Tỷ trọng các đuôi giá, chung và theo dải giá",
    r2_e: "Kết thúc bằng {e}", r2_cnt: "{s} ({n})",
    r2_a: "Trong {n} mức giá đặt bằng đô la Mỹ, {c} kết thúc bằng {e1} hoặc {e2} và {z} kết thúc bằng {e3}, tức số đô la tròn.",
    r2_b: "Ở dải giá {a}, {c1} kết thúc bằng {e1} hoặc {e2}; ở dải giá {b}, {c2} như vậy, và {z2} là số đô la tròn.",
    r2_c: "Điều này khớp với kiểu định giá chữ số bên trái: người mua đọc chữ số đầu tiên trước, nên mức giá như {a} có thể trông gần {b} hơn {c}.",
    r2_note: "Chỉ gồm tin đăng đặt giá bằng đô la Mỹ ({n}); phần xu là của giá niêm yết, trước mọi phép quy đổi. Các dải dùng giá niêm yết tính bằng US$.",
    r3_x: "Giá trung vị mỗi tin đăng, US$ (thang log)", r3_x2: "Vị trí tìm kiếm trung vị (trái là đầu)",
    r3_us: "Trung vị Mỹ {v}", r3_us2: "Mỹ {v}", r3_lst: "{n} tin đăng có giá", r3_vs: "So với trung vị của Mỹ", r3_pos: "Vị trí tìm kiếm trung vị",
    r3_aria: "Giá trung vị và vị trí tìm kiếm trung vị theo nước người bán",
    r3_take: "Trong {n} nước còn lại được hiển thị, {a} nước có giá trung vị cao hơn trung vị của Mỹ ({m}) và {b} nước thấp hơn. Những chênh lệch này lẫn cả sự khác nhau về mặt hàng mà người bán mỗi nước đăng, nên chỉ mang tính mô tả, không phải chênh lệch giá trên cùng một hàng.",
    r3_note: "Nước người bán: nơi tin đăng giao hàng đi, nếu không có thì là nơi đặt cửa hàng. Các nước có dưới {min} tin đăng có giá được bỏ ra ({k} trong {t} nước), trong đó có {c}, với {vn} tin đăng. Giá mỗi tin đăng tính bằng US$ theo tỷ giá tham chiếu ECB ngày {fx}. Vị trí tìm kiếm tính trong từ khóa của chính tin đăng, một ngày, theo thứ tự mặc định của Etsy."
  });

  // ------------------------------------------------------------------ helpers
  function fdate(s) {
    return new Date(s + "T12:00:00Z").toLocaleDateString(E.vi() ? "vi-VN" : "en-GB", { day: E.vi() ? "2-digit" : "numeric", month: E.vi() ? "2-digit" : "long", year: "numeric", timeZone: "UTC" });
  }
  function svgIn(plot, w, h, label) {
    return d3.select(plot).append("svg").attr("class", "ec-rsvg").attr("width", w).attr("height", h)
      .attr("viewBox", "0 0 " + w + " " + h).attr("role", "img").attr("aria-label", label);
  }
  function tw(svg, s, weight) {   // text width in the svg's own font
    var t = svg.append("text").attr("class", "ec-meas").style("font-weight", weight || 400).text(s);
    var v = t.node().getComputedTextLength(); t.remove(); return v;
  }
  function logTicks(lo, hi) {
    var out = [], k0 = Math.floor(Math.log10(lo)), k1 = Math.ceil(Math.log10(hi));
    for (var k = k0; k <= k1; k++) [1, 2, 5].forEach(function (m) { var v = m * Math.pow(10, k); if (v >= lo && v <= hi) out.push(v); });
    return out;
  }
  function usd(x, dp) { return E.usd(x, dp).replace(/ /g, "\u00a0"); }   // no line break between the number and US$ in Vietnamese
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function sectionOf(fig) { return fig.closest("section") || fig.parentNode; }
  function setText(el, s) { if (el) el.textContent = s || ""; }
  function reg(name, render) {
    document.querySelectorAll('[data-ec-fig="' + name + '"]').forEach(function (fig) {
      E.mount(fig, function () {
        return E.load("seller.json").then(function (S) {
          var plot = fig.querySelector(".ec-plot");
          var go = function () {
            var w = plot.clientWidth; if (!w) return;
            plot.textContent = ""; fig.classList.remove("ec-failed");
            try { render(fig, plot, S, w); } catch (e) { E.warn(e); fig.classList.add("ec-failed"); }
          };
          go(); E.onLang(go); E.fitWidth(plot, go);
          if (document.fonts && document.fonts.ready) document.fonts.ready.then(go);   // label widths are measured, so redraw once the fonts are in
        });
      });
    });
  }

  // ------------------------------------------------------------------ R1: spread against median price
  reg("r1", function (fig, plot, S, w) {
    var R = S.r1, terms = E.terms, phone = w < 520, W = Math.min(w, 860), h = phone ? 380 : 440;
    var m = { t: 26, r: 14, b: 44, l: 34 };
    var med = d3.extent(terms, function (t) { return t.p50; }), spr = d3.extent(terms, function (t) { return t.spread; });
    var x = d3.scaleLog().domain([med[0] * 0.8, med[1] * 1.25]).range([m.l, W - m.r]);
    var y = d3.scaleLog().domain([spr[0] * 0.8, spr[1] * 1.25]).range([h - m.b, m.t]);
    var svg = svgIn(plot, W, h, E.t("r1_aria"));
    var fmt = function (v) { return E.nf(v, v < 1 ? 1 : 0); };
    svg.append("g").attr("class", "grid").attr("transform", "translate(0," + (h - m.b) + ")")
      .call(d3.axisBottom(x).tickValues(logTicks(x.domain()[0], x.domain()[1])).tickSize(-(h - m.t - m.b)).tickFormat(fmt)).select(".domain").remove();
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)")
      .call(d3.axisLeft(y).tickValues(logTicks(y.domain()[0], y.domain()[1])).tickSize(-(W - m.l - m.r)).tickFormat(fmt)).select(".domain").remove();
    svg.append("text").attr("x", W - m.r).attr("y", h - 8).attr("text-anchor", "end").text(E.t("r1_x"));
    svg.append("text").attr("x", 0).attr("y", 10).text(E.t("r1_y"));
    var pts = terms.map(function (t) { return { t: t, x: x(t.p50), y: y(t.spread) }; });
    var rad = phone ? 5.5 : 6.5;
    svg.append("g").selectAll("circle").data(pts).join("circle").attr("class", "ec-dot").attr("cx", function (d) { return d.x; })
      .attr("cy", function (d) { return d.y; }).attr("r", rad).attr("fill", function (d) { return d.t.dark; });
    // labels for the extremes: widest, tightest, dearest, cheapest; each placed where it overlaps no dot and no other label
    function by(f, sign) { return pts.slice().sort(function (a, b) { return sign * (f(a.t) - f(b.t)); })[0]; }
    var picks = [by(function (t) { return t.spread; }, -1), by(function (t) { return t.spread; }, 1),
      by(function (t) { return t.p50; }, -1), by(function (t) { return t.p50; }, 1)].filter(function (p, i, a) { return a.indexOf(p) === i; });
    var placed = [], LH = 13, gap = rad + 3;
    function hit(a, b) { return a.x0 < b.x1 && a.x1 > b.x0 && a.y0 < b.y1 && a.y1 > b.y0; }
    picks.forEach(function (p) {
      var s = E.tlabel(p.t), lw = tw(svg, s), c = [
        [p.x + gap, p.y - LH / 2], [p.x - gap - lw, p.y - LH / 2], [p.x - lw / 2, p.y - gap - LH], [p.x - lw / 2, p.y + gap],
        [p.x + gap - 2, p.y - gap - LH + 3], [p.x - gap - lw + 2, p.y - gap - LH + 3], [p.x + gap - 2, p.y + gap - 3], [p.x - gap - lw + 2, p.y + gap - 3]];
      var pick = null;
      for (var i = 0; i < c.length && !pick; i++) {
        var b = { x0: c[i][0], x1: c[i][0] + lw, y0: c[i][1], y1: c[i][1] + LH };
        if (b.x0 < 2 || b.x1 > W - 2 || b.y0 < m.t - 8 || b.y1 > h - m.b) continue;
        if (placed.some(function (q) { return hit(b, q); })) continue;
        if (pts.some(function (q) { return hit(b, { x0: q.x - rad - 1, x1: q.x + rad + 1, y0: q.y - rad - 1, y1: q.y + rad + 1 }); })) continue;
        pick = b;
      }
      if (!pick) pick = { x0: Math.min(Math.max(2, c[0][0]), W - 2 - lw), x1: 0, y0: c[0][1], y1: c[0][1] + LH };
      pick.x1 = pick.x0 + lw; placed.push(pick);
      svg.append("text").attr("class", "ec-lab halo").attr("x", pick.x0).attr("y", pick.y0 + LH - 3).text(s);
    });
    // hover (larger invisible targets, for touch)
    var hits = svg.append("g").selectAll("circle").data(pts).join("circle").attr("class", "ec-hitc").attr("cx", function (d) { return d.x; })
      .attr("cy", function (d) { return d.y; }).attr("r", phone ? 11 : 10)
      .attr("aria-label", function (d) { return E.tlabel(d.t); });
    E.hover(hits, function (d) {
      var t = d.t;
      return { h: E.tlabel(t), sub: E.note(t), rows: [[E.t("h_med"), usd(t.p50)], [E.t("h_p", { p: 10 }), usd(t.p10)],
        [E.t("h_p", { p: 90 }), usd(t.p90)], [E.t("h_spread"), E.times(t.spread)], [E.t("h_n"), E.nf(t.n)]] };
    });
    // take
    var take = "", rho = R.rho, a = by(function (t) { return t.spread; }, -1), b = by(function (t) { return t.spread; }, 1);
    if (rho != null && R.n >= R1_MIN_N) {
      var key = Math.abs(rho) < R1_NONE ? "r1_none" : rho > 0 ? "r1_up" : "r1_dn";
      take = E.t(key, { n: E.nf(R.n), rho: E.nf(rho, 2) }) + " " +
        E.t("r1_ends", { a: E.tlabel(a.t), x: E.times(a.t.spread), b: E.tlabel(b.t), y: E.times(b.t.spread) });
    }
    setText(sectionOf(fig).querySelector(".ec-take"), take);
    var M = E.meta, k = M.counts.terms_all - M.counts.terms_kept;
    setText(fig.querySelector(".ec-note"), E.t("r1_note", { n: E.nf(R.n), k: E.nf(k), a: E.nf(M.counts.terms_all), min: E.nf(M.thresholds.min_term_n), fx: fdate(M.fx.date) }));
  });

  // ------------------------------------------------------------------ R2: cents endings
  reg("r2", function (fig, plot, S, w) {
    var R = S.r2, W = Math.min(w, 720), phone = w < 520;
    var KEYS = ["99", "95", "00", "50", "other"];
    var FILL = { "99": INK, "95": "#5c6165", "00": "#9a9d9f", "50": "#c9cacb", other: "#ebe9e0" };
    var TXT = { "99": "#fff", "95": "#fff", "00": INK, "50": INK, other: INK };
    var name = function (k) { return k === "other" ? E.t("r2_other") : "." + k; };
    function band(b, lower) {
      var s;
      if (b.lo === 0) s = E.t("r2_under", { p: usd(b.hi, 0) });
      else if (b.hi == null) s = E.t("r2_over", { p: usd(b.lo, 0) });
      else s = E.vi() ? E.nf(b.lo) + "–" + E.nf(b.hi) + "\u00a0US$" : "US$" + E.nf(b.lo) + "–" + E.nf(b.hi);
      return lower ? s : cap(s);
    }
    var rows = [{ lab: E.t("r2_all"), d: R.all, all: true }].concat(R.bands.map(function (b) { return { lab: band(b), d: b }; }));
    var step = 46, top = 34, extra = 26, h = top + rows.length * step + extra + 6;
    var svg = svgIn(plot, W, h, E.t("r2_aria"));
    // legend
    var lx = 0;
    svg.append("text").attr("x", 0).attr("y", 11).text(E.t("r2_legend"));
    lx = tw(svg, E.t("r2_legend")) + 10;
    KEYS.forEach(function (k) {
      svg.append("rect").attr("x", lx).attr("y", 2).attr("width", 11).attr("height", 11).attr("fill", FILL[k]).attr("stroke", RULE);
      svg.append("text").attr("x", lx + 15).attr("y", 11).text(name(k));
      lx += 15 + tw(svg, name(k)) + (phone ? 10 : 16);
    });
    var bw = W, hits = [];
    rows.forEach(function (r, i) {
      var y0 = top + i * step + (r.all ? 0 : extra);
      if (i === 1) svg.append("text").attr("x", 0).attr("y", y0 - 14).attr("class", "ec-sub").text(E.t("r2_by"));
      svg.append("text").attr("x", 0).attr("y", y0 + 10).attr("class", "k").text(r.lab);
      svg.append("text").attr("x", bw).attr("y", y0 + 10).attr("text-anchor", "end").text(E.t("r2_n", { n: E.nf(r.d.n) }));
      var cx = 0;
      KEYS.forEach(function (k) {
        var sh = r.d[k] / r.d.n, sw = sh * bw;
        svg.append("rect").attr("x", cx).attr("y", y0 + 16).attr("width", Math.max(0, sw - 1)).attr("height", 18).attr("fill", FILL[k]);
        if (sw >= 30) svg.append("text").attr("x", cx + (sw - 1) / 2).attr("y", y0 + 29).attr("text-anchor", "middle").style("fill", TXT[k]).attr("class", "ec-in").text(E.pct(sh, 0));
        cx += sw;
      });
      hits.push({ r: r, y: y0 + 4 });
    });
    var hs = svg.append("g").selectAll("rect").data(hits).join("rect").attr("class", "ec-rhit").attr("x", 0).attr("y", function (d) { return d.y; })
      .attr("width", bw).attr("height", 34).attr("aria-label", function (d) { return d.r.lab; });
    E.hover(hs, function (d) {
      return { h: d.r.lab, sub: E.t("r2_n", { n: E.nf(d.r.d.n) }), rows: KEYS.map(function (k) {
        return [k === "other" ? cap(E.t("r2_other")) : E.t("r2_e", { e: name(k) }), E.t("r2_cnt", { s: E.pct(d.r.d[k] / d.r.d.n, 1), n: E.nf(d.r.d[k]) })];
      }) };
    });
    // take
    var A = R.all, parts = [];
    if (A.n >= R2_MIN_ALL) {
      var ch = function (d) { return (d["99"] + d["95"]) / d.n; };
      parts.push(E.t("r2_a", { n: E.nf(A.n), c: E.pct(ch(A)), z: E.pct(A["00"] / A.n), e1: name("99"), e2: name("95"), e3: name("00") }));
      var ok = R.bands.filter(function (b) { return b.n >= R2_MIN_BAND; });
      if (ok.length >= 2) {
        var lo = ok[0], hi = ok[ok.length - 1];
        parts.push(E.t("r2_b", { a: band(lo, true), b: band(hi, true), c1: E.pct(ch(lo)), c2: E.pct(ch(hi)), z2: E.pct(hi["00"] / hi.n), e1: name("99"), e2: name("95") }));
      }
      if (ch(A) >= R2_FIT) parts.push(E.t("r2_c", { a: usd(9.99), b: usd(9, 0), c: usd(10, 0) }));
    }
    setText(sectionOf(fig).querySelector(".ec-take"), parts.join(" "));
    setText(fig.querySelector(".ec-note"), E.t("r2_note", { n: E.nf(A.n) }));
  });

  // ------------------------------------------------------------------ R3: countries
  reg("r3", function (fig, plot, S, w) {
    var R = S.r3, M = E.meta, phone = w < 780, W = Math.min(w, 860);
    var rows = R.countries.map(function (i) { return E.cByIso[i]; }).filter(Boolean).sort(function (a, b) { return b.median_usd - a.median_usd; });
    var us = E.cByIso.US, usM = R.us_median, usP = us ? us.median_pos : null;
    var probe = svgIn(plot, W, 10, E.t("r3_aria"));
    var L = Math.min(150, Math.max(90, d3.max(rows, function (c) { return tw(probe, E.cname(c.iso2), c.iso2 === "US" ? 500 : 400); }) + 14));
    var rowH = 22, top = 42, axisH = 34, n = rows.length, block = top + n * rowH + axisH;
    var gapP = 26, pw = phone ? 0 : (W - L - gapP - 8) / 2;
    var H = phone ? 2 * block + 8 : block;
    probe.attr("height", H).attr("viewBox", "0 0 " + W + " " + H);
    var svg = probe, hits = [];
    var pmax = Math.ceil((d3.max(rows, function (c) { return c.median_pos; }) + 0.04) * 10) / 10;
    var mext = d3.extent(rows.concat([{ median_usd: usM }]), function (c) { return c.median_usd; });
    function panel(o) {   // o: y (top of block), x0, x1, kind, labels, title, hit
      var kindA = o.kind === "a";
      var sc = kindA ? d3.scaleLog().domain([mext[0] * 0.85, mext[1] * 1.15]) : d3.scaleLinear().domain([0, pmax]);
      sc.range([o.x0 + 6, o.x1 - 6]);
      var ref = kindA ? usM : usP, yb = o.y + top + n * rowH;
      var ticks = kindA ? logTicks(sc.domain()[0], sc.domain()[1]) : d3.ticks(0, pmax, phone ? 4 : 5);
      var g = svg.append("g").attr("class", "grid").attr("transform", "translate(0," + yb + ")")
        .call(d3.axisBottom(sc).tickValues(ticks).tickSize(-(n * rowH)).tickFormat(function (v) { return E.nf(v, kindA ? (v < 1 ? 1 : 0) : 1); }));
      g.select(".domain").remove();
      svg.append("text").attr("x", phone ? 0 : o.x0).attr("y", o.y + 11).text(o.title);
      if (ref != null) {
        var rx = sc(ref), lab = kindA ? E.t("r3_us", { v: usd(ref) }) : E.t("r3_us2", { v: E.nf(ref, 2) }), lw = tw(svg, lab);
        var anchor = rx + lw / 2 > o.x1 ? "end" : rx - lw / 2 < o.x0 ? "start" : "middle";
        svg.append("text").attr("class", "ec-ref").attr("x", anchor === "end" ? o.x1 : anchor === "start" ? Math.max(o.x0, rx - 4) : rx).attr("y", o.y + 30).attr("text-anchor", anchor).text(lab);
        svg.append("line").attr("class", "ec-refl").attr("x1", rx).attr("x2", rx).attr("y1", o.y + 36).attr("y2", yb);
      }
      rows.forEach(function (c, i) {
        var cy = o.y + top + i * rowH + rowH / 2, v = kindA ? c.median_usd : c.median_pos, isUS = c.iso2 === "US";
        if (o.labels) svg.append("text").attr("class", isUS ? "k" : "").attr("x", L - 8).attr("y", cy + 4).attr("text-anchor", "end")
          .style("font-weight", isUS ? 500 : 400).text(E.cname(c.iso2));
        if (ref != null && !isUS) svg.append("line").attr("class", "ec-stem").attr("x1", sc(ref)).attr("x2", sc(v)).attr("y1", cy).attr("y2", cy);
        svg.append("circle").attr("class", "ec-dot").attr("cx", sc(v)).attr("cy", cy).attr("r", isUS ? 5.5 : 4.5).attr("fill", INK);
        if (o.hit) hits.push({ c: c, y: o.y + top + i * rowH });
      });
    }
    if (phone) {
      panel({ y: 0, x0: L, x1: W - 8, kind: "a", labels: true, title: E.t("r3_x"), hit: true });
      panel({ y: block + 8, x0: L, x1: W - 8, kind: "b", labels: true, title: E.t("r3_x2"), hit: true });
    } else {
      panel({ y: 0, x0: L, x1: L + pw, kind: "a", labels: true, title: E.t("r3_x"), hit: true });
      panel({ y: 0, x0: L + pw + gapP, x1: W - 8, kind: "b", labels: false, title: E.t("r3_x2"), hit: false });
    }
    var hs = svg.append("g").selectAll("rect").data(hits).join("rect").attr("class", "ec-rhit").attr("x", 0).attr("y", function (d) { return d.y; })
      .attr("width", W).attr("height", rowH).attr("aria-label", function (d) { return E.cname(d.c.iso2); });
    E.hover(hs, function (d) {
      var c = d.c, r = [[E.t("h_med"), usd(c.median_usd)]];
      if (c.iso2 !== "US") r.push([E.t("r3_vs"), E.spct(c.median_usd / usM - 1)]);
      r.push([E.t("r3_pos"), E.nf(c.median_pos, 2)]);
      return { h: E.cname(c.iso2), sub: E.t("r3_lst", { n: E.nf(c.listings) }), rows: r };
    });
    // take: how many countries price above or below the US median (gate: enough countries)
    var oth = rows.filter(function (c) { return c.iso2 !== "US"; }), take = "";
    if (oth.length >= R3_MIN_C && usM != null) {
      var up = oth.filter(function (c) { return c.median_usd > usM; }).length, dn = oth.filter(function (c) { return c.median_usd < usM; }).length;
      take = E.t("r3_take", { n: E.nf(oth.length), a: E.nf(up), b: E.nf(dn), m: usd(usM) });
    }
    setText(sectionOf(fig).querySelector(".ec-take"), take);
    var vn = M.counts.vn_listings_priced, note = E.t("r3_note", { min: E.nf(R.min_n), k: E.nf(M.counts.countries - rows.length), t: E.nf(M.counts.countries),
      c: E.cname("VN"), vn: E.nf(vn), fx: fdate(M.fx.date) });
    if (vn >= R.min_n) note = note.replace(/,? among them[^.]*\./, ".").replace(/, trong đó có[^.]*\./, ".");
    setText(fig.querySelector(".ec-note"), note);
  });
})();
