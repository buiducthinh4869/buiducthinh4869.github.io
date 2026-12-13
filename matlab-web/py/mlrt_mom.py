
# =====================================================================================
# DYNARE method_of_moments (GMM with the model's analytic first and second moments, order 1)
#   matched_moments; y; y*y; y*y(-1); c*y; end;
#   estimated_params; rho, 0.5, 0, 0.99; stderr e, 0.01, 0, 1; end;
#   method_of_moments(mom_method=GMM, datafile='data.csv');
# Two steps: diagonal weighting, then the optimal weighting matrix (Newey-West long-run variance
# of the moment conditions); standard errors and Hansen's J test as in Dynare.
# =====================================================================================

def _mom_parse_moments(M):
    mm = []
    for t, line in M.blocks.get('matched_moments', []):
        txt = t.replace(' ', '')
        if not txt:
            continue
        terms = []
        for fac in txt.split('*'):
            m = re.match(r'^([A-Za-z_]\w*)(?:\(([+-]?\d+)\))?(?:\^(\d+))?$', fac)
            if not m:
                _dyn_err("matched_moments: could not read '%s' (write products like y*y(-1) or y^2)" % fac, line)
            v, lag, pw = m.group(1), int(m.group(2) or 0), int(m.group(3) or 1)
            if v not in M.endo:
                _dyn_err("matched_moments: '%s' is not an endogenous variable" % v, line)
            if v not in M.varobs:
                _dyn_err("matched_moments: '%s' must be an observed variable (varobs)" % v, line)
            if lag > 0:
                _dyn_err('matched_moments: use lags, not leads (%s)' % fac, line)
            terms += [(v, lag)] * pw
        if len(terms) > 2:
            _dyn_err('matched_moments: only first and second moments are available at order 1 (%s)' % t, line)
        mm.append((terms, t.strip()))
    if not mm:
        _dyn_err('method_of_moments needs a matched_moments block')
    return mm

def _mom_parse_params(M):
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    items = []
    for t, line in M.estparams:
        parts = [x.strip() for x in t.split(',')]
        head = parts[0]
        m = re.match(r'^stderr\s+([A-Za-z_]\w*)$', head)
        if m:
            kind, name = 'stderr', m.group(1)
            if name not in M.exo:
                _dyn_err("stderr: '%s' is not an exogenous variable (measurement errors are not available in method_of_moments here)" % name, line)
        elif re.match(r'^corr\b', head):
            _dyn_err('estimating correlations of shocks is not supported in this simulator', line)
        else:
            kind, name = 'param', head
            if name not in M.params:
                _dyn_err("'%s' in estimated_params is not a parameter" % name, line)
        rest = [x for x in parts[1:]]
        if any(x.lower().endswith('_pdf') for x in rest):
            k = next(i for i, x in enumerate(rest) if x.lower().endswith('_pdf'))
            rest = rest[:k]
        num = lambda x, d: d if (x is None or x == '') else (np.inf if x.lower() in ('inf', '+inf') else (-np.inf if x.lower() == '-inf' else float(_dyn_num(x, pv, M, line))))
        g = lambda i: rest[i] if i < len(rest) else None
        cur = pv.get(name, 0.5) if kind == 'param' else 0.01
        init = num(g(0), cur)
        lb = num(g(1), 0.0 if kind == 'stderr' else -np.inf)
        ub = num(g(2), np.inf)
        items.append({'kind': kind, 'name': name, 'init': init, 'lb': lb, 'ub': ub})
    if not items:
        _dyn_err('method_of_moments needs an estimated_params block')
    return items

def _mom_model(M, P, Q, S, ys, mm, maxlag):
    from scipy.linalg import solve_discrete_lyapunov
    n = P.shape[0]
    Om = Q @ S @ Q.T
    G0 = solve_discrete_lyapunov(P, Om)
    G = [G0]
    Pk = np.eye(n)
    for k in range(1, maxlag + 1):
        Pk = P @ Pk
        G.append(Pk @ G0)
    out = []
    for terms, _ in mm:
        if len(terms) == 1:
            out.append(ys[M.dyn_endo.index(terms[0][0])])
        else:
            (a, la), (b, lb) = terms
            i, j = M.dyn_endo.index(a), M.dyn_endo.index(b)
            d = la - lb                       # E[a_{t+la} b_{t+lb}] = Cov(a_t, b_{t-d}) + means
            c = G[d][i, j] if d >= 0 else G[-d][j, i]
            out.append(c + ys[i] * ys[j])
    return np.array(out)

