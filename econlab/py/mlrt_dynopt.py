
# =====================================================================================
# DYNARE-MINI: OPTIMAL POLICY (ramsey_model / ramsey_policy, discretionary_policy, osr),
# conditional variance decomposition, forecast
# =====================================================================================
def _dyn_cmd_text(cmd):
    opts, rest = cmd[1], cmd[2]
    if isinstance(opts, str) and opts:
        return ('(' + opts + ')' + rest).strip()
    return (rest or '').strip()

def _dyn_raw_res(M):
    sp = _sy()
    loc = []
    for n, e in M.locals:
        ex = _dyn_expr(e, M)
        ex = ex.subs([(sp.Symbol(a), b) for a, b in reversed(loc)])
        loc.append((n, ex))
    res = []
    for text, line in M.eqs:
        if re.search(r'(?<![<>=~!])=(?!=)', text):
            lhs, rhs = re.split(r'(?<![<>=~!])=(?!=)', text, maxsplit=1)
            ex = _dyn_expr(lhs, M, line) - _dyn_expr(rhs, M, line)
        else:
            ex = _dyn_expr(text, M, line)
        for a, b in reversed(loc):
            ex = ex.subs(sp.Symbol(a), b)
        res.append(ex)
    return res, loc

def _dyn_symoff(sym, names):
    m = re.match(r'^(.*)__([pm])(\d+)$', str(sym))
    if m and m.group(1) in names:
        return m.group(1), int(m.group(3)) * (1 if m.group(2) == 'p' else -1)
    if str(sym) in names:
        return str(sym), 0
    return None, None

def _dyn_shift(expr, s, endo, exo):
    sp = _sy()
    if s == 0:
        return expr
    rep = {}
    for sym in expr.free_symbols:
        b, o = _dyn_symoff(sym, endo)
        if b is not None:
            rep[sym] = sp.Symbol(_dyn_symname(b, o + s))
            continue
        b, o = _dyn_symoff(sym, exo)
        if b is not None:
            rep[sym] = sp.Integer(0) if o + s > 0 else sp.Symbol(_dyn_symname(b, o + s))
    return expr.xreplace(rep)

def _dyn_policy_prepare(M):
    """Rewrite the model for ramsey_model / ramsey_policy (Lagrangian first-order conditions) and allow
    fewer equations than variables for discretionary_policy."""
    kinds = [c[0] for c in M.commands]
    M.planner = None
    for c in M.commands:
        if c[0] == 'planner_objective':
            M.planner = (_dyn_cmd_text(c), c[3])
    if 'discretionary_policy' in kinds:
        if M.planner is None:
            _dyn_err('discretionary_policy needs a planner_objective (a quadratic loss)')
        M.fewer_eqs_ok = True
        return
    if not ('ramsey_model' in kinds or 'ramsey_policy' in kinds):
        if 'osr' in kinds:
            return
        return
    if M.planner is None:
        _dyn_err('ramsey_model / ramsey_policy need a planner_objective')
    sp = _sy()
    ropts = {}
    for c in M.commands:
        if c[0] in ('ramsey_model', 'ramsey_policy'):
            ropts = _dyn_opts(c[1])
            break
    beta_txt = ropts.get('planner_discount', '1')
    res, loc = _dyn_raw_res(M)
    m = len(res)
    n = len(M.endo)
    if m >= n:
        _dyn_err('with ramsey_model the model must have fewer equations than endogenous variables (one less per policy instrument); found %d equations for %d variables' % (m, n))
    if 'instruments' in ropts:
        for v in _dyn_names(ropts['instruments'].strip('()')):
            if v not in M.endo:
                _dyn_err("instrument '%s' is not an endogenous variable" % v)
    U = _dyn_expr(M.planner[0], M, M.planner[1])
    for a, b in reversed(loc):
        U = U.subs(sp.Symbol(a), b)
    beta = _dyn_expr(beta_txt, M)
    mults = ['MULT_%d' % (i + 1) for i in range(m)]
    endo_all = list(M.endo) + mults
    exo = list(M.exo)
    lag_terms = [U] + [sp.Symbol(mults[i]) * res[i] for i in range(m)]
    focs = []
    for v in M.endo:
        tot = sp.Integer(0)
        for g in lag_terms:
            for sym in g.free_symbols:
                b, d = _dyn_symoff(sym, [v])
                if b is None:
                    continue
                dg = sp.diff(g, sym)
                tot += beta ** (-d) * _dyn_shift(dg, -d, endo_all, exo)
        focs.append(tot)
    M.ramsey = {'U': U, 'beta': beta, 'mults': mults, 'norig': n, 'neq': m, 'ss_guess_model': M.ssmodel}
    M.ssmodel = None
    eqs = [(e, ln) for e, ln in M.eqs]
    M.locals = []
    M.eqs = [(str(r) + ' = 0', ln) for r, (_, ln) in zip(res, eqs)] + [(str(f) + ' = 0', None) for f in focs]
    M.endo = list(M.endo) + mults

