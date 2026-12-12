/* Housing atlas 4.0, research sections (flood exposure in housing_flood.js): metro lines (data-hs="metro_es", "metro_map"); shared 3D map helper.
   Needs housing_core.js, housing_mapbase.js, housing_v4.js (H.v4 helpers) and d3. All text EN and VI. */
(function () {
  "use strict";
  var H = window.Housing;
  if (!H || !H.v4) return;
  var V = H.v4, INK = V.C.INK, MUTED = V.C.MUTED, RULE = V.C.RULE, ACC = V.C.ACC, NEG = V.C.NEG, MID = "#7fa6b8";
  var TX = {
    en: {
      fail: "The data for this figure could not be loaded.", load: "Loading the map…", nogl: "This browser cannot draw the 3D map (WebGL is off).",
      view: "View", turn: "Turn", line: "Line", spec: "Sample",
      sp_main: "Main sample", sp_all: "Check: all listings", sp_no_live: "Check: archived listings only", sp_alt_bands: "Check: narrower rings", sd_main: "Main sample: listings whose address names a street, so their distance to a station is measured from that street. {n} listings in {w} wards near the line.", sd_all: "Check: adds listings whose address gives only a ward; they sit at the ward centre, so their distances are rougher. {n} listings in {w} wards.", sd_no_live: "Check: leaves out the listings read live from mogi.vn in October 2026 and keeps the archived ones, so no single source drives the pattern. {n} listings in {w} wards.", sd_alt_bands: "Check: compares 0–0.5 km and 0.5–1.5 km from a station with 2–4 km, in place of 0–1 km and 1–2 km. {n} listings in {w} wards.", sdHow: "Each dot: how far asking prices per m² near the line sat above or below those 2–4 km away in that half-year, relative to the half-year before opening (the hollow dot, 0 by design). Bars: 90% range.",
      near: "0–1 km", mid: "1–2 km", ctrl: "2–4 km (comparison)", near_alt: "0–0.5 km", mid_alt: "0.5–1.5 km",
      ylab: "Difference from the 2–4 km band (%)", xlab: "Years since opening (half-year steps)", open: "opening", base: "base: half-year before opening",
      half: "Half-year", diff: "Difference", ci: "95% interval", n: "Listings in the cell",
      notEst: "Not estimated for this sample: {a} listings in the inner band and {b} in the outer band, against at least 200 needed in each. Try the sample with all listings.",
      notEstHn: " Street-level locations exist mainly in the southern districts of Hanoi.",
      hnSouth: " In Hanoi this sample covers mainly the southern districts, where street-level locations exist; the map gives the listings near each station.",
      preP: "Pre-opening test, p", preMid: " For the 1–2 km band the joint test rejects equal trends before opening (p {p}).",
      stS: "Listings within 1 km, street-located", stA: "Listings within 1 km, all", few5: "fewer than 5",
      take: "{line}: after opening, asking prices per m² within 1 km of the stations differ from the 2–4 km band by {p} on average, relative to the half-year before opening (95% interval {lo} to {hi}; {n} listings in the regression).",
      zero: " The interval includes zero.", impr: " The estimate is imprecise: the interval cannot rule out differences of 10% either way.",
      pre: " Before opening the joint test rejects equal trends for this band (p {p}), so the comparison is weak.", preOk: " Before opening the joint test does not reject equal trends (p {p}), but single half-years can differ from zero, as the chart shows.",
      srcE: "Source: listings on batdongsan.com.vn, mogi.vn and alonhadat.com.vn, 2019 to 2026; stations from OpenStreetMap; opening dates in the methods; author's calculations.",
      noteE: "Asking prices 0–1 and 1–2 km from the line against 2–4 km, by half-year from opening (base: the half-year before). Prices may have moved before the base, so the estimates are consistent with, not proof of, a price change. Method: About the data.",
      nums: "Numbers behind the chart", band: "Band", post: "After opening, average", prep: "Pre-opening test p",
      srcM: "Source: OpenStreetMap stations; rings: distance to the nearest station of the line.",
      noteM: "Rings: 0–1 and 1–2 km, compared with 2–4 km; listings beyond 4 km are not used. Hover or tap a ring for its estimate.",
      ringN: "Listings (sample shown)", est: "After opening vs 2–4 km", st: "Station",
      lvl: "Level", lv_p: "Provinces", lv_d: "Districts", yr: "Year", allY: "All years", yrs: "years",
      lgN: "Median asking price per m², adjusted (million VND)", lgNS: "Price per m² (million VND)", few: "Fewer than 5 listings", none: "No listings",
      core: "Hanoi and Ho Chi Minh City: see the sections above", nL: "Listings", vL: "Adjusted median per m²", rawL: "",
      srcN: "Source: listings on batdongsan.com.vn, mogi.vn and alonhadat.com.vn outside Hanoi and the former Ho Chi Minh City, 2019 to 2026; districts: OCHA ROAP via geoBoundaries (2020 release, CC BY 3.0 IGO), province outlines built from them; author's calculations.",
      noteN: "Median asking price per m², adjusted for type and area, million VND, by province or district before the July 2025 merger. Hatched: 1 to 4 listings. Data are thin from 2023. Method: About the data.",
      takeN: "{y}: the highest adjusted price per m² outside the two cities is in {a} ({va} million VND, {na} listings), the lowest in {b} ({vb} million VND, {nb} listings), among the {k} provinces with at least 30 listings.",
      ixT: "Price index by province (2019–20 = 100)", per: "Period", idx: "Index", prov: "Province",
      takeI: "{p}: the index stands at {i} in 2025–26 (90% interval {lo} to {hi}; {n} listings in 2025–26), against 100 in 2019–20.",
      srcI: "Source: as the map above; author's calculations.",
      noteI: "Price index by two-year period with 90% bands; provinces with at least 30 listings in 2019–20 and in 2025–26. The last periods rest on few listings. Method: About the data."
    },
    vi: {
      fail: "Không tải được dữ liệu cho hình này.", load: "Đang tải bản đồ…", nogl: "Trình duyệt này không vẽ được bản đồ 3D (WebGL đang tắt).",
      view: "Kiểu xem", turn: "Xoay", line: "Tuyến", spec: "Mẫu",
      sp_main: "Mẫu chính", sp_all: "Kiểm tra: mọi tin", sp_no_live: "Kiểm tra: chỉ tin lưu trữ", sp_alt_bands: "Kiểm tra: vành hẹp hơn", sd_main: "Mẫu chính: các tin có tên đường trong địa chỉ, nên khoảng cách tới ga được đo từ con đường đó. {n} tin ở {w} phường gần tuyến.", sd_all: "Kiểm tra: thêm các tin chỉ ghi phường trong địa chỉ; các tin này đặt ở tâm phường, nên khoảng cách kém chính xác hơn. {n} tin ở {w} phường.", sd_no_live: "Kiểm tra: bỏ các tin đọc trực tiếp từ mogi.vn vào tháng 10/2026, chỉ giữ tin lưu trữ, để không nguồn nào một mình quyết định hình dạng biểu đồ. {n} tin ở {w} phường.", sd_alt_bands: "Kiểm tra: so vành 0–0,5 km và 0,5–1,5 km quanh ga với vành 2–4 km, thay cho vành 0–1 km và 1–2 km. {n} tin ở {w} phường.", sdHow: "Mỗi chấm: giá rao mỗi m² gần tuyến cao hơn hay thấp hơn bao nhiêu so với các tin cách 2–4 km trong nửa năm đó, so với nửa năm trước khai trương (chấm rỗng, bằng 0 theo cách tính). Thanh dọc: khoảng 90%.",
      near: "0–1 km", mid: "1–2 km", ctrl: "2–4 km (nhóm so sánh)", near_alt: "0–0,5 km", mid_alt: "0,5–1,5 km",
      ylab: "Chênh lệch so với vành 2–4 km (%)", xlab: "Số năm kể từ khi khai trương (bước nửa năm)", open: "khai trương", base: "mốc: nửa năm trước khai trương",
      half: "Nửa năm", diff: "Chênh lệch", ci: "Khoảng 95%", n: "Số tin trong ô",
      notEst: "Không ước lượng được với mẫu này: {a} tin ở vành trong và {b} tin ở vành ngoài, trong khi cần ít nhất 200 tin mỗi vành. Hãy thử mẫu mọi tin.",
      notEstHn: " Ở Hà Nội, vị trí theo đường chủ yếu có ở các quận phía nam.",
      hnSouth: " Ở Hà Nội, mẫu này chủ yếu gồm các quận phía nam, nơi có vị trí theo đường; bản đồ cho biết số tin quanh từng ga.",
      preP: "Kiểm định trước khai trương, p", preMid: " Với vành 1–2 km, kiểm định đồng thời trước khai trương bác bỏ giả thuyết hai vành cùng xu hướng (p {p}).",
      stS: "Số tin trong 1 km, định vị theo đường", stA: "Số tin trong 1 km, mọi tin", few5: "dưới 5",
      take: "{line}: sau khi khai trương, giá rao mỗi m² trong bán kính 1 km quanh các ga chênh trung bình {p} so với vành 2–4 km, tính so với nửa năm trước khai trương (khoảng 95%: {lo} đến {hi}; {n} tin trong hồi quy).",
      zero: " Khoảng tin cậy chứa số 0.", impr: " Ước lượng chưa chính xác: khoảng tin cậy không loại được chênh lệch 10% theo cả hai chiều.",
      pre: " Trước khai trương, kiểm định đồng thời bác bỏ giả thuyết hai vành cùng xu hướng (p {p}), nên phép so sánh yếu.", preOk: " Trước khai trương, kiểm định đồng thời không bác bỏ giả thuyết cùng xu hướng (p {p}), nhưng từng nửa năm vẫn có thể khác 0, như trên biểu đồ.",
      srcE: "Nguồn: tin rao trên batdongsan.com.vn, mogi.vn và alonhadat.com.vn, 2019 đến 2026; ga từ OpenStreetMap; ngày khai trương ở phần phương pháp; tác giả tính toán.",
      noteE: "Giá rao cách tuyến 0–1 và 1–2 km so với vành 2–4 km, theo nửa năm tính từ ngày khai trương (mốc: nửa năm trước đó). Giá có thể đã đổi trước mốc, nên ước lượng chỉ phù hợp với một thay đổi giá, chưa đủ để kết luận về nó. Phương pháp: mục Về dữ liệu.",
      nums: "Số liệu của biểu đồ", band: "Vành", post: "Sau khai trương, trung bình", prep: "Kiểm định trước khai trương, p",
      srcM: "Nguồn: ga từ OpenStreetMap; vành: khoảng cách tới ga gần nhất của tuyến.",
      noteM: "Vành 0–1 và 1–2 km, so với vành 2–4 km; không dùng tin xa hơn 4 km. Di chuột hoặc chạm vào một vành để xem ước lượng.",
      ringN: "Số tin (mẫu đang xem)", est: "Sau khai trương so với 2–4 km", st: "Ga",
      lvl: "Cấp", lv_p: "Tỉnh", lv_d: "Huyện", yr: "Năm", allY: "Mọi năm", yrs: "năm",
      lgN: "Giá rao trung vị mỗi m², đã điều chỉnh (triệu đồng)", lgNS: "Giá mỗi m² (triệu đồng)", few: "Dưới 5 tin", none: "Không có tin",
      core: "Hà Nội và TP.HCM: xem các mục ở trên", nL: "Số tin", vL: "Trung vị điều chỉnh mỗi m²", rawL: "",
      srcN: "Nguồn: tin rao trên batdongsan.com.vn, mogi.vn và alonhadat.com.vn ngoài Hà Nội và TP.HCM cũ, 2019 đến 2026; huyện: OCHA ROAP qua geoBoundaries (bản 2020, CC BY 3.0 IGO), đường biên tỉnh dựng từ các huyện; tác giả tính toán.",
      noteN: "Giá rao trung vị mỗi m², đã điều chỉnh theo loại nhà và diện tích, triệu đồng, theo tỉnh hoặc huyện trước sáp nhập 7/2025. Gạch chéo: 1 đến 4 tin. Từ 2023 dữ liệu mỏng. Phương pháp: mục Về dữ liệu.",
      takeN: "{y}: ngoài hai thành phố, giá mỗi m² đã điều chỉnh cao nhất ở {a} ({va} triệu đồng, {na} tin), thấp nhất ở {b} ({vb} triệu đồng, {nb} tin), trong {k} tỉnh có từ 30 tin.",
      ixT: "Chỉ số giá theo tỉnh (2019–20 = 100)", per: "Kỳ", idx: "Chỉ số", prov: "Tỉnh",
      takeI: "{p}: chỉ số ở mức {i} trong 2025–26 (khoảng 90%: {lo} đến {hi}; {n} tin trong 2025–26), so với 100 ở 2019–20.",
      srcI: "Nguồn: như bản đồ trên; tác giả tính toán.",
      noteI: "Chỉ số giá theo kỳ hai năm với dải 90%; các tỉnh có từ 30 tin ở 2019–20 và ở 2025–26. Các kỳ cuối dựa trên ít tin. Phương pháp: mục Về dữ liệu."
    }
  };
  function tx(k) { return TX[H.lang()][k] != null ? TX[H.lang()][k] : k; }
  var fill = V.fill, pct = V.pct, pills = V.pills, row = V.row;
  function cap(fig, src, note) { V.caption(fig, src, note); var f = fig.querySelector(".hs-fail"); if (f) f.textContent = tx("fail"); }
  function dash(s) { return String(s).replace(/ - /g, "–"); }
  function peq(p) { var s = pv(p); return s.charAt(0) === "<" ? s : "= " + s; }
  function pv(p) { return p == null ? "–" : (p < 0.001 ? "< " + H.nf(0.001, 3) : H.nf(p, 3)); }

  // ------------------------------------------------------------------ shared 3D map: 2D/3D, Turn, one-finger pan, no overlay
  H.map3d = function (fig, bar, opts) {
    var MB = H.mapBase, plot = fig.querySelector(".hs-plot"), st = { v: "3d", th: opts.bearing == null ? -20 : opts.bearing };
    var gView = H.el("div", "se-seg"), angle = H.el("label", "hs-angle"), rng = document.createElement("input");
    angle.appendChild(H.el("span")); rng.type = "range"; rng.min = -180; rng.max = 180; rng.step = 5; rng.value = st.th; angle.appendChild(rng);
    bar.appendChild(gView); bar.appendChild(angle);
    var box = H.el("div", "hs-mapbox"), status = H.el("p", "hs-status"); plot.appendChild(box); plot.appendChild(status);
    var api = { map: null, st: st };
    function view(anim) {
      if (!api.map) return;
      var o = st.v === "3d" ? { pitch: opts.pitch || 55, bearing: st.th } : { pitch: 0, bearing: 0 };
      if (anim && !H.reduced()) api.map.easeTo(Object.assign({ duration: 600 }, o)); else api.map.jumpTo(o);
      var cb = api.onView || opts.onView; if (cb) cb(st.v);
    }
    function paint() {
      pills(gView, ["2d", "3d"], st.v, function (v) { return v.toUpperCase(); }, function (v) { st.v = v; paint(); view(true); });
      gView.setAttribute("aria-label", tx("view")); angle.firstChild.textContent = tx("turn"); angle.hidden = st.v !== "3d";
    }
    rng.addEventListener("input", function () { st.th = +rng.value; if (api.map && st.v === "3d") api.map.setBearing(st.th); });
    paint(); H.onLang(paint);
    api.ready = new Promise(function (ok, bad) {
      H.lazy(fig, function () {
        if (!MB.glOK()) { status.textContent = tx("nogl"); status.hidden = false; bad(new Error("webgl")); return; }
        status.textContent = tx("load"); status.hidden = false;
        MB.loadML().then(function (ml) {
          var map = api.map = new ml.Map({ container: box, style: MB.STYLE, attributionControl: { compact: true }, cooperativeGestures: false,
            maxPitch: 65, bounds: opts.bounds, fitBoundsOptions: { padding: 24 } });
          if (!MB.coarse) map.scrollZoom.disable();
          var z = MB.zctl(plot);
          z.zin.addEventListener("click", function () { map.zoomIn(); }); z.zout.addEventListener("click", function () { map.zoomOut(); });
          map.on("rotate", function () { if (st.v === "3d") { st.th = Math.round(map.getBearing()); rng.value = st.th; } });
          map.on("load", function () {
            try { MB.tune(map); MB.baseNames(map); } catch (e) { /* base style only */ }
            status.hidden = true; view(false); ok(map);
          });
          map.on("error", function (e) { if (window.console) console.warn("housing atlas map:", e && e.error ? e.error.message : e); });
          H.onLang(function () { try { MB.baseNames(map); } catch (e) { /* ignore */ } });
        }).catch(function (e) { status.hidden = true; bad(e); });
      }, "600px");
    });
    api.view = view;
    return api;
  };

  // ------------------------------------------------------------------ metro: shared state for the chart and the map
  var MS = { line: null, spec: "main", subs: [] };
  function mset(o) { Object.keys(o).forEach(function (k) { MS[k] = o[k]; }); MS.subs.forEach(function (f) { f(); }); }
  function bandLab(b, spec) { return spec === "alt_bands" && b !== "ctrl" ? tx(b + "_alt") : tx(b); }
  function lineName(L) { return dash(H.lang() === "vi" ? L.vi : L.en); }

  function metroChart(fig, D) {
    var bar = H.el("div", "hs-bar"), gL = H.el("div", "se-seg"), gS = H.el("div", "se-seg");
    bar.appendChild(gL); bar.appendChild(gS);
    var plot = fig.querySelector(".hs-plot"); fig.insertBefore(bar, plot);
    var nb = V.numsBox(plot), msg = H.el("p", "hs-metro-msg"), sd = H.el("p", "hs-spec"); plot.parentNode.insertBefore(sd, plot); plot.parentNode.insertBefore(msg, plot);
    if (!MS.line) MS.line = D.lines[0].id;
    var hit = null, w = 0;
    function render() {
      var L = D.lines.filter(function (l) { return l.id === MS.line; })[0], S = L.specs[MS.spec];
      pills(gL, D.lines.map(function (l) { return l.id; }), MS.line, function (id) { return lineName(D.lines.filter(function (l) { return l.id === id; })[0]); }, function (v) { mset({ line: v }); });
      pills(gS, ["main", "all", "no_live", "alt_bands"], MS.spec, function (s) { return tx("sp_" + s); }, function (v) { mset({ spec: v }); });
      gL.setAttribute("aria-label", tx("line")); gS.setAttribute("aria-label", tx("spec"));
      sd.textContent = "";   // what the chosen sample is, in plain words, then how to read a dot
      sd.appendChild(H.el("span", "hs-spec-s", fill(tx("sd_" + MS.spec), { n: S ? H.nf(S.n) : "–", w: S ? H.nf(S.n_wards) : "–" })));
      sd.appendChild(document.createTextNode(" ")); sd.appendChild(H.el("span", null, tx("sdHow")));
      cap(fig, tx("srcE"), tx("noteE"));
      nb.sum.textContent = tx("nums"); nb.tbl.textContent = "";
      if (!S || S.status) {
        var m = /(\d+) listings in the inner band and (\d+) in the outer band/.exec(S ? S.status : "") || [0, 0, 0];
        plot.textContent = ""; msg.hidden = false; msg.textContent = fill(tx("notEst"), { a: H.nf(+m[1]), b: H.nf(+m[2]) }) + (L.city === "hn" && MS.spec !== "all" ? tx("notEstHn") : "");
        V.take(fig, ""); nb.sum.parentNode.hidden = true; return;
      }
      msg.hidden = true; nb.sum.parentNode.hidden = false;
      var es = S.es, bands = ["near", "mid"];
      w = plot.clientWidth || 600;
      var nar = w < 600, m = { l: nar ? 44 : 56, r: 12, t: 30, b: 44 }, h = nar ? 300 : 340;
      var e0 = D.e_min, e1 = d3.max(es, function (r) { return r[1]; });
      var lo = d3.min(es, function (r) { return r[3]; }), hi = d3.max(es, function (r) { return r[4]; });
      var x = d3.scaleLinear().domain([e0 - 0.6, e1 + 0.6]).range([m.l, w - m.r]);
      var y = d3.scaleLinear().domain([Math.min(-0.1, lo), Math.max(0.1, hi)]).nice().range([h - m.b, m.t]);
      var svg = V.svgEl(plot, w, h);
      svg.append("g").selectAll("line").data(y.ticks(5)).join("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y).attr("y2", y).attr("stroke", RULE);
      svg.append("g").selectAll("text").data(y.ticks(5)).join("text").attr("x", m.l - 6).attr("y", function (v) { return y(v) + 4; }).attr("text-anchor", "end").attr("fill", MUTED).text(function (v) { return pct(v); });
      svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", INK);
      var xt = d3.range(Math.ceil(e0 / 2) * 2, e1 + 1, 2);
      svg.append("g").selectAll("text").data(xt).join("text").attr("x", x).attr("y", h - m.b + 16).attr("text-anchor", "middle").attr("fill", MUTED)
        .text(function (e) { var yv = e / 2; return (e === e0 ? "≤ " : e === D.e_max && e1 === D.e_max ? "≥ " : "") + (yv > 0 ? "+" : yv < 0 ? "−" : "") + Math.abs(yv); });
      svg.append("text").attr("x", (m.l + w - m.r) / 2).attr("y", h - 6).attr("text-anchor", "middle").attr("fill", MUTED).text(tx("xlab"));
      svg.append("line").attr("x1", x(-0.5)).attr("x2", x(-0.5)).attr("y1", m.t - 8).attr("y2", h - m.b).attr("stroke", MUTED).attr("stroke-dasharray", "3,3");
      svg.append("text").attr("x", x(-0.5) + 4).attr("y", m.t - 10).attr("fill", MUTED).text(tx("open"));
      svg.append("text").attr("x", 0).attr("y", 12).attr("fill", MUTED).text(tx("ylab"));
      bands.forEach(function (b, k) {
        var col = b === "near" ? ACC : MID, dx = (k ? 0.14 : -0.14);
        var pts = es.filter(function (r) { return r[0] === b; }).concat([[b, -1, 0, 0, 0, 0]]).sort(function (a, c) { return a[1] - c[1]; });
        svg.append("path").attr("d", d3.line().x(function (r) { return x(r[1] + dx); }).y(function (r) { return y(r[2]); })(pts)).attr("fill", "none").attr("stroke", col).attr("stroke-width", 1).attr("opacity", 0.5);
        pts.forEach(function (r) {
          if (r[1] !== -1) svg.append("line").attr("x1", x(r[1] + dx)).attr("x2", x(r[1] + dx)).attr("y1", y(r[3])).attr("y2", y(r[4])).attr("stroke", col).attr("stroke-width", 2).attr("opacity", 0.55);
          svg.append("circle").attr("cx", x(r[1] + dx)).attr("cy", y(r[2])).attr("r", r[1] === -1 ? 3.5 : 4).attr("fill", r[1] === -1 ? "#fff" : col).attr("stroke", col).attr("stroke-width", 1.5);
        });
        var lx = nar ? m.l + 6 + k * 90 : w - m.r - 210 + k * 105;
        svg.append("circle").attr("cx", lx).attr("cy", m.t - 18).attr("r", 4).attr("fill", col);
        svg.append("text").attr("x", lx + 8).attr("y", m.t - 14).attr("fill", INK).text(bandLab(b, MS.spec));
      });
      hit = { x: x, m: m, h: h, es: es };
      // take: near band
      var nr = S.bands.near;
      if (nr) {
        var t = fill(tx("take"), { line: lineName(L), p: pct(nr.pct, 1), lo: pct(nr.lo, 1), hi: pct(nr.hi, 1), n: H.nf(S.n) });
        if (nr.lo < 0 && nr.hi > 0) t += tx("zero");
        if (nr.imprecise) t += tx("impr");
        t += fill(tx(nr.pre_p != null && nr.pre_p < 0.05 ? "pre" : "preOk"), { p: peq(nr.pre_p) });
        var md = S.bands.mid;
        if (md && md.pre_p != null && md.pre_p < 0.05) t += fill(tx("preMid"), { p: peq(md.pre_p) });
        if (L.city === "hn" && MS.spec !== "all") t += tx("hnSouth");
        V.take(fig, t);
      }
      row(nb.tbl, [tx("band"), tx("post"), tx("ci"), tx("prep"), tx("n")], true);
      bands.forEach(function (b) { var r = S.bands[b]; if (r) row(nb.tbl, [bandLab(b, MS.spec), pct(r.pct, 1), pct(r.lo, 1) + " … " + pct(r.hi, 1), pv(r.pre_p), H.nf(r.n)]); });
      row(nb.tbl, [bandLab("ctrl", MS.spec), "–", "–", "–", H.nf(S.n_ctrl)]);
      row(nb.tbl, [tx("half"), tx("band"), tx("diff"), tx("ci"), tx("n")], true);
      es.forEach(function (r) { row(nb.tbl, [String(r[1]), bandLab(r[0], MS.spec), pct(r[2], 1), pct(r[3], 1) + " … " + pct(r[4], 1), H.nf(r[5])]); });
    }
    H.hover(plot, function (px) {
      if (!hit) return null;
      var e = Math.round(hit.x.invert(px)), rs = hit.es.filter(function (r) { return r[1] === e; });
      if (!rs.length) return null;
      var rows = [];
      rs.forEach(function (r) { rows.push([bandLab(r[0], MS.spec), pct(r[2], 1) + " (" + pct(r[3], 1) + " … " + pct(r[4], 1) + "), n " + H.nf(r[5])]); });
      return { node: H.card({ h: tx("half") + " " + (e >= 0 ? "+" : "") + e + " (" + H.nf(e / 2, 1) + ")", sw: ACC, rows: rows }) };
    });
    MS.subs.push(render); H.onLang(render);
    if (window.ResizeObserver) { var lw = 0; new ResizeObserver(function () { var cw = plot.clientWidth; if (Math.abs(cw - lw) > 40) { lw = cw; render(); } }).observe(plot); }
    return render;
  }

  // ------------------------------------------------------------------ nationwide: 3D map of provinces / districts, province index
  function natIndex(fig, I) {
    var bar = H.el("div", "hs-bar"), gP = H.el("div", "se-seg"), plot = fig.querySelector(".hs-plot");
    bar.appendChild(gP); fig.insertBefore(bar, plot);
    var nb = V.numsBox(plot), provs = [], hit = null;
    I.rows.forEach(function (r) { if (provs.indexOf(r.k) < 0) provs.push(r.k); });
    var name = {}; I.rows.forEach(function (r) { name[r.k] = r.name; });
    var last = {}; I.rows.forEach(function (r) { if (r.per === I.periods[I.periods.length - 1][0]) last[r.k] = r.i; });
    provs.sort(function (a, b) { return (last[b] || 0) - (last[a] || 0); });
    var st = { p: provs[0] };
    function render() {
      pills(gP, provs, st.p, function (k) { return name[k]; }, function (v) { st.p = v; render(); });
      gP.setAttribute("aria-label", tx("prov"));
      var w = plot.clientWidth || 600, nar = w < 600, m = { l: 44, r: 16 + d3.max(provs, function (k) { return H.textW(name[k], nar ? 11 : 12); }), t: 24, b: 30 }, h = nar ? 280 : 320;
      var P = I.periods.map(function (p) { return p[0]; });
      var x = d3.scalePoint().domain(P).range([m.l, w - m.r]).padding(0.3);
      var ys = I.rows.filter(function (r) { return r.i != null; });
      var y = d3.scaleLinear().domain([Math.min(80, d3.min(ys, function (r) { return r.lo; })), d3.max(ys, function (r) { return r.hi; })]).nice().range([h - m.b, m.t]);
      var svg = V.svgEl(plot, w, h);
      svg.append("g").selectAll("line").data(y.ticks(5)).join("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y).attr("y2", y).attr("stroke", RULE);
      svg.append("g").selectAll("text").data(y.ticks(5)).join("text").attr("x", m.l - 6).attr("y", function (v) { return y(v) + 4; }).attr("text-anchor", "end").attr("fill", MUTED).text(function (v) { return H.nf(v); });
      svg.append("g").selectAll("text").data(I.periods).join("text").attr("x", function (p) { return x(p[0]); }).attr("y", h - m.b + 18).attr("text-anchor", "middle").attr("fill", MUTED).text(function (p) { return p[3]; });
      svg.append("text").attr("x", 0).attr("y", 12).attr("fill", MUTED).text(tx("ixT"));
      var labs = [];
      provs.forEach(function (k) {
        var rs = I.rows.filter(function (r) { return r.k === k && r.i != null; }), sel = k === st.p;
        if (sel) svg.append("path").attr("d", d3.area().x(function (r) { return x(r.per); }).y0(function (r) { return y(r.lo); }).y1(function (r) { return y(r.hi); })(rs)).attr("fill", ACC).attr("opacity", 0.15);
        svg.append("path").attr("d", d3.line().x(function (r) { return x(r.per); }).y(function (r) { return y(r.i); })(rs)).attr("fill", "none")
          .attr("stroke", sel ? ACC : "#b8bcbf").attr("stroke-width", sel ? 2.5 : 1.2);
        var lr = rs[rs.length - 1];
        if (lr) labs.push({ x: x(lr.per) + 6, y: y(lr.i) + 4, k: k, sel: sel });
        if (sel) rs.forEach(function (r) { svg.append("circle").attr("cx", x(r.per)).attr("cy", y(r.i)).attr("r", 3.5).attr("fill", ACC); });
      });
      labs.sort(function (a, b) { return a.y - b.y; });                  // end labels: keep 13 px apart
      for (var li = 1; li < labs.length; li++) if (labs[li].y - labs[li - 1].y < 13) labs[li].y = labs[li - 1].y + 13;
      labs.forEach(function (q) { svg.append("text").attr("x", q.x).attr("y", q.y).attr("fill", q.sel ? ACC : MUTED).attr("font-weight", q.sel ? 500 : 400).text(name[q.k]); });
      hit = { x: x, P: P };
      var lr = I.rows.filter(function (r) { return r.k === st.p && r.per === P[P.length - 1]; })[0];
      if (lr && lr.i != null) V.take(fig, fill(tx("takeI"), { p: name[st.p], i: H.nf(lr.i), lo: H.nf(lr.lo), hi: H.nf(lr.hi), n: H.nf(lr.n) }));
      cap(fig, tx("srcI"), tx("noteI"));
      nb.sum.textContent = tx("nums"); nb.tbl.textContent = "";
      row(nb.tbl, [tx("prov"), tx("per"), tx("idx"), "90%", tx("nL")], true);
      I.rows.forEach(function (r) { row(nb.tbl, [r.name, I.periods.filter(function (p) { return p[0] === r.per; })[0][3], r.i == null ? "–" : H.nf(r.i, 1), r.i == null ? "–" : H.nf(r.lo, 1) + " … " + H.nf(r.hi, 1), H.nf(r.n)]); });
    }
    H.hover(plot, function (px) {
      if (!hit) return null;
      var best = null, bd = 1e9; hit.P.forEach(function (p) { var d = Math.abs(hit.x(p) - px); if (d < bd) { bd = d; best = p; } });
      if (bd > 40) return null;
      var r = I.rows.filter(function (q) { return q.k === st.p && q.per === best; })[0]; if (!r || r.i == null) return null;
      var lab = I.periods.filter(function (p) { return p[0] === best; })[0][3];
      return { node: H.card({ h: name[st.p] + " · " + lab, sw: ACC, rows: [[tx("idx"), H.nf(r.i, 1)], ["90%", H.nf(r.lo, 1) + " … " + H.nf(r.hi, 1)], [tx("nL"), H.nf(r.n)]] }) };
    });
    H.onLang(render);
    if (window.ResizeObserver) { var lw = 0; new ResizeObserver(function () { var cw = plot.clientWidth; if (Math.abs(cw - lw) > 40) { lw = cw; render(); } }).observe(plot); }
    return render;
  }

  function lz(k) { return function () { return H.flood[k].apply(null, arguments); }; }   // section 10 lives in housing_flood.js
  function natGeo(g) { var kind = {}; g.features.forEach(function (f) { kind[f.properties.id] = f.properties.kind; }); g.kind = kind; return g; }
  function mount() {
    var jobs = { metro_es: [metroChart, ["metro_study"]], metro_map: [H.m4.metroMap, ["metro_study"]], nat_map: [H.m4.natMap, ["national", "national_geo"]], nat_idx: [natIndex, ["national_index"]],
      flood_map: [lz("map"), ["flood", "wards_hn", "wards_hcm"]], flood_bins: [lz("bins"), ["flood"]], flood_streets: [lz("streets"), ["flood"]], flood_price: [lz("price"), ["flood"]] };
    Object.keys(jobs).forEach(function (name) {
      Array.prototype.forEach.call(document.querySelectorAll('[data-hs="' + name + '"]'), function (fig) {
        var go = function () {
          Promise.all(jobs[name][1].map(function (f) { return H.load(f); })).then(function (r) {
            if (name === "nat_map") r[1] = natGeo(r[1]);
            var fn = jobs[name][0].apply(null, [fig].concat(r)); fn();
          }).catch(function (e) { H.fail(fig, e); });
        };
        if (name === "metro_map" || name === "nat_map" || name === "flood_map") go(); else H.lazy(fig, go);   // the map waits for itself (map3d is lazy)
      });
    });
  }
  H.research = { tx: tx, mset: mset, MS: MS };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount); else mount();
})();
