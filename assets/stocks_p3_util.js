/* Stock atlas, shared helpers of Parts III and IV (SA.Q): text, small DOM and SVG builders, list rows, stock search, tier-1 gate sentence. */
(function () {
  "use strict";
  var SA = window.SA, d3 = window.d3;
  if (!SA || !d3) return;
  var doc = document, NS = "http://www.w3.org/2000/svg", C = SA.C;
  var P = SA.Q = SA.Q || {};

  // ------------------------------------------------------------------ text shared by Parts III and IV
  SA.add({
    pp_explo: "Exploratory", pp_none: "no clear difference yet", pp_pin: "Pin this stock", pp_pinned: "Pinned",
    pp_gate0: "Exploratory. The input–output block did not pass its pre-registered gate: the direction hit rate is {hit}, {need} needed. The rank correlation ({rho}) and the share of positive sectors ({pos} of {ns}) reached their marks, but all three must.",
    pp_gate1: "Exploratory. The input–output block passed its pre-registered gate; every result stays labelled exploratory.",
    pp_pts: "points", pp_all: "Show all {n}", pp_less: "Show fewer", pp_n_of: "{a} of {b}", pp_na: "n/a",
    pp_mm: "Model", pp_lo: "low end", pp_hi: "high end",
    pp_hzv: "{m}, {h}: {v}"
  }, {
    pp_explo: "Thăm dò", pp_none: "chưa thấy khác biệt rõ", pp_pin: "Ghim mã này", pp_pinned: "Đã ghim",
    pp_gate0: "Thăm dò. Khối đầu vào–đầu ra chưa qua cổng đã đăng ký trước: tỷ lệ đúng chiều là {hit}, cần từ {need}. Tương quan hạng ({rho}) và tỷ lệ ngành dương ({pos} trên {ns}) đã đạt mức yêu cầu, nhưng phải đạt cả ba điều kiện.",
    pp_gate1: "Thăm dò. Khối đầu vào–đầu ra đã qua cổng đăng ký trước; mọi kết quả vẫn ghi là thăm dò.",
    pp_pts: "điểm", pp_all: "Xem hết {n} mã", pp_less: "Thu gọn", pp_n_of: "{a} trên {b}", pp_na: "chưa có",
    pp_mm: "Mô hình", pp_lo: "đầu thấp", pp_hi: "đầu cao",
    pp_hzv: "{m}, {h}: {v}"
  });

  // ------------------------------------------------------------------ helpers
  P.GATE_HIT = 0.55;   // pre-registered minimum direction hit rate of tier 1 (PREREG_v5, section 4)
  P.el = function (tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  P.sv = function (tag, at, txt) {
    var e = doc.createElementNS(NS, tag);
    if (at) for (var k in at) if (at[k] != null) e.setAttribute(k, at[k]);
    if (txt != null) e.textContent = txt;
    return e;
  };
  P.clear = function (e) { while (e.firstChild) e.removeChild(e.firstChild); return e; };
  P.hzName = function (h) { return SA.t("hz_" + (h || SA.st.h)); };
  P.hzIdx = function () { return SA.HZ.indexOf(SA.st.h); };
  P.svg = function (w, h, label) {
    var s = P.sv("svg", { viewBox: "0 0 " + w + " " + h, class: "sa-svg", role: "img", "aria-label": label || "" });
    s.style.height = "auto"; return s;
  };
  P.width = function (box) { return Math.max(260, Math.floor(box.clientWidth || (box.parentNode && box.parentNode.clientWidth) || 320)); };
  P.sg = function (v, dp) { return v == null || isNaN(v) ? "–" : (v > 0 ? "+" : "") + SA.nf(v, dp == null ? 2 : dp); };
  P.qi = function (q) { return +q.slice(0, 4) * 4 + (+q.slice(5) - 1); };
  P.di = function (iso) { return new Date(iso + "T00:00:00Z").getTime(); };
  /* sector colour; for thin lines fall back to a visible grey when the colour table is empty */
  P.scol = function (code) { return SA.secCol(code) || C.none; };
  P.lcol = function (code) { var c = P.scol(code); return c === C.none ? C.muted : c; };
  P.sname = function (code, hero) {
    var s = SA.SECT && SA.SECT[String(code)]; if (s) return SA.vi() ? s.vi : s.en;
    var r = hero && hero.stocks.filter(function (x) { return x.sec === code; })[0]; return r ? SA.secName(r) : String(code);
  };
  P.tip = function (n, title, lines) {
    n.setAttribute("tabindex", "0");
    var f = typeof lines === "function" ? lines : function () { return lines; };
    n.addEventListener("mouseenter", function (e) { SA.tip.show(e, title, f()); });
    n.addEventListener("mousemove", function (e) { SA.tip.move(e); });
    n.addEventListener("mouseleave", function () { SA.tip.hide(); });
    n.addEventListener("focus", function (e) { SA.tip.show(e, title, f()); });
    n.addEventListener("blur", function () { SA.tip.hide(); });
  };
  P.btn = function (label, on, fn, cls) {
    var b = P.el("button", cls || "hs-btn", label); b.type = "button"; b.setAttribute("aria-pressed", on ? "true" : "false");
    b.addEventListener("click", fn); return b;
  };
  P.panel = function (grid, cls, h, sub) {
    var p = P.el("div", "sa-pn " + (cls || ""));
    if (h) p.appendChild(P.el("h3", "sa-ph", h));
    if (sub) p.appendChild(P.el("p", "sa-psub", sub));
    grid.appendChild(p); return p;
  };
  P.note = function (p, t) { p.appendChild(P.el("p", "sa-note", t || SA.t("nodata"))); };
  P.tag = function (txt) { return P.el("span", "sa-tag", txt || SA.t("pp_explo")); };
  P.axisText = function (svg, x, y, txt, anchor, col) {
    svg.appendChild(P.sv("text", { x: x, y: y, "text-anchor": anchor || "middle", fill: col || C.muted, "font-size": 11 }, txt));
  };
  /* tier-1 gate sentence, from tier1.json */
  P.gateText = function (t1) {
    var g = t1.gate;
    if (g.pass) return SA.t("pp_gate1");
    return SA.t("pp_gate0", { hit: SA.pct(g.hit_dgm.mean), need: SA.pct(P.GATE_HIT), rho: SA.nf(g.rho_dgm.mean, 2), pos: SA.nf(g.n_sectors_pos), ns: SA.nf(g.n_sectors) });
  };
  P.gateNote = function (t1) {
    var p = P.el("p", "sa-gate"); p.appendChild(P.tag()); p.appendChild(doc.createTextNode(" " + P.gateText(t1))); return p;
  };
  /* one list row: lead, name, bar from the centre, value; used for sector and stock lists */
  P.row = function (o) {
    var r = P.el(o.on ? "button" : "div", "sa-row" + (o.sel ? " is-sel" : ""));
    if (o.on) { r.type = "button"; r.addEventListener("click", o.on); r.setAttribute("aria-pressed", o.sel ? "true" : "false"); }
    if (o.edge) r.style.borderLeftColor = o.edge;
    var lead = P.el("span", "sa-r-lead"); if (o.dot) { var d = P.el("span", "sa-dot"); d.style.background = o.dot; lead.appendChild(d); } else lead.textContent = o.lead || "";
    r.appendChild(lead);
    var nm = P.el("span", "sa-r-name"); var a = P.el("span", "sa-r-a", o.name); nm.appendChild(a);
    if (o.sub) nm.appendChild(P.el("span", "sa-r-b", " " + o.sub));
    r.appendChild(nm);
    var tr = P.el("span", "sa-r-bar"); tr.appendChild(P.el("span", "sa-r-zero"));
    if (o.v != null && o.vmax) {
      var q = Math.min(1, Math.abs(o.v) / o.vmax) * 50, f = P.el("span", "sa-r-fill");
      f.style.left = (o.v < 0 ? 50 - q : 50) + "%"; f.style.width = q + "%"; f.style.background = o.col || C.none; tr.appendChild(f);
    }
    if (o.tick != null && o.vmax) {
      var tk = P.el("span", "sa-r-tick"), tq = Math.max(-1, Math.min(1, o.tick / o.vmax)) * 50; tk.style.left = (50 + tq) + "%"; tr.appendChild(tk);
    }
    r.appendChild(tr);
    r.appendChild(P.el("span", "sa-r-val", o.txt || ""));
    if (o.tipT) P.tip(r, o.tipT, o.tipL || []);
    return r;
  };
  /* stock search: input with a short list of matches (accent-insensitive); pick(sym) on choice */
  P.search = function (hero, pick) {
    var w = P.el("div", "sa-find"), id = "sa-f" + Math.random().toString(36).slice(2, 7);
    var lab = P.el("label", "sa-fl", SA.t("search")); lab.setAttribute("for", id); w.appendChild(lab);
    var inp = P.el("input", "sa-fi"); inp.id = id; inp.type = "search"; inp.placeholder = SA.t("search_ph"); inp.autocomplete = "off"; inp.setAttribute("aria-controls", id + "l"); w.appendChild(inp);
    var ul = P.el("ul", "sa-fl-list"); ul.id = id + "l"; ul.hidden = true; w.appendChild(ul);
    function go(s) { ul.hidden = true; inp.value = ""; pick(s); }
    function upd() {
      var q = SA.fold(inp.value.trim()); P.clear(ul);
      if (!q) { ul.hidden = true; return; }
      var m = hero.stocks.filter(function (r) { return SA.fold(r.s).indexOf(q) === 0 || SA.fold(r.n_vi).indexOf(q) >= 0 || SA.fold(r.n_en).indexOf(q) >= 0; })
        .sort(function (a, b) { return (SA.fold(a.s) === q ? 0 : SA.fold(a.s).indexOf(q) === 0 ? 1 : 2) - (SA.fold(b.s) === q ? 0 : SA.fold(b.s).indexOf(q) === 0 ? 1 : 2) || b.cap - a.cap; }).slice(0, 7);
      m.forEach(function (r) {
        var li = P.el("li"), b = P.el("button", "sa-fo", r.s + " · " + SA.name(r)); b.type = "button"; b.addEventListener("click", function () { go(r.s); }); li.appendChild(b); ul.appendChild(li);
      });
      if (!m.length) { var li = P.el("li", "sa-fo-none", SA.t("nodata")); ul.appendChild(li); }
      ul.hidden = false;
    }
    inp.addEventListener("input", upd);
    inp.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { var b = ul.querySelector("button"); if (b) { e.preventDefault(); b.click(); } }
      else if (e.key === "Escape") { ul.hidden = true; }
    });
    w.addEventListener("focusout", function (e) { if (!e.relatedTarget || !w.contains(e.relatedTarget)) setTimeout(function () { if (!w.contains(doc.activeElement)) ul.hidden = true; }, 150); });
    return w;
  };
  P.data = function () { return SA.loadAll(["hero", "diag", "tier1", "scoreboard"]); };
  P.bySym = function (hero) { if (!hero._by) { hero._by = {}; hero.stocks.forEach(function (r) { hero._by[r.s] = r; }); } return hero._by; };
  P.FIN = { "8300": 1, "8500": 1, "8600": 1, "8700": 1 };   // banks, insurance, real estate, financial services: block D not applicable
})();
