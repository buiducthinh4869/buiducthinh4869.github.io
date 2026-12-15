/* Stock atlas hero, part 6 of 6: controls and cards. The corner buttons (turn, zoom, reset), the explore panel of
   step 5 (3D / 2D, horizon, colour by estimate, beat rate or sector, search, top-10 list, 6 on phones), the hover
   card (SA.tip + SA.stockLines; in the replay, the estimate and the result of that date), click to pin and fly to
   the district. The cost-shock colouring is offered only when hero.json says tier 1 passed its gate (it did not). */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  S.add({
    c_turnl: "Turn left", c_turnr: "Turn right", c_in: "Zoom in", c_out: "Zoom out", c_reset: "Reset view", c_nav: "View controls",
    x_view: "View", x_col: "Colour by", x_hz: "Horizon", x_find: "Find a stock", x_find_ph: "Code or name", x_top: "Highest estimates, {hz}",
    m_est: "Estimate", m_beat: "Beat rate of rank group", m_sec: "Sector", m_dc: "Cost shock",
    x_nodc: "Cost-shock colouring is off: the cost block did not pass its gate, so it stays out of the ranking.",
    x_nomatch: "No stock with that code", x_pinned: "{s} pinned", x_row: "Pin {s}"
  }, {
    c_turnl: "Xoay trái", c_turnr: "Xoay phải", c_in: "Phóng to", c_out: "Thu nhỏ", c_reset: "Về góc nhìn đầu", c_nav: "Điều khiển góc nhìn",
    x_view: "Kiểu xem", x_col: "Tô màu theo", x_hz: "Tầm", x_find: "Tìm một mã", x_find_ph: "Mã hoặc tên", x_top: "Ước lượng cao nhất, {hz}",
    m_est: "Ước lượng", m_beat: "Tỷ lệ vượt của nhóm hạng", m_sec: "Ngành", m_dc: "Cú sốc chi phí",
    x_nodc: "Tô màu theo cú sốc chi phí đang tắt: khối chi phí chưa qua cổng nên không nằm trong bảng xếp hạng.",
    x_nomatch: "Không có mã nào với mã này", x_pinned: "Đã ghim {s}", x_row: "Ghim {s}"
  });
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function btn(c, x, fn) { var b = el("button", c, x); b.type = "button"; if (fn) b.addEventListener("click", fn); return b; }
  function seg(label, opts, cur, fn) {   // opts [[value, text]]
    var w = el("div", "sah-seg"), l = el("span", "sah-seg-l", label), g = el("div", "sah-segb");
    g.setAttribute("role", "group"); g.setAttribute("aria-label", label);
    opts.forEach(function (o) {
      var b = btn("sah-btn", o[1], function () { fn(o[0]); [].forEach.call(g.children, function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); });
      b.setAttribute("aria-pressed", o[0] === cur ? "true" : "false"); g.appendChild(b);
    });
    w.appendChild(l); w.appendChild(g); return w;
  }

  // ------------------------------------------------------------------ corner buttons
  H.cornerBuild = function (host) {
    host.textContent = ""; host.setAttribute("role", "group"); host.setAttribute("aria-label", S.t("c_nav"));
    [["‹", "c_turnl", function (s) { s.turn(-0.3); }], ["›", "c_turnr", function (s) { s.turn(0.3); }],
      ["+", "c_in", function (s) { s.zoom(0.78); }], ["−", "c_out", function (s) { s.zoom(1.28); }], ["↺", "c_reset", function (s) { s.home(600); }]].forEach(function (d) {
      var b = btn("sah-btn sah-cb", d[0], function () { var s = H.stage(); if (s) d[2](s); });
      b.setAttribute("aria-label", S.t(d[1])); b.title = S.t(d[1]); host.appendChild(b);
    });
  };

  // ------------------------------------------------------------------ hover card, click, fly
  H.hoverInfo = function (i) {
    var it = H.items[i], r = it.r, title = r.s + " · " + S.name(r), rl = H.step === 3 && H.repInfo ? H.repInfo(r.s) : null;
    return { title: title, lines: rl || S.stockLines(r, S.st.h, H.hero) };
  };
  H.wireStage = function (st) {
    st.cb.hover = function (i, e) { if (i < 0) { S.tip.hide(); return; } var f = H.hoverInfo(i); S.tip.show(e, f.title, f.lines); };
    st.cb.leave = function () { S.tip.hide(); };
    st.cb.pick = function (i, e) {
      if (i < 0) { S.tip.hide(); return; }
      var it = H.items[i];
      if (e && e.pointerType && e.pointerType !== "mouse") { var f = H.hoverInfo(i); S.tip.show(e, f.title, f.lines); }
      if (S.pin(it.s)) H.say(S.t("h_pinned", { s: it.s }));
    };
  };
  S.on("focus", function (sym) {
    var st = H.stage(), i = H.idx && H.idx[sym]; if (!st || i == null) return;
    st.setSel(i); st.flyTo(i);
  });
  S.on("s", function () { if (H.refresh && H.stage()) H.refresh(); if (H.panelRefresh) H.panelRefresh(); });
  S.on("full", function () { H.say(S.t("h_full")); });
  document.addEventListener("pointerdown", function (e) { if (!e.target.closest || !e.target.closest(".sah-slot")) S.tip.hide(); });
  window.addEventListener("scroll", function () { S.tip.hide(); }, { passive: true });

  // ------------------------------------------------------------------ explore panel (step 5)
  var box = null, listEl = null;
  function topList() {
    if (!listEl) return;
    var k = H.kOf(), n = S.narrow() ? 6 : 10, top = H.topN(k, n);
    listEl.textContent = "";
    top.forEach(function (it) {
      var b = btn("sah-row", null), r = it.r;
      b.appendChild(el("b", null, String(r.r[k]))); b.appendChild(el("span", "sah-rs", r.s)); b.appendChild(el("span", "sah-rn", S.name(r)));
      var v = el("span", "sah-rv", S.sp(r.cal[k])); b.appendChild(v);
      var pc = S.pinCol(r.s); if (pc) b.style.borderLeftColor = pc;
      b.setAttribute("aria-label", S.t("x_row", { s: r.s + " " + S.name(r) }));
      b.addEventListener("click", function () { if (S.pin(r.s)) H.say(S.t("h_pinned", { s: r.s })); });
      function show(ev) { var f = H.hoverInfo(it.i); S.tip.show(ev, f.title, f.lines); var st = H.stage(); if (st) st.setHi(it.i); }
      b.addEventListener("focus", show); b.addEventListener("mouseenter", show);
      b.addEventListener("blur", function () { S.tip.hide(); var st = H.stage(); if (st) st.setHi(-1); });
      b.addEventListener("mouseleave", function () { S.tip.hide(); var st = H.stage(); if (st) st.setHi(-1); });
      listEl.appendChild(b);
    });
    var hd = box && box.querySelector(".sah-lh"); if (hd) hd.textContent = S.t("x_top", { hz: S.t("hz_" + H.HZ[k]) });
  }
  H.panelRefresh = function () { if (box) { topList(); var hz = box.querySelector(".sah-hzseg"); if (hz) [].forEach.call(hz.querySelectorAll("button"), function (b, i) { b.setAttribute("aria-pressed", H.HZ[i] === S.st.h ? "true" : "false"); }); } };
  H.panelBuild = function () {
    box = el("div", "sah-xpe");
    var hero = H.hero, modes = [["est", S.t("m_est")], ["beat", S.t("m_beat")], ["sec", S.t("m_sec")]];
    if (hero.tier1_pass) modes.push(["dc", S.t("m_dc")]);
    var r1 = el("div", "sah-ctl");
    r1.appendChild(seg(S.t("x_view"), [["3d", S.t("h_3d")], ["2d", S.t("h_2d")]], S.st.sv, function (v) { S.set("sv", v); }));
    var hzs = seg(S.t("x_hz"), H.HZ.map(function (z) { return [z, S.t(z)]; }), S.st.h, function (v) { S.set("h", v); });
    hzs.classList.add("sah-hzseg"); r1.appendChild(hzs);
    r1.appendChild(seg(S.t("x_col"), modes, H.mode, function (v) { H.mode = v; H.refresh(); }));
    box.appendChild(r1);
    if (!hero.tier1_pass) box.appendChild(el("p", "sah-nodc", S.t("x_nodc")));
    // search: a datalist of codes and names; Enter or a pick pins the stock
    var fw = el("div", "sah-find"), lab = el("label", "sah-seg-l", S.t("x_find")), inp = el("input", "sah-in"), dl = el("datalist");
    inp.type = "search"; inp.setAttribute("list", "sah-dl"); dl.id = "sah-dl"; inp.placeholder = S.t("x_find_ph"); inp.autocomplete = "off"; inp.id = "sah-find"; lab.htmlFor = "sah-find";
    H.items.forEach(function (it) { var o = el("option"); o.value = it.s; o.label = S.name(it.r); dl.appendChild(o); });
    function go() {
      var v = inp.value.trim().toUpperCase(), i = H.idx[v];
      if (i == null) { var f = S.fold(inp.value.trim()), m = f ? H.items.filter(function (it) { return S.fold(S.name(it.r)).indexOf(f) >= 0; }) : []; if (m.length === 1) { i = m[0].i; v = m[0].s; } }
      if (i == null) { if (inp.value.trim()) H.say(S.t("x_nomatch")); return; }
      if (S.pin(v)) { H.say(S.t("h_pinned", { s: v })); inp.value = ""; }
    }
    inp.addEventListener("change", go); inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); go(); } });
    fw.appendChild(lab); fw.appendChild(inp); fw.appendChild(dl); box.appendChild(fw);
    box.appendChild(el("p", "sah-lh")); listEl = el("div", "sah-list"); box.appendChild(listEl);
    topList(); return box;
  };
  S.on("h", function () { if (H.panelRefresh) H.panelRefresh(); });
})();
