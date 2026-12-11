
# =====================================================================================
# ECONOMETRICS II: gjr / egarch, Johansen (jcitest) and Engle-Granger (egcitest) tests,
# vecm, business-cycle filters (bkfilter, cffilter, hfilter), Markov chains (dtmc)
# =====================================================================================
def _nv_opts(a):
    o, pos = {}, []
    i = 0
    while i < len(a):
        if type(a[i]) is str and i + 1 < len(a):
            o[_s(a[i]).lower()] = a[i + 1]; i += 2
        else:
            pos.append(a[i]); i += 1
    return pos, o

def _cellrow_f(vals):
    c = np.empty((1, len(vals)), dtype=object)
    for i, x in enumerate(vals):
        c[0, i] = float(x)
    return MCell(c)

def _vals_of(v):
    if type(v) is MCell:
        return np.array([float(_f(t)) for t in v.a.ravel(order='F')])
    return np.asarray(_n(v), dtype=float).ravel(order='F')

# ---------------------------------------------------------------- GJR and EGARCH
_SQ2PI = math.sqrt(2 / math.pi)

def _cv_model(kind, a):
    if len(a) >= 2 and type(a[0]) is not str:
        P, Q = int(_f(a[0])), int(_f(a[1])); rest = a[2:]
    else:
        P, Q, rest = 0, 0, a
    _, o = _nv_opts(list(rest))
    if 'garchlags' in o: P = int(max(_flat(o['garchlags'])))
    if 'archlags' in o: Q = int(max(_flat(o['archlags'])))
    if 'leveragelags' in o: Q = max(Q, int(max(_flat(o['leveragelags']))))
    g = _vals_of(o['garch']) if 'garch' in o else None
    al = _vals_of(o['arch']) if 'arch' in o else None
    lv = _vals_of(o['leverage']) if 'leverage' in o else None
    if g is not None and 'garchlags' not in o: P = len(g)
    if al is not None and 'archlags' not in o: Q = max(Q, len(al))
    if lv is not None: Q = max(Q, len(lv))
    off = o.get('offset', 0.0)
    est_off = type(off) is not str and np.isnan(float(_f(off)))
    nanrow = lambda n: _cellrow_f([np.nan] * n)
    name = 'GJR' if kind == 'gjr' else 'EGARCH'
    f = {'Description': '%s(%d,%d) Conditional Variance Model%s (Gaussian Distribution)' % (name, P, Q, ' with Offset' if est_off else ''),
         'Distribution': MStruct({'Name': 'Gaussian'}), 'P': float(P), 'Q': float(Q),
         'Constant': float(_f(o['constant'])) if 'constant' in o else np.nan,
         'GARCH': _cellrow_f(g) if g is not None else nanrow(P), 'ARCH': _cellrow_f(al) if al is not None else nanrow(Q),
         'Leverage': _cellrow_f(lv) if lv is not None else nanrow(Q), 'Offset': np.nan if est_off else float(_f(off))}
    return MStruct(f, {'model': kind, 'P': P, 'Q': Q, 'est_offset': est_off, 'offset': 0.0 if est_off else float(_f(off)), 'est': False})

@bi('gjr')
def _b_gjr(*a, nargout=1):
    return _cv_model('gjr', a)

@bi('egarch')
def _b_egarch(*a, nargout=1):
    return _cv_model('egarch', a)

