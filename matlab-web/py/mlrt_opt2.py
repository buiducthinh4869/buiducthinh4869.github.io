
# =====================================================================================
# MORE TOOLBOXES: global optimization, intlinprog/lsqlin/lsqnonneg/fminimax, bvp4c,
# interpolation (interpn/interp3/scatteredInterpolant/makima/pp-form), fft, filtfilt, containers.Map
# =====================================================================================
def _optv(opts, name, default=None):
    """read an option from an optimoptions/optimset struct (case-insensitive)"""
    if type(opts) is MStruct:
        for k, v in opts.f.items():
            if k.lower() == name.lower():
                if type(v) is np.ndarray and v.size == 0:
                    return default
                return v
    return default

def _vecx(x):
    return np.asarray(_n(x), dtype=float).ravel(order='F')

def _arg_or_empty(a, i):
    if i < len(a) and not (type(a[i]) is np.ndarray and a[i].size == 0):
        return a[i]
    return None

def _shape_like(x, x0shape):
    return _r(np.asarray(x, dtype=float).reshape(x0shape, order='F'))

def _lin_ok(x, A, b, Aeq, beq, tol=1e-8):
    if A is not None and np.any(A @ x - b > tol):
        return False
    if Aeq is not None and np.any(np.abs(Aeq @ x - beq) > tol):
        return False
    return True

def _nonlcon_vals(nonlcon, x, shape):
    if nonlcon is None:
        return np.zeros(0), np.zeros(0)
    r = _callf(nonlcon, _shape_like(x, shape), nargout=2)
    c, ceq = (r if type(r) is tuple else (r, np.zeros(0)))
    c = np.asarray(_n(c), dtype=float).ravel() if not (type(c) is np.ndarray and c.size == 0) else np.zeros(0)
    ceq = np.asarray(_n(ceq), dtype=float).ravel() if not (type(ceq) is np.ndarray and ceq.size == 0) else np.zeros(0)
    return c, ceq

def _penalised(fun, shape, A, b, Aeq, beq, nonlcon, lb, ub, rho=1e6):
    def f(x):
        v = float(_f(_callf(fun, _shape_like(x, shape))))
        pen = 0.0
        if A is not None:
            pen += np.sum(np.maximum(A @ x - b, 0) ** 2)
        if Aeq is not None:
            pen += np.sum((Aeq @ x - beq) ** 2)
        if nonlcon is not None:
            c, ceq = _nonlcon_vals(nonlcon, x, shape)
            pen += np.sum(np.maximum(c, 0) ** 2) + np.sum(ceq ** 2)
        if lb is not None:
            pen += np.sum(np.maximum(lb - x, 0) ** 2)
        if ub is not None:
            pen += np.sum(np.maximum(x - ub, 0) ** 2)
        return v + rho * pen if np.isfinite(v) else 1e300
    return f

def _bounds_of(lb, ub, n, default=None):
    lo = np.full(n, -np.inf) if lb is None else np.asarray(_n(lb), dtype=float).ravel()
    hi = np.full(n, np.inf) if ub is None else np.asarray(_n(ub), dtype=float).ravel()
    if lo.size == 1 and n > 1: lo = np.full(n, lo[0])
    if hi.size == 1 and n > 1: hi = np.full(n, hi[0])
    if default is not None:
        lo = np.where(np.isfinite(lo), lo, default[0])
        hi = np.where(np.isfinite(hi), hi, default[1])
    return lo, hi

def _opt_out(x, fval, flag, output, nargout, shape=None, extra=None):
    xr = _r(np.asarray(x, dtype=float).reshape(1, -1)) if shape is None else _shape_like(x, shape)
    outs = [xr, float(fval), float(flag), MStruct(output)]
    if extra:
        outs = outs[:2] + extra + outs[2:]
    return tuple(outs[:nargout]) if nargout > 1 else xr

# ---- ga (differential evolution with the same interface), particleswarm, patternsearch, simulannealbnd
@bi('ga')
def _b_ga(fun, nvars, *a, nargout=1):
    from scipy.optimize import differential_evolution, LinearConstraint, NonlinearConstraint
    n = int(_f(nvars))
    a = list(a)
    opts = a[-1] if a and type(a[-1]) is MStruct else None
    A, b, Aeq, beq, lb, ub, nonlcon, intcon = (_arg_or_empty(a, i) for i in range(8))
    A = np.atleast_2d(_n(A)) if A is not None else None
    b = _vecx(b) if b is not None else None
    Aeq = np.atleast_2d(_n(Aeq)) if Aeq is not None else None
    beq = _vecx(beq) if beq is not None else None
    if nonlcon is not None and type(nonlcon) is MStruct:
        nonlcon = None
    if intcon is not None and type(intcon) is MStruct:
        intcon = None
    unb = _bounds_of(lb, ub, n)
    lo, hi = _bounds_of(lb, ub, n, (-10.0, 10.0))
    integ = np.zeros(n, dtype=bool)
    if intcon is not None:
        for i in _flat(intcon):
            integ[int(i) - 1] = True
        lo = np.where(integ, np.ceil(lo), lo); hi = np.where(integ, np.floor(hi), hi)
    quiet = _s(_optv(opts, 'Display', 'final')).lower() in ('off', 'none') if opts is not None else False
    cons = []
    if A is not None: cons.append(LinearConstraint(A, -np.inf, b))
    if Aeq is not None: cons.append(LinearConstraint(Aeq, beq, beq))
    if nonlcon is not None:
        def cfun(x):
            c, ceq = _nonlcon_vals(nonlcon, x, (1, n))
            return np.concatenate([c, ceq])
        c0, ceq0 = _nonlcon_vals(nonlcon, (lo + hi) / 2, (1, n))
        cons.append(NonlinearConstraint(cfun, np.concatenate([np.full(c0.size, -np.inf), np.zeros(ceq0.size)]), np.zeros(c0.size + ceq0.size)))
    f = lambda x: float(_f(_callf(fun, _r(x.reshape(1, -1)))))
    popsize = int(_f(_optv(opts, 'PopulationSize', 50 if n <= 5 else 200)))
    maxgen = int(_f(_optv(opts, 'MaxGenerations', 100 * n))) if opts is not None else 100 * n
    seed = int(_R.rs.randint(0, 2 ** 31 - 1))
    res = differential_evolution(f, list(zip(lo, hi)), constraints=cons if cons else (), popsize=max(15, int(math.ceil(popsize / max(n, 1)))), init='sobol',
                                 maxiter=maxgen, tol=1e-8, seed=seed, polish=not integ.any(), integrality=integ if integ.any() else None)
    # MATLAB's ga is not confined to its initial range: refine unbounded problems locally
    if not integ.any() and not cons and (not np.all(np.isfinite(unb[0])) or not np.all(np.isfinite(unb[1]))):
        from scipy.optimize import minimize
        pen = _penalised(fun, (1, n), None, None, None, None, None, np.where(np.isfinite(unb[0]), unb[0], -np.inf), np.where(np.isfinite(unb[1]), unb[1], np.inf))
        pen2 = lambda x: pen(np.asarray(x))
        r2 = minimize(pen2, res.x, method='Nelder-Mead', options={'maxiter': 20000, 'xatol': 1e-10, 'fatol': 1e-12})
        if r2.fun < res.fun:
            res.x, res.fun = r2.x, r2.fun
    if not quiet:
        _out('Optimization terminated: average change in the fitness value less than options.FunctionTolerance.\n') if res.success else _out('Optimization terminated: maximum number of generations exceeded.\n')
    return _opt_out(res.x, res.fun, 1 if res.success else 0, {'problemtype': 'unconstrained' if not cons else 'constrained', 'generations': float(res.nit),
                                                             'funccount': float(res.nfev), 'message': res.message, 'algorithm': 'differential evolution (SciPy)'}, nargout)

