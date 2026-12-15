/* E-commerce atlas hero, part 2 of 3: the story and the explore figure (section.ec-hero).
   The stage sticks while the reader scrolls past invisible step blocks (.ec-step); the step whose block crosses the
   middle of the screen is shown. Chips jump to a step. Steps: 1 rain, 2 rise, 3 extremes (two blocks: tightest,
   then widest), 4 who sells, 5 explore. Every number comes from the JSON (meta, terms, ridges).
   Explore: country chips (default, Vietnam second, a search box for any country in ridges.json), ranking by
   listings or median price, Top 5 | Top 8 | All; drag to turn (yaw and pitch limited), + and -, double-click resets.
   Hash: c, rk, top, step (step=5 only while exploring). Hover a ridge: it lifts, others fade, card (textContent).
   Click: the term goes to the Seller-insights tab. WebGL 2 refused: note, Try again, retries after 1.5 s and on
   visibilitychange; under it the static 2D picture of step 5 (ecom_hero_flat.js). Reduced motion: end states,
   camera cuts. Phones: top 5, fewer labels, card under the stage. */
(function () {
  "use strict";
  var E = window.EC, hero = document.querySelector(".ec-hero");
  if (!E || !hero) return;
  E.add({
    s1_h: "Every dot is one listing for sale on Etsy",
    s1_s: "{k} search terms, one row each, cheapest at the back. Price per listing in US$ at ECB rates of {fx}.",
    s2_h: "Same search, very different prices",
    s2_s: "Each curve shows how a search term's listings spread over prices. Across the {k} search terms, the median spread is {x}: the 90th percentile price over the 10th. The dashed line joins the medians.",
    s3_h: "From {t1} apart for {a} to {t2} apart for {b}",
    s3_s: "Prices N× apart: the 90th percentile price over the 10th, after dropping the cheapest and dearest 1%. A wide spread often means Etsy returns mixed goods under one search term.",
    s4_h: "Sellers from {c} ask less than sellers elsewhere in {x} of {y} search terms",
    s4_s: "Dark: listings from {c}. Light: the rest of the world. Arrows run from the rest of the world's median to {c}'s median, with the gap in percent. A term needs at least {d} listings from {c} for an arrow and {r} for a curve.",
    s5_h: "Explore: what sellers from {c} list, and at what price",
    s5_sf: "The picture shows {c}'s top search terms by listings: dark curves for {c}, light for the rest of the world, arrows from the rest's median to {c}'s.",
    s5_s: "Rows are {c}'s top search terms by {by}; number one at the back. Drag to turn, use + and −, double-click to reset. Point at a ridge for details; click it to open the term below.",
    big_of: "{x} of {y}", by_n: "listings", by_p: "median price",
    vn_why: "Vietnam is not the default: it has {n} priced listings so far, too few for most search terms; the count grows as the daily panel grows.",
    vn_chip: "Vietnam · {n}", c_find: "Find a country", rank: "Top products by:", r_n: "Listings", r_p: "Median price", show: "Show:",
    top5: "Top 5", top8: "Top 8", topall: "All", step_nav: "Steps of the story", skip: "Skip to explore",
    n_1: "Rain", n_2: "Rise", n_3: "Extremes", n_4: "Who sells", n_5: "Explore",
    axis: "price per listing", ax_pre: "US$", apart: "{t} · prices {x} apart",
    nogl: "The browser did not give this view WebGL 2 just now. Try again or reload the page. Below, the explore view as a still picture.",
    retry: "Try again", lost: "The graphics card paused this view. It comes back by itself, or reload the page.",
    zin: "Zoom in", zout: "Zoom out",
    c_med: "{c} median", c_rest: "Rest of the world median", c_gap: "Gap", c_share: "{c}'s share of the term's listings",
    c_spread: "Spread (90th / 10th percentile)", c_pers: "Personalisable listings", band: "Price band", b_lo: "Lowest third", b_mid: "Middle third",
    b_hi: "Highest third", b_all: "All", c_col: "{c}", r_col: "Rest", click: "Click to see this search term in the tabs below.",
    rank_lab: "#{k} {t} · {v}"
  }, {
    s1_h: "Mỗi chấm là một tin đăng bán hàng trên Etsy",
    s1_s: "{k} từ khóa tìm kiếm, mỗi từ một hàng, rẻ nhất ở phía sau. Giá mỗi tin đăng tính bằng US$ theo tỷ giá ECB ngày {fx}.",
    s2_h: "Cùng một từ khóa, giá rất khác nhau",
    s2_s: "Mỗi đường cong cho thấy tin đăng của một từ khóa trải ra trên các mức giá. Trên {k} từ khóa, độ phân tán trung vị là {x}: giá phân vị 90 chia giá phân vị 10. Đường đứt nét nối các trung vị.",
    s3_h: "Từ chênh {t1} ở {a} đến chênh {t2} ở {b}",
    s3_s: "Giá chênh N lần: giá phân vị 90 chia giá phân vị 10, sau khi bỏ 1% rẻ nhất và 1% đắt nhất. Độ phân tán rộng thường là do Etsy trả về nhiều loại hàng dưới cùng một từ khóa.",
    s4_h: "Người bán từ {c} chào giá thấp hơn người bán nơi khác ở {x} trên {y} từ khóa",
    s4_s: "Màu đậm: tin đăng từ {c}. Màu nhạt: phần còn lại của thế giới. Mũi tên đi từ trung vị của phần còn lại của thế giới đến trung vị của {c}, kèm mức chênh theo phần trăm. Một từ khóa cần ít nhất {d} tin đăng từ {c} để có mũi tên và {r} để có đường cong.",
    s5_h: "Khám phá: người bán từ {c} đăng gì, với giá nào",
    s5_sf: "Hình cho thấy các từ khóa hàng đầu của {c} theo số tin đăng: đường đậm cho {c}, đường nhạt cho phần còn lại của thế giới, mũi tên từ trung vị phần còn lại đến trung vị của {c}.",
    s5_s: "Các hàng là những từ khóa hàng đầu của {c} theo {by}; số một ở phía sau. Kéo để xoay, dùng + và −, bấm đúp để đặt lại. Rê chuột lên một sườn để xem chi tiết; bấm vào để mở từ khóa đó ở bên dưới.",
    big_of: "{x} trên {y}", by_n: "số tin đăng", by_p: "giá trung vị",
    vn_why: "Việt Nam không là nước mặc định: hiện mới có {n} tin đăng có giá, quá ít với phần lớn từ khóa; con số này sẽ tăng khi bảng theo ngày dài thêm.",
    vn_chip: "Việt Nam · {n}", c_find: "Tìm một nước", rank: "Xếp hạng theo:", r_n: "Số tin đăng", r_p: "Giá trung vị", show: "Hiện:",
    top5: "Top 5", top8: "Top 8", topall: "Tất cả", step_nav: "Các bước của câu chuyện", skip: "Chuyển đến phần khám phá",
    n_1: "Mưa", n_2: "Dâng", n_3: "Hai đầu", n_4: "Ai bán", n_5: "Khám phá",
    axis: "giá mỗi tin đăng", ax_pre: "US$", apart: "{t} · giá chênh {x}",
    nogl: "Trình duyệt chưa cấp WebGL 2 cho hình này. Hãy thử lại hoặc tải lại trang. Bên dưới là phần khám phá dưới dạng ảnh tĩnh.",
    retry: "Thử lại", lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.",
    zin: "Phóng to", zout: "Thu nhỏ",
    c_med: "Trung vị của {c}", c_rest: "Trung vị phần còn lại của thế giới", c_gap: "Chênh lệch", c_share: "Tỷ trọng của {c} trong tin đăng của từ khóa",
    c_spread: "Độ phân tán (phân vị 90 / phân vị 10)", c_pers: "Tin đăng cho phép cá nhân hóa", band: "Khoảng giá", b_lo: "Một phần ba rẻ nhất", b_mid: "Một phần ba giữa",
    b_hi: "Một phần ba đắt nhất", b_all: "Tất cả", c_col: "{c}", r_col: "Còn lại", click: "Bấm để xem từ khóa này ở các thẻ bên dưới.",
    rank_lab: "#{k} {t} · {v}"
  });
  var pin = hero.querySelector(".ec-pin"), stage = hero.querySelector(".ec-stage"), bigEl = hero.querySelector(".ec-big"),
    headEl = hero.querySelector(".ec-head"), subEl = hero.querySelector(".ec-sub"), ctl = hero.querySelector(".ec-ctl"),
    navEl = hero.querySelector(".ec-stepnav"), cardHost = hero.querySelector(".ec-cardhost"),
    blocks = Array.prototype.slice.call(hero.querySelectorAll(".ec-step"));
  var S = null, step = 0, sub = "", hov = -1, M, T, nT;
  E._hero = { get S() { return S; }, get step() { return step; } };

  // ---------------------------------------------------------------- text of each step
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
    var fx = E.meta.fx.date;
    var fxd = new Date(fx + "T12:00:00Z").toLocaleDateString(E.vi() ? "vi-VN" : "en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
    switch (step) {
      case 1: return [E.nf(h.n), E.t("s1_h"), E.t("s1_s", { k: E.nf(nT), fx: fxd })];
      case 2: return [E.times(h.median_spread), E.t("s2_h"), E.t("s2_s", { x: E.times(h.median_spread), k: E.nf(nT) })];
      case 3: return [E.times(sub === "a" ? h.tight_spread : h.wide_spread), E.t("s3_h", { t1: E.times(h.tight_spread), a: E.tlabel(tt), t2: E.times(h.wide_spread), b: E.tlabel(tw) }), E.t("s3_s")];
      case 4: return [E.t("big_of", { x: E.nf(C.below), y: E.nf(C.terms_10) }), E.t("s4_h", { c: cn, x: E.nf(C.below), y: E.nf(C.terms_10) }),
        E.t("s4_s", { c: cn, d: E.nf(M.thresholds.dot_n), r: E.nf(M.thresholds.ridge_n) })];
      default: return [E.nf(C.n), E.t("s5_h", { c: cn }), E.t(note ? "s5_sf" : "s5_s", { c: cn, by: E.t(E.st.rk === "p" ? "by_p" : "by_n") })];
    }
  }
  function text() {
    if (!M || !step) return;
    var w = words(); bigEl.textContent = w[0]; headEl.textContent = w[1]; subEl.textContent = w[2];
    navEl.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.dataset.s === step)); });
  }

  // ---------------------------------------------------------------- what each step shows
  function apply(fast) {
    if (!S) return;
    var ms = fast || E.reduced() ? 0 : 1;
    var fit, cam;
    ctl.hidden = step !== 5; hero.classList.toggle("ec-x", step === 5);
    S.resize();   // the controls change the stage height: fit the camera to the new size
    if (step >= 4) S.rows(step === 5 ? ranked() : order0(), E.reduced() ? 0 : 700); else S.rows(order0(), 0);
    cam = S.home(); fit = cam.dist;
    if (step === 1) {
      S.rows(order0(), 0);
      S.to({ split: 0, arrow: 0, fill: 0, line: 0, med: 0, rise: 0, pa: 1 }, 600 * ms);
      S.to({ rain: 1 }, 2600 * ms);
      S.to(cam, 900 * ms);
    } else if (step === 2 || step === 3) {
      S.rows(order0(), 0);
      S.to({ rain: 1, split: 0, arrow: 0 }, 300 * ms);
      S.to({ rise: 1 }, 1500 * ms);
      S.to({ fill: 1, line: 1, pa: 0.25 }, 900 * ms, 800 * ms);
      S.to({ med: step === 2 ? 1 : 0 }, 700 * ms, 1100 * ms);
      if (step === 3) {
        var id = sub === "a" ? M.hero.tight : M.hero.wide, ti = E.termById[id].i;
        for (var i = 0; i < nT; i++) S.rowAlpha(i, i === ti || i === E.termById[sub === "a" ? M.hero.wide : M.hero.tight].i ? 1 : 0.12);
        S.to({ yaw: -0.2, pitch: 0.5, dist: fit * 0.62, tx: S.median(ti) * 0.6, ty: 0.7, tz: S.rowZ(ti) }, (E.reduced() ? 0 : 1400) * ms);
      } else S.to(cam, 900 * ms);
    } else {
      S.country(E.st.c);
      S.rows(step === 5 ? ranked() : order0(), E.reduced() ? 0 : 700);
      S.to({ rain: 1, rise: 1, pa: 0.25, fill: 0, line: 0, med: 0 }, 400 * ms);
      S.to({ split: 1, arrow: 1 }, 900 * ms);
      if (step === 4 || !dragged) S.to(cam, 900 * ms);
    }
    S.lift(-1);
    E.hs.set("step", step === 5 ? "5" : null);
  }
  function go(s, sb) {
    if (s === step && sb === sub) return;
    step = s; sub = sb || ""; text(); apply(); E.tip.hide();
    if (step !== 5) cardHost.textContent = "";
  }

  // ---------------------------------------------------------------- scroll: the block across the middle of the screen
  var rq = 0;
  function onScroll() {
    rq = 0;
    var mid = window.innerHeight * 0.5, cur = blocks[0];
    blocks.forEach(function (b) { if (b.getBoundingClientRect().top < mid) cur = b; });
    go(+cur.dataset.step, cur.dataset.sub);
  }
  window.addEventListener("scroll", function () { if (!rq) rq = requestAnimationFrame(onScroll); }, { passive: true });
  function jump(s, sb) {
    var b = blocks.filter(function (x) { return +x.dataset.step === s && (!sb || x.dataset.sub === sb); })[0];
    var y = window.scrollY + b.getBoundingClientRect().top - window.innerHeight * 0.4 + 2;
    window.scrollTo({ top: Math.max(0, y), behavior: E.reduced() ? "auto" : "smooth" });
  }

  // ---------------------------------------------------------------- step chips and explore controls
  function nav() {
    navEl.textContent = ""; navEl.setAttribute("aria-label", E.t("step_nav"));
    [1, 2, 3, 4, 5].forEach(function (s) {
      var b = E.el("button", "ec-chip", s + " " + E.t("n_" + s)); b.type = "button"; b.dataset.s = s;
      b.addEventListener("click", function () { jump(s, s === 3 ? "a" : null); });
      navEl.appendChild(b);
    });
    text();
  }
  function seg(label, opts, cur, fn) {
    var w = E.el("div", "ec-seg"), l = E.el("span", "ec-seg-l", label); w.appendChild(l);
    var g = E.el("div", "se-seg"); g.setAttribute("role", "group"); g.setAttribute("aria-label", label);
    opts.forEach(function (o) {
      var b = E.el("button", null, o[1]); b.type = "button"; b.setAttribute("aria-pressed", String(o[0] === cur));
      b.addEventListener("click", function () { fn(o[0]); }); g.appendChild(b);
    });
    w.appendChild(g); return w;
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
      var hit = Object.keys(E.ridges.countries).filter(function (k) {
        var c = E.cByIso[k]; return c && (fold(c.name_en) === q || fold(c.name_vi) === q || k.toLowerCase() === q);
      })[0] || Object.keys(E.ridges.countries).filter(function (k) { var c = E.cByIso[k]; return c && (fold(c.name_en).indexOf(q) === 0 || fold(c.name_vi).indexOf(q) === 0); })[0];
      if (hit) { E.set("c", hit); inp.value = ""; }
    });
    chips.appendChild(inp); chips.appendChild(dl); row.appendChild(chips);
    ctl.appendChild(row);
    var r2 = E.el("div", "ec-crow");
    r2.appendChild(seg(E.t("rank"), [["n", E.t("r_n")], ["p", E.t("r_p")]], E.st.rk, function (v) { E.set("rk", v); }));
    r2.appendChild(seg(E.t("show"), [["5", E.t("top5")], ["8", E.t("top8")], ["all", E.t("topall")]], E.st.top, function (v) { E.set("top", v); }));
    ctl.appendChild(r2);
    ctl.appendChild(E.el("p", "ec-vnwhy", E.t("vn_why", { n: E.nf(E.ridges.countries.VN.n) })));
  }
  ["c", "rk", "top"].forEach(function (k) { E.on(k, function () { controls(); text(); if (step >= 4) apply(); drawFlat(); }); });

  // ---------------------------------------------------------------- overlay: axis, row labels, leaders, gaps
  function lab(ctx, s, x, y, al, colr, wt) {
    ctx.font = (wt || "") + " 12px 'Be Vietnam Pro', system-ui, sans-serif"; ctx.textAlign = al || "left";
    ctx.lineWidth = 3.5; ctx.strokeStyle = "rgba(250,249,245,0.92)"; ctx.strokeText(s, x, y);
    ctx.fillStyle = colr || "#23272b"; ctx.fillText(s, x, y);
    return ctx.measureText(s).width;
  }
  function overlay() {
    if (!S) return;
    var ov = S.ov, ctx = ov.getContext("2d"), d = S.dpr, st = S.st;
    ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, S.w, S.h); ctx.textBaseline = "middle";
    // price axis
    S.ticks.forEach(function (tk) {
      var p = S.project(tk.x, 0, S.axisZ + 0.15);
      if (p[2] < 1) lab(ctx, (E.vi() ? E.nf(tk.v) + " " + E.t("ax_pre") : E.t("ax_pre") + E.nf(tk.v)), p[0], p[1] + 10, "center", "#6b6f72");
    });
    var pa = S.project(S.W, 0, S.axisZ + 0.15);
    lab(ctx, E.t("axis") + " →", Math.min(S.w - 6, pa[0]), pa[1] + 26, "right", "#6b6f72");
    // rows
    var rows = (S.order || []).filter(function (ti) { return S.rowA(ti) > 0.5; });
    var ys = rows.map(function (ti) { return [ti, S.project(-S.W, 0, S.rowZ(ti))]; });
    var gap = 1e9; for (var i = 1; i < ys.length; i++) gap = Math.min(gap, Math.abs(ys[i][1][1] - ys[i - 1][1][1]));
    var phone = E.phone(), C = cc();
    if (step === 5) {
      var full = gap >= 16 && !phone;
      ys.forEach(function (r, k) {
        var t = E.terms[r[0]], row = C.t[r[0]];
        var v = E.st.rk === "p" ? E.usd(row.p50) : E.nf(row.n);
        var s = full ? E.t("rank_lab", { k: k + 1, t: E.tlabel(t), v: v }) : E.tlabel(t);
        if (phone) lab(ctx, s, r[1][0] + 2, r[1][1] - 7, "left", "#23272b", hov === r[0] ? "500" : "");   // phones: inside the plot, above the row
        else lab(ctx, s, Math.max(4, r[1][0] - 8), r[1][1] - 4, r[1][0] - 8 - ctx.measureText(s).width < 4 ? "left" : "right", "#23272b", hov === r[0] ? "500" : "");
      });
    } else if (step !== 3) {
      ys.forEach(function (r, k) {
        if (gap < 11 && k % 2) return;
        if (phone && gap < 22 && k % Math.ceil(22 / Math.max(1, gap))) return;
        if (phone) lab(ctx, E.tlabel(E.terms[r[0]]), r[1][0] + 2, r[1][1] - 6, "left", "#6b6f72");
        else lab(ctx, E.tlabel(E.terms[r[0]]), r[1][0] - 8, r[1][1] - 3, "right", "#6b6f72");
      });
    }
    if (step === 3) {   // leader labels on the tightest and widest terms
      [M.hero.tight, M.hero.wide].forEach(function (id) {
        var t = E.termById[id], ti = t.i, x = S.median(ti), pk = S.peak(ti) * st.rise;
        var a = S.project(x, pk + 0.05, S.rowZ(ti)), b = [a[0], a[1] - 34];
        ctx.strokeStyle = "#23272b"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
        var s = E.t("apart", { t: E.tlabel(t), x: E.times(t.spread) }), w = ctx.measureText(s).width;
        lab(ctx, s, Math.max(6 + w / 2, Math.min(S.w - 6 - w / 2, b[0])), b[1] - 8, "center", "#23272b", "500");
      });
    }
    if ((step === 4 || step === 5) && st.arrow > 0.5) {   // signed gaps at the arrow heads
      var withA = rows.filter(function (ti) { var f = S.info(ti); return f && f.gap != null; });
      var show = gap >= 13 ? withA : withA.slice().sort(function (a, b) { return Math.abs(S.info(b).gap) - Math.abs(S.info(a).gap); }).slice(0, phone ? 3 : 6);
      show.forEach(function (ti) {
        var f = S.info(ti), p = S.project(f.x1, 0, S.rowZ(ti) + 0.16);
        lab(ctx, E.spct(f.gap), p[0] + (f.x1 >= f.x0 ? 6 : -6), p[1] + 1, f.x1 >= f.x0 ? "left" : "right", "#23272b", "500");
      });
    }
  }

  // ---------------------------------------------------------------- hover card
  function card(ti) {
    var t = E.terms[ti], C = cc(), row = C.t[ti], rest = row.r, cn = E.cname(E.st.c), th = M.thresholds, o = { h: E.tlabel(t), sub: E.note(t), rows: [], m: [] };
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
    o.rows.push([E.t("c_share", { c: cn }), E.pct(row.n / t.n, 1)], [E.t("c_spread"), E.times(t.spread)], [E.t("c_pers"), E.pct(t.share_personalisable)]);
    o.m.push(E.t("click"));
    return o;
  }
  function hover(ti, ev) {
    if (ti === hov) { if (ti >= 0 && ev && !E.phone()) E.tip.show(ev, E.card(card(ti))); return; }
    hov = ti;
    if (!S) return;
    S.lift(ti);
    var vis = S.order || [];
    vis.forEach(function (i) { S.rowAlpha(i, ti < 0 || i === ti ? 1 : step === 3 ? 0.12 : 0.35); });
    if (step === 3 && ti < 0) apply(true);
    if (ti < 0) { E.tip.hide(); return; }
    if (E.phone()) { cardHost.textContent = ""; cardHost.appendChild(E.card(card(ti))); }
    else if (ev) E.tip.show(ev, E.card(card(ti)));
  }

  // ---------------------------------------------------------------- gestures (explore only): turn, zoom, reset
  var dragged = false;
  function gestures(box) {
    var down = null;
    box.addEventListener("pointerdown", function (e) { if (step !== 5) return; down = { x: e.clientX, y: e.clientY, yaw: S.st.yaw, pitch: S.st.pitch, moved: false }; });
    window.addEventListener("pointerup", function () { down = null; });
    box.addEventListener("pointermove", function (e) {
      var r = box.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top;
      if (down) {
        var dx = e.clientX - down.x, dy = e.clientY - down.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) { down.moved = true; dragged = true; }
        if (down.moved) {
          S.to({ yaw: Math.max(-0.7, Math.min(0.7, down.yaw - dx * 0.005)), pitch: Math.max(0.12, Math.min(1.0, down.pitch + dy * 0.004)) }, 0);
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
      E.set("term", E.terms[ti].id); E.set("tab", "seller");
      var tabs = document.getElementById("ec-tabs"); if (tabs) tabs.scrollIntoView({ behavior: E.reduced() ? "auto" : "smooth" });
    });
    box.addEventListener("dblclick", function () { dragged = false; S.to(S.home(), E.reduced() ? 0 : 600); });
    var z = E.el("div", "ec-zoom");
    [["+", "zin", 1 / 1.2], ["−", "zout", 1.2]].forEach(function (b) {
      var btn = E.el("button", "se-btn", b[0]); btn.type = "button"; btn.setAttribute("aria-label", E.t(b[1]));
      btn.addEventListener("click", function () { var f = S.fit(); S.to({ dist: Math.max(f * 0.45, Math.min(f * 1.5, S.st.dist * b[2])) }, E.reduced() ? 0 : 300); });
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
      if (step === 0) onScroll();
      apply(E.reduced());
    }).catch(function (e) { busy = false; E.warn(e); noGL(); });
  }
  E.onLang(function () { nav(); if (M) { controls(); text(); } if (S) S.dirty(); if (note) { note.querySelector("p").textContent = E.t("nogl"); note.querySelector("button").textContent = E.t("retry"); } drawFlat(); });
  function drawFlat() { if (flat && E.flat) E.flat(flat, E.st.c, E.phone() ? 5 : 8); }
  E.onWidth(stage, drawFlat);

  E.core().then(function () {
    M = E.meta; T = E.terms; nT = T.length;
    nav(); controls();
    var h = E.hs.get("step");
    onScroll();
    if (h === "5") setTimeout(function () { jump(5); }, 50);
    var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); start(); } }, { rootMargin: "300px 0px" });
    io.observe(hero);
  }).catch(function (e) { E.warn(e); hero.classList.add("ec-failed"); });
})();
