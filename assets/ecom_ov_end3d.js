/* E-commerce atlas v2.1, overview section 5 "Where do prices end?", part 1 of 2: the three.js ridge figure (EC.endScene).
   x = the last two digits of the price, 00 to 99 (left to right); one ridge per platform x currency row in depth (design order,
   Shopify at the back, the last row in front); height = share of that row's prices with that ending, one common scale for
   every row shown; colour = the platform's colour for the theme (EC.pcol(k, theme)), older rows faded toward the stage.
   Camera (2026-12-16, Thinh: the old view was too tilted to read): a long lens (5 degrees), so rows stay parallel, turned a
   little to the right, just enough that the bars of one ending stand next to each other, not behind each other; api.home() fits
   the floor and the tallest bars into the box minus api.pad (px kept free for the labels). Empty endings draw no mark.
   No renderer or canvas here: ecom_ov_end.js owns them. Both themes (set(rows, theme)). Hover: pick(mx, my, w, h) returns the
   bar under the pointer {row, e}; setHl highlights it. Render on demand. Drag to turn, Ctrl/Cmd + wheel to zoom. */
(function () {
  "use strict";
  var E = window.EC;
  var XW = 12, BW = XW / 100, HMAX = 3.3, X0 = -XW / 2;
  var PAL = { dark: { floor: 0x13222e, grid: 0x2c3c49, bg: "#0b1620", hl: 0xf4f1e8, line: 0.55 }, light: { floor: 0xece8dc, grid: 0xd2ccbd, bg: "#faf9f5", hl: 0x23272b, line: 0.5 } };
  E.endBgHex = function (th) { return PAL[th === "light" ? "light" : "dark"].bg; };

  E.endScene = function (THREE, opts) {
    var th = opts && opts.theme === "light" ? "light" : "dark", pal = PAL[th], W = 800, H = 500;
    var scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(5, 1, 20, 3000), target = new THREE.Vector3(0, 0.95, 0);
    var HOME = { yaw: -0.2, pitch: 0.55, dist: 180 }, cam = { yaw: HOME.yaw, pitch: HOME.pitch, dist: HOME.dist };
    var api = { scene: scene, camera: camera, cam: cam, HOME: HOME, grow: 0, rows: [], hs: 1, zs: 0.3, zFront: 0, pad: { l: 20, r: 20, t: 12, b: 48 } };
    var root = new THREE.Group(); scene.add(root);
    var floorM = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: pal.floor })); floorM.rotation.x = -Math.PI / 2; floorM.position.y = -0.01; scene.add(floorM);
    var gridG = new THREE.Group(); scene.add(gridG);
    var hlM = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: pal.hl })); hlM.visible = false; scene.add(hlM);
    var groups = [], v3 = new THREE.Vector3();

    function mixc(hex, bg, t) { var a = new THREE.Color(hex), b = new THREE.Color(bg); return a.lerp(b, t); }
    function zOf(i) { return (i - (api.rows.length - 1) / 2) * api.zs; }
    function clearRows() {
      groups.forEach(function (g) { root.remove(g); g.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); });
      groups = [];
    }
    // rows: [{p, currency, kind, n, c[100]}] in back-to-front order; maxShare sets the common height scale
    api.set = function (rows, theme, maxShare) {
      th = theme === "light" ? "light" : "dark"; pal = PAL[th];
      clearRows(); api.rows = rows; var n = rows.length;
      api.zs = n < 2 ? 0 : Math.max(0.15, Math.min(0.9, 6.4 / (n - 1)));
      api.hs = HMAX / Math.max(0.0001, maxShare); api.zFront = zOf(n - 1);
      rows.forEach(function (r, i) {
        var g = new THREE.Group(), col = mixc(E.pcol(r.p, th), pal.bg, n > 1 ? 0.38 * (1 - i / (n - 1)) : 0), pos = [], idx = [], ln = [], hs = [];
        for (var e = 0; e < 100; e++) {
          var h = r.c[e] / r.n * api.hs, x0 = X0 + e * BW + BW * 0.07, x1 = X0 + (e + 1) * BW - BW * 0.07, k = pos.length / 3;
          hs.push(h);
          pos.push(x0, 0, 0, x1, 0, 0, x1, h, 0, x0, h, 0); idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
          if (h > 0.025) ln.push(x0, h, 0, x1, h, 0);   // an ending hardly used gets no cap: the row's floor line is enough
        }
        var bl = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(X0, 0, 0), new THREE.Vector3(X0 + XW, 0, 0)]), new THREE.LineBasicMaterial({ color: mixc(E.pcol(r.p, th), pal.bg, 0.5) }));
        var geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx);
        var mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide }));
        var lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.Float32BufferAttribute(ln, 3));
        var line = new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: mixc(E.pcol(r.p, th), th === "dark" ? "#ffffff" : "#23272b", 0.38), transparent: true, opacity: 0.95 }));
        g.add(mesh); g.add(line); g.add(bl); g.position.z = zOf(i); g.scale.y = Math.max(0.001, api.grow); g.userData = { h: hs, base: col.clone(), i: i };
        root.add(g); groups.push(g);
      });
      // floor and grid lines at every tenth ending
      var fd = (n > 1 ? (n - 1) * api.zs : 0) + 1.6;
      floorM.scale.set(XW + 1.0, fd, 1); floorM.position.z = 0; floorM.material.color.setHex(pal.floor);
      while (gridG.children.length) { var o = gridG.children[0]; gridG.remove(o); o.geometry.dispose(); o.material.dispose(); }
      var gm = new THREE.LineBasicMaterial({ color: pal.grid });
      [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 99].forEach(function (e) {
        var x = X0 + (e + 0.5) * BW, geo2 = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, 0, -fd / 2 + 0.3), new THREE.Vector3(x, 0, fd / 2 - 0.3)]);
        gridG.add(new THREE.Line(geo2, gm));
      });
      hlM.material.color.setHex(pal.hl); hlM.visible = false;
      api.setHl(-1, -1);
    };
    api.setTheme = function (t, maxShare) { api.set(api.rows, t, maxShare); };
    api.setGrow = function (g) { api.grow = g; groups.forEach(function (gr) { gr.scale.y = Math.max(0.001, g); }); };
    api.hl = { r: -1, e: -1 };
    api.setHl = function (r, e) {
      api.hl = { r: r, e: e };
      var n = groups.length;
      groups.forEach(function (gr, i) {
        var fog = n > 1 ? 0.38 * (1 - i / (n - 1)) : 0, c = gr.userData.base.clone();
        if (r >= 0 && r !== i) c.lerp(new THREE.Color(pal.bg), 0.45);
        gr.children[0].material.color.copy(c);
        gr.children[1].material.opacity = r >= 0 && r !== i ? 0.4 : 0.95; void fog;
      });
      if (r >= 0 && e >= 0 && groups[r]) {
        var h = Math.max(0.05, groups[r].userData.h[e] * Math.max(api.grow, 0.001));
        hlM.visible = true; hlM.scale.set(BW * 0.86, h + 0.04, Math.max(0.05, api.zs * 0.9)); hlM.position.set(X0 + (e + 0.5) * BW, h / 2, zOf(r));
      } else hlM.visible = false;
    };
    api.xOf = function (e) { return X0 + (e + 0.5) * BW; };
    api.heightAt = function (r, e) { return groups[r] ? groups[r].userData.h[e] * api.grow : 0; };

    api.place = function () {
      var c = Math.cos(cam.pitch);
      camera.position.set(target.x + cam.dist * c * Math.sin(cam.yaw), target.y + cam.dist * Math.sin(cam.pitch), target.z + cam.dist * c * Math.cos(cam.yaw));
      camera.lookAt(target); camera.updateMatrixWorld();
    };
    api.turn = function (dx, dy) { cam.yaw = Math.max(-0.95, Math.min(0.95, cam.yaw - dx * 0.006)); cam.pitch = Math.max(0.16, Math.min(1.25, cam.pitch + dy * 0.005)); api.place(); };
    api.zoom = function (f) { cam.dist = Math.max(HOME.dist * 0.4, Math.min(HOME.dist * 2, cam.dist * f)); api.place(); };
    // the default view: spread rows need only a small turn, many close rows a larger one; then distance and target are fitted
    function fit() {
      var n = api.rows.length, q = api.pad, zb = zOf(0), zf = zOf(Math.max(0, n - 1)), pts = [], mx = 0, ax = new THREE.Vector3(), ay = new THREE.Vector3(), az = new THREE.Vector3();
      groups.forEach(function (g) { mx = Math.max(mx, Math.max.apply(null, g.userData.h)); });
      HOME.yaw = -Math.max(0.2, Math.min(0.42, BW * 1.2 / Math.max(0.01, api.zs))); HOME.pitch = n > 15 ? 0.7 : 0.55;
      cam.yaw = HOME.yaw; cam.pitch = HOME.pitch; cam.dist = 180; target.set(0, 0.95, 0);
      [X0 - 0.5, -X0 + 0.5].forEach(function (x) { pts.push([x, 0, zb - 0.8], [x, 0, zf + 0.8]); }); pts.push([X0, mx, zb], [X0, mx, zf]);
      var L = q.l / W * 2 - 1, R = 1 - q.r / W * 2, T = 1 - q.t / H * 2, B = q.b / H * 2 - 1;
      for (var k = 0; k < 6; k++) {
        api.place(); var b = [9, -9, 9, -9];
        pts.forEach(function (p) { v3.set(p[0], p[1], p[2]).project(camera); b[0] = Math.min(b[0], v3.x); b[1] = Math.max(b[1], v3.x); b[2] = Math.min(b[2], v3.y); b[3] = Math.max(b[3], v3.y); });
        var hh = cam.dist * Math.tan(camera.fov * Math.PI / 360), f = Math.max((b[1] - b[0]) / (R - L), (b[3] - b[2]) / (T - B));
        camera.matrixWorld.extractBasis(ax, ay, az);
        target.addScaledVector(ax, ((b[0] + b[1]) / 2 - (L + R) / 2 * f) * hh * camera.aspect).addScaledVector(ay, ((b[2] + b[3]) / 2 - (T + B) / 2 * f) * hh);
        cam.dist = Math.max(40, Math.min(900, cam.dist * f));
      }
      HOME.dist = cam.dist; api.place();
    }
    api.home = function () { fit(); };
    api.resize = function (w, h) {
      W = w; H = h; camera.aspect = w / Math.max(1, h); camera.updateProjectionMatrix(); fit();
    };
    api.project = function (x, y, z) { v3.set(x, y, z).project(camera); return { x: (v3.x + 1) / 2 * W, y: (1 - v3.y) / 2 * H, z: v3.z }; };
    // bar under the pointer: rows from the front to the back; the bar column is found from the projected centres
    api.pick = function (mx, my) {
      for (var i = groups.length - 1; i >= 0; i--) {
        var z = zOf(i), hs = groups[i].userData.h, best = -1, bd = 1e9, xs = [];
        for (var e = 0; e < 100; e++) { var p = api.project(X0 + (e + 0.5) * BW, 0, z); xs.push(p.x); var d = Math.abs(p.x - mx); if (d < bd) { bd = d; best = e; } }
        var pw = Math.abs(xs[99] - xs[0]) / 99;
        if (bd > pw * 0.7 + 1) continue;
        var base = api.project(X0 + (best + 0.5) * BW, 0, z), top = api.project(X0 + (best + 0.5) * BW, hs[best] * api.grow, z);
        if (my <= base.y + 5 && my >= Math.min(top.y, base.y) - 5) return { row: i, e: best };
      }
      return null;
    };
    api.render = function (renderer) { renderer.render(scene, camera); };
    api.dispose = function () { clearRows(); floorM.geometry.dispose(); floorM.material.dispose(); };
    api.resize(800, 500);
    return api;
  };
})();
