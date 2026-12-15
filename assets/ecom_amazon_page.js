/* E-commerce atlas, Amazon chapter: page glue. Chapter nav (top and bottom), tabs (Seller insights | Research notes, hash tab=),
   and the facts of meta.json in the lede, guide and About (EC.facts). */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am;
  if (!E || !A) return;
  E.navAll("amazon");
  E.tabs(document.getElementById("ec-tabs"));
  function facts() { A.get("meta.json").then(function (m) { E.facts(m); }).catch(E.warn); }
  facts(); E.onLang(facts); E.onHash(function () { /* tab and step are read by their own scripts */ });
})();
