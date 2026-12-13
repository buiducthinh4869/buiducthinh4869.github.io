
# =====================================================================================
# DYNARE-MINI: SECOND-ORDER PERTURBATION (stoch_simul(order=2))
#   y_t = ys + 0.5*ghs2 + ghx*s_t + ghu*u_t + 0.5*(ghxx*(s⊗s) + 2*ghxu*(s⊗u) + ghuu*(u⊗u))
#   s_t = deviations of the state variables (those appearing with a lag) at t-1
# =====================================================================================
def _dyn_hessian(M):
    """F_ww at the steady state: list of n sparse dicts {(a, b): value} over w = [y(+1); y; y(-1); u]"""
    sp = _sy()
    n, ne = len(M.dyn_endo), len(M.exo)
    wsyms = list(M.sym_p) + list(M.sym_0) + list(M.sym_m) + list(M.sym_e)
    pos = {s: i for i, s in enumerate(wsyms)}
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    pt = {}
    for i in range(n):
        for s in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            pt[s] = float(M.ys[i])
    for e in M.sym_e:
        pt[e] = 0.0
    H = []
    for eq in M.res:
        e = eq.xreplace(pv)
        vs = [s for s in e.free_symbols if s in pos]
        d = {}
        for a_i, a in enumerate(vs):
            da = sp.diff(e, a)
            if da == 0:
                continue
            for b in vs[a_i:]:
                dab = sp.diff(da, b)
                if dab == 0:
                    continue
                v = complex(sp.N(dab.xreplace(pt)))
                if abs(v.imag) > 1e-10 or not np.isfinite(v.real):
                    _dyn_err('second derivatives are not finite at the steady state')
                if v.real != 0.0:
                    d[(pos[a], pos[b])] = v.real
                    if a != b:
                        d[(pos[b], pos[a])] = v.real
        H.append(d)
    return H

def _dyn_order2(M):
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    if M.bk != 'ok':
        _dyn_print_check(M)
        _dyn_err('Blanchard-Kahn conditions are not satisfied; the model has no unique stable solution.')
    fp, f0, fm, fe = _dyn_jacobians(M)
    n, ne = fp.shape[0], fe.shape[1]
    P, Qm = M.P, M.Q
    states = [i for i in range(n) if np.any(fm[:, i] != 0)]
    ns = len(states)
    nz = ns + ne
    S = np.zeros((ns, n))
    S[np.arange(ns), states] = 1.0
    gz = np.hstack([P[:, states], Qm])                     # n x nz
    Mz = np.vstack([S @ gz, np.zeros((ne, nz))])           # dz'/dz
    Es = np.zeros((n, nz)); Es[states, np.arange(ns)] = 1.0
    Eu = np.hstack([np.zeros((ne, ns)), np.eye(ne)])
    wz = np.vstack([gz @ Mz, gz, Es, Eu])                  # (3n+ne) x nz
    Hs = _dyn_hessian(M)
    # D = -F_ww (wz ⊗ wz): n x nz^2
    D = np.zeros((n, nz * nz))
    for k, d in enumerate(Hs):
        if not d:
            continue
        acc = np.zeros((nz, nz))
        for (a, b), v in d.items():
            acc += v * np.outer(wz[a], wz[b])
        D[k] = -acc.reshape(-1)                            # row-major: index z_i * nz + z_j
    gs = gz[:, :ns]
    A = f0 + fp @ gs @ S
    C = np.kron(Mz, Mz)                                    # (z⊗z) -> (z'⊗z') with the same row-major index
    # A X + fp X C = D,  X: n x nz^2   ->  (I ⊗ A + C^T ⊗ fp) vec(X) = vec(D)   (column-major vec)
    K = np.kron(np.eye(nz * nz), A) + np.kron(C.T, fp)
    try:
        gzz = np.linalg.solve(K, D.reshape(-1, order='F')).reshape(n, nz * nz, order='F')
    except np.linalg.LinAlgError:
        _dyn_err('the second-order system is singular')
    # g_sigma_sigma
    Sig = _dyn_sigma(M)
    vecS = Sig.reshape(-1)
    guu = gzz.reshape(n, nz, nz)[:, ns:, ns:].reshape(n, ne * ne)
    rhs = fp @ (guu @ vecS)
    gu = gz[:, ns:]
    Hpp = np.zeros(n)
    for k, d in enumerate(Hs):
        s_ = 0.0
        for (a, b), v in d.items():
            if a < n and b < n:
                s_ += v * (gu[a] @ Sig @ gu[b])
        Hpp[k] = s_
    rhs = rhs + Hpp
    ghs2 = -np.linalg.solve(fp + f0 + fp @ gs @ S, rhs)
    G3 = gzz.reshape(n, nz, nz)
    M.o2 = {
        'states': states, 'ns': ns, 'nz': nz, 'gz': gz, 'gzz': gzz, 'ghs2': ghs2, 'S': S,
        'ghx': gz[:, :ns], 'ghu': gz[:, ns:],
        'ghxx': G3[:, :ns, :ns].reshape(n, ns * ns), 'ghxu': G3[:, :ns, ns:].reshape(n, ns * ne), 'ghuu': G3[:, ns:, ns:].reshape(n, ne * ne),
    }
    return M.o2

