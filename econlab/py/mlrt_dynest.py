
# =====================================================================================
# DYNARE-MINI: BAYESIAN ESTIMATION (varobs, estimated_params, estimation)
# Kalman filter likelihood of the first-order solution, posterior mode, Metropolis-Hastings
# =====================================================================================
def _ig1_spec(mu, sd):
    """inverse gamma type 1 (for standard deviations): (s, nu) from mean and std, as in Dynare"""
    from scipy.special import gammaln
    from scipy.optimize import brentq
    if not np.isfinite(sd):
        nu = 2.0
        return 2.0 * mu * mu / math.pi, nu
    def f(nu):
        s = 2.0 * mu * mu * math.exp(2 * (gammaln(nu / 2) - gammaln((nu - 1) / 2)))
        return s / (nu - 2) - mu * mu - sd * sd
    lo, hi = 2.0 + 1e-8, 2.0 + 1.0
    while f(hi) > 0 and hi < 1e7:
        hi *= 2
    nu = brentq(f, lo, hi, xtol=1e-12)
    s = 2.0 * mu * mu * math.exp(2 * (gammaln(nu / 2) - gammaln((nu - 1) / 2)))
    return s, nu

class _Prior(object):
    def __init__(self, shape, mean, std, p3, p4):
        self.shape, self.mean, self.std = shape, mean, std
        st = _sp_stats()
        if shape == 'normal':
            self.lb, self.ub = -np.inf, np.inf
            self.fr = st.norm(mean, std)
        elif shape == 'beta':
            a_, b_ = (0.0 if p3 is None else p3), (1.0 if p4 is None else p4)
            m, s_ = (mean - a_) / (b_ - a_), std / (b_ - a_)
            k = m * (1 - m) / (s_ * s_) - 1
            if k <= 0:
                raise MError('Dynare: the beta prior with mean %g and std %g is not possible.' % (mean, std))
            self.fr = st.beta(m * k, (1 - m) * k, loc=a_, scale=b_ - a_)
            self.lb, self.ub = a_, b_
        elif shape == 'gamma':
            a_ = 0.0 if p3 is None else p3
            m = mean - a_
            self.fr = st.gamma(m * m / (std * std), loc=a_, scale=std * std / m)
            self.lb, self.ub = a_, np.inf
        elif shape in ('inv_gamma', 'inv_gamma1'):
            s, nu = _ig1_spec(mean, std)
            self.s, self.nu = s, nu
            self.lb, self.ub = 0.0, np.inf
            self.fr = None
            self.std = std
        elif shape == 'inv_gamma2':
            alpha = 2.0 + mean * mean / (std * std) if np.isfinite(std) else 2.0
            self.fr = st.invgamma(alpha, scale=mean * (alpha - 1))
            self.lb, self.ub = 0.0, np.inf
        elif shape == 'uniform':
            if p3 is None or p4 is None:
                if mean is not None and std is not None and np.isfinite(std):
                    h = std * math.sqrt(3)
                    p3, p4 = mean - h, mean + h
                else:
                    raise MError('Dynare: uniform_pdf needs its bounds (… uniform_pdf, , , lower, upper;)')
            self.fr = st.uniform(p3, p4 - p3)
            self.lb, self.ub = p3, p4
            self.mean = (p3 + p4) / 2; self.std = (p4 - p3) / math.sqrt(12)
        else:
            raise MError("Dynare: prior shape '%s' is not supported in this simulator." % shape)
    def logpdf(self, x):
        if x < self.lb or x > self.ub:
            return -np.inf
        if self.shape in ('inv_gamma', 'inv_gamma1'):
            from scipy.special import gammaln
            if x <= 0:
                return -np.inf
            nu, s = self.nu, self.s
            return math.log(2) - gammaln(nu / 2) + (nu / 2) * math.log(s / 2) - (nu + 1) * math.log(x) - s / (2 * x * x)
        v = self.fr.logpdf(x)
        return float(v) if np.isfinite(v) else -np.inf
    def pdf_grid(self, lo, hi, n=200):
        xs = np.linspace(lo, hi, n)
        return xs, np.array([math.exp(self.logpdf(x)) if np.isfinite(self.logpdf(x)) else 0.0 for x in xs])
    def short(self):
        return {'normal': 'norm', 'beta': 'beta', 'gamma': 'gamm', 'inv_gamma': 'invg', 'inv_gamma1': 'invg', 'inv_gamma2': 'invg2', 'uniform': 'unif'}[self.shape]

