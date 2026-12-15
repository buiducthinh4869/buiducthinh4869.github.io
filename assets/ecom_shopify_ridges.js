/* E-commerce atlas v2.1, Shopify chapter, part 6 of 6: "What do prices look like in each currency?" as a 3D ridge figure
   (section #sh-s3, figure[data-sh=s3]), in the style of the Etsy hero. Data: ridges.json (build_shopify.py): one row per currency with at
   least min_products clean products, in count order (largest at the back); density on the log10 US$ grid (uint8, EC.dens), products,
   stores, median, p10, p90, share of products on sale. x = log US$, rows in depth. Colour = currency, from a 12-slot categorical palette
   validated per theme (dataviz validator, circular adjacency, see PROGRESS_E_se.md); "Show all" folds currencies 13 and on into the
   same palette again, with a dashed edge and a striped fill. Median dot and 10th-90th bar stand on the floor. Own Light | Dark
   switch (EC.themeSwitch, the choice is shared). Drag turns; the wheel scrolls the page; Ctrl or Cmd + wheel zooms. Nothing moves with
   scrolling; the IntersectionObserver only starts and pauses drawing. WebGL 2 refused: note, Try again and a flat 2D picture. */
(function () {
  "use strict";
  var E = window.EC, S = E && E.sh;
  if (!E || !S) return;
  var host = document.querySelector("[data-sh='s3'] .ec-plot");
  if (!host) return;
  var fig = host.closest("figure"), sec = host.closest("section"), takeEl = sec.querySelector(".ec-take");
  var el = S.el;
  E.add({
    sh_rg_more: "Show all {n}", sh_rg_less: "Show the largest {k}", sh_rg_axis: "price in US$ (log scale) →", sh_rg_med: "median {v}",
    sh_rg_k_col: "Colour: one currency per row, the largest at the back", sh_rg_k_med: "Median price", sh_rg_k_rng: "10th to 90th percentile",
    sh_rg_k_rep: "Dashed edge and stripes: the colour repeats after {k} rows", sh_rg_hint: "Drag to turn the picture; Ctrl or Cmd + wheel zooms.",
    sh_rg_on: "Products on sale", sh_rg_alt: "Price distributions by currency: one ridge per currency, log US$ price across, currencies in depth",
    sh_rg_nogl: "The browser did not give this figure WebGL 2 just now. Below, the same picture flat; try again or reload the page.",
    sh_rg_retry: "Try again", sh_rg_zin: "Zoom in", sh_rg_zout: "Zoom out", sh_rg_reset: "Reset view",
    sh_rg_t: "In {k} currencies the median price lies between {lo} and {hi}. In US dollars it is {u}; the middle 80% of the {n} US-dollar products run from {p10} to {p90}.",
    sh_rg_rm: "The placeholder rule removed {r} of {p} products ({s}) before these shapes were drawn, and {d} demo, test or theme stores ({dp} products) were dropped.",
    sh_rg_c: "Products", sh_rg_s: "Stores", sh_rg_m: "Median", sh_rg_r: "10th to 90th percentile"
  }, {
    sh_rg_more: "Hiện cả {n}", sh_rg_less: "Chỉ hiện {k} đồng lớn nhất", sh_rg_axis: "giá bằng US$ (thang log) →", sh_rg_med: "trung vị {v}",
    sh_rg_k_col: "Màu: mỗi hàng một đồng tiền, đồng lớn nhất ở phía sau", sh_rg_k_med: "Giá trung vị", sh_rg_k_rng: "Phân vị 10 đến 90",
    sh_rg_k_rep: "Viền đứt nét và sọc: màu lặp lại sau {k} hàng", sh_rg_hint: "Kéo để xoay hình; Ctrl hoặc Cmd + cuộn để phóng to.",
    sh_rg_on: "Sản phẩm đang giảm giá", sh_rg_alt: "Phân bố giá theo đồng tiền: mỗi đồng tiền một dải, giá US$ theo thang log nằm ngang, các đồng tiền xếp theo chiều sâu",
    sh_rg_nogl: "Trình duyệt chưa cấp WebGL 2 cho hình này. Bên dưới là cùng hình đó ở dạng phẳng; hãy thử lại hoặc tải lại trang.",
    sh_rg_retry: "Thử lại", sh_rg_zin: "Phóng to", sh_rg_zout: "Thu nhỏ", sh_rg_reset: "Đặt lại góc nhìn",
    sh_rg_t: "Trong {k} đồng tiền, giá trung vị nằm giữa {lo} và {hi}. Bằng đô la Mỹ là {u}; 80% ở giữa trong {n} sản phẩm giá đô la Mỹ chạy từ {p10} đến {p90}.",
    sh_rg_rm: "Quy tắc giá giữ chỗ đã loại {r} trong {p} sản phẩm ({s}) trước khi vẽ các hình dạng này, và {d} cửa hàng demo, test hoặc theme ({dp} sản phẩm) bị loại.",
    sh_rg_c: "Sản phẩm", sh_rg_s: "Cửa hàng", sh_rg_m: "Trung vị", sh_rg_r: "Phân vị 10 đến 90"
  });
  // 12 slots per theme; every adjacent pair, slot 12 to slot 1 included, passes the validator (light on #faf9f5, dark on #0b1620)
  var PAL = {
    light: ["#06899d", "#b54531", "#0364b4", "#95426a", "#3689dd", "#04844d", "#c55b96", "#6a6705", "#9274c3", "#838e43", "#724f9a", "#bb7400"],
    dark: ["#e66e6a", "#777b0d", "#02afa6", "#6975d8", "#8da523", "#a84d95", "#07995a", "#b97fc6", "#b58127", "#02a4e5", "#a75b57", "#0680a6"]
  };
  var TH = { light: { bg: "#faf9f5", ink: "#23272b", mut: "#6b6f72", grid: "#e1dccf", axis: "#b9b6ab", mix: 0.3 }, dark: { bg: "#0b1620", ink: "#f4f1e8", mut: "#9fb0bd", grid: "#22323f", axis: "#5b6b78", mix: 0.3 } };
  var NV = 12, HW = 6, HMAX = 2.1, XA = -0.5, XB = 3.5, DMAX = 1.25;
  var R = null, grid = null, rows = [], showAll = false, th = E.theme(), hov = -1;
  S.rg = function () { return { A: A, boxes: boxes, rows: rows.length, hov: hov }; };   // QA hook

  // ------------------------------------------------------------------ small helpers
  function h2r(h) { return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)]; }
  function mixHex(a, b, t) { var x = h2r(a), y = h2r(b); return "#" + [0, 1, 2].map(function (i) { return ("0" + Math.round(x[i] + (y[i] - x[i]) * t).toString(16)).slice(-2); }).join(""); }
  function colOf(i) { return PAL[th][i % NV]; }
  function compact(n) { return n >= 1e6 ? E.nf(n / 1e6, 1) + "M" : n >= 1000 ? E.nf(Math.round(n / 1000)) + "k" : E.nf(n); }
  function X(lp) { return (lp - XA) / (XB - XA) * 2 * HW - HW; }
  function usdS(v) { return E.usd(v, v < 1 ? 2 : v < 100 ? 1 : 0); }

  // ------------------------------------------------------------------ DOM: toolbar, stage, key
  var bar = el("div", "sh-rg-bar"), stage = el("div", "sh-rg-stage"), keyEl = el("div", "sh-rg-key"), hint = el("p", "sh-rg-hint"), more = el("button", "sh-rg-more");
  more.type = "button"; bar.appendChild(more); bar.appendChild(hint);
  host.textContent = ""; host.setAttribute("data-ec-themed", ""); host.classList.add("sh-rg");
  host.appendChild(bar); host.appendChild(stage); host.appendChild(keyEl);
  E.themeSwitch(bar);
  more.addEventListener("click", function () { showAll = !showAll; rowsOf(); redraw(true); txt(); });

  function rowsOf() {
    var all = R.rows, n = showAll ? all.length : Math.min(NV, all.length);
    rows = all.slice(0, n);
  }
  function txt() {
    if (!R) return;
    more.textContent = showAll ? E.t("sh_rg_less", { k: NV }) : E.t("sh_rg_more", { n: R.rows.length });
    more.hidden = R.rows.length <= NV; more.setAttribute("aria-pressed", String(showAll));
    hint.textContent = E.t("sh_rg_hint");
    keyEl.textContent = "";
    function add(sw, t) { var s = el("span", "ec-ki"); s.appendChild(sw); s.appendChild(document.createTextNode(t)); keyEl.appendChild(s); }
    var sc = el("span", "sh-rg-sw sh-rg-swc"); sc.style.background = mixHex(TH[th].bg, colOf(1), 0.3); sc.style.borderColor = colOf(1);
    add(sc, E.t("sh_rg_k_col"));
    add(el("span", "sh-rg-sw sh-rg-swm"), E.t("sh_rg_k_med"));
    add(el("span", "sh-rg-sw sh-rg-swr"), E.t("sh_rg_k_rng"));
    if (showAll && R.rows.length > NV) { var rp = el("span", "sh-rg-sw sh-rg-swp"); rp.style.borderColor = colOf(1); add(rp, E.t("sh_rg_k_rep", { k: NV })); }
    stage.setAttribute("aria-label", E.t("sh_rg_alt"));
  }

  // ------------------------------------------------------------------ the three.js scene
  var A = null;   // {THREE, R, scene, cam, ...}
  function stripeTex(THREE, base, line) {
    var c = document.createElement("canvas"); c.width = c.height = 16; var x = c.getContext("2d");
    x.fillStyle = base; x.fillRect(0, 0, 16, 16); x.strokeStyle = line; x.lineWidth = 2.4;
    [-16, 0, 16].forEach(function (o) { x.beginPath(); x.moveTo(o, 16); x.lineTo(o + 16, 0); x.stroke(); });
    var t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; return t;
  }
  function make(THREE) {
    THREE.ColorManagement.enabled = false;
    var box = el("div", "sh-rg-box"); stage.appendChild(box);
    var cv = el("canvas", "ec-gl"), ov = el("canvas", "ec-ov"); box.appendChild(cv); box.appendChild(ov);
    var rd = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: false }); rd.outputColorSpace = THREE.LinearSRGBColorSpace;
    var scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(28, 1, 0.1, 300), group = new THREE.Group(); scene.add(group);
    var st = { yaw: 0, pitch: 0.5, dist: 30, tx: 0, ty: 0.5, tz: 0, rise: 0 }, tw = null, a = { THREE: THREE, box: box, cv: cv, ov: ov, rd: rd, scene: scene, cam: cam, st: st, w: 1, h: 1, dpr: 1, lost: false };
    var rowZ = [], lift = [], disp = [];
    function sp() { return Math.min(a.w < 600 ? 1.5 : 1.1, 15 / Math.max(1, rows.length - 1)); }
    a.z = function (i) { return -((rows.length - 1) / 2 - i) * sp(); };
    a.axisZ = function () { return a.z(rows.length - 1) + 0.7; };
    function clear() { disp.forEach(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); } }); disp = []; group.clear(); }
    a.build = function () {
      clear(); var T0 = TH[th], bgc = new THREE.Color(T0.bg); rd.setClearColor(bgc, 1);
      var gm = new THREE.LineBasicMaterial({ color: T0.grid }), am = new THREE.LineBasicMaterial({ color: T0.axis }); disp.push({ material: gm }, { material: am });
      var z0 = a.z(0) - 0.5, z1 = a.axisZ();
      [0, 1, 2, 3].forEach(function (d) {
        var g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(X(d), 0, z0), new THREE.Vector3(X(d), 0, z1)]); disp.push({ geometry: g }); group.add(new THREE.Line(g, gm));
      });
      var ag = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-HW, 0, z1), new THREE.Vector3(HW, 0, z1)]); disp.push({ geometry: ag }); group.add(new THREE.Line(ag, am));
      rowZ = []; lift = [];
      rows.forEach(function (r, i) {
        var d = E.dens(r.d), n = grid.length, col = colOf(i), rep = i >= NV, g = new THREE.Group(), v = new Float32Array(n * 6), l = new Float32Array(n * 3), uv = new Float32Array(n * 4), idx = [];
        for (var k = 0; k < n; k++) {
          var x = X(grid[k]), y = Math.min(HMAX * 1.35, d[k] / DMAX * HMAX);
          v.set([x, 0, 0, x, y, 0], 6 * k); l.set([x, y, 0.008], 3 * k); uv.set([x * 1.2, 0, x * 1.2, y * 1.2], 4 * k);
          if (k) { var q = 2 * (k - 1); idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); }
        }
        var fg = new THREE.BufferGeometry(); fg.setAttribute("position", new THREE.BufferAttribute(v, 3)); fg.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); fg.setIndex(idx);
        var lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.BufferAttribute(l, 3));
        var base = mixHex(T0.bg, col, T0.mix), fm = rep ? new THREE.MeshBasicMaterial({ map: stripeTex(THREE, base, mixHex(T0.bg, col, 0.62)), side: THREE.DoubleSide }) : new THREE.MeshBasicMaterial({ color: base, side: THREE.DoubleSide });
        var lm = rep ? new THREE.LineDashedMaterial({ color: col, dashSize: 0.16, gapSize: 0.1 }) : new THREE.LineBasicMaterial({ color: col });
        var fill = new THREE.Mesh(fg, fm), line = new THREE.Line(lg, lm); if (rep) line.computeLineDistances();
        fill.renderOrder = 1; line.renderOrder = 2; g.add(fill); g.add(line);
        // floor marks: the 10th to 90th percentile bar and the median dot, in front of the row, over everything
        var xa = X(Math.log10(r.p10)), xb = X(Math.log10(r.p90)), xm = X(Math.log10(r.p50)), bg2 = new THREE.PlaneGeometry(Math.max(0.02, xb - xa), 0.1); bg2.rotateX(-Math.PI / 2);
        var bm = new THREE.MeshBasicMaterial({ color: col, depthTest: false, side: THREE.DoubleSide }), bar2 = new THREE.Mesh(bg2, bm); bar2.position.set((xa + xb) / 2, 0.02, 0.17); bar2.renderOrder = 4;
        var dg = new THREE.CircleGeometry(0.1, 20); dg.rotateX(-Math.PI / 2);
        var dm = new THREE.MeshBasicMaterial({ color: T0.ink, depthTest: false, side: THREE.DoubleSide }), dot = new THREE.Mesh(dg, dm); dot.position.set(xm, 0.03, 0.17); dot.renderOrder = 5;
        var rg = new THREE.RingGeometry(0.1, 0.15, 24); rg.rotateX(-Math.PI / 2); var rm = new THREE.MeshBasicMaterial({ color: T0.bg, depthTest: false, side: THREE.DoubleSide }), ring = new THREE.Mesh(rg, rm); ring.position.set(xm, 0.025, 0.17); ring.renderOrder = 4.5;
        g.add(bar2); g.add(ring); g.add(dot);
        g.position.z = a.z(i); group.add(g); disp.push(fill, line, bar2, dot, ring); rowZ.push(g); lift.push(0);
      });
      a.dirty();
    };
    a.rowObjs = function () { return rowZ; };
    // camera: the box around the floor and the rows, with room for the labels on the left and the median text on the right
    var fc = new THREE.PerspectiveCamera(28, 1, 0.1, 300), fv = new THREE.Vector3();
    a.home = function () {
      var ph = a.w < 600, PT = ph ? 0.78 : 0.5, YW = ph ? -0.22 : -0.58, cp = Math.cos(PT), sp2 = Math.sin(PT), z0 = a.z(0) - 0.2, z1 = a.axisZ() + 0.3, pts = [];
      [-HW, HW].forEach(function (x) { [z0, z1].forEach(function (z) { [0, HMAX].forEach(function (y) { pts.push([x, y, z]); }); }); });
      fc.aspect = cam.aspect; fc.fov = cam.fov; fc.updateProjectionMatrix();
      var L = -1 + 2 * (ph ? 0.02 : 0.1), Rr = ph ? 0.97 : 0.86, Tp = 0.9, Bt = -0.84, tx = 0, ty = 0.5, d = 30;
      function bounds(dd) {
        fc.position.set(tx + dd * Math.sin(YW) * cp, ty + dd * sp2, dd * Math.cos(YW) * cp); fc.lookAt(tx, ty, 0); fc.updateMatrixWorld();
        var b = [9, -9, 9, -9];
        pts.forEach(function (q) { fv.set(q[0], q[1], q[2]).project(fc); b[0] = Math.min(b[0], fv.x); b[1] = Math.max(b[1], fv.x); b[2] = Math.min(b[2], fv.y); b[3] = Math.max(b[3], fv.y); });
        return b;
      }
      for (var pass = 0; pass < 3; pass++) {
        var lo = 3, hi = 150;
        for (var k = 0; k < 26; k++) { var m = (lo + hi) / 2, bb = bounds(m); if ((bb[1] - bb[0]) <= (Rr - L) && (bb[3] - bb[2]) <= (Tp - Bt)) hi = m; else lo = m; }
        d = hi; var bx = bounds(d), wpx = (2 * HW) / Math.max(0.01, bx[1] - bx[0]);
        tx -= ((L + Rr) / 2 - (bx[0] + bx[1]) / 2) * wpx; ty -= ((Tp + Bt) / 2 - (bx[2] + bx[3]) / 2) * (HMAX + 2) / Math.max(0.01, bx[3] - bx[2]) * 0.5;
      }
      return { yaw: YW, pitch: PT, dist: d * 1.02, tx: tx, ty: ty, tz: 0 };
    };
    a.to = function (o, ms) {
      if (!ms || E.reduced()) { for (var k in o) st[k] = o[k]; tw = null; a.dirty(); return; }
      tw = { t0: performance.now(), ms: ms, a: {}, b: o }; for (var k2 in o) tw.a[k2] = st[k2]; a.dirty();
    };
    var Vt = new THREE.Vector3();
    a.project = function (x, y, z) { Vt.set(x, y, z).project(cam); return [(Vt.x + 1) / 2 * a.w, (1 - Vt.y) / 2 * a.h, Vt.z]; };
    a.resize = function () {
      var w = box.clientWidth, h = box.clientHeight; if (!w || !h) return;
      var dpr = Math.min(window.devicePixelRatio || 1, 2.5); a.w = w; a.h = h; a.dpr = dpr;
      rd.setPixelRatio(dpr); rd.setSize(w, h, false); ov.width = Math.round(w * dpr); ov.height = Math.round(h * dpr); ov.style.width = w + "px"; ov.style.height = h + "px";
      cam.aspect = w / h; cam.updateProjectionMatrix(); a.dirty();
    };
    var raf = 0; a.frames = [];
    a.dirty = function () { if (!raf && !a.lost && a.visible !== false) raf = requestAnimationFrame(frame); };
    function frame(now) {
      raf = 0; var t0 = performance.now(), busy = false;
      if (tw) { var u = Math.min(1, (now - tw.t0) / tw.ms), e = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; for (var k in tw.b) st[k] = tw.a[k] + (tw.b[k] - tw.a[k]) * e; if (u >= 1) tw = null; else busy = true; }
      rowZ.forEach(function (g, i) {
        var want = i === hov ? 0.2 : 0, dl = want - lift[i]; if (Math.abs(dl) > 0.002) { lift[i] += dl * (E.reduced() ? 1 : 0.3); busy = true; } else lift[i] = want;
        g.position.y = lift[i]; g.scale.y = Math.max(0.001, st.rise);
      });
      var cp = Math.cos(st.pitch);
      cam.position.set(st.tx + st.dist * Math.sin(st.yaw) * cp, st.ty + st.dist * Math.sin(st.pitch), st.tz + st.dist * Math.cos(st.yaw) * cp); cam.lookAt(st.tx, st.ty, st.tz); cam.updateMatrixWorld();
      rd.render(scene, cam); labels();
      a.frames.push(performance.now() - t0); if (a.frames.length > 300) a.frames.shift();
      if (busy) a.dirty();
    }
    // hit test on the projected ridges, front first
    a.hit = function (px, py) {
      for (var i = rows.length - 1; i >= 0; i--) {
        var d = E.dens(rows[i].d), z = a.z(i), poly = [], n = grid.length, k;
        for (k = 0; k < n; k += 4) poly.push(a.project(X(grid[k]), Math.max(0.06, Math.min(HMAX * 1.35, d[k] / DMAX * HMAX)) * Math.max(0.001, st.rise) + lift[i], z));
        for (k = n - 1; k >= 0; k -= 8) poly.push(a.project(X(grid[k]), 0, z + 0.12));
        var c = false; for (var p = 0, q = poly.length - 1; p < poly.length; q = p++) if (((poly[p][1] > py) !== (poly[q][1] > py)) && (px < (poly[q][0] - poly[p][0]) * (py - poly[p][1]) / (poly[q][1] - poly[p][1]) + poly[p][0])) c = !c;
        if (c) return i;
      }
      return -1;
    };
    cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); a.lost = true; });
    cv.addEventListener("webglcontextrestored", function () { a.lost = false; a.dirty(); });
    a.dispose = function () { clear(); rd.dispose(); box.remove(); };
    return a;
  }

  // ------------------------------------------------------------------ overlay: axis, row labels, median text (crisp canvas text at device pixels)
  var boxes = [];   // label boxes of the last frame (QA overlap test, S.rg().boxes)
  function lab(ctx, s, x, y, al, colr, wt, sz, halo) {
    ctx.font = (wt || "400") + " " + (sz || 12) + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = al || "left";
    var tw = ctx.measureText(s).width, bx0 = al === "right" ? x - tw : al === "center" ? x - tw / 2 : x; boxes.push({ t: s, x0: bx0, x1: bx0 + tw, y0: y - (sz || 12) / 2, y1: y + (sz || 12) / 2 });
    ctx.lineWidth = 4; ctx.lineJoin = "round"; ctx.strokeStyle = halo; ctx.strokeText(s, x, y); ctx.fillStyle = colr; ctx.fillText(s, x, y);
  }
  function rowLab(ctx, s, x, y, al, col, rep, wt, sz, T0) {   // row name in ink on a plate of the background; a swatch carries the row colour
    ctx.font = wt + " " + sz + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = "left";
    var tw = ctx.measureText(s).width, sw = sz - 3, W2 = sw + 4 + tw, x0 = Math.max(3, al === "right" ? x - W2 : x);
    ctx.globalAlpha = 0.9; ctx.fillStyle = T0.bg; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x0 - 3, y - sz / 2 - 2, W2 + 6, sz + 4, 3) : ctx.rect(x0 - 3, y - sz / 2 - 2, W2 + 6, sz + 4); ctx.fill(); ctx.globalAlpha = 1;
    if (rep) { ctx.strokeStyle = col; ctx.lineWidth = 1.6; ctx.setLineDash([2, 1.5]); ctx.strokeRect(x0 + 0.8, y - sw / 2 + 0.8, sw - 1.6, sw - 1.6); ctx.setLineDash([]); }   // repeated colour: dashed, as its ridge outline
    else { ctx.fillStyle = col; ctx.fillRect(x0, y - sw / 2, sw, sw); }
    ctx.fillStyle = T0.ink; ctx.fillText(s, x0 + sw + 4, y);
    boxes.push({ t: s, x0: x0, x1: x0 + W2, y0: y - sz / 2, y1: y + sz / 2 });
  }
  function labels() {
    if (!A) return;
    var ctx = A.ov.getContext("2d"), d = A.dpr, T0 = TH[th], phone = E.phone();
    ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, A.w, A.h); ctx.textBaseline = "middle"; boxes = [];
    var az = A.axisZ(), vi = E.vi();
    var tyMax = 0;
    [0, 1, 2, 3].forEach(function (k) {
      var p = A.project(X(k), 0, az + 0.15), v = Math.pow(10, k), s = vi ? E.nf(v) + " US$" : "US$" + E.nf(v);
      ctx.font = "12px 'Be Vietnam Pro', system-ui, sans-serif"; var hw = ctx.measureText(s).width / 2 + 4;
      lab(ctx, s, Math.max(hw, Math.min(A.w - hw, p[0])), p[1] + 12, "center", T0.mut, "400", 12, T0.bg); tyMax = Math.max(tyMax, p[1] + 12);
    });
    var pa = A.project(HW, 0, az + 0.15); lab(ctx, E.t("sh_rg_axis"), Math.min(A.w - 8, pa[0]), Math.min(A.h - 8, Math.max(pa[1] + 30, tyMax + 18)), "right", T0.mut, "400", 12, T0.bg);
    var ys = rows.map(function (r, i) { return A.project(-HW, 0, A.z(i)); }), gap = 1e9;
    for (var i = 1; i < ys.length; i++) gap = Math.min(gap, Math.abs(ys[i][1] - ys[i - 1][1]));
    rows.forEach(function (r, i) {
      if (gap < 12 && i % 2 && hov !== i) return;
      var c = colOf(i), w = hov === i ? "700" : "500", s = r.cur + " · " + compact(r.n);
      if (phone) rowLab(ctx, r.cur, ys[i][0] + 2, ys[i][1] - 6, "left", c, i >= NV, w, 11, T0);
      else rowLab(ctx, s, Math.max(4, ys[i][0] - 8), ys[i][1] - 3, "right", c, i >= NV, w, 12, T0);
      if (!phone && (gap >= 17 || hov === i)) { var q = A.project(HW, 0, A.z(i)); lab(ctx, E.t("sh_rg_med", { v: usdS(r.p50) }), Math.min(A.w - 4, q[0] + 8), q[1] - 3, "left", T0.mut, "400", 11, T0.bg); }
    });
  }

  // ------------------------------------------------------------------ hover card, gestures
  var down = null;
  function card(i, e) {
    var r = rows[i]; if (!r) return;
    var rr = [[E.t("sh_rg_c"), E.int(r.n)], [E.t("sh_rg_s"), E.int(r.stores)], [E.t("sh_rg_m"), E.usd(r.p50)], [E.t("sh_rg_r"), E.usd(r.p10) + " – " + E.usd(r.p90)], [E.t("sh_rg_on"), E.pct(r.on_sale, 1)]];
    E.card(e.clientX, e.clientY, r.cur, rr, colOf(i));
  }
  function setHov(i, e) { if (i === hov) { if (i >= 0 && e) card(i, e); return; } hov = i; if (A) A.dirty(); if (i < 0) E.hideCard(); else if (e) card(i, e); }
  function gestures() {
    var box = A.box;
    box.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY, yaw: A.st.yaw, pitch: A.st.pitch, moved: false }; });
    window.addEventListener("pointerup", function () { setTimeout(function () { down = null; }, 0); });
    box.addEventListener("pointermove", function (e) {
      var r = box.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
      if (down && e.buttons) {
        var dx = e.clientX - down.x, dy = e.clientY - down.y; if (Math.abs(dx) + Math.abs(dy) > 4) down.moved = true;
        if (down.moved) { A.to({ yaw: Math.max(-0.8, Math.min(0.8, down.yaw - dx * 0.005)), pitch: Math.max(0.12, Math.min(1.1, down.pitch + dy * 0.004)) }, 0); E.hideCard(); return; }
      }
      if (e.pointerType === "touch") return;
      setHov(A.hit(px, py), e);
    });
    box.addEventListener("pointerleave", function () { if (!down) setHov(-1); });
    box.addEventListener("click", function (e) {
      if (down && down.moved) return;
      if (e.pointerType === "touch" || E.phone()) { var r = box.getBoundingClientRect(); var i = A.hit(e.clientX - r.left, e.clientY - r.top); setHov(i, e); }
    });
    box.addEventListener("wheel", function (e) { if (!(e.ctrlKey || e.metaKey)) return; e.preventDefault(); var f = A.home().dist; A.to({ dist: Math.max(f * 0.4, Math.min(f * 1.6, A.st.dist * Math.exp(e.deltaY * 0.0025))) }, 0); }, { passive: false });
    function reset() { A.to(A.home(), E.reduced() ? 0 : 600); }
    box.addEventListener("dblclick", reset);
    var z = el("div", "ec-zoom");
    [["+", "sh_rg_zin", 1 / 1.2], ["−", "sh_rg_zout", 1.2], ["⟲", "sh_rg_reset", 0]].forEach(function (b) {
      var btn = el("button", "se-btn", b[0]); btn.type = "button"; btn.dataset.k = b[1]; btn.setAttribute("aria-label", E.t(b[1])); btn.title = E.t(b[1]);
      btn.addEventListener("click", function () { if (!b[2]) { reset(); return; } var f = A.home().dist; A.to({ dist: Math.max(f * 0.4, Math.min(f * 1.6, A.st.dist * b[2])) }, E.reduced() ? 0 : 300); });
      z.appendChild(btn);
    });
    box.appendChild(z);
    E.onLang(function () { z.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-label", E.t(b.dataset.k)); b.title = E.t(b.dataset.k); }); });
  }

  // ------------------------------------------------------------------ flat picture (WebGL 2 refused)
  var flatBox = null, note = null;
  function flat() {
    if (!flatBox) { flatBox = el("div", "sh-rg-flat"); stage.appendChild(flatBox); }
    flatBox.textContent = "";
    var w = Math.max(280, flatBox.clientWidth || 600), phone = w < 600, lw = phone ? 56 : 120, rh = phone ? 20 : 26, hh = rh * 2.2, n = rows.length, h = 24 + hh + n * rh + 40, dpr = Math.min(2.5, window.devicePixelRatio || 1), T0 = TH[th];
    var cv = el("canvas", "ec-flatcv"); cv.width = w * dpr; cv.height = h * dpr; cv.style.width = w + "px"; cv.style.height = h + "px"; cv.setAttribute("role", "img"); cv.setAttribute("aria-label", E.t("sh_rg_alt")); flatBox.appendChild(cv);
    var ctx = cv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = T0.bg; ctx.fillRect(0, 0, w, h); ctx.textBaseline = "middle";
    var x0 = lw + 6, x1 = w - (phone ? 8 : 90), FX = function (lp) { return x0 + (lp - XA) / (XB - XA) * (x1 - x0); };
    [0, 1, 2, 3].forEach(function (k) { var x = FX(k); ctx.strokeStyle = T0.grid; ctx.beginPath(); ctx.moveTo(x, 12); ctx.lineTo(x, h - 28); ctx.stroke(); ctx.fillStyle = T0.mut; ctx.font = "11px 'Be Vietnam Pro', sans-serif"; ctx.textAlign = "center"; ctx.fillText(E.usd(Math.pow(10, k), 0), x, h - 16); });
    ctx.textAlign = "right"; ctx.fillText(E.t("sh_rg_axis"), w - 6, h - 4);
    rows.forEach(function (r, i) {
      var d = E.dens(r.d), base = 24 + hh + i * rh, col = colOf(i);
      ctx.beginPath(); ctx.moveTo(FX(grid[0]), base); grid.forEach(function (g, k) { if (g >= XA && g <= XB) ctx.lineTo(FX(g), base - Math.min(hh * 1.2, d[k] / DMAX * hh)); }); ctx.lineTo(FX(XB), base); ctx.closePath();
      ctx.fillStyle = mixHex(T0.bg, col, T0.mix); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 1.4; ctx.setLineDash(i >= NV ? [4, 3] : []); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = col; ctx.fillRect(FX(Math.log10(r.p10)), base + 2, FX(Math.log10(r.p90)) - FX(Math.log10(r.p10)), 3);
      ctx.beginPath(); ctx.arc(FX(Math.log10(r.p50)), base + 3.5, 3, 0, 7); ctx.fillStyle = T0.ink; ctx.fill();
      ctx.font = "500 11px 'Be Vietnam Pro', sans-serif"; ctx.textAlign = "right"; ctx.fillStyle = col; ctx.fillText(phone ? r.cur : r.cur + " · " + compact(r.n), lw, base - 4);
      if (!phone) { ctx.textAlign = "left"; ctx.fillStyle = T0.mut; ctx.fillText(E.t("sh_rg_med", { v: usdS(r.p50) }), x1 + 8, base - 4); }
    });
  }
  function noGL() {
    if (note) { flat(); return; }
    note = el("p", "ec-glnote sh-rg-note"); var s = el("span", null, E.t("sh_rg_nogl")), b = el("button", "ec-retry", E.t("sh_rg_retry")); b.type = "button"; note.appendChild(s); note.appendChild(b);
    host.insertBefore(note, stage); b.addEventListener("click", function () { if (E.glOK()) { note.remove(); note = null; if (flatBox) { flatBox.remove(); flatBox = null; } start(); } });
    flat();
  }

  // ------------------------------------------------------------------ start, redraw
  var busy = false;
  function start() {
    if (A || busy || !R) return;
    if (!E.glOK()) { noGL(); return; }
    busy = true;
    E.three().then(function (THREE) {
      busy = false; A = make(THREE); A.box.setAttribute("role", "img"); A.box.setAttribute("aria-label", E.t("sh_rg_alt"));
      gestures(); A.resize(); A.build(); var h0 = A.home(); for (var k in h0) A.st[k] = h0[k];
      A.st.rise = E.reduced() ? 1 : 0; A.to({ rise: 1 }, E.reduced() ? 0 : 900);
      if (window.ResizeObserver) new ResizeObserver(function () { if (!A) return; var w0 = A.w, h1 = A.h; A.resize(); if (Math.abs(w0 - A.w) > 1 || Math.abs(h1 - A.h) > 1) A.to(A.home(), 0); }).observe(A.box);
      if (window.IntersectionObserver) new IntersectionObserver(function (es) { A.visible = es.some(function (e2) { return e2.isIntersecting; }); if (A.visible) A.dirty(); }).observe(host);
    }).catch(function (e) { busy = false; E.warn(e); noGL(); });
  }
  function redraw(rebuild) {
    if (A) {
      if (rebuild) { A.build(); A.st.rise = E.reduced() ? 1 : 0; A.to(A.home(), 0); A.to({ rise: 1 }, E.reduced() ? 0 : 700); } else A.dirty();
    } else if (note) flat();
    if (R) {
      var u = R.rows.filter(function (r) { return r.cur === "USD"; })[0], ms = R.rows.map(function (r) { return r.p50; });
      if (takeEl) takeEl.textContent = u && u.n >= R.min_products ? E.t("sh_rg_t", { k: E.int(R.rows.length), lo: E.usd(Math.min.apply(null, ms)), hi: E.usd(Math.max.apply(null, ms)), u: E.usd(u.p50), n: E.int(u.n), p10: E.usd(u.p10), p90: E.usd(u.p90) }) : "";
    }
  }
  E.onTheme(function () { th = E.theme(); if (A) A.build(); if (note) flat(); txt(); labels(); });
  E.onLang(function () { txt(); redraw(false); var nt = document.getElementById("sh-s3n"); if (nt && R && R.removed) nt.textContent = rmText(); });
  E.onWidth(function () { if (note) flat(); });
  function rmText() { var rm = R.removed; return E.t("sh_rg_rm", { r: E.int(rm.removed), p: E.int(rm.products), s: E.pct(rm.share, 2), d: E.int(rm.demo_stores), dp: E.int(rm.demo_products) }); }

  Promise.all([S.load(), E.data("shopify", "ridges.json"), S.sellerData()]).then(function (a) {
    R = a[1]; R.removed = a[2].s3.removed; grid = E.gridArr(R.grid); th = E.theme(); rowsOf(); txt(); redraw(false);
    var nt = document.getElementById("sh-s3n"); if (nt) nt.textContent = rmText();
    fig.classList.remove("ec-failed");
    E.whenSeen(host, start);
  }).catch(function (e) { E.warn(e); fig.classList.add("ec-failed"); });
})();
