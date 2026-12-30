/* Stock atlas (stocks.html), shared core: data loading, language, number formats, colours, tooltip on the
   site's .at-tip (built with textContent), lazy mount with one retry, failure note, state in the hash
   (#s=HPG,FPT&h=quarter&sv=2d&th=light&gl=lite) written with replaceState, events, pins (up to 4 stocks).
   Data: data/stocks/*.json, written only by vnquant `python -m vnq atlas-export`. Text in SA.add(en, vi). */
(function () {
  "use strict";
  var S = window.SA = window.SA || {};
  S.D = "data/stocks/";
  var doc = document, root = doc.documentElement;
  S.lang = function () { return root.getAttribute("data-lang") === "vi" ? "vi" : "en"; };
  S.vi = function () { return S.lang() === "vi"; };
  S.reduced = function () { return !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches); };
  S.dur = function (ms) { return S.reduced() ? 0 : Math.min(ms == null ? 400 : ms, 1200); };
  S.touch = function () { return !!(window.matchMedia && matchMedia("(pointer: coarse)").matches); };
  S.narrow = function () { return window.innerWidth < 640; };
  S.noHash = !doc.body.classList.contains("stocks-page");
  function warn(e) { if (window.console) console.warn("stock atlas:", e); }
  S.warn = warn;

  // ------------------------------------------------------------------ text
  S.TX = { en: {}, vi: {} };
  S.add = function (en, vi) { for (var k in en) S.TX.en[k] = en[k]; for (var j in vi) S.TX.vi[j] = vi[j]; };
  S.t = function (k, v) {
    var s = S.TX[S.lang()][k];
    if (s == null) s = S.TX.en[k];
    if (s == null) return k;
    if (v) for (var a in v) if (Object.prototype.hasOwnProperty.call(v, a)) s = s.split("{" + a + "}").join(v[a]);
    return s;
  };
  S.add({
    fail: "The data for this figure could not be loaded.", nodata: "No data", month: "Month", quarter: "Quarter", year: "Year",
    hz_month: "next month", hz_quarter: "next quarter", hz_year: "next year", rank: "Rank", of: "of {n}",
    cal: "Estimate (calibrated)", raw: "Estimate (raw)", beat: "Beat the market (rank group, 2020–2022)",
    cap: "Market value", pe: "P/E", pb: "P/B", roe: "ROE", sector: "Sector", bn: "VND {v} bn", tn: "VND {v} tn",
    v_none: "no clear difference yet", v_weak: "weak signal", v_signal: "signal", v_reverse: "reversed",
    trust: "Trust at this horizon: {v}", pin: "Pin", unpin: "Remove {s}", pinned: "Pinned stocks", search: "Find a stock",
    search_ph: "Code or name", full: "Up to 4 stocks can be pinned. Remove one first.", above: "above the market", below: "below the market",
    pp: "{v} points", explo: "exploratory", none_d: "No data"
  }, {
    fail: "Không tải được dữ liệu cho hình này.", nodata: "Không có dữ liệu", month: "Tháng", quarter: "Quý", year: "Năm",
    hz_month: "tháng tới", hz_quarter: "quý tới", hz_year: "năm tới", rank: "Hạng", of: "trên {n}",
    cal: "Ước lượng (đã hiệu chỉnh)", raw: "Ước lượng (thô)", beat: "Vượt thị trường (nhóm hạng, 2020–2022)",
    cap: "Vốn hóa", pe: "P/E", pb: "P/B", roe: "ROE", sector: "Ngành", bn: "{v} tỷ đồng", tn: "{v} nghìn tỷ đồng",
    v_none: "chưa thấy khác biệt rõ", v_weak: "tín hiệu yếu", v_signal: "có tín hiệu", v_reverse: "ngược chiều",
    trust: "Độ tin cậy ở tầm này: {v}", pin: "Ghim", unpin: "Bỏ {s}", pinned: "Mã đã ghim", search: "Tìm mã",
    search_ph: "Mã hoặc tên", full: "Ghim được tối đa 4 mã. Hãy bỏ bớt một mã.", above: "trên thị trường", below: "dưới thị trường",
    pp: "{v} điểm", explo: "thăm dò", none_d: "Không có dữ liệu"
  });

  // ------------------------------------------------------------------ numbers (EN 1,234.5; VI 1.234,5)
  var NF = {};
  S.nf = function (x, dp) {
    if (x == null || isNaN(x)) return "–";
    dp = dp == null ? 0 : dp;
    var k = S.lang() + dp;
    if (!NF[k]) NF[k] = new Intl.NumberFormat(S.vi() ? "vi-VN" : "en-US", { minimumFractionDigits: dp, maximumFractionDigits: dp });
    return NF[k].format(x).replace(/^-/, "−");
  };
  /* v in percent points (1.29 = 1.29%), signed: +1.3% / −0.4% */
  S.sp = function (v, dp) { return v == null || isNaN(v) ? "–" : (v > 0 ? "+" : "") + S.nf(v, dp == null ? 1 : dp) + "%"; };
  /* v a share 0..1 -> 55% */
  S.pct = function (v, dp) { return v == null || isNaN(v) ? "–" : S.nf(v * 100, dp == null ? 0 : dp) + "%"; };
  /* market value in VND bn */
  S.cap = function (bn) {
    if (bn == null) return "–";
    return bn >= 1000 ? S.t("tn", { v: S.nf(bn / 1000, bn >= 100000 ? 0 : 1) }) : S.t("bn", { v: S.nf(bn, 0) });
  };
  var MO_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  /* ISO date -> EN "3 Dec 2026" / VI "03/12/2026"; short: EN "Dec 2026" / VI "12/2026" */
  S.date = function (iso, short) {
    if (!iso) return "–";
    var y = iso.slice(0, 4), m = +iso.slice(5, 7), d = +iso.slice(8, 10);
    if (short) return S.vi() ? (m < 10 ? "0" : "") + m + "/" + y : MO_EN[m - 1] + " " + y;
    return S.vi() ? (d < 10 ? "0" : "") + d + "/" + (m < 10 ? "0" : "") + m + "/" + y : d + " " + MO_EN[m - 1] + " " + y;
  };
  S.qlab = function (q) { return S.vi() ? "Q" + q.slice(5) + "/" + q.slice(0, 4) : q.slice(0, 4) + " Q" + q.slice(5); };
  S.name = function (r) { return S.vi() ? (r.n_vi || r.name_vi || r.s) : (r.n_en || r.name_en || r.n_vi || r.name_vi || r.s); };
  S.secName = function (r) { return S.vi() ? (r.sec_vi || r.sector_vi || "") : (r.sec_en || r.sector_en || ""); };
  S.fold = function (s) { return (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toLowerCase(); };

  // ------------------------------------------------------------------ colours (docs/PLAN_v4.md, kept as they are)
  S.C = { up: "#9a5b2c", down: "#4e6876", none: "#b9b5ac", ink: "#23272b", muted: "#6b6f72", rule: "#e4e1d8", paper: "#faf9f5",
          accent: "#1f5f7a", groups: { trend: "#2a6fc0", liquidity: "#d9632e", flows: "#179a6c", fundamentals: "#5a4ac4" } };
  S.UPS = ["#5a2c12", "#7a401d", "#9a5b2c", "#b77a4c", "#cf9b6f"];      // top five, rank 1 to 5
  S.DNS = ["#1d3445", "#2e4a5c", "#4b6675", "#6b8796", "#93aab6"];      // bottom five, the lowest first
  S.MC = { "fm-0.9": "#23272b", "struct-1.0": "#d9632e" };
  S.txc = function (c) { return c === "#cf9b6f" || c === "#93aab6" ? (window.d3 ? d3.color(c).darker(0.9).formatHex() : c) : c; };
  /* matrix heat: paper to #5a2c12 for positive, to #1d3445 for negative, power 0.8; v and vmax in points */
  S.heat = function (v, vmax) {
    if (v == null || !window.d3) return "#f2efe8";
    var q = Math.pow(Math.min(1, Math.abs(v) / (vmax || 1)), 0.8);
    return v >= 0 ? d3.interpolateRgb("#f4ede4", "#5a2c12")(q) : d3.interpolateRgb("#edf1f3", "#1d3445")(q);
  };
  /* colour of a stock by rank among n: top five and bottom five as PLAN_v4, others grey */
  S.rankCol = function (r, n) {
    if (r == null) return S.C.none;
    if (r <= 5) return S.UPS[r - 1];
    if (r > n - 5) return S.DNS[n - r];
    return S.C.none;
  };
  /* identity colours of the up to four pinned stocks (validated set of the site: housing segments) */
  S.PINC = ["#2a6fc0", "#d9632e", "#179a6c", "#5a4ac4"];
  /* ICB level-2 sectors: colours set in stocks_sect.js (S.SECT), validated with the dataviz palette script */
  S.SECT = S.SECT || {};
  S.secCol = function (code) { var s = S.SECT[String(code)]; return s ? s.c : S.C.none; };

  // ------------------------------------------------------------------ loading
  var cache = {};
  S.load = function (name) {
    if (cache[name]) return cache[name];
    var url = S.D + name + (name.slice(-5) === ".json" ? "" : ".json");
    var get = function () { return fetch(url, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(url + " " + r.status); return r.json(); }); };
    cache[name] = get().catch(function () { return new Promise(function (ok) { setTimeout(ok, 800); }).then(get); })
      .catch(function (e) { delete cache[name]; throw e; });
    return cache[name];
  };
  S.loadAll = function (names) { return Promise.all(names.map(S.load)); };
  S.stock = function (sym) { return S.load("stock/" + sym); };
  S.fail = function (el, err) {
    if (err) console.error("stock atlas:", err);
    if (!el || el.querySelector(".hs-failed")) return;
    var p = doc.createElement("p"); p.className = "hs-failed small"; p.textContent = S.t("fail"); el.appendChild(p);
  };
  /* run fn(el) once el comes near the screen */
  S.lazy = function (el, fn) {
    if (!el) return;
    var go = function () { try { var r = fn(el); if (r && r.catch) r.catch(function (e) { S.fail(el, e); }); } catch (e) { S.fail(el, e); } };
    if (!("IntersectionObserver" in window)) return go();
    var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); go(); } }, { rootMargin: "600px 0px" });
    io.observe(el);
  };

  // ------------------------------------------------------------------ redraw on language and width
  var langFns = [], sizeFns = [], lastW = window.innerWidth, rt;
  S.onLang = function (fn) { langFns.push(fn); };
  S.onResize = function (fn) { sizeFns.push(fn); };
  doc.addEventListener("langchange", function () { langFns.forEach(function (f) { try { f(); } catch (e) { warn(e); } }); });
  window.addEventListener("resize", function () {
    clearTimeout(rt);
    rt = setTimeout(function () {
      if (Math.abs(window.innerWidth - lastW) < 8) return;
      lastW = window.innerWidth;
      sizeFns.forEach(function (f) { try { f(); } catch (e) { warn(e); } });
    }, 160);
  });

  // ------------------------------------------------------------------ tooltip (.at-tip, textContent only)
  var tipEl;
  function tipNode() {
    if (!tipEl) { tipEl = doc.createElement("div"); tipEl.className = "at-tip sa-tip"; tipEl.setAttribute("role", "tooltip"); tipEl.hidden = true; doc.body.appendChild(tipEl); }
    return tipEl;
  }
  /* lines: [[label, value, colour?], ...] or strings; title optional */
  S.tip = {
    show: function (ev, title, lines) {
      var t = tipNode(); t.textContent = "";
      if (title) { var h = doc.createElement("div"); h.className = "sa-tip-h"; h.textContent = title; t.appendChild(h); }
      (lines || []).forEach(function (l) {
        var p = doc.createElement("div"); p.className = "sa-tip-l";
        if (typeof l === "string") p.textContent = l;
        else {
          var a = doc.createElement("span"); a.className = "sa-tip-k"; a.textContent = l[0]; p.appendChild(a);
          var b = doc.createElement("span"); b.className = "sa-tip-v"; b.textContent = l[1]; if (l[2]) b.style.color = l[2]; p.appendChild(b);
        }
        t.appendChild(p);
      });
      t.hidden = false;
      S.tip.move(ev);
    },
    move: function (ev) {
      var t = tipNode(); if (t.hidden) return;
      var x, y;
      if (ev && ev.clientX != null) { x = ev.clientX; y = ev.clientY; }
      else if (ev && ev.target && ev.target.getBoundingClientRect) { var r = ev.target.getBoundingClientRect(); x = r.left + r.width / 2; y = r.top; }
      else return;
      var w = t.offsetWidth, h = t.offsetHeight, W = window.innerWidth;
      var left = Math.max(8, Math.min(W - w - 8, x + 14)), top = y + 16 + h > window.innerHeight ? y - h - 12 : y + 16;
      t.style.left = left + "px"; t.style.top = Math.max(8, top) + "px";
    },
    hide: function () { if (tipEl) tipEl.hidden = true; }
  };
  doc.addEventListener("keydown", function (e) { if (e.key === "Escape") S.tip.hide(); });
  /* the standard stock card lines */
  S.stockLines = function (r, hz, hero) {
    var k = ["month", "quarter", "year"].indexOf(hz || S.st.h);
    var n = (hero && hero.n) || 235, L = [];
    L.push([S.t("sector"), S.secName(r)]);
    if (r.cap != null) L.push([S.t("cap"), S.cap(r.cap)]);
    if (r.r) L.push([S.t("rank"), S.nf(r.r[k]) + " " + S.t("of", { n: S.nf(n) })]);
    if (r.cal) L.push([S.t("cal"), S.sp(r.cal[k]), r.cal[k] >= 0 ? S.C.up : S.C.down]);
    if (r.raw) L.push([S.t("raw"), S.sp(r.raw[k])]);
    if (hero && r.r) { var b = S.beatOf(hero, r.r[k], ["month", "quarter", "year"][k]); if (b != null) L.push([S.t("beat"), S.pct(b)]); }
    if (r.pe != null) L.push([S.t("pe") + " · " + S.t("pb") + " · " + S.t("roe"), S.nf(r.pe, 1) + " · " + S.nf(r.pb, 2) + " · " + S.nf(r.roe, 1) + "%"]);
    if (hero && hero.verdict) L.push(S.t("trust", { v: S.t("v_" + hero.verdict[["month", "quarter", "year"][k]]) }));
    return L;
  };
  /* realised share of the rank group that beat the market (2020–2022): top 5, bottom 5, else the tenth */
  S.beatOf = function (hero, rank, hz) {
    var b = hero.beat && hero.beat[hz]; if (!b || rank == null) return null;
    var n = hero.n;
    if (rank <= 5) return b.top5;
    if (rank > n - 5) return b.bottom5;
    var dec = Math.min(9, Math.floor((n - rank + 1) / n * 10));   // 0 = lowest tenth
    return b.dec[dec];
  };

  // ------------------------------------------------------------------ state and hash
  var HZ = ["month", "quarter", "year"];
  S.HZ = HZ;
  S.st = { s: [], h: "quarter", sv: "3d", th: "dark", gl: "", m: "fm-0.9" };
  var DEF = { h: "quarter", sv: "3d", th: "dark", m: "fm-0.9" };
  function readHash() {
    if (S.noHash) return;
    var q = (location.hash || "").replace(/^#/, "").split("&");
    q.forEach(function (kv) {
      var p = kv.split("="), k = p[0], v; try { v = decodeURIComponent(p[1] || ""); } catch (e) { return; }
      if (k === "s") S.st.s = v.split(",").map(function (x) { return x.trim().toUpperCase(); }).filter(function (x) { return /^[A-Z0-9]{3,4}$/.test(x); }).slice(0, 4);
      else if (k === "h" && HZ.indexOf(v) >= 0) S.st.h = v;
      else if (k === "sv" && (v === "2d" || v === "3d")) S.st.sv = v;
      else if (k === "th" && (v === "light" || v === "dark")) S.st.th = v;
      else if (k === "gl" && /^(full|lite|flat)$/.test(v)) S.st.gl = v;
      else if (k === "m" && (v === "fm-0.9" || v === "struct-1.0")) S.st.m = v;
    });
  }
  function writeHash() {
    if (S.noHash) return;
    var a = [];
    if (S.st.s.length) a.push("s=" + S.st.s.join(","));
    ["h", "sv", "th", "m"].forEach(function (k) { if (S.st[k] !== DEF[k]) a.push(k + "=" + S.st[k]); });
    if (S.st.gl) a.push("gl=" + S.st.gl);
    var h = a.length ? "#" + a.join("&") : "";
    try { history.replaceState(null, "", location.pathname + location.search + h); } catch (e) { warn(e); }
  }
  readHash();
  var fns = { s: [], h: [], sv: [], th: [], m: [], focus: [] };
  S.on = function (what, f) { (fns[what] = fns[what] || []).push(f); };
  S.emit = function (what, v) { (fns[what] || []).forEach(function (f) { try { f(v); } catch (e) { warn(e); } }); };
  S.set = function (k, v) {
    if (S.st[k] === v) return;
    S.st[k] = v; writeHash(); S.emit(k, v);
  };
  S.MAXP = 4;
  /* pin a stock (adds it; returns false when four are pinned already) */
  S.pin = function (sym) {
    sym = String(sym).toUpperCase();
    if (S.st.s.indexOf(sym) >= 0) { S.emit("focus", sym); return true; }
    if (S.st.s.length >= S.MAXP) { S.emit("full", sym); return false; }
    S.st.s = S.st.s.concat([sym]); writeHash(); S.emit("s", S.st.s); S.emit("focus", sym); return true;
  };
  S.unpin = function (sym) { if (S.cur === sym) S.cur = null; S.st.s = S.st.s.filter(function (x) { return x !== sym; }); writeHash(); S.emit("s", S.st.s); };
  S.pinCol = function (sym) { var i = S.st.s.indexOf(sym); return i < 0 ? null : S.PINC[i]; };
  /* the stock the single-stock figures show: the last pinned, else the default */
  S.active = function (def) { return S.st.s.indexOf(S.cur) >= 0 ? S.cur : (S.st.s.length ? S.st.s[S.st.s.length - 1] : def); };
  S.on("focus", function (sym) { S.cur = sym; });

  // ------------------------------------------------------------------ facts line and version from meta.json
  function fillFacts() {
    S.load("meta").then(function (m) {
      doc.querySelectorAll("[data-meta]").forEach(function (e) {
        var k = e.getAttribute("data-meta"), v = m[k];
        if (k === "data_date") v = S.date(m.data_date);
        if (k === "n_stocks") v = S.nf(m.n_stocks);
        if (k === "n_trials") v = S.nf(m.n_trials);
        if (k === "valid") v = S.date(m.valid[0]) + " – " + S.date(m.valid[1]);
        if (k === "holdout") v = m.holdout.to ? S.date(m.holdout.from) + " – " + S.date(m.holdout.to) : S.date(m.holdout.from);
        else if (k === "opened") v = m.holdout.opened_at ? S.date(m.holdout.opened_at.slice(0, 10)) : "–";
        if (k === "live_model") v = m.live ? m.live.model : "fm-0.9";
        if (k === "live_from") v = m.live ? S.date(m.live.from) : "–";
        if (k === "calib_months") v = m.live ? S.nf(m.live.calib_months) : "–";
        if (k === "dsr") { var d = (m.dsr || []).filter(function (r) { return r.horizon === "month"; }).sort(function (a, b) { return b.n_trials - a.n_trials; })[0]; v = d ? S.nf(d.dsr, 2) : null; }
        e.textContent = v == null ? "–" : v;
      });
      var L = S.vi() ? "vi" : "en";
      doc.querySelectorAll('[data-about="sources"]').forEach(function (u) {
        u.textContent = "";
        (m.sources || []).forEach(function (r) {
          var li = doc.createElement("li"); li.textContent = r[L] + (r.licence ? " (" + r.licence + ")" : "") + " ";
          if (r.url) { var a = doc.createElement("a"); a.href = r.url; a.textContent = r.url.replace(/^https?:\/\//, "").split("/")[0]; li.appendChild(a); }
          u.appendChild(li);
        });
      });
      doc.querySelectorAll('[data-about="changelog"]').forEach(function (u) {
        u.textContent = "";
        (m.changelog || []).forEach(function (r) { var li = doc.createElement("li"); li.textContent = r.version + " (" + S.date(r.date) + "): " + r[L]; u.appendChild(li); });
      });
      if (m.repo) doc.querySelectorAll('[data-about="repo"]').forEach(function (a) { a.href = m.repo; a.textContent = m.repo.replace(/^https?:\/\//, ""); });
    }).catch(warn);
  }
  doc.addEventListener("DOMContentLoaded", fillFacts);
  doc.addEventListener("langchange", fillFacts);
})();
