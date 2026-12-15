/* E-commerce atlas, Amazon chapter: the hero (section.ec-hero), v2.1.
   Five steps chosen by the reader with EC.stepper (chips, arrows, Play): 1 Price, 2 + Shipping, 3 + Import fee (the 3D ridges of
   ecom_amazon_scene.js, the same scene function the overview window uses), 4 Group by group (timed tour, ecom_amazon_tour.js), 5 Explore
   (2D, ecom_amazon_panel.js). Light | Dark switch in the toolbar (EC.themeSwitch). Every number comes from meta.json, layers.json and cols.json.
   Drag to turn, + / - / reset, Ctrl or Cmd + wheel zooms, plain wheel scrolls the page; nothing here listens to scroll. Hash hs=1..5.
   WebGL 2 refused: EC.glNote plus the flat picture (ecom_amazon_flat.js); steps 4 and 5 are 2D and need no WebGL. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am, hero = document.querySelector(".ec-hero");
  if (!E || !A || !hero || !A.panel) return;
  E.add({
    st1: "Price", st2: "+ Shipping", st3: "+ Import fee", st4: "Group by group", st5: "Explore",
    h1: "What these items cost in the US",
    s1: "Each ridge is one group of Amazon product pages, {n} pages in all; the group is the page's top category. A ridge is taller where more pages sit at that price. Across, prices are on a log scale, so each step right multiplies the price. Light shade: the price alone; the median is {v}. Groups with 5 to 19 pages show every page as a dot.",
    h2: "Shipping to Vietnam moves every ridge to the right",
    s2: "Darker shade: price + shipping. The median shipping quoted for Vietnam is {v}, so the median of price + shipping is {w} against {p} for the price alone. The floor arrows show how far each group's median moves.",
    h3: "…and at the door in Vietnam",
    s3: "Darkest shade: price + shipping + Amazon's import-fee estimate, the landed total. Its median is {t}, {x} the price of the same page; {z} of the pages show no import fee. The import fee is Amazon's deposit estimate, not a tariff schedule; the darkest shade is Amazon's own landed total, which on a few pages differs slightly from price + shipping + fee.",
    h4: "One group at a time, in full", s4: "Median landed total ÷ price among the group's pages. Price appears first, then shipping, then the import fee; the tour stops when you touch anything but its own controls.",
    h5: "Pick a group, then add shipping and the import fee", s5: "Pages in the chosen group. Add the parts one by one, in either order; point anywhere on the axis to read the share of pages below that price.",
    big5: "{n} pages",
    k_l0: "Price (light shade)", k_l1: "+ Shipping (darker)", k_l2: "+ Import fee: landed total (darkest)", k_hue: "Each group has its own colour",
    k_dot: "Dots: one page each, for groups with 5 to 19 pages", k_arr: "Floor arrow: how far the median moves; the amount sits at the row's right end (darker swatch: shipping, darkest: import fee)",
    k_enc: "Ridge height = how many pages sit at that price; rows run from the cheapest median at the back to the dearest in front.",
    k_silk1: "One thread = one page (up to 18 per group), standing at its price (the sway is only an effect)", k_silk2: "One thread = one page (up to 18 per group), from its price to price + shipping (the curve is only an effect)", k_silk3: "One thread = one page (up to 18 per group), from its price over price + shipping to the landed total (the curve is only an effect)",
    fx_on: "Show threads", fx_off: "Hide threads",
    zin: "Zoom in", zout: "Zoom out", reset: "Reset view",
    nogl: "The 3D view is not available here, so this is a flat picture of the same ridges.",
    lost: "The graphics card paused this view. It comes back by itself, or reload the page.", swz: "Ctrl or Cmd + wheel zooms the 3D view."
  }, {
    st1: "Giá", st2: "+ Phí gửi", st3: "+ Phí nhập khẩu", st4: "Từng nhóm", st5: "Khám phá",
    h1: "Những món hàng này giá bao nhiêu ở Mỹ",
    s1: "Mỗi dải núi là một nhóm trang sản phẩm Amazon, tổng cộng {n} trang; nhóm là nhóm hàng cấp cao nhất của trang. Dải càng cao thì càng nhiều trang có giá đó. Trục ngang theo thang log, nên mỗi bước sang phải là một lần nhân giá. Sắc nhạt: chỉ có giá; trung vị là {v}. Nhóm có 5 đến 19 trang hiện mỗi trang là một chấm.",
    h2: "Phí gửi về Việt Nam đẩy mọi dải núi sang phải",
    s2: "Sắc đậm hơn: giá + phí gửi. Phí gửi trung vị báo cho Việt Nam là {v}, nên trung vị của giá + phí gửi là {w}, so với {p} khi chỉ có giá. Các mũi tên trên sàn cho thấy trung vị của từng nhóm dịch bao xa.",
    h3: "…và khi hàng tới tận cửa ở Việt Nam",
    s3: "Sắc đậm nhất: giá + phí gửi + khoản ước tính phí nhập khẩu của Amazon, tức tổng khi hàng tới nơi. Trung vị là {t}, gấp {x} giá của chính trang đó; {z} số trang không có phí nhập khẩu. Phí nhập khẩu là khoản đặt cọc ước tính của Amazon, không phải biểu thuế; sắc đậm nhất là tổng tới nơi do chính Amazon báo, ở một số ít trang tổng này hơi khác giá + phí gửi + phí nhập khẩu.",
    h4: "Từng nhóm một, đầy đủ", s4: "Trung vị của tổng khi hàng tới nơi chia cho giá trong các trang của nhóm. Giá hiện trước, rồi phí gửi, rồi phí nhập khẩu; chuyến tham quan dừng khi bạn chạm vào bất kỳ thứ gì ngoài các nút của nó.",
    h5: "Chọn một nhóm, rồi cộng thêm phí gửi và phí nhập khẩu", s5: "Số trang của nhóm đã chọn. Cộng từng phần, theo thứ tự tùy ý; rê chuột lên trục để đọc tỷ lệ trang có giá thấp hơn mức đó.",
    big5: "{n} trang",
    k_l0: "Giá (sắc nhạt)", k_l1: "+ Phí gửi (đậm hơn)", k_l2: "+ Phí nhập khẩu: tổng tới nơi (đậm nhất)", k_hue: "Mỗi nhóm một màu riêng",
    k_dot: "Chấm: mỗi chấm một trang, cho nhóm có 5 đến 19 trang", k_arr: "Mũi tên trên sàn: trung vị dịch bao xa; số tiền ở cuối hàng bên phải (ô đậm hơn: phí gửi, đậm nhất: phí nhập khẩu)",
    k_enc: "Độ cao dải = số trang có giá đó; các hàng đi từ trung vị rẻ nhất ở phía sau đến đắt nhất ở phía trước.",
    k_silk1: "Mỗi sợi tơ là một trang (tối đa 18 sợi mỗi nhóm), đứng ở mức giá của trang đó (đung đưa chỉ là hiệu ứng)", k_silk2: "Mỗi sợi tơ là một trang (tối đa 18 sợi mỗi nhóm), đi từ giá tới giá + phí gửi (độ cong chỉ là hiệu ứng)", k_silk3: "Mỗi sợi tơ là một trang (tối đa 18 sợi mỗi nhóm), đi từ giá qua giá + phí gửi tới tổng tới nơi (độ cong chỉ là hiệu ứng)",
    fx_on: "Hiện sợi tơ", fx_off: "Ẩn sợi tơ",
    zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn",
    nogl: "Chưa mở được hình 3D ở đây, nên đây là ảnh phẳng của cùng các dải núi.",
    lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.", swz: "Ctrl hoặc Cmd + con lăn để phóng to hình 3D."
  });

  var bar = hero.querySelector(".am-bar"), bigEl = hero.querySelector(".ec-big"), headEl = hero.querySelector(".ec-head"), subEl = hero.querySelector(".ec-sub"),
    ctl = hero.querySelector(".ec-ctl"), stage = hero.querySelector(".ec-stage"), keyEl = hero.querySelector(".ec-key");
  var D, step = 1, S = null, flat = null, THREE = null, renderer = null, raf = 0, last = 0, lost = false, box, glc, lbs, pool = [], hover = -1, down = null, W = 300, H = 300;
  var st3, st2, tcEl, xcEl, pn, tour, explore, stp, cur = null, frames = [], fx = true, seen = true, fxBtn = null;

  function stepOfHash() { var v = +E.hget("hs"); return v >= 1 && v <= 5 ? v : 1; }
  function texts() {
    if (!D) return;
    var h = D.M.hero, v = { n: E.int(h.pages_with_fees), v: E.usd(h.price_median), p: E.usd(h.price_median), w: E.usd(h.ps_median), t: E.usd(h.landed_median),
      x: E.times(h.landed_ratio_median), z: E.pct(h.import_zero_share) };
    if (step === 2) v.v = E.usd(h.shipping_median);
    var big = step === 1 ? E.usd(h.price_median) : step === 2 ? E.usd(h.shipping_median) : step === 3 ? E.times(h.landed_ratio_median) :
      step === 4 ? (cur ? E.times(cur.ratio_p50) : "") : E.t("big5", { n: E.int(cur ? cur.n : h.pages_with_fees) });
    bigEl.textContent = big;
    headEl.textContent = step === 4 && cur ? A.gname(cur) : step === 5 && cur ? (cur.k === -1 ? E.t("pn_all") : A.gname(cur)) + ": " + E.t("h5") : E.t("h" + step);
    subEl.textContent = E.t("s" + step, v);
    bigEl.setAttribute("aria-live", step <= 3 || step === 5 ? "polite" : "off");
  }
  function buildKey() {
    keyEl.textContent = "";
    var T = E.theme(), g = A.PAL[T].g, items = [["k_l0", g[0]], ["k_l1", g[1]], ["k_l2", g[2]]];
    items.forEach(function (k) {
      var i = A.el("span", "ec-ki"), sw = A.el("span", "ec-sw am-sw"); sw.style.background = k[1];
      i.appendChild(sw); i.appendChild(A.el("span", null, E.t(k[0]))); keyEl.appendChild(i);
    });
    var h = A.el("span", "ec-ki"), sw = A.el("span", "ec-sw am-sw am-sw-hue");
    [0, 1, 2, 3, 4, 5, 6, 7].forEach(function (c) { var q = A.el("i"); q.style.background = A.shade(c, 1, T); sw.appendChild(q); });
    h.appendChild(sw); h.appendChild(A.el("span", null, E.t("k_hue"))); keyEl.appendChild(h);
    if (step <= 3 && S && fx) {
      var t = A.el("span", "ec-ki"), ts = A.el("span", "ec-sw am-sw am-sw-silk"); ts.style.borderColor = A.PAL[T].ink;
      t.appendChild(ts); t.appendChild(A.el("span", null, E.t("k_silk" + step))); keyEl.appendChild(t);
    }
    if (step <= 3) {
      var d = A.el("span", "ec-ki"), dd = A.el("span", "ec-sw am-sw am-sw-dot"); dd.style.background = A.PAL[T].g[1];
      d.appendChild(dd); d.appendChild(A.el("span", null, E.t("k_dot"))); keyEl.appendChild(d);
      var a = A.el("span", "ec-ki"), as = A.el("span", "ec-sw am-sw am-sw-arr"); as.style.borderColor = A.PAL[T].ink;
      a.appendChild(as); a.appendChild(A.el("span", null, E.t("k_arr"))); keyEl.appendChild(a);
      keyEl.appendChild(A.el("span", "ec-ki am-enc", E.t("k_enc")));
    }
  }

  // ---------------------------------------------------------------- 3D scene control
  function dirty() { if (S && !raf && !lost && step <= 3) raf = requestAnimationFrame(frame); }
  function frame(ts) {
    raf = 0;
    if (!S || lost || step > 3) return;
    var t0 = performance.now(), dt = last ? Math.min(0.1, (ts - last) / 1000) : 0.016; last = ts;
    var need = S.tick(dt, ts / 1000);
    if (need) { renderer.render(S.scene, S.camera); drawLabels(); frames.push(performance.now() - t0); if (frames.length > 600) frames.shift(); }
    var live = S.alive && seen && !document.hidden;
    if (!need && live) renderer.render(S.scene, S.camera);
    if (need || live || S.state.cur.some(function (c, i) { return c !== S.state.tgt[i]; })) raf = requestAnimationFrame(frame); else last = 0;
  }
  function drawLabels() {
    if (!lbs) return;
    var L = S ? S.labels() : [], i, e;
    for (i = 0; i < L.length; i++) {
      e = pool[i];
      if (!e) { e = A.el("span"); lbs.appendChild(e); pool[i] = e; }
      var key = L[i].text + (L[i].sw ? L[i].sw.join("") : "");
      if (e._k !== key) {              // plates with swatches: rebuilt only when the text or the colours change
        e._k = key; e.textContent = "";
        if (L[i].parts) L[i].parts.forEach(function (t, q) { var s = A.el("i", "am-lsw"); s.style.background = L[i].sw[q]; if (q) e.appendChild(document.createTextNode(" ")); e.appendChild(s); e.appendChild(document.createTextNode(t)); });
        else e.textContent = L[i].text;
      }
      e.className = L[i].cls; e.style.left = L[i].x + "px"; e.style.top = L[i].y + "px"; e.style.color = L[i].col; e.setAttribute("data-a", L[i].a); e.hidden = false;
    }
    for (; i < pool.length; i++) pool[i].hidden = true;
  }
  function sizeStage() {
    var r = stage.getBoundingClientRect(); W = Math.max(200, Math.floor(r.width)); H = Math.max(200, Math.floor(r.height));
    if (S && renderer && step <= 3) {
      var d = Math.min(2.5, window.devicePixelRatio || 1);
      renderer.setPixelRatio(d); renderer.setSize(W, H, false); S.state.dpr = d; S.resize(W, H); drawLabels(); dirty();
    } else if (flat && step <= 3) { flat.resize(W, H); }
  }
  function rel(e) { var r = box.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  function cardFor(it, ev) { E.card(ev.clientX, ev.clientY, it.title, it.rows, it.col); }
  function onMove(e) {
    if (!S || down || step > 3) return;
    var p = rel(e), it = S.pick(p.x, p.y);
    if (it) { cardFor(it, e); box.style.cursor = "pointer"; if (it.row !== hover) { hover = it.row; S.setHover(hover); dirty(); } }
    else { E.hideCard(); box.style.cursor = ""; if (hover >= 0) { hover = -1; S.setHover(-1); dirty(); } }
  }
  function pointerSetup() {
    box.addEventListener("pointerdown", function (e) {
      if (!S) return;
      down = { x: e.clientX, y: e.clientY, yaw: S.view.yaw, pitch: S.view.pitch, moved: false };
      try { box.setPointerCapture(e.pointerId); } catch (x) { /* ok */ }
    });
    box.addEventListener("pointermove", function (e) {
      if (!down) return onMove(e);
      var dx = e.clientX - down.x, dy = e.clientY - down.y;
      if (!down.moved && Math.abs(dx) + Math.abs(dy) < 5) return;
      if (!down.moved) { down.moved = true; E.hideCard(); }
      S.view.yaw = Math.max(-1.3, Math.min(1.3, down.yaw - dx * 0.006)); S.view.pitch = Math.max(0.12, Math.min(1.35, down.pitch + dy * 0.005)); S.state.dirty = true; dirty();
    });
    box.addEventListener("pointerup", function (e) {
      var d = down; down = null;
      if (d && !d.moved && e.pointerType !== "mouse") { var p = rel(e), it = S.pick(p.x, p.y); if (it) cardFor(it, e); else E.hideCard(); }
    });
    box.addEventListener("pointercancel", function () { down = null; });
    box.addEventListener("pointerleave", function () { if (!down) { E.hideCard(); if (S && hover >= 0) { hover = -1; S.setHover(-1); dirty(); } } });
    box.addEventListener("dblclick", reset);
    box.addEventListener("wheel", function (e) { if (e.ctrlKey || e.metaKey) { e.preventDefault(); zoom(e.deltaY < 0 ? 1.12 : 1 / 1.12); } }, { passive: false });   // plain wheel scrolls the page
  }
  function reset() { if (S) { S.home(); drawLabels(); dirty(); } }
  function zoom(f) { if (S) { S.view.zoom = Math.max(0.6, Math.min(4, S.view.zoom * f)); S.state.dirty = true; drawLabels(); dirty(); } }
  function flatPointer() {
    function mv(e) { var r = flat.el.getBoundingClientRect(), it = flat.pick(e.clientX - r.left, e.clientY - r.top); if (it) { cardFor(it, e); flat.setHover(it.row); } else { E.hideCard(); flat.setHover(-1); } }
    flat.el.addEventListener("pointermove", mv); flat.el.addEventListener("pointerdown", mv); flat.el.addEventListener("pointerleave", function () { E.hideCard(); flat.setHover(-1); });
  }
  function startFlat() {
    st3.textContent = ""; box = A.el("div", "ec-stagebox ec-flat0"); st3.appendChild(box);
    if (flat) flat.dispose();
    flat = E.amFlat(box, D.L, { theme: E.theme() }); sizeStage(); flatPointer(); flat.setStep(Math.min(step, 3));
  }
  function startGL() {
    return E.three().then(function (T) {
      THREE = T; st3.textContent = ""; flat = null;
      box = A.el("div", "ec-stagebox"); glc = A.el("canvas", "ec-gl"); lbs = A.el("div", "am-lbs"); pool = [];
      box.appendChild(glc); box.appendChild(lbs); st3.appendChild(box);
      renderer = new THREE.WebGLRenderer({ canvas: glc, antialias: true, alpha: false });
      renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
      S = E.scenes.amazon(THREE, D.L, { theme: E.theme() }); renderer.setClearColor(S.bg(), 1);
      var z = A.el("div", "ec-zoom"), bt = [["+", "zin", function () { zoom(1.25); }], ["−", "zout", function () { zoom(0.8); }], ["↺", "reset", reset]];
      bt.forEach(function (b) { var x = A.el("button", "se-btn", b[0]); x.type = "button"; x.setAttribute("aria-label", E.t(b[1])); x.title = E.t(b[1]); x.addEventListener("click", b[2]); z.appendChild(x); });
      st3.appendChild(z);
      if (!E.reduced()) {
        fxBtn = A.el("button", "se-btn am-fx"); fxBtn.type = "button"; fxText();
        fxBtn.addEventListener("click", function () { fx = !fx; S.setSilk(fx); fxText(); buildKey(); dirty(); }); st3.appendChild(fxBtn);
      }
      A.get("cols.json").then(function (c) { if (S) { S.setPages(c); S.setSilk(fx); buildKey(); dirty(); } }).catch(E.warn);
      if (window.IntersectionObserver) new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; if (seen) dirty(); }).observe(box);   // only pauses the threads off screen
      document.addEventListener("visibilitychange", function () { if (!document.hidden) dirty(); });
      pointerSetup();
      glc.addEventListener("webglcontextlost", function (e) { e.preventDefault(); lost = true; showLost(true); });
      glc.addEventListener("webglcontextrestored", function () { lost = false; showLost(false); dirty(); });
      sizeStage(); S.setStep(Math.min(step, 3)); drawLabels(); dirty();
      if (window.ResizeObserver) new ResizeObserver(function () { sizeStage(); }).observe(stage);
    });
  }
  function fxText() { if (fxBtn) { fxBtn.textContent = E.t(fx ? "fx_off" : "fx_on"); } }
  function showLost(on) {
    var p = stage.querySelector(".ec-lost");
    if (!on) { if (p) p.remove(); return; }
    if (!p) { p = A.el("p", "ec-lost", E.t("lost")); stage.appendChild(p); }
  }

  // ---------------------------------------------------------------- steps
  function go(k, write) {
    step = k; if (write !== false) E.hset({ hs: k === 1 ? null : k });
    var is3 = k <= 3;
    hero.classList.toggle("am-2d", !is3); st3.hidden = !is3; st2.hidden = is3; ctl.hidden = is3; tcEl.hidden = k !== 4; xcEl.hidden = k !== 5;
    E.hideCard();
    if (tour && k !== 4) tour.leave();
    if (is3) {
      cur = null;
      if (S) { S.setStep(k); S.state.dirty = true; sizeStage(); drawLabels(); last = 0; dirty(); }
      if (flat) flat.setStep(k);
    } else {
      if (k === 4) tour.enter(); else explore.enter();
    }
    if (stp) stp.set(k);
    buildKey(); texts();
  }
  function onGroup(g) { cur = g; texts(); }
  function theme() { return E.theme(); }
  function retheme() {
    var T = E.theme();
    if (S) { S.setTheme(T); renderer.setClearColor(S.bg(), 1); S.state.dirty = true; drawLabels(); dirty(); }
    if (flat) flat.setTheme(T);
    if (pn) { if (step === 4) tour.redraw(); else if (step === 5) explore.redraw(); else pn.draw(); }
    buildKey();
  }

  function init() {
    A.hero().then(function (d) {
      D = d; E.facts(D.M);
      st3 = A.el("div", "am-3d"); st2 = A.el("div", "am-2dp"); stage.textContent = ""; stage.appendChild(st3); stage.appendChild(st2); st2.hidden = true;
      pn = A.panel(st2, { D: D, th: theme, side: true });
      tcEl = A.el("div", "am-ctl4"); xcEl = A.el("div", "am-ctl5"); ctl.textContent = ""; ctl.appendChild(tcEl); ctl.appendChild(xcEl);
      tour = A.tour({ D: D, ctl: tcEl, th: theme, panel: pn, onGroup: onGroup });
      explore = A.explore({ D: D, ctl: xcEl, th: theme, panel: pn, onGroup: onGroup });
      step = stepOfHash();
      stp = E.stepper({ host: bar, scope: hero, cur: step, steps: [1, 2, 3, 4, 5].map(function (k) { return { k: k, label: function () { return E.t("st" + k); } }; }), onGo: function (k) { go(k, true); } });
      E.themeSwitch(stp.el);
      E.onTheme(retheme);
      E.onLang(function () { texts(); buildKey(); fxText(); drawLabels(); if (flat) flat.draw(); if (step === 4) tour.redraw(); else if (step === 5) explore.redraw(); });
      E.onWidth(function () { sizeStage(); if (step === 4) tour.redraw(); else if (step === 5) explore.redraw(); });
      E.onHash(function () { var k = stepOfHash(); if (k !== step) { stp.set(k); go(k, false); } });
      if (E.hget("gl") !== "flat" && E.glOK()) startGL().then(function () { go(step, false); }).catch(function (e) { E.warn(e); fallback(); });
      else fallback();
    }).catch(function (e) { E.warn(e); subEl.textContent = E.t("fail"); });
  }
  function fallback() {
    S = null; renderer = null;
    var note = E.glNote(hero.querySelector(".ec-pin"), function () { if (flat) { flat.dispose(); flat = null; } startGL().then(function () { go(step, false); }).catch(E.warn); });
    note.style.margin = "0.4rem 0";
    startFlat(); go(step, false);
  }
  if (!window.__amHeroTest) E.whenSeen(hero, init);
  E.amHero = { go: function (k) { stp.set(k); go(k, true); }, get S() { return S; }, get step() { return step; }, get tour() { return tour; }, get explore() { return explore; },
    get panel() { return pn; }, frames: frames, get D() { return D; },
    bench: function (n) {               // QA: median ms of n full frames (scene tick, render, overlay labels), 3D steps only
      return new Promise(function (res) {
        if (!S) return res(null);
        var ts = [], k = 0;
        (function f() {
          var t0 = performance.now(); S.view.yaw += 0.002; S.state.dirty = true; S.tick(0.016, t0 / 1000); renderer.render(S.scene, S.camera); drawLabels();
          renderer.getContext().finish(); ts.push(performance.now() - t0);
          if (++k < (n || 60)) requestAnimationFrame(f); else { ts.sort(function (a, b) { return a - b; }); res(Math.round(ts[ts.length >> 1] * 10) / 10); }
        })();
      });
    } };
})();
