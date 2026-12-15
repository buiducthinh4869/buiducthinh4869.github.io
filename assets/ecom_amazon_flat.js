/* E-commerce atlas, Amazon chapter: the hero's flat picture, used when WebGL 2 is refused (hash gl=flat forces it).
   EC.amFlat(host, data, dark) draws the same columns on a 2D canvas in a fixed oblique view (rows by category, three
   stacked segments, a dashed tick at the landed total). Same small API as the 3D scene: setMode, setRing, setFilter,
   setHover, pick, resize, draw. Not the whole hero: no turning, no camera pass. */
(function () {
  "use strict";
  var E = window.EC;
  if (!E) return;
  E.amFlat = function (host, data, dark) {
    var cv = document.createElement("canvas"), ctx = cv.getContext("2d"), lay = E.amazonLayout(data, false), n = data.c.length;
    cv.className = "ec-flatcv"; host.appendChild(cv);
    var pal = E.amazonColours[dark === false ? "light" : "dark"];
    var st = { mode: 0, ring: false, filter: -1, hover: -1, W: 300, H: 300, dpr: 1 }, rects = [], order = [], i;
    for (i = 0; i < n; i++) order.push(i);
    order.sort(function (a, b) { return lay.z[a] - lay.z[b] || lay.x[a] - lay.x[b]; });       // back (small z) to front
    function hex(c) { return "#" + ("000000" + c.toString(16)).slice(-6); }
    function draw() {
      var W = st.W, H = st.H, k, i2, h, b, m, r, ox = W < 560 ? 54 : 130, hmax = H * 0.3, sh = hmax / 2.5, sd = (H - 16 - hmax) / Math.max(lay.depth, 1), skew = sd * 0.5;
      var sx = Math.max(2, (W - ox - 10 - lay.depth * skew) / Math.max(lay.width, 1)), w = Math.max(1.5, lay.w * sx), seg = [hex(pal.p), hex(pal.s), hex(pal.i)];
      cv.width = Math.round(W * st.dpr); cv.height = Math.round(H * st.dpr); cv.style.width = W + "px"; cv.style.height = H + "px";
      ctx.setTransform(st.dpr, 0, 0, st.dpr, 0, 0);
      ctx.fillStyle = hex(pal.bg); ctx.fillRect(0, 0, W, H);
      rects = [];
      for (k = 0; k < n; k++) {
        i2 = order[k];
        var x0 = ox + lay.x[i2] * sx + lay.z[i2] * skew, yb = 8 + hmax + lay.z[i2] * sd, hs = E.amazonHeights(data, i2, st.mode);
        var dim = st.filter >= 0 && data.c[i2] !== st.filter, tot = 0;
        b = yb;
        for (m = 0; m < 3; m++) {
          h = hs[m] * sh;
          if (h > 0.01) { ctx.fillStyle = dim ? "#1a2a36" : seg[m]; ctx.globalAlpha = st.hover === i2 ? 0.7 : 1; ctx.fillRect(x0 - w / 2, b - h, w, h); ctx.globalAlpha = 1; }
          b -= h; tot += h;
        }
        if (st.ring && st.mode === 2 && !dim) { ctx.fillStyle = hex(pal.ring); ctx.fillRect(x0 - w * 0.9, yb - E.amazonHeights(data, i2, 2)[3] * sh - 0.5, w * 1.8, 1); }
        rects[i2] = [x0 - w / 2, yb - tot, w, Math.max(tot, 2), dim];
      }
      ctx.font = "11px 'Be Vietnam Pro', sans-serif"; ctx.textBaseline = "middle"; ctx.textAlign = "right";
      var last = -99;
      for (r = 0; r < lay.rows.length; r++) {
        var yy = 8 + hmax + lay.rows[r].zc * sd - 3, xx = ox + lay.rows[r].zc * skew - 8;
        if (yy - last < 13) continue;
        last = yy; ctx.fillStyle = "#c4d0d9"; ctx.fillText(E.vi() ? data.cats[r].sh_vi : data.cats[r].sh_en, xx, yy);
      }
    }
    var api = {
      el: cv, canvas: cv,
      resize: function (w, h) { st.W = w; st.H = h; st.dpr = Math.min(2, window.devicePixelRatio || 1); draw(); },
      setMode: function (m) { st.mode = m; draw(); }, setRing: function (on) { st.ring = !!on; draw(); },
      setFilter: function (k) { st.filter = k == null ? -1 : k; draw(); },
      setHover: function (i2) { if (i2 !== st.hover) { st.hover = i2; draw(); } },
      draw: draw, state: st,
      pick: function (px, py) {
        for (var k = n - 1; k >= 0; k--) {
          var i2 = order[k], r = rects[i2];
          if (r && !r[4] && px >= r[0] - 1 && px <= r[0] + r[2] + 1 && py >= r[1] - 1 && py <= r[1] + r[3] + 1)
            return { i: i2, c: data.c[i2], p: data.p[i2], s: data.s[i2], im: data.i[i2], t: data.t[i2] };
        }
        return null;
      },
      dispose: function () { cv.remove(); }
    };
    return api;
  };
})();
