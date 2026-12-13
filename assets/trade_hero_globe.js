/* Trade atlas hero, part 2 of 6: the globe (TA.H.globe). three.js 0.170 (ES module from jsDelivr, unpkg as fallback),
   loaded only when the hero comes near. Every dot is one vertex of a THREE.Points: its place along its route (64
   points evenly spaced, in a float texture) is computed in the vertex shader, so 8,000 dots cost almost nothing.
   - 3D globe by default; 2D morphs the sphere into an Equal Earth map in the same shader, fitted to the frame, cut at
     the meridian opposite its centre (Asia-Pacific 150E, Europe-Africa 20E or the Americas 90W).
   - Land: five quiet tones (no two neighbours alike, country_tone.json) or exports of the year shown (one hue, log).
   - The plain wheel never zooms (+ / -, Ctrl or Cmd + wheel, two fingers). Hover lights a border; a click on a
     country keeps its flows bright and dims the others to 20% (G.focus).
   - Overlay canvas: key-flow arcs, flash, COVID ring, leaders, 2D route lines, chosen outlines, reduced-motion lines.
   - GPU safety (2026-12-14, a laptop lost WebGL after several countries were chosen): default power preference (no
     switch to a second GPU), the land texture on a CPU canvas (no GPU read-back on upload), context loss handled. */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  var V = "0.170.0", threeP = null, RAD = Math.PI / 180;
  X.loadThree = function () {
    if (threeP) return threeP;
    var urls = ["https://cdn.jsdelivr.net/npm/three@" + V + "/build/three.module.min.js", "https://unpkg.com/three@" + V + "/build/three.module.min.js"];
    threeP = import(urls[0]).catch(function () { return import(urls[1]); });
    threeP.catch(function () { threeP = null; });
    return threeP;
  };
  // the probe context is given back at once: Chrome keeps about 16 live WebGL contexts per page
  X.glOK = function () { try { var g = document.createElement("canvas").getContext("webgl2"), x = g && g.getExtension("WEBGL_lose_context"); if (x) x.loseContext(); return !!g; } catch (e) { return false; } };
  // Equal Earth (Savric, Patterson and Jenny 2018), the same formula as d3.geoEqualEarthRaw, half scale
  var EE = "vec2 ee(float lr, float la){ float l = asin(.8660254 * sin(radians(la))), l2 = l * l, l6 = l2 * l2 * l2;" +
    " return .5 * vec2(radians(lr) * cos(l) / (.8660254 * (1.340264 - .243318 * l2 + l6 * (.006251 + .034164 * l2))), l * (1.340264 - .081106 * l2 + l6 * (.000893 + .003796 * l2))); }\n";
  var SPH = "vec3 sph(vec2 ll){ float lo = radians(ll.x), la = radians(ll.y); return vec3(cos(la) * sin(lo), sin(la), cos(la) * cos(lo)); }\n" + EE;
  var VS_E = SPH + [
    "attribute vec2 aLL; uniform mat3 uRot; uniform float uMorph, uLon0; varying vec2 vUv; varying float vZ;",
    "void main() { vec2 ll = vec2(aLL.x + uLon0, aLL.y); vec3 ps = uRot * sph(ll); vec3 pf = vec3(ee(aLL.x, aLL.y), 0.);",
    "  vUv = vec2((ll.x + 180.) / 360., (ll.y + 90.) / 180.); vZ = ps.z;",
    "  gl_Position = projectionMatrix * modelViewMatrix * vec4(mix(ps, pf, uMorph), 1.); }"].join("\n");
  var FS_E = "uniform sampler2D uTex; uniform float uMorph, uHz, uRim; varying vec2 vUv; varying float vZ;\n" +
    "void main() { vec4 c = texture2D(uTex, vUv); float rim = mix(smoothstep(uHz - .02, uHz + .5, vZ), 1., uMorph); gl_FragColor = vec4(c.rgb * mix(uRim, 1., rim), 1.); }";
  var VS_D = SPH + [
    "uniform highp sampler2D uR; uniform mat3 uRot; uniform float uT, uMix, uMorph, uLon0, uHz, uFoc, uDpr, uFade, uSz2;",
    "in float aRoute, aPhase, aSpeed, aA0, aA1, aE, aI, aSz; in vec3 aCol; out vec4 vC;",
    "void main() {",
    "  float s = fract(uT * aSpeed + aPhase), f = s * 63.; int i0 = int(f); int i1 = min(i0 + 1, 63); int r = int(aRoute + .5);",
    "  int col = (r - (r / 32) * 32) * 64; int row = r / 32;",
    "  vec2 ll = mix(texelFetch(uR, ivec2(col + i0, row), 0).xy, texelFetch(uR, ivec2(col + i1, row), 0).xy, fract(f));",
    "  vec3 ps = uRot * sph(ll) * 1.004; float lr = mod(ll.x - uLon0 + 540., 360.) - 180.;",
    "  vec3 p = mix(ps, vec3(ee(lr, ll.y), .002), uMorph);",
    "  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.);",
    "  float face = mix(smoothstep(uHz - .05, uHz + .12, ps.z), 1., uMorph);",
    "  float a = mix(aA0, aA1, uMix) * mix(.12, 1., face) * uFade * smoothstep(0., .03, s) * (1. - smoothstep(.97, 1., s));",
    "  if (uFoc > -.5 && abs(aE - uFoc) > .5 && abs(aI - uFoc) > .5) a *= .2;",
    "  vC = vec4(aCol, a); gl_PointSize = aSz * uDpr * mix(mix(.7, 1., face), uSz2, uMorph); }"].join("\n");
  var FS_D3 = "in vec4 vC; out highp vec4 oC; void main() { float d = length(gl_PointCoord - .5); if (d > .5 || vC.a < .004) discard; oC = vec4(vC.rgb, vC.a * (1. - smoothstep(.28, .5, d))); }";
  var A1 = 1.340264, A2 = -0.081106, A3 = 0.000893, A4 = 0.003796, M3 = Math.sqrt(3) / 2;
  function ee(lr, la) {   // [x, y] of the 2D map, the same as the shader
    var l = Math.asin(M3 * Math.sin(la * RAD)), l2 = l * l, l6 = l2 * l2 * l2;
    return [0.5 * lr * RAD * Math.cos(l) / (M3 * (A1 + 3 * A2 * l2 + l6 * (7 * A3 + 9 * A4 * l2))), 0.5 * l * (A1 + A2 * l2 + l6 * (A3 + A4 * l2))];
  }
  // horizontal over vertical scale of the map at a latitude (names on the 2D map are widened by its inverse)
  function eeAsp(la) { var a = ee(1, la), b = ee(0, la + 0.5), c = ee(0, la - 0.5); return (a[0] / RAD) / ((b[1] - c[1]) / RAD); }
  var EEW = ee(180, 0)[0], EEH = ee(0, 90)[1];
  X.CENTRES = [["ap", 150], ["ea", 20], ["am", -90]];

  var hexC = {};
  function hex3(c) { if (!hexC[c]) { var r = d3.rgb(c); hexC[c] = [r.r / 255, r.g / 255, r.b / 255]; } return hexC[c]; }
  X.globe = function (host) {
    return Promise.all([X.loadThree(), X.ready, fetch("data/carbon/geo.json").then(function (r) { return r.json(); }), X.load("country_tone")]).then(function (a) {
      return make(host, a[0], a[2], a[3]);
    });
  };
  // polygons wound the wrong way cover the whole sphere for d3 (Vatican, San Marino, Uzbekistan, Tajikistan,
  // Azerbaijan, IOA in data/carbon/geo.json): any polygon with an area above 2 pi gets its rings reversed
  function rewind(feats) {
    var fixed = [];
    feats.forEach(function (f) {
      var g = f.geometry; if (!g) return;
      var polys = g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : [], hit = false;
      polys.forEach(function (c) {
        if (d3.geoArea({ type: "Polygon", coordinates: c }) > 2 * Math.PI) { c.forEach(function (r) { r.reverse(); }); hit = true; }
      });
      if (hit) fixed.push(f.properties.k);
    });
    return fixed;
  }

  function make(host, THREE, topo, toneF) {
    var G = { THREE: THREE }, phone = X.phone(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    var reduced = X.reduced();
    var box = T.el("div", "th-gl"); host.appendChild(box);
    var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setPixelRatio(dpr); renderer.setClearColor(X.SPACE, 1);
    var cv = renderer.domElement; cv.className = "th-cv"; cv.setAttribute("role", "img"); box.appendChild(cv);
    var ov = T.el("canvas", "th-ov"); box.appendChild(ov); var ctx = ov.getContext("2d");
    var labs = T.el("div", "th-labs"); box.appendChild(labs);
    G.box = box; G.cv = cv;
    cv.addEventListener("webglcontextlost", function () { G.lost = true; if (G.onLost) G.onLost(); });   // three.js prevents the default
    cv.addEventListener("webglcontextrestored", function () { G.lost = false; tex.needsUpdate = true; st.dirty = true; kick(); if (G.onLost) G.onLost(); });
    var scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 0.05, 50);
    cam.position.set(0, 0, 4);
    var st = { lon0: 60, lat0: 22, shift: 0, zoom: 1, panY: 0, morph: 0, morphTo: 0, dirty: true };
    G.st = st;
    var rot = new THREE.Matrix3();
    var U = { uRot: { value: rot }, uMorph: { value: 0 }, uLon0: { value: 0 }, uHz: { value: 0.25 } };

    // ---------------------------------------------------------------- earth texture (Canvas 2D, equirectangular)
    var TW = phone ? 2048 : 4096, tc = document.createElement("canvas"); tc.width = TW; tc.height = TW / 2;
    var tx = tc.getContext("2d", { willReadFrequently: true }), proj = d3.geoEquirectangular().scale(TW / (2 * Math.PI)).translate([TW / 2, TW / 4]);
    var feats = topojson.feature(topo, topo.objects.geo).features.filter(function (f) { return f.properties && f.properties.t === "c"; });
    X.rewound = rewind(feats); G.feats = feats;
    var gp = d3.geoPath(proj), paths = feats.map(function (f) { return new Path2D(gp(f) || ""); });
    var bounds = feats.map(function (f) { return d3.geoBounds(f); });
    X.cid = {}; X.ciso = []; var fIdx = {};
    feats.forEach(function (f, i) { var k = f.properties.k; (fIdx[k] = fIdx[k] || []).push(i); if (X.cid[k] == null) { X.cid[k] = X.ciso.length; X.ciso.push(k); } });
    Object.keys(X.PTS).forEach(function (k) { if (X.cid[k] == null) { X.cid[k] = X.ciso.length; X.ciso.push(k); } });
    var tex = new THREE.CanvasTexture(tc); tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = 4;
    var land = { mode: "map", y: X.Y1 }, hovIso = null, focIso = null, selSet = [];
    var toneOf = (toneF && toneF.t) || {};
    X.toneOf = toneOf;
    // exports of the year shown, thousand US$ (the site's country file, BACI totals): log scale from US$ 100 m
    G.expScale = function (y) {
      var CX = (T.C && T.C.X) || {}, yi = y - X.Y0, mx = 1e5;
      Object.keys(CX).forEach(function (k) { if (CX[k][yi] > mx) mx = CX[k][yi]; });
      var ip = d3.interpolateRgb(X.EXPR[0], X.EXPR[1]);
      return { lo: 1e5, hi: mx, f: function (v) { return ip(Math.max(0, Math.min(1, Math.log(v / 1e5) / Math.log(mx / 1e5)))); } };
    };
    function paintTex() {
      tx.fillStyle = X.OCEAN; tx.fillRect(0, 0, TW, TW / 2);
      var es = land.mode === "exp" ? G.expScale(land.y) : null, CX = (T.C && T.C.X) || {}, yi = land.y - X.Y0;
      feats.forEach(function (f, i) {
        var k = f.properties.k, c;
        if (es) { var v = CX[k] && CX[k][yi]; c = v > 0 ? es.f(Math.max(v, 1e5)) : X.NOEX; }
        else c = (G.landFill && G.landFill(k)) || (G.selFill && G.selFill.indexOf(k) >= 0 ? X.SELF : X.TONES[(toneOf[k] || 0) % 5]);
        tx.fillStyle = c; tx.fill(paths[i]);
      });
      tx.save(); tx.beginPath(); tx.rect(3, 0, TW - 6, TW / 2); tx.clip();   // no stroke on the cut at 180 degrees
      tx.lineWidth = Math.max(phone ? 1.7 : 0, TW / 4096 * 2.1); tx.strokeStyle = X.BORDER; tx.globalAlpha = 0.95; tx.lineJoin = "round";
      paths.forEach(function (p) { tx.stroke(p); });
      tx.restore();
      drawNames();
      tex.needsUpdate = true; st.dirty = true; kick();
    }
    G.setLand = function (mode, y) {
      if (land.mode === mode && (mode !== "exp" || land.y === y)) { land.y = y; return; }
      land.mode = mode; land.y = y; paintTex();
    };
    G.land = function () { return land.mode; };
    G.repaint = function () { paintTex(); };
    G.retheme = function () { renderer.setClearColor(X.SPACE, 1); G.rim.value = X.RIM; paintTex(); st.dirty = true; };   // after X.setTheme

    var flatNames = false, hideNames = {}, names = X.nameDrawer(feats, proj, TW, phone, eeAsp);
    function drawNames() { names(tx, flatNames, hideNames); }
    paintTex();
    if (document.fonts && document.fonts.load) document.fonts.load('500 16px "Be Vietnam Pro"').then(function () { paintTex(); }, function () { /* keep the fallback font */ });
    T.onLang(function () { paintTex(); });
    G.setShare = function (m) {   // one-product mode (explore): countries by share, in one light tone
      var mx = 0; if (m) Object.keys(m).forEach(function (k) { mx = Math.max(mx, m[k]); });
      var ramp = d3.interpolateRgb(X.LAND, X.SHARE), had = !!G.landFill;
      G.landFill = m ? function (k) { var s = m[k]; return s > 0 && mx > 0 ? ramp(Math.sqrt(s / mx)) : X.LAND; } : null;
      if (m || had) paintTex();
    };

    var gg = new THREE.BufferGeometry(), NX = 181, NY = 91, ll = new Float32Array(NX * NY * 2), idx = [];
    for (var j = 0; j < NY; j++) for (var i = 0; i < NX; i++) { ll[(j * NX + i) * 2] = -180 + i * 2; ll[(j * NX + i) * 2 + 1] = -90 + j * 2; }
    for (j = 0; j < NY - 1; j++) for (i = 0; i < NX - 1; i++) { var q = j * NX + i; idx.push(q, q + 1, q + NX, q + 1, q + NX + 1, q + NX); }
    gg.setAttribute("position", new THREE.BufferAttribute(new Float32Array(NX * NY * 3), 3));
    gg.setAttribute("aLL", new THREE.BufferAttribute(ll, 2)); gg.setIndex(idx);
    var earth = new THREE.Mesh(gg, new THREE.ShaderMaterial({ uniforms: Object.assign({ uTex: { value: tex }, uRim: G.rim = { value: X.RIM } }, U), vertexShader: VS_E, fragmentShader: FS_E, side: THREE.DoubleSide }));
    earth.frustumCulled = false; scene.add(earth);

    // ---------------------------------------------------------------- routes texture and dots
    var rtex = null, rver = -1;
    function routeTex() {
      if (rver === X.R.ver) return;
      if (rtex) rtex.dispose();
      rtex = new THREE.DataTexture(X.R.ll, 32 * X.NS, X.R.cap / 32, THREE.RGFormat, THREE.FloatType);
      rtex.needsUpdate = true; rver = X.R.ver; DU.uR.value = rtex;
    }
    var DU = Object.assign({ uR: { value: null }, uT: { value: 0 }, uMix: { value: 1 }, uFoc: { value: -1 }, uDpr: { value: dpr }, uFade: { value: 1 }, uSz2: { value: 1.25 } }, U);
    var dmat = new THREE.ShaderMaterial({ uniforms: DU, vertexShader: VS_D, fragmentShader: FS_D3, transparent: true, depthTest: false, depthWrite: false, glslVersion: THREE.GLSL3 });
    var AT = [["aRoute", 1], ["aPhase", 1], ["aSpeed", 1], ["aA0", 1], ["aA1", 1], ["aE", 1], ["aI", 1], ["aSz", 1], ["aCol", 3]];
    var cap = 0, dgeo = null, dots = null, inst = { n: 0 }, cur = {}, items = [], iver = 0;
    function grow(n) {
      if (n <= cap) return;
      cap = Math.ceil(n * 1.4);
      if (dots) { scene.remove(dots); dgeo.dispose(); }
      dgeo = new THREE.BufferGeometry();
      dgeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(cap * 3), 3));
      AT.forEach(function (a) { dgeo.setAttribute(a[0], new THREE.BufferAttribute(new Float32Array(cap * a[1]), a[1])); });
      dots = new THREE.Points(dgeo, dmat); dots.frustumCulled = false; dots.renderOrder = 2; scene.add(dots);
      inst = { n: 0 };
    }
    // items: [{key, e, i, g, v, route, col (hex, default the group colour), a (alpha, default 1), big}]
    G.setItems = function (list, unit, ms) {
      routeTex(); st.unit = unit;
      X.alloc(list, unit);
      var nxt = {}, keys = [], n = 0, sz = phone ? 2.9 : 2.6;
      list.forEach(function (it) { if (it.route >= 0) { nxt[it.key] = it; } });
      var all = Object.keys(cur).concat(Object.keys(nxt).filter(function (k) { return !cur[k]; }));
      all.forEach(function (k) { var a = cur[k], b = nxt[k]; n += Math.max(a ? a.n : 0, b ? b.n : 0); keys.push(k); });
      grow(n);
      var A = {}; AT.forEach(function (a) { A[a[0]] = dgeo.getAttribute(a[0]).array; });
      var p = 0; items = [];
      keys.forEach(function (k) {
        var a = cur[k], b = nxt[k], it = b || a, na = a ? a.n : 0, nb = b ? b.n : 0, m = Math.max(na, nb);
        if (!m) return;
        var h = X.hash(k), spd = X.SPEED / X.R.len[it.route], c = hex3(it.col || X.GCOL[it.g]);
        var fa = a ? (a.a == null ? 1 : a.a) : 0, fb = b ? (b.a == null ? 1 : b.a) : 0;
        items.push({ it: it, p0: p, m: m });
        for (var d = 0; d < m; d++, p++) {
          A.aRoute[p] = it.route; A.aPhase[p] = (h + d * 0.6180339) % 1; A.aSpeed[p] = spd;
          A.aA0[p] = d < na ? fa : 0; A.aA1[p] = d < nb ? fb : 0;
          A.aE[p] = X.cid[it.e] != null ? X.cid[it.e] : -9; A.aI[p] = X.cid[it.i] != null ? X.cid[it.i] : -9;
          A.aSz[p] = sz * (it.big || 1); A.aCol[p * 3] = c[0]; A.aCol[p * 3 + 1] = c[1]; A.aCol[p * 3 + 2] = c[2];
        }
      });
      AT.forEach(function (a) { var at = dgeo.getAttribute(a[0]); at.needsUpdate = true; });
      dgeo.setDrawRange(0, p); inst.n = p;
      cur = nxt; iver++;
      DU.uMix.value = 0; st.mixT0 = performance.now(); st.mixDur = reduced ? 1 : (ms == null ? 700 : ms);
      G.items = list; st.dirty = true; kick();
    };
    G.dotCount = function () { var s = 0; Object.keys(cur).forEach(function (k) { s += cur[k].n; }); return s; };

    // ---------------------------------------------------------------- camera and projection
    var W = 1, H = 1;
    function baseD() {
      var f = Math.tan(cam.fov * RAD / 2), asp = W / H;
      var dg = 1.22 / f / Math.min(1, asp), df = Math.max(EEH / f, EEW / (f * asp)) * 1.03;   // 2D: the whole map fits
      return dg + (df - dg) * st.morph;
    }
    function setRot() {
      var a = st.lat0 * RAD, b = -st.lon0 * RAD, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
      rot.set(cb, 0, sb, sa * sb, ca, -sa * cb, -ca * sb, sa, ca * cb);   // Rx(lat0) * Ry(-lon0)
      U.uLon0.value = st.lon0;
    }
    var pv = new THREE.Matrix4();
    function camUpdate() {
      var lim = EEH * Math.max(0, 1 - 1 / st.zoom);
      st.panY = Math.max(-lim, Math.min(lim, st.panY));
      cam.position.set(0, st.panY * st.morph, baseD() / st.zoom); cam.updateMatrixWorld();
      if (st.shift) cam.setViewOffset(W, H, 0, st.shift * H, W, H); else cam.clearViewOffset();
      cam.updateProjectionMatrix();
      pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
      U.uHz.value = 1 / cam.position.z; setRot(); U.uMorph.value = st.morph;
    }
    // [lon, lat] -> {x, y (css px), f (1 front, 0 back), lr}; rel: lon is already relative to the centre
    function P(lon, lat, rel) {
      var lr = rel ? lon : ((lon - st.lon0 + 540) % 360 + 360) % 360 - 180, m = st.morph, e = rot.elements;
      var lo = (lr + st.lon0) * RAD, la = lat * RAD, x = Math.cos(la) * Math.sin(lo), y = Math.sin(la), z = Math.cos(la) * Math.cos(lo);
      var sx = e[0] * x + e[3] * y + e[6] * z, sy = e[1] * x + e[4] * y + e[7] * z, sz = e[2] * x + e[5] * y + e[8] * z;
      var fl = m > 0 ? ee(lr, lat) : [0, 0];
      var px = sx * (1 - m) + fl[0] * m, py = sy * (1 - m) + fl[1] * m, pz = sz * (1 - m);
      var M = pv.elements, cw = M[3] * px + M[7] * py + M[11] * pz + M[15];
      var nx = (M[0] * px + M[4] * py + M[8] * pz + M[12]) / cw, ny = (M[1] * px + M[5] * py + M[9] * pz + M[13]) / cw;
      var f = m > 0.5 ? 1 : Math.max(0, Math.min(1, (sz - U.uHz.value + 0.05) / 0.17));
      return { x: (nx + 1) / 2 * W, y: (1 - ny) / 2 * H, f: f, lr: lr };
    }
    G.P = P;
    function resize() {
      W = Math.max(1, box.clientWidth); H = Math.max(1, box.clientHeight);
      renderer.setSize(W, H, false); cv.style.width = W + "px"; cv.style.height = H + "px";
      ov.width = Math.round(W * dpr); ov.height = Math.round(H * dpr); ov.style.width = W + "px"; ov.style.height = H + "px";
      cam.aspect = W / H; st.dirty = true; bgKey = ""; kick();
      if (G.onResize) G.onResize(W, H);
    }
    G.resize = resize;
    if (window.ResizeObserver) new ResizeObserver(function () { resize(); }).observe(box); else window.addEventListener("resize", resize);

    // ---------------------------------------------------------------- overlay
    var fx = [], arcs = [], arcT0 = 0, arcDur = 1, drawn = [], labItems = [];
    G.flash = function (routes) {
      if (reduced || !routes.length) return;
      var seen = {};
      fx.push({ t0: performance.now(), dur: 800, routes: routes.filter(function (r) { if (seen[r] || r < 0) return false; seen[r] = 1; return true; }) });
      kick();
    };
    G.ring = function (lon, lat) { if (reduced) return; fx.push({ t0: performance.now(), dur: 1500, ring: [lon, lat] }); kick(); };
    // the samples of route r between a and b (0..1), as [lon, lat]
    function routeLL(r, a, b) {
      var out = [], base = r * X.NS * 2, n0 = Math.max(0, Math.floor(a * 63)), n1 = Math.min(63, Math.ceil(b * 63));
      for (var n = n0; n <= n1; n++) out.push([X.R.ll[base + n * 2], X.R.ll[base + n * 2 + 1]]);
      return out;
    }
    function rel(lon) { return ((lon - st.lon0 + 540) % 360 + 360) % 360 - 180; }
    // a line of [lon, lat] points as screen segments; on the 2D map a line that crosses the cut runs to one edge and
    // comes back from the other (the crossing latitude is interpolated), never across the map
    function project(lls) {
      var segs = [], seg = [], prev = null;
      lls.forEach(function (p) {
        var lr = rel(p[0]);
        if (prev && st.morph > 0.5 && Math.abs(lr - prev.lr) > 180) {
          var s = prev.lr > 0 ? 1 : -1, l2 = lr + s * 360, t = (s * 180 - prev.lr) / (l2 - prev.lr), la = prev.la + (p[1] - prev.la) * t;
          seg.push(P(s * 180, la, true)); segs.push(seg); seg = [P(-s * 180, la, true)];
        }
        seg.push(P(lr, p[1], true)); prev = { lr: lr, la: p[1] };
      });
      segs.push(seg);
      return segs;
    }
    G.project = project;
    function stroke(segs, minF) {
      ctx.beginPath();
      segs.forEach(function (sg) {
        var pen = false;
        for (var i = 0; i < sg.length; i++) {
          if (minF && sg[i].f < minF) { pen = false; continue; }
          if (pen) ctx.lineTo(sg[i].x, sg[i].y); else { ctx.moveTo(sg[i].x, sg[i].y); pen = true; }
        }
      });
      ctx.stroke();
    }
    // arcs of the key flows: [{key, route, e, i, w (px), col, halo (px, 0 for none), a, info}]; widths ease over ms
    G.setArcs = function (list, ms) {
      var old = {}; arcs.forEach(function (o) { old[o.key] = o; });
      arcs = (list || []).filter(function (o) { return o.route >= 0; }).map(function (o) {
        var p = old[o.key]; o.w0 = p ? p.w : 0; o.h0 = p ? p.halo || 0 : 0; return o;
      });
      Object.keys(old).forEach(function (k) {   // arcs that leave thin out over the same time
        if (!arcs.some(function (o) { return o.key === k; })) arcs.push(Object.assign({}, old[k], { w0: old[k].w, h0: 0, w: 0, halo: 0, gone: true }));
      });
      arcs.sort(function (a, b) { return a.w - b.w; });
      arcT0 = performance.now(); arcDur = reduced ? 1 : (ms || 600); st.dirty = true; kick();
    };
    G.arcList = function () { return arcs.filter(function (o) { return !o.gone; }); };
    function drawArcs(now) {
      var k = Math.min(1, (now - arcT0) / arcDur);
      if (k >= 1) arcs = arcs.filter(function (o) { return !o.gone; });
      ctx.lineCap = "round"; ctx.lineJoin = "round";
      arcs.forEach(function (o) {
        var segs = project(routeLL(o.route, 0, 1)), dim = focIso && o.e !== focIso && o.i !== focIso ? 0.2 : 1;
        var h = o.h0 + ((o.halo || 0) - o.h0) * k, w = o.w0 + (o.w - o.w0) * k;
        if (w < 0.3 && h < 0.3) return;
        if (h > 0.5) { ctx.globalAlpha = 0.3 * dim; ctx.strokeStyle = X.HALO; ctx.lineWidth = h; stroke(segs, 0.5); }
        ctx.globalAlpha = (o.a == null ? 0.9 : o.a) * dim; ctx.strokeStyle = o.col; ctx.lineWidth = Math.max(0.6, w); stroke(segs, 0.5);
        if (!o.gone) drawn.push({ it: o.info, segs: segs, w: Math.max(w, h) });
      });
      ctx.globalAlpha = 1;
    }
    // 2D map: drawn routes as faint lines under the dots (cached)
    var bgC = document.createElement("canvas"), bgKey = "";
    function bgRoutes() {
      if (st.morph < 0.99 || reduced) return;
      var key = [st.lon0.toFixed(2), st.zoom.toFixed(3), st.panY.toFixed(3), W, H, iver].join();
      if (key !== bgKey) {
        bgKey = key; bgC.width = ov.width; bgC.height = ov.height;
        var keep = ctx, seen = {}; ctx = bgC.getContext("2d");
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.lineWidth = 0.7; ctx.strokeStyle = X.BGR; ctx.globalAlpha = 0.14;
        Object.keys(cur).forEach(function (k) { var it = cur[k]; if (seen[it.route] || !it.n) return; seen[it.route] = 1; stroke(project(routeLL(it.route, 0, 1))); });
        ctx = keep;
      }
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(bgC, 0, 0); ctx.restore();
    }
    // reduced motion: one static line per route, width = value (US$ 2.5 bn: 0.9 px; US$ 500 bn: 6.2 px)
    function staticLines() {
      var by = {};
      Object.keys(cur).forEach(function (k) {
        var it = cur[k], ia = it.a == null ? 1 : it.a, o = by[it.route] || (by[it.route] = { v: 0, it: it, best: it, a: 0 });
        var ba = o.best.a == null ? 1 : o.best.a;
        if (ia > ba || (ia === ba && it.v > o.best.v)) o.best = it;
        o.v += it.v; o.a = Math.max(o.a, ia);
      });
      var arr = Object.keys(by).map(function (r) { return by[r]; }), u = st.unit || 1;
      arr.sort(function (a, b) { return a.a - b.a || a.v - b.v; });
      ctx.lineCap = "round";
      arr.forEach(function (o) {
        var segs = project(routeLL(o.it.route, 0, 1)), dim = focIso && o.it.e !== focIso && o.it.i !== focIso ? 0.2 : 1;
        ctx.globalAlpha = Math.min(0.85, 0.2 + 0.65 * o.a) * dim; ctx.strokeStyle = o.best.col || X.GCOL[o.best.g];
        ctx.lineWidth = 0.5 + 0.4 * Math.sqrt(o.v / u); stroke(segs, 0.5);
        drawn.push({ it: o.best, segs: segs, w: ctx.lineWidth });
      });
      ctx.globalAlpha = 1;
    }
    // the line under the pointer (top line first), within 6 px
    function pickLine(mx, my) {
      for (var n = drawn.length - 1; n >= 0; n--) {
        var L = drawn[n], lim = Math.max(6, L.w / 2 + 3);
        for (var s = 0; s < L.segs.length; s++) {
          var sg = L.segs[s];
          for (var i = 1; i < sg.length; i++) {
            var a = sg[i - 1], b = sg[i], dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
            if (a.f < 0.5 || b.f < 0.5) continue;
            var t = l2 ? Math.max(0, Math.min(1, ((mx - a.x) * dx + (my - a.y) * dy) / l2)) : 0;
            if (Math.hypot(a.x + t * dx - mx, a.y + t * dy - my) < lim) return L.it;
          }
        }
      }
      return null;
    }
    // outlines: hovered (light), chosen (their colour over a dark edge)
    function outline(iso, col, w) {
      (fIdx[iso] || []).forEach(function (fi) {
        var g = feats[fi].geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
        polys.forEach(function (c) {
          c.forEach(function (ring) {
            var segs = project(ring);
            ctx.strokeStyle = col; ctx.lineWidth = w; stroke(segs, 0.55);
          });
        });
      });
    }
    G.setSel = function (list) { selSet = list || []; st.dirty = true; kick(); };
    G.setLabels = function (list) {
      var hid = {}; list.slice(0, 4).forEach(function (o) { hid[o.iso] = 1; });
      if (Object.keys(hid).sort().join() !== Object.keys(hideNames).sort().join()) { hideNames = hid; paintTex(); }
      labs.textContent = ""; labItems = list.slice(0, 4).map(function (o) {
        var d = T.el("div", "th-lab" + (o.iso === "VNM" ? " th-vn" : "")); d.appendChild(T.el("b", null, o.h)); if (o.s) d.appendChild(T.el("span", null, o.s));
        labs.appendChild(d); return { o: o, el: d };
      });
      st.dirty = true; kick();
    };
    function placeLabels() {
      var boxes = [], OFF = [[22, -30], [-22, -30], [22, 26], [-22, 26], [34, -4], [-34, -4]];
      if (labItems.length) {   // keep labels off the corner controls
        var b0 = box.getBoundingClientRect();
        box.querySelectorAll(".th-ctl").forEach(function (e) {
          var r = e.getBoundingClientRect(); if (r.width) boxes.push([r.left - b0.left, r.top - b0.top, r.right - b0.left, r.bottom - b0.top]);
        });
      }
      var nObs = boxes.length;
      labItems.forEach(function (L) {
        var pt = X.PTS[L.o.iso], el = L.el;
        if (!pt) { el.hidden = true; return; }
        var q = P(pt[0], pt[1]);
        if (q.f < 0.6 || q.x < 0 || q.y < 0 || q.x > W || q.y > H) { el.hidden = true; return; }
        el.hidden = false; var w = el.offsetWidth, h = el.offsetHeight, ok = null;
        for (var i = 0; i < OFF.length && !ok; i++) {
          var x = q.x + OFF[i][0] - (OFF[i][0] < 0 ? w : 0), y = q.y + OFF[i][1] - h / 2, b = [x, y, x + w, y + h];
          if (b[0] < 4 || b[1] < 4 || b[2] > W - 4 || b[3] > H - 4) continue;
          if (boxes.some(function (c) { return b[0] < c[2] + 4 && b[2] > c[0] - 4 && b[1] < c[3] + 4 && b[3] > c[1] - 4; })) continue;
          ok = b;
        }
        if (!ok) { el.hidden = true; return; }
        boxes.push(ok); el.style.transform = "translate(" + Math.round(ok[0]) + "px," + Math.round(ok[1]) + "px)";
        var ax = ok[0] > q.x ? ok[0] : ok[2], ay = Math.max(ok[1], Math.min(ok[3], q.y));
        [[X.OVD, 3, 3.5, 0.6], [X.OVL, 1, 2.5, 0.85]].forEach(function (s) {   // dark under light: readable on the globe and on the page
          ctx.globalAlpha = s[3]; ctx.strokeStyle = ctx.fillStyle = s[0]; ctx.lineWidth = s[1];
          ctx.beginPath(); ctx.moveTo(q.x, q.y); ctx.lineTo(ax, ay); ctx.stroke(); ctx.beginPath(); ctx.arc(q.x, q.y, s[2], 0, 7); ctx.fill();
        }); ctx.globalAlpha = 1;
      });
      G.labelBoxes = boxes.slice(nObs);
    }
    function overlay(now) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      drawn = [];
      bgRoutes();
      selSet.forEach(function (s) { outline(s[0], X.OVD, 3); });
      selSet.forEach(function (s) { outline(s[0], s[1], 1.5); });
      if (hovIso) outline(hovIso, X.OVL, 1.6);
      if (reduced) staticLines();
      drawArcs(now);
      fx = fx.filter(function (e) { return now - e.t0 < e.dur; });
      fx.forEach(function (e) {
        var t = (now - e.t0) / e.dur;
        if (e.ring) {
          var r = 175 * t, c = e.ring, pts = [];
          for (var k = 0; k <= 96; k++) {   // small circle of angular radius r around c
            var b = k / 96 * 2 * Math.PI, la1 = c[1] * RAD, d = r * RAD;
            var la2 = Math.asin(Math.sin(la1) * Math.cos(d) + Math.cos(la1) * Math.sin(d) * Math.cos(b));
            var lo2 = c[0] * RAD + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(la1), Math.cos(d) - Math.sin(la1) * Math.sin(la2));
            pts.push([lo2 / RAD, la2 / RAD]);
          }
          ctx.lineWidth = 2.5; ctx.strokeStyle = X.OVL; ctx.globalAlpha = (1 - t) * 0.9; stroke(project(pts), 0.5);
        } else {
          var head = Math.min(1, t * 1.25), tail = Math.max(0, head - 0.35);
          ctx.lineCap = "round"; ctx.shadowColor = X.TARGET; ctx.shadowBlur = 10; ctx.strokeStyle = X.FLASH;
          ctx.globalAlpha = t < 0.8 ? 1 : (1 - t) * 5; ctx.lineWidth = 2.6;
          e.routes.forEach(function (r) { stroke(project(routeLL(r, tail, head)), 0.5); });
          ctx.shadowBlur = 0;
        }
      });
      ctx.globalAlpha = 1;
      placeLabels();
    }

    // ---------------------------------------------------------------- interaction
    var drag = null, pointers = {}, pinch = null;
    cv.style.touchAction = "pan-y";   // a vertical swipe scrolls the page; one finger across turns; two fingers zoom
    function pxPerUnit() { var f = Math.tan(cam.fov * RAD / 2); return H / 2 / (f * baseD() / st.zoom); }
    cv.addEventListener("pointerdown", function (ev) {
      pointers[ev.pointerId] = [ev.clientX, ev.clientY];
      var ids = Object.keys(pointers);
      if (ids.length === 2) { var a = pointers[ids[0]], b = pointers[ids[1]]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: st.zoom }; drag = null; }
      else { go = null; drag = { x: ev.clientX, y: ev.clientY, lon: st.lon0, lat: st.lat0, py: st.panY, moved: false }; }
      try { cv.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ }
    });
    cv.addEventListener("pointermove", function (ev) {
      if (pointers[ev.pointerId]) pointers[ev.pointerId] = [ev.clientX, ev.clientY];
      if (pinch) {
        var ids = Object.keys(pointers); if (ids.length < 2) return;
        var a = pointers[ids[0]], b = pointers[ids[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        G.zoom(pinch.z * d / pinch.d); return;
      }
      if (drag) {
        var dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
        if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
        var k = st.morph > 0.5 ? 180 / (EEW * pxPerUnit()) : 180 / (Math.PI * Math.min(W, H) * 0.45 * st.zoom);
        st.lon0 = ((drag.lon - dx * k + 540) % 360 + 360) % 360 - 180;
        if (ev.pointerType !== "touch") {
          if (st.morph < 0.5) st.lat0 = Math.max(-60, Math.min(75, drag.lat + dy * k));
          else st.panY = drag.py + dy / pxPerUnit();
        }
        st.dirty = true; kick(); if (G.onTurn) G.onTurn(st.lon0); return;
      }
      if (ev.pointerType === "mouse") hover(ev);
    });
    function up(ev) {
      var wasTap = drag && !drag.moved && ev.type === "pointerup";   // pointercancel: the page took the swipe to scroll
      delete pointers[ev.pointerId]; if (Object.keys(pointers).length < 2) pinch = null;
      drag = null;
      if (wasTap && G.onTap) G.onTap(pick(ev), ev);
    }
    cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
    cv.addEventListener("pointerleave", function (ev) { if (!drag && ev.pointerType === "mouse") { G.hover(null); T.tip.hide(); } });
    // Ctrl or Cmd + wheel (or a trackpad pinch) zooms
    cv.addEventListener("wheel", function (ev) {
      if (!(ev.ctrlKey || ev.metaKey)) return;
      ev.preventDefault(); G.zoom(st.zoom * Math.exp(-ev.deltaY * 0.0025));
    }, { passive: false });
    // turn to a place (a camera move for one step, not an automatic spin); none under reduced motion
    var go = null;
    G.goTo = function (lon, lat, ms, zoom) {
      var d = ((lon - st.lon0 + 540) % 360 + 360) % 360 - 180;
      go = { t0: performance.now(), dur: reduced ? 0 : (ms == null ? 1100 : ms), lon0: st.lon0, dl: d, lat0: st.lat0, dt: lat - st.lat0, z0: st.zoom, dz: (zoom || st.zoom) - st.zoom, py0: st.panY }; kick();
    };
    function stepGo(now) {
      if (!go) return;
      var t = go.dur ? Math.min(1, (now - go.t0) / go.dur) : 1, e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      st.lon0 = ((go.lon0 + go.dl * e + 540) % 360 + 360) % 360 - 180; st.lat0 = go.lat0 + go.dt * e; st.zoom = go.z0 + go.dz * e; st.panY = go.py0 * (1 - e); st.dirty = true;
      if (G.onTurn) G.onTurn(st.lon0);
      if (t >= 1) go = null;
    }
    G.setShift = function (f) { st.shift = f; st.dirty = true; kick(); };
    G.zoom = function (z) { go = null; st.zoom = Math.max(st.morphTo > 0.5 ? 1 : 0.6, Math.min(4, z)); st.dirty = true; kick(); };
    G.turn = function (lon) { go = null; st.lon0 = lon; st.dirty = true; kick(); };
    G.is2d = function () { return st.morphTo === 1; };
    G.view2d = function (on) {
      if (flatNames !== !!on) { flatNames = !!on; paintTex(); }
      st.morphTo = on ? 1 : 0; if (on && st.zoom < 1) st.zoom = 1; st.panY = 0;
      if (reduced) st.morph = st.morphTo; st.dirty = true; kick();
    };
    G.hover = function (iso) { if (iso === hovIso) return; hovIso = iso; st.dirty = true; kick(); };
    G.focus = function (iso) {
      focIso = iso || null; DU.uFoc.value = focIso && X.cid[focIso] != null ? X.cid[focIso] : -1; st.dirty = true; kick();
      if (G.onFocus) G.onFocus(focIso);
    };
    G.focused = function () { return focIso; };
    // what is under the pointer: a moving dot within 8 px, a drawn line, else a country
    function pick(ev) {
      var r = cv.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top;
      var best = null, bd = 64, tnow = DU.uT.value, mixv = DU.uMix.value, fo = DU.uFoc.value;
      if (dgeo && !reduced) {
        var A = {}; ["aRoute", "aPhase", "aSpeed", "aA0", "aA1", "aE", "aI"].forEach(function (a) { A[a] = dgeo.getAttribute(a).array; });
        for (var p = 0; p < inst.n; p++) {
          var al = A.aA0[p] + (A.aA1[p] - A.aA0[p]) * mixv;
          if (fo > -0.5 && A.aE[p] !== fo && A.aI[p] !== fo) al *= 0.2;
          if (al < 0.5) continue;
          var s = (tnow * A.aSpeed[p] + A.aPhase[p]) % 1, f = s * 63, i0 = Math.floor(f), b = (A.aRoute[p] | 0) * X.NS * 2, w = f - i0, i1 = Math.min(63, i0 + 1);
          var q = P(X.R.ll[b + i0 * 2] * (1 - w) + X.R.ll[b + i1 * 2] * w, X.R.ll[b + i0 * 2 + 1] * (1 - w) + X.R.ll[b + i1 * 2 + 1] * w);
          if (q.f < 0.6) continue;
          var d = (q.x - mx) * (q.x - mx) + (q.y - my) * (q.y - my);
          if (d < bd) { bd = d; best = p; }
        }
      }
      if (best != null) {
        var it = null;   // the dot's own item: instance ranges in the order setItems wrote them
        items.some(function (c) { if (best >= c.p0 && best < c.p0 + c.m) { it = c.it; return true; } return false; });
        if (it) return { flow: it };
      }
      var li = pickLine(mx, my); if (li) return { flow: li };
      var ll2 = G.unproject(mx, my);
      if (!ll2) return {};
      var iso = G.countryAt(ll2[0], ll2[1]);
      return iso ? { iso: iso } : {};
    }
    G.countryAt = function (lon, lat) {
      for (var i = 0; i < feats.length; i++) {
        var bb = bounds[i];
        if (lat < bb[0][1] || lat > bb[1][1]) continue;
        if (bb[0][0] <= bb[1][0] && (lon < bb[0][0] || lon > bb[1][0])) continue;
        if (d3.geoContains(feats[i], [lon, lat])) return feats[i].properties.k;
      }
      return null;
    };
    // screen point (css px) -> [lon, lat], or null off the earth
    G.unproject = function (mx, my) {
      var ray = new THREE.Raycaster(); ray.setFromCamera(new THREE.Vector2(mx / W * 2 - 1, 1 - my / H * 2), cam);
      var lon, lat, o = ray.ray.origin, dv = ray.ray.direction;
      if (st.morph > 0.5) {
        var t = -o.z / dv.z, inv = d3.geoEqualEarthRaw.invert((o.x + t * dv.x) / 0.5, (o.y + t * dv.y) / 0.5);
        if (!inv || !isFinite(inv[0]) || Math.abs(inv[0]) > Math.PI || Math.abs(inv[1]) > Math.PI / 2) return null;
        lon = inv[0] / RAD + st.lon0; lat = inv[1] / RAD;
      } else {
        var bq = o.dot(dv), c = o.dot(o) - 1, disc = bq * bq - c;
        if (disc < 0) return null;
        var tt = -bq - Math.sqrt(disc), hp = new THREE.Vector3(o.x + tt * dv.x, o.y + tt * dv.y, o.z + tt * dv.z);
        hp.applyMatrix3(rot.clone().transpose());
        lat = Math.asin(Math.max(-1, Math.min(1, hp.y))) / RAD; lon = Math.atan2(hp.x, hp.z) / RAD;
      }
      return [((lon + 540) % 360 + 360) % 360 - 180, lat];
    };
    G.pick = pick;
    var hovT = 0;
    function hover(ev) {
      var now = performance.now(); if (now - hovT < 40) return; hovT = now;
      if (G.onPick) G.onPick(pick(ev), ev);
    }

    // ---------------------------------------------------------------- loop
    var raf = 0, visible = true, frames = 0, fpsT = performance.now();
    G.fps = 0;
    function needLoop() { return !reduced || fx.length || go || st.morph !== st.morphTo || DU.uMix.value < 1 || performance.now() - arcT0 < arcDur; }
    function kick() { if (!raf && visible && !G.paused) raf = requestAnimationFrame(frame); }
    G.kick = kick;
    G.pause = function (on) { G.paused = !!on; if (!on) { st.dirty = true; kick(); } };
    function frame(now) {
      raf = 0;
      if (G.paused) return;
      var dtm = Math.min(0.05, (now - (frame.t || now)) / 1000); frame.t = now;
      if (st.morph !== st.morphTo) { st.morph += Math.sign(st.morphTo - st.morph) * dtm / 0.8; if (Math.abs(st.morph - st.morphTo) < 0.02) st.morph = st.morphTo; st.dirty = true; }
      stepGo(now);
      DU.uMix.value = Math.min(1, (now - st.mixT0) / st.mixDur);
      DU.uT.value = reduced ? 0 : now / 1000;
      DU.uFade.value = reduced ? 0 : 1;
      if (dots) dots.visible = !reduced;
      camUpdate();
      renderer.render(scene, cam);
      overlay(now);
      st.dirty = false;
      frames++; if (now - fpsT > 1000) { G.fps = Math.round(frames * 1000 / (now - fpsT)); frames = 0; fpsT = now; }
      if (needLoop()) raf = requestAnimationFrame(frame);
    }
    if (window.IntersectionObserver) new IntersectionObserver(function (es) {
      visible = es.some(function (e) { return e.isIntersecting; }); if (visible) kick();
    }).observe(box);
    var rmq = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)");
    if (rmq && rmq.addEventListener) rmq.addEventListener("change", function () { reduced = rmq.matches; st.dirty = true; kick(); });
    G.redraw = function () { st.dirty = true; kick(); };
    resize();
    return G;
  }
})();