def _is_cv(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') in ('gjr', 'egarch')

def _cv_params(M):
    f = M.f
    k = float(_f(f['Constant'])); g = _vals_of(f['GARCH']); al = _vals_of(f['ARCH']); lv = _vals_of(f['Leverage'])
    mu = float(_f(f['Offset']))
    if np.isnan(k) or np.any(np.isnan(g)) or np.any(np.isnan(al)) or np.any(np.isnan(lv)) or np.isnan(mu):
        raise MError('The model has unknown (NaN) parameters: estimate it first or set all its properties.')
    return k, g, al, lv, mu

def _cv_filter(kind, e, k, g, al, lv):
    T = e.size; P, Q = len(g), len(al)
    v0 = float(np.mean(e * e)) if T else 1.0
    s2 = np.zeros(T)
    if kind == 'gjr':
        for t in range(T):
            s = k
            for i in range(P):
                s += g[i] * (s2[t - i - 1] if t - i - 1 >= 0 else v0)
            for j in range(Q):
                if t - j - 1 >= 0:
                    ej = e[t - j - 1]
                    s += (al[j] + (lv[j] if ej < 0 else 0.0)) * ej * ej
                else:
                    s += (al[j] + 0.5 * lv[j]) * v0
            s2[t] = s
    else:
        ls = np.zeros(T); lv0 = math.log(v0)
        for t in range(T):
            s = k
            for i in range(P):
                s += g[i] * (ls[t - i - 1] if t - i - 1 >= 0 else lv0)
            for j in range(Q):
                if t - j - 1 >= 0:
                    z = e[t - j - 1] / math.sqrt(math.exp(ls[t - j - 1]))
                    s += al[j] * (abs(z) - _SQ2PI) + lv[j] * z
            ls[t] = min(s, 700.0)
        s2 = np.exp(ls)
    return s2

def _cv_nll(theta, kind, y, P, Q, est_off, off):
    k = theta[0]; g = theta[1:1 + P]; al = theta[1 + P:1 + P + Q]; lv = theta[1 + P + Q:1 + P + 2 * Q]
    mu = theta[1 + P + 2 * Q] if est_off else off
    if kind == 'gjr':
        if k <= 0 or np.any(g < 0) or np.any(al < 0) or np.any(al + lv < 0) or np.sum(g) + np.sum(al) + 0.5 * np.sum(lv) >= 1:
            return 1e10
    else:
        if np.sum(np.abs(g)) >= 1:
            return 1e10
    e = y - mu
    s2 = _cv_filter(kind, e, k, g, al, lv)
    if not np.all(np.isfinite(s2)) or np.any(s2 <= 0):
        return 1e10
    return 0.5 * np.sum(np.log(2 * np.pi * s2) + e * e / s2)

def _cv_estimate(Mdl, y, *a, nargout=1):
    from scipy.optimize import minimize
    h = Mdl.h; kind = h['model']; P, Q = h['P'], h['Q']
    yv = _nonan(_col(y)); v = float(np.var(yv))
    if kind == 'gjr':
        th0 = np.concatenate([[v * 0.05], np.full(P, 0.85 / max(P, 1)) if P else [], np.full(Q, 0.05 / max(Q, 1)) if Q else [], np.full(Q, 0.05 / max(Q, 1)) if Q else []])
    else:
        th0 = np.concatenate([[math.log(v) * 0.05], np.full(P, 0.9 / max(P, 1)) if P else [], np.full(Q, 0.1 / max(Q, 1)) if Q else [], np.zeros(Q)])
    if h['est_offset']:
        th0 = np.concatenate([th0, [np.mean(yv)]])
    f = lambda th: _cv_nll(th, kind, yv, P, Q, h['est_offset'], h['offset'])
    r = minimize(f, th0, method='Nelder-Mead', options={'maxiter': 40000, 'xatol': 1e-10, 'fatol': 1e-10, 'adaptive': True})
    r2 = minimize(f, r.x, method='Nelder-Mead', options={'maxiter': 40000, 'xatol': 1e-12, 'fatol': 1e-12, 'adaptive': True})
    th = r2.x if r2.fun <= r.fun else r.x
    kk = len(th); Hm = np.zeros((kk, kk)); hs = np.maximum(np.abs(th), 1e-3) * 1e-4
    for i in range(kk):
        for j in range(i, kk):
            ei = np.zeros(kk); ej = np.zeros(kk); ei[i] = hs[i]; ej[j] = hs[j]
            Hm[i, j] = Hm[j, i] = (f(th + ei + ej) - f(th + ei - ej) - f(th - ei + ej) + f(th - ei - ej)) / (4 * hs[i] * hs[j])
    try:
        se = np.sqrt(np.clip(np.diag(np.linalg.inv(Hm)), 0, None))
    except np.linalg.LinAlgError:
        se = np.full(kk, np.nan)
    fo = dict(Mdl.f)
    fo['Constant'] = float(th[0]); fo['GARCH'] = _cellrow_f(th[1:1 + P]); fo['ARCH'] = _cellrow_f(th[1 + P:1 + P + Q])
    fo['Leverage'] = _cellrow_f(th[1 + P + Q:1 + P + 2 * Q])
    if h['est_offset']:
        fo['Offset'] = float(th[-1])
    names = ['Constant'] + ['GARCH{%d}' % (i + 1) for i in range(P)] + ['ARCH{%d}' % (j + 1) for j in range(Q)] + \
            ['Leverage{%d}' % (j + 1) for j in range(Q)] + (['Offset'] if h['est_offset'] else [])
    hh = dict(h); hh.update({'est': True, 'theta': th, 'se': se, 'names': names, 'logL': -float(f(th)), 'n': yv.size, 'y': yv})
    E = MStruct(fo, hh)
    outs = [E, _r(np.diag(se ** 2)), -float(f(th))]
    return tuple(outs[:nargout]) if nargout > 1 else E

def _cv_summarize(M, nargout=1):
    h = M.h
    if not h.get('est'):
        _out(_dispstr('Mdl', M)); return
    tst = h['theta'] / h['se']; pv = 2 * _sp_stats().norm.sf(np.abs(tst)); k = len(h['theta'])
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['n'], '    Number of Estimated Parameters: %d' % k,
             '    LogLikelihood: %.6g' % h['logL'], '    AIC: %.6g' % (2 * k - 2 * h['logL']), '    BIC: %.6g' % (k * math.log(h['n']) - 2 * h['logL']), '',
             '                   Value      StandardError    TStatistic      PValue  ', '                  ________    _____________    __________    __________', '']
    for nm, v, s_, t_, p_ in zip(h['names'], h['theta'], h['se'], tst, pv):
        lines.append('    ' + nm.ljust(12) + '%12.6g %14.6g %13.4g %13.4g' % (v, s_, t_, p_))
    _out('\n'.join(lines) + '\n\n')