def _dyn_ramsey_steady(M):
    sp = _sy()
    R = M.ramsey
    n = len(M.dyn_endo)
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    ys = np.zeros(n)
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    vals = dict(pv)
    for v, ex in M.initval:
        if v in idx:
            vals[v] = _dyn_num(ex, vals, M)
            ys[idx[v]] = vals[v]
    if R['ss_guess_model'] is not None:
        vv = dict(vals)
        for e in M.exo:
            vv[e] = 0.0
        for lhs, ex in R['ss_guess_model']:
            try:
                vv[lhs] = _dyn_num(ex, vv, M)
            except MError:
                pass
            if lhs in idx:
                ys[idx[lhs]] = vv[lhs]
    ys = _dyn_fill_aux(M, ys)
    # multipliers: least squares of the static first-order conditions at the guess
    static = _dyn_static(M)
    pars = {sp.Symbol(k): v for k, v in pv.items()}
    f = sp.lambdify([M.sym_0], [e.xreplace(pars) for e in static], modules='numpy')
    mi = [idx[mm] for mm in R['mults']]
    def r_of(mu):
        y = ys.copy(); y[mi] = mu
        return np.asarray(f(list(y)), dtype=float)
    with np.errstate(all='ignore'):
        r0 = r_of(np.zeros(len(mi)))
        J = np.column_stack([r_of(np.eye(len(mi))[k]) - r0 for k in range(len(mi))])
        if np.all(np.isfinite(J)) and np.all(np.isfinite(r0)):
            mu = np.linalg.lstsq(J, -r0, rcond=None)[0]
            ys[mi] = mu
    return _dyn_steady(M, guess=ys)

def _dyn_planner_value(M):
    sp = _sy()
    R = M.ramsey
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    sub = {}
    for i, v in enumerate(M.dyn_endo):
        for s_ in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            sub[s_] = M.ys[i]
    for e in M.sym_e:
        sub[e] = 0.0
    u = float(sp.N(R['U'].xreplace(pv).xreplace(sub)))
    b = float(sp.N(sp.sympify(R['beta']).xreplace(pv)))
    return u / (1 - b) if b < 1 else np.nan

