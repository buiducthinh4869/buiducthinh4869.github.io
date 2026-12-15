/* E-commerce atlas v2.1, overview hero part 3 of 4: "Five windows, one floor", chosen by the reader (R1: no scroll story).
   Steps (EC.stepper chips, arrow keys, Play): 1 Five platforms, 2 Shopify, 3 Etsy, 4 Amazon, 5 Lazada, 6 Tiki, 7 One floor,
   8 Explore. The stage is a normal block that scrolls away. One WebGL context (one canvas); every window is drawn into its
   own scissor viewport at the full device pixel ratio (cap 2.5) with the chapter's REAL scene in mini mode
   (EC.scenes.<key>(THREE, mini.json, {mini, theme, platform}), contract in AGENT_COMMON_E.md); scenes without setTheme / bg /
   labels still work (feature-detected). The windows themselves (frames, names, numbers, captions, buttons, labels) are HTML,
   ecom_ov_win.js. Step 7: the windows tip over onto the floor (CSS 3D on a snapshot of each window) while the camera moves,
   then the shared floor (ecom_ov_floor.js); step 8 explores one search term. Both themes (EC.themeSwitch in the toolbar).
   Fallbacks: no WebGL 2 -> note, still pictures in the windows (assets/ecom_thumbs) and the flat figure (ecom_ov_flat.js).
   Hash: kw=<slot>, ov=spread|disc, st=<step>. Every number comes from data/ecommerce/overview/*.json. */
