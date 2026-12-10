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
    sk_titlee: "In {y}, the highest economy-wide carbon price was {name}'s at US$ {p} a tonne of CO₂",
    sk_list: "Highest prices in {y}", sk_liste: "Highest effective prices in {y}",
    sk_h: "Column height = price per tonne (2021 US$)", sk_turn: "Pause turning", sk_turn2: "Turn the map",
    sk_v_world: "World", sk_v_eu: "Europe", sk_v_na: "North America", sk_v_ap: "Asia and Pacific", sk_v_la: "Latin America", sk_hint: "Drag to move; right-drag or two fingers to tilt and turn; + and − to zoom.",
    sk_mode_wb: "Listed price", sk_mode_ecp: "Effective price, whole economy",
    sk_inst: "In force:", sk_price: "Price:", sk_peff: "Effective price over all CO₂:", sk_none: "No carbon price this year",
    sk_nogl: "This view needs WebGL, which this browser does not offer. The flat map in section 1 shows the same prices.",
    sk_ecp_note: "Effective prices run to 2022."
  }, {
    sk_title: "Năm {y}, {n} quốc gia, bang và tỉnh có giá carbon; cột cao nhất là {name} với {p} US$ mỗi tấn",
    sk_title0: "Năm {y}, chưa nơi nào có giá carbon",
    sk_titlee: "Năm {y}, giá carbon hiệu dụng của cả nền kinh tế cao nhất thuộc về {name}: {p} US$ mỗi tấn CO₂",
    sk_list: "Giá cao nhất năm {y}", sk_liste: "Giá hiệu dụng cao nhất năm {y}",
    sk_h: "Chiều cao cột = giá mỗi tấn (USD năm 2021)", sk_turn: "Dừng xoay", sk_turn2: "Xoay bản đồ",
    sk_v_world: "Thế giới", sk_v_eu: "Châu Âu", sk_v_na: "Bắc Mỹ", sk_v_ap: "Châu Á và Thái Bình Dương", sk_v_la: "Mỹ Latinh", sk_hint: "Kéo để di chuyển; kéo chuột phải hoặc hai ngón tay để nghiêng và xoay; + và − để phóng to, thu nhỏ.",
    sk_mode_wb: "Giá niêm yết", sk_mode_ecp: "Giá hiệu dụng, cả nền kinh tế",
    sk_inst: "Đang áp dụng:", sk_price: "Giá:", sk_peff: "Giá hiệu dụng trên toàn bộ CO₂:", sk_none: "Năm này chưa có giá carbon",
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

  C.mount("sky", ["instruments", "geo", "ecp"], function (fig, W, G, E) {
    var plot = fig.querySelector(".cp-plot"), Y = W.years, Y0 = Y[0];
    var S = fig._sky;
    if (S) { S.relabel(); if (S.map) S.map.resize(); return; }   // redraws on width or language keep the map
    plot.textContent = "";
    S = fig._sky = { mode: C.hs.get("sm") === "ecp" ? "ecp" : "wb" };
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
    bar.appendChild(views); bar.appendChild(turnBtn); bar.appendChild(hint); plot.appendChild(bar);
    var listH = C.el("p", "cp-sky-lh"), list = C.el("ol", "cp-sky-list");
    side.appendChild(listH); side.appendChild(list);
    var modeBar = fig.querySelector(".cp-skymode");
    function keys() {
      keyBox.textContent = "";
      if (S.mode === "ecp") keyBox.appendChild(C.rampKey([[C.t("tax"), C.RAMP.tax], [C.t("ets"), C.RAMP.ets], [C.t("both"), C.RAMP.both]], [""].concat(ECPB.map(String)), C.t("sk_h")));
      else keyBox.appendChild(C.rampKey([[C.t("tax"), C.RAMP.tax], [C.t("ets"), C.RAMP.ets], [C.t("both"), C.RAMP.both]], [""].concat(C.BREAKS.map(String)), C.t("sk_h")));
    }
    if (!glOK()) { box.appendChild(C.el("p", "cp-note", C.t("sk_nogl"))); S.relabel = function () {}; return; }
    // ---------------------------------------------------------------- the map
    var reduce = C.reduced(), cur = {}, anim = null, turning = !reduce, touched = false, hov = null;
    S.relabel = function () {
      turnBtn.textContent = C.t(turning ? "sk_turn" : "sk_turn2"); hint.textContent = C.t("sk_hint");
      C.seg(views, VIEWS.map(function (v) { return [v.k, C.t("sk_v_" + v.k)]; }), S.view || "world", function (k) { S.view = k; go(k); });
      keys(); if (S.tb) paint("lang");
    };
    var VIEWS = [{ k: "world", c: nar ? [25, 30] : [8, 30], z: nar ? 1.35 : 1.15, p: nar ? 40 : 46, b: -10 },
      { k: "eu", c: [14, 50], z: 3.1, p: 56, b: -14 }, { k: "na", c: [-96, 47], z: 2.4, p: 54, b: -8 },
      { k: "ap", c: [122, 30], z: 2.3, p: 54, b: -10 }, { k: "la", c: [-68, -16], z: 2.3, p: 52, b: -8 }];
    var VIEW = nar ? { center: [25, 30], zoom: 0.55, pitch: 40, bearing: -10 } : { center: [8, 30], zoom: 1.15, pitch: 46, bearing: -10 };
    loadML().then(function (ml) {
      var map = S.map = new ml.Map({
        container: box, attributionControl: false, dragRotate: true, scrollZoom: false, cooperativeGestures: !!(window.matchMedia && matchMedia("(pointer: coarse)").matches),
        renderWorldCopies: false, maxPitch: 70, minZoom: 0, maxZoom: 6,
        center: VIEW.center, zoom: VIEW.zoom, pitch: VIEW.pitch, bearing: VIEW.bearing,
        style: { version: 8, sources: { g: { type: "geojson", data: fc, promoteId: "id" }, t: { type: "geojson", data: { type: "FeatureCollection", features: [] }, promoteId: "id" } }, layers: [
          { id: "bg", type: "background", paint: { "background-color": C.PAPER } },
          { id: "land", type: "fill", source: "g", paint: { "fill-color": ["coalesce", ["feature-state", "base"], C.NONE], "fill-outline-color": "#d9d5cb" } },
          { id: "ext", type: "fill-extrusion", source: "t", paint: {
            "fill-extrusion-color": ["coalesce", ["feature-state", "col"], C.NONE],
            "fill-extrusion-height": ["interpolate", ["exponential", 2], ["zoom"],   // towers keep a readable height when zoomed in
              0, ["*", 1.6, ["coalesce", ["feature-state", "h"], 0]], 1, ["coalesce", ["feature-state", "h"], 0],
              3, ["*", 0.36, ["coalesce", ["feature-state", "h"], 0]], 5, ["*", 0.12, ["coalesce", ["feature-state", "h"], 0]]], "fill-extrusion-base": 0,
            "fill-extrusion-opacity": 0.94, "fill-extrusion-vertical-gradient": true } }] }
      });
      map.addControl(new ml.NavigationControl({ showCompass: true, visualizePitch: true }), "top-right");
      ["mousedown", "touchstart", "wheel", "dragstart"].forEach(function (ev) { map.on(ev, function () { touched = true; }); });
      map.on("load", function () {
        map.setLight({ anchor: "map", position: [1.4, 210, 35], intensity: 0.45, color: "#ffffff" });
        S.tb = C.timebar(fig, { id: "sky", min: Y0, max: Y[Y.length - 1], since: 2005, onChange: function (s, why) { paint(why); } });
        if (S.mode === "ecp") S.tb.setBounds(E.years[0], E.years[E.years.length - 1], C.t("sk_ecp_note"));
        S.relabel(); paint("init"); spin();
      });
      // hover card
      map.on("mousemove", function (ev) {
        var f = map.queryRenderedFeatures(ev.point, { layers: ["ext", "land"] })[0];
        var id = f ? f.id : null;
        if (id !== hov) {
          if (hov) map.setFeatureState({ source: "t", id: hov }, { col: cur[hov] ? cur[hov].col : C.NONE });
          hov = id;
          if (hov && cur[hov] && cur[hov].h > 0) map.setFeatureState({ source: "t", id: hov }, { col: C.INK });
        }
        if (!f) { C.tip.hide(); return; }
        C.tip.show(ev.originalEvent, card(feats[f.id - 1], S.tb.st.y));
      });
      map.on("mouseout", function () { C.tip.hide(); if (hov) map.setFeatureState({ source: "t", id: hov }, { col: cur[hov] ? cur[hov].col : C.NONE }); hov = null; });
      map.on("click", function (ev) { var f = map.queryRenderedFeatures(ev.point, { layers: ["ext", "land"] })[0]; if (f) fly(feats[f.id - 1]); });
    }, function () { box.appendChild(C.el("p", "cp-note", C.t("sk_nogl"))); });
    function card(q, y) {
      var k = q.properties.k, rows = [], m = [];
      if (S.mode === "ecp") {
        var e = ecpOf(k, y);
        rows.push([C.t("sk_peff"), e ? "US$ " + C.price(e.p) : "–"]);
        return C.card({ h: pname(k) + " · " + y, sw: e ? ecpFill(e.t, e.p) : null, rows: rows });
      }
      var s = stateOf(k, y);
      if (!s) return C.card({ h: pname(k) + " · " + y, m: [C.t("sk_none")] });
      rows.push([C.t("sk_price"), "US$ " + C.price(s.p)]);
      s.on.slice().sort(function (a, b) { return b.p[y - Y0] - a.p[y - Y0]; }).forEach(function (x) { m.push(C.iname(x) + ": US$ " + C.price(x.p[y - Y0])); });
      return C.card({ h: pname(k) + " · " + y, sw: C.fill(s.t, s.p), rows: rows, m: [C.t("sk_inst")].concat(m) });
    }
    function fly(q) {
      touched = true;
      var c = q.properties.c;
      S.map.flyTo({ center: c, zoom: q.properties.t === "s" ? 3.6 : 3, pitch: 58, bearing: S.map.getBearing() - 20, duration: C.dur(1800) || 0, essential: true });
    }
    function go(k) {
      var v = VIEWS.filter(function (q) { return q.k === k; })[0] || VIEWS[0];
      touched = k !== "world";
      if (!S.map) return;
      S.map.flyTo({ center: v.c, zoom: v.z + (nar ? -0.8 : 0), pitch: v.p, bearing: v.b, duration: C.dur(1600) || 0, essential: true });
      if (k === "world") spin();
    }
    turnBtn.addEventListener("click", function () { turning = !turning; touched = false; S.relabel(); spin(); });
    // slow turn while idle and on screen
    var onScreen = true, spinning = false;
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { onScreen = es[0].isIntersecting; if (onScreen) spin(); }).observe(box);
    function spin() {
      if (spinning || !S.map) return;
      spinning = true;
      (function step() {
        if (!turning || touched || !onScreen || document.hidden || reduce) { spinning = false; return; }
        S.map.setBearing(S.map.getBearing() + 0.045);
        requestAnimationFrame(step);
      })();
    }
    // ---------------------------------------------------------------- paint a year (heights glide)
    function paint(why) {
      if (!S.map || !S.tb) return;
      var y = S.tb.st.y, T = target(y), dur = C.dur(why === "play" ? 650 : why === "init" || why === "lang" ? 0 : 500);
      if (why === "play") touched = touched || false;
      var from = {}, ids = Object.keys(T.by);
      ids.forEach(function (id) {
        from[id] = cur[id] ? cur[id].h : 0;
        S.map.setFeatureState({ source: "t", id: +id }, { col: hov == id && T.by[id].h > 0 ? C.INK : T.by[id].col });
        S.map.setFeatureState({ source: "g", id: +id }, { base: T.by[id].h > 0 ? tint(T.by[id].col) : C.NONE });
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
        ids.forEach(function (id) { var a = from[id], b = T.by[id].h; if (a !== b || u === 1) S.map.setFeatureState({ source: "t", id: +id }, { h: a + (b - a) * e }); });
        if (u < 1) anim = requestAnimationFrame(frame); else { anim = null; setTowers(function (id) { return T.by[id].h > 0; }); }
      })(t0);
      // ranking list
      listH.textContent = C.t(S.mode === "ecp" ? "sk_liste" : "sk_list", { y: y });
      list.textContent = "";
      var top = T.rows.slice(0, nar ? 6 : 10), mx = top.length ? top[0].p : 1;
      top.forEach(function (r) {
        var li = C.el("li"), b = C.el("button", "cp-sky-row"); b.type = "button";
        var nm = C.el("span", "cp-sky-n", pname(r.q.properties.k)), v = C.el("span", "cp-sky-v", "US$ " + C.price(r.p));
        var trk = C.el("span", "cp-sky-trk"), fil = C.el("span", "cp-sky-fil");
        fil.style.width = (100 * r.p / mx).toFixed(1) + "%"; fil.style.background = S.mode === "ecp" ? ecpFill(r.t, r.p) : C.fill(r.t, r.p);
        trk.appendChild(fil); b.appendChild(nm); b.appendChild(v); b.appendChild(trk);
        b.addEventListener("click", function () { fly(r.q); });
        b.addEventListener("mouseenter", function () { S.map.setFeatureState({ source: "t", id: r.q.id }, { col: C.INK }); });
        b.addEventListener("mouseleave", function () { S.map.setFeatureState({ source: "t", id: r.q.id }, { col: cur[r.q.id].col }); });
        li.appendChild(b); list.appendChild(li);
      });
      var t = T.rows[0];
      C.title(fig, !t ? C.t("sk_title0", { y: y }) : S.mode === "ecp" ? C.t("sk_titlee", { y: y, name: pname(t.q.properties.k), p: C.price(t.p) })
        : C.t("sk_title", { y: y, n: T.rows.length, name: pname(t.q.properties.k), p: C.price(t.p) }));
    }
    C.seg(modeBar, [["wb", C.t("sk_mode_wb")], ["ecp", C.t("sk_mode_ecp")]], S.mode, function (k) {
      S.mode = k; C.hs.set("sm", k === "ecp" ? "ecp" : null);
      if (S.tb) { if (k === "ecp") S.tb.setBounds(E.years[0], E.years[E.years.length - 1], C.t("sk_ecp_note")); else S.tb.setBounds(Y0, Y[Y.length - 1], ""); }
      keys(); paint("mode");
    });
    keys();
  });
})();
