/* E-commerce atlas, Amazon chapter: the hero's flat picture, used when WebGL 2 is refused (hash gl=flat forces it).
   EC.amFlat(host, layers, {theme}) draws the same ridges on a 2D canvas, one row per group (cheapest median at the top, as in the 3D
   scene), three shaded layers (price, + shipping, + import fee), medians, floor arrows with "+US$X", dots for the groups with 5 to 19 pages.
   Same small API as the 3D scene: setStep(1-3), setTheme, setHover, pick, resize, draw, dispose. Both themes, text at device pixels. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am;
  if (!E || !A || !A.rowsOf) return;
  var LY = ["p", "ps", "psi"];
  E.amFlat = function (host, data, o) {
    var cv = document.createElement("canvas"), ctx = cv.getContext("2d"), rows = A.rowsOf(data), nR = rows.length, grid = data.grid, ax = data.axis;
    cv.className = "ec-flatcv"; host.appendChild(cv);
    var st = { step: 1, th: (o && o.theme) || E.theme(), hover: -1, W: 300, H: 300, dpr: 1 }, geo = [];
    var gi0 = Math.max(0, Math.ceil((ax.lo - grid.lo) / grid.step - 1e-9)), gi1 = Math.floor((ax.hi - grid.lo) / grid.step + 1e-9), DM = 0;
    rows.forEach(function (g) {
      if (g.kind !== "dens") return;
      g._d = {}; LY.forEach(function (ly) { var d = E.dens(g.dens[ly]); g._d[ly] = d; for (var q = gi0; q <= gi1; q++) if (d[q] > DM) DM = d[q]; });
    });
    function draw() {
      var W = st.W, H = st.H, P = A.PAL[st.th], phone = W < 560, ml = phone ? 70 : 150, mr = 14, mt = 18, mb = 54, ridge = Math.min(120, H * 0.2), n = nR, k, j, q;
      var dy = n > 1 ? (H - mt - mb - ridge) / (n - 1) : 0, X = function (lg) { return ml + (W - ml - mr) * (lg - ax.lo) / (ax.hi - ax.lo); };
      cv.width = Math.round(W * st.dpr); cv.height = Math.round(H * st.dpr); cv.style.width = W + "px"; cv.style.height = H + "px";
      ctx.setTransform(st.dpr, 0, 0, st.dpr, 0, 0);
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H);
      var fs = phone ? 10.5 : 12; ctx.font = fs + "px 'Be Vietnam Pro', sans-serif"; ctx.textBaseline = "middle";
      A.axTicks(ax.lo, ax.hi, phone).forEach(function (v) {
        var x = X(Math.log10(v)); ctx.strokeStyle = P.grid; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x, mt); ctx.lineTo(x, H - mb + 6); ctx.stroke();
        ctx.fillStyle = P.muted; ctx.textAlign = "center"; ctx.fillText(A.tick(v), x, H - mb + 18);
      });
      ctx.fillStyle = P.muted; ctx.textAlign = "center"; ctx.fillText(E.t(phone ? "ax_short" : "ax_title"), ml + (W - ml - mr) / 2, H - 12);
      geo = [];
      for (k = 0; k < n; k++) {
        var g = rows[k], base = mt + ridge + k * dy, ci = g.ci, hov = st.hover === k, dim = st.hover >= 0 && !hov ? 0.65 : 1;
        geo.push({ y0: base - ridge, y1: base + 6 });
        ctx.globalAlpha = dim;
        ctx.strokeStyle = P.axis; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(ml, base + 0.5); ctx.lineTo(W - mr, base + 0.5); ctx.stroke();
        for (j = 0; j < 3; j++) {
          if (j >= st.step) break;
          var ly = LY[j], col = A.shade(ci, j, st.th), edge = A.edge(ci, j, st.th), mx = X(Math.log10(g.med[ly]));
          if (g.kind === "dens") {
            var d = g._d[ly]; ctx.beginPath(); ctx.moveTo(X(grid.lo + gi0 * grid.step), base);
            for (q = gi0; q <= gi1; q++) ctx.lineTo(X(grid.lo + q * grid.step), base - ridge * 0.96 * d[q] / DM);
            ctx.lineTo(X(grid.lo + gi1 * grid.step), base); ctx.closePath(); ctx.globalAlpha = dim * (j === 0 ? 0.93 : 0.88); ctx.fillStyle = col; ctx.fill(); ctx.globalAlpha = dim;
            ctx.beginPath(); for (q = gi0; q <= gi1; q++) { var xx = X(grid.lo + q * grid.step), yy = base - ridge * 0.96 * d[q] / DM; if (q === gi0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy); }
            ctx.strokeStyle = edge; ctx.lineWidth = 1.2; ctx.stroke();
            ctx.beginPath(); ctx.moveTo(mx, base); ctx.lineTo(mx, base - ridge * 0.5); ctx.strokeStyle = edge; ctx.lineWidth = 1.5; ctx.stroke();
          } else {
            ctx.fillStyle = col; ctx.strokeStyle = edge; ctx.lineWidth = 0.8;
            (g.pts || []).forEach(function (pp, i2) {
              var jy = ((((i2 * 2654435761) >>> 0) % 1000) / 1000 - 0.5) * 5;
              ctx.beginPath(); ctx.arc(X(Math.log10(pp[j])), base - 7 - j * 11 + jy, 3.2, 0, 6.2832); ctx.fill(); ctx.stroke();
            });
            ctx.beginPath(); ctx.moveTo(mx, base - 2 - j * 11); ctx.lineTo(mx, base - 16 - j * 11); ctx.strokeStyle = edge; ctx.lineWidth = 1.5; ctx.stroke();
          }
          if (j > 0) {                                       // floor arrow from the previous layer's median, with its gap
            var xa = X(Math.log10(g.med[LY[j - 1]])), ya = base + 3 + (j - 1) * 0;
            if (mx - xa > 12) {
              ctx.strokeStyle = P.ink; ctx.fillStyle = P.ink; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(xa, ya + j * 0); ctx.lineTo(mx - 4, ya); ctx.stroke();
              ctx.beginPath(); ctx.moveTo(mx, ya); ctx.lineTo(mx - 6, ya - 3); ctx.lineTo(mx - 6, ya + 3); ctx.closePath(); ctx.fill();
            }
          }
        }
        ctx.globalAlpha = 1;
        ctx.fillStyle = A.shade(ci, st.th === "dark" ? 0 : 2, st.th); ctx.textAlign = "right";
        ctx.fillText(A.gname(g, true) + (phone ? "" : " · " + E.int(g.n)), ml - 8, base - 6);
      }
    }
    var api = {
      el: cv, canvas: cv, state: st,
      resize: function (w, h) { st.W = w; st.H = h; st.dpr = Math.min(2.5, window.devicePixelRatio || 1); draw(); },
      setStep: function (k) { st.step = Math.max(1, Math.min(3, k)); draw(); }, setTheme: function (k) { st.th = k === "light" ? "light" : "dark"; draw(); },
      setHover: function (r) { if (r !== st.hover) { st.hover = r; draw(); } }, draw: draw,
      pick: function (px, py) {
        for (var k = nR - 1; k >= 0; k--) if (geo[k] && py >= geo[k].y0 && py <= geo[k].y1) {
          var g = rows[k]; return { title: A.gname(g), rows: A.cardRows(g), col: A.shade(g.ci, 1, st.th), k: g.k, row: k, g: g };
        }
        return null;
      },
      dispose: function () { cv.remove(); }
    };
    return api;
  };
})();