(function () {
  "use strict";
  var E = window.EC, doc = document, MINI = E.ovMINI;
  E.add({
    st_1: "Five platforms", st_7: "One floor", st_8: "Explore",
    s0_head: "Five platforms, one question", s0_sub: "Every window runs a small live version of one chapter's opening figure. Click a window, or its button, to open that chapter; choose a step above, or press Play.",
    items_label: "items matching the {k} search terms",
    fold_head: "Same search, five platforms",
    fold_sub: "“{t}”: the widest spread ({w}) is {x} as wide as the narrowest ({n}). Each dot is one item; curves show where prices bunch.",
    ex_head: "Pick a search term", ex_sub: "Hover a row for its numbers; click a row to open that platform's chapter at this term. Drag to turn the floor.",
    axis: "price per item, US$ (log scale)", show: "Show", m_spread: "Spread", m_disc: "Discounts",
    zin: "Zoom in", zout: "Zoom out", reset: "Reset view", noref: "no reference price", few_cell: "not enough items",
    c_items: "Items", c_p10: "10th percentile", c_p50: "Median", c_p90: "90th percentile", c_spread: "Spread (p90 / p10)",
    c_disc: "Share discounted", c_depth: "Median discount", c_on: "On topic", c_median_only: "Median only (10 to 29 items)", c_click: "Click to open the chapter",
    key_pts: "one dot = one item", key_curve: "price curve", key_bar: "10th to 90th percentile", key_dot: "median",
    key_disc: "fill = share discounted, from fewer to more", stage_label: "Five platforms, one search term",
    key_win: "Each window is a live, reduced copy of the chapter's opening figure, with its effect: dots and lights are single listings, and only their prices are data."
  }, {
    st_1: "Năm nền tảng", st_7: "Một mặt sàn", st_8: "Khám phá",
    s0_head: "Năm nền tảng, một câu hỏi", s0_sub: "Mỗi ô chạy một bản nhỏ, sống động của hình mở đầu một chương. Bấm vào ô, hoặc nút của ô, để mở chương đó; chọn một bước ở trên, hoặc bấm Chạy.",
    items_label: "sản phẩm khớp với {k} từ khóa",
    fold_head: "Cùng một tìm kiếm, năm nền tảng",
    fold_sub: "“{t}”: độ phân tán rộng nhất ({w}) bằng {x} độ phân tán hẹp nhất ({n}). Mỗi chấm là một sản phẩm; đường cong cho thấy giá tụ ở đâu.",
    ex_head: "Chọn một từ khóa", ex_sub: "Rê chuột lên một hàng để xem số liệu; bấm để mở chương của nền tảng đó ở từ khóa này. Kéo để xoay mặt sàn.",
    axis: "giá mỗi sản phẩm, US$ (thang log)", show: "Hiển thị", m_spread: "Độ phân tán", m_disc: "Giảm giá",
    zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn", noref: "không có giá tham chiếu", few_cell: "chưa đủ sản phẩm",
    c_items: "Sản phẩm", c_p10: "Phân vị 10", c_p50: "Trung vị", c_p90: "Phân vị 90", c_spread: "Độ phân tán (p90 / p10)",
    c_disc: "Tỷ lệ giảm giá", c_depth: "Mức giảm trung vị", c_on: "Đúng chủ đề", c_median_only: "Chỉ có trung vị (10 đến 29 sản phẩm)", c_click: "Bấm để mở chương",
    key_pts: "một chấm = một sản phẩm", key_curve: "đường cong giá", key_bar: "phân vị 10 tới 90", key_dot: "trung vị",
    key_disc: "màu nền = tỷ lệ giảm giá, từ ít tới nhiều", stage_label: "Năm nền tảng, một từ khóa",
    key_win: "Mỗi ô là bản thu gọn đang chạy của hình mở đầu mỗi chương, kèm hiệu ứng của chương đó: mỗi chấm, mỗi đốm sáng là một sản phẩm, và chỉ vị trí theo giá là dữ liệu."
  });

  var H = E.ovHero = {};
  var root, pin, stage, barEl, bigEl, headEl, subEl, ctlEl, keyEl, labEl, zoomEl, noteHost, cvs, stepper;
  var meta, hero, PTS, THREE, renderer, floor, Wn, minis = {}, minisTh = {}, step = 1, slot = 0, mode = "spread", th = "light";
  var SW = 800, SH = 500, px = 1, needs = 3, full = true, running = false, tweens = [], dragging = null, visible = true, noGL = false;
  var FS = { f: 0 }, rsig = "", winsLive = true, frameNo = 0, tSec = 0, last = 0, lastNow = 0, lsig = "";
  var frames = window.__ovFrames = [];
  var plats = function () { return E.PLAT; };
  var narrow = function () { return window.innerWidth < 1000; };
  function slotRow(s) { return hero.slots[s]; }
  function cellsOf(s) { return hero.cells.filter(function (c) { return c.slot === s; }); }
  function slabel(s) { var r = slotRow(s); return E.vi() ? r.label_vi : r.label_en; }

  // ------------------------------------------------------------------ tweens
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function tw(obj, key, to, dur, delay) {
    tweens = tweens.filter(function (t) { return !(t.o === obj && t.k === key); });
    if (E.reduced() || !dur) { obj[key] = to; needs = 3; return; }
    tweens.push({ o: obj, k: key, a: obj[key], b: to, d: dur, t: -(delay || 0) }); kick();
  }
  function stepTweens(dt) {
    tweens = tweens.filter(function (t) {
      t.t += dt; if (t.t < 0) return true;
      var u = Math.min(1, t.t / t.d); t.o[t.k] = t.a + (t.b - t.a) * ease(u); return u < 1;
    });
  }

  // ------------------------------------------------------------------ text above the stage
  function texts() {
    var big = "", head = "", sub = "";
    if (step === 1) { big = E.int(meta.total_items); head = E.t("s0_head"); sub = E.t("items_label", { k: E.int(hero.slots.length) }) + ". " + E.t("s0_sub"); }
    else if (step <= 6) {
      var k = plats()[step - 2].k, h = E.ovHeadline(meta, k);
      head = h.big + " " + h.sentence; sub = h.rows.map(function (r) { return r[0] + ": " + r[1]; }).join(" · ");
    } else if (step === 7) {
      var r = slotRow(slot);
      big = r.ratio ? E.times(r.ratio) : "–"; head = E.t("fold_head");
      sub = r.ratio ? E.t("fold_sub", { t: slabel(slot), w: E.pname(r.widest), n: E.pname(r.narrowest), x: E.times(r.ratio) }) : "";
    } else {
      var r2 = slotRow(slot); big = r2.ratio ? E.times(r2.ratio) : "–"; head = E.t("ex_head") + ": " + slabel(slot); sub = E.t("ex_sub");
    }
    bigEl.textContent = big; bigEl.hidden = !big; headEl.textContent = head; subEl.textContent = sub;
    ctlEl.hidden = step !== 8; keyText();
  }
  function keyText() {
    keyEl.textContent = "";
    function item(cls, txt, col) { var s = doc.createElement("span"); s.className = "ov-ki " + cls; s.textContent = txt; if (col) s.style.setProperty("--pc", col); keyEl.appendChild(s); return s; }
    plats().forEach(function (p) { item("ec-pchip", E.pname(p.k), E.pcol(p.k, th)); });
    if (step < 7) { item("ov-k-txt", E.t("key_win")); return; }
    item("ov-k-pt", E.t("key_pts")); item("ov-k-curve", E.t("key_curve"));
    if (step >= 7) { item("ov-k-bar", E.t("key_bar")); item("ov-k-dot", E.t("key_dot")); }
    if (mode === "disc" && floor) {
      var s = item("ov-k-ramp", E.t("key_disc")); floor.ramp().forEach(function (c) { var i = doc.createElement("i"); i.style.background = c; s.insertBefore(i, s.firstChild); });
    }
  }

  // ------------------------------------------------------------------ steps
  function layoutNow() { if (Wn) Wn.apply(step, narrow()); full = true; needs = 3; }
  H.setStep = function (k) {
    if (k === step && H.ready) return;
    var prev = step; step = k; H.ready = true;
    pin.classList.toggle("is-floor", k >= 7); pin.classList.toggle("is-explore", k === 8);
    var S = floor ? floor.state : null;
    if (k >= 7 && prev < 7) {
      if (noGL) { Wn.apply(k, narrow()); Wn.hideAll(true); }
      else {
        Wn.apply(k, narrow()); settleWindows();
        if (E.reduced() || !H.started) { FS.f = 1; winsLive = false; Wn.setFold(1); }
        else { Wn.measure(); Wn.snapshot(cvs, px); winsLive = false; tw(FS, "f", 1, 1.1); }
      }
    } else if (k < 7 && prev >= 7) {
      FS.f = 0; tweens = tweens.filter(function (t) { return t.o !== FS; });
      Wn.hideAll(false); Wn.clearSnap(); Wn.setFold(0); Wn.apply(k, narrow()); winsLive = !noGL; full = true;
    } else if (k < 7) { Wn.apply(k, narrow()); full = true; }
    if (S) {
      if (k < 7) {
        tw(S, "floor", 0, 0.5); tw(S, "fold", 0, 0.6); tw(S, "rise", 0, 0.4); tw(S, "curve", 0, 0.4); tw(S, "bars", 0, 0.3);
        var F = floor.FRONT; tw(floor.cam, "pitch", F.pitch, 0.6); tw(floor.cam, "dist", F.dist, 0.6); tw(floor.cam, "yaw", 0, 0.6);
      } else {
        var first = prev < 7;
        tw(S, "floor", 1, 0.8, first ? 0.3 : 0); tw(S, "fold", 1, first ? 1.7 : 0.4, first ? 0.5 : 0); tw(S, "rise", 1, first ? 1.5 : 0.4, first ? 1.8 : 0);
        tw(S, "curve", 1, 1.0, first ? 2.8 : 0); tw(S, "bars", 1, 0.8, first ? 3.5 : 0);
        var HM = floor.HOME; tw(floor.cam, "pitch", HM.pitch, first ? 2.0 : 0.6); tw(floor.cam, "dist", HM.dist, first ? 2.0 : 0.6);
        if (k === 7) tw(floor.cam, "yaw", 0, 0.6);
      }
    }
    if (noGL && H.flat) H.flat.show(k >= 7);
    E.hset({ st: k === 1 ? null : k });
    texts(); needs = 3; kick();
  };
  // draw the windows once, now, so a snapshot of them can be taken
  function settleWindows() { if (renderer && THREE) { sizeStage(); full = true; draw(0.016, true); } }

  // ------------------------------------------------------------------ term (slot) and mode
  function decode(buf) {
    var n = meta.points.n, off = 3 * n + (3 * n) % 2;
    var p = new Uint8Array(buf, 0, n), s = new Uint8Array(buf, n, n), r = new Uint8Array(buf, 2 * n, n), lp = new Int16Array(buf.slice(off, off + 2 * n));
    var by = {};
    for (var i = 0; i < n; i++) { var k = s[i] + ":" + p[i]; if (!by[k]) by[k] = { lp: [], r: [] }; by[k].lp.push(lp[i] / 1000); by[k].r.push(r[i]); }
    return by;
  }
  function ptsOf(s) { var o = {}; plats().forEach(function (p, pi) { var b = PTS[s + ":" + pi]; if (b) o[p.k] = b; }); return o; }
  H.setSlot = function (s, write) {
    slot = s;
    if (floor) floor.setSlot(s, cellsOf(s), ptsOf(s), hero.grid);
    if (write) E.setKw(s);
    if (H.sel) H.sel.set(s);
    if (floor && step >= 7 && !E.reduced()) { floor.state.rise = 0; floor.state.fold = 1; tw(floor.state, "rise", 1, 0.9); }
    texts(); lsig = ""; needs = 3; kick();
    if (flatObj) flatObj.set(slot, mode);
  };
  H.setMode = function (m) {
    mode = m; if (floor) floor.setMode(m);
    E.hset({ ov: m === "spread" ? null : m });
    if (H.segBtns) H.segBtns.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-m") === m ? "true" : "false"); });
    keyText(); needs = 3; kick();
    if (flatObj) flatObj.set(slot, mode);
  };
  var flatObj = null;

  // ------------------------------------------------------------------ controls of the explore step
  function controls() {
    ctlEl.textContent = "";
    var row = doc.createElement("div"); row.className = "ec-crow";
    var opts = hero.slots.map(function (r) { return { slot: r.slot, label_en: r.label_en, label_vi: r.label_vi, ok: r.ok, why_en: "fewer than 3 platforms with 30 items", why_vi: "dưới 3 nền tảng có 30 sản phẩm" }; });
    H.sel = E.slotSelect(row, opts, slot, function (v) { H.setSlot(v, false); });
    var seg = doc.createElement("span"); seg.className = "ec-seg";
    var sl = doc.createElement("span"); sl.className = "ec-seg-l"; seg.appendChild(sl);
    var g = doc.createElement("span"); g.className = "se-seg"; H.segBtns = [];
    ["spread", "disc"].forEach(function (m) {
      var b = doc.createElement("button"); b.type = "button"; b.setAttribute("data-m", m);
      b.addEventListener("click", function () { H.setMode(m); }); g.appendChild(b); H.segBtns.push(b);
    });
    seg.appendChild(g); row.appendChild(seg); ctlEl.appendChild(row);
    function txt() { sl.textContent = E.t("show"); H.segBtns[0].textContent = E.t("m_spread"); H.segBtns[1].textContent = E.t("m_disc"); }
    txt(); E.onLang(txt); H.setMode(mode);
  }
  function zoomBtns() {
    zoomEl = doc.createElement("div"); zoomEl.className = "ov-zoom";
    [["+", "zin", 0.87], ["−", "zout", 1.15], ["⟲", "reset", 0]].forEach(function (b) {
      var x = doc.createElement("button"); x.type = "button"; x.className = "se-btn"; x.textContent = b[0];
      function lab() { x.setAttribute("aria-label", E.t(b[1])); x.title = E.t(b[1]); } lab(); E.onLang(lab);
      x.addEventListener("click", function () { if (!floor) return; if (b[2]) floor.zoom(b[2]); else floor.home(); needs = 3; kick(); });
      zoomEl.appendChild(x);
    });
    stage.appendChild(zoomEl);
  }

  // ------------------------------------------------------------------ pointer on the floor: drag to turn, hover card, click
  function pointer() {
    stage.addEventListener("pointerdown", function (e) { if (step !== 8 || !floor) return; if (e.target.closest && e.target.closest(".ov-zoom")) return; dragging = { x: e.clientX, y: e.clientY, moved: 0 }; });
    window.addEventListener("pointerup", function () { dragging = null; });
    stage.addEventListener("pointermove", function (e) {
      if (step < 7 || !floor) return;
      var b = stage.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top;
      if (dragging && e.buttons) {
        var dx = e.clientX - dragging.x, dy = e.clientY - dragging.y; dragging.moved += Math.abs(dx) + Math.abs(dy);
        dragging.x = e.clientX; dragging.y = e.clientY; floor.turn(dx, dy); needs = 3; kick(); E.hideCard(); return;
      }
      var pi = floor.pick(mx, my, SW, SH);
      if (pi !== floor.hl) { floor.hl = pi; needs = 3; kick(); }
      if (pi < 0) { E.hideCard(); stage.style.cursor = step === 8 ? "grab" : ""; return; }
      stage.style.cursor = "pointer"; card(pi, e.clientX, e.clientY);
    });
    stage.addEventListener("pointerleave", function () { if (floor) floor.hl = -1; E.hideCard(); needs = 3; kick(); });
    stage.addEventListener("click", function (e) {
      if (step < 7 || !floor || (dragging && dragging.moved > 6)) return;
      var b = stage.getBoundingClientRect(), pi = floor.pick(e.clientX - b.left, e.clientY - b.top, SW, SH);
      if (pi >= 0) location.href = E.chPage(plats()[pi].ch) + "#kw=" + slot;
    });
    stage.addEventListener("dblclick", function () { if (step === 8 && floor) { floor.home(); needs = 3; kick(); } });
  }
  function card(pi, x, y) {
    var p = plats()[pi], c = floor.rows[pi] && floor.rows[pi].cell, r = slotRow(slot), rows = [];
    rows.push(r.label_en + " · " + r.label_vi);
    if (!c || c.status === "out" || c.status === "few") rows.push(E.t("few_cell") + (c && c.n ? " (" + E.int(c.n) + ")" : ""));
    else {
      rows.push([E.t("c_items"), E.int(c.n)]);
      if (c.status === "median") { rows.push([E.t("c_p50"), E.usd(c.p50)]); rows.push(E.t("c_median_only")); }
      else rows.push([E.t("c_p10"), E.usd(c.p10)], [E.t("c_p50"), E.usd(c.p50)], [E.t("c_p90"), E.usd(c.p90)], [E.t("c_spread"), E.times(c.spread)]);
      if (p.k === "etsy") rows.push([E.t("c_disc"), E.t("noref")]);
      else if (c.disc_share != null) { rows.push([E.t("c_disc"), E.pct(c.disc_share)]); if (c.depth_p50 != null) rows.push([E.t("c_depth"), E.pct(c.depth_p50)]); }
      if (c.on_share != null) rows.push([E.t("c_on"), E.pct(c.on_share)]);
      rows.push(E.t("c_click"));
    }
    E.card(x, y, E.pname(p.k), rows, E.pcol(p.k, th));
  }

  // ------------------------------------------------------------------ floor labels (HTML), rebuilt only when the view changes
  function floorLabels() {
    var S = floor.state, op = S.floor < 0.3 ? 0 : Math.min(1, (S.floor - 0.3) / 0.5);
    labEl.style.opacity = String(op);
    if (op <= 0) { if (labEl.firstChild) labEl.textContent = ""; lsig = ""; return; }
    var c = floor.cam, sig = [SW, SH, c.yaw.toFixed(3), c.pitch.toFixed(3), c.dist.toFixed(2), slot, E.lang(), th, S.bars > 0.4 ? 1 : 0, S.curve > 0.5 ? 1 : 0].join("|");
    if (sig === lsig) return; lsig = sig;
    labEl.textContent = "";
    var ph = SW < 600;
    function span(cls, txt, x, y, tr) { var d = doc.createElement("span"); d.className = cls; d.textContent = txt; d.style.left = x + "px"; d.style.top = y + "px"; if (tr) d.style.transform = tr; labEl.appendChild(d); return d; }
    plats().forEach(function (p, pi) {
      var row = floor.rows[pi], z = E.ovRowZ(pi), a = floor.project(E.ovX(-0.5), 0, z, SW, SH);
      var d = span("ov-rl ec-pchip", E.pname(p.k), 0, a.y - 9); d.style.setProperty("--pc", E.pcol(p.k, th)); d.style.left = Math.max(4, a.x - 8 - (d.offsetWidth || 54)) + "px";
      var cc = row && row.cell;
      if (S.bars > 0.4 || (cc && cc.status !== "full" && S.curve > 0.5)) {
        var b = floor.project(E.ovX(4.2), 0, z, SW, SH);
        span("ov-sl", !cc || cc.status === "few" || cc.status === "out" ? E.t("few_cell") : cc.status === "median" ? E.t("median_only") : (ph ? "" : E.pname(p.k) + " · ") + E.times(cc.spread), Math.min(SW - 70, b.x + 6), b.y - 9);
      }
    });
    E.OV_TICKS.forEach(function (t) { var q = floor.project(E.ovX(t), 0, E.ovRowZ(4) + 0.9, SW, SH); span("ov-tick", E.usd(Math.pow(10, t), 0), q.x, q.y + 4, "translateX(-50%)"); });
    var q2 = floor.project(E.ovX(1.85), 0, E.ovRowZ(4) + 0.9, SW, SH); span("ov-axis", E.t("axis"), q2.x, q2.y + 24, "translateX(-50%)");
  }

  // ------------------------------------------------------------------ render loop (one context; scissor windows)
  function kick() { if (!running && renderer && visible) { running = true; last = performance.now(); lastNow = 0; requestAnimationFrame(loop); } }
  function bgOf(w) { var m = minis[w.k], h = m && m.bg ? m.bg() : null; return h || (th === "dark" ? "#0b1620" : "#faf9f5"); }
  function loop(now) {
    if (!visible) { running = false; return; }
    var dt = Math.min(0.05, (now - last) / 1000); last = now; tSec += dt;
    stepTweens(dt);
    var anim = tweens.length > 0;
    if (FS.f > 0.001 || Wn.wasFolded) { Wn.setFold(FS.f); Wn.wasFolded = FS.f > 0.001; }
    if (FS.f < 0.001 && step < 7 && !winsLive && !noGL) { winsLive = true; full = true; Wn.clearSnap(); }
    var t0 = performance.now(), any = draw(dt, false);
    var dur = performance.now() - t0;
    if (lastNow && now - lastNow < 400 && (any || anim || needs > 0)) frames.push(now - lastNow);
    lastNow = now; if (frames.length > 600) frames.shift();
    needs = Math.max(0, needs - 1);
    // while the windows are live the loop keeps going (cheap when nothing is due): a strip scrolled sideways moves its
    // windows, and draw() notices the new boxes without any scroll listener (R1)
    var keep = winsLive && !noGL && step < 7;
    if (anim || any || needs > 0 || keep) requestAnimationFrame(loop); else { running = false; lastNow = 0; }
    void dur;
  }
  // returns true while a scene still asks for frames
  function draw(dt, once) {
    if (!renderer) return false;
    var any = false, floorOn = floor && floor.state.floor > 0.01;
    renderer.setScissorTest(false);
    if (winsLive && Wn) {
      Wn.measure();
      var sig = Wn.wins.map(function (w) { var r = w.r, c = w.clip; return r && c ? [r.x, r.y, r.w, r.h, c.x, c.w].map(Math.round).join(",") : "-"; }).join(";");
      if (sig !== rsig) { rsig = sig; full = true; }
    }
    if (full || floorOn || !winsLive) { renderer.setClearColor(0x000000, 0); renderer.clear(); }
    if (winsLive && Wn) {
      renderer.setScissorTest(true); frameNo++;
      Wn.wins.forEach(function (w) {
        var m = minis[w.k], r = w.r, c = w.clip;
        if (!r || !c || r.w < 4 || r.h < 4) return;
        w.acc = (w.acc || 0) + dt;
        // the focused window every frame; the five windows of step 1 every 2nd frame (staggered); thumbnails every 3rd
        var big = w.role !== "thumb", due = full || once || w.role === "big" || (w.role === "row" ? frameNo % 2 === w.i % 2 : frameNo % 3 === w.i % 3);
        if (!m) return;
        if (!due) { any = true; return; }
        var ww = Math.round(r.w), hh = Math.round(r.h);
        if (m._w !== ww || m._h !== hh) { m.resize(ww, hh); m._w = ww; m._h = hh; w.force = true; try { E.ovFit(THREE, m, ww, hh); } catch (e) { E.warn(e); } }
        var need = E.reduced() ? (w.force ? true : false) : m.tick(w.acc, tSec); w.acc = 0;
        if (need === false && !full && !w.force) return;
        w.force = false; if (need !== false && !E.reduced()) any = true;
        var bg = bgOf(w);
        renderer.setViewport(r.x, SH - (r.y + r.h), r.w, r.h);
        renderer.setScissor(c.x, SH - (c.y + c.h), c.w, c.h);
        renderer.setClearColor(new THREE.Color(bg), 1); renderer.clear();
        renderer.render(m.scene, m.camera);
        if (w.bgSet !== bg) { w.bgSet = bg; Wn.setBg(w, bg); }
        if (m.labels && big) { try { Wn.setLabels(w, m.labels(), bg); } catch (e) { /* a scene's labels must never stop the frame */ } } else if (w.sig) Wn.setLabels(w, null, bg);
      });
      renderer.setScissorTest(false);
      full = false;
    }
    if (floorOn) {
      renderer.setViewport(0, 0, SW, SH); floor.place(); floor.apply(); renderer.render(floor.scene, floor.camera);
    }
    if (floor) floorLabels();
    return any;
  }
  function sizeStage() {
    var b = stage.getBoundingClientRect(); SW = Math.max(200, b.width); SH = Math.max(200, b.height);
    px = Math.min(2.5, window.devicePixelRatio || 1);
    if (renderer) { renderer.setPixelRatio(px); renderer.setSize(SW, SH, false); }
    if (floor) floor.resize(SW, SH, px);
  }
  function resize() {
    sizeStage();
    if (Wn) Wn.apply(step, narrow());
    full = true; lsig = ""; needs = 3; kick();
  }

  // ------------------------------------------------------------------ minis (the chapters' real scenes, reduced mode)
  function mkMini(k, d) {
    var ch = MINI[k], f = E.scenes && E.scenes[ch];
    if (!f) return null;
    var m = f(THREE, d, { mini: true, theme: th, dark: th === "dark", platform: ch === "vn" ? k : undefined });
    m.tick(0, 0); minisTh[k] = th;
    if (m.setTheme) m.setTheme(th);
    return m;
  }
  var miniData = {};
  // QA: cost of one window, ms per frame (gl.finish after each render), for qa_e_ov.py
  H.minis = minis;
  H.cost = function (n) {
    var out = {}, gl = renderer && renderer.getContext();
    if (!gl) return out;
    Wn.wins.forEach(function (w) {
      var m = minis[w.k], r = w.r; if (!m || !r) return;
      var t0 = performance.now();
      for (var i = 0; i < (n || 10); i++) { m.tick(0.016, tSec + i * 0.016); renderer.setViewport(r.x, SH - (r.y + r.h), r.w, r.h); renderer.render(m.scene, m.camera); gl.finish(); }
      out[w.k] = +((performance.now() - t0) / (n || 10)).toFixed(1);
    });
    full = true; needs = 3; kick();
    return out;
  };
  function loadMinis() {
    Object.keys(MINI).forEach(function (k) {
      var ch = MINI[k];
      E.data("overview", "mini/" + ch + ".json").then(function (d) {
        return ch === "etsy" ? etsyPts(d) : d;
      }).then(function (d) {
        miniData[k] = d;
        try { minis[k] = mkMini(k, d); if (minis[k]) minis[k]._w = 0; } catch (e) { E.warn(e); }
        full = true; needs = 3; kick();
        if (ch === "vn" && minis[k]) E.data("vn", "points.json").then(function (p) {   // the lights of the chapter (ecom_vn_lights.js)
          if (minis[k] && minis[k].setPoints) { minis[k].setPoints(p); minis[k]._w = 0; needs = 3; kick(); }
        }).catch(E.warn);
      }).catch(E.warn);
    });
  }
  // the listings of the window's five terms, from the chapter's points.bin (u8 term | u8 country | u8 rand | pad | i16 log10 price);
  // without them the window shows the ridges alone
  function etsyPts(d) {
    return Promise.all([E.data("etsy", "meta.json"), E.data("etsy", "terms.json"), E.data("etsy", "points.bin")]).then(function (a) {
      var n = a[0].points.n, buf = a[2], off = 3 * n + n % 2, T = new Uint8Array(buf, 0, n), C = new Uint8Array(buf, n, n), R = new Uint8Array(buf, 2 * n, n), L = new Int16Array(buf.slice(off, off + 2 * n)), map = {}, ix = [], i;
      d.terms.forEach(function (t, j) { a[1].forEach(function (q, m) { if (q.id === t.id) map[m] = j; }); });
      for (i = 0; i < n; i++) if (map[T[i]] != null) ix.push(i);
      d.P = { n: ix.length, scale: a[0].points.logp_scale, term: ix.map(function (j) { return map[T[j]]; }), country: ix.map(function (j) { return C[j]; }), rand: ix.map(function (j) { return R[j]; }), lp: ix.map(function (j) { return L[j]; }) };
      return d;
    }).catch(function (e) { E.warn(e); return d; });
  }
  function onTheme() {
    th = E.theme();
    if (Wn) { Wn.setTheme(th); if (noGL) Wn.pictures(true); }
    if (floor) floor.setTheme(th);
    Object.keys(minis).forEach(function (k) {
      var m = minis[k]; if (!m) return;
      try {
        if (m.setTheme) { m.setTheme(th); minisTh[k] = th; }
        else { if (m.dispose) m.dispose(); minis[k] = mkMini(k, miniData[k]); if (minis[k]) minis[k]._w = 0; }
        Wn.wins.forEach(function (w) { w.bgSet = null; w.force = true; w.sig = ""; });
      } catch (e) { E.warn(e); }
    });
    if (flatObj) flatObj.draw();
    keyText(); lsig = ""; full = true; needs = 3; kick();
  }

  // ------------------------------------------------------------------ start
  H.init = function () {
    root = doc.getElementById("ov-hero"); if (!root) return;
    pin = root.querySelector(".ov-pin"); stage = root.querySelector(".ov-stage"); barEl = root.querySelector(".ov-bar"); noteHost = root.querySelector(".ov-text");
    bigEl = root.querySelector(".ec-big"); headEl = root.querySelector(".ec-head"); subEl = root.querySelector(".ec-sub");
    ctlEl = root.querySelector(".ec-ctl"); keyEl = root.querySelector(".ec-key");
    stage.setAttribute("aria-label", E.t("stage_label"));
    Promise.all([E.data("overview", "meta.json"), E.data("overview", "hero.json"), E.data("overview", "points.bin")]).then(function (a) {
      meta = a[0]; hero = a[1]; PTS = decode(a[2]); H.meta = meta; H.hero = hero; th = E.theme();
      E.facts(meta); E.onLang(function () { E.facts(meta); });
      var k = E.kw(); slot = k != null && hero.slots[k] && hero.slots[k].ok ? k : meta.default_slot;
      mode = E.hget("ov") === "disc" ? "disc" : "spread";
      var s0 = +E.hget("st"); step = s0 >= 1 && s0 <= 8 ? s0 : 1;
      build();
      E.onLang(function () { texts(); Wn.texts(); lsig = ""; needs = 3; kick(); });
      E.onHash(function () { Wn.hrefs(); });
      E.onTheme(onTheme);
      if (!E.glOK()) { flat(); return; }
      start();
    }).catch(function (e) { E.warn(e); bigEl.textContent = ""; headEl.textContent = E.t("fail"); });
  };
  function build() {
    Wn = E.ovWins(stage, { meta: meta, theme: th, onThumb: function (k) { var i = plats().map(function (p) { return p.k; }).indexOf(k); stepper.stop(); stepper.set(i + 2); H.setStep(i + 2); } });
    var steps = [1, 2, 3, 4, 5, 6, 7, 8].map(function (n) { return { k: n, label: function () { return n === 1 || n >= 7 ? E.t("st_" + n) : E.pname(plats()[n - 2].k); } }; });
    stepper = E.stepper({ host: barEl, scope: pin, steps: steps, cur: step, onGo: function (k) { H.setStep(k); } });
    E.themeSwitch(barEl);
    controls();
    Wn.apply(step, narrow()); Wn.texts();
    pin.classList.toggle("is-floor", step >= 7); pin.classList.toggle("is-explore", step === 8);
    texts();
    if (window.ResizeObserver) { var lastH = 0, lastW = 0; new ResizeObserver(function () { var h = stage.clientHeight, w = stage.clientWidth; if (Math.abs(h - lastH) > 1 || Math.abs(w - lastW) > 1) { lastH = h; lastW = w; if (renderer || noGL) resize(); } }).observe(stage); }
    E.onWidth(function () { resize(); });
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) { full = true; needs = 3; kick(); } }, { rootMargin: "100px" }).observe(stage);
  }
  function flat() {
    noGL = true; root.classList.add("ov-noflat3d");
    E.glNote(noteHost, function () { root.classList.remove("ov-noflat3d"); noGL = false; Wn.pictures(false); Wn.hideAll(false); if (H.flat) H.flat.el.remove(), H.flat = null, flatObj = null; start(); });
    Wn.pictures(true);
    if (E.ovFlat) { var f = E.ovFlat(stage, meta, hero, slot, mode); H.flat = f; flatObj = f; }
    if (H.flat) H.flat.show(step >= 7);
    if (step >= 7) Wn.hideAll(true);
    H.ready = true; texts();
  }
  function start() {
    E.three().then(function (T) {
      THREE = T;
      cvs = doc.createElement("canvas"); cvs.className = "ov-gl"; stage.insertBefore(cvs, stage.firstChild);
      labEl = doc.createElement("div"); labEl.className = "ov-labels"; stage.appendChild(labEl);
      try { renderer = new THREE.WebGLRenderer({ canvas: cvs, antialias: true, alpha: true, preserveDrawingBuffer: true }); } catch (e) { E.warn(e); cvs.remove(); labEl.remove(); flat(); return; }
      // colour management off, as in every chapter hero: hex colours are drawn as they are, so a window matches its chapter
      THREE.ColorManagement.enabled = false; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
      renderer.autoClear = false;
      cvs.addEventListener("webglcontextlost", function (e) { e.preventDefault(); running = false; });
      cvs.addEventListener("webglcontextrestored", function () { full = true; needs = 3; kick(); });
      floor = E.ovFloor(THREE, { theme: th }); H.floor = floor;
      zoomBtns(); pointer();
      sizeStage();
      floor.setSlot(slot, cellsOf(slot), ptsOf(slot), hero.grid); floor.setMode(mode);
      floor.cam.pitch = floor.FRONT.pitch; floor.cam.dist = floor.FRONT.dist;
      loadMinis();
      var s = step; step = 0; H.ready = false; winsLive = s < 7; H.started = false;
      H.setStep(s); H.started = true;
      kick();
    }).catch(function (e) { E.warn(e); flat(); });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", H.init); else H.init();
})();
