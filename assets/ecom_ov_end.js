/* E-commerce atlas v2.1, overview section 5 "Where do prices end?", part 2 of 2: the page logic (chips, labels, hover card, takes,
   the phone and no-WebGL fallback). The 3D ridge figure is ecom_ov_end3d.js. Data: data/ecommerce/overview/endings.json (counts of
   the 100 endings per platform x currency with at least 1,000 prices, in the ORIGINAL currency, one price per item) and
   meta.json. Definitions: cents (US$, EUR, GBP...): 19.99 -> 99, 20.00 -> 00; VND and IDR: (price / 1,000) mod 100 (149,000 -> 49;
   99,000 -> 99; 1,250,000 -> 50); JPY and similar: price mod 100. Chips: Cent currencies | Thousands (VND, IDR) | All; platform
   filter; drag to turn; Ctrl or Cmd + wheel zooms. STOP rule of the brief: with more than 12 rows the 3D figure is not built for
   phones (under 600 px): the phone view, a 2D list of the shares ending in 99 and in 00 per row, is shown there, and in browsers without WebGL 2. */
(function () {
  "use strict";
  var E = window.EC, doc = document, D = {}, S = { kind: "cents", plat: "all", all: false }, sc = null, renderer = null, THREE = null, host, stage, cvs, labEl, visible = true, running = false, needs = 3, tw = null, last = 0;
  var SPIKES = [99, 95, 90, 50, 0];
  E.add({
    en_top: "Largest currencies", en_every: "All {n} rows", en_rows: "Currencies", en_topn: "Shown: up to {k} currencies per platform, those with the most prices ({a} of {b} rows).", en_c00: "end in 00", en_c99: "end in 99",
    en_h: "Share of prices with each two-digit ending, by platform and currency",
    en_how: "How to read: each ridge is one platform and currency (Shopify at the back, then Etsy, Lazada, Tiki at the front). Left to right are the endings 00 to 99; the height of a bar is the share of that row's prices with that ending, on one scale for every row. Drag to turn the figure; Ctrl or Cmd with the wheel zooms.",
    en_kind: "Rows", en_k_cents: "Cent currencies", en_k_thousands: "Thousands (VND, IDR)", en_k_all: "All", en_plat: "Platform", en_p_all: "All platforms",
    en_d_cents: "Cent currencies (US$, EUR, GBP…): the ending is the cents, 19.99 → 99, 20.00 → 00.",
    en_d_thousands: "Thousands (VND, IDR): the ending is (price ÷ 1,000) mod 100: 149,000 → 49, 99,000 → 99, 1,250,000 → 50.",
    en_d_units: "Whole-unit currencies such as JPY: the price mod 100: 1,980 → 80.",
    en_x_cents: "ending in cents: the last two digits of the price, 00 to 99", en_x_vnd: "ending in thousands of đồng: (price ÷ 1,000) mod 100, 00 to 99",
    en_x_thousands: "ending in thousands of đồng or rupiah: (price ÷ 1,000) mod 100, 00 to 99", en_x_units: "ending in whole units (yen, forint, króna): price mod 100, 00 to 99",
    en_x_mixed: "ending, 00 to 99: cents; thousands of đồng or rupiah; whole yen, forint or króna",
    en_list_h: "Rows, back to front", en_fb_k99: "filled bar = share of the row's prices ending in 99", en_fb_k00: "open bar = share ending in 00", en_y: "bar height = share of the row's prices", en_scale: "{p} of the row's prices",
    en_key_row: "one ridge = one platform and currency", en_key_bar: "one bar = one ending", en_zin: "Zoom in", en_zout: "Zoom out", en_reset: "Reset view",
    en_card_row: "Row", en_card_end: "Ending", en_card_share: "Share of the row's prices", en_card_n: "Prices", en_card_ex: "Worked example", en_card_of: "{a} of {b}",
    en_ex: "{p} → ending {e}",
    en_kind_cents: "cent currency", en_kind_thousands: "thousands", en_kind_units: "whole units",
    en_left: "Left out: {list}. Currencies with fewer than {min} prices on a platform have no row.",
    en_left_a: "Amazon US$ ({n} prices) and Amazon's đồng prices, which are Amazon's conversions of US$ prices",
    en_t99: "The share of prices ending in 99: {list}.",
    en_t99_i: "{p} {v} ({u})", en_u_cents: "cents", en_u_thousands: "thousands of đồng",
    en_tleft: "Prices stop just short of a round number far more often than just past it: in US$ on Shopify {a} of prices end in .99 and {b} in .01, and on Etsy {c} and {d}. This is called left-digit pricing: a price ending in 99 keeps the digit on the left one lower than the next round number.",
    en_t00: "The commonest ending is 00 (whole-number prices) on {a} of the {b} rows.",
    en_fb_h: "Phone view: the two commonest spikes", en_fb_n: "With more than 12 rows the 3D figure needs a wider screen. This list shows, for each row, the share of prices ending in 99 and in 00; rows are as in the chips above.",
    en_fb_99: "ending 99", en_fb_00: "ending 00", en_none: "No rows for this choice."
  }, {
    en_top: "Tiền có nhiều giá nhất", en_every: "Cả {n} hàng", en_rows: "Loại tiền", en_topn: "Đang hiện: mỗi nền tảng tối đa {k} loại tiền có nhiều giá nhất ({a} trên {b} hàng).", en_c00: "đuôi 00", en_c99: "đuôi 99",
    en_h: "Tỷ lệ giá có từng đuôi hai chữ số, theo nền tảng và loại tiền",
    en_how: "Cách đọc: mỗi dải núi là một nền tảng và một loại tiền (Shopify ở phía sau, rồi Etsy, Lazada, Tiki ở phía trước). Từ trái sang phải là các đuôi 00 đến 99; chiều cao của cột là tỷ lệ giá của hàng đó có đuôi ấy, cùng một thang cho mọi hàng. Kéo để xoay; giữ Ctrl hoặc Cmd và lăn chuột để phóng to.",
    en_kind: "Hàng", en_k_cents: "Tiền có xu", en_k_thousands: "Theo nghìn (VND, IDR)", en_k_all: "Tất cả", en_plat: "Nền tảng", en_p_all: "Mọi nền tảng",
    en_d_cents: "Tiền có xu (US$, EUR, GBP…): đuôi là phần xu, 19,99 → 99, 20,00 → 00.",
    en_d_thousands: "Theo nghìn (VND, IDR): đuôi là (giá ÷ 1.000) mod 100: 149.000 → 49, 99.000 → 99, 1.250.000 → 50.",
    en_d_units: "Tiền không chia nhỏ như JPY: giá lấy phần dư khi chia 100: 1.980 → 80.",
    en_x_cents: "đuôi theo xu: hai chữ số cuối của giá, 00 đến 99", en_x_vnd: "đuôi theo nghìn đồng: (giá ÷ 1.000) mod 100, 00 đến 99",
    en_x_thousands: "đuôi theo nghìn đồng hoặc rupiah: (giá ÷ 1.000) mod 100, 00 đến 99", en_x_units: "đuôi theo đơn vị nguyên (yên, forint, króna): giá mod 100, 00 đến 99",
    en_x_mixed: "đuôi, 00 đến 99: xu; nghìn đồng hoặc rupiah; yên, forint hoặc króna nguyên",
    en_list_h: "Các hàng, từ sau ra trước", en_fb_k99: "thanh đặc = tỷ lệ giá của hàng có đuôi 99", en_fb_k00: "thanh rỗng = tỷ lệ có đuôi 00", en_y: "chiều cao cột = tỷ lệ giá của hàng", en_scale: "{p} số giá của hàng",
    en_key_row: "một dải = một nền tảng và loại tiền", en_key_bar: "một cột = một đuôi giá", en_zin: "Phóng to", en_zout: "Thu nhỏ", en_reset: "Đặt lại góc nhìn",
    en_card_row: "Hàng", en_card_end: "Đuôi", en_card_share: "Tỷ lệ giá của hàng", en_card_n: "Số giá", en_card_ex: "Ví dụ", en_card_of: "{a} trên {b}",
    en_ex: "{p} → đuôi {e}",
    en_kind_cents: "tiền có xu", en_kind_thousands: "theo nghìn", en_kind_units: "đơn vị nguyên",
    en_left: "Không có: {list}. Loại tiền có dưới {min} giá trên một nền tảng thì không có hàng.",
    en_left_a: "Amazon US$ ({n} giá) và giá đồng của Amazon, là giá quy đổi từ US$ của chính Amazon",
    en_t99: "Tỷ lệ giá có đuôi 99: {list}.",
    en_t99_i: "{p} {v} ({u})", en_u_cents: "xu", en_u_thousands: "nghìn đồng",
    en_tleft: "Giá dừng ngay trước một số tròn thường gặp hơn nhiều so với ngay sau nó: với US$ trên Shopify, {a} số giá có đuôi ,99 và {b} có đuôi ,01; trên Etsy là {c} và {d}. Cách này gọi là định giá chữ số bên trái: giá đuôi 99 giữ chữ số bên trái thấp hơn một đơn vị so với số tròn kế tiếp.",
    en_t00: "Đuôi phổ biến nhất là 00 (giá số nguyên) ở {a} trong {b} hàng.",
    en_fb_h: "Bản cho điện thoại: hai đỉnh thường gặp nhất", en_fb_n: "Với hơn 12 hàng, hình 3D cần màn hình rộng hơn. Danh sách này cho mỗi hàng tỷ lệ giá có đuôi 99 và đuôi 00; các hàng như ở các nút phía trên.",
    en_fb_99: "đuôi 99", en_fb_00: "đuôi 00", en_none: "Không có hàng nào cho lựa chọn này."
  });
  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function take(id, txt) { var t = doc.querySelector('[data-ov-take="' + id + '"]'); if (t) { t.textContent = txt || ""; t.hidden = !txt; } }
  // TOPN (2026-12-16, Thinh: 27 rows at once were hard to read): at first each platform shows its TOPN currencies with the most
  // prices; "All rows" brings back the rest. The order of the rows never changes.
  var TOPN = 5;
  function rowsNow() {
    var rs = rowsAll(); if (S.all) return rs;
    return rs.filter(function (r) { return rs.filter(function (q) { return q.p === r.p && q.n > r.n; }).length < TOPN; });
  }
  function rowsAll() {
    return D.rows.filter(function (r) { return (S.kind === "all" || r.kind === S.kind) && (S.plat === "all" || r.p === S.plat); });
  }
  function share(r, e) { return r.c[e] / r.n; }
  function money(cur, v, dp) {
    try { return new Intl.NumberFormat(E.vi() ? "vi-VN" : "en-US", { style: "currency", currency: cur, minimumFractionDigits: dp, maximumFractionDigits: dp }).format(v); }
    catch (x) { return cur + " " + E.nf(v, dp); }
  }
  // a worked example for ending e of a row: the price whose ending is e, and the digits it ends in
  function example(r, e) {
    var two = (e < 10 ? "0" : "") + e, p;
    if (r.kind === "cents") p = money(r.currency, 19 + e / 100, 2);
    else if (r.kind === "thousands") p = money(r.currency, (100 + e) * 1000, 0);
    else p = money(r.currency, 1900 + e, 0);
    return E.t("en_ex", { p: p, e: two });
  }
  function two(e) { return (e < 10 ? "0" : "") + e; }
  function defs() { // definitions of the kinds present in the view
    var ks = {}; rowsNow().forEach(function (r) { ks[r.kind] = 1; });
    return ["cents", "thousands", "units"].filter(function (k) { return ks[k]; }).map(function (k) { return E.t("en_d_" + k); }).join(" ");
  }

  // ------------------------------------------------------------------ chips and the text of the stage
  function build() {
    host.textContent = "";
    var pin = el("div", "ec-pin ov-endpin"); host.appendChild(pin);
    var bar = el("div", "ov-endbar"); pin.appendChild(bar);
    var kinds = el("div", "ec-cchips"); kinds.setAttribute("role", "group"); var kl = el("span", "ec-seg-l"); kl.textContent = ""; bar.appendChild(kinds);
    var plats = el("div", "ec-cchips"); plats.setAttribute("role", "group"); bar.appendChild(plats);
    D.kindBtns = []; D.platBtns = [];
    ["cents", "thousands", "all"].forEach(function (k) {
      var b = el("button", "ec-cchip"); b.type = "button"; b.setAttribute("data-k", k); b.addEventListener("click", function () { S.kind = k; E.hset({ ek: k === "cents" ? null : k }); refresh(true); });
      kinds.appendChild(b); D.kindBtns.push(b);
    });
    ["all"].concat(D.platforms).forEach(function (k) {
      var b = el("button", "ec-cchip"); b.type = "button"; b.setAttribute("data-p", k); b.addEventListener("click", function () { S.plat = k; E.hset({ ep: k === "all" ? null : k }); refresh(true); });
      plats.appendChild(b); D.platBtns.push(b);
    });
    D.allG = el("div", "ec-cchips"); D.allG.setAttribute("role", "group"); bar.appendChild(D.allG);
    D.allBtns = [false, true].map(function (v) { var b = el("button", "ec-cchip"); b.type = "button"; b.addEventListener("click", function () { S.all = v; E.hset({ er: v ? "all" : null }); refresh(true); }); D.allG.appendChild(b); return b; });
    var tools = el("div", "ov-endtools"); bar.appendChild(tools); E.themeSwitch(tools);
    D.head = el("p", "ec-head ov-endhead"); D.sub = el("p", "ec-sub"); D.defs = el("p", "ec-sub ov-defs"); pin.appendChild(D.head); pin.appendChild(D.sub); pin.appendChild(D.defs);
    stage = el("div", "ov-endstage"); stage.setAttribute("role", "img"); pin.appendChild(stage);
    D.flat = el("div", "ov-eflat"); D.flat.hidden = true; pin.appendChild(D.flat);
    D.key = el("p", "ec-key"); pin.appendChild(D.key);
    D.note = el("p", "ov-endnote"); pin.appendChild(D.note);
    texts();
  }
  function texts() {
    D.kindBtns.forEach(function (b) { var k = b.getAttribute("data-k"); b.textContent = E.t("en_k_" + k); b.setAttribute("aria-pressed", String(S.kind === k)); });
    D.platBtns.forEach(function (b) { var k = b.getAttribute("data-p"); b.textContent = k === "all" ? E.t("en_p_all") : E.pname(k); b.setAttribute("aria-pressed", String(S.plat === k)); });
    D.head.textContent = E.t("en_h"); D.sub.textContent = E.t("en_how"); D.defs.textContent = defs();
    var na = rowsAll().length, nt = na; if (!S.all) nt = rowsNow().length; else { S.all = false; nt = rowsNow().length; S.all = true; }
    D.allG.hidden = nt === na; D.allG.setAttribute("aria-label", E.t("en_rows"));
    D.allBtns.forEach(function (b, i) { b.textContent = i ? E.t("en_every", { n: E.int(na) }) : E.t("en_top"); b.setAttribute("aria-pressed", String(S.all === !!i)); });
    D.key.textContent = "";
    D.platforms.forEach(function (k) { var s = el("span", "ov-ki ec-pchip", E.pname(k)); s.style.setProperty("--pc", E.pcol(k, E.theme())); D.key.appendChild(s); });
    if (D.isFlat) { D.key.appendChild(el("span", "ov-ki ov-k-f99", E.t("en_fb_k99"))); D.key.appendChild(el("span", "ov-ki ov-k-f00", E.t("en_fb_k00"))); }
    else D.key.appendChild(el("span", "ov-ki ov-k-txt", E.t("en_key_row") + "; " + E.t("en_key_bar") + "; " + E.t("en_y")));
    // left out
    var skip = D.skipped.filter(function (s) { return s.p === "amazon" && s.currency === "USD"; })[0], list = [];
    if (skip) list.push(E.t("en_left_a", { n: E.int(skip.n) }));
    D.note.textContent = (!S.all && nt < na ? E.t("en_topn", { k: E.int(TOPN), a: E.int(nt), b: E.int(na) }) + " " : "") + (list.length ? E.t("en_left", { list: list.join("; "), min: E.int(D.min_n) }) : "");
  }

  // ------------------------------------------------------------------ takes, computed from the counts
  function takes() {
    var by = {};
    D.rows.forEach(function (r) { (by[r.p] = by[r.p] || []).push(r); });
    var items = [];
    D.platforms.forEach(function (k) {
      var rs = by[k]; if (!rs) return;
      var kind = rs.slice().sort(function (a, b) { return b.n - a.n; })[0].kind, sel = rs.filter(function (r) { return r.kind === kind; });
      var n = sel.reduce(function (a, r) { return a + r.n; }, 0), c = sel.reduce(function (a, r) { return a + r.c[99]; }, 0);
      items.push(E.t("en_t99_i", { p: E.pname(k), v: E.pct(c / n, 1), u: E.t("en_u_" + (kind === "thousands" ? "thousands" : "cents")) }));
    });
    take("o4", E.t("en_t99", { list: items.join(", ") }));
    function find(p, cur) { for (var i = 0; i < D.rows.length; i++) if (D.rows[i].p === p && D.rows[i].currency === cur) return D.rows[i]; return null; }
    var sh = find("shopify", "USD"), et = find("etsy", "USD"), t = "";
    if (sh && et) t = E.t("en_tleft", { a: E.pct(share(sh, 99), 1), b: E.pct(share(sh, 1), 1), c: E.pct(share(et, 99), 1), d: E.pct(share(et, 1), 1) });
    var m0 = D.rows.filter(function (r) { var mx = Math.max.apply(null, r.c); return r.c[0] === mx; }).length;
    take("o4b", t + " " + E.t("en_t00", { a: E.int(m0), b: E.int(D.rows.length) }));
  }

  // ------------------------------------------------------------------ 3D stage
  function maxShare(rows) { var m = 0.0001; rows.forEach(function (r) { var mx = Math.max.apply(null, r.c) / r.n; if (mx > m) m = mx; }); return m; }
  function refresh(anim) {
    var rows = rowsNow(), phone = doc.documentElement.clientWidth < 600;
    D.isFlat = phone || !D.gl || rows.length === 0 || (!sc && !!D.failed);
    texts();
    if (!sc && D.gl && !phone && !D.failed) return;                  // the 3D figure is still loading
    var useFlat = phone || !D.gl || rows.length === 0 || !sc;
    D.flat.hidden = !useFlat; stage.hidden = useFlat; D.defs.textContent = defs();
    if (useFlat) { flatList(rows); return; }
    sideList(rows);
    sc.pad = rows.length > LIST_MIN ? { l: 70, r: 110, t: 14, b: 52 } : { l: 150, r: 96, t: 14, b: 52 };   // room for the row labels
    sc.set(rows, E.theme(), maxShare(rows)); D.rowsNow = rows; sc.home();
    sc.setGrow(anim && !E.reduced() ? 0 : 1);
    if (anim && !E.reduced()) tw = { t: 0, d: 0.7 };
    lsig = ""; needs = 3; kick();
  }
  var lsig = "";
  function kick() { if (!running && renderer && visible && !stage.hidden) { running = true; last = performance.now(); requestAnimationFrame(loop); } }
  function loop(now) {
    if (!visible || stage.hidden) { running = false; return; }
    var dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (tw) { tw.t += dt; var u = Math.min(1, tw.t / tw.d); sc.setGrow(1 - Math.pow(1 - u, 3)); if (u >= 1) tw = null; }
    draw();
    needs = Math.max(0, needs - 1);
    if (tw || needs > 0) requestAnimationFrame(loop); else running = false;
  }
  function size() {
    var b = (cvs || stage).getBoundingClientRect(), w = Math.max(200, b.width), h = Math.max(200, b.height), px = Math.min(2.5, window.devicePixelRatio || 1);
    D.w = w; D.h = h; if (renderer) { renderer.setPixelRatio(px); renderer.setSize(w, h, false); }
    if (sc) sc.resize(w, h);
  }
  function draw() {
    renderer.setClearColor(0x000000, 0); renderer.clear(); sc.place(); sc.render(renderer); labels();
  }
  function labels() {
    var rows = D.rowsNow || [], c = sc.cam, g = sc.grow;
    var sig = [D.w, D.h, c.yaw.toFixed(3), c.pitch.toFixed(3), c.dist.toFixed(2), rows.length, E.lang(), E.theme(), g >= 0.99 ? 1 : 0, S.kind, S.plat].join("|");
    if (sig === lsig) return; lsig = sig;
    labEl.textContent = "";
    if (!rows.length) return;
    function span(cls, txt, x, y, tr) { var d = el("span", cls, txt); d.style.left = x + "px"; d.style.top = y + "px"; if (tr) d.style.transform = tr; labEl.appendChild(d); return d; }
    function hit(b, list, pad) { pad = pad || 0; return list.some(function (o) { return b.x0 < o.x1 + pad && b.x1 > o.x0 - pad && b.y0 < o.y1 + pad && b.y1 > o.y0 - pad; }); }
    var zF = sc.zFront, n = rows.length, th = E.theme(), obst = [], few = n <= LIST_MIN;
    // x ticks under the front edge, and the axis title (names the kind of ending shown)
    var maxY = 0;
    [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 99].forEach(function (e) {
      var p = sc.project(sc.xOf(e), 0, zF + 0.9); maxY = Math.max(maxY, p.y); span("ov-etick", two(e), p.x, p.y + 3, "translateX(-50%)");
      obst.push({ x0: p.x - 9, x1: p.x + 9, y0: p.y + 2, y1: p.y + 17 });
    });
    // axis title under the lowest tick, kept inside the stage
    var mid = sc.project(0, 0, zF + 0.9); span("ov-eaxis", axisTitle(rows), mid.x, Math.min(maxY + 22, D.h - 16), "translateX(-50%)");
    if (few) { fewLabels(rows, span, th); return; }
    // the bars near 00 of every row are obstacles for the row labels (their projected columns, base to top)
    var pw = Math.max(3, Math.abs(sc.project(sc.xOf(99), 0, zF).x - sc.project(sc.xOf(0), 0, zF).x) / 99);
    rows.forEach(function (r, i) {
      for (var e = 0; e < 4; e++) {
        var z = (i - (n - 1) / 2) * sc.zs, a = sc.project(sc.xOf(e), 0, z), b = sc.project(sc.xOf(e), sc.heightAt(i, e), z);
        obst.push({ x0: Math.min(a.x, b.x) - pw / 2 - 1, x1: Math.max(a.x, b.x) + pw / 2 + 1, y0: Math.min(a.y, b.y) - 2, y1: Math.max(a.y, b.y) + 1 });
      }
    });
    // spike labels on the front row: 00, 50, 90, 95, 99 always; a label that would touch another one is lifted
    var spk = [];
    if (g >= 0.99) {
      var fr = rows[n - 1];
      SPIKES.slice().sort(function (a, b) { return a - b; }).forEach(function (e) {
        var s = share(fr, e), p = sc.project(sc.xOf(e), sc.heightAt(n - 1, e), zF), y = p.y - 32, b;
        for (var k = 0; k < 4; k++) { b = { x0: p.x - 18, x1: p.x + 18, y0: y, y1: y + 29 }; if (!hit(b, spk, 1)) break; y -= 30; }
        spk.push(b);
        var d = el("span", "ov-spike"); d.style.left = p.x + "px"; d.style.top = y + "px";
        d.appendChild(el("b", null, two(e))); d.appendChild(el("i", null, E.pct(s, s < 0.01 ? 1 : 0))); labEl.appendChild(d);
        if (y < p.y - 34) { var t = el("span", "ov-elead2"); t.style.left = p.x + "px"; t.style.top = (y + 29) + "px"; t.style.height = Math.max(0, p.y - y - 31) + "px"; labEl.appendChild(t); }
      });
    }
    obst = obst.concat(spk);
    // row labels left of the floor's left edge, past the 00 bars, joined to their row by a leader line; the front row first,
    // then the first and last row of each platform, then the rest from the front; a label that would touch a bar, a spike
    // label or another label is left out (the side list names every row)
    var order = rows.map(function (r, i) { return { r: r, i: i, k: i === n - 1 ? 2 : (i === 0 || rows[i - 1].p !== r.p || i === n - 1 || rows[i + 1].p !== r.p) ? 1 : 0 }; })
      .sort(function (a, b) { return b.k - a.k || b.i - a.i; });
    var placed = [], leads = [], edge = sc.xOf(0) - 0.6;
    order.forEach(function (q) {
      var z = (q.i - (n - 1) / 2) * sc.zs, tw = q.r.currency.length * 7.4 + 22, a = sc.project(sc.xOf(0) - 0.5 * (sc.xOf(1) - sc.xOf(0)), 0, z);
      for (var dx = 0.35; dx < 0.5; dx += 0.45) {
        var p = sc.project(edge - dx, 0, z), b = { x0: p.x - 4 - tw, x1: p.x - 2, y0: p.y - 8, y1: p.y + 8 };
        if (b.x0 < 2 || b.y0 < 2 || b.y1 > D.h - 2) continue;
        if (hit(b, obst, 1) || hit(b, placed, 2)) continue;
        if (leads.some(function (L) { return L.y > b.y0 && L.y < b.y1 && L.x0 < b.x1 && L.x1 > b.x0; })) continue;
        placed.push(b); leads.push({ x0: p.x, x1: a.x, y: p.y });
        var d = span("ov-erow ec-pchip", q.r.currency, p.x - 4, p.y, "translate(-100%, -50%)"); d.style.setProperty("--pc", E.pcol(q.r.p, th));
        var L = el("span", "ov-elead"); var len = Math.hypot(a.x - p.x, a.y - p.y), ang = Math.atan2(a.y - p.y, a.x - p.x);
        L.style.left = p.x + "px"; L.style.top = p.y + "px"; L.style.width = len + "px"; L.style.transform = "rotate(" + ang + "rad)"; L.style.borderTopColor = E.pcol(q.r.p, th);
        labEl.appendChild(L);
        return;
      }
    });
    // scale bar at the right end of the front row
    var target = 0.2, h0 = sc.hs * target, a = sc.project(sc.xOf(99) + 0.9, 0, zF), b = sc.project(sc.xOf(99) + 0.9, h0, zF);
    var bar = el("span", "ov-escale"); bar.style.left = a.x + "px"; bar.style.top = b.y + "px"; bar.style.height = Math.max(8, a.y - b.y) + "px"; labEl.appendChild(bar);
    var sl = span("ov-escl", E.t("en_scale", { p: E.pct(target, 0) }), a.x + 6, b.y - 2, "");
    if (a.x + 6 + sl.offsetWidth > D.w - 4) { sl.style.left = (D.w - 4) + "px"; sl.style.top = (b.y - 18) + "px"; sl.style.transform = "translateX(-100%)"; }
  }
  // few rows: every row is named at its left end with its share ending in 00, and carries its share ending in 99 at its right end
  function fewLabels(rows, span, th) {
    var n = rows.length, dx = sc.xOf(1) - sc.xOf(0), hd = null;
    rows.forEach(function (r, i) {
      var z = (i - (n - 1) / 2) * sc.zs, a = sc.project(sc.xOf(0) - 4 * dx, 0, z), b = sc.project(sc.xOf(99) + 5 * dx, 0, z);
      var d = span("ov-erow ov-efew", "", a.x, a.y, "translate(-100%, -50%)"), nm = el("i", "ec-pchip", E.pname(r.p) + " " + r.currency); nm.style.setProperty("--pc", E.pcol(r.p, th));
      d.appendChild(nm); d.appendChild(el("b", null, E.pct(share(r, 0), 0)));
      span("ov-erow ov-efew", "", b.x, b.y, "translateY(-50%)").appendChild(el("b", null, E.pct(share(r, 99), share(r, 99) < 0.01 ? 1 : 0)));
      if (!i) hd = [a, b];
    });
    span("ov-ehd", E.t("en_c00"), hd[0].x, hd[0].y - 27, "translateX(-100%)"); span("ov-ehd", E.t("en_c99"), hd[1].x, hd[1].y - 27);
  }
  // axis title: the kind of ending in view (cents, thousands of đồng or rupiah, whole units)
  function axisTitle(rows) {
    var ks = {}, curs = {}; rows.forEach(function (r) { ks[r.kind] = 1; curs[r.currency] = 1; });
    var kk = Object.keys(ks);
    if (kk.length === 1 && kk[0] === "cents") return E.t("en_x_cents");
    if (kk.length === 1 && kk[0] === "thousands") return E.t(Object.keys(curs).length === 1 && curs.VND ? "en_x_vnd" : "en_x_thousands");
    if (kk.length === 1) return E.t("en_x_units");
    return E.t("en_x_mixed");
  }
  // side list (more than LIST_MIN rows): every row, back to front, in the order of the ridges; hover a name to pick its ridge
  var LIST_MIN = 15;
  function sideList(rows) {
    var on = rows.length > LIST_MIN && !!sc;
    if (!D.list) { D.list = el("div", "ov-elist"); stage.appendChild(D.list); }
    D.list.hidden = !on; D.listItems = [];
    var was = stage.classList.contains("has-list"); stage.classList.toggle("has-list", on);
    if (was !== on) size();
    D.list.textContent = ""; if (!on) return;
    D.list.appendChild(el("p", "ov-elh", E.t("en_list_h")));
    var ol = el("ol", "ov-elol"); ol.classList.toggle("ov-el2", rows.length > 22); D.list.appendChild(ol);
    var th = E.theme();
    rows.forEach(function (r, i) {
      if (i === 0 || rows[i - 1].p !== r.p) ol.appendChild(el("li", "ov-elg", E.pname(r.p)));
      var li = el("li", "ec-pchip", r.currency);
      li.style.setProperty("--pc", E.pcol(r.p, th));
      li.addEventListener("pointerenter", function () { sc.setHl(i, -1); hlItem(i); needs = 2; kick(); });
      li.addEventListener("pointerleave", function () { sc.setHl(-1, -1); hlItem(-1); needs = 2; kick(); });
      ol.appendChild(li); D.listItems.push(li);
    });
  }
  function hlItem(i) { (D.listItems || []).forEach(function (li, j) { li.classList.toggle("is-hl", j === i); }); }
  function hover(e) {
    if (!sc || stage.hidden) return;
    if (D.list && e.target.closest && e.target.closest(".ov-elist")) return;
    var b = cvs.getBoundingClientRect(), hit = sc.pick(e.clientX - b.left, e.clientY - b.top);
    if (!hit) { if (sc.hl.r >= 0) { sc.setHl(-1, -1); hlItem(-1); needs = 2; kick(); } E.hideCard(); stage.style.cursor = "grab"; return; }
    if (sc.hl.r !== hit.row || sc.hl.e !== hit.e) { sc.setHl(hit.row, hit.e); hlItem(hit.row); needs = 2; kick(); }
    var r = D.rowsNow[hit.row];
    stage.style.cursor = "pointer";
    E.card(e.clientX, e.clientY, E.pname(r.p) + " · " + r.currency, [
      [E.t("en_card_row"), E.pname(r.p) + " · " + r.currency + " (" + E.t("en_kind_" + r.kind) + ")"], [E.t("en_card_end"), two(hit.e)],
      [E.t("en_card_share"), E.pct(share(r, hit.e), 1)], [E.t("en_card_n"), E.t("en_card_of", { a: E.int(r.c[hit.e]), b: E.int(r.n) })], [E.t("en_card_ex"), example(r, hit.e)]
    ], E.pcol(r.p, E.theme()));
  }
  function pointer() {
    var drag = null;
    stage.addEventListener("pointerdown", function (e) { if (e.target.closest && e.target.closest(".ov-zoom, .ov-elist")) return; drag = { x: e.clientX, y: e.clientY }; stage.style.cursor = "grabbing"; });
    window.addEventListener("pointerup", function () { drag = null; });
    stage.addEventListener("pointermove", function (e) {
      if (drag && e.buttons) { sc.turn(e.clientX - drag.x, e.clientY - drag.y); drag.x = e.clientX; drag.y = e.clientY; E.hideCard(); lsig = ""; needs = 2; kick(); return; }
      hover(e);
    });
    stage.addEventListener("pointerleave", function () { E.hideCard(); if (sc.hl.r >= 0) { sc.setHl(-1, -1); hlItem(-1); needs = 2; kick(); } });
    stage.addEventListener("wheel", function (e) { if (!(e.ctrlKey || e.metaKey)) return; e.preventDefault(); sc.zoom(e.deltaY > 0 ? 1.08 : 0.92); lsig = ""; needs = 2; kick(); }, { passive: false });
    stage.addEventListener("dblclick", function () { sc.home(); lsig = ""; needs = 2; kick(); });
    var z = el("div", "ov-zoom ov-ezoom");
    [["+", "en_zin", 0.87], ["−", "en_zout", 1.15], ["⟲", "en_reset", 0]].forEach(function (a) {
      var x = el("button", "se-btn", a[0]); x.type = "button"; function lab() { x.setAttribute("aria-label", E.t(a[1])); x.title = E.t(a[1]); } lab(); E.onLang(lab);
      x.addEventListener("click", function () { if (a[2]) sc.zoom(a[2]); else sc.home(); lsig = ""; needs = 2; kick(); }); z.appendChild(x);
    });
    stage.appendChild(z);
  }

  // ------------------------------------------------------------------ the interim phone view and the no-WebGL list
  function flatList(rows) {
    var f = D.flat; f.textContent = "";
    f.appendChild(el("p", "ov-fbh", E.t("en_fb_h"))); f.appendChild(el("p", "ov-fbn", E.t("en_fb_n")));
    if (!rows.length) { f.appendChild(el("p", "ov-fbn", E.t("en_none"))); return; }
    var mx = 0.0001; rows.forEach(function (r) { mx = Math.max(mx, share(r, 99), share(r, 0)); });
    var th = E.theme(), hd = el("div", "ov-fbr ov-fbhd"); hd.appendChild(el("span", null, ""));   // column heads
    hd.appendChild(el("span", null, E.t("en_fb_99"))); hd.appendChild(el("span", null, E.t("en_fb_00"))); f.appendChild(hd);
    rows.forEach(function (r) {
      var row = el("div", "ov-fbr"), col = E.pcol(r.p, th);
      row.appendChild(el("span", "ov-fbn1", E.pname(r.p) + " · " + r.currency));
      [[99, "ov-fb99"], [0, "ov-fb00"]].forEach(function (a) {
        var s = share(r, a[0]), w = el("span", "ov-fbw"), b = el("span", "ov-fbbar " + a[1]); b.style.width = Math.max(1, s / mx * 100) + "%"; b.style.setProperty("--pc", col);
        w.appendChild(b); w.appendChild(el("span", "ov-fbv", E.pct(s, 1))); row.appendChild(w);
      });
      f.appendChild(row);
    });
  }

  // ------------------------------------------------------------------ start
  function onTheme() { if (!host || !D.rows) return; texts(); if (sc) { var rows = rowsNow(); sideList(rows); sc.set(rows, E.theme(), maxShare(rows)); sc.setGrow(1); lsig = ""; needs = 3; kick(); } else refresh(false); }
  function loadGL() {
    if (D.loading || sc) return; D.loading = true;
    E.three().then(function (T) {
      THREE = T; cvs = el("canvas", "ov-gl"); stage.appendChild(cvs); labEl = el("div", "ov-elabels"); stage.appendChild(labEl);
      try { renderer = new THREE.WebGLRenderer({ canvas: cvs, antialias: true, alpha: true }); } catch (e) { E.warn(e); D.gl = false; D.failed = true; refresh(false); return; }
      THREE.ColorManagement.enabled = false; renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.autoClear = false; sc = E.endScene(THREE, { theme: E.theme() }); pointer(); size();
      if (window.ResizeObserver) new ResizeObserver(function () { size(); lsig = ""; needs = 3; kick(); }).observe(stage);
      if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) { needs = 3; kick(); } }, { rootMargin: "100px" }).observe(stage);
      cvs.addEventListener("webglcontextlost", function (e) { e.preventDefault(); running = false; });
      cvs.addEventListener("webglcontextrestored", function () { needs = 3; kick(); });
      refresh(true);
    }).catch(function (e) { E.warn(e); D.gl = false; D.failed = true; refresh(false); });
  }
  function init() {
    host = doc.querySelector('[data-ov="o4"]'); if (!host) return;
    E.whenSeen(host, function () {
      Promise.all([E.data("overview", "endings.json"), E.data("overview", "meta.json")]).then(function (a) {
        var d = a[0]; D.rows = d.rows; D.skipped = d.skipped; D.min_n = d.min_n; D.platforms = []; D.rows.forEach(function (r) { if (D.platforms.indexOf(r.p) < 0) D.platforms.push(r.p); });
        D.gl = E.glOK(); var k = E.hget("ek"), p = E.hget("ep"); S.all = E.hget("er") === "all";
        S.kind = k === "thousands" || k === "all" ? k : "cents"; S.plat = D.platforms.indexOf(p) >= 0 ? p : "all";
        host.classList.add("ec-hero"); host.setAttribute("data-ec-themed", ""); E.applyTheme();
        build(); takes(); stage.setAttribute("aria-label", E.t("en_h"));
        E.onLang(function () { texts(); takes(); lsig = ""; if (sc && D.rowsNow) sideList(D.rowsNow); if (D.flat && !D.flat.hidden) flatList(rowsNow()); needs = 3; kick(); });
        E.onTheme(onTheme); E.onWidth(function () { size(); if (D.gl && !sc && doc.documentElement.clientWidth >= 600) loadGL(); refresh(false); });
        if (!D.gl || doc.documentElement.clientWidth < 600) { refresh(false); return; }
        loadGL();
      }).catch(function (e) { E.warn(e); host.textContent = E.t("fail"); });
    });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
