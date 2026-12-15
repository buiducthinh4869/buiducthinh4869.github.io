/* E-commerce atlas, chapter "Tiki and Lazada": colours of the 3D hero in both themes (VN.PAL). One hue per search term
   (33, evenly spaced round the OKLCH wheel in median-price order, lightness alternating between neighbours so that
   rows that touch differ in lightness as well as in hue), the discount-depth ramp, the Tiki seller-type and origin
   sets, and the stage tokens (background, grid, ink). Validated with the dataviz validator for each theme
   (adjacent pairs; the 33 rows are also labelled; see PROGRESS_E_vn.md). Loads in the browser and in node. */
(function () {
  "use strict";
  var root = typeof window !== "undefined" ? window : global;
  var V = root.VN = root.VN || {};
  function lin(c) { return c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055; }
  function rgbOf(L, C, h) {   // OKLCH -> linear sRGB triple (may be out of gamut)
    var a = C * Math.cos(h * Math.PI / 180), b = C * Math.sin(h * Math.PI / 180);
    var l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3), m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3), s = Math.pow(L - 0.0894841775 * a - 1.2914855480 * b, 3);
    return [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s];
  }
  function hex2(v) { return ("0" + Math.round(Math.max(0, Math.min(1, lin(v))) * 255).toString(16)).slice(-2); }
  function ok(r) { return r[0] >= -0.0005 && r[0] <= 1.0005 && r[1] >= -0.0005 && r[1] <= 1.0005 && r[2] >= -0.0005 && r[2] <= 1.0005; }
  V.oklch = function (L, C, h) {   // "#rrggbb"; chroma is reduced until the colour is inside sRGB
    var r = rgbOf(L, C, h), c = C;
    while (!ok(r) && c > 0) { c -= 0.002; r = rgbOf(L, Math.max(0, c), h); }
    return "#" + hex2(r[0]) + hex2(r[1]) + hex2(r[2]);
  };
  function rgb(x) { return [parseInt(x.slice(1, 3), 16), parseInt(x.slice(3, 5), 16), parseInt(x.slice(5, 7), 16)]; }
  V.mix = function (a, b, t) {   // a toward b by t, hex strings
    var p = rgb(a), q = rgb(b);
    return "#" + [0, 1, 2].map(function (i) { return ("0" + Math.round(p[i] + (q[i] - p[i]) * t).toString(16)).slice(-2); }).join("");
  };
  var TH = {
    light: { bg: "#faf9f5", ink: "#23272b", muted: "#5d6266", rule: "#e1dccf", axis: "#a39d8f", floor: "#f3f0e8", halo: "rgba(250,249,245,0.94)",
      even: 0.46, odd: 0.62, hi: 0.70, fillT: 0.30, paleT: 0.13,
      ramp: ["#cfc9ba", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"],                 // none, then <10, 10-25, 25-50, 50%+ (blue steps 300, 450, 600, 700)
      kind: ["#b3ada0", "#257de0", "#e76624"],                                        // other, official, trusted
      org: ["#257de0", "#e76624", "#6a4ce2", "#008a17", "#e24d8b", "#b3ada0"] },      // Vietnam, China, Korea, Japan, other country, not shown (grey = context, outside the validated set)
    dark: { bg: "#0b1620", ink: "#f4f1e8", muted: "#9fb0bd", rule: "#22323f", axis: "#5b6b78", floor: "#0f1d29", halo: "rgba(11,22,32,0.92)",
      even: 0.55, odd: 0.69, hi: 0.70, fillT: 0.62, paleT: 0.4, lift: 0.22,   // brighter ridges on the dark stage (Thinh, 2026-12-16)
     
      ramp: ["#3a4a57", "#1757ac", "#257de0", "#6aabf1", "#b6d5f8"],                 // deeper = lighter on the dark stage
      kind: ["#6f7d88", "#338ced", "#e76624"],
      org: ["#338ced", "#e76624", "#9887ef", "#0aac23", "#e24d8b", "#6f7d88"] }
  };
  V.TH = TH;
  function maxC(L, h) {   // largest chroma inside sRGB at (L, h)
    var lo = 0, hi = 0.3, m;
    for (var i = 0; i < 14; i++) { m = (lo + hi) / 2; if (ok(rgbOf(L, m, h))) lo = m; else hi = m; }
    return lo;
  }
  // Colour of rank r (0 = cheapest median) = [hue slot j of 33, lightness]; hue = 30 + 360 j / 33 degrees, chroma 0.12. The order
  // was found by a beam search so that rows that touch differ in lightness and in hue: worst adjacent step 15 normal vision and 8
  // under protan / deutan (the dataviz validator's floors), contrast >= 3:1 on the stage, chroma >= 0.10 (see PROGRESS_E_vn.md).
  var RANK = {
    light: [[30,0.44],[13,0.62],[29,0.44],[12,0.62],[28,0.44],[11,0.62],[27,0.44],[10,0.62],[26,0.44],[9,0.62],[25,0.44],[8,0.62],[24,0.44],[7,0.62],[23,0.44],[6,0.62],[22,0.44],[5,0.62],[21,0.44],[4,0.62],[20,0.44],[3,0.62],[19,0.5],[1,0.62],[18,0.62],[0,0.44],[15,0.62],[31,0.44],[14,0.62],[32,0.44],[17,0.62],[2,0.44],[16,0.62]],
    dark: [[4,0.68],[21,0.52],[5,0.68],[22,0.52],[6,0.68],[23,0.52],[7,0.68],[24,0.52],[8,0.68],[26,0.52],[10,0.68],[27,0.52],[11,0.68],[28,0.52],[13,0.68],[29,0.52],[14,0.68],[32,0.52],[17,0.68],[0,0.52],[18,0.68],[2,0.52],[20,0.68],[3,0.52],[19,0.68],[1,0.52],[16,0.68],[31,0.52],[15,0.68],[30,0.52],[12,0.68],[25,0.52],[9,0.68]]
  };
  V.termCol = function (theme, r, n) {
    var T = TH[theme] || TH.light, q = RANK[theme === "dark" ? "dark" : "light"][r % 33], h = (30 + 360 * q[0] / 33) % 360, L = q[1];
    var line = V.oklch(L, 0.12, h);
    var w = theme === "dark" ? V.oklch(0.8, 0.14, h) : V.oklch(Math.max(0.34, L - 0.17), 0.12, h);
    if (T.lift) return { line: V.mix(line, "#ffffff", T.lift), fill: V.mix(T.bg, line, T.fillT), pale: V.mix(T.bg, line, T.paleT), w: w, hue: h };
    return { line: line, fill: V.mix(T.bg, line, T.fillT), pale: V.mix(T.bg, line, T.paleT), w: w, hue: h };
  };
  V.termCols = function (theme, n) { var o = []; for (var i = 0; i < n; i++) o.push(V.termCol(theme, i, n)); return o; };
  V.lineCols = function (theme, n) { return V.termCols(theme, n).map(function (c) { return c.line; }); };
  if (typeof module !== "undefined" && module.exports) module.exports = V;
})();
