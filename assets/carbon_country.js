/* Carbon atlas: section 12, one country up close (#c=ISO3, default Viet Nam). v1.3 (Thinh, 2026-12-10), laid out as section 11
   of the trade atlas: the name and the headline numbers that exist; one line per instrument; then charts only for the parts
   with data (listed prices, effective price stacked by type, CO2 and its parts, sectors, OECD breakdown, revenue);
   the parts without data are named once in one closing line. Uses C.KAYA from carbon_resp.js. Search: EN, VI (with or without diacritics), ISO3, aliases; countries with an instrument first. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    cc_nins: "{n} instruments", cc_nins1: "1 instrument", cc_since: "since {y}", cc_hp: "Highest listed price, {y}", cc_hcj: "Largest share of its emissions under one instrument", cc_hg: "Share of global greenhouse gases, {y}",
    cc_hgs: "under its instruments", cc_hgs_eu: "national instruments only; the EU ETS is counted EU-wide", cc_hrs_eu: "US$, current dollars; national instruments only, without the EU ETS", cc_he: "Effective price over all CO₂, {y}", cc_hes: "tax {t} · trading {e}", cc_hr: "Revenue, {y}", cc_hrs: "US$, current dollars", cc_wb: "World Bank note",
    cc_p2: "Listed prices in {c}", cc_e2: "Effective price over all CO₂ in {c}", cc_e2s: "US$ a tonne (2021 dollars), from taxes and from trading; the line is the total.",
    cc_k3: "CO₂ and its parts in {c}, index, {y} = 100", cc_h2: "Sectors with a carbon price in {c}", cc_h2s: "{a} to {b}, World Carbon Pricing Database; hover a cell.",
    cc_o2: "{c}: what makes up the price of a tonne, {y}", cc_r2: "Revenue from carbon pricing in {c}",
    cc_gaps: "No data for {c}:", cc_g_p: "listed price (no instrument)", cc_g_p0: "listed price (none set yet)", cc_g_e0: "effective price (zero in every year to {y})", cc_g_e: "effective price (not in the data)",
    cc_g_k: "GDP, energy and CO₂ series", cc_g_h: "sectors with a price (to {y})", cc_g_o: "OECD breakdown", cc_g_r: "revenue",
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
    cc_nins: "{n} công cụ", cc_nins1: "1 công cụ", cc_since: "từ {y}", cc_hp: "Giá niêm yết cao nhất, {y}", cc_hcj: "Tỷ trọng phát thải lớn nhất thuộc một công cụ", cc_hg: "Tỷ trọng khí nhà kính toàn cầu, {y}",
    cc_hgs: "thuộc các công cụ của nước này", cc_hgs_eu: "chỉ công cụ quốc gia; EU ETS được tính chung cho cả EU", cc_hrs_eu: "US$, giá hiện hành; chỉ công cụ quốc gia, không gồm EU ETS", cc_he: "Giá hiệu dụng trên toàn bộ CO₂, {y}", cc_hes: "thuế {t} · thị trường {e}", cc_hr: "Số thu, {y}", cc_hrs: "US$, giá hiện hành", cc_wb: "Ghi chú của World Bank",
    cc_p2: "Giá niêm yết ở {c}", cc_e2: "Giá hiệu dụng trên toàn bộ CO₂ ở {c}", cc_e2s: "US$ mỗi tấn (USD năm 2021), từ thuế và từ thị trường carbon; đường đen là tổng.",
    cc_k3: "CO₂ và các thành phần ở {c}, chỉ số, {y} = 100", cc_h2: "Các ngành chịu giá carbon ở {c}", cc_h2s: "{a} đến {b}, World Carbon Pricing Database; rê chuột lên một ô.",
    cc_o2: "{c}: giá một tấn gồm những gì, {y}", cc_r2: "Số thu từ định giá carbon ở {c}",
    cc_gaps: "Không có dữ liệu cho {c}:", cc_g_p: "giá niêm yết (chưa có công cụ)", cc_g_p0: "giá niêm yết (chưa có giá)", cc_g_e0: "giá hiệu dụng (bằng 0 mọi năm đến {y})", cc_g_e: "giá hiệu dụng (không có trong dữ liệu)",
    cc_g_k: "chuỗi GDP, năng lượng và CO₂", cc_g_h: "ngành chịu giá (đến {y})", cc_g_o: "cấu phần giá theo OECD", cc_g_r: "số thu",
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
  // a multi-line chart over years: key on top, numbered ticks, the last value written at the end of each line
  function lines(p, years, series, o) {
    o = o || {};
    C.key(p, series.map(function (s) { return { k: s.dash ? "dash" : "line", c: s.c, w: s.wd || 1.6, d: s.dash, t: s.n }; }), "cp-key-sm");
    var w = Math.max(260, p.clientWidth || 320), nar = w < 380, h = 210, m = { t: 12, r: o.ends && !nar ? 52 : 10, b: 24, l: 42 };
    var all = []; series.forEach(function (s) { s.v.forEach(function (v) { if (v != null) all.push(v); }); });
    var x = d3.scaleLinear().domain([years[0], years[years.length - 1]]).range([m.l, w - m.r]);
    var y = d3.scaleLinear().domain(o.dom || [Math.min(0, d3.min(all)), Math.max(1, d3.max(all))]).nice().range([h - m.b, m.t]);
    var svg = C.svg(p, w, h, p.querySelector("h3") ? p.querySelector("h3").textContent : "");
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    if (o.base != null) svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(o.base)).attr("y2", y(o.base)).attr("stroke", C.MUTED).attr("stroke-width", 0.8);
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 6).tickFormat(d3.format("d")).tickSizeOuter(0));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4));
    if (o.mark != null) {
      svg.append("line").attr("x1", x(o.mark)).attr("x2", x(o.mark)).attr("y1", m.t).attr("y2", h - m.b).attr("stroke", C.INK).attr("stroke-dasharray", "3 3").attr("stroke-opacity", 0.6);
      svg.append("text").attr("x", x(o.mark) + 4).attr("y", m.t + 9).attr("class", "k halo").style("font-size", "11px").text(o.mark);
    }
    var ends = [];
    series.forEach(function (s) {
      svg.append("path").attr("d", d3.line().x(function (v, i) { return x(years[0] + i); }).y(function (v) { return y(v); }).defined(function (v) { return v != null; })(s.v))
        .attr("fill", "none").attr("stroke", s.c).attr("stroke-width", s.wd || 1.6).attr("stroke-dasharray", s.dash || null);
      var k = -1; s.v.forEach(function (v, i) { if (v != null) k = i; });
      if (k >= 0 && o.ends && !nar) ends.push({ y: y(s.v[k]), py: y(s.v[k]), px: x(years[0] + k), c: s.c, t: o.fmt ? o.fmt(s.v[k]).replace("US$ ", "") : C.nf(s.v[k], 0) });
    });
    C.spread(ends, 12, m.t, h - m.b);
    ends.forEach(function (e) { svg.append("text").attr("x", w - m.r + 4).attr("y", e.ly + 4).style("font-size", "11px").style("font-weight", 600).attr("fill", e.c).text(e.t); });
    var cols = svg.append("g").selectAll("rect").data(d3.range(years[0], years[years.length - 1] + 1)).join("rect").attr("x", function (yy) { return x(yy - 0.5); })
      .attr("width", x(1) - x(0)).attr("y", m.t).attr("height", h - m.t - m.b).attr("fill", "transparent");
    C.hover(cols, function (yy) {
      return C.card({ h: String(yy), rows: series.map(function (s) { var v = s.v[yy - years[0]]; return [s.n + ":", v == null ? "–" : (o.fmt ? o.fmt(v) : C.price(v))]; }) });
    });
  }
  // two parts stacked over years (effective price: from taxes, from trading)
  function stackArea(p, years, parts, fmt) {
    C.key(p, parts.map(function (s) { return { k: "box", c: s.c, t: s.n }; }), "cp-key-sm");
    var w = Math.max(260, p.clientWidth || 320), nar = w < 380, h = 210, m = { t: 12, r: nar ? 10 : 52, b: 24, l: 42 };
    var rows = years.map(function (yy, i) { var r = { y: yy }; parts.forEach(function (s, k) { r["s" + k] = s.v[i] || 0; }); return r; });
    var st = d3.stack().keys(parts.map(function (s, k) { return "s" + k; }))(rows), tot = rows.map(function (r) { return d3.sum(parts, function (s, k) { return r["s" + k]; }); });
    var x = d3.scaleLinear().domain([years[0], years[years.length - 1]]).range([m.l, w - m.r]), y = d3.scaleLinear().domain([0, Math.max(1, d3.max(tot))]).nice().range([h - m.b, m.t]);
    var svg = C.svg(p, w, h, p.querySelector("h3").textContent);
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).ticks(nar ? 4 : 6).tickFormat(d3.format("d")).tickSizeOuter(0));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4));
    svg.append("g").selectAll("path").data(st).join("path").attr("fill", function (s, k) { return parts[k].c; }).attr("fill-opacity", 0.85)
      .attr("d", d3.area().x(function (d) { return x(d.data.y); }).y0(function (d) { return y(d[0]); }).y1(function (d) { return y(d[1]); }));
    svg.append("path").attr("d", d3.line().x(function (v, i) { return x(years[i]); }).y(function (v) { return y(v); })(tot)).attr("fill", "none").attr("stroke", C.INK).attr("stroke-width", 1.4);
    if (!nar) svg.append("text").attr("x", w - m.r + 4).attr("y", y(tot[tot.length - 1]) + 4).style("font-size", "11px").style("font-weight", 600).text(fmt(tot[tot.length - 1]).replace("US$ ", ""));
    var cols = svg.append("g").selectAll("rect").data(years).join("rect").attr("x", function (yy) { return x(yy - 0.5); }).attr("width", x(1) - x(0)).attr("y", m.t).attr("height", h - m.t - m.b).attr("fill", "transparent");
    C.hover(cols, function (yy, i) { var r = rows[years.indexOf(yy)]; return C.card({ h: String(yy), rows: [[C.vi() ? "Tổng:" : "Total:", fmt(tot[years.indexOf(yy)])]].concat(parts.map(function (s, k) { return [s.n + ":", fmt(r["s" + k])]; })) }); });
  }
  // width of the longest label in px (11px sans), so axis labels are never cut
  var mctx = null;
  function textW(arr) { mctx = mctx || document.createElement("canvas").getContext("2d"); mctx.font = "11px 'Be Vietnam Pro', system-ui, sans-serif"; return d3.max(arr, function (t) { return mctx.measureText(t).width; }) || 0; }
  // one value per year as columns (revenue)
  function bars(p, years, v) {
    var w = Math.max(260, p.clientWidth || 320), nar = C.narrow(w), h = 190, m = { t: 16, r: 8, b: 24, l: 46 };
    var ix = []; v.forEach(function (q, i) { if (q != null) ix.push(i); });
    var yrs = d3.range(years[ix[0]], years[ix[ix.length - 1]] + 1);
    var x = d3.scaleBand().domain(yrs).range([m.l, w - m.r]).paddingInner(0.2), y = d3.scaleLinear().domain([0, d3.max(v) || 1]).nice().range([h - m.b, m.t]);
    var svg = C.svg(p, w, h, p.querySelector("h3").textContent);
    svg.append("g").attr("class", "grid").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4).tickSize(-(w - m.l - m.r)).tickFormat("")).select(".domain").remove();
    svg.append("g").attr("class", "ax").attr("transform", "translate(0," + (h - m.b) + ")").call(d3.axisBottom(x).tickValues(yrs.filter(function (yy, i) { return yrs.length < 9 || yy % 5 === 0; })).tickSizeOuter(0));
    svg.append("g").attr("class", "ax").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(y).ticks(4));
    var r = svg.append("g").selectAll("rect").data(yrs).join("rect").attr("x", function (yy) { return x(yy); }).attr("width", x.bandwidth())
      .attr("y", function (yy) { var q = v[yy - years[0]]; return y(q || 0); }).attr("height", function (yy) { var q = v[yy - years[0]]; return y(0) - y(q || 0); }).attr("fill", "#8a8577");
    C.hover(r, function (yy) { var q = v[yy - years[0]]; return C.card({ h: String(yy), rows: [[C.t("cc_musd") + ":", q == null ? "–" : C.nf(q, q < 10 ? 1 : 0)]] }); });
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
      var grid = C.el("div", "ta-tool2 cp-ctool"); out.appendChild(grid);
      function panel(cls, h, sub) {
        var p = C.el("div", "ta-tp " + (cls || "")); if (h) p.appendChild(C.el("h3", null, h)); if (sub) p.appendChild(C.el("p", "ta-tsub", sub));
        grid.appendChild(p); return p;
      }
      var L = Y.length - 1, cn = C.name(iso), gaps = [], nCh = 0, kCh = 0;
      // chart panels: half width in pairs; with an odd count the last one spans the row (decided before drawing, so it draws at full width)
      function chart(h, sub) { kCh++; return panel(nCh % 2 && kCh === nCh ? "ta-wide" : "", h, sub); }
      // ---- instruments that apply here
      var mine = W.ins.filter(function (d) {
        if (d.same || (d.t !== "tax" && d.t !== "ets")) return false;
        if (d.k === "EU") return !!W.memb.EU[iso];
        if (d.k === "RGGI") return iso === "USA";
        return d.iso === iso || ISO2[d.iso] === iso;
      }).sort(function (a, b) { return (a.iso === iso ? 0 : 1) - (b.iso === iso ? 0 : 1) || (a.y0 || 9999) - (b.y0 || 9999); });
      var priced = mine.filter(function (d) { return d.p.some(function (v) { return v > 0; }); });
      var nat = mine.filter(function (d) { return d.iso === iso || ISO2[d.iso] === iso; });
      var y0 = d3.min(mine, function (d) { return d.y0 || null; });
      // ---- who, and the headline numbers (only those with data)
      var head = panel("ta-wide ta-heads");
      var who = C.el("div", "ta-who"); who.style.borderLeftColor = mine.length ? C.KEY[mine[0].t] : C.MUTED;
      who.appendChild(C.el("div", "ta-who-n", cn));
      who.appendChild(C.el("div", "ta-who-s", iso + " · " + (mine.length ? C.t(mine.length === 1 ? "cc_nins1" : "cc_nins", { n: mine.length }) + (y0 ? " · " + C.t("cc_since", { y: y0 }) : "") : C.t("cc_none"))));
      head.appendChild(who);
      var H = [];
      var cur = mine.filter(function (d) { return d.p[L] > 0; }).sort(function (a, b) { return b.p[L] - a.p[L]; })[0];
      if (cur) H.push([C.t("cc_hp", { y: Y[L] }), "US$ " + C.price(cur.p[L]), C.iname(cur)]);
      else if (priced.length) {
        var lp = null; priced.forEach(function (d) { d.p.forEach(function (v, i) { if (v > 0 && (!lp || i > lp[1] || (i === lp[1] && v > lp[2]))) lp = [d, i, v]; }); });
        H.push([C.t("cc_hp", { y: Y[lp[1]] }), "US$ " + C.price(lp[2]), C.iname(lp[0])]);
      }
      var ec = E.c[iso], ey = E.years, el = ey.length - 1, pc = P.c[iso], sr = S.c[iso], ev = K.event[iso], yo = String(f.oecd_year), o = O.c[iso] && O.c[iso].ENE && O.c[iso].ENE[yo];
      var hasE = !!(ec && ec[0].some(function (v) { return v > 0; })), hasK = !!(sr && sr[2] && sr[2].some(function (v) { return v != null; }));
      var gsh = d3.sum(mine.filter(function (d) { return d.k !== "EU" || iso === "EU"; }), function (d) { return d.c ? d.c[L] || 0 : 0; });
      var cj = nat.filter(function (d) { return d.cj; }).sort(function (a, b) { return b.cj - a.cj; })[0];
      if (cj) H.push([C.t("cc_hcj"), C.nf(cj.cj, 0) + "%", C.iname(cj)]);
      if (gsh > 0) H.push([C.t("cc_hg", { y: Y[L] }), C.nf(gsh, 2) + "%", C.t(W.memb.EU[iso] ? "cc_hgs_eu" : "cc_hgs")]);
      if (hasE && ec[0][el] != null) H.push([C.t("cc_he", { y: ey[el] }), "US$ " + C.price(ec[0][el]), C.t("cc_hes", { t: C.price(ec[1][el]), e: C.price(ec[2][el]) })]);
      var rv = Y.map(function (yy, i) { var s = 0, any = false; mine.forEach(function (d) { if (d.k !== "EU" && d.rv && d.rv[i] != null) { s += d.rv[i]; any = true; } }); return any ? s : null; });
      var ri = -1; rv.forEach(function (v, i) { if (v != null) ri = i; });
      if (ri >= 0) H.push([C.t("cc_hr", { y: Y[ri] }), (C.vi() ? C.nf(rv[ri], rv[ri] < 10 ? 1 : 0) + " triệu US$" : "US$ " + C.nf(rv[ri], rv[ri] < 10 ? 1 : 0) + " m"), C.t(W.memb.EU[iso] ? "cc_hrs_eu" : "cc_hrs")]);
      H.forEach(function (q2) {
        var b = C.el("div", "ta-head"); b.appendChild(C.el("div", "ta-head-l", q2[0])); b.appendChild(C.el("div", "ta-head-v", q2[1]));
        if (q2[2]) b.appendChild(C.el("div", "ta-head-s", q2[2])); head.appendChild(b);
      });
      nCh = (priced.length ? 1 : 0) + (hasE ? 1 : 0) + (hasK ? 1 : 0) + (pc ? 1 : 0) + (o ? 1 : 0) + (ri >= 0 ? 1 : 0);
      // ---- the instruments, one line each
      if (mine.length) {
        var pl = panel("ta-wide", C.t("cc_list")), ul = C.el("ul", "cp-cins");
        mine.forEach(function (d) {
          var li = C.el("li"), sw = C.el("span", "cp-cins-sw"); sw.style.background = C.KEY[d.t]; if (d.t === "ets") sw.classList.add("cp-cins-ring"); li.appendChild(sw);
          li.appendChild(C.el("span", "cp-cins-n", C.iname(d)));
          var nop = d.s === "I" && !d.p.some(function (v) { return v > 0; }), bits = [nop ? C.t("cc_nop") : C.t(d.s)];
          if (d.y0) bits.push(C.t("cc_since", { y: d.y0 }));
          if (d.iso !== iso && ISO2[d.iso] !== iso && d.k !== "EU") bits.push(C.t("cc_sub"));
          if (d.k === "EU" && d.s === "I") bits.push(C.t("cc_eu", { y: W.memb.EU[iso][0] }));
          if (d.cj) bits.push(C.t("cc_cov", { v: C.nf(d.cj, 0) }));
          if (d.p[L] > 0) bits.push("US$ " + C.price(d.p[L]) + " (" + Y[L] + ")");
          li.appendChild(C.el("span", "cp-cins-m", bits.join(" · ")));
          if (nop && d.desc) { var dt = C.el("details", "cp-cins-d"); dt.appendChild(C.el("summary", null, C.t("cc_wb"))); var dp = C.el("p", null, d.desc); dp.lang = "en"; dt.appendChild(dp); li.appendChild(dt); }
          ul.appendChild(li);
        });
        pl.appendChild(ul);
      }
      // ---- listed prices
      if (priced.length) {
        var p2 = chart(C.t("cc_p2", { c: cn }), C.t("cc_usd"));
        lines(p2, Y, priced.slice(0, 6).map(function (d, i) { return { v: d.p, c: C.RAMP[d.t][5 - (i % 3)], n: C.iname(d), dash: i >= 3 ? "4 2" : null }; }), { fmt: function (v) { return "US$ " + C.price(v); }, ends: true });
      } else gaps.push(C.t(mine.length ? "cc_g_p0" : "cc_g_p"));
      // ---- effective price: tax and trading stacked
      if (hasE) {
        var p3 = chart(C.t("cc_e2", { c: cn }), C.t("cc_e2s"));
        stackArea(p3, ey, [{ v: ec[1], c: C.KEY.tax, n: C.t("tax") }, { v: ec[2], c: C.KEY.ets, n: C.t("ets") }], function (v) { return "US$ " + C.price(v); });
      } else gaps.push(ec || E.z.indexOf(iso) >= 0 ? C.t("cc_g_e0", { y: ey[el] }) : C.t("cc_g_e"));
      // ---- Kaya parts as indices, first year with all series = 100; the first national instrument marked
      if (hasK) {
        var n = sr[2].length, yrs = d3.range(S.y0, S.y0 + n), bi = -1, i;
        for (i = 0; i < n; i++) if (sr[0][i] > 0 && sr[1][i] > 0 && sr[2][i] > 0) { bi = i; break; }
        if (bi < 0) for (i = 0; i < n; i++) if (sr[2][i] > 0) { bi = i; break; }
        if (bi < 0) bi = 0;
        var b0 = S.y0 + bi, comp = { l: [], lg: [], le: [], lc: [] };
        var R = function (a, c, j) { return a[j] > 0 && c[j] > 0 && a[bi] > 0 && c[bi] > 0 ? 100 * (a[j] / c[j]) / (a[bi] / c[bi]) : null; };
        var one = sr[0].map(function () { return 1; });
        for (var j = 0; j < n; j++) { comp.l.push(R(sr[2], one, j)); comp.lg.push(R(sr[0], one, j)); comp.le.push(R(sr[1], sr[0], j)); comp.lc.push(R(sr[2], sr[1], j)); }
        var kv = []; ["l", "lg", "le", "lc"].forEach(function (k) { comp[k].forEach(function (v) { if (v != null) kv.push(v); }); });
        var p6 = chart(C.t("cc_k3", { c: cn, y: b0 }), ev ? C.t("cc_kev", { y: ev[0], t: C.t(ev[1]) }) : C.t("cc_ix", { y: b0 }));
        lines(p6, yrs, ["l", "lg", "le", "lc"].map(function (k) { return { v: comp[k], c: (C.KAYA || {})[k] || C.INK, n: C.t(k), wd: k === "l" ? 2.2 : 1.4, dash: k === "lg" ? "5 3" : null }; }),
          { mark: ev ? ev[0] : null, base: 100, dom: [Math.min(80, d3.min(kv)), Math.max(120, d3.max(kv))], fmt: function (v) { return C.nf(v, 0); }, ends: true });
      } else gaps.push(C.t("cc_g_k"));
      // ---- sectors (WCPD)
      if (pc) {
        var p4 = chart(C.t("cc_h2", { c: cn }), C.t("cc_h2s", { a: P.y0, b: P.y1 }));
        var ny = P.y1 - P.y0 + 1, w4 = Math.max(260, p4.clientWidth || 320), lm = Math.ceil(textW(P.groups.map(function (g) { return C.t(g); }))) + 10, ch = 17;
        var x4 = d3.scaleBand().domain(d3.range(P.y0, P.y1 + 1)).range([lm, w4 - 4]).paddingInner(0.12), cf = [C.NONE, C.RAMP.tax[3], C.RAMP.ets[3], C.RAMP.both[4]];
        var s4 = C.svg(p4, w4, ch * P.groups.length + 24, C.t("cc_h"));
        P.groups.forEach(function (g, r) {
          s4.append("text").attr("x", lm - 6).attr("y", ch * r + 12).attr("text-anchor", "end").style("font-size", "11px").text(C.t(g));
          var cells = d3.range(ny).map(function (k) { return { g: g, y: P.y0 + k, v: +pc[r][k] }; });
          C.hover(s4.append("g").selectAll("rect").data(cells).join("rect").attr("x", function (d) { return x4(d.y); }).attr("y", ch * r + 1).attr("width", x4.bandwidth()).attr("height", ch - 3)
            .attr("fill", function (d) { return cf[d.v]; }), function (d) { return C.card({ h: cn + " · " + d.y, rows: [[C.t(d.g) + ":", C.t(["ht_c0", "tax", "ets", "both"][d.v])]] }); });
        });
        s4.append("g").attr("class", "ax").attr("transform", "translate(0," + (ch * P.groups.length + 2) + ")").call(d3.axisBottom(x4).tickValues(x4.domain().filter(function (yy) { return yy % 10 === 0; })).tickSizeOuter(0));
        C.key(p4, [{ k: "box", c: cf[1], t: C.t("tax") }, { k: "box", c: cf[2], t: C.t("ets") }, { k: "box", c: cf[3], t: C.t("both") }], "cp-key-sm");
      } else gaps.push(C.t("cc_g_h", { y: P.y1 }));
      // ---- OECD breakdown
      if (o) {
        var p5 = chart(C.t("cc_o2", { c: cn, y: yo }), C.t("cc_eur"));
        var w5 = Math.max(260, p5.clientWidth || 320), rh = 24, lm5 = Math.ceil(textW(MEAS.map(function (k) { return C.t(k); })) * 1.06) + 10;
        var x5 = d3.scaleLinear().domain([Math.min(0, d3.min(o.slice(0, 5))), Math.max(1, d3.max(o.slice(0, 5)))]).nice().range([lm5, w5 - 46]);
        var s5 = C.svg(p5, w5, rh * 5 + 6, C.t("cc_o", { y: yo }));
        s5.append("line").attr("x1", x5(0)).attr("x2", x5(0)).attr("y1", 0).attr("y2", rh * 5).attr("stroke", C.MUTED).attr("stroke-width", 0.6);
        MEAS.forEach(function (k, i) {
          var v = o[i], g = s5.append("g").attr("transform", "translate(0," + (i * rh) + ")");
          g.append("text").attr("x", lm5 - 6).attr("y", 15).attr("text-anchor", "end").style("font-size", "11px").style("font-weight", i === 4 ? 600 : null).text(C.t(k));
          g.append("rect").attr("x", x5(Math.min(0, v))).attr("y", 4).attr("height", rh - 8).attr("width", Math.max(v ? 1 : 0, Math.abs(x5(v) - x5(0)))).attr("fill", MCOL[i]);
          g.append("text").attr("x", v < 0 ? x5(v) - 4 : x5(Math.max(0, v)) + 4).attr("text-anchor", v < 0 ? "end" : "start").attr("y", 15).attr("class", "k").style("font-size", "11px").text("€ " + C.nf(v, 1));
        });
      } else gaps.push(C.t("cc_g_o"));
      // ---- revenue
      if (ri >= 0) {
        var p7 = chart(C.t("cc_r2", { c: cn }), C.t("cc_musd"));
        bars(p7, Y, rv);
      } else gaps.push(C.t("cc_g_r"));
      if (gaps.length) grid.appendChild(C.el("p", "cp-note ta-wide cp-cgaps", C.t("cc_gaps", { c: cn }) + " " + gaps.join("; ") + "."));
      C.take(fig, "");
    }
    draw(iso);
  });
})();
