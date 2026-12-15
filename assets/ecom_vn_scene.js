/* E-commerce atlas, chapter "Tiki and Lazada": the three.js scene of the hero "Price drops" (EC.scenes.vn).
   No renderer or canvas here: the page (ecom_vn_hero.js) or the overview creates the renderer and calls the api.
   Rows in depth = the 33 search terms (the first at the front); Lazada on the left half-floor, Tiki on the right; price runs
   left to right on a log axis (US$). Each item is a dot at its original price that moves to its selling price (drop); the
   stalk height is the sold band (0 none, 1: 1-9, 2: 10-99, 3: 100-999, 4: 1,000+). Dots, ghosts, connectors and stalks are drawn by shaders; the CPU only moves uniforms.
   data = points.json {axis, n, cols:{plat, slot, ls, lo, sd, band, kind, org}, lanes?} or, in mini mode, mini.json
   {axis, lazada:{slot, ls, lo, sc, band}, tiki:{...}} with opts.platform. api: {scene, camera, resize(w, h, pr), tick(dt, t),
   setStep(k, now), setBright(b), pick(x, y), dispose()} plus home(), view(o, ms), fit(plat), project(x, y, z), rowAt(x, y),
   setFilter(plat, slot), setColour(mode), setHL(plat, slot), count(), item(i), wx(logp, plat), wz(slot). */
