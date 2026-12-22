
# =====================================================================================
# mlrt_stat2 (2.6): state-space models, HAC/FGLS, regARIMA, Markov switching, Bayesian and mixed linear
# models, maximum likelihood, tests, finance, clustering, trees and other learners
# =====================================================================================
def _nhess(f, x, h=1e-4):
    x = np.asarray(x, float); n = x.size; H = np.zeros((n, n)); d = h * np.maximum(1, np.abs(x)) ; f0 = f(x); I = np.diag(d)
    for i in range(n):
        H[i, i] = (f(x + I[i]) - 2 * f0 + f(x - I[i])) / d[i] ** 2
        for j in range(i): H[i, j] = H[j, i] = (f(x + I[i] + I[j]) - f(x + I[i] - I[j]) - f(x - I[i] + I[j]) + f(x - I[i] - I[j])) / (4 * d[i] * d[j])
    return H
def _fminr(f, x0, rounds=3):
    """robust local minimiser: BFGS and Nelder-Mead in turn"""
    from scipy.optimize import minimize
    g = lambda x: (lambda v: v if np.isfinite(v) else 1e10)(f(x)); x = np.asarray(x0, float); v = g(x)
    for _ in range(rounds):
        o = v
        for m, op in (('BFGS', {'maxiter': 500}), ('Nelder-Mead', {'maxiter': 400 * x.size, 'maxfev': 600 * x.size, 'xatol': 1e-9, 'fatol': 1e-10})):
            r = minimize(g, x, method=m, options=op)
            if r.fun < v: x, v = r.x, float(r.fun)
        if o - v < 1e-9 * (1 + abs(v)): break
    return x, v
def _pinvh(H):
    try: return np.linalg.inv(H)
    except np.linalg.LinAlgError: return np.linalg.pinv(H)
def _coltab(names, b, se, dof=None, extra=None):
    t = b / np.where(se > 0, se, np.nan); p = 2 * (_st().t.sf(np.abs(t), dof) if dof else _st().norm.sf(np.abs(t)))
    return MTable([b.reshape(-1, 1), se.reshape(-1, 1), t.reshape(-1, 1), p.reshape(-1, 1)], ['Value', 'StandardError', 'TStatistic', 'PValue'], list(names))
def _ptab(T, title=''):
    _EMIT[0]('out', (' \n%s\n \n' % title if title else '') + _tb_disp_body(T) + '\n')
def _ret(r, nargout): return tuple(r[:nargout]) if nargout > 1 else r[0]
def _yes(o, k, d=True): return bool(_t(o[k])) if k in o and type(o[k]) is not str else (d if k not in o else o[k].lower() in ('on', 'true'))
def _icpt(X, o, d=True): return np.column_stack([np.ones(len(X)), X]) if _yes(o, 'intercept', d) else X

# ---------------------------------------------------------------- likelihood-based tests, robust covariance
def _chi_test(st, k, alpha):
    p = float(_st().chi2.sf(st, k)); return p < alpha, p, float(st), float(_st().chi2.ppf(1 - alpha, k))
@bi('lratiotest')
def _b_lratiotest(u, r, dof, alpha=0.05, nargout=1): return _ret(_chi_test(2 * (_f(u) - _f(r)), _f(dof), _f(alpha)), nargout)
@bi('lmtest')
def _b_lmtest(s, C, dof, alpha=0.05, nargout=1): s = _flat(s).astype(float); return _ret(_chi_test(s @ _mm(C) @ s, _f(dof), _f(alpha)), nargout)
@bi('waldtest')
def _b_waldtest(r, R, V, alpha=0.05, nargout=1): r, R = _flat(r).astype(float), _mm(R); return _ret(_chi_test(r @ np.linalg.solve(R @ _mm(V) @ R.T, r), r.size, _f(alpha)), nargout)
@bi('aicbic')
def _b_aicbic(L, k, n=None, *a, nargout=1):
    L, k = _mm(L), _mm(k); r = [_r(-2 * L + 2 * k)]
    if n is not None: r.append(_r(-2 * L + k * np.log(_mm(n))))
    return _ret(r, nargout)
_HACW = {'BT': (1.1447, 1, lambda z: np.maximum(1 - np.abs(z), 0)), 'PZ': (2.6614, 2, lambda z: np.where(np.abs(z) <= .5, 1 - 6 * z ** 2 + 6 * np.abs(z) ** 3, 2 * np.maximum(1 - np.abs(z), 0) ** 3)),
         'QS': (1.3221, 2, lambda z: np.where(z == 0, 1.0, 25 / (12 * np.pi ** 2 * np.where(z == 0, 1, z) ** 2) * (np.sin(6 * np.pi * z / 5) / np.where(z == 0, 1, 6 * np.pi * z / 5) - np.cos(6 * np.pi * z / 5)))),
         'TR': (0.6611, 2, lambda z: (np.abs(z) <= 1) * 1.0), 'TH': (1.7462, 2, lambda z: np.where(np.abs(z) <= 1, (1 + np.cos(np.pi * z)) / 2, 0))}
@bi('hac')
def _b_hac(X, y=None, *a, nargout=1):
    a = list(a)
    if type(X) is MStruct:
        a = ([y] if y is not None else []) + a; h = X.h; D, yy = h.get('D'), h.get('Y')
        if D is None: raise MError('hac: pass X and y (a fitted model does not keep its data here).')
        o = _o2(a); names = h['names']
    else:
        if type(X) is MTable:
            a = ([y] if y is not None else []) + a; o = _o2(a); nm = _s(o['responsevariable']) if 'responsevariable' in o else X.names[-1]; yy = X.cols[X.names.index(nm)].ravel(); pn = [n for n in X.names if n != nm]; D = np.column_stack([X.cols[X.names.index(n)] for n in pn])
        else: o = _o2(a); D, yy = _mm(X), _flat(y).astype(float); D = D.T if D.shape[0] == 1 and yy.size > 1 else D; pn = ['x%d' % (j + 1) for j in range(D.shape[1])]
        ok = ~(np.isnan(yy) | np.isnan(D).any(1)); yy, D = yy[ok], D[ok]; names = (['Const'] if _yes(o, 'intercept') else []) + pn; D = _icpt(D, o)
    b, e, XX = _ols(D, yy); T, k = D.shape; typ = _s(o.get('type', 'HAC')).upper(); w = o.get('weights', 'HC0' if typ == 'HC' else 'BT'); w = _s(w).upper() if type(w) in (str, MStr) else w
    if typ == 'HC':
        h = np.einsum('ij,jk,ik->i', D, XX, D); om = {'CLM': np.full(T, e @ e / (T - k)), 'HC0': e ** 2, 'HC1': e ** 2 * T / (T - k), 'HC2': e ** 2 / (1 - h), 'HC3': e ** 2 / (1 - h) ** 2, 'HC4': e ** 2 / (1 - h) ** np.minimum(4, h / h.mean())}
        om = om[w] if type(w) is str else _flat(w); V = XX @ (D.T * om) @ D @ XX
    else:
        Z = D * e[:, None]
        if _f(o.get('whiten', 0.0)) > 0: p = int(_f(o['whiten'])); L = np.column_stack([Z[p - i - 1:T - i - 1] for i in range(p)]); Phi = np.linalg.lstsq(L, Z[p:], rcond=None)[0]; Zw = Z[p:] - L @ Phi
        else: Zw, Phi = Z, None
        n = len(Zw); c, q, ker = _HACW.get(w if type(w) is str else 'BT', _HACW['BT']); bw = o.get('bandwidth')
        if type(bw) is not float:
            W = Zw[:, 1:] if names[0] in ('Const', '(Intercept)') and k > 1 else Zw; num = den = 0.0
            for j in range(W.shape[1]):
                z = W[:, j]; r = float(z[1:] @ z[:-1] / (z[:-1] @ z[:-1])); s2 = float(np.mean((z[1:] - r * z[:-1]) ** 2)); den += s2 ** 2 / (1 - r) ** 4; num += 4 * r ** 2 * s2 ** 2 / ((1 - r) ** 6 * (1 + r) ** 2) if q == 1 else 4 * r ** 2 * s2 ** 2 / (1 - r) ** 8
            bw = c * (num / den * n) ** (1 / 3 if q == 1 else 1 / 5)
        S = Zw.T @ Zw; ww = ker(np.arange(1, n) / bw) if type(w) is str else _flat(w)
        for l in range(1, n):
            if l > ww.size or (ww[l - 1] == 0 and w != 'QS'): break
            G = Zw[l:].T @ Zw[:-l]; S += ww[l - 1] * (G + G.T)
        if Phi is not None: p = len(Phi) // k; M = np.linalg.inv(np.eye(k) - sum(Phi[i * k:(i + 1) * k] for i in range(p))); S = M.T @ S @ M * T / n
        V = XX @ S @ XX * (T / (T - k) if _yes(o, 'smallt') else 1)
    se = np.sqrt(np.diag(V))
    if _s(o.get('display', 'cov' if nargout else 'cov')).lower() != 'off' and nargout < 1 or 'display' in o and _s(o['display']).lower() != 'off': _ptab(MTable([_colv(b), _colv(se)], ['Coeff', 'SE'], names), 'Estimator type: %s\nEstimation method: %s' % (typ, w))
    return _ret((_r(V), _colv(se), _colv(b)), nargout)
@bi('fgls')
def _b_fgls(X, y=None, *a, nargout=1):
    from scipy.linalg import toeplitz, solve_triangular
    o = _o2(a); D = _icpt(_mm(X), o); yy = _flat(y).astype(float); T, k = D.shape; mdl = _s(o.get('innovmdl', 'AR')).upper(); p = int(_f(o.get('arlags', 1.0))); b, e, XX = _ols(D, yy)
    for _ in range(int(_f(o.get('numiter', 1.0)))):
        if mdl == 'AR':
            L = np.column_stack([e[p - i - 1:T - i - 1] for i in range(p)]); ph = np.linalg.lstsq(L, e[p:], rcond=None)[0]; u = e[p:] - L @ ph; s2 = u @ u / (T - p)
            ps = np.zeros(max(T, 2000)); ps[0] = 1
            for j in range(1, ps.size): ps[j] = sum(ph[i] * ps[j - i - 1] for i in range(min(p, j)))
            g = np.array([ps[:ps.size - l] @ ps[l:] for l in range(T)]) * s2; Om = toeplitz(g)
        else: hh = np.einsum('ij,jk,ik->i', D, XX, D); Om = np.diag({'HC0': e ** 2, 'HC1': e ** 2 * T / (T - k), 'HC2': e ** 2 / (1 - hh), 'HC3': e ** 2 / (1 - hh) ** 2, 'CLM': np.full(T, e @ e / (T - k))}.get(mdl, e ** 2))
        C = np.linalg.cholesky(Om); Dw, yw = solve_triangular(C, D, lower=True), solve_triangular(C, yy, lower=True); b, _, V = _ols(Dw, yw); e = yy - D @ b
    se = np.sqrt(np.diag(V))
    if 'display' in o and _s(o['display']).lower() != 'off': _ptab(MTable([_colv(b), _colv(se)], ['Coeff', 'SE'], (['Const'] if _yes(o, 'intercept') else []) + ['x%d' % (j + 1) for j in range(_mm(X).shape[1])]), 'OLS Estimates')
    return _ret((_colv(b), _colv(se), _r(V), None), nargout)
@bi('chowtest')
def _b_chowtest(X, y, bp, *a, nargout=1):
    o = _o2(a); D, yy = _icpt(_mm(X), o), _flat(y).astype(float); T, k = D.shape; al = _f(o.get('alpha', .05)); R = []
    s = lambda A, z: float((lambda e: e @ e)(z - A @ np.linalg.lstsq(A, z, rcond=None)[0]))
    for m in _flat(bp).astype(int):
        if _s(o.get('test', 'breakpoint')).lower() == 'forecast': r0, r1 = s(D, yy), s(D[:m], yy[:m]); q, d = T - m, m - k
        else: r0, r1 = s(D, yy), s(D[:m], yy[:m]) + s(D[m:], yy[m:]); q, d = k, T - 2 * k
        F = ((r0 - r1) / q) / (r1 / d); p = _st().f.sf(F, q, d); R.append((p < al, p, F, _st().f.ppf(1 - al, q, d)))
    R = np.array(R); return _ret((_r(R[:, 0].reshape(1, -1) > 0),) + tuple(_r(R[:, j].reshape(1, -1)) for j in (1, 2, 3)), nargout)
def _recres(D, y):
    T, k = D.shape; w, B = np.zeros(T - k), []
    P = np.linalg.pinv(D[:k].T @ D[:k]); b = P @ D[:k].T @ y[:k]
    for t in range(k, T): x = D[t]; f = 1 + x @ P @ x; v = y[t] - x @ b; w[t - k] = v / math.sqrt(f); K = P @ x / f; b = b + K * v; P = P - np.outer(K, x @ P); B.append(b)
    return w, np.array(B).T
@bi('recreg')
def _b_recreg(X, y, *a, nargout=0):
    o = _o2(a); D = _icpt(_mm(X), o); w, B = _recres(D, _flat(y).astype(float))
    if not nargout: _BI['plot'](_r(np.arange(D.shape[1] + 1.0, len(D) + 1).reshape(-1, 1)), _r(B.T)); _BI['title']('Recursive coefficients')
    return _ret((_r(B), None), nargout) if nargout else None
@bi('cusumtest')
def _b_cusumtest(X, y, *a, nargout=0):
    o = _o2(a); D = _icpt(_mm(X), o); T, k = D.shape; w, _ = _recres(D, _flat(y).astype(float)); n = T - k; W = np.cumsum(w) / np.std(w, ddof=1); al = _f(o.get('alpha', .05)); c = {.01: 1.143, .05: .948, .1: .850}.get(round(al, 4), .948); bd = c * math.sqrt(n) * (1 + 2 * np.arange(1, n + 1) / n); h = bool((np.abs(W) > bd).any())
    if not nargout: t = _r(np.arange(k + 1.0, T + 1).reshape(-1, 1)); _BI['plot'](t, _r(np.column_stack([W, bd, -bd]))); _BI['title']('CUSUM test'); _BI['legend']('CUSUM', 'Upper bound', 'Lower bound'); return None
    return _ret((h, _r(np.r_[np.zeros(0), W].reshape(1, -1))), nargout)
@bi('collintest')
def _b_collintest(X, *a, nargout=0):
    o = _o2(a); nm = X.names if type(X) is MTable else None; D = np.column_stack(X.cols) if type(X) is MTable else _mm(X); S = D / np.linalg.norm(D, axis=0); _, s, V = np.linalg.svd(S, full_matrices=False); ph = (V.T / s) ** 2; P = (ph / ph.sum(1, keepdims=True)).T; ci = s[0] / s
    if not nargout or _s(o.get('display', 'off')) == 'on': _ptab(MTable([_colv(s), _colv(ci)] + [P[:, [j]] for j in range(len(s))], ['sValue', 'condIdx'] + list(nm or ['Var%d' % (j + 1) for j in range(len(s))])), 'Variance Decomposition')
    return _ret((_colv(s), _colv(ci), _r(P)), nargout) if nargout else None
@bi('corrplot')
def _b_corrplot(X, *a, nargout=0):
    nm = list(X.names) if type(X) is MTable else None; D = np.column_stack([c for c in X.cols if type(c) is np.ndarray]) if type(X) is MTable else _mm(X); R = np.corrcoef(D.T); n, k = D.shape
    if nargout: tt = R * np.sqrt((n - 2) / np.maximum(1 - R ** 2, 1e-300)); return _ret((_r(R), _r(np.where(np.eye(k) > 0, 1, 2 * _st().t.sf(np.abs(tt), n - 2)))), nargout)
    for i in range(k):
        for j in range(k):
            _BI['subplot'](float(k), float(k), float(i * k + j + 1))
            if i == j: _BI['histogram'](_r(D[:, j]))
            else: _BI['scatter'](_colv(D[:, j]), _colv(D[:, i]), 6.0, 'filled'); _BI['title']('%.2f' % R[i, j])
            if i == k - 1: _BI['xlabel'](nm[j] if nm else 'var%d' % (j + 1))
            if j == 0: _BI['ylabel'](nm[i] if nm else 'var%d' % (i + 1))
@bi('vratiotest')
def _b_vratiotest(y, *a, nargout=1):
    o = _o2(a); y = _flat(y).astype(float); q = int(_f(o.get('period', 2.0))); iid = _yes(o, 'iid', False); T = y.size - 1; n = T // q * q; y = y[:n + 1]; d = np.diff(y); mu = d.mean(); s1 = ((d - mu) ** 2).sum() / (n - 1); m = q * (n - q + 1) * (1 - q / n); sq = ((y[q:] - y[:-q] - q * mu) ** 2).sum() / m; r = sq / s1
    if iid: v = 2 * (2 * q - 1) * (q - 1) / (3 * q * n)
    else: e = (d - mu) ** 2; v = sum((2 * (q - j) / q) ** 2 * (e[j:] @ e[:-j]) / e.sum() ** 2 for j in range(1, q))
    z = (r - 1) / math.sqrt(v); al = _f(o.get('alpha', .05)); p = 2 * _st().norm.sf(abs(z)); return _ret((bool(p < al), float(p), float(z), float(_st().norm.ppf(1 - al / 2)), float(r)), nargout)
