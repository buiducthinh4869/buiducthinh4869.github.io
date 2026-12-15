/* E-commerce atlas, chapter "Tiki and Lazada": the still 2D picture of the hero, used when WebGL 2 is refused (VN.flat).
   Two panels side by side (Lazada, Tiki), one row per search term, price on a log axis; the dot sits at the selling price
   (at the original price before step 2), a thin line shows the drop, colour as in the 3D view. Canvas 2D, no animation. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN;
  if (!E || !V) return;
  V.flat = function (host, PT, o) {
    host.textContent = "";
    var w = Math.max(280, host.clientWidth || host.parentNode.clientWidth || 600), phone = w < 520, d = Math.min(2, window.devicePixelRatio || 1);
    var rh = phone ? 9 : 12, top = 30, left = phone ? 0 : 110, h = top + 33 * rh + 26, cv = V.el("canvas", "ec-flatcv");
    cv.width = Math.round(w * d); cv.height = Math.round(h * d); cv.style.width = w + "px"; cv.style.height = h + "px";
    cv.setAttribute("role", "img"); cv.setAttribute("aria-label", E.t("h5"));
    host.appendChild(cv);
    var ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.fillStyle = "#0b1620"; ctx.fillRect(0, 0, w, h); ctx.textBaseline = "middle";
    var ax = PT.axis, gap = 14, pw = (w - left - gap - 8) / 2, c = PT.cols, i, k;
    var mode = { platform: 0, band: 1, kind: 2, org: 3 }[o.mode] || 0, PAL = E.VN_PAL[mode];
    function xp(lp, q) { return left + q * (pw + gap) + (lp - ax.lo) / (ax.hi - ax.lo) * pw; }
    ctx.font = "11px 'Be Vietnam Pro', system-ui, sans-serif";
    [0, 1].forEach(function (q) {
      ctx.fillStyle = "#f4f1e8"; ctx.textAlign = "left"; ctx.font = "600 12px 'Be Vietnam Pro', system-ui, sans-serif";
      ctx.fillText(E.pname(q ? "tiki" : "lazada"), xp(ax.lo, q), 10);
      ctx.fillStyle = V.PCOL[q ? "tiki" : "lazada"]; ctx.fillRect(xp(ax.lo, q) - 0, top - 8, 18, 2);
      ctx.strokeStyle = "#24384a"; ctx.fillStyle = "#9fb0bd"; ctx.textAlign = "center"; ctx.font = "10px 'Be Vietnam Pro', system-ui, sans-serif";
      for (var lp = Math.ceil(ax.lo); lp <= ax.hi; lp++) {
        if (phone && (lp - Math.ceil(ax.lo)) % 2) continue;
        ctx.beginPath(); ctx.moveTo(xp(lp, q), top - 4); ctx.lineTo(xp(lp, q), top + 33 * rh); ctx.stroke();
        ctx.fillText(V.usdS(Math.pow(10, lp)), xp(lp, q), top + 33 * rh + 10);
      }
    });
    if (!phone) { ctx.textAlign = "right"; ctx.fillStyle = "#f4f1e8"; ctx.font = "10.5px 'Be Vietnam Pro', system-ui, sans-serif"; for (k = 0; k < 33; k++) ctx.fillText(V.slotLabel(k), left - 6, top + k * rh + rh / 2); }
    for (i = 0; i < PT.n; i++) {
      var q = c.plat[i], s = c.slot[i]; if (o.plat != null && o.plat !== q) continue;
      var dim = o.slot != null && o.slot !== s, y = top + s * rh + rh / 2 + ((i * 7919) % 5 - 2) * (rh / 9), has = c.lo[i] != null;
      var cat = mode === 0 ? (has ? q : 2) : mode === 1 ? c.band[i] : mode === 2 ? (c.kind[i] == null ? 3 : c.kind[i]) : (c.org[i] == null ? 5 : c.org[i]);
      ctx.globalAlpha = dim ? 0.08 : 0.8; ctx.fillStyle = PAL[cat];
      if (o.drop && has) { ctx.strokeStyle = PAL[cat]; ctx.globalAlpha = dim ? 0.04 : 0.25; ctx.beginPath(); ctx.moveTo(xp(c.lo[i], q), y); ctx.lineTo(xp(c.ls[i], q), y); ctx.stroke(); ctx.globalAlpha = dim ? 0.08 : 0.8; }
      ctx.beginPath(); ctx.arc(xp(o.drop || !has ? c.ls[i] : c.lo[i], q), y, phone ? 1.4 : 1.8, 0, 6.2832); ctx.fill();
    }
    ctx.globalAlpha = 1;
  };
})();
