/* E-commerce atlas v2.1, Shopify chapter, part 3 of 6: the hero "Who ships where" (section.ec-hero).
   Five steps chosen with EC.stepper (numbered chips, ‹ ›, arrow keys, Play; no scroll story, no automatic turning) and a Light | Dark
   switch (EC.themeSwitch, shared choice): 1 stores light up, 2 home only, 3 arcs, 4 Vietnam, 5 explore
   (Ships from | Ships to, country search, top partners, hover card). Drag turns the globe, + / - / reset, double-click resets;
   a plain wheel scrolls the page, Ctrl or Cmd + wheel zooms. Hash: step, c (ISO2), dir (from | to). Every number comes from
   hero.json, countries.json and pairs.json. WebGL 2 refused: E.glNote + the flat map (ecom_shopify_flat.js).
   Reduced motion: end states and cuts, no running dots. Phones: fewer labels, the list sits under the stage. */
(function () {
  "use strict";
  var E = window.EC, S = E.sh, hero = document.querySelector(".ec-hero");
  if (!E || !S || !hero) return;
  var el = S.el;
  E.add({
    sh_s1: "Stores light up", sh_s2: "Home only", sh_s3: "Arcs", sh_s4: "Vietnam", sh_s5: "Explore", sh_steps: "Steps of the figure",
    sh_h1: "Shopify stores found on the open web",
    sh_u1: "Each dot is one of the {n} stores, placed at random inside the main land part of the country where the store is based, so a dot is not an address. Colour is the currency the store sells in. The stores come from a Common Crawl list of Shopify hosts, so they are a sample of crawled stores, not of all Shopify.",
    sh_h2: "Stores that ship only to their own country glow",
    sh_u2: "{n} of the {all} stores list only their home country as a destination; the {nolist} stores without a list count as not home-only. The other stores are dimmed.",
    sh_big3: "{n} countries",
    sh_h3: "How far do small online shops reach? A typical store ships to {m} countries, and one in ten ships to {p} or more",
    sh_u3: "Arcs join the {k} largest pairs of store country and destination, at most {o} from one store country; the wider the arc, the more stores, and dots run along it. A dashed ring marks a country whose stores often ship to the rest of the world. {a} of the {w} stores with a list ship abroad.",
    sh_h4: "{n} stores ship to Vietnam, {p} of the stores with a list",
    sh_u4: "Explicit lists only: {x} more stores say they ship to the rest of the world, which would include Vietnam. The arcs come from the countries with the most stores shipping to Vietnam; the list names them.",
    sh_l4: "Store countries with most stores shipping to Vietnam",
    sh_big5f: "{n} stores", sh_h5f: "Stores based in {c} ship most often to {d}", sh_h5t: "{n} stores ship to {c}; the largest groups from abroad are based in {d}",
    sh_h5f0: "Where do stores based in {c} ship?", sh_h5t0: "Who ships to {c}?",
    sh_u5: "Choose a country, then Ships from or Ships to. Hover a country for its figures, drag the globe to turn it. Counts are numbers of stores; a country needs {m} stores with a list before its figures are shown.",
    sh_u5x: "Fewer than {m} stores based in {c} have a list, so no figures are shown for it.", sh_u5n: "No pair of {c} with {m} or more stores.",
    sh_l5f: "Top destinations of stores based in {c}", sh_l5t: "Top store countries abroad shipping to {c}",
    sh_from: "Ships from", sh_to: "Ships to", sh_find: "Find a country", sh_dir: "Direction",
    sh_row: "stores, of which ship to the rest of the world:", sh_of: "{x} of the stores",
    sh_k_arc: "Arc: stores shipping from one country to another; wider = more", sh_k_ring: "Dashed ring: ships to the rest of the world",
    sh_k_home: "Glowing: ships only to its own country", sh_k_vn: "Glowing: ships to Vietnam", sh_k_dot: "Dot running along an arc",
    sh_k_dim: "Dimmed: the other stores", sh_zin: "Zoom in", sh_zout: "Zoom out", sh_reset: "Reset view", sh_globe: "Globe of stores and the countries they ship to",
    sh_cb: "stores based here", sh_cm: "Median countries listed", sh_ca: "Ship abroad", sh_cr: "Ship to the rest of the world", sh_ct: "Top destinations",
    sh_ci: "Stores from abroad shipping here", sh_co: "Top store countries abroad", sh_cn: "Fewer than {m} stores with a list",
    sh_lost: "The graphics card paused this view. It comes back by itself, or reload the page.", sh_tap: "Tap a country for its figures.",
    sh_n_of: "{n} stores ({p})"
  }, {
    sh_s1: "Cửa hàng sáng lên", sh_s2: "Chỉ trong nước", sh_s3: "Tuyến giao hàng", sh_s4: "Việt Nam", sh_s5: "Khám phá", sh_steps: "Các bước của hình",
    sh_h1: "Các cửa hàng Shopify tìm thấy trên web mở",
    sh_u1: "Mỗi chấm là một trong {n} cửa hàng, đặt ngẫu nhiên trong phần đất liền chính của nước đặt cửa hàng, nên chấm không phải địa chỉ. Màu là đồng tiền cửa hàng bán hàng. Các cửa hàng lấy từ danh sách tên miền Shopify của Common Crawl, nên đây là mẫu các cửa hàng đã được thu thập, không phải của toàn bộ Shopify.",
    sh_h2: "Các cửa hàng chỉ giao trong nước của mình sáng lên",
    sh_u2: "{n} trong {all} cửa hàng chỉ ghi nước của mình là nơi giao tới; {nolist} cửa hàng không có danh sách được tính là không thuộc nhóm chỉ trong nước. Các cửa hàng còn lại bị làm mờ.",
    sh_big3: "{n} nước",
    sh_h3: "Cửa hàng trực tuyến nhỏ vươn xa đến đâu? Một cửa hàng điển hình giao tới {m} nước, và một trong mười cửa hàng giao tới {p} nước trở lên",
    sh_u3: "Các cung nối {k} cặp lớn nhất giữa nước đặt cửa hàng và nơi giao tới, tối đa {o} cung từ một nước đặt cửa hàng; cung càng rộng thì càng nhiều cửa hàng, và các chấm chạy dọc theo cung. Vòng nét đứt đánh dấu nước có nhiều cửa hàng giao tới phần còn lại của thế giới. {a} trong {w} cửa hàng có danh sách giao ra nước ngoài.",
    sh_h4: "{n} cửa hàng giao tới Việt Nam, {p} số cửa hàng có danh sách",
    sh_u4: "Chỉ tính danh sách nêu rõ: còn {x} cửa hàng khác ghi giao tới phần còn lại của thế giới, trong đó có Việt Nam. Các cung xuất phát từ những nước có nhiều cửa hàng giao tới Việt Nam nhất; danh sách ghi tên các nước đó.",
    sh_l4: "Các nước có nhiều cửa hàng giao tới Việt Nam nhất",
    sh_big5f: "{n} cửa hàng", sh_h5f: "Cửa hàng đặt tại {c} giao nhiều nhất tới {d}", sh_h5t: "{n} cửa hàng giao tới {c}; các nhóm lớn nhất từ nước ngoài đặt tại {d}",
    sh_h5f0: "Cửa hàng đặt tại {c} giao tới đâu?", sh_h5t0: "Ai giao tới {c}?",
    sh_u5: "Chọn một nước, rồi chọn Giao từ hoặc Giao tới. Rê chuột lên một nước để xem số liệu, kéo để xoay quả cầu. Số đếm là số cửa hàng; một nước cần {m} cửa hàng có danh sách mới hiển thị số liệu.",
    sh_u5x: "Dưới {m} cửa hàng đặt tại {c} có danh sách, nên không hiển thị số liệu cho nước này.", sh_u5n: "{c} chưa có cặp nào từ {m} cửa hàng trở lên.",
    sh_l5f: "Nơi giao tới nhiều nhất của cửa hàng đặt tại {c}", sh_l5t: "Các nước ngoài có nhiều cửa hàng giao tới {c} nhất",
    sh_from: "Giao từ", sh_to: "Giao tới", sh_find: "Tìm một nước", sh_dir: "Chiều",
    sh_row: "cửa hàng, trong đó giao tới phần còn lại của thế giới:", sh_of: "{x} số cửa hàng",
    sh_k_arc: "Cung: cửa hàng giao từ nước này sang nước kia; rộng hơn = nhiều hơn", sh_k_ring: "Vòng nét đứt: giao tới phần còn lại của thế giới",
    sh_k_home: "Sáng: chỉ giao trong nước của mình", sh_k_vn: "Sáng: giao tới Việt Nam", sh_k_dot: "Chấm chạy dọc theo cung",
    sh_k_dim: "Mờ: các cửa hàng còn lại", sh_zin: "Phóng to", sh_zout: "Thu nhỏ", sh_reset: "Đặt lại góc nhìn", sh_globe: "Quả cầu các cửa hàng và những nước họ giao tới",
    sh_cb: "cửa hàng đặt tại đây", sh_cm: "Số nước ghi trong danh sách (trung vị)", sh_ca: "Giao ra nước ngoài", sh_cr: "Giao tới phần còn lại của thế giới", sh_ct: "Nơi giao tới nhiều nhất",
    sh_ci: "Cửa hàng từ nước ngoài giao tới đây", sh_co: "Các nước ngoài có nhiều cửa hàng nhất", sh_cn: "Dưới {m} cửa hàng có danh sách",
    sh_lost: "Card đồ họa tạm dừng hình này. Hình sẽ tự trở lại, hoặc hãy tải lại trang.", sh_tap: "Chạm vào một nước để xem số liệu.",
    sh_n_of: "{n} cửa hàng ({p})"
  });
  var stage = hero.querySelector(".ec-stage"), bigEl = hero.querySelector(".ec-big"), headEl = hero.querySelector(".ec-head"), subEl = hero.querySelector(".ec-sub"),
    ctl = hero.querySelector(".ec-ctl"), bar = hero.querySelector(".ec-toolbar"), keyEl = hero.querySelector(".ec-key"), cardHost = hero.querySelector(".ec-cardhost"),
    pin = hero.querySelector(".ec-pin");
  var st = { step: 1, c: "US", dir: "from" }, sp = null, V = null, H, MIN, list = el("div", "sh-list"), q = "", hovT = 0, userMoved = false;
  S.hero = S.hero || {}; S.state = st;
  var phone = function () { return E.phone(); };
  function PL() { return S.pal(E.theme()); }

  function nm(i) { return S.cname(i); }
  function ci() { var i = S.ix[st.c]; return i == null ? S.ix.US : i; }
  function nfmt(x) { return E.int(x); }
  function ranking() {   // [[idx, n, share]] for step 4 and 5
    var i = ci();
    if (st.step === 4) return H.step4.origins.map(function (o) { return [o[0], o[1], o[2]]; });
    if (st.dir === "from") { var c = S.cs[i]; return c.nl >= MIN ? S.out[i].slice(0, 10).map(function (o) { return [o[0], o[1], o[1] / c.nl]; }) : []; }
    return S.inn[i].filter(function (o) { return S.cs[o[0]].nl >= MIN; }).slice(0, 10).map(function (o) { return [o[0], o[1], o[1] / S.cs[o[0]].nl]; });
  }
  function names(rk, k) { return rk.slice(0, k).map(function (r) { return nm(r[0]); }).join(E.vi() ? ", " : ", "); }
  function words() {
    var i = ci(), c = S.cs[i], cn = nm(i), r = ranking(), k = st.step;
    if (k === 1) return [nfmt(H.step1.stores), E.t("sh_h1"), E.t("sh_u1", { n: nfmt(H.step1.stores) })];
    if (k === 2) return [E.pct(H.step2.share, 1), E.t("sh_h2"), E.t("sh_u2", { n: nfmt(H.step2.home), all: nfmt(H.step1.stores), nolist: nfmt(H.step2.no_list) })];
    if (k === 3) { var s = H.step3; return [E.t("sh_big3", { n: nfmt(s.median_dest) }), E.t("sh_h3", { m: nfmt(s.median_dest), p: nfmt(s.p90_dest) }),
      E.t("sh_u3", { k: nfmt(s.arcs.length), o: nfmt(s.per_origin), a: nfmt(s.abroad), w: nfmt(H.step4.with_list) })]; }
    if (k === 4) return [nfmt(H.step4.stores), E.t("sh_h4", { n: nfmt(H.step4.stores), p: E.pct(H.step4.share, 1) }), E.t("sh_u4", { x: nfmt(H.step4.vn_or_row - H.step4.stores) })];
    var big = st.dir === "from" ? c.n : c.into + (S.homeN[i] || 0), sub = E.t("sh_u5", { m: nfmt(MIN) });
    if (st.dir === "from" && c.nl < MIN) sub = E.t("sh_u5x", { m: nfmt(MIN), c: cn }) + " " + sub;
    if (!r.length) return [nfmt(big), E.t(st.dir === "from" ? "sh_h5f0" : "sh_h5t0", { c: cn }), sub];
    return [st.dir === "from" ? E.t("sh_big5f", { n: nfmt(big) }) : E.t("sh_big5f", { n: nfmt(big) }),
      st.dir === "from" ? E.t("sh_h5f", { c: cn, d: names(r, 3) }) : E.t("sh_h5t", { n: nfmt(big), c: cn, d: names(r, 3) }), sub];
  }
  function key() {
    keyEl.textContent = "";
    function add(sw, txt) { var s = el("span", "ec-ki"); s.appendChild(sw); s.appendChild(document.createTextNode(txt)); keyEl.appendChild(s); }
    function dot(c) { var d = el("span", "ec-sw sh-sw"); d.style.background = c; return d; }
    var k = st.step;
    H.groups.forEach(function (g, i) { add(dot(PL().grp[i]), S.gname(g.k) + " · " + nfmt(H.step1.by_group[i])); });
    if (k === 2) add(el("span", "ec-sw sh-sw sh-sw-hi"), E.t("sh_k_home"));
    if (k === 4) add(el("span", "ec-sw sh-sw sh-sw-hi"), E.t("sh_k_vn"));
    if (k === 2 || k === 4) add(el("span", "ec-sw sh-sw sh-sw-dim"), E.t("sh_k_dim"));
    if (k >= 3) { var a = el("span", "ec-sw sh-sw-arc"); add(a, E.t("sh_k_arc")); add(el("span", "ec-sw sh-sw sh-sw-dot"), E.t("sh_k_dot")); }
    if (k === 3 || (k === 5 && st.dir === "from")) add(el("span", "ec-sw sh-sw-ring"), E.t("sh_k_ring"));
  }
  function drawList() {
    list.textContent = ""; var k = st.step;
    if (k !== 4 && k !== 5) { list.hidden = true; return; }
    var r = ranking(); list.hidden = !r.length;
    if (!r.length) return;
    var t = k === 4 ? E.t("sh_l4") : E.t(st.dir === "from" ? "sh_l5f" : "sh_l5t", { c: nm(ci()) });
    list.appendChild(el("p", "sh-lt", t));
    var mx = r[0][1], ol = el("ol", "sh-ol");
    r.forEach(function (row) {
      var li = el("li"), b = el("button", "sh-lr"); b.type = "button";
      var bar = el("span", "sh-bar"); bar.style.width = Math.max(4, row[1] / mx * 100) + "%";
      b.appendChild(el("span", "sh-n", nm(row[0]))); b.appendChild(el("span", "sh-v", nfmt(row[1]) + " · " + E.pct(row[2], row[2] < 0.1 ? 1 : 0))); b.appendChild(bar);
      b.addEventListener("click", function () { choose(S.cs[row[0]].iso2, k === 4 ? "from" : null, k === 4); });
      b.addEventListener("mouseenter", function () { if (V) V.setHover(S.cs[row[0]].iso3); });
      b.addEventListener("mouseleave", function () { if (V) V.setHover(null); });
      li.appendChild(b); ol.appendChild(li);
    });
    list.appendChild(ol);
  }
  function place() {   // from 1000 px the list is in the text column beside the globe (CSS grid); below it an overlay on the stage; on phones under the stage
    var to = phone() || window.matchMedia("(min-width: 1000px)").matches ? pin : stage;
    if (list.parentNode !== to) { if (to === pin) pin.insertBefore(list, keyEl); else stage.appendChild(list); }
  }
  // ---------------------------------------------------------------- what the view shows
  function spec() {
    var k = st.step, i = ci(), top = phone() ? 3 : 5, a = [], rg = [], lb = [], sc = { lon: -30, lat: 28, zoom: 1 }, foc = -1;
    function arc(x, y, n, col, hl) { var A = S.cs[x], B = S.cs[y]; return { lon1: A.lon, lat1: A.lat, lon2: B.lon, lat2: B.lat, n: n, col: col, hl: hl }; }
    function lab(x, em) { var c = S.cs[x]; lb.push({ lon: c.lon, lat: c.lat, text: nm(x), em: em }); }
    if (k === 1) H.step1.top_countries.slice(0, top).forEach(function (t) { lab(t[0]); });
    if (k === 3) {
      sc.zoom = 0.94;   // room for the arcs above the globe
      a = H.step3.arcs.map(function (o) { return arc(o[0], o[1], o[2], PL().arc); });
      rg = H.step3.rings.slice(0, phone() ? 3 : 6).map(function (o) { var c = S.cs[o[0]]; return { lon: c.lon, lat: c.lat, share: o[2], r: 3 + 4 * Math.sqrt(o[2]), col: PL().arc }; });
      var seen = {}; H.step3.arcs.forEach(function (o) { if (!seen[o[0]] && Object.keys(seen).length < top) { seen[o[0]] = 1; lab(o[0]); } });
    }
    if (k === 4) {
      var vn = H.step4.vn_idx; a = H.step4.arcs.map(function (o) { return arc(o[0], vn, o[1], PL().vn, true); });
      lab(vn, true); H.step4.origins.slice(0, phone() ? 3 : 5).forEach(function (o) { lab(o[0]); });
      sc = { lon: S.cs[vn].lon - 10, lat: 36, zoom: 1 };
    }
    if (k === 5) {
      var r = ranking(), c = S.cs[i];
      if (st.dir === "from") { foc = i; if (c.nl >= MIN) a = S.out[i].slice(0, 14).map(function (o) { return arc(i, o[0], o[1], PL().arc); }); if (c.nl >= MIN && c.row > 0.02) rg.push({ lon: c.lon, lat: c.lat, share: c.row, r: 4, col: PL().arc }); }
      else a = r.slice(0, 14).map(function (o) { return arc(o[0], i, o[1], PL().vn); });
      lab(i, true); r.slice(0, top).forEach(function (o) { lab(o[0]); });
      sc = { lon: c.lon, lat: Math.max(-40, Math.min(58, c.lat + 8)), zoom: 1 };
    }
    return { step: k, arcs: a, rings: rg, labels: lb, focus: foc, view: sc };
  }
  function apply(move) {
    if (!V) return;
    var sp = spec(); V.setSpec(sp, move);
  }
  function text() {
    if (!H) return;
    var w = words(); bigEl.textContent = w[0]; headEl.textContent = w[1]; subEl.textContent = w[2];
    if (sp) sp.set(st.step);
    key(); drawList(); ctlDraw(); place();
    if (V && V.box) V.box.setAttribute("aria-label", E.t("sh_globe") + ": " + w[1]);
  }
  function save() { E.hset({ step: st.step === 1 ? null : st.step, c: st.step === 5 && st.c !== "US" ? st.c : null, dir: st.step === 5 && st.dir !== "from" ? st.dir : null }); }
  function go(k, keep) { st.step = k; userMoved = false; text(); apply(true); save(); E.hideCard(); ctl.hidden = k !== 5; hero.classList.toggle("ec-x", k === 5); if (V) V.resize(); }
  function choose(iso2, dir, fromList) {
    if (iso2 && S.ix[iso2] != null) st.c = iso2;
    if (dir) st.dir = dir;
    var was = st.step; st.step = 5; q = ""; E.hideCard();
    ctl.hidden = false; hero.classList.add("ec-x"); text(); apply(true); save(); if (V && was !== 5) V.resize();
  }
  // ---------------------------------------------------------------- controls of the explore step
  var segF, segT, find, chips;
  function ctlBuild() {
    ctl.textContent = "";
    var row = el("div", "ec-crow"), seg = el("div", "ec-seg"), sg = el("div", "se-seg"); sg.setAttribute("role", "group");
    segF = el("button", null); segT = el("button", null); [segF, segT].forEach(function (b, j) {
      b.type = "button"; b.addEventListener("click", function () { st.dir = j ? "to" : "from"; text(); apply(true); save(); }); sg.appendChild(b);
    });
    seg.appendChild(sg); row.appendChild(seg);
    find = el("input", "ec-cfind"); find.type = "search"; find.autocomplete = "off"; find.spellcheck = false;
    find.addEventListener("input", function () { q = S.fold(find.value.trim()); ctlChips(); });
    find.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { var m = matches(); if (m.length) { find.value = ""; choose(S.cs[m[0]].iso2); } }
    });
    row.appendChild(find); chips = el("div", "ec-cchips"); row.appendChild(chips); ctl.appendChild(row);
  }
  function matches() {
    if (!q) return [];
    var out = []; S.cs.forEach(function (c, i) { if (S.fold(c.name_en).indexOf(q) >= 0 || S.fold(c.name_vi).indexOf(q) >= 0 || c.iso2.toLowerCase() === q) out.push(i); });
    out.sort(function (a, b) { return (S.cs[b].nl + S.cs[b].into) - (S.cs[a].nl + S.cs[a].into); });
    return out.slice(0, 6);
  }
  function ctlChips() {
    if (!chips) return; chips.textContent = "";
    var ids = q ? matches() : S.cs.slice(0, phone() ? 5 : 7).map(function (c, i) { return i; });
    if (!q && ids.indexOf(S.ix.VN) < 0) ids.push(S.ix.VN);
    ids.forEach(function (i) {
      var b = el("button", "ec-cchip", nm(i)); b.type = "button"; b.setAttribute("aria-pressed", String(S.cs[i].iso2 === st.c));
      b.addEventListener("click", function () { find.value = ""; q = ""; choose(S.cs[i].iso2); }); chips.appendChild(b);
    });
  }
  function ctlDraw() {
    if (!segF) ctlBuild();
    segF.textContent = E.t("sh_from"); segT.textContent = E.t("sh_to");
    segF.setAttribute("aria-pressed", String(st.dir === "from")); segT.setAttribute("aria-pressed", String(st.dir === "to"));
    find.placeholder = E.t("sh_find"); find.setAttribute("aria-label", E.t("sh_find")); ctlChips();
  }
  // ---------------------------------------------------------------- hover card
  function pairN(a, b) { var n = 0; S.out[a].some(function (o) { if (o[0] === b) { n = o[1]; return true; } return false; }); return n; }
  function cardFor(i, x, y) {
    var c = S.cs[i], rows = [];
    if (c.nl >= MIN) {
      rows.push([E.t("sh_cb"), nfmt(c.n)], [E.t("sh_cm"), nfmt(c.med_dest)], [E.t("sh_ca"), E.pct(c.abroad)], [E.t("sh_cr"), E.pct(c.row)]);
      if (c.top.length) rows.push(E.t("sh_ct") + ": " + c.top.map(function (t) { return nm(t[0]) + " " + nfmt(t[1]); }).join(", "));
    } else rows.push([E.t("sh_cb"), nfmt(c.n)], E.t("sh_cn", { m: nfmt(MIN) }));
    if (c.into) rows.push([E.t("sh_ci"), nfmt(c.into)]);
    if (st.dir === "to" && st.step === 5) { var o = S.inn[i].filter(function (t) { return S.cs[t[0]].nl >= MIN; }).slice(0, 3); if (o.length) rows.push(E.t("sh_co") + ": " + o.map(function (t) { return nm(t[0]) + " " + nfmt(t[1]); }).join(", ")); }
    if (phone()) {
      cardHost.textContent = ""; cardHost.appendChild(el("p", "ec-card2-h", nm(i)));
      rows.forEach(function (r) { cardHost.appendChild(el("p", null, Array.isArray(r) ? r[0] + ": " + r[1] : r)); });
    } else E.card(x, y, nm(i), rows, null);
  }
  function onHover(ev, p) {
    if (!p || p.i == null || p.i < 0) { V.setHover(null); E.hideCard(); return; }
    V.setHover(p.iso3);
    if (!phone()) cardFor(p.i, ev.clientX, ev.clientY);
  }
  // ---------------------------------------------------------------- GL view (pointer, buttons, loop)
  function glView(THREE) {
    var box = el("div", "ec-stagebox"); stage.appendChild(box);
    var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false }), dpr = Math.min(2.5, window.devicePixelRatio || 1);
    renderer.setPixelRatio(dpr); renderer.setClearColor(new THREE.Color(PL().bg), 1);
    var cv = renderer.domElement; cv.className = "ec-gl"; box.appendChild(cv);
    var ov = el("canvas", "ec-ov"); box.appendChild(ov); var ctx = ov.getContext("2d");
    var api = E.scenes.shopify(THREE, { pts: S.pts, cs: S.cs }, { theme: E.theme() });
    var o = { box: box, api: api, dts: [] }, W = 1, Hh = 1, raf = 0, last = 0, visible = true, drag = null, pointers = {}, pinch = null, lost = false, base = { lon: -30, lat: 28, zoom: 1 };
    cv.setAttribute("role", "img"); cv.style.touchAction = "pan-y";
    var z = el("div", "ec-zoom");
    [["+", "sh_zin"], ["−", "sh_zout"], ["⟲", "sh_reset"]].forEach(function (b, j) {
      var bt = el("button", "se-btn", b[0]); bt.type = "button"; bt.dataset.k = b[1]; bt.setAttribute("aria-label", E.t(b[1])); bt.title = E.t(b[1]);
      bt.addEventListener("click", function () { if (j === 2) reset(); else { api.cancelGo(); api.setView(api.view.lon, api.view.lat, api.view.zoom * (j ? 1 / 1.35 : 1.35)); kick(); } });
      z.appendChild(bt);
    });
    box.appendChild(z);
    function reset() { userMoved = false; api.setView(base.lon, base.lat, base.zoom, E.reduced() ? 0 : 700); kick(); }
    function frame(now) {
      raf = 0; if (lost) return;
      var dt = Math.min(0.05, (now - (last || now)) / 1000); if (last) o.dts.push(now - last); last = now;
      var need = api.tick(dt, now / 1000); renderer.render(api.scene, api.camera); api.overlay(ctx, dpr);
      if (need && visible && !document.hidden) raf = requestAnimationFrame(frame); else last = 0;
    }
    function kick() { if (!raf && visible && !lost) raf = requestAnimationFrame(frame); }
    function size() {
      W = Math.max(1, box.clientWidth); Hh = Math.max(1, box.clientHeight);
      renderer.setSize(W, Hh, false); cv.style.width = W + "px"; cv.style.height = Hh + "px";
      ov.width = Math.round(W * dpr); ov.height = Math.round(Hh * dpr); ov.style.width = W + "px"; ov.style.height = Hh + "px";
      api.resize(W, Hh); kick();
    }
    o.resize = size;
    o.setSpec = function (sp, move) {
      api.setStep(sp.step); api.setArcs(sp.arcs); api.setRings(sp.rings); api.setLabels(sp.labels); api.setFocus(sp.focus);
      base = sp.view;
      if (move && (!userMoved || sp.step !== 1)) api.setView(sp.view.lon, sp.view.lat, sp.view.zoom, E.reduced() ? 0 : 1000);
      kick();
    };
    o.setHover = function (k3) { api.setHover(k3); kick(); };
    o.setTheme = function (k) { api.setTheme(k); renderer.setClearColor(new THREE.Color(S.pal(k).bg), 1); kick(); };
    function rel(ev) { var r = cv.getBoundingClientRect(); return [ev.clientX - r.left, ev.clientY - r.top]; }
    cv.addEventListener("pointerdown", function (ev) {
      pointers[ev.pointerId] = [ev.clientX, ev.clientY]; var ids = Object.keys(pointers);
      if (ids.length === 2) { var a = pointers[ids[0]], b = pointers[ids[1]]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: api.view.zoom }; drag = null; }
      else { api.cancelGo(); drag = { x: ev.clientX, y: ev.clientY, lon: api.view.lon, lat: api.view.lat, moved: false }; }
      try { cv.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ }
    });
    cv.addEventListener("pointermove", function (ev) {
      if (pointers[ev.pointerId]) pointers[ev.pointerId] = [ev.clientX, ev.clientY];
      if (pinch) { var ids = Object.keys(pointers); if (ids.length < 2) return; var a = pointers[ids[0]], b = pointers[ids[1]]; api.setView(api.view.lon, api.view.lat, pinch.z * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d); kick(); return; }
      if (drag) {
        var dx = ev.clientX - drag.x, dy = ev.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 3) { drag.moved = true; userMoved = true; }
        var k = 180 / (Math.PI * Math.min(W, Hh) * 0.45 * api.view.zoom);
        api.setView(drag.lon - dx * k, ev.pointerType === "touch" ? drag.lat : drag.lat + dy * k, api.view.zoom); kick(); return;
      }
      if (ev.pointerType === "mouse") { var t = performance.now(); if (t - hovT < 40) return; hovT = t; var p = rel(ev); onHover(ev, api.pick(p[0], p[1])); }
    });
    function up(ev) {
      var tap = drag && !drag.moved && ev.type === "pointerup"; delete pointers[ev.pointerId]; if (Object.keys(pointers).length < 2) pinch = null; drag = null;
      if (tap) { var p = rel(ev), h = api.pick(p[0], p[1]); if (h && h.i >= 0) { if (st.step === 5 || phone()) { if (st.step === 5 && S.cs[h.i].iso2 !== st.c) choose(S.cs[h.i].iso2); else cardFor(h.i, ev.clientX, ev.clientY); } } }
    }
    cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
    cv.addEventListener("pointerleave", function (ev) { if (!drag && ev.pointerType === "mouse") { V.setHover(null); E.hideCard(); } });
    cv.addEventListener("dblclick", reset);
    cv.addEventListener("wheel", function (ev) { if (!(ev.ctrlKey || ev.metaKey)) return; ev.preventDefault(); api.setView(api.view.lon, api.view.lat, api.view.zoom * Math.exp(-ev.deltaY * 0.0025)); kick(); }, { passive: false });
    cv.addEventListener("webglcontextlost", function (ev) { ev.preventDefault(); lost = true; pin.classList.add("sh-lost"); subEl.textContent = E.t("sh_lost"); });
    cv.addEventListener("webglcontextrestored", function () { lost = false; pin.classList.remove("sh-lost"); text(); kick(); });
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { visible = es.some(function (e) { return e.isIntersecting; }); if (visible) kick(); }).observe(box);
    if (window.ResizeObserver) new ResizeObserver(size).observe(box); else window.addEventListener("resize", size);
    api.onGeo = function () { kick(); };
    E.onLang(function () { z.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-label", E.t(b.dataset.k)); b.title = E.t(b.dataset.k); }); });
    o.destroy = function () { cancelAnimationFrame(raf); api.dispose(); renderer.dispose(); box.remove(); };
    size();
    return o;
  }
  // ---------------------------------------------------------------- start
  function startView() {
    if (V) return;
    if (E.glOK()) {
      E.three().then(function (THREE) { if (V) return; V = glView(THREE); S.view = V; E.sh.hero.V = V; apply(false); V.setSpec(spec(), false); V.api.setView(spec().view.lon, spec().view.lat, spec().view.zoom); },
        function () { flat(); });
    } else flat();
  }
  function flat() {
    if (V) return;
    stage.classList.add("sh-flat");
    S.flatView(stage, { H: H, onHover: onHover, onTap: function (h) { if (h && h.i >= 0) { if (st.step === 5 && S.cs[h.i].iso2 !== st.c) choose(S.cs[h.i].iso2); else cardFor(h.i, 0, 0); } }, st: st, base: apply }).then(function (v) {
      V = v; S.view = V; apply(false);
      E.glNote(stage, function () { V.destroy(); V = null; stage.classList.remove("sh-flat"); startView(); });
    });
  }
  function toolbar() {   // EC.stepper (chips, ‹ ›, arrow keys, Play) and the shared Light | Dark switch
    var steps = []; [1, 2, 3, 4, 5].forEach(function (k) { steps.push({ k: k, label: function () { return E.t("sh_s" + k); } }); });
    sp = E.stepper({ host: bar, scope: hero, steps: steps, cur: st.step, onGo: function (k) { go(k); } });
    E.themeSwitch(bar);
  }
  S.load().then(function () {
    H = S.hero; MIN = S.meta.thresholds.min_stats_n;
    var h = E.hget(), s = +h.step; if (s >= 1 && s <= 5) st.step = s;
    if (h.c && S.ix[h.c] != null) st.c = h.c; if (h.dir === "to") st.dir = "to";
    if (h.c || h.dir) st.step = 5;
    toolbar(); ctl.hidden = st.step !== 5; hero.classList.toggle("ec-x", st.step === 5); text();
    place();
    E.onLang(function () { text(); apply(false); });
    E.onTheme(function () { if (V) V.setTheme(E.theme()); text(); apply(false); }); E.onWidth(function () { place(); text(); if (V) { V.resize(); apply(false); } });
    E.facts(S.meta);
    E.whenSeen(hero, startView);
  }).catch(function (e) { E.warn(e); subEl.textContent = E.t("fail"); });
})();
