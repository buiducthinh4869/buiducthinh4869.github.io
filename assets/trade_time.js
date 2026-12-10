/* Trade atlas: the shared time bar, a copy of carbon_time.js (version 1.2) on window.TA (TA.add, TA.t, TA.el, TA.hs, TA.onLang, TA.warn); TA.hs reads and writes nothing on the research teaser. One per figure that moves in time.
   [Play] [‹] 2015 [›]  ══●━━━━━━●══  From 2005 to 2022  [All] [2005–] [Last 10 yrs]
   - the year shown (y) steps by exactly one year (‹ ›, or ← → while the bar has focus);
   - a from-to range (a, b) with two handles; Play runs y from a to b, about 700 ms a year, then stops;
   - the bar spans only the figure's own data years (min, max); setBounds() narrows or widens it and clamps y, a, b;
   - discrete years (OECD: 2018, 2021, 2023) give year buttons instead of a range;
   - state in the hash, only when not the default (#map=2015 or #map=2015,2000,2020).
   Usage: var tb = TA.timebar(fig, {id, min, max, onChange: function (st, why) {...}}); tb.st = {y, a, b, min, max}. */
(function () {
  "use strict";
  var C = window.TA;
  if (!C) return;
  C.add({
    tb_play: "Play", tb_pause: "Pause", tb_back: "One year back", tb_on: "One year on", tb_year: "Year shown",
    tb_from: "From", tb_to: "to", tb_fromh: "First year of the range", tb_toh: "Last year of the range",
    tb_all: "All years", tb_last10: "Last 10 years", tb_since: "{y}–", tb_range: "Years", tb_rangel: "From {a} to {b}"
  }, {
    tb_play: "Chạy", tb_pause: "Dừng", tb_back: "Lùi một năm", tb_on: "Tiến một năm", tb_year: "Năm đang xem",
    tb_from: "Từ", tb_to: "đến", tb_fromh: "Năm đầu của khoảng", tb_toh: "Năm cuối của khoảng",
    tb_all: "Mọi năm", tb_last10: "10 năm gần nhất", tb_since: "{y}–", tb_range: "Khoảng năm", tb_rangel: "Từ {a} đến {b}"
  });
  var STEP_MS = 700;

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  C.timebar = function (fig, o) {
    fig._tb = fig._tb || {};
    var old = fig._tb[o.id];
    if (old) { old.onChange = o.onChange; return old; }
    var slot = fig.querySelector('[data-time="' + o.id + '"]') || fig.querySelector("[data-time]");
    var api = { onChange: o.onChange, st: { min: o.min, max: o.max, y: o.max, a: o.min, b: o.max }, years: o.years || null, step: o.step || STEP_MS };
    fig._tb[o.id] = api;
    var st = api.st;
    // state from the hash
    var h = C.hs.get(o.id);
    if (h) {
      var q = h.split(",").map(function (v) { return Math.round(Number(v)); });
      if (q[0]) st.y = q[0];
      if (q.length === 3 && q[1] && q[2]) { st.a = Math.min(q[1], q[2]); st.b = Math.max(q[1], q[2]); }
    }
    if (o.y != null && !h) st.y = o.y;
    fix();

    var box = C.el("div", "cp-time se-text");
    box.setAttribute("role", "group");
    slot.appendChild(box);
    var row = C.el("div", "cp-t-row"); box.appendChild(row);
    var note = C.el("p", "cp-t-note"); box.appendChild(note);
    var play = null, back, on, yout, track, hA, hB, cur, sel, rlab, pre, ticks, labs, seg;

    if (!api.years) {
      play = C.el("button", "se-btn cp-t-play"); play.type = "button";
      row.appendChild(play);
    }
    var stepBox = C.el("span", "cp-t-step");
    back = C.el("button", "se-btn ao-step", "‹"); back.type = "button";
    on = C.el("button", "se-btn ao-step", "›"); on.type = "button";
    yout = C.el("output", "cp-t-y");
    yout.setAttribute("aria-live", "polite");
    stepBox.appendChild(back); stepBox.appendChild(yout); stepBox.appendChild(on);
    row.appendChild(stepBox);

    if (api.years) {
      seg = C.el("span", "se-seg cp-t-seg"); seg.setAttribute("role", "group");
      api.years.forEach(function (y) {
        var b = C.el("button", null, String(y)); b.type = "button"; b.setAttribute("data-y", y);
        b.addEventListener("click", function () { set({ y: y }, "y"); });
        seg.appendChild(b);
      });
      row.appendChild(seg);
    } else {
      track = C.el("div", "cp-t-track");
      var rail = C.el("div", "cp-t-rail"); track.appendChild(rail);
      sel = C.el("div", "cp-t-sel"); track.appendChild(sel);
      ticks = C.el("div", "cp-t-ticks"); track.appendChild(ticks);
      labs = C.el("div", "cp-t-labs"); track.appendChild(labs);
      cur = C.el("div", "cp-t-cur"); cur.tabIndex = 0; cur.setAttribute("role", "slider"); track.appendChild(cur);
      hA = C.el("div", "cp-t-h cp-t-ha"); hA.tabIndex = 0; hA.setAttribute("role", "slider"); track.appendChild(hA);
      hB = C.el("div", "cp-t-h cp-t-hb"); hB.tabIndex = 0; hB.setAttribute("role", "slider"); track.appendChild(hB);
      row.appendChild(track);
      rlab = C.el("span", "cp-t-rlab"); row.appendChild(rlab);
      pre = C.el("span", "se-seg cp-t-pre"); pre.setAttribute("role", "group"); row.appendChild(pre);
    }

    // ------------------------------------------------------------------ state
    function fix() {
      st.b = clamp(st.b, st.min, st.max); st.a = clamp(st.a, st.min, st.b);
      if (api.years) { if (api.years.indexOf(st.y) < 0) st.y = api.years[api.years.length - 1]; }
      else st.y = clamp(st.y, st.a, st.b);
    }
    function set(p, why) {
      var o0 = st.y + "," + st.a + "," + st.b;
      for (var k in p) st[k] = p[k];
      if (p.y != null && !api.years && (st.y < st.a || st.y > st.b)) { st.a = Math.min(st.a, st.y); st.b = Math.max(st.b, st.y); }
      fix();
      if (st.y + "," + st.a + "," + st.b === o0 && why !== "bounds") return;
      paint();
      writeHash();
      if (api.onChange) { try { api.onChange(st, why); } catch (e) { C.warn(e); } }
    }
    api.set = set;
    function writeHash() {
      var full = st.a === st.min && st.b === st.max;
      var def = st.y === (o.y != null ? o.y : st.max) && full;
      C.hs.set(o.id, def ? null : (full ? String(st.y) : st.y + "," + st.a + "," + st.b));
    }
    var keep = null;   // the range and year before bounds narrowed, restored when they widen again
    api.setBounds = function (min, max, msg) {
      note.textContent = msg || "";
      if (min === st.min && max === st.max) return;
      var wasFull = st.a === st.min && st.b === st.max;
      if (keep && min <= keep.a && max >= keep.b) { st.min = min; st.max = max; st.a = keep.a; st.b = keep.b; st.y = keep.y; keep = null; build(); set({}, "bounds"); return; }
      if (!keep && (min > st.a || max < st.b)) keep = { a: st.a, b: st.b, y: st.y };
      st.min = min; st.max = max;
      if (wasFull) { st.a = min; st.b = max; }
      build();
      set({}, "bounds");
    };

    // ------------------------------------------------------------------ play
    var timer = null;
    function stop() { if (timer) { clearInterval(timer); timer = null; } label(); }
    api.stop = stop;
    // milliseconds a year stays on screen during Play; changeable mid-run
    api.setStep = function (ms) { api.step = ms; if (timer) { clearInterval(timer); timer = setInterval(tick, ms); } };
    function tick() {
      if (st.y >= st.b) { stop(); return; }
      set({ y: st.y + 1 }, "play");
      if (st.y >= st.b) stop();
    }
    if (play) play.addEventListener("click", function () {
      if (timer) { stop(); return; }
      if (st.y >= st.b || st.y < st.a) set({ y: st.a }, "play");
      timer = setInterval(tick, api.step);
      label();
    });
    function label() {
      if (!play) return;
      play.textContent = ""; play.appendChild(C.el("span", "cp-t-pi", timer ? "❚❚ " : "▶ ")); play.appendChild(C.el("span", "cp-t-pl", C.t(timer ? "tb_pause" : "tb_play")));
      play.setAttribute("aria-label", C.t(timer ? "tb_pause" : "tb_play"));
      play.setAttribute("aria-pressed", String(!!timer));
    }

    function step(d) {
      stop();
      if (api.years) { var i = api.years.indexOf(st.y) + d; if (i >= 0 && i < api.years.length) set({ y: api.years[i] }, "y"); return; }
      set({ y: clamp(st.y + d, st.min, st.max) }, "y");
    }
    back.addEventListener("click", function () { step(-1); });
    on.addEventListener("click", function () { step(1); });
    box.addEventListener("keydown", function (ev) {
      if (ev.target === hA || ev.target === hB) return;
      if (ev.target.tagName === "BUTTON" && (ev.key === "Enter" || ev.key === " ")) return;
      if (ev.key === "ArrowLeft" || ev.key === "ArrowDown") { ev.preventDefault(); step(-1); }
      else if (ev.key === "ArrowRight" || ev.key === "ArrowUp") { ev.preventDefault(); step(1); }
      else if (ev.key === "Home" && ev.target === cur) { ev.preventDefault(); stop(); set({ y: st.a }, "y"); }
      else if (ev.key === "End" && ev.target === cur) { ev.preventDefault(); stop(); set({ y: st.b }, "y"); }
    });

    // ------------------------------------------------------------------ the range track
    function pos(y) { return st.max === st.min ? 50 : 100 * (y - st.min) / (st.max - st.min); }
    function yearAt(clientX) {
      var r = track.getBoundingClientRect();
      var f = clamp((clientX - r.left) / Math.max(1, r.width), 0, 1);
      return Math.round(st.min + f * (st.max - st.min));
    }
    function build() {
      if (!track) return;
      ticks.textContent = ""; labs.textContent = "";
      var n = st.max - st.min, every = n > 30 ? 10 : 5;
      if (track.clientWidth && track.clientWidth < 260 && n > 12) every = 10;
      for (var y = st.min; y <= st.max; y++) {
        var t = C.el("span", y % 5 === 0 ? "cp-t-tk cp-t-tk5" : "cp-t-tk"); t.style.left = pos(y) + "%"; ticks.appendChild(t);
        if (y % every === 0 || y === st.min || y === st.max) {
          var near = (y !== st.min && y !== st.max) && (Math.abs(y - st.min) < every * 0.6 || Math.abs(st.max - y) < every * 0.6);
          if (near) continue;
          var l = C.el("span", "cp-t-lb", String(y)); l.style.left = pos(y) + "%";
          if (y === st.min) l.classList.add("cp-t-lb0");
          if (y === st.max) l.classList.add("cp-t-lb1");
          labs.appendChild(l);
        }
      }
      // presets: only those that fit the bounds
      pre.textContent = "";
      var P = [["all", C.t("tb_all"), st.min, st.max]];
      if (o.since && o.since > st.min && o.since < st.max) P.push(["since", C.t("tb_since", { y: o.since }), o.since, st.max]);
      if (st.max - 9 > st.min) P.push(["l10", C.t("tb_last10"), st.max - 9, st.max]);
      P.forEach(function (p) {
        var b = C.el("button", null, p[1]); b.type = "button"; b.setAttribute("data-a", p[2]); b.setAttribute("data-b", p[3]);
        b.addEventListener("click", function () { stop(); set({ a: p[2], b: p[3], y: clamp(st.y, p[2], p[3]) }, "range"); });
        pre.appendChild(b);
      });
    }
    function drag(handle, which) {
      handle.addEventListener("pointerdown", function (ev) {
        ev.preventDefault(); ev.stopPropagation(); stop();
        handle.setPointerCapture(ev.pointerId); handle.focus({ preventScroll: true });
        function mv(e) {
          var y = yearAt(e.clientX);
          if (which === "a") set({ a: Math.min(y, st.b), y: Math.max(st.y, Math.min(y, st.b)) }, "range");
          else if (which === "b") set({ b: Math.max(y, st.a), y: Math.min(st.y, Math.max(y, st.a)) }, "range");
          else set({ y: y }, "y");
        }
        function up() { handle.removeEventListener("pointermove", mv); handle.removeEventListener("pointerup", up); handle.removeEventListener("pointercancel", up); }
        handle.addEventListener("pointermove", mv); handle.addEventListener("pointerup", up); handle.addEventListener("pointercancel", up);
      });
      handle.addEventListener("keydown", function (ev) {
        var d = ev.key === "ArrowLeft" || ev.key === "ArrowDown" ? -1 : ev.key === "ArrowRight" || ev.key === "ArrowUp" ? 1 : 0;
        if (!d && ev.key !== "Home" && ev.key !== "End") return;
        ev.preventDefault(); stop();
        if (which === "a") {
          var a = ev.key === "Home" ? st.min : ev.key === "End" ? st.b : clamp(st.a + d, st.min, st.b);
          set({ a: a, y: Math.max(st.y, a) }, "range");
        } else if (which === "b") {
          var b = ev.key === "Home" ? st.a : ev.key === "End" ? st.max : clamp(st.b + d, st.a, st.max);
          set({ b: b, y: Math.min(st.y, b) }, "range");
        }
      });
    }
    if (track) {
      drag(hA, "a"); drag(hB, "b"); drag(cur, "y");
      track.addEventListener("pointerdown", function (ev) {
        if (ev.target === hA || ev.target === hB || ev.target === cur) return;
        stop(); set({ y: yearAt(ev.clientX) }, "y");
        cur.focus({ preventScroll: true });
      });
    }

    // ------------------------------------------------------------------ paint
    function paint() {
      yout.textContent = String(st.y);
      back.disabled = api.years ? st.y === api.years[0] : st.y <= st.min;
      on.disabled = api.years ? st.y === api.years[api.years.length - 1] : st.y >= st.max;
      back.setAttribute("aria-label", C.t("tb_back")); on.setAttribute("aria-label", C.t("tb_on"));
      box.setAttribute("aria-label", C.t("tb_year"));
      if (seg) seg.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(+b.getAttribute("data-y") === st.y)); });
      if (!track) return;
      hA.style.left = pos(st.a) + "%"; hB.style.left = pos(st.b) + "%"; cur.style.left = pos(st.y) + "%";
      sel.style.left = pos(st.a) + "%"; sel.style.width = (pos(st.b) - pos(st.a)) + "%";
      [[hA, "tb_fromh", st.a, st.min, st.b], [hB, "tb_toh", st.b, st.a, st.max], [cur, "tb_year", st.y, st.min, st.max]].forEach(function (q) {
        q[0].setAttribute("aria-label", C.t(q[1])); q[0].setAttribute("aria-valuenow", q[2]);
        q[0].setAttribute("aria-valuemin", q[3]); q[0].setAttribute("aria-valuemax", q[4]);
      });
      rlab.textContent = C.t("tb_rangel", { a: st.a, b: st.b });
      pre.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(+b.getAttribute("data-a") === st.a && +b.getAttribute("data-b") === st.b));
      });
    }
    function relabel() { build(); paint(); label(); }
    C.onLang(relabel);
    var rw;
    window.addEventListener("resize", function () { clearTimeout(rw); rw = setTimeout(function () { build(); paint(); }, 150); });
    if (o.note) note.textContent = o.note;
    build(); paint(); label();
    return api;
  };
})();
