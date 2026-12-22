
# =====================================================================================
# STATISTICS AND ECONOMETRICS (subset of the Statistics and Machine Learning / Econometrics toolboxes)
# =====================================================================================
def _st():
    return _sp_stats()

def _vec_or_cols(x):
    """data as 2-D float array with observations in rows (row vectors become columns)"""
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 0:
        X = X.reshape(1, 1)
    row = X.ndim == 2 and X.shape[0] == 1
    if row:
        X = X.T
    return X, row

def _colstat(x, f, dim=None):
    X = np.asarray(_n(x), dtype=float)
    if X.ndim < 2:
        X = X.reshape(1, -1)
    ax = (0 if X.shape[0] != 1 else 1) if dim is None else int(_f(dim)) - 1
    r = np.apply_along_axis(f, ax, X)
    r = np.expand_dims(r, ax)
    return _r(r)

# ---- discrete and extra continuous distributions
def _dist2(name, fn):
    @bi(name)
    def _b(x, *p, nargout=1):
        with np.errstate(all='ignore'):
            return _r(np.asarray(fn(np.asarray(_n(x), dtype=float), *[np.asarray(_n(v), dtype=float) for v in p]), dtype=float))
    return _b
_dist2('fpdf', lambda x, a, b: _st().f.pdf(x, a, b))
_dist2('poisspdf', lambda x, l: np.where(np.floor(x) == x, _st().poisson.pmf(x, l), 0.0))
_dist2('poisscdf', lambda x, l: _st().poisson.cdf(np.floor(x), l))
_dist2('poissinv', lambda p, l: _st().poisson.ppf(p, l))
_dist2('binopdf', lambda x, n, p: np.where(np.floor(x) == x, _st().binom.pmf(x, n, p), 0.0))
_dist2('binocdf', lambda x, n, p: _st().binom.cdf(np.floor(x), n, p))
_dist2('binoinv', lambda y, n, p: _st().binom.ppf(y, n, p))
_dist2('geopdf', lambda x, p: _st().geom.pmf(x + 1, p))
_dist2('nbinpdf', lambda x, r, p: _st().nbinom.pmf(x, r, p))
_dist2('evpdf', lambda x, mu=0.0, s=1.0: _st().gumbel_l.pdf(x, mu, s))
_dist2('wblpdf', lambda x, a=1.0, b=1.0: _st().weibull_min.pdf(x, b, scale=a))
_dist2('wblcdf', lambda x, a=1.0, b=1.0: _st().weibull_min.cdf(x, b, scale=a))
if 'logncdf' not in _BI:
    _dist2('logncdf', lambda x, mu=0.0, s=1.0: _st().lognorm.cdf(x, s, scale=np.exp(mu)))
if 'logninv' not in _BI:
    _dist2('logninv', lambda p, mu=0.0, s=1.0: _st().lognorm.ppf(p, s, scale=np.exp(mu)))
if 'gamcdf' not in _BI:
    _dist2('gamcdf', lambda x, a, b=1.0: _st().gamma.cdf(x, a, scale=b))
if 'gaminv' not in _BI:
    _dist2('gaminv', lambda p, a, b=1.0: _st().gamma.ppf(p, a, scale=b))
if 'betacdf' not in _BI:
    _dist2('betacdf', lambda x, a, b: _st().beta.cdf(x, a, b))
if 'betainv' not in _BI:
    _dist2('betainv', lambda p, a, b: _st().beta.ppf(p, a, b))
if 'expcdf' not in _BI:
    _dist2('expcdf', lambda x, mu=1.0: _st().expon.cdf(x, scale=mu))
if 'expinv' not in _BI:
    _dist2('expinv', lambda p, mu=1.0: _st().expon.ppf(p, scale=mu))
if 'finv' not in _BI:
    _dist2('finv', lambda p, a, b: _st().f.ppf(p, a, b))

# ---- random numbers (same generator as rand/randn)
def _rnd(name, draw, nparams):
    @bi(name)
    def _b(*a, nargout=1):
        ps = [np.asarray(_n(v), dtype=float) for v in a[:nparams]]
        if len(a) > nparams:
            shp, _ = _sizeargs(a[nparams:])
        else:
            shp = np.broadcast(*ps).shape if ps else (1, 1)
            if len(shp) < 2:
                shp = (1, 1) if not shp else (1,) + tuple(shp)
        n = int(np.prod(shp))
        bp = [np.broadcast_to(p, shp).ravel(order='F') if p.size > 1 else np.full(n, float(p.reshape(-1)[0])) for p in ps]
        out = draw(_R.rs, n, *bp)
        return _r(np.asarray(out, dtype=float).reshape(shp, order='F'))
    return _b
_rnd('exprnd', lambda rs, n, mu: rs.exponential(mu, n), 1)
_rnd('gamrnd', lambda rs, n, a, b: rs.gamma(a, b, n), 2)
_rnd('betarnd', lambda rs, n, a, b: rs.beta(a, b, n), 2)
_rnd('lognrnd', lambda rs, n, mu, s: rs.lognormal(mu, s, n), 2)
_rnd('binornd', lambda rs, n, N, p: rs.binomial(N.astype(int), p, n), 2)
_rnd('poissrnd', lambda rs, n, l: rs.poisson(l, n), 1)
_rnd('trnd', lambda rs, n, v: rs.standard_t(v, n), 1)
_rnd('chi2rnd', lambda rs, n, v: rs.chisquare(v, n), 1)
_rnd('geornd', lambda rs, n, p: rs.geometric(p, n) - 1, 1)
_rnd('wblrnd', lambda rs, n, a, b: a * rs.weibull(b, n), 2)
_rnd('frnd', lambda rs, n, a, b: rs.f(a, b, n), 2)

