
# =====================================================================================
# HYPOTHESIS TESTS, NONLINEAR REGRESSION, BOOTSTRAP, STATISTICAL PLOTS,
# UNIT-ROOT / RESIDUAL TESTS AND GARCH
# =====================================================================================
def _ht_opts(a):
    pos, o = [], {}
    i = 0
    keys = ('alpha', 'tail', 'vartype', 'dim', 'method', 'model', 'lags', 'test', 'trend', 'type', 'nbins', 'cdf', 'display', 'dof',
            'weights', 'options', 'errormodel', 'nboot', 'kernel', 'bandwidth', 'rows')
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() in keys and i + 1 < len(a):
            o[_s(a[i]).lower()] = a[i + 1]; i += 2; continue
        pos.append(a[i]); i += 1
    return pos, o

def _col(x):
    v = np.asarray(_n(x), dtype=float)
    return v.ravel(order='F')

def _nonan(v):
    return v[~np.isnan(v)]

def _tailp(stat, dist, tail):
    if tail == 'right':
        return float(dist.sf(stat))
    if tail == 'left':
        return float(dist.cdf(stat))
    return float(min(1.0, 2 * min(dist.cdf(stat), dist.sf(stat))))

def _ht_ret(h, p, ci, stats, nargout):
    outs = [float(h), float(p), ci, stats]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('ttest')
def _b_ttest(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X = _col(x)
    if pos and np.asarray(_n(pos[0])).size > 1:
        X = X - _col(pos[0])
        m = 0.0
    else:
        m = float(_f(pos[0])) if pos else 0.0
    X = _nonan(X)
    n = X.size
    st = _sp_stats()
    mu, sd = X.mean(), X.std(ddof=1)
    se = sd / math.sqrt(n)
    t = (mu - m) / se
    df = n - 1
    dist = st.t(df)
    p = _tailp(t, dist, tail)
    if tail == 'both':
        c = st.t.ppf(1 - alpha / 2, df); ci = np.array([[mu - c * se, mu + c * se]])
    elif tail == 'right':
        ci = np.array([[mu - st.t.ppf(1 - alpha, df) * se, np.inf]])
    else:
        ci = np.array([[-np.inf, mu + st.t.ppf(1 - alpha, df) * se]])
    ci = ci.T if True else ci
    return _ht_ret(p <= alpha, p, _r(ci), MStruct({'tstat': float(t), 'df': float(df), 'sd': float(sd)}), nargout)

@bi('ttest2')
def _b_ttest2(x, y, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    vt = _s(o.get('vartype', 'equal')).lower()
    X, Y = _nonan(_col(x)), _nonan(_col(y))
    nx, ny = X.size, Y.size
    st = _sp_stats()
    dm = X.mean() - Y.mean()
    vx, vy = X.var(ddof=1), Y.var(ddof=1)
    if vt == 'unequal':
        se = math.sqrt(vx / nx + vy / ny)
        df = (vx / nx + vy / ny) ** 2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1))
        sd = _r(np.array([[math.sqrt(vx), math.sqrt(vy)]]))
    else:
        df = nx + ny - 2
        sp = math.sqrt(((nx - 1) * vx + (ny - 1) * vy) / df)
        se = sp * math.sqrt(1 / nx + 1 / ny)
        sd = float(sp)
    t = dm / se
    p = _tailp(t, st.t(df), tail)
    if tail == 'both':
        c = st.t.ppf(1 - alpha / 2, df); ci = [dm - c * se, dm + c * se]
    elif tail == 'right':
        ci = [dm - st.t.ppf(1 - alpha, df) * se, np.inf]
    else:
        ci = [-np.inf, dm + st.t.ppf(1 - alpha, df) * se]
    return _ht_ret(p <= alpha, p, _r(np.array(ci).reshape(-1, 1)), MStruct({'tstat': float(t), 'df': float(df), 'sd': sd}), nargout)

