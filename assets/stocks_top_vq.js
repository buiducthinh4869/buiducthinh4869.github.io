/* Stock atlas, part I, section 1: adapter that lets the opening chart of vnquant v4b/v5 (stocks_top.js,
   stocks_top_panel.js, stocks_top_tx.js, copied unchanged from vnquant site/assets/vnq_top*.js) run on SA.
   Only what that chart calls: lang, tx, num, date, load, fail, reduced, onLang, MODELS, st.m, set({m}), on("state"). */
(function () {
  "use strict";
  var S = window.SA; if (!S) return;
  var VQ = window.VQ = window.VQ || {};
  VQ.MODELS = ["fm-0.9", "struct-1.0"];
  VQ.lang = function () { return S.lang(); };
  VQ.tx = function (table, key) { var l = VQ.lang(); return (table[l] && table[l][key]) || (table.en && table.en[key]) || key; };
  VQ.onLang = function (fn) { document.addEventListener("langchange", fn); };
  VQ.reduced = function () { return S.reduced(); };
  VQ.load = function (path) { return S.load(String(path).replace(/^data\//, "").replace(/\.json$/, "")); };
  VQ.num = function (x, d) {
    if (x === null || x === undefined || !isFinite(x)) return "–";
    var s = Math.abs(x).toFixed(d === undefined ? 0 : d), parts = s.split("."), vi = VQ.lang() === "vi";
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, vi ? "." : ",");
    s = parts.join(vi ? "," : ".");
    return (x < 0 && Number(s.replace(/[.,]/g, "")) !== 0 ? "−" : "") + s;
  };
  VQ.date = function (iso) {
    if (!iso) return "–";
    var p = iso.split("-");
    if (VQ.lang() === "vi") return p[2] + "/" + p[1] + "/" + p[0];
    return +p[2] + " " + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][+p[1] - 1] + " " + p[0];
  };
  VQ.fail = function (fig, err) {
    fig.classList.add("hs-failed");
    var p = fig.querySelector(".hs-fail"); if (p) p.textContent = S.t("fail");
    if (window.console && err) console.warn(err);
  };
  VQ.st = { get m() { return S.st.m; } };
  VQ.hzNow = function () { return S.st.h; };
  VQ.onHz = function (fn) { S.on("h", fn); };
  VQ.set = function (o) { if (o && o.m) S.set("m", o.m); };
  VQ.on = function (name, fn) { if (name === "state") S.on("m", function () { fn({ changed: ["m"] }); }); };
})();
/* "Show this stock below": pin it (Part IV shows the active pinned stock) */
(function () { var S = window.SA, VQ = window.VQ; if (S && VQ) VQ.openStock = function (sym) { if (!S.pin(sym)) return; var o = document.getElementById("sa-one"); if (o) o.scrollIntoView({ behavior: S.reduced() ? "auto" : "smooth" }); }; })();