def _dyn_discretion(M, opts, line):
    sp = _sy()
    if not M.linear:
        _dyn_err('discretionary_policy requires a linear model: declare model(linear);', line)
    n = len(M.dyn_endo)
    M.ys = np.zeros(n)
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    fp, f0, fm, fe = _dyn_jacobians(M)
    m = fp.shape[0]
    if m >= n:
        _dyn_err('discretionary_policy: the model must have one equation less per policy instrument (found %d equations for %d variables)' % (m, n), line)
    L = _dyn_expr(M.planner[0], M, M.planner[1]).xreplace(pv)
    bad = [s_ for s_ in L.free_symbols if s_ not in M.sym_0]
    if bad:
        _dyn_err('discretionary_policy: the loss may only use current-period variables (found %s)' % ', '.join(str(b) for b in bad), line)
    Hs = sp.hessian(L, M.sym_0)
    W = np.asarray(sp.lambdify([M.sym_0], Hs, modules='numpy')([0.0] * n), dtype=float) / 2
    beta = float(sp.N(_dyn_expr(opts.get('planner_discount', '1'), M).xreplace(pv)))
    H = np.zeros((n, n)); P = np.zeros((n, n))
    maxit = int(float(opts.get('maxit', 3000)))
    tol = float(opts.get('discretionary_tol', 1e-10))
    ok = False
    for it in range(maxit):
        D = fp @ H + f0
        Q = W + beta * P
        K = np.block([[Q, D.T], [D, np.zeros((m, m))]])
        try:
            Ki = np.linalg.solve(K, np.vstack([np.zeros((n, n + fe.shape[1])), np.hstack([-fm, -fe])]))
        except np.linalg.LinAlgError:
            _dyn_err('discretionary_policy: singular system (check the loss weights and the instruments)', line)
        Hn, G = Ki[:n, :n], Ki[:n, n:]
        Pn = Hn.T @ Q @ Hn
        Pn = (Pn + Pn.T) / 2
        dif = np.max(np.abs(Hn - H))
        H, P = Hn, Pn
        if dif < tol:
            ok = True
            break
    if not ok or not np.all(np.isfinite(H)):
        _dyn_err('discretionary_policy: the algorithm did not converge (%d iterations)' % maxit, line)
    H[np.abs(H) < 1e-14] = 0; G[np.abs(G) < 1e-14] = 0
    M.P, M.Q, M.bk = H, G, 'ok'
    M.eig = np.linalg.eigvals(H)
    M.nstate = int(np.sum(np.any(H != 0, axis=0)))
    M.nfwd = int(np.sum(np.any(fp != 0, axis=0)))
    M.nstatic = n - M.nstate
    M.n_unstable = 0
    if np.max(np.abs(M.eig)) >= 1:
        _warn('discretionary_policy: the solution is not stable (largest root %.4g).' % np.max(np.abs(M.eig)))

def _dyn_osr(M, opts, varlist, line):
    from scipy.optimize import minimize
    from scipy.linalg import solve_discrete_lyapunov
    pnames = getattr(M, 'osr_params', None)
    if not pnames:
        _dyn_err('osr needs osr_params (the rule parameters to optimize)', line)
    W = getattr(M, 'osr_weights', None)
    if W is None:
        _dyn_err('osr needs an optim_weights block', line)
    bounds = getattr(M, 'osr_bounds', {})
    pv0 = dict(M.pvals)
    x0 = np.array([M.pvals[p] for p in pnames], dtype=float)
    S = _dyn_sigma(M)
    def loss(x, final=False):
        for p, v in zip(pnames, x):
            M.pvals[p] = float(v)
        try:
            if not M.linear:
                _dyn_steady(M, quiet=True)
            else:
                M.ys = np.zeros(len(M.dyn_endo))
            M.P = None
            with np.errstate(all='ignore'):
                _dyn_solve(M)
            if M.bk != 'ok':
                return 1e10
            V = solve_discrete_lyapunov(M.P, M.Q @ S @ M.Q.T)
        except Exception:
            return 1e10
        val = 0.0
        for (i, j), w in W.items():
            val += w * V[i, j] * (1 if i == j else 2)
        return float(val) if np.isfinite(val) else 1e10
    f0 = loss(x0)
    if f0 >= 1e10:
        _dyn_err('osr: the initial values of the rule parameters do not give a unique stable solution', line)
    scale = f0 if f0 > 0 else 1.0
    raw = loss
    loss = lambda x: raw(x) / scale
    bnds = [bounds.get(p, (None, None)) for p in pnames]
    if any(b != (None, None) for b in bnds):
        r = minimize(loss, x0, method='L-BFGS-B', bounds=bnds, options={'maxiter': 500, 'ftol': 1e-12, 'gtol': 1e-9})
        x = r.x
    else:
        r = minimize(loss, x0, method='Nelder-Mead', options={'xatol': 1e-8, 'fatol': 1e-12, 'maxiter': 4000})
        x = r.x
    fval = raw(x)
    if fval > f0:
        x, fval = x0, f0
    lines = ['', 'OPTIMAL VALUE OF THE PARAMETERS:', '']
    for p, v in zip(pnames, x):
        lines.append('%-12s %12.6f' % (p, v))
    lines += ['', 'Objective function : %.6g' % fval, '']
    _out('\n'.join(lines) + '\n')
    M.osr_result = {'optim_params': MStruct({p: float(v) for p, v in zip(pnames, x)}), 'objective_function': fval}
    M.P = None
    o = _dyn_opts(opts)
    o.setdefault('irf', '40')
    if 'noprint' not in o:
        o['noprint'] = True
    M.quiet_header = True
    _dyn_stoch_simul(M, o, varlist)
    M.quiet_header = False

