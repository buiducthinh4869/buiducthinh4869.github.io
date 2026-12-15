/* Stock atlas: the page bar .sa-gbar (sticky, like .ta-gbar of the Trade atlas). Holds up to SA.MAXP pinned stocks
   (a chip each in its identity colour; a click makes it the stock shown in the one-stock figures, × unpins it),
   a stock search (accent-insensitive, code or name) and the horizon switch (month, quarter, year). Every figure
   reads SA.st.s, SA.active() and SA.st.h. Loaded after stocks_core.js and stocks_sect.js. */
(function () {
  "use strict";
  var S = window.SA, bar = document.querySelector(".sa-gbar");
  if (!S || !bar) return;
  S.add({
    gb_l: "Pinned", gb_none: "No stock pinned yet: search, or click a building in the city.", gb_add: "Find a stock: code or name",
    gb_rm: "Unpin {s}", gb_act: "{s}: shown in the one-stock figures", gb_full: "Up to {n} stocks. Unpin one to add {s}.",
    gb_h: "Horizon", month: "Month", quarter: "Quarter", year: "Year", gb_nores: "No stock matches", gb_hz: "Forecast horizon"
  }, {
    gb_l: "Đã ghim", gb_none: "Chưa ghim mã nào: tìm mã, hoặc bấm một tòa nhà trong thành phố.", gb_add: "Tìm mã: mã hoặc tên",
    gb_rm: "Bỏ ghim {s}", gb_act: "{s}: được vẽ trong các hình về một mã", gb_full: "Tối đa {n} mã. Bỏ ghim một mã để thêm {s}.",
    gb_h: "Tầm", month: "Tháng", quarter: "Quý", year: "Năm", gb_nores: "Không có mã phù hợp", gb_hz: "Tầm dự báo"
  });
  var stocks = [], bySym = {};
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

  var row = el("div", "sa-gb-row"), lab = el("span", "sa-gb-l"), chips = el("span", "sa-chips"),
      find = el("span", "sa-gb-find"), hz = el("span", "sa-gb-hz"), msg = el("p", "sa-gb-msg small");
  msg.setAttribute("aria-live", "polite");
  row.appendChild(lab); row.appendChild(chips); row.appendChild(find); row.appendChild(hz);
  bar.textContent = ""; bar.appendChild(row); bar.appendChild(msg);

  // search box with a listbox of matches
  var inp = el("input", "sa-gb-in"), list = el("ul", "sa-gb-list"), hits = [], sel = -1;
  inp.type = "search"; inp.autocomplete = "off"; inp.setAttribute("role", "combobox"); inp.setAttribute("aria-expanded", "false"); inp.setAttribute("aria-autocomplete", "list");
  inp.setAttribute("aria-controls", "sa-gb-list"); list.id = "sa-gb-list"; list.setAttribute("role", "listbox"); list.hidden = true;
  find.appendChild(inp); find.appendChild(list);
  function match(q) {
    q = S.fold(q.trim()); if (!q) return [];
    var a = [], b = [];
    stocks.forEach(function (r) {
      var s = r.s.toLowerCase(), n = S.fold(r.n_vi + " " + r.n_en);
      if (s.indexOf(q) === 0) a.push(r); else if (n.indexOf(q) >= 0) b.push(r);
    });
    return a.concat(b).slice(0, 8);
  }
  function showList() {
    list.textContent = ""; hits = match(inp.value); sel = hits.length ? 0 : -1;
    if (!inp.value.trim()) { list.hidden = true; inp.setAttribute("aria-expanded", "false"); return; }
    if (!hits.length) { var nr = el("li", "sa-gb-nores", S.t("gb_nores")); nr.setAttribute("role", "option"); nr.setAttribute("aria-disabled", "true"); list.appendChild(nr); }
    hits.forEach(function (r, i) {
      var li = el("li", "sa-gb-opt"); li.id = "sa-gb-o" + i; li.setAttribute("role", "option");
      li.appendChild(el("b", null, r.s)); li.appendChild(document.createTextNode(" " + S.name(r) + (S.st.s.indexOf(r.s) >= 0 ? " ✓" : "")));
      li.addEventListener("mousedown", function (ev) { ev.preventDefault(); pick(r.s); });
      list.appendChild(li);
    });
    mark(); list.hidden = false; inp.setAttribute("aria-expanded", "true");
  }
  function mark() {
    Array.prototype.forEach.call(list.children, function (li, i) { li.setAttribute("aria-selected", String(i === sel)); });
    if (sel >= 0) inp.setAttribute("aria-activedescendant", "sa-gb-o" + sel); else inp.removeAttribute("aria-activedescendant");
  }
  function pick(sym) { inp.value = ""; list.hidden = true; inp.setAttribute("aria-expanded", "false"); S.pin(sym); }
  inp.addEventListener("input", showList);
  inp.addEventListener("blur", function () { setTimeout(function () { list.hidden = true; inp.setAttribute("aria-expanded", "false"); }, 120); });
  inp.addEventListener("keydown", function (ev) {
    if (ev.key === "ArrowDown" && hits.length) { ev.preventDefault(); sel = (sel + 1) % hits.length; mark(); }
    else if (ev.key === "ArrowUp" && hits.length) { ev.preventDefault(); sel = (sel - 1 + hits.length) % hits.length; mark(); }
    else if (ev.key === "Enter" && sel >= 0) { ev.preventDefault(); pick(hits[sel].s); }
    else if (ev.key === "Escape") { inp.value = ""; showList(); }
  });

  // horizon switch
  var hb = {};
  hz.setAttribute("role", "group");
  S.HZ.forEach(function (h) {
    var b = el("button", "sa-seg"); b.type = "button";
    b.addEventListener("click", function () { S.set("h", h); });
    hb[h] = b; hz.appendChild(b);
  });

  function chip(sym) {
    var r = bySym[sym], col = S.pinCol(sym), on = sym === S.active();
    var b = el("button", "sa-chip"); b.type = "button";
    b.setAttribute("aria-pressed", String(on)); b.style.setProperty("--cc", col);
    b.title = S.t("gb_act", { s: sym });
    var sw = el("span", "sa-chip-sw"); sw.style.background = col; b.appendChild(sw);
    b.appendChild(el("span", "sa-chip-n", sym));
    if (r && !S.narrow() && S.name(r).indexOf(sym) !== 0) b.appendChild(el("span", "sa-chip-d", S.name(r)));
    var x = el("span", "sa-chip-x", "×"); x.setAttribute("role", "button"); x.tabIndex = 0; x.setAttribute("aria-label", S.t("gb_rm", { s: sym }));
    x.addEventListener("click", function (ev) { ev.stopPropagation(); S.unpin(sym); });
    x.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); ev.stopPropagation(); S.unpin(sym); } });
    b.appendChild(x);
    b.addEventListener("click", function () { S.emit("focus", sym); paint(); });
    return b;
  }
  function paint() {
    lab.textContent = S.t("gb_l");
    inp.placeholder = S.t("gb_add"); inp.setAttribute("aria-label", S.t("gb_add"));
    hz.setAttribute("aria-label", S.t("gb_hz"));
    S.HZ.forEach(function (h) { hb[h].textContent = S.t(h); hb[h].setAttribute("aria-pressed", String(S.st.h === h)); });
    chips.textContent = "";
    if (!S.st.s.length) chips.appendChild(el("span", "sa-gb-none small", S.t("gb_none")));
    S.st.s.forEach(function (s) { chips.appendChild(chip(s)); });
  }
  var mt = null;
  S.on("full", function (sym) { msg.textContent = S.t("gb_full", { n: S.MAXP, s: sym }); clearTimeout(mt); mt = setTimeout(function () { msg.textContent = ""; }, 4000); });
  S.on("s", paint); S.on("h", paint); S.on("focus", function () { setTimeout(paint, 0); });
  S.onLang(paint); S.onResize(paint);
  paint();
  S.load("hero").then(function (h) {
    stocks = h.stocks.slice().sort(function (a, b) { return (b.cap || 0) - (a.cap || 0); });
    stocks.forEach(function (r) { bySym[r.s] = r; });
    var okS = S.st.s.filter(function (s) { return bySym[s]; }).slice(0, S.MAXP);   // drop unknown codes from the hash
    if (okS.join() !== S.st.s.join()) S.set("s", okS);
    paint(); bar.classList.add("sa-gbar-on");
  }).catch(function (e) { S.fail(bar, e); });
})();
