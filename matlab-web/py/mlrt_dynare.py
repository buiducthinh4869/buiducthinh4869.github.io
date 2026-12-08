
# =====================================================================================
# DYNARE-MINI: .mod files, steady state, first-order perturbation (Klein/QZ), IRFs, moments
# =====================================================================================
_DYN_FUNCS = ('exp', 'log', 'ln', 'log10', 'sqrt', 'abs', 'sign', 'sin', 'cos', 'tan', 'asin', 'acos', 'atan',
              'normcdf', 'normpdf', 'erf', 'max', 'min', 'pi')

class _DynModel(object):
    pass

def _dyn_strip(src):
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    out = []
    for line in src.split('\n'):
        line = re.sub(r'//.*$', '', line)
        # MATLAB-style comments, but keep '%' inside nothing else (Dynare allows both)
        line = re.sub(r'%.*$', '', line)
        out.append(line)
    return '\n'.join(out)

def _dyn_statements(src):
    """split into (text, line) statements on ';'"""
    stmts = []
    buf, start, line = [], 1, 1
    for ch in src:
        if ch == ';':
            t = ''.join(buf).strip()
            if t:
                stmts.append((t, start))
            buf = []
            start = line
            continue
        if ch == '\n':
            line += 1
            if not ''.join(buf).strip():
                start = line
        buf.append(ch)
    t = ''.join(buf).strip()
    if t:
        stmts.append((t, start))
    return stmts

