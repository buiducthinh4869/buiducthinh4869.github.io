/* E-commerce atlas, chapter "Tiki and Lazada": the three.js scene of the hero (EC.scenes.vn), v2.1.
   3D price ridges in the Etsy style: rows in depth = the 33 search terms sorted by Tiki median price (cheapest in front),
   price runs left to right on a log US$ axis (VND ticks in a second row), height = density of items. Near-opaque fills drawn
   back to front, bright edges (ribbons, so they stay visible at every pixel ratio), drag to turn (the page owns the gestures).
   Platform: "tiki" | "lazada" | "both" (in Both every row has two thin ridges, Lazada behind Tiki, solid Tiki edge, dashed Lazada edge; Lazada hollow beside Tiki).
   Steps 0..4: original prices (ghost ridge), the drop (original -> selling density morph, floor arrows), depth (stacked
   bands), what sells (third ridge: selling density weighted by units sold), explore (colour by term, depth, seller type, origin).
   Contract (no renderer here): EC.scenes.vn(THREE, data, {mini, theme, platform}) -> {scene, camera, resize(w, h, pr),
   tick(dt, t), setStep(k, now), setBright(b), pick(x, y), setTheme(k), bg(), labels(), dispose()} plus the hero's controls
   (setPlat, setColour, setHL, view, home, project, hit, cell). data = ridges.json (+ terms) or mini.json (platform = opts.platform).
   x and y of pick/labels are CSS pixels inside the viewport. tick returns true while a new frame is wanted. */