@bi('gctest')
def _b_gctest(c, e=None, *a, nargout=1):
    a = list(a); Z = None
    if a and type(a[0]) is not str: Z = _mm(a.pop(0))
    o = _o2(a); Y1, Y2 = _mm(c), _mm(e); p = int(_f(o.get('numlags', 1.0))); T = len(Y1); con = _yes(o, 'constant'); lag = lambda Y: np.column_stack([Y[p - i - 1:T - i - 1] for i in range(p)]); y = Y2[p:]; R = np.column_stack(([np.ones(T - p)] if con else []) + [lag(Y2)] + ([lag(Z)] if Z is not None else [])); U = np.column_stack([R, lag(Y1)]); q = p * Y1.shape[1] * Y2.shape[1]; al = _f(o.get('alpha', .05))
    B = np.linalg.lstsq(U, y, rcond=None)[0]; E = y - U @ B; S = E.T @ E / (T - p); k0 = R.shape[1]; V = np.kron(S, np.linalg.inv(U.T @ U)); ix = np.concatenate([np.arange(k0, U.shape[1]) + j * U.shape[1] for j in range(Y2.shape[1])]); b = B.T.ravel()[ix]; W = float(b @ np.linalg.solve(V[np.ix_(ix, ix)], b))
    if _s(o.get('test', 'chi-square')).lower() == 'f': d2 = T - p - U.shape[1]; F = W / q * d2 / (T - p); return _ret((bool(_st().f.sf(F, q, d2) < al), float(_st().f.sf(F, q, d2)), float(F), float(_st().f.ppf(1 - al, q, d2))), nargout)
    return _ret(_chi_test(W, q, al), nargout)
@bi('arma2ar')
def _b_arma2ar(ar, ma, n=None, nargout=1): return _arma_conv([-v for v in _lagc(ma)], [-v for v in _lagc(ar)], n, -1)
@bi('arma2ma')
def _b_arma2ma(ar, ma, n=None, nargout=1): return _arma_conv(_lagc(ar), _lagc(ma), n, 1)
def _lagc(v): return [] if v is None or _numel(v) == 0 else ([float(_f(q)) for q in v.a.ravel()] if type(v) is MCell else [float(q) for q in _flat(v)])
def _arma_conv(ph, th, n, sg):
    N = int(_f(n)) if n is not None and _numel(n) else 1000; ps = np.zeros(N + 1); ps[0] = 1
    for j in range(1, N + 1): ps[j] = (th[j - 1] if j <= len(th) else 0) + sum(ph[i] * ps[j - i - 1] for i in range(min(len(ph), j)))
    r = sg * ps[1:]
    if n is None: k = np.flatnonzero(np.abs(r) > 1e-6); r = r[:(k[-1] + 1 if k.size else 1)]
    return _r(r.reshape(1, -1))

# ---------------------------------------------------------------- state-space models
def _ss_default0(A, B, st=None):
    m = len(A); BB = B @ B.T
    if st is None:
        ev = np.abs(np.linalg.eigvals(A)) if m else np.zeros(0)
        if (ev < 1 - 1e-10).all(): st = [0] * m
        else:
            st = []
            for i in range(m): st.append(1 if A[i, i] == 1 and np.abs(np.delete(A[i], i)).sum() == 0 and BB[i, i] == 0 else 2)
            ch = [i for i in range(m) if st[i] == 2]
            for i in ch:   # a stationary block that depends on no unstable state
                R = {i}
                while True:
                    N = R | {j for r in R for j in range(m) if A[r, j]}
                    if N == R: break
                    R = N
                J = sorted(R)
                if np.abs(np.linalg.eigvals(A[np.ix_(J, J)])).max() < 1 - 1e-10: st[i] = 0
    a, P = np.zeros(m), np.zeros((m, m)); s = [i for i in range(m) if st[i] == 0]
    if s:
        from scipy.linalg import solve_discrete_lyapunov
        J = np.ix_(s, s); P[J] = solve_discrete_lyapunov(A[J], BB[J])
    for i in range(m):
        if st[i] == 1: a[i] = 1
        if st[i] == 2: P[i, i] = 1e7
    return a, P
def _ss_filter(M, Y):
    A, B, C, D, a, P = M; Q, R = B @ B.T, D @ D.T; T, n = Y.shape; m = len(A); ll = 0.0; out = dict(ap=np.zeros((T, m)), Pp=np.zeros((T, m, m)), af=np.zeros((T, m)), Pf=np.zeros((T, m, m)))
    I = np.eye(m)
    for t in range(T):
        a = A @ a; P = A @ P @ A.T + Q; out['ap'][t], out['Pp'][t] = a, P; ok = ~np.isnan(Y[t])
        if ok.any():
            Ct = C[ok]; v = Y[t, ok] - Ct @ a; F = Ct @ P @ Ct.T + R[np.ix_(ok, ok)]
            try: L = np.linalg.cholesky(F)
            except np.linalg.LinAlgError: return -np.inf, out
            z = np.linalg.solve(L, v); ll -= .5 * (ok.sum() * math.log(2 * math.pi) + 2 * np.log(np.diag(L)).sum() + z @ z); K = np.linalg.solve(F, Ct @ P).T; a = a + K @ v; J = I - K @ Ct; P = J @ P @ J.T + K @ R[np.ix_(ok, ok)] @ K.T
        out['af'][t], out['Pf'][t] = a, P
    return ll, out
def _ss_smooth(M, o):
    A = M[0]; T = len(o['af']); a, P = o['af'].copy(), o['Pf'].copy()
    for t in range(T - 2, -1, -1): G = o['Pf'][t] @ A.T @ np.linalg.pinv(o['Pp'][t + 1], hermitian=True); a[t] += G @ (a[t + 1] - o['ap'][t + 1]); P[t] += G @ (P[t + 1] - o['Pp'][t + 1]) @ G.T
    return a, P
@bi('ssm')
def _b_ssm(*a, nargout=1):
    a = list(a)
    if type(a[0]) is MFunc: return MNew('ssm', {'ParamMap': a[0]}, _SSM_M, _ss_show, x={'map': a[0]})
    pos = []
    while a and type(a[0]) not in (str, MStr): pos.append(_mm(a.pop(0)))
    o = _o2(a); A, B, C = pos[:3]; D = pos[3] if len(pos) > 3 and pos[3].size else np.zeros((len(C), 1)); g = lambda k: _mm(o[k]) if k in o and _numel(o[k]) else None
    return _ss_obj(A, B, C, D, g('mean0'), g('cov0'), [int(v) for v in _flat(o['statetype'])] if 'statetype' in o and _numel(o['statetype']) else None)
def _ss_obj(A, B, C, D, m0, P0, st): return MNew('ssm', {'A': _r(A), 'B': _r(B), 'C': _r(C), 'D': _r(D), 'Mean0': _r(m0) if m0 is not None else _E(), 'Cov0': _r(P0) if P0 is not None else _E(), 'StateType': _r(np.array([st], float)) if st else _E()}, _SSM_M, _ss_show, x={'raw': (A, B, C, D, m0, P0, st)})
def _ss_show(x):
    if 'raw' not in x.x: return 'State-space model type: ssm\n\nThis state-space model is created using an implicit parameter-to-matrix mapping function.\n\n'
    A, B, C, D = x.x['raw'][:4]; return 'State-space model type: ssm\n\nState vector length: %d\nObservation vector length: %d\nState disturbance vector length: %d\nObservation innovation vector length: %d\nUnknown parameters for estimation: %s\n\nA =\n%s\nB =\n%s\nC =\n%s\nD =\n%s\n' % (len(A), len(C), B.shape[1], D.shape[1], sum(int(np.isnan(q).sum()) for q in (A, B, C, D)) or 'None', *[_body(_r(q)) + '\n' for q in (A, B, C, D)])
def _ss_mats(S, th=None):
    if 'map' in S.x:
        r = _callf(S.x['map'], _colv(th), nargout=S.x.get('nout', 4)) if th is not None else None
        if r is None: raise MError('The model has unknown parameters: use estimate, or give their values.')
        r = [None if v is None or _numel(v) == 0 else _mm(v) for v in r]; r += [None] * (7 - len(r)); A, B, C, D, m0, P0, st = r[:7]; st = [int(v) for v in st.ravel()] if st is not None else None; D = D if D is not None else np.zeros((len(C), 1))
    else:
        A, B, C, D, m0, P0, st = S.x['raw']
        if th is not None:
            k, L = 0, []
            for q in (A, B, C, D, m0, P0):
                if q is None: L.append(q); continue
                f = q.ravel(order='F').copy(); n = np.isnan(f); f[n] = th[k:k + n.sum()]; k += int(n.sum()); L.append(f.reshape(q.shape, order='F'))
            A, B, C, D, m0, P0 = L
        elif any(np.isnan(q).any() for q in (A, B, C, D)): raise MError('The model has unknown parameters (NaN): estimate them first.')
    d0, dP = _ss_default0(A, B, st); return A, B, C, D, (m0.ravel() if m0 is not None else d0), (P0 if P0 is not None else dP)
def _ss_nout(S):
    if 'map' in S.x and 'nout' not in S.x:
        f = S.x['map']; S.x['nout'] = 4
        for n in (7, 6, 5, 4, 3):
            try: _callf(f, _colv(S.x['p0']), nargout=n); S.x['nout'] = n; break
            except MError: continue
def _ss_estimate(S, Y, p0=None, *a, nargout=1):
    Y = _mm(Y); Y = Y.T if len(Y) == 1 and ('map' in S.x or len(S.x['raw'][2]) != Y.shape[1]) else Y; o = _o2(a); p0 = _flat(p0).astype(float)
    if 'map' in S.x: S.x['p0'] = p0; _ss_nout(S)
    lb, ub = [(_vecx(o[k]) if k in o and _numel(o[k]) else None) for k in ('lb', 'ub')]
    def nl(th):
        if (lb is not None and (th < lb).any()) or (ub is not None and (th > ub).any()): return np.inf
        try: return -_ss_filter(_ss_mats(S, th), Y)[0]
        except (np.linalg.LinAlgError, ValueError): return np.inf
    th, v = _fminr(nl, p0); V = _pinvh(_nhess(nl, th)); se = np.sqrt(np.maximum(np.diag(V), 0)); L = -v; k, T = th.size, len(Y); t = th / np.where(se > 0, se, np.nan)
    if _s(o.get('display', 'on')).lower() != 'off':
        A, B, C, D, m, P = _ss_mats(S, th); f = _ss_filter((A, B, C, D, m, P), Y)[1]; sd = np.sqrt(np.diag(f['Pf'][-1])); xf = f['af'][-1]
        rows = ''.join(' c(%d)    |%s  %s  %s  %s \n' % (i + 1, ('%.5f' % th[i]).rjust(10), ('%.5f' % se[i]).rjust(10), ('%.5f' % t[i]).rjust(10), ('%.5f' % (2 * _st().norm.sf(abs(t[i])))).rjust(9)) for i in range(k))
        fin = ''.join('          |  Final State   Std Dev     t Stat    Prob \n' if i < 0 else ' x(%d)    |%s  %s  %s  %s \n' % (i + 1, ('%.5f' % xf[i]).rjust(10), ('%.5f' % sd[i]).rjust(10), ('%.5f' % (xf[i] / sd[i] if sd[i] > 0 else np.inf)).rjust(10), ('%.5f' % (2 * _st().norm.sf(abs(xf[i] / sd[i])) if sd[i] > 0 else 0)).rjust(9)) for i in range(-1, len(xf)))
        _EMIT[0]('out', 'Method: Maximum likelihood (fminunc)\nSample size: %d\nLogarithmic  likelihood: %s\nAkaike   info criterion: %s\nBayesian info criterion: %s\n          |     Coeff       Std Err    t Stat     Prob  \n--------------------------------------------------\n%s          |\n%s' % (T, *[('%.6g' % q).rjust(12) for q in (L, -2 * L + 2 * k, -2 * L + k * math.log(T))], rows, fin))
    A, B, C, D, m, P = _ss_mats(S, th); E = _ss_obj(A, B, C, D, m.reshape(-1, 1), P, None); return _ret((E, _colv(th), _r(V), float(L), MStruct({'ExitFlag': 1.0})), nargout)
def _ss_run(S, Y, o): Y = _mm(Y); M = _ss_mats(S, _flat(o['params']).astype(float) if 'params' in o else None); Y = Y.T if Y.shape[1] != len(M[2]) and len(Y) == len(M[2]) else Y; return (M,) + _ss_filter(M, Y)
def _ss_out(a, P, k1, k2):
    f = {k1: _ccol([_colv(v) for v in a]), k2: _ccol([_r(v) for v in P])}
    return f
def _ss_mfilter(S, Y, *a, nargout=1): M, L, f = _ss_run(S, Y, _o2(a)); return _ret((_r(f['af']), float(L), MStruct(_ss_out(f['af'], f['Pf'], 'FilteredStates', 'FilteredStatesCov'))), nargout)
def _ss_msmooth(S, Y, *a, nargout=1): M, L, f = _ss_run(S, Y, _o2(a)); s, P = _ss_smooth(M, f); return _ret((_r(s), float(L), MStruct(_ss_out(s, P, 'SmoothedStates', 'SmoothedStatesCov'))), nargout)
def _ss_mforecast(S, h, Y, *a, nargout=1):
    M, L, f = _ss_run(S, Y, _o2(a)); A, B, C, D = M[:4]; x, P = f['af'][-1], f['Pf'][-1]; O = [[], [], [], []]
    for _ in range(int(_f(h))): x = A @ x; P = A @ P @ A.T + B @ B.T; O[0].append(C @ x); O[1].append(np.diag(C @ P @ C.T + D @ D.T)); O[2].append(x); O[3].append(np.diag(P))
    return _ret([_r(np.array(q)) for q in O], nargout)
def _ss_msim(S, T, *a, nargout=1):
    A, B, C, D, m, P = _ss_mats(S); T = int(_f(T)); w, V = np.linalg.eigh(P); w = np.where(w > 1e6, 0, np.maximum(w, 0)); x = m + V @ (np.sqrt(w) * _R.nrm((len(m), 1)).ravel()); X, Y, U, E = [], [], _R.nrm((T, B.shape[1])), _R.nrm((T, D.shape[1]))
    for t in range(T): x = A @ x + B @ U[t]; X.append(x); Y.append(C @ x + D @ E[t])
    return _ret((_r(np.array(Y)), _r(np.array(X)), _r(U), _r(E)), nargout)
_SSM_M = {'estimate': _ss_estimate, 'filter': _ss_mfilter, 'smooth': _ss_msmooth, 'forecast': _ss_mforecast, 'simulate': _ss_msim}

# ---------------------------------------------------------------- regression with ARIMA errors
@bi('regARIMA')
def _b_regarima(*a, nargout=1):
    a = list(a); n = [int(_f(a.pop(0))) for _ in range(3)] if len(a) >= 3 and type(a[0]) is float else [0, 0, 0]; o = _o2(a)
    if 'arlags' in o: n[0] = int(max(_flat(o['arlags'])))
    if 'malags' in o: n[2] = int(max(_flat(o['malags'])))
    if 'd' in o: n[1] = int(_f(o['d']))
    return _ra_obj(*n, None, 'intercept' not in o or np.isnan(_f(o['intercept'])))
def _ra_obj(p, d, q, e, ic):
    cr = lambda v: MCell(np.array([list(v)], dtype=object).reshape(1, -1)); N = np.nan
    return MNew('regARIMA', {'Description': '"Regression with ARIMA(%d,%d,%d) Error Model (Gaussian Distribution)"' % (p, d, q), 'Distribution': MStruct({'Name': 'Gaussian'}), 'Intercept': e['c'] if e else N, 'Beta': _r(np.array([e['b']])) if e and len(e['b']) else _E(), 'P': float(p + d), 'D': float(d), 'Q': float(q), 'AR': cr(e['ph'] if e else [N] * p), 'MA': cr(e['th'] if e else [N] * q), 'Variance': e['s2'] if e else N}, _RA_M, x={'n': (p, d, q), 'e': e, 'ic': ic})
