/* E-commerce atlas hero, part 3 of 3: a still 2D picture of the explore view (EC.flat), drawn on a canvas under the
   "no WebGL" note so the hero is never empty. Same data and rules as step 5: the country's top terms by listings,
   rank 1 at the back (top), rest of the world as a light fill with its line, the country as a dark curve where it
   has at least ridge_n listings, an arrow from the rest-of-world median to the country's median (dot_n or more),
   signed gap at the arrow head, price on a log axis. Redrawn on width, language and theme change by its caller (v2.1: both
   themes, the same colour roles as the 3D scene, E.tcol). */
(function () {
  "use strict";
  var E = window.EC;
  if (!E) return;
  E.flat = function (host, iso, top) {
    E.core().then(function () { draw(host, iso, top); }).catch(E.warn);
  };
  function draw(host, iso, top) {
    host.textContent = "";
    var C = E.ridges.countries[iso], th = E.meta.thresholds, grid = E.grid, G0 = grid[0], G1 = grid[grid.length - 1];
    var rows = E.terms.filter(function (t) { return C.t[t.i].n >= th.dot_n; }).sort(function (a, b) { return C.t[b.i].n - C.t[a.i].n || a.i - b.i; }).slice(0, top);
    var w = Math.max(280, host.clientWidth || 600), phone = w < 600, lw = phone ? 96 : 170, rh = phone ? 30 : 38, hh = rh * 2.1;
    var h = 30 + hh + rows.length * rh + 34, dpr = Math.min(2, window.devicePixelRatio || 1);
    var cv = E.el("canvas", "ec-flatcv"); cv.width = w * dpr; cv.height = h * dpr; cv.style.width = w + "px"; cv.style.height = h + "px";
    cv.setAttribute("role", "img"); host.appendChild(cv);
    var ctx = cv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var tk = E.theme(), dk = tk === "dark", INK = dk ? "#f4f1e8" : "#23272b", MUT = dk ? "#9fb0bd" : "#6b6f72", RUL = dk ? "#22323f" : "#e4e1d8";
    var tc = function (t, k, fb) { return E.tcol ? E.tcol(t, k, tk) : fb; };
    host.style.background = dk ? "#0b1620" : "#faf9f5"; ctx.fillStyle = dk ? "#0b1620" : "#faf9f5"; ctx.fillRect(0, 0, w, h);
    var x0 = lw + 8, x1 = w - 12, X = function (lp) { return x0 + (lp - G0) / (G1 - G0) * (x1 - x0); };
    var dmax = 0;
    rows.forEach(function (t) { var d = E.dens(C.t[t.i].r.d); for (var i = 0; i < d.length; i++) dmax = Math.max(dmax, d[i]); });
    var Y = function (d) { return Math.min(hh * 1.2, d / dmax * hh); };
    ctx.font = "12px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textBaseline = "middle";
    [0, 1, 2, 3, 4].forEach(function (k) {
      if (k < G0 || k > G1) return;
      var x = X(k); ctx.strokeStyle = RUL; ctx.beginPath(); ctx.moveTo(x, 20); ctx.lineTo(x, h - 26); ctx.stroke();
      ctx.fillStyle = MUT; ctx.textAlign = "center";
      ctx.fillText(E.vi() ? E.nf(Math.pow(10, k)) + " US$" : "US$" + E.nf(Math.pow(10, k)), x, h - 14);
    });
    function curve(d, base) {
      ctx.beginPath(); ctx.moveTo(X(grid[0]), base);
      for (var i = 0; i < grid.length; i++) ctx.lineTo(X(grid[i]), base - Y(d[i]));
      ctx.lineTo(X(G1), base);
    }
    rows.forEach(function (t, k) {
      var base = 30 + hh + k * rh, row = C.t[t.i], rest = row.r;
      curve(E.dens(rest.d), base); ctx.fillStyle = tc(t, "rf", t.light); ctx.globalAlpha = 0.95; ctx.fill(); ctx.globalAlpha = 1;
      ctx.strokeStyle = tc(t, "rl", t.line); ctx.lineWidth = 1.2; ctx.stroke();
      if (row.d) { curve(E.dens(row.d), base); ctx.fillStyle = tc(t, "cf", t.dark); ctx.globalAlpha = 0.85; ctx.fill(); ctx.globalAlpha = 1; ctx.strokeStyle = tc(t, "cl", t.dark); ctx.lineWidth = 2; ctx.stroke(); }
      var a = X(Math.log10(rest.p50)), b = X(Math.log10(row.p50)), y = base + 5, dir = b >= a ? 1 : -1;
      ctx.strokeStyle = INK; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(a, y); ctx.lineTo(b, y); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(b, y); ctx.lineTo(b - dir * 6, y - 3.5); ctx.lineTo(b - dir * 6, y + 3.5); ctx.closePath(); ctx.fillStyle = INK; ctx.fill();
      if (!row.d) { ctx.beginPath(); ctx.arc(b, y, 3.5, 0, 7); ctx.fillStyle = tc(t, "dot", t.dark); ctx.fill(); }
      ctx.textAlign = dir > 0 ? "left" : "right"; ctx.fillStyle = INK;
      ctx.fillText(E.spct(row.p50 / rest.p50 - 1), b + dir * 6, y);
      ctx.textAlign = "right"; ctx.fillStyle = tc(t, "txt", INK);
      var s = phone ? E.tlabel(t) : "#" + (k + 1) + " " + E.tlabel(t) + " · " + E.nf(row.n);
      while (ctx.measureText(s).width > lw - 4 && s.length > 4) s = s.slice(0, -2) + "…";
      ctx.fillText(s, lw, base - 4);
    });
    cv.setAttribute("aria-label", E.cname(iso));
  }
})();