def _dyn_o2_step(o2, s, u, pruned=None):
    """one step of the second-order decision rule in deviations; s = state deviations at t-1"""
    z = np.concatenate([s, u])
    y = o2['gz'] @ z + 0.5 * (o2['gzz'] @ np.kron(z, z)) + 0.5 * o2['ghs2']
    return y

def _dyn_o2_simulate(M, E, y0=None, pruning=False):
    """E: T x ne shocks; returns n x T deviations from the deterministic steady state"""
    o2 = M.o2
    n = len(M.dyn_endo)
    T = E.shape[0]
    st = o2['states']
    out = np.zeros((n, T))
    yprev = np.zeros(n) if y0 is None else y0.copy()
    if not pruning:
        for t in range(T):
            y = _dyn_o2_step(o2, yprev[st], E[t])
            out[:, t] = y
            yprev = y
        return out
    yf = np.zeros(n); ys_ = np.zeros(n)
    gs = o2['gz'][:, :o2['ns']]
    for t in range(T):
        zf = np.concatenate([yf[st], E[t]])
        yf_new = o2['gz'] @ zf
        ys_new = gs @ ys_[st] + 0.5 * (o2['gzz'] @ np.kron(zf, zf)) + 0.5 * o2['ghs2']
        yf, ys_ = yf_new, ys_new
        out[:, t] = yf + ys_
    return out

def _dyn_o2_mean(M):
    """mean of the pruned second-order approximation (deviation from the steady state)"""
    from scipy.linalg import solve_discrete_lyapunov
    o2 = M.o2
    n = len(M.dyn_endo)
    st, ns, nz = o2['states'], o2['ns'], o2['nz']
    Sig = M.Sigma_e
    V = solve_discrete_lyapunov(M.P, M.Q @ Sig @ M.Q.T)
    Ezz = np.zeros((nz, nz))
    Ezz[:ns, :ns] = V[np.ix_(st, st)]
    Ezz[ns:, ns:] = Sig
    gs = o2['gz'][:, :ns]
    rhs = 0.5 * (o2['gzz'] @ Ezz.reshape(-1)) + 0.5 * o2['ghs2']
    A = np.eye(n) - gs @ o2['S']
    return np.linalg.solve(A, rhs)

def _dyn_o2_print_policy(M, vl, vi):
    o2 = M.o2
    st, ns, nz = o2['states'], o2['ns'], o2['nz']
    names = ['%s(-1)' % M.dyn_endo[i] for i in st] + list(M.exo)
    rows, data = [], []
    rows.append('Constant')
    data.append(M.ys[vi] + 0.5 * o2['ghs2'][vi])
    rows.append('(correction)')
    data.append(0.5 * o2['ghs2'][vi])
    for k in range(nz):
        rows.append(names[k])
        data.append(o2['gz'][vi, k])
    G3 = o2['gzz'].reshape(-1, nz, nz)
    for i in range(nz):
        for j in range(i, nz):
            c = 0.5 * G3[vi, i, j] if i == j else G3[vi, i, j]
            if np.all(np.abs(c) < 1e-14):
                continue
            rows.append('%s,%s' % (names[i], names[j]))
            data.append(c)
    _out(_dyn_table('POLICY AND TRANSITION FUNCTIONS', rows, vl, np.array(data), '%12.6f'))