def _ra_estimate(S, y, *a, nargout=1):
    from scipy.optimize import minimize
    p, d, q = S.x['n']; o = _o2(a); y = _flat(y).astype(float); X = _mm(o['x'])[-y.size:] if 'x' in o else np.zeros((y.size, 0)); ic = S.x['ic'] and d == 0; D = np.column_stack([np.ones(y.size), X]) if ic else X; k = D.shape[1]; dy, dD = np.diff(y, d), np.diff(D, d, axis=0); n = dy.size
    def spl(t): return t[:k], t[k:k + p], t[k + p:k + p + q]
    def nl(t, s2=None):
        b, ph, th = spl(t); u = dy - dD @ b
        if s2 is None:
            L, e = _arma_loglik(u, 0.0, ph, th, 1.0)
            if e is None: return np.inf
            F2 = -2 * L - n * math.log(2 * math.pi); ld = _arma_ldet(ph, th, n); s2 = max((F2 - ld) / n, 1e-300); return .5 * (n * math.log(2 * math.pi * s2) + ld + n)
        return -_arma_loglik(u, 0.0, ph, th, s2)[0]
    b0 = np.linalg.lstsq(dD, dy, rcond=None)[0] if k else np.zeros(0); t, v = _fminr(nl, np.r_[b0, np.full(p, .1), np.full(q, .05)] if p + q else b0) if k + p + q else (np.zeros(0), nl(np.zeros(0))); b, ph, th = spl(t); u = dy - dD @ b; L1 = _arma_loglik(u, 0.0, ph, th, 1.0)[0]; ld = _arma_ldet(ph, th, n); s2 = (-2 * L1 - n * math.log(2 * math.pi) - ld) / n
    full = np.r_[t, s2]; V = _pinvh(_nhess(lambda z: nl(z[:-1], z[-1]) if z[-1] > 0 else 1e10, full)); se = np.sqrt(np.maximum(np.diag(V), 0)); nm = (['Intercept'] if ic else []) + ['AR{%d}' % (i + 1) for i in range(p)] + ['MA{%d}' % (i + 1) for i in range(q)] + ['Beta(%d)' % (i + 1) for i in range(X.shape[1])] + ['Variance']; j = int(ic); ix = list(range(j)) + list(range(k, k + p + q)) + list(range(j, k)) + [len(full) - 1]
    e = {'c': float(b[0]) if ic else 0.0, 'b': b[j:], 'ph': ph, 'th': th, 's2': float(s2), 'y': y, 'X': X, 'D': D, 'bb': b, 'L': -v, 'tab': _coltab(nm, full[ix], se[ix])}; M = _ra_obj(p, d, q, e, ic)
    if _s(o.get('display', 'params')).lower() != 'off': _ra_summ(M)
    return _ret((M, _r(V[np.ix_(ix, ix)]), float(-v), MStruct({'X': _colv(full[ix])})), nargout)
def _arma_ldet(ph, th, n):
    T, R = _arma_ss(ph, th); Q = R @ R.T
    from scipy.linalg import solve_discrete_lyapunov
    P = solve_discrete_lyapunov(T, Q); s = 0.0
    for t in range(n):
        F = P[0, 0]; s += math.log(F); K = P[:, 0] / F; N = T @ (P - np.outer(K, P[0])) @ T.T + Q
        if np.abs(N - P).max() < 1e-15: s += (n - t - 1) * math.log(N[0, 0]); break
        P = N
    return s
def _ra_summ(M, nargout=0): _ptab(M.x['e']['tab'], '    Regression with ARMA(%d,%d) Error Model (Gaussian Distribution):' % (M.x['n'][0], M.x['n'][2]))
def _ra_infer(M, y=None, *a, nargout=1): e = M.x['e']; p, d, q = M.x['n']; u = e['y'] - e['D'] @ e['bb']; L, r = _arma_loglik(np.diff(u, d), 0.0, e['ph'], e['th'], e['s2']); return _ret((_colv(np.r_[np.zeros(d), r]), _colv(u), _r(np.full((u.size, 1), e['s2'])), float(L)), nargout)
def _ra_forecast(M, h, *a, nargout=1):
    a = list(a)
    if a and type(a[0]) not in (str, MStr): a.pop(0)
    o = _o2(a); e = M.x['e']; p, d, q = M.x['n']; h = int(_f(h)); u = e['y'] - e['D'] @ e['bb']; w = np.diff(u, d); r = _arma_loglik(w, 0.0, e['ph'], e['th'], e['s2'])[1]; w, r = list(w), list(r)
    for _ in range(h): w.append(sum(c * w[-i - 1] for i, c in enumerate(e['ph'])) + sum(c * r[-i - 1] for i, c in enumerate(e['th']))); r.append(0.0)
    f = np.array(w[-h:]); lv = [np.diff(u, i)[-1] for i in range(d)]
    for i in range(d - 1, -1, -1): f = lv[i] + np.cumsum(f)
    ar = np.r_[1, -np.asarray(e['ph'])]
    for _ in range(d): ar = np.convolve(ar, [1, -1])
    ps = np.r_[1.0, np.zeros(h - 1)]; th = np.r_[1, e['th']]
    for j in range(1, h): ps[j] = (th[j] if j < th.size else 0) - sum(ar[i] * ps[j - i] for i in range(1, min(j, ar.size - 1) + 1))
    y = f + e['c'] + (_mm(o['xf'])[:h] @ e['b'] if 'xf' in o else 0); return _ret((_colv(y), _colv(e['s2'] * np.cumsum(ps ** 2)), _colv(f)), nargout)
_RA_M = {'estimate': _ra_estimate, 'summarize': _ra_summ, 'infer': _ra_infer, 'forecast': _ra_forecast}

# ---------------------------------------------------------------- Markov-switching autoregressions
def _ms_sub(M):
    """(k, p, c, [A1..Ap], S) of a submodel; None when parameters are unknown"""
    h = M.h
    if h['model'] == 'arima':
        p = h['p']
        if h.get('est'): return 1, p, np.array([float(h['c'])]), [np.array([[float(v)]]) for v in h['phi']], np.array([[float(h['s2'])]])
        return 1, p, None, None, None
    k, p, C = h['k'], h['p'], _mm(M.f['Constant']).ravel(); S = _mm(M.f['Covariance']); Ar = [_mm(q) for q in M.f['AR'].a.ravel()] if p else []
    return k, p, (None if np.isnan(C).any() else C), Ar, (None if np.isnan(S).any() else S)
@bi('msVAR')
def _b_msvar(mc, subs, *a, nargout=1):
    L = [subs] if type(subs) is MStruct else list(subs.a.ravel(order='F')); s = [_ms_sub(m) for m in L]; P = _mm(mc.f['P'])
    if len(P) != len(s): raise MError('The number of submodels must equal the number of states of the switching mechanism.')
    return _ms_obj(P, s[0][0], max(q[1] for q in s), [None if q[2] is None or q[4] is None else q[2:] for q in s], [q[1] for q in s])
def _ms_obj(P, k, p, th, ps, L=None):
    return MNew('msVAR', {'NumStates': float(len(P)), 'NumSeries': float(k), 'StateNames': MStr(np.array([[str(i + 1) for i in range(len(P))]], dtype=object)), 'Switch': _b_dtmc_q(P), 'Submodels': MCell(np.array([MNew('varm', {'Constant': _colv(t[0]), 'AR': MCell(np.array([[_r(q) for q in t[1]]] if t[1] else [], dtype=object).reshape(1, -1)), 'Covariance': _r(t[2])}) if t else _E() for t in th] + [None], dtype=object)[:-1].reshape(-1, 1))}, _MS_M, x={'P': P, 'k': k, 'p': p, 'th': th, 'ps': ps, 'L': L})
def _b_dtmc_q(P): return MStruct({'P': _r(P), 'StateNames': _ccol([str(i + 1) for i in range(len(P))], True), 'NumStates': float(len(P))}, {'model': 'dtmc'})
_dtmc_st0 = _BI['dtmc']
@bi('dtmc')
def _b_dtmc_nan(P, *a, nargout=1): return _b_dtmc_q(_mm(P)) if np.isnan(_mm(P)).any() else _dtmc_st0(P, *a, nargout=nargout)
for _j in ('_vcat', '_hcat'):
    def _mk_tsm(f0):
        def f(items):
            items = list(items); return _ccol(items) if len(items) > 1 and all(_is_tsm(q) for q in items) else f0(items)
        return f
    globals()[_j] = _mk_tsm(globals()[_j])
def _ms_dens(S, Y):
    p = S['p']; T = len(Y) - p; Z = [np.column_stack([np.ones(T)] + [Y[p - i - 1:len(Y) - i - 1] for i in range(q)]) for q in S['ps']]; y = Y[p:]; O = np.empty((T, len(S['P'])))
    for j, (c, A, V) in enumerate(S['th']):
        E = y - Z[j] @ np.vstack([c.reshape(1, -1)] + [q.T for q in A[:S['ps'][j]]]); C = np.linalg.cholesky(V); z = np.linalg.solve(C, E.T); O[:, j] = -.5 * (Y.shape[1] * math.log(2 * math.pi) + (z ** 2).sum(0)) - np.log(np.diag(C)).sum()
    return O, Z, y
def _ergodic(P): n = len(P); return np.linalg.lstsq(np.vstack([P.T - np.eye(n), np.ones(n)]), np.r_[np.zeros(n), 1], rcond=None)[0]
def _ms_filter(S, Y, s0=None):
    O, Z, y = _ms_dens(S, Y); T, n = O.shape; P = S['P']; F, Q = np.empty((T, n)), np.empty((T, n)); xi = s0 if s0 is not None else _ergodic(P); L = 0.0
    for t in range(T): Q[t] = xi @ P if t else xi; m = O[t].max(); w = Q[t] * np.exp(O[t] - m); s = w.sum(); L += m + math.log(s); F[t] = xi = w / s
    G = F.copy(); J = np.zeros((n, n))
    for t in range(T - 2, -1, -1): R = np.where(Q[t + 1] > 0, G[t + 1] / np.where(Q[t + 1] > 0, Q[t + 1], 1), 0); K = F[t][:, None] * P * R; J += K; G[t] = K.sum(1)
    return L, F, G, J, Z, y
def _ms_estimate(S, M0, Y, *a, nargout=1):
    Y = _mm(Y); Y = Y.T if len(Y) == 1 else Y; o = _o2(a); X = dict(M0.x); ps = S.x['ps']; X['ps'] = ps; X['p'] = max(ps); L0 = -np.inf; it = int(_f(o.get('maxiterations', 1000.0))); tol = _f(o.get('tolerance', 1e-6)); LL = []; k = Y.shape[1]
    if any(t is None for t in X['th']) or np.isnan(X['P']).any(): raise MError('The initial model Mdl0 must be fully specified: a transition matrix and submodels with all parameter values.')
    s0 = None
    for _ in range(it):
        L, F, G, J, Z, y = _ms_filter(X, Y, s0); LL.append(L)
        if L - L0 < tol * 1e-2 and L0 > -np.inf: break
        L0 = L; th = []
        for j in range(len(X['P'])):
            w = G[:, j]; Zw = Z[j] * w[:, None]; B = np.linalg.lstsq(Zw.T @ Z[j], Zw.T @ y, rcond=None)[0]; E = y - Z[j] @ B; V = (E.T * w) @ E / w.sum(); th.append((B[0], [B[1 + i * k:1 + (i + 1) * k].T for i in range(ps[j])], V + 1e-10 * np.eye(k) * np.trace(V)))
        X = dict(X, P=J / J.sum(1, keepdims=True), th=th); s0 = G[0]
    M = _ms_obj(X['P'], k, X['p'], X['th'], ps, L); return _ret((M, _r(G), float(L), None), nargout)
def _ms_y(Y): Y = _mm(Y); return Y.T if len(Y) == 1 else Y
def _ms_sim(S, T, *a, nargout=1):
    X = S.x; T, n, p, k = int(_f(T)), len(X['P']), X['p'], X['k']; U = _R.rs.random_sample(T + 100); E = _R.nrm((T + 100, k)); s = int(np.searchsorted(np.cumsum(_ergodic(X['P'])), U[0]).clip(0, n - 1)); Y = np.zeros((T + 100 + p, k)); q = []
    for t in range(T + 100):
        if t: s = int(np.searchsorted(np.cumsum(X['P'][s]), U[t]).clip(0, n - 1))
        c, A, V = X['th'][s]; Y[t + p] = c + sum((A[i] @ Y[t + p - i - 1] for i in range(len(A))), np.zeros(k)) + np.linalg.cholesky(V) @ E[t]; q.append(s + 1.0)
    return _ret((_r(Y[-T:]), _E(), _colv(q[-T:])), nargout)
def _ms_summ(S, nargout=0):
    X = S.x; n = len(X['P']); _EMIT[0]('out', '\nDescription\n%d-Dimensional msVAR Model with %d Submodels\n\nSwitch\nEstimated Transition Matrix:\n%s\n%s\nSubmodels\n' % (X['k'], n, _body(_r(X['P'])), 'LogLikelihood  %.4f\n' % X['L'] if X['L'] is not None else ''))
    r, v = [], []
    for j, (c, A, V) in enumerate(X['th']):
        for i, q in enumerate(c): r.append('State %d Constant(%d)' % (j + 1, i + 1)); v.append(q)
        for l, M in enumerate(A):
            for i in np.ndindex(*M.shape): r.append('State %d AR{%d}(%d,%d)' % (j + 1, l + 1, i[0] + 1, i[1] + 1)); v.append(M[i])
        r.append('State %d Variance' % (j + 1) if X['k'] == 1 else 'State %d det(Cov)' % (j + 1)); v.append(np.linalg.det(V))
    _EMIT[0]('out', _tb_disp_body(MTable([_colv(v)], ['Estimate'], r)) + '\n')
def _ms_forecast(S, Y, h, *a, nargout=1):
    X = S.x; Y = _ms_y(Y); h = int(_f(h)); _, F, *_r0 = _ms_filter(X, Y); xi = F[-1]; H = [Y[-i - 1] for i in range(max(X['p'], 1))]; O = []
    for _ in range(h): xi = xi @ X['P']; f = sum(w * (c + sum((A[i] @ H[i] for i in range(len(A))), np.zeros(X['k']))) for w, (c, A, V) in zip(xi, X['th'])); O.append(f); H = [f] + H[:-1]
    return _r(np.array(O))
_MS_M = {'estimate': _ms_estimate, 'smooth': lambda S, Y, *a, nargout=1: (lambda r: _ret((_r(r[2]), float(r[0])), nargout))(_ms_filter(S.x, _ms_y(Y))), 'filter': lambda S, Y, *a, nargout=1: (lambda r: _ret((_r(r[1]), float(r[0])), nargout))(_ms_filter(S.x, _ms_y(Y))), 'simulate': _ms_sim, 'summarize': _ms_summ, 'forecast': _ms_forecast}

# ---------------------------------------------------------------- Bayesian linear regression
@bi('bayeslm')
def _b_bayeslm(p, *a, nargout=1):
    o = _o2(a); p = int(_f(p)); mt = _s(o.get('modeltype', 'diffuse')).lower(); ic = _yes(o, 'intercept'); k = p + ic; nm = (['Intercept'] if ic else []) + (_cellstrs_any(o['varnames'])[:p] if 'varnames' in o else ['Beta(%d)' % (i + 1) for i in range(p)])
    if mt not in ('diffuse', 'conjugate', 'semiconjugate'): raise MError("bayeslm: model type '%s' is not supported in this simulator (use diffuse, conjugate or semiconjugate)." % mt)
    f = {'NumPredictors': float(p), 'Intercept': ic, 'VarNames': _ccol(nm)}
    if mt != 'diffuse': V = _mm(o['v']) if 'v' in o else 1e5 * np.eye(k) if mt == 'conjugate' else 1e4 * np.eye(k); f.update(Mu=_colv(_flat(o['mu'])) if 'mu' in o else np.zeros((k, 1)), V=_r(V), A=_f(o.get('a', 3.0)), B=_f(o.get('b', 1.0)))
    return MNew(mt + 'blm', f, _BL_M, x={'mt': mt, 'nm': nm})