def _dyn_parse_estparams(M):
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    items = []
    for t, line in M.estparams:
        parts = [x.strip() for x in t.split(',')]
        kind = 'param'
        head = parts[0]
        m = re.match(r'^stderr\s+([A-Za-z_]\w*)$', head)
        if m:
            kind, name = 'stderr', m.group(1)
            if name not in M.exo:
                if name in M.endo:
                    kind = 'meas'
                else:
                    _dyn_err("stderr: '%s' is not an exogenous variable" % name, line)
        elif re.match(r'^corr\b', head):
            _dyn_err('estimating correlations of shocks is not supported in this simulator', line)
        else:
            name = head
            if name not in M.params:
                _dyn_err("'%s' in estimated_params is not a parameter" % name, line)
        rest = parts[1:]
        k = next((i for i, x in enumerate(rest) if x.lower().endswith('_pdf')), None)
        if k is None:
            _dyn_err('maximum likelihood estimation (no prior) is not supported in this simulator; give a prior such as beta_pdf', line)
        num = lambda x: None if x == '' else (np.inf if x.lower() in ('inf', '+inf') else (-np.inf if x.lower() == '-inf' else _dyn_num(x, pv, M, line)))
        pre = [num(x) for x in rest[:k]]
        shape = rest[k].lower()[:-4]
        post = [num(x) for x in rest[k + 1:]] + [None] * 4
        mean, std, p3, p4 = post[0], post[1], post[2], post[3]
        pr = _Prior(shape, mean, std, p3, p4)
        init = pre[0] if len(pre) >= 1 and pre[0] is not None else (pr.mean if pr.mean is not None else 0.5)
        lb = pre[1] if len(pre) >= 3 and pre[1] is not None else pr.lb
        ub = pre[2] if len(pre) >= 3 and pre[2] is not None else pr.ub
        items.append({'kind': kind, 'name': name, 'prior': pr, 'init': float(init), 'lb': float(lb), 'ub': float(ub)})
    if not items:
        _dyn_err('estimation needs an estimated_params block')
    return items

def _dyn_load_data(M, opts):
    fname = opts.get('datafile')
    if fname is None:
        _dyn_err("estimation needs the datafile option, e.g. estimation(datafile='data.csv');")
    fname = fname.strip().strip("'\"")
    cand = [fname] if '.' in fname else [fname + '.csv', fname + '.mat', fname + '.txt', fname + '.xlsx']
    data = None
    for f in cand:
        if f in _FS or f.split('/')[-1] in _FS:
            if f.lower().endswith('.mat'):
                import io
                from scipy.io import loadmat
                mat = loadmat(io.BytesIO(_FS[f.split('/')[-1]]))
                data = {k: np.asarray(v, dtype=float).ravel() for k, v in mat.items() if not k.startswith('__')}
            else:
                T = _BI['readtable'](f)
                data = {}
                for nm, c in zip(T.names, T.cols):
                    if type(c) is np.ndarray:
                        data[nm] = c.astype(float).ravel()
            break
    if data is None:
        _dyn_err("could not find the data file '%s' in the Current Folder (CSV or .xlsx with a header row, or .mat)" % fname)
    missing = [v for v in M.varobs if v not in data]
    if missing:
        _dyn_err('the data file has no column for %s' % ', '.join(missing))
    Y = np.column_stack([data[v] for v in M.varobs])
    first = int(float(opts.get('first_obs', 1)))
    Y = Y[first - 1:]
    if 'nobs' in opts:
        Y = Y[:int(float(opts['nobs']))]
    return Y