(function () {
  "use strict";
  var E = window.EC = window.EC || {}, V = window.VN = window.VN || {};
  E.scenes = E.scenes || {};
  E.add({
    sc_items: "Items", sc_orig: "Median original price", sc_sell: "Median selling price", sc_disc: "Share discounted", sc_depth: "Median discount depth",
    sc_sold: "Median sold", sc_ss: "Items showing sales", sc_ub: "Units sold below the term median", sc_kw: "Vietnamese search word", sc_kw_en: "English search term", sc_end: "each row: Tiki in front, Lazada behind", sc_few: "not enough items",
    sc_med: "Fewer than 30 items: medians only", sc_round: "Lazada counts are rounded (for example 1.1K); sales are cumulative.",
    sc_ess: "Sales are uneven: the sold-weighted curve rests on about {n} items.", sc_none: "no gap", sc_vnd: "VND", sc_axis: "price in US$ (log scale) →",
    sc_link: "Seller insights for {t} ↓", sc_kd0: "Other seller", sc_kd1: "Official store", sc_kd2: "Trusted store"
  }, {
    sc_items: "Sản phẩm", sc_orig: "Giá gốc trung vị", sc_sell: "Giá bán trung vị", sc_disc: "Tỷ lệ giảm giá", sc_depth: "Mức giảm trung vị",
    sc_sold: "Số đã bán trung vị", sc_ss: "Sản phẩm có hiển thị số đã bán", sc_ub: "Số lượng bán ở giá dưới trung vị của từ khóa", sc_kw: "Từ khóa tiếng Việt", sc_kw_en: "Từ khóa tiếng Anh", sc_end: "mỗi hàng: Tiki ở trước, Lazada ở sau", sc_few: "chưa đủ sản phẩm",
    sc_med: "Dưới 30 sản phẩm: chỉ có trung vị", sc_round: "Số của Lazada được làm tròn (ví dụ 1,1K); số đã bán là tích lũy.",
    sc_ess: "Doanh số không đều: đường cong theo số đã bán dựa trên khoảng {n} sản phẩm.", sc_none: "không chênh", sc_vnd: "đồng", sc_axis: "giá bằng US$ (thang log) →",
    sc_link: "Góc nhìn người bán cho {t} ↓", sc_kd0: "Người bán khác", sc_kd1: "Gian hàng chính hãng", sc_kd2: "Gian hàng tin cậy"
  });
  var W = 6, H0 = 2.3, REF = 2.2, CAP = 4.3, NR = 33, FOV = 28, LW = 0.03;
  function ease(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  var mctx = null;
  function tw(text, size, wt) {   // text width in CSS px (cached canvas)
    if (!mctx) mctx = document.createElement("canvas").getContext("2d");
    mctx.font = (wt || "") + " " + size + "px 'Be Vietnam Pro', system-ui, sans-serif";
    return mctx.measureText(text).width;
  }

  E.scenes.vn = function (THREE, data, opts) {
    opts = opts || {};
    THREE.ColorManagement.enabled = false;
    var mini = !!opts.mini, theme = opts.dark ? "dark" : (opts.theme || (E.theme ? E.theme() : "light")), TH = V.TH;
    var G = data.grid, NG = G.n, G0 = G.lo, G1 = G.lo + G.step * (NG - 1), order = data.order, terms = data.terms || [], rate = data.vnd_per_usd || 25800;
    var XS = new Float32Array(NG), i, j, k;
    for (i = 0; i < NG; i++) XS[i] = (G0 + G.step * i - G0) / (G1 - G0) * 2 * W - W;
    function X(lp) { return (lp - G0) / (G1 - G0) * 2 * W - W; }
    function Y(v) { return CAP * Math.tanh(v / CAP); }
    var HS = H0 / REF;
    var rank = {}; order.forEach(function (s, r) { rank[s] = r; });
    var PLS = mini ? [opts.platform === "lazada" ? "lazada" : "tiki"] : ["lazada", "tiki"];

    // ---------------------------------------------------------------- scene, state
    var scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(FOV, 1.6, 0.1, 300);
    var vw = 600, vh = 400, bright = 1, step = 0, mode = "term", plat = mini ? PLS[0] : "both", hl = null, hov = null, lifted = null;
    var st = { morph: 0, solid: 0, ghost: 0, split: 0, wt: 0, arrow: 0, med: 0, rise: 1, yaw: -0.58, pitch: 0.5, dist: 34, tx: 0, ty: 0.6, tz: 0 };
    // few (chapter hero, both the default; Thinh, 2026-12-16: 33 rows at once were too dense): only every FEW-th term in the order
    // of the Tiki median, plus the chosen term, with rows further apart; setFew(false) brings back all 33
    var few = opts.few !== false, FEW = 3;
    function inFew(o) { return !few || o.r % FEW === 0 || o.slot === hl; }
    var moved = false, dirty = true, tws = [], t0 = null, lastT = 0, sp = 0.5, still = false;
    function to(o, ms, delay, fn) {
      for (var key in o) {
        tws = tws.filter(function (x) { return x.k !== key; });
        if (!ms || E.reduced()) { st[key] = o[key]; continue; }
        tws.push({ k: key, a: st[key], b: o[key], t: -(delay || 0) / 1000, d: ms / 1000, f: fn || ease });
      }
      dirty = true;
    }

    // ---------------------------------------------------------------- cells
    function dec(l, m) {   // {q} or {m, q} -> Float32Array density
      var s = atob(l.q), d = new Float32Array(s.length), mm = l.m || m;
      for (var a = 0; a < s.length; a++) d[a] = s.charCodeAt(a) / 255 * mm;
      return d;
    }
    var cells = [], byKey = {};
    var cols = {};
    function palette(th) { return cols[th] || (cols[th] = V.termCols(th, NR)); }
    PLS.forEach(function (p) {
      data.plat[p].cells.forEach(function (c, slot) {
        var o = { p: p, slot: slot, c: c, r: rank[slot], z: 0, zT: 0, a: 0, aT: 0, hs: 0.6, hsT: 0.6, lift: 0, liftT: 0, full: c.st === "full", med: c.st !== "few" && c.p50 != null };
        if (o.full) {
          o.dO = dec(c.o), o.dS = dec(c.s), o.dW = c.w ? dec(c.w) : null;
          o.stack = {};
          ["bd", "kd", "og"].forEach(function (key) { if (c[key]) o.stack[key] = c[key].map(function (l) { return dec(l, c.s.m); }); });
        }
        o.hKey = ""; o.hold = null;
        cells.push(o); byKey[p + slot] = o;
      });
    });

    var root = new THREE.Group(); scene.add(root);
    var geos = [], mats = [];
    function mat(m) { mats.push(m); return m; }
    var stripIdx = []; for (i = 0; i < NG - 1; i++) stripIdx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
    function stripGeo(layers) {
      var g = new THREE.BufferGeometry(), idx = [];
      for (var q = 0; q < layers; q++) stripIdx.forEach(function (v) { idx.push(v + q * NG * 2); });
      g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(layers * NG * 6), 3)); g.setIndex(idx); geos.push(g); return g;
    }
    function ribGeo(dash) {
      var g = new THREE.BufferGeometry(), idx = [];
      for (var a = 0; a < NG - 1; a++) if (!dash || a % 6 < 4) idx.push(2 * a, 2 * a + 1, 2 * a + 2, 2 * a + 1, 2 * a + 3, 2 * a + 2);
      g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(NG * 6), 3)); g.setIndex(idx); geos.push(g); return g;
    }
    function setStrip(g, layer, lo, hi, z) {   // layer strip between curves lo and hi (arrays or null = floor)
      var a = g.attributes.position.array, o = layer * NG * 6;
      for (var q = 0; q < NG; q++) { a[o + 6 * q] = XS[q]; a[o + 6 * q + 1] = lo ? lo[q] : 0; a[o + 6 * q + 2] = z; a[o + 6 * q + 3] = XS[q]; a[o + 6 * q + 4] = hi[q]; a[o + 6 * q + 5] = z; }
      g.attributes.position.needsUpdate = true;
    }
    function setRib(g, ys, z, w, trim) {   // trim: no edge where the curve lies on the floor (the thin floor line stays)
      var a = g.attributes.position.array, w0 = w;
      for (var q = 0; q < NG; q++) {
        if (trim) w = w0 * cl((ys[q] - 0.012) / 0.02, 0, 1);
        var q0 = q ? q - 1 : 0, q1 = q < NG - 1 ? q + 1 : q, dx = XS[q1] - XS[q0], dy = ys[q1] - ys[q0], l = Math.hypot(dx, dy) || 1, nx = -dy / l * w / 2, ny = dx / l * w / 2;
        a[6 * q] = XS[q] + nx; a[6 * q + 1] = ys[q] + ny; a[6 * q + 2] = z; a[6 * q + 3] = XS[q] - nx; a[6 * q + 4] = ys[q] - ny; a[6 * q + 5] = z;
      }
      g.attributes.position.needsUpdate = true;
    }
    function fillMat() { return mat(new THREE.MeshBasicMaterial({ color: 0x888888, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); }
    function ribMat() { return mat(new THREE.MeshBasicMaterial({ color: 0x888888, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); }
    cells.forEach(function (o) {
      var g = new THREE.Group(); o.g = g; root.add(g);
      if (!o.full) {
        if (o.med) {
          var cg = new THREE.CircleGeometry(0.09, 20); cg.rotateX(-Math.PI / 2); geos.push(cg);
          o.dot = new THREE.Mesh(cg, ribMat()); o.dot.renderOrder = 4; o.dot.material.depthTest = false; g.add(o.dot);
        }
        return;
      }
      o.fill = new THREE.Mesh(stripGeo(1), fillMat()); o.fill.renderOrder = 1;
      o.line = new THREE.Mesh(ribGeo(o.p === "lazada" && !mini), ribMat()); o.line.renderOrder = 3;
      o.ghost = new THREE.Mesh(ribGeo(false), ribMat()); o.ghost.renderOrder = 2;
      o.ghost.visible = false;
      o.base = new THREE.Mesh(ribGeo(false), ribMat()); o.base.renderOrder = 0; o.base.frustumCulled = false; o.zero = new Float32Array(NG);
      g.add(o.base); g.add(o.fill); g.add(o.line); g.add(o.ghost);
      o.fill.frustumCulled = o.line.frustumCulled = o.ghost.frustumCulled = false;
    });
    // optional layers, created when first needed: stacked bands (stk), sold-weighted ridge (wf, wl)
    function layersFor(o, kind) {   // kind: "bd" | "kd" | "og"
      var n = o.stack[kind] ? o.stack[kind].length : 0;
      if (!n) return;
      if (o.stk && o.stkN === n) return;
      if (o.stk) { o.g.remove(o.stk); o.stk.geometry.dispose(); o.stk.material.dispose(); }
      var g = stripGeo(n); g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(n * NG * 6), 3));
      var m = mat(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
      o.stk = new THREE.Mesh(g, m); o.stk.renderOrder = 1; o.stk.frustumCulled = false; o.stkN = n; o.stkKey = ""; o.g.add(o.stk);
    }
    function wLayers(o) {
      if (o.wf || !o.dW) return;
      o.wf = new THREE.Mesh(stripGeo(1), fillMat()); o.wf.renderOrder = 1; o.wf.frustumCulled = false;
      o.wl = new THREE.Mesh(ribGeo(o.p === "lazada" && !mini), ribMat()); o.wl.renderOrder = 3; o.wl.frustumCulled = false;
      o.mt = new THREE.Mesh(ribGeo(false), ribMat()); o.mt.renderOrder = 3; o.mt.frustumCulled = false;
      o.g.add(o.wf); o.g.add(o.wl); o.g.add(o.mt);
    }

    // ---------------------------------------------------------------- floor, axis, arrows
    var floor = new THREE.Group(); root.add(floor);
    var fMat = mat(new THREE.MeshBasicMaterial({ color: 0x000000 })), rMat = mat(new THREE.LineBasicMaterial({ color: 0x000000 })), aMat = mat(new THREE.LineBasicMaterial({ color: 0x000000 }));
    var fMesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), fMat); fMesh.rotation.x = -Math.PI / 2; fMesh.renderOrder = -2; floor.add(fMesh); geos.push(fMesh.geometry);
    var gridL = new THREE.LineSegments(new THREE.BufferGeometry(), rMat), axL = new THREE.LineSegments(new THREE.BufferGeometry(), aMat); gridL.renderOrder = -1; axL.renderOrder = -1;
    floor.add(gridL); floor.add(axL);
    var ext = { z0: -8, z1: 8 }, extT = { z0: -8, z1: 8 };
    var DECS = [-1, 0, 1, 2, 3];
    var VND = [1e4, 1e5, 1e6, 1e7];
    var floorKey = "";
    function buildFloor() {
      var fk = ext.z0.toFixed(3) + "|" + ext.z1.toFixed(3); if (fk === floorKey) return; floorKey = fk;
      var z0 = ext.z0 - 0.7, z1 = ext.z1 + 0.9, v = [], ax = [];
      fMesh.scale.set(2 * W + 0.8, z1 - z0, 1); fMesh.position.set(0, -0.012, (z0 + z1) / 2);
      DECS.forEach(function (d) { if (d >= G0 && d <= G1) { var x = X(d); v.push(x, 0, z0, x, 0, z1); } });
      VND.forEach(function (d) { var lp = Math.log10(d / rate), x = X(lp); if (lp >= G0 && lp <= G1) ax.push(x, 0, z1 + 0.62, x, 0, z1 + 0.78); });
      DECS.forEach(function (d) { if (d >= G0 && d <= G1) { var x = X(d); ax.push(x, 0, z1, x, 0, z1 + 0.16); } });
      ax.push(-W, 0, z1, W, 0, z1, -W, 0, z0, -W, 0, z1, W, 0, z0, W, 0, z1, -W, 0, z0, W, 0, z0);
      gridL.geometry.dispose(); gridL.geometry = new THREE.BufferGeometry();
      gridL.geometry.setAttribute("position", new THREE.Float32BufferAttribute(v, 3));
      axL.geometry.dispose(); axL.geometry = new THREE.BufferGeometry(); axL.geometry.setAttribute("position", new THREE.Float32BufferAttribute(ax, 3));
      S.axisZ = z1;
    }
    var arrowG = new THREE.BufferGeometry(), arrowM = mat(new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0, side: THREE.DoubleSide, depthTest: false, depthWrite: false }));
    var arrowMesh = new THREE.Mesh(arrowG, arrowM); arrowMesh.renderOrder = 6; arrowMesh.frustumCulled = false;
    root.add(arrowMesh);
    function buildArrows() {
      var p = [], hw = 0.045;
      cells.forEach(function (o) {
        if (!o.med || o.aT < 0.5 || !(o.c.o50 > 0) || Math.abs(Math.log10(o.c.p50 / o.c.o50)) < 0.004) return;
        var x0 = X(Math.log10(o.c.o50)), x1 = X(Math.log10(o.c.p50)), z = o.zT + 0.13, d = x1 >= x0 ? 1 : -1, hl_ = Math.min(0.17, Math.abs(x1 - x0) * 0.6), y = 0.02;
        p.push(x0, y, z - hw / 2, x0, y, z + hw / 2, x1 - d * hl_, y, z - hw / 2, x0, y, z + hw / 2, x1 - d * hl_, y, z + hw / 2, x1 - d * hl_, y, z - hw / 2,
          x1, y, z, x1 - d * hl_, y, z - 0.1, x1 - d * hl_, y, z + 0.1);
      });
      arrowG.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
    }

    // ---------------------------------------------------------------- layout: rows, platforms, alpha
    function target(keep) {
      var both = plat === "both", n = order.length;
      sp = few ? 1.15 / FEW : both ? 0.5 : 0.42;
      var dl = both ? (few ? 0.42 : 0.2) : 0, h = both && !few ? 0.7 : 1, z0 = 1e9, z1 = -1e9;
      cells.forEach(function (o) {
        var show = (plat === "both" || plat === o.p) && inFew(o);
        if (mode === "kind" || mode === "org") show = show && (o.p === "tiki" || plat === "both" || mini);
        o.zT = ((n - 1) / 2 - o.r) * sp - (both && o.p === "lazada" ? dl : 0);
        o.hsT = h; o.aT = show ? 1 : 0;
        if (hl != null && o.slot !== hl) o.aT = show ? 0.3 : 0;
        o.liftT = (lifted != null && o.slot === lifted && show) ? 0.16 : 0;
        if (show) { z0 = Math.min(z0, o.zT); z1 = Math.max(z1, o.zT); }
      });
      if (z0 > z1) { z0 = -8; z1 = 8; }
      extT.z0 = z0; extT.z1 = z1;
      if (!S._init || E.reduced()) { cells.forEach(function (o) { o.z = o.zT; o.a = o.aT; o.hs = o.hsT; o.lift = o.liftT; }); ext.z0 = z0; ext.z1 = z1; S._init = true; }
      if (!keep) buildArrows();
      dirty = true;
    }

    // ---------------------------------------------------------------- colours
    var tc = {}, cs = {};
    function C3(hex) { return new THREE.Color(hex); }
    function stackCols(o) {
      var T = TH[theme], arr = mode === "kind" ? T.kind : mode === "org" ? T.org : T.ramp;
      return arr.map(C3);
    }
    // Lazada beside Tiki (Both, and the overview's Lazada window) is drawn hollow: see-through fill, full-colour edge;
    // Tiki stays solid (Thinh, 2026-12-16: the platforms read alike; a faded Lazada was too faint). lzA = fill opacity factor
    function lzOn(o) { return o.p === "lazada" && (plat === "both" || mini); }
    function lzA(o) { return lzOn(o) ? (mini ? 0.45 : 0.28) : 1; }
    function lineW() { return plat === "both" && !few ? 0.022 : LW; }

    // ---------------------------------------------------------------- per-frame update
    function profile(arr, scl) { var a = new Float32Array(NG); for (var q = 0; q < NG; q++) a[q] = Y(arr[q] * HS * scl); return a; }
    function updateCell(o, now) {
      var vis = o.a > 0.01;
      o.g.visible = vis; if (!vis) return;
      o.g.position.set(0, o.lift, 0);
      var T = TH[theme], pal = palette(theme)[o.r], z = o.z, br = (0.35 + 0.65 * bright), A = o.a * br, hs = o.hs * (o.up = upOf(o));
      if (o.base) o.base.visible = plat !== "both" || o.p === "tiki";
      var neutral = (mode === "kind" || mode === "org") && o.p === "lazada";
      if (neutral) A *= 0.4;   // Lazada has no seller type or origin: context only, faded
      var lc = neutral ? C3(T.axis) : C3(pal.line);
      if (!o.full) {
        if (o.dot) { o.dot.position.set(X(Math.log10(step === 0 && st.morph < 0.5 ? (o.c.o50 || o.c.p50) : o.c.p50)), 0.02, z + 0.1); o.dot.material.color.copy(lc); o.dot.material.opacity = A; }
        return;
      }
      var key = hs.toFixed(3) + "|" + st.morph.toFixed(3) + "|" + z.toFixed(3);
      var morph = st.morph, fillO = st.solid, split = st.split, both = plat === "both";
      var top;
      if (o.hKey !== key) {
        top = new Float32Array(NG);
        for (var q = 0; q < NG; q++) top[q] = Y((o.dO[q] + (o.dS[q] - o.dO[q]) * morph) * HS * hs);
        o.top = top; o.hKey = key;
        setStrip(o.fill.geometry, 0, null, top, z);
        setRib(o.line.geometry, top, z + 0.012, lineW(), true);
        o.oTop = o.oTop && o.oHs === hs ? o.oTop : profile(o.dO, hs); o.oHs = hs;
        setRib(o.ghost.geometry, o.oTop, z + 0.006, lineW() * 0.7, true);
        o.sTop = o.sTop && o.sHs === hs ? o.sTop : profile(o.dS, hs); o.sHs = hs;
        setRib(o.base.geometry, o.zero, z + 0.002, 0.014); o.zset = z;
      }
      o.base.material.color.copy(C3(T.rule)); o.base.material.opacity = A * 0.9;
      var tint = fillO;
      // fill: pale (original prices) -> full (selling prices); crossfade to the stacked bands when split > 0
      var fcol = neutral ? C3(T.axis) : C3(V.mix(pal.pale, pal.fill, tint));
      if (neutral) fcol = C3(V.mix(T.bg, T.axis, 0.2 + 0.2 * tint));
      o.fill.material.color.copy(fcol);
      // Lazada's see-through fills are drawn first, so they never veil the Tiki ridge of the row behind (Thinh saw the back rows dimmed)
      var ro = lzOn(o) ? -1 : 1; o.fill.renderOrder = ro; if (o.stk) o.stk.renderOrder = ro; if (o.wf) o.wf.renderOrder = ro;
      o.fill.material.opacity = 0.96 * A * (1 - split) * lzA(o);
      o.fill.material.depthWrite = o.fill.material.opacity > 0.7;
      o.fill.visible = o.fill.material.opacity > 0.01;
      o.line.material.color.copy(lc); o.line.material.opacity = (lzOn(o) ? 1 : 0.55 + 0.45 * (1 - split * 0.4)) * A;
      o.ghost.visible = st.ghost > 0.01;
      o.ghost.material.color.copy(lc); o.ghost.material.opacity = 0.5 * st.ghost * A;
      // stacked bands (depth, seller type, origin)
      if (split > 0.01 || o.stk && o.stk.visible) {
        var kind = mode === "kind" ? "kd" : mode === "org" ? "og" : "bd";
        if (!o.stack[kind]) kind = "bd";
        layersFor(o, kind);
        if (o.stk) {
          var sk = kind + "|" + hs.toFixed(3) + "|" + z.toFixed(3) + "|" + theme + "|" + mode + "|" + lzOn(o);
          if (o.stkKey !== sk) {
            var L = o.stack[kind], n = L.length, cum = new Float32Array(NG), lo = null, pc = stackCols(o), col = o.stk.geometry.attributes.color.array, ps = o.stk.geometry.attributes.position;
            for (var l = 0; l < n; l++) {
              for (q = 0; q < NG; q++) cum[q] += L[l][q];
              var hi = profile(cum, hs); setStrip(o.stk.geometry, l, lo, hi, z); lo = hi;
              var cc = pc[Math.min(l, pc.length - 1)], b0 = l * NG * 6;
              if (neutral) cc = C3(T.axis); 
              for (q = 0; q < NG * 2; q++) { col[b0 + 3 * q] = cc.r; col[b0 + 3 * q + 1] = cc.g; col[b0 + 3 * q + 2] = cc.b; }
            }
            o.stk.geometry.attributes.color.needsUpdate = true; o.stkKey = sk;
          }
          o.stk.material.opacity = 0.97 * A * split * lzA(o); o.stk.visible = o.stk.material.opacity > 0.01;
          o.stk.material.depthWrite = o.stk.material.opacity > 0.7;
        }
      } else if (o.stk) o.stk.visible = false;
      // sold-weighted ridge and the median tick
      if (st.wt > 0.01 || o.wf && o.wf.visible) {
        wLayers(o);
        if (o.wf) {
          var wk = hs.toFixed(3) + "|" + z.toFixed(3);
          if (o.wKey !== wk) {
            var wtop = profile(o.dW, hs); setStrip(o.wf.geometry, 0, null, wtop, z + 0.02); setRib(o.wl.geometry, wtop, z + 0.03, lineW(), true);
            var mx = X(Math.log10(o.c.p50)), gi = cl((Math.log10(o.c.p50) - G0) / G.step, 0, NG - 1), g0 = Math.floor(gi), mh = o.sTop[g0] + (o.sTop[Math.min(NG - 1, g0 + 1)] - o.sTop[g0]) * (gi - g0);
            var ma = o.mt.geometry.attributes.position.array, mw = 0.016;
            ma.set([mx - mw, 0.01, z + 0.04, mx + mw, 0.01, z + 0.04, mx - mw, Math.max(0.2, mh * 1.15), z + 0.04, mx + mw, Math.max(0.2, mh * 1.15), z + 0.04, 0, 0, 0, 0, 0, 0]);
            o.mt.geometry.setIndex([0, 1, 2, 1, 3, 2]); o.mt.geometry.attributes.position.needsUpdate = true; o.wKey = wk;
          }
          o.wf.material.color.copy(neutral ? C3(T.axis) : C3(pal.w)); o.wf.material.opacity = 0.93 * A * st.wt * lzA(o); o.wf.material.depthWrite = o.wf.material.opacity > 0.7;
          o.wl.material.color.copy(neutral ? C3(T.axis) : C3(theme === "dark" ? V.mix(pal.w, "#ffffff", 0.45) : V.mix(pal.w, "#000000", 0.2)));
          o.wl.material.opacity = A * st.wt; o.mt.material.color.copy(C3(T.ink)); o.mt.material.opacity = 0.7 * A * st.wt;
          o.wf.visible = o.wl.visible = o.mt.visible = st.wt > 0.01;
        }
      }
    }
    var S = {}, tIn = null, lights = null, lt = 0, lon = true;
    function upOf(o) { var u = cl(st.rise * 2.2 - o.r / (NR - 1) * 1.2, 0, 1); return 1 - Math.pow(1 - u, 3); }   // entrance: rows grow from the floor, front to back
    function apply(now) {
      if (Math.abs(ext.z0 - extT.z0) > 1e-3 || Math.abs(ext.z1 - extT.z1) > 1e-3) { ext.z0 = extT.z0; ext.z1 = extT.z1; }
      var T = TH[theme];
      buildFloor();
      fMat.color.set(T.floor); rMat.color.set(T.rule); aMat.color.set(T.axis);
      arrowM.color.set(T.ink); arrowM.opacity = st.arrow * bright;
      scene.background = C3(T.bg);
      cells.forEach(function (o) { updateCell(o, now); });
      if (lights) lights.sync();
      place();
    }

    // ---------------------------------------------------------------- camera
    function place() {
      var cp = Math.cos(st.pitch);
      camera.position.set(st.tx + st.dist * Math.sin(st.yaw) * cp, st.ty + st.dist * Math.sin(st.pitch), st.tz + st.dist * Math.cos(st.yaw) * cp);
      camera.lookAt(st.tx, st.ty, st.tz); camera.updateMatrixWorld(true);
    }
    var fc = new THREE.PerspectiveCamera(FOV, 1.6, 0.1, 300), fv = new THREE.Vector3();
    function home() {   // the floor, the rows shown and the axis fill the frame, with room for the row labels on the left
      var ph = vw < 600, YW = ph ? -0.3 : (mini ? -0.38 : -0.58), PT = ph ? 0.62 : (mini ? 0.62 : 0.5), cp = Math.cos(PT), sp_ = Math.sin(PT);
      var z0 = extT.z0 - 0.8, z1 = extT.z1 + 1.9, hh = plat === "both" ? 2.6 : 3.4, pts = [];
      [-W - (mini ? 0.3 : 0.5), W + 0.4].forEach(function (x) { [z0, z1].forEach(function (z) { pts.push([x, 0, z]); }); [z0].forEach(function (z) { pts.push([x, hh, z]); }); pts.push([x, hh * 0.8, extT.z1 + 0.2]); });
      fc.aspect = vw / vh; fc.fov = FOV; fc.updateProjectionMatrix();
      var L = -1 + 2 * (mini ? 0.03 : ph ? 0.03 : 0.15), Rr = 0.97, Tp = 0.92, Bt = -0.86, tx = 0, ty = 0.5, d = 30;
      function bounds(dd) {
        fc.position.set(tx + dd * Math.sin(YW) * cp, ty + dd * sp_, dd * Math.cos(YW) * cp); fc.lookAt(tx, ty, 0); fc.updateMatrixWorld();
        var b = [9, -9, 9, -9];
        pts.forEach(function (q) { fv.set(q[0], q[1], q[2]).project(fc); b[0] = Math.min(b[0], fv.x); b[1] = Math.max(b[1], fv.x); b[2] = Math.min(b[2], fv.y); b[3] = Math.max(b[3], fv.y); });
        return b;
      }
      for (var pass = 0; pass < 4; pass++) {
        var lo = 3, hi = 200;
        for (var kk = 0; kk < 26; kk++) { var m = (lo + hi) / 2, bb = bounds(m); if ((bb[1] - bb[0]) <= (Rr - L) && (bb[3] - bb[2]) <= (Tp - Bt)) hi = m; else lo = m; }
        d = hi;
        var bx = bounds(d), wpx = (2 * W) / Math.max(0.01, bx[1] - bx[0]);
        tx -= ((L + Rr) / 2 - (bx[0] + bx[1]) / 2) * wpx;
        ty -= ((Tp + Bt) / 2 - (bx[2] + bx[3]) / 2) * (hh + 4) / Math.max(0.01, bx[3] - bx[2]) * 0.5;
      }
      return { yaw: YW, pitch: PT, dist: d * 1.02, tx: tx, ty: ty, tz: 0 };
    }
    var vv = new THREE.Vector3();
    function project(x, y, z) { vv.set(x, y, z).project(camera); return [(vv.x + 1) / 2 * vw, (1 - vv.y) / 2 * vh, vv.z]; }

    // ---------------------------------------------------------------- labels (HTML overlay): collision pass
    function usdTxt(lp) { var v = Math.pow(10, lp); return E.usd(v, v < 1 ? 1 : 0); }
    function vndTxt(v) {
      if (E.vi()) return (v >= 1e6 ? E.nf(v / 1e6, 0) + " triệu" : E.nf(v / 1e3, 0) + " nghìn") + " ₫";
      return v >= 1e6 ? E.nf(v / 1e6, 0) + "m ₫" : E.nf(v / 1e3, 0) + "k ₫";
    }
    function rowLabel(s) { var t = terms[s]; return t ? (E.vi() ? t[1] : t[0]) : String(s); }
    function labels() {
      var out = [], ph = vw < 600, sz = ph ? 10 : 11, z1 = S.axisZ || 8, use = [];
      DECS.forEach(function (d, idx) {
        if (d < G0 || d > G1) return; if (ph && idx % 2 && !mini) return; if (mini && (d < 0 || d > 2)) return;
        var p = project(X(d), 0, z1 + 0.18); out.push({ x: p[0], y: p[1] + 11, text: usdTxt(d), cls: "tick", a: "center", s: sz }); });
      if (!mini && !ph) VND.forEach(function (d) {
        var lp = Math.log10(d / rate); if (lp < G0 || lp > G1) return;
        var p = project(X(lp), 0, z1 + 0.8); out.push({ x: p[0], y: p[1] + 10, text: vndTxt(d), cls: "vnd", a: "center", s: 10 }); });
      // row labels at the left end of the rows, kept apart by a collision pass (hovered and selected rows first, then the ends)
      var rows = [], ax = X(G0) - 0.22, lastR = order.length - 1, front = plat === "lazada" ? "lazada" : "tiki";
      order.forEach(function (s, r) {
        var o = byKey[front + s] || byKey[PLS[0] + s]; if (!o || o.a < 0.5) return;
        var p = project(ax, 0.05 + o.lift, o.z), on = s === hl || (hov && s === hov.slot);
        rows.push({ s: s, r: r, x: p[0], y: p[1], pri: on ? 0 : r === 0 || r === lastR ? 1 : 2 + r });
      });
      rows.sort(function (a, b) { return a.pri - b.pri; });
      var boxes = [], gap = ph ? 12 : 13, maxN = mini ? 2 : 99;
      rows.forEach(function (q) {
        if (use.length >= maxN) return;
        var txt = rowLabel(q.s); if (ph && txt.length > 14) txt = txt.slice(0, 13) + "…";
        var w = tw(txt, sz, q.s === hl ? "600" : ""), bx = { x0: q.x - w - 14, x1: q.x + 2, y0: q.y - gap / 2, y1: q.y + gap / 2 };
        if (mini ? false : (bx.x0 < 2)) return;
        for (var u = 0; u < boxes.length; u++) { var c = boxes[u]; if (bx.x0 < c.x1 && bx.x1 > c.x0 && bx.y0 < c.y1 && bx.y1 > c.y0) return; }
        boxes.push(bx); use.push(q);
        var pal = palette(theme)[q.r];
        out.push({ x: q.x, y: q.y, text: txt, cls: "row" + (q.s === hl || (hov && q.s === hov.slot) ? " on" : ""), a: "right", s: sz, c: pal.line, slot: q.s, rank: q.r });
      });
      S.rowLabels = use.map(function (q) { return q.s; });
      // "-N%" at the head of each floor arrow (step 2), biggest drops first, same collision pass
      if (st.arrow > 0.5 || mini) {   // mini: the -N% labels stay on through the whole loop
        out.forEach(function (l) { if (l.cls.indexOf("row") !== 0) { var w0 = tw(l.text, l.s); boxes.push({ x0: l.x - w0 / 2, x1: l.x + w0 / 2, y0: l.y - 7, y1: l.y + 7 }); } });
        var ar = cells.filter(function (o) { return o.med && o.a > 0.5 && o.c.o50 > 0 && 1 - o.c.p50 / o.c.o50 >= 0.005; });
        ar.sort(function (a, b) { return a.c.p50 / a.c.o50 - b.c.p50 / b.c.o50; });
        var nA = 0, mxA = mini ? 2 : ph ? 6 : 14;
        ar.forEach(function (o) {
          if (nA >= mxA) return;
          var x1 = X(Math.log10(o.c.p50)), p = project(x1, 0.02, o.z + 0.13), txt = (plat === "both" && !mini ? (o.p === "tiki" ? "T " : "L ") : "") + "−" + E.pct(1 - o.c.p50 / o.c.o50), s2 = ph ? 10 : 10.5, w = tw(txt, s2, "500");
          var bx = { x0: p[0] - w - 5, x1: p[0] - 3, y0: p[1] - 6, y1: p[1] + 6 };
          if (bx.x0 < 2 || bx.y0 < 2 || bx.y1 > vh - 2) return;
          for (var u = 0; u < boxes.length; u++) { var c = boxes[u]; if (bx.x0 < c.x1 && bx.x1 > c.x0 && bx.y0 < c.y1 && bx.y1 > c.y0) return; }
          boxes.push(bx); nA++;
          out.push({ x: p[0] - 4, y: p[1], text: txt, cls: "drop", a: "right", s: s2, slot: o.slot, plat: o.p });
        });
      }
      return out;
    }

    // ---------------------------------------------------------------- hit test and hover card
    function inPoly(x, y, p) {
      var c = false;
      for (var a = 0, b = p.length - 1; a < p.length; b = a++) if (((p[a][1] > y) !== (p[b][1] > y)) && (x < (p[b][0] - p[a][0]) * (y - p[a][1]) / (p[b][1] - p[a][1]) + p[a][0])) c = !c;
      return c;
    }
    function hit(px, py) {
      var list = cells.filter(function (o) { return o.a > 0.5 && (o.full || o.med); }).sort(function (a, b) { return b.z - a.z; });
      for (var a = 0; a < list.length; a++) {
        var o = list[a], poly = [], top = o.top;
        if (!o.full) { var q0 = project(X(Math.log10(o.c.p50)), 0.1, o.z); if (Math.hypot(q0[0] - px, q0[1] - py) < 14) return o; continue; }
        for (var q = 0; q < NG; q += 4) poly.push(project(XS[q], Math.max(0.05, top[q]) + o.lift, o.z));
        for (var q2 = NG - 1; q2 >= 0; q2 -= 8) poly.push(project(XS[q2], 0, o.z + 0.1));
        if (inPoly(px, py, poly)) return o;
      }
      return null;
    }
    function priceTxt(x) { return E.vi() ? E.usd(x, x < 10 ? 2 : 0) + " (" + vndTxt(x * rate) + ")" : E.usd(x, x < 10 ? 2 : 0); }
    function card(o) {
      var c = o.c, t = terms[o.slot] || ["", ""], rows = [];
      rows.push(E.vi() ? [E.t("sc_kw_en"), t[0]] : [E.t("sc_kw"), t[1]]);   // always the other-language term
      rows.push([E.t("sc_items"), E.int(c.n)]);
      if (c.st === "few") { rows.push(E.t("sc_few")); return { title: E.pname(o.p) + " · " + (E.vi() ? t[1] : t[0]), rows: rows, colour: palette(theme)[o.r].line }; }
      rows.push([E.t("sc_orig"), priceTxt(c.o50)], [E.t("sc_sell"), priceTxt(c.p50)]);
      if (c.st === "median") rows.push(E.t("sc_med"));
      else {
        var d = 1 - c.p50 / c.o50;
        rows.push([E.t("sc_disc"), E.pct(c.dc)], [E.t("sc_depth"), c.dp != null ? E.pct(c.dp) : "–"], [E.t("sc_sold"), c.sl != null ? E.int(c.sl) : "–"], [E.t("sc_ss"), E.pct(c.ss)]);
        if (step === 3 && c.ub != null) rows.push([E.t("sc_ub"), E.pct(c.ub)]);
        if (c.ess != null && c.ess < 5 && step === 3) rows.push(E.t("sc_ess", { n: Math.max(1, Math.round(c.ess)) }));
        if (o.p === "lazada") rows.push(E.t("sc_round"));
      }
      return { title: E.pname(o.p) + " · " + (E.vi() ? t[1] : t[0]), rows: rows, colour: E.pcol(o.p, theme), plat: o.p, slot: o.slot };
    }
    function pickAt(px, py) { var o = hit(px, py); if (!o) return null; var r = card(o); r.plat = o.p; r.slot = o.slot; return r; }

    // ---------------------------------------------------------------- loop
    function tick(dt, t) {
      var need = dirty; dirty = false;
      if (t0 == null) t0 = t || 0;
      if (mini && !E.reduced() && t > 0) {   // the window: rows grow from the floor once, then the lights never stop
        if (tIn == null) { tIn = t; t0 = t; } lt += dt; if (lights) lights.time(lt);
        st.rise = cl((t - tIn) / 1.9, 0, 1);
      }
      if (mini) {   // loop: hold at the original prices, morph to the selling prices, hold, back (reduced motion: the end state)
        if (E.reduced()) { if (still) return false; still = true; st.morph = 1; st.solid = 1; st.ghost = 1; st.arrow = 1; target(); apply(); return true; }
        var el = ((t || 0) - t0) % 14, m = el < 4 ? 0 : el < 5.2 ? ease((el - 4) / 1.2) : el < 13 ? 1 : 1 - ease(el - 13);   // original prices 4 s, then the drop
        if (el - lastT < 1 / 30 && el >= lastT && !need) return !!lights;
        if (m === st.morph && st.rise >= 1 && !need) { lastT = el; return !!lights; }   // only the lights move
        lastT = el; st.morph = m; st.solid = m; st.ghost = m > 0.02 ? 1 : 0; st.arrow = m; apply(); return true;
      }
      if (tws.length) {
        need = true;
        tws.forEach(function (x) { x.t += dt; if (x.t <= 0) return; var u = Math.min(1, x.t / x.d); st[x.k] = x.a + (x.b - x.a) * x.f(u); if (u >= 1) { st[x.k] = x.b; x.done = true; } });
        tws = tws.filter(function (x) { return !x.done; });
      }
      var kk = E.reduced() ? 1 : 1 - Math.exp(-dt * 9);
      cells.forEach(function (o) {
        var d1 = o.zT - o.z, d2 = o.aT - o.a, d3 = o.hsT - o.hs, d4 = o.liftT - o.lift;
        if (Math.abs(d1) > 1e-3 || Math.abs(d2) > 1e-3 || Math.abs(d3) > 1e-3 || Math.abs(d4) > 1e-3) { o.z += d1 * kk; o.a += d2 * kk; o.hs += d3 * kk; o.lift += d4 * kk; need = true; }
        else { o.z = o.zT; o.a = o.aT; o.hs = o.hsT; o.lift = o.liftT; }
      });
      if (Math.abs(ext.z0 - extT.z0) > 1e-3 || Math.abs(ext.z1 - extT.z1) > 1e-3) { ext.z0 += (extT.z0 - ext.z0) * kk; ext.z1 += (extT.z1 - ext.z1) * kk; need = true; }
      if (need) apply(t);
      if (lights && lon && !E.reduced()) { lt += dt; lights.time(lt); }
      return need;
    }
    function setPoints(p) {   // chapter hero: the lights (ecom_vn_lights.js); S.alive = a frame is wanted although no ridge moves
      if (lights || !V.lights) return;
      lights = V.lights(THREE, { cells: cells, byKey: byKey, G: G, X: X, st: st, palette: palette, HS: HS, CAP: CAP,
        get: function () { return { lz: lzOn, theme: theme, mode: mode, bright: bright, few: few, phone: vw < 600, small: mini && vw < 320, dpr: Math.min(2.5, window.devicePixelRatio || 1) }; } });
      lights.load(p); lights.tails(!E.reduced()); root.add(lights.obj); dirty = true;
    }
    function setLights(b) { lon = !!b; if (lights) lights.obj.visible = lon; dirty = true; }
    function enter() { if (E.reduced()) return; st.rise = 0; to({ rise: 1 }, 1900, 100, function (u) { return u; }); }

    // ---------------------------------------------------------------- steps and controls (hero)
    function setStep(k, now) {
      step = k | 0; var ms = now ? 0 : 1;
      var morphMs = 1200 * ms, ghostA = step >= 1 ? 1 : 0;
      if (step === 0) to({ morph: 0, solid: 0, ghost: 0, split: 0, wt: 0, arrow: 0, med: 0 }, 500 * ms);
      if (step === 1) { to({ split: 0, wt: 0, ghost: 1 }, 400 * ms); to({ morph: 1, solid: 1 }, morphMs, 150 * ms); to({ arrow: 1 }, 600 * ms, 900 * ms); }
      if (step === 2) { to({ morph: 1, solid: 1, ghost: 1, wt: 0, arrow: 0 }, 400 * ms); to({ split: 1 }, 800 * ms, 150 * ms); }
      if (step === 3) { to({ morph: 1, solid: 1, ghost: 0, split: 0, arrow: 0 }, 400 * ms); to({ wt: 1 }, 900 * ms, 200 * ms); }
      if (step === 4) { to({ morph: 1, solid: 1, ghost: 0, wt: 0, arrow: 0 }, 400 * ms); to({ split: mode === "term" ? 0 : 1 }, 500 * ms); }
      target(); dirty = true; if (now) apply();
    }
    function setPlat(p, ms) { plat = p; target(); if (!moved && !mini) S.fitView && S.fitView(ms == null ? 600 : ms); dirty = true; }
    function setColour(m) {
      mode = m;
      if (step === 4) to({ split: m === "term" ? 0 : 1 }, 500);
      if ((m === "kind" || m === "org") && plat === "lazada") plat = "tiki";
      cells.forEach(function (o) { o.stkKey = ""; }); target(); dirty = true;
    }
    function setHL(s) { hl = s; target(); dirty = true; }
    function setFew(b) { few = !!b; cells.forEach(function (o) { o.hKey = ""; }); target(); if (!moved) S.fitView(600); dirty = true; }
    function setHover(s, p) { hov = s == null ? null : { slot: s, plat: p }; lifted = s; target(true); dirty = true; }
    function view(o, ms) {
      moved = true;
      if (!ms || E.reduced()) { for (var key in o) st[key] = o[key]; place(); dirty = true; return; }
      to(o, ms);
    }
    function setTheme(k) { theme = TH[k] ? k : "light"; cells.forEach(function (o) { o.stkKey = ""; }); dirty = true; apply(); }
    function resize(w, h) {
      vw = Math.max(60, w); vh = Math.max(60, h); camera.aspect = vw / vh; camera.updateProjectionMatrix();
      target();
      var hm = home(); S.homeCam = hm;
      if (!moved) { for (var key in hm) st[key] = hm[key]; }
      dirty = true; apply();
    }
    S.fitView = function (ms) { var hm = home(); S.homeCam = hm; moved = false; to(hm, ms || 0); };
    function dispose() { if (lights) lights.dispose(); geos.forEach(function (g) { g.dispose(); }); mats.forEach(function (m) { m.dispose(); }); cells.forEach(function (o) { if (o.stk) { o.stk.geometry.dispose(); o.stk.material.dispose(); } }); scene.clear(); }
    function cellOf(p, s) { return byKey[p + s] || null; }
    var api = {
      scene: scene, camera: camera, resize: resize, tick: tick, setStep: setStep, setBright: function (b) { bright = cl(+b, 0, 1); dirty = true; apply(); },
      pick: pickAt, setTheme: setTheme, bg: function () { return TH[theme].bg; }, labels: labels, dispose: dispose,
      setPlat: setPlat, setColour: setColour, setPoints: setPoints, setLights: setLights, enter: enter, get alive() { return !!lights && lon && !E.reduced(); }, setFew: setFew, nShown: function () { return few ? order.filter(function (s, r) { return r % FEW === 0 || s === hl; }).length : order.length; }, setHL: setHL, setHover: setHover, view: view, home: function () { return home(); }, project: project, hit: hit, cell: cellOf,
      state: st, order: order, cardOf: function (p, s) { var o = byKey[p + s]; return o ? card(o) : null; }, X: X, dirty: function () { dirty = true; },
      get step() { return step; }, get plat() { return plat; }, get mode() { return mode; }, get theme() { return theme; }, get hl() { return hl; }, get rowsShown() { return S.rowLabels || []; },
      fit: function (ms) { S.fitView(ms); }, midpoint: function () { return extT; }
    };
    Object.defineProperties(S, Object.getOwnPropertyDescriptors(api));   // keep the getters live
    target(); ext.z0 = extT.z0; ext.z1 = extT.z1; resize(vw, vh);
    if (mini) { st.morph = 0; st.solid = 0; st.ghost = 0; st.arrow = 0; apply(); }
    else setStep(0, true);
    return S;
  };
})();
