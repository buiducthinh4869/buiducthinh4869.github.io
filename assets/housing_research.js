/* Housing atlas 4.0, research sections: metro lines (data-hs="metro_es", "metro_map"); shared 3D map helper.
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
      sp_main: "Street-located", sp_all: "All listings", sp_no_live: "Without live scans", sp_alt_bands: "Bands 0–0.5 / 0.5–1.5 km",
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
      noteE: "Event study: the log asking price per m² on band × half-year terms, with fixed effects for ward, former district × half-year, source × half-year and type × area class; half-years are counted from the opening date. Standard errors are clustered by ward, with t and F critical values because the wards are few. The half-year before opening is the base. Half-years three or more years away are pooled. Listings within 2 km of a station of another line are left out. The lines were announced and built years before opening, so prices may have moved before the base half-year. The two lines opened in 2024 coincide with the start of the live mogi.vn scans. The source × half-year terms absorb a shift common to all bands, not a change in the source mix that differs by distance; the sample without the live scans checks this for HCMC line 1, and line 3 cannot be checked this way. The main sample uses street-level locations, which in Hanoi exist mainly in the southern districts; the all-listings sample uses the ward centre for the others. The results are consistent with, not proof of, the size of any price change.",
      nums: "Numbers behind the chart", band: "Band", post: "After opening, average", prep: "Pre-opening test p",
      srcM: "Source: OpenStreetMap stations; rings: distance to the nearest station of the line.",
      noteM: "Rings: 0–1 km and 1–2 km (compared) and 2–4 km (comparison). Listings beyond 4 km are not used. Hover or tap a ring for its listings and estimate. Drag to move; two fingers or + and − to zoom.",
      ringN: "Listings (sample shown)", est: "After opening vs 2–4 km", st: "Station",
      lvl: "Level", lv_p: "Provinces", lv_d: "Districts", yr: "Year", allY: "All years", yrs: "years",
      lgN: "Median asking price per m², adjusted (million VND)", lgNS: "Price per m² (million VND)", few: "Fewer than 5 listings", none: "No listings",
      core: "Hanoi and Ho Chi Minh City: see the sections above", nL: "Listings", vL: "Adjusted median per m²", rawL: "",
      srcN: "Source: listings on batdongsan.com.vn, mogi.vn and alonhadat.com.vn outside Hanoi and the former Ho Chi Minh City, 2019 to 2026; districts: OCHA ROAP via geoBoundaries (2020 release, CC BY 3.0 IGO), province outlines built from them; author's calculations.",
      noteN: "Provinces and districts before the July 2025 merger. Median asking price per m², adjusted for type and area class, in million VND, nominal; one row per listing after removing repeats. Districts are shown for provinces with at least 1,000 listings. Hatched: 1 to 4 listings, no figure shown. Most listings outside the two cities come from archived batdongsan.com.vn pages of 2019 to 2022; from 2023 the data are thin. In 3D, the height is the same figure.",
      takeN: "{y}: the highest adjusted price per m² outside the two cities is in {a} ({va} million VND, {na} listings), the lowest in {b} ({vb} million VND, {nb} listings), among the {k} provinces with at least 30 listings.",
      ixT: "Price index by province (2019–20 = 100)", per: "Period", idx: "Index", prov: "Province",
      takeI: "{p}: the index stands at {i} in 2025–26 (90% interval {lo} to {hi}; {n} listings in 2025–26), against 100 in 2019–20.",
      srcI: "Source: as the map above; author's calculations.",
      noteI: "A regression of the log asking price per m² on period, type, area class and source, with district fixed effects; two-year periods. The 90% bands use the wider of the district-clustered and the robust standard error, with t critical values, because the districts are few. Shown only for provinces with at least 30 listings in 2019–20 and in 2025–26. The last periods rest on few listings, so the bands are wide."
    },
    vi: {
      fail: "Không tải được dữ liệu cho hình này.", load: "Đang tải bản đồ…", nogl: "Trình duyệt này không vẽ được bản đồ 3D (WebGL đang tắt).",
      view: "Kiểu xem", turn: "Xoay", line: "Tuyến", spec: "Mẫu",
      sp_main: "Định vị theo đường", sp_all: "Mọi tin", sp_no_live: "Không có tin đọc trực tiếp", sp_alt_bands: "Vành 0–0,5 / 0,5–1,5 km",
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
      noteE: "Nghiên cứu sự kiện: hồi quy log giá rao mỗi m² theo các biến vành × nửa năm, với hiệu ứng cố định phường, quận cũ × nửa năm, nguồn × nửa năm và loại nhà × nhóm diện tích; nửa năm tính từ ngày khai trương. Sai số chuẩn gộp theo phường, dùng giá trị tới hạn t và F vì số phường ít. Nửa năm trước khai trương là mốc. Các nửa năm cách từ ba năm trở lên được gộp. Bỏ các tin cách ga của tuyến khác dưới 2 km. Các tuyến được công bố và xây nhiều năm trước khi khai trương, nên giá có thể đã thay đổi trước nửa năm mốc. Hai tuyến khai trương năm 2024 trùng lúc bắt đầu các lần đọc trực tiếp mogi.vn. Biến nguồn × nửa năm hấp thụ thay đổi chung cho mọi vành, không hấp thụ thay đổi cơ cấu nguồn khác nhau theo khoảng cách; mẫu không có tin đọc trực tiếp kiểm tra điều này cho tuyến số 1 TP.HCM, còn tuyến 3 không kiểm tra được theo cách này. Mẫu chính dùng vị trí theo đường, ở Hà Nội chủ yếu có ở các quận phía nam; mẫu mọi tin dùng điểm tâm phường cho các tin còn lại. Kết quả phù hợp với, chứ không chứng minh, độ lớn của một thay đổi giá.",
      nums: "Số liệu của biểu đồ", band: "Vành", post: "Sau khai trương, trung bình", prep: "Kiểm định trước khai trương, p",
      srcM: "Nguồn: ga từ OpenStreetMap; vành: khoảng cách tới ga gần nhất của tuyến.",
      noteM: "Vành: 0–1 km và 1–2 km (được so sánh) và 2–4 km (nhóm so sánh). Không dùng tin xa hơn 4 km. Di chuột hoặc chạm vào một vành để xem số tin và ước lượng. Kéo để di chuyển; dùng hai ngón tay hoặc nút + và − để thu phóng.",
      ringN: "Số tin (mẫu đang xem)", est: "Sau khai trương so với 2–4 km", st: "Ga",
      lvl: "Cấp", lv_p: "Tỉnh", lv_d: "Huyện", yr: "Năm", allY: "Mọi năm", yrs: "năm",
      lgN: "Giá rao trung vị mỗi m², đã điều chỉnh (triệu đồng)", lgNS: "Giá mỗi m² (triệu đồng)", few: "Dưới 5 tin", none: "Không có tin",
      core: "Hà Nội và TP.HCM: xem các mục ở trên", nL: "Số tin", vL: "Trung vị điều chỉnh mỗi m²", rawL: "",
      srcN: "Nguồn: tin rao trên batdongsan.com.vn, mogi.vn và alonhadat.com.vn ngoài Hà Nội và TP.HCM cũ, 2019 đến 2026; huyện: OCHA ROAP qua geoBoundaries (bản 2020, CC BY 3.0 IGO), đường biên tỉnh dựng từ các huyện; tác giả tính toán.",
      noteN: "Tỉnh và huyện trước khi sáp nhập tháng 7/2025. Giá rao trung vị mỗi m², đã điều chỉnh theo loại nhà và nhóm diện tích, triệu đồng, danh nghĩa; mỗi tin một dòng sau khi bỏ tin lặp. Bản đồ huyện chỉ có ở các tỉnh có từ 1.000 tin. Gạch chéo: 1 đến 4 tin, không hiện số. Phần lớn tin ngoài hai thành phố đến từ các trang lưu trữ batdongsan.com.vn 2019 đến 2022; từ 2023 dữ liệu mỏng. Ở bản 3D, chiều cao cũng là con số này.",
      takeN: "{y}: ngoài hai thành phố, giá mỗi m² đã điều chỉnh cao nhất ở {a} ({va} triệu đồng, {na} tin), thấp nhất ở {b} ({vb} triệu đồng, {nb} tin), trong {k} tỉnh có từ 30 tin.",
      ixT: "Chỉ số giá theo tỉnh (2019–20 = 100)", per: "Kỳ", idx: "Chỉ số", prov: "Tỉnh",
      takeI: "{p}: chỉ số ở mức {i} trong 2025–26 (khoảng 90%: {lo} đến {hi}; {n} tin trong 2025–26), so với 100 ở 2019–20.",
      srcI: "Nguồn: như bản đồ trên; tác giả tính toán.",
      noteI: "Hồi quy log giá rao mỗi m² theo kỳ, loại nhà, nhóm diện tích và nguồn, với hiệu ứng cố định huyện; mỗi kỳ hai năm. Dải 90% dùng sai số chuẩn lớn hơn giữa sai số gộp theo huyện và sai số vững, với giá trị tới hạn t, vì số huyện ít. Chỉ hiện các tỉnh có từ 30 tin ở 2019–20 và ở 2025–26. Các kỳ cuối dựa trên ít tin nên dải mờ rộng."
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
    var nb = V.numsBox(plot), msg = H.el("p", "hs-metro-msg"); plot.parentNode.insertBefore(msg, plot);
    if (!MS.line) MS.line = D.lines[0].id;
    var hit = null, w = 0;
    function render() {
      var L = D.lines.filter(function (l) { return l.id === MS.line; })[0], S = L.specs[MS.spec];
      pills(gL, D.lines.map(function (l) { return l.id; }), MS.line, function (id) { return lineName(D.lines.filter(function (l) { return l.id === id; })[0]); }, function (v) { mset({ line: v }); });
      pills(gS, ["main", "all", "no_live", "alt_bands"], MS.spec, function (s) { return tx("sp_" + s); }, function (v) { mset({ spec: v }); });
      gL.setAttribute("aria-label", tx("line")); gS.setAttribute("aria-label", tx("spec"));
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

  function metroMap(fig, D) {
    var bar = H.el("div", "hs-bar"), plot = fig.querySelector(".hs-plot"); fig.insertBefore(bar, plot);
    var all = []; D.lines.forEach(function (l) { l.stations.forEach(function (s) { all.push(s); }); });
    function boxOf(L) {
      var xs = L.stations.map(function (s) { return s[2]; }), ys = L.stations.map(function (s) { return s[1]; });
      return [[d3.min(xs) - 0.04, d3.min(ys) - 0.035], [d3.max(xs) + 0.04, d3.max(ys) + 0.035]];
    }
    if (!MS.line) MS.line = D.lines[0].id;
    var cur = function () { return D.lines.filter(function (l) { return l.id === MS.line; })[0]; };
    var M3 = H.map3d(fig, bar, { bounds: boxOf(cur()), bearing: -20 });
    cap(fig, tx("srcM"), tx("noteM"));
    H.onLang(function () { cap(fig, tx("srcM"), tx("noteM")); });
    M3.ready.then(function (map) {
      var HGT = { near: 420, mid: 220, ctrl: 60 }, COL = { near: ACC, mid: MID, ctrl: "#d9dcd6" };
      map.addSource("mr", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addSource("ml", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addSource("ms", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      var before = H.mapBase.firstSymbol(map);
      map.addLayer({ id: "mr-3d", type: "fill-extrusion", source: "mr", paint: { "fill-extrusion-color": ["get", "col"], "fill-extrusion-height": ["get", "h"], "fill-extrusion-opacity": 0.55 } }, before);
      map.addLayer({ id: "ml-line", type: "line", source: "ml", paint: { "line-color": INK, "line-width": 2.5 } });
      map.addLayer({ id: "ms-pt", type: "circle", source: "ms", paint: { "circle-radius": 4.5, "circle-color": "#fff", "circle-stroke-color": INK, "circle-stroke-width": 2 } });
      map.addLayer({ id: "ms-lbl", type: "symbol", source: "ms", minzoom: 11.5, layout: { "text-field": ["get", "name"], "text-size": 11, "text-offset": [0, 1.1], "text-anchor": "top", "text-font": ["Noto Sans Regular"] },
        paint: { "text-color": INK, "text-halo-color": "rgba(250,249,245,0.9)", "text-halo-width": 1.2 } });
      function draw(fit) {
        var L = cur(), order = ["ctrl", "mid", "near"];
        var feats = L.rings.features.slice().sort(function (a, b) { return order.indexOf(a.properties.band) - order.indexOf(b.properties.band); }).map(function (f, i) {
          return { type: "Feature", id: i, geometry: f.geometry, properties: { band: f.properties.band, km: f.properties.km, col: COL[f.properties.band], h: HGT[f.properties.band] } };
        });
        map.getSource("mr").setData({ type: "FeatureCollection", features: feats });
        map.getSource("ml").setData({ type: "Feature", geometry: { type: "LineString", coordinates: L.stations.map(function (s) { return [s[2], s[1]]; }) }, properties: {} });
        map.getSource("ms").setData({ type: "FeatureCollection", features: L.stations.map(function (s) { return { type: "Feature", geometry: { type: "Point", coordinates: [s[2], s[1]] }, properties: { name: s[0] } }; }) });
        if (fit) map.fitBounds(boxOf(L), { padding: 24, duration: H.reduced() ? 0 : 700, pitch: M3.st.v === "3d" ? 55 : 0, bearing: M3.st.v === "3d" ? M3.st.th : 0 });
      }
      draw(false);
      var last = MS.line;
      MS.subs.push(function () { draw(MS.line !== last); last = MS.line; });
      function card(f) {
        var L = cur(), S = L.specs[MS.spec], b = f.properties.band, rows = [];
        if (S && !S.status && MS.spec !== "alt_bands") {
          rows.push([tx("ringN"), H.nf(b === "ctrl" ? S.n_ctrl : (S.bands[b] || {}).n)]);
          if (S.bands[b]) rows.push([tx("est"), pct(S.bands[b].pct, 1) + " (" + pct(S.bands[b].lo, 1) + " … " + pct(S.bands[b].hi, 1) + ")"]);
          if (S.bands[b] && S.bands[b].pre_p != null) rows.push([tx("preP"), pv(S.bands[b].pre_p)]);
        }
        return H.card({ h: lineName(L) + " · " + bandLab(b, MS.spec === "alt_bands" ? "main" : MS.spec), sw: COL[b], rows: rows });
      }
      function at(pt) {
        var s = map.queryRenderedFeatures(pt, { layers: ["ms-pt"] });
        if (s.length) {
          var so = cur().stations.filter(function (q) { return q[0] === s[0].properties.name; })[0] || [];
          var nv = function (k) { return k == null ? tx("few5") : H.nf(k); };
          return H.card({ h: tx("st") + ": " + s[0].properties.name, sw: INK, rows: so.length > 3 ? [[tx("stS"), nv(so[3])], [tx("stA"), nv(so[4])]] : [] });
        }
        var r = map.queryRenderedFeatures(pt, { layers: ["mr-3d"] });
        if (!r.length) return null;
        r.sort(function (a, b) { return a.properties.km - b.properties.km; });
        return card(r[0]);
      }
      map.on("mousemove", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); map.getCanvas().style.cursor = n ? "pointer" : ""; });
      map.on("mouseout", function () { H.tip.hide(); });
      map.on("click", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); });
    }).catch(function (e) { if (e && e.message !== "webgl") H.fail(fig, e); });
    return function () { };
  }


  // ------------------------------------------------------------------ nationwide: 3D map of provinces / districts, province index
  function natMap(fig, N, G) {
    var bar = H.el("div", "hs-bar"), gL = H.el("div", "se-seg"), gY = H.el("div", "se-seg"), plot = fig.querySelector(".hs-plot");
    bar.appendChild(gL); bar.appendChild(gY); fig.insertBefore(bar, plot);
    var st = { l: "p", y: "all" }, legend = H.el("div", "hs-mlegend");
    var M3 = H.map3d(fig, bar, { bounds: [[102.1, 8.4], [109.6, 23.4]], bearing: -10, pitch: 50 });
    plot.appendChild(legend);
    function rec(id) { return G.kind[id] === "d" ? N.dist[id] : N.prov[id]; }
    function cell(id) { var r = rec(id); return r ? r.v[st.y] || null : null; }
    function vals() {
      var v = [];
      Object.keys(st.l === "p" ? N.prov : N.dist).forEach(function (k) { var c = (st.l === "p" ? N.prov : N.dist)[k].v[st.y]; if (c && c[0] != null) v.push(c[0]); });
      return v.sort(d3.ascending);
    }
    function breaks() { var v = vals(), k = H.RAMP.length; return d3.range(1, k).map(function (i) { return d3.quantile(v, i / k); }); }
    function paintBar() {
      pills(gL, ["p", "d"], st.l, function (v) { return tx("lv_" + v); }, function (v) { st.l = v; update(); });
      pills(gY, ["all"].concat(N.years.map(String)), st.y, function (v) { return v === "all" ? tx("allY") : v; }, function (v) { st.y = v; update(); });
      gL.setAttribute("aria-label", tx("lvl")); gY.setAttribute("aria-label", tx("yr"));
      cap(fig, tx("srcN"), tx("noteN"));
    }
    function drawLegend(b) {
      legend.textContent = ""; var nar = plot.clientWidth < 600;
      legend.appendChild(H.el("div", "hs-lg-t", nar ? tx("lgNS") : tx("lgN")));
      var row = H.el("div", "hs-lg-ramp"); H.RAMP.forEach(function (c) { var s = H.el("span", "hs-lg-sw"); s.style.background = c; row.appendChild(s); }); legend.appendChild(row);
      var ticks = H.el("div", "hs-lg-ticks");
      b.forEach(function (t, i) { if (nar && i % 2) return; var s = H.el("span", null, H.nf(t, t < 10 ? 1 : 0)); s.style.left = ((i + 1) / H.RAMP.length * 100) + "%"; ticks.appendChild(s); });
      legend.appendChild(ticks);
      var fw = H.el("div", "hs-lg-few"); fw.appendChild(H.el("span", "hs-lg-hatch")); fw.appendChild(H.el("span", null, tx("few"))); legend.appendChild(fw);
    }
    function take() {
      var arr = [];
      Object.keys(N.prov).forEach(function (k) { var c = N.prov[k].v[st.y]; if (c && c[0] != null && c[1] >= 30) arr.push([k, c]); });
      if (arr.length < 2) { V.take(fig, ""); return; }
      arr.sort(function (a, b) { return b[1][0] - a[1][0]; });
      var hi = arr[0], lo = arr[arr.length - 1];
      V.take(fig, fill(tx("takeN"), { y: st.y === "all" ? "2019–2026" : st.y, a: N.prov[hi[0]].name, va: H.nf(hi[1][0], 1), na: H.nf(hi[1][1]),
        b: N.prov[lo[0]].name, vb: H.nf(lo[1][0], 1), nb: H.nf(lo[1][1]), k: arr.length }));
    }
    var map = null, MAXV = 1;
    function update() {
      paintBar(); take();
      var b = breaks(); drawLegend(b);
      if (!map) return;
      var all = vals(); MAXV = all.length ? all[all.length - 1] : 1;
      G.features.forEach(function (f, i) {
        var id = f.properties.id, c = (f.properties.kind === st.l) ? cell(id) : null, v = c && c[0] != null ? c[0] : null;
        var k = v == null ? -1 : d3.bisectRight(b, v);
        map.setFeatureState({ source: "nat", id: i }, { on: f.properties.kind === st.l ? 1 : 0, k: k, few: c && c[0] == null && c[1] > 0 ? 1 : 0, h: v == null ? 0 : v / MAXV });
      });
    }
    paintBar(); take(); drawLegend(breaks()); H.onLang(function () { paintBar(); take(); drawLegend(breaks()); });
    M3.ready.then(function (m) {
      map = m; H.mapBase.hatch(map);
      var gj = { type: "FeatureCollection", features: G.features.map(function (f, i) { return { type: "Feature", id: i, geometry: f.geometry, properties: f.properties }; }) };
      map.addSource("nat", { type: "geojson", data: gj });
      var before = H.mapBase.firstSymbol(map), col = ["match", ["coalesce", ["feature-state", "k"], -1]];
      H.RAMP.forEach(function (c, i) { col.push(i, c); }); col.push("#e9e7e0");
      var on = ["==", ["coalesce", ["feature-state", "on"], 0], 1];
      map.addLayer({ id: "nat-fill", type: "fill", source: "nat", paint: { "fill-color": ["case", ["get", "core"], "#d9d6cc", col],
        "fill-opacity": ["case", on, 0.85, 0] } }, before);
      map.addLayer({ id: "nat-few", type: "fill", source: "nat", paint: { "fill-pattern": "hs-hatch", "fill-opacity": ["case", ["all", on, ["==", ["coalesce", ["feature-state", "few"], 0], 1]], 1, 0] } }, before);
      map.addLayer({ id: "nat-line", type: "line", source: "nat", paint: { "line-color": "#ffffff", "line-width": 0.6, "line-opacity": ["case", on, 0.9, 0] } }, before);
      map.addLayer({ id: "nat-pline", type: "line", source: "nat", filter: ["==", ["get", "kind"], "p"], paint: { "line-color": "#9a968c", "line-width": 0.7,
        "line-opacity": ["case", on, 0, 0.8] } }, before);
      map.addLayer({ id: "nat-3d", type: "fill-extrusion", source: "nat", paint: { "fill-extrusion-color": col,
        "fill-extrusion-height": ["*", ["coalesce", ["feature-state", "h"], 0], 90000], "fill-extrusion-opacity": 0.9 } }, before);
      function vis(v) { map.setLayoutProperty("nat-3d", "visibility", v === "3d" ? "visible" : "none"); }
      vis(M3.st.v); M3.onView = vis;
      update();
      function at(pt) {
        var fs = map.queryRenderedFeatures(pt, { layers: ["nat-3d", "nat-fill"] }).filter(function (f) { return f.properties.kind === st.l || (st.l === "p" && f.properties.core); });
        if (!fs.length) return null;
        var p = fs[0].properties;
        if (p.core === true || p.core === "true") return H.card({ h: p.name, rows: [], m: [tx("core")] });
        var c = cell(p.id), r = rec(p.id), nm = r ? r.name : p.name;
        if (st.l === "d" && r && N.prov[r.p]) nm += ", " + N.prov[r.p].name;
        var rows = [[tx("nL"), H.nf(c ? c[1] : 0)]];
        if (c && c[0] != null) rows.unshift([tx("vL"), H.nf(c[0], 1) + (H.lang() === "vi" ? " triệu đồng" : " million VND")]);
        return H.card({ h: nm + " · " + (st.y === "all" ? tx("allY") : st.y), rows: rows, m: c && c[0] == null && c[1] > 0 ? [tx("few")] : (!c ? [tx("none")] : []) });
      }
      map.on("mousemove", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); map.getCanvas().style.cursor = n ? "pointer" : ""; });
      map.on("mouseout", function () { H.tip.hide(); });
      map.on("click", function (e) { var n = at(e.point); if (n) H.tip.show(e.originalEvent.clientX, e.originalEvent.clientY, n); else H.tip.hide(); });
    }).catch(function (e) { if (e && e.message !== "webgl") H.fail(fig, e); });
    return function () { };
  }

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

  // ------------------------------------------------------------------ flood exposure (descriptive; data-hs flood_map, flood_bins, flood_streets, flood_price)
  var FX = {
    en: {
      city: "City", layer: "Layer", from: "From", to: "To",
      ly_elev: "Ground elevation", ly_river_base: "River flood, baseline", ly_river_2050: "River flood, 2050", ly_coast_base: "Coastal flood, baseline", ly_coast_2050: "Coastal flood, 2050",
      lgE: "Ground elevation, ward median (m above the EGM2008 geoid, close to mean sea level)", lgD: "Modelled flood depth, 1-in-100-year event, ward mean (m)", lgS: "metres", noFl: "no modelled flooding",
      hgt: "Height: the mapped value.",
      wElev: "Ground elevation (median)", wDepth: "Flood depth (mean over 1 km cells)", wShare: "Share of 1 km cells flooded", wPrice: "Median asking price per m²", wN: "Listings, 2024 to 2026", fewP: "fewer than 5 listings",
      srcF: "Source: elevation from FABDEM V1-2 (Hawker et al. 2022; University of Bristol; CC BY-NC-SA 4.0; FABDEM is produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved); flood depth from WRI Aqueduct Floods V2 (Ward et al. 2020; CC BY 4.0); ward boundaries after July 2025 (vietnamese-provinces-database, MIT); listing counts as section 1; author's calculations.",
      noteF: "Elevation: the median of the 30 m FABDEM cells inside each ward, in metres above the EGM2008 geoid, which lies close to mean sea level; the vertical error of FABDEM is of the order of metres, so the colours compare places rather than mark flood levels. Flood depth: the Aqueduct inundation depth for a 1-in-100-year flood, averaged over the 1 km cells that touch the ward, dry cells included; it ignores dikes, drains and other protection, so it shows exposure, not expected damage. Baseline: historical climate (river: 1960–1999; coast: without land subsidence). 2050: the RCP 4.5 scenario (river: median of five climate models; coast: median sea-level rise, with land subsidence). Hover or tap a ward for the numbers.",
      binT: "Share of listings by ground elevation", bin: "Elevation", yr: "Year", sh: "Share", nL: "Listings", tot: "Listings in the year",
      bl: { "<1": "below 1 m", "1-2": "1–2 m", "2-5": "2–5 m", ">5": "above 5 m" },
      takeB: "{c}, {a} to {b}: {p5} of listings stand on ground below 5 m above the geoid, and {p2} below 2 m ({n} listings). The bins compare places; they do not mark flood levels.",
      srcB: "Source: listings on batdongsan.com.vn, mogi.vn and alonhadat.com.vn, 2019 to 2026, one row per listing after removing repeats; FABDEM V1-2 (CC BY-NC-SA 4.0); author's calculations.",
      noteB: "Elevation of each listing: the median FABDEM elevation along its street within its ward when the listing is placed on a street ({s} of listings), else the ward median. Metres above the EGM2008 geoid, close to mean sea level; the vertical error of FABDEM is of the order of metres. Bins holding 1 to 4 listings are not drawn, and shares are taken over the bins shown. The figures describe where listed homes stand; they say nothing about prices.",
      stT: "Listings on a flood-list street, by former district", dist: "Former district", shF: "Share on a flood street", nF: "Listings on a flood street",
      srcS: "Source: flood points of the HCMC traffic police (Tuổi Trẻ, 6 Oct 2026) and tidal-flooding streets of the HCMC Department of Construction (Tuổi Trẻ, 20 Nov 2025); OpenStreetMap streets; listings as above; author's calculations.",
      noteS: "A listing counts when its street matches a street of the two lists in the same place: the ward named in the list, else the former district where the street meets the cross streets named in the list, else the only former district where the name occurs. {l} of the {k} street rows of the former city are located this way; the others take no part. The lists name a stretch, not a whole street, and some listing addresses are missed, so the share is approximate. The lists change from year to year. Districts with at least 100 listings.",
      peT: "Median asking price per m² by elevation bin", peN: "Correlation only, not an estimate of the effect of flooding."
    },
    vi: {
      city: "Thành phố", layer: "Lớp", from: "Từ", to: "Đến",
      ly_elev: "Độ cao mặt đất", ly_river_base: "Ngập sông, mốc lịch sử", ly_river_2050: "Ngập sông, 2050", ly_coast_base: "Ngập ven biển, mốc lịch sử", ly_coast_2050: "Ngập ven biển, 2050",
      lgE: "Độ cao mặt đất, trung vị phường (m trên geoid EGM2008, gần mực nước biển trung bình)", lgD: "Độ sâu ngập mô phỏng, trận lũ 100 năm một lần, trung bình phường (m)", lgS: "mét", noFl: "không ngập theo mô phỏng",
      hgt: "Chiều cao: giá trị trên bản đồ.",
      wElev: "Độ cao mặt đất (trung vị)", wDepth: "Độ sâu ngập (trung bình các ô 1 km)", wShare: "Tỷ lệ ô 1 km bị ngập", wPrice: "Giá rao trung vị mỗi m²", wN: "Số tin, 2024 đến 2026", fewP: "dưới 5 tin",
      srcF: "Nguồn: độ cao từ FABDEM V1-2 (Hawker và cộng sự 2022; Đại học Bristol; CC BY-NC-SA 4.0; FABDEM được xây dựng từ Copernicus WorldDEM-30 © DLR e.V. 2010-2014 và © Airbus Defence and Space GmbH 2014-2018, cung cấp theo chương trình COPERNICUS của Liên minh châu Âu và ESA; bảo lưu mọi quyền); độ sâu ngập từ WRI Aqueduct Floods V2 (Ward và cộng sự 2020; CC BY 4.0); ranh giới phường sau tháng 7/2025 (vietnamese-provinces-database, giấy phép MIT); số tin rao như mục 1; tác giả tính toán.",
      noteF: "Độ cao: trung vị các ô FABDEM 30 m trong mỗi phường, tính bằng mét trên geoid EGM2008, gần với mực nước biển trung bình; sai số theo chiều đứng của FABDEM ở mức vài mét, nên màu dùng để so sánh các nơi, không đánh dấu mức ngập. Độ sâu ngập: độ sâu ngập Aqueduct của trận lũ 100 năm một lần, lấy trung bình trên các ô 1 km chạm vào phường, kể cả ô khô; số liệu không tính đê, cống và các công trình bảo vệ khác, nên chỉ cho biết mức phơi nhiễm, không phải thiệt hại dự kiến. Mốc lịch sử: khí hậu quá khứ (ngập sông: 1960–1999; ven biển: không tính sụt lún đất). Năm 2050: kịch bản RCP 4.5 (ngập sông: trung vị năm mô hình khí hậu; ven biển: mực nước biển dâng trung vị, có tính sụt lún đất). Di chuột hoặc chạm vào một phường để xem số liệu.",
      binT: "Tỷ trọng tin theo độ cao mặt đất", bin: "Độ cao", yr: "Năm", sh: "Tỷ trọng", nL: "Số tin", tot: "Số tin trong năm",
      bl: { "<1": "dưới 1 m", "1-2": "1–2 m", "2-5": "2–5 m", ">5": "trên 5 m" },
      takeB: "{c}, {a} đến {b}: {p5} số tin nằm trên nền đất thấp hơn 5 m so với geoid, và {p2} thấp hơn 2 m ({n} tin). Các nhóm dùng để so sánh các nơi; chúng không đánh dấu mức ngập.",
      srcB: "Nguồn: tin rao trên batdongsan.com.vn, mogi.vn và alonhadat.com.vn, 2019 đến 2026, mỗi tin một dòng sau khi bỏ tin lặp; FABDEM V1-2 (CC BY-NC-SA 4.0); tác giả tính toán.",
      noteB: "Độ cao của mỗi tin: trung vị độ cao FABDEM dọc con đường của tin trong phường khi tin gắn với một con đường ({s} số tin), nếu không thì lấy trung vị của phường. Mét trên geoid EGM2008, gần mực nước biển trung bình; sai số theo chiều đứng của FABDEM ở mức vài mét. Không vẽ các nhóm có 1 đến 4 tin, và tỷ trọng tính trên các nhóm được vẽ. Số liệu mô tả nơi các căn nhà được rao; không nói gì về giá.",
      stT: "Tin trên đường trong danh sách ngập, theo quận cũ", dist: "Quận cũ", shF: "Tỷ trọng trên đường ngập", nF: "Số tin trên đường ngập",
      srcS: "Nguồn: các điểm ngập của CSGT TP.HCM (Tuổi Trẻ, 6/10/2026) và các tuyến ngập do triều của Sở Xây dựng TP.HCM (Tuổi Trẻ, 20/11/2025); đường từ OpenStreetMap; tin rao như trên; tác giả tính toán.",
      noteS: "Một tin được tính khi đường của tin trùng với một tuyến trong hai danh sách ở cùng nơi: phường ghi trong danh sách; nếu không có thì quận cũ nơi con đường gặp các đường cắt ngang được nêu; nếu không thì quận cũ duy nhất có tên đường đó. {l} trong {k} dòng tuyến đường của thành phố cũ xác định được vị trí theo cách này; các dòng còn lại không được dùng. Danh sách chỉ nêu một đoạn, không phải cả con đường, và một số địa chỉ tin bị bỏ sót, nên tỷ trọng là gần đúng. Danh sách thay đổi theo từng năm. Các quận có từ 100 tin.",
      peT: "Giá rao trung vị mỗi m² theo nhóm độ cao", peN: "Chỉ là tương quan, không phải ước lượng tác động của ngập."
    }
  };
  Object.keys(FX).forEach(function (l) { Object.keys(FX[l]).forEach(function (k) { TX[l]["fl_" + k] = FX[l][k]; }); });
  function fx(k) { return tx("fl_" + k); }
  var BLUE = ["#eaf1f4", "#c9dde6", "#9fc2d3", "#74a3bd", "#4a83a5", "#2a6389", "#14456a"], BINS = ["<1", "1-2", "2-5", ">5"];
  var BINC = { "<1": "#14456a", "1-2": "#4a83a5", "2-5": "#9fc2d3", ">5": "#dfe8eb" };
  function floodMap(fig, F, WH, WC) {
    var bar = H.el("div", "hs-bar"), gC = H.el("div", "se-seg"), gL = H.el("div", "se-seg"), plot = fig.querySelector(".hs-plot");
    bar.appendChild(gC); bar.appendChild(gL); fig.insertBefore(bar, plot);
    var W = { hn: WH, hcm: WC }, st = { c: "hcm", l: "elev" }, legend = H.el("div", "hs-mlegend");
    function bbox(g) { var b = [180, 90, -180, -90]; g.features.forEach(function (f) { var c = f.properties.c; if (c) { b[0] = Math.min(b[0], c[0]); b[1] = Math.min(b[1], c[1]); b[2] = Math.max(b[2], c[0]); b[3] = Math.max(b[3], c[1]); } }); return [[b[0] - 0.03, b[1] - 0.03], [b[2] + 0.03, b[3] + 0.03]]; }
    var M3 = H.map3d(fig, bar, { bounds: bbox(W[st.c]), bearing: -15, pitch: 50 });
    plot.appendChild(legend);
    var LAY = { hn: ["elev", "river_base", "river_2050"], hcm: ["elev", "river_base", "river_2050", "coast_base", "coast_2050"] }, IX = { elev: 0, coast_base: 1, coast_2050: 2, river_base: 3, river_2050: 4 };
    var EB = [2, 3, 5, 8, 12, 20], DB = [0.05, 0.1, 0.25, 0.5, 1, 2];
    function val(code) { var r = F.wards[st.c][code]; return r ? r[IX[st.l]] : null; }
    function cls(v) {
      if (v == null) return -1;
      if (st.l === "elev") return BLUE.length - 1 - d3.bisectRight(EB, v);
      return v < 0.005 ? -2 : d3.bisectRight(DB, v);
    }
    function paint() {
      pills(gC, ["hn", "hcm"], st.c, H.city, function (v) { var ch = v !== st.c; st.c = v; if (LAY[v].indexOf(st.l) < 0) st.l = "elev"; paint(); if (ch) draw(true); });
      pills(gL, LAY[st.c], st.l, function (v) { return fx("ly_" + v); }, function (v) { st.l = v; paint(); draw(false); });
      gC.setAttribute("aria-label", fx("city")); gL.setAttribute("aria-label", fx("layer"));
      cap(fig, fx("srcF"), fx("noteF") + " " + fx("hgt"));
      legend.textContent = ""; var el = st.l === "elev", br = el ? EB : DB;
      legend.appendChild(H.el("div", "hs-lg-t", el ? fx("lgE") : fx("lgD")));
      var rw = H.el("div", "hs-lg-ramp"); (el ? BLUE.slice().reverse() : BLUE).forEach(function (c) { var s = H.el("span", "hs-lg-sw"); s.style.background = c; rw.appendChild(s); }); legend.appendChild(rw);
      var tk = H.el("div", "hs-lg-ticks"); br.forEach(function (t, i) { var s = H.el("span", null, H.nf(t, t < 1 ? 2 : 0)); s.style.left = ((i + 1) / BLUE.length * 100) + "%"; tk.appendChild(s); }); legend.appendChild(tk);
      if (!el) { var fw = H.el("div", "hs-lg-few"), sw = H.el("span", "hs-lg-sw"); sw.style.cssText = "display:inline-block;width:0.9rem;height:0.65rem;background:#efeee9;border:1px solid #d6d3c9;margin-right:0.35rem"; fw.appendChild(sw); fw.appendChild(H.el("span", null, fx("noFl"))); legend.appendChild(fw); }
    }
    var map = null;
    function draw(fit) {
      if (!map) return;
      var g = W[st.c], mx = d3.max(g.features, function (f) { return Math.max(0, val(f.properties.code) || 0); }) || 1;
      map.getSource("fw").setData({ type: "FeatureCollection", features: g.features.map(function (f, i) {
        var v = val(f.properties.code), p = f.properties;
        return { type: "Feature", id: i, geometry: f.geometry, properties: { code: p.code, name: p.name, k: cls(v), h: v > 0 ? v / mx * 2500 : 0 } };
      }) });
      if (fit) map.fitBounds(bbox(g), { padding: 20, duration: H.reduced() ? 0 : 600, pitch: M3.st.v === "3d" ? 50 : 0, bearing: M3.st.v === "3d" ? M3.st.th : 0 });
    }
    paint(); H.onLang(paint);
    M3.ready.then(function (m) {
      map = m;
      map.addSource("fw", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      var col = ["match", ["get", "k"], -2, "#efeee9", -1, "#e2e0d8"]; BLUE.forEach(function (c, i) { col.push(i, c); }); col.push("#e2e0d8");
      var before = H.mapBase.firstSymbol(map);
      map.addLayer({ id: "fw-fill", type: "fill", source: "fw", paint: { "fill-color": col, "fill-opacity": 0.88 } }, before);
      map.addLayer({ id: "fw-line", type: "line", source: "fw", paint: { "line-color": "#ffffff", "line-width": 0.5, "line-opacity": 0.8 } }, before);
      map.addLayer({ id: "fw-3d", type: "fill-extrusion", source: "fw", paint: { "fill-extrusion-color": col, "fill-extrusion-height": ["get", "h"], "fill-extrusion-opacity": 0.9 } }, before);
      function vis(v) { map.setLayoutProperty("fw-3d", "visibility", v === "3d" ? "visible" : "none"); }
      vis(M3.st.v); M3.onView = vis;
      draw(false);
      function at(pt) {
        var fs = map.queryRenderedFeatures(pt, { layers: ["fw-3d", "fw-fill"] });
        if (!fs.length) return null;
        var code = fs[0].properties.code, w = W[st.c].features.filter(function (f) { return f.properties.code === code; })[0];
        if (!w) return null;
        var p = w.properties, r = F.wards[st.c][code] || [], rows = [];
        rows.push([fx("wElev"), r[0] == null ? "–" : H.nf(r[0], 1) + " m"]);
        if (st.l !== "elev") {
          rows.push([fx("wDepth"), r[IX[st.l]] == null ? "–" : (r[IX[st.l]] < 0.005 ? fx("noFl") : H.nf(r[IX[st.l]], 2) + " m")]);
          if (r[IX[st.l] + 4] != null) rows.push([fx("wShare"), H.pct(r[IX[st.l] + 4])]);
        }
        rows.push([fx("wN"), p.n > 0 && p.n < 5 ? fx("fewP") : H.nf(p.n || 0)]);
        return H.card({ h: p.name + " · " + fx("ly_" + st.l), rows: rows });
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
      ys.forEach(function (yr) { var c = B[String(yr)]; n += c.b[">5"] || c.b["2-5"] ? c.n : 0;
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
    H.onLang(render); window.addEventListener("resize", function () { render(); });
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
    H.onLang(render); window.addEventListener("resize", function () { render(); });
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
  function natGeo(g) { var kind = {}; g.features.forEach(function (f) { kind[f.properties.id] = f.properties.kind; }); g.kind = kind; return g; }
  function mount() {
    var jobs = { metro_es: [metroChart, ["metro_study"]], metro_map: [metroMap, ["metro_study"]], nat_map: [natMap, ["national", "national_geo"]], nat_idx: [natIndex, ["national_index"]],
      flood_map: [floodMap, ["flood", "wards_hn", "wards_hcm"]], flood_bins: [floodBins, ["flood"]], flood_streets: [floodStreets, ["flood"]], flood_price: [floodPrice, ["flood"]] };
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
  H.research = { tx: tx, mset: mset };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount); else mount();
})();