def _bl_estimate(S, X, y, *a, nargout=1):
    o = _o2(a); D = _mm(X); D = D.T if len(D) == 1 and _numel(y) > 1 else D; D = np.column_stack([np.ones(len(D)), D]) if S.f['Intercept'] else D; y = _flat(y).astype(float); ok = ~(np.isnan(y) | np.isnan(D).any(1)); D, y = D[ok], y[ok]; n, k = D.shape; XX = D.T @ D; mt = S.x['mt']; b, e, _ = _ols(D, y); sse = e @ e; dr = None; ml = None
    from scipy.special import gammaln
    if mt == 'diffuse': m, V, A, B = b, np.linalg.inv(XX), (n - k) / 2, 2 / sse
    elif mt == 'conjugate':
        m0 = _flat(S.f['Mu']).astype(float); V0 = np.linalg.inv(_mm(S.f['V'])); a0, b0 = _f(S.f['A']), _f(S.f['B']); V = np.linalg.inv(V0 + XX); m = V @ (V0 @ m0 + XX @ b); A = a0 + n / 2; B = 1 / (1 / b0 + .5 * (y @ y + m0 @ V0 @ m0 - m @ np.linalg.solve(V, m)))
        ml = -.5 * n * math.log(2 * math.pi) + .5 * (np.linalg.slogdet(V)[1] + np.linalg.slogdet(V0)[1]) + gammaln(A) - gammaln(a0) - a0 * math.log(b0) + A * math.log(B)
    else:
        m0 = _flat(S.f['Mu']).astype(float); V0 = np.linalg.inv(_mm(S.f['V'])); a0, b0 = _f(S.f['A']), _f(S.f['B']); N, bi_ = int(_f(o.get('numdraws', 10000.0))), int(_f(o.get('burnin', 1000.0))); s2 = sse / (n - k); dr = np.empty((N, k + 1)); Xy = D.T @ y; yy = y @ y; g = _R.rs.standard_gamma(a0 + n / 2, N + bi_); z = _R.nrm((N + bi_, k))
        for t in range(N + bi_):
            H = V0 + XX / s2; L = np.linalg.cholesky(H); mu = np.linalg.solve(H, V0 @ m0 + Xy / s2); be = mu + np.linalg.solve(L.T, z[t]); s2 = (1 / b0 + .5 * (yy - 2 * be @ Xy + be @ XX @ be)) / g[t]
            if t >= bi_: dr[t - bi_, :k] = be; dr[t - bi_, k] = s2
    if dr is None:
        nu = 2 * A; sc = np.sqrt(np.diag(V) / (A * B)); t = _st().t; mean = np.r_[m, 1 / (B * (A - 1)) if A > 1 else np.nan]; sd = np.r_[sc * math.sqrt(nu / (nu - 2)), 1 / (B * (A - 1) * math.sqrt(A - 2)) if A > 2 else np.nan]; q = t.ppf(.975, nu); ig = _st().invgamma(A, scale=1 / B); ci = np.column_stack([np.r_[m - q * sc, ig.ppf(.025)], np.r_[m + q * sc, ig.ppf(.975)]]); pos = np.r_[t.cdf(m / sc, nu), 1.0]; dist = ['t (%.2f, %.2f^2, %6.4g)' % (u, v, nu) for u, v in zip(m, sc)] + ['IG(%.2f, %8.2g)' % (A, B)]; Cv = V / (B * (A - 1))
        P = MNew('conjugateblm', {'NumPredictors': S.f['NumPredictors'], 'Intercept': S.f['Intercept'], 'VarNames': S.f['VarNames'], 'Mu': _colv(m), 'V': _r(V), 'A': float(A), 'B': float(B)}, _BL_M, x={'mt': 'conjugate', 'nm': S.x['nm']})
    else:
        mean, sd = dr.mean(0), dr.std(0, ddof=1); ci = np.quantile(dr, [.025, .975], axis=0).T; pos = (dr > 0).mean(0); dist = ['Empirical'] * (k + 1); Cv = np.cov(dr[:, :k].T).reshape(k, k); P = MNew('empiricalblm', {'NumPredictors': S.f['NumPredictors'], 'Intercept': S.f['Intercept'], 'VarNames': S.f['VarNames'], 'NumDraws': float(len(dr)), 'BetaDraws': _r(dr[:, :k].T), 'Sigma2Draws': _r(dr[:, k:].T)}, _BL_M, x={'mt': 'emp', 'nm': S.x['nm'], 'dr': dr})
    C = np.zeros((k + 1, k + 1)); C[:k, :k] = Cv; C[k, k] = sd[-1] ** 2; T = MTable([_colv(mean), _colv(sd), ci, _colv(pos), MStr(np.array(dist, dtype=object).reshape(-1, 1)), C], ['Mean', 'Std', 'CI95', 'Positive', 'Distribution', 'Covariances'], S.x['nm'] + ['Sigma2'])
    if _yes(o, 'display'): _EMIT[0]('out', 'Method: %s\nNumber of observations: %d\nNumber of predictors:   %d\n%s \n' % ('Analytic posterior distributions' if dr is None else 'Gibbs sampling with %d draws' % len(dr), n, k, 'Log marginal likelihood: %.6g\n' % ml if ml is not None else '')); _ptab(MTable(T.cols[:4] + [MCell(np.array(dist, dtype=object).reshape(-1, 1))], T.names[:5], T.rownames))
    return _ret((P, T, None if ml is None else float(ml)), nargout)
def _bl_draw(S, N):
    if S.x['mt'] == 'emp': d = S.x['dr'][_R.rs.randint(0, len(S.x['dr']), N)]; return d[:, :-1], d[:, -1]
    if S.x['mt'] == 'diffuse': raise MError('simulate: the diffuse prior is improper.')
    A, B, m, V = _f(S.f['A']), _f(S.f['B']), _flat(S.f['Mu']), _mm(S.f['V']); s2 = 1 / (B * _R.rs.standard_gamma(A, N)); L = np.linalg.cholesky(V); z = _R.nrm((N, len(m))) @ L.T; return m + z * (np.sqrt(s2)[:, None] if S.x['mt'] == 'conjugate' else 1), s2
def _bl_sim(S, *a, nargout=1): o = _o2(a); b, s = _bl_draw(S, int(_f(o.get('numdraws', 1.0)))); return _ret((_r(b.T), _r(s.reshape(1, -1))), nargout)
def _bl_fc(S, X, *a, nargout=1):
    D = _mm(X); D = np.column_stack([np.ones(len(D)), D]) if S.f['Intercept'] else D
    if S.x['mt'] == 'emp': b, s = S.x['dr'][:, :-1], S.x['dr'][:, -1]; return _ret((_colv(D @ b.mean(0)), _r(D @ np.cov(b.T).reshape(D.shape[1], -1) @ D.T + s.mean() * np.eye(len(D)))), nargout)
    A, B = _f(S.f['A']), _f(S.f['B']); return _ret((_colv(D @ _flat(S.f['Mu'])), _r((np.eye(len(D)) + D @ _mm(S.f['V']) @ D.T) / (B * (A - 1)))), nargout)
_BL_M = {'estimate': _bl_estimate, 'simulate': _bl_sim, 'forecast': _bl_fc}

# ---------------------------------------------------------------- linear mixed-effects models
@bi('fitlme')
def _b_fitlme(T, formula, *a, nargout=1):
    from scipy.linalg import block_diag
    o = _o2(a); f = _s(formula).replace(' ', ''); re_ = re.findall(r'\(([^()|]+)\|([^()]+)\)', f); fx = re.sub(r'\+?\([^()|]+\|[^()]+\)', '', f); fx = fx + '1' if fx.endswith('~') else fx.replace('~+', '~')
    if not re_: raise MError('The formula must contain at least one random-effects term, such as (1|group).')
    txt = lambda c: [str(v) for v in (_cat_text(c)[:, 0] if type(c) in (MCat, MCell, MStr) else c[:, 0])]; T0 = MTable([_c_cellstr(c) if type(c) is MCat else (MCell(c.a) if type(c) is MStr else c) for c in T.cols], T.names); y, D, names, *_ = _tb_model_from_table(T0, [fx], 'lm'); reml = _s(o.get('fitmethod', 'ML')).upper() == 'REML'; n, p = D.shape; G = []
    for ex, g in re_:
        ps = ex.split('+'); ic = not any(q in ('0', '-1') for q in ps) and '-1' not in ex; vs = [q for q in ps if q not in ('0', '1', '-1')]; Z = np.column_stack(([np.ones(n)] if ic else []) + [T.cols[T.names.index(v)][:, 0] for v in vs]); lab = [':'.join(q) for q in zip(*[txt(T.cols[T.names.index(v)]) for v in g.split(':')])]; lv = sorted(set(lab), key=lambda q: (0, float(q), '') if re.fullmatch(r'-?[\d.]+', q) else (1, 0, q)); pos = {q: i for i, q in enumerate(lv)}; q = Z.shape[1]; W = np.zeros((n, q * len(lv)))
        for i, l in enumerate(lab): W[i, pos[l] * q:(pos[l] + 1) * q] = Z[i]
        G.append({'Z': W, 'q': q, 'm': len(lv), 'lv': lv, 'g': g, 'nm': (['(Intercept)'] if ic else []) + vs})
    ZZ = np.column_stack([g['Z'] for g in G]); ZtZ, ZtX, Zty = ZZ.T @ ZZ, ZZ.T @ D, ZZ.T @ y; XtX, Xty, yy = D.T @ D, D.T @ y, y @ y; diag = _s(o.get('covariancepattern', 'FullCholesky')).lower() == 'diagonal'
    def lam(t):
        k, B = 0, []
        for g in G:
            q = g['q']; L = np.zeros((q, q)); ix = np.diag_indices(q) if diag else np.tril_indices(q); r = len(ix[0]); L[ix] = t[k:k + r]; k += r; B.append(np.kron(np.eye(g['m']), L))
        return block_diag(*B)
    def solve(t):
        L = lam(t); C = np.linalg.cholesky(L.T @ ZtZ @ L + np.eye(len(L))); cu = np.linalg.solve(C, L.T @ Zty); RX = np.linalg.solve(C, L.T @ ZtX); M = XtX - RX.T @ RX; b = np.linalg.solve(M, Xty - RX.T @ cu); r2 = yy - cu @ cu - b @ (Xty - RX.T @ cu); u = np.linalg.solve(C.T, cu - RX @ b); return L, C, M, b, u, r2
    def dev(t):
        try: L, C, M, b, u, r2 = solve(t)
        except np.linalg.LinAlgError: return 1e12
        ld = 2 * np.log(np.diag(C)).sum(); d = n - p if reml else n; return ld + (np.linalg.slogdet(M)[1] if reml else 0) + d * (1 + math.log(2 * math.pi * r2 / d))
    t0 = np.concatenate([np.ones(g['q']) if diag else np.eye(g['q'])[np.tril_indices(g['q'])] for g in G]); t, v = _fminr(dev, t0); L, C, M, b, u, r2 = solve(t); s2 = r2 / (n - p if reml else n); V = s2 * np.linalg.inv(M); se = np.sqrt(np.diag(V)); df = n - p; ts = b / se; pv = 2 * _st().t.sf(np.abs(ts), df); q = _st().t.ppf(.975, df); R = L @ u; k = 0; psi = []
    for g in G: m = g['q']; Lg = L[k:k + m, k:k + m]; psi.append(s2 * Lg @ Lg.T); g['u'] = R[k:k + m * g['m']].reshape(-1, m); k += m * g['m']
    nt = p + t.size + 1; ll = -v / 2; neff = n - p if reml else n; co = MTable([_ccol(names)] + [_colv(z) for z in (b, se, ts, np.full(p, float(df)), pv, b - q * se, b + q * se)], ['Name', 'Estimate', 'SE', 'tStat', 'DF', 'pValue', 'Lower', 'Upper']); crit = MTable([np.array([[z]]) for z in (-2 * ll + 2 * nt, -2 * ll + nt * math.log(neff), ll, -2 * ll)], ['AIC', 'BIC', 'LogLikelihood', 'Deviance'])
    x = dict(b=b, V=V, G=G, psi=psi, s2=s2, D=D, ZZ=ZZ, R=R, y=y, names=names, fx=fx, T=T0, nt=nt, ll=ll, re=re_); return MNew('LinearMixedModel', {'Coefficients': co, 'NumObservations': float(n), 'NumCoefficients': float(p), 'DFE': float(df), 'MSE': float(s2), 'LogLikelihood': ll, 'ModelCriterion': crit, 'FitMethod': 'REML' if reml else 'ML', 'Formula': f, 'CoefficientCovariance': _r(V), 'CoefficientNames': _ccol(names, True)}, _LME_M, _lme_show, x=x)
def _lme_cov(S):
    r = []
    for g, P in zip(S.x['G'], S.x['psi']):
        for i in range(g['q']):
            for j in range(i + 1): sd = np.sqrt(np.diag(P)); r.append((g['g'], g['nm'][i], g['nm'][j], 'std' if i == j else 'corr', sd[i] if i == j else P[i, j] / (sd[i] * sd[j]) if sd[i] * sd[j] else np.nan))
    return r
def _lme_show(S):
    f = S.f; s = '\nLinear mixed-effects model fit by %s\n\nModel information:\n    Number of observations            %4d\n    Fixed effects coefficients        %4d\n    Random effects coefficients       %4d\n    Covariance parameters             %4d\n\nFormula:\n    %s\n\nModel fit statistics:\n%s\nFixed effects coefficients (95%% CIs):\n%s\nRandom effects covariance parameters:\n' % (f['FitMethod'], f['NumObservations'], f['NumCoefficients'], S.x['ZZ'].shape[1], S.x['nt'] - len(S.x['b']), f['Formula'], _tb_disp_body(f['ModelCriterion']), _tb_disp_body(f['Coefficients']))
    r = _lme_cov(S); return s + _tb_disp_body(MTable([_ccol([q[i] for q in r]) for i in range(4)] + [_colv([q[4] for q in r])], ['Group', 'Name1', 'Name2', 'Type', 'Estimate'])) + '\nGroup: Error\n    Res Std    %s\n\n' % _g(math.sqrt(S.x['s2']), 5)
def _lme_re(S, *a, nargout=1):
    r = []; [r.append((g['g'], l, nm, g['u'][i, j])) for g in S.x['G'] for i, l in enumerate(g['lv']) for j, nm in enumerate(g['nm'])]; return _ret((_colv([q[3] for q in r]), MTable([_ccol([q[i] for q in r]) for i in range(3)], ['Group', 'Level', 'Name'])), nargout)
def _lme_cp(S, nargout=1): return _ret((_ccol([_r(P) for P in S.x['psi']]), float(S.x['s2'])), nargout)
def _lme_compare(S, B, nargout=1):
    st = 2 * (B.x['ll'] - S.x['ll']); d = B.x['nt'] - S.x['nt']; g = lambda q: [float(q.x['nt']), q.f['ModelCriterion'].cols[0][0, 0], q.f['ModelCriterion'].cols[1][0, 0], q.x['ll']]; M = np.array([g(S) + [np.nan] * 3, g(B) + [st, float(d), _st().chi2.sf(st, d)]]); return MTable([_ccol(['Model1', 'Model2'])] + [M[:, [j]] for j in range(7)], ['Model', 'DF', 'AIC', 'BIC', 'LogLik', 'LRStat', 'deltaDF', 'pValue'])
_LME_M = {'fixedEffects': lambda S, nargout=1: _ret((_colv(S.x['b']), MTable([_ccol(S.x['names'])], ['Name']), S.f['Coefficients']), nargout), 'randomEffects': _lme_re, 'covarianceParameters': _lme_cp, 'compare': _lme_compare,
          'fitted': lambda S, *a, nargout=1: _colv(S.x['D'] @ S.x['b'] + (S.x['ZZ'] @ S.x['R'] if _yes(_o2(a), 'conditional') else 0)), 'residuals': lambda S, *a, nargout=1: _colv(S.x['y'] - S.x['D'] @ S.x['b'] - (S.x['ZZ'] @ S.x['R'] if _yes(_o2(a), 'conditional') else 0)),
          'predict': lambda S, *a, nargout=1: _colv(S.x['D'] @ S.x['b'] + S.x['ZZ'] @ S.x['R']) if not a or type(a[0]) is str else _bad('predict: new data are not supported for mixed models in this simulator.')}
def _bad(m): raise MError(m)

# ---------------------------------------------------------------- maximum likelihood, robust regression, legacy fits
@bi('mle')
def _b_mle(d, *a, nargout=1):
    o = _o2(a); x = _flat(d).astype(float); x = x[~np.isnan(x)]; al = _f(o.get('alpha', .05)); fn = None
    for k, g in (('pdf', lambda f: lambda t: -np.log(np.maximum(_flat(_callf(f, _colv(x), *[float(v) for v in t])), 1e-300)).sum()), ('logpdf', lambda f: lambda t: -_flat(_callf(f, _colv(x), *[float(v) for v in t])).sum()), ('nloglf', lambda f: lambda t: _f(_callf(f, _r(t.reshape(1, -1)), _colv(x), _r(np.zeros((x.size, 1), bool)), _colv(np.ones(x.size)))))):
        if k in o and type(o[k]) is MFunc: fn = g(o[k])
    if fn is None:
        nm = _s(o.get('distribution', 'normal')); S = _b_fitdist(_colv(x), nm); th = np.array([_f(v) for k, v in S.f.items() if k != 'DistributionName'], float)
        if nm.lower().startswith('norm'): th[1] *= math.sqrt((x.size - 1) / x.size)
        fn = lambda t: -np.log(np.maximum(_flat(_BI['pdf'](nm, _colv(x), *[float(v) for v in t])), 1e-300)).sum()
    else:
        L, U = [(_vecx(o[k]) if k in o else None) for k in ('lowerbound', 'upperbound')]; f0 = fn; fn = lambda t: np.inf if (L is not None and (t < L).any()) or (U is not None and (t > U).any()) else f0(t); th, _ = _fminr(fn, _flat(o['start']).astype(float))
    if nargout < 2: return _r(th.reshape(1, -1))
    se = np.sqrt(np.maximum(np.diag(_pinvh(_nhess(fn, th))), 0)); z = _st().norm.ppf(1 - al / 2); return _r(th.reshape(1, -1)), _r(np.vstack([th - z * se, th + z * se]))
