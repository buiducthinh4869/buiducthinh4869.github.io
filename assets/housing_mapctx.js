/* Housing atlas 4.0: H.m4.ctx(map, o), the context layers of the section 9 metro map and the section 10 flood map
   (ward borders, former-district and ward names in the reader's language, every metro line and station, city centre).
   Split from housing_maps4.js on 2026-12-13 (file size rule); loaded right after it. Returns {set(city, wardsGeoJSON), vis(on)}. */
(function () {
  "use strict";
  var H = window.Housing, M4 = H && H.m4;
  if (!M4) return;
  var INK = "#23272b", PAPER = "#faf9f5", CB = { hn: [105.8522, 21.0285], hcm: [106.698, 10.7725] };
  M4.ctx = function (map, o) {
    o = o || {};
    var top = H.mapBase.firstSymbol(map), under = o.under && map.getLayer(o.under) ? o.under : top, metro = null, cur = null;
    ["cx-w", "cx-wl", "cx-dl", "cx-m", "cx-cbd"].forEach(function (id) { map.addSource(id, { type: "geojson", data: { type: "FeatureCollection", features: [] } }); });
    map.addLayer({ id: "cx-wline-w", type: "line", source: "cx-w", paint: { "line-color": "#ffffff", "line-opacity": 0.9, "line-width": ["interpolate", ["linear"], ["zoom"], 9, 1.2, 14, 2.6] } }, under);
    map.addLayer({ id: "cx-wline", type: "line", source: "cx-w", paint: { "line-color": INK, "line-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.38, 13, 0.6], "line-width": ["interpolate", ["linear"], ["zoom"], 9, 0.45, 14, 1.1] } }, under);
    if (o.metro !== false) {
      map.addLayer({ id: "cx-m-case", type: "line", source: "cx-m", filter: ["==", ["geometry-type"], "LineString"], layout: { "line-cap": "round", "line-join": "round" },
        paint: { "line-color": PAPER, "line-width": ["interpolate", ["linear"], ["zoom"], 10, 3.5, 15, 7] } });
      map.addLayer({ id: "cx-m-line", type: "line", source: "cx-m", filter: ["==", ["geometry-type"], "LineString"], layout: { "line-cap": "round", "line-join": "round" },
        paint: { "line-color": "#6b6f72", "line-width": ["interpolate", ["linear"], ["zoom"], 10, 1.6, 15, 3.2] } });
      map.addLayer({ id: "cx-m-st", type: "circle", source: "cx-m", filter: ["==", ["geometry-type"], "Point"],
        paint: { "circle-color": PAPER, "circle-stroke-color": "#6b6f72", "circle-stroke-width": 1.4, "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 2.2, 15, 4.5] } });
    }
    map.addLayer({ id: "cx-wlbl", type: "symbol", source: "cx-wl", minzoom: 11.4,
      layout: { "text-field": ["get", "t"], "text-font": ["Noto Sans Regular"], "text-size": ["interpolate", ["linear"], ["zoom"], 11.4, 10, 14, 12.5], "symbol-sort-key": ["-", 0, ["get", "n"]], "text-padding": 3, "text-max-width": 7 },
      paint: { "text-color": "#2b2f33", "text-halo-color": "rgba(250,249,245,0.92)", "text-halo-width": 1.5 } });
    map.addLayer({ id: "cx-dlbl", type: "symbol", source: "cx-dl", maxzoom: 11.4,
      layout: { "text-field": ["get", "t"], "text-font": ["Noto Sans Bold"], "text-size": ["interpolate", ["linear"], ["zoom"], 9, 10.5, 11.4, 12.5], "symbol-sort-key": ["-", 0, ["get", "n"]], "text-padding": 4, "text-max-width": 7 },
      paint: { "text-color": "#33373b", "text-halo-color": "rgba(250,249,245,0.95)", "text-halo-width": 1.7 } });
    map.addLayer({ id: "cx-cbd-pt", type: "circle", source: "cx-cbd", paint: { "circle-color": PAPER, "circle-radius": 6, "circle-stroke-color": INK, "circle-stroke-width": 2 } });
    map.addLayer({ id: "cx-cbd-in", type: "circle", source: "cx-cbd", paint: { "circle-color": INK, "circle-radius": 1.8 } });
    map.addLayer({ id: "cx-cbd-lbl", type: "symbol", source: "cx-cbd", layout: { "text-field": ["get", "t"], "text-font": ["Noto Sans Bold"], "text-size": 12, "text-anchor": "left", "text-offset": [0.9, 0] },
      paint: { "text-color": INK, "text-halo-color": PAPER, "text-halo-width": 1.6 } });
    function names() {
      if (!cur) return;
      var g = cur.g, byD = {};
      g.features.forEach(function (f) {
        var p = f.properties; if (!p.c || !p.d_old) return;
        var d = byD[p.d_old] = byD[p.d_old] || { x: 0, y: 0, k: 0, n: 0 }; d.x += p.c[0]; d.y += p.c[1]; d.k++; d.n += p.n || 0;
      });
      map.getSource("cx-wl").setData({ type: "FeatureCollection", features: g.features.filter(function (f) { return f.properties.c; }).map(function (f) {
        return { type: "Feature", properties: { t: H.pn(f.properties.name, true), n: f.properties.n || 0 }, geometry: { type: "Point", coordinates: f.properties.c } };
      }) });
      map.getSource("cx-dl").setData({ type: "FeatureCollection", features: Object.keys(byD).map(function (d) {
        var q = byD[d]; return { type: "Feature", properties: { t: H.pn(d, true), n: q.n }, geometry: { type: "Point", coordinates: [q.x / q.k, q.y / q.k] } };
      }) });
      map.getSource("cx-cbd").setData({ type: "FeatureCollection", features: [{ type: "Feature", properties: { t: (H.lang() === "vi" ? "Trung tâm thành phố" : "City centre") }, geometry: { type: "Point", coordinates: CB[cur.c] } }] });
      if (metro && metro[cur.c]) {
        var m = metro[cur.c], F = m.lines.map(function (l) { return { type: "Feature", properties: { t: H.line(l.name) }, geometry: { type: "LineString", coordinates: l.coords } }; });
        m.stations.forEach(function (s) { F.push({ type: "Feature", properties: { t: H.pn(s.name) }, geometry: { type: "Point", coordinates: [s.lon, s.lat] } }); });
        map.getSource("cx-m").setData({ type: "FeatureCollection", features: o.metro === false ? [] : F });
      }
    }
    H.load("metro").then(function (m) { metro = m; names(); }, function () {});
    H.onLang(names);
    return {
      set: function (c, g) { cur = { c: c, g: g }; map.getSource("cx-w").setData(g); names(); },
      vis: function (on) { ["cx-wline-w", "cx-wline", "cx-wlbl", "cx-dlbl", "cx-cbd-pt", "cx-cbd-in", "cx-cbd-lbl", "cx-m-case", "cx-m-line", "cx-m-st"].forEach(function (id) { if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", on ? "visible" : "none"); }); }
    };
  };
})();
