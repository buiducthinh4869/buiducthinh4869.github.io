/* Stock atlas hero, part 5 of 6: the story (steps 0 to 5) and the glue. The stage sticks while the reader scrolls
   past invisible blocks (.sah-step); the block across the middle of the screen sets the step. Chips and Skip jump
   to a step. Steps: 0 the market today, 1 the ranking (raw estimates), 2 how far to trust it (calibrated, score
   board), 3 was it right? (replay of past ranking dates to 2022, ring = what happened a month later),
   4 input costs (tier 1: accuracy by sector, did not pass), 5 explore (panel in stocks_hero_panel.js).
   Mounts the renderer by tier (full, lite, flat), handles a missing WebGL (note, Try again) and the theme.
   Every number comes from hero.json and tier1.json; constants sit in the .sah-const elements of the page. */
(function () {
  "use strict";
  var S = window.SA, H = S && S.H, root = document.getElementById("sa-hero");
  if (!H || !root) return;
  S.add({
    n_0: "Today", n_1: "Ranking", n_2: "Trust", n_3: "Check", n_4: "Costs", n_5: "Explore", n_nav: "Steps of the story",
    t_0: "The market today", t_1: "The model's ranking", t_2: "How far can it be trusted?", t_3: "Has it been right?", t_4: "Input costs", t_5: "Explore",
    p0: "{n} stocks in {k} sectors, data of {d}. Each district is a sector and its area is its share of the market's value. The largest, {sec}, holds {p}.",
    p1: "The model ranks the {n} stocks by how far each may end up above or below the market over the {hz}. A building rises for a stock estimated above the market and a pit sinks for one estimated below. Highest: {a}. Lowest: {b}.",
    p1s: "These are the raw estimates.",
    p2: "At this horizon the raw estimates are about {x} times larger than the gaps past rankings went on to show. The buildings shrink to the calibrated estimate. Verdict for the {hz}: {v}.",
    p3: "{d}: the highest fifth of the ranking came out ahead of the lowest fifth in {w} of {t} months so far.",
    p3z: "{a} to {b}: the highest fifth came out ahead of the lowest fifth in {w} of {t} months; in the validation years 2020–2022, {v} of {vt} (before costs). In {y} it did so in {wy} of {ty}{cmp}.",
    p3c: ", against {r} of the months before", p3f: " It came out ahead less often than before.",
    p3s: "Building: the model's raw estimate that month. Ring: what the stock actually did over the market the next month (brown above, blue below). {c} of the {m} stocks ranked on this date are still among the {n} drawn. Results stop in {y}; later months are held back.",
    p4: "The cost block asks whether the cost of a firm's inputs helps predict its gross margin. It is exploratory and did not pass its gate: across {k} groups of firms it called the direction right in {hit} of cases.",
    p4s: "Colour: how often the block called the direction right for the firm's group (brown above half, blue below). Grey: not covered by the block.",
    p5: "Turn the city, pick a horizon and a colour, search for a stock, or click a building to pin it in the bar above.",
    play: "Play", pause: "Pause", date: "Ranking date", tally: "Highest fifth ahead: {w} of {t}",
    sb_h: "Horizon", sb_x: "Raw over calibrated", sb_t: "Beat the market: top five · bottom five", sb_v: "Verdict", sb_n: "Share of rank-group dates, 2020–2022",
    t1_n: "{n} firms", t1_all: "All groups", t1_hit: "Direction called right", rep_none: "Not in the ranking on this date",
    rp_d: "Ranking date", rp_e: "Estimate (raw)", rp_y: "Result a month later, over the market", k_up: "Estimate above the market", k_dn: "Estimate below the market",
    k_t5: "Top five", k_b5: "Bottom five", k_grey: "No clear difference yet"
  }, {
    n_0: "Hôm nay", n_1: "Xếp hạng", n_2: "Tin cậy", n_3: "Đối chiếu", n_4: "Chi phí", n_5: "Khám phá", n_nav: "Các bước của câu chuyện",
    t_0: "Thị trường hôm nay", t_1: "Mô hình xếp hạng", t_2: "Tin được đến đâu?", t_3: "Đã đúng chưa?", t_4: "Chi phí đầu vào", t_5: "Khám phá",
    p0: "{n} mã trong {k} ngành, dữ liệu ngày {d}. Mỗi khu là một ngành, diện tích khu là phần của ngành trong vốn hóa thị trường. Khu lớn nhất, {sec}, chiếm {p}.",
    p1: "Mô hình xếp hạng {n} mã theo mức mỗi mã có thể vượt hoặc kém thị trường trong {hz}. Tòa nhà mọc lên với mã được ước lượng trên thị trường, hố chìm xuống với mã dưới thị trường. Cao nhất: {a}. Thấp nhất: {b}.",
    p1s: "Đây là các ước lượng thô.",
    p2: "Ở tầm này, ước lượng thô lớn gấp khoảng {x} lần chênh lệch mà các bảng xếp hạng trước đây thực sự cho thấy. Các tòa nhà co về ước lượng đã hiệu chỉnh. Nhận định cho {hz}: {v}.",
    p3: "{d}: đến nay nhóm một phần năm cao nhất của bảng xếp hạng đã đi trước nhóm thấp nhất trong {w} trên {t} tháng.",
    p3z: "{a} đến {b}: nhóm một phần năm cao nhất đi trước nhóm thấp nhất trong {w} trên {t} tháng; trong các năm kiểm định 2020–2022: {v} trên {vt} (trước chi phí). Năm {y}: {wy} trên {ty}{cmp}.",
    p3c: ", so với {r} số tháng trước đó", p3f: " Nhóm cao đi trước ít thường xuyên hơn trước.",
    p3s: "Tòa nhà: ước lượng thô của mô hình trong tháng đó. Vòng sáng: điều mã đã làm so với thị trường ở tháng sau (nâu là trên, xanh là dưới). {c} trong {m} mã được xếp hạng ở ngày này vẫn nằm trong {n} mã được vẽ. Kết quả dừng ở {y}; các tháng sau được giữ lại.",
    p4: "Khối chi phí hỏi chi phí đầu vào của doanh nghiệp có giúp dự báo biên lợi nhuận gộp hay không. Đây là phần thăm dò và chưa qua cổng: trên {k} nhóm doanh nghiệp, khối đoán đúng chiều trong {hit} số trường hợp.",
    p4s: "Màu: tần suất khối đoán đúng chiều cho nhóm của doanh nghiệp (nâu là trên một nửa, xanh là dưới). Xám: khối không bao phủ.",
    p5: "Xoay thành phố, chọn tầm và màu, tìm một mã, hoặc bấm một tòa nhà để ghim vào thanh phía trên.",
    play: "Chạy", pause: "Dừng", date: "Ngày xếp hạng", tally: "Nhóm cao nhất đi trước: {w} trên {t}",
    sb_h: "Tầm", sb_x: "Thô so với hiệu chỉnh", sb_t: "Vượt thị trường: năm mã cao · năm mã thấp", sb_v: "Nhận định", sb_n: "Tỷ lệ theo nhóm hạng, 2020–2022",
    t1_n: "{n} doanh nghiệp", t1_all: "Mọi nhóm", t1_hit: "Đoán đúng chiều", rep_none: "Không có trong bảng xếp hạng ngày này",
    rp_d: "Ngày xếp hạng", rp_e: "Ước lượng (thô)", rp_y: "Kết quả một tháng sau, so với thị trường", k_up: "Ước lượng trên thị trường", k_dn: "Ước lượng dưới thị trường",
    k_t5: "Năm mã cao", k_b5: "Năm mã thấp", k_grey: "Chưa thấy khác biệt rõ"
  });
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function btn(c, x, fn) { var b = el("button", c, x); b.type = "button"; if (fn) b.addEventListener("click", fn); return b; }
  var q = function (s) { return root.querySelector(s); };
  var navEl = q(".sah-nav"), thEl = q(".sah-th"), hEl = q(".sah-h"), sEl = q(".sah-s"), subEl = q(".sah-sub"), xEl = q(".sah-x"), slot = q(".sah-slot"),
    cornerEl = q(".sah-corner"), msgEl = q(".sah-msg"), keyEl = q(".sah-key"), dateEl = q(".sah-date"), sayEl = q(".sah-say"),
    blocks = [].slice.call(root.querySelectorAll(".sah-step")), bar = document.querySelector(".sa-gbar"), NST = 6;
  var st = null, step = -1, token = 0, T1 = null, past = null, wins = [], noteSpec = null, panels = {}, sayT = 0;
  var rep = { j: 0, timer: 0, playing: false };
  H.step = 0; H.mode = "est"; H.stage = function () { return st; };
  H.say = function (t) { sayEl.textContent = t; clearTimeout(sayT); if (t) sayT = setTimeout(function () { sayEl.textContent = ""; }, 4500); };

  // ------------------------------------------------------------------ data helpers
  function capH() { var mx = 0; H.items.forEach(function (it) { mx = Math.max(mx, Math.sqrt(it.cap || 0)); }); return H.items.map(function (it) { return 0.6 + Math.sqrt(it.cap || 0) / (mx || 1) * H.HCLAMP * 0.9; }); }
  function zeros() { var a = [], i; for (i = 0; i < H.n; i++) a.push(0); return a; }
  function hs(kind) { var k = H.kOf(); return H.items.map(function (it) { return H.height(it, kind, k); }); }
  function cols(mode, kind) { var k = H.kOf(); return H.items.map(function (it) { return H.colour(it, mode, k, kind); }); }
  function dimCol() { return H.theme === "dark" ? "#3a434b" : "#d3cec2"; }
  function secLabel(code) { var s = S.SECT[code]; if (s) return S.vi() ? s.vi : s.en; var it = H.secBy[code].list[0].r; return S.secName(it); }
  function codes(list) { return list.map(function (it) { return it.s; }).join(", "); }
  function hzK() { return H.HZ[H.kOf()]; }
  function loadT1() { return T1 ? Promise.resolve(T1) : S.load("tier1").then(function (t) { T1 = t; return t; }); }
  function prep() {
    past = H.hero.past; var cum = 0;
    wins = past.map(function (p) {
      var n = p.y.length, qn = Math.max(5, Math.round(n * 0.2)), a = 0, b = 0, i;
      for (i = 0; i < qn; i++) { a += p.y[i]; b += p.y[n - 1 - i]; }
      var w = a > b ? 1 : 0; cum += w; return { w: w, c: cum };
    });
  }

  // ------------------------------------------------------------------ the replay (step 3)
  function repShow(j, ms) {
    if (!past || !st) return;
    rep.j = j; var p = past[j], a = zeros(), c = H.items.map(dimCol), ring = [], cnt = 0, i;
    for (i = 0; i < H.n; i++) ring.push(null);
    p.s.forEach(function (code, i2) {
      var x = H.idx[code]; if (x == null) return; cnt++;
      a[x] = Math.max(-H.HCLAMP, Math.min(H.HCLAMP, p.m[i2] * H.hu[0]));
      c[x] = H.div(p.m[i2], H.vmaxRaw[0] * 0.55); ring[x] = p.y[i2];
    });
    rep.cnt = cnt; st.setH(a, ms); st.setCol(c); st.setRing(ring);
    if (step === 3) repText();
  }
  H.repInfo = function (sym) {
    if (!past) return null;
    var p = past[rep.j], i = p.s.indexOf(sym); if (i < 0) return [S.t("rep_none")];
    return [[S.t("rp_d"), S.date(p.d)], [S.t("rp_e"), S.sp(p.m[i])], [S.t("rp_y"), S.sp(p.y[i]), p.y[i] >= 0 ? S.C.up : S.C.down]];
  };
  function repText() {
    var j = rep.j, p = past[j], w = wins[j], last = past.length - 1, yL = past[last].d.slice(0, 4), i0 = 0, k;
    for (k = 0; k <= last; k++) if (past[k].d.slice(0, 4) === yL) { i0 = k; break; }
    if (j === last) {
      var wy = w.c - (i0 ? wins[i0 - 1].c : 0), ty = last - i0 + 1, rb = i0 ? wins[i0 - 1].c / i0 : null, cmp = "";
      if (rb != null) cmp = S.t("p3c", { r: S.pct(rb) });
      var vw = 0, vt = 0; past.forEach(function (q, k2) { if (q.d >= "2020-01" && q.d < "2023-01") { vt++; vw += wins[k2].w; } });
      sEl.textContent = S.t("p3z", { a: S.date(past[0].d, true), b: S.date(p.d, true), w: S.nf(w.c), t: S.nf(last + 1), y: yL, wy: S.nf(wy), ty: S.nf(ty), v: S.nf(vw), vt: S.nf(vt), cmp: cmp }) + (rb != null && wy / ty < rb ? S.t("p3f") : "");
    } else sEl.textContent = S.t("p3", { d: S.date(p.d, true), w: S.nf(w.c), t: S.nf(j + 1) });
    subEl.textContent = S.t("p3s", { c: S.nf(rep.cnt), m: S.nf(p.s.length), n: S.nf(H.n), y: yL });
    dateEl.hidden = false; dateEl.textContent = S.date(p.d, true);
    dateEl.classList.toggle("sah-late", p.d.slice(0, 4) === yL);
    var pn = panels[3]; if (pn) {
      pn.rng.value = j; pn.rng.setAttribute("aria-valuetext", S.date(p.d, true));
      pn.tally.textContent = S.t("tally", { w: S.nf(w.c), t: S.nf(j + 1) });
      pn.btn.textContent = S.t(rep.playing ? "pause" : "play");
    }
  }
  function pause() { clearTimeout(rep.timer); rep.playing = false; var pn = panels[3]; if (pn) pn.btn.textContent = S.t("play"); }
  function tick() {
    var yl = past[past.length - 1].d.slice(0, 4);
    rep.timer = setTimeout(function () {
      var j = rep.j + 1; if (j >= past.length) { pause(); return; }
      repShow(j, 140);
      if (j === past.length - 1) { pause(); repText(); return; }
      tick();
    }, past[rep.j].d.slice(0, 4) === yl ? 760 : 170);
  }
  function play() {
    if (rep.playing) { pause(); repText(); return; }
    if (rep.j >= past.length - 1) repShow(0, 0);
    rep.playing = true; repText(); tick();
  }

  // ------------------------------------------------------------------ extra panels in the text column
  function buildPanels() {
    xEl.textContent = ""; panels = {};
    var p2 = el("div", "sah-xp"); p2.dataset.for = "2"; p2.hidden = step !== 2; panels[2] = p2; xEl.appendChild(p2); scoreboard();
    var p3 = el("div", "sah-xp"); p3.dataset.for = "3"; p3.hidden = step !== 3; xEl.appendChild(p3);
    var row = el("div", "sah-rrow"), b = btn("sah-btn sah-play", S.t("play"), play), r = el("input", "sah-rng");
    r.type = "range"; r.min = 0; r.max = past.length - 1; r.value = rep.j; r.setAttribute("aria-label", S.t("date"));
    r.addEventListener("input", function () { pause(); repShow(+r.value, 0); });
    row.appendChild(b); row.appendChild(r); p3.appendChild(row);
    var ta = el("p", "sah-tally"); ta.setAttribute("aria-live", "off"); p3.appendChild(ta);
    panels[3] = { box: p3, btn: b, rng: r, tally: ta };
    var p4 = el("div", "sah-xp"); p4.dataset.for = "4"; p4.hidden = step !== 4; panels[4] = p4; xEl.appendChild(p4);
    var p5 = H.panelBuild ? H.panelBuild() : el("div"); p5.classList.add("sah-xp"); p5.dataset.for = "5"; p5.hidden = step !== 5; panels[5] = p5; xEl.appendChild(p5);
    if (T1) tier1Panel();
    if (step === 3 && st) repText();
  }
  function scoreboard() {
    var p = panels[2], hero = H.hero; if (!p) return; p.textContent = "";
    var tb = el("table", "sah-sb"), cap = el("caption", null, S.t("sb_n")), th = el("tr"), k;
    tb.appendChild(cap);
    ["sb_h", "sb_x", "sb_t", "sb_v"].forEach(function (x) { var c = el("th", null, S.t(x)); c.scope = "col"; th.appendChild(c); });
    tb.appendChild(th);
    for (k = 0; k < 3; k++) {
      var hz = H.HZ[k], tr = el("tr"), v = hero.verdict[hz], b = hero.beat[hz], c0 = el("th", null, S.t(hz));
      c0.scope = "row"; tr.appendChild(c0); tr.className = k === H.kOf() ? "sah-cur" : "";
      tr.appendChild(el("td", null, S.nf(1 / hero.b_within[hz], 1) + "×"));
      tr.appendChild(el("td", null, S.pct(b.top5) + " · " + S.pct(b.bottom5)));
      var cv = el("td", "sah-vd"), sw = el("i"); sw.style.background = v === "none" ? S.C.none : S.C.up; cv.appendChild(sw); cv.appendChild(document.createTextNode(S.t("v_" + v)));
      tr.appendChild(cv); tb.appendChild(tr);
    }
    p.appendChild(tb);
  }
  function tier1Panel() {
    var p = panels[4]; if (!p || !T1) return; p.textContent = "";
    var rows = T1.sectors.slice().sort(function (a, b) { return b.hit - a.hit; }), g = T1.gate.hit_dgm;
    p.appendChild(el("p", "sah-kh", S.t("t1_hit")));
    var all = rows.map(function (r) { return [S.vi() ? r.vi : r.en, r.hit, S.t("t1_n", { n: S.nf(r.n_firms) })]; });
    all.push([S.t("t1_all"), g.mean, "", true]);
    all.forEach(function (r) {
      var d = el("div", "sah-t1" + (r[3] ? " sah-t1a" : "")), nm = el("span", "sah-t1n", r[0]), tr = el("span", "sah-t1t"), bx = el("i"), v = el("span", "sah-t1v", S.pct(r[1]));
      bx.style.width = Math.round(r[1] * 100) + "%"; bx.style.background = T1.gate.pass ? H.div(r[1] - 0.5, 0.2) : S.C.none; tr.appendChild(bx);
      d.appendChild(nm); d.appendChild(tr); d.appendChild(v); if (r[2]) nm.title = r[2]; p.appendChild(d);
    });
    var cs = root.querySelector('.sah-const[data-for="4"]'); if (cs) { var c = cs.cloneNode(true); c.hidden = false; c.removeAttribute("data-for"); c.className = "sah-kh sah-gate"; p.appendChild(c); }
  }

  // ------------------------------------------------------------------ text, labels, legend
  function text() {
    var s = step < 0 ? 0 : step, hero = H.hero, k = H.kOf(), hz = H.HZ[k], title = S.t("t_" + s);
    root.setAttribute("data-step", String(s)); hEl.textContent = title; subEl.textContent = ""; sEl.textContent = "";
    if (!hero) return;
    if (s === 0) {
      var top = H.secs[0];
      sEl.textContent = S.t("p0", { n: S.nf(H.n), k: S.nf(H.secs.length), d: S.date(hero.data_date), sec: secLabel(top.code), p: S.pct(top.share, top.share < 0.1 ? 1 : 0) });
      subEl.textContent = S.t("h_base");
    } else if (s === 1) {
      var ranked = H.topN(k, 5), low = H.items.slice().sort(function (a, b) { return b.r.r[k] - a.r.r[k]; }).slice(0, 5);
      sEl.textContent = S.t("p1", { n: S.nf(H.n), hz: S.t("hz_" + hz), a: codes(ranked), b: codes(low) });
      subEl.textContent = S.t("p1s") + " " + S.t("h_base");
    } else if (s === 2) {
      sEl.textContent = S.t("p2", { x: S.nf(1 / hero.b_within[hz], 1), hz: S.t("hz_" + hz), v: S.t("v_" + hero.verdict[hz]) });
    } else if (s === 3) { if (past) repText(); } else if (s === 4) {
      if (T1) {
        sEl.textContent = S.t("p4", { k: S.nf(T1.sectors.length), hit: S.pct(T1.gate.hit_dgm.mean) });
        subEl.textContent = S.t("p4s");
      }
    } else { sEl.textContent = S.t("p5"); subEl.textContent = S.t("h_hint"); }
    slot.setAttribute("aria-label", S.t("h_alt", { hz: S.t("hz_" + hz), st: title }));
    var cur = navEl.querySelectorAll("button");
    [].forEach.call(cur, function (b, i) { b.setAttribute("aria-pressed", i === s ? "true" : "false"); if (i === s) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current"); });
    [].forEach.call(xEl.children, function (c) { c.hidden = +c.dataset.for !== s; });
    dateEl.hidden = s !== 3;
  }
  function labels() {
    if (!st) return;
    var k = H.kOf(), L = [], T = H.T, seen = {};
    S.st.s.forEach(function (sym) {
      var i = H.idx[sym]; if (i == null) return; var it = H.items[i]; seen[i] = 1;
      L.push({ key: sym, text: sym, sub: step === 1 ? S.sp(it.r.raw[k]) : S.sp(it.r.cal[k]), col: S.pinCol(sym), x: it.x, z: it.z, i: i, force: true });
    });
    if (step === 1 || step === 2 || step === 5) H.ranked(k).forEach(function (it) {
      if (seen[it.i]) return;
      L.push({ key: it.s, text: it.s, sub: S.sp(it.r[step === 1 ? "raw" : "cal"][k]), col: it.r.r[k] <= 5 ? T.UP : T.DN, x: it.x, z: it.z, i: it.i });
    });
    if (step !== 3) H.secs.forEach(function (s) { L.push({ key: "s" + s.code, text: secLabel(s.code), sec: true, x: s.cx, z: s.cz, sw: s.w }); });
    st.setLabels(L);
  }
  function legend() {
    keyEl.textContent = ""; var T = H.T, rows = [];
    if (step === 1 || step === 2 || (step === 5 && H.mode === "est")) rows = [[T.UP, "k_up"], [T.DN, "k_dn"], [S.UPS[1], "k_t5"], [S.DNS[1], "k_b5"]];
    else if (step === 5 && H.mode === "beat") rows = [[T.UP, "k_up"], [T.DN, "k_dn"], [S.C.none, "k_grey"]];
    rows.forEach(function (r) { var s = el("span", "sah-ki"), i = el("i"); i.style.background = r[0]; s.appendChild(i); s.appendChild(document.createTextNode(S.t(r[1]))); keyEl.appendChild(s); });
  }

  // ------------------------------------------------------------------ apply a step to the stage
  function camFor(s) {
    if (!st) return;
    if (st.is2d) { st.home(s === 5 ? 300 : 800); return; }
    var h = H.camHome(st.w, st.h, false);
    if (s === 4) h.pitch = Math.min(62, h.pitch + 16);
    st.view(h, 900);
  }
  function apply(ms, onlyCols) {
    if (!st || !H.hero) return;
    var s = step < 0 ? 0 : step;
    if (s !== 3) { pause(); st.setRing(null); }
    if (s === 0) { if (!onlyCols) st.setH(capH(), ms); st.setCol(cols("sec")); }
    else if (s === 1) { if (!onlyCols) st.setH(hs("raw"), ms); st.setCol(cols("est", "raw")); }
    else if (s === 2) { if (!onlyCols) st.setH(hs("cal"), ms); st.setCol(cols("est", "cal")); }
    else if (s === 3) { if (past) repShow(rep.j, 0); }
    else if (s === 4) {
      if (!onlyCols) st.setH(zeros(), ms);
      if (T1) st.setCol(H.items.map(function (it) {
        var f = T1.firms[it.s], g = f && T1.sectors.filter(function (x) { return x.k === f.group; })[0];
        return g ? (T1.gate.pass ? H.div(g.hit - 0.5, 0.2) : S.C.none) : dimCol();
      }));
    } else { if (!onlyCols) st.setH(hs("cal"), ms); st.setCol(cols(H.mode, "cal")); }
    st.setSel(S.cur && S.st.s.indexOf(S.cur) >= 0 && H.idx[S.cur] != null ? H.idx[S.cur] : -1);
    labels(); legend(); scoreboard();
  }
  H.refresh = function () { apply(0, true); text(); };
  H.reapply = function () { apply(600); text(); };
  function enter(s) {
    var prev = step; step = s; H.step = s; text();
    if (!H.hero || !past) return;
    if (!st) return;
    camFor(s);
    if (s === 3) {
      text();
      if (S.reduced()) repShow(past.length - 1, 0); else { repShow(0, 0); rep.playing = false; play(); }
      labels(); legend();
    } else if (s === 4 && !T1) { apply(700); loadT1().then(function () { tier1Panel(); if (step === 4) { apply(0, true); text(); } }).catch(function (e) { S.fail(xEl, e); }); }
    else { if (s === 4) tier1Panel(); apply(prev === 3 ? 400 : 800); }
  }
  H.go = function (s) { if (s !== step) enter(s); };
  // idle life: a very slow orbit after 6 s without input, only while the hero is on screen (none under reduced motion)
  var idleT = Date.now(), vis = true, lastT = 0;
  ["pointerdown", "wheel", "keydown", "touchstart"].forEach(function (e) { root.addEventListener(e, function () { idleT = Date.now(); }, { passive: true }); });
  if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(root);
  function orbit(t) {
    requestAnimationFrame(orbit); var dt = lastT ? Math.min(50, t - lastT) : 0; lastT = t;
    if (!st || !vis || document.hidden || S.reduced() || st.ct || S.st.sv === "2d" || Date.now() - idleT < 6000) return;
    if (!st.impl || (st.impl.tier !== "full" && st.impl.tier !== "lite")) return;
    st.cam.yaw += dt * 0.00005; st.kick();
  }
  requestAnimationFrame(orbit);

  // ------------------------------------------------------------------ chips, scroll, theme
  function nav() {
    navEl.textContent = ""; navEl.setAttribute("aria-label", S.t("n_nav"));
    for (var s = 0; s < NST; s++) (function (s) {
      var b = btn("sah-chip"), n = el("b", null, String(s + 1)), l = el("span", "sah-cl", S.t("n_" + s));
      b.appendChild(n); b.appendChild(l); b.title = S.t("t_" + s); b.addEventListener("click", function () { jump(s); }); navEl.appendChild(b);
    })(s);
  }
  function barH() { return bar ? bar.offsetHeight : 52; }
  function setBar() { root.style.setProperty("--sa-bar", barH() + "px"); }
  function mid() { var b = barH(); return b + (window.innerHeight - b) * 0.5; }
  function jump(s) { H.go(s); }   // tabs choose the view; scrolling only scrolls the page
  function themeSeg() {
    thEl.textContent = ""; thEl.setAttribute("role", "group"); thEl.setAttribute("aria-label", S.t("h_theme"));
    ["dark", "light"].forEach(function (k) {
      var b = btn("sah-btn", S.t("h_" + k), function () { S.set("th", k); }); b.setAttribute("aria-pressed", H.theme === k ? "true" : "false"); thEl.appendChild(b);
    });
  }
  S.on("th", function (k) { H.setTheme(k); });
  H.onTheme(function (k) {
    try { localStorage.setItem("sa-hero-theme", k); } catch (e) { /* private mode */ }
    root.setAttribute("data-th", k); themeSeg(); if (st) { st.impl.setTheme(); apply(0, true); st.kick(); }
  });
  root.setAttribute("data-th", H.theme);

  // ------------------------------------------------------------------ renderer: tier, WebGL loss, retry
  function setNote(spec) {
    noteSpec = spec; msgEl.textContent = "";
    if (!spec) { msgEl.hidden = true; return; }
    msgEl.appendChild(el("p", null, S.t(spec[0])));
    if (spec[1]) msgEl.appendChild(btn("sah-btn sah-retry", S.t(spec[1]), spec[2]));
    msgEl.hidden = false;
  }
  function mount(force) {
    var my = ++token; if (st) { st.dispose(); st = null; }
    var tier = force || H.tier(); H.curTier = tier;
    function ok(im) {
      if (my !== token) { im.dispose(); return; }
      st = H.makeStage(slot, im); st.resize(); H.wireStage(st);
      if (S.st.sv === "2d") st.set2d(true, 0);
      apply(0); camFor(step < 0 ? 0 : step); if (step === 3) enter(3);
    }
    function fall() { if (my !== token) return; ok(H.flatImpl(slot)); setNote(["h_nogl", "h_try3d", function () { setNote(null); mount("lite"); }]); }
    if (tier === "flat") { setNote(S.st.gl === "flat" ? null : ["h_flat"]); ok(H.flatImpl(slot)); return; }
    setNote(null);
    H.loadThree().then(function (T) {
      if (my !== token) return; var im;
      try { im = H.cityImpl(slot, T, tier); } catch (e) { H.glLog(true); fall(); return; }
      im.onLost = function (lost) { if (my !== token) return; if (lost) { H.glLog(true); setNote(["h_lost", "h_retry", function () { mount(); }]); } else { setNote(null); mount(); } };
      ok(im);
    }).catch(function (e) { S.warn(e); fall(); });
  }
  H.mount = mount;

  // ------------------------------------------------------------------ boot
  function build() {
    slot.setAttribute("tabindex", "0"); slot.setAttribute("role", "group");
    slot.addEventListener("keydown", function (e) { if (st) st.keys(e); });
    H.cornerBuild(cornerEl); nav(); themeSeg(); setBar();
    if (bar && "ResizeObserver" in window) new ResizeObserver(setBar).observe(bar);
    prep(); text(); buildPanels(); enter(step < 0 ? 0 : step); mount();
  }
  S.onLang(function () { if (!H.hero || !past) return; nav(); themeSeg(); H.cornerBuild(cornerEl); setNote(noteSpec); buildPanels(); text(); if (st) { labels(); legend(); } });
  S.onResize(function () { setBar(); if (H.panelRefresh) H.panelRefresh(); });
  S.on("h", function () { if (H.hero && st) { H.reapply(); scoreboard(); } });
  S.on("sv", function (v) { if (st) { st.set2d(v === "2d", 700); } });
  document.addEventListener("visibilitychange", function () { if (!document.hidden && st && noteSpec && noteSpec[0] === "h_lost") mount(); });
  text(); nav(); setBar();
  S.lazy(root, function () { return H.hero_ready.then(build).catch(function (e) { S.fail(root, e); }); });
})();