@bi('normfit')
def _b_normfit(x, alpha=.05, nargout=1):
    x = _flat(x).astype(float); n = x.size; m, s = x.mean(), x.std(ddof=1); al = _f(alpha); q = _st().t.ppf(1 - al / 2, n - 1) * s / math.sqrt(n); c = _st().chi2.ppf([1 - al / 2, al / 2], n - 1); return _ret((float(m), float(s), _colv([m - q, m + q]), _colv(s * np.sqrt((n - 1) / c))), nargout)
@bi('robustfit')
def _b_robustfit(X, y, wfun='bisquare', tune=None, const='on', nargout=1):
    D, y = _mm(X), _flat(y).astype(float); D = D.T if len(D) == 1 else D; D = np.column_stack([np.ones(len(D)), D]) if _s(const) == 'on' else D; w0 = _s(wfun) if _numel(wfun) else 'bisquare'
    W = {'bisquare': (4.685, lambda r: (np.abs(r) < 1) * (1 - r ** 2) ** 2), 'huber': (1.345, lambda r: 1 / np.maximum(1, np.abs(r))), 'cauchy': (2.385, lambda r: 1 / (1 + r ** 2)), 'andrews': (1.339, lambda r: (np.abs(r) < np.pi) * np.sinc(r / np.pi)), 'fair': (1.4, lambda r: 1 / (1 + np.abs(r))), 'logistic': (1.205, lambda r: np.where(r == 0, 1, np.tanh(r) / np.where(r == 0, 1, r))), 'welsch': (2.985, lambda r: np.exp(-r ** 2)), 'talwar': (2.795, lambda r: (np.abs(r) < 1) * 1.0), 'ols': (1.0, lambda r: np.ones_like(r))}
    c, wf = W[w0]; c = _f(tune) if tune is not None and _numel(tune) else c; n, k = D.shape; Q, R = np.linalg.qr(D); h = np.minimum(.9999, (Q ** 2).sum(1)); af = 1 / np.sqrt(1 - h); b = np.linalg.solve(R, Q.T @ y); tiny = 1e-6 * (y.std(ddof=1) or 1); mad = lambda r: np.median(np.sort(np.abs(r))[max(k, 1) - 1:]) / .6745
    for _ in range(100): r = (y - D @ b) * af; s = mad(r); w = wf(r / (max(s, tiny) * c)); sw = np.sqrt(w); b0, b = b, np.linalg.lstsq(D * sw[:, None], y * sw, rcond=None)[0]; 
    r = (y - D @ b); ra = r * af; s = mad(ra); u = ra / (max(s, tiny) * c); e = 1e-4; ols = math.sqrt(((y - D @ np.linalg.lstsq(D, y, rcond=None)[0]) ** 2).sum() / (n - k)); ps = lambda q: q * wf(q); d = (ps(u + e) - ps(u - e)) / (2 * e); m1 = d.mean(); m2 = ((1 - h) * ps(u) ** 2).sum() / (n - k); K = 1 + k / n * (1 - m1) / m1; rs = K * math.sqrt(m2) * s * c / m1; ss = max(rs, math.sqrt((ols ** 2 * k ** 2 + rs ** 2 * n) / (k ** 2 + n))); Ri = np.linalg.inv(R); V = Ri @ Ri.T * ss ** 2; se = np.sqrt(np.diag(V)); t = b / se
    return _ret((_colv(b), MStruct({'ols_s': ols, 'robust_s': float(rs), 'mad_s': float(s), 's': float(ss), 'resid': _colv(r), 'rstud': _colv(ra / ss), 'se': _colv(se), 'covb': _r(V), 't': _colv(t), 'p': _colv(2 * _st().t.sf(np.abs(t), n - k)), 'w': _colv(w), 'dfe': float(n - k), 'h': _colv(h)})), nargout)
for _n0, _f1 in (('nanmean', np.nanmean), ('nanmedian', np.nanmedian), ('nansum', np.nansum), ('nanmax', np.nanmax), ('nanmin', np.nanmin), ('nanstd', lambda x, axis: np.nanstd(x, axis=axis, ddof=1)), ('nanvar', lambda x, axis: np.nanvar(x, axis=axis, ddof=1))):
    if _n0 not in _BI: _BI[_n0] = (lambda g, nm: lambda x, *a, nargout=1: (lambda A: _r(np.atleast_1d(g(A, axis=(int(_f(a[-1])) - 1 if a and nm not in ('nanmax', 'nanmin', 'nanstd', 'nanvar') else 0 if len(A) > 1 else 1))).reshape((1, -1) if not (a and nm not in ('nanmax', 'nanmin', 'nanstd', 'nanvar') and int(_f(a[-1])) == 2) else (-1, 1))))(_mm(x)))(_f1, _n0)
@bi('stepwiselm')
def _b_stepwiselm(X, *a, nargout=1):
    from itertools import combinations
    a = list(a)
    if type(X) is not MTable: y = a.pop(0); D = _mm(X); X = MTable([D[:, [j]] for j in range(D.shape[1])] + [_colv(_flat(y))], ['x%d' % (j + 1) for j in range(D.shape[1])] + ['y'])
    st = _s(a.pop(0)) if len(a) % 2 else 'constant'; o = _o2(a); up = _s(o.get('upper', 'interactions')).lower(); pe, pr = _f(o.get('penter', .05)), _f(o.get('premove', .1)); resp = _s(o['responsevar']) if 'responsevar' in o else X.names[-1]; vs = [n for n in X.names if n != resp]
    if '~' in st: resp, S, _ = _parse_formula(st, X); S = list(S)
    else: S = [] if st == 'constant' else [(v,) for v in vs] + ([tuple(c) for c in combinations(vs, 2)] if st == 'interactions' else [])
    U = [(v,) for v in vs] + ([tuple(c) for c in combinations(vs, 2)] if up in ('interactions', 'quadratic') else []) + ([(v, v) for v in vs] if up in ('quadratic', 'purequadratic') else []) if '~' not in up else list(_parse_formula(_s(o['upper']), X)[1]); y = X.cols[X.names.index(resp)].ravel().astype(float); vb = _f(o.get('verbose', 1.0)); n = y.size; fm = lambda t: '*'.join(t) if len(set(t)) == len(t) else t[0] + '^2'
    def fit(S): D = _tb_design(X, S, True)[0]; e = y - D @ np.linalg.lstsq(D, y, rcond=None)[0]; return e @ e, n - np.linalg.matrix_rank(D)
    def pv(s0, d0, s1, d1): F = ((s0 - s1) / (d0 - d1)) / (s1 / d1) if d0 > d1 else 0; return float(_st().f.sf(F, d0 - d1, d1)) if d0 > d1 else 1.0, F
    sub = lambda a, b: a != b and all(q in b for q in a) and len(a) < len(b)
    for k in range(1, 200):
        s0, d0 = fit(S); C = [t for t in U if t not in S and all((q,) in S for q in t if len(t) > 1)]; B = [(pv(s0, d0, *fit(S + [t])), t) for t in C]; B = min(B, key=lambda q: q[0][0]) if B else None
        if B and B[0][0] < pe: S.append(B[1]); w = 'Adding'
        else:
            R = [(pv(*fit([q for q in S if q != t]), s0, d0), t) for t in S if not any(sub(t, q) for q in S)]; B = max(R, key=lambda q: q[0][0]) if R else None
            if not B or B[0][0] <= pr: break
            S.remove(B[1]); w = 'Removing'
        if vb > 0: _EMIT[0]('out', '%d. %s %s, FStat = %s, pValue = %s\n' % (k, w, fm(B[1]), _g(B[0][1], 5), _g(B[0][0], 6)))
    S = sorted(S, key=lambda t: (len(t), [vs.index(q) for q in t])); return _tb_fitlm(X, '%s ~ 1%s' % (resp, ''.join(' + ' + (':'.join(t) if len(set(t)) == len(t) else t[0] + '^2') for t in S)))

# ---------------------------------------------------------------- finance
def _bs(S, K, r, T, v, q=0.0):
    S, K, r, T, v, q = np.broadcast_arrays(*[_mm(z) for z in (S, K, r, T, v, q)]); s = v * np.sqrt(T); d1 = (np.log(S / K) + (r - q + v ** 2 / 2) * T) / s; return S, K, r, T, v, q, d1, d1 - s
_NC = lambda z: _st().norm.cdf(z); _NDF = lambda z: _st().norm.pdf(z)
@bi('blsprice')
def _b_blsprice(*a, nargout=1): S, K, r, T, v, q, a1, a2 = _bs(*a); A, B = S * np.exp(-q * T), K * np.exp(-r * T); return _ret((_r(A * _NC(a1) - B * _NC(a2)), _r(B * _NC(-a2) - A * _NC(-a1))), nargout)
@bi('blsdelta')
def _b_blsdelta(*a, nargout=1): S, K, r, T, v, q, a1, a2 = _bs(*a); e = np.exp(-q * T); return _ret((_r(e * _NC(a1)), _r(e * (_NC(a1) - 1))), nargout)
@bi('blsgamma')
def _b_blsgamma(*a, nargout=1): S, K, r, T, v, q, a1, a2 = _bs(*a); return _r(np.exp(-q * T) * _NDF(a1) / (S * v * np.sqrt(T)))
@bi('blsvega')
def _b_blsvega(*a, nargout=1): S, K, r, T, v, q, a1, a2 = _bs(*a); return _r(S * np.exp(-q * T) * _NDF(a1) * np.sqrt(T))
@bi('blsrho')
def _b_blsrho(*a, nargout=1): S, K, r, T, v, q, a1, a2 = _bs(*a); e = K * T * np.exp(-r * T); return _ret((_r(e * _NC(a2)), _r(-e * _NC(-a2))), nargout)
@bi('blstheta')
def _b_blstheta(*a, nargout=1): S, K, r, T, v, q, a1, a2 = _bs(*a); e, d = np.exp(-q * T), np.exp(-r * T); z = -S * _NDF(a1) * v * e / (2 * np.sqrt(T)); return _ret((_r(z + q * S * _NC(a1) * e - r * K * d * _NC(a2)), _r(z - q * S * _NC(-a1) * e + r * K * d * _NC(-a2))), nargout)
@bi('blsimpv')
def _b_blsimpv(S, K, r, T, val, *a, nargout=1):
    from scipy.optimize import brentq
    a = list(a); q = 0.0; put = False
    while a:
        z = a.pop(0)
        if type(z) in (str, MStr) and a:
            w = a.pop(0); k = _s(z).lower(); q = w if k == 'yield' else q; put = ('put' in _cellstrs_any(w)[0].lower() if type(w) in (MCell, str, MStr) else not _t(w)) if k == 'class' else put
    P = np.broadcast_arrays(*[_mm(z) for z in (S, K, r, T, val, q)]); R = np.full(P[0].shape, np.nan)
    for i in np.ndindex(*R.shape):
        s, k, rr, t, v, y = [float(z[i]) for z in P]; f = lambda x: _f(_b_blsprice(s, k, rr, t, x, y, nargout=2)[int(put)]) - v
        try: R[i] = brentq(f, 1e-8, 10, xtol=1e-12)
        except ValueError: pass
    return _r(R)
@bi('price2ret')
def _b_price2ret(P, t=None, m='Continuous', *a, nargout=1):
    x = _mm(P); o = _o2(a); m = _s(o.get('method', m)); one = len(x) == 1; x = x.T if one else x; tt = _flat(t).astype(float) if t is not None and type(t) is not str and _numel(t) else np.arange(len(x)); d = np.diff(tt)[:, None]; r = (np.diff(np.log(x), axis=0) if not m.lower().startswith(('p', 's')) else x[1:] / x[:-1] - 1) / d; return _ret((_r(r.T if one else r), _colv(d)), nargout)
@bi('ret2price')
def _b_ret2price(R, S0=1.0, *a, nargout=1):
    r = _mm(R); one = len(r) == 1; r = r.T if one else r; per = any(type(q) is str and q.lower().startswith(('p', 's')) for q in a); c = np.cumprod(1 + r, axis=0) if per else np.exp(np.cumsum(r, axis=0)); p = np.vstack([np.ones((1, r.shape[1])), c]) * _mm(S0 if _numel(S0) else 1.0); return _r(p.T if one else p)
@bi('irr')
def _b_irr(c, nargout=1):
    from scipy.optimize import brentq
    c = _flat(c).astype(float); f = lambda r: (c / (1 + r) ** np.arange(c.size)).sum(); g = np.r_[np.linspace(-.99, 1, 400), np.linspace(1, 100, 400)]; v = [f(x) for x in g]; R = [brentq(f, g[i], g[i + 1]) for i in range(len(g) - 1) if v[i] * v[i + 1] < 0]; return float(min(R, key=abs)) if R else float('nan')
@bi('pvvar')
def _b_pvvar(c, r, *a, nargout=1): c = _flat(c).astype(float); return float((c / (1 + _f(r)) ** np.arange(c.size)).sum())
@bi('pvfix')
def _b_pvfix(r, n, p, fv=0.0, due=0.0, nargout=1): r, n = _f(r), _f(n); return float(_f(p) * (1 + r * _f(due)) * ((1 - (1 + r) ** -n) / r if r else n) + _f(fv) * (1 + r) ** -n)
@bi('fvfix')
def _b_fvfix(r, n, p, pv=0.0, due=0.0, nargout=1): r, n = _f(r), _f(n); return float(_f(p) * (1 + r * _f(due)) * (((1 + r) ** n - 1) / r if r else n) + _f(pv) * (1 + r) ** n)
@bi('payper')
def _b_payper(r, n, pv, fv=0.0, due=0.0, nargout=1): r, n = _f(r), _f(n); return float((_f(pv) - _f(fv) * (1 + r) ** -n) / ((1 + r * _f(due)) * ((1 - (1 + r) ** -n) / r if r else n)))
@bi('sharpe')
def _b_sharpe(R, c=0.0, nargout=1): R = _mm(R); R = R.T if len(R) == 1 else R; return _r(((R - _mm(c)).mean(0) / R.std(0, ddof=1)).reshape(1, -1))
@bi('maxdrawdown')
def _b_maxdd(P, *a, nargout=1):
    P = _mm(P); P = P.T if len(P) == 1 else P; m = np.maximum.accumulate(P, axis=0); d = 1 - P / m; i = d.argmax(0); return _ret((_r(d.max(0).reshape(1, -1)), _r(np.array([[P[:q + 1, j].argmax() + 1.0 for j, q in enumerate(i)], i + 1.0]))), nargout)
def _qp(H, f, Aeq, beq, lb, ub, Ai=None, bi_=None):
    a = [_r(H), _colv(f), _r(Ai) if Ai is not None else _E(), _colv(bi_) if bi_ is not None else _E(), _r(Aeq), _colv(beq), _colv(lb), _colv(ub)]; e = _EMIT[0]; _EMIT[0] = lambda *q: None
    try: return _flat(_BI['quadprog'](*a, nargout=1)).astype(float)
    finally: _EMIT[0] = e
def _pf_frontier(mu, C, N, x):
    from scipy.optimize import linprog
    n = mu.size; Ae, be = np.ones((1, n)), np.array([x['budget']]); lb, ub = x['lb'], x['ub']; Ai, bi_ = x.get('Ai'), x.get('bi'); w0 = _qp(2 * C, np.zeros(n), Ae, be, lb, ub, Ai, bi_); r = linprog(-mu, A_ub=Ai, b_ub=bi_, A_eq=Ae, b_eq=be, bounds=list(zip(lb, [None if np.isinf(v) else v for v in ub])))
    if r.x is None: raise MError('Portfolio: the set of feasible portfolios is empty or unbounded.')
    hi = -r.fun; W = [w0]
    for t in np.linspace(mu @ w0, hi, N)[1:]: W.append(_qp(2 * C, np.zeros(n), np.vstack([Ae, mu]), np.r_[be, t], lb, ub, Ai, bi_) if t < hi - 1e-12 else r.x)
    return np.array(W)
@bi('portopt')
def _b_portopt(mu, C, N=10.0, ret=None, *a, nargout=0):
    mu, C = _flat(mu).astype(float), _mm(C); N = int(_f(N)) if N is not None and _numel(N) else 10; W = _pf_frontier(mu, C, N, {'budget': 1.0, 'lb': np.zeros(mu.size), 'ub': np.ones(mu.size)}); s, m = np.sqrt(np.einsum('ij,jk,ik->i', W, C, W)), W @ mu
    if not nargout: _BI['plot'](_colv(s), _colv(m)); _BI['title']('Mean-Variance-Efficient Frontier'); _BI['xlabel']('Risk (Standard Deviation)'); _BI['ylabel']('Expected Return'); return None
    return _ret((_colv(s), _colv(m), _r(W)), nargout)
@bi('Portfolio')
def _b_portfolio(*a, nargout=1):
    o = _o2(a); f = {'Name': _s(o.get('name', '')), 'AssetMean': _E(), 'AssetCovar': _E(), 'RiskFreeRate': o.get('riskfreerate', 0.0), 'LowerBound': o.get('lowerbound', _E()), 'UpperBound': o.get('upperbound', _E()), 'LowerBudget': o.get('lowerbudget', o.get('budget', _E())), 'UpperBudget': o.get('upperbudget', o.get('budget', _E())), 'AInequality': o.get('ainequality', _E()), 'bInequality': o.get('binequality', _E()), 'AssetList': o.get('assetlist', _E())}
    if 'assetmean' in o: f['AssetMean'] = _colv(_flat(o['assetmean']))
    if 'assetcovar' in o: f['AssetCovar'] = o['assetcovar']
    return MNew('Portfolio', f, _PF_M)