@bi('particleswarm')
def _b_particleswarm(fun, nvars, lb=None, ub=None, opts=None, nargout=1):
    n = int(_f(nvars))
    lb = None if (type(lb) is np.ndarray and lb.size == 0) else lb
    ub = None if (type(ub) is np.ndarray and ub.size == 0) else ub
    lo, hi = _bounds_of(lb, ub, n)
    ilo, ihi = np.where(np.isfinite(lo), lo, -1000.0), np.where(np.isfinite(hi), hi, 1000.0)
    swarm = int(_f(_optv(opts, 'SwarmSize', min(100, 10 * n))))
    maxit = int(_f(_optv(opts, 'MaxIterations', 200 * n)))
    ftol = float(_f(_optv(opts, 'FunctionTolerance', 1e-6)))
    stall_lim = int(_f(_optv(opts, 'MaxStallIterations', 20)))
    c1 = float(_f(_optv(opts, 'SelfAdjustmentWeight', 1.49)))
    c2 = float(_f(_optv(opts, 'SocialAdjustmentWeight', 1.49)))
    rs = _R.rs
    f = lambda x: float(_f(_callf(fun, _r(x.reshape(1, -1)))))
    X = ilo + rs.random_sample((swarm, n)) * (ihi - ilo)
    span = ihi - ilo
    Vv = (rs.random_sample((swarm, n)) * 2 - 1) * span
    F = np.array([f(x) for x in X])
    P, PF = X.copy(), F.copy()
    gi = int(np.argmin(PF))
    best, bestf = P[gi].copy(), PF[gi]
    w, wmin, wmax = 1.1, 0.1, 1.1
    stall, fcount, it = 0, swarm, 0
    min_nb = max(2, int(0.25 * swarm))
    nb = min_nb
    hist = [bestf]
    flag, msg = 0, 'Optimization ended: number of iterations exceeded OPTIONS.MaxIterations.'
    quiet = _s(_optv(opts, 'Display', 'final')).lower() in ('off', 'none')
    for it in range(1, maxit + 1):
        for i in range(swarm):
            others = rs.choice(swarm, nb, replace=False)
            lbest = others[np.argmin(PF[others])]
            r1, r2 = rs.random_sample(n), rs.random_sample(n)
            Vv[i] = w * Vv[i] + c1 * r1 * (P[i] - X[i]) + c2 * r2 * (P[lbest] - X[i])
            X[i] = np.clip(X[i] + Vv[i], lo, hi)
            Vv[i] = np.where((X[i] == lo) | (X[i] == hi), 0.0, Vv[i])
            F[i] = f(X[i]); fcount += 1
            if F[i] < PF[i]:
                P[i], PF[i] = X[i].copy(), F[i]
        gi = int(np.argmin(PF))
        if PF[gi] < bestf:
            best, bestf = P[gi].copy(), PF[gi]
            stall = max(0, stall - 1)
            nb = min_nb
            w = 2 * w if stall < 2 else (w / 2 if stall > 5 else w)
            w = min(max(w, wmin), wmax)
        else:
            stall += 1
            nb = min(nb + min_nb, swarm)
        hist.append(bestf)
        if len(hist) > stall_lim and abs(hist[-1 - stall_lim] - bestf) <= ftol * max(1.0, abs(bestf)):
            flag, msg = 1, 'Optimization ended: relative change in the objective value over the last OPTIONS.MaxStallIterations iterations is less than OPTIONS.FunctionTolerance.'
            break
    if not quiet:
        _out(msg + '\n')
    return _opt_out(best, bestf, flag, {'rngstate': MStruct({}), 'iterations': float(it), 'funccount': float(fcount), 'message': msg}, nargout)

@bi('patternsearch')
def _b_patternsearch(fun, x0, *a, nargout=1):
    a = list(a)
    opts = a[-1] if a and type(a[-1]) is MStruct else None
    A, b, Aeq, beq, lb, ub, nonlcon = (_arg_or_empty(a, i) for i in range(7))
    if nonlcon is not None and type(nonlcon) is MStruct:
        nonlcon = None
    shape = _shape(x0)
    x = _vecx(x0)
    n = x.size
    A = np.atleast_2d(_n(A)) if A is not None else None
    b = _vecx(b) if b is not None else None
    Aeq = np.atleast_2d(_n(Aeq)) if Aeq is not None else None
    beq = _vecx(beq) if beq is not None else None
    lo, hi = _bounds_of(lb, ub, n)
    def feasible(z):
        if np.any(z < lo - 1e-12) or np.any(z > hi + 1e-12):
            return False
        if not _lin_ok(z, A, b, Aeq, beq, 1e-6):
            return False
        if nonlcon is not None:
            c, ceq = _nonlcon_vals(nonlcon, z, shape)
            if np.any(c > 1e-6) or np.any(np.abs(ceq) > 1e-6):
                return False
        return True
    pen = _penalised(fun, shape, None, None, Aeq, beq, nonlcon, None, None) if (Aeq is not None or nonlcon is not None) else None
    def fval(z):
        if pen is not None:
            if np.any(z < lo) or np.any(z > hi) or not _lin_ok(z, A, b, None, None, 1e-9):
                return np.inf
            return pen(z)
        if not feasible(z):
            return np.inf
        return float(_f(_callf(fun, _shape_like(z, shape))))
    x = np.clip(x, lo, hi)
    fx = fval(x)
    mesh = float(_f(_optv(opts, 'InitialMeshSize', 1.0)))
    mtol = float(_f(_optv(opts, 'MeshTolerance', 1e-6)))
    maxit = int(_f(_optv(opts, 'MaxIterations', 100 * n)))
    maxfev = int(_f(_optv(opts, 'MaxFunctionEvaluations', 2000 * n)))
    dirs = np.vstack([np.eye(n), -np.eye(n)])
    fcount, it = 1, 0
    msg = 'Optimization terminated: maximum number of iterations exceeded.'
    flag = 0
    while it < maxit and fcount < maxfev:
        it += 1
        improved = False
        for d in dirs:
            z = x + mesh * d
            fz = fval(z); fcount += 1
            if fz < fx:
                x, fx = z, fz
                improved = True
                break
        mesh = mesh * 2.0 if improved else mesh * 0.5
        if mesh < mtol:
            flag, msg = 1, 'Optimization terminated: mesh size less than options.MeshTolerance.'
            break
    if _s(_optv(opts, 'Display', 'final')).lower() not in ('off', 'none'):
        _out(msg + '\n')
    fx_true = float(_f(_callf(fun, _shape_like(x, shape))))
    return _opt_out(x, fx_true, flag, {'function': fun, 'problemtype': 'boundconstraints', 'pollmethod': 'gpspositivebasis2n', 'iterations': float(it),
                                       'funccount': float(fcount), 'meshsize': mesh, 'message': msg}, nargout, shape)

