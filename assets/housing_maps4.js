/* Housing atlas 4.0, the 3D maps of sections 6 (data-hs="nat_map") and 9 (data-hs="metro_map"), drawn as the map of
   section 1: towers shrunk around their own centre (main part only), columns that rise from the ground, an oblique
   light, a tinted ground, borders and names in the reader's language. Also H.m4.ctx(map), the context layers shared
   with the flood map (ward borders, former-district and ward names, metro lines and stations, city centre).
   Loaded after housing_research.js's helpers (H.map3d) are defined and before its mount runs: housing_research.js
   picks H.m4.natMap and H.m4.metroMap when they exist. Needs housing_core.js, housing_mapbase.js, housing_v4.js, d3.
   All text EN and VI; tooltips with textContent (H.card). */
(function () {
  "use strict";
  var H = window.Housing;
  if (!H || !H.v4) return;
  var V = H.v4, INK = V.C.INK, MUTED = V.C.MUTED, ACC = V.C.ACC, PAPER = "#faf9f5";
  var IDX = [0.70, 0.85, 1.00, 1.15, 1.35, 1.70], H3D = 1500, CB = { hn: [105.8522, 21.0285], hcm: [106.698, 10.7725] };
  var TX = {
    en: {
      lvl: "Level", lv_p: "Provinces", lv_d: "Districts", yr: "Year", allY: "All years",
      lgN: "Median asking price per m², adjusted (million VND)", lgNS: "Price per m² (million VND)", few: "Fewer than 5 listings", core: "Hanoi and Ho Chi Minh City: see sections 1 to 5",
      hgtN: "Column height: price per m². Ground colour: the same value.", rankT: "Highest, {y}", rankP: "provinces with 30+ listings", rankU: "million VND per m² · listings",
      nL: "Listings", vL: "Adjusted median per m²", rk: "Rank", of: "of {k}", prov: "Province", none: "No listings", mvn: " million VND",
      lgW: "Ward price index (city = 1.00), houses and land 2024–2026", lgR: "Distance to the nearest station", r1: "1 km", r2: "2 km", r4: "4 km",
      rNote: "The chart above compares listings within 1 km and 1–2 km of a station with listings 2–4 km away.",
      hgtW: "Column height: ward price index. Faded: wards more than 4 km from the line, outside the study.",
      oth: "Other metro lines", st: "Station", stS: "Listings within 1 km, street-located", stA: "Listings within 1 km, all", few5: "fewer than 5",
      wIdx: "Price index (city = 1.00)", wPm: "Median price per m²", wN: "Listings, 2024–2026", wD: "Distance to the nearest station", band: "Ring",
      b_near: "0–1 km (compared)", b_mid: "1–2 km (compared)", b_ctrl: "2–4 km (comparison)", b_out: "beyond 4 km (not used)",
      est: "After opening vs 2–4 km", fewW: "fewer than 5 listings: no figure",
      srcM: "Source: stations and lines from OpenStreetMap; ward price index as section 1 (listings 2024–2026); ward boundaries after July 2025 (vietnamese-provinces-database, MIT); author's calculations.",
      noteM: "Rings: distance to the nearest station of the chosen line. Colour and height: ward price index, as in section 1. Hover or tap a ward or station for its numbers.",
      cbd: "City centre"
    },
    vi: {
      lvl: "Cấp", lv_p: "Tỉnh", lv_d: "Huyện", yr: "Năm", allY: "Mọi năm",
      lgN: "Giá rao trung vị mỗi m², đã điều chỉnh (triệu đồng)", lgNS: "Giá mỗi m² (triệu đồng)", few: "Dưới 5 tin", core: "Hà Nội và TP.HCM: xem các mục 1 đến 5",
      hgtN: "Chiều cao cột: giá mỗi m². Màu nền: cùng giá trị.", rankT: "Cao nhất, {y}", rankP: "tỉnh có từ 30 tin", rankU: "triệu đồng mỗi m² · số tin",
      nL: "Số tin", vL: "Trung vị điều chỉnh mỗi m²", rk: "Thứ hạng", of: "trên {k}", prov: "Tỉnh", none: "Không có tin", mvn: " triệu đồng",
      lgW: "Chỉ số giá phường (thành phố = 1,00), nhà và đất 2024–2026", lgR: "Khoảng cách tới ga gần nhất", r1: "1 km", r2: "2 km", r4: "4 km",
      rNote: "Biểu đồ phía trên so sánh các tin trong 1 km và 1–2 km quanh ga với các tin cách ga 2–4 km.",
      hgtW: "Chiều cao cột: chỉ số giá phường. Mờ: các phường cách tuyến hơn 4 km, ngoài phạm vi nghiên cứu.",
      oth: "Các tuyến metro khác", st: "Ga", stS: "Số tin trong 1 km, định vị theo đường", stA: "Số tin trong 1 km, mọi tin", few5: "dưới 5",
      wIdx: "Chỉ số giá (thành phố = 1,00)", wPm: "Giá trung vị mỗi m²", wN: "Số tin, 2024–2026", wD: "Khoảng cách tới ga gần nhất", band: "Vành",
      b_near: "0–1 km (được so sánh)", b_mid: "1–2 km (được so sánh)", b_ctrl: "2–4 km (nhóm so sánh)", b_out: "xa hơn 4 km (không dùng)",
      est: "Sau khai trương so với 2–4 km", fewW: "dưới 5 tin: không có số",
      srcM: "Nguồn: ga và tuyến từ OpenStreetMap; chỉ số giá phường như mục 1 (tin 2024–2026); ranh giới phường sau tháng 7/2025 (vietnamese-provinces-database, giấy phép MIT); tác giả tính toán.",
      noteM: "Vành: khoảng cách tới ga gần nhất của tuyến đã chọn. Màu và chiều cao: chỉ số giá phường, như mục 1. Di chuột hoặc chạm vào phường hay ga để xem số.",
      cbd: "Trung tâm thành phố"
    }
  };
  function tx(k, o) { var s = TX[H.lang()][k]; if (s == null) s = k; return o ? V.fill(s, o) : s; }

  // ---------------------------------------------------------------- geometry
  function ringA(r) { var a = 0; for (var i = 0, j = r.length - 1; i < r.length; j = i++) a += (r[j][0] + r[i][0]) * (r[j][1] - r[i][1]); return a / 2; }
  function mainPoly(g) { var P = g.type === "Polygon" ? [g.coordinates] : g.coordinates; return P.reduce(function (a, b) { return Math.abs(ringA(b[0])) > Math.abs(ringA(a[0])) ? b : a; }); }
  function centroid(ring) {
    var a = 0, cx = 0, cy = 0;
    for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) { var f = ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1]; a += f; cx += (ring[j][0] + ring[i][0]) * f; cy += (ring[j][1] + ring[i][1]) * f; }
    if (!a) return ring[0]; return [cx / (3 * a), cy / (3 * a)];
  }
  function tower(g, s, c) { var P = mainPoly(g), o = c || centroid(P[0]); return { type: "Polygon", coordinates: P.map(function (r) { return r.map(function (q) { return [o[0] + (q[0] - o[0]) * s, o[1] + (q[1] - o[1]) * s]; }); }) }; }
  function km(a, b) { var r = Math.PI / 180, dy = (a[1] - b[1]) * 110.57, dx = (a[0] - b[0]) * 111.32 * Math.cos(a[1] * r); return Math.sqrt(dx * dx + dy * dy); }
  function segKm(p, a, b) {   // distance from p to segment ab, km, local flat projection
    var k = Math.cos(p[1] * Math.PI / 180), ax = (a[0] - p[0]) * 111.32 * k, ay = (a[1] - p[1]) * 110.57, bx = (b[0] - p[0]) * 111.32 * k, by = (b[1] - p[1]) * 110.57;
    var dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy, t = L ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / L)) : 0;
    var x = ax + t * dx, y = ay + t * dy; return Math.sqrt(x * x + y * y);
  }
  function lineKm(p, pts) { if (pts.length === 1) return km(p, pts[0]); var d = 1e9; for (var i = 1; i < pts.length; i++) d = Math.min(d, segKm(p, pts[i - 1], pts[i])); return d; }
  function rampExpr(get, br) { var e = ["step", get, H.RAMP[0]]; br.forEach(function (t, i) { e.push(t, H.RAMP[i + 1]); }); return e; }
  function grow(map, layer, hExpr, cb) {   // the columns rise from the ground in 900 ms (none under reduced motion)
    if (H.reduced()) { map.setPaintProperty(layer, "fill-extrusion-height", hExpr); if (cb) cb(); return; }
    var t0 = 0;
    (function step(ts) {
      t0 = t0 || ts; var k = Math.min(1, (ts - t0) / 900), e = 1 - Math.pow(1 - k, 3);
      map.setPaintProperty(layer, "fill-extrusion-height", ["*", hExpr, e]);
      if (k < 1) requestAnimationFrame(step); else if (cb) cb();
    })(0);
  }
  function tipOn(map, at) {
    map.on("mousemove", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); map.getCanvas().style.cursor = n ? "pointer" : ""; });
    map.on("mouseout", function () { H.tip.hide(); });
    map.on("click", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); });
  }
  function legRamp(legend, title, br, fmt) {
    legend.appendChild(H.el("div", "hs-lg-t", title));
    var row = H.el("div", "hs-lg-ramp"); H.RAMP.forEach(function (c) { var s = H.el("span", "hs-lg-sw"); s.style.background = c; row.appendChild(s); }); legend.appendChild(row);
    var tk = H.el("div", "hs-lg-ticks"), nar = legend.parentNode && legend.parentNode.clientWidth < 600;
    br.forEach(function (t, i) { if (nar && br.length > 4 && i % 2) return; var s = H.el("span", null, fmt(t)); s.style.left = ((i + 1) / H.RAMP.length * 100) + "%"; tk.appendChild(s); });
    legend.appendChild(tk);
  }

  // ---------------------------------------------------------------- context layers (also used by the flood map)
  var M4 = H.m4 = {};
  M4.tower = tower;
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
      map.getSource("cx-cbd").setData({ type: "FeatureCollection", features: [{ type: "Feature", properties: { t: tx("cbd") }, geometry: { type: "Point", coordinates: CB[cur.c] } }] });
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

  // ---------------------------------------------------------------- section 6: provinces and districts across Vietnam
  M4.natMap = function (fig, N, G) {
    var bar = H.el("div", "hs-bar"), gL = H.el("div", "se-seg"), gY = H.el("div", "se-seg"), plot = fig.querySelector(".hs-plot");
    bar.appendChild(gL); bar.appendChild(gY); fig.insertBefore(bar, plot);
    var st = { l: "p", y: "all" }, legend = H.el("div", "hs-mlegend"), rank = H.el("div", "hs-mrank");
    var M3 = H.map3d(fig, bar, { bounds: [[102.1, 8.4], [109.6, 23.4]], bearing: -12, pitch: 52 });
    plot.appendChild(legend); plot.appendChild(rank);
    var FE = G.features.map(function (f, i) {   // id, main-part centre, tower (shrunk main part)
      var p = f.properties, P = mainPoly(f.geometry), c = centroid(P[0]);
      return { i: i, id: p.id, kind: p.kind, core: p.core === true, name: p.name, c: c, g: f.geometry, t: tower(f.geometry, p.kind === "p" ? 0.55 : 0.6, c) };
    });
    function recs(l) { return l === "p" ? N.prov : N.dist; }
    function rec(id, l) { return recs(l)[id]; }
    function cell(id, l, y) { var r = rec(id, l); return r ? r.v[y] || null : null; }
    var CAP = {};   // tallest column per level: 97th percentile of every year's values
    ["p", "d"].forEach(function (l) {
      var v = []; Object.keys(recs(l)).forEach(function (k) { Object.keys(recs(l)[k].v).forEach(function (y) { var c = recs(l)[k].v[y]; if (c && c[0] != null) v.push(c[0]); }); });
      v.sort(d3.ascending); CAP[l] = d3.quantile(v, 0.97) || 30;
    });
    function breaks() {
      var v = []; Object.keys(recs(st.l)).forEach(function (k) { var c = recs(st.l)[k].v[st.y]; if (c && c[0] != null) v.push(c[0]); });
      v.sort(d3.ascending); var k = H.RAMP.length; return d3.range(1, k).map(function (i) { return d3.quantile(v, i / k); });
    }
    function pv(nm) { return H.pn(nm); }   // EN: without diacritics, Hà Nội as Hanoi
    function name(f) { var r = rec(f.id, f.kind), nm = pv(r ? r.name : f.name); if (f.kind === "d" && r && N.prov[r.p]) nm += ", " + pv(N.prov[r.p].name); return nm; }
    function ranking() {
      var arr = [];
      Object.keys(N.prov).forEach(function (k) { var c = N.prov[k].v[st.y]; if (c && c[0] != null && c[1] >= 30) arr.push([k, c]); });
      arr.sort(function (a, b) { return b[1][0] - a[1][0]; });
      return arr;
    }
    function paintBar() {
      V.pills(gL, ["p", "d"], st.l, function (v) { return tx("lv_" + v); }, function (v) { st.l = v; update(true); });
      V.pills(gY, ["all"].concat(N.years.map(String)), st.y, function (v) { return v === "all" ? tx("allY") : v; }, function (v) { st.y = v; update(true); });
      gL.setAttribute("aria-label", tx("lvl")); gY.setAttribute("aria-label", tx("yr"));
    }
    function drawLegend(b) {
      legend.textContent = "";
      legRamp(legend, plot.clientWidth < 600 ? tx("lgNS") : tx("lgN"), b, function (t) { return H.nf(t, t < 10 ? 1 : 0); });
      var fw = H.el("div", "hs-lg-few"); fw.appendChild(H.el("span", "hs-lg-hatch")); fw.appendChild(H.el("span", null, tx("few"))); legend.appendChild(fw);
      var cr = H.el("div", "hs-lg-few"), sw = H.el("span", "hs-lg-sw"); sw.style.cssText = "display:inline-block;width:0.9rem;height:0.65rem;background:#cfcabd;margin-right:0.35rem"; cr.appendChild(sw); cr.appendChild(H.el("span", null, tx("core"))); legend.appendChild(cr);
      legend.appendChild(H.el("div", "hs-lg-few", tx("hgtN")));
    }
    var map = null, prev = {}, timer = 0;
    function drawRank(arr) {
      rank.textContent = "";
      rank.appendChild(H.el("div", "hs-mrank-t", tx("rankT", { y: st.y === "all" ? "2019–2026" : st.y })));
      rank.appendChild(H.el("div", "hs-mrank-u", tx("rankU")));
      var ol = rank.appendChild(H.el("ol")), k = plot.clientWidth < 600 ? 5 : 8;
      arr.slice(0, k).forEach(function (r, j) {
        var li = ol.appendChild(H.el("li")), b = li.appendChild(H.el("button", null));
        b.type = "button"; b.appendChild(H.el("span", "hs-mrank-n", pv(N.prov[r[0]].name))); b.appendChild(H.el("span", "hs-mrank-v", H.nf(r[1][0], 1))); b.appendChild(H.el("span", "hs-mrank-c", H.nf(r[1][1])));
        var sw = H.el("span", "hs-mrank-sw"); sw.style.background = H.RAMP[Math.min(H.RAMP.length - 1, d3.bisectRight(breaks(), r[1][0]))]; b.insertBefore(sw, b.firstChild);
        b.addEventListener("click", function () { fly(r[0]); });
        b.addEventListener("mouseenter", function () { hl(r[0]); }); b.addEventListener("mouseleave", function () { hl(null); });
      });
      rank.appendChild(H.el("div", "hs-mrank-m", arr.length + " " + tx("rankP")));
    }
    function fly(id) {
      var f = FE.filter(function (q) { return q.id === id && q.kind === "p"; })[0]; if (!f || !map) return;
      var b = [180, 90, -180, -90]; mainPoly(f.g)[0].forEach(function (q) { b[0] = Math.min(b[0], q[0]); b[1] = Math.min(b[1], q[1]); b[2] = Math.max(b[2], q[0]); b[3] = Math.max(b[3], q[1]); });
      map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 60, maxZoom: 8, duration: H.reduced() ? 0 : 900, pitch: M3.st.v === "3d" ? 52 : 0, bearing: M3.st.v === "3d" ? M3.st.th : 0 });
    }
    var hov = null;
    function hl(id) {
      if (!map) return;
      if (hov != null) map.setFeatureState({ source: "nat", id: hov }, { hov: false });
      hov = null;
      if (id != null) { var f = FE.filter(function (q) { return q.id === id && q.kind === st.l; })[0]; if (f) { hov = f.i; map.setFeatureState({ source: "nat", id: hov }, { hov: true }); } }
    }
    function update(anim) {
      paintBar(); V.caption(fig, H.research.tx("srcN"), H.research.tx("noteN"));
      var b = breaks(), arr = ranking(); drawLegend(b); drawRank(arr);
      if (arr.length > 1) {
        var hi = arr[0], lo = arr[arr.length - 1];
        V.take(fig, V.fill(H.lang() === "vi" ? "{y}: ngoài hai thành phố, giá mỗi m² đã điều chỉnh cao nhất ở {a} ({va} triệu đồng, {na} tin), thấp nhất ở {b} ({vb} triệu đồng, {nb} tin), trong {k} tỉnh có từ 30 tin."
          : "{y}: the highest adjusted price per m² outside the two cities is in {a} ({va} million VND, {na} listings), the lowest in {b} ({vb} million VND, {nb} listings), among the {k} provinces with at least 30 listings.",
          { y: st.y === "all" ? "2019–2026" : st.y, a: pv(N.prov[hi[0]].name), va: H.nf(hi[1][0], 1), na: H.nf(hi[1][1]), b: pv(N.prov[lo[0]].name), vb: H.nf(lo[1][0], 1), nb: H.nf(lo[1][1]), k: arr.length }));
      } else V.take(fig, "");
      if (!map) return;
      var cap = CAP[st.l], SC = 110000 / cap;
      FE.forEach(function (f) {
        var on = f.kind === st.l, c = on ? cell(f.id, st.l, st.y) : null, v = c && c[0] != null ? c[0] : null;
        var h = v == null ? 0 : Math.min(v, cap * 1.15) * SC;
        var s = { on: on ? 1 : 0, k: v == null ? -1 : d3.bisectRight(b, v), few: on && c && c[0] == null && c[1] > 0 ? 1 : 0, h0: prev[f.i] != null ? prev[f.i] : 0, h1: h };
        map.setFeatureState({ source: "nat", id: f.i }, s); if (!f.core) map.setFeatureState({ source: "natT", id: f.i }, s);
        prev[f.i] = h;
      });
      tween(anim);
    }
    function hE(e) { return ["+", ["coalesce", ["feature-state", "h0"], 0], ["*", ["-", ["coalesce", ["feature-state", "h1"], 0], ["coalesce", ["feature-state", "h0"], 0]], e]]; }
    function tween(anim) {
      if (!map || M3.st.v !== "3d") return;
      if (!anim || H.reduced()) { map.setPaintProperty("nat-3d", "fill-extrusion-height", hE(1)); return; }
      var t0 = 0, id = ++timer;
      (function step(ts) {
        if (id !== timer) return;
        t0 = t0 || ts; var k = Math.min(1, (ts - t0) / 800), e = 1 - Math.pow(1 - k, 3);
        map.setPaintProperty("nat-3d", "fill-extrusion-height", hE(e));
        if (k < 1) requestAnimationFrame(step);
      })(0);
    }
    paintBar(); update(false);
    H.onLang(function () { paintBar(); update(false); labels(); });
    function labels() {
      if (!map) return;
      map.getSource("natL").setData({ type: "FeatureCollection", features: FE.filter(function (f) { return f.kind === "p"; }).map(function (f) {
        var c = cell(f.id, "p", st.y), v = c && c[0] != null ? c[0] : 0;
        return { type: "Feature", properties: { t: pv(f.name), v: f.core ? 999 : v }, geometry: { type: "Point", coordinates: f.c } };
      }) });
    }
    M3.ready.then(function (m) {
      map = m; H.mapBase.hatch(map);
      // whole-country view: base place and sea names off (they name foreign cities and seas); the provinces carry our own labels
      map.getStyle().layers.forEach(function (l) { if (l["source-layer"] === "place" || l["source-layer"] === "water_name") map.setLayoutProperty(l.id, "visibility", "none"); });
      map.addSource("nat", { type: "geojson", data: { type: "FeatureCollection", features: FE.map(function (f) { return { type: "Feature", id: f.i, geometry: f.g, properties: { id: f.id, kind: f.kind, core: f.core } }; }) } });
      map.addSource("natT", { type: "geojson", data: { type: "FeatureCollection", features: FE.filter(function (f) { return !f.core; }).map(function (f) { return { type: "Feature", id: f.i, geometry: f.t, properties: { id: f.id, kind: f.kind } }; }) } });
      map.addSource("natL", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      var before = H.mapBase.firstSymbol(map), col = ["match", ["coalesce", ["feature-state", "k"], -1], -1, "#e9e7e0"];
      H.RAMP.forEach(function (c, i) { col.push(i, c); }); col.push("#e9e7e0");
      var on = ["==", ["coalesce", ["feature-state", "on"], 0], 1];
      map.addLayer({ id: "nat-fill", type: "fill", source: "nat", paint: { "fill-color": ["case", ["get", "core"], "#cfcabd", col], "fill-opacity": ["case", ["get", "core"], 0.9, on, 0.88, 0] } }, before);
      map.addLayer({ id: "nat-few", type: "fill", source: "nat", paint: { "fill-pattern": "hs-hatch", "fill-opacity": ["case", ["all", on, ["==", ["coalesce", ["feature-state", "few"], 0], 1]], 1, 0] } }, before);
      map.addLayer({ id: "nat-line", type: "line", source: "nat", paint: { "line-color": "#ffffff", "line-width": ["interpolate", ["linear"], ["zoom"], 5, 0.5, 9, 1.4], "line-opacity": ["case", on, 0.95, 0] } }, before);
      map.addLayer({ id: "nat-pline", type: "line", source: "nat", filter: ["==", ["get", "kind"], "p"],
        paint: { "line-color": INK, "line-width": ["interpolate", ["linear"], ["zoom"], 5, 0.55, 9, 1.3], "line-opacity": 0.5 } }, before);
      map.addLayer({ id: "nat-3d", type: "fill-extrusion", source: "natT", paint: { "fill-extrusion-color": col, "fill-extrusion-height": 0,
        "fill-extrusion-opacity": 0.94, "fill-extrusion-vertical-gradient": true } }, before);
      map.addLayer({ id: "nat-hl", type: "line", source: "nat", paint: { "line-color": INK, "line-width": 2.4, "line-opacity": ["case", ["boolean", ["feature-state", "hov"], false], 1, 0] } }, "nat-3d");
      map.addLayer({ id: "nat-lbl", type: "symbol", source: "natL", minzoom: 5.1,
        layout: { "text-field": ["get", "t"], "text-font": ["Noto Sans Bold"], "text-size": ["interpolate", ["linear"], ["zoom"], 5.1, 9.5, 8, 12.5], "symbol-sort-key": ["-", 0, ["get", "v"]],
          "text-padding": 3, "text-max-width": 8, "text-variable-anchor": ["center", "top", "bottom"] },
        paint: { "text-color": "#2b2f33", "text-halo-color": "rgba(250,249,245,0.95)", "text-halo-width": 1.6 } });
      map.setLight({ anchor: "viewport", position: [1.4, 200, 35], color: "#ffffff", intensity: 0.38 });
      function vis(v) {
        map.setLayoutProperty("nat-3d", "visibility", v === "3d" ? "visible" : "none");
        map.setPaintProperty("nat-fill", "fill-opacity", ["case", ["get", "core"], 0.9, on, v === "3d" ? 0.5 : 0.88, 0]);
        if (v === "3d") grow(map, "nat-3d", hE(1));
      }
      M3.onView = vis; vis(M3.st.v);
      update(false); labels();
      gY.addEventListener("click", function () { setTimeout(labels, 0); });
      function at(pt) {
        var fs = map.queryRenderedFeatures(pt, { layers: ["nat-3d", "nat-fill"] });
        fs = fs.filter(function (f) { return f.properties.kind === st.l || f.properties.core === true || f.properties.core === "true"; });
        if (!fs.length) { hl(null); return null; }
        var p = fs[0].properties, f = FE[fs[0].id];
        if (!f) return null;
        if (f.core) { hl(null); return H.card({ h: pv(f.name), rows: [], m: [tx("core")] }); }
        hl(f.id);
        var c = cell(f.id, st.l, st.y), rows = [[tx("nL"), H.nf(c ? c[1] : 0)]];
        if (c && c[0] != null) {
          rows.unshift([tx("vL"), H.nf(c[0], 1) + tx("mvn")]);
          if (st.l === "p") { var arr = ranking(), j = arr.map(function (r) { return r[0]; }).indexOf(f.id); if (j >= 0) rows.push([tx("rk"), (j + 1) + " " + tx("of", { k: arr.length })]); }
        }
        return H.card({ h: name(f) + " · " + (st.y === "all" ? tx("allY") : st.y), sw: c && c[0] != null ? H.RAMP[Math.min(6, d3.bisectRight(breaks(), c[0]))] : null, rows: rows, m: c && c[0] == null && c[1] > 0 ? [tx("few")] : (!c ? [tx("none")] : []) });
      }
      tipOn(map, at);
      map.on("mouseout", function () { hl(null); });
    }).catch(function (e) { if (e && e.message !== "webgl") H.fail(fig, e); });
    return function () { };
  };

  // ---------------------------------------------------------------- section 9: one metro line, its rings, the wards around it
  M4.metroMap = function (fig, D) {
    var R = H.research, MS = R.MS, bar = H.el("div", "hs-bar"), plot = fig.querySelector(".hs-plot"); fig.insertBefore(bar, plot);
    if (!MS.line) MS.line = D.lines[0].id;
    var cur = function () { return D.lines.filter(function (l) { return l.id === MS.line; })[0]; };
    function boxOf(L) {
      var xs = L.stations.map(function (s) { return s[2]; }), ys = L.stations.map(function (s) { return s[1]; });
      return [[d3.min(xs) - 0.045, d3.min(ys) - 0.04], [d3.max(xs) + 0.045, d3.max(ys) + 0.04]];
    }
    var M3 = H.map3d(fig, bar, { bounds: boxOf(cur()), bearing: -20, pitch: 55 }), legend = H.el("div", "hs-mlegend");
    plot.appendChild(legend);
    function caps() { V.caption(fig, tx("srcM"), tx("noteM")); var f = fig.querySelector(".hs-fail"); if (f) f.textContent = R.tx("fail"); }
    function drawLegend() {
      legend.textContent = "";
      legRamp(legend, tx("lgW"), IDX, function (t) { return H.nf(t, 2); });
      var fw = H.el("div", "hs-lg-few"); fw.appendChild(H.el("span", "hs-lg-hatch")); fw.appendChild(H.el("span", null, tx("few"))); legend.appendChild(fw);
      legend.appendChild(H.el("div", "hs-lg-t hs-lg-t2", tx("lgR")));
      var rk = legend.appendChild(H.el("div", "hs-lg-rings"));
      [["r1", "solid", ACC], ["r2", "dashed", ACC], ["r4", "dotted", "#6b6f72"]].forEach(function (r) {
        var it = rk.appendChild(H.el("span", "hs-lg-ring")), sw = it.appendChild(H.el("span", "hs-lg-rsw")); sw.style.borderTop = "2.5px " + r[1] + " " + r[2]; it.appendChild(H.el("span", null, tx(r[0])));
      });
      legend.appendChild(H.el("div", "hs-lg-few", tx("rNote")));
      legend.appendChild(H.el("div", "hs-lg-few", tx("hgtW")));
      var om = legend.appendChild(H.el("div", "hs-lg-few")), ow = om.appendChild(H.el("span", "hs-lg-rsw")); ow.style.borderTop = "2px solid #6b6f72"; om.appendChild(H.el("span", null, tx("oth")));
    }
    caps(); drawLegend(); H.onLang(function () { caps(); drawLegend(); });
    var W = {};   // city -> derived wards
    function wards(c) {
      if (!W[c]) W[c] = H.load("wards_" + c).then(function (g) {
        var byD = {};   // as section 1: each ward pulled toward the other wards of its former district, weight 8
        g.features.forEach(function (f) { var p = f.properties; if (p.n >= 5 && p.v_med > 0) { var d = byD[p.d_old] = byD[p.d_old] || [0, 0]; d[0] += p.n * Math.log(p.v_med); d[1] += p.n; } });
        var F = g.features.map(function (f, i) {
          var p = f.properties, ok = p.n >= 5 && p.v_med > 0, d = byD[p.d_old], tg = d && d[1] > p.n ? (d[0] - p.n * Math.log(p.v_med || 1)) / (d[1] - p.n) : 0;
          return { i: i, p: p, ok: ok, vi: ok ? Math.exp((p.n * Math.log(p.v_med) + 8 * tg) / (p.n + 8)) : 0, g: f.geometry, t: ok && p.c ? tower(f.geometry, 0.45, p.c) : null };
        });
        return { g: g, F: F };
      });
      return W[c];
    }
    M3.ready.then(function (map) {
      H.mapBase.hatch(map);
      var ctx = M4.ctx(map, {}), top = H.mapBase.firstSymbol(map);
      ["mw", "mwT", "mr", "ml", "ms"].forEach(function (id) { map.addSource(id, { type: "geojson", data: { type: "FeatureCollection", features: [] } }); });
      var below = H.mapBase.firstOf(map, ["water"]), colW = rampExpr(["get", "vi"], IDX);
      map.addLayer({ id: "mw-fill", type: "fill", source: "mw", filter: ["==", ["get", "ok"], 1], paint: { "fill-color": colW, "fill-opacity": ["case", ["==", ["get", "in"], 1], 0.62, 0.22] } }, below);
      map.addLayer({ id: "mw-few", type: "fill", source: "mw", filter: ["==", ["get", "ok"], 0], paint: { "fill-pattern": "hs-hatch", "fill-opacity": 0.6 } }, below);
      map.addLayer({ id: "mw-hit", type: "fill", source: "mw", paint: { "fill-color": "#000", "fill-opacity": 0 } }, below);
      [["near", [1, 0], ACC, 3.4], ["mid", [3, 2], ACC, 2.8], ["ctrl", [1, 1.6], "#4a4f53", 2.6]].forEach(function (b) {
        map.addLayer({ id: "mr-line-" + b[0], type: "line", source: "mr", filter: ["==", ["get", "band"], b[0]], layout: { "line-join": "round" },
          paint: { "line-color": b[2], "line-width": b[3], "line-dasharray": b[1], "line-opacity": 0.95 } }, top);
      });
      map.addLayer({ id: "mw-3d", type: "fill-extrusion", source: "mwT", filter: ["==", ["get", "in"], 1], paint: { "fill-extrusion-color": colW, "fill-extrusion-height": 0,
        "fill-extrusion-opacity": 0.93, "fill-extrusion-vertical-gradient": true } }, top);
      map.addLayer({ id: "mw-3d-out", type: "fill-extrusion", source: "mwT", filter: ["==", ["get", "in"], 0], paint: { "fill-extrusion-color": colW, "fill-extrusion-height": 0,
        "fill-extrusion-opacity": 0.2, "fill-extrusion-vertical-gradient": true } }, top);
      map.addLayer({ id: "mw-hl", type: "line", source: "mw", paint: { "line-color": INK, "line-width": 2.4, "line-opacity": ["case", ["boolean", ["feature-state", "hov"], false], 1, 0] } }, "mw-3d");
      map.addLayer({ id: "mr-lbl", type: "symbol", source: "mr", layout: { "symbol-placement": "line", "symbol-spacing": 380, "text-field": ["get", "t"], "text-font": ["Noto Sans Bold"], "text-size": 11.5, "text-keep-upright": true },
        paint: { "text-color": ["match", ["get", "band"], "ctrl", "#4a4f53", ACC], "text-halo-color": PAPER, "text-halo-width": 2 } });
      map.addLayer({ id: "ml-case", type: "line", source: "ml", layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": PAPER, "line-width": ["interpolate", ["linear"], ["zoom"], 10, 6, 15, 11] } });
      map.addLayer({ id: "ml-line", type: "line", source: "ml", layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": INK, "line-width": ["interpolate", ["linear"], ["zoom"], 10, 3.4, 15, 6] } });
      map.addLayer({ id: "ms-pt", type: "circle", source: "ms", paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 5, 15, 8], "circle-color": "#fff", "circle-stroke-color": INK, "circle-stroke-width": 2.4 } });
      map.addLayer({ id: "ms-lbl", type: "symbol", source: "ms", minzoom: 10.8, layout: { "text-field": ["get", "t"], "text-font": ["Noto Sans Bold"], "text-size": ["interpolate", ["linear"], ["zoom"], 10.8, 11, 14, 13],
        "text-offset": [0, 1.15], "text-anchor": "top", "text-optional": true }, paint: { "text-color": INK, "text-halo-color": "rgba(250,249,245,0.95)", "text-halo-width": 1.8 } });
      map.setLight({ anchor: "viewport", position: [1.4, 200, 35], color: "#ffffff", intensity: 0.38 });
      var data = null, hov = null, line = null;
      function hE() { return ["*", ["get", "vi"], H3D]; }
      function vis(v) {
        ["mw-3d", "mw-3d-out"].forEach(function (id) { map.setLayoutProperty(id, "visibility", v === "3d" ? "visible" : "none"); });
        map.setPaintProperty("mw-fill", "fill-opacity", ["case", ["==", ["get", "in"], 1], v === "3d" ? 0.42 : 0.62, v === "3d" ? 0.1 : 0.2]);
        if (v === "3d") { grow(map, "mw-3d", hE()); grow(map, "mw-3d-out", hE()); }
      }
      M3.onView = vis;
      function draw(fit) {
        var L = cur(), pts = L.stations.map(function (s) { return [s[2], s[1]]; }), mine = {};
        L.stations.forEach(function (s) { mine[s[0]] = 1; });
        line = pts;
        wards(L.city).then(function (d) {
          if (cur() !== L) return;
          data = d;
          ctx.set(L.city, d.g);
          var mw = [], mt = [];
          d.F.forEach(function (f) {
            var dk = f.p.c ? lineKm(f.p.c, pts) : 99, inS = dk <= 4 ? 1 : 0, band = dk <= 1 ? "near" : dk <= 2 ? "mid" : dk <= 4 ? "ctrl" : "out";
            f.dk = dk; f.band = band;
            var pr = { code: f.p.code, ok: f.ok ? 1 : 0, vi: f.vi, in: inS };
            mw.push({ type: "Feature", id: f.i, geometry: f.g, properties: pr });
            if (f.t) mt.push({ type: "Feature", id: f.i, geometry: f.t, properties: pr });
          });
          map.getSource("mw").setData({ type: "FeatureCollection", features: mw });
          map.getSource("mwT").setData({ type: "FeatureCollection", features: mt });
          vis(M3.st.v);
        });
        var rl = [];
        L.rings.features.forEach(function (f) {
          var P = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates, b = f.properties.band, t = tx(b === "near" ? "r1" : b === "mid" ? "r2" : "r4");
          P.forEach(function (poly) { rl.push({ type: "Feature", properties: { band: b, t: t }, geometry: { type: "LineString", coordinates: poly[0] } }); });
        });
        map.getSource("mr").setData({ type: "FeatureCollection", features: rl });
        map.getSource("ml").setData({ type: "Feature", geometry: { type: "LineString", coordinates: pts }, properties: {} });
        map.getSource("ms").setData({ type: "FeatureCollection", features: L.stations.map(function (s) { return { type: "Feature", geometry: { type: "Point", coordinates: [s[2], s[1]] }, properties: { name: s[0], t: H.pn(s[0]) } }; }) });
        if (fit) map.fitBounds(boxOf(L), { padding: 24, duration: H.reduced() ? 0 : 700, pitch: M3.st.v === "3d" ? 55 : 0, bearing: M3.st.v === "3d" ? M3.st.th : 0 });
      }
      draw(false);
      var last = MS.line;
      MS.subs.push(function () { draw(MS.line !== last); last = MS.line; });
      H.onLang(function () { draw(false); });
      function hl(id) {
        if (hov != null) map.setFeatureState({ source: "mw", id: hov }, { hov: false });
        hov = id; if (id != null) map.setFeatureState({ source: "mw", id: id }, { hov: true });
      }
      function at(pt) {
        var L = cur(), s = map.queryRenderedFeatures(pt, { layers: ["ms-pt"] });
        if (s.length) {
          hl(null);
          var so = L.stations.filter(function (q) { return q[0] === s[0].properties.name; })[0] || [], nv = function (k) { return k == null ? tx("few5") : H.nf(k); };
          return H.card({ h: tx("st") + ": " + H.pn(s[0].properties.name), sw: INK, rows: so.length > 3 ? [[tx("stS"), nv(so[3])], [tx("stA"), nv(so[4])]] : [] });
        }
        if (!data) return null;
        var w = map.queryRenderedFeatures(pt, { layers: ["mw-3d", "mw-3d-out", "mw-hit"] });
        if (!w.length) { hl(null); return null; }
        var f = data.F[w[0].id]; if (!f) return null;
        hl(f.i);
        var p = f.p, rows = [];
        if (f.ok) { rows.push([tx("wIdx"), H.nf(f.vi, 2)]); if (p.ppm2_med != null) rows.push([tx("wPm"), H.ppm2(p.ppm2_med)]); }
        rows.push([tx("wN"), p.n > 0 && p.n < 5 ? tx("fewW") : H.nf(p.n || 0)]);
        rows.push([tx("wD"), H.km(f.dk)]); rows.push([tx("band"), tx("b_" + f.band)]);
        var S = L.specs[MS.spec], B = S && !S.status && MS.spec !== "alt_bands" ? S.bands[f.band] : null;
        if (B) rows.push([tx("est"), V.pct(B.pct, 1) + " (" + V.pct(B.lo, 1) + " … " + V.pct(B.hi, 1) + ")"]);
        return H.card({ h: [H.pn(p.name), H.pn(p.d_old || "")].filter(Boolean).join(" · "), sw: f.ok ? H.RAMP[Math.min(6, d3.bisectRight(IDX, f.vi))] : null, rows: rows });
      }
      tipOn(map, at);
      map.on("mouseout", function () { hl(null); });
    }).catch(function (e) { if (e && e.message !== "webgl") H.fail(fig, e); });
    return function () { };
  };
})();
