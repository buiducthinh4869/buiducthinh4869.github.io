/* E-commerce atlas v2.0, shared core for the overview and the four chapters: window.EC.
   Pages: ecommerce.html (overview), ecommerce-shopify.html, ecommerce-etsy.html, ecommerce-amazon.html, ecommerce-vn.html.
   Data: data/ecommerce/<chapter>/, written by D:\E-commerce\web\v2\build_*.py and copied by check_v2.py --copy only when
   every check passes (never edit by hand). Text in EC.add(en, vi) tables; tooltips with textContent only; figures redraw on
   langchange and on width change (EC.onLang, EC.onWidth). Hash through EC.hget / EC.hset (replaceState; null removes a key);
   the chosen search term travels between pages as kw=<slot>. Chapter scripts carry the prefix ecom_<chapter>_*.js.
   Load order on every page: site.js, d3, ecom_core.js, then the page's own files (defer). */
(function () {
  "use strict";
  var E = window.EC = window.EC || {};
  var doc = document, root = doc.documentElement;
  E.lang = function () { return root.getAttribute("data-lang") === "vi" ? "vi" : "en"; };
  E.vi = function () { return E.lang() === "vi"; };
  E.reduced = function () { return !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches); };
  E.phone = function () { return !!(window.matchMedia && matchMedia("(max-width: 599px)").matches); };
  E.warn = function (e) { if (window.console) console.warn("e-commerce atlas:", e); };
  var langFns = [], widthFns = [], hashFns = [];
  E.onLang = function (fn) { langFns.push(fn); };
  E.onWidth = function (fn) { widthFns.push(fn); };
  E.onHash = function (fn) { hashFns.push(fn); };
  function run(list) { list.slice().forEach(function (f) { try { f(); } catch (e) { E.warn(e); } }); }
  doc.addEventListener("langchange", function () { run(langFns); });
  var lastW = window.innerWidth, wt = null;
  window.addEventListener("resize", function () {
    if (Math.abs(window.innerWidth - lastW) < 2) return;     // phones fire resize on scroll (address bar): width only
    lastW = window.innerWidth; clearTimeout(wt); wt = setTimeout(function () { run(widthFns); }, 180);
  });

  // ------------------------------------------------------------------ text
  E.TX = E.TX || { en: {}, vi: {} };
  E.add = function (en, vi) { var k; for (k in en) E.TX.en[k] = en[k]; for (k in vi) E.TX.vi[k] = vi[k]; };
  E.t = function (k, v) {
    var s = E.TX[E.lang()][k];
    if (s == null) s = E.TX.en[k];
    if (s == null) return k;
    if (v) for (var a in v) if (Object.prototype.hasOwnProperty.call(v, a)) s = s.split("{" + a + "}").join(v[a]);
    return s;
  };
  E.add({
    fail: "The data for this figure could not be loaded.", loading: "Loading…", few: "not enough items", median_only: "median only",
    overview: "Overview", prev: "Previous chapter", next: "Next chapter", chapter_of: "Chapter {i} of {n}", items: "{n} items",
    p_shopify: "Shopify", p_etsy: "Etsy", p_amazon: "Amazon", p_lazada: "Lazada", p_tiki: "Tiki",
    ch_shopify: "Shopify", ch_etsy: "Etsy", ch_amazon: "Amazon", ch_vn: "Tiki and Lazada", no_ref: "no reference price in the data",
    gl_fail: "Your browser did not open the 3D view (WebGL 2). A flat version is shown below.", gl_retry: "Try again"
  }, {
    fail: "Không tải được dữ liệu cho hình này.", loading: "Đang tải…", few: "chưa đủ sản phẩm", median_only: "chỉ có trung vị",
    overview: "Tổng quan", prev: "Chương trước", next: "Chương sau", chapter_of: "Chương {i} trên {n}", items: "{n} sản phẩm",
    p_shopify: "Shopify", p_etsy: "Etsy", p_amazon: "Amazon", p_lazada: "Lazada", p_tiki: "Tiki",
    ch_shopify: "Shopify", ch_etsy: "Etsy", ch_amazon: "Amazon", ch_vn: "Tiki và Lazada", no_ref: "dữ liệu không có giá tham chiếu",
    gl_fail: "Trình duyệt chưa mở được hình 3D (WebGL 2). Bản phẳng được hiển thị bên dưới.", gl_retry: "Thử lại"
  });

  // ------------------------------------------------------------------ numbers (EN 1,234.5; VI 1.234,5)
  var NF = {};
  E.nf = function (x, dp) {
    if (x == null || isNaN(x)) return "–";
    dp = dp == null ? 0 : dp;
    var k = E.lang() + dp;
    if (!NF[k]) NF[k] = new Intl.NumberFormat(E.vi() ? "vi-VN" : "en-US", { minimumFractionDigits: dp, maximumFractionDigits: dp });
    return NF[k].format(x).replace(/^-/, "−");
  };
  E.int = function (x) { return E.nf(x, 0); };
  E.pct = function (v, dp) { return v == null ? "–" : E.nf(v * 100, dp == null ? 0 : dp) + "%"; };
  E.spct = function (v, dp) { return v == null ? "–" : (v > 0 ? "+" : v < 0 ? "−" : "±") + E.nf(Math.abs(v) * 100, dp == null ? 0 : dp) + "%"; };
  E.usd = function (x, dp) {   // two decimals below 100, none above
    if (x == null || isNaN(x)) return "–";
    var s = E.nf(x, dp != null ? dp : x < 100 ? 2 : 0);
    return E.vi() ? s + " US$" : "US$" + s;
  };
  E.vnd = function (x) { return x == null || isNaN(x) ? "–" : E.nf(x, 0) + " ₫"; };
  E.times = function (x) { return x == null || isNaN(x) ? "–" : E.nf(x, x < 10 ? 1 : 0) + "×"; };
  E.date = function (iso) {   // "2026-12-15" -> 15 Dec 2026 / 15/12/2026
    if (!iso) return "–";
    if (E.vi()) return iso.slice(8, 10) + "/" + iso.slice(5, 7) + "/" + iso.slice(0, 4);
    var m = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+iso.slice(5, 7) - 1];
    return (+iso.slice(8, 10)) + " " + m + " " + iso.slice(0, 4);
  };
  E.fmt = function (v, f) {
    return f === "pct" ? E.pct(v) : f === "pct1" ? E.pct(v, 1) : f === "usd" ? E.usd(v) : f === "vnd" ? E.vnd(v) :
      f === "times" ? E.times(v) : f === "date" ? E.date(v) : f === "dec1" ? E.nf(v, 1) : f === "dec2" ? E.nf(v, 2) : E.int(v);
  };

  // ------------------------------------------------------------------ data (one retry after 1.2 s)
  var cache = {};
  E.get = function (url, bin) {
    if (cache[url]) return cache[url];
    var f = function () { return fetch(url).then(function (r) { if (!r.ok) throw new Error(url + " " + r.status); return bin ? r.arrayBuffer() : r.json(); }); };
    cache[url] = f().catch(function () { return new Promise(function (ok) { setTimeout(ok, 1200); }).then(f); });
    cache[url].catch(function () { delete cache[url]; });
    return cache[url];
  };
  E.data = function (chapter, name) { return E.get("data/ecommerce/" + chapter + "/" + name, /\.bin$/.test(name)); };
  // facts: <span data-ecv="path.to.value" data-fmt="pct|pct1|usd|vnd|times|int|date|dec1|dec2"> filled from an object
  E.facts = function (obj, scope) {
    (scope || doc).querySelectorAll("[data-ecv]").forEach(function (el) {
      var v = el.getAttribute("data-ecv").split(".").reduce(function (o, k) { return o == null ? o : o[k]; }, obj);
      if (v === undefined) return;
      el.textContent = typeof v === "string" && !el.hasAttribute("data-fmt") ? v : E.fmt(v, el.getAttribute("data-fmt"));
    });
  };
  // density series {m, q (base64 uint8)} -> Float32Array on the grid (same format as the Etsy chapter)
  E.dens = function (e) {
    if (!e) return null;
    if (e._d) return e._d;
    var s = atob(e.q), n = s.length, d = new Float32Array(n);
    for (var i = 0; i < n; i++) d[i] = s.charCodeAt(i) / 255 * e.m;
    e._d = d; return d;
  };
  E.gridArr = function (g) { var a = [], n = Math.round((g.hi - g.lo) / g.step) + 1; for (var i = 0; i < n; i++) a.push(g.lo + i * g.step); return a; };

  // ------------------------------------------------------------------ platforms and chapters (fixed colours, design order)
  // Colours checked with the dataviz validator on paper #faf9f5 and the dark stage #0b1620 (adjacent pairs pass; any
  // two platforms reach the 6-8 floor band, so every mark also carries its platform name).
  // v2.1: a dark-theme variant per platform (dk), validated on #0b1620 (adjacent pairs pass; all pairs WARN 7.1 protan,
  // so marks keep their platform name). EC.pcol(k) = paper colour (figures on the page); EC.pcol(k, EC.theme()) in heroes.
  E.PLAT = [
    { k: "shopify", col: "#0f8a6a", dk: "#1a9a76", ch: "shopify" }, { k: "etsy", col: "#b8860b", dk: "#c5951a", ch: "etsy" },
    { k: "amazon", col: "#2a6fc0", dk: "#3d82d4", ch: "amazon" }, { k: "lazada", col: "#e0608f", dk: "#e8709c", ch: "vn" }, { k: "tiki", col: "#b83232", dk: "#c93c3c", ch: "vn" }
  ];
  E.pcol = function (k, th) { for (var i = 0; i < E.PLAT.length; i++) if (E.PLAT[i].k === k) return th === "dark" ? E.PLAT[i].dk : E.PLAT[i].col; return th === "dark" ? "#8fa0ad" : "#6b6f72"; };
  E.hcol = function (k) { return E.pcol(k, E.theme()); };
  E.pname = function (k) { return E.t("p_" + k); };
  E.CH = [
    { k: "shopify", page: "ecommerce-shopify.html" }, { k: "etsy", page: "ecommerce-etsy.html" },
    { k: "amazon", page: "ecommerce-amazon.html" }, { k: "vn", page: "ecommerce-vn.html" }
  ];
  E.chPage = function (k) { for (var i = 0; i < E.CH.length; i++) if (E.CH[i].k === k) return E.CH[i].page; return "ecommerce.html"; };

  // ------------------------------------------------------------------ hash (replaceState; null or "" removes a key)
  E.hget = function (k) {
    var h = location.hash.replace(/^#/, ""), out = {};
    h.split("&").forEach(function (p) {
      if (!p) return;
      var i = p.indexOf("=");
      try { out[decodeURIComponent(i < 0 ? p : p.slice(0, i))] = i < 0 ? "" : decodeURIComponent(p.slice(i + 1)); } catch (e) { /* bad escape */ }
    });
    return k ? out[k] : out;
  };
  E.hset = function (o) {
    var cur = E.hget(), k;
    for (k in o) { if (o[k] == null || o[k] === "") delete cur[k]; else cur[k] = String(o[k]); }
    var s = Object.keys(cur).map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(cur[k]).replace(/%2C/g, ","); }).join("&");
    try { history.replaceState(null, "", s ? "#" + s : location.pathname + location.search); } catch (e) { location.hash = s; }
    run(hashFns);
  };
  E.kw = function () { var v = E.hget("kw"); return v != null && /^\d+$/.test(v) && +v < 33 ? +v : null; };
  E.setKw = function (slot) { E.hset({ kw: slot == null ? null : slot }); };
  E.withKw = function (href) { var k = E.kw(); return k == null ? href : href.split("#")[0] + "#kw=" + k; };

  // ------------------------------------------------------------------ chapter navigation: ← Overview · ‹ previous · next ›
  // <nav class="ec-chnav-host" aria-label="Chapters"></nav> at the top and the bottom of a chapter; EC.navAll(key).
  E.chapterNav = function (el, key) {
    if (!el) return;
    function draw() {
      var i = -1; E.CH.forEach(function (c, j) { if (c.k === key) i = j; });
      el.textContent = "";
      el.classList.add("ec-chnav");
      var a = doc.createElement("a"); a.className = "ec-chnav-ov"; a.href = E.withKw("ecommerce.html"); a.textContent = "← " + E.t("overview");
      el.appendChild(a);
      var mid = doc.createElement("span"); mid.className = "ec-chnav-pn";
      [[i - 1, "prev"], [i + 1, "next"]].forEach(function (p, j) {
        var c = E.CH[p[0]];
        if (j === 1) mid.appendChild(doc.createTextNode(" · "));
        if (!c) { var s = doc.createElement("span"); s.className = "ec-chnav-off"; s.textContent = j ? E.t("next") + " ›" : "‹ " + E.t("prev"); mid.appendChild(s); return; }
        var b = doc.createElement("a"); b.href = E.withKw(c.page); b.setAttribute("rel", j ? "next" : "prev");
        b.setAttribute("aria-label", E.t(p[1]) + ": " + E.t("ch_" + c.k));
        b.textContent = j ? E.t("ch_" + c.k) + " ›" : "‹ " + E.t("ch_" + c.k); mid.appendChild(b);
      });
      el.appendChild(mid);
      var dots = doc.createElement("span"); dots.className = "ec-chnav-dots"; dots.setAttribute("role", "img");
      dots.setAttribute("aria-label", E.t("chapter_of", { i: i + 1, n: E.CH.length }));
      E.CH.forEach(function (c, j) {
        var d = doc.createElement("a"); d.href = E.withKw(c.page); d.className = "ec-chdot" + (j === i ? " is-on" : "");
        d.title = E.t("ch_" + c.k); d.setAttribute("aria-hidden", "true"); d.tabIndex = -1;
        d.style.setProperty("--dc", c.k === "vn" ? E.pcol("tiki") : E.pcol(c.k)); dots.appendChild(d);
      });
      el.appendChild(dots);
    }
    draw(); E.onLang(draw); E.onHash(draw);
  };
  E.navAll = function (key) { doc.querySelectorAll(".ec-chnav-host").forEach(function (el) { E.chapterNav(el, key); }); };

  // ------------------------------------------------------------------ card (hover / tap), textContent only
  var card = null;
  E.card = function (x, y, title, rows, colour) {
    if (!card) { card = doc.createElement("div"); card.className = "ec-card2"; card.setAttribute("role", "status"); doc.body.appendChild(card); }
    card.textContent = "";
    var h = doc.createElement("p"); h.className = "ec-card2-h";
    if (colour) { var sw = doc.createElement("span"); sw.className = "ec-sw"; sw.style.background = colour; h.appendChild(sw); }
    h.appendChild(doc.createTextNode(title)); card.appendChild(h);
    (rows || []).forEach(function (r) {
      if (r == null) return;
      var p = doc.createElement("p");
      if (Array.isArray(r)) { var a = doc.createElement("span"); a.textContent = r[0]; var b = doc.createElement("b"); b.textContent = r[1]; p.appendChild(a); p.appendChild(b); }
      else { p.className = "ec-card2-note"; p.textContent = r; }
      card.appendChild(p);
    });
    card.style.display = "block";
    var w = card.offsetWidth, hh = card.offsetHeight, vw = window.innerWidth, vh = window.innerHeight;
    var L = x + 14 + w > vw - 8 ? Math.max(8, x - 14 - w) : x + 14, T = y + 14 + hh > vh - 8 ? Math.max(8, y - 14 - hh) : y + 14;
    card.style.left = L + "px"; card.style.top = T + "px";
  };
  E.hideCard = function () { if (card) card.style.display = "none"; };
  window.addEventListener("scroll", function () { E.hideCard(); }, { passive: true });

  // ------------------------------------------------------------------ lazy mount, three.js, WebGL probe and note
  E.whenSeen = function (el, fn) {
    if (!el) return;
    if (!("IntersectionObserver" in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); fn(); } }, { rootMargin: "300px" });
    io.observe(el);
  };
  var threeP = null;
  E.three = function () {   // three.js 0.170 ES module, jsDelivr then unpkg
    if (threeP) return threeP;
    var V = "0.170.0", u = ["https://cdn.jsdelivr.net/npm/three@" + V + "/build/three.module.min.js", "https://unpkg.com/three@" + V + "/build/three.module.min.js"];
    threeP = import(u[0]).catch(function () { return import(u[1]); });
    threeP.catch(function () { threeP = null; });
    return threeP;
  };
  E.glOK = function () {   // WebGL 2 probe; the probe context is given back at once (hash gl=flat forces the 2D path)
    if (E.hget("gl") === "flat") return false;
    try {
      var c = doc.createElement("canvas"), g = c.getContext("webgl2");
      if (!g) return false;
      var x = g.getExtension("WEBGL_lose_context"); if (x) x.loseContext();
      return true;
    } catch (e) { return false; }
  };
  // note with a Try again button above a 2D fallback; retry() runs on click, after 1.5 s and on visibilitychange
  E.glNote = function (host, retry) {
    var p = doc.createElement("p"); p.className = "ec-glnote";
    var s = doc.createElement("span"), b = doc.createElement("button"); b.type = "button"; b.className = "ec-retry";
    function txt() { s.textContent = E.t("gl_fail") + " "; b.textContent = E.t("gl_retry"); }
    txt(); E.onLang(txt);
    p.appendChild(s); p.appendChild(b); host.insertBefore(p, host.firstChild);
    var done = false;
    function go() { if (done || E.hget("gl") === "flat") return; if (E.glOK()) { done = true; p.remove(); retry(); } }
    b.addEventListener("click", go);
    setTimeout(go, 1500);
    doc.addEventListener("visibilitychange", function () { if (!doc.hidden) go(); });
    return p;
  };

  // ------------------------------------------------------------------ tabs (Seller insights | Research notes), hash tab=
  E.tabs = function (host) {
    if (!host) return;
    var btns = Array.prototype.slice.call(host.querySelectorAll("[role=tab]"));
    function show(k, write) {
      btns.forEach(function (b) {
        var on = b.getAttribute("data-tab") === k;
        b.setAttribute("aria-selected", on ? "true" : "false"); b.tabIndex = on ? 0 : -1;
        var p = doc.getElementById(b.getAttribute("aria-controls")); if (p) p.hidden = !on;
      });
      if (write) E.hset({ tab: k === btns[0].getAttribute("data-tab") ? null : k });
      window.dispatchEvent(new Event("ec-tab"));
    }
    btns.forEach(function (b, i) {
      b.addEventListener("click", function () { show(b.getAttribute("data-tab"), true); });
      b.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        var j = (i + (e.key === "ArrowRight" ? 1 : btns.length - 1)) % btns.length; btns[j].focus(); show(btns[j].getAttribute("data-tab"), true);
      });
    });
    var want = E.hget("tab"), ok = btns.some(function (b) { return b.getAttribute("data-tab") === want; });
    show(ok ? want : btns[0].getAttribute("data-tab"), false);
  };

  // ------------------------------------------------------------------ theme (R2): one choice for all five pages
  // localStorage ecomTheme = light | dark; without a choice: prefers-color-scheme, else light. Hash th=light|dark wins
  // (links, QA) without being stored. Every .ec-hero (and [data-ec-themed]) gets .ec-light / .ec-dark; <html data-ec-theme>.
  var TKEY = "ecomTheme", themeFns = [];
  function stored() { try { var v = localStorage.getItem(TKEY); return v === "light" || v === "dark" ? v : null; } catch (e) { return null; } }
  E.theme = function () {
    var h = E.hget("th"); if (h === "light" || h === "dark") return h;
    var s = stored(); if (s) return s;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  };
  E.dark = function () { return E.theme() === "dark"; };
  E.onTheme = function (fn) { themeFns.push(fn); };
  var lastTh = null;
  function applyTheme(force) {
    var k = E.theme(); root.setAttribute("data-ec-theme", k);
    doc.querySelectorAll(".ec-hero, [data-ec-themed]").forEach(function (el) { el.classList.toggle("ec-light", k === "light"); el.classList.toggle("ec-dark", k === "dark"); });
    doc.querySelectorAll(".ec-theme button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-th") === k)); });
    if (k !== lastTh || force) { var was = lastTh; lastTh = k; if (was != null) run(themeFns); }
  }
  E.applyTheme = function () { applyTheme(false); };
  E.setTheme = function (k) {
    if (k !== "light" && k !== "dark") return;
    try { localStorage.setItem(TKEY, k); } catch (e) { /* storage blocked: the switch still works for this page */ }
    if (E.hget("th")) E.hset({ th: null });
    applyTheme(false);
  };
  window.addEventListener("storage", function (e) { if (e.key === TKEY) applyTheme(false); });
  if (window.matchMedia) { var mq = matchMedia("(prefers-color-scheme: dark)"); var mqf = function () { if (!stored()) applyTheme(false); }; if (mq.addEventListener) mq.addEventListener("change", mqf); }
  E.onHash(function () { applyTheme(false); });
  E.add({ th_light: "Light", th_dark: "Dark", th_group: "Colour theme" }, { th_light: "Sáng", th_dark: "Tối", th_group: "Giao diện màu" });
  // "Light | Dark" switch for a hero toolbar
  E.themeSwitch = function (host) {
    var g = doc.createElement("span"); g.className = "ec-theme"; g.setAttribute("role", "group");
    ["light", "dark"].forEach(function (k) {
      var b = doc.createElement("button"); b.type = "button"; b.setAttribute("data-th", k); b.setAttribute("aria-pressed", String(E.theme() === k));
      b.addEventListener("click", function () { E.setTheme(k); }); g.appendChild(b);
    });
    function txt() { g.setAttribute("aria-label", E.t("th_group")); g.children[0].textContent = E.t("th_light"); g.children[1].textContent = E.t("th_dark"); }
    txt(); E.onLang(txt);
    if (host) host.appendChild(g);
    applyTheme(false);
    return g;
  };
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", function () { applyTheme(false); }); else applyTheme(false);

  // ------------------------------------------------------------------ steps (R1): chips, ‹ ›, arrow keys, Play
  // Steps change only by the reader: chips, the ‹ › buttons, ArrowLeft/Right while focus is inside `scope` (not in a
  // field), or Play (seconds per step 2-15, default 5), which stops on any pointer, key or wheel input outside its own
  // controls and at the last step. Nothing here listens to scroll.
  // o: {host, scope, steps: [{k, label()}], cur, onGo(k), play: true}; returns {el, set(k), stop(), cur()}
  E.add({ st_prev: "Previous step", st_next: "Next step", st_play: "Play", st_pause: "Pause", st_secs: "{n} s per step", st_steps: "Steps", st_speed: "Seconds per step" },
    { st_prev: "Bước trước", st_next: "Bước sau", st_play: "Chạy", st_pause: "Dừng", st_secs: "{n} giây mỗi bước", st_steps: "Các bước", st_speed: "Số giây mỗi bước" });
  E.stepper = function (o) {
    var nav = doc.createElement("div"); nav.className = "ec-stepnav";
    var row = doc.createElement("div"); row.className = "ec-steprow"; row.setAttribute("role", "tablist"); nav.appendChild(row);
    var cur = o.cur, timer = null, secs = 5, chips = [];
    var prev = doc.createElement("button"); prev.type = "button"; prev.className = "ec-stbtn"; prev.textContent = "‹";
    var next = doc.createElement("button"); next.type = "button"; next.className = "ec-stbtn"; next.textContent = "›";
    row.appendChild(prev);
    o.steps.forEach(function (s, i) {
      var b = doc.createElement("button"); b.type = "button"; b.className = "ec-chip"; b.setAttribute("role", "tab"); b.dataset.k = s.k;
      var n = doc.createElement("b"); n.textContent = String(i + 1); b.appendChild(n); b.appendChild(doc.createElement("span"));
      b.addEventListener("click", function () { stop(); go(s.k); });
      chips.push(b); row.appendChild(b);
    });
    row.appendChild(next);
    var pl = null, rng = null, lab = null;
    if (o.play !== false) {
      var wrap = doc.createElement("span"); wrap.className = "ec-play";
      pl = doc.createElement("button"); pl.type = "button"; pl.className = "ec-stbtn ec-playbtn";
      rng = doc.createElement("input"); rng.type = "range"; rng.min = "2"; rng.max = "15"; rng.step = "1"; rng.value = "5"; rng.className = "ec-secs";
      lab = doc.createElement("span"); lab.className = "ec-secsl";
      wrap.appendChild(pl); wrap.appendChild(rng); wrap.appendChild(lab); nav.appendChild(wrap);
      pl.addEventListener("click", function () { if (timer) stop(); else start(); });
      rng.addEventListener("input", function () { secs = +rng.value; txt(); if (timer) { clearInterval(timer); timer = setInterval(tickP, secs * 1000); } });
    }
    function idx(k) { for (var i = 0; i < o.steps.length; i++) if (o.steps[i].k === k) return i; return 0; }
    function mark() {
      chips.forEach(function (b, i) { var on = o.steps[i].k === cur; b.setAttribute("aria-selected", String(on)); b.tabIndex = on ? 0 : -1; });
      var i = idx(cur); prev.disabled = i === 0; next.disabled = i === o.steps.length - 1;
    }
    function txt() {
      row.setAttribute("aria-label", E.t("st_steps"));
      chips.forEach(function (b, i) { b.lastChild.textContent = o.steps[i].label(); });
      prev.setAttribute("aria-label", E.t("st_prev")); next.setAttribute("aria-label", E.t("st_next"));
      if (pl) { pl.textContent = timer ? "❚❚ " + E.t("st_pause") : "▶ " + E.t("st_play"); pl.setAttribute("aria-pressed", String(!!timer)); rng.setAttribute("aria-label", E.t("st_speed")); lab.textContent = E.t("st_secs", { n: secs }); }
    }
    function go(k) { if (k === cur) return; cur = k; mark(); o.onGo(k); }
    function step(d) { var i = idx(cur) + d; if (i >= 0 && i < o.steps.length) go(o.steps[i].k); }
    function tickP() { if (idx(cur) >= o.steps.length - 1) { stop(); return; } step(1); if (idx(cur) >= o.steps.length - 1) stop(); }
    function start() { if (idx(cur) >= o.steps.length - 1) go(o.steps[0].k); timer = setInterval(tickP, secs * 1000); txt(); }
    function stop() { if (!timer) return; clearInterval(timer); timer = null; txt(); }
    prev.addEventListener("click", function () { stop(); step(-1); });
    next.addEventListener("click", function () { stop(); step(1); });
    var scope = o.scope || o.host;
    if (scope) {
      if (!scope.hasAttribute("tabindex") && !/^(BUTTON|A|INPUT|SELECT)$/.test(scope.tagName)) scope.tabIndex = -1;
      scope.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
        var t = e.target && e.target.tagName; if (t === "INPUT" || t === "SELECT" || t === "TEXTAREA") return;
        e.preventDefault(); stop(); step(e.key === "ArrowRight" ? 1 : -1);
        var b = chips[idx(cur)]; if (b && nav.contains(doc.activeElement)) b.focus();
      });
    }
    ["pointerdown", "keydown", "wheel"].forEach(function (ev) {
      doc.addEventListener(ev, function (e) { if (timer && !(pl && (e.target === pl || e.target === rng))) stop(); }, { capture: true, passive: true });
    });
    txt(); mark(); E.onLang(txt);
    if (o.host) o.host.appendChild(nav);
    return { el: nav, set: function (k) { cur = k; mark(); }, stop: stop, cur: function () { return cur; }, playing: function () { return !!timer; } };
  };

  // ------------------------------------------------------------------ slot select shared within a page (hash kw=)
  // slots: [{slot, label_en, label_vi, ok (bool), why_en, why_vi}]; returns {el, set(v)}
  E.slotSelect = function (host, slots, cur, onChange) {
    var sel = doc.createElement("select"); sel.className = "ec-sel";
    sel.setAttribute("aria-label", E.vi() ? "Từ khóa" : "Search term");
    function fill() {
      sel.textContent = "";
      slots.forEach(function (s) {
        var o = doc.createElement("option"); o.value = s.slot;
        o.textContent = (E.vi() ? s.label_vi : s.label_en) + (s.ok === false ? " — " + (E.vi() ? s.why_vi : s.why_en) : "");
        if (s.ok === false) o.disabled = true;
        sel.appendChild(o);
      });
      sel.value = String(cur);
      sel.setAttribute("aria-label", E.vi() ? "Từ khóa" : "Search term");
    }
    fill(); E.onLang(fill);
    sel.addEventListener("change", function () { cur = +sel.value; E.setKw(cur); onChange(cur); });
    host.appendChild(sel);
    return { el: sel, set: function (v) { cur = v; sel.value = String(v); } };
  };
})();