@bi('mvnrnd')
def _b_mvnrnd(mu, sigma, n=None, nargout=1):
    M = np.atleast_2d(np.asarray(_n(mu), dtype=float))
    S = np.asarray(_n(sigma), dtype=float)
    if M.shape[0] == 1 and M.shape[1] != S.shape[0] and M.shape[0] == S.shape[0]:
        M = M.T
    d = S.shape[0]
    if M.shape[1] != d:
        M = M.reshape(1, d)
    rows = int(_f(n)) if n is not None else M.shape[0]
    if M.shape[0] == 1:
        M = np.repeat(M, rows, axis=0)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        w, V = np.linalg.eigh(S)
        if np.min(w) < -1e-10 * max(1.0, np.max(np.abs(w))):
            raise MError('SIGMA must be a positive semi-definite matrix.')
        L = V @ np.diag(np.sqrt(np.clip(w, 0, None)))
    Z = _R.nrm((rows, d))
    return _r(M + Z @ L.T)

# ---- probability distribution objects
_DISTS = {
    'normal': (('mu', 0.0), ('sigma', 1.0)), 'lognormal': (('mu', 0.0), ('sigma', 1.0)), 'exponential': (('mu', 1.0),),
    'gamma': (('a', 1.0), ('b', 1.0)), 'beta': (('a', 1.0), ('b', 1.0)), 'uniform': (('Lower', 0.0), ('Upper', 1.0)),
    't': (('nu', 1.0),), 'tlocationscale': (('mu', 0.0), ('sigma', 1.0), ('nu', 5.0)), 'poisson': (('lambda', 1.0),),
    'binomial': (('N', 1.0), ('p', 0.5)), 'weibull': (('A', 1.0), ('B', 1.0)), 'logistic': (('mu', 0.0), ('sigma', 1.0)),
    'extremevalue': (('mu', 0.0), ('sigma', 1.0)), 'chisquare': (('nu', 1.0),),
}
_DNAMES = {'normal': 'Normal', 'lognormal': 'Lognormal', 'exponential': 'Exponential', 'gamma': 'Gamma', 'beta': 'Beta', 'uniform': 'Uniform',
           't': 't', 'tlocationscale': 'tLocationScale', 'poisson': 'Poisson', 'binomial': 'Binomial', 'weibull': 'Weibull',
           'logistic': 'Logistic', 'extremevalue': 'ExtremeValue', 'chisquare': 'ChiSquare'}

def _frozen(kind, p):
    s = _st()
    if kind == 'normal': return s.norm(p['mu'], p['sigma'])
    if kind == 'lognormal': return s.lognorm(p['sigma'], scale=math.exp(p['mu']))
    if kind == 'exponential': return s.expon(scale=p['mu'])
    if kind == 'gamma': return s.gamma(p['a'], scale=p['b'])
    if kind == 'beta': return s.beta(p['a'], p['b'])
    if kind == 'uniform': return s.uniform(p['Lower'], p['Upper'] - p['Lower'])
    if kind == 't': return s.t(p['nu'])
    if kind == 'tlocationscale': return s.t(p['nu'], p['mu'], p['sigma'])
    if kind == 'poisson': return s.poisson(p['lambda'])
    if kind == 'binomial': return s.binom(int(p['N']), p['p'])
    if kind == 'weibull': return s.weibull_min(p['B'], scale=p['A'])
    if kind == 'logistic': return s.logistic(p['mu'], p['sigma'])
    if kind == 'extremevalue': return s.gumbel_l(p['mu'], p['sigma'])
    if kind == 'chisquare': return s.chi2(p['nu'])
    raise MError("Unrecognized distribution name: '%s'." % kind)

def _dkind(name):
    n = _s(name).lower().replace(' ', '')
    alias = {'norm': 'normal', 'logn': 'lognormal', 'exp': 'exponential', 'gam': 'gamma', 'unif': 'uniform', 'poiss': 'poisson',
             'bino': 'binomial', 'wbl': 'weibull', 'ev': 'extremevalue', 'chi2': 'chisquare', 'tls': 'tlocationscale'}
    n = alias.get(n, n)
    if n not in _DISTS:
        raise MError("Unrecognized distribution name: '%s'." % _s(name))
    return n

def _mkdist(kind, params, data=None):
    f = {'DistributionName': _DNAMES[kind]}
    for k, v in params.items():
        f[k] = float(v)
    s = MStruct(f, {'dist': kind, 'frozen': _frozen(kind, params), 'n': None if data is None else int(data)})
    return s

def _isdist(x):
    return type(x) is MStruct and type(x.h) is dict and 'dist' in x.h

@bi('makedist')
def _b_makedist(name='Normal', *a, nargout=1):
    kind = _dkind(name)
    params = dict(_DISTS[kind])
    for i in range(0, len(a) - 1, 2):
        key = _s(a[i])
        match = [k for k in params if k.lower() == key.lower()]
        if not match:
            raise MError("'%s' is not a parameter of the %s distribution." % (key, _DNAMES[kind]))
        params[match[0]] = _f(a[i + 1])
    return _mkdist(kind, params)