def _qz_solve(fp, f0, fm, fe):
    from scipy.linalg import ordqz
    n = fp.shape[0]
    I, Z0 = np.eye(n), np.zeros((n, n))
    A = np.block([[I, Z0], [Z0, fp]])
    B = np.block([[Z0, I], [-fm, -f0]])
    try:
        AA, BB, alpha, beta, Q, Z = ordqz(B, A, sort=lambda a, b: np.abs(a) <= np.abs(b) * (1 + 1e-6), output='complex')
    except Exception:
        return None, None, 'qz'
    with np.errstate(divide='ignore', invalid='ignore'):
        lam = np.where(np.abs(beta) > 1e-12 * np.maximum(1, np.abs(alpha)), alpha / np.where(beta == 0, 1, beta), np.inf)
    ns = int(np.sum(np.abs(lam) <= 1 + 1e-6))
    if ns != n:
        return None, None, 'bk'
    Z11 = Z[:n, :n]
    if np.linalg.cond(Z11) > 1e12:
        return None, None, 'rank'
    P = np.real(Z[n:, :n] @ np.linalg.inv(Z11))
    G = fp @ P + f0
    try:
        Qm = -np.linalg.solve(G, fe)
    except np.linalg.LinAlgError:
        return None, None, 'rank'
    return P, np.real(Qm), 'ok'

class _DynLik(object):
    """compiled model pieces for fast likelihood evaluation"""
    def __init__(self, M):
        sp = _sy()
        self.M = M
        n = len(M.dyn_endo)
        sub = {}
        for i in range(n):
            sub[M.sym_p[i]] = M.sym_0[i]
            sub[M.sym_m[i]] = M.sym_0[i]
        for e in M.sym_e:
            sub[e] = 0
        Fm = sp.Matrix(M.res)
        args = list(M.sym_par) + list(M.sym_0)
        self.jac = []
        for syms in (M.sym_p, M.sym_0, M.sym_m, M.sym_e):
            if syms:
                J = Fm.jacobian(syms).xreplace(sub)
                self.jac.append(sp.lambdify([args], J, modules='numpy'))
            else:
                self.jac.append(None)
        self.static = sp.lambdify([args], sp.Matrix([e.xreplace(sub) for e in M.res]), modules='numpy')
        self.static_jac = sp.lambdify([args], sp.Matrix([e.xreplace(sub) for e in M.res]).jacobian(M.sym_0), modules='numpy')
        self.ss_fns = None
        if M.ssmodel is not None:
            vals = {sp.Symbol(p): sp.Symbol(p) for p in M.params}
            env = {}
            exprs = []
            for lhs, ex in M.ssmodel:
                e = _dyn_expr(ex, M)
                e = e.xreplace({sp.Symbol(k): v for k, v in env.items()})
                for i, xname in enumerate(M.exo):
                    e = e.xreplace({sp.Symbol(xname): 0})
                env[lhs] = e
            outs = [env.get(v, sp.Integer(0)) for v in M.endo]
            self.ss_fns = sp.lambdify([list(M.sym_par)], outs, modules='numpy')
        self.ys_last = M.ys.copy() if hasattr(M, 'ys') else np.zeros(n)
        self.n = n
    def steady(self, pvec):
        M = self.M
        n = self.n
        if self.ss_fns is not None:
            with np.errstate(all='ignore'):
                vals = np.asarray(self.ss_fns(list(pvec)), dtype=float).ravel()
            ys = np.zeros(n)
            ys[:len(M.endo)] = vals
            ys = _dyn_fill_aux(M, ys)
            return ys if np.all(np.isfinite(ys)) else None
        from scipy.optimize import root
        f = lambda y: np.asarray(self.static(list(pvec) + list(y)), dtype=float).ravel()
        jf = lambda y: np.asarray(self.static_jac(list(pvec) + list(y)), dtype=float)
        with np.errstate(all='ignore'):
            r0 = f(self.ys_last)
        if np.all(np.isfinite(r0)) and np.max(np.abs(r0)) < 1e-10:
            return self.ys_last.copy()
        with np.errstate(all='ignore'):
            sol = root(f, self.ys_last, jac=jf, method='hybr', options={'xtol': 1e-12})
            r = f(sol.x)
        if not np.all(np.isfinite(r)) or np.max(np.abs(r)) > 1e-8:
            return None
        self.ys_last = sol.x
        return sol.x
    def solve(self, pvec):
        ys = self.steady(pvec)
        if ys is None:
            return None
        a = list(pvec) + list(ys)
        with np.errstate(all='ignore'):
            mats = [np.asarray(j(a), dtype=float).reshape(self.n, -1) if j is not None else np.zeros((self.n, 0)) for j in self.jac]
        if not all(np.all(np.isfinite(m)) for m in mats):
            return None
        P, Q, st = _qz_solve(*mats)
        if st != 'ok':
            return None
        return ys, P, Q

