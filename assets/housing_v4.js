/* Housing atlas 4.0, sections 7 and 8 (figures data-hs="hedonic", "tool4", "acc4").
   Section 7: linear hedonic regressions (hedonic.json, code/v4/p1_hedonic.py). Section 8: valuation model v4 (model_v4.json,
   evaluated by housing_gbm.js), tool_v4.json and accuracy_v4.json (code/v4/p1_model.py, p1_export.py).
   Uses the Housing core API only; all DOM text is set with textContent; texts in TX (en, vi), re-rendered on langchange. */
(function () {
  "use strict";
  var H = window.Housing;
  if (!H) return;
  var INK = "#23272b", MUTED = "#6b6f72", RULE = "#e4e1d8", ACC = "#1f5f7a", NEG = "#b4452c";
  var TX = {
    en: {
      city: "City", attr: "Feature", fail: "The data for this figure could not be loaded.", nums: "Numbers behind the chart",
      a_floors: "Floors", a_frontage: "Frontage", a_road_width: "Road in front", a_legal: "Legal papers", a_area: "Plot or floor area", a_amenity: "Nearby places",
      l_book: "Red or pink book", l_other: "Other papers", base: "comparison level", m: " m", m2: " m²", fl: " floors",
      am_metro: "Metro station", am_school: "School", am_hospital: "Hospital", am_shop: "Shopping", am_water: "Water body (centre point)", am_cbd: "City centre",
      amx: "Twice as far from: ", xlab: "Difference in asking price per m² (%)", xlabA: "Change for twice the distance (%)",
      diff: "Difference", ci: "95% interval", nl: "Listings at this level", n: "Listings in the regression", cov: "Share of listings with this feature",
      nw: "Wards", takeH: "In {c}, {lev} ask about {p} {dir} per m² than {base} in the same ward and year, with the other recorded features, area class and distances held fixed (95% interval {lo} to {hi}).",
      takeA: "In {c}, listings twice as far from {am} ask about {p} {dir} per m² in the same ward and year (95% interval {lo} to {hi}).",
      more: "more", less: "less",
      srcH: "Source: listings on batdongsan.com.vn, mogi.vn and alonhadat.com.vn, 2019 to 2026; OpenStreetMap; author's calculations.",
      noteH: "Linear regression of the log asking price per m² with fixed effects for new ward × year, source × year and type; area class, distances to places and the other recorded features (with an unknown level where a listing does not record them) held fixed; standard errors clustered by ward. Each feature uses only the listings that record it ({n} of {s}, {cov}). The figures are conditional differences between listings, consistent with what buyers pay for, but not the value of the feature itself.",
      noteAm: "Distances to places differ within a ward only between listings placed on a street, so this panel uses those {n} listings; each figure compares listings twice as far from the place.",
      // tool
      ward: "Ward or commune (new)", street: "Street (optional)", anyStreet: "Not sure: use the ward centre", type: "Type of home",
      area: "Area (m²)", beds: "Bedrooms", baths: "Bathrooms", floors: "Floors", front: "Frontage (m)", road: "Road in front (m)", legal: "Legal papers",
      legalNa: "Not stated", ask: "Asking price (billion VND, optional)", opt: "Optional details", go: "Value this home",
      t_chung_cu: "Apartment", t_nha_rieng: "House in an alley", t_nha_mat_pho: "Street-front house", t_biet_thu: "Villa or terraced house", t_dat_nen: "Land",
      lg_so_do: "Red book", lg_so_hong: "Pink book", lg_hdmb: "Sale contract", lg_dang_cho_so: "Book pending", lg_khac: "Other",
      fv: "Fair value, early 2026", per: "per m²", rng: "90% range", pos: "Your asking price is above {p} of similar listings, each compared with its own model value.",
      posLow: "Your asking price is below most similar listings, each compared with its own model value ({p} sit lower).",
      noAsk: "Enter an asking price to see where it sits among similar listings.",
      bad: "For this type, enter an area between {a} and {b} m² (the range of the listings the model learned from).", loading: "Loading the model…",
      lgFv: "Fair value", lgAsk: "Asking price", lgRng: "90% range",
      srcT: "Source: valuation model 4.0 (gradient boosting on 2019–2026 listings); author's calculations.",
      noteT: "The model reads type, area, the features you give, the ward and former district, the street if known, distances to places, the source and the quarter; it values the home as of early 2026. The range is calibrated by city and type on 2025–26 listings the model had not seen: in those tests it holds the asking price of nine in ten listings. With a model trained only on earlier years (the third tab of the table below), the share falls to about three in four, so the range is a guide, not a guarantee. Earlier versions also showed the risk of sitting unsold; that measure does not fit this model and will return when repeated scans give time-on-market data.",
      // accuracy
      sch: "Test", s_cluster: "Unseen listings", s_ward: "Unseen wards", s_time: "Later years (2025–26)",
      acT: "Accuracy on listings the model had not seen", acType: "Type", acN: "Listings", acMd: "Median error", acCov: "In 90% range", all: "All types",
      srcA: "Source: as above.", noteA: "Unseen listings: five folds; repeated listings, including reposts with the same ward, type, area and price per m², kept in one fold. Unseen wards: five folds by ward. Later years: trained on 2019–2024, tested on 2025–26. Median error: median absolute difference between the model value and the asking price, in % of the asking price. In 90% range: share of test listings whose asking price falls in the range (target 90%)."
    },
    vi: {
      city: "Thành phố", attr: "Đặc điểm", fail: "Không tải được dữ liệu cho hình này.", nums: "Số liệu của biểu đồ",
      a_floors: "Số tầng", a_frontage: "Mặt tiền", a_road_width: "Đường trước nhà", a_legal: "Giấy tờ pháp lý", a_area: "Diện tích", a_amenity: "Tiện ích gần nhà",
      l_book: "Sổ đỏ hoặc sổ hồng", l_other: "Giấy tờ khác", base: "mức so sánh", m: " m", m2: " m²", fl: " tầng",
      am_metro: "Ga metro", am_school: "Trường học", am_hospital: "Bệnh viện", am_shop: "Mua sắm", am_water: "Mặt nước (điểm tâm)", am_cbd: "Trung tâm thành phố",
      amx: "Xa gấp đôi: ", xlab: "Chênh lệch giá rao mỗi m² (%)", xlabA: "Thay đổi khi xa gấp đôi (%)",
      diff: "Chênh lệch", ci: "Khoảng 95%", nl: "Số tin ở mức này", n: "Số tin trong hồi quy", cov: "Tỷ lệ tin có đặc điểm này",
      nw: "Số phường", takeH: "Ở {c}, tin {lev} rao giá mỗi m² {dir} khoảng {p} so với tin {base} cùng phường, cùng năm, khi giữ cố định các đặc điểm khác có ghi, nhóm diện tích và khoảng cách (khoảng 95%: {lo} đến {hi}).",
      takeA: "Ở {c}, tin xa {am} gấp đôi rao giá mỗi m² {dir} khoảng {p}, so trong cùng phường và cùng năm (khoảng 95%: {lo} đến {hi}).",
      more: "cao hơn", less: "thấp hơn",
      srcH: "Nguồn: tin rao trên batdongsan.com.vn, mogi.vn và alonhadat.com.vn, 2019 đến 2026; OpenStreetMap; tác giả tính toán.",
      noteH: "Hồi quy tuyến tính log giá rao mỗi m² với hiệu ứng cố định phường mới × năm, nguồn × năm và loại nhà; giữ cố định nhóm diện tích, khoảng cách tới các tiện ích và các đặc điểm khác có ghi (thêm mức không rõ khi tin không ghi); sai số chuẩn gộp theo phường. Mỗi đặc điểm chỉ dùng các tin có ghi đặc điểm đó ({n} trên {s}, {cov}). Đây là chênh lệch có điều kiện giữa các tin, phù hợp với việc người mua trả tiền cho đặc điểm đó, nhưng không phải giá trị của chính đặc điểm.",
      noteAm: "Trong một phường, khoảng cách tới tiện ích chỉ khác nhau giữa các tin gắn với một con đường, nên ô này dùng {n} tin đó; mỗi con số so sánh các tin xa tiện ích gấp đôi.",
      ward: "Phường, xã (mới)", street: "Đường (không bắt buộc)", anyStreet: "Không rõ: dùng tâm phường", type: "Loại nhà",
      area: "Diện tích (m²)", beds: "Phòng ngủ", baths: "Phòng tắm", floors: "Số tầng", front: "Mặt tiền (m)", road: "Đường trước nhà (m)", legal: "Giấy tờ",
      legalNa: "Không ghi", ask: "Giá rao (tỷ đồng, không bắt buộc)", opt: "Thông tin thêm", go: "Định giá",
      t_chung_cu: "Căn hộ chung cư", t_nha_rieng: "Nhà trong ngõ, hẻm", t_nha_mat_pho: "Nhà mặt phố", t_biet_thu: "Biệt thự, liền kề", t_dat_nen: "Đất",
      lg_so_do: "Sổ đỏ", lg_so_hong: "Sổ hồng", lg_hdmb: "Hợp đồng mua bán", lg_dang_cho_so: "Đang chờ sổ", lg_khac: "Khác",
      fv: "Giá trị hợp lý, đầu năm 2026", per: "mỗi m²", rng: "Khoảng 90%", pos: "Giá rao của bạn cao hơn {p} số tin tương tự, mỗi tin so với giá trị mô hình của chính nó.",
      posLow: "Giá rao của bạn thấp hơn phần lớn tin tương tự, mỗi tin so với giá trị mô hình của chính nó ({p} số tin thấp hơn).",
      noAsk: "Nhập giá rao để xem giá đó nằm ở đâu so với các tin tương tự.",
      bad: "Với loại nhà này, nhập diện tích từ {a} đến {b} m² (khoảng của các tin mô hình đã học).", loading: "Đang tải mô hình…",
      lgFv: "Giá trị hợp lý", lgAsk: "Giá rao", lgRng: "Khoảng 90%",
      srcT: "Nguồn: mô hình định giá 4.0 (gradient boosting trên tin rao 2019–2026); tác giả tính toán.",
      noteT: "Mô hình dùng loại nhà, diện tích, các đặc điểm bạn nhập, phường và quận cũ, con đường nếu biết, khoảng cách tới các tiện ích, nguồn tin và quý; giá trị tính cho đầu năm 2026. Khoảng giá được hiệu chỉnh theo thành phố và loại nhà trên các tin 2025–26 mà mô hình chưa thấy: trong các phép thử đó, khoảng chứa giá rao của chín trên mười tin. Với mô hình chỉ huấn luyện trên các năm trước (thẻ thứ ba của bảng dưới), tỷ lệ này giảm còn khoảng ba trên bốn, nên khoảng giá chỉ để tham khảo, không phải bảo đảm. Các phiên bản trước có thêm nguy cơ nằm lâu không bán; thước đo đó không hợp với mô hình này và sẽ quay lại khi các lần quét lặp lại cho dữ liệu thời gian treo tin.",
      sch: "Kiểm tra", s_cluster: "Tin chưa thấy", s_ward: "Phường chưa thấy", s_time: "Các năm sau (2025–26)",
      acT: "Độ chính xác trên các tin mô hình chưa thấy", acType: "Loại", acN: "Số tin", acMd: "Sai số trung vị", acCov: "Nằm trong khoảng 90%", all: "Mọi loại",
      srcA: "Nguồn: như trên.", noteA: "Tin chưa thấy: năm phần; các tin lặp lại, kể cả tin đăng lại cùng phường, loại nhà, diện tích và giá mỗi m², nằm trong cùng một phần. Phường chưa thấy: năm phần theo phường. Các năm sau: huấn luyện trên 2019–2024, kiểm tra trên 2025–26. Sai số trung vị: trung vị chênh lệch tuyệt đối giữa giá trị mô hình và giá rao, tính theo % giá rao. Nằm trong khoảng 90%: tỷ lệ tin kiểm tra có giá rao nằm trong khoảng (mục tiêu 90%)."
    }
  };
  function tx(k) { return TX[H.lang()][k] != null ? TX[H.lang()][k] : k; }
  function fill(s, o) { return s.replace(/\{(\w+)\}/g, function (m, k) { return o[k] != null ? o[k] : ""; }); }
  function pct(x, d) { return (x > 0 ? "+" : x < 0 ? "−" : "") + H.nf(Math.abs(x) * 100, d == null ? 0 : d) + "%"; }
  function upct(x) { return H.nf(Math.abs(x) * 100, 0) + "%"; }
  function pills(g, vals, cur, lab, fn) {
    g.textContent = ""; g.setAttribute("role", "group");
    vals.forEach(function (v) {
      var b = H.el("button", "hs-btn", lab(v)); b.type = "button"; b.setAttribute("aria-pressed", String(v === cur));
      b.addEventListener("click", function () { fn(v); }); g.appendChild(b);
    });
  }
  function caption(fig, src, note) {
    var cap = fig.querySelector("figcaption") || fig.appendChild(H.el("figcaption"));
    [["hs-src", src], ["hs-note", note], ["hs-fail", tx("fail")]].forEach(function (a) {
      var p = cap.querySelector("." + a[0]); if (!p) { p = H.el("p", a[0]); cap.appendChild(p); }
      p.textContent = a[1];
    });
  }
  function take(fig, s) { var sec = fig.closest(".at-sec"), p = sec && sec.querySelector(".hs-take"); if (p) p.textContent = s || ""; }
  function svgEl(plot, w, h) {
    plot.textContent = "";
    return d3.select(plot).append("svg").attr("width", w).attr("height", h).attr("viewBox", "0 0 " + w + " " + h)
      .attr("font-family", '"Be Vietnam Pro", system-ui, sans-serif').attr("font-size", w < 600 ? 11 : 12);
  }
  function numsBox(plot) {
    var nums = H.el("details", "hs-nums"), sum = H.el("summary"), tbl = H.el("table", "hs-ntab");
    nums.appendChild(sum); nums.appendChild(tbl); plot.parentNode.insertBefore(nums, plot.nextSibling);
    return { sum: sum, tbl: tbl };
  }
  function row(tbl, cells, th) { var tr = tbl.appendChild(H.el("tr")); cells.forEach(function (t) { tr.appendChild(H.el(th ? "th" : "td", null, t)); }); return tr; }
  H.v4 = { fill: fill, pct: pct, pills: pills, caption: caption, take: take, svgEl: svgEl, numsBox: numsBox, row: row, C: { INK: INK, MUTED: MUTED, RULE: RULE, ACC: ACC, NEG: NEG } };

  // ------------------------------------------------------------------ section 7: hedonic differences
  var ATTRS = ["floors", "frontage", "road_width", "legal", "area", "amenity"];
  function levLab(a, l) {
    if (a === "legal") return tx("l_" + l);
    if (a === "amenity") return tx("am_" + l);
    if (a === "floors") return l.replace("-", "–") + tx("fl");
    if (a === "area") return l.replace("-", "–") + tx("m2");
    return l.replace("-", "–") + tx("m");
  }
  function hedonicFig(fig, D) {
    var bar = H.el("div", "hs-bar"), gC = H.el("div", "se-seg"), gA = H.el("div", "se-seg");
    bar.appendChild(gC); bar.appendChild(gA);
    var plot = fig.querySelector(".hs-plot"); fig.insertBefore(bar, plot);
    var nb = numsBox(plot), st = { c: H.st && H.st.c === "hcm" ? "hcm" : "hn", a: "floors" }, hit = null, w = 0;
    function render() {
      pills(gC, ["hn", "hcm"], st.c, H.city, function (v) { st.c = v; render(); });
      pills(gA, ATTRS, st.a, function (a) { return tx("a_" + a); }, function (v) { st.a = v; render(); });
      gC.setAttribute("aria-label", tx("city")); gA.setAttribute("aria-label", tx("attr"));
      var rows = D.rows.filter(function (r) { return r.c === st.c && r.a === st.a; });
      if (!rows.length) return;
      var am = st.a === "amenity";
      w = plot.clientWidth || 600;
      var nar = w < 600, lw = nar ? 118 : 170, rh = nar ? 30 : 32, m = { l: lw, r: nar ? 16 : 30, t: 26, b: 34 }, h = m.t + m.b + rows.length * rh;
      var lo = d3.min(rows, function (r) { return r.lo; }), hi = d3.max(rows, function (r) { return r.hi; });
      var x = d3.scaleLinear().domain([Math.min(-0.05, lo), Math.max(0.05, hi)]).nice().range([m.l, w - m.r]);
      var svg = svgEl(plot, w, h);
      svg.append("g").selectAll("line").data(x.ticks(nar ? 4 : 6)).join("line").attr("x1", x).attr("x2", x).attr("y1", m.t).attr("y2", h - m.b).attr("stroke", RULE);
      svg.append("g").selectAll("text").data(x.ticks(nar ? 4 : 6)).join("text").attr("x", x).attr("y", h - m.b + 16).attr("text-anchor", "middle").attr("fill", MUTED).text(function (v) { return pct(v); });
      svg.append("text").attr("x", (m.l + w - m.r) / 2).attr("y", h - 4).attr("text-anchor", "middle").attr("fill", MUTED).text(am ? tx("xlabA") : tx("xlab"));
      svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t - 6).attr("y2", h - m.b).attr("stroke", INK).attr("stroke-width", 1);
      rows.forEach(function (r, i) {
        var y = m.t + i * rh + rh / 2, c = r.base ? MUTED : (r.p >= 0 ? ACC : NEG);
        svg.append("text").attr("x", m.l - 8).attr("y", y + 4).attr("text-anchor", "end").attr("fill", INK).text(levLab(st.a, r.l) + (r.base ? " *" : ""));
        if (!r.base) svg.append("line").attr("x1", x(r.lo)).attr("x2", x(r.hi)).attr("y1", y).attr("y2", y).attr("stroke", c).attr("stroke-width", 2).attr("opacity", 0.6);
        svg.append("circle").attr("cx", x(r.p)).attr("cy", y).attr("r", r.base ? 4 : 5).attr("fill", r.base ? "#fff" : c).attr("stroke", c).attr("stroke-width", 1.5);
        if (!r.base && !nar) svg.append("text").attr("x", x(r.hi) + 6).attr("y", y + 4).attr("fill", c).text(pct(r.p));
      });
      svg.append("text").attr("x", 0).attr("y", 12).attr("fill", MUTED).text(am ? tx("amx").replace(/: $/, "") : "* " + tx("base"));
      hit = function (px, py) {
        var i = Math.floor((py - m.t) / rh); if (i < 0 || i >= rows.length) return null;
        var r = rows[i], rs = r.base ? [[tx("nl"), H.nf(r.nl)]] : [[tx("diff"), pct(r.p, 1)], [tx("ci"), pct(r.lo, 1) + " … " + pct(r.hi, 1)], [tx("nl"), H.nf(r.nl)]];
        rs.push([tx("n"), H.nf(r.n)], [tx("cov"), H.pct(r.cov)], [tx("nw"), H.nf(r.nw)]);
        return { node: H.card({ h: H.city(st.c) + " · " + (am ? tx("amx") : "") + levLab(st.a, r.l) + (r.base ? " (" + tx("base") + ")" : ""), sw: H.CITYC[st.c], rows: rs }) };
      };
      var nb0 = rows.filter(function (r) { return !r.base; }), top = nb0.slice().sort(function (a, b) { return Math.abs(b.p) - Math.abs(a.p); })[0], base = rows.filter(function (r) { return r.base; })[0];
      if (top) take(fig, fill(tx(am ? "takeA" : "takeH"), { c: H.city(st.c), lev: levLab(st.a, top.l).toLowerCase(), base: base ? levLab(st.a, base.l).toLowerCase() : "", am: tx("am_" + top.l).toLowerCase(),
        p: upct(top.p), dir: top.p >= 0 ? tx("more") : tx("less"), lo: pct(top.lo), hi: pct(top.hi) }));
      var r0 = rows[0];
      caption(fig, tx("srcH"), fill(tx("noteH") + (am ? " " + tx("noteAm") : ""), { n: H.nf(r0.n), s: H.nf(r0.ns), cov: H.pct(r0.cov) }));
      nb.sum.textContent = tx("nums"); nb.tbl.textContent = "";
      row(nb.tbl, [tx("city"), tx("attr"), "", tx("diff"), tx("ci"), tx("nl"), tx("n")], true);
      D.rows.forEach(function (r) {
        row(nb.tbl, [H.city(r.c), tx("a_" + r.a), levLab(r.a, r.l), r.base ? "0" : pct(r.p, 1), r.base ? "–" : pct(r.lo, 1) + " … " + pct(r.hi, 1), H.nf(r.nl), H.nf(r.n)]);
      });
    }
    H.hover(plot, function (px, py) { return hit ? hit(px, py) : null; });
    H.onLang(render);
    window.addEventListener("resize", function () { if (plot.clientWidth !== w) render(); });
    return render;
  }

  // ------------------------------------------------------------------ section 8: valuation tool v4
  function toolFig(fig, M, T) {
    var plot = fig.querySelector(".hs-plot"), st = { c: H.st && H.st.c === "hcm" ? "hcm" : "hn" };
    plot.textContent = ""; plot.classList.add("hs-tool");
    var form = H.el("div", "ht-form"), out = H.el("div", "ht-out"), gC = H.el("div", "se-seg ht-wide");
    form.appendChild(gC); plot.appendChild(form); plot.appendChild(out);
    var F = {}, labels = {}, uid = 0;
    function field(key, el) {
      var box = H.el("div", "ht-f"), lab = H.el("label", null, ""); el.id = "ht4-" + key + "-" + (++uid); lab.htmlFor = el.id;
      labels[key] = lab; box.appendChild(lab); box.appendChild(el); F[key] = el; return box;
    }
    function sel(key) { var s = H.el("select"); return field(key, s); }
    function num(key, mn, mx, stp) { var i = H.el("input"); i.type = "number"; i.min = mn; i.max = mx; i.step = stp || "any"; i.inputMode = "decimal"; return field(key, i); }
    form.appendChild(sel("ward")); form.appendChild(sel("street")); form.appendChild(sel("type")); form.appendChild(num("area", 10, 10000));
    var det = H.el("details", "hs-opt ht-wide"), ds = H.el("summary"), dg = H.el("div", "ht-form"); det.appendChild(ds); det.appendChild(dg); form.appendChild(det);
    ["beds", "baths", "floors"].forEach(function (k) { dg.appendChild(num(k, 0, 40, 1)); });
    dg.appendChild(num("front", 1, 100)); dg.appendChild(num("road", 0.5, 120)); dg.appendChild(sel("legal"));
    form.appendChild(num("ask", 0.1, 2000));
    F.area.value = "60";
    var hit = null, w = 0;
    function opts(s, list, cur) {
      s.textContent = "";
      list.forEach(function (o) { var e = H.el("option", null, o[1]); e.value = o[0]; s.appendChild(e); });
      if (cur != null && list.some(function (o) { return o[0] === cur; })) s.value = cur;
    }
    function fillForm() {
      pills(gC, ["hn", "hcm"], st.c, H.city, function (v) { st.c = v; fillForm(); calc(); });
      Object.keys(labels).forEach(function (k) { labels[k].textContent = tx(k); });
      ds.textContent = tx("opt");
      var C = T.cities[st.c], wv = F.ward.value;
      opts(F.ward, C.wards.map(function (x) { return [x.code, x.name]; }), wv);
      var tv = F.type.value || "nha_rieng";
      opts(F.type, T.types.map(function (t) { return [t, tx("t_" + t)]; }), tv);
      var lv = F.legal.value;
      opts(F.legal, [["", tx("legalNa")]].concat(T.legal.map(function (l) { return [l, tx("lg_" + l)]; })), lv);
      streets();
    }
    function streets() {
      var sv = F.street.value, L = (T.cities[st.c].streets[F.ward.value] || []).slice().sort(function (a, b) { return a.l.localeCompare(b.l); });
      opts(F.street, [["", tx("anyStreet")]].concat(L.map(function (s) { return [s.k, s.l]; })), sv);
    }
    function val(k) { var v = F[k].value; return v === "" || v == null ? null : +v; }
    function calc() {
      out.textContent = "";
      var C = T.cities[st.c], wd = C.wards.filter(function (x) { return x.code === F.ward.value; })[0], area = val("area");
      if (!wd) return;
      var ab = (T.abound || {})[st.c + "|" + F.type.value] || [10, 10000];
      if (!(area >= ab[0] && area <= ab[1])) { out.appendChild(H.el("p", "hs-note", fill(tx("bad"), { a: H.nf(ab[0]), b: H.nf(ab[1]) }))); take(fig, ""); return; }
      var sk = F.street.value, s = sk ? (C.streets[wd.code] || []).filter(function (x) { return x.k === sk; })[0] : null, a = s ? s.a : wd.a;
      var t = F.type.value, lg = F.legal.value || null;
      var r = { property_type: t, legal_status: lg, direction: null, ward: wd.code, district: wd.district, src: T.src, loc_precision: s ? "street" : "ward", city: st.c,
        ln_area: Math.log(area), bedrooms: val("beds"), bathrooms: val("baths"), floors: val("floors"), frontage_m: val("front"), road_width_m: val("road"), yq: T.yq };
      T.amen.forEach(function (k, i) { r[k] = a[i]; });
      ["bedrooms", "bathrooms", "floors", "frontage_m", "road_width_m"].forEach(function (k) { r["miss_" + k] = r[k] == null ? 1 : 0; });
      r.miss_legal_status = lg ? 0 : 1;
      var p = window.HousingGBM.predict(M, r), cell = st.c + "|" + t, q = T.q[cell] != null ? T.q[cell] : T.q[st.c];
      var v = Math.exp(p), lo = Math.exp(p - q), hi = Math.exp(p + q), ask = val("ask");
      var tot = function (x) { return x * area / 1e9; };
      var big = out.appendChild(H.el("p", "hs-tool4-v"));
      big.appendChild(H.el("span", "hs-tool4-k", tx("fv") + ": "));
      big.appendChild(H.el("strong", null, H.nf(tot(v), 2) + (H.lang() === "vi" ? " tỷ đồng" : " billion VND")));
      out.appendChild(H.el("p", null, H.ppm2(v / 1e6) + " · " + tx("rng") + ": " + H.nf(tot(lo), 2) + "–" + H.nf(tot(hi), 2) + (H.lang() === "vi" ? " tỷ đồng" : " billion VND")));
      var rq = T.rq[cell] || T.rq[st.c], posTxt = tx("noAsk"), share = null;
      if (ask > 0) {
        var res = Math.log(ask * 1e9 / area) - p, k = 0;
        rq.forEach(function (x) { if (x < res) k++; });
        share = k / 100;
        posTxt = fill(tx(share >= 0.5 ? "pos" : "posLow"), { p: H.nf(Math.max(1, Math.min(99, k)), 0) + "%" });
      }
      // range strip
      w = plot.clientWidth || 600;
      var nar = w < 600, h = 86, m = { l: 14, r: 14 }, xs = [lo, hi, v].concat(ask > 0 ? [ask * 1e9 / area] : []);
      var x = d3.scaleLinear().domain([d3.min(xs) * 0.92, d3.max(xs) * 1.08]).range([m.l, w - m.r]);
      var box = out.appendChild(H.el("div", "hs-plot2")), svg = svgEl(box, w, h), y = 40;
      svg.append("rect").attr("x", x(lo)).attr("y", y - 9).attr("width", x(hi) - x(lo)).attr("height", 18).attr("fill", ACC).attr("opacity", 0.18);
      svg.append("circle").attr("cx", x(v)).attr("cy", y).attr("r", 6).attr("fill", ACC);
      svg.append("text").attr("x", x(lo)).attr("y", y + 26).attr("text-anchor", "middle").attr("fill", MUTED).text(H.nf(tot(lo), 2));
      svg.append("text").attr("x", x(hi)).attr("y", y + 26).attr("text-anchor", "middle").attr("fill", MUTED).text(H.nf(tot(hi), 2));
      svg.append("text").attr("x", x(v)).attr("y", y - 14).attr("text-anchor", "middle").attr("fill", ACC).text(H.nf(tot(v), 2));
      if (ask > 0) {
        var xa = x(ask * 1e9 / area);
        svg.append("line").attr("x1", xa).attr("x2", xa).attr("y1", y - 16).attr("y2", y + 16).attr("stroke", NEG).attr("stroke-width", 3);
        svg.append("text").attr("x", xa).attr("y", 12).attr("text-anchor", "middle").attr("fill", NEG).text(tx("lgAsk") + " " + H.nf(ask, 2));
      }
      hit = function (px) {
        var rows = [[tx("lgFv"), H.nf(tot(v), 2) + " · " + H.ppm2(v / 1e6)], [tx("lgRng"), H.nf(tot(lo), 2) + "–" + H.nf(tot(hi), 2)]];
        if (ask > 0) rows.push([tx("lgAsk"), H.nf(ask, 2) + (share != null ? " · " + H.nf(share * 100, 0) + "%" : "")]);
        return { node: H.card({ h: tx("fv"), sw: ACC, rows: rows }) };
      };
      H.hover(box, function (px) { return hit ? hit(px) : null; });
      out.appendChild(H.el("p", "hs-tool4-pos", posTxt));
      take(fig, fill(tx("fv") + ": {v} ({lo}–{hi}).", { v: H.nf(tot(v), 2) + (H.lang() === "vi" ? " tỷ đồng" : " billion VND"), lo: H.nf(tot(lo), 2), hi: H.nf(tot(hi), 2) }));
      caption(fig, tx("srcT"), tx("noteT"));
    }
    F.ward.addEventListener("change", function () { streets(); calc(); });
    ["street", "type", "legal"].forEach(function (k) { F[k].addEventListener("change", calc); });
    ["area", "beds", "baths", "floors", "front", "road", "ask"].forEach(function (k) { F[k].addEventListener("input", calc); });
    function render() { fillForm(); calc(); }
    H.onLang(render);
    window.addEventListener("resize", function () { if (plot.clientWidth !== w) calc(); });
    return render;
  }

  function accFig(fig, A) {
    var bar = H.el("div", "hs-bar"), gS = H.el("div", "se-seg"); bar.appendChild(gS);
    var plot = fig.querySelector(".hs-plot"), sub = H.el("p", "hs-acc4-t"); fig.insertBefore(bar, plot); fig.insertBefore(sub, plot);
    var st = { s: "cluster" };
    var TYPES = ["all", "chung_cu", "nha_rieng", "nha_mat_pho", "biet_thu", "dat_nen"];
    function render() {
      pills(gS, ["cluster", "ward", "time"], st.s, function (s) { return tx("s_" + s); }, function (v) { st.s = v; render(); });
      gS.setAttribute("aria-label", tx("sch"));
      plot.textContent = "";
      var tbl = plot.appendChild(H.el("table", "hs-ntab hs-acc4"));
      row(tbl, [tx("acType"), tx("acN"), tx("acMd"), tx("acCov")], true);
      ["hn", "hcm"].forEach(function (c) {
        var hr = tbl.appendChild(H.el("tr")), hc = hr.appendChild(H.el("th", null, H.city(c))); hc.colSpan = 4; hc.scope = "colgroup";
        TYPES.forEach(function (t) {
          var r = A.rows.filter(function (x) { return x.scheme === st.s && x.city === c && x.type === t; })[0]; if (!r) return;
          var tr = row(tbl, [t === "all" ? tx("all") : tx("t_" + t), H.nf(r.n), H.nf(r.mdape * 100, 1) + "%", H.nf(r.cover * 100, 1) + "%"]);
          tr.setAttribute("data-k", st.s + "|" + c + "|" + t);
          tr.title = tx("acMd") + " " + H.nf(r.mdape * 100, 1) + "% · " + tx("acCov") + " " + H.nf(r.cover * 100, 1) + "%";
        });
      });
      var a = A.rows.filter(function (x) { return x.scheme === st.s && x.type === "all"; });
      sub.textContent = tx("acT") + ": " + (a.map(function (r) { return H.city(r.city) + ": " + tx("acMd").toLowerCase() + " " + H.nf(r.mdape * 100, 1) + "%, " + tx("acCov").toLowerCase() + " " + H.nf(r.cover * 100, 1) + "%"; }).join(" · "));
      caption(fig, tx("srcA"), tx("noteA"));
    }
    H.onLang(render);
    return render;
  }

  // ------------------------------------------------------------------ mount
  function mount() {
    var jobs = { hedonic: [hedonicFig, ["hedonic"]], tool4: [toolFig, ["model_v4", "tool_v4"]], acc4: [accFig, ["accuracy_v4"]] };
    Object.keys(jobs).forEach(function (name) {
      Array.prototype.forEach.call(document.querySelectorAll('[data-hs="' + name + '"]'), function (fig) {
        H.lazy(fig, function () {
          Promise.all(jobs[name][1].map(function (f) { return H.load(f); })).then(function (r) {
            var go = jobs[name][0].apply(null, [fig].concat(r)); go();
          }).catch(function (e) { H.fail(fig, e); });
        });
      });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount); else mount();
})();
