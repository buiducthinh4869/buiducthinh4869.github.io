/* Trade atlas 1.1, opening map: the main bilateral flows of the product (data/trade/fl/<hs4>.json). The ten
   largest exporter -> buyer flows of the year are drawn as curves between country centres (quadratic arcs),
   width by value, a light ink colour (not the industry colour, so they do not read as columns), a dot at the
   buyer's end; flows with Vietnam at either end are always drawn and darker. On a year change or Play the lines
   fade out and back in (no jump; none under reduced motion). Hover: "China → United States: US$ 43 bn (11% of
   world trade in this product)". A "Main flows" check box turns them off (hash fl=0); the teaser shows them
   and writes no hash. Lines sit on the map canvas, under the HTML labels, so they never cover a label.
   Called by trade_skyline.js once the map has loaded: S.fl = TA.skyFlows(S, fig, fid, teaser). */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    fl_box: "Main flows", fl_tip: "{a} → {b}: {v} ({p} of world trade in this product)",
    fl_key: "Lines: the 10 largest flows (exporter to buyer, dot at the buyer); Vietnam's flows darker"
  }, {
    fl_box: "Dòng hàng chính", fl_tip: "{a} → {b}: {v} ({p} thương mại thế giới của sản phẩm này)",
    fl_key: "Đường: 10 dòng hàng lớn nhất (nước bán tới nước mua, chấm ở nước mua); dòng của Việt Nam đậm hơn"
  });
  var LINE = "#7b8288", N = 10, FADE = 260;
  function arc(a, b) {
    if (b[0] - a[0] > 180) b = [b[0] - 360, b[1]]; else if (a[0] - b[0] > 180) b = [b[0] + 360, b[1]];   // the short way (the map repeats the world)
    var dx = b[0] - a[0], dy = b[1] - a[1], d = Math.sqrt(dx * dx + dy * dy) || 1;
    var c = [(a[0] + b[0]) / 2 - dy / d * d * 0.22, (a[1] + b[1]) / 2 + dx / d * d * 0.22], pts = [];
    for (var i = 0; i <= 32; i++) {
      var t = i / 32, u = 1 - t;
      pts.push([u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], Math.max(-84, Math.min(84, u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]))]);
    }
    return pts;
  }
  T.skyFlows = function (S, fig, fid, TZ) {
    var map = S.map, on = TZ ? true : T.hs.get("fl") !== "0", data = {}, cur = null, tm = null, rows = [];
    map.addSource("fl", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    map.addLayer({ id: "flw", type: "line", source: "fl", filter: ["==", ["geometry-type"], "LineString"],
      layout: { "line-cap": "round", "line-join": "round", "line-sort-key": ["get", "vn"] },
      paint: { "line-color": ["case", ["==", ["get", "vn"], 1], T.INK, LINE], "line-width": ["get", "w"],
        "line-opacity": 0, "line-opacity-transition": { duration: T.dur(FADE), delay: 0 } } });
    map.addLayer({ id: "fle", type: "circle", source: "fl", filter: ["==", ["geometry-type"], "Point"],
      paint: { "circle-radius": ["+", 1.6, ["/", ["get", "w"], 2]], "circle-color": ["case", ["==", ["get", "vn"], 1], T.INK, LINE],
        "circle-opacity": 0, "circle-opacity-transition": { duration: T.dur(FADE), delay: 0 }, "circle-stroke-width": 0 } });
    map.addLayer({ id: "flh", type: "line", source: "fl", filter: ["==", ["geometry-type"], "LineString"], paint: { "line-color": "#000", "line-width": 12, "line-opacity": 0 } });
    function show(v) {
      map.setPaintProperty("flw", "line-opacity", v ? ["case", ["==", ["get", "vn"], 1], 0.92, 0.62] : 0);
      map.setPaintProperty("fle", "circle-opacity", v ? ["case", ["==", ["get", "vn"], 1], 0.95, 0.7] : 0);
    }
    // the check box, in the control bar of the full page
    var bar = fig.querySelector(".cp-bar"), lab = null, box = null;
    if (!TZ && bar) {
      lab = T.el("label", "ta-flt"); box = document.createElement("input"); box.type = "checkbox"; box.checked = on;
      lab.appendChild(box); lab.appendChild(T.el("span", null, T.t("fl_box"))); bar.appendChild(lab);
      box.addEventListener("change", function () { on = box.checked; T.hs.set("fl", on ? null : "0"); api.update(S.tb.st.y, "toggle"); });
      T.onLang(function () { lab.lastChild.textContent = T.t("fl_box"); });
    }
    function feats(y, F) {
      var r = (F && F[String(y)]) || [], top = r.slice(0, N).concat(r.slice(N).filter(function (q) { return q[0] === "VNM" || q[1] === "VNM"; }));
      top = top.filter(function (q) { return fid[q[0]] && fid[q[1]]; });
      rows = top;
      var mx = d3.max(top, function (q) { return q[2]; }) || 1, out = [];
      top.forEach(function (q, n) {
        var a = fid[q[0]].properties.c, b = fid[q[1]].properties.c, vn = q[0] === "VNM" || q[1] === "VNM" ? 1 : 0;
        var w = 1 + 6 * Math.sqrt(q[2] / mx), p = { n: n, vn: vn, w: w };
        out.push({ type: "Feature", properties: p, geometry: { type: "LineString", coordinates: arc(a, b) } });
        out.push({ type: "Feature", properties: p, geometry: { type: "Point", coordinates: arc(a, b)[32] } });
      });
      return { type: "FeatureCollection", features: out };
    }
    var api = {
      update: function (y, why) {
        var k = S.k;
        if (on) api.key();
        (data[k] ? Promise.resolve(data[k]) : T.loadFL(k).then(function (F) { data[k] = F || {}; return data[k]; })).then(function (F) {
          if (k !== S.k || !map.getSource("fl")) return;
          var tag = k + "|" + y + "|" + on;
          if (tag === cur) { show(on); return; }
          cur = tag; clearTimeout(tm);
          var fade = why === "init" || why === "lang" || why === "mode" ? 0 : T.dur(FADE);
          show(false);
          tm = setTimeout(function () { map.getSource("fl").setData(on ? feats(y, F) : { type: "FeatureCollection", features: [] }); show(on); }, fade);
        });
      },
      key: function () {
        var kb = fig.querySelector(".cp-key-col");
        if (kb && !kb.querySelector(".ta-flkey")) { var k2 = T.key(null, [{ k: "line", c: LINE, w: 2.5, t: T.t("fl_key") }]); k2.classList.add("ta-flkey"); kb.appendChild(k2); }
      },
      hover: function (ev) {
        if (!on || !map.getLayer("flh")) return false;
        var f = map.queryRenderedFeatures(ev.point, { layers: ["flh"] })[0];
        if (!f) return false;
        var q = rows[f.properties.n]; if (!q) return false;
        var st = S.F && S.F.st && S.F.st[T.Y.indexOf(S.tb.st.y)], X = st ? st[0] : null;
        T.tip.show(ev.originalEvent, T.card({ m: [T.t("fl_tip", { a: T.cname(q[0]), b: T.cname(q[1]), v: T.usd(q[2]), p: X ? T.pct(q[2] / X, 0) : "–" })] }));
        return true;
      }
    };
    return api;
  };
})();
