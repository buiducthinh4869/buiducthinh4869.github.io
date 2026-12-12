/* atlas_toc.js — shared table of contents for atlas pages.
 * Collapsed: a quiet column of short ticks at the left edge, one per section; the current
 * section's tick is longer and in the accent colour. Acts are separated by a small gap.
 * Expanded: hover (desktop) or click/tap opens a panel with section titles.
 * Narrow screens: rail is replaced by a small floating button that opens the same panel.
 * Builds itself from the page: section.at-sec > h2 (bilingual spans are cloned, so the
 * site's EN/VI toggle keeps working). Optional act labels: any element in <main> with
 * [data-toc-act] becomes a group label in document order.
 * No dependencies. Include after the page content:  <script src="assets/atlas_toc.js" defer></script>
 */
(function () {
  "use strict";
  var main = document.querySelector("main");
  if (!main) return;
  // sections (.at-sec, or any section[data-toc]) contribute their first h2 (usually inside .at-head)
  var nodes = Array.prototype.slice.call(
    main.querySelectorAll("[data-toc-act], section.at-sec, section[data-toc]")
  ).map(function (n) {
    return n.hasAttribute("data-toc-act") ? n : n.querySelector("h2");
  }).filter(Boolean);
  var heads = nodes.filter(function (n) { return n.tagName === "H2"; });
  if (heads.length < 3) return;

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var NARROW = 1180;          // below this, use the floating button
  var MIN_GUTTER = 121;       // px left of content needed: the card ends at 105 px (measured, v1.2) + 16 px

  function el(tag, cls, attrs) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }
  function bilingual(en, vi) {
    var f = document.createDocumentFragment();
    var a = el("span", null, { "data-l": "en" }); a.textContent = en;
    var b = el("span", null, { "data-l": "vi", lang: "vi" }); b.textContent = vi;
    f.appendChild(a); f.appendChild(b);
    return f;
  }
  function titleOf(h) {
    // clone the heading's inner nodes (keeps data-l spans), drop any nested links/anchors
    var c = h.cloneNode(true);
    Array.prototype.forEach.call(c.querySelectorAll("a.anchor, .toc-skip"), function (x) { x.remove(); });
    return Array.prototype.slice.call(c.childNodes); // static copy: appending moves nodes
  }
  function targetOf(h) {
    var sec = h.closest("section");
    if (sec && !sec.id) sec.id = h.id ? "s-" + h.id : "sec-" + Math.random().toString(36).slice(2, 8);
    return sec || h;
  }

  /* ---------- build ---------- */
  var nav = el("nav", "atoc", { "aria-label": "Contents" });
  var rail = el("button", "atoc-rail", { type: "button", "aria-expanded": "false", "aria-controls": "atoc-panel" });
  var railSr = el("span", "atoc-sr"); railSr.appendChild(bilingual("Open contents", "Mở mục lục"));
  rail.appendChild(railSr);
  // visible header chip above the ticks: "Contents 3/11"
  var head = el("span", "atoc-head", { "aria-hidden": "true" });
  var headLabel = el("span", "atoc-head-label"); headLabel.appendChild(bilingual("Contents", "Mục lục"));
  var headCount = el("span", "atoc-head-count");
  head.appendChild(headLabel); head.appendChild(headCount);
  rail.appendChild(head);
  var track = el("span", "atoc-track", { "aria-hidden": "true" });
    rail.appendChild(track);

  var panel = el("div", "atoc-panel", { id: "atoc-panel" });
  var ptitle = el("p", "atoc-title"); ptitle.appendChild(bilingual("Contents", "Mục lục"));
  panel.appendChild(ptitle);
  var list = el("ol", "atoc-list");
  panel.appendChild(list);

  var fab = el("button", "atoc-fab", { type: "button", "aria-expanded": "false", "aria-controls": "atoc-panel" });
  var fabLabel = el("span", "atoc-fab-label"); fabLabel.appendChild(bilingual("Contents", "Mục lục"));
  var fabCount = el("span", "atoc-fab-count");
  fab.appendChild(fabLabel); fab.appendChild(fabCount);

  var items = []; // {h, target, li, a, dot}
  var groupOpen = null;
  nodes.forEach(function (n) {
    if (n.hasAttribute("data-toc-end")) { groupOpen = null; return; }
    if (n.hasAttribute("data-toc-act")) {
      var g = el("li", "atoc-act");
      Array.prototype.slice.call(n.cloneNode(true).childNodes).forEach(function (c) { g.appendChild(c); });
      list.appendChild(g);
      groupOpen = g;
      var gdot = el("span", "atoc-actmark");
      track.appendChild(gdot);
      return;
    }
    var t = targetOf(n);
    var li = el("li", "atoc-item" + (groupOpen ? " atoc-in-act" : ""));
    var a = el("a", null, { href: "#" + t.id });
    Array.prototype.forEach.call(titleOf(n), function (c) { a.appendChild(c); });
    li.appendChild(a);
    list.appendChild(li);
    var dot = el("span", "atoc-dot");
    track.appendChild(dot);
    items.push({ h: n, target: t, li: li, a: a, dot: dot });
  });

  nav.appendChild(rail); nav.appendChild(panel); nav.appendChild(fab);
  document.body.appendChild(nav);

  /* ---------- open / close ---------- */
  var open = false, hoverTimer = null;
  function setOpen(v, fromHover) {
    open = v;
    nav.classList.toggle("is-open", v);
    rail.setAttribute("aria-expanded", String(v));
    fab.setAttribute("aria-expanded", String(v));
    if (v && !fromHover) {
      var cur = list.querySelector('[aria-current="true"]') || list.querySelector("a");
      if (cur) cur.focus({ preventScroll: true });
    }
  }
  rail.addEventListener("click", function () { setOpen(!open); });
  fab.addEventListener("click", function () { setOpen(!open); });
  nav.addEventListener("mouseenter", function () {
    if (window.innerWidth < NARROW || !window.matchMedia("(hover: hover)").matches) return;
    clearTimeout(hoverTimer); hoverTimer = setTimeout(function () { setOpen(true, true); }, 120);
  });
  nav.addEventListener("mouseleave", function () {
    clearTimeout(hoverTimer); hoverTimer = setTimeout(function () { setOpen(false); }, 250);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && open) { setOpen(false); (window.innerWidth < NARROW ? fab : rail).focus(); }
  });
  document.addEventListener("click", function (e) { if (open && !nav.contains(e.target)) setOpen(false); });

  items.forEach(function (it) {
    it.a.addEventListener("click", function (e) {
      e.preventDefault();
      it.target.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
      // never overwrite a state hash such as Storm atlas's #r=vietnam&s=...
      if (history.replaceState && !/[=&]/.test(location.hash)) {
        // keep any existing state params after the section (e.g. Storm atlas #r=...&s=...)
        history.replaceState(null, "", "#" + it.target.id);
      }
      if (window.innerWidth < NARROW) setOpen(false);
    });
  });

  /* ---------- scroll spy + progress ---------- */
  var active = -1;
  function setActive(i) {
    if (i === active) return;
    active = i;
    items.forEach(function (it, k) {
      var on = k === i;
      it.li.classList.toggle("is-active", on);
      it.dot.classList.toggle("is-active", on);
      it.dot.classList.toggle("is-past", k < i);
      if (on) it.a.setAttribute("aria-current", "true"); else it.a.removeAttribute("aria-current");
    });
    fabCount.textContent = i >= 0 ? (i + 1) + "/" + items.length : "";
    headCount.textContent = i >= 0 ? (i + 1) + "/" + items.length : items.length + "";
  }
  function onScroll() {
    var y = window.scrollY, vh = window.innerHeight, probe = y + vh * 0.3, idx = -1;
    for (var k = 0; k < items.length; k++) {
      var top = items[k].target.getBoundingClientRect().top + y;
      if (top <= probe) idx = k; else break;
    }
    setActive(idx);

    // show the control only once the reader has reached the first section
    var firstTop = items[0].target.getBoundingClientRect().top;
    nav.classList.toggle("is-shown", firstTop < vh * 0.85);
  }
  var ticking = false;
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; onScroll(); }); }
  }, { passive: true });

  /* ---------- layout: rail vs floating button ---------- */
  function layout() {
    var sec = items[0].target.getBoundingClientRect();
    var narrow = window.innerWidth < NARROW || sec.left < MIN_GUTTER;
    nav.classList.toggle("is-narrow", narrow);
    // keep the expanded panel from covering the content column when there is room
    nav.style.setProperty("--atoc-gutter", Math.max(0, Math.round(sec.left)) + "px");
  }
  window.addEventListener("resize", function () { layout(); onScroll(); });
  layout(); onScroll();
})();
