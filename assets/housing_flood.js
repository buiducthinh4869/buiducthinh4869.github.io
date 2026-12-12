/* Housing atlas 4.0, section 10: flood exposure (data-hs "flood_map", "flood_bins", "flood_streets", "flood_price"), descriptive only.
   Split from housing_research.js on 2026-12-12 (file size rule). Needs housing_core.js, housing_v4.js (H.v4), d3; at call time
   H.map3d and H.research (housing_research.js) and H.m4 (housing_maps4.js). Loaded before housing_research.js, whose mount calls H.flood. */
(function () {
  "use strict";
  var H = window.Housing;
  if (!H || !H.v4) return;
  var V = H.v4, INK = V.C.INK, MUTED = V.C.MUTED, RULE = V.C.RULE;
  var fill = V.fill, pills = V.pills, row = V.row;
  function tx(k) { return H.research ? H.research.tx(k) : k; }
  function cap(fig, src, note) { V.caption(fig, src, note); var f = fig.querySelector(".hs-fail"); if (f) f.textContent = tx("fail"); }
  // ------------------------------------------------------------------ flood exposure (descriptive; data-hs flood_map, flood_bins, flood_streets, flood_price)
  var FX = {
    en: {
      city: "City", layer: "Layer", from: "From", to: "To",
      ly_elev: "Ground elevation", ly_river: "River flood", ly_coast: "Coastal flood", y_base: "Past climate", y_2050: "2050", period: "Period", wCh: "Change by 2050",
      lgE: "Ground elevation, ward median (m above the EGM2008 geoid, close to mean sea level)", lgD: "Modelled flood depth, 1-in-100-year event, ward mean (m)", lgS: "metres", noFl: "no modelled flooding",
      hgt: "In 3D, flood columns show depth on one scale for both periods; elevation columns show how far the ground lies below 12 m.", hgtE: "Column height: metres below 12 m (taller = lower ground; 12 m and above stay flat)",
      wElev: "Ground elevation (median)", wElevV: "Ground elevation, ward median", lt1: "under 0.01 m", wDepth: "Flood depth (mean over 1 km cells)", wShare: "Share of 1 km cells flooded", wPrice: "Median asking price per m²", wN: "Listings, 2024 to 2026", fewP: "fewer than 5 listings",
      srcF: "Source: elevation from FABDEM V1-2 (Hawker et al. 2022; University of Bristol; CC BY-NC-SA 4.0; FABDEM is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved); flood depth from WRI Aqueduct Floods V2 (Ward et al. 2020; CC BY 4.0); ward boundaries after July 2025 (vietnamese-provinces-database, MIT); listing counts as section 1; author's calculations.",
      noteF: "Elevation: ward median of FABDEM, error of a few metres. Flood depth: Aqueduct 1-in-100-year flood without dikes, so exposure, not damage. Method: About the data.",
      binT: "Share of listings by ground elevation", bin: "Elevation", yr: "Year", sh: "Share", nL: "Listings", tot: "Listings in the year",
      bl: { "<1": "below 1 m", "1-2": "1–2 m", "2-5": "2–5 m", ">5": "above 5 m" },
      takeB: "{c}, {a} to {b}: {p5} of listings stand on ground below 5 m above the geoid, and {p2} below 2 m ({n} listings). The bins compare places; they do not mark flood levels.",
      srcB: "Source: listings on batdongsan.com.vn, mogi.vn and alonhadat.com.vn, 2019 to 2026, one row per listing after removing repeats; FABDEM V1-2 (CC BY-NC-SA 4.0); author's calculations.",
      noteB: "Elevation of each listing along its street ({s} of listings), else the ward median; bins with 1 to 4 listings are not drawn. Says where homes stand, nothing about prices. Method: About the data.",
      stT: "Listings on a flood-list street, by former district", dist: "Former district", shF: "Share on a flood street", nF: "Listings on a flood street",
      srcS: "Source: flood points of the HCMC traffic police (Tuổi Trẻ, 6 Oct 2026) and tidal-flooding streets of the HCMC Department of Construction (Tuổi Trẻ, 20 Nov 2025); OpenStreetMap streets; listings as above; author's calculations.",
      noteS: "Listings matched by street to the two flood-street lists ({l} of {k} list rows located), so the share is approximate. Districts with at least 100 listings. Method: About the data.",
      peT: "Median asking price per m² by elevation bin", peN: "Correlation only, not an estimate of the effect of flooding."
    },
    vi: {
      city: "Thành phố", layer: "Lớp", from: "Từ", to: "Đến",
      ly_elev: "Độ cao mặt đất", ly_river: "Ngập sông", ly_coast: "Ngập ven biển", y_base: "Khí hậu quá khứ", y_2050: "2050", period: "Mốc", wCh: "Thay đổi tới 2050",
      lgE: "Độ cao mặt đất, trung vị phường (m trên geoid EGM2008, gần mực nước biển trung bình)", lgD: "Độ sâu ngập mô phỏng, trận lũ 100 năm một lần, trung bình phường (m)", lgS: "mét", noFl: "không ngập theo mô phỏng",
      hgt: "Ở bản 3D, cột ngập thể hiện độ sâu, cùng một thang cho cả hai mốc; cột độ cao thể hiện mặt đất thấp hơn mốc 12 m bao nhiêu.", hgtE: "Chiều cao cột: số mét thấp hơn mốc 12 m (cột càng cao, đất càng trũng; từ 12 m trở lên để phẳng)",
      wElev: "Độ cao mặt đất (trung vị)", wElevV: "Độ cao mặt đất, trung vị phường", lt1: "dưới 0,01 m", wDepth: "Độ sâu ngập (trung bình các ô 1 km)", wShare: "Tỷ lệ ô 1 km bị ngập", wPrice: "Giá rao trung vị mỗi m²", wN: "Số tin, 2024 đến 2026", fewP: "dưới 5 tin",
      srcF: "Nguồn: độ cao từ FABDEM V1-2 (Hawker và cộng sự 2022; Đại học Bristol; CC BY-NC-SA 4.0; FABDEM được xây dựng từ Copernicus WorldDEM-30 © DLR e.V. 2010-2014 và © Airbus Defence and Space GmbH 2014-2018, cung cấp theo chương trình COPERNICUS của Liên minh châu Âu và ESA; bảo lưu mọi quyền); độ sâu ngập từ WRI Aqueduct Floods V2 (Ward và cộng sự 2020; CC BY 4.0); ranh giới phường sau tháng 7/2025 (vietnamese-provinces-database, giấy phép MIT); số tin rao như mục 1; tác giả tính toán.",
      noteF: "Độ cao: trung vị FABDEM của phường, sai số vài mét. Độ sâu ngập: Aqueduct, lũ 100 năm một lần, không tính đê, nên là mức phơi nhiễm, không phải thiệt hại. Phương pháp: mục Về dữ liệu.",
      binT: "Tỷ trọng tin theo độ cao mặt đất", bin: "Độ cao", yr: "Năm", sh: "Tỷ trọng", nL: "Số tin", tot: "Số tin trong năm",
      bl: { "<1": "dưới 1 m", "1-2": "1–2 m", "2-5": "2–5 m", ">5": "trên 5 m" },
      takeB: "{c}, {a} đến {b}: {p5} số tin nằm trên nền đất thấp hơn 5 m so với geoid, và {p2} thấp hơn 2 m ({n} tin). Các nhóm dùng để so sánh các nơi; chúng không đánh dấu mức ngập.",
      srcB: "Nguồn: tin rao trên batdongsan.com.vn, mogi.vn và alonhadat.com.vn, 2019 đến 2026, mỗi tin một dòng sau khi bỏ tin lặp; FABDEM V1-2 (CC BY-NC-SA 4.0); tác giả tính toán.",
      noteB: "Độ cao của mỗi tin dọc con đường của tin ({s} số tin), nếu không thì trung vị phường; không vẽ nhóm có 1 đến 4 tin. Chỉ cho biết nơi nhà được rao, không nói gì về giá. Phương pháp: mục Về dữ liệu.",
      stT: "Tin trên đường trong danh sách ngập, theo quận cũ", dist: "Quận cũ", shF: "Tỷ trọng trên đường ngập", nF: "Số tin trên đường ngập",
      srcS: "Nguồn: các điểm ngập của CSGT TP.HCM (Tuổi Trẻ, 6/10/2026) và các tuyến ngập do triều của Sở Xây dựng TP.HCM (Tuổi Trẻ, 20/11/2025); đường từ OpenStreetMap; tin rao như trên; tác giả tính toán.",
      noteS: "Tin được ghép theo tên đường với hai danh sách đường ngập ({l} trong {k} dòng xác định được vị trí), nên tỷ trọng là gần đúng. Các quận có từ 100 tin. Phương pháp: mục Về dữ liệu.",
      peT: "Giá rao trung vị mỗi m² theo nhóm độ cao", peN: "Chỉ là tương quan, không phải ước lượng tác động của ngập."
    }
  };
  function fx(k) { var s = FX[H.lang()][k]; return s != null ? s : (FX.en[k] != null ? FX.en[k] : k); }
  var BLUE = ["#eaf1f4", "#c9dde6", "#9fc2d3", "#74a3bd", "#4a83a5", "#2a6389", "#14456a"], BINS = ["<1", "1-2", "2-5", ">5"];
  var BINC = { "<1": "#14456a", "1-2": "#4a83a5", "2-5": "#9fc2d3", ">5": "#dfe8eb" };
  function floodMap(fig, F, WH, WC) {
    var bar = H.el("div", "hs-bar"), gC = H.el("div", "se-seg"), gL = H.el("div", "se-seg"), gY = H.el("div", "se-seg"), plot = fig.querySelector(".hs-plot");
    bar.appendChild(gC); bar.appendChild(gL); bar.appendChild(gY); fig.insertBefore(bar, plot);
    // l: elev | river | coast; y: base | 2050 (flood layers only). A change of y glides the columns between the two depths.
    var W = { hn: WH, hcm: WC }, st = { c: "hcm", l: "elev", y: "base" }, legend = H.el("div", "hs-mlegend");
    function bbox(g) { var b = [180, 90, -180, -90]; g.features.forEach(function (f) { var c = f.properties.c; if (c) { b[0] = Math.min(b[0], c[0]); b[1] = Math.min(b[1], c[1]); b[2] = Math.max(b[2], c[0]); b[3] = Math.max(b[3], c[1]); } }); return [[b[0] - 0.03, b[1] - 0.03], [b[2] + 0.03, b[3] + 0.03]]; }
    var M3 = H.map3d(fig, bar, { bounds: bbox(W[st.c]), bearing: -15, pitch: 50 });
    plot.appendChild(legend);
    var LAY = { hn: ["elev", "river"], hcm: ["elev", "river", "coast"] }, IX = { elev: 0, coast_base: 1, coast_2050: 2, river_base: 3, river_2050: 4 };
    var EB = [2, 3, 5, 8, 12, 20], DB = [0.05, 0.1, 0.25, 0.5, 1, 2], E0 = 12;   // elevation columns: metres below 12 m
    function key(y) { return st.l === "elev" ? "elev" : st.l + "_" + (y || st.y); }
    function rec(code) { return F.wards[st.c][code] || null; }
    function val(code, y) { var r = rec(code); return r ? r[IX[key(y)]] : null; }
    function cls(v, sh) {   // a ward with flooded cells but a mean depth under 0.005 m takes the lightest class, not "no modelled flooding"
      if (v == null) return -1;
      if (st.l === "elev") return BLUE.length - 1 - d3.bisectRight(EB, v);
      return v < 0.005 ? (sh > 0 ? 0 : -2) : d3.bisectRight(DB, v);
    }
    function shr(code, y) { var r = rec(code); return r ? r[IX[key(y)] + 4] : null; }
    function lab() { return st.l === "elev" ? fx("ly_elev") : fx("ly_" + st.l) + ", " + fx("y_" + st.y); }
    function paint() {
      pills(gC, ["hn", "hcm"], st.c, H.city, function (v) { var ch = v !== st.c; st.c = v; if (LAY[v].indexOf(st.l) < 0) st.l = "elev"; paint(); if (ch) draw(true); });
      pills(gL, LAY[st.c], st.l, function (v) { return fx("ly_" + v); }, function (v) { st.l = v; paint(); draw(false); });
      gY.hidden = st.l === "elev";
      pills(gY, ["base", "2050"], st.y, function (v) { return fx("y_" + v); }, function (v) { if (v === st.y) return; st.y = v; paint(); glide(); });
      gC.setAttribute("aria-label", fx("city")); gL.setAttribute("aria-label", fx("layer")); gY.setAttribute("aria-label", fx("period"));
      cap(fig, fx("srcF"), fx("noteF") + " " + fx("hgt"));
      legend.textContent = ""; var el = st.l === "elev", br = el ? EB : DB;
      legend.appendChild(H.el("div", "hs-lg-t", el ? fx("lgE") : fx("lgD")));
      var rw = H.el("div", "hs-lg-ramp"); (el ? BLUE.slice().reverse() : BLUE).forEach(function (c) { var s = H.el("span", "hs-lg-sw"); s.style.background = c; rw.appendChild(s); }); legend.appendChild(rw);
      var tk = H.el("div", "hs-lg-ticks"); br.forEach(function (t, i) { var s = H.el("span", null, H.nf(t, t < 1 ? 2 : 0)); s.style.left = ((i + 1) / BLUE.length * 100) + "%"; tk.appendChild(s); }); legend.appendChild(tk);
      if (el) legend.appendChild(H.el("div", "hs-lg-few", fx("hgtE")));
      if (!el) { var fw = H.el("div", "hs-lg-few"), sw = H.el("span", "hs-lg-sw"); sw.style.cssText = "display:inline-block;width:0.9rem;height:0.65rem;background:#efeee9;border:1px solid #d6d3c9;margin-right:0.35rem"; fw.appendChild(sw); fw.appendChild(H.el("span", null, fx("noFl"))); legend.appendChild(fw); }
    }
    var map = null, cx = null, ek = 0, timer = 0, col = null;
    function colBy(p) { var c = ["match", ["get", p], -2, "#efeee9", -1, "#e2e0d8"]; BLUE.forEach(function (b, i) { c.push(i, b); }); c.push("#e2e0d8"); return c; }
    function hE(e) { return ["+", ["get", "hb"], ["*", ["-", ["get", "h5"], ["get", "hb"]], e]]; }
    function colours() { var c = colBy(st.l === "elev" ? "k" : st.y === "base" ? "kb" : "k5"); map.setPaintProperty("fw-fill", "fill-color", c); map.setPaintProperty("fw-3d", "fill-extrusion-color", c); }
    function vis() {
      if (!map) return;
      var cols = M3.st.v === "3d";   // elevation columns stand for low ground (metres below 12 m), so the tall ones are the low wards
      map.setLayoutProperty("fw-3d", "visibility", cols ? "visible" : "none");
      map.setPaintProperty("fw-fill", "fill-opacity", cols ? 0.55 : 0.88);
    }
    function draw(fit) {
      if (!map) return;
      if (cx) cx.set(st.c, W[st.c]);
      var g = W[st.c], el = st.l === "elev", mx = 1e-9;   // one height scale for the baseline and 2050, so the glide compares like with like
      if (!el) g.features.forEach(function (f) { mx = Math.max(mx, val(f.properties.code, "base") || 0, val(f.properties.code, "2050") || 0); });
      var FW = g.features.map(function (f, i) {
        var p = f.properties, pr = { code: p.code, name: p.name, k: -1, kb: -1, k5: -1, hb: 0, h5: 0 };
        if (el) { var v0 = val(p.code); pr.k = cls(v0); pr.hb = pr.h5 = v0 == null ? 0 : Math.max(0, E0 - v0) / E0 * 2500; }   // lower ground, taller column
        else {
          var b = val(p.code, "base"), t = val(p.code, "2050");
          pr.kb = cls(b, shr(p.code, "base")); pr.k5 = cls(t, shr(p.code, "2050")); pr.hb = b > 0 ? b / mx * 2500 : 0; pr.h5 = t > 0 ? t / mx * 2500 : 0;
        }
        return { type: "Feature", id: i, geometry: f.geometry, properties: pr };
      });
      map.getSource("fw").setData({ type: "FeatureCollection", features: FW });
      map.getSource("fwT").setData({ type: "FeatureCollection", features: FW.map(function (f, i) {   // towers: each ward's main part shrunk to 80%, so the borders show between them
        var c = g.features[i].properties.c; return { type: "Feature", id: i, geometry: H.m4 ? H.m4.tower(f.geometry, 0.8, c) : f.geometry, properties: f.properties };
      }) });
      ++timer; ek = st.y === "2050" ? 1 : 0; map.setPaintProperty("fw-3d", "fill-extrusion-height", hE(ek)); colours(); vis();
      if (fit) map.fitBounds(bbox(g), { padding: 20, duration: H.reduced() ? 0 : 600, pitch: M3.st.v === "3d" ? 50 : 0, bearing: M3.st.v === "3d" ? M3.st.th : 0 });
    }
    function glide() {
      if (!map) return;
      var to = st.y === "2050" ? 1 : 0, from = ek, id = ++timer, t0 = 0;
      colours();
      if (H.reduced() || M3.st.v !== "3d") { ek = to; map.setPaintProperty("fw-3d", "fill-extrusion-height", hE(ek)); return; }
      (function step(ts) {
        if (id !== timer) return;
        t0 = t0 || ts; var k = Math.min(1, (ts - t0) / 900), e = 1 - Math.pow(1 - k, 3);
        ek = from + (to - from) * e; map.setPaintProperty("fw-3d", "fill-extrusion-height", hE(ek));
        if (k < 1) requestAnimationFrame(step);
      })(0);
    }
    paint(); H.onLang(paint);
    M3.ready.then(function (m) {
      map = m;
      map.addSource("fw", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addSource("fwT", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      col = colBy("k");
      var before = H.mapBase.firstSymbol(map);
      map.addLayer({ id: "fw-fill", type: "fill", source: "fw", paint: { "fill-color": col, "fill-opacity": 0.88 } }, before);
      map.addLayer({ id: "fw-line", type: "line", source: "fw", paint: { "line-color": "#ffffff", "line-width": ["interpolate", ["linear"], ["zoom"], 9, 0.8, 14, 2], "line-opacity": 0.9 } }, before);
      map.addLayer({ id: "fw-3d", type: "fill-extrusion", source: "fwT", paint: { "fill-extrusion-color": col, "fill-extrusion-height": hE(0), "fill-extrusion-opacity": 0.9, "fill-extrusion-vertical-gradient": true } }, before);
      cx = H.m4 ? H.m4.ctx(map, { under: "fw-3d" }) : null;
      map.setLight({ anchor: "viewport", position: [1.4, 200, 35], color: "#ffffff", intensity: 0.38 });
      M3.onView = function () { vis(); };
      draw(false);
      function at(pt) {
        var fs = map.queryRenderedFeatures(pt, { layers: ["fw-3d", "fw-fill"] });
        if (!fs.length) return null;
        var code = fs[0].properties.code, w = W[st.c].features.filter(function (f) { return f.properties.code === code; })[0];
        if (!w) return null;
        var p = w.properties, r = rec(code) || [], rows = [];
        rows.push([st.l === "elev" ? fx("wElevV") : fx("wElev"), r[0] == null ? "–" : H.nf(r[0], 1) + " m"]);
        if (st.l !== "elev") {
          var i = IX[key()], b = r[IX[key("base")]], t = r[IX[key("2050")]];
          rows.push([fx("wDepth"), r[i] == null ? "–" : (r[i] < 0.005 ? (r[i + 4] > 0 ? fx("lt1") : fx("noFl")) : H.nf(r[i], 2) + " m")]);
          if (r[i + 4] != null) rows.push([fx("wShare"), H.pct(r[i + 4])]);
          if (b != null && t != null && (b >= 0.005 || t >= 0.005)) { var d = t - b; rows.push([fx("wCh"), (Math.abs(d) < 0.005 ? "±" + H.nf(0, 2) : (d > 0 ? "+" : "−") + H.nf(Math.abs(d), 2)) + " m"]); }
        }
        rows.push([fx("wN"), p.n > 0 && p.n < 5 ? fx("fewP") : H.nf(p.n || 0)]);
        if (p.n >= 5 && p.ppm2_med != null) rows.push([fx("wPrice"), H.ppm2(p.ppm2_med)]);
        return H.card({ h: [H.pn(p.name), H.pn(p.d_old || ""), st.l === "elev" ? "" : lab()].filter(Boolean).join(" · "), rows: rows });
      }
      map.on("mousemove", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); map.getCanvas().style.cursor = n ? "pointer" : ""; });
      map.on("mouseout", function () { H.tip.hide(); });
      map.on("click", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); });
    }).catch(function (e) { H.fail(fig, e); });
    return function () {};
  }
  function yrSel(bar, years, st, cb) {
    var box = H.el("div", "hs-yrs"), mk = function (k) {
      var lab = H.el("label", "hs-yr"), sp = H.el("span"), sel = document.createElement("select");
      years.forEach(function (y) { var o = document.createElement("option"); o.value = y; o.textContent = y; sel.appendChild(o); });
      sel.value = st[k]; sel.addEventListener("change", function () {
        st[k] = +sel.value; if (st.a > st.b) { if (k === "a") st.b = st.a; else st.a = st.b; } cb();
      });
      lab.appendChild(sp); lab.appendChild(sel); box.appendChild(lab); return { sp: sp, sel: sel };
    };
    var A = mk("a"), B = mk("b"); bar.appendChild(box);
    return function () { A.sp.textContent = fx("from"); B.sp.textContent = fx("to"); A.sel.value = st.a; B.sel.value = st.b; };
  }
  function floodBins(fig, F) {
    var bar = H.el("div", "hs-bar"), gC = H.el("div", "se-seg"), plot = fig.querySelector(".hs-plot");
    bar.appendChild(gC); fig.insertBefore(bar, plot);
    var Y = F.facts.years, st = { c: "hcm", a: Y[0], b: Y[Y.length - 1] }, nb = V.numsBox(plot), hit = null;
    var sync = yrSel(bar, Y, st, function () { render(); });
    function render() {
      pills(gC, ["hn", "hcm"], st.c, H.city, function (v) { st.c = v; render(); });
      gC.setAttribute("aria-label", fx("city")); sync();
      cap(fig, fx("srcB"), fill(fx("noteB"), { s: H.pct(F.facts.street_src) }));
      var B = F.bins[st.c], ys = Y.filter(function (y) { return y >= st.a && y <= st.b && B[String(y)]; });
      var w = plot.clientWidth || 600, nar = w < 600, m = { l: nar ? 40 : 48, r: 10, t: 40, b: 30 }, h = nar ? 260 : 300;
      var x = d3.scaleBand().domain(ys).range([m.l, w - m.r]).padding(0.25), y = d3.scaleLinear().domain([0, 1]).range([h - m.b, m.t]);
      var svg = V.svgEl(plot, w, h);
      svg.append("g").selectAll("line").data(y.ticks(4)).join("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y).attr("y2", y).attr("stroke", RULE);
      svg.append("g").selectAll("text").data(y.ticks(4)).join("text").attr("x", m.l - 6).attr("y", function (v) { return y(v) + 4; }).attr("text-anchor", "end").attr("fill", MUTED).text(function (v) { return H.pct(v); });
      svg.append("g").selectAll("text").data(ys).join("text").attr("x", function (v) { return x(v) + x.bandwidth() / 2; }).attr("y", h - m.b + 16).attr("text-anchor", "middle").attr("fill", MUTED).text(function (v) { return nar && ys.length > 6 ? "’" + String(v).slice(2) : v; });
      svg.append("text").attr("x", 0).attr("y", 12).attr("fill", MUTED).text(fx("binT"));
      var segs = [];
      ys.forEach(function (yr) {
        var c = B[String(yr)], acc = 0;
        BINS.forEach(function (b) {
          var v = c.b[b]; if (!v) return;
          svg.append("rect").attr("x", x(yr)).attr("width", x.bandwidth()).attr("y", y(acc + v[1])).attr("height", Math.max(0, y(acc) - y(acc + v[1]))).attr("fill", BINC[b]).attr("stroke", "#fff").attr("stroke-width", 0.5);
          segs.push({ yr: yr, b: b, y0: acc, y1: acc + v[1], v: v, tot: c.n }); acc += v[1];
        });
      });
      BINS.forEach(function (b, i) {
        var lx = m.l + i * (nar ? 78 : 96);
        svg.append("rect").attr("x", lx).attr("y", m.t - 22).attr("width", 10).attr("height", 10).attr("fill", BINC[b]).attr("stroke", "#c9c6bc").attr("stroke-width", 0.5);
        svg.append("text").attr("x", lx + 14).attr("y", m.t - 13).attr("fill", INK).text(fx("bl")[b]);
      });
      hit = { x: x, y: y, segs: segs };
      var n = 0, n2 = 0, n5 = 0;
      ys.forEach(function (yr) { var c = B[String(yr)]; n += c.n;
        ["<1", "1-2"].forEach(function (b) { if (c.b[b]) { n2 += c.b[b][0]; n5 += c.b[b][0]; } }); if (c.b["2-5"]) n5 += c.b["2-5"][0]; });
      V.take(fig, n ? fill(fx("takeB"), { c: H.city(st.c), a: st.a, b: st.b, p2: H.pct(n2 / n, n2 / n < 0.01 ? 1 : 0), p5: H.pct(n5 / n, n5 / n < 0.01 ? 1 : 0), n: H.nf(n) }) : "");
      nb.sum.textContent = tx("nums"); nb.tbl.textContent = "";
      row(nb.tbl, [fx("yr"), fx("bin"), fx("nL"), fx("sh")], true);
      ys.forEach(function (yr) { BINS.forEach(function (b) { var v = B[String(yr)].b[b]; row(nb.tbl, [String(yr), fx("bl")[b], v ? H.nf(v[0]) : fx("fewP"), v ? H.pct(v[1], 1) : "–"]); }); });
    }
    H.hover(plot, function (px, py) {
      if (!hit) return null;
      var s = hit.segs.filter(function (q) { return px >= hit.x(q.yr) && px <= hit.x(q.yr) + hit.x.bandwidth() && py <= hit.y(q.y0) && py >= hit.y(q.y1); })[0];
      if (!s) return null;
      return { node: H.card({ h: H.city(st.c) + " · " + s.yr, sw: BINC[s.b], rows: [[fx("bin"), fx("bl")[s.b]], [fx("sh"), H.pct(s.v[1], 1)], [fx("nL"), H.nf(s.v[0])], [fx("tot"), H.nf(s.tot)]] }) };
    });
    H.onLang(render); var lw = 0; if (window.ResizeObserver) new ResizeObserver(function () { var cw = plot.clientWidth; if (Math.abs(cw - lw) > 40) { lw = cw; render(); } }).observe(plot);
    return render;
  }
  function floodStreets(fig, F) {
    var plot = fig.querySelector(".hs-plot"), nb = V.numsBox(plot), hit = null;
    function render() {
      cap(fig, fx("srcS"), fill(fx("noteS"), { l: F.facts.list_located, k: F.facts.list_streets }));
      var R = F.streets, vi = H.lang() === "vi", w = plot.clientWidth || 600, nar = w < 600, rh = 20;
      var m = { l: nar ? 92 : 120, r: 46, t: 26, b: 22 }, h = m.t + m.b + R.length * rh;
      var x = d3.scaleLinear().domain([0, Math.max(0.1, d3.max(R, function (r) { return r[5] || 0; }))]).nice().range([m.l, w - m.r]);
      var svg = V.svgEl(plot, w, h);
      svg.append("g").selectAll("line").data(x.ticks(nar ? 3 : 5)).join("line").attr("x1", x).attr("x2", x).attr("y1", m.t - 4).attr("y2", h - m.b).attr("stroke", RULE);
      svg.append("g").selectAll("text").data(x.ticks(nar ? 3 : 5)).join("text").attr("x", x).attr("y", h - 6).attr("text-anchor", "middle").attr("fill", MUTED).text(function (v) { return H.pct(v); });
      svg.append("text").attr("x", 0).attr("y", 12).attr("fill", MUTED).text(fx("stT"));
      R.forEach(function (r, i) {
        var yy = m.t + i * rh;
        svg.append("text").attr("x", m.l - 6).attr("y", yy + rh / 2 + 4).attr("text-anchor", "end").attr("fill", INK).text(vi ? r[2] : r[1]);
        if (r[5] != null) {
          svg.append("rect").attr("x", m.l).attr("y", yy + 3).attr("width", Math.max(0, x(r[5]) - m.l)).attr("height", rh - 6).attr("fill", "#4a83a5");
          svg.append("text").attr("x", x(r[5]) + 4).attr("y", yy + rh / 2 + 4).attr("fill", MUTED).text(H.pct(r[5], r[5] < 0.01 && r[5] > 0 ? 1 : 0));
        } else svg.append("text").attr("x", m.l + 4).attr("y", yy + rh / 2 + 4).attr("fill", MUTED).text(fx("fewP"));
      });
      hit = { m: m, rh: rh, R: R };
      nb.sum.textContent = tx("nums"); nb.tbl.textContent = "";
      row(nb.tbl, [fx("dist"), fx("nL"), fx("nF"), fx("shF")], true);
      R.forEach(function (r) { row(nb.tbl, [vi ? r[2] : r[1], H.nf(r[3]), r[4] == null ? fx("fewP") : H.nf(r[4]), r[5] == null ? "–" : H.pct(r[5], 1)]); });
    }
    H.hover(plot, function (px, py) {
      if (!hit) return null;
      var i = Math.floor((py - hit.m.t) / hit.rh), r = hit.R[i];
      if (!r) return null;
      return { node: H.card({ h: H.lang() === "vi" ? r[2] : r[1], sw: "#4a83a5", rows: [[fx("shF"), r[5] == null ? "–" : H.pct(r[5], 1)], [fx("nF"), r[4] == null ? fx("fewP") : H.nf(r[4])], [fx("nL"), H.nf(r[3])]] }) };
    });
    H.onLang(render); var lw = 0; if (window.ResizeObserver) new ResizeObserver(function () { var cw = plot.clientWidth; if (Math.abs(cw - lw) > 40) { lw = cw; render(); } }).observe(plot);
    return render;
  }
  function floodPrice(fig, F) {
    // built for the research paper; drawn only when the config flag show_price_exposure is true (it is false: no price data are exported)
    if (!F.show_price_exposure || !F.price) { fig.hidden = true; return function () {}; }
    fig.hidden = false;
    var plot = fig.querySelector(".hs-plot");
    function render() {
      cap(fig, fx("srcB"), fx("peN"));
      var w = plot.clientWidth || 600, h = 240, m = { l: 56, r: 10, t: 24, b: 30 }, rows = [];
      ["hn", "hcm"].forEach(function (c) { (F.price[c] || []).forEach(function (r) { rows.push([c, r[0], r[1], r[2]]); }); });
      var x = d3.scaleBand().domain(rows.map(function (r) { return r[0] + r[1]; })).range([m.l, w - m.r]).padding(0.2);
      var y = d3.scaleLinear().domain([0, d3.max(rows, function (r) { return r[2]; }) || 1]).nice().range([h - m.b, m.t]);
      var svg = V.svgEl(plot, w, h);
      svg.append("text").attr("x", 0).attr("y", 12).attr("fill", MUTED).text(fx("peT"));
      rows.forEach(function (r) { svg.append("rect").attr("x", x(r[0] + r[1])).attr("width", x.bandwidth()).attr("y", y(r[2])).attr("height", y(0) - y(r[2])).attr("fill", H.CITYC[r[0]]); });
    }
    H.onLang(render);
    return render;
  }
  H.flood = { map: floodMap, bins: floodBins, streets: floodStreets, price: floodPrice };
})();
