/* E-commerce atlas v2.0, Shopify chapter, part 1 of 6: helpers, data loading, country geometry (window.EC.sh).
   Data: data/ecommerce/shopify/ (written by D:\E-commerce\web\v2\build_shopify.py): meta, countries, pairs, points.bin, hero,
   mini, seller, research. Countries are addressed by index into countries.json (store countries first, by store count).
   Geometry comes from data/carbon/geo.json (TopoJSON); it is only drawn, never exported. Text in EC.add tables (keys sh_*). */
(function () {
  "use strict";
  var E = window.EC, S = E.sh = E.sh || {}, RAD = Math.PI / 180;
  if (!E) return;
  S.el = function (tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  S.NS = "http://www.w3.org/2000/svg";
  S.svg = function (tag, attrs, txt) { var e = document.createElementNS(S.NS, tag), k; for (k in attrs || {}) e.setAttribute(k, attrs[k]); if (txt != null) e.textContent = txt; return e; };
  E.add({
    sh_g_USD: "US dollar", sh_g_EUR: "Euro", sh_g_GBP: "Pound sterling", sh_g_ANC: "Australian, Canadian or New Zealand dollar",
    sh_g_INR: "Indian rupee", sh_g_OTH: "Other currencies",
    sh_stores: "stores", sh_route: "Shipping route", sh_store1: "store", sh_none: "–", sh_notenough: "Fewer than {n} stores with a list: no figures shown.",
    sh_load_fail: "The data for this figure could not be loaded."
  }, {
    sh_g_USD: "Đô la Mỹ", sh_g_EUR: "Euro", sh_g_GBP: "Bảng Anh", sh_g_ANC: "Đô la Úc, Canada hoặc New Zealand",
    sh_g_INR: "Rupee Ấn Độ", sh_g_OTH: "Các đồng tiền khác",
    sh_stores: "cửa hàng", sh_route: "Tuyến giao hàng", sh_store1: "cửa hàng", sh_none: "–", sh_notenough: "Dưới {n} cửa hàng có danh sách: không hiển thị số liệu.",
    sh_load_fail: "Không tải được dữ liệu cho hình này."
  });
  S.GK = ["USD", "EUR", "GBP", "ANC", "INR", "OTH"];
  S.gname = function (k) { return E.t("sh_g_" + k); };
  // ------------------------------------------------------------------ themes (R2): one palette per theme for the globe, the flat map and the key
  // Currency colours (USD, EUR, GBP, ANC; INR and Other are neutrals) validated with the dataviz validator, all pairs, both modes:
  // light on paper #faf9f5 (worst CVD 12.2, normal 23.1), dark on #0b1620 (worst CVD 11.0, normal 20.3). Arcs: cream on dark, plum on paper.
  S.PAL = {
    dark: { bg: "#0b1620", sea: "#0e1c28", land: "#1c3347", border: "#34566b", rim: [0.16, 0.31, 0.40], add: true, am: 1,
      grp: ["#00abc1", "#8769d5", "#957f07", "#e9687c", "#f2f2f2", "#7d8e9b"], arc: "#f4f1e8", vn: "#ffe08a", ink: "#f4f1e8", halo: "#0b1620", em: "#ffe08a", hov: "#f4f1e8" },
    light: { bg: "#faf9f5", sea: "#e2ddcf", land: "#faf8f2", border: "#c3bdab", rim: [0.82, 0.79, 0.71], add: false, am: 1.5,
      grp: ["#006c97", "#b073da", "#928a07", "#ac2f39", "#23272b", "#868b8e"], arc: "#6b2d5c", vn: "#a4400a", ink: "#23272b", halo: "#faf9f5", em: "#8a3d00", hov: "#23272b" }
  };
  S.pal = function (th) { return S.PAL[th || E.theme()] || S.PAL.dark; };

  // ------------------------------------------------------------------ data
  var P = null;
  S.load = function () {
    if (P) return P;
    var D = function (f) { return E.data("shopify", f); };
    P = Promise.all([D("meta.json"), D("countries.json"), D("pairs.json"), D("hero.json"), D("points.bin")]).then(function (a) {
      S.meta = a[0]; S.hero = a[3];
      var cols = a[1].cols;
      S.cs = a[1].rows.map(function (r) { var o = {}; cols.forEach(function (c, i) { o[c] = r[i]; }); return o; });
      S.ix = {}; S.cs.forEach(function (c, i) { S.ix[c.iso2] = i; });
      S.out = S.cs.map(function () { return []; }); S.inn = S.cs.map(function () { return []; });
      S.homeN = {};
      a[2].rows.forEach(function (r) { if (r[0] === r[1]) S.homeN[r[0]] = r[2]; if (r[0] !== r[1]) { S.out[r[0]].push([r[1], r[2]]); S.inn[r[1]].push([r[0], r[2]]); } });
      S.pairMin = a[2].min_n;
      S.pts = S.decode(a[4]);
      return S;
    });
    P.catch(function () { P = null; });
    return P;
  };
  // points.bin: 8 bytes per store: i16 lon*100, i16 lat*100, u8 currency group, u8 flags (1 home only, 2 ships to Vietnam, 4 has
  // list, 8 rest of world, 16 ships abroad), u8 country index, u8 0.
  S.decode = function (buf) {
    var dv = new DataView(buf), n = buf.byteLength / 8, o = { n: n, lon: new Float32Array(n), lat: new Float32Array(n), grp: new Uint8Array(n), flag: new Uint8Array(n), c: new Uint8Array(n) };
    for (var i = 0; i < n; i++) {
      o.lon[i] = dv.getInt16(i * 8, true) / 100; o.lat[i] = dv.getInt16(i * 8 + 2, true) / 100;
      o.grp[i] = dv.getUint8(i * 8 + 4); o.flag[i] = dv.getUint8(i * 8 + 5); o.c[i] = dv.getUint8(i * 8 + 6);
    }
    return o;
  };
  S.cname = function (i) { var c = S.cs[i]; return c ? (E.vi() ? c.name_vi : c.name_en) : ""; };
  S.cnameA = function (i) { return S.cname(i); };
  S.fold = function (s) { return (s || "").toLowerCase().replace(/đ/g, "d").normalize("NFD").replace(/[\u0300-\u036f]/g, ""); };

  // ------------------------------------------------------------------ geometry (TopoJSON -> rings of [lon, lat])
  S.geo = function () {
    if (!S._geo) {
      S._geo = E.get("data/carbon/geo.json").then(function (g) {
        var sc = g.transform.scale, tr = g.transform.translate;
        var arcs = g.arcs.map(function (a) { var x = 0, y = 0; return a.map(function (p) { x += p[0]; y += p[1]; return [x * sc[0] + tr[0], y * sc[1] + tr[1]]; }); });
        function ring(ix) {
          var pts = [];
          ix.forEach(function (i) { var s = i >= 0 ? arcs[i] : arcs[~i].slice().reverse(); pts = pts.concat(pts.length ? s.slice(1) : s); });
          return pts;
        }
        var out = {};
        g.objects.geo.geometries.forEach(function (gm) {
          var pr = gm.properties || {}; if (pr.t !== "c") return;
          var polys = gm.type === "Polygon" ? [gm.arcs] : gm.type === "MultiPolygon" ? gm.arcs : [];
          out[pr.k] = polys.map(function (p) { return p.map(ring); });
        });
        return out;
      });
      S._geo.catch(function () { S._geo = null; });
    }
    return S._geo;
  };
  // a ring with longitudes made continuous (a ring across the antimeridian runs past 180 and is drawn again 360 degrees over)
  function unwrap(r) {
    var out = [], off = 0, pl = r[0][0], i, p;
    for (i = 0; i < r.length; i++) {
      p = r[i]; var d = p[0] - pl; if (d > 180) off -= 360; else if (d < -180) off += 360;
      pl = p[0]; out.push([p[0] + off, p[1]]);
    }
    var a = out[0], b = out[out.length - 1];
    if (Math.abs(b[0] - a[0]) > 180) { var pole = a[1] + b[1] < 0 ? -90 : 90; out.push([b[0], pole], [a[0], pole]); }
    return out;
  }
  // paints land (fill) and borders into a canvas context; X(lon) and Y(lat) give pixels
  S.paintLand = function (ctx, geo, X, Y, land, border, lw, left, right) {
    var path = new Path2D();
    Object.keys(geo).forEach(function (k) {
      geo[k].forEach(function (poly) {
        poly.forEach(function (r) {
          if (r.length < 3) return;
          var u = unwrap(r), mn = 1e9, mx = -1e9; u.forEach(function (p) { if (p[0] < mn) mn = p[0]; if (p[0] > mx) mx = p[0]; });
          [-360, 0, 360].forEach(function (o) {
            if (mx + o < -180 || mn + o > 180) return;
            u.forEach(function (p, i) { if (i) path.lineTo(X(p[0] + o), Y(p[1])); else path.moveTo(X(p[0] + o), Y(p[1])); });
            path.closePath();
          });
        });
      });
    });
    ctx.fillStyle = land; ctx.fill(path, "evenodd");
    if (lw) { ctx.save(); ctx.beginPath(); ctx.rect(left || 0, -1e4, (right || 1e5) - (left || 0), 2e4); ctx.clip(); ctx.strokeStyle = border; ctx.lineWidth = lw; ctx.lineJoin = "round"; ctx.stroke(path); ctx.restore(); }
  };
  // country under a point: index into S.cs (or -1) and the ISO3 code
  S.index3 = function (geo) {
    if (S._i3) return S._i3;
    var L = [];
    Object.keys(geo).forEach(function (k) {
      geo[k].forEach(function (poly) {
        var mn = [1e9, 1e9], mx = [-1e9, -1e9];
        poly[0].forEach(function (p) { if (p[0] < mn[0]) mn[0] = p[0]; if (p[0] > mx[0]) mx[0] = p[0]; if (p[1] < mn[1]) mn[1] = p[1]; if (p[1] > mx[1]) mx[1] = p[1]; });
        L.push({ k: k, poly: poly, mn: mn, mx: mx });
      });
    });
    S._i3 = L; return L;
  };
  function inRing(r, x, y) {
    var c = false;
    for (var i = 0, j = r.length - 1; i < r.length; j = i++) {
      if (((r[i][1] > y) !== (r[j][1] > y)) && (x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0])) c = !c;
    }
    return c;
  }
  S.at = function (geo, lon, lat) {
    var L = S.index3(geo);
    for (var i = 0; i < L.length; i++) {
      var q = L[i];
      if (lon < q.mn[0] || lon > q.mx[0] || lat < q.mn[1] || lat > q.mx[1]) continue;
      if (!inRing(q.poly[0], lon, lat)) continue;
      var hole = false; for (var h = 1; h < q.poly.length; h++) if (inRing(q.poly[h], lon, lat)) hole = true;
      if (!hole) return q.k;
    }
    return null;
  };
  S.i3 = function (k3) {   // ISO3 -> country index
    if (!S._m3) { S._m3 = {}; S.cs.forEach(function (c, i) { if (c.iso3) S._m3[c.iso3] = i; }); }
    var i = S._m3[k3]; return i == null ? -1 : i;
  };
  // great-circle samples as a Float32Array of x, y, z with a lift in the middle (k points)
  S.arcXYZ = function (lo1, la1, lo2, la2, k, lift) {
    function v(lo, la) { lo *= RAD; la *= RAD; return [Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo)]; }
    var a = v(lo1, la1), b = v(lo2, la2), d = Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))), out = new Float32Array(k * 3), i, s, f1, f2, h, x, y, z, l;
    for (i = 0; i < k; i++) {
      s = i / (k - 1);
      if (d < 1e-4) { f1 = 1 - s; f2 = s; } else { f1 = Math.sin((1 - s) * d) / Math.sin(d); f2 = Math.sin(s * d) / Math.sin(d); }
      x = f1 * a[0] + f2 * b[0]; y = f1 * a[1] + f2 * b[1]; z = f1 * a[2] + f2 * b[2];
      l = Math.sqrt(x * x + y * y + z * z) || 1; h = 1 + (lift == null ? 0.22 : lift) * (d / Math.PI) * Math.sin(Math.PI * s) + 0.004;
      out[i * 3] = x / l * h; out[i * 3 + 1] = y / l * h; out[i * 3 + 2] = z / l * h;
    }
    return { xyz: out, d: d };
  };
  S.gcKm = function (lo1, la1, lo2, la2) {
    var p1 = la1 * RAD, p2 = la2 * RAD, d = Math.pow(Math.sin((p2 - p1) / 2), 2) + Math.cos(p1) * Math.cos(p2) * Math.pow(Math.sin((lo2 - lo1) * RAD / 2), 2);
    return 6371 * 2 * Math.asin(Math.min(1, Math.sqrt(d)));
  };
})();
