/* E-commerce atlas, Amazon chapter: the hero "The road to Vietnam" (section.ec-hero).
   Five steps on a dark stage: 1 price segments rise, 2 shipping stacks on, 3 the import fee stacks on, 4 categories (the camera
   passes along the rows, each row labelled with Amazon's import-fee estimate as a share of price + shipping), 5 explore (category
   filter, Show: Price | + shipping | + import fee, hover card). The scene is ecom_amazon_scene.js; every number comes from
   meta.json and cols.json. Drag to turn, + / - / reset, double-click resets, nothing turns by itself. Hash hs=1..5.
   WebGL 2 refused: EC.glNote plus the flat picture (ecom_amazon_flat.js). Reduced motion: cuts instead of moves. */
(function () {
  "use strict";
  var E = window.EC, A = E.am, hero = document.querySelector(".ec-hero");
  if (!E || !A || !hero) return;
  E.add({
    st1: "Price", st2: "+ Shipping", st3: "+ Import fee", st4: "Categories", st5: "Explore", steps: "Steps of the figure",
    h1: "What these items cost in the US",
    s1: "Each column is one Amazon product page that showed a cost to Vietnam, {n} in all. Rows are Amazon categories; inside a row the columns run from the cheapest to the dearest. Height is a log scale of US$, so each step up multiplies. Only the price is stacked so far: the median is {v}.",
    h2: "Shipping to Vietnam stacks on top",
    s2: "The median shipping quoted for these pages is {v}{cmp}. Each column now carries price and shipping, still on a log scale, with each part sized by its share of the column.",
    cmp_more: ", more than the median price itself", cmp_less: ", less than the median price",
    h3: "times the US price: what they cost at the door in Vietnam",
    s3: "Landed total = price + shipping + Amazon's import fee estimate. The median import fee is {v}, and {z} of the pages show none. The dashed ring marks each page's landed total; half the pages sit between {a} and {b} times their price.",
    h4: "Amazon's import fee, as a share of price plus shipping, row by row",
    s4: "The camera passes along the rows. The label gives the row's median import fee divided by price plus shipping. This is Amazon's deposit estimate collected at checkout, not a tariff schedule.",
    h5: "Pick a category, choose what to stack",
    s5: "Point at a column (or tap it) to read its price, shipping, import fee and landed total. Greyed columns are other categories.",
    big5: "{n} pages",
    k_price: "Price", k_ship: "Shipping to Vietnam", k_imp: "Import fee (Amazon's estimate)", k_ring: "Dashed ring: landed total",
    k_enc: "Column height is log10 of US$; the segments share it in proportion to their part of the total. Rows are Amazon categories, cheapest to dearest.",
    show: "Show:", m1: "Price", m2: "+ shipping", m3: "+ import fee", cat: "Category:", all: "All", zin: "Zoom in", zout: "Zoom out", reset: "Reset view",
    row_few: "few pages", row_imp: "import {v}", row_n: "{n} pages", other: "Other categories",
    nogl: "The 3D view is not available here, so this is a flat picture of the same columns.",
    lost: "The graphics card paused this view. It comes back by itself, or reload the page.",
    cd_zero: "Import fee is zero", cd_pos: "Import fee is charged", cd_dep: "As Amazon showed it, converted to US$"
  }, {
    st1: "Giá", st2: "+ Phí gửi", st3: "+ Phí nhập khẩu", st4: "Nhóm hàng", st5: "Khám phá", steps: "Các bước của hình",
    h1: "Những món hàng này giá bao nhiêu ở Mỹ",
    s1: "Mỗi cột là một trang sản phẩm Amazon có hiện chi phí gửi về Việt Nam, tổng cộng {n} trang. Mỗi hàng là một nhóm hàng của Amazon; trong hàng, các cột xếp từ rẻ đến đắt. Chiều cao theo thang log của US$, nên mỗi bậc lên là một lần nhân. Hiện mới chồng phần giá: trung vị là {v}.",
    h2: "Phí gửi về Việt Nam chồng lên trên",
    s2: "Phí gửi trung vị ghi trên các trang này là {v}{cmp}. Mỗi cột giờ có giá và phí gửi, vẫn theo thang log, mỗi phần có độ cao theo tỷ trọng của nó trong cột.",
    cmp_more: ", cao hơn cả giá trung vị của món hàng", cmp_less: ", thấp hơn giá trung vị của món hàng",
    h3: "lần giá ở Mỹ: giá khi hàng tới tận cửa ở Việt Nam",
    s3: "Tổng khi hàng tới nơi = giá + phí gửi + phí nhập khẩu do Amazon ước tính. Phí nhập khẩu trung vị là {v}, và {z} số trang không có khoản này. Vòng đứt nét đánh dấu tổng của từng trang; một nửa số trang nằm giữa {a} và {b} lần giá.",
    h4: "Phí nhập khẩu của Amazon, tính theo giá cộng phí gửi, từng hàng một",
    s4: "Máy quay đi dọc các hàng. Nhãn cho biết phí nhập khẩu trung vị của hàng chia cho giá cộng phí gửi. Đây là khoản tiền Amazon ước tính và thu khi thanh toán, không phải biểu thuế.",
    h5: "Chọn một nhóm hàng, chọn phần cần chồng",
    s5: "Rê chuột vào một cột (hoặc chạm vào) để đọc giá, phí gửi, phí nhập khẩu và tổng khi hàng tới nơi. Các cột xám là nhóm khác.",
    big5: "{n} trang",
    k_price: "Giá", k_ship: "Phí gửi về Việt Nam", k_imp: "Phí nhập khẩu (Amazon ước tính)", k_ring: "Vòng đứt nét: tổng khi hàng tới nơi",
    k_enc: "Chiều cao cột là log10 của US$; các phần chia chiều cao theo tỷ trọng của chúng trong tổng. Mỗi hàng là một nhóm hàng của Amazon, từ rẻ đến đắt.",
    show: "Hiện:", m1: "Giá", m2: "+ phí gửi", m3: "+ phí nhập khẩu", cat: "Nhóm hàng:", all: "Tất cả", zin: "Phóng to", zout: "Thu nhỏ", reset: "Đặt lại góc nhìn",
    row_few: "ít trang", row_imp: "nhập khẩu {v}", row_n: "{n} trang", other: "Các nhóm khác",
    nogl: "Chưa mở được hình ba chiều ở đây, nên đây là ảnh phẳng của cùng các cột.",
    lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.",
    cd_zero: "Phí nhập khẩu bằng không", cd_pos: "Phí nhập khẩu có thu", cd_dep: "Theo cách Amazon hiển thị, đã đổi sang US$"
  });

  var stage = hero.querySelector(".ec-stage"), bigEl = hero.querySelector(".ec-big"), headEl = hero.querySelector(".ec-head"),
    subEl = hero.querySelector(".ec-sub"), ctl = hero.querySelector(".ec-ctl"), navEl = hero.querySelector(".ec-stepnav"), keyEl = hero.querySelector(".ec-key");
  var M, D, S = null, flat = null, THREE = null, step = 1, mode = 0, userMode = false, filt = -1, box, glc, ov, octx, renderer = null, raf = 0, last = 0, dirtyFlag = true, down = null, lost = false, hover = -1, hoverEv = null, W = 300, H = 300;
  var nav = [];

  function stepOfHash() { var v = +E.hget("hs"); return v >= 1 && v <= 5 ? v : 1; }
  function bigText() {
    var h = M.hero;
    return step === 1 ? E.usd(h.price_median) : step === 2 ? E.usd(h.shipping_median) : step === 3 ? E.times(h.landed_ratio_median) :
      step === 4 ? E.pct(h.import_share_median) : E.t("big5", { n: E.int(h.pages_with_fees) });
  }
  function texts() {
    var h = M.hero, v = step === 1 ? E.usd(h.price_median) : step === 2 ? E.usd(h.shipping_median) : E.usd(h.import_median);
    bigEl.textContent = bigText();
    headEl.textContent = E.t("h" + step);
    subEl.textContent = E.t("s" + step, { n: E.int(h.pages_with_fees), v: v, z: E.pct(h.import_zero_share), a: E.times(h.landed_ratio_p25), b: E.times(h.landed_ratio_p75),
      cmp: h.shipping_median > h.price_median ? E.t("cmp_more") : E.t("cmp_less") });
    nav.forEach(function (b, i) { b.setAttribute("aria-selected", i + 1 === step ? "true" : "false"); b.tabIndex = i + 1 === step ? 0 : -1; b.lastChild.textContent = E.t("st" + (i + 1)); });
    navEl.setAttribute("aria-label", E.t("steps"));
    ctl.hidden = step !== 5;
    if (step === 5) buildCtl();
  }
  function buildNav() {
    navEl.textContent = ""; navEl.setAttribute("role", "tablist"); nav = [];
    for (var i = 1; i <= 5; i++) (function (k) {
      var b = A.el("button", "ec-chip"); b.type = "button"; b.setAttribute("role", "tab");
      b.appendChild(A.el("b", null, String(k))); b.appendChild(A.el("span")); b.addEventListener("click", function () { go(k, true); });
      b.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        var j = e.key === "ArrowRight" ? Math.min(5, k + 1) : Math.max(1, k - 1); go(j, true); nav[j - 1].focus();
      });
      navEl.appendChild(b); nav.push(b);
    })(i);
  }
  function buildCtl() {
    ctl.textContent = "";
    var row = A.el("div", "ec-crow"), seg = A.el("div", "ec-seg"), sl = A.el("span", "ec-seg-l", E.t("show")), sg = A.el("span", "se-seg");
    seg.appendChild(sl); sg.setAttribute("role", "group");
    ["m1", "m2", "m3"].forEach(function (k, i) {
      var b = A.el("button", null, E.t(k)); b.type = "button"; b.setAttribute("aria-pressed", i === mode ? "true" : "false");
      b.addEventListener("click", function () { mode = i; userMode = true; setMode(); buildCtl(); }); sg.appendChild(b);
    });
    seg.appendChild(sg); row.appendChild(seg);
    var cc = A.el("div", "ec-cchips"), cl = A.el("span", "ec-seg-l", E.t("cat"));
    cc.appendChild(cl);
    var items = [{ k: -1, t: E.t("all") }].concat(D.cats.map(function (c) { return { k: c.k, t: A.cl(c, E.phone()) }; }));
    items.forEach(function (it) {
      var b = A.el("button", "ec-cchip", it.t); b.type = "button"; b.setAttribute("aria-pressed", it.k === filt ? "true" : "false");
      b.addEventListener("click", function () { filt = it.k === filt ? -1 : it.k; setFilter(); buildCtl(); }); cc.appendChild(b);
    });
    row.appendChild(cc); ctl.appendChild(row);
  }
  function buildKey() {
    keyEl.textContent = "";
    var col = A.colDark;
    [["k_price", col.price], ["k_ship", col.ship], ["k_imp", col.imp]].forEach(function (k) {
      var i = A.el("span", "ec-ki"), sw = A.el("span", "ec-sw"); sw.style.cssText = "width:12px;height:12px;border-radius:2px;background:" + k[1];
      i.appendChild(sw); i.appendChild(A.el("span", null, E.t(k[0]))); keyEl.appendChild(i);
    });
    var r = A.el("span", "ec-ki"), sw2 = A.el("span", "ec-sw"); sw2.style.cssText = "width:16px;height:12px;border:1.5px dashed #f4f1e8;border-radius:50%";
    r.appendChild(sw2); r.appendChild(A.el("span", null, E.t("k_ring"))); keyEl.appendChild(r);
    keyEl.appendChild(A.el("span", "ec-ki am-enc", E.t("k_enc")));
  }

  // ---------------------------------------------------------------- scene control
  function impLabel(c) { return c.status === "few" ? E.t("row_few") : E.pct(c.import_share_p50); }
  function setMode() { if (S) S.setMode(mode); if (flat) flat.setMode(mode); dirty(); }
  function setFilter() { if (S) S.setFilter(filt); if (flat) flat.setFilter(filt); dirty(); }
  function go(k, write) {
    step = k; if (write) E.hset({ hs: k === 1 ? null : k });
    var m = k <= 3 ? k - 1 : k === 4 ? 2 : mode;
    if (k === 5) { if (!userMode) mode = 2; } else { filt = -1; mode = m; }
    texts();
    if (S) { S.setFilter(filt); S.setStep(k); if (k === 5) S.setMode(mode); }
    if (flat) { flat.setFilter(filt); flat.setMode(k === 5 ? mode : m); flat.setRing(k >= 3); }
    E.hideCard(); dirty();
  }
  function dirty() { dirtyFlag = true; if (!raf && !lost) raf = requestAnimationFrame(frame); }
  function frame(ts) {
    raf = 0;
    if (!S || lost) return;
    var dt = last ? Math.min(0.1, (ts - last) / 1000) : 0.016; last = ts;
    var need = S.tick(dt, ts / 1000);
    if (need || dirtyFlag) { renderer.render(S.scene, S.camera); drawLabels(); dirtyFlag = false; }
    if (need) raf = requestAnimationFrame(frame); else last = 0;
  }
  function drawLabels() {
    var w = W, h = H, rows = S.layout.rows, cs = D.cats, items = [], r, a, p;
    octx.setTransform(Math.min(2, window.devicePixelRatio || 1), 0, 0, Math.min(2, window.devicePixelRatio || 1), 0, 0);
    octx.clearRect(0, 0, w, h);
    var ph = E.phone(), fs = ph ? 11 : 12.5;
    octx.textBaseline = "middle"; octx.textAlign = "left";
    for (r = 0; r < rows.length; r++) {
      a = S.project(rows[r].x0, 0, rows[r].zc);
      items.push({ r: r, x: a.x, y: a.y, hi: S.state.hi === r, vis: a.vis });
    }
    items.sort(function (u, v) { return u.y - v.y; });
    var lastY = -99, gap = ph ? 15 : 17, drawn = [];
    items.forEach(function (it) { if (it.hi) { drawn.push(it); } });
    items.forEach(function (it) {
      if (it.hi || !it.vis) return;
      var ok = true; drawn.forEach(function (d2) { if (Math.abs(d2.y - it.y) < gap) ok = false; });
      if (ok) drawn.push(it);
    });
    drawn.forEach(function (it) {
      var c = cs[it.r], lab = A.cl(c, ph), t2 = step === 4 ? impLabel(c) : null;
      var weight = it.hi ? "600 " : "400 ";
      octx.font = weight + fs + "px 'Be Vietnam Pro', sans-serif";
      var w1 = octx.measureText(lab).width, w2 = 0;
      if (t2) { octx.font = weight + fs + "px 'Be Vietnam Pro', sans-serif"; w2 = octx.measureText(t2).width; }
      var tw = w1 + (t2 ? w2 + 8 : 0), x = Math.max(4, it.x - tw - 10), y = it.y;
      if (it.x - tw - 10 < 4) x = 4;
      if (x + tw > w - 4) x = Math.max(4, w - 4 - tw);
      octx.lineWidth = 3; octx.strokeStyle = "rgba(11,22,32,0.92)"; octx.lineJoin = "round";
      octx.font = weight + fs + "px 'Be Vietnam Pro', sans-serif";
      octx.strokeText(lab, x, y); octx.fillStyle = it.hi ? "#ffffff" : step === 4 ? "#dfe7ec" : "#a9b8c4"; octx.fillText(lab, x, y);
      if (t2) {
        octx.strokeText(t2, x + w1 + 8, y);
        octx.fillStyle = c.status === "few" ? "#8fa0ad" : it.hi ? "#e3c48c" : "#cdb27c"; octx.fillText(t2, x + w1 + 8, y);
      }
    });
  }

  // ---------------------------------------------------------------- stage, pointer
  function sizeStage() {
    var r = stage.getBoundingClientRect(); W = Math.max(200, Math.floor(r.width)); H = Math.max(200, Math.floor(r.height));
    if (S && renderer) {
      var d = Math.min(2, window.devicePixelRatio || 1);
      renderer.setPixelRatio(d); renderer.setSize(W, H, false); ov.width = Math.round(W * d); ov.height = Math.round(H * d);
      ov.style.width = W + "px"; ov.style.height = H + "px"; S.resize(W, H); dirty();
    } else if (flat) { flat.resize(W, H); }
  }
  function rel(e) { var r = box.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
  function cardFor(it, ev) {
    var C = D.cats[it.c], ratio = it.t / it.p;
    E.card(ev.clientX, ev.clientY, A.cl(C, false) + (C.en === "Other categories" ? "" : ""), [
      [E.t("c_price"), E.usd(it.p)], [E.t("c_ship"), E.usd(it.s)], [E.t("c_imp"), E.usd(it.im)], [E.t("c_landed"), E.usd(it.t)],
      [E.t("c_ratio"), E.times(ratio)], it.im === 0 ? E.t("cd_zero") : E.t("cd_pos")
    ], E.amazonColours.dark ? A.colDark.price : null);
  }
  function onMove(e) {
    if (!S || down) return;
    var p = rel(e), it = S.pick(p.x, p.y);
    if (it) { cardFor(it, e); box.style.cursor = "pointer"; if (it.i !== hover) { hover = it.i; S.setHover(it.i); dirty(); } }
    else { E.hideCard(); box.style.cursor = ""; if (hover >= 0) { hover = -1; S.setHover(-1); dirty(); } }
  }
  function pointerSetup() {
    box.addEventListener("pointerdown", function (e) {
      if (!S) return;
      down = { x: e.clientX, y: e.clientY, yaw: S.view.yaw, pitch: S.view.pitch, moved: false, id: e.pointerId };
      try { box.setPointerCapture(e.pointerId); } catch (x) { /* ok */ }
    });
    box.addEventListener("pointermove", function (e) {
      if (!down) return onMove(e);
      var dx = e.clientX - down.x, dy = e.clientY - down.y;
      if (!down.moved && Math.abs(dx) + Math.abs(dy) < 5) return;
      if (!down.moved) { down.moved = true; S.stopPass(); S.state.hi = -1; E.hideCard(); }
      S.view.yaw = down.yaw - dx * 0.006; S.view.pitch = Math.max(0.12, Math.min(1.35, down.pitch + dy * 0.005)); S.state.dirty = true; dirty();
    });
    box.addEventListener("pointerup", function (e) {
      var d = down; down = null;
      if (d && !d.moved && e.pointerType !== "mouse") { var p = rel(e), it = S.pick(p.x, p.y); if (it) cardFor(it, e); else E.hideCard(); }
    });
    box.addEventListener("pointercancel", function () { down = null; });
    box.addEventListener("pointerleave", function () { if (!down) { E.hideCard(); if (S && hover >= 0) { hover = -1; S.setHover(-1); dirty(); } } });
    box.addEventListener("dblclick", function () { reset(); });
  }
  function reset() { if (S) { S.home(); dirty(); } }
  function zoom(f) { if (S) { S.stopPass(); S.view.zoom = Math.max(0.6, Math.min(4, S.view.zoom * f)); S.state.dirty = true; dirty(); } }

  function flatPointer() {
    function mv(e) { var r = flat.el.getBoundingClientRect(), it = flat.pick(e.clientX - r.left, e.clientY - r.top); if (it) { cardFor(it, e); flat.setHover(it.i); } else { E.hideCard(); flat.setHover(-1); } }
    flat.el.addEventListener("pointermove", mv); flat.el.addEventListener("pointerdown", mv); flat.el.addEventListener("pointerleave", function () { E.hideCard(); flat.setHover(-1); });
  }

  function startFlat() {
    stage.textContent = "";
    box = A.el("div", "ec-stagebox ec-flat0"); stage.appendChild(box);
    if (flat) flat.dispose();
    flat = E.amFlat(box, D, true); sizeStage(); flatPointer();
    var m = step <= 3 ? step - 1 : step === 4 ? 2 : mode;
    flat.setMode(m); flat.setRing(step >= 3); flat.setFilter(filt);
  }
  function startGL() {
    return E.three().then(function (T) {
      THREE = T; stage.textContent = "";
      box = A.el("div", "ec-stagebox"); glc = A.el("canvas", "ec-gl"); ov = A.el("canvas", "ec-ov");
      box.appendChild(glc); box.appendChild(ov); stage.appendChild(box);
      renderer = new THREE.WebGLRenderer({ canvas: glc, antialias: true, alpha: false });
      renderer.setClearColor(0x0b1620, 1);
      S = E.scenes.amazon(THREE, D, { dark: true }); octx = ov.getContext("2d");
      var z = A.el("div", "ec-zoom"), bt = [["+", "zin", function () { zoom(1.25); }], ["−", "zout", function () { zoom(0.8); }], ["↺", "reset", reset]];
      bt.forEach(function (b) { var x = A.el("button", "se-btn", b[0]); x.type = "button"; x.setAttribute("aria-label", E.t(b[1])); x.title = E.t(b[1]); x.addEventListener("click", b[2]); z.appendChild(x); });
      stage.appendChild(z);
      pointerSetup();
      glc.addEventListener("webglcontextlost", function (e) { e.preventDefault(); lost = true; showLost(true); });
      glc.addEventListener("webglcontextrestored", function () { lost = false; showLost(false); dirty(); });
      sizeStage(); go(step, false);
      if (window.ResizeObserver) new ResizeObserver(function () { sizeStage(); }).observe(stage);
    });
  }
  function showLost(on) {
    var p = stage.querySelector(".ec-lost");
    if (!on) { if (p) p.remove(); return; }
    if (!p) { p = A.el("p", "ec-lost", E.t("lost")); stage.appendChild(p); }
  }

  function init() {
    A.all().then(function (r) {
      M = r[0]; D = r[1]; E.facts(M);
      buildNav(); buildKey(); step = stepOfHash(); texts();
      E.onLang(function () { texts(); buildKey(); if (S) { drawLabels(); } if (flat) flat.draw(); });
      E.onWidth(function () { sizeStage(); if (step === 5) buildCtl(); });
      E.onHash(function () { var k = stepOfHash(); if (k !== step) go(k, false); });
      if (E.hget("gl") !== "flat" && E.glOK()) {
        startGL().catch(function (e) { E.warn(e); fallback(); });
      } else fallback();
    }).catch(function (e) { E.warn(e); subEl.textContent = E.t("fail"); });
  }
  function fallback() {
    S = null; renderer = null;
    var note = E.glNote(hero.querySelector(".ec-pin"), function () { if (flat) { flat.dispose(); flat = null; } startGL().catch(E.warn); });
    note.style.margin = "0.4rem 0";
    startFlat(); go(step, false);
  }
  if (!window.__amHeroTest) E.whenSeen(hero, init);
  E.amHero = { go: go, get S() { return S; }, get step() { return step; } };
})();
