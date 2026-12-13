/* Trade atlas hero, research teaser (research.html, figure.trade-teaser): the globe of trade.html in the latest
   year: world trade as dots coloured by product group, land in five tones, Vietnam outlined, the three largest
   exporters and Vietnam labelled. Drag or the Turn slider turns it; hover shows a flow or a country. It writes no
   hash and has no steps; the caption links to trade.html. Needs trade_core.js, trade_hero_core.js and
   trade_hero_globe.js (loaded before it). Text in TA.add (EN, VI). */
(function () {
  "use strict";
  var T = window.TA, X = T && T.H, fig = document.querySelector(".trade-teaser");
  if (!X || !X.globe || !fig) return;
  T.add({
    tz_alt: "Globe of world trade in {y}: each dot is part of the trade between two countries, coloured by product group. Vietnam is outlined.",
    tz_unit: "{y}. 1 dot ≈ {u} of trade.", tz_turn: "Turn", tz_flow: "{e} → {i}, {y}", tz_val: "Value", tz_grp: "Group",
    tz_cty: "{c}, {y}", tz_x: "Exports", tz_vn: "Vietnam (outlined)", tz_nogl: "The browser did not give the globe WebGL 2 just now. Reload the page to try again."
  }, {
    tz_alt: "Quả địa cầu thương mại thế giới năm {y}: mỗi chấm là một phần dòng hàng giữa hai nước, tô màu theo nhóm hàng. Việt Nam có viền.",
    tz_unit: "Năm {y}. 1 chấm ≈ {u} thương mại.", tz_turn: "Xoay", tz_flow: "{e} → {i}, {y}", tz_val: "Giá trị", tz_grp: "Nhóm",
    tz_cty: "{c}, {y}", tz_x: "Xuất khẩu", tz_vn: "Việt Nam (có viền)", tz_nogl: "Trình duyệt chưa cấp WebGL 2 cho quả địa cầu. Hãy tải lại trang để thử lại."
  });
  var slot = fig.querySelector(".th-slot"), key = fig.querySelector(".th-tzkey"), G = null, Y = X.Y1, u = 0, rng = null;

  // the three largest exporters of the year and Vietnam, values = BACI totals (TA.C.X, thousand US$)
  function labels() {
    var CX = (T.C && T.C.X) || {}, yi = Y - X.Y0;
    var top = Object.keys(CX).filter(function (c) { return CX[c][yi] > 0 && c !== "VNM" && X.PTS[c]; })
      .sort(function (a, b) { return CX[b][yi] - CX[a][yi]; }).slice(0, 3).concat(["VNM"]);
    return top.map(function (c) { return { iso: c, h: T.cname(c), s: CX[c] && CX[c][yi] > 0 ? X.m(CX[c][yi] / 1e3) : "" }; });
  }
  function drawKey() {
    key.textContent = "";
    X.G.forEach(function (g, i) {
      var s = T.el("span", "th-tzk"), d = T.el("i");
      d.style.background = X.GCOL[i]; s.appendChild(d); s.appendChild(document.createTextNode(X.gname(i))); key.appendChild(s);
    });
    var o = T.el("span", "th-tzk th-tzo"), d = T.el("i"); d.style.borderColor = T.ccol("VNM");
    o.appendChild(d); o.appendChild(document.createTextNode(T.t("tz_vn"))); key.appendChild(o);
    if (u) key.appendChild(T.el("p", "th-tzu", T.t("tz_unit", { y: Y, u: X.m(u) })));
  }
  function text() {
    if (!G) return;
    G.cv.setAttribute("aria-label", T.t("tz_alt", { y: Y }));
    G.setLabels(labels());
    if (rng) { rng.setAttribute("aria-label", T.t("tz_turn")); rng.previousSibling.textContent = T.t("tz_turn"); }
    drawKey();
  }
  // hover: a flow (its value and group) or a country with exports in the year shown; nothing elsewhere
  function pick(p, ev) {
    if (!G) return;
    if (p && p.flow) {
      var it = p.flow; G.hover(null);
      T.tip.show(ev, T.card({ h: T.t("tz_flow", { e: T.cname(it.e), i: T.cname(it.i), y: Y }), sw: it.col || X.GCOL[it.g],
        rows: [[T.t("tz_val"), X.m(it.v)], [T.t("tz_grp"), X.gname(it.g)]] }));
      return;
    }
    var x = p && p.iso && T.C.X[p.iso], v = x && x[Y - X.Y0];
    if (v > 0) { G.hover(p.iso); T.tip.show(ev, T.card({ h: T.t("tz_cty", { c: T.cname(p.iso), y: Y }), rows: [[T.t("tz_x"), T.usd(v)]] })); return; }
    G.hover(null); T.tip.hide();
  }

  // WebGL 2 can be refused for a moment: try again after 1.5 s and when the tab comes back to the front
  var noGl = null, busy = false;
  function vis() { if (!document.hidden) start(); }
  function start() {
    if (G || busy) return;
    if (!X.glOK()) {
      if (noGl) return;
      fig.classList.add("th-nogl"); noGl = T.el("p", "th-nogl-m se-text", T.t("tz_nogl")); slot.appendChild(noGl);
      document.addEventListener("visibilitychange", vis); setTimeout(start, 1500);
      return;
    }
    if (noGl) { noGl.remove(); noGl = null; fig.classList.remove("th-nogl"); document.removeEventListener("visibilitychange", vis); }
    busy = true;
    X.globe(slot).then(function (g) {
      busy = false; G = g;
      G.onPick = pick;
      G.box.addEventListener("pointerleave", function () { G.hover(null); T.tip.hide(); });
      G.setLand("map", Y);
      G.setSel([["VNM", T.ccol("VNM")]]); G.selFill = ["VNM"]; G.repaint();
      G.turn(105);
      // Turn slider, the only control (as in the carbon teaser)
      var ctl = T.el("div", "th-ctl"), lab = T.el("label", "th-turn");
      lab.appendChild(T.el("span", null, T.t("tz_turn")));
      rng = T.el("input"); rng.type = "range"; rng.min = -180; rng.max = 180; rng.step = 5; rng.value = 105;
      rng.addEventListener("input", function () { G.turn(+rng.value); });
      lab.appendChild(rng); ctl.appendChild(lab); G.box.appendChild(ctl);
      G.onTurn = function (lon) { rng.value = Math.round((((lon + 180) % 360 + 360) % 360 - 180) / 5) * 5; };
      text();
      return X.flows(Y).then(function (f) {
        u = X.unit(f.u);
        G.setItems(X.allItems(f), u, 0);
        drawKey();
      });
    }).catch(function (e) { busy = false; T.warn(e); fig.classList.add("th-nogl"); slot.appendChild(T.el("p", "th-nogl-m se-text", T.t("tz_nogl"))); });
  }
  T.lazy(fig, start);
  T.onLang(text);
})();
