/* E-commerce atlas v2.0, Shopify chapter, part 2 of 6: the globe scene, EC.scenes.shopify(THREE, data, opts).
   Contract (overview and chapter): returns {scene, camera, resize(w, h), tick(dt, t) -> true if a new frame is needed,
   setStep(k), setBright(b), pick(x, y), dispose()}; it creates no renderer and no canvas. opts {mini, theme: "light"|"dark", dark (old flag, = theme dark)}.
   v2.1 contract additions (AGENT_COMMON_E.md): setTheme(k), bg() -> "#rrggbb" clear colour, labels() -> [{x, y, text, cls}] in CSS px
   (mini: the four largest store countries, HTML overlay), pick(x, y) in mini mode -> {title, rows}; mini mode builds its own arcs.
   Full mode (the chapter hero) also has: view / setView(lon, lat, zoom, ms), setArcs, setRings, setLabels, setFocus, setHover,
   overlay(ctx) (arcs with widths, rings, labels drawn on a 2D canvas above the GL canvas), project(lon, lat).
   data (full): {pts (S.decode), cols, cs}; data (mini): mini.json {arcs: [[lon1, lat1, lon2, lat2, stores]], pts: [[lon, lat, group]], cols}.
   One THREE.Points holds every store (one vertex each, round soft dots, additive); arcs are great circles lifted off the
   globe; dots run along them (moved on the CPU, a few hundred). Land is a canvas texture painted from data/carbon/geo.json. */
