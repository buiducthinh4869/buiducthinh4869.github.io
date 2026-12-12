
# =====================================================================================
# DYNARE OCCBIN: occasionally binding constraints, piecewise-linear solution
# (Guerrieri and Iacoviello 2015, the guess-and-verify algorithm Dynare's occbin_solver uses).
# Equations tagged [name='..', bind='c'] / [name='..', relax='c'], an occbin_constraints block,
# shocks(surprise), occbin_setup, occbin_solver(simul_periods=..), occbin_graph.
# Also model_diagnostics.
# =====================================================================================

def _occ_constraints(M):
    cons = []
    cur = None
    for t, line in M.blocks.get('occbin_constraints', []):
        m = re.match(r"^name\s+['\"]([^'\"]+)['\"]\s*$", t)
        if m:
            cur = {'name': m.group(1), 'bind': None, 'relax': None, 'line': line}
            cons.append(cur)
            continue
        m = re.match(r'^(bind|relax|error_bind|error_relax)\s+(.+)$', t, flags=re.S)
        if m:
            if cur is None:
                _dyn_err('occbin_constraints: start each constraint with name \'...\';', line)
            if m.group(1) in ('bind', 'relax'):
                cur[m.group(1)] = (m.group(2).strip(), line)
            continue
        _dyn_err('occbin_constraints: could not read "%s"' % t[:60], line)
    for c in cons:
        if c['bind'] is None:
            _dyn_err("occbin_constraints: constraint '%s' has no bind condition" % c['name'], c['line'])
    return cons

def _occ_cond(text, M, line):
    """a constraint condition (levels of the variables) -> python function of a dict of values"""
    known = set(M.endo) | set(M.exo)
    def rep(m):
        n, k = m.group(1), int(m.group(2).replace(' ', ''))
        return _dyn_symname(n, k) if n in known else m.group(0)
    t = re.sub(r'\b([A-Za-z_]\w*)\s*\(\s*([+-]?\s*\d+)\s*\)', rep, text)
    t = t.replace('^', '**').replace('&&', ' and ').replace('||', ' or ').replace('~=', '!=')
    t = re.sub(r'(?<![<>=!])!(?!=)', ' not ', t)
    t = re.sub(r'~', ' not ', t)
    for w in set(re.findall(r'\b[A-Za-z_]\w*\b', t)):
        base = re.sub(r'__[pm]\d+$', '', w)
        if w in ('and', 'or', 'not', 'exp', 'log', 'sqrt', 'abs', 'max', 'min'):
            continue
        if not (base in known or w in M.params):
            _dyn_err("occbin_constraints: unknown name '%s'" % w, line)
    try:
        code = compile(t, '<occbin>', 'eval')
    except SyntaxError:
        _dyn_err('occbin_constraints: could not read the condition "%s"' % text, line)
    env = {'__builtins__': {}, 'exp': math.exp, 'log': math.log, 'sqrt': math.sqrt, 'abs': abs, 'max': max, 'min': min}
    return lambda vals: bool(eval(code, env, vals))

def _occ_regime_res(M, regime):
    """residual list of the model in a regime (dict constraint -> bool binds)"""
    sp = _sy()
    res = list(M.res)
    groups = {}
    for v in getattr(M, 'occ_vars', []):
        groups.setdefault(v['name'], []).append(v)
    for nm, vs in groups.items():
        ref = [v for v in vs if 'eq' in v]
        if not ref:
            _dyn_err("the equation named '%s' has no reference (relax) version" % nm)
        idx = ref[0]['eq']
        ok = [v for v in vs if all(regime.get(c, False) for c in v['bind']) and not any(regime.get(c, False) for c in v['relax'])]
        if not ok:
            _dyn_err("no version of equation '%s' fits the regime %s" % (nm, ', '.join('%s %s' % (c, 'binds' if b else 'relaxed') for c, b in regime.items())))
        ok.sort(key=lambda v: -(len(v['bind']) + len(v['relax'])))
        v = ok[0]
        if v is ref[0]:
            continue
        text, line = v['text'], v['line']
        if re.search(r'(?<![<>=~!])=(?!=)', text):
            lhs, rhs = re.split(r'(?<![<>=~!])=(?!=)', text, maxsplit=1)
            ex = _dyn_expr(lhs, M, line) - _dyn_expr(rhs, M, line)
        else:
            ex = _dyn_expr(text, M, line)
        for a, b in reversed(M._loc):
            ex = ex.subs(sp.Symbol(a), b)
        if M._llsub:
            ex = ex.xreplace(M._llsub)
        allowed = set(M.sym_p + M.sym_0 + M.sym_m + M.sym_e + M.sym_par)
        bad = ex.free_symbols - allowed
        if bad:
            _dyn_err('unknown name(s) in equation %s: %s' % (nm, ', '.join(sorted(map(str, bad)))), line)
        res[idx] = ex
    return res

