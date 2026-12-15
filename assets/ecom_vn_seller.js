/* E-commerce atlas, chapter "Tiki and Lazada": seller figures V1 (categories with design weights), V2 (sales against
   discount depth) and V3 (official store against other sellers). Data: seller.json through ecom_vn_page.js. */
(function () {
  "use strict";
  var E = window.EC, V = window.VN;
  if (!E || !V || !V.reg) return;
  var INK = "#23272b", MUT = "#6b6f72", RULE = "#e4e1d8", PAPER = "#faf9f5";
  E.add({
    v1_med: "Median price", v1_disc: "Discounted", v1_sold: "Sales shown", v1_med_t: "Weighted median price (US$, log scale)", v1_disc_t: "Weighted share discounted",
    v1_sold_t: "Weighted share with sales shown", v1_tiki: "Tiki: top-level categories", v1_laz: "Lazada: bounds only, five top-level categories",
    v1_leg: "Filled dot: capped leaf categories counted {a} time. Hollow dot: counted {b} times. A single filled dot: the cap does not touch the category.",
    v1_items: "Items sampled", v1_leaves: "Leaf categories", v1_capped: "Items in capped leaves", v1_capl: "Capped leaf categories",
    v1_lo: "Counted once", v1_hi: "Counted five times", v1_plain: "Estimate",
    v1_take_t: "On Tiki the weighted median price runs from {lo} ({loc}) to {hi} ({hic}), and the share of discounted items from {dl} ({dlc}) to {dh} ({dhc}). Across all categories the weighted median is {m1} when the two capped leaves count once and {m5} when they count five times.",
    v1_note: "Tiki: {n} items from {lv} leaf categories, {cp} of them at the cap of {cap} listed items. Lazada: {ln} items from {llv} leaf categories under {par} top-level categories, {lcp} of the leaves at the cap of {lcap}; its figures are bounds, not estimates. Each item stands for its leaf's total divided by the number sampled there.",
    v2_pan: "{p}: median items sold by discount depth", v2_y: "items sold (log scale)", v2_n: "{n} items", v2_ns: "{n} show sales",
    v2_card_n: "Items", v2_card_s: "Items showing sales", v2_card_m: "Median sold", v2_card_q: "Quartiles", v2_few: "fewer than ten items show sales",
    v2_take: "Among discounted items that show sales, the rank correlation between discount depth and items sold is {rl} on Lazada ({nl} items) and {rt} on Tiki ({nt} items). Within a search term it is {wl} and {wt}. {w}",
    v2_w0: "Both are close to zero: no clear pattern in this day's results.", v2_w1: "Weak: deeper discounts only slightly go with fewer or more sales here.", v2_w2: "Clear: deeper discounts go with a different level of sales here.",
    v2_note: "Sales are running totals since an item was listed, so older items are ahead; Lazada's counts are rounded (for example 1.1K) and not marked as such. The first group has no discount. Descriptive: one day of search results, no before and after.",
    v3_row1: "Within a search term ({n} groups)", v3_row2: "Within a leaf category ({n} groups)", v3_med: "median {m}", v3_one: "same price", v3_axis: "official-store median price ÷ other sellers' median price (log scale)",
    v3_card_n: "Groups", v3_card_m: "Median ratio", v3_card_q: "Middle half", v3_card_a: "Groups above one", v3_card_r: "Range",
    v3_take: "The median ratio of official-store to other prices is {a} within search terms ({na} groups) and {b} within leaf categories ({nb} groups); the middle half of leaf groups lies between {p25} and {p75}. {w}",
    v3_w0: "A ratio near one means official stores charge about the same typical price as other sellers.", v3_w1: "Official stores charge a higher typical price than other sellers here.", v3_w2: "Official stores charge a lower typical price than other sellers here.",
    v3_note: "Only groups with at least {g} official-store items and {g} other items count. Official stores are {s} of Tiki's search items and {c} of the category sample. With off-topic items kept, the audit's {an} search-term groups have a median of {am}. A ratio compares typical prices of different goods, not the same product."
  }, {
    v1_med: "Giá trung vị", v1_disc: "Giảm giá", v1_sold: "Có số đã bán", v1_med_t: "Giá trung vị có trọng số (US$, thang log)", v1_disc_t: "Tỷ lệ giảm giá có trọng số",
    v1_sold_t: "Tỷ lệ có hiển thị số đã bán, có trọng số", v1_tiki: "Tiki: danh mục cấp cao nhất", v1_laz: "Lazada: chỉ là cận, năm danh mục cấp cao nhất",
    v1_leg: "Chấm đặc: danh mục lá chạm trần được tính {a} lần. Chấm rỗng: được tính {b} lần. Chỉ có một chấm đặc: mức trần không chạm tới danh mục đó.",
    v1_items: "Sản phẩm trong mẫu", v1_leaves: "Danh mục lá", v1_capped: "Sản phẩm trong danh mục lá chạm trần", v1_capl: "Danh mục lá chạm trần",
    v1_lo: "Tính một lần", v1_hi: "Tính năm lần", v1_plain: "Ước lượng",
    v1_take_t: "Trên Tiki, giá trung vị có trọng số chạy từ {lo} ({loc}) đến {hi} ({hic}), và tỷ lệ sản phẩm giảm giá từ {dl} ({dlc}) đến {dh} ({dhc}). Trên mọi danh mục, giá trung vị có trọng số là {m1} khi hai danh mục lá chạm trần được tính một lần và {m5} khi tính năm lần.",
    v1_note: "Tiki: {n} sản phẩm từ {lv} danh mục lá, trong đó {cp} chạm mức trần {cap} sản phẩm được liệt kê. Lazada: {ln} sản phẩm từ {llv} danh mục lá thuộc {par} danh mục cấp cao nhất, {lcp} danh mục lá chạm mức trần {lcap}; số liệu của Lazada là cận chứ không phải ước lượng. Mỗi sản phẩm đại diện cho tổng của danh mục lá chia cho số sản phẩm lấy mẫu ở đó.",
    v2_pan: "{p}: số đã bán trung vị theo mức giảm giá", v2_y: "số đã bán (thang log)", v2_n: "{n} sản phẩm", v2_ns: "{n} có số đã bán",
    v2_card_n: "Sản phẩm", v2_card_s: "Sản phẩm có hiển thị số đã bán", v2_card_m: "Số đã bán trung vị", v2_card_q: "Tứ phân vị", v2_few: "dưới mười sản phẩm có số đã bán",
    v2_take: "Trong các sản phẩm giảm giá có hiển thị số đã bán, tương quan hạng giữa mức giảm giá và số đã bán là {rl} trên Lazada ({nl} sản phẩm) và {rt} trên Tiki ({nt} sản phẩm). Trong một từ khóa là {wl} và {wt}. {w}",
    v2_w0: "Cả hai gần bằng không: chưa thấy quy luật rõ trong kết quả của ngày này.", v2_w1: "Yếu: giảm giá sâu hơn chỉ đi cùng số đã bán nhỉnh hơn hoặc thấp hơn đôi chút ở đây.", v2_w2: "Rõ: giảm giá sâu hơn đi cùng một mức số đã bán khác ở đây.",
    v2_note: "Số đã bán là tổng tích lũy kể từ khi đăng, nên sản phẩm cũ có lợi thế; số của Lazada được làm tròn (ví dụ 1,1K) và không được đánh dấu. Nhóm đầu tiên không giảm giá. Mô tả: kết quả tìm kiếm của một ngày, không có so sánh trước và sau.",
    v3_row1: "Trong một từ khóa ({n} nhóm)", v3_row2: "Trong một danh mục lá ({n} nhóm)", v3_med: "trung vị {m}", v3_one: "cùng giá", v3_axis: "giá trung vị chính hãng ÷ giá trung vị của người bán khác (thang log)",
    v3_card_n: "Nhóm", v3_card_m: "Tỷ số trung vị", v3_card_q: "Nửa giữa", v3_card_a: "Nhóm có tỷ số trên một", v3_card_r: "Khoảng",
    v3_take: "Tỷ số trung vị giữa giá chính hãng và giá của người bán khác là {a} trong các từ khóa ({na} nhóm) và {b} trong các danh mục lá ({nb} nhóm); nửa giữa của các nhóm danh mục lá nằm giữa {p25} và {p75}. {w}",
    v3_w0: "Tỷ số gần một nghĩa là gian hàng chính hãng bán ở mức giá điển hình gần như người bán khác.", v3_w1: "Ở đây gian hàng chính hãng bán ở mức giá điển hình cao hơn người bán khác.", v3_w2: "Ở đây gian hàng chính hãng bán ở mức giá điển hình thấp hơn người bán khác.",
    v3_note: "Chỉ tính các nhóm có ít nhất {g} sản phẩm chính hãng và {g} sản phẩm khác. Gian hàng chính hãng chiếm {s} sản phẩm trong kết quả tìm kiếm của Tiki và {c} trong mẫu theo danh mục. Khi giữ cả sản phẩm lạc đề, {an} nhóm từ khóa của lần kiểm toán có trung vị {am}. Tỷ số so sánh giá điển hình của những mặt hàng khác nhau, không phải cùng một sản phẩm."
  });
  function cl(c) { return E.vi() ? c.label_vi : c.label_en; }
  function logTicks(lo, hi, cand) { return cand.filter(function (v) { return Math.log10(v) >= lo && Math.log10(v) <= hi; }); }

  // ---------------------------------------------------------------- V1
  function v1block(host, X, d, o) {
    var w = X.W, phone = w < 520, labW = phone ? 96 : 200, gap = phone ? 12 : 30, pw = (w - labW - 2 * gap - 14) / 3, rh = phone ? 28 : 22, top = 34, bot = 22;
    var cats = d.cats, h = top + cats.length * rh + bot, col = o.col, mult = d.mult;
    var s = V.svg(host, w, h, o.title), g = V.sv("g"); s.appendChild(g);
    var med = []; cats.forEach(function (c) { med.push(c.med[0], c.med[1]); });
    var lo = Math.log10(Math.min.apply(null, med) / 1.25), hi = Math.log10(Math.max.apply(null, med) * 1.25);
    var panels = [
      { t: phone ? E.t("v1_med") : E.t("v1_med_t"), k: "med", x: function (v, x0) { return x0 + (Math.log10(v) - lo) / (hi - lo) * pw; }, ticks: null, f: function (v) { return V.usdS(v); } },
      { t: phone ? E.t("v1_disc") : E.t("v1_disc_t"), k: "disc", x: function (v, x0) { return x0 + v * pw; }, ticks: [0, 0.5, 1], f: function (v) { return E.pct(v); } },
      { t: phone ? E.t("v1_sold") : E.t("v1_sold_t"), k: "sold", x: function (v, x0) { return x0 + v * pw; }, ticks: [0, 0.5, 1], f: function (v) { return E.pct(v); } }
    ];
    var cand = logTicks(lo, hi, [0.3, 0.5, 1, 2, 3, 5, 10, 20, 30, 50, 100, 200, 300, 500, 1000]), keep = [], lastX = -1e9;
    cand.forEach(function (v) { var xx = (Math.log10(v) - lo) / (hi - lo) * pw; if (xx - lastX >= (phone ? 34 : 46) && xx >= 0 && xx <= pw) { keep.push(v); lastX = xx; } });
    panels[0].ticks = keep;
    panels.forEach(function (p, j) {
      var x0 = labW + j * (pw + gap);
      V.txt(g, x0, 12, p.t, "start", "k").setAttribute("font-size", phone ? 10 : 11);
      p.ticks.forEach(function (t) {
        var x = p.x(t, x0);
        V.line(g, x, top - 4, x, top + cats.length * rh, RULE, 1, "2 3");
        var tx = V.txt(g, x, top + cats.length * rh + 14, p.f(t), j && t === p.ticks[0] ? "start" : j && t === p.ticks[p.ticks.length - 1] ? "end" : "middle"); tx.setAttribute("font-size", phone ? 9 : 10);
      });
    });
    cats.forEach(function (c, i) {
      var y = top + i * rh + rh / 2, lines = V.wrap(cl(c), phone ? 15 : 30);
      lines.forEach(function (ln, k) {
        var t = V.txt(g, labW - 8, y + (lines.length === 1 ? 4 : k ? 10 : -2), ln, "end", "k"); t.setAttribute("font-size", phone ? 9.5 : 11);
      });
      panels.forEach(function (p, j) {
        var x0 = labW + j * (pw + gap), a = c[p.k][0], b = c[p.k][1], xa = p.x(a, x0), xb = p.x(b, x0);
        if (Math.abs(xa - xb) > 1) {
          var l = V.line(g, Math.min(xa, xb), y, Math.max(xa, xb), y, col, 3); l.setAttribute("stroke-opacity", 0.45);
          g.appendChild(V.sv("circle", { cx: xb, cy: y, r: 3.6, fill: PAPER, stroke: col, "stroke-width": 1.5 }));
        }
        g.appendChild(V.sv("circle", { cx: xa, cy: y, r: 3.6, fill: col }));
      });
      var hit = V.sv("rect", { x: 0, y: y - rh / 2, width: w, height: rh, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () {
        var rows = [[E.t("v1_items"), E.int(c.n)], [E.t("v1_leaves"), E.int(c.leaves)]];
        if (c.capped_leaves != null) rows.push([E.t("v1_capl"), E.int(c.capped_leaves)]);
        rows.push([E.t("v1_capped"), E.int(c.capped_items)]);
        var two = Math.abs(c.med[0] - c.med[1]) > 1e-9 || Math.abs(c.disc[0] - c.disc[1]) > 1e-9;
        rows.push([E.t("v1_med"), two ? V.usdS(c.med[0]) + " / " + V.usdS(c.med[1]) : V.usdS(c.med[0])],
          [E.t("v1_disc"), two ? E.pct(c.disc[0]) + " / " + E.pct(c.disc[1]) : E.pct(c.disc[0])],
          [E.t("v1_sold"), two ? E.pct(c.sold[0]) + " / " + E.pct(c.sold[1]) : E.pct(c.sold[0])]);
        if (two) rows.push(E.t("v1_lo") + " / " + E.t("v1_hi"));
        return [cl(c), rows, col];
      });
    });
  }
  V.reg("vn-v1", function (host, fig, X) {
    var T = X.S.v1.tiki, L = X.S.v1.lazada, m = T.mult;
    host.appendChild(V.el("p", "vn-pnl-h", E.t("v1_tiki")));
    v1block(host, X, T, { col: E.pcol("tiki"), title: E.t("v1_tiki") });
    host.appendChild(V.el("p", "vn-pnl-h vn-gap", E.t("v1_laz")));
    v1block(host, X, L, { col: E.pcol("lazada"), title: E.t("v1_laz") });
    host.appendChild(V.el("p", "vn-note", E.t("v1_leg", { a: E.int(m[0]), b: E.int(m[1]) })));
    var c = T.cats, byM = c.slice().sort(function (a, b) { return a.med[0] - b.med[0]; }), byD = c.slice().sort(function (a, b) { return a.disc[0] - b.disc[0]; });
    if (c.length >= 3) {
      V.take(fig, E.t("v1_take_t", { lo: V.usdS(byM[0].med[0]), loc: cl(byM[0]), hi: V.usdS(byM[c.length - 1].med[0]), hic: cl(byM[c.length - 1]),
        dl: E.pct(byD[0].disc[0]), dlc: cl(byD[0]), dh: E.pct(byD[c.length - 1].disc[0]), dhc: cl(byD[c.length - 1]),
        m1: V.usdS(T.overall.x1.med), m5: V.usdS(T.overall.x5.med) }));
    } else V.take(fig, "");
    V.note(fig, E.t("v1_note", { n: E.int(T.items), lv: E.int(T.leaves), cp: E.int(T.leaves_capped), cap: E.int(T.cap), ln: E.int(L.items), llv: E.int(L.leaves),
      par: E.int(L.parents), lcp: E.int(L.leaves_capped), lcap: E.int(L.cap) }));
  });

  // ---------------------------------------------------------------- V2
  function binLabel(b) { return b.i === 0 ? E.t("b4") : b.hi >= 1 ? E.nf(b.lo * 100) + "%+" : E.nf(b.lo * 100) + "–" + E.nf(b.hi * 100) + "%"; }
  function v2panel(host, X, p, w) {
    var d = X.S.v2.plat[p], bins = X.S.v2.bins, phone = w < 420, mL = phone ? 40 : 50, mR = 8, top = 28, bot = phone ? 56 : 48, h = 250, col = E.pcol(p);
    var vals = []; d.rows.forEach(function (r) { if (r.p50 != null) vals.push(r.p50); if (r.p25 != null) vals.push(r.p25, r.p75); });
    var lo = Math.floor(Math.log10(Math.max(0.5, Math.min.apply(null, vals)))), hi = Math.ceil(Math.log10(Math.max.apply(null, vals)));
    if (hi <= lo) hi = lo + 1;
    function y(v) { return top + (1 - (Math.log10(Math.max(v, Math.pow(10, lo))) - lo) / (hi - lo)) * (h - top - bot); }
    var s = V.svg(host, w, h, E.t("v2_pan", { p: E.pname(p) })), g = V.sv("g"); s.appendChild(g);
    V.txt(g, 0, 11, E.t("v2_pan", { p: E.pname(p) }), "start", "k").setAttribute("font-size", phone ? 10.5 : 12);
    for (var e = lo; e <= hi; e++) {
      V.line(g, mL, y(Math.pow(10, e)), w - mR, y(Math.pow(10, e)), RULE, 1, "2 3");
      V.txt(g, mL - 5, y(Math.pow(10, e)) + 3.5, E.int(Math.pow(10, e)), "end").setAttribute("font-size", 10);
    }
    var cw = (w - mL - mR) / bins.length;
    bins.forEach(function (b, i) {
      var r = d.rows[i], cx = mL + cw * (i + 0.5), ok = r.p50 != null;
      if (ok && r.p25 != null) { var l = V.line(g, cx, y(r.p25), cx, y(r.p75), col, 5); l.setAttribute("stroke-opacity", 0.35); l.setAttribute("stroke-linecap", "round"); }
      if (ok) g.appendChild(V.sv("circle", { cx: cx, cy: y(r.p50), r: 4.5, fill: col }));
      else V.txt(g, cx, y(Math.pow(10, lo)) - 6, "–", "middle");
      var lb = V.txt(g, cx, h - bot + 14, binLabel(b), "middle"); lb.setAttribute("font-size", phone ? 9 : 10);
      if (phone) lb.setAttribute("transform", "rotate(-35 " + cx + " " + (h - bot + 14) + ")"), lb.setAttribute("text-anchor", "end");
      var nn = V.txt(g, cx, h - 6, E.int(r.n), "middle"); nn.setAttribute("font-size", 9); nn.setAttribute("fill", MUT);
      var hit = V.sv("rect", { x: cx - cw / 2, y: top, width: cw, height: h - top - bot + 18, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () {
        var rows = [[E.t("v2_card_n"), E.int(r.n)], [E.t("v2_card_s"), E.int(r.n_sold) + " (" + E.pct(r.share_sold) + ")"]];
        rows.push(r.p50 != null ? [E.t("v2_card_m"), E.int(r.p50)] : E.t("v2_few"));
        if (r.p25 != null) rows.push([E.t("v2_card_q"), E.int(r.p25) + " – " + E.int(r.p75)]);
        if (p === "lazada") rows.push(E.t("lz_round"));
        return [E.pname(p) + " · " + binLabel(b), rows, col];
      });
    });
    var nl = V.txt(g, mL - 5, h - 6, "n", "end"); nl.setAttribute("font-size", 9); nl.setAttribute("fill", MUT);
  }
  function rhoWord(a) { var m = Math.max(Math.abs(a[0]), Math.abs(a[1]), Math.abs(a[2]), Math.abs(a[3])); return m < 0.1 ? "v2_w0" : m < 0.3 ? "v2_w1" : "v2_w2"; }
  V.reg("vn-v2", function (host, fig, X) {
    var w = X.W, two = w >= 640, pw = two ? Math.floor((w - 20) / 2) : w, wrap = V.el("div", "vn-2col vn-2col-n");
    host.appendChild(wrap);
    ["lazada", "tiki"].forEach(function (p) { var c = V.el("div"); wrap.appendChild(c); v2panel(c, X, p, pw); });
    var Lz = X.S.v2.plat.lazada, Tk = X.S.v2.plat.tiki;
    if (Lz.n_disc_sold >= 30 && Tk.n_disc_sold >= 30) {
      V.take(fig, E.t("v2_take", { rl: E.nf(Lz.rho, 2), nl: E.int(Lz.n_disc_sold), rt: E.nf(Tk.rho, 2), nt: E.int(Tk.n_disc_sold), wl: E.nf(Lz.rho_within, 2), wt: E.nf(Tk.rho_within, 2),
        w: E.t(rhoWord([Lz.rho, Tk.rho, Lz.rho_within, Tk.rho_within])) }));
    } else V.take(fig, "");
    V.note(fig, E.t("v2_note"));
  });

  // ---------------------------------------------------------------- V3
  V.reg("vn-v3", function (host, fig, X) {
    var D = X.S.v3, w = X.W, phone = w < 520, mL = 8, mR = 12, rowH = 92, top = 14, h = top + 2 * rowH + 36, lo = -1.5, hi = 1.5;
    function x(v) { return mL + (Math.log10(v) - lo) / (hi - lo) * (w - mL - mR); }
    var s = V.svg(host, w, h, E.t("v3_axis")), g = V.sv("g"); s.appendChild(g);
    var ticks = [0.1, 0.3, 1, 3, 10, 30];
    ticks.forEach(function (t) {
      V.line(g, x(t), top, x(t), top + 2 * rowH, t === 1 ? INK : RULE, t === 1 ? 1.2 : 1, t === 1 ? "4 3" : "2 3");
      V.txt(g, x(t), top + 2 * rowH + 14, E.nf(t, t < 1 ? 1 : 0) + "×" + (t === 1 ? " (" + E.t("v3_one") + ")" : ""), "middle").setAttribute("font-size", 10);
    });
    V.txt(g, w - mR, top + 2 * rowH + 30, E.t("v3_axis"), "end").setAttribute("font-size", phone ? 9.5 : 10.5);
    [["slot", "v3_row1"], ["leaf", "v3_row2"]].forEach(function (rw, j) {
      var d = D[rw[0]], y0 = top + j * rowH, yc = y0 + rowH * 0.58;
      V.txt(g, mL, y0 + 12, E.t(rw[1], { n: E.int(d.n) }), "start", "k").setAttribute("font-size", phone ? 10.5 : 12);
      d.ratios.forEach(function (r, i) {
        var jit = ((i * 0.6180339887) % 1 - 0.5) * (rowH * 0.5), xv = x(Math.min(Math.max(r, Math.pow(10, lo + 0.03)), Math.pow(10, hi - 0.03)));
        g.appendChild(V.sv("circle", { cx: xv, cy: yc + jit, r: d.n > 100 ? 2.4 : 3.2, fill: E.pcol("tiki"), "fill-opacity": 0.5 }));
      });
      var xm = x(d.p50); V.line(g, xm, y0 + 20, xm, y0 + rowH - 4, INK, 2.2);
      var xr = Math.max(xm, x(1)), lab = V.txt(g, xr + 8, y0 + 30, E.t("v3_med", { m: E.nf(d.p50, 2) + "×" }), "start", "k halo"); lab.setAttribute("font-size", 11);
      var hit = V.sv("rect", { x: 0, y: y0, width: w, height: rowH, "class": "vn-hit", tabindex: 0 }); g.appendChild(hit);
      V.tip(hit, function () {
        return [E.t(rw[1], { n: E.int(d.n) }), [[E.t("v3_card_n"), E.int(d.n)], [E.t("v3_card_m"), E.nf(d.p50, 2) + "×"],
          [E.t("v3_card_q"), E.nf(d.p25, 2) + "× – " + E.nf(d.p75, 2) + "×"], [E.t("v3_card_a"), E.pct(d.above1)],
          [E.t("v3_card_r"), E.nf(d.min, 2) + "× – " + E.nf(d.max, 2) + "×"]], E.pcol("tiki")];
      });
    });
    var a = D.slot.p50, b = D.leaf.p50;
    if (D.slot.n >= 10 && D.leaf.n >= 30) {
      var near = Math.abs(a - 1) < 0.1 && Math.abs(b - 1) < 0.1;
      V.take(fig, E.t("v3_take", { a: E.nf(a, 2) + "×", na: E.int(D.slot.n), b: E.nf(b, 2) + "×", nb: E.int(D.leaf.n), p25: E.nf(D.leaf.p25, 2) + "×", p75: E.nf(D.leaf.p75, 2) + "×",
        w: E.t(near ? "v3_w0" : (a > 1 && b > 1) ? "v3_w1" : (a < 1 && b < 1) ? "v3_w2" : "v3_w0") }));
    } else V.take(fig, "");
    V.note(fig, E.t("v3_note", { g: E.int(D.min_group), s: E.pct(D.share.search), c: E.pct(D.share.cat), an: E.int(D.slot_all.n), am: E.nf(D.slot_all.p50, 2) + "×" }));
  });
})();
