/* Teaching page: "one group of students, seven ways to compare them" (div.tl-lab on teaching.html).
   One story for every design: a tutoring program adds tau points (set by the reader) to each
   student's test score. 300 simulated students, prior ability a, score without the program
   Y0 = 50 + 6a + 4e. Each design decides who gets the program and compares students in its own way;
   the dots glide between layouts. The side panel names the design, tells its story, shows the
   estimate against the truth, says in plain words what the numbers mean (computed from them) and
   what each control does. Plain SVG, no library. Text in TX (en, vi); redraws on langchange. */
(function () {
  "use strict";
  var fig = document.querySelector(".tl-lab");
  if (!fig) return;
  var NS = "http://www.w3.org/2000/svg";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var CT = "#d9632e", CC = "#2a6fc0", INK = "#23272b", MUT = "#6b6f72", RULE = "#e4e1d8", RED = "#b5452a";
  var METHODS = ["naive", "rct", "iv", "did", "rd", "psm", "scm"];

  /* number format of the reader's language */
  function lang() { return document.documentElement.getAttribute("data-lang") === "vi" ? "vi" : "en"; }
  function num(v, d) {
    if (!isFinite(v)) return "–";
    var s = Math.abs(v).toFixed(d == null ? 1 : d);
    var parts = s.split("."), a = parts[0], b = parts[1];
    a = a.replace(/\B(?=(\d{3})+(?!\d))/g, lang() === "vi" ? "." : ",");
    s = a + (b ? (lang() === "vi" ? "," : ".") + b : "");
    return (v < 0 && Number(Math.abs(v).toFixed(d == null ? 1 : d)) !== 0 ? "−" : "") + s;
  }
  function sgn(v) { return (v > 0.05 ? "+" : "") + num(v); }
  function pct(v) { return num(v * 100, 0) + "%"; }

  var TX = window.TL_TEXT ? window.TL_TEXT(num, sgn) : null;
  if (!TX) return;
  var LINK = { naive: [2, null], rct: [3, "duflo-dupas-kremer-2011"], iv: [4, "angrist-1990"], did: [5, "card-krueger-1994"], rd: [6, "dell-lane-querubin-2018"], psm: [7, null], scm: [7, "abadie-diamond-hainmueller-2010"] };
  var PAPER = { "duflo-dupas-kremer-2011": "Duflo, Dupas & Kremer (2011)", "angrist-1990": "Angrist (1990)", "card-krueger-1994": "Card & Krueger (1994)", "dell-lane-querubin-2018": "Dell, Lane & Querubin (2018)", "abadie-diamond-hainmueller-2010": "Abadie, Diamond & Hainmueller (2010)" };
  function t(k) { return TX[lang()][k]; }
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return o[k]; }); }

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

  /* ---------- simulated students ---------- */
  function rng(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var x = Math.imul(seed ^ seed >>> 15, 1 | seed);
      x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x;
      return ((x ^ x >>> 14) >>> 0) / 4294967296;
    };
  }
  function gauss(r) { var u = r() || 1e-9, v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  var N = 300, R = rng(20261213), R2 = rng(77), P = [];
  for (var i = 0; i < N; i++) P.push({ i: i, a: gauss(R), e: gauss(R), u: gauss(R), w: gauss(R), e2: gauss(R), jx: R(), jy: R() });
  P.forEach(function (p) { p.mo = gauss(R2); p.y0 = 50 + 6 * p.a + 4 * p.e; });
  var sortedA = P.map(function (p) { return p.a; }).sort(function (x, y) { return x - y; });
  function qa(q) { return sortedA[Math.max(0, Math.min(N - 1, Math.round(q * (N - 1))))]; }

  var S = { m: "naive", tau: 5, sel: 1, draw: 0, hist: [], comp: 0.5, delta: 0, bw: 1, hid: 0, view: "lv", nrun: 200, busy: false };

  function coin(i, d) { var r = rng(i * 7919 + d * 104729 + 17); r(); return r() < 0.5; }
  function mean(arr) { var s = 0; arr.forEach(function (v) { s += v; }); return arr.length ? s / arr.length : NaN; }
  function gapBy(f, key) {
    var a = P.filter(f), b = P.filter(function (p) { return !f(p); });
    return mean(a.map(function (p) { return p[key]; })) - mean(b.map(function (p) { return p[key]; }));
  }
  function avg(f, key) { return mean(P.filter(f).map(function (p) { return +p[key]; })); }

  /* propensity score: logit of joining on prior ability (the only measured trait) */
  function logit() {
    var b0 = 0, b1 = 0;
    for (var it = 0; it < 30; it++) {
      var g0 = 0, g1 = 0, h00 = 0, h01 = 0, h11 = 0;
      P.forEach(function (p) {
        var q = 1 / (1 + Math.exp(-(b0 + b1 * p.a))), y = p.d ? 1 : 0, w = q * (1 - q);
        g0 += y - q; g1 += (y - q) * p.a; h00 += w; h01 += w * p.a; h11 += w * p.a * p.a;
      });
      var det = h00 * h11 - h01 * h01; if (Math.abs(det) < 1e-9) break;
      b0 += (h11 * g0 - h01 * g1) / det; b1 += (-h01 * g0 + h00 * g1) / det;
    }
    P.forEach(function (p) { p.ps = 1 / (1 + Math.exp(-(b0 + b1 * p.a))); });
  }

  /* who gets the program, and the estimate, for each design */
  function assign() {
    var m = S.m, tau = S.tau, o = { tau: tau };
    P.forEach(function (p) {
      p.Y0 = m === "psm" ? p.y0 + 4 * S.hid * p.mo : p.y0;
      p.y1 = p.Y0 + tau; p.z = null; p.type = null; p.g = null; p.match = null; p.used = false;
    });
    if (m === "naive") P.forEach(function (p) { p.d = S.sel * p.a + p.u > 0.4; });
    else if (m === "rct") P.forEach(function (p) { p.d = coin(p.i, S.draw); });
    else if (m === "iv") {
      var lo = qa((1 - S.comp) / 2), hi = qa(1 - (1 - S.comp) / 2);
      P.forEach(function (p) {
        p.z = coin(p.i, 99);
        p.type = p.a > hi ? "always" : p.a < lo ? "never" : "complier";
        p.d = p.type === "always" ? true : p.type === "never" ? false : p.z;
      });
    } else if (m === "did") {
      P.forEach(function (p) {
        p.g = p.a + 0.8 * p.u > 0.2;
        p.pre = p.Y0;
        p.post = p.Y0 + 6 + (p.g ? S.delta : 0) + 2.5 * p.e2 + (p.g ? tau : 0);
        p.d = p.g;
      });
    } else if (m === "rd") P.forEach(function (p) { p.r = 0.9 * p.a + 0.4 * p.w; p.d = p.r >= 0; });
    else if (m === "psm") P.forEach(function (p) { p.d = p.a + S.hid * p.mo + 0.8 * p.u > 0.3; });
    P.forEach(function (p) { p.yobs = p.d ? p.y1 : p.Y0; });
    var isD = function (p) { return p.d; };
    if (m === "naive" || m === "rct") {
      o.est = gapBy(isD, "yobs");
      o.aT = avg(isD, "a"); o.aC = avg(function (p) { return !p.d; }, "a");
    } else if (m === "iv") {
      var isZ = function (p) { return p.z; };
      o.rf = gapBy(isZ, "yobs");
      o.fs = avg(isZ, "d") - avg(function (p) { return !p.z; }, "d");
      o.est = o.rf / o.fs; o.naive = gapBy(isD, "yobs");
    } else if (m === "did") {
      var isG = function (p) { return p.g; }, notG = function (p) { return !p.g; };
      o.tp = avg(isG, "pre"); o.ta = avg(isG, "post"); o.cp = avg(notG, "pre"); o.ca = avg(notG, "post");
      o.est = (o.ta - o.tp) - (o.ca - o.cp); o.delta = S.delta;
    } else if (m === "rd") {
      var L = P.filter(function (p) { return p.r < 0 && p.r > -S.bw; }), Rr = P.filter(function (p) { return p.r >= 0 && p.r < S.bw; });
      o.fl = linfit(L); o.fr = linfit(Rr);
      o.est = o.fr && o.fl ? o.fr.b0 - o.fl.b0 : NaN;
      o.yl = o.fl ? o.fl.b0 : NaN; o.yr = o.fr ? o.fr.b0 : NaN; o.nb = L.length + Rr.length;
    } else if (m === "psm") {
      logit();
      var C = P.filter(function (p) { return !p.d; }), gaps = [], am = [];
      P.forEach(function (p) {
        if (!p.d) return;
        var near = C.slice().sort(function (x, y) { return Math.abs(x.ps - p.ps) - Math.abs(y.ps - p.ps); }).slice(0, 5);
        p.match = near[0];
        near.forEach(function (c) { c.used = true; });
        gaps.push(p.yobs - mean(near.map(function (c) { return c.yobs; }))); am.push(mean(near.map(function (c) { return c.a; })));
      });
      o.est = mean(gaps); o.naive = gapBy(isD, "yobs"); o.aT = avg(isD, "a"); o.aM = mean(am); o.hid = S.hid;
    } else if (m === "scm") {
      o.est = scmEst(); o.rmse = rmsePre();
      var pl = placebos(), k = 0;
      pl.forEach(function (g) { if (Math.abs(mean(g.slice(T0 + 3))) >= Math.abs(o.est)) k++; });
      o.k = k; o.m = pl.length;
    }
    o.bias = o.est - tau;
    return o;
  }
  function linfit(arr) {
    if (arr.length < 3) return null;
    var mx = mean(arr.map(function (p) { return p.r; })), my = mean(arr.map(function (p) { return p.yobs; }));
    var sxy = 0, sxx = 0;
    arr.forEach(function (p) { sxy += (p.r - mx) * (p.yobs - my); sxx += (p.r - mx) * (p.r - mx); });
    var b1 = sxx > 0 ? sxy / sxx : 0;
    return { b1: b1, b0: my - b1 * mx, n: arr.length };
  }
  /* one RCT draw, fast, without touching the dots */
  function rctOnce(d) {
    var s1 = 0, n1 = 0, s0 = 0, n0 = 0;
    for (var q = 0; q < N; q++) { var p = P[q]; if (coin(q, d)) { s1 += p.y0 + S.tau; n1++; } else { s0 += p.y0; n0++; } }
    return s1 / n1 - s0 / n0;
  }

  /* ---------- synthetic control: 21 provinces, 1990 to 2010, program from 2000 ---------- */
  var YR = 21, T0 = 10, J = 21, SC = (function () {
    var r = rng(1994), reg = [];
    for (var j = 0; j < J; j++) reg.push({ al: gauss(r), l1: gauss(r), l2: gauss(r) });
    ["al", "l1", "l2"].forEach(function (k) { reg[0][k] = 0.5 * reg[3][k] + 0.3 * reg[7][k] + 0.2 * reg[12][k]; });
    reg.forEach(function (g) {
      g.base = [];
      for (var k = 0; k < YR; k++) g.base.push(50 + 4 * g.al + 8 * g.l1 * (k / 20) + 2.5 * g.l2 * Math.sin(k / 2.5) + 0.7 * gauss(r));
    });
    return reg;
  })();
  function projSimplex(v) {
    var u = v.slice().sort(function (a, b) { return b - a; }), css = 0, th = 0;
    for (var q = 0; q < u.length; q++) { css += u[q]; var tt = (css - 1) / (q + 1); if (u[q] - tt > 0) th = tt; }
    return v.map(function (x) { return Math.max(0, x - th); });
  }
  function synthFor(target, pool) {
    var k = pool.length, w = [], j, tt, Lc = 0, X = pool.map(function (g) { return g.base; }), y = target.base;
    for (j = 0; j < k; j++) { w.push(1 / k); for (tt = 0; tt < T0; tt++) Lc += X[j][tt] * X[j][tt]; }
    for (var it = 0; it < 3000; it++) {
      var res = [];
      for (tt = 0; tt < T0; tt++) { var f = 0; for (j = 0; j < k; j++) f += w[j] * X[j][tt]; res.push(f - y[tt]); }
      var v = [];
      for (j = 0; j < k; j++) { var gs = 0; for (tt = 0; tt < T0; tt++) gs += res[tt] * X[j][tt]; v.push(w[j] - gs / Lc); }
      w = projSimplex(v);
    }
    var path = [];
    for (var yy = 0; yy < YR; yy++) { var s = 0; for (j = 0; j < k; j++) s += w[j] * X[j][yy]; path.push(s); }
    return { w: w, path: path };
  }
  var SYN = synthFor(SC[0], SC.slice(1)), PLACEBO = null;
  function rmsePre() { var s = 0; for (var k = 0; k < T0; k++) s += Math.pow(SC[0].base[k] - SYN.path[k], 2); return Math.sqrt(s / T0); }
  function placebos() {
    if (PLACEBO) return PLACEBO;
    PLACEBO = [];
    var lim = 3 * rmsePre();
    for (var j = 1; j < J; j++) {
      var s = synthFor(SC[j], SC.filter(function (g, q) { return q !== 0 && q !== j; }));
      var gp = SC[j].base.map(function (v, k) { return v - s.path[k]; }), e = 0;
      for (var k = 0; k < T0; k++) e += gp[k] * gp[k];
      if (Math.sqrt(e / T0) <= lim) PLACEBO.push(gp);
    }
    return PLACEBO;
  }
  function treatedPath() { return SC[0].base.map(function (v, k) { return k >= T0 ? v + S.tau * Math.min(1, (k - T0 + 1) / 3) : v; }); }
  function scmEst() { var tp = treatedPath(), g = []; for (var k = T0 + 3; k < YR; k++) g.push(tp[k] - SYN.path[k]); return mean(g); }

  /* ---------- page parts ---------- */
  fig.innerHTML = "";
  var seg = h("div", "se-seg tl-seg", h("div", "tl-bar", fig));
  seg.setAttribute("role", "group");
  var btns = {};
  METHODS.forEach(function (m) {
    var b = h("button", null, seg); b.type = "button";
    b.addEventListener("click", function () { if (S.m !== m && !S.busy) { S.m = m; render(true); } });
    btns[m] = b;
  });
  var grid = h("div", "tl-grid", fig);
  var plot = h("div", "tl-plot", grid);
  var svg = el("svg", { class: "tl-svg", role: "img" }, plot);
  var gAxes = el("g", {}, svg), gLines = el("g", {}, svg), gDots = el("g", {}, svg), gTop = el("g", {}, svg);
  var side = h("div", "tl-side", grid);
  var nameEl = h("h3", "tl-name", side);
  var storyEl = h("p", "tl-story", side);
  var howEl = h("p", "tl-method", side);
  var readout = h("div", "tl-read", side);
  var gauge = h("div", "tl-gauge", side);
  var gsvg = el("svg", { class: "tl-gsvg" }, gauge);
  var verdict = h("p", "tl-verdict", side);
  var interp = h("p", "tl-interp", side);
  var extra = h("div", "tl-extra", side);
  var below = h("div", "tl-below", grid);
  var ctrl = h("div", "tl-ctrl", below);
  var foot = h("div", "tl-foot", below);
  var need = h("p", "tl-need", foot);
  var links = h("p", "tl-links", foot);
  var tip = document.querySelector(".at-tip") || h("div", "at-tip", document.body);
  tip.hidden = true;

  var dots = P.map(function (p) {
    var c = el("circle", { r: 4, class: "tl-dot" }, gDots);
    c.addEventListener("mouseenter", function (ev) { showTip(p, ev); });
    c.addEventListener("mousemove", moveTip);
    c.addEventListener("mouseleave", function () { tip.hidden = true; });
    return c;
  });
  var ghosts = P.map(function () { return el("circle", { r: 4, class: "tl-dot tl-ghost" }, gDots); });

  function showTip(p, ev) {
    if (S.m === "scm") return;
    tip.innerHTML = "";
    h("strong", null, h("div", "at-tip-h", tip), t("student") + " " + (p.i + 1));
    var L = [t("ability") + " " + sgn(p.a)];
    if (S.m === "psm") L.push(t("motiv") + " " + sgn(p.mo), t("ps").split(" (")[0] + ": " + pct(p.ps));
    if (S.m === "iv") L.push(t(p.type) + " · " + (p.z ? t("won") : t("lost")).toLowerCase());
    L.push(p.d ? t("inT") : t("outT"));
    if (S.m === "did") L.push(t("before") + ": " + num(p.pre) + " · " + t("after") + ": " + num(p.post));
    else {
      L.push(t("y0") + ": " + num(p.Y0) + (p.d ? "" : " (" + t("seen") + ")"));
      L.push(t("y1") + ": " + num(p.y1) + (p.d ? " (" + t("seen") + ")" : ""));
    }
    if (S.m === "rd") L.push(t("score") + ": " + sgn(p.r));
    L.forEach(function (l) { h("div", "at-tip-r", tip, l); });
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
    H = Math.round(Math.max(340, Math.min(480, W * 0.64)));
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
  function hide(list) { list.forEach(function (c) { c.style.opacity = 0; c.style.pointerEvents = "none"; }); }
  function yAxis(d0, d1, label, step) {
    step = step || 10;
    for (var v = Math.ceil(d0 / step) * step; v <= d1; v += step) {
      var y = sy(v, d0, d1);
      el("line", { x1: M.l, x2: W - M.r, y1: y, y2: y, stroke: RULE }, gAxes);
      txt(gAxes, M.l - 6, y + 4, num(v, 0), { a: "end", fs: 11 });
    }
    txt(gAxes, M.l, M.t - 12, label, { fs: 12 });
  }
  function seg2(x1, y1, x2, y2, col, dash, wd) { el("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: col, "stroke-width": wd || 2.5, "stroke-dasharray": dash || null }, gTop); }

  function drawRows() {
    /* simple comparison, RCT, IV: score on x, one band per group */
    var d0 = 20, d1 = 90, band = (H - M.t - M.b) / 2, iv = S.m === "iv";
    for (var v = 20; v <= 90; v += 10) {
      var x = sx(v, d0, d1);
      el("line", { x1: x, x2: x, y1: M.t, y2: H - M.b, stroke: RULE }, gAxes);
      txt(gAxes, x, H - M.b + 16, num(v, 0), { a: "middle", fs: 11 });
    }
    txt(gAxes, W - M.r, H - 8, t("outcome") + " →", { a: "end", fs: 12 });
    var rows = iv ? [[function (p) { return p.z; }, t("won"), CT], [function (p) { return !p.z; }, t("lost"), CC]]
      : [[function (p) { return p.d; }, t("inP"), CT], [function (p) { return !p.d; }, t("outP"), CC]];
    rows.forEach(function (row, k) {
      var y0 = M.t + k * band, mem = P.filter(row[0]), mu = mean(mem.map(function (p) { return p.yobs; })), xm = sx(mu, d0, d1);
      txt(gTop, M.l + 4, y0 + 14, row[1] + " · " + mem.length, { fill: row[2], fw: 500, fs: 12.5 });
      seg2(xm, y0 + 22, xm, y0 + band - 6, INK, null, 2);
      txt(gTop, xm + 5, y0 + band - 10, t("mean") + " " + num(mu), { fill: INK, fs: 11.5 });
      mem.forEach(function (p) { place(dots[p.i], sx(Math.max(d0, Math.min(d1, p.yobs)), d0, d1), y0 + 26 + p.jy * (band - 40), row[2], iv && !p.d, 0.85); });
    });
    if (iv) txt(gLines, W - M.r, M.t - 12, t("filled"), { a: "end", fs: 11 });
    hide(ghosts);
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
    var Y = function (v) { return sy(v, d0, d1); }, cT = xb + sp, cC = xb - sp, aT = xa + sp, aC = xa - sp, cf = o.tp + (o.ca - o.cp);
    seg2(cC, Y(o.cp), aC, Y(o.ca), CC); seg2(cT, Y(o.tp), aT, Y(o.ta), CT); seg2(cT, Y(o.tp), aT, Y(cf), INK, "5 4", 1.6);
    [[cC, o.cp, CC], [aC, o.ca, CC], [cT, o.tp, CT], [aT, o.ta, CT]].forEach(function (m) {
      el("circle", { cx: m[0], cy: Y(m[1]), r: 5.5, fill: m[2], stroke: "#faf9f5", "stroke-width": 1.5 }, gTop);
    });
    seg2(aT + 14, Y(cf), aT + 14, Y(o.ta), INK, null, 1.4);
    var lx = aT + 18, la = "start";
    if (lx + 70 > W - M.r) { lx = aT - sp - 10; la = "end"; }
    txt(gTop, lx, (Y(cf) + Y(o.ta)) / 2 + 4, "DID " + sgn(o.est), { fill: INK, fs: 12, fw: 500, a: la });
    var ky = M.t + 6, kx = M.l + 14;
    [[CT, t("tg")], [CC, t("cg")]].forEach(function (k, q) {
      el("circle", { cx: kx, cy: ky + q * 18, r: 5, fill: k[0] }, gTop);
      txt(gTop, kx + 10, ky + q * 18 + 4, k[1], { fs: 11.5, fill: INK });
    });
    seg2(kx - 6, ky + 36, kx + 6, ky + 36, INK, "4 3", 1.6);
    txt(gTop, kx + 10, ky + 40, t("cf"), { fs: 11.5, fill: INK });
  }

  function drawRd(o) {
    var x0 = -2.6, x1 = 2.6, d0 = 20, d1 = 100, xc = sx(0, x0, x1);
    yAxis(d0, d1, t("outcome"));
    for (var v = -2; v <= 2; v++) txt(gAxes, sx(v, x0, x1), H - M.b + 16, num(v, 0), { a: "middle", fs: 11 });
    txt(gAxes, W - M.r, H - 8, t("score") + " →", { a: "end", fs: 12 });
    el("rect", { x: sx(-S.bw, x0, x1), y: M.t, width: sx(S.bw, x0, x1) - sx(-S.bw, x0, x1), height: H - M.t - M.b, fill: "#efe9db", opacity: 0.6 }, gAxes);
    el("line", { x1: xc, x2: xc, y1: M.t, y2: H - M.b, stroke: INK, "stroke-dasharray": "4 4" }, gAxes);
    txt(gAxes, xc + 5, M.t + 12, t("cutoff"), { fs: 11.5, fill: INK });
    P.forEach(function (p) {
      place(dots[p.i], sx(Math.max(x0, Math.min(x1, p.r)), x0, x1), sy(Math.max(d0, Math.min(d1, p.yobs)), d0, d1), p.d ? CT : CC, false, Math.abs(p.r) < S.bw ? 0.85 : 0.18);
    });
    hide(ghosts);
    [[o.fl, -S.bw, 0, CC], [o.fr, 0, S.bw, CT]].forEach(function (f) {
      if (f[0]) seg2(sx(f[1], x0, x1), sy(f[0].b0 + f[0].b1 * f[1], d0, d1), sx(f[2], x0, x1), sy(f[0].b0 + f[0].b1 * f[2], d0, d1), f[3], null, 3);
    });
    if (o.fl && o.fr) {
      seg2(xc + 8, sy(o.fl.b0, d0, d1), xc + 8, sy(o.fr.b0, d0, d1), INK, null, 1.6);
      txt(gTop, xc + 12, (sy(o.fl.b0, d0, d1) + sy(o.fr.b0, d0, d1)) / 2 + 4, t("gap") + " " + sgn(o.est), { fill: INK, fs: 12, fw: 500 });
    }
  }

  function drawPsm() {
    var d0 = 20, d1 = 100;
    yAxis(d0, d1, t("outcome"));
    for (var v = 0; v <= 1.001; v += 0.25) txt(gAxes, sx(v, 0, 1), H - M.b + 16, pct(v), { a: v === 0 ? "start" : v > 0.99 ? "end" : "middle", fs: 11 });
    txt(gAxes, W - M.r, H - 4, t("ps") + " →", { a: "end", fs: 12 });
    P.forEach(function (p) {
      var x = sx(p.ps, 0, 1) + (p.jx - 0.5) * 6, y = sy(Math.max(d0, Math.min(d1, p.yobs)), d0, d1);
      place(dots[p.i], x, y, p.d ? CT : CC, false, p.d || p.used ? 0.85 : 0.2);
      p._x = x; p._y = y;
    });
    P.forEach(function (p) {
      if (p.match) el("line", { x1: p._x, y1: p._y, x2: p.match._x, y2: p.match._y, stroke: "#b9b4a8", "stroke-width": 0.7, opacity: 0.55 }, gLines);
    });
    hide(ghosts);
    var ky = M.t + 6, kx = M.l + 14;
    [[CT, t("inP"), 0.85], [CC, t("outP") + ", " + t("matched"), 0.85], [CC, t("outP") + ", " + t("unmatched"), 0.2]].forEach(function (k, q) {
      el("circle", { cx: kx, cy: ky + q * 18, r: 5, fill: k[0], opacity: k[2] }, gTop);
      txt(gTop, kx + 10, ky + q * 18 + 4, k[1], { fs: 11.5, fill: INK });
    });
  }

  function drawScm() {
    hide(dots.concat(ghosts));
    var tp = treatedPath(), xs = function (k) { return sx(k, 0, YR - 1); };
    for (var k = 0; k < YR; k += 5) txt(gAxes, xs(k), H - M.b + 16, String(1990 + k), { a: "middle", fs: 11 });
    var xp = xs(T0 - 0.5);
    function path(arr, d0, d1, col, wd, dash) {
      el("path", { d: arr.map(function (v, q) { return (q ? "L" : "M") + xs(q).toFixed(1) + "," + sy(v, d0, d1).toFixed(1); }).join(""), fill: "none", stroke: col, "stroke-width": wd, "stroke-dasharray": dash }, gLines);
    }
    function key(items) {
      items.forEach(function (it, q) {
        var y = M.t + 4 + q * 18, x = M.l + 12;
        el("line", { x1: x, x2: x + 18, y1: y, y2: y, stroke: it[0], "stroke-width": 3, "stroke-dasharray": it[2] }, gTop);
        txt(gTop, x + 24, y + 4, it[1], { fs: 11.5, fill: INK });
      });
    }
    if (S.view === "lv") {
      var lo = 100, hi = 0;
      SC.forEach(function (g) { g.base.forEach(function (v) { lo = Math.min(lo, v); hi = Math.max(hi, v); }); });
      tp.forEach(function (v) { hi = Math.max(hi, v); });
      var d0 = Math.floor(lo / 10) * 10, d1 = Math.ceil(hi / 10) * 10;
      yAxis(d0, d1, t("outcome"));
      SC.slice(1).forEach(function (g) { path(g.base, d0, d1, "#c9c4b6", 1, null); });
      path(SYN.path, d0, d1, CC, 2.5, "6 4"); path(tp, d0, d1, CT, 3, null);
      key([[CT, t("unit"), null], [CC, t("synth"), "6 4"], ["#c9c4b6", t("donors"), null]]);
    } else {
      var pl = placebos(), m = 0;
      pl.forEach(function (g) { g.forEach(function (v) { m = Math.max(m, Math.abs(v)); }); });
      tp.forEach(function (v, q) { m = Math.max(m, Math.abs(v - SYN.path[q])); });
      var stp = m > 12 ? 5 : m > 6 ? 3 : 2;
      m = Math.ceil(m / stp) * stp;
      yAxis(-m, m, t("gap") + " = " + t("unit").toLowerCase() + " − " + t("synth").toLowerCase(), stp);
      el("line", { x1: M.l, x2: W - M.r, y1: sy(0, -m, m), y2: sy(0, -m, m), stroke: INK }, gAxes);
      pl.forEach(function (g) { path(g, -m, m, "#c9c4b6", 1, null); });
      path(tp.map(function (v, q) { return v - SYN.path[q]; }), -m, m, CT, 3, null);
      key([[CT, t("unit"), null], ["#c9c4b6", t("donors") + " (" + t("plac") + ")", null]]);
    }
    el("line", { x1: xp, x2: xp, y1: M.t, y2: H - M.b, stroke: INK, "stroke-dasharray": "4 4" }, gAxes);
    txt(gAxes, xp + 5, H - M.b - 6, t("policy") + " 2000", { fs: 11.5, fill: INK });
  }

  /* ---------- side panel ---------- */
  function slider(label, hint, min, max, step, val, fmt, on) {
    var wrap = h("label", "tl-sl", ctrl), top = h("span", "tl-sl-l", wrap);
    h("span", null, top, label);
    var out = h("span", "tl-sl-v", top, fmt(val));
    var inp = h("input", null, wrap);
    inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = val;
    inp.addEventListener("input", function () { if (S.busy) return; var v = Number(inp.value); out.textContent = fmt(v); on(v); });
    h("span", "tl-hint", wrap, hint);
  }
  function readoutDraw(o) {
    readout.innerHTML = "";
    var bad = Math.abs(o.bias) >= 1;
    [[t("est"), num(o.est), INK], [t("truth"), num(S.tau), MUT], [t("bias"), sgn(o.bias), bad ? RED : MUT]].forEach(function (r) {
      var d = h("div", "tl-num", readout);
      h("span", "tl-num-l", d, r[0]);
      h("span", "tl-num-v", d, r[1]).style.color = r[2];
    });
    clear(gsvg);
    var gw = Math.max(180, gauge.clientWidth || 260), lo = Math.min(-2, o.est - 1, S.tau - 1), hi = Math.max(12, o.est + 1, S.tau + 1);
    gsvg.setAttribute("viewBox", "0 0 " + gw + " 34"); gsvg.setAttribute("height", 34);
    var gx = function (v) { return 6 + (v - lo) / (hi - lo) * (gw - 12); };
    el("line", { x1: gx(lo), x2: gx(hi), y1: 14, y2: 14, stroke: RULE, "stroke-width": 2 }, gsvg);
    el("line", { x1: gx(0), x2: gx(0), y1: 8, y2: 20, stroke: RULE }, gsvg);
    el("text", { x: gx(0), y: 31, "text-anchor": "middle", "font-size": 10, fill: MUT }, gsvg, "0");
    el("line", { x1: gx(S.tau), x2: gx(S.tau), y1: 4, y2: 24, stroke: MUT, "stroke-width": 2 }, gsvg);
    el("line", { x1: gx(S.tau), x2: gx(o.est), y1: 14, y2: 14, stroke: bad ? RED : INK, "stroke-width": 2 }, gsvg);
    el("circle", { cx: gx(o.est), cy: 14, r: 5.5, fill: INK }, gsvg);
    verdict.textContent = bad ? fill(t("off"), { d: num(Math.abs(o.bias)) }) : t("close");
    verdict.style.color = bad ? RED : INK;
    if (S.m === "rct") { o.n = S.hist.length; o.hm = mean(S.hist); }
    interp.textContent = TX[lang()].interp[S.m](o);
    extra.innerHTML = "";
    var rows = S.m === "iv" ? [[t("rf"), num(o.rf)], [t("fs"), num(o.fs * 100, 0) + " pp"], [t("wald"), num(o.est)], [t("naiveAlso"), num(o.naive)]]
      : S.m === "psm" ? [[TX[lang()].naive, num(o.naive)]]
      : S.m === "scm" ? [[t("pre"), num(o.rmse, 2)]] : [];
    rows.forEach(function (r) { var d = h("div", null, extra); h("span", null, d, r[0] + ": "); h("strong", null, d, r[1]); });
    extra.hidden = !rows.length;
  }
  function controls() {
    ctrl.innerHTML = ""; histSvg = null; runBtn = null;
    slider(t("tau"), t("tauH"), 0, 10, 0.5, S.tau, function (v) { return num(v); }, function (v) { S.tau = v; S.hist = []; render(false); });
    if (S.m === "naive") slider(t("sel"), t("selH"), 0, 2, 0.1, S.sel, function (v) { return num(v); }, function (v) { S.sel = v; render(false); });
    if (S.m === "iv") slider(t("comp"), t("compH"), 0.2, 0.9, 0.05, S.comp, pct, function (v) { S.comp = v; render(false); });
    if (S.m === "did") slider(t("delta"), t("deltaH"), 0, 6, 0.5, S.delta, function (v) { return num(v); }, function (v) { S.delta = v; render(false); });
    if (S.m === "rd") slider(t("bw"), t("bwH"), 0.2, 2.6, 0.1, S.bw, function (v) { return "±" + num(v); }, function (v) { S.bw = v; render(false); });
    if (S.m === "psm") slider(t("hid"), t("hidH"), 0, 1.5, 0.1, S.hid, function (v) { return num(v); }, function (v) { S.hid = v; render(false); });
    if (S.m === "rct") rctControls();
    if (S.m === "scm") {
      var row = h("div", "tl-row", ctrl);
      h("span", "small", row, t("view"));
      var sg = h("div", "se-seg", row);
      ["lv", "gp"].forEach(function (v) {
        var b = h("button", null, sg, t(v)); b.type = "button";
        b.setAttribute("aria-pressed", String(S.view === v));
        b.addEventListener("click", function () { S.view = v; render(true); });
      });
      h("span", "tl-hint", ctrl, t("viewH"));
    }
  }
  var histSvg = null, histTxt = null, runBtn = null;
  function rctControls() {
    var row = h("div", "tl-row", ctrl);
    var lab = h("label", "tl-nlab", row);
    h("span", null, lab, t("ndraw"));
    var inp = h("input", "tl-nin", lab);
    inp.type = "number"; inp.min = 1; inp.max = 5000; inp.step = 1; inp.value = S.nrun; inp.inputMode = "numeric";
    function take() { var v = Math.round(Number(inp.value)); if (!(v >= 1)) v = 1; if (v > 5000) v = 5000; inp.value = v; S.nrun = v; }
    inp.addEventListener("change", take);
    inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); take(); runDraws(); } });
    runBtn = h("button", "se-btn tl-run", row, t("run")); runBtn.type = "button";
    runBtn.addEventListener("click", function () { take(); runDraws(); });
    var cl = h("button", "se-btn tl-clear", row, t("clear")); cl.type = "button";
    cl.addEventListener("click", function () { if (S.busy) return; S.hist = []; render(false); });
    h("span", "tl-hint", ctrl, t("drawH"));
    var hw = h("div", "tl-hist", ctrl);
    h("p", "small", hw, t("hist"));
    histSvg = el("svg", { class: "tl-hsvg", height: 74 }, hw);
    histTxt = h("p", "small tl-htxt", hw);
    drawHist();
  }
  function quant(a, q) { var s = a.slice().sort(function (x, y) { return x - y; }); return s[Math.min(s.length - 1, Math.max(0, Math.round(q * (s.length - 1))))]; }
  function drawHist() {
    if (!histSvg) return;
    clear(histSvg);
    var gw = Math.max(180, histSvg.parentNode.clientWidth || 260), lo = S.tau - 4, hi = S.tau + 4, bins = 32, wd = (hi - lo) / bins, cnt = [];
    histSvg.setAttribute("viewBox", "0 0 " + gw + " 74");
    for (var b = 0; b < bins; b++) cnt.push(0);
    S.hist.forEach(function (v) { var k = Math.floor((v - lo) / wd); cnt[Math.max(0, Math.min(bins - 1, k))]++; });
    var mx = Math.max(1, Math.max.apply(null, cnt)), gx = function (v) { return 6 + (v - lo) / (hi - lo) * (gw - 12); }, base = 58;
    cnt.forEach(function (c, k) {
      if (!c) return;
      var hh = c / mx * 50;
      el("rect", { x: gx(lo + k * wd) + 0.5, y: base - hh, width: Math.max(1, gx(lo + (k + 1) * wd) - gx(lo + k * wd) - 1), height: hh, fill: INK, opacity: 0.7 }, histSvg);
    });
    el("line", { x1: 6, x2: gw - 6, y1: base, y2: base, stroke: RULE }, histSvg);
    el("line", { x1: gx(S.tau), x2: gx(S.tau), y1: 2, y2: base + 4, stroke: CT, "stroke-width": 2 }, histSvg);
    [lo, S.tau, hi].forEach(function (v) { el("text", { x: gx(v), y: 71, "text-anchor": v === lo ? "start" : v === hi ? "end" : "middle", "font-size": 10, fill: v === S.tau ? CT : MUT }, histSvg, num(v)); });
    histTxt.textContent = S.hist.length ? fill(t("nd"), { n: num(S.hist.length, 0), m: num(mean(S.hist)), a: num(quant(S.hist, 0.025)), b: num(quant(S.hist, 0.975)) }) : "";
  }
  function runDraws() {
    if (S.busy || S.m !== "rct") return;
    var total = S.nrun, done = 0, frames = reduce ? 1 : Math.min(90, total), per = Math.ceil(total / frames);
    S.busy = true; fig.classList.add("tl-busy");
    if (runBtn) runBtn.textContent = t("running");
    function step() {
      var k = Math.min(per, total - done);
      for (var q = 0; q < k; q++) { S.draw++; S.hist.push(rctOnce(S.draw)); }
      done += k;
      render(false, true);
      if (done < total) requestAnimationFrame(step);
      else { S.busy = false; fig.classList.remove("tl-busy"); if (runBtn) runBtn.textContent = t("run"); render(false); }
    }
    requestAnimationFrame(step);
  }
  function texts() {
    METHODS.forEach(function (m) { btns[m].textContent = TX[lang()][m]; btns[m].setAttribute("aria-pressed", String(S.m === m)); });
    nameEl.textContent = TX[lang()].name[S.m];
    storyEl.textContent = TX[lang()].story[S.m];
    howEl.innerHTML = "";
    h("strong", null, howEl, t("howL") + ": ");
    howEl.appendChild(document.createTextNode(TX[lang()].how[S.m]));
    need.innerHTML = "";
    h("strong", null, need, t("need") + ": ");
    need.appendChild(document.createTextNode(TX[lang()].needs[S.m]));
    links.innerHTML = "";
    var L = LINK[S.m], lg = lang();
    h("a", null, links, t("lecture") + ": " + t("sess") + " " + L[0] + " →").href = "teaching/lectures/buoi-0" + L[0] + ".html?lang=" + lg;
    if (L[1]) {
      links.appendChild(document.createTextNode("  ·  "));
      h("a", null, links, t("paper") + ": " + PAPER[L[1]] + " →").href = "teaching/papers/" + L[1] + (lg === "en" ? "-en" : "") + ".html";
    }
    svg.setAttribute("aria-label", TX[lang()].name[S.m]);
  }

  function render(full, fast) {
    size();
    var o = assign();
    clear(gAxes); clear(gLines); clear(gTop);
    if (S.m === "naive" || S.m === "rct" || S.m === "iv") drawRows();
    else if (S.m === "did") drawDid(o);
    else if (S.m === "rd") drawRd(o);
    else if (S.m === "psm") drawPsm();
    else drawScm();
    if (full) controls();
    else if (S.m === "rct") drawHist();
    if (!fast || full) texts();
    readoutDraw(o);
  }

  fig.classList.toggle("tl-still", reduce);
  render(true);
  document.addEventListener("langchange", function () { if (!S.busy) render(true); });
  var rw = null;
  window.addEventListener("resize", function () {
    clearTimeout(rw);
    rw = setTimeout(function () { if (S.busy) return; fig.classList.add("tl-still"); render(true); setTimeout(function () { if (!reduce) fig.classList.remove("tl-still"); }, 50); }, 150);
  });
})();
