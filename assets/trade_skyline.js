/* Trade atlas, opening figure: the world-share skyline of one product (after carbon_skyline.js). Each exporting
   country rises as a column on its own shape, shrunk around its centre (small countries get a minimum footprint):
   height = share of world exports of the product, colour = SPP percentile, RCA, or the product's end-use group.
   MapLibre GL 4.7.1 on a plain paper style (no base tiles), land from data/carbon/geo.json. 3D by default, a Turn
   slider next to 2D / 3D, + and − only (no compass), tilt fixed, no automatic turning, no scroll zoom; on touch one
   finger pans, two fingers zoom and turn. Heights glide between years (feature states, none under reduced motion).
   Teaser (research.html, data-teaser): 3D, latest year, default product, key, labels, Turn slider; no other control,
   no pan or zoom, no hash; a click opens trade.html. Text in TA.add (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    sk_ch: "HS chapter", sk_title: "In {y}, {lead} sold {s} of world exports of {p}; {n} countries had at least 1%",
    sk_title1: "In {y}, no country reached 1% of world exports of {p}",
    sk_sum: "{p} (HS {k}) · world exports {X} · concentration (HHI) {h} · {n} countries with 1% or more · leader {lead} ({s})",
    sk_t1: "On the US Section 301 lists (from list {l}, up to {tau}% at end 2019).", sk_t0: "Not on the US Section 301 lists of 2018–2019.", sk_tn: "Section 301: no US tariff line matches this product code (no data).",
    sk_list: "Largest shares in {y}", sk_turn: "Turn", sk_h: "Column height = share of world exports",
    sk_col: "Colour by:", sk_m_spp: "SPP", sk_m_rca: "RCA",
    sk_find: "Find a product: HS code or name", sk_hint: "The globe turns by itself and stops while you point at it; drag to turn it, + and − to zoom, click a country to fly to it. On a phone, one finger turns the globe and two fingers zoom.",
    sk_nogl: "This view needs WebGL, which this browser does not offer. The ranking list beside it shows the same shares.",
    sk_nopoly: "not on the map", sk_vn: "Chosen countries: outlined in their colour", sk_vn1: "Vietnam: outlined",
    sk_ititle: "In {y}, {lead} bought {s} of world imports of {p}; {n} countries bought at least 1%",
    sk_ititle1: "In {y}, no country bought 1% of world imports of {p}",
    sk_isum: "{p} (HS {k}) · world imports {X} · buyer concentration (HHI) {h} · {n} countries with 1% or more · largest buyer {lead} ({s})",
    sk_ilist: "Largest shares of world imports in {y}", sk_ih: "Column height = share of world imports",
    sk_m_dep: "Largest supplier's share", sk_m_irca: "Import RCA",
    sk_v2: "2D · Whole world", sk_v3: "3D · Globe", sk_b: "Ring area = share of world exports", sk_ib: "Ring area = share of world imports",
    sk_hint2: "Drag to move within the map; + and − zoom; click a country to zoom to it. Switch to 3D for the globe.",
    sk_spin: "Turning", sk_spin0: "Turn the globe", sk_spd: "Speed", sk_sec: "Seconds per year", sk_s: "{v} s"
  }, {
    sk_ch: "Chương HS", sk_title: "Năm {y}, {lead} chiếm {s} xuất khẩu {p} của thế giới; {n} nước có từ 1% trở lên",
    sk_title1: "Năm {y}, không nước nào đạt 1% xuất khẩu {p} của thế giới",
    sk_sum: "{p} (HS {k}) · xuất khẩu thế giới {X} · mức tập trung (HHI) {h} · {n} nước có từ 1% trở lên · dẫn đầu {lead} ({s})",
    sk_t1: "Thuộc danh sách thuế Section 301 của Mỹ (từ danh sách {l}, tối đa {tau}% cuối 2019).", sk_t0: "Không thuộc danh sách thuế Section 301 của Mỹ 2018–2019.", sk_tn: "Section 301: không có dòng thuế nào của Mỹ khớp với mã sản phẩm này (không có dữ liệu).",
    sk_list: "Thị phần lớn nhất năm {y}", sk_turn: "Xoay", sk_h: "Chiều cao cột = thị phần xuất khẩu thế giới",
    sk_col: "Màu theo:", sk_m_spp: "SPP", sk_m_rca: "RCA",
    sk_find: "Tìm sản phẩm: mã HS hoặc tên", sk_hint: "Quả địa cầu tự quay và dừng khi bạn rê chuột lên; kéo để xoay, + và − để phóng to, thu nhỏ, bấm vào một nước để bay tới nước đó. Trên điện thoại, một ngón tay để xoay, hai ngón tay để phóng to.",
    sk_nogl: "Hình này cần WebGL, trình duyệt này không hỗ trợ. Danh sách xếp hạng bên cạnh cho thấy cùng các thị phần.",
    sk_nopoly: "không có trên bản đồ", sk_vn: "Các nước được chọn: viền theo màu của nước", sk_vn1: "Việt Nam: có viền",
    sk_ititle: "Năm {y}, {lead} mua {s} nhập khẩu {p} của thế giới; {n} nước mua từ 1% trở lên",
    sk_ititle1: "Năm {y}, không nước nào mua tới 1% nhập khẩu {p} của thế giới",
    sk_isum: "{p} (HS {k}) · nhập khẩu thế giới {X} · mức tập trung người mua (HHI) {h} · {n} nước có từ 1% trở lên · nước mua lớn nhất {lead} ({s})",
    sk_ilist: "Thị phần nhập khẩu thế giới lớn nhất năm {y}", sk_ih: "Chiều cao cột = thị phần nhập khẩu thế giới",
    sk_m_dep: "Tỷ trọng nhà cung cấp lớn nhất", sk_m_irca: "RCA nhập khẩu",
    sk_v2: "2D · Toàn cảnh", sk_v3: "3D · Quả cầu", sk_b: "Diện tích vòng tròn = thị phần xuất khẩu thế giới", sk_ib: "Diện tích vòng tròn = thị phần nhập khẩu thế giới",
    sk_hint2: "Kéo để di chuyển trong bản đồ; + và − để phóng to, thu nhỏ; bấm vào một nước để phóng tới nước đó. Chuyển sang 3D để xem quả địa cầu.",
    sk_spin: "Đang quay", sk_spin0: "Quay quả cầu", sk_spd: "Tốc độ", sk_sec: "Số giây mỗi năm", sk_s: "{v} giây"
  });
  var ML = "5.24.1", CDN = ["https://cdn.jsdelivr.net/npm/maplibre-gl@" + ML + "/dist/", "https://unpkg.com/maplibre-gl@" + ML + "/dist/"], mlP = null;
  function tag(t, a) {
    return new Promise(function (ok, bad) {
      var e = document.createElement(t); Object.keys(a).forEach(function (k) { e[k] = a[k]; });
      e.onload = ok; e.onerror = function () { e.remove(); bad(new Error(a.src || a.href)); }; document.head.appendChild(e);
    });
  }
  // MapLibre 5 (globe) is read into its own variable, never window.maplibregl: the research page also runs the
  // carbon and housing maps on MapLibre 4.7.1, which keep the global. The bundle's UMD wrapper takes the AMD path.
  function loadML() {
    if (T.ml5) return Promise.resolve(T.ml5);
    if (mlP) return mlP;
    function from(i) {
      if (i >= CDN.length) return Promise.reject(new Error("maplibre-gl"));
      if (!document.querySelector('link[href^="' + CDN[i] + 'maplibre-gl.css"]')) tag("link", { rel: "stylesheet", href: CDN[i] + "maplibre-gl.css" }).catch(function () {});
      return fetch(CDN[i] + "maplibre-gl.js").then(function (r) { if (!r.ok) throw new Error("maplibre " + r.status); return r.text(); }).then(function (code) {
        var fac = null, def = function (a, b) { fac = typeof a === "function" ? a : b; };
        def.amd = {};
        (new Function("define", "exports", "module", code)).call({}, def, undefined, undefined);
        if (!fac) throw new Error("maplibre factory");
        return (T.ml5 = fac());
      }).catch(function () { return from(i + 1); });
    }
    mlP = from(0); mlP.catch(function () { mlP = null; }); return mlP;
  }
  function glOK() { try { var c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch (e) { return false; } }
  var HM = 2.6e6, SHR = 0.58, RMIN = 1.3;          // metres of column for a share of 1; shrink factor; minimum footprint radius (degrees)
  function geo() { return fetch("data/carbon/geo.json").then(function (r) { if (!r.ok) throw new Error("geo.json " + r.status); return r.json(); }); }

  T.mount("sky", [], function (fig) {
    var S = fig._sky;
    if (S) { S.relabel(); if (S.map) { S.map.resize(); if (S.fit) S.fit(); } return; }
    var plot = T.plot(fig), TZ = fig.getAttribute("data-teaser");
    // 3D "Globe" (the default: columns, turning) or 2D "Whole world" (a bounded flat map coloured as the carbon atlas's
    // 2D, rings for the share): Thinh, 2026-12-10. The teaser stays on the globe.
    S = fig._sky = { v: TZ ? "3d" : (T.hs.get("sv") === "2d" ? "2d" : "3d"), mode: TZ ? "spp" : (T.hs.get("sm") === "rca" ? "rca" : "spp"),
      imode: !TZ && T.hs.get("im") === "rca" ? "rca" : "dep" };
    function IM() { return !TZ && S.side === "imp"; }   // the loaded product file is the importer file
    var nar = T.narrow(plot.clientWidth), Y = T.Y;
    // ---------------------------------------------------------------- layout
    var keyBox = T.el("div", "cp-key-col"), wrap = T.el("div", "cp-sky-wrap"), box = T.el("div", "cp-sky-map"), side = T.el("div", "cp-sky-side");
    plot.appendChild(keyBox); wrap.appendChild(box); wrap.appendChild(side); plot.appendChild(wrap);
    var sum = T.el("p", "ta-sum"), s301 = T.el("p", "ta-sum ta-s301"); plot.appendChild(sum); plot.appendChild(s301);
    var bar = T.el("p", "cp-sky-bar se-text"), hint = T.el("span", "cp-sky-hint"), angle = T.el("label", "hs-angle cp-sky-turn"), rng = document.createElement("input");
    angle.appendChild(T.el("span")); rng.type = "range"; rng.min = -180; rng.max = 180; rng.step = 5; angle.appendChild(rng);
    rng.addEventListener("input", function () { if (S.map && S.v === "3d") S.map.setBearing(+rng.value); });
    bar.appendChild(hint); plot.appendChild(bar);
    // the globe turns by itself (Thinh, 2026-12-10): a button stops or restarts it, a slider sets the speed; it pauses
    // while the pointer is on the globe or a finger drags it; none under reduced motion unless the reader starts it.
    // A second slider sets how long a year stays on screen when Play runs (the page year, bar at the top).
    S.spin = { on: !T.reduced() && T.hs.get("spin") !== "0", v: 1, hold: false };
    var prow = T.el("div", "ta-skyplay se-text"), sbtn = T.el("button", "se-btn ta-spinb"), spd = T.el("label", "ta-rng"), spdI = document.createElement("input");
    var sec = T.el("label", "ta-rng"), secI = document.createElement("input"), secO = T.el("output", "ta-rng-o");
    sbtn.type = "button"; spdI.type = "range"; spdI.min = 0.25; spdI.max = 4; spdI.step = 0.25; spdI.value = 1;
    secI.type = "range"; secI.min = 1; secI.max = 15; secI.step = 1;
    spd.appendChild(T.el("span")); spd.appendChild(spdI); sec.appendChild(T.el("span")); sec.appendChild(secI); sec.appendChild(secO);
    prow.appendChild(sbtn); prow.appendChild(spd); if (!TZ) prow.appendChild(sec);
    if (TZ) prow.hidden = true;
    sbtn.addEventListener("click", function () { S.spin.on = !S.spin.on; T.hs.set("spin", S.spin.on ? null : "0"); spinLabel(); spinGo(); });
    spdI.addEventListener("input", function () { S.spin.v = +spdI.value; if (!S.spin.on) { S.spin.on = true; spinLabel(); spinGo(); } });
    secI.addEventListener("input", function () { var v = +secI.value; secO.textContent = T.t("sk_s", { v: T.nf(v, v % 1 ? 1 : 0) }); if (T.gtb) T.gtb.setStep(v * 1000); T.hs.set("sp", v === 2 ? null : String(v)); });
    function spinLabel() {
      sbtn.hidden = spd.hidden = S.v !== "3d";   // turning is for the globe only
      sbtn.textContent = (S.spin.on ? "❚❚ " : "⟳ ") + T.t(S.spin.on ? "sk_spin" : "sk_spin0"); sbtn.setAttribute("aria-pressed", String(S.spin.on));
      spd.firstChild.textContent = T.t("sk_spd"); sec.firstChild.textContent = T.t("sk_sec");
      var v = T.gtb ? T.gtb.step / 1000 : 2; secI.value = v; secO.textContent = T.t("sk_s", { v: T.nf(v, v % 1 ? 1 : 0) });
    }
    var ctl0 = fig.querySelector(".cp-bar"); if (ctl0 && !TZ) ctl0.parentNode.insertBefore(prow, ctl0.nextSibling); else plot.appendChild(prow);
    var spinRaf = null, spinT = 0, spinVis = true;
    function spinGo() { if (!spinRaf && S.map) { spinT = 0; spinRaf = requestAnimationFrame(spinFrame); } }
    function spinFrame(now) {
      spinRaf = null;
      if (!S.map || !S.spin.on || !spinVis || document.hidden || S.v !== "3d") return;
      var dt = spinT ? Math.min(0.1, (now - spinT) / 1000) : 0; spinT = now;
      if (!S.spin.hold && !S.map.isEasing() && !S.map.isMoving() && dt) { var c = S.map.getCenter(); S.map.jumpTo({ center: [c.lng - 5 * S.spin.v * dt, c.lat] }); }   // 5 degrees a second at speed 1
      spinRaf = requestAnimationFrame(spinFrame);
    }
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { spinVis = es[0].isIntersecting; if (spinVis) spinGo(); }).observe(box);
    document.addEventListener("visibilitychange", spinGo);
    var ctl = fig.querySelector(".cp-bar");
    (ctl || bar).appendChild(angle);
    var viewBar = fig.querySelector(".ta-skyview"), modeBar = fig.querySelector(".ta-skymode"), findBox = fig.querySelector(".ta-skyfind");
    var yearMark = T.el("div", "cp-sky-year"); box.appendChild(yearMark);
    // which product and industry the map shows: a line between the key and the map, outside the map so it covers
    // nothing (Thinh, 2026-12-10)
    var prodMark = T.el("div", "ta-sky-prod"); plot.insertBefore(prodMark, wrap);
    var listH = T.el("p", "cp-sky-lh"), list = T.el("ol", "cp-sky-list"); side.appendChild(listH); side.appendChild(list);
    var srch = null;
    if (findBox) srch = T.search(findBox, { ph: function () { return T.t("sk_find"); }, find: function (q) { return T.findK(q, 10); },
      label: function (k) { return k + " · " + T.pshort(k, 70); }, pick: function (k) { T.setProduct(k); } });
    S.relabel = function () {
      angle.firstChild.textContent = T.t("sk_turn"); angle.hidden = true; hint.textContent = T.t(S.v === "3d" ? "sk_hint" : "sk_hint2");
      if (viewBar) T.seg(viewBar, [["2d", T.t("sk_v2")], ["3d", T.t("sk_v3")]], S.v, setView);
      if (modeBar) {
        modeBar.textContent = ""; modeBar.appendChild(T.el("span", "cp-sky-lt", T.t("sk_col")));
        var seg = T.el("span", "se-seg"); modeBar.appendChild(seg);
        if (IM()) T.seg(seg, [["dep", T.t("sk_m_dep")], ["rca", T.t("sk_m_irca")]], S.imode, function (m) { S.imode = m; T.hs.set("im", m === "dep" ? null : m); paint("mode"); });
        else T.seg(seg, [["spp", T.t("sk_m_spp")], ["rca", T.t("sk_m_rca")]], S.mode, function (m) { S.mode = m; T.hs.set("sm", m === "spp" ? null : m); paint("mode"); });
      }
      if (srch) srch._relabel();
      if (S.map) spinLabel();
      if (S.F) paint("lang");
    };
    // ---------------------------------------------------------------- data: product file and polygons
    var feats = null, fid = {}, towers = null, fc = null, pts = null;
    function my(lat) { return Math.log(Math.tan(Math.PI / 4 + Math.max(-85, Math.min(85, lat)) * Math.PI / 360)); }
    function iy(v) { return (2 * Math.atan(Math.exp(v)) - Math.PI / 2) * 180 / Math.PI; }
    function shrink(q) {
      var g = q.geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
      var big = polys.reduce(function (a, b) { return d3.geoArea({ type: "Polygon", coordinates: b }) > d3.geoArea({ type: "Polygon", coordinates: a }) ? b : a; });
      var c = d3.geoCentroid({ type: "Polygon", coordinates: big }), cy = my(c[1]);
      var poly = { type: "Polygon", coordinates: big.map(function (ring) { return ring.map(function (p) { return [c[0] + (p[0] - c[0]) * SHR, iy(cy + (my(p[1]) - cy) * SHR)]; }); }) };
      if (d3.geoArea(poly) < 1.2e-3) {   // too small to see (Singapore, Hong Kong, Malta...): a round footprint of radius RMIN
        poly = d3.geoCircle().center(c).radius(RMIN).precision(20)();
        poly.coordinates[0].reverse();
      }
      q.properties.c = c;
      return poly;
    }
    if (!glOK()) { box.appendChild(T.el("p", "cp-note", T.t("sk_nogl"))); }
    Promise.all([geo(), T.defK(), glOK() ? loadML() : Promise.resolve(null)]).then(function (a) {
      var G = a[0];
      T.defKey = a[1];
      if (!T.st.k) T.st.k = a[1];
      feats = topojson.feature(G, G.objects.geo).features.filter(function (q) { return q.properties.t === "c"; });
      feats.forEach(function (q, i) { q.id = i + 1; fid[q.properties.k] = q; });
      pts = { type: "FeatureCollection", features: feats.map(function (q) { var g = q.geometry, polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
        var big = polys.reduce(function (a, b) { return d3.geoArea({ type: "Polygon", coordinates: b }) > d3.geoArea({ type: "Polygon", coordinates: a }) ? b : a; });
        return { type: "Feature", id: q.id, properties: { id: q.id, k: q.properties.k }, geometry: { type: "Point", coordinates: d3.geoCentroid({ type: "Polygon", coordinates: big }) } }; }) };
      towers = { type: "FeatureCollection", features: feats.map(function (q) { return { type: "Feature", id: q.id, properties: { id: q.id, k: q.properties.k }, geometry: shrink(q) }; }) };
      fc = { type: "FeatureCollection", features: feats.map(function (q) { return { type: "Feature", id: q.id, properties: { id: q.id, k: q.properties.k }, geometry: q.geometry }; }) };
      S.tb = T.timebar(fig, { id: "sky", min: Y[0], max: T.YL, onChange: function (s, why) { paint(why); } });
      if (TZ) S.tb.set({ y: T.YL }, "init");
      return setK(T.st.k, a[2]);
    }).catch(function (e) { T.fail(fig, e); });
    T.on("k", function (k) { setK(k).catch(function (e) { T.fail(fig, e); }); });
    if (!TZ) T.on("tm", function () { if (S.k) setK(S.k).then(function () { S.relabel(); }).catch(function (e) { T.fail(fig, e); }); });
    function setK(k, ml) {
      var side = !TZ && T.imp() ? "imp" : "exp";
      return (side === "imp" ? T.loadKI(k) : T.loadK(k)).then(function (F) {
        if (!F) throw new Error("no product " + k);
        if (k !== (T.st.k || k) || side !== (!TZ && T.imp() ? "imp" : "exp")) return;   // a newer choice is loading
        S.F = F; S.k = k; S.side = side;
        if (k === T.defKey) T.hs.set("k", null);
        if (ml && !S.map) build(ml); else paint("product");
      });
    }
    function rowsOf(y) { var r = S.F && S.F.y[String(y)]; return r ? r.map(IM() ? T.irow : T.row) : []; }
    function colOf(r) {
      // the hue of the product's industry, lighter to darker by SPP or RCA class (Thinh, 2026-12-10: one tone per industry);
      // imports: by the largest supplier's share or by import RCA, in the same tone
      var ramp = T.sramp(S.k);
      if (IM()) return S.imode === "rca" ? (r.rca == null ? T.NONE : ramp[T.cls(r.rca, T.RCAB)]) : (r.dep == null ? T.NONE : ramp[T.cls(r.dep, T.DEPB)]);
      if (S.mode === "rca") return r.rca == null ? T.NONE : ramp[T.cls(r.rca, T.RCAB)];
      return r.pct == null ? T.NONE : ramp[T.cls(r.pct, T.SPPB)];
    }
    // ---------------------------------------------------------------- the map
    var cur = {}, shown = {}, shownB = {}, anim = null, hov = null;
    // a globe (Thinh, 2026-12-10), turned to the active country; tilted so the columns show their height
    // with the tilt the globe sits low in the frame: a bottom padding lifts the focus point so the globe is centred
    function pad() { return { top: 0, left: 0, right: 0, bottom: Math.round((box.clientHeight || 500) * 0.34) }; }
    // the whole globe fits the frame with room for the columns (Thinh, 2026-12-10: the globe was cut): globe radius at
    // zoom z is about 512 * 2^z / (2 pi) px; aim for a diameter of 72% of the shorter side
    function globeZ() { var m = Math.min(box.clientWidth || 800, box.clientHeight || 600); return Math.log2(0.8 * m * Math.PI / 512); }
    function home() { var q = fid[T.st.c], c = q ? q.properties.c : [105, 16]; return [c[0] - 8, Math.max(-30, Math.min(40, c[1] - 4))]; }
    var VIEW = nar ? { zoom: 1.0, pitch: 12, bearing: 0 } : { zoom: 1.85, pitch: 14, bearing: 0 };
    // the flat view, as the carbon atlas: one world, no copies, bounded so it cannot slide away; about 265 degrees framed
    function flatZ() { return Math.max(0, Math.log2((box.clientWidth || 800) * 360 / (512 * 352))); }
    var BOUNDS = [[-180, -84], [180, 85]];   // the whole world: the map cannot leave it (a tighter box broke the camera at low zoom)
    function view(k) {
      return k === "3d" ? { center: home(), zoom: globeZ(), pitch: VIEW.pitch, bearing: 0, padding: pad() }
        : { center: [10, 24], zoom: flatZ(), pitch: 0, bearing: 0, padding: { top: 0, bottom: 0, left: 0, right: 0 } };
    }
    // the flat map stays inside the one world: MapLibre 5's maxBounds broke the camera here, so the centre is clamped by
    // hand after each move (no zooming out past the first view either)
    function bound(k) { if (S.map) S.map.setMinZoom(k === "2d" ? flatZ() - 0.05 : 0); }
    function clampFlat() {
      if (!S.map || S.v !== "2d" || S._cl) return;
      var z = S.map.getZoom(), ws = 512 * Math.pow(2, z), W0 = box.clientWidth, H0 = box.clientHeight, c = S.map.getCenter();
      var half = Math.min(180, (W0 / 2) * 360 / ws), lng = Math.max(-180 + half, Math.min(180 - half, c.lng));
      var y = function (lat) { return ws * (0.5 - Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)) / (2 * Math.PI)); };
      var yc = y(c.lat), top = y(BOUNDS[1][1]), bot = y(BOUNDS[0][1]), yy = Math.max(top + H0 / 2, Math.min(bot - H0 / 2, yc));
      if (bot - top < H0) yy = (top + bot) / 2;
      var lat = (2 * Math.atan(Math.exp((0.5 - yy / ws) * 2 * Math.PI)) - Math.PI / 2) * 180 / Math.PI;
      if (Math.abs(lng - c.lng) > 1e-6 || Math.abs(lat - c.lat) > 1e-6) { S._cl = 1; S.map.jumpTo({ center: [lng, lat] }); S._cl = 0; }
    }
    // a light graticule on the globe, every 30 degrees (decoration, Thinh 2026-12-10: "make the globe beautiful")
    function graticule() {
      var f = [], i, j, l;
      for (i = -150; i <= 180; i += 30) { l = []; for (j = -80; j <= 80; j += 4) l.push([i, j]); f.push({ type: "Feature", properties: {}, geometry: { type: "LineString", coordinates: l } }); }
      for (j = -60; j <= 60; j += 30) { l = []; for (i = -180; i <= 180; i += 4) l.push([i, j]); f.push({ type: "Feature", properties: { eq: j === 0 ? 1 : 0 }, geometry: { type: "LineString", coordinates: l } }); }
      return { type: "FeatureCollection", features: f };
    }
    var RK = nar ? 26 : 44, SEA3 = "#c6dbe4", SEA2 = "#dce8ec";   // the globe's sea a little deeper   // circle radius in px for a share of 1 (area proportional to share)
    // the chosen countries of the bar at the top: outlined in their identity colours
    function chosenF() { return ["in", ["get", "k"], ["literal", TZ ? ["VNM"] : T.st.cs]]; }
    function chosenC() { var e = ["match", ["get", "k"]]; (TZ ? ["VNM"] : T.st.cs).forEach(function (c) { e.push(c, T.ccol(c)); }); e.push(T.INK); return e; }
    function outline() {
      if (!S.map || !S.map.getLayer("vn")) return;
      ["vn", "vnt"].forEach(function (id) { S.map.setFilter(id, chosenF()); S.map.setPaintProperty(id, "line-color", chosenC()); });
      var inC = ["in", ["get", "k"], ["literal", T.st.cs]];
      S.map.setPaintProperty("bub", "circle-stroke-color", ["case", inC, chosenC(), "#3b4045"]);
      S.map.setPaintProperty("bub", "circle-stroke-width", ["case", inC, 2, 1.1]);
    }
    if (!TZ) {
      T.on("cs", function () { outline(); if (S.F) paint("mode"); });
      T.on("c", function () { outline(); if (S.map && S.v === "3d") S.map.easeTo({ center: home(), duration: T.dur(1400) || 0, essential: true }); if (S.F) paint("mode"); });
    }
    function build(ml) {
      S.ml = ml;
      box.classList.toggle("ta-flat", S.v === "2d");
      var map = S.map = new ml.Map({
        container: box, attributionControl: false, dragRotate: !TZ, scrollZoom: false,
        cooperativeGestures: false, dragPan: !TZ, touchZoomRotate: !TZ, touchPitch: false, pitchWithRotate: false,
        doubleClickZoom: !TZ, keyboard: false, boxZoom: !TZ, maxPitch: 70, minZoom: 0, maxZoom: 6, renderWorldCopies: false,
        center: view(S.v).center, zoom: view(S.v).zoom, padding: view(S.v).padding, pitch: view(S.v).pitch, bearing: 0,
        style: { version: 8, projection: { type: S.v === "3d" ? "globe" : "mercator" }, sky: { "atmosphere-blend": 0 }, sources: { g: { type: "geojson", data: fc, promoteId: "id" }, t: { type: "geojson", data: { type: "FeatureCollection", features: [] }, promoteId: "id" }, pt: { type: "geojson", data: pts, promoteId: "id" }, gr: { type: "geojson", data: graticule() } }, layers: [
          { id: "bg", type: "background", paint: { "background-color": S.v === "3d" ? SEA3 : SEA2 } },   // sea
          { id: "grat", type: "line", source: "gr", layout: { visibility: S.v === "3d" ? "visible" : "none" },
            paint: { "line-color": "#9fbccb", "line-width": ["case", ["==", ["get", "eq"], 1], 0.9, 0.5], "line-opacity": 0.5 } },
          { id: "land", type: "fill", source: "g", paint: { "fill-color": ["coalesce", ["feature-state", "base"], "#ebe6da"], "fill-outline-color": "#c9c2b3" } },   // thin borders, as the carbon atlas (Thinh, 2026-12-10)
          { id: "vn", type: "line", source: "g", filter: chosenF(), paint: { "line-color": chosenC(), "line-width": 1.6 } },
          { id: "ext", type: "fill-extrusion", source: "t", paint: {
            "fill-extrusion-color": ["coalesce", ["feature-state", "col"], T.NONE],
            "fill-extrusion-height": ["interpolate", ["exponential", 2], ["zoom"], 1.5, ["coalesce", ["feature-state", "h"], 0],
              3, ["*", 0.36, ["coalesce", ["feature-state", "h"], 0]], 5, ["*", 0.12, ["coalesce", ["feature-state", "h"], 0]]],
            "fill-extrusion-base": 0, "fill-extrusion-opacity": 1, "fill-extrusion-vertical-gradient": false } },
          { id: "vnt", type: "line", source: "t", filter: chosenF(), paint: { "line-color": chosenC(), "line-width": 2 } },
          // 2D: one circle per seller at its centre, area = share; a chosen country's circle has a ring in its colour
          { id: "bub", type: "circle", source: "pt", layout: { visibility: S.v === "2d" ? "visible" : "none" }, paint: {
            "circle-radius": ["interpolate", ["linear"], ["zoom"], 0, ["*", 0.8, ["coalesce", ["feature-state", "r"], 0]], 1.5, ["coalesce", ["feature-state", "r"], 0], 4, ["*", 1.8, ["coalesce", ["feature-state", "r"], 0]]],
            "circle-color": "rgba(250,249,245,0.18)", "circle-stroke-opacity": 0.85,
            "circle-stroke-color": ["case", ["in", ["get", "k"], ["literal", TZ ? ["VNM"] : T.st.cs]], chosenC(), "#3b4045"],
            "circle-stroke-width": ["case", ["in", ["get", "k"], ["literal", TZ ? ["VNM"] : T.st.cs]], 2, 1.1] } }] }
      });
      // pitch is fixed: right-drag and two fingers only turn (no pitch), no compass (it reset the tilt)
      if (TZ) { map.getCanvas().style.cursor = "pointer"; }
      else map.addControl(new ml.NavigationControl({ showCompass: false }), "top-right");
      map.on("load", function () {
        map.setLight({ anchor: "viewport", position: [1.15, 210, 30], intensity: 0.18, color: "#ffffff" });   // almost flat: columns keep an edge, colours stay even
        bound(S.v);
        S.relabel(); if (T.skyFlows) S.fl = T.skyFlows(S, fig, fid, TZ); paint("init"); syncTurn(); spinLabel(); spinGo();
      });
      map.on("mousemove", function (ev) {
        if (S.fl && S.fl.hover(ev)) { if (hov !== null) { hov = null; focus(null); } return; }
        var f = map.queryRenderedFeatures(ev.point, { layers: ["bub", "ext", "land"] })[0];
        var id = f ? f.id : null;
        if (id !== hov) { hov = id; focus(hov && cur[hov] && cur[hov].r ? hov : null); }
        if (!f) { T.tip.hide(); return; }
        T.tip.show(ev.originalEvent, card(feats[f.id - 1].properties.k));
      });
      map.on("mouseout", function () { T.tip.hide(); hov = null; focus(null); S.spin.hold = false; });
      map.on("mouseover", function () { S.spin.hold = true; });
      map.on("mouseenter", "bub", function () { map.getCanvas().style.cursor = "pointer"; });
      map.on("mouseleave", "bub", function () { map.getCanvas().style.cursor = ""; });
      map.on("dragstart", function () { S.spin.hold = true; });
      map.on("dragend", function () { S.spin.hold = !!(window.matchMedia && matchMedia("(hover: hover)").matches); });
      map.on("rotate", syncTurn);
      var dq = false;
      map.on("moveend", clampFlat);
      map.on("move", function () { if (dq) return; dq = true; requestAnimationFrame(function () { dq = false; declutter(); }); });
      map.on("click", function (ev) {
        if (TZ) { location.href = TZ; return; }
        var f = map.queryRenderedFeatures(ev.point, { layers: ["bub", "ext", "land"] })[0]; if (f) fly(feats[f.id - 1].properties.k);
      });
    }
    function card(iso) {
      var y = S.tb.st.y, r = rowsOf(y).filter(function (q) { return q.i === iso; })[0];
      if (!r) return T.card({ h: T.cname(iso) + " · " + y, m: [T.t("nodata")] });
      return IM() ? T.impCard(iso, S.k, y, r, colOf(r), true) : T.posCard(iso, S.k, y, r, true);   // short: the map shows one product
    }
    function fly(iso) {
      var q = fid[iso]; if (!q || !S.map) return;
      S.map.flyTo({ center: q.properties.c, zoom: S.v === "2d" ? Math.max(2.6, S.map.getZoom()) : 3, pitch: S.v === "2d" ? 0 : VIEW.pitch, bearing: 0, duration: T.dur(1800) || 0, essential: true });
    }
    function syncTurn() { if (S.map) rng.value = Math.round(S.map.getBearing() / 5) * 5; }
    var foc = null;
    function focus(id) {
      foc = id; if (!S.map) return;
      Object.keys(cur).forEach(function (k) { if (cur[k].r) { var c = foc == null || +k === +foc ? cur[k].col : d3.interpolateRgb(cur[k].col, T.PAPER)(0.7); S.map.setFeatureState({ source: "t", id: +k }, { col: c }); S.map.setFeatureState({ source: "pt", id: +k }, { col: c }); } });
    }
    function paint(why) {
      if (!S.tb || !S.F) return;
      var y = S.tb.st.y, rows = rowsOf(y), T2 = {}, flat = S.v === "2d";
      feats.forEach(function (q) { T2[q.id] = { h: 0, b: 0, col: T.NONE, base: "#ebe6da" }; });
      rows.forEach(function (r) {
        var q = fid[r.i]; if (!q) return;
        var col = colOf(r);
        // 3D: a column; 2D: a circle (area = share) on a lightly tinted country
        T2[q.id] = { h: flat ? 0 : r.s * HM, b: flat && r.s > 0 ? Math.max(2.5, Math.sqrt(r.s) * RK) : 0, col: col, base: flat ? col : d3.interpolateRgb(col, T.PAPER)(0.15), r: r };
      });
      header(y, rows); rank(y, rows); keys();
      yearMark.textContent = y;
      if (S.fl) S.fl.update(y, why);   // before the style check: adding the flow source leaves the style loading for a moment
      if (!S.map) return;
      if (!S.map.isStyleLoaded()) { S.why = why; if (!S.wait) { S.wait = 1; S.map.once("idle", function () { S.wait = 0; paint(S.why); }); } return; }   // a flow setData leaves the style loading: draw once it settles
      var dur = T.dur(why === "play" ? Math.min(900, ((T.gtb && T.gtb.step) || 700) * 0.8) : why === "init" || why === "lang" || why === "mode" ? 0 : 600);
      var from = {}, fromB = {}, ids = Object.keys(T2);
      ids.forEach(function (id) {
        from[id] = shown[id] || 0; fromB[id] = shownB[id] || 0;
        if (!(T2[id].h > 0 || T2[id].b > 0) && (from[id] > 0 || fromB[id] > 0) && cur[id]) T2[id].col = cur[id].col;
        var c = foc == null || +id === +foc ? T2[id].col : d3.interpolateRgb(T2[id].col, T.PAPER)(0.7);
        S.map.setFeatureState({ source: "t", id: +id }, { col: c });
        S.map.setFeatureState({ source: "pt", id: +id }, { col: c });
        S.map.setFeatureState({ source: "g", id: +id }, { base: T2[id].base });
        T2[id].r = T2[id].h > 0 || T2[id].b > 0 ? T2[id].r || 1 : 0;
      });
      cur = T2;
      function setTowers(keep) { var src = S.map.getSource("t"); if (src) src.setData({ type: "FeatureCollection", features: towers.features.filter(function (q) { return keep(q.id); }) }); }
      setTowers(function (id) { return from[id] > 0 || T2[id].h > 0; });
      if (anim) cancelAnimationFrame(anim);
      var t0 = performance.now();
      (function frame(now) {
        var u = dur ? Math.min(1, (now - t0) / dur) : 1, e = d3.easeCubicInOut(u);
        ids.forEach(function (id) {
          var a0 = from[id], b0 = T2[id].h; if (a0 !== b0 || u === 1) { shown[id] = a0 + (b0 - a0) * e; S.map.setFeatureState({ source: "t", id: +id }, { h: shown[id] }); }
          var a1 = fromB[id], b1 = T2[id].b; if (a1 !== b1 || u === 1) { shownB[id] = a1 + (b1 - a1) * e; S.map.setFeatureState({ source: "pt", id: +id }, { r: shownB[id] }); }
        });
        if (u < 1) anim = requestAnimationFrame(frame); else { anim = null; setTowers(function (id) { return T2[id].h > 0; }); }
      })(t0);
      clearTimeout(S.labT);
      (S.marks || []).forEach(function (mk) { mk.remove(); }); S.marks = [];
      if (why === "play") S.labT = setTimeout(function () { labels(rows); }, 800); else labels(rows);
    }
    function labels(rows) {
      (S.marks || []).forEach(function (mk) { mk.remove(); }); S.marks = [];
      var lab = rows.filter(function (r) { return fid[r.i]; }).slice(0, nar ? 3 : 4);
      rows.forEach(function (r) { if (fid[r.i] && !TZ && T.chosen(r.i) && lab.indexOf(r) < 0) lab.push(r); });
      lab.forEach(function (r) {
        var el = T.el("div", "cp-sky-lab"), a = T.cname(r.i), b = T.pct(r.s, 1);
        el.appendChild(T.el("span", null, a)); el.appendChild(T.el("b", null, b));
        if (T.chosen(r.i)) el.classList.add("ta-vn");
        el.style.borderLeftColor = T.ccol(r.i);   // the country's identity colour
        var mk = new S.ml.Marker({ element: el, anchor: "bottom", offset: [0, -4] }).setLngLat(fid[r.i].properties.c).addTo(S.map);
        mk._w = Math.max(a.length, b.length) * 6.3 + 12; mk._ll = fid[r.i].properties.c; mk._up = S.v === "2d" ? Math.max(2.5, Math.sqrt(r.s) * RK) : 0; S.marks.push(mk);
      });
      declutter();
    }
    function declutter() {
      if (!S.map || !S.marks) return;
      var placed = [], W0 = box.clientWidth, H0 = box.clientHeight, ctr = S.map.getCenter(), cc = [ctr.lng, ctr.lat];
      S.marks.forEach(function (mk) {
        if (S.v === "3d" && d3.geoDistance(mk._ll, cc) > 1.35) { mk.getElement().style.visibility = "hidden"; return; }   // behind the globe
        var p = S.map.project(mk._ll), ok = false, up = -(mk._up || 0), tries = [[0, up], [mk._w / 2 + 6, 16], [-mk._w / 2 - 6, 16], [0, 40], [mk._w / 2 + 6, -24], [-mk._w / 2 - 6, -24]];
        for (var i = 0; i < tries.length && !ok; i++) {
          var dx = tries[i][0], dy = tries[i][1], b = [p.x + dx - mk._w / 2, p.y + dy - 34, mk._w, 30];
          ok = b[0] > 2 && b[0] + b[2] < W0 - 46 && b[1] > 2 && b[1] + b[3] < H0 - 4 &&
            !placed.some(function (o) { return b[0] < o[0] + o[2] + 4 && b[0] + b[2] + 4 > o[0] && b[1] < o[1] + o[3] && b[1] + b[3] > o[1]; });
          if (ok) { mk.setOffset([dx, dy - 4]); placed.push(b); }
        }
        mk.getElement().style.visibility = ok ? "visible" : "hidden";
      });
    }
    function header(y, rows) {
      var st = S.F.st && S.F.st[Y.indexOf(y)], p = T.prod(S.k), name = T.lc(T.pshort(S.k, 72));
      if (!st) { sum.textContent = ""; T.title(fig, T.t("nodata")); return; }
      var lead = st[3] ? T.cname(st[3]) : "–", im = IM();
      T.title(fig, st[2] > 0 ? T.t(im ? "sk_ititle" : "sk_title", { y: y, lead: lead, s: T.pct(st[4], 0), p: name, n: st[2] }) : T.t(im ? "sk_ititle1" : "sk_title1", { y: y, p: name }));
      // the product name in the title is marked with its industry colour
      var sec = T.sect(S.k), h = fig.querySelector(".cp-ftitle"), tx = h ? h.textContent : "", ix = tx.indexOf(name);
      if (h && ix >= 0) {
        h.textContent = ""; h.appendChild(document.createTextNode(tx.slice(0, ix)));
        var hl = T.el("span", "ta-hl", name); hl.style.color = T.ink(sec[3]); h.appendChild(hl);
        h.appendChild(document.createTextNode(tx.slice(ix + name.length)));
      }
      prodMark.textContent = ""; prodMark.style.setProperty("--hl", sec[3]);
      if (!TZ) prodMark.appendChild(T.el("div", "ta-sky-side", T.t(im ? "tm_imp" : "tm_exp")));
      var se = T.el("div", "ta-sky-sec", T.sname(sec) + " · " + T.t("sk_ch") + " " + S.k.slice(0, 2)); se.style.color = T.ink(sec[3]); prodMark.appendChild(se);
      var bec = (p && p[3]) ? T.t(p[3]) : ""; if (bec) prodMark.appendChild(T.el("div", "ta-sky-hs", bec));
      prodMark.appendChild(T.el("div", "ta-sky-pn", T.pshort(S.k, 64)));
      prodMark.appendChild(T.el("div", "ta-sky-hs", "HS " + S.k + " · " + T.usd(st[0])));
      sum.textContent = T.t(im ? "sk_isum" : "sk_sum", { p: T.pname(S.k), k: S.k, X: T.usd(st[0]), h: T.nf(st[1], 3), n: st[2], lead: lead, s: T.pct(st[4], 1) });
      s301.textContent = !p || p[4] == null ? T.t("sk_tn") : p[4] ? T.t("sk_t1", { l: p[6], tau: T.nf(p[5], 0) }) : T.t("sk_t0");
    }
    function rank(y, rows) {
      listH.textContent = T.t(IM() ? "sk_ilist" : "sk_list", { y: y });
      list.textContent = "";
      if (!hov) focus(null);
      var top = rows.slice(0, nar ? 6 : 10), n0 = top.length;
      rows.forEach(function (r) { if ((TZ ? r.i === "VNM" : T.chosen(r.i)) && top.indexOf(r) < 0) top.push(r); });
      var mx = top.length ? top[0].s : 1;
      top.forEach(function (r) {
        var li = T.el("li"), b = T.el("button", "cp-sky-row" + ((TZ ? r.i === "VNM" : T.chosen(r.i)) ? " ta-vn" : "")); b.type = "button";
        if (top.indexOf(r) >= n0) li.setAttribute("value", rows.indexOf(r) + 1);
        var nm = T.el("span", "cp-sky-n", T.cname(r.i) + (fid[r.i] ? "" : " (" + T.t("sk_nopoly") + ")")), v = T.el("span", "cp-sky-v", T.pct(r.s, 1));
        var cd = T.el("i", "ta-cdot"); cd.style.background = T.ccol(r.i); nm.insertBefore(cd, nm.firstChild);
        var trk = T.el("span", "cp-sky-trk"), fil = T.el("span", "cp-sky-fil");
        fil.style.width = (100 * r.s / mx).toFixed(1) + "%"; fil.style.background = colOf(r);
        trk.appendChild(fil); b.appendChild(nm); b.appendChild(v); b.appendChild(trk);
        b.addEventListener("click", function () { if (TZ) { location.href = TZ; return; } fly(r.i); });
        b.addEventListener("mouseenter", function (ev) { if (fid[r.i]) focus(fid[r.i].id); T.tip.show(ev, card(r.i)); });
        b.addEventListener("mouseleave", function () { focus(null); T.tip.hide(); });
        li.appendChild(b); list.appendChild(li);
      });
    }
    function keys() {
      keyBox.textContent = "";
      var rp = T.sramp(S.k);
      keyBox.appendChild(IM() ? (S.imode === "rca" ? T.ircaKey(rp) : T.depKey(rp)) : S.mode === "rca" ? T.rcaKey(rp) : T.sppKey(rp));
      var k2 = T.key(null, [{ k: "box", c: T.PAPER, s: TZ ? T.ccol("VNM") : T.INK, t: T.t(TZ ? "sk_vn1" : "sk_vn") }]); keyBox.appendChild(k2);
      keyBox.appendChild(T.el("span", "cp-key ta-hkey", T.t(S.v === "2d" ? (IM() ? "sk_ib" : "sk_b") : (IM() ? "sk_ih" : "sk_h"))));
    }
    S.fit = function () { if (S.map && !S.moved) S.map.jumpTo(S.v === "3d" ? { zoom: globeZ(), padding: pad() } : { zoom: flatZ() }); };   // after a resize, unless the reader zoomed
    function setView(k) {
      S.moved = false;
      S.v = k; T.hs.set("sv", k === "2d" ? "2d" : null);
      if (S.map) {
        S.map.setProjection({ type: k === "3d" ? "globe" : "mercator" });
        S.map.setLayoutProperty("grat", "visibility", k === "3d" ? "visible" : "none");
        S.map.setLayoutProperty("bub", "visibility", k === "2d" ? "visible" : "none");
        S.map.setPaintProperty("bg", "background-color", k === "3d" ? SEA3 : SEA2);
        S.map.setMaxBounds(null); S.map.setMinZoom(0);
        S.map.once("moveend", function () { bound(k); });
        box.classList.toggle("ta-flat", k === "2d");
        var v = view(k); v.duration = T.dur(1100) || 0; v.essential = true; S.map.easeTo(v);
      }
      S.relabel(); paint("view"); spinLabel(); spinGo();
    }
  });
})();
