/* E-commerce atlas, S5 seller countries as a 3D map (EC.map3d), 2026-12-15, after the carbon atlas skyline.
   MapLibre GL 4.7.1 and topojson-client 3.1.0 (jsDelivr, unpkg fallback), country polygons from data/carbon/geo.json.
   Every country drawn with a clear border; each seller country with at least dot_n listings stands as a column on its
   main land part (shrunk around its centre), on a ground tinted with its colour. Height: listings (square-root scale)
   or median price (linear), chosen by the reader; colour: median price class (grey under grey_below listings).
   Labels for the largest sellers and Vietnam; views World, Europe, Asia, Americas; + and -, drag to move, right-drag
   or two fingers to turn; no scroll zoom. The map survives redraws: its box is moved back into the new plot.
   Returns false when WebGL is refused, so the caller draws the flat map. */
(function () {
  "use strict";
  var EC = window.EC, d3 = window.d3;
  if (!EC || !d3) return;
  EC.add({
    m_h: "Column height:", m_hn: "Listings", m_hp: "Median price", m_v_world: "World", m_v_eu: "Europe", m_v_as: "Asia", m_v_am: "Americas",
    m_hint: "Drag to move; right-drag or two fingers to turn; + and − to zoom. Point at a country for its numbers.",
    m_kn: "Taller column = more listings (square-root scale, so small sellers stay visible)", m_kp: "Taller column = higher median price"
  }, {
    m_h: "Chiều cao cột:", m_hn: "Số tin đăng", m_hp: "Giá trung vị", m_v_world: "Thế giới", m_v_eu: "Châu Âu", m_v_as: "Châu Á", m_v_am: "Châu Mỹ",
    m_hint: "Kéo để di chuyển; kéo chuột phải hoặc hai ngón để xoay; + và − để phóng to. Rê chuột lên một nước để xem số liệu.",
    m_kn: "Cột càng cao = càng nhiều tin đăng (thang căn bậc hai, để người bán nhỏ vẫn thấy được)", m_kp: "Cột càng cao = giá trung vị càng cao"
  });
  var ML = "4.7.1", CDN = ["https://cdn.jsdelivr.net/npm/", "https://unpkg.com/"], libP = null;
  function tag(t, a) {
    return new Promise(function (ok, bad) {
      var e = document.createElement(t); Object.keys(a).forEach(function (k) { e[k] = a[k]; });
      e.onload = ok; e.onerror = function () { e.remove(); bad(new Error(a.src || a.href)); }; document.head.appendChild(e);
    });
  }
  function libs() {
    if (libP) return libP;
    function from(i) {
      if (i >= CDN.length) return Promise.reject(new Error("maplibre"));
      var b = CDN[i], need = [];
      if (!window.maplibregl) need.push(tag("script", { src: b + "maplibre-gl@" + ML + "/dist/maplibre-gl.js" }), tag("link", { rel: "stylesheet", href: b + "maplibre-gl@" + ML + "/dist/maplibre-gl.css" }));
      if (!window.topojson) need.push(tag("script", { src: b + "topojson-client@3.1.0/dist/topojson-client.min.js" }));
      return Promise.all(need).then(function () { return window.maplibregl; }, function () { return from(i + 1); });
    }
    libP = from(0); libP.catch(function () { libP = null; }); return libP;
  }
  function glOK() { try { var c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch (e) { return false; } }
  var geoP = null;
  function geo() {
    if (!geoP) geoP = fetch((EC.D.indexOf("/E-commerce/") === 0 ? "/buiducthinh4869.github.io/" : "") + "data/carbon/geo.json").then(function (r) { if (!r.ok) throw new Error("geo"); return r.json(); });
    geoP.catch(function () { geoP = null; }); return geoP;
  }
  function my(lat) { return Math.log(Math.tan(Math.PI / 4 + Math.max(-85, Math.min(85, lat)) * Math.PI / 360)); }
  function iy(v) { return (2 * Math.atan(Math.exp(v)) - Math.PI / 2) * 180 / Math.PI; }
  function shrink(q, s) {   // main part of a country, shrunk around its centre in Mercator space
    var g = q.geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
    var big = polys.reduce(function (a, b) { return d3.geoArea({ type: "Polygon", coordinates: b }) > d3.geoArea({ type: "Polygon", coordinates: a }) ? b : a; });
    var c = d3.geoCentroid({ type: "Polygon", coordinates: big }), cy = my(c[1]);
    var bb = d3.geoBounds({ type: "Polygon", coordinates: big });
    if (bb[1][0] - bb[0][0] < 1.6 && bb[1][1] - bb[0][1] < 1.6) {   // tiny countries: a small hexagon so the column can be seen
      var r = 0.75, ring = [];
      for (var k = 0; k <= 6; k++) { var a = k / 6 * 2 * Math.PI; ring.push([c[0] + r * Math.cos(a) / Math.cos(c[1] * Math.PI / 180), c[1] + r * Math.sin(a)]); }
      return { type: "Polygon", coordinates: [ring] };
    }
    return { type: "Polygon", coordinates: big.map(function (ring) { return ring.map(function (p) { return [c[0] + (p[0] - c[0]) * s, iy(cy + (my(p[1]) - cy) * s)]; }); }) };
  }
  var VIEWS = { world: { center: [14, 30], zoom: 1.42, pitch: 45, bearing: -10 }, eu: { center: [16, 49], zoom: 3.1, pitch: 55, bearing: -14 },
    as: { center: [100, 25], zoom: 2.3, pitch: 52, bearing: -10 }, am: { center: [-85, 25], zoom: 1.9, pitch: 50, bearing: -10 } };
  var M = null, mode = "n";   // one map per page, kept across redraws

  EC.map3d = function (host, o) {   // o: {cs (countries to stand), fill(c), card(c), labels: [iso2]}
    if (!glOK()) return false;
    if (!M) M = build(o);
    M.o = o; host.appendChild(M.wrap); M.ui();
    if (M.map) { M.map.resize(); M.paint(); }
    return true;
  };
  function build(o0) {
    var S = { o: o0 }, phn = EC.phone();
    var wrap = EC.el("div", "ec-m3"), bar = EC.el("div", "ec-m3bar"), box0 = EC.el("div", "ec-m3map"), box = EC.el("div", "ec-m3gl"), hint = EC.el("p", "ec-m3hint"), keyN = EC.el("p", "ec-m3key");
    box0.appendChild(box); wrap.appendChild(bar); wrap.appendChild(box0); wrap.appendChild(keyN); wrap.appendChild(hint);
    S.wrap = wrap; var view = "world";
    function seg(opts, cur, fn) {
      var g = EC.el("div", "se-seg"); g.setAttribute("role", "group");
      opts.forEach(function (q) { var b = EC.el("button", null, q[1]); b.type = "button"; b.setAttribute("aria-pressed", String(q[0] === cur)); b.onclick = function () { fn(q[0]); }; g.appendChild(b); });
      return g;
    }
    S.ui = function () {
      bar.textContent = "";
      var a = EC.el("span", "ec-m3l", EC.t("m_h")); bar.appendChild(a);
      bar.appendChild(seg([["n", EC.t("m_hn")], ["p", EC.t("m_hp")]], mode, function (k) { mode = k; S.ui(); S.paint(); }));
      var sp = EC.el("span", "ec-m3sp"); bar.appendChild(sp);
      bar.appendChild(seg(Object.keys(VIEWS).map(function (k) { return [k, EC.t("m_v_" + k)]; }), view, function (k) { view = k; S.ui(); if (S.map) S.map.flyTo(Object.assign({ duration: EC.reduced() ? 0 : 1400 }, VIEWS[k])); }));
      hint.textContent = EC.t("m_hint"); keyN.textContent = EC.t(mode === "n" ? "m_kn" : "m_kp");
    };
    Promise.all([libs(), geo()]).then(function (a) {
      var ml = a[0], G = a[1];
      var feats = window.topojson.feature(G, G.objects.geo).features.filter(function (q) { return q.properties.t === "c"; });
      feats.forEach(function (q, i) { q.id = i + 1; q.properties.id = q.id; });
      var byIso3 = {}; feats.forEach(function (q) { byIso3[q.properties.k] = q; });
      S.byIso3 = byIso3;
      var cols = { type: "FeatureCollection", features: feats.map(function (q) { return { type: "Feature", id: q.id, properties: { id: q.id }, geometry: shrink(q, 0.5) }; }) };
      var land = { type: "FeatureCollection", features: feats };
      var v0 = phn ? { center: [30, 8], zoom: 0.05, pitch: 20, bearing: -4 } : VIEWS.world;
      var map = new ml.Map({
        container: box, attributionControl: false, scrollZoom: false, dragRotate: true, cooperativeGestures: false, touchPitch: false, pitchWithRotate: false,
        renderWorldCopies: false, minZoom: phn ? 0 : 0.9, maxZoom: 6, maxPitch: 65, center: v0.center, zoom: v0.zoom, pitch: v0.pitch, bearing: v0.bearing,
        style: { version: 8, sources: { g: { type: "geojson", data: land, promoteId: "id" }, t: { type: "geojson", data: cols, promoteId: "id" } }, layers: [
          { id: "bg", type: "background", paint: { "background-color": "#dbe6ea" } },
          { id: "land", type: "fill", source: "g", paint: { "fill-color": ["coalesce", ["feature-state", "base"], "#efebe1"] } },
          { id: "border", type: "line", source: "g", paint: { "line-color": "#8f887a", "line-width": ["interpolate", ["linear"], ["zoom"], 0, 0.45, 3, 0.9, 5, 1.3], "line-opacity": 0.85 } },
          { id: "ext", type: "fill-extrusion", source: "t", paint: {
            "fill-extrusion-color": ["coalesce", ["feature-state", "col"], "#c8c5bc"],
            "fill-extrusion-height": ["interpolate", ["exponential", 2], ["zoom"], 0, ["*", 1.6, ["coalesce", ["feature-state", "h"], 0]], 1, ["coalesce", ["feature-state", "h"], 0],
              3, ["*", 0.36, ["coalesce", ["feature-state", "h"], 0]], 5, ["*", 0.12, ["coalesce", ["feature-state", "h"], 0]]],
            "fill-extrusion-opacity": 0.95, "fill-extrusion-vertical-gradient": true } }] }
      });
      S.map = map;
      map.addControl(new ml.NavigationControl({ showCompass: false }), "top-right");
      var marks = [];
      S.paint = function () {
        if (!map.isStyleLoaded()) return;
        var o = S.o, th = EC.meta.thresholds, nmax = d3.max(o.cs, function (c) { return c.listings; }), pmax = d3.max(o.cs, function (c) { return c.listings >= th.grey_below ? c.median_usd : 0; });
        feats.forEach(function (q) { map.setFeatureState({ source: "g", id: q.id }, { base: null }); map.setFeatureState({ source: "t", id: q.id }, { h: 0 }); });
        S.hit = {};
        o.cs.forEach(function (c) {
          var q = byIso3[c.iso3]; if (!q) return;
          var col = o.fill(c), h = mode === "n" ? Math.sqrt(c.listings / nmax) : Math.min(1, c.median_usd / pmax);
          map.setFeatureState({ source: "t", id: q.id }, { h: h * 5.2e6, col: col });
          map.setFeatureState({ source: "g", id: q.id }, { base: d3.interpolateRgb(col, "#efebe1")(0.62) });
          S.hit[q.id] = c;
        });
        marks.forEach(function (m) { m.remove(); }); marks = [];
        o.labels.forEach(function (iso) {
          var c = o.cs.filter(function (x) { return x.iso2 === iso; })[0], q = c && byIso3[c.iso3]; if (!q) return;
          var el = EC.el("div", "ec-m3lab" + (iso === "VN" ? " ec-m3vn" : ""));
          el.appendChild(EC.el("b", null, EC.cname(iso))); el.appendChild(EC.el("span", null, mode === "n" ? EC.nf(c.listings) : EC.usd(c.median_usd)));
          marks.push(new ml.Marker({ element: el, anchor: "bottom" }).setLngLat([c.lon, c.lat]).addTo(map));
        });
      };
      map.on("load", function () {
        map.setLight({ anchor: "map", position: [1.4, 210, 35], intensity: 0.4 });
        try { map.setSky({ "sky-color": "#dbe6ea", "horizon-color": "#dbe6ea", "fog-color": "#dbe6ea", "sky-horizon-blend": 1, "horizon-fog-blend": 1, "fog-ground-blend": 1 }); } catch (e) { /* older MapLibre */ }
        map.resize(); map.jumpTo(v0);   // the box may have been resized or moved while the map loaded
        S.paint();
      });
      map.on("mousemove", function (ev) {
        var f = map.queryRenderedFeatures(ev.point, { layers: ["ext", "land"] }).filter(function (x) { return S.hit && S.hit[x.id]; })[0];
        map.getCanvas().style.cursor = f ? "pointer" : "";
        if (!f) { EC.tip.hide(); return; }
        EC.tip.show(ev.originalEvent, EC.tcard(S.o.card(S.hit[f.id])));
      });
      map.on("mouseout", function () { EC.tip.hide(); });
      map.on("click", function (ev) {
        var f = map.queryRenderedFeatures(ev.point, { layers: ["ext", "land"] }).filter(function (x) { return S.hit && S.hit[x.id]; })[0];
        if (f) EC.tip.show(ev.originalEvent, EC.tcard(S.o.card(S.hit[f.id])));
      });
    }).catch(function (e) { EC.warn(e); box.appendChild(EC.el("p", "ec-empty", "The map could not be loaded. / Không tải được bản đồ.")); });
    S.paint = S.paint || function () {};
    return S;
  }
})();