@bi('fitdist')
def _b_fitdist(x, name, *a, nargout=1):
    kind = _dkind(name)
    d = np.asarray(_n(x), dtype=float).ravel()
    d = d[~np.isnan(d)]
    s = _st()
    n = d.size
    if kind == 'normal':
        p = {'mu': d.mean(), 'sigma': d.std(ddof=1)}
    elif kind == 'lognormal':
        l = np.log(d); p = {'mu': l.mean(), 'sigma': l.std(ddof=1)}
    elif kind == 'exponential':
        p = {'mu': d.mean()}
    elif kind == 'poisson':
        p = {'lambda': d.mean()}
    elif kind == 'gamma':
        a_, loc, sc = s.gamma.fit(d, floc=0); p = {'a': a_, 'b': sc}
    elif kind == 'beta':
        a_, b_, loc, sc = s.beta.fit(d, floc=0, fscale=1); p = {'a': a_, 'b': b_}
    elif kind == 'weibull':
        c, loc, sc = s.weibull_min.fit(d, floc=0); p = {'A': sc, 'B': c}
    elif kind == 'uniform':
        p = {'Lower': d.min(), 'Upper': d.max()}
    elif kind == 'logistic':
        mu, sg = s.logistic.fit(d); p = {'mu': mu, 'sigma': sg}
    elif kind == 'extremevalue':
        mu, sg = s.gumbel_l.fit(d); p = {'mu': mu, 'sigma': sg}
    elif kind == 'tlocationscale':
        nu, mu, sg = s.t.fit(d); p = {'mu': mu, 'sigma': sg, 'nu': nu}
    else:
        raise MError('fitdist does not support the %s distribution in this simulator.' % _DNAMES[kind])
    return _mkdist(kind, p, n)

def _dist_or_name(fname, args, method):
    if args and _isdist(args[0]):
        fr = args[0].h['frozen']
        return fr, list(args[1:])
    if args and type(args[0]) is str:
        kind = _dkind(args[0])
        x = args[1]
        ps = dict(_DISTS[kind])
        for k, v in zip(list(ps.keys()), args[2:]):
            ps[k] = _f(v)
        return _frozen(kind, ps), [x]
    raise MError('%s: first argument must be a probability distribution object or a distribution name.' % fname)

def _dmeth(name, method):
    @bi(name)
    def _b(*a, nargout=1):
        fr, rest = _dist_or_name(name, a, method)
        x = np.asarray(_n(rest[0]), dtype=float)
        disc = hasattr(fr.dist, 'pmf')
        m = 'pmf' if (method == 'pdf' and disc) else method
        with np.errstate(all='ignore'):
            r = getattr(fr, m)(x)
        return _r(np.asarray(r, dtype=float))
    return _b
_dmeth('pdf', 'pdf')
_dmeth('cdf', 'cdf')
_dmeth('icdf', 'ppf')

@bi('random')
def _b_random(*a, nargout=1):
    if a and type(a[0]) is str:
        kind = _dkind(a[0])
        ps = dict(_DISTS[kind])
        keys = list(ps.keys())
        np_ = len(keys)
        for k, v in zip(keys, a[1:1 + np_]):
            ps[k] = _f(v)
        fr, rest = _frozen(kind, ps), list(a[1 + np_:])
    elif a and _isdist(a[0]):
        fr, rest = a[0].h['frozen'], list(a[1:])
    else:
        raise MError('random: first argument must be a probability distribution object or a distribution name.')
    shp, _ = _sizeargs(rest) if rest else ((1, 1), [])
    n = int(np.prod(shp))
    r = np.asarray(fr.rvs(size=n, random_state=_R.rs), dtype=float).reshape(shp, order='F')
    return _r(r)

for _nm, _meth in (('mean', 'mean'), ('std', 'std'), ('var', 'var'), ('median', 'median')):
    def _wrapd(base, meth):
        def w(x, *a, nargout=1):
            if _isdist(x):
                return float(getattr(x.h['frozen'], meth)())
            return base(x, *a, nargout=nargout)
        return w
    _BI[_nm] = _wrapd(_BI[_nm], _meth)

@bi('paramci')
def _b_paramci(pd, nargout=1):
    raise MError('paramci is not available in this simulator.')

# ---- descriptive statistics
@bi('skewness')
def _b_skewness(x, flag=1.0, dim=None, nargout=1):
    bias = _f(flag) == 1
    return _colstat(x, lambda c: _st().skew(c[~np.isnan(c)], bias=bias), dim)

@bi('kurtosis')
def _b_kurtosis(x, flag=1.0, dim=None, nargout=1):
    bias = _f(flag) == 1
    return _colstat(x, lambda c: _st().kurtosis(c[~np.isnan(c)], fisher=False, bias=bias), dim)

