/* Stock atlas hero "Market city", the life of the city (SA.H.decorImpl), drawn by stocks_hero_city.js. Decoration
   only, no data: traffic on the streets, street lamps (lit at night), tower cranes over the real-estate and
   construction districts, paper and % signs drifting over the banks, smoke from chimneys, steam from cooling towers,
   flames on flare stacks, blinking lights on masts and cranes. It moves only while the city is on screen and the
   reader has not asked for reduced motion (st.animOn); otherwise everything holds one still pose. Tier lite: fewer cars,
   lamps and puffs. Hidden in the 2D view, except the traffic. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  function rnd(seed) { var x = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  var CARS = ["#c9c2b4", "#8f969c", "#a3533f", "#3d5a73", "#e6e2d6", "#5b5f63", "#b98b3e"];

  H.decorImpl = function (T, scene, ctx) {
    var full = ctx.tier === "full", inst = ctx.inst, keep = ctx.keep, mat = ctx.mat, impl = ctx.impl, items = H.items;
    var M = new T.Matrix4(), P = new T.Vector3(), Q = new T.Quaternion(), Q0 = new T.Quaternion(), Sc = new T.Vector3(), C = new T.Color(), YA = new T.Vector3(0, 1, 0), AX = new T.Vector3(1, 0.3, 0.6).normalize();
    function set(m, j, x, y, z, sx, sy, sz, q) { P.set(x, y, z); Sc.set(sx, sy, sz); M.compose(P, q || Q0, Sc); m.setMatrixAt(j, M); }
    function done(m) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
    function basic(o) { return keep(new T.MeshBasicMaterial(o)); }
    var group3d = [], streets = H.streets || [];

    // ---------------------------------------------------------------- bridges between neighbouring islands
    var PL = H.PL, bridges = [];
    function inside(x, z) { for (var q = 0; q < H.secs.length; q++) { var d = H.secs[q]; if (Math.abs(x - d.cx) < d.pw / 2 - 0.3 && Math.abs(z - d.cz) < d.ph / 2 - 0.3) return true; } return false; }
    streets.forEach(function (s) {
      var dx = (s[2] - s[0]) / s[4], dz = (s[3] - s[1]) / s[4], nx = -dz, nz = dx, k = s[4] > 70 ? [0.3, 0.7] : [0.5], hw = H.STREET / 2 + 0.6;
      k.forEach(function (f) {
        var mx = s[0] + dx * s[4] * f, mz = s[1] + dz * s[4] * f;
        if (inside(mx + nx * (hw + 0.6), mz + nz * (hw + 0.6)) && inside(mx - nx * (hw + 0.6), mz - nz * (hw + 0.6)))
          bridges.push({ ax: mx - nx * hw, az: mz - nz * hw, bx: mx + nx * hw, bz: mz + nz * hw, nx: nx, nz: nz, L: 2 * hw });
      });
    });
    var NB = bridges.length, deckMat = mat({ color: 0x8d8f91, roughness: 0.8 }), pierMat = mat({ color: 0xcfc8b8, roughness: 0.9 });
    var deckM = inst(keep(new T.BoxGeometry(1, 1, 1).translate(0, -0.5, 0)), deckMat, NB, 4), railM = inst(keep(new T.BoxGeometry(1, 1, 1).translate(0, 0.5, 0)), pierMat, NB * 2, 4);
    var piers = []; bridges.forEach(function (b) { for (var d = 3; d < b.L - 2; d += 4) piers.push([b.ax + b.nx * d, b.az + b.nz * d]); });
    var pierM = inst(keep(new T.CylinderGeometry(0.28, 0.34, 1, 8).translate(0, 0.5, 0)), pierMat, piers.length, 4);
    bridges.forEach(function (b, i) {
      var a = Math.atan2(b.nz, b.nx); Q.setFromAxisAngle(YA, -a);
      set(deckM, i, (b.ax + b.bx) / 2, PL - 0.02, (b.az + b.bz) / 2, b.L, 0.3, 2.4, Q);
      var px = -Math.sin(a), pz = Math.cos(a);
      set(railM, 2 * i, (b.ax + b.bx) / 2 + px * 1.15, PL - 0.02, (b.az + b.bz) / 2 + pz * 1.15, b.L, 0.28, 0.1, Q);
      set(railM, 2 * i + 1, (b.ax + b.bx) / 2 - px * 1.15, PL - 0.02, (b.az + b.bz) / 2 - pz * 1.15, b.L, 0.28, 0.1, Q);
    });
    piers.forEach(function (p, i) { set(pierM, i, p[0], -0.2, p[1], 1, PL - 0.1, 1); });
    [deckM, railM, pierM].forEach(done);
    [deckM, railM].forEach(function (m) { m.castShadow = full; });

    // ---------------------------------------------------------------- traffic on the bridges, boats in the channels
    var cars = [], NC = 0;
    bridges.forEach(function (b, bi) { var nb = full ? 3 : 2; for (var q = 0; q < nb; q++) cars.push({ b: b, u0: rnd(bi * 7 + q), v: 0.12 + 0.1 * rnd(bi + q * 3), dir: q % 2 ? 1 : -1, col: CARS[(bi + q) % CARS.length] }); });
    NC = cars.length;
    var carM = inst(keep(new T.BoxGeometry(1, 1, 1).translate(0, 0.5, 0)), mat({ color: 0xffffff, roughness: 0.5 }), NC, 4);
    cars.forEach(function (o, j) { carM.setColorAt(j, C.set(o.col)); });
    var hl = inst(keep(new T.SphereGeometry(0.5, 6, 4)), basic({ color: 0xffffff }), NC * 2, 5);
    cars.forEach(function (o, j) { hl.setColorAt(2 * j, C.set("#fff1c9")); hl.setColorAt(2 * j + 1, C.set("#ff4a3a")); });
    var tot = streets.reduce(function (p, s) { return p + s[4]; }, 0), NBo = full ? 26 : 12, boats = [];
    for (var c = 0; c < NBo; c++) {
      var r = rnd(c + 1) * tot, si = 0; while (si < streets.length - 1 && r > streets[si][4]) { r -= streets[si][4]; si++; }
      boats.push({ s: si, u0: rnd(c + 7), v: (0.8 + 1.2 * rnd(c + 13)) / streets[si][4], dir: rnd(c + 19) < 0.5 ? 1 : -1, lane: (rnd(c + 23) - 0.5) * 3 });
    }
    var hullM = inst(keep(new T.BoxGeometry(1, 1, 1).translate(0, 0.5, 0)), mat({ color: 0xf4f2ec, roughness: 0.6 }), NBo, 4);
    var cabM = inst(keep(new T.BoxGeometry(1, 1, 1).translate(0, 0.5, 0)), mat({ color: 0x3d5a73, roughness: 0.5 }), NBo, 4);
    var wakeMat = basic({ color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false });
    var wakeM = inst(keep(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2)), wakeMat, NBo, 3);

    // ---------------------------------------------------------------- lamps along the bridges
    var lamps = []; bridges.forEach(function (b) { var a = Math.atan2(b.nz, b.nx), px = -Math.sin(a), pz = Math.cos(a); for (var d = 1.5; d < b.L - 1; d += 3.2) { var sd = (d / 3.2 | 0) % 2 ? 1 : -1; lamps.push([b.ax + b.nx * d + px * 1.2 * sd, b.az + b.nz * d + pz * 1.2 * sd]); } });
    var NL = lamps.length;
    var poleM = inst(keep(new T.CylinderGeometry(0.04, 0.05, 1, 5).translate(0, 0.5, 0)), mat({ color: 0x5d6063, roughness: 0.8 }), NL, 4);
    var headMat = basic({ color: 0xd8d4ca }), headM = inst(keep(new T.SphereGeometry(0.5, 8, 6)), headMat, NL, 5);
    var poolMat = basic({ color: 0xffc678, transparent: true, opacity: 0.16, depthWrite: false, blending: T.AdditiveBlending });
    var poolM = inst(keep(new T.CircleGeometry(1, 20).rotateX(-Math.PI / 2)), poolMat, NL, 3);
    lamps.forEach(function (l, j) { set(poleM, j, l[0], PL, l[1], 1, 1.2, 1); set(headM, j, l[0], PL + 1.2, l[1], 0.2, 0.2, 0.2); set(poolM, j, l[0], 0.06, l[1], 1.4, 1, 1.4); });
    [poleM, headM, poolM].forEach(done);

    // ---------------------------------------------------------------- clouds drifting at the edges of the map
    var cloudMat = mat({ color: 0xffffff, roughness: 1, transparent: true, opacity: 0.82, depthWrite: false }), clouds = [];
    var cg = keep(new T.SphereGeometry(1, 12, 8)), NCl = full ? 9 : 5, puffs = 0;
    for (var cl = 0; cl < NCl; cl++) clouds.push({ x0: rnd(cl + 301), z: (rnd(cl + 307) < 0.5 ? -1 : 1) * (H.CD * (0.62 + 0.2 * rnd(cl + 311))), y: 42 + 14 * rnd(cl + 313), s: 4 + 5 * rnd(cl + 317), n: 4 });
    clouds.forEach(function (o) { puffs += o.n; });
    var cloudM = inst(cg, cloudMat, puffs, 8);
    group3d.push(cloudM);

    // ---------------------------------------------------------------- trees on the sidewalks of each block
    var trees = [], ts = full ? 3.4 : 5;
    H.secs.forEach(function (s) {
      var x0 = s.cx - s.pw / 2 + 0.6, x1 = s.cx + s.pw / 2 - 0.6, z0 = s.cz - s.ph / 2 + 0.6, z1 = s.cz + s.ph / 2 - 0.6, k, c = Math.min(2.4, s.pw / 5, s.ph / 5) + 0.6;
      for (k = x0 + c; k < x1 - c; k += ts) { trees.push([k, z0, PL]); trees.push([k, z1, PL]); }
      for (k = z0 + c; k < z1 - c; k += ts) { trees.push([x0, k, PL]); trees.push([x1, k, PL]); }
    });
    var NT = trees.length, leafMat = mat({ color: 0x7f9a5c, roughness: 0.9 });
    var trunkM = inst(keep(new T.CylinderGeometry(0.05, 0.06, 1, 5).translate(0, 0.5, 0)), mat({ color: 0x6b5a48, roughness: 1 }), NT, 4);
    var leafM = inst(keep(new T.IcosahedronGeometry(0.5, 1)), leafMat, NT, 4); leafM.castShadow = full;
    trees.forEach(function (p, j) { var g = 0.75 + 0.35 * rnd(j + 211); set(trunkM, j, p[0], p[2], p[1], 1, 0.45 * g, 1); set(leafM, j, p[0], p[2] + 0.62 * g, p[1], 0.55 * g, 0.62 * g, 0.55 * g); });
    [trunkM, leafM].forEach(done);

    // ---------------------------------------------------------------- tower cranes
    var yel = 0xd9a521, cmat = mat({ color: yel, roughness: 0.6 }), cranes = [];
    [["8600", [0, 2, 5]], ["2300", [0, 3]]].forEach(function (d) {
      var s = H.secBy[d[0]]; if (!s) return;
      d[1].forEach(function (k, q) {
        var it = s.list[k]; if (!it) return;
        var g = new T.Group(), mast = new T.Mesh(keep(new T.BoxGeometry(0.2, 1, 0.2).translate(0, 0.5, 0)), cmat), piv = new T.Group();
        var L = 2.6 + 0.55 * Math.min(it.w, 5), jib = new T.Mesh(keep(new T.BoxGeometry(L, 0.18, 0.18).translate(L / 2 - 0.6, 0, 0)), cmat);
        var cw = new T.Mesh(keep(new T.BoxGeometry(0.5, 0.36, 0.36).translate(-0.85, -0.1, 0)), mat({ color: 0x6b6f72, roughness: 0.8 }));
        var cab = new T.Mesh(keep(new T.BoxGeometry(0.02, 1, 0.02).translate(0, -0.5, 0)), mat({ color: 0x3a3d40 }));
        cab.position.x = L * 0.7 - 0.6; piv.add(jib); piv.add(cw); piv.add(cab); g.add(mast); g.add(piv);
        [mast, jib].forEach(function (m) { m.castShadow = full; });
        scene.add(g); group3d.push(g);
        cranes.push({ g: g, mast: mast, piv: piv, cab: cab, it: it, L: L, ph: rnd(q * 5 + +d[0]) * 6.28 });
      });
    });

    // ---------------------------------------------------------------- paper and % over the banks
    var bank = H.secBy["8300"], NP = bank ? (full ? 28 : 14) : 0, papers = [];
    for (var pi = 0; pi < NP; pi++) papers.push({ r: 0.15 + 0.85 * rnd(pi + 101), a: rnd(pi + 103) * 6.28, h: 5 + 7 * rnd(pi + 107), sp: 0.12 + 0.2 * rnd(pi + 109), ph: rnd(pi + 113) * 6.28 });
    var paperMat = basic({ color: 0xf6f1e3, side: T.DoubleSide }), paperM = inst(keep(new T.PlaneGeometry(0.5, 0.66)), paperMat, NP, 5);
    var signs = [];
    if (bank) {
      var cvs = document.createElement("canvas"); cvs.width = cvs.height = 128;
      var g2 = cvs.getContext("2d"); g2.font = "500 92px 'Be Vietnam Pro', system-ui, sans-serif"; g2.textAlign = "center"; g2.textBaseline = "middle"; g2.fillStyle = "#ffffff"; g2.fillText("%", 64, 70);
      var tex = keep(new T.CanvasTexture(cvs)); tex.colorSpace = T.SRGBColorSpace;
      for (var si2 = 0; si2 < 3; si2++) {
        var sm = keep(new T.SpriteMaterial({ map: tex, color: 0x9a5b2c, transparent: true, depthWrite: false })), sp = new T.Sprite(sm);
        scene.add(sp); group3d.push(sp); signs.push({ sp: sp, a: si2 * 2.1, r: 0.35 + 0.25 * si2 });
      }
    }
    group3d.push(paperM);

    // ---------------------------------------------------------------- smoke, steam, flames, blinking lights (emitters from the city)
    var K = full ? 5 : 3, NE = 120, puffMat = mat({ color: 0xffffff, roughness: 1, transparent: true, opacity: 0.5, depthWrite: false });
    var puffM = inst(keep(new T.SphereGeometry(0.5, 10, 7)), puffMat, 0, 6, NE * K);
    var flameM = inst(keep(new T.ConeGeometry(0.5, 1, 8).translate(0, 0.5, 0)), basic({ color: 0xff9a3a }), 0, 6, 40);
    var blinkM = inst(keep(new T.SphereGeometry(0.5, 8, 6)), basic({ color: 0xff4a3a }), 0, 6, 80);
    group3d.push(puffM, flameM);
    var night = 0, smoke = "#7d7a75", steam = "#f2f1ec";

    var api = {};
    api.setTheme = function (nt) {
      night = nt; hl.visible = !!nt; poolM.visible = !!nt;
      headMat.color.set(nt ? 0xffd9a0 : 0xd8d4ca); deckMat.color.set(nt ? 0x3a3f44 : 0x8d8f91); cloudMat.color.set(nt ? 0x3c4650 : 0xffffff); cloudMat.opacity = nt ? 0.5 : 0.82; wakeMat.opacity = nt ? 0.18 : 0.45; leafMat.color.set(nt ? 0x3f5236 : 0x7f9a5c);
      paperMat.color.set(nt ? 0xd9d4c4 : 0xf6f1e3);
      signs.forEach(function (o) { o.sp.material.color.set(nt ? 0xe0a56e : 0x9a5b2c); });
      smoke = nt ? "#4f5458" : "#7d7a75"; steam = nt ? "#8e979e" : "#f2f1ec";
    };
    api.update = function (st, t, live) {
      if (!live) t = 17.3;   // one still pose
      var flat = st.k2 > 0.5, j;
      group3d.forEach(function (o) { o.visible = !flat; });
      // traffic
      cars.forEach(function (o, i) {
        var b = o.b, u = ((o.u0 + o.dir * o.v * t) % 1 + 1) % 1, u2 = o.dir > 0 ? u : 1 - u, fx = b.nx * o.dir, fz = b.nz * o.dir, px = -fz, pz = fx;
        var x = b.ax + b.nx * b.L * u2 + px * 0.5, z = b.az + b.nz * b.L * u2 + pz * 0.5, edge = u < 0.03 || u > 0.97 ? 0 : 1;
        Q.setFromAxisAngle(YA, -Math.atan2(fz, fx));
        set(carM, i, x, PL - 0.02, z, 0.78 * edge + 1e-5, 0.34, 0.36, Q);
        set(hl, 2 * i, x + fx * 0.42, PL + 0.18, z + fz * 0.42, 0.14 * edge, 0.1, 0.14 * edge);
        set(hl, 2 * i + 1, x - fx * 0.42, PL + 0.18, z - fz * 0.42, 0.11 * edge, 0.08, 0.11 * edge);
      });
      boats.forEach(function (o, i) {
        var s = streets[o.s], u = ((o.u0 + o.dir * o.v * t) % 1 + 1) % 1, dx = (s[2] - s[0]) / s[4], dz = (s[3] - s[1]) / s[4], fx = dx * o.dir, fz = dz * o.dir;
        var x = s[0] + (s[2] - s[0]) * u - dz * o.lane, z = s[1] + (s[3] - s[1]) * u + dx * o.lane, e = u < 0.05 || u > 0.95 ? 0 : 1;
        Q.setFromAxisAngle(YA, -Math.atan2(fz, fx));
        set(hullM, i, x, -0.05, z, 1.5 * e + 1e-5, 0.38, 0.6, Q);
        set(cabM, i, x - fx * 0.15, 0.3, z - fz * 0.15, 0.5 * e + 1e-5, 0.3, 0.42, Q);
        set(wakeM, i, x - fx * 1.9, 0.04, z - fz * 1.9, 2.4 * e + 1e-5, 1, 0.55, Q);
      });
      [hullM, cabM, wakeM].forEach(done);
      var cj = 0;
      clouds.forEach(function (o, ci) {
        var span = H.CW * 1.5, x = ((o.x0 * span + t * 0.6) % span) - span / 2;
        for (var q = 0; q < o.n; q++) { var sc = o.s * (0.6 + 0.4 * Math.sin(q * 2.3 + ci)); set(cloudM, cj++, x + (q - 1.5) * o.s * 0.9, o.y, o.z + Math.sin(q * 1.7 + ci) * o.s * 0.5, sc * 1.3, sc * 0.45, sc); }
      });
      done(cloudM); cloudM.visible = st.cam.dist > 170;
      done(carM); done(hl);
      if (flat) return;
      // cranes follow the roof of their lot; the jib swings slowly
      cranes.forEach(function (o) {
        var it = o.it, top = Math.max(PL, impl.tops[it.i] || PL), hm = top + 2.6 + 0.3 * Math.min(it.w, 4);
        o.g.position.set(it.x + it.w / 2 + 0.25, PL, it.z - it.d / 2 - 0.25);
        o.g.position.y = PL; o.mast.scale.y = hm - PL; o.piv.position.y = hm - PL; o.piv.rotation.y = o.ph + 0.9 * Math.sin(t * 0.21 + o.ph);
        var drop = Math.max(0.8, hm - top - 0.6) * (0.55 + 0.35 * Math.sin(t * 0.37 + o.ph)); o.cab.scale.y = drop;
      });
      // paper and signs over the banks
      if (bank) {
        var R = Math.min(bank.pw, bank.ph) / 2;
        papers.forEach(function (o, i) {
          var a = o.a + t * o.sp, y = o.h + 1.1 * Math.sin(t * 0.7 + o.ph);
          Q.setFromAxisAngle(AX, t * 1.3 + o.ph);
          set(paperM, i, bank.cx + Math.cos(a) * R * o.r, y, bank.cz + Math.sin(a) * R * o.r, 1, 1, 1, Q);
        });
        done(paperM);
        signs.forEach(function (o) {
          var a = o.a + t * 0.15; o.sp.position.set(bank.cx + Math.cos(a) * R * o.r, 9 + 1.4 * Math.sin(t * 0.6 + o.a), bank.cz + Math.sin(a) * R * o.r);
          var k2 = 1.5 + 0.15 * Math.sin(t * 1.1 + o.a); o.sp.scale.set(k2, k2, 1);
        });
      }
      // emitters
      var em = impl.em || [], np = 0, nf = 0, nb = 0;
      em.forEach(function (e, ei) {
        var sc = Math.min(e.w, 3) * 0.32 + 0.25;
        if ((e.k === "s" || e.k === "t") && np + K <= NE * K) {
          for (j = 0; j < K; j++) {
            var u = ((t * (e.k === "t" ? 0.14 : 0.2) + j / K + rnd(ei + 3)) % 1), g = (0.35 + 1.5 * u) * (1 - u * u * u) * sc * (e.k === "t" ? 1.5 : 1);
            set(puffM, np, e.x + u * 1.6, e.y + u * 4.2 * sc + 0.2, e.z + u * 0.7, g, g, g);
            puffM.setColorAt(np, C.set(e.k === "t" ? steam : smoke)); np++;
          }
        } else if (e.k === "l" && nf < 40) {
          var f = 0.75 + 0.35 * Math.sin(t * 13 + ei) * Math.sin(t * 7.3 + ei * 2);
          set(flameM, nf++, e.x, e.y, e.z, 0.22 * sc, 0.6 * sc * f + 0.05, 0.22 * sc);
        } else if (e.k === "b" && nb < 80) {
          var on = ((t * 0.8 + rnd(ei + 9)) % 1) < 0.5 ? 1 : 0.35;
          set(blinkM, nb++, e.x, e.y, e.z, 0.24 * on, 0.24 * on, 0.24 * on);
        }
      });
      cranes.forEach(function (o, ci) {
        if (nb >= 80) return; var on = ((t * 0.7 + ci * 0.31) % 1) < 0.5 ? 1 : 0.35, a = o.piv.rotation.y, hm = o.piv.position.y, L = o.L - 0.6;
        set(blinkM, nb++, o.g.position.x + Math.cos(a) * L, hm + PL + 0.2, o.g.position.z - Math.sin(a) * L, 0.26 * on, 0.26 * on, 0.26 * on);
      });
      puffM.count = np; flameM.count = nf; blinkM.count = nb;
      [puffM, flameM, blinkM].forEach(done);
    };
    api.dispose = function () { cranes.forEach(function (o) { scene.remove(o.g); }); signs.forEach(function (o) { scene.remove(o.sp); }); };
    return api;
  };
})();
