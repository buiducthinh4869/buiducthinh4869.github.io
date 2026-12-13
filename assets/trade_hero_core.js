/* Trade atlas hero (trade.html), part 1 of 6: shared core on TA.H (data, palette, text, dot allocation).
   The hero replaces the opening skyline on trade.html; research.html shows its globe (trade_hero_teaser.js). Data: data/trade_hero/,
   written by D:\Trade Atlas\scripts\s13-s16 (never edit by hand). Values in the hero files are million US$.
   Files: trade_hero_core.js (this), trade_hero_globe.js (three.js globe), trade_hero_story.js (steps, buttons, land
   and legend), trade_hero_shock.js (index chart and Before | After | Change of steps 1 to 4), trade_hero_look.js
   (look-back chart, step 5), trade_hero_panel.js (explore, step 6; hover and tap). Text in TA.add (EN, VI). */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  var X = T.H = { D: "data/trade_hero/" };
  X.G = ["agri", "fuel", "tex", "metal", "mach", "veh", "oth"];
  // Okabe-Ito based, lightened for the dark ocean (contrast 6.1 to 13.2 against #0d1b26; min dE76 10.6 under
  // deutan, protan and tritan simulation; see notes_hero.md). Round 2: the two largest groups sit on opposite sides of
  // the colour wheel: machinery and electronics sky blue, fuels orange (metals took the yellow).
  // Two themes (Thinh, 2026-12-14): dark (default, the navy stage) and light (paper tones), switched by the reader
  // (Dark | Light in the hero's header; hash th=light; remembered in localStorage). The research teaser is always dark.
  // Dark: land in five quiet blue-grey tones (political colouring, data/trade_hero/country_tone.json); the lightest has
  // contrast 3.3 against the darkest dot colour. Exports: one hue, log scale. Change: blue = rose, orange = fell, grey near 0.
  // Light: product colours found by search so that each has contrast >= 3 on every land and sea tone and every pair stays
  // apart (CIELAB distance >= 16) for normal vision and under deutan, protan and tritan simulation (the dark set: >= 15).
  X.THEMES = {
    dark: {
      GCOL: ["#33c08d", "#e69f00", "#e48bbd", "#f0e442", "#56b4e9", "#8f8cff", "#d9d2c3"],
      TONES: ["#1d2931", "#203237", "#2e3841", "#314148", "#3d4851"], EXPR: ["#18262a", "#245a5c"], SELF: "#46535c",
      DIVR: ["#f28e2b", "#c98a5a", "#8d98a3", "#5d9ccc", "#3f8fe0"], NEWC: "#5b6773", BGC: "#56616b",
      LCOL: ["#f4f1e8", "#e8a33d", "#56b4e9", "#cc79a7", "#33c08d", "#8f8cff"], TARGET: "#ff4b4b", COMP: "#f4f1e8", REF: "#6c7883",
      OCEAN: "#0d1b26", SPACE: "#081118", LAND: "#1c2c39", BORDER: "#8397aa", NAME: "#cbd6df", SHARE: "#9cc3d6",
      OVL: "#f4f1e8", OVD: "rgba(8,17,24,.95)", HALO: "#dfe6ea", BGR: "#a9bccb", FLASH: "#fff1e6", NOEX: "#121c22",
      INK: "#f4f1e8", NHALO: "rgba(8, 17, 24, 0.9)", RIM: 0.55
    },
    light: {
      GCOL: ["#237c3f", "#a66419", "#a92c8b", "#444f57", "#1a6dc4", "#602cbe", "#716e65"],
      TONES: ["#ebe6da", "#e5dfd1", "#efeadf", "#e1dccf", "#e8e2d5"], EXPR: ["#ece7dc", "#5f9799"], SELF: "#d6cebc",
      DIVR: ["#c25e00", "#a87650", "#8a8f93", "#3f7fb5", "#1f5fb0"], NEWC: "#6b6f72", BGC: "#a39d8f",
      LCOL: ["#23272b", "#a8650a", "#1f6fb0", "#a8457f", "#0e7f5c", "#5a4ac4"], TARGET: "#d62f2f", COMP: "#23272b", REF: "#8a8f93",
      OCEAN: "#d5e2e8", SPACE: "#f3f0e8", LAND: "#ebe6da", BORDER: "#b3ac9c", NAME: "#5e5a52", SHARE: "#2f6f8a",
      OVL: "#23272b", OVD: "rgba(250,249,245,.95)", HALO: "#23272b", BGR: "#6b6f72", FLASH: "#d62f2f", NOEX: "#e2ddd0",
      INK: "#23272b", NHALO: "rgba(239, 234, 223, 0.9)", RIM: 0.85
    }
  };
  var thFns = [];
  X.onTheme = function (fn) { thFns.push(fn); };
  X.setTheme = function (k, quiet) {
    k = X.THEMES[k] ? k : "dark"; Object.assign(X, X.THEMES[k]); X.theme = k;
    X.DIV = d3.scaleLinear().domain([-0.6, -0.3, 0, 0.3, 0.6]).range(X.DIVR).clamp(true);
    if (!quiet) thFns.forEach(function (fn) { fn(k); });
  };
  X.pc = function (c) { return c; };   // charts in the panel share the stage's background, so they take the dot colours as they are
  X.savedTheme = function () {
    var h = T.hs && T.hs.get("th"); if (h) return h;
    try { return localStorage.getItem("ta-hero-theme") || "dark"; } catch (e) { return "dark"; }
  };
  X.setTheme(document.getElementById("ta-hero") ? X.savedTheme() : "dark", true);

  // ------------------------------------------------------------------ which globe this device gets (2026-12-14)
  // full: WebGL as built; lite: WebGL with half the dots, a 2048 px land texture, no antialiasing, pixel ratio <= 1.25
  // (integrated or software GPUs, phones, 4 GB of memory or less, or one GPU reset in the last 7 days); flat: the
  // Canvas 2D globe (no WebGL 2, or two resets in 7 days). Hash gl=full|lite|flat forces one.
  X.glOK = function () {   // the probe context is given back at once (Chrome keeps about 16 live WebGL contexts)
    try {
      var g = document.createElement("canvas").getContext("webgl2"); if (!g) return false;
      var d = g.getExtension("WEBGL_debug_renderer_info"); X.gpu = String((d && g.getParameter(d.UNMASKED_RENDERER_WEBGL)) || g.getParameter(g.RENDERER) || "");
      var x = g.getExtension("WEBGL_lose_context"); if (x) x.loseContext();
      return true;
    } catch (e) { return false; }
  };
  X.GLKEY = "ta-hero-gl";
  X.glLog = function (add) {   // GPU resets in this browser: {n, t}, forgotten after 7 days
    var o; try { o = JSON.parse(localStorage.getItem(X.GLKEY) || "{}"); } catch (e) { o = {}; }
    if (!o.t || Date.now() - o.t > 7 * 864e5) o = { n: 0, t: 0 };
    if (add) { o.n++; o.t = Date.now(); try { localStorage.setItem(X.GLKEY, JSON.stringify(o)); } catch (e) { /* private mode */ } }
    return o;
  };
  X.tier = function () {
    var h = T.hs && T.hs.get("gl"); if (h === "full" || h === "lite" || h === "flat") return h;
    if (!X.glOK()) return "flat";
    var n = X.glLog().n; if (n >= 2) return "flat";
    if (n >= 1 || X.phone() || (navigator.deviceMemory && navigator.deviceMemory <= 4) ||
      /intel|uhd|iris|hd graphics|mali|adreno|powervr|swiftshader|llvmpipe|basic render/i.test(X.gpu || "")) return "lite";
    return "full";
  };
  X.YEARS = d3.range(2012, 2025); X.Y0 = 2012; X.Y1 = 2024;
  X.SPEED = 1500;                      // km per second: the same speed for every dot
  X.SHOCKS = ["s301", "covid", "rus", "chip"];
  X.SHOCKY = { s301: 2018.5, covid: 2020.2, rus: 2022.15, chip: 2022.8 };
  X.mq = function (q) { return !!(window.matchMedia && matchMedia(q).matches); };
  X.phone = function () { return X.mq("(max-width: 599px)"); };
  X.touch = function () { return !!(window.matchMedia && matchMedia("(hover: none) and (pointer: coarse)").matches); };
  X.reduced = T.reduced;

  T.add({
    g_agri: "Food and farm goods", g_fuel: "Fuels, minerals, chemicals, plastics", g_tex: "Textiles, apparel, footwear",
    g_metal: "Metals, stone, glass", g_mach: "Machinery and electronics", g_veh: "Transport equipment", g_oth: "Other: wood, paper, instruments",
    h_unit: "1 dot ≈ {u} of trade a year", h_unitk: "1 dot ≈ {u} a year of this product", h_col: "Colour: product group",
    h_skip: "Skip, explore now", h_next: "Next step", h_prev: "Previous step", h_restart: "Back to the story",
    h_rm: "Moving dots are off: your device asks for less motion. Line width shows the value.",
    h_nogl: "The browser did not give this view WebGL 2 just now. Try again or reload the page. The panel beside it shows the same shares.", h_retry: "Try again",
    h_2d: "2D", h_3d: "3D", h_turn: "Turn", h_zin: "Zoom in", h_zout: "Zoom out", h_view: "View", h_theme: "Background", h_flat: "Simple view: this device draws the globe without 3D graphics.", h_try3d: "Try the 3D globe", h_lost: "The graphics card was reset. The globe comes back by itself in a moment.", h_dark: "Dark", h_light: "Light",
    h_hint: "One finger turns the globe. Two fingers zoom. Tap a flow or a country for its values.",
    h_flow: "{e} → {i}", h_val: "Value:", h_shr: "Share of {i} imports of this group:", h_shrk: "Share of {i} imports of this product:",
    h_chg: "Change since {a}:", h_new: "new since {a}", h_cty: "{c}, {y}", h_x: "Exports:", h_m: "Imports:",
    h_only: "Only the flows of {c} are shown.",
    h_alt: "Globe of world trade: moving dots are flows between countries, coloured by product group; the year is {y}.",
    k_t: "Flows named in the step", k_c: "The same goods on other routes", k_r: "Goods left off the lists", k_o: "Other trade",
    m_tn: "US$ {v} tn", m_bn: "US$ {v} bn"
  }, {
    g_agri: "Nông sản và thực phẩm", g_fuel: "Nhiên liệu, khoáng sản, hóa chất, nhựa", g_tex: "Dệt may, da giày",
    g_metal: "Kim loại, đá, thủy tinh", g_mach: "Máy móc và điện tử", g_veh: "Phương tiện vận tải", g_oth: "Khác: gỗ, giấy, dụng cụ",
    h_unit: "1 chấm ≈ {u} thương mại mỗi năm", h_unitk: "1 chấm ≈ {u} mỗi năm của sản phẩm này", h_col: "Màu: nhóm hàng",
    h_skip: "Bỏ qua, khám phá ngay", h_next: "Bước sau", h_prev: "Bước trước", h_restart: "Quay lại câu chuyện",
    h_rm: "Chấm chạy đã tắt: thiết bị của bạn yêu cầu giảm chuyển động. Độ dày đường thể hiện giá trị.",
    h_nogl: "Trình duyệt chưa cấp WebGL 2 cho hình này. Hãy thử lại hoặc tải lại trang. Bảng bên cạnh cho thấy cùng các thị phần.", h_retry: "Thử lại",
    h_2d: "2D", h_3d: "3D", h_turn: "Xoay", h_zin: "Phóng to", h_zout: "Thu nhỏ", h_view: "Kiểu xem", h_theme: "Nền", h_flat: "Chế độ đơn giản: thiết bị này vẽ quả cầu không dùng đồ họa 3D.", h_try3d: "Thử quả cầu 3D", h_lost: "Card đồ họa vừa khởi động lại. Quả cầu sẽ tự hiện lại sau giây lát.", h_dark: "Tối", h_light: "Sáng",
    h_hint: "Một ngón tay để xoay quả cầu. Hai ngón tay để phóng to. Chạm vào một luồng hoặc một nước để xem số liệu.",
    h_flow: "{e} → {i}", h_val: "Giá trị:", h_shr: "Thị phần trong nhập khẩu nhóm hàng này của {i}:", h_shrk: "Thị phần trong nhập khẩu sản phẩm này của {i}:",
    h_chg: "Thay đổi so với {a}:", h_new: "mới so với {a}", h_cty: "{c}, {y}", h_x: "Xuất khẩu:", h_m: "Nhập khẩu:",
    h_only: "Chỉ hiện các luồng của {c}.",
    h_alt: "Quả cầu thương mại thế giới: các chấm chạy là dòng hàng giữa các nước, tô màu theo nhóm hàng; năm {y}.",
    k_t: "Luồng được nêu trong bước này", k_c: "Cùng loại hàng trên tuyến khác", k_r: "Hàng ngoài danh sách", k_o: "Thương mại khác",
    m_tn: "{v} nghìn tỷ US$", m_bn: "{v} tỷ US$"
  });
  X.gname = function (g) { return T.t("g_" + (typeof g === "number" ? X.G[g] : g)); };
  // money in million US$: "US$ 368 bn", "US$ 18.7 tn"
  X.m = function (v) {
    if (v == null) return "–";
    var a = Math.abs(v);
    if (a >= 1e6) return T.t("m_tn", { v: T.nf(v / 1e6, 1) });
    if (a >= 1e3) return T.t("m_bn", { v: T.nf(v / 1e3, a >= 1e5 ? 0 : 1) });
    return T.usd(v * 1e3);
  };
  X.sg = function (v, dp) { return v == null ? "–" : (v > 0 ? "+" : "") + T.nf(v * 100, dp == null ? 1 : dp) + "%"; };

  // ------------------------------------------------------------------ loading
  var cache = {};
  function retry(fn) { return fn().catch(function () { return new Promise(function (ok) { setTimeout(ok, 1200); }).then(fn); }); }
  X.load = function (name) {
    if (!cache[name]) {
      cache[name] = retry(function () {
        return fetch(X.D + name + ".json").then(function (r) { if (!r.ok) throw new Error(name + " " + r.status); return r.json(); });
      });
      cache[name].catch(function () { delete cache[name]; });
    }
    return cache[name];
  };
  X.flows = function (y) { return X.load("hero_flows_" + y); };

  // routes: decoded once, resampled to NS points evenly spaced along the way, so a dot moves at one speed
  var NS = 64;
  X.NS = NS;
  X.R = { idx: {}, len: [], ll: null, n: 0, cap: 0, kind: [] };
  function gcd(a, b) {   // great-circle distance in km between [lon, lat] points
    var r = Math.PI / 180, s1 = Math.sin((b[1] - a[1]) * r / 2), s2 = Math.sin((b[0] - a[0]) * r / 2);
    return 12742 * Math.asin(Math.min(1, Math.sqrt(s1 * s1 + Math.cos(a[1] * r) * Math.cos(b[1] * r) * s2 * s2)));
  }
  function addRoutes(obj) {
    var R = X.R, keys = Object.keys(obj.r).filter(function (k) { return R.idx[k] == null; }), q = obj.q || 10;
    var need = R.n + keys.length;
    if (need > R.cap) {
      var cap = Math.ceil(Math.max(need, R.cap * 1.5) / 32) * 32, nl = new Float32Array(cap * NS * 2);   // 32 routes per texture row
      if (R.ll) nl.set(R.ll);
      R.ll = nl; R.cap = cap;
    }
    keys.forEach(function (k) {
      var a = obj.r[k], pts = [[a[2] / q, a[3] / q]], x = a[2], y = a[3];
      for (var i = 4; i < a.length; i += 2) { x += a[i]; y += a[i + 1]; pts.push([x / q, y / q]); }
      var cum = [0];
      for (var j = 1; j < pts.length; j++) cum.push(cum[j - 1] + gcd(pts[j - 1], pts[j]));
      var L = cum[cum.length - 1] || 1, row = R.n, base = row * NS * 2, s = 0;
      for (var n = 0; n < NS; n++) {
        var d = L * n / (NS - 1);
        while (s < pts.length - 2 && cum[s + 1] < d) s++;
        var t = cum[s + 1] > cum[s] ? (d - cum[s]) / (cum[s + 1] - cum[s]) : 0;
        t = Math.max(0, Math.min(1, t));
        R.ll[base + n * 2] = pts[s][0] + (pts[s + 1 < pts.length ? s + 1 : s][0] - pts[s][0]) * t;
        R.ll[base + n * 2 + 1] = pts[s][1] + (pts[s + 1 < pts.length ? s + 1 : s][1] - pts[s][1]) * t;
      }
      R.idx[k] = row; R.len[row] = Math.max(a[1], L, 50); R.kind[row] = a[0]; R.n++;
    });
    R.ver = (R.ver || 0) + 1;
    return keys.length;
  }
  X.ready = Promise.all([X.load("hero_routes"), X.load("hero_shocks"), X.load("hero_country"), T.ready]).then(function (a) {
    addRoutes(a[0]); X.PTS = a[0].pts; X.SH = a[1]; X.CT = a[2];
    return X;
  });
  var moreP = null;
  X.moreRoutes = function () {
    if (!moreP) { moreP = X.load("hero_routes_x").then(function (o) { addRoutes(o); return X; }); moreP.catch(function () { moreP = null; }); }
    return moreP;
  };
  X.route = function (e, i) { var r = X.R.idx[e + "-" + i]; return r == null ? -1 : r; };

  // ------------------------------------------------------------------ dots: one value per dot, the same every year
  // land coloured by trade follows the page's Exports | Imports (T.st.tm): totals by country and year, thousand US$
  X.landSeries = function () { return (T.C && (T.st && T.st.tm === "imp" ? T.C.M : T.C.X)) || {}; };
  X.unit = function (base) { return base * (X.phone() ? 2.5 : X.lite ? 2 : 1); };   // lite and Canvas globes: half the dots
  // largest remainder: total dots = round(sum / unit); items [{v}] -> sets it.n
  X.alloc = function (items, unit, key) {
    key = key || "v";
    var tot = 0, rem = [];
    items.forEach(function (it, j) { var q = Math.max(0, it[key]) / unit; it.n = Math.floor(q); tot += q; rem.push([q - it.n, j]); });
    var left = Math.round(tot) - items.reduce(function (s, it) { return s + it.n; }, 0);
    rem.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
    for (var r = 0; r < left && r < rem.length; r++) items[rem[r][1]].n++;
    return Math.round(tot);
  };
  X.hash = function (s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ((h >>> 0) % 100000) / 100000; };

  // scene items for one year of all-goods flows: one item per pair and group
  X.allItems = function (f, opts) {
    opts = opts || {};
    var out = [];
    f.f.forEach(function (r) {
      var ri = X.route(r[0], r[1]);
      if (ri < 0) return;
      for (var g = 0; g < 7; g++) {
        var v = r[2 + g];
        if (v > 0) out.push({ key: r[0] + "-" + r[1] + "|" + g, e: r[0], i: r[1], g: g, v: v, route: ri, role: 0 });
      }
    });
    return out;
  };
  X.yi = function (y) { return y - X.Y0; };

  // ------------------------------------------------------------------ country names painted on the earth texture
  // They turn with the globe and fade on the far side. Size by land area; a name is drawn only where it fits its
  // country (the 30 largest exporters may run past their borders) and does not touch another name; countries named
  // by a callout are left out (hide). The globe widens a name by 1/cos(latitude), the Equal Earth map by the inverse
  // of its local aspect (asp).
  X.nameDrawer = function (feats, proj, TW, phone, asp) {
    var RAD = Math.PI / 180, NAME_AT = { VNM: [109.6, 15.2, 1] };   // Vietnam is too narrow: its name sits in the sea to its east
    var FS = phone ? [14, 19] : [14, 23], FSF = phone ? [40, 50] : [32, 42], nameList = null;
    function nameOrder() {
      var rank = {}, CX = T.C && T.C.X;
      if (nameList && nameList.ranked) return nameList;
      if (CX) Object.keys(CX).map(function (k) { var a = CX[k]; return [k, a[a.length - 1] || 0]; })
        .sort(function (a, b) { return b[1] - a[1]; }).slice(0, 30).forEach(function (r, n) { rank[r[0]] = n + 1; });
      nameList = feats.map(function (f) {
        var g = f.geometry, polys = !g ? [] : g.type === "MultiPolygon" ? g.coordinates : [g.coordinates], best = null, ba = -1;
        polys.forEach(function (c) { var pf = { type: "Polygon", coordinates: c }, a = d3.geoArea(pf); if (a > ba && a < 6) { ba = a; best = pf; } });
        return { k: f.properties.k, a: ba, b: best ? d3.geoBounds(best) : null, big: rank[f.properties.k] || 0 };
      }).filter(function (o) { return o.b && (X.PTS[o.k] || NAME_AT[o.k]); });
      nameList.ranked = !!CX;
      nameList.sort(function (p, q) {
        return (q.k === "VNM") - (p.k === "VNM") || (!!q.big - !!p.big) || (p.big && q.big ? p.big - q.big : q.a - p.a);
      });
      return nameList;
    }
    return function (tx, flat, hide) {
      var boxes = [], deg = TW / 360;
      nameOrder().forEach(function (o) {
        if (hide[o.k]) return;
        var at = NAME_AT[o.k], pt = at || X.PTS[o.k], name = T.cname(o.k);
        if (!pt || !name || name === o.k) return;
        var F = flat ? FSF : FS, cs = flat ? asp(pt[1]) : Math.max(0.3, Math.cos(pt[1] * RAD)), w = ((o.b[1][0] - o.b[0][0]) + 360) % 360 || 360, h = o.b[1][1] - o.b[0][1];
        var t = Math.max(0, Math.min(1, (Math.sqrt(o.a) - 0.08) / 0.45)), fs = Math.round(F[0] + (F[1] - F[0]) * t), tw = 0, ok = false;
        for (var tries = 0; tries < 2 && !ok; tries++, fs = F[0]) {
          tx.font = "500 " + fs + 'px "Be Vietnam Pro", system-ui, "Segoe UI", sans-serif';
          tw = tx.measureText(name).width / cs;
          ok = at || (tw / deg <= w * (o.big ? 2.6 : 1.1) && (o.big || fs / deg <= h * 1.3));
        }
        if (!ok) return;
        var c = proj([pt[0], pt[1]]), x0 = at ? c[0] : c[0] - tw / 2, pad = fs * 0.25;
        var bx = [x0 - pad, c[1] - fs * 0.6 - pad, x0 + tw + pad, c[1] + fs * 0.6 + pad];
        if (boxes.some(function (q) { return bx[0] < q[2] && bx[2] > q[0] && bx[1] < q[3] && bx[3] > q[1]; })) return;
        boxes.push(bx);
        tx.save(); tx.translate(x0, c[1]); tx.scale(1 / cs, 1);
        tx.textBaseline = "middle"; tx.textAlign = "left"; tx.lineJoin = "round";
        tx.globalAlpha = 0.9; tx.lineWidth = fs * 0.3; tx.strokeStyle = X.NHALO; tx.strokeText(name, 0, 0);
        tx.fillStyle = X.NAME; tx.fillText(name, 0, 0);
        tx.restore();
      });
    };
  };

  // ------------------------------------------------------------------ page-wide year: the hero's bar leads the others
  var yFns = [];
  X.onYear = function (f) { yFns.push(f); };
  X.setYear = function (y, src) { X.y = y; yFns.forEach(function (f) { try { f(y, src); } catch (e) { T.warn(e); } }); };
})();