@bi('zscore')
def _b_zscore(x, flag=0.0, dim=None, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    ax = (0 if X.shape[0] != 1 else 1) if dim is None else int(_f(dim)) - 1
    mu = X.mean(axis=ax, keepdims=True)
    sd = X.std(axis=ax, ddof=0 if _f(flag) == 1 else 1, keepdims=True)
    Z = (X - mu) / np.where(sd == 0, 1.0, sd)
    if nargout >= 3: return _r(Z), _r(mu), _r(sd)
    if nargout == 2: return _r(Z), _r(mu)
    return _r(Z)

@bi('normalize')
def _b_normalize(x, *a, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    ax = 0 if X.shape[0] != 1 else 1
    method = _s(a[0]).lower() if a and type(a[0]) is str else 'zscore'
    if method == 'range':
        lo, hi = X.min(axis=ax, keepdims=True), X.max(axis=ax, keepdims=True)
        return _r((X - lo) / np.where(hi > lo, hi - lo, 1.0))
    if method == 'center':
        return _r(X - X.mean(axis=ax, keepdims=True))
    if method == 'norm':
        return _r(X / np.linalg.norm(X, axis=ax, keepdims=True))
    if method == 'scale':
        return _r(X / X.std(axis=ax, ddof=1, keepdims=True))
    if method == 'zscore':
        return _b_zscore(x)
    raise MError("normalize: method '%s' is not supported in this simulator (use zscore, range, center, scale or norm)." % method)

@bi('iqr')
def _b_iqr(x, dim=None, nargout=1):
    return _minus(_BI['prctile'](x, np.array([[75.0]]), dim), _BI['prctile'](x, np.array([[25.0]]), dim))

@bi('mad')
def _b_mad(x, flag=0.0, dim=None, nargout=1):
    if _f(flag) == 1:
        return _colstat(x, lambda c: np.median(np.abs(c - np.median(c))), dim)
    return _colstat(x, lambda c: np.mean(np.abs(c - np.mean(c))), dim)

@bi('range')
def _b_range(x, dim=None, nargout=1):
    return _colstat(x, lambda c: np.max(c) - np.min(c), dim)

def _movwin(k):
    k = _flat(k)
    if k.size == 2:
        return int(k[0]), int(k[1])
    k = int(k[0])
    return (k // 2, k // 2) if k % 2 == 1 else (k // 2, k // 2 - 1)

def _movfun(name, f):
    @bi(name)
    def _b(x, k, *a, nargout=1):
        X = np.asarray(_n(x), dtype=float)
        if X.ndim < 2:
            X = X.reshape(1, -1)
        dim = None
        ends = 'shrink'
        i = 0
        a = list(a)
        while i < len(a):
            if type(a[i]) is str:
                key = _s(a[i]).lower()
                if key == 'endpoints':
                    ends = a[i + 1] if type(a[i + 1]) is not str else _s(a[i + 1]).lower()
                elif key in ('omitnan', 'includenan', 'samplepoints'):
                    if key == 'samplepoints':
                        raise MError("%s: 'SamplePoints' is not supported in this simulator." % name)
                    i += 1; continue
                i += 2; continue
            dim = int(_f(a[i])); i += 1
        ax = (0 if X.shape[0] != 1 else 1) if dim is None else dim - 1
        Y = np.moveaxis(X, ax, 0)
        b, fw = _movwin(k)
        n = Y.shape[0]
        out = np.empty_like(Y)
        for j in range(n):
            lo, hi = max(0, j - b), min(n, j + fw + 1)
            if type(ends) is str and ends == 'fill':
                ends = np.nan
            if type(ends) is not str and (j - b < 0 or j + fw + 1 > n):
                out[j] = float(_f(ends)); continue
            out[j] = f(Y[lo:hi], axis=0)
        if ends == 'discard':
            out = out[b:n - fw] if n - fw > b else out[:0]
        elif type(ends) is str and ends not in ('shrink', 'discard'):
            raise MError("%s: Endpoints '%s' is not supported in this simulator." % (name, ends))
        return _r(np.moveaxis(out, 0, ax))
    return _b
_movfun('movmean', np.mean)
_movfun('movsum', np.sum)
_movfun('movmedian', np.median)
_movfun('movmax', np.max)
_movfun('movmin', np.min)
_movfun('movstd', lambda a, axis: np.std(a, axis=axis, ddof=1) if a.shape[0] > 1 else np.zeros(a.shape[1:]))

@bi('detrend')
def _b_detrend(x, deg=1.0, *a, nargout=1):
    X, row = _vec_or_cols(x)
    d = int(_f(deg)) if type(deg) is not str else (0 if _s(deg) == 'constant' else 1)
    n = X.shape[0]
    t = np.arange(n, dtype=float)
    t = (t - t.mean()) / (t.std() if n > 1 else 1.0)
    V = np.vander(t, d + 1)
    coef, *_ = np.linalg.lstsq(V, X, rcond=None)
    out = X - V @ coef
    return _r(out.T if row else out)

@bi('autocorr')
def _b_autocorr(y, *a, nargout=1):
    yv = np.asarray(_n(y), dtype=float).ravel()
    L = int(_f(a[0])) if a and type(a[0]) is not str else min(20, yv.size - 1)
    i = 0
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() == 'numlags':
            L = int(_f(a[i + 1]))
        i += 1
    yc = yv - yv.mean()
    c0 = np.dot(yc, yc) / yv.size
    acf = np.array([np.dot(yc[:yv.size - k], yc[k:]) / yv.size / c0 for k in range(L + 1)])
    lags = np.arange(L + 1, dtype=float)
    bounds = np.array([[2 / math.sqrt(yv.size)], [-2 / math.sqrt(yv.size)]])
    if nargout == 0:
        _BI['stem'](lags.reshape(1, -1), acf.reshape(1, -1), nargout=0)
        _BI['title']('Sample Autocorrelation Function', nargout=0)
        return None
    if nargout >= 3:
        return _r(acf.reshape(-1, 1)), _r(lags.reshape(-1, 1)), _r(bounds)
    if nargout == 2:
        return _r(acf.reshape(-1, 1)), _r(lags.reshape(-1, 1))
    return _r(acf.reshape(-1, 1))

@bi('parcorr')
def _b_parcorr(y, L=None, nargout=1):
    yv = np.asarray(_n(y), dtype=float).ravel()
    L = int(_f(L)) if L is not None else min(20, yv.size - 1)
    pac = [1.0]
    yc = yv - yv.mean()
    for k in range(1, L + 1):
        Y = yc[k:]
        X = np.column_stack([np.ones(Y.size)] + [yc[k - j:yv.size - j] for j in range(1, k + 1)])
        b, *_ = np.linalg.lstsq(X, Y, rcond=None)
        pac.append(b[-1])
    return _r(np.array(pac).reshape(-1, 1))

@bi('hpfilter')
def _b_hpfilter(y, lam=1600.0, *a, nargout=1):
    if type(lam) is str:
        lam = 1600.0
    Y, row = _vec_or_cols(y)
    n = Y.shape[0]
    l = _f(lam)
    try:
        from scipy import sparse as _ssp
        from scipy.sparse.linalg import spsolve
        D = _ssp.diags([np.ones(n - 2), -2 * np.ones(n - 2), np.ones(n - 2)], [0, 1, 2], shape=(n - 2, n))
        A = (_ssp.identity(n) + l * (D.T @ D)).tocsc()
        T = np.column_stack([spsolve(A, Y[:, j]) for j in range(Y.shape[1])])
    except ImportError:
        D = np.diff(np.eye(n), 2, axis=0)
        T = np.linalg.solve(np.eye(n) + l * D.T @ D, Y)
    C = Y - T
    if row:
        T, C = T.T, C.T
    return (_r(T), _r(C)) if nargout >= 2 else _r(T)

@bi('tabulate')
def _b_tabulate(x, nargout=1):
    v = np.asarray(_n(x), dtype=float).ravel()
    vals, counts = np.unique(v[~np.isnan(v)], return_counts=True)
    pct = 100.0 * counts / counts.sum()
    if nargout >= 1:
        return _r(np.column_stack([vals, counts, pct]))
    lines = ['  Value    Count   Percent']
    for a_, c, p in zip(vals, counts, pct):
        lines.append('%7g %8d %8.2f%%' % (a_, c, p))
    _out('\n'.join(lines) + '\n')
    return None

@bi('ksdensity')
def _b_ksdensity(x, pts=None, *a, nargout=1):
    d = np.asarray(_n(x), dtype=float).ravel()
    d = d[~np.isnan(d)]
    n = d.size
    opts = {}
    rest = list(a)
    if type(pts) is str:
        rest = [pts] + rest; pts = None
    for i in range(0, len(rest) - 1, 2):
        opts[_s(rest[i]).lower()] = rest[i + 1]
    if _s(opts.get('kernel', 'normal')).lower() != 'normal' or ('support' in opts and not (type(opts['support']) is str and _s(opts['support']).lower() == 'unbounded')):
        raise MError("ksdensity: only the normal kernel with unbounded support is supported in this simulator.")
    sig = np.median(np.abs(d - np.median(d))) / 0.6745
    if sig <= 0:
        sig = max(np.std(d, ddof=1), 1e-12) if n > 1 else 1.0
    bw = _f(opts['bandwidth']) if 'bandwidth' in opts else sig * (4.0 / (3.0 * n)) ** 0.2
    if pts is None:
        xi = np.linspace(d.min() - 3 * bw, d.max() + 3 * bw, 100)
    else:
        xi = np.asarray(_n(pts), dtype=float).ravel()
    z = (xi[:, None] - d[None, :]) / bw
    f = np.exp(-0.5 * z * z).sum(axis=1) / (n * bw * math.sqrt(2 * math.pi))
    func = _s(opts.get('function', 'pdf')).lower()
    if func == 'cdf':
        f = _st().norm.cdf(z).sum(axis=1) / n
    if nargout == 0:
        _BI['plot'](xi.reshape(1, -1), f.reshape(1, -1), nargout=0)
        return None
    shape = (1, -1)
    if nargout >= 3:
        return _r(f.reshape(shape)), _r(xi.reshape(shape)), float(bw)
    if nargout == 2:
        return _r(f.reshape(shape)), _r(xi.reshape(shape))
    return _r(f.reshape(shape))

# ---- regression
def _ols(X, y):
    n, k = X.shape
    Q, R = np.linalg.qr(X)
    if np.linalg.matrix_rank(R) < k:
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        XtXi = np.linalg.pinv(X.T @ X)
    else:
        b = np.linalg.solve(R, Q.T @ y)
        Ri = np.linalg.inv(R)
        XtXi = Ri @ Ri.T
    r = y - X @ b
    return b, r, XtXi

@bi('regress')
def _b_regress(y, X, alpha=0.05, nargout=1):
    Y = np.asarray(_n(y), dtype=float).reshape(-1)
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    ok = ~(np.isnan(Y) | np.isnan(A).any(axis=1))
    Y, A = Y[ok], A[ok]
    n, k = A.shape
    b, r, XtXi = _ols(A, Y)
    if nargout <= 1:
        return _r(b.reshape(-1, 1))
    dfe = n - k
    s2 = r @ r / dfe if dfe > 0 else np.nan
    se = np.sqrt(np.diag(XtXi) * s2)
    tc = _st().t.ppf(1 - _f(alpha) / 2, dfe) if dfe > 0 else np.nan
    bint = np.column_stack([b - tc * se, b + tc * se])
    out = [_r(b.reshape(-1, 1)), _r(bint)]
    if nargout >= 3:
        out.append(_r(r.reshape(-1, 1)))
    if nargout >= 4:
        h = np.einsum('ij,jk,ik->i', A, XtXi, A)
        sdi = np.sqrt(np.maximum((r @ r - r ** 2 / np.maximum(1 - h, 1e-300)) / max(dfe - 1, 1), 0) * (1 - h))
        out.append(_r(np.column_stack([r - tc * sdi, r + tc * sdi])))
    if nargout >= 5:
        sst = ((Y - Y.mean()) ** 2).sum()
        sse = r @ r
        rss = (((A @ b) - Y.mean()) ** 2).sum()
        r2 = 1 - sse / sst
        has_const = np.any(np.all(A == A[0:1, :], axis=0) & np.any(A != 0, axis=0))
        if not has_const:
            _warn('R-square and the F statistic are not well-defined unless X has a column of ones.\nType "help regress" for more information.')
        p_ = k - 1
        F = (rss / p_) / (sse / dfe) if p_ > 0 and dfe > 0 else np.nan
        pv = _st().f.sf(F, p_, dfe) if p_ > 0 and dfe > 0 else np.nan
        out.append(_r(np.array([[r2, F, pv, s2]])))
    return tuple(out[:nargout])

@bi('lscov')
def _b_lscov(A, b, w=None, nargout=1):
    X = np.asarray(_n(A), dtype=float)
    Y = np.asarray(_n(b), dtype=float)
    if Y.ndim == 1:
        Y = Y.reshape(-1, 1)
    if w is not None and type(w) is not str:
        W = np.asarray(_n(w), dtype=float).ravel()
        sw = np.sqrt(W)
        Xw, Yw = X * sw[:, None], Y * sw[:, None]
    else:
        Xw, Yw = X, Y
    coef, *_ = np.linalg.lstsq(Xw, Yw, rcond=None)
    if nargout <= 1:
        return _r(coef)
    n, k = X.shape
    res = Yw - Xw @ coef
    mse = (res ** 2).sum(axis=0) / (n - k)
    XtXi = np.linalg.pinv(Xw.T @ Xw)
    se = np.sqrt(np.outer(np.diag(XtXi), mse))
    out = [_r(coef), _r(se), _r(mse.reshape(1, -1) if mse.size > 1 else mse[0]), _r(XtXi * mse[0])]
    return tuple(out[:nargout])

def _fmtnum(v):
    if not np.isfinite(v):
        return 'NaN' if np.isnan(v) else ('Inf' if v > 0 else '-Inf')
    a = abs(v)
    if a != 0 and (a < 1e-4 or a >= 1e5):
        return '%.5g' % v
    return '%.5g' % v

def _fitlm_disp(name, S):
    h = S.h
    names = h['names']
    est, se, tst, pv = h['est'], h['se'], h['t'], h['p']
    w = max(len(n) for n in names) + 4
    cols = ['Estimate', 'SE', 'tStat', 'pValue']
    def cell(v):
        return _fmtnum(v)
    rows = []
    for i, n_ in enumerate(names):
        rows.append([cell(est[i]), cell(se[i]), cell(tst[i]), cell(pv[i])])
    cw = [max(len(cols[j]), max(len(r[j]) for r in rows)) + 2 for j in range(4)]
    head = ' ' * (w + 4) + ''.join(cols[j].center(cw[j] + 2) for j in range(4))
    under = ' ' * (w + 4) + ''.join(('_' * len(cols[j])).center(cw[j] + 2) for j in range(4))
    body = '\n'.join('    ' + names[i].ljust(w) + ''.join(rows[i][j].rjust(cw[j]) + '  ' for j in range(4)) for i in range(len(names)))
    out = '%s = \n\n%s\n    %s\n\nEstimated Coefficients:\n%s\n%s\n\n%s\n\n' % (name, h['title'], h['formula'], head, under, body)
    out += 'Number of observations: %d, Error degrees of freedom: %d\n' % (h['n'], h['dfe'])
    if h.get('model') == 'glm':
        return out + 'Dispersion: %s\n\n' % _fmtnum(h.get('disp', 1.0))
    out += 'Root Mean Squared Error: %s\n' % _fmtnum(h['rmse'])
    if h['const']:
        out += 'R-squared: %.3g,  Adjusted R-Squared: %.3g\n' % (h['r2'], h['r2a'])
        if np.isfinite(h['F']):
            out += 'F-statistic vs. constant model: %.3g, p-value = %.3g\n' % (h['F'], h['Fp'])
    out += '\n'
    return out

def _mkcell_col(items):
    a = np.empty((len(items), 1), dtype=object)
    for i, v in enumerate(items):
        a[i, 0] = v
    return MCell(a)

def _parse_opts(a):
    o = {}
    for i in range(0, len(a) - 1, 2):
        if type(a[i]) is str:
            o[_s(a[i]).lower()] = a[i + 1]
    return o

@bi('fitlm')
def _b_fitlm(X, y=None, *a, nargout=1):
    if type(y) is str:
        a = (y,) + a; y = None
    if y is None:
        raise MError('fitlm(X, y): tables are not supported in this simulator. Pass the predictors X and the response y as matrices.')
    o = _parse_opts(a)
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1 or A.shape[0] == 1 and A.size == np.asarray(_n(y)).size:
        A = A.reshape(-1, 1)
    Y = np.asarray(_n(y), dtype=float).reshape(-1)
    if A.shape[0] != Y.size:
        raise MError('The number of rows in X must equal the length of y.')
    const = _t(o['intercept']) if 'intercept' in o else True
    vnames = None
    if 'varnames' in o and type(o['varnames']) is MCell:
        vnames = [_s(v) for v in o['varnames'].a.ravel(order='F')]
    pn = vnames[:A.shape[1]] if vnames else ['x%d' % (j + 1) for j in range(A.shape[1])]
    yn = vnames[-1] if vnames and len(vnames) > A.shape[1] else 'y'
    ok = ~(np.isnan(Y) | np.isnan(A).any(axis=1))
    Yo, Ao = Y[ok], A[ok]
    D = np.column_stack([np.ones(Yo.size), Ao]) if const else Ao
    names = (['(Intercept)'] if const else []) + pn
    n, k = D.shape
    b, r, XtXi = _ols(D, Yo)
    dfe = n - k
    sse = float(r @ r)
    mse = sse / dfe if dfe > 0 else np.nan
    se = np.sqrt(np.diag(XtXi) * mse)
    tst = b / se
    pv = 2 * _st().t.sf(np.abs(tst), dfe) if dfe > 0 else np.full(k, np.nan)
    sst = float(((Yo - Yo.mean()) ** 2).sum())
    r2 = 1 - sse / sst if sst > 0 else np.nan
    r2a = 1 - (1 - r2) * (n - 1) / dfe if dfe > 0 else np.nan
    p_ = k - 1 if const else k
    F = ((sst - sse) / p_) / mse if p_ > 0 and dfe > 0 else np.nan
    Fp = float(_st().f.sf(F, p_, dfe)) if np.isfinite(F) else np.nan
    fitted = np.full(Y.size, np.nan); fitted[ok] = D @ b
    resid = np.full(Y.size, np.nan); resid[ok] = r
    coefs = MStruct({'Estimate': _r(b.reshape(-1, 1)), 'SE': _r(se.reshape(-1, 1)), 'tStat': _r(tst.reshape(-1, 1)), 'pValue': _r(np.asarray(pv).reshape(-1, 1)), 'RowNames': _mkcell_col(names)})
    formula = '%s ~ %s' % (yn, ' + '.join((['1'] if const else []) + pn))
    S = MStruct({
        'Coefficients': coefs, 'CoefficientNames': MCell(np.array([names], dtype=object)), 'NumObservations': float(n), 'NumCoefficients': float(k),
        'DFE': float(dfe), 'SSE': sse, 'SST': sst, 'SSR': sst - sse, 'MSE': mse, 'RMSE': math.sqrt(mse) if mse == mse else np.nan,
        'Rsquared': MStruct({'Ordinary': r2, 'Adjusted': r2a}), 'Fitted': _r(fitted.reshape(-1, 1)),
        'Residuals': MStruct({'Raw': _r(resid.reshape(-1, 1))}), 'CoefficientCovariance': _r(XtXi * mse), 'Formula': formula,
        'LogLikelihood': -0.5 * n * (math.log(2 * math.pi * sse / n) + 1),
    }, {'model': 'lm', 'title': 'Linear regression model:', 'formula': formula, 'names': names, 'est': b, 'se': se, 't': tst, 'p': np.asarray(pv),
        'n': n, 'dfe': dfe, 'rmse': math.sqrt(mse) if mse == mse else np.nan, 'r2': r2, 'r2a': r2a, 'F': F, 'Fp': Fp, 'const': const, 'b': b, 'cov': XtXi * mse, 'D': D, 'Y': Yo})
    return S

def _islm(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') in ('lm', 'glm')

_dispstr_st0 = _dispstr
def _dispstr(name, x):
    if _islm(x):
        return _fitlm_disp(name, x)
    if _isdist(x):
        p = ''.join('    %s = %s\n' % (k, _fmtnum(v)) for k, v in x.f.items() if k != 'DistributionName')
        return '%s = \n\n  %sDistribution\n\n  %s distribution\n%s\n' % (name, x.f['DistributionName'], x.f['DistributionName'], p)
    return _dispstr_st0(name, x)

_body_st0 = _body
def _body(x):
    if _islm(x):
        return _fitlm_disp('mdl', x).split('\n', 2)[2]
    return _body_st0(x)

@bi('predict')
def _b_predict(mdl, Xn, *a, nargout=1):
    if not _islm(mdl):
        raise MError('predict: first argument must be a model returned by fitlm or fitglm.')
    A = np.asarray(_n(Xn), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    b = mdl.h['b']
    D = np.column_stack([np.ones(A.shape[0]), A]) if mdl.h['const'] else A
    eta = D @ b
    if mdl.h.get('model') == 'glm':
        eta = mdl.h['inv'](eta)
    return _r(eta.reshape(-1, 1))

@bi('coefCI')
def _b_coefci(mdl, alpha=0.05, nargout=1):
    h = mdl.h
    tc = _st().t.ppf(1 - _f(alpha) / 2, h['dfe']) if (h.get('model') == 'lm' or h.get('tdist')) else _st().norm.ppf(1 - _f(alpha) / 2)
    return _r(np.column_stack([h['est'] - tc * h['se'], h['est'] + tc * h['se']]))

def _glm_core(A, Y, dist, link=None, const=True, pw=None):
    n = Y.size
    pw = np.ones(n) if pw is None else pw
    D = np.column_stack([np.ones(n), A]) if const else A
    dist = dist.lower()
    link = (link or {'normal': 'identity', 'binomial': 'logit', 'poisson': 'log'}[dist]).lower()
    nrm = _st().norm
    if link == 'identity':
        g, ginv, dmu = (lambda m: m), (lambda e: e), (lambda e: np.ones_like(e))
    elif link == 'logit':
        g, ginv, dmu = (lambda m: np.log(m / (1 - m))), (lambda e: 1 / (1 + np.exp(-e))), (lambda e: np.exp(-e) / (1 + np.exp(-e)) ** 2)
    elif link == 'probit':
        g, ginv, dmu = (lambda m: nrm.ppf(m)), (lambda e: nrm.cdf(e)), (lambda e: nrm.pdf(e))
    elif link == 'log':
        g, ginv, dmu = (lambda m: np.log(m)), (lambda e: np.exp(e)), (lambda e: np.exp(e))
    else:
        raise MError("Unsupported link '%s'." % link)
    var = {'normal': lambda m: np.ones_like(m), 'binomial': lambda m: m * (1 - m), 'poisson': lambda m: m}[dist]
    mu = (Y + 0.5) / 2 if dist == 'binomial' else (Y + 0.1 if dist == 'poisson' else Y.copy())
    eta = g(mu)
    b = np.zeros(D.shape[1])
    for it in range(100):
        d = dmu(eta)
        z = eta + (Y - mu) / d
        w = pw * d * d / np.maximum(var(mu), 1e-12)
        sw = np.sqrt(w)
        bn, *_ = np.linalg.lstsq(D * sw[:, None], z * sw, rcond=None)
        conv = np.max(np.abs(bn - b)) < 1e-10 * max(1.0, np.max(np.abs(bn)))
        b = bn
        eta = D @ b
        mu = ginv(eta)
        if dist == 'binomial':
            mu = np.clip(mu, 1e-12, 1 - 1e-12)
        if conv:
            break
    d = dmu(eta)
    w = pw * d * d / np.maximum(var(mu), 1e-12)
    cov = np.linalg.pinv((D * w[:, None]).T @ D)
    disp = 1.0
    dfe = n - D.shape[1]
    if dist == 'normal':
        disp = (pw * (Y - mu) ** 2).sum() / dfe
        cov = cov * disp
        dev = (pw * (Y - mu) ** 2).sum()
    elif dist == 'binomial':
        dev = 2 * np.sum(pw * (np.where(Y > 0, Y * np.log(np.maximum(Y, 1e-300) / mu), 0) + np.where(Y < 1, (1 - Y) * np.log(np.maximum(1 - Y, 1e-300) / (1 - mu)), 0)))
    else:
        dev = 2 * np.sum(pw * (np.where(Y > 0, Y * np.log(np.maximum(Y, 1e-300) / mu), 0) - (Y - mu)))
    se = np.sqrt(np.diag(cov))
    return b, se, cov, dev, dfe, ginv, D, disp

def _glm_data(X, y, dist):
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1 or A.shape[0] == 1 and A.shape[1] == np.asarray(_n(y)).shape[0]:
        A = A.reshape(-1, 1)
    Yr = np.asarray(_n(y), dtype=float)
    if Yr.ndim == 2 and Yr.shape[1] == 2 and _s(dist).lower() == 'binomial':
        Y, pw = Yr[:, 0] / Yr[:, 1], Yr[:, 1].copy()
    else:
        Y, pw = Yr.reshape(-1), None
    ok = ~(np.isnan(Y) | np.isnan(A).any(axis=1) | (np.isnan(pw) if pw is not None else False))
    return A[ok], Y[ok], (pw[ok] if pw is not None else None)

@bi('glmfit')
def _b_glmfit(X, y, dist='normal', *a, nargout=1):
    o = _parse_opts(a)
    A, Y, pw = _glm_data(X, y, dist)
    const = _s(o.get('constant', 'on')).lower() != 'off' if type(o.get('constant', 'on')) is str else True
    b, se, cov, dev, dfe, ginv, D, disp = _glm_core(A, Y, _s(dist), _s(o['link']) if 'link' in o else None, const, pw)
    if nargout <= 1:
        return _r(b.reshape(-1, 1))
    t = b / se
    p = 2 * (_st().norm.sf(np.abs(t)) if _s(dist).lower() != 'normal' else _st().t.sf(np.abs(t), dfe))
    stats = MStruct({'beta': _r(b.reshape(-1, 1)), 'dfe': float(dfe), 'se': _r(se.reshape(-1, 1)), 't': _r(t.reshape(-1, 1)), 'p': _r(p.reshape(-1, 1)), 'covb': _r(cov)})
    return tuple([_r(b.reshape(-1, 1)), float(dev), stats][:nargout])

@bi('glmval')
def _b_glmval(b, X, link, *a, nargout=1):
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    B = np.asarray(_n(b), dtype=float).ravel()
    D = np.column_stack([np.ones(A.shape[0]), A]) if B.size == A.shape[1] + 1 else A
    e = D @ B
    l = _s(link).lower()
    nrm = _st().norm
    r = {'identity': e, 'logit': 1 / (1 + np.exp(-e)), 'probit': nrm.cdf(e), 'log': np.exp(e)}.get(l)
    if r is None:
        raise MError("Unsupported link '%s'." % l)
    return _r(r.reshape(-1, 1))

@bi('fitglm')
def _b_fitglm(X, y, *a, nargout=1):
    o = _parse_opts(a)
    dist = _s(o.get('distribution', 'normal'))
    A, Y, pw = _glm_data(X, y, dist)
    const = _t(o['intercept']) if 'intercept' in o else True
    b, se, cov, dev, dfe, ginv, D, disp = _glm_core(A, Y, dist, _s(o['link']) if 'link' in o else None, const, pw)
    t = b / se
    pv = 2 * _st().norm.sf(np.abs(t)) if dist.lower() != 'normal' else 2 * _st().t.sf(np.abs(t), dfe)
    names = (['(Intercept)'] if const else []) + ['x%d' % (j + 1) for j in range(A.shape[1])]
    formula = 'y ~ %s' % ' + '.join((['1'] if const else []) + names[1 if const else 0:])
    linkname = _s(o['link']) if 'link' in o else {'normal': 'identity', 'binomial': 'logit', 'poisson': 'log'}[dist.lower()]
    coefs = MStruct({'Estimate': _r(b.reshape(-1, 1)), 'SE': _r(se.reshape(-1, 1)), 'tStat': _r(t.reshape(-1, 1)), 'pValue': _r(pv.reshape(-1, 1))})
    return MStruct({'Coefficients': coefs, 'Deviance': float(dev), 'DFE': float(dfe), 'NumObservations': float(Y.size), 'CoefficientCovariance': _r(cov),
                    'Fitted': MStruct({'Response': _r(ginv(D @ b).reshape(-1, 1))})},
                   {'model': 'glm', 'title': 'Generalized linear regression model:\n    %s(mu) = %s\n    Distribution = %s' % (linkname, formula.split('~ ')[1].replace('1 + ', '1 + '), dist.capitalize()),
                    'formula': formula, 'names': names, 'est': b, 'se': se, 't': t, 'p': pv, 'n': Y.size, 'dfe': dfe, 'rmse': np.nan,
                    'r2': np.nan, 'r2a': np.nan, 'F': np.nan, 'Fp': np.nan, 'const': const, 'b': b, 'inv': ginv, 'disp': disp, 'tdist': dist.lower() == 'normal'})

_init_ns()
