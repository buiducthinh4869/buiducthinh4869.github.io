/* E-commerce atlas, chapter "Tiki and Lazada": the still 2D picture of the hero, used when WebGL 2 is refused (VN.flat).
   The same ridges as the 3D view drawn flat (Canvas 2D, one row per search term, cheapest Tiki median at the bottom, the
   fills of the back rows first), for the same step, platform and colour mode, in the chosen theme. Lazada is the dashed
   outline over Tiki's fill when both are shown. No animation. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN;
  if (!E || !V) return;
  function dec(l, m) { var s = atob(l.q), d = new Float32Array(s.length), mm = l.m || m; for (var i = 0; i < s.length; i++) d[i] = s.charCodeAt(i) / 255 * mm; return d; }
  V.flat = function (host, RD, o) {
    host.textContent = "";
    var w = Math.max(280, host.clientWidth || host.parentNode.clientWidth || 600), phone = w < 520, d = Math.min(2.5, window.devicePixelRatio || 1);
    var T = V.TH[o.theme || E.theme()], n = RD.order.length, rh = phone ? 11 : 15, hm = rh * 3.2, top = 30 + hm * 0.4, left = phone ? 6 : 120, right = 10, bot = phone ? 40 : 52;
    var h = Math.round(top + n * rh + hm * 0.2 + bot), cv = V.el("canvas", "ec-flatcv");
    cv.width = Math.round(w * d); cv.height = Math.round(h * d); cv.style.width = w + "px"; cv.style.height = h + "px";
    cv.setAttribute("role", "img"); cv.setAttribute("aria-label", E.t("fig_alt", { n: n }));
    host.appendChild(cv);
    var ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.fillStyle = T.bg; ctx.fillRect(0, 0, w, h); ctx.textBaseline = "middle";
    var G = RD.grid, G1 = G.lo + G.step * (G.n - 1), pw = w - left - right, i;
    function x(lp) { return left + (lp - G.lo) / (G1 - G.lo) * pw; }
    var HS = hm / 2.2, CAP = hm * 1.1;
    function hgt(v) { return CAP * Math.tanh(v * HS / CAP); }
    var base0 = top + n * rh;   // baseline of the front row
    ctx.font = "10px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = "center";
    for (var lp = Math.ceil(G.lo); lp <= G1; lp++) {
      if (phone && (lp - Math.ceil(G.lo)) % 2) continue;
      ctx.strokeStyle = T.rule; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x(lp), top - hm * 0.3); ctx.lineTo(x(lp), base0 + 4); ctx.stroke();
      ctx.fillStyle = T.muted; ctx.fillText(E.usd(Math.pow(10, lp), lp < 0 ? 1 : 0), x(lp), base0 + 14);
    }
    if (!phone) [1e4, 1e5, 1e6, 1e7].forEach(function (v) { var l2 = Math.log10(v / (RD.vnd_per_usd || 25800)); if (l2 > G.lo && l2 < G1) { ctx.fillStyle = T.muted; ctx.fillText(E.vi() ? (v >= 1e6 ? v / 1e6 + " triệu" : v / 1e3 + " nghìn") + " ₫" : (v >= 1e6 ? v / 1e6 + "m" : v / 1e3 + "k") + " ₫", x(l2), base0 + 27); } });
    ctx.textAlign = "right"; ctx.fillStyle = T.muted; ctx.fillText(E.t("ax_usd"), w - right, h - 8);
    var step = o.step, mode = o.mode, plats = o.plat === "both" ? ["lazada", "tiki"] : [o.plat];
    function poly(ys, base, dash) { ctx.beginPath(); for (var q = 0; q < G.n; q++) { var px = x(G.lo + G.step * q); if (q) ctx.lineTo(px, base - ys[q]); else ctx.moveTo(px, base - ys[q]); } }
    function fillBand(lo, hi, base, col, al) {
      ctx.beginPath();
      for (var q = 0; q < G.n; q++) { var px = x(G.lo + G.step * q); if (q) ctx.lineTo(px, base - hi[q]); else ctx.moveTo(px, base - hi[q]); }
      for (q = G.n - 1; q >= 0; q--) ctx.lineTo(x(G.lo + G.step * q), base - (lo ? lo[q] : 0));
      ctx.closePath(); ctx.globalAlpha = al; ctx.fillStyle = col; ctx.fill(); ctx.globalAlpha = 1;
    }
    function prof(a, sc) { var r = new Float32Array(G.n); for (var q = 0; q < G.n; q++) r[q] = hgt(a[q] * sc); return r; }
    for (var r = n - 1; r >= 0; r--) {
      var slot = RD.order[r], base = top + (n - 1 - r) * rh + hm * 0.0 + rh;
      var pal = V.termCol(o.theme || E.theme(), r, n);
      if (!phone && (r % 2 === 0 || r === n - 1 || slot === o.hl)) {
        ctx.font = (slot === o.hl ? "600 " : "") + "11px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = "right"; ctx.fillStyle = T.ink; ctx.fillText(V.slotLabel(slot), left - 12, base - 3);
        ctx.fillStyle = pal.line; ctx.fillRect(left - 9, base - 6, 6, 6);
      }
      ctx.strokeStyle = T.rule; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(left, base + 0.5); ctx.lineTo(left + pw, base + 0.5); ctx.stroke();
      plats.forEach(function (p) {
        var both0 = plats.length > 1, c = RD.plat[p].cells[slot], dim = o.hl != null && o.hl !== slot ? 0.3 : 1, neutral = (mode === "kind" || mode === "org") && p === "lazada";
        if (c.st !== "full") {
          if (c.p50) { ctx.globalAlpha = dim; ctx.fillStyle = pal.line; ctx.beginPath(); ctx.arc(x(Math.log10(c.p50)), base - 2, 3, 0, 6.2832); ctx.fill(); ctx.globalAlpha = 1; }
          return;
        }
        var line = neutral ? T.axis : (both0 && p === "lazada" ? V.mix(pal.line, T.bg, 0.4) : pal.line), dS = dec(c.s), dO = dec(c.o), yS = prof(dS, 1), yO = prof(dO, 1), sc = plats.length > 1 ? 0.6 : 1;
        if (sc !== 1) { yS = prof(dS, sc); yO = prof(dO, sc); }
        var both = plats.length > 1, solid = !(both && p === "lazada");
        if (!both || p === "tiki") {
          var stackKey = mode === "kind" ? "kd" : mode === "org" ? "og" : "bd", useStack = step === 2 || (step === 4 && mode !== "term");
          if (useStack && c[stackKey]) {
            var arr = mode === "kind" ? T.kind : mode === "org" ? T.org : T.ramp, cum = new Float32Array(G.n), lo = null;
            c[stackKey].forEach(function (l, j) { var L = dec(l, c.s.m); for (var q = 0; q < G.n; q++) cum[q] += L[q]; var hi = prof(cum, sc); fillBand(lo, hi, base, neutral ? T.axis : arr[Math.min(j, arr.length - 1)], 0.95 * dim); lo = hi; });
          } else if (step === 0) fillBand(null, yO, base, neutral ? T.axis : pal.pale, 0.95 * dim);
          else fillBand(null, yS, base, neutral ? T.axis : pal.fill, 0.95 * dim);
          if (step === 3 && c.w) fillBand(null, prof(dec(c.w), sc), base, neutral ? T.axis : pal.w, 0.9 * dim);
        }
        ctx.globalAlpha = dim; ctx.strokeStyle = line; ctx.lineWidth = 1.4;
        if (step >= 1 && step !== 3 && (!both || p === "tiki")) { ctx.globalAlpha = 0.45 * dim; ctx.lineWidth = 1; poly(yO, base); ctx.stroke(); ctx.globalAlpha = dim; ctx.lineWidth = 1.4; }
        ctx.setLineDash(solid ? [] : [4, 3]); poly(step === 0 ? yO : yS, base); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1;
        if (step === 1 && c.o50 && Math.abs(Math.log10(c.p50 / c.o50)) > 0.004 && (!both || p === "tiki")) {
          ctx.globalAlpha = dim; ctx.strokeStyle = T.ink; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x(Math.log10(c.o50)), base + 1.5); ctx.lineTo(x(Math.log10(c.p50)), base + 1.5); ctx.stroke(); ctx.globalAlpha = 1;
        }
      });
    }
  };
})();