(function () {
  "use strict";
  var E = window.EC, S = E.sh, RAD = Math.PI / 180;
  if (!E || !S) return;
  E.scenes = E.scenes || {};
  var VS_P = [
    "attribute vec4 aA; attribute vec4 aB; uniform vec3 uCols[6]; uniform float uSize, uDpr, uHome, uVn, uDim, uFoc, uBr, uAm; varying vec4 vC;",
    "void main() {",
    "  vec4 wp = modelMatrix * vec4(position, 1.); float face = smoothstep(.96, 1.06, dot(wp.xyz, cameraPosition));",
    "  float a = .62 * uAm, sz = uSize;",
    "  a *= mix(1., mix(.015, 1.4, aA.y), uHome); sz *= mix(1., mix(.55, 1.15, aA.y), uHome);",
    "  a *= mix(1., mix(.02, 1., aA.z), uVn); sz *= mix(1., mix(.6, 2., aA.z), uVn);",
    "  if (uFoc > -.5) a *= abs(aB.x - uFoc) < .5 ? 1. : .12;",
    "  vC = vec4(uCols[int(aA.x + .5)], min(1., a * face * (1. - uDim)) * uBr);",
    "  gl_PointSize = sz * uDpr * mix(.55, 1., face); gl_Position = projectionMatrix * viewMatrix * wp; }"].join("\n");
  var FS_P = "varying vec4 vC; void main() { float d = length(gl_PointCoord - .5); if (d > .5 || vC.a < .004) discard; gl_FragColor = vec4(vC.rgb, vC.a * (1. - smoothstep(.15, .5, d))); }";
  var VS_D = [
    "attribute vec4 aD; uniform float uSize, uDpr, uBr; varying vec4 vC;",
    "void main() {",
    "  vec4 wp = modelMatrix * vec4(position, 1.); float face = smoothstep(.96, 1.06, dot(wp.xyz, cameraPosition));",
    "  vC = vec4(aD.rgb, aD.a * face * uBr); gl_PointSize = uSize * uDpr * mix(.6, 1., face); gl_Position = projectionMatrix * viewMatrix * wp; }"].join("\n");
  var VS_L = [
    "attribute float aAl; attribute vec3 aC; uniform float uBr; varying vec4 vC;",
    "void main() {",
    "  vec4 wp = modelMatrix * vec4(position, 1.); float face = smoothstep(.96, 1.06, dot(wp.xyz, cameraPosition));",
    "  vC = vec4(aC, aAl * face * uBr); gl_Position = projectionMatrix * viewMatrix * wp; }"].join("\n");
  var FS_L = "varying vec4 vC; void main() { gl_FragColor = vC; }";
  var VS_E = "varying vec2 vUv; varying float vN; void main() { vUv = uv; vec4 wp = modelMatrix * vec4(position, 1.); vN = dot(normalize(wp.xyz), normalize(cameraPosition - wp.xyz)); gl_Position = projectionMatrix * viewMatrix * wp; }";
  var FS_E = "uniform sampler2D uTex; uniform float uBr; uniform vec3 uRim, uBg; varying vec2 vUv; varying float vN; void main() { vec3 c = texture2D(uTex, vUv).rgb; c = mix(c, uRim, pow(1. - clamp(vN, 0., 1.), 3.) * .55); gl_FragColor = vec4(mix(uBg, c, .35 + .65 * uBr), 1.); }";
  function hex(c) { var n = parseInt(c.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; }

  E.scenes.shopify = function (THREE, data, opts) {
    opts = opts || {};
    var mini = !!opts.mini, phone = E.phone(), reduced = E.reduced(), dpr = Math.min(2.5, window.devicePixelRatio || 1);
    var th = opts.theme === "light" ? "light" : "dark", PL = S.pal(th);
    var scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.05, 50), world = new THREE.Group(); scene.add(world);
    var W = 1, H = 1, A = {}, geoP = null, geo = null, pending = true, anim = 0;
    var view = { lon: mini ? 20 : -30, lat: mini ? 22 : 28, zoom: 1 }, go = null;
    var cur = { home: 0, vn: 0, dim: 0 }, tgt = { home: 0, vn: 0, dim: 0 }, br = 1;
    A.scene = scene; A.camera = camera; A.view = view; A.mini = mini;

    // ---------------------------------------------------------------- pts
    var pts = data.pts, n;
    if (Array.isArray(pts)) {   // mini.json rows [lon, lat, group]
      n = pts.length; pts = { n: n, lon: new Float32Array(n), lat: new Float32Array(n), grp: new Uint8Array(n), flag: new Uint8Array(n), c: new Uint8Array(n) };
      data.pts.forEach(function (r, i) { pts.lon[i] = r[0]; pts.lat[i] = r[1]; pts.grp[i] = r[2]; });
    }
    n = pts.n;
    var pos = new Float32Array(n * 3), aA = new Float32Array(n * 4), aB = new Float32Array(n * 4);
    for (var i = 0; i < n; i++) {
      var lo = pts.lon[i] * RAD, la = pts.lat[i] * RAD, r = 1.003;
      pos[i * 3] = Math.cos(la) * Math.sin(lo) * r; pos[i * 3 + 1] = Math.sin(la) * r; pos[i * 3 + 2] = Math.cos(la) * Math.cos(lo) * r;
      aA[i * 4] = pts.grp[i]; aA[i * 4 + 1] = pts.flag[i] & 1 ? 1 : 0; aA[i * 4 + 2] = pts.flag[i] & 2 ? 1 : 0; aA[i * 4 + 3] = pts.flag[i] & 16 ? 1 : 0;
      aB[i * 4] = pts.c[i]; aB[i * 4 + 1] = (i * 0.618) % 1;
    }
    var cv3 = []; PL.grp.forEach(function (h) { var c = hex(h); cv3.push(new THREE.Vector3(c[0], c[1], c[2])); });
    var pg = new THREE.BufferGeometry();
    pg.setAttribute("position", new THREE.BufferAttribute(pos, 3)); pg.setAttribute("aA", new THREE.BufferAttribute(aA, 4)); pg.setAttribute("aB", new THREE.BufferAttribute(aB, 4));
    var PU = { uCols: { value: cv3 }, uSize: { value: mini ? 1.5 : phone ? 2.0 : 2.3 }, uDpr: { value: dpr }, uHome: { value: 0 }, uVn: { value: 0 }, uDim: { value: 0 }, uFoc: { value: -1 }, uBr: { value: 1 }, uAm: { value: PL.am } };
    var blend = function () { return PL.add ? THREE.AdditiveBlending : THREE.NormalBlending; };
    var pm = new THREE.ShaderMaterial({ uniforms: PU, vertexShader: VS_P, fragmentShader: FS_P, transparent: true, depthTest: false, depthWrite: false, blending: blend() });
    var points = new THREE.Points(pg, pm); points.frustumCulled = false; points.renderOrder = 2; world.add(points);

    // ---------------------------------------------------------------- earth
    var TW = mini ? 1024 : phone ? 2048 : 4096, tc = document.createElement("canvas"); tc.width = TW; tc.height = TW / 2;
    var tx = tc.getContext("2d"), tex = new THREE.CanvasTexture(tc); tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = 4;
    tx.fillStyle = PL.sea; tx.fillRect(0, 0, TW, TW / 2); tex.needsUpdate = true;
    var NX = 121, NY = 61, ep = new Float32Array(NX * NY * 3), eu = new Float32Array(NX * NY * 2), ei = [], j, k;
    for (j = 0; j < NY; j++) for (k = 0; k < NX; k++) {
      var lo2 = (-180 + k * 3) * RAD, la2 = (-90 + j * 3) * RAD, q = j * NX + k;
      ep[q * 3] = Math.cos(la2) * Math.sin(lo2); ep[q * 3 + 1] = Math.sin(la2); ep[q * 3 + 2] = Math.cos(la2) * Math.cos(lo2);
      eu[q * 2] = k / (NX - 1); eu[q * 2 + 1] = j / (NY - 1);
    }
    for (j = 0; j < NY - 1; j++) for (k = 0; k < NX - 1; k++) { var b = j * NX + k; ei.push(b, b + 1, b + NX, b + 1, b + NX + 1, b + NX); }
    var eg = new THREE.BufferGeometry(); eg.setAttribute("position", new THREE.BufferAttribute(ep, 3)); eg.setAttribute("uv", new THREE.BufferAttribute(eu, 2)); eg.setIndex(ei);
    var hv = function (h) { var c = hex(h); return new THREE.Vector3(c[0], c[1], c[2]); };
    var EU = { uTex: { value: tex }, uBr: { value: 1 }, uRim: { value: new THREE.Vector3(PL.rim[0], PL.rim[1], PL.rim[2]) }, uBg: { value: hv(PL.bg) } };
    var earth = new THREE.Mesh(eg, new THREE.ShaderMaterial({ uniforms: EU, vertexShader: VS_E, fragmentShader: FS_E, side: THREE.FrontSide }));
    earth.frustumCulled = false; world.add(earth);
    function paintEarth() {
      tx.fillStyle = PL.sea; tx.fillRect(0, 0, TW, TW / 2);
      if (geo) S.paintLand(tx, geo, function (lo) { return (lo + 180) / 360 * TW; }, function (la) { return (90 - la) / 180 * TW / 2; }, PL.land, PL.border, mini ? (th === "light" ? 0.8 : 0) : Math.max(1, TW / 2200), 3, TW - 3);
      tex.needsUpdate = true;
    }
    S.geo().then(function (g) {
      geo = g; paintEarth(); pending = false; anim = Math.max(anim, 2);
      if (A.onGeo) A.onGeo(g);
    }, function () { pending = false; });

    // ---------------------------------------------------------------- arcs: GL lines (mini), dots along them
    var arcs = [], lines = null, dotsG = null, dots = null, CAP = 900, DP = new Float32Array(CAP * 3), DD = new Float32Array(CAP * 4);
    dotsG = new THREE.BufferGeometry(); dotsG.setAttribute("position", new THREE.BufferAttribute(DP, 3)); dotsG.setAttribute("aD", new THREE.BufferAttribute(DD, 4));
    dotsG.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 3);   // finite and fixed: the dots stay near the unit globe (no NaN sphere on the first render)
    dots = new THREE.Points(dotsG, new THREE.ShaderMaterial({ uniforms: { uSize: { value: mini ? 2.2 : 3 }, uDpr: { value: dpr }, uBr: { value: 1 } }, vertexShader: VS_D, fragmentShader: FS_P.replace("vC.a < .004", "vC.a < .004"), transparent: true, depthTest: false, depthWrite: false, blending: blend() }));
    dots.frustumCulled = false; dots.renderOrder = 3; dotsG.setDrawRange(0, 0); world.add(dots);
    var BR = { value: 1 }, nd = 0, nmax = 1;
    // list items: {lon1, lat1, lon2, lat2, n, col (hex), a (alpha), w (px; default from n), hl (bool)}
    A.setArcs = function (list) {
      list = list || []; nmax = 1; list.forEach(function (o) { if (o.n > nmax) nmax = o.n; });
      arcs = list.map(function (o, idx) {
        var g = S.arcXYZ(o.lon1, o.lat1, o.lon2, o.lat2, 48, o.lift), c = hex(o.col || PL.arc);
        return { o: o, xyz: g.xyz, d: g.d, c: c, a: o.a == null ? 0.8 : o.a, w: o.w || (0.5 + 1.1 * Math.sqrt(o.n / nmax)), ph: (idx * 0.381966) % 1 };
      });
      var m = 0; arcs.forEach(function (a) { a.nd = Math.min(5, Math.max(1, Math.round(Math.sqrt(a.o.n) / 9))); if (mini) a.nd = 2; m += a.nd; });
      if (m > CAP) arcs.forEach(function (a) { a.nd = 1; });
      if (lines) { world.remove(lines); lines.geometry.dispose(); lines.material.dispose(); lines = null; }
      if (mini && arcs.length) {
        var segs = 0; arcs.forEach(function (a) { segs += 47; });
        var lp = new Float32Array(segs * 6), la3 = new Float32Array(segs * 2), lc = new Float32Array(segs * 6), p = 0;
        arcs.forEach(function (a) {
          for (var s = 0; s < 47; s++) {
            for (var e = 0; e < 2; e++) {
              var t = s + e; lp[p * 3] = a.xyz[t * 3]; lp[p * 3 + 1] = a.xyz[t * 3 + 1]; lp[p * 3 + 2] = a.xyz[t * 3 + 2];
              la3[p] = (th === "light" ? 0.22 : 0.12) + 0.3 * Math.sqrt(a.o.n / nmax); lc[p * 3] = a.c[0]; lc[p * 3 + 1] = a.c[1]; lc[p * 3 + 2] = a.c[2]; p++;
            }
          }
        });
        var lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.BufferAttribute(lp, 3)); lg.setAttribute("aAl", new THREE.BufferAttribute(la3, 1)); lg.setAttribute("aC", new THREE.BufferAttribute(lc, 3));
        lines = new THREE.LineSegments(lg, new THREE.ShaderMaterial({ uniforms: { uBr: BR }, vertexShader: VS_L, fragmentShader: FS_L, transparent: true, depthTest: false, depthWrite: false, blending: blend() }));
        lines.frustumCulled = false; lines.renderOrder = 1; world.add(lines);
      }
      anim = Math.max(anim, 2); moveDots(0, 0);
    };
    var tt = 0;
    function moveDots(dt, t) {
      var m = 0, ab = reduced ? 0 : 1; if (!isFinite(t)) t = 0;
      arcs.forEach(function (a) {
        for (var q = 0; q < a.nd; q++, m++) {
          var s = reduced ? (a.ph + q / a.nd) % 1 : ((t * (0.07 + 0.05 / Math.max(0.35, a.d)) + a.ph + q / a.nd) % 1); if (!isFinite(s)) s = 0; var f = s * 47, i0 = Math.min(46, Math.floor(f)), w = f - i0;
          for (var c = 0; c < 3; c++) { var v = a.xyz[i0 * 3 + c] * (1 - w) + a.xyz[(i0 + 1) * 3 + c] * w; DP[m * 3 + c] = isFinite(v) ? v : 0; }   // never a NaN position
          DD[m * 4] = a.c[0]; DD[m * 4 + 1] = a.c[1]; DD[m * 4 + 2] = a.c[2]; DD[m * 4 + 3] = (reduced ? 0 : 1) * Math.min(1, 1.8 * Math.sin(Math.PI * s)) * 0.9 * (mini ? 0.8 : a.o.hl === false ? 0.5 : 1);
        }
      });
      dotsG.setDrawRange(0, m); dotsG.getAttribute("position").needsUpdate = true; dotsG.getAttribute("aD").needsUpdate = true; nd = m; return ab;
    }

    // ---------------------------------------------------------------- overlay (full mode): arc strokes, rings, labels, hover outline
    var rings = [], labels = [], hov = -1, hovK = null, V3 = new THREE.Vector3(), cpos = camera.position;
    A.setRings = function (l) { rings = l || []; anim = Math.max(anim, 2); };
    A.setLabels = function (l) { labels = l || []; anim = Math.max(anim, 2); };
    A.setHover = function (k3) { if (k3 !== hovK) { hovK = k3; anim = Math.max(anim, 2); } };
    function proj(x, y, z, out) {   // world point -> screen {x, y, f}
      V3.set(x, y, z).applyQuaternion(world.quaternion);
      var f = Math.max(0, Math.min(1, (V3.dot(cpos) - 0.97) / 0.11)); V3.project(camera);
      out.x = (V3.x + 1) / 2 * W; out.y = (1 - V3.y) / 2 * H; out.f = f; return out;
    }
    function ll(lon, lat, r) { lon *= RAD; lat *= RAD; return [Math.cos(lat) * Math.sin(lon) * (r || 1), Math.sin(lat) * (r || 1), Math.cos(lat) * Math.cos(lon) * (r || 1)]; }
    A.project = function (lon, lat) { var v = ll(lon, lat), o = {}; return proj(v[0], v[1], v[2], o); };
    function strokePts(ctx, P) {
      ctx.beginPath(); var pen = false;
      P.forEach(function (p) { if (p.f < 0.5) { pen = false; return; } if (pen) ctx.lineTo(p.x, p.y); else { ctx.moveTo(p.x, p.y); pen = true; } });
      ctx.stroke();
    }
    A.overlay = function (ctx, dprv) {
      ctx.setTransform(dprv, 0, 0, dprv, 0, 0); ctx.clearRect(0, 0, W, H); ctx.lineCap = "round"; ctx.lineJoin = "round";
      var o = {};
      if (hovK && geo && geo[hovK]) {
        ctx.strokeStyle = PL.hov; ctx.lineWidth = 1.4; ctx.globalAlpha = 0.9;
        geo[hovK].forEach(function (poly) { poly.forEach(function (r) { var P = []; for (var i = 0; i < r.length; i += 2) { var v = ll(r[i][0], r[i][1], 1.004); P.push(proj(v[0], v[1], v[2], {})); } strokePts(ctx, P); }); });
      }
      arcs.slice().sort(function (a, b) { return a.w - b.w; }).forEach(function (a) {
        var P = []; for (var i = 0; i < 48; i++) P.push(proj(a.xyz[i * 3], a.xyz[i * 3 + 1], a.xyz[i * 3 + 2], {}));
        ctx.strokeStyle = "rgb(" + Math.round(a.c[0] * 255) + "," + Math.round(a.c[1] * 255) + "," + Math.round(a.c[2] * 255) + ")";
        // thin and soft (Thinh, 2026-12-16): a faint wide stroke under a fine line, both fading toward the two ends and toward the
        // edge of the globe; drawn piece by piece with flat caps, so the pieces do not add up to beads
        var al = a.a * (a.o.hl === false ? 0.35 : 1); ctx.lineCap = "butt";
        [[a.w * 3.5, 0.1], [a.w, 0.85]].forEach(function (s) {
          ctx.lineWidth = s[0];
          for (var j = 0; j < 47; j++) {
            var f = Math.min(P[j].f, P[j + 1].f); if (f < 0.03) continue;
            ctx.globalAlpha = al * s[1] * f * (0.3 + 0.7 * Math.sin(Math.PI * (j + 0.5) / 47));
            ctx.beginPath(); ctx.moveTo(P[j].x, P[j].y); ctx.lineTo(P[j + 1].x, P[j + 1].y); ctx.stroke();
          }
        });
        ctx.lineCap = "round";
      });
      rings.forEach(function (rg) {   // rest of the world: a ring around the store country, thicker when more stores ship everywhere
        var P = [], c = ll(rg.lon, rg.lat), la1 = rg.lat * RAD, d = (rg.r || 5) * RAD;
        for (var q = 0; q <= 72; q++) {
          var bb = q / 72 * 2 * Math.PI, la2 = Math.asin(Math.sin(la1) * Math.cos(d) + Math.cos(la1) * Math.sin(d) * Math.cos(bb));
          var lo2 = rg.lon * RAD + Math.atan2(Math.sin(bb) * Math.sin(d) * Math.cos(la1), Math.cos(d) - Math.sin(la1) * Math.sin(la2));
          var v = ll(lo2 / RAD, la2 / RAD, 1.004); P.push(proj(v[0], v[1], v[2], {}));
        }
        ctx.strokeStyle = rg.col || PL.arc; ctx.globalAlpha = 0.85; ctx.lineWidth = 0.8 + 1.4 * (rg.share || 0.3); ctx.setLineDash([1.5, 4]); strokePts(ctx, P); ctx.setLineDash([]);
      });
      ctx.globalAlpha = 1;
      var boxes = [], fs = phone ? 11 : 12; ctx.font = "500 " + fs + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textBaseline = "middle";
      labels.forEach(function (L) {
        var p = A.project(L.lon, L.lat); if (p.f < 0.7 || p.x < 6 || p.y < 6 || p.x > W - 6 || p.y > H - 6) return;
        var w = ctx.measureText(L.text).width, offs = [[8, -10], [8, 12], [-8 - w, -10], [-8 - w, 12]], ok = null;
        for (var i = 0; i < offs.length && !ok; i++) {
          var bx = [p.x + offs[i][0], p.y + offs[i][1] - 8, p.x + offs[i][0] + w, p.y + offs[i][1] + 8];
          if (W > 600 && bx[2] > W - 60 && bx[1] < 145) continue;   // under the zoom buttons
          if (bx[0] < 4 || bx[2] > W - 4 || bx[1] < 4 || bx[3] > H - 4) continue;
          if (boxes.some(function (c) { return bx[0] < c[2] + 3 && bx[2] > c[0] - 3 && bx[1] < c[3] + 3 && bx[3] > c[1] - 3; })) continue;
          ok = bx;
        }
        if (!ok) return; boxes.push(ok); A.boxes = boxes;
        ctx.fillStyle = L.em ? PL.em : PL.ink; ctx.strokeStyle = PL.halo; ctx.lineWidth = 3; ctx.globalAlpha = 0.95;
        ctx.strokeText(L.text, ok[0], (ok[1] + ok[3]) / 2); ctx.fillText(L.text, ok[0], (ok[1] + ok[3]) / 2);
        ctx.beginPath(); ctx.arc(p.x, p.y, 2.2, 0, 7); ctx.fillStyle = PL.ink; ctx.fill();
      });
      ctx.globalAlpha = 1;
    };

    // ---------------------------------------------------------------- camera, view, steps
    function dist() { var f = Math.tan(camera.fov * RAD / 2); return (mini ? 1.4 : 1.06) / f / Math.min(1, W / H) / view.zoom; }
    function apply() {
      world.rotation.set(view.lat * RAD, -view.lon * RAD, 0, "XYZ"); world.updateMatrixWorld(true);
      camera.position.set(0, 0, dist()); camera.updateMatrixWorld(); camera.updateProjectionMatrix();
    }
    A.resize = function (w, h) { W = Math.max(1, w); H = Math.max(1, h); camera.aspect = W / H; apply(); anim = Math.max(anim, 2); };
    A.setView = function (lon, lat, zoom, ms) {
      zoom = zoom == null ? view.zoom : Math.max(0.7, Math.min(4, zoom)); lat = Math.max(-65, Math.min(78, lat));
      if (!ms || reduced) { go = null; view.lon = lon; view.lat = lat; view.zoom = zoom; apply(); anim = Math.max(anim, 2); return; }
      go = { t0: -1, ms: ms, lon: view.lon, dl: ((lon - view.lon + 540) % 360 + 360) % 360 - 180, lat: view.lat, dt: lat - view.lat, z: view.zoom, dz: zoom - view.zoom };
    };
    A.cancelGo = function () { go = null; };
    A.setStep = function (k) {
      var T = { 1: [0, 0, 0], 2: [1, 0, 0], 3: [0, 0, 0.55], 4: [0, 1, 0.5], 5: [0, 0, 0.45] }[k] || [0, 0, 0];
      tgt.home = T[0]; tgt.vn = T[1]; tgt.dim = T[2]; if (reduced) { cur.home = tgt.home; cur.vn = tgt.vn; cur.dim = tgt.dim; } anim = Math.max(anim, 2);
    };
    A.setFocus = function (i) { PU.uFoc.value = i == null ? -1 : i; anim = Math.max(anim, 2); };
    A.setBright = function (b) { br = b; PU.uBr.value = b; EU.uBr.value = b; BR.value = b; dots.material.uniforms.uBr.value = b; anim = Math.max(anim, 2); };
    // ---------------------------------------------------------------- themes, background, HTML labels, mini arcs
    A.theme = function () { return th; };
    A.bg = function () { return PL.bg; };
    A.setTheme = function (k) {
      k = k === "light" ? "light" : "dark"; if (k === th) return;
      th = k; PL = S.pal(th);
      var i = 0; PL.grp.forEach(function (h) { var c = hex(h); cv3[i].set(c[0], c[1], c[2]); i++; });
      PU.uAm.value = PL.am; [pm, dots.material].forEach(function (m) { m.blending = blend(); m.needsUpdate = true; });
      if (lines) { lines.material.blending = blend(); lines.material.needsUpdate = true; }
      var r = PL.rim; EU.uRim.value.set(r[0], r[1], r[2]); var b = hex(PL.bg); EU.uBg.value.set(b[0], b[1], b[2]);
      paintEarth();
      if (mini && data.arcs) A.setArcs(miniArcs());
      anim = Math.max(anim, 3);
    };
    function miniArcs() { return data.arcs.map(function (r) { return { lon1: r[0], lat1: r[1], lon2: r[2], lat2: r[3], n: r[4], col: PL.arc }; }); }
    A.labels = function () {   // mini mode: the largest store countries as HTML overlay items (x, y = centre, CSS px)
      var out = [];
      if (!mini || !data.top || W < 200) return out;
      data.top.forEach(function (c) {
        var p = A.project(c[0], c[1]); if (p.f < 0.8) return;
        out.push({ x: p.x, y: p.y - 11, text: E.vi() ? c[3] : c[2], cls: "" });
      });
      return out;
    };
    A.tick = function (dt, t) {
      var need = false;
      if (go) {
        if (go.t0 < 0) go.t0 = t; var p = Math.min(1, (t - go.t0) * 1000 / go.ms), e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
        view.lon = ((go.lon + go.dl * e + 540) % 360 + 360) % 360 - 180; view.lat = go.lat + go.dt * e; view.zoom = go.z + go.dz * e; apply();
        if (p >= 1) go = null; else need = true;
      }
      ["home", "vn", "dim"].forEach(function (key) {
        var d = tgt[key] - cur[key];
        if (Math.abs(d) > 0.003) { cur[key] += d * Math.min(1, dt * 7); need = true; } else cur[key] = tgt[key];
        PU["u" + key.charAt(0).toUpperCase() + key.slice(1)].value = cur[key];
      });
      if (arcs.length && !reduced) { moveDots(dt, t); need = true; }
      if (anim > 0) { anim--; need = true; }
      return need || pending;
    };
    A.pick = function (x, y) {
      if (mini && data.arcs) {   // contract: {title, rows}; the shipping route nearest to the pointer
        var best = null, bd = 18 * 18;
        arcs.forEach(function (a) {
          for (var i = 0; i < 48; i += 3) {
            var q = proj(a.xyz[i * 3], a.xyz[i * 3 + 1], a.xyz[i * 3 + 2], {}); if (q.f < 0.5) continue;
            var d = (q.x - x) * (q.x - x) + (q.y - y) * (q.y - y); if (d < bd) { bd = d; best = a; }
          }
        });
        return best ? { title: E.t("sh_route"), rows: [[E.t("sh_stores"), E.int(best.o.n)]] } : null;
      }
      if (!geo) return null;
      var ray = new THREE.Raycaster(); ray.setFromCamera(new THREE.Vector2(x / W * 2 - 1, 1 - y / H * 2), camera);
      var o = ray.ray.origin, d = ray.ray.direction, bq = o.dot(d), c = o.dot(o) - 1, disc = bq * bq - c;
      if (disc < 0) return null;
      var t = -bq - Math.sqrt(disc), hp = new THREE.Vector3(o.x + t * d.x, o.y + t * d.y, o.z + t * d.z).applyQuaternion(world.quaternion.clone().invert());
      var lat = Math.asin(Math.max(-1, Math.min(1, hp.y))) / RAD, lon = Math.atan2(hp.x, hp.z) / RAD, k3 = S.at(geo, lon, lat);
      return k3 ? { iso3: k3, i: S.i3(k3), lon: lon, lat: lat } : { lon: lon, lat: lat };
    };
    A.geo = function () { return geo; };
    A.dispose = function () {
      [pg, eg, dotsG].forEach(function (g) { g.dispose(); }); [pm, earth.material, dots.material].forEach(function (m) { m.dispose(); }); tex.dispose();
      if (lines) { lines.geometry.dispose(); lines.material.dispose(); }
    };
    A.count = function () { return n; };
    apply();
    if (mini && data.arcs) A.setArcs(miniArcs());
    return A;
  };
})();