def _mom_data(M, Y, mm, maxlag):
    T = Y.shape[0]
    rows = range(maxlag, T)
    g = np.zeros((T - maxlag, len(mm)))
    for k, (terms, _) in enumerate(mm):
        col = np.ones(T - maxlag)
        for v, lag in terms:
            j = M.varobs.index(v)
            col = col * Y[maxlag + lag:T + lag, j]
        g[:, k] = col
    return g

def _mom_nw(g, lags):
    T = g.shape[0]
    u = g - g.mean(axis=0)
    S = u.T @ u / T
    for l in range(1, lags + 1):
        w = 1 - l / (lags + 1)
        Gl = u[l:].T @ u[:-l] / T
        S += w * (Gl + Gl.T)
    return S

def _dyn_mom(M, opts, line):
    from scipy.optimize import minimize
    from scipy import stats as _st
    import time as _time
    meth = str(opts.get('mom_method', 'GMM')).strip("'\"").upper()
    if meth != 'GMM':
        _dyn_err('mom_method=%s is not available in this simulator; use mom_method=GMM (analytic moments)' % meth, line)
    if int(float(opts.get('order', 1))) != 1:
        _dyn_err('method_of_moments: only order=1 is available in this simulator', line)
    if not M.varobs:
        _dyn_err('method_of_moments needs a varobs declaration', line)
    mm = _mom_parse_moments(M)
    items = _mom_parse_params(M)
    Y = _dyn_load_data(M, opts)
    if np.any(~np.isfinite(Y)):
        _dyn_err('method_of_moments: the data contain missing values', line)
    if int(float(opts.get('prefilter', 0))) == 1:
        Y = Y - Y.mean(axis=0)
    maxlag = max([-l for terms, _ in mm for _, l in terms] + [0])
    g = _mom_data(M, Y, mm, maxlag)
    T = g.shape[0]
    mdata = g.mean(axis=0)
    q, k = len(mm), len(items)
    if q < k:
        _dyn_err('method_of_moments: %d moments for %d parameters; give at least as many moments as parameters' % (q, k), line)
    nwlag = int(float(opts.get('bartlett_kernel_lag', 20)))
    _dyn_sigma(M)
    lik = _DynLik(M)
    base_p = np.array(_dyn_params_vector(M), dtype=float)
    pidx = {p: i for i, p in enumerate(M.params)}
    base_S = _dyn_sigma(M).copy()

    def unpack(theta):
        pv = base_p.copy()
        sd = np.sqrt(np.diag(base_S)).copy()
        with np.errstate(invalid='ignore', divide='ignore'):
            C = np.where(np.outer(sd, sd) > 0, base_S / np.outer(sd, sd), 0.0)
        np.fill_diagonal(C, 1.0)
        for it, v in zip(items, theta):
            if it['kind'] == 'param':
                pv[pidx[it['name']]] = v
            else:
                sd[M.exo.index(it['name'])] = v
        return pv, C * np.outer(sd, sd)

    def model_m(theta):
        pv, S = unpack(theta)
        sol = lik.solve(pv)
        if sol is None:
            return None
        ys, P, Q = sol
        try:
            m = _mom_model(M, P, Q, S, ys, mm, maxlag)
        except Exception:
            return None
        return m if np.all(np.isfinite(m)) else None

    def obj(theta, W):
        for it, v in zip(items, theta):
            if not (it['lb'] <= v <= it['ub']):
                return 1e10
        m = model_m(theta)
        if m is None:
            return 1e10
        d = mdata - m
        return float(d @ W @ d)

    bounds = [(None if not np.isfinite(it['lb']) else it['lb'], None if not np.isfinite(it['ub']) else it['ub']) for it in items]
    th0 = np.array([it['init'] for it in items], dtype=float)
    if model_m(th0) is None:
        _dyn_err('method_of_moments: the model has no stable solution at the initial values', line)
    t0 = _time.time()
    vg = np.var(g, axis=0)
    W1 = np.diag(1.0 / np.where(vg > 0, vg, 1.0))
    def run(W, start):
        best = None
        for meth_ in ('Nelder-Mead', 'L-BFGS-B'):
            kw = {'bounds': bounds} if meth_ == 'L-BFGS-B' else {'options': {'xatol': 1e-8, 'fatol': 1e-14, 'maxiter': 4000 * k, 'maxfev': 8000 * k}}
            r = minimize(obj, start if best is None else best.x, args=(W,), method=meth_, **kw)
            if best is None or r.fun <= best.fun:
                best = r
        return best
    r1 = run(W1, th0)
    S_hat = _mom_nw(g, nwlag)
    try:
        W2 = np.linalg.inv(S_hat)
    except np.linalg.LinAlgError:
        W2 = np.linalg.pinv(S_hat)
    r2 = run(W2, r1.x)
    theta = r2.x
    m_hat = model_m(theta)
    # Jacobian of model moments
    D = np.zeros((q, k))
    for j in range(k):
        h = 1e-6 * max(1.0, abs(theta[j]))
        tp, tm = theta.copy(), theta.copy()
        tp[j] += h; tm[j] -= h
        mp, mmn = model_m(tp), model_m(tm)
        if mp is None or mmn is None:
            mp = model_m(tp) if mp is not None else m_hat
            mmn = m_hat if mmn is None else mmn
            D[:, j] = (mp - mmn) / h
        else:
            D[:, j] = (mp - mmn) / (2 * h)
    with np.errstate(all='ignore'):
        V = np.linalg.pinv(D.T @ W2 @ D) / T
    se = np.sqrt(np.maximum(np.diag(V), 0))
    J = T * float((mdata - m_hat) @ W2 @ (mdata - m_hat))
    df = q - k
    pval = float(1 - _st.chi2.cdf(J, df)) if df > 0 else float('nan')
    _out('\nMETHOD OF MOMENTS (GMM, %d moments, %d parameters, T = %d, %.1f s)\n' % (q, k, T, _time.time() - t0))
    _out('Two steps: diagonal weighting, then the optimal weighting matrix (Newey-West, %d lags).\n\n' % nwlag)
    _out('%-16s %12s %12s %10s\n' % ('', 'Estimate', 's.d.', 't-stat'))
    for it, v, s_ in zip(items, theta, se):
        nm = it['name'] if it['kind'] == 'param' else 'stderr ' + it['name']
        _out('%-16s %12.4f %12.4f %10.4f\n' % (nm[:16], v, s_, v / s_ if s_ > 0 else float('nan')))
    _out('\n%-24s %12s %12s\n' % ('Moment', 'Data', 'Model'))
    for (terms, txt), a, b in zip(mm, mdata, m_hat):
        _out('%-24s %12.6f %12.6f\n' % (txt[:24], a, b))
    if df > 0:
        _out('\nHansen J test: J = %.4f, degrees of freedom %d, p-value %.4f\n\n' % (J, df, pval))
    else:
        _out('\nExactly identified: no J test.\n\n')
    est = MStruct({it['name']: float(v) for it, v in zip(items, theta) if it['kind'] == 'param'})
    ses = MStruct({it['name']: float(s_) for it, s_ in zip(items, se) if it['kind'] == 'param'})
    sh = MStruct({it['name']: float(v) for it, v in zip(items, theta) if it['kind'] == 'stderr'})
    shs = MStruct({it['name']: float(s_) for it, s_ in zip(items, se) if it['kind'] == 'stderr'})
    M.mom_res = MStruct({
        'mom_method': 'GMM', 'parameters': est, 'parameters_std': ses, 'shocks_std': sh, 'shocks_std_std': shs,
        'data_moments': _r(mdata.reshape(-1, 1)), 'model_moments': _r(m_hat.reshape(-1, 1)),
        'Variance_correction_factor': 1.0,
        'J_test': MStruct({'j_stat': J, 'degrees_freedom': float(df), 'p_val': pval}),
        'Sw': _r(W2), 'covariance': _r(V)})
    # estimated values become the calibration, as Dynare does
    for it, v in zip(items, theta):
        if it['kind'] == 'param':
            M.pvals[it['name']] = float(v)
        else:
            if not hasattr(M, 'sd_override'):
                M.sd_override = {}
            M.sd_override[M.exo.index(it['name'])] = float(v)
    for attr in ('ys', 'P', 'Q'):
        if hasattr(M, attr):
            try:
                delattr(M, attr)
            except AttributeError:
                pass
    M.P = None

_dyn_workspace_mom0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_mom0(M)
    r = getattr(M, 'mom_res', None)
    if r is not None:
        _BASE['oo_'].f['mom'] = r

_init_ns()
