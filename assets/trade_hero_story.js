/* Trade atlas hero, part 3 of 6: steps and buttons (TA.H.go, TA.H.show), the corner controls, land colours, legend.
   Round 2 (2026-12-14): no scroll story. The reader moves between steps 0 to 6 with the numbered chips, Previous and
   Next, or the left and right arrow keys while the hero has focus; nothing changes on its own and nothing listens to
   the page's scroll or wheel. Step 0 has Play (2012 to 2017) and year buttons, run only when pressed. Steps 1 to 4
   belong to trade_hero_shock.js, step 5 to trade_hero_look.js, step 6 to trade_hero_panel.js. All text sits in the
   left column; on the canvas only the corner controls, at most four country labels and the tooltip. */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  T.add({
    n_0: "World", n_1: "Section 301", n_2: "COVID-19", n_3: "Russia", n_4: "Chips", n_5: "Look back", n_6: "Explore", n_nav: "Steps of the story",
    h_play: "Play", h_pause: "Pause", h_yprev: "Previous year", h_ynext: "Next year",
    h_land: "Land:", h_lmap: "Map", h_lexp: "Exports", h_limp: "Imports", h_lmapk: "Land: five tones tell neighbours apart; they carry no data.",
    h_lexpk: "Land: total exports in {y} (US$, log scale)", h_limpk: "Land: total imports in {y} (US$, log scale)",
    h_auto2d: "2D: the flows of this step span more than 150° of longitude.", h_ctr: "Centre of the map",
    c_ap: "Asia–Pacific", c_ea: "Europe–Africa", c_am: "Americas",
    h_focus: "Only the flows of {c} are bright.", h_all: "Show all flows",
    h_next: "Next", h_prev: "Previous", h_skip: "Skip to explore"
  }, {
    n_0: "Thế giới", n_1: "Section 301", n_2: "COVID-19", n_3: "Nga", n_4: "Chip", n_5: "Nhìn lại", n_6: "Khám phá", n_nav: "Các bước của câu chuyện",
    h_play: "Chạy", h_pause: "Dừng", h_yprev: "Năm trước", h_ynext: "Năm sau",
    h_land: "Màu đất:", h_lmap: "Bản đồ", h_lexp: "Xuất khẩu", h_limp: "Nhập khẩu", h_lmapk: "Màu đất: năm tông giúp phân biệt các nước kề nhau, không mang số liệu.",
    h_lexpk: "Màu đất: tổng xuất khẩu năm {y} (US$, thang log)", h_limpk: "Màu đất: tổng nhập khẩu năm {y} (US$, thang log)",
    h_auto2d: "2D: các luồng của bước này trải rộng hơn 150° kinh độ.", h_ctr: "Tâm bản đồ",
    c_ap: "Châu Á – Thái Bình Dương", c_ea: "Châu Âu – Châu Phi", c_am: "Châu Mỹ",
    h_focus: "Chỉ các luồng của {c} được làm nổi.", h_all: "Hiện tất cả luồng",
    h_next: "Tiếp", h_prev: "Trước", h_skip: "Bỏ qua, khám phá ngay"
  });
  var hero = document.querySelector(".th-hero"), fig = hero && hero.querySelector(".th-fig");
  if (!fig) return;
  var panels = [].slice.call(fig.querySelectorAll(".th-step")), nav = fig.querySelector(".th-nav"), pn = fig.querySelector(".th-pn"),
    skip = fig.querySelector(".th-skip"), yearEl = fig.querySelector(".th-gyear"), slot = fig.querySelector(".th-slot"),
    keyEl = fig.querySelector(".th-gkey"), landEl = fig.querySelector(".th-landsw"), playEl = fig.querySelector(".th-play");
  var NSTEP = 7;
  X.step = -1; X.mode = "story";
  var G = null, sceneKey = "", y0 = 2012, pref2d = T.hs.get("sv") === "2d", landMode = "map", playT = 0, ctl = {};
  X.fig = fig;

  // ---------------------------------------------------------------- legend (left column)
  // rows: ["dot" | "line", colour, text] | ["grad", [colours], [tick texts], title] | ["p", text, strong]
  X.setKey = function (rows) { X.keyRows = rows || []; drawKey(); };
  function grad(title, cols, ticks) {
    var w = T.el("div", "th-kg"); w.appendChild(T.el("p", "th-kh", title));
    var bar = T.el("i", "th-kgb"); bar.style.background = "linear-gradient(90deg," + cols.join(",") + ")"; w.appendChild(bar);
    var tk = T.el("span", "th-kgt"); ticks.forEach(function (t) { var e = T.el("span", null, t[0]); e.style.left = t[1] + "%"; tk.appendChild(e); }); w.appendChild(tk);
    return w;
  }
  X.grad = grad;
  function drawKey() {
    var k = keyEl; k.textContent = "";
    (X.keyRows || []).forEach(function (r) {
      if (r[0] === "p") { k.appendChild(T.el("p", r[2] ? "th-ku" : "th-kh", r[1])); return; }
      if (r[0] === "grad") { k.appendChild(grad(r[3], r[1], r[2])); return; }
      var s = T.el("span", "th-ki"), d = T.el("i", r[0] === "line" ? "th-kl" : null); d.style.background = r[1];
      s.appendChild(d); s.appendChild(document.createTextNode(r[2])); k.appendChild(s);
    });
    if (!G || X.step === 5) return;
    if (landMode === "exp") {
      var y = X.scene ? X.scene.y : X.Y1, es = G.expScale(y), L = Math.log(es.hi / es.lo);
      // three ticks (100 m, 10 bn, 1 tn) in short form: five full labels overlapped on a narrow key
      var sh = function (v) { return v >= 1e9 ? v / 1e9 + " tn" : v >= 1e6 ? v / 1e6 + " bn" : v / 1e3 + " m"; };
      k.appendChild(grad(T.t(T.st.tm === "imp" ? "h_limpk" : "h_lexpk", { y: y }), X.EXPR, [1e5, 1e7, 1e9].filter(function (v) { return v <= es.hi; }).map(function (v) { return [sh(v), 100 * Math.log(v / es.lo) / L]; })));
    } else k.appendChild(T.el("p", "th-kh th-kland", T.t("h_lmapk")));
    if (X.selRows) X.selRows(k);
    var fo = G.focused();
    if (fo) {
      var fp = T.el("p", "th-kf", T.t("h_focus", { c: T.cname(fo) }) + " "), b = T.el("button", "se-btn th-allf", T.t("h_all")); b.type = "button";
      b.addEventListener("click", function () { G.focus(null); });
      fp.appendChild(b); k.appendChild(fp);
    }
    if (X.reduced()) k.appendChild(T.el("p", "th-kh", T.t("h_rm")));
  }
  X.drawKey = drawKey;
  // the countries chosen in the page bar (Vietnam by default): land one step lighter (Map only, so Exports stays
  // readable) and an outline in each country's chip colour over a thin dark edge, in 3D and 2D; updated at once
  T.add({ h_sel: "Outlined: countries you selected" }, { h_sel: "Có viền: các nước bạn đã chọn" });
  X.selInit = function () {   // follows X.gl, so it survives a switch to the Canvas globe
    var was = "";
    function upd(force) {
      var g = X.gl, cs = ["VNM"].concat((T.st.cs || []).filter(function (c) { return c !== "VNM"; })), j = cs.join();
      if (!g || (j === was && force !== true)) return;
      was = j; X.selCs = cs;
      g.setSel(cs.map(function (c) { return [c, T.ccol(c)]; })); g.selFill = cs; g.repaint(); drawKey();
    }
    X.selUpd = upd;
    T.on("cs", upd); T.on("c", upd); upd();
  };
  X.selRows = function (k) {
    var p = T.el("p", "th-ksel"), i = T.el("i");
    i.style.borderColor = T.ccol((X.selCs || ["VNM"])[0]);
    if (landMode === "exp") i.style.background = "transparent";
    p.appendChild(i); p.appendChild(document.createTextNode(T.t("h_sel"))); k.appendChild(p);
  };
  X.yearText = function (t) { yearEl.textContent = t; };

  // ---------------------------------------------------------------- scenes
  // labels: three largest exporters (importers under Imports) and the active country (Vietnam in the story), value = the total of the year
  // from the site's country file (BACI totals), set in the same call as the year
  function labelsAll(y) {
    var CX = X.landSeries(), yi = y - X.Y0, me = X.step === 6 && X.act ? X.act() : "VNM";
    var top = Object.keys(CX).filter(function (c) { return CX[c][yi] > 0 && c !== me && X.PTS[c]; }).sort(function (a, b) { return CX[b][yi] - CX[a][yi]; }).slice(0, 3).concat([me]);
    return top.map(function (c) { return { iso: c, h: T.cname(c), s: CX[c] && CX[c][yi] > 0 ? X.m(CX[c][yi] / 1e3) : "" }; });
  }
  X.labelsAll = labelsAll;
  function keyGroups(u, extra) {
    X.setKey([["p", T.t("h_col")]].concat(X.G.map(function (g, i) { return ["dot", X.GCOL[i], X.gname(i)]; })).concat([["p", T.t(extra || "h_unit", { u: X.m(u) }), 1]]));
  }
  X.keyGroups = keyGroups;
  // spec: {kind: "all" | "shock" | "k", y, ...}; the year, the labels and the land colours change in this call, the
  // dots once the year's flows have loaded
  X.show = function (spec) {
    if (!G) return Promise.resolve();
    var key = JSON.stringify(spec) + T.lang() + (X.step === 6 && X.act ? X.act() : "");
    if (key === sceneKey && !spec.force) return Promise.resolve();
    sceneKey = key; X.scene = spec;
    G.cv.setAttribute("aria-label", T.t("h_alt", { y: spec.y }));
    G.setLand(landMode, spec.y);
    var live = function () { return sceneKey === key; };
    if (spec.kind !== "k") G.setShare(null);   // product shares belong to the explore step only
    if (spec.kind === "shock") return X.SHK.scene(G, spec, live);
    yearEl.textContent = spec.y;
    if (spec.kind === "k") return X.showK ? X.showK(G, spec) : Promise.resolve();
    G.setLabels(labelsAll(spec.y)); G.setArcs([]);
    if (landMode === "exp") drawKey();
    return X.flows(spec.y).then(function (f) {
      if (!live()) return;
      var u = X.unit(f.u);
      keyGroups(u); G.setItems(X.allItems(f), u, spec.ms);
      X.flowYear = f;
    });
  };
  X.redraw = function () { if (X.scene) X.show(Object.assign({}, X.scene, { force: true, flash: false })); };

  // ---------------------------------------------------------------- steps
  function setBar(y) { if (T.gtb && T.gtb.st.y !== y) T.gtb.set({ y: y }, "story"); }
  X.setBar = setBar;
  // view of a step: 3D turned to the middle of the key countries, or 2D when they span more than 150 degrees
  var KEYC = { 1: ["CHN", "USA", "VNM", "MEX", "TWN"], 3: ["RUS", "DEU", "FRA", "ITA", "POL", "ESP", "IND", "CHN", "TUR", "USA"], 4: ["USA", "JPN", "KOR", "TWN", "NLD", "CHN"] };
  var CTR = { 1: 150, 3: 20, 4: 150 };
  X.KEYC = KEYC;
  function frame(step) {
    var ks = KEYC[step], note = false;
    if (ks) {
      var lo = ks.map(function (c) { return X.PTS[c][0]; }).sort(function (a, b) { return a - b; }), gap = 0, at = 0;
      lo.forEach(function (v, i) { var d = i ? v - lo[i - 1] : v + 360 - lo[lo.length - 1]; if (d > gap) { gap = d; at = i; } });
      var span = 360 - gap, mid = lo[at] + span / 2, la = d3.mean(ks, function (c) { return X.PTS[c][1]; });
      X.span = span;
      if (span > 150) { G.view2d(true); G.goTo(CTR[step] != null ? CTR[step] : mid, 0, null, 1); note = true; }
      else { G.view2d(pref2d); G.goTo(mid, Math.max(-30, Math.min(55, la)), null, Math.max(0.9, Math.min(1.6, 1.9 - span / 110))); }
    } else {
      G.view2d(pref2d);
      var v = step === 2 ? [20, 25] : step === 0 ? [60, 24] : null;
      if (v) G.goTo(v[0], v[1], null, 1);
    }
    ctl.note.hidden = !note; ctl.sync();
  }
  function go(step) {
    step = Math.max(0, Math.min(NSTEP - 1, step));
    if (!G || step === X.step) return;
    stopPlay();
    var was = X.step; X.step = step;
    T.tip.hide(); G.hover(null); if (G.focused()) G.focus(null);
    panels.forEach(function (p) { p.hidden = +p.getAttribute("data-step") !== step; });
    nav.querySelectorAll("button").forEach(function (b, i) { b.setAttribute("aria-current", i === step ? "step" : "false"); });
    ctl.prev.disabled = step === 0; ctl.next.disabled = step === NSTEP - 1;
    fig.querySelector(".th-mode").hidden = !(step >= 1 && step <= 4);
    landEl.hidden = step === 5; fig.classList.toggle("th-on-look", step === 5);
    if (was === 5 && X.look) X.look.leave(G);
    X.mode = step === 6 ? "explore" : "story";
    if (step === 5) { G.pause(true); G.box.hidden = true; if (X.look) X.look.enter(G); return; }
    G.box.hidden = false; G.pause(false);
    frame(step);
    if (step === 0) { X.show({ kind: "all", y: y0, ms: 450 }); setBar(y0); playUI(); }
    else if (step <= 4) X.SHK.enter(step);
    else if (X.panel) X.panel.enter(G);
  }
  X.go = go;

  // ---------------------------------------------------------------- step 0: Play and year buttons (only when pressed)
  function stopPlay() { if (playT) { clearTimeout(playT); playT = 0; playUI(); } }
  function setY0(y) { y0 = Math.max(2012, Math.min(2017, y)); X.show({ kind: "all", y: y0, ms: 450 }); setBar(y0); playUI(); }
  function tick() { if (y0 >= 2017) { playT = 0; playUI(); return; } setY0(y0 + 1); playT = y0 < 2017 ? setTimeout(tick, 1600) : 0; playUI(); }
  function playUI() {
    playEl.textContent = "";
    var b0 = T.el("button", "se-btn", "‹"), bp = T.el("button", "se-btn th-pl", (playT ? "❚❚ " + T.t("h_pause") : "▶ " + T.t("h_play"))), b1 = T.el("button", "se-btn", "›");
    [b0, bp, b1].forEach(function (b) { b.type = "button"; playEl.appendChild(b); });
    b0.setAttribute("aria-label", T.t("h_yprev")); b1.setAttribute("aria-label", T.t("h_ynext"));
    b0.disabled = y0 <= 2012; b1.disabled = y0 >= 2017;
    playEl.appendChild(T.el("span", "th-py", String(y0)));
    b0.addEventListener("click", function () { stopPlay(); setY0(y0 - 1); });
    b1.addEventListener("click", function () { stopPlay(); setY0(y0 + 1); });
    bp.addEventListener("click", function () {
      if (playT) { stopPlay(); return; }
      if (y0 >= 2017) setY0(2012);
      playT = setTimeout(tick, 1600); playUI();
    });
  }

  // ---------------------------------------------------------------- header: chips 0 to 6, Previous, Next, Skip
  function navUI() {
    nav.textContent = ""; nav.setAttribute("aria-label", T.t("n_nav"));
    for (var i = 0; i < NSTEP; i++) (function (i) {
      var b = T.el("button", "th-chip"); b.type = "button";
      b.appendChild(T.el("b", null, String(i))); b.appendChild(T.el("span", "th-cl", T.t("n_" + i)));
      b.setAttribute("aria-label", i + " " + T.t("n_" + i)); b.setAttribute("aria-current", i === X.step ? "step" : "false");
      b.addEventListener("click", function () { go(i); });
      nav.appendChild(b);
    })(i);
    pn.textContent = "";
    ctl.prev = T.el("button", "se-btn th-pv", "← " + T.t("h_prev")); ctl.next = T.el("button", "se-btn th-nx", T.t("h_next") + " →");
    [ctl.prev, ctl.next].forEach(function (b) { b.type = "button"; pn.appendChild(b); });
    ctl.prev.addEventListener("click", function () { go(X.step - 1); });
    ctl.next.addEventListener("click", function () { go(X.step + 1); });
    ctl.prev.disabled = X.step <= 0; ctl.next.disabled = X.step === NSTEP - 1;
    skip.textContent = T.t("h_skip");
  }
  skip.addEventListener("click", function () { go(6); });
  // Dark | Light at the end of the header (hash th=light, remembered in localStorage; dark by default)
  var thEl = T.el("span", "se-seg th-theme"); thEl.setAttribute("role", "group"); skip.parentNode.appendChild(thEl);
  function themeUI() {
    thEl.setAttribute("aria-label", T.t("h_theme"));
    T.seg(thEl, [["dark", T.t("h_dark")], ["light", T.t("h_light")]], X.theme, function (v) {
      if (v === X.theme) return;
      X.setTheme(v); T.hs.set("th", v === "dark" ? null : v);
      try { localStorage.setItem("ta-hero-theme", v); } catch (e) { /* private mode: the hash still carries it */ }
    });
  }
  hero.classList.toggle("th-light", X.theme === "light");
  X.onTheme(function (k) {
    hero.classList.toggle("th-light", k === "light");
    if (!G) return;
    G.retheme();
    if (X.step === 5) { if (X.look) { X.look.leave(G); X.look.enter(G); } } else X.redraw();
    drawKey();
  });
  // arrow keys while focus is inside the hero (not in a field, a list or a slider)
  fig.addEventListener("keydown", function (ev) {
    if (ev.defaultPrevented || ev.altKey || ev.ctrlKey || ev.metaKey || ev.target.closest("input, select, textarea, [role=slider], [data-time]")) return;
    if (ev.key === "ArrowRight") { ev.preventDefault(); go(X.step + 1); }
    else if (ev.key === "ArrowLeft") { ev.preventDefault(); go(X.step - 1); }
  });

  // ---------------------------------------------------------------- land: Map | Exports
  function landUI() {
    landEl.textContent = "";
    landEl.appendChild(T.el("span", "th-ll0", T.t("h_land")));
    var sg = T.el("span", "se-seg"); sg.setAttribute("role", "group"); sg.setAttribute("aria-label", T.t("h_land")); landEl.appendChild(sg);
    T.seg(sg, [["map", T.t("h_lmap")], ["exp", T.t(T.st.tm === "imp" ? "h_limp" : "h_lexp")]], landMode, function (v) {
      landMode = v; if (G) { G.setLand(v, X.scene ? X.scene.y : X.Y1); drawKey(); }
    });
  }
  X.land = function () { return landMode; };
  // Exports | Imports on the page bar: the land pill and, in that mode, the land colours follow
  T.on("tm", function () { landUI(); if (!G) return; if (landMode === "exp") { G.repaint(); drawKey(); } if (X.step !== 5) X.redraw(); });

  // ---------------------------------------------------------------- corner controls on the globe
  function controls(G) {
    var c = T.el("div", "th-ctl se-text"), seg = T.el("span", "se-seg th-view"); seg.setAttribute("role", "group");
    c.appendChild(seg);
    var turn = T.el("label", "th-turn"), tl = T.el("span", null, ""), rng = T.el("input");
    rng.type = "range"; rng.min = -180; rng.max = 180; rng.step = 5; rng.value = Math.round(G.st.lon0 / 5) * 5;
    turn.appendChild(tl); turn.appendChild(rng); c.appendChild(turn);
    var ctr = T.el("span", "se-seg th-ctr"); ctr.setAttribute("role", "group"); c.appendChild(ctr);
    var zz = T.el("span", "th-zz"), zi = T.el("button", "se-btn th-z", "+"), zo = T.el("button", "se-btn th-z", "−"); zi.type = zo.type = "button";
    zz.appendChild(zi); zz.appendChild(zo); c.appendChild(zz);
    var note = T.el("p", "th-a2d"); note.hidden = true; c.appendChild(note); ctl.note = note;
    G.box.appendChild(c);
    function sync() {
      var on = G.is2d();
      seg.querySelectorAll("button").forEach(function (b, i) { b.setAttribute("aria-pressed", String(on === (i === 1))); });
      turn.hidden = on; ctr.hidden = !on;
      var lon = G.st.lon0;
      ctr.querySelectorAll("button").forEach(function (b, i) { b.setAttribute("aria-pressed", String(Math.abs(((X.CENTRES[i][1] - lon + 540) % 360) - 180) < 2)); });
    }
    function lab() {
      seg.textContent = "";
      T.seg(seg, [["3d", T.t("h_3d")], ["2d", T.t("h_2d")]], G.is2d() ? "2d" : "3d", function (v) {
        pref2d = v === "2d"; G.view2d(pref2d); T.hs.set("sv", pref2d ? "2d" : null); note.hidden = true; sync();
      });
      seg.setAttribute("aria-label", T.t("h_view")); tl.textContent = T.t("h_turn"); rng.setAttribute("aria-label", T.t("h_turn"));
      ctr.textContent = "";
      T.seg(ctr, X.CENTRES.map(function (q) { return [q[0], X.phone() ? Math.abs(q[1]) + "°" + (q[1] < 0 ? "W" : "E") : T.t("c_" + q[0])]; }), null, function (v) {
        var q = X.CENTRES.filter(function (z) { return z[0] === v; })[0]; G.goTo(q[1], 0, 700); setTimeout(sync, 750);
      });
      ctr.setAttribute("aria-label", T.t("h_ctr"));
      ctr.querySelectorAll("button").forEach(function (bt, i) { bt.setAttribute("title", T.t("c_" + X.CENTRES[i][0])); });
      zi.setAttribute("aria-label", T.t("h_zin")); zo.setAttribute("aria-label", T.t("h_zout"));
      note.textContent = T.t("h_auto2d"); sync();
    }
    ctl.sync = sync;
    lab(); T.onLang(lab);
    rng.addEventListener("input", function () { G.turn(+rng.value); });
    var tq = 0;
    G.onTurn = function (lon) { rng.value = Math.round(lon / 5) * 5; if (!tq) tq = setTimeout(function () { tq = 0; sync(); }, 120); };
    zi.addEventListener("click", function () { G.zoom(G.st.zoom * 1.3); });
    zo.addEventListener("click", function () { G.zoom(G.st.zoom / 1.3); });
    G.box.tabIndex = 0;
  }

  // ---------------------------------------------------------------- start
  // the page bar (trade_bar.js) sticks to the top: the figure's height and scroll margin leave room for it
  var gbar = document.querySelector(".ta-gbar");
  function topOff() { hero.style.setProperty("--th-top", (gbar ? gbar.offsetHeight : 0) + "px"); }
  topOff();
  if (gbar && window.ResizeObserver) new ResizeObserver(topOff).observe(gbar);
  navUI(); landUI(); playUI(); themeUI();
  T.onLang(function () { navUI(); landUI(); playUI(); themeUI(); drawKey(); });
  // Which globe (X.tier in trade_hero_core.js): full or lite WebGL (trade_hero_globe.js) or the Canvas 2D globe
  // (trade_hero_flat.js). A lost GPU context is logged; if it is not back within 2.5 s, or it is lost a second time,
  // the Canvas globe takes over at the same step. Nothing on the page needs WebGL to be read.
  var busy = false, once = false, lostN = 0;
  function start(force) {
    if (G || busy) return;
    var tier = force || X.tier(); X.lite = tier !== "full"; X.tierNow = tier;
    busy = true; fig.classList.toggle("th-flatmode", tier === "flat");
    (tier === "flat" ? X.globe2d : X.globe)(slot).then(setup).catch(function (e) {
      busy = false; T.warn(e);
      if (tier !== "flat" && X.globe2d) { start("flat"); return; }
      fig.classList.add("th-nogl"); slot.appendChild(T.el("p", "th-nogl-m se-text", T.t("fail"))); if (X.panel) X.ready.then(function () { X.panel.enter(null); });
    });
  }
  function toFlat() {
    if (!G || G.flat) return;
    var old = G; old.pause(true); old.box.remove(); G = X.gl = null; start("flat");
  }
  function setup(g) {
    busy = false;
    G = X.gl = g; controls(G);
    var lostEl = T.el("p", "th-lost se-text"); lostEl.hidden = true; G.box.appendChild(lostEl);
    G.onLost = function () {
      lostEl.textContent = T.t("h_lost"); lostEl.hidden = !G.lost;
      if (!G.lost) return;
      X.glLog(true); lostN++;
      var me = G; if (lostN >= 2) toFlat(); else setTimeout(function () { if (G === me && me.lost) toFlat(); }, 2500);
    };
    if (G.flat) {   // a quiet line on the Canvas globe, with a way back to 3D
      var fl = T.el("p", "th-flatn se-text"), tb = T.el("button", "se-link", T.t("h_try3d")); tb.type = "button";
      fl.appendChild(T.el("span", null, T.t("h_flat") + " ")); fl.appendChild(tb); G.box.appendChild(fl);
      tb.addEventListener("click", function () { T.hs.set("gl", "full"); try { localStorage.removeItem(X.GLKEY); } catch (e) { /* none */ } location.reload(); });
      T.onLang(function () { fl.firstChild.textContent = T.t("h_flat") + " "; tb.textContent = T.t("h_try3d"); });
    }
    G.box.setAttribute("aria-label", T.t("h_alt", { y: X.Y1 }));
    G.onPick = function (p, ev) { if (X.onPick) X.onPick(p, ev); };
    G.onTap = function (p, ev) { if (X.onTap) X.onTap(p, ev); };
    G.onFocus = function () { drawKey(); };
    if (pref2d) G.view2d(true);
    if (!once) {
      once = true;
      // a year chosen on the page bar: step 0 shows it, steps 1 to 4 take it as the year before or after (shock.js)
      if (T.onYear) T.onYear(fig, function (st, why) {
        if (why === "story" || !G) return;
        if (X.step === 0) { if (st.y !== y0 && st.y >= 2012 && st.y <= 2017) { stopPlay(); y0 = st.y; X.show({ kind: "all", y: y0, ms: 450 }); playUI(); } }
        else if (X.step >= 1 && X.step <= 4) X.SHK.onYear(st.y);
      });
      T.onLang(function () { if (G && X.step !== 5) X.redraw(); });
      if (X.selInit) X.selInit();
      go(0);
    } else {   // the Canvas globe took over: the same step again
      if (X.selUpd) X.selUpd(true);
      var s = X.step; X.step = -1; sceneKey = ""; go(s >= 0 ? s : 0);
    }
  }
  T.lazy(fig, start);
})();
