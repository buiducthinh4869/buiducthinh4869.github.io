/* Carbon atlas, opening figure (version 1.3): the carbon price skyline. Every country, state or province with a carbon
   price rises as a column: height = price (2021 US$ a tonne), colour = type of instrument (tax, trading, both) and
   price class, as on the flat map of section 1. MapLibre GL on a plain paper style (no base tiles): land drawn flat
   from data/carbon/geo.json, priced places extruded. Play glides the columns year by year; the map turns slowly while
   idle until the reader touches it. A list beside the map ranks the highest prices of the year; a click flies there.
   Two modes as on the map: listed price (World Bank, to 2026) and economy-wide effective price (ECP, to 2022).
   Text in CP.TX (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var C = window.CP;
  if (!C || !window.d3) return;
  C.add({
    sk_title: "In {y}, {n} countries, states and provinces had a carbon price; the tallest column was {name} at US$ {p} a tonne",
    sk_title0: "In {y}, no place had a carbon price yet",
    sk_title2d: "In {y}, {n} countries, states and provinces had a carbon price; the highest was {name} at US$ {p} a tonne",
    sk_titlee: "In {y}, the highest economy-wide carbon price was {name}'s at US$ {p} a tonne of CO₂",
    sk_list: "Highest prices in {y}", sk_liste: "Highest effective prices in {y}",
    sk_h: "Column height = price per tonne (2021 US$)", sk_turn: "Pause turning", sk_turn2: "Turn the map",
    sk_v_world: "World", sk_v_eu: "Europe", sk_v_na: "North America", sk_v_ap: "Asia and Pacific", sk_v_la: "Latin America", sk_hint: "Drag to move; right-drag to tilt and turn; on a phone, one finger moves the map and two fingers zoom, turn and tilt.",
    sk_mode_wb: "Listed price", sk_mode_ecp: "Effective price, whole economy",
    sk_inst: "In force:", sk_price: "Price:", sk_peff: "Effective price over all CO₂:", sk_none: "No carbon price this year",
    sk_show: "Show:", sk_l_lab: "Names and prices", sk_l_co2: "CO₂ emissions", sk_l_plan: "Planned carbon prices",
    sk_k_co2: "Grey ring: CO₂ emissions, the 20 largest emitters (area = tonnes)", sk_co2lab: "CO₂ {v} Mt", sk_k_plan: "Carbon price under development or consideration (2026)",
    sk_co2r: "CO₂ emissions, {y}:", sk_planned: "A carbon price is under development or consideration (2026).",
    sk_nogl: "This view needs WebGL, which this browser does not offer. The flat map in section 1 shows the same prices.",
    sk_ecp_note: "Effective prices run to 2022."
  }, {
    sk_title: "Năm {y}, {n} quốc gia, bang và tỉnh có giá carbon; cột cao nhất là {name} với {p} US$ mỗi tấn",
    sk_title0: "Năm {y}, chưa nơi nào có giá carbon",
    sk_title2d: "Năm {y}, {n} quốc gia, bang và tỉnh có giá carbon; giá cao nhất là {name} với {p} US$ mỗi tấn",
    sk_titlee: "Năm {y}, giá carbon hiệu dụng của cả nền kinh tế cao nhất thuộc về {name}: {p} US$ mỗi tấn CO₂",
    sk_list: "Giá cao nhất năm {y}", sk_liste: "Giá hiệu dụng cao nhất năm {y}",
    sk_h: "Chiều cao cột = giá mỗi tấn (USD năm 2021)", sk_turn: "Dừng xoay", sk_turn2: "Xoay bản đồ",
    sk_v_world: "Thế giới", sk_v_eu: "Châu Âu", sk_v_na: "Bắc Mỹ", sk_v_ap: "Châu Á và Thái Bình Dương", sk_v_la: "Mỹ Latinh", sk_hint: "Kéo để di chuyển; kéo chuột phải để nghiêng và xoay; trên điện thoại, một ngón tay để di chuyển, hai ngón tay để phóng to, xoay và nghiêng.",
    sk_mode_wb: "Giá niêm yết", sk_mode_ecp: "Giá hiệu dụng, cả nền kinh tế",
    sk_inst: "Đang áp dụng:", sk_price: "Giá:", sk_peff: "Giá hiệu dụng trên toàn bộ CO₂:", sk_none: "Năm này chưa có giá carbon",
    sk_show: "Hiện:", sk_l_lab: "Tên và giá", sk_l_co2: "Phát thải CO₂", sk_l_plan: "Giá carbon đang chuẩn bị",
    sk_k_co2: "Vòng xám: phát thải CO₂ của 20 nước phát thải lớn nhất (diện tích = số tấn)", sk_co2lab: "CO₂ {v} triệu tấn", sk_k_plan: "Giá carbon đang xây dựng hoặc đang cân nhắc (2026)",
    sk_co2r: "Phát thải CO₂ năm {y}:", sk_planned: "Đang xây dựng hoặc cân nhắc một mức giá carbon (2026).",
    sk_nogl: "Hình này cần WebGL, trình duyệt này không hỗ trợ. Bản đồ phẳng ở mục 1 cho thấy cùng các mức giá.",
    sk_ecp_note: "Giá hiệu dụng có đến năm 2022."
  });
  var ML = "4.7.1", CDN = ["https://cdn.jsdelivr.net/npm/maplibre-gl@" + ML + "/dist/", "https://unpkg.com/maplibre-gl@" + ML + "/dist/"], mlP = null;
  function tag(t, a) {
    return new Promise(function (ok, bad) {
      var e = document.createElement(t); Object.keys(a).forEach(function (k) { e[k] = a[k]; });
      e.onload = ok; e.onerror = function () { e.remove(); bad(new Error(a.src || a.href)); }; document.head.appendChild(e);
    });
  }
  function loadML() {
    if (window.maplibregl) return Promise.resolve(window.maplibregl);
    if (mlP) return mlP;
    function from(i) {
      if (i >= CDN.length) return Promise.reject(new Error("maplibre-gl"));
      return Promise.all([tag("script", { src: CDN[i] + "maplibre-gl.js" }), tag("link", { rel: "stylesheet", href: CDN[i] + "maplibre-gl.css" })])
        .then(function () { return window.maplibregl; }, function () { return from(i + 1); });
    }
    mlP = from(0); mlP.catch(function () { mlP = null; }); return mlP;
  }
  function glOK() { try { var c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch (e) { return false; } }
  function tint(col) { return d3.interpolateRgb(col, "#faf9f5")(0.62); }
  function live(x) { return (x.t === "tax" || x.t === "ets") && !x.same; }
  var HM = 15000, PMAX = 220;            // metres of column per US$; prices above PMAX are drawn at PMAX
  var ECPB = [2, 5, 10, 20, 40];
  function ecpFill(t, p) { if (p == null || p <= 0) return C.NONE; var i = 0; while (i < ECPB.length && p >= ECPB[i]) i++; return C.RAMP[t][i]; }

  C.mount("sky", ["instruments", "geo", "ecp", "series"], function (fig, W, G, E, SR) {
    var plot = fig.querySelector(".cp-plot"), Y = W.years, Y0 = Y[0];
    var S = fig._sky;
    if (S) { S.relabel(); if (S.map) S.map.resize(); return; }   // redraws on width or language keep the map
    plot.textContent = "";
    // teaser (research.html, data-teaser="carbon.html"): listed prices in 3D for the latest year, turning; no controls, no pan or zoom,
    // hover card kept, a click opens the atlas; it never reads or writes the URL hash
    var TZ = fig.getAttribute("data-teaser");
    S = fig._sky = TZ ? { mode: "wb", v: "3d" } : { mode: C.hs.get("sm") === "ecp" ? "ecp" : "wb", v: C.hs.get("sv") === "2d" ? "2d" : "3d" };   // 3D by default
    var nar = C.narrow(plot.clientWidth);
    // ---------------------------------------------------------------- data: price of a place in a year (as the flat map)
    var byKey = {};
    function add(k, ins, a, b) { (byKey[k] = byKey[k] || []).push({ ins: ins, a: a || 0, b: b || 9999 }); }
    W.ins.forEach(function (ins) {
      if (!live(ins)) return;
      if (ins.k === "EU") Object.keys(W.memb.EU).forEach(function (k) { add(k, ins, W.memb.EU[k][0], W.memb.EU[k][1]); });
      else if (ins.k === "RGGI") Object.keys(W.memb.RGGI).forEach(function (k) { add(k.split("#")[0], ins, W.memb.RGGI[k][0], W.memb.RGGI[k][1]); });
      else ins.k.forEach(function (k) { add(k, ins); });
    });
    var PAR = { CN: "CHN", ES: "ESP", JP: "JPN", MX: "MEX", RU: "RUS", US: "USA" };
    function parent(k) { return PAR[k] || (k.length > 3 && PAR[k.slice(0, 2)]) || null; }
    function own(k, y) {
      var yi = y - Y0, on = [];
      (byKey[k] || []).forEach(function (e) { if (y >= e.a && y <= e.b && e.ins.p[yi] > 0) on.push(e.ins); });
      return on;
    }
    function stateOf(k, y) {
      var on = own(k, y), q = parent(k);
      if (q) on = on.concat(own(q, y));
      if (!on.length) return null;
      var types = {}, p = 0, yi = y - Y0;
      on.forEach(function (x) { types[x.t] = 1; p = Math.max(p, x.p[yi]); });
      return { t: types.tax && types.ets ? "both" : (types.tax ? "tax" : "ets"), p: p, on: on };
    }
    function ecpOf(k, y) {
      var i = E.years.indexOf(y), c = E.c[k];
      if (i < 0 || !c) return null;
      var a = c[0][i] || 0, t = c[1][i] || 0, e = c[2][i] || 0;
      return a > 0 ? { p: a, t: t > 0 && e > 0 ? "both" : (t > 0 ? "tax" : "ets") } : null;
    }
    var feats = topojson.feature(G, G.objects.geo).features.filter(function (q) { return q.properties.t === "c" || q.properties.t === "s"; });
    var jn = {};
    W.ins.forEach(function (ins) { if (Array.isArray(ins.k)) ins.k.forEach(function (k) { if (!jn[k]) jn[k] = ins; }); });
    function pname(k) { return C.meta.names[k] ? C.name(k) : (jn[k] ? C.jname(jn[k]) : k); }
    feats.forEach(function (q, i) { q.id = i + 1; q.properties.id = q.id; q.properties.c = d3.geoCentroid(q); });
    var fc = { type: "FeatureCollection", features: feats };
    // towers: each place shrunk around its centre in Mercator space (main part only), so neighbours stand apart
    var SHR = { c: 0.42, s: 0.48 };
    function my(lat) { return Math.log(Math.tan(Math.PI / 4 + Math.max(-85, Math.min(85, lat)) * Math.PI / 360)); }
    function iy(v) { return (2 * Math.atan(Math.exp(v)) - Math.PI / 2) * 180 / Math.PI; }
    function shrink(q) {
      var g = q.geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
      var big = polys.reduce(function (a, b) { return d3.geoArea({ type: "Polygon", coordinates: b }) > d3.geoArea({ type: "Polygon", coordinates: a }) ? b : a; });
      var c = d3.geoCentroid({ type: "Polygon", coordinates: big }), cy = my(c[1]), s = SHR[q.properties.t] || 0.5;
      return { type: "Polygon", coordinates: big.map(function (ring) { return ring.map(function (p) { return [c[0] + (p[0] - c[0]) * s, iy(cy + (my(p[1]) - cy) * s)]; }); }) };
    }
    // CO2 emissions (Mt, series.json, 1990 to its last year) as rings on the ground; planned instruments (2026 status)
    function co2(k, y) { var s = SR.c[k]; if (!s || !s[2]) return null; var i = Math.min(y, SR.y0 + s[2].length - 1) - SR.y0; return i >= 0 ? s[2][i] : null; }
    var co2Last = SR.y0 + d3.max(Object.keys(SR.c), function (k) { return SR.c[k][2] ? SR.c[k][2].length : 0; }) - 1;
    var co2Max = d3.max(Object.keys(SR.c), function (k) { return d3.max(SR.c[k][2] || [0]); }) || 1;
    var pts = { type: "FeatureCollection", features: feats.filter(function (q) { return q.properties.t === "c" && SR.c[q.properties.k]; })
      .map(function (q) { return { type: "Feature", id: q.id, properties: { id: q.id }, geometry: { type: "Point", coordinates: q.properties.c } }; }) };
    var planned = [];
    W.ins.forEach(function (ins) { if ((ins.s === "D" || ins.s === "C") && Array.isArray(ins.k)) ins.k.forEach(function (k) { if (planned.indexOf(k) < 0) planned.push(k); }); });
    var LAY = { lab: 1, co2: 1, plan: 0 };   // planned prices off by default (third tier)
    if (!TZ) (C.hs.get("sl") || "").split(",").forEach(function (s) { if (s === "none") LAY = { lab: 0, co2: 0, plan: 0 }; });
    if (!TZ && C.hs.get("sl") && C.hs.get("sl") !== "none") { LAY = { lab: 0, co2: 0, plan: 0 }; C.hs.get("sl").split(",").forEach(function (s) { if (s in LAY) LAY[s] = 1; }); }
    var towers = { type: "FeatureCollection", features: feats.map(function (q) { return { type: "Feature", id: q.id, properties: { id: q.id }, geometry: shrink(q) }; }) };
    // target of a year: per feature id, height (m) and colour
    function target(y) {
      var out = {}, rows = [];
      feats.forEach(function (q) {
        var k = q.properties.k, s, p = 0, col = null, t = null;
        if (S.mode === "ecp") { if (q.properties.t === "c") { s = ecpOf(k, y); if (s) { p = s.p; t = s.t; col = ecpFill(s.t, s.p); } } }
        else {
          s = stateOf(k, y);
          if (s) {
            p = s.p; t = s.t; col = C.fill(s.t, s.p);
            if (q.properties.t === "s") {   // a state or province rises only above its country's own price
              var pq = parent(k), ps = pq ? stateOf(pq, y) : null;
              if (ps && ps.p >= p) { p = 0; col = null; }
            }
          }
        }
        out[q.id] = { h: p > 0 ? Math.min(p, PMAX) * HM : 0, col: col || C.NONE, p: p, t: t, s: s };
        if (p > 0) rows.push({ q: q, p: p, t: t });
      });
      rows.sort(function (a, b) { return b.p - a.p; });
      return { by: out, rows: rows };
    }
    // ---------------------------------------------------------------- layout: map and ranking list
    var wrap = C.el("div", "cp-sky-wrap"), box = C.el("div", "cp-sky-map"), side = C.el("div", "cp-sky-side");
    wrap.appendChild(box); wrap.appendChild(side); plot.appendChild(wrap);
    var keyBox = C.el("div", "cp-key-col"); plot.insertBefore(keyBox, wrap);
    var bar = C.el("p", "cp-sky-bar se-text"), views = C.el("span", "se-seg cp-sky-views"), turnBtn = C.el("button", "se-link"), hint = C.el("span", "cp-sky-hint");
    turnBtn.type = "button";
    var lays = C.el("span", "cp-sky-lays");
    bar.appendChild(views); bar.appendChild(lays); bar.appendChild(turnBtn); bar.appendChild(hint); plot.appendChild(bar);
    function layers() {
      lays.textContent = "";
      lays.appendChild(C.el("span", "cp-sky-lt", C.t("sk_show")));
      [["lab", "sk_l_lab"], ["co2", "sk_l_co2"], ["plan", "sk_l_plan"]].forEach(function (q) {
        var lb = C.el("label", "cp-sky-chk"), cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = !!LAY[q[0]];
        cb.addEventListener("change", function () {
          LAY[q[0]] = cb.checked ? 1 : 0;
          var on = Object.keys(LAY).filter(function (k) { return LAY[k]; });
          C.hs.set("sl", on.join(",") === "lab,co2" ? null : (on.join(",") || "none"));
          if (S.map) { if (q[0] !== "lab") S.map.setLayoutProperty(q[0], "visibility", cb.checked ? "visible" : "none"); paint("lay"); }
          keys();
        });
        lb.appendChild(cb); lb.appendChild(C.el("span", null, C.t(q[1]))); lays.appendChild(lb);
      });
    }
    var yearMark = C.el("div", "cp-sky-year"); box.appendChild(yearMark);
    var listH = C.el("p", "cp-sky-lh"), list = C.el("ol", "cp-sky-list");
    side.appendChild(listH); side.appendChild(list);
    var modeBar = fig.querySelector(".cp-skymode");
    function keys() {
      keyBox.textContent = "";
      if (S.mode === "ecp") keyBox.appendChild(C.rampKey([[C.t("tax"), C.RAMP.tax], [C.t("ets"), C.RAMP.ets], [C.t("both"), C.RAMP.both]], [""].concat(ECPB.map(String)), C.t("sk_h")));
      else keyBox.appendChild(C.rampKey([[C.t("tax"), C.RAMP.tax], [C.t("ets"), C.RAMP.ets], [C.t("both"), C.RAMP.both]], [""].concat(C.BREAKS.map(String)), C.t("sk_h")));
      var extra = [];
      if (LAY.co2) extra.push({ k: "open", c: C.INK, t: C.t("sk_k_co2") });
      if (LAY.plan) extra.push({ k: "dash", c: C.INK, t: C.t("sk_k_plan") });
      if (extra.length) keyBox.appendChild(C.key(null, extra));
    }
    if (!glOK()) { box.appendChild(C.el("p", "cp-note", C.t("sk_nogl"))); S.relabel = function () {}; return; }
    // ---------------------------------------------------------------- the map
    var reduce = C.reduced(), cur = {}, shown = {}, anim = null, turning = !reduce, touched = false, hov = null;
    S.relabel = function () {
      turnBtn.textContent = C.t(turning ? "sk_turn" : "sk_turn2"); turnBtn.hidden = S.v === "2d" || reduce; hint.textContent = C.t("sk_hint");
      C.seg(views, VIEWS.map(function (v) { return [v.k, C.t("sk_v_" + v.k)]; }), S.view || "world", function (k) { S.view = k; go(k); });
      layers(); keys(); if (S.modePills) S.modePills(); if (viewBar) C.seg(viewBar, [["2d", "2D"], ["3d", "3D"]], S.v, function (k) { setView(k); }); if (S.tb) paint("lang");
    };
    var VIEWS = [{ k: "world", c: nar ? [25, 30] : [8, 30], z: nar ? 1.35 : 1.15, p: nar ? 40 : 46, b: -10 },
      { k: "eu", c: [14, 50], z: 3.1, p: 56, b: -14 }, { k: "na", c: [-96, 47], z: 2.4, p: 54, b: -8 },
      { k: "ap", c: [122, 30], z: 2.3, p: 54, b: -10 }, { k: "la", c: [-68, -16], z: 2.3, p: 52, b: -8 }];
    var VIEW = nar ? { center: [25, 30], zoom: 0.55, pitch: 40, bearing: -10 } : { center: [8, 30], zoom: 1.15, pitch: 46, bearing: -10 };
    loadML().then(function (ml) {
      S.ml = ml;
      var map = S.map = new ml.Map({
        container: box, attributionControl: false, dragRotate: true, scrollZoom: false,
        // phones and tablets: one finger moves the map, two fingers zoom, turn and tilt; no dimmed "use two fingers" overlay (Thinh, 2026-12-10)
        cooperativeGestures: false, dragPan: !TZ, touchZoomRotate: !TZ, touchPitch: !TZ,
        doubleClickZoom: !TZ, keyboard: !TZ, boxZoom: !TZ,
        renderWorldCopies: false, maxPitch: 70, minZoom: 0, maxZoom: 6,
        center: VIEW.center, zoom: VIEW.zoom, pitch: VIEW.pitch, bearing: VIEW.bearing,
        style: { version: 8, sources: { g: { type: "geojson", data: fc, promoteId: "id" }, t: { type: "geojson", data: { type: "FeatureCollection", features: [] }, promoteId: "id" },
          p: { type: "geojson", data: pts, promoteId: "id" } }, layers: [
          { id: "bg", type: "background", paint: { "background-color": C.PAPER } },
          { id: "land", type: "fill", source: "g", paint: { "fill-color": ["coalesce", ["feature-state", "base"], C.NONE], "fill-outline-color": "#d9d5cb" } },
          { id: "plan", type: "line", source: "g", filter: ["in", ["get", "k"], ["literal", planned]], layout: { visibility: LAY.plan ? "visible" : "none" },
            paint: { "line-color": C.INK, "line-width": 1.1, "line-dasharray": [2, 2], "line-opacity": 0.7 } },
          { id: "co2", type: "circle", source: "p", layout: { visibility: LAY.co2 ? "visible" : "none" }, paint: {
            "circle-radius": ["interpolate", ["exponential", 2], ["zoom"], 0, ["*", 0.75, ["coalesce", ["feature-state", "r"], 0]], 1, ["coalesce", ["feature-state", "r"], 0],
              4, ["*", 3.2, ["coalesce", ["feature-state", "r"], 0]]],
            "circle-color": "rgba(35,39,43,0)", "circle-stroke-color": C.MUTED, "circle-stroke-width": 1, "circle-stroke-opacity": 0.6,
            "circle-pitch-alignment": "map", "circle-pitch-scale": "map" } },
          { id: "ext", type: "fill-extrusion", source: "t", paint: {
            "fill-extrusion-color": ["coalesce", ["feature-state", "col"], C.NONE],
            "fill-extrusion-height": ["interpolate", ["exponential", 2], ["zoom"],   // towers keep a readable height when zoomed in
              0, ["*", 1.6, ["coalesce", ["feature-state", "h"], 0]], 1, ["coalesce", ["feature-state", "h"], 0],
              3, ["*", 0.36, ["coalesce", ["feature-state", "h"], 0]], 5, ["*", 0.12, ["coalesce", ["feature-state", "h"], 0]]], "fill-extrusion-base": 0,
            "fill-extrusion-opacity": 0.94, "fill-extrusion-vertical-gradient": true } }] }
      });
      if (TZ) { map.dragRotate.disable(); map.getCanvas().style.cursor = "pointer"; }
      else {
        map.addControl(new ml.NavigationControl({ showCompass: true, visualizePitch: true }), "top-right");
        ["mousedown", "touchstart", "wheel", "dragstart"].forEach(function (ev) { map.on(ev, function () { touched = true; }); });
      }
      map.on("load", function () {
        map.setLight({ anchor: "map", position: [1.4, 210, 35], intensity: 0.45, color: "#ffffff" });
        S.tb = C.timebar(fig, { id: "sky", min: Y0, max: Y[Y.length - 1], since: 2005, onChange: function (s, why) { paint(why); } });
        if (S.mode === "ecp") S.tb.setBounds(E.years[0], E.years[E.years.length - 1], C.t("sk_ecp_note"));
        if (S.v === "2d") setView("2d", true);
        S.relabel(); paint("init"); spin();
      });
      // hover card
      map.on("mousemove", function (ev) {
        if (!S.tb) return;
        var f = map.queryRenderedFeatures(ev.point, { layers: ["ext", "co2", "land"].filter(function (l) { return map.getLayer(l) && map.getLayoutProperty(l, "visibility") !== "none"; }) })[0];
        var id = f ? f.id : null;
        if (id !== hov) { hov = id; focus(hov && cur[hov] && cur[hov].h > 0 ? hov : null); }
        if (!f) { C.tip.hide(); return; }
        C.tip.show(ev.originalEvent, card(feats[f.id - 1], S.tb.st.y));
      });
      map.on("mouseout", function () { C.tip.hide(); hov = null; focus(null); });
      var dq = false;
      map.on("move", function () { if (dq) return; dq = true; requestAnimationFrame(function () { dq = false; declutter(); }); });
      map.on("click", function (ev) {
        if (TZ) { location.href = TZ; return; }
        var f = map.queryRenderedFeatures(ev.point, { layers: ["ext", "land"] })[0]; if (f) fly(feats[f.id - 1]);
      });
    }, function () { box.appendChild(C.el("p", "cp-note", C.t("sk_nogl"))); });
    function card(q, y) {
      var k = q.properties.k, rows = [], m = [], e2 = q.properties.t === "c" ? co2(k, y) : null;
      if (e2 != null) rows.push([C.t("sk_co2r", { y: Math.min(y, co2Last) }), C.nf(e2, e2 < 10 ? 1 : 0) + " Mt"]);
      if (S.mode === "ecp") {
        var e = ecpOf(k, y);
        rows.unshift([C.t("sk_peff"), e ? "US$ " + C.price(e.p) : "–"]);
        return C.card({ h: pname(k) + " · " + y, sw: e ? ecpFill(e.t, e.p) : null, rows: rows });
      }
      var s = stateOf(k, y);
      if (planned.indexOf(k) >= 0) m.push(C.t("sk_planned"));
      if (!s) return C.card({ h: pname(k) + " · " + y, rows: rows, m: [C.t("sk_none")].concat(m) });
      rows.unshift([C.t("sk_price"), "US$ " + C.price(s.p)]);
      s.on.slice().sort(function (a, b) { return b.p[y - Y0] - a.p[y - Y0]; }).forEach(function (x) { m.push(C.iname(x) + ": US$ " + C.price(x.p[y - Y0])); });
      return C.card({ h: pname(k) + " · " + y, sw: C.fill(s.t, s.p), rows: rows, m: [C.t("sk_inst")].concat(m) });
    }
    function fly(q) {
      touched = true;
      var c = q.properties.c;
      S.map.flyTo({ center: c, zoom: q.properties.t === "s" ? 3.6 : 3, pitch: S.v === "2d" ? 0 : 58, bearing: S.v === "2d" ? 0 : S.map.getBearing() - 20, duration: C.dur(1800) || 0, essential: true });
    }
    function go(k) {
      var v = VIEWS.filter(function (q) { return q.k === k; })[0] || VIEWS[0];
      touched = k !== "world";
      if (!S.map) return;
      S.map.flyTo({ center: v.c, zoom: v.z + (nar ? -0.8 : 0), pitch: S.v === "2d" ? 0 : v.p, bearing: S.v === "2d" ? 0 : v.b, duration: C.dur(1600) || 0, essential: true });
      if (k === "world") S.map.once("moveend", spin);   // turning would cut the flight short
    }
    turnBtn.addEventListener("click", function () { turning = !turning; S.paused = !turning; touched = false; S.relabel(); spin(); });
    // slow turn while idle and on screen
    var onScreen = true, spinning = false;
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; if (onScreen) spin(); }).observe(box);
    function spin() {
      if (spinning || !S.map) return;
      spinning = true;
      (function step() {
        if (!turning || touched || !onScreen || document.hidden || reduce || S.v === "2d") { spinning = false; return; }
        if (S.map.isMoving()) { requestAnimationFrame(step); return; }   // never cut a flight short
        S.map.setBearing(S.map.getBearing() + 0.045);
        requestAnimationFrame(step);
      })();
    }
    // ---------------------------------------------------------------- paint a year (heights glide)
    // focus: one tower keeps its colour, the others fade toward the paper (null restores all)
    var foc = null;
    function focus(id) {
      foc = id;
      if (!S.map) return;
      Object.keys(cur).forEach(function (k) {
        if (!(cur[k].h > 0)) return;
        S.map.setFeatureState({ source: "t", id: +k }, { col: foc == null || +k === +foc ? cur[k].col : d3.interpolateRgb(cur[k].col, C.PAPER)(0.7) });
      });
    }
    function paint(why) {
      if (!S.map || !S.tb) return;
      var y = S.tb.st.y, T = target(y), flat = S.v === "2d", dur = C.dur(why === "play" ? 650 : why === "init" || why === "lang" || why === "lay" ? 0 : 500);
      if (why === "play") touched = touched || false;
      var from = {}, ids = Object.keys(T.by);
      ids.forEach(function (id) {
        from[id] = shown[id] || 0;   // the height on screen, also in the middle of a glide
        if (!(T.by[id].h > 0) && from[id] > 0 && cur[id]) T.by[id] = Object.assign({}, T.by[id], { col: cur[id].col });   // a leaving tower keeps its colour while it shrinks
        S.map.setFeatureState({ source: "t", id: +id }, { col: foc == null || +id === +foc ? T.by[id].col : d3.interpolateRgb(T.by[id].col, C.PAPER)(0.7) });
        S.map.setFeatureState({ source: "g", id: +id }, { base: T.by[id].p > 0 ? (flat ? T.by[id].col : tint(T.by[id].col)) : C.NONE });
        if (flat) T.by[id] = Object.assign({}, T.by[id], { h: 0 });
      });
      cur = T.by;
      // only towers that stand (or are leaving) are in the source, so empty places draw no flat ghost shape
      function setTowers(keep) {
        var src = S.map.getSource("t"); if (!src) return;
        src.setData({ type: "FeatureCollection", features: towers.features.filter(function (q) { return keep(q.id); }) });
      }
      setTowers(function (id) { return from[id] > 0 || T.by[id].h > 0; });
      if (anim) cancelAnimationFrame(anim);
      var t0 = performance.now();
      (function frame(now) {
        var u = dur ? Math.min(1, (now - t0) / dur) : 1, e = why === "play" ? d3.easeSinInOut(u) : d3.easeCubicInOut(u);
        ids.forEach(function (id) { var a = from[id], b = T.by[id].h; if (a !== b || u === 1) { shown[id] = a + (b - a) * e; S.map.setFeatureState({ source: "t", id: +id }, { h: shown[id] }); } });
        if (u < 1) anim = requestAnimationFrame(frame); else { anim = null; setTowers(function (id) { return T.by[id].h > 0; }); }
      })(t0);
      // CO2 rings
      var em = pts.features.map(function (q) { return { q: q, v: co2(feats[q.id - 1].properties.k, y) || 0 }; }).sort(function (a, b) { return b.v - a.v; });
      em.forEach(function (e, i) { S.map.setFeatureState({ source: "p", id: e.q.id }, { r: i < 20 && e.v > 0 ? 34 * Math.sqrt(e.v / co2Max) : 0 }); });
      S.big = em.slice(0, 4);
      // names and prices; CO2 notes of the largest emitters. None while Play runs: they come back when it stops
      (S.marks || []).forEach(function (mk) { mk.remove(); });
      S.marks = [];
      clearTimeout(S.labT);
      if (why === "play") S.labT = setTimeout(function () { labels(T, y); declutter(); }, 900);
      else labels(T, y);
      yearMark.textContent = y;
      declutter();
      rank(T, y, flat);
    }
    function labels(T, y) {
      (S.marks || []).forEach(function (mk) { mk.remove(); });
      S.marks = [];
      function add(ll, a, b, cls, col) {
        var el = C.el("div", "cp-sky-lab" + (cls ? " " + cls : "")); el.appendChild(C.el("span", null, a)); el.appendChild(C.el("b", null, b));
        if (col) el.style.borderColor = col;
        var mk = new S.ml.Marker({ element: el, anchor: "bottom", offset: [0, -4] }).setLngLat(ll).addTo(S.map);
        mk._w = Math.max(a.length, b.length) * 6.3 + 12; mk._ll = ll; S.marks.push(mk);
      }
      if (LAY.lab) {
        var pick = T.rows.slice(0, nar ? 5 : 8);
        T.rows.filter(function (r) { return r.q.properties.t === "c"; }).sort(function (a, b) { return d3.geoArea(b.q) - d3.geoArea(a.q); }).slice(0, 2)
          .forEach(function (r) { if (pick.indexOf(r) < 0) pick.push(r); });
        pick.forEach(function (r) { add(r.q.properties.c, pname(r.q.properties.k), "US$ " + C.price(r.p), null, C.KEY[r.t] || C.INK); });
      }
      if (LAY.co2 && S.big) S.big.forEach(function (e) {
        if (!(e.v > 0)) return;
        var q = feats[e.q.id - 1];
        add(q.properties.c, pname(q.properties.k), C.t("sk_co2lab", { v: C.nf(e.v, 0) }), "cp-sky-lab-co2", null);
      });
      declutter();
    }
    // hide labels that would overlap a higher-ranked one or leave the map (rerun while the camera moves)
    function declutter() {
      if (!S.map || !S.marks) return;
      var placed = [], W0 = box.clientWidth, H0 = box.clientHeight;
      S.marks.forEach(function (mk) {
        var p = S.map.project(mk._ll), b = [p.x - mk._w / 2, p.y - 34, mk._w, 30];
        var ok = b[0] > 2 && b[0] + b[2] < W0 - 46 && b[1] > 2 && p.y < H0 - 4 &&
          !placed.some(function (o) { return b[0] < o[0] + o[2] + 4 && b[0] + b[2] + 4 > o[0] && b[1] < o[1] + o[3] && b[1] + b[3] > o[1]; });
        mk.getElement().style.visibility = ok ? "visible" : "hidden";
        if (ok) placed.push(b);
      });
    }
    function rank(T, y, flat) {
      // ranking list
      listH.textContent = C.t(S.mode === "ecp" ? "sk_liste" : "sk_list", { y: y });
      list.textContent = "";
      if (!hov) focus(null);   // a row under the pointer is about to go: no stale dimming
      var top = T.rows.slice(0, nar ? 6 : 10), mx = top.length ? top[0].p : 1;
      top.forEach(function (r) {
        var li = C.el("li"), b = C.el("button", "cp-sky-row"); b.type = "button";
        var nm = C.el("span", "cp-sky-n", pname(r.q.properties.k)), v = C.el("span", "cp-sky-v", "US$ " + C.price(r.p));
        var trk = C.el("span", "cp-sky-trk"), fil = C.el("span", "cp-sky-fil");
        fil.style.width = (100 * r.p / mx).toFixed(1) + "%"; fil.style.background = S.mode === "ecp" ? ecpFill(r.t, r.p) : C.fill(r.t, r.p);
        trk.appendChild(fil); b.appendChild(nm); b.appendChild(v); b.appendChild(trk);
        b.addEventListener("click", function () { fly(r.q); });
        b.addEventListener("mouseenter", function () { focus(r.q.id); });
        b.addEventListener("mouseleave", function () { focus(null); });
        li.appendChild(b); list.appendChild(li);
      });
      var t = T.rows[0];
      C.title(fig, !t ? C.t("sk_title0", { y: y }) : S.mode === "ecp" ? C.t("sk_titlee", { y: y, name: pname(t.q.properties.k), p: C.price(t.p) })
        : C.t(flat ? "sk_title2d" : "sk_title", { y: y, n: T.rows.length, name: pname(t.q.properties.k), p: C.price(t.p) }));
    }
    var viewBar = fig.querySelector(".cp-skyview");
    function setView(k, init) {
      S.v = k; C.hs.set("sv", k === "2d" ? "2d" : null);
      if (!S.map) return;
      if (k === "2d") { turning = false; S.map.easeTo({ pitch: 0, bearing: 0, duration: init ? 0 : C.dur(900) || 0 }); }
      else { turning = !reduce && !S.paused; touched = false; S.map.easeTo({ pitch: VIEW.pitch, bearing: VIEW.bearing, duration: init ? 0 : C.dur(900) || 0 }); S.map.once("moveend", spin); }
      S.relabel(); if (!init) paint("view");
    }
    S.setView = setView;
    if (viewBar) C.seg(viewBar, [["2d", "2D"], ["3d", "3D"]], S.v, function (k) { setView(k); });
    function modePills() {
      if (!modeBar) return;   // the teaser has no controls
      C.seg(modeBar, [["wb", C.t("sk_mode_wb")], ["ecp", C.t("sk_mode_ecp")]], S.mode, function (k) {
        S.mode = k; C.hs.set("sm", k === "ecp" ? "ecp" : null); keys();
        // setBounds repaints through the time bar's onChange; paint here only before the bar exists
        if (S.tb) { if (k === "ecp") S.tb.setBounds(E.years[0], E.years[E.years.length - 1], C.t("sk_ecp_note")); else S.tb.setBounds(Y0, Y[Y.length - 1], ""); }
      });
    }
    S.modePills = modePills;
    modePills();
    keys();
  });
})();
