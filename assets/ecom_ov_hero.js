/* E-commerce atlas v2.0, overview hero part 2 of 3: "Five windows, one floor" (Thinh's spec, 2026-12-15).
   One three.js renderer (one WebGL context) draws five display windows with scissor viewports, each running the reduced
   hero of its chapter (EC.scenes.<key>(THREE, mini data, {mini: true}) from ecom_<chapter>_scene.js), then the shared
   floor (ecom_ov_floor.js). The stage sticks while the reader scrolls the steps: 0 five windows, 1-5 one window each
   (platform order), 6 fold, 7 compare spreads, 8 explore. Every number comes from data/ecommerce/overview/*.json.
   Fallbacks: no WebGL 2 -> note + 2D canvas of step 8 (ecom_ov_flat.js); reduced motion -> end states, cuts, still
   windows; phones (< 600 px) -> windows in a 3-and-2 grid. Hash: kw=<slot>, ov=spread|disc. */
(function () {
  "use strict";
  var E = window.EC, doc = document;
  var MINI = { shopify: "shopify", etsy: "etsy", amazon: "amazon", lazada: "vn", tiki: "vn" };
  E.add({
    s0_head: "Five platforms, one question", s0_sub: "Every window runs a small version of one chapter's opening figure. Scroll on.",
    cap_shopify: "No common marketplace: each store is an island", cap_etsy: "Common search, differentiated goods",
    cap_amazon: "Common search, standard goods", cap_lazada: "Common search, standard goods, Vietnam", cap_tiki: "Common search, Vietnam, a high-price flag",
    items_label: "items priced on the five platforms in this atlas",
    h_shopify: "of Shopify stores ship only to their own country; {vn} stores ship to Vietnam.",
    h_etsy: "is the median spread on Etsy over the atlas's {k} shared search terms, on-topic listings only (the Etsy chapter, with its own term list, gives its own figure): within a term, the 90th-percentile price over the 10th.",
    h_amazon: "is the median ratio of the landed cost in Vietnam (price, shipping and Amazon's import-fee estimate) to the US price.",
    h_lazada: "of Lazada items in these searches show a lower price next to a crossed-out reference price.",
    h_tiki: "of Tiki items in these searches show a lower price next to a crossed-out reference price.",
    open: "Open chapter →", fold_head: "Same search, five platforms",
    fold_sub: "“{t}”: the widest spread ({w}) is {x} as wide as the narrowest ({n}). Each dot is one item; curves show where prices bunch.",
    cmp_head: "Median spread over {k} search terms: {list}.",
    cmp_not: "The spread does not simply narrow along the design order.", cmp_yes: "The spread narrows along the design order.",
    cmp_sub: "Bars run from the 10th to the 90th percentile, dots mark the median. Spreads within a search term mix different goods.",
    ex_head: "Pick a search term", ex_sub: "Hover a row for its numbers; click a row to open that platform's chapter at this term.",
    spread_lab: "spread", axis: "price per item, US$", show: "Show", m_spread: "Spread", m_disc: "Discounts", play: "Play", stop: "Stop",
    zin: "Zoom in", zout: "Zoom out", reset: "Reset view", noref: "no reference price", few_cell: "not enough items",
    c_items: "Items", c_p10: "10th percentile", c_p50: "Median", c_p90: "90th percentile", c_spread: "Spread (p90 / p10)",
    c_disc: "Share discounted", c_depth: "Median discount", c_on: "On topic",
    c_median_only: "Median only (10 to 29 items)", c_click: "Click to open the chapter", why_few: "fewer than 3 platforms with 30 items",
    key_pts: "one dot = one item", key_curve: "price curve", key_bar: "10th to 90th percentile", key_dot: "median",
    key_disc: "fill = share discounted (darker = more); Etsy grey: no reference price", stage_label: "Five platforms, one search term"
  }, {
    s0_head: "Năm nền tảng, một câu hỏi", s0_sub: "Mỗi ô kính chạy một bản nhỏ của hình mở đầu một chương. Hãy cuộn tiếp.",
    cap_shopify: "Không có chợ chung: mỗi cửa hàng là một hòn đảo", cap_etsy: "Tìm kiếm chung, hàng khác biệt",
    cap_amazon: "Tìm kiếm chung, hàng tiêu chuẩn", cap_lazada: "Tìm kiếm chung, hàng tiêu chuẩn, Việt Nam", cap_tiki: "Tìm kiếm chung, Việt Nam, có cờ giá cao",
    items_label: "sản phẩm có giá trên năm nền tảng trong bản đồ này",
    h_shopify: "cửa hàng Shopify chỉ giao trong nước mình; {vn} cửa hàng giao tới Việt Nam.",
    h_etsy: "là độ phân tán trung vị trên Etsy qua {k} từ khóa chung của atlas, chỉ tính tin đăng đúng chủ đề (chương Etsy dùng danh sách từ khóa riêng nên có con số riêng): trong một từ khóa, giá ở phân vị 90 so với phân vị 10.",
    h_amazon: "là tỷ số trung vị giữa giá về tới Việt Nam (giá, phí vận chuyển và ước tính thuế nhập khẩu của Amazon) và giá ở Mỹ.",
    h_lazada: "sản phẩm Lazada trong các tìm kiếm này có giá thấp hơn bên cạnh một giá tham chiếu bị gạch.",
    h_tiki: "sản phẩm Tiki trong các tìm kiếm này có giá thấp hơn bên cạnh một giá tham chiếu bị gạch.",
    open: "Mở chương →", fold_head: "Cùng một tìm kiếm, năm nền tảng",
    fold_sub: "“{t}”: độ phân tán rộng nhất ({w}) bằng {x} độ phân tán hẹp nhất ({n}). Mỗi chấm là một sản phẩm; đường cong cho thấy giá tụ ở đâu.",
    cmp_head: "Độ phân tán trung vị qua {k} từ khóa: {list}.",
    cmp_not: "Độ phân tán không đơn giản hẹp dần theo thứ tự thiết kế.", cmp_yes: "Độ phân tán hẹp dần theo thứ tự thiết kế.",
    cmp_sub: "Thanh chạy từ phân vị 10 tới phân vị 90, chấm là trung vị. Độ phân tán trong một từ khóa gộp nhiều mặt hàng khác nhau.",
    ex_head: "Chọn một từ khóa", ex_sub: "Rê chuột lên một hàng để xem số liệu; bấm để mở chương của nền tảng đó ở từ khóa này.",
    spread_lab: "độ phân tán", axis: "giá mỗi sản phẩm, US$", show: "Hiển thị", m_spread: "Độ phân tán", m_disc: "Giảm giá", play: "Chạy", stop: "Dừng",
    zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn", noref: "không có giá tham chiếu", few_cell: "chưa đủ sản phẩm",
    c_items: "Sản phẩm", c_p10: "Phân vị 10", c_p50: "Trung vị", c_p90: "Phân vị 90", c_spread: "Độ phân tán (p90 / p10)",
    c_disc: "Tỷ lệ giảm giá", c_depth: "Mức giảm trung vị", c_on: "Đúng chủ đề",
    c_median_only: "Chỉ có trung vị (10 đến 29 sản phẩm)", c_click: "Bấm để mở chương", why_few: "dưới 3 nền tảng có 30 sản phẩm",
    key_pts: "một chấm = một sản phẩm", key_curve: "đường cong giá", key_bar: "phân vị 10 tới 90", key_dot: "trung vị",
    key_disc: "màu nền = tỷ lệ giảm giá (đậm hơn = nhiều hơn); Etsy màu xám: không có giá tham chiếu", stage_label: "Năm nền tảng, một từ khóa"
  });

  var H = E.ovHero = {};
  var root, sticky, stageEl, cvs, ov, bigEl, headEl, subEl, linkEl, ctlEl, keyEl;
  var meta, hero, PTS, THREE, renderer, floor, minis = {}, wins = [], step = -1, slot = 0, mode = "spread";
  var W = 800, Hh = 500, px = 1, needs = 2, running = false, tweens = [], playT = null, dragging = null;
  var frames = window.__ovFrames = [];
  var LW = {};   // label widths, measured once (no layout per frame)

  function plats() { return E.PLAT; }
  function slotRow(s) { return hero.slots[s]; }
  function cellsOf(s) { return hero.cells.filter(function (c) { return c.slot === s; }); }
  function slabel(s) { var r = slotRow(s); return E.vi() ? r.label_vi : r.label_en; }

  // ------------------------------------------------------------------ tweens
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function tw(obj, key, to, dur, delay) {
    tweens = tweens.filter(function (t) { return !(t.o === obj && t.k === key); });
    if (E.reduced() || !dur) { obj[key] = to; needs = 2; return; }
    tweens.push({ o: obj, k: key, a: obj[key], b: to, d: dur, t: -(delay || 0) }); kick();
  }
  function stepTweens(dt) {
    tweens = tweens.filter(function (t) {
      t.t += dt; if (t.t < 0) return true;
      var u = Math.min(1, t.t / t.d); t.o[t.k] = t.a + (t.b - t.a) * ease(u); return u < 1;
    });
  }

  // ------------------------------------------------------------------ window layout (CSS px of the stage)
  function layout(active) {
    var out = [], ph = E.phone(), pad = 14, gap = ph ? 10 : 16;
    if (ph) {
      var w3 = (W - 2 * pad - 2 * gap) / 3, h3 = Math.min((Hh - 90) / 2, w3 * 1.45);
      for (var i = 0; i < 5; i++) {
        var r = i < 3 ? 0 : 1, c = i < 3 ? i : i - 3, off = r ? (w3 + gap) / 2 : 0;
        out.push({ x: pad + off + c * (w3 + gap), y: 18 + r * (h3 + 52), w: w3, h: h3 });
      }
    } else {
      var w = (W - 2 * pad - 4 * gap) / 5, h = Math.min(Hh - 120, w * 1.75);
      for (var j = 0; j < 5; j++) {
        var k = j - 2, s = 1 - 0.05 * Math.abs(k);
        out.push({ x: pad + j * (w + gap) + w * (1 - s) / 2, y: 16 + 9 * k * k + h * (1 - s) / 2, w: w * s, h: h * s });
      }
    }
    if (active >= 0) {   // the active window comes forward; the others step back
      var a = out[active], bw = Math.min(W * (ph ? 0.92 : 0.5), (Hh - 70) / 1.25), bh = Math.min(Hh - 70, bw * 1.25);
      out = out.map(function (r, i) {
        if (i === active) return { x: (W - bw) / 2, y: 12, w: bw, h: bh };
        var sh = 0.72, cx = r.x + r.w / 2 + (i < active ? -1 : 1) * W * 0.06;
        return { x: cx - r.w * sh / 2, y: r.y + r.h * (1 - sh) / 2 + 30, w: r.w * sh, h: r.h * sh };
      });
      void a;
    }
    return out;
  }

  // ------------------------------------------------------------------ overlay (frames, names, captions, labels)
  function buildOverlay() {
    ov.textContent = "";
    wins = plats().map(function (p, i) {
      var f = doc.createElement("div"); f.className = "ov-win"; f.style.setProperty("--pc", p.col);
      var n = doc.createElement("p"); n.className = "ov-wname"; var c = doc.createElement("p"); c.className = "ov-wcap";
      f.appendChild(n); f.appendChild(c); ov.appendChild(f);
      return { el: f, name: n, cap: c, k: p.k, r: { x: 0, y: 0, w: 0, h: 0 }, bright: 0.6, fold: 0, i: i };
    });
    H.labels = doc.createElement("div"); H.labels.className = "ov-labels"; ov.appendChild(H.labels);
    wins.forEach(function (w) { w.r = layout(-1)[w.i]; });
    textWins();
  }
  function textWins() { wins.forEach(function (w) { w.name.textContent = E.pname(w.k); w.cap.textContent = E.t("cap_" + w.k); }); }
  function placeWins() {
    wins.forEach(function (w) {
      var r = w.r, s = w.el.style;
      s.left = r.x + "px"; s.top = r.y + "px"; s.width = r.w + "px"; s.height = r.h + "px";
      s.opacity = String(Math.max(0, 1 - w.fold * 1.4) * (0.45 + 0.55 * w.bright));
      s.transform = "perspective(900px) rotateX(" + (w.fold * 72) + "deg)";
      w.el.classList.toggle("is-dim", w.bright < 0.5);
    });
  }
  function axisLabels() {
    var L = H.labels; L.textContent = "";
    var S = floor.state; if (S.floor < 0.3) return;
    L.style.opacity = String(Math.min(1, (S.floor - 0.3) / 0.5));
    var ph = E.phone();
    plats().forEach(function (p, pi) {
      var row = floor.rows[pi], z = E.ovRowZ(pi);
      var a = floor.project(E.ovX(-0.5), 0, z, W, Hh);
      var d = doc.createElement("span"); d.className = "ov-rl ec-pchip"; d.style.setProperty("--pc", p.col);
      d.textContent = E.pname(p.k); d.style.top = (a.y - 9) + "px"; L.appendChild(d); var lw = LW[d.textContent] || (LW[d.textContent] = d.offsetWidth); d.style.left = Math.max(4, a.x - 8 - lw) + "px";
      var c = row && row.cell;
      if (S.bars > 0.4 || (c && c.status !== "full" && S.curve > 0.5)) {
        var b = floor.project(E.ovX(4.2), 0, z, W, Hh), s = doc.createElement("span"); s.className = "ov-sl";
        s.textContent = !c || c.status === "few" || c.status === "out" ? E.t("few_cell") : c.status === "median" ? E.t("median_only") :
          (ph ? "" : E.pname(p.k) + " · ") + E.times(c.spread);
        s.style.left = Math.min(W - 70, b.x + 6) + "px"; s.style.top = (b.y - 9) + "px"; L.appendChild(s);
      }
    });
    E.OV_TICKS.forEach(function (t) {
      var q = floor.project(E.ovX(t), 0, E.ovRowZ(4) + 0.9, W, Hh), s = doc.createElement("span"); s.className = "ov-tick";
      s.textContent = E.usd(Math.pow(10, t), 0); s.style.left = q.x + "px"; s.style.top = (q.y + 4) + "px"; L.appendChild(s);
    });
    var q2 = floor.project(E.ovX(1.85), 0, E.ovRowZ(4) + 0.9, W, Hh), ax = doc.createElement("span"); ax.className = "ov-axis";
    ax.textContent = E.t("axis"); ax.style.left = q2.x + "px"; ax.style.top = (q2.y + 24) + "px"; L.appendChild(ax);
  }

  // ------------------------------------------------------------------ steps
  function chapterHead(k) {
    var ch = (meta.chapters || {})[MINI[k] === "vn" ? "vn" : k] || {};
    if (k === "shopify") return [E.pct(ch.home_only_share), E.t("h_shopify", { vn: E.int(ch.vn_stores) })];
    if (k === "etsy") return [E.times(meta.median_spread.etsy.median), E.t("h_etsy", { k: E.int(meta.median_spread.etsy.slots) })];
    if (k === "amazon") return [E.times(ch.landed_ratio_median), E.t("h_amazon")];
    return [E.pct(ch[k + "_disc_share"]), E.t("h_" + k)];
  }
  function spreadList() {
    return plats().map(function (p) { return E.pname(p.k) + " " + E.times(meta.median_spread[p.k].median); }).join(", ");
  }
  function texts() {
    var big = "", head = "", sub = "", link = null;
    if (step <= 0) { big = E.int(meta.total_items); head = E.t("s0_head"); sub = E.t("items_label") + ". " + E.t("s0_sub"); }
    else if (step <= 5) {
      var k = plats()[step - 1].k, h = chapterHead(k); big = h[0]; head = h[1];
      sub = E.t("cap_" + k); link = E.withKw(E.chPage(MINI[k]));
    } else if (step === 6) {
      var r = slotRow(slot);
      big = r.ratio ? E.times(r.ratio) : "–"; head = E.t("fold_head");
      sub = r.ratio ? E.t("fold_sub", { t: slabel(slot), w: E.pname(r.widest), n: E.pname(r.narrowest), x: E.times(r.ratio) }) : "";
    } else if (step === 7) {
      var ks = meta.median_spread.tiki.slots;
      big = E.times(Math.min.apply(null, plats().map(function (p) { return meta.median_spread[p.k].median; }))) + " – " +
        E.times(Math.max.apply(null, plats().map(function (p) { return meta.median_spread[p.k].median; })));
      head = E.t("cmp_head", { k: E.int(meta.slots_ok), list: spreadList() }) + " " + E.t(meta.spread_narrows_along_design ? "cmp_yes" : "cmp_not");
      sub = E.t("cmp_sub"); void ks;
    } else {
      var r2 = slotRow(slot); big = r2.ratio ? E.times(r2.ratio) : "–"; head = E.t("ex_head") + ": " + slabel(slot);
      sub = E.t("ex_sub");
    }
    bigEl.textContent = big; headEl.textContent = head; subEl.textContent = sub;
    if (link) { linkEl.hidden = false; linkEl.href = link; linkEl.textContent = E.t("open"); } else linkEl.hidden = true;
    ctlEl.hidden = step !== 8; keyText();
  }
  function keyText() {
    keyEl.textContent = "";
    if (step < 6) return;
    var items = [["ov-k-pt", E.t("key_pts")], ["ov-k-curve", E.t("key_curve")]];
    if (step >= 7) items.push(["ov-k-bar", E.t("key_bar")], ["ov-k-dot", E.t("key_dot")]);
    if (mode === "disc") items.push(["ov-k-disc", E.t("key_disc")]);
    items.forEach(function (it) { var s = doc.createElement("span"); s.className = "ov-ki " + it[0]; s.textContent = it[1]; keyEl.appendChild(s); });
  }
  H.setStep = function (k) {
    if (k === step) return;
    var prev = step; step = k;
    root.classList.toggle("is-explore", k === 8);
    var S = floor ? floor.state : null;
    if (k <= 5) {
      var act = k >= 1 ? k - 1 : -1, L = layout(act);
      wins.forEach(function (w, i) { tw(w.r, "x", L[i].x, 0.9); tw(w.r, "y", L[i].y, 0.9); tw(w.r, "w", L[i].w, 0.9); tw(w.r, "h", L[i].h, 0.9);
        tw(w, "bright", act < 0 ? 0.6 : i === act ? 1 : 0.3, 0.7); tw(w, "fold", 0, 0.8); });
      if (S) { tw(S, "floor", 0, 0.5); tw(S, "fold", 0, 0.6); tw(S, "rise", 0, 0.4); tw(S, "curve", 0, 0.4); tw(S, "bars", 0, 0.3); }
      if (floor) { var F = floor.FRONT; tw(floor.cam, "pitch", F.pitch, 0.6); tw(floor.cam, "dist", F.dist, 0.6); tw(floor.cam, "yaw", 0, 0.6); }
    } else {
      var L2 = layout(-1);
      wins.forEach(function (w, i) { tw(w.r, "x", L2[i].x, 0.8); tw(w.r, "y", L2[i].y + 40, 1.2); tw(w.r, "w", L2[i].w, 0.8); tw(w.r, "h", L2[i].h, 0.8);
        tw(w, "fold", 1, 1.1); tw(w, "bright", 0, 1.1); });
      if (S) {
        var first = prev < 6;
        tw(S, "floor", 1, 0.8); tw(S, "fold", 1, first ? 1.7 : 0.4, first ? 0.2 : 0); tw(S, "rise", 1, first ? 1.5 : 0.4, first ? 1.6 : 0);
        tw(S, "curve", 1, 1.0, first ? 2.6 : 0); tw(S, "bars", k >= 7 ? 1 : 0, 0.8, k === 7 && first ? 3.4 : 0);
        var HM = floor.HOME; tw(floor.cam, "pitch", HM.pitch, first ? 2.0 : 0.6); tw(floor.cam, "dist", HM.dist, first ? 2.0 : 0.6);
        if (k < 8) tw(floor.cam, "yaw", 0, 0.6);
      }
    }
    if (k !== 8) stopPlay();
    texts(); needs = 2; kick();
  };

  // ------------------------------------------------------------------ term (slot) and mode
  function decode(buf) {
    var n = meta.points.n, off = 3 * n + (3 * n) % 2;
    var p = new Uint8Array(buf, 0, n), s = new Uint8Array(buf, n, n), r = new Uint8Array(buf, 2 * n, n), lp = new Int16Array(buf.slice(off, off + 2 * n));
    var by = {};
    for (var i = 0; i < n; i++) {
      var k = s[i] + ":" + p[i]; if (!by[k]) by[k] = { lp: [], r: [] };
      by[k].lp.push(lp[i] / 1000); by[k].r.push(r[i]);
    }
    return by;
  }
  function ptsOf(s) { var o = {}; plats().forEach(function (p, pi) { var b = PTS[s + ":" + pi]; if (b) o[p.k] = b; }); return o; }
  H.setSlot = function (s, write) {
    slot = s;
    if (floor) floor.setSlot(s, cellsOf(s), ptsOf(s), hero.grid);
    if (write) E.setKw(s);
    if (H.sel) H.sel.set(s);
    if (floor && step >= 6 && !E.reduced()) { floor.state.rise = 0; floor.state.fold = 1; tw(floor.state, "rise", 1, 0.9); }
    texts(); needs = 2; kick();
  };
  H.setMode = function (m) {
    mode = m; if (floor) floor.setMode(m);
    E.hset({ ov: m === "spread" ? null : m });
    if (H.segBtns) H.segBtns.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-m") === m ? "true" : "false"); });
    keyText(); needs = 2; kick();
  };
  function okSlots() { return hero.slots.filter(function (r) { return r.ok; }).map(function (r) { return r.slot; }); }
  function stopPlay() { if (playT) { clearInterval(playT); playT = null; if (H.playBtn) H.playBtn.textContent = E.t("play"); } }
  function togglePlay() {
    if (playT) { stopPlay(); return; }
    var L = okSlots(); H.playBtn.textContent = E.t("stop");
    playT = setInterval(function () { var i = L.indexOf(slot); H.setSlot(L[(i + 1) % L.length], true); }, 2500);
  }

  // ------------------------------------------------------------------ controls
  function controls() {
    ctlEl.textContent = "";
    var row = doc.createElement("div"); row.className = "ec-crow";
    var opts = hero.slots.map(function (r) { return { slot: r.slot, label_en: r.label_en, label_vi: r.label_vi, ok: r.ok, why_en: "fewer than 3 platforms with 30 items", why_vi: "dưới 3 nền tảng có 30 sản phẩm" }; });
    H.sel = E.slotSelect(row, opts, slot, function (v) { stopPlay(); H.setSlot(v, false); });
    var seg = doc.createElement("span"); seg.className = "ec-seg";
    var sl = doc.createElement("span"); sl.className = "ec-seg-l"; seg.appendChild(sl);
    var g = doc.createElement("span"); g.className = "se-seg"; H.segBtns = [];
    ["spread", "disc"].forEach(function (m) {
      var b = doc.createElement("button"); b.type = "button"; b.setAttribute("data-m", m);
      b.addEventListener("click", function () { stopPlay(); H.setMode(m); }); g.appendChild(b); H.segBtns.push(b);
    });
    seg.appendChild(g); row.appendChild(seg);
    H.playBtn = doc.createElement("button"); H.playBtn.type = "button"; H.playBtn.className = "ec-cchip";
    H.playBtn.addEventListener("click", togglePlay); row.appendChild(H.playBtn);
    ctlEl.appendChild(row);
    function txt() {
      sl.textContent = E.t("show"); H.segBtns[0].textContent = E.t("m_spread"); H.segBtns[1].textContent = E.t("m_disc");
      H.playBtn.textContent = E.t(playT ? "stop" : "play");
    }
    txt(); E.onLang(txt); H.setMode(mode);
  }
  function zoomBtns() {
    var z = doc.createElement("div"); z.className = "ov-zoom";
    [["+", "zin", 0.87], ["−", "zout", 1.15], ["⟲", "reset", 0]].forEach(function (b) {
      var x = doc.createElement("button"); x.type = "button"; x.className = "se-btn"; x.textContent = b[0];
      x.setAttribute("aria-label", E.t(b[1])); x.title = E.t(b[1]);
      x.addEventListener("click", function () { stopPlay(); if (b[2]) floor.zoom(b[2]); else floor.home(); needs = 2; kick(); });
      z.appendChild(x);
    });
    stageEl.appendChild(z); H.zoom = z;
  }

  // ------------------------------------------------------------------ pointer: drag to turn (explore), hover card, click
  function pointer() {
    stageEl.addEventListener("pointerdown", function (e) { stopPlay(); if (step !== 8) return; dragging = { x: e.clientX, y: e.clientY, moved: 0 }; });
    window.addEventListener("pointerup", function () { dragging = null; });
    stageEl.addEventListener("pointermove", function (e) {
      var b = stageEl.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top;
      if (dragging && e.buttons) {
        var dx = e.clientX - dragging.x, dy = e.clientY - dragging.y; dragging.moved += Math.abs(dx) + Math.abs(dy);
        dragging.x = e.clientX; dragging.y = e.clientY; floor.turn(dx, dy); needs = 2; kick(); E.hideCard(); return;
      }
      if (step < 6) return;
      var pi = floor.pick(mx, my, W, Hh);
      if (pi !== floor.hl) { floor.hl = pi; needs = 2; kick(); }
      if (pi < 0) { E.hideCard(); stageEl.style.cursor = step === 8 ? "grab" : ""; return; }
      stageEl.style.cursor = "pointer"; card(pi, e.clientX, e.clientY);
    });
    stageEl.addEventListener("pointerleave", function () { floor && (floor.hl = -1); E.hideCard(); needs = 2; kick(); });
    stageEl.addEventListener("click", function (e) {
      if (step < 6 || (dragging && dragging.moved > 6)) return;
      var b = stageEl.getBoundingClientRect(), pi = floor.pick(e.clientX - b.left, e.clientY - b.top, W, Hh);
      if (pi >= 0) location.href = E.chPage(plats()[pi].ch) + "#kw=" + slot;
    });
    stageEl.addEventListener("dblclick", function () { if (step === 8) { floor.home(); needs = 2; kick(); } });
    stageEl.addEventListener("wheel", function () { stopPlay(); }, { passive: true });
  }
  function card(pi, x, y) {
    var p = plats()[pi], c = floor.rows[pi] && floor.rows[pi].cell, r = slotRow(slot), rows = [];
    rows.push(r.label_en + " · " + r.label_vi);
    if (!c || c.status === "out" || c.status === "few") rows.push(E.t("few_cell") + (c && c.n ? " (" + E.int(c.n) + ")" : ""));
    else {
      rows.push([E.t("c_items"), E.int(c.n)]);
      if (c.status === "median") { rows.push([E.t("c_p50"), E.usd(c.p50)]); rows.push(E.t("c_median_only")); }
      else {
        rows.push([E.t("c_p10"), E.usd(c.p10)], [E.t("c_p50"), E.usd(c.p50)], [E.t("c_p90"), E.usd(c.p90)], [E.t("c_spread"), E.times(c.spread)]);
      }
      if (p.k === "etsy") rows.push([E.t("c_disc"), E.t("noref")]);
      else if (c.disc_share != null) { rows.push([E.t("c_disc"), E.pct(c.disc_share)]); if (c.depth_p50 != null) rows.push([E.t("c_depth"), E.pct(c.depth_p50)]); }
      if (c.on_share != null) rows.push([E.t("c_on"), E.pct(c.on_share)]);
      rows.push(E.t("c_click"));
    }
    E.card(x, y, E.pname(p.k), rows, p.col);
  }

  // ------------------------------------------------------------------ render loop (one context; scissor windows)
  function kick() { if (!running && renderer) { running = true; last = performance.now(); requestAnimationFrame(loop); } }
  var last = 0, tSec = 0;
  function miniActive() { return step <= 5 || wins.some(function (w) { return w.fold < 0.99; }); }
  function loop(now) {
    var dt = Math.min(0.05, (now - last) / 1000); last = now; tSec += dt;
    var t0 = performance.now();
    stepTweens(dt);
    var anim = tweens.length > 0, mAct = miniActive() && !E.reduced();
    if (anim || mAct || needs > 0) { draw(dt); frames.push(performance.now() - t0); if (frames.length > 600) frames.shift(); }
    needs = Math.max(0, needs - 1);
    if (anim || mAct || needs > 0) requestAnimationFrame(loop); else running = false;
  }
  function draw(dt) {
    renderer.setScissorTest(false); renderer.setClearColor(0x000000, 0); renderer.clear();
    placeWins();
    var slow = step <= 0 ? 0.45 : 1;
    if (miniActive()) {
      renderer.setScissorTest(true);
      wins.forEach(function (w) {
        var m = minis[w.k], r = w.r, a = Math.max(0, 1 - w.fold * 1.4);
        if (a <= 0.01 || r.w < 4) return;
        var x = Math.round(r.x + 1), y = Math.round(Hh - r.y - r.h + 1), ww = Math.round(r.w - 2), hh = Math.round(r.h - 2);
        renderer.setViewport(x, y, ww, hh); renderer.setScissor(x, y, ww, hh);
        renderer.setClearColor(0x0b1620, a); renderer.clear();
        if (!m) return;
        if (m._w !== ww || m._h !== hh) { m.resize(ww, hh); m._w = ww; m._h = hh; }
        if (m.setBright) m.setBright(w.bright * a);
        if (!E.reduced()) m.tick(dt * slow * (w.bright > 0.5 ? 1 : 0.5), tSec);
        renderer.render(m.scene, m.camera);
      });
      renderer.setScissorTest(false);
    }
    if (floor && floor.state.floor > 0.01) {
      renderer.setViewport(0, 0, W, Hh); floor.place(); floor.apply(); renderer.render(floor.scene, floor.camera);
    }
    if (floor) axisLabels();
  }
  function resize() {
    var b = stageEl.getBoundingClientRect(); W = Math.max(200, b.width); Hh = Math.max(200, b.height);
    px = Math.min(2, window.devicePixelRatio || 1);
    if (renderer) { renderer.setPixelRatio(px); renderer.setSize(W, Hh, false); }
    if (floor) floor.resize(W, Hh, px);
    var L = layout(step >= 1 && step <= 5 ? step - 1 : -1);
    wins.forEach(function (w, i) { if (step < 6) w.r = L[i]; else { w.r = L[i]; w.r.y += 40; } });
    needs = 2; kick();
  }

  // ------------------------------------------------------------------ minis
  function loadMinis() {
    Object.keys(MINI).forEach(function (k) {
      var ch = MINI[k];
      E.data("overview", "mini/" + ch + ".json").then(function (d) {
        var f = E.scenes && E.scenes[ch];
        if (!f) return;
        try { minis[k] = f(THREE, d, { mini: true, dark: true, platform: ch === "vn" ? k : undefined }); minis[k].tick(0, 0); } catch (e) { E.warn(e); }
        needs = 2; kick();
      }).catch(E.warn);
    });
  }

  // ------------------------------------------------------------------ scroll steps
  function observeSteps() {
    var els = root.querySelectorAll(".ov-step");
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) H.setStep(+e.target.getAttribute("data-step")); });
    }, { rootMargin: "-45% 0px -45% 0px" });
    els.forEach(function (el) { io.observe(el); });
  }

  // ------------------------------------------------------------------ start
  H.init = function () {
    root = doc.getElementById("ov-hero"); if (!root) return;
    sticky = root.querySelector(".ov-sticky"); stageEl = root.querySelector(".ov-stage");
    bigEl = root.querySelector(".ec-big"); headEl = root.querySelector(".ec-head"); subEl = root.querySelector(".ec-sub");
    linkEl = root.querySelector(".ov-open"); ctlEl = root.querySelector(".ec-ctl"); keyEl = root.querySelector(".ec-key");
    stageEl.setAttribute("aria-label", E.t("stage_label"));
    Promise.all([E.data("overview", "meta.json"), E.data("overview", "hero.json"), E.data("overview", "points.bin")]).then(function (a) {
      meta = a[0]; hero = a[1]; PTS = decode(a[2]); H.meta = meta; H.hero = hero;
      E.facts(meta); E.onLang(function () { E.facts(meta); });
      var k = E.kw(); slot = k != null && hero.slots[k] && hero.slots[k].ok ? k : meta.default_slot;
      mode = E.hget("ov") === "disc" ? "disc" : "spread";
      E.onLang(function () { texts(); textWins(); needs = 2; kick(); });
      if (!E.glOK()) { flat(); return; }
      start();
    }).catch(function (e) { E.warn(e); bigEl.textContent = ""; headEl.textContent = E.t("fail"); });
  };
  function flat() {
    root.classList.add("ov-noflat3d");
    E.glNote(sticky, function () { root.classList.remove("ov-noflat3d"); var f = root.querySelector(".ov-flat"); if (f) f.remove(); start(); });
    if (E.ovFlat) E.ovFlat(stageEl, meta, hero, slot, mode);
    step = 8; texts(); ctlEl.hidden = true;
  }
  function start() {
    E.three().then(function (T) {
      THREE = T;
      cvs = doc.createElement("canvas"); cvs.className = "ov-gl"; stageEl.appendChild(cvs);
      ov = doc.createElement("div"); ov.className = "ov-ov"; stageEl.appendChild(ov);
      try { renderer = new THREE.WebGLRenderer({ canvas: cvs, antialias: true, alpha: true }); } catch (e) { E.warn(e); cvs.remove(); ov.remove(); flat(); return; }
      renderer.autoClear = false;
      cvs.addEventListener("webglcontextlost", function (e) { e.preventDefault(); running = false; });
      cvs.addEventListener("webglcontextrestored", function () { needs = 2; kick(); });
      floor = E.ovFloor(THREE, {}); H.floor = floor;
      buildOverlay(); controls(); zoomBtns(); pointer();
      resize(); E.onWidth(resize);
      if (window.ResizeObserver) { var lastH = 0; new ResizeObserver(function () { var h = stageEl.clientHeight; if (Math.abs(h - lastH) > 1) { lastH = h; resize(); } }).observe(stageEl); }
      floor.setSlot(slot, cellsOf(slot), ptsOf(slot), hero.grid); floor.setMode(mode);
      floor.cam.pitch = floor.FRONT.pitch; floor.cam.dist = floor.FRONT.dist;
      loadMinis();
      H.setStep(0); observeSteps();
      if (E.reduced()) { needs = 2; }
      kick();
    }).catch(function (e) { E.warn(e); flat(); });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", H.init); else H.init();
})();
