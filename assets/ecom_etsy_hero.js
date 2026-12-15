/* E-commerce atlas hero, part 2 of 3: the opening figure (section.ec-hero), version 2 (Thinh, 2026-12-15), v2.1 rules:
   three views the reader picks with EC.stepper (numbered chips, ‹ ›, arrow keys, Play); scrolling only scrolls the page.
   Light | Dark through the shared theme (EC.themeSwitch, EC.theme(), EC.onTheme; light = paper #faf9f5). A click on a
   curve chooses that term below and shows a plain link "Seller insights for <term> ↓"; nothing scrolls by itself.
   Views: "spread" (all search terms, how far apart prices are; default), "ext" (the narrowest and widest search terms,
   with Both | one | the other to zoom), "who" (one seller country against everyone else: country chips and search,
   ranking by listings or median price, Top 5 | Top 8 | All). Every number comes from the JSON (meta, terms, ridges).
   On first sight the dots drop into place and the curves rise (once; none under reduced motion).
   Drag to turn (all views), + and -, double-click resets. Hover a curve: it lifts, others fade, card (textContent).
   Click: the term opens in the Seller-insights tab. Hash: v (ext | who; spread is left out), c, rk, top; the old
   step=5 opens "who". WebGL 2 refused: note, Try again, retries after 1.5 s and on visibilitychange; under it the
   static 2D picture (ecom_hero_flat.js). Phones: top 5, fewer labels, card under the stage. */
