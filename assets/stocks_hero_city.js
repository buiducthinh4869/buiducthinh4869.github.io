/* Stock atlas hero "Market city", the three.js city (SA.H.cityImpl). three.js 0.170 (ES module from jsDelivr, unpkg
   as fallback; loaded by H.loadThree in the core). Streets (ground) around one block per sector; on each block one
   building per stock: a body with rounded vertical edges (footprint = market value, height = the data of the view,
   colour = the data), and roof details in the style of its sector (H.PARTS: villas with gables, banks with columns
   and a pediment, mills with chimneys, ...). A value below the market is a pit: the block is cut open by a stencil
   so the hole is seen from above. Windows are drawn in the body shader: glass by day, some lit at night. Beams mark
   the pinned stocks. Animated life (traffic, cranes, smoke, paper) is in stocks_hero_decor.js (H.decorImpl).
   Tier lite: no antialiasing, no shadows, pixel ratio <= 1.25, less decoration. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  // [geometry, x, y, z, sx, sy, sz, role, flags]: x, z, sx, sz in units of the lot width; y, sy in units of min(w, 3.5).
  // y is above the roof unless flag g (above the ground) or f (column from the ground to the roof). Emitters: s smoke, t steam, l flame, b blink.
  var COLS = [-0.36, -0.12, 0.12, 0.36].map(function (x) { return ["cyl", x, 0, 0.58, 0.075, 1, 0.075, "stone", "f"]; });
  H.PARTS = {
    villa: [["pri", 0, 0, 0, 1.04, 0.42, 1.04, "roof"], ["cyl", 0.26, 0.06, -0.24, 0.1, 0.3, 0.1, "dark"]],
    bank: [["box", 0, 0, 0, 1.24, 0.06, 1.24, "stone", "g"], ["box", 0, 0, 0, 1.06, 0.07, 1.06, "stone"], ["pri", 0, 0.07, 0, 1.06, 0.26, 1.06, "stone"]].concat(COLS),
    fin: [["box", 0, 0, 0, 0.9, 0.04, 0.9, "green"], ["box", 0, 0, 0, 0.66, 0.34, 0.66, "glass"], ["box", 0, 0.34, 0, 0.34, 0.26, 0.34, "glass"], ["cyl", 0, 0.6, 0, 0.035, 0.5, 0.035, "dark", "b"]],
    ins: [["box", 0, 0, 0, 0.92, 0.04, 0.92, "green"], ["box", 0, 0, 0, 0.8, 0.08, 0.8, "stone"], ["dom", 0, 0.08, 0, 0.72, 0.72, 0.72, "roof"]],
    hosp: [["box", 0, 0, 0, 0.62, 0.1, 0.2, "cross"], ["box", 0, 0, 0, 0.2, 0.1, 0.62, "cross"]],
    ware: [["bar", 0, 0, 0, 1.0, 0.72, 1.0, "roof"], ["box", 0.32, 0, 0.32, 0.12, 0.5, 0.12, "dark"]],
    show: [["bar", 0, 0, 0, 1.0, 0.56, 1.0, "glass"], ["box", 0, 0, 0.44, 0.7, 0.2, 0.06, "accent"]],
    cons: [["cyl", -0.22, 0, -0.12, 0.32, 0.78, 0.32, "stone"], ["cyl", 0.18, 0, -0.12, 0.32, 0.78, 0.32, "stone"], ["box", 0, 0, 0.3, 0.82, 0.14, 0.22, "dark"]],
    food: [["cyl", -0.2, 0, -0.1, 0.3, 1.0, 0.3, "white"], ["cyl", 0.18, 0, -0.1, 0.3, 1.0, 0.3, "white"], ["dom", -0.2, 1.0, -0.1, 0.3, 0.3, 0.3, "white"], ["dom", 0.18, 1.0, -0.1, 0.3, 0.3, 0.3, "white"]],
    chem: [["sph", 0.18, 0, 0.12, 0.44, 0.44, 0.44, "white"], ["cyl", -0.25, 0, -0.2, 0.11, 1.0, 0.11, "dark", "s"], ["cyl", -0.04, 0, -0.26, 0.08, 0.42, 0.08, "dark"]],
    mill: [["box", 0, 0, -0.24, 0.8, 0.18, 0.32, "roof"], ["cyl", -0.2, 0, 0.08, 0.15, 1.15, 0.15, "dark", "s"], ["cyl", 0.2, 0, 0.14, 0.15, 0.85, 0.15, "dark", "s"]],
    util: [["tow", 0, 0, 0, 0.8, 0.85, 0.8, "stone", "t"]],
    oil: [["cyl", -0.2, 0, 0.15, 0.42, 0.26, 0.42, "white"], ["cyl", 0.2, 0, 0.22, 0.3, 0.2, 0.3, "white"], ["cyl", 0.28, 0, -0.26, 0.06, 1.1, 0.06, "dark", "l"]],
    shop: [["box", 0, 0, 0, 1.0, 0.06, 1.0, "accent"], ["box", 0, 0.3, 0.56, 0.96, 0.04, 0.16, "accent", "g"], ["box", 0, 0.06, 0, 0.5, 0.2, 0.08, "screen"]],
    house: [["pri", 0, 0, 0, 1.04, 0.34, 1.04, "roof"], ["box", 0, 0.28, 0.56, 0.9, 0.04, 0.16, "accent", "g"]],
    media: [["box", -0.32, 0, 0, 0.05, 0.32, 0.05, "dark"], ["box", 0.32, 0, 0, 0.05, 0.32, 0.05, "dark"], ["box", 0, 0.3, 0, 0.88, 0.44, 0.06, "screen"]],
    tele: [["box", 0, 0, 0, 0.9, 0.04, 0.9, "green"], ["box", 0, 0, 0, 0.55, 0.18, 0.55, "glass"], ["cyl", 0, 0.18, 0, 0.05, 1.3, 0.05, "dark", "b"], ["dom", 0.16, 0.18, 0.16, 0.26, 0.26, 0.26, "white"]],
    tech: [["box", 0, 0, 0, 0.9, 0.04, 0.9, "green"], ["box", 0, 0, 0, 0.7, 0.24, 0.7, "glass"], ["box", 0, 0.24, 0, 0.42, 0.18, 0.42, "glass"], ["cyl", 0, 0.42, 0, 0.03, 0.4, 0.03, "dark", "b"]],
    hotel: [["box", 0, 0, 0, 0.92, 0.03, 0.92, "green"], ["box", 0, 0, 0.1, 0.62, 0.05, 0.42, "pool"], ["box", 0, 0, -0.36, 0.9, 0.2, 0.16, "stone"], ["dom", -0.3, 0, 0.3, 0.16, 0.16, 0.16, "accent"]]
  };
  // large lots of some sectors get a taller style: stepped towers with planted terraces
  var TER = function (r) { return [["box", 0, 0, 0, 0.92, 0.04, 0.92, "green"], ["box", 0, 0, 0, 0.68, 0.42, 0.68, r], ["box", 0, 0.42, 0, 0.8, 0.04, 0.8, "green"], ["box", 0, 0.42, 0, 0.44, 0.34, 0.44, r], ["box", 0, 0.76, 0, 0.56, 0.03, 0.56, "green"], ["cyl", 0, 0.76, 0, 0.04, 0.55, 0.04, "dark", "b"]]; };
  H.PARTS.villa_big = TER("glass"); H.PARTS.fin_big = TER("glass"); H.PARTS.tech_big = TER("glass");
  H.PARTS.bank_big = H.PARTS.bank.concat([["dom", 0, 0.33, 0, 0.36, 0.36, 0.36, "copper"]]);
  H.PARTS.shop_big = [["box", 0, 0, 0, 0.92, 0.04, 0.92, "green"], ["bar", 0, 0, 0, 0.8, 0.4, 0.8, "glass"], ["box", 0, 0.3, 0.56, 0.96, 0.04, 0.16, "accent", "g"]];
  H.style = function (it) { var a = H.ARCH[it.sec], b = a + "_big"; return it.w > 2.4 && H.PARTS[b] ? b : a; };
  var GLOW = { cross: 1, screen: 1, pool: 1 };

  function rprism(T, r, seg) {   // unit square prism, rounded vertical edges, y 0..1, smooth side normals
    var pts = [], a = 0.5 - r, c = [[a, a], [-a, a], [-a, -a], [a, -a]], q, k;
    for (q = 0; q < 4; q++) for (k = 0; k <= seg; k++) { var t = (q + k / seg) * Math.PI / 2; pts.push([c[q][0] + r * Math.cos(t), c[q][1] + r * Math.sin(t), Math.cos(t), Math.sin(t)]); }
    var P = [], N = [], I = [], m = pts.length, i;
    pts.forEach(function (p) { P.push(p[0], 0, p[1], p[0], 1, p[1]); N.push(p[2], 0, p[3], p[2], 0, p[3]); });
    for (i = 0; i < m; i++) { var j = (i + 1) % m; I.push(2 * i, 2 * i + 1, 2 * j, 2 * i + 1, 2 * j + 1, 2 * j); }
    var ct = P.length / 3; P.push(0, 1, 0); N.push(0, 1, 0); var cb = ct + 1; P.push(0, 0, 0); N.push(0, -1, 0);
    var tb = cb + 1; pts.forEach(function (p) { P.push(p[0], 1, p[1], p[0], 0, p[1]); N.push(0, 1, 0, 0, -1, 0); });
    for (i = 0; i < m; i++) { var j2 = (i + 1) % m; I.push(ct, tb + 2 * j2, tb + 2 * i); I.push(cb, tb + 2 * i + 1, tb + 2 * j2 + 1); }
    var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setIndex(I);
    return g;
  }
  function geos(T) {
    var G = {};
    G.box = new T.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
    G.cyl = new T.CylinderGeometry(0.5, 0.5, 1, 12).translate(0, 0.5, 0);
    var sh = new T.Shape(); sh.moveTo(-0.5, 0); sh.lineTo(0.5, 0); sh.lineTo(0, 1); sh.lineTo(-0.5, 0);
    G.pri = new T.ExtrudeGeometry(sh, { depth: 1, bevelEnabled: false }).translate(0, 0, -0.5);
    G.bar = new T.CylinderGeometry(0.5, 0.5, 1, 14, 1, false, 0, Math.PI).rotateX(Math.PI / 2).rotateZ(Math.PI / 2);
    G.dom = new T.SphereGeometry(0.5, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2);
    G.sph = new T.SphereGeometry(0.5, 14, 10).translate(0, 0.5, 0);
    var lp = []; for (var i = 0; i <= 10; i++) { var y = i / 10, u = (y - 0.72) / 0.72; lp.push(new T.Vector2(0.5 * (0.6 + 0.4 * u * u), y)); }
    G.tow = new T.LatheGeometry(lp, 20);
    return G;
  }

  H.cityImpl = function (slot, T, tier) {
    var items = H.items, n = items.length, th = H.T, full = tier === "full", killers = [];
    var renderer = new T.WebGLRenderer({ antialias: full, alpha: false, stencil: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, full ? 2 : 1.25));
    var cv = renderer.domElement; cv.className = "sa-cv"; cv.setAttribute("aria-hidden", "true"); slot.appendChild(cv);
    var scene = new T.Scene(), cam = new T.PerspectiveCamera(H.FOV, 1.6, 1, 1600);
    scene.fog = new T.Fog(th.BG, 200, 600);
    renderer.toneMapping = T.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
    var skyC = document.createElement("canvas"); skyC.width = 4; skyC.height = 256; var sky = keep(new T.CanvasTexture(skyC)); sky.colorSpace = T.SRGBColorSpace;
    function paintSky() { var g = skyC.getContext("2d"), gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, th.SKY[0]); gr.addColorStop(0.72, th.SKY[1]); gr.addColorStop(1, th.SKY[1]); g.fillStyle = gr; g.fillRect(0, 0, 4, 256); sky.needsUpdate = true; }
    scene.background = sky;
    if (full) { renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap; }
    var hemi = new T.HemisphereLight(0xfff8ec, 0xcfc6b4, 1); scene.add(hemi);
    var dl = new T.DirectionalLight(0xfff3e0, 1), R = Math.max(H.CW, H.CD) * 0.72;
    dl.position.set(-R * 0.55, R * 1.1, R * 0.7); scene.add(dl); scene.add(dl.target);
    if (full) { dl.castShadow = true; dl.shadow.mapSize.set(4096, 4096); var oc = dl.shadow.camera; oc.left = -R; oc.right = R; oc.top = R; oc.bottom = -R; oc.near = 1; oc.far = R * 4; dl.shadow.bias = -0.0006; dl.shadow.normalBias = 0.02; dl.shadow.radius = 3; }
    function keep(o) { killers.push(o); return o; }
    function inst(geo, mat, cnt, ro, cap) { var m = new T.InstancedMesh(geo, mat, Math.max(1, cap || cnt)); m.count = cnt; m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.frustumCulled = false; if (ro != null) m.renderOrder = ro; scene.add(m); keep(m); return m; }
    var ST_MARK = { stencilWrite: true, stencilRef: 1, stencilFunc: T.AlwaysStencilFunc, stencilZPass: T.ReplaceStencilOp, colorWrite: false, depthWrite: false };
    var ST_OUT = { stencilWrite: true, stencilRef: 1, stencilFunc: T.NotEqualStencilFunc, stencilZPass: T.KeepStencilOp };
    var ST_IN = { stencilWrite: true, stencilRef: 1, stencilFunc: T.EqualStencilFunc, stencilZPass: T.KeepStencilOp };
    function mat(o, st) { var m = new T.MeshStandardMaterial(o); if (st) for (var k in st) m[k] = st[k]; return keep(m); }

    // ---------------------------------------------------------------- ground, blocks, pit openings
    var gm = mat({ color: th.WATER, roughness: 0.28, metalness: 0.08 }, ST_OUT);
    var ground = new T.Mesh(keep(new T.PlaneGeometry(H.CW * 12, H.CD * 12)), gm); ground.rotation.x = -Math.PI / 2; ground.renderOrder = 1; ground.receiveShadow = full; scene.add(ground);
    // each district stands on its own plinth: a chamfered slab with a bevelled edge, top tinted by the sector
    var sideMat = mat({ color: 0xffffff, roughness: 0.85 }, ST_OUT);
    function chamf(w, h, c) {
      var sh = new T.Shape(), x = -w / 2, y = -h / 2;
      sh.moveTo(x + c, y); sh.lineTo(x + w - c, y); sh.lineTo(x + w, y + c); sh.lineTo(x + w, y + h - c); sh.lineTo(x + w - c, y + h);
      sh.lineTo(x + c, y + h); sh.lineTo(x, y + h - c); sh.lineTo(x, y + c); sh.lineTo(x + c, y); return sh;
    }
    // every district is an island in the sea: an irregular coast (smooth noise around the block), shallow water,
    // a sand beach, grassy land with a few hills, then the raised town on its plinth
    function coast(s, m, amp, seed) {
      var w = s.pw / 2 + m, h = s.ph / 2 + m, r = Math.min(m + 2, w, h), pts = [], N = 96, k;
      var ph = [0, 1, 2].map(function (q) { var x = Math.sin((seed + q) * 91.7) * 4375.5; return (x - Math.floor(x)) * 6.283; });
      for (k = 0; k < N; k++) {
        var a = k / N * 2 * Math.PI, ca = Math.cos(a), sa = Math.sin(a);
        // point on the rounded rectangle in direction a (superellipse), pushed out by smooth noise
        var e = 6, x = w * Math.sign(ca) * Math.pow(Math.abs(ca), 2 / e), z = h * Math.sign(sa) * Math.pow(Math.abs(sa), 2 / e);
        var nz = amp * (0.55 * Math.sin(3 * a + ph[0]) + 0.3 * Math.sin(7 * a + ph[1]) + 0.15 * Math.sin(13 * a + ph[2]) + 0.6);
        var ln = Math.hypot(x, z) || 1; pts.push(new T.Vector2(x + x / ln * nz, -(z + z / ln * nz)));
      }
      return new T.Shape(pts);
    }
    var sandMat = mat({ color: 0xe3d6b4, roughness: 1 }, ST_OUT), shallowMat = mat({ color: 0x9cc9cf, roughness: 0.4, transparent: true, opacity: 0.75, depthWrite: false }, ST_OUT);
    var landMat = mat({ color: 0x9fb47a, roughness: 1 }, ST_OUT), hillMat = mat({ color: 0x86a064, roughness: 1, flatShading: true });
    var hillG = keep(new T.IcosahedronGeometry(1, 1)), hills = [];
    H.secs.forEach(function (s, si) {
      var seed = si * 3.1 + 1, sz = Math.min(s.pw, s.ph), m = 2.4 + Math.min(4, sz * 0.12);
      var sh = keep(new T.ShapeGeometry(coast(s, m + 3.2, 2.2, seed), 1)); sh.rotateX(-Math.PI / 2);
      var sw = new T.Mesh(sh, shallowMat); sw.position.set(s.cx, 0.02, s.cz); sw.renderOrder = 1; scene.add(sw);
      var bg2 = keep(new T.ExtrudeGeometry(coast(s, m, 1.8, seed), { depth: 0.25, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.7, bevelSegments: 2, curveSegments: 1 }));
      bg2.rotateX(-Math.PI / 2); bg2.translate(0, -0.25, 0);
      var b = new T.Mesh(bg2, sandMat); b.position.set(s.cx, 0, s.cz); b.renderOrder = 1; b.receiveShadow = full; scene.add(b);
      var lg = keep(new T.ExtrudeGeometry(coast(s, m - 1.3, 1.5, seed), { depth: 0.2, bevelEnabled: true, bevelThickness: 0.15, bevelSize: 0.5, bevelSegments: 2, curveSegments: 1 }));
      lg.rotateX(-Math.PI / 2); lg.translate(0, 0.05, 0);
      var ld = new T.Mesh(lg, landMat); ld.position.set(s.cx, 0, s.cz); ld.renderOrder = 2; ld.receiveShadow = full; scene.add(ld);
      // hills in the green margin, at a few spots around the town
      var nh = Math.min(7, 2 + Math.floor(sz / 9));
      for (var q = 0; q < nh; q++) {
        var a = (q / nh + 0.13 * Math.sin(seed + q)) * 2 * Math.PI, rx = s.pw / 2 + m * 0.42, rz = s.ph / 2 + m * 0.42;
        var hx = s.cx + Math.cos(a) * rx, hz = s.cz + Math.sin(a) * rz, hr = 0.9 + m * 0.22 * (0.7 + 0.5 * Math.abs(Math.sin(seed * 7 + q)));
        var hm = new T.Mesh(hillG, hillMat); hm.position.set(hx, 0.25, hz); hm.scale.set(hr * 1.3, hr * (0.55 + 0.5 * Math.abs(Math.cos(seed + q * 2))), hr);
        hm.rotation.y = a; hm.castShadow = full; hm.receiveShadow = full; scene.add(hm); hills.push(hm);
      }
    });
    var plates = H.secs.map(function (s) {
      var w = s.pw, h = s.ph, c = Math.min(2.4, w / 5, h / 5), sh = chamf(w, h, c);
      var g = keep(new T.ExtrudeGeometry(sh, { depth: H.PL - 0.24, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.22, bevelSegments: 2, curveSegments: 1 }));
      g.rotateX(-Math.PI / 2); g.translate(0, 0.12, 0);
      var p = new T.Mesh(g, [mat({ color: 0xffffff, roughness: 0.92 }, ST_OUT), sideMat]);
      p.position.set(s.cx, 0, s.cz); p.renderOrder = 2; p.receiveShadow = full; p.castShadow = full; p.userData.code = s.code; scene.add(p); return p;
    });
    var opGeo = keep(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2));
    var openM = inst(opGeo, keep(new T.MeshBasicMaterial(ST_MARK)), n, 0);
    var body = rprism(T, 0.15, 3); keep(body);
    var pitM = inst(body, mat({ color: 0xffffff, roughness: 1, side: T.BackSide }, ST_IN), n, 3);

    // ---------------------------------------------------------------- bodies with windows in the shader
    var U = { uNight: { value: th.NIGHT }, uGlass: { value: new T.Color(0.6, 0.74, 0.84) } };
    var bm = mat({ color: 0xffffff, roughness: 0.55, metalness: 0.04 });
    bm.onBeforeCompile = function (sh) {
      sh.uniforms.uNight = U.uNight; sh.uniforms.uGlass = U.uGlass;
      sh.vertexShader = "varying vec3 vW; varying vec3 vC; varying vec3 vS; varying vec3 vNl; varying float vId;\n" + sh.vertexShader.replace("#include <project_vertex>",
        "#include <project_vertex>\nvec4 wq = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\nwq = instanceMatrix * wq; vC = instanceMatrix[3].xyz; vS = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vId = float(gl_InstanceID);\n#endif\nvW = (modelMatrix * wq).xyz; vNl = objectNormal;");
      sh.fragmentShader = "uniform float uNight; uniform vec3 uGlass; varying vec3 vW; varying vec3 vC; varying vec3 vS; varying vec3 vNl; varying float vId;\n" + sh.fragmentShader.replace("#include <emissivemap_fragment>",
        "#include <emissivemap_fragment>\nfloat wm = 0.0, lit = 0.0, hsh = 0.0, rf = 0.0; vec3 an = abs(vNl);\nfloat ao = 0.6 + 0.4 * smoothstep(0.0, 1.8, vW.y - vC.y);\nif (an.y < 0.5) {\n bool fx = an.x > an.z; float hz = fx ? vW.z - vC.z : vW.x - vC.x; float hw = 0.5 * (fx ? vS.z : vS.x); float tp = vC.y + vS.y;\n float gy = (vW.y - vC.y) / 0.62, ry = fract(gy), gx = hz / 0.5 + 0.5, rx = fract(gx);\n float band = step(0.26, ry) * step(ry, 0.9) * step(abs(hz), hw - 0.18) * step(vC.y + 0.25, vW.y) * step(vW.y, tp - 0.22);\n wm = band * (1.0 - step(rx, 0.07));\n rf = band;\n hsh = fract(sin(dot(vec3(floor(gx), floor(gy), vId * 1.37 + (fx ? 11.0 : 0.0) + sign(fx ? vNl.x : vNl.z) * 5.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);\n lit = wm * step(0.45, hsh);\n diffuseColor.rgb *= ao;\n}\nvec3 glassD = mix(diffuseColor.rgb, uGlass, 0.62) * (0.86 + 0.3 * smoothstep(vC.y, vC.y + vS.y, vW.y));\nvec3 glassN = diffuseColor.rgb * 0.22;\ndiffuseColor.rgb = mix(diffuseColor.rgb, mix(glassD, glassN, uNight), wm);\ndiffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 0.82, (rf - wm) * (1.0 - uNight));\ntotalEmissiveRadiance += lit * uNight * mix(vec3(1.0, 0.72, 0.4), vec3(1.0, 0.92, 0.72), hsh) * 0.95;");
    };
    var bodyM = inst(body, bm, n, 4); bodyM.castShadow = full; bodyM.receiveShadow = full;

    // ---------------------------------------------------------------- floor slabs every few storeys and a wider podium at the foot
    var LH = 1.86, NOLED = { villa: 1, house: 1, bank: 1, bank_big: 1, util: 1, ware: 1, show: 1 }, ledCap = 0;
    var ledged = items.map(function (it) { var ok = !NOLED[H.style(it)]; if (ok) ledCap += 18; return ok; });
    var ledM = inst(body, mat({ color: 0xffffff, roughness: 0.8 }), 0, 4, Math.max(1, ledCap)); ledM.castShadow = full; ledM.receiveShadow = full;
    var podM = inst(body, mat({ color: 0xffffff, roughness: 0.75 }), n, 4); podM.castShadow = full; podM.receiveShadow = full;
    var ledOwner = [];

    // ---------------------------------------------------------------- roof details by sector
    var G = geos(T); for (var gk in G) keep(G[gk]);
    var parts = [], cnt = {};
    items.forEach(function (it) {
      (H.PARTS[H.style(it)] || []).forEach(function (p) {
        var key = p[0] + (GLOW[p[7]] ? "*" : ""); var o = { i: it.i, p: p, key: key, j: cnt[key] || 0 }; cnt[key] = o.j + 1; parts.push(o);
      });
    });
    var PM = {};
    Object.keys(cnt).forEach(function (key) {
      var g = G[key.replace("*", "")], glow = key.indexOf("*") > 0;
      var m = glow ? keep(new T.MeshBasicMaterial({ color: 0xffffff })) : mat({ color: 0xffffff, roughness: 0.7, side: key === "tow" ? T.DoubleSide : T.FrontSide });
      PM[key] = inst(g, m, cnt[key], 4); PM[key].castShadow = full && !glow;
    });

    // ---------------------------------------------------------------- beams for pinned stocks, rings of the replay
    var bg = keep(new T.CylinderGeometry(1, 1, 1, 20, 1, true).translate(0, 0.5, 0));
    var beamMat = keep(new T.MeshBasicMaterial({ transparent: true, opacity: 0.32, depthWrite: false, side: T.DoubleSide }));
    var beams = inst(bg, beamMat, 0, 6, 4);
    var brg = keep(new T.RingGeometry(0.72, 1, 40).rotateX(-Math.PI / 2));
    var bringMat = keep(new T.MeshBasicMaterial({ transparent: true, opacity: 0.9, depthWrite: false, side: T.DoubleSide }));
    var brings = inst(brg, bringMat, 0, 6, 4);
    var rg = keep(new T.RingGeometry(0.78, 1, 36).rotateX(-Math.PI / 2));
    var rings = inst(rg, keep(new T.MeshBasicMaterial({ side: T.DoubleSide, transparent: true, opacity: 0.95, depthTest: false })), 0, 7, n);

    var M = new T.Matrix4(), P = new T.Vector3(), Q = new T.Quaternion(), Q0 = new T.Quaternion(), Sc = new T.Vector3(), C = new T.Color(), YA = new T.Vector3(0, 1, 0);
    var ray = new T.Raycaster(), v2 = new T.Vector2(), lost = false, lastHv = -1, lastK2 = -1, cols = [];
    var impl = { el: cv, tier: tier, onLost: null, anim: false, em: [], tops: new Float32Array(n) };
    var decor = H.decorImpl ? H.decorImpl(T, scene, { tier: tier, keep: keep, inst: inst, mat: mat, impl: impl }) : null;
    impl.anim = !!decor;
    cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); lost = true; if (impl.onLost) impl.onLost(true); });
    cv.addEventListener("webglcontextrestored", function () { lost = false; lastHv = -1; if (impl.onLost) impl.onLost(false); });
    impl.resize = function (w, h) { renderer.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); };

    function set(m, j, x, y, z, sx, sy, sz, q) { P.set(x, y, z); Sc.set(sx, sy, sz); M.compose(P, q || Q0, Sc); m.setMatrixAt(j, M); }
    var HID = 1e-5, PL = H.PL;
    function place(st) {
      var e = st.eff, flat = st.k2 > 0.5, i; impl.em = [];
      for (i = 0; i < n; i++) {
        var it = items[i], h = e[i], up = h >= 0, bh = up ? Math.max(h, 0.12) : 0, ph = up ? 0 : Math.max(-h, 0.12);
        impl.tops[i] = PL + (up ? bh : 0);
        if (up) set(bodyM, i, it.x, PL, it.z, it.w, bh, it.d); else set(bodyM, i, it.x, PL, it.z, HID, HID, HID);
        if (!up) { set(pitM, i, it.x, PL - ph, it.z, it.w * 0.96, ph + 0.05, it.d * 0.96); set(openM, i, it.x, PL + 0.05, it.z, it.w * 0.96, 1, it.d * 0.96); }
        else { set(pitM, i, it.x, 0, it.z, HID, HID, HID); set(openM, i, it.x, 0, it.z, HID, 1, HID); }
      }
      var nl = 0; ledOwner = [];
      for (i = 0; i < n; i++) {
        var it2 = items[i], tp = impl.tops[i] - PL, big = !flat && e[i] >= 0 && tp > 2.6;
        if (big && ledged[i]) set(podM, i, it2.x, PL, it2.z, it2.w * 1.12, 0.62, it2.d * 1.12); else set(podM, i, it2.x, PL, it2.z, HID, HID, HID);
        if (!big || !ledged[i]) continue;
        for (var y = LH; y < tp - 0.7 && nl < ledCap; y += LH) { set(ledM, nl, it2.x, PL + y, it2.z, it2.w * 1.06, 0.12, it2.d * 1.06); ledOwner.push(i); nl++; }
      }
      ledM.count = nl; ledM.instanceMatrix.needsUpdate = true; podM.instanceMatrix.needsUpdate = true; ledDirty = true;
      parts.forEach(function (o) {
        var it = items[o.i], p = o.p, m = PM[o.key], top = impl.tops[o.i], w = it.w, v = Math.min(w, 3.5), fl = p[8] || "";
        if (flat || e[o.i] < 0) { set(m, o.j, it.x, 0, it.z, HID, HID, HID); return; }
        var y = fl === "g" ? PL + Math.min(p[2] * v, (top - PL) * 0.45) : fl === "f" ? PL : top + p[2] * v, sy = fl === "f" ? (top - PL) * 0.94 : p[5] * v;
        var x = it.x + p[1] * w, z = it.z + p[3] * w;
        set(m, o.j, x, y, z, p[4] * w, Math.max(sy, HID), p[6] * w);
        if (fl && "stlb".indexOf(fl) >= 0) impl.em.push({ k: fl, x: x, y: y + sy, z: z, w: w, i: o.i });
      });
      [bodyM, pitM, openM].forEach(function (m) { m.instanceMatrix.needsUpdate = true; m.boundingSphere = null; });
      for (var k in PM) PM[k].instanceMatrix.needsUpdate = true;
    }
    function roleCol(role, base) {
      var T2 = H.T;
      switch (role) {
        case "roof": return H.mix(base, T2.ROOF, 0.5);
        case "stone": return T2.STONE; case "white": return T2.WHITE; case "dark": return T2.DARKP;
        case "glass": return H.mix(base, T2.GLASS, 0.5);
        case "accent": return H.mix(base, T2.NIGHT ? "#000000" : "#ffffff", 0.28);
        case "cross": return "#d2453a";
        case "screen": return T2.NIGHT ? "#a9d4ff" : "#c9d3d8";
        case "pool": return T2.NIGHT ? "#3f8fb8" : "#6fb4d2";
        case "copper": return T2.NIGHT ? "#4d6b62" : "#86b0a0";
        case "green": return T2.NIGHT ? "#334a30" : "#8fae68";
      }
      return base;
    }
    var ledDirty = true;
    function paintLed() {
      ledOwner.forEach(function (i, j) { ledM.setColorAt(j, C.set(H.mix(cols[i] || S.C.none, H.T.NIGHT ? "#1d2328" : "#fbf8f1", H.T.NIGHT ? 0.55 : 0.7))); });
      for (var i = 0; i < n; i++) podM.setColorAt(i, C.set(H.mix(cols[i] || S.C.none, H.T.NIGHT ? "#2a3036" : H.T.STONE, 0.6)));
      if (ledM.instanceColor) ledM.instanceColor.needsUpdate = true; if (podM.instanceColor) podM.instanceColor.needsUpdate = true; ledDirty = false;
    }
    function paint() {
      var i; ledDirty = true;
      for (i = 0; i < n; i++) { bodyM.setColorAt(i, C.set(cols[i] || S.C.none)); pitM.setColorAt(i, C.set(H.mix(cols[i] || S.C.none, H.T.PIT, 0.18))); }
      parts.forEach(function (o) { PM[o.key].setColorAt(o.j, C.set(roleCol(o.p[7], cols[o.i] || S.C.none))); });
      [bodyM, pitM].forEach(function (m) { if (m.instanceColor) m.instanceColor.needsUpdate = true; });
      for (var k in PM) if (PM[k].instanceColor) PM[k].instanceColor.needsUpdate = true;
    }
    impl.setCols = function (c) { cols = c; paint(); };
    function lights() {
      th = H.T; var nt = th.NIGHT;
      hemi.color.set(nt ? 0x8fa6c8 : 0xfff8ec); hemi.groundColor.set(nt ? 0x1c232b : 0xcfc6b4); hemi.intensity = (nt ? 0.5 : 0.62) * Math.PI;
      dl.color.set(nt ? 0x9fb4d6 : 0xfff3e0); dl.intensity = (nt ? 0.32 : 0.62) * Math.PI;
      U.uNight.value = nt; gm.color.set(th.WATER); sandMat.color.set(nt ? 0x5a5446 : 0xe3d6b4); shallowMat.color.set(nt ? 0x17394a : 0x9cc9cf); landMat.color.set(nt ? 0x223024 : 0x9fb47a); hillMat.color.set(nt ? 0x1d2a1f : 0x86a064); scene.fog.color.set(th.SKY[1]); paintSky();
      plates.forEach(function (p) { p.material[0].color.set(H.mix(th.GR, H.secColor(p.userData.code), th.PA)); }); sideMat.color.set(th.SIDE);
      beamMat.blending = nt ? T.AdditiveBlending : T.NormalBlending; beamMat.opacity = nt ? 0.42 : 0.3; beamMat.needsUpdate = true;
      if (decor) decor.setTheme(nt);
    }
    impl.setTheme = function () { lights(); paint(); };
    lights();

    impl.render = function (st) {
      if (lost) return;
      if (st.hv !== lastHv || st.k2 !== lastK2) { lastHv = st.hv; lastK2 = st.k2; place(st); }
      if (ledDirty) paintLed();
      var t = st.time || 0, live = !S.reduced() && st.animOn, i, k = 0, pul = live ? 0.5 + 0.5 * Math.sin(t * 2.6) : 0.6;
      // beams: from the roof (or the floor of the pit) up, in the pin colour
      var pins = (S.st.s || []).map(function (s) { return H.idx[s]; }).filter(function (x) { return x != null; });
      pins.forEach(function (j, q) {
        var it = items[j], y0 = st.eff[j] >= 0 ? impl.tops[j] : PL + st.eff[j], r = 0.3 + 0.05 * Math.min(it.w, 6), c = S.pinCol(it.s) || "#2a6fc0";
        set(beams, q, it.x, y0, it.z, r, 48, r); beams.setColorAt(q, C.set(c));
        var rr = Math.max(it.w, it.d) * 0.62 + 0.4 + (live ? (t * 0.9 % 1) * 2.2 : 0.8);
        set(brings, q, it.x, PL + 0.08, it.z, rr, 1, rr); brings.setColorAt(q, C.set(c));
      });
      beams.count = brings.count = pins.length;
      beamMat.opacity = (th.NIGHT ? 0.34 : 0.22) + 0.18 * pul; bringMat.opacity = live ? 0.9 * (1 - (t * 0.9 % 1)) : 0.8;
      [beams, brings].forEach(function (m) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; });
      if (st.ring) for (i = 0; i < n; i++) {
        var r2 = st.ring[i]; if (r2 == null || isNaN(r2)) continue;
        var rad = Math.max(items[i].w, items[i].d) / 2 + 0.5 + Math.min(Math.abs(r2), 30) / 30 * 2.8;
        set(rings, k, items[i].x, impl.tops[i] + 0.25, items[i].z, rad, 1, rad); rings.setColorAt(k, C.set(r2 >= 0 ? th.RING[0] : th.RING[1])); k++;
      }
      rings.count = k; rings.instanceMatrix.needsUpdate = true; if (rings.instanceColor) rings.instanceColor.needsUpdate = true;
      if (decor) decor.update(st, t, live);
      var c = st.cam, p = c.pitch * Math.PI / 180;
      cam.position.set(c.tx + c.dist * Math.sin(c.yaw) * Math.cos(p), c.dist * Math.sin(p), c.tz + c.dist * Math.cos(c.yaw) * Math.cos(p));
      cam.lookAt(c.tx, 0, c.tz); cam.updateMatrixWorld();
      scene.fog.near = c.dist * 1.1; scene.fog.far = c.dist * 3.4;
      
      renderer.render(scene, cam);
    };
    impl.pick = function (px, py, st) {
      v2.set(px / st.w * 2 - 1, -(py / st.h) * 2 + 1); ray.setFromCamera(v2, cam);
      var hit = ray.intersectObjects([bodyM, openM], false);
      return hit.length && hit[0].instanceId != null ? hit[0].instanceId : -1;
    };
    impl.pickSec = function (px, py, st) {
      v2.set(px / st.w * 2 - 1, -(py / st.h) * 2 + 1); ray.setFromCamera(v2, cam);
      var hit = ray.intersectObjects(plates, false);
      return hit.length ? hit[0].object.userData.code : null;
    };
    impl.dispose = function () {
      if (decor) decor.dispose();
      killers.forEach(function (o) { try { o.dispose(); } catch (e) { /* ignore */ } });
      try { renderer.forceContextLoss(); } catch (e) { /* ignore */ }
      renderer.dispose(); if (cv.parentNode) cv.parentNode.removeChild(cv);
    };
    return impl;
  };
})();
