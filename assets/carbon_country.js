/* Carbon atlas: tool 13, one country up close (#c=ISO3, default Viet Nam). Panels: listed prices and coverage, effective price,
   sectors (WCPD), OECD breakdown, Kaya lines, revenue. Each panel says so when it has no data. Uses C.KAYA from carbon_resp.js. Search: EN, VI (with or without diacritics), ISO3, aliases; countries with an instrument first. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    cc_list: "Instruments", cc_none: "No carbon pricing instrument is recorded for this country.",
    cc_cov: "{v}% of the jurisdiction's emissions", cc_g: "{v}% of global greenhouse gases",
    cc_p: "Listed prices, 2021 US$ a tonne", cc_np: "No listed price yet.",
    cc_e: "Effective price over all CO₂, 2021 US$ a tonne", cc_ne: "No effective price: the country is not in the emissions-weighted carbon price data.", cc_e0: "The effective price was zero in every year to {y}.",
    cc_h: "Sectors with a carbon price", cc_nh: "No sector with a carbon price in the World Carbon Pricing Database (to {y}).",
    cc_o: "OECD breakdown, all energy use, {y}, € a tonne", cc_no: "Not covered by the OECD Net Effective Carbon Rates.",
    cc_k: "CO₂ and its parts, log change × 100 since {y}", cc_nk: "No GDP, energy or CO₂ series for this country.", cc_kev: "First national instrument in force: {y} ({t})",
    cc_r: "Revenue from carbon pricing, US$ million (current dollars)", cc_nr: "No revenue reported.",
    cc_sub: "subnational", cc_eu: "as a member of the EU ETS since {y}", cc_q: "Type a country (English, Vietnamese or ISO code)", cc_nores: "No match",
    cc_nop: "in force, no price set yet", cc_clr: "Clear", cc_has: "has carbon pricing",
    cc_k2: "CO₂ and its parts, index, {y} = 100", cc_ix: "Index, {y} = 100", cc_yr: "Year", cc_usd: "US$ a tonne (2021 dollars)", cc_eur: "€ a tonne (2023 prices)", cc_musd: "US$ million"
  }, {
    cc_list: "Công cụ", cc_none: "Chưa ghi nhận công cụ định giá carbon nào cho nước này.",
    cc_cov: "{v}% phát thải của vùng tài phán", cc_g: "{v}% khí nhà kính toàn cầu",
    cc_p: "Giá niêm yết, USD năm 2021 mỗi tấn", cc_np: "Chưa có giá niêm yết.",
    cc_e: "Giá hiệu dụng trên toàn bộ CO₂, USD năm 2021 mỗi tấn", cc_ne: "Không có giá hiệu dụng: nước này không có trong dữ liệu giá carbon bình quân theo phát thải.", cc_e0: "Giá hiệu dụng bằng 0 trong mọi năm đến {y}.",
    cc_h: "Các ngành chịu giá carbon", cc_nh: "Không có ngành nào chịu giá carbon trong World Carbon Pricing Database (đến {y}).",
    cc_o: "Cấu phần giá theo OECD, toàn bộ năng lượng, {y}, euro mỗi tấn", cc_no: "Không thuộc phạm vi Net Effective Carbon Rates của OECD.",
    cc_k: "CO₂ và các thành phần, thay đổi log × 100 so với {y}", cc_nk: "Không có chuỗi GDP, năng lượng hoặc CO₂ cho nước này.", cc_kev: "Năm công cụ cấp quốc gia đầu tiên có hiệu lực: {y} ({t})",
    cc_r: "Số thu từ định giá carbon, triệu USD (giá hiện hành)", cc_nr: "Không có số thu được báo cáo.",
    cc_sub: "cấp địa phương", cc_eu: "là thành viên EU ETS từ {y}", cc_q: "Gõ tên nước (tiếng Việt, tiếng Anh hoặc mã ISO)", cc_nores: "Không tìm thấy",
    cc_nop: "đã có hiệu lực, chưa có giá", cc_clr: "Xóa", cc_has: "có định giá carbon",
    cc_k2: "CO₂ và các thành phần, chỉ số, {y} = 100", cc_ix: "Chỉ số, {y} = 100", cc_yr: "Năm", cc_usd: "US$ mỗi tấn (USD năm 2021)", cc_eur: "euro mỗi tấn (giá năm 2023)", cc_musd: "triệu US$"
  });
  // other names readers type; "eu" lists the EU ETS members
  var ALIAS = { uk: "GBR", britain: "GBR", "great britain": "GBR", england: "GBR", anh: "GBR", us: "USA", usa: "USA", america: "USA", "united states of america": "USA", my: "USA",
    korea: "KOR", "south korea": "KOR", "han quoc": "KOR", "republic of korea": "KOR", "north korea": "PRK", russia: "RUS", nga: "RUS", "viet nam": "VNM", vn: "VNM",
    "czechia": "CZE", turkiye: "TUR", "ivory coast": "CIV" };
  var ISO2 = { CA: "CAN", CN: "CHN", ES: "ESP", JP: "JPN", MX: "MEX", RU: "RUS", US: "USA" };
  var MEAS = ["FUETAX", "CARBTAX", "MPERPRI", "SUBSID", "NETECR"], MCOL = ["#b7b2a6", C.KEY.tax, C.KEY.ets, "#9b5b4e", C.INK];
  function strip(s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toLowerCase(); }
  function panel(out, title) { var p = C.el("div", "cp-cpanel"); p.appendChild(C.el("h4", null, title)); out.appendChild(p); return p; }
  function miss(p, txt) { p.appendChild(C.el("p", "cp-miss", txt)); }
  function lines(p, years, series, o) {   // small multi-line chart: key on top, unit over the y axis, numbered ticks
    o = o || {};
    C.key(p, series.map(function (s) { return { k: s.dash ? "dash" : "line", c: s.c, w: s.wd || 1.6, d: s.dash, t: s.n }; }), "cp-key-sm");
    var w = Math.max(240, p.clientWidth || 300), h = 160, m = { t: 18, r: 8, b: 22, l: 36 };
    var all = []; series.forEach(function (s) { s.v.forEach(function (v) { if (v != null) all.push(v); }); });
    var x = d3.scaleLinear().domain([years[0], years[years.length - 1]]).range([m.l, w - m.r]);
    var y = d3.scaleLinear().domain(o.dom || [Math.min(0, d3.min(all)), Math.max(1, d3.max(all))]).nice().range([h - m.b, m.t]);
    var svg = C.svg(p, w, h, p.firstChild.textContent);
    if (o.unit) svg.append("text").attr("x", m.l - 30).attr("y", 10).style("font-size", "11px").text(o.unit);
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    if (o.base != null) svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(o.base)).attr("y2", y(o.base)).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(5).tickFormat(d3.format("d")).tickSizeOuter(0));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4).tickFormat(o.pct ? function (v) { return v + "%"; } : null));
    if (y.domain()[0] < 0) svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
    if (o.mark != null) svg.append("line").attr("x1", x(o.mark)).attr("x2", x(o.mark)).attr("y1", m.t).attr("y2", h - m.b).attr("stroke", C.MUTED).attr("stroke-dasharray", "3 3");
    series.forEach(function (s) {
      svg.append("path").attr("d", d3.line().x(function (v, i) { return x(years[0] + i); }).y(function (v) { return y(v); }).defined(function (v) { return v != null; })(s.v))
        .attr("fill", "none").attr("stroke", s.c).attr("stroke-width", s.wd || 1.6).attr("stroke-dasharray", s.dash || null);
    });
    var cols = svg.append("g").selectAll("rect").data(d3.range(years[0], years[years.length - 1] + 1)).join("rect").attr("x", function (yy) { return x(yy - 0.5); })
      .attr("width", x(1) - x(0)).attr("y", m.t).attr("height", h - m.t - m.b).attr("fill", "transparent");
    C.hover(cols, function (yy) {
      return C.card({ h: String(yy), rows: series.map(function (s) { var v = s.v[yy - years[0]]; return [s.n + ":", v == null ? "–" : (o.fmt ? o.fmt(v) : C.price(v))]; }), m: o.unit ? [o.unit] : null });
    });
  }

  C.mount("country", ["instruments", "ecp", "wcpd", "oecd", "kaya", "series"], function (fig, W, E, P, O, K, S) {
    var out = C.plot(fig), iso = C.st.c, f = C.meta.facts, Y = W.years;
    var names = C.meta.names, keys = Object.keys(names);
    if (!names[iso]) iso = "VNM";
    // ---- search box (bound once)
    var q = fig.querySelector("#cp-cq"), ul = fig.querySelector("#cp-csugg");
    q.placeholder = C.t("cc_q");
    if (!fig._bound) {
      fig._bound = true;
      var hits = [], act = -1;
      // countries with any instrument come first in the suggestions
      var has = {};
      W.ins.forEach(function (d) { if (d.same || (d.t !== "tax" && d.t !== "ets")) return; if (d.k === "EU") Object.keys(W.memb.EU).forEach(function (k) { has[k] = 1; }); else has[ISO2[d.iso] || d.iso] = 1; });
      var show = function () {
        var s = strip(q.value.trim()).replace(/\s+/g, " ");
        ul.textContent = ""; act = -1;
        if (!s) { ul.hidden = true; q.setAttribute("aria-expanded", "false"); return; }
        if (s === "eu" || s === "eu ets" || s === "europe" || s === "chau au") hits = Object.keys(W.memb.EU).filter(function (k) { return names[k]; });
        else hits = keys.filter(function (k) {
          return k.toLowerCase() === s || ALIAS[s] === k || names[k].some(function (n) { return (" " + strip(n)).indexOf(" " + s) >= 0; });
        });
        hits.sort(function (a, b) { return (ALIAS[s] === b) - (ALIAS[s] === a) || (has[b] || 0) - (has[a] || 0) || C.name(a).localeCompare(C.name(b), C.vi() ? "vi" : "en"); });
        hits = hits.slice(0, 32);
        if (!hits.length) { var li0 = C.el("li", null, C.t("cc_nores")); li0.setAttribute("aria-disabled", "true"); ul.appendChild(li0); }
        hits.forEach(function (k, i) {
          var li = C.el("li"); li.id = "cp-cs-" + i; li.setAttribute("role", "option");
          li.appendChild(C.el("span", null, C.name(k)));
          if (has[k]) li.appendChild(C.el("small", null, C.t("cc_has")));
          li.addEventListener("mousedown", function (ev) { ev.preventDefault(); pick(k); });
          ul.appendChild(li);
        });
        ul.hidden = false; q.setAttribute("aria-expanded", "true");
      };
      var pick = function (k) { q.value = C.name(k); ul.hidden = true; q.setAttribute("aria-expanded", "false"); clr.hidden = false; C.setCountry(k, false); };
      var clr = fig.querySelector("#cp-cclr");
      clr.setAttribute("aria-label", C.t("cc_clr"));
      clr.addEventListener("click", function () { q.value = ""; clr.hidden = true; ul.hidden = true; q.focus(); });
      q.addEventListener("focus", function () { q.select(); });
      q.addEventListener("input", function () { clr.hidden = !q.value; show(); });
      q.addEventListener("keydown", function (ev) {
        if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
          ev.preventDefault(); if (!hits.length) return;
          if (ul.hidden) show();
          act = (act + (ev.key === "ArrowDown" ? 1 : hits.length - 1)) % hits.length;
          ul.querySelectorAll("li").forEach(function (li, i) { li.setAttribute("aria-selected", String(i === act)); if (i === act) li.scrollIntoView({ block: "nearest" }); });
          q.setAttribute("aria-activedescendant", "cp-cs-" + act);
        } else if (ev.key === "Enter") { ev.preventDefault(); if (hits.length && !ul.hidden) pick(hits[Math.max(0, act)]); }
        else if (ev.key === "Escape") { ul.hidden = true; q.setAttribute("aria-expanded", "false"); q.value = C.name(C.st.c); }
      });
      q.addEventListener("blur", function () { setTimeout(function () { ul.hidden = true; q.setAttribute("aria-expanded", "false"); }, 150); });
      C.onState(function () { fig._draw(); });
    }
    fig._draw = function () { draw(C.st.c); };
    function draw(iso) {
      out.textContent = "";
      if (!names[iso]) iso = "VNM";
      if (document.activeElement !== q) { q.value = C.name(iso); fig.querySelector("#cp-cclr").hidden = false; }
      var h = C.el("h3", "cp-cname", C.name(iso)); out.appendChild(h);
      // ---- instruments that apply here
      var mine = W.ins.filter(function (d) {
        if (d.same || (d.t !== "tax" && d.t !== "ets")) return false;
        if (d.k === "EU") return !!W.memb.EU[iso];
        if (d.k === "RGGI") return iso === "USA";
        return d.iso === iso || ISO2[d.iso] === iso;
      });
      var p1 = panel(out, C.t("cc_list"));
      if (!mine.length) miss(p1, C.t("cc_none"));
      mine.sort(function (a, b) { return (a.iso === iso ? 0 : 1) - (b.iso === iso ? 0 : 1) || (a.y0 || 9999) - (b.y0 || 9999); }).forEach(function (d) {
        var li = C.el("p"), sw = C.el("span", "cp-lg-sw"); sw.style.background = C.KEY[d.t]; sw.style.marginRight = "0.4rem"; li.appendChild(sw);
        var bits = [C.iname(d), C.t(d.s)];
        if (d.iso !== iso && d.k !== "EU") bits.push(C.t("cc_sub"));
        if (d.k === "EU" && d.s === "I") bits.push(C.t("cc_eu", { y: W.memb.EU[iso][0] }));
        var lastc = d.c ? d.c[Y.length - 1] : null;
        if (d.cj) bits.push(C.t("cc_cov", { v: C.nf(d.cj, 0) }));
        if (lastc) bits.push(C.t("cc_g", { v: C.nf(lastc, 2) }));
        var nop = d.s === "I" && !d.p.some(function (v) { return v > 0; });
        if (nop) bits[1] = C.t("cc_nop");
        li.appendChild(document.createTextNode(bits.join(" · "))); p1.appendChild(li);
        if (nop && d.desc) { var dp = C.el("p", "cp-desc", (C.vi() ? "Mô tả của World Bank (tiếng Anh): " : "World Bank: ") + d.desc); dp.lang = "en"; p1.appendChild(dp); }
      });
      // ---- listed prices
      var p2 = panel(out, C.t("cc_p")), priced = mine.filter(function (d) { return d.p.some(function (v) { return v > 0; }); });
      if (!priced.length) miss(p2, C.t("cc_np"));
      else lines(p2, Y, priced.slice(0, 6).map(function (d, i) { return { v: d.p, c: C.RAMP[d.t][5 - (i % 3)], n: C.iname(d), dash: i >= 3 ? "4 2" : null }; }), { unit: C.t("cc_usd"), fmt: function (v) { return "US$ " + C.price(v); } });
      // ---- effective price
      var p3 = panel(out, C.t("cc_e")), ec = E.c[iso];
      if (!ec) miss(p3, E.z.indexOf(iso) >= 0 ? C.t("cc_e0", { y: E.years[E.years.length - 1] }) : C.t("cc_ne"));
      else lines(p3, E.years, [{ v: ec[0], c: C.INK, n: C.vi() ? "Tổng" : "Total", wd: 2 }, { v: ec[1], c: C.KEY.tax, n: C.t("tax") }, { v: ec[2], c: C.KEY.ets, n: C.t("ets") }],
        { unit: C.t("cc_usd"), fmt: function (v) { return "US$ " + C.price(v); } });
      // ---- sectors (WCPD)
      var p4 = panel(out, C.t("cc_h")), pc = P.c[iso];
      if (!pc) miss(p4, C.t("cc_nh", { y: P.y1 }));
      else {
        var ny = P.y1 - P.y0 + 1, w4 = Math.max(240, p4.clientWidth || 300), lm = 118, ch = 13;
        var x4 = d3.scaleBand().domain(d3.range(P.y0, P.y1 + 1)).range([lm, w4 - 4]).paddingInner(0.1), cf = [C.NONE, C.RAMP.tax[3], C.RAMP.ets[3], C.RAMP.both[4]];
        var s4 = C.svg(p4, w4, ch * P.groups.length + 22, C.t("cc_h"));
        P.groups.forEach(function (g, r) {
          s4.append("text").attr("x", lm - 6).attr("y", ch * r + 10).attr("text-anchor", "end").style("font-size", "10px").text(C.t(g));
          var cells = d3.range(ny).map(function (k) { return { g: g, y: P.y0 + k, v: +pc[r][k] }; });
          C.hover(s4.append("g").selectAll("rect").data(cells).join("rect").attr("x", function (d) { return x4(d.y); }).attr("y", ch * r + 1).attr("width", x4.bandwidth()).attr("height", ch - 2)
            .attr("fill", function (d) { return cf[d.v]; }), function (d) { return C.card({ h: C.name(iso) + " · " + d.y, rows: [[C.t(d.g) + ":", C.t(["ht_c0", "tax", "ets", "both"][d.v])]] }); });
        });
        s4.append("g").attr("class", "ax").attr("transform", "translate(0," + (ch * P.groups.length + 2) + ")").call(d3.axisBottom(x4).tickValues(x4.domain().filter(function (yy) { return yy % 10 === 0; })).tickSizeOuter(0));
      }
      // ---- OECD breakdown
      var yo = String(f.oecd_year), o = O.c[iso] && O.c[iso].ENE && O.c[iso].ENE[yo], p5 = panel(out, C.t("cc_o", { y: yo }));
      if (!o) miss(p5, C.t("cc_no"));
      else {
        var w5 = Math.max(240, p5.clientWidth || 300), rh = 18, x5 = d3.scaleLinear().domain([Math.min(0, o[3]), Math.max(1, d3.max(o.slice(0, 5)))]).nice().range([130, w5 - 40]);
        var s5 = C.svg(p5, w5, rh * 5 + 4, C.t("cc_o", { y: yo }));
        MEAS.forEach(function (k, i) {
          var v = o[i], g = s5.append("g").attr("transform", "translate(0," + (i * rh) + ")");
          g.append("text").attr("x", 124).attr("y", 12).attr("text-anchor", "end").style("font-size", "10px").text(C.t(k));
          g.append("rect").attr("x", x5(Math.min(0, v))).attr("y", 3).attr("height", rh - 6).attr("width", Math.max(v ? 1 : 0, Math.abs(x5(v) - x5(0)))).attr("fill", MCOL[i]);
          g.append("text").attr("x", x5(Math.max(0, v)) + 4).attr("y", 12).attr("class", "k").style("font-size", "10px").text(C.nf(v, 1));
        });
      }
      // ---- Kaya parts as indices, first year with all four series = 100; the first national instrument marked
      var p6 = panel(out, ""), sr = S.c[iso], ev = K.event[iso];
      if (!sr || !sr[2] || !sr[2].some(function (v) { return v != null; })) { p6.firstChild.textContent = C.t("cc_k2", { y: "–" }); miss(p6, C.t("cc_nk")); }
      else {
        var n = sr[2].length, yrs = d3.range(S.y0, S.y0 + n), bi = -1;
        for (var i = 0; i < n; i++) if (sr[0][i] > 0 && sr[1][i] > 0 && sr[2][i] > 0) { bi = i; break; }
        if (bi < 0) for (i = 0; i < n; i++) if (sr[2][i] > 0) { bi = i; break; }
        if (bi < 0) bi = 0;
        var b = S.y0 + bi, comp = { l: [], lg: [], le: [], lc: [] };
        var R = function (a, c, j) { return a[j] > 0 && c[j] > 0 && a[bi] > 0 && c[bi] > 0 ? 100 * (a[j] / c[j]) / (a[bi] / c[bi]) : null; };
        var one = sr[0].map(function () { return 1; });
        for (var j = 0; j < n; j++) { comp.l.push(R(sr[2], one, j)); comp.lg.push(R(sr[0], one, j)); comp.le.push(R(sr[1], sr[0], j)); comp.lc.push(R(sr[2], sr[1], j)); }
        p6.firstChild.textContent = C.t("cc_k2", { y: b });
        var kv = []; ["l", "lg", "le", "lc"].forEach(function (k) { comp[k].forEach(function (v) { if (v != null) kv.push(v); }); });
        lines(p6, yrs, ["l", "lg", "le", "lc"].map(function (k) { return { v: comp[k], c: (C.KAYA || {})[k] || C.INK, n: C.t(k), wd: k === "l" ? 2.2 : 1.4, dash: k === "lg" ? "5 3" : null }; }),
          { mark: ev ? ev[0] : null, base: 100, dom: [Math.min(80, d3.min(kv)), Math.max(120, d3.max(kv))], unit: C.t("cc_ix", { y: b }), fmt: function (v) { return C.nf(v, 0); } });
        if (ev) p6.appendChild(C.el("p", null, C.t("cc_kev", { y: ev[0], t: C.t(ev[1]) })));
      }
      // ---- revenue
      var p7 = panel(out, C.t("cc_r")), rv = Y.map(function (yy, i) { var s = 0, any = false; mine.forEach(function (d) { if (d.k !== "EU" && d.rv && d.rv[i] != null) { s += d.rv[i]; any = true; } }); return any ? s : null; });
      if (!rv.some(function (v) { return v != null; })) miss(p7, C.t("cc_nr"));
      else lines(p7, Y, [{ v: rv, c: C.INK, n: C.vi() ? "Số thu" : "Revenue" }], { unit: C.t("cc_musd"), fmt: function (v) { return C.nf(v, 0); } });
      C.take(fig, "");
    }
    draw(iso);
  });
})();