@bi('simulannealbnd')
def _b_simulannealbnd(fun, x0, lb=None, ub=None, opts=None, nargout=1):
    from scipy.optimize import dual_annealing
    shape = _shape(x0)
    x = _vecx(x0)
    n = x.size
    lb = None if (type(lb) is np.ndarray and lb.size == 0) else lb
    ub = None if (type(ub) is np.ndarray and ub.size == 0) else ub
    lo, hi = _bounds_of(lb, ub, n)
    lo = np.where(np.isfinite(lo), lo, x - 10 * np.maximum(1, np.abs(x)))
    hi = np.where(np.isfinite(hi), hi, x + 10 * np.maximum(1, np.abs(x)))
    f = lambda z: float(_f(_callf(fun, _shape_like(z, shape))))
    maxit = int(_f(_optv(opts, 'MaxIterations', 1000)))
    res = dual_annealing(f, list(zip(lo, hi)), x0=np.clip(x, lo, hi), maxiter=maxit, seed=int(_R.rs.randint(0, 2 ** 31 - 1)))
    msg = 'Optimization terminated: change in best function value less than options.FunctionTolerance.'
    if _s(_optv(opts, 'Display', 'final')).lower() not in ('off', 'none'):
        _out(msg + '\n')
    return _opt_out(res.x, res.fun, 1, {'iterations': float(res.nit), 'funccount': float(res.nfev), 'message': msg, 'algorithm': 'dual annealing (SciPy)'}, nargout, shape)

# ---- MultiStart / GlobalSearch with createOptimProblem
@bi('createOptimProblem')
def _b_createOptimProblem(solver, *a, nargout=1):
    f = {'solver': _s(solver)}
    for i in range(0, len(a) - 1, 2):
        f[_s(a[i]).lower()] = a[i + 1]
    keys = {'objective': 'objective', 'x0': 'x0', 'aineq': 'Aineq', 'bineq': 'bineq', 'aeq': 'Aeq', 'beq': 'beq', 'lb': 'lb', 'ub': 'ub', 'nonlcon': 'nonlcon', 'options': 'options', 'xdata': 'xdata', 'ydata': 'ydata'}
    out = {'solver': f['solver']}
    for k, v in keys.items():
        out[v] = f.get(k, np.zeros((0, 0)))
    return MStruct(out, {'optimproblem': True})

