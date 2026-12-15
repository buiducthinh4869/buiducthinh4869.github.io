/* E-commerce atlas v2.1, overview hero, the shared floor (EC.ovFloor), both themes (api.setTheme). Price runs left to right on a log
   axis (US$), platforms are rows in depth in design order (Shopify at the back, Tiki at the front). Points of one search
   term start on an upright plane where the five windows stood (fold), fall flat onto their row, then rise to fill the
   row's price curve (height = stable random x density, biased to the top). Then p10-p90 bars and median dots.
   No renderer here: ecom_ov_hero.js owns the single WebGL context and calls render(renderer). */
(function () {
  "use strict";
  var E = window.EC = window.EC || {};
  var X0 = -0.5, X1 = 4.2, SX = 2.25, ROWZ = 1.55, HMAX = 1.9;   // log10 US$ range shown; world units
  E.ovX = function (lp) { return (Math.max(X0, Math.min(X1, lp)) - (X0 + X1) / 2) * SX; };
  E.ovRowZ = function (i) { return (i - 2) * ROWZ; };                  // 0 Shopify (back) .. 4 Tiki (front)
  E.OV_TICKS = [0, 1, 2, 3];                                           // US$1, 10, 100, 1,000
  // v2.1: one set of colours per theme (platform colours come from EC.pcol(k, theme))
  var PAL = {
    dark: { floor: 0x13222e, tick: 0x3d5162, row: 0x2c3c49, dot: 0xf4f1e8, fill: 0.2, ramp: ["#4a3320", "#7a4a24", "#a8622b", "#cf7a37", "#e99a55", "#f7c488"] },
    light: { floor: 0xece8dc, tick: 0xcbc5b6, row: 0xd9d3c4, dot: 0x23272b, fill: 0.3, ramp: ["#f6e3c4", "#efc58f", "#e3a25e", "#cf7a37", "#ad5420", "#7f3612"] }
  };

  var VS = [
    "attribute float aRand; attribute float aRand2; attribute vec3 aA; attribute vec3 aB; attribute vec3 aCol;",
    "uniform float uFold; uniform float uRise; uniform float uSize; uniform float uPx; uniform float uAlpha; uniform float uDim;",
    "uniform float uRow; varying vec3 vCol; varying float vA;",
    "void main() {",
    "  float d = clamp(uFold * 1.35 - aRand2 * 0.35, 0.0, 1.0); d = d * d * (3.0 - 2.0 * d);",
    "  vec3 flat0 = vec3(aB.x, 0.0, aB.z);",
    "  vec3 p = mix(aA, flat0, d);",
    "  float r = clamp(uRise * 1.25 - aRand * 0.25, 0.0, 1.0); r = 1.0 - (1.0 - r) * (1.0 - r);",
    "  p.y += aB.y * r;",
    "  vec4 mv = modelViewMatrix * vec4(p, 1.0);",
    "  gl_Position = projectionMatrix * mv;",
    "  gl_PointSize = uSize * uPx * (14.0 / -mv.z);",
    "  vCol = aCol; vA = uAlpha * ((uRow < 0.0 || abs(position.x - uRow) < 0.5) ? 1.0 : uDim);",
    "}"].join("\n");
  var FS = [
    "varying vec3 vCol; varying float vA;",
    "void main() { vec2 c = gl_PointCoord - 0.5; float r = dot(c, c); if (r > 0.25) discard;",
    "  gl_FragColor = vec4(vCol, vA * smoothstep(0.25, 0.16, r)); }"].join("\n");

  E.ovFloor = function (THREE, opts) {
    opts = opts || {};
    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
    var target = new THREE.Vector3(0, 0.55, 0.2);
    var HOME = { yaw: 0, pitch: 0.52, dist: 17.5 }, FRONT = { yaw: 0, pitch: 0.12, dist: 19 };
    var cam = { yaw: HOME.yaw, pitch: HOME.pitch, dist: HOME.dist }, th = opts.theme === "light" ? "light" : "dark", pal = PAL[th];
    var grid = null, cells = {}, slotN = 0;
    var api = { scene: scene, camera: camera, rows: [], mode: "spread", hl: -1 };

    // floor and tick lines
    var fw = (X1 - X0) * SX + 1.2, fd = 5 * ROWZ + 0.6;
    var floor = new THREE.Mesh(new THREE.PlaneGeometry(fw, fd), new THREE.MeshBasicMaterial({ color: pal.floor, transparent: true, opacity: 0 }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -0.005; scene.add(floor);
    var tickMat = new THREE.LineBasicMaterial({ color: pal.tick, transparent: true, opacity: 0 });
    E.OV_TICKS.forEach(function (t) {
      var g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(E.ovX(t), 0, -fd / 2), new THREE.Vector3(E.ovX(t), 0, fd / 2)]);
      scene.add(new THREE.Line(g, tickMat));
    });
    var rowMat = new THREE.LineBasicMaterial({ color: pal.row, transparent: true, opacity: 0 });
    for (var i = 0; i < 5; i++) {
      var g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(E.ovX(X0), 0, E.ovRowZ(i)), new THREE.Vector3(E.ovX(X1), 0, E.ovRowZ(i))]);
      scene.add(new THREE.Line(g, rowMat));
    }

    // points
    var pmat = new THREE.ShaderMaterial({
      vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false,
      uniforms: { uFold: { value: 0 }, uRise: { value: 0 }, uSize: { value: 1 }, uPx: { value: 1 }, uAlpha: { value: 0.85 }, uDim: { value: 0.25 }, uRow: { value: -1 } }
    });
    var pgeo = new THREE.BufferGeometry(), points = new THREE.Points(pgeo, pmat);
    points.frustumCulled = false; scene.add(points);

    // per-row curve outline + fill, bar, median dot
    var rowObjs = [];
    for (var r = 0; r < 5; r++) {
      var o = {};
      o.line = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x777777, transparent: true, opacity: 0 }));
      o.fill = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0x777777, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
      o.bar = new THREE.Mesh(new THREE.BoxGeometry(1, 0.03, 0.2), new THREE.MeshBasicMaterial({ color: 0x777777, transparent: true, opacity: 0 }));
      o.dot = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.05, 24), new THREE.MeshBasicMaterial({ color: pal.dot, transparent: true, opacity: 0 }));
      o.fill.renderOrder = 1; o.line.renderOrder = 2;
      [o.fill, o.line, o.bar, o.dot].forEach(function (m) { scene.add(m); });
      rowObjs.push(o);
    }

    function col(hex) { return new THREE.Color(hex); }
    function dAt(dens, lp) {   // density at log price (linear interpolation on the grid)
      var t = (lp - grid.lo) / grid.step, i = Math.floor(t);
      if (i < 0 || i >= dens.length - 1) return 0;
      return dens[i] + (dens[i + 1] - dens[i]) * (t - i);
    }
    function windowA(pi, ra, rb) {  // upright plane where window pi stood (seen from the FRONT camera)
      var w = 1.95, x = (pi - 2) * 2.35 + (ra - 0.5) * w;
      return [x, 0.35 + rb * 3.0, -3.6];
    }

    // set the term (slot): cells = {platformKey: cell}, pts = {platformKey: [logp...], rand: [...]}
    api.setSlot = function (slot, cellList, P, g) {
      grid = g; slotN = slot; cells = {}; api.lastP = P;
      cellList.forEach(function (c) { cells[c.p] = c; });
      var scale = 0;
      E.PLAT.forEach(function (p) { var c = cells[p.k]; if (c && c.dens) scale = Math.max(scale, c.dens.m); });
      scale = scale > 0 ? HMAX / scale : 1;
      api.hscale = scale;
      var A = [], B = [], C = [], R1 = [], R2 = [], POS = [];
      E.PLAT.forEach(function (p, pi) {
        var c = cells[p.k], ro = rowObjs[pi], z = E.ovRowZ(pi), cc = col(E.pcol(p.k, th));
        api.rows[pi] = { k: p.k, cell: c, z: z };
        ro.line.material.color = cc; ro.fill.material.color = cc; ro.bar.material.color = cc;
        // curve
        if (c && c.dens) {
          var d = E.dens(c.dens), pts = [], pos = [];
          for (var i = 0; i < d.length; i++) {
            var lp = grid.lo + i * grid.step; if (lp < X0 || lp > X1) continue;
            var x = E.ovX(lp), y = d[i] * scale;
            pts.push(new THREE.Vector3(x, y, z)); pos.push(x, 0, z, x, y, z);
          }
          ro.line.geometry.dispose(); ro.line.geometry = new THREE.BufferGeometry().setFromPoints(pts);
          var idx = []; for (var k = 0; k < pts.length - 1; k++) { var a = 2 * k; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
          ro.fill.geometry.dispose(); var fg = new THREE.BufferGeometry();
          fg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); fg.setIndex(idx); ro.fill.geometry = fg;
          ro.has = true;
        } else ro.has = false;
        // bar p10-p90 and median
        if (c && c.p10) {
          var x0 = E.ovX(Math.log10(c.p10)), x1 = E.ovX(Math.log10(c.p90));
          ro.bar.scale.set(Math.max(0.02, x1 - x0), 1, 1); ro.bar.position.set((x0 + x1) / 2, 0.02, z); ro.hasBar = true;
        } else ro.hasBar = false;
        if (c && c.p50) { ro.dot.position.set(E.ovX(Math.log10(c.p50)), 0.05, z); ro.hasDot = true; } else ro.hasDot = false;
        // points
        var L = P && P[p.k];
        if (L && c && c.dens) {
          var dd = E.dens(c.dens);
          for (var j = 0; j < L.lp.length; j++) {
            var lp2 = L.lp[j], ra = L.r[j] / 255, rb = ((L.r[j] * 7919 + j * 104729) % 256) / 255;
            var h = dAt(dd, lp2) * scale * (1 - Math.pow(ra, 2.2));
            var a = windowA(pi, rb, ra);
            A.push(a[0], a[1], a[2]); B.push(E.ovX(lp2), h, z + (rb - 0.5) * 0.34);
            C.push(cc.r, cc.g, cc.b); R1.push(ra); R2.push(rb); POS.push(pi, 0, 0);
          }
        }
      });
      pgeo.dispose(); pgeo = new THREE.BufferGeometry();
      pgeo.setAttribute("position", new THREE.Float32BufferAttribute(POS, 3));   // x = platform index (for highlight)
      pgeo.setAttribute("aA", new THREE.Float32BufferAttribute(A, 3));
      pgeo.setAttribute("aB", new THREE.Float32BufferAttribute(B, 3));
      pgeo.setAttribute("aCol", new THREE.Float32BufferAttribute(C, 3));
      pgeo.setAttribute("aRand", new THREE.Float32BufferAttribute(R1, 1));
      pgeo.setAttribute("aRand2", new THREE.Float32BufferAttribute(R2, 1));
      points.geometry = pgeo;
      api.nPoints = R1.length;
      api.setMode(api.mode);
      return api.nPoints;
    };

    api.ramp = function () { return pal.ramp; };
    api.discCol = function (share) { return share == null ? (th === "dark" ? "#5d6a74" : "#b9b5ac") : pal.ramp[Math.max(0, Math.min(5, Math.floor(share * 6 - 1e-9)))]; };
    api.setMode = function (m) {
      api.mode = m;
      E.PLAT.forEach(function (p, pi) {
        var ro = rowObjs[pi], c = cells[p.k];
        ro.fill.material.color = col(m === "disc" ? api.discCol(c && p.k !== "etsy" ? c.disc_share : null) : E.pcol(p.k, th));
      });
    };

    api.setTheme = function (t) {
      th = t === "light" ? "light" : "dark"; pal = PAL[th];
      floor.material.color.setHex(pal.floor); tickMat.color.setHex(pal.tick); rowMat.color.setHex(pal.row);
      rowObjs.forEach(function (ro, pi) {
        var cc = col(E.pcol(E.PLAT[pi].k, th)); ro.line.material.color = cc; ro.bar.material.color = cc; ro.dot.material.color.setHex(pal.dot);
      });
      if (grid) api.setSlot(slotN, E.PLAT.map(function (p) { return cells[p.k]; }).filter(Boolean), api.lastP, grid);
      else api.setMode(api.mode);
    };

    // state of the animation (0..1 each): fold, rise, curve, bars; floor shown; highlight row
    var S = { fold: 0, rise: 0, curve: 0, bars: 0, floor: 0, alpha: 0.85 };
    api.state = S;
    api.apply = function () {
      var u = pmat.uniforms;
      u.uFold.value = S.fold; u.uRise.value = S.rise; u.uAlpha.value = S.alpha * (1 - 0.55 * S.curve) * Math.min(1, S.fold * 4);
      u.uRow.value = api.hl; u.uDim.value = 0.22;
      floor.material.opacity = 0.55 * S.floor; tickMat.opacity = 0.9 * S.floor; rowMat.opacity = 0.7 * S.floor;
      rowObjs.forEach(function (ro, pi) {
        var dim = api.hl >= 0 && api.hl !== pi ? 0.3 : 1;
        ro.line.material.opacity = ro.has ? 0.95 * S.curve * dim : 0;
        ro.fill.material.opacity = ro.has ? (api.mode === "disc" ? 0.78 : pal.fill) * S.curve * dim : 0;
        ro.bar.material.opacity = ro.hasBar ? 0.9 * S.bars * dim : 0;
        ro.dot.material.opacity = ro.hasDot ? 0.95 * Math.max(S.bars, ro.has ? 0 : S.curve) * dim : 0;
      });
    };

    // camera
    api.cam = cam; api.HOME = HOME; api.FRONT = FRONT;
    api.place = function () {
      var c = Math.cos(cam.pitch);
      camera.position.set(target.x + cam.dist * c * Math.sin(cam.yaw), target.y + cam.dist * Math.sin(cam.pitch), target.z + cam.dist * c * Math.cos(cam.yaw));
      camera.lookAt(target); camera.updateMatrixWorld();
    };
    api.turn = function (dx, dy) {
      cam.yaw = Math.max(-0.65, Math.min(0.65, cam.yaw - dx * 0.005));
      cam.pitch = Math.max(0.12, Math.min(1.15, cam.pitch + dy * 0.004)); api.place();
    };
    api.zoom = function (f) { cam.dist = Math.max(9, Math.min(40, cam.dist * f)); api.place(); };
    api.home = function () { cam.yaw = HOME.yaw; cam.pitch = HOME.pitch; cam.dist = HOME.dist; api.place(); };
    api.resize = function (w, h, px) {
      camera.aspect = w / Math.max(1, h);
      var narrow = w / h < 1.15;
      HOME.dist = narrow ? 29 : w / h < 1.6 ? 20 : 16; HOME.pitch = narrow ? 0.95 : 0.6; FRONT.dist = HOME.dist + 1.5;
      camera.updateProjectionMatrix(); pmat.uniforms.uPx.value = (px || 1) * Math.min(1.4, Math.max(0.7, h / 520)); api.place();
    };
    // screen projection of a world point -> {x, y} in CSS px of the stage
    var v3 = new THREE.Vector3();
    api.project = function (x, y, z, w, h) { v3.set(x, y, z).project(camera); return { x: (v3.x + 1) / 2 * w, y: (1 - v3.y) / 2 * h, z: v3.z }; };
    // hit test: the frontmost row whose band (floor line to curve top) contains the pointer
    api.pick = function (mx, my, w, h) {
      if (!grid || S.floor < 0.5) return -1;
      for (var pi = 4; pi >= 0; pi--) {
        var ro = rowObjs[pi], c = cells[E.PLAT[pi].k];
        var a = api.project(E.ovX(X0), 0, E.ovRowZ(pi), w, h), b = api.project(E.ovX(X1), 0, E.ovRowZ(pi), w, h);
        if (mx < Math.min(a.x, b.x) - 10 || mx > Math.max(a.x, b.x) + 10) continue;
        var t = (mx - a.x) / ((b.x - a.x) || 1), fy = a.y + (b.y - a.y) * t, top = fy - 14;
        if (ro.has && c && c.dens) {
          var lp = X0 + t * (X1 - X0), dd = E.dens(c.dens);
          var tp = api.project(E.ovX(lp), dAt(dd, lp) * api.hscale * S.curve, E.ovRowZ(pi), w, h); top = Math.min(top, tp.y - 6);
        }
        if (my >= top && my <= fy + 12) return pi;
      }
      return -1;
    };
    api.resize(800, 500, 1);
    return api;
  };
})();
