/* Trade atlas 1.1, the import side: loaders and rows of the importer files (pi/<hs4>, ci/<iso3>, fl/<hs4>), the
   colour classes of the largest supplier's share (TA.DEPB) and their key, the importer card, and the shared
   Exports | Imports switch (.ta-tm pills in the bar at the top of the page; TA.setMode, hash tm=imp).
   Imports are the same BACI flows seen from the buyer, so world imports equal world exports each year.
   Loaded after trade_core.js. Text in TA.add (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    tm_exp: "Exports", tm_imp: "Imports", tm_exps: "Exp.", tm_imps: "Imp.", tm_lab: "Exports or imports", ivalue: "Imports:", ishare: "World import share:",
    ircam: "Import RCA:", idep: "Largest supplier:", idep_v: "{c}, {p} of the purchases", insup: "Suppliers with 1% or more:",
    depk: "Largest supplier's share", ircak: "Import RCA"
  }, {
    tm_exp: "Xuất khẩu", tm_imp: "Nhập khẩu", tm_exps: "Xuất", tm_imps: "Nhập", tm_lab: "Xuất khẩu hay nhập khẩu", ivalue: "Nhập khẩu:", ishare: "Thị phần nhập khẩu thế giới:",
    ircam: "RCA nhập khẩu:", idep: "Nhà cung cấp lớn nhất:", idep_v: "{c}, {p} lượng mua", insup: "Số nhà cung cấp từ 1% trở lên:",
    depk: "Tỷ trọng nhà cung cấp lớn nhất", ircak: "RCA nhập khẩu"
  });
  function retry(fn) { return fn().catch(function () { return new Promise(function (ok) { setTimeout(ok, 1200); }).then(fn); }); }
  T.imp = function () { return T.st.tm === "imp"; };
  T.loadKI = function (k) { return retry(function () { return T.load("pi/" + k.slice(0, 4)); }).then(function (f) { return f.k[k] || null; }); };
  T.loadCI = function (iso) { return retry(function () { return T.load("ci/" + iso); }); };
  T.loadFL = function (k) { return retry(function () { return T.load("fl/" + k.slice(0, 4)); }).then(function (f) { return f[k] || null; }, function () { return null; }); };
  // rows of pi/ (buyers of a product) and ci/ (a country's purchases), in the shape of T.row / T.crow
  T.irow = function (r) { return { i: r[0], x: r[1], s: r[2], rca: r[3], dep: r[4], sup: r[5], ns: r[6] }; };
  T.icrow = function (r) { return { k: r[0], x: r[1], s: r[2], rca: r[3], dep: r[4], sup: r[5] }; };
  T.DEPB = [0.2, 0.35, 0.5, 0.65, 0.8, 0.9];   // classes of the largest supplier's share (Thinh, 2026-12-10)
  T.depKey = function (ramp) { return T.rampKey(T.t("depk"), ramp, [""].concat(T.DEPB.map(function (v) { return T.nf(v * 100, 0) + "%"; })), ""); };
  T.ircaKey = function (ramp) { return T.rampKey(T.t("ircak"), ramp, [""].concat(T.RCAB.map(function (v) { return T.nf(v, v < 1 ? 1 : 0); })), ""); };
  T.impCard = function (iso, k, y, r, sw, short) {
    var rows = [[T.t("ivalue"), T.usd(r.x)], [T.t("ishare"), T.pct(r.s, 1)], [T.t("ircam"), T.rca(r.rca)],
      [T.t("idep"), r.sup ? T.t("idep_v", { c: T.cname(r.sup), p: T.pct(r.dep, 0) }) : T.t("nodata")]];
    if (r.ns != null) rows.push([T.t("insup"), String(r.ns)]);
    return T.card({ h: T.cname(iso) + (short ? "" : " · " + T.pshort(k, 40)) + " · " + y, sw: short ? T.ccol(iso) : sw, rows: rows });
  };
  // the switch: every .ta-tm on the page shows the same state; a click anywhere changes all three figures
  var bars = [];
  function draw(el) {
    el.textContent = ""; el.setAttribute("role", "group"); el.setAttribute("aria-label", T.t("tm_lab"));
    var sh = el.closest(".ta-gbar") && window.innerWidth < 600;   // short labels in the bar on a phone
    T.seg(el, [["exp", T.t(sh ? "tm_exps" : "tm_exp")], ["imp", T.t(sh ? "tm_imps" : "tm_imp")]], T.st.tm, function (m) { T.setMode(m); });
  }
  if (!T.noHash) document.querySelectorAll(".ta-tm").forEach(function (el) { el.classList.add("se-seg"); bars.push(el); draw(el); });
  T.on("tm", function () { bars.forEach(draw); });   // also the bar's switch on research.html
  T.onLang(function () { bars.forEach(draw); });
  T.fillTm = function (el) { el.classList.add("se-seg"); bars.push(el); draw(el); };   // the bar at the top builds its switch later
})();
