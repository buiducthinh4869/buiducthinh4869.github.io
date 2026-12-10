/* Trade atlas, opening globe: the main bilateral flows of the product (data/trade/fl/<hs4>.json).
   Design of 2026-12-10 (Thinh: width alone was hard to read; seller colours and numbers on the lines were too busy):
   every flow is a great-circle line in one plum hue, light to dark in five classes of value (quantiles of the flows of
   that year, with a key in US$), width rising a little as a second cue, and a small dot at the buyer's end. Pointing at
   a line brings it forward, fades the others and shows a card: seller → buyer, year, value, share of world trade in the
   product, rank among the flows, share of the seller's exports and of the buyer's imports of the product, change from
   the year before. A list "Largest flows" beside the globe ranks them with bars in the same hue; pointing at a row does
   the same as pointing at its line, a click flies to it. The ten largest flows of the year are drawn, plus those of the
   chosen countries among the published ones. A "Main flows" check box turns them off (hash fl=0); the teaser shows
   them and writes no hash. Three dots run along each line from seller to buyer, faster for a larger flow (2.5 s a run
   for the largest, 11 s for the smallest; none under reduced motion, only while the globe is on screen). Called by trade_skyline.js once the map has loaded: S.fl = TA.skyFlows(S, fig, fid, teaser). */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    fl_box: "Main flows", fl_key: "Flow value (darker, and dots running faster, for a larger flow)",
    fl_list: "Largest flows in {y}", fl_none: "No flow data for this product and year.",
    fl_v: "Value:", fl_w: "Share of world trade in the product:", fl_rk: "Rank among flows:", fl_rkv: "{r} of the {n} largest", fl_rk50: "among the 50 largest",
    fl_s: "Share of {c} exports of it:", fl_b: "Share of {c} imports of it:", fl_ch: "Change from {y}:", fl_new: "not among the published flows in {y}"
  }, {
    fl_box: "Dòng hàng chính", fl_key: "Giá trị dòng hàng (càng đậm, chấm chạy càng nhanh khi dòng càng lớn)",
    fl_list: "Dòng hàng lớn nhất năm {y}", fl_none: "Không có số liệu dòng hàng cho sản phẩm và năm này.",
    fl_v: "Giá trị:", fl_w: "Tỷ trọng trong thương mại thế giới của sản phẩm:", fl_rk: "Hạng trong các dòng hàng:", fl_rkv: "{r} trong {n} dòng lớn nhất", fl_rk50: "trong 50 dòng lớn nhất",
    fl_s: "Tỷ trọng trong xuất khẩu sản phẩm này của {c}:", fl_b: "Tỷ trọng trong nhập khẩu sản phẩm này của {c}:", fl_ch: "Thay đổi so với {y}:", fl_new: "không nằm trong các dòng được công bố năm {y}"
  });
  T.FLR = ["#ecd3e2", "#d6a2c2", "#b8709f", "#8f4579", "#5e2350"];   // plum, light to dark (L* about 87 to 24)
  var N = 10, FADE = 260, NP = 48;
  function arc(a, b) {   // a great circle, longitudes unwrapped so the line never jumps across the date line
    var f = d3.geoInterpolate(a, b), pts = [];
    for (var i = 0; i <= NP; i++) {
      var p = f(i / NP);
      if (i) { var q = pts[i - 1][0]; while (p[0] - q > 180) p[0] -= 360; while (q - p[0] > 180) p[0] += 360; }
      pts.push(p);
    }
    return pts;
  }
  // the flat map (2D, centred on the Pacific): a gentle curve in map space instead of a great circle, which would bow far
  // toward the pole on a flat map; longitudes brought into the frame around 148 E
  function qarc(a, b) {
    function wrap(l) { while (l < -32) l += 360; while (l > 328) l -= 360; return l; }
    a = [wrap(a[0]), a[1]]; b = [wrap(b[0]), b[1]];
    var dx = b[0] - a[0], dy = b[1] - a[1], c = [(a[0] + b[0]) / 2 - dy * 0.18, (a[1] + b[1]) / 2 + dx * 0.18], pts = [];
    for (var i = 0; i <= NP; i++) { var t = i / NP, u = 1 - t; pts.push([u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], Math.max(-80, Math.min(80, u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]))]); }
    return pts;
  }
  var EMPTY = { type: "FeatureCollection", features: [] };

  T.skyFlows = function (S, fig, fid, TZ) {
    var map = S.map, on = TZ ? true : T.hs.get("fl") !== "0", data = {}, cur = null, tm = null, rows = [], all = [], arcs = [], hi = null, edges = [], F0 = null;
    map.addSource("fl", { type: "geojson", data: EMPTY });
    map.addLayer({ id: "flw", type: "line", source: "fl", filter: ["==", ["geometry-type"], "LineString"],
      layout: { "line-cap": "round", "line-join": "round", "line-sort-key": ["get", "q"] },
      paint: { "line-color": ["get", "col"], "line-width": ["get", "w"], "line-opacity": 0, "line-opacity-transition": { duration: T.dur(FADE), delay: 0 } } });
    map.addLayer({ id: "fle", type: "circle", source: "fl", filter: ["==", ["geometry-type"], "Point"],
      paint: { "circle-radius": ["+", 1.5, ["/", ["get", "w"], 2]], "circle-color": ["get", "col"], "circle-stroke-color": "#faf9f5", "circle-stroke-width": 1,
        "circle-opacity": 0, "circle-stroke-opacity": 0, "circle-opacity-transition": { duration: T.dur(FADE), delay: 0 }, "circle-stroke-opacity-transition": { duration: T.dur(FADE), delay: 0 } } });
    // dots flowing from seller to buyer, faster for a larger flow (Thinh, 2026-12-10: a close trade tie runs fast)
    map.addSource("flp", { type: "geojson", data: EMPTY });
    map.addLayer({ id: "flp", type: "circle", source: "flp",
      paint: { "circle-radius": ["get", "r"], "circle-color": "#faf9f5", "circle-stroke-color": ["get", "col"], "circle-stroke-width": 1.6, "circle-opacity": 0, "circle-stroke-opacity": 0 } });
    map.addLayer({ id: "flh", type: "line", source: "fl", filter: ["==", ["geometry-type"], "LineString"], paint: { "line-color": "#000", "line-width": 12, "line-opacity": 0 } });
    function show(v) {
      var lo = hi == null ? 0.92 : ["case", ["==", ["get", "n"], hi], 1, 0.12];
      map.setPaintProperty("flw", "line-opacity", v ? lo : 0);
      map.setPaintProperty("fle", "circle-opacity", v ? lo : 0);
      map.setPaintProperty("fle", "circle-stroke-opacity", v ? lo : 0);
      map.setPaintProperty("flp", "circle-opacity", v ? lo : 0);
      map.setPaintProperty("flp", "circle-stroke-opacity", v ? lo : 0);
      map.setPaintProperty("flw", "line-width", hi == null ? ["get", "w"] : ["case", ["==", ["get", "n"], hi], ["+", 1.5, ["get", "w"]], ["get", "w"]]);
    }
    function setHi(n) { if (n === hi) return; hi = n; show(on); [].forEach.call(list.children, function (li, i) { var b = li.firstChild; if (b && b.classList) b.classList.toggle("on", i === hi); }); }

    var bar = fig.querySelector(".cp-bar"), lab = null, box = null;
    if (!TZ && bar) {
      lab = T.el("label", "ta-flt"); box = document.createElement("input"); box.type = "checkbox"; box.checked = on;
      lab.appendChild(box); lab.appendChild(T.el("span", null, T.t("fl_box"))); bar.appendChild(lab);
      box.addEventListener("change", function () { on = box.checked; T.hs.set("fl", on ? null : "0"); api.update(S.tb.st.y, "toggle"); });
      T.onLang(function () { lab.lastChild.textContent = T.t("fl_box"); });
    }
    var side = fig.querySelector(".cp-sky-side"), listH = T.el("p", "cp-sky-lh ta-fl-h"), list = T.el("ol", "ta-fl-list");
    if (side && !TZ) { side.appendChild(listH); side.appendChild(list); }

    function chosen(c) { return TZ ? c === "VNM" : T.chosen(c); }
    function cls(v) { var i = 0; while (i < edges.length && v >= edges[i]) i++; return i; }
    function colOf(v) { return T.FLR[cls(v)]; }
    function pick(y, F) {
      all = (F && F[String(y)]) || [];
      var top = all.slice(0, N).concat(all.slice(N).filter(function (q) { return chosen(q[0]) || chosen(q[1]); }));
      return top.filter(function (q) { return fid[q[0]] && fid[q[1]]; });
    }
    function feats() {
      var mx = d3.max(rows, function (q) { return q[2]; }) || 1, out = [];
      var vs = rows.map(function (q) { return q[2]; }).sort(d3.ascending);
      edges = [0.2, 0.4, 0.6, 0.8].map(function (p) { return d3.quantile(vs, p); });
      arcs = rows.map(function (q) { return (S.v === "2d" ? qarc : arc)(fid[q[0]].properties.c, fid[q[1]].properties.c); });
      rows.forEach(function (q, n) {
        var p = { n: n, q: cls(q[2]), w: 1.2 + 2.6 * Math.sqrt(q[2] / mx), col: colOf(q[2]) };
        out.push({ type: "Feature", properties: p, geometry: { type: "LineString", coordinates: arcs[n] } });
        out.push({ type: "Feature", properties: p, geometry: { type: "Point", coordinates: arcs[n][NP] } });
      });
      return { type: "FeatureCollection", features: out };
    }
    // the card for one flow
    var side2 = {};
    function sideOf(k) {   // exporters' and buyers' totals of the product (cached files)
      if (side2[k]) return side2[k];
      return (side2[k] = Promise.all([T.loadK(k).catch(function () { return null; }), T.loadKI ? T.loadKI(k).catch(function () { return null; }) : null]));
    }
    var sideV = null;
    function poss(c) { var n = T.cname(c); return T.vi() ? n : n + (/s$/.test(n) ? "'" : "'s"); }
    function card(n) {
      var q = rows[n], y = S.tb.st.y, st = S.F && S.F.st && S.F.st[T.Y.indexOf(y)], X = st ? st[0] : null;
      var r = [[T.t("fl_v"), T.usd(q[2])], [T.t("fl_w"), X ? T.pct(q[2] / X, 1) : "–"], [T.t("fl_rk"), all.indexOf(q) < 20 ? T.t("fl_rkv", { r: all.indexOf(q) + 1, n: Math.min(20, all.length) }) : T.t("fl_rk50")]];
      if (sideV && sideV.k === S.k) {
        var ex = sideV.e && sideV.e.y[String(y)], im = sideV.i && sideV.i.y[String(y)];
        var e = ex && ex.filter(function (z) { return z[0] === q[0]; })[0], b = im && im.filter(function (z) { return z[0] === q[1]; })[0];
        if (e && e[1]) r.push([T.t("fl_s", { c: poss(q[0]) }), T.pct(q[2] / e[1], 0)]);
        if (b && b[1]) r.push([T.t("fl_b", { c: poss(q[1]) }), T.pct(q[2] / b[1], 0)]);
      }
      var m = [], prev = F0 && F0[String(y - 1)];
      if (prev) {
        var p = prev.filter(function (z) { return z[0] === q[0] && z[1] === q[1]; })[0];
        if (p && p[2]) r.push([T.t("fl_ch", { y: y - 1 }), (q[2] >= p[2] ? "+" : "") + T.pct(q[2] / p[2] - 1, 0)]);
        else m.push(T.t("fl_ch", { y: y - 1 }) + " " + T.t("fl_new", { y: y - 1 }));
      }
      return T.card({ sw: colOf(q[2]), h: T.cname(q[0]) + " → " + T.cname(q[1]) + " · " + y, rows: r, m: m });
    }
    function paintList() {
      if (!side || TZ) return;
      listH.textContent = on ? T.t("fl_list", { y: S.tb.st.y }) : "";
      list.textContent = "";
      if (!on) return;
      if (!rows.length) { list.appendChild(T.el("li", "cp-note", T.t("fl_none"))); return; }
      var mx = rows[0][2];
      rows.slice(0, T.narrow(fig.clientWidth) ? 5 : 8).forEach(function (q, n) {
        var li = T.el("li"), b = T.el("button", "ta-fl-row" + (hi === n ? " on" : "")); b.type = "button";
        var nm = T.el("span", "ta-fl-n", T.cname(q[0]) + " → " + T.cname(q[1]));
        var v = T.el("span", "ta-fl-v", T.usd(q[2])), trk = T.el("span", "cp-sky-trk"), fil = T.el("span", "cp-sky-fil");
        fil.style.width = (100 * q[2] / mx).toFixed(1) + "%"; fil.style.background = colOf(q[2]);
        trk.appendChild(fil); b.appendChild(nm); b.appendChild(v); b.appendChild(trk);
        function enter(ev) { setHi(n); var r = b.getBoundingClientRect(); T.tip.show({ clientX: r.left - 10, clientY: r.top + 10 }, card(n)); }
        function leave() { setHi(null); T.tip.hide(); }
        b.addEventListener("mouseenter", enter); b.addEventListener("focus", enter);
        b.addEventListener("mouseleave", leave); b.addEventListener("blur", leave);
        b.addEventListener("click", function () { map.flyTo({ center: arcs[n][NP / 2], zoom: Math.max(map.getZoom(), 1.6), duration: T.dur(1400) || 0, essential: true }); });
        li.appendChild(b); list.appendChild(li);
      });
    }
    function key() {
      var kb = fig.querySelector(".cp-key-col"); if (!kb) return;
      var old = kb.querySelector(".ta-flkey"); if (old) old.remove();
      if (!on || !rows.length) return;
      // the label on its own line, so the ramp fits a phone
      var k2 = T.el("div", "cp-key ta-flkey"), r = T.rampKey("", T.FLR, [""].concat(edges.map(function (e) { return T.usd(e).replace(/^US\$ /, "").replace(/ US\$$/, ""); })), "");
      r.style.gridTemplateColumns = "0 repeat(" + T.FLR.length + ", 46px)";
      k2.appendChild(T.el("span", "cp-key-t", T.t("fl_key") + " · US$")); k2.appendChild(r); kb.appendChild(k2);
    }

    var raf = null, vis = true, last = 0, mx0 = 1;
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; loop(); }).observe(map.getContainer());
    document.addEventListener("visibilitychange", loop);
    function at(pts, u) { var x = u * NP, i = Math.min(NP - 1, Math.floor(x)), t = x - i; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t]; }
    function dots(now) {
      var out = [];
      rows.forEach(function (q, n) {
        var f = Math.sqrt(q[2] / mx0), per = 11000 - 8500 * f, col = colOf(q[2]), r = 1.8 + 1.2 * f;   // one run takes 11 s for the smallest flow, 2.5 s for the largest
        for (var j = 0; j < 3; j++) out.push({ type: "Feature", properties: { n: n, col: col, r: r }, geometry: { type: "Point", coordinates: at(arcs[n], ((now / per) + j / 3 + n * 0.137) % 1) } });
      });
      return { type: "FeatureCollection", features: out };
    }
    function frame(now) {
      raf = null;
      if (!on || !vis || document.hidden || T.reduced() || !rows.length) return;
      if (now - last > 33) { last = now; var src = map.getSource("flp"); if (src) src.setData(dots(now)); }
      raf = requestAnimationFrame(frame);
    }
    function loop() {
      var src = map.getSource("flp");
      if (!on || !rows.length || T.reduced()) { if (src) src.setData(EMPTY); return; }   // still lines under reduced motion
      if (!raf) raf = requestAnimationFrame(frame);
    }

    var api = {
      update: function (y, why) {
        var k = S.k;
        (data[k] ? Promise.resolve(data[k]) : T.loadFL(k).then(function (F) { data[k] = F || {}; return data[k]; })).then(function (F) {
          if (k !== S.k || !map.getSource("fl")) return;
          F0 = F;
          sideOf(k).then(function (a) { if (k === S.k) sideV = { k: k, e: a[0], i: a[1] }; });
          var tag = k + "|" + y + "|" + on + "|" + S.v + "|" + (TZ ? "" : T.st.cs.join());
          if (tag === cur) { show(on); key(); return; }
          cur = tag; clearTimeout(tm);
          var fade = why === "init" || why === "lang" || why === "mode" ? 0 : T.dur(FADE);
          show(false);
          tm = setTimeout(function () {
            rows = on ? pick(y, F) : []; hi = null;
            mx0 = d3.max(rows, function (q) { return q[2]; }) || 1;
            map.getSource("fl").setData(on && rows.length ? feats() : EMPTY);
            key(); paintList(); show(on); loop();
          }, fade);
        });
      },
      key: key,
      hover: function (ev) {
        if (!on || !map.getLayer("flh")) return false;
        var f = map.queryRenderedFeatures(ev.point, { layers: ["flh"] })[0];
        if (!f) { if (hi != null) setHi(null); return false; }
        var n = f.properties.n; if (!rows[n]) return false;
        setHi(n); T.tip.show(ev.originalEvent, card(n));
        return true;
      }
    };
    T.onLang(function () { key(); paintList(); });
    map.on("mouseout", function () { if (hi != null) setHi(null); });
    return api;
  };
})();
