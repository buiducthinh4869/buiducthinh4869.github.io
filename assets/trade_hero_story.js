/* Trade atlas hero, part 3 of 5: scenes and the scroll story (TA.H.show, steps 0 to 5, skip, keys).
   Scroll drives the story, never a clock: each .th-step's progress picks the year shown. Step 0 runs 2012 to 2017;
   steps 1 to 4 (Section 301, COVID-19, Russia, chips) open with a 0.8 s flash on the flows each shock targets (a ring
   for COVID-19) and then step through the years named in the spec; step 5 hands over to the look-back chart
   (trade_hero_look.js). Every caption is one sentence whose numbers come from hero_shocks.json (look back: from
   hero_lookback.json). Below the story, the explore figure takes the globe (trade_hero_panel.js). */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H;
  if (!X) return;
  T.add({
    c301_0: "In 2017, US imports from China of goods later put on the Section 301 lists were worth {a}.",
    c301_y: "US imports from China of goods on the Section 301 lists went from {a} in 2017 to {b} in {y}. Vietnam's sales of the same goods to the United States went from {c} to {d}.",
    ccov_0: "World trade was worth {w} in 2019.",
    ccov_1a: "World trade fell from {w0} in 2019 to {w1} in 2020. {Gm} fell the most ({cm}) and {gl} fell the least ({cl}).",
    ccov_1b: "World trade fell from {w0} in 2019 to {w1} in 2020. {Gm} fell the most ({cm}), while {gl} rose ({cl}).",
    ccov_2: "World trade rose to {w} in 2021, {p} more than in 2020.",
    crus_0: "In 2021, Russia sold {a} of fuels, minerals, chemicals and plastics to the EU.",
    crus_y: "Russia's sales of fuels, minerals, chemicals and plastics to the EU went from {a} in 2021 to {b} in {y}. Its sales of the same group to India, China and Turkey went from {c} to {d}.",
    cchip_0: "In 2021, the United States, Japan, the Netherlands, South Korea and Taiwan sold {a} of semiconductor devices, chips and chip-making machines to China.",
    cchip_y: "Their sales of semiconductor devices, chips and chip-making machines to China went from {a} in 2021 to {b} in {y}. The US part went from {c} to {d}.",
    k_301t: "China to the United States, goods on the lists", k_301c: "The same goods: Vietnam and Mexico to the United States, China to Vietnam",
    k_301r: "China to the United States, goods left off the lists", k_rust: "Russia to the 27 EU members: fuels, minerals, chemicals, plastics", k_rusc: "Russia to India, China and Turkey: the same group",
    k_chipt: "Semiconductor devices, chips and chip-making machines to China"
  }, {
    c301_0: "Năm 2017, nhập khẩu của Mỹ từ Trung Quốc ở các mặt hàng sau này bị đưa vào danh sách Section 301 đạt {a}.",
    c301_y: "Nhập khẩu của Mỹ từ Trung Quốc ở các mặt hàng trong danh sách Section 301 đi từ {a} năm 2017 đến {b} năm {y}. Việt Nam bán cùng các mặt hàng đó sang Mỹ đi từ {c} lên {d}.",
    ccov_0: "Thương mại thế giới năm 2019 đạt {w}.",
    ccov_1a: "Thương mại thế giới giảm từ {w0} năm 2019 xuống {w1} năm 2020. Nhóm {gm} giảm nhiều nhất ({cm}) và nhóm {gl} giảm ít nhất ({cl}).",
    ccov_1b: "Thương mại thế giới giảm từ {w0} năm 2019 xuống {w1} năm 2020. Nhóm {gm} giảm nhiều nhất ({cm}), còn nhóm {gl} tăng ({cl}).",
    ccov_2: "Thương mại thế giới tăng lên {w} năm 2021, cao hơn năm 2020 {p}.",
    crus_0: "Năm 2021, Nga bán cho EU {a} nhiên liệu, khoáng sản, hóa chất và nhựa.",
    crus_y: "Nga bán nhiên liệu, khoáng sản, hóa chất và nhựa cho EU đi từ {a} năm 2021 đến {b} năm {y}. Nga bán cùng nhóm hàng này cho Ấn Độ, Trung Quốc và Thổ Nhĩ Kỳ đi từ {c} đến {d}.",
    cchip_0: "Năm 2021, Mỹ, Nhật Bản, Hà Lan, Hàn Quốc và Đài Loan bán cho Trung Quốc {a} linh kiện bán dẫn, chip và máy làm chip.",
    cchip_y: "Các nước này bán linh kiện bán dẫn, chip và máy làm chip cho Trung Quốc đi từ {a} năm 2021 đến {b} năm {y}. Phần của Mỹ đi từ {c} đến {d}.",
    k_301t: "Trung Quốc sang Mỹ, hàng trong danh sách", k_301c: "Cùng loại hàng: Việt Nam và Mexico sang Mỹ, Trung Quốc sang Việt Nam",
    k_301r: "Trung Quốc sang Mỹ, hàng ngoài danh sách", k_rust: "Nga sang 27 nước EU: nhiên liệu, khoáng sản, hóa chất, nhựa", k_rusc: "Nga sang Ấn Độ, Trung Quốc và Thổ Nhĩ Kỳ: cùng nhóm hàng",
    k_chipt: "Linh kiện bán dẫn, chip và máy làm chip sang Trung Quốc"
  });
  var hero = document.querySelector(".th-hero");
  if (!hero) return;
  var steps = [].slice.call(hero.querySelectorAll(".th-step")), slotS = hero.querySelector(".th-slot-story"),
    slotX = hero.querySelector(".th-slot-x"), xfig = hero.querySelector(".th-explore"), stage = hero.querySelector(".th-stage");
  var SUBY = { 1: [2017, 2019, 2021], 2: [2019, 2020, 2021], 3: [2021, 2023, 2024], 4: [2021, 2023, 2024] };
  var SID = { 1: "s301", 2: "covid", 3: "rus", 4: "chip" };
  var VIEW = { 0: [60, 24], 1: [175, 28], 2: [20, 25], 3: [50, 44], 4: [128, 30] };
  var LABS = { s301: ["CHN", "USA", "MEX", "VNM"], rus: ["RUS", "IND", "CHN", "DEU"], chip: ["CHN", "USA", "KOR", "TWN"] };
  X.mode = "story";
  var G = null, sceneKey = "", stepNow = -1, subNow = -1, hint = null;

  // ---------------------------------------------------------------- scenes
  function labelsAll(f) {
    var by = {};
    f.f.forEach(function (r) { var s = 0; for (var g = 0; g < 7; g++) s += r[2 + g]; by[r[0]] = (by[r[0]] || 0) + s; });
    var me = X.mode === "explore" && X.act ? X.act() : "VNM";   // the story names Vietnam; explore, the page's active country
    var top = Object.keys(by).sort(function (a, b) { return by[b] - by[a]; }).filter(function (c) { return c !== me; }).slice(0, 3).concat([me]);
    return top.map(function (c) { return { iso: c, h: T.cname(c), s: X.m(by[c] || 0) }; });
  }
  function keyGroups(G, u, extra) {
    var k = G.key; k.textContent = "";
    k.appendChild(T.el("p", "th-kh", T.t("h_col")));
    X.G.forEach(function (g, i) { var s = T.el("span", "th-ki"); var d = T.el("i"); d.style.background = X.GCOL[i]; s.appendChild(d); s.appendChild(document.createTextNode(X.gname(i))); k.appendChild(s); });
    k.appendChild(T.el("p", "th-ku", T.t(extra || "h_unit", { u: X.m(u) })));
  }
  function keyRoles(G, u, roles) {
    var k = G.key; k.textContent = "";
    roles.forEach(function (r) { var s = T.el("span", "th-ki"); var d = T.el("i"); d.style.background = r[0]; s.appendChild(d); s.appendChild(document.createTextNode(T.t(r[1]))); k.appendChild(s); });
    k.appendChild(T.el("p", "th-ku", T.t("h_unit", { u: X.m(u) })));
  }
  // spec: {kind: "all" | "shock" | "k", y, id, k, ms}
  X.show = function (spec) {
    if (!G) return Promise.resolve();
    var key = JSON.stringify(spec) + T.lang() + (X.mode === "explore" && X.act ? X.act() : "");   // explore labels name the active country
    if (key === sceneKey && !spec.force) return Promise.resolve();
    sceneKey = key;
    X.scene = spec; G.year.textContent = spec.y; G.cv.setAttribute("aria-label", T.t("h_alt", { y: spec.y }));
    if (spec.kind === "k") return X.showK ? X.showK(G, spec) : Promise.resolve();
    return X.flows(spec.y).then(function (f) {
      if (sceneKey !== key) return;
      var items = X.allItems(f), u = X.unit(f.u);
      if (spec.kind === "shock" && spec.id !== "covid") {
        var S = X.SH.shocks[spec.id], yi = X.yi(spec.y);
        // each pair and group: the shock's subset in its role colour, the rest of that cell as background
        items = items.map(function (it) {
          var sub = X.shockSub(spec.id, it.e, it.i, yi, it.g), v = Math.max(0, it.v - sub);
          return Object.assign({}, it, { role: 4, key: it.key + "|bg", v: v, rest: sub > 0 });
        }).filter(function (it) { return it.v > 0; });
        S.flows.forEach(function (fl) {
          var role = fl.role === "target" ? 1 : fl.role === "compare" ? 2 : 3, ri = X.route(fl.i, fl.j);
          fl.v[yi].forEach(function (v, g) { if (v > 0 && X.shockG(spec.id, g)) items.push({ key: fl.i + "-" + fl.j + "|" + fl.part + "|" + g + "|" + role, e: fl.i, i: fl.j, g: g, v: v, route: ri, role: role }); });
        });
        var R = spec.id === "s301" ? [[X.TARGET, "k_301t"], [X.COMP, "k_301c"], [X.REF, "k_301r"]] : spec.id === "rus" ? [[X.TARGET, "k_rust"], [X.COMP, "k_rusc"]] : [[X.TARGET, "k_chipt"]];
        keyRoles(G, u, R.concat([["#56697a", "k_o"]]));
        G.setLabels(LABS[spec.id].map(function (c) { return { iso: c, h: T.cname(c) }; }));
      } else {
        keyGroups(G, u);
        G.setLabels(labelsAll(f));
      }
      G.setItems(items, u, spec.ms);
      G.setShare(null);
      if (spec.flash) {
        if (spec.id === "covid") G.ring(G.st.lon0, G.st.lat0);
        else G.flash(G.items.filter(function (it) { return it.role === 1; }));
      }
      X.flowYear = f;
    });
  };
  X.redraw = function () { if (X.scene) { var s = Object.assign({}, X.scene, { force: true, flash: false }); X.show(s); } };

  // ---------------------------------------------------------------- captions
  function cap(step, sub) {
    var id = SID[step], S = id && X.SH.shocks[id], n = S && S.nums, y = SUBY[step] && SUBY[step][sub], m = X.m;
    if (!S) return "";
    if (id === "s301") return sub === 0 ? T.t("c301_0", { a: m(n.cu_t_2017) }) :
      T.t("c301_y", { a: m(n.cu_t_2017), b: m(n["cu_t_" + y]), y: y, c: m(n.vu_t_2017), d: m(n["vu_t_" + y]) });
    if (id === "covid") {
      if (sub === 0) return T.t("ccov_0", { w: m(n.w_2019) });
      if (sub === 2) return T.t("ccov_2", { w: m(n.w_2021), p: T.nf(n.w_chg_21 * 100, 1) + "%" });
      var lc = function (t) { return t.charAt(0).toLocaleLowerCase() + t.slice(1); };   // group names are common nouns in both languages
      return T.t(n.g_least_chg < 0 ? "ccov_1a" : "ccov_1b", { w0: m(n.w_2019), w1: m(n.w_2020), gm: lc(X.gname(n.g_most)), Gm: X.gname(n.g_most), cm: X.sg(n.g_most_chg),
        gl: lc(X.gname(n.g_least)), cl: X.sg(n.g_least_chg) });
    }
    if (id === "rus") return sub === 0 ? T.t("crus_0", { a: m(n.eu_f_2021) }) :
      T.t("crus_y", { a: m(n.eu_f_2021), b: m(n["eu_f_" + y]), y: y, c: m(n.ict_f_2021), d: m(n["ict_f_" + y]) });
    return sub === 0 ? T.t("cchip_0", { a: m(n.al_2021) }) :
      T.t("cchip_y", { a: m(n.al_2021), b: m(n["al_" + y]), y: y, c: m(n.usa_2021), d: m(n["usa_" + y]) });
  }
  X.cap = cap;
  // the part of a shock drawn in role colours: Russia only for its fuels, minerals, chemicals and plastics group
  X.shockG = function (id, g) { return id !== "rus" || X.G[g] === "fuel"; };
  X.shockSub = function (id, e, i, yi, g) {
    var S = X.SH.shocks[id], t = 0;
    if (!S || !S.flows || !X.shockG(id, g)) return 0;
    S.flows.forEach(function (fl) { if (fl.i === e && fl.j === i) t += fl.v[yi][g]; });
    return t;
  };

  // ---------------------------------------------------------------- scroll
  function go(step, p) {
    if (step === 5) {
      if (stepNow !== 5) { stepNow = 5; subNow = -1; if (X.look) X.look.enter(G); }
      return;
    }
    if (stepNow === 5 && X.look) X.look.leave(G);
    var sub, y, spec;
    if (step === 0) { y = Math.max(2012, Math.min(2017, 2012 + Math.floor(p * 6.2))); sub = y; spec = { kind: "all", y: y, ms: 450 }; }
    else {
      sub = p < 0.34 ? 0 : p < 0.67 ? 1 : 2; y = SUBY[step][sub];
      spec = { kind: "shock", id: SID[step], y: y, flash: step !== stepNow };
    }
    if (step === stepNow && sub === subNow) return;
    if (step !== stepNow && VIEW[step]) G.goTo(VIEW[step][0], VIEW[step][1]);
    // the page's year bar (trade_bar.js) follows the story, and with it every other figure
    if (T.gtb && T.gtb.st.y !== spec.y) T.gtb.set({ y: spec.y }, "story");
    stepNow = step; subNow = sub;
    steps.forEach(function (s, i) { s.classList.toggle("on", i === step); });
    var c = steps[step] && steps[step].querySelector(".th-cap");
    if (c && step > 0) c.textContent = cap(step, sub);
    X.show(spec);
  }
  var ticking = false;
  function onScroll() {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      if (!G) return;
      var vh = window.innerHeight, mid = vh * 0.55, xr = xfig.getBoundingClientRect();
      if (xr.top < vh * 0.45) { if (X.mode !== "explore") explore(true); return; }
      if (X.mode === "explore") explore(false);
      for (var i = 0; i < steps.length; i++) {
        var r = steps[i].getBoundingClientRect();
        if (r.top <= mid && r.bottom > mid) { go(+steps[i].getAttribute("data-step"), (mid - r.top) / r.height); return; }
      }
      if (steps[0].getBoundingClientRect().top > mid) go(0, 0);
    });
  }
  function explore(on) {
    X.mode = on ? "explore" : "story";
    if (on) {
      if (stepNow === 5 && X.look) X.look.leave(G); stepNow = -1; subNow = -1; slotX.appendChild(G.box); G.touchOK(true); if (X.panel) X.panel.enter(G);
      if (X.touch() && !hint) { var gr = xfig.querySelector(".th-xgrid"); hint = T.el("p", "th-hint", T.t("h_hint")); gr.parentNode.insertBefore(hint, gr); }
    }
    else { slotS.appendChild(G.box); G.touchOK(false); G.hover(null); if (X.panel) X.panel.leave(G); }
    G.box.classList.toggle("th-in-x", on);
    G.setShift(!on && X.phone() ? 0.12 : 0);
    G.resize();
  }
  X.explore = explore;

  // ---------------------------------------------------------------- controls inside the globe box
  function controls(G) {
    var c = T.el("div", "th-ctl se-text"), seg = T.el("span", "se-seg th-view"); seg.setAttribute("role", "group");
    c.appendChild(seg);
    var turn = T.el("label", "th-turn"), tl = T.el("span", null, ""), rng = T.el("input");
    rng.type = "range"; rng.min = -180; rng.max = 180; rng.step = 5; rng.value = Math.round(G.st.lon0 / 5) * 5;
    turn.appendChild(tl); turn.appendChild(rng); c.appendChild(turn);
    var zi = T.el("button", "se-btn th-z", "+"), zo = T.el("button", "se-btn th-z", "−"); zi.type = zo.type = "button";
    c.appendChild(zi); c.appendChild(zo); G.box.appendChild(c);
    var v2 = T.hs.get("sv") === "2d";
    function seg2() {
      seg.textContent = "";
      T.seg(seg, [["3d", T.t("h_3d")], ["2d", T.t("h_2d")]], v2 ? "2d" : "3d", function (v) { v2 = v === "2d"; G.view2d(v2); T.hs.set("sv", v2 ? "2d" : null); turn.hidden = false; });
      seg.setAttribute("aria-label", T.t("h_view")); tl.textContent = T.t("h_turn"); rng.setAttribute("aria-label", T.t("h_turn"));
      zi.setAttribute("aria-label", T.t("h_zin")); zo.setAttribute("aria-label", T.t("h_zout"));
    }
    seg2(); T.onLang(seg2);
    if (v2) G.view2d(true);
    rng.addEventListener("input", function () { G.turn(+rng.value); });
    G.onTurn = function (lon) { rng.value = Math.round(lon / 5) * 5; };
    zi.addEventListener("click", function () { G.zoom(G.st.zoom * 1.3); });
    zo.addEventListener("click", function () { G.zoom(G.st.zoom / 1.3); });
    G.key = T.el("div", "th-gkey se-text"); G.box.appendChild(G.key);
    G.year = T.el("div", "th-gyear"); G.year.setAttribute("aria-hidden", "true"); G.box.appendChild(G.year);
    if (X.reduced()) G.box.appendChild(T.el("p", "th-rm se-text", T.t("h_rm")));
  }

  // ---------------------------------------------------------------- start
  function nextStep(i, d) {
    var j = Math.max(0, Math.min(steps.length, i + d));
    var el = j === steps.length ? xfig : steps[j];
    el.scrollIntoView({ behavior: X.reduced() ? "auto" : "smooth", block: j === steps.length ? "start" : "center" });
    if (el.focus) el.focus({ preventScroll: true });
  }
  steps.forEach(function (s, i) {
    s.addEventListener("keydown", function (ev) {
      if (ev.target.closest("button, input, select, a")) return;
      if (ev.key === "ArrowDown" || ev.key === "PageDown" || ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); nextStep(i, 1); }
      else if (ev.key === "ArrowUp" || ev.key === "PageUp") { ev.preventDefault(); nextStep(i, -1); }
    });
    var card = s.querySelector(".th-card"), nb = T.el("button", "se-btn th-nx"); nb.type = "button";
    nb.addEventListener("click", function () { nextStep(i, 1); });
    card.appendChild(nb);
    function lab() { nb.textContent = "↓ " + T.t("h_next"); }
    lab(); T.onLang(lab);
  });
  var skip = hero.querySelector(".th-skip");
  function skipLab() { skip.textContent = T.t("h_skip"); }
  skipLab(); T.onLang(skipLab);
  skip.addEventListener("click", function () { xfig.scrollIntoView({ behavior: "auto", block: "start" }); var b = xfig.querySelector("button, input"); if (b) b.focus({ preventScroll: true }); });

  // the page bar (trade_bar.js) stays at the top: the stage and the cards sit below it
  var gbar = document.querySelector(".ta-gbar");
  function topOff() { hero.style.setProperty("--th-top", (gbar ? gbar.offsetHeight : 0) + "px"); }
  topOff();
  if (gbar && window.ResizeObserver) new ResizeObserver(function () { topOff(); }).observe(gbar);
  T.lazy(hero, function () {
    if (!X.glOK()) {
      hero.classList.add("th-nogl"); slotS.appendChild(T.el("p", "th-nogl-m se-text", T.t("h_nogl")));
      X.ready.then(function () { if (X.panel) X.panel.enter(null); });
      return;
    }
    X.globe(slotS).then(function (g) {
      G = X.gl = g; controls(G);
      G.onPick = function (p, ev) { if (X.onPick) X.onPick(p, ev); };
      G.onTap = function (p, ev) { if (X.onTap) X.onTap(p, ev); };
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll);
      // a year chosen on the page bar during the story: the same scene in that year (the caption keeps its own years)
      if (T.onYear) T.onYear(hero, function (st, why) {
        if (why === "story" || X.mode !== "story" || stepNow < 0 || stepNow > 4 || !X.scene || X.scene.y === st.y) return;
        X.show(Object.assign({}, X.scene, { y: st.y, flash: false, ms: 450 }));
      });
      T.onLang(function () { if (hint) hint.textContent = T.t("h_hint"); });
      T.onLang(function () { if (X.mode === "story" && stepNow > 0 && stepNow < 5) { var c = steps[stepNow].querySelector(".th-cap"); if (c) c.textContent = cap(stepNow, subNow); } X.redraw(); });
      G.setShift(X.phone() ? 0.12 : 0);
      stepNow = -1; onScroll();
      if (stepNow < 0 && X.mode === "story") go(0, 0);
    }).catch(function (e) { T.warn(e); hero.classList.add("th-nogl"); slotS.appendChild(T.el("p", "th-nogl-m se-text", T.t("fail"))); if (X.panel) X.ready.then(function () { X.panel.enter(null); }); });
  });
})();