def _pf_x(P):
    mu, C = _flat(P.f['AssetMean']).astype(float), _mm(P.f['AssetCovar']); n = mu.size; g = lambda k, d: np.broadcast_to(_flat(P.f[k]).astype(float), (n,)) if _numel(P.f[k]) else np.full(n, d)
    if _numel(P.f['LowerBudget']) == 0: raise MError('Portfolio: set the constraints first, for example with setDefaultConstraints.')
    x = {'budget': _f(P.f['UpperBudget']), 'lb': g('LowerBound', -np.inf), 'ub': g('UpperBound', np.inf)}
    if _numel(P.f['AInequality']): x.update(Ai=_mm(P.f['AInequality']), bi=_flat(P.f['bInequality']).astype(float))
    x['lb'] = np.where(np.isinf(x['lb']), -1e6, x['lb']); return mu, C, x
def _pf_set(**k):
    def f(P, *a, nargout=1): Q = P.copy(); [Q.f.__setitem__(n, v(*a) if callable(v) else v) for n, v in k.items()]; return Q
    return f
def _pf_moments(P, W, nargout=1): mu, C = _flat(P.f['AssetMean']).astype(float), _mm(P.f['AssetCovar']); W = _mm(W); return _ret((_colv(np.sqrt(np.einsum('ji,jk,ki->i', W, C, W))), _colv(mu @ W)), nargout)
def _pf_front(P, N=10.0, nargout=1): mu, C, x = _pf_x(P); return _r(_pf_frontier(mu, C, int(_f(N)), x).T)
def _pf_sharpe(P, *a, nargout=1):
    from scipy.optimize import minimize_scalar
    mu, C, x = _pf_x(P); rf = _f(P.f['RiskFreeRate']) if _numel(P.f['RiskFreeRate']) else 0.0; W = _pf_frontier(mu, C, 2, x); lo, hi = mu @ W[0], mu @ W[1]; n = mu.size; port = lambda t: _qp(2 * C, np.zeros(n), np.vstack([np.ones(n), mu]), np.array([x['budget'], t]), x['lb'], x['ub'], x.get('Ai'), x.get('bi')); S = lambda w: (mu @ w - rf) / math.sqrt(w @ C @ w); r = minimize_scalar(lambda t: -S(port(t)), bounds=(lo, hi), method='bounded', options={'xatol': 1e-12}); return _colv(max([port(r.x), W[1], W[0]], key=S))
def _pf_byret(P, t, nargout=1): mu, C, x = _pf_x(P); n = mu.size; return _r(np.column_stack([_qp(2 * C, np.zeros(n), np.vstack([np.ones(n), mu]), np.array([x['budget'], v]), x['lb'], x['ub'], x.get('Ai'), x.get('bi')) for v in _flat(t).astype(float)]))
def _pf_plot(P, N=30.0, *a, nargout=0): W = _pf_front(P, N if type(N) is float else 30.0); s, m = _pf_moments(P, W, nargout=2); _BI['plot'](s, m); _BI['title']('Efficient Frontier'); _BI['xlabel']('Standard Deviation of Portfolio Returns'); _BI['ylabel']('Mean of Portfolio Returns')
_PF_M = {'setAssetMoments': _pf_set(AssetMean=lambda m, C: _colv(_flat(m)), AssetCovar=lambda m, C: C), 'estimateAssetMoments': _pf_set(AssetMean=lambda R, *a: _colv(_mm(R).mean(0)), AssetCovar=lambda R, *a: _r(np.cov(_mm(R).T))), 'setDefaultConstraints': _pf_set(LowerBound=0.0, LowerBudget=1.0, UpperBudget=1.0), 'setBounds': _pf_set(LowerBound=lambda l, u=None, *a: l, UpperBound=lambda l, u=None, *a: _E() if u is None else u), 'setBudget': _pf_set(LowerBudget=lambda l, u=None: l, UpperBudget=lambda l, u=None: l if u is None else u), 'setInequality': _pf_set(AInequality=lambda A, b: A, bInequality=lambda A, b: b),
         'estimateFrontier': _pf_front, 'estimatePortMoments': _pf_moments, 'estimatePortRisk': lambda P, W, nargout=1: _pf_moments(P, W, nargout=2)[0], 'estimatePortReturn': lambda P, W, nargout=1: _pf_moments(P, W, nargout=2)[1], 'estimateMaxSharpeRatio': _pf_sharpe, 'estimateFrontierLimits': lambda P, nargout=1: _pf_front(P, 2.0), 'estimateFrontierByReturn': _pf_byret, 'plotFrontier': _pf_plot}
_NBER = '1857-06 1858-12,1860-10 1861-06,1865-04 1867-12,1869-06 1870-12,1873-10 1879-03,1882-03 1885-05,1887-03 1888-04,1890-07 1891-05,1893-01 1894-06,1895-12 1897-06,1899-06 1900-12,1902-09 1904-08,1907-05 1908-06,1910-01 1912-01,1913-01 1914-12,1918-08 1919-03,1920-01 1921-07,1923-05 1924-07,1926-10 1927-11,1929-08 1933-03,1937-05 1938-06,1945-02 1945-10,1948-11 1949-10,1953-07 1954-05,1957-08 1958-04,1960-04 1961-02,1969-12 1970-11,1973-11 1975-03,1980-01 1980-07,1981-07 1982-11,1990-07 1991-03,2001-03 2001-11,2007-12 2009-06,2020-02 2020-04'
@bi('recessionplot')
def _b_recessionplot(*a, nargout=0):
    """shaded NBER recessions (peak and trough months) on the current axes"""
    o = _o2(a); ax = _ax_from(_gobjs(o['axes'])[0]) if 'axes' in o else _gca(); xl = _g_auto(ax, 'xlim'); yl = _g_auto(ax, 'ylim'); u = _date_unit(xl, ax.get('xdate')); f = lambda s: _pydt.datetime(int(s[:4]), int(s[5:7]), 15); R = [[u(f(v)) for v in q.split()] for q in _NBER.split(',')]
    if 'recessions' in o and type(o['recessions']) is np.ndarray: R = _mm(o['recessions']).tolist()
    ax['ylim'] = list(yl); ax['xlim'] = list(xl); H = []
    for p, t in R:
        if t < xl[0] or p > xl[1]: continue
        tr = {'t': 'fill', 'x': [p, t, t, p, p], 'y': [yl[0], yl[0], yl[1], yl[1], yl[0]], 'color': '#7F7F7F', 'alpha': .25, 'edge': 'none', 'name': '', 'legendable': False}; tr['h'] = _newhandle(('tr', tr)); ax['traces'].insert(0, tr); H.append(tr['h'])
    _touch(); return _r(np.array(H).reshape(-1, 1)) if nargout else None
def _ax_from(ob): return _g_ax(ob)
def _date_unit(xl, xdate=False):
    """how dates are measured on this axis: calendar years, days since 1970, or MATLAB datenum"""
    if not xdate and 1700 < xl[0] < 2300 and xl[1] < 2300: return lambda d: d.year + (d.timetuple().tm_yday - 1) / 365.25
    if xl[1] > 5e5: return lambda d: d.toordinal() + 366.0
    return lambda d: (d - _EPOCH).total_seconds() / 86400

# ---------------------------------------------------------------- distances and clustering
_DIST = {'euclidean': 'euclidean', 'squaredeuclidean': 'sqeuclidean', 'cityblock': 'cityblock', 'chebychev': 'chebyshev', 'cosine': 'cosine', 'correlation': 'correlation', 'minkowski': 'minkowski', 'hamming': 'hamming', 'jaccard': 'jaccard', 'mahalanobis': 'mahalanobis', 'seuclidean': 'seuclidean'}
def _pd(X, Y, m, a):
    from scipy.spatial.distance import cdist
    k = {}
    if m == 'minkowski': k['p'] = _f(a[0]) if a else 2.0
    if m == 'mahalanobis': k['VI'] = np.linalg.inv(_mm(a[0]) if a else np.cov(X.T).reshape(X.shape[1], -1))
    if m == 'seuclidean': k['V'] = _flat(a[0]) ** 2 if a else X.var(0, ddof=1)
    if m not in _DIST: raise MError("Unrecognized distance '%s'." % m)
    return cdist(X, Y, _DIST[m], **k)
@bi('pdist')
def _b_pdist(X, m='euclidean', *a, nargout=1): X = _mm(X); return _r(_pd(X, X, _s(m).lower(), a)[np.triu_indices(len(X), 1)].reshape(1, -1))
@bi('pdist2')
def _b_pdist2(X, Y, m='euclidean', *a, nargout=1):
    a = list(a); sm = None
    if len(a) >= 2 and type(a[-2]) is str: sm = a[-2].lower(); k = int(_f(a[-1])); a = a[:-2]
    D = _pd(_mm(X), _mm(Y), _s(m).lower(), a)
    if sm: i = np.argsort(D if sm == 'smallest' else -D, axis=0, kind='stable')[:k]; return _ret((_r(np.take_along_axis(D, i, 0)), _r(i + 1.0)), nargout)
    return _r(D)
@bi('squareform')
def _b_squareform(y, *a, nargout=1):
    from scipy.spatial.distance import squareform
    y = _mm(y); return _r(squareform(y.ravel()) if 1 in y.shape else squareform(y, checks=False).reshape(1, -1))
@bi('linkage')
def _b_linkage(y, method='single', metric='euclidean', *a, nargout=1):
    from scipy.cluster.hierarchy import linkage
    y = _mm(y); d = y.ravel() if len(y) == 1 else _flat(_b_pdist(_r(y), metric)); Z = linkage(d, _s(method).lower()); Z[:, :2] += 1; return _r(Z[:, :3])
def _zpy(Z):
    Z = _mm(Z).copy(); Z[:, :2] -= 1; n = len(Z) + 1; c = np.ones(2 * n - 1)
    for i, (p, q, _) in enumerate(Z): c[n + i] = c[int(p)] + c[int(q)]
    return np.column_stack([Z, c[n:]])
@bi('cluster')
def _b_cluster(Z, *a, nargout=1):
    from scipy.cluster.hierarchy import fcluster
    o = _o2(a); return _colv(fcluster(_zpy(Z), int(_f(o['maxclust'])), 'maxclust') if 'maxclust' in o else fcluster(_zpy(Z), _f(o['cutoff']) * (1 - 1e-12), _s(o.get('criterion', 'inconsistent')))).astype(float)
@bi('cophenet')
def _b_cophenet(Z, Y=None, nargout=1):
    from scipy.cluster.hierarchy import cophenet
    d = cophenet(_zpy(Z)); return _r(d.reshape(1, -1)) if Y is None else _ret((float(np.corrcoef(d, _flat(Y))[0, 1]), _r(d.reshape(1, -1))), nargout)
@bi('dendrogram')
def _b_dendrogram(Z, *a, nargout=0):
    from scipy.cluster.hierarchy import dendrogram
    P = float(_f(a[0])) if a and type(a[0]) is float else 30.0; Q = _zpy(Z); d = dendrogram(Q, no_plot=True, **({'truncate_mode': 'lastp', 'p': int(P)} if 0 < P < len(Q) + 1 else {})); X = np.column_stack([np.array(d['icoord']) / 10 + .5, np.full(len(d['icoord']), np.nan)]).ravel(); Y = np.column_stack([np.array(d['dcoord']), np.full(len(d['dcoord']), np.nan)]).ravel(); ax = _prep_ax(); h = _add_line(ax, X, Y, {'color': _COLORORDER[0]}, {}); n = len(d['ivl']); ax['xticks'] = list(range(1, n + 1)); ax['xticklabels'] = [str(int(v) + 1) if v.isdigit() else v for v in d['ivl']]; ax['xlim'] = [0, n + 1]; _touch(); return h if nargout else None
@bi('silhouette')
def _b_silhouette(X, g, *a, nargout=0):
    X = _mm(X); g = _flat(g) if type(g) is np.ndarray else np.array(_cellstrs_any(g)); D = _pd(X, X, _s(a[0]).lower() if a else 'squaredeuclidean', ()); u = np.unique(g); M = np.column_stack([D[:, g == k].sum(1) for k in u]); n = np.array([(g == k).sum() for k in u]); own = np.searchsorted(u, g); i = np.arange(len(X)); A = M[i, own] / np.maximum(n[own] - 1, 1); B = M / n; B[i, own] = np.inf; b = B.min(1); s = np.where(n[own] > 1, (b - A) / np.maximum(A, b), 1.0)
    if not nargout: _BI['barh'](_r(np.concatenate([np.sort(s[g == k]) for k in u]).reshape(-1, 1))); _BI['xlabel']('Silhouette Value'); return None
    return _colv(s)