def _cv_infer(M, y, *a, nargout=1):
    k, g, al, lv, mu = _cv_params(M)
    yv = _col(y)
    s2 = _cv_filter(M.h['model'], yv - mu, k, g, al, lv)
    nll = 0.5 * np.sum(np.log(2 * np.pi * s2) + (yv - mu) ** 2 / s2)
    return (_r(s2.reshape(-1, 1)), -float(nll)) if nargout >= 2 else _r(s2.reshape(-1, 1))

def _cv_forecast(M, H, y=None, *a, nargout=1):
    k, g, al, lv, mu = _cv_params(M)
    kind = M.h['model']; Hn = int(_f(H)); P, Q = len(g), len(al)
    if y is not None and type(y) is not str:
        yv = _col(y); _, o = _nv_opts(list(a))
    else:
        _, o = _nv_opts(([y] if y is not None else []) + list(a))
        yv = _col(o['y0']) if 'y0' in o else None
    out = []
    if kind == 'gjr':
        if yv is not None:
            e = yv - mu; s2 = list(_cv_filter(kind, e, k, g, al, lv)); e2 = list(e * e); neg = list((e < 0).astype(float))
        else:
            u = k / max(1e-12, 1 - np.sum(g) - np.sum(al) - 0.5 * np.sum(lv)); s2 = [u] * max(P, 1); e2 = [u] * max(Q, 1); neg = [0.5] * max(Q, 1)
        for t in range(Hn):
            s = k + sum(g[i] * s2[-1 - i] for i in range(P)) + sum((al[j] + lv[j] * neg[-1 - j]) * e2[-1 - j] for j in range(Q))
            out.append(s); s2.append(s); e2.append(s); neg.append(0.5)
    else:
        if yv is not None:
            e = yv - mu; s2v = _cv_filter(kind, e, k, g, al, lv); ls = list(np.log(s2v)); z = list(e / np.sqrt(s2v))
        else:
            u = k / max(1e-12, 1 - np.sum(g)); ls = [u] * max(P, 1); z = [None] * max(Q, 1)
        for t in range(Hn):
            # future shocks: E(|z| - sqrt(2/pi)) = 0 and E(z) = 0 (log-variance forecast)
            s = k + sum(g[i] * ls[-1 - i] for i in range(P)) + sum(al[j] * (abs(z[-1 - j]) - _SQ2PI) + lv[j] * z[-1 - j] for j in range(Q) if z[-1 - j] is not None)
            out.append(math.exp(s)); ls.append(s); z.append(None)
    return _r(np.array(out).reshape(-1, 1))

def _cv_simulate(M, n, *a, nargout=1):
    k, g, al, lv, mu = _cv_params(M)
    kind = M.h['model']; T = int(_f(n)); burn = 500; P, Q = len(g), len(al)
    if kind == 'gjr':
        u = k / max(1e-12, 1 - np.sum(g) - np.sum(al) - 0.5 * np.sum(lv))
        s2 = [u] * max(P, 1); e = [0.0] * max(Q, 1)
    else:
        u = k / max(1e-12, 1 - np.sum(g))
        ls = [u] * max(P, 1); z = [0.0] * max(Q, 1)
    V, Y = [], []
    for t in range(T + burn):
        if kind == 'gjr':
            s = k + sum(g[i] * s2[-1 - i] for i in range(P)) + sum((al[j] + (lv[j] if e[-1 - j] < 0 else 0)) * e[-1 - j] ** 2 for j in range(Q))
            et = math.sqrt(s) * _R.rs.standard_normal(); s2.append(s); e.append(et)
        else:
            l_ = k + sum(g[i] * ls[-1 - i] for i in range(P)) + sum(al[j] * (abs(z[-1 - j]) - _SQ2PI) + lv[j] * z[-1 - j] for j in range(Q))
            s = math.exp(l_); zt = _R.rs.standard_normal(); et = math.sqrt(s) * zt; ls.append(l_); z.append(zt)
        V.append(s); Y.append(et + mu)
    V, Y = np.array(V[burn:]), np.array(Y[burn:])
    return (_r(V.reshape(-1, 1)), _r(Y.reshape(-1, 1))) if nargout >= 2 else _r(V.reshape(-1, 1))

