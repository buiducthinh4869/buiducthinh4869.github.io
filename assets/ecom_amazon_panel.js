/* E-commerce atlas, Amazon chapter: the 2D panel (EC.am.panel), one group in full.
   Used by hero step 4 (the timed tour), hero step 5 (Explore) and Seller insights A1.
   A group with >= 20 pages: its layers as shaded areas on one log US$ axis (price light, + shipping or + import fee darker, landed darkest),
   medians marked and labelled; a group with 5-19 pages: three lanes of dots with their medians. Hover anywhere on the axis: the share of
   pages below that price for each visible layer (empirical, from the per-page prices). Side panel: pages, medians, landed / price, share with
   no import fee. Colours: the group's shades in the current theme (A.shade); the panel redraws on theme and language changes by its owner.
   p = A.panel(host, {D: A.hero() result, th: () => "light"|"dark", side: true}); p.set(k, vis) with k a group key (-1 = all items) and
   vis = {p, ps, pi, psi: 0|1}; p.setVis(vis) only fades layers (CSS transition); p.draw() redraws. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am;
  if (!E || !A || !A.svg) return;
  E.add({
    pn_how: "How to read: each shape shows how this group's prices spread on a log scale: the taller it is, the more pages sit at that price. The three shades add shipping and the import fee to the price; the vertical lines are medians. Point anywhere on the axis to read the share of pages below that price.",
    pn_how_pts: "How to read: each dot is one product page, on a log price scale. The three lanes add shipping and the import fee to the price; the vertical lines are medians. This group has few pages, so dots and medians are shown instead of a shape.",
    pn_n: "Product pages", pn_ratio: "Landed ÷ price, median", pn_zero: "Pages with no import fee", pn_med: "median", pn_all: "All items",
    pn_share: "{p} of pages below", pn_at: "Price", pn_gap: "{v} on top of the price",
    pn_lp: "Price", pn_lps: "+ Shipping", pn_lpi: "+ Import fee", pn_lpsi: "Landed",
    pn_few: "{n} pages: dots and medians only", pn_dens: "{n} pages"
  }, {
    pn_how: "Cách đọc: mỗi hình cho thấy giá của nhóm này phân bố ra sao trên thang log: hình càng cao thì càng nhiều trang có giá đó. Ba sắc độ lần lượt cộng phí gửi và phí nhập khẩu vào giá; các đường thẳng đứng là trung vị. Rê chuột lên trục để đọc tỷ lệ trang có giá thấp hơn mức đó.",
    pn_how_pts: "Cách đọc: mỗi chấm là một trang sản phẩm, trên thang giá log. Ba làn lần lượt cộng phí gửi và phí nhập khẩu vào giá; các đường thẳng đứng là trung vị. Nhóm này có ít trang, nên hình hiện chấm và trung vị thay cho hình dạng.",
    pn_n: "Trang sản phẩm", pn_ratio: "Tổng tới nơi ÷ giá, trung vị", pn_zero: "Trang không có phí nhập khẩu", pn_med: "trung vị", pn_all: "Tất cả",
    pn_share: "{p} số trang có giá thấp hơn", pn_at: "Giá", pn_gap: "{v} cộng thêm vào giá",
    pn_lp: "Giá", pn_lps: "+ Phí gửi", pn_lpi: "+ Phí nhập khẩu", pn_lpsi: "Tới nơi",
    pn_few: "{n} trang: chỉ hiện chấm và trung vị", pn_dens: "{n} trang"
  });
  var ALL = ["p", "ps", "pi", "psi"];

  A.panel = function (host, o) {
    var D = o.D, th = o.th || function () { return E.theme(); }, root = A.el("div", "am-pn"), head = A.el("div", "am-pn-head"), body = A.el("div", "am-pn-body");
    var main = A.el("div", "am-pn-main"), side = o.side === false ? null : A.el("div", "am-pn-side"), how = A.el("p", "am-pn-how");
    root.appendChild(head); body.appendChild(main); if (side) body.appendChild(side); root.appendChild(body); root.appendChild(how); host.appendChild(root);
    var st = { k: null, vis: { p: 1, ps: 1, pi: 0, psi: 1 }, W: 0, svg: null, X: null, lay: {}, side: {}, cx: null };
    var gr = D.grid, ax = D.axis, gi0 = Math.max(0, Math.ceil((ax.lo - gr.lo) / gr.step - 1e-9)), gi1 = Math.floor((ax.hi - gr.lo) / gr.step + 1e-9);
    function grp(k) { return k === -1 ? D.ALL : D.by[k]; }
    function lname(ly, long) { return E.t((long ? "l_" : "pn_l") + ly); }

    function draw() {
      var g = grp(st.k); if (!g) return;
      var T = th(), P = A.PAL[T], phone = window.innerWidth < 600, ci = g.k === -1 ? 9 : g.ci;     // all items: the neutral grey ramp
      var W = Math.max(260, Math.floor(main.getBoundingClientRect().width || 600)), ml = 12, mr = 12, mt = 66, mb = phone ? 50 : 56, H = phone ? 320 : 352, hh = H - mt - mb, base = mt + hh;
      var X = function (lg) { return ml + (W - ml - mr) * (lg - ax.lo) / (ax.hi - ax.lo); };
      st.W = W; st.X = X; st.lay = {};
      main.textContent = "";
      var svg = A.svg("svg", { "class": "am-svg am-pnsvg", viewBox: "0 0 " + W + " " + H, width: W, height: H, role: "img" });
      var nm = g.k === -1 ? E.t("pn_all") : A.gname(g);
      svg.setAttribute("aria-label", nm + ": " + lname("p", true) + " " + E.usd(g.med.p) + ", " + lname("psi", true) + " " + E.usd(g.med.psi));
      var gg = A.svg("g", { "class": "am-gr" });
      A.axTicks(ax.lo, ax.hi, phone).forEach(function (v) {
        var x = X(Math.log10(v));
        gg.appendChild(A.svg("line", { x1: x, x2: x, y1: mt - 4, y2: base, stroke: P.grid, "stroke-width": 1 }));
        svg.appendChild(A.svg("text", { x: x, y: base + 17, "text-anchor": "middle", "class": "am-tk", fill: P.muted }, A.tick(v)));
      });
      svg.appendChild(gg);
      svg.appendChild(A.svg("text", { x: ml + (W - ml - mr) / 2, y: base + (phone ? 38 : 40), "text-anchor": "middle", "class": "am-at", fill: P.muted }, E.t(phone ? "ax_short" : "ax_title")));
      var isDens = g.kind === "dens" || g.k === -1, laneH = hh / 3, dmax = 0;
      if (isDens) {
        ALL.forEach(function (ly) { var d = E.dens(g.dens[ly]); for (var q = gi0; q <= gi1; q++) if (d[q] > dmax) dmax = d[q]; });
        svg.appendChild(A.svg("line", { x1: ml, x2: W - mr, y1: base, y2: base, stroke: P.axis, "stroke-width": 1 }));
      }
      ALL.forEach(function (ly) {
        var j = A.LJ[ly], col = A.shade(ci, ly, T), edge = A.edge(ci, ly, T), lg = A.svg("g", { "class": "am-lyr", "data-ly": ly }), med = g.med[ly], mx = X(Math.log10(med));
        lg.style.opacity = st.vis[ly] ? 1 : 0;
        var yTop = 14 + j * 17, yLane = mt + (j + 0.5) * laneH;
        if (isDens) {
          var d = E.dens(g.dens[ly]), up = "", q, x, y;
          for (q = gi0; q <= gi1; q++) { x = X(gr.lo + q * gr.step); y = base - hh * 0.96 * d[q] / dmax; up += (q === gi0 ? "M" : "L") + x.toFixed(1) + "," + y.toFixed(1); }
          lg.appendChild(A.svg("path", { d: up + "L" + X(gr.lo + gi1 * gr.step).toFixed(1) + "," + base + "L" + X(gr.lo + gi0 * gr.step).toFixed(1) + "," + base + "Z", fill: col, "fill-opacity": j === 0 ? 0.94 : 0.88, "class": "am-ar" }));
          lg.appendChild(A.svg("path", { d: up, fill: "none", stroke: edge, "stroke-width": 1.4, "stroke-linejoin": "round" }));
          lg.appendChild(A.svg("line", { x1: mx, x2: mx, y1: yTop + 4, y2: base, stroke: edge, "stroke-width": 1.6, "stroke-dasharray": "5 3" }));
        } else {
          lg.appendChild(A.svg("line", { x1: ml, x2: W - mr, y1: yLane + 16, y2: yLane + 16, stroke: P.grid, "stroke-width": 1 }));
          lg.appendChild(A.svg("text", { x: ml + 2, y: yLane - 14, "class": "am-tk", fill: P.muted }, lname(ly)));
          g.pts.forEach(function (pp, q) {
            var jit = ((((q * 2654435761) >>> 0) % 1000) / 1000 - 0.5) * 20;
            lg.appendChild(A.svg("circle", { cx: X(Math.log10(pp[ALL.indexOf(ly)])), cy: yLane + 2 + jit, r: 4.6, fill: col, stroke: edge, "stroke-width": 1, "fill-opacity": 0.92 }));
          });
          lg.appendChild(A.svg("line", { x1: mx, x2: mx, y1: yTop + 4, y2: yLane + 16, stroke: edge, "stroke-width": 1.6, "stroke-dasharray": "5 3" }));
        }
        var txt = lname(ly) + " " + E.usd(med), right = mx > W * 0.7, tx = right ? mx - 6 : mx + 6;
        var tl = A.svg("text", { x: tx, y: yTop, "text-anchor": right ? "end" : "start", "class": "am-ml", fill: T === "dark" ? A.mix(col, "#ffffff", 0.4) : edge }, txt);
        tl.setAttribute("style", "fill:" + tl.getAttribute("fill") + ";paint-order:stroke;stroke:" + P.bg + ";stroke-width:3px;stroke-linejoin:round");
        lg.appendChild(tl);
        svg.appendChild(lg); st.lay[ly] = lg;
      });
      // hover: crosshair + shares
      var cx = A.svg("line", { y1: mt - 4, y2: base, stroke: P.ink, "stroke-width": 1, opacity: 0, "pointer-events": "none" });
      svg.appendChild(cx); st.cx = cx;
      var hit = A.svg("rect", { x: ml, y: mt - 6, width: W - ml - mr, height: hh + 8, fill: "transparent", "class": "am-hit2" });
      function at(ev) {
        var r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * (W / r.width), lg = ax.lo + (px - ml) / (W - ml - mr) * (ax.hi - ax.lo);
        if (lg < ax.lo || lg > ax.hi) { out(); return; }
        var v = Math.pow(10, lg), rows = [];
        ALL.forEach(function (ly) { if (st.vis[ly]) rows.push([lname(ly), E.t("pn_share", { p: E.pct(A.below(g.v[ly], v)) })]); });
        cx.setAttribute("x1", px); cx.setAttribute("x2", px); cx.setAttribute("opacity", 0.55);
        E.card(ev.clientX, ev.clientY, E.t("pn_at") + " " + E.usd(v, v < 100 ? 2 : 0), rows, A.shade(ci, 1, "light"));
        if (o.onHover) o.onHover(v);
      }
      function out() { cx.setAttribute("opacity", 0); E.hideCard(); }
      hit.addEventListener("pointermove", at); hit.addEventListener("pointerdown", at); hit.addEventListener("pointerleave", out);
      svg.appendChild(hit);
      main.appendChild(svg); st.svg = svg;
      // head: title + legend
      head.textContent = "";
      var h = A.el("p", "am-pn-t");
      var sw0 = A.el("span", "am-pn-sw"); sw0.style.background = A.shade(ci, 1, T); h.appendChild(sw0);
      h.appendChild(A.el("b", null, nm)); h.appendChild(A.el("span", "am-pn-n", " · " + E.t(isDens ? "pn_dens" : "pn_few", { n: E.int(g.n) })));
      head.appendChild(h);
      var lgd = A.el("p", "am-pn-lg");
      [["p", 0], ["ps", 1], ["pi", 1], ["psi", 2]].forEach(function (it) {
        var s = A.el("span", "am-pn-li"), sw = A.el("i"); sw.style.background = A.shade(ci, it[1], T); sw.style.borderColor = A.edge(ci, it[1], T);
        s.appendChild(sw); s.appendChild(document.createTextNode(lname(it[0]))); lgd.appendChild(s); st.lay["lg_" + it[0]] = s;
      });
      head.appendChild(lgd);
      how.textContent = E.t(isDens ? "pn_how" : "pn_how_pts");
      // side panel
      if (side) {
        side.textContent = ""; st.side = {};
        var dl = A.el("dl", "am-sd");
        function row(key, lab, val, col) {
          var d1 = A.el("dt"), d2 = A.el("dd", null, val);
          if (col) { var s = A.el("i", "am-pn-sw"); s.style.background = col; d1.appendChild(s); }
          d1.appendChild(document.createTextNode(lab)); dl.appendChild(d1); dl.appendChild(d2); st.side[key] = [d1, d2];
        }
        row("n", E.t("pn_n"), E.int(g.n));
        row("p", lname("p") + " · " + E.t("pn_med").toLowerCase(), E.usd(g.med.p), A.shade(ci, 0, T));
        row("ps", lname("ps", false) + " · " + E.t("pn_med").toLowerCase(), E.usd(g.med.ps), A.shade(ci, 1, T));
        row("pi", lname("pi") + " · " + E.t("pn_med").toLowerCase(), E.usd(g.med.pi), A.shade(ci, 1, T));
        row("psi", lname("psi") + " · " + E.t("pn_med").toLowerCase(), E.usd(g.med.psi), A.shade(ci, 2, T));
        row("r", E.t("pn_ratio"), E.times(g.ratio_p50));
        row("z", E.t("pn_zero"), E.pct(g.zero_import));
        side.appendChild(dl);
      }
      setVis(st.vis, true);
    }
    function setVis(v, now) {
      st.vis = { p: v.p ? 1 : 0, ps: v.ps ? 1 : 0, pi: v.pi ? 1 : 0, psi: v.psi ? 1 : 0 };
      ALL.forEach(function (ly) {
        var l = st.lay[ly]; if (l) l.style.opacity = st.vis[ly] ? 1 : 0;
        var s = st.side[ly]; if (s) { s[0].style.opacity = s[1].style.opacity = st.vis[ly] ? 1 : 0.32; }
        var lgl = st.lay["lg_" + ly]; if (lgl) { lgl.style.opacity = st.vis[ly] ? 1 : 0.35; if (ly === "pi") lgl.hidden = !st.vis.pi; }
      });
      if (side && st.side.pi) { var pi = st.side.pi; pi[0].hidden = pi[1].hidden = !st.vis.pi; }
    }
    return {
      el: root, state: st,
      set: function (k, vis) { st.k = k; if (vis) st.vis = { p: vis.p ? 1 : 0, ps: vis.ps ? 1 : 0, pi: vis.pi ? 1 : 0, psi: vis.psi ? 1 : 0 }; draw(); },
      setVis: setVis, draw: draw, group: function () { return st.k; },
      destroy: function () { root.remove(); }
    };
  };
})();