(function () {
  "use strict";
  var E = window.EC = window.EC || {};
  E.scenes = E.scenes || {};
  var DZ = 0.62, WH = 10, G = 1.4, NS = 33, HS = 0.2, FOV = 32;
  function hex(s) { return [parseInt(s.slice(1, 3), 16) / 255, parseInt(s.slice(3, 5), 16) / 255, parseInt(s.slice(5, 7), 16) / 255]; }
  // palette per colour mode (6 entries each): 0 platform, 1 discount band, 2 store type (Tiki), 3 origin (Tiki)
  var PAL = [
    ["#e0608f", "#b83232", "#6f7d88", "#6f7d88", "#6f7d88", "#6f7d88"],
    ["#f2e4b8", "#e8b45e", "#d9782f", "#b8281f", "#6f7d88", "#6f7d88"],
    ["#8f9ca6", "#4db6e8", "#f2c94c", "#46525d", "#46525d", "#46525d"],
    ["#f2c94c", "#e8604f", "#4db6e8", "#b98ae0", "#7ccf8a", "#46525d"]
  ];
  E.VN_PAL = PAL;
  var GLSL_COL = [
    "uniform vec3 uPal[24]; uniform float uMode, uFPlat, uFSlot, uHLP, uHLS, uBright, uSolid, uGhost;",
    "attribute float aPlat, aSlot, aDisc, aBand, aKind, aOrg;",
    "vec4 itemColour(float alpha0) {",
    "  float cat = uMode < 0.5 ? (aDisc > 0.5 ? aPlat : 2.0) : uMode < 1.5 ? aBand : uMode < 2.5 ? aKind : aOrg;",
    "  vec3 c = uPal[int(uMode + 0.5) * 6 + int(cat + 0.5)];",
    "  float pale = uGhost > 0.5 ? 0.55 : 0.6 * (1.0 - uSolid);",
    "  c = mix(c, vec3(1.0), pale);",
    "  float sl = (uFSlot < 0.0 || abs(aSlot - uFSlot) < 0.5) ? 1.0 : 0.1;",
    "  float hl = (uHLS < 0.0 || (abs(aSlot - uHLS) < 0.5 && abs(aPlat - uHLP) < 0.5)) ? 1.0 : 0.3;",
    "  return vec4(c, alpha0 * sl * hl * uBright);",
    "}",
    "bool hiddenItem() { return uFPlat >= 0.0 && abs(aPlat - uFPlat) > 0.5; }"
  ].join("\n");
  var VS_PTS = [
    "uniform float uDrop, uGrow, uK; attribute float aXo, aXs, aZ, aH; varying vec4 vCol;", GLSL_COL,
    "void main() {",
    "  float x = uGhost > 0.5 ? aXo : mix(aXo, aXs, uDrop);",
    "  vec4 mv = modelViewMatrix * vec4(x, 0.035 + aH * uGrow, aZ, 1.0);",
    "  gl_Position = projectionMatrix * mv; gl_PointSize = uK / -mv.z;",
    "  vCol = itemColour(uGhost > 0.5 ? 0.42 * smoothstep(0.0, 0.2, uDrop) : 0.95);",
    "  if (hiddenItem()) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }",
    "}"].join("\n");
  var FS_PTS = "varying vec4 vCol; void main() { float r = length(gl_PointCoord - 0.5); if (r > 0.5) discard; gl_FragColor = vec4(vCol.rgb, vCol.a * smoothstep(0.5, 0.32, r)); }";
  var VS_CON = [
    "uniform float uDrop; attribute float aXo, aXs, aZ, aH, aEnd; varying vec4 vCol;", GLSL_COL,
    "void main() {",
    "  float x = aEnd > 0.5 ? mix(aXo, aXs, uDrop) : aXo;",
    "  gl_Position = projectionMatrix * modelViewMatrix * vec4(x, 0.035 + aH * uGrowC, aZ, 1.0);",
    "  vCol = itemColour(0.34 * smoothstep(0.0, 0.15, uDrop));",
    "  if (hiddenItem()) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }",
    "}"].join("\n").replace("uniform float uDrop;", "uniform float uDrop, uGrowC;");
  var VS_STK = [
    "uniform float uDrop, uGrow; attribute float aXo, aXs, aZ, aH, aEnd; varying vec4 vCol;", GLSL_COL,
    "void main() {",
    "  float x = mix(aXo, aXs, uDrop);",
    "  gl_Position = projectionMatrix * modelViewMatrix * vec4(x, 0.035 + aEnd * aH * uGrow, aZ, 1.0);",
    "  vCol = itemColour(0.45 * smoothstep(0.0, 0.1, uGrow));",
    "  if (hiddenItem()) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }",
    "}"].join("\n");
  var FS_LINE = "varying vec4 vCol; void main() { gl_FragColor = vCol; }";
  function ease(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  function settle(t) { var c1 = 0.9, c3 = c1 + 1, u = t - 1; return 1 + c3 * u * u * u + c1 * u * u; }   // soft settle, about 3% overshoot
  function hash(i) { return ((Math.imul(i + 1, 2654435761) >>> 0) / 4294967296); }

  E.scenes.vn = function (THREE, data, opts) {
    opts = opts || {};
    var mini = !!opts.mini, pf = opts.platform === "tiki" ? 1 : 0;
    var ax = data.axis, LO = ax.lo, SP = ax.hi - ax.lo;
    // ---- items (columns)
    var P = { n: 0, plat: [], slot: [], ls: [], lo: [], sd: [], h: [], band: [], kind: [], org: [] }, c, i;
    if (mini) {
      c = data[opts.platform === "tiki" ? "tiki" : "lazada"];
      for (i = 0; i < c.n; i++) {
        P.plat.push(pf); P.slot.push(c.slot[i]); P.ls.push(c.ls[i]); P.lo.push(c.lo[i] == null ? c.ls[i] : c.lo[i]);
        P.sd.push(c.sc[i]); P.h.push(c.sc[i]); P.band.push(c.band[i]); P.kind.push(3); P.org.push(5);
      }
    } else {
      c = data.cols;
      for (i = 0; i < data.n; i++) {
        P.plat.push(c.plat[i]); P.slot.push(c.slot[i]); P.ls.push(c.ls[i]); P.lo.push(c.lo[i] == null ? c.ls[i] : c.lo[i]);
        P.sd.push(c.sd[i]); P.h.push(c.sd[i]); P.band.push(c.band[i]);
        P.kind.push(c.kind[i] == null ? 3 : c.kind[i]); P.org.push(c.org[i] == null ? 5 : c.org[i]);
      }
    }
    P.n = P.plat.length;
    function wx(lp, pl) { return (mini ? 0 : pl ? G / 2 : -(G / 2 + WH)) + (lp - LO) / SP * WH; }
    function wz(s) { return -s * DZ; }
    var disc = [];
    for (i = 0; i < P.n; i++) disc.push(P.lo[i] > P.ls[i] + 1e-9 ? 1 : 0);

    var scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(FOV, 1.6, 0.1, 200);
    scene.background = new THREE.Color(0x0b1620);
    var W = 600, H = 400, PR = 1;
    var U = {
      uPal: { value: [] }, uMode: { value: 0 }, uFPlat: { value: -1 }, uFSlot: { value: -1 }, uHLP: { value: -1 }, uHLS: { value: -1 },
      uBright: { value: 1 }, uSolid: { value: 0 }, uGhost: { value: 0 }, uDrop: { value: 0 }, uGrow: { value: 0 }, uK: { value: 8 }, uGrowC: { value: 0 }
    };
    PAL.forEach(function (row) { row.forEach(function (h) { var v = hex(h); U.uPal.value.push(new THREE.Vector3(v[0], v[1], v[2])); }); });
    var st = { drop: 0, solid: 0, grow: 0, line: 0, yaw: -0.16, pitch: 0.7, dist: 30, tx: 0, ty: 0.3, tz: -9, bright: 1 };

    // ---- geometry: per item attributes, shared by dots, ghosts, connectors, stalks
    function attrs(idx, per, withEnd) {
      var m = idx.length * per, g = new THREE.BufferGeometry(), a = {}, k, j, q;
      ["position", "aXo", "aXs", "aZ", "aH", "aPlat", "aSlot", "aDisc", "aBand", "aKind", "aOrg", "aEnd"].forEach(function (nm) { a[nm] = new Float32Array(nm === "position" ? m * 3 : m); });
      for (k = 0; k < idx.length; k++) {
        i = idx[k];
        var jit = (hash(i) - 0.5) * DZ * 0.78, xo = wx(P.lo[i], P.plat[i]), xs = wx(P.ls[i], P.plat[i]);
        for (j = 0; j < per; j++) {
          q = k * per + j;
          a.aXo[q] = xo; a.aXs[q] = xs; a.aZ[q] = wz(P.slot[i]) + jit; a.aH[q] = P.h[i] * HS; a.aPlat[q] = P.plat[i]; a.aSlot[q] = P.slot[i];
          a.aDisc[q] = disc[i]; a.aBand[q] = P.band[i]; a.aKind[q] = P.kind[i]; a.aOrg[q] = P.org[i]; a.aEnd[q] = per === 2 ? j : 1;
        }
      }
      for (var nm in a) g.setAttribute(nm, new THREE.BufferAttribute(a[nm], nm === "position" ? 3 : 1));
      if (!withEnd) g.deleteAttribute("aEnd");
      return g;
    }
    function mat(vs, fs, extra) {
      var u = {}, k; for (k in U) u[k] = U[k];
      return new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, transparent: true, depthWrite: false });
    }
    var all = [], dIdx = [], sIdx = [];
    for (i = 0; i < P.n; i++) { all.push(i); if (disc[i]) dIdx.push(i); if (!mini && P.h[i] > 0) sIdx.push(i); }
    var mDots = mat(VS_PTS, FS_PTS), mGhost = mat(VS_PTS, FS_PTS);
    mGhost.uniforms = Object.assign({}, U, { uGhost: { value: 1 } });
    var dots = new THREE.Points(attrs(all, 1, false), mDots), ghosts = new THREE.Points(attrs(dIdx, 1, false), mGhost);
    dots.frustumCulled = ghosts.frustumCulled = false;
    var mCon = mat(VS_CON, FS_LINE), cons = new THREE.LineSegments(attrs(dIdx, 2, true), mCon);
    cons.frustumCulled = false;
    var stalks = null;
    if (!mini) { stalks = new THREE.LineSegments(attrs(sIdx, 2, true), mat(VS_STK, FS_LINE)); stalks.frustumCulled = false; }
    scene.add(ghosts); scene.add(cons); if (stalks) scene.add(stalks); scene.add(dots);
    dots.renderOrder = 3; ghosts.renderOrder = 2; cons.renderOrder = 2;

    // ---- floors, row lines, decade lines
    var floorGroup = new THREE.Group(); scene.add(floorGroup);
    var halves = mini ? [pf] : [0, 1];
    halves.forEach(function (pl) {
      var x0 = wx(LO, pl), x1 = wx(LO + SP, pl), z0 = wz(0) + DZ * 0.6, z1 = wz(NS - 1) - DZ * 0.6;
      var m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z0 - z1), new THREE.MeshBasicMaterial({ color: pl ? 0x1a1a22 : 0x191b27 }));
      m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, -0.002, (z0 + z1) / 2); floorGroup.add(m);
      var v = [], k, lp;
      for (k = 0; k < NS; k++) { v.push(x0, 0, wz(k), x1, 0, wz(k)); }
      var g1 = new THREE.BufferGeometry(); g1.setAttribute("position", new THREE.Float32BufferAttribute(v, 3));
      floorGroup.add(new THREE.LineSegments(g1, new THREE.LineBasicMaterial({ color: 0x24384a, transparent: true, opacity: 0.55 })));
      v = [];
      for (lp = Math.ceil(LO); lp <= LO + SP; lp++) v.push(wx(lp, pl), 0, z0, wx(lp, pl), 0, z1);
      var g2 = new THREE.BufferGeometry(); g2.setAttribute("position", new THREE.Float32BufferAttribute(v, 3));
      floorGroup.add(new THREE.LineSegments(g2, new THREE.LineBasicMaterial({ color: 0x3a5368, transparent: true, opacity: 0.7 })));
      var e = new THREE.BufferGeometry(); e.setAttribute("position", new THREE.Float32BufferAttribute([x0, 0.004, z0, x1, 0.004, z0], 3));
      floorGroup.add(new THREE.Line(e, new THREE.LineBasicMaterial({ color: pl ? 0xb83232 : 0xe0608f })));
    });

    // ---- floor line: median price of the best-selling tenth per search term (ribbon, drawn slot by slot)
    var ribbons = [];
    if (!mini && data.lanes) {
      [0, 1].forEach(function (pl) {
        var rows = data.lanes[pl ? "tiki" : "lazada"], pos = [], idx = [], nv = 0, prev = null, w = 0.06;
        rows.forEach(function (r) {
          if (r.top_med == null) { prev = null; return; }
          var x = wx(Math.log10(r.top_med), pl), z = wz(r.slot);
          if (prev) { pos.push(prev[0] - w, 0.012, prev[1], prev[0] + w, 0.012, prev[1], x - w, 0.012, z, x + w, 0.012, z); idx.push(nv, nv + 1, nv + 2, nv + 1, nv + 3, nv + 2); nv += 4; }
          prev = [x, z];
        });
        var g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
        var mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xf4f1e8, transparent: true, opacity: 0.95, side: THREE.DoubleSide, depthWrite: false }));
        mesh.renderOrder = 1; mesh.frustumCulled = false; g.setDrawRange(0, 0); scene.add(mesh); ribbons.push({ g: g, n: idx.length });
      });
    }

    // ---- camera
    function place() {
      var cp = Math.cos(st.pitch);
      camera.position.set(st.tx + st.dist * Math.sin(st.yaw) * cp, st.ty + st.dist * Math.sin(st.pitch), st.tz + st.dist * Math.cos(st.yaw) * cp);
      camera.lookAt(st.tx, st.ty, st.tz); camera.updateMatrixWorld(true);
    }
    var vv = new THREE.Vector3();
    function project(x, y, z) { vv.set(x, y, z).project(camera); return [(vv.x * 0.5 + 0.5) * W, (-vv.y * 0.5 + 0.5) * H, vv.z]; }
    function corners(plat) {
      var xl = plat === 1 ? G / 2 : -(G / 2 + WH), xr = plat === 0 ? -G / 2 : G / 2 + WH, z0 = wz(0) + 1.1, z1 = wz(NS - 1) - 0.3, pad = mini ? 0 : plat === 1 ? 0.6 : (E.phone && E.phone() ? 1.2 : 3.4);
      if (mini) { xl = 0; xr = WH; pad = 0.3; }
      return [[xl - pad, 0, z0], [xr + 0.3, 0, z0], [xl - pad, 0, z1], [xr + 0.3, 0, z1], [xl, 1.0, z1]];
    }
    function fit(plat) {   // camera state that frames the floor (plat: undefined = both halves)
      var cs = corners(plat), cx = (cs[0][0] + cs[1][0]) / 2, saved = JSON.parse(JSON.stringify(st));
      st.tx = cx; st.ty = 0.2; st.tz = (cs[0][2] + cs[2][2]) / 2 - 0.9;
      var lo = 4, hi = 120, k, ok;
      for (k = 0; k < 16; k++) {
        st.dist = (lo + hi) / 2; place(); ok = true;
        cs.forEach(function (p) { var q = project(p[0], p[1], p[2]); if (q[0] < 6 || q[0] > W - 6 || q[1] < 14 || q[1] > H - 22) ok = false; });
        if (ok) hi = st.dist; else lo = st.dist;
      }
      var out = { yaw: st.yaw, pitch: st.pitch, dist: hi * 1.01, tx: st.tx, ty: st.ty, tz: st.tz };
      Object.assign(st, saved); place(); return out;
    }
    function home(plat) { return fit(plat); }

    // ---- tweens
    var tw = [];
    function to(props, ms, delay, fn) {
      for (var k in props) {
        (function (k) {
          tw = tw.filter(function (t) { return t.k !== k; });
          if (!ms && !delay) { st[k] = props[k]; return; }
          tw.push({ k: k, a: st[k], b: props[k], t: -(delay || 0) / 1000, d: Math.max(0.001, ms / 1000), f: fn || ease });
        })(k);
      }
    }
    var step = 0, dirty = true, loopT = 0;
    function sync() {
      U.uDrop.value = st.drop; U.uSolid.value = st.solid; U.uGrow.value = st.grow; U.uGrowC.value = st.grow; U.uBright.value = st.bright;
      [mDots, mGhost, mCon, stalks && stalks.material].forEach(function (m) {
        if (!m) return; var u = m.uniforms;
        u.uDrop = U.uDrop; u.uSolid = U.uSolid; u.uGrow = U.uGrow; u.uBright = U.uBright;
      });
      ribbons.forEach(function (r) { var segs = r.n / 6; r.g.setDrawRange(0, Math.round(st.line * segs) * 6); });
      place();
    }
    function tick(dt, t) {
      var need = dirty; dirty = false;
      if (mini) {   // small loop: hold at the original price, drop, hold, back
        var p = (t || 0) % 7;
        var v = p < 1 ? 0 : p < 2.4 ? settle((p - 1) / 1.4) : p < 5 ? 1 : p < 6.2 ? 1 - ease((p - 5) / 1.2) : 0;
        st.drop = v; st.solid = Math.min(1, Math.max(0, v)); sync(); return true;
      }
      if (tw.length) {
        need = true;
        tw.forEach(function (x) { x.t += dt; if (x.t <= 0) return; var u = Math.min(1, x.t / x.d); st[x.k] = x.a + (x.b - x.a) * x.f(u); if (u >= 1) { st[x.k] = x.b; x.done = true; } });
        tw = tw.filter(function (x) { return !x.done; });
      }
      if (need) sync();
      return need;
    }
    function setStep(k, now) {   // k = 0..4: original prices, the drop, depth, what sells, explore
      step = k; var ms = now ? 0 : 1;
      var cam = {};
      U.uMode.value = k >= 2 ? (U.uMode.value > 0.5 ? U.uMode.value : 1) : 0;
      if (k === 0) { to({ drop: 0, solid: 0, grow: 0, line: 0 }, 500 * ms); }
      if (k === 1) { to({ grow: 0, line: 0 }, 400 * ms); to({ solid: 1 }, 900 * ms); to({ drop: 1 }, 1300 * ms, 250 * ms, settle); }
      if (k === 2) { to({ drop: 1, solid: 1, grow: 0, line: 0 }, 500 * ms); }
      if (k === 3) { to({ drop: 1, solid: 1 }, 300 * ms); to({ grow: 1 }, 1200 * ms, 150 * ms); to({ line: 1 }, 1600 * ms, 900 * ms); }
      if (k === 4) { to({ drop: 1, solid: 1, grow: 1, line: 1 }, 400 * ms); }
      dirty = true; sync();
    }
    function view(o, ms) { to(o, ms || 0, 0); dirty = true; if (!ms) sync(); }
    function setColour(mode) { U.uMode.value = mode; dirty = true; sync(); }
    function setFilter(pl, slot) { U.uFPlat.value = pl == null ? -1 : pl; U.uFSlot.value = slot == null ? -1 : slot; dirty = true; sync(); }
    function setHL(pl, slot) { U.uHLP.value = pl == null ? -1 : pl; U.uHLS.value = slot == null ? -1 : slot; dirty = true; sync(); }
    function visible(k) { return (U.uFPlat.value < 0 || U.uFPlat.value === P.plat[k]) && (U.uFSlot.value < 0 || U.uFSlot.value === P.slot[k]); }
    function pick(px, py) {
      var best = -1, bd = 1e9, rad = Math.max(8, U.uK.value / 2 + 4), k, x, q, d, e = st.drop, seen = [];
      for (k = 0; k < P.n; k++) {
        if (!visible(k)) continue;
        x = wx(P.lo[k] + (P.ls[k] - P.lo[k]) * e, P.plat[k]);
        q = project(x, 0.035 + P.h[k] * HS * st.grow, wz(P.slot[k]));
        if (q[2] > 1) continue;
        d = Math.hypot(q[0] - px, q[1] - py);
        if (d < rad && d < bd) { bd = d; best = k; }
      }
      return best < 0 ? null : item(best);
    }
    function item(k) { return { i: k, plat: P.plat[k], slot: P.slot[k], ls: P.ls[k], lo: P.lo[k], sd: P.sd[k], band: P.band[k], kind: P.kind[k], org: P.org[k], disc: !!disc[k] }; }
    var ray = new THREE.Raycaster(), v2 = new THREE.Vector2();
    function rowAt(px, py) {
      v2.set(px / W * 2 - 1, -(py / H) * 2 + 1); ray.setFromCamera(v2, camera);
      var o = ray.ray.origin, d = ray.ray.direction; if (d.y >= -1e-6) return null;
      var t = -o.y / d.y, x = o.x + d.x * t, z = o.z + d.z * t, s = Math.round(-z / DZ);
      if (s < 0 || s >= NS) return null;
      var pl = x < 0 ? 0 : 1, a = wx(LO, pl), b = wx(LO + SP, pl);
      return { slot: s, plat: x >= a - 0.2 && x <= b + 0.2 ? pl : null, x: x };
    }
    function resize(w, h, pr) {
      W = Math.max(60, w); H = Math.max(60, h); PR = pr || 1; camera.aspect = W / H; camera.updateProjectionMatrix();
      var sz = mini ? 0.2 : (W < 600 ? 0.17 : 0.15);
      U.uK.value = sz * (H * PR) / (2 * Math.tan(FOV * Math.PI / 360));
      if (mini) { st.yaw = 0; st.pitch = 0.85; }
      var f = fit(mini ? undefined : (U.uFPlat.value >= 0 ? U.uFPlat.value : undefined));
      Object.assign(st, f);
      dirty = true; sync();
    }
    function dispose() {
      scene.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    }
    var api = {
      scene: scene, camera: camera, resize: resize, tick: tick, setStep: setStep, setBright: function (b) { st.bright = Math.max(0, Math.min(1, b)); dirty = true; sync(); },
      pick: pick, dispose: dispose, home: home, fit: fit, view: view, project: project, rowAt: rowAt, setFilter: setFilter, setColour: setColour,
      setHL: setHL, item: item, wx: wx, wz: wz, state: st, P: P, n: P.n, visible: visible, dirty: function () { dirty = true; },
      get step() { return step; }, get mode() { return U.uMode.value; }, get filter() { return [U.uFPlat.value, U.uFSlot.value]; },
      rows: NS, DZ: DZ, WH: WH, G: G, axis: ax
    };
    if (mini) { st.drop = 0; sync(); }
    return api;
  };
})();
