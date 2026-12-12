/* Housing atlas: elevated metro in 3D. H.rail(map) -> {set(lines), show(on)}; H.rail.fromMetro(m) turns one city of
   metro.json into lines {ref, path: [[lon, lat], ...], st: [[lon, lat], ...], tun: [s0, s1] (metres along the path, or null)}.
   Drawn as fill-extrusions: pillars every 420 m, a deck with a dark track on top, a pale platform at each station and one
   three-car train per line that runs station to station (dwells at each, turns back at the ends). The train moves only
   while the map is in 3D, on screen and the tab is visible, never under reduced motion (it then waits at a middle station).
   The first stretch of HCMC line 1 (Ben Thanh to past Ba Son) runs underground, so it has no deck and the train hides there.
   Sizes are set in screen pixels (far larger than life at city zoom), so the deck and the train always read clearly. Used by the section 1 map (housing_map.js) and the
   section 9 metro map (housing_maps4.js). Needs housing_core.js. */
(function () {
  "use strict";
  var H = window.Housing;
  if (!H) return;
  // sizes in screen pixels, turned into metres at the current zoom (scale()), so the railway always stands out clearly:
  // deck 8 to 10 px above the ground (heights look taller than widths at a 55 degree tilt), train cars 30 px long; rebuilt when a zoom changes the scale by more than 15%
  var D = { b0: 8, b1: 10, trk: 0.6, car: 24, gap: 2.5, th: 5, wd: 8, wt: 2.6, wp: 12, lp: 26, pil: 3.2, sp: 20, wc: 6.5 }, NCAR = 3;
  var B0, B1, TRK, CAR, GAP, TH, SC = 1;
  function scale(map) {   // metres per screen pixel at the centre of the view
    var c = map.getCenter(), p0 = map.project(c), p1 = map.project([c.lng + 1000 / (K * Math.cos(c.lat * Math.PI / 180)), c.lat]);
    SC = 1000 / Math.max(1, Math.hypot(p1.x - p0.x, p1.y - p0.y));
    B0 = D.b0 * SC; B1 = D.b1 * SC; TRK = D.trk * SC; CAR = D.car * SC; GAP = D.gap * SC; TH = D.th * SC;
  }
  var COL = { pil: "#9a9488", deck: "#c9c3b6", plat: "#ece8df", trk: "#3a3f44", tr: "#1f5f7a", nose: "#23272b" };
  var K = 111320;

  function scale0(o) { SC = o; B0 = D.b0 * SC; B1 = D.b1 * SC; TRK = D.trk * SC; CAR = D.car * SC; GAP = D.gap * SC; TH = D.th * SC; }
  function geo(path) {   // local metres around the first point, cumulative distance
    var lat0 = path[0][1], c = Math.cos(lat0 * Math.PI / 180), P = path.map(function (p) { return [(p[0] - path[0][0]) * K * c, (p[1] - lat0) * K]; }), S = [0];
    for (var i = 1; i < P.length; i++) S.push(S[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    return { P: P, S: S, L: S[S.length - 1], ll: function (x, y) { return [path[0][0] + x / (K * c), lat0 + y / K]; } };
  }
  function at(G, s) {   // point and unit tangent at distance s
    s = Math.max(0, Math.min(G.L, s));
    var i = 1; while (i < G.S.length - 1 && G.S[i] < s) i++;
    var a = G.P[i - 1], b = G.P[i], d = (G.S[i] - G.S[i - 1]) || 1, t = (s - G.S[i - 1]) / d, tx = (b[0] - a[0]) / d, ty = (b[1] - a[1]) / d;
    return { x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t, tx: tx, ty: ty };
  }
  function proj(G, x, y) {   // distance along the path of the point nearest (x, y), and how far off it lies
    var best = 0, bd = 1e12;
    for (var i = 1; i < G.P.length; i++) {
      var a = G.P[i - 1], b = G.P[i], dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / l2));
      var px = a[0] + dx * t, py = a[1] + dy * t, d = Math.hypot(x - px, y - py);
      if (d < bd) { bd = d; best = G.S[i - 1] + Math.sqrt(l2) * t; }
    }
    return [best, bd];
  }
  function strip(G, s0, s1, w) {   // polygon of half width w along the path from s0 to s1
    var pts = [s0]; G.S.forEach(function (s) { if (s > s0 && s < s1) pts.push(s); }); pts.push(s1);
    var L = [], R = [];
    pts.forEach(function (s) { var q = at(G, s), nx = -q.ty * w, ny = q.tx * w; L.push(G.ll(q.x + nx, q.y + ny)); R.push(G.ll(q.x - nx, q.y - ny)); });
    var ring = L.concat(R.reverse()); ring.push(ring[0]);
    return { type: "Polygon", coordinates: [ring] };
  }
  function box(G, s, len, w) { return strip(G, s - len / 2, s + len / 2, w); }
  function feat(g, k, b, h) { return { type: "Feature", properties: { k: k, b: b, h: h }, geometry: g }; }

  H.rail = function (map) {
    var lines = [], on = false, raf = 0, t0 = 0, seen = true, box0 = map.getContainer();
    map.addSource("rail", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    map.addSource("rail-tr", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    var col = ["match", ["get", "k"]]; Object.keys(COL).forEach(function (k) { col.push(k, COL[k]); }); col.push(COL.deck);
    var top = H.mapBase && H.mapBase.firstSymbol ? H.mapBase.firstSymbol(map) : undefined;
    ["rail", "rail-tr"].forEach(function (src) {
      map.addLayer({ id: src + "-x", type: "fill-extrusion", source: src, layout: { visibility: "none" },
        paint: { "fill-extrusion-color": col, "fill-extrusion-base": ["get", "b"], "fill-extrusion-height": ["get", "h"], "fill-extrusion-opacity": 1, "fill-extrusion-vertical-gradient": false } }, top);
    });
    function build() {
      var F = [];
      lines.forEach(function (l) {
        var G = l.G, t = l.tun || [-1, -1];
        function open(s) { return !(s >= t[0] && s <= t[1]); }
        var cuts = [0, G.L]; if (l.tun) cuts = [0, t[0], t[1], G.L].filter(function (s) { return s >= 0 && s <= G.L; });
        for (var i = 1; i < cuts.length; i++) {
          var a = cuts[i - 1], b = cuts[i]; if (b - a < 30 || !open((a + b) / 2)) continue;
          F.push(feat(strip(G, a, b, D.wd * SC / 2), "deck", B0, B1));
          F.push(feat(strip(G, a, b, D.wt * SC / 2), "trk", B1, B1 + TRK));
        }
        for (var s = D.sp * SC / 2; s < G.L; s += D.sp * SC) if (open(s)) F.push(feat(box(G, s, D.pil * SC, D.pil * SC / 2), "pil", 0, B0));
        l.ss.forEach(function (s) { if (open(s)) F.push(feat(box(G, s, D.lp * SC, D.wp * SC / 2), "plat", B0 - 0.5 * SC, B1 + 0.4 * SC)); });
      });
      map.getSource("rail").setData({ type: "FeatureCollection", features: F });
    }
    function plan(l) {   // timetable: hops between stations (1.6 s per km, at least 1.4 s), 1 s dwell, there and back
      var st = l.ss.slice().sort(function (a, b) { return a - b; }), seq = [], T = 0;
      if (st.length < 2) st = [0, l.G.L];
      var stops = st.concat(st.slice(0, -1).reverse());
      for (var i = 1; i < stops.length; i++) {
        var a = stops[i - 1], b = stops[i], d = Math.max(1400, Math.abs(b - a) * 1.6);
        seq.push({ t: T, d: 1000, a: a, b: a }); T += 1000;
        seq.push({ t: T, d: d, a: a, b: b }); T += d;
      }
      l.tt = { seq: seq, T: T, park: st[Math.floor(st.length / 2)] };
    }
    function pos(l, ms) {
      if (!l.tt.seq.length) return { s: l.tt.park, dir: 1 };
      var m = ms % l.tt.T, seq = l.tt.seq, i = 0; while (i < seq.length - 1 && seq[i].t + seq[i].d < m) i++;
      var q = seq[i], u = Math.min(1, (m - q.t) / q.d), e = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
      return { s: q.a + (q.b - q.a) * e, dir: q.b >= q.a ? 1 : -1 };
    }
    function train(ms) {
      var F = [];
      lines.forEach(function (l) {
        var p = H.reduced() || !ms ? { s: l.tt.park, dir: 1 } : pos(l, ms), s = p.s, dir = p.dir, t = l.tun;
        for (var c = 0; c < NCAR; c++) {
          var mid = s - dir * (c - 1) * (CAR + GAP);
          if (mid < CAR / 2 || mid > l.G.L - CAR / 2 || (t && mid > t[0] - CAR / 2 && mid < t[1] + CAR / 2)) continue;   // off the ends or in the tunnel
          F.push(feat(box(l.G, mid, CAR, D.wc * SC / 2), "tr", B1 + TRK, B1 + TRK + TH));
          if (c === 0 || c === NCAR - 1) F.push(feat(box(l.G, mid + (c === 0 ? dir : -dir) * (CAR / 2 - CAR * 0.06), CAR * 0.12, D.wc * SC / 2 + 2), "nose", B1 + TRK, B1 + TRK + TH * 1.04));
        }
      });
      map.getSource("rail-tr").setData({ type: "FeatureCollection", features: F });
    }
    var lastMs = 0;
    map.on("zoomend", function () { var o = SC; scale(map); if (Math.abs(SC - o) / o > 0.15 && lines.length) { build(); train(lastMs); } else SC = o, scale0(o); });
    function loop(ts) {
      raf = 0;
      if (!on || !seen || document.hidden || H.reduced()) return;
      t0 = t0 || ts; lastMs = ts - t0; train(lastMs);
      raf = requestAnimationFrame(loop);
    }
    function kick() { if (!raf && on && seen && !document.hidden && !H.reduced()) raf = requestAnimationFrame(loop); }
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; kick(); }).observe(box0);
    document.addEventListener("visibilitychange", kick);
    return {
      set: function (ls) {
        lines = (ls || []).filter(function (l) { return l.path && l.path.length > 1; }).map(function (l) {
          var G = geo(l.path), ss = [];
          (l.st || []).forEach(function (p) { var q = proj(G, (p[0] - l.path[0][0]) * K * Math.cos(l.path[0][1] * Math.PI / 180), (p[1] - l.path[0][1]) * K); if (q[1] < 400) ss.push(q[0]); });
          var o = { G: G, ss: ss, tun: null };
          if (l.tunTo) {   // underground from the path end nearest the first named station to 500 m past the second
            var a = proj(G, (l.tunTo[0][0] - l.path[0][0]) * K * Math.cos(l.path[0][1] * Math.PI / 180), (l.tunTo[0][1] - l.path[0][1]) * K)[0],
              b = proj(G, (l.tunTo[1][0] - l.path[0][0]) * K * Math.cos(l.path[0][1] * Math.PI / 180), (l.tunTo[1][1] - l.path[0][1]) * K)[0];
            o.tun = a < b ? [0, Math.min(G.L, b + 500)] : [Math.max(0, b - 500), G.L];
            o.ss = o.ss.filter(function (s) { return s > 60; });
          }
          plan(o); return o;
        });
        scale(map); build(); train(lastMs); kick();
      },
      show: function (v) {
        on = !!v;
        ["rail-x", "rail-tr-x"].forEach(function (id) { if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", on ? "visible" : "none"); });
        if (on) kick();
      }
    };
  };

  H.rail.fromMetro = function (m) {   // one city of metro.json -> rail lines (longest drawn piece of each line, its stations)
    if (!m) return [];
    var by = {};
    m.lines.forEach(function (l) { var k = l.ref || l.name; if (!by[k] || l.coords.length > by[k].coords.length) by[k] = l; });
    return Object.keys(by).map(function (k) {
      var l = by[k], st = m.stations.filter(function (s) {
        return l.coords.some(function (q) { return Math.abs(q[0] - s.lon) * 108000 + Math.abs(q[1] - s.lat) * 111000 < 500; });
      });
      var o = { ref: k, path: l.coords, st: st.map(function (s) { return [s.lon, s.lat]; }) };
      if (k === "L1") {   // HCMC line 1: Ben Thanh, Opera House and Ba Son are underground stations
        var bt = m.stations.filter(function (s) { return /Bến Thành/.test(s.name); })[0], bs = m.stations.filter(function (s) { return /Ba Son/.test(s.name); })[0];
        if (bt && bs) o.tunTo = [[bt.lon, bt.lat], [bs.lon, bs.lat]];
      }
      return o;
    });
  };
})();