def _occ_linear(M, res):
    sp = _sy()
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    pt = {}
    for i in range(len(M.dyn_endo)):
        for s_ in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            pt[s_] = M.ys[i]
    for e in M.sym_e:
        pt[e] = 0.0
    F = sp.Matrix([e.xreplace(pv) for e in res])
    keys, vals = list(pt.keys()), list(pt.values())
    def jac(syms):
        if not syms:
            return np.zeros((F.shape[0], 0))
        fn = sp.lambdify([keys], F.jacobian(syms), modules='numpy')
        with np.errstate(all='ignore'):
            return np.asarray(fn(vals), dtype=float).reshape(F.shape[0], len(syms))
    c = np.asarray(sp.lambdify([keys], F, modules='numpy')(vals), dtype=float).reshape(-1)
    out = (jac(M.sym_p), jac(M.sym_0), jac(M.sym_m), jac(M.sym_e), c)
    for x in out:
        if not np.all(np.isfinite(x)):
            _dyn_err('occbin: the derivatives of a regime are not finite at the reference steady state')
    return out

def _occ_setup(M):
    if not getattr(M, 'occ_vars', None):
        _dyn_err('occbin_setup: the model has no equations tagged with bind or relax')
    cons = _occ_constraints(M)
    if not cons:
        _dyn_err('occbin_setup needs an occbin_constraints block')
    names = [c['name'] for c in cons]
    for v in M.occ_vars:
        for c in v['bind'] + v['relax']:
            if c not in names:
                _dyn_err("equation '%s' refers to constraint '%s', which is not in occbin_constraints" % (v['name'], c), v['line'])
    if len(cons) > 3:
        _dyn_err('occbin in this simulator handles at most 3 constraints')
    if not hasattr(M, 'ys'):
        _dyn_steady(M, quiet=True)
    if getattr(M, 'P', None) is None:
        if _dyn_solve(M) is None:
            _dyn_err('occbin: the reference regime (all constraints relaxed) has no unique stable solution (%s)' % M.bk)
    for c in cons:
        c['fb'] = _occ_cond(c['bind'][0], M, c['bind'][1])
        c['fr'] = _occ_cond(c['relax'][0], M, c['relax'][1]) if c['relax'] else None
    M.occ = {'cons': cons, 'lin': {}}
    return M.occ

def _occ_mats(M, key):
    L = M.occ['lin']
    if key not in L:
        reg = {c['name']: bool(key >> i & 1) for i, c in enumerate(M.occ['cons'])}
        L[key] = _occ_linear(M, _occ_regime_res(M, reg))
    return L[key]

def _occ_path(M, y0, e, regs):
    """path y_1..y_H (deviations) from state y0 with a surprise shock e in period 1, given regimes"""
    n = len(M.dyn_endo)
    H = len(regs)
    last = max([k for k in range(H) if regs[k]] + [-1])
    Pn, Rn = M.P, np.zeros(n)
    Ps, Rs, Gs = [None] * (last + 1), [None] * (last + 1), [None] * (last + 1)
    for k in range(last, -1, -1):
        A, B, C, D, c = _occ_mats(M, regs[k])
        G = A @ Pn + B
        try:
            Gi = np.linalg.inv(G)
        except np.linalg.LinAlgError:
            _dyn_err('occbin: singular system in period %d of the regime guess' % (k + 1))
        Ps[k], Rs[k], Gs[k] = -Gi @ C, -Gi @ (c + A @ Rn), Gi
        Pn, Rn = Ps[k], Rs[k]
    Y = np.zeros((n, H))
    y = y0
    for k in range(H):
        if k <= last:
            y = Ps[k] @ y + Rs[k]
            if k == 0 and e is not None:
                D = _occ_mats(M, regs[0])[3]
                y = y - Gs[0] @ (D @ e)
        else:
            y = M.P @ y + (M.Q @ e if (k == 0 and e is not None) else 0.0)
        Y[:, k] = y
    return Y

