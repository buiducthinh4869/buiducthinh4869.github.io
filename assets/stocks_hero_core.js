/* Stock atlas hero "Market city" (stocks.html), part 1 of 6: shared core on SA.H.
   Theme (Dark default, Light), render tier (full / lite / flat, same logic as the Trade hero), three.js loader,
   city layout (squarified treemap of sectors, shelf-packed squares for stocks), height and colour rules, text.
   Data: data/stocks/hero.json (written only by vnquant atlas-export). Files: stocks_hero_core.js (this),
   _stage.js (camera, tweens, input, labels), _city.js (three.js), _flat.js (Canvas 2D), _story.js (steps),
   _panel.js (explore, hover, pins). Text in SA.add (EN, VI). */
(function () {
  "use strict";
  var S = window.SA; if (!S) return;
  var H = S.H = { HZ: ["month", "quarter", "year"], CW: 250, CD: 158, HMAX: 12, HCLAMP: 22, STREET: 17, PL: 0.9 };

  // ------------------------------------------------------------------ themes
  // Dark: ink-grey stage, ground a lighter slate so the dark brown top five keep a rim; Light: paper tones.
  // Others: neutral to light brown (above the market) or to light blue-grey (below). Top five and bottom five: SA.UPS, SA.DNS.
  H.THEMES = {
    dark: { NIGHT: 1, BG: "#0d1318", GR: "#1c2329", ROAD: "#252b31", GA: 0.55, INK: "#f4f1e8", MUT: "#b8c4cc", RIM: "#0c0f12", RIMA: 0.55, LAB: "rgba(16,21,26,.92)", PA: 0.3, NEU: "#cfcac0", UP: "#c58b57", DN: "#86a2b2", EDGE: "#566069", RING: ["#e0a56e", "#8fb4c8"],
      ROOF: "#4a3a33", STONE: "#a7a39a", WHITE: "#b9bcbd", DARKP: "#2c3237", GLASS: "#5d7e8e", PIT: "#161b20", MARK: "#59636b",
      SIDE: "#2b333a", GRASS: "#17211c", WATER: "#0f2c3d", SKY: ["#04080d", "#16222c"] },
    light: { NIGHT: 0, BG: "#f3f0e8", GR: "#f1ede3", ROAD: "#7b7f83", GA: 0.55, INK: "#23272b", MUT: "#6b6f72", RIM: "#5b5446", RIMA: 0.35, LAB: "rgba(250,249,245,.95)", PA: 0.24, NEU: "#c4bfb3", UP: "#b07a4c", DN: "#7391a1", EDGE: "#b3ac9c", RING: ["#7a431c", "#2b4a5c"],
      ROOF: "#8a5a44", STONE: "#efe9dc", WHITE: "#f4f2ec", DARKP: "#6e6a64", GLASS: "#a9c3cf", PIT: "#8c8577", MARK: "#f7f4ec",
      SIDE: "#a8a497", GRASS: "#c4cdb0", WATER: "#3f88ad", SKY: ["#cfdbe2", "#f1eee6"] }
  };
  var thFns = [];
  H.onTheme = function (f) { thFns.push(f); };
  H.setTheme = function (k, quiet) {
    k = H.THEMES[k] ? k : "light"; H.theme = k; H.T = H.THEMES[k];
    if (!quiet) thFns.forEach(function (f) { try { f(k); } catch (e) { S.warn(e); } });
  };
  H.savedTheme = function () {
    if (/(^|[#&])th=/.test(location.hash)) return S.st.th;
    try { return localStorage.getItem("sa-hero-theme") || "light"; } catch (e) { return "light"; }
  };
  H.setTheme(H.savedTheme(), true);
  S.st.th = H.theme;

  // ------------------------------------------------------------------ which renderer this device gets
  H.mq = function (q) { return !!(window.matchMedia && matchMedia(q).matches); };
  H.phone = function () { return H.mq("(max-width: 599px)"); };
  H.glOK = function () {
    try {
      var g = document.createElement("canvas").getContext("webgl2"); if (!g) return false;
      var d = g.getExtension("WEBGL_debug_renderer_info"); H.gpu = String((d && g.getParameter(d.UNMASKED_RENDERER_WEBGL)) || g.getParameter(g.RENDERER) || "");
      var x = g.getExtension("WEBGL_lose_context"); if (x) x.loseContext();
      return true;
    } catch (e) { return false; }
  };
  H.GLKEY = "sa-hero-gl";
  H.glLog = function (add) {
    var o; try { o = JSON.parse(localStorage.getItem(H.GLKEY) || "{}"); } catch (e) { o = {}; }
    if (!o.t || Date.now() - o.t > 7 * 864e5) o = { n: 0, t: 0 };
    if (add) { o.n++; o.t = Date.now(); try { localStorage.setItem(H.GLKEY, JSON.stringify(o)); } catch (e) { /* private mode */ } }
    return o;
  };
  H.tier = function () {
    var h = S.st.gl; if (h === "full" || h === "lite" || h === "flat") return h;
    if (!H.glOK()) return "flat";
    if (H.glLog().n >= 2) return "flat";
    if (H.glLog().n >= 1 || H.phone() || (navigator.deviceMemory && navigator.deviceMemory <= 4) ||
      /intel|uhd|iris|hd graphics|mali|adreno|powervr|swiftshader|llvmpipe|basic render/i.test(H.gpu || "")) return "lite";
    return "full";
  };
  var V = "0.170.0", threeP = null;
  H.loadThree = function () {
    if (threeP) return threeP;
    var u = ["https://cdn.jsdelivr.net/npm/three@" + V + "/build/three.module.min.js", "https://unpkg.com/three@" + V + "/build/three.module.min.js"];
    threeP = import(u[0]).catch(function () { return import(u[1]); });
    threeP.catch(function () { threeP = null; });
    return threeP;
  };

  // ------------------------------------------------------------------ text
  S.add({
    h_title: "Market city", h_turn: "Turn", h_zin: "Zoom in", h_zout: "Zoom out", h_view: "View", h_3d: "3D", h_2d: "2D", h_reset: "Reset view",
    h_theme: "Time of day", h_dark: "Night", h_light: "Day", h_retry: "Try again", h_skip: "Skip, explore now", h_next: "Next step", h_prev: "Previous step",
    h_nogl: "The browser did not give this view 3D graphics just now. The simple view below shows the same city.", h_try3d: "Try 3D again",
    h_lost: "The graphics card was reset. The city comes back by itself in a moment.", h_flat: "Simple view: this device draws the city without 3D graphics.",
    h_hint: "Drag to turn the city. Two fingers zoom. Click a district name to fly there; tap a building for its card and to pin it.", h_pinned: "{s} pinned", h_full: "Four stocks are pinned already. Remove one in the bar first.",
    h_alt: "The market as a city. Each district is a sector, each building a stock. Height is the model estimate for {hz}. Step: {st}.",
    h_up: "Estimate above the market", h_dn: "Estimate below the market", h_top: "Top five", h_bot: "Bottom five", h_oth: "Other stocks",
    h_base: "A building grows with the stock's market value (in the first view its height too); a district grows with its sector's market value. Building style follows the sector. Cranes, traffic, smoke, paper and lit windows are decoration only: size, height and colour carry the data."
  }, {
    h_title: "Thành phố thị trường", h_turn: "Xoay", h_zin: "Phóng to", h_zout: "Thu nhỏ", h_view: "Kiểu xem", h_3d: "3D", h_2d: "2D", h_reset: "Về góc nhìn đầu",
    h_theme: "Thời điểm", h_dark: "Đêm", h_light: "Ngày", h_retry: "Thử lại", h_skip: "Bỏ qua, khám phá ngay", h_next: "Bước sau", h_prev: "Bước trước",
    h_nogl: "Trình duyệt chưa cấp đồ họa 3D cho hình này. Chế độ đơn giản bên dưới vẽ cùng thành phố.", h_try3d: "Thử lại 3D",
    h_lost: "Card đồ họa vừa khởi động lại. Thành phố sẽ tự hiện lại sau giây lát.", h_flat: "Chế độ đơn giản: thiết bị này vẽ thành phố không dùng đồ họa 3D.",
    h_hint: "Kéo để xoay thành phố. Hai ngón tay để phóng to. Bấm tên một khu để bay đến đó; chạm vào một tòa nhà để xem thẻ và ghim mã.", h_pinned: "Đã ghim {s}", h_full: "Đã ghim đủ bốn mã. Hãy bỏ bớt một mã ở thanh trang.",
    h_alt: "Thị trường như một thành phố. Mỗi khu là một ngành, mỗi tòa nhà là một mã. Chiều cao là ước lượng của mô hình cho {hz}. Bước: {st}.",
    h_up: "Ước lượng trên thị trường", h_dn: "Ước lượng dưới thị trường", h_top: "Năm mã cao", h_bot: "Năm mã thấp", h_oth: "Các mã khác",
    h_base: "Tòa nhà càng lớn khi vốn hóa của mã càng lớn (ở khung đầu tiên, chiều cao cũng vậy); khu phố càng rộng khi vốn hóa của ngành càng lớn. Kiểu tòa nhà theo ngành. Cần cẩu, xe cộ, khói, giấy tờ và cửa sổ sáng đèn chỉ để trang trí: kích thước, chiều cao và màu mới mang dữ liệu."
  });

  // ------------------------------------------------------------------ colours
  function hex(c) { return [parseInt(c.substr(1, 2), 16), parseInt(c.substr(3, 2), 16), parseInt(c.substr(5, 2), 16)]; }
  H.mix = function (a, b, t) {
    t = Math.max(0, Math.min(1, t)); var x = hex(a), y = hex(b), o = "#";
    for (var i = 0; i < 3; i++) { var v = Math.round(x[i] + (y[i] - x[i]) * t); o += (v < 16 ? "0" : "") + v.toString(16); }
    return o;
  };
  /* diverging scale for a signed value v and its range vmax: neutral to light brown (v>0) or to light blue-grey (v<0) */
  H.div = function (v, vmax) {
    var q = Math.pow(Math.min(1, Math.abs(v) / (vmax || 1)), 0.8), T = H.T;
    return H.mix(T.NEU, v >= 0 ? T.UP : T.DN, q);
  };
  H.secColor = function (code) { return S.secCol(code, H.theme === "dark"); };
  /* building style by ICB sector, drawn by stocks_hero_city.js (H.PARTS) */
  H.ARCH = { "8600": "villa", "8300": "bank", "8700": "fin", "8500": "ins", "4500": "hosp", "2700": "ware", "3300": "show", "2300": "cons",
    "3500": "food", "1300": "chem", "1700": "mill", "7500": "util", "0500": "oil", "5300": "shop", "3700": "house", "5500": "media",
    "6500": "tele", "9500": "tech", "5700": "hotel" };

  // ------------------------------------------------------------------ data and layout
  function worst(row, side) {
    var s = 0, mx = 0, mn = 1e18; row.forEach(function (r) { s += r.a; mx = Math.max(mx, r.a); mn = Math.min(mn, r.a); });
    return Math.max(side * side * mx / (s * s), s * s / (side * side * mn));
  }
  function squarify(list, x, y, w, h) {   // list [{a}] areas already scaled to w*h
    list = list.slice();
    while (list.length) {
      var side = Math.min(w, h), row = [list[0]], i = 1;
      while (i < list.length && worst(row.concat([list[i]]), side) <= worst(row, side)) { row.push(list[i]); i++; }
      var s = row.reduce(function (p, r) { return p + r.a; }, 0), th = s / side, k;
      if (w >= h) { k = y; row.forEach(function (r) { r.x = x; r.y = k; r.w = th; r.h = r.a / th; k += r.h; }); x += th; w -= th; }
      else { k = x; row.forEach(function (r) { r.x = k; r.y = y; r.w = r.a / th; r.h = th; k += r.w; }); y += th; h -= th; }
      list = list.slice(row.length);
    }
  }
  var GAP = 0.5, MINS = 0.55;
  function pack(list, k, W, Hh) {   // squares, shelf by shelf; returns positions or null when they do not fit
    var x = 0, y = 0, rh = 0, pos = [], rows = [], row = [], used = 0;
    function endRow() { row.forEach(function (p) { p.y = y + (rh - p.s) / 2; }); rows.push(row); row = []; }
    for (var i = 0; i < list.length; i++) {
      var s = Math.max(MINS, k * list[i].sd);
      if (s > W || s > Hh) return null;
      if (x > 0 && x + s > W) { endRow(); y += rh + GAP; rh = 0; x = 0; }
      var p = { it: list[i], x: x, s: s }; row.push(p); pos.push(p); x += s + GAP; rh = Math.max(rh, s); used = Math.max(used, x - GAP);
    }
    endRow();
    var tot = y + rh;
    return tot <= Hh ? { pos: pos, w: used, h: tot } : null;
  }
  function bestK(list, W, Hh) {
    var lo = 0, hi = 4 * Math.sqrt(W * Hh / list.reduce(function (p, r) { return p + r.sd * r.sd; }, 0));
    for (var i = 0; i < 26; i++) { var m = (lo + hi) / 2; if (pack(list, m, W, Hh)) lo = m; else hi = m; }
    return lo;
  }
  H.init = function (hero) {
    if (H.hero === hero) return H;
    H.hero = hero; H.n = hero.n;
    var items = hero.stocks.map(function (r, i) { return { i: i, r: r, s: r.s, sec: r.sec, cap: r.cap, sd: Math.pow(r.cap, 0.36) }; }), by = {};
    H.items = items; H.idx = {};
    items.forEach(function (it) { H.idx[it.s] = it.i; (by[it.sec] = by[it.sec] || []).push(it); });
    var secs = Object.keys(by).map(function (c) {
      var l = by[c].sort(function (a, b) { return b.cap - a.cap; });
      return { code: c, list: l, v: l.reduce(function (p, r) { return p + r.cap; }, 0) };
    }).sort(function (a, b) { return b.v - a.v; });
    var tot = secs.reduce(function (p, s) { return p + s.v; }, 0), CW = H.CW, CD = H.CD;
    // each district keeps a moat of open ground (a street of H.STREET) around it: the treemap is laid out on
    // (sqrt(area) + street)^2, with the market-value area A0 chosen so the padded areas fill the city exactly
    var lo = 0, hi = CW * CD, A0 = 0, P = H.STREET;
    for (var it2 = 0; it2 < 40; it2++) {
      A0 = (lo + hi) / 2;
      var sum = secs.reduce(function (q, s) { var r = Math.sqrt(s.v / tot * A0) + P; return q + r * r; }, 0);
      if (sum > CW * CD) hi = A0; else lo = A0;
    }
    secs.forEach(function (s) { var r = Math.sqrt(s.v / tot * A0) + P; s.a = r * r; s.share = s.v / tot; });
    squarify(secs, 0, 0, CW, CD);
    var kk = 1e9;   // one scale for the districts of any size; specks of a district get their own, so their buildings stay visible
    var IN = H.STREET / 2 + 1.1;   // half a street, then the wall walk of the district, before the first lot
    secs.forEach(function (s) { s.bx = s.x + IN; s.by = s.y + IN; s.bw = Math.max(1, s.w - IN * 2); s.bh = Math.max(1, s.h - IN * 2); s.own = bestK(s.list, s.bw, s.bh); if (s.share >= 0.012) kk = Math.min(kk, s.own); });
    secs.forEach(function (s) {
      var k0 = s.share >= 0.012 ? kk : Math.min(s.own, kk * 1.5), p = null, f = 1;
      while (!(p = pack(s.list, k0 * f, s.bw, s.bh)) && f > 0.02) f *= 0.9;
      if (!p) { MINS = 0.05; p = pack(s.list, k0 * f, s.bw, s.bh); MINS = 0.5; }
      // same building sizes everywhere; within its district the lots are spread out over the block (a narrower
      // shelf width when that fills the block better), so a district reads as a town, not a row of boxes
      var kk0 = k0 * f, best = p, ba = 1e9;
      [1, 0.82, 0.66, 0.52, 0.4, 0.3].forEach(function (fw) {
        var q2 = pack(s.list, kk0, s.bw * fw, s.bh); if (!q2) return;
        var d = Math.abs(Math.log((q2.w / q2.h) / (s.bw / s.bh))); if (d < ba) { ba = d; best = q2; }
      });
      p = best;
      var fx = Math.min(3.2, Math.max(1, (s.bw - 0.6) / p.w)), fy = Math.min(3.2, Math.max(1, (s.bh - 0.6) / p.h));
      var ox = s.bx + (s.bw - p.w * fx) / 2, oy = s.by + (s.bh - p.h * fy) / 2;
      p.pos.forEach(function (q) { var it = q.it; it.w = it.d = q.s; it.x = ox + (q.x + q.s / 2) * fx - CW / 2; it.z = oy + (q.y + q.s / 2) * fy - CD / 2; it.sx = s; });
      s.cx = s.x + s.w / 2 - CW / 2; s.cz = s.y + s.h / 2 - CD / 2;
      s.pw = Math.max(0.6, s.w - H.STREET); s.ph = Math.max(0.6, s.h - H.STREET);   // the block (plate) inside its streets
      s.big = s.list.slice(0, 5);
    });
    // street centre lines: the edges of the district rectangles, without repeats
    var seen = {}, st = [];
    secs.forEach(function (s) {
      [[s.x, s.y, s.x + s.w, s.y], [s.x, s.y + s.h, s.x + s.w, s.y + s.h], [s.x, s.y, s.x, s.y + s.h], [s.x + s.w, s.y, s.x + s.w, s.y + s.h]].forEach(function (e) {
        var k = e.map(function (v) { return Math.round(v * 10); }).join(","); if (seen[k]) return; seen[k] = 1;
        var L = Math.hypot(e[2] - e[0], e[3] - e[1]); if (L < 2) return;
        st.push([e[0] - CW / 2, e[1] - CD / 2, e[2] - CW / 2, e[3] - CD / 2, L]);
      });
    });
    H.streets = st;
    H.secs = secs; H.secBy = {}; secs.forEach(function (s) { H.secBy[s.code] = s; });
    H.hu = H.HZ.map(function (z, k) {
      var a = items.map(function (it) { return Math.abs(it.r.raw[k]); }).sort(function (x, y) { return x - y; });
      return H.HMAX / (a[Math.floor(a.length * 0.97)] || 1);
    });
    H.vmax = H.HZ.map(function (z, k) { return Math.max.apply(null, items.map(function (it) { return Math.abs(it.r.cal[k]); })); });
    H.vmaxRaw = H.HZ.map(function (z, k) { return H.hu[k] ? H.HMAX / H.hu[k] : 1; });
    return H;
  };
  H.kOf = function (hz) { return Math.max(0, H.HZ.indexOf(hz || S.st.h)); };
  /* world height of a stock: kind "cal" | "raw" (signed, clamped) */
  H.height = function (it, kind, k) {
    var v = it.r[kind][k] * H.hu[k];
    return Math.max(-H.HCLAMP, Math.min(H.HCLAMP, v));
  };
  /* colour of a stock in a colour mode: est (calibrated or raw estimate), beat, sec, dc */
  H.colour = function (it, mode, k, kind) {
    var pc = S.pinCol(it.s); if (pc) return pc;
    var r = it.r, hz = H.HZ[k];
    if (mode === "sec") return H.secColor(it.sec);
    if (mode === "beat") {
      if (H.hero.verdict[hz] === "none") return S.C.none;
      var b = S.beatOf(H.hero, r.r[k], hz); if (b == null) return S.C.none;
      return H.div(b - 0.5, 0.15);
    }
    if (mode === "dc") return r.dc == null ? (H.theme === "dark" ? "#3a434b" : "#d3cec2") : H.div(r.dc, H.dcMax());
    var rc = S.rankCol(r.r[k], H.n);
    if (rc !== S.C.none) return rc;
    return H.div(r[kind || "cal"][k], H.vmaxRaw[k] * 0.55 * (kind === "raw" ? 1 : H.hero.b_within[hz]));
  };
  H.dcMax = function () { return Math.max.apply(null, H.items.map(function (it) { return it.r.dc == null ? 0 : Math.abs(it.r.dc); })) || 1; };
  /* the stocks that carry a label at a horizon: top five and bottom five by rank */
  H.ranked = function (k) {
    var a = H.items.filter(function (it) { var q = it.r.r[k]; return q <= 5 || q > H.n - 5; });
    return a.sort(function (x, y) { return x.r.r[k] - y.r.r[k]; });
  };
  H.topN = function (k, n) { return H.items.slice().sort(function (x, y) { return x.r.r[k] - y.r.r[k]; }).slice(0, n); };
  H.dispName = function (it) { return S.name(it.r); };
  H.hzName = function (k) { return S.t("hz_" + H.HZ[k]); };
  H.hero_ready = S.load("hero").then(function (h) { H.init(h); return H; });
})();