def _dyn_policy_cmd(M, kind, opts, varlist, line):
    if kind == 'planner_objective':
        return
    if kind == 'osr_params':
        M.osr_params = _dyn_names((opts + ' ' + varlist).strip())
        for p in M.osr_params:
            if p not in M.params:
                _dyn_err("osr_params: '%s' is not a parameter" % p, line)
        # optim_weights and bounds
        W = {}
        for t, ln in M.blocks.get('optim_weights', []):
            mm = re.match(r'^([A-Za-z_]\w*)\s*(,\s*([A-Za-z_]\w*))?\s+(.+)$', t.strip(), flags=re.S)
            if not mm:
                _dyn_err('optim_weights expects "var weight;" or "var1, var2 weight;"', ln)
            a = mm.group(1); b = mm.group(3) or a
            if a not in M.endo or b not in M.endo:
                _dyn_err("optim_weights: unknown variable in '%s'" % t, ln)
            W[(M.dyn_endo.index(a), M.dyn_endo.index(b))] = _dyn_num(mm.group(4), dict(M.pvals), M, ln)
        M.osr_weights = W if W else None
        B = {}
        for t, ln in M.blocks.get('osr_params_bounds', []):
            parts = [x.strip() for x in t.split(',')]
            if len(parts) != 3:
                _dyn_err('osr_params_bounds expects "param, lower, upper;"', ln)
            B[parts[0]] = (_dyn_num(parts[1], dict(M.pvals), M, ln), _dyn_num(parts[2], dict(M.pvals), M, ln))
        M.osr_bounds = B
        return
    if kind == 'osr':
        if getattr(M, 'osr_params', None) is None:
            _dyn_err('osr needs an osr_params statement before it', line)
        return _dyn_osr(M, opts, varlist, line)
    o = _dyn_opts(opts)
    if kind in ('ramsey_model', 'ramsey_policy'):
        ys = _dyn_ramsey_steady(M)
        M.y_init = ys.copy()
        M.P = None
        v = _dyn_planner_value(M)
        if kind == 'ramsey_policy' or 'noprint' not in o:
            _out('\nRamsey problem: %d constraint(s), %d Lagrange multiplier(s) (MULT_1 ... MULT_%d), planner_discount = %s.\n' % (M.ramsey['neq'], M.ramsey['neq'], M.ramsey['neq'], o.get('planner_discount', '1')))
        if kind == 'ramsey_policy':
            _dyn_print_steady(M, ys)
            _out('Approximated value of planner objective function (steady state): %.6g\n\n' % v)
            so = {k: val for k, val in o.items() if k not in ('planner_discount', 'instruments')}
            _dyn_stoch_simul(M, so, varlist)
        M.planner_value = v
        return
    if kind == 'discretionary_policy':
        _dyn_discretion(M, o, line)
        _out('\nDiscretionary policy (linear-quadratic, Dennis 2007 iteration): converged.\n')
        so = {k: val for k, val in o.items() if k not in ('planner_discount', 'instruments', 'discretionary_tol', 'maxit')}
        _dyn_stoch_simul(M, so, varlist)
        return
    if kind == 'evaluate_planner_objective':
        if getattr(M, 'ramsey', None) is None:
            _dyn_err('evaluate_planner_objective needs ramsey_model', line)
        _out('\nApproximated value of planner objective function (steady state): %.6g\n\n' % _dyn_planner_value(M))
        return

