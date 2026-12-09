
# =====================================================================================
# DYNARE-MINI: KALMAN SMOOTHER, calib_smoother, shock_decomposition
# =====================================================================================
def _kalman_smoother(P, Q, S, ys, obs_idx, Y, prefilter=False):
    """Rauch-Tung-Striebel smoother for x_t = P x_{t-1} + Q e_t, z_t = ys_obs + x_t[obs] (no measurement error).
    returns smoothed states (n x T), smoothed shocks (ne x T), smoothed initial state x_0"""
    from scipy.linalg import solve_discrete_lyapunov
    n = P.shape[0]
    QSQ = Q @ S @ Q.T
    V = solve_discrete_lyapunov(P, QSQ)
    V = (V + V.T) / 2
    T = Y.shape[0]
    oi = np.array(obs_idx)
    mu = np.zeros(len(obs_idx)) if prefilter else ys[obs_idx]
    a_pred = np.zeros((T, n)); P_pred = np.zeros((T, n, n))
    a_filt = np.zeros((T, n)); P_filt = np.zeros((T, n, n))
    a = np.zeros(n); Pt = P @ V @ P.T + QSQ                     # x_1 | nothing (x_0 ~ N(0, V))
    for t in range(T):
        a_pred[t], P_pred[t] = a, Pt
        y = Y[t]; ok = ~np.isnan(y)
        if np.any(ok):
            idx = oi[ok]
            v = y[ok] - mu[ok] - a[idx]
            F = Pt[np.ix_(idx, idx)]
            K = np.linalg.lstsq(F, Pt[idx, :], rcond=None)[0].T
            a = a + K @ v
            Pt = Pt - K @ Pt[idx, :]
        a_filt[t], P_filt[t] = a, (Pt + Pt.T) / 2
        a = P @ a
        Pt = P @ Pt @ P.T + QSQ
    xs = np.zeros((T, n))
    xs[-1] = a_filt[-1]
    for t in range(T - 2, -1, -1):
        J = P_filt[t] @ P.T @ np.linalg.pinv(P_pred[t + 1])
        xs[t] = a_filt[t] + J @ (xs[t + 1] - a_pred[t + 1])
    J0 = V @ P.T @ np.linalg.pinv(P_pred[0])
    x0 = J0 @ xs[0]
    Qp = np.linalg.pinv(Q)
    es = np.zeros((T, Q.shape[1]))
    prev = x0
    for t in range(T):
        es[t] = Qp @ (xs[t] - P @ prev)
        prev = xs[t]
    return xs.T, es.T, x0

def _dyn_run_smoother(M, opts, line=None):
    if not M.varobs:
        _dyn_err('the smoother needs a varobs declaration', line)
    if 'datafile' not in opts and getattr(M, 'est_data', None) is None:
        _dyn_err("calib_smoother needs the datafile option, e.g. calib_smoother(datafile='data.csv');", line)
    Y = _dyn_load_data(M, opts) if 'datafile' in opts else M.est_data
    prefilter = int(float(opts.get('prefilter', 0))) == 1
    if prefilter:
        Y = Y - np.nanmean(Y, axis=0)
    if not hasattr(M, 'ys'):
        _dyn_steady(M)
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    if M.bk != 'ok':
        _dyn_err('Blanchard-Kahn conditions are not satisfied.', line)
    S = _dyn_sigma(M)
    obs_idx = [M.dyn_endo.index(v) for v in M.varobs]
    xs, es, x0 = _kalman_smoother(M.P, M.Q, S, M.ys, obs_idx, Y, prefilter)
    M.smooth = {'xs': xs, 'es': es, 'x0': x0, 'T': Y.shape[0], 'prefilter': prefilter}
    return M.smooth

def _dyn_store_smooth(M):
    sm = M.smooth
    n = len(M.endo)
    lev = sm['xs'][:n] + (0 if sm['prefilter'] else M.ys[:n].reshape(-1, 1))
    M.smooth_oo = {
        'SmoothedVariables': MStruct({v: _r(lev[i].reshape(-1, 1)) for i, v in enumerate(M.endo)}),
        'SmoothedShocks': MStruct({e: _r(sm['es'][j].reshape(-1, 1)) for j, e in enumerate(M.exo)}),
    }