(function () {
  "use strict";
  var E = window.EC, hero = document.querySelector(".ec-hero");
  if (!E || !hero) return;
  E.add({
    v_spread: "How far apart are prices?", v_ext: "Smallest and largest gaps", v_who: "Prices by seller country",
    s2_h: "One search, very different prices",
    s2_s: "Each curve is one search term: the higher the curve above a price, the more listings sit at that price. Each dot is one of the {n} listings. In the typical search term, a listing near the top of the price range costs {x} as much as one near the bottom.",
    s3_h: "Prices {t1} apart for {a}, {t2} apart for {b}",
    s3_s: "The gap is the price near the top of the range (90th percentile) divided by the price near the bottom (10th percentile), after dropping the cheapest and dearest 1%. A large gap often means one search returns quite different goods.",
    s4_h: "Sellers from {c} ask less than everyone else in {x} of {y} search terms",
    s4_s: "Rows are the search terms where {c} has the most listings ({by}); the first is at the back. Drag to turn the picture; point at a curve for numbers; click it to open the search term below.",
    ext_both: "Both", big_of: "{x} of {y}", big_and: "{a} and {b}", by_n: "by listings", by_p: "by median price",
    vn_why: "Vietnam has {n} listings with a price so far, too few for most search terms; the count grows as daily data come in.",
    vn_chip: "Vietnam · {n}", c_find: "Find a country", rank: "Order rows by:", r_n: "Listings", r_p: "Median price", show: "Show:",
    top5: "Top 5", top8: "Top 8", topall: "All", views: "Views of the figure",
    k_curve: "How many listings sit at each price", k_dot: "One listing", k_med: "Median price of each search term",
    k_c: "Sellers from {c}", k_r: "Everyone else", k_arrow: "From everyone else's median price to {c}'s, with the gap in %",
    k_hl: "Highlighted search terms", k_fade: "The other search terms",
    axis: "price per listing", ax_pre: "US$", apart: "{t}: prices {x} apart",
    nogl: "The browser did not give this view WebGL 2 just now. Try again or reload the page. Below, the same figure as a still picture.",
    retry: "Try again", lost: "The graphics card paused this view. It comes back by itself, or reload the page.",
    zin: "Zoom in", zout: "Zoom out", reset: "Reset view",
    c_med: "Median price, {c}", c_rest: "Median price, everyone else", c_gap: "Gap", c_share: "{c}'s share of this term's listings",
    c_spread: "Price gap (top over bottom of the range)", c_pers: "Listings that can be personalised", c_n: "Listings", c_p50: "Median price",
    c_p10: "Near the bottom of the range (10th percentile)", c_p90: "Near the top of the range (90th percentile)",
    band: "Price band", b_lo: "Cheapest third", b_mid: "Middle third", b_hi: "Dearest third", b_all: "All", c_col: "{c}", r_col: "Everyone else",
    click: "Click to see this search term in the tabs below.", rank_lab: "#{k} {t} · {v}", go_link: "Seller insights for {t} ↓"
  }, {
    v_spread: "Giá chênh nhau bao xa?", v_ext: "Chênh ít nhất và nhiều nhất", v_who: "Giá theo nước của người bán",
    s2_h: "Cùng một từ khóa, giá rất khác nhau",
    s2_s: "Mỗi đường cong là một từ khóa tìm kiếm: đường càng cao ở mức giá nào thì càng nhiều tin đăng có giá đó. Mỗi chấm là một trong {n} tin đăng. Ở một từ khóa điển hình, tin đăng gần đầu đắt của dải giá có giá gấp {x} tin đăng gần đầu rẻ.",
    s3_h: "Giá chênh {t1} ở {a}, chênh {t2} ở {b}",
    s3_s: "Mức chênh là giá gần đầu đắt của dải giá (phân vị 90) chia cho giá gần đầu rẻ (phân vị 10), sau khi bỏ 1% rẻ nhất và 1% đắt nhất. Chênh lớn thường là do một từ khóa trả về những món hàng khá khác nhau.",
    s4_h: "Người bán từ {c} chào giá thấp hơn những người bán khác ở {x} trên {y} từ khóa",
    s4_s: "Các hàng là những từ khóa mà {c} có nhiều tin đăng nhất ({by}); hàng đầu tiên ở phía sau. Kéo để xoay hình; rê chuột lên một đường cong để xem số liệu; bấm vào để mở từ khóa đó ở bên dưới.",
    ext_both: "Cả hai", big_of: "{x} trên {y}", big_and: "{a} và {b}", by_n: "theo số tin đăng", by_p: "theo giá trung vị",
    vn_why: "Việt Nam hiện mới có {n} tin đăng có giá, quá ít với phần lớn từ khóa; con số này sẽ tăng khi có thêm dữ liệu theo ngày.",
    vn_chip: "Việt Nam · {n}", c_find: "Tìm một nước", rank: "Xếp hàng theo:", r_n: "Số tin đăng", r_p: "Giá trung vị", show: "Hiện:",
    top5: "Top 5", top8: "Top 8", topall: "Tất cả", views: "Các góc nhìn của hình",
    k_curve: "Số tin đăng ở mỗi mức giá", k_dot: "Một tin đăng", k_med: "Giá trung vị của mỗi từ khóa",
    k_c: "Người bán từ {c}", k_r: "Những người bán khác", k_arrow: "Từ giá trung vị của những người bán khác đến của {c}, kèm mức chênh %",
    k_hl: "Hai từ khóa được tô sáng", k_fade: "Các từ khóa còn lại",
    axis: "giá mỗi tin đăng", ax_pre: "US$", apart: "{t}: giá chênh {x}",
    nogl: "Trình duyệt chưa cấp WebGL 2 cho hình này. Hãy thử lại hoặc tải lại trang. Bên dưới là cùng hình đó dưới dạng ảnh tĩnh.",
    retry: "Thử lại", lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.",
    zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn",
    c_med: "Giá trung vị, {c}", c_rest: "Giá trung vị, những người bán khác", c_gap: "Chênh lệch", c_share: "Tỷ trọng của {c} trong tin đăng của từ khóa",
    c_spread: "Mức chênh giá (đầu đắt so với đầu rẻ)", c_pers: "Tin đăng cho phép cá nhân hóa", c_n: "Số tin đăng", c_p50: "Giá trung vị",
    c_p10: "Gần đầu rẻ của dải giá (phân vị 10)", c_p90: "Gần đầu đắt của dải giá (phân vị 90)",
    band: "Khoảng giá", b_lo: "Một phần ba rẻ nhất", b_mid: "Một phần ba giữa", b_hi: "Một phần ba đắt nhất", b_all: "Tất cả", c_col: "{c}", r_col: "Người bán khác",
    click: "Bấm để xem từ khóa này ở các thẻ bên dưới.", rank_lab: "#{k} {t} · {v}", go_link: "Góc nhìn người bán cho {t} ↓"
  });
  var stage = hero.querySelector(".ec-stage"), bigEl = hero.querySelector(".ec-big"), headEl = hero.querySelector(".ec-head"),
    subEl = hero.querySelector(".ec-sub"), ctl = hero.querySelector(".ec-ctl"), navEl = hero.querySelector(".ec-stepnav"),
    cardHost = hero.querySelector(".ec-cardhost"), keyEl = hero.querySelector(".ec-key");
  if (!keyEl) { keyEl = E.el("div", "ec-key"); stage.parentNode.insertBefore(keyEl, stage.nextSibling); }
  var S = null, view = "", ext = "both", hov = -1, M, nT, intro = false, dragged = false, sp = null, goEl = null, goId = null;
  var VIEWS = ["spread", "ext", "who"];
  E._hero = { get S() { return S; }, get view() { return view; } };

  // ---------------------------------------------------------------- rows and text
  function order0() { var o = []; for (var i = 0; i < nT; i++) o.push(i); return o; }   // terms.json is cheapest first
  function cc() { return E.ridges.countries[E.st.c]; }
  function ranked() {
    var C = cc(), d = E.meta.thresholds.dot_n;
    var ok = E.terms.filter(function (t) { return C.t[t.i].n >= d; });
    if (!ok.length) ok = E.terms.filter(function (t) { return C.t[t.i].n > 0; });
    ok.sort(function (a, b) {
      var x = C.t[a.i], y = C.t[b.i];
      return E.st.rk === "p" ? (y.p50 || 0) - (x.p50 || 0) : y.n - x.n || a.i - b.i;
    });
    if (E.st.top !== "all") ok = ok.slice(0, +E.st.top);
    return ok.map(function (t) { return t.i; });
  }
  function words() {
    var h = M.hero, cn = E.cname(E.st.c), C = cc(), tt = E.termById[h.tight], tw = E.termById[h.wide];
    if (view === "ext") return [E.t("big_and", { a: E.times(h.tight_spread), b: E.times(h.wide_spread) }),
      E.t("s3_h", { t1: E.times(h.tight_spread), a: E.tlabel(tt), t2: E.times(h.wide_spread), b: E.tlabel(tw) }), E.t("s3_s")];
    if (view === "who") return [E.t("big_of", { x: E.nf(C.below), y: E.nf(C.terms_10) }), E.t("s4_h", { c: cn, x: E.nf(C.below), y: E.nf(C.terms_10) }),
      E.t("s4_s", { c: cn, by: E.t(E.st.rk === "p" ? "by_p" : "by_n") })];
    return [E.times(h.median_spread), E.t("s2_h"), E.t("s2_s", { x: E.times(h.median_spread), n: E.nf(h.n) })];
  }
  function sw(cls, colr) { var s = E.el("span", "ec-sw " + cls); if (colr) s.style.background = colr; return s; }
  function key() {
    keyEl.textContent = "";
    var cn = E.cname(E.st.c), items;
    if (view === "who") items = [[sw("ec-sw-c"), E.t("k_c", { c: cn })], [sw("ec-sw-r"), E.t("k_r")], [sw("ec-sw-a"), E.t("k_arrow", { c: cn })]];
    else if (view === "ext") items = [[sw("ec-sw-c"), E.t("k_hl")], [sw("ec-sw-r"), E.t("k_fade")]];
    else items = [[sw("ec-sw-curve"), E.t("k_curve")], [sw("ec-sw-dot"), E.t("k_dot")], [sw("ec-sw-med"), E.t("k_med")]];
    items.forEach(function (it) { var s = E.el("span", "ec-ki"); s.appendChild(it[0]); s.appendChild(document.createTextNode(it[1])); keyEl.appendChild(s); });
  }
  function text() {
    if (!M || !view) return;
    var w = words(); bigEl.textContent = w[0]; headEl.textContent = w[1]; subEl.textContent = w[2];
    if (sp) sp.set(view);
    key(); goLink();
    if (S) S.box.setAttribute("aria-label", w[1]);
  }

  // ---------------------------------------------------------------- what each view shows
  function apply(fast) {
    if (!S) return;
    var ms = fast || E.reduced() ? 0 : 1, cam;
    ctl.hidden = view !== "who"; hero.classList.toggle("ec-x", view === "who");
    S.resize();   // the controls change the stage height: fit the camera to the new size
    S.rows(view === "who" ? ranked() : order0(), view === "who" && !fast ? 700 : 0);
    cam = S.home();
    var first = !intro; intro = true;
    (S.order || []).forEach(function (i) { S.rowAlpha(i, 1); });
    if (view === "who") {
      S.country(E.st.c);
      S.to({ rain: 1, rise: 1, pa: 0.5, fill: 0, line: 0, med: 0 }, 400 * ms);
      S.to({ split: 1, arrow: 1 }, 900 * ms);
      if (!dragged) S.to(cam, 900 * ms);
    } else {
      if (first && ms) {   // first sight: the dots drop into place and the curves rise under them
        S.to({ rain: 0, rise: 0, fill: 0, line: 0, med: 0, split: 0, arrow: 0, pa: 1 }, 0);
        S.to({ rain: 1 }, 1600); S.to({ rise: 1 }, 1400, 700);
        S.to({ fill: 1, line: 1, pa: 0.5 }, 900, 1500);
        S.to({ med: view === "spread" ? 1 : 0 }, 700, 2100);
      } else {
        S.to({ rain: 1, rise: 1, split: 0, arrow: 0 }, 300 * ms);
        S.to({ fill: 1, line: 1, pa: 0.5 }, 700 * ms);
        S.to({ med: view === "spread" ? 1 : 0 }, 500 * ms);
      }
      if (view === "ext") {
        var a = E.termById[M.hero.tight].i, b = E.termById[M.hero.wide].i;
        for (var j = 0; j < nT; j++) S.rowAlpha(j, j === a || j === b ? 1 : 0.1);
        if (ext !== "both") {
          var ti = ext === "a" ? a : b;
          S.to({ yaw: -0.2, pitch: 0.5, dist: cam.dist * 0.6, tx: S.median(ti) * 0.6, ty: 0.7, tz: S.rowZ(ti) }, 1200 * ms);
        } else S.to(cam, 900 * ms);
      } else S.to(cam, 900 * ms);
      dragged = false;
    }
    S.lift(-1);
    extPills();
    E.hs.set("v", view === "spread" ? null : view);
    E.hs.set("step", null);
  }
  function go(v) {
    if (v === view) return;
    view = v; text(); apply(); E.tip.hide(); cardHost.textContent = "";
  }

  // ---------------------------------------------------------------- tabs and controls
  function nav() {   // EC.stepper in place of the old chip row, with the shared Light | Dark switch at its end
    sp = E.stepper({ scope: hero, steps: VIEWS.map(function (v) { return { k: v, label: function () { return E.t("v_" + v); } }; }), cur: view, onGo: function (v) { go(v); } });
    navEl.parentNode.replaceChild(sp.el, navEl); navEl = sp.el;
    var tsw = E.themeSwitch(null); sp.el.parentNode.insertBefore(tsw, sp.el.nextSibling);   // own line: the chip row scrolls sideways on phones
    text();
  }
  E.onTheme(function () { if (S && S.theme) S.theme(E.theme()); if (S) S.dirty(); goLink(); drawFlat(); });
  function goLink() {   // a plain link to the Seller-insights tab for the term last clicked (R1: the reader clicks it)
    if (!goEl) { goEl = E.el("p", "ec-golink"); goEl.hidden = true; cardHost.parentNode.insertBefore(goEl, cardHost); }
    goEl.textContent = ""; var t = goId && E.termById[goId];
    goEl.hidden = !t; if (!t) return;
    var a = E.el("a", null, E.t("go_link", { t: E.tlabel(t) })); a.href = "#ec-tabs";
    a.addEventListener("click", function () { E.set("tab", "seller"); });
    goEl.appendChild(a);
  }
  function seg(label, opts, cur, fn) {
    var w = E.el("div", "ec-seg");
    if (label) w.appendChild(E.el("span", "ec-seg-l", label));
    var g = E.el("div", "se-seg"); g.setAttribute("role", "group"); if (label) g.setAttribute("aria-label", label);
    opts.forEach(function (o) {
      var b = E.el("button", null, o[1]); b.type = "button"; b.setAttribute("aria-pressed", String(o[0] === cur));
      b.addEventListener("click", function () { fn(o[0]); }); g.appendChild(b);
    });
    w.appendChild(g); return w;
  }
  var extBox = null;
  function extPills() {
    if (!extBox) { extBox = E.el("div", "ec-extpills"); stage.appendChild(extBox); }
    extBox.textContent = ""; extBox.hidden = view !== "ext";
    if (view !== "ext" || !M) return;
    extBox.appendChild(seg("", [["both", E.t("ext_both")], ["a", E.tlabel(E.termById[M.hero.tight])], ["b", E.tlabel(E.termById[M.hero.wide])]], ext,
      function (k) { ext = k; apply(); }));
  }
  function controls() {
    ctl.textContent = "";
    var row = E.el("div", "ec-crow"), chips = E.el("div", "ec-cchips");
    var list = [M.default_country, "VN"];
    if (list.indexOf(E.st.c) < 0) list.push(E.st.c);
    list.forEach(function (iso) {
      var C = E.ridges.countries[iso]; if (!C) return;
      var b = E.el("button", "ec-cchip", iso === "VN" ? E.t("vn_chip", { n: E.nf(C.n) }) : E.cname(iso)); b.type = "button";
      b.setAttribute("aria-pressed", String(iso === E.st.c));
      b.addEventListener("click", function () { E.set("c", iso); });
      chips.appendChild(b);
    });
    var inp = E.el("input", "ec-cfind"); inp.type = "search"; inp.placeholder = E.t("c_find"); inp.setAttribute("aria-label", E.t("c_find"));
    var dl = E.el("datalist"); dl.id = "ec-clist";
    Object.keys(E.ridges.countries).map(function (k) { return [E.cname(k), k]; }).sort(function (a, b) { return a[0].localeCompare(b[0], E.lang()); })
      .forEach(function (p) { var o = E.el("option"); o.value = p[0]; dl.appendChild(o); });
    inp.setAttribute("list", "ec-clist");
    var fold = function (s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").toLowerCase().trim(); };
    inp.addEventListener("change", function () {
      var q = fold(inp.value); if (!q) return;
      var ks = Object.keys(E.ridges.countries);
      var hit = ks.filter(function (k) { var c = E.cByIso[k]; return c && (fold(c.name_en) === q || fold(c.name_vi) === q || k.toLowerCase() === q); })[0] ||
        ks.filter(function (k) { var c = E.cByIso[k]; return c && (fold(c.name_en).indexOf(q) === 0 || fold(c.name_vi).indexOf(q) === 0); })[0];
      if (hit) { E.set("c", hit); inp.value = ""; }
    });
    chips.appendChild(inp); chips.appendChild(dl); row.appendChild(chips);
    row.appendChild(seg(E.t("rank"), [["n", E.t("r_n")], ["p", E.t("r_p")]], E.st.rk, function (v) { E.set("rk", v); }));
    row.appendChild(seg(E.t("show"), [["5", E.t("top5")], ["8", E.t("top8")], ["all", E.t("topall")]], E.st.top, function (v) { E.set("top", v); }));
    ctl.appendChild(row);
    if (E.st.c === "VN") ctl.appendChild(E.el("p", "ec-vnwhy", E.t("vn_why", { n: E.nf(E.ridges.countries.VN.n) })));
  }
  ["c", "rk", "top"].forEach(function (k) { E.on(k, function () { controls(); text(); if (view === "who") apply(); drawFlat(); }); });

  // ---------------------------------------------------------------- overlay: axis, row labels, leaders, gaps
  var PAL = { dark: ["#f4f1e8", "#9fb0bd", "rgba(11,22,32,0.92)"], light: ["#23272b", "#5d6266", "rgba(250,249,245,0.94)"] }, TXT, MUT, HALO;
  function pal() { var p = PAL[S && S.themeNow ? S.themeNow() : E.theme()] || PAL.dark; TXT = p[0]; MUT = p[1]; HALO = p[2]; }
  function tink(ti) { return E.tcol ? E.tcol(E.terms[ti], "txt") : TXT; }
  var boxes = []; E._hero.boxes = function () { return boxes; };   // label boxes of the last frame (QA overlap test)
  function lab(ctx, s, x, y, al, colr, wt, sz) {
    ctx.font = (wt || "") + " " + (sz || 12) + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = al || "left";
    var tw = ctx.measureText(s).width, bx0 = al === "right" ? x - tw : al === "center" ? x - tw / 2 : x; boxes.push({ t: s, x0: bx0, x1: bx0 + tw, y0: y - (sz || 12) / 2, y1: y + (sz || 12) / 2 });
    ctx.lineWidth = 4; ctx.lineJoin = "round"; ctx.strokeStyle = HALO; ctx.strokeText(s, x, y);
    ctx.fillStyle = colr || TXT; ctx.fillText(s, x, y);
    return ctx.measureText(s).width;
  }
  function overlay() {
    if (!S) return;
    var ov = S.ov, ctx = ov.getContext("2d"), d = S.dpr, st = S.st;
    pal();
    ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, S.w, S.h); ctx.textBaseline = "middle"; boxes = [];
    S.ticks.forEach(function (tk) {
      var p = S.project(tk.x, 0, S.axisZ + 0.15);
      var s = E.vi() ? E.nf(tk.v) + " " + E.t("ax_pre") : E.t("ax_pre") + E.nf(tk.v);
      ctx.font = "12px 'Be Vietnam Pro', system-ui, sans-serif"; var hw = ctx.measureText(s).width / 2 + 4;
      if (p[2] < 1) lab(ctx, s, Math.max(hw, Math.min(S.w - hw, p[0])), p[1] + 12, "center", MUT);
    });
    var pa = S.project(S.W, 0, S.axisZ + 0.15);
    lab(ctx, E.t("axis") + " →", Math.min(S.w - 8, pa[0]), pa[1] + (E.phone() ? 46 : 30), "right", MUT);
    var rows = (S.order || []).filter(function (ti) { return S.rowA(ti) > 0.5; });
    var ys = rows.map(function (ti) { return [ti, S.project(-S.W, 0, S.rowZ(ti))]; });
    var gap = 1e9; for (var i = 1; i < ys.length; i++) gap = Math.min(gap, Math.abs(ys[i][1][1] - ys[i - 1][1][1]));
    var phone = E.phone(), C = cc();
    if (view === "who") {
      var full = gap >= 16 && !phone;
      ys.forEach(function (r, k) {
        var t = E.terms[r[0]], row = C.t[r[0]];
        var v = E.st.rk === "p" ? E.usd(row.p50) : E.nf(row.n);
        var s = full ? E.t("rank_lab", { k: k + 1, t: E.tlabel(t), v: v }) : E.tlabel(t);
        if (phone) lab(ctx, s, r[1][0] + 2, r[1][1] - 7, "left", tink(r[0]), hov === r[0] ? "700" : "500");
        else lab(ctx, s, Math.max(4, r[1][0] - 8), r[1][1] - 4, r[1][0] - 8 - ctx.measureText(s).width < 4 ? "left" : "right", tink(r[0]), hov === r[0] ? "700" : "500");
      });
    } else if (view === "spread") {
      ys.forEach(function (r, k) {
        if (gap < 11 && k % 2 && hov !== r[0]) return;
        if (phone && gap < 22 && k % Math.ceil(22 / Math.max(1, gap)) && hov !== r[0]) return;
        var c = tink(r[0]), w = hov === r[0] ? "700" : "500";
        if (phone) lab(ctx, E.tlabel(E.terms[r[0]]), r[1][0] + 2, r[1][1] - 6, "left", c, w);
        else lab(ctx, E.tlabel(E.terms[r[0]]), r[1][0] - 8, r[1][1] - 3, "right", c, w);
      });
    } else {   // ext: leader labels on the narrowest and widest terms
      var dy = phone ? 26 : 38;
      [M.hero.tight, M.hero.wide].forEach(function (id, j) {
        if (ext === "a" && j === 1 || ext === "b" && j === 0) return;
        var t = E.termById[id], ti = t.i, x = S.median(ti), pk = S.peak(ti) * st.rise;
        var a = S.project(x, pk + 0.05, S.rowZ(ti)), b = [a[0], a[1] - dy];
        ctx.strokeStyle = tink(ti); ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        var s = E.t("apart", { t: E.tlabel(t), x: E.times(t.spread) });
        ctx.font = "600 13px 'Be Vietnam Pro', system-ui, sans-serif"; var w = ctx.measureText(s).width;
        lab(ctx, s, Math.max(6 + w / 2, Math.min(S.w - 6 - w / 2, b[0])), b[1] - 9, "center", tink(ti), "600", 13);
      });
    }
    if (view === "who" && st.arrow > 0.5) {   // signed gaps at the arrow heads
      var withA = rows.filter(function (ti) { var f = S.info(ti); return f && f.gap != null; });
      var show = gap >= 13 ? withA : withA.slice().sort(function (a, b) { return Math.abs(S.info(b).gap) - Math.abs(S.info(a).gap); }).slice(0, phone ? 3 : 6);
      show.forEach(function (ti) {
        var f = S.info(ti), p = S.project(f.x1, 0, S.rowZ(ti) + 0.16), s = E.spct(f.gap), al = f.x1 >= f.x0 ? "left" : "right", x = p[0] + (f.x1 >= f.x0 ? 6 : -6);
        ctx.font = "600 12px 'Be Vietnam Pro', system-ui, sans-serif"; var tw = ctx.measureText(s).width, x0 = al === "left" ? x : x - tw;
        if (boxes.some(function (q) { return x0 < q.x1 + 2 && x0 + tw > q.x0 - 2 && p[1] - 7 < q.y1 && p[1] + 7 > q.y0; })) return;   // no label over another
        lab(ctx, s, x, p[1] + 1, al, TXT, "600");
      });
    }
  }

  // ---------------------------------------------------------------- hover card
  function card(ti) {
    var t = E.terms[ti], o = { h: E.tlabel(t), sub: E.note(t), rows: [], m: [] };
    if (view !== "who") {
      o.rows.push([E.t("c_n"), E.nf(t.n)], [E.t("c_p10"), E.usd(t.p10)], [E.t("c_p50"), E.usd(t.p50)], [E.t("c_p90"), E.usd(t.p90)],
        [E.t("c_spread"), E.times(t.spread)], [E.t("c_pers"), E.pct(t.share_personalisable)]);
      o.m.push(E.t("click")); return o;
    }
    var C = cc(), row = C.t[ti], rest = row.r, cn = E.cname(E.st.c), th = M.thresholds;
    if (row.n >= th.dot_n) {
      o.rows.push([E.t("c_med", { c: cn }), E.usd(row.p50)], [E.t("c_rest"), E.usd(rest.p50)], [E.t("c_gap"), E.spct(row.p50 / rest.p50 - 1)]);
      if (row.n < th.ridge_n) o.m.push(E.t("few"));
      var tb = E.el("table", "ec-ctab"), hd = E.el("tr");
      [E.t("band"), E.t("c_col", { c: cn }), E.t("r_col"), E.t("b_all")].forEach(function (s) { hd.appendChild(E.el("th", null, s)); });
      tb.appendChild(hd);
      ["b_lo", "b_mid", "b_hi"].forEach(function (k, j) {
        var tr = E.el("tr"); [E.t(k), E.nf(row.b[j]), E.nf(rest.b[j]), E.nf(row.b[j] + rest.b[j])].forEach(function (s) { tr.appendChild(E.el("td", null, s)); }); tb.appendChild(tr);
      });
      var tr2 = E.el("tr"); [E.t("b_all"), E.nf(row.n), E.nf(rest.n), E.nf(row.n + rest.n)].forEach(function (s) { tr2.appendChild(E.el("td", null, s)); }); tb.appendChild(tr2);
      o.table = tb;
    } else o.m.push(E.t("notyet"));
    o.rows.push([E.t("c_share", { c: cn }), E.pct(row.n / t.n, 1)], [E.t("c_spread"), E.times(t.spread)]);
    o.m.push(E.t("click"));
    return o;
  }
  function hover(ti, ev) {
    if (ti === hov) { if (ti >= 0 && ev && !E.phone()) E.tip.show(ev, E.tcard(card(ti))); return; }
    hov = ti;
    if (!S) return;
    S.lift(ti);
    var a = E.termById[M.hero.tight].i, b = E.termById[M.hero.wide].i;
    (S.order || []).forEach(function (i) {
      var base = view === "ext" && i !== a && i !== b ? 0.1 : 1;
      S.rowAlpha(i, ti < 0 ? base : i === ti ? 1 : Math.min(base, 0.3));
    });
    S.dirty();
    if (ti < 0) { E.tip.hide(); return; }
    if (E.phone()) { cardHost.textContent = ""; cardHost.appendChild(E.tcard(card(ti))); }
    else if (ev) E.tip.show(ev, E.tcard(card(ti)));
  }

  // ---------------------------------------------------------------- gestures: turn, zoom, reset (every view)
  function gestures(box) {
    var down = null;
    box.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY, yaw: S.st.yaw, pitch: S.st.pitch, moved: false }; });
    window.addEventListener("pointerup", function () { setTimeout(function () { down = null; }, 0); });
    box.addEventListener("pointermove", function (e) {
      var r = box.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
      if (down && e.buttons) {
        var dx = e.clientX - down.x, dy = e.clientY - down.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) { down.moved = true; dragged = true; }
        if (down.moved) {
          S.to({ yaw: Math.max(-0.8, Math.min(0.8, down.yaw - dx * 0.005)), pitch: Math.max(0.12, Math.min(1.1, down.pitch + dy * 0.004)) }, 0);
          E.tip.hide(); return;
        }
      }
      if (e.pointerType === "touch") return;
      hover(S.hit(px, py), e);
    });
    box.addEventListener("pointerleave", function () { if (!down) hover(-1); });
    box.addEventListener("click", function (e) {
      if (down && down.moved) return;
      var r = box.getBoundingClientRect(), ti = S.hit(e.clientX - r.left, e.clientY - r.top);
      if (ti < 0) return;
      if (e.pointerType === "touch" || E.phone()) { if (hov !== ti) { hover(ti, e); return; } }
      E.set("term", E.terms[ti].id); E.set("tab", "seller");   // the tab below follows; the page does not move
      goId = E.terms[ti].id; goLink();
    });
    function reset() { dragged = false; S.to(S.home(), E.reduced() ? 0 : 600); if (view === "ext") apply(); }
    box.addEventListener("dblclick", reset);
    var z = E.el("div", "ec-zoom");
    [["+", "zin", 1 / 1.2], ["−", "zout", 1.2], ["⟲", "reset", 0]].forEach(function (b) {
      var btn = E.el("button", "se-btn", b[0]); btn.type = "button"; btn.setAttribute("aria-label", E.t(b[1])); btn.title = E.t(b[1]); btn.dataset.k = b[1];
      btn.addEventListener("click", function () {
        if (!b[2]) { reset(); return; }
        var f = S.fit(); S.to({ dist: Math.max(f * 0.4, Math.min(f * 1.6, S.st.dist * b[2])) }, E.reduced() ? 0 : 300);
      });
      z.appendChild(btn);
    });
    box.appendChild(z);
  }

  // ---------------------------------------------------------------- start, WebGL refused, retry
  var note = null, flat = null, busy = false;
  function noGL() {
    if (note) return;
    note = E.el("div", "ec-nogl se-text");
    var p = E.el("p", null, E.t("nogl")), b = E.el("button", "se-btn ec-retry", E.t("retry")); b.type = "button";
    b.addEventListener("click", start); note.appendChild(p); note.appendChild(b); stage.appendChild(note);
    flat = E.el("div", "ec-flat"); stage.appendChild(flat);
    drawFlat();
    setTimeout(start, 1500);
  }
  document.addEventListener("visibilitychange", function () { if (!document.hidden && note) start(); });
  function start() {
    if (S || busy) return;
    if (!E.glOK()) { noGL(); return; }
    busy = true;
    E.scene(stage).then(function (s) {
      busy = false; S = s;
      if (note) { note.remove(); note = null; } if (flat) { flat.remove(); flat = null; }
      var lost = E.el("p", "ec-lost se-text", E.t("lost")); lost.hidden = true; S.box.appendChild(lost);
      S.onLost = function () { lost.hidden = !S.lost; };
      S.onFrame = overlay;
      gestures(S.box);
      S.box.setAttribute("role", "img"); S.box.setAttribute("aria-label", headEl.textContent);
      if (extBox) stage.appendChild(extBox);
      apply(E.reduced());
    }).catch(function (e) { busy = false; E.warn(e); noGL(); });
  }
  E.onLang(function () {
    if (M) { controls(); text(); extPills(); } if (S) S.dirty();
    if (note) { note.querySelector("p").textContent = E.t("nogl"); note.querySelector("button").textContent = E.t("retry"); }
    if (S) S.box.querySelectorAll(".ec-zoom button").forEach(function (b) { b.setAttribute("aria-label", E.t(b.dataset.k)); b.title = E.t(b.dataset.k); });
    drawFlat();
  });
  function drawFlat() { if (flat && E.flat) E.flat(flat, E.st.c, E.phone() ? 5 : 8); }
  E.fitWidth(stage, drawFlat);

  E.core().then(function () {
    M = E.meta; nT = E.terms.length;
    try { localStorage.removeItem("ec-hero-theme"); } catch (e) { /* the old per-hero key (v2.0) is retired: EC.theme() decides */ }
    var v = E.hs.get("v"), old = E.hs.get("step");
    view = VIEWS.indexOf(v) >= 0 ? v : old === "5" || old === "4" ? "who" : old === "3" ? "ext" : "spread";
    nav(); controls(); text(); extPills();
    var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); start(); } }, { rootMargin: "100px 0px" });
    io.observe(hero);
  }).catch(function (e) { E.warn(e); hero.classList.add("ec-failed"); });
})();