def _dyn_stoch_simul2(M, opts, varlist):
    irf = int(float(opts.get('irf', 40)))
    periods = int(float(opts.get('periods', 0)))
    drop = int(float(opts.get('drop', 100)))
    replic = int(float(opts.get('replic', 50)))
    pruning = 'pruning' in opts
    noprint = 'noprint' in opts
    nograph = 'nograph' in opts or 'nodisplay' in opts
    if not hasattr(M, 'ys'):
        _dyn_steady(M)
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    _dyn_sigma(M)
    _dyn_order2(M)
    o2 = M.o2
    vl = [v for v in _dyn_names(varlist)] if varlist.strip() else list(M.endo)
    vi = [M.endo.index(v) for v in vl if v in M.endo]
    # first-order part of the output (summary, covariance, moments) without its policy table, IRFs and simulation
    o1 = dict(opts)
    o1['order'] = '1'; o1['nograph'] = True; o1['irf'] = '0'; o1['periods'] = '0'
    if periods > 0:
        o1['nomoments'] = True
    try:
        M.mean2 = M.ys + _dyn_o2_mean(M)
    except Exception:
        M.mean2 = None
    M.skip_policy = True
    if not noprint:
        _out('\nMODEL SUMMARY\n\n  Number of variables:         %d\n  Number of stochastic shocks: %d\n  Number of state variables:   %d\n  Number of jumpers:           %d\n  Number of static variables:  %d\n\n'
             % (len(M.endo), len(M.exo), M.nstate, M.nfwd, M.nstatic))
        if M.exo:
            _out(_dyn_table('MATRIX OF COVARIANCE OF EXOGENOUS SHOCKS', M.exo, M.exo, M.Sigma_e, '%12.6f'))
        _dyn_o2_print_policy(M, vl, vi)
        if periods == 0 and 'nomoments' not in opts:
            _out('Note: means are second-order accurate (pruned approximation); variances, correlations and\nautocorrelations are those of the first-order approximation.\n\n')
    M.quiet_header = True
    _dyn_stoch_simul1(M, o1, varlist)
    M.quiet_header = False
    M.skip_policy = False
    # generalized impulse responses (average over replic draws), starting at the deterministic steady state
    L = _dyn_chol(M.Sigma_e)
    irfs = {}
    n = len(M.dyn_endo)
    if irf > 0:
        for j in range(len(M.exo)):
            if not np.any(L[:, j] != 0):
                continue
            acc = np.zeros((n, irf))
            for r in range(replic):
                E = _R.rs.standard_normal((irf, len(M.exo))) @ L.T
                E1 = E.copy(); E1[0] += L[:, j]
                acc += _dyn_o2_simulate(M, E1, pruning=pruning) - _dyn_o2_simulate(M, E, pruning=pruning)
            acc /= replic
            plotted = []
            for i in vi:
                r_ = acc[i]
                irfs['%s_%s' % (M.endo[i], M.exo[j])] = _r(r_.reshape(1, -1))
                if np.max(np.abs(r_)) > 1e-10:
                    plotted.append((M.endo[i], r_))
            if not nograph and plotted:
                for start in range(0, len(plotted), 9):
                    chunk = plotted[start:start + 9]
                    nr, nc = _pltorg(len(chunk))
                    _BI['figure']('Name', 'Orthogonalized shock to %s (order 2, generalized IRF)' % M.exo[j], nargout=0)
                    for k, (name, r_) in enumerate(chunk):
                        _BI['subplot'](float(nr), float(nc), float(k + 1), nargout=0)
                        xs = np.arange(1, irf + 1, dtype=float).reshape(1, -1)
                        _BI['plot'](xs, r_.reshape(1, -1), '-k', 'LineWidth', 1.0, nargout=0)
                        _BI['hold']('on', nargout=0)
                        _BI['plot'](np.array([[1.0, float(irf)]]), np.array([[0.0, 0.0]]), '-r', 'LineWidth', 0.5, nargout=0)
                        _BI['hold']('off', nargout=0)
                        _BI['xlim'](np.array([[1.0, float(irf)]]), nargout=0)
                        _BI['title'](name.replace('_', '\\_'), nargout=0)
    M.out['irfs'] = irfs
    # simulation with the second-order decision rule
    if periods > 0:
        T = periods + drop
        E = _R.rs.standard_normal((T, len(M.exo))) @ L.T if M.exo else np.zeros((T, 0))
        sim = _dyn_o2_simulate(M, E, pruning=pruning)[:, drop:] + M.ys.reshape(-1, 1)
        if not np.all(np.isfinite(sim)) or np.max(np.abs(sim)) > 1e10:
            _warn('The second-order simulation explodes; try the pruning option: stoch_simul(order=2, pruning, ...).')
        M.out['sim'] = sim
        if not noprint and 'nomoments' not in opts:
            Y = sim[vi]
            from scipy import stats as _ss
            data = np.column_stack([Y.mean(axis=1), Y.std(axis=1), Y.var(axis=1), _ss.skew(Y, axis=1), _ss.kurtosis(Y, axis=1, fisher=True)])
            _out(_dyn_table('MOMENTS OF SIMULATED VARIABLES', vl, ['MEAN', 'STD. DEV.', 'VARIANCE', 'SKEWNESS', 'KURTOSIS'], data))
            if 'nocorr' not in opts:
                _out(_dyn_table('CORRELATION OF SIMULATED VARIABLES', vl, vl, np.atleast_2d(np.corrcoef(Y))))
        for i, v in enumerate(M.endo):
            _BASE[v] = _r(sim[i].reshape(-1, 1))
    M.out['res_oo']['mean2'] = M.mean2

_dyn_stoch_simul1 = _dyn_stoch_simul
def _dyn_stoch_simul(M, opts, varlist):
    order = int(float(opts.get('order', 1)))
    if order == 2:
        return _dyn_stoch_simul2(M, opts, varlist)
    if order > 2:
        _dyn_err('only order=1 and order=2 are available in this simulator.')
    M.o2 = None
    return _dyn_stoch_simul1(M, opts, varlist)

_dyn_workspace_o20 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_o20(M)
    o2 = getattr(M, 'o2', None)
    oo = _BASE.get('oo_')
    if o2 and oo is not None:
        dr = oo.f.get('dr')
        if type(dr) is MStruct:
            for k in ('ghx', 'ghu', 'ghxx', 'ghxu', 'ghuu'):
                dr.f[k] = _r(o2[k])
            dr.f['ghs2'] = _r(o2['ghs2'].reshape(-1, 1))
            dr.f['state_var'] = _r((np.array(o2['states'], dtype=float) + 1).reshape(1, -1))
        mean2 = getattr(M, 'mean2', None)
        if mean2 is not None:
            oo.f['mean'] = _r(np.asarray(mean2).reshape(-1, 1))

_init_ns()
