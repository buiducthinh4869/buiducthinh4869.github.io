/* E-commerce atlas v2.0, Shopify chapter, part 6 of 6: Research notes SR1 (reach as gravity, descriptive) and SR2 (price endings by
   currency). Data: research.json. Uses the figure helpers of ecom_shopify_seller.js (S.reg, S.mk, S.hit). No estimates. */
(function () {
  "use strict";
  var E = window.EC, S = E && E.sh;
  if (!E || !S || !S.reg || typeof d3 === "undefined") return;
  var GREEN = "#0f8a6a", PALE = "#cfe5de", INK = "#23272b";
  var BAND = ["#d6ece4", "#a3d3c3", "#5eb097", "#1f8a6c", "#0a5a46"], GREYB = ["#ececE6", "#d3d3cb", "#b2b3ac", "#8d8f8a", "#63676a"];
  E.add({
    sh_r1_size: "Stores by published products", sh_r1_dest: "Countries on the list (median, middle half)", sh_r1_ab: "Ship abroad",
    sh_r1_ori: "Where the destinations lie", sh_r1_a: "stores' destinations", sh_r1_w: "all countries", sh_r1_st: "{n} stores",
    sh_band0: "under {a} km", sh_band: "{a} to {b} km", sh_bandN: "{a} km or more",
    sh_r1_t: "Stores of every size name destinations abroad: the share that ship abroad runs from {lo} to {hi} across the {k} size groups, and the median list holds {m1} to {m2} countries. In the {c} largest store countries, {a} to {b} of the destinations on short lists lie within {km} km of the store, against {c1} to {c2} of the countries of the world.",
    sh_r2_t: "The cents of a price differ a lot by currency. In Brazilian reais {b99} of prices end in .99; in Indian rupees {i00} end in .00. Among the {k} currencies with cents, the share ending in .99 runs from {lo99} to {hi99}.",
    sh_r2_99: ".99", sh_r2_95: ".95", sh_r2_00: ".00", sh_r2_n: "variant prices", sh_r2_ax: "share of variant prices",
    sh_r1_lo: "Stores by size and where they ship", sh_r1_cnt: "countries"
  }, {
    sh_r1_size: "Cửa hàng theo số sản phẩm đã đăng", sh_r1_dest: "Số nước trong danh sách (trung vị, nửa giữa)", sh_r1_ab: "Giao ra nước ngoài",
    sh_r1_ori: "Các nơi giao tới nằm ở đâu", sh_r1_a: "nơi giao tới của cửa hàng", sh_r1_w: "mọi nước", sh_r1_st: "{n} cửa hàng",
    sh_band0: "dưới {a} km", sh_band: "{a} đến {b} km", sh_bandN: "từ {a} km trở lên",
    sh_r1_t: "Cửa hàng ở mọi quy mô đều nêu nơi giao tới ở nước ngoài: tỷ lệ giao ra nước ngoài chạy từ {lo} đến {hi} qua {k} nhóm quy mô, và danh sách trung vị có {m1} đến {m2} nước. Ở {c} nước đặt cửa hàng lớn nhất, {a} đến {b} số nơi giao tới trong danh sách ngắn nằm trong phạm vi {km} km quanh cửa hàng, so với {c1} đến {c2} số nước trên thế giới.",
    sh_r2_t: "Phần xu của giá khác nhau rất nhiều theo đồng tiền. Với real Brazil, {b99} số giá có đuôi .99; với rupee Ấn Độ, {i00} có đuôi .00. Trong {k} đồng tiền có xu, tỷ lệ đuôi .99 chạy từ {lo99} đến {hi99}.",
    sh_r2_99: ".99", sh_r2_95: ".95", sh_r2_00: ".00", sh_r2_n: "giá biến thể", sh_r2_ax: "tỷ lệ giá biến thể",
    sh_r1_lo: "Cửa hàng theo quy mô và nơi giao", sh_r1_cnt: "nước"
  });
  function bandLabel(ke, i) {
    return i === 0 ? E.t("sh_band0", { a: E.int(ke[0]) }) : i === ke.length ? E.t("sh_bandN", { a: E.int(ke[i - 1]) }) : E.t("sh_band", { a: E.int(ke[i - 1]), b: E.int(ke[i]) });
  }
  function sizeLabel(r) { return r.hi == null ? E.int(r.lo) + "+" : E.int(r.lo) + " – " + E.int(r.hi - 1); }

  // ------------------------------------------------------------------ SR1
  S.reg("r1", S.dload("research.json"), function (s, D, W) {
    var d = D.gravity, phone = W < 560, plot = s.plot, two = plot.querySelector(".sh-two");
    if (!two) { plot.textContent = ""; two = S.el("div", "sh-two"); plot.appendChild(two); two.appendChild(S.el("div")); two.appendChild(S.el("div")); }
    var col = W < 680 ? W : (W - 26) / 2;
    // left: size groups
    (function () {
      var host = two.children[0], rows = d.size, rh = 30, lw = phone ? 76 : 84, top = 34, H = top + rows.length * rh + 30, svg = S.mk(host, col, H), g = svg.append("g"), pw = col - lw - 6;
      var hw = Math.round(pw * 0.58), gp = 14, bw = pw - hw - gp;
      var mx = Math.max(250, d3.max(rows, function (r) { return r.p75; })), x = d3.scaleLog().domain([1, mx]).range([0, hw]), xb = d3.scaleLinear().domain([0, 1]).range([0, bw]);
      g.append("text").attr("class", "k s").attr("x", 0).attr("y", 11).text(E.t("sh_r1_size"));
      g.append("text").attr("class", "s").attr("x", lw).attr("y", 26).text(phone ? E.t("sh_r1_cnt") : E.t("sh_r1_dest"));
      g.append("text").attr("class", "s").attr("x", lw + hw + gp).attr("y", 26).text(E.t("sh_r1_ab"));
      var ax = g.append("g").attr("class", "axis").attr("transform", "translate(" + lw + "," + (top + rows.length * rh + 2) + ")").call(d3.axisBottom(x).tickValues([1, 10, 100]).tickFormat(function (v) { return E.int(v); }));
      ax.selectAll("text").attr("class", "s");
      var ab = g.append("g").attr("class", "axis").attr("transform", "translate(" + (lw + hw + gp) + "," + (top + rows.length * rh + 2) + ")").call(d3.axisBottom(xb).tickValues([0, 0.5, 1]).tickFormat(function (v) { return E.pct(v); }));
      ab.selectAll("text").attr("class", "s");
      rows.forEach(function (r, i) {
        var cy = top + i * rh + rh / 2;
        g.append("text").attr("class", "s k").attr("x", lw - 8).attr("y", cy + 4).attr("text-anchor", "end").text(sizeLabel(r));
        g.append("line").attr("class", "sh-rng").attr("x1", lw + x(Math.max(1, r.p25))).attr("x2", lw + x(Math.max(1.01, r.p75))).attr("y1", cy).attr("y2", cy);
        g.append("circle").attr("class", "sh-mk").attr("cx", lw + x(Math.max(1, r.p50))).attr("cy", cy).attr("r", 4).attr("fill", GREEN);
        g.append("rect").attr("x", lw + hw + gp).attr("y", cy - 6).attr("width", xb(r.abroad)).attr("height", 12).attr("fill", PALE).attr("stroke", GREEN);
        g.append("text").attr("class", "s k").attr("x", lw + hw + gp + xb(r.abroad) + 4).attr("y", cy + 4).text(E.pct(r.abroad));
        S.hit(g, 0, cy - rh / 2, col, rh, function (cx, cy2) {
          E.card(cx, cy2, sizeLabel(r), [[E.t("sh_r1_st", { n: "" }).replace(/\s+$/, ""), E.int(r.n)], [E.t("sh_r1_dest"), E.int(r.p25) + " – " + E.int(r.p75) + " (" + E.int(r.p50) + ")"], [E.t("sh_r1_ab"), E.pct(r.abroad)]], GREEN);
        }, sizeLabel(r));
      });
    })();
    // right: distance bands
    (function () {
      var host = two.children[1], ke = d.km_edges, os = d.origins.filter(function (o) { return o.band && o.pairs >= 30; }), rh = 40, top = 52, lw = phone ? 98 : 112, H = top + os.length * rh + 6, svg = S.mk(host, col, H), g = svg.append("g"), pw = col - lw - 8;
      g.append("text").attr("class", "k s").attr("x", 0).attr("y", 11).text(E.t("sh_r1_ori"));
      var lx = 0, ly = 28;
      BAND.forEach(function (c, i) {
        var t = bandLabel(ke, i), w = t.length * 5.6 + 20;
        if (lx + w > col) { lx = 0; ly += 14; }
        g.append("rect").attr("x", lx).attr("y", ly - 8).attr("width", 10).attr("height", 10).attr("fill", c);
        g.append("text").attr("class", "s").attr("x", lx + 14).attr("y", ly + 1).text(t); lx += w + 6;
      });
      top = ly + 14; H = top + os.length * rh + 6; svg.attr("viewBox", "0 0 " + col + " " + H).attr("height", H);
      os.forEach(function (o, i) {
        var y = top + i * rh, nm = S.cname(o.c);
        g.append("text").attr("class", "s k").attr("x", lw - 8).attr("y", y + 11).attr("text-anchor", "end").text(nm);
        g.append("text").attr("class", "s").attr("x", lw - 8).attr("y", y + 25).attr("text-anchor", "end").text(E.t("sh_r1_st", { n: E.int(o.stores) }));
        [[o.band, BAND, 14, 0, "sh_r1_a"], [o.base, GREYB, 8, 17, "sh_r1_w"]].forEach(function (b) {
          var acc = 0; b[0].forEach(function (v, k) { g.append("rect").attr("x", lw + acc * pw).attr("y", y + b[3]).attr("width", Math.max(0, v * pw)).attr("height", b[2]).attr("fill", b[1][k]); acc += v; });
        });
        S.hit(g, 0, y - 4, col, rh - 2, function (cx, cy) {
          var rr = []; o.band.forEach(function (v, k) { rr.push([bandLabel(ke, k), E.pct(v) + " · " + E.pct(o.base[k])]); });
          rr.push(E.t("sh_r1_a") + " · " + E.t("sh_r1_w")); E.card(cx, cy, nm, rr, GREEN);
        }, nm);
      });
    })();
    var sz = d.size, os2 = d.origins.filter(function (o) { return o.band && o.pairs >= 30; }), ke2 = d.km_edges, near = function (a) { return a[0] + a[1] + a[2]; };
    if (sz.length && os2.length) {
      var nb = os2.map(function (o) { return near(o.band); }), nw = os2.map(function (o) { return near(o.base); });
      S.take(s, E.t("sh_r1_t", { lo: E.pct(d3.min(sz, function (r) { return r.abroad; })), hi: E.pct(d3.max(sz, function (r) { return r.abroad; })), k: E.int(sz.length), m1: E.int(d3.min(sz, function (r) { return r.p50; })), m2: E.int(d3.max(sz, function (r) { return r.p50; })),
        c: E.int(os2.length), a: E.pct(d3.min(nb)), b: E.pct(d3.max(nb)), km: E.int(ke2[2]), c1: E.pct(d3.min(nw)), c2: E.pct(d3.max(nw)) }));
    } else S.take(s, "");
  });

  // ------------------------------------------------------------------ SR2
  S.reg("r2", S.dload("research.json"), function (s, D, W) {
    var d = D.endings, rows = d.rows.filter(function (r) { return r.c99 != null && r.c00 != null; }), phone = W < 560, lw = 44, rw = phone ? 8 : 76, rh = 22, top = 38, pw = W - lw - rw, H = top + rows.length * rh + 34;
    var svg = S.mk(s.plot, W, H), g = svg.append("g"), x = d3.scaleLinear().domain([0, 1]).range([lw, lw + pw]);
    var ser = [["c99", "sh_r2_99", GREEN, "c"], ["c95", "sh_r2_95", INK, "s"], ["c00", "sh_r2_00", "#7a5aa6", "d"]];
    var lx = lw;
    ser.forEach(function (k) {
      g.append("path").attr("d", d3.symbol().type(k[3] === "c" ? d3.symbolCircle : k[3] === "s" ? d3.symbolSquare : d3.symbolDiamond).size(60)()).attr("transform", "translate(" + (lx + 5) + ",14)").attr("fill", k[2]);
      g.append("text").attr("class", "k s").attr("x", lx + 14).attr("y", 18).text(E.t(k[1])); lx += 60;
    });
    g.append("g").attr("class", "grid").selectAll("line").data(x.ticks(5)).enter().append("line").attr("x1", x).attr("x2", x).attr("y1", top - 6).attr("y2", top - 6 + rows.length * rh);
    g.append("g").attr("class", "axis").attr("transform", "translate(0," + (top - 4 + rows.length * rh) + ")").call(d3.axisBottom(x).ticks(5).tickFormat(function (v) { return E.pct(v); })).selectAll("text").attr("class", "s");
    g.append("text").attr("x", lw + pw).attr("y", H - 4).attr("text-anchor", "end").text(E.t("sh_r2_ax"));
    if (!phone) g.append("text").attr("class", "s").attr("x", lw + pw + 10).attr("y", 18).text(E.t("sh_r2_n"));
    rows.forEach(function (r, i) {
      var cy = top + i * rh + rh / 2 - 6;
      g.append("text").attr("class", "k s").attr("x", lw - 8).attr("y", cy + 4).attr("text-anchor", "end").text(r.currency);
      g.append("line").attr("class", "sh-stem").attr("x1", x(Math.min(r.c99, r.c95, r.c00))).attr("x2", x(Math.max(r.c99, r.c95, r.c00))).attr("y1", cy).attr("y2", cy).attr("stroke-width", 1);
      ser.forEach(function (k) { g.append("path").attr("d", d3.symbol().type(k[3] === "c" ? d3.symbolCircle : k[3] === "s" ? d3.symbolSquare : d3.symbolDiamond).size(64)()).attr("transform", "translate(" + x(r[k[0]]) + "," + cy + ")").attr("fill", k[2]).attr("stroke", "#faf9f5").attr("stroke-width", 0.8); });
      if (!phone) g.append("text").attr("class", "s").attr("x", lw + pw + 10).attr("y", cy + 4).text(S.fmtS(r.n));
      S.hit(g, 0, cy - rh / 2, W, rh, function (cx, cy2) {
        E.card(cx, cy2, r.currency, [[E.t("sh_r2_n"), E.int(r.n)], [E.t("sh_r2_99"), E.pct(r.c99, 1)], [E.t("sh_r2_95"), E.pct(r.c95, 1)], [E.t("sh_r2_00"), E.pct(r.c00, 1)]], GREEN);
      }, r.currency);
    });
    var br = rows.filter(function (r) { return r.currency === "BRL"; })[0], inr = rows.filter(function (r) { return r.currency === "INR"; })[0];
    S.take(s, br && inr ? E.t("sh_r2_t", { b99: E.pct(br.c99), i00: E.pct(inr.c00), k: E.int(rows.length), lo99: E.pct(d3.min(rows, function (r) { return r.c99; })), hi99: E.pct(d3.max(rows, function (r) { return r.c99; })) }) : "");
  });
})();
