/* Stock atlas hero "Market city" (stocks.html), part 1 of 6: shared core on SA.H.
   Theme (Dark default, Light), render tier (full / lite / flat, same logic as the Trade hero), three.js loader,
   city layout (treemap of sectors in mixed order, stocks scattered at even spacing, then bent), height and colour rules, text.
   Data: data/stocks/hero.json (written only by vnquant atlas-export). Files: stocks_hero_core.js (this),
   _stage.js (camera, tweens, input, labels), _city.js (three.js), _flat.js (Canvas 2D), _story.js (steps),
   _panel.js (explore, hover, pins). Text in SA.add (EN, VI). */
(function () {
  "use strict";
  var S = window.SA; if (!S) return;
  var H = S.H = { HZ: ["month", "quarter", "year"], CW: 300, CD: 190, HMAX: 12, HCLAMP: 22, STREET: 21, PL: 0 };

  // ------------------------------------------------------------------ themes
  // Dark: ink-grey stage, ground a lighter slate so the dark brown top five keep a rim; Light: paper tones.
  // Others: neutral to light brown (above the market) or to light blue-grey (below). Top five and bottom five: SA.UPS, SA.DNS.
  H.THEMES = {
    dark: { NIGHT: 1, BG: "#12141c", GR: "#1c2329", ROAD: "#252b31", GA: 0.55, INK: "#f4f1e8", MUT: "#b8c4cc", RIM: "#0c0f12", RIMA: 0.55, LAB: "rgba(16,21,26,.92)", PA: 0.3, NEU: "#cfcac0", UP: "#c58b57", DN: "#86a2b2", EDGE: "#566069", RING: ["#e0a56e", "#8fb4c8"],
      ROOF: "#4a3a33", STONE: "#a7a39a", WHITE: "#b9bcbd", DARKP: "#2c3237", GLASS: "#5d7e8e", PIT: "#161b20", MARK: "#59636b",
      SIDE: "#2b333a", GRASS: "#17211c", WATER: "#0f2c3d", SKY: ["#04080d", "#16222c"] },
    light: { NIGHT: 0, BG: "#f3f0e8", GR: "#f1ede3", ROAD: "#7b7f83", GA: 0.55, INK: "#23272b", MUT: "#6b6f72", RIM: "#5b5446", RIMA: 0.35, LAB: "rgba(250,249,245,.95)", PA: 0.24, NEU: "#c4bfb3", UP: "#b07a4c", DN: "#7391a1", EDGE: "#b3ac9c", RING: ["#7a431c", "#2b4a5c"],
      ROOF: "#8a5a44", STONE: "#efe9dc", WHITE: "#f4f2ec", DARKP: "#6e6a64", GLASS: "#a9c3cf", PIT: "#8c8577", MARK: "#f7f4ec",
      SIDE: "#a8a497", GRASS: "#c4cdb0", WATER: "#3f88ad", SKY: ["#cfdbe2", "#f1eee6"] }
  };
  var thFns = [];
  H.onTheme = function (f) { thFns.push(f); };
  H.setTheme = function (k, quiet) {
    k = H.THEMES[k] ? k : "dark"; H.theme = k; H.T = H.THEMES[k];
    if (!quiet) thFns.forEach(function (f) { try { f(k); } catch (e) { S.warn(e); } });
  };
  H.savedTheme = function () {
    if (/(^|[#&])th=/.test(location.hash)) return S.st.th;
    try { return localStorage.getItem("sa-hero-theme2") || "dark"; } catch (e) { return "dark"; }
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
    h_theme: "Background", h_dark: "Dark", h_light: "Light", h_retry: "Try again", h_skip: "Skip, explore now", h_next: "Next step", h_prev: "Previous step",
    h_nogl: "The browser did not give this view 3D graphics just now. The simple view below shows the same city.", h_try3d: "Try 3D again",
    h_lost: "The graphics card was reset. The city comes back by itself in a moment.", h_flat: "Simple view: this device draws the city without 3D graphics.",
    h_hint: "Drag to turn the city; drag with the right button (or Shift) to move it. Two fingers zoom. Click a district name to fly there; tap a building for its card and to pin it.", h_pinned: "{s} pinned", h_full: "Four stocks are pinned already. Remove one in the bar first.",
    h_alt: "The market as a city. Each district is a sector, each building a stock. Height is the model estimate for {hz}. Step: {st}.",
    h_up: "Estimate above the market", h_dn: "Estimate below the market", h_top: "Top five", h_bot: "Bottom five", h_oth: "Other stocks",
    h_base: "A building grows with the stock's market value (in the first view its height too); a district is as large as its buildings need. Only the coloured buildings are stocks; the low grey blocks, the streets and the river are background."
  }, {
    h_title: "Thành phố thị trường", h_turn: "Xoay", h_zin: "Phóng to", h_zout: "Thu nhỏ", h_view: "Kiểu xem", h_3d: "3D", h_2d: "2D", h_reset: "Về góc nhìn đầu",
    h_theme: "Nền", h_dark: "Tối", h_light: "Sáng", h_retry: "Thử lại", h_skip: "Bỏ qua, khám phá ngay", h_next: "Bước sau", h_prev: "Bước trước",
    h_nogl: "Trình duyệt chưa cấp đồ họa 3D cho hình này. Chế độ đơn giản bên dưới vẽ cùng thành phố.", h_try3d: "Thử lại 3D",
    h_lost: "Card đồ họa vừa khởi động lại. Thành phố sẽ tự hiện lại sau giây lát.", h_flat: "Chế độ đơn giản: thiết bị này vẽ thành phố không dùng đồ họa 3D.",
    h_hint: "Kéo để xoay thành phố; kéo bằng chuột phải (hoặc giữ Shift) để di chuyển. Hai ngón tay để phóng to. Bấm tên một khu để bay đến đó; chạm vào một tòa nhà để xem thẻ và ghim mã.", h_pinned: "Đã ghim {s}", h_full: "Đã ghim đủ bốn mã. Hãy bỏ bớt một mã ở thanh trang.",
    h_alt: "Thị trường như một thành phố. Mỗi khu là một ngành, mỗi tòa nhà là một mã. Chiều cao là ước lượng của mô hình cho {hz}. Bước: {st}.",
    h_up: "Ước lượng trên thị trường", h_dn: "Ước lượng dưới thị trường", h_top: "Năm mã cao", h_bot: "Năm mã thấp", h_oth: "Các mã khác",
    h_base: "Tòa nhà càng lớn khi vốn hóa của mã càng lớn (ở khung đầu tiên, chiều cao cũng vậy); khu phố rộng vừa đủ cho các tòa nhà của ngành. Chỉ những tòa nhà có màu là cổ phiếu; các khối xám thấp, đường phố và con sông chỉ là nền."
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
  function rnd(a, b) { var n = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; }
  /* scatter the stocks of a block: random, with even spacing. Each takes, of 60 random spots, the one furthest from its
     neighbours and the edge; then all push each other apart. Seeded, so the town is the same on every visit. */
  function scatter(s) {
    var L = s.list, W = s.pw, D = s.ph, n = L.length, i, j, k, t, free = W * D; L.forEach(function (o) { free -= o.w * o.w; });
    var want = Math.sqrt(Math.max(0.2, free) / n) * 1.5;
    function lim(v, w, A) { var m = Math.max(0, A / 2 - w / 2 - Math.min(1.6, A * 0.07)); return Math.max(-m, Math.min(m, v)); }
    L.forEach(function (o, q) {
      var best = -1e9;
      for (k = 0; k < 60; k++) {
        var x = lim((rnd(q * 61 + k, +s.code) - 0.5) * W, o.w, W), z = lim((rnd(+s.code + 7, q * 67 + k) - 0.5) * D, o.w, D), m = Math.min(W / 2 - Math.abs(x) - o.w / 2, D / 2 - Math.abs(z) - o.w / 2) * 1.6;
        for (j = 0; j < q; j++) m = Math.min(m, Math.hypot(x - L[j].x, z - L[j].z) - (o.w + L[j].w) * 0.56);
        if (m > best) { best = m; o.x = x; o.z = z; }
      }
    });
    for (t = 0; t < 500; t++) for (i = 0; i < n; i++) for (j = 0; j < i; j++) {
      var a = L[i], b = L[j], dx = a.x - b.x, dz = a.z - b.z, d = Math.hypot(dx, dz) || 0.01, gap = t < 320 ? want : 0.7, o = (a.w + b.w) * (t < 320 ? 0.56 : 0.68) + gap - d; if (o <= 0) continue;
      o *= t < 320 ? 0.06 : 0.4; var wa = b.w / (a.w + b.w), ux = dx / d, uz = dz / d;
      a.x = lim(a.x + ux * o * wa, a.w, W); a.z = lim(a.z + uz * o * wa, a.w, D); b.x = lim(b.x - ux * o * (1 - wa), b.w, W); b.z = lim(b.z - uz * o * (1 - wa), b.w, D);
    }
    L.forEach(function (o) { o.d = o.w; o.x += s.cx; o.z += s.cz; });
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
    // every stock gets its footprint (k x cap^0.36) plus the same free ground around it, so the town is equally dense
    // everywhere; a district is as large as its stocks need. k is the scale at which the districts fill the map.
    var lo = 0, hi = 6, kk = 1, P = H.STREET, FREE = 5.6;
    for (var t = 0; t < 40; t++) {
      kk = (lo + hi) / 2; var sum = 0;
      secs.forEach(function (s) { var a = 0; s.list.forEach(function (o) { a += Math.pow(kk * o.sd + FREE, 2); }); s.a = Math.pow(Math.sqrt(a * 1.12) + P, 2); sum += s.a; });
      if (sum > CW * CD) hi = kk; else lo = kk;
    }
    var f0 = CW * CD / secs.reduce(function (p, s) { return p + s.a; }, 0); secs.forEach(function (s) { s.a *= f0; s.share = s.v / tot; });
    // large and small districts mixed over the map: of 400 shuffled orders, the one with the least narrow blocks
    var bw = 1e9, bo = null;
    for (t = 0; t < 400; t++) {
      var ord = secs.slice().sort(function (a, b) { return rnd(+a.code, t) - rnd(+b.code, t); }); squarify(ord, 0, 0, CW, CD);
      var w = 0; ord.forEach(function (s) { var l = Math.max(s.w, s.h) - P, m = Math.max(0.1, Math.min(s.w, s.h) - P); w = Math.max(w, l / m, 1.35 * kk * s.list[0].sd / m * 1.5); }); if (w < bw) { bw = w; bo = ord; }
    }
    squarify(bo, 0, 0, CW, CD);
    secs.forEach(function (s) {
      s.cx = s.x + s.w / 2 - CW / 2; s.cz = s.y + s.h / 2 - CD / 2; s.pw = Math.max(0.6, s.w - P); s.ph = Math.max(0.6, s.h - P); s.big = s.list.slice(0, 5);
      s.list.forEach(function (o) { o.w = Math.min(kk * o.sd, s.pw - 1, s.ph - 1); o.sx = s; }); scatter(s);
    });
    // the straight plan is bent a little, so that streets and districts curve like those of a real town
    items.forEach(function (it) {
      var a = H.bend(it.x - 0.5, it.z), b = H.bend(it.x + 0.5, it.z), c = H.bend(it.x, it.z - 0.5), d = H.bend(it.x, it.z + 0.5);
      it.ry = -(Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.atan2(-(d[0] - c[0]), d[1] - c[1])) / 2; a = H.bend(it.x, it.z); it.x0 = it.x; it.z0 = it.z; it.x = a[0]; it.z = a[1];
    });
    secs.forEach(function (s) {
      var o = 0.5, x0 = s.cx - s.pw / 2 - o, x1 = s.cx + s.pw / 2 + o, z0 = s.cz - s.ph / 2 - o, z1 = s.cz + s.ph / 2 + o, r = Math.min(2.2, s.pw / 3, s.ph / 3), p = [], q;
      function seg(ax, az, bx, bz) { for (var k = 0; k <= 12; k++) p.push(H.bend(ax + (bx - ax) * k / 12, az + (bz - az) * k / 12)); }
      seg(x0 + r, z0, x1 - r, z0); seg(x1, z0 + r, x1, z1 - r); seg(x1 - r, z1, x0 + r, z1); seg(x0, z1 - r, x0, z0 + r); s.poly = p;
      s.ux = s.cx; s.uz = s.cz; q = H.bend(s.cx, s.cz); s.cx = q[0]; s.cz = q[1]; q = H.bend(s.ux, z1 - Math.min(1.5, s.ph * 0.15)); s.lx = q[0]; s.lz = q[1];
    });
    H.secs = secs; H.secBy = {}; secs.forEach(function (s) { H.secBy[s.code] = s; });
    H.hu = H.HZ.map(function (z, k) {
      var a = items.map(function (it) { return Math.abs(it.r.raw[k]); }).sort(function (x, y) { return x - y; });
      return H.HMAX / (a[Math.floor(a.length * 0.97)] || 1);
    });
    H.vmax = H.HZ.map(function (z, k) { return Math.max.apply(null, items.map(function (it) { return Math.abs(it.r.cal[k]); })); });
    H.vmaxRaw = H.HZ.map(function (z, k) { return H.hu[k] ? H.HMAX / H.hu[k] : 1; });
    return H;
  };
  H.bend = function (x, z) { return [x + 7 * Math.sin(z * 0.025 + 0.5) + 3 * Math.sin((x + z) * 0.03), z + 6.5 * Math.sin(x * 0.021 + 0.9) + 2.5 * Math.sin((x - z) * 0.032)]; };
  H.inPoly = function (pt, x, y) { var c = false; for (var i = 0, j = pt.length - 1; i < pt.length; j = i++) if (((pt[i][1] > y) !== (pt[j][1] > y)) && (x < (pt[j][0] - pt[i][0]) * (y - pt[i][1]) / (pt[j][1] - pt[i][1]) + pt[i][0])) c = !c; return c; };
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
