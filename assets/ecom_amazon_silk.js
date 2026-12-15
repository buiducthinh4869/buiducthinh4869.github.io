/* E-commerce atlas, Amazon chapter: the silk threads of the hero (EC.am.silk; Thinh, 2026-12-16: an effect of this chapter's own, no dots of light).
   One thread = one product page, at most MAXT per group (cols.json: price p, shipping s, landed total t; no other field). Step 1: the thread stands in its ridge at the
   page's price and sways like grass. Step 2: it bends over into an arc from the price to price + shipping; step 3: a second arc runs on to the
   landed total. The colour follows the ridges' shades (light: price, middle: + shipping, dark: landed). A soft sheen passes over all threads from
   left to right. The two ends (x) are data; height, curve and sheen are only an effect.
   A thread is a ribbon of constant width on screen, bent in the vertex shader; one mesh per row, drawn between its own ridge and the next one.
   A.silk(THREE, env) -> {objs, sync(), time(t), dispose()}; env = {rows (R of the scene), cols, X, heightAt, st, theme()}. */
(function () {
  "use strict";
  var E = window.EC = window.EC || {}, A = E.am = E.am || {}, NS = 22, MAXT = 18;   // NS = pieces per arc; MAXT = threads per group (more looked tangled)
  var VS = [
    "attribute vec3 aX, aH, aR; uniform float uT, uS1, uS2, uGrow, uW; uniform vec2 uRes; uniform vec3 uC0, uC1, uC2; varying float vE, vA; varying vec3 vCol;",
    "vec3 at(float s) {",
    "  float v = min(s, 1.), w = sin(uT * .8 - aX.x * 1.1 + aR.y * 1.6);",
    "  vec3 st = vec3(aX.x + w * .09 * v * v, v * aH.x * (.55 + .42 * aR.x), 0.);",
    "  float y0 = aR.x * .8 * aH.x + .03, y1 = aR.x * .8 * aH.y + .03, y2 = aR.x * .8 * aH.z + .03, x2 = mix(aX.y, aX.z, uS2), yy = mix(y1, y2, uS2);",
    "  float d1 = abs(aX.y - aX.x), d2 = abs(x2 - aX.y), u = clamp(s, 0., 1.), q = clamp(s - 1., 0., 1.);",
    "  float br = 1. + .1 * w;",
    "  vec3 a1 = vec3(mix(aX.x, aX.y, u), mix(y0, y1, u) + sin(3.14159 * u) * min(1.1, .5 * d1) * (.6 + .6 * aR.y) * br, 0.);",
    "  vec3 a2 = vec3(mix(aX.y, x2, q), mix(y1, yy, q) + sin(3.14159 * q) * min(.9, .6 * d2) * (.6 + .6 * aR.y) * br, 0.);",
    "  vec3 p = mix(st, s < 1. ? a1 : a2, uS1); p.y *= uGrow; p.z = .03 + .12 * aR.z; return p; }",
    "void main() {",
    "  float s = position.x; vec4 a = projectionMatrix * modelViewMatrix * vec4(at(max(s - .03, 0.)), 1.), b = projectionMatrix * modelViewMatrix * vec4(at(min(s + .03, 2.)), 1.);",
    "  vec4 c = projectionMatrix * modelViewMatrix * vec4(at(s), 1.); vec2 d = (b.xy / b.w - a.xy / a.w) * uRes; float l = length(d); d = l > .01 ? d / l : vec2(0., 1.);",
    "  c.xy += vec2(-d.y, d.x) * position.y * uW / uRes * 2. * c.w; gl_Position = c; vE = position.y;",
    "  float len = mix(1., 1. + uS2, uS1), sw = fract(uT * .075 - aX.x * .05 + aR.y * .06), sh = exp(-pow((s / len - sw * 1.8 + .4) * 3.2, 2.));",
    "  float endF = smoothstep(0., .12, s) * (1. - smoothstep(len - .18, len, s)), stand = 1. - smoothstep(.55, 1., s);",
    "  vA = mix(stand, endF, uS1) * (.3 + .5 * sh) * uGrow * (s > len + .001 ? 0. : 1.);",
    "  vCol = s < 1. ? mix(uC0, uC1, s * uS1) : mix(uC1, uC2, s - 1.); }"].join("\n");
  var FS = "uniform float uA; varying float vE, vA; varying vec3 vCol; void main() { float e = 1. - smoothstep(.25, 1., abs(vE)); gl_FragColor = vec4(vCol, vA * uA * e); }";

  A.silk = function (THREE, env) {
    var L = { objs: [] }, K = env.cols, per = {}, seed = 11, shared = { uT: { value: 30 }, uS1: { value: 0 }, uS2: { value: 0 }, uGrow: { value: 0 }, uW: { value: 1.1 }, uRes: { value: new THREE.Vector2(800, 500) } };
    function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }   // the same threads on every visit
    for (var i = 0; i < K.c.length; i++) (per[K.c[i]] = per[K.c[i]] || []).push(i);
    env.rows.forEach(function (o) {
      var ids = (per[o.g.k] || []).slice().sort(function (a, b) { return K.p[a] - K.p[b]; }); if (!ids.length) return;
      if (ids.length > MAXT) ids = Array.from({ length: MAXT }, function (_, j) { return ids[Math.floor((j + 0.5) * ids.length / MAXT)]; });   // evenly spaced in price order
      var n = ids.length, ms = 2 * NS + 1, P = [], X = [], H = [], Q = [], I = [];
      ids.forEach(function (id, j) {
        var lp = [K.p[id], K.p[id] + K.s[id], K.t[id]].map(function (v) { return Math.log10(v); }), r = [0.3 + 0.15 * rnd(), 0.4 + 0.2 * rnd(), rnd()];   // nearly equal, so neighbouring arcs run side by side
        var xs = lp.map(env.X), hs = lp.map(function (v, q) { return o.pts ? 0.3 : env.heightAt(o.g._d[["p", "ps", "psi"][q]], v); });
        for (var q = 0; q < ms; q++) {
          for (var e = -1; e <= 1; e += 2) { P.push(q / NS, e, 0); X.push(xs[0], xs[1], xs[2]); H.push(hs[0], hs[1], hs[2]); Q.push(r[0], r[1], r[2]); }
          if (q) { var b = (j * ms + q - 1) * 2; I.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); }
        }
      });
      var g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("aX", new THREE.Float32BufferAttribute(X, 3));
      g.setAttribute("aH", new THREE.Float32BufferAttribute(H, 3)); g.setAttribute("aR", new THREE.Float32BufferAttribute(Q, 3)); g.setIndex(I);
      var u = { uC0: { value: new THREE.Color() }, uC1: { value: new THREE.Color() }, uC2: { value: new THREE.Color() }, uA: { value: 1 } }; for (var k in shared) u[k] = shared[k];
      var m = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, side: THREE.DoubleSide });
      var mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = o.k * 10 + 7; mesh.position.z = o.z;
      L.objs.push(mesh); mesh.userData = { o: o, u: u, n: n };
    });
    function ease(x) { return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; }
    L.sync = function () {
      var st = env.st, th = env.theme(), dark = th === "dark";
      shared.uGrow.value = ease(st.cur[0]); shared.uS1.value = ease(st.cur[1]); shared.uS2.value = ease(st.cur[2]);
      shared.uRes.value.set(st.W, st.H); shared.uW.value = st.W < 600 ? 0.9 : 1.15;
      L.objs.forEach(function (m) {
        var d = m.userData, ci = d.o.g.ci;
        [0, 1, 2].forEach(function (j) { d.u["uC" + j].value.set(dark ? A.mix(A.shade(ci, j, th), "#ffffff", 0.5) : A.mix(A.shade(ci, j, th), "#23272b", 0.5 - 0.1 * j)); });
        d.u.uA.value = st.bright * (st.hover >= 0 && st.hover !== d.o.k ? 0.35 : 1) * (d.n < 20 ? 1 : dark ? 0.8 : 0.85);
      });
    };
    L.time = function (t) { shared.uT.value = 30 + t; };
    L.dispose = function () { L.objs.forEach(function (m) { m.geometry.dispose(); m.material.dispose(); }); };
    return L;
  };
})();
