/* Trade atlas: one colour per country and per industry, also in the text (Thinh, 2026-12-10). Every mention of a
   country (English or Vietnamese name, a few aliases such as US, Mỹ) or of one of the fifteen industry groups in the
   text of <main>, static or written later by the figures, is wrapped in <span class="ta-cn"> in the text tone of its
   identity colour (TA.ccol, TA.SECT through TA.ink), so titles, takeaways, notes and keys read in the same colours as
   the charts. SVG and canvas (the figures colour their own labels), form controls, the map, the bar at the top and
   the tabs are left alone. Loaded after trade_terms.js. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  var SKIP = "script,style,svg,canvas,input,select,option,textarea,.ta-cn,.ta-hl,.at-tip,.maplibregl-map,.cp-sky-map,.toc,.atoc,.ta-gbar,.ta-ctabs,.ta-sugg,.ta-who,.page-title,[data-nocol]";
  var RX = null, MAP = {};
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function build() {
    var names = [];
    function add(name, col) { if (!name || name.length < 3 && name !== "US" && name !== "Mỹ") return; var k = name.toLowerCase(); if (MAP[k]) return; MAP[k] = col; names.push(name); }
    T.C.rows.forEach(function (r) { var c = T.ink(T.ccol(r[0])); add(r[1], c); add(r[2], c); });
    [["US", "USA"], ["Mỹ", "USA"]].forEach(function (a) { add(a[0], T.ink(T.ccol(a[1]))); });
    T.SECT.forEach(function (s) { var c = T.ink(s[3]); add(s[4], c); add(s[5], c); });
    names.sort(function (a, b) { return b.length - a.length; });
    // whole words only; country names keep their capital letter, industry names match in any case
    var sect = {}; T.SECT.forEach(function (s) { sect[s[4].toLowerCase()] = 1; sect[s[5].toLowerCase()] = 1; });
    var parts = names.map(function (n) {
      if (!sect[n.toLowerCase()]) return esc(n);
      return esc(n).replace(/\p{L}/gu, function (ch) { var lo = ch.toLowerCase(), up = ch.toUpperCase(); return lo === up ? ch : "[" + lo + up + "]"; });
    });
    RX = new RegExp("(?<![\\p{L}\\p{N}])(?:" + parts.join("|") + ")(?![\\p{L}\\p{N}$])", "gu");
  }
  function wrapIn(root) {
    if (!RX || !root) return;
    if (root.nodeType === 3) root = root.parentNode;
    if (!root || root.nodeType !== 1 || root.closest(SKIP)) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (!n.nodeValue || n.nodeValue.length < 2) return NodeFilter.FILTER_REJECT;
        var p = n.parentNode; return p && p.closest && !p.closest(SKIP) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    var list = []; while (walker.nextNode()) list.push(walker.currentNode);
    list.forEach(function (n) {
      RX.lastIndex = 0;
      if (!RX.test(n.nodeValue)) return;
      var txt = n.nodeValue, frag = document.createDocumentFragment(), last = 0, m;
      RX.lastIndex = 0;
      while ((m = RX.exec(txt))) {
        var col = MAP[m[0].toLowerCase()]; if (!col) continue;
        if (m.index > last) frag.appendChild(document.createTextNode(txt.slice(last, m.index)));
        var s = document.createElement("span"); s.className = "ta-cn"; s.style.color = col; s.textContent = m[0];
        frag.appendChild(s); last = m.index + m[0].length;
      }
      if (!last) return;
      if (last < txt.length) frag.appendChild(document.createTextNode(txt.slice(last)));
      n.parentNode.replaceChild(frag, n);
    });
  }
  var main = document.querySelector("main"), q = [], sched = false;
  function flush() { sched = false; var l = q; q = []; l.forEach(wrapIn); }
  T.ready.then(function () {
    build();
    wrapIn(main);
    new MutationObserver(function (ms) {
      ms.forEach(function (m) {
        if (m.type === "characterData") q.push(m.target);
        else m.addedNodes.forEach(function (nd) { if (!(nd.classList && nd.classList.contains("ta-cn"))) q.push(nd); });
      });
      if (q.length && !sched) { sched = true; requestAnimationFrame(flush); }
    }).observe(main, { childList: true, subtree: true, characterData: true });
  });
})();
