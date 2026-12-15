/* Stock atlas, parts I and II: shared helpers (window.SA.P). Loaded before stocks_p1_*.js and stocks_p2_*.js.
   Element and SVG builders, figure mounting (lazy, redraw on language, width, horizon, model, pins), model rows
   (calibrated or raw estimates from top_bottom.json x scoreboard.json factors), verdict colours (a result that fails its
   gate is drawn in SA.C.none), pills, tooltips for stock rows. Text in SA.add(en, vi). */
(function () {
  "use strict";
  var S = window.SA; if (!S) return;
  var doc = document, P = S.P = { raw: false };
  S.add({
    p_raw: "Raw", p_cal: "Calibrated", p_est: "Estimate", p_model: "Model", p_hint_pin: "Select a stock to pin it to the bar.",
    p_hz_month: "Month", p_hz_quarter: "Quarter", p_hz_year: "Year", p_seg: "{a}–{b}",
    p_vcap_none: "No clear difference yet", p_vcap_weak: "Weak signal", p_vcap_signal: "Signal", p_vcap_reverse: "Reversed",
    p_open: "Pin {s}", p_over: "over the market", p_expl: "exploratory", p_win: "{w} of {n}",
    p_tenth: "Tenth {i} (1 = lowest estimate)", p_out: "Outcome over the market", p_r90: "90% range", p_gate: "Not past its test"
  }, {
    p_raw: "Thô", p_cal: "Đã hiệu chỉnh", p_est: "Ước lượng", p_model: "Mô hình", p_hint_pin: "Chọn một mã để ghim lên thanh trang.",
    p_hz_month: "Tháng", p_hz_quarter: "Quý", p_hz_year: "Năm", p_seg: "{a}–{b}",
    p_vcap_none: "Chưa thấy khác biệt rõ", p_vcap_weak: "Tín hiệu yếu", p_vcap_signal: "Có tín hiệu", p_vcap_reverse: "Ngược chiều",
    p_open: "Ghim {s}", p_over: "so với thị trường", p_expl: "thăm dò", p_win: "{w} trên {n}",
    p_tenth: "Nhóm {i} (1 = ước lượng thấp nhất)", p_out: "Kết quả so với thị trường", p_r90: "Khoảng 90%", p_gate: "Chưa qua phép thử"
  });

  // ------------------------------------------------------------------ builders
  P.el = function (tag, cls, txt, par) {
    var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; if (par) par.appendChild(e); return e;
  };
  P.fill = function (s, o) { return String(s).replace(/\{(\w+)\}/g, function (_, k) { return o[k] == null ? "–" : o[k]; }); };
  P.cap1 = function (s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; };
  P.W = function (box, min) { var w = Math.floor(box.getBoundingClientRect().width); return Math.max(min || 240, w || 320); };
  P.clear = function (box) { if (box) box.textContent = ""; return box; };
  P.svg = function (box, W, H, label) {
    return d3.select(box).append("svg").attr("class", "sa-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H)
      .attr("role", "group").attr("aria-label", label || "");
  };
  P.HZ = S.HZ;
  P.hzI = function () { return Math.max(0, S.HZ.indexOf(S.st.h)); };
  P.hzName = function (k) { return S.t("p_hz_" + (typeof k === "number" ? S.HZ[k] : k)); };
  P.seg = function (sb) { var s = sb.segment || ["2020", "2022"]; return S.t("p_seg", { a: s[0].slice(0, 4), b: s[1].slice(0, 4) }); };
  P.pp = function (x, dp) { return x == null ? "–" : S.sp(x * 100, dp == null ? 1 : dp); };      // share -> +1.2%
  P.pc = function (x, dp) { return x == null ? "–" : S.pct(x, dp == null ? 0 : dp); };           // share -> 55%
  P.ic = function (x) { return x == null ? "–" : S.nf(x, 3); };
  P.mn = function (m) { return m === "struct-1.0" ? "struct-1.0" : "fm-0.9"; };

  // ------------------------------------------------------------------ verdicts and colours
  P.vd = function (sb, model, hz) { var r = sb.rows[model] && sb.rows[model][typeof hz === "number" ? S.HZ[hz] : hz]; return r ? r.verdict : "none"; };
  P.ok = function (v) { return v === "signal" || v === "weak" || v === "reverse"; };
  P.vlab = function (v) { return S.t("p_vcap_" + v); };
  P.vcol = function (v, c) { return P.ok(v) ? c : S.C.none; };
  /* grey ramp for results that failed their gate */
  P.heatG = function (v, vmax) {
    if (v == null) return "#f2efe8";
    var q = Math.pow(Math.min(1, Math.abs(v) / (vmax || 1)), 0.8);
    return d3.interpolateRgb("#f4f2ec", "#b9b5ac")(q);
  };
  P.heatTx = function (bg) { var c = d3.hcl(bg); return c.l < 52 ? "#faf9f5" : S.C.ink; };

  // ------------------------------------------------------------------ rows of the chosen model
  /* rows from top_bottom.json (m in points as published, r ranks, lo/hi) x scoreboard factors; cal = m x calib, raw = m x raw */
  var rowCache = {};
  P.rows = function (D, model) {
    model = P.mn(model);
    if (rowCache[model] && rowCache[model].tb === D.top_bottom) return rowCache[model].rows;
    var hero = {}; (D.hero ? D.hero.stocks : []).forEach(function (h) { hero[h.s] = h; });
    var fc = (D.scoreboard.calib || {})[model] || {}, fr = (D.scoreboard.raw || {})[model] || {};
    var rows = D.top_bottom.stocks.map(function (t) {
      var a = model === "fm-0.9" ? t : (t.alt && t.alt[model]) || null; if (!a) return null;
      var h = hero[t.s] || {};
      return { s: t.s, n_vi: t.n_vi, n_en: t.n_en, sec: h.sec, sec_vi: t.sec_vi, sec_en: t.sec_en, sub: h.sub, cap: t.cap, pe: t.pe, pb: t.pb, roe: t.roe,
        r: a.r, m: a.m, lo: a.lo, hi: a.hi, cal: a.m.map(function (v, k) { return v * (fc[S.HZ[k]] == null ? 1 : fc[S.HZ[k]]); }),
        raw: a.m.map(function (v, k) { return v * (fr[S.HZ[k]] == null ? 1 : fr[S.HZ[k]]); }) };
    }).filter(Boolean);
    rowCache[model] = { tb: D.top_bottom, rows: rows };
    return rows;
  };
  P.by = function (rows, s) { for (var i = 0; i < rows.length; i++) if (rows[i].s === s) return rows[i]; return null; };
  /* the context object SA.stockLines expects: n, beat of the chosen model, verdicts */
  P.hero = function (D, model) {
    var v = {}; S.HZ.forEach(function (h) { v[h] = P.vd(D.scoreboard, model, h); });
    return { n: D.top_bottom.stocks.length, beat: D.scoreboard.beat[model], verdict: v };
  };
  P.beat = function (D, model, rank, k) { return rank == null ? null : S.beatOf(P.hero(D, model), rank, S.HZ[k]); };
  P.tipRow = function (D, model, r) {
    return [S.name(r) + " (" + r.s + ")", S.stockLines(r, S.st.h, P.hero(D, model)).concat([S.t("p_hint_pin")])];
  };
  /* tooltip, pin on click or Enter, for an element carrying a stock */
  P.bindStock = function (node, D, model, r, extra) {
    var n = d3.select(node);
    node.setAttribute("tabindex", "0"); node.setAttribute("role", "button"); node.setAttribute("aria-label", S.name(r) + " (" + r.s + "). " + S.t("p_open", { s: r.s }));
    n.on("mouseenter", function (ev) { var t = P.tipRow(D, model, r); S.tip.show(ev, t[0], t[1]); if (extra) extra(true); })
     .on("mousemove", function (ev) { S.tip.move(ev); })
     .on("mouseleave blur", function () { S.tip.hide(); if (extra) extra(false); })
     .on("focus", function (ev) { var t = P.tipRow(D, model, r); S.tip.show(ev, t[0], t[1]); if (extra) extra(true); })
     .on("click", function () { S.pin(r.s); })
     .on("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); S.pin(r.s); } });
  };

  // ------------------------------------------------------------------ controls
  /* items [{k, label}]; fn(k); data-fk lets the figure give focus back after a redraw */
  P.pills = function (box, items, cur, fn, group) {
    var g = P.el("span", "hs-group", null, box); g.setAttribute("role", "group"); if (group) g.setAttribute("aria-label", group);
    items.forEach(function (it) {
      var b = P.el("button", "hs-pill", it.label, g); b.type = "button"; b.setAttribute("aria-pressed", it.k === cur ? "true" : "false"); b.setAttribute("data-fk", (group || "p") + it.k);
      b.addEventListener("click", function () { fn(it.k); });
    });
    return g;
  };
  P.modelPills = function (bar) {
    P.el("span", "sa-bl", S.t("p_model"), bar);
    P.pills(bar, [{ k: "fm-0.9", label: "fm-0.9" }, { k: "struct-1.0", label: "struct-1.0" }], S.st.m, function (k) { S.set("m", k); }, "model");
  };
  P.rawPills = function (bar) {
    P.pills(bar, [{ k: "cal", label: S.t("p_cal") }, { k: "raw", label: S.t("p_raw") }], P.raw ? "raw" : "cal", function (k) { P.raw = k === "raw"; P.redraw(); }, "view");
  };
  var redrawers = [];
  P.redraw = function () { redrawers.forEach(function (f) { f(); }); };

  // ------------------------------------------------------------------ mounting
  /* mount(key, datasets, draw(fig, D)): draws when the figure comes near the screen, then on language, width, horizon, model, pins */
  P.mount = function (key, names, draw, events) {
    var fig = doc.querySelector('[data-sa="' + key + '"]'); if (!fig) return;
    var D = null;
    function go() {
      if (!D) return;
      var a = doc.activeElement, fk = a && fig.contains(a) ? a.getAttribute("data-fk") : null;
      S.tip.hide();
      try { draw(fig, D); } catch (e) { S.warn(e); if (window.console) console.error("stock atlas " + key + ":", e); S.fail(fig.querySelector(".hs-plot") || fig, e); }
      if (fk) { var b = fig.querySelector('[data-fk="' + fk + '"]'); if (b) b.focus(); }
    }
    redrawers.push(go);
    S.lazy(fig, function () {
      return S.loadAll(names).then(function (r) { D = {}; names.forEach(function (n, i) { D[n.replace(/^.*\//, "")] = r[i]; }); go(); });
    });
    S.onLang(go); S.onResize(go);
    (events || ["h", "m", "s"]).forEach(function (e) { S.on(e, go); });
    return fig;
  };
  P.parts = function (fig) {
    var q = function (s) { return fig.querySelector(s); };
    return { bar: P.clear(q(".hs-bar")), take: q(".hs-take"), plot: P.clear(q(".hs-plot")), note: q(".hs-note"), fig: fig };
  };

  // ------------------------------------------------------------------ svg helpers
  /* axis text, left y axis with grid; ticks in percent points */
  P.yGrid = function (g, y, x1, x2, fmt, nt) {
    y.ticks(nt || 5).forEach(function (v) {
      g.append("line").attr("x1", x1).attr("x2", x2).attr("y1", y(v)).attr("y2", y(v)).attr("stroke", v === 0 ? S.C.ink : S.C.rule).attr("stroke-width", v === 0 ? 1 : 0.75);
      g.append("text").attr("x", x1 - 6).attr("y", y(v)).attr("dy", "0.35em").attr("text-anchor", "end").attr("fill", S.C.muted).attr("font-size", 11).text(fmt(v));
    });
  };
  /* spread label positions so that they keep a minimum gap */
  P.spread = function (ys, gap, lo, hi) {
    var idx = ys.map(function (_, i) { return i; }).sort(function (a, b) { return ys[a] - ys[b]; }), out = ys.slice(), i;
    for (var pass = 0; pass < 12; pass++) {
      for (i = 1; i < idx.length; i++) { var d = out[idx[i]] - out[idx[i - 1]]; if (d < gap) { var m = (gap - d) / 2; out[idx[i - 1]] -= m; out[idx[i]] += m; } }
      out.forEach(function (v, j) { out[j] = Math.max(lo, Math.min(hi, v)); });
    }
    return out;
  };
  /* round axis extent in points: smallest of 1, 2, 5 x 10^k that covers v */
  P.nice = function (v) { var e = Math.pow(10, Math.floor(Math.log10(Math.max(v, 1e-9)))), f = v / e; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * e; };

  // ------------------------------------------------------------------ shared small figures (parts I and II)
  /* tooltip and keyboard focus for a mark: node (d3 selection or element), title, lines */
  P.tipOn = function (node, title, lines, label) {
    var n = d3.select(node); n.attr("tabindex", 0).attr("role", "img").attr("aria-label", label || (title + ": " + lines.map(function (l) { return typeof l === "string" ? l : l[0] + " " + l[1]; }).join(", ")));
    var show = function (ev) { S.tip.show(ev, title, lines); };
    n.on("mouseenter", show).on("mousemove", function (ev) { S.tip.move(ev); }).on("mouseleave blur", function () { S.tip.hide(); }).on("focus", show);
  };
  /* horizontal bars from zero: rows [label, value, colour, hollow, tipLines]; fmt(v) text; one row 22 px */
  P.hbars = function (box, rows, W, fmt, label) {
    var rh = 22, lw = Math.min(124, W * 0.42), H = rows.length * rh + 6, svg = P.svg(box, W, H, label || "");
    var lo = Math.min(0, d3.min(rows, function (r) { return r[1] || 0; })), hi = Math.max(0, d3.max(rows, function (r) { return r[1] || 0; })), x = d3.scaleLinear().domain([lo, hi || 1]).range([lw, W - 46]);
    rows.forEach(function (r, i) {
      var y = 3 + i * rh, v = r[1] || 0, g = svg.append("g");
      g.append("rect").attr("x", 0).attr("y", y).attr("width", W).attr("height", rh).attr("fill", "transparent");
      g.append("text").attr("x", lw - 6).attr("y", y + rh / 2).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 11).attr("fill", S.C.ink).text(r[0]);
      g.append("rect").attr("x", Math.min(x(0), x(v))).attr("y", y + 4).attr("width", Math.max(1, Math.abs(x(v) - x(0)))).attr("height", rh - 8)
        .attr("fill", r[3] ? S.C.paper : r[2]).attr("stroke", r[2]).attr("stroke-width", r[3] ? 1.5 : 0);
      g.append("text").attr("x", v >= 0 ? x(v) + 4 : x(0) + 4).attr("y", y + rh / 2).attr("dy", "0.35em").attr("font-size", 10.5).attr("fill", S.C.muted).text(fmt(r[1]));
      if (r[4]) P.tipOn(g.node(), r[0], r[4]);
    });
    svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", 2).attr("y2", H - 2).attr("stroke", S.C.ink);
    return svg;
  };
  /* ten groups by estimate (rows [decile, estimate, outcome, lo90, hi90, beat], shares), both relative to the mean of the ten.
     ok false: a result that failed its gate, drawn grey */
  P.dec10 = function (box, rows, W, H, ok, mini) {
    var mp = d3.mean(rows, function (r) { return r[1]; }), my = d3.mean(rows, function (r) { return r[2]; });
    var Q = rows.map(function (r) { return { d: r[0], p: r[1] - mp, y: r[2] - my, lo: r[3] - my, hi: r[4] - my }; });
    var ext = d3.max(Q, function (r) { return Math.max(Math.abs(r.p), Math.abs(r.lo), Math.abs(r.hi)); }), e = ext <= 0.05 ? 0.05 : Math.ceil(ext * 20) / 20;
    var m = { l: 42, r: 8, t: 8, b: mini ? 18 : 30 }, svg = P.svg(box, W, H, "");
    var x = d3.scalePoint().domain(d3.range(1, 11)).range([m.l + 8, W - m.r - 8]), y = d3.scaleLinear().domain([-e, e]).range([H - m.b, m.t]);
    y.ticks(mini ? 2 : 4).forEach(function (v) {
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(v)).attr("y2", y(v)).attr("stroke", v === 0 ? S.C.ink : S.C.rule);
      svg.append("text").attr("x", m.l - 5).attr("y", y(v)).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 10).attr("fill", S.C.muted).text(S.sp(v * 100, 0));
    });
    Q.forEach(function (r) {
      var c = ok ? (r.y >= 0 ? S.C.up : S.C.down) : S.C.none, g = svg.append("g");
      g.append("line").attr("x1", x(r.d)).attr("x2", x(r.d)).attr("y1", y(r.lo)).attr("y2", y(r.hi)).attr("stroke", c).attr("stroke-width", 2).attr("opacity", 0.5);
      g.append("circle").attr("cx", x(r.d)).attr("cy", y(r.y)).attr("r", mini ? 3 : 4.5).attr("fill", c);
      g.append("rect").attr("x", x(r.d) - 4.5).attr("y", y(r.p) - 1).attr("width", 9).attr("height", 2).attr("fill", S.C.ink);
      g.append("rect").attr("x", x(r.d) - 12).attr("y", m.t).attr("width", 24).attr("height", H - m.t - m.b).attr("fill", "transparent");
      g.append("text").attr("x", x(r.d)).attr("y", H - m.b + 13).attr("text-anchor", "middle").attr("font-size", 10).attr("fill", S.C.muted).text(r.d);
      P.tipOn(g.node(), S.t("p_tenth", { i: r.d }), [[S.t("p_est"), P.pp(r.p, 1)], [S.t("p_out"), P.pp(r.y, 1), c], [S.t("p_r90"), P.pp(r.lo, 1) + " … " + P.pp(r.hi, 1)]]);
    });
    return Q;
  };
})();