def _dyn_calib_smoother(M, opts, varlist, line):
    _dyn_run_smoother(M, opts, line)
    _dyn_store_smooth(M)
    _out('\nKalman smoother: %d periods of %s. Results in oo_.SmoothedVariables and oo_.SmoothedShocks.\n\n' % (M.smooth['T'], ', '.join(M.varobs)))

def _dyn_shock_decomposition(M, opts, varlist, line):
    if getattr(M, 'smooth', None) is None:
        if getattr(M, 'est_data', None) is not None or 'datafile' in opts:
            _dyn_run_smoother(M, opts, line)
            _dyn_store_smooth(M)
        else:
            _dyn_err('shock_decomposition needs smoothed shocks: run estimation or calib_smoother first', line)
    sm = M.smooth
    P, Q = M.P, M.Q
    T, n_all, ne = sm['T'], P.shape[0], Q.shape[1]
    contrib = np.zeros((n_all, ne + 2, T))
    for j in range(ne):
        x = np.zeros(n_all)
        for t in range(T):
            x = P @ x + Q[:, j] * sm['es'][j, t]
            contrib[:, j, t] = x
    x = sm['x0'].copy()
    for t in range(T):
        x = P @ x
        contrib[:, ne, t] = x
    contrib[:, ne + 1, :] = sm['xs']
    n = len(M.endo)
    M.shockdec = contrib[:n]
    vl = _dyn_names(varlist) if varlist.strip() else (list(M.varobs) if M.varobs else list(M.endo))
    nograph = 'nograph' in opts or 'nodisplay' in opts
    if not nograph:
        names = list(M.exo) + ['Initial values']
        for v in vl:
            if v not in M.endo:
                _dyn_err("'%s' is not an endogenous variable" % v, line)
            i = M.endo.index(v)
            _BI['figure']('Name', 'Shock decomposition: %s' % v, nargout=0)
            t = np.arange(1, T + 1, dtype=float).reshape(1, -1)
            _BI['bar'](t, _r(contrib[i, :ne + 1, :].T), 'stacked', nargout=0)
            _BI['hold']('on', nargout=0)
            _BI['plot'](t, _r(contrib[i, ne + 1, :].reshape(1, -1)), '-k', 'LineWidth', 1.5, nargout=0)
            _BI['hold']('off', nargout=0)
            _BI['legend'](MCell(np.array([[nm.replace('_', '\\_') for nm in names] + ['Smoothed ' + v.replace('_', '\\_')]], dtype=object)), nargout=0)
            _BI['title'](('Shock decomposition of ' + v).replace('_', '\\_'), nargout=0)
    _out('\nShock decomposition computed for %d periods (oo_.shock_decomposition: endo x (shocks + initial values + smoothed) x time).\n\n' % T)

_dyn_estimation_sd0 = _dyn_estimation
def _dyn_estimation(M, opts, varlist, line):
    _dyn_estimation_sd0(M, opts, varlist, line)
    # smoothed variables at the final parameter values (posterior mean or mode), as with Dynare's smoother option
    try:
        Y = _dyn_load_data(M, opts)
        if int(float(opts.get('prefilter', 0))) == 1:
            pass
        M.est_data = Y
        o2 = dict(opts)
        o2.pop('datafile', None)
        _dyn_steady(M)
        _dyn_solve(M)
        _dyn_run_smoother(M, opts, line)
        _dyn_store_smooth(M)
    except MError:
        pass

_dyn_workspace_sd0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_sd0(M)
    oo = _BASE.get('oo_')
    if oo is None:
        return
    for k, v in (getattr(M, 'smooth_oo', None) or {}).items():
        oo.f[k] = v
    if getattr(M, 'shockdec', None) is not None:
        oo.f['shock_decomposition'] = _r(M.shockdec)

_init_ns()
