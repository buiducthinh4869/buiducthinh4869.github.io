/* Trade atlas hero, part 2 of 5: the globe (TA.H.globe). three.js 0.170 (ES module from jsDelivr, unpkg as fallback),
   loaded only when the hero comes near. Why three.js: the old opening map used MapLibre GL 4.7, which has no globe and
   would need a custom layer for thousands of moving dots; the storm globe draws with Canvas 2D on the CPU. Here every
   dot is one vertex of a THREE.Points: its place along its route (64 points evenly spaced, in a float texture) is
   computed in the vertex shader, so 8,000 dots cost almost nothing on the CPU.
   - Two encodings only: moving dots (density = value, fixed speed, colour = product group) and, in one-product mode,
     a light single-hue fill of countries by share. Flows on the far side fade.
   - 3D by default; 2D morphs the sphere into a flat map in the same shader. No automatic turning; a Turn slider sets
     the centre longitude; drag turns (one finger on touch screens, only in explore mode so the story can scroll);
     two fingers or + / - zoom; no scroll-wheel zoom; no overlay on touch.
   - Overlay canvas: the 0.8 s flash on the flows a shock targets, the COVID ring, label leader lines, and the static
     lines that replace dots under prefers-reduced-motion (width = value).
   - Look back: scatter points fly from the exporter's place on the globe to their spot on the chart (TA.H.look). */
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
  X.glOK = function () { try { return !!document.createElement("canvas").getContext("webgl2"); } catch (e) { return false; } };

  var SPH = "vec3 sph(vec2 ll){ float lo = radians(ll.x), la = radians(ll.y); return vec3(cos(la) * sin(lo), sin(la), cos(la) * cos(lo)); }\n";
  var VS_E = SPH + [
    "attribute vec2 aLL; uniform mat3 uRot; uniform float uMorph, uLon0; varying vec2 vUv; varying float vZ;",
    "void main() { vec2 ll = vec2(aLL.x + uLon0, aLL.y); vec3 ps = uRot * sph(ll); vec3 pf = vec3(radians(aLL.x) * .5, radians(aLL.y) * .5, 0.);",
    "  vUv = vec2((ll.x + 180.) / 360., (ll.y + 90.) / 180.); vZ = ps.z;",
    "  gl_Position = projectionMatrix * modelViewMatrix * vec4(mix(ps, pf, uMorph), 1.); }"].join("\n");
  var FS_E = "uniform sampler2D uTex; uniform float uMorph, uHz, uDim; varying vec2 vUv; varying float vZ;\n" +
    "void main() { vec4 c = texture2D(uTex, vUv); float rim = mix(smoothstep(uHz - .02, uHz + .5, vZ), 1., uMorph); gl_FragColor = vec4(c.rgb * mix(.55, 1., rim) * uDim, 1.); }";
  var VS_D = SPH + [
    "uniform highp sampler2D uR; uniform mat3 uRot; uniform float uT, uMix, uMorph, uLon0, uHz, uHov, uDpr, uFade;",
    "in float aRoute, aPhase, aSpeed, aA0, aA1, aE, aI, aSz; in vec3 aCol; out vec4 vC;",
    "void main() {",
    "  float s = fract(uT * aSpeed + aPhase), f = s * 63.; int i0 = int(f); int i1 = min(i0 + 1, 63); int r = int(aRoute + .5);",
    "  int col = (r - (r / 32) * 32) * 64; int row = r / 32;",
    "  vec2 ll = mix(texelFetch(uR, ivec2(col + i0, row), 0).xy, texelFetch(uR, ivec2(col + i1, row), 0).xy, fract(f));",
    "  vec3 ps = uRot * sph(ll) * 1.004; float lr = mod(ll.x - uLon0 + 540., 360.) - 180.;",
    "  vec3 p = mix(ps, vec3(radians(lr) * .5, radians(ll.y) * .5, .002), uMorph);",
    "  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.);",
    "  float face = mix(smoothstep(uHz - .05, uHz + .12, ps.z), 1., uMorph);",
    "  float a = mix(aA0, aA1, uMix) * mix(.12, 1., face) * uFade * smoothstep(0., .03, s) * (1. - smoothstep(.97, 1., s));",
    "  if (uHov > -.5 && abs(aE - uHov) > .5 && abs(aI - uHov) > .5) a *= .06;",
    "  vC = vec4(aCol, a); gl_PointSize = aSz * uDpr * mix(.7, 1., face); }"].join("\n");
  var FS_D = "varying vec4 vC; void main() { float d = length(gl_PointCoord - .5); if (d > .5 || vC.a < .004) discard; gl_FragColor = vec4(vC.rgb, vC.a * (1. - smoothstep(.28, .5, d))); }";
  var FS_D3 = "in vec4 vC; out highp vec4 oC; void main() { float d = length(gl_PointCoord - .5); if (d > .5 || vC.a < .004) discard; oC = vec4(vC.rgb, vC.a * (1. - smoothstep(.28, .5, d))); }";
  var VS_S = SPH + [
    "uniform mat3 uRot; uniform float uMorph, uLon0, uFly, uSel, uDpr; attribute vec2 aOrg; attribute vec3 aSc, aCol; attribute float aDel, aId; varying vec4 vC;",
    "void main() {",
    "  float lr = mod(aOrg.x - uLon0 + 540., 360.) - 180.;",
    "  vec3 p = mix(uRot * sph(aOrg) * 1.004, vec3(radians(lr) * .5, radians(aOrg.y) * .5, .002), uMorph);",
    "  vec4 g = projectionMatrix * modelViewMatrix * vec4(p, 1.); g /= g.w;",
    "  float t = clamp((uFly - aDel) / .5, 0., 1.); t = t * t * (3. - 2. * t);",
    "  gl_Position = vec4(mix(g.xy, aSc.xy, t), 0., 1.);",
    "  float a = smoothstep(0., .12, uFly - aDel) * (uSel < -.5 ? .82 : (abs(aId - uSel) < .5 ? 1. : .25));",
    "  vC = vec4(aCol, a); gl_PointSize = mix(2.5, aSc.z, t) * uDpr; }"].join("\n");

  function hex3(c) { var r = d3.rgb(c); return [r.r / 255, r.g / 255, r.b / 255]; }

  X.globe = function (host) {
    return Promise.all([X.loadThree(), X.ready, fetch("data/carbon/geo.json").then(function (r) { return r.json(); })]).then(function (a) {
      return make(host, a[0], a[2]);
    });
  };

  function make(host, THREE, topo) {
    var G = { THREE: THREE }, phone = X.phone(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    var reduced = X.reduced();
    var box = T.el("div", "th-gl"); box.setAttribute("data-nocol", ""); host.appendChild(box);   // trade_names.js leaves the dark globe alone
    var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
    renderer.setPixelRatio(dpr); renderer.setClearColor(X.SPACE, 1);
    var cv = renderer.domElement; cv.className = "th-cv"; cv.setAttribute("role", "img"); box.appendChild(cv);
    var ov = T.el("canvas", "th-ov"); box.appendChild(ov); var ctx = ov.getContext("2d");
    var labs = T.el("div", "th-labs"); box.appendChild(labs);
    G.box = box; G.cv = cv;
    var scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 0.05, 50);
    cam.position.set(0, 0, 4);
    var st = { lon0: 60, lat0: 22, shift: 0, zoom: 1, morph: 0, morphTo: 0, mix: 1, mixT0: 0, mixDur: 1, fly: 0, flyTo: 0, hov: -1, fade: 1, dirty: true };
    G.st = st;
    var rot = new THREE.Matrix3();
    var U = { uRot: { value: rot }, uMorph: { value: 0 }, uLon0: { value: 0 }, uHz: { value: 0.25 } };

    // ---------------------------------------------------------------- earth texture (Canvas 2D, equirectangular)
    var TW = phone ? 2048 : 4096, tc = document.createElement("canvas"); tc.width = TW; tc.height = TW / 2;
    var tx = tc.getContext("2d"), proj = d3.geoEquirectangular().scale(TW / (2 * Math.PI)).translate([TW / 2, TW / 4]);
    var feats = topojson.feature(topo, topo.objects.geo).features.filter(function (f) { return f.properties && f.properties.t === "c"; });
    var gp = d3.geoPath(proj), paths = feats.map(function (f) { return new Path2D(gp(f) || ""); });
    var bounds = feats.map(function (f) { return d3.geoBounds(f); });
    X.cid = {}; X.ciso = [];
    feats.forEach(function (f) { var k = f.properties.k; if (X.cid[k] == null) { X.cid[k] = X.ciso.length; X.ciso.push(k); } });
    Object.keys(X.PTS).forEach(function (k) { if (X.cid[k] == null) { X.cid[k] = X.ciso.length; X.ciso.push(k); } });
    var tex = new THREE.CanvasTexture(tc); tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = 4;
    var shareMap = null, hovIso = null;
    function paintTex() {
      tx.fillStyle = X.OCEAN; tx.fillRect(0, 0, TW, TW / 2);
      var mx = 0; if (shareMap) Object.keys(shareMap).forEach(function (k) { mx = Math.max(mx, shareMap[k]); });
      var ramp = d3.interpolateRgb(X.LAND, X.SHARE);
      feats.forEach(function (f, i) {
        var s = shareMap && shareMap[f.properties.k];
        tx.fillStyle = s > 0 && mx > 0 ? ramp(Math.sqrt(s / mx)) : X.LAND; tx.fill(paths[i]);
      });
      tx.save(); tx.beginPath(); tx.rect(3, 0, TW - 6, TW / 2); tx.clip();   // no stroke on the cut at 180 degrees
      tx.lineWidth = Math.max(phone ? 1.7 : 0, TW / 4096 * 2.1); tx.strokeStyle = X.BORDER; tx.globalAlpha = 0.95; tx.lineJoin = "round";
      paths.forEach(function (p) { tx.stroke(p); });
      tx.restore();
      drawNames();
      tex.needsUpdate = true; st.dirty = true;
    }

    // country names painted on the map itself: they turn with the globe and fade on the far side. Size by land area;
    // a name is drawn only where it fits its country (the 30 largest exporters may run past their borders) and does
    // not touch another name. Countries named by a callout (setLabels) are left out.
    var NAME_AT = { VNM: [109.6, 15.2, 1] };   // Vietnam is too narrow for its name: written in the sea to its east
    var FS = phone ? [14, 19] : [14, 23], FSF = phone ? [40, 50] : [32, 42], flatNames = false, hideNames = {}, nameList = null;
    function nameOrder() {
      var rank = {}, CX = T.C && T.C.X;
      if (nameList && nameList.ranked) return nameList;
      if (CX) Object.keys(CX).map(function (k) { var a = CX[k]; return [k, a[a.length - 1] || 0]; })
        .sort(function (a, b) { return b[1] - a[1]; }).slice(0, 30).forEach(function (r, n) { rank[r[0]] = n + 1; });
      nameList = feats.map(function (f) {
        var g = f.geometry, polys = !g ? [] : g.type === "MultiPolygon" ? g.coordinates : [g.coordinates], best = null, ba = -1;
        polys.forEach(function (c) { var pf = { type: "Polygon", coordinates: c }, a = d3.geoArea(pf); if (a > ba && a < 6) { ba = a; best = pf; } });
        return { k: f.properties.k, a: ba, b: best ? d3.geoBounds(best) : null, big: rank[f.properties.k] || 0 };
      }).filter(function (o) { return o.b && (X.PTS[o.k] || NAME_AT[o.k]); });
      nameList.ranked = !!CX;
      nameList.sort(function (p, q) {
        return (q.k === "VNM") - (p.k === "VNM") || (!!q.big - !!p.big) || (p.big && q.big ? p.big - q.big : q.a - p.a);
      });
      return nameList;
    }
    function drawNames() {
      var boxes = [], deg = TW / 360;
      nameOrder().forEach(function (o) {
        if (hideNames[o.k]) return;
        var at = NAME_AT[o.k], pt = at || X.PTS[o.k], name = T.cname(o.k);
        if (!pt || !name || name === o.k) return;   // no name for this code (for example Somaliland): nothing drawn
        // on the globe a name is widened by 1/cos(latitude) so it reads at its true width; the flat map needs neither
        // that nor the globe's size (one degree is about half as wide there), so it gets its own, larger sizes
        var F = flatNames ? FSF : FS, cs = flatNames ? 1 : Math.max(0.3, Math.cos(pt[1] * RAD)), w = ((o.b[1][0] - o.b[0][0]) + 360) % 360 || 360, h = o.b[1][1] - o.b[0][1];
        var t = Math.max(0, Math.min(1, (Math.sqrt(o.a) - 0.08) / 0.45)), fs = Math.round(F[0] + (F[1] - F[0]) * t), tw = 0, ok = false;
        for (var tries = 0; tries < 2 && !ok; tries++, fs = F[0]) {
          tx.font = "500 " + fs + 'px "Be Vietnam Pro", system-ui, "Segoe UI", sans-serif';
          tw = tx.measureText(name).width / cs;   // width on the globe, in texture pixels at the equator scale
          ok = at || (tw / deg <= w * (o.big ? 2.6 : 1.1) && (o.big || fs / deg <= h * 1.3));
        }
        if (!ok) return;
        var c = proj([pt[0], pt[1]]), x0 = at ? c[0] : c[0] - tw / 2, pad = fs * 0.25;
        var bx = [x0 - pad, c[1] - fs * 0.6 - pad, x0 + tw + pad, c[1] + fs * 0.6 + pad];
        if (boxes.some(function (q) { return bx[0] < q[2] && bx[2] > q[0] && bx[1] < q[3] && bx[3] > q[1]; })) return;
        boxes.push(bx);
        tx.save(); tx.translate(x0, c[1]); tx.scale(1 / cs, 1);
        tx.textBaseline = "middle"; tx.textAlign = "left"; tx.lineJoin = "round";
        tx.globalAlpha = 0.9; tx.lineWidth = fs * 0.3; tx.strokeStyle = "rgba(8, 17, 24, 0.9)"; tx.strokeText(name, 0, 0);
        tx.fillStyle = X.NAME; tx.fillText(name, 0, 0);
        tx.restore();
      });
    }
    paintTex();
    if (document.fonts && document.fonts.load) document.fonts.load('500 16px "Be Vietnam Pro"').then(function () { paintTex(); }, function () { /* keep the fallback font */ });
    T.onLang(function () { paintTex(); });
    G.setShare = function (m) { shareMap = m; paintTex(); };

    var gg = new THREE.BufferGeometry(), NX = 181, NY = 91, ll = new Float32Array(NX * NY * 2), idx = [];
    for (var j = 0; j < NY; j++) for (var i = 0; i < NX; i++) { ll[(j * NX + i) * 2] = -180 + i * 2; ll[(j * NX + i) * 2 + 1] = -90 + j * 2; }
    for (j = 0; j < NY - 1; j++) for (i = 0; i < NX - 1; i++) { var q = j * NX + i; idx.push(q, q + 1, q + NX, q + 1, q + NX + 1, q + NX); }
    gg.setAttribute("position", new THREE.BufferAttribute(new Float32Array(NX * NY * 3), 3));
    gg.setAttribute("aLL", new THREE.BufferAttribute(ll, 2)); gg.setIndex(idx);
    var earth = new THREE.Mesh(gg, new THREE.ShaderMaterial({ uniforms: Object.assign({ uTex: { value: tex }, uDim: { value: 1 } }, U), vertexShader: VS_E, fragmentShader: FS_E, side: THREE.DoubleSide }));
    earth.frustumCulled = false; scene.add(earth);

    // ---------------------------------------------------------------- routes texture and dots
    var rtex = null, rver = -1;
    function routeTex() {
      if (rver === X.R.ver) return;
      if (rtex) rtex.dispose();
      rtex = new THREE.DataTexture(X.R.ll, 32 * X.NS, X.R.cap / 32, THREE.RGFormat, THREE.FloatType);
      rtex.needsUpdate = true; rver = X.R.ver; DU.uR.value = rtex;
    }
    var DU = Object.assign({ uR: { value: null }, uT: { value: 0 }, uMix: { value: 1 }, uHov: { value: -1 }, uDpr: { value: dpr }, uFade: { value: 1 } }, U);
    var dmat = new THREE.ShaderMaterial({ uniforms: DU, vertexShader: VS_D, fragmentShader: FS_D3, transparent: true, depthTest: false, depthWrite: false, glslVersion: THREE.GLSL3 });
    var AT = [["aRoute", 1], ["aPhase", 1], ["aSpeed", 1], ["aA0", 1], ["aA1", 1], ["aE", 1], ["aI", 1], ["aSz", 1], ["aCol", 3]];
    var cap = 0, dgeo = null, dots = null, inst = { n: 0 }, cur = {}, items = [];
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
    var COLS = X.GCOL.map(hex3), RC = { 1: hex3(X.TARGET), 2: hex3(X.COMP), 3: hex3(X.REF) };
    // items: [{key, e, i, g, v, route, role}] role 0 group colour, 1 target, 2 compare, 3 reference, 4 background (faint)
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
        var h = X.hash(k), spd = X.SPEED / X.R.len[it.route], c = it.role ? RC[it.role] || COLS[it.g] : COLS[it.g];
        var fa = a ? (a.role === 4 ? 0.16 : 1) * (a._shown != null ? a._shown : 1) : 0, fb = b ? (b.role === 4 ? 0.16 : 1) : 0;
        var big = it.role === 1 ? 1.3 : 1;
        items.push({ it: it, p0: p, m: m });
        for (var d = 0; d < m; d++, p++) {
          A.aRoute[p] = it.route; A.aPhase[p] = (h + d * 0.6180339) % 1; A.aSpeed[p] = spd;
          A.aA0[p] = d < na ? fa : 0; A.aA1[p] = d < nb ? fb : 0;
          A.aE[p] = X.cid[it.e] != null ? X.cid[it.e] : -9; A.aI[p] = X.cid[it.i] != null ? X.cid[it.i] : -9;
          A.aSz[p] = sz * big; A.aCol[p * 3] = c[0]; A.aCol[p * 3 + 1] = c[1]; A.aCol[p * 3 + 2] = c[2];
        }
      });
      AT.forEach(function (a) { var at = dgeo.getAttribute(a[0]); at.needsUpdate = true; });
      dgeo.setDrawRange(0, p); inst.n = p;
      cur = nxt;
      DU.uMix.value = 0; st.mixT0 = performance.now(); st.mixDur = reduced ? 1 : (ms == null ? 700 : ms);
      G.items = list; st.dirty = true; kick();
    };
    G.dotCount = function () { var s = 0; Object.keys(cur).forEach(function (k) { s += cur[k].n; }); return s; };

    // ---------------------------------------------------------------- look-back points
    var SU = Object.assign({ uFly: { value: 0 }, uSel: { value: -1 }, uDpr: { value: dpr } }, U), sgeo = null, spts = null;
    var smat = new THREE.ShaderMaterial({ uniforms: SU, vertexShader: VS_S, fragmentShader: FS_D, transparent: true, depthTest: false, depthWrite: false });
    // pts: [{lon, lat, x, y (css px in the box), r (css px), col, del}]
    G.setScatter = function (pts) {
      if (spts) { scene.remove(spts); sgeo.dispose(); spts = null; }
      if (!pts) return;
      var n = pts.length, W = box.clientWidth, H = box.clientHeight;
      sgeo = new THREE.BufferGeometry();
      var org = new Float32Array(n * 2), sc = new Float32Array(n * 3), cl = new Float32Array(n * 3), dl = new Float32Array(n), id = new Float32Array(n);
      pts.forEach(function (q, i) {
        org[i * 2] = q.lon; org[i * 2 + 1] = q.lat; sc[i * 3] = q.x / W * 2 - 1; sc[i * 3 + 1] = 1 - q.y / H * 2; sc[i * 3 + 2] = q.r * 2;
        var c = hex3(q.col); cl[i * 3] = c[0]; cl[i * 3 + 1] = c[1]; cl[i * 3 + 2] = c[2]; dl[i] = q.del; id[i] = i;
      });
      sgeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
      sgeo.setAttribute("aOrg", new THREE.BufferAttribute(org, 2)); sgeo.setAttribute("aSc", new THREE.BufferAttribute(sc, 3));
      sgeo.setAttribute("aCol", new THREE.BufferAttribute(cl, 3)); sgeo.setAttribute("aDel", new THREE.BufferAttribute(dl, 1));
      sgeo.setAttribute("aId", new THREE.BufferAttribute(id, 1));
      spts = new THREE.Points(sgeo, smat); spts.frustumCulled = false; spts.renderOrder = 3; scene.add(spts);
      st.dirty = true; kick();
    };
    G.fly = function (on) { st.flyTo = on ? 1 : 0; if (reduced) st.fly = st.flyTo; kick(); };
    G.select = function (i) { SU.uSel.value = i == null ? -1 : i; st.dirty = true; kick(); };

    // ---------------------------------------------------------------- camera and projection
    var W = 1, H = 1;
    function baseD() {
      var f = Math.tan(cam.fov * RAD / 2), asp = W / H;
      var dg = 1.22 / f / Math.min(1, asp), df = Math.max((Math.PI / 4) / f, (Math.PI / 2) / (f * asp)) * 1.04;
      return dg + (df - dg) * st.morph;
    }
    function setRot() {
      var a = st.lat0 * RAD, b = -st.lon0 * RAD, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
      rot.set(cb, 0, sb, sa * sb, ca, -sa * cb, -ca * sb, sa, ca * cb);   // Rx(lat0) * Ry(-lon0)
      U.uLon0.value = st.lon0;
    }
    var pv = new THREE.Matrix4();
    function camUpdate() {
      cam.position.z = baseD() / st.zoom; cam.updateMatrixWorld();
      if (st.shift) cam.setViewOffset(W, H, 0, st.shift * H, W, H); else cam.clearViewOffset();
      cam.updateProjectionMatrix();
      pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
      U.uHz.value = 1 / cam.position.z; setRot(); U.uMorph.value = st.morph;
    }
    // [lon, lat] -> {x, y (css px), f (1 front, 0 back)}
    function P(lon, lat) {
      var lo = lon * RAD, la = lat * RAD, x = Math.cos(la) * Math.sin(lo), y = Math.sin(la), z = Math.cos(la) * Math.cos(lo), e = rot.elements;
      var sx = e[0] * x + e[3] * y + e[6] * z, sy = e[1] * x + e[4] * y + e[7] * z, sz = e[2] * x + e[5] * y + e[8] * z;
      var lr = ((lon - st.lon0 + 540) % 360 + 360) % 360 - 180, m = st.morph;
      var px = sx * (1 - m) + lr * RAD * 0.5 * m, py = sy * (1 - m) + la * 0.5 * m, pz = sz * (1 - m);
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
      cam.aspect = W / H; st.dirty = true; kick();
      if (G.onResize) G.onResize(W, H);
    }
    G.resize = resize;
    if (window.ResizeObserver) new ResizeObserver(function () { resize(); }).observe(box); else window.addEventListener("resize", resize);

    // ---------------------------------------------------------------- overlay: flash, ring, labels, static lines
    var fx = [];
    G.flash = function (list) {
      if (reduced || !list.length) return;
      var seen = {};
      fx.push({ t0: performance.now(), dur: 800, routes: list.map(function (it) { return it.route; }).filter(function (r) { if (seen[r]) return false; seen[r] = 1; return r >= 0; }) });
      kick();
    };
    G.ring = function (lon, lat) { if (reduced) return; fx.push({ t0: performance.now(), dur: 1500, ring: [lon, lat] }); kick(); };
    function routePts(r, a, b) {
      var out = [], base = r * X.NS * 2, n0 = Math.max(0, Math.floor(a * 63)), n1 = Math.min(63, Math.ceil(b * 63));
      for (var n = n0; n <= n1; n++) out.push(P(X.R.ll[base + n * 2], X.R.ll[base + n * 2 + 1]));
      return out;
    }
    function strokePts(pts) {
      ctx.beginPath();
      for (var i = 0; i < pts.length; i++) {
        var q = pts[i];
        if (i && (Math.abs(q.lr - pts[i - 1].lr) > 180 && st.morph > 0.5)) ctx.moveTo(q.x, q.y); else if (i) ctx.lineTo(q.x, q.y); else ctx.moveTo(q.x, q.y);
      }
      ctx.stroke();
    }
    function staticLines() {
      var by = {};
      Object.keys(cur).forEach(function (k) {
        var it = cur[k], o = by[it.route] || (by[it.route] = { v: 0, g: {}, r: {}, it: it, best: it });
        var fg = function (c) { return c.role > 0 && c.role < 4 ? 1 : 0; };   // the line's tooltip: a role item first, then the largest
        if (fg(it) > fg(o.best) || (fg(it) === fg(o.best) && it.v > o.best.v)) o.best = it;
        o.v += it.v; o.g[it.g] = (o.g[it.g] || 0) + it.v; if (it.role) o.r[it.role] = (o.r[it.role] || 0) + it.v;
      });
      var arr = Object.keys(by).map(function (r) { return by[r]; }), u = st.unit || 1;
      arr.sort(function (a, b) { return a.v - b.v; });
      drawn = [];
      ctx.lineCap = "round";
      arr.forEach(function (o) {
        var top = Object.keys(o.g).sort(function (a, b) { return o.g[b] - o.g[a]; })[0], rk = [1, 2, 3].filter(function (r) { return o.r[r]; });
        var col = rk.length ? [0, X.TARGET, X.COMP, X.REF][rk[0]] : X.GCOL[+top];
        var pts = routePts(o.it.route, 0, 1), f = d3.mean(pts, function (q) { return q.f; });
        if (!rk.length && o.r[4]) f *= 0.15;
        if (hovIso && o.it.e !== hovIso && o.it.i !== hovIso) f *= 0.08;
        ctx.globalAlpha = 0.15 + 0.7 * f; ctx.strokeStyle = col || X.GCOL[o.it.g];
        ctx.lineWidth = 0.5 + 0.4 * Math.sqrt(o.v / u); strokePts(pts);   // US$ 2.5 bn: 0.9 px; US$ 500 bn: 6.2 px
        if (f > 0.03) drawn.push({ it: o.best, pts: pts, w: ctx.lineWidth });
      });
      ctx.globalAlpha = 1;
    }
    var labItems = [], drawn = [];
    // reduced motion: the line under the pointer (top line first), within 6 px
    function pickLine(mx, my) {
      for (var n = drawn.length - 1; n >= 0; n--) {
        var L = drawn[n], lim = Math.max(6, L.w / 2 + 3);
        for (var i = 1; i < L.pts.length; i++) {
          var a = L.pts[i - 1], b = L.pts[i], dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
          if (l2 > 4e4 || a.f < 0.5 || b.f < 0.5) continue;   // a jump across the 2D map edge, or the far side
          var t = l2 ? Math.max(0, Math.min(1, ((mx - a.x) * dx + (my - a.y) * dy) / l2)) : 0;
          if (Math.hypot(a.x + t * dx - mx, a.y + t * dy - my) < lim) return L.it;
        }
      }
      return null;
    }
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
      if (labItems.length) {   // keep labels off the caption card, the key and the controls
        var b0 = box.getBoundingClientRect();
        document.querySelectorAll(".th-step.on .th-card, .th-gkey, .th-ctl, .th-gyear, .th-skip").forEach(function (e) {
          var r = e.getBoundingClientRect(); if (r.width && r.bottom > b0.top && r.top < b0.bottom) boxes.push([r.left - b0.left, r.top - b0.top, r.right - b0.left, r.bottom - b0.top]);
        });
      }
      var nObs = boxes.length;
      labItems.forEach(function (L) {
        var pt = X.PTS[L.o.iso], el = L.el;
        if (!pt || st.fly > 0.05) { el.hidden = true; return; }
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
        ctx.globalAlpha = 0.8; ctx.strokeStyle = "#f4f1e8"; ctx.lineWidth = 1;
        var ax = ok[0] > q.x ? ok[0] : ok[2], ay = Math.max(ok[1], Math.min(ok[3], q.y));
        ctx.beginPath(); ctx.moveTo(q.x, q.y); ctx.lineTo(ax, ay); ctx.stroke();
        ctx.beginPath(); ctx.arc(q.x, q.y, 2.5, 0, 7); ctx.fillStyle = "#f4f1e8"; ctx.fill(); ctx.globalAlpha = 1;
      });
      G.labelBoxes = boxes.slice(nObs);
    }
    function overlay(now) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      if (reduced && st.fly < 0.5) staticLines();
      fx = fx.filter(function (e) { return now - e.t0 < e.dur; });
      fx.forEach(function (e) {
        var t = (now - e.t0) / e.dur;
        if (e.ring) {
          var r = 175 * t, c = e.ring, pts = [];
          for (var k = 0; k <= 96; k++) {   // small circle of angular radius r around c
            var b = k / 96 * 2 * Math.PI, la1 = c[1] * RAD, d = r * RAD;
            var la2 = Math.asin(Math.sin(la1) * Math.cos(d) + Math.cos(la1) * Math.sin(d) * Math.cos(b));
            var lo2 = c[0] * RAD + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(la1), Math.cos(d) - Math.sin(la1) * Math.sin(la2));
            pts.push(P(lo2 / RAD, la2 / RAD));
          }
          ctx.lineWidth = 2.5; ctx.strokeStyle = "#f4f1e8";
          for (k = 1; k < pts.length; k++) {
            ctx.globalAlpha = (1 - t) * 0.9 * Math.min(pts[k].f, pts[k - 1].f);
            if (Math.abs(pts[k].x - pts[k - 1].x) > W / 3) continue;
            ctx.beginPath(); ctx.moveTo(pts[k - 1].x, pts[k - 1].y); ctx.lineTo(pts[k].x, pts[k].y); ctx.stroke();
          }
        } else {
          var head = Math.min(1, t * 1.25), tail = Math.max(0, head - 0.35);
          ctx.lineCap = "round"; ctx.shadowColor = X.TARGET; ctx.shadowBlur = 10; ctx.strokeStyle = "#fff1e6";
          ctx.globalAlpha = t < 0.8 ? 1 : (1 - t) * 5; ctx.lineWidth = 2.6;
          e.routes.forEach(function (r) { strokePts(routePts(r, tail, head)); });
          ctx.shadowBlur = 0;
        }
      });
      ctx.globalAlpha = 1;
      placeLabels();
    }

    // ---------------------------------------------------------------- interaction
    var drag = null, pointers = {}, pinch = null, allowTouch = false;
    G.touchOK = function (on) { allowTouch = !!on; cv.style.touchAction = on ? "none" : "pan-y"; box.classList.toggle("th-touch", !!on); };
    G.touchOK(false);
    cv.addEventListener("pointerdown", function (ev) {
      pointers[ev.pointerId] = [ev.clientX, ev.clientY];
      var ids = Object.keys(pointers);
      if (ids.length === 2) { var a = pointers[ids[0]], b = pointers[ids[1]]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: st.zoom }; drag = null; }
      else { go = null; drag = { x: ev.clientX, y: ev.clientY, lon: st.lon0, lat: st.lat0, moved: false }; }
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
        var k = 180 / (Math.PI * Math.min(W, H) * 0.45 * st.zoom);
        st.lon0 = ((drag.lon - dx * k + 540) % 360 + 360) % 360 - 180;
        if (st.morph < 0.5 && (ev.pointerType !== "touch" || allowTouch)) st.lat0 = Math.max(-60, Math.min(75, drag.lat + dy * k));
        st.dirty = true; kick(); if (G.onTurn) G.onTurn(st.lon0); return;
      }
      if (ev.pointerType === "mouse") hover(ev);
    });
    function up(ev) {
      var wasTap = drag && !drag.moved && ev.type === "pointerup";   // pointercancel: the page took the swipe to scroll
      delete pointers[ev.pointerId]; if (Object.keys(pointers).length < 2) pinch = null;
      drag = null;
      if (wasTap) { if (G.onTap) G.onTap(pick(ev), ev); if (ev.pointerType !== "mouse") hover(ev); }
    }
    cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
    cv.addEventListener("pointerleave", function (ev) { if (!drag && ev.pointerType === "mouse") { G.hover(null); T.tip.hide(); } });   // a finger lifting also "leaves"
    // turn to a place (a camera move for one story step, not an automatic spin); none under reduced motion
    var go = null;
    G.goTo = function (lon, lat, ms) {
      var d = ((lon - st.lon0 + 540) % 360 + 360) % 360 - 180;
      go = { t0: performance.now(), dur: reduced ? 0 : (ms == null ? 1100 : ms), lon0: st.lon0, dl: d, lat0: st.lat0, dt: lat - st.lat0 }; kick();
    };
    function stepGo(now) {
      if (!go) return;
      var t = go.dur ? Math.min(1, (now - go.t0) / go.dur) : 1, e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      st.lon0 = ((go.lon0 + go.dl * e + 540) % 360 + 360) % 360 - 180; st.lat0 = go.lat0 + go.dt * e; st.dirty = true;
      if (G.onTurn) G.onTurn(st.lon0);
      if (t >= 1) go = null;
    }
    G.setShift = function (f) { st.shift = f; st.dirty = true; kick(); };
    G.zoom = function (z) { go = null; st.zoom = Math.max(0.6, Math.min(3.5, z)); st.dirty = true; kick(); };
    G.turn = function (lon) { go = null; st.lon0 = lon; st.dirty = true; kick(); };
    G.view2d = function (on) { if (flatNames !== !!on) { flatNames = !!on; paintTex(); } st.morphTo = on ? 1 : 0; if (reduced) st.morph = st.morphTo; st.dirty = true; kick(); };
    G.hover = function (iso) {
      if (iso === hovIso) return;
      hovIso = iso; DU.uHov.value = iso && X.cid[iso] != null ? X.cid[iso] : -1; st.dirty = true; kick();
      if (G.onHoverCountry) G.onHoverCountry(iso);
    };
    // nearest moving dot within 8 px, else the country under the pointer
    function pick(ev) {
      var r = cv.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top;
      if (st.fly > 0.5) return G.pickScatter ? { scatter: G.pickScatter(mx, my) } : {};
      var best = null, bd = 64, tnow = DU.uT.value, mixv = DU.uMix.value;
      if (dgeo && !reduced) {
        var A = {}; ["aRoute", "aPhase", "aSpeed", "aA0", "aA1"].forEach(function (a) { A[a] = dgeo.getAttribute(a).array; });
        for (var p = 0; p < inst.n; p++) {
          if (A.aA0[p] + (A.aA1[p] - A.aA0[p]) * mixv < 0.5) continue;
          var s = (tnow * A.aSpeed[p] + A.aPhase[p]) % 1, f = s * 63, i0 = Math.floor(f), b = (A.aRoute[p] | 0) * X.NS * 2, w = f - i0, i1 = Math.min(63, i0 + 1);
          var q = P(X.R.ll[b + i0 * 2] * (1 - w) + X.R.ll[b + i1 * 2] * w, X.R.ll[b + i0 * 2 + 1] * (1 - w) + X.R.ll[b + i1 * 2 + 1] * w);
          if (q.f < 0.6) continue;
          var d = (q.x - mx) * (q.x - mx) + (q.y - my) * (q.y - my);
          if (d < bd) { bd = d; best = p; }
        }
      }
      if (reduced) { var li = pickLine(mx, my); if (li) return { flow: li }; }
      if (best != null) {
        var it = null;   // the dot's own item: instance ranges in the order setItems wrote them
        items.some(function (c) { if (best >= c.p0 && best < c.p0 + c.m) { it = c.it; return true; } return false; });
        if (it) return { flow: it };
      }
      var ray = new THREE.Raycaster(); ray.setFromCamera(new THREE.Vector2(mx / W * 2 - 1, 1 - my / H * 2), cam);
      var lon, lat;
      if (st.morph > 0.5) {
        var t = -ray.ray.origin.z / ray.ray.direction.z, px = ray.ray.origin.x + t * ray.ray.direction.x, py = ray.ray.origin.y + t * ray.ray.direction.y;
        lon = px / 0.5 / RAD + st.lon0; lat = py / 0.5 / RAD;
        if (Math.abs(lat) > 90 || Math.abs(px / 0.5 / RAD) > 180) return {};
      } else {
        var o = ray.ray.origin, dv = ray.ray.direction, bq = o.dot(dv), c = o.dot(o) - 1, disc = bq * bq - c;
        if (disc < 0) return {};
        var tt = -bq - Math.sqrt(disc), hp = new THREE.Vector3(o.x + tt * dv.x, o.y + tt * dv.y, o.z + tt * dv.z);
        hp.applyMatrix3(rot.clone().transpose());
        lat = Math.asin(Math.max(-1, Math.min(1, hp.y))) / RAD; lon = Math.atan2(hp.x, hp.z) / RAD;
      }
      lon = ((lon + 540) % 360 + 360) % 360 - 180;
      for (var i = 0; i < feats.length; i++) {
        var bb = bounds[i];
        if (lat < bb[0][1] || lat > bb[1][1]) continue;
        if (bb[0][0] <= bb[1][0] && (lon < bb[0][0] || lon > bb[1][0])) continue;
        if (d3.geoContains(feats[i], [lon, lat])) return { iso: feats[i].properties.k };
      }
      return {};
    }
    G.pick = pick;
    var hovT = 0;
    function hover(ev) {
      var now = performance.now(); if (now - hovT < 40) return; hovT = now;
      var p = pick(ev);
      if (G.onPick) G.onPick(p, ev);
    }

    // ---------------------------------------------------------------- loop
    var raf = 0, visible = true, frames = 0, fpsT = performance.now();
    G.fps = 0;
    function needLoop() { return !reduced || fx.length || go || st.morph !== st.morphTo || st.fly !== st.flyTo || DU.uMix.value < 1; }
    function kick() { if (!raf && visible) raf = requestAnimationFrame(frame); }
    G.kick = kick;
    function frame(now) {
      raf = 0;
      var dtm = Math.min(0.05, (now - (frame.t || now)) / 1000); frame.t = now;
      if (st.morph !== st.morphTo) { st.morph += Math.sign(st.morphTo - st.morph) * dtm / 0.8; if (Math.abs(st.morph - st.morphTo) < 0.02) st.morph = st.morphTo; st.dirty = true; }
      if (st.fly !== st.flyTo) { st.fly += Math.sign(st.flyTo - st.fly) * dtm / 1.6; if (Math.abs(st.fly - st.flyTo) < 0.01) st.fly = st.flyTo; st.dirty = true; }
      stepGo(now);
      DU.uMix.value = Math.min(1, (now - st.mixT0) / st.mixDur);
      earth.material.uniforms.uDim.value = 1 - 0.55 * Math.min(1, st.fly);
      DU.uT.value = reduced ? 0 : now / 1000;
      DU.uFade.value = reduced ? 0 : Math.max(0, 1 - st.fly * 1.6); SU.uFly.value = st.fly * 1.6;
      if (spts) spts.visible = st.fly > 0;
      if (dots) dots.visible = !reduced && st.fly < 0.65;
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