@bi('fitgmdist')
def _b_fitgmdist(X, k, *a, nargout=1):
    o = _o2(a); X = _mm(X); X = X.T if len(X) == 1 else X; n, d = X.shape; k = int(_f(k)); dg = _s(o.get('covariancetype', 'full')) == 'diagonal'; sh = _yes(o, 'sharedcovariance', False); rg = _f(o.get('regularizationvalue', 0.0)); best = None; op = o.get('options'); mx = int(_f(_optv(op, 'MaxIter', 1000.0) or 1000.0)) if op is not None else 1000
    def lp(mu, S, w): O = np.empty((n, k)); [O.__setitem__((slice(None), j), (lambda C, z: math.log(w[j]) - .5 * d * math.log(2 * math.pi) - np.log(np.diag(C)).sum() - .5 * (np.linalg.solve(C, z.T) ** 2).sum(0))(np.linalg.cholesky(S[j]), X - mu[j])) for j in range(k)]; return O
    for _ in range(int(_f(o.get('replicates', 1.0)))):
        mu = [X[_R.rs.randint(n)]]
        while len(mu) < k: D = ((X[:, None] - np.array(mu)) ** 2 / X.var(0)).sum(2).min(1); mu.append(X[_R.rs.choice(n, p=D / D.sum())])
        mu, S, w = np.array(mu), np.array([np.diag(X.var(0, ddof=1))] * k), np.full(k, 1 / k); L0 = -np.inf
        for it in range(mx):
            try: O = lp(mu, S, w)
            except np.linalg.LinAlgError: raise MError('Ill-conditioned covariance created at iteration %d.' % (it + 1))
            m = O.max(1, keepdims=True); s = np.exp(O - m).sum(1); L = float((m[:, 0] + np.log(s)).sum()); R = np.exp(O - m) / s[:, None]
            if L - L0 < 1e-9 * abs(L): break
            L0 = L; N = R.sum(0); w = N / n; mu = R.T @ X / N[:, None]; S = np.array([(lambda z: (z.T * R[:, j]) @ z / N[j] + rg * np.eye(d))(X - mu[j]) for j in range(k)])
            if sh: S = np.array([np.tensordot(w, S, 1)] * k)
            if dg: S = np.array([np.diag(np.diag(q)) for q in S])
        if best is None or L > best[0]: best = (L, mu, S, w, it)
    L, mu, S, w, it = best; q = (d if dg else d * (d + 1) // 2) * (1 if sh else k) + k * d + k - 1; Sg = _r(S[0]) if k == 1 or sh else np.asfortranarray(np.moveaxis(S, 0, -1)); return _gm_obj(_r(mu), Sg, w, {'NegativeLogLikelihood': -L, 'AIC': -2 * L + 2 * q, 'BIC': -2 * L + q * math.log(n), 'Converged': it < mx - 1, 'NumIterations': float(it + 1)}, (mu, S, w))
@bi('gmdistribution')
def _b_gmdist(mu, S, w=None, nargout=1):
    m, V = _mm(mu), _na(S).astype(float); k = len(m); V = V.reshape(V.shape + (1,)) if V.ndim < 3 else V; Q = np.array([V[:, :, min(j, V.shape[2] - 1)] for j in range(k)]); w = np.full(k, 1 / k) if w is None else _flat(w) / _flat(w).sum(); return _gm_obj(mu, S, w, {}, (m, Q, w))
def _gm_obj(mu, S, w, extra, x): return MNew('gmdistribution', {'NumVariables': float(x[0].shape[1]), 'DistributionName': 'gaussian mixture distribution', 'NumComponents': float(len(x[0])), 'ComponentProportion': _r(np.asarray(w).reshape(1, -1)), **extra, 'mu': mu, 'Sigma': S}, _GMD_M, x=x)
def _gm_dens(G, X): mu, S, w = G.x; X = _mm(X); X = X.T if X.shape[1] != mu.shape[1] else X; return np.column_stack([w[j] * np.exp(-.5 * (np.linalg.solve(C, (X - mu[j]).T) ** 2).sum(0)) / (np.prod(np.diag(C)) * (2 * math.pi) ** (mu.shape[1] / 2)) for j, C in enumerate(np.linalg.cholesky(S))])
def _gm_rand(G, n=1.0, nargout=1): mu, S, w = G.x; n = int(_f(n)); j = np.searchsorted(np.cumsum(w), _R.rs.random_sample(n)).clip(0, len(w) - 1); z = _R.nrm((n, mu.shape[1])); C = np.linalg.cholesky(S); return _ret((_r(mu[j] + np.einsum('nij,nj->ni', C[j], z)), _colv(j + 1.0)), nargout)
_GMD_M = {'pdf': lambda G, X, nargout=1: _colv(_gm_dens(G, X).sum(1)), 'posterior': lambda G, X, nargout=1: (lambda D: _ret((_r(D / D.sum(1, keepdims=True)), float(-np.log(D.sum(1)).sum())), nargout))(_gm_dens(G, X)), 'cluster': lambda G, X, nargout=1: (lambda D: _ret((_colv(D.argmax(1) + 1.0), float(-np.log(D.sum(1)).sum()), _r(D / D.sum(1, keepdims=True))), nargout))(_gm_dens(G, X)), 'random': _gm_rand}

# ---------------------------------------------------------------- learners
def _xy(X, y, a):
    a = list(a); nm = None
    if type(X) is MTable:
        r = y
        if type(r) in (str, MStr):
            s = _s(r); 
            if '~' in s: s, rhs = s.replace(' ', '').split('~'); pr = rhs.split('+')
            else: pr = [n for n in X.names if n != s]
            yy = X.cols[X.names.index(s)]
        else: pr, yy = X.names, r
        nm = list(pr); D = np.column_stack([X.cols[X.names.index(n)].astype(float) for n in pr])
    else: D, yy = _mm(X), y
    return D, yy, nm or ['x%d' % (j + 1) for j in range(D.shape[1])], _o2(a)
def _lab(y):
    """codes, class list, and a function that turns codes back into labels of the original type"""
    if type(y) in (MCell, MStr, MCat, str):
        t = np.array(_cellstrs_any(y), dtype=object); u = list(y.cats) if type(y) is MCat else sorted(set(t)); c = np.array([u.index(v) for v in t]); mk = lambda q: MCat(np.asarray(q).reshape(-1, 1), u) if type(y) is MCat else (MStr if type(y) is MStr else MCell)(np.array([u[i] for i in q], dtype=object).reshape(-1, 1)); return c, u, mk
    f = _flat(y); u, c = np.unique(f, return_inverse=True); return c, u, lambda q: _r(u[q].reshape(-1, 1))
def _tree_grow(X, Y, w, K, mxs, leaf, par, mtry=None):
    """CART: Gini (K classes) or squared error; nodes = [var, cut, left, right, value, n]"""
    N = []; n0 = len(X); C = np.eye(K)[Y] * w[:, None] if K else None
    def val(ix): return C[ix].sum(0) / w[ix].sum() if K else np.array([(w[ix] @ Y[ix]) / w[ix].sum()])
    def split(ix):
        best = (1e-12, None, None); W = w[ix]; tw = W.sum(); vs = range(X.shape[1]) if mtry is None else _R.rs.choice(X.shape[1], mtry, replace=False)
        for j in vs:
            o = np.argsort(X[ix, j], kind='stable'); x = X[ix, j][o]; k = np.flatnonzero(x[1:] > x[:-1]); k = k[(k + 1 >= leaf) & (len(ix) - k - 1 >= leaf)]
            if not k.size: continue
            cw = np.cumsum(W[o])[k]
            if K: S = np.cumsum(C[ix][o], 0); T = S[-1]; L = S[k]; g = (L ** 2).sum(1) / cw + ((T - L) ** 2).sum(1) / (tw - cw) - (T ** 2).sum() / tw
            else: S = np.cumsum(W[o] * Y[ix][o]); T = S[-1]; L = S[k]; g = L ** 2 / cw + (T - L) ** 2 / (tw - cw) - T ** 2 / tw
            i = int(np.argmax(g))
            if g[i] > best[0] * (1 + 1e-10): best = (g[i], j, (x[k[i]] + x[k[i] + 1]) / 2)
        return best
    Q = [np.arange(n0)]; N.append([None, None, -1, -1, val(Q[0]), n0, Q[0]]); h = 0; ns = 0
    while h < len(N) and ns < mxs:
        ix = N[h][6]
        if len(ix) >= par:
            g, j, c = split(ix)
            if j is not None: m = X[ix, j] < c; N[h][0:4] = [j, c, len(N), len(N) + 1]; ns += 1; [N.append([None, None, -1, -1, val(q), len(q), q]) for q in (ix[m], ix[~m])]
        h += 1
    for q in N: q[6] = None
    return N
def _tree_eval(N, X):
    out = np.empty((len(X), N[0][4].size)); st = [(0, np.arange(len(X)))]
    while st:
        i, ix = st.pop(); j, c, l, r, v = N[i][:5]
        if j is None or not ix.size: out[ix] = v; continue
        m = X[ix, j] < c; st += [(l, ix[m]), (r, ix[~m])]
    return out
def _svm_smo(K, y, C, tol=1e-3):
    n = y.size; a = np.zeros(n); G = -np.ones(n); d = np.diag(K)
    for _ in range(200000):
        up, lo = ((a < C - 1e-12) & (y > 0)) | ((a > 1e-12) & (y < 0)), ((a < C - 1e-12) & (y < 0)) | ((a > 1e-12) & (y > 0)); v = -y * G; i = int(np.argmax(np.where(up, v, -np.inf))); m = v[i]; b = m - v; 
        if m - np.min(np.where(lo, v, np.inf)) < tol: break
        q = np.maximum(d[i] + d - 2 * K[i], 1e-12); j = int(np.argmax(np.where(lo & (b > 0), b ** 2 / q, -np.inf))); t = b[j] / q[j]; t = min(t, C - a[i] if y[i] > 0 else a[i], a[j] if y[j] > 0 else C - a[j]); a[i] += y[i] * t; a[j] -= y[j] * t; G += y * t * (K[i] - K[j])
    v = -y * G; f = (a > 1e-8) & (a < C - 1e-8); return a, float(v[f].mean() if f.any() else (m + np.min(np.where(lo, v, np.inf))) / 2)
def _learn(cls, kind, fit):
    """model constructor: fit(D, target, K, options) -> (score function, extra properties)"""
    def ctor(X, y=None, *a, nargout=1):
        D, yy, nm, o = _xy(X, y, a); return _mk_model(cls, kind, fit, D, yy, nm, o)
    return ctor
def _mk_model(cls, kind, fit, D, yy, nm, o):
    c, u, mk = _lab(yy) if kind == 'c' else (_flat(yy).astype(float), None, None); ok = ~np.isnan(D).any(1); ok &= True if kind == 'c' else ~np.isnan(c); D, c = D[ok], c[ok]; mu, sd = np.zeros(D.shape[1]), np.ones(D.shape[1])
    if _yes(o, 'standardize', False): mu, sd = D.mean(0), D.std(0, ddof=1); sd = np.where(sd > 0, sd, 1)
    sc, ex = fit((D - mu) / sd, c, len(u) if kind == 'c' else 0, o); f = {'PredictorNames': _ccol(nm, True), 'ResponseName': 'Y'}
    if kind == 'c': f['ClassNames'] = mk(np.arange(len(u)))
    f['NumObservations'] = float(len(D)); f.update(ex); M = MNew(cls, f, _ML_M, x=dict(sc=lambda Z: sc((Z - mu) / sd), kind=kind, u=u, mk=mk, nm=nm, D=D, c=c, y=yy, o=o, fit=fit, cls=cls))
    for k in ('crossval', 'kfold', 'holdout', 'leaveout', 'cvpartition'):
        if k in o and not (k == 'crossval' and not _yes(o, k)): return _ml_cv(M, *(() if k == 'crossval' else (k, o[k])))
    return M
def _ml_X(M, X): return np.column_stack([X.cols[X.names.index(n)].astype(float) for n in M.x['nm']]) if type(X) is MTable else _mm(X)
def _ml_predict(M, X, *a, nargout=1): S = M.x['sc'](_ml_X(M, X)); return _ret((M.x['mk'](S.argmax(1)), _r(S)), nargout) if M.x['kind'] == 'c' else _colv(S.ravel())
def _ml_err(M, D, c): S = M.x['sc'](D); return float(np.mean(S.argmax(1) != c)) if M.x['kind'] == 'c' else float(np.mean((S.ravel() - c) ** 2))
def _ml_code(M, y): return _flat(y).astype(float) if M.x['kind'] == 'r' else np.array([list(M.x['u']).index(v) if v in list(M.x['u']) else -1 for v in (_cellstrs_any(y) if type(y) is not np.ndarray and type(y) is not float else list(_flat(y)))])
def _ml_loss(M, X, y=None, *a, nargout=1): y = X.cols[X.names.index(_s(y))] if type(X) is MTable and type(y) in (str, MStr) else y; return _ml_err(M, _ml_X(M, X), _ml_code(M, y))
def _ml_cv(M, *a, nargout=1):
    o = _o2(a); x = M.x; n = len(x['D'])
    if 'cvpartition' in o: f = o['cvpartition'].x
    elif 'leaveout' in o: f = np.arange(n)
    elif 'holdout' in o: f = np.where(np.argsort(np.argsort(_R.rs.random_sample(n))) < int(round(n * _f(o['holdout']))), 0, -1)
    else: f = _folds(n, int(_f(o.get('kfold', 10.0))), x['c'] if x['kind'] == 'c' else None)
    P = np.full((n, len(x['u']) if x['kind'] == 'c' else 1), np.nan); L = []; oo = {k: v for k, v in x['o'].items() if k not in ('crossval', 'kfold', 'holdout', 'leaveout', 'cvpartition')}; Mo = []
    for k in range(int(f.max()) + 1): tr, te = f != k, f == k; Y = np.array(x['c'])[tr]; m = _mk_model(x['cls'], x['kind'], x['fit'], x['D'][tr], _r(Y.astype(float).reshape(-1, 1)), x['nm'], oo); S = m.x['sc'](x['D'][te]); Mo.append(m); P[te] = S if x['kind'] == 'r' or S.shape[1] == P.shape[1] else (lambda Z: (Z.__setitem__((slice(None), np.asarray(m.x['u']).astype(int)), S), Z)[1])(np.zeros((te.sum(), P.shape[1]))); L.append(np.mean(P[te].argmax(1) != x['c'][te]) if x['kind'] == 'c' else np.mean((P[te].ravel() - x['c'][te]) ** 2))
    return MNew('ClassificationPartitionedModel' if x['kind'] == 'c' else 'RegressionPartitionedModel', {'CrossValidatedModel': x['cls'], 'KFold': float(len(L)), 'NumObservations': float(n), 'Trained': _ccol(Mo)}, {'kfoldLoss': lambda s, *b, nargout=1: _colv(L) if _s(_o2(b).get('mode', 'average')) == 'individual' else float(np.average(L, weights=[(f == k).sum() for k in range(len(L))])), 'kfoldPredict': lambda s, *b, nargout=1: _ret((x['mk'](P.argmax(1)), _r(P)), nargout) if x['kind'] == 'c' else _colv(P)})
def _folds(n, k, c=None):
    f = np.empty(n, int); p = _R.rs.random_sample(n); o = np.argsort(p) if c is None else np.lexsort((p, c)); f[o] = np.arange(n) % k; return f
@bi('cvpartition')
def _b_cvpartition(g, *a, nargout=1):
    a = list(a); c = None
    if type(g) is float: n = int(g)
    else: c = _lab(g)[0]; n = c.size
    o = _o2(a) if len(a) % 2 == 0 else _o2(a + [1.0]); f = _folds(n, int(_f(o['kfold'])), c) if 'kfold' in o else np.arange(n) if 'leaveout' in o else np.where(np.argsort(np.argsort(_R.rs.random_sample(n))) < (int(round(n * _f(o['holdout']))) if _f(o['holdout']) < 1 else int(_f(o['holdout']))), 0, -1); K = int(f.max()) + 1; pick = lambda i: 0 if i is None else int(_f(i)) - 1
    return MNew('cvpartition', {'NumObservations': float(n), 'NumTestSets': float(K), 'TrainSize': _r(np.array([[float((f != k).sum()) for k in range(K)]])), 'TestSize': _r(np.array([[float((f == k).sum()) for k in range(K)]]))}, {'training': lambda s, i=None, nargout=1: _r((f != pick(i)).reshape(-1, 1)), 'test': lambda s, i=None, nargout=1: _r((f == pick(i)).reshape(-1, 1))}, x=f)
def _ft_tree(D, c, K, o): n = len(D); lf = int(_f(o.get('minleafsize', 1.0))); N = _tree_grow(D, c, np.ones(n), K, int(_f(o['maxnumsplits'])) if 'maxnumsplits' in o else n - 1, lf, int(_f(o.get('minparentsize', max(10.0, 2.0 * lf)))) if 'minparentsize' in o or 'minleafsize' not in o else max(10, 2 * lf)); return (lambda Z: _tree_eval(N, Z)), {'NumNodes': float(len(N)), 'CutPredictorIndex': _colv([0.0 if q[0] is None else q[0] + 1.0 for q in N]), 'CutPoint': _colv([np.nan if q[0] is None else q[1] for q in N]), 'NodeSize': _colv([float(q[5]) for q in N]), '_nodes': N}
def _ft_knn(D, c, K, o):
    k = int(_f(o.get('numneighbors', 1.0))); m = _s(o.get('distance', 'euclidean')).lower(); wt = _s(o.get('distanceweight', 'equal'))
    def f(Z): d = _pd(Z, D, m, ()); i = np.argsort(d, 1, kind='stable')[:, :k]; w = np.ones(i.shape) if wt == 'equal' else 1 / np.maximum(np.take_along_axis(d, i, 1), 1e-12) ** (2 if wt == 'squaredinverse' else 1); S = np.zeros((len(Z), K)); np.add.at(S, (np.arange(len(Z))[:, None], c[i]), w); S /= S.sum(1, keepdims=True); return S + 1e-12 * (S.max(1, keepdims=True) == S) * (np.arange(K) == c[i[:, 0]][:, None])
    return f, {'Distance': m, 'NumNeighbors': float(k)}
def _ft_svm(D, c, K, o):
    if K != 2: raise MError('fitcsvm supports two classes; use fitcknn, fitctree or fitcdiscr for more classes.')
    y = np.where(c == 1, 1.0, -1.0); s = _f(o['kernelscale']) if type(o.get('kernelscale')) is float else (np.median(_pd(D, D, 'euclidean', ())) if 'kernelscale' in o else 1.0); kf = _s(o.get('kernelfunction', 'linear')).lower(); p = _f(o.get('polynomialorder', 3.0)); ker = lambda A, B: np.exp(-_pd(A / s, B / s, 'squaredeuclidean', ())) if kf in ('rbf', 'gaussian') else ((1 + A @ B.T / s ** 2) ** p if kf == 'polynomial' else A @ B.T / s ** 2); al, b = _svm_smo(ker(D, D) , y, _f(o.get('boxconstraint', 1.0))); sv = al > 1e-8; ay = (al * y)[sv]; SV = D[sv]; g = lambda Z: ker(Z, SV) @ ay + b; ex = {'Alpha': _colv(al[sv]), 'Bias': b, 'SupportVectors': _r(SV), 'BoxConstraints': _f(o.get('boxconstraint', 1.0))}
    if kf == 'linear': ex['Beta'] = _colv(SV.T @ ay / s)
    return (lambda Z: (lambda v: np.column_stack([-v, v]))(g(Z))), ex
def _ft_nb(D, c, K, o): m, s, w = np.array([D[c == k].mean(0) for k in range(K)]), np.array([D[c == k].std(0, ddof=1) for k in range(K)]), np.bincount(c, minlength=K) / len(c); return (lambda Z: _softmax(np.column_stack([math.log(w[k]) - (np.log(s[k]) + .5 * ((Z - m[k]) / s[k]) ** 2).sum(1) for k in range(K)]))), {'Prior': _r(w.reshape(1, -1)), 'Mu': _r(m), 'SigmaByClass': _r(s)}
def _ft_da(D, c, K, o):
    t = _s(o.get('discrimtype', 'linear')).lower(); m, w = np.array([D[c == k].mean(0) for k in range(K)]), np.bincount(c, minlength=K) / len(c); E = D - m[c]; S = E.T @ E / (len(D) - K); V = [np.cov(D[c == k].T).reshape(S.shape) for k in range(K)] if t.endswith('quadratic') else [S] * K; V = [np.diag(np.diag(v)) for v in V] if t.startswith('diag') else V; Vi = [np.linalg.inv(v) for v in V]; ld = [np.linalg.slogdet(v)[1] for v in V]
    return (lambda Z: _softmax(np.column_stack([math.log(w[k]) - .5 * ld[k] - .5 * np.einsum('ij,jk,ik->i', Z - m[k], Vi[k], Z - m[k]) for k in range(K)]))), {'DiscrimType': t, 'Prior': _r(w.reshape(1, -1)), 'Mu': _r(m), 'Sigma': _r(S)}
def _softmax(L): L = L - L.max(1, keepdims=True); e = np.exp(L); return e / e.sum(1, keepdims=True)
def _ft_ens(D, c, K, o):
    n = len(D); T = int(_f(o.get('numlearningcycles', 100.0))); me = _s(o.get('method', 'Bag' if K else 'LSBoost')).lower(); lr = _f(o.get('learnrate', 1.0)); p = D.shape[1]; Ns, al = [], []; w = np.full(n, 1 / n)
    if me == 'bag':
        mt = o.get('numvariablestosample', None); mt = int(_f(mt)) if type(mt) is float else (None if type(mt) is str else max(1, int(math.ceil(math.sqrt(p) if K else p / 3)))); lf = int(_f(o.get('minleafsize', 1.0 if K else 5.0))); oob = np.zeros((n, K or 1)); cnt = np.zeros(n)
        for _ in range(T):
            i = _R.rs.randint(0, n, n); N = _tree_grow(D[i], c[i], np.ones(n), K, n - 1, lf, max(2 * lf, 2 if K else 10), mt if mt and mt < p else None); Ns.append(N); q = np.setdiff1d(np.arange(n), i); oob[q] += _tree_eval(N, D[q]); cnt[q] += 1
        g = cnt > 0; q = oob[g] / cnt[g][:, None]; e = float(np.mean(q.argmax(1) != c[g]) if K else np.mean((q.ravel() - c[g]) ** 2)); return (lambda Z: sum(_tree_eval(N, Z) for N in Ns) / T), {'Method': 'Bag', 'NumTrained': float(T), '_oob': e}
    if not K:
        F0 = c.mean(); F = np.full(n, F0)
        for _ in range(T): N = _tree_grow(D, c - F, np.ones(n), 0, int(_f(o.get('maxnumsplits', 10.0))), 5, 10); Ns.append(N); F = F + lr * _tree_eval(N, D).ravel()
        return (lambda Z: F0 + lr * sum(_tree_eval(N, Z) for N in Ns)), {'Method': 'LSBoost', 'NumTrained': float(T)}
    for _ in range(T):          # AdaBoostM1 / M2 (SAMME weights)
        N = _tree_grow(D, c, w * n, K, int(_f(o.get('maxnumsplits', 10.0))), 1, 2); h = _tree_eval(N, D).argmax(1); e = w[h != c].sum()
        if e >= 1 - 1 / K: break
        a_ = lr * (math.log((1 - max(e, 1e-10)) / max(e, 1e-10)) + math.log(K - 1)) / 2; Ns.append(N); al.append(a_)
        if e < 1e-10: break
        w = w * np.exp(2 * a_ * (h != c)); w /= w.sum()
    return (lambda Z: sum(a_ * np.eye(K)[_tree_eval(N, Z).argmax(1)] for a_, N in zip(al, Ns))), {'Method': 'AdaBoost', 'NumTrained': float(len(Ns))}
def _tree_view(M, *a, nargout=0):
    N = M.f['_nodes']; nm = M.x['nm']; v = lambda q: (lambda s: s.strip().strip("'"))(_summ(M.x['mk'](np.array([q[4].argmax()])))) if M.x['kind'] == 'c' else _g(float(q[4][0]), 6); u = M.x['u']; u = [_num2s(q) if type(q) is not str else q for q in u] if u is not None else None; s = ''
    for i, q in enumerate(N): s += '%2d  ' % (i + 1) + ('if %s<%s then node %d elseif %s>=%s then node %d else %s\n' % (nm[q[0]], _g(q[1], 6), q[2] + 1, nm[q[0]], _g(q[1], 6), q[3] + 1, u[q[4].argmax()] if u is not None else v(q)) if q[0] is not None else ('class = %s\n' % u[q[4].argmax()] if u is not None else 'fit = %s\n' % v(q)))
    _EMIT[0]('out', '\nDecision tree for %s\n%s\n' % ('classification' if u is not None else 'regression', s))
def _tree_imp(M, nargout=1):
    N = M.f.get('_nodes'); p = len(M.x['nm']); r = np.zeros(p); n = N[0][5]; K = M.x['kind'] == 'c'
    imp = lambda q: 1 - (q[4] ** 2).sum() if K else 0.0
    D, c = M.x['D'], M.x['c']; st = [(0, np.arange(len(D)))]
    while st:
        i, ix = st.pop(); q = N[i]
        if q[0] is None: continue
        m = D[ix, q[0]] < q[1]; L, R = ix[m], ix[~m]; r[q[0]] += (imp(q) * len(ix) - imp(N[q[2]]) * len(L) - imp(N[q[3]]) * len(R)) / n if K else (np.var(c[ix]) * len(ix) - np.var(c[L]) * len(L) - np.var(c[R]) * len(R)) / n; st += [(q[2], L), (q[3], R)]
    return _r((r / max(1, sum(q[0] is not None for q in N))).reshape(1, -1))
_ML_M = {'predict': _ml_predict, 'loss': _ml_loss, 'resubLoss': lambda M, *a, nargout=1: _ml_err(M, M.x['D'], M.x['c']), 'resubPredict': lambda M, *a, nargout=1: _ml_predict(M, _r(M.x['D']), nargout=nargout), 'crossval': _ml_cv, 'view': _tree_view, 'predictorImportance': _tree_imp, 'oobLoss': lambda M, *a, nargout=1: M.f['_oob']}
for _nm, _cls, _k, _ft in (('fitctree', 'ClassificationTree', 'c', _ft_tree), ('fitrtree', 'RegressionTree', 'r', _ft_tree), ('fitcknn', 'ClassificationKNN', 'c', _ft_knn), ('fitcsvm', 'ClassificationSVM', 'c', _ft_svm), ('fitcnb', 'ClassificationNaiveBayes', 'c', _ft_nb), ('fitcdiscr', 'ClassificationDiscriminant', 'c', _ft_da), ('fitcensemble', 'ClassificationEnsemble', 'c', _ft_ens), ('fitrensemble', 'RegressionEnsemble', 'r', _ft_ens)):
    _BI[_nm] = _learn(_cls, _k, _ft)
@bi('TreeBagger')
def _b_treebagger(T, X, y, *a, nargout=1):
    o = _o2(a); D, yy, nm, _ = _xy(X, y, []); k = 'r' if _s(o.get('method', 'classification')).lower() == 'regression' else 'c'; o = {q: v for q, v in o.items() if q != 'method'}; o.update(method='Bag', numlearningcycles=T); o.update({'numvariablestosample': o['numpredictorstosample']} if 'numpredictorstosample' in o else {}); M = _mk_model('TreeBagger', k, _ft_ens, D, yy, nm, o); M.f['NumTrees'] = T; M.m = dict(M.m, oobError=lambda s, *b, nargout=1: s.f['_oob']); P0 = _ml_predict
    if k == 'c': M.m['predict'] = lambda s, Z, *b, nargout=1: (lambda r: _ret((_c_cellstr(r[0]) if type(r[0]) is MCat else r[0] if type(r[0]) is MCell else _ccol([_num2s(v) for v in _flat(r[0])]),) + r[1:], nargout))(P0(s, Z, nargout=2))
    return M
_mnew_body0 = _mnew_body
def _mnew_body(x):
    if any(k.startswith('_') for k in x.f): x = MNew(x.cls, {k: v for k, v in x.f.items() if not k.startswith('_')}, x.m, x.show)
    return _mnew_body0(x)
@bi('confusionmat')
def _b_confusionmat(g, h, *a, nargout=1):
    if type(g) is np.ndarray and type(h) in (np.ndarray, float): u = np.unique(np.r_[_flat(g), _flat(h)]); L, A, B = _r(u.reshape(-1, 1)), np.searchsorted(u, _flat(g)), np.searchsorted(u, _flat(h))
    else: s, t = _cellstrs_any(g), _cellstrs_any(h); u = list(g.cats) if type(g) is MCat else list(dict.fromkeys(s + t)); u += [q for q in t if q not in u]; L, A, B = _ccol(u), [u.index(q) for q in s], [u.index(q) for q in t]
    M = np.zeros((len(u), len(u))); np.add.at(M, (A, B), 1); return _ret((_r(M), L), nargout)
@bi('perfcurve')
def _b_perfcurve(lab, sc, pos, *a, nargout=1):
    l = np.array(_cellstrs_any(lab)) == _s(pos) if type(lab) not in (np.ndarray,) else _flat(lab) == _f(pos); s = _flat(sc).astype(float); o = np.argsort(-s, kind='stable'); s, l = s[o], l[o]; e = np.r_[np.flatnonzero(np.diff(s)), s.size - 1]; tp, fp = np.cumsum(l)[e], np.cumsum(~l)[e]; X, Y = np.r_[0, fp / (~l).sum()], np.r_[0, tp / l.sum()]; return _ret((_colv(X), _colv(Y), _colv(np.r_[s[0], s[e]]), float(np.sum(np.diff(X) * (Y[1:] + Y[:-1]) / 2))), nargout)

# ---------------------------------------------------------------- samplers, copulas, smoothing
@bi('mhsample')
def _b_mhsample(start, n, *a, nargout=1):
    o = _o2(a); x = _mm(start).ravel(); n = int(_f(n)); b, th = int(_f(o.get('burnin', 0.0))), int(_f(o.get('thin', 1.0))); w = lambda v: _r(v.reshape(1, -1)); lp = (lambda v: _f(_callf(o['logpdf'], w(v)))) if 'logpdf' in o else (lambda v: math.log(max(_f(_callf(o['pdf'], w(v))), 1e-300))); sym = _yes(o, 'symmetric', False); q = None if sym else (lambda u, v: _f(_callf(o['logproppdf'], w(u), w(v)))) if 'logproppdf' in o else (lambda u, v: math.log(max(_f(_callf(o['proppdf'], w(u), w(v))), 1e-300))); l = lp(x); out, acc = np.empty((n, x.size)), 0
    for i in range(-b, n * th):
        y = _flat(_callf(o['proprnd'], w(x))).astype(float); m = lp(y); r = m - l + (0 if sym else q(x, y) - q(y, x))
        if math.log(max(_R.rs.random_sample(), 1e-300)) < r: x, l = y, m; acc += 1
        if i >= 0 and (i + 1) % th == 0: out[i // th] = x
    return _ret((_r(out), acc / (n * th + b)), nargout)
@bi('slicesample')
def _b_slicesample(x0, n, *a, nargout=1):
    o = _o2(a); x = _mm(x0).ravel().astype(float); n = int(_f(n)); w = np.broadcast_to(_flat(o.get('width', 10.0)).astype(float), x.shape); b, th = int(_f(o.get('burnin', 0.0))), int(_f(o.get('thin', 1.0))); r = _R.rs.random_sample; lp = (lambda v: _f(_callf(o['logpdf'], _r(v.reshape(1, -1))))) if 'logpdf' in o else (lambda v: (lambda p: math.log(p) if p > 0 else -np.inf)(_f(_callf(o['pdf'], _r(v.reshape(1, -1)))))); out = np.empty((n, x.size)); ne = 0
    for i in range(-b, n * th):
        z = lp(x) + math.log(max(r(), 1e-300)); L = x - w * r(x.size); R = L + w
        if x.size == 1:
            while lp(L) > z: L = L - w; ne += 1
            while lp(R) > z: R = R + w; ne += 1
        while True:
            y = L + (R - L) * r(x.size); ne += 1
            if lp(y) > z: x = y; break
            L, R = np.where(y < x, y, L), np.where(y >= x, y, R)
        if i >= 0 and (i + 1) % th == 0: out[i // th] = x
    return _ret((_r(out), ne / (n * th + b)), nargout)
@bi('mvtrnd')
def _b_mvtrnd(C, df, n=1.0, nargout=1): C = _mm(C); s = np.sqrt(np.diag(C)); L = np.linalg.cholesky(C / np.outer(s, s)); n, v = int(_f(n)), _f(df); return _r(_R.nrm((n, len(C))) @ L.T / np.sqrt(2 * _R.rs.standard_gamma(v / 2, n) / v)[:, None])
def _cop_rho(r): r = _mm(r); return np.array([[1, r[0, 0]], [r[0, 0], 1.0]]) if r.size == 1 else r
@bi('copularnd')
def _b_copularnd(f, r, *a, nargout=1):
    f = _s(f).lower(); n = int(_f(a[-1]))
    if f == 'gaussian': C = _cop_rho(r); return _r(_NC(_R.nrm((n, len(C))) @ np.linalg.cholesky(C).T))
    if f == 't': return _r(_st().t.cdf(_mm(_b_mvtrnd(_r(_cop_rho(r)), a[0], float(n))), _f(a[0])))
    th = _f(r); u, w = _R.rs.random_sample((2, n))
    if f == 'clayton': v = u * (w ** (-th / (1 + th)) - 1 + u ** th) ** (-1 / th) if th else w
    elif f == 'frank': v = -np.log1p(w * math.expm1(-th) / (w + (1 - w) * np.exp(-th * u))) / th if th else w
    else: raise MError("copularnd: family '%s' is not supported (Gaussian, t, Clayton, Frank)." % f)
    return _r(np.column_stack([u, v]))
@bi('copulafit')
def _b_copulafit(f, U, *a, nargout=1):
    from scipy.special import gammaln
    f = _s(f).lower(); U = _mm(U)
    if f == 'gaussian': return _r(np.corrcoef(_st().norm.ppf(U).T))
    if f == 't':
        t = _st().t
        def nl(v): X = t.ppf(U, v); R = np.corrcoef(X.T); d = X.shape[1]; q = np.einsum('ij,jk,ik->i', X, np.linalg.inv(R), X); return -(gammaln((v + d) / 2) + (d - 1) * gammaln(v / 2) - d * gammaln((v + 1) / 2) - .5 * np.linalg.slogdet(R)[1] - (v + d) / 2 * np.log1p(q / v) + (v + 1) / 2 * np.log1p(X ** 2 / v).sum(1)).sum(), R
        from scipy.optimize import minimize_scalar
        r = minimize_scalar(lambda s: nl(math.exp(s))[0], bounds=(math.log(1), math.log(200)), method='bounded'); v = math.exp(r.x); return _ret((_r(nl(v)[1]), v), nargout)
    u, v = U[:, 0], U[:, 1]; from scipy.optimize import minimize_scalar
    if f == 'clayton': g = lambda s: -(math.log1p(s) - (1 + s) * np.log(u * v) - (2 + 1 / s) * np.log(u ** -s + v ** -s - 1)).sum(); b = (1e-6, 40)
    elif f == 'frank': g = lambda s: -np.log(np.maximum(s * -math.expm1(-s) * np.exp(-s * (u + v)) / (-math.expm1(-s) - (-np.expm1(-s * u)) * (-np.expm1(-s * v))) ** 2, 1e-300)).sum(); b = (-50, 50)
    else: raise MError("copulafit: family '%s' is not supported (Gaussian, t, Clayton, Frank)." % f)
    return float(minimize_scalar(g, bounds=b, method='bounded', options={'xatol': 1e-8}).x)
@bi('smooth')
def _b_smooth(*a, nargout=1):
    a = list(a); me = 'moving'
    if type(a[-1]) in (str, MStr): me = _s(a.pop()).lower()
    if len(a) >= 2 and _numel(a[1]) == _numel(a[0]) and _numel(a[0]) > 1: x, y = _flat(a[0]).astype(float), _flat(a[1]).astype(float); a = a[2:]
    else: y = _flat(a[0]).astype(float); x = np.arange(1.0, y.size + 1); a = a[1:]
    n = y.size; sp = _f(a[0]) if a else 5.0; sp = int(math.ceil(sp * n)) if sp < 1 else int(sp); o = np.argsort(x, kind='stable'); X, Y = x[o], y[o]
    if me == 'moving': h = (min(sp, n) - 1) // 2; c = np.r_[0, np.cumsum(Y)]; R = np.array([(lambda k: (c[i + k + 1] - c[i - k]) / (2 * k + 1))(min(h, i, n - 1 - i)) for i in range(n)])
    else:
        dg = 2 if 'loess' in me else 1; rob = np.ones(n); sp = min(max(sp, dg + 1), n)
        for it in range(6 if me.startswith('r') else 1):
            R = np.empty(n)
            for i in range(n): d = np.abs(X - X[i]); k = np.argsort(d, kind='stable')[:sp]; m = d[k].max(); w = np.sqrt((1 - (d[k] / m) ** 3) ** 3 * rob[k]) if m > 0 else np.sqrt(rob[k]); R[i] = np.linalg.lstsq(np.vander(X[k] - X[i], dg + 1) * w[:, None], Y[k] * w, rcond=None)[0][-1]
            e = Y - R; s = 6 * np.median(np.abs(e)); rob = np.where(np.abs(e) < s, (1 - (e / s) ** 2) ** 2, 0) if s > 0 else rob
    out = np.empty(n); out[o] = R; return _colv(out)
_init_ns()
