/* Stock atlas hero, part 2 of 6: the stage shared by the 3D and the Canvas 2D renderers (SA.H.makeStage).
   Holds the camera (yaw, pitch, dist, target), the tweens of heights and camera, drag / pinch / keyboard input
   (no wheel zoom, no auto-turn), the HTML labels laid over the canvas, and one projection (H.proj) used by both
   renderers and by the labels. A renderer provides {el, resize(w,h), render(st), pick(px,py), setCols(cols), dispose()}. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  var FOV = 38, RAD = Math.PI / 180;
  H.FOV = FOV;
  H.camHome = function (w, h, is2d) {
    var tf = Math.tan(FOV * RAD / 2), asp = Math.max(0.3, w / h), ph = w < 600;
    var dW = H.CW * (is2d ? 0.54 : 0.62) / (tf * asp), dD = H.CD * (is2d ? 0.54 : 0.78) / tf;
    return { yaw: is2d ? 0 : -0.42, pitch: is2d ? 89 : (ph ? 48 : 38), dist: Math.max(dW, dD, 60) * (ph && !is2d ? 1 : 1), tx: 0, tz: 0 };
  };
  /* project a world point: camera c, canvas w x h; returns [sx, sy, depth] (depth <= 0: behind) */
  H.proj = function (c, w, h, x, y, z) {
    var p = c.pitch * RAD, q = c.yaw;
    var cx = c.tx + c.dist * Math.sin(q) * Math.cos(p), cy = c.dist * Math.sin(p), cz = c.tz + c.dist * Math.cos(q) * Math.cos(p);
    var fx = c.tx - cx, fy = -cy, fz = c.tz - cz, fl = Math.sqrt(fx * fx + fy * fy + fz * fz); fx /= fl; fy /= fl; fz /= fl;
    var rx = -fz, rz = fx, rl = Math.sqrt(rx * rx + rz * rz) || 1; rx /= rl; rz /= rl;           // right = f x up(0,1,0)
    var ux = -rz * fy, uy = rz * fx - rx * fz, uz = rx * fy;                                       // up = right x f
    var dx = x - cx, dy = y - cy, dz = z - cz;
    var zc = dx * fx + dy * fy + dz * fz, xc = dx * rx + dz * rz, yc = dx * ux + dy * uy + dz * uz;
    var tf = Math.tan(FOV * RAD / 2), f = h / 2 / tf;
    return [w / 2 + xc / zc * f, h / 2 - yc / zc * f, zc];
  };
  var ease = function (t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; };

  H.makeStage = function (slot, impl) {
    var st = { impl: impl, el: impl.el, w: 1, h: 1, n: H.items.length, is2d: false, cb: {}, hi: -1, sel: -1 };
    var n = st.n;
    st.cur = new Float32Array(n); st.from = new Float32Array(n); st.to = new Float32Array(n); st.eff = new Float32Array(n);
    st.ring = null; st.cols = new Array(n); st.base = new Array(n); st.k2 = 0; st.k2f = 0; st.k2t = 0;
    st.cam = H.camHome(800, 500, false); st.cf = null; st.ct = null;
    st.labs = []; st.labEl = document.createElement("div"); st.labEl.className = "sa-labs"; slot.appendChild(st.labEl);
    var t0 = 0, dur = 0, raf = 0, drawQ = 0, lastLabKey = "";

    function frame(now) {
      raf = 0;
      var live = false;
      if (dur > 0) {
        var t = Math.min(1, (now - t0) / dur), e = ease(t);
        for (var i = 0; i < n; i++) st.cur[i] = st.from[i] + (st.to[i] - st.from[i]) * e;
        st.k2 = st.k2f + (st.k2t - st.k2f) * e;
        if (st.ct) { var c = st.cam, a = st.cf, b = st.ct; c.yaw = a.yaw + (b.yaw - a.yaw) * e; c.pitch = a.pitch + (b.pitch - a.pitch) * e; c.tx = a.tx + (b.tx - a.tx) * e; c.tz = a.tz + (b.tz - a.tz) * e; c.dist = a.dist * Math.pow(b.dist / a.dist, e); }
        if (t < 1) live = true; else { dur = 0; st.ct = null; }
      }
      draw();
      if (live) raf = requestAnimationFrame(frame);
    }
    function draw() {
      for (var i = 0; i < n; i++) st.eff[i] = st.cur[i] * (1 - st.k2) + (st.k2 > 0 ? 0.12 : 0);
      impl.render(st); placeLabels();
    }
    st.kick = function () { if (!raf) raf = requestAnimationFrame(frame); };
    function start(ms) {
      dur = S.dur(ms); t0 = performance.now();
      if (!dur) { for (var i = 0; i < n; i++) st.cur[i] = st.to[i]; st.k2 = st.k2t; if (st.ct) { var c = st.cam, b = st.ct; c.yaw = b.yaw; c.pitch = b.pitch; c.tx = b.tx; c.tz = b.tz; c.dist = b.dist; st.ct = null; } if (raf) cancelAnimationFrame(raf); raf = 0; draw(); return; }
      for (var j = 0; j < n; j++) st.from[j] = st.cur[j];
      st.k2f = st.k2; if (st.ct) st.cf = { yaw: st.cam.yaw, pitch: st.cam.pitch, tx: st.cam.tx, tz: st.cam.tz, dist: st.cam.dist };
      if (raf) cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
    }
    st.setH = function (arr, ms) { for (var i = 0; i < n; i++) st.to[i] = arr[i] || 0; start(ms == null ? 700 : ms); };
    st.setCol = function (arr) { st.base = arr.slice(); applyCols(); };
    function applyCols() {
      for (var i = 0; i < n; i++) st.cols[i] = st.base[i] || S.C.none;
      [st.hi, st.sel].forEach(function (j) { if (j >= 0) st.cols[j] = H.mix(st.cols[j], H.T.INK, 0.4); });
      impl.setCols(st.cols); st.kick();
    }
    st.setHi = function (i) { if (i === st.hi) return; st.hi = i; applyCols(); };
    st.setSel = function (i) { st.sel = i; applyCols(); };
    st.setRing = function (arr) { st.ring = arr; st.kick(); };
    st.view = function (p, ms) {
      var b = { yaw: st.cam.yaw, pitch: st.cam.pitch, tx: st.cam.tx, tz: st.cam.tz, dist: st.cam.dist };
      for (var k in p) b[k] = p[k];
      b.pitch = Math.max(8, Math.min(89, b.pitch)); b.dist = Math.max(18, Math.min(420, b.dist));
      st.cf = null; st.ct = b; start(ms == null ? 600 : ms);
    };
    st.home = function (ms) { st.view(H.camHome(st.w, st.h, st.is2d), ms); };
    st.set2d = function (on, ms) {
      st.is2d = !!on; st.k2t = on ? 1 : 0;
      var hm = H.camHome(st.w, st.h, st.is2d); st.ct = hm; st.cf = null; start(ms == null ? 700 : ms);
    };
    st.zoom = function (f) { st.view({ dist: (st.ct || st.cam).dist * f }, 220); };
    st.turn = function (dy) { st.view({ yaw: (st.ct || st.cam).yaw + dy }, 220); };
    st.flyTo = function (i) {
      var it = H.items[i], sx = it.sx, size = Math.max(sx.w, sx.h);
      var d = Math.max(34, Math.min(st.cam.dist, size * 1.5 + 22));
      st.view({ tx: sx.cx, tz: sx.cz, dist: d }, 800);
    };
    st.resize = function () {
      var r = slot.getBoundingClientRect(), w = Math.max(160, Math.round(r.width)), h = Math.max(160, Math.round(r.height));
      if (w === st.w && h === st.h) return;
      var first = st.w === 1; st.w = w; st.h = h; impl.resize(w, h);
      if (first) st.cam = H.camHome(w, h, st.is2d); else if (!st.ct) { var hm = H.camHome(w, h, st.is2d); st.cam.dist = hm.dist; }
      draw();
    };

    // ---------------------------------------------------------------- labels (HTML over the canvas)
    /* list: [{key, text, sub, col, x, z, i (stock index, roof) | sec (sector label), cls}] in priority order */
    st.setLabels = function (list) {
      st.labs = list; st.labEl.textContent = "";
      list.forEach(function (l) {
        var e = document.createElement("div"); e.className = "sa-lab" + (l.sec ? " sa-lab-sec" : "") + (l.cls ? " " + l.cls : "");
        if (l.col) e.style.borderLeftColor = l.col;
        var b = document.createElement("b"); b.textContent = l.text; e.appendChild(b);
        if (l.sub) { var sp = document.createElement("span"); sp.textContent = l.sub; e.appendChild(sp); }
        st.labEl.appendChild(e); l.el = e; l.ww = Math.max(40, l.text.length * 7 + 14); l.hh = l.sub ? 32 : 20;
      });
      st.kick();
    };
    function placeLabels() {
      var boxes = [], w = st.w, h = st.h;
      st.labs.forEach(function (l) {
        var y = l.sec ? 0.2 : (st.eff[l.i] > 0 ? st.eff[l.i] : 0.2);
        var p = H.proj(st.cam, w, h, l.x, y + (l.sec ? 0 : 0.4), l.z), ok = p[2] > 1;
        if (ok) {
          var wd = l.ww, x0 = l.sec ? p[0] - wd / 2 : p[0] + 3, y0 = l.sec ? p[1] - 9 : p[1] - l.hh - 4;
          if (l.sec) { var q = H.proj(st.cam, w, h, l.x + l.sw / 2, 0, l.z), q2 = H.proj(st.cam, w, h, l.x - l.sw / 2, 0, l.z); if (Math.abs(q[0] - q2[0]) < wd * 0.8) ok = false; }
          if (ok && (x0 < -4 || x0 + wd > w + 4 || y0 < 0 || y0 + l.hh > h)) ok = false;
          if (ok && !l.force) for (var b = 0; b < boxes.length; b++) { var o = boxes[b]; if (x0 < o[2] && x0 + wd > o[0] && y0 < o[3] && y0 + l.hh > o[1]) { ok = false; break; } }
          if (ok) { boxes.push([x0, y0, x0 + wd, y0 + l.hh]); l.el.style.transform = "translate(" + Math.round(x0) + "px," + Math.round(y0) + "px)"; }
        }
        l.el.style.visibility = ok ? "visible" : "hidden";
      });
    }

    // ---------------------------------------------------------------- input: drag turns (2D: pans), two fingers zoom, keys
    var ptr = {}, np = 0, moved = 0, pd = 0, downT = 0, hov = 0;
    var el = impl.el;
    function pos(e) { var r = el.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    el.addEventListener("pointerdown", function (e) {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      try { el.setPointerCapture(e.pointerId); } catch (x) { /* ignore */ }
      ptr[e.pointerId] = [e.clientX, e.clientY]; np = Object.keys(ptr).length;
      if (np === 1) { moved = 0; downT = Date.now(); }
      if (np === 2) { var k = Object.keys(ptr); pd = Math.hypot(ptr[k[0]][0] - ptr[k[1]][0], ptr[k[0]][1] - ptr[k[1]][1]); }
      if (st.ct) st.ct = null;
    });
    el.addEventListener("pointermove", function (e) {
      var p = ptr[e.pointerId];
      if (!p) { if (e.pointerType === "mouse") hover(e); return; }
      var dx = e.clientX - p[0], dy = e.clientY - p[1]; ptr[e.pointerId] = [e.clientX, e.clientY];
      moved += Math.abs(dx) + Math.abs(dy);
      if (np === 1) {
        if (moved < 6 && Date.now() - downT < 500) return;
        if (e.pointerType === "mouse") hide();
        if (st.is2d) { var s = st.cam.dist * Math.tan(FOV * RAD / 2) * 2 / st.h; st.cam.tx -= dx * s; st.cam.tz -= dy * s; }
        else { st.cam.yaw -= dx * 0.007; st.cam.pitch = Math.max(10, Math.min(86, st.cam.pitch + dy * 0.25)); }
        st.kick();
      } else if (np === 2) {
        var k = Object.keys(ptr), d = Math.hypot(ptr[k[0]][0] - ptr[k[1]][0], ptr[k[0]][1] - ptr[k[1]][1]);
        if (pd > 0 && d > 0) { st.cam.dist = Math.max(18, Math.min(420, st.cam.dist * pd / d)); st.kick(); }
        pd = d;
      }
    });
    function up(e) {
      var was = ptr[e.pointerId]; delete ptr[e.pointerId]; var left = Object.keys(ptr).length;
      if (was && np === 1 && left === 0 && e.type === "pointerup" && moved < 8 && Date.now() - downT < 600) {
        var q = pos(e), i = impl.pick(q[0], q[1], st); if (st.cb.pick) st.cb.pick(i, e);
      }
      np = left;
    }
    el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up);
    function hover(e) {
      if (hov) return; hov = requestAnimationFrame(function () {
        hov = 0; var q = pos(e), i = impl.pick(q[0], q[1], st);
        st.setHi(i); if (st.cb.hover) st.cb.hover(i, e);
      });
    }
    function hide() { st.setHi(-1); if (st.cb.leave) st.cb.leave(); }
    el.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") hide(); });
    st.keys = function (e) {
      var k = e.key, c = st.ct || st.cam;
      if (k === "ArrowLeft") st.turn(-0.2); else if (k === "ArrowRight") st.turn(0.2);
      else if (k === "ArrowUp") st.view({ pitch: c.pitch + 6 }, 160); else if (k === "ArrowDown") st.view({ pitch: c.pitch - 6 }, 160);
      else if (k === "+" || k === "=") st.zoom(0.8); else if (k === "-" || k === "_") st.zoom(1.25); else if (k === "Home") st.home(400); else return;
      e.preventDefault();
    };
    var ro = null; if ("ResizeObserver" in window) { ro = new ResizeObserver(function () { st.resize(); }); ro.observe(slot); } else window.addEventListener("resize", st.resize);
    st.dispose = function () { if (ro) ro.disconnect(); else window.removeEventListener("resize", st.resize); if (raf) cancelAnimationFrame(raf); impl.dispose(); if (st.labEl.parentNode) st.labEl.parentNode.removeChild(st.labEl); };
    return st;
  };
})();
