/* Stock atlas hero "Market city", the replay of past months (SA.H.rep) and its play bar (.sah-pbar under the city).
   Months 2016 to 2022 (hero.json past): building = the model's raw month estimate on that ranking date, ring = what
   the stock did over the market the next month. Months from 2023 on (hero.json past_live): estimates only; results
   stay closed (holdout). Play steps month by month; "Seconds per month" (0.3 to 5 s, changeable while it runs) sets the
   pace. Any use of the bar opens the Check view. Under reduced motion nothing plays by itself and heights do not glide. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H; if (!H) return;
  S.add({
    pb_play: "Play", pb_pause: "Pause", pb_prev: "One month back", pb_next: "One month on", pb_date: "Month shown", pb_spm: "Seconds per month", pb_bar: "Replay of past months",
    p3l: "{d}: the model's ranking of that month (raw estimates). What these stocks did afterwards is held back: results from {y} on stay closed until the out-of-sample test.",
    p3ls: "Building: the model's raw estimate that month. No rings: results from {y} on are not shown. {c} of the {n} stocks drawn are in this ranking."
  }, {
    pb_play: "Chạy", pb_pause: "Dừng", pb_prev: "Lùi một tháng", pb_next: "Tiến một tháng", pb_date: "Tháng đang xem", pb_spm: "Số giây mỗi tháng", pb_bar: "Chạy lại các tháng trước",
    p3l: "{d}: bảng xếp hạng của mô hình tháng đó (ước lượng thô). Kết quả sau đó của các mã được giữ lại: kết quả từ {y} trở đi đóng cho đến kiểm định ngoài mẫu.",
    p3ls: "Tòa nhà: ước lượng thô của mô hình tháng đó. Không có vòng sáng: kết quả từ {y} trở đi không được hiện. {c} trong {n} mã được vẽ có trong bảng xếp hạng này."
  });
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  var R = H.rep = { j: 0, playing: false, spm: 1, timer: 0, months: [], wins: [], nPast: 0, cnt: 0, touched: false, onShow: null };
  R.prep = function () {
    if (R.months.length) return;
    var hero = H.hero, cum = 0, live = hero.past_live || {}, sy = live.symbols || hero.stocks.map(function (r) { return r.s; });
    hero.past.forEach(function (p) {
      var n = p.y.length, qn = Math.max(5, Math.round(n * 0.2)), a = 0, b = 0, i;
      for (i = 0; i < qn; i++) { a += p.y[i]; b += p.y[n - 1 - i]; }
      var w = a > b ? 1 : 0; cum += w; R.wins.push({ w: w, c: cum });
      R.months.push({ d: p.d, s: p.s, m: p.m, y: p.y, live: false });
    });
    R.nPast = R.months.length;
    (live.dates || []).forEach(function (q) {
      var ord = [], i; for (i = 0; i < sy.length; i++) if (q.m[i] != null && q.r[i] != null) ord.push(i);
      ord.sort(function (x, y) { return q.r[x] - q.r[y]; });
      R.months.push({ d: q.d, s: ord.map(function (i) { return sy[i]; }), m: ord.map(function (i) { return q.m[i]; }), y: null, live: true });
    });
    R.j = R.nPast - 1;
  };
  R.cur = function () { return R.months[R.j]; };
  R.firstLive = function () { var m = R.months[R.nPast]; return m ? m.d.slice(0, 4) : ""; };
  R.show = function (j, ms) {
    var st = H.stage(); if (!st || !R.months.length) return;
    R.j = Math.max(0, Math.min(R.months.length - 1, j));
    var p = R.months[R.j], n = H.n, a = [], c = [], ring = [], cnt = 0, i, dim = H.theme === "dark" ? "#3a434b" : "#d3cec2";
    for (i = 0; i < n; i++) { a.push(0); c.push(dim); ring.push(null); }
    p.s.forEach(function (code, k) {
      var x = H.idx[code]; if (x == null) return; cnt++;
      a[x] = Math.max(-H.HCLAMP, Math.min(H.HCLAMP, p.m[k] * H.hu[0]));
      c[x] = S.pinCol(code) || H.div(p.m[k], H.vmaxRaw[0] * 0.55); if (p.y) ring[x] = p.y[k];
    });
    R.cnt = cnt; st.setH(a, ms); st.setCol(c); st.setRing(p.y ? ring : null);
    sync(); if (R.onShow) R.onShow();
  };
  /* the five highest and five lowest estimates of the month shown, among the stocks drawn */
  R.ranked = function () {
    var p = R.cur(), on = [], k; if (!p) return [];
    for (k = 0; k < p.s.length; k++) if (H.idx[p.s[k]] != null) on.push(k);
    var top = on.slice(0, 5), bot = on.slice(-5).reverse();
    return top.map(function (k) { return { i: H.idx[p.s[k]], v: p.m[k], up: true }; }).concat(bot.map(function (k) { return { i: H.idx[p.s[k]], v: p.m[k], up: false }; }));
  };
  R.info = function (sym) {
    var p = R.cur(); if (!p) return null;
    var i = p.s.indexOf(sym); if (i < 0) return [S.t("rep_none")];
    var L = [[S.t("rp_d"), S.date(p.d)], [S.t("rp_e"), S.sp(p.m[i])]];
    if (p.y) L.push([S.t("rp_y"), S.sp(p.y[i]), p.y[i] >= 0 ? S.C.up : S.C.down]);
    return L;
  };
  R.pause = function () { clearTimeout(R.timer); R.playing = false; sync(); };
  function tick() {
    clearTimeout(R.timer);
    R.timer = setTimeout(function () {
      if (!R.playing) return;
      if (R.j >= R.months.length - 1) { R.pause(); return; }
      R.show(R.j + 1, Math.min(R.spm * 700, 900));
      tick();
    }, R.spm * 1000);
  }
  R.play = function () {
    if (R.playing) { R.pause(); return; }
    if (R.j >= R.months.length - 1) R.show(0, 0);
    R.playing = true; sync(); tick();
  };
  function enter() { if (H.step !== 3) { R.touched = true; H.go(3); } }

  // ---------------------------------------------------------------- the bar
  var bar = null, b = {};
  R.bar = function (host) {
    bar = host; host.textContent = ""; host.setAttribute("role", "group"); host.setAttribute("aria-label", S.t("pb_bar"));
    b.play = el("button", "sah-btn sah-pplay"); b.play.type = "button";
    b.play.addEventListener("click", function () { enter(); R.play(); });
    b.prev = el("button", "sah-btn sah-pstep", "‹"); b.prev.type = "button"; b.prev.setAttribute("aria-label", S.t("pb_prev")); b.prev.title = S.t("pb_prev");
    b.next = el("button", "sah-btn sah-pstep", "›"); b.next.type = "button"; b.next.setAttribute("aria-label", S.t("pb_next")); b.next.title = S.t("pb_next");
    b.prev.addEventListener("click", function () { enter(); R.pause(); R.show(R.j - 1, 300); });
    b.next.addEventListener("click", function () { enter(); R.pause(); R.show(R.j + 1, 300); });
    b.rng = el("input", "sah-rng"); b.rng.type = "range"; b.rng.min = 0; b.rng.max = Math.max(0, R.months.length - 1); b.rng.step = 1; b.rng.setAttribute("aria-label", S.t("pb_date"));
    b.rng.addEventListener("input", function () { var v = +b.rng.value; enter(); R.pause(); R.show(v, 0); });
    b.date = el("span", "sah-pdate"); b.date.setAttribute("aria-hidden", "true");
    var sw = el("label", "sah-pspm"), sl = el("span", "sah-seg-l", S.t("pb_spm"));
    b.spm = el("input", "sah-rng sah-rspm"); b.spm.type = "range"; b.spm.min = 0.3; b.spm.max = 5; b.spm.step = 0.1; b.spm.value = R.spm;
    b.out = el("output", "sah-pout");
    b.spm.addEventListener("input", function () { R.spm = +b.spm.value; sync(); if (R.playing) tick(); });
    sw.appendChild(sl); sw.appendChild(b.spm); sw.appendChild(b.out);
    [b.play, b.prev, b.next, b.rng, b.date, sw].forEach(function (x) { host.appendChild(x); });
    sync();
  };
  function sync() {
    if (!bar || !b.play) return;
    var p = R.cur();
    b.play.textContent = (R.playing ? "❚❚ " : "▶ ") + S.t(R.playing ? "pb_pause" : "pb_play"); b.play.setAttribute("aria-pressed", R.playing ? "true" : "false");
    b.rng.max = Math.max(0, R.months.length - 1); b.rng.value = R.j;
    if (p) { b.rng.setAttribute("aria-valuetext", S.date(p.d, true)); b.date.textContent = S.date(p.d, true); b.date.classList.toggle("sah-held", !!p.live); }
    b.out.textContent = S.nf(R.spm, 1) + " s";
  }
  R.sync = sync;
  S.onLang(function () { if (bar) R.bar(bar); });
})();
