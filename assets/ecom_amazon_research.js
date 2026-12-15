/* E-commerce atlas, Amazon chapter: Research notes AR1 to AR3.
   AR1 List and Typical reference prices, drawn apart and never pooled; AR2 US dollar price endings (seller-set prices only);
   AR3 data notes: the fit of Amazon's conversion rate and the checkpoint pages removed in the cleaning step.
   Numbers come from research.json and meta.json; text in EN/VI tables; tooltips with textContent. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am;
  if (!E || !A) return;
  var C = A.col, T = E.t;

  E.add({
    r1_title: "{k}: {n} results, median depth {d}", r1_x: "depth of the discount (share of the reference price)", r1_y: "priced search results",
    r1_cap: "Number of priced search results at each depth of discount, List and Typical drawn apart.",
    r1_med: "median {d}",
    r1_take: "Reference prices appear on {s} of the {n} priced search results. List: {ln} results, median depth {ld}. Typical: {tn} results, median depth {td}. The two kinds are read apart because they mean different things.",
    r1_take2: "On product pages the same labels show on {a} List and {b} Typical pages, with median depths of {c} and {d}; {e} of the {f} priced pages show a saving.",
    r1_tip: "Depth {a} to {b}", r1_tip_n: "{n} results", r1_lab_list: "List", r1_lab_typ: "Typical",
    r2_other: "other cents", r2_cap: "Share of seller-set US dollar prices by the cents they end in.",
    r2_take: "{c} of seller-set US dollar prices end in {e99}. Prices ending in {e00} are {z} and in {e95} {f}; {o} of all prices end in a nine.",
    r2_note: "{n} seller-set US dollar prices: {nd} product pages and {nv} variants. Left out because they are conversions of dollar prices, not seller choices: {s} search items, {d} product pages and {v} variants shown in dong.",
    r3_fit: "How closely each item's dong price matches its dollar price times Amazon's rate",
    r3_b0: "within {x}", r3_b1: "{x} to {y}", r3_b2: "{x} to {y}", r3_b3: "more than {y}",
    r3_take: "Amazon's rate of {r} dong per dollar fits {w} of {n} items within a tenth of a percent. Vietcombank's mid rate on the search date, {v} dong, is {g}. Of the {vn} product pages quoted in dong, {ve} repeat the search price of the same item.",
    r3_take_pos: "{g} below it", r3_take_neg: "{g} above it",
    r3_t_head: "What the cleaning step removed and kept", r3_t_k: "Item", r3_t_v: "Pages",
    r3_removed: "Check pages removed (\"I am human\" pages saved as products)", r3_main: "from the main run", r3_s1: "from the first stage",
    r3_kept: "Product pages kept", r3_ok: "of which with a product", r3_blank: "of which blank",
    r3_fee: "Pages whose price + shipping + import fee add up to the total within {x}", r3_fee_v: "{p} of {n}"
  }, {
    r1_title: "{k}: {n} kết quả, độ sâu trung vị {d}", r1_x: "độ sâu giảm giá (phần trăm của giá tham chiếu)", r1_y: "kết quả tìm kiếm có giá",
    r1_cap: "Số kết quả tìm kiếm có giá ở từng độ sâu giảm giá, List và Typical vẽ riêng.",
    r1_med: "trung vị {d}",
    r1_take: "Giá tham chiếu xuất hiện ở {s} trong {n} kết quả tìm kiếm có giá. List: {ln} kết quả, độ sâu trung vị {ld}. Typical: {tn} kết quả, độ sâu trung vị {td}. Hai loại được đọc riêng vì chúng mang ý nghĩa khác nhau.",
    r1_take2: "Trên trang sản phẩm, các nhãn này hiện ở {a} trang List và {b} trang Typical, với độ sâu trung vị {c} và {d}; {e} trong {f} trang có giá cho thấy một khoản tiết kiệm.",
    r1_tip: "Độ sâu {a} đến {b}", r1_tip_n: "{n} kết quả", r1_lab_list: "List", r1_lab_typ: "Typical",
    r2_other: "xu khác", r2_cap: "Tỷ lệ giá đô la Mỹ do người bán đặt theo số xu ở đuôi.",
    r2_take: "{c} giá đô la Mỹ do người bán đặt có đuôi {e99}. Giá đuôi {e00} chiếm {z} và đuôi {e95} chiếm {f}; {o} trong mọi giá kết thúc bằng chữ số chín.",
    r2_note: "{n} giá đô la Mỹ do người bán đặt: {nd} trang sản phẩm và {nv} biến thể. Bị loại vì là kết quả quy đổi từ giá đô la chứ không phải lựa chọn của người bán: {s} sản phẩm trong kết quả tìm kiếm, {d} trang sản phẩm và {v} biến thể hiện bằng đồng.",
    r3_fit: "Giá bằng đồng của từng sản phẩm khớp đến đâu với giá đô la nhân tỷ giá Amazon",
    r3_b0: "trong {x}", r3_b1: "{x} đến {y}", r3_b2: "{x} đến {y}", r3_b3: "hơn {y}",
    r3_take: "Tỷ giá {r} đồng mỗi đô la của Amazon khớp với {w} trong {n} sản phẩm với sai lệch dưới một phần nghìn. Tỷ giá trung bình của Vietcombank ngày tìm kiếm, {v} đồng, {g}. Trong {vn} trang sản phẩm báo bằng đồng, {ve} lặp lại giá tìm kiếm của cùng sản phẩm.",
    r3_take_pos: "thấp hơn tỷ giá đó {g}", r3_take_neg: "cao hơn tỷ giá đó {g}",
    r3_t_head: "Bước làm sạch đã loại và giữ lại gì", r3_t_k: "Mục", r3_t_v: "Số trang",
    r3_removed: "Trang kiểm tra bị loại (trang \"tôi là người\" bị lưu như sản phẩm)", r3_main: "từ lần chạy chính", r3_s1: "từ giai đoạn đầu",
    r3_kept: "Trang sản phẩm được giữ", r3_ok: "trong đó có sản phẩm", r3_blank: "trong đó trang trống",
    r3_fee: "Trang có giá + phí gửi + phí nhập khẩu cộng đúng tổng trong phạm vi {x}", r3_fee_v: "{p} trong {n}"
  });

  function pc(v, dp) { return E.pct(v, dp == null ? 1 : dp); }

  // ------------------------------------------------------------------ AR1
  A.mount("r1", ["research.json"], function (plot, take, d) {
    var R = d[0].ar1, W = A.width(plot, 300), cols = window.innerWidth > 679 && W > 560 ? 2 : 1, pw = cols === 2 ? Math.floor((W - 22) / 2) : W;
    var ph = 210, ml = 40, mr = 8, mt = 10, mb = 42, grid = document.createElement("div"); grid.className = "am-grid"; plot.appendChild(grid);
    var mx = 0; ["List", "Typical"].forEach(function (k) { R.search[k].hist.forEach(function (v) { if (v > mx) mx = v; }); });
    ["List", "Typical"].forEach(function (k) {
      var s = R.search[k], pan = A.el("div", "am-panel"), nb = s.hist.length, bw = R.bin_width;
      var X = function (v) { return ml + (pw - ml - mr) * v / (nb * bw); }, Y = function (v) { return mt + (ph - mt - mb) * (1 - v / mx); };
      pan.appendChild(A.el("h3", null, T("r1_title", { k: T(k === "List" ? "r1_lab_list" : "r1_lab_typ"), n: E.int(s.n), d: pc(s.depth_p50) })));
      var svg = A.svgBox(pw, ph), i, g = A.svg("g", { "class": "grid" });
      svg.setAttribute("aria-label", T("r1_cap") + " " + k);
      [0, 0.5, 1].forEach(function (f) {
        var v = Math.round(mx * f); g.appendChild(A.svg("line", { x1: ml, x2: pw - mr, y1: Y(v), y2: Y(v) }));
        svg.appendChild(A.svg("text", { x: ml - 5, y: Y(v) + 4, "text-anchor": "end", "class": "s" }, E.int(v)));
      });
      svg.insertBefore(g, svg.firstChild);
      [0, 0.25, 0.5, 0.75, 1].forEach(function (v) { svg.appendChild(A.svg("text", { x: X(v), y: ph - mb + 14, "text-anchor": v === 0 ? "start" : v === 1 ? "end" : "middle", "class": "s" }, E.pct(v))); });
      svg.appendChild(A.svg("text", { x: ml + (pw - ml - mr) / 2, y: ph - 6, "text-anchor": "middle", "class": "s" }, T("r1_x")));
      for (i = 0; i < nb; i++) {
        var bar = A.svg("rect", { x: X(i * bw) + 0.5, y: Y(s.hist[i]), width: Math.max(1, X(bw) - X(0) - 1), height: Math.max(0, Y(0) - Y(s.hist[i])), fill: C.price });
        (function (i2) {
          A.tip(bar, function () { return T(k === "List" ? "r1_lab_list" : "r1_lab_typ"); }, function () {
            return [[T("r1_tip", { a: E.pct(i2 * bw), b: E.pct((i2 + 1) * bw) }), T("r1_tip_n", { n: E.int(s.hist[i2]) })]];
          }, C.price, true);
        })(i);
        svg.appendChild(bar);
      }
      svg.appendChild(A.svg("line", { x1: X(s.depth_p50), x2: X(s.depth_p50), y1: mt, y2: Y(0), stroke: C.ink, "stroke-width": 1.4, "stroke-dasharray": "4 3" }));
      svg.appendChild(A.svg("text", { x: X(s.depth_p50) + 6, y: mt + 12, "class": "k s halo" }, T("r1_med", { d: pc(s.depth_p50) })));
      pan.appendChild(svg); grid.appendChild(pan);
    });
    var L = R.search.List, Ty = R.search.Typical, det = R.detail;
    take.textContent = T("r1_take", { s: pc((L.n + Ty.n) / R.n_priced, 0), n: E.int(R.n_priced), ln: E.int(L.n), ld: pc(L.depth_p50), tn: E.int(Ty.n), td: pc(Ty.depth_p50) }) +
      (det && det.List.n >= 30 && det.Typical.n >= 30 ? " " + T("r1_take2", { a: E.int(det.List.n), b: E.int(det.Typical.n), c: pc(det.List.savings_p50, 0), d: pc(det.Typical.savings_p50, 0),
        e: pc(det.savings_shown, 0), f: E.int(det.n_priced_pages) }) : "");
  });

  // ------------------------------------------------------------------ AR2
  function endLab(c) { return "." + (c < 10 ? "0" : "") + c; }
  A.mount("r2", ["research.json"], function (plot, take, d) {
    var R = d[0].ar2, W = A.width(plot, 300), rows = R.cents_top.map(function (r) { return [endLab(r[0]), r[1]]; }), rh = 26, L = 70, x0 = L, x1 = W - 56, mx = 0.5;
    rows.push([T("r2_other"), R.other_cents]);
    var svg = A.svgBox(W, rows.length * rh + 8), X = function (v) { return x0 + (x1 - x0) * v / mx; };
    svg.setAttribute("aria-label", T("r2_cap"));
    rows.forEach(function (r, k) {
      var y = 4 + k * rh, other = k === rows.length - 1;
      svg.appendChild(A.svg("text", { x: L - 8, y: y + 15, "text-anchor": "end", "class": "k s" }, r[0]));
      svg.appendChild(A.svg("rect", { x: x0, y: y + 3, width: Math.max(1, X(r[1]) - x0), height: 16, fill: other ? "#9db8d9" : C.price }));
      svg.appendChild(A.svg("text", { x: X(r[1]) + 5, y: y + 15, "class": "s" }, pc(r[1])));
    });
    plot.appendChild(svg);
    take.textContent = T("r2_take", { c: pc(R.c99), e99: endLab(99), z: pc(R.c00), e00: endLab(0), f: pc(R.c95), e95: endLab(95), o: pc(R.end9) });
    var n = document.getElementById("am-r2n");
    if (n) n.textContent = T("r2_note", { n: E.int(R.n), nd: E.int(R.n_detail), nv: E.int(R.n_variants), s: E.int(R.vnd_excluded.search_items), d: E.int(R.vnd_excluded.detail), v: E.int(R.vnd_excluded.variants) });
  });

  // ------------------------------------------------------------------ AR3
  A.mount("r3", ["research.json"], function (plot, take, d) {
    var R = d[0].ar3, r = R.rate, ck = R.checkpoint, W = A.width(plot, 300), x0 = 0, x1 = W, bh = 22, top = 2, H = top + bh + 4;
    var cuts = [0.001, 0.01, 0.1], svg = A.svgBox(W, H), acc = 0, cols = [C.price, "#6f9bd1", "#b9cfe8", "#d9a3a3"], names = [
      T("r3_b0", { x: pc(cuts[0]) }), T("r3_b1", { x: pc(cuts[0]), y: pc(cuts[1]) }), T("r3_b2", { x: pc(cuts[1]), y: pc(cuts[2]) }), T("r3_b3", { y: pc(cuts[2]) })];
    svg.setAttribute("aria-label", T("r3_fit"));
    plot.appendChild(A.el("p", "am-note", T("r3_fit")));
    r.bands.forEach(function (b, k) {
      var w = (x1 - x0) * b, x = x0 + (x1 - x0) * acc;
      svg.appendChild(A.svg("rect", { x: x, y: top, width: Math.max(0, w), height: bh, fill: cols[k] }));
      acc += b;
    });
    plot.appendChild(svg);
    var leg = A.el("p", "am-note");
    r.bands.forEach(function (b, k) {
      var key = A.el("span", "am-key"), sw = A.el("i"); sw.style.background = cols[k]; key.appendChild(sw); key.appendChild(document.createTextNode(names[k] + ": " + pc(b)));
      leg.appendChild(key);
    });
    plot.appendChild(leg);
    // table of what the cleaning step did
    var wrap = A.el("div", "am-tabw"), tb = A.el("table", "am-tab"), hd = A.el("tr"), body = A.el("tbody");
    hd.appendChild(A.el("th", null, T("r3_t_head")));
    hd.appendChild(A.el("th", "n", T("r3_t_v")));
    tb.appendChild(A.el("thead")).appendChild(hd);
    [[T("r3_removed"), ck.removed], ["– " + T("r3_main"), ck.main], ["– " + T("r3_s1"), ck.s1], [T("r3_kept"), ck.kept_pages], ["– " + T("r3_ok"), ck.kept_ok], ["– " + T("r3_blank"), ck.kept_blank],
      [T("r3_fee", { x: pc(0.01, 0) }), T("r3_fee_v", { p: pc(R.fee_identity_1pct), n: E.int(R.fee_pages) })]].forEach(function (x) {
      var tr = A.el("tr"); tr.appendChild(A.el("td", null, x[0])); tr.appendChild(A.el("td", "n", typeof x[1] === "number" ? E.int(x[1]) : x[1])); body.appendChild(tr);
    });
    tb.appendChild(body); wrap.appendChild(tb); plot.appendChild(wrap);
    var gap = r.vcb_gap;
    take.textContent = T("r3_take", { r: E.int(r.amz_rate), w: pc(r.within_0p1pct), n: E.int(r.items), v: E.int(r.vcb_mid),
      g: T(gap >= 0 ? "r3_take_pos" : "r3_take_neg", { g: pc(Math.abs(gap)) }), vn: E.int(r.vnd_detail_items), ve: pc(r.vnd_detail_equal) });
  });
})();