# ---- conditional variance decomposition and forecasts in stoch_simul
_dyn_stoch_simul_po0 = _dyn_stoch_simul
def _dyn_stoch_simul(M, opts, varlist):
    cvd = opts.get('conditional_variance_decomposition')
    fh = opts.get('forecast')
    o2 = {k: v for k, v in opts.items() if k not in ('conditional_variance_decomposition', 'forecast')}
    r = _dyn_stoch_simul_po0(M, o2, varlist)
    if getattr(M, 'P', None) is None or M.bk != 'ok':
        return r
    vl = _dyn_names(varlist) if varlist.strip() else [v for v in M.endo if not v.startswith('MULT_')]
    vi = [M.dyn_endo.index(v) for v in vl]
    S = getattr(M, 'Sigma_e', None)
    if S is None:
        S = _dyn_sigma(M)
    if cvd is not None:
        hs = [int(float(x)) for x in re.findall(r'[\d.]+', str(cvd))]
        if not hs:
            _dyn_err('conditional_variance_decomposition expects horizons, e.g. conditional_variance_decomposition=[1 4 8]')
        C = _dyn_chol(S) if S.size else S
        P, Q = M.P, M.Q @ C
        ne = Q.shape[1]
        out = np.zeros((len(hs), len(vi), ne))
        acc = np.zeros((len(M.dyn_endo), ne)); Pk = np.eye(len(M.dyn_endo))
        hmax = max(hs)
        for h in range(1, hmax + 1):
            acc += (Pk @ Q) ** 2
            Pk = P @ Pk
            if h in hs:
                tot = acc[vi].sum(axis=1, keepdims=True)
                with np.errstate(invalid='ignore', divide='ignore'):
                    out[hs.index(h)] = np.where(tot > 0, acc[vi] / tot, 0) * 100
        if 'noprint' not in opts:
            for k, h in enumerate(hs):
                _out(_dyn_table('CONDITIONAL VARIANCE DECOMPOSITION (in percent), period %d' % h, vl, M.exo, out[k], '%12.2f'))
        M.cvd = (hs, out)
    if fh is not None:
        H = int(float(fh))
        n = len(M.dyn_endo)
        y0 = np.zeros(n)
        idx = {v: i for i, v in enumerate(M.dyn_endo)}
        pv = dict(M.pvals)
        for v, lag, ex in M.histval:
            if v in idx and lag == 0:
                y0[idx[v]] = _dyn_num(ex, pv, M) - M.ys[idx[v]]
        mean = np.zeros((H, n)); var = np.zeros((H, n))
        x = y0.copy(); V = np.zeros((n, n)); QSQ = M.Q @ S @ M.Q.T
        for h in range(H):
            x = M.P @ x
            V = M.P @ V @ M.P.T + QSQ
            mean[h] = x + M.ys; var[h] = np.diag(V)
        z = 1.959963984540054
        M.fcst = {'Mean': mean, 'inf': mean - z * np.sqrt(np.maximum(var, 0)), 'sup': mean + z * np.sqrt(np.maximum(var, 0))}
        if 'nograph' not in opts and 'nodisplay' not in opts:
            nr, nc = _pltorg(len(vi))
            _BI['figure']('Name', 'Forecasts', nargout=0)
            t = np.arange(1, H + 1, dtype=float).reshape(1, -1)
            for k, i in enumerate(vi):
                _BI['subplot'](float(nr), float(nc), float(k + 1), nargout=0)
                _BI['plot'](t, _r(mean[:, i].reshape(1, -1)), '-k', 'LineWidth', 1.5, nargout=0)
                _BI['hold']('on', nargout=0)
                _BI['plot'](t, _r(M.fcst['inf'][:, i].reshape(1, -1)), '--r', nargout=0)
                _BI['plot'](t, _r(M.fcst['sup'][:, i].reshape(1, -1)), '--r', nargout=0)
                _BI['hold']('off', nargout=0)
                _BI['title'](vl[k].replace('_', '\\_'), nargout=0)
    return r

_dyn_workspace_po0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_po0(M)
    oo = _BASE.get('oo_')
    if oo is None:
        return
    if getattr(M, 'cvd', None) is not None:
        hs, out = M.cvd
        oo.f['conditional_variance_decomposition'] = _r(out / 100)
    if getattr(M, 'fcst', None) is not None:
        fc = M.fcst
        mk = lambda A: MStruct({v: _r(A[:, i].reshape(-1, 1)) for i, v in enumerate(M.dyn_endo) if i < len(M.endo)})
        oo.f['forecast'] = MStruct({'Mean': mk(fc['Mean']), 'HPDinf': mk(fc['inf']), 'HPDsup': mk(fc['sup'])})
    if getattr(M, 'osr_result', None) is not None:
        oo.f['osr'] = MStruct(M.osr_result)
    if getattr(M, 'planner_value', None) is not None:
        oo.f['planner_objective_value'] = float(M.planner_value)

_init_ns()
