/* E-commerce atlas v2.1, overview hero part 2 of 4: the five windows as HTML (EC.ovWins). Each window is a frame with the
   platform name, its key number in large type, what the number is, a one-line caption and an always-visible button
   "Open the <platform> chapter ->"; clicking anywhere on the frame opens the chapter (hash kw= kept); hover shows the
   chapter's three headline numbers. The live scene of the chapter is drawn by ecom_ov_hero.js into the box `.ov-vp` of
   each window (one WebGL context, one scissor viewport per window, full device pixel ratio). Text that belongs to a scene
   (scene.labels()) is placed here as HTML. Layout modes (CSS in ecom_overview.css): row (step 1, 7, 8, wide), focus (steps
   2-6: one window about 60% wide, the other four as thumbnails), snap (step 1 narrow: windows side by side in a strip that
   scrolls sideways), grid (steps 7, 8 narrow). No scroll listeners: the strip scrolls natively and changes no step.
   Headline numbers come from data/ecommerce/overview/meta.json chapters.<chapter> (the chapters' own headline objects),
   read defensively: a missing number is left out. */
(function () {
  "use strict";
  var E = window.EC, doc = document;
  var MINI = E.ovMINI = { shopify: "shopify", etsy: "etsy", amazon: "amazon", lazada: "vn", tiki: "vn" };
  E.add({
    cap_shopify: "No common marketplace: each store is an island", cap_etsy: "Common search, one-off and handmade goods",
    cap_amazon: "Common search, standard goods, bought from Vietnam", cap_lazada: "Common search, standard goods, Vietnam",
    cap_tiki: "Common search, Vietnam, a high-price flag",
    nl_shopify: "of stores ship only to their own country", nl_etsy: "median spread of prices within a search term",
    nl_amazon: "median cost at the door in Vietnam, as a multiple of the US price", nl_lazada: "of items show a price below a crossed-out reference",
    nl_tiki: "of items show a price below a crossed-out reference",
    open_ch: "Open the {n} chapter →", show_p: "Show {n}",
    hn_home: "Ship only to their own country", hn_vn: "Ship to Vietnam", hn_stores: "Stores read", hn_spread: "Median spread (90th ÷ 10th percentile)",
    hn_terms: "Search terms", hn_listings: "Listings", hn_landed: "Landed cost ÷ US price (median)", hn_price: "Median US price",
    hn_ship: "Median shipping to Vietnam", hn_disc: "Items below a reference price", hn_depth: "Median gap to the reference", hn_items: "Items in both searches",
    hn_click: "Click to open the chapter",
    s_sentence_shopify: "of Shopify stores ship only to their own country{vn}.", s_sentence_etsy: "is the median spread within a search term on Etsy: the price at the 90th percentile over the price at the 10th.",
    s_sentence_amazon: "is the median ratio of the landed cost in Vietnam (price, shipping and Amazon's import-fee estimate) to the US price.",
    s_sentence_lazada: "of Lazada items in these searches show a lower price next to a crossed-out reference price.",
    s_sentence_tiki: "of Tiki items in these searches show a lower price next to a crossed-out reference price.",
    s_vn: "; {n} stores ship to Vietnam"
  }, {
    cap_shopify: "Không có chợ chung: mỗi cửa hàng là một hòn đảo", cap_etsy: "Tìm kiếm chung, hàng độc bản và thủ công",
    cap_amazon: "Tìm kiếm chung, hàng tiêu chuẩn, mua từ Việt Nam", cap_lazada: "Tìm kiếm chung, hàng tiêu chuẩn, Việt Nam",
    cap_tiki: "Tìm kiếm chung, Việt Nam, có cờ giá cao",
    nl_shopify: "cửa hàng chỉ giao trong nước mình", nl_etsy: "độ phân tán giá trung vị trong một từ khóa",
    nl_amazon: "chi phí trung vị khi hàng về tới Việt Nam, so với giá ở Mỹ", nl_lazada: "sản phẩm có giá thấp hơn một giá tham chiếu bị gạch",
    nl_tiki: "sản phẩm có giá thấp hơn một giá tham chiếu bị gạch",
    open_ch: "Mở chương {n} →", show_p: "Xem {n}",
    hn_home: "Chỉ giao trong nước mình", hn_vn: "Giao tới Việt Nam", hn_stores: "Cửa hàng đã đọc", hn_spread: "Độ phân tán trung vị (phân vị 90 ÷ 10)",
    hn_terms: "Từ khóa", hn_listings: "Tin đăng", hn_landed: "Chi phí về tới nơi ÷ giá ở Mỹ (trung vị)", hn_price: "Giá trung vị ở Mỹ",
    hn_ship: "Phí vận chuyển trung vị tới Việt Nam", hn_disc: "Sản phẩm có giá tham chiếu cao hơn", hn_depth: "Mức chênh trung vị so với tham chiếu", hn_items: "Sản phẩm trong cả hai tìm kiếm",
    hn_click: "Bấm để mở chương",
    s_sentence_shopify: "cửa hàng Shopify chỉ giao trong nước mình{vn}.", s_sentence_etsy: "là độ phân tán trung vị trong một từ khóa trên Etsy: giá ở phân vị 90 chia cho giá ở phân vị 10.",
    s_sentence_amazon: "là tỷ số trung vị giữa chi phí về tới Việt Nam (giá, phí vận chuyển và ước tính thuế nhập khẩu của Amazon) và giá ở Mỹ.",
    s_sentence_lazada: "sản phẩm Lazada trong các tìm kiếm này có giá thấp hơn bên cạnh một giá tham chiếu bị gạch.",
    s_sentence_tiki: "sản phẩm Tiki trong các tìm kiếm này có giá thấp hơn bên cạnh một giá tham chiếu bị gạch.",
    s_vn: "; {n} cửa hàng giao tới Việt Nam"
  });

  var DEF_BG = { dark: "#0b1620", light: "#faf9f5" };
  function num(x) { return typeof x === "number" && isFinite(x) ? x : null; }
  function pickN(o, keys) { if (!o) return null; for (var i = 0; i < keys.length; i++) { var v = num(o[keys[i]]); if (v != null) return v; } return null; }

  // ------------------------------------------------------------------ headline numbers of a chapter, defensively
  // returns {big, sentence, rows: [[label, value], ...]} ; every number may be missing
  E.ovHeadline = function (meta, k) {
    var all = (meta && meta.chapters) || {}, ch = all[MINI[k]] || {}, big = null, rows = [], v;
    function add(key, val, f) { if (val != null) rows.push([E.t(key), f(val)]); }
    if (k === "shopify") {
      big = E.pct(pickN(ch, ["home_only_share"]), 1);
      add("hn_home", pickN(ch, ["home_only_share"]), function (x) { return E.pct(x, 1); });
      add("hn_vn", pickN(ch, ["vn_share"]), function (x) { return E.pct(x, 1); });
      add("hn_stores", pickN(ch, ["stores_ok", "stores"]), E.int);
    } else if (k === "etsy") {
      v = pickN(ch, ["median_spread"]); if (v == null && meta && meta.median_spread && meta.median_spread.etsy) v = num(meta.median_spread.etsy.median);
      big = E.times(v);
      add("hn_spread", v, E.times); add("hn_terms", pickN(ch, ["terms"]), E.int); add("hn_listings", pickN(ch, ["listings"]), E.int);
    } else if (k === "amazon") {
      v = pickN(ch, ["landed_ratio_median", "landed_ratio"]);
      big = E.times(v);
      add("hn_landed", v, E.times); add("hn_price", pickN(ch, ["price_median"]), function (x) { return E.usd(x); });
      add("hn_ship", pickN(ch, ["shipping_median"]), function (x) { return E.usd(x); });
    } else {
      v = pickN(ch, [k + "_disc_share"]);
      big = E.pct(v, 0);
      add("hn_disc", v, function (x) { return E.pct(x, 0); }); add("hn_depth", pickN(ch, [k + "_depth_median"]), function (x) { return E.pct(x, 0); });
      add("hn_items", pickN(ch, ["items"]), E.int);
    }
    var sv = k === "shopify" ? (pickN(ch, ["vn_stores"]) != null ? E.t("s_vn", { n: E.int(pickN(ch, ["vn_stores"])) }) : "") : "";
    return { big: big == null || big === "–" ? "–" : big, sentence: E.t("s_sentence_" + k, { vn: sv }), rows: rows };
  };

  E.ovWins = function (stage, o) {
    var meta = o.meta, th = o.theme || "dark", W = { wins: [], mode: "row", narrow: false, th: th, still: false };
    var main = doc.createElement("div"); main.className = "ov-main";
    var strip = doc.createElement("div"); strip.className = "ov-strip"; strip.setAttribute("role", "group");
    stage.appendChild(main); stage.appendChild(strip);
    W.main = main; W.strip = strip;

    function mk(k, i) {
      var el = doc.createElement("div"); el.className = "ov-win"; el.setAttribute("data-k", k);
      var h = doc.createElement("div"); h.className = "ov-wh";
      var nm = doc.createElement("p"); nm.className = "ov-wname";
      var num_ = doc.createElement("p"); num_.className = "ov-wnum"; var lab = doc.createElement("p"); lab.className = "ov-wlab";
      h.appendChild(nm); h.appendChild(num_); h.appendChild(lab);
      var vp = doc.createElement("div"); vp.className = "ov-vp";
      var snap = doc.createElement("canvas"); snap.className = "ov-snap"; vp.appendChild(snap);
      var f = doc.createElement("div"); f.className = "ov-wf";
      var cap = doc.createElement("p"); cap.className = "ov-wcap";
      var btn = doc.createElement("a"); btn.className = "ov-wbtn";
      f.appendChild(cap); f.appendChild(btn);
      el.appendChild(h); el.appendChild(vp); el.appendChild(f);
      var w = { k: k, i: i, el: el, nm: nm, num: num_, lab: lab, vp: vp, snap: snap, cap: cap, btn: btn, labs: [], sig: "", r: null, clip: null, hl: E.ovHeadline(meta, k) };
      el.addEventListener("click", function (e) {
        if (w.el.getAttribute("data-role") === "thumb") { if (o.onThumb) o.onThumb(w.k); e.preventDefault(); return; }
        if (e.target.closest && e.target.closest("a")) return;
        location.href = E.withKw(E.chPage(MINI[w.k]));
      });
      el.addEventListener("keydown", function (e) { if ((e.key === "Enter" || e.key === " ") && el.getAttribute("data-role") === "thumb") { e.preventDefault(); if (o.onThumb) o.onThumb(w.k); } });
      function card(e) {
        if (E.phone() || e.pointerType === "touch") return;
        var rows = w.hl.rows.slice(); rows.push(E.t("hn_click"));
        E.card(e.clientX, e.clientY, E.pname(w.k), rows, E.pcol(w.k, W.th));
      }
      el.addEventListener("pointerenter", card); el.addEventListener("pointermove", card);
      el.addEventListener("pointerleave", E.hideCard);
      W.wins.push(w); main.appendChild(el);
      return w;
    }
    E.PLAT.forEach(function (p, i) { mk(p.k, i); });

    W.texts = function () {
      W.wins.forEach(function (w) {
        w.hl = E.ovHeadline(meta, w.k);
        w.nm.textContent = E.pname(w.k); w.num.textContent = w.hl.big; w.lab.textContent = E.t("nl_" + w.k); w.cap.textContent = E.t("cap_" + w.k);
        w.btn.textContent = E.t("open_ch", { n: E.pname(w.k) }); w.btn.href = E.withKw(E.chPage(MINI[w.k]));
        w.btn.setAttribute("aria-label", w.btn.textContent);
        w.el.style.setProperty("--pc", E.pcol(w.k, W.th));
        if (w.el.getAttribute("data-role") === "thumb") { w.el.setAttribute("aria-label", E.t("show_p", { n: E.pname(w.k) })); }
        else w.el.removeAttribute("aria-label");
      });
    };
    W.hrefs = function () { W.wins.forEach(function (w) { w.btn.href = E.withKw(E.chPage(MINI[w.k])); }); };

    // ---------------------------------------------------------------- layout: mode by step; windows move between containers
    function modeOf(step, narrow) { return step >= 2 && step <= 6 ? "focus" : !narrow ? "row" : step === 1 ? "snap" : "grid"; }
    W.apply = function (step, narrow) {
      var m = modeOf(step, narrow), sel = step >= 2 && step <= 6 ? step - 2 : -1;
      W.mode = m; W.narrow = narrow; W.sel = sel;
      stage.setAttribute("data-mode", m);
      W.wins.forEach(function (w, i) {
        var role = m === "focus" ? (i === sel ? "big" : "thumb") : m === "grid" ? "thumb" : "row";
        w.el.setAttribute("data-role", role);
        if (role === "thumb") { w.el.tabIndex = m === "focus" ? 0 : -1; w.el.setAttribute("role", "button"); } else { w.el.removeAttribute("tabindex"); w.el.removeAttribute("role"); }
        (m === "focus" && role === "thumb" ? strip : main).appendChild(w.el);
      });
      W.texts();
      main.scrollLeft = 0;
    };
    W.setTheme = function (t) {
      W.th = t;
      W.wins.forEach(function (w) { w.el.style.setProperty("--pc", E.pcol(w.k, t)); });
    };
    // viewport placeholder colour (so the box has the scene's own background even before the first frame)
    W.setBg = function (w, hex) { w.vp.style.backgroundColor = hex || DEF_BG[W.th]; };

    // ---------------------------------------------------------------- measure: viewport boxes in CSS px of the stage
    W.measure = function () {
      var sr = stage.getBoundingClientRect(), cm = main.getBoundingClientRect(), cs = strip.getBoundingClientRect();
      W.wins.forEach(function (w) {
        var role = w.el.getAttribute("data-role");
        if (w.hidden || (w.el.offsetParent === null && !w.still)) { w.r = null; return; }
        var b = w.vp.getBoundingClientRect(), c = w.el.parentNode === strip ? cs : cm;
        var r = { x: b.left - sr.left, y: b.top - sr.top, w: b.width, h: b.height };
        // visible part: inside its container (the strip scrolls sideways) and inside the stage
        var x0 = Math.max(b.left, c.left, sr.left), x1 = Math.min(b.right, c.right, sr.right);
        var y0 = Math.max(b.top, c.top, sr.top), y1 = Math.min(b.bottom, c.bottom, sr.bottom);
        w.r = r; w.clip = x1 - x0 > 2 && y1 - y0 > 2 ? { x: x0 - sr.left, y: y0 - sr.top, w: x1 - x0, h: y1 - y0 } : null;
        w.role = role;
      });
    };

    // ---------------------------------------------------------------- fold (CSS 3D on the frames, snapshot of the live scene)
    W.setFold = function (f) {
      W.wins.forEach(function (w) {
        var s = w.el.style;
        if (f <= 0.001) { s.transform = ""; s.opacity = ""; s.visibility = ""; return; }
        s.transform = "perspective(900px) rotateX(" + (f * 74) + "deg)"; s.opacity = String(Math.max(0, 1 - f * 1.35));
        s.visibility = f >= 0.999 ? "hidden" : "";
      });
    };
    W.snapshot = function (glCanvas, px) {
      W.wins.forEach(function (w) {
        var r = w.r; if (!r || r.w < 2) { w.snap.classList.remove("is-on"); return; }
        w.snap.width = Math.round(r.w * px); w.snap.height = Math.round(r.h * px);
        try { w.snap.getContext("2d").drawImage(glCanvas, Math.round(r.x * px), Math.round(r.y * px), w.snap.width, w.snap.height, 0, 0, w.snap.width, w.snap.height); w.snap.classList.add("is-on"); }
        catch (e) { w.snap.classList.remove("is-on"); }
      });
    };
    W.clearSnap = function () { W.wins.forEach(function (w) { w.snap.classList.remove("is-on"); }); };

    // ---------------------------------------------------------------- still pictures (no WebGL): the thumbnails of the TOC
    W.pictures = function (on) {
      W.still = on;
      W.wins.forEach(function (w) {
        var img = w.vp.querySelector("img.ov-pic");
        if (!on) { if (img) img.remove(); return; }
        if (!img) { img = doc.createElement("img"); img.className = "ov-pic"; img.alt = ""; w.vp.appendChild(img); }
        img.src = "assets/ecom_thumbs/" + MINI[w.k] + "_" + W.th + ".webp";
      });
    };

    // ---------------------------------------------------------------- HTML labels of a scene (scene.labels()), with a collision pass
    W.setLabels = function (w, list, bg) {
      var out = [];
      if (list && w.r && w.r.w >= 200 && w.role !== "thumb") {
        var boxes = [];
        list.forEach(function (L) {
          if (!L || L.text == null || L.x == null) return;
          var tw = String(L.text).length * 6.4 + 6, h = 15, b = { x0: L.x - tw / 2, x1: L.x + tw / 2, y0: L.y - h / 2, y1: L.y + h / 2 };
          if (b.x0 < 0 || b.x1 > w.r.w || b.y0 < 0 || b.y1 > w.r.h) return;
          for (var i = 0; i < boxes.length; i++) { var q = boxes[i]; if (b.x0 < q.x1 + 2 && b.x1 > q.x0 - 2 && b.y0 < q.y1 + 1 && b.y1 > q.y0 - 1) return; }
          boxes.push(b); out.push(L);
        });
      }
      var sig = out.map(function (L) { return L.text + "|" + Math.round(L.x) + "|" + Math.round(L.y) + "|" + (L.cls || ""); }).join("~") + "#" + (bg || "");
      if (sig === w.sig) return; w.sig = sig;
      while (w.labs.length < out.length) { var s = doc.createElement("span"); s.className = "ov-wl"; w.vp.appendChild(s); w.labs.push(s); }
      w.labs.forEach(function (s, i) {
        var L = out[i];
        if (!L) { s.hidden = true; return; }
        s.hidden = false; s.textContent = L.text; s.style.left = L.x + "px"; s.style.top = L.y + "px"; s.style.backgroundColor = bg || "";
        s.className = "ov-wl" + (L.cls ? " " + L.cls : "");
      });
    };
    W.hideAll = function (on) { W.wins.forEach(function (w) { w.hidden = on; }); main.hidden = on; strip.hidden = on; };
    return W;
  };
})();