def _occ_check(M, Y, y0, regs):
    """new regime sequence from a path (levels checked against the constraints)"""
    cons = M.occ['cons']
    names = M.dyn_endo
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    new = []
    H = Y.shape[1]
    for k in range(H):
        vals = dict(pv)
        yk = Y[:, k] + M.ys
        ym = (Y[:, k - 1] if k > 0 else y0) + M.ys
        yp = (Y[:, k + 1] if k + 1 < H else M.P @ Y[:, k]) + M.ys
        for i, v in enumerate(names):
            vals[v] = yk[i]; vals[v + '__m1'] = ym[i]; vals[v + '__p1'] = yp[i]
        for v in M.exo:
            vals[v] = 0.0
        key = 0
        for i, c in enumerate(cons):
            was = bool(regs[k] >> i & 1)
            if not was:
                b = c['fb'](vals)
            else:
                b = (not c['fr'](vals)) if c['fr'] is not None else c['fb'](vals)
            if b:
                key |= 1 << i
        new.append(key)
    return new

def _occ_solve(M, T, shocks, H, maxit=30, quiet=False):
    """shocks: T x ne surprise shocks; returns piecewise and linear paths (n x T) and the regime history"""
    n = len(M.dyn_endo)
    y = np.zeros(n)
    yl = np.zeros(n)
    Yp, Yl = np.zeros((n, T)), np.zeros((n, T))
    hist = []
    guess = [0] * H
    for t in range(T):
        e = shocks[t] if shocks.shape[1] else np.zeros(0)
        regs = list(guess)
        conv = False
        seen = set()
        for it in range(maxit):
            Y = _occ_path(M, y, e, regs)
            new = _occ_check(M, Y, y, regs)
            if new == regs:
                conv = True
                break
            sig = tuple(new)
            if sig in seen:
                break
            seen.add(tuple(regs))
            regs = new
        if not conv:
            _out('Warning: occbin did not find a consistent regime sequence in period %d (last guess kept).\n' % (t + 1))
        y = Y[:, 0]
        Yp[:, t] = y
        yl = M.P @ yl + (M.Q @ e if e.size else 0.0)
        Yl[:, t] = yl
        hist.append(regs)
        guess = regs[1:] + [0]
    return Yp, Yl, hist

def _occ_spells(row):
    """[(start, end), ...] 1-based periods where a constraint binds"""
    out, s = [], None
    for k, b in enumerate(row):
        if b and s is None:
            s = k + 1
        if not b and s is not None:
            out.append((s, k)); s = None
    if s is not None:
        out.append((s, len(row)))
    return out

def _dyn_occbin_cmd(M, kind, opts, varlist, line):
    o = _dyn_opts(opts)
    if kind == 'occbin_setup':
        _occ_setup(M)
        M.occ_opts = o
        return
    if kind == 'occbin_solver':
        if getattr(M, 'occ', None) is None:
            _occ_setup(M)
        T = int(float(o.get('simul_periods', 100)))
        H = T + int(float(o.get('check_ahead_periods', 60)))
        maxit = int(float(o.get('simul_maxit', o.get('maxit', 30))))
        X = np.zeros((T, len(M.exo)))
        for j, groups, vals in _dyn_det_shocks(M):
            for g, v in zip(groups, vals):
                for t in g:
                    if 1 <= t <= T:
                        X[t - 1, j] = v
        import time as _time
        t0 = _time.time()
        Yp, Yl, hist = _occ_solve(M, T, X, H, maxit=maxit)
        cons = M.occ['cons']
        R = np.array([[float(h[0] >> i & 1) for i in range(len(cons))] for h in hist])
        M.occ_res = {'piecewise': Yp, 'linear': Yl, 'regime': R, 'shocks': X, 'hist': hist}
        _out('\nOccbin: piecewise-linear simulation of %d periods (%s, %.2f s)\n' % (T, ', '.join(c['name'] for c in cons), _time.time() - t0))
        for i, c in enumerate(cons):
            sp_ = _occ_spells(R[:, i])
            if sp_:
                _out('  constraint %-12s binds in periods %s\n' % (c['name'], ', '.join(('%d' % a) if a == b else ('%d-%d' % (a, b)) for a, b in sp_)))
            else:
                _out('  constraint %-12s never binds\n' % c['name'])
        _out('Results are in oo_.occbin.simul (piecewise, linear, regime_history).\n\n')
        return
    if kind == 'occbin_graph':
        if getattr(M, 'occ_res', None) is None:
            _dyn_err('occbin_graph needs occbin_solver first', line)
        names = _dyn_names((varlist or '').strip()) or [v for v in M.endo][:6]
        r = M.occ_res
        T = r['piecewise'].shape[1]
        t = np.arange(1, T + 1, dtype=float).reshape(1, -1)
        rows, cols = _pltorg(len(names))
        _BI['figure']('Name', 'Occbin: piecewise linear vs linear', nargout=0)
        for k, v in enumerate(names):
            if v not in M.dyn_endo:
                _dyn_err("'%s' in occbin_graph is not an endogenous variable" % v, line)
            i = M.dyn_endo.index(v)
            _BI['subplot'](float(rows), float(cols), float(k + 1), nargout=0)
            _BI['plot'](t, (r['piecewise'][i] + M.ys[i]).reshape(1, -1), '-', 'LineWidth', 1.5, nargout=0)
            _BI['hold']('on', nargout=0)
            _BI['plot'](t, (r['linear'][i] + M.ys[i]).reshape(1, -1), '--', 'LineWidth', 1.0, nargout=0)
            _BI['hold']('off', nargout=0)
            _BI['title'](v.replace('_', '\\_'), nargout=0)
            _BI['xlim'](np.array([[1.0, float(T)]]), nargout=0)
            if k == 0:
                _BI['legend'](MCell(np.array([['piecewise', 'linear']], dtype=object)), nargout=0)
        return
    if kind == 'occbin_write_regimes':
        if getattr(M, 'occ_res', None) is None:
            _dyn_err('occbin_write_regimes needs occbin_solver first', line)
        R = M.occ_res['regime']
        _out('\nRegime history (periods where the regime changes; 1 = binds)\n  period ' + ' '.join('%8s' % c['name'][:8] for c in M.occ['cons']) + '\n')
        for k in range(R.shape[0]):
            if k == 0 or np.any(R[k] != R[k - 1]):
                _out('  %6d ' % (k + 1) + ' '.join('%8d' % int(x) for x in R[k]) + '\n')
        _out('\n')
        return

