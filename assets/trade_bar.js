/* Trade atlas: the bar at the top of the page (Thinh, 2026-12-10). It stays on screen through every section and holds
   the countries (up to TA.MAXC, each a chip in its identity colour; a click on a chip makes it the active country,
   × takes it out), a country search, the Exports | Imports switch and one year for the whole page (Play, ‹ ›, a track).
   Sections 1 to 11 have no time bar of their own: TA.timebar on the full page returns a view of the page year, so
   figures keep reading tb.st.y. Figures about one country show tabs (TA.ctabs) when several countries are chosen.
   A change reaches a figure only when it is on or near the screen (TA.whenSeen), so Play stays light.
   The research teaser has no bar: TA.timebar keeps its own bar there. Loaded after trade_time.js. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !T.timebar) return;
  T.add({
    gb_c: "Countries", gb_add: "Add a country: name or code", gb_rm: "Remove {c}", gb_act: "{c}: shown in the figures about one country",
    gb_max: "Up to {n} countries; adding one more drops the first.", gb_tabs: "Country shown"
  }, {
    gb_c: "Quốc gia", gb_add: "Thêm một nước: tên hoặc mã", gb_rm: "Bỏ {c}", gb_act: "{c}: được vẽ trong các hình về một nước",
    gb_max: "Tối đa {n} nước; thêm một nước nữa sẽ bỏ nước đầu tiên.", gb_tabs: "Nước đang xem"
  });
  var own = T.timebar, bar = document.querySelector(".ta-gbar"), G = null, subs = [];
  if (!bar) return;   // no bar on the page: figures keep their own bars (research.html carries the bar with the hero since 2026-12-14; it reads and writes no hash there)

  function chip(iso) {
    var b = T.el("button", "ta-chip ta-gchip"); b.type = "button";
    var on = iso === T.st.c, col = T.ccol(iso);
    b.setAttribute("aria-pressed", String(on)); b.title = T.t("gb_act", { c: T.cname(iso) });
    b.style.setProperty("--cc", col);
    var sw = T.el("span", "ta-chip-sw"); sw.style.background = col; b.appendChild(sw);
    var nm = T.el("span", "ta-chip-n", T.cname(iso)); nm.style.color = T.ink(col); b.appendChild(nm);
    b.addEventListener("click", function (ev) { if (ev.target.closest(".ta-chip-x")) return; T.setCountry(iso); });
    if (T.st.cs.length > 1) {
      var x = T.el("span", "ta-chip-x", "×"); x.setAttribute("role", "button"); x.tabIndex = 0; x.setAttribute("aria-label", T.t("gb_rm", { c: T.cname(iso) }));
      x.addEventListener("click", function () { T.removeCountry(iso); });
      x.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); T.removeCountry(iso); } });
      b.appendChild(x);
    }
    return b;
  }

  T.ready.then(function () {
    bar.textContent = "";
    var row1 = T.el("div", "ta-gb-row"), row2 = T.el("div", "ta-gb-row ta-gb-time");
    bar.appendChild(row1); bar.appendChild(row2);
    var lab = T.el("span", "ta-gb-l"), chips = T.el("span", "ta-chips ta-gchips"), find = T.el("span", "ta-gb-find"), tm = T.el("span", "ta-tm");
    row1.appendChild(lab); row1.appendChild(chips); row1.appendChild(find);
    var srch = T.search(find, { ph: function () { return T.t("gb_add"); }, find: function (q) { return T.findC(q, 8); },
      label: function (c) { return T.cname(c) + " (" + c + ")" + (T.chosen(c) ? " ✓" : ""); }, pick: function (c) { T.setCountry(c); } });
    var slot = T.el("div", "ta-gb-y"); slot.setAttribute("data-time", "y"); row2.appendChild(slot); row2.appendChild(tm);
    function paint() {
      lab.textContent = T.t("gb_c");
      chips.textContent = ""; T.st.cs.forEach(function (c) { chips.appendChild(chip(c)); });
      find.title = T.t("gb_max", { n: T.MAXC }); srch._relabel();
    }
    paint();
    T.on("cs", paint); T.on("c", paint); T.onLang(paint);
    if (T.fillTm) T.fillTm(tm);
    var sp = +T.hs.get("sp"); sp = sp >= 1 && sp <= 15 ? sp : 2;   // seconds a year stays on screen during Play, 1 to 15 (hash sp=)
    G = own(bar, { id: "y", min: T.Y[0], max: T.YL, onChange: fan, step: sp * 1000 });
    T.gtb = G;
    bar.classList.add("ta-gbar-on");
  });

  function fan(st, why) {
    subs.forEach(function (s) {
      if (s.fig && !s.fig.isConnected) return;
      var f = function () { try { s.fn(st, why); } catch (e) { T.warn(e); } };
      if (why === "play" && s.fig && !T.near(s.fig)) { T.whenSeen(s.fig, function () { s.fn(st, "y"); }, "y"); return; }
      if (s.fig) T.whenSeen(s.fig, f, "y"); else f();
    });
  }
  // the page year for any figure: TA.timebar(fig, {id, onChange}) returns {st, set, stop, setBounds}
  T.timebar = function (fig, o) {
    if (!G) return own(fig, o);
    fig._tb = fig._tb || {};
    var old = fig._tb[o.id];
    if (old) { old._s.fn = o.onChange || function () {}; return old; }
    var s = { fig: fig, fn: o.onChange || function () {} };
    subs.push(s);
    var api = fig._tb[o.id] = { st: G.st, set: G.set, stop: G.stop, setBounds: function () {}, _s: s };
    Object.defineProperty(api, "step", { get: function () { return G.step; } });
    return api;
  };
  // figures with no year control of their own that still mark the page year (time series)
  T.onYear = function (fig, fn) {
    if (fig._ony) { fig._ony.fn = fn; return; }
    fig._ony = { fig: fig, fn: fn }; subs.push(fig._ony);
  };
  T.year = function () { return G ? G.st.y : T.YL; };

  // tabs for figures about one country: shown only when several countries are chosen
  T.ctabs = function (fig) {
    var box = fig.querySelector(".ta-ctabs");
    if (!box) {
      box = T.el("div", "ta-ctabs se-text"); box.setAttribute("role", "group");
      var t = fig.querySelector(".cp-ftitle") || fig.firstChild; fig.insertBefore(box, t);
      T.on("cs", function () { T.ctabs(fig); }); T.on("c", function () { T.ctabs(fig); });
    }
    box.setAttribute("aria-label", T.t("gb_tabs"));
    box.textContent = "";
    box.hidden = T.st.cs.length < 2;
    T.st.cs.forEach(function (c) {
      var b = T.el("button", "ta-ctab"), col = T.ccol(c); b.type = "button";
      b.setAttribute("aria-pressed", String(c === T.st.c)); b.style.setProperty("--cc", col);
      var sw = T.el("span", "ta-chip-sw"); sw.style.background = col; b.appendChild(sw);
      var nm = T.el("span", null, T.cname(c)); nm.style.color = T.ink(col); b.appendChild(nm);
      b.addEventListener("click", function () { T.setCountry(c); });
      box.appendChild(b);
    });
  };
})();
