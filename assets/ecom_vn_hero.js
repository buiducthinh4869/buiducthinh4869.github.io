/* E-commerce atlas, chapter "Tiki and Lazada": the opening figure (section.ec-hero), v2.1: 3D price ridges of the 33 search terms.
   Five steps chosen by the reader (EC.stepper: chips, arrows, Play; nothing listens to scroll): 1 original prices, 2 the drop,
   3 depth, 4 what sells, 5 explore. Platform switch Tiki | Lazada | Both; light and dark themes (EC.themeSwitch). The scene is
   EC.scenes.vn (ecom_vn_scene.js, the same function the overview window uses); this file makes the renderer, the labels (canvas
   over the stage, device-pixel crisp), gestures, hover card, legend and the 2D fallback (ecom_vn_flat.js). Rows: every third search term at first, "All 33" on request (Thinh, 2026-12-16). Data: meta.json and
   ridges.json, then points.json for the lights (ecom_vn_lights.js). Hash: st (2..5), rw (all), pf (tiki | lazada), hl (search term), cb (band | kind | org), th (theme, core).
   Drag turns the stage, Ctrl or Cmd + wheel zooms, + / - / reset buttons, double-click resets. Wheel scrolls the page. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN, hero = document.querySelector(".ec-hero");
  if (!E || !V || !hero) return;
  var stage = hero.querySelector(".ec-stage"), bigEl = hero.querySelector(".ec-big"), headEl = hero.querySelector(".ec-head"), subEl = hero.querySelector(".ec-sub"),
    ctl = hero.querySelector(".ec-ctl"), tool = hero.querySelector(".ec-tool"), keyEl = hero.querySelector(".ec-key"), host = hero.querySelector(".ec-cardhost");
  var M, RD, S = null, renderer = null, box = null, ov = null, step = 0, plat = "both", mode = "term", hlSlot = null, sel = null, hov = null, stp = null;
  var themeEl = null, raf = 0, last = 0, flat = null, note = null, busy = false, benchOn = 0, needOv = true, allRows = false, fx = true, seen = true, linkEl = null, dragged = false;
  var MODES = ["term", "band", "kind", "org"], PLN = ["both", "tiki", "lazada"];
  E.vnHero = { get S() { return S; }, get step() { return step; }, get plat() { return plat; } };
  function th() { return E.theme(); }
  function pr() { return Math.min(2.5, window.devicePixelRatio || 1); }

  // ---------------------------------------------------------------- text per step
  function words() {
    var H = M.headline, st = RD.stat, dl = E.pct(st.lazada.cut_med), dt = E.pct(st.tiki.cut_med);
    if (step === 0) return [E.t("big_items", { n: E.int(H.items) }), E.t("h1"), E.t(S && !allRows ? "s1f" : "s1", { n: E.int(M.slots.length), k: S ? E.int(S.nShown()) : "" })];
    if (step === 1) return [E.t("big_disc", { lz: E.pct(H.lazada_disc_share), tk: E.pct(H.tiki_disc_share) }), E.t("h2", { lz: E.pct(H.lazada_disc_share), tk: E.pct(H.tiki_disc_share) }), E.t("s2", { dl: dl, dt: dt })];
    if (step === 2) return [E.t("big_depth", { lz: E.pct(H.lazada_depth_median), tk: E.pct(H.tiki_depth_median) }), E.t("h3", { lz: E.pct(H.lazada_depth_median), tk: E.pct(H.tiki_depth_median) }), E.t("s3")];
    if (step === 3) return [E.t("big_ub", { lz: E.pct(H.lazada_units_below), tk: E.pct(H.tiki_units_below) }), E.t("h4", { lz: E.pct(H.lazada_units_below), tk: E.pct(H.tiki_units_below) }), E.t("s4")];
    var n = 0; ["lazada", "tiki"].forEach(function (p) { if (plat === "both" || plat === p) RD.plat[p].cells.forEach(function (c, s) { if (hlSlot == null || hlSlot === s) n += c.n; }); });
    return [E.t("big_items", { n: E.int(n) }), E.t("h5"), E.t("s5")];
  }
  function text() {
    if (!M) return;
    var w = words(); bigEl.textContent = w[0]; headEl.textContent = w[1]; subEl.textContent = w[2];
    keyDraw(); if (box) box.setAttribute("aria-label", E.t("fig_alt", { n: M.slots.length }) + ". " + w[1]);
  }

  // ---------------------------------------------------------------- legend (the key under the stage)
  function sw(cls, a, b) {
    var s = V.el("span", "ec-sw ec-vn-sw " + cls); if (a) s.style.setProperty("--a", a); if (b) s.style.setProperty("--b", b);
    if (cls === "rowc") [0, 5, 10, 15, 20].forEach(function (r) { var i = V.el("i"); i.style.background = V.termCol(th(), r, 33).line; s.appendChild(i); });
    return s;
  }
  function keyDraw() {
    keyEl.textContent = "";
    var T = V.TH[th()], pal = V.termCol(th(), 4, 33), items = [], k = step, m = k === 4 ? mode : k === 2 ? "band" : "term";
    function add(s, t) { items.push([s, t]); }
    if (k === 0) { add(sw("pale", pal.pale, pal.line), E.t("k_orig")); add(sw("rowc"), E.t("k_term")); }
    if (k === 1) { add(sw("ridge", pal.fill, pal.line), E.t("k_sell")); add(sw("ghost", pal.line), E.t("k_ghost")); add(sw("arrow", T.ink), E.t("k_arrow")); }
    if (k === 3) { add(sw("ridge", pal.fill, pal.line), E.t("k_all")); add(sw("ridge", pal.w, pal.line), E.t("k_w")); add(sw("tick", T.ink), E.t("k_med")); }
    if (k === 4 && m === "term") { add(sw("ridge", pal.fill, pal.line), E.t("k_sell")); add(sw("rowc"), E.t("k_term")); }
    if (m === "band") [4, 0, 1, 2, 3].forEach(function (b) { add(sw("box", T.ramp[b === 4 ? 0 : b + 1]), b === 4 ? E.t("k_none") : V.bandName(b)); });
    if (m === "kind") { [1, 2, 0].forEach(function (j) { add(sw("box", T.kind[j]), E.t("kd" + j)); }); }
    if (m === "org") { for (var o = 0; o < 6; o++) add(sw("box", T.org[o]), E.t("o" + o)); }
    if (S && fx) add(sw("light", V.mix(pal.line, T.ink, 0.2)), E.t(k === 1 ? "k_fly" : k === 3 ? "k_lsold" : "k_light"));
    if (plat === "both") { add(sw("ridge", pal.fill, pal.line), E.t("k_solid")); add(sw("ridge", V.mix(pal.fill, T.bg, 0.5), V.mix(pal.line, T.bg, 0.4)), E.t("k_dash")); if (k === 1) add(sw("arrow", T.ink), E.t("k_tl")); }
    else add(sw("edge", T.ink), E.t(plat === "tiki" ? "k_one_t" : "k_one_l"));
    if ((m === "kind" || m === "org") && plat === "both") add(sw("box", T.axis), E.t("k_note_l"));
    items.forEach(function (it) { var s = V.el("span", "ec-ki"); s.appendChild(it[0]); s.appendChild(document.createTextNode(it[1])); keyEl.appendChild(s); });
  }

  // ---------------------------------------------------------------- controls
  function seg(label, opts, cur, fn) {
    var w = V.el("div", "ec-seg"), g = V.el("div", "se-seg");
    if (label) w.appendChild(V.el("span", "ec-seg-l", label));
    g.setAttribute("role", "group"); if (label) g.setAttribute("aria-label", label);
    opts.forEach(function (o) { var b = V.el("button", null, o[1]); b.type = "button"; b.setAttribute("aria-pressed", String(o[0] === cur)); b.addEventListener("click", function () { fn(o[0]); }); g.appendChild(b); });
    w.appendChild(g); return w;
  }
  function controls() {
    ctl.textContent = "";
    var row = V.el("div", "ec-crow");
    row.appendChild(seg(E.t("c_plat"), [["tiki", E.pname("tiki")], ["lazada", E.pname("lazada")], ["both", E.t("both")]], plat, setPlat));
    if (S) row.appendChild(seg(E.t("c_rows"), [[false, E.t("rows_few")], [true, E.t("rows_all", { n: E.int(M.slots.length) })]], allRows, setRows));
    if (S && !E.reduced()) row.appendChild(seg(E.t("c_fx"), [[true, E.t("fx_on")], [false, E.t("fx_off")]], fx, setFx));
    if (step === 4) {
      var w = V.el("div", "ec-seg"), s = V.el("select", "ec-sel ec-vn-sel"); w.appendChild(V.el("span", "ec-seg-l", E.t("c_term")));
      var o0 = V.el("option", null, E.t("all_terms")); o0.value = ""; s.appendChild(o0);
      RD.order.slice().sort(function (a, b) { return a - b; }).forEach(function (sl) { var o = V.el("option", null, V.slotLabel(sl)); o.value = sl; s.appendChild(o); });
      s.value = hlSlot == null ? "" : String(hlSlot); s.setAttribute("aria-label", E.t("c_term"));
      s.addEventListener("change", function () { setSlot(s.value === "" ? null : +s.value); if (hlSlot != null) E.setKw(hlSlot); });
      w.appendChild(s); row.appendChild(w);
      row.appendChild(seg(E.t("c_col"), MODES.map(function (m) { return [m, E.t("cb_" + m)]; }), mode, setMode));
    }
    ctl.appendChild(row); if (themeEl) ctl.appendChild(themeEl);
  }
  function setPlat(p) {
    plat = p; if (S) { S.setPlat(p, E.reduced() ? 0 : 600); plat = S.plat; }
    controls(); text(); E.hset({ pf: plat === "both" ? null : plat }); needOv = true; wake();
  }
  function setRows(a) { allRows = a; if (S) S.setFew(!a); controls(); text(); E.hset({ rw: a ? "all" : null }); needOv = true; wake(); }
  function setFx(b) { fx = b; if (S) S.setLights(b); controls(); keyDraw(); wake(); }
  function setSlot(s) { hlSlot = s; sel = s; applyHL(); text(); showLink(); E.hset({ hl: s }); wake(); }
  function setMode(m) {
    mode = m; if (S) { S.setColour(m); plat = S.plat; }
    controls(); text(); E.hset({ cb: m === "term" ? null : m, pf: plat === "both" ? null : plat }); wake();
  }
  function applyHL() { if (S) S.setHL(step === 4 ? hlSlot : null); needOv = true; }
  function go(k, fast) {
    step = k; if (stp) stp.set(k);
    if (S) { S.setStep(k, !!fast || E.reduced()); S.setColour(k === 2 ? "band" : k === 4 ? mode : "term"); plat = S.plat; applyHL(); }
    controls(); text(); showLink(); drawFlat(); E.hset({ st: k ? k + 1 : null }); hideCard(); needOv = true; wake();
  }

  // ---------------------------------------------------------------- labels over the stage
  function overlay() {
    if (!S || !ov) return;
    var ctx = ov.getContext("2d"), d = pr(), w = box.clientWidth, h = box.clientHeight, T = V.TH[th()], ph = E.phone();
    ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, w, h); ctx.textBaseline = "middle";
    function lab(s, x, y, al, colr, wt, sz) {
      ctx.font = (wt || "") + " " + sz + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = al;
      ctx.lineWidth = 3.5; ctx.lineJoin = "round"; ctx.strokeStyle = T.halo; ctx.strokeText(s, x, y); ctx.fillStyle = colr; ctx.fillText(s, x, y);
    }
    S.labels().forEach(function (l) {
      if (l.cls.indexOf("row") === 0) {
        var on = l.cls.indexOf("on") > 0;
        lab(l.text, l.x - 11, l.y, "right", T.ink, on ? "600" : "", l.s);
        ctx.fillStyle = l.c; ctx.fillRect(l.x - 8, l.y - (on ? 4.5 : 3.5), on ? 9 : 7, on ? 9 : 7);
      } else if (l.cls === "drop" || l.cls === "pend") lab(l.text, l.x, l.y, l.a, T.ink, "500", l.s);
      else lab(l.text, l.x, l.y, l.a, l.cls === "vnd" ? T.muted : T.ink === "#23272b" ? "#4a4f53" : T.muted, "", l.s);
    });
    var sz = ph ? 10 : 10.5;
    if (ph) lab(E.t("ax_usd_s"), 12, 14, "left", T.muted, "", sz);   // phone: no dong row, title at the top (clear of the ticks)
    else { lab(E.t("ax_usd"), w - 12, h - 11, "right", T.muted, "", sz); lab(E.t(allRows ? "ax_rows" : "ax_rowsf", { n: E.int(M.slots.length) }), 14, 14, "left", T.muted, "", sz); }
    if (plat === "both") lab(E.t("ax_both"), ph ? 12 : 14, ph ? 29 : 30, "left", T.ink, "500", sz);   // which ridge is which, in the empty top-left corner
    needOv = false;
  }

  // ---------------------------------------------------------------- hover card, selection link
  function hideCard() { E.hideCard(); hov = null; if (S) S.setHover(sel, null); if (host) host.textContent = ""; }
  function showCard(c, ev) {
    if (E.phone() || (ev && ev.pointerType === "touch")) {
      host.textContent = ""; var p = V.el("p", "ec-ch-h", c.title); host.appendChild(p);
      c.rows.forEach(function (r) { if (!r) return; var q = V.el("p"); if (Array.isArray(r)) { q.appendChild(V.el("span", null, r[0])); q.appendChild(V.el("b", null, r[1])); } else q.className = "ec-ch-n", q.textContent = r; host.appendChild(q); });
    } else E.card(ev.clientX, ev.clientY, c.title, c.rows, c.colour);
  }
  function showLink() {
    if (!linkEl) { linkEl = V.el("p", "ec-vnlink"); stage.appendChild(linkEl); }
    linkEl.textContent = "";
    if (sel == null) {
      linkEl.hidden = step !== 4;
      if (step === 4) linkEl.appendChild(V.el("span", null, E.t("sel_hint")));
      return;
    }
    linkEl.hidden = false;
    var a = V.el("a", null, E.t("sel_link", { t: V.slotLabel(sel) })); a.href = "#vn-v6";   // a plain link: the reader clicks it, nothing scrolls by itself
    a.addEventListener("click", function () { var tb = document.getElementById("ec-tab-seller"); if (tb && tb.getAttribute("aria-selected") !== "true") tb.click(); });
    var b = V.el("button", "ec-vnclr", E.t("sel_clear")); b.type = "button";
    b.addEventListener("click", function () { sel = null; hlSlot = null; applyHL(); S.setHover(null); controls(); text(); showLink(); E.hset({ hl: null }); needOv = true; wake(); });
    linkEl.appendChild(a); linkEl.appendChild(document.createTextNode(" · ")); linkEl.appendChild(b);
  }
  function hover(ev) {
    var r = box.getBoundingClientRect(), c = S.pick(ev.clientX - r.left, ev.clientY - r.top);
    if (!c) { if (hov) { hideCard(); needOv = true; wake(); } return null; }
    var same = hov && hov.slot === c.slot && hov.plat === c.plat;
    hov = { slot: c.slot, plat: c.plat };
    if (!same) { S.setHover(c.slot, c.plat); needOv = true; wake(); }
    showCard(c, ev); return c;
  }

  // ---------------------------------------------------------------- gestures
  function gestures() {
    var down = null;
    box.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY, yaw: S.state.yaw, pitch: S.state.pitch, moved: false }; });
    window.addEventListener("pointerup", function () { setTimeout(function () { down = null; }, 0); });
    box.addEventListener("pointermove", function (e) {
      if (down && e.buttons) {
        var dx = e.clientX - down.x, dy = e.clientY - down.y;
        if (Math.abs(dx) + Math.abs(dy) > 5) { down.moved = true; dragged = true; }
        if (down.moved) { S.view({ yaw: Math.max(-1.3, Math.min(0.6, down.yaw - dx * 0.005)), pitch: Math.max(0.15, Math.min(1.35, down.pitch + dy * 0.004)) }, 0); hideCard(); needOv = true; wake(); return; }
      }
      if (e.pointerType !== "touch") hover(e);
    });
    box.addEventListener("pointerleave", function () { if (!down) { hideCard(); needOv = true; wake(); } });
    box.addEventListener("click", function (e) {
      if (down && down.moved) return;
      var r = box.getBoundingClientRect(), c = S.pick(e.clientX - r.left, e.clientY - r.top);
      if (!c) { hideCard(); return; }
      sel = c.slot; if (step === 4) { hlSlot = c.slot; applyHL(); controls(); text(); }
      E.setKw(c.slot); S.setHover(c.slot, c.plat); showCard(c, e); showLink(); needOv = true; wake();
    });
    box.addEventListener("wheel", function (e) {
      if (!(e.ctrlKey || e.metaKey)) return;   // a plain wheel scrolls the page
      e.preventDefault(); zoom(Math.exp(e.deltaY * 0.0015));
    }, { passive: false });
    box.addEventListener("dblclick", reset);
    var z = V.el("div", "ec-zoom");
    [["+", "zin", 1 / 1.2], ["−", "zout", 1.2], ["⟲", "reset", 0]].forEach(function (b) {
      var btn = V.el("button", "se-btn", b[0]); btn.type = "button"; btn.setAttribute("aria-label", E.t(b[1])); btn.title = E.t(b[1]); btn.dataset.k = b[1];
      btn.addEventListener("click", function () { if (!b[2]) reset(); else zoom(b[2]); }); z.appendChild(btn);
    });
    box.appendChild(z);
  }
  function zoom(f) { var d = S.home().dist; S.view({ dist: Math.max(d * 0.35, Math.min(d * 1.6, S.state.dist * f)) }, E.reduced() ? 0 : 250); needOv = true; wake(); }
  function reset() { dragged = false; S.fit(E.reduced() ? 0 : 600); needOv = true; wake(); }

  // ---------------------------------------------------------------- render loop (on demand)
  function frame(ts) {
    raf = 0; var dt = Math.min(0.05, (ts - last) / 1000); last = ts;
    if (!S || !renderer) return;
    if (benchOn) { S.view({ yaw: -0.58 + 0.25 * Math.sin(ts / 700) }, 0); S.dirty(); }
    var need = S.tick(dt, ts / 1000);
    var live = S.alive && seen && !document.hidden;   // the lights move: draw the stage, not the labels
    if (need || needOv || benchOn || live) { renderer.render(S.scene, S.camera); if (need || needOv || benchOn) overlay(); }
    if (need || benchOn || live) raf = requestAnimationFrame(frame);
  }
  function wake() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  E.vnHero.bench = function (ms) {
    return new Promise(function (ok) {
      var ds = [], t0 = performance.now(), p = t0; benchOn = 1; wake();
      (function f(t) { ds.push(t - p); p = t; if (t - t0 < ms) requestAnimationFrame(f); else { benchOn = 0; ds.shift(); ds.sort(function (a, b) { return a - b; }); ok({ median: ds[ds.length >> 1], p90: ds[Math.floor(ds.length * 0.9)], n: ds.length }); } })(t0);
    });
  };

  // ---------------------------------------------------------------- start, WebGL refused
  function drawFlat() { if (flat && V.flat) V.flat(flat, RD, { step: step, plat: plat, mode: step === 4 ? mode : step === 2 ? "band" : "term", hl: step === 4 ? hlSlot : null, theme: th(), meta: M }); }
  function noGL() {
    if (note) return;
    note = V.el("div", "ec-nogl se-text");
    var p = V.el("p", null, E.t("nogl")), b = V.el("button", "ec-retry", E.t("gl_retry")); b.type = "button";
    b.addEventListener("click", start); note.appendChild(p); note.appendChild(b); stage.appendChild(note);
    flat = V.el("div", "ec-flat"); stage.appendChild(flat); drawFlat(); setTimeout(start, 1500);
  }
  document.addEventListener("visibilitychange", function () { if (document.hidden) return; if (note) start(); else wake(); });
  function size() {
    if (!S || !renderer) return;
    var w = box.clientWidth, h = box.clientHeight, d = pr();
    renderer.setPixelRatio(d); renderer.setSize(w, h, false); ov.width = Math.round(w * d); ov.height = Math.round(h * d);
    S.resize(w, h, d); needOv = true; wake();
  }
  function start() {
    if (S || busy) return;
    if (!E.glOK()) { noGL(); return; }
    busy = true;
    E.three().then(function (THREE) {
      busy = false; if (S) return;
      if (note) { note.remove(); note = null; } if (flat) { flat.remove(); flat = null; }
      box = V.el("div", "ec-stagebox"); var cv = V.el("canvas", "ec-gl"); ov = V.el("canvas", "ec-ov"); box.appendChild(cv); box.appendChild(ov); stage.appendChild(box);
      renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true });
      renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.setClearColor(V.TH[th()].bg, 1);
      cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); var l = box.querySelector(".ec-lost"); if (l) l.hidden = false; });
      cv.addEventListener("webglcontextrestored", function () { var l = box.querySelector(".ec-lost"); if (l) l.hidden = true; needOv = true; S.dirty(); wake(); });
      S = E.scenes.vn(THREE, Object.assign({}, RD, { terms: M.slots.map(function (s) { return [s.label_en, s.label_vi]; }), vnd_per_usd: M.vnd_per_usd }), { theme: th(), few: !allRows, platform: plat === "lazada" ? "lazada" : "tiki" });
      var lost = V.el("p", "ec-lost se-text", E.t("lost")); lost.hidden = true; box.appendChild(lost);
      gestures(); box.setAttribute("role", "img"); box.setAttribute("aria-label", E.t("fig_alt", { n: M.slots.length }));
      if (window.ResizeObserver) new ResizeObserver(function () { size(); }).observe(box); else E.onWidth(size);
      S.setPlat(plat, 0); plat = S.plat; if (mode !== "term") S.setColour(mode);
      size(); go(step, true); S.setHL(step === 4 ? hlSlot : null); S.enter(); wake();
      if (window.IntersectionObserver) new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; if (seen) wake(); }).observe(box);   // only pauses the lights off screen
      V.load("points.json").then(function (p) { if (S) { S.setPoints(p); S.setLights(fx); wake(); } }).catch(E.warn);
    }).catch(function (e) { busy = false; E.warn(e); noGL(); });
  }
  E.onLang(function () {
    if (!M) return; controls(); text(); showLink(); needOv = true; drawFlat();
    if (box) { box.querySelectorAll(".ec-zoom button").forEach(function (b) { b.setAttribute("aria-label", E.t(b.dataset.k)); b.title = E.t(b.dataset.k); }); wake(); }
    if (note) { note.querySelector("p").textContent = E.t("nogl"); note.querySelector("button").textContent = E.t("gl_retry"); }
  });
  E.onWidth(function () { drawFlat(); });
  E.onTheme(function () { if (S) { S.setTheme(th()); renderer.setClearColor(V.TH[th()].bg, 1); needOv = true; wake(); } keyDraw(); drawFlat(); });

  Promise.all([V.meta(), V.load("ridges.json")]).then(function (r) {
    M = r[0]; RD = r[1];
    var st = +E.hget("st"), pf = E.hget("pf"), hl = E.hget("hl"), cb = E.hget("cb");
    allRows = E.hget("rw") === "all";
    step = st >= 2 && st <= 5 ? st - 1 : 0; plat = pf === "tiki" || pf === "lazada" ? pf : "both";
    hlSlot = hl != null && /^\d+$/.test(hl) && +hl < 33 ? +hl : null; sel = hlSlot; mode = MODES.indexOf(cb) > 0 ? cb : "term";
    stp = E.stepper({ host: tool, scope: hero, cur: step, steps: [0, 1, 2, 3, 4].map(function (k) { return { k: k, label: function () { return E.t("st" + (k + 1)); } }; }), onGo: function (k) { go(k); } });
    E.themeSwitch(tool); themeEl = tool.querySelector(".ec-theme");
    controls(); text(); showLink();
    E.whenSeen(hero, start);
  }).catch(function (e) { E.warn(e); hero.classList.add("ec-failed"); });
})();
