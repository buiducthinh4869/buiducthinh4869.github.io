/* Trade atlas, section 11: one country up close, drawn as charts (Thinh, 2026-12-10: the tables were dull).
   Headline numbers; exports by industry group over the years (stacked area); the export mix of the latest year
   (donut); the ten largest exports (bars, coloured by industry); the strongest positions (SPP score bars); the chokepoint products it holds (world share bars); its share of US imports in listed and other
   products (slope chart). Industry colours from TA.SECT. Missing data say so; nothing is filled in.
   Text in TA.add (EN, VI); tooltips with textContent. Replaces the tables of trade_pos.js. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    u_x: "Exports", u_xch: "{p} since {y0}", u_xr: "Rank by exports", u_f: "Fitness rank", u_n: "Products with RCA of 1 or more",
    u_not: "not ranked", u_of: "of {n}",
    u_area: "What {c} exports, {y0} to {y1}, by industry", u_area_s: "Stacked areas: export value of each industry group (current US$).",
    u_mix: "Export mix of {c}, {y}", u_mix_c: "exports", u_top: "{c}: ten largest exports, {y}", u_top_s: "Bar = value; label = share of world exports. Click a bar to see the product on the map.",
    u_pos: "{c}: strongest positions, {y}", u_pos_s: "Bar = SPP score (average of its three parts, z-scores); label = percentile and world share. Click to see the product on the map.", u_pct: "percentile {p}",
    u_ch: "{c}: chokepoint products held, {y}: {n}", u_ch_s: "Share of world exports; the dashed line marks one half. Click to see the product on the map.",
    u_ch0: "{c} held no chokepoint product in {y}.", u_us: "{c}: share of US imports, 2017 to {y}", u_us_s: "Products on the tariff lists and products left off.",
    u_none: "No data.", u_reex: "Part of this country's exports are re-exports of goods made elsewhere.", u_go: "Show on the map",
    u_sh_c: "Share of the country's exports:", u_yr: "Year {y}", u_tot: "Total", u_in: "of world exports"
  }, {
    u_x: "Xuất khẩu", u_xch: "{p} so với {y0}", u_xr: "Hạng theo xuất khẩu", u_f: "Hạng Fitness", u_n: "Số sản phẩm có RCA từ 1 trở lên",
    u_not: "không xếp hạng", u_of: "trên {n}",
    u_area: "{c} xuất khẩu gì, {y0} đến {y1}, theo ngành", u_area_s: "Các vùng chồng lên nhau: giá trị xuất khẩu của từng nhóm ngành (US$ hiện hành).",
    u_mix: "Cơ cấu xuất khẩu của {c}, năm {y}", u_mix_c: "xuất khẩu", u_top: "{c}: mười mặt hàng xuất khẩu lớn nhất, năm {y}", u_top_s: "Thanh = giá trị; nhãn = thị phần xuất khẩu thế giới. Bấm vào một thanh để xem sản phẩm trên bản đồ.",
    u_pos: "{c}: các vị thế mạnh nhất, năm {y}", u_pos_s: "Thanh = điểm SPP (trung bình ba thành phần, điểm z); nhãn = phân vị và thị phần thế giới. Bấm để xem sản phẩm trên bản đồ.", u_pct: "phân vị {p}",
    u_ch: "{c}: sản phẩm điểm nghẽn nắm giữ, năm {y}: {n}", u_ch_s: "Thị phần xuất khẩu thế giới; đường nét đứt là mốc một nửa. Bấm để xem sản phẩm trên bản đồ.",
    u_ch0: "{c} không nắm sản phẩm điểm nghẽn nào năm {y}.", u_us: "{c}: thị phần trong nhập khẩu của Mỹ, 2017 đến {y}", u_us_s: "Sản phẩm trong danh sách thuế và sản phẩm không bị đánh thuế.",
    u_none: "Không có dữ liệu.", u_reex: "Một phần xuất khẩu của nước này là tái xuất hàng làm ở nơi khác.", u_go: "Xem trên bản đồ",
    u_sh_c: "Tỷ trọng trong xuất khẩu của nước:", u_yr: "Năm {y}", u_tot: "Tổng", u_in: "xuất khẩu thế giới"
  });
  function yi(y) { return T.Y.indexOf(+y); }
  function axisStyle(g) { g.selectAll("path").attr("stroke", T.RULE); g.selectAll("line").attr("stroke", T.RULE); g.selectAll("text").attr("fill", T.MUTED).attr("font-size", 11); }
  function go(k) { T.setProduct(k); var s = document.querySelector('[data-ta="sky"]'); if (s) s.scrollIntoView({ behavior: T.reduced() ? "auto" : "smooth" }); }
  function bn(v) { return T.usd(v); }   // v in thousand US$

  T.mount("tool", ["choke", "shock"], function (fig, CH, SH) {
    if (!fig._onc) { fig._onc = 1; T.on("c", function () { if (fig._redraw) fig._redraw(); }); T.on("tm", function () { if (fig._redraw) fig._redraw(); }); }
    var fb = fig.querySelector(".ta-tfind");
    if (fb && !fb._s) {
      fb._s = 1;
      var w = T.search(fb, { ph: function () { return T.t("cfind"); }, find: function (q) { return T.findC(q, 8); },
        label: function (c) { return T.cname(c) + " (" + c + ")"; }, pick: function (c) { T.setCountry(c); } });
      T.onLang(w._relabel);
    }
    // a year for the whole lookup (Thinh, 2026-12-10); the US share stays 2017 to the latest year
    if (!fig._tb) fig._tb = T.timebar(fig, { id: "tool", min: T.Y[0], max: T.YL, onChange: function () { draw(); } });
    draw();
    function draw() {
    var iso = T.st.c, y = fig._tb.st.y, j = yi(y), cn = T.cname(iso), yl = T.YL;
    // Exports | Imports switch: the import file has the same shape, so the industry areas and the mix reuse this code;
    // the import panels are drawn by trade_tool_imp.js (TA.toolImp)
    var im = !!(T.imp && T.imp() && T.toolImp);
    function tk(k) { return im && T.TX.en[k + "_i"] != null ? k + "_i" : k; }
    (im ? T.loadCI(iso) : T.loadC(iso)).then(function (cf) {
      if (iso !== T.st.c || im !== !!(T.imp && T.imp() && T.toolImp)) return;
      var out = T.plot(fig); out.classList.add("ta-drawn");
      var grid = T.el("div", "ta-tool2"); out.appendChild(grid);
      function panel(cls, h, sub) {
        var p = T.el("div", "ta-tp " + (cls || "")); if (h) p.appendChild(T.el("h3", null, h)); if (sub) p.appendChild(T.el("p", "ta-tsub", sub));
        grid.appendChild(p); return p;
      }
      function none(p, t) { p.appendChild(T.el("p", "cp-note", t || T.t("u_none"))); }
      var X = (im ? T.C.M : T.C.X)[iso] || [];

      // ---- headline numbers
      var head = panel("ta-wide ta-heads");
      // whose numbers these are: the country's name in its identity colour, with its code and region (Thinh, 2026-12-10)
      var who = T.el("div", "ta-who"); who.style.borderLeftColor = T.ccol(iso);
      var wn = T.el("div", "ta-who-n", cn); wn.style.color = T.ink(T.ccol(iso)); who.appendChild(wn);
      who.appendChild(T.el("div", "ta-who-s", iso + (T.rname(iso) ? " · " + T.rname(iso) : "")));
      head.appendChild(who);
      var rkx = Object.keys(T.C.X).filter(function (c) { return T.C.X[c][j] != null; }).sort(function (a, b) { return T.C.X[b][j] - T.C.X[a][j]; });
      var i0 = X.findIndex(function (v) { return v != null; });
      (im ? T.toolImp.heads(iso, y, j, cf) : [[T.t("u_x") + " " + y, X[j] == null ? "–" : bn(X[j]), X[j] != null && i0 >= 0 && i0 < j ? T.t("u_xch", { p: T.pp(X[j] / X[i0] - 1, 0) + "%", y0: T.Y[i0] }) : ""],
        [T.t("u_xr"), X[j] == null ? "–" : String(rkx.indexOf(iso) + 1), T.t("u_of", { n: rkx.length })],
        [T.t("u_f"), (T.C.rankF[iso] || [])[j] ? String(T.C.rankF[iso][j]) : "–", (T.C.rankF[iso] || [])[j] ? T.t("u_of", { n: T.C.nF[j] }) : T.t("u_not")],
        [T.t("u_n"), (T.C.n_rca1[iso] || [])[j] == null ? "–" : T.nf(T.C.n_rca1[iso][j], 0), y]
      ]).forEach(function (q) {
        var b = T.el("div", "ta-head"); b.appendChild(T.el("div", "ta-head-l", q[0])); b.appendChild(T.el("div", "ta-head-v", q[1]));
        if (q[2]) b.appendChild(T.el("div", "ta-head-s", String(q[2]))); head.appendChild(b);
      });
      if (T.C.reexport.indexOf(iso) >= 0) head.appendChild(T.el("p", "cp-note ta-wide", T.t("u_reex")));

      // ---- exports by industry over the years (stacked area)
      var years = T.Y.filter(function (yy) { return cf.y[String(yy)] || (cf.rest || {})[String(yy)]; });
      var gx = {};   // group key -> value by year
      years.forEach(function (yy) {
        var acc = {};
        (cf.y[String(yy)] || []).forEach(function (r) { var s = T.sect(r[0])[0]; acc[s] = (acc[s] || 0) + r[1]; });
        ((cf.rest || {})[String(yy)] || []).forEach(function (q) { var s = T.sect(q[0])[0]; acc[s] = (acc[s] || 0) + q[1]; });
        gx[yy] = acc;
      });
      var last = gx[y] || {}, order = T.SECT.filter(function (s) { return years.some(function (yy) { return gx[yy][s[0]] > 0; }); })
        .sort(function (a, b) { return (last[b[0]] || 0) - (last[a[0]] || 0); });
      var pa = panel("ta-wide", T.t(tk("u_area"), { c: cn, y0: years[0], y1: years[years.length - 1] }), T.t(tk("u_area_s")));
      if (years.length < 2 || !order.length) none(pa);
      else {
        var W = Math.max(280, pa.clientWidth || grid.clientWidth || 640), H = T.narrow(W) ? 220 : 280, m = { l: 64, r: 14, t: 8, b: 24 };
        var data = years.map(function (yy) { var o = { y: yy }; order.forEach(function (s) { o[s[0]] = gx[yy][s[0]] || 0; }); return o; });
        var st = d3.stack().keys(order.map(function (s) { return s[0]; }))(data);
        var xs = d3.scaleLinear().domain(d3.extent(years)).range([m.l, W - m.r]), ys = d3.scaleLinear().domain([0, d3.max(st[st.length - 1], function (d) { return d[1]; })]).nice().range([H - m.b, m.t]);
        var sv = T.svg(pa, W, H, pa.querySelector("h3").textContent);
        sv.append("g").attr("transform", "translate(0," + (H - m.b) + ")").call(d3.axisBottom(xs).ticks(Math.min(years.length, T.narrow(W) ? 5 : 8)).tickFormat(d3.format("d")).tickSizeOuter(0)).call(axisStyle);
        sv.append("g").attr("transform", "translate(" + m.l + ",0)").call(d3.axisLeft(ys).ticks(4).tickFormat(function (v) { return v ? bn(v).replace("US$ ", "") : "0"; }).tickSizeOuter(0)).call(axisStyle).call(function (g) { g.select(".domain").remove(); });
        var colOf = {}; order.forEach(function (s) { colOf[s[0]] = s[3]; });
        sv.append("g").selectAll("path").data(st).join("path").attr("fill", function (d) { return colOf[d.key]; }).attr("stroke", T.PAPER).attr("stroke-width", 0.5)
          .attr("d", d3.area().x(function (d) { return xs(d.data.y); }).y0(function (d) { return ys(d[0]); }).y1(function (d) { return ys(d[1]); }).curve(d3.curveMonotoneX));
        if (years.indexOf(y) >= 0) {
          sv.append("line").attr("x1", xs(y)).attr("x2", xs(y)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("stroke-width", 1.5).attr("stroke-dasharray", "4 3");
          sv.append("text").attr("x", xs(y) - 4).attr("y", m.t + 10).attr("text-anchor", "end").attr("font-size", 11).attr("font-weight", 500).attr("fill", T.INK).text(y);
        }
        var vl = sv.append("line").attr("y1", m.t).attr("y2", H - m.b).attr("stroke", T.INK).attr("stroke-width", 1).attr("opacity", 0);
        var hit = sv.append("rect").attr("x", m.l).attr("y", m.t).attr("width", W - m.l - m.r).attr("height", H - m.t - m.b).attr("fill", "transparent");
        hit.on("pointermove", function (ev) {
          var px = d3.pointer(ev)[0], yy = Math.round(xs.invert(px)); if (years.indexOf(yy) < 0) return;
          vl.attr("x1", xs(yy)).attr("x2", xs(yy)).attr("opacity", 0.6);
          var tot = d3.sum(order, function (s) { return gx[yy][s[0]] || 0; });
          T.tip.show(ev, T.card({ h: cn + " · " + yy, rows: [[T.t("u_tot"), bn(tot)]].concat(order.slice(0, 8).map(function (s) {
            return [T.sname(s), bn(gx[yy][s[0]] || 0) + " (" + T.pct((gx[yy][s[0]] || 0) / tot, 0) + ")"]; })) }));
        }).on("pointerleave", function () { vl.attr("opacity", 0); T.tip.hide(); });
        T.key(pa, order.map(function (s) { return { k: "box", c: s[3], t: T.sname(s), tone: 1 }; }));
      }

      // ---- export mix (donut) and the ten largest exports (bars)
      var rows = (cf.y[String(y)] || []).map(im ? T.icrow : T.crow), tot = X[j];
      var pm = panel("", T.t(tk("u_mix"), { c: cn, y: y }));
      if (!tot || !order.length) none(pm);
      else {
        var Wd = Math.min(300, Math.max(220, pm.clientWidth || 260)), R = Wd / 2 - 6, dsv = T.svg(pm, Wd, Wd, pm.querySelector("h3").textContent);
        var arcs = d3.pie().sort(null).value(function (s) { return last[s[0]] || 0; })(order.filter(function (s) { return last[s[0]] > 0; }));
        var arc = d3.arc().innerRadius(R * 0.58).outerRadius(R).padAngle(0.006);
        var gd = dsv.append("g").attr("transform", "translate(" + Wd / 2 + "," + Wd / 2 + ")");
        var sl = gd.selectAll("path").data(arcs).join("path").attr("d", arc).attr("fill", function (d) { return d.data[3]; }).attr("stroke", T.PAPER).attr("stroke-width", 1);
        T.hover(sl, function (d) { return T.card({ h: T.sname(d.data), sw: d.data[3], rows: [[T.t(im ? "ivalue" : "value"), bn(d.value)], [T.t(tk("u_sh_c")), T.pct(d.value / tot, 1)]] }); });
        gd.selectAll("text.ta-dl").data(arcs.filter(function (d) { return d.endAngle - d.startAngle > 0.35; })).join("text").attr("class", "ta-dl")
          .attr("transform", function (d) { return "translate(" + arc.centroid(d) + ")"; }).attr("text-anchor", "middle").attr("dy", "0.35em").attr("font-size", 11)
          .attr("font-weight", 500).attr("fill", function (d) { return T.onDark(d.data[3]) ? T.PAPER : T.INK; }).text(function (d) { return T.pct(d.value / tot, 0); });
        gd.append("text").attr("text-anchor", "middle").attr("dy", "-0.1em").attr("font-size", 18).attr("font-weight", 500).attr("fill", T.INK).text(bn(tot));
        gd.append("text").attr("text-anchor", "middle").attr("dy", "1.3em").attr("font-size", 11).attr("fill", T.MUTED).text(T.t(tk("u_mix_c")) + " " + y);
      }
      if (im) { T.toolImp.rest({ panel: panel, none: none, hbars: hbars, rows: rows, iso: iso, y: y, j: j, cn: cn, cf: cf, tot: tot }); T.toolImp.bal(panel, iso, cn, y); return; }
      var pt = panel("", T.t("u_top", { c: cn, y: y }), T.t("u_top_s"));
      hbars(pt, rows.slice(0, 10), function (r) { return r.x; }, function (r) { return bn(r.x); }, function (r) { return T.pct(r.s, 1) + " " + T.t("u_in"); }, null);

      // ---- strongest positions (dot plot) and chokepoint products (bars)
      var best = rows.filter(function (r) { return r.pct != null; }).sort(function (a, b) { return b.pct - a.pct || b.s - a.s; }).slice(0, 10);
      var pp = panel("", T.t("u_pos", { c: cn, y: y }), T.t("u_pos_s"));
      best = best.filter(function (r) { return r.spp != null; }).sort(function (a, b) { return b.spp - a.spp; });
      if (!best.length) none(pp);
      else hbars(pp, best.filter(function (r) { return r.spp > 0; }), function (r) { return r.spp; }, function (r) { return "SPP " + T.nf(r.spp, 2); },
        function (r) { return T.t("u_pct", { p: T.nf(r.pct, 1) }) + " · " + T.pct(r.s, 1) + (T.narrow(pp.clientWidth || 999) ? "" : " " + T.t("u_in")); }, null, function (r) { return T.posCard(iso, r.k, y, r); }, 190);
      var ch = (CH.y[String(y)] || []).filter(function (r) { return r[1] === iso; }).sort(function (a, b) { return b[4] - a[4]; });
      var pc = panel("", T.t("u_ch", { c: cn, y: y, n: ch.length }), ch.length ? T.t("u_ch_s") : null);
      if (!ch.length) none(pc, T.t("u_ch0", { c: cn, y: y }));
      else hbars(pc, ch.slice(0, 10).map(function (r) { return { k: r[0], s: r[2], wx: r[4] }; }), function (r) { return r.s; }, function (r) { return T.pct(r.s, 0); },
        function (r) { return bn(r.wx); }, [0, 1]);

      // ---- share of US imports (slope chart)
      var us = SH.share_change.rows.filter(function (r) { return r[0] === iso; })[0];
      var pu = panel("ta-wide", T.t("u_us", { c: cn, y: yl }), T.t("u_us_s"));
      if (!us) none(pu);
      else {
        var Wu = Math.min(520, Math.max(280, pu.clientWidth || 420)), Hu = 200, mu = { l: 90, r: 90, t: 16, b: 24 };
        var ln = [{ k: "d_tr", a: us[1], b: us[2], c: T.TREAT }, { k: "d_un", a: us[3], b: us[4], c: T.UNTREAT }];
        var vals = []; ln.forEach(function (d) { if (d.a != null) vals.push(d.a); if (d.b != null) vals.push(d.b); });
        var lo = d3.min(vals), hi = d3.max(vals), pad = Math.max((hi - lo) * 0.15, hi * 0.05, 0.0005);
        var yu = d3.scaleLinear().domain([Math.max(0, lo - pad), hi + pad]).range([Hu - mu.b, mu.t]);
        // label positions pushed apart by at least 15 px at each end
        function apart(ka) { var ys0 = ln.map(function (d) { return d[ka] == null ? null : yu(d[ka]); }); if (ys0[0] != null && ys0[1] != null && Math.abs(ys0[0] - ys0[1]) < 15) { var mid = (ys0[0] + ys0[1]) / 2, s = ys0[0] <= ys0[1] ? -1 : 1; ys0[0] = mid + s * 7.5; ys0[1] = mid - s * 7.5; } return ys0; }
        var la = apart("a"), lb = apart("b"); ln.forEach(function (d, i) { d.la = la[i]; d.lb = lb[i]; });
        var su = T.svg(pu, Wu, Hu, pu.querySelector("h3").textContent), x0 = mu.l, x1 = Wu - mu.r;
        [[x0, "2017"], [x1, String(yl)]].forEach(function (q) {
          su.append("line").attr("x1", q[0]).attr("x2", q[0]).attr("y1", mu.t - 6).attr("y2", Hu - mu.b).attr("stroke", T.RULE);
          su.append("text").attr("x", q[0]).attr("y", Hu - 6).attr("text-anchor", "middle").attr("font-size", 11).attr("fill", T.MUTED).text(q[1]);
        });
        var g = su.append("g").selectAll("g").data(ln.filter(function (d) { return d.a != null && d.b != null; })).join("g");
        g.append("line").attr("x1", x0).attr("x2", x1).attr("y1", function (d) { return yu(d.a); }).attr("y2", function (d) { return yu(d.b); }).attr("stroke", function (d) { return d.c; }).attr("stroke-width", 2.5);
        g.append("circle").attr("cx", x0).attr("cy", function (d) { return yu(d.a); }).attr("r", 4).attr("fill", function (d) { return d.c; });
        g.append("circle").attr("cx", x1).attr("cy", function (d) { return yu(d.b); }).attr("r", 4).attr("fill", function (d) { return d.c; });
        g.append("text").attr("x", x0 - 8).attr("y", function (d) { return d.la; }).attr("dy", "0.35em").attr("text-anchor", "end").attr("font-size", 11.5).attr("fill", function (d) { return d.c; }).text(function (d) { return T.pct(d.a, 2); });
        g.append("text").attr("x", x1 + 8).attr("y", function (d) { return d.lb; }).attr("dy", "0.35em").attr("font-size", 11.5).attr("fill", function (d) { return d.c; }).attr("font-weight", 500)
          .text(function (d) { return T.pct(d.b, 2) + " (" + T.pp(d.b - d.a, 2) + ")"; });
        T.key(pu, ln.map(function (d) { return { k: "line", c: d.c, t: T.t(d.k) }; }));
      }

      if (T.toolImp) T.toolImp.bal(panel, iso, cn, y);   // exports and imports over the years, both modes

      // horizontal bars: rows have k; val(r) for length, a(r) label at the bar end, b(r) muted label after it
      function hbars(p, rs, val, a, b, dom, card, rm) {
        if (!rs.length) return none(p);
        var Wb = Math.max(280, p.clientWidth || 320), lw = Math.min(190, Wb * 0.42), rh = 26, Hb = rs.length * rh + 4; rm = Math.min(rm || 118, Wb * 0.34);
        var xb = d3.scaleLinear().domain(dom || [0, d3.max(rs, val)]).range([lw + 8, Wb - rm]);
        var sb = T.svg(p, Wb, Hb, p.querySelector("h3").textContent);
        if (dom) sb.append("line").attr("x1", xb(0.5)).attr("x2", xb(0.5)).attr("y1", 0).attr("y2", Hb).attr("stroke", T.MUTED).attr("stroke-dasharray", "3 3");
        var r = sb.append("g").selectAll("g").data(rs).join("g").attr("transform", function (d, i) { return "translate(0," + (i * rh + 4) + ")"; }).style("cursor", "pointer")
          .on("click", function (ev, d) { go(d.k); });
        r.append("text").attr("x", 0).attr("y", 9).attr("dy", "0.35em").attr("font-size", 11.5).attr("fill", function (d) { return T.ink(T.CH(d.k)); }).text(function (d) { return trunc(T.pshort(d.k, 60), lw); });
        r.append("rect").attr("x", xb.range()[0]).attr("y", 2).attr("height", 15).attr("rx", 2).attr("width", function (d) { return Math.max(2, xb(val(d)) - xb.range()[0]); })
          .attr("fill", function (d) { return T.CH(d.k); }).attr("tabindex", 0);
        r.append("text").attr("x", function (d) { return xb(val(d)) + 5; }).attr("y", 9).attr("dy", "0.35em").attr("font-size", 11).attr("font-weight", 500).attr("fill", T.INK).text(a);
        r.append("text").attr("x", function (d) { return xb(val(d)) + 5; }).attr("y", 9).attr("dy", "1.55em").attr("font-size", 9.5).attr("fill", T.MUTED).text(b);
        T.hover(r, card || function (d) {
          var s = T.sect(d.k);
          return T.card({ h: T.pshort(d.k, 60) + " (HS " + d.k + ")", sw: T.CH(d.k), rows: [[a(d), b(d)]], m: [T.sname(s) + " · " + T.t("u_go")] });
        });
      }
      function trunc(t, px) { var n = Math.floor(px / 6.1); return t.length > n ? t.slice(0, n - 1) + "…" : t; }
    }).catch(function (e) { T.fail(fig, e); });
    }
  });
})();