# ---------------------------------------------------------------- dtmc (Markov chains)
def _is_mc(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'dtmc'

@bi('dtmc')
def _b_dtmc(P, *a, nargout=1):
    Pm = np.asarray(_n(P), dtype=float)
    if Pm.ndim != 2 or Pm.shape[0] != Pm.shape[1]:
        raise MError('The transition matrix must be square.')
    if np.any(Pm < 0):
        raise MError('Transition matrix entries must be nonnegative.')
    rs = Pm.sum(axis=1, keepdims=True)
    if np.any(rs == 0):
        raise MError('Each row of the transition matrix must have a positive sum.')
    Pm = Pm / rs
    _, o = _nv_opts(list(a))
    n = Pm.shape[0]
    if 'statenames' in o:
        nm = o['statenames']
        names = [str(x) for x in nm.a.ravel(order='F')] if type(nm) is MCell else [_s(nm)]
    else:
        names = [str(i + 1) for i in range(n)]
    return MStruct({'P': _r(Pm), 'StateNames': MCell(np.array([names], dtype=object)), 'NumStates': float(n)}, {'model': 'dtmc'})

def _mc_P(mc):
    return np.asarray(_n(mc.f['P']), dtype=float)

def _mc_reach(P):
    n = P.shape[0]
    R = (P > 0).astype(int) + np.eye(n, dtype=int)
    for _ in range(int(math.ceil(math.log2(max(n, 2)))) + 1):
        R = ((R @ R) > 0).astype(int)
    return R > 0

def _mc_irreducible(P):
    return bool(np.all(_mc_reach(P)))

def _mc_period(P):
    n = P.shape[0]
    # period of state 1 in an irreducible chain: gcd of return times up to 2n^2
    A = (P > 0).astype(float); Ak = np.eye(n); g = 0
    for k in range(1, 2 * n * n + 2):
        Ak = ((Ak @ A) > 0).astype(float)
        if Ak[0, 0] > 0:
            g = math.gcd(g, k)
            if g == 1:
                break
    return g

@bi('asymptotics')
def _b_asymptotics(mc, nargout=1):
    P = _mc_P(mc)
    w, V = np.linalg.eig(P.T)
    i = int(np.argmin(np.abs(w - 1)))
    x = np.real(V[:, i]); x = x / x.sum()
    x[np.abs(x) < 1e-15] = 0
    lam = np.sort(np.abs(w))[::-1]
    tmix = -1 / math.log(lam[1]) if len(lam) > 1 and 0 < lam[1] < 1 else (np.inf if len(lam) > 1 and lam[1] >= 1 else 0.0)
    if nargout >= 2:
        return _r(x.reshape(1, -1)), float(tmix)
    return _r(x.reshape(1, -1))

@bi('isergodic')
def _b_isergodic(mc, nargout=1):
    P = _mc_P(mc)
    return _mc_irreducible(P) and _mc_period(P) == 1

@bi('isreducible')
def _b_isreducible(mc, nargout=1):
    return not _mc_irreducible(_mc_P(mc))

@bi('mcmix')
def _b_mcmix(n, *a, nargout=1):
    nn = int(_f(n))
    P = _R.rs.random_sample((nn, nn))
    return _b_dtmc(_r(P / P.sum(axis=1, keepdims=True)))

def _mc_simulate(mc, numSteps, *a, nargout=1):
    P = _mc_P(mc); n = P.shape[0]; T = int(_f(numSteps))
    _, o = _nv_opts(list(a))
    if 'x0' in o:
        x0 = _vals_of(o['x0']).astype(int)
        starts = [i for i in range(n) for _ in range(x0[i])]
    else:
        starts = [int(_R.rs.randint(0, n))]
    cum = np.cumsum(P, axis=1)
    X = np.zeros((T + 1, len(starts)))
    for k, s0 in enumerate(starts):
        s = s0; X[0, k] = s + 1
        for t in range(1, T + 1):
            s = int(min(np.searchsorted(cum[s], _R.rs.random_sample(), side='right'), n - 1))
            X[t, k] = s + 1
    return _r(X)

def _mc_redistribute(mc, numSteps, *a, nargout=1):
    P = _mc_P(mc); n = P.shape[0]; T = int(_f(numSteps))
    _, o = _nv_opts(list(a))
    x = _vals_of(o['x0']) if 'x0' in o else np.full(n, 1.0 / n)
    x = x / x.sum()
    out = [x]
    for t in range(T):
        x = x @ P; out.append(x)
    return _r(np.vstack(out))

# ---------------------------------------------------------------- business-cycle filters
def _filt_cols(Y):
    A = np.asarray(_n(Y), dtype=float)
    row = A.ndim == 2 and A.shape[0] == 1 and A.shape[1] > 1
    if A.ndim == 1 or row:
        A = A.reshape(-1, 1)
    return A, row

def _filt_out(T, C, row, nargout):
    if row:
        T, C = T.T, C.T
    return (_r(T), _r(C)) if nargout >= 2 else _r(T)

@bi('bkfilter')
def _b_bkfilter(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    K = int(_f(o.get('filterlength', 12)))
    pl = float(_f(o.get('lowercutoff', 6))); pu = float(_f(o.get('uppercutoff', 32)))
    A, row = _filt_cols(Y)
    w1, w2 = 2 * math.pi / pu, 2 * math.pi / pl
    j = np.arange(1, K + 1)
    b = np.concatenate([[(w2 - w1) / math.pi], (np.sin(j * w2) - np.sin(j * w1)) / (math.pi * j)])
    theta = -(b[0] + 2 * b[1:].sum()) / (2 * K + 1)
    b = b + theta
    w = np.concatenate([b[:0:-1], b])           # lags -K..K
    T_, n = A.shape
    C = np.full((T_, n), np.nan)
    for c in range(n):
        for t in range(K, T_ - K):
            C[t, c] = w @ A[t - K:t + K + 1, c][::-1]
    return _filt_out(A - C, C, row, nargout)

@bi('cffilter')
def _b_cffilter(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    pl = float(_f(o.get('lowercutoff', 6))); pu = float(_f(o.get('uppercutoff', 32)))
    A, row = _filt_cols(Y)
    T_, n = A.shape
    a_, b_ = 2 * math.pi / pu, 2 * math.pi / pl
    jj = np.arange(1, T_ + 1)
    B = np.concatenate([[(b_ - a_) / math.pi], (np.sin(jj * b_) - np.sin(jj * a_)) / (math.pi * jj)])   # B[0..T]
    drift = o.get('drift', False)
    C = np.zeros((T_, n))
    for c in range(n):
        y = A[:, c].copy()
        if _t(drift) if type(drift) is not MCell else False:
            dr = (y[-1] - y[0]) / (T_ - 1)
            y = y - dr * np.arange(T_)
        for t in range(T_):                     # 0-based t, CF random-walk asymmetric filter
            fut = T_ - 1 - t; past = t
            s = B[0] * y[t]
            if fut >= 1:
                s += np.sum(B[1:fut] * y[t + 1:T_ - 1]) if fut > 1 else 0.0
                s += (-B[0] / 2 - np.sum(B[1:fut])) * y[T_ - 1]
            if past >= 1:
                s += np.sum(B[1:past] * y[t - 1:0:-1]) if past > 1 else 0.0
                s += (-B[0] / 2 - np.sum(B[1:past])) * y[0]
            C[t, c] = s
    return _filt_out(A - C, C, row, nargout)

@bi('hfilter')
def _b_hfilter(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    h = int(_f(o.get('leadlength', 8))); p = int(_f(o.get('laglength', 4)))
    A, row = _filt_cols(Y)
    T_, n = A.shape
    Tr = np.full((T_, n), np.nan)
    for c in range(n):
        y = A[:, c]
        rows = list(range(h + p - 1, T_))
        X = np.column_stack([np.ones(len(rows))] + [y[[t - h - k for t in rows]] for k in range(p)])
        beta, *_ = np.linalg.lstsq(X, y[rows], rcond=None)
        Tr[rows, c] = X @ beta
    return _filt_out(Tr, A - Tr, row, nargout)

# ---------------------------------------------------------------- cointegration tests
_COINT_MC = {}

def _joh_core(Y, model, q):
    """Johansen reduced-rank regression. Y: T x n levels, q short-run lags (VECM lags)."""
    T0, n = Y.shape
    dY = np.diff(Y, axis=0)
    t0 = q            # first usable index in dY
    Z0 = dY[t0:]
    Teff = Z0.shape[0]
    Z1 = Y[t0:T0 - 1]
    lagged = [dY[t0 - i:dY.shape[0] - i] for i in range(1, q + 1)]
    tt = np.arange(1, Teff + 1, dtype=float).reshape(-1, 1)
    Z2 = list(lagged)
    if model in ('H1', 'H*'):
        Z2.append(np.ones((Teff, 1)))
    if model == 'H1*':
        Z1 = np.hstack([Z1, np.ones((Teff, 1))])
    if model == 'H*':
        Z1 = np.hstack([Z1, tt])
    if Z2:
        Z2 = np.hstack(Z2)
        proj = lambda A: A - Z2 @ np.linalg.lstsq(Z2, A, rcond=None)[0]
        R0, R1 = proj(Z0), proj(Z1)
    else:
        R0, R1 = Z0, Z1
    S00 = R0.T @ R0 / Teff; S01 = R0.T @ R1 / Teff; S11 = R1.T @ R1 / Teff
    L = np.linalg.cholesky(S11)
    Li = np.linalg.inv(L)
    Cm = Li @ S01.T @ np.linalg.solve(S00, S01) @ Li.T
    lam, V = np.linalg.eigh((Cm + Cm.T) / 2)
    order = np.argsort(lam)[::-1]
    lam = np.clip(lam[order][:n], 0, 1 - 1e-15)
    Bfull = Li.T @ V[:, order]
    return lam, Bfull, Teff, (R0, R1, S00, S01, S11, Z0, Z1, Z2 if len(Z2) else None)

def _joh_stats(lam, Teff, n):
    tr = np.array([-Teff * np.sum(np.log(1 - lam[r:n])) for r in range(n)])
    mx = np.array([-Teff * math.log(1 - lam[r]) for r in range(n)])
    return tr, mx

def _joh_mc(model, m, Tsim=400, reps=10000):
    key = (model, m)
    if key in _COINT_MC:
        return _COINT_MC[key]
    rs = np.random.RandomState(1234 + m)
    tr_all, mx_all = [], []
    drift = model in ('H1', 'H*')
    chunk = 500
    for c0 in range(0, reps, chunk):
        k = min(chunk, reps - c0)
        e = rs.standard_normal((k, Tsim, m))
        if drift:
            e = e + 1.0
        Y = np.cumsum(e, axis=1)
        Z0 = np.diff(Y, axis=1); Z1 = Y[:, :-1]; Te = Z0.shape[1]
        if model == 'H1*':
            Z1 = np.concatenate([Z1, np.ones((k, Te, 1))], axis=2)
        if model == 'H*':
            Z1 = np.concatenate([Z1, np.broadcast_to(np.arange(1, Te + 1, dtype=float).reshape(1, -1, 1), (k, Te, 1))], axis=2)
        if model in ('H1', 'H*'):
            Z0 = Z0 - Z0.mean(axis=1, keepdims=True); Z1 = Z1 - Z1.mean(axis=1, keepdims=True)
        S00 = np.einsum('kti,ktj->kij', Z0, Z0) / Te; S01 = np.einsum('kti,ktj->kij', Z0, Z1) / Te; S11 = np.einsum('kti,ktj->kij', Z1, Z1) / Te
        L = np.linalg.cholesky(S11); Li = np.linalg.inv(L)
        C = Li @ np.swapaxes(S01, 1, 2) @ np.linalg.solve(S00, S01) @ np.swapaxes(Li, 1, 2)
        lam = np.clip(np.sort(np.linalg.eigvalsh((C + np.swapaxes(C, 1, 2)) / 2), axis=1)[:, ::-1][:, :m], 0, 1 - 1e-15)
        tr_all.append(-Te * np.sum(np.log(1 - lam), axis=1)); mx_all.append(-Te * np.log(1 - lam[:, 0]))
    res = (np.sort(np.concatenate(tr_all)), np.sort(np.concatenate(mx_all)))
    _COINT_MC[key] = res
    return res

@bi('jcitest')
def _b_jcitest(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    model = _s(o.get('model', 'H1')).upper()
    if model not in ('H2', 'H1*', 'H1', 'H*'):
        raise MError("jcitest: model '%s' is not supported in this simulator (use H2, H1*, H1 or H*)." % model)
    q = int(_f(o.get('lags', 0)))
    test = _s(o.get('test', 'trace')).lower()
    alpha = float(_f(o.get('alpha', 0.05)))
    disp = _s(o.get('display', 'summary')).lower()
    A = np.asarray(_n(Y), dtype=float)
    A = A[~np.any(np.isnan(A), axis=1)]
    T0, n = A.shape
    if n > 6:
        raise MError('jcitest: at most 6 series in this simulator.')
    lam, B, Teff, _ = _joh_core(A, model, q)
    tr, mx = _joh_stats(lam, Teff, n)
    stat = tr if test == 'trace' else mx
    pv, cv = np.zeros(n), np.zeros(n)
    for r in range(n):
        sims = _joh_mc(model, n - r)[0 if test == 'trace' else 1]
        pv[r] = max(0.001, float(np.mean(sims >= stat[r])))
        cv[r] = float(np.quantile(sims, 1 - alpha))
    h = (pv <= alpha).astype(float)
    if disp != 'off':
        lines = ['', '************************', 'Results Summary (Test 1)', '', 'Data: Y', 'Effective sample size: %d' % Teff, 'Model: %s' % model,
                 'Lags: %d' % q, 'Statistic: %s' % ('trace' if test == 'trace' else 'maxeig'), 'Significance level: %.2f' % alpha, '',
                 'r  h  stat      cValue   pValue   eigVal   ', '----------------------------------------']
        for r in range(n):
            lines.append('%-2d %-2d %-9.4f %-8.4f %-8.4f %-8.4f' % (r, int(h[r]), stat[r], cv[r], pv[r], lam[r]))
        lines.append('')
        lines.append('(Critical values and p-values from %d Monte Carlo replications of the asymptotic distribution, fixed seed.)' % 10000)
        _out('\n'.join(lines) + '\n\n')
    row = lambda v: _r(np.asarray(v, dtype=float).reshape(1, -1))
    mles = MStruct({'eigVal': row(lam)})
    outs = [row(h), row(pv), row(stat), row(cv), mles]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

def _eg_tau(Y, creg, lags):
    y1 = Y[:, 0]; X = Y[:, 1:]
    T_ = Y.shape[0]
    cols = [X]
    if creg in ('c', 'ct', 'ctt'):
        cols.insert(0, np.ones((T_, 1)))
    if creg in ('ct', 'ctt'):
        cols.insert(1, np.arange(1, T_ + 1, dtype=float).reshape(-1, 1))
    if creg == 'ctt':
        cols.insert(2, (np.arange(1, T_ + 1, dtype=float) ** 2).reshape(-1, 1))
    Xr = np.hstack(cols)
    b, *_ = np.linalg.lstsq(Xr, y1, rcond=None)
    e = y1 - Xr @ b
    bb, cov, ee, XX, YY = _df_regress(e, 'ar', lags)
    tau = (bb[0] - 1) / math.sqrt(cov[0, 0])
    zstat = YY.size * (bb[0] - 1) / (1 - np.sum(bb[1:1 + lags]))
    return tau, zstat, b, e

@bi('egcitest')
def _b_egcitest(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    creg = _s(o.get('creg', 'c')).lower()
    lags = int(_f(o.get('lags', 0)))
    test = _s(o.get('test', 't1')).lower()
    alpha = float(_f(o.get('alpha', 0.05)))
    A = np.asarray(_n(Y), dtype=float)
    A = A[~np.any(np.isnan(A), axis=1)]
    T_, n = A.shape
    if n < 2:
        raise MError('egcitest needs at least two series (columns).')
    tau, zst, b, e = _eg_tau(A, creg, lags)
    stat = tau if test == 't1' else zst
    key = ('eg', creg, n, T_, lags, test)
    if key not in _COINT_MC:
        rs = np.random.RandomState(777 + n)
        sims = []
        for r_ in range(4000):
            W = np.cumsum(rs.standard_normal((T_, n)), axis=0)
            t_, z_, _, _ = _eg_tau(W, creg, lags)
            sims.append(t_ if test == 't1' else z_)
        _COINT_MC[key] = np.sort(sims)
    sims = _COINT_MC[key]
    p = float(np.mean(sims <= stat)); p = min(max(p, 0.001), 0.999)
    cv = float(np.quantile(sims, alpha))
    reg1 = MStruct({'coeff': _r(b.reshape(-1, 1)), 'res': _r(e.reshape(-1, 1)), 'num': float(T_)})
    outs = [float(stat < cv), p, float(stat), cv, reg1]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---------------------------------------------------------------- vecm
def _is_vecm(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'vecm'

@bi('vecm')
def _b_vecm(n, r, q, *a, nargout=1):
    nn, rr, qq = int(_f(n)), int(_f(r)), int(_f(q))
    sr = np.empty((1, qq), dtype=object)
    for i in range(qq):
        sr[0, i] = np.full((nn, nn), np.nan)
    f = {'Description': '%d-Dimensional Rank = %d VEC(%d) Model' % (nn, rr, qq), 'NumSeries': float(nn), 'Rank': float(rr), 'P': float(qq + 1),
         'Constant': np.full((nn, 1), np.nan), 'Adjustment': np.full((nn, rr), np.nan), 'Cointegration': np.full((nn, rr), np.nan),
         'Impact': np.full((nn, nn), np.nan), 'ShortRun': MCell(sr), 'Covariance': np.full((nn, nn), np.nan)}
    return MStruct(f, {'model': 'vecm', 'n': nn, 'r': rr, 'q': qq, 'est': False})

def _vecm_estimate(Mdl, Y, *a, nargout=1):
    h = Mdl.h; n, r, q = h['n'], h['r'], h['q']
    _, o = _nv_opts(list(a))
    model = _s(o.get('model', 'H1')).upper()
    if model not in ('H1', 'H2', 'H1*'):
        raise MError("vecm estimate: model '%s' is not supported in this simulator (H1, H1*, H2)." % model)
    A = np.asarray(_n(Y), dtype=float)
    A = A[~np.any(np.isnan(A), axis=1)]
    if A.shape[1] != n:
        raise MError('The data must have %d columns.' % n)
    lam, Bf, Teff, (R0, R1, S00, S01, S11, Z0, Z1, Z2) = _joh_core(A, model, q)
    Bfull = Bf[:, :r]
    B = Bfull[:n]
    if r > 0:
        Nrm = np.linalg.inv(B[:r, :r]) if abs(np.linalg.det(B[:r, :r])) > 1e-12 else np.eye(r)
        B = B @ Nrm; Bfull = Bfull @ Nrm
    alpha_ = (S01 @ Bfull) @ np.linalg.inv(Bfull.T @ S11 @ Bfull) if r > 0 else np.zeros((n, 0))
    ECT = Z1 @ Bfull if r > 0 else np.zeros((Teff, 0))
    resid0 = Z0 - ECT @ alpha_.T
    Gam = [np.zeros((n, n)) for _ in range(q)]; c = np.zeros(n)
    if Z2 is not None:
        coef = np.linalg.lstsq(Z2, resid0, rcond=None)[0]
        for i in range(q):
            Gam[i] = coef[i * n:(i + 1) * n].T
        if model == 'H1':
            c = coef[q * n]
    if model == 'H1*' and r > 0:
        c = alpha_ @ Bfull[n]
    E = resid0 - (Z2 @ np.linalg.lstsq(Z2, resid0, rcond=None)[0] if Z2 is not None else 0)
    Sig = E.T @ E / Teff
    sr = np.empty((1, q), dtype=object)
    for i in range(q):
        sr[0, i] = _r(Gam[i])
    fo = dict(Mdl.f)
    fo.update({'Constant': _r(c.reshape(-1, 1)), 'Adjustment': _r(alpha_), 'Cointegration': _r(B), 'Impact': _r(alpha_ @ B.T),
               'ShortRun': MCell(sr), 'Covariance': _r(Sig)})
    ll = -0.5 * Teff * (n * math.log(2 * math.pi) + math.log(np.linalg.det(Sig)) + n)
    hh = dict(h); hh.update({'est': True, 'alpha': alpha_, 'B': B, 'c': c, 'G': Gam, 'Sig': Sig, 'T': Teff, 'logL': ll, 'Y': A, 'model': 'vecm', 'jmodel': model})
    E_ = MStruct(fo, hh)
    return (E_, MStruct({}), ll) if nargout >= 3 else ((E_, MStruct({})) if nargout == 2 else E_)

def _vecm_var(M):
    h = M.h; n, q = h['n'], h['q']
    Pi = h['alpha'] @ h['B'].T if h['r'] > 0 else np.zeros((n, n))
    G = h['G']
    As = []
    A1 = np.eye(n) + Pi + (G[0] if q >= 1 else 0)
    As.append(A1)
    for i in range(1, q):
        As.append(G[i] - G[i - 1])
    if q >= 1:
        As.append(-G[q - 1])
    return As, h['c']

def _vecm_forecast(M, H, Y0, *a, nargout=1):
    As, c = _vecm_var(M)
    Hn = int(_f(H)); Yh = np.asarray(_n(Y0), dtype=float)
    p = len(As)
    if Yh.shape[0] < p:
        raise MError('Y0 needs at least %d rows of presample data.' % p)
    hist = list(Yh)
    out = []
    for t in range(Hn):
        y = c.copy()
        for i, Ai in enumerate(As):
            y = y + Ai @ hist[-1 - i]
        hist.append(y); out.append(y)
    return _r(np.array(out))

def _vecm_simulate(M, nobs, *a, nargout=1):
    As, c = _vecm_var(M)
    _, o = _nv_opts(list(a))
    T_ = int(_f(nobs)); n = M.h['n']; p = len(As)
    Y0 = np.asarray(_n(o['y0']), dtype=float) if 'y0' in o else M.h['Y'][-p:]
    L = np.linalg.cholesky(M.h['Sig'] + 1e-14 * np.eye(n))
    hist = list(Y0); out = []
    for t in range(T_):
        y = c + L @ _R.rs.standard_normal(n)
        for i, Ai in enumerate(As):
            y = y + Ai @ hist[-1 - i]
        hist.append(y); out.append(y)
    return _r(np.array(out))

def _vecm_summarize(M, nargout=1):
    h = M.h
    if not h.get('est'):
        _out(_dispstr('Mdl', M)); return
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['T'], '    Model: %s' % h['jmodel'], '    LogLikelihood: %.6g' % h['logL'], '',
             '    Cointegration B (normalized):']
    for i in range(h['n']):
        lines.append('      ' + ''.join('%12.5f' % v for v in h['B'][i]))
    lines += ['', '    Adjustment A:']
    for i in range(h['n']):
        lines.append('      ' + ''.join('%12.5f' % v for v in h['alpha'][i]))
    lines += ['', '    Constant: ' + ''.join('%12.5f' % v for v in h['c'])]
    _out('\n'.join(lines) + '\n\n')

# ---------------------------------------------------------------- dispatch and display
def _econ2_dispatch(name, table):
    base = _BI[name]
    def w(*a, nargout=1):
        if a:
            for test, fn in table:
                if test(a[0]):
                    return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = w

_econ2_dispatch('estimate', [(_is_cv, _cv_estimate), (_is_vecm, _vecm_estimate)])
_econ2_dispatch('summarize', [(_is_cv, _cv_summarize), (_is_vecm, _vecm_summarize)])
_econ2_dispatch('infer', [(_is_cv, _cv_infer)])
_econ2_dispatch('forecast', [(_is_cv, _cv_forecast), (_is_vecm, _vecm_forecast)])
_econ2_dispatch('simulate', [(_is_cv, _cv_simulate), (_is_vecm, _vecm_simulate), (_is_mc, _mc_simulate)])
_BI['redistribute'] = lambda mc, n, *a, nargout=1: _mc_redistribute(mc, n, *a, nargout=nargout)

_dispstr_e2 = _dispstr
def _dispstr(name, x):
    if _is_cv(x):
        f = x.f
        cell = lambda c: '{' + ' '.join(_g(v, 5) for v in _vals_of(c)) + '}'
        lines = ['%s = ' % name, '', '  %s with properties:' % x.h['model'], '', '     Description: "%s"' % f['Description'],
                 '               P: %d' % x.h['P'], '               Q: %d' % x.h['Q'], '        Constant: %s' % _g(float(_f(f['Constant'])), 5),
                 '           GARCH: %s' % cell(f['GARCH']), '            ARCH: %s' % cell(f['ARCH']), '        Leverage: %s' % cell(f['Leverage']),
                 '          Offset: %s' % _g(float(_f(f['Offset'])), 5)]
        return '\n'.join(lines) + '\n\n'
    if _is_mc(x):
        n = int(x.f['NumStates'])
        names = '  '.join('"%s"' % s for s in x.f['StateNames'].a.ravel(order='F'))
        return '%s = \n\n  dtmc with properties:\n\n             P: [%d×%d double]\n    StateNames: [%s]\n     NumStates: %d\n\n' % (name, n, n, names, n)
    if _is_vecm(x):
        f = x.f
        return '%s = \n\n  vecm with properties:\n\n     Description: "%s"\n       NumSeries: %d\n            Rank: %d\n               P: %d\n%s\n' % (
            name, f['Description'], int(f['NumSeries']), int(f['Rank']), int(f['P']),
            '' if not x.h.get('est') else '        Constant: [%d×1 vector]\n      Adjustment: [%d×%d matrix]\n   Cointegration: [%d×%d matrix]\n      Covariance: [%d×%d matrix]\n' % (
                x.h['n'], x.h['n'], x.h['r'], x.h['n'], x.h['r'], x.h['n'], x.h['n']))
    return _dispstr_e2(name, x)

_class_e2 = _class
def _class(x):
    if _is_cv(x):
        return x.h['model']
    if _is_mc(x):
        return 'dtmc'
    if _is_vecm(x):
        return 'vecm'
    return _class_e2(x)

_init_ns()
