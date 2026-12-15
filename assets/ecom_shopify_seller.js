/* E-commerce atlas v2.0, Shopify chapter, part 5 of 6: Seller insights S1-S5 and the figure helpers shared with part 6.
   Data: seller.json. Each figure is drawn into section#sh-<name> .ec-plot, redrawn on language, width and tab changes; the take
   sentences are built from the JSON and dropped when a gate fails. Marks are Shopify green (#0f8a6a) on paper; hover through EC.card. */
(function () {
  "use strict";
  var E = window.EC, S = E && E.sh;
  if (!E || !S || typeof d3 === "undefined") return;
  var GREEN = "#0f8a6a", PALE = "#cfe5de", INK = "#23272b";
  E.add({
    sh_mean_st: "{n} stores", sh_med: "median", sh_p90: "90th pct", sh_p99: "99th pct", sh_cap: "collected cap",
    sh_s1_t: "Half of the {n} stores publish {m} products or fewer; one in ten publishes more than {p90} and one in a hundred more than {p99}. {z} stores publish no product, and {o} of the stores publish more than the {cap} that the collector keeps.",
    sh_ax_stores: "stores", sh_ax_prod: "published products (log scale)",
    sh_eu: "EU member states", sh_rest: "All other countries", sh_eu_s: "EU", sh_rest_s: "Others", sh_onsale_s: "On sale", sh_depth_s: "Depth (median)", sh_onsale: "Products on sale", sh_depth: "Depth of the cut (median, middle half)",
    sh_s2_t: "Among stores in European Union member states {a} of products are on sale, against {b} elsewhere; the median cut is {c} in the EU and {d} in the rest. Country figures run from {lo} to {hi}.",
    sh_c_n: "Products", sh_c_st: "Stores", sh_c_any: "Stores with a sale", sh_c_on: "Products on sale", sh_c_d: "Median depth", sh_c_q: "Middle half",
    sh_s3_t: "In {k} currencies the median price lies between {lo} and {hi}. In US dollars it is {u}; the middle 80% of the {n} US-dollar products run from {p10} to {p90}.",
    sh_more: "Show all {n} currencies", sh_less: "Show fewer", sh_ax_usd: "price in US$ (log scale)",
    sh_s3_rm: "The placeholder rule removed {r} of {p} products ({s}) before these shapes were drawn, and {d} demo, test or theme stores ({dp} products) were dropped.",
    sh_c_p: "Products", sh_c_m: "Median", sh_c_r: "10th to 90th percentile",
    sh_s4_t: "{s} of products have a single variant and the median product has {m}; one in ten has {p90} or more. The option {o1} appears on {o1s} of products and {o2} on {o2s}.",
    sh_bins: "Variants per product", sh_opts: "Option names", sh_v1: "1 variant", sh_v2: "2 to 3", sh_v3: "4 to 9", sh_v4: "10 to 49", sh_v5: "50 or more",
    sh_title_opt: "title (single variant)", sh_c_sh: "Share of products",
    sh_s5_t: "{t}: {n} products from {st} stores; the median is {m}, the middle half runs from {a} to {b}, and the 90th price is {x} the 10th.",
    sh_s5_t2: "{t}: {n} products; the median is {m}. Too few for a shape.", sh_s5_few: "{t}: only {n} on-topic products, not enough for any figure.",
    sh_s5_dr: "On-topic matching removes {d} of the title matches for this term, so read it with care.",
    sh_s5_dw: "Broad terms drift: {l}.", sh_term: "Search term", sh_c_t: "Term", sh_c_spread: "p90 / p10", sh_c_drift: "Drift", sh_showall: "Show all terms", sh_showfew: "Show fewer",
    sh_stat_full: "", sh_stat_median: "median only", sh_stat_few: "not enough items", sh_fewwhy: "too few items"
  }, {
    sh_mean_st: "{n} cửa hàng", sh_med: "trung vị", sh_p90: "phân vị 90", sh_p99: "phân vị 99", sh_cap: "mức trần thu thập",
    sh_s1_t: "Một nửa trong {n} cửa hàng đăng {m} sản phẩm hoặc ít hơn; một trong mười cửa hàng đăng hơn {p90} và một trong một trăm đăng hơn {p99}. {z} cửa hàng không đăng sản phẩm nào, và {o} số cửa hàng đăng nhiều hơn mức {cap} mà bộ thu thập giữ lại.",
    sh_ax_stores: "cửa hàng", sh_ax_prod: "số sản phẩm đã đăng (thang log)",
    sh_eu: "Các nước thành viên EU", sh_rest: "Tất cả nước còn lại", sh_eu_s: "EU", sh_rest_s: "Còn lại", sh_onsale_s: "Giảm giá", sh_depth_s: "Độ sâu (trung vị)", sh_onsale: "Sản phẩm đang giảm giá", sh_depth: "Độ sâu đợt giảm (trung vị, nửa giữa)",
    sh_s2_t: "Ở các cửa hàng tại nước thành viên Liên minh châu Âu, {a} sản phẩm đang giảm giá, so với {b} ở nơi khác; mức giảm trung vị là {c} ở EU và {d} ở phần còn lại. Số liệu theo nước dao động từ {lo} đến {hi}.",
    sh_c_n: "Sản phẩm", sh_c_st: "Cửa hàng", sh_c_any: "Cửa hàng có giảm giá", sh_c_on: "Sản phẩm giảm giá", sh_c_d: "Độ sâu trung vị", sh_c_q: "Nửa giữa",
    sh_s3_t: "Trong {k} đồng tiền, giá trung vị nằm giữa {lo} và {hi}. Bằng đô la Mỹ là {u}; 80% ở giữa trong {n} sản phẩm giá đô la Mỹ chạy từ {p10} đến {p90}.",
    sh_more: "Hiện cả {n} đồng tiền", sh_less: "Hiện ít hơn", sh_ax_usd: "giá bằng US$ (thang log)",
    sh_s3_rm: "Quy tắc giá giữ chỗ đã loại {r} trong {p} sản phẩm ({s}) trước khi vẽ các hình dạng này, và {d} cửa hàng demo, test hoặc theme ({dp} sản phẩm) bị loại.",
    sh_c_p: "Sản phẩm", sh_c_m: "Trung vị", sh_c_r: "Phân vị 10 đến 90",
    sh_s4_t: "{s} sản phẩm chỉ có một biến thể và sản phẩm trung vị có {m}; một trong mười sản phẩm có {p90} biến thể trở lên. Tùy chọn {o1} có ở {o1s} sản phẩm và {o2} ở {o2s}.",
    sh_bins: "Số biến thể mỗi sản phẩm", sh_opts: "Tên tùy chọn", sh_v1: "1 biến thể", sh_v2: "2 đến 3", sh_v3: "4 đến 9", sh_v4: "10 đến 49", sh_v5: "50 trở lên",
    sh_title_opt: "title (một biến thể)", sh_c_sh: "Tỷ lệ sản phẩm",
    sh_s5_t: "{t}: {n} sản phẩm từ {st} cửa hàng; trung vị là {m}, nửa giữa chạy từ {a} đến {b}, và mức giá thứ 90 gấp {x} lần mức thứ 10.",
    sh_s5_t2: "{t}: {n} sản phẩm; trung vị là {m}. Quá ít để vẽ hình dạng.", sh_s5_few: "{t}: chỉ có {n} sản phẩm đúng chủ đề, chưa đủ cho bất kỳ số liệu nào.",
    sh_s5_dr: "Quy tắc đúng chủ đề loại {d} số tiêu đề khớp từ của từ khóa này, nên hãy đọc thận trọng.",
    sh_s5_dw: "Các từ khóa rộng bị lệch: {l}.", sh_term: "Từ khóa", sh_c_t: "Từ khóa", sh_c_spread: "p90 / p10", sh_c_drift: "Độ lệch", sh_showall: "Hiện mọi từ khóa", sh_showfew: "Hiện ít hơn",
    sh_stat_full: "", sh_stat_median: "chỉ có trung vị", sh_stat_few: "chưa đủ sản phẩm", sh_fewwhy: "quá ít sản phẩm"
  });

  // ------------------------------------------------------------------ shared figure helpers (also used by part 6)
  var reg = [];
  S.sec = function (name) {
    var fig = document.querySelector("[data-sh='" + name + "']"); if (!fig) return null;
    var sec = fig.closest("section");
    return { sec: sec, fig: fig, plot: fig.querySelector(".ec-plot"), take: sec.querySelector(".ec-take") };
  };
  S.width = function (el) { return Math.max(260, Math.round(el.clientWidth || (el.parentNode && el.parentNode.clientWidth) || 640)); };
  S.mk = function (host, W, H) {
    host.textContent = "";
    return d3.select(host).append("svg").attr("class", "sh-svg").attr("viewBox", "0 0 " + W + " " + H).attr("width", W).attr("height", H).attr("role", "img");
  };
  S.reg = function (name, loader, draw) {   // loader() -> Promise of data; draw(sec, data, W)
    var s = S.sec(name); if (!s) return;
    var data = null;
    function go() {
      if (!data) return;
      if (s.plot.closest("[hidden]")) return;
      try { draw(s, data, S.width(s.plot)); } catch (e) { E.warn(e); }
    }
    loader().then(function (d) { data = d; s.fig.classList.remove("ec-failed"); go(); }, function (e) { E.warn(e); s.fig.classList.add("ec-failed"); });
    reg.push(go);
  };
  function all() { reg.forEach(function (f) { f(); }); }
  E.onLang(all); E.onWidth(all); window.addEventListener("ec-tab", all);
  S.take = function (s, txt) { if (s.take) s.take.textContent = txt || ""; };
  S.hit = function (g, x, y, w, h, fn, label) {
    var r = g.append("rect").attr("class", "sh-hit").attr("x", x).attr("y", y).attr("width", w).attr("height", h).attr("tabindex", 0).attr("role", "img");
    if (label) r.attr("aria-label", label);
    r.on("mousemove", function (ev) { fn(ev.clientX, ev.clientY); }).on("mouseleave", E.hideCard).on("blur", E.hideCard)
      .on("focus", function () { var b = this.getBoundingClientRect(); fn(b.left + b.width / 2, b.top + b.height / 2); })
      .on("click", function (ev) { fn(ev.clientX, ev.clientY); });
    return r;
  };
  S.dload = function (f) { return function () { return Promise.all([S.load(), E.data("shopify", f)]).then(function (a) { return a[1]; }); }; };
  S.usd = function (x) { return x == null ? "–" : E.usd(x); };
  S.fmtS = function (x) { return x >= 1000 ? E.nf(x / 1000, x >= 10000 ? 0 : 1) + "k" : E.int(x); };
  S.cap = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); };
  var seller = S.dload("seller.json");
  var SD = null; function sellerData() { return SD || (SD = seller()); }
  S.sellerData = sellerData;

  // ------------------------------------------------------------------ S1 published product counts
  S.reg("s1", sellerData, function (s, D, W) {
    var d = D.s1, H = 270, m = { l: 46, r: 12, t: 62, b: 40 }, svg = S.mk(s.plot, W, H), hist = d.hist, pw = W - m.l - m.r, ph = H - m.t - m.b;
    var x = d3.scaleLog().domain([1, hist[hist.length - 1][1]]).range([0, pw]), ymax = d3.max(hist, function (r) { return r[2]; });
    var y = d3.scaleLinear().domain([0, ymax]).nice().range([ph, 0]), g = svg.append("g").attr("transform", "translate(" + m.l + "," + m.t + ")");
    g.append("g").attr("class", "grid").selectAll("line").data(y.ticks(4)).enter().append("line").attr("x1", 0).attr("x2", pw).attr("y1", y).attr("y2", y);
    g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(4).tickSize(0).tickPadding(6).tickFormat(function (v) { return S.fmtS(v); })).select(".domain").remove();
    var tv = [1, 10, 100, 1000, 10000].filter(function (v) { return v <= hist[hist.length - 1][1]; });
    g.append("g").attr("class", "axis").attr("transform", "translate(0," + ph + ")").call(d3.axisBottom(x).tickValues(tv).tickFormat(function (v) { return E.int(v); }));
    g.append("text").attr("x", pw).attr("y", ph + 34).attr("text-anchor", "end").text(E.t("sh_ax_prod"));
    g.append("text").attr("x", -m.l + 2).attr("y", -m.t + 52).text(E.t("sh_ax_stores"));
    hist.forEach(function (r) {
      var x0 = x(Math.max(1, r[0])), x1 = x(r[1]), hh = ph - y(r[2]);
      g.append("rect").attr("x", x0 + 0.5).attr("y", y(r[2])).attr("width", Math.max(1, x1 - x0 - 1)).attr("height", hh).attr("fill", PALE).attr("stroke", GREEN).attr("stroke-width", 0.8);
      S.hit(g, x0, 0, Math.max(3, x1 - x0), ph, function (cx, cy) { E.card(cx, cy, E.int(r[0]) + " – " + E.int(r[1]), [[E.t("sh_c_st"), E.int(r[2])]], GREEN); }, E.int(r[0]) + " – " + E.int(r[1]) + ": " + E.int(r[2]));
    });
    var marks = [[d.p50, E.t("sh_med") + " " + E.int(d.p50), 0, false], [d.p90, E.t("sh_p90") + " " + E.int(d.p90), 1, false], [d.cap, E.t("sh_cap") + " " + E.int(d.cap), 2, true], [d.p99, E.t("sh_p99") + " " + E.int(d.p99), 0, false]];
    marks.forEach(function (k) {
      var xx = x(Math.max(1, k[0])), ty = -8 - k[2] * 15;
      g.append("line").attr("class", k[3] ? "sh-ref" : "sh-stem").attr("x1", xx).attr("x2", xx).attr("y1", ty + 3).attr("y2", ph).attr("stroke", k[3] ? INK : "#7d8a85").attr("stroke-width", 1.3);
      var anchor = xx > pw - 70 ? "end" : "start";
      g.append("text").attr("class", "k halo s").attr("x", xx + (anchor === "end" ? -4 : 4)).attr("y", ty).attr("text-anchor", anchor).text(k[1]);
    });
    var gate = d.n > 0 && d.p50 <= d.p90 && d.p90 <= d.p99;
    S.take(s, gate ? E.t("sh_s1_t", { n: E.int(d.n), m: E.int(d.p50), p90: E.int(d.p90), p99: E.int(d.p99), z: E.int(d.zero), o: E.pct(d.share_over_cap, 1), cap: E.int(d.cap) }) : "");
  });

  // ------------------------------------------------------------------ S2 sales by store country
  S.reg("s2", sellerData, function (s, D, W) {
    var d = D.s2, phone = W < 560, lw = phone ? 106 : 168, gap = phone ? 14 : 36, pw = Math.max(80, (W - lw - gap - (phone ? 18 : 14)) / 2), rh = 21, top = 34;
    var rows = [{ eu: 1, nm: E.t(phone ? "sh_eu_s" : "sh_eu"), d: d.eu.eu, st: d.eu.eu.stores, ink: 1 }, { eu: 1, nm: E.t(phone ? "sh_rest_s" : "sh_rest"), d: d.eu.rest, st: d.eu.rest.stores, ink: 1 }];
    d.countries.forEach(function (c) { rows.push({ nm: S.cname(c.c), d: c, st: c.stores }); });
    var H = top + rows.length * rh + 28, svg = S.mk(s.plot, W, H), g = svg.append("g");
    var xm = d3.max(rows, function (r) { return r.d.on_sale; }), x1 = d3.scaleLinear().domain([0, Math.ceil(xm * 20) / 20]).range([0, pw]);
    var x2 = d3.scaleLinear().domain([0, Math.max(0.6, Math.ceil(d3.max(rows, function (r) { return r.d.p75 || 0; }) * 10) / 10)]).range([0, pw]);
    var ox1 = lw, ox2 = lw + pw + gap;
    [[ox1, x1, phone ? "sh_onsale_s" : "sh_onsale"], [ox2, x2, phone ? "sh_depth_s" : "sh_depth"]].forEach(function (p) {
      var ax = g.append("g").attr("class", "axis").attr("transform", "translate(" + p[0] + "," + (top - 6 + rows.length * rh + 2 + 4) + ")").call(d3.axisBottom(p[1]).ticks(phone ? 3 : 5).tickFormat(function (v) { return E.pct(v); }));
      ax.selectAll("text").attr("class", "s");
      g.append("text").attr("class", "k s").attr("x", p[0]).attr("y", 12).text(E.t(p[2]));
      g.append("g").attr("class", "grid").selectAll("line").data(p[1].ticks(phone ? 3 : 5)).enter().append("line").attr("x1", function (v) { return p[0] + p[1](v); }).attr("x2", function (v) { return p[0] + p[1](v); }).attr("y1", top - 6).attr("y2", top - 6 + rows.length * rh);
    });
    rows.forEach(function (r, i) {
      var cy = top + i * rh + rh / 2 - 6, col = r.ink ? INK : GREEN;
      if (i === 2) g.append("line").attr("x1", 0).attr("x2", W).attr("y1", cy - rh / 2).attr("y2", cy - rh / 2).attr("stroke", "#e4e1d8");
      g.append("text").attr("class", r.ink ? "k s" : "s").attr("x", lw - 8).attr("y", cy + 4).attr("text-anchor", "end").text(r.nm);
      g.append("circle").attr("class", "sh-mk").attr("cx", ox1 + x1(r.d.on_sale)).attr("cy", cy).attr("r", 4).attr("fill", col);
      if (r.d.p50 != null && (r.d.nd == null || r.d.nd >= 30)) {
        g.append("line").attr("class", "sh-rng").attr("x1", ox2 + x2(r.d.p25)).attr("x2", ox2 + x2(r.d.p75)).attr("y1", cy).attr("y2", cy).style("stroke", r.ink ? "#9aa0a3" : null);
        g.append("circle").attr("class", "sh-mk").attr("cx", ox2 + x2(r.d.p50)).attr("cy", cy).attr("r", 4).attr("fill", col);
      }
      S.hit(g, 0, cy - rh / 2, W, rh, function (cx, cy2) {
        var rr = [[E.t("sh_c_st"), E.int(r.st)], [E.t("sh_c_n"), E.int(r.d.n)], [E.t("sh_c_on"), E.pct(r.d.on_sale, 1)]];
        if (r.d.any_sale != null) rr.push([E.t("sh_c_any"), E.pct(r.d.any_sale)]);
        if (r.d.p50 != null) { rr.push([E.t("sh_c_d"), E.pct(r.d.p50)]); rr.push([E.t("sh_c_q"), E.pct(r.d.p25) + " – " + E.pct(r.d.p75)]); }
        E.card(cx, cy2, r.nm, rr, col);
      }, r.nm + ": " + E.pct(r.d.on_sale, 1));
    });
    var a = d.eu.eu, b = d.eu.rest, cs = d.countries.map(function (c) { return c.on_sale; });
    S.take(s, a.stores >= 30 && b.stores >= 30 ? E.t("sh_s2_t", { a: E.pct(a.on_sale, 1), b: E.pct(b.on_sale, 1), c: E.pct(a.p50), d: E.pct(b.p50), lo: E.pct(d3.min(cs), 1), hi: E.pct(d3.max(cs), 1) }) : "");
  });

  // ------------------------------------------------------------------ S3 prices by currency
  var s3All = false;
  S.reg("s3", sellerData, function (s, D, W) {
    var d = D.s3, cur = d.currencies, phone = W < 560, nshow = s3All ? cur.length : Math.min(12, cur.length), lw = 44, rw = phone ? 26 : 112, rh = 24, top = 8;
    var list = cur.slice(0, nshow), grid = E.gridArr(d.grid), H = top + list.length * rh + 44, svg = S.mk(s.plot, W, H), pw = W - lw - rw;
    var lo = Infinity, hi = -Infinity, tk = function (v) { var p = Math.pow(10, v); return E.usd(p, p < 1 ? 1 : 0); };
    list.forEach(function (c) { var q = E.dens(c.d), mx = d3.max(q); q.forEach(function (v, i) { if (v > mx * 0.02) { lo = Math.min(lo, grid[i]); hi = Math.max(hi, grid[i]); } }); lo = Math.min(lo, Math.log10(c.p10)); hi = Math.max(hi, Math.log10(c.p90)); });
    lo = Math.floor(lo); hi = Math.ceil(hi);
    var x = d3.scaleLinear().domain([lo, hi]).range([lw, lw + pw]), g = svg.append("g");
    var tv = d3.range(lo, hi + 1);
    g.append("g").attr("class", "grid").selectAll("line").data(tv).enter().append("line").attr("x1", x).attr("x2", x).attr("y1", top).attr("y2", top + list.length * rh);
    var ax = g.append("g").attr("class", "axis").attr("transform", "translate(0," + (top + list.length * rh + 4) + ")").call(d3.axisBottom(x).tickValues(tv).tickFormat(function (v) { return tk(v); }));
    ax.selectAll("text").attr("class", "s");
    g.append("text").attr("x", lw + pw).attr("y", H - 6).attr("text-anchor", "end").text(E.t("sh_ax_usd"));
    list.forEach(function (c, i) {
      var q = E.dens(c.d), mx = d3.max(q), by = top + i * rh + rh - 3, hgt = rh * 1.25, pts = [];
      q.forEach(function (v, j) { if (grid[j] >= lo && grid[j] <= hi) pts.push([x(grid[j]), by - v / mx * hgt]); });
      var area = d3.area().x(function (p) { return p[0]; }).y0(by).y1(function (p) { return p[1]; });
      g.append("path").attr("d", area(pts)).attr("fill", PALE).attr("stroke", GREEN).attr("stroke-width", 1).attr("opacity", 0.95);
    });
    list.forEach(function (c, i) {
      var by = top + i * rh + rh - 3;
      g.append("line").attr("class", "sh-rng").attr("x1", x(Math.log10(c.p10))).attr("x2", x(Math.log10(c.p90))).attr("y1", by + 1).attr("y2", by + 1).style("stroke-width", 2.5).style("stroke", "#5d8f80");
      g.append("circle").attr("class", "sh-mk").attr("cx", x(Math.log10(c.p50))).attr("cy", by + 1).attr("r", 3.5).attr("fill", INK);
      g.append("text").attr("class", "k s").attr("x", lw - 8).attr("y", by - 2).attr("text-anchor", "end").text(c.cur);
      if (!phone) g.append("text").attr("class", "s").attr("x", lw + pw + 10).attr("y", by - 2).text(E.t("sh_med") + " " + E.usd(c.p50));
      S.hit(g, 0, top + i * rh, W, rh, function (cx, cy) {
        E.card(cx, cy, c.cur, [[E.t("sh_c_p"), E.int(c.n)], [E.t("sh_c_st"), E.int(c.stores)], [E.t("sh_c_m"), E.usd(c.p50)], [E.t("sh_c_r"), E.usd(c.p10) + " – " + E.usd(c.p90)]], GREEN);
      }, c.cur + ": " + E.usd(c.p50));
    });
    var btn = s.fig.querySelector(".ec-more");
    if (cur.length > 12) {
      if (!btn) { btn = S.el("button", "ec-more"); btn.type = "button"; s.fig.appendChild(btn); btn.addEventListener("click", function () { s3All = !s3All; all(); }); }
      btn.textContent = s3All ? E.t("sh_less") : E.t("sh_more", { n: E.int(cur.length) });
    }
    var usd = cur.filter(function (c) { return c.cur === "USD"; })[0], ms = cur.map(function (c) { return c.p50; });
    S.take(s, usd && usd.n >= 1000 ? E.t("sh_s3_t", { k: E.int(cur.length), lo: E.usd(d3.min(ms)), hi: E.usd(d3.max(ms)), u: E.usd(usd.p50), n: E.int(usd.n), p10: E.usd(usd.p10), p90: E.usd(usd.p90) }) : "");
    var rm = d.removed, nt = document.getElementById("sh-s3n");
    if (nt) nt.textContent = E.t("sh_s3_rm", { r: E.int(rm.removed), p: E.int(rm.products), s: E.pct(rm.share, 2), d: E.int(rm.demo_stores), dp: E.int(rm.demo_products) });
  });

  // ------------------------------------------------------------------ S4 variants and options
  S.reg("s4", sellerData, function (s, D, W) {
    var d = D.s4, plot = s.plot, two = plot.querySelector(".sh-two");
    if (!two) { plot.textContent = ""; two = S.el("div", "sh-two"); plot.appendChild(two); two.appendChild(S.el("div")); two.appendChild(S.el("div")); }
    var col = (W < 680 ? W : (W - 26) / 2), phone = W < 560;
    function bars(host, title, rows, lw, fmt, tip) {
      host.textContent = ""; var rh = 24, H = 22 + rows.length * rh + 6, svg = S.mk(host, col, H), g = svg.append("g"), pw = col - lw - (phone ? 54 : 64);
      var x = d3.scaleLinear().domain([0, d3.max(rows, function (r) { return r.v; })]).range([0, pw]);
      g.append("text").attr("class", "k s").attr("x", 0).attr("y", 11).text(title);
      rows.forEach(function (r, i) {
        var y = 22 + i * rh;
        g.append("text").attr("class", "s").attr("x", lw - 8).attr("y", y + 14).attr("text-anchor", "end").text(r.l);
        g.append("rect").attr("x", lw).attr("y", y + 3).attr("height", 14).attr("width", Math.max(1, x(r.v))).attr("fill", PALE).attr("stroke", GREEN);
        g.append("text").attr("class", "s k").attr("x", lw + x(r.v) + 5).attr("y", y + 14).text(fmt(r.v));
        S.hit(g, 0, y, col, rh, function (cx, cy) { E.card(cx, cy, r.l, tip(r), GREEN); }, r.l + ": " + fmt(r.v));
      });
    }
    var bl = ["sh_v1", "sh_v2", "sh_v3", "sh_v4", "sh_v5"];
    bars(two.children[0], E.t("sh_bins"), d.bins.map(function (b, i) { return { l: E.t(bl[i]), v: b[2] }; }), phone ? 78 : 96, function (v) { return E.pct(v, 1); }, function (r) { return [[E.t("sh_c_sh"), E.pct(r.v, 1)]]; });
    bars(two.children[1], E.t("sh_opts"), d.options.map(function (o) { return { l: o.opt === "title" ? E.t("sh_title_opt") : S.cap(o.opt), v: o.share, st: o.stores }; }), phone ? 104 : 132,
      function (v) { return E.pct(v, v < 0.1 ? 1 : 0); }, function (r) { return [[E.t("sh_c_sh"), E.pct(r.v, 1)], [E.t("sh_c_st"), E.int(r.st)]]; });
    var o = d.options.filter(function (x) { return x.opt !== "title"; });
    S.take(s, d.n > 0 && o.length > 1 ? E.t("sh_s4_t", { s: E.pct(d.single, 0), m: E.int(d.median), p90: E.int(d.p90), o1: S.cap(o[0].opt), o1s: E.pct(o[0].share, 0), o2: S.cap(o[1].opt), o2s: E.pct(o[1].share, 0) }) : "");
  });

  // ------------------------------------------------------------------ S5 listings in a search term
  var cur5 = null, s5All = false, sel5 = null;
  function title5(o) { return E.vi() ? o.label_vi : o.label_en; }
  S.reg("s5", function () { return Promise.all([sellerData(), S.load()]).then(function (a) { return a[0]; }); }, function (s, D, W) {
    var L = D.s5, grid = E.gridArr(D.s3.grid);
    if (cur5 == null) { var k = E.kw(); cur5 = k != null && L[k] && L[k].status !== "few" ? k : 12; }
    if (!sel5) {
      var host = document.getElementById("sh-sel"); host.textContent = "";
      host.appendChild(S.el("span", null, E.t("sh_term")));
      sel5 = E.slotSelect(host, L.map(function (o) { return { slot: o.slot, label_en: o.label_en, label_vi: o.label_vi, ok: o.status !== "few", why_en: "too few items", why_vi: "quá ít sản phẩm" }; }), cur5, function (v) { cur5 = v; all(); });
      E.onLang(function () { host.firstChild.textContent = E.t("sh_term"); });
    }
    var o = L[cur5], phone = W < 560, H = 210, m = { l: phone ? 26 : 12, r: phone ? 30 : 12, t: 22, b: 40 }, pw = W - m.l - m.r, ph = H - m.t - m.b, svg = S.mk(s.plot, W, H);
    if (o.d) {
      var q = E.dens(o.d), mx = d3.max(q), lo = Infinity, hi = -Infinity;
      q.forEach(function (v, i) { if (v > mx * 0.015) { lo = Math.min(lo, grid[i]); hi = Math.max(hi, grid[i]); } });
      lo = Math.floor(Math.min(lo, Math.log10(o.p10)) * 2) / 2; hi = Math.ceil(Math.max(hi, Math.log10(o.p90)) * 2) / 2;
      var x = d3.scaleLinear().domain([lo, hi]).range([m.l, m.l + pw]), g = svg.append("g"), by = m.t + ph, pts = [];
      q.forEach(function (v, i) { if (grid[i] >= lo && grid[i] <= hi) pts.push([x(grid[i]), by - v / mx * (ph - 6)]); });
      g.append("path").attr("d", d3.area().x(function (p) { return p[0]; }).y0(by).y1(function (p) { return p[1]; })(pts)).attr("fill", PALE).attr("stroke", GREEN);
      var tv = []; for (var e = Math.ceil(lo); e <= hi; e++) [1, 2, 5].forEach(function (mm) { var v = mm * Math.pow(10, e); if (Math.log10(v) >= lo && Math.log10(v) <= hi) tv.push(v); });
      var big = tv.filter(function (v) { return Math.abs(Math.log10(v) - Math.round(Math.log10(v))) < 1e-9; });
      g.append("g").attr("class", "axis").attr("transform", "translate(0," + (by + 4) + ")").call(d3.axisBottom(x).tickValues((phone ? big : tv).map(Math.log10)).tickFormat(function (t) { var p = Math.pow(10, t); return E.usd(p, p < 1 ? 1 : 0); })).selectAll("text").attr("class", "s");
      g.append("text").attr("x", m.l + pw).attr("y", H - 4).attr("text-anchor", "end").text(E.t("sh_ax_usd"));
      [["p10", 1], ["p25", 0], ["p50", 0], ["p75", 0], ["p90", 1]].forEach(function (k) {
        var xx = x(Math.log10(o[k[0]])), med = k[0] === "p50";
        g.append("line").attr("x1", xx).attr("x2", xx).attr("y1", by).attr("y2", by - (med ? ph - 4 : ph * 0.45)).attr("stroke", med ? INK : "#5d8f80").attr("stroke-width", med ? 1.6 : 1);
        if (k[1] || med) g.append("text").attr("class", "k halo s").attr("x", xx).attr("y", med ? m.t - 6 : by - ph * 0.45 - 4).attr("text-anchor", "middle").text(E.usd(o[k[0]]));
      });
      S.hit(g, m.l, m.t - 10, pw, ph + 10, function (cx, cy) { E.card(cx, cy, title5(o), [[E.t("sh_c_p"), E.int(o.n)], [E.t("sh_c_st"), E.int(o.stores)], ["10%", E.usd(o.p10)], ["25%", E.usd(o.p25)], [E.t("sh_c_m"), E.usd(o.p50)], ["75%", E.usd(o.p75)], ["90%", E.usd(o.p90)]], GREEN); }, title5(o));
      S.take(s, E.t("sh_s5_t", { t: title5(o), n: E.int(o.n), st: E.int(o.stores), m: E.usd(o.p50), a: E.usd(o.p25), b: E.usd(o.p75), x: E.times(o.spread) }));
    } else {
      svg.remove(); s.plot.textContent = "";
      S.take(s, o.status === "median" ? E.t("sh_s5_t2", { t: title5(o), n: E.int(o.n), m: E.usd(o.p50) }) : E.t("sh_s5_few", { t: title5(o), n: E.int(o.n) }));
    }
    var dr = o.drift, extra = "";
    if (dr != null && dr >= 0.15 && o.status !== "few") extra = E.t("sh_s5_dr", { d: E.pct(dr) });
    if (s.take && extra) s.take.textContent += " " + extra;
    // table of every term
    var th = document.getElementById("sh-s5t"); th.textContent = "";
    var tb = S.el("table", "sh-tab"), hd = S.el("tr"), cols = [["sh_c_t", 0], ["sh_c_p", 1], ["sh_c_st", 1], ["sh_c_m", 1], ["sh_c_spread", 1], ["sh_c_drift", 1]].filter(function (c, k) { return !(phone && k === 2); });
    cols.forEach(function (c) { hd.appendChild(S.el("th", c[1] ? "n" : null, E.t(c[0]))); }); tb.appendChild(S.el("thead")).appendChild(hd);
    var body = S.el("tbody"); tb.appendChild(body);
    L.forEach(function (r, i) {
      if (!s5All && i >= 8 && i !== cur5) return;
      var tr = S.el("tr", (i === cur5 ? "sh-on " : "") + (r.status === "few" ? "sh-grey" : ""));
      tr.appendChild(S.el("td", null, title5(r) + (r.status === "few" ? " (" + E.t("sh_stat_few") + ")" : r.status === "median" ? " (" + E.t("sh_stat_median") + ")" : "")));
      [E.int(r.n), E.int(r.stores), r.p50 != null ? E.usd(r.p50) : "–", r.status === "full" ? E.times(r.spread) : "–", r.drift != null && r.status !== "few" ? E.pct(r.drift) : "–"].forEach(function (v, k) { if (phone && k === 1) return; var td = S.el("td", "n", v); if (k === 2) td.style.whiteSpace = "nowrap"; tr.appendChild(td); });
      if (r.status !== "few") { tr.style.cursor = "pointer"; tr.addEventListener("click", function () { cur5 = r.slot; sel5.set(r.slot); E.setKw(r.slot); all(); }); }
      body.appendChild(tr);
    });
    th.appendChild(tb);
    var more = S.el("button", "ec-more", E.t(s5All ? "sh_showfew" : "sh_showall")); more.type = "button"; more.addEventListener("click", function () { s5All = !s5All; all(); }); th.appendChild(more);
  });
})();
