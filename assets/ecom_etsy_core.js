/* E-commerce atlas, Etsy chapter (ecommerce-etsy.html): the Etsy layer on top of the shared core (ecom_core.js, loaded first).
   The shared core owns: lang, text tables (EC.add / EC.t, kept as they are), number formats, EC.dens, hash EC.hget / hset,
   EC.kw / setKw, EC.card (x, y, title, rows), EC.onWidth(fn), EC.glOK, chapter nav. This file adds Etsy state:
   E.D, E.load, E.core, E.points, E.st (hash c rk top step tab t, plus kw), E.set, E.on, tooltip E.tip / E.tcard / E.hover,
   E.termSelect, E.mount, E.fitWidth(el, fn) and fillFacts for [data-ec].
   Data: data/ecommerce/etsy/*, written by D:\E-commerce\web\build_web_etsy.py and copied by check_web_etsy.py only
   when every check passes (never edit by hand). Tooltips with textContent only; everything re-renders on langchange.
   Hash (#c=GB&rk=n&top=8&step=5&tab=seller&t=coffee-mug&kw=1) through EC.hs (a thin layer on EC.hget / EC.hset, so
   keys of other pages such as kw stay); defaults are left out. Events: EC.on("c" | "term" | "tab" | "rank", fn).
   kw=<slot> selects the search term whose slot (terms.json) equals it; changing the term writes kw back. */
