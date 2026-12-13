/* Trade atlas hero, part 2b of 6: the globe without a GPU (TA.H.globe2d). Same API as trade_hero_globe.js, drawn with
   Canvas 2D and d3: an orthographic globe (3D) or an Equal Earth map (2D), land as vector paths cached until the view
   moves, dots computed on the CPU along the same routes (X.R), arcs, flash, ring, outlines and callouts as on the GPU
   globe. Used when WebGL is missing, after the GPU context was lost twice, or on request (hash gl=flat). If frames
   take too long (slow machine), the dots give way to static lines, as under reduced motion. (Thinh, 2026-12-14:
   everyone should see the atlas whatever the hardware.) */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X || !window.d3) return;
  var RAD = Math.PI / 180;

  X.globe2d = function (host) {
    return Promise.all([X.ready, fetch("data/carbon/geo.json").then(function (r) { return r.json(); }), X.load("country_tone")]).then(function (a) {
      return make(host, a[1], a[2]);
    });
  };
  function rewind(feats) {   // polygons wound the wrong way cover the whole sphere for d3 (see trade_hero_globe.js)
    feats.forEach(function (f) {
      var g = f.geometry; if (!g) return;
      (g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : []).forEach(function (c) {
        if (d3.geoArea({ type: "Polygon", coordinates: c }) > 2 * Math.PI) c.forEach(function (r) { r.reverse(); });
      });
    });
  }

  function make(host, topo, toneF) {
    var G = { flat: true, rim: { value: 0 } }, phone = X.phone(), dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    var reduced = X.reduced(), slow = false;
    var box = T.el("div", "th-gl th-flat"); host.appendChild(box);
    var cv = T.el("canvas", "th-cv"); cv.setAttribute("role", "img"); box.appendChild(cv);
    var ctx = cv.getContext("2d"), labs = T.el("div", "th-labs"); box.appendChild(labs);
    var lc = document.createElement("canvas"), lx = lc.getContext("2d");   // land layer, redrawn when the view moves
    G.box = box; G.cv = cv;
    var feats = topojson.feature(topo, topo.objects.geo).features.filter(function (f) { return f.properties && f.properties.t === "c"; });
    rewind(feats); G.feats = feats;
    var bounds = feats.map(function (f) { return d3.geoBounds(f); }), fIdx = {};
    if (!X.cid) { X.cid = {}; X.ciso = []; }
    feats.forEach(function (f, i) { var k = f.properties.k; (fIdx[k] = fIdx[k] || []).push(i); if (X.cid[k] == null) { X.cid[k] = X.ciso.length; X.ciso.push(k); } });
    var toneOf = (toneF && toneF.t) || {}; X.toneOf = toneOf;
    var st = { lon0: 60, lat0: 22, shift: 0, zoom: 1, panY: 0, morph: 0, morphTo: 0, dirty: true };
    G.st = st;
    var W = 1, H = 1, ortho = d3.geoOrthographic().clipAngle(90).precision(0.6), flatP = d3.geoEqualEarth().precision(0.6);
    var land = { mode: "map", y: X.Y1 }, hovIso = null, focIso = null, selSet = [], hideNames = {}, landKey = "";
    function proj() { return st.morph > 0.5 ? flatP : ortho; }
    function fit() {
      ortho.rotate([-st.lon0, -st.lat0]).scale(Math.min(W, H) * 0.44 * st.zoom).translate([W / 2, H / 2 - st.shift * H]);
      flatP.rotate([-st.lon0, 0]).scale(1).translate([0, 0]);
      var b = d3.geoPath(flatP).bounds({ type: "Sphere" }), s = Math.min(W / (b[1][0] - b[0][0]), H / (b[1][1] - b[0][1])) * 0.97 * st.zoom;
      flatP.scale(s).translate([W / 2, H / 2 + st.panY * s - st.shift * H]);
    }
    // [lon, lat] -> {x, y, f (1 front, 0 hidden)}: the orthographic formula by hand (it runs for every dot every frame)
    var c0 = { sl: 0, cl: 1, R: 1, cx: 0, cy: 0 };
    function prep() { c0.sl = Math.sin(st.lat0 * RAD); c0.cl = Math.cos(st.lat0 * RAD); c0.R = ortho.scale(); var t = ortho.translate(); c0.cx = t[0]; c0.cy = t[1]; }
    function P(lon, lat) {
      if (st.morph > 0.5) { var q = flatP([lon, lat]); return q ? { x: q[0], y: q[1], f: 1 } : { x: 0, y: 0, f: 0 }; }
      var dl = (lon - st.lon0) * RAD, la = lat * RAD, cla = Math.cos(la), sla = Math.sin(la), cd = Math.cos(dl);
      var cosc = c0.sl * sla + c0.cl * cla * cd;
      return { x: c0.cx + c0.R * cla * Math.sin(dl), y: c0.cy - c0.R * (c0.cl * sla - c0.sl * cla * cd), f: cosc > 0.05 ? 1 : cosc > 0 ? cosc / 0.05 : 0 };
    }
    G.P = P;

    // ---------------------------------------------------------------- land
    G.expScale = function (y) {
      var CX = (T.C && T.C.X) || {}, yi = y - X.Y0, mx = 1e5;
      Object.keys(CX).forEach(function (k) { if (CX[k][yi] > mx) mx = CX[k][yi]; });
      var ip = d3.interpolateRgb(X.EXPR[0], X.EXPR[1]);
      return { lo: 1e5, hi: mx, f: function (v) { return ip(Math.max(0, Math.min(1, Math.log(v / 1e5) / Math.log(mx / 1e5)))); } };
    };
    function fillOf(k, es) {
      if (es) { var CX = (T.C && T.C.X) || {}, v = CX[k] && CX[k][land.y - X.Y0]; return v > 0 ? es.f(Math.max(v, 1e5)) : X.NOEX; }
      return (G.landFill && G.landFill(k)) || (G.selFill && G.selFill.indexOf(k) >= 0 ? X.SELF : X.TONES[(toneOf[k] || 0) % 5]);
    }
    var nameRank = null;
    function names(path) {   // the names of the larger countries, in front only, none over another or a callout's country
      if (!nameRank) {
        var CX = (T.C && T.C.X) || {};
        nameRank = Object.keys(X.PTS || {}).filter(function (k) { return CX[k]; })
          .sort(function (a, b) { return (CX[b][CX[b].length - 1] || 0) - (CX[a][CX[a].length - 1] || 0); }).slice(0, phone ? 30 : 60);
      }
      var boxes = [], fs = phone ? 10 : 11;
      lx.font = "500 " + fs + 'px "Be Vietnam Pro", system-ui, sans-serif'; lx.textAlign = "center"; lx.textBaseline = "middle"; lx.lineJoin = "round";
      nameRank.forEach(function (k) {
        if (hideNames[k]) return;
        var pt = X.PTS[k], q = P(pt[0], pt[1]), nm = T.cname(k);
        if (q.f < 1 || !nm) return;
        var w = lx.measureText(nm).width, b = [q.x - w / 2 - 2, q.y - fs * 0.7, q.x + w / 2 + 2, q.y + fs * 0.7];
        if (boxes.some(function (o) { return b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]; })) return;
        boxes.push(b);
        lx.lineWidth = 3; lx.strokeStyle = X.NHALO; lx.strokeText(nm, q.x, q.y); lx.fillStyle = X.NAME; lx.fillText(nm, q.x, q.y);
      });
    }
    function drawLand() {
      var key = [st.lon0.toFixed(2), st.lat0.toFixed(2), st.zoom.toFixed(3), st.panY.toFixed(3), st.shift, st.morph > 0.5, W, H].join();
      if (key === landKey) return;
      landKey = key;
      lc.width = Math.round(W * dpr); lc.height = Math.round(H * dpr);
      lx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var path = d3.geoPath(proj(), lx), es = land.mode === "exp" ? G.expScale(land.y) : null;
      lx.beginPath(); path({ type: "Sphere" }); lx.fillStyle = X.OCEAN; lx.fill();
      feats.forEach(function (f) { lx.beginPath(); path(f); lx.fillStyle = fillOf(f.properties.k, es); lx.fill(); });
      lx.beginPath(); feats.forEach(function (f) { path(f); }); lx.lineWidth = 0.6; lx.strokeStyle = X.BORDER; lx.globalAlpha = 0.8; lx.stroke(); lx.globalAlpha = 1;
      if (!dragging) names(path);
    }
    function repaint() { landKey = ""; st.dirty = true; kick(); }
    G.setLand = function (mode, y) {
      if (land.mode === mode && (mode !== "exp" || land.y === y)) { land.y = y; return; }
      land.mode = mode; land.y = y; repaint();
    };
    G.land = function () { return land.mode; };
    G.repaint = repaint;
    G.retheme = repaint;
    G.setShare = function (m) {
      var mx = 0; if (m) Object.keys(m).forEach(function (k) { mx = Math.max(mx, m[k]); });
      var ramp = d3.interpolateRgb(X.LAND, X.SHARE), had = !!G.landFill;
      G.landFill = m ? function (k) { var s = m[k]; return s > 0 && mx > 0 ? ramp(Math.sqrt(s / mx)) : X.LAND; } : null;
      if (m || had) repaint();
    };
    T.onLang(function () { nameRank = null; repaint(); });

    // ---------------------------------------------------------------- dots (on the CPU)
    var cur = {}, dots = [], fadeT0 = 0, fadeDur = 1;
    G.setItems = function (list, unit, ms) {
      st.unit = unit; X.alloc(list, unit);
      var nxt = {}; list.forEach(function (it) { if (it.route >= 0) nxt[it.key] = it; });
      dots = [];
      Object.keys(nxt).forEach(function (k) {
        var it = nxt[k], h = X.hash(k), spd = X.SPEED / X.R.len[it.route], col = it.col || X.GCOL[it.g], a = it.a == null ? 1 : it.a;
        for (var d = 0; d < it.n; d++) dots.push({ it: it, r: it.route, ph: (h + d * 0.6180339) % 1, sp: spd, col: col, a: a, sz: it.big || 1, x: 0, y: 0, on: false });
      });
      dots.sort(function (p, q) { return p.col < q.col ? -1 : p.col > q.col ? 1 : 0; });   // one fillStyle per colour
      cur = nxt; fadeT0 = performance.now(); fadeDur = reduced ? 1 : (ms == null ? 500 : ms);
      G.items = list; st.dirty = true; kick();
    };
    G.dotCount = function () { return dots.length; };
    function drawDots(now) {
      var t = now / 1000, k = Math.min(1, (now - fadeT0) / fadeDur), s = phone ? 2.4 : 2.2, prev = null, ll = X.R.ll, NS = X.NS;
      ctx.globalAlpha = 1;
      for (var n = 0; n < dots.length; n++) {
        var d = dots[n], u = (t * d.sp + d.ph) % 1, f = u * 63, i0 = f | 0, w = f - i0, i1 = Math.min(63, i0 + 1), b = d.r * NS * 2;
        var q = P(ll[b + i0 * 2] * (1 - w) + ll[b + i1 * 2] * w, ll[b + i0 * 2 + 1] * (1 - w) + ll[b + i1 * 2 + 1] * w);
        d.on = q.f > 0.5; d.x = q.x; d.y = q.y;
        if (!d.on) continue;
        var a = d.a * k * q.f * (focIso && d.it.e !== focIso && d.it.i !== focIso ? 0.2 : 1);
        if (a < 0.02) continue;
        if (d.col !== prev) { ctx.fillStyle = d.col; prev = d.col; }
        ctx.globalAlpha = a; var z = s * d.sz; ctx.fillRect(q.x - z / 2, q.y - z / 2, z, z);
      }
      ctx.globalAlpha = 1;
    }

    // ---------------------------------------------------------------- lines, outlines, effects, callouts
    var fx = [], arcs = [], arcT0 = 0, arcDur = 1, drawn = [], labItems = [];
    function routeLL(r, a, b) {
      var out = [], base = r * X.NS * 2, n0 = Math.max(0, Math.floor(a * 63)), n1 = Math.min(63, Math.ceil(b * 63));
      for (var n = n0; n <= n1; n++) out.push([X.R.ll[base + n * 2], X.R.ll[base + n * 2 + 1]]);
      return out;
    }
    function line(coords) { ctx.beginPath(); d3.geoPath(proj(), ctx)({ type: "LineString", coordinates: coords }); ctx.stroke(); }
    function pts(coords) { return coords.map(function (c) { return P(c[0], c[1]); }); }
    G.flash = function (routes) {
      if (reduced || slow || !routes.length) return;
      var seen = {}; fx.push({ t0: performance.now(), dur: 800, routes: routes.filter(function (r) { if (seen[r] || r < 0) return false; seen[r] = 1; return true; }) }); kick();
    };
    G.ring = function (lon, lat) { if (reduced || slow) return; fx.push({ t0: performance.now(), dur: 1500, ring: [lon, lat] }); kick(); };
    G.setArcs = function (list, ms) {
      var old = {}; arcs.forEach(function (o) { old[o.key] = o; });
      arcs = (list || []).filter(function (o) { return o.route >= 0; }).map(function (o) { var p = old[o.key]; o.w0 = p ? p.w : 0; o.h0 = p ? p.halo || 0 : 0; return o; });
      arcs.sort(function (a, b) { return a.w - b.w; });
      arcT0 = performance.now(); arcDur = reduced ? 1 : (ms || 600); st.dirty = true; kick();
    };
    G.arcList = function () { return arcs; };
    function drawArcs(now) {
      var k = Math.min(1, (now - arcT0) / arcDur);
      ctx.lineCap = "round"; ctx.lineJoin = "round";
      arcs.forEach(function (o) {
        var co = routeLL(o.route, 0, 1), dim = focIso && o.e !== focIso && o.i !== focIso ? 0.2 : 1;
        var h = o.h0 + ((o.halo || 0) - o.h0) * k, w = o.w0 + (o.w - o.w0) * k;
        if (w < 0.3 && h < 0.3) return;
        if (h > 0.5) { ctx.globalAlpha = 0.3 * dim; ctx.strokeStyle = X.HALO; ctx.lineWidth = h; line(co); }
        ctx.globalAlpha = (o.a == null ? 0.9 : o.a) * dim; ctx.strokeStyle = o.col; ctx.lineWidth = Math.max(0.6, w); line(co);
        drawn.push({ it: o.info, p: pts(co), w: Math.max(w, h) });
      });
      ctx.globalAlpha = 1;
    }
    function staticLines() {   // reduced motion or a slow machine: one line per route, width = value
      var by = {};
      Object.keys(cur).forEach(function (k) {
        var it = cur[k], ia = it.a == null ? 1 : it.a, o = by[it.route] || (by[it.route] = { v: 0, it: it, best: it, a: 0 });
        var ba = o.best.a == null ? 1 : o.best.a;
        if (ia > ba || (ia === ba && it.v > o.best.v)) o.best = it;
        o.v += it.v; o.a = Math.max(o.a, ia);
      });
      var arr = Object.keys(by).map(function (r) { return by[r]; }), u = st.unit || 1;
      arr.sort(function (a, b) { return a.a - b.a || a.v - b.v; });
      ctx.lineCap = "round";
      arr.forEach(function (o) {
        var co = routeLL(o.it.route, 0, 1), dim = focIso && o.it.e !== focIso && o.it.i !== focIso ? 0.2 : 1;
        ctx.globalAlpha = Math.min(0.85, 0.2 + 0.65 * o.a) * dim; ctx.strokeStyle = o.best.col || X.GCOL[o.best.g];
        ctx.lineWidth = 0.5 + 0.4 * Math.sqrt(o.v / u); line(co);
        drawn.push({ it: o.best, p: pts(co), w: ctx.lineWidth });
      });
      ctx.globalAlpha = 1;
    }
    function outline(iso, col, w) {
      var path = d3.geoPath(proj(), ctx);
      (fIdx[iso] || []).forEach(function (fi) { ctx.beginPath(); path(feats[fi]); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.stroke(); });
    }
    G.setSel = function (list) { selSet = list || []; st.dirty = true; kick(); };
    G.setLabels = function (list) {
      var hid = {}; list.slice(0, 4).forEach(function (o) { hid[o.iso] = 1; });
      if (Object.keys(hid).sort().join() !== Object.keys(hideNames).sort().join()) { hideNames = hid; landKey = ""; }
      labs.textContent = ""; labItems = list.slice(0, 4).map(function (o) {
        var d = T.el("div", "th-lab" + (o.iso === "VNM" ? " th-vn" : "")); d.appendChild(T.el("b", null, o.h)); if (o.s) d.appendChild(T.el("span", null, o.s));
        labs.appendChild(d); return { o: o, el: d };
      });
      st.dirty = true; kick();
    };
    function placeLabels() {
      var boxes = [], OFF = [[22, -30], [-22, -30], [22, 26], [-22, 26], [34, -4], [-34, -4]], b0 = box.getBoundingClientRect();
      box.querySelectorAll(".th-ctl").forEach(function (e) { var r = e.getBoundingClientRect(); if (r.width) boxes.push([r.left - b0.left, r.top - b0.top, r.right - b0.left, r.bottom - b0.top]); });
      var nObs = boxes.length;
      labItems.forEach(function (L) {
        var pt = X.PTS[L.o.iso], el = L.el;
        if (!pt) { el.hidden = true; return; }
        var q = P(pt[0], pt[1]);
        if (q.f < 0.6 || q.x < 0 || q.y < 0 || q.x > W || q.y > H) { el.hidden = true; return; }
        el.hidden = false; var w = el.offsetWidth, h = el.offsetHeight, ok = null;
        for (var i = 0; i < OFF.length && !ok; i++) {
          var x = q.x + OFF[i][0] - (OFF[i][0] < 0 ? w : 0), y = q.y + OFF[i][1] - h / 2, b = [x, y, x + w, y + h];
          if (b[0] < 4 || b[1] < 4 || b[2] > W - 4 || b[3] > H - 4) continue;
          if (boxes.some(function (c) { return b[0] < c[2] + 4 && b[2] > c[0] - 4 && b[1] < c[3] + 4 && b[3] > c[1] - 4; })) continue;
          ok = b;
        }
        if (!ok) { el.hidden = true; return; }
        boxes.push(ok); el.style.transform = "translate(" + Math.round(ok[0]) + "px," + Math.round(ok[1]) + "px)";
        var ax = ok[0] > q.x ? ok[0] : ok[2], ay = Math.max(ok[1], Math.min(ok[3], q.y));
        [[X.OVD, 3, 3.5, 0.6], [X.OVL, 1, 2.5, 0.85]].forEach(function (s) {
          ctx.globalAlpha = s[3]; ctx.strokeStyle = ctx.fillStyle = s[0]; ctx.lineWidth = s[1];
          ctx.beginPath(); ctx.moveTo(q.x, q.y); ctx.lineTo(ax, ay); ctx.stroke(); ctx.beginPath(); ctx.arc(q.x, q.y, s[2], 0, 7); ctx.fill();
        }); ctx.globalAlpha = 1;
      });
      G.labelBoxes = boxes.slice(nObs);
    }
    function effects(now) {
      fx = fx.filter(function (e) { return now - e.t0 < e.dur; });
      fx.forEach(function (e) {
        var t = (now - e.t0) / e.dur;
        if (e.ring) {
          ctx.lineWidth = 2.5; ctx.strokeStyle = X.OVL; ctx.globalAlpha = (1 - t) * 0.9;
          ctx.beginPath(); d3.geoPath(proj(), ctx)(d3.geoCircle().center(e.ring).radius(Math.max(0.5, 175 * t))()); ctx.stroke();
        } else {
          var head = Math.min(1, t * 1.25), tail = Math.max(0, head - 0.35);
          ctx.lineCap = "round"; ctx.strokeStyle = X.FLASH; ctx.globalAlpha = t < 0.8 ? 1 : (1 - t) * 5; ctx.lineWidth = 2.6;
          e.routes.forEach(function (r) { line(routeLL(r, tail, head)); });
        }
      });
      ctx.globalAlpha = 1;
    }

    // ---------------------------------------------------------------- picking
    function pickLine(mx, my) {
      for (var n = drawn.length - 1; n >= 0; n--) {
        var L = drawn[n], lim = Math.max(6, L.w / 2 + 3);
        for (var i = 1; i < L.p.length; i++) {
          var a = L.p[i - 1], b = L.p[i]; if (a.f < 0.5 || b.f < 0.5 || Math.abs(b.x - a.x) > W / 2) continue;
          var dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy, t = l2 ? Math.max(0, Math.min(1, ((mx - a.x) * dx + (my - a.y) * dy) / l2)) : 0;
          if (Math.hypot(a.x + t * dx - mx, a.y + t * dy - my) < lim) return L.it;
        }
      }
      return null;
    }
    G.countryAt = function (lon, lat) {
      for (var i = 0; i < feats.length; i++) {
        var bb = bounds[i];
        if (lat < bb[0][1] || lat > bb[1][1]) continue;
        if (bb[0][0] <= bb[1][0] && (lon < bb[0][0] || lon > bb[1][0])) continue;
        if (d3.geoContains(feats[i], [lon, lat])) return feats[i].properties.k;
      }
      return null;
    };
    G.unproject = function (mx, my) {
      var p = proj(), ll = p.invert([mx, my]);
      if (!ll || !isFinite(ll[0]) || !isFinite(ll[1])) return null;
      if (st.morph < 0.5 && d3.geoDistance(ll, [st.lon0, st.lat0]) > Math.PI / 2) return null;
      if (st.morph > 0.5) { var q = p(ll); if (!q || Math.hypot(q[0] - mx, q[1] - my) > 1) return null; }
      return ll;
    };
    function pick(ev) {
      var r = cv.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top, best = null, bd = 64;
      if (!reduced && !slow) dots.forEach(function (d) {
        if (!d.on || d.a < 0.5 || (focIso && d.it.e !== focIso && d.it.i !== focIso)) return;
        var q = (d.x - mx) * (d.x - mx) + (d.y - my) * (d.y - my); if (q < bd) { bd = q; best = d; }
      });
      if (best) return { flow: best.it };
      var li = pickLine(mx, my); if (li) return { flow: li };
      var ll = G.unproject(mx, my); if (!ll) return {};
      var iso = G.countryAt(ll[0], ll[1]); return iso ? { iso: iso } : {};
    }
    G.pick = pick;

    // ---------------------------------------------------------------- interaction
    var drag = null, pointers = {}, pinch = null, dragging = false, hovT = 0, go = null;
    cv.style.touchAction = "pan-y";
    cv.addEventListener("pointerdown", function (ev) {
      pointers[ev.pointerId] = [ev.clientX, ev.clientY];
      var ids = Object.keys(pointers);
      if (ids.length === 2) { var a = pointers[ids[0]], b = pointers[ids[1]]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: st.zoom }; drag = null; }
      else { go = null; drag = { x: ev.clientX, y: ev.clientY, lon: st.lon0, lat: st.lat0, py: st.panY, moved: false }; }
      try { cv.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ }
    });
    cv.addEventListener("pointermove", function (ev) {
      if (pointers[ev.pointerId]) pointers[ev.pointerId] = [ev.clientX, ev.clientY];
      if (pinch) {
        var ids = Object.keys(pointers); if (ids.length < 2) return;
        var a = pointers[ids[0]], b = pointers[ids[1]]; G.zoom(pinch.z * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d); return;
      }
      if (drag) {
        var dx = ev.clientX - drag.x, dy = ev.clientY - drag.y;
        if (Math.abs(dx) + Math.abs(dy) > 3) { drag.moved = true; dragging = true; }
        var k = st.morph > 0.5 ? 360 / (W * st.zoom) : 180 / (Math.PI * Math.min(W, H) * 0.44 * st.zoom);
        st.lon0 = ((drag.lon - dx * k + 540) % 360 + 360) % 360 - 180;
        if (ev.pointerType !== "touch") {
          if (st.morph < 0.5) st.lat0 = Math.max(-60, Math.min(75, drag.lat + dy * k));
          else st.panY = drag.py + dy / (flatP.scale() || 1);
        }
        st.dirty = true; kick(); if (G.onTurn) G.onTurn(st.lon0); return;
      }
      if (ev.pointerType === "mouse") { var now = performance.now(); if (now - hovT > 40) { hovT = now; if (G.onPick) G.onPick(pick(ev), ev); } }
    });
    function up(ev) {
      var wasTap = drag && !drag.moved && ev.type === "pointerup";
      delete pointers[ev.pointerId]; if (Object.keys(pointers).length < 2) pinch = null;
      drag = null; if (dragging) { dragging = false; landKey = ""; st.dirty = true; kick(); }
      if (wasTap && G.onTap) G.onTap(pick(ev), ev);
    }
    cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
    cv.addEventListener("pointerleave", function (ev) { if (!drag && ev.pointerType === "mouse") { G.hover(null); T.tip.hide(); } });
    cv.addEventListener("wheel", function (ev) { if (!(ev.ctrlKey || ev.metaKey)) return; ev.preventDefault(); G.zoom(st.zoom * Math.exp(-ev.deltaY * 0.0025)); }, { passive: false });
    G.goTo = function (lon, lat, ms, zoom) {
      var d = ((lon - st.lon0 + 540) % 360 + 360) % 360 - 180;
      go = { t0: performance.now(), dur: reduced ? 0 : (ms == null ? 1100 : ms), lon0: st.lon0, dl: d, lat0: st.lat0, dt: lat - st.lat0, z0: st.zoom, dz: (zoom || st.zoom) - st.zoom, py0: st.panY }; kick();
    };
    function stepGo(now) {
      if (!go) return;
      var t = go.dur ? Math.min(1, (now - go.t0) / go.dur) : 1, e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      st.lon0 = ((go.lon0 + go.dl * e + 540) % 360 + 360) % 360 - 180; st.lat0 = go.lat0 + go.dt * e; st.zoom = go.z0 + go.dz * e; st.panY = go.py0 * (1 - e); st.dirty = true;
      dragging = t < 1;   // names come back when the move ends
      if (G.onTurn) G.onTurn(st.lon0);
      if (t >= 1) { go = null; landKey = ""; }
    }
    G.setShift = function (f) { st.shift = f; st.dirty = true; kick(); };
    G.zoom = function (z) { go = null; st.zoom = Math.max(st.morphTo > 0.5 ? 1 : 0.6, Math.min(4, z)); st.dirty = true; kick(); };
    G.turn = function (lon) { go = null; st.lon0 = lon; st.dirty = true; kick(); };
    G.is2d = function () { return st.morphTo === 1; };
    G.view2d = function (on) { st.morphTo = st.morph = on ? 1 : 0; if (on && st.zoom < 1) st.zoom = 1; st.panY = 0; landKey = ""; st.dirty = true; kick(); };
    G.hover = function (iso) { if (iso === hovIso) return; hovIso = iso; st.dirty = true; kick(); };
    G.focus = function (iso) { focIso = iso || null; st.dirty = true; kick(); if (G.onFocus) G.onFocus(focIso); };
    G.focused = function () { return focIso; };

    // ---------------------------------------------------------------- loop
    var raf = 0, visible = true, frames = 0, fpsT = performance.now(), slowN = 0;
    G.fps = 0;
    function still() { return reduced || slow; }
    function needLoop() { return !still() || fx.length || go || performance.now() - arcT0 < arcDur || performance.now() - fadeT0 < fadeDur; }
    function kick() { if (!raf && visible && !G.paused) raf = requestAnimationFrame(frame); }
    G.kick = kick;
    G.pause = function (on) { G.paused = !!on; if (!on) { st.dirty = true; kick(); } };
    function frame(now) {
      raf = 0;
      if (G.paused) return;
      var t0 = performance.now();
      stepGo(now); fit(); prep(); drawLand();
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = X.SPACE; ctx.fillRect(0, 0, cv.width, cv.height); ctx.drawImage(lc, 0, 0);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawn = [];
      selSet.forEach(function (s) { outline(s[0], X.OVD, 3); });
      selSet.forEach(function (s) { outline(s[0], s[1], 1.5); });
      if (hovIso) outline(hovIso, X.OVL, 1.6);
      if (still()) staticLines(); else drawDots(now);
      drawArcs(now); effects(now); placeLabels();
      st.dirty = false;
      // a machine that needs more than 45 ms a frame for 2 s in a row gets static lines (no moving dots)
      if (!still() && !dragging && performance.now() - t0 > 45) { if (++slowN > 40) { slow = true; G.slow = true; if (G.onSlow) G.onSlow(); } } else slowN = 0;
      frames++; if (now - fpsT > 1000) { G.fps = Math.round(frames * 1000 / (now - fpsT)); frames = 0; fpsT = now; }
      if (needLoop()) raf = requestAnimationFrame(frame);
    }
    function resize() {
      W = Math.max(1, box.clientWidth); H = Math.max(1, box.clientHeight);
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + "px"; cv.style.height = H + "px";
      landKey = ""; st.dirty = true; kick();
      if (G.onResize) G.onResize(W, H);
    }
    G.resize = resize;
    if (window.ResizeObserver) new ResizeObserver(resize).observe(box); else window.addEventListener("resize", resize);
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es.some(function (e) { return e.isIntersecting; }); if (visible) kick(); }).observe(box);
    var rmq = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)");
    if (rmq && rmq.addEventListener) rmq.addEventListener("change", function () { reduced = rmq.matches; st.dirty = true; kick(); });
    G.redraw = function () { st.dirty = true; kick(); };
    if (document.fonts && document.fonts.load) document.fonts.load('500 11px "Be Vietnam Pro"').then(repaint, function () { /* fallback font */ });
    resize();
    return G;
  }
})();
