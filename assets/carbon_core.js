/* Carbon atlas (carbon.html), shared core: data loading, language, number formats, colours (one code for the
   whole atlas: ETS teal, tax earth brown, both plum, no price paper grey; darker = higher price, log classes),
   tooltip (the site's .at-tip), lazy mount, failure, facts in the text ([data-f]), country state in the hash (#c=VNM).
   Data: data/carbon/*.json, written by the project's scripts/web/build_web_data.py. */
(function () {
  "use strict";
  var C = window.CP = window.CP || {};
  C.D = "data/carbon/";
  var doc = document, root = doc.documentElement;
  C.lang = function () { return root.getAttribute("data-lang") === "vi" ? "vi" : "en"; };
  C.vi = function () { return C.lang() === "vi"; };
  C.reduced = function () { return !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches); };
  C.dur = function (ms) { return C.reduced() ? 0 : Math.min(ms || 400, 600); };
  var langFns = [];
  C.onLang = function (fn) { langFns.push(fn); };
  doc.addEventListener("langchange", function () { langFns.forEach(function (f) { try { f(); } catch (e) { warn(e); } }); fillFacts(); });
  function warn(e) { if (window.console) console.warn("carbon atlas:", e); }
  C.warn = warn;

  // ------------------------------------------------------------------ text
  C.TX = { en: {}, vi: {} };
  C.add = function (en, vi) { for (var k in en) C.TX.en[k] = en[k]; for (var j in vi) C.TX.vi[j] = vi[j]; };
  C.t = function (k, v) {
    var s = C.TX[C.lang()][k];
    if (s == null) s = C.TX.en[k];
    if (s == null) return k;
    if (v) for (var a in v) if (v.hasOwnProperty(a)) s = s.split("{" + a + "}").join(v[a]);
    return s;
  };
  C.add({
    tax: "Carbon tax", ets: "Emissions trading (ETS)", both: "Tax and ETS", none: "No carbon price", und: "Undefined", same: "tax and trading in the same year",
    I: "in force", A: "abolished", D: "under development", C: "under consideration",
    usd: "US$ {v} a tonne", usd21: "US$ {v} a tonne (2021 dollars)", nodata: "No data for this year",
    fail: "The data for this figure could not be loaded.", src: "Source:", gghg: "{v}% of global greenhouse gases",
    juris: "{v}% of the jurisdiction's emissions", year: "Year", play: "Play", pause: "Pause", t_hint: "Tap or hover for details."
  }, {
    tax: "Thuế carbon", ets: "Thị trường carbon (ETS)", both: "Cả thuế và ETS", none: "Chưa có giá carbon", und: "Chưa xác định", same: "thuế và thị trường carbon cùng năm",
    I: "đang áp dụng", A: "đã bãi bỏ", D: "đang xây dựng", C: "đang cân nhắc",
    usd: "{v} US$ mỗi tấn", usd21: "{v} US$ mỗi tấn (giá USD năm 2021)", nodata: "Không có dữ liệu cho năm này",
    fail: "Không tải được dữ liệu cho hình này.", src: "Nguồn:", gghg: "{v}% khí nhà kính toàn cầu",
    juris: "{v}% phát thải của vùng tài phán", year: "Năm", play: "Chạy", pause: "Dừng", t_hint: "Chạm hoặc rê chuột để xem chi tiết."
  });

  // ------------------------------------------------------------------ numbers (EN 1,234.5; VI 1.234,5)
  var NF = {};
  C.nf = function (x, dp) {
    if (x == null || isNaN(x)) return "–";
    dp = dp == null ? 0 : dp;
    var k = C.lang() + dp;
    if (!NF[k]) NF[k] = new Intl.NumberFormat(C.vi() ? "vi-VN" : "en-US", { minimumFractionDigits: dp, maximumFractionDigits: dp });
    return NF[k].format(x).replace(/−/, "-").replace(/^-/, "−");
  };
  C.price = function (v) { return v == null ? "–" : C.nf(v, v < 10 ? 1 : 0); };
  C.pct = function (v, dp) { return C.nf(v, dp == null ? 1 : dp) + "%"; };
  C.spct = function (v, dp) { return (v > 0 ? "+" : "") + C.nf(v, dp == null ? 1 : dp) + "%"; };
  C.slog = function (v) { return (v > 0 ? "+" : "") + C.nf(v, 1); };   // log change x 100, signed

  // ------------------------------------------------------------------ colours
  C.INK = "#23272b"; C.MUTED = "#6b6f72"; C.RULE = "#e4e1d8"; C.PAPER = "#faf9f5"; C.NONE = "#ebe8df";
  C.RAMP = {
    ets: ["#c9dbe2", "#9dbfcc", "#6f9db0", "#467f97", "#1f5f7a", "#143e51"],
    tax: ["#e6d6b3", "#d3bb8f", "#c49a62", "#ad7a45", "#8f5a32", "#6b3c26"],
    both: ["#e2d2dc", "#c8a8bd", "#a8809b", "#8c6283", "#7a4f6e", "#56334d"]
  };
  C.KEY = { ets: "#1f5f7a", tax: "#ad7a45", both: "#7a4f6e" };    // one colour per type for lines and dots
  C.BREAKS = [5, 15, 30, 60, 100];                                    // US$ 2021 a tonne, class edges
  C.cls = function (p) { var i = 0; while (i < C.BREAKS.length && p >= C.BREAKS[i]) i++; return i; };
  C.fill = function (type, p) { return p == null || p <= 0 ? C.NONE : C.RAMP[type][C.cls(p)]; };

  // ------------------------------------------------------------------ data
  var cache = {};
  C.load = function (name) {
    if (!cache[name]) {
      cache[name] = fetch(C.D + name + ".json").then(function (r) {
        if (!r.ok) throw new Error(name + ".json " + r.status);
        return r.json();
      });
      cache[name].catch(function () { delete cache[name]; });
    }
    return cache[name];
  };
  C.meta = null;
  C.ready = C.load("meta").then(function (m) { C.meta = m; fillFacts(); return m; });
  C.name = function (iso) {   // country name in the page language (Natural Earth names)
    var n = C.meta && C.meta.names[iso];
    return n ? n[C.vi() ? 1 : 0] : iso;
  };
  C.jname = function (ins) {  // jurisdiction label of an instrument
    if (C.vi() && ins.jv) return ins.jv;
    if (ins.iso && ins.iso.length === 3 && C.meta && C.meta.names[ins.iso]) return C.name(ins.iso);
    return ins.j;
  };
  C.iname = function (ins) {  // instrument name: the World Bank name; in Vietnamese "<type> <jurisdiction>"
    if (!C.vi()) return ins.n;
    var t = { tax: "Thuế carbon", ets: "ETS" }[ins.t] || "Công cụ";
    if (ins.id === "ETS_EU") return "EU ETS";
    return t + " " + C.jname(ins);
  };

  // ------------------------------------------------------------------ facts in the static text: <span data-f="cov_last" data-fmt="pct1">
  function getPath(o, p) { return p.split(".").reduce(function (a, k) { return a == null ? a : a[k]; }, o); }
  function fmtFact(v, f) {
    if (v == null) return "–";
    switch (f) {
      case "pct0": return C.pct(v, 0);
      case "pct1": return C.pct(v, 1);
      case "spct1": return C.spct(v, 1);
      case "usd0": return C.nf(v, 0);
      case "usd1": return C.nf(v, 1);
      case "dp2": return C.nf(v, 2);
      case "date": { var d = String(v).split("-"); return C.vi() ? +d[2] + "/" + +d[1] + "/" + d[0] : C.month(+d[1]) + " " + d[0]; }
      default: return typeof v === "number" ? C.nf(v, 0) : String(v);
    }
  }
  C.month = function (m) { return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1]; };
  function fillFacts() {
    if (!C.meta) return;
    doc.querySelectorAll("[data-f]").forEach(function (e) {
      e.textContent = fmtFact(getPath(C.meta.facts, e.getAttribute("data-f")), e.getAttribute("data-fmt"));
    });
    doc.querySelectorAll("[data-meta]").forEach(function (e) {
      var k = e.getAttribute("data-meta");
      if (k === "version") e.textContent = C.meta.version;
      if (k === "built") e.textContent = fmtFact(C.meta.built, "date");
    });
    var ul = doc.querySelector("ul.cp-chlog");
    if (ul) {
      ul.textContent = "";
      C.meta.changelog.forEach(function (c) {
        var d = c.date.split("-");
        ul.appendChild(C.el("li", null, (C.vi() ? "Phiên bản " : "Version ") + c.version + " · " +
          (C.vi() ? +d[2] + "/" + +d[1] + "/" + d[0] : +d[2] + " " + C.month(+d[1]) + " " + d[0]) + ": " + (C.vi() ? c.vi : c.en)));
      });
    }
  }
  C.fillFacts = fillFacts;

  // ------------------------------------------------------------------ helpers
  C.el = function (tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  C.fail = function (fig, err) { warn(err); if (fig) fig.classList.add("cp-failed"); };
  C.lazy = function (e, fn) {
    if (!("IntersectionObserver" in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); fn(); }
    }, { rootMargin: "500px" });
    io.observe(e);
  };
  // mount(figureId, [json names], draw(fig, data...)): lazy, redraw on resize (width change) and language change
  C.mount = function (id, files, draw) {
    var fig = doc.querySelector('figure[data-cp="' + id + '"]');
    if (!fig) return;
    C.lazy(fig, function () {
      Promise.all([C.ready].concat(files.map(C.load))).then(function (ds) {
        var args = [fig].concat(ds.slice(1)), w = 0, api = null;
        function go(force) {
          var nw = fig.clientWidth;
          if (!force && nw === w) return;
          w = nw;
          try { api = draw.apply(null, args) || api; } catch (e) { C.fail(fig, e); }
        }
        go(true);
        var to;
        window.addEventListener("resize", function () { clearTimeout(to); to = setTimeout(function () { go(false); }, 150); });
        C.onLang(function () { go(true); });
      }).catch(function (e) { C.fail(fig, e); });
    });
  };
  C.plot = function (fig) { var p = fig.querySelector(".cp-plot"); p.textContent = ""; return p; };
  C.take = function (fig, html) { var p = fig.closest("section").querySelector(".cp-take"); if (p) p.textContent = html; };
  C.svg = function (parent, w, h, label) {
    return d3.select(parent).append("svg").attr("viewBox", "0 0 " + w + " " + h).attr("width", w).attr("height", h)
      .attr("role", "img").attr("aria-label", label || "").attr("class", "cp-svg");
  };
  C.narrow = function (w) { return w < 600; };

  // ------------------------------------------------------------------ tooltip
  var tip = C.el("div", "at-tip");
  tip.setAttribute("role", "tooltip");
  tip.hidden = true;
  doc.body.appendChild(tip);
  C.tip = {
    show: function (ev, node) {
      tip.textContent = "";
      tip.appendChild(node);
      tip.hidden = false;
      var x = ev.clientX, y = ev.clientY;
      if (x == null && ev.target && ev.target.getBoundingClientRect) { var b = ev.target.getBoundingClientRect(); x = b.left + b.width / 2; y = b.top; }
      var w = tip.offsetWidth, h = tip.offsetHeight, vw = root.clientWidth;
      var left = x + 14 + w > vw - 8 ? x - 14 - w : x + 14, top = y - h - 12 < 8 ? y + 16 : y - h - 12;
      tip.style.left = Math.max(8, left) + "px";
      tip.style.top = top + "px";
    },
    hide: function () { tip.hidden = true; }
  };
  window.addEventListener("scroll", C.tip.hide, { passive: true });
  // card({h, sw, rows: [[label, value]], m: [lines], spark: {years, vals, color}})
  C.card = function (o) {
    var f = doc.createDocumentFragment();
    if (o.h != null) {
      var h = C.el("div", "at-tip-h");
      if (o.sw) { var sw = C.el("span", "at-key at-key-box"); sw.style.background = o.sw; h.appendChild(sw); }
      h.appendChild(C.el("strong", null, o.h));
      f.appendChild(h);
    }
    (o.rows || []).forEach(function (r) {
      var d = C.el("div", "at-tip-r");
      if (r[0]) d.appendChild(doc.createTextNode(r[0] + " "));
      d.appendChild(C.el("strong", null, r[1]));
      f.appendChild(d);
    });
    if (o.spark) f.appendChild(C.spark(o.spark));
    (o.m || []).forEach(function (t) { f.appendChild(C.el("div", "at-tip-m", t)); });
    return f;
  };
  // small price line for tooltips: {years, series: [{vals, color}], y0, y1}
  C.spark = function (s) {
    var W = 200, H = 46, ns = "http://www.w3.org/2000/svg";
    var svg = doc.createElementNS(ns, "svg");
    svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("class", "cp-spark");
    var all = [];
    s.series.forEach(function (q) { q.vals.forEach(function (v) { if (v != null) all.push(v); }); });
    if (!all.length) return svg;
    var mx = Math.max.apply(null, all) || 1, n = s.years.length;
    var x = function (i) { return 2 + (W - 4) * i / (n - 1); }, y = function (v) { return H - 12 - (H - 16) * v / mx; };
    s.series.forEach(function (q) {
      var d = "", pen = false;
      q.vals.forEach(function (v, i) { if (v == null) { pen = false; return; } d += (pen ? "L" : "M") + x(i).toFixed(1) + "," + y(v).toFixed(1); pen = true; });
      var p = doc.createElementNS(ns, "path");
      p.setAttribute("d", d); p.setAttribute("fill", "none"); p.setAttribute("stroke", q.color); p.setAttribute("stroke-width", "1.5");
      if (q.dash) p.setAttribute("stroke-dasharray", "3 2");
      svg.appendChild(p);
    });
    [[0, s.years[0]], [n - 1, s.years[n - 1]]].forEach(function (a, k) {
      var t = doc.createElementNS(ns, "text");
      t.setAttribute("x", k ? W - 2 : 2); t.setAttribute("y", H - 1); t.setAttribute("text-anchor", k ? "end" : "start");
      t.setAttribute("class", "cp-spark-t"); t.textContent = a[1]; svg.appendChild(t);
    });
    var t2 = doc.createElementNS(ns, "text");
    t2.setAttribute("x", W - 2); t2.setAttribute("y", 9); t2.setAttribute("text-anchor", "end"); t2.setAttribute("class", "cp-spark-t");
    t2.textContent = C.nf(mx, mx < 10 ? 1 : 0); svg.appendChild(t2);
    return svg;
  };
  // pointer helpers: hover with mouse, tap on touch shows the same card
  C.hover = function (sel, card) {
    sel.on("pointerenter pointermove", function (ev, d) { C.tip.show(ev, card(d)); })
      .on("pointerleave", C.tip.hide)
      .on("focus", function (ev, d) { C.tip.show(ev, card(d)); })
      .on("blur", C.tip.hide);
  };

  // ------------------------------------------------------------------ legend for the type x price code
  C.legend = function (parent, opts) {
    opts = opts || {};
    var box = C.el("div", "cp-legend");
    ["tax", "ets", "both"].forEach(function (t) {
      if (opts.types && opts.types.indexOf(t) < 0) return;
      var row = C.el("span", "cp-lg-row");
      row.appendChild(C.el("span", "cp-lg-name", C.t(t)));
      C.RAMP[t].forEach(function (c) { var s = C.el("span", "cp-lg-sw"); s.style.background = c; row.appendChild(s); });
      box.appendChild(row);
    });
    var sc = C.el("span", "cp-lg-row cp-lg-scale");
    sc.appendChild(C.el("span", "cp-lg-name", C.vi() ? "US$/t (2021):" : "US$/t (2021):"));
    sc.appendChild(C.el("span", "cp-lg-ticks", "<5 · 5 · 15 · 30 · 60 · 100+"));
    box.appendChild(sc);
    if (opts.none !== false) {
      var nr = C.el("span", "cp-lg-row");
      var s = C.el("span", "cp-lg-sw"); s.style.background = C.NONE; nr.appendChild(s);
      nr.appendChild(C.el("span", "cp-lg-name", C.t("none")));
      box.appendChild(nr);
    }
    if (opts.planned) {
      var pr = C.el("span", "cp-lg-row");
      pr.appendChild(C.el("span", "cp-lg-sw cp-lg-hatch"));
      pr.appendChild(C.el("span", "cp-lg-name", C.vi() ? "Đang xây dựng hoặc cân nhắc (2026)" : "Under development or consideration (2026)"));
      box.appendChild(pr);
    }
    parent.appendChild(box);
    return box;
  };

  // ------------------------------------------------------------------ state: country of the tool, in the hash (#c=VNM)
  C.st = { c: "VNM" };
  (function () {
    var m = /(?:^#|&)c=([A-Z]{3})/.exec(location.hash);
    if (m) C.st.c = m[1];
  })();
  var stFns = [];
  C.onState = function (f) { stFns.push(f); };
  C.setCountry = function (iso, scroll) {
    if (!iso || iso === C.st.c) { if (scroll) scrollTool(); return; }
    C.st.c = iso;
    if (window.history && history.replaceState) history.replaceState(null, "", location.pathname + location.search + (iso === "VNM" ? "" : "#c=" + iso));
    stFns.forEach(function (f) { try { f(iso); } catch (e) { warn(e); } });
    if (scroll) scrollTool();
  };
  // a hash typed or pasted by the reader, or the back button, moves the tool too
  window.addEventListener("hashchange", function () {
    var m = /(?:^#|&)c=([A-Z]{3})/.exec(location.hash);
    C.setCountry(m ? m[1] : "VNM", false);
  });
  function scrollTool() {
    var s = doc.getElementById("cp-country");
    if (s) s.scrollIntoView({ behavior: C.reduced() ? "auto" : "smooth", block: "start" });
  }
})();
