"""Fast statistics by group (one sort, no loop over groups)."""
import numpy as np


def codes(cols):
    """Integer group codes (0..G-1 in sorted key order) for a list of columns; NaN sorts last."""
    n = len(cols[0]) if cols else 0
    gid = np.zeros(n, dtype=np.int64)
    for a in cols:
        if a.dtype == object:
            _, inv = np.unique(np.array([str(x) for x in a], dtype=object).astype(str), return_inverse=True)
        else:
            _, inv = np.unique(np.where(np.isnan(a), np.inf, a), return_inverse=True)
        inv = inv.ravel()
        k = int(inv.max()) + 1 if n else 1
        _, gid = np.unique(gid * k + inv, return_inverse=True)
        gid = gid.ravel()
    return gid


def pct(xs, start, cnt, p):
    """Percentile p (Stata definition) of each group of xs, sorted by (group, x)."""
    out = np.full(len(cnt), np.nan)
    ok = cnt > 0
    c, s = cnt[ok], start[ok]
    nq = c * p / 100.0
    i = np.floor(nq + 1e-12).astype(int)
    frac = nq > i + 1e-12
    hi = np.minimum(i, c - 1)
    lo = np.where(frac, hi, np.clip(i - 1, 0, c - 1))
    out[ok] = (xs[s + lo] + xs[s + hi]) / 2
    return out


def stat(name, x, gid, G, w=None, wtype=None, p=50):
    """One statistic per group. x: values, gid: codes (rows with NaN x are dropped here)."""
    ok = ~np.isnan(x)
    if w is not None:
        ok &= ~np.isnan(w)
    xo, g = x[ok], gid[ok]
    n = np.bincount(g, minlength=G).astype(float)
    wo = w[ok] if w is not None else None
    with np.errstate(all='ignore'):
        if name == 'count':
            return np.bincount(g, weights=wo, minlength=G) if wtype == 'fweight' else n
        sw = n if wo is None else np.bincount(g, weights=wo, minlength=G)
        if name in ('sum', 'total', 'rawsum'):
            ww = wo if (wo is not None and name != 'rawsum') else np.ones(len(xo))
            if wtype == 'aweight' and name != 'rawsum':
                ww = wo * (n / sw)[g]
            return np.bincount(g, weights=xo * ww, minlength=G)
        if name in ('mean', 'sd', 'semean', 'skew', 'kurt', 'var', 'sebinomial'):
            ww = np.ones(len(xo)) if wo is None else wo
            mu = np.bincount(g, weights=xo * ww, minlength=G) / sw
            if name == 'mean':
                return np.where(sw > 0, mu, np.nan)
            N = sw if wtype == 'fweight' else n
            dev = xo - mu[g]
            m2 = np.bincount(g, weights=ww * dev ** 2, minlength=G) / sw
            if name in ('sd', 'semean', 'var'):
                v = np.where(N > 1, m2 * N / (N - 1), np.nan)
                return v if name == 'var' else (np.sqrt(v) if name == 'sd' else np.sqrt(v / N))
            if name == 'sebinomial':
                return np.sqrt(mu * (1 - mu) / N)
            k = 3 if name == 'skew' else 4
            return np.bincount(g, weights=ww * dev ** k, minlength=G) / sw / m2 ** (k / 2)
        if name in ('min', 'max'):
            out = np.full(G, np.inf if name == 'min' else -np.inf)
            (np.minimum if name == 'min' else np.maximum).at(out, g, xo)
            return np.where(n > 0, out, np.nan)
        if name in ('first', 'last'):
            out = np.full(G, np.nan)
            if name == 'first':
                out[g[::-1]] = xo[::-1]
            else:
                out[g] = xo
            return out
        o = np.lexsort((xo, g))
        xs, gs = xo[o], g[o]
        cnt = n.astype(int)
        start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
        if wo is not None and name in ('pctile', 'median', 'iqr'):
            from .cmds_more import _pctiles
            ws = wo[o]

            def q(pp):
                return np.array([_pctiles(xs[a:a + c], ws[a:a + c], [pp])[0] if c else np.nan for a, c in zip(start, cnt)])
        else:
            def q(pp):
                return pct(xs, start, cnt, pp)
        if name == 'median':
            return q(50)
        if name == 'pctile':
            return q(p)
        if name == 'iqr':
            return q(75) - q(25)
        if name == 'mad':
            med = q(50)
            return stat('median', np.abs(xo - med[g]), g, G)
        if name == 'mode':
            new = np.ones(len(xs), dtype=bool)
            new[1:] = (xs[1:] != xs[:-1]) | (gs[1:] != gs[:-1])
            rid = np.cumsum(new) - 1
            rc = np.bincount(rid)
            rg, rx = gs[new], xs[new]
            best = np.zeros(G)
            np.maximum.at(best, rg, rc)
            is_b = rc == best[rg]
            nb = np.bincount(rg[is_b], minlength=G)
            out = np.full(G, np.nan)
            out[rg[is_b]] = rx[is_b]
            return np.where(nb == 1, out, np.nan)
    raise KeyError(name)
