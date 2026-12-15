/* E-commerce atlas v2.0, Shopify chapter, part 4 of 6: the flat map of the hero, used when WebGL 2 is refused (hash gl=flat forces it)
   and for reduced data savers. S.flatView(stage, {H, onHover, onTap}) -> Promise of the same small view object the globe has:
   {box, setSpec(spec, move), setHover(iso3), resize(), destroy()}. One equirectangular canvas: land from data/carbon/geo.json,
   one dot per store, arcs as curves, dashed rings, labels. Drag turns the map sideways (it wraps around); no running dots. */
(function () {
  "use strict";
  var E = window.EC, S = E && E.sh;
  if (!E || !S) return;
  var TOP = 84, BOT = -58;
  function hexa(c, a) { var n = parseInt(c.slice(1), 16); return "rgba(" + (n >> 16 & 255) + "," + (n >> 8 & 255) + "," + (n & 255) + "," + a + ")"; }
  S.flatView = function (stage, o) {
    return S.geo().then(function (geo) {
      var box = S.el("div", "ec-stagebox ec-flatbox"), cv = S.el("canvas", "ec-flatcv sh-flatcv"), ctx = cv.getContext("2d"), pts = S.pts, groups = o.H.groups;
      box.appendChild(cv); stage.appendChild(box);
      var st = { W: 300, Hh: 300, dpr: 1, sp: { step: 1, arcs: [], rings: [], labels: [], focus: -1, view: { lon: -30 } }, lon0: 10, hov: null, land: null, key: "" };
      function geom() {
        var s = E.phone() ? st.Hh / (TOP - BOT) : Math.min(st.W / 360, st.Hh / (TOP - BOT)); return { s: s, ox: st.W / 2, oy: (st.Hh - (TOP - BOT) * s) / 2 };
      }
      function X(lon, g) { return g.ox + (((lon - st.lon0 + 540) % 360 + 360) % 360 - 180) * g.s; }
      function Y(lat, g) { return g.oy + (TOP - lat) * g.s; }
      function land(g) {   // land is painted once per size and centre
        var k = [st.W, st.Hh, st.dpr, Math.round(st.lon0 * 4), E.theme()].join("/");
        if (st.key === k && st.land) return st.land;
        var c = document.createElement("canvas"); c.width = Math.round(st.W * st.dpr); c.height = Math.round(st.Hh * st.dpr);
        var x = c.getContext("2d"); x.setTransform(st.dpr, 0, 0, st.dpr, 0, 0);
        var pl = S.pal(E.theme()); x.fillStyle = pl.sea; x.fillRect(0, 0, st.W, st.Hh);
        S.paintLand(x, geo, function (lo) { return g.ox + (lo - st.lon0) * g.s; }, function (la) { return Y(la, g); }, pl.land, pl.border, 0.6, -1e4, 1e5);
        st.key = k; st.land = c; return c;
      }
      function alphaOf(i, step, foc) {
        var f = pts.flag[i];
        if (step === 2) return f & 1 ? 0.95 : 0.1;
        if (step === 4) return f & 2 ? 0.95 : 0.08;
        if (foc >= 0) return pts.c[i] === foc ? 0.9 : 0.12;
        return step === 3 || step === 5 ? 0.45 : 0.62;
      }
      function draw() {
        var g = geom(), sp = st.sp, W = st.W, Hh = st.Hh, i, j, sz = E.phone() ? 1.5 : 1.7;
        cv.width = Math.round(W * st.dpr); cv.height = Math.round(Hh * st.dpr); cv.style.width = W + "px"; cv.style.height = Hh + "px";
        ctx.setTransform(st.dpr, 0, 0, st.dpr, 0, 0); var PL = S.pal(E.theme()); ctx.fillStyle = PL.bg; ctx.fillRect(0, 0, W, Hh);
        ctx.drawImage(land(g), 0, 0, W, Hh);
        if (st.hov && geo[st.hov]) {
          ctx.strokeStyle = PL.hov; ctx.lineWidth = 1.3;
          geo[st.hov].forEach(function (poly) { poly.forEach(function (r) { ctx.beginPath(); var pen = false, px = 0; r.forEach(function (p, k) { var x = X(p[0], g); if (!k || Math.abs(x - px) > W / 2) ctx.moveTo(x, Y(p[1], g)); else ctx.lineTo(x, Y(p[1], g)); px = x; }); ctx.stroke(); }); });
        }
        var by = {}, a, key;
        for (i = 0; i < pts.n; i++) {
          a = alphaOf(i, sp.step, sp.focus); key = pts.grp[i] + "/" + Math.round(a * 20);
          (by[key] = by[key] || []).push(i);
        }
        Object.keys(by).forEach(function (k) {
          var p = k.split("/"); ctx.fillStyle = hexa(PL.grp[+p[0]], Math.min(1, +p[1] / 20 * PL.am));
          by[k].forEach(function (idx) { ctx.fillRect(X(pts.lon[idx], g) - sz / 2, Y(pts.lat[idx], g) - sz / 2, sz, sz); });
        });
        var nmax = 1; sp.arcs.forEach(function (r) { if (r.n > nmax) nmax = r.n; });
        sp.arcs.slice().sort(function (p, q) { return p.n - q.n; }).forEach(function (r) {
          var x1 = X(r.lon1, g), y1 = Y(r.lat1, g), dl = ((r.lon2 - r.lon1 + 540) % 360 + 360) % 360 - 180, x2 = x1 + dl * g.s, y2 = Y(r.lat2, g), d = Math.hypot(x2 - x1, y2 - y1);
          ctx.strokeStyle = r.col; ctx.globalAlpha = r.hl === false ? 0.3 : 0.7; ctx.lineWidth = 0.7 + 3.6 * Math.sqrt(r.n / nmax);
          ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo((x1 + x2) / 2, Math.min(y1, y2) - d * 0.28, x2, y2); ctx.stroke();
        });
        ctx.globalAlpha = 1;
        sp.rings.forEach(function (r) {
          ctx.strokeStyle = r.col || PL.arc; ctx.globalAlpha = 0.85; ctx.lineWidth = 1 + 4 * (r.share || 0.3); ctx.setLineDash([2, 4]);
          ctx.beginPath(); ctx.arc(X(r.lon, g), Y(r.lat, g), Math.max(5, (r.r || 5) * g.s * 1.2), 0, 7); ctx.stroke(); ctx.setLineDash([]);
        });
        ctx.globalAlpha = 1; ctx.font = "500 " + (E.phone() ? 11 : 12) + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textBaseline = "middle";
        var boxes = [];
        sp.labels.forEach(function (L) {
          var px = X(L.lon, g), py = Y(L.lat, g), w = ctx.measureText(L.text).width, offs = [[8, -10], [8, 12], [-8 - w, -10], [-8 - w, 12]], ok = null;
          for (j = 0; j < offs.length && !ok; j++) {
            var bx = [px + offs[j][0], py + offs[j][1] - 8, px + offs[j][0] + w, py + offs[j][1] + 8];
            if (bx[0] < 4 || bx[2] > W - 4 || bx[1] < 4 || bx[3] > Hh - 4) continue;
            if (boxes.some(function (c) { return bx[0] < c[2] + 3 && bx[2] > c[0] - 3 && bx[1] < c[3] + 3 && bx[3] > c[1] - 3; })) continue;
            ok = bx;
          }
          if (!ok) return; boxes.push(ok);
          ctx.fillStyle = L.em ? PL.em : PL.ink; ctx.strokeStyle = PL.halo; ctx.lineWidth = 3;
          ctx.strokeText(L.text, ok[0], (ok[1] + ok[3]) / 2); ctx.fillText(L.text, ok[0], (ok[1] + ok[3]) / 2);
          ctx.beginPath(); ctx.arc(px, py, 2.2, 0, 7); ctx.fillStyle = PL.ink; ctx.fill();
        });
      }
      function pick(ev) {
        var r = cv.getBoundingClientRect(), g = geom(), x = ev.clientX - r.left, y = ev.clientY - r.top;
        var lon = st.lon0 + (x - g.ox) / g.s, lat = TOP - (y - g.oy) / g.s; lon = ((lon + 540) % 360 + 360) % 360 - 180;
        var k3 = lat > TOP || lat < BOT ? null : S.at(geo, lon, lat);
        return k3 ? { iso3: k3, i: S.i3(k3), lon: lon, lat: lat } : null;
      }
      var drag = null;
      cv.style.touchAction = "pan-y";
      cv.addEventListener("pointerdown", function (ev) { drag = { x: ev.clientX, lon: st.lon0, moved: false }; try { cv.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ } });
      cv.addEventListener("pointermove", function (ev) {
        if (drag) { var dx = ev.clientX - drag.x; if (Math.abs(dx) > 3) drag.moved = true; if (drag.moved) { st.lon0 = drag.lon - dx / geom().s; draw(); } return; }
        if (ev.pointerType === "mouse") o.onHover(ev, pick(ev));
      });
      cv.addEventListener("pointerup", function (ev) { var tap = drag && !drag.moved; drag = null; if (tap) o.onTap(pick(ev), ev); });
      cv.addEventListener("pointerleave", function (ev) { if (!drag && ev.pointerType === "mouse") o.onHover(ev, null); });
      cv.addEventListener("dblclick", function () { st.lon0 = st.sp.view.lon; draw(); });
      var V = {
        box: box,
        setSpec: function (sp) { st.sp = sp; st.lon0 = sp.view.lon; draw(); },
        setTheme: function () { st.key = ""; draw(); },
        setHover: function (k3) { if (k3 !== st.hov) { st.hov = k3; draw(); } },
        resize: function () { st.W = Math.max(1, box.clientWidth); st.Hh = Math.max(1, box.clientHeight); st.dpr = Math.min(2, window.devicePixelRatio || 1); draw(); },
        destroy: function () { box.remove(); }
      };
      if (window.ResizeObserver) new ResizeObserver(function () { V.resize(); }).observe(box); else window.addEventListener("resize", V.resize);
      V.resize();
      return V;
    });
  };
})();