def _kalman_loglik(P, Q, S, ys, obs_idx, Y, presample=0, prefilter=False, Hm=None):
    from scipy.linalg import solve_discrete_lyapunov
    n = P.shape[0]
    QSQ = Q @ S @ Q.T
    try:
        V = solve_discrete_lyapunov(P, QSQ)
    except Exception:
        return -np.inf
    if not np.all(np.isfinite(V)):
        return -np.inf
    V = (V + V.T) / 2
    a = np.zeros(n)
    Pt = V
    mu = np.zeros(len(obs_idx)) if prefilter else ys[obs_idx]
    ll = 0.0
    oi = np.array(obs_idx)
    nobs = len(obs_idx)
    Tn = Y.shape[0]
    t = 0
    steady = False
    while t < Tn:
        y = Y[t]
        ok = ~np.isnan(y)
        if steady and ok.all():
            # steady-state Kalman filter: F and K no longer change
            v = y - mu - a[oi]
            z = Linv @ v
            if t >= presample:
                ll += const_ss - 0.5 * (z @ z)
            a = PK_a @ a + PK_v @ v
            t += 1
            continue
        steady = False
        if np.any(ok):
            idx = oi[ok]
            v = y[ok] - mu[ok] - a[idx]
            F = Pt[np.ix_(idx, idx)]
            if Hm is not None:
                F = F + np.diag(Hm[ok] ** 2)
            try:
                L = np.linalg.cholesky(F)
            except np.linalg.LinAlgError:
                return -np.inf
            z = np.linalg.solve(L, v)
            if t >= presample:
                ll += -0.5 * (len(v) * math.log(2 * math.pi) + 2 * np.sum(np.log(np.diag(L))) + z @ z)
            K = np.linalg.solve(F, Pt[idx, :]).T
            a = a + K @ v
            Pnew = Pt - K @ Pt[idx, :]
        else:
            Pnew = Pt
            K = None
        a = P @ a
        Pnext = P @ Pnew @ P.T + QSQ
        if ok.all() and K is not None and np.max(np.abs(Pnext - Pt)) < 1e-11 * max(1.0, np.max(np.abs(Pt))):
            steady = True
            Fs = Pnext[np.ix_(oi, oi)]
            if Hm is not None:
                Fs = Fs + np.diag(Hm ** 2)
            Ls = np.linalg.cholesky(Fs)
            Linv = np.linalg.inv(Ls)
            const_ss = -0.5 * (nobs * math.log(2 * math.pi) + 2 * np.sum(np.log(np.diag(Ls))))
            Ks = np.linalg.solve(Fs, Pnext[oi, :]).T
            Sel = np.zeros((nobs, n)); Sel[np.arange(nobs), oi] = 1.0
            PK_a = P
            PK_v = P @ Ks
        Pt = Pnext
        t += 1
    return ll

def _hpd(draws, p=0.9):
    x = np.sort(draws)
    n = len(x)
    k = int(math.floor(p * n))
    if k < 1 or n < 2:
        return x[0], x[-1]
    widths = x[k:] - x[:n - k]
    i = int(np.argmin(widths))
    return x[i], x[i + k]

