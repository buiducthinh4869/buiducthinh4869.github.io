/* Housing atlas 4.0: in-browser evaluator of the valuation model v4 (LightGBM, exported by code/v4/p1_export.py).
   Exposes window.HousingGBM = { predict(model, row) }. row: {feature name: number | category string | null}.
   Model JSON: feats [names], cats {feature: [category strings in code order]}, base (init score, 0 if none),
   trees: [{n: [[feat, thr, left, right, flags], ...], v: [leaf values]}] where a child < 0 is leaf ~child,
   flags: 1 = default left, 2 = categorical (thr is an index into cs), 4 = missing type NaN, 8 = missing type Zero;
   cs: [[category codes that go left], ...]. Rules follow LightGBM: numerical x <= thr goes left; NaN goes by default
   when missing type is NaN, else NaN is read as 0; categorical: code in the set goes left, unseen or missing goes right. */
(function (root) {
  "use strict";
  function encode(m, row) {
    return m.feats.map(function (f) {
      var v = row[f];
      if (m.cats[f]) {
        if (v == null) v = "_na";
        var k = m.cats[f].indexOf(String(v));
        return k < 0 ? NaN : k;
      }
      return v == null || v === "" ? NaN : +v;
    });
  }
  function tree(t, x, cs) {
    var i = 0, nd, xv, left;
    if (!t.n.length) return t.v[0];
    for (;;) {
      nd = t.n[i]; xv = x[nd[0]];
      if (nd[4] & 2) {
        left = !isNaN(xv) && xv >= 0 && cs[nd[1]].indexOf(xv) >= 0;
      } else if (isNaN(xv)) {
        if (nd[4] & 4) left = !!(nd[4] & 1);
        else { xv = 0; left = (nd[4] & 8) ? !!(nd[4] & 1) : xv <= nd[1]; }
      } else if ((nd[4] & 8) && xv === 0) {
        left = !!(nd[4] & 1);
      } else {
        left = xv <= nd[1];
      }
      i = left ? nd[2] : nd[3];
      if (i < 0) return t.v[~i];
    }
  }
  function predict(m, row) {
    var x = encode(m, row), s = m.base || 0;
    for (var k = 0; k < m.trees.length; k++) s += tree(m.trees[k], x, m.cs);
    return s;
  }
  var api = { predict: predict, encode: encode };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.HousingGBM = api;
})(typeof window !== "undefined" ? window : this);