@bi('ztest')
def _b_ztest(x, m, sigma, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X = _nonan(_col(x))
    se = float(_f(sigma)) / math.sqrt(X.size)
    z = (X.mean() - float(_f(m))) / se
    st = _sp_stats()
    p = _tailp(z, st.norm, tail)
    if tail == 'right':
        ci = _r(np.array([[X.mean() - st.norm.ppf(1 - alpha) * se], [np.inf]]))
    elif tail == 'left':
        ci = _r(np.array([[-np.inf], [X.mean() + st.norm.ppf(1 - alpha) * se]]))
    else:
        c = st.norm.ppf(1 - alpha / 2)
        ci = _r(np.array([[X.mean() - c * se], [X.mean() + c * se]]))
    outs = [float(p <= alpha), p, ci, float(z), float(z)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('vartest')
def _b_vartest(x, v, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X = _nonan(_col(x)); n = X.size; df = n - 1
    s2 = X.var(ddof=1)
    chi = df * s2 / float(_f(v))
    st = _sp_stats()
    p = _tailp(chi, st.chi2(df), tail)
    if tail == 'right':
        ci = _r(np.array([[df * s2 / st.chi2.ppf(1 - alpha, df)], [np.inf]]))
    elif tail == 'left':
        ci = _r(np.array([[0.0], [df * s2 / st.chi2.ppf(alpha, df)]]))
    else:
        ci = _r(np.array([[df * s2 / st.chi2.ppf(1 - alpha / 2, df)], [df * s2 / st.chi2.ppf(alpha / 2, df)]]))
    return _ht_ret(p <= alpha, p, ci, MStruct({'chisqstat': float(chi), 'df': float(df)}), nargout)

@bi('vartest2')
def _b_vartest2(x, y, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X, Y = _nonan(_col(x)), _nonan(_col(y))
    d1, d2 = X.size - 1, Y.size - 1
    F = X.var(ddof=1) / Y.var(ddof=1)
    st = _sp_stats()
    p = _tailp(F, st.f(d1, d2), tail)
    if tail == 'right':
        ci = _r(np.array([[F / st.f.ppf(1 - alpha, d1, d2)], [np.inf]]))
    elif tail == 'left':
        ci = _r(np.array([[0.0], [F / st.f.ppf(alpha, d1, d2)]]))
    else:
        ci = _r(np.array([[F / st.f.ppf(1 - alpha / 2, d1, d2)], [F / st.f.ppf(alpha / 2, d1, d2)]]))
    return _ht_ret(p <= alpha, p, ci, MStruct({'fstat': float(F), 'df1': float(d1), 'df2': float(d2)}), nargout)

@bi('signrank')
def _b_signrank(x, y=None, *a, nargout=1):
    pos, o = _ht_opts(([y] if y is not None and type(y) is not str else []) + ([y] if type(y) is str else []) + list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    X = _col(x)
    if pos:
        Y = np.asarray(_n(pos[0]), dtype=float).ravel(order='F')
        X = X - (Y if Y.size > 1 else Y[0])
    X = _nonan(X)
    X = X[X != 0]
    n = X.size
    st = _sp_stats()
    ranks = st.rankdata(np.abs(X))
    W = float(ranks[X > 0].sum())
    method = _s(o.get('method', 'exact' if n <= 15 else 'approximate')).lower()
    stats = {'signedrank': W}
    if method == 'exact':
        r = st.wilcoxon(X, zero_method='wilcox', method='exact')
        p = float(r.pvalue)
    else:
        mu = n * (n + 1) / 4
        _, cnt = np.unique(np.abs(X), return_counts=True)
        var = n * (n + 1) * (2 * n + 1) / 24 - np.sum(cnt ** 3 - cnt) / 48
        z = (W - mu - 0.5 * np.sign(W - mu)) / math.sqrt(var)
        p = float(2 * st.norm.sf(abs(z)))
        stats['zval'] = float(z)
    outs = [p, float(p <= alpha), MStruct(stats)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('ranksum')
def _b_ranksum(x, y, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    X, Y = _nonan(_col(x)), _nonan(_col(y))
    nx, ny = X.size, Y.size
    st = _sp_stats()
    allv = np.concatenate([X, Y])
    ranks = st.rankdata(allv)
    R = float(ranks[:nx].sum())
    if nx > ny:
        smaller_rank = float(ranks[nx:].sum()); ns = ny
    else:
        smaller_rank = R; ns = nx
    exact = (nx + ny < 20) and min(nx, ny) < 10
    method = _s(o.get('method', 'exact' if exact else 'approximate')).lower()
    stats = {'ranksum': R}
    if method == 'exact':
        r = st.mannwhitneyu(X, Y, alternative='two-sided', method='exact')
        p = float(r.pvalue)
    else:
        mu = ns * (nx + ny + 1) / 2
        _, cnt = np.unique(allv, return_counts=True)
        N = nx + ny
        var = nx * ny / 12 * ((N + 1) - np.sum(cnt ** 3 - cnt) / (N * (N - 1)))
        mu = nx * (nx + ny + 1) / 2
        z = (R - mu - 0.5 * np.sign(R - mu)) / math.sqrt(var)
        p = float(2 * st.norm.sf(abs(z)))
        stats['zval'] = float(z)
    outs = [p, float(p <= alpha), MStruct(stats)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

def _groups(y, g):
    Y = np.asarray(_n(y), dtype=float)
    if g is None or (type(g) is np.ndarray and g.size == 0):
        if Y.ndim == 2 and Y.shape[1] > 1 and Y.shape[0] > 1:
            groups = [_nonan(Y[:, j]) for j in range(Y.shape[1])]
            return groups, [str(j + 1) for j in range(Y.shape[1])]
        raise MError('Provide a group variable, or a matrix with one column per group.')
    yv = Y.ravel(order='F')
    if type(g) is MCell:
        labels = [str(v) for v in g.a.ravel(order='F')]
    else:
        labels = [_g(float(v), 10) for v in _col(g)]
    names = []
    for l in labels:
        if l not in names:
            names.append(l)
    if type(g) is not MCell:
        names.sort(key=float)
    groups = [_nonan(np.array([yv[i] for i in range(len(yv)) if labels[i] == nm])) for nm in names]
    return groups, names

def _anova_table(rows):
    hdr = ['Source', 'SS', 'df', 'MS', 'F', 'Prob>F']
    tbl = np.empty((len(rows) + 1, 6), dtype=object)
    for j, hname in enumerate(hdr):
        tbl[0, j] = hname
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            tbl[i + 1, j] = (v if type(v) is str else float(v)) if v is not None else np.zeros((0, 0))
    return MCell(tbl)

def _print_anova(title, rows, cols=('Source', 'SS', 'df', 'MS', 'F', 'Prob>F')):
    lines = ['', title, '%-10s %12s %6s %12s %10s %10s' % cols]
    for r in rows:
        vals = ['%-10s' % r[0]] + ['%12.5g' % r[1], '%6d' % int(r[2])] + [('%12.5g' % r[3]) if r[3] is not None else ' ' * 12,
                ('%10.4g' % r[4]) if r[4] is not None else ' ' * 10, ('%10.4g' % r[5]) if r[5] is not None else ' ' * 10]
        lines.append(' '.join(vals))
    _out('\n'.join(lines) + '\n\n')

@bi('anova1')
def _b_anova1(y, group=None, disp='on', nargout=1):
    groups, names = _groups(y, group)
    allv = np.concatenate(groups)
    N, k = allv.size, len(groups)
    gm = allv.mean()
    ssb = sum(g.size * (g.mean() - gm) ** 2 for g in groups)
    ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
    dfb, dfw = k - 1, N - k
    msb, msw = ssb / dfb, ssw / dfw
    F = msb / msw
    p = float(_sp_stats().f.sf(F, dfb, dfw))
    rows = [['Groups', ssb, dfb, msb, F, p], ['Error', ssw, dfw, msw, None, None], ['Total', ssb + ssw, N - 1, None, None, None]]
    if _s(disp).lower() != 'off':
        _print_anova('One-way ANOVA', rows)
    stats = MStruct({'gnames': MCell(np.array(names, dtype=object).reshape(-1, 1)), 'n': _r(np.array([[g.size for g in groups]], dtype=float)),
                     'source': 'anova1', 'means': _r(np.array([[g.mean() for g in groups]])), 'df': float(dfw), 's': math.sqrt(msw)})
    outs = [p, _anova_table(rows), stats]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kruskalwallis')
def _b_kruskalwallis(y, group=None, disp='on', nargout=1):
    groups, names = _groups(y, group)
    st = _sp_stats()
    r = st.kruskal(*groups)
    N = sum(g.size for g in groups); k = len(groups)
    if _s(disp).lower() != 'off':
        _out('\nKruskal-Wallis ANOVA: Chi-sq = %.5g, df = %d, Prob>Chi-sq = %.4g\n\n' % (r.statistic, k - 1, r.pvalue))
    tbl = np.empty((4, 6), dtype=object)
    for j, hname in enumerate(['Source', 'SS', 'df', 'MS', 'Chi-sq', 'Prob>Chi-sq']):
        tbl[0, j] = hname
    tbl[1, 0], tbl[1, 2], tbl[1, 4], tbl[1, 5] = 'Groups', float(k - 1), float(r.statistic), float(r.pvalue)
    tbl[2, 0], tbl[2, 2] = 'Error', float(N - k)
    tbl[3, 0], tbl[3, 2] = 'Total', float(N - 1)
    for i in range(4):
        for j in range(6):
            if tbl[i, j] is None:
                tbl[i, j] = np.zeros((0, 0))
    outs = [float(r.pvalue), MCell(tbl), MStruct({'gnames': MCell(np.array(names, dtype=object).reshape(-1, 1)), 'source': 'kruskalwallis'})]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kstest')
def _b_kstest(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'unequal')).lower()
    X = _nonan(_col(x))
    st = _sp_stats()
    cdf = o.get('cdf')
    if cdf is None:
        F = st.norm.cdf
    elif type(cdf) is MStruct and type(cdf.h) is dict and 'dist' in cdf.h:
        F = cdf.h['frozen'].cdf
    else:
        C = np.asarray(_n(cdf), dtype=float)
        xs, ps = C[:, 0], C[:, 1]
        F = lambda v: np.interp(v, xs, ps)
    alt = {'unequal': 'two-sided', 'larger': 'greater', 'smaller': 'less'}.get(tail, 'two-sided')
    r = st.kstest(X, F, alternative=alt)
    n = X.size
    cv = float(st.kstwo.ppf(1 - alpha, n)) if alt == 'two-sided' else math.sqrt(-math.log(alpha) / (2 * n))
    outs = [float(r.pvalue <= alpha), float(r.pvalue), float(r.statistic), cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kstest2')
def _b_kstest2(x1, x2, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    r = _sp_stats().ks_2samp(_nonan(_col(x1)), _nonan(_col(x2)))
    outs = [float(r.pvalue <= alpha), float(r.pvalue), float(r.statistic)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

_MCCACHE = {}
def _mc_rs():
    return np.random.RandomState(20261209)

def _jb_stat(X):
    n = X.shape[-1]
    m = X.mean(axis=-1, keepdims=True)
    d = X - m
    m2 = (d ** 2).mean(axis=-1); m3 = (d ** 3).mean(axis=-1); m4 = (d ** 4).mean(axis=-1)
    S = m3 / m2 ** 1.5; K = m4 / m2 ** 2
    return n / 6 * (S ** 2 + (K - 3) ** 2 / 4)

@bi('jbtest')
def _b_jbtest(x, alpha=0.05, *a, nargout=1):
    X = _nonan(_col(x)); n = X.size
    alpha = float(_f(alpha)) if type(alpha) is not str else 0.05
    jb = float(_jb_stat(X))
    st = _sp_stats()
    if n > 2000:
        p = float(st.chi2.sf(jb, 2)); cv = float(st.chi2.ppf(1 - alpha, 2))
    else:
        key = ('jb', n)
        if key not in _MCCACHE:
            rs = _mc_rs(); sims = []
            reps = 20000
            chunk = max(1, 2_000_000 // n)
            done = 0
            while done < reps:
                k = min(chunk, reps - done)
                sims.append(_jb_stat(rs.standard_normal((k, n)))); done += k
            _MCCACHE[key] = np.sort(np.concatenate(sims))
        sims = _MCCACHE[key]
        p = float(np.mean(sims >= jb)); cv = float(np.quantile(sims, 1 - alpha))
        p = min(max(p, 0.001), 0.5) if p < 0.001 or p > 0.5 else p
    outs = [float(p <= alpha), p, jb, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lillietest')
def _b_lillietest(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    X = np.sort(_nonan(_col(x))); n = X.size
    st = _sp_stats()
    def ks(S):
        S = np.sort(S, axis=-1)
        m = S.mean(axis=-1, keepdims=True); s = S.std(axis=-1, ddof=1, keepdims=True)
        F = st.norm.cdf((S - m) / s)
        i = np.arange(1, n + 1)
        return np.maximum(np.max(i / n - F, axis=-1), np.max(F - (i - 1) / n, axis=-1))
    kstat = float(ks(X))
    key = ('lillie', n)
    if key not in _MCCACHE:
        rs = _mc_rs()
        _MCCACHE[key] = np.sort(ks(rs.standard_normal((10000, n))))
    sims = _MCCACHE[key]
    p = float(np.mean(sims >= kstat))
    p = min(max(p, 0.001), 0.5)
    cv = float(np.quantile(sims, 1 - alpha))
    outs = [float(kstat > cv), p, kstat, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('chi2gof')
def _b_chi2gof(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    nb = int(_f(o.get('nbins', 10)))
    X = _nonan(_col(x)); n = X.size
    st = _sp_stats()
    mu, sd = X.mean(), X.std(ddof=1)
    cdf = o.get('cdf')
    if cdf is not None and type(cdf) is MStruct and 'dist' in (cdf.h or {}):
        F = cdf.h['frozen'].cdf; npar = 0
    else:
        F = lambda v: st.norm.cdf(v, mu, sd); npar = 2
    edges = np.linspace(X.min(), X.max(), nb + 1)
    O = np.histogram(X, bins=edges)[0].astype(float)
    P = np.diff(np.concatenate([[0.0], F(edges[1:-1]), [1.0]]))
    E = n * P
    O, E, edges = list(O), list(E), list(edges)
    # pool bins with expected counts below 5, from the tails inward
    while len(E) > 1 and E[0] < 5:
        E[1] += E[0]; O[1] += O[0]; del E[0], O[0], edges[1]
    while len(E) > 1 and E[-1] < 5:
        E[-2] += E[-1]; O[-2] += O[-1]; del E[-1], O[-1], edges[-2]
    O, E = np.array(O), np.array(E)
    chi = float(np.sum((O - E) ** 2 / E))
    df = len(E) - 1 - npar
    p = float(st.chi2.sf(chi, df)) if df > 0 else np.nan
    stats = MStruct({'chi2stat': chi, 'df': float(df), 'edges': _r(np.array(edges).reshape(1, -1)), 'O': _r(O.reshape(1, -1)), 'E': _r(E.reshape(1, -1))})
    outs = [float(p <= alpha) if df > 0 else np.nan, p, stats]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

_SPX = {}
def _spearman_exact(rho, n):
    if n not in _SPX:
        import itertools
        perms = np.array(list(itertools.permutations(range(n))), dtype=float)
        d2 = np.sum((perms - np.arange(n)) ** 2, axis=1)
        _SPX[n] = 1 - 6 * d2 / (n * (n * n - 1))
    d = _SPX[n]
    tol = 1e-10
    return float(min(1.0, 2 * min(np.mean(d >= rho - tol), np.mean(d <= rho + tol))))

_corr0 = _BI.get('corr')
@bi('corr')
def _b_corr_p(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    typ = _s(o.get('type', 'Pearson')).lower()
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 1 or X.shape[0] == 1:
        X = X.reshape(-1, 1)
    Y = None
    if pos:
        Y = np.asarray(_n(pos[0]), dtype=float)
        if Y.ndim == 1 or Y.shape[0] == 1:
            Y = Y.reshape(-1, 1)
    st = _sp_stats()
    A = X if Y is None else X
    B = X if Y is None else Y
    n = A.shape[0]
    R = np.zeros((A.shape[1], B.shape[1])); Pm = np.zeros_like(R)
    for i in range(A.shape[1]):
        for j in range(B.shape[1]):
            a_, b_ = A[:, i], B[:, j]
            if typ == 'spearman':
                r = st.spearmanr(a_, b_); R[i, j], Pm[i, j] = r.correlation if hasattr(r, 'correlation') else r[0], r.pvalue
                if n <= 9 and np.unique(a_).size == n and np.unique(b_).size == n:
                    Pm[i, j] = _spearman_exact(R[i, j], n)
            elif typ == 'kendall':
                r = st.kendalltau(a_, b_); R[i, j], Pm[i, j] = r.correlation if hasattr(r, 'correlation') else r[0], r.pvalue
            else:
                rr = np.corrcoef(a_, b_)[0, 1]
                R[i, j] = rr
                t = rr * math.sqrt((n - 2) / max(1e-300, 1 - rr * rr)) if abs(rr) < 1 else np.inf
                Pm[i, j] = 0.0 if not np.isfinite(t) else 2 * st.t.sf(abs(t), n - 2)
    if Y is None:
        np.fill_diagonal(Pm, 1.0)
    return (_r(R), _r(Pm)) if nargout >= 2 else _r(R)

# ---- nonlinear regression
def _nl_fit(X, y, modelfun, beta0, opts=None):
    from scipy.optimize import least_squares
    yv = _col(y)
    b0 = _col(beta0)
    shp = _shape(beta0)
    def resid(b):
        yhat = _col(_callf(modelfun, _shape_like(b, shp), X))
        return yv - yhat
    ok = ~np.isnan(yv)
    r = least_squares(lambda b: resid(b)[ok], b0, method='lm', xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=2000 * (b0.size + 1))
    b = r.x
    res = resid(b)
    J = -r.jac
    n, p = int(ok.sum()), b.size
    sse = float(np.sum(res[ok] ** 2))
    mse = sse / max(n - p, 1)
    try:
        covb = np.linalg.inv(J.T @ J) * mse
    except np.linalg.LinAlgError:
        covb = np.linalg.pinv(J.T @ J) * mse
    return b, shp, res, J, covb, mse, n, p

@bi('nlinfit')
def _b_nlinfit(X, y, modelfun, beta0, *a, nargout=1):
    b, shp, res, J, covb, mse, n, p = _nl_fit(X, y, modelfun, beta0)
    outs = [_shape_like(b, shp), _r(res.reshape(-1, 1)), _r(J), _r(covb), float(mse), MStruct({})]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('nlparci')
def _b_nlparci(beta, resid, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    alpha = float(_f(o.get('alpha', 0.05)))
    b = _col(beta)
    r = _nonan(_col(resid))
    n, p = r.size, b.size
    if 'covar' in o:
        se = np.sqrt(np.diag(np.asarray(_n(o['covar']), dtype=float)))
    elif 'jacobian' in o:
        J = np.asarray(_n(o['jacobian']), dtype=float)
        se = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)) * (r @ r) / (n - p))
    else:
        raise MError("nlparci needs 'covar' or 'jacobian'.")
    t = _sp_stats().t.ppf(1 - alpha / 2, n - p)
    return _r(np.column_stack([b - t * se, b + t * se]))

@bi('fitnlm')
def _b_fitnlm(X, y, modelfun, beta0, *a, nargout=1):
    b, shp, res, J, covb, mse, n, p = _nl_fit(X, y, modelfun, beta0)
    st = _sp_stats()
    se = np.sqrt(np.diag(covb))
    tst = b / se
    pv = 2 * st.t.sf(np.abs(tst), n - p)
    names = ['b%d' % (i + 1) for i in range(p)]
    yv = _col(y)[~np.isnan(_col(y))]
    sst = float(np.sum((yv - yv.mean()) ** 2))
    sse = mse * (n - p)
    r2 = 1 - sse / sst
    src = getattr(modelfun, 'src', '') or ''
    S = MStruct({'Coefficients': MStruct({'Estimate': _r(b.reshape(-1, 1)), 'SE': _r(se.reshape(-1, 1)), 'tStat': _r(tst.reshape(-1, 1)), 'pValue': _r(pv.reshape(-1, 1))}),
                 'MSE': mse, 'RMSE': math.sqrt(mse), 'Rsquared': MStruct({'Ordinary': r2, 'Adjusted': 1 - (1 - r2) * (n - 1) / (n - p)}),
                 'Residuals': MStruct({'Raw': _r(res.reshape(-1, 1))}), 'CoefficientCovariance': _r(covb), 'NumObservations': float(n), 'DFE': float(n - p)},
                {'model': 'lm', 'title': 'Nonlinear regression model:', 'formula': 'y ~ %s' % src, 'names': names, 'est': b, 'se': se, 't': tst, 'p': pv,
                 'n': n, 'dfe': n - p, 'rmse': math.sqrt(mse), 'r2': r2, 'r2a': 1 - (1 - r2) * (n - 1) / (n - p), 'F': np.nan, 'Fp': np.nan, 'const': True,
                 'b': b, 'nonlinear': True, 'fun': modelfun, 'shape': shp})
    return _tb_coef_table(S)

_predict_nl0 = _BI['predict']
@bi('predict')
def _b_predict_nl(mdl, Xn, *a, nargout=1):
    if type(mdl) is MStruct and type(mdl.h) is dict and mdl.h.get('nonlinear'):
        return _r(_col(_callf(mdl.h['fun'], _shape_like(mdl.h['b'], mdl.h['shape']), Xn)).reshape(-1, 1))
    return _predict_nl0(mdl, Xn, *a, nargout=nargout)

# ---- bootstrap and jackknife
def _boot_data(args):
    data = [a for a in args]
    n = _shape(data[0])[0] if _shape(data[0])[0] > 1 else _shape(data[0])[1]
    return data, n

def _take_rows(d, idx):
    A = np.asarray(_n(d))
    if A.ndim == 2 and A.shape[0] == 1 and A.shape[1] > 1:
        return _r(A[:, idx])
    return _r(A[idx])

@bi('bootstrp')
def _b_bootstrp(nboot, bootfun, *data, nargout=1):
    B = int(_f(nboot))
    data, n = _boot_data(list(data))
    out = []
    idxs = []
    for b in range(B):
        idx = _R.rs.randint(0, n, n)
        idxs.append(idx)
        v = _callf(bootfun, *[_take_rows(d, idx) for d in data])
        out.append(np.asarray(_n(v), dtype=float).ravel(order='F'))
    M = np.vstack(out)
    if nargout >= 2:
        return _r(M), _r(np.column_stack(idxs) + 1.0)
    return _r(M)

@bi('jackknife')
def _b_jackknife(fun, *data, nargout=1):
    data, n = _boot_data(list(data))
    out = []
    for i in range(n):
        idx = np.array([j for j in range(n) if j != i])
        out.append(np.asarray(_n(_callf(fun, *[_take_rows(d, idx) for d in data])), dtype=float).ravel(order='F'))
    return _r(np.vstack(out))

@bi('bootci')
def _b_bootci(nboot, bootfun_data, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    alpha = float(_f(o.get('alpha', 0.05)))
    typ = _s(o.get('type', 'bca')).lower()
    if type(bootfun_data) is MCell:
        items = list(bootfun_data.a.ravel(order='F'))
        fun, data = items[0], items[1:]
    else:
        fun = bootfun_data
        k = 0
        while k < len(a) and type(a[k]) is not str:
            k += 1
        data = list(a[:k])
        o = {_s(a[i]).lower(): a[i + 1] for i in range(k, len(a) - 1, 2) if type(a[i]) is str}
        alpha = float(_f(o.get('alpha', 0.05)))
        typ = _s(o.get('type', 'bca')).lower()
    if typ not in ('per', 'percentile', 'norm', 'normal', 'bca'):
        raise MError("bootci: type '%s' is not supported in this simulator (use 'bca', 'percentile' or 'normal')." % typ)
    B = int(_f(nboot))
    stat0 = np.asarray(_n(_callf(fun, *data)), dtype=float).ravel(order='F')
    boots = np.asarray(_n(_b_bootstrp(B, fun, *data)), dtype=float)
    st = _sp_stats()
    if typ in ('per', 'percentile'):
        lo = np.quantile(boots, alpha / 2, axis=0); hi = np.quantile(boots, 1 - alpha / 2, axis=0)
    elif typ in ('norm', 'normal'):
        se = boots.std(axis=0, ddof=1); bias = boots.mean(axis=0) - stat0
        z = st.norm.ppf(1 - alpha / 2)
        lo, hi = stat0 - bias - z * se, stat0 - bias + z * se
    else:
        z0 = st.norm.ppf(np.clip((boots < stat0).mean(axis=0) + 0.5 * (boots == stat0).mean(axis=0), 1e-10, 1 - 1e-10))
        jk = np.asarray(_n(_b_jackknife(fun, *data)), dtype=float)
        d = jk.mean(axis=0) - jk
        acc = np.sum(d ** 3, axis=0) / (6 * np.sum(d ** 2, axis=0) ** 1.5 + 1e-300)
        zl, zh = st.norm.ppf(alpha / 2), st.norm.ppf(1 - alpha / 2)
        pl = st.norm.cdf(z0 + (z0 + zl) / (1 - acc * (z0 + zl)))
        ph = st.norm.cdf(z0 + (z0 + zh) / (1 - acc * (z0 + zh)))
        lo = np.array([np.quantile(boots[:, k], pl[k]) for k in range(boots.shape[1])])
        hi = np.array([np.quantile(boots[:, k], ph[k]) for k in range(boots.shape[1])])
    ci = _r(np.vstack([lo, hi]))
    return (ci, _r(boots)) if nargout >= 2 else ci

# ---- statistical plots
@bi('qqplot')
def _b_qqplot(x, y=None, nargout=1):
    st = _sp_stats()
    X = np.sort(_nonan(_col(x)))
    n = X.size
    if y is None:
        q = st.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
        xs, ys = q, X
        xl, yl = 'Standard Normal Quantiles', 'Quantiles of Input Sample'
    else:
        Y = np.sort(_nonan(_col(y)))
        m = min(n, Y.size)
        xs = np.quantile(X, (np.arange(1, m + 1) - 0.5) / m); ys = np.quantile(Y, (np.arange(1, m + 1) - 0.5) / m)
        xl, yl = 'X Quantiles', 'Y Quantiles'
    _BI['plot'](_r(xs.reshape(1, -1)), _r(ys.reshape(1, -1)), '+', 'Color', np.array([[0, 0, 1.0]]), nargout=0)
    _BI['hold']('on', nargout=0)
    q1x, q3x = np.quantile(xs, [0.25, 0.75]); q1y, q3y = np.quantile(ys, [0.25, 0.75])
    slope = (q3y - q1y) / (q3x - q1x) if q3x != q1x else 0
    ends = np.array([xs.min(), xs.max()])
    _BI['plot'](_r(ends.reshape(1, -1)), _r((q1y + slope * (ends - q1x)).reshape(1, -1)), '-.r', nargout=0)
    _BI['hold']('off', nargout=0)
    _BI['xlabel'](xl, nargout=0); _BI['ylabel'](yl, nargout=0)
    _BI['title']('QQ Plot of Sample Data versus %s' % ('Standard Normal' if y is None else 'Distribution'), nargout=0)
    return None
_BI['normplot'] = lambda x, nargout=1: (_b_qqplot(x), _BI['title']('Normal Probability Plot', nargout=0))[0]

@bi('histfit')
def _b_histfit(x, nbins=None, dist='normal', nargout=1):
    X = _nonan(_col(x)); n = X.size
    nb = int(_f(nbins)) if nbins is not None and not (type(nbins) is np.ndarray and nbins.size == 0) else int(math.ceil(math.sqrt(n)))
    counts, edges = np.histogram(X, bins=nb)
    centers = (edges[:-1] + edges[1:]) / 2
    _BI['bar'](_r(centers.reshape(1, -1)), _r(counts.reshape(1, -1).astype(float)), 1.0, nargout=0)
    _BI['hold']('on', nargout=0)
    st = _sp_stats()
    xs = np.linspace(edges[0] - 0.5 * (edges[1] - edges[0]), edges[-1] + 0.5 * (edges[1] - edges[0]), 200)
    kind = _s(dist).lower()
    if kind in ('normal', 'norm'):
        pdf = st.norm.pdf(xs, X.mean(), X.std(ddof=1))
    else:
        pd_ = _BI['fitdist'](_r(X.reshape(-1, 1)), dist)
        pdf = pd_.h['frozen'].pdf(xs)
    _BI['plot'](_r(xs.reshape(1, -1)), _r((pdf * n * (edges[1] - edges[0])).reshape(1, -1)), '-r', 'LineWidth', 2.0, nargout=0)
    _BI['hold']('off', nargout=0)
    return None

@bi('boxplot')
def _b_boxplot(x, g=None, *a, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    if g is not None and not (type(g) is str):
        groups, names = _groups(x, g)
    else:
        if X.ndim == 1 or X.shape[0] == 1:
            X = X.reshape(-1, 1)
        groups = [_nonan(X[:, j]) for j in range(X.shape[1])]
        names = [str(j + 1) for j in range(X.shape[1])]
    _BI['hold']('on', nargout=0)
    blue = np.array([[0, 0, 1.0]]); red = np.array([[1.0, 0, 0]]); blk = np.array([[0, 0, 0.0]])
    for k, gv in enumerate(groups):
        if gv.size == 0:
            continue
        c = k + 1.0
        q1, med, q3 = np.quantile(gv, [0.25, 0.5, 0.75])
        iqr = q3 - q1
        lo_w = gv[gv >= q1 - 1.5 * iqr].min(); hi_w = gv[gv <= q3 + 1.5 * iqr].max()
        w = 0.25
        P = lambda xs, ys, *o: _BI['plot'](_r(np.array([xs], dtype=float)), _r(np.array([ys], dtype=float)), *o, nargout=0)
        P([c - w, c + w, c + w, c - w, c - w], [q1, q1, q3, q3, q1], '-', 'Color', blue)
        P([c - w, c + w], [med, med], '-', 'Color', red)
        P([c, c], [q3, hi_w], '--', 'Color', blk); P([c, c], [lo_w, q1], '--', 'Color', blk)
        P([c - w / 2, c + w / 2], [hi_w, hi_w], '-', 'Color', blk); P([c - w / 2, c + w / 2], [lo_w, lo_w], '-', 'Color', blk)
        out = gv[(gv < lo_w) | (gv > hi_w)]
        if out.size:
            P([c] * out.size, list(out), '+', 'Color', red)
    _BI['hold']('off', nargout=0)
    _BI['xlim'](np.array([[0.5, len(groups) + 0.5]]), nargout=0)
    _BI['xticks'](_r(np.arange(1, len(groups) + 1, dtype=float).reshape(1, -1)), nargout=0)
    _BI['xticklabels'](MCell(np.array([names], dtype=object)), nargout=0)
    return None

@bi('crosstab')
def _b_crosstab(x1, x2, nargout=1):
    def labels(v):
        if type(v) is MCell:
            return [str(t) for t in v.a.ravel(order='F')]
        return [_g(float(t), 10) for t in _col(v)]
    a, b = labels(x1), labels(x2)
    ua = sorted(set(a), key=lambda s: (float(s) if re.match(r'^-?[\d.]+$', s) else s) if True else s) if all(re.match(r'^-?[\d.e+-]+$', s) for s in a) else sorted(set(a))
    ub = sorted(set(b), key=lambda s: float(s)) if all(re.match(r'^-?[\d.e+-]+$', s) for s in b) else sorted(set(b))
    T = np.zeros((len(ua), len(ub)))
    for s, t in zip(a, b):
        T[ua.index(s), ub.index(t)] += 1
    E = np.outer(T.sum(axis=1), T.sum(axis=0)) / T.sum()
    chi = float(np.sum((T - E) ** 2 / np.where(E > 0, E, 1)))
    df = (len(ua) - 1) * (len(ub) - 1)
    p = float(_sp_stats().chi2.sf(chi, df)) if df > 0 else np.nan
    lab = np.empty((max(len(ua), len(ub)), 2), dtype=object)
    for i in range(lab.shape[0]):
        lab[i, 0] = ua[i] if i < len(ua) else np.zeros((0, 0))
        lab[i, 1] = ub[i] if i < len(ub) else np.zeros((0, 0))
    outs = [_r(T), chi, p, MCell(lab)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('grpstats')
def _b_grpstats(x, group, whichstats=None, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 2 and min(X.shape) > 1:
        cols = [_b_grpstats(_r(X[:, j].reshape(-1, 1)), group, whichstats, nargout=max(nargout, 1)) for j in range(X.shape[1])]
        if nargout <= 1:
            return _r(np.hstack([np.asarray(_n(c)) for c in cols]))
        cols = [c if type(c) is tuple else (c,) for c in cols]
        return tuple(_r(np.hstack([np.asarray(_n(c[k])) for c in cols])) if type(cols[0][k]) is not MCell else cols[0][k] for k in range(len(cols[0])))
    groups, names = _groups(x, group)
    stats = ['mean'] if whichstats is None else ([_s(whichstats)] if type(whichstats) is str else [_s(s) for s in whichstats.a.ravel(order='F')])
    fns = {'mean': np.mean, 'std': lambda v: v.std(ddof=1), 'var': lambda v: v.var(ddof=1), 'median': np.median, 'min': np.min, 'max': np.max,
           'numel': lambda v: float(v.size), 'sem': lambda v: v.std(ddof=1) / math.sqrt(v.size), 'range': lambda v: v.max() - v.min()}
    outs = []
    for s in stats:
        if s == 'gname':
            outs.append(MCell(np.array(names, dtype=object).reshape(-1, 1)))
        else:
            if s not in fns:
                raise MError("grpstats: statistic '%s' is not supported in this simulator." % s)
            outs.append(_r(np.array([fns[s](gv) for gv in groups]).reshape(-1, 1)))
    return tuple(outs[:max(nargout, 1)]) if nargout > 1 else outs[0]

# ---- unit-root tests (Dickey-Fuller distribution by Monte Carlo with a fixed seed)
def _df_regress(y, model, lags):
    dy = np.diff(y)
    T = y.size
    rows = []
    start = lags + 1
    Y = y[start:]
    cols = [y[start - 1:T - 1]]
    for i in range(1, lags + 1):
        cols.append(dy[start - 1 - i:T - 1 - i])
    if model in ('ard', 'ts'):
        cols.append(np.ones(Y.size))
    if model == 'ts':
        cols.append(np.arange(start + 1, T + 1, dtype=float))
    X = np.column_stack(cols)
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    e = Y - X @ b
    s2 = e @ e / (Y.size - X.shape[1])
    cov = s2 * np.linalg.inv(X.T @ X)
    return b, cov, e, X, Y

def _df_mc(model, T, kind='t1'):
    key = ('df', model, T, kind)
    if key in _MCCACHE:
        return _MCCACHE[key]
    rs = _mc_rs()
    R = 20000
    out = []
    chunk = max(1, 4_000_000 // (T + 1))
    done = 0
    while done < R:
        k = min(chunk, R - done)
        y = np.cumsum(rs.standard_normal((k, T + 1)), axis=1)
        Yl, Yc = y[:, :-1], y[:, 1:]
        n = T
        if model == 'ar':
            Xs = [Yl]
        elif model == 'ard':
            Xs = [Yl, np.ones_like(Yl)]
        else:
            Xs = [Yl, np.ones_like(Yl), np.broadcast_to(np.arange(1, n + 1, dtype=float), Yl.shape)]
        X = np.stack(Xs, axis=2)                      # k x n x p
        XtX = np.einsum('kni,knj->kij', X, X)
        Xty = np.einsum('kni,kn->ki', X, Yc)
        b = np.linalg.solve(XtX, Xty[..., None])[..., 0]
        e = Yc - np.einsum('kni,ki->kn', X, b)
        s2 = np.sum(e * e, axis=1) / (n - X.shape[2])
        inv = np.linalg.inv(XtX)
        se = np.sqrt(s2 * inv[:, 0, 0])
        stat = (b[:, 0] - 1) / se if kind == 't1' else n * (b[:, 0] - 1)
        out.append(stat); done += k
    sims = np.sort(np.concatenate(out))
    _MCCACHE[key] = sims
    return sims

def _ur_common(y, a, name):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    model = _s(o.get('model', 'AR')).lower()
    lags = int(_f(o.get('lags', 0)))
    alpha = float(_f(o.get('alpha', 0.05)))
    test = _s(o.get('test', 't1')).lower()
    if model not in ('ar', 'ard', 'ts'):
        raise MError("%s: model must be 'AR', 'ARD' or 'TS'." % name)
    yv = _nonan(_col(y))
    return yv, model, lags, alpha, test

def _ur_pval(stat, model, T, test, alpha):
    sims = _df_mc(model, T, test)
    p = float(np.searchsorted(sims, stat, side='right') / sims.size)
    if p < 0.001:
        _warn('Test statistic #1 below tabulated critical values: maximum p-value = 0.001 reported.'); p = 0.001
    if p > 0.999:
        _warn('Test statistic #1 above tabulated critical values: minimum p-value = 0.999 reported.'); p = 0.999
    cv = float(np.quantile(sims, alpha))
    return p, cv

@bi('adftest')
def _b_adftest(y, *a, nargout=1):
    yv, model, lags, alpha, test = _ur_common(y, a, 'adftest')
    b, cov, e, X, Y = _df_regress(yv, model, lags)
    T = Y.size
    if test == 't1':
        stat = (b[0] - 1) / math.sqrt(cov[0, 0])
    elif test == 't2':
        stat = T * (b[0] - 1) / (1 - np.sum(b[1:1 + lags]))
    else:
        raise MError("adftest: test '%s' is not supported in this simulator (use 't1' or 't2')." % test)
    p, cv = _ur_pval(stat, model, T, test, alpha)
    reg = MStruct({'num': float(T), 'coeff': _r(b.reshape(-1, 1)), 'se': _r(np.sqrt(np.diag(cov)).reshape(-1, 1)), 'res': _r(e.reshape(-1, 1))})
    outs = [float(stat < cv), p, float(stat), cv, reg]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('pptest')
def _b_pptest(y, *a, nargout=1):
    yv, model, lags, alpha, test = _ur_common(y, a, 'pptest')
    b, cov, e, X, Y = _df_regress(yv, model, 0)
    T = Y.size
    s2 = e @ e / (T - X.shape[1])
    g0 = e @ e / T
    lam2 = g0
    for j in range(1, lags + 1):
        gj = e[j:] @ e[:-j] / T
        lam2 += 2 * (1 - j / (lags + 1)) * gj
    se = math.sqrt(cov[0, 0])
    tstat = (b[0] - 1) / se
    if test == 't1':
        stat = math.sqrt(g0 / lam2) * tstat - 0.5 * (lam2 - g0) / math.sqrt(lam2) * (T * se / math.sqrt(s2))
    else:
        stat = T * (b[0] - 1) - 0.5 * (T * se) ** 2 / s2 * (lam2 - g0)
    p, cv = _ur_pval(stat, model, T, test, alpha)
    outs = [float(stat < cv), p, float(stat), cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kpsstest')
def _b_kpsstest(y, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    trend = _t(o.get('trend', True))
    lags = int(_f(o.get('lags', 0)))
    alpha = float(_f(o.get('alpha', 0.05)))
    yv = _nonan(_col(y)); T = yv.size
    X = np.column_stack([np.ones(T), np.arange(1, T + 1, dtype=float)]) if trend else np.ones((T, 1))
    b, *_ = np.linalg.lstsq(X, yv, rcond=None)
    e = yv - X @ b
    S = np.cumsum(e)
    lam2 = e @ e / T
    for j in range(1, lags + 1):
        lam2 += 2 * (1 - j / (lags + 1)) * (e[j:] @ e[:-j]) / T
    stat = float(np.sum(S ** 2) / (T * T * lam2))
    alphas = np.array([0.01, 0.025, 0.05, 0.10])
    cvs = np.array([0.216, 0.176, 0.146, 0.119]) if trend else np.array([0.739, 0.574, 0.463, 0.347])
    if stat >= cvs[0]:
        p = 0.01; _warn('Test statistic #1 above tabulated critical values: minimum p-value = 0.01 reported.')
    elif stat <= cvs[-1]:
        p = 0.1; _warn('Test statistic #1 below tabulated critical values: maximum p-value = 0.1 reported.')
    else:
        p = float(np.interp(stat, cvs[::-1], alphas[::-1]))
    cv = float(np.interp(alpha, alphas, cvs))
    outs = [float(stat > cv), p, stat, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lbqtest')
def _b_lbqtest(res, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    e = _nonan(_col(res)); T = e.size
    L = int(_f(o.get('lags', min(20, T - 1))))
    dof = float(_f(o.get('dof', L)))
    alpha = float(_f(o.get('alpha', 0.05)))
    ec = e - e.mean()
    c0 = ec @ ec / T
    rho = np.array([(ec[k:] @ ec[:-k]) / T / c0 for k in range(1, L + 1)])
    Q = float(T * (T + 2) * np.sum(rho ** 2 / (T - np.arange(1, L + 1))))
    st = _sp_stats()
    p = float(st.chi2.sf(Q, dof)); cv = float(st.chi2.ppf(1 - alpha, dof))
    outs = [float(Q > cv), p, Q, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('archtest')
def _b_archtest(res, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    e2 = _nonan(_col(res)) ** 2
    L = int(_f(o.get('lags', 1)))
    alpha = float(_f(o.get('alpha', 0.05)))
    Y = e2[L:]
    X = np.column_stack([np.ones(Y.size)] + [e2[L - k:e2.size - k] for k in range(1, L + 1)])
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    r = Y - X @ b
    R2 = 1 - (r @ r) / np.sum((Y - Y.mean()) ** 2)
    stat = float(Y.size * R2)
    st = _sp_stats()
    p = float(st.chi2.sf(stat, L)); cv = float(st.chi2.ppf(1 - alpha, L))
    outs = [float(stat > cv), p, stat, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---- GARCH(P,Q)
@bi('garch')
def _b_garch(*a, nargout=1):
    if len(a) >= 2 and type(a[0]) is not str:
        P, Q = int(_f(a[0])), int(_f(a[1])); rest = a[2:]
    else:
        P, Q, rest = 0, 0, a
    o = {_s(rest[i]).lower(): rest[i + 1] for i in range(0, len(rest) - 1, 2) if type(rest[i]) is str}
    if 'garchlags' in o: P = int(max(_flat(o['garchlags'])))
    if 'archlags' in o: Q = int(max(_flat(o['archlags'])))
    def cellvals(v):
        if type(v) is MCell:
            return [float(_f(t)) for t in v.a.ravel(order='F')]
        return [float(t) for t in np.asarray(_n(v), dtype=float).ravel(order='F')]
    gv = cellvals(o['garch']) if 'garch' in o else None
    av = cellvals(o['arch']) if 'arch' in o else None
    if gv is not None and 'garchlags' not in o: P = len(gv)
    if av is not None and 'archlags' not in o: Q = len(av)
    offset = o.get('offset', 0.0)
    est_offset = type(offset) is not str and np.isnan(float(_f(offset)))
    def nanc(n):
        c = np.empty((1, n), dtype=object)
        for i in range(n):
            c[0, i] = np.nan
        return MCell(c)
    f = {'Description': 'GARCH(%d,%d) Conditional Variance Model%s (Gaussian Distribution)' % (P, Q, ' with Offset' if est_offset else ''),
         'Distribution': MStruct({'Name': 'Gaussian'}), 'P': float(P), 'Q': float(Q), 'Constant': np.nan, 'GARCH': nanc(P), 'ARCH': nanc(Q),
         'Offset': np.nan if est_offset else float(_f(offset))}
    def cellrow(vals):
        c = np.empty((1, len(vals)), dtype=object)
        for i, x in enumerate(vals):
            c[0, i] = float(x)
        return MCell(c)
    if gv is not None: f['GARCH'] = cellrow(gv)
    if av is not None: f['ARCH'] = cellrow(av)
    if 'constant' in o: f['Constant'] = float(_f(o['constant']))
    return MStruct(f, {'model': 'garch', 'P': P, 'Q': Q, 'est_offset': est_offset, 'offset': 0.0 if est_offset else float(_f(offset)), 'est': False})

def _garch_filter(e, k, g, al):
    T = e.size
    P, Q = len(g), len(al)
    v0 = float(np.mean(e * e))
    sig2 = np.zeros(T)
    for t in range(T):
        s = k
        for i in range(P):
            s += g[i] * (sig2[t - i - 1] if t - i - 1 >= 0 else v0)
        for j in range(Q):
            s += al[j] * (e[t - j - 1] ** 2 if t - j - 1 >= 0 else v0)
        sig2[t] = s
    return sig2

def _garch_nll(theta, y, P, Q, est_off, off):
    k = theta[0]; g = theta[1:1 + P]; al = theta[1 + P:1 + P + Q]
    mu = theta[1 + P + Q] if est_off else off
    if k <= 0 or np.any(g < 0) or np.any(al < 0) or np.sum(g) + np.sum(al) >= 1:
        return 1e10
    e = y - mu
    s2 = _garch_filter(e, k, g, al)
    if np.any(s2 <= 0):
        return 1e10
    return 0.5 * np.sum(np.log(2 * np.pi * s2) + e * e / s2)

def _garch_estimate(Mdl, y, *a, nargout=1):
    from scipy.optimize import minimize
    h = Mdl.h
    P, Q = h['P'], h['Q']
    yv = _nonan(_col(y))
    v = float(np.var(yv))
    th0 = np.concatenate([[v * 0.1], np.full(P, 0.8 / max(P, 1)) if P else [], np.full(Q, 0.1 / max(Q, 1)) if Q else [], [np.mean(yv)] if h['est_offset'] else []])
    f = lambda th: _garch_nll(th, yv, P, Q, h['est_offset'], h['offset'])
    cons = [{'type': 'ineq', 'fun': lambda th: 1 - 1e-6 - np.sum(th[1:1 + P + Q])}]
    bnds = [(1e-12, None)] + [(0, 1)] * (P + Q) + ([(None, None)] if h['est_offset'] else [])
    r = minimize(f, th0, method='SLSQP', bounds=bnds, constraints=cons, options={'maxiter': 2000, 'ftol': 1e-12})
    r2 = minimize(f, r.x, method='Nelder-Mead', options={'maxiter': 20000, 'xatol': 1e-12, 'fatol': 1e-12})
    th = r2.x if r2.fun < r.fun else r.x
    k_ = len(th)
    Hm = np.zeros((k_, k_))
    hs = np.maximum(np.abs(th), 1e-4) * 1e-4
    f0 = f(th)
    for i in range(k_):
        for j in range(i, k_):
            ei = np.zeros(k_); ej = np.zeros(k_); ei[i] = hs[i]; ej[j] = hs[j]
            Hm[i, j] = Hm[j, i] = (f(th + ei + ej) - f(th + ei - ej) - f(th - ei + ej) + f(th - ei - ej)) / (4 * hs[i] * hs[j])
    try:
        se = np.sqrt(np.clip(np.diag(np.linalg.inv(Hm)), 0, None))
    except np.linalg.LinAlgError:
        se = np.full(k_, np.nan)
    def cellrow(vals):
        c = np.empty((1, len(vals)), dtype=object)
        for i, x in enumerate(vals):
            c[0, i] = float(x)
        return MCell(c)
    fo = dict(Mdl.f)
    fo['Constant'] = float(th[0]); fo['GARCH'] = cellrow(th[1:1 + P]); fo['ARCH'] = cellrow(th[1 + P:1 + P + Q])
    if h['est_offset']:
        fo['Offset'] = float(th[-1])
    names = ['Constant'] + ['GARCH{%d}' % (i + 1) for i in range(P)] + ['ARCH{%d}' % (j + 1) for j in range(Q)] + (['Offset'] if h['est_offset'] else [])
    hh = dict(h)
    hh.update({'est': True, 'theta': th, 'se': se, 'names': names, 'logL': -float(f0), 'y': yv, 'n': yv.size,
               'k': float(th[0]), 'g': th[1:1 + P], 'al': th[1 + P:1 + P + Q], 'mu': float(th[-1]) if h['est_offset'] else h['offset']})
    E = MStruct(fo, hh)
    outs = [E, _r(np.diag(se ** 2)), -float(f0)]
    return tuple(outs[:nargout]) if nargout > 1 else E

def _garch_summarize(M, nargout=1):
    h = M.h
    tst = h['theta'] / h['se']
    pv = 2 * _sp_stats().norm.sf(np.abs(tst))
    k = len(h['theta'])
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['n'], '    Number of Estimated Parameters: %d' % k,
             '    LogLikelihood: %.6g' % h['logL'], '    AIC: %.6g' % (2 * k - 2 * h['logL']), '    BIC: %.6g' % (k * math.log(h['n']) - 2 * h['logL']), '',
             '                 Value      StandardError    TStatistic      PValue  ', '                ________    _____________    __________    __________', '']
    for nm, v, s_, t_, p_ in zip(h['names'], h['theta'], h['se'], tst, pv):
        lines.append('    ' + nm.ljust(10) + '%12.6g %14.6g %13.4g %13.4g' % (v, s_, t_, p_))
    _out('\n'.join(lines) + '\n\n')

def _garch_infer(M, y, *a, nargout=1):
    k, g, al, mu = _gp(M)
    yv = _col(y)
    s2 = _garch_filter(yv - mu, k, g, al)
    nll = 0.5 * np.sum(np.log(2 * np.pi * s2) + (yv - mu) ** 2 / s2)
    return (_r(s2.reshape(-1, 1)), -float(nll)) if nargout >= 2 else _r(s2.reshape(-1, 1))

def _garch_forecast(M, H, y=None, *a, nargout=1):
    k, g, al, mu = _gp(M)
    Hn = int(_f(H))
    args = ([y] if y is not None else []) + list(a)
    o = {_s(args[i]).lower(): args[i + 1] for i in range(0, len(args) - 1, 2) if type(args[i]) is str}
    if y is not None and type(y) is not str:
        yv = _col(y)
    elif 'y0' in o:
        yv = _col(o['y0'])
    else:
        yv = None
    if yv is not None:
        e = yv - mu
        s2 = list(_garch_filter(e, k, g, al)); e2 = list(e * e)
    else:
        u = k / max(1e-12, 1 - np.sum(g) - np.sum(al))
        s2 = [u] * max(len(g), 1); e2 = [u] * max(len(al), 1)
    out = []
    for t in range(Hn):
        s = k
        for i, gi in enumerate(g):
            s += gi * s2[-1 - i]
        for j, aj in enumerate(al):
            s += aj * e2[-1 - j]
        out.append(s)
        s2.append(s); e2.append(s)          # E[e^2] = sigma^2 in the future
    return _r(np.array(out).reshape(-1, 1))

def _garch_simulate(M, n, *a, nargout=1):
    kk, gg, aa, mu = _gp(M)
    h = {'k': kk, 'g': gg, 'al': aa, 'mu': mu}
    T = int(_f(n))
    burn = 500
    P, Q = len(h['g']), len(h['al'])
    uncond = h['k'] / max(1e-12, 1 - np.sum(h['g']) - np.sum(h['al']))
    s2 = [uncond] * max(P, 1); e = [0.0] * max(Q, 1)
    V, Y = [], []
    for t in range(T + burn):
        s = h['k'] + sum(h['g'][i] * s2[-1 - i] for i in range(P)) + sum(h['al'][j] * e[-1 - j] ** 2 for j in range(Q))
        et = math.sqrt(s) * _R.rs.standard_normal()
        s2.append(s); e.append(et)
        V.append(s); Y.append(et + h['mu'])
    V, Y = np.array(V[burn:]), np.array(Y[burn:])
    return (_r(V.reshape(-1, 1)), _r(Y.reshape(-1, 1))) if nargout >= 2 else _r(V.reshape(-1, 1))

def _gp(M):
    # current parameters from the visible properties (so Mdl.Constant = ... edits count)
    f = M.f
    def vals(v):
        if type(v) is MCell:
            return np.array([float(_f(t)) for t in v.a.ravel(order='F')])
        return np.asarray(_n(v), dtype=float).ravel(order='F')
    k = float(_f(f['Constant'])); g = vals(f['GARCH']); al = vals(f['ARCH'])
    mu = f.get('Offset', 0.0); mu = float(_f(mu))
    if np.isnan(k) or np.any(np.isnan(g)) or np.any(np.isnan(al)) or np.isnan(mu):
        raise MError('The model has unknown (NaN) parameters: estimate it first or set Constant, GARCH, ARCH and Offset.')
    return k, g, al, mu

def _is_garch(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'garch'

for _gname, _gfn in (('estimate', _garch_estimate), ('summarize', _garch_summarize), ('infer', _garch_infer), ('forecast', _garch_forecast), ('simulate', _garch_simulate)):
    def _mkg(base, fn):
        return lambda *a, nargout=1: fn(*a, nargout=nargout) if (a and _is_garch(a[0])) else base(*a, nargout=nargout)
    _BI[_gname] = _mkg(_BI[_gname], _gfn)

_dispstr_g0 = _dispstr
def _dispstr(name, x):
    if _is_garch(x):
        h = x.h
        if not any(isinstance(v, float) and np.isnan(v) for v in [x.f.get('Constant')]) and not h.get('est'):
            try:
                k, g, al, mu = _gp(x)
                h = dict(h, est=True, k=k, g=g, al=al, mu=mu, P=len(g), Q=len(al))
            except MError:
                pass
        if h.get('est'):
            lines = ['%s = ' % name, '', '  garch with properties:', '', '     Description: "%s"' % x.f['Description'], '               P: %d' % h['P'], '               Q: %d' % h['Q'],
                     '        Constant: %s' % _g(h['k'], 5)] + ['           GARCH{%d}: %s' % (i + 1, _g(v, 5)) for i, v in enumerate(h['g'])] + \
                    ['            ARCH{%d}: %s' % (j + 1, _g(v, 5)) for j, v in enumerate(h['al'])] + ['          Offset: %s' % _g(h['mu'], 5)]
        else:
            lines = ['%s = ' % name, '', '  garch with properties:', '', '     Description: "%s"' % x.f['Description'], '               P: %d' % h['P'], '               Q: %d' % h['Q'],
                     '        Constant: NaN', '           GARCH: {%s}' % ' '.join(['NaN'] * h['P']), '            ARCH: {%s}' % ' '.join(['NaN'] * h['Q']),
                     '          Offset: %s' % ('NaN' if h['est_offset'] else _g(h['offset'], 5))]
        return '\n'.join(lines) + '\n\n'
    return _dispstr_g0(name, x)

_class_g0 = _class
def _class(x):
    if _is_garch(x):
        return 'garch'
    return _class_g0(x)

_init_ns()
