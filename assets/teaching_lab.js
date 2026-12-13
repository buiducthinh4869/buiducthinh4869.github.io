/* Teaching page: "one population, six comparisons" (figure.tl-lab on teaching.html).
   300 simulated people with an ability a, an outcome without treatment Y0 = 50 + 6a + 4e and
   a true effect tau set by the reader (Y1 = Y0 + tau). Each design picks who is treated and
   compares people in its own way; the dots glide between the layouts. Plain SVG, no library.
   Text in TX (en, vi); everything re-renders on langchange; tooltips with textContent. */
(function () {
  "use strict";
  var fig = document.querySelector(".tl-lab");
  if (!fig) return;
  var NS = "http://www.w3.org/2000/svg";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var CT = "#d9632e", CC = "#2a6fc0", INK = "#23272b", MUT = "#6b6f72", RULE = "#e4e1d8";

  var TX = {
    en: {
      naive: "Simple comparison", rct: "RCT", iv: "IV", did: "DID", rd: "RD", scm: "SCM",
      est: "Estimate", truth: "True effect", bias: "Bias", tau: "True effect you set",
      sel: "How strongly ability drives take-up", draw: "Draw again", draws: "draws",
      hist: "Estimates of earlier draws (dot = one draw)", comp: "Share of compliers",
      delta: "Gap in trends without treatment", bw: "Bandwidth around the cutoff",
      view: "Show", lv: "Levels", gp: "Gaps and placebos",
      tr: "Treated", ct: "Not treated", won: "Won the lottery", lost: "Lost the lottery",
      before: "Before", after: "After", tg: "Treated group", cg: "Comparison group", cf: "Treated group without treatment",
      score: "Score (running variable)", cutoff: "cutoff", outcome: "Outcome", mean: "mean",
      unit: "Treated region", synth: "Synthetic control", donors: "Other regions", plac: "placebo", year: "Year", policy: "policy",
      filled: "filled = treated, hollow = not treated",
      rf: "Reduced form (gap by lottery)", fs: "First stage (gap in take-up)", wald: "Wald = reduced form ÷ first stage",
      naiveAlso: "Simple treated vs untreated comparison",
      person: "Person", ability: "ability", y0: "outcome without treatment", y1: "outcome with treatment",
      seen: "observed", treated: "treated", untreated: "not treated", complier: "complier", always: "always takes it", never: "never takes it",
      region: "Region", gap: "gap",
      sess: "Session", lecture: "Lecture", paper: "Paper presentation",
      pre: "Pre-policy fit (RMSE)",
      read: {
        naive: "People choose treatment themselves, and people with higher ability take it more often. The gap in means mixes the effect with the gap in ability. Hover a dot to see both potential outcomes of that person.",
        rct: "A coin decides who is treated, so ability is balanced on average. Draw again: single estimates scatter around the true effect, they do not drift away from it.",
        iv: "A lottery shifts take-up for compliers only. Dividing the gap in outcomes by the gap in take-up recovers the effect for compliers, while the simple comparison stays biased.",
        did: "The treated group starts higher. DID compares changes, not levels. It works when both groups would have moved in parallel; raise the gap in trends to see the estimate absorb it.",
        rd: "Treatment switches on at a score of 0. People just above and just below are alike, so the jump at the cutoff is the effect. A narrow band uses few people and the estimate gets noisy; a wide band leans more on the straight-line fit.",
        scm: "One region gets the policy. A weighted mix of other regions tracks it before the policy; the gap after is the estimate. Placebo runs on other regions (those fitted before the policy within 3 times the error of the treated region) show how large gaps get by chance."
      },
      need: {
        naive: "Needs: no difference between groups other than treatment. Fails here.",
        rct: "Needs: random assignment and no spillovers.",
        iv: "Needs: the lottery moves take-up, affects outcomes only through it, and no one defies it.",
        did: "Needs: parallel trends in the absence of treatment.",
        rd: "Needs: no sorting around the cutoff; everything else smooth at the cutoff.",
        scm: "Needs: a good pre-policy fit and no other shock to the treated region."
      }
    },
    vi: {
      naive: "So sánh thô", rct: "RCT", iv: "IV", did: "DID", rd: "RD", scm: "SCM",
      est: "Ước lượng", truth: "Tác động thật", bias: "Thiên lệch", tau: "Tác động thật bạn đặt",
      sel: "Mức năng lực quyết định việc tham gia", draw: "Rút thăm lại", draws: "lần rút",
      hist: "Ước lượng của các lần rút trước (mỗi chấm một lần)", comp: "Tỷ lệ người tuân thủ",
      delta: "Chênh lệch xu hướng khi không có can thiệp", bw: "Độ rộng băng quanh ngưỡng",
      view: "Xem", lv: "Mức", gp: "Khoảng cách và giả dược",
      tr: "Được can thiệp", ct: "Không can thiệp", won: "Trúng xổ số", lost: "Không trúng",
      before: "Trước", after: "Sau", tg: "Nhóm can thiệp", cg: "Nhóm so sánh", cf: "Nhóm can thiệp nếu không được can thiệp",
      score: "Điểm (biến chạy)", cutoff: "ngưỡng", outcome: "Kết quả", mean: "TB",
      unit: "Vùng được can thiệp", synth: "Đối chứng tổng hợp", donors: "Các vùng khác", plac: "giả dược", year: "Năm", policy: "chính sách",
      filled: "chấm đặc = được can thiệp, chấm rỗng = không",
      rf: "Dạng rút gọn (chênh theo xổ số)", fs: "Giai đoạn một (chênh tỷ lệ tham gia)", wald: "Wald = dạng rút gọn ÷ giai đoạn một",
      naiveAlso: "So sánh thô nhóm được và không được can thiệp",
      person: "Người", ability: "năng lực", y0: "kết quả nếu không can thiệp", y1: "kết quả nếu được can thiệp",
      seen: "quan sát được", treated: "được can thiệp", untreated: "không can thiệp", complier: "người tuân thủ", always: "luôn tham gia", never: "không bao giờ tham gia",
      region: "Vùng", gap: "chênh lệch",
      sess: "Buổi", lecture: "Bài giảng", paper: "Trình bày paper",
      pre: "Độ khớp trước chính sách (RMSE)",
      read: {
        naive: "Mỗi người tự chọn tham gia, và người năng lực cao tham gia nhiều hơn. Chênh lệch trung bình trộn tác động với chênh lệch năng lực. Rê chuột lên một chấm để xem cả hai kết quả tiềm năng của người đó.",
        rct: "Đồng xu quyết định ai được can thiệp, nên năng lực cân bằng về trung bình. Rút thăm lại: từng ước lượng dao động quanh tác động thật, không lệch hẳn sang một phía.",
        iv: "Xổ số chỉ làm thay đổi việc tham gia của người tuân thủ. Chia chênh lệch kết quả cho chênh lệch tỷ lệ tham gia cho ra tác động với người tuân thủ, còn so sánh thô vẫn lệch.",
        did: "Nhóm can thiệp xuất phát cao hơn. DID so sánh mức thay đổi chứ không so mức. Cách này đúng khi hai nhóm lẽ ra đi song song; tăng chênh lệch xu hướng để thấy ước lượng hấp thụ nó.",
        rd: "Can thiệp bật lên ở điểm 0. Người ngay trên và ngay dưới ngưỡng giống nhau, nên bước nhảy tại ngưỡng là tác động. Băng hẹp dùng ít người nên ước lượng nhiễu; băng rộng dựa nhiều hơn vào đường thẳng khớp.",
        scm: "Một vùng có chính sách. Tổ hợp có trọng số của các vùng khác bám theo vùng đó trước chính sách; khoảng cách sau đó là ước lượng. Các lần chạy giả dược trên các vùng khác (sai số trước chính sách không quá 3 lần vùng được can thiệp) cho thấy khoảng cách ngẫu nhiên lớn tới đâu."
      },
      need: {
        naive: "Cần: hai nhóm không khác gì ngoài can thiệp. Ở đây không thoả.",
        rct: "Cần: phân bổ ngẫu nhiên và không có lan toả.",
        iv: "Cần: xổ số làm đổi việc tham gia, chỉ tác động lên kết quả qua đó, và không ai làm ngược.",
        did: "Cần: xu hướng song song khi không có can thiệp.",
        rd: "Cần: không ai tự sắp xếp quanh ngưỡng; mọi thứ khác liên tục tại ngưỡng.",
        scm: "Cần: khớp tốt trước chính sách và vùng đó không gặp cú sốc nào khác."
      }
    }
  };
  var LINK = { naive: [2, null], rct: [3, "duflo-dupas-kremer-2011"], iv: [4, "angrist-1990"], did: [5, "card-krueger-1994"], rd: [6, "dell-lane-querubin-2018"], scm: [7, "abadie-diamond-hainmueller-2010"] };
  var PAPER = { "duflo-dupas-kremer-2011": "Duflo, Dupas & Kremer (2011)", "angrist-1990": "Angrist (1990)", "card-krueger-1994": "Card & Krueger (1994)", "dell-lane-querubin-2018": "Dell, Lane & Querubin (2018)", "abadie-diamond-hainmueller-2010": "Abadie, Diamond & Hainmueller (2010)" };
  var METHODS = ["naive", "rct", "iv", "did", "rd", "scm"];

  function lang() { return document.documentElement.getAttribute("data-lang") === "vi" ? "vi" : "en"; }
  function t(k) { return TX[lang()][k]; }
  function num(v, d) {
    var s = Math.abs(v).toFixed(d == null ? 1 : d);
    if (lang() === "vi") s = s.replace(".", ",");
    return (v < 0 && Number(s.replace(",", ".")) !== 0 ? "−" : "") + s;
  }
  function sgn(v) { return (v > 0.05 ? "+" : "") + num(v); }
  function el(tag, attrs, parent, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) if (attrs[k] != null) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, cls, parent, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }

  /* ---------- simulated people ---------- */
  function rng(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var x = Math.imul(seed ^ seed >>> 15, 1 | seed);
      x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x;
      return ((x ^ x >>> 14) >>> 0) / 4294967296;
    };
  }
  function gauss(r) { var u = r() || 1e-9, v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  var N = 300, R = rng(20261213), P = [];
  for (var i = 0; i < N; i++) {
    P.push({ i: i, a: gauss(R), e: gauss(R), u: gauss(R), w: gauss(R), e2: gauss(R), jx: R(), jy: R() });
  }
  P.forEach(function (p) { p.y0 = 50 + 6 * p.a + 4 * p.e; });
  var sortedA = P.map(function (p) { return p.a; }).sort(function (x, y) { return x - y; });
  function qa(q) { return sortedA[Math.max(0, Math.min(N - 1, Math.round(q * (N - 1))))]; }

  var S = { m: "naive", tau: 5, sel: 1, draw: 0, hist: [], comp: 0.5, delta: 0, bw: 1, view: "lv" };

  function coin(i, d) { var r = rng(i * 7919 + d * 104729 + 17); r(); return r() < 0.5; }
  function mean(arr) { var s = 0; arr.forEach(function (v) { s += v; }); return arr.length ? s / arr.length : NaN; }

  /* who is treated, and the estimate, for each design */
  function assign() {
    var m = S.m, tau = S.tau, out = { est: NaN, rows: null };
    P.forEach(function (p) { p.y1 = p.y0 + tau; p.z = null; p.type = null; p.g = null; });
    if (m === "naive") {
      P.forEach(function (p) { p.d = S.sel * p.a + p.u > 0.4; });
    } else if (m === "rct") {
      P.forEach(function (p) { p.d = coin(p.i, S.draw); });
    } else if (m === "iv") {
      var lo = qa((1 - S.comp) / 2), hi = qa(1 - (1 - S.comp) / 2);
      P.forEach(function (p) {
        p.z = coin(p.i, 99);
        p.type = p.a > hi ? "always" : p.a < lo ? "never" : "complier";
        p.d = p.type === "always" ? true : p.type === "never" ? false : p.z;
      });
    } else if (m === "did") {
      P.forEach(function (p) {
        p.g = p.a + 0.8 * p.u > 0.2;
        p.pre = p.y0;
        p.post = p.y0 + 6 + (p.g ? S.delta : 0) + 2.5 * p.e2 + (p.g ? tau : 0);
        p.d = p.g;
      });
    } else if (m === "rd") {
      P.forEach(function (p) { p.r = 0.9 * p.a + 0.4 * p.w; p.d = p.r >= 0; });
    }
    P.forEach(function (p) { p.yobs = p.d ? p.y1 : p.y0; });
    if (m === "naive" || m === "rct") {
      out.est = mean(P.filter(function (p) { return p.d; }).map(function (p) { return p.yobs; })) -
        mean(P.filter(function (p) { return !p.d; }).map(function (p) { return p.yobs; }));
    } else if (m === "iv") {
      var z1 = P.filter(function (p) { return p.z; }), z0 = P.filter(function (p) { return !p.z; });
      var rf = mean(z1.map(function (p) { return p.yobs; })) - mean(z0.map(function (p) { return p.yobs; }));
      var fs = mean(z1.map(function (p) { return p.d ? 1 : 0; })) - mean(z0.map(function (p) { return p.d ? 1 : 0; }));
      out.rf = rf; out.fs = fs; out.est = rf / fs;
      out.naive = mean(P.filter(function (p) { return p.d; }).map(function (p) { return p.yobs; })) -
        mean(P.filter(function (p) { return !p.d; }).map(function (p) { return p.yobs; }));
    } else if (m === "did") {
      var T = P.filter(function (p) { return p.g; }), C = P.filter(function (p) { return !p.g; });
      out.tp = mean(T.map(function (p) { return p.pre; })); out.ta = mean(T.map(function (p) { return p.post; }));
      out.cp = mean(C.map(function (p) { return p.pre; })); out.ca = mean(C.map(function (p) { return p.post; }));
      out.est = (out.ta - out.tp) - (out.ca - out.cp);
    } else if (m === "rd") {
      var L = P.filter(function (p) { return p.r < 0 && p.r > -S.bw; }), Rr = P.filter(function (p) { return p.r >= 0 && p.r < S.bw; });
      out.fl = linfit(L); out.fr = linfit(Rr);
      out.est = out.fr && out.fl ? out.fr.b0 - out.fl.b0 : NaN;
    } else if (m === "scm") {
      out.est = scmEst();
    }
    return out;
  }
  function linfit(arr) {
    if (arr.length < 3) return null;
    var mx = mean(arr.map(function (p) { return p.r; })), my = mean(arr.map(function (p) { return p.yobs; }));
    var sxy = 0, sxx = 0;
    arr.forEach(function (p) { sxy += (p.r - mx) * (p.yobs - my); sxx += (p.r - mx) * (p.r - mx); });
    var b1 = sxx > 0 ? sxy / sxx : 0;
    return { b1: b1, b0: my - b1 * mx, n: arr.length };
  }

  /* ---------- synthetic control: 21 regions, 1990 to 2010, policy in 2000 ---------- */
  var YR = 21, T0 = 10, J = 21, SC = (function () {
    var r = rng(1994), reg = [];
    for (var j = 0; j < J; j++) reg.push({ al: gauss(r), l1: gauss(r), l2: gauss(r), nz: [] });
    reg[0].al = 0.5 * reg[3].al + 0.3 * reg[7].al + 0.2 * reg[12].al;
    reg[0].l1 = 0.5 * reg[3].l1 + 0.3 * reg[7].l1 + 0.2 * reg[12].l1;
    reg[0].l2 = 0.5 * reg[3].l2 + 0.3 * reg[7].l2 + 0.2 * reg[12].l2;
    reg.forEach(function (g) {
      g.base = [];
      for (var k = 0; k < YR; k++) {
        g.base.push(50 + 4 * g.al + 8 * g.l1 * (k / 20) + 2.5 * g.l2 * Math.sin(k / 2.5) + 0.7 * gauss(r));
      }
    });
    return reg;
  })();
  function simplex(Xcols, y, pre) {
    var k = Xcols.length, w = [], it, j, tt, Lc = 0;
    for (j = 0; j < k; j++) { w.push(1 / k); for (tt = 0; tt < pre; tt++) Lc += Xcols[j][tt] * Xcols[j][tt]; }
    var step = 1 / Lc;
    for (it = 0; it < 3000; it++) {
      var res = [];
      for (tt = 0; tt < pre; tt++) { var f = 0; for (j = 0; j < k; j++) f += w[j] * Xcols[j][tt]; res.push(f - y[tt]); }
      var v = [];
      for (j = 0; j < k; j++) { var gsum = 0; for (tt = 0; tt < pre; tt++) gsum += res[tt] * Xcols[j][tt]; v.push(w[j] - step * gsum); }
      w = projSimplex(v);
    }
    return w;
  }
  function projSimplex(v) {
    var u = v.slice().sort(function (a, b) { return b - a; }), css = 0, rho = 0, th = 0;
    for (var i = 0; i < u.length; i++) { css += u[i]; var tt = (css - 1) / (i + 1); if (u[i] - tt > 0) { rho = i; th = tt; } }
    return v.map(function (x) { return Math.max(0, x - th); });
  }
  function synthFor(target, pool) {
    var w = simplex(pool.map(function (g) { return g.base; }), target.base, T0);
    var path = [];
    for (var k = 0; k < YR; k++) { var s = 0; pool.forEach(function (g, j) { s += w[j] * g.base[k]; }); path.push(s); }
    return { w: w, path: path };
  }
  var SYN = synthFor(SC[0], SC.slice(1));
  var PLACEBO = null;
  function placebos() {
    if (PLACEBO) return PLACEBO;
    PLACEBO = [];
    var lim = 3 * rmsePre();
    for (var j = 1; j < J; j++) {
      var pool = SC.filter(function (g, q) { return q !== 0 && q !== j; });
      var s = synthFor(SC[j], pool);
      var gp = SC[j].base.map(function (v, k) { return v - s.path[k]; }), e = 0;
      for (var k = 0; k < T0; k++) e += gp[k] * gp[k];
      if (Math.sqrt(e / T0) <= lim) PLACEBO.push(gp);
    }
    return PLACEBO;
  }
  function treatedPath() { return SC[0].base.map(function (v, k) { return k >= T0 ? v + S.tau * Math.min(1, (k - T0 + 1) / 3) : v; }); }
  function scmEst() {
    var tp = treatedPath(), g = [];
    for (var k = T0; k < YR; k++) g.push(tp[k] - SYN.path[k]);
    return mean(g.slice(3));
  }
  function rmsePre() {
    var s = 0; for (var k = 0; k < T0; k++) s += Math.pow(SC[0].base[k] - SYN.path[k], 2);
    return Math.sqrt(s / T0);
  }

  /* ---------- page parts ---------- */
  fig.innerHTML = "";
  var bar = h("div", "tl-bar", fig);
  var seg = h("div", "se-seg tl-seg", bar);
  seg.setAttribute("role", "group");
  var btns = {};
  METHODS.forEach(function (m) {
    var b = h("button", null, seg);
    b.type = "button"; b.dataset.m = m;
    b.addEventListener("click", function () { if (S.m !== m) { S.m = m; render(true); } });
    btns[m] = b;
  });
  var grid = h("div", "tl-grid", fig);
  var plot = h("div", "tl-plot", grid);
  var svg = el("svg", { class: "tl-svg", role: "img" }, plot);
  var gAxes = el("g", {}, svg), gLines = el("g", {}, svg), gDots = el("g", {}, svg), gTop = el("g", {}, svg);
  var side = h("div", "tl-side", grid);
  var readout = h("div", "tl-read", side);
  var gauge = h("div", "tl-gauge", side);
  var gsvg = el("svg", { class: "tl-gsvg" }, gauge);
  var ctrl = h("div", "tl-ctrl", side);
  var how = h("p", "tl-how", side);
  var need = h("p", "tl-need", side);
  var links = h("p", "tl-links", side);
  var tip = document.querySelector(".at-tip") || h("div", "at-tip", document.body);
  tip.hidden = true;

  /* one circle per person, one ghost per person for the "before" column of DID */
  var dots = P.map(function (p) {
    var c = el("circle", { r: 4, class: "tl-dot" }, gDots);
    c.addEventListener("mouseenter", function (ev) { showTip(p, ev); });
    c.addEventListener("mousemove", function (ev) { moveTip(ev); });
    c.addEventListener("mouseleave", function () { tip.hidden = true; });
    return c;
  });
  var ghosts = P.map(function () { return el("circle", { r: 4, class: "tl-dot tl-ghost" }, gDots); });

  function showTip(p, ev) {
    tip.innerHTML = "";
    var hd = h("div", "at-tip-h", tip); h("strong", null, hd, t("person") + " " + (p.i + 1));
    var lines = [];
    if (S.m === "scm") return;
    lines.push(t("ability") + " " + sgn(p.a));
    if (S.m === "iv") lines.push(t(p.type) + " · " + (p.z ? t("won") : t("lost")).toLowerCase());
    lines.push((p.d ? t("treated") : t("untreated")));
    if (S.m === "did") {
      lines.push(t("before") + ": " + num(p.pre) + " · " + t("after") + ": " + num(p.post));
    } else {
      lines.push(t("y0") + ": " + num(p.y0) + (p.d ? "" : " (" + t("seen") + ")"));
      lines.push(t("y1") + ": " + num(p.y1) + (p.d ? " (" + t("seen") + ")" : ""));
    }
    if (S.m === "rd") lines.push(t("score") + ": " + sgn(p.r));
    lines.forEach(function (l) { h("div", "at-tip-r", tip, l); });
    tip.hidden = false; moveTip(ev);
  }
  function moveTip(ev) {
    var x = ev.clientX + 14, y = ev.clientY + 14, w = tip.offsetWidth, hh = tip.offsetHeight;
    if (x + w > window.innerWidth - 8) x = ev.clientX - w - 14;
    if (y + hh > window.innerHeight - 8) y = ev.clientY - hh - 14;
    tip.style.left = x + "px"; tip.style.top = y + "px";
  }

  /* ---------- drawing ---------- */
  var W = 700, H = 420, M = { l: 54, r: 18, t: 30, b: 44 };
  function size() {
    W = Math.max(300, plot.clientWidth || 700);
    H = Math.round(Math.max(330, Math.min(470, W * 0.62)));
    M.l = W < 480 ? 40 : 54;
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("width", W); svg.setAttribute("height", H);
    var r = W < 480 ? 3 : 4;
    dots.concat(ghosts).forEach(function (c) { c.setAttribute("r", r); });
  }
  function sx(v, d0, d1) { return M.l + (v - d0) / (d1 - d0) * (W - M.l - M.r); }
  function sy(v, d0, d1) { return H - M.b - (v - d0) / (d1 - d0) * (H - M.t - M.b); }
  function clear(g) { while (g.firstChild) g.removeChild(g.firstChild); }
  function txt(g, x, y, s, o) {
    o = o || {};
    return el("text", { x: x, y: y, "text-anchor": o.a || "start", "font-size": o.fs || 12, fill: o.fill || MUT, "font-weight": o.fw || null, class: g === gTop ? "tl-t tl-halo" : "tl-t" }, g, s);
  }
  function place(c, x, y, fill, hollow, op) {
    c.style.transform = "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px)";
    c.setAttribute("fill", hollow ? "#faf9f5" : fill);
    c.setAttribute("stroke", fill);
    c.setAttribute("stroke-width", hollow ? 1.3 : 0.6);
    c.style.opacity = op;
    c.style.pointerEvents = op > 0.05 ? "" : "none";
  }
  function yAxis(d0, d1, label) {
    for (var v = Math.ceil(d0 / 10) * 10; v <= d1; v += 10) {
      var y = sy(v, d0, d1);
      el("line", { x1: M.l, x2: W - M.r, y1: y, y2: y, stroke: RULE }, gAxes);
      txt(gAxes, M.l - 6, y + 4, num(v, 0), { a: "end", fs: 11 });
    }
    txt(gAxes, M.l, M.t - 12, label, { fs: 12 });
  }
  function xAxisOutcome(d0, d1) {
    for (var v = Math.ceil(d0 / 10) * 10; v <= d1; v += 10) {
      var x = sx(v, d0, d1);
      el("line", { x1: x, x2: x, y1: M.t, y2: H - M.b, stroke: RULE }, gAxes);
      txt(gAxes, x, H - M.b + 16, num(v, 0), { a: "middle", fs: 11 });
    }
    txt(gAxes, W - M.r, H - 8, t("outcome") + " →", { a: "end", fs: 12 });
  }

  function drawRows(o) {
    /* naive, rct, iv: outcome on x, one band per group */
    var d0 = 20, d1 = 90, band = (H - M.t - M.b) / 2;
    xAxisOutcome(d0, d1);
    var iv = S.m === "iv";
    var rows = iv ? [[function (p) { return p.z; }, t("won"), CT], [function (p) { return !p.z; }, t("lost"), CC]]
      : [[function (p) { return p.d; }, t("tr"), CT], [function (p) { return !p.d; }, t("ct"), CC]];
    rows.forEach(function (row, k) {
      var y0 = M.t + k * band, members = P.filter(row[0]);
      txt(gLines, M.l + 4, y0 + 14, row[1] + " · " + members.length, { fill: row[2], fw: 500, fs: 12.5 });
      var mu = mean(members.map(function (p) { return p.yobs; }));
      var xm = sx(mu, d0, d1);
      el("line", { x1: xm, x2: xm, y1: y0 + 22, y2: y0 + band - 6, stroke: INK, "stroke-width": 2 }, gTop);
      txt(gTop, xm + 5, y0 + band - 10, t("mean") + " " + num(mu), { fill: INK, fs: 11.5 });
      members.forEach(function (p) {
        var x = sx(Math.max(d0, Math.min(d1, p.yobs)), d0, d1), y = y0 + 26 + p.jy * (band - 40);
        place(dots[p.i], x, y, row[2], iv && !p.d, 0.85);
      });
    });
    if (iv) txt(gLines, W - M.r, M.t - 12, t("filled"), { a: "end", fs: 11 });
    ghosts.forEach(function (c) { c.style.opacity = 0; c.style.pointerEvents = "none"; });
  }

  function drawDid(o) {
    var d0 = 20, d1 = 100, xb = M.l + (W - M.l - M.r) * 0.27, xa = M.l + (W - M.l - M.r) * 0.73, sp = (W - M.l - M.r) * 0.09;
    yAxis(d0, d1, t("outcome"));
    [[xb, t("before")], [xa, t("after")]].forEach(function (c) { txt(gAxes, c[0], H - M.b + 18, c[1], { a: "middle", fs: 12.5, fill: INK }); });
    P.forEach(function (p) {
      var col = p.g ? CT : CC, off = (p.g ? 0.5 : -1.5) * sp + p.jx * sp;
      place(ghosts[p.i], xb + off, sy(Math.max(d0, Math.min(d1, p.pre)), d0, d1), col, false, 0.45);
      place(dots[p.i], xa + off, sy(Math.max(d0, Math.min(d1, p.post)), d0, d1), col, false, 0.6);
    });
    var cT = xb + sp, cC = xb - sp, aT = xa + sp, aC = xa - sp;
    function seg2(x1, y1v, x2, y2v, col, dash, wdt) {
      el("line", { x1: x1, y1: sy(y1v, d0, d1), x2: x2, y2: sy(y2v, d0, d1), stroke: col, "stroke-width": wdt || 2.5, "stroke-dasharray": dash || null }, gTop);
    }
    seg2(cC, o.cp, aC, o.ca, CC);
    seg2(cT, o.tp, aT, o.ta, CT);
    var cf = o.tp + (o.ca - o.cp);
    seg2(cT, o.tp, aT, cf, INK, "5 4", 1.6);
    [[cC, o.cp, CC], [aC, o.ca, CC], [cT, o.tp, CT], [aT, o.ta, CT]].forEach(function (m) {
      el("circle", { cx: m[0], cy: sy(m[1], d0, d1), r: 5.5, fill: m[2], stroke: "#faf9f5", "stroke-width": 1.5 }, gTop);
    });
    el("line", { x1: aT + 14, x2: aT + 14, y1: sy(cf, d0, d1), y2: sy(o.ta, d0, d1), stroke: INK, "stroke-width": 1.4, "marker-end": null }, gTop);
    var lx = aT + 18, la = "start";
    if (lx + 70 > W - M.r) { lx = aT - sp - 10; la = "end"; }
    txt(gTop, lx, (sy(cf, d0, d1) + sy(o.ta, d0, d1)) / 2 + 4, "DID " + sgn(o.est), { fill: INK, fs: 12, fw: 500, a: la });
    var ky = M.t + 6, kx = M.l + 14;
    [[CT, t("tg")], [CC, t("cg")]].forEach(function (k, i) {
      el("circle", { cx: kx, cy: ky + i * 18, r: 5, fill: k[0] }, gTop);
      txt(gTop, kx + 10, ky + i * 18 + 4, k[1], { fs: 11.5, fill: INK });
    });
    el("line", { x1: kx - 6, x2: kx + 6, y1: ky + 36, y2: ky + 36, stroke: INK, "stroke-dasharray": "4 3", "stroke-width": 1.6 }, gTop);
    txt(gTop, kx + 10, ky + 40, t("cf"), { fs: 11.5, fill: INK });
  }

  function drawRd(o) {
    var x0 = -2.6, x1 = 2.6, d0 = 20, d1 = 100;
    yAxis(d0, d1, t("outcome"));
    for (var v = -2; v <= 2; v++) txt(gAxes, sx(v, x0, x1), H - M.b + 16, num(v, 0), { a: "middle", fs: 11 });
    txt(gAxes, W - M.r, H - 8, t("score") + " →", { a: "end", fs: 12 });
    var xc = sx(0, x0, x1);
    el("rect", { x: sx(-S.bw, x0, x1), y: M.t, width: sx(S.bw, x0, x1) - sx(-S.bw, x0, x1), height: H - M.t - M.b, fill: "#efe9db", opacity: 0.6 }, gAxes);
    el("line", { x1: xc, x2: xc, y1: M.t, y2: H - M.b, stroke: INK, "stroke-dasharray": "4 4" }, gAxes);
    txt(gAxes, xc + 5, M.t + 12, t("cutoff"), { fs: 11.5, fill: INK });
    P.forEach(function (p) {
      var inb = Math.abs(p.r) < S.bw;
      place(dots[p.i], sx(Math.max(x0, Math.min(x1, p.r)), x0, x1), sy(Math.max(d0, Math.min(d1, p.yobs)), d0, d1), p.d ? CT : CC, false, inb ? 0.85 : 0.18);
    });
    ghosts.forEach(function (c) { c.style.opacity = 0; c.style.pointerEvents = "none"; });
    [[o.fl, -S.bw, 0, CC], [o.fr, 0, S.bw, CT]].forEach(function (f) {
      if (!f[0]) return;
      el("line", { x1: sx(f[1], x0, x1), x2: sx(f[2], x0, x1), y1: sy(f[0].b0 + f[0].b1 * f[1], d0, d1), y2: sy(f[0].b0 + f[0].b1 * f[2], d0, d1), stroke: f[3], "stroke-width": 3 }, gTop);
    });
    if (o.fl && o.fr) {
      el("line", { x1: xc + 8, x2: xc + 8, y1: sy(o.fl.b0, d0, d1), y2: sy(o.fr.b0, d0, d1), stroke: INK, "stroke-width": 1.6 }, gTop);
      txt(gTop, xc + 12, (sy(o.fl.b0, d0, d1) + sy(o.fr.b0, d0, d1)) / 2 + 4, t("gap") + " " + sgn(o.est), { fill: INK, fs: 12, fw: 500 });
    }
  }

  function drawScm() {
    dots.concat(ghosts).forEach(function (c) { c.style.opacity = 0; c.style.pointerEvents = "none"; });
    var tp = treatedPath(), x0 = 0, x1 = YR - 1;
    var xs = function (k) { return sx(k, x0, x1); };
    for (var k = 0; k < YR; k += 5) txt(gAxes, xs(k), H - M.b + 16, String(1990 + k), { a: "middle", fs: 11 });
    var xp = xs(T0 - 0.5);
    if (S.view === "lv") {
      var lo = 30, hi = 75;
      SC.forEach(function (g) { g.base.forEach(function (v) { lo = Math.min(lo, v); hi = Math.max(hi, v); }); });
      tp.forEach(function (v) { hi = Math.max(hi, v); });
      var d0 = Math.floor(lo / 10) * 10, d1 = Math.ceil(hi / 10) * 10;
      yAxis(d0, d1, t("outcome"));
      SC.slice(1).forEach(function (g) { path(g.base, d0, d1, "#c9c4b6", 1, null); });
      path(SYN.path, d0, d1, CC, 2.5, "6 4");
      path(tp, d0, d1, CT, 3, null);
      key([[CT, t("unit"), null], [CC, t("synth"), "6 4"], ["#c9c4b6", t("donors"), null]]);
    } else {
      var pl = placebos(), m = 0;
      pl.forEach(function (g) { g.forEach(function (v) { m = Math.max(m, Math.abs(v)); }); });
      tp.forEach(function (v, k) { m = Math.max(m, Math.abs(v - SYN.path[k])); });
      var stp = m > 12 ? 5 : m > 6 ? 3 : 2;
      m = Math.ceil(m / stp) * stp;
      for (var v = -m; v <= m; v += stp) {
        el("line", { x1: M.l, x2: W - M.r, y1: sy(v, -m, m), y2: sy(v, -m, m), stroke: RULE }, gAxes);
        txt(gAxes, M.l - 6, sy(v, -m, m) + 4, num(v, 0), { a: "end", fs: 11 });
      }
      txt(gAxes, M.l, M.t - 12, t("gap") + " = " + t("outcome").toLowerCase() + " − " + t("synth").toLowerCase(), { fs: 12 });
      el("line", { x1: M.l, x2: W - M.r, y1: sy(0, -m, m), y2: sy(0, -m, m), stroke: INK }, gAxes);
      pl.forEach(function (g) { path(g, -m, m, "#c9c4b6", 1, null); });
      path(tp.map(function (v, k) { return v - SYN.path[k]; }), -m, m, CT, 3, null);
      key([[CT, t("unit"), null], ["#c9c4b6", t("donors") + " (" + t("plac") + ")", null]]);
    }
    el("line", { x1: xp, x2: xp, y1: M.t, y2: H - M.b, stroke: INK, "stroke-dasharray": "4 4" }, gAxes);
    txt(gAxes, xp + 5, H - M.b - 6, t("policy") + " 2000", { fs: 11.5, fill: INK });
    function path(arr, d0, d1, col, wd, dash) {
      var dstr = arr.map(function (v, k) { return (k ? "L" : "M") + xs(k).toFixed(1) + "," + sy(v, d0, d1).toFixed(1); }).join("");
      el("path", { d: dstr, fill: "none", stroke: col, "stroke-width": wd, "stroke-dasharray": dash, class: "tl-path" }, gLines);
    }
    function key(items) {
      items.forEach(function (it, i) {
        var y = M.t + 4 + i * 18, x = M.l + 12;
        el("line", { x1: x, x2: x + 18, y1: y, y2: y, stroke: it[0], "stroke-width": 3, "stroke-dasharray": it[2] }, gTop);
        txt(gTop, x + 24, y + 4, it[1], { fs: 11.5, fill: INK });
      });
    }
  }

  /* ---------- side panel ---------- */
  function slider(label, min, max, step, val, fmt, on) {
    var wrap = h("label", "tl-sl", ctrl);
    var top = h("span", "tl-sl-l", wrap);
    h("span", null, top, label);
    var out = h("span", "tl-sl-v", top, fmt(val));
    var inp = h("input", null, wrap);
    inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = val;
    inp.addEventListener("input", function () { var v = Number(inp.value); out.textContent = fmt(v); on(v); });
    return inp;
  }
  function side_(o) {
    readout.innerHTML = "";
    var bias = o.est - S.tau;
    [[t("est"), num(o.est), INK], [t("truth"), num(S.tau), MUT], [t("bias"), sgn(bias), Math.abs(bias) > 0.75 ? "#b5452a" : MUT]].forEach(function (r) {
      var d = h("div", "tl-num", readout);
      h("span", "tl-num-l", d, r[0]);
      var v = h("span", "tl-num-v", d, r[1]); v.style.color = r[2];
    });
    /* gauge: truth tick and estimate dot on one scale */
    clear(gsvg);
    var gw = Math.max(180, gauge.clientWidth || 260), lo = Math.min(-2, o.est - 1, S.tau - 1), hi = Math.max(12, o.est + 1, S.tau + 1);
    gsvg.setAttribute("viewBox", "0 0 " + gw + " 34"); gsvg.setAttribute("height", 34);
    var gx = function (v) { return 6 + (v - lo) / (hi - lo) * (gw - 12); };
    el("line", { x1: gx(lo), x2: gx(hi), y1: 14, y2: 14, stroke: RULE, "stroke-width": 2 }, gsvg);
    el("line", { x1: gx(0), x2: gx(0), y1: 8, y2: 20, stroke: RULE }, gsvg);
    txt(gsvg, gx(0), 31, "0", { a: "middle", fs: 10 });
    el("line", { x1: gx(S.tau), x2: gx(S.tau), y1: 4, y2: 24, stroke: MUT, "stroke-width": 2 }, gsvg);
    el("line", { x1: gx(S.tau), x2: gx(o.est), y1: 14, y2: 14, stroke: Math.abs(bias) > 0.75 ? "#b5452a" : INK, "stroke-width": 2 }, gsvg);
    el("circle", { cx: gx(o.est), cy: 14, r: 5.5, fill: INK, class: "tl-gdot" }, gsvg);
    if (S.m === "iv") {
      var ex = h("div", "tl-extra", readout);
      [[t("rf"), num(o.rf)], [t("fs"), num(o.fs * 100, 0) + "%"], [t("wald"), num(o.est)], [t("naiveAlso"), num(o.naive)]].forEach(function (r) {
        var d = h("div", null, ex); h("span", null, d, r[0] + ": "); h("strong", null, d, r[1]);
      });
    }
    if (S.m === "scm") {
      var e2 = h("div", "tl-extra", readout);
      var d2 = h("div", null, e2); h("span", null, d2, t("pre") + ": "); h("strong", null, d2, num(rmsePre(), 2));
    }
  }
  function controls() {
    ctrl.innerHTML = "";
    slider(t("tau"), 0, 10, 0.5, S.tau, function (v) { return num(v); }, function (v) { S.tau = v; S.hist = []; render(false); });
    if (S.m === "naive") slider(t("sel"), 0, 2, 0.1, S.sel, function (v) { return num(v); }, function (v) { S.sel = v; render(false); });
    if (S.m === "iv") slider(t("comp"), 0.2, 0.9, 0.05, S.comp, function (v) { return num(v * 100, 0) + "%"; }, function (v) { S.comp = v; render(false); });
    if (S.m === "did") slider(t("delta"), 0, 6, 0.5, S.delta, function (v) { return num(v); }, function (v) { S.delta = v; render(false); });
    if (S.m === "rd") slider(t("bw"), 0.2, 2.6, 0.1, S.bw, function (v) { return "±" + num(v); }, function (v) { S.bw = v; render(false); });
    if (S.m === "rct") {
      var row = h("div", "tl-row", ctrl);
      var b = h("button", "se-btn", row, t("draw"));
      b.type = "button";
      var n = h("span", "small", row, S.hist.length ? S.hist.length + " " + t("draws") : "");
      b.addEventListener("click", function () { S.draw++; render(false); n.textContent = S.hist.length + " " + t("draws"); });
      var hw = h("div", "tl-hist", ctrl);
      h("p", "small", hw, t("hist"));
      var hs = el("svg", { class: "tl-hsvg", height: 46 }, hw);
      drawHist(hs);
      ctrl._hist = hs;
    }
    if (S.m === "scm") {
      var row2 = h("div", "tl-row", ctrl);
      h("span", "small", row2, t("view") + " ");
      var sg = h("div", "se-seg", row2);
      ["lv", "gp"].forEach(function (v) {
        var b2 = h("button", null, sg, t(v)); b2.type = "button";
        b2.setAttribute("aria-pressed", String(S.view === v));
        b2.addEventListener("click", function () { S.view = v; render(false); controls(); });
      });
    }
  }
  function drawHist(hs) {
    clear(hs);
    var gw = Math.max(180, hs.parentNode.clientWidth || 260), lo = S.tau - 4, hi = S.tau + 4;
    hs.setAttribute("viewBox", "0 0 " + gw + " 46");
    var gx = function (v) { return 6 + (Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo) * (gw - 12); };
    el("line", { x1: 6, x2: gw - 6, y1: 38, y2: 38, stroke: RULE }, hs);
    el("line", { x1: gx(S.tau), x2: gx(S.tau), y1: 4, y2: 42, stroke: MUT, "stroke-width": 2 }, hs);
    var stack = {};
    S.hist.forEach(function (v) {
      var b = Math.round((v - lo) / 0.4), c = stack[b] = (stack[b] || 0) + 1;
      el("circle", { cx: gx(lo + b * 0.4), cy: 34 - (c - 1) * 6, r: 2.6, fill: INK, opacity: 0.75 }, hs);
    });
  }
  function texts() {
    METHODS.forEach(function (m) { btns[m].textContent = TX[lang()][m]; btns[m].setAttribute("aria-pressed", String(S.m === m)); });
    how.textContent = t("read")[S.m];
    need.textContent = t("need")[S.m];
    links.innerHTML = "";
    var L = LINK[S.m], lg = lang();
    var a1 = h("a", null, links, t("lecture") + ": " + t("sess") + " " + L[0] + " →");
    a1.href = "teaching/lectures/buoi-0" + L[0] + ".html?lang=" + lg;
    if (L[1]) {
      links.appendChild(document.createTextNode("  ·  "));
      var a2 = h("a", null, links, t("paper") + ": " + PAPER[L[1]] + " →");
      a2.href = "teaching/papers/" + L[1] + (lg === "en" ? "-en" : "") + ".html";
    }
    svg.setAttribute("aria-label", TX[lang()][S.m]);
  }

  var last = null;
  function render(full) {
    size();
    var o = assign();
    if (S.m === "rct" && (!S.hist.length || S.hist._d !== S.draw)) { S.hist.push(o.est); S.hist._d = S.draw; }
    clear(gAxes); clear(gLines); clear(gTop);
    if (S.m === "naive" || S.m === "rct" || S.m === "iv") drawRows(o);
    else if (S.m === "did") drawDid(o);
    else if (S.m === "rd") drawRd(o);
    else drawScm();
    if (full) { controls(); }
    else if (S.m === "rct" && ctrl._hist) drawHist(ctrl._hist);
    texts();
    side_(o);
    last = o;
  }

  fig.classList.toggle("tl-still", reduce);
  render(true);
  document.addEventListener("langchange", function () { render(true); });
  var rw = null;
  window.addEventListener("resize", function () { clearTimeout(rw); rw = setTimeout(function () { fig.classList.add("tl-still"); render(true); setTimeout(function () { if (!reduce) fig.classList.remove("tl-still"); }, 50); }, 150); });
})();
