/* E-commerce atlas v3 (2026-12-21): one renderer for every v3 figure. A figure is a static HTML block written by
   D:\E-commerce\analysis\atlas_v3\site\build_pages.py (title, question, how to read, note, seller box, EN and VI) with a host
   <div class="v3-plot" data-v3="<chapter>/<id>">; this file loads data/ecommerce/v3/<chapter>/<id>.json, builds the controls and
   draws the view chosen by the reader (range, bars, dots, stack, cols, lines, scatter, table) plus a table of the numbers.
   Inside .v3-hero the colours follow EC.theme(); elsewhere figures stay on the paper. Nothing listens to scroll. */
(function () {
  "use strict";
  var E = window.EC, d3 = window.d3, doc = document;
  // checked 2026-12-21 (dataviz validator, adjacent pairs) on #faf9f5 and #0b1620; marks also carry a legend or a label
  var PAL = {
    light: { bg: "#faf9f5", ink: "#23272b", mut: "#5d6266", grid: "#e4e1d8", main: "#1f6f9b", cmp: "#7c8285", muted: "#a3a096", pos: "#2f8f5b", neg: "#b5473a",
      c1: "#1f6f9b", c2: "#d0661b", c3: "#2f8f5b", c4: "#7a4fc0", c5: "#a07a10", c6: "#b13f7c", s1: "#c4dbe8", s2: "#8fbbd4", s3: "#5798bd", s4: "#2b7099", s5: "#124a6b" },
    dark: { bg: "#0b1620", ink: "#f4f1e8", mut: "#a9b8c4", grid: "#22323f", main: "#3f8fc4", cmp: "#8fa0ad", muted: "#6b7f8d", pos: "#2fa36c", neg: "#e07a68",
      c1: "#3f8fc4", c2: "#d4762c", c3: "#2fa36c", c4: "#9a7ae0", c5: "#b08a1f", c6: "#cf5a94", s1: "#23465c", s2: "#2f6a8c", s3: "#4590bb", s4: "#78b7d9", s5: "#b8def0" }
  };
  E.add({ f3_few: "few observations", f3_tab: "Show the numbers", f3_med: "Median", f3_mid: "Middle half", f3_80: "10th to 90th percentile", f3_ci: "95% interval", f3_dist: "Columns: share at each value" },
    { f3_few: "quá ít quan sát", f3_tab: "Xem số liệu", f3_med: "Trung vị", f3_mid: "Nửa ở giữa", f3_80: "Phân vị 10 đến 90", f3_ci: "Khoảng tin cậy 95%", f3_dist: "Cột nhỏ: tỷ lệ ở từng giá trị" });
  function L(o) { return o == null ? "" : typeof o === "string" ? o : o[E.lang()] || o.en; }
  function F(v, f) {
    if (v == null || isNaN(v)) return "–";
    switch (f) {
      case "pct": return E.pct(v); case "pct1": return E.pct(v, 1); case "usd": return E.usd(v); case "usd0": return E.usd(v, 0); case "vnd": return E.vnd(v);
      case "dec1": return E.nf(v, 1); case "dec2": return E.nf(v, 2); case "sd": return (v > 0 ? "+" : "") + E.nf(v, 2);
      case "x": return E.nf(v, 1) + "×"; case "x2": return E.nf(v, 2) + "×";
      case "pp1": return (v > 0 ? "+" : "") + E.nf(v, 1) + (E.vi() ? " điểm %" : " pp");   // v in percentage points (5 = 5 points)
      case "days": return E.nf(v, Math.abs(v - Math.round(v)) < 0.05 ? 0 : 1) + (E.vi() ? " ngày" : Math.abs(v - 1) < 1e-9 ? " day" : " days");
      default: return E.nf(v, Math.abs(v) < 10 && Math.abs(v - Math.round(v)) > 1e-9 ? 1 : 0);
    }
  }
  function tickF(f) {
    if (f === "days") return function (v) { return E.nf(v, v % 1 ? 1 : 0); };
    if (f === "pct" || f === "pct1") return function (v) { return E.pct(v, Math.abs(v * 100 - Math.round(v * 100)) > 0.01 ? 1 : 0); };
    if (f === "usd" || f === "usd0") return function (v) { return E.usd(v, v % 1 ? 2 : 0); };
    if (f === "pp1") return function (v) { return (v > 0 ? "+" : "") + E.nf(v, Math.abs(v - Math.round(v)) > 0.01 ? 1 : 0); };
    if (f === "vnd") return function (v) { return v >= 1000 ? E.nf(v / 1000) + (E.vi() ? " nghìn ₫" : "k ₫") : E.vnd(v); };
    return function (v) { return F(v, f); };
  }
  function el(tag, cls, txt) { var e = doc.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

  function fig(host) {
    var key = host.getAttribute("data-v3"), hero = !!host.closest(".v3-hero"), spec = null, sel = [], ctl, plot, leg, tab, first = true;
    function dark() { return hero && E.dark(); }
    function P() { return dark() ? PAL.dark : PAL.light; }
    function C(k) { return P()[k] || E.pcol(k, dark() ? "dark" : "light"); }
    E.get("data/ecommerce/v3/" + key + ".json").then(function (s) {
      spec = s; host.textContent = "";
      ctl = el("div", "v3-ctl"); leg = el("div", "v3-leg"); plot = el("div", "v3-svg"); tab = el("details", "v3-tab");
      [ctl, leg, plot, tab].forEach(function (x) { host.appendChild(x); });
      tab.appendChild(el("summary"));
      sel = (s.controls || []).map(function (c) { return c.options[0].k; });
      tab.addEventListener("toggle", function () { if (tab.open) table(); });
      controls(); draw();
      E.onLang(function () { controls(); draw(); }); E.onWidth(draw); if (doc.fonts && doc.fonts.status !== "loaded") doc.fonts.ready.then(draw); if (hero) E.onTheme(draw);
      window.addEventListener("ec-tab", function () { if (!plot.firstChild) draw(); });
    }).catch(function (e) { E.warn(e); host.textContent = ""; host.appendChild(el("p", "v3-fail", E.t("fail"))); });

    function controls() {
      ctl.textContent = ""; ctl.hidden = !(spec.controls || []).length;
      (spec.controls || []).forEach(function (c, i) {
        var g = el("div", "v3-c"); g.appendChild(el("span", "v3-cl", L(c.label)));
        if (c.options.length > 6) {
          var s = el("select", "ec-sel"); s.setAttribute("aria-label", L(c.label));
          c.options.forEach(function (o) { var x = el("option", null, L(o.label)); x.value = o.k; s.appendChild(x); }); s.value = sel[i];
          s.addEventListener("change", function () { sel[i] = s.value; draw(); }); g.appendChild(s);
        } else {
          var b = el("span", "v3-seg"); b.setAttribute("role", "group"); b.setAttribute("aria-label", L(c.label));
          c.options.forEach(function (o) {
            var t = el("button", null, L(o.label)); t.type = "button"; t.setAttribute("aria-pressed", String(sel[i] === o.k));
            t.addEventListener("click", function () {
              sel[i] = o.k; Array.prototype.forEach.call(b.children, function (q) { q.setAttribute("aria-pressed", String(q === t)); }); draw();
            });
            b.appendChild(t);
          });
          g.appendChild(b);
        }
        ctl.appendChild(g);
      });
    }
    function view() { return spec.views[sel.join("|")] || spec.views[""]; }
    function legend(items) {
      leg.textContent = ""; leg.hidden = !items.length;
      items.forEach(function (it) {
        var s = el("span", "v3-li"), k = el("i", "v3-k v3-k-" + (it.shape || "box")); k.style.setProperty("--k", it.col);
        s.appendChild(k); s.appendChild(doc.createTextNode(it.t)); leg.appendChild(s);
      });
    }
    function scale(ax, dom, r) {
      ax = ax || {}; var lo = ax.min != null ? ax.min : dom[0], hi = ax.max != null ? ax.max : dom[1];
      if (ax.type === "date") return d3.scaleUtc().domain(dom).range(r);
      if (ax.scale === "log") {
        if (!(lo > 0)) lo = Math.min.apply(null, (ax.ticks || [1]).filter(function (t) { return t > 0; }));
        return d3.scaleLog().domain([lo, hi]).range(r).clamp(true);
      }
      return d3.scaleLinear().domain([lo, hi]).range(r);
    }
    function ticks(ax, s, n) {
      if (!ax || !ax.ticks) return s.ticks(n);
      var d = s.domain(); return ax.ticks.filter(function (t) { return t >= +d[0] - 1e-9 && t <= +d[1] + 1e-9; });
    }
    function xaxis(g, s, ax, top, bot, W, l, r) {
      ax = ax || {};
      var p = P(), tv = ticks(ax, s, Math.max(3, Math.round((W - l - r) / 90))), f = ax.type === "date" ? function (d) { return d3.utcFormat(E.vi() ? "%-d/%-m" : "%-d %b")(d); } : tickF(ax.fmt), last = -1e9;
      tv.forEach(function (t) {
        var q = ax.tick_labels && ax.tick_labels[String(t)], s_ = q ? L(q) : f(t), x = s(t), w = String(s_).length * 6.4, end = x + w / 2 > W, beg = x - w / 2 < 0;
        g.append("line").attr("x1", x).attr("x2", x).attr("y1", top).attr("y2", bot).attr("stroke", p.grid);
        if ((end ? x - w : beg ? 0 : x - w / 2) < last + 8) return;      // a tick label that would touch the previous one is dropped
        last = end ? x : beg ? w : x + w / 2;
        g.append("text").attr("x", end ? W - 1 : beg ? 0 : x).attr("y", bot + 16).attr("text-anchor", end ? "end" : beg ? "start" : "middle").attr("fill", p.mut).text(s_);
      });
      if (ax.label) wrap(g.append("text").attr("x", l).attr("y", bot + 36).attr("fill", p.mut), L(ax.label), W - l);
    }
    function wrap(t, s, w, max) {   // greedy word wrap into tspans; returns the number of lines
      var x = t.attr("x"), line = [], n = 1, sp = t.append("tspan").attr("x", x);
      String(s).split(/\s+/).forEach(function (d) {
        line.push(d); sp.text(line.join(" "));
        if (line.length > 1 && sp.node().getComputedTextLength() > w && (!max || n < max)) {
          line.pop(); sp.text(line.join(" ")); line = [d]; n++; sp = t.append("tspan").attr("x", x).attr("dy", "1.2em").text(d);
        }
      });
      return n;
    }
    function svg(W, H) { return d3.select(plot).append("svg").attr("width", W).attr("height", H).attr("viewBox", "0 0 " + W + " " + H).attr("role", "img").attr("aria-label", L(spec.title)); }
    function tip(s, title, rows, col) {
      function show(ev) { E.card(ev.clientX, ev.clientY, title, rows, col); }
      s.on("pointermove", show).on("pointerdown", show).on("pointerleave", E.hideCard);
    }
    function measure(rows, W) {
      if (W < 560) return { phone: true, l: 4 };
      var s = d3.select(plot).append("svg").attr("width", 10).attr("height", 10), m = 0;
      rows.forEach(function (r) { m = Math.max(m, s.append("text").text(L(r.label)).node().getComputedTextLength()); });
      s.remove(); return { phone: false, l: Math.min(m, W * 0.27) + 18, two: m > W * 0.27 + 2 };
    }
    function nTxt(r) { return r.n != null ? "n = " + E.int(r.n) : ""; }
    function rowLabel(g, r, y, h, m) {
      var p = P(), n = nTxt(r), t = g.append("text").attr("x", 0).attr("fill", p.ink).attr("font-weight", r.bold ? 600 : 400);
      t.attr("paint-order", "stroke").attr("stroke", p.bg).attr("stroke-width", 3).attr("stroke-linejoin", "round");
      if (m.phone) { t.attr("y", y + 12).append("tspan").text(L(r.label)); if (n) { n = t.append("tspan").attr("dx", 8).attr("fill", p.mut).text(n); if (t.node().getComputedTextLength() + 8 > plot.clientWidth) n.remove(); } return; }
      var k = wrap(t, L(r.label), m.l - 16, 2); t.attr("y", y + h / 2 + 4 - (k - 1) * 7 - (n ? 6 : 0));
      if (n) g.append("text").attr("x", 0).attr("y", y + h / 2 + 12 + (k - 1) * 7).attr("fill", p.mut).attr("font-size", 10.5).text(n);
    }
    function grow(s, attr, from, to) {
      if (E.reduced() || !first) return s.attr(attr, to);
      s.attr(attr, from).transition().duration(650).ease(d3.easeCubicOut).attr(attr, to); return s;
    }
    function halo(t) { return t.attr("class", "v3-val").attr("fill", P().ink).attr("paint-order", "stroke").attr("stroke", P().bg).attr("stroke-width", 3).attr("stroke-linejoin", "round"); }
    function fewTxt(G, x, y) { G.append("text").attr("x", x).attr("y", y).attr("fill", P().mut).text(E.t("f3_few")); }
    function hitRow(G, y, h, W) { return G.append("rect").attr("x", 0).attr("y", y).attr("width", W).attr("height", h).attr("fill", "transparent"); }
    function ci(q, f) { return F(q.lo, f) + " – " + F(q.hi, f); }
    function yaxis(g, y, yx, l, W, r) {
      var p = P(), f = tickF(yx.fmt);
      ticks(yx, y, 5).forEach(function (q) {
        g.append("line").attr("x1", l).attr("x2", W - r).attr("y1", y(q)).attr("y2", y(q)).attr("stroke", p.grid);
        g.append("text").attr("x", l - 7).attr("y", y(q) + 4).attr("text-anchor", "end").attr("fill", p.mut).text(f(q));
      });
      if (yx.label) g.append("text").attr("x", 0).attr("y", 10).attr("fill", p.mut).text(L(yx.label));
    }

    var CH = {
      range: function (v, W) {
        var p = P(), rows = v.rows, m = measure(rows, W), hasD = rows.some(function (r) { return r.dist; }), dh = hasD ? (hero ? 48 : 30) : 0;
        var rh = (m.phone ? 20 : 0) + dh + (hero ? 42 : 34), top = m.phone ? 4 : 0, fm = v.x.fmt, ok = rows.filter(function (r) { return !r.few; });
        var s = scale(v.x, [0, d3.max(ok, function (r) { return r.p90; }) * 1.05], [m.l, W - 14]), g = svg(W, top + rows.length * rh + 58), band = v.show !== "median";
        xaxis(g, s, v.x, top, top + rows.length * rh, W, m.l, 14);
        rows.forEach(function (r, i) {
          var y = top + i * rh, G = g.append("g"), c = C(r.color || "main"), by = y + (m.phone ? 18 : 0) + dh + 10, bh = hero ? 14 : 12;
          rowLabel(G, r, m.phone ? y : y + dh * 0.5, m.phone ? 0 : rh - dh * 0.5, m);
          if (r.few) { fewTxt(G, m.l, by + 10); return; }
          if (r.dist) {
            var mx = d3.max(r.dist, function (d) { return d[1]; }), lo = s.domain()[0];
            r.dist.forEach(function (d) {
              if (!(d[1] > 0)) return;
              var X = s(v.x.scale === "log" ? Math.max(d[0], lo) : d[0]), nx = s((v.x.scale === "log" ? Math.max(d[0], lo) : d[0]) + 1) - X, bw = Math.max(1.6, Math.min(9, nx * 0.7)), h = Math.max(0.8, d[1] / mx * (dh - 6));
              var q = G.append("rect").attr("x", X - bw / 2).attr("width", bw).attr("rx", Math.min(1.5, bw / 3)).attr("fill", c).attr("opacity", 0.6);
              grow(q, "height", 0, h); q.attr("y", by - 3 - h);
            });
          }
          if (band) {
            var a = s(r.p10), b = s(r.p90);
            grow(G.append("rect").attr("x", a).attr("y", by).attr("height", bh).attr("rx", bh / 2).attr("fill", c).attr("opacity", 0.3), "width", 0, Math.max(bh, b - a));
            if (r.p25 != null && r.p75 != null) grow(G.append("rect").attr("x", s(r.p25)).attr("y", by).attr("height", bh).attr("rx", bh / 2).attr("fill", c).attr("opacity", 0.55), "width", 0, Math.max(2, s(r.p75) - s(r.p25)));
          }
          var mid = s(r.p50), lab = F(r.p50, fm), right = mid + 14 + lab.length * 7.4 < W - 2;
          G.append("circle").attr("cx", mid).attr("cy", by + bh / 2).attr("r", hero ? 8 : 6).attr("fill", c).attr("stroke", p.bg).attr("stroke-width", 2);
          halo(G.append("text").attr("x", right ? mid + 13 : mid - 13).attr("text-anchor", right ? "start" : "end").attr("y", by + bh / 2 + 4.5)).text(lab);
          tip(hitRow(G, y, rh, W), L(r.label), [[E.t("f3_med"), lab], r.lo != null ? [E.t("f3_ci"), ci(r, fm)] : null,
            r.p25 != null ? [E.t("f3_mid"), F(r.p25, fm) + " – " + F(r.p75, fm)] : null, [E.t("f3_80"), F(r.p10, fm) + " – " + F(r.p90, fm)], ["n", E.int(r.n)]], c);
        });
        var k0 = ok[0] ? ok[0].color || "main" : "main", c0 = C(ok.every(function (r) { return (r.color || "main") === k0; }) ? k0 : "cmp");
        legend([{ t: E.t("f3_med"), col: c0, shape: "dot" }].concat(band ? [{ t: E.t("f3_80"), col: c0, shape: "band" }] : [],
          band && ok.some(function (r) { return r.p25 != null; }) ? [{ t: E.t("f3_mid"), col: c0, shape: "mid" }] : [], hasD ? [{ t: E.t("f3_dist"), col: c0, shape: "cols" }] : []));
      },
      bars: function (v, W, dots) {
        var p = P(), rows = v.rows, S = v.series, m = measure(rows, W), fm = v.x.fmt, bh = dots || S.length < 3 ? 16 : rows.some(function (r) { return (r.values || []).some(function (q) { return q.lo != null; }); }) ? 15 : 12, lh = m.phone ? 18 : 0, far;
        var rh = Math.max(lh + S.length * (bh + 2) + (dots ? 8 : 14), m.phone ? 0 : m.two ? 48 : 34), all = [];
        rows.forEach(function (r) { (r.values || []).forEach(function (q) { if (q.v != null) { all.push(q.v); if (q.lo != null) all.push(q.lo, q.hi); } }); });
        if (v.ref) all.push(v.ref.v);
        var ext = d3.extent(all), pad = (ext[1] - ext[0]) * 0.08, neg = ext[0] < 0, lo = neg ? ext[0] - pad : dots && v.x.scale === "log" ? ext[0] * 0.9 : 0, PR = Math.max(62, 14 + 7.6 * d3.max(rows, function (r) { return d3.max(r.values || [], function (q) { return q.v == null ? 0 : F(q.v, fm).length; }) || 0; })), top = v.ref ? 20 : 4;
        var s = scale(v.x, [lo, Math.max(ext[1] + (dots ? pad : 0), 0)], [m.l + (neg && !dots ? 44 : 0), W - PR]), H = rows.length * rh, g = svg(W, top + H + 58), z = v.x.scale === "log" ? s.range()[0] : s(Math.max(0, s.domain()[0]));
        var body = g.append("g").attr("transform", "translate(0," + top + ")"); xaxis(body, s, v.x, 0, H, W, m.l, PR);
        // an interval that runs well past its bar: the value stays at the bar end and the interval line passes under the text
        far = !dots && rows.some(function (r) { return (r.values || []).some(function (q) { return q.v != null && q.lo != null && (q.v < 0 ? s(q.v) - s(q.lo) : s(q.hi) - s(q.v)) > 14; }); });
        if (neg) body.append("line").attr("x1", z).attr("x2", z).attr("y1", 0).attr("y2", H).attr("stroke", p.mut);
        if (v.ref) {
          var rx = s(v.ref.v); g.append("line").attr("x1", rx).attr("x2", rx).attr("y1", 14).attr("y2", top + H).attr("stroke", p.mut).attr("stroke-width", 1.5).attr("stroke-dasharray", "6 4");
          g.append("text").attr("x", rx).attr("y", 10).attr("text-anchor", rx > W * 0.65 ? "end" : rx < W * 0.35 ? "start" : "middle").attr("fill", p.mut).text(L(v.ref.label));
        }
        var vl = g.append("g").attr("transform", "translate(0," + top + ")").attr("pointer-events", "none");   // values stand above the reference line
        rows.forEach(function (r, i) {
          var y = i * rh, G = body.append("g"), info = []; rowLabel(G, r, y, rh - 4, m);
          if (r.few) { fewTxt(G, m.l, y + lh + 17); return; }
          var off = Math.max(5, (rh - lh - S.length * (bh + 2)) / 2);
          S.forEach(function (se, j) {
            var q = r.values.filter(function (o) { return o.s === se.k; })[0], yy = y + lh + (m.phone ? 5 : off) + j * (bh + 2); if (!q) return;
            if (q.v == null) { fewTxt(G, m.l + 2, yy + bh - 3); return; }
            var c = C(q.color || (S.length === 1 && r.color) || se.color || "c" + (j + 1)), X = s(q.v), end = X, cy = yy + bh / 2, ly = far ? yy + bh - 2 : cy;
            if (dots) {
              if (q.lo != null) { G.append("line").attr("x1", s(q.lo)).attr("x2", s(q.hi)).attr("y1", cy).attr("y2", cy).attr("stroke", c).attr("stroke-width", 2.5).attr("opacity", 0.55); end = Math.max(X, s(q.hi)); }
              G.append("circle").attr("cx", X).attr("cy", cy).attr("r", 5.5).attr("fill", c).attr("stroke", p.bg).attr("stroke-width", 2);
            } else {
              grow(G.append("rect").attr("x", Math.min(z, X)).attr("y", yy).attr("height", bh).attr("rx", 3).attr("fill", c), "width", 0, Math.max(1, Math.abs(X - z)));
              if (q.lo != null) { G.append("line").attr("x1", s(q.lo)).attr("x2", s(q.hi)).attr("y1", ly).attr("y2", ly).attr("stroke", p.ink).attr("stroke-width", 1.2).attr("opacity", 0.75); if (!far) end = Math.max(X, s(q.hi)); }
            }
            var left = q.v < 0 && !dots, lx = left ? Math.min(X, q.lo != null && !far ? s(q.lo) : X) - 6 : Math.max(end, dots ? -1e9 : z) + 8;
            var vt = halo(vl.append("text").attr("x", lx).attr("y", far ? ly - 3 : cy + 4).attr("text-anchor", left ? "end" : "start")).text(F(q.v, fm));
            if (v.ref && !dots) {   // the reference line stops behind a value it would cross
              var tw = vt.node().getComputedTextLength(), x0 = left ? lx - tw : lx, rq = s(v.ref.v);
              if (rq > x0 - 3 && rq < x0 + tw + 3) vl.insert("rect", function () { return vt.node(); }).attr("x", rq - 2).attr("width", 4).attr("y", yy).attr("height", bh - 3).attr("fill", p.bg);
            }
            info.push([L(se.label), F(q.v, fm) + (q.lo != null ? " (" + ci(q, fm) + ")" : "")]); if (q.n != null) info.push(["n", E.int(q.n)]);
          });
          if (r.n != null) info.push(["n", E.int(r.n)]);
          tip(hitRow(G, y, rh, W), L(r.label), info, S.length === 1 ? C(r.color || S[0].color || "main") : null);
        });
        legend(S.length > 1 ? S.map(function (q, j) { return { t: L(q.label), col: C(q.color || "c" + (j + 1)), shape: dots ? "dot" : "box" }; }) : []);
      },
      dots: function (v, W) { CH.bars(v, W, true); },
      stack: function (v, W) {
        var p = P(), rows = v.rows, S = v.series, m = measure(rows, W), fm = v.x.fmt, bh = hero ? 30 : 24, lh = m.phone ? 18 : 0, rh = lh + bh + 14, H = rows.length * rh, tot = v.total, PR = tot ? 72 : 12;
        var s = scale(v.x, [0, d3.max(rows, function (r) { return r.few ? 0 : d3.sum(r.parts); })], [m.l, W - PR]), g = svg(W, H + 60); xaxis(g, s, v.x, 0, H, W, m.l, PR);
        rows.forEach(function (r, i) {
          var y = i * rh, G = g.append("g"), yy = y + (lh || 5), acc = 0; rowLabel(G, r, y, bh + 10, m);
          if (r.few) { fewTxt(G, m.l, yy + 15); return; }
          r.parts.forEach(function (q, j) {
            var a = s(acc), w = Math.max(0, s(acc + (q || 0)) - a - 2), c = C(S[j].color || "c" + (j + 1)); acc += q || 0; if (w <= 0) return;
            grow(G.append("rect").attr("x", a).attr("y", yy).attr("height", bh).attr("rx", 3).attr("fill", c), "width", 0, w);
            var t = F(q, fm); if (w > t.length * 7.2 + 12) G.append("text").attr("x", a + 7).attr("y", yy + bh / 2 + 4).attr("class", "v3-val").attr("fill", d3.lab(c).l > 58 ? "#0b1620" : "#ffffff").text(t);
          });
          if (tot) halo(G.append("text").attr("x", s(acc) + 6).attr("y", yy + bh / 2 + 4)).text(F(acc, fm));
          tip(hitRow(G, y, rh, W), L(r.label), S.map(function (q, j) { return [L(q.label), F(r.parts[j], fm)]; }).concat([["n", E.int(r.n)]]));
        });
        legend(S.map(function (q, j) { return { t: L(q.label), col: C(q.color || "c" + (j + 1)) }; }));
      },
      cols: function (v, W) {
        var p = P(), S = v.series, n = v.cats.length, yx = v.y || { fmt: "pct" }, fm = yx.fmt || "pct", all = d3.merge(S.map(function (q) { return q.v; })).filter(function (q) { return q != null; });
        var H = hero ? 390 : 300, l = 50, b = 54, t = 24, x = d3.scaleBand().domain(d3.range(n)).range([l, W - 6]).padding(0.22), y = d3.scaleLinear().domain([Math.min(0, d3.min(all)), d3.max(all) * 1.08]).range([H - b, t]), g = svg(W, H);
        yaxis(g, y, yx, l, W, 0);
        var bw = Math.min(34, x.bandwidth() / S.length - 2), every = Math.max(1, Math.ceil(d3.max(v.cats, function (c) { return L(c).length; }) * 6.8 / x.step()));
        v.cats.forEach(function (c, i) {
          var cx = x(i) + x.bandwidth() / 2, G = g.append("g"); if (i % every === 0) G.append("text").attr("x", cx).attr("y", H - b + 16).attr("text-anchor", "middle").attr("fill", p.mut).text(L(c));
          S.forEach(function (q, j) {
            var h = q.v[i]; if (h == null) return; var X = cx + (j - S.length / 2) * (bw + 2) + 1;
            G.append("rect").attr("x", X).attr("width", Math.max(1, bw)).attr("rx", 2).attr("fill", C(q.color || "c" + (j + 1))).attr("y", Math.min(y(0), y(h))).attr("height", Math.abs(y(0) - y(h)));
            if (n * S.length <= 14 && bw > 26) G.append("text").attr("x", X + bw / 2).attr("y", Math.min(y(0), y(h)) - 5).attr("text-anchor", "middle").attr("class", "v3-val").attr("fill", p.ink).text(F(h, fm));
          });
          tip(G.append("rect").attr("x", x(i) - x.step() * 0.11).attr("width", x.step()).attr("y", t).attr("height", H - b - t).attr("fill", "transparent"), L(c), S.map(function (q) { return [L(q.label), F(q.v[i], fm)]; }));
        });
        if (v.x && v.x.label) wrap(g.append("text").attr("x", l).attr("y", H - 16).attr("fill", p.mut), L(v.x.label), W - l);
        legend(S.length > 1 ? S.map(function (q, j) { return { t: L(q.label), col: C(q.color || "c" + (j + 1)) }; }) : []);
      },
      lines: function (v, W) {
        var p = P(), dt = v.x.type === "date", yx = v.y || {}, H = hero ? 440 : W < 560 ? 300 : 340, l = 52, r = 14, t = 24, b = 54;
        var S = v.series.map(function (q, j) { return { label: q.label, dash: q.dash, col: C(q.color || "c" + (j + 1)), pts: q.pts.map(function (o) { return [dt ? new Date(o[0] + "T00:00:00Z") : o[0], o[1], o[2], o[3]]; }) }; });
        var A = d3.merge(S.map(function (q) { return q.pts; })), ys = d3.merge(A.map(function (o) { return [o[1], o[2], o[3]]; })).filter(function (q) { return q != null; }), xs = Array.from(new Set(A.map(function (o) { return +o[0]; }))).sort(d3.ascending);
        var x = scale(v.x, d3.extent(A, function (o) { return o[0]; }), [l + 6, W - r - 6]), y = scale(yx, [yx.scale === "log" ? d3.min(ys) : Math.min(0, d3.min(ys)), d3.max(ys) * 1.06], [H - b, t]), g = svg(W, H);
        yaxis(g, y, yx, l, W, r);
        var axg = g.append("g"); xaxis(axg, x, dt ? Object.assign({}, v.x, { ticks: xs.map(function (q) { return new Date(q); }) }) : v.x, H - b, H - b, W, l, r); axg.selectAll("line").remove();
        if (v.vline) {
          var q0 = x(dt ? new Date(v.vline.x + "T00:00:00Z") : v.vline.x), rt = q0 > W * 0.6; g.append("line").attr("x1", q0).attr("x2", q0).attr("y1", t).attr("y2", H - b).attr("stroke", p.mut).attr("stroke-width", 1.5).attr("stroke-dasharray", "6 4");
          g.append("text").attr("x", q0 + (rt ? -5 : 5)).attr("text-anchor", rt ? "end" : "start").attr("y", t + 10).attr("fill", p.mut).text(L(v.vline.label));
        }
        S.forEach(function (q) {
          var X = function (o) { return x(o[0]); };
          if (q.pts.some(function (o) { return o[2] != null; })) g.append("path").attr("fill", q.col).attr("opacity", 0.13).attr("d", d3.area().defined(function (o) { return o[2] != null; }).x(X).y0(function (o) { return y(o[2]); }).y1(function (o) { return y(o[3]); })(q.pts));
          g.append("path").attr("fill", "none").attr("stroke", q.col).attr("stroke-width", 2.2).attr("stroke-linejoin", "round").attr("stroke-linecap", "round").attr("stroke-dasharray", q.dash ? "6 5" : null)
            .attr("d", d3.line().defined(function (o) { return o[1] != null; }).x(X).y(function (o) { return y(o[1]); })(q.pts));
          if (q.pts.length <= 16) q.pts.forEach(function (o) { if (o[1] != null) g.append("circle").attr("cx", x(o[0])).attr("cy", y(o[1])).attr("r", 4).attr("fill", q.col).attr("stroke", p.bg).attr("stroke-width", 2); });
        });
        var cur = g.append("line").attr("y1", t).attr("y2", H - b).attr("stroke", p.mut).attr("opacity", 0), tol = dt ? 1 : (x.domain()[1] - x.domain()[0]) / 40;
        function mv(ev) {
          var px = d3.pointer(ev, g.node())[0], best = xs[d3.minIndex(xs, function (q) { return Math.abs(x(q) - px); })]; cur.attr("x1", x(best)).attr("x2", x(best)).attr("opacity", 0.6);
          E.card(ev.clientX, ev.clientY, dt ? E.date(new Date(best).toISOString()) : L(v.x.label) + ": " + F(best, v.x.fmt), S.map(function (q) { var o = q.pts[d3.minIndex(q.pts, function (z) { return Math.abs(+z[0] - best); })]; return o && Math.abs(+o[0] - best) <= tol ? [L(q.label), F(o[1], yx.fmt)] : null; }));
        }
        g.append("rect").attr("x", l).attr("y", t).attr("width", W - l - r).attr("height", H - t - b).attr("fill", "transparent").on("pointermove", mv).on("pointerdown", mv).on("pointerleave", function () { cur.attr("opacity", 0); E.hideCard(); });
        legend(S.length > 1 ? S.map(function (q) { return { t: L(q.label), col: q.col, shape: q.dash ? "dash" : "line" }; }) : []);
      },
      scatter: function (v, W) {
        var p = P(), H = hero ? 470 : W < 560 ? 330 : 380, l = 56, r = 14, t = 24, b = 54, A = d3.merge(v.series.map(function (q) { return q.pts; })), yx = v.y || {};
        var x = scale(v.x, d3.extent(A, function (o) { return o[0]; }), [l + 6, W - r - 6]), y = scale(yx, d3.extent(A, function (o) { return o[1]; }), [H - b, t]), g = svg(W, H);
        yaxis(g, y, yx, l, W, r); xaxis(g, x, v.x, t, H - b, W, l, r);
        v.series.forEach(function (q, j) {
          var c = C(q.color || "c" + (j + 1));
          q.pts.forEach(function (o) {
            tip(g.append("circle").attr("cx", x(o[0])).attr("cy", y(o[1])).attr("r", A.length > 600 ? 3 : 4.4).attr("fill", c).attr("fill-opacity", 0.45).attr("stroke", c).attr("stroke-width", 0.8), L(q.label), [[L(v.x.label), F(o[0], v.x.fmt)], [L(yx.label), F(o[1], yx.fmt)]], c);
          });
        });
        if (v.fit) g.append("path").attr("fill", "none").attr("stroke", p.ink).attr("stroke-width", 2).attr("pointer-events", "none").attr("d", d3.line().x(function (o) { return x(o[0]); }).y(function (o) { return y(o[1]); })(v.fit));
        legend((v.series.length > 1 ? v.series.map(function (q, j) { return { t: L(q.label), col: C(q.color || "c" + (j + 1)), shape: "dot" }; }) : []).concat(v.fit && v.fit_label ? [{ t: L(v.fit_label), col: p.ink, shape: "line" }] : []));
      },
      table: function (v) { legend([]); plot.appendChild(mkTable(v.head.map(L), v.body.map(function (r) { return r.map(function (c) { return c == null ? "–" : typeof c === "number" ? F(c) : L(c); }); }))); }
    };
    function mkTable(head, body) {
      var w = el("div", "v3-tw"), T = el("table", "ec-tab v3-t"), h = el("thead"), tr = el("tr"), b = el("tbody");
      head.forEach(function (x) { tr.appendChild(el("th", null, x)); }); h.appendChild(tr); T.appendChild(h);
      body.forEach(function (r) { var q = el("tr"); r.forEach(function (x, i) { q.appendChild(el(i ? "td" : "th", i ? "n" : null, x)); }); b.appendChild(q); });
      T.appendChild(b); w.appendChild(T); return w;
    }
    function table() {   // the numbers of the current view
      var v = view(), c = v.chart || spec.chart, fx = v.x && v.x.fmt, fy = v.y && v.y.fmt, old = tab.querySelector(".v3-tw"), head, body = []; if (old) old.remove();
      function pick(r, s) { return (r.values || []).filter(function (o) { return o.s === s.k; })[0]; }
      var sl = (v.series || []).map(function (s) { return L(s.label); });
      if (c === "range") { head = ["", "p10", "p25", E.t("f3_med"), "p75", "p90", "n"]; body = v.rows.map(function (r) { return r.few ? [L(r.label), E.t("f3_few")] : [L(r.label), F(r.p10, fx), F(r.p25, fx), F(r.p50, fx), F(r.p75, fx), F(r.p90, fx), E.int(r.n)]; }); }
      else if (c === "bars" || c === "dots") {
        head = [""].concat(sl, ["n"]);
        body = v.rows.map(function (r) {
          return r.few ? [L(r.label), E.t("f3_few")] : [L(r.label)].concat(v.series.map(function (s) { var q = pick(r, s); return !q || q.v == null ? "–" : F(q.v, fx) + (q.lo != null ? " (" + ci(q, fx) + ")" : ""); }),
            [r.n != null ? E.int(r.n) : v.series.map(function (s) { var q = pick(r, s); return q && q.n != null ? E.int(q.n) : "–"; }).join(" / ")]);
        });
      } else if (c === "stack") { head = [""].concat(sl, ["n"]); body = v.rows.map(function (r) { return r.few ? [L(r.label), E.t("f3_few")] : [L(r.label)].concat(r.parts.map(function (q) { return F(q, fx); }), [E.int(r.n)]); }); }
      else if (c === "cols") { head = [v.x ? L(v.x.label) : ""].concat(sl); body = v.cats.map(function (k, i) { return [L(k)].concat(v.series.map(function (s) { return F(s.v[i], fy || "pct"); })); }); }
      else if (c === "lines") {
        var dt = v.x.type === "date", xs = Array.from(new Set(d3.merge(v.series.map(function (s) { return s.pts.map(function (o) { return o[0]; }); })))).sort(d3.ascending);
        if (xs.length > 24) xs = xs.filter(function (q, i) { return i % Math.ceil(xs.length / 20) === 0 || i === xs.length - 1; });
        head = [L(v.x.label)].concat(sl); body = xs.map(function (q) { return [dt ? E.date(q) : F(q, fx)].concat(v.series.map(function (s) { var o = s.pts.filter(function (z) { return z[0] === q; })[0]; return o ? F(o[1], fy) : "–"; })); });
      }
      if (body.length) tab.appendChild(mkTable(head, body));
    }
    function draw() {
      if (!spec) return; var v = view(), c = v.chart || spec.chart, W = Math.floor(plot.clientWidth); if (W < 40) return;
      E.hideCard(); plot.textContent = ""; CH[c](v, Math.min(W, hero ? 1200 : 960)); first = false;
      tab.hidden = c === "table" || c === "scatter"; tab.firstChild.textContent = E.t("f3_tab"); if (tab.open) table();
    }
  }
  function init() {
    doc.querySelectorAll(".v3-hero .v3-theme").forEach(function (h) { E.themeSwitch(h); });
    doc.querySelectorAll("[data-v3]").forEach(function (h) { E.whenSeen(h, function () { fig(h); }); });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