def _dyn_estimation(M, opts, varlist, line):
    from scipy.optimize import minimize
    import time as _time
    if not M.varobs:
        _dyn_err('estimation needs a varobs declaration', line)
    if getattr(M, 'exo_lead', False):
        _dyn_err('models with leads of exogenous variables cannot be estimated')
    items = _dyn_parse_estparams(M)
    _dyn_sigma(M)
    nme = len(set(getattr(M, 'meas_err', {}).keys()) | {it['name'] for it in items if it['kind'] == 'meas'})
    if len(M.varobs) > len(M.exo) + nme:
        _dyn_err('there are %d observed variables but only %d shocks (stochastic singularity). Observe at most as many variables as there are shocks.' % (len(M.varobs), len(M.exo)), line)
    Y = _dyn_load_data(M, opts)
    prefilter = int(float(opts.get('prefilter', 0))) == 1
    if prefilter:
        Y = Y - np.nanmean(Y, axis=0)
    presample = int(float(opts.get('presample', 0)))
    if 'loglinear' in opts:
        _dyn_err('the loglinear option is not supported in this simulator; write the model in logs instead', line)
    if int(float(opts.get('order', 1))) != 1:
        _dyn_err('only order=1 estimation is available in this simulator', line)
    mh_replic = int(float(opts.get('mh_replic', 20000)))
    mh_nblocks = int(float(opts.get('mh_nblocks', 2)))
    mh_jscale = float(opts.get('mh_jscale', 0.2))
    mh_drop = float(opts.get('mh_drop', 0.5))
    mode_compute = int(float(opts.get('mode_compute', 4)))
    conf = float(opts.get('mh_conf_sig', opts.get('conf_sig', 0.9)))
    nograph = 'nograph' in opts or 'nodisplay' in opts
    if mh_replic * mh_nblocks > 60000:
        _warn('Dynare-mini runs in the browser: %d Metropolis draws may take several minutes. Consider mh_replic=5000.' % (mh_replic * mh_nblocks))
    lik = _DynLik(M)
    obs_idx = [M.dyn_endo.index(v) for v in M.varobs]
    base_p = np.array(_dyn_params_vector(M), dtype=float)
    pidx = {p: i for i, p in enumerate(M.params)}
    base_S = _dyn_sigma(M).copy()
    me = getattr(M, 'meas_err', {})
    for it in items:
        if it['kind'] == 'meas' and it['name'] not in M.varobs:
            _dyn_err("measurement error on '%s', which is not in varobs" % it['name'], line)
    base_H = np.array([float(me.get(v, 0.0)) for v in M.varobs])
    k = len(items)

    def unpack(theta):
        pv = base_p.copy()
        sds = {}
        for it, v in zip(items, theta):
            if it['kind'] == 'param':
                pv[pidx[it['name']]] = v
            elif it['kind'] == 'stderr':
                sds[M.exo.index(it['name'])] = v
        old = np.sqrt(np.diag(base_S))
        with np.errstate(invalid='ignore', divide='ignore'):
            C = np.where(np.outer(old, old) > 0, base_S / np.outer(old, old), 0.0)
        np.fill_diagonal(C, 1.0)
        sd = old.copy()
        for i, v in sds.items():
            sd[i] = v
        Hm = base_H.copy()
        for it, v in zip(items, theta):
            if it['kind'] == 'meas':
                Hm[M.varobs.index(it['name'])] = v
        unpack.H = Hm if np.any(Hm != 0) else None
        return pv, C * np.outer(sd, sd)

    def logprior(theta):
        lp = 0.0
        for it, v in zip(items, theta):
            if v < it['lb'] or v > it['ub']:
                return -np.inf
            lp += it['prior'].logpdf(v)
        return lp

    def logpost(theta):
        lp = logprior(theta)
        if not np.isfinite(lp):
            return -np.inf, -np.inf
        pv, S = unpack(theta)
        sol = lik.solve(pv)
        if sol is None:
            return -np.inf, -np.inf
        ys, P, Q = sol
        ll = _kalman_loglik(P, Q, S, ys, obs_idx, Y, presample, prefilter, unpack.H)
        if not np.isfinite(ll):
            return -np.inf, -np.inf
        return ll + lp, ll

    theta0 = np.array([it['init'] for it in items])
    lp0, _ = logpost(theta0)
    if not np.isfinite(lp0):
        _dyn_err('the log posterior is not finite at the initial values (check the steady state, the Blanchard-Kahn conditions and the priors).', line)
    t0 = _time.time()
    _out('\nEstimation: %d parameter(s), %d observation(s) of %s.\n' % (k, Y.shape[0], ', '.join(M.varobs)))
    if mode_compute != 0:
        _out('Computing the posterior mode...\n')
        bounds = [(it['lb'] if np.isfinite(it['lb']) else None, it['ub'] if np.isfinite(it['ub']) else None) for it in items]
        # keep away from the edges of the support
        bounds = [((b[0] + 1e-8 * max(1, abs(b[0]))) if b[0] is not None else None, (b[1] - 1e-8 * max(1, abs(b[1]))) if b[1] is not None else None) for b in bounds]
        f = lambda th: (lambda v: -v if np.isfinite(v) else 1e12)(logpost(th)[0])
        best = minimize(f, theta0, method='L-BFGS-B', bounds=bounds, options={'maxiter': 2000, 'ftol': 1e-12, 'gtol': 1e-7})
        r2 = minimize(f, best.x, method='Nelder-Mead', options={'maxiter': 4000 * k, 'xatol': 1e-8, 'fatol': 1e-10})
        if r2.fun < best.fun and all((b[0] is None or v >= b[0]) and (b[1] is None or v <= b[1]) for v, b in zip(r2.x, bounds)):
            best = r2
        mode = best.x
    else:
        mode = theta0
    lpm, llm = logpost(mode)
    # Hessian of minus the log posterior at the mode
    H = np.zeros((k, k))
    h = np.maximum(np.abs(mode), 1e-2) * 1e-4
    fm = lambda th: -logpost(th)[0]
    f0 = -lpm
    for i in range(k):
        for j in range(i, k):
            ei = np.zeros(k); ej = np.zeros(k)
            ei[i] = h[i]; ej[j] = h[j]
            if i == j:
                v = (fm(mode + ei) - 2 * f0 + fm(mode - ei)) / (h[i] ** 2)
            else:
                v = (fm(mode + ei + ej) - fm(mode + ei - ej) - fm(mode - ei + ej) + fm(mode - ei - ej)) / (4 * h[i] * h[j])
            H[i, j] = H[j, i] = v
    try:
        cov = np.linalg.inv(H)
        if not np.all(np.isfinite(cov)) or np.any(np.diag(cov) <= 0):
            raise np.linalg.LinAlgError
    except np.linalg.LinAlgError:
        _warn('The Hessian at the posterior mode is not positive definite; using the prior variances for the proposal.')
        cov = np.diag([max(it['prior'].std if np.isfinite(it['prior'].std or np.inf) else 0.1, 1e-6) ** 2 * 0.01 for it in items])
    w, V = np.linalg.eigh((cov + cov.T) / 2)
    cov = V @ np.diag(np.maximum(w, 1e-14)) @ V.T
    sd_mode = np.sqrt(np.diag(cov))
    laplace = lpm + 0.5 * k * math.log(2 * math.pi) + 0.5 * np.linalg.slogdet(cov)[1]
    # print mode results
    def table(title, rows, header, fmt):
        out = [title, header]
        out += rows
        return '\n'.join(out) + '\n\n'
    def pstd(it):
        s_ = it['prior'].std
        return 'Inf' if s_ is None or not np.isfinite(s_) else '%.4f' % s_
    def pmean(it):
        m_ = it['prior'].mean
        return '%.3f' % m_ if m_ is not None else 'NaN'
    lines = ['', 'RESULTS FROM POSTERIOR ESTIMATION']
    for kind, title in (('param', 'parameters'), ('stderr', 'standard deviation of shocks'), ('meas', 'standard deviation of measurement errors')):
        rows = []
        for i, it in enumerate(items):
            if it['kind'] != kind:
                continue
            rows.append('%-12s %10s %10.4f %9.4f %9.4f %6s %8s' % (it['name'], pmean(it), mode[i], sd_mode[i], mode[i] / sd_mode[i], it['prior'].short(), pstd(it)))
        if rows:
            lines.append(title)
            lines.append('%-12s %10s %10s %9s %9s %6s %8s' % ('', 'prior mean', 'mode', 's.d.', 't-stat', 'prior', 'pstdev'))
            lines += rows + ['']
    lines.append('Final value of minus the log posterior (or likelihood): %.6f' % (-lpm))
    lines.append('Log data density [Laplace approximation] is %.6f.' % laplace)
    _out('\n'.join(lines) + '\n\n')
    names_by_kind = lambda kind: [(i, it) for i, it in enumerate(items) if it['kind'] == kind]
    def mkstruct(vals):
        d = {'parameters': MStruct({it['name']: float(vals[i]) for i, it in names_by_kind('param')}),
             'shocks_std': MStruct({it['name']: float(vals[i]) for i, it in names_by_kind('stderr')})}
        if names_by_kind('meas'):
            d['measurement_errors_std'] = MStruct({it['name']: float(vals[i]) for i, it in names_by_kind('meas')})
        return MStruct(d)
    res = {'posterior_mode': mkstruct(mode), 'posterior_std_at_mode': mkstruct(sd_mode),
           'MarginalDensity': {'LaplaceApproximation': float(laplace)}}
    final = mode
    # Metropolis-Hastings
    if mh_replic > 0:
        L = np.linalg.cholesky(cov) * mh_jscale
        chains = []
        acc_rates = []
        lps_all = []
        for b in range(mh_nblocks):
            th = mode + (L @ _R.rs.standard_normal(k) * 2 if mh_nblocks > 1 else 0)
            lp_cur, _ = logpost(th)
            tries = 0
            while not np.isfinite(lp_cur) and tries < 100:
                th = mode + L @ _R.rs.standard_normal(k)
                lp_cur, _ = logpost(th); tries += 1
            if not np.isfinite(lp_cur):
                th, lp_cur = mode.copy(), lpm
            draws = np.zeros((mh_replic, k))
            lps = np.zeros(mh_replic)
            acc = 0
            tb = _time.time()
            for it_ in range(mh_replic):
                prop = th + L @ _R.rs.standard_normal(k)
                lp_new, _ = logpost(prop)
                if np.isfinite(lp_new) and math.log(_R.rs.random_sample()) < lp_new - lp_cur:
                    th, lp_cur = prop, lp_new
                    acc += 1
                draws[it_] = th
                lps[it_] = lp_cur
            chains.append(draws); lps_all.append(lps)
            acc_rates.append(acc / mh_replic)
            _out('MH: block %d of %d, acceptance rate %.2f%% (%.1f s)\n' % (b + 1, mh_nblocks, 100 * acc / mh_replic, _time.time() - tb))
        drop = int(mh_drop * mh_replic)
        D = np.vstack([c[drop:] for c in chains])
        LP = np.concatenate([l[drop:] for l in lps_all])
        pmean_ = D.mean(axis=0)
        psd = D.std(axis=0, ddof=1) if D.shape[0] > 1 else np.zeros(k)
        hpd = [_hpd(D[:, i], conf) for i in range(k)]
        # modified harmonic mean (Geweke 1999)
        mhm = np.nan
        try:
            Sig = np.cov(D.T).reshape(k, k)
            Si = np.linalg.inv(Sig)
            ldet = np.linalg.slogdet(Sig)[1]
            dev = D - pmean_
            q = np.einsum('ij,jk,ik->i', dev, Si, dev)
            vals = []
            from scipy.stats import chi2 as _chi2
            for p_ in np.arange(0.1, 1.0, 0.1):
                crit = _chi2.ppf(p_, k)
                inside = q <= crit
                lf = -math.log(p_) - 0.5 * k * math.log(2 * math.pi) - 0.5 * ldet - 0.5 * q
                tmp = np.where(inside, lf - LP, -np.inf)
                mx = np.max(tmp)
                vals.append(-(mx + math.log(np.mean(np.exp(tmp - mx)))))
            mhm = float(np.mean(vals))
        except Exception:
            pass
        lines = ['', 'ESTIMATION RESULTS', '', 'Log data density is %.6f.' % mhm, '']
        for kind, title in (('param', 'parameters'), ('stderr', 'standard deviation of shocks'), ('meas', 'standard deviation of measurement errors')):
            rows = []
            for i, it in enumerate(items):
                if it['kind'] != kind:
                    continue
                rows.append('%-12s %10s %10.4f %10.4f %8.4f %6s %8s' % (it['name'], pmean(it), pmean_[i], hpd[i][0], hpd[i][1], it['prior'].short(), pstd(it)))
            if rows:
                lines.append(title)
                lines.append('%-12s %10s %10s %19s %6s %8s' % ('', 'prior mean', 'post. mean', '%d%% HPD interval' % round(conf * 100), 'prior', 'pstdev'))
                lines += rows + ['']
        _out('\n'.join(lines) + '\n')
        res['posterior_mean'] = mkstruct(pmean_)
        res['posterior_std'] = mkstruct(psd)
        res['posterior_hpdinf'] = mkstruct([h_[0] for h_ in hpd])
        res['posterior_hpdsup'] = mkstruct([h_[1] for h_ in hpd])
        res['MarginalDensity']['ModifiedHarmonicMean'] = mhm
        res['posterior_draws'] = _r(D)
        res['mh_acceptance_rate'] = _r(np.array(acc_rates).reshape(1, -1))
        final = pmean_
        if not nograph:
            nr, nc = _pltorg(k)
            per = nr * nc
            for start in range(0, k, per):
                chunk = list(range(start, min(k, start + per)))
                nr, nc = _pltorg(len(chunk))
                _BI['figure']('Name', 'Priors and posteriors', nargout=0)
                for j, i in enumerate(chunk):
                    _BI['subplot'](float(nr), float(nc), float(j + 1), nargout=0)
                    x = D[:, i]
                    bw = 1.06 * np.std(x) * len(x) ** (-0.2) if np.std(x) > 0 else 1e-3
                    lo = min(x.min(), mode[i]) - 3 * bw
                    hi = max(x.max(), mode[i]) + 3 * bw
                    pr = items[i]['prior']
                    lo_p, hi_p = lo, hi
                    xs, pp = pr.pdf_grid(max(lo_p, pr.lb if np.isfinite(pr.lb) else lo_p), min(hi_p, pr.ub if np.isfinite(pr.ub) else hi_p))
                    grid = np.linspace(lo, hi, 200)
                    kde = np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(axis=1) / (len(x) * bw * math.sqrt(2 * math.pi))
                    _BI['plot'](xs.reshape(1, -1), pp.reshape(1, -1), '-', 'Color', np.array([[0.5, 0.5, 0.5]]), 'LineWidth', 1.5, nargout=0)
                    _BI['hold']('on', nargout=0)
                    _BI['plot'](grid.reshape(1, -1), kde.reshape(1, -1), '-k', 'LineWidth', 1.5, nargout=0)
                    top = max(float(np.max(kde)), float(np.max(pp)) if pp.size else 0.0)
                    _BI['plot'](np.array([[mode[i], mode[i]]]), np.array([[0.0, top]]), '--', 'Color', np.array([[0.0, 0.6, 0.0]]), 'LineWidth', 1.0, nargout=0)
                    _BI['hold']('off', nargout=0)
                    _BI['title']((items[i]['name'] if items[i]['kind'] == 'param' else 'SE_' + items[i]['name']).replace('_', '\\_'), nargout=0)
    # set parameters to the posterior mean (MH) or mode, like Dynare
    for it, v in zip(items, final):
        if it['kind'] == 'param':
            M.pvals[it['name']] = float(v)
        elif it['kind'] == 'meas':
            M.meas_err = getattr(M, 'meas_err', {}); M.meas_err[it['name']] = float(v)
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
    res['MarginalDensity'] = MStruct(res['MarginalDensity'])
    M.est_results = res
    _out('Estimation done in %.1f s.\n\n' % (_time.time() - t0))

_dyn_workspace_est0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_est0(M)
    res = getattr(M, 'est_results', None)
    if res:
        oo = _BASE['oo_']
        for k_, v in res.items():
            oo.f[k_] = v

_init_ns()
