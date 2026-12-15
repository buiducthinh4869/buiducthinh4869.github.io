/* E-commerce atlas v2.0, overview hero part 3 of 3: the 2D fallback (EC.ovFlat) when WebGL 2 is refused (or hash
   gl=flat): a static canvas of the explore step for one search term (rows = platforms in design order, price curve,
   p10-p90 bar, median dot, spread at the right), with the term selector. Same JSON as the 3D hero. */
(function () {
  "use strict";
  var E = window.EC, doc = document;
  E.ovFlat = function (host, meta, hero, slot, mode) {
    var wrap = doc.createElement("div"); wrap.className = "ov-flat";
    var bar = doc.createElement("div"); bar.className = "ov-flatbar"; wrap.appendChild(bar);
    var cv = doc.createElement("canvas"); cv.className = "ov-flatcv"; wrap.appendChild(cv);
    host.appendChild(wrap);
    var opts = hero.slots.map(function (r) { return { slot: r.slot, label_en: r.label_en, label_vi: r.label_vi, ok: r.ok, why_en: "fewer than 3 platforms with 30 items", why_vi: "dưới 3 nền tảng có 30 sản phẩm" }; });
    E.slotSelect(bar, opts, slot, function (v) { slot = v; draw(); });
    var X0 = -0.5, X1 = 4.2;
    function draw() {
      var w = host.clientWidth || 600, h = Math.max(260, Math.min(460, w * 0.6)), px = Math.min(2, window.devicePixelRatio || 1);
      cv.width = w * px; cv.height = h * px; cv.style.width = w + "px"; cv.style.height = h + "px";
      var g = cv.getContext("2d"); g.setTransform(px, 0, 0, px, 0, 0); g.clearRect(0, 0, w, h);
      var L = E.phone() ? 64 : 84, R = E.phone() ? 56 : 92, T = 10, B = 40, rh = (h - T - B) / 5;
      var sx = function (lp) { return L + (Math.max(X0, Math.min(X1, lp)) - X0) / (X1 - X0) * (w - L - R); };
      var cells = {}; hero.cells.forEach(function (c) { if (c.slot === slot) cells[c.p] = c; });
      var mx = 0; E.PLAT.forEach(function (p) { var c = cells[p.k]; if (c && c.dens) mx = Math.max(mx, c.dens.m); });
      var gr = hero.grid;
      g.font = "12px 'Be Vietnam Pro', sans-serif"; g.textBaseline = "middle";
      [0, 1, 2, 3].forEach(function (t) {
        var x = sx(t); g.strokeStyle = "#e4e1d8"; g.beginPath(); g.moveTo(x, T); g.lineTo(x, h - B + 4); g.stroke();
        g.fillStyle = "#6b6f72"; g.textAlign = "center"; g.fillText(E.usd(Math.pow(10, t), 0), x, h - B + 16);
      });
      g.fillText(E.t("axis"), sx(1.85), h - B + 32);
      E.PLAT.forEach(function (p, i) {
        var c = cells[p.k], base = T + (i + 1) * rh - 6;
        g.textAlign = "left"; g.fillStyle = p.col; g.beginPath(); g.arc(8, base - 6, 5, 0, 7); g.fill();
        g.fillStyle = "#23272b"; g.fillText(E.pname(p.k), 18, base - 6);
        if (c && c.dens) {
          var d = E.dens(c.dens), fill = mode === "disc" ? (p.k === "etsy" ? "#b9b5ac" : "#cf7a37") : p.col;
          g.beginPath(); g.moveTo(sx(X0), base);
          for (var k = 0; k < d.length; k++) { var lp = gr.lo + k * gr.step; if (lp < X0 || lp > X1) continue; g.lineTo(sx(lp), base - d[k] / mx * (rh - 10)); }
          g.lineTo(sx(X1), base); g.closePath(); g.globalAlpha = 0.2; g.fillStyle = fill; g.fill(); g.globalAlpha = 1;
          g.strokeStyle = p.col; g.lineWidth = 1.5; g.stroke();
        }
        if (c && c.p10) { g.fillStyle = p.col; g.fillRect(sx(Math.log10(c.p10)), base + 2, sx(Math.log10(c.p90)) - sx(Math.log10(c.p10)), 3); }
        if (c && c.p50) { g.fillStyle = "#23272b"; g.beginPath(); g.arc(sx(Math.log10(c.p50)), base + 3, 3.5, 0, 7); g.fill(); }
        g.fillStyle = "#23272b"; g.textAlign = "left";
        g.fillText(!c || c.status === "few" || c.status === "out" ? E.t("few_cell") : c.status === "median" ? E.t("median_only") : E.times(c.spread), w - R + 8, base - 6);
      });
    }
    draw(); E.onLang(draw); E.onWidth(draw);
    return { draw: draw };
  };
})();
