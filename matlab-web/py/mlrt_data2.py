
# =====================================================================================
# DATA, MACHINE LEARNING AND UTILITIES: pca, kmeans, lasso, ridge, mvregress, fillmissing,
# smoothdata, perms, randsample, datasample, ecdf, mvncdf, jsonencode/jsondecode,
# readcell/writecell, timeit, inputParser, yyaxis; column-wise tests, lbqtest with vector lags
# =====================================================================================
def _mat2(x):
    A = np.asarray(_n(x), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    if A.shape[0] == 1 and A.shape[1] > 1:
        A = A.T
    return A

@bi('pca')
def _b_pca(X, *a, nargout=1):
    _, o = _nv_opts(list(a))
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    ok = ~np.any(np.isnan(A), axis=1)
    A = A[ok]
    n, p = A.shape
    center = _t(o.get('centered', True))
    mu = A.mean(axis=0) if center else np.zeros(p)
    Z = A - mu
    U, s, Vt = np.linalg.svd(Z, full_matrices=False)
    V = Vt.T
    # MATLAB sign convention: the largest-magnitude element of each coefficient column is positive
    for j in range(V.shape[1]):
        k = int(np.argmax(np.abs(V[:, j])))
        if V[k, j] < 0:
            V[:, j] *= -1
    nc = int(_f(o['numcomponents'])) if 'numcomponents' in o else V.shape[1]
    V = V[:, :nc]
    score = Z @ V
    latent = (s ** 2) / max(n - 1, 1)
    explained = 100 * latent / latent.sum() if latent.sum() > 0 else latent
    latent_k = latent[:nc]
    tsq = np.sum(score[:, :len(latent_k)] ** 2 / np.where(latent_k > 0, latent_k, np.inf), axis=1)
    outs = [_r(V), _r(score), _r(latent.reshape(-1, 1)), _r(tsq.reshape(-1, 1)), _r(explained.reshape(-1, 1)), _r(mu.reshape(1, -1))]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kmeans')
def _b_kmeans(X, k, *a, nargout=1):
    _, o = _nv_opts(list(a))
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    K = int(_f(k)); n = A.shape[0]
    reps = int(_f(o.get('replicates', 1)))
    maxit = int(_f(o.get('maxiter', 100)))
    best = None
    for r_ in range(reps):
        if 'start' in o and type(o['start']) is not str:
            C = np.asarray(_n(o['start']), dtype=float).copy()
        else:
            # k-means++ seeding
            C = np.empty((K, A.shape[1]))
            C[0] = A[_R.rs.randint(n)]
            d2 = np.sum((A - C[0]) ** 2, axis=1)
            for j in range(1, K):
                pr = d2 / d2.sum() if d2.sum() > 0 else np.full(n, 1.0 / n)
                C[j] = A[min(int(np.searchsorted(np.cumsum(pr), _R.rs.random_sample())), n - 1)]
                d2 = np.minimum(d2, np.sum((A - C[j]) ** 2, axis=1))
        idx = None
        for it in range(maxit):
            D = np.sum((A[:, None, :] - C[None, :, :]) ** 2, axis=2)
            new = np.argmin(D, axis=1)
            if idx is not None and np.array_equal(new, idx):
                break
            idx = new
            for j in range(K):
                if np.any(idx == j):
                    C[j] = A[idx == j].mean(axis=0)
        D = np.sum((A[:, None, :] - C[None, :, :]) ** 2, axis=2)
        idx = np.argmin(D, axis=1)
        sumd = np.array([D[idx == j, j].sum() for j in range(K)])
        if best is None or sumd.sum() < best[2].sum():
            best = (idx, C.copy(), sumd, D)
    idx, C, sumd, D = best
    outs = [_r((idx + 1.0).reshape(-1, 1)), _r(C), _r(sumd.reshape(-1, 1)), _r(D)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

def _enet_path(Z, yc, lams, alpha, tol=1e-7, maxit=10000):
    n, p = Z.shape
    b = np.zeros(p)
    out = np.zeros((p, len(lams)))
    zz = (Z ** 2).sum(axis=0) / n
    r = yc.copy()
    for k, lam in enumerate(lams):
        for it in range(maxit):
            mx = 0.0
            for j in range(p):
                bj = b[j]
                rho = Z[:, j] @ r / n + zz[j] * bj
                nb = np.sign(rho) * max(abs(rho) - lam * alpha, 0) / (zz[j] + lam * (1 - alpha))
                if nb != bj:
                    r -= Z[:, j] * (nb - bj)
                    b[j] = nb
                    mx = max(mx, abs(nb - bj))
            if mx < tol:
                break
        out[:, k] = b
    return out

@bi('lasso')
def _b_lasso(X, y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    A = np.asarray(_n(X), dtype=float); yv = _col(y)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    n, p = A.shape
    alpha = float(_f(o.get('alpha', 1.0)))
    stdz = _t(o.get('standardize', True))
    mu = A.mean(axis=0); sd = A.std(axis=0, ddof=0) if stdz else np.ones(p)
    sd = np.where(sd > 0, sd, 1.0)
    Z = (A - mu) / sd
    ym = yv.mean(); yc = yv - ym
    if 'lambda' in o:
        lams = np.sort(_flat(o['lambda']).astype(float))[::-1]
    else:
        nl = int(_f(o.get('numlambda', 100)))
        lmax = np.max(np.abs(Z.T @ yc)) / (n * max(alpha, 1e-3))
        ratio = float(_f(o.get('lambdaratio', 1e-4)))
        lams = lmax * np.logspace(0, math.log10(ratio), nl)
    Bz = _enet_path(Z, yc, lams, alpha)
    B = Bz / sd.reshape(-1, 1)
    b0 = ym - mu @ B
    fi = {'Intercept': _r(b0.reshape(1, -1)[:, ::-1]), 'Lambda': _r(lams.reshape(1, -1)[:, ::-1]), 'Alpha': alpha,
          'DF': _r(np.sum(B != 0, axis=0).reshape(1, -1).astype(float)[:, ::-1])}
    mse_fit = np.mean((yv.reshape(-1, 1) - (A @ B + b0)) ** 2, axis=0)
    fi['MSE'] = _r(mse_fit.reshape(1, -1)[:, ::-1])
    if 'cv' in o:
        K = int(_f(o['cv']))
        perm = _R.rs.permutation(n)
        folds = np.array_split(perm, K)
        errs = np.zeros((K, len(lams)))
        for f_, te in enumerate(folds):
            tr = np.setdiff1d(perm, te)
            At, yt = A[tr], yv[tr]
            m2 = At.mean(axis=0); s2 = At.std(axis=0) if stdz else np.ones(p); s2 = np.where(s2 > 0, s2, 1.0)
            Bt = _enet_path((At - m2) / s2, yt - yt.mean(), lams, alpha) / s2.reshape(-1, 1)
            b0t = yt.mean() - m2 @ Bt
            errs[f_] = np.mean((yv[te].reshape(-1, 1) - (A[te] @ Bt + b0t)) ** 2, axis=0)
        mse = errs.mean(axis=0); se = errs.std(axis=0, ddof=1) / math.sqrt(K)
        imin = int(np.argmin(mse))
        cand = [i for i in range(len(lams)) if mse[i] <= mse[imin] + se[imin]]
        i1 = min(cand)          # largest lambda within one SE
        L = len(lams)
        fi['MSE'] = _r(mse.reshape(1, -1)[:, ::-1]); fi['SE'] = _r(se.reshape(1, -1)[:, ::-1])
        fi['IndexMinMSE'] = float(L - imin); fi['Index1SE'] = float(L - i1)
        fi['LambdaMinMSE'] = float(lams[imin]); fi['Lambda1SE'] = float(lams[i1])
    Bout = _r(B[:, ::-1])
    return (Bout, MStruct(fi)) if nargout >= 2 else Bout

@bi('ridge')
def _b_ridge(y, X, k, scaled=1.0, nargout=1):
    A = np.asarray(_n(X), dtype=float); yv = _col(y)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    n, p = A.shape
    ks = _flat(k).astype(float)
    mu = A.mean(axis=0); sd = A.std(axis=0, ddof=1); sd = np.where(sd > 0, sd, 1.0)
    Z = (A - mu) / sd
    out = []
    for kk in ks:
        b = np.linalg.solve(Z.T @ Z + kk * np.eye(p), Z.T @ (yv - yv.mean()))
        if float(_f(scaled)) == 0:
            bo = b / sd
            out.append(np.concatenate([[yv.mean() - mu @ bo], bo]))
        else:
            out.append(b)
    return _r(np.column_stack(out))

@bi('mvregress')
def _b_mvregress(X, Y, *a, nargout=1):
    Xm = np.asarray(_n(X), dtype=float); Ym = np.asarray(_n(Y), dtype=float)
    if type(X) is MCell:
        raise MError('mvregress with a cell array design is not supported in this simulator; pass an n-by-p design matrix.')
    if Ym.ndim == 1:
        Ym = Ym.reshape(-1, 1)
    B = np.linalg.lstsq(Xm, Ym, rcond=None)[0]
    E = Ym - Xm @ B
    S = E.T @ E / Ym.shape[0]
    n, d = Ym.shape
    sg, ld = np.linalg.slogdet(S)
    ll = -0.5 * n * (d * math.log(2 * math.pi) + ld + d) if sg > 0 else -np.inf
    covB = np.kron(S, np.linalg.inv(Xm.T @ Xm))
    outs = [_r(B), _r(S), _r(E), _r(covB), ll]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---- missing data and smoothing
def _cols_apply(A, fn):
    X = np.asarray(_n(A), dtype=float)
    row = X.ndim == 2 and X.shape[0] == 1 and X.shape[1] > 1
    M = X.reshape(-1, 1) if X.ndim == 1 else (X.T if row else X)
    out = np.column_stack([fn(M[:, j].copy()) for j in range(M.shape[1])]) if M.shape[1] else M
    return _r(out.T if row else out.reshape(M.shape))

@bi('fillmissing')
def _b_fillmissing(A, method, *a, nargout=1):
    m = _s(method).lower()
    rest = list(a)
    def fill(v):
        nan = np.isnan(v)
        if not nan.any():
            return v
        idx = np.arange(v.size); ok = ~nan
        if m == 'constant':
            v[nan] = float(_f(rest[0])); return v
        if not ok.any():
            return v
        if m == 'previous':
            last = np.nan
            for i in range(v.size):
                if nan[i]: v[i] = last
                else: last = v[i]
            return v
        if m == 'next':
            nxt = np.nan
            for i in range(v.size - 1, -1, -1):
                if nan[i]: v[i] = nxt
                else: nxt = v[i]
            return v
        if m == 'nearest':
            oi = idx[ok]
            for i in idx[nan]:
                j = oi[np.argmin(np.abs(oi - i))]; v[i] = v[j]
            return v
        if m == 'linear':
            v[nan] = np.interp(idx[nan], idx[ok], v[ok])
            # MATLAB extrapolates linearly
            if ok.sum() >= 2:
                i0, i1 = idx[ok][:2]; j0, j1 = idx[ok][-2:]
                for i in idx[nan]:
                    if i < i0: v[i] = v[i0] + (v[i1] - v[i0]) * (i - i0) / (i1 - i0)
                    elif i > j1: v[i] = v[j1] + (v[j1] - v[j0]) * (i - j1) / (j1 - j0)
            return v
        if m in ('spline', 'pchip', 'makima'):
            from scipy.interpolate import CubicSpline, PchipInterpolator, Akima1DInterpolator
            f = CubicSpline(idx[ok], v[ok]) if m == 'spline' else (PchipInterpolator(idx[ok], v[ok], extrapolate=True) if m == 'pchip' else Akima1DInterpolator(idx[ok], v[ok]))
            v[nan] = f(idx[nan]); return v
        if m in ('movmean', 'movmedian'):
            w = int(_f(rest[0])); h0 = (w - 1) // 2; h1 = w - 1 - h0
            src = v.copy()
            for i in idx[nan]:
                seg = src[max(0, i - h0):i + h1 + 1]; seg = seg[~np.isnan(seg)]
                if seg.size: v[i] = seg.mean() if m == 'movmean' else np.median(seg)
            return v
        raise MError("fillmissing: method '%s' is not supported in this simulator." % m)
    return _cols_apply(A, fill)

@bi('smoothdata')
def _b_smoothdata(A, *a, nargout=1):
    method = _s(a[0]).lower() if a and type(a[0]) is str else 'movmean'
    rest = list(a[1:]) if a and type(a[0]) is str else list(a)
    w = int(round(float(_f(rest[0])))) if rest and type(rest[0]) is not str else None
    def sm(v):
        n = v.size
        win = w if w is not None else max(3, int(round(n * 0.05)) | 1)
        h0 = (win - 1) // 2; h1 = win - 1 - h0
        out = np.empty(n)
        if method in ('movmean', 'movmedian'):
            for i in range(n):
                seg = v[max(0, i - h0):i + h1 + 1]; seg = seg[~np.isnan(seg)]
                out[i] = (seg.mean() if method == 'movmean' else np.median(seg)) if seg.size else np.nan
            return out
        if method == 'gaussian':
            sig = win / 5.0
            for i in range(n):
                j = np.arange(max(0, i - h0), min(n, i + h1 + 1))
                wt = np.exp(-0.5 * ((j - i) / sig) ** 2); ok = ~np.isnan(v[j])
                out[i] = np.sum(wt[ok] * v[j][ok]) / np.sum(wt[ok]) if ok.any() else np.nan
            return out
        if method in ('lowess', 'loess', 'rlowess', 'rloess'):
            deg = 1 if 'lowess' in method else 2
            for i in range(n):
                j = np.arange(max(0, i - h0), min(n, i + h1 + 1)); ok = ~np.isnan(v[j]); j = j[ok]
                d = np.abs(j - i); dm = max(d.max(), 1) * 1.0001
                wt = (1 - (d / dm) ** 3) ** 3
                Xd = np.vander(j - i, deg + 1, increasing=True)
                Wd = np.sqrt(wt)
                coef = np.linalg.lstsq(Xd * Wd[:, None], v[j] * Wd, rcond=None)[0]
                out[i] = coef[0]
            return out
        if method == 'sgolay':
            from scipy.signal import savgol_filter
            ww = win if win % 2 == 1 else win + 1
            return savgol_filter(v, ww, min(2, ww - 1), mode='interp')
        raise MError("smoothdata: method '%s' is not supported in this simulator." % method)
    return _cols_apply(A, sm)

# ---- sampling and combinatorics
@bi('perms')
def _b_perms(v, nargout=1):
    import itertools
    x = _flat(v)
    n = x.size
    if n > 10:
        raise MError('perms: too many elements (at most 10 in this simulator).')
    rows = [list(p) for p in itertools.permutations(range(n))][::-1]
    out = x[np.array(rows, dtype=int)] if n else np.zeros((1, 0))
    return _r(out)

@bi('randsample')
def _b_randsample(pop, k, *a, nargout=1):
    kk = int(_f(k))
    P = _flat(pop)
    if P.size == 1 and float(P[0]) == int(P[0]) and float(P[0]) >= 1 and not (a and False):
        P = np.arange(1, int(P[0]) + 1, dtype=float)
    repl = _t(a[0]) if a and type(a[0]) is not str else False
    w = _flat(a[1]).astype(float) if len(a) > 1 else None
    if w is not None:
        repl = True if not a or (a and type(a[0]) is not str and _t(a[0])) else repl
        idx = _R.rs.choice(P.size, kk, replace=repl, p=w / w.sum())
    elif repl:
        idx = _R.rs.randint(0, P.size, kk)
    else:
        if kk > P.size:
            raise MError('K must be less than or equal to N for sampling without replacement.')
        idx = _R.rs.permutation(P.size)[:kk]
    return _r(P[idx].reshape(-1, 1))

@bi('datasample')
def _b_datasample(data, k, *a, nargout=1):
    pos, o = _nv_opts(list(a))
    kk = int(_f(k))
    repl = _t(o.get('replace', True))
    w = _flat(o['weights']).astype(float) if 'weights' in o else None
    A = np.asarray(_n(data))
    vec = A.ndim == 1 or 1 in A.shape
    n = A.size if vec else A.shape[0]
    if w is not None:
        idx = _R.rs.choice(n, kk, replace=repl, p=w / w.sum())
    elif repl:
        idx = _R.rs.randint(0, n, kk)
    else:
        idx = _R.rs.permutation(n)[:kk]
    if vec:
        flat = A.ravel(order='F')[idx]
        out = flat.reshape(1, -1) if (A.ndim == 2 and A.shape[0] == 1) else flat.reshape(-1, 1)
    else:
        out = A[idx]
    return (_r(out), _r((idx + 1.0).reshape(1, -1))) if nargout >= 2 else _r(out)

@bi('ecdf')
def _b_ecdf(y, *a, nargout=1):
    v = np.sort(_nonan(_col(y)))
    u, c = np.unique(v, return_counts=True)
    F = np.concatenate([[0.0], np.cumsum(c) / v.size])
    x = np.concatenate([[u[0]], u])
    if nargout == 0:
        _BI['stairs'](_r(x.reshape(-1, 1)), _r(F.reshape(-1, 1)), nargout=0)
        _BI['xlabel']('x', nargout=0); _BI['ylabel']('F(x)', nargout=0)
        return None
    return (_r(F.reshape(-1, 1)), _r(x.reshape(-1, 1))) if nargout >= 2 else _r(F.reshape(-1, 1))

@bi('mvncdf')
def _b_mvncdf(X, mu=None, Sigma=None, nargout=1):
    from scipy.stats import multivariate_normal
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(1, -1)
    d = A.shape[1]
    m = np.zeros(d) if mu is None or (type(mu) is np.ndarray and mu.size == 0) else _flat(mu).astype(float)
    S = np.eye(d) if Sigma is None else np.asarray(_n(Sigma), dtype=float)
    if d == 1:
        return _r(_sp_stats().norm.cdf(A[:, 0], m[0], math.sqrt(S.ravel()[0])).reshape(-1, 1))
    mvn = multivariate_normal(mean=m, cov=S)
    return _r(np.array([mvn.cdf(row) for row in A]).reshape(-1, 1))

@bi('issorted')
def _b_issorted(x, *a, nargout=1):
    if type(x) is MCell:
        v = [str(t) for t in x.a.ravel(order='F')]
        return all(v[i] <= v[i + 1] for i in range(len(v) - 1))
    v = _flat(x)
    desc = any(type(t) is str and _s(t).lower() == 'descend' for t in a)
    d = np.diff(v.astype(float))
    return bool(np.all(d <= 0)) if desc else bool(np.all(d >= 0))

@bi('gscatter')
def _b_gscatter(x, y, g, clr=None, sym=None, siz=None, *a, nargout=1):
    groups, names = _groups(x, g)
    gy, _ = _groups(y, g)
    syms = _s(sym) if type(sym) is str else '.'
    cols = _s(clr) if type(clr) is str and clr else None
    _BI['hold']('on', nargout=0)
    for k, (xg, yg) in enumerate(zip(groups, gy)):
        mk = syms[k % len(syms)] if syms else '.'
        args = [_r(xg.reshape(1, -1)), _r(yg.reshape(1, -1)), (cols[k % len(cols)] if cols else '') + mk]
        _BI['plot'](*args, 'MarkerSize', float(_f(siz)) if siz is not None and type(siz) is not str else (15.0 if mk == '.' else 6.0), nargout=0)
    _BI['hold']('off', nargout=0)
    _BI['legend'](MCell(np.array([names], dtype=object)), nargout=0)
    return None

# ---- JSON
def _to_json(x):
    t = type(x)
    if t in (float, int):
        return None if np.isnan(x) else (int(x) if float(x).is_integer() and abs(x) < 2 ** 53 else float(x))
    if t is bool:
        return x
    if t is str:
        return x
    if t is MStruct:
        return {k: _to_json(v) for k, v in x.f.items()}
    if t is MCell:
        return [_to_json(v) for v in x.a.ravel(order='F')]
    if type(x).__name__ == 'MStructArr':
        return [_to_json(e) for e in x.a.ravel(order='F')]
    if t is np.ndarray:
        if x.dtype.kind in 'US':
            return str(x)
        if x.size == 0:
            return []
        if x.size == 1:
            return _to_json(x.ravel()[0].item())
        if x.ndim == 2 and 1 in x.shape:
            return [_to_json(v.item()) for v in x.ravel(order='F')]
        return [[_to_json(v.item()) for v in row] for row in x]
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return _to_json(x.item())
    if type(x).__name__ == 'MObj':
        return {k: _to_json(v) for k, v in x.p.items()}
    raise MError('jsonencode: unsupported data type %s.' % _class(x))

@bi('jsonencode')
def _b_jsonencode(x, *a, nargout=1):
    _, o = _nv_opts(list(a))
    pretty = _t(o.get('prettyprint', False))
    return json.dumps(_to_json(x), indent=2 if pretty else None, separators=None if pretty else (',', ':'), ensure_ascii=False)

def _from_json(v):
    if v is None:
        return np.zeros((0, 0))
    if type(v) is bool:
        return v
    if type(v) in (int, float):
        return float(v)
    if type(v) is str:
        return v
    if type(v) is dict:
        return MStruct({re.sub(r'\W', '_', k) if not re.match(r'^[A-Za-z]', k) else re.sub(r'\W', '_', k): _from_json(x) for k, x in v.items()})
    if type(v) is list:
        if not v:
            return np.zeros((0, 0))
        if all(type(e) in (int, float) or e is None for e in v):
            return _r(np.array([np.nan if e is None else float(e) for e in v]).reshape(-1, 1))
        if all(type(e) is bool for e in v):
            return _r(np.array(v, dtype=bool).reshape(-1, 1))
        if all(type(e) is list and e and all(type(z) in (int, float) for z in e) for e in v) and len(set(len(e) for e in v)) == 1:
            return _r(np.array(v, dtype=float))
        if all(type(e) is dict for e in v) and len(set(tuple(e.keys()) for e in v)) == 1:
            try:
                return _BI['struct2array_from_list'](v) if 'struct2array_from_list' in _BI else _cellv_col([_from_json(e) for e in v])
            except Exception:
                pass
        return _cellv_col([_from_json(e) for e in v])
    raise MError('jsondecode: unsupported JSON value.')

def _cellv_col(items):
    c = np.empty((len(items), 1), dtype=object)
    for i, x in enumerate(items):
        c[i, 0] = x
    return MCell(c)

@bi('jsondecode')
def _b_jsondecode(txt, *a, nargout=1):
    try:
        v = json.loads(_s(txt))
    except ValueError as ex:
        raise MError('JSON syntax error: %s' % ex)
    return _from_json(v)

# ---- cell files
@bi('readcell')
def _b_readcell(name, *a, nargout=1):
    import csv, io
    txt = _fs_read_text(name)
    rows = list(csv.reader(io.StringIO(txt)))
    rows = [r for r in rows if r]
    w = max(len(r) for r in rows) if rows else 0
    C = np.empty((len(rows), w), dtype=object)
    for i, r in enumerate(rows):
        for j in range(w):
            s_ = r[j].strip() if j < len(r) else ''
            if s_ == '':
                C[i, j] = float('nan')
                continue
            try:
                C[i, j] = float(s_)
            except ValueError:
                C[i, j] = s_
    return MCell(C)

@bi('writecell')
def _b_writecell(C, name, *a, nargout=0):
    if type(C) is not MCell:
        raise MError('writecell: the first input must be a cell array.')
    lines = []
    for row in C.a:
        cells = []
        for v in row:
            if type(v) is str:
                cells.append('"%s"' % v.replace('"', '""') if (',' in v or '"' in v) else v)
            else:
                x = np.asarray(_n(v), dtype=float).ravel()
                cells.append('' if x.size == 0 or np.isnan(x[0]) else _g(float(x[0]), 15))
        lines.append(','.join(cells))
    _fs_write(_s(name), '\n'.join(lines) + '\n')
    return None

# ---- timing
@bi('timeit')
def _b_timeit(f, nout=None, nargout=1):
    import time as _tm
    k = 0 if nout is None else int(_f(nout))
    ts = []
    t_total = 0.0
    for i in range(11):
        t0 = _tm.perf_counter()
        if k == 0 and hasattr(f, 'fn'):
            f.fn(nargout=0)
        else:
            _callf(f)
        dt = _tm.perf_counter() - t0
        ts.append(dt); t_total += dt
        if t_total > 2.0 and i >= 2:
            break
    return float(np.median(ts))

# ---- column-wise tests on matrices, lbqtest with vector lags
def _colwise(name):
    base = _BI[name]
    def w(x, *a, nargout=1):
        X = np.asarray(_n(x)) if type(x) is not MCell else None
        paired = a and type(a[0]) is not str and np.asarray(_n(a[0])).size > 1
        if X is not None and X.ndim == 2 and X.shape[0] > 1 and X.shape[1] > 1 and X.dtype != object:
            Y = np.asarray(_n(a[0]), dtype=float) if paired else None
            res = []
            for j in range(X.shape[1]):
                aj = ((_r(Y[:, j].reshape(-1, 1)),) + tuple(a[1:])) if paired else a
                r = base(_r(X[:, j].reshape(-1, 1)), *aj, nargout=max(nargout, 1))
                res.append(r if type(r) is tuple else (r,))
            outs = []
            for k in range(len(res[0])):
                vals = [r[k] for r in res]
                if type(vals[0]) is MStruct:
                    outs.append(MStruct({f: _r(np.hstack([np.asarray(_n(v.f[f]), dtype=float).reshape(-1, 1) for v in vals]))
                                         if np.asarray(_n(vals[0].f[f])).size == 1 else vals[0].f[f] for f in vals[0].f}))
                else:
                    outs.append(_r(np.hstack([np.asarray(_n(v), dtype=float).reshape(-1, 1) for v in vals])))
            return tuple(outs[:nargout]) if nargout > 1 else outs[0]
        return base(x, *a, nargout=nargout)
    _BI[name] = w

for _cw in ('ttest', 'ztest', 'vartest', 'jbtest', 'lillietest'):
    _colwise(_cw)

_lbq0 = _BI['lbqtest']
@bi('lbqtest')
def _b_lbq_vec(res, *a, nargout=1):
    _, o = _nv_opts(list(a))
    if 'lags' in o and np.asarray(_n(o['lags'])).size > 1:
        Ls = _flat(o['lags'])
        dofs = _flat(o['dof']) if 'dof' in o else Ls
        outs = []
        for L, d in zip(Ls, dofs):
            rest = []
            for k_, v in o.items():
                if k_ not in ('lags', 'dof'):
                    rest += [k_, v]
            r = _lbq0(res, 'Lags', float(L), 'Dof', float(d), *rest, nargout=4)
            outs.append(r)
        cols = [_r(np.array([[float(r[k]) for r in outs]])) for k in range(4)]
        return tuple(cols[:nargout]) if nargout > 1 else cols[0]
    return _lbq0(res, *a, nargout=nargout)

# ---- inputParser (a handle class built on the classdef runtime)
def _ip_ctor(obj, nargout=1):
    obj.p.update({'Results': MStruct({}), 'Unmatched': MStruct({}), 'UsingDefaults': MCell(np.empty((1, 0), dtype=object)),
                  'KeepUnmatched': False, 'FunctionName': '', 'CaseSensitive': False, 'PartialMatching': True, 'StructExpand': True,
                  'Parameters': MCell(np.empty((1, 0), dtype=object))})
    obj.p['_spec'] = []
    return obj

def _ip_add(kind):
    def f(obj, name, *a, nargout=0):
        nm = _s(name)
        default = None; validator = None
        if kind == 'required':
            validator = a[0] if a else None
        else:
            default = a[0] if a else np.zeros((0, 0))
            validator = a[1] if len(a) > 1 and type(a[1]) is not str else None
        obj.p['_spec'].append((kind, nm, default, validator))
        names = [s_[1] for s_ in obj.p['_spec']]
        obj.p['Parameters'] = MCell(np.array([sorted(names)], dtype=object))
        return None
    return f

def _ip_validate(fn, v, nm, pos=None):
    if fn is None:
        return
    try:
        r = _callf(fn, v)
    except MError as ex:
        raise MError("The value of '%s' is invalid. %s" % (nm, ex))
    if r is not None and not (type(r) is np.ndarray and r.size == 0) and not _t(r):
        raise MError("The value of '%s' is invalid. It must satisfy the function: %s." % (nm, getattr(fn, 'src', 'validator')))

def _ip_parse(obj, *args, nargout=0):
    spec = obj.p['_spec']
    res = {}
    used_default = []
    args = list(args)
    i = 0
    req = [s_ for s_ in spec if s_[0] == 'required']
    opt = [s_ for s_ in spec if s_[0] == 'optional']
    par = {s_[1].lower(): s_ for s_ in spec if s_[0] == 'parameter'}
    if len(args) < len(req):
        raise MError('Not enough input arguments.')
    for s_ in req:
        _ip_validate(s_[3], args[i], s_[1]); res[s_[1]] = args[i]; i += 1
    for s_ in opt:
        if i < len(args) and not (type(args[i]) is str and args[i].lower() in par):
            _ip_validate(s_[3], args[i], s_[1]); res[s_[1]] = args[i]; i += 1
        else:
            res[s_[1]] = s_[2]; used_default.append(s_[1])
    unmatched = {}
    if i < len(args) and type(args[i]) is MStruct and _t(obj.p['StructExpand']):
        st = args[i]; i += 1
        flat = []
        for k_, v in st.f.items():
            flat += [k_, v]
        args = args[:i] + flat + args[i:]
    while i < len(args):
        k_ = args[i]
        if type(k_) is not str:
            raise MError('Expected a parameter name, followed by a value.')
        if i + 1 >= len(args):
            raise MError("No value was given for '%s'. Name-value pair arguments require a name followed by a value." % k_)
        key = k_.lower()
        match = [n for n in par if n == key] or ([n for n in par if n.startswith(key)] if _t(obj.p['PartialMatching']) else [])
        if len(match) == 1:
            s_ = par[match[0]]
            _ip_validate(s_[3], args[i + 1], s_[1]); res[s_[1]] = args[i + 1]
        elif _t(obj.p['KeepUnmatched']):
            unmatched[k_] = args[i + 1]
        else:
            raise MError("'%s' is not a recognized parameter. For a list of valid name-value pair arguments, see the documentation for this function." % k_)
        i += 2
    for n, s_ in par.items():
        if s_[1] not in res:
            res[s_[1]] = s_[2]; used_default.append(s_[1])
    obj.p['Results'] = MStruct({k_: res[k_] for k_ in sorted(res)})
    obj.p['Unmatched'] = MStruct(unmatched)
    obj.p['UsingDefaults'] = MCell(np.array([used_default], dtype=object)) if used_default else MCell(np.empty((1, 0), dtype=object))
    return None

_classdef('inputParser', ['handle'], [(n, None, []) for n in ('Results', 'Unmatched', 'UsingDefaults', 'KeepUnmatched', 'FunctionName',
                                                                'CaseSensitive', 'PartialMatching', 'StructExpand', 'Parameters')],
          [('inputParser', lambda *a, nargout=1, _self=None: _ip_ctor(_self), [], False),
           ('addRequired', _ip_add('required'), [], False), ('addOptional', _ip_add('optional'), [], False),
           ('addParameter', _ip_add('parameter'), [], False), ('addParamValue', _ip_add('parameter'), [], False),
           ('parse', _ip_parse, [], False)], [], '')
_BUILTIN_CLASSES = {'inputParser': _CLS['inputParser']}
_UF.pop('inputParser', None); _UFP.pop('inputParser', None)
_BI['inputParser'] = lambda *a, nargout=1: _construct(_BUILTIN_CLASSES['inputParser'], list(a))

_reset_defs_d2 = reset_definitions
def reset_definitions():
    r = _reset_defs_d2()
    _CLS.update(_BUILTIN_CLASSES)
    return r

_obj_propvals_d2 = _obj_propvals
def _obj_propvals(o):
    pv = _obj_propvals_d2(o)
    pv.pop('_spec', None)
    return pv

# ---- yyaxis (two y axes)
class _YYList(list):
    def __init__(self, ax, items):
        list.__init__(self, items)
        self.ax = ax
    def append(self, tr):
        if type(tr) is dict and 'y2' not in tr:
            tr['y2'] = self.ax.get('yyside') == 'right'
        list.append(self, tr)

@bi('yyaxis')
def _b_yyaxis(*a, nargout=0):
    args = [x for x in a if type(x) is str]
    side = _s(args[-1]).lower() if args else 'left'
    if side not in ('left', 'right'):
        raise MError("yyaxis: side must be 'left' or 'right'.")
    ax = _gca()
    if not ax.get('yy'):
        ax['yy'] = True
        for tr in ax['traces']:
            tr.setdefault('y2', False)
        ax['traces'] = _YYList(ax, ax['traces'])
        ax['ylabel2'] = ''; ax['ylim2'] = None
    ax['yyside'] = side
    _touch()
    return None

_prep_ax_yy0 = _prep_ax
def _prep_ax():
    ax = _gca()
    if ax.get('yy'):
        if not ax['hold']:
            right = ax.get('yyside') == 'right'
            keep = [t for t in ax['traces'] if bool(t.get('y2')) != right]
            ax['traces'] = _YYList(ax, keep)
        _touch()
        return ax
    return _prep_ax_yy0()

def _yy_wrap(name, key):
    base = _BI[name]
    def w(*a, nargout=0 if name == 'ylabel' else 1):
        ax = _gca()
        if ax.get('yy') and ax.get('yyside') == 'right':
            old = ax[key]
            r = base(*a, nargout=nargout)
            new = ax[key]
            if a:
                ax[key + '2'] = new; ax[key] = old
            elif key == 'ylim':
                return _r(np.array([ax['ylim2'] or [0.0, 1.0]], dtype=float))
            return r
        return base(*a, nargout=nargout)
    _BI[name] = w
_yy_wrap('ylabel', 'ylabel')
_yy_wrap('ylim', 'ylim')

_fig_json_yy0 = _fig_json
def _fig_json(fig):
    d = _fig_json_yy0(fig)
    for axd, key in zip(d['axes'], [k for k in fig['axorder'] if k in fig['axes']]):
        ax = fig['axes'][key]
        if ax.get('yy'):
            axd['ylabel2'] = _tex_html(ax.get('ylabel2', ''))
            axd['traces'] = [dict(t) for t in axd['traces']]
    return d

_init_ns()

_ws_value_d2 = _ws_value
def _ws_value(v):
    if type(v) is MStruct and type(v.h) is dict and v.h.get('model') in ('garch', 'gjr', 'egarch', 'vecm', 'dtmc', 'varm', 'arima'):
        return '1×1 %s' % _class(v)
    return _ws_value_d2(v)
_init_ns()
