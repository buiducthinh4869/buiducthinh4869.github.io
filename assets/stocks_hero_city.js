/* Stock atlas hero, part 3 of 6: the three.js city (SA.H.cityImpl). three.js 0.170 (ES module from jsDelivr, unpkg as
   fallback; loaded by H.loadThree in the core). One InstancedMesh of boxes (base on the ground, height signed: below
   ground is a pit), a second one with back faces as the rim, a translucent ground and one plate per sector,
   an InstancedMesh of rings for the replay (step 4). Tier lite: no antialiasing, pixel ratio <= 1.25. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  H.cityImpl = function (slot, T, tier) {
    var items = H.items, n = items.length, th = H.T;
    var renderer = new T.WebGLRenderer({ antialias: tier === "full", alpha: false });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, tier === "full" ? 2 : 1.25));
    var cv = renderer.domElement; cv.className = "sa-cv"; cv.setAttribute("aria-hidden", "true"); slot.appendChild(cv);
    var scene = new T.Scene(), cam = new T.PerspectiveCamera(H.FOV, 1.6, 2, 1400);
    var sh = tier === "full";
    if (sh) { renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap; }
    var hemi = new T.HemisphereLight(0xfff8ec, 0xcfc6b4, 0.62 * Math.PI); scene.add(hemi);
    var dl = new T.DirectionalLight(0xfff3e0, 0.62 * Math.PI), R = Math.max(H.CW, H.CD) * 0.75;
    dl.position.set(-R * 0.55, R * 1.1, R * 0.7); scene.add(dl); scene.add(dl.target);
    if (sh) { dl.castShadow = true; dl.shadow.mapSize.set(2048, 2048); var oc = dl.shadow.camera; oc.left = -R; oc.right = R; oc.top = R; oc.bottom = -R; oc.near = 1; oc.far = R * 4; dl.shadow.bias = -0.0006; dl.shadow.radius = 4; }
    var geo = new T.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
    var mat = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.72, metalness: 0 });
    var mesh = new T.InstancedMesh(geo, mat, n); mesh.instanceMatrix.setUsage(T.DynamicDrawUsage); mesh.frustumCulled = false; mesh.castShadow = sh; mesh.receiveShadow = sh;
    var rimM = new T.MeshBasicMaterial({ color: th.RIM, side: T.BackSide, transparent: true, opacity: th.RIMA });
    var rim = new T.InstancedMesh(geo, rimM, n); rim.instanceMatrix.setUsage(T.DynamicDrawUsage); rim.frustumCulled = false;
    scene.add(mesh); scene.add(rim);
    var gm = new T.MeshStandardMaterial({ color: th.GR, roughness: 1, metalness: 0 });
    var ground = new T.Mesh(new T.PlaneGeometry(H.CW + 4, H.CD + 4), gm); ground.rotation.x = -Math.PI / 2; ground.position.y = 0; ground.renderOrder = 1; ground.receiveShadow = sh; ground.position.y = -0.02; scene.add(ground);
    var plates = H.secs.map(function (s) {
      var m = new T.MeshBasicMaterial({ color: H.secColor(s.code), transparent: true, opacity: th.PA, depthWrite: false, side: T.DoubleSide });
      var p = new T.Mesh(new T.PlaneGeometry(Math.max(0.5, s.w - 0.5), Math.max(0.5, s.h - 0.5)), m);
      p.rotation.x = -Math.PI / 2; p.position.set(s.cx, 0.02, s.cz); p.renderOrder = 2; scene.add(p); return p;
    });
    var rg = new T.RingGeometry(0.78, 1, 36); rg.rotateX(-Math.PI / 2);
    var ringM = new T.MeshBasicMaterial({ side: T.DoubleSide, transparent: true, opacity: 0.95, depthTest: false });
    var rings = new T.InstancedMesh(rg, ringM, n); rings.count = 0; rings.frustumCulled = false; rings.renderOrder = 5; scene.add(rings);
    var M = new T.Matrix4(), P = new T.Vector3(), Q = new T.Quaternion(), Sc = new T.Vector3(), C = new T.Color();
    var ray = new T.Raycaster(), v2 = new T.Vector2(), dirty = true, lost = false;
    var impl = { el: cv, tier: tier, onLost: null };
    cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); lost = true; if (impl.onLost) impl.onLost(true); });
    cv.addEventListener("webglcontextrestored", function () { lost = false; dirty = true; if (impl.onLost) impl.onLost(false); });
    impl.resize = function (w, h) { renderer.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); };
    impl.setCols = function (cols) {
      for (var i = 0; i < n; i++) mesh.setColorAt(i, C.set(cols[i]));
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    };
    impl.setTheme = function () {
      th = H.T; rimM.color.set(th.RIM); rimM.opacity = th.RIMA; gm.color.set(th.GR);
      plates.forEach(function (p, i) { p.material.color.set(H.secColor(H.secs[i].code)); p.material.opacity = th.PA; });
    };
    impl.render = function (st) {
      if (lost) return;
      var e = st.eff, i, h, a;
      Q.set(0, 0, 0, 1);
      for (i = 0; i < n; i++) {
        var it = items[i]; h = e[i]; a = Math.max(Math.abs(h), 0.05);
        P.set(it.x, h < 0 ? h : 0, it.z); Sc.set(it.w, a, it.d); M.compose(P, Q, Sc); mesh.setMatrixAt(i, M);
        P.set(it.x, (h < 0 ? h : 0) - 0.05, it.z); Sc.set(it.w + 0.12, a + 0.1, it.d + 0.12); M.compose(P, Q, Sc); rim.setMatrixAt(i, M);
      }
      mesh.instanceMatrix.needsUpdate = true; rim.instanceMatrix.needsUpdate = true; dirty = true;
      var k = 0;
      if (st.ring) for (i = 0; i < n; i++) {
        var r = st.ring[i]; if (r == null || isNaN(r)) continue;
        var rad = Math.max(items[i].w, items[i].d) / 2 + 0.5 + Math.min(Math.abs(r), 30) / 30 * 2.8;
        P.set(items[i].x, (e[i] > 0 ? e[i] : 0) + 0.25, items[i].z); Sc.set(rad, 1, rad); M.compose(P, Q, Sc); rings.setMatrixAt(k, M);
        rings.setColorAt(k, C.set(r >= 0 ? th.RING[0] : th.RING[1])); k++;
      }
      rings.count = k; rings.instanceMatrix.needsUpdate = true; if (rings.instanceColor) rings.instanceColor.needsUpdate = true;
      var c = st.cam, p = c.pitch * Math.PI / 180;
      cam.position.set(c.tx + c.dist * Math.sin(c.yaw) * Math.cos(p), c.dist * Math.sin(p), c.tz + c.dist * Math.cos(c.yaw) * Math.cos(p));
      cam.lookAt(c.tx, 0, c.tz); cam.updateMatrixWorld();
      renderer.setClearColor(th.BG, 1);
      renderer.render(scene, cam);
    };
    impl.pick = function (px, py, st) {
      v2.set(px / st.w * 2 - 1, -(py / st.h) * 2 + 1); ray.setFromCamera(v2, cam);
      mesh.computeBoundingSphere();
      var hit = ray.intersectObject(mesh, false);
      return hit.length && hit[0].instanceId != null ? hit[0].instanceId : -1;
    };
    impl.dispose = function () {
      [geo, mat, rimM, gm, rg, ringM].forEach(function (o) { o.dispose(); });
      plates.forEach(function (p) { p.geometry.dispose(); p.material.dispose(); });
      mesh.dispose(); rim.dispose(); rings.dispose();
      try { renderer.forceContextLoss(); } catch (e) { /* ignore */ }
      renderer.dispose(); if (cv.parentNode) cv.parentNode.removeChild(cv);
    };
    return impl;
  };
})();
