/* E-commerce atlas, chapter "Tiki and Lazada": page glue (chapter nav, tabs, facts, the shared search-term select) and the
   small figure registry used by ecom_vn_seller.js, ecom_vn_seller2.js and ecom_vn_research.js.
   A figure is registered with VN.reg(id, fn, {kw}) and drawn into <figure data-vn-fig=id> .ec-plot with
   fn(host, fig, X) where X = {M: meta, S: seller, R: research, L: lanes, kw: search term, W: width}.
   Figures are drawn when the data are in, again on language, width, tab change, and (kw figures) on a new search term.
   Figures inside a hidden tab panel wait until the tab is shown. Tooltips go through EC.card (textContent only). */
(function () {
  "use strict";
  var E = window.EC, V = window.VN, doc = document;
  if (!E || !V) return;
  var figs = [], X = null, kw = null, sel = null, drawn = false;
  V.reg = function (id, fn, o) { figs.push({ id: id, fn: fn, kw: !!(o && o.kw) }); if (drawn) draw(figs[figs.length - 1]); };
  V.W = function (host) { return Math.max(280, Math.floor(host.getBoundingClientRect().width || host.clientWidth || 320)); };
  V.svg = function (host, w, h, label) {
    var s = V.sv("svg", { "class": "vn-svg", width: w, height: h, viewBox: "0 0 " + w + " " + h, role: "img" });
    if (label) s.setAttribute("aria-label", label);
    host.appendChild(s); return s;
  };
  V.note = function (fig, txt) { var p = fig.querySelector("figcaption .vn-note"); if (p) p.textContent = txt || ""; };
  // card on hover, focus and tap; fn(ev) -> [title, rows, colour] or null
  V.tip = function (node, fn) {
    function show(ev) {
      var t = fn(ev); if (!t) return;
      var x = ev.clientX, y = ev.clientY;
      if (x == null || (x === 0 && y === 0)) { var r = node.getBoundingClientRect(); x = r.left + r.width / 2; y = r.top; }
      E.card(x, y, t[0], t[1], t[2]);
    }
    node.addEventListener("pointermove", function (e) { if (e.pointerType !== "touch") show(e); });
    node.addEventListener("click", show); node.addEventListener("focus", show);
    node.addEventListener("pointerleave", function () { E.hideCard(); }); node.addEventListener("blur", function () { E.hideCard(); });
  };
  V.txt = function (g, x, y, s, anchor, cls) { var t = V.sv("text", { x: x, y: y, "text-anchor": anchor || "start" }, s); if (cls) t.setAttribute("class", cls); g.appendChild(t); return t; };
  V.line = function (g, x1, y1, x2, y2, stroke, wd, dash) {
    var l = V.sv("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: stroke, "stroke-width": wd || 1 }); if (dash) l.setAttribute("stroke-dasharray", dash); g.appendChild(l); return l;
  };
  // wrap a label into at most two lines of about n characters (second line ends with an ellipsis when cut)
  V.wrap = function (s, n) {
    if (s.length <= n) return [s];
    var w = s.split(" "), a = "", i;
    for (i = 0; i < w.length; i++) { if ((a + " " + w[i]).trim().length > n && a) break; a = (a + " " + w[i]).trim(); }
    var b = w.slice(i).join(" "); if (b.length > n) b = b.slice(0, n - 1) + "…";
    return b ? [a, b] : [a];
  };
  V.kw = function () { return kw; };
  V.defaultKw = function (L) {
    var k = E.kw(); if (k != null) return k;
    var ok = function (s) { return L.lanes.lazada[s].status === "full" && L.lanes.tiki[s].status === "full"; };
    if (ok(12)) return 12;
    for (var s = 0; s < 33; s++) if (ok(s)) return s;
    return 0;
  };

  function draw(f) {
    var fig = doc.querySelector('[data-vn-fig="' + f.id + '"]'); if (!fig || !X) return;
    var host = fig.querySelector(".ec-plot"); if (!host || !host.getClientRects().length) return;
    host.textContent = ""; fig.classList.remove("ec-failed");
    try { X.W = V.W(host); X.kw = kw; f.fn(host, fig, X); } catch (e) { E.warn(e); V.fail(fig); }
  }
  function drawAll(onlyKw) { drawn = true; figs.forEach(function (f) { if (!onlyKw || f.kw) draw(f); }); }

  E.navAll("vn");
  E.tabs(doc.getElementById("ec-tabs"));
  window.addEventListener("ec-tab", function () { drawAll(false); });
  if (E.hget("tab") == null && location.hash === "#ec-primer") { var pf = doc.getElementById("ec-primer-fold"); if (pf) pf.open = true; }

  Promise.all([V.meta(), V.load("seller.json"), V.load("research.json"), V.load("lanes.json")]).then(function (r) {
    X = { M: r[0], S: r[1], R: r[2], L: r[3] };
    var all = Object.assign({}, r[0], { v1: r[1].v1 });
    E.facts(all);
    E.onLang(function () { E.facts(all); });
    kw = V.defaultKw(X.L);
    var host = doc.querySelector(".ec-tsel");
    if (host) {
      var lab = V.el("label", "ec-tsel-l"), sp = V.el("span", null, E.t("p_term")); lab.appendChild(sp);
      var slots = X.M.slots.map(function (s) { return { slot: s.slot, label_en: s.label_en, label_vi: s.label_vi }; });
      sel = E.slotSelect(lab, slots, kw, function (v) { kw = v; drawAll(true); });
      host.appendChild(lab);
      E.onLang(function () { sp.textContent = E.t("p_term"); });
      E.onHash(function () { var k = E.kw(); if (k != null && k !== kw) { kw = k; sel.set(k); drawAll(true); } });
    }
    drawAll(false);
    E.onLang(function () { drawAll(false); });
    E.onWidth(function () { drawAll(false); });
  }).catch(function (e) {
    E.warn(e);
    doc.querySelectorAll("[data-vn-fig]").forEach(function (f) { V.fail(f); });
  });
  E.add({ p_term: "Search term" }, { p_term: "Từ khóa" });
})();
