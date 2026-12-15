/* E-commerce atlas, Amazon chapter: the hero scene "What it costs, and what it costs at the door" (three.js, no renderer or canvas of its own).
   EC.scenes.amazon(THREE, data, {mini, theme}) -> {scene, camera, resize(w, h), tick(dt, t), setStep(k), setBright(b), pick(x, y), setTheme(k), bg(),
   labels(), dispose(), ...}. The chapter hero (mini: false, data = layers.json plus the per-page prices) and the overview window (mini: true,
   data = mini.json: the top 4 groups) use this same function. This file is loaded alone by the overview page, so it carries the palette and the
   few texts it needs (EC.am = chapter helpers, shared with ecom_amazon_core.js).
   Ridges: one row per group in depth, sorted by median price (cheapest at the back); x = log10 US$; height = Gaussian KDE (one grid, one height
   scale for all rows). Three layers per row, shades of the group colour: price (light), + shipping (darker), + import fee = landed (darkest).
   Groups with 5-19 pages show their pages as dots (three thin lanes) and the three medians. Floor arrows join the medians (price to p+s, p+s to
   landed); their amounts "+US$X" sit on a plate at each row's right end (labels() items with parts[] and sw[] swatch colours). Steps: 1 price, 2 + shipping, 3 + import fee (mini mode shows step 3). Text is never drawn here: labels() gives
   HTML overlay labels {x, y, text, cls, col, a} in CSS px (collision-free by an estimated width), pick() gives {title, rows, col, k}. */
