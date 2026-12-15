/* Stock atlas hero, part 4 of 6: the Canvas 2D city (SA.H.flatImpl), same API as the three.js city, no WebGL needed.
   Boxes are projected with H.proj and drawn far to near (faces turned away are skipped, pits first, then the
   translucent ground, then buildings). Top-down (2D view) it is the flat treemap coloured by the estimate. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  var RAD = Math.PI / 180;
  H.flatImpl = function (slot) {
    var items = H.items, n = items.length;
    var cv = document.createElement("canvas"); cv.className = "sa-cv"; cv.setAttribute("aria-hidden", "true"); slot.appendChild(cv);
    var ctx = cv.getContext("2d"), cols = [], hits = [], dpr = Math.min(window.devicePixelRatio || 1, 2), W = 1, Hh = 1;
    var impl = { el: cv, tier: "flat" };
    impl.resize = function (w, h) { W = w; Hh = h; dpr = Math.min(window.devicePixelRatio || 1, 2); cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cv.style.width = w + "px"; cv.style.height = h + "px"; };
    impl.setCols = function (c) { cols = c; };
    impl.setTheme = function () { /* colours are read from H.T at each draw */ };
    impl.pickSec = function (px, py) { var hit = null; (impl.secPolys || []).forEach(function (o) { if (inside(o[1], px, py)) hit = o[0]; }); return hit; };
    function poly(pts, fill, stroke, sw, alpha) {
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
      ctx.closePath();
      if (fill) { ctx.globalAlpha = alpha == null ? 1 : alpha; ctx.fillStyle = fill; ctx.fill(); ctx.globalAlpha = 1; }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = sw || 1; ctx.stroke(); }
    }
    function inside(pt, x, y) {
      var c = false;
      for (var i = 0, j = pt.length - 1; i < pt.length; j = i++) {
        if (((pt[i][1] > y) !== (pt[j][1] > y)) && (x < (pt[j][0] - pt[i][0]) * (y - pt[i][1]) / (pt[j][1] - pt[i][1]) + pt[i][0])) c = !c;
      }
      return c;
    }
    function rect(c, w, h, x0, z0, x1, z1, y) { return [H.proj(c, w, h, x0, y, z0), H.proj(c, w, h, x1, y, z0), H.proj(c, w, h, x1, y, z1), H.proj(c, w, h, x0, y, z1)]; }
    impl.render = function (st) {
      var T = H.T, c = st.cam, e = st.eff, w = W, h = Hh, i;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = T.BG; ctx.fillRect(0, 0, w, h);
      var p = c.pitch * RAD, cx = c.tx + c.dist * Math.sin(c.yaw) * Math.cos(p), cy = c.dist * Math.sin(p), cz = c.tz + c.dist * Math.cos(c.yaw) * Math.cos(p);
      var order = [], pits = [];
      for (i = 0; i < n; i++) { var dd = (items[i].x - cx) * (items[i].x - cx) + (items[i].z - cz) * (items[i].z - cz); (e[i] < -0.2 ? pits : order).push([i, dd]); }
      order.sort(function (a, b) { return b[1] - a[1]; });
      hits = [];
      function box(i) {
        var it = items[i], hv = e[i], y0 = Math.min(0, hv), y1 = Math.max(0, hv), a = Math.max(y1 - y0, 0.05), col = cols[i] || S.C.none;
        var x0 = it.x - it.w / 2, x1 = it.x + it.w / 2, z0 = it.z - it.d / 2, z1 = it.z + it.d / 2, polys = [];
        y1 = y0 + a;
        var faces = [
          [[0, 0, -1], [x0, z0, x1, z0], 0], [[0, 0, 1], [x0, z1, x1, z1], 0], [[-1, 0, 0], [x0, z0, x0, z1], 0], [[1, 0, 0], [x1, z0, x1, z1], 0]];
        faces.forEach(function (f) {
          var nn = f[0], mx = (f[1][0] + f[1][2]) / 2, mz = (f[1][1] + f[1][3]) / 2;
          if (nn[0] * (cx - mx) + nn[2] * (cz - mz) <= 0) return;
          var sh = 0.56 + 0.5 * Math.max(0, (nn[0] * -0.35 + nn[2] * 0.45) / 1.3);
          var q = [H.proj(c, w, h, f[1][0], y0, f[1][1]), H.proj(c, w, h, f[1][2], y0, f[1][3]), H.proj(c, w, h, f[1][2], y1, f[1][3]), H.proj(c, w, h, f[1][0], y1, f[1][1])];
          if (q.some(function (z) { return z[2] <= 1; })) return;
          poly(q, H.mix(col, "#000000", 1 - Math.min(1, sh)), T.RIM, 0.6, 1); polys.push(q);
        });
        var tp = rect(c, w, h, x0, z0, x1, z1, y1);
        if (!tp.some(function (z) { return z[2] <= 1; })) { poly(tp, H.mix(col, "#000000", 0.04), T.RIM, 0.9, 1); polys.push(tp); }
        hits.push([i, polys]);
      }
      pits.forEach(function (o) { box(o[0]); });
      var g = rect(c, w, h, -H.CW / 2 - 2, -H.CD / 2 - 2, H.CW / 2 + 2, H.CD / 2 + 2, 0);
      if (!g.some(function (z) { return z[2] <= 1; })) poly(g, T.ROAD || T.GR, null, 0, 1);
      var sp = []; impl.secPolys = sp;
      H.secs.forEach(function (s) {
        var q = rect(c, w, h, s.cx - s.pw / 2, s.cz - s.ph / 2, s.cx + s.pw / 2, s.cz + s.ph / 2, 0.02);
        if (!q.some(function (z) { return z[2] <= 1; })) { poly(q, H.secColor(s.code), null, 0, T.PA); sp.push([s.code, q]); }
      });
      order.forEach(function (o) { box(o[0]); });
      (S.st.s || []).forEach(function (sym) {   // beams for the pinned stocks
        var j = H.idx[sym]; if (j == null) return;
        var it = items[j], y0 = Math.max(0, e[j]), a0 = H.proj(c, w, h, it.x, y0, it.z), a1 = H.proj(c, w, h, it.x, y0 + 40, it.z);
        if (a0[2] <= 1 || a1[2] <= 1) return;
        ctx.globalAlpha = 0.55; ctx.strokeStyle = S.pinCol(sym); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(a0[0], a0[1]); ctx.lineTo(a1[0], a1[1]); ctx.stroke(); ctx.globalAlpha = 1;
      });
      if (st.ring) for (i = 0; i < n; i++) {
        var r = st.ring[i]; if (r == null || isNaN(r)) continue;
        var rad = Math.max(items[i].w, items[i].d) / 2 + 0.5 + Math.min(Math.abs(r), 30) / 30 * 2.8, pts = [], k, ok = true;
        for (k = 0; k < 28; k++) { var a = k / 28 * Math.PI * 2, q = H.proj(c, w, h, items[i].x + Math.cos(a) * rad, (e[i] > 0 ? e[i] : 0) + 0.25, items[i].z + Math.sin(a) * rad); if (q[2] <= 1) ok = false; pts.push(q); }
        if (ok) poly(pts, null, r >= 0 ? T.RING[0] : T.RING[1], 2.4);
      }
    };
    impl.pick = function (px, py) {
      for (var k = hits.length - 1; k >= 0; k--) { var ps = hits[k][1]; for (var j = 0; j < ps.length; j++) if (inside(ps[j], px, py)) return hits[k][0]; }
      return -1;
    };
    impl.dispose = function () { if (cv.parentNode) cv.parentNode.removeChild(cv); };
    return impl;
  };
})();
