/* Stock atlas hero "Market city", the three.js city (SA.H.cityImpl). three.js 0.170 (ES module from jsDelivr, unpkg
   as fallback; loaded by H.loadThree in the core). Look (Thinh, 2026-12-15, after a picture of a glass city on a dark
   street map; islands, sea and moving scenery were dropped because they hid the information): a quiet ground with thin
   street lines, one tinted block per sector, one glass building with bright edges per stock (footprint = market value,
   height = the data of the view, colour = sector or estimate), low grey blocks in between as scenery. A value below the
   market is a pit: the ground is cut open by a stencil and the walls of the pit glow. Everything is unlit and nothing
   moves by itself; a frame is drawn only when something changes. Tier lite: no antialiasing, pixel ratio <= 1.25,
   fewer grey blocks. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  var BASE = 0.8;   // every stock stands on the same low base, so a value near zero stays visible among the grey blocks
  function hash(x, y) { var n = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; }
  function noise(x, y) { var i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); var a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  H.cityImpl = function (slot, T, tier) {
    var items = H.items, n = items.length, full = tier === "full", killers = [], hw = H.CW / 2, hd = H.CD / 2, k;
    var renderer = new T.WebGLRenderer({ antialias: full || !H.phone(), alpha: false, stencil: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, full ? 2 : 1.25));
    var cv = renderer.domElement; cv.className = "sa-cv"; cv.setAttribute("aria-hidden", "true"); slot.appendChild(cv);
    var scene = new T.Scene(), cam = new T.PerspectiveCamera(H.FOV, 1.6, 2, 2400); scene.background = new T.Color(); scene.fog = new T.Fog(0, 200, 900);
    function keep(o) { killers.push(o); return o; }
    function inst(geo, mat, cnt, ro) { var m = new T.InstancedMesh(geo, mat, Math.max(1, cnt)); m.count = cnt; m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.frustumCulled = false; m.renderOrder = ro; m.setColorAt(0, new T.Color(1, 1, 1)); scene.add(m); return keep(m); }
    function stencil(m, fn, mark) { m.stencilWrite = true; m.stencilRef = 1; m.stencilFunc = fn; m.stencilZPass = mark ? T.ReplaceStencilOp : T.KeepStencilOp; return m; }

    // ---------------------------------------------------------------- ground: blocks of the sectors on one texture, street lines around
    var PX = full ? 12 : 8, GW = H.CW + 40, GD = H.CD + 40, gc = document.createElement("canvas"); gc.width = GW * PX; gc.height = GD * PX;
    var gtx = keep(new T.CanvasTexture(gc)); gtx.colorSpace = T.SRGBColorSpace; gtx.anisotropy = full ? 8 : 4;
    function path(g, p) { g.beginPath(); p.forEach(function (q, i) { g[i ? "lineTo" : "moveTo"]((q[0] + GW / 2) * PX, (q[1] + GD / 2) * PX); }); g.closePath(); }
    function paintGround() {
      var g = gc.getContext("2d"), th = H.T, nt = th.NIGHT; g.globalAlpha = 1; g.fillStyle = th.BG; g.fillRect(0, 0, gc.width, gc.height);
      H.secs.forEach(function (s) {
        var c = H.secColor(s.code); path(g, s.poly); g.globalAlpha = nt ? 0.12 : 0.15; g.fillStyle = c; g.fill(); g.save(); g.clip();
        g.globalAlpha = nt ? 0.12 : 0.16; g.strokeStyle = nt ? "#c9d2e6" : "#6f7480"; g.lineWidth = Math.max(1, PX * 0.07); g.beginPath();
        streets[s.code].forEach(function (l) { for (var q = 0; q <= 16; q++) { var b = H.bend(l[0] + (l[2] - l[0]) * q / 16, l[1] + (l[3] - l[1]) * q / 16); g[q ? "lineTo" : "moveTo"]((b[0] + GW / 2) * PX, (b[1] + GD / 2) * PX); } }); g.stroke(); g.restore();
        path(g, s.poly); g.globalAlpha = nt ? 0.42 : 0.5; g.strokeStyle = c; g.lineWidth = PX * 0.14; g.stroke();
      });
      g.globalAlpha = 1; gtx.needsUpdate = true;
    }
    var bgMat = stencil(keep(new T.MeshBasicMaterial({ color: 0xffffff })), T.NotEqualStencilFunc), gMat = stencil(keep(new T.MeshBasicMaterial({ map: gtx, fog: false })), T.NotEqualStencilFunc);
    var far = new T.Mesh(keep(new T.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2)), bgMat); far.position.y = -0.06; far.renderOrder = 1; scene.add(far);
    var ground = new T.Mesh(keep(new T.PlaneGeometry(GW, GD).rotateX(-Math.PI / 2)), gMat); ground.renderOrder = 2; scene.add(ground);
    // the street map around the city: a bent grid that fades out with distance
    var lp = [], la = [], stp = 3;
    function dOut(x, z) { return Math.hypot(Math.max(Math.abs(x) - hw, 0), Math.max(Math.abs(z) - hd, 0)); }
    function bend(x, z) { var p = H.bend(x, z), f = clamp(dOut(x, z) / 90, 0, 1); p[0] += f * 44 * (noise(x * 0.013 + 5, z * 0.013) - 0.5); p[1] += f * 44 * (noise(x * 0.013, z * 0.013 + 9) - 0.5); return p; }
    function riverZ(x) { return hd + 25 + 11 * Math.sin(x * 0.021 + 0.4) + 0.00045 * x * x; }
    function fade(x, z) { var d = dOut(x, z); if (d < 6 && H.secs.some(function (q) { return Math.abs(x - q.ux) < q.pw / 2 + 0.8 && Math.abs(z - q.uz) < q.ph / 2 + 0.8; })) return 0; return clamp(1 - d / 175, 0, 1); }
    [0, 1].forEach(function (dir) {
      for (var a = -336; a <= 336; a += 6) for (var b = -336; b < 336; b += stp) {
        var main = a % 24 === 0, x = dir ? a : b, z = dir ? b : a, x2 = dir ? x : x + stp, z2 = dir ? z + stp : z; if (!main && noise(x * 0.032 + 20, z * 0.032 + dir * 3) < 0.44) continue;
        if ((Math.abs(z - riverZ(x)) < 6.5 || Math.abs(z2 - riverZ(x2)) < 6.5) && !(main && dir && a % 72 === 0)) continue;   // the river, with a few bridges
        var fp = fade(x, z), fq = fade(x2, z2); if (!fp || !fq) continue; var p = bend(x, z), q = bend(x2, z2);
        lp.push(p[0], 0, p[1], q[0], 0, q[1]); la.push(fp * (main ? 1 : 0.5), fq * (main ? 1 : 0.5));
      }
    });
    var rp = [], ri = []; for (k = 0; k <= 130; k++) { var rx = -325 + k * 5, wd = 5.2 + 1.6 * Math.sin(rx * 0.05), ra = bend(rx, riverZ(rx) - wd), rb = bend(rx, riverZ(rx) + wd); rp.push(ra[0], -0.03, ra[1], rb[0], -0.03, rb[1]); if (k < 130) ri.push(2 * k, 2 * k + 1, 2 * k + 2, 2 * k + 1, 2 * k + 3, 2 * k + 2); }
    var rvG = keep(new T.BufferGeometry()); rvG.setAttribute("position", new T.Float32BufferAttribute(rp, 3)); rvG.setIndex(ri); var rvM = stencil(keep(new T.MeshBasicMaterial({ side: T.DoubleSide })), T.NotEqualStencilFunc), rv = new T.Mesh(rvG, rvM); rv.renderOrder = 2; scene.add(rv);
    var lg = keep(new T.BufferGeometry()); lg.setAttribute("position", new T.Float32BufferAttribute(lp, 3)); lg.setAttribute("aA", new T.Float32BufferAttribute(la, 1));
    var lm = keep(new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uC: { value: new T.Color() }, uA: { value: 0.3 } },
      vertexShader: "attribute float aA; varying float vA; void main(){ vA = aA; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: "uniform vec3 uC; uniform float uA; varying float vA; void main(){ gl_FragColor = vec4(uC, vA * uA);\n#include <colorspace_fragment>\n}" }));
    var lines = new T.LineSegments(lg, lm); lines.renderOrder = 3; scene.add(lines);

    // ---------------------------------------------------------------- streets inside a block and the low grey blocks between the stocks
    var streets = {}, low = [], cell = full ? 1.75 : 2.2;
    H.secs.forEach(function (s, si) {
      var x0 = s.ux - s.pw / 2, z0 = s.uz - s.ph / 2, L = streets[s.code] = [], x, z, nx = Math.max(1, Math.round(s.pw / (cell * 4))), nz = Math.max(1, Math.round(s.ph / (cell * 3)));
      for (x = 1; x < nx; x++) L.push([x0 + s.pw * x / nx, z0, x0 + s.pw * x / nx, z0 + s.ph]); for (z = 1; z < nz; z++) L.push([x0, z0 + s.ph * z / nz, x0 + s.pw, z0 + s.ph * z / nz]);
      for (z = 0; z < nz * 3; z++) for (x = 0; x < nx * 4; x++) {
        var cw = s.pw / nx, ch = s.ph / nz, px = x0 + cw * Math.floor(x / 4) + 0.35 + (cw - 0.7) * (x % 4 + 0.5) / 4, pz = z0 + ch * Math.floor(z / 3) + 0.35 + (ch - 0.7) * (z % 3 + 0.5) / 3, r = hash(x + si * 100, z), r2 = hash(z + 50, x + si * 37);
        if (r < 0.16) continue; var w = (cw - 0.7) / 4 * (0.6 + 0.3 * r2), d = (ch - 0.7) / 3 * (0.6 + 0.3 * hash(x, z + si));
        if (s.list.some(function (it) { return Math.abs(px - it.x0) < (it.w + w) / 2 + 0.4 && Math.abs(pz - it.z0) < (it.d + d) / 2 + 0.4; })) continue;
        low.push([px, pz, w, d, 0.12 + 0.62 * r2 * r2 * r + 0.1 * r]);
      }
    });
    // the same blocks, scattered evenly over the land around the districts, thinner with distance
    for (var sx = -hw - 110; sx < hw + 110; sx += 3) for (var sz = -hd - 90; sz < hd + 70; sz += 3) {
      var x1 = sx + 2.6 * (hash(sx, sz * 3) - 0.5), z1 = sz + 2.6 * (hash(sz, sx * 5) - 0.5), ds = dOut(x1, z1), h1 = hash(sx * 10, sz * 10); if (ds < 1 || h1 > 0.5 * (1 - ds / 115) || Math.abs(z1 - riverZ(x1)) < 8) continue;
      low.push([x1, z1, 0.8 + 1.1 * hash(sx, 7 * sz), 0.8 + 1.1 * hash(sz, 11 * sx), 0.12 + 0.9 * h1 * hash(sx * 10, 3)]);
    }

    // ---------------------------------------------------------------- one shader for buildings, pits and grey blocks
    var U = { uN: { value: 1 }, uBG: { value: new T.Color() } };
    function glass(kind) {   // kind 0 building, 1 pit, 2 grey block
      return keep(new T.ShaderMaterial({ side: kind === 1 ? T.BackSide : T.FrontSide, uniforms: U, defines: { KIND: kind },
        vertexShader: ["varying vec3 vP; varying vec3 vS; varying vec3 vNl; varying vec3 vCol;", "void main(){ vS = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vP = position * vS; vNl = normal; vCol = instanceColor; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }"].join("\n"),
        fragmentShader: ["uniform float uN; uniform vec3 uBG; varying vec3 vP; varying vec3 vS; varying vec3 vNl; varying vec3 vCol;",
          "void main(){",
          " vec3 an = abs(vNl); bool top = an.y > 0.5; vec2 p = top ? vP.xz : vec2(an.x > 0.5 ? vP.z : vP.x, vP.y), s = top ? vS.xz : vec2(an.x > 0.5 ? vS.z : vS.x, vS.y);",
          " vec2 e = top ? s * 0.5 - abs(p) : vec2(s.x * 0.5 - abs(p.x), min(p.y, s.y - p.y)); vec2 fw = max(fwidth(p), vec2(1e-4)); float m = min(e.x, e.y), px = max(fw.x, fw.y);",
          " float sh = top ? 1.0 : an.x > 0.5 ? 0.72 : 0.9, u = clamp(p.y / max(s.y, 0.01), 0.0, 1.0); vec3 c = max(mix(vec3(dot(vCol, vec3(0.3, 0.59, 0.11))), vCol, 1.0 + 0.45 * uN), vec3(0.0)), hot = mix(c, vec3(1.0), 0.5), col;",
          "#if KIND == 2",
          " col = c * (top ? 1.0 : sh * 0.72) + (1.0 - smoothstep(0.0, px * 1.3, m)) * c * 0.25;",
          "#else",
          " float lw = min(0.035 + 0.011 * min(s.x, 5.0), s.x * 0.1), ln = 1.0 - smoothstep(lw, lw + px * 1.3, m), gl = exp(-m / (0.07 * min(s.x, 5.0) + 0.05));",
          " float fy = p.y / 0.62, f2 = fw.y / 0.62, fl = top ? 0.0 : (1.0 - smoothstep(0.1, 0.1 + f2 * 1.5, abs(fract(fy) - 0.5))) * (1.0 - smoothstep(0.25, 0.7, f2));",
          "#if KIND == 1",
          " col = mix(uBG * 0.45, c, 0.10 + 0.5 * u * u) * (top ? 0.5 : sh); col = mix(col, hot, ln * 0.85); if (!top) col = mix(col, hot, 1.0 - smoothstep(0.10, 0.10 + px, s.y - p.y));",
          "#else",
          " vec3 dk = mix(uBG, c, top ? 0.4 : 0.1 + 0.42 * u * u) * sh, lt = mix(c, vec3(1.0), top ? 0.42 : 0.24 - 0.14 * (1.0 - u)) * (0.55 + 0.45 * sh);",
          " col = mix(lt, dk, uN); col += uN * c * (0.5 * gl + 0.3 * fl * (0.35 + 0.65 * u)); col = mix(col, col * 0.86, (1.0 - uN) * fl); col = mix(col, mix(c * 0.55, hot * 1.12, uN), ln);",
          "#endif", "#endif",
          " gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);", "#include <colorspace_fragment>", "}"].join("\n") }));
    }
    var box = keep(new T.BoxGeometry(1, 1, 1).translate(0, 0.5, 0)), flat1 = keep(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2));
    var om = keep(new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); stencil(om, T.AlwaysStencilFunc, true);
    var openM = inst(flat1, om, n, 0), pitM = inst(box, stencil(glass(1), T.EqualStencilFunc), n, 4), bodyM = inst(box, glass(0), n, 5), wideM = inst(box, bodyM.material, n, 5), lowM = inst(box, glass(2), low.length, 5);
    // light of a building on the ground around it (dark), a soft shadow (light)
    var hc = document.createElement("canvas"); hc.width = hc.height = 64; var hg = hc.getContext("2d"), gr = hg.createRadialGradient(32, 32, 8, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.5, "rgba(255,255,255,.35)"); gr.addColorStop(1, "rgba(255,255,255,0)"); hg.fillStyle = gr; hg.fillRect(0, 0, 64, 64);
    var haloMat = stencil(keep(new T.MeshBasicMaterial({ map: keep(new T.CanvasTexture(hc)), transparent: true, depthWrite: false, fog: false })), T.NotEqualStencilFunc), haloM = inst(flat1, haloMat, n, 3);

    // ---------------------------------------------------------------- beams for pinned stocks, rings of the replay
    var beamMat = keep(new T.MeshBasicMaterial({ transparent: true, opacity: 0.4, depthWrite: false, side: T.DoubleSide })), beams = inst(keep(new T.CylinderGeometry(1, 1, 1, 20, 1, true).translate(0, 0.5, 0)), beamMat, 4, 7);
    var brings = inst(keep(new T.RingGeometry(0.8, 1, 40).rotateX(-Math.PI / 2)), keep(new T.MeshBasicMaterial({ transparent: true, opacity: 0.9, depthWrite: false, side: T.DoubleSide })), 4, 7);
    var rings = inst(keep(new T.RingGeometry(0.78, 1, 36).rotateX(-Math.PI / 2)), keep(new T.MeshBasicMaterial({ side: T.DoubleSide, transparent: true, opacity: 0.95, depthTest: false })), n, 8);

    var M = new T.Matrix4(), P = new T.Vector3(), Q = new T.Quaternion(), Q0 = new T.Quaternion(), YA = new T.Vector3(0, 1, 0), Sc = new T.Vector3(), C = new T.Color(), HID = 1e-5;
    var ray = new T.Raycaster(), v2 = new T.Vector2(), lost = false, lastHv = -1, lastK2 = -1, cols = [];
    function set(m, j, x, y, z, sx, sy, sz, ry) { P.set(x, y, z); Sc.set(sx, sy, sz); M.compose(P, ry ? Q.setFromAxisAngle(YA, ry) : Q0, Sc); m.setMatrixAt(j, M); }
    function up(m) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
    low.forEach(function (b, j) { var p = bend(b[0], b[1]), q = bend(b[0] + 1, b[1]); set(lowM, j, p[0], 0, p[1], b[2], b[4], b[3], -Math.atan2(q[1] - p[1], q[0] - p[0]) || 1e-6); });
    var impl = { el: cv, tier: tier, onLost: null, anim: false, tops: new Float32Array(n) };
    cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); lost = true; if (impl.onLost) impl.onLost(true); });
    cv.addEventListener("webglcontextrestored", function () { lost = false; lastHv = -1; if (impl.onLost) impl.onLost(false); });
    impl.resize = function (w, h) { renderer.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); };

    function place(st) {
      for (var i = 0; i < n; i++) {
        var it = items[i], h = st.eff[i], hi = h >= 0, d = Math.max(-h, 0.25); impl.tops[i] = hi ? BASE + h : 0;
        if (hi) { var v = it.w > 1.5 && h > 2.2 ? 1 + Math.floor(hash(i, 77) * 3) : 0, f = [1, 1, 0.8, 0.72][v], tp = BASE + h; set(bodyM, i, it.x, 0, it.z, it.w * f, tp, it.d * f, it.ry);
          if (v > 1) set(wideM, i, it.x, 0, it.z, it.w, tp * (v === 2 ? 0.2 : 0.7), it.d, it.ry); else set(wideM, i, it.x, 0, it.z, HID, HID, HID); set(pitM, i, it.x, 0, it.z, HID, HID, HID); set(openM, i, it.x, 0, it.z, HID, 1, HID); }
        else { set(bodyM, i, it.x, 0, it.z, HID, HID, HID); set(wideM, i, it.x, 0, it.z, HID, HID, HID); set(pitM, i, it.x, -d, it.z, it.w, d, it.d, it.ry); set(openM, i, it.x, 0.01, it.z, it.w, 1, it.d, it.ry); }
        var g = it.w + 1.2 + Math.min(it.w, 3) * 0.9; set(haloM, i, it.x, 0.03, it.z, g, 1, g);
      }
      [bodyM, wideM, pitM, openM, haloM].forEach(function (m) { m.instanceMatrix.needsUpdate = true; m.boundingSphere = null; });
    }
    function paint() {
      var nt = H.T.NIGHT, i; for (i = 0; i < n; i++) { C.set(cols[i] || S.C.none); bodyM.setColorAt(i, C); wideM.setColorAt(i, C); pitM.setColorAt(i, C); haloM.setColorAt(i, nt ? C : C.set("#3c4048")); }
      [bodyM, wideM, pitM, haloM].forEach(up);
    }
    impl.setCols = function (c) { cols = c; paint(); };
    function lights() {
      var th = H.T, nt = th.NIGHT; U.uN.value = nt; U.uBG.value.set(th.BG); scene.background.set(th.BG); scene.fog.color.set(th.BG); bgMat.color.set(th.BG); rvM.color.set(nt ? "#1a2434" : "#cfdfe6"); lm.uniforms.uC.value.set(nt ? "#8e9bc0" : "#8b8f98"); lm.uniforms.uA.value = nt ? 0.3 : 0.45;
      haloMat.blending = nt ? T.AdditiveBlending : T.NormalBlending; haloMat.opacity = nt ? 0.5 : 0.3; haloMat.needsUpdate = true;
      low.forEach(function (b, j) { lowM.setColorAt(j, C.set(H.mix(nt ? "#2b2e39" : "#d6d4cd", nt ? "#4b5060" : "#ebe9e3", hash(j, 5)))); }); up(lowM); paintGround();
    }
    impl.setTheme = function () { lights(); paint(); };
    lights();

    impl.render = function (st) {
      if (lost) return;
      if (st.hv !== lastHv || st.k2 !== lastK2) { lastHv = st.hv; lastK2 = st.k2; place(st); }
      var i, q = 0, pins = (S.st.s || []).map(function (s) { return H.idx[s]; }).filter(function (x) { return x != null; });
      pins.forEach(function (j, b) {
        var it = items[j], r = 0.14 + 0.04 * Math.min(it.w, 6), rr2 = Math.max(it.w, it.d) * 0.72 + 0.5; C.set(S.pinCol(it.s) || "#2a6fc0");
        set(beams, b, it.x, st.eff[j] >= 0 ? impl.tops[j] : st.eff[j], it.z, r, 40, r); beams.setColorAt(b, C); set(brings, b, it.x, 0.5, it.z, rr2, 1, rr2); brings.setColorAt(b, C);
      });
      beams.count = brings.count = pins.length; up(beams); up(brings);
      if (st.ring) for (i = 0; i < n; i++) {
        var v = st.ring[i]; if (v == null || isNaN(v)) continue; var rad = Math.max(items[i].w, items[i].d) / 2 + 0.5 + Math.min(Math.abs(v), 30) / 30 * 2.8;
        set(rings, q, items[i].x, impl.tops[i] + 0.25, items[i].z, rad, 1, rad); rings.setColorAt(q, C.set(v >= 0 ? H.T.RING[0] : H.T.RING[1])); q++;
      }
      rings.count = q; up(rings);
      var c = st.cam, p = c.pitch * Math.PI / 180;
      cam.position.set(c.tx + c.dist * Math.sin(c.yaw) * Math.cos(p), c.dist * Math.sin(p), c.tz + c.dist * Math.cos(c.yaw) * Math.cos(p)); cam.lookAt(c.tx, 0, c.tz); cam.updateMatrixWorld();
      scene.fog.near = c.dist * 1.4; scene.fog.far = c.dist * 4; renderer.render(scene, cam);
    };
    function aim(px, py, st) { v2.set(px / st.w * 2 - 1, -(py / st.h) * 2 + 1); ray.setFromCamera(v2, cam); }
    impl.pick = function (px, py, st) { aim(px, py, st); var hit = ray.intersectObjects([bodyM, wideM, openM], false); return hit.length && hit[0].instanceId != null ? hit[0].instanceId : -1; };
    impl.pickSec = function (px, py, st) {
      aim(px, py, st); var d = ray.ray.direction, o = ray.ray.origin; if (d.y >= 0) return null; var t = -o.y / d.y, x = o.x + d.x * t, z = o.z + d.z * t;
      for (var i = 0; i < H.secs.length; i++) { var s = H.secs[i]; if (H.inPoly(s.poly, x, z)) return s.code; } return null;
    };
    impl.dispose = function () { killers.forEach(function (o) { try { o.dispose(); } catch (e) { /* ignore */ } }); try { renderer.forceContextLoss(); } catch (e) { /* ignore */ } renderer.dispose(); if (cv.parentNode) cv.parentNode.removeChild(cv); };
    return impl;
  };
})();
