/* E-commerce atlas, chapter "Tiki and Lazada": the lights of the hero (VN.lights; Thinh, 2026-12-16: an effect of this chapter's own).
   One light = one item of points.json (anonymous: platform, term, two prices, sold class, discount band, seller type, origin).
   Steps 1, 3, 4, 5: lights climb slowly inside their ridge, each at the price of its item, like sky lanterns, and go out below the
   curve. Step 2 (st.arrow): the light of every discounted item leaves its original price and flies in an arc, with a tail, to its
   selling price; items without a discount stay behind, faint. Step 3 colours them by depth, step 4 makes items that sold more
   larger and items without sales faint, step 5 follows the colour choice. The price (x) is data; the climb is only an effect.
   All motion is in the vertex shader (time is one uniform), so a frame costs one draw call and no geometry is rebuilt.
   V.lights(THREE, env) -> {obj, load(points), sync(), time(t), ready}; env = {cells, byKey, G, X, st, palette, HS, CAP, get(): {theme, mode, step, bright, dpr, few}}. */
(function () {
  "use strict";
  var V = window.VN = window.VN || {}, K = 9, NC = 66;   // K = head + tail pieces per light; NC = platform x term
  var VS = [
    "attribute vec4 aD; attribute vec4 aI; attribute vec3 aR;",
    "uniform float uT, uMorph, uDrop, uBand, uWt, uHS, uCap, uDpr, uSize, uBr, uMode, uTail; uniform vec4 uCell[" + NC + "]; uniform vec3 uCol[" + NC + "], uPal[6];",
    "varying vec4 vC; varying float vHead;",
    "float hgt(float d, float hs) { return uCap * tanh(d * uHS * hs / uCap); }",
    "void main() {",
    "  int c = int(aI.x + .5); vec4 q = uCell[c]; float k = aI.w, s1 = aR.x, s2 = aR.y, s3 = aR.z;",
    "  float hO = hgt(aD.x, q.z), hS = hgt(mix(aD.y, aD.z, uWt), q.z), h = mix(hO, hS, uMorph), x = mix(position.x, position.y, uMorph);",
    // climbing: f = share of the way up to the curve
    "  float f = fract(s1 + uT * (.045 + .05 * s2)) - k * .035 * uTail / max(h, .35);",
    "  float a = smoothstep(0., .14, f) * (1. - smoothstep(.62, .97, f));",
    "  vec3 p = vec3(x + .03 * sin(uT * .9 + s1 * 40. + f * 5.), max(f, 0.) * h, 0.);",
    // the drop: g = share of the cycle, u = share of the flight
    "  float moved = step(.012, abs(position.y - position.x));",
    "  float g = fract(s1 + uT * (.15 + .05 * s2)), u = clamp((g - .08 - k * .016 * uTail) / .5, 0., 1.), e = u * u * (3. - 2. * u);",
    "  float y0 = (.12 + .8 * s2) * hO, y1 = (.08 + .8 * s2) * hS;",
    "  vec3 p2 = vec3(mix(position.x, position.y, e), mix(y0, y1, e) + sin(3.14159 * e) * (.12 + .5 * abs(position.y - position.x)), 0.);",
    "  float a2 = smoothstep(0., .08, g) * (1. - smoothstep(.8, 1., g));",
    "  float land = exp(-pow((g - .6) * 16., 2.)) * step(k, .5);",
    "  float d = uDrop * moved; p = mix(p, p2, d); a = mix(a * mix(1., .4, uDrop), a2 * (1. + .25 * land), d);",
    "  float sold = position.z, sz = uSize * (.7 + .5 * s3) * mix(1., .5 + .24 * sold, uWt) * (1. + .3 * land * d);",
    "  a *= mix(1., sold < .5 ? .25 : 1., uWt);",
    "  float tl = k / " + K + ".; a *= k < .5 ? 1. : .5 * (1. - tl) * (1. - tl) * mix(.8, 1., d); sz *= k < .5 ? 1. : .62 * (1. - .7 * tl);",
    "  if (k > .5 && uTail < .5) a = 0.;",
    "  vec3 col = uCol[c]; float bi = uMode < 1.5 ? aI.y : aI.z; if (bi > -.5) col = mix(col, uPal[int(bi + .5)], uBand);",
    "  vC = vec4(col, a * q.y * uBr); vHead = k < .5 ? 1. : 0.;",
    "  p.y += q.w; p.z = q.x + .05 + .1 * s3;",
    "  vec4 mv = modelViewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv;",
    "  gl_PointSize = a * q.y < .01 ? 0. : sz * uDpr; }"].join("\n");
  var FS = [
    "uniform float uGlow; varying vec4 vC; varying float vHead;",
    "void main() { float r = length(gl_PointCoord - .5) * 2.; if (r > 1. || vC.a < .01) discard;",
    "  float core = 1. - smoothstep(.22, .46, r), halo = pow(1. - r, 2.4) * .4;",
    "  float a = vHead > .5 ? max(core, halo) : 1. - smoothstep(.3, 1., r);",
    "  vec3 c = mix(vC.rgb, vec3(1.), core * vHead * .28 * uGlow); gl_FragColor = vec4(c, min(1., a * vC.a)); }"].join("\n");

  V.lights = function (THREE, env) {
    var L = { obj: null, ready: false }, U = null, m = null;
    var cell = [], col = [], pal = [], i;
    for (i = 0; i < NC; i++) { cell.push(new THREE.Vector4()); col.push(new THREE.Vector3()); }
    for (i = 0; i < 6; i++) pal.push(new THREE.Vector3());
    function idx(p, s) { return (p === "tiki" ? 33 : 0) + s; }
    function put(v, hex) { var n = parseInt(hex.slice(1), 16); v.set((n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255); }
    function at(d, lp) {   // density at a log10 price
      if (!d) return 0; var G = env.G, g = Math.max(0, Math.min(G.n - 1.001, (lp - G.lo) / G.step)), j = Math.floor(g); return d[j] + (d[j + 1] - d[j]) * (g - j);
    }
    L.load = function (pts) {
      var c = pts.cols, rows = [], seed = 7;
      function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }   // the same lights on every visit
      for (var j = 0; j < c.plat.length; j++) {
        var p = c.plat[j] ? "tiki" : "lazada", o = env.byKey[p + c.slot[j]]; if (!o || !o.full || c.ls[j] == null) continue;
        var lo = c.lo[j] == null ? c.ls[j] : c.lo[j]; if (Math.max(lo, c.ls[j]) > 3.5 || Math.min(lo, c.ls[j]) < -1) continue;
        rows.push([env.X(lo), env.X(c.ls[j]), c.sd[j] || 0, at(o.dO, lo), at(o.dS, c.ls[j]), at(o.dW || o.dS, c.ls[j]), idx(p, c.slot[j]),
          c.band[j] == null || c.band[j] === 4 ? 0 : c.band[j] + 1, c.kind[j] == null ? -1 : c.kind[j], c.org[j] == null ? -1 : c.org[j], rnd(), rnd(), rnd()]);
      }
      var n = rows.length * K, P = new Float32Array(n * 3), D = new Float32Array(n * 4), I = new Float32Array(n * 4), R = new Float32Array(n * 3), q = 0;
      L.kind = new Float32Array(n); L.org = new Float32Array(n);
      for (var k = K - 1; k >= 0; k--) rows.forEach(function (r) {   // tails first, heads last, so a head is never under a tail
        P.set([r[0], r[1], r[2]], q * 3); D.set([r[3], r[4], r[5], 0], q * 4); I.set([r[6], r[7], r[8], k], q * 4); R.set([r[10], r[11], r[12]], q * 3);
        L.kind[q] = r[8]; L.org[q] = r[9]; q++;
      });
      var g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("aD", new THREE.BufferAttribute(D, 4));
      g.setAttribute("aI", new THREE.BufferAttribute(I, 4)); g.setAttribute("aR", new THREE.BufferAttribute(R, 3));
      U = { uT: { value: 40 }, uMorph: { value: 0 }, uDrop: { value: 0 }, uBand: { value: 0 }, uWt: { value: 0 }, uHS: { value: env.HS }, uCap: { value: env.CAP }, uDpr: { value: 1 }, uSize: { value: 8 },
        uBr: { value: 1 }, uMode: { value: 0 }, uTail: { value: 1 }, uGlow: { value: 1 }, uCell: { value: cell }, uCol: { value: col }, uPal: { value: pal } };
      g.boundingBox = new THREE.Box3(new THREE.Vector3(), new THREE.Vector3());   // the attributes are not positions: keep the points out of any fit
      m = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false });
      L.obj = new THREE.Points(g, m); L.obj.frustumCulled = false; L.obj.renderOrder = 5; L.n = rows.length; L.ready = true;
    };
    var orgOn = false;
    L.sync = function () {   // rows, colours and step, from the scene's state (called when the scene redraws its ridges)
      if (!L.ready) return;
      var e = env.get(), st = env.st, T = V.TH[e.theme], dark = e.theme === "dark", pc = env.palette(e.theme);
      env.cells.forEach(function (o) {
        var j = idx(o.p, o.slot), grey = (e.mode === "kind" || e.mode === "org") && o.p === "lazada";
        var lz = !grey && e.lz && e.lz(o);   // Lazada beside Tiki: fainter lights, as its ridges are lighter
        cell[j].set(o.z, o.a * (grey ? 0.3 : lz ? 0.5 : 1), o.hs * (o.up == null ? 1 : o.up), o.lift);
        put(col[j], grey ? T.axis : lz ? V.mix(pc[o.r].line, T.bg, 0.4) : dark ? V.mix(pc[o.r].line, "#ffffff", 0.12) : V.mix(pc[o.r].line, "#000000", 0.08));
      });
      var set = e.mode === "kind" ? T.kind : e.mode === "org" ? T.org : T.ramp;
      for (var j = 0; j < 6; j++) put(pal[j], dark ? V.mix(set[j % set.length], "#ffffff", 0.3) : V.mix(set[j % set.length], "#000000", 0.35));
      if ((e.mode === "org") !== orgOn) {   // the third slot of aI holds the seller type or the origin
        orgOn = e.mode === "org"; var a = L.obj.geometry.attributes.aI, src = orgOn ? L.org : L.kind;
        for (var q = 0; q < src.length; q++) a.array[q * 4 + 2] = src[q]; a.needsUpdate = true;
      }
      U.uMode.value = e.mode === "kind" || e.mode === "org" ? 2 : 1; U.uBand.value = st.split; U.uMorph.value = st.morph; U.uDrop.value = st.arrow; U.uWt.value = st.wt;
      U.uBr.value = e.bright * (dark ? 0.74 : 0.6) * (1 - 0.3 * st.split - 0.35 * st.wt);   // calm on purpose (Thinh: the first version glared)
      U.uDpr.value = e.dpr; U.uSize.value = (e.few ? 7 : 5) * (e.small ? 0.6 : e.phone ? 0.8 : 1); U.uGlow.value = dark ? 1 : 0;
      // normal blending in both themes: lights that overlap do not add up to white
    };
    L.time = function (t) { if (U) U.uT.value = 40 + t; };
    L.tails = function (b) { if (U) U.uTail.value = b ? 1 : 0; };
    L.dispose = function () { if (L.obj) { L.obj.geometry.dispose(); m.dispose(); } };
    return L;
  };
})();