def _mk_global(kind):
    def ctor(*a, nargout=1):
        o = {_s(a[i]): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
        f = {'Display': o.get('Display', 'final'), 'StartPointsToRun': o.get('StartPointsToRun', 'all'), 'UseParallel': False}
        if kind == 'GlobalSearch':
            f['NumTrialPoints'] = float(_f(o.get('NumTrialPoints', 1000.0)))
            f['NumStageOnePoints'] = float(_f(o.get('NumStageOnePoints', 200.0)))
        return MStruct(f, {'globalsolver': kind})
    return ctor
_BI['MultiStart'] = _mk_global('MultiStart')
_BI['GlobalSearch'] = _mk_global('GlobalSearch')

def _run_local(prob, x0):
    solver = _s(prob.f['solver'])
    nz = lambda k: None if (type(prob.f.get(k)) is np.ndarray and prob.f.get(k).size == 0) else prob.f.get(k)
    args = [prob.f['objective'], x0]
    opts = nz('options')
    if solver == 'fmincon':
        args += [prob.f['Aineq'], prob.f['bineq'], prob.f['Aeq'], prob.f['beq'], prob.f['lb'], prob.f['ub'], prob.f['nonlcon'] if nz('nonlcon') is not None else np.zeros((0, 0))]
        if opts is not None: args.append(opts)
    elif solver in ('fminunc', 'fminsearch', 'fsolve'):
        if opts is not None: args.append(opts)
    elif solver in ('lsqnonlin',):
        args += [prob.f['lb'], prob.f['ub']]
        if opts is not None: args.append(opts)
    elif solver == 'lsqcurvefit':
        args = [prob.f['objective'], x0, prob.f['xdata'], prob.f['ydata'], prob.f['lb'], prob.f['ub']]
        if opts is not None: args.append(opts)
    else:
        raise MError("MultiStart/GlobalSearch: solver '%s' is not supported in this simulator." % solver)
    saved = _OUT_MUTE[0]
    _OUT_MUTE[0] = True
    try:
        r = _BI[solver](*args, nargout=3)
    finally:
        _OUT_MUTE[0] = saved
    x, fv, flag = r[0], r[1], r[2]
    fv = float(np.sum(np.asarray(_n(fv)) ** 2)) if solver in ('lsqnonlin', 'fsolve') and np.asarray(_n(fv)).size > 1 else float(_f(fv))
    return x, fv, float(_f(flag))

_OUT_MUTE = [False]
_out_mute0 = _out
def _out(s):
    if _OUT_MUTE[0]:
        return
    _out_mute0(s)

def _global_run(gs, prob, k=None, nargout=1):
    kind = gs.h['globalsolver']
    x0 = prob.f['x0']
    shape = _shape(x0)
    xv = _vecx(x0)
    n = xv.size
    lbv = None if (type(prob.f['lb']) is np.ndarray and prob.f['lb'].size == 0) else prob.f['lb']
    ubv = None if (type(prob.f['ub']) is np.ndarray and prob.f['ub'].size == 0) else prob.f['ub']
    lo, hi = _bounds_of(lbv, ubv, n)
    lo2 = np.where(np.isfinite(lo), lo, xv - 1000 * np.maximum(1, np.abs(xv)) / 100)
    hi2 = np.where(np.isfinite(hi), hi, xv + 1000 * np.maximum(1, np.abs(xv)) / 100)
    if kind == 'MultiStart':
        if k is None:
            raise MError('run(MultiStart, problem, k): give the number of start points k.')
        if type(k) is MStruct:
            raise MError('custom start point sets are not supported in this simulator; give a number of start points.')
        kk = int(_f(k))
        pts = [xv] + [lo2 + _R.rs.random_sample(n) * (hi2 - lo2) for _ in range(kk - 1)]
    else:
        npts = int(_f(gs.f.get('NumStageOnePoints', 200.0)))
        cand = [lo2 + _R.rs.random_sample(n) * (hi2 - lo2) for _ in range(npts)]
        f = lambda z: float(_f(_callf(prob.f['objective'], _shape_like(z, shape))))
        vals = []
        for z in cand:
            try:
                vals.append(f(z))
            except MError:
                vals.append(np.inf)
        order = np.argsort(vals)
        pts = [xv] + [cand[i] for i in order[:max(1, min(20, npts // 10))]]
    sols = []
    for p in pts:
        try:
            x, fv, flag = _run_local(prob, _shape_like(p, shape))
            if flag > 0 and np.isfinite(fv):
                sols.append((fv, x, flag))
        except MError:
            continue
    if not sols:
        raise MError('%s: no local solver run converged.' % kind)
    sols.sort(key=lambda t: t[0])
    best = sols[0]
    if _s(gs.f.get('Display', 'final')) != 'off':
        _out('\n%s completed and the local solver found a solution: %d out of %d local solver runs converged with a positive local solver exit flag.\n\n' % (kind, len(sols), len(pts)))
    if nargout <= 1:
        return best[1]
    # distinct solutions
    sol_list = []
    for fv, x, flag in sols:
        if not any(abs(fv - s[0]) < 1e-6 * max(1, abs(fv)) and np.max(np.abs(_vecx(x) - _vecx(s[1]))) < 1e-4 for s in sol_list):
            sol_list.append((fv, x, flag))
    arr = np.empty((1, len(sol_list)), dtype=object)
    for i, (fv, x, flag) in enumerate(sol_list):
        arr[0, i] = MStruct({'X': x, 'Fval': fv, 'Exitflag': flag})
    outs = [best[1], best[0], 1.0, MStruct({'funcCount': float(len(pts)), 'localSolverTotal': float(len(pts)), 'localSolverSuccess': float(len(sols))}),
            MStructArr(arr, ['X', 'Fval', 'Exitflag'])]
    return tuple(outs[:nargout])

_run_base = _BI.get('run')
def _b_run_global(*a, nargout=1):
    if a and type(a[0]) is MStruct and type(a[0].h) is dict and 'globalsolver' in a[0].h:
        return _global_run(a[0], a[1], a[2] if len(a) > 2 else None, nargout=nargout)
    if _run_base is None:
        raise MError('run: unsupported input.')
    return _run_base(*a, nargout=nargout)
_BI['run'] = _b_run_global

# ---- intlinprog, lsqlin, lsqnonneg, fminimax
@bi('intlinprog')
def _b_intlinprog(f, intcon, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, *rest, nargout=1):
    from scipy.optimize import milp, LinearConstraint, Bounds
    c = _vecx(f)
    n = c.size
    integ = np.zeros(n)
    for i in _flat(intcon) if not (type(intcon) is np.ndarray and intcon.size == 0) else []:
        integ[int(i) - 1] = 1
    cons = []
    nz = lambda v: None if v is None or (type(v) is np.ndarray and v.size == 0) else v
    A, b, Aeq, beq, lb, ub = map(nz, (A, b, Aeq, beq, lb, ub))
    if A is not None: cons.append(LinearConstraint(np.atleast_2d(_n(A)), -np.inf, _vecx(b)))
    if Aeq is not None: cons.append(LinearConstraint(np.atleast_2d(_n(Aeq)), _vecx(beq), _vecx(beq)))
    lo, hi = _bounds_of(lb, ub, n)
    res = milp(c, integrality=integ, bounds=Bounds(lo, hi), constraints=cons)
    if res.x is None:
        _out('No feasible solution found.\n')
        outs = [np.zeros((0, 0)), np.zeros((0, 0)), -2.0, MStruct({'message': res.message})]
        return tuple(outs[:nargout]) if nargout > 1 else outs[0]
    _out('\nOptimal solution found.\n\n')
    x = res.x.copy()
    x[integ == 1] = np.round(x[integ == 1])
    outs = [_r(x.reshape(-1, 1)), float(c @ x), 1.0, MStruct({'relativegap': 0.0, 'absolutegap': 0.0, 'numfeaspoints': 1.0, 'message': res.message})]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lsqnonneg')
def _b_lsqnonneg(C, d, *a, nargout=1):
    from scipy.optimize import nnls
    Cm = np.atleast_2d(np.asarray(_n(C), dtype=float))
    dv = _vecx(d)
    x, rn = nnls(Cm, dv)
    res = dv - Cm @ x
    outs = [_r(x.reshape(-1, 1)), float(rn ** 2), _r(res.reshape(-1, 1)), 1.0]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lsqlin')
def _b_lsqlin(C, d, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, x0=None, *rest, nargout=1):
    Cm = np.atleast_2d(np.asarray(_n(C), dtype=float))
    dv = _vecx(d)
    nz = lambda v: v is None or (type(v) is np.ndarray and v.size == 0)
    if nz(A) and nz(Aeq):
        from scipy.optimize import lsq_linear
        lo, hi = _bounds_of(None if nz(lb) else lb, None if nz(ub) else ub, Cm.shape[1])
        r = lsq_linear(Cm, dv, bounds=(lo, hi), tol=1e-12, lsmr_tol='auto')
        x = r.x
    else:
        H = Cm.T @ Cm
        fv = -Cm.T @ dv
        e = np.zeros((0, 0))
        q = _BI['quadprog'](_r(H), _r(fv.reshape(-1, 1)), A if not nz(A) else e, b if not nz(b) else e, Aeq if not nz(Aeq) else e,
                            beq if not nz(beq) else e, lb if not nz(lb) else e, ub if not nz(ub) else e, nargout=1)
        x = _vecx(q)
    res = Cm @ x - dv
    outs = [_r(x.reshape(-1, 1)), float(res @ res), _r(res.reshape(-1, 1)), 1.0]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('fminimax')
def _b_fminimax(fun, x0, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, nonlcon=None, *rest, nargout=1):
    from scipy.optimize import minimize
    shape = _shape(x0)
    xv = _vecx(x0)
    n = xv.size
    Fv = lambda x: np.asarray(_n(_callf(fun, _shape_like(x, shape))), dtype=float).ravel()
    t0 = float(np.max(Fv(xv)))
    cons = [{'type': 'ineq', 'fun': lambda z: z[-1] - Fv(z[:-1])}]
    nz = lambda v: v is None or (type(v) is np.ndarray and v.size == 0)
    if not nz(A):
        Am, bv = np.atleast_2d(_n(A)), _vecx(b)
        cons.append({'type': 'ineq', 'fun': lambda z: bv - Am @ z[:-1]})
    if not nz(Aeq):
        Aem, bev = np.atleast_2d(_n(Aeq)), _vecx(beq)
        cons.append({'type': 'eq', 'fun': lambda z: Aem @ z[:-1] - bev})
    if not nz(nonlcon) and type(nonlcon) is not MStruct:
        cons.append({'type': 'ineq', 'fun': lambda z: -_nonlcon_vals(nonlcon, z[:-1], shape)[0]})
        cons.append({'type': 'eq', 'fun': lambda z: _nonlcon_vals(nonlcon, z[:-1], shape)[1]})
    lo, hi = _bounds_of(None if nz(lb) else lb, None if nz(ub) else ub, n)
    bnds = [(l if np.isfinite(l) else None, h if np.isfinite(h) else None) for l, h in zip(lo, hi)] + [(None, None)]
    r = minimize(lambda z: z[-1], np.concatenate([xv, [t0]]), method='SLSQP', bounds=bnds, constraints=cons, options={'maxiter': 1000, 'ftol': 1e-12})
    x = r.x[:-1]
    F = Fv(x)
    _out('\nLocal minimum possible. Constraints satisfied.\n\n')
    outs = [_shape_like(x, shape), _r(F.reshape(-1, 1) if F.size > 1 else F), float(np.max(F)), 1.0 if r.success else 0.0]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---- boundary value problems
@bi('bvpinit')
def _b_bvpinit(x, yinit, params=None, nargout=1):
    xv = _vecx(x)
    if type(yinit) is MFunc:
        Y = np.column_stack([np.asarray(_n(yinit(_r(np.array(v)), nargout=1)), dtype=float).ravel() for v in xv])
    else:
        y0 = np.asarray(_n(yinit), dtype=float).ravel()
        Y = np.repeat(y0.reshape(-1, 1), xv.size, axis=1)
    f = {'x': _r(xv.reshape(1, -1)), 'y': _r(Y)}
    if params is not None:
        f['parameters'] = _r(np.asarray(_n(params), dtype=float).reshape(1, -1))
    return MStruct(f)

def _bvp(odefun, bcfun, solinit, opts=None, solver='bvp4c'):
    from scipy.integrate import solve_bvp
    x = _vecx(solinit.f['x'])
    Y = np.asarray(_n(solinit.f['y']), dtype=float)
    if Y.ndim == 1:
        Y = Y.reshape(1, -1)
    pars = _vecx(solinit.f['parameters']) if 'parameters' in solinit.f else None
    def f(xs, ys, p=None):
        out = np.zeros_like(ys)
        for j in range(xs.size):
            args = [float(xs[j]), _r(ys[:, j].reshape(-1, 1))]
            if p is not None:
                args.append(_r(np.asarray(p).reshape(1, -1)) if len(p) > 1 else float(p[0]))
            out[:, j] = np.asarray(_n(_callf(odefun, *args)), dtype=float).ravel()
        return out
    def bc(ya, yb, p=None):
        args = [_r(ya.reshape(-1, 1)), _r(yb.reshape(-1, 1))]
        if p is not None:
            args.append(_r(np.asarray(p).reshape(1, -1)) if len(p) > 1 else float(p[0]))
        return np.asarray(_n(_callf(bcfun, *args)), dtype=float).ravel()
    rtol = float(_f(_optv(opts, 'RelTol', 1e-3)))
    nmax = int(_f(_optv(opts, 'NMax', 1000)))
    if pars is not None:
        r = solve_bvp(lambda xs, ys, p: f(xs, ys, p), lambda ya, yb, p: bc(ya, yb, p), x, Y, p=pars, tol=rtol, max_nodes=nmax * 10)
    else:
        r = solve_bvp(f, bc, x, Y, tol=rtol, max_nodes=nmax * 10)
    if not r.success:
        raise MError('Unable to solve the collocation equations -- a singular Jacobian encountered or the maximum number of mesh points exceeded. (%s)' % r.message)
    sol = {'solver': solver, 'x': _r(r.x.reshape(1, -1)), 'y': _r(r.y), 'yp': _r(r.yp),
           'stats': MStruct({'nmeshpoints': float(r.x.size), 'maxres': float(np.max(r.rms_residuals)) if r.rms_residuals.size else 0.0})}
    if pars is not None:
        sol['parameters'] = _r(np.asarray(r.p).reshape(1, -1))
    return MStruct(sol, {'bvp': r.sol})

_BI['bvp4c'] = lambda odefun, bcfun, solinit, opts=None, nargout=1: _bvp(odefun, bcfun, solinit, opts, 'bvp4c')
_BI['bvp5c'] = lambda odefun, bcfun, solinit, opts=None, nargout=1: _bvp(odefun, bcfun, solinit, opts, 'bvp5c')

_deval0 = _BI.get('deval')
@bi('deval')
def _b_deval_bvp(sol, xint, idx=None, nargout=1):
    if type(sol) is MStruct and type(sol.h) is dict and 'bvp' in sol.h:
        xv = _vecx(xint)
        Y = sol.h['bvp'](xv)
        if idx is not None:
            Y = Y[[int(i) - 1 for i in _flat(idx)], :]
        return _r(Y)
    if _deval0 is None:
        raise MError('deval: unsupported solution structure.')
    return _deval0(sol, xint, *([idx] if idx is not None else []), nargout=nargout)

@bi('bvpset')
def _b_bvpset(*a, nargout=1):
    return MStruct({_s(a[i]): a[i + 1] for i in range(0, len(a) - 1, 2)})

# ---- interpolation
def _makima_fn(x, y):
    x = np.asarray(x, dtype=float); y = np.asarray(y, dtype=float)
    n = x.size
    dx = np.diff(x)
    m = np.diff(y) / dx
    mm = np.concatenate([[3 * m[0] - 2 * m[1] if n > 2 else m[0], 2 * m[0] - m[1] if n > 2 else m[0]], m,
                         [2 * m[-1] - m[-2] if n > 2 else m[-1], 3 * m[-1] - 2 * m[-2] if n > 2 else m[-1]]])
    d = np.zeros(n)
    for i in range(n):
        m1, m2, m3, m4 = mm[i], mm[i + 1], mm[i + 2], mm[i + 3]
        w1 = abs(m4 - m3) + abs(m4 + m3) / 2
        w2 = abs(m2 - m1) + abs(m2 + m1) / 2
        d[i] = 0.0 if w1 + w2 == 0 else (w1 * m2 + w2 * m3) / (w1 + w2)
    from scipy.interpolate import CubicHermiteSpline
    return CubicHermiteSpline(x, y, d, extrapolate=True)

@bi('makima')
def _b_makima(x, y, xq=None, nargout=1):
    xv = _vecx(x); yv = _vecx(y)
    order = np.argsort(xv)
    sp_ = _makima_fn(xv[order], yv[order])
    if xq is None:
        return _pp_from_scipy(sp_)
    XQ = np.asarray(_n(xq), dtype=float)
    return _r(sp_(XQ))

def _pp_from_scipy(sp_):
    c = np.asarray(sp_.c)          # (k, m) or (k, m, d): descending powers
    br = np.asarray(sp_.x)
    if c.ndim == 3:
        k, m, d = c.shape
        coefs = c.transpose(1, 2, 0).reshape(m * d, k)    # rows: piece-major, component fastest
        return MStruct({'form': 'pp', 'breaks': _r(br.reshape(1, -1)), 'coefs': _r(coefs), 'pieces': float(m), 'order': float(k), 'dim': float(d)})
    return MStruct({'form': 'pp', 'breaks': _r(br.reshape(1, -1)), 'coefs': _r(c.T.copy()), 'pieces': float(c.shape[1]), 'order': float(c.shape[0]), 'dim': 1.0})

_spline0 = _BI['spline']
@bi('spline')
def _b_spline_pp(x, y, xq=None, nargout=1):
    if xq is None:
        from scipy.interpolate import CubicSpline
        xv = _vecx(x)
        Ym = np.asarray(_n(y), dtype=float)
        if Ym.ndim == 2 and min(Ym.shape) > 1:
            if Ym.shape[1] == xv.size + 2:
                sp_ = CubicSpline(xv, Ym[:, 1:-1].T, bc_type=((1, Ym[:, 0]), (1, Ym[:, -1])))
            else:
                sp_ = CubicSpline(xv, Ym.T, bc_type='not-a-knot')
            return _pp_from_scipy(sp_)
        yv = _vecx(y)
        if yv.size == xv.size + 2:
            sp_ = CubicSpline(xv, yv[1:-1], bc_type=((1, yv[0]), (1, yv[-1])))
        else:
            sp_ = CubicSpline(xv, yv, bc_type='not-a-knot')
        return _pp_from_scipy(sp_)
    return _spline0(x, y, xq, nargout=nargout)

_pchip0 = _BI['pchip']
@bi('pchip')
def _b_pchip_pp(x, y, xq=None, nargout=1):
    if xq is None:
        from scipy.interpolate import PchipInterpolator
        return _pp_from_scipy(PchipInterpolator(_vecx(x), _vecx(y)))
    return _pchip0(x, y, xq, nargout=nargout)

@bi('mkpp')
def _b_mkpp(breaks, coefs, d=1.0, nargout=1):
    br = _vecx(breaks)
    C = np.atleast_2d(np.asarray(_n(coefs), dtype=float))
    return MStruct({'form': 'pp', 'breaks': _r(br.reshape(1, -1)), 'coefs': _r(C), 'pieces': float(br.size - 1), 'order': float(C.shape[1]), 'dim': float(_f(d))})

@bi('unmkpp')
def _b_unmkpp(pp, nargout=1):
    outs = [pp.f['breaks'], pp.f['coefs'], pp.f['pieces'], pp.f['order'], pp.f['dim']]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('ppval')
def _b_ppval(pp, xq, nargout=1):
    br = _vecx(pp.f['breaks'])
    C = np.atleast_2d(np.asarray(_n(pp.f['coefs']), dtype=float))
    d = int(_f(pp.f.get('dim', 1.0)))
    XQ = np.asarray(_n(xq), dtype=float)
    flat = XQ.ravel(order='F')
    idx = np.clip(np.searchsorted(br, flat, side='right') - 1, 0, br.size - 2)
    t = flat - br[idx]
    k = C.shape[1]
    out = np.zeros((d, flat.size))
    for comp in range(d):
        rows = idx * d + comp
        v = np.zeros_like(flat)
        for j in range(k):
            v = v * t + C[rows, j]
        v[np.isnan(flat)] = np.nan
        out[comp] = v
    if d == 1:
        return _r(out[0].reshape(XQ.shape, order='F'))
    return _r(out if flat.size > 1 or True else out)

def _makima_nd(grids, V, p, extrap=np.nan):
    arr = V
    for d in range(len(grids) - 1, -1, -1):
        g = grids[d]
        if np.isfinite(extrap) is False and (p[d] < g[0] or p[d] > g[-1]):
            return extrap
        if (p[d] < g[0] - 1e-12 or p[d] > g[-1] + 1e-12) and not (isinstance(extrap, float) and np.isnan(extrap) is False):
            return extrap
        moved = np.moveaxis(arr, d, -1)
        flat = moved.reshape(-1, moved.shape[-1])
        vals = np.array([_makima_fn(g, row)(p[d]) for row in flat])
        arr = vals.reshape(moved.shape[:-1])
    return float(arr)

@bi('interpn')
def _b_interpn(*a, nargout=1):
    from scipy.interpolate import RegularGridInterpolator
    a = list(a)
    method, extrap = 'linear', np.nan
    if a and type(a[-1]) is str:
        method = _s(a.pop()).lower()
    elif len(a) >= 2 and type(a[-2]) is str:
        extrap = float(_f(a.pop())); method = _s(a.pop()).lower()
    if a and np.asarray(_n(a[0])).ndim >= 2 and len(a) == np.asarray(_n(a[0])).ndim + 1:
        V0 = np.asarray(_n(a[0]), dtype=float)
        a = [_r(np.arange(1, V0.shape[d] + 1, dtype=float)) for d in range(V0.ndim)] + list(a)
    k = (len(a) - 1) // 2
    grids_in, V, Q = a[:k], np.asarray(_n(a[k]), dtype=float), a[k + 1:]
    grids = []
    for d, G in enumerate(grids_in):
        Ga = np.asarray(_n(G), dtype=float)
        if Ga.ndim >= 2 and Ga.size > max(Ga.shape):
            idx = [0] * Ga.ndim; idx[d] = slice(None)
            grids.append(Ga[tuple(idx)].ravel())
        else:
            grids.append(Ga.ravel())
    if method == 'makima':
        QA = np.broadcast_arrays(*[np.asarray(_n(q), dtype=float) for q in Q])
        pts = np.stack([q.ravel(order='F') for q in QA], axis=-1)
        Vg = V.reshape([g.size for g in grids], order='F') if V.ndim == 1 else V
        out = np.array([_makima_nd(grids, Vg, p_, extrap) for p_ in pts])
        return _r(out.reshape(QA[0].shape, order='F'))
    m = {'linear': 'linear', 'nearest': 'nearest', 'cubic': 'cubic', 'spline': 'cubic', 'pchip': 'pchip'}.get(method, 'linear')
    f = RegularGridInterpolator(tuple(grids), V.reshape([g.size for g in grids], order='F') if V.ndim == 1 else V, method=m, bounds_error=False, fill_value=extrap)
    QA = np.broadcast_arrays(*[np.asarray(_n(q), dtype=float) for q in Q])
    pts = np.stack([q.ravel(order='F') for q in QA], axis=-1)
    return _r(f(pts).reshape(QA[0].shape, order='F'))

@bi('interp3')
def _b_interp3(*a, nargout=1):
    a = list(a)
    method = 'linear'; extrap = None
    if a and type(a[-1]) is str:
        method = _s(a.pop())
    elif len(a) >= 2 and type(a[-2]) is str:
        extrap = a.pop(); method = _s(a.pop())
    if len(a) == 4:
        V0 = np.asarray(_n(a[0]), dtype=float)
        X, Y, Z = np.meshgrid(np.arange(1, V0.shape[1] + 1.0), np.arange(1, V0.shape[0] + 1.0), np.arange(1, V0.shape[2] + 1.0))
        a = [X, Y, Z] + list(a)
    X, Y, Z, V, Xq, Yq, Zq = a
    Va = np.asarray(_n(V), dtype=float)
    Xa, Ya, Za = (np.asarray(_n(q), dtype=float) for q in (X, Y, Z))
    xg = Xa[0, :, 0] if Xa.ndim == 3 else Xa.ravel()
    yg = Ya[:, 0, 0] if Ya.ndim == 3 else Ya.ravel()
    zg = Za[0, 0, :] if Za.ndim == 3 else Za.ravel()
    args = [_r(yg), _r(xg), _r(zg), _r(Va), Yq, Xq, Zq, method] + ([extrap] if extrap is not None else [])
    return _b_interpn(*args)

@bi('scatteredInterpolant')
def _b_scatteredInterpolant(*a, nargout=1):
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, CloughTocher2DInterpolator
    a = list(a)
    method = 'linear'
    strs = [x for x in a if type(x) is str]
    a = [x for x in a if type(x) is not str]
    if strs:
        method = _s(strs[0]).lower()
    if len(a) == 2:
        P = np.asarray(_n(a[0]), dtype=float); v = _vecx(a[1])
    else:
        P = np.column_stack([_vecx(c) for c in a[:-1]]); v = _vecx(a[-1])
    if method == 'nearest':
        fn = NearestNDInterpolator(P, v)
    elif method == 'natural' and P.shape[1] == 2:
        fn = CloughTocher2DInterpolator(P, v)
    else:
        lin = LinearNDInterpolator(P, v)
        near = NearestNDInterpolator(P, v)
        extrap = (_s(strs[1]).lower() if len(strs) > 1 else ('nearest' if method == 'nearest' else 'linear'))
        Pts, vals = P.copy(), v.copy()
        def fn(pts, lin=lin, near=near, extrap=extrap):
            pts = np.atleast_2d(pts)
            r = lin(pts)
            bad = np.isnan(r)
            if np.any(bad) and extrap == 'nearest':
                r[bad] = near(pts[bad])
            elif np.any(bad) and extrap != 'none':
                # linear extrapolation: local least-squares plane through the nearest data points
                k = min(len(vals), 3 * (Pts.shape[1] + 1))
                for i in np.nonzero(bad)[0]:
                    d2 = np.sum((Pts - pts[i]) ** 2, axis=1)
                    nb = np.argsort(d2)[:k]
                    X = np.column_stack([np.ones(k), Pts[nb]])
                    coef, *_ = np.linalg.lstsq(X, vals[nb], rcond=None)
                    r[i] = coef[0] + pts[i] @ coef[1:]
            return r
    obj = object.__new__(MGridInterp)
    obj.grids = [P[:, k] for k in range(P.shape[1])]
    obj.values = v
    obj.method = method
    obj.extrap = 'linear'
    obj.f = fn
    return obj

# ---- fft and filters
def _fftdim(X, n, dim):
    A = np.asarray(_n(X))
    if A.ndim == 0:
        A = A.reshape(1, 1)
    ax = (0 if A.shape[0] != 1 else 1) if dim is None else int(_f(dim)) - 1
    nn = None if n is None or (type(n) is np.ndarray and n.size == 0) else int(_f(n))
    return A, nn, ax

def _cplx(r):
    return _r(r)

@bi('fft')
def _b_fft(X, n=None, dim=None, nargout=1):
    A, nn, ax = _fftdim(X, n, dim)
    return _cplx(np.fft.fft(A, n=nn, axis=ax))

@bi('ifft')
def _b_ifft(X, n=None, dim=None, *rest, nargout=1):
    flags = [r for r in (n, dim) + rest if type(r) is str]
    sym = any(_s(r).lower() == 'symmetric' for r in flags)
    if type(n) is str: n = None
    if type(dim) is str: dim = None
    A, nn, ax = _fftdim(X, n, dim)
    r = np.fft.ifft(A, n=nn, axis=ax)
    if not sym and nn is None:
        sym = _conjsym(np.moveaxis(np.asarray(A, dtype=complex), ax, 0), (0,))
    return _r(r.real if sym else r)

def _conjsym(B, axes):
    C = B
    for ax in axes:
        C = np.roll(np.flip(C, axis=ax), 1, axis=ax)
    C = np.conj(C)
    scale = float(np.max(np.abs(B))) if B.size else 0.0
    return bool(np.all(np.abs(B - C) <= 1e-12 * max(scale, 1e-300)))

@bi('fft2')
def _b_fft2(X, m=None, n=None, nargout=1):
    A = np.asarray(_n(X))
    s = None if m is None else (int(_f(m)), int(_f(n)))
    return _r(np.fft.fft2(A, s=s))

@bi('ifft2')
def _b_ifft2(X, m=None, n=None, nargout=1):
    A = np.asarray(_n(X))
    s = None if m is None or type(m) is str else (int(_f(m)), int(_f(n)))
    r = np.fft.ifft2(A, s=s)
    if (type(m) is str and _s(m).lower() == 'symmetric') or (s is None and _conjsym(np.asarray(A, dtype=complex), (0, 1))):
        r = r.real
    return _r(r)

if 'fftshift' not in _BI:
    _BI['fftshift'] = lambda X, dim=None, nargout=1: _r(np.fft.fftshift(np.asarray(_n(X)), axes=None if dim is None else int(_f(dim)) - 1))
    _BI['ifftshift'] = lambda X, dim=None, nargout=1: _r(np.fft.ifftshift(np.asarray(_n(X)), axes=None if dim is None else int(_f(dim)) - 1))

@bi('filtfilt')
def _b_filtfilt(b, a, x, nargout=1):
    from scipy.signal import filtfilt
    bv, av = _vecx(b), _vecx(a)
    X = np.asarray(_n(x), dtype=float)
    row = X.ndim == 2 and X.shape[0] == 1
    Y = X.T if row else X
    nf = max(bv.size, av.size)
    r = filtfilt(bv, av, Y, axis=0, padtype='odd', padlen=3 * (nf - 1))
    return _r(r.T if row else r)

# ---- containers.Map (a handle object)
class MMap(object):
    __slots__ = ('d', 'ktype', 'vtype')
    def __init__(self, ktype='char', vtype='any'):
        self.d = {}
        self.ktype = ktype
        self.vtype = vtype

def _mkey(M, k):
    if M.ktype == 'char':
        if type(k) is not str:
            raise MError("Specified key type does not match the type expected for this container.")
        return k
    if type(k) is str:
        raise MError("Specified key type does not match the type expected for this container.")
    return float(_f(k))

def _map_ctor(*a, nargout=1):
    a = list(a)
    opts = {}
    i = 0
    pos = []
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() in ('keytype', 'valuetype', 'uniformvalues') and i + 1 < len(a) and (len(a) - i) % 2 == 0:
            opts[_s(a[i]).lower()] = a[i + 1]; i += 2; continue
        pos.append(a[i]); i += 1
    kt = _s(opts.get('keytype', 'char'))
    vt = _s(opts.get('valuetype', 'any'))
    M = MMap(kt, vt)
    if pos:
        ks, vs = pos[0], pos[1] if len(pos) > 1 else None
        if type(ks) is MCell:
            klist = list(ks.a.ravel(order='F'))
            vlist = list(vs.a.ravel(order='F')) if type(vs) is MCell else [vs] * len(klist) if len(klist) == 1 else list(_flat(vs))
        else:
            klist = [ks] if type(ks) is str else [float(v) for v in _flat(ks)]
            vlist = [vs] if len(klist) == 1 else (list(vs.a.ravel(order='F')) if type(vs) is MCell else [float(v) for v in _flat(vs)])
        if type(klist[0]) is not str:
            M.ktype = 'double' if 'keytype' not in opts else kt
        if len(klist) != len(vlist):
            raise MError('The number of keys and values must be the same.')
        for k, v in zip(klist, vlist):
            M.d[_mkey(M, k)] = _mapval(v)
        if 'valuetype' not in opts and vlist and all(isinstance(v, float) for v in vlist):
            M.vtype = 'double'
        if 'valuetype' not in opts and vlist and all(type(v) is str for v in vlist):
            M.vtype = 'char'
    return M

@bi('containers')
def _b_containers(*a, nargout=1):
    return MStruct({'Map': MFunc(_map_ctor, '@containers.Map', -1)})

def _map_sorted_keys(M):
    return sorted(M.d.keys())

_idx_mp0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MMap:
        if type(args) is not list:
            args = args(np.zeros((1, 1)))
        if len(args) != 1:
            raise MError('Only one level of indexing is supported by a containers.Map.')
        k = _mkey(A, args[0])
        if k not in A.d:
            raise MError("The specified key is not present in this container.")
        return _mapval(A.d[k])
    return _idx_mp0(A, args, nargout)

def _mapval(v):
    if isinstance(v, (np.floating, np.integer)) and not isinstance(v, bool):
        return float(v)
    if type(v) is np.ndarray and v.ndim == 0:
        return float(v)
    return v

_assign_val_mp0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) is MMap:
        if type(args) is not list:
            args = args(np.zeros((1, 1)))
        A.d[_mkey(A, args[0])] = _mapval(rhs)
        return A
    return _assign_val_mp0(A, args, rhs, own)

_cp_mp0 = _cp
def _cp(x):
    if type(x) is MMap:
        return x               # handle semantics
    return _cp_mp0(x)

_fld_mp0 = _fld
def _fld(S, name):
    if type(S) is MMap:
        nm = _s(name)
        if nm == 'Count':
            return float(len(S.d))
        if nm == 'KeyType':
            return S.ktype
        if nm == 'ValueType':
            return S.vtype
        if nm == 'keys':
            return _map_keys(S)
        if nm == 'values':
            return _map_values(S)
        if nm == 'isKey':
            return MFunc(lambda k, nargout=1: _map_iskey(S, k), '@isKey', 1)
        if nm == 'remove':
            return MFunc(lambda k, nargout=1: _map_remove(S, k), '@remove', 1)
        if nm == 'length':
            return float(len(S.d))
        raise MError("Unrecognized property '%s' for class 'containers.Map'." % nm)
    return _fld_mp0(S, name)

_class_mp0 = _class
def _class(x):
    if type(x) is MMap:
        return 'containers.Map'
    return _class_mp0(x)

_shape_mp0 = _shape
def _shape(x):
    if type(x) is MMap:
        return (len(x.d), 1)
    return _shape_mp0(x)

_dispstr_mp0 = _dispstr
def _dispstr(name, x):
    if type(x) is MMap:
        return '%s = \n\n  Map with properties:\n\n        Count: %d\n      KeyType: %s\n    ValueType: %s\n\n' % (name, len(x.d), x.ktype, x.vtype)
    return _dispstr_mp0(name, x)

_ws_value_mp0 = _ws_value
def _ws_value(v):
    if type(v) is MMap:
        return '%d×1 Map' % len(v.d)
    return _ws_value_mp0(v)

_summ_mp0 = _summ
def _summ(v, inner=False):
    if type(v) is MMap:
        return '%s containers.Map' % ('1×1')
    return _summ_mp0(v, inner)

def _map_on(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and type(a[0]) is MMap:
            return fn(*a, nargout=nargout)
        if base is None:
            raise MError('%s: unsupported input.' % name)
        return base(*a, nargout=nargout)
    _BI[name] = w

def _map_keys(M, nargout=1):
    ks = _map_sorted_keys(M)
    c = np.empty((1, len(ks)), dtype=object)
    for i, k in enumerate(ks):
        c[0, i] = k
    return MCell(c)

def _map_values(M, keys=None, nargout=1):
    ks = _map_sorted_keys(M) if keys is None else [_mkey(M, k) for k in keys.a.ravel(order='F')]
    c = np.empty((1, len(ks)), dtype=object)
    for i, k in enumerate(ks):
        if k not in M.d:
            raise MError("The specified key is not present in this container.")
        c[0, i] = _mapval(M.d[k])
    return MCell(c)

def _map_iskey(M, k, nargout=1):
    if type(k) is MCell:
        return _r(np.array([[(_mkey(M, x) in M.d) for x in k.a.ravel(order='F')]]).reshape(k.a.shape))
    return _mkey(M, k) in M.d

def _map_remove(M, k, nargout=1):
    ks = [k] if type(k) is not MCell else list(k.a.ravel(order='F'))
    for x in ks:
        kk = _mkey(M, x)
        if kk not in M.d:
            raise MError("The specified key is not present in this container.")
        del M.d[kk]
    return M

_map_on('keys', _map_keys)
_map_on('values', _map_values)
_map_on('isKey', _map_iskey)
_map_on('remove', _map_remove)
_map_on('length', lambda M, nargout=1: float(len(M.d)))
_map_on('numel', lambda M, nargout=1: float(len(M.d)))
_map_on('isempty', lambda M, nargout=1: len(M.d) == 0)
_map_on('isobject', lambda M, nargout=1: True)

_init_ns()
_NS['MMap'] = MMap
