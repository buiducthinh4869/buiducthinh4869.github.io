/* E-commerce atlas hero, part 1 of 3: the three.js scene (EC.scene for the chapter hero, EC.scenes.etsy for the overview's
   window: one code path, v2.1). three.js 0.170 as an ES module from jsDelivr, unpkg as fallback, loaded only when the hero
   comes near (as the Trade hero).
   - EC.scenes.etsy(THREE, mini.json, {mini: true, theme}) follows the window contract of AGENT_COMMON_E.md: no renderer,
     {scene, camera, resize(w, h), tick(dt, t), setStep, setBright, pick(x, y) -> {title, rows}, setTheme, bg, labels, dispose}.
     It is the hero's "spread" view for the five largest terms (ridges of all listings, the default seller country and the
     rest pooled), built by the same make() with the same colours (term colours from mini.json, themes from E.THEMES).
   - Price runs left to right on a log axis (x), search terms recede into depth (z), one row each; height = density.
   - Every priced listing is one vertex of a THREE.Points; its fall, rise, row and colour are computed in the vertex
     shader from uniforms (row depth, row alpha, lift per row), so 21,000 points cost almost nothing.
   - Ridges: per term a filled strip and an outline (all sellers), and with a chosen country the rest of the world
     (light fill, line shade) under the country (dark line and fill); arrows on the floor from the rest-of-world
     median to the country's median; a dot at the country's median where it has few listings.
   - Renders on demand: a frame is drawn only while a tween runs or after a change (S.dirty()).
   - Colour management off: hex values are drawn as they are, matching the page's CSS colours.
   GPU safety as the Trade hero: default power preference, context loss reported through S.onLost. */