(function () {
  "use strict";
  var E = window.EC = window.EC || {};
  var doc = document, root = doc.documentElement;
  if (!E.hset || !E.add) { if (window.console) console.warn("e-commerce atlas: ecom_core.js must load before ecom_etsy_core.js"); return; }
  E.D = E.D || "data/ecommerce/etsy/";   // a dev page may point elsewhere
  E.onLang(function () { fillFacts(); });
  // Etsy's own text keys (the shared core's E.TX, E.add and E.t are used as they are)
  E.add({
    fail: "The data for this figure could not be loaded.", loading: "Loading…", n_list: "{n} listings", n_list1: "{n} listing",
    few: "few listings", notyet: "not enough listings yet", rest: "Rest of the world", all: "All sellers", unknown: "Unknown"
  }, {
    fail: "Không tải được dữ liệu cho hình này.", loading: "Đang tải…", n_list: "{n} tin đăng", n_list1: "{n} tin đăng",
    few: "ít tin đăng", notyet: "chưa đủ tin đăng", rest: "Phần còn lại của thế giới", all: "Mọi người bán", unknown: "Không rõ"
  });

  // ------------------------------------------------------------------ data
  var cache = {};
  function get(url, bin) {
    var f = function () { return fetch(url).then(function (r) { if (!r.ok) throw new Error(url + " " + r.status); return bin ? r.arrayBuffer() : r.json(); }); };
    return f().catch(function () { return new Promise(function (ok) { setTimeout(ok, 1200); }).then(f); });
  }
  E.load = function (name) {
    if (!cache[name]) { cache[name] = get(E.D + name, /\.bin$/.test(name)); cache[name].catch(function () { delete cache[name]; }); }
    return cache[name];
  };
  E.core = function () {   // meta, terms, countries, ridges: what the hero and every tab need
    if (E._core) return E._core;
    E._core = Promise.all(["meta.json", "terms.json", "countries.json", "ridges.json"].map(E.load)).then(function (a) {
      E.meta = a[0]; E.terms = a[1]; E.countries = a[2]; E.ridges = a[3];
      E.termById = {}; E.terms.forEach(function (t) { E.termById[t.id] = t; });
      E.cByIso = {}; E.countries.forEach(function (c, i) { c.ix = i; E.cByIso[c.iso2] = c; });
      var g = E.ridges.grid; E.grid = [];
      for (var i = 0; i < g.n; i++) E.grid.push(g.x0 + (g.x1 - g.x0) * i / (g.n - 1));
      initState(); fillFacts();
      return E;
    });
    E._core.catch(function () { E._core = null; });
    return E._core;
  };
  E.points = function () {   // points.bin: u8 term | u8 country | u8 rand | pad | i16 logp*1000
    return Promise.all([E.core(), E.load("points.bin")]).then(function (a) {
      if (E.pts) return E.pts;
      var buf = a[1], n = E.meta.points.n, off = 3 * n + (3 * n) % 2;
      E.pts = { n: n, term: new Uint8Array(buf, 0, n), country: new Uint8Array(buf, n, n), rand: new Uint8Array(buf, 2 * n, n),
        lp: new Int16Array(buf.slice(off, off + 2 * n)), scale: E.meta.points.logp_scale };
      return E.pts;
    });
  };
  E.tlabel = function (t) { return t ? (E.vi() ? t.label_vi : t.label_en) : ""; };
  E.cname = function (iso) { var c = E.cByIso && E.cByIso[iso]; return c ? (E.vi() ? c.name_vi : c.name_en) : iso; };
  E.note = function (t) {   // "what Etsy returns": the term's three most used tags
    return E.t("note", { tags: t.top_tags.join(", ") });
  };
  E.add({ note: "Etsy returns: {tags}" }, { note: "Etsy trả về: {tags}" });

  // ------------------------------------------------------------------ hash and state
  E.hs = {   // thin layer on the shared hash: keys of other pages (kw, gl ...) stay when Etsy writes its own
    get: function (k) { var v = E.hget(k); return v === undefined ? null : v; },
    set: function (k, v) { var o = {}; o[k] = v; E.hset(o); }
  };
  // search-term slot <-> term (terms.json carries slot = position in config/keywords.yaml; null when the atlas has no match)
  E.slotOf = function (id) { var t = E.termById && E.termById[id]; return t && t.slot != null ? t.slot : null; };
  E.termOfSlot = function (slot) {
    if (slot == null || !E.terms) return null;
    for (var i = 0; i < E.terms.length; i++) if (E.terms[i].slot === slot) return E.terms[i].id;
    return null;
  };
  var fns = {};
  E.on = function (ev, fn) { (fns[ev] = fns[ev] || []).push(fn); };
  E.emit = function (ev, x) { (fns[ev] || []).forEach(function (f) { try { f(x); } catch (e) { E.warn(e); } }); };
  E.st = {};
  function initState() {
    var c = E.hs.get("c"), rk = E.hs.get("rk"), top = E.hs.get("top"), tab = E.hs.get("tab"), t = E.hs.get("t");
    E.st.c = c && E.ridges.countries[c] ? c : E.meta.default_country;
    E.st.rk = rk === "p" ? "p" : "n";
    E.st.top = top === "5" || top === "all" ? top : top === "8" ? "8" : (E.phone() ? "5" : "8");
    E.st.tab = tab === "research" ? "research" : "seller";
    var big = E.terms.slice().sort(function (a, b) { return b.n - a.n; })[0];
    E.st.termDefault = big.id;
    E.st.term = t && E.termById[t] ? t : E.termOfSlot(E.kw()) || big.id;   // t= (Etsy's own key) first, then kw=
    if (!E._kwBound) {   // a link to this page with another kw= while it is open
      E._kwBound = true;
      window.addEventListener("hashchange", function () { var id = E.termOfSlot(E.kw()); if (id) E.set("term", id); });
    }
  }
  E.set = function (k, v, quiet) {
    if (E.st[k] === v) return;
    E.st[k] = v;
    var key = { c: "c", rk: "rk", top: "top", tab: "tab", term: "t" }[k];
    var def = { c: E.meta.default_country, rk: "n", top: E.phone() ? "5" : "8", tab: "seller", term: E.st.termDefault }[k];
    if (key) {
      var o = {}; o[key] = v === def ? null : v;
      if (k === "term") o.kw = E.slotOf(v);   // the chapter nav carries the chosen term (null removes kw: no matching slot)
      E.hset(o);
    }
    if (!quiet) E.emit(k, v);
  };

  // ------------------------------------------------------------------ DOM helpers, tooltip
  E.el = function (tag, cls, text) { var e = doc.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  var tip = E.el("div", "at-tip"); tip.setAttribute("role", "tooltip"); tip.hidden = true;
  E.tip = {
    show: function (ev, node) {
      if (!tip.parentNode) doc.body.appendChild(tip);
      tip.textContent = ""; tip.appendChild(node); tip.hidden = false;
      var x = ev.clientX, y = ev.clientY;
      if (x == null) { var r = ev.target.getBoundingClientRect(); x = r.left + r.width / 2; y = r.top; }
      var w = tip.offsetWidth, h = tip.offsetHeight, vw = root.clientWidth;
      tip.style.left = Math.max(8, x + 14 + w > vw - 8 ? x - 14 - w : x + 14) + "px";
      tip.style.top = Math.max(8, y - h - 12 < 8 ? y + 16 : y - h - 12) + "px";
    },
    hide: function () { tip.hidden = true; }
  };
  window.addEventListener("scroll", function () { E.tip.hide(); }, { passive: true });
  // tooltip card (named tcard: EC.card of the shared core has another signature): {h: title, sub: line, rows: [[label, value], ...], m: [note, ...]}
  E.tcard = function (o) {
    var f = doc.createDocumentFragment(), d = E.el("div");
    var h = E.el("div", "at-tip-h"); h.appendChild(E.el("strong", null, o.h)); d.appendChild(h);
    if (o.sub) d.appendChild(E.el("div", "at-tip-m", o.sub));
    (o.rows || []).forEach(function (r) {
      var row = E.el("div", "at-tip-r"); row.appendChild(E.el("span", null, r[0] + " ")); row.appendChild(E.el("strong", null, r[1])); d.appendChild(row);
    });
    if (o.table) d.appendChild(o.table);
    (o.m || []).forEach(function (t) { d.appendChild(E.el("div", "at-tip-m", t)); });
    f.appendChild(d); return f;
  };
  // tooltips on d3 selections: fn(d) returns a card
  E.hover = function (sel, fn) {
    sel.on("pointerenter pointermove", function (ev, d) { E.tip.show(ev, E.tcard(fn(d))); }).on("pointerleave", E.tip.hide)
      .attr("tabindex", 0).on("focus", function (ev, d) { E.tip.show(ev, E.tcard(fn(d))); }).on("blur", E.tip.hide);
  };


  // ------------------------------------------------------------------ term selector shared by a tab's figures
  E.add({ t_pick: "Search term", t_count: "{n} priced listings" }, { t_pick: "Từ khóa tìm kiếm", t_count: "{n} tin đăng có giá" });
  E.termSelect = function (host) {
    host.textContent = "";
    var lab = E.el("label", "ec-tsel-l"), sel = E.el("select", "ec-tsel-s"), note = E.el("p", "ec-tsel-n");
    var cap = E.el("span", null, E.t("t_pick")); lab.appendChild(cap); lab.appendChild(sel); host.appendChild(lab); host.appendChild(note);
    function fill() {
      cap.textContent = E.t("t_pick"); sel.textContent = "";
      E.terms.slice().sort(function (a, b) { return E.tlabel(a).localeCompare(E.tlabel(b), E.lang()); }).forEach(function (t) {
        var o = E.el("option", null, E.tlabel(t)); o.value = t.id; sel.appendChild(o);
      });
      sel.value = E.st.term; upd();
    }
    function upd() { var t = E.termById[E.st.term]; note.textContent = E.note(t) + " · " + E.t("t_count", { n: E.nf(t.n) }); }
    sel.addEventListener("change", function () { E.set("term", sel.value); });
    E.on("term", function () { sel.value = E.st.term; upd(); });
    E.onLang(fill); fill();
  };

  // ------------------------------------------------------------------ figures: lazy mount, width, failure
  E.mount = function (fig, draw) {
    var done = false;
    function go() {
      if (done) return; done = true;
      E.core().then(function () { return draw(fig); }).catch(function (e) {
        E.warn(e); fig.classList.add("ec-failed");
      });
    }
    if (!("IntersectionObserver" in window)) { go(); return; }
    var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); go(); } }, { rootMargin: "600px 0px" });
    io.observe(fig);
  };
  E.fitWidth = function (el, fn) {
    var w = el.clientWidth, tm = 0;
    if (window.ResizeObserver) new ResizeObserver(function () {
      if (Math.abs(el.clientWidth - w) < 2) return; w = el.clientWidth;
      clearTimeout(tm); tm = setTimeout(fn, 120);
    }).observe(el);
  };
  // facts in the page: <span data-ec="key"> filled from meta (as of, FX date, counts)
  function fillFacts() {
    if (!E.meta) return;
    var m = E.meta, d = new Date(m.as_of_utc), f = new Date(m.fx.date + "T12:00:00Z");
    var date = function (x) { return x.toLocaleDateString(E.vi() ? "vi-VN" : "en-GB", { day: E.vi() ? "2-digit" : "numeric", month: E.vi() ? "2-digit" : "long", year: "numeric", timeZone: "UTC" }); };
    var v = {
      as_of: date(d), fx_date: date(f), n: E.nf(m.hero.n), priced: E.nf(m.counts.listings_priced), shops: E.nf(m.counts.shops_kept),
      terms_kept: E.nf(m.counts.terms_kept), terms_all: E.nf(m.counts.terms_all), countries: E.nf(m.counts.countries),
      version: m.version, panel: E.nf(m.counts.panel), snap: E.nf(m.counts.listings_snapshotted),
      unknown: E.nf(m.counts.country_unknown), min_term: E.nf(m.thresholds.min_term_n), ridge_n: E.nf(m.thresholds.ridge_n),
      dot_n: E.nf(m.thresholds.dot_n), c_total: E.nf(m.thresholds.country_ridge_total), bw: E.nf(m.thresholds.bw_floor, 2),
      trim_lo: E.nf(m.trim[0] * 100), trim_hi: E.nf(m.trim[1] * 100), search_date: date(new Date(m.search.date + "T12:00:00Z")),
      default_c: E.cname(m.default_country), vn_n: E.nf(m.counts.vn_listings_priced), vn_shops: E.nf(m.counts.vn_shops_priced),
      dates: E.nf(m.counts.snapshot_dates.length), attribution: m.attribution,
      left_out: m.currencies_left_out.map(function (c) { return c.currency + " (" + E.nf(c.listings) + ")"; }).join(", "),
      dropped: m.terms_dropped.map(function (t) { return (E.vi() ? t.label_vi : t.term) + " (" + E.nf(t.n) + ")"; }).join(", ")
    };
    doc.querySelectorAll("[data-ec]").forEach(function (el) { var k = el.getAttribute("data-ec"); if (v[k] != null) el.textContent = v[k]; });
  }
  E.fillFacts = fillFacts;
  if (doc.querySelector("[data-ec]")) E.core().catch(E.warn);
})();