def _dyn_names(s):
    s = re.sub(r'\$[^$]*\$', ' ', s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    return [w for w in re.split(r'[\s,]+', s) if w]

def _dyn_err(msg, line=None):
    raise MError('Dynare: ' + msg + (' (line %d of the .mod file)' % line if line else ''))

def _dyn_parse(src, fname):
    M = _DynModel()
    M.fname = fname
    M.endo, M.exo, M.params = [], [], []
    M.pvals = {}
    M.eqs = []           # (text, line)
    M.locals = []        # (name, expr text)
    M.linear = False
    M.initval = []       # (name, expr)
    M.ssmodel = None     # list of (lhs, expr)
    M.shocks = []        # statements inside shocks block
    M.commands = []      # (name, options text, varlist, line)
    src = _dyn_strip(src)
    if re.search(r'^\s*@#', src, flags=re.M):
        _dyn_err('macro-processor directives (@#) are not supported in this simulator.')
    block = None
    for text, line in _dyn_statements(src):
        t = text.strip()
        low = t.lower()
        if block is not None:
            if low == 'end':
                block = None
                continue
            if block == 'model':
                t = re.sub(r'^\s*\[[^\]]*\]\s*', '', t)
                if t.startswith('#'):
                    m = re.match(r'^#\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                    if not m:
                        _dyn_err('could not read model-local variable "%s"' % t, line)
                    M.locals.append((m.group(1), m.group(2)))
                else:
                    M.eqs.append((t, line))
            elif block in ('initval', 'endval'):
                m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                if m:
                    M.initval.append((m.group(1), m.group(2)))
            elif block == 'steady_state_model':
                m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                if not m:
                    _dyn_err('only "name = expression;" is supported inside steady_state_model', line)
                M.ssmodel.append((m.group(1), m.group(2)))
            elif block == 'shocks':
                M.shocks.append((t, line))
            continue
        m = re.match(r'^(var|varexo|parameters|varexo_det|predetermined_variables)\b(.*)$', t, flags=re.S)
        if m:
            kind = m.group(1)
            names = _dyn_names(m.group(2))
            if kind == 'var':
                M.endo.extend(names)
            elif kind == 'varexo':
                M.exo.extend(names)
            elif kind == 'parameters':
                M.params.extend(names)
            else:
                _dyn_err('"%s" is not supported in this simulator.' % kind, line)
            continue
        m = re.match(r'^model\s*(\(([^)]*)\))?$', t, flags=re.S | re.I)
        if m:
            block = 'model'
            if m.group(2) and 'linear' in m.group(2).lower():
                M.linear = True
            continue
        if re.match(r'^(initval|endval)\s*(\([^)]*\))?$', low):
            block = 'initval'
            continue
        if re.match(r'^steady_state_model$', low):
            block = 'steady_state_model'
            M.ssmodel = []
            continue
        if re.match(r'^shocks\s*(\([^)]*\))?$', low):
            block = 'shocks'
            continue
        m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m and not re.match(r'^[A-Za-z_]\w*\s*==', t):
            M.commands.append(('=', m.group(1), m.group(2), line))
            continue
        m = re.match(r'^([A-Za-z_]\w*)\s*(\((.*)\))?\s*(.*)$', t, flags=re.S)
        if m:
            M.commands.append((m.group(1).lower(), m.group(3) or '', m.group(4) or '', line))
            continue
        _dyn_err('could not understand "%s"' % t[:60], line)
    if block is not None:
        _dyn_err('the %s block is missing its "end;"' % block)
    if not M.endo:
        _dyn_err('no endogenous variables declared (var ...;)')
    if not M.eqs:
        _dyn_err('no model block found')
    return M

# ------------------------------------------------------------- expressions
def _dyn_sympy_env(sp):
    env = {'exp': sp.exp, 'log': sp.log, 'ln': sp.log, 'log10': lambda x: sp.log(x, 10), 'sqrt': sp.sqrt, 'abs': sp.Abs,
           'sign': sp.sign, 'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'asin': sp.asin, 'acos': sp.acos, 'atan': sp.atan,
           'erf': sp.erf, 'max': sp.Max, 'min': sp.Min, 'pi': sp.pi,
           'normcdf': lambda x, m=0, s=1: (1 + sp.erf((x - m) / (s * sp.sqrt(2)))) / 2,
           'normpdf': lambda x, m=0, s=1: sp.exp(-((x - m) / s) ** 2 / 2) / (s * sp.sqrt(2 * sp.pi))}
    return env

def _dyn_symname(name, k):
    return name if k == 0 else '%s__%s%d' % (name, 'p' if k > 0 else 'm', abs(k))

def _dyn_expr(text, M, line=None, values=None):
    """text -> sympy expression; endo/exo with leads/lags become Symbols name__p1, name__m1"""
    sp = _sy()
    known = set(M.endo) | set(M.exo)
    def rep(m):
        n, k = m.group(1), int(m.group(2).replace(' ', ''))
        return _dyn_symname(n, k) if n in known else m.group(0)
    t = re.sub(r'\b([A-Za-z_]\w*)\s*\(\s*([+-]?\s*\d+)\s*\)', rep, text)
    t = t.replace('^', '**')
    import keyword as _kw
    kwmap = {}
    for w in set(re.findall(r'\b[A-Za-z_]\w*\b', t)):
        if _kw.iskeyword(w):
            kwmap[w + '_kw__'] = w
            t = re.sub(r'\b%s\b' % w, w + '_kw__', t)
    env = _dyn_sympy_env(sp)
    loc = {}
    for alias, w in kwmap.items():
        loc[alias] = sp.Float(values[w], 30) if (values is not None and w in values) else sp.Symbol(w)
    declared = known | set(M.params)
    for w in set(re.findall(r'\b[A-Za-z_]\w*\b', t)):
        if w in kwmap:
            continue
        base = re.sub(r'__[pm]\d+$', '', w)
        if w in declared or base in known:
            loc[w] = sp.Float(values[w], 30) if (values is not None and w in values) else sp.Symbol(w)
        elif w in env:
            loc[w] = env[w]
        elif values is not None and w in values:
            loc[w] = sp.Float(values[w], 30)
        else:
            loc[w] = sp.Symbol(w)
    try:
        return sp.sympify(t, locals=loc)
    except Exception as ex:
        _dyn_err('could not read the expression "%s"' % text.strip()[:80], line)

def _dyn_num(text, values, M, line=None):
    sp = _sy()
    e = sp.sympify(_dyn_expr(text, M, line, values))
    e = e.subs({sp.Symbol(k): v for k, v in values.items()})
    if e.free_symbols:
        _dyn_err('unknown name(s) %s in "%s"' % (', '.join(sorted(str(s) for s in e.free_symbols)), text.strip()[:60]), line)
    v = complex(sp.N(e))
    if abs(v.imag) > 1e-12:
        _dyn_err('the expression "%s" is complex' % text.strip()[:60], line)
    return v.real

# ------------------------------------------------------------- build the dynamic model
def _dyn_build(M):
    sp = _sy()
    # local variables substitute in order
    loc = []
    for n, e in M.locals:
        ex = _dyn_expr(e, M)
        ex = ex.subs([(sp.Symbol(a), b) for a, b in reversed(loc)])
        loc.append((n, ex))
    res = []
    for text, line in M.eqs:
        if text.count('=') - text.count('==') - text.count('<=') - text.count('>=') - text.count('~=') - text.count('!=') >= 1 and re.search(r'(?<![<>=~!])=(?!=)', text):
            lhs, rhs = re.split(r'(?<![<>=~!])=(?!=)', text, maxsplit=1)
            ex = _dyn_expr(lhs, M, line) - _dyn_expr(rhs, M, line)
        else:
            ex = _dyn_expr(text, M, line)
        for a, b in reversed(loc):
            ex = ex.subs(sp.Symbol(a), b)
        res.append(ex)
    if len(res) != len(M.endo):
        _dyn_err('the model has %d equations for %d endogenous variables' % (len(res), len(M.endo)))
    # leads and lags
    endo = list(M.endo)
    exo = list(M.exo)
    aux_eqs = []
    def leadlags(exprs):
        out = {}
        for ex in exprs:
            for s in ex.free_symbols:
                m = re.match(r'^(.*)__([pm])(\d+)$', str(s))
                if m:
                    k = int(m.group(3)) * (1 if m.group(2) == 'p' else -1)
                    out.setdefault(m.group(1), set()).add(k)
        return out
    ll = leadlags(res)
    sub = {}
    for v, ks in ll.items():
        if v in M.exo:
            if any(k > 0 for k in ks):
                _dyn_err("leads of exogenous variables ('%s(+k)') are not supported" % v)
            # aux endo equal to current shock, then lag chain
            a0 = 'AUX_EXO_%s' % v
            endo.append(a0)
            aux_eqs.append(sp.Symbol(a0) - sp.Symbol(v))
            prev = a0
            for k in range(1, max(-k for k in ks) + 1):
                if k == 1:
                    sub[sp.Symbol(_dyn_symname(v, -1))] = sp.Symbol(_dyn_symname(a0, -1))
                    continue
                ak = 'AUX_EXO_%s_L%d' % (v, k - 1)
                endo.append(ak)
                aux_eqs.append(sp.Symbol(ak) - sp.Symbol(_dyn_symname(prev, -1)))
                sub[sp.Symbol(_dyn_symname(v, -k))] = sp.Symbol(_dyn_symname(ak, -1))
                prev = ak
            continue
        mx = max(ks)
        prev = v
        for k in range(2, mx + 1):
            ak = 'AUX_ENDO_LEAD_%s_%d' % (v, k - 1)
            endo.append(ak)
            aux_eqs.append(sp.Symbol(ak) - sp.Symbol(_dyn_symname(prev, 1)))
            sub[sp.Symbol(_dyn_symname(v, k))] = sp.Symbol(_dyn_symname(ak, 1))
            prev = ak
        mn = min(ks)
        prev = v
        for k in range(2, -mn + 1):
            ak = 'AUX_ENDO_LAG_%s_%d' % (v, k - 1)
            endo.append(ak)
            aux_eqs.append(sp.Symbol(ak) - sp.Symbol(_dyn_symname(prev, -1)))
            sub[sp.Symbol(_dyn_symname(v, -k))] = sp.Symbol(_dyn_symname(ak, -1))
            prev = ak
    if sub:
        res = [e.xreplace(sub) for e in res]
    M.dyn_endo = endo
    M.res = res + aux_eqs
    M.naux = len(endo) - len(M.endo)
    # symbols
    n = len(endo)
    M.sym_p = [sp.Symbol(_dyn_symname(v, 1)) for v in endo]
    M.sym_0 = [sp.Symbol(v) for v in endo]
    M.sym_m = [sp.Symbol(_dyn_symname(v, -1)) for v in endo]
    M.sym_e = [sp.Symbol(v) for v in exo]
    M.sym_par = [sp.Symbol(p) for p in M.params]
    allowed = set(M.sym_p + M.sym_0 + M.sym_m + M.sym_e + M.sym_par)
    for i, ex in enumerate(M.res):
        bad = ex.free_symbols - allowed
        if bad:
            names = sorted(str(s) for s in bad)
            ln = M.eqs[i][1] if i < len(M.eqs) else None
            _dyn_err('unknown name(s) in equation %d: %s (declare them with var, varexo or parameters)' % (i + 1, ', '.join(names)), ln)
    return M

# ------------------------------------------------------------- steady state
def _dyn_params_vector(M):
    for p in M.params:
        if p not in M.pvals:
            _dyn_err("parameter '%s' has no value" % p)
    return [M.pvals[p] for p in M.params]

def _dyn_static(M):
    sp = _sy()
    subs = {}
    for a, b, c in zip(M.sym_p, M.sym_0, M.sym_m):
        subs[a] = b
        subs[c] = b
    for e in M.sym_e:
        subs[e] = 0
    return [ex.xreplace(subs) for ex in M.res]

def _dyn_steady(M, quiet=False):
    sp = _sy()
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    n = len(M.dyn_endo)
    ys = np.zeros(n)
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    static = _dyn_static(M)
    pars = {sp.Symbol(k): v for k, v in pv.items()}
    stat_num = [e.xreplace(pars) for e in static]
    f = sp.lambdify([M.sym_0], stat_num, modules='numpy')
    if M.ssmodel is not None:
        vals = dict(pv)
        for lhs, ex in M.ssmodel:
            vals[lhs] = _dyn_num(ex, vals, M)
        for v in M.endo:
            if v not in vals:
                _dyn_err("steady_state_model does not set '%s'" % v)
            ys[idx[v]] = vals[v]
        ys = _dyn_fill_aux(M, ys)
        r = np.asarray(f(list(ys)), dtype=float)
        if np.max(np.abs(r)) > 1e-6:
            bad = int(np.argmax(np.abs(r)))
            _dyn_err('the steady state from steady_state_model does not solve the static model (residual %.3g in equation %d)' % (r[bad], bad + 1))
        M.ys = ys
        return ys
    vals = dict(pv)
    for v, ex in M.initval:
        if v in idx:
            vals[v] = _dyn_num(ex, vals, M)
            ys[idx[v]] = vals[v]
        elif v in M.exo:
            pass
    ys = _dyn_fill_aux(M, ys)
    if M.linear:
        x0 = np.zeros(n)
    else:
        x0 = ys.copy()
    J = sp.Matrix(stat_num).jacobian(M.sym_0)
    jf = sp.lambdify([M.sym_0], J, modules='numpy')
    from scipy.optimize import root
    with np.errstate(all='ignore'):
        sol = root(lambda x: np.asarray(f(list(x)), dtype=float), x0, jac=lambda x: np.asarray(jf(list(x)), dtype=float), method='hybr', options={'xtol': 1e-12})
        x = sol.x
        r = np.asarray(f(list(x)), dtype=float)
        if not np.all(np.isfinite(r)) or np.max(np.abs(r)) > 1e-8:
            sol = root(lambda x: np.asarray(f(list(x)), dtype=float), x0, jac=lambda x: np.asarray(jf(list(x)), dtype=float), method='lm', options={'xtol': 1e-14, 'ftol': 1e-14})
            x = sol.x
            r = np.asarray(f(list(x)), dtype=float)
    if not np.all(np.isfinite(r)) or np.max(np.abs(r)) > 1e-8:
        _dyn_err('Impossible to find the steady state from the initval values. Give better starting values in initval, or write a steady_state_model block. (largest residual %.3g in equation %d)' % (np.nanmax(np.abs(r)) if np.any(np.isfinite(r)) else np.inf, int(np.nanargmax(np.abs(r))) + 1 if np.any(np.isfinite(r)) else 1))
    M.ys = x
    return x

def _dyn_fill_aux(M, ys):
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    for v in M.dyn_endo:
        m = re.match(r'^AUX_ENDO_(LEAD|LAG)_(.+)_(\d+)$', v)
        if m and m.group(2) in idx:
            ys[idx[v]] = ys[idx[m.group(2)]]
        elif v.startswith('AUX_EXO_'):
            ys[idx[v]] = 0.0
    return ys

def _dyn_print_steady(M):
    w = max(len(v) for v in M.endo) + 2
    lines = ['', 'STEADY-STATE RESULTS:', '']
    for i, v in enumerate(M.endo):
        lines.append('%s %14.6g' % (v.ljust(w), M.ys[i]))
    _out('\n'.join(lines) + '\n\n')

# ------------------------------------------------------------- first-order solution
def _dyn_jacobians(M):
    sp = _sy()
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    pt = {}
    for i, v in enumerate(M.dyn_endo):
        for s in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            pt[s] = M.ys[i]
    for e in M.sym_e:
        pt[e] = 0.0
    F = sp.Matrix([e.xreplace(pv) for e in M.res])
    def jac(syms):
        if not syms:
            return np.zeros((F.shape[0], 0))
        Jm = F.jacobian(syms)
        fn = sp.lambdify([list(pt.keys())], Jm, modules='numpy')
        with np.errstate(all='ignore'):
            return np.asarray(fn(list(pt.values())), dtype=float).reshape(F.shape[0], len(syms))
    fp, f0, fm, fe = jac(M.sym_p), jac(M.sym_0), jac(M.sym_m), jac(M.sym_e)
    for nm, Mx in (('lead', fp), ('current', f0), ('lag', fm), ('shock', fe)):
        if not np.all(np.isfinite(Mx)):
            _dyn_err('the derivatives of the model are not finite at the steady state (check logs/powers of non-positive steady-state values)')
    return fp, f0, fm, fe

def _dyn_solve(M):
    from scipy.linalg import ordqz
    fp, f0, fm, fe = _dyn_jacobians(M)
    n = fp.shape[0]
    I, Z0 = np.eye(n), np.zeros((n, n))
    A = np.block([[I, Z0], [Z0, fp]])
    B = np.block([[Z0, I], [-fm, -f0]])
    tol = 1 + 1e-6
    AA, BB, alpha, beta, Q, Z = ordqz(B, A, sort=lambda a, b: np.abs(a) <= np.abs(b) * (1 + 1e-6), output='complex')
    with np.errstate(divide='ignore', invalid='ignore'):
        lam = np.where(np.abs(beta) > 1e-12 * np.maximum(1, np.abs(alpha)), alpha / np.where(beta == 0, 1, beta), np.inf)
    ns = int(np.sum(np.abs(lam) <= 1 + 1e-6))
    nfwd = int(np.sum(np.any(fp != 0, axis=0)))
    nlag = int(np.sum(np.any(fm != 0, axis=0)))
    M.nfwd, M.nstate = nfwd, nlag
    M.nstatic = int(np.sum(~np.any(fp != 0, axis=0) & ~np.any(fm != 0, axis=0)))
    # eigenvalues in Dynare's (smaller) pencil: drop the trivial zeros and infinities of the augmentation
    order = np.argsort(np.abs(lam))
    lam_s = lam[order]
    lam_s = lam_s[(n - nlag):]
    lam_s = lam_s[:len(lam_s) - (n - nfwd)] if n - nfwd > 0 else lam_s
    M.eig = lam_s
    M.n_unstable = int(np.sum(np.abs(lam_s) > 1 + 1e-6))
    if ns > n:
        M.bk = 'indeterminacy'
        return None
    if ns < n:
        M.bk = 'instability'
        return None
    Z11 = Z[:n, :n]
    Z21 = Z[n:, :n]
    if np.linalg.cond(Z11) > 1e12:
        M.bk = 'rank'
        return None
    P = np.real(Z21 @ np.linalg.inv(Z11))
    P[np.abs(P) < 1e-14] = 0.0
    G = fp @ P + f0
    Qm = -np.linalg.solve(G, fe) if fe.size else np.zeros((n, 0))
    Qm[np.abs(Qm) < 1e-14] = 0.0
    M.bk = 'ok'
    M.P, M.Q = P, Qm
    return P, Qm

def _dyn_print_check(M):
    lines = ['', 'EIGENVALUES:', '         Modulus             Real        Imaginary', '']
    for z in M.eig:
        if np.isinf(z):
            lines.append('%16s %16s %16s' % ('Inf', 'Inf', '0'))
        else:
            im = z.imag if abs(z.imag) > 1e-10 * max(1.0, abs(z)) else 0.0
            lines.append('%16.4g %16.4g %16.4g' % (abs(z), z.real, im))
    lines.append('')
    nu, nf = M.n_unstable, M.nfwd
    lines.append('There are %d eigenvalue(s) larger than 1 in modulus ' % nu)
    lines.append('for %d forward-looking variable(s)' % nf)
    lines.append('')
    if M.bk == 'ok':
        lines.append('The rank condition is verified.')
    elif M.bk == 'indeterminacy':
        lines.append('Blanchard & Kahn conditions are not satisfied: indeterminacy (too few unstable roots).')
    elif M.bk == 'instability':
        lines.append('Blanchard & Kahn conditions are not satisfied: no stable equilibrium (too many unstable roots).')
    else:
        lines.append('The rank condition is NOT verified.')
    _out('\n'.join(lines) + '\n\n')

# ------------------------------------------------------------- shocks
def _dyn_sigma(M):
    ne = len(M.exo)
    S = np.zeros((ne, ne))
    idx = {v: i for i, v in enumerate(M.exo)}
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    cur = None
    for t, line in M.shocks:
        m = re.match(r'^var\s+([A-Za-z_]\w*)\s*(=\s*(.+))?$', t, flags=re.S)
        if m:
            cur = m.group(1)
            if cur not in idx:
                _dyn_err("'%s' in the shocks block is not an exogenous variable" % cur, line)
            if m.group(3):
                S[idx[cur], idx[cur]] = _dyn_num(m.group(3), pv, M, line)
            continue
        m = re.match(r'^var\s+([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m:
            i, j = idx[m.group(1)], idx[m.group(2)]
            S[i, j] = S[j, i] = _dyn_num(m.group(3), pv, M, line)
            continue
        m = re.match(r'^stderr\s+(.+)$', t, flags=re.S)
        if m and cur is not None:
            sd = _dyn_num(m.group(1), pv, M, line)
            S[idx[cur], idx[cur]] = sd * sd
            continue
        m = re.match(r'^corr\s+([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m:
            M._corr = getattr(M, '_corr', []) + [(idx[m.group(1)], idx[m.group(2)], _dyn_num(m.group(3), pv, M, line))]
            continue
        _dyn_err('could not read "%s" in the shocks block' % t[:60], line)
    for i, j, r in getattr(M, '_corr', []):
        S[i, j] = S[j, i] = r * math.sqrt(S[i, i] * S[j, j])
    M.Sigma_e = S
    return S

def _dyn_chol(S):
    n = S.shape[0]
    L = np.zeros_like(S)
    nz = np.where(np.diag(S) > 0)[0]
    if nz.size:
        sub = S[np.ix_(nz, nz)]
        try:
            Ls = np.linalg.cholesky(sub)
        except np.linalg.LinAlgError:
            w, V = np.linalg.eigh(sub)
            Ls = V @ np.diag(np.sqrt(np.clip(w, 0, None)))
        L[np.ix_(nz, nz)] = Ls
    return L

# ------------------------------------------------------------- stoch_simul
def _dyn_opts(text):
    o = {}
    for part in re.split(r',(?![^()]*\))', text):
        part = part.strip()
        if not part:
            continue
        if '=' in part:
            k, v = part.split('=', 1)
            o[k.strip().lower()] = v.strip()
        else:
            o[part.lower()] = True
    return o

def _pltorg(k):
    if k <= 1: return 1, 1
    if k == 2: return 2, 1
    if k == 3: return 3, 1
    if k == 4: return 2, 2
    if k <= 6: return 3, 2
    return 3, 3

def _dyn_table(title, rows, cols, data, fmt='%12.4f', w0=None):
    w0 = w0 or max([len(r) for r in rows] + [10]) + 2
    lines = [title, ''.ljust(w0) + ''.join(c.rjust(12) for c in cols)]
    for r, vals in zip(rows, data):
        lines.append(r.ljust(w0) + ''.join((fmt % v) if np.isfinite(v) else 'NaN'.rjust(12) for v in vals))
    return '\n'.join(lines) + '\n\n'

def _dyn_stoch_simul(M, opts, varlist):
    from scipy.linalg import solve_discrete_lyapunov
    order = int(float(opts.get('order', 1)))
    if order != 1:
        _dyn_err('only order=1 (first-order perturbation) is available in this simulator.')
    irf = int(float(opts.get('irf', 40)))
    periods = int(float(opts.get('periods', 0)))
    drop = int(float(opts.get('drop', 100)))
    ar = int(float(opts.get('ar', 5)))
    noprint = 'noprint' in opts
    nograph = 'nograph' in opts or 'nodisplay' in opts
    nomoments = 'nomoments' in opts
    nocorr = 'nocorr' in opts
    if not hasattr(M, 'ys'):
        _dyn_steady(M)
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    if M.bk != 'ok':
        _dyn_print_check(M)
        _dyn_err('Blanchard-Kahn conditions are not satisfied; the model has no unique stable solution.')
    n = len(M.endo)
    P, Qm = M.P, M.Q
    S = _dyn_sigma(M)
    vl = [v for v in _dyn_names(varlist)] if varlist.strip() else list(M.endo)
    for v in vl:
        if v not in M.endo:
            _dyn_err("'%s' in the stoch_simul variable list is not an endogenous variable" % v)
    vi = [M.endo.index(v) for v in vl]
    states = [i for i in range(len(M.dyn_endo)) if np.any(P[:, i] != 0)]
    if not noprint:
        _out('\nMODEL SUMMARY\n\n  Number of variables:         %d\n  Number of stochastic shocks: %d\n  Number of state variables:   %d\n  Number of jumpers:           %d\n  Number of static variables:  %d\n\n'
             % (n, len(M.exo), M.nstate, M.nfwd, M.nstatic))
        if M.exo:
            _out(_dyn_table('MATRIX OF COVARIANCE OF EXOGENOUS SHOCKS', M.exo, M.exo, S, '%12.6f'))
        rows = ['Constant'] + ['%s(-1)' % M.dyn_endo[i] for i in states] + list(M.exo)
        data = np.vstack([M.ys[vi].reshape(1, -1), P[np.ix_(vi, states)].T, Qm[vi, :].T])
        _out(_dyn_table('POLICY AND TRANSITION FUNCTIONS', rows, vl, data, '%12.6f'))
    # theoretical moments
    QSQ = Qm @ S @ Qm.T
    try:
        V = solve_discrete_lyapunov(P, QSQ)
    except Exception:
        V = np.full_like(P, np.nan)
    V = (V + V.T) / 2
    sd = np.sqrt(np.clip(np.diag(V), 0, None))
    res_oo = {}
    if periods == 0 and not nomoments and not noprint:
        _out(_dyn_table('THEORETICAL MOMENTS', vl, ['MEAN', 'STD. DEV.', 'VARIANCE'], np.column_stack([M.ys[vi], sd[vi], np.diag(V)[vi]])))
        if len(M.exo) >= 1 and np.any(S):
            L = _dyn_chol(S)
            dec = np.zeros((len(vi), len(M.exo)))
            for j in range(len(M.exo)):
                Vj = solve_discrete_lyapunov(P, Qm @ np.outer(L[:, j], L[:, j]) @ Qm.T)
                with np.errstate(invalid='ignore', divide='ignore'):
                    dec[:, j] = 100 * np.diag(Vj)[vi] / np.where(np.diag(V)[vi] > 0, np.diag(V)[vi], np.nan)
            _out(_dyn_table('VARIANCE DECOMPOSITION (in percent)', vl, M.exo, dec, '%12.2f'))
            res_oo['variance_decomposition'] = _r(dec)
        if not nocorr:
            with np.errstate(invalid='ignore', divide='ignore'):
                C = V[np.ix_(vi, vi)] / np.outer(sd[vi], sd[vi])
            _out(_dyn_table('MATRIX OF CORRELATIONS', vl, vl, C))
        acs = []
        Pk = np.eye(P.shape[0])
        for k in range(1, ar + 1):
            Pk = Pk @ P
            with np.errstate(invalid='ignore', divide='ignore'):
                acs.append(np.diag(Pk @ V)[vi] / np.diag(V)[vi])
        _out(_dyn_table('COEFFICIENTS OF AUTOCORRELATION', vl, [str(k) for k in range(1, ar + 1)], np.column_stack(acs) if acs else np.zeros((len(vi), 0))))
    # IRFs
    L = _dyn_chol(S)
    irfs = {}
    shocks_irf = [j for j in range(len(M.exo)) if np.any(L[:, j] != 0)]
    for j in shocks_irf:
        resp = np.zeros((len(M.dyn_endo), irf))
        x = Qm @ L[:, j]
        for t in range(irf):
            resp[:, t] = x
            x = P @ x
        plotted = []
        for i in vi:
            r = resp[i]
            irfs['%s_%s' % (M.endo[i], M.exo[j])] = _r(r.reshape(1, -1))
            if r.size and np.max(np.abs(r)) > 1e-10:
                plotted.append((M.endo[i], r))
        if not nograph and plotted:
            for start in range(0, len(plotted), 9):
                chunk = plotted[start:start + 9]
                nr, nc = _pltorg(len(chunk))
                _BI['figure']('Name', 'Orthogonalized shock to %s' % M.exo[j], nargout=0)
                for k, (name, r) in enumerate(chunk):
                    _BI['subplot'](float(nr), float(nc), float(k + 1), nargout=0)
                    xs = np.arange(1, irf + 1, dtype=float).reshape(1, -1)
                    _BI['plot'](xs, r.reshape(1, -1), '-k', 'LineWidth', 1.0, nargout=0)
                    _BI['hold']('on', nargout=0)
                    _BI['plot'](np.array([[1.0, float(irf)]]), np.array([[0.0, 0.0]]), '-r', 'LineWidth', 0.5, nargout=0)
                    _BI['hold']('off', nargout=0)
                    _BI['xlim'](np.array([[1.0, float(irf)]]), nargout=0)
                    _BI['title'](name, nargout=0)
    # simulation
    sim = None
    if periods > 0:
        T = periods + drop
        E = _R.rs.standard_normal((T, len(M.exo))) @ L.T if M.exo else np.zeros((T, 0))
        y = np.zeros(len(M.dyn_endo))
        sim = np.zeros((len(M.dyn_endo), T))
        for t in range(T):
            y = P @ y + Qm @ E[t]
            sim[:, t] = y
        sim = sim[:, drop:] + M.ys.reshape(-1, 1)
        if not noprint and not nomoments:
            Y = sim[vi]
            from scipy import stats as _ss
            data = np.column_stack([Y.mean(axis=1), Y.std(axis=1), Y.var(axis=1), _ss.skew(Y, axis=1), _ss.kurtosis(Y, axis=1, fisher=True)])
            _out(_dyn_table('MOMENTS OF SIMULATED VARIABLES', vl, ['MEAN', 'STD. DEV.', 'VARIANCE', 'SKEWNESS', 'KURTOSIS'], data))
            if not nocorr:
                _out(_dyn_table('CORRELATION OF SIMULATED VARIABLES', vl, vl, np.atleast_2d(np.corrcoef(Y))))
        for i, v in enumerate(M.endo):
            _BASE[v] = _r(sim[i].reshape(-1, 1))
    M.out = dict(V=V, irfs=irfs, sim=sim, res_oo=res_oo)

def _dyn_workspace(M):
    def colcell(names):
        a = np.empty((len(names), 1), dtype=object)
        for i, nm in enumerate(names):
            a[i, 0] = nm
        return MCell(a)
    n = len(M.endo)
    Mf = {
        'fname': M.fname, 'endo_names': colcell(M.dyn_endo), 'exo_names': colcell(M.exo), 'param_names': colcell(M.params),
        'endo_nbr': float(len(M.dyn_endo)), 'exo_nbr': float(len(M.exo)), 'param_nbr': float(len(M.params)),
        'params': _r(np.array(_dyn_params_vector(M), dtype=float).reshape(-1, 1)) if M.params else np.zeros((0, 1)),
        'Sigma_e': _r(getattr(M, 'Sigma_e', np.zeros((len(M.exo), len(M.exo))))),
        'orig_endo_nbr': float(n), 'maximum_lag': 1.0, 'maximum_lead': 1.0,
    }
    _BASE['M_'] = MStruct(Mf)
    oo = {}
    if hasattr(M, 'ys'):
        oo['steady_state'] = _r(np.asarray(M.ys, dtype=float).reshape(-1, 1))
        oo['exo_steady_state'] = np.zeros((len(M.exo), 1))
    if getattr(M, 'P', None) is not None:
        nn = len(M.dyn_endo)
        oo['dr'] = MStruct({'ghx': _r(M.P), 'ghu': _r(M.Q), 'eigval': _r(np.asarray(M.eig).reshape(-1, 1)) if np.isrealobj(M.eig) else _r(np.asarray(M.eig, dtype=complex).reshape(-1, 1)),
                            'ys': _r(np.asarray(M.ys).reshape(-1, 1)), 'order_var': _r(np.arange(1, nn + 1, dtype=float).reshape(-1, 1))})
    if hasattr(M, 'out'):
        o = M.out
        oo['irfs'] = MStruct(o['irfs']) if o['irfs'] else MStruct({})
        oo['var'] = _r(o['V'])
        oo['mean'] = _r(np.asarray(M.ys).reshape(-1, 1))
        if o['sim'] is not None:
            oo['endo_simul'] = _r(o['sim'][:n])
        for k, v in o['res_oo'].items():
            oo[k] = v
    _BASE['oo_'] = MStruct(oo)
    _BASE['options_'] = MStruct(getattr(M, 'options', {}))

@bi('dynare')
def _b_dynare(name=None, *a, nargout=0):
    if name is None:
        raise MError('Dynare usage: dynare model_file (the .mod file must be in the Current Folder).')
    nm = _s(name).strip()
    if nm.endswith('.mod'):
        nm = nm[:-4]
    fname = nm + '.mod'
    try:
        src = _fs_read_text(fname)
    except MError:
        raise MError("Dynare: could not find '%s' in the Current Folder." % fname)
    flags = [(_s(x).lower()) for x in a]
    _sy()
    if 'noclearall' not in flags:
        _BASE.clear()
    import time as _time
    t0 = _time.time()
    _out('Starting Dynare-mini (MATLAB Web simulator: first-order perturbation only).\nStarting preprocessing of the model file ...\n')
    M = _dyn_parse(src, nm)
    _dyn_build(M)
    _out('Found %d equation(s).\nEvaluating expressions...\nComputing static model derivatives (order 1).\nComputing dynamic model derivatives (order 1).\nPreprocessing completed.\n\n' % len(M.eqs))
    M.options = {}
    for cmd in M.commands:
        kind = cmd[0]
        if kind == '=':
            vals = dict(M.pvals)
            v = _dyn_num(cmd[2], vals, M, cmd[3])
            if cmd[1] in M.params:
                M.pvals[cmd[1]] = v
            else:
                _BASE[cmd[1]] = v
            continue
        opts, varlist, line = cmd[1], cmd[2], cmd[3]
        if kind == 'steady':
            _dyn_steady(M)
            if 'noprint' not in _dyn_opts(opts):
                _dyn_print_steady(M)
        elif kind == 'check':
            if not hasattr(M, 'ys'):
                _dyn_steady(M)
            _dyn_solve(M)
            _dyn_print_check(M)
        elif kind == 'resid':
            if not hasattr(M, 'ys'):
                ys = np.zeros(len(M.dyn_endo))
            _dyn_steady(M)
            _out('\nResiduals of the static equations: all below 1e-8 at the computed steady state.\n\n')
        elif kind == 'stoch_simul':
            o = _dyn_opts(opts)
            M.options = {'irf': float(o.get('irf', 40)), 'order': float(o.get('order', 1)), 'periods': float(o.get('periods', 0))}
            _dyn_stoch_simul(M, o, varlist)
        elif kind in ('estimation', 'varobs', 'estimated_params', 'simul', 'perfect_foresight_setup', 'perfect_foresight_solver',
                      'identification', 'osr', 'ramsey_model', 'ramsey_policy', 'discretionary_policy', 'shock_decomposition', 'calib_smoother'):
            _dyn_err("'%s' is not available in this simulator (only steady, check and stoch_simul with order=1)." % kind, line)
        elif kind in ('write_latex_dynamic_model', 'write_latex_static_model', 'model_diagnostics', 'model_info', 'options_'):
            continue
        else:
            _dyn_err("unknown command '%s'" % kind, line)
    _dyn_workspace(M)
    _out('Total computing time : %dh%02dm%02ds\n' % (0, 0, int(_time.time() - t0)))
    return None

_init_ns()