(function () {
  "use strict";
  var E = window.EC;
  if (!E) return;
  var V = "0.170.0", threeP = null;
  E.loadThree = function () {
    if (threeP) return threeP;
    var u = ["https://cdn.jsdelivr.net/npm/three@" + V + "/build/three.module.min.js", "https://unpkg.com/three@" + V + "/build/three.module.min.js"];
    threeP = import(u[0]).catch(function () { return import(u[1]); });
    threeP.catch(function () { threeP = null; });
    return threeP;
  };
  // E.glOK (WebGL 2 probe, honours hash gl=flat) comes from the shared ecom_core.js
  var W = 6, HMAX = 2.1, MAXR = 40;
  // two stage themes (R2, v2.1): the shared choice EC.theme(); light = site paper #faf9f5; E.THEMES is shared with ecom_etsy_hero.js
  var TH = E.THEMES = {
    dark: { BG: 0x0b1620, INK: 0xf4f1e8, RULE: 0x22323f, AXIS: 0x5b6b78, add: true,
      k: { fill: ["m", 0.42], line: ["l", 0.4], rf: ["m", 0.17], rl: ["m", 0.6], cf: ["m", 0.78], cl: ["l", 0.5], dot: ["l", 0.45], pA: ["l", 0.12], pD: ["l", 0.4], pL: ["m", 0.5], txt: ["l", 0.35] } },
    light: { BG: 0xfaf9f5, INK: 0x23272b, RULE: 0xddd7c9, AXIS: 0xa39d8f, add: false,
      k: { fill: ["m", 0.3], line: ["d", 0.15], rf: ["m", 0.13], rl: ["m", 0.5], cf: ["m", 0.55], cl: ["d", 0.25], dot: ["d", 0.25], pA: ["d", 0], pD: ["d", 0.3], pL: ["m", 0.42], txt: ["d", 0.25] } }
  };
  E.tcol = function (t, k, th) {   // colour of term t for role k in theme th (default: the shared theme), as "#rrggbb"
    var T = TH[th] || TH[E.theme()] || TH.dark, r = T.k[k], h = function (x) { return [parseInt(x.slice(1, 3), 16), parseInt(x.slice(3, 5), 16), parseInt(x.slice(5, 7), 16)]; };
    var a = h(t.line), bg = [T.BG >> 16 & 255, T.BG >> 8 & 255, T.BG & 255], o;
    if (r[0] === "m") o = bg.map(function (v, i) { return v + (a[i] - v) * r[1]; });
    else if (r[0] === "l") o = a.map(function (v) { return v + (255 - v) * r[1]; });
    else o = h(t.dark).map(function (v) { return v * (1 - r[1]); });
    return "#" + o.map(function (v) { return ("0" + Math.round(v).toString(16)).slice(-2); }).join("");
  };
  E.scene = function (host) {   // the chapter hero: data from ecom_etsy_core.js, its own renderer in host
    return Promise.all([E.loadThree(), E.points()]).then(function (a) {
      var D = { terms: E.terms, grid: E.grid, P: a[1], dotN: E.meta.thresholds.dot_n,
        dens: E.terms.map(function (t) { return E.dens(E.ridges.terms[t.i].d); }),
        country: function (iso) { return E.ridges.countries[iso]; }, cix: function (iso) { return E.cByIso[iso] ? E.cByIso[iso].ix : -1; } };
      return make(a[0], D, { host: host, theme: E.theme() });
    });
  };

  var VS = [
    "attribute float aRow, aR, aDen, aC; attribute vec3 aCol, aColD, aColL;",
    "uniform float uZ[" + MAXR + "]; uniform float uA[" + MAXR + "]; uniform float uL[" + MAXR + "];",
    "uniform float uRain, uRise, uPA, uSplit, uC, uH, uPx, uDpr;",
    "varying vec3 vC; varying float vA;",
    "void main() {",
    "  int r = int(aRow + .5); float t = clamp(uRain * 1.8 - aR * .8, 0., 1.); float e = t * t * (3. - 2. * t);",
    "  float r2 = fract(aR * 7.31 + .137); float h = sqrt(r2) * aDen * uH * uRise;",
    "  vec3 p = vec3(position.x, (1. - e) * 5. + h + uL[r], uZ[r] + .02);",
    "  bool isC = abs(aC - uC) < .5;",
    "  vC = mix(aCol, isC ? aColD : aColL, uSplit);",
    "  vA = uPA * uA[r] * step(.0001, t) * mix(1., isC ? 1. : .55, uSplit);",
    "  vec4 mv = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv;",
    "  gl_PointSize = uPx * uDpr * (isC && uSplit > .5 ? 1.5 : 1.) * 18. / max(2., -mv.z); }"].join("\n");
  var FS = "varying vec3 vC; varying float vA; void main() { float d = length(gl_PointCoord - .5); if (d > .5 || vA < .003) discard;" +
    " gl_FragColor = vec4(vC, vA * (1. - smoothstep(.18, .5, d))); }";

  function make(THREE, D, o) {
    THREE.ColorManagement.enabled = false;
    var host = o.host, mini = !!o.mini, th = TH[o.theme] ? o.theme : "dark", P = D.P || { n: 0 };
    var terms = D.terms, nT = terms.length, grid = D.grid, G0 = grid[0], G1 = grid[grid.length - 1], NG = grid.length;
    var XA = Math.min(G0, 0) - 0.04, XB = Math.max(G1, 3) + 0.04;   // the axis always shows US$1 to US$1,000
    var X = function (lp) { return (lp - XA) / (XB - XA) * 2 * W - W; };
    var dens = D.dens;
    var DMAX = D.dmax || 0; if (!DMAX) dens.forEach(function (d) { for (var i = 0; i < d.length; i++) DMAX = Math.max(DMAX, d[i]); });
    var HS = HMAX / DMAX;   // height per unit density

    var box = null, cv = null, ov = null, R = null;
    if (host) {   // the chapter hero owns a renderer; the overview window (mini) does not
      box = E.el("div", "ec-stagebox"); cv = E.el("canvas", "ec-gl"); ov = E.el("canvas", "ec-ov");
      box.appendChild(cv); box.appendChild(ov); host.appendChild(box);
      R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: false });
      R.outputColorSpace = THREE.LinearSRGBColorSpace;
      R.setClearColor(TH[th].BG, 1);
    }
    var scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(28, 1, 0.1, 300);
    var S = { THREE: THREE, scene: scene, box: box, ov: ov, cam: cam, W: W, HS: HS, X: X, lost: false, w: 1, h: 1, dpr: 1, bright: 1, vs: 1 };
    // the overview's upright window (Thinh, 2026-12-16: it was too small to read): taller ridges (S.vs), wider rows, less turn
    var tall = function () { return mini && S.h >= S.w * 0.95; };
    var col = function (h) { return new THREE.Color(h); }, tc3 = function (t, k) { if (mini && !P.n && k === "fill") k = "cf"; return col(E.tcol(t, k, th)); };   // the small window takes the fuller fill, so it does not look faint

    // ---------------------------------------------------------------- state (tweened)
    var st = { grow: 1, rain: 0, rise: 0, pa: 1, split: 0, fill: 0, line: 0, med: 0, arrow: 0, rest: 0, yaw: 0, pitch: 0.42, dist: 30, tx: 0, ty: 0.5, tz: 0 };
    var rowZ = new Float32Array(MAXR), rowA = new Float32Array(MAXR), lift = new Float32Array(MAXR);
    var rowZt = new Float32Array(MAXR), rowAt = new Float32Array(MAXR), liftT = new Float32Array(MAXR);
    S.st = st;
    var tw = {};   // key -> {a, b, t0, ms, delay}
    S.to = function (o, ms, delay) {
      var now = performance.now();
      for (var k in o) {
        if (!ms || E.reduced()) { st[k] = o[k]; delete tw[k]; continue; }
        tw[k] = { a: st[k], b: o[k], t0: now + (delay || 0), ms: ms };
      }
      S.dirty();
    };
    var rowMs = 700;
    S.rows = function (order, ms) {   // order: term indices from the back row to the front; others hidden
      var n = order.length, sp = tall() ? 3.3 : Math.min(S.w < 600 ? 2.4 : 1.1, 15 / Math.max(1, n - 1));
      S.vs = tall() ? 2 : 1;
      S.sp = sp;
      for (var i = 0; i < MAXR; i++) rowAt[i] = 0;
      order.forEach(function (ti, k) { rowZt[ti] = -((n - 1) / 2 - k) * sp; rowAt[ti] = 1; });
      S.floor(-((n - 1) / 2) * sp, ((n - 1) / 2) * sp);
      S.order = order.slice();
      rowMs = ms == null ? 700 : ms;
      if (!rowMs || E.reduced() || !S._init) { rowZ.set(rowZt); rowA.set(rowAt); S._init = true; }
      S.dirty();
    };
    S.rowAlpha = function (ti, a) { rowAt[ti] = a; S.dirty(); };
    S.lift = function (ti) { for (var i = 0; i < MAXR; i++) liftT[i] = i === ti ? 0.18 : 0; S.dirty(); };
    S.rowZ = function (ti) { return rowZ[ti]; };
    S.rowA = function (ti) { return rowA[ti]; };

    // ---------------------------------------------------------------- floor and axis
    var floor = new THREE.Group(); scene.add(floor);
    var DEPTH = 6.4, gm = new THREE.LineBasicMaterial({ color: TH[th].RULE }), am = new THREE.LineBasicMaterial({ color: TH[th].AXIS });
    function seg(a, b, c, m) { var g = new THREE.BufferGeometry().setFromPoints([a, b]); var l = new THREE.Line(g, m); c.add(l); return l; }
    S.floor = function (z0, z1) {   // tick lines across the rows shown, the price axis just in front of the front row
      floor.children.slice().forEach(function (o) { o.geometry.dispose(); floor.remove(o); });
      S.ticks = []; S.axisZ = z1 + 0.7;
      [0, 1, 2, 3].forEach(function (d) {
        var x = X(d); seg(new THREE.Vector3(x, 0, z0 - 0.5), new THREE.Vector3(x, 0, S.axisZ), floor, gm);
        S.ticks.push({ v: Math.pow(10, d), x: x });
      });
      seg(new THREE.Vector3(-W, 0, S.axisZ), new THREE.Vector3(W, 0, S.axisZ), floor, am);
    };
    S.floor(-DEPTH, DEPTH);

    // ---------------------------------------------------------------- points
    var n = P.n, pos = new Float32Array(n * 3), aRow = new Float32Array(n), aR = new Float32Array(n), aDen = new Float32Array(n), aC = new Float32Array(n);
    var cA = new Float32Array(n * 3), cD = new Float32Array(n * 3), cL = new Float32Array(n * 3);
    var tc = terms.map(function (t) { return [tc3(t, "pA"), tc3(t, "pD"), tc3(t, "pL")]; });
    for (var i = 0; i < n; i++) {
      var lp = P.lp[i] / P.scale, ti = P.term[i], gi = (lp - G0) / (G1 - G0) * (NG - 1), g0 = Math.max(0, Math.min(NG - 2, Math.floor(gi))), f = Math.max(0, Math.min(1, gi - g0));
      pos[3 * i] = Math.max(-W * 1.03, Math.min(W * 1.03, X(lp)));
      aRow[i] = ti; aR[i] = (P.rand[i] + 0.5) / 256; aC[i] = P.country[i];
      aDen[i] = (dens[ti][g0] * (1 - f) + dens[ti][g0 + 1] * f) * HS;
      var c = tc[ti];
      cA[3 * i] = c[0].r; cA[3 * i + 1] = c[0].g; cA[3 * i + 2] = c[0].b;
      cD[3 * i] = c[1].r; cD[3 * i + 1] = c[1].g; cD[3 * i + 2] = c[1].b;
      cL[3 * i] = c[2].r; cL[3 * i + 1] = c[2].g; cL[3 * i + 2] = c[2].b;
    }
    var pg = new THREE.BufferGeometry();
    pg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    [["aRow", aRow, 1], ["aR", aR, 1], ["aDen", aDen, 1], ["aC", aC, 1], ["aCol", cA, 3], ["aColD", cD, 3], ["aColL", cL, 3]].forEach(function (a) {
      pg.setAttribute(a[0], new THREE.BufferAttribute(a[1], a[2]));
    });
    var U = {
      uZ: { value: rowZ }, uA: { value: rowA }, uL: { value: lift }, uRain: { value: 0 }, uRise: { value: 0 }, uPA: { value: 1 },
      uSplit: { value: 0 }, uC: { value: -1 }, uH: { value: 1 }, uPx: { value: 2.2 }, uDpr: { value: 1 }
    };
    var pm = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: U, transparent: true, depthWrite: false, blending: TH[th].add ? THREE.AdditiveBlending : THREE.NormalBlending });
    var pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 5; if (n) scene.add(pts);

    // ---------------------------------------------------------------- ridges
    function strip(d, scale, yOff, zo) {   // filled area between the floor and the curve, and its outline
      var v = new Float32Array(NG * 6), l = new Float32Array(NG * 3), idx = [];
      for (var i = 0; i < NG; i++) {
        var x = X(grid[i]), y = Math.min(HMAX * 1.35, d[i] * scale) + (yOff || 0);
        v.set([x, 0, zo || 0, x, y, zo || 0], 6 * i); l.set([x, y, (zo || 0) + 0.008], 3 * i);
        if (i) { var a = 2 * (i - 1); idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      }
      var fg = new THREE.BufferGeometry(); fg.setAttribute("position", new THREE.BufferAttribute(v, 3)); fg.setIndex(idx);
      var lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.BufferAttribute(l, 3));
      return [fg, lg];
    }
    function ribbon(d) {   // the outline as a band with a width, so it stays unbroken and visible in the small window
      var v = [], idx = [], hw = 0.035;
      for (var i = 0; i < NG; i++) {
        var a = Math.max(0, i - 1), b = Math.min(NG - 1, i + 1), dx = X(grid[b]) - X(grid[a]), dy = (d[b] - d[a]) * HS, l = Math.hypot(dx, dy) || 1, x = X(grid[i]), y = Math.min(HMAX * 1.35, d[i] * HS) + hw;
        v.push(x - dy / l * hw, y + dx / l * hw, 0.03, x + dy / l * hw, y - dx / l * hw, 0.03);
        if (i) { var k = 2 * (i - 1); idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
      }
      var g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.setIndex(idx); return g;
    }
    var rid = terms.map(function (t, ti) {
      var g = new THREE.Group(), s = strip(dens[ti], HS);
      var fm = new THREE.MeshBasicMaterial({ color: tc3(t, "fill"), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
      var lm = new THREE.LineBasicMaterial({ color: tc3(t, "line"), transparent: true, opacity: 0, side: THREE.DoubleSide });
      var fill = new THREE.Mesh(s[0], fm), line = mini ? new THREE.Mesh(ribbon(dens[ti]), lm) : new THREE.Line(s[1], lm);
      fill.renderOrder = 1; line.renderOrder = 2;   // every fill first (back to front), so a ridge hides the lines behind it
      g.add(fill); g.add(line); scene.add(g);
      return { g: g, fill: fill, line: line, split: null, t: t };
    });

    // country split (rest of world under the country), arrows and dots
    var arrowM = new THREE.LineBasicMaterial({ color: TH[th].INK, transparent: true, opacity: 0 });
    var headM = new THREE.MeshBasicMaterial({ color: TH[th].INK, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false });
    S.country = function (iso) {
      S.iso = iso;
      var C = D.country(iso), ci = D.cix(iso);
      U.uC.value = ci;
      rid.forEach(function (r, ti) {
        if (r.split) { r.g.remove(r.split); r.split.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material && o.material !== arrowM && o.material !== headM) o.material.dispose(); }); }
        var s = new THREE.Group(), row = C.t[ti], rest = row.r, t = r.t, info = { n: row.n };
        var rs = strip(E.dens(rest.d), HS);
        s.add(new THREE.Mesh(rs[0], new THREE.MeshBasicMaterial({ color: tc3(t, "rf"), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })));
        s.add(new THREE.Line(rs[1], new THREE.LineBasicMaterial({ color: tc3(t, "rl"), transparent: true, opacity: 0 })));
        s.userData.kind = ["rf", "rl"];
        if (row.d) {
          var cs = strip(E.dens(row.d), HS, 0, 0.012);
          s.add(new THREE.Mesh(cs[0], new THREE.MeshBasicMaterial({ color: tc3(t, "cf"), transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })));
          s.add(new THREE.Line(cs[1], new THREE.LineBasicMaterial({ color: tc3(t, "cl"), transparent: true, opacity: 0 })));
          s.userData.kind.push("cf", "cl");
        }
        if (row.n >= D.dotN && rest.n) {   // arrow on the floor, slightly in front of the row
          var x0 = X(Math.log10(rest.p50)), x1 = X(Math.log10(row.p50)), z = 0.16, dir = x1 >= x0 ? 1 : -1, hl = Math.min(0.16, Math.abs(x1 - x0) * 0.6);
          var ag = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x0, 0.01, z), new THREE.Vector3(x1 - dir * hl, 0.01, z)]);
          s.add(new THREE.Line(ag, arrowM));
          var hg = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x1, 0.012, z), new THREE.Vector3(x1 - dir * hl, 0.012, z - 0.08), new THREE.Vector3(x1 - dir * hl, 0.012, z + 0.08)]);
          s.add(new THREE.Mesh(hg, headM));
          s.userData.kind.push("a", "h");
          if (!row.d) {   // few listings: a dot at the country's median
            var dg = new THREE.CircleGeometry(0.07, 18); dg.rotateX(-Math.PI / 2);
            var dot = new THREE.Mesh(dg, new THREE.MeshBasicMaterial({ color: tc3(t, "dot"), transparent: true, opacity: 0, depthWrite: false }));
            dot.position.set(x1, 0.02, z); s.add(dot); s.userData.kind.push("dot");
          }
          info.x0 = x0; info.x1 = x1; info.gap = row.p50 / rest.p50 - 1;
        }
        s.children.forEach(function (o, j) { var kd = s.userData.kind[j]; o.renderOrder = kd === "rf" || kd === "cf" ? 1 : kd === "a" || kd === "h" || kd === "dot" ? 4 : 2; if (kd === "a" || kd === "h" || kd === "dot") o.material.depthTest = false; });
        r.split = s; r.info = info; r.g.add(s);
      });
      S.dirty();
    };

    // median line on the floor (dashed), joining the rows shown
    var medG = new THREE.BufferGeometry(), medM = new THREE.LineDashedMaterial({ color: TH[th].INK, dashSize: 0.12, gapSize: 0.1, transparent: true, opacity: 0, depthTest: false });
    var medL = new THREE.Line(medG, medM); medL.renderOrder = 6; scene.add(medL);
    function medUpd() {
      if (st.med < 0.01) { medL.visible = false; return; }
      var p = [];
      (S.order || []).forEach(function (ti) { p.push(new THREE.Vector3(X(Math.log10(terms[ti].p50)), 0.01, rowZ[ti])); });
      if (p.length < 2) { medL.visible = false; return; }
      if (medL.geometry.getAttribute("position") && medL.geometry.getAttribute("position").count !== p.length) {
        medL.geometry.dispose(); medL.geometry = new THREE.BufferGeometry();
      }
      medL.visible = true; medL.geometry.setFromPoints(p); medL.computeLineDistances();
    }

    // ---------------------------------------------------------------- camera
    var fc = new THREE.PerspectiveCamera(28, 1, 0.1, 300), fv = new THREE.Vector3();
    // the default camera: the floor, the shown rows and the axis fill the frame, with room on the left for the row
    // labels; the target is moved so the box sits in the middle of the free area (three passes)
    S.home = function () {
      var zs = [], ph = S.w < 600, lab = ph ? 0.02 : 0.1, PT = ph ? 0.78 : 0.5, YW = ph ? -0.22 : -0.58, hm = HMAX * S.vs, cp = Math.cos(PT), sp = Math.sin(PT);   // tilted and turned clearly, so the picture reads as 3D (Thinh, 2026-12-15)
      for (var i = 0; i < MAXR; i++) if (rowAt[i] > 0.5) zs.push(rowZt[i]);
      var z0 = zs.length ? Math.min.apply(null, zs) : -DEPTH, pts = [];
      [-W, W].forEach(function (x) { [z0 - 0.2, S.axisZ + 0.3].forEach(function (z) { [0, hm].forEach(function (y) { pts.push([x, y, z]); }); }); });
      fc.aspect = cam.aspect; fc.fov = cam.fov; fc.updateProjectionMatrix();
      var L = -1 + 2 * lab, Rr = 0.97, Tp = 0.9, Bt = -0.84, tx = 0, ty = 0.5, d = 30;
      function bounds(dd) {
        fc.position.set(tx + dd * Math.sin(YW) * cp, ty + dd * sp, dd * Math.cos(YW) * cp); fc.lookAt(tx, ty, 0); fc.updateMatrixWorld();
        var b = [9, -9, 9, -9];
        pts.forEach(function (q) { fv.set(q[0], q[1], q[2]).project(fc); b[0] = Math.min(b[0], fv.x); b[1] = Math.max(b[1], fv.x); b[2] = Math.min(b[2], fv.y); b[3] = Math.max(b[3], fv.y); });
        return b;
      }
      for (var pass = 0; pass < 3; pass++) {
        var lo = 3, hi = 150;
        for (var k = 0; k < 26; k++) {
          var m = (lo + hi) / 2, bb = bounds(m);
          if ((bb[1] - bb[0]) <= (Rr - L) && (bb[3] - bb[2]) <= (Tp - Bt)) hi = m; else lo = m;
        }
        d = hi;
        var bx = bounds(d), wpx = (2 * W) / Math.max(0.01, bx[1] - bx[0]);
        tx -= ((L + Rr) / 2 - (bx[0] + bx[1]) / 2) * wpx;
        ty -= ((Tp + Bt) / 2 - (bx[2] + bx[3]) / 2) * (HMAX + 2) / Math.max(0.01, bx[3] - bx[2]) * 0.5;
      }
      return { yaw: YW, pitch: PT, dist: d * 1.02, tx: tx, ty: ty, tz: 0 };
    };
    S.fit = function () { return S.home().dist; };
    function place() {
      var cp = Math.cos(st.pitch);
      cam.position.set(st.tx + st.dist * Math.sin(st.yaw) * cp, st.ty + st.dist * Math.sin(st.pitch), st.tz + st.dist * Math.cos(st.yaw) * cp);
      cam.lookAt(st.tx, st.ty, st.tz);
      cam.updateMatrixWorld();
    }
    S.place = place;
    var Vt = new THREE.Vector3();
    S.project = function (x, y, z) {
      Vt.set(x, y, z).project(cam);
      return [(Vt.x + 1) / 2 * S.w, (1 - Vt.y) / 2 * S.h, Vt.z];
    };

    // ---------------------------------------------------------------- size and loop
    S.resize = function (w0, h0) {
      var w = box ? box.clientWidth : w0, h = box ? box.clientHeight : h0; if (!w || !h) return;
      var dpr = Math.min(window.devicePixelRatio || 1, 2.5);
      S.w = w; S.h = h; S.dpr = dpr;
      if (R) { R.setPixelRatio(dpr); R.setSize(w, h, false); ov.width = Math.round(w * dpr); ov.height = Math.round(h * dpr); }
      cam.aspect = w / h; cam.updateProjectionMatrix();
      U.uDpr.value = dpr; U.uPx.value = w < 600 ? 1.7 : 2.2;
      S.dirty();
    };
    var raf = 0, frames = [];
    S.frames = frames;
    var want = false;
    S.dirty = function () { if (!R) { want = true; return; } if (!raf && !S.lost) raf = requestAnimationFrame(frame); };
    function frame(now) {
      raf = 0;
      var t0 = performance.now(), busy = advance(now);
      R.render(scene, cam);
      if (S.onFrame) S.onFrame();
      frames.push(performance.now() - t0); if (frames.length > 600) frames.shift();
      if (busy) S.dirty();
    }
    S.advance = function () { var b = advance(performance.now()) || want; want = false; return b; };   // mini: state only, the page renders
    function advance(now) {   // tweens, rows and uniforms; true while something still moves
      var busy = false, BRT = S.bright;
      for (var k in tw) {
        var q = tw[k], u = (now - q.t0) / q.ms;
        if (u < 0) { busy = true; continue; }
        if (u >= 1) { st[k] = q.b; delete tw[k]; continue; }
        u = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
        st[k] = q.a + (q.b - q.a) * u; busy = true;
      }
      var k2 = rowMs ? Math.min(1, 16 / rowMs * 4) : 1;
      for (var i = 0; i < MAXR; i++) {
        var dz = rowZt[i] - rowZ[i], da = rowAt[i] - rowA[i], dl = liftT[i] - lift[i];
        if (Math.abs(dz) > 1e-3 || Math.abs(da) > 1e-3 || Math.abs(dl) > 1e-3) {
          var kk = E.reduced() ? 1 : k2;
          rowZ[i] += dz * kk; rowA[i] += da * kk; lift[i] += dl * (E.reduced() ? 1 : 0.25); busy = true;
        } else { rowZ[i] = rowZt[i]; rowA[i] = rowAt[i]; lift[i] = liftT[i]; }
      }
      U.uRain.value = st.rain; U.uRise.value = st.rise; U.uPA.value = st.pa * BRT; U.uH.value = S.vs; U.uSplit.value = st.split;
      rid.forEach(function (r, ti) {
        var a = rowA[ti]; r.g.position.set(0, lift[ti], rowZ[ti]); r.g.scale.y = S.vs * (mini ? Math.max(0.001, st.grow) : 1); r.g.visible = a > 0.01;
        a *= BRT;
        r.fill.material.opacity = st.fill * a * 0.96 * (1 - st.split);
        r.fill.material.depthWrite = r.fill.material.opacity > 0.7;   // a faded ridge must not hide what is behind it
        r.line.material.opacity = st.line * a * (1 - st.split);
        if (r.split) r.split.children.forEach(function (o, j) {
          var kd = r.split.userData.kind[j];
          o.material.opacity = kd === "rf" ? st.split * a * 0.96 : kd === "rl" ? st.split * a : kd === "cf" ? st.split * a * 0.92 :
            kd === "cl" ? st.split * a : kd === "dot" ? st.split * a : 1;
          if (kd === "rf" || kd === "cf") o.material.depthWrite = o.material.opacity > 0.7;
        });
      });
      arrowM.opacity = headM.opacity = st.arrow * BRT;
      medM.opacity = st.med * BRT; medUpd();
      place();
      return busy;
    }

    // ---------------------------------------------------------------- hit test on projected rows (front first)
    S.hit = function (px, py) {
      var best = -1;
      var order = (S.order || []).slice().sort(function (a, b) { return rowZ[b] - rowZ[a]; });
      for (var oi = 0; oi < order.length; oi++) {
        var ti = order[oi]; if (rowA[ti] < 0.5) continue;
        var r = rid[ti], d = dens[ti];
        if (st.split > 0.5 && S.iso) { var C = D.country(S.iso); d = E.dens(C.t[ti].r.d); }
        var poly = [], z = rowZ[ti];
        for (var i = 0; i < NG; i += 4) { var p = S.project(X(grid[i]), Math.max(0.06, Math.min(HMAX * 1.35, d[i] * HS) * S.vs) + lift[ti], z); poly.push(p); }
        for (var j = NG - 1; j >= 0; j -= 8) { var q = S.project(X(grid[j]), 0, z + 0.12); poly.push(q); }
        if (inPoly(px, py, poly)) { best = ti; break; }
      }
      return best;
    };
    function inPoly(x, y, p) {
      var c = false;
      for (var i = 0, j = p.length - 1; i < p.length; j = i++) {
        if (((p[i][1] > y) !== (p[j][1] > y)) && (x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0])) c = !c;
      }
      return c;
    }
    S.median = function (ti) { return X(Math.log10(terms[ti].p50)); };
    S.info = function (ti) { return rid[ti].info; };
    S.peak = function (ti) { var d = dens[ti], m = 0; for (var i = 0; i < d.length; i++) m = Math.max(m, d[i]); return Math.min(HMAX * 1.35, m * HS); };

    // ---------------------------------------------------------------- theme switch: recolour everything in place
    S.theme = function (k) {
      th = TH[k] ? k : "dark"; var T = TH[th];
      if (R) R.setClearColor(T.BG, 1);
      gm.color.set(T.RULE); am.color.set(T.AXIS);
      arrowM.color.set(T.INK); headM.color.set(T.INK); medM.color.set(T.INK);
      pm.blending = T.add ? THREE.AdditiveBlending : THREE.NormalBlending; pm.needsUpdate = true;
      var nc = terms.map(function (t) { return [tc3(t, "pA"), tc3(t, "pD"), tc3(t, "pL")]; });
      for (var i = 0; i < n; i++) {
        var c = nc[P.term[i]];
        cA[3 * i] = c[0].r; cA[3 * i + 1] = c[0].g; cA[3 * i + 2] = c[0].b;
        cD[3 * i] = c[1].r; cD[3 * i + 1] = c[1].g; cD[3 * i + 2] = c[1].b;
        cL[3 * i] = c[2].r; cL[3 * i + 1] = c[2].g; cL[3 * i + 2] = c[2].b;
      }
      ["aCol", "aColD", "aColL"].forEach(function (a) { pg.getAttribute(a).needsUpdate = true; });
      rid.forEach(function (r) { r.fill.material.color.copy(tc3(r.t, "fill")); r.line.material.color.copy(tc3(r.t, "line")); });
      if (S.iso) S.country(S.iso);
      S.dirty();
    };

    // ---------------------------------------------------------------- context loss
    S.bg = function () { return "#" + ("00000" + TH[th].BG.toString(16)).slice(-6); };
    S.themeNow = function () { return th; };
    S.dispose = function () {
      cancelAnimationFrame(raf);
      scene.traverse(function (ob) { if (ob.geometry) ob.geometry.dispose(); if (ob.material) ob.material.dispose(); });
      if (R) { R.dispose(); box.remove(); }
    };
    if (R) {
      cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); S.lost = true; if (S.onLost) S.onLost(); });
      cv.addEventListener("webglcontextrestored", function () { S.lost = false; if (S.onLost) S.onLost(); S.dirty(); });
      if (window.ResizeObserver) new ResizeObserver(function () { S.resize(); }).observe(box);
      S.resize();
    } else S.resize(o.w || 400, o.h || 300);
    var h0 = S.home(); for (var hk in h0) st[hk] = h0[hk];
    return S;
  }

  // ---------------------------------------------------------------- the overview's window: EC.scenes.etsy (contract in AGENT_COMMON_E.md)
  E.add({ et_w_c: "Sellers from {c}", et_w_r: "Everyone else", et_w_n: "Listings", et_w_gap: "Gap of {c}'s median" },
    { et_w_c: "Người bán từ {c}", et_w_r: "Những người bán khác", et_w_n: "Số tin đăng", et_w_gap: "Chênh lệch trung vị của {c}" });
  E.scenes = E.scenes || {};
  E.scenes.etsy = function (THREE, data, opts) {
    opts = opts || {};
    var th = opts.theme === "light" || opts.theme === "dark" ? opts.theme : opts.dark === false ? "light" : "dark";
    var g = data.grid, grid = [], i; for (i = 0; i < g.n; i++) grid.push(g.x0 + (g.x1 - g.x0) * i / (g.n - 1));
    var fb = E.pcol ? E.pcol("etsy") : "#a8740f";
    var terms = data.terms.map(function (t, k) { return { i: k, id: t.id, label_en: t.label_en, label_vi: t.label_vi, line: t.line || fb, dark: t.dark || fb, p50: t.r.p50, n: t.n }; });
    var cd = data.terms.map(function (t) { return E.dens(t.c.d); }), rd = data.terms.map(function (t) { return E.dens(t.r.d); });
    // the window's number is the spread, so its ridges are every listing of the term: the country and the rest pooled by
    // their listing counts (each series integrates to one, so the pool does too), as the hero's spread view draws them
    var all = data.terms.map(function (t, k) { var a = t.c.n, b = t.r.n, s = a + b || 1; return rd[k].map(function (v, j) { return (a * cd[k][j] + b * v) / s; }); });
    var C = { t: data.terms.map(function (t, k) { return { n: t.c.n, p50: t.c.p50, d: t.c.d, r: { n: t.r.n, p50: t.r.p50, d: t.r.d } }; }) };
    var D = { terms: terms, grid: grid, dens: all, dotN: 1, country: function () { return C; }, cix: function () { return -1; }, P: data.P };   // data.P = the five terms' listings (added by the overview; none: ridges only)
    var S = make(THREE, D, { mini: true, theme: th, w: 400, h: 300 }), order = terms.map(function (t) { return t.i; }), t0 = null, cyc = 0;
    S.rows(order, 0); S.country(data.country);
    S.to({ rain: 1, rise: 1, pa: data.P ? 0.7 : 0, fill: 1, line: 1, med: 0, split: 0, arrow: 0 }, 0);   // the spread state from the first frame: no rain, no split
    var home = function () { var h = S.home(); S.to(h, 0); };
    home();
    function cname() { return E.vi() ? data.country_vi : data.country_en; }
    return {
      scene: S.scene, camera: S.cam,
      resize: function (w, h) { if (w > 0 && h > 0) { S.resize(w, h); S.rows(order, 0); home(); S.advance(); } /* advance: rows and camera in place now, before the page fits the view; under reduced motion no later tick comes */ },
      tick: function (dt, t) {
        if (!E.reduced() && t > 0) {   // as the chapter's opening: the curves rise and the listings drop in; every 16 s the drops fall again
          if (t0 == null) { t0 = t; S.st.grow = 0; S.st.rain = 0; S.to({ grow: 1 }, 1300, 150); S.to({ rain: 1 }, 2200, 500); }
          else if (data.P) {
            var c = Math.floor((t - t0) / 16), f = (t - t0) % 16;
            if (c >= cyc && f > 15.2 && cyc === c) { cyc = c + 1; S.to({ pa: 0 }, 600); }
            else if (cyc === c && c > 0 && S.st.pa < 0.01) { S.st.rain = 0; S.st.pa = 0.7; S.to({ rain: 1 }, 2400); }
          }
        }
        return S.advance();
      },
      setStep: function () { /* one state: the spread of every term, ridges of all listings */ },
      setBright: function (b) { S.bright = Math.max(0, Math.min(1, +b)); S.dirty(); },
      setTheme: function (k) { if (k === "light" || k === "dark") { S.theme(k); S.dirty(); } },
      bg: function () { return S.bg(); },
      // term names (x, y = centre, CSS px): above the thin right tail of each row in the upright window, so that no name covers a
      // curve; at the left end in a wide one. The upright window also names two prices on the axis.
      labels: function () {
        var out = [], up = S.vs > 1;
        order.forEach(function (ti) {
          var p = S.project(up ? S.W : -S.W, 0, S.rowZ(ti)), s = E.vi() ? terms[ti].label_vi : terms[ti].label_en, tw = s.length * 6.4 + 6;
          out.push({ x: up ? p[0] - tw / 2 : p[0] + tw / 2 + 2, y: p[1] - (up ? 11 : 9), text: s, cls: "" });
        });
        if (up) S.ticks.forEach(function (k) { if (k.v !== 10 && k.v !== 100) return; var q = S.project(k.x, 0, S.axisZ); out.push({ x: q[0], y: q[1] + 11, text: E.usd(k.v, 0), cls: "" }); });
        return out;
      },
      pick: function (x, y) {
        var ti = S.hit(x, y); if (ti < 0) return null;
        var r = C.t[ti], cn = cname();
        return { title: E.vi() ? terms[ti].label_vi : terms[ti].label_en, rows: [[E.t("et_w_c", { c: cn }), E.usd(r.p50)], [E.t("et_w_r"), E.usd(r.r.p50)],
          [E.t("et_w_gap", { c: cn }), E.spct ? E.spct(r.p50 / r.r.p50 - 1) : E.pct(r.p50 / r.r.p50 - 1)], [E.t("et_w_n"), E.nf(r.n + r.r.n)]] };
      },
      dispose: function () { S.dispose(); }
    };
  };
})();
