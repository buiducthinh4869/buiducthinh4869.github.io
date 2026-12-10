/* Trade atlas, section 3: where each chosen country is strong, year by year (Thinh, 2026-12-10). One panel per chosen
   country (the bar at the top): its ten largest exports of the page year as horizontal bars, length = export value,
   colour = the product's chapter (TA.CH), full for RCA of 1 or more and light below (as the treemap of section 1), the
   RCA written at the end of the bar. On a year change (Play included) the bars glide to their new length and rank,
   keyed by product; a product that enters or leaves fades. Scale: each country's own (default) or one for all.
   Data: c/<iso3>.json (rows sorted by value). Text in TA.add (EN, VI); tooltips with textContent. */
(function () {
  "use strict";
  var T = window.TA;
  if (!T || !window.d3) return;
  T.add({
    ra_title: "The ten largest exports of each chosen country, {y}", ra_own: "Each country's own scale", ra_same: "One scale for all",
    ra_take: "{c}: {n} of 10 with RCA of 1 or more; the largest makes up {p} of its exports.",
    ra_tot: "Exports {y}: {v}", ra_none: "No data for {y}.", ra_sh: "Share of the country's exports:", ra_add: "Add countries in the bar at the top to set them side by side."
  }, {
    ra_title: "Mười mặt hàng xuất khẩu lớn nhất của mỗi nước được chọn, năm {y}", ra_own: "Thang riêng từng nước", ra_same: "Một thang chung",
    ra_take: "{c}: {n} trên 10 mặt hàng có RCA từ 1 trở lên; mặt hàng lớn nhất chiếm {p} xuất khẩu.",
    ra_tot: "Xuất khẩu năm {y}: {v}", ra_none: "Không có dữ liệu năm {y}.", ra_sh: "Tỷ trọng trong xuất khẩu của nước:", ra_add: "Thêm nước ở thanh trên cùng để đặt cạnh nhau."
  });
  var RH = 31, TOP = 4;
  function yi(y) { return T.Y.indexOf(+y); }

  T.mount("race", [], function (fig) {
    var st = fig._race = fig._race || { same: false };
    var sc = fig.querySelector(".ta-race-sc");
    function seg() { T.seg(sc, [["own", T.t("ra_own")], ["same", T.t("ra_same")]], st.same ? "same" : "own", function (m) { st.same = m === "same"; update("scale"); }); }
    seg();
    var tb = T.timebar(fig, { id: "race", min: T.Y[0], max: T.YL, onChange: function (s, why) { update(why); } });
    var cs = T.st.cs.slice(), tag = cs.join();
    Promise.all(cs.map(T.loadC)).then(function (files) {
      if (tag !== T.st.cs.join()) return;
      var plot = T.plot(fig), grid = T.el("div", "ta-race-grid"); plot.appendChild(grid);
      if (cs.length === 1) grid.classList.add("ta-race-one");
      st.P = cs.map(function (iso, i) {
        var box = T.el("div", "ta-race-p"), h = T.el("div", "ta-race-h"), col = T.ccol(iso);
        h.style.borderLeftColor = col;
        var nm = T.el("span", "ta-race-n", T.cname(iso)); nm.style.color = T.ink(col); h.appendChild(nm);
        var tot = T.el("span", "ta-race-t"); h.appendChild(tot);
        box.appendChild(h); grid.appendChild(box);
        var W = Math.max(240, box.clientWidth || 300), H = TOP + RH * 10;
        var svg = T.svg(box, W, H, T.cname(iso));
        return { iso: iso, f: files[i], box: box, tot: tot, svg: svg, g: svg.append("g"), W: W };
      });
      if (cs.length === 1) plot.appendChild(T.el("p", "cp-note", T.t("ra_add")));
      update("init");
    }).catch(function (e) { T.fail(fig, e); });

    function update(why) {
      if (!st.P) return;
      var y = tb.st.y, j = yi(y);
      T.title(fig, T.t("ra_title", { y: y }));
      var data = st.P.map(function (P) { return (P.f.y[String(y)] || []).slice(0, 10).map(T.crow); });
      var gmax = d3.max(data, function (d) { return d3.max(d, function (r) { return r.x; }); }) || 1;
      var takes = [];
      var dur = T.dur(why === "play" ? Math.min(1200, ((T.gtb && T.gtb.step) || 700) * 0.8) : why === "init" ? 0 : 500);
      st.P.forEach(function (P, pi) {
        var rows = data[pi], X = (T.C.X[P.iso] || [])[j];
        P.tot.textContent = X == null ? "" : T.t("ra_tot", { y: y, v: T.usd(X) });
        var mx = st.same ? gmax : (d3.max(rows, function (r) { return r.x; }) || 1);
        var x = d3.scaleLinear().domain([0, mx]).range([0, P.W - 44]);
        if (rows.length) takes.push(T.t("ra_take", { c: T.cname(P.iso), n: rows.filter(function (r) { return r.rca >= 1; }).length, y: y, k: T.pshort(rows[0].k, 40), p: X ? T.pct(rows[0].x / X, 0) : "–" }));
        var tr = d3.transition().duration(dur).ease(d3.easeCubicInOut);
        var sel = P.g.selectAll("g.ta-race-r").data(rows, function (r) { return r.k; });
        var en = sel.enter().append("g").attr("class", "ta-race-r").attr("opacity", 0).attr("transform", function (r, i) { return "translate(0," + (TOP + (i + 0.6) * RH) + ")"; });
        en.append("text").attr("class", "ta-race-l").attr("x", 0).attr("y", 10).attr("font-size", 11);
        en.append("rect").attr("class", "ta-race-b").attr("x", 0).attr("y", 15).attr("height", 10).attr("rx", 1.5).attr("width", 0);
        en.append("text").attr("class", "ta-race-v").attr("y", 24).attr("font-size", 10.5).attr("font-weight", 500);
        en.append("rect").attr("class", "ta-race-hit").attr("x", 0).attr("y", 0).attr("width", P.W).attr("height", RH).attr("fill", "transparent");
        sel.exit().transition(tr).attr("opacity", 0).remove();
        var all = en.merge(sel);
        all.transition(tr).attr("opacity", 1).attr("transform", function (r, i) { return "translate(0," + (TOP + i * RH) + ")"; });
        // name and HS code (two products can share a short name, as integrated circuits do)
        all.select(".ta-race-l").attr("fill", function (r) { return T.ink(T.CH(r.k)); }).each(function (r) {
          var n = Math.floor((P.W - 8) / 6.1) - 9, t = T.pshort(r.k, n), el = d3.select(this);
          el.text(null); el.append("tspan").text(t.length > n ? t.slice(0, n - 1) + "…" : t);
          el.append("tspan").attr("fill", T.MUTED).text("  " + r.k);
        });
        all.select(".ta-race-b").attr("fill", function (r) { return r.rca >= 1 ? T.CH(r.k) : T.light(T.CH(r.k), 0.62); })
          .transition(tr).attr("width", function (r) { return Math.max(1, x(r.x)); });
        all.select(".ta-race-v").attr("fill", T.INK).text(function (r) { return T.rca(r.rca); })
          .transition(tr).attr("x", function (r) { return Math.max(1, x(r.x)) + 5; });
        T.hover(all.select(".ta-race-hit"), function (r) {
          return T.card({ h: T.cname(P.iso) + " · " + y, sw: T.CH(r.k), rows: [["", T.pshort(r.k, 60) + " (HS " + r.k + ")"], [T.t("value"), T.usd(r.x)], [T.t("ra_sh"), X ? T.pct(r.x / X, 1) : "–"], [T.t("share"), T.pct(r.s, 1)], [T.t("rca"), T.rca(r.rca)]] });
        });
        P.box.classList.toggle("ta-race-empty", !rows.length);
        P.svg.attr("aria-label", T.cname(P.iso) + " " + y);
        var no = P.box.querySelector(".cp-note"); if (no) no.remove();
        if (!rows.length) P.box.appendChild(T.el("p", "cp-note", T.t("ra_none", { y: y })));
      });
      T.take(fig, takes.join(" "));
    }
    if (!fig._rl) { fig._rl = 1; T.onLang(seg); }
  });
})();
