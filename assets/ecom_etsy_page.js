/* E-commerce atlas: tabs (Seller insights | Research notes, role="tablist", hash tab=seller|research) and the term
   selector shared by the Seller tab's per-term figures (EC.termSelect). A click on a ridge in the hero sets the term
   and the tab (EC.set), and this file shows the tab. Arrow keys move between tabs. Also fills the chapter nav (EC.navAll). */
(function () {
  "use strict";
  var E = window.EC, bar = document.getElementById("ec-tabs");
  if (!E || !bar) return;
  if (E.navAll) E.navAll("etsy");   // chapter nav at the top and the bottom (shared core)
  var tabs = Array.prototype.slice.call(bar.querySelectorAll("[role=tab]"));
  function show(k) {
    tabs.forEach(function (b) {
      var on = b.dataset.tab === k, p = document.getElementById(b.getAttribute("aria-controls"));
      b.setAttribute("aria-selected", String(on)); b.tabIndex = on ? 0 : -1; p.hidden = !on;
    });
    window.dispatchEvent(new Event("resize"));   // figures in a panel that was hidden measure their width again
  }
  tabs.forEach(function (b, i) {
    b.addEventListener("click", function () { E.set("tab", b.dataset.tab); });
    b.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
      var n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); E.set("tab", n.dataset.tab);
    });
  });
  E.on("tab", show);
  E.core().then(function () {
    show(E.st.tab);
    var host = document.querySelector("#ec-panel-seller .ec-tsel"); if (host) E.termSelect(host);
  }).catch(E.warn);
})();
