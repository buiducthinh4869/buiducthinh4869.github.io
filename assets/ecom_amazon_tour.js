/* E-commerce atlas, Amazon chapter: hero step 4 (the timed tour, group by group) and step 5 (Explore), both drawn with EC.am.panel.
   Tour: one group at a time in full; within a group's time the layers appear at 0, 1/3 and 2/3 of it (price, + shipping, + import fee), then hold.
   Seconds per group 3-20 (default 8); Play / Pause, previous and next group, a list of groups to jump to, a progress bar across the groups. The tour
   stops on any reader input other than its own controls (pointer, key, wheel, touch); it never starts by itself.
   Explore: pick a group or All items; "+ Shipping" and "+ Import fee" toggle in either order (top layer p, p+s, p+i or p+s+i, progressively darker);
   hover on the axis shows the share of pages below that price for each visible layer. No scroll listeners; nothing here reacts to scrolling. */
(function () {
  "use strict";
  var E = window.EC, A = E && E.am;
  if (!E || !A || !A.panel) return;
  E.add({
    t_play: "Play tour", t_pause: "Pause tour", t_prev: "Previous group", t_next: "Next group", t_secs: "{n} s per group", t_speed: "Seconds per group",
    t_list: "Go to a group", t_prog: "Progress through the groups", t_of: "Group {i} of {n}",
    x_group: "Group", x_s: "+ Shipping", x_i: "+ Import fee", x_add: "Add to the price:",
    x_note: "The import fee is Amazon's deposit estimate, not a tariff schedule. The darkest shade is Amazon's own landed total; on a few pages it differs slightly from price + shipping + fee."
  }, {
    t_play: "Chạy chuyến tham quan", t_pause: "Dừng chuyến tham quan", t_prev: "Nhóm trước", t_next: "Nhóm sau", t_secs: "{n} giây mỗi nhóm", t_speed: "Số giây mỗi nhóm",
    t_list: "Chuyển đến một nhóm", t_prog: "Tiến độ qua các nhóm", t_of: "Nhóm {i} trên {n}",
    x_group: "Nhóm", x_s: "+ Phí gửi", x_i: "+ Phí nhập khẩu", x_add: "Cộng thêm vào giá:",
    x_note: "Phí nhập khẩu là khoản đặt cọc ước tính của Amazon, không phải biểu thuế. Sắc đậm nhất là tổng tới nơi do chính Amazon báo; ở một số ít trang, tổng này hơi khác giá + phí gửi + phí nhập khẩu."
  });

  function chip(txt, ci, th) {
    var b = A.el("button", "ec-cchip am-gc"); b.type = "button";
    if (ci != null) { var d = A.el("i", "am-gdot"); d.style.background = A.shade(ci, 1, th); b.appendChild(d); }
    b.appendChild(document.createTextNode(txt)); return b;
  }
  function groups(D) { return D.G.slice().sort(function (a, b) { return a.k - b.k; }); }

  // ---------------------------------------------------------------- step 4: the tour
  A.tour = function (o) {
    var D = o.D, ctl = o.ctl, th = o.th, order = groups(D), N = order.length, st = { gi: 0, u: 1, play: false, secs: 8, t0: 0, raf: 0 };
    var pn = o.panel, own = [];
    ctl.textContent = "";
    var row = A.el("div", "am-tc"), prev = A.el("button", "ec-stbtn", "‹"), next = A.el("button", "ec-stbtn", "›"), pl = A.el("button", "ec-stbtn ec-playbtn");
    var rng = A.el("input", "ec-secs"), lab = A.el("span", "ec-secsl"), prog = A.el("div", "am-prog"), fill = A.el("i"), glist = A.el("div", "am-gl"), cnt = A.el("span", "am-tcn");
    [prev, next, pl].forEach(function (b) { b.type = "button"; });
    rng.type = "range"; rng.min = "3"; rng.max = "20"; rng.step = "1"; rng.value = "8"; prog.appendChild(fill);
    prog.setAttribute("role", "progressbar"); prog.setAttribute("aria-valuemin", "0"); prog.setAttribute("aria-valuemax", String(N));
    [prev, pl, next, rng, lab, cnt].forEach(function (e) { row.appendChild(e); });
    ctl.appendChild(row); ctl.appendChild(prog); ctl.appendChild(glist);
    var chips = order.map(function (g, i) {
      var c = chip(A.gname(g, true), g.ci, th());
      c.addEventListener("click", function () { go(i); }); glist.appendChild(c); return c;
    });
    function vis() {
      var u = st.play ? st.u : 1;
      return { p: 1, ps: u >= 1 / 3 ? 1 : 0, pi: 0, psi: u >= 2 / 3 ? 1 : 0 };
    }
    function text() {
      pl.textContent = st.play ? "❚❚ " + E.t("t_pause") : "▶ " + E.t("t_play"); pl.setAttribute("aria-pressed", String(st.play));
      prev.setAttribute("aria-label", E.t("t_prev")); next.setAttribute("aria-label", E.t("t_next")); rng.setAttribute("aria-label", E.t("t_speed"));
      lab.textContent = E.t("t_secs", { n: st.secs }); glist.setAttribute("aria-label", E.t("t_list")); prog.setAttribute("aria-label", E.t("t_prog"));
      cnt.textContent = E.t("t_of", { i: st.gi + 1, n: N });
      chips.forEach(function (c, i) { c.lastChild.textContent = A.gname(order[i], true); c.setAttribute("aria-pressed", String(i === st.gi)); c.firstChild.style.background = A.shade(order[i].ci, 1, th()); });
      prev.disabled = st.gi === 0; next.disabled = st.gi === N - 1;
      var f = (st.gi + (st.play ? st.u : 1)) / N; fill.style.width = (f * 100).toFixed(1) + "%"; prog.setAttribute("aria-valuenow", (st.gi + (st.play ? st.u : 1)).toFixed(2));
    }
    function show(redraw) {
      var g = order[st.gi];
      if (redraw || pn.group() !== g.k) pn.set(g.k, vis()); else pn.setVis(vis());
      if (o.onGroup) o.onGroup(g);
      text();
    }
    function go(i) {
      st.gi = Math.max(0, Math.min(N - 1, i)); st.t0 = performance.now();
      st.u = st.play ? 0 : 1;               // playing: the new group's layers appear from its start; paused: the group is shown in full
      show(true);
    }
    function tick(now) {
      st.raf = 0; if (!st.play) return;
      var dt = (now - st.t0) / 1000; st.t0 = now;
      st.u += dt / st.secs;
      if (st.u >= 1) {
        if (st.gi >= N - 1) { st.u = 1; stop(); show(false); return; }
        st.gi++; st.u = 0; show(true);
      } else show(false);
      st.raf = requestAnimationFrame(tick);
    }
    function start() {
      if (st.gi >= N - 1 && !st.play && st.u >= 1) st.gi = 0;
      st.play = true; st.u = 0; st.t0 = performance.now(); show(true);
      st.raf = requestAnimationFrame(tick);
    }
    function stop() { if (!st.play) return; st.play = false; if (st.raf) cancelAnimationFrame(st.raf); st.raf = 0; st.u = 1; show(false); }
    pl.addEventListener("click", function () { if (st.play) stop(); else start(); });
    prev.addEventListener("click", function () { go(st.gi - 1); });
    next.addEventListener("click", function () { go(st.gi + 1); });
    rng.addEventListener("input", function () { st.secs = +rng.value; text(); });
    ["pointerdown", "keydown", "wheel", "touchstart"].forEach(function (ev) {
      document.addEventListener(ev, function (e) { if (st.play && !(e.target && ctl.contains(e.target))) stop(); }, { capture: true, passive: true });
    });
    return {
      enter: function () { st.play = false; show(true); },
      leave: function () { stop(); },
      redraw: function () { text(); show(true); },
      stop: stop, state: st,
      at: function (i, u) {                  // QA: show group i with the layers of time fraction u, paused
        st.gi = i; st.u = u; var keep = st.play; st.play = true; show(true); st.play = keep;
      }
    };
  };

  // ---------------------------------------------------------------- step 5: explore
  A.explore = function (o) {
    var D = o.D, ctl = o.ctl, th = o.th, pn = o.panel, order = groups(D), st = { k: -1, ord: [] };
    ctl.textContent = "";
    var r1 = A.el("div", "am-xc"), gl = A.el("div", "am-gl"), r2 = A.el("div", "am-xc"), lb = A.el("span", "ec-seg-l"), note = A.el("p", "am-xnote");
    var bs = A.el("button", "ec-cchip am-tg"), bi = A.el("button", "ec-cchip am-tg");
    bs.type = bi.type = "button";
    var items = [{ k: -1, g: null }].concat(order.map(function (g) { return { k: g.k, g: g }; }));
    var chips = items.map(function (it) {
      var c = chip(it.g ? A.gname(it.g, true) : E.t("pn_all"), it.g ? it.g.ci : 9, th());
      c.addEventListener("click", function () { st.k = it.k; apply(true); }); gl.appendChild(c); return c;
    });
    r1.appendChild(gl); r2.appendChild(lb); r2.appendChild(bs); r2.appendChild(bi); ctl.appendChild(r1); ctl.appendChild(r2); ctl.appendChild(note);
    function toggle(key) { var i = st.ord.indexOf(key); if (i >= 0) st.ord.splice(i, 1); else st.ord.push(key); apply(false); }
    bs.addEventListener("click", function () { toggle("s"); }); bi.addEventListener("click", function () { toggle("i"); });
    function vis() {
      var s = st.ord.indexOf("s") >= 0, i = st.ord.indexOf("i") >= 0, v = { p: 1, ps: 0, pi: 0, psi: 0 };
      if (s && i) { v.psi = 1; if (st.ord[0] === "s") v.ps = 1; else v.pi = 1; } else if (s) v.ps = 1; else if (i) v.pi = 1;
      return v;
    }
    function text() {
      lb.textContent = E.t("x_add"); bs.textContent = E.t("x_s"); bi.textContent = E.t("x_i");
      bs.setAttribute("aria-pressed", String(st.ord.indexOf("s") >= 0)); bi.setAttribute("aria-pressed", String(st.ord.indexOf("i") >= 0));
      note.textContent = E.t("x_note"); gl.setAttribute("aria-label", E.t("x_group"));
      chips.forEach(function (c, i) { c.lastChild.textContent = items[i].g ? A.gname(items[i].g, true) : E.t("pn_all"); c.setAttribute("aria-pressed", String(items[i].k === st.k)); c.firstChild.style.background = A.shade(items[i].g ? items[i].g.ci : 9, 1, th()); });
    }
    function apply(redraw) {
      if (redraw || pn.group() !== st.k) pn.set(st.k, vis()); else pn.setVis(vis());
      if (o.onGroup) o.onGroup(st.k === -1 ? D.ALL : D.by[st.k]);
      text();
    }
    return { enter: function () { apply(true); }, redraw: function () { apply(true); }, state: st, set: function (k, ord) { st.k = k; st.ord = ord || []; apply(true); } };
  };
})();