def _dyn_model_diagnostics(M):
    if not hasattr(M, 'ys'):
        try:
            _dyn_steady(M, quiet=True)
        except MError as ex:
            _out('\nMODEL_DIAGNOSTICS: the steady state could not be computed (%s)\n' % str(ex).split('\n')[0])
            return
    fp, f0, fm, fe = _dyn_jacobians(M)
    J = fp + f0 + fm
    n = J.shape[0]
    _out('\nMODEL_DIAGNOSTICS\n')
    rk = np.linalg.matrix_rank(J, tol=1e-8 * max(1.0, np.abs(J).max()))
    if rk < n:
        _out('  The Jacobian of the static model is singular (rank %d of %d).\n' % (rk, n))
        U, S, Vt = np.linalg.svd(J)
        for k in range(n - rk):
            v = Vt[-1 - k]
            idx = np.where(np.abs(v) > 1e-6)[0]
            _out('  Collinear variables: %s\n' % ', '.join(M.dyn_endo[i] for i in idx))
            w = U[:, -1 - k]
            idx = np.where(np.abs(w) > 1e-6)[0]
            _out('  Collinear equations: %s\n' % ', '.join(str(i + 1) for i in idx))
    else:
        _out('  The Jacobian of the static model is nonsingular (rank %d).\n' % n)
    zero_rows = [i + 1 for i in range(n) if not np.any(np.hstack([fp[i], f0[i], fm[i]]) != 0)]
    if zero_rows:
        _out('  Equations with no endogenous variable: %s\n' % ', '.join(map(str, zero_rows)))
    unused = [M.dyn_endo[j] for j in range(n) if not np.any(np.vstack([fp[:, j], f0[:, j], fm[:, j]]) != 0)]
    if unused:
        _out('  Variables that appear in no equation: %s\n' % ', '.join(unused))
    if not zero_rows and not unused and rk == n:
        _out('  No obvious problem found.\n')
    _out('\n')

_dyn_workspace_occ0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_occ0(M)
    r = getattr(M, 'occ_res', None)
    if r is None:
        return
    n = len(M.endo)
    ys = np.asarray(M.ys)[:n].reshape(-1, 1)
    oo = _BASE['oo_']
    reg = r['regime']
    oo.f['occbin'] = MStruct({'simul': MStruct({
        'piecewise': _r((r['piecewise'][:n] + ys).T), 'linear': _r((r['linear'][:n] + ys).T),
        'regime_history': _r(reg), 'shocks_sequence': _r(r['shocks']), 'ys': _r(ys)})})

_init_ns()
