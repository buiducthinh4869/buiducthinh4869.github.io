/* QLY802 lecture deck engine. A deck file sets window.DECK and adds figures to FIG.
   Every visible string is {vi:"…", en:"…"}; T() picks the active language. */
(function(){
"use strict";
const D = window.DECK, FIG = window.FIG || {};
/* ---------- language ---------- */
let LANG = (function(){
  const q = new URLSearchParams(location.search).get("lang");
  if (q === "vi" || q === "en") return q;
  try { const s = localStorage.getItem("lang"); if (s === "vi" || s === "en") return s; } catch(e){}
  return "en";
})();
const T = x => x == null ? "" : (typeof x === "string" || typeof x === "number") ? String(x) : (x[LANG] != null ? x[LANG] : (x.en || x.vi || ""));
const F = (v, d = 2) => { const s = Math.abs(v).toFixed(d); let [a, b] = s.split(".");
  a = a.replace(/\B(?=(\d{3})+(?!\d))/g, LANG === "vi" ? "." : ",");
  return (v < 0 ? "−" : "") + a + (b ? (LANG === "vi" ? "," : ".") + b : ""); };
const SG = (v, d = 2) => (v > 0 ? "+" : "") + F(v, d);

/* ---------- svg helpers ---------- */
const NS = "http://www.w3.org/2000/svg";
const el = (tag, at = {}, p) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (p) p.appendChild(e); return e; };
const tx = (p, x, y, s, at = {}) => { const t = el("text", Object.assign({ x, y }, at), p); t.textContent = s; return t; };
const clear = s => { while (s.firstChild) s.removeChild(s.firstChild); };
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const C = () => ({ ac: css("--ac"), acl: css("--ac-l"), ac2: css("--ac2"), ink: "#23272b", ink2: "#43484d", ink3: "#6b6f72",
  grid: "rgba(35,39,43,.1)", ok: "#2f6b4f", no: "#a3392a", paper: "#f7f4ec", soft: "#c9c3b5" });
const h = (tag, cls, html, p) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (p) p.appendChild(e); return e; };
function svgIn(box, vb = "0 0 740 640") { const s = el("svg", { viewBox: vb, preserveAspectRatio: "xMidYMid meet" }); box.appendChild(s); return s; }
function arrowDefs(s, id, col) { const df = el("defs", {}, s); const m = el("marker", { id, viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto" }, df); el("path", { d: "M0 0 L10 5 L0 10z", fill: col }, m); }
function vgrid(s, X, ticks, y1, y2, fmt, fs = 15) { const c = C(); ticks.forEach(v => { el("line", { x1: X(v), x2: X(v), y1, y2, stroke: v === 0 ? "rgba(35,39,43,.5)" : c.grid, "stroke-width": v === 0 ? 2 : 1 }, s); tx(s, X(v), y2 + 24, fmt(v), { "text-anchor": "middle", "font-size": fs, fill: c.ink3 }); }); }
function hgrid(s, Y, ticks, x1, x2, fmt, fs = 15) { const c = C(); ticks.forEach(v => { el("line", { x1, x2, y1: Y(v), y2: Y(v), stroke: v === 0 ? "rgba(35,39,43,.5)" : c.grid, "stroke-width": v === 0 ? 2 : 1 }, s); tx(s, x1 - 10, Y(v) + 5, fmt(v), { "text-anchor": "end", "font-size": fs, fill: c.ink3 }); }); }
const sigOf = (e, s) => { const t = Math.abs(e / s); return t >= 1.96 ? 2 : t >= 1.645 ? 1 : 0; };
function halfDefs(s) { const c = C(); const df = el("defs", {}, s); const lg = el("linearGradient", { id: "halfA", x1: 0, x2: 1, y1: 0, y2: 0 }, df); el("stop", { offset: "50%", "stop-color": c.ac }, lg); el("stop", { offset: "50%", "stop-color": "#fff" }, lg); }

/* Vertical bars. o: {title, items:[{lab, sub, v, col, tip, ghost}], lo, hi, ticks, fmt, y0, y1, x0, x1, valFmt} */
function bars(s, o) {
  const c = C(), x0 = o.x0 || 90, x1 = o.x1 || 720, T0 = o.y0 || 70, B = o.y1 || 460;
  const Y = v => B - (v - o.lo) / (o.hi - o.lo) * (B - T0);
  if (o.title) tx(s, 10, 30, o.title, { "font-size": 20, fill: c.ink, "font-weight": 600 });
  hgrid(s, Y, o.ticks, x0, x1, o.fmt || (v => F(v, 0)));
  const n = o.items.length, gw = (x1 - x0) / n, bw = Math.min(150, gw * .58);
  o.items.forEach((it, i) => {
    const x = x0 + gw * i + gw / 2, y0 = Y(Math.max(o.lo, 0)), yv = Y(it.v);
    const g = el("g", it.tip ? { "data-tip": it.tip } : {}, s);
    el("rect", { x: x - bw / 2, y: Math.min(y0, yv), width: bw, height: Math.max(2, Math.abs(yv - y0)), rx: 6,
      fill: it.ghost ? "none" : (it.col || c.ac), stroke: it.ghost ? (it.col || c.ac) : "none", "stroke-width": 3, "stroke-dasharray": it.ghost ? "9 7" : "",
      class: "fadein", style: `animation-delay:${.15 + i * .12}s` }, g);
    tx(g, x, it.v >= 0 ? yv - 12 : yv + 28, (o.valFmt || (v => F(v, 2)))(it.v), { "text-anchor": "middle", "font-size": 22, "font-weight": 700, fill: c.ink });
    tx(g, x, B + 34, it.lab, { "text-anchor": "middle", "font-size": 17.5, "font-weight": 600, fill: c.ink });
    if (it.sub) tx(g, x, B + 56, it.sub, { "text-anchor": "middle", "font-size": 14.5, fill: c.ink3 });
  });
  return { Y };
}
/* Horizontal bars. o: {title, items:[{lab, v, col, tip, note}], lo, hi, ticks, fmt, L, R, T, rh} */
function hbars(s, o) {
  const c = C(), L = o.L || 280, R = o.R || 700, T0 = o.T || 70, rh = o.rh || 46;
  const X = v => L + (v - o.lo) / (o.hi - o.lo) * (R - L), Bt = T0 + o.items.length * rh;
  if (o.title) tx(s, 10, 30, o.title, { "font-size": 20, fill: c.ink, "font-weight": 600 });
  vgrid(s, X, o.ticks, T0 - 8, Bt, o.fmt || (v => F(v, 0)));
  if (o.ref != null) el("line", { x1: X(o.ref), x2: X(o.ref), y1: T0 - 8, y2: Bt, stroke: c.ac, "stroke-width": 2, "stroke-dasharray": "6 6" }, s);
  o.items.forEach((it, i) => {
    const y = T0 + i * rh + rh / 2, g = el("g", it.tip ? { "data-tip": it.tip } : {}, s);
    el("rect", { x: 0, y: y - rh / 2, width: R + 30, height: rh, fill: i % 2 ? "rgba(35,39,43,.03)" : "transparent" }, g);
    tx(g, L - 14, y + 6, it.lab, { "text-anchor": "end", "font-size": o.fs || 17, fill: c.ink, "font-weight": it.bold ? 700 : 400 });
    const a = X(Math.max(o.lo, Math.min(0, it.v))), b = X(Math.max(0, it.v));
    el("rect", { x: Math.min(X(0), X(it.v)), y: y - 13, width: Math.max(2, Math.abs(X(it.v) - X(0))), height: 26, rx: 4, fill: it.col || c.ac, class: "growx", style: `animation-delay:${.1 + i * .05}s` }, g);
    tx(g, (it.v >= 0 ? X(it.v) + 8 : X(it.v) + 8), y + 6, (o.valFmt || (v => F(v, 2)))(it.v), { "text-anchor": "start", "font-size": 16, "font-weight": 700, fill: it.v >= 0 ? c.ink : "#fff" });
  });
  return { X, Bt };
}
/* Coefficient plot. rows: [label, est, se, tipExtra, colour] */
function forest(s, rows, o) {
  const c = C(), L = o.L || 320, R = o.R || 700, T0 = o.T || 64, rh = o.rh || 34, X = v => L + (v - o.lo) / (o.hi - o.lo) * (R - L), B = T0 + rows.length * rh;
  halfDefs(s);
  vgrid(s, X, o.ticks, T0 - 10, B, o.fmt || (v => F(v, 1)));
  if (o.ref != null) el("line", { x1: X(o.ref), x2: X(o.ref), y1: T0 - 10, y2: B, stroke: c.ac, "stroke-width": 2, "stroke-dasharray": "6 6" }, s);
  rows.forEach((r, i) => {
    const y = T0 + i * rh + rh / 2, col = r[4] || c.ac, sig = r[2] ? sigOf(r[1], r[2]) : 2;
    const g = el("g", { "data-tip": `<div class='tt'>${r[0]}</div>${T({ vi: "Hệ số", en: "Estimate" })} <b>${F(r[1], 3)}</b>${r[2] ? ` (${T({ vi: "sai số chuẩn", en: "s.e." })} ${F(r[2], 3)})` : ""}${r[3] ? "<br>" + r[3] : ""}` }, s);
    el("rect", { x: 0, y: y - rh / 2, width: R + 30, height: rh, fill: i % 2 ? "rgba(35,39,43,.03)" : "transparent" }, g);
    tx(g, L - 14, y + 6, r[0], { "text-anchor": "end", "font-size": o.fs || 16.5, fill: sig ? c.ink : c.ink3, "font-weight": sig === 2 ? 600 : 400 });
    if (r[2]) { const a = Math.max(o.lo, r[1] - 1.96 * r[2]), b = Math.min(o.hi, r[1] + 1.96 * r[2]);
      el("line", { x1: X(a), x2: X(b), y1: y, y2: y, stroke: col, "stroke-width": 4, "stroke-linecap": "round", opacity: sig ? 1 : .5, class: "growx", style: `animation-delay:${.1 + i * .04}s` }, g); }
    el("circle", { cx: X(Math.max(o.lo, Math.min(o.hi, r[1]))), cy: y, r: 8, fill: sig === 2 ? col : sig === 1 ? "url(#halfA)" : "#fff", stroke: col, "stroke-width": 3 }, g);
  });
  return { X, B };
}
function seg(box, items, on, init, cls = "") {
  const sg = h("div", "seg ix " + cls, null, box);
  items.forEach(([k, lab]) => { const b = h("button", k === init ? "on" : "", T(lab), sg); b.onclick = e => { e.stopPropagation(); sg.querySelectorAll("button").forEach(x => x.classList.remove("on")); b.classList.add("on"); on(k); }; });
  return sg;
}
window.H = { T, F, SG, el, tx, clear, C, h, svgIn, arrowDefs, vgrid, hgrid, bars, hbars, forest, seg, sigOf, halfDefs, get lang() { return LANG; } };

if (window.FIGINIT) window.FIGINIT();
/* ---------- stage ---------- */
document.documentElement.style.setProperty("--ac", D.accent);
document.documentElement.style.setProperty("--ac-l", D.accentL);
document.documentElement.style.setProperty("--ac-xl", D.accentXL);
document.documentElement.style.setProperty("--ac2", D.accent2);
const stage = document.getElementById("stage");
function fit() { const s = Math.min(innerWidth / 1600, innerHeight / 900); stage.style.transform = `translate(-50%,-50%) scale(${s})`; }
fit(); addEventListener("resize", fit);
const SKY = { paper: "radial-gradient(120% 90% at 30% 10%,#faf8f1 0%,#f4f0e5 55%,#ebe5d5 100%)", paper2: "radial-gradient(120% 90% at 70% 0%,#f8f5ec 0%,#f0ebde 60%,#e6dfcc 100%)",
  dark: "radial-gradient(110% 90% at 25% 15%,#2c353d 0%,#1d2328 55%,#13171a 100%)" };
let skyTop = "A";
function setSky(n) { const a = document.getElementById("skyA"), b = document.getElementById("skyB"), nx = skyTop === "A" ? b : a, cu = skyTop === "A" ? a : b;
  nx.style.background = SKY[n]; nx.style.opacity = 1; cu.style.opacity = 0; skyTop = skyTop === "A" ? "B" : "A"; document.body.classList.toggle("night", n === "dark"); }
const tip = document.getElementById("tip");
document.addEventListener("mousemove", e => { const t = e.target.closest && e.target.closest("[data-tip]");
  if (t && t.closest(".scene.active")) { tip.innerHTML = t.dataset.tip; tip.classList.add("show"); let x = e.clientX + 18, y = e.clientY + 18;
    if (x + tip.offsetWidth > innerWidth - 12) x = e.clientX - tip.offsetWidth - 18; if (y + tip.offsetHeight > innerHeight - 12) y = e.clientY - tip.offsetHeight - 18;
    tip.style.left = x + "px"; tip.style.top = y + "px"; } else tip.classList.remove("show"); });

/* ---------- slide renderers ---------- */
const pts = (arr, cls = "", d = 3) => arr && arr.length ? `<ul class="pts ${cls} rv d${d}">${arr.map(p => `<li>${T(p)}</li>`).join("")}</ul>` : "";
const head = (s, d = 1) => `${s.kick ? `<div class="kick rv d${d}">${T(s.kick)}</div>` : ""}${s.h ? `<h2 class="rv d${d + 1}" ${s.hs ? `style="font-size:${s.hs}px"` : ""}>${T(s.h)}</h2>` : ""}`;
const srcLine = s => s.src ? `<div class="src">${T(s.src)}</div>` : "";
function cellHTML(c) { if (c == null) return ""; if (typeof c === "object" && !Array.isArray(c) && (c.vi != null || c.en != null)) return T(c); return String(c); }
function tableHTML(s, cls = "") {
  return `<table class="t ${s.tcls || ""} ${cls}">${s.cols ? `<tr>${s.cols.map(c => `<th>${T(c)}</th>`).join("")}</tr>` : ""}${s.rows.map((r, i) =>
    `<tr class="${(s.hl || []).includes(i) ? "hl" : ""}">${r.map((c, j) => `<td class="${(s.numCols || []).includes(j) ? "num" : ""}">${cellHTML(c)}</td>`).join("")}</tr>`).join("")}</table>`;
}
const R = {
  title(s) { return `<div class="L" style="top:150px">
      <div class="chip rv d1">QLY802 · ${T({ vi: "Đánh giá tác động chính sách định lượng", en: "Quantitative Policy Impact Evaluation" })}</div>
      <div style="display:flex;gap:56px;align-items:flex-end;margin-top:38px"><div class="title-num rv d2">${String(D.n).padStart(2, "0")}</div>
      <div><div class="kick rv d2">${T({ vi: "Buổi", en: "Session" })} ${D.n}</div><h1 class="rv d3" style="margin-top:14px;max-width:1000px">${T(D.title)}</h1></div></div>
      <p class="lead rv d4" style="margin-top:40px;max-width:1080px">${T(D.lead)}</p>
      <div class="meta rv d5" style="margin-top:34px">${T({ vi: "TS. Đỗ Ngọc Kiên (giảng viên) · Bùi Đức Thịnh (trợ giảng) · Trường Kinh tế và Quản lý công, Trường Đại học Ngoại thương", en: "Dr. Do Ngoc Kien (lecturer) · Bui Duc Thinh (teaching assistant) · College of Economics and Public Management, Foreign Trade University" })}</div>
      <div class="meta rv d5" style="font-size:16px">${T({ vi: "Bản rút gọn từ slide bài giảng gốc. Bấm, dùng phím ← → hoặc F để toàn màn hình.", en: "Condensed from the original lecture slides. Click, use ← → or press F for full screen." })}</div></div>`; },
  sec(s) { return `<div class="L" style="top:300px"><div class="kick rv d1">${T(s.kick)}</div><h1 class="rv d2" style="margin-top:20px;font-size:76px;max-width:1200px">${T(s.h)}</h1>${s.lead ? `<p class="lead rv d3" style="margin-top:26px;max-width:1050px">${T(s.lead)}</p>` : ""}</div>`; },
  text(s) {
    if (!s.fig && !s.table) return `<div class="L">${head(s)}${s.lead ? `<p class="lead rv d3" style="margin-top:18px">${T(s.lead)}</p>` : ""}${pts(s.pts, s.small ? "sm" : "")}${s.note ? `<div class="note rv d4">${T(s.note)}</div>` : ""}</div>${srcLine(s)}`;
    const right = s.fig ? `<div class="card colR rv d3" data-fig="${s.fig}"></div>` : `<div class="colR rv d3" style="padding:0;height:auto">${tableHTML(s, "sm")}</div>`;
    return `<div class="colL">${head(s)}${s.lead ? `<p class="lead rv d3" style="margin-top:16px;font-size:22px">${T(s.lead)}</p>` : ""}${pts(s.pts, "sm")}${s.note ? `<div class="note rv d4" style="font-size:18.5px">${T(s.note)}</div>` : ""}<div class="msg rv d4" data-msg></div></div>${right}${srcLine(s)}`; },
  table(s) { return `<div class="L">${head(s)}<div class="rv d3">${tableHTML(s)}</div>${pts(s.pts, "sm", 4)}${s.note ? `<div class="note rv d4">${T(s.note)}</div>` : ""}</div>${srcLine(s)}`; },
  fig(s) { return `<div class="L">${head(s)}</div><div class="card rv d3" data-fig="${s.fig}" style="position:absolute;left:120px;top:${s.top || 250}px;width:1360px;height:${s.hgt || 560}px;padding:16px"></div>${srcLine(s)}`; },
  poll(s) { return `<div class="colL" style="width:640px">${head(s)}<p class="lead rv d3" style="margin-top:18px;font-size:22px">${T(s.q)}</p>
      <button class="btn ix rv d5" data-reveal>${T({ vi: "Xem đáp án", en: "Show the answer" })}</button></div>
      <div style="position:absolute;left:820px;top:120px;width:660px"><div class="opts rv d3" data-ans="${s.ans}">${s.opts.map(o => `<div class="opt ix" data-k="${o[0]}"><span class="k">${o[0]}</span><span>${T(o[1])}</span></div>`).join("")}</div>
      <div class="reveal" data-revtxt style="display:none">${T(s.reveal)}</div></div>`; },
  code(s) { return `<div class="L">${head(s)}</div><pre class="code rv d3" style="position:absolute;left:120px;top:230px;width:${s.cw || 880}px">${s.code}</pre>
      <div style="position:absolute;left:${120 + (s.cw || 880) + 34}px;top:230px;width:${1360 - (s.cw || 880) - 34}px">${pts(s.pts, "sm")}</div>${srcLine(s)}`; },
  take(s) { return `<div class="L" style="top:110px">${head(s)}<ol class="tk rv d3">${s.items.map(i => `<li>${T(i)}</li>`).join("")}</ol></div>`; },
  end(s) { return `<div class="L" style="top:240px"><div class="kick rv d1">${T(s.kick)}</div><h1 class="rv d2" style="margin-top:22px;font-size:60px;line-height:1.2;max-width:1200px">${T(s.h)}</h1>${s.lead ? `<p class="lead rv d3" style="margin-top:28px;max-width:1080px">${T(s.lead)}</p>` : ""}
      ${s.links ? `<div class="rv d4" style="margin-top:36px;display:flex;gap:14px;flex-wrap:wrap">${s.links.map(l => `<a class="btn ix" style="text-decoration:none;background:var(--ac2);color:#1d2328" href="${T(l[0])}">${T(l[1])}</a>`).join("")}</div>` : ""}</div>`; }
};

/* ---------- build ---------- */
const scenes = [];
let cur = -1;
function build() {
  clear(stage); scenes.length = 0;
  document.documentElement.lang = LANG;
  document.title = `${T({ vi: "Buổi", en: "Session" })} ${D.n} · ${T(D.title)} · QLY802`;
  D.slides.forEach((s, i) => {
    const sc = h("section", "scene" + (s.dark ? " dark" : ""), R[s.type](s), stage);
    sc.dataset.sky = s.dark ? "dark" : (s.sky || (i % 2 ? "paper2" : "paper"));
    sc.dataset.chap = T(s.chap || "");
    sc._s = s; scenes.push(sc);
    const rb = sc.querySelector("[data-reveal]");
    if (rb) { const opts = sc.querySelector(".opts"), rt = sc.querySelector("[data-revtxt]");
      sc.querySelectorAll(".opt").forEach(o => o.onclick = e => { e.stopPropagation(); sc.querySelectorAll(".opt").forEach(x => x.classList.remove("pick")); o.classList.add("pick"); });
      rb.onclick = e => { e.stopPropagation(); const on = !opts.classList.contains("shown"); opts.classList.toggle("shown", on);
        sc.querySelectorAll(".opt").forEach(o => o.classList.toggle("right", o.dataset.k === opts.dataset.ans)); rt.style.display = on ? "" : "none";
        rb.textContent = on ? T({ vi: "Ẩn đáp án", en: "Hide the answer" }) : T({ vi: "Xem đáp án", en: "Show the answer" }); }; }
  });
  const nav = document.getElementById("nav"); clear(nav);
  scenes.forEach((sc, i) => { const b = h("button", "", null, nav); b.title = sc.dataset.chap || ""; b.onclick = e => { e.stopPropagation(); go(i, true); }; });
  document.querySelectorAll("#lang button").forEach(b => b.classList.toggle("on", b.dataset.l === LANG));
  document.getElementById("hint").textContent = T({ vi: "Bấm · ← → · F toàn màn hình", en: "Click · ← → · F full screen" });
  const bk = document.getElementById("back"); bk.textContent = T({ vi: "← Trang Giảng dạy", en: "← Teaching page" });
}
function mountFig(sc) {
  sc.querySelectorAll("[data-fig]").forEach(box => { clear(box); const f = FIG[box.dataset.fig];
    if (f) try { f(box, sc, sc._s.args || {}); } catch (err) { console.error(err); } });
}
function go(i, force) {
  if (i < 0 || i >= scenes.length || (i === cur && !force)) return;
  if (cur >= 0 && scenes[cur]) scenes[cur].classList.remove("active");
  cur = i; const sc = scenes[i]; sc.classList.add("active"); setSky(sc.dataset.sky);
  document.querySelector("#hud .s").textContent = sc.dataset.chap;
  document.getElementById("pg").textContent = `${i + 1} / ${scenes.length}`;
  [...document.getElementById("nav").children].forEach((b, j) => b.classList.toggle("on", j === i));
  const op = sc.querySelector(".opts"); if (op) { op.classList.remove("shown"); sc.querySelectorAll(".opt").forEach(o => o.classList.remove("pick", "right")); const rt = sc.querySelector("[data-revtxt]"); if (rt) rt.style.display = "none"; const rb = sc.querySelector("[data-reveal]"); if (rb) rb.textContent = T({ vi: "Xem đáp án", en: "Show the answer" }); }
  mountFig(sc); tip.classList.remove("show");
  history.replaceState(null, "", `?lang=${LANG}#${i + 1}`);
}
function setLang(l) { if (l === LANG) return; LANG = l; try { localStorage.setItem("lang", l); } catch (e) {} const k = cur; build(); cur = -1; go(k, true); }
document.querySelectorAll("#lang button").forEach(b => b.onclick = e => { e.stopPropagation(); setLang(b.dataset.l); });
document.querySelector("#hud .c").textContent = `QLY802 · ${String(D.n).padStart(2, "0")}`;
document.addEventListener("click", e => { if (e.target.closest(".ix,#nav,button,a,input,label,[data-tip],#lang")) return; go(cur + 1); });
document.addEventListener("contextmenu", e => { e.preventDefault(); go(cur - 1); });
document.addEventListener("keydown", e => {
  if (e.target.closest && e.target.closest("input")) return;
  if (["ArrowRight", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); go(cur + 1); }
  if (["ArrowLeft", "PageUp", "Backspace"].includes(e.key)) { e.preventDefault(); go(cur - 1); }
  if (e.key === "f" || e.key === "F") { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); } catch (err) {} }
  if (e.key === "l" || e.key === "L") setLang(LANG === "vi" ? "en" : "vi");
  if (e.key === "Home") go(0); if (e.key === "End") go(scenes.length - 1);
});
build();
go(Math.max(0, Math.min(scenes.length - 1, (parseInt(location.hash.slice(1)) || 1) - 1)), true);
})();