(function () {
  "use strict";
  var E = window.EC = window.EC || {};
  var A = E.am = E.am || {};
  E.scenes = E.scenes || {};

  // ------------------------------------------------------------------ palette: 8 hues x [light, mid, darkest] per theme + a grey ramp (Other)
  // Validated with the dataviz validate_palette.js (mid shades: categorical, adjacent pairs in slot order; each ramp: --ordinal); see PROGRESS_E_amazon.md.
  A.PAL = {
    light: { bg: "#faf9f5", ink: "#23272b", muted: "#5d6266", grid: "#e4e1d8", gridHi: "#cfc9ba", floor: "#f1eee4", axis: "#a39d8f", edge: "#23272b",
      s: [["#5ba0f6", "#1d76d8", "#02519e"], ["#fd9261", "#db601e", "#a44103"], ["#51c4a5", "#029c7d", "#047059"], ["#c48604", "#926303", "#634203"],
          ["#ee8fb4", "#ca5f8c", "#9e3766"], ["#53a753", "#048117", "#02570c"], ["#aca7ff", "#8477ec", "#604fc0"], ["#e26f69", "#bf3a3a", "#910015"]],
      g: ["#b4b1a6", "#86837a", "#585650"] },
    dark: { bg: "#0b1620", ink: "#f4f1e8", muted: "#a9b8c4", grid: "#1b2b38", gridHi: "#2c3f4e", floor: "#0f1d2a", axis: "#5b6b78", edge: "#ffffff",
      s: [["#80b9fe", "#368ff0", "#0066c0"], ["#fead8b", "#ee7136", "#bd4b03"], ["#70d8ba", "#1db191", "#02856b"], ["#e1a64f", "#b97d07", "#875a00"],
          ["#ffaac6", "#ee6a9d", "#c14176"], ["#71c570", "#359f3a", "#007613"], ["#bdb3ff", "#9584ec", "#6f5cc0"], ["#ff9b97", "#e85f61", "#ba343b"]],
      g: ["#c9d1d7", "#97a3ad", "#6c7882"] }
  };
  A.LJ = { p: 0, ps: 1, pi: 1, psi: 2 };                  // shade of a layer = how many parts were added to the price
  A.LAYERS = ["p", "ps", "pi", "psi"];
  A.thm = function (th) { return th === "light" || th === "dark" ? th : (E.theme ? E.theme() : "dark"); };
  A.pal = function (th) { return A.PAL[A.thm(th)]; };
  A.shade = function (ci, ly, th) { var P = A.pal(th), j = typeof ly === "number" ? ly : A.LJ[ly]; return (ci >= 8 ? P.g : P.s[ci])[j]; };
  A.rgb = function (h) { return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)]; };
  A.mix = function (a, b, t) {
    var x = A.rgb(a), y = A.rgb(b);
    return "#" + [0, 1, 2].map(function (i) { return ("0" + Math.round(x[i] + (y[i] - x[i]) * t).toString(16)).slice(-2); }).join("");
  };
  A.edge = function (ci, ly, th) { return A.mix(A.shade(ci, ly, th), A.pal(th).edge, 0.3); };   // outline of a layer
  A.gname = function (g, short) { return E.vi() ? (short ? g.sh_vi : g.vi) : (short ? g.sh_en : g.en); };
  A.tickV = [1, 3, 10, 30, 100, 300, 1000, 3000, 10000];
  A.tick = function (v) { return E.vi() ? E.nf(v, 0) + " US$" : "US$" + E.nf(v, 0); };
  A.axTicks = function (lo, hi, few) {
    return A.tickV.filter(function (v) { var l = Math.log10(v); return l >= lo - 1e-9 && l <= hi + 1e-9 && (!few || v === 10 || v === 100 || v === 1000); });
  };
  A.rowsOf = function (data) {      // groups in depth order: ascending median price, the cheapest at the back
    return data.groups.slice().sort(function (a, b) { return a.med.p - b.med.p; });
  };
  E.add({
    l_p: "Price", l_ps: "Price + shipping", l_pi: "Price + import fee", l_psi: "Landed: price + shipping + import fee",
    ls_p: "Price", ls_ps: "+ Shipping", ls_pi: "+ Import fee", ls_psi: "Landed total",
    ax_title: "Price in US$ (log scale: each step right multiplies the price)", ax_short: "Price in US$ (log scale)",
    cd_n: "Product pages", cd_med: "{l}, median", cd_ratio: "Landed ÷ price, median", cd_zero: "Pages with no import fee",
    cd_pts: "Few pages in this group: dots and medians only", cd_gap: "Median goes up by"
  }, {
    l_p: "Giá", l_ps: "Giá + phí gửi", l_pi: "Giá + phí nhập khẩu", l_psi: "Tới nơi: giá + phí gửi + phí nhập khẩu",
    ls_p: "Giá", ls_ps: "+ Phí gửi", ls_pi: "+ Phí nhập khẩu", ls_psi: "Tổng tới nơi",
    ax_title: "Giá bằng US$ (thang log: mỗi bước sang phải là một lần nhân giá)", ax_short: "Giá bằng US$ (thang log)",
    cd_n: "Trang sản phẩm", cd_med: "{l}, trung vị", cd_ratio: "Tổng ÷ giá, trung vị", cd_zero: "Trang không có phí nhập khẩu",
    cd_pts: "Nhóm này có ít trang: chỉ hiện chấm và trung vị", cd_gap: "Trung vị tăng thêm"
  });
  // rows of the hover card for a group
  A.cardRows = function (g, mini) {
    var r = [[E.t("cd_n"), E.int(g.n)], [E.t("cd_med", { l: E.t("l_p") }), E.usd(g.med.p)], [E.t("cd_med", { l: E.t("l_ps") }), E.usd(g.med.ps)],
      [E.t("cd_med", { l: E.t("l_psi") }), E.usd(g.med.psi)]];
    if (g.ratio_p50 != null) r.push([E.t("cd_ratio"), E.times(g.ratio_p50)]);
    if (g.zero_import != null) r.push([E.t("cd_zero"), E.pct(g.zero_import)]);
    if (g.kind === "pts") r.push(E.t("cd_pts"));
    return r;
  };

  // ------------------------------------------------------------------ the scene
  var W = 6;                          // half width of the floor (scene units)
  var LY = ["p", "ps", "psi"];

  E.scenes.amazon = function (THREE, data, opts) {
    opts = opts || {};
    THREE.ColorManagement.enabled = false;
    var mini = !!opts.mini, th = opts.theme === "light" || opts.theme === "dark" ? opts.theme : opts.dark === false ? "light" : opts.dark === true ? "dark" : A.thm();
    var grid = data.grid, ax = data.axis, HMAX = mini ? 2.7 : 2.5, ZSP = mini ? 1.55 : 1.22;
    var rows = A.rowsOf(data), nR = rows.length, i, j, r;
    var X = function (lp) { return (lp - ax.lo) / (ax.hi - ax.lo) * 2 * W - W; };
    var gi0 = Math.max(0, Math.ceil((ax.lo - grid.lo) / grid.step - 1e-9)), gi1 = Math.floor((ax.hi - grid.lo) / grid.step + 1e-9), NG = gi1 - gi0 + 1;
    var scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(mini ? 30 : 27, 1, 0.1, 400);
    var geos = [], mats = [];
    function G(g) { geos.push(g); return g; }
    function M(m) { mats.push(m); return m; }
    var DMAX = 0;
    rows.forEach(function (g) {
      if (g.kind !== "dens") return;
      g._d = {};
      LY.forEach(function (ly) { var d = E.dens(g.dens[ly]); g._d[ly] = d; for (var q = gi0; q <= gi1; q++) if (d[q] > DMAX) DMAX = d[q]; });
    });
    var HS = HMAX / Math.max(DMAX, 1e-9);
    var z0 = -(nR - 1) / 2 * ZSP, zRow = function (k) { return z0 + k * ZSP; }, zFront = zRow(nR - 1);

    // ---- floor, tick lines, row baselines
    var fl = new THREE.Mesh(G(new THREE.PlaneGeometry(2 * W + 1.4, zFront - z0 + 2.9)), M(new THREE.MeshBasicMaterial({ color: 0xffffff })));
    fl.geometry.rotateX(-Math.PI / 2); fl.position.set(0, -0.012, (z0 + zFront) / 2 + 0.3); fl.renderOrder = -10; scene.add(fl);
    var gridMat = M(new THREE.LineBasicMaterial({ color: 0xffffff })), gridHiMat = M(new THREE.LineBasicMaterial({ color: 0xffffff }));
    var axisMat = M(new THREE.LineBasicMaterial({ color: 0xffffff }));
    var ticks = A.axTicks(ax.lo, ax.hi, false);
    ticks.forEach(function (v) {
      var x = X(Math.log10(v)), hi = v === 10 || v === 100 || v === 1000, l = new THREE.Line(G(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, 0, z0 - 0.7), new THREE.Vector3(x, 0, zFront + 0.9)])), hi ? gridHiMat : gridMat);
      l.renderOrder = -9; scene.add(l);
    });
    var axl = new THREE.Line(G(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-W, 0, zFront + 0.9), new THREE.Vector3(W, 0, zFront + 0.9)])), axisMat);
    axl.renderOrder = -8; scene.add(axl);
    rows.forEach(function (g, k) {
      var l = new THREE.Line(G(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-W, 0.004, zRow(k)), new THREE.Vector3(W, 0.004, zRow(k))])), axisMat);
      l.renderOrder = -7; scene.add(l);
    });

    // ---- per-row objects
    var FILL = [0.93, 0.9, 0.9], R = [], pointRows = [];
    function strip(d) {
      var v = new Float32Array(NG * 6), l = new Float32Array(NG * 3), idx = [], q, x, y;
      for (q = 0; q < NG; q++) {
        x = X(grid.lo + (gi0 + q) * grid.step); y = Math.min(HMAX * 1.3, d[gi0 + q] * HS);
        v.set([x, 0, 0, x, y, 0], 6 * q); l.set([x, y, 0.006], 3 * q);
        if (q) { var a = 2 * (q - 1); idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      }
      var fg = G(new THREE.BufferGeometry()); fg.setAttribute("position", new THREE.BufferAttribute(v, 3)); fg.setIndex(idx);
      var lg = G(new THREE.BufferGeometry()); lg.setAttribute("position", new THREE.BufferAttribute(l, 3));
      return [fg, lg];
    }
    function heightAt(d, lp) {
      var f = (lp - grid.lo) / grid.step, a = Math.max(0, Math.min(d.length - 2, Math.floor(f))), t = Math.max(0, Math.min(1, f - a));
      return Math.min(HMAX * 1.3, (d[a] * (1 - t) + d[a + 1] * t) * HS);
    }
    var ZL = [-0.2, 0, 0.2];          // lanes of a points row, one per layer
    rows.forEach(function (g, k) {
      var o = { g: g, k: k, z: zRow(k), fills: [], lines: [], meds: [], arrows: [], pts: g.kind !== "dens" };
      var grp = new THREE.Group(); grp.position.z = o.z; scene.add(grp); o.grp = grp;
      LY.forEach(function (ly, jj) {
        var lp = Math.log10(g.med[ly]), x = X(lp), top;
        if (!o.pts) {
          var s = strip(g._d[ly]);
          var fm = M(new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: FILL[jj], depthWrite: false, side: THREE.DoubleSide }));
          var lm = M(new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 1 }));
          var f = new THREE.Mesh(s[0], fm), l = new THREE.Line(s[1], lm);
          f.renderOrder = k * 10 + jj; l.renderOrder = k * 10 + jj + 0.5; f.visible = l.visible = false;
          grp.add(f); grp.add(l); o.fills.push(f); o.lines.push(l);
          top = heightAt(g._d[ly], lp);
        } else top = 0.34;
        var mm = M(new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 }));
        var zz = o.pts ? ZL[jj] : 0.012, ml = new THREE.Line(G(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x, 0, zz), new THREE.Vector3(x, top, zz)])), mm);
        ml.renderOrder = k * 10 + 6 + jj * 0.1; ml.visible = false; grp.add(ml); o.meds.push(ml);
      });
      // floor arrows: p -> p+s (lane 1), p+s -> landed (lane 2)
      for (j = 0; j < 2; j++) {
        var xa = X(Math.log10(g.med[LY[j]])), xb = X(Math.log10(g.med[LY[j + 1]])), zl = (o.pts ? 0.52 : 0.2) + j * 0.2, hl = Math.min(0.2, (xb - xa) * 0.5), hw = 0.075;
        function ribbon(wd, ext) {
          var v = new Float32Array([xa - ext, 0.015, zl - wd, xb - hl, 0.015, zl - wd, xb - hl, 0.015, zl + wd, xa - ext, 0.015, zl + wd,
            xb + ext, 0.015, zl, xb - hl - ext, 0.015, zl - hw - wd * 0.6, xb - hl - ext, 0.015, zl + hw + wd * 0.6]);
          var gg = G(new THREE.BufferGeometry()); gg.setAttribute("position", new THREE.BufferAttribute(v, 3)); gg.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6]);
          return gg;
        }
        var hm = M(new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
        var am = M(new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthTest: false, depthWrite: false, side: THREE.DoubleSide }));
        var hmesh = new THREE.Mesh(ribbon(0.032, 0.03), hm), amesh = new THREE.Mesh(ribbon(0.016, 0), am);
        hmesh.renderOrder = 900 + k; amesh.renderOrder = 920 + k; hmesh.visible = amesh.visible = false;
        grp.add(hmesh); grp.add(amesh);
        o.arrows.push({ h: hmesh, a: amesh, xa: xa, xb: xb, z: o.z + zl, gap: g.med[LY[j + 1]] - g.med[LY[j]] });
      }
      // hit area
      if (o.pts) {
        var hq = new THREE.Mesh(G(new THREE.PlaneGeometry(2 * W, 0.7)), M(new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })));
        hq.position.set(0, 0.3, 0.04); hq.renderOrder = -20; grp.add(hq); o.hit = hq;
        // dots: one Points object per layer, gathered below
        o.dots = g.pts || [];
        pointRows.push(o);
      }
      R.push(o);
    });
    // dots of the points rows: round, in screen px, one Points object per (row, layer) so each carries its group's shade
    var PVS = "uniform float uPx; void main() { gl_PointSize = uPx; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }";
    var PFS = "uniform vec3 uCol; uniform float uA; void main() { float d = length(gl_PointCoord - .5); if (d > .5) discard; float e = 1. - smoothstep(.36, .5, d); gl_FragColor = vec4(uCol, uA * e); }";
    pointRows.forEach(function (o) {
      o.dobj = [];
      LY.forEach(function (ly, jj) {
        var pos = [];
        o.dots.forEach(function (pp, q) { var jit = (((q * 2654435761) >>> 0) % 1000) / 1000 - 0.5; pos.push(X(Math.log10(pp[jj])), 0.03, o.z + ZL[jj] + jit * 0.09); });
        var gg = G(new THREE.BufferGeometry()); gg.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3));
        var u = { uPx: { value: 6 }, uCol: { value: new THREE.Color(0xffffff) }, uA: { value: 0 } };
        var sm = M(new THREE.ShaderMaterial({ vertexShader: PVS, fragmentShader: PFS, uniforms: u, transparent: true, depthWrite: false, depthTest: false }));
        var pt = new THREE.Points(gg, sm); pt.frustumCulled = false; pt.renderOrder = o.k * 10 + 5 + jj * 0.1; pt.visible = false; scene.add(pt);
        o.dobj.push({ obj: pt, u: u, n: pos.length / 3 });
      });
    });

    // ---- state
    var st = { cur: [0, 0, 0], tgt: [0, 0, 0], wait: [0, 0, 0], arr: [0, 0], atgt: [0, 0], awt: [0, 0], bright: 1, hover: -1, step: mini ? 3 : 1, W: 300, H: 300, dpr: 1, dirty: true };
    var view = { yaw: mini ? -0.36 : -0.42, pitch: mini ? 0.62 : 0.52, zoom: 1, d: 30, tx: 0, ty: 0.8, tz: 0 };
    var home = { yaw: view.yaw, pitch: view.pitch };
    var silk = null, stT = 0, silkOn = true;   // the threads of the chapter hero (ecom_amazon_silk.js)
    function ease(u) { return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; }
    function paint() {
      var P = A.PAL[th];
      fl.material.color.set(P.floor); gridMat.color.set(P.grid); gridHiMat.color.set(P.gridHi); axisMat.color.set(P.axis);
      scene.background = new THREE.Color(P.bg);
      R.forEach(function (o) {
        var ci = o.g.ci;
        LY.forEach(function (ly, jj) {
          if (!o.pts) { o.fills[jj].material.color.set(A.shade(ci, jj, th)); o.lines[jj].material.color.set(A.edge(ci, jj, th)); }
          o.meds[jj].material.color.set(A.edge(ci, jj, th));
          if (o.pts) o.dobj[jj].u.uCol.value.set(A.shade(ci, jj, th));
        });
        o.arrows.forEach(function (a) { a.h.material.color.set(P.bg); a.a.material.color.set(P.ink); });
      });
      st.dirty = true;
    }

    // ---- apply state to the objects
    function apply() {
      var b = st.bright; if (silk) silk.sync();
      R.forEach(function (o) {
        var dim = st.hover >= 0 && st.hover !== o.k ? 0.62 : 1;
        LY.forEach(function (ly, jj) {
          var u = ease(st.cur[jj]), on = st.cur[jj] > 0.002;
          if (!o.pts) {
            var f = o.fills[jj], l = o.lines[jj];
            f.visible = l.visible = on; f.scale.y = l.scale.y = Math.max(0.001, u);
            f.material.opacity = FILL[jj] * b * dim; l.material.opacity = b * (st.hover === o.k ? 1 : dim);
          }
          var mm = o.meds[jj]; mm.visible = on && u > 0.6; mm.material.opacity = b * Math.max(0, (u - 0.6) / 0.4) * dim;
          if (o.pts) { var d = o.dobj[jj]; d.u.uA.value = b * u * dim; d.obj.visible = on && d.n > 0; d.u.uPx.value = (mini ? 3.6 : 5.4) * st.dpr; }
        });
        o.arrows.forEach(function (a, q) {
          var v = st.arr[q], on = v > 0.01 && Math.abs(a.xb - a.xa) > 0.12;
          a.h.visible = a.a.visible = on; a.h.material.opacity = 0.85 * v * b * dim; a.a.material.opacity = v * b * dim;
        });
      });
    }

    // ---- camera fit: the floor, the rows and the axis inside the frame; room on the left for row labels, below for the axis
    var fc = new THREE.PerspectiveCamera(camera.fov, 1, 0.1, 400), fv = new THREE.Vector3();
    function fit() {
      var phone = st.W < 600, lab = mini ? 0.2 : phone ? 0.25 : 0.14, Lm = -1 + 2 * lab, Rm = 0.97, Tm = 0.94, Bm = mini ? -0.9 : -0.72;
      var cp = Math.cos(home.pitch), sp = Math.sin(home.pitch), pts = [], tx = 0, ty = 0.8, tz = (z0 + zFront) / 2, d = 30, pass, k, lo, hi, m, bb;
      [-W - 0.3, W + 0.3].forEach(function (x) { [z0 - 0.7, zFront + 1.0].forEach(function (z) { [0, HMAX].forEach(function (y) { pts.push([x, y, z]); }); }); });
      fc.aspect = camera.aspect; fc.updateProjectionMatrix();
      function bounds(dd) {
        fc.position.set(tx + dd * Math.sin(home.yaw) * cp, ty + dd * sp, tz + dd * Math.cos(home.yaw) * cp); fc.lookAt(tx, ty, tz); fc.updateMatrixWorld(true);
        var b = [9, -9, 9, -9];
        pts.forEach(function (q) { fv.set(q[0], q[1], q[2]).project(fc); b[0] = Math.min(b[0], fv.x); b[1] = Math.max(b[1], fv.x); b[2] = Math.min(b[2], fv.y); b[3] = Math.max(b[3], fv.y); });
        return b;
      }
      for (pass = 0; pass < 4; pass++) {
        lo = 4; hi = 400;
        for (k = 0; k < 30; k++) { m = (lo + hi) / 2; bb = bounds(m); if ((bb[1] - bb[0]) <= (Rm - Lm) && (bb[3] - bb[2]) <= (Tm - Bm)) hi = m; else lo = m; }
        d = hi; bb = bounds(d);
        // shift the target so the box is centred in the free area
        var halfH = d * Math.tan(camera.fov * Math.PI / 360), halfW = halfH * camera.aspect, cx = (bb[0] + bb[1]) / 2, cy = (bb[2] + bb[3]) / 2;
        var right = new THREE.Vector3(), up = new THREE.Vector3(), fwd = new THREE.Vector3();
        fc.matrixWorld.extractBasis(right, up, fwd);
        var dx = (Lm + Rm) / 2 - cx, dy = (Tm + Bm) / 2 - cy;
        tx -= right.x * dx * halfW + up.x * dy * halfH; ty -= right.y * dx * halfW + up.y * dy * halfH; tz -= right.z * dx * halfW + up.z * dy * halfH;
      }
      view.d = d * 1.01; view.tx = tx; view.ty = ty; view.tz = tz;
    }
    function place() {
      var d = view.d / view.zoom, cp = Math.cos(view.pitch);
      camera.position.set(view.tx + d * Math.sin(view.yaw) * cp, view.ty + d * Math.sin(view.pitch), view.tz + d * Math.cos(view.yaw) * cp);
      camera.lookAt(view.tx, view.ty, view.tz); camera.updateMatrixWorld(true);
    }

    // ---- labels (HTML overlay, CSS px), greedy placement by priority with an estimated text width
    var pv = new THREE.Vector3();
    function proj(x, y, z) { pv.set(x, y, z).project(camera); return { x: (pv.x + 1) / 2 * st.W, y: (1 - pv.y) / 2 * st.H, vis: pv.z < 1 }; }
    function labels() {
      place();
      var out = [], phone = st.W < 600, fs = mini ? 10.5 : phone ? 11 : 12.5, cw = fs * 0.6, hh = fs + 5, pri = [], P = A.PAL[th];
      function add(p, x, y, text, cls, col, a, w) { pri.push({ p: p, x: x, y: y, text: text, cls: cls, col: col, a: a, w: w || text.length * cw }); }
      var tk = A.axTicks(ax.lo, ax.hi, mini || phone), zt = zFront + 1.45;
      tk.forEach(function (v) { var q = proj(X(Math.log10(v)), 0, zt); add(1, q.x, q.y, A.tick(v), "am-lb am-lx", P.muted, "c"); });
      R.forEach(function (o) {
        var q = proj(-W - 0.2, 0.02, o.z), g = o.g, nm = A.gname(g, true);
        add(2, q.x, q.y - 3, mini || phone ? nm : nm + " · " + E.int(g.n), "am-lb am-lr", A.shade(g.ci, th === "dark" ? 0 : 2, th), "r");
      });
      if (!mini) {                     // axis title under the lowest tick label, kept inside the stage
        var tq = tk.map(function (v) { return proj(X(Math.log10(v)), 0, zt); }), my = 0, mx = 0;
        tq.forEach(function (q) { my = Math.max(my, q.y); mx += q.x / tq.length; });
        add(0, Math.max(st.W * 0.32, Math.min(st.W * 0.68, mx)), Math.min(st.H - 9, my + 24), E.t(phone ? "ax_short" : "ax_title"), "am-lb am-lt", P.muted, "c");
      }
      // amounts of the floor arrows: one plate per row at the row's right end (past the landed median), text in ink on the background colour,
      // a swatch in the group's shade of each added layer (darker: + shipping, darkest: + import fee). Every row gets one unless it still collides
      // after the nudges of the collision pass.
      if (!mini) R.forEach(function (o) {
        var na = st.arr[1] >= 0.5 ? 2 : st.arr[0] >= 0.5 ? 1 : 0, parts = [], sw = [], w = 10, q;
        if (!na) return;
        for (q = 0; q < na; q++) { parts.push("+" + E.usd(o.arrows[q].gap, 0)); sw.push(A.shade(o.g.ci, q + 1, th)); w += parts[q].length * cw + 11 + (q ? 6 : 0); }
        var e = proj(W - 0.05, 0.02, o.z);
        pri.push({ p: 4, x: e.x, y: e.y - hh / 2 - 1, text: parts.join(" "), cls: "am-lb am-la", col: P.ink, a: "r", w: w, parts: parts, sw: sw, nudge: true });
      });
      pri.sort(function (u, v) { return u.p - v.p; });
      var placed = [], DY = [0, -5, 5, -10, 10, -15, 15];
      pri.forEach(function (l) {
        var x0 = l.a === "c" ? l.x - l.w / 2 : l.a === "r" ? l.x - l.w : l.x, ok0 = l.x > -40 && l.x < st.W + 40 && l.y > 0 && l.y < st.H, box, ok, dy, t;
        if (l.a !== "c" && x0 < 2) ok0 = ok0 && l.a === "r" ? (l.x - l.w >= -2) : ok0;
        if (l.nudge) ok0 = ok0 && x0 >= 2 && l.x <= st.W - 2;
        for (t = 0; t < (l.nudge ? DY.length : 1); t++) {
          dy = DY[t]; box = [x0, l.y + dy - hh / 2, x0 + l.w, l.y + dy + hh / 2]; ok = ok0 && (!l.nudge || (box[1] > 0 && box[3] < st.H));
          for (var q = 0; ok && q < placed.length; q++) { var b2 = placed[q]; if (box[0] < b2[2] + 2 && box[2] > b2[0] - 2 && box[1] < b2[3] && box[3] > b2[1]) ok = false; }
          if (ok) break;
        }
        if (ok) {
          placed.push(box);
          var r = { x: Math.round(l.x * 10) / 10, y: Math.round((l.y + dy) * 10) / 10, text: l.text, cls: l.cls, col: l.col, a: l.a };
          if (l.parts) { r.parts = l.parts; r.sw = l.sw; }
          out.push(r);
        }
      });
      return out;
    }

    // ---- picking
    var ray = new THREE.Raycaster(), v2 = new THREE.Vector2();
    function pick(px, py) {
      if (Math.abs(px) <= 1 && Math.abs(py) <= 1 && st.W > 4) v2.set(px, py); else v2.set(px / st.W * 2 - 1, -(py / st.H) * 2 + 1);
      place(); scene.updateMatrixWorld(true); ray.setFromCamera(v2, camera);
      var objs = [], map = [];
      R.forEach(function (o) { if (o.pts) { objs.push(o.hit); map.push(o); } else o.fills.forEach(function (f) { if (f.visible) { objs.push(f); map.push(o); } }); });
      var hits = ray.intersectObjects(objs, false);
      if (!hits.length) return null;
      var o = map[objs.indexOf(hits[0].object)], g = o.g;
      return { title: A.gname(g), rows: A.cardRows(g, mini), col: A.shade(g.ci, 1, th), k: g.k, row: o.k, g: g };
    }

    // ---- api
    var api = {
      scene: scene, camera: camera, rows: R, view: view, state: st, theme: function () { return th; },
      resize: function (w, h) {
        if (!(w > 0 && h > 0)) return;
        var ph = !mini && w < 600, was = st.W < 600;
        if (ph !== was || !st.sized) { home.yaw = ph ? -0.16 : -0.42; home.pitch = ph ? 1.0 : 0.52; view.yaw = home.yaw; view.pitch = home.pitch; view.zoom = 1; }
        if (mini) { var tall = h > w * 1.05; home.yaw = tall ? -0.18 : -0.36; home.pitch = tall ? 1.05 : 0.62; view.pitch = home.pitch; if (E.reduced()) view.yaw = home.yaw; }
        st.sized = true; st.W = w; st.H = h; camera.aspect = w / h; camera.updateProjectionMatrix(); fit(); place(); st.dirty = true; },
      setStep: function (k) {
        var n = k >= 3 ? 3 : k >= 2 ? 2 : 1, re = E.reduced();
        st.step = k;
        for (j = 0; j < 3; j++) {
          var t = j < n ? 1 : 0; st.wait[j] = 0; st.tgt[j] = t;
          if (re) st.cur[j] = t;
        }
        for (j = 0; j < 2; j++) { var ta = j + 1 < n ? 1 : 0; st.awt[j] = re ? 0 : 0.55; st.atgt[j] = ta; if (re || !ta) st.arr[j] = ta; }
        st.dirty = true;
      },
      setBright: function (b) { st.bright = Math.max(0, Math.min(1, +b)); st.dirty = true; },
      setPages: function (cols) {
        if (silk || mini || !A.silk) return;
        silk = A.silk(THREE, { rows: R, cols: cols, X: X, heightAt: heightAt, st: st, theme: function () { return th; } });
        silk.objs.forEach(function (m) { scene.add(m); }); st.dirty = true;
      },
      setSilk: function (b) { silkOn = !!b; if (silk) silk.objs.forEach(function (m) { m.visible = silkOn; }); st.dirty = true; },
      get alive() { return !!silk && silkOn && !E.reduced(); },      // threads move although no ridge does: draw, but leave the labels
      setHover: function (k) { if (k !== st.hover) { st.hover = k; st.dirty = true; } },
      setTheme: function (k) { th = k === "light" ? "light" : "dark"; paint(); },
      bg: function () { return A.PAL[th].bg; },
      labels: labels, pick: pick, project: proj,
      setView: function (v) { for (var k in v) view[k] = v[k]; st.dirty = true; },
      home: function () { view.yaw = home.yaw; view.pitch = home.pitch; view.zoom = 1; fit(); st.dirty = true; },
      refit: function () { fit(); st.dirty = true; },
      tick: function (dt, t) {
        var need = false, q, sp = dt / 0.85;
        if (silk && silkOn && !E.reduced()) { stT += dt; silk.time(stT); }
        for (q = 0; q < 3; q++) {
          if (st.cur[q] !== st.tgt[q]) {
            if (st.wait[q] > 0) { st.wait[q] -= dt; need = true; continue; }
            var s = st.tgt[q] > st.cur[q] ? sp : sp * 1.6;
            st.cur[q] = st.tgt[q] > st.cur[q] ? Math.min(st.tgt[q], st.cur[q] + s) : Math.max(st.tgt[q], st.cur[q] - s); need = true;
          }
        }
        for (q = 0; q < 2; q++) {
          if (st.arr[q] !== st.atgt[q]) {
            if (st.awt[q] > 0 && st.atgt[q] > st.arr[q]) { st.awt[q] -= dt; need = true; continue; }
            st.arr[q] = st.atgt[q] > st.arr[q] ? Math.min(st.atgt[q], st.arr[q] + dt / 0.5) : Math.max(st.atgt[q], st.arr[q] - dt / 0.3); need = true;
          }
        }
        if (mini && !E.reduced()) {
          var yw = home.yaw + Math.sin(Math.floor(t * 8) / 8 * 0.35) * 0.1;
          if (Math.abs(yw - view.yaw) > 1e-6) { view.yaw = yw; need = true; }
        }
        if (need || st.dirty) { apply(); place(); st.dirty = false; return true; }
        return false;
      },
      dispose: function () {
        if (silk) silk.dispose();
        geos.forEach(function (g) { g.dispose(); }); mats.forEach(function (m) { m.dispose(); }); scene.clear();
      }
    };
    api.setStep(mini ? 3 : 1);
    if (mini && !E.reduced()) { st.cur = [0, 0, 0]; st.wait = [0.1, 0.9, 1.7]; st.awt = [1.5, 2.3]; }
    paint(); api.resize(300, 300);
    return api;
  };
})();
