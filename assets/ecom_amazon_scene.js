/* E-commerce atlas, Amazon chapter: the hero scene "The road to Vietnam" (three.js, no renderer or canvas of its own).
   EC.scenes.amazon(THREE, data, {mini, dark}) -> api {scene, camera, resize, tick, setStep, setBright, pick, dispose, ...}.
   data = cols.json (hero) or mini.json (overview window): {cats:[{k,en,vi,sh_en,sh_vi,n,import_share_p50,...}], c[], p[], s[], i[], t[]}
   in US$, one entry per detail page that showed shipping and an import fee, sorted by category then price.
   One column per page, rows by category (wrapped at LINE columns), three stacked segments: price, shipping, import fee.
   Height = log10(US$) (the column top is the log of price, of price + shipping, or of the landed total, by view); the
   segments share that height in proportion to their part of the total. A dashed ring at the height of the landed total.
   EC.amazonLayout(data, mini) is plain geometry, shared with the flat fallback (ecom_amazon_flat.js). */
(function () {
  "use strict";
  var E = window.EC = window.EC || {};
  E.scenes = E.scenes || {};
  var UNIT = 0.8;                       // scene units per decade of US$
  function hlog(v) { return Math.max(0.03, Math.log10(Math.max(v, 1))) * UNIT; }

  // heights of the three segments for column i in view m (0 price, 1 + shipping, 2 + import fee) -> [hp, hs, hi, top]
  function heights(d, i, m) {
    var P = d.p[i], S = d.s[i], I = d.i[i], T = d.t[i];
    if (m === 0) { var a = hlog(P); return [a, 0, 0, a]; }
    if (m === 1) { var sum = P + S, t1 = hlog(sum); return [t1 * P / sum, t1 * S / sum, 0, t1]; }
    var s2 = P + S + I, t2 = hlog(T);
    return [t2 * P / s2, t2 * S / s2, t2 * I / s2, t2];
  }

  E.amazonHeights = heights;
  E.amazonLayout = function (d, mini) {
    var line = mini ? 30 : 36, sp = 0.34, gap = mini ? 0.5 : 0.62, nc = d.cats.length, n = d.c.length;
    var cnt = [], z0 = [], nl = [], k, zc = 0, i;
    for (k = 0; k < nc; k++) cnt.push(0);
    for (i = 0; i < n; i++) cnt[d.c[i]]++;
    for (k = 0; k < nc; k++) { nl.push(Math.max(1, Math.ceil(cnt[k] / line))); z0.push(zc); zc += nl[k] * sp + gap; }
    var x = new Float32Array(n), z = new Float32Array(n), seen = [];
    for (k = 0; k < nc; k++) seen.push(0);
    for (i = 0; i < n; i++) {
      k = d.c[i]; var j = seen[k]++;
      x[i] = (j % line) * sp; z[i] = z0[k] + Math.floor(j / line) * sp;
    }
    var rows = [];
    for (k = 0; k < nc; k++) rows.push({ k: k, x0: -0.5, zc: z0[k] + (nl[k] - 1) * sp / 2, z0: z0[k], z1: z0[k] + (nl[k] - 1) * sp, n: cnt[k] });
    var maxw = 0;
    for (k = 0; k < nc; k++) maxw = Math.max(maxw, Math.min(cnt[k], line));
    return { x: x, z: z, rows: rows, sp: sp, width: (Math.max(maxw, 2) - 1) * sp, depth: Math.max(zc - gap, sp), line: line, w: sp * 0.7 };
  };

  var COL = { dark: { p: 0x3b82d1, s: 0xe3c48c, i: 0xb5589f, bg: 0x0b1620, ring: 0xf4f1e8 },
              light: { p: 0x2a6fc0, s: 0xcfa75d, i: 0x9a3f86, bg: 0xf3f0e8, ring: 0x23272b } };
  E.amazonColours = COL;

  E.scenes.amazon = function (THREE, data, opts) {
    opts = opts || {};
    var mini = !!opts.mini, pal = opts.dark === false ? COL.light : COL.dark;
    var n = data.c.length, lay = E.amazonLayout(data, mini);
    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(mini ? 38 : 34, 1, 0.1, 200);
    var amb = new THREE.AmbientLight(0xffffff, 1.55), dir = new THREE.DirectionalLight(0xffffff, 1.7);
    dir.position.set(-3, 8, 5); scene.add(amb); scene.add(dir);
    var geo = new THREE.BoxGeometry(1, 1, 1), meshes = [], key = ["p", "s", "i"], q;
    for (q = 0; q < 3; q++) {
      var mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
      var im = new THREE.InstancedMesh(geo, mat, n); im.frustumCulled = false;
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      meshes.push(im); scene.add(im);
    }
    // dashed rings at the landed total: static line segments, 10 dashes per ring
    var DASH = 10, R0 = lay.w * 0.78, rp = new Float32Array(n * DASH * 6), rc = new Float32Array(n * DASH * 6), j, a0, a1, o;
    for (q = 0; q < n; q++) {
      var cy = hlog(data.t[q]);
      for (j = 0; j < DASH; j++) {
        a0 = (j / DASH) * Math.PI * 2; a1 = ((j + 0.55) / DASH) * Math.PI * 2; o = (q * DASH + j) * 6;
        rp[o] = lay.x[q] + Math.cos(a0) * R0; rp[o + 1] = cy; rp[o + 2] = lay.z[q] + Math.sin(a0) * R0;
        rp[o + 3] = lay.x[q] + Math.cos(a1) * R0; rp[o + 4] = cy; rp[o + 5] = lay.z[q] + Math.sin(a1) * R0;
      }
    }
    var rg = new THREE.BufferGeometry();
    rg.setAttribute("position", new THREE.BufferAttribute(rp, 3));
    rg.setAttribute("color", new THREE.BufferAttribute(rc, 3));
    var ring = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ vertexColors: true }));
    ring.frustumCulled = false; scene.add(ring);

    // state
    var st = { mode: mini ? 0 : 0, cur: new Float32Array(n * 4), from: new Float32Array(n * 4), to: new Float32Array(n * 4), u: 1, dur: 0.9,
               ringOn: false, filter: -1, bright: 1, hi: -1, hover: -1, dirty: true, W: 300, H: 200, step: 1 };
    var dummy = new THREE.Object3D(), colTmp = new THREE.Color(), bg = new THREE.Color(pal.bg), base = [new THREE.Color(pal.p), new THREE.Color(pal.s), new THREE.Color(pal.i)];
    var ringCol = new THREE.Color(pal.ring);
    function setTarget(m, instant) {
      var i, h;
      st.mode = m;
      for (i = 0; i < n; i++) { h = heights(data, i, m); st.to[i * 4] = h[0]; st.to[i * 4 + 1] = h[1]; st.to[i * 4 + 2] = h[2]; st.to[i * 4 + 3] = h[3]; }
      if (instant || E.reduced()) { st.cur.set(st.to); st.u = 1; }
      else { st.from.set(st.cur); st.u = 0; }
      st.dirty = true;
    }
    function writeMatrices() {
      var i, b, hh, m;
      for (i = 0; i < n; i++) {
        b = 0;
        for (m = 0; m < 3; m++) {
          hh = st.cur[i * 4 + m];
          dummy.position.set(lay.x[i], b + hh / 2, lay.z[i]);
          dummy.scale.set(hh < 0.004 ? 0 : lay.w, Math.max(hh, 0.0001), hh < 0.004 ? 0 : lay.w);
          dummy.updateMatrix(); meshes[m].setMatrixAt(i, dummy.matrix);
          b += hh;
        }
      }
      for (m = 0; m < 3; m++) { meshes[m].instanceMatrix.needsUpdate = true; meshes[m].boundingSphere = null; meshes[m].boundingBox = null; }
    }
    function dim(i) { return st.filter >= 0 && data.c[i] !== st.filter; }
    function writeColours() {
      var i, m, f = st.bright;
      for (i = 0; i < n; i++) {
        var dd = dim(i);
        for (m = 0; m < 3; m++) {
          colTmp.copy(base[m]).multiplyScalar(f);
          if (dd) colTmp.lerp(bg, 0.86);
          else if (st.hover === i) colTmp.lerp(new THREE.Color(0xffffff), 0.35);
          meshes[m].setColorAt(i, colTmp);
        }
        var rcol = (st.ringOn && !dd) ? ringCol : bg, jj, oo;
        for (jj = 0; jj < DASH; jj++) {
          oo = (i * DASH + jj) * 6;
          rc[oo] = rc[oo + 3] = rcol.r * f; rc[oo + 1] = rc[oo + 4] = rcol.g * f; rc[oo + 2] = rc[oo + 5] = rcol.b * f;
        }
      }
      for (m = 0; m < 3; m++) meshes[m].instanceColor.needsUpdate = true;
      rg.attributes.color.needsUpdate = true;
      ring.visible = st.ringOn;
    }
    // camera ---------------------------------------------------------------------------------------------------
    var ctr = new THREE.Vector3(lay.width / 2, 1.0, lay.depth / 2);
    var HOME = mini ? { yaw: -0.5, pitch: 0.5, zoom: 1.0, tz: 0.5 } : { yaw: -0.45, pitch: 0.55, zoom: 1.0, tz: 0.5 };
    var miniMode = -2, view = { yaw: HOME.yaw, pitch: HOME.pitch, zoom: HOME.zoom, tz: HOME.tz, tx: 0.5 }, tw = null, pass = null;
    function fitDist() {
      var r = 0.5 * Math.sqrt(lay.width * lay.width + lay.depth * lay.depth) + 1.2, asp = st.W / Math.max(st.H, 1);
      var vf = camera.fov * Math.PI / 180, hf = 2 * Math.atan(Math.tan(vf / 2) * asp);
      return r / Math.sin(Math.min(vf, hf) / 2) * (mini ? 0.62 : 0.8);
    }
    function place() {
      var d = fitDist() / view.zoom, cp = Math.cos(view.pitch), tx = lay.width * view.tx, tz = lay.depth * view.tz;
      camera.position.set(tx + Math.sin(view.yaw) * cp * d, ctr.y + Math.sin(view.pitch) * d, tz + Math.cos(view.yaw) * cp * d);
      camera.lookAt(tx, ctr.y, tz);
      camera.updateMatrixWorld(true);
    }
    function ease(u) { return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; }
    function goView(v, ms) {
      if (!ms || E.reduced()) { for (var k in v) view[k] = v[k]; tw = null; st.dirty = true; return; }
      tw = { f: { yaw: view.yaw, pitch: view.pitch, zoom: view.zoom, tz: view.tz, tx: view.tx }, to: v, t: 0, ms: ms };
    }
    function rowFrac(k) { return lay.depth > 0 ? lay.rows[k].zc / lay.depth : 0.5; }
    var api = {
      scene: scene, camera: camera, layout: lay, view: view, data: data, state: st,
      resize: function (w, h) { st.W = w; st.H = h; camera.aspect = w / Math.max(h, 1); camera.updateProjectionMatrix(); place(); st.dirty = true; },
      setStep: function (k) {
        st.step = k; pass = null; st.hi = -1;
        if (k <= 3) { api.setMode(k - 1); api.setRing(k >= 3); goView({ yaw: HOME.yaw, pitch: HOME.pitch, zoom: HOME.zoom, tz: HOME.tz, tx: 0.5 }, 900); }
        else if (k === 4) {
          api.setMode(2); api.setRing(true);
          var first = rowFrac(0), last = rowFrac(lay.rows.length - 1);
          if (E.reduced()) { goView({ yaw: -0.5, pitch: 0.5, zoom: 1, tz: 0.5, tx: 0.5 }, 0); st.hi = -1; }
          else {
            goView({ yaw: -1.0, pitch: 0.42, zoom: 1.9, tz: first, tx: 0.2 }, 900);
            pass = { t0: -1, delay: 1.0, dur: 11, from: first, to: last };
          }
        } else { api.setMode(st.mode); api.setRing(true); goView({ yaw: HOME.yaw, pitch: HOME.pitch, zoom: HOME.zoom, tz: HOME.tz, tx: 0.5 }, 900); }
        st.dirty = true;
      },
      setMode: function (m) { if (m !== st.mode || st.u < 1) setTarget(m); else setTarget(m, true); },
      setRing: function (on) { st.ringOn = !!on; writeColours(); st.dirty = true; },
      setFilter: function (k) { st.filter = k == null ? -1 : k; writeColours(); st.dirty = true; },
      setHover: function (i) { if (i !== st.hover) { st.hover = i; writeColours(); st.dirty = true; } },
      setBright: function (b) { st.bright = Math.max(0, Math.min(1, b)); amb.intensity = 1.55 * (0.25 + 0.75 * st.bright); dir.intensity = 1.7 * st.bright; writeColours(); st.dirty = true; },
      setView: function (v, ms) { pass = null; st.hi = -1; goView(v, ms || 0); st.dirty = true; },
      home: function () { api.setView({ yaw: HOME.yaw, pitch: HOME.pitch, zoom: HOME.zoom, tz: HOME.tz, tx: 0.5 }, 500); },
      stopPass: function () { pass = null; },
      isPassing: function () { return !!pass; },
      tick: function (dt, t) {
        var need = false;
        if (mini) {                     // slow cheap rise loop: price, + shipping, + import fee, hold, restart; a small sway at 8 fps
          var ph = (t % 10) / 10, want = ph < 0.05 ? -1 : ph < 0.25 ? 0 : ph < 0.5 ? 1 : 2;
          if (want !== miniMode) {
            miniMode = want;
            if (want < 0) { st.cur.fill(0); st.to.fill(0); st.from.fill(0); st.u = 1; st.dirty = true; }
            else { st.dur = 1.8; setTarget(want); }
          }
          var yw = HOME.yaw + Math.sin(Math.floor(t * 8) / 8 * 0.15) * 0.12;
          if (yw !== view.yaw) { view.yaw = yw; need = true; }
        }
        if (st.u < 1) { st.u = Math.min(1, st.u + dt / st.dur); var e = ease(st.u), i; for (i = 0; i < n * 4; i++) st.cur[i] = st.from[i] + (st.to[i] - st.from[i]) * e; need = true; }
        if (st.u < 1 || st.dirty) writeMatrices();
        if (tw) {
          tw.t += dt * 1000; var u = Math.min(1, tw.t / tw.ms), f = ease(u), k;
          for (k in tw.to) view[k] = tw.f[k] + (tw.to[k] - tw.f[k]) * f;
          if (u >= 1) tw = null; need = true;
        }
        if (pass) {
          if (pass.t0 < 0) pass.t0 = t;
          var pu = Math.max(0, Math.min(1, (t - pass.t0 - pass.delay) / pass.dur));
          view.tz = pass.from + (pass.to - pass.from) * ease(pu);
          var best = 0, bd = 1e9, r;
          for (r = 0; r < lay.rows.length; r++) { var dd = Math.abs(rowFrac(r) - view.tz); if (dd < bd) { bd = dd; best = r; } }
          st.hi = best; need = true;
          if (pu >= 1) { pass = null; st.hi = lay.rows.length - 1; }
        }
        if (st.dirty || need) { place(); st.dirty = false; return true; }
        return false;
      },
      project: function (x, y, z) {
        var v = new THREE.Vector3(x, y, z).project(camera);
        return { x: (v.x + 1) / 2 * st.W, y: (1 - v.y) / 2 * st.H, vis: v.z < 1 };
      },
      rowAnchors: function () { return lay.rows.map(function (r) { return { k: r.k, x: r.x0, z: r.zc }; }); },
      pick: function (px, py) {
        var rc2 = new THREE.Raycaster(), nd = new THREE.Vector2(px / st.W * 2 - 1, -(py / st.H) * 2 + 1);
        rc2.setFromCamera(nd, camera);
        var hits = rc2.intersectObjects(meshes, false), h;
        for (h = 0; h < hits.length; h++) {
          var id = hits[h].instanceId;
          if (id != null && !dim(id)) return { i: id, c: data.c[id], p: data.p[id], s: data.s[id], im: data.i[id], t: data.t[id] };
        }
        return null;
      },
      dispose: function () {
        geo.dispose(); rg.dispose(); ring.material.dispose();
        meshes.forEach(function (m) { m.material.dispose(); m.dispose(); });
      }
    };
    // initial state: price segments only (or the loop's start in mini mode), no ring
    setTarget(0, true); writeMatrices(); writeColours(); ring.visible = false; place();
    if (mini) { st.cur.fill(0); st.from.fill(0); st.to.fill(0); st.u = 1; writeMatrices(); }
    return api;
  };
})();
