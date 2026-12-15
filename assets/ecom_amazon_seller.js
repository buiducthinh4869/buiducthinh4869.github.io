/* E-commerce atlas, Amazon chapter: Seller insights A1 to A4.
   A1 landed / price by category and the zero import fee share; A2 best-seller rank against the "bought in past month" step
   (lower bounds), Spearman per category; A3 sponsored and badged shares; A4 price shape and reference prices per search term.
   Every number is read from seller.json, slots.json and meta.json; text tables are EN/VI; tooltips use textContent only. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am;
  if (!E || !A) return;
  var C = A.col;

  E.add({
    a1_h_ratio: "Landed total ÷ price", a1_h_zero: "Import fee zero", a1_h_ratio_s: "Landed ÷ price", a1_h_zero_s: "Zero import", a1_one: "price only",
    a1_take: "Across {n} product pages the median landed total is {r} the US price (the middle half runs from {a} to {b}). The import fee is zero on {z} of them.",
    a1_take2: "Among categories with at least {m} pages the median runs from {lo} ({cl}) to {hi} ({ch}); the share of pages with a zero import fee runs from {zl} to {zh}.",
    a1_few: "too few pages", a1_cap: "Landed total ÷ price by category; the dot is the median, the line the middle half, the bar the share of pages with a zero import fee.",
    a1_tip_n: "{n} pages", a1_zero: "Share with a zero import fee",
    a2_cap: "Best Sellers Rank against the step of \"bought in past month\", one panel per category.",
    a2_x: "bought in past month, lower bound", a2_y: "rank in category (log, best on top)", a2_rho: "ρ = {r}, n = {n}",
    a2_take: "Within each of the {k} categories the rank and the step go together in the same direction: ρ is negative, from {lo} to {hi} (n = {nlo} to {nhi} pages). A better rank goes with a higher \"bought\" step.",
    a2_take_mix: "Within the {k} categories ρ runs from {lo} to {hi} (n = {nlo} to {nhi} pages); a negative ρ means a better rank goes with a higher \"bought\" step.",
    a2_tip_step: "Step", a2_tip_rank: "Best Sellers Rank", a2_tip_med: "Median rank of this step", a2_tip_pages: "Pages in this step",
    a2_pool: "Pooled across categories, ρ is {r}; ranks are not comparable across categories, so each panel is read on its own.",
    a3_search: "Search results", a3_detail: "Product pages", a3_sp: "Sponsored", a3_ch: "Amazon's Choice", a3_bs: "Best Seller",
    a3_na: "not shown on product pages", a3_terms: "By search term, one dot per term", a3_n: "n = {n}",
    a3_take: "Of {n} search results, {s} are labelled Sponsored, {c} carry Amazon's Choice and {b} carry Best Seller. Product pages carry Amazon's Choice in {pc} and Best Seller in {pb} of {pn} pages; that is a sample drawn by search term, so these are not shares of search.",
    a3_tip_n: "{n} result cards", a3_cap: "Share of search results and of product pages that carry each label.",
    a4_term: "Search term:", a4_why_none: "no Amazon results in this collection", a4_why_few: "too few items",
    a4_take: "In \"{t}\", {n} on-topic results have a price. Half cost between {a} and {b}, the median is {m}; the cheapest tenth is under {p10} and the dearest tenth above {p90}. {d} of them show a reference price.",
    a4_take_med: "In \"{t}\" only {n} on-topic results have a price, enough for a median ({m}) but not for a shape.",
    a4_tip_med: "Median", a4_tip_half: "Middle half", a4_tip_tenth: "Middle eight tenths", a4_tip_n: "{n} priced results",
    a4_med: "median {v}", a4_mid: "middle half {a} to {b}", a4_shape: "Shape of the prices (US$, log scale)",
    a4_cap: "Where the priced results of the term fall, in US$ on a log scale. The ticks mark one tenth, a quarter, half, three quarters and nine tenths.",
    r_list: "List price", r_typ: "Typical price", r_n: "{n} results ({s} of priced results)", r_depth: "Median depth {d} (middle half {a} to {b})",
    r_prices: "Median price {p}, median reference {r}", r_few: "not enough results ({n})", r_none: "no reference price in this term"
  }, {
    a1_h_ratio: "Tổng khi hàng tới nơi ÷ giá", a1_h_zero: "Phí nhập khẩu bằng không", a1_h_ratio_s: "Tổng ÷ giá", a1_h_zero_s: "Không phí nhập", a1_one: "chỉ có giá",
    a1_take: "Trên {n} trang sản phẩm, tổng khi hàng tới nơi trung vị bằng {r} giá ở Mỹ (nửa giữa từ {a} đến {b}). Phí nhập khẩu bằng không ở {z} số trang.",
    a1_take2: "Trong các nhóm hàng có ít nhất {m} trang, trung vị chạy từ {lo} ({cl}) đến {hi} ({ch}); tỷ lệ trang có phí nhập khẩu bằng không chạy từ {zl} đến {zh}.",
    a1_few: "quá ít trang", a1_cap: "Tổng khi hàng tới nơi ÷ giá theo nhóm hàng; chấm là trung vị, đoạn thẳng là nửa số trang ở giữa, thanh là tỷ lệ trang có phí nhập khẩu bằng không.",
    a1_tip_n: "{n} trang", a1_zero: "Tỷ lệ có phí nhập khẩu bằng không",
    a2_cap: "Best Sellers Rank so với bậc \"đã mua trong tháng qua\", mỗi nhóm hàng một ô.",
    a2_x: "đã mua trong tháng qua, cận dưới", a2_y: "hạng trong nhóm (log, tốt nhất ở trên)", a2_rho: "ρ = {r}, n = {n}",
    a2_take: "Trong cả {k} nhóm hàng, hạng và bậc đi cùng chiều nhau: ρ đều âm, từ {lo} đến {hi} (n = {nlo} đến {nhi} trang). Hạng tốt hơn đi cùng bậc \"đã mua\" cao hơn.",
    a2_take_mix: "Trong {k} nhóm hàng, ρ chạy từ {lo} đến {hi} (n = {nlo} đến {nhi} trang); ρ âm nghĩa là hạng tốt hơn đi cùng bậc \"đã mua\" cao hơn.",
    a2_tip_step: "Bậc", a2_tip_rank: "Best Sellers Rank", a2_tip_med: "Hạng trung vị của bậc này", a2_tip_pages: "Số trang ở bậc này",
    a2_pool: "Gộp mọi nhóm, ρ là {r}; hạng không so được giữa các nhóm, nên mỗi ô được đọc riêng.",
    a3_search: "Kết quả tìm kiếm", a3_detail: "Trang sản phẩm", a3_sp: "Được tài trợ", a3_ch: "Amazon's Choice", a3_bs: "Best Seller",
    a3_na: "không hiện trên trang sản phẩm", a3_terms: "Theo từ khóa tìm kiếm, mỗi chấm một từ khóa", a3_n: "n = {n}",
    a3_take: "Trong {n} kết quả tìm kiếm, {s} được gắn nhãn Sponsored, {c} mang Amazon's Choice và {b} mang Best Seller. Trang sản phẩm mang Amazon's Choice ở {pc} và Best Seller ở {pb} trong {pn} trang; đó là mẫu chọn theo từ khóa, nên đây không phải tỷ lệ của kết quả tìm kiếm.",
    a3_tip_n: "{n} thẻ kết quả", a3_cap: "Tỷ lệ kết quả tìm kiếm và trang sản phẩm mang từng nhãn.",
    a4_term: "Từ khóa:", a4_why_none: "bộ dữ liệu không có kết quả Amazon", a4_why_few: "quá ít sản phẩm",
    a4_take: "Với \"{t}\", {n} kết quả đúng chủ đề có giá. Một nửa giá nằm giữa {a} và {b}, trung vị là {m}; một phần mười rẻ nhất dưới {p10} và một phần mười đắt nhất trên {p90}. {d} trong số đó hiện giá tham chiếu.",
    a4_take_med: "Với \"{t}\" chỉ có {n} kết quả đúng chủ đề có giá, đủ để tính trung vị ({m}) nhưng chưa đủ để vẽ hình dạng.",
    a4_tip_med: "Trung vị", a4_tip_half: "Nửa giữa", a4_tip_tenth: "Tám phần mười ở giữa", a4_tip_n: "{n} kết quả có giá",
    a4_med: "trung vị {v}", a4_mid: "nửa giữa {a} đến {b}", a4_shape: "Hình dạng của giá (US$, thang log)",
    a4_cap: "Các kết quả có giá của từ khóa nằm ở đâu, theo US$ trên thang log. Các vạch đánh dấu một phần mười, một phần tư, một nửa, ba phần tư và chín phần mười.",
    r_list: "Giá List", r_typ: "Giá Typical", r_n: "{n} kết quả ({s} số kết quả có giá)", r_depth: "Độ sâu trung vị {d} (nửa giữa {a} đến {b})",
    r_prices: "Giá trung vị {p}, giá tham chiếu trung vị {r}", r_few: "chưa đủ kết quả ({n})", r_none: "từ khóa này không có giá tham chiếu"
  });

  var T = E.t;
  function nice(v, dp) { return E.nf(v, dp == null ? 2 : dp); }

  // ------------------------------------------------------------------ A1
  A.mount("a1", ["seller.json", "meta.json"], function (plot, take, d) {
    var S = d[0], M = d[1], rows = S.a1.cats, all = S.a1.all, th = M.thresholds, phone = window.innerWidth < 600;
    var W = A.width(plot, 300), L = phone ? 100 : 232, R = phone ? 96 : 130, top = 40, rh = phone ? 30 : 28, H = top + rows.length * rh + 30;
    var x0 = L, x1 = W - R - 8, xmax = 5, X = function (v) { return x0 + (x1 - x0) * Math.min(v, xmax) / xmax; };
    var svg = A.svgBox(W, H), i, g;
    svg.setAttribute("aria-label", T("a1_cap"));
    svg.appendChild(A.svg("text", { x: x0, y: 12, "class": "k s" }, T(phone ? "a1_h_ratio_s" : "a1_h_ratio")));
    svg.appendChild(A.svg("text", { x: W, y: 12, "text-anchor": "end", "class": "k s" }, T(phone ? "a1_h_zero_s" : "a1_h_zero")));
    g = A.svg("g", { "class": "grid" });
    for (i = 1; i <= xmax; i++) {
      g.appendChild(A.svg("line", { x1: X(i), x2: X(i), y1: top - 8, y2: top + rows.length * rh }));
      svg.appendChild(A.svg("text", { x: X(i), y: top + rows.length * rh + 14, "text-anchor": "middle", "class": "s" }, E.times(i)));
    }
    svg.insertBefore(g, svg.firstChild);
    svg.appendChild(A.svg("line", { x1: X(1), x2: X(1), y1: top - 8, y2: top + rows.length * rh, stroke: C.ink, "stroke-width": 1 }));
    svg.appendChild(A.svg("text", { x: X(1) + 3, y: top - 12, "class": "s" }, T("a1_one")));
    rows.forEach(function (c, k) {
      var y = top + k * rh + rh / 2, full = c.status === "full", few = c.status === "few", name = A.cl(c, phone);
      var lab = A.svg("text", { x: L - 8, y: y + 4, "text-anchor": "end", "class": few ? "s" : "k s" }, name + (phone ? "" : " · " + E.int(c.n)));
      svg.appendChild(lab);
      if (phone) svg.appendChild(A.svg("text", { x: L - 8, y: y + 15, "text-anchor": "end", "class": "s" }, E.int(c.n) + (few ? " · " + T("a1_few") : "")));
      if (full) svg.appendChild(A.svg("line", { x1: X(c.ratio_p25), x2: X(c.ratio_p75), y1: y, y2: y, stroke: C.price, "stroke-width": 2 }));
      svg.appendChild(A.svg("circle", { cx: X(c.ratio_p50), cy: y, r: 5, fill: full ? C.price : C.paper || "#faf9f5", stroke: C.price, "stroke-width": 1.6, opacity: few ? 0.55 : 1 }));
      var zw = R - 48;
      svg.appendChild(A.svg("rect", { x: W - R + 4, y: y - 4, width: zw, height: 8, fill: C.rule }));
      svg.appendChild(A.svg("rect", { x: W - R + 4, y: y - 4, width: zw * c.zero_import, height: 8, fill: C.imp, opacity: few ? 0.5 : 1 }));
      svg.appendChild(A.svg("text", { x: W - R + 4 + zw + 5, y: y + 4, "class": "s" }, E.pct(c.zero_import)));
      var hit = A.svg("rect", { x: 0, y: y - rh / 2, width: W, height: rh, "class": "am-hit" });
      A.tip(hit, function () { return A.cl(c); }, function () {
        return [[T("c_price"), E.usd(c.price_p50)], [T("c_ship"), E.usd(c.shipping_p50)], [T("c_imp"), E.usd(c.import_p50)], [T("c_landed"), E.usd(c.landed_p50)],
          [T("c_ratio"), E.times(c.ratio_p50)], [T("a1_zero"), E.pct(c.zero_import)], A.cellNote(c)];
      }, C.price);
      hit.setAttribute("aria-label", A.cl(c) + ": " + E.times(c.ratio_p50) + ", " + A.cellNote(c));
      svg.appendChild(hit);
    });
    plot.appendChild(svg);
    if (all.n < th.n_cell) return;
    var fulls = rows.filter(function (c) { return c.status === "full"; }), s = take.textContent = T("a1_take", {
      n: E.int(all.n), r: E.times(all.ratio_p50), a: E.times(all.ratio_p25), b: E.times(all.ratio_p75), z: E.pct(all.zero_import)
    });
    if (fulls.length >= 2) {
      var byR = fulls.slice().sort(function (a, b) { return a.ratio_p50 - b.ratio_p50; }), byZ = fulls.slice().sort(function (a, b) { return a.zero_import - b.zero_import; });
      take.textContent = s + " " + T("a1_take2", { m: E.int(th.n_cell), lo: E.times(byR[0].ratio_p50), cl: A.cl(byR[0], true), hi: E.times(byR[byR.length - 1].ratio_p50),
        ch: A.cl(byR[byR.length - 1], true), zl: E.pct(byZ[0].zero_import), zh: E.pct(byZ[byZ.length - 1].zero_import) });
    }
  });

  // ------------------------------------------------------------------ A2
  A.mount("a2", ["seller.json", "meta.json"], function (plot, take, d) {
    var S = d[0].a2, th = d[1].thresholds, cats = S.cats.filter(function (c) { return c.n >= th.a2_min; }), W = A.width(plot, 300);
    var cols = window.innerWidth > 679 && W > 560 ? 2 : 1, pw = cols === 2 ? Math.floor((W - 22) / 2) : W, ph = 230, ml = 44, mr = 8, mt = 8, mb = 38, maxI = 0;
    cats.forEach(function (c) { c.pts.forEach(function (p) { if (p[0] > maxI) maxI = p[0]; }); });
    plot.appendChild(A.el("p", "am-note", T("a2_y")));
    var grid = document.createElement("div"); grid.className = "am-grid"; plot.appendChild(grid);
    var tickIdx = [];
    S.bins.forEach(function (b, i) { if (i <= maxI && (b === 50 || b === 500 || b === 1000 || b === 5000 || b === 10000 || b === 20000)) tickIdx.push(i); });
    cats.forEach(function (c) {
      var pan = A.el("div", "am-panel"), mx = 0, i;
      c.pts.forEach(function (p) { if (p[1] > mx) mx = p[1]; });
      var decs = Math.max(1, Math.ceil(Math.log10(mx))), lg = Math.log10, X = function (i2) { return ml + (pw - ml - mr) * (i2 + 0.5) / (maxI + 1); };
      var Y = function (r) { return mt + (ph - mt - mb) * lg(Math.max(r, 1)) / decs; };
      pan.appendChild(A.el("h3", null, A.cl(c) + " · " + T("a2_rho", { r: E.nf(c.rho, 2), n: E.int(c.n) })));
      var svg = A.svgBox(pw, ph), g = A.svg("g", { "class": "grid" }), k;
      svg.setAttribute("aria-label", A.cl(c) + ": " + T("a2_rho", { r: E.nf(c.rho, 2), n: E.int(c.n) }));
      for (k = 0; k <= decs; k++) {
        var r = Math.pow(10, k);
        g.appendChild(A.svg("line", { x1: ml, x2: pw - mr, y1: Y(r), y2: Y(r) }));
        svg.appendChild(A.svg("text", { x: ml - 5, y: Y(r) + 4, "text-anchor": "end", "class": "s" }, r >= 1e6 ? E.int(r / 1e6) + "M" : r >= 1000 ? E.int(r / 1000) + "K" : E.int(r)));
      }
      svg.insertBefore(g, svg.firstChild);
      tickIdx.forEach(function (ti) { svg.appendChild(A.svg("text", { x: X(ti), y: ph - mb + 14, "text-anchor": "middle", "class": "s" }, A.bin(S.bins[ti]))); });
      svg.appendChild(A.svg("text", { x: ml + (pw - ml - mr) / 2, y: ph - 6, "text-anchor": "middle", "class": "s" }, T("a2_x")));
      c.pts.forEach(function (p) {
        var dot = A.svg("circle", { cx: X(p[0]), cy: Y(p[1]), r: 2.8, fill: C.price, opacity: 0.4, "class": "am-dot" });
        A.tip(dot, function () { return A.cl(c, true); }, function () { return [[T("a2_tip_step"), A.bin(S.bins[p[0]])], [T("a2_tip_rank"), "#" + E.int(p[1])]]; }, C.price, true);
        svg.appendChild(dot);
      });
      if (c.meds.length > 1) {
        var pts = c.meds.map(function (m) { return X(m[0]) + "," + Y(m[1]); }).join(" ");
        svg.appendChild(A.svg("polyline", { points: pts, fill: "none", stroke: C.ink, "stroke-width": 1.4 }));
      }
      c.meds.forEach(function (m) {
        var dot = A.svg("circle", { cx: X(m[0]), cy: Y(m[1]), r: 4, fill: "#faf9f5", stroke: C.ink, "stroke-width": 1.4 });
        A.tip(dot, function () { return A.cl(c, true); }, function () { return [[T("a2_tip_step"), A.bin(S.bins[m[0]])], [T("a2_tip_med"), "#" + E.int(m[1])], [T("a2_tip_pages"), E.int(m[2])]]; }, C.ink, true);
        svg.appendChild(dot);
      });
      pan.appendChild(svg); grid.appendChild(pan);
    });
    if (cats.length >= 2) {
      var rs = cats.map(function (c) { return c.rho; }), ns = cats.map(function (c) { return c.n; }), lo = Math.min.apply(null, rs), hi = Math.max.apply(null, rs);
      take.textContent = T(hi < 0 ? "a2_take" : "a2_take_mix", { k: E.int(cats.length), lo: E.nf(lo, 2), hi: E.nf(hi, 2), nlo: E.int(Math.min.apply(null, ns)), nhi: E.int(Math.max.apply(null, ns)) }) +
        (S.rho_pooled != null ? " " + T("a2_pool", { r: E.nf(S.rho_pooled, 2) }) : "");
    }
  });

  // ------------------------------------------------------------------ A3
  A.mount("a3", ["seller.json", "slots.json", "meta.json"], function (plot, take, d) {
    var S = d[0].a3, SL = d[1].slots, th = d[2].thresholds, phone = window.innerWidth < 600, W = A.width(plot, 300);
    var L = phone ? 112 : 150, R = 56, x0 = L, x1 = W - R, rh = 44, top = 24, labs = [["sponsored", "a3_sp"], ["choice", "a3_ch"], ["best", "a3_bs"]];
    var xm = 0.35, X = function (v) { return x0 + (x1 - x0) * v / xm; };
    var lx = x0 + (phone ? 0 : 230), svg;
    var t0 = phone ? top + 8 : top;
    var Hh = t0 + labs.length * rh + 6; svg = A.svgBox(W, Hh);
    svg.setAttribute("aria-label", T("a3_cap"));
    svg.appendChild(A.svg("rect", { x: x0, y: 4, width: 9, height: 9, fill: C.price }));
    svg.appendChild(A.svg("text", { x: x0 + 14, y: 13, "class": "s" }, T("a3_search") + " (" + T("a3_n", { n: E.int(S.search.n) }) + ")"));
    svg.appendChild(A.svg("rect", { x: lx, y: phone ? 20 : 4, width: 9, height: 9, fill: "#9db8d9" }));
    svg.appendChild(A.svg("text", { x: lx + 14, y: phone ? 29 : 13, "class": "s" }, T("a3_detail") + " (" + T("a3_n", { n: E.int(S.detail.n) }) + ")"));
    labs.forEach(function (lb, k) {
      var y = t0 + k * rh + 8, vs = S.search[lb[0]], vd = S.detail[lb[0]];
      svg.appendChild(A.svg("text", { x: L - 8, y: y + 20, "text-anchor": "end", "class": "k s" }, T(lb[1])));
      svg.appendChild(A.svg("rect", { x: x0, y: y, width: Math.max(1, X(vs) - x0), height: 14, fill: C.price }));
      svg.appendChild(A.svg("text", { x: X(vs) + 5, y: y + 11, "class": "s" }, E.pct(vs, 1)));
      if (vd != null) {
        svg.appendChild(A.svg("rect", { x: x0, y: y + 17, width: Math.max(1, X(vd) - x0), height: 14, fill: "#9db8d9" }));
        svg.appendChild(A.svg("text", { x: X(vd) + 5, y: y + 28, "class": "s" }, E.pct(vd, 1)));
      } else svg.appendChild(A.svg("text", { x: x0 + 2, y: y + 28, "class": "s" }, T("a3_na")));
    });
    plot.appendChild(svg);
    plot.appendChild(A.el("p", "am-note", T("a3_terms")));
    // dots per search term (terms with enough result cards)
    var slotName = {}; SL.forEach(function (s) { slotName[s.slot] = s; });
    var terms = S.slots.filter(function (s) { return s.n >= th.n_cell; });
    var rh2 = 70, H2 = labs.length * rh2 + 4, sv2 = A.svgBox(W, H2);
    sv2.setAttribute("aria-label", T("a3_terms"));
    labs.forEach(function (lb, k) {
      var vals = terms.map(function (s) { return s[lb[0]]; }), mx = Math.max.apply(null, vals.concat([0.01])), y = k * rh2 + 30, i, j;
      mx = Math.ceil(mx * 20) / 20; if (mx <= 0) mx = 0.05;
      var Xs = function (v) { return x0 + (x1 - x0) * v / mx; };
      sv2.appendChild(A.svg("text", { x: L - 8, y: y + 4, "text-anchor": "end", "class": "k s" }, T(lb[1])));
      sv2.appendChild(A.svg("line", { x1: x0, x2: x1, y1: y, y2: y, stroke: C.rule }));
      sv2.appendChild(A.svg("text", { x: x0, y: y + 36, "text-anchor": "middle", "class": "s" }, E.pct(0)));
      sv2.appendChild(A.svg("text", { x: x1, y: y + 36, "text-anchor": "middle", "class": "s" }, E.pct(mx, 0)));
      var order = terms.map(function (s, ix) { return ix; }).sort(function (a, b) { return vals[a] - vals[b]; }), placed = [];
      order.forEach(function (ix) {
        var px = Xs(vals[ix]), off = 0, tries = [0, -1, 1, -2, 2, -3, 3];
        for (i = 0; i < tries.length; i++) {
          var cand = tries[i] * 7, ok = true;
          for (j = 0; j < placed.length; j++) if (Math.abs(placed[j][0] - px) < 7 && Math.abs(placed[j][1] - cand) < 7) { ok = false; break; }
          if (ok) { off = cand; break; }
        }
        placed.push([px, off]);
        var s = terms[ix], nm = slotName[s.slot], dot = A.svg("circle", { cx: px, cy: y + off, r: 3.4, fill: C.price, opacity: 0.75, "class": "am-dot" });
        A.tip(dot, function () { return nm ? A.sl(nm) : ""; }, function () { return [[T(lb[1]), E.pct(s[lb[0]], 1)], T("a3_tip_n", { n: E.int(s.n) })]; }, C.price, true);
        sv2.appendChild(dot);
      });
    });
    plot.appendChild(sv2);
    if (S.search.n >= th.n_cell) {
      take.textContent = T("a3_take", { n: E.int(S.search.n), s: E.pct(S.search.sponsored, 1), c: E.pct(S.search.choice, 1), b: E.pct(S.search.best, 1),
        pc: E.pct(S.detail.choice, 1), pb: E.pct(S.detail.best, 1), pn: E.int(S.detail.n) });
    }
  });

  // ------------------------------------------------------------------ A4
  var cur = null, slotsList = null, redraw4 = null;
  function okSlot(s) { return s && (s.status === "full" || s.status === "median"); }
  redraw4 = A.mount("a4", ["slots.json", "meta.json"], function (plot, take, d) {
    var G = d[0].grid, SL = d[0].slots, th = d[1].thresholds, s = SL[cur], phone = window.innerWidth < 600, W = A.width(plot, 300);
    if (!s || !okSlot(s)) return;
    if (s.status === "median" || !s.dens) {
      take.textContent = T("a4_take_med", { t: A.sl(s), n: E.int(s.n), m: E.usd(s.p50) });
      plot.appendChild(A.el("p", "am-note", T("a4_med", { v: E.usd(s.p50) })));
      renderRef(s);
      return;
    }
    var dn = E.dens(s.dens), gr = E.gridArr(G), i, a = 0, b = dn.length - 1, thr = s.dens.m * 0.004;
    while (a < b && dn[a] < thr) a++;
    while (b > a && dn[b] < thr) b--;
    a = Math.max(0, a - 4); b = Math.min(dn.length - 1, b + 4);
    var ml = 12, mr = 12, mt = 34, hh = phone ? 52 : 62, H = mt + hh * 2 + 44, x0 = ml, x1 = W - mr, X = function (lg) { return x0 + (x1 - x0) * (lg - gr[a]) / (gr[b] - gr[a]); };
    var svg = A.svgBox(W, H), mid = mt + hh, dm = s.dens.m, path = "M" + X(gr[a]) + "," + mid, up = "", down = "";
    svg.setAttribute("aria-label", T("a4_shape") + ": " + A.sl(s));
    svg.appendChild(A.svg("text", { x: x0, y: 12, "class": "k s" }, T("a4_shape")));
    var gg = A.svg("g", { "class": "grid" }); svg.appendChild(gg);
    [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000].forEach(function (v) {
      var lg = Math.log10(v); if (lg < gr[a] || lg > gr[b]) return;
      gg.appendChild(A.svg("line", { x1: X(lg), x2: X(lg), y1: mt, y2: mid + hh }));
      svg.appendChild(A.svg("text", { x: X(lg), y: mid + hh + 16, "text-anchor": "middle", "class": "s" }, E.usd(v, 0)));
    });
    for (i = a; i <= b; i++) { up += (i === a ? "M" : "L") + X(gr[i]) + "," + (mid - hh * dn[i] / dm); }
    for (i = b; i >= a; i--) { down += "L" + X(gr[i]) + "," + (mid + hh * dn[i] / dm); }
    svg.appendChild(A.svg("path", { d: up + down + "Z", fill: C.price, "fill-opacity": 0.28, stroke: C.price, "stroke-width": 1 }));
    [["p10", 0.5], ["p25", 0.8], ["p50", 1], ["p75", 0.8], ["p90", 0.5]].forEach(function (q) {
      var v = s[q[0]], lg = Math.log10(v), idx = Math.round((lg - gr[0]) / G.step), dd = hh * (dn[Math.max(0, Math.min(dn.length - 1, idx))] / dm), x = X(lg), h = Math.max(dd, 6) * 1;
      svg.appendChild(A.svg("line", { x1: x, x2: x, y1: mid - h, y2: mid + h, stroke: C.ink, "stroke-width": q[0] === "p50" ? 2 : 1, opacity: q[1] }));
    });
    var xm = X(Math.log10(s.p50)), anchor = xm > W - 120 ? "end" : xm < 120 ? "start" : "middle";
    svg.appendChild(A.svg("text", { x: xm, y: mt - 6, "text-anchor": anchor, "class": "k" }, T("a4_med", { v: E.usd(s.p50) })));
    var xa = X(Math.log10(s.p25)), xb = X(Math.log10(s.p75));
    svg.appendChild(A.svg("text", { x: (xa + xb) / 2, y: mid + hh + 32, "text-anchor": (xa + xb) / 2 > W - 110 ? "end" : "middle", "class": "s" }, T("a4_mid", { a: E.usd(s.p25), b: E.usd(s.p75) })));
    var hit = A.svg("rect", { x: x0, y: mt, width: x1 - x0, height: hh * 2, "class": "am-hit" });
    A.tip(hit, function () { return A.sl(s); }, function () {
      return [[T("a4_tip_med"), E.usd(s.p50)], [T("a4_tip_half"), E.usd(s.p25) + " – " + E.usd(s.p75)], [T("a4_tip_tenth"), E.usd(s.p10) + " – " + E.usd(s.p90)], T("a4_tip_n", { n: E.int(s.n) })];
    }, C.price);
    svg.appendChild(hit);
    plot.appendChild(svg);
    take.textContent = T("a4_take", { t: A.sl(s), n: E.int(s.n), a: E.usd(s.p25), b: E.usd(s.p75), m: E.usd(s.p50), p10: E.usd(s.p10), p90: E.usd(s.p90),
      d: s.disc_share != null ? E.pct(s.disc_share) : "–" });
    renderRef(s);
  });

  function renderRef(s) {
    var host = document.getElementById("am-a4ref"); if (!host) return;
    host.textContent = "";
    [["List", "r_list"], ["Typical", "r_typ"]].forEach(function (k) {
      var r = s.ref && s.ref[k[0]], box = A.el("div", "am-mini"), full = r && (r.status === "full" || r.status === "median");
      box.appendChild(A.el("h4", null, T(k[1])));
      if (!r || !r.n) box.appendChild(A.el("p", null, T("r_none")));
      else if (!full || r.depth_p50 == null) box.appendChild(A.el("p", null, T("r_few", { n: E.int(r.n) })));
      else {
        box.appendChild(A.el("p", null, T("r_n", { n: E.int(r.n), s: E.pct(r.share) })));
        box.appendChild(A.el("p", null, T("r_prices", { p: E.usd(r.price_p50), r: E.usd(r.ref_p50) })));
        var w = 240, svg = A.svgBox(w, 26), X = function (v) { return 4 + (w - 8) * Math.min(v, 0.6) / 0.6; };
        svg.setAttribute("aria-label", T("r_depth", { d: E.pct(r.depth_p50), a: E.pct(r.depth_p25 || 0), b: E.pct(r.depth_p75 || 0) }));
        svg.setAttribute("style", "max-width:240px");
        svg.appendChild(A.svg("line", { x1: 4, x2: w - 4, y1: 12, y2: 12, stroke: C.rule }));
        if (r.depth_p25 != null && r.status === "full") svg.appendChild(A.svg("line", { x1: X(r.depth_p25), x2: X(r.depth_p75), y1: 12, y2: 12, stroke: C.price, "stroke-width": 3 }));
        svg.appendChild(A.svg("circle", { cx: X(r.depth_p50), cy: 12, r: 4.5, fill: C.price, stroke: "#faf9f5" }));
        box.appendChild(svg);
        box.appendChild(A.el("p", null, r.status === "full" ? T("r_depth", { d: E.pct(r.depth_p50), a: E.pct(r.depth_p25), b: E.pct(r.depth_p75) }) : T("r_depth", { d: E.pct(r.depth_p50), a: "–", b: "–" })));
      }
      host.appendChild(box);
    });
  }

  function slotFromHash() {
    var k = E.kw();
    return k != null && okSlot(slotsList[k]) ? k : null;
  }
  A.get("slots.json").then(function (sj) {
    var host = document.getElementById("am-sel"); if (!host) return;
    slotsList = sj.slots;
    cur = slotFromHash();
    if (cur == null) cur = okSlot(slotsList[12]) ? 12 : 0;
    var lab = A.el("span", null, T("a4_term")); host.appendChild(lab);
    E.onLang(function () { lab.textContent = T("a4_term"); });
    var opts = slotsList.map(function (s) {
      return { slot: s.slot, label_en: s.en, label_vi: s.vi, ok: okSlot(s), why_en: s.status === "none" ? E.TX.en.a4_why_none : E.TX.en.a4_why_few, why_vi: s.status === "none" ? E.TX.vi.a4_why_none : E.TX.vi.a4_why_few };
    });
    var sel = E.slotSelect(host, opts, cur, function (v) { cur = v; redraw4(); });
    E.onHash(function () { var k = slotFromHash(); if (k != null && k !== cur) { cur = k; sel.set(k); redraw4(); } });
    redraw4();
  }).catch(E.warn);
})();
/* A1, second part: the hero's 2D panel (EC.am.panel) on the page paper, light theme, one group at a time with chips. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am, fig = document.querySelector('figure[data-am="a1"]');
  if (!E || !A || !A.panel || !A.hero || !fig) return;
  E.add({ a1p_h: "One group in full: price, + shipping, landed total", a1p_g: "Group" },
    { a1p_h: "Một nhóm, đầy đủ: giá, + phí gửi, tổng khi hàng tới nơi", a1p_g: "Nhóm" });
  var box = A.el("div", "am-a1pn"), h = A.el("h3", "am-a1pn-h"), gl = A.el("div", "am-gl"), host = A.el("div");
  box.appendChild(h); box.appendChild(gl); box.appendChild(host); fig.parentNode.insertBefore(box, fig.nextSibling);
  E.whenSeen(box, function () {
    A.hero().then(function (D) {
      var order = D.G.slice().sort(function (a, b) { return a.k - b.k; }), k = order[0].k, chips = [];
      var pn = A.panel(host, { D: D, th: function () { return "light"; }, side: true });
      order.forEach(function (g) {
        var c = A.el("button", "ec-cchip am-gc"), d = A.el("i", "am-gdot"); c.type = "button"; d.style.background = A.shade(g.ci, 1, "light");
        c.appendChild(d); c.appendChild(document.createTextNode("")); c.addEventListener("click", function () { k = g.k; draw(); });
        gl.appendChild(c); chips.push([c, g]);
      });
      function draw() {
        h.textContent = E.t("a1p_h"); gl.setAttribute("aria-label", E.t("a1p_g"));
        chips.forEach(function (c) { c[0].lastChild.textContent = A.gname(c[1], true); c[0].setAttribute("aria-pressed", String(c[1].k === k)); });
        pn.set(k, { p: 1, ps: 1, pi: 0, psi: 1 });
      }
      draw(); E.onLang(draw); E.onWidth(draw);
    }).catch(E.warn);
  });
})();
