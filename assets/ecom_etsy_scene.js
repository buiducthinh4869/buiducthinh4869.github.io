/* E-commerce atlas, Etsy chapter: the overview's small live window (hero scene contract, mini mode only).
   EC.scenes.etsy = function (THREE, data, opts) -> {scene, camera, resize(w, h), tick(dt, t), setStep(k), setBright(b),
   pick(x, y), dispose()}. data = data/ecommerce/etsy/mini.json: five search terms, each with the price curve of the
   default seller country (gold) and of everyone else (blue-grey) on the page's log10 price grid. Rows stand on a dark
   floor, the cheapest-first order is the file's (largest term at the back). No renderer, canvas, labels or controls here;
   the page owns the renderer and renders on demand (tick returns true when a new frame is wanted, about 30 a second).
   Cost: 10 filled curves (2 x 160 x 2 vertices), 10 outlines, 1,000 dots (100 per curve, drawn from the curve's own
   distribution, none exported), one floor. Rise once (0 to 1.6 s), then a slow breathing of the curve heights;
   reduced motion: the end state, no ticking. pick(x, y): x and y are normalised device coordinates (-1 to 1, y up);
   returns {id, side: "country" | "rest", n, p50} of the nearest curve under the pointer, or null. */
(function () {
  "use strict";
  var EC = window.EC = window.EC || {};
  EC.scenes = EC.scenes || {};
  var W = 5, ZSP = 1.3, HMAX = 2.7, DOTS = 100;
  var COL = { c: 0xe0b23c, r: 0x7fa6c4, floor: 0x0f1d2a, rule: 0x22323f, bg: 0x0b1620 };

  EC.scenes.etsy = function (THREE, data, opts) {
    opts = opts || {};
    THREE.ColorManagement.enabled = false;
    var dark = opts.dark !== false, g = data.grid, NG = g.n, bright = 1, step = 0, last = 0, t0 = null, alive = true, still = false;
    var X = function (lp) { return (lp - g.x0) / (g.x1 - g.x0) * 2 * W - W; };
    var scene = new THREE.Scene(); scene.background = new THREE.Color(dark ? COL.bg : 0xf3f0e8);
    var camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
    var terms = data.terms, nT = terms.length, mats = [], geos = [], groups = [], fills = [], seed = 12345;
    function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }   // fixed seed: same dots every time

    var dens = terms.map(function (t) { return [EC.dens(t.c.d), EC.dens(t.r.d)]; });
    var DMAX = 0; dens.forEach(function (p) { p.forEach(function (d) { for (var i = 0; i < d.length; i++) if (d[i] > DMAX) DMAX = d[i]; }); });
    var HS = HMAX / DMAX;

    // floor and the tick lines of US$ 1, 10, 100 (log10 0, 1, 2) across the rows
    var z0 = -(nT - 1) / 2 * ZSP - 0.9, z1 = (nT - 1) / 2 * ZSP + 0.9;
    var fm = new THREE.MeshBasicMaterial({ color: dark ? COL.floor : 0xe9e5da }); mats.push(fm);
    var fg = new THREE.PlaneGeometry(2 * W + 1.2, z1 - z0); fg.rotateX(-Math.PI / 2); geos.push(fg);
    var fl = new THREE.Mesh(fg, fm); fl.position.set(0, -0.01, (z0 + z1) / 2); scene.add(fl);
    var lm = new THREE.LineBasicMaterial({ color: dark ? COL.rule : 0xcfc9ba }); mats.push(lm);
    [0, 1, 2].forEach(function (d) {
      if (d < g.x0 || d > g.x1) return;
      var x = X(d), lg = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, 0, z0), new THREE.Vector3(x, 0, z1)]);
      geos.push(lg); scene.add(new THREE.Line(lg, lm));
    });

    function series(d, hex, z, order, fillOp, id, side, info) {
      var v = new Float32Array(NG * 6), l = new Float32Array(NG * 3), idx = [], i;
      for (i = 0; i < NG; i++) {
        var x = X(g.x0 + (g.x1 - g.x0) * i / (NG - 1)), y = Math.min(HMAX * 1.3, d[i] * HS);
        v.set([x, 0, 0, x, y, 0], 6 * i); l.set([x, y, 0.01], 3 * i);
        if (i) { var a = 2 * (i - 1); idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      }
      var fgm = new THREE.BufferGeometry(); fgm.setAttribute("position", new THREE.BufferAttribute(v, 3)); fgm.setIndex(idx);
      var lgm = new THREE.BufferGeometry(); lgm.setAttribute("position", new THREE.BufferAttribute(l, 3));
      var fmat = new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: fillOp, depthWrite: false, side: THREE.DoubleSide });
      var lmat = new THREE.LineBasicMaterial({ color: hex, transparent: true, opacity: 0.95 });
      // dots: inverse of the curve's own distribution, each at a random height under the curve
      var cum = new Float32Array(NG), s = 0, pos = new Float32Array(DOTS * 3), k, j = 0;
      for (i = 0; i < NG; i++) { s += d[i]; cum[i] = s; }
      for (k = 0; k < DOTS; k++) {
        var u = (k + rnd()) / DOTS * s; while (j < NG - 1 && cum[j] < u) j++;
        var xx = X(g.x0 + (g.x1 - g.x0) * j / (NG - 1)), hh = Math.min(HMAX * 1.3, d[j] * HS);
        pos.set([xx, Math.sqrt(rnd()) * hh, 0.02], 3 * k);
      }
      var pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      var pmat = new THREE.PointsMaterial({ color: hex, size: 0.07, transparent: true, opacity: 0.8, depthWrite: false });
      var grp = new THREE.Group(), fill = new THREE.Mesh(fgm, fmat), line = new THREE.Line(lgm, lmat), pts = new THREE.Points(pg, pmat);
      fill.renderOrder = order; line.renderOrder = order + 1; pts.renderOrder = order + 1; pts.frustumCulled = false;
      fill.userData = info; fills.push(fill);
      grp.add(fill); grp.add(line); grp.add(pts); grp.position.z = z; scene.add(grp);
      mats.push(fmat, lmat, pmat); geos.push(fgm, lgm, pg);
      groups.push({ g: grp, i: groups.length, fm: fmat, lm: lmat, pm: pmat, fo: fillOp });
    }
    terms.forEach(function (t, ti) {
      var z = (ti - (nT - 1) / 2) * ZSP;   // the first term (most listings) at the back
      series(dens[ti][1], COL.r, z, ti * 4, 0.5, t.id, "rest", { id: t.id, side: "rest", n: t.r.n, p50: t.r.p50 });
      series(dens[ti][0], COL.c, z + 0.1, ti * 4 + 2, 0.72, t.id, "country", { id: t.id, side: "country", n: t.c.n, p50: t.c.p50 });
    });

    function apply() {   // brightness and the rise (rise 0..1 sets the height of every group)
      groups.forEach(function (o) {
        o.fm.opacity = o.fo * (0.35 + 0.65 * bright); o.lm.opacity = 0.95 * (0.3 + 0.7 * bright); o.pm.opacity = 0.8 * (0.3 + 0.7 * bright);
      });
    }
    function heights(t) {
      var rise = EC.reduced && EC.reduced() ? 1 : Math.min(1, Math.max(0, t / 1.6)), e = rise * rise * (3 - 2 * rise);
      groups.forEach(function (o) {
        var late = Math.min(1, Math.max(0, e * 1.4 - o.i * 0.04));
        var breathe = rise >= 1 && !(EC.reduced && EC.reduced()) ? 1 + 0.045 * Math.sin(t * 0.7 + o.i * 0.9) : 1;
        o.g.scale.y = Math.max(0.001, late * breathe);
      });
    }
    function fit(w, h) {   // the floor fills the frame; a narrow window stands back
      var asp = w / h, d = Math.max(10.5, 12.2 / Math.max(0.5, Math.min(2, asp)) * 1.6);
      camera.aspect = asp; camera.position.set(0, d * 0.4, d * 0.92); camera.lookAt(0, 0.7, 0); camera.updateProjectionMatrix();
    }
    fit(1, 1); apply(); heights(EC.reduced && EC.reduced() ? 99 : 0);
    var ray = new THREE.Raycaster(), v2 = new THREE.Vector2();

    return {
      scene: scene, camera: camera,
      resize: function (w, h) { if (w > 0 && h > 0) fit(w, h); },
      tick: function (dt, t) {
        if (!alive) return false;
        if (t0 == null) t0 = t;
        var el = t - t0, reduced = EC.reduced && EC.reduced();
        if (reduced) { if (still) return false; still = true; heights(99); return true; }
        if (el - last < 1 / 30) return false;   // about 30 frames a second is enough for a slow loop
        last = el; heights(el); return true;
      },
      setStep: function (k) { step = k | 0; },
      setBright: function (b) { bright = Math.max(0, Math.min(1, +b)); apply(); last = -9; still = false; },
      pick: function (x, y) {
        v2.set(x, y); ray.setFromCamera(v2, camera); scene.updateMatrixWorld(true);
        var hit = ray.intersectObjects(fills, false);
        return hit.length ? hit[0].object.userData : null;
      },
      dispose: function () {
        alive = false; geos.forEach(function (o) { o.dispose(); }); mats.forEach(function (o) { o.dispose(); });
        scene.clear();
      }
    };
  };
})();
