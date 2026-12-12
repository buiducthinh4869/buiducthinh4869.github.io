/* Housing atlas 4.0, section 8: "Value a home" (figure data-hs="tool4"), laid out as the version 1 tool.
   Left: the form in four groups (where, the home, street access, asking price), every field the model reads visible.
   Right (sticky from 1000px): fair value, 90% range bar, the asking price against similar listings, the location
   used, a plain accuracy line, a small map and a table of five similar listings with their distance.
   Model: model_v4.json evaluated by housing_gbm.js (window.HousingGBM); tool_v4.json (wards, streets, distances,
   calibrated ranges); accuracy_v4.json; comps_v1.json (listings of the version 1 scan, 15 Oct 2026, as published in
   version 1: no URL, ID, title or seller; coordinates rounded to 0.01 degree); wards_<c>.json (ward centres, former
   district names). Needs housing_core.js, housing_v4.js (H.v4), housing_toolmap.js (H.toolMap) and d3.
   All DOM text is set with textContent; texts in TX (en, vi); everything re-renders on langchange. */
(function () {
  "use strict";
  var H = window.Housing;
  if (!H || !H.v4) return;
  var V = H.v4, INK = V.C.INK, MUTED = V.C.MUTED, RULE = V.C.RULE, ACC = V.C.ACC, NEG = V.C.NEG;
  var TYPES = ["nha_rieng", "nha_mat_pho", "chung_cu", "biet_thu", "dat_nen"];
  // typical home of each type (medians of the listings), used as starting values; null = left empty (not stated)
  var TYP = {
    chung_cu: { area: 75, beds: 2, baths: 2, floors: null, front: null, road: null },
    nha_rieng: { area: 50, beds: 4, baths: 4, floors: 4, front: 4, road: 4 },
    nha_mat_pho: { area: 80, beds: 4, baths: 5, floors: 5, front: 5, road: 12 },
    biet_thu: { area: 140, beds: 5, baths: 5, floors: 4, front: 8, road: 12 },
    dat_nen: { area: 100, beds: null, baths: null, floors: null, front: 5, road: 8 }
  };
  var LIM = { beds: [0, 20], baths: [0, 20], floors: [1, 30], front: [1, 100], road: [0.5, 100], ask: [0.05, 5000] };
  var TX = {
    en: {
      loading: "Loading the model…", city: "City", district: "Former district", anyDist: "All former districts", ward: "Ward or commune (new)",
      street: "Street", anyStreet: "Not sure: use the ward centre", type: "Type of home", legal: "Legal papers", legalNa: "Not stated",
      area: "Area (m²)", beds: "Bedrooms", baths: "Bathrooms", floors: "Floors", dir: "Facing", dirNa: "Not stated",
      front: "Frontage (m)", road: "Road or alley in front (m)", ask: "Asking price (billion VND, optional)", askPh: "e.g. 9.5",
      gLoc: "Where", gHome: "The home", gAcc: "Street access", gAsk: "Asking price",
      hintDist: "Former districts are those before July 2025; the wards are the new ones.",
      hintMiss: "Fields start at the typical value for the type. Clear a field you do not know: the model then reads it as not stated, as in the listings it learned from.",
      t_chung_cu: "Apartment", t_nha_rieng: "House in an alley", t_nha_mat_pho: "Street-front house", t_biet_thu: "Villa or terraced house", t_dat_nen: "Land",
      tp_chung_cu: "apartments", tp_nha_rieng: "houses in an alley", tp_nha_mat_pho: "street-front houses", tp_biet_thu: "villas and terraced houses", tp_dat_nen: "land plots",
      lg_so_do: "Red book", lg_so_hong: "Pink book", lg_hdmb: "Sale contract", lg_dang_cho_so: "Book pending", lg_khac: "Other papers",
      d_Bắc: "North", d_Nam: "South", d_Tây: "West", d_Đông: "East", "d_Tây Bắc": "North-west", "d_Tây Nam": "South-west", "d_Đông Bắc": "North-east", "d_Đông Nam": "South-east",
      hFv: "Fair value, early 2026", hAsk: "Your asking price", hLoc: "Location used", hSim: "Similar listings", bn: "billion VND",
      sub: "{p} · 90% range {a} to {b} billion VND",
      rangeM: "Nine in ten listings like this asked a price inside the range in tests on listings the model had not seen.",
      above: "{g} above the fair value", below: "{g} below the fair value", about: "about the fair value",
      askLine: "Asking {v} billion VND: {g}.",
      posHi: "Higher than {p} of similar listings, each set against its own fair value.", posLo: "Lower than {p} of similar listings, each set against its own fair value.",
      noAsk: "Enter an asking price to see how it compares with the fair value and with similar listings.",
      posAx: "Asking price against fair value, among similar listings", posL: "cheaper", posR: "dearer", you: "yours",
      locS: "Distances to the city centre, metro, schools, hospitals, shops and water are measured from {s} in {w}.",
      locW: "Distances to the city centre, metro, schools, hospitals, shops and water are measured from the centre of {w}. Pick a street for a closer reading.",
      accL: "In tests on listings the model had not seen, half of its values for {t} in {c} were within {m} of the asking price; the 90% range held {k} of asking prices.",
      accMore: "How these tests work, with the full table, is just below the tool.",
      tType: "Type", tArea: "Area", tPrice: "Asking price", tPosted: "Posted", lo: "Low end", hi: "High end", fv: "Fair value", rng: "90% range", perM2: "Per m²",
      bad: "For {t} in {c}, enter an area from {a} to {b} m² (the range of the listings the model learned from).",
      err: "Enter a number from {a} to {b}, or clear the field.", fix: "Fix the highlighted field to see the value.",
      th: ["Ward · former district", "Area", "Price", "Per m²", "Posted", "Distance"],
      thU: ["", " m²", " billion VND", " million VND/m²", "", " km away"],
      simN: "The five listings of this type closest to the home in place and size, from the scan of mogi.vn on 15 October 2026 (5,268 listings; asking prices of that date). Locations are rounded to about 1 km.",
      none: "No listing of this type within 15 km in the October 2026 scan.",
      tM: "A listing close to this home in place and size.", tNear: "Another listing of this type nearby.", tKm: "Distance from the chosen place",
      take: "A home like this is valued at about {v} billion VND (90% range {a} to {b}).",
      srcT: "Source: valuation model 4.0 (gradient-boosted trees on 2019–2026 listings from batdongsan.com.vn, mogi.vn and alonhadat.com.vn; OpenStreetMap distances); similar listings from the mogi.vn scan of 15 October 2026; author's calculations.",
      noteT: "Model value for early 2026 at mogi.vn asking levels, from the fields above. A guide to asking prices, not an appraisal."
    },
    vi: {
      loading: "Đang tải mô hình…", city: "Thành phố", district: "Quận, huyện cũ", anyDist: "Mọi quận, huyện cũ", ward: "Phường, xã (mới)",
      street: "Đường", anyStreet: "Không rõ: dùng tâm phường", type: "Loại nhà", legal: "Giấy tờ", legalNa: "Không ghi",
      area: "Diện tích (m²)", beds: "Phòng ngủ", baths: "Phòng tắm", floors: "Số tầng", dir: "Hướng nhà", dirNa: "Không ghi",
      front: "Mặt tiền (m)", road: "Đường, ngõ trước nhà (m)", ask: "Giá rao (tỷ đồng, không bắt buộc)", askPh: "ví dụ 9,5",
      gLoc: "Vị trí", gHome: "Căn nhà", gAcc: "Đường vào", gAsk: "Giá rao",
      hintDist: "Quận, huyện cũ là trước tháng 7/2025; phường, xã là đơn vị mới.",
      hintMiss: "Các ô bắt đầu ở giá trị điển hình của loại nhà. Xóa ô nào bạn không biết: mô hình coi đó là không ghi, như trong các tin mà nó đã học.",
      t_chung_cu: "Căn hộ chung cư", t_nha_rieng: "Nhà trong ngõ, hẻm", t_nha_mat_pho: "Nhà mặt phố", t_biet_thu: "Biệt thự, liền kề", t_dat_nen: "Đất",
      tp_chung_cu: "căn hộ chung cư", tp_nha_rieng: "nhà trong ngõ, hẻm", tp_nha_mat_pho: "nhà mặt phố", tp_biet_thu: "biệt thự, liền kề", tp_dat_nen: "đất",
      lg_so_do: "Sổ đỏ", lg_so_hong: "Sổ hồng", lg_hdmb: "Hợp đồng mua bán", lg_dang_cho_so: "Đang chờ sổ", lg_khac: "Giấy tờ khác",
      d_Bắc: "Bắc", d_Nam: "Nam", d_Tây: "Tây", d_Đông: "Đông", "d_Tây Bắc": "Tây Bắc", "d_Tây Nam": "Tây Nam", "d_Đông Bắc": "Đông Bắc", "d_Đông Nam": "Đông Nam",
      hFv: "Giá trị hợp lý, đầu năm 2026", hAsk: "Giá rao của bạn", hLoc: "Vị trí được dùng", hSim: "Các tin tương tự", bn: "tỷ đồng",
      sub: "{p} · khoảng 90%: {a} đến {b} tỷ đồng",
      rangeM: "Trong các phép thử trên tin mô hình chưa thấy, chín trên mười tin như thế này rao giá nằm trong khoảng này.",
      above: "cao hơn giá trị hợp lý {g}", below: "thấp hơn giá trị hợp lý {g}", about: "xấp xỉ giá trị hợp lý",
      askLine: "Giá rao {v} tỷ đồng: {g}.",
      posHi: "Cao hơn {p} số tin tương tự, mỗi tin so với giá trị hợp lý của chính nó.", posLo: "Thấp hơn {p} số tin tương tự, mỗi tin so với giá trị hợp lý của chính nó.",
      noAsk: "Nhập giá rao để so với giá trị hợp lý và với các tin tương tự.",
      posAx: "Giá rao so với giá trị hợp lý, giữa các tin tương tự", posL: "rẻ hơn", posR: "đắt hơn", you: "của bạn",
      locS: "Khoảng cách tới trung tâm, metro, trường, bệnh viện, mua sắm và mặt nước được đo từ {s}, {w}.",
      locW: "Khoảng cách tới trung tâm, metro, trường, bệnh viện, mua sắm và mặt nước được đo từ tâm {w}. Chọn một con đường để đọc sát hơn.",
      accL: "Trong các phép thử trên tin mô hình chưa thấy, một nửa giá trị mô hình cho {t} ở {c} nằm trong phạm vi {m} quanh giá rao; khoảng 90% chứa {k} số giá rao.",
      accMore: "Cách làm các phép thử, kèm bảng đầy đủ, nằm ngay dưới công cụ.",
      tType: "Loại", tArea: "Diện tích", tPrice: "Giá rao", tPosted: "Ngày đăng", lo: "Cận dưới", hi: "Cận trên", fv: "Giá trị hợp lý", rng: "Khoảng 90%", perM2: "Mỗi m²",
      bad: "Với {t} ở {c}, nhập diện tích từ {a} đến {b} m² (khoảng của các tin mô hình đã học).",
      err: "Nhập số từ {a} đến {b}, hoặc để trống.", fix: "Sửa ô được đánh dấu để xem giá trị.",
      th: ["Phường · quận cũ", "Diện tích", "Giá", "Mỗi m²", "Ngày đăng", "Khoảng cách"],
      thU: ["", " m²", " tỷ đồng", " triệu đồng/m²", "", " km"],
      simN: "Năm tin cùng loại gần căn nhà nhất về vị trí và diện tích, từ đợt quét mogi.vn ngày 15/10/2026 (5.268 tin; giá rao tại thời điểm đó). Vị trí được làm tròn khoảng 1 km.",
      none: "Không có tin cùng loại trong 15 km ở đợt quét tháng 10/2026.",
      tM: "Một tin gần căn nhà này về vị trí và diện tích.", tNear: "Một tin cùng loại khác ở gần.", tKm: "Khoảng cách tới nơi đã chọn",
      take: "Một căn như thế này có giá trị khoảng {v} tỷ đồng (khoảng 90%: {a} đến {b}).",
      srcT: "Nguồn: mô hình định giá 4.0 (gradient boosting trên tin rao 2019–2026 từ batdongsan.com.vn, mogi.vn và alonhadat.com.vn; khoảng cách từ OpenStreetMap); tin tương tự từ đợt quét mogi.vn ngày 15/10/2026; tác giả tính toán.",
      noteT: "Giá trị mô hình cho đầu năm 2026 theo mức giá rao trên mogi.vn, từ các trường bên trên. Tham khảo về giá rao, không phải thẩm định giá."
    }
  };
  function tx(k, o) { var s = TX[H.lang()][k]; if (s == null) s = TX.en[k] != null ? TX.en[k] : k; return o && typeof s === "string" ? V.fill(s, o) : s; }
  function pf(v) {   // EN 1,234.5 / VI 1.234,5; a lone separator followed by exactly three digits is read as thousands
    var s = String(v).replace(/\s/g, ""), vi = H.lang() === "vi", th = vi ? "." : ",", dec = vi ? "," : ".";
    [".", ","].forEach(function (c) { if (s.split(c).length > 2) s = s.split(c).join(""); });   // a mark that repeats can only be a thousands mark
    if (s.indexOf(",") >= 0 && s.indexOf(".") >= 0) { var d = s.lastIndexOf(",") > s.lastIndexOf(".") ? "," : "."; s = s.split(d === "," ? "." : ",").join("").replace(",", "."); return parseFloat(s); }
    if (s.indexOf(th) >= 0 && new RegExp("^\\d{1,3}(\\" + th + "\\d{3})+$").test(s)) s = s.split(th).join("");
    return parseFloat(s.replace(",", "."));
  }
  function km(a, b) { var r = Math.PI / 180, dy = (a[1] - b[1]) * 110.57, dx = (a[0] - b[0]) * 111.32 * Math.cos(a[1] * r); return Math.sqrt(dx * dx + dy * dy); }

  function toolFig(fig, M, T, A, CP, WH, WC) {
    var plot = fig.querySelector(".hs-plot"), S = { c: H.st && H.st.c === "hcm" ? "hcm" : "hn", last: null };
    var WG = { hn: WH, hcm: WC }, WI = {};   // ward code -> {c: centre, d: former district name}
    ["hn", "hcm"].forEach(function (c) { WG[c].features.forEach(function (f) { WI[f.properties.code] = { c: f.properties.c, d: f.properties.d_old }; }); });
    plot.textContent = "";
    var root = H.el("div", "hs-tool"), form = H.el("form", "ht-form"), out = H.el("div", "ht-out");
    form.setAttribute("novalidate", ""); form.onsubmit = function () { return false; };
    root.appendChild(form); root.appendChild(out); plot.appendChild(root);
    var F = {}, LB = {}, ERR = {}, uid = 0, txt = [];
    function T_(node, key) { txt.push([node, key]); return node; }
    function grp(k) { form.appendChild(T_(H.el("p", "ht-grp ht-wide"), k)); }
    function field(key, ctl, wide) {
      var box = H.el("div", "ht-f" + (wide ? " ht-wide" : "")), lab = H.el("label");
      ctl.id = "ht4-" + key + "-" + (++uid); lab.htmlFor = ctl.id;
      box.appendChild(T_(lab, key)); box.appendChild(ctl); F[key] = ctl;
      var e = H.el("p", "ht-err"); e.hidden = true; box.appendChild(e); ERR[key] = e;
      form.appendChild(box); return box;
    }
    function sel() { return H.el("select"); }
    function numIn(step) { var i = H.el("input"); i.type = "text"; i.inputMode = "decimal"; i.autocomplete = "off"; i.setAttribute("data-step", step || ""); return i; }

    grp("gLoc");
    var gC = H.el("div", "se-seg ht-wide"); form.appendChild(gC);
    var dbox = field("district", sel(), true); T_(dbox.appendChild(H.el("p", "ht-hint")), "hintDist");
    field("ward", sel(), true); field("street", sel(), true);
    grp("gHome");
    field("type", sel(), true); field("legal", sel()); field("dir", sel());
    field("area", numIn()); field("beds", numIn(1)); field("baths", numIn(1)); field("floors", numIn(1));
    grp("gAcc");
    field("front", numIn()); field("road", numIn());
    grp("gAsk");
    field("ask", numIn(), true);
    form.appendChild(T_(H.el("p", "ht-hint ht-wide"), "hintMiss"));

    // result column
    var inv = T_(H.el("p", "ht-inv"), "fix"); inv.hidden = true; out.appendChild(inv);
    out.appendChild(T_(H.el("p", "ht-h"), "hFv"));
    var fvEl = out.appendChild(H.el("p", "ht-fv")); fvEl.setAttribute("role", "status");
    var subEl = out.appendChild(H.el("p", "ht-sub")), barEl = out.appendChild(H.el("div", "ht-bar")), rmEl = out.appendChild(H.el("p", "ht-m"));
    var askH = out.appendChild(T_(H.el("p", "ht-h"), "hAsk")), askEl = out.appendChild(H.el("p", "ht-askline")), posEl = out.appendChild(H.el("div", "ht-pos")), posT = out.appendChild(H.el("p", "ht-m"));
    out.appendChild(T_(H.el("p", "ht-h"), "hLoc"));
    var locEl = out.appendChild(H.el("p", "ht-m ht-loc")), accEl = out.appendChild(H.el("p", "ht-m"));
    out.appendChild(T_(H.el("p", "ht-h"), "hSim"));
    var tmap = null;
    if (H.toolMap) { var mw = out.appendChild(H.el("div", "ht-map")); tmap = H.toolMap(mw); }
    var tw = out.appendChild(H.el("div", "ht-tw")), tb = tw.appendChild(H.el("table", "ht-comp")), thr = tb.appendChild(H.el("thead")).appendChild(H.el("tr"));
    for (var i = 0; i < 6; i++) { var th = H.el("th", i >= 1 && i !== 4 ? "n" : ""); th.scope = "col"; thr.appendChild(th); }
    var tbody = tb.appendChild(H.el("tbody")), simN = out.appendChild(H.el("p", "ht-m"));

    // ---------------------------------------------------------------- options
    function opts(s, list, cur) {
      s.textContent = "";
      list.forEach(function (o) { var e = H.el("option", null, o[1]); e.value = o[0]; s.appendChild(e); });
      if (cur != null && list.some(function (o) { return o[0] === cur; })) s.value = cur;
    }
    function wardsOf(c) { return T.cities[c].wards; }
    function dName(code) { var w = WI[code]; return w && w.d ? w.d : ""; }
    function fillLoc() {
      V.pills(gC, ["hn", "hcm"], S.c, H.city, function (v) { if (v === S.c) return; S.c = v; F.district.value = ""; F.ward.value = ""; fillLoc(); run(); });
      gC.setAttribute("aria-label", tx("city"));
      var W = wardsOf(S.c), ds = {};
      W.forEach(function (w) { var d = dName(w.code); if (d) ds[d] = (ds[d] || 0) + 1; });
      var dl = Object.keys(ds).sort(function (a, b) { return H.pn(a).localeCompare(H.pn(b)); });
      opts(F.district, [["", tx("anyDist")]].concat(dl.map(function (d) { return [d, H.pn(d)]; })), F.district.value);
      fillWards();
    }
    function fillWards() {
      var dv = F.district.value, W = wardsOf(S.c).filter(function (w) { return !dv || dName(w.code) === dv; });
      W = W.slice().sort(function (a, b) { return H.pn(a.name).localeCompare(H.pn(b.name)); });
      var cur = F.ward.value || (W.filter(function (w) { return /Ba Đình|Bến Thành/.test(w.name); })[0] || W[0] || {}).code;
      opts(F.ward, W.map(function (w) { return [w.code, H.pn(w.name) + (dv ? "" : " · " + H.pn(dName(w.code), true))]; }), cur);
      if (!F.ward.value && W[0]) F.ward.value = W[0].code;
      fillStreets();
    }
    function fillStreets() {
      var L = (T.cities[S.c].streets[F.ward.value] || []).slice().sort(function (a, b) { return a.l.localeCompare(b.l); });
      opts(F.street, [["", tx("anyStreet")]].concat(L.map(function (s) { return [s.k, s.l]; })), F.street.value);
    }
    function fillOther() {
      opts(F.type, TYPES.map(function (t) { return [t, tx("t_" + t)]; }), F.type.value || "nha_rieng");
      opts(F.legal, [["", tx("legalNa")]].concat(["so_do", "so_hong", "hdmb", "dang_cho_so", "khac"].map(function (l) { return [l, tx("lg_" + l)]; })), F.legal.value);
      opts(F.dir, [["", tx("dirNa")]].concat(T.direction.map(function (d) { return [d, tx("d_" + d)]; })), F.dir.value);
      F.ask.placeholder = tx("askPh");
    }
    function typeDefaults() {
      var d = TYP[F.type.value] || TYP.nha_rieng;
      ["area", "beds", "baths", "floors", "front", "road"].forEach(function (k) { F[k].value = d[k] == null ? "" : H.nf(d[k], 0); });
    }
    function relabel() {
      txt.forEach(function (p) { p[0].textContent = tx(p[1]); });
      var hs = thr.children; tx("th").forEach(function (t, j) { hs[j].textContent = t; });
    }

    // ---------------------------------------------------------------- inputs and validation
    function num(k) { var v = F[k].value; return v === "" ? null : pf(v); }
    function validate() {
      var ok = true, t = F.type.value, ab = (T.abound || {})[S.c + "|" + t] || [10, 10000];
      function bad(k, msg) { ok = false; F[k].setAttribute("aria-invalid", "true"); ERR[k].textContent = msg; ERR[k].hidden = false; }
      Object.keys(ERR).forEach(function (k) { ERR[k].hidden = true; if (F[k].removeAttribute) F[k].removeAttribute("aria-invalid"); });
      var a = num("area");
      if (!(a >= ab[0] && a <= ab[1])) bad("area", tx("bad", { t: tx("tp_" + t), c: H.city(S.c), a: H.nf(ab[0]), b: H.nf(ab[1]) }));
      Object.keys(LIM).forEach(function (k) {
        var v = num(k); if (v == null) return;
        if (!(v >= LIM[k][0] && v <= LIM[k][1])) bad(k, tx("err", { a: H.nf(LIM[k][0], LIM[k][0] < 1 ? 1 : 0), b: H.nf(LIM[k][1]) }));
      });
      return ok;
    }
    function ward() { var c = F.ward.value; return wardsOf(S.c).filter(function (w) { return w.code === c; })[0]; }
    function predict(r) { return window.HousingGBM.predict(M, r); }
    function row(over) {
      var wd = ward(), sk = F.street.value, s = sk ? (T.cities[S.c].streets[wd.code] || []).filter(function (x) { return x.k === sk; })[0] : null, a = s ? s.a : wd.a;
      var r = { property_type: F.type.value, legal_status: F.legal.value || null, direction: F.dir.value || null, ward: wd.code, district: wd.district, src: T.src,
        loc_precision: s ? "street" : "ward", city: S.c, ln_area: Math.log(num("area")), bedrooms: num("beds"), bathrooms: num("baths"), floors: num("floors"),
        frontage_m: num("front"), road_width_m: num("road"), yq: T.yq };
      T.amen.forEach(function (k, i) { r[k] = a[i]; });
      Object.assign(r, over || {});
      ["bedrooms", "bathrooms", "floors", "frontage_m", "road_width_m"].forEach(function (k) { r["miss_" + k] = r[k] == null ? 1 : 0; });
      r.miss_legal_status = r.legal_status ? 0 : 1;
      return { r: r, s: s, wd: wd };
    }

    // ---------------------------------------------------------------- run and draw
    function run() {
      var ok = validate();
      out.classList.toggle("is-invalid", !ok); fig.classList.toggle("ht-invalid", !ok); inv.hidden = ok;
      if (!ok) { V.take(fig, ""); return; }
      var q = row(), p = predict(q.r), area = num("area"), t = F.type.value, cell = S.c + "|" + t;
      var hw = T.q[cell] != null ? T.q[cell] : T.q[S.c], ask = num("ask");
      var tot = function (lp) { return Math.exp(lp) * area / 1e9; };
      S.last = { q: q, p: p, area: area, t: t, fv: tot(p), lo: tot(p - hw), hi: tot(p + hw), ask: ask > 0 ? ask : null, rq: T.rq[cell] || T.rq[S.c] };
      root.setAttribute("data-fv", String(S.last.fv));
      draw();
    }
    function draw() {
      var L = S.last; if (!L) return;
      var u = tx("bn"), ppm = Math.exp(L.p) / 1e6;
      fvEl.textContent = H.nf(L.fv, 2) + " " + u;
      subEl.textContent = tx("sub", { p: H.ppm2(ppm), a: H.nf(L.lo, 2), b: H.nf(L.hi, 2) });
      rmEl.textContent = tx("rangeM");
      drawBar();
      // asking price
      if (L.ask) {
        var g = L.ask / L.fv - 1, gp = Math.round(Math.abs(g) * 100);
        askEl.textContent = tx("askLine", { v: H.nf(L.ask, 2), g: gp === 0 ? tx("about") : tx(g > 0 ? "above" : "below", { g: H.nf(gp, 0) + "%" }) });
        var res = Math.log(L.ask * 1e9 / L.area) - L.p, k = 0;
        L.rq.forEach(function (x) { if (x < res) k++; });
        L.share = k / L.rq.length;
        posT.textContent = L.share >= 0.5 ? tx("posHi", { p: H.nf(Math.max(1, Math.round(L.share * 100)), 0) + "%" }) : tx("posLo", { p: H.nf(Math.max(1, Math.round((1 - L.share) * 100)), 0) + "%" });
        drawPos(res);
      } else { askEl.textContent = tx("noAsk"); posT.textContent = ""; posEl.textContent = ""; }
      // location and accuracy
      var wn = H.pn(L.q.wd.name) + ", " + H.pn(dName(L.q.wd.code));
      locEl.textContent = L.q.s ? tx("locS", { s: L.q.s.l, w: wn }) : tx("locW", { w: wn });
      var ar = A.rows.filter(function (r) { return r.scheme === "cluster" && r.city === S.c && r.type === L.t; })[0];
      accEl.textContent = ar ? tx("accL", { t: tx("tp_" + L.t), c: H.city(S.c), m: H.nf(ar.mdape * 100, 0) + "%", k: H.nf(ar.cover * 100, 0) + "%" }) + " " + tx("accMore") : "";
      V.take(fig, tx("take", { v: H.nf(L.fv, 2), a: H.nf(L.lo, 2), b: H.nf(L.hi, 2) }));
      comps();
      V.caption(fig, tx("srcT"), tx("noteT"));
    }
    var barHit = null;
    function drawBar() {
      var L = S.last, w = out.clientWidth || 520, nar = w < 480, h = 118, m = { l: 12, r: 12 };
      var xs = [L.lo, L.hi, L.fv].concat(L.ask ? [L.ask] : []), lo = d3.min(xs), hi = d3.max(xs);
      var x = d3.scaleLog().domain([lo / 1.25, hi * 1.25]).range([m.l, w - m.r]), y = 62;
      barEl.textContent = "";
      var svg = V.svgEl(barEl, w, h);
      var ticks = x.ticks(nar ? 4 : 6).filter(function (v) { var s = String(v); return /^[1235]/.test(s.replace(/^0\.0*/, "")); });
      svg.append("g").selectAll("line").data(ticks).join("line").attr("x1", x).attr("x2", x).attr("y1", y - 22).attr("y2", y + 22).attr("stroke", RULE);
      svg.append("g").selectAll("text").data(ticks.filter(function (v) { return x(v) > m.l + 90; })).join("text").attr("x", x).attr("y", h - 4).attr("text-anchor", "middle").attr("fill", MUTED).text(function (v) { return H.nf(v, v < 1 ? 1 : 0); });
      svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y).attr("y2", y).attr("stroke", "#cfcbc0").attr("stroke-width", 1);
      svg.append("rect").attr("x", x(L.lo)).attr("y", y - 11).attr("width", x(L.hi) - x(L.lo)).attr("height", 22).attr("rx", 3).attr("fill", ACC).attr("opacity", 0.2);
      [["lo", L.lo, "start"], ["hi", L.hi, "end"]].forEach(function (e) {
        svg.append("line").attr("x1", x(e[1])).attr("x2", x(e[1])).attr("y1", y - 11).attr("y2", y + 11).attr("stroke", ACC).attr("stroke-width", 1.5);
        svg.append("text").attr("x", x(e[1])).attr("y", y + 28).attr("text-anchor", "middle").attr("fill", ACC).text(H.nf(e[1], 2));
      });
      svg.append("circle").attr("cx", x(L.fv)).attr("cy", y).attr("r", 7).attr("fill", ACC).attr("stroke", "#fff").attr("stroke-width", 2);
      svg.append("text").attr("x", x(L.fv)).attr("y", y - 18).attr("text-anchor", "middle").attr("fill", ACC).attr("font-weight", 600).text(tx("fv") + " " + H.nf(L.fv, 2));
      if (L.ask) {
        var xa = x(L.ask), lab = svg.append("text").attr("y", 12).attr("fill", NEG).attr("font-weight", 600).text(tx("hAsk") + " " + H.nf(L.ask, 2));
        var tw = H.textW(lab.text(), 12), lx = Math.max(m.l + tw / 2, Math.min(w - m.r - tw / 2, xa));
        lab.attr("x", lx).attr("text-anchor", "middle");
        svg.append("line").attr("x1", xa).attr("x2", xa).attr("y1", 18).attr("y2", y + 14).attr("stroke", NEG).attr("stroke-width", 2.5);
      }
      svg.append("text").attr("x", m.l).attr("y", h - 4).attr("fill", MUTED).attr("font-size", 11).text(tx("bn"));
      barHit = x;
    }
    H.hover(barEl, function (px) {
      if (!barHit || !S.last) return null;
      var L = S.last, v = barHit.invert(px), rows = [[tx("fv"), H.nf(L.fv, 2) + " " + tx("bn")], [tx("perM2"), H.ppm2(Math.exp(L.p) / 1e6)], [tx("rng"), H.nf(L.lo, 2) + " – " + H.nf(L.hi, 2)]];
      if (L.ask) rows.push([tx("hAsk"), H.nf(L.ask, 2) + " " + tx("bn")]);
      return v ? { node: H.card({ h: tx("hFv"), sw: ACC, rows: rows, m: [tx("rangeM")] }) } : null;
    });
    function drawPos(res) {   // where the asking price sits: the 99 percentiles of similar listings' gaps to their own value
      var L = S.last, w = out.clientWidth || 520, h = 64, m = { l: 12, r: 12 }, rq = L.rq;
      var lim = Math.max(Math.abs(rq[2]), Math.abs(rq[96]), Math.abs(res)) * 1.08;
      var x = d3.scaleLinear().domain([-lim, lim]).range([m.l, w - m.r]);
      posEl.textContent = "";
      var svg = V.svgEl(posEl, w, h), y = 30;
      rq.forEach(function (v, j) { svg.append("line").attr("x1", x(v)).attr("x2", x(v)).attr("y1", y - 8).attr("y2", y + 8).attr("stroke", j === 49 ? ACC : "#b9b4a8").attr("stroke-width", j === 49 ? 2 : 1).attr("opacity", j === 49 ? 1 : 0.7); });
      svg.append("text").attr("x", m.l).attr("y", h - 6).attr("fill", MUTED).text("← " + tx("posL"));
      svg.append("text").attr("x", w - m.r).attr("y", h - 6).attr("text-anchor", "end").attr("fill", MUTED).text(tx("posR") + " →");
      svg.append("text").attr("x", (m.l + w - m.r) / 2).attr("y", 10).attr("text-anchor", "middle").attr("fill", MUTED).attr("font-size", 11).text(tx("posAx"));
      var xr = Math.max(m.l + 2, Math.min(w - m.r - 2, x(res)));
      svg.append("path").attr("d", d3.symbol(d3.symbolTriangle, 70)()).attr("transform", "translate(" + xr + "," + (y + 15) + ")").attr("fill", NEG);
      svg.append("line").attr("x1", xr).attr("x2", xr).attr("y1", y - 11).attr("y2", y + 9).attr("stroke", NEG).attr("stroke-width", 2.5);
    }

    // ---------------------------------------------------------------- similar listings (version 1 scan)
    var C = CP.cols.reduce(function (o, k, j) { o[k] = j; return o; }, {});
    function rowData(R, d) {
      return { w: H.pn(CP.wards[R[C.ward]] || "") || "–", d: H.pn(CP.districts[R[C.district]] || ""), t: tx("t_" + R[C.type]), a: R[C.area], p: R[C.price_bn],
        m2: R[C.price_bn] * 1000 / R[C.area], mo: monthOf(R[C.month]), km: d };
    }
    function monthOf(m) { var a = /^(\d{1,2})\/(\d{4})$/.exec(m || ""); return a ? H.month(a[2] + "-" + (a[1].length < 2 ? "0" : "") + a[1]) : "–"; }
    function cardOf(R, d, n) {
      return function () {
        var x = rowData(R, d);
        return H.card({ h: (n ? n + ". " : "") + x.w + " · " + x.d, rows: [[tx("tType"), x.t], [tx("tArea"), H.nf(x.a, 1) + " m²"], [tx("tPrice"), H.nf(x.p, 2) + " " + tx("bn")],
          [tx("perM2"), H.nf(x.m2, 0) + (H.lang() === "vi" ? " triệu đồng" : " million VND")], [tx("tPosted"), x.mo], [tx("tKm"), H.km(d)]], m: [n ? tx("tM") : tx("tNear")] });
      };
    }
    var compRows = [];
    function comps() {
      var L = S.last, home = WI[L.q.wd.code] ? WI[L.q.wd.code].c : null;
      tbody.textContent = ""; compRows = [];
      if (!home) { simN.textContent = tx("none"); return; }
      var la = Math.log(L.area), beds = num("beds"), cand = [];
      CP.rows.forEach(function (R) {
        if (R[C.city] !== S.c || R[C.type] !== L.t) return;
        var d = km(home, [R[C.lon], R[C.lat]]); if (d > 15) return;
        var sc = Math.pow(d / 1.5, 2) + Math.pow((Math.log(R[C.area]) - la) / 0.3, 2) + (beds != null && R[C.beds] ? Math.pow((R[C.beds] - beds) / 2, 2) : 0);
        cand.push([sc, d, R]);
      });
      cand.sort(function (a, b) { return a[0] - b[0]; });
      var top = cand.slice(0, 5), U = tx("thU");
      top.forEach(function (c, n) {
        var x = rowData(c[2], c[1]), tr = tbody.appendChild(H.el("tr")); tr.setAttribute("data-r", n);
        [[(n + 1) + ". " + x.w + " · " + x.d, "d"], [H.nf(x.a, 1), "a n"], [H.nf(x.p, 2), "p n"], [H.nf(x.m2, 0), "m n"], [x.mo, "o"], [H.nf(c[1], c[1] < 10 ? 1 : 0), "k n"]].forEach(function (z, j) {
          var td = tr.appendChild(H.el("td", z[1], z[0])); if (U[j]) td.appendChild(H.el("span", "ht-u", U[j]));
        });
        compRows.push(cardOf(c[2], c[1], n + 1));
      });
      simN.textContent = top.length ? tx("simN") : tx("none");
      if (tmap) {
        var P = top.map(function (c, n) { return { lon: c[2][C.lon], lat: c[2][C.lat], n: n + 1, card: cardOf(c[2], c[1], n + 1) }; });
        cand.slice(5).filter(function (c) { return c[1] <= 3; }).slice(0, 60).forEach(function (c) { P.push({ lon: c[2][C.lon], lat: c[2][C.lat], n: 0, card: cardOf(c[2], c[1], 0) }); });
        tmap.show({ lon: home[0], lat: home[1], zoom: 13.4, home: H.pn(L.q.wd.name) + ", " + H.pn(dName(L.q.wd.code)), pts: P });
      }
    }
    H.hover(tbody, function (x, y, ev) {
      var t = ev && ev.target, tr = t && t.closest ? t.closest("tr") : null;
      if (!tr || !tbody.contains(tr)) { if (tmap) tmap.hl(null); return null; }
      var n = +tr.getAttribute("data-r"); if (tmap) tmap.hl(n);
      return compRows[n] ? { node: compRows[n]() } : null;
    });

    tbody.addEventListener("pointerleave", function () { if (tmap) tmap.hl(null); });
    function pickD(key) {   // from the section 1 map: "HN | Quận Ba Đình"
      var m = /^(HN|HCM) \| (.+)$/.exec(key || ""); if (!m) return;
      S.c = m[1] === "HN" ? "hn" : "hcm"; F.ward.value = ""; fillLoc();
      if ([].some.call(F.district.options, function (o) { return o.value === m[2]; })) { F.district.value = m[2]; fillWards(); }
      run();
    }
    H.on("pick-district", function (e) { pickD(e && e.key); });
    // ---------------------------------------------------------------- events
    var timer = 0;
    function later() { clearTimeout(timer); timer = setTimeout(run, 80); }
    F.district.addEventListener("change", function () { F.ward.value = ""; fillWards(); run(); });
    F.ward.addEventListener("change", function () { F.street.value = ""; fillStreets(); run(); });
    F.type.addEventListener("change", function () { typeDefaults(); run(); });
    ["street", "legal", "dir"].forEach(function (k) { F[k].addEventListener("change", run); });
    ["area", "beds", "baths", "floors", "front", "road", "ask"].forEach(function (k) { F[k].addEventListener("input", later); });
    var first = true;
    function render() { relabel(); fillLoc(); fillOther(); run(); if (first) { first = false; if (H.st && H.st.d) pickD(H.st.d); } }
    fillOther(); F.type.value = "nha_rieng"; typeDefaults();
    H.onLang(render);
    var lw = 0;
    window.addEventListener("resize", function () { if (Math.abs(out.clientWidth - lw) > 30 && S.last) { lw = out.clientWidth; draw(); } });
    return render;
  }

  function mount() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-hs="tool4"]'), function (fig) {
      var plot = fig.querySelector(".hs-plot"); plot.textContent = ""; plot.appendChild(H.el("p", "ht-loading", tx("loading")));
      H.lazy(fig, function () {
        Promise.all(["model_v4", "tool_v4", "accuracy_v4", "comps_v1", "wards_hn", "wards_hcm"].map(function (f) { return H.load(f); })).then(function (r) {
          if (!window.HousingGBM) throw new Error("housing_gbm.js");
          var fn = toolFig.apply(null, [fig].concat(r)); fn();
        }).catch(function (e) { H.fail(fig, e); });
      }, "900px");
    });
  }
  H.on("pick-district", function () { var s = document.getElementById("hs-value"); if (s) s.scrollIntoView({ behavior: H.reduced() ? "auto" : "smooth", block: "start" }); });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount); else mount();
})();
