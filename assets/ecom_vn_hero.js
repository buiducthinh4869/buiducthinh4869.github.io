/* E-commerce atlas, chapter "Tiki and Lazada": the opening figure "Price drops" (section.ec-hero).
   Five steps chosen with chips (no scroll story): 1 items at their original prices, 2 the drop to the selling price,
   3 colour by discount depth, 4 stalk height = items sold and the median price of the best-selling tenth, 5 explore
   (platform, search term, colour by). Scene in ecom_vn_scene.js (EC.scenes.vn); this file makes the renderer, the labels
   (2D canvas over the stage), gestures, the hover card and the 2D fallback (ecom_vn_flat.js). Every number comes from
   meta.json, points.json, lanes.json. Hash: st (2..5), pf (tiki | lazada), hl (search term), cb (kind | org).
   Reduced motion: end states, cuts. Drag to turn, + / - / reset, double-click resets; nothing turns by itself. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN, hero = document.querySelector(".ec-hero");
  if (!E || !V || !hero) return;
  E.add({
    st1: "Items", st2: "The drop", st3: "Depth", st4: "What sells", st5: "Explore", steps: "Steps of the figure",
    h1: "Every dot is an item for sale on Tiki or Lazada",
    s1: "Each dot sits at the item's original price in US$ on a log scale. Rows are the {n} search terms; Lazada fills the left half of each row and Tiki the right. Drag to turn the floor.",
    h2: "{lz} of Lazada items sell below an original price; on Tiki, {tk} do",
    s2: "Every dot moves from the original price to the selling price. Items with no lower selling price stay where they are and turn grey.",
    h3: "A discounted item is marked down by a median {lz} on Lazada and {tk} on Tiki",
    s3: "Colour is the depth of the discount, 1 minus selling price over original price: under 10%, 10 to 25%, 25 to 50%, 50% or more.",
    h4: "In the best-selling tenth of each search, {a} of Lazada items are discounted against {b} of the rest; on Tiki, {c} against {d}",
    s4: "Height is the items-sold band (none, 1–9, 10–99, 100–999, 1,000 or more); the white line joins the median price of the best-selling tenth of each search. {dir} Sales are cumulative, and Lazada's counts are rounded (for example 1.1K), so its tenth is approximate.",
    dir_more: "In both, the best-selling tenth is discounted more often.", dir_less: "In both, the best-selling tenth is discounted less often.", dir_mix: "The two platforms differ.",
    h5: "Choose a platform, a search term and a colour",
    s5: "Hover a dot or a row for its figures; click a row to set the search term in the sections below. Item titles are not shown.",
    big4: "{a} vs {b}", c_plat: "Platform", both: "Both", c_term: "Search term", c_col: "Colour by", cb_band: "Discount depth", cb_kind: "Store type (Tiki)", cb_org: "Origin (Tiki)",
    k_orig: "Original price", k_sell: "Selling price", k_grey: "No discount", k_lz: "Lazada, left half", k_tk: "Tiki, right half", k_stalk: "Height: items-sold band",
    k_line: "Median price of the best-selling tenth", k0: "Other store", k1: "Official store", k2: "Trusted store", k3: "No store type (Lazada)",
    o0: "Vietnam", o1: "China", o2: "South Korea", o3: "Japan", o4: "Other country", o5: "Not shown (or Lazada)",
    axis: "price in US$, log scale →", ax_vnd: "price in US$ (VND below), log scale →", zin: "Zoom in", zout: "Zoom out", reset: "Reset view",
    nogl: "The browser did not give this view WebGL 2 just now. Try again or reload the page. Below, the same figure as a still picture.",
    lost: "The graphics card paused this view. It comes back by itself, or reload the page.", toast: "Search term set: {t}. The sections below follow it.",
    disc_lbl: "discounted", vis: "{n} items shown"
  }, {
    st1: "Sản phẩm", st2: "Giá giảm", st3: "Mức giảm", st4: "Bán chạy", st5: "Khám phá", steps: "Các bước của hình",
    h1: "Mỗi chấm là một sản phẩm đang bán trên Tiki hoặc Lazada",
    s1: "Mỗi chấm nằm ở giá gốc của sản phẩm, tính bằng US$ trên thang log. Mỗi hàng là một trong {n} từ khóa; Lazada ở nửa trái của hàng, Tiki ở nửa phải. Kéo để xoay sàn.",
    h2: "{lz} sản phẩm Lazada bán dưới giá gốc; trên Tiki là {tk}",
    s2: "Mỗi chấm chuyển từ giá gốc xuống giá bán. Sản phẩm không có giá bán thấp hơn giữ nguyên chỗ và chuyển sang màu xám.",
    h3: "Sản phẩm được giảm giá có mức giảm trung vị {lz} trên Lazada và {tk} trên Tiki",
    s3: "Màu là mức giảm giá, bằng 1 trừ giá bán chia giá gốc: dưới 10%, 10 đến 25%, 25 đến 50%, từ 50% trở lên.",
    h4: "Trong một phần mười bán chạy nhất của mỗi từ khóa, {a} sản phẩm Lazada được giảm giá so với {b} ở phần còn lại; trên Tiki là {c} so với {d}",
    s4: "Chiều cao là nhóm số đã bán (chưa có, 1–9, 10–99, 100–999, từ 1.000 trở lên); đường trắng nối giá trung vị của một phần mười bán chạy nhất ở mỗi từ khóa. {dir} Số đã bán là tích lũy, và số của Lazada được làm tròn (ví dụ 1,1K), nên phần mười của Lazada chỉ là gần đúng.",
    dir_more: "Ở cả hai nền tảng, nhóm bán chạy nhất được giảm giá thường hơn.", dir_less: "Ở cả hai nền tảng, nhóm bán chạy nhất được giảm giá ít hơn.", dir_mix: "Hai nền tảng khác nhau.",
    h5: "Chọn nền tảng, từ khóa và màu",
    s5: "Rê chuột lên một chấm hoặc một hàng để xem số liệu; bấm vào một hàng để đặt từ khóa cho các phần bên dưới. Tên sản phẩm không được hiển thị.",
    big4: "{a} so với {b}", c_plat: "Nền tảng", both: "Cả hai", c_term: "Từ khóa", c_col: "Tô màu theo", cb_band: "Mức giảm giá", cb_kind: "Loại gian hàng (Tiki)", cb_org: "Xuất xứ (Tiki)",
    k_orig: "Giá gốc", k_sell: "Giá bán", k_grey: "Không giảm giá", k_lz: "Lazada, nửa trái", k_tk: "Tiki, nửa phải", k_stalk: "Chiều cao: nhóm số đã bán",
    k_line: "Giá trung vị của một phần mười bán chạy nhất", k0: "Gian hàng khác", k1: "Gian hàng chính hãng", k2: "Gian hàng tin cậy", k3: "Không có loại gian hàng (Lazada)",
    o0: "Việt Nam", o1: "Trung Quốc", o2: "Hàn Quốc", o3: "Nhật Bản", o4: "Nước khác", o5: "Không hiển thị (hoặc Lazada)",
    axis: "giá bằng US$, thang log →", ax_vnd: "giá bằng US$ (kèm VND bên dưới), thang log →", zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn",
    nogl: "Trình duyệt chưa cấp WebGL 2 cho hình này. Hãy thử lại hoặc tải lại trang. Bên dưới là cùng hình đó dưới dạng ảnh tĩnh.",
    lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.", toast: "Đã đặt từ khóa: {t}. Các phần bên dưới theo từ khóa này.",
    disc_lbl: "giảm giá", vis: "{n} sản phẩm đang hiện"
  });
  var stage = hero.querySelector(".ec-stage"), bigEl = hero.querySelector(".ec-big"), headEl = hero.querySelector(".ec-head"),
    subEl = hero.querySelector(".ec-sub"), ctl = hero.querySelector(".ec-ctl"), navEl = hero.querySelector(".ec-stepnav"), keyEl = hero.querySelector(".ec-key");
  var M, PT, LN, S = null, THREE_ = null, renderer = null, box = null, ov = null, step = 0, plat = null, hlSlot = null, cb = 0, hov = null, dragged = false;
  var raf = 0, last = 0, flat = null, note = null, busy = false, toastEl = null, toastT = 0, benchOn = 0, needOv = true;
  var PLN = ["lazada", "tiki"], CBS = ["band", "kind", "org"];
  E.vnHero = { get S() { return S; }, get step() { return step; } };

  // ---------------------------------------------------------------- text per step
  function words() {
    var H = M.hero, T = H.top, k = step;
    if (k === 0) return [E.int(M.headline.items), E.t("h1"), E.t("s1", { n: E.int(M.slots.length) })];
    if (k === 1) return [E.pct(H.lazada_disc_share) + " vs " + E.pct(H.tiki_disc_share), E.t("h2", { lz: E.pct(H.lazada_disc_share), tk: E.pct(H.tiki_disc_share) }), E.t("s2")];
    if (k === 2) return [E.pct(H.lazada_depth_median) + " vs " + E.pct(H.tiki_depth_median), E.t("h3", { lz: E.pct(H.lazada_depth_median), tk: E.pct(H.tiki_depth_median) }), E.t("s3")];
    if (k === 3) {
      var a = T.lazada, b = T.tiki;
      if (!a || !b || a.top_disc_share == null || b.top_disc_share == null || a.top_n < 30 || b.top_n < 30) return ["", E.t("k_stalk"), E.t("s4", { dir: "" })];
      var more = a.top_disc_share > a.rest_disc_share && b.top_disc_share > b.rest_disc_share, less = a.top_disc_share < a.rest_disc_share && b.top_disc_share < b.rest_disc_share;
      return [E.t("big4", { a: E.pct(a.top_disc_share), b: E.pct(a.rest_disc_share) }),
        E.t("h4", { a: E.pct(a.top_disc_share), b: E.pct(a.rest_disc_share), c: E.pct(b.top_disc_share), d: E.pct(b.rest_disc_share) }),
        E.t("s4", { dir: E.t(more ? "dir_more" : less ? "dir_less" : "dir_mix") })];
    }
    var n = 0, i, c = PT.cols;
    for (i = 0; i < PT.n; i++) if ((plat == null || c.plat[i] === plat) && (hlSlot == null || c.slot[i] === hlSlot)) n++;
    return [E.int(n), E.t("h5"), E.t("s5")];
  }
  function text() {
    if (!M) return;
    var w = words(); bigEl.textContent = w[0]; headEl.textContent = w[1]; subEl.textContent = w[2];
    navEl.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-selected", String(+b.dataset.k === step)); });
    keyDraw();
    if (box) box.setAttribute("aria-label", w[1]);
  }
  function sw(colr, cls) { var s = V.el("span", "ec-sw " + (cls || "")); if (colr) s.style.background = colr; return s; }
  function keyDraw() {
    keyEl.textContent = "";
    var PAL = E.VN_PAL, items = [], k = step;
    if (k === 0) items = [[sw(null, "ec-vn-pale"), E.t("k_orig")], [sw(V.PCOL.lazada, "ec-vn-dot"), E.t("k_lz")], [sw(V.PCOL.tiki, "ec-vn-dot"), E.t("k_tk")]];
    else if (k === 1) items = [[sw(null, "ec-vn-pale"), E.t("k_orig")], [sw("#e0608f", "ec-vn-dot"), E.t("k_sell")], [sw(PAL[0][2], "ec-vn-dot"), E.t("k_grey")]];
    else {
      var mode = k === 4 ? CBS[cb] : "band";
      if (mode === "band") for (var b = 0; b < 5; b++) items.push([sw(PAL[1][b], "ec-vn-dot"), V.bandName(b)]);
      else if (mode === "kind") [1, 2, 0, 3].forEach(function (j) { items.push([sw(PAL[2][j], "ec-vn-dot"), E.t("k" + j)]); });
      else for (var o = 0; o < 6; o++) items.push([sw(PAL[3][o], "ec-vn-dot"), E.t("o" + o)]);
      if (k === 3) { items.push([sw(null, "ec-vn-stalk"), E.t("k_stalk")]); items.push([sw(null, "ec-vn-line"), E.t("k_line")]); }
    }
    items.forEach(function (it) { var s = V.el("span", "ec-ki"); s.appendChild(it[0]); s.appendChild(document.createTextNode(it[1])); keyEl.appendChild(s); });
  }

  // ---------------------------------------------------------------- steps, controls, hash
  function nav() {
    navEl.textContent = ""; navEl.setAttribute("role", "tablist"); navEl.setAttribute("aria-label", E.t("steps"));
    for (var k = 0; k < 5; k++) {
      var b = V.el("button", "ec-chip"); b.type = "button"; b.dataset.k = k; b.setAttribute("role", "tab");
      b.appendChild(V.el("b", null, String(k + 1))); b.appendChild(document.createTextNode(E.t("st" + (k + 1))));
      b.addEventListener("click", function () { go(+this.dataset.k); });
      navEl.appendChild(b);
    }
  }
  function seg(label, opts, cur, fn) {
    var w = V.el("div", "ec-seg"), g = V.el("div", "se-seg");
    if (label) w.appendChild(V.el("span", "ec-seg-l", label));
    g.setAttribute("role", "group"); if (label) g.setAttribute("aria-label", label);
    opts.forEach(function (o) {
      var b = V.el("button", null, o[1]); b.type = "button"; b.setAttribute("aria-pressed", String(o[0] === cur));
      b.addEventListener("click", function () { fn(o[0]); }); g.appendChild(b);
    });
    w.appendChild(g); return w;
  }
  function controls() {
    ctl.textContent = "";
    var row = V.el("div", "ec-crow");
    row.appendChild(seg(E.t("c_plat"), [["", E.t("both")], ["tiki", E.pname("tiki")], ["lazada", E.pname("lazada")]], plat == null ? "" : PLN[plat], function (v) { setPlat(v); }));
    var w = V.el("div", "ec-seg"), sel = V.el("select", "ec-sel ec-vn-sel"); w.appendChild(V.el("span", "ec-seg-l", E.t("c_term")));
    var o0 = V.el("option", null, E.t("all_terms")); o0.value = ""; sel.appendChild(o0);
    V.slots.forEach(function (s) { var o = V.el("option", null, V.slotLabel(s.slot)); o.value = s.slot; sel.appendChild(o); });
    sel.value = hlSlot == null ? "" : String(hlSlot); sel.setAttribute("aria-label", E.t("c_term"));
    sel.addEventListener("change", function () { setSlot(sel.value === "" ? null : +sel.value); if (hlSlot != null) E.setKw(hlSlot); });
    w.appendChild(sel); row.appendChild(w);
    row.appendChild(seg(E.t("c_col"), [["band", E.t("cb_band")], ["kind", E.t("cb_kind")], ["org", E.t("cb_org")]], CBS[cb], function (v) { setCb(CBS.indexOf(v)); }));
    ctl.appendChild(row);
  }
  function setPlat(v) {
    plat = v === "tiki" ? 1 : v === "lazada" ? 0 : null; applyView(true); controls(); text(); E.hset({ pf: v || null });
  }
  function setSlot(s) { hlSlot = s; applyView(false); text(); E.hset({ hl: s }); }
  function setCb(i) { cb = Math.max(0, i); if (S && step === 4) S.setColour(cb === 0 ? 1 : cb + 1); controls(); keyDraw(); E.hset({ cb: cb ? CBS[cb] : null }); wake(); }
  function applyView(moveCam) {
    if (!S) return;
    var ex = step === 4;
    S.setFilter(ex ? plat : null, ex ? hlSlot : null);
    if (moveCam) S.view(S.fit(ex && plat != null ? plat : undefined), E.reduced() ? 0 : 700);
    wake();
  }
  function go(k, fast) {
    var first = step === k && S; step = k; text();
    ctl.hidden = k !== 4; hero.classList.toggle("ec-x", k === 4);
    if (S) {
      S.resize(box.clientWidth, box.clientHeight, pr());
      S.setStep(k, !!fast || E.reduced());
      S.setColour(k === 4 ? (cb === 0 ? 1 : cb + 1) : k >= 2 ? 1 : 0);
      applyView(true);
    }
    drawFlat(); E.hset({ st: k ? k + 1 : null }); hideCard(); wake();
    if (first) return;
  }
  function pr() { return Math.min(2, window.devicePixelRatio || 1); }

  // ---------------------------------------------------------------- labels over the stage
  var TXT = "#f4f1e8", MUT = "#9fb0bd", HALO = "rgba(11,22,32,0.92)";
  function lab(ctx, s, x, y, al, colr, wt, sz) {
    ctx.font = (wt || "") + " " + (sz || 11) + "px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = al || "left";
    ctx.lineWidth = 4; ctx.lineJoin = "round"; ctx.strokeStyle = HALO; ctx.strokeText(s, x, y); ctx.fillStyle = colr || TXT; ctx.fillText(s, x, y);
  }
  function overlay() {
    if (!S || !ov) return;
    var ctx = ov.getContext("2d"), d = pr(), w = box.clientWidth, h = box.clientHeight, phone = E.phone(), vi = E.vi(), rate = M.vnd_per_usd;
    ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, w, h); ctx.textBaseline = "middle";
    var ax = S.axis, z0 = S.wz(0) + 0.85, pl, lp, p, x0, x1;
    [0, 1].forEach(function (q) {
      if (step === 4 && plat != null && plat !== q) return;
      for (lp = Math.ceil(ax.lo); lp <= ax.hi; lp++) {
        if (phone && (lp - Math.ceil(ax.lo)) % 2) continue;
        p = S.project(S.wx(lp, q), 0, z0); if (p[2] > 1) continue;
        lab(ctx, V.usdS(Math.pow(10, lp)), p[0], p[1] + 2, "center", MUT, "", phone ? 10 : 11);
        if (vi && !phone) lab(ctx, V.vndS(Math.pow(10, lp) * rate), p[0], p[1] + 15, "center", "#7d8e9b", "", 10);
      }
      x0 = S.wx(ax.lo, q); x1 = S.wx(ax.hi, q);
      p = S.project((x0 + x1) / 2, 0, z0 + 1.6); if (p[2] > 1) return;
      lab(ctx, E.pname(PLN[q]), p[0], p[1] + (vi && !phone ? 12 : 2), "center", TXT, "600", phone ? 12 : 14);
      var pp = S.project((x0 + x1) / 2, 0, z0 + 1.6), tw = ctx.measureText(E.pname(PLN[q])).width;
      ctx.beginPath(); ctx.arc(pp[0] - tw / 2 - 9, pp[1] + (vi && !phone ? 12 : 2), 4.5, 0, 6.2832); ctx.fillStyle = V.PCOL[PLN[q]]; ctx.fill();
    });
    if (!phone) lab(ctx, E.t(vi ? "ax_vnd" : "axis"), w - 10, h - 12, "right", MUT, "", 10.5);
    // row labels at the left edge of the Lazada half (or of the chosen half)
    var xl = (step === 4 && plat === 1) ? S.wx(ax.lo, 1) - 0.25 : S.wx(ax.lo, 0) - 0.25, ys = [], k;
    for (k = 0; k < 33; k++) ys.push(S.project(xl, 0, S.wz(k)));
    var gap = 1e9; for (k = 1; k < 33; k++) gap = Math.min(gap, Math.abs(ys[k][1] - ys[k - 1][1]));
    var every = phone ? (gap < 10 ? 4 : 3) : gap >= 12 ? 1 : gap >= 8 ? 2 : 3;
    var sel = hlSlot != null ? hlSlot : hov ? hov.slot : null;
    for (k = 0; k < 33; k++) {
      if (k % every && k !== sel) continue;
      if (phone && k !== sel && k % every) continue;
      var s = V.slotLabel(k); if (phone && s.length > 13) s = s.slice(0, 12) + "…";
      lab(ctx, s, Math.max(4, ys[k][0]), ys[k][1], "right", k === sel ? "#ffffff" : TXT, k === sel ? "700" : "500", phone ? 10 : 11);
    }
    needOv = false;
  }

  // ---------------------------------------------------------------- hover card
  function hideCard() { E.hideCard(); hov = null; if (S) S.setHL(null, null); }
  function cardFor(hit, item, ev) {
    var pl = hit.plat, s = hit.slot, L = V.lane(PT, pl, s), ln = LN.lanes[PLN[pl]][s], rate = M.vnd_per_usd, rows = [];
    if (!E.vi()) rows.push([E.t("vi_kw"), V.slotLabel(s, true)]);
    rows.push([E.t("items_n"), E.int(L.n)]);
    if (item) {
      var usd = Math.pow(10, item.ls), b = V.priceBand(usd), lo = V.EDGES[b], hi = V.EDGES[b + 1], cnt = 0;
      L.ls.forEach(function (x) { var u = Math.pow(10, x); if (u >= lo && u < hi) cnt++; });
      rows.push([E.t("v_band"), V.usdS(lo) + " – " + V.usdS(hi)], [E.t("v_band_n"), E.int(cnt)]);
    }
    rows.push(null);
    for (var b2 = 0; b2 < 5; b2++) rows.push([V.bandName(b2), E.int(L.bands[b2])]);
    rows.push([E.t("med_price"), ln.p50 != null ? V.priceBoth(ln.p50, rate) : E.t("few_items")],
      [E.t("med_sold"), ln.sold_med != null ? E.int(ln.sold_med) : E.t("few_items")], [E.t("share_sold"), ln.share_sold != null ? E.pct(ln.share_sold) : "–"]);
    if (pl === 0) rows.push(E.t("lz_round"));
    E.card(ev.clientX, ev.clientY, E.pname(PLN[pl]) + " · " + V.slotLabel(s), rows.filter(function (r) { return r !== null; }), V.PCOL[PLN[pl]]);
  }
  function hover(ev) {
    var r = box.getBoundingClientRect(), px = ev.clientX - r.left, py = ev.clientY - r.top;
    var it = S.pick(px, py), hit = it, row = null;
    if (!it) { row = S.rowAt(px, py); if (row && row.plat != null && (step !== 4 || plat == null || plat === row.plat)) hit = { plat: row.plat, slot: row.slot }; }
    if (!hit) { if (hov) { hideCard(); needOv = true; wake(); } return; }
    var same = hov && hov.plat === hit.plat && hov.slot === hit.slot;
    hov = { plat: hit.plat, slot: hit.slot, item: !!it };
    if (!same) { S.setHL(hit.plat, hit.slot); needOv = true; wake(); }
    cardFor(hit, it, ev);
  }
  function toast(s) {
    if (!toastEl) { toastEl = V.el("p", "ec-toast se-text"); stage.appendChild(toastEl); }
    toastEl.textContent = s; toastEl.hidden = false; clearTimeout(toastT); toastT = setTimeout(function () { toastEl.hidden = true; }, 3200);
  }

  // ---------------------------------------------------------------- gestures
  function gestures() {
    var down = null;
    box.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY, yaw: S.state.yaw, pitch: S.state.pitch, moved: false }; });
    window.addEventListener("pointerup", function () { setTimeout(function () { down = null; }, 0); });
    box.addEventListener("pointermove", function (e) {
      if (down && e.buttons) {
        var dx = e.clientX - down.x, dy = e.clientY - down.y;
        if (Math.abs(dx) + Math.abs(dy) > 5) { down.moved = true; dragged = true; }
        if (down.moved) {
          S.view({ yaw: Math.max(-0.8, Math.min(0.8, down.yaw - dx * 0.005)), pitch: Math.max(0.15, Math.min(1.2, down.pitch + dy * 0.004)) }, 0);
          hideCard(); needOv = true; wake(); return;
        }
      }
      if (e.pointerType === "touch") return;
      hover(e);
    });
    box.addEventListener("pointerleave", function () { if (!down) { hideCard(); needOv = true; wake(); } });
    box.addEventListener("click", function (e) {
      if (down && down.moved) return;
      var touch = e.pointerType === "touch" || E.phone() || (e.sourceCapabilities && e.sourceCapabilities.firesTouchEvents);
      var prev = hov; hover(e);
      if (!hov) return;
      if (touch && !(prev && prev.slot === hov.slot && prev.plat === hov.plat)) return;   // first tap shows the card, second sets the term
      E.setKw(hov.slot); toast(E.t("toast", { t: V.slotLabel(hov.slot) }));
    });
    function reset() { dragged = false; S.view(S.fit(step === 4 && plat != null ? plat : undefined), E.reduced() ? 0 : 600); wake(); }
    box.addEventListener("dblclick", reset);
    var z = V.el("div", "ec-zoom");
    [["+", "zin", 1 / 1.2], ["−", "zout", 1.2], ["⟲", "reset", 0]].forEach(function (b) {
      var btn = V.el("button", "se-btn", b[0]); btn.type = "button"; btn.setAttribute("aria-label", E.t(b[1])); btn.title = E.t(b[1]); btn.dataset.k = b[1];
      btn.addEventListener("click", function () {
        if (!b[2]) { reset(); return; }
        var f = S.fit(step === 4 && plat != null ? plat : undefined).dist; S.view({ dist: Math.max(f * 0.35, Math.min(f * 1.5, S.state.dist * b[2])) }, E.reduced() ? 0 : 300); wake();
      });
      z.appendChild(btn);
    });
    box.appendChild(z);
  }

  // ---------------------------------------------------------------- render loop (on demand)
  function frame(ts) {
    raf = 0; var dt = Math.min(0.05, (ts - last) / 1000); last = ts;
    if (!S || !renderer) return;
    if (benchOn) { S.view({ yaw: -0.16 + 0.4 * Math.sin(ts / 700) }, 0); S.dirty(); }
    var need = S.tick(dt, ts / 1000);
    if (need || needOv || benchOn) { renderer.render(S.scene, S.camera); overlay(); }
    if (need || benchOn) raf = requestAnimationFrame(frame);
  }
  function wake() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  E.vnHero.bench = function (ms) {
    return new Promise(function (ok) {
      var ds = [], t0 = performance.now(), p = t0; benchOn = 1; wake();
      (function f(t) { ds.push(t - p); p = t; if (t - t0 < ms) requestAnimationFrame(f); else { benchOn = 0; ds.shift(); ds.sort(function (a, b) { return a - b; }); ok({ median: ds[ds.length >> 1], p90: ds[Math.floor(ds.length * 0.9)], n: ds.length }); } })(t0);
    });
  };

  // ---------------------------------------------------------------- start, WebGL refused
  function drawFlat() { if (flat && V.flat) V.flat(flat, PT, { step: step, plat: plat, slot: hlSlot, mode: step === 4 ? CBS[cb] : step >= 2 ? "band" : "platform", drop: step >= 1 }); }
  function noGL() {
    if (note) return;
    note = V.el("div", "ec-nogl se-text");
    var p = V.el("p", null, E.t("nogl")), b = V.el("button", "se-btn ec-retry", E.t("gl_retry")); b.type = "button";
    b.addEventListener("click", start); note.appendChild(p); note.appendChild(b); stage.appendChild(note);
    flat = V.el("div", "ec-flat"); stage.appendChild(flat); drawFlat(); setTimeout(start, 1500);
  }
  document.addEventListener("visibilitychange", function () { if (!document.hidden && note) start(); });
  function size() {
    if (!S || !renderer) return;
    var w = box.clientWidth, h = box.clientHeight, d = pr();
    renderer.setPixelRatio(d); renderer.setSize(w, h, false); ov.width = Math.round(w * d); ov.height = Math.round(h * d);
    S.resize(w, h, d); applyView(false); needOv = true; wake();
  }
  function start() {
    if (S || busy) return;
    if (!E.glOK()) { noGL(); return; }
    busy = true;
    E.three().then(function (THREE) {
      busy = false; if (S) return; THREE_ = THREE;
      if (note) { note.remove(); note = null; } if (flat) { flat.remove(); flat = null; }
      box = V.el("div", "ec-stagebox"); var cv = V.el("canvas", "ec-gl"); ov = V.el("canvas", "ec-ov"); box.appendChild(cv); box.appendChild(ov); stage.appendChild(box);
      renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true });
      renderer.setClearColor(0x0b1620, 1);
      cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); var l = box.querySelector(".ec-lost"); if (l) l.hidden = false; });
      cv.addEventListener("webglcontextrestored", function () { var l = box.querySelector(".ec-lost"); if (l) l.hidden = true; needOv = true; S.dirty(); wake(); });
      S = E.scenes.vn(THREE, Object.assign({}, PT, { lanes: LN.lanes }), { dark: true });
      var lost = V.el("p", "ec-lost se-text", E.t("lost")); lost.hidden = true; box.appendChild(lost);
      gestures(); box.setAttribute("role", "img"); box.setAttribute("aria-label", headEl.textContent);
      if (window.ResizeObserver) new ResizeObserver(function () { size(); }).observe(box); else E.onWidth(size);
      size(); go(step, true);
    }).catch(function (e) { busy = false; E.warn(e); noGL(); });
  }
  E.onLang(function () {
    if (!M) return; nav(); controls(); text(); needOv = true; drawFlat();
    if (box) { box.querySelectorAll(".ec-zoom button").forEach(function (b) { b.setAttribute("aria-label", E.t(b.dataset.k)); b.title = E.t(b.dataset.k); }); wake(); }
    if (note) { note.querySelector("p").textContent = E.t("nogl"); note.querySelector("button").textContent = E.t("gl_retry"); }
  });
  E.onWidth(function () { drawFlat(); });

  Promise.all([V.meta(), V.load("points.json"), V.load("lanes.json")]).then(function (r) {
    M = r[0]; PT = r[1]; LN = r[2];
    var st = +E.hget("st"), pf = E.hget("pf"), hl = E.hget("hl"), c = E.hget("cb");
    step = st >= 2 && st <= 5 ? st - 1 : 0; plat = pf === "tiki" ? 1 : pf === "lazada" ? 0 : null;
    hlSlot = hl != null && /^\d+$/.test(hl) && +hl < 33 ? +hl : null; cb = Math.max(0, CBS.indexOf(c));
    nav(); controls(); text(); ctl.hidden = step !== 4;
    var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); start(); } }, { rootMargin: "150px 0px" });
    io.observe(hero);
  }).catch(function (e) { E.warn(e); hero.classList.add("ec-failed"); });
})();
