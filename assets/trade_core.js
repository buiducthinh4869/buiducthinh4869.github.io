/* Trade atlas (trade.html), shared core (after carbon_core.js): data loading, language, number formats, colours,
   tooltip (the site's .at-tip), lazy mount with one retry, failure note, product and country state in the hash
   (#k=851712&c=VNM), search helpers (EN or VI, with or without diacritics, ISO3, HS code).
   Data: data/trade/*.json, written by the trade atlas project (scripts/s09_export.py). Text in TA.add(en, vi). */
(function () {
  "use strict";
  var T = window.TA = window.TA || {};
  T.D = "data/trade/";
  var doc = document, root = doc.documentElement;
  T.lang = function () { return root.getAttribute("data-lang") === "vi" ? "vi" : "en"; };
  T.vi = function () { return T.lang() === "vi"; };
  T.reduced = function () { return !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches); };
  T.dur = function (ms) { return T.reduced() ? 0 : Math.min(ms || 400, 900); };
  var langFns = [];
  T.onLang = function (fn) { langFns.push(fn); };
  doc.addEventListener("langchange", function () { langFns.forEach(function (f) { try { f(); } catch (e) { warn(e); } }); fillFacts(); });
  function warn(e) { if (window.console) console.warn("trade atlas:", e); }
  T.warn = warn;
  // the research page shows the opening map as a teaser: no hash is read or written there
  T.noHash = !doc.body.classList.contains("trade-page");

  // ------------------------------------------------------------------ text
  T.TX = { en: {}, vi: {} };
  T.add = function (en, vi) { for (var k in en) T.TX.en[k] = en[k]; for (var j in vi) T.TX.vi[j] = vi[j]; };
  T.t = function (k, v) {
    var s = T.TX[T.lang()][k];
    if (s == null) s = T.TX.en[k];
    if (s == null) return k;
    if (v) for (var a in v) if (v.hasOwnProperty(a)) s = s.split("{" + a + "}").join(v[a]);
    return s;
  };
  T.add({
    fail: "The data for this figure could not be loaded.", nodata: "No data", year: "Year",
    share: "World share:", value: "Exports:", rca: "RCA:", spp: "SPP percentile:", c_conc: "Scarcity", c_ind: "Value-chain embeddedness",
    c_cap: "Capability", comp: "SPP components (z-scores):", reex: "Partly re-exports of goods made elsewhere.",
    focus_h: "Click a line, a bar or a name to bring a country forward; click again to let it fade. The chosen country is always in front.", int: "Intermediate goods", cap: "Capital goods", cons: "Consumer goods", mix: "Mixed or not allocated",
    bn: "US$ {v} bn", mn: "US$ {v} m", th: "US$ {v} thousand", tn: "US$ {v} trillion", rest: "Other exporters", s301: "US Section 301 tariff on China"
  }, {
    fail: "Không tải được dữ liệu cho hình này.", nodata: "Không có dữ liệu", year: "Năm",
    share: "Thị phần thế giới:", value: "Xuất khẩu:", rca: "RCA:", spp: "Phân vị SPP:", c_conc: "Độ khan hiếm", c_ind: "Gắn kết chuỗi giá trị",
    c_cap: "Năng lực", comp: "Ba thành phần SPP (điểm z):", reex: "Một phần là tái xuất hàng làm ở nơi khác.",
    focus_h: "Bấm vào một đường, một cột hoặc một tên để làm nổi một nước; bấm lại để làm mờ đi. Nước đang chọn luôn được làm nổi.", int: "Hàng trung gian", cap: "Tư liệu sản xuất", cons: "Hàng tiêu dùng", mix: "Hỗn hợp hoặc chưa phân loại",
    bn: "{v} tỷ US$", mn: "{v} triệu US$", th: "{v} nghìn US$", tn: "{v} nghìn tỷ US$", rest: "Các nước khác", s301: "Thuế Section 301 của Mỹ với Trung Quốc"
  });

  // ------------------------------------------------------------------ numbers (EN 1,234.5; VI 1.234,5)
  var NF = {};
  T.nf = function (x, dp) {
    if (x == null || isNaN(x)) return "–";
    dp = dp == null ? 0 : dp;
    var k = T.lang() + dp;
    if (!NF[k]) NF[k] = new Intl.NumberFormat(T.vi() ? "vi-VN" : "en-US", { minimumFractionDigits: dp, maximumFractionDigits: dp });
    return NF[k].format(x).replace(/^-/, "−");
  };
  T.pct = function (v, dp) { return v == null ? "–" : T.nf(v * 100, dp == null ? 1 : dp) + "%"; };     // v is a share 0..1
  T.pp = function (v, dp) { return v == null ? "–" : (v > 0 ? "+" : "") + T.nf(v * 100, dp == null ? 1 : dp); };
  // values in thousand US$
  T.usd = function (x) {
    if (x == null) return "–";
    var a = Math.abs(x);
    if (a >= 1e9) return T.t("tn", { v: T.nf(x / 1e9, 2) });
    if (a >= 1e6) return T.t("bn", { v: T.nf(x / 1e6, x >= 1e7 ? 0 : 1) });
    if (a >= 1e3) return T.t("mn", { v: T.nf(x / 1e3, x >= 1e4 ? 0 : 1) });
    return T.t("th", { v: T.nf(x, 0) });
  };
  T.rca = function (v) { return v == null ? "–" : T.nf(v, v < 10 ? 2 : v < 100 ? 1 : 0); };
  T.z = function (v) { return v == null ? "–" : (v > 0 ? "+" : "") + T.nf(v, 2); };

  // ------------------------------------------------------------------ colours (validated with the dataviz palette script)
  T.INK = "#23272b"; T.MUTED = "#6b6f72"; T.RULE = "#e4e1d8"; T.PAPER = "#faf9f5"; T.NONE = "#ebe8df";
  T.RAMP = ["#efe6cf", "#d3bb8f", "#c49a62", "#ad7a45", "#8f5a32", "#6b3c26", "#45231c"];   // one warm hue, light to dark (housing price ramp)
  // multi-hue ramps, lightness falling steadily (L* 91 to 26 and 90 to 20; Thinh asked for more colour, 2026-12-10)
  T.SPPR = ["#f6e7a1", "#c3dd8c", "#7cc49a", "#3fa6a3", "#2c7fa7", "#3a5b9c", "#3a3474"];   // SPP: yellow, green, teal, blue, indigo
  T.RCAR = ["#fbe0b0", "#f5b678", "#ec8a57", "#d6604b", "#b03e50", "#7d2b56", "#47204d"];   // RCA: sand, orange, red, plum
  T.SPPB = [40, 60, 75, 85, 92, 97];             // SPP percentile class edges
  T.RCAB = [0.5, 1, 2, 4, 8, 16];
  function cls(v, b) { var i = 0; while (i < b.length && v >= b[i]) i++; return i; }
  T.sppCol = function (p) { return p == null ? T.NONE : T.SPPR[cls(p, T.SPPB)]; };
  T.rcaCol = function (r) { return r == null ? T.NONE : T.RCAR[cls(r, T.RCAB)]; };
  T.BEC = { int: "#2a6fc0", cap: "#d9632e", cons: "#179a6c", mix: "#5a4ac4" };
  T.SRC = { CHN: "#d9632e", MEX: "#2a6fc0", TWN: "#179a6c", KOR: "#c98a00", IND: "#c95f8c" };   // others grey, Vietnam ink
  T.TREAT = "#d9632e"; T.UNTREAT = "#2a6fc0";
  // fifteen industry groups of HS chapters, each with its own colour (treemap, country lookup; Thinh, 2026-12-10)
  T.SECT = [
    ["agri", 1, 15, "#8db35a", "Farm and fish products", "Nông, thủy sản"], ["food", 16, 24, "#d4b13f", "Food, drinks and tobacco", "Thực phẩm, đồ uống, thuốc lá"],
    ["min", 25, 27, "#8a7360", "Minerals and fuels", "Khoáng sản, nhiên liệu"], ["chem", 28, 38, "#c95f8c", "Chemicals and medicines", "Hóa chất, dược phẩm"],
    ["plas", 39, 40, "#9b6fc9", "Plastics and rubber", "Nhựa, cao su"], ["wood", 41, 49, "#b07a43", "Leather, wood and paper", "Da, gỗ, giấy"],
    ["tex", 50, 63, "#ec8a4d", "Textiles and garments", "Dệt may"], ["shoe", 64, 67, "#d6604b", "Footwear and headgear", "Giày dép, mũ"],
    ["stone", 68, 71, "#9fb6bd", "Stone, glass and jewellery", "Đá, thủy tinh, trang sức"], ["metal", 72, 83, "#6f8794", "Metals", "Kim loại"],
    ["mach", 84, 84, "#2a6fc0", "Machinery", "Máy móc"], ["elec", 85, 85, "#2fa3b5", "Electronics and electrical", "Điện tử, thiết bị điện"],
    ["veh", 86, 89, "#5a4ac4", "Vehicles and transport", "Phương tiện vận tải"], ["inst", 90, 92, "#179a6c", "Instruments and clocks", "Dụng cụ, thiết bị chính xác"],
    ["oth", 93, 99, "#b5ad9e", "Furniture, toys and other", "Nội thất, đồ chơi, khác"]
  ];
  T.sect = function (hs2) { var n = +String(hs2).slice(0, 2); for (var i = 0; i < T.SECT.length; i++) if (n >= T.SECT[i][1] && n <= T.SECT[i][2]) return T.SECT[i]; return T.SECT[T.SECT.length - 1]; };
  T.sname = function (s) { return T.vi() ? s[5] : s[4]; };
  // every HS2 chapter has one fixed colour: the hue of its industry, lighter or darker by its place in the industry
  // (first chapter darkest); single-chapter industries (84, 85) keep the base colour. Used by every figure that shows products.
  var CHC = {};
  T.SECT.forEach(function (s) {
    var n = s[2] - s[1] + 1, b = d3.hcl(s[3]), span = Math.min(b.l > 65 ? 12 : 22, 4 * (n - 1));   // shades stay well apart from the light RCA < 1 tint
    for (var h = s[1]; h <= s[2]; h++) {
      var t = n === 1 ? 0 : 0.5 - (h - s[1]) / (n - 1);   // +0.5 first chapter .. -0.5 last
      CHC[h] = d3.hcl(b.h + t * 8, b.c * (1 - Math.abs(t) * 0.15), Math.min(b.l - t * span, b.l + 6)).formatHex();   // a slight hue turn helps tell chapters apart
    }
  });
  T.CH = function (k) { return CHC[+String(k).slice(0, 2)] || T.MUTED; };
  T.cls = cls;
  // one identity colour per country, the same on every figure (Thinh, 2026-12-10): twelve countries that the atlas shows
  // most often have their own; every other country takes a muted colour of its region
  T.CCOL = { CHN: "#c23b2e", VNM: "#c98a00", USA: "#2b5fa8", MEX: "#2e8b57", KOR: "#7a4fa3", TWN: "#13868a",
    IND: "#e0782f", DEU: "#555b61", JPN: "#c2185b", THA: "#8a6a3f", MYS: "#4f6bd0", IDN: "#8c9a1d" };
  T.RCOL = { eap: "#8fa3b8", eca: "#9a8fb0", lac: "#8fb39a", mena: "#c4a27a", nam: "#7f95b5", sas: "#c79a7a", ssa: "#a89a6e" };
  var REG = null;
  T.creg = function (iso) {
    if (!REG) { REG = {}; ((T.C && T.C.rows) || []).forEach(function (r) { REG[r[0]] = r[3]; }); }
    return REG[iso];
  };
  T.ccol = function (iso) { return T.CCOL[iso] || T.RCOL[T.creg(iso)] || "#b9b5aa"; };
  T.rname = function (iso) { var r = T.creg(iso), R = T.C && T.C.regions && T.C.regions[r]; return R ? R[T.vi() ? 1 : 0] : ""; };
  // a text tone of a colour, dark enough to read on paper
  T.ink = function (col) { var h = d3.hcl(col); return h.l <= 46 ? d3.rgb(col).formatHex() : d3.hcl(h.h, Math.min(h.c, 60), 46).formatHex(); };
  // a 7-step light-to-dark ramp in the hue of a product's industry (opening map: SPP and RCA classes)
  T.sramp = function (k) {
    var b = T.sect(k)[3], lo = d3.hcl(b), i = d3.interpolateHcl(d3.hcl(lo.h, Math.max(lo.c * 0.5, 18), 88), d3.hcl(lo.h, Math.min(lo.c * 1.05, 70), 28));   // step 0 keeps colour so it never reads as no data
    return [0, 1, 2, 3, 4, 5, 6].map(function (j) { return d3.rgb(i(j / 6)).formatHex(); });
  };
  T.light = function (col, t) { return d3.interpolateRgb(col, T.PAPER)(t); };
  T.onDark = function (col) { var c = d3.rgb(col); return (0.299 * c.r + 0.587 * c.g + 0.114 * c.b) < 150; };

  // ------------------------------------------------------------------ data
  var cache = {};
  T.load = function (name) {
    if (!cache[name]) {
      cache[name] = fetch(T.D + name + ".json").then(function (r) {
        if (!r.ok) throw new Error(name + ".json " + r.status);
        return r.json();
      });
      cache[name].catch(function () { delete cache[name]; });
    }
    return cache[name];
  };
  function retry(fn) { return fn().catch(function () { return new Promise(function (ok) { setTimeout(ok, 1200); }).then(fn); }); }
  T.meta = T.C = T.P = null;
  T.ready = retry(function () { return Promise.all([T.load("meta"), T.load("countries"), T.load("products")]); }).then(function (a) {
    T.meta = a[0]; T.C = a[1]; T.P = a[2];
    T.cix = {}; T.C.rows.forEach(function (r, i) { T.cix[r[0]] = i; });
    T.kix = {}; T.P.rows.forEach(function (r, i) { T.kix[r[0]] = i; });
    T.Y = T.meta.years; T.YL = T.Y[T.Y.length - 1];
    fillFacts();
    return a;
  });
  T.prod = function (k) { return T.P.rows[T.kix[k]]; };
  T.loadK = function (k) { return retry(function () { return T.load("p/" + k.slice(0, 4)); }).then(function (f) { return f.k[k] || null; }); };
  T.loadC = function (iso) { return retry(function () { return T.load("c/" + iso); }); };
  // a row of a product file as an object; SPP = mean of the available components (at least two)
  T.row = function (r) {
    var cs = [r[4], r[5], r[6]].filter(function (v) { return v != null; });
    return { i: r[0], x: r[1], s: r[2], rca: r[3], c_conc: r[4], c_ind: r[5], c_cap: r[6], pct: r[7],
      spp: cs.length >= 2 ? cs.reduce(function (a, b) { return a + b; }, 0) / cs.length : null };
  };
  T.crow = function (r) {   // a row of a country file
    var cs = [r[5], r[6], r[7]].filter(function (v) { return v != null; });
    return { k: r[0], x: r[1], s: r[2], rca: r[3], pct: r[4], c_conc: r[5], c_ind: r[6], c_cap: r[7],
      spp: cs.length >= 2 ? cs.reduce(function (a, b) { return a + b; }, 0) / cs.length : null };
  };
  // the default product: Vietnam's largest export of the latest year (meta.default_k)
  T.defK = function () {
    return T.ready.then(function () { return T.meta.default_k || T.P.rows[0][0]; });
  };

  // ------------------------------------------------------------------ names
  T.cname = function (iso) { var i = T.cix && T.cix[iso]; return i == null ? iso : T.C.rows[i][T.vi() ? 2 : 1]; };
  T.pname = function (k) { var p = T.prod(k); return p ? p[1] : k; };   // BACI's English name, in both languages
  T.lc = function (s) { return !T.vi() && /^[A-Z][a-z]/.test(s) ? s.charAt(0).toLowerCase() + s.slice(1) : s; };   // mid-sentence, EN only
  T.pshort = function (k, n) {
    var s = T.pname(k), cut = s.search(/[:;(]/);
    if (cut > 12) s = s.slice(0, cut);
    n = n || 56;
    return s.length > n ? s.slice(0, n - 1).replace(/[\s,]+\S*$/, "") + "…" : s;
  };
  T.ch = function (h2) { var c = T.P && T.P.hs2[h2]; return c ? c[T.vi() ? 1 : 0] : h2; };
  T.fold = function (s) { return String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toLowerCase(); };
  // search: countries (EN, VI, ISO3) and products (HS code, EN name, VI chapter name)
  T.findC = function (q, n) {
    q = T.fold(q).trim(); if (!q) return [];
    var out = [];
    T.C.rows.forEach(function (r) {
      var a = T.fold(r[1]), b = T.fold(r[2]), iso = r[0].toLowerCase(), sc = -1;
      if (iso === q) sc = 0; else if (a.indexOf(q) === 0 || b.indexOf(q) === 0) sc = 1;
      else if ((" " + a).indexOf(" " + q) >= 0 || (" " + b).indexOf(" " + q) >= 0) sc = 2;
      if (sc >= 0) out.push({ r: r, s: sc });
    });
    out.sort(function (x, y) { return x.s - y.s || ((T.C.X[y.r[0]] || [0]).slice(-1)[0] || 0) - ((T.C.X[x.r[0]] || [0]).slice(-1)[0] || 0); });
    return out.slice(0, n || 8).map(function (o) { return o.r[0]; });
  };
  T.findK = function (q, n) {
    q = T.fold(q).trim(); if (!q) return [];
    var dig = q.replace(/[.\s]/g, ""), out = [], words = q.split(/\s+/);
    T.P.rows.forEach(function (r) {
      var sc = -1;
      if (/^\d{2,6}$/.test(dig)) { if (r[0].indexOf(dig) === 0) sc = dig.length === 6 ? 0 : 1; }
      else {
        var hay = T.fold(r[1] + " " + (T.P.hs2[r[2]] || []).join(" "));
        if (words.every(function (w) { return hay.indexOf(w) >= 0; })) sc = T.fold(r[1]).indexOf(q) === 0 ? 1 : 2;
      }
      if (sc >= 0) out.push({ r: r, s: sc });
    });
    out.sort(function (x, y) { return x.s - y.s || (x.r[0] < y.r[0] ? -1 : 1); });
    return out.slice(0, n || 10).map(function (o) { return o.r[0]; });
  };

  // ------------------------------------------------------------------ facts in the static text: <span data-f="n_countries">
  function fillFacts() {
    if (!T.meta) return;
    doc.querySelectorAll("[data-f]").forEach(function (e) {
      var k = e.getAttribute("data-f"), v = T.meta[k];
      if (k === "y0") v = T.meta.years[0];
      if (k === "y1") v = T.meta.years[T.meta.years.length - 1];
      if (k === "fl_last_year") v = T.meta.spp.fl_last_year;
      if (k === "world_last") v = T.usd(T.meta.world_total[String(T.meta.years[T.meta.years.length - 1])]);
      e.textContent = v == null ? "–" : typeof v === "number" && v > 3000 ? T.nf(v, 0) : String(v);
    });
    doc.querySelectorAll("[data-meta]").forEach(function (e) {
      var k = e.getAttribute("data-meta");
      if (k === "version") e.textContent = T.meta.version;
      if (k === "built") { var d = T.meta.data_date.split("-"); e.textContent = T.vi() ? +d[2] + "/" + +d[1] + "/" + d[0] : +d[2] + " " + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+d[1] - 1] + " " + d[0]; }
    });
  }
  T.fillFacts = fillFacts;

  // ------------------------------------------------------------------ helpers (as carbon_core.js)
  T.el = function (tag, cls, text) { var e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  T.fail = function (fig, err) {
    if (window.console) console.error("trade atlas:", fig && fig.getAttribute("data-ta"), err);
    if (!fig) return;
    var p = fig.querySelector(".cp-plot");
    if (!p || !p.querySelector("svg, canvas, .ta-drawn")) fig.classList.add("cp-failed");
  };
  T.lazy = function (e, fn) {
    if (!("IntersectionObserver" in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); fn(); } }, { rootMargin: "150px" });
    io.observe(e);
  };
  // run fn now if the figure is on or near the screen, else once it comes near (keeps Play and country changes light)
  T.near = function (e) { var r = e.getBoundingClientRect(), h = window.innerHeight || 800; return r.bottom > -400 && r.top < h + 400; };
  // one pending job per kind ("draw": a full redraw after a change of countries, focus or language; "y": a year
  // update): a later year change no longer wipes out a pending redraw (bug of 2026-12-11: section 3 kept one country)
  T.whenSeen = function (e, fn, kind) {
    kind = kind || "draw";
    if (!("IntersectionObserver" in window) || T.near(e)) { if (e._pend) delete e._pend[kind]; fn(); return; }
    var had = !!e._pend && Object.keys(e._pend).length > 0;
    e._pend = e._pend || {}; e._pend[kind] = fn;
    if (had) return;
    var io = new IntersectionObserver(function (es) {
      if (!es.some(function (x) { return x.isIntersecting; })) return;
      io.disconnect(); var p = e._pend || {}; e._pend = {};
      if (p.draw) p.draw();
      Object.keys(p).forEach(function (k) { if (k !== "draw") p[k](); });
    }, { rootMargin: "400px" });
    io.observe(e);
  };
  // mount(id, [json names], draw(fig, data...)): lazy; redraw on width and language change; one retry on failure
  var FOCUS_FIGS = ["race", "choke", "bump", "traj", "imports", "dumbbell", "scatter", "tool"];   // tool: the main suppliers of section 11 (imports)
  T.mount = function (id, files, draw) {
    doc.querySelectorAll('figure[data-ta="' + id + '"]').forEach(function (fig) {
      function get() { return Promise.all([T.ready].concat(files.map(T.load))); }
      T.lazy(fig, function () {
        retry(get).then(function (ds) {
          var args = [fig].concat(ds.slice(1)), w = 0;
          function go(force) {
            var nw = fig.clientWidth;
            if (!force && nw === w) return;
            w = nw;
            try { draw.apply(null, args); fig.classList.remove("cp-failed"); } catch (e) { T.fail(fig, e); }
          }
          fig._redraw = function () { go(true); };
          go(true);
          var to;
          window.addEventListener("resize", function () { clearTimeout(to); to = setTimeout(function () { go(false); }, 150); });
          T.onLang(function () { go(true); });
          if (FOCUS_FIGS.indexOf(id) >= 0) { T.on("focus", function () { if (id !== "tool" || T.imp()) T.whenSeen(fig, function () { go(true); }); }); if (id !== "tool") T.on("cs", function () { T.whenSeen(fig, function () { go(true); }); }); }
        }, function (e) { T.fail(fig, e); });
      });
    });
  };
  T.plot = function (fig) { var p = fig.querySelector(".cp-plot"); p.textContent = ""; return p; };
  T.title = function (fig, txt) { var h = fig.querySelector(".cp-ftitle"); if (h) h.textContent = txt; };
  // mark a product name inside a figure title: italics in the tone of its industry
  T.hlTitle = function (fig, name, k) {
    var h = fig.querySelector(".cp-ftitle"), tx = h ? h.textContent : "", ix = name ? tx.indexOf(name) : -1;
    if (ix < 0) return;
    h.textContent = ""; h.appendChild(doc.createTextNode(tx.slice(0, ix)));
    var s = T.el("span", "ta-hl", name); s.style.color = T.ink(T.sect(k)[3]); h.appendChild(s);
    h.appendChild(doc.createTextNode(tx.slice(ix + name.length)));
  };
  T.take = function (fig, txt) { var s = fig.closest("section"), p = s && s.querySelector(".cp-take"); if (p) p.textContent = txt; };
  T.key = function (parent, items) {
    var box = T.el("div", "cp-key");
    items.forEach(function (it) {
      if (it.k === "text") { box.appendChild(T.el("span", "cp-key-i cp-key-note", it.t)); return; }
      var row = T.el("span", "cp-key-i"), sv = d3.select(row).append("svg").attr("width", 22).attr("height", 12).attr("aria-hidden", "true");
      if (it.k === "line" || it.k === "dash") sv.append("line").attr("x1", 1).attr("x2", 21).attr("y1", 6).attr("y2", 6).attr("stroke", it.c).attr("stroke-width", it.w || 2).attr("stroke-dasharray", it.k === "dash" ? "4 3" : null);
      else if (it.k === "dot") sv.append("circle").attr("cx", 11).attr("cy", 6).attr("r", 4.5).attr("fill", it.c).attr("stroke", it.s || "none").attr("stroke-width", 1.5);
      else if (it.k === "ring") sv.append("circle").attr("cx", 11).attr("cy", 6).attr("r", 4.5).attr("fill", T.PAPER).attr("stroke", it.c).attr("stroke-width", 2);
      else sv.append("rect").attr("x", 3).attr("y", 1).attr("width", 16).attr("height", 10).attr("fill", it.c).attr("stroke", it.s || "none");
      var kt = T.el("span", "cp-key-t", it.t); if (it.tone) kt.style.color = T.ink(it.c); row.appendChild(kt);
      box.appendChild(row);
    });
    if (parent) parent.appendChild(box);
    return box;
  };
  T.rampKey = function (label, cols, edges, unit) {
    var box = T.el("div", "cp-key cp-key-ramp ta-ramp");
    box.style.gridTemplateColumns = "max-content repeat(" + cols.length + ", 28px)";
    box.appendChild(T.el("span", "cp-ramp-n", label));
    cols.forEach(function (c) { var q = T.el("span", "cp-ramp-c"); q.style.background = c; box.appendChild(q); });
    box.appendChild(T.el("span", "cp-ramp-n cp-ramp-u", unit || ""));
    edges.forEach(function (e) { box.appendChild(T.el("span", "cp-ramp-e", e)); });
    return box;
  };
  T.sppKey = function (ramp) { return T.rampKey(T.vi() ? "Phân vị SPP" : "SPP percentile", ramp || T.SPPR, [""].concat(T.SPPB.map(String)), ""); };
  T.rcaKey = function (ramp) { return T.rampKey("RCA", ramp || T.RCAR, [""].concat(T.RCAB.map(function (v) { return T.nf(v, v < 1 ? 1 : 0); })), ""); };
  T.seg = function (box, items, val, on) {
    box.textContent = "";
    items.forEach(function (it) {
      var b = T.el("button", null, it[1]); b.type = "button"; b.setAttribute("aria-pressed", String(it[0] === val));
      b.addEventListener("click", function () { box.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); on(it[0]); });
      box.appendChild(b);
    });
  };
  T.svg = function (parent, w, h, label) {
    return d3.select(parent).append("svg").attr("viewBox", "0 0 " + w + " " + h).attr("width", w).attr("height", h).attr("role", "img").attr("aria-label", label || "").attr("class", "ta-svg");
  };
  T.narrow = function (w) { return w < 600; };
  T.spread = function (items, gap, lo, hi) {
    items.sort(function (a, b) { return a.y - b.y; });
    items.forEach(function (it, i) { it.ly = i ? Math.max(it.y, items[i - 1].ly + gap) : it.y; });
    if (hi != null && items.length && items[items.length - 1].ly > hi) {
      items[items.length - 1].ly = hi;
      for (var i = items.length - 2; i >= 0; i--) items[i].ly = Math.min(items[i].ly, items[i + 1].ly - gap);
    }
    if (lo != null) items.forEach(function (it) { it.ly = Math.max(lo, it.ly); });
    return items;
  };
  // a search box with a suggestion list: opts {ph, find(q) -> keys, label(key) -> text, pick(key)}
  T.search = function (parent, o) {
    var wrap = T.el("span", "ta-search"), inp = T.el("input"), ul = T.el("ul", "ta-sugg");
    inp.type = "search"; inp.autocomplete = "off"; inp.setAttribute("aria-label", o.ph()); inp.placeholder = o.ph();
    wrap.appendChild(inp); wrap.appendChild(ul); parent.appendChild(wrap); ul.hidden = true;
    var keys = [], act = -1;
    function show() {
      keys = o.find(inp.value); ul.textContent = ""; act = -1;
      keys.forEach(function (k, i) {
        var li = T.el("li", null, o.label(k)); li.setAttribute("role", "option");
        li.addEventListener("mousedown", function (ev) { ev.preventDefault(); choose(i); });
        ul.appendChild(li);
      });
      ul.hidden = !keys.length;
    }
    function choose(i) { if (keys[i] == null) return; ul.hidden = true; inp.value = ""; inp.blur(); o.pick(keys[i]); }
    inp.addEventListener("input", show);
    inp.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowDown" || ev.key === "ArrowUp") { ev.preventDefault(); act = Math.max(0, Math.min(keys.length - 1, act + (ev.key === "ArrowDown" ? 1 : -1))); [].forEach.call(ul.children, function (li, i) { li.className = i === act ? "on" : ""; }); }
      else if (ev.key === "Enter") { ev.preventDefault(); choose(act < 0 ? 0 : act); }
      else if (ev.key === "Escape") ul.hidden = true;
    });
    inp.addEventListener("blur", function () { setTimeout(function () { ul.hidden = true; }, 150); });
    wrap._relabel = function () { inp.placeholder = o.ph(); inp.setAttribute("aria-label", o.ph()); };
    return wrap;
  };

  // ------------------------------------------------------------------ tooltip
  var tip = T.el("div", "at-tip"); tip.setAttribute("role", "tooltip"); tip.hidden = true; doc.body.appendChild(tip);
  T.tip = {
    show: function (ev, node) {
      tip.textContent = ""; tip.appendChild(node); tip.hidden = false;
      var x = ev.clientX, y = ev.clientY;
      if (x == null && ev.target && ev.target.getBoundingClientRect) { var b = ev.target.getBoundingClientRect(); x = b.left + b.width / 2; y = b.top; }
      var w = tip.offsetWidth, h = tip.offsetHeight, vw = root.clientWidth;
      tip.style.left = Math.max(8, x + 14 + w > vw - 8 ? x - 14 - w : x + 14) + "px";
      tip.style.top = (y - h - 12 < 8 ? y + 16 : y - h - 12) + "px";
    },
    hide: function () { tip.hidden = true; }
  };
  window.addEventListener("scroll", T.tip.hide, { passive: true });
  T.card = function (o) {
    var f = doc.createDocumentFragment();
    if (o.h != null) {
      var h = T.el("div", "at-tip-h");
      if (o.sw) { var sw = T.el("span", "at-key at-key-box"); sw.style.background = o.sw; h.appendChild(sw); }
      h.appendChild(T.el("strong", null, o.h)); f.appendChild(h);
    }
    (o.rows || []).forEach(function (r) {
      var d = T.el("div", "at-tip-r");
      if (r[0]) d.appendChild(doc.createTextNode(r[0] + " "));
      d.appendChild(T.el("strong", null, r[1])); f.appendChild(d);
    });
    (o.m || []).forEach(function (t) { f.appendChild(T.el("div", "at-tip-m", t)); });
    return f;
  };
  T.hover = function (sel, card) {
    sel.on("pointerenter pointermove", function (ev, d) { T.tip.show(ev, card(d)); }).on("pointerleave", T.tip.hide)
      .on("focus", function (ev, d) { T.tip.show(ev, card(d)); }).on("blur", T.tip.hide);
  };
  // a position card: exporter, product, year, value, share, RCA, SPP and its three components
  // short: on the opening map, which shows one product (no product name, no components line; Thinh, 2026-12-10)
  T.posCard = function (iso, k, y, r, short) {
    var rows = [[T.t("value"), T.usd(r.x)], [T.t("share"), T.pct(r.s, 1)], [T.t("rca"), T.rca(r.rca)],
      [T.t("spp"), r.pct == null ? T.t("nodata") : T.nf(r.pct, 0)]], m = [];
    if (!short) m.push(T.t("comp") + " " + ["c_conc", "c_ind", "c_cap"].map(function (c) { return T.t(c) + " " + (r[c] == null ? T.t("nodata") : T.z(r[c])); }).join(" · "));
    if (T.C.reexport.indexOf(iso) >= 0) m.push(T.t("reex"));
    return T.card({ h: T.cname(iso) + (short ? "" : " · " + T.pshort(k, 40)) + " · " + y, sw: short ? T.ccol(iso) : T.sppCol(r.pct), rows: rows, m: m });
  };

  // ------------------------------------------------------------------ state in the hash: #k=851712&c=VNM (replaceState; defaults left out)
  T.hs = {
    all: function () {
      var o = {};
      if (T.noHash) return o;
      location.hash.replace(/^#/, "").split("&").forEach(function (kv) { var p = kv.split("="); if (p.length === 2 && p[0]) o[p[0]] = decodeURIComponent(p[1]); });
      return o;
    },
    get: function (k) { return T.hs.all()[k] || null; },
    set: function (k, v) {
      if (T.noHash) return;
      var o = T.hs.all();
      if (v == null || v === "") delete o[k]; else o[k] = v;
      var s = Object.keys(o).map(function (q) { return q + "=" + encodeURIComponent(o[q]).replace(/%2C/g, ","); }).join("&");
      if (window.history && history.replaceState) history.replaceState(null, "", location.pathname + location.search + (s ? "#" + s : ""));
    }
  };
  // tm: "exp" (default) or "imp", the Exports | Imports switch of the bar at the top (trade_bar.js)
  // Countries (Thinh, 2026-12-10): the bar at the top chooses up to MAXC countries (T.st.cs, hash c=VNM,CHN); one of them
  // is active (T.st.c, hash ca= when it is not the first): figures about one country draw the active one and show tabs
  // to switch; figures about many countries draw every chosen country in full colour.
  T.MAXC = 5;
  T.st = { c: "VNM", cs: ["VNM"], k: null, tm: "exp" };
  (function () {
    var c = T.hs.get("c"), a = T.hs.get("ca"), k = T.hs.get("k");
    if (c) { var l = c.split(",").filter(function (q, i, all) { return /^[A-Z]{3}$/.test(q) && all.indexOf(q) === i; }).slice(0, T.MAXC); if (l.length) { T.st.cs = l; T.st.c = l[0]; } }
    if (a && T.st.cs.indexOf(a) >= 0) T.st.c = a;
    if (k && /^\d{6}$/.test(k)) T.st.k = k; if (T.hs.get("tm") === "imp") T.st.tm = "imp";
  })();
  var fns = { c: [], cs: [], k: [], focus: [], tm: [] };
  function fire(w, v) { fns[w].forEach(function (f) { try { f(v); } catch (e) { warn(e); } }); }
  function writeC() {
    var l = T.st.cs;
    T.hs.set("c", l.length === 1 && l[0] === "VNM" ? null : l.join(","));
    T.hs.set("ca", T.st.c === l[0] ? null : T.st.c);
  }
  // focus: the countries drawn in full on the country charts; the rest fade. Every chosen country is in focus; a click
  // on a line, a name or a bar adds another country or takes it out.
  T.focus = [];
  T.chosen = function (iso) { return T.st.cs.indexOf(iso) >= 0; };
  T.inFocus = function (iso) { return T.chosen(iso) || T.focus.indexOf(iso) >= 0; };
  T.toggleFocus = function (iso) {
    if (!iso || T.chosen(iso) || iso === "all" || iso === "rest" || iso === "_o") return;
    var i = T.focus.indexOf(iso); if (i >= 0) T.focus.splice(i, 1); else T.focus.push(iso);
    fire("focus");
  };
  // for one figure: is a country drawn in full? If no country of the figure is in focus, all are.
  T.lit = function (isos) { var any = isos.some(T.inFocus); return function (c) { return !any || T.inFocus(c); }; };
  T.on = function (what, f) { fns[what].push(f); };
  T.setMode = function (m) {
    m = m === "imp" ? "imp" : "exp"; if (m === T.st.tm) return;
    T.st.tm = m; T.hs.set("tm", m === "imp" ? m : null);
    fire("tm", m);
  };
  // make a country the active one (adds it to the chosen list if needed)
  T.setCountry = function (iso) {
    if (!iso) return;
    var added = false;
    if (!T.chosen(iso)) { T.st.cs.push(iso); if (T.st.cs.length > T.MAXC) T.st.cs.shift(); added = true; }
    if (iso === T.st.c && !added) return;
    T.st.c = iso; writeC();
    if (added) { T.focus = T.focus.filter(function (q) { return q !== iso; }); fire("cs"); }
    fire("c", iso);
  };
  T.addCountry = function (iso) { T.setCountry(iso); };
  T.removeCountry = function (iso) {
    var i = T.st.cs.indexOf(iso); if (i < 0 || T.st.cs.length === 1) return;
    T.st.cs.splice(i, 1);
    var was = T.st.c === iso; if (was) T.st.c = T.st.cs[Math.min(i, T.st.cs.length - 1)];
    writeC(); fire("cs"); if (was) fire("c", T.st.c); else fire("focus");
  };
  T.setProduct = function (k, isDefault) {
    if (!k || k === T.st.k) return;
    T.st.k = k; T.hs.set("k", isDefault ? null : k);
    fire("k", k);
  };
})();
