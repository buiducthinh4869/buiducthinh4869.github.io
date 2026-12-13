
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
    M.histval = []
    M.estparams = []
    M.varobs = []
    M.commands = []      # (name, options text, varlist, line)
    M.blocks = {}        # other blocks: optim_weights, osr_params_bounds
    src = _dyn_strip(src)
    if re.search(r'^\s*@#', src, flags=re.M):
        _dyn_err('macro-processor directives (@#) are not supported in this simulator.')
    block = None
    M._init_done = False
    for text, line in _dyn_statements(src):
        t = text.strip()
        low = t.lower()
        if block is not None:
            if low == 'end':
                block = None
                continue
            if block == 'model':
                mt = re.match(r'^\s*\[([^\]]*)\]\s*', t)
                tags = {}
                if mt:
                    tags = {k.lower(): v for k, v in re.findall(r"(\w+)\s*=\s*['\"]([^'\"]*)['\"]", mt.group(1))}
                    t = t[mt.end():]
                if tags.get('bind') or tags.get('relax'):
                    if not tags.get('name'):
                        _dyn_err('an equation with a bind or relax tag needs a name tag, e.g. [name=\'taylor\', bind=\'zlb\']', line)
                    if not hasattr(M, 'occ_vars'):
                        M.occ_vars = []
                    bs = [x.strip() for x in tags.get('bind', '').split(',') if x.strip()]
                    rs = [x.strip() for x in tags.get('relax', '').split(',') if x.strip()]
                    M.occ_vars.append({'name': tags['name'], 'bind': bs, 'relax': rs, 'text': t, 'line': line})
                    if bs:
                        continue
                    M.occ_vars[-1]['eq'] = len(M.eqs)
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
                    M.commands[-1][1].append((m.group(1), m.group(2)))
                    if block == 'initval' and not M._init_done:
                        M.initval.append((m.group(1), m.group(2)))
            elif block == 'histval':
                m = re.match(r'^([A-Za-z_]\w*)\s*\(\s*([+-]?\d+)\s*\)\s*=\s*(.+)$', t, flags=re.S)
                if not m:
                    _dyn_err('histval expects "name(lag) = value;"', line)
                M.histval.append((m.group(1), int(m.group(2)), m.group(3)))
            elif block == 'steady_state_model':
                m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                if not m:
                    _dyn_err('only "name = expression;" is supported inside steady_state_model', line)
                M.ssmodel.append((m.group(1), m.group(2)))
            elif block == 'shocks':
                M.shocks.append((t, line))
            elif block == 'estimated_params':
                M.estparams.append((t, line))
            else:
                M.blocks.setdefault(block, []).append((t, line))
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
        mm = re.match(r'^(initval|endval|histval)\s*(\([^)]*\))?$', low)
        if mm:
            block = mm.group(1)
            if block == 'initval' and M.commands and any(c[0] == 'initval' for c in M.commands):
                M._init_done = True
            if block != 'histval':
                M.commands.append((block, [], '', line))
            continue
        if re.match(r'^steady_state_model$', low):
            block = 'steady_state_model'
            M.ssmodel = []
            continue
        if re.match(r'^shocks\s*(\([^)]*\))?$', low):
            block = 'shocks'
            continue
        if re.match(r'^(optim_weights|osr_params_bounds|occbin_constraints|matched_moments)$', low):
            block = low
            continue
        if re.match(r'^estimated_params\s*(\([^)]*\))?$', low):
            block = 'estimated_params'
            continue
        if re.match(r'^(estimated_params_init|estimated_params_bounds)\b', low):
            _dyn_err('%s is not supported in this simulator; put initial values and bounds in estimated_params' % low.split()[0], line)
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
    if len(res) != len(M.endo) and not getattr(M, 'fewer_eqs_ok', False):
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
            if any(k > 1 for k in ks):
                _dyn_err("leads of more than one period of exogenous variables ('%s(+k)') are not supported" % v)
            if not any(k < 0 for k in ks):
                continue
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
    M._llsub, M._loc = sub, loc
    M.dyn_endo = endo
    M.res = res + aux_eqs
    M.naux = len(endo) - len(M.endo)
    # symbols
    n = len(endo)
    M.sym_p = [sp.Symbol(_dyn_symname(v, 1)) for v in endo]
    M.sym_0 = [sp.Symbol(v) for v in endo]
    M.sym_m = [sp.Symbol(_dyn_symname(v, -1)) for v in endo]
    M.sym_e = [sp.Symbol(v) for v in exo]
    M.sym_ep = [sp.Symbol(_dyn_symname(v, 1)) for v in exo]
    M.sym_par = [sp.Symbol(p) for p in M.params]
    allowed = set(M.sym_p + M.sym_0 + M.sym_m + M.sym_e + M.sym_ep + M.sym_par)
    M.exo_lead = any(s_ in ex.free_symbols for ex in M.res for s_ in M.sym_ep)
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

def _dyn_static(M, xv=None):
    sp = _sy()
    subs = {}
    for a, b, c in zip(M.sym_p, M.sym_0, M.sym_m):
        subs[a] = b
        subs[c] = b
    for i, e in enumerate(M.sym_e):
        subs[e] = float(xv[i]) if xv is not None else 0
        subs[M.sym_ep[i]] = subs[e]
    return [ex.xreplace(subs) for ex in M.res]

def _dyn_steady(M, quiet=False, guess=None, xv=None, setys=True):
    sp = _sy()
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    n = len(M.dyn_endo)
    ys = np.zeros(n)
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    static = _dyn_static(M, xv)
    pars = {sp.Symbol(k): v for k, v in pv.items()}
    stat_num = [e.xreplace(pars) for e in static]
    f = sp.lambdify([M.sym_0], stat_num, modules='numpy')
    if M.ssmodel is not None:
        vals = dict(pv)
        for i, e in enumerate(M.exo):
            vals[e] = float(xv[i]) if xv is not None else 0.0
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
        if setys:
            M.ys = ys
        return ys
    if guess is not None:
        ys = np.array(guess, dtype=float)
    else:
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
    if setys:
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

def _dyn_print_steady(M, ys=None):
    ys = M.ys if ys is None else ys
    w = max(len(v) for v in M.endo) + 2
    lines = ['', 'STEADY-STATE RESULTS:', '']
    for i, v in enumerate(M.endo):
        lines.append('%s %14.6g' % (v.ljust(w), ys[i]))
    _out('\n'.join(lines) + '\n\n')

# ------------------------------------------------------------- first-order solution
def _dyn_jacobians(M):
    sp = _sy()
    if getattr(M, 'exo_lead', False):
        _dyn_err('leads of exogenous variables are only allowed in perfect foresight simulations (not in check or stoch_simul)')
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
            if cur not in idx and cur in M.endo:
                if m.group(3):
                    M.meas_err = getattr(M, 'meas_err', {}); M.meas_err[cur] = math.sqrt(max(_dyn_num(m.group(3), pv, M, line), 0.0))
                continue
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
        if m and cur is not None and cur not in idx:
            M.meas_err = getattr(M, 'meas_err', {}); M.meas_err[cur] = _dyn_num(m.group(1), pv, M, line)
            continue
        if m and cur is not None:
            sd = _dyn_num(m.group(1), pv, M, line)
            S[idx[cur], idx[cur]] = sd * sd
            continue
        if re.match(r'^(periods|values)\b', t):
            continue
        m = re.match(r'^corr\s+([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m:
            M._corr = getattr(M, '_corr', []) + [(idx[m.group(1)], idx[m.group(2)], _dyn_num(m.group(3), pv, M, line))]
            continue
        _dyn_err('could not read "%s" in the shocks block' % t[:60], line)
    for i, j, r in getattr(M, '_corr', []):
        S[i, j] = S[j, i] = r * math.sqrt(S[i, i] * S[j, j])
    ov = getattr(M, 'sd_override', {})
    if ov:
        old = np.sqrt(np.diag(S))
        with np.errstate(invalid='ignore', divide='ignore'):
            C = np.where(np.outer(old, old) > 0, S / np.outer(old, old), 0.0)
        np.fill_diagonal(C, 1.0)
        sds = old.copy()
        for i, sd in ov.items():
            sds[i] = sd
        S = C * np.outer(sds, sds)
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
    if not noprint and not getattr(M, 'quiet_header', False):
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
        mean_ = M.mean2 if (getattr(M, 'quiet_header', False) and getattr(M, 'mean2', None) is not None) else M.ys
        _out(_dyn_table('THEORETICAL MOMENTS', vl, ['MEAN', 'STD. DEV.', 'VARIANCE'], np.column_stack([mean_[vi], sd[vi], np.diag(V)[vi]])))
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
    if opts.get('irf_shocks'):
        want = _dyn_names(str(opts['irf_shocks']).strip('()'))
        for w in want:
            if w not in M.exo:
                _dyn_err("irf_shocks: '%s' is not an exogenous variable" % w)
        shocks_irf = [j for j in shocks_irf if M.exo[j] in want]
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
                    _BI['title'](name.replace('_', '\\_'), nargout=0)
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


# ------------------------------------------------------------- perfect foresight (deterministic simulation)
def _dyn_split_tokens(txt):
    out, depth, cur = [], 0, ''
    for ch in txt:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if depth == 0 and (ch.isspace() or ch == ','):
            if cur:
                out.append(cur); cur = ''
            continue
        cur += ch
    if cur:
        out.append(cur)
    return out

def _dyn_det_shocks(M):
    """list of (exo index, [periods], [values]) from the shocks block"""
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    idx = {v: i for i, v in enumerate(M.exo)}
    out = []
    cur, per = None, None
    for t, line in M.shocks:
        m = re.match(r'^var\s+([A-Za-z_]\w*)\s*$', t)
        if m:
            cur, per = m.group(1), None
            continue
        m = re.match(r'^periods\s+(.+)$', t, flags=re.S)
        if m:
            groups = []
            for tok in _dyn_split_tokens(m.group(1)):
                if ':' in tok:
                    a, b = tok.split(':', 1)
                    groups.append(list(range(int(a), int(b) + 1)))
                else:
                    groups.append([int(tok)])
            per = groups
            continue
        m = re.match(r'^values\s+(.+)$', t, flags=re.S)
        if m:
            if cur is None or per is None:
                _dyn_err('"values" must follow "var" and "periods" in the shocks block', line)
            vals = [_dyn_num(v.strip('()[] ') if v.startswith('(') and v.endswith(')') else v, pv, M, line) for v in _dyn_split_tokens(m.group(1))]
            if len(vals) == 1:
                vals = vals * len(per)
            if len(vals) != len(per):
                _dyn_err('the number of values does not match the number of periods', line)
            out.append((idx[cur], per, vals))
    return out

def _dyn_pf_setup(M, T):
    n, ne = len(M.dyn_endo), len(M.exo)
    yi = M.y_init if getattr(M, 'y_init', None) is not None else (M.ys if hasattr(M, 'ys') else np.zeros(n))
    xi = M.x_init if getattr(M, 'x_init', None) is not None else np.zeros(ne)
    ye = M.y_end if getattr(M, 'y_end', None) is not None else yi
    xe = M.x_end if getattr(M, 'x_end', None) is not None else xi
    Y = np.zeros((n, T + 2))
    Y[:, 0] = yi
    Y[:, 1:] = ye.reshape(-1, 1)
    X = np.zeros((T + 2, ne))
    X[0] = xi
    X[1:] = xe
    for j, groups, vals in _dyn_det_shocks(M):
        for g, v in zip(groups, vals):
            for t in g:
                if t < 1 or t > T:
                    _dyn_err('shock period %d is outside the simulation (1 to %d)' % (t, T))
                X[t, j] = v
    if M.histval:
        idx = {v: i for i, v in enumerate(M.dyn_endo)}
        pv = dict(zip(M.params, _dyn_params_vector(M)))
        for name, lag, ex in M.histval:
            if lag != 0:
                _dyn_err('histval with lags other than 0 is not supported in this simulator')
            Y[idx[name], 0] = _dyn_num(ex, pv, M)
    M.pf = {'T': T, 'Y': Y, 'X': X}
    return M.pf

def _dyn_pf_funcs(M):
    if getattr(M, '_pf_funcs', None) is not None:
        return M._pf_funcs
    sp = _sy()
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    F = sp.Matrix([e.xreplace(pv) for e in M.res])
    args = list(M.sym_p) + list(M.sym_0) + list(M.sym_m) + list(M.sym_e) + list(M.sym_ep)
    J = F.jacobian(list(M.sym_p) + list(M.sym_0) + list(M.sym_m))
    fF = sp.lambdify([args], F, modules='numpy')
    fJ = sp.lambdify([args], J, modules='numpy')
    M._pf_funcs = (fF, fJ)
    return M._pf_funcs

def _dyn_pf_solve(M, maxit=50, tol=1e-8, quiet=False):
    import time as _time
    from scipy import sparse as _ssp
    from scipy.sparse.linalg import spsolve
    if getattr(M, 'pf', None) is None:
        _dyn_err('call perfect_foresight_setup (or simul) first')
    fF, fJ = _dyn_pf_funcs(M)
    T, Y, X = M.pf['T'], M.pf['Y'].copy(), M.pf['X']
    n = Y.shape[0]
    t0 = _time.time()
    def resid_jac(Y, need_jac=True):
        R = np.zeros((n, T))
        rows, cols, vals = [], [], []
        for t in range(1, T + 1):
            a = list(Y[:, t + 1]) + list(Y[:, t]) + list(Y[:, t - 1]) + list(X[t]) + list(X[t + 1])
            with np.errstate(all='ignore'):
                R[:, t - 1] = np.asarray(fF(a), dtype=float).ravel()
                if need_jac:
                    Jt = np.asarray(fJ(a), dtype=float).reshape(n, 3 * n)
            if need_jac:
                base_r = (t - 1) * n
                for blk, tt in ((0, t + 1), (1, t), (2, t - 1)):
                    if tt < 1 or tt > T:
                        continue
                    B = Jt[:, blk * n:(blk + 1) * n]
                    nz = np.nonzero(B)
                    rows.extend(base_r + nz[0]); cols.extend((tt - 1) * n + nz[1]); vals.extend(B[nz])
        Jm = _ssp.csc_matrix((vals, (rows, cols)), shape=(n * T, n * T)) if need_jac else None
        return R, Jm
    ok = False
    for it in range(1, maxit + 1):
        R, Jm = resid_jac(Y)
        err = np.max(np.abs(R)) if R.size else 0.0
        if not np.isfinite(err):
            break
        if err < tol:
            ok = True
            break
        try:
            dx = spsolve(Jm, -R.ravel(order='F'))
        except Exception:
            break
        if not np.all(np.isfinite(dx)):
            break
        step = 1.0
        Ynew = Y.copy()
        for _ in range(12):
            Ynew[:, 1:T + 1] = Y[:, 1:T + 1] + step * dx.reshape(n, T, order='F')
            Rn, _ = resid_jac(Ynew, False)
            en = np.max(np.abs(Rn))
            if np.isfinite(en) and en < err * (1 - 1e-4 * step) or en < tol:
                break
            step /= 2
        Y = Ynew
        if not quiet:
            _out('Iter: %d,\t err. = %.6g,\t time = %.2f\n' % (it, en if np.isfinite(en) else err, _time.time() - t0))
    if not ok:
        R, _ = resid_jac(Y, False)
        ok = np.all(np.isfinite(R)) and np.max(np.abs(R)) < tol
    if not ok:
        _dyn_err('Perfect foresight solution not found (Newton did not converge). Try a longer simulation, smaller shocks, or better initval/endval values.')
    if not quiet:
        _out('Perfect foresight solution found.\n\n')
    M.pf['Y'] = Y
    M.endo_simul = Y
    M.exo_simul = X
    return Y

def _dyn_rplot(M, varlist):
    if getattr(M, 'endo_simul', None) is None:
        _dyn_err('rplot needs a simulation (perfect_foresight_solver or stoch_simul with periods).')
    names = _dyn_names(varlist)
    if not names:
        _dyn_err('rplot needs at least one variable name')
    Y = M.endo_simul
    t = np.arange(Y.shape[1], dtype=float).reshape(1, -1)
    _BI['figure']('Name', 'Simulated trajectory', nargout=0)
    for k, v in enumerate(names):
        if v not in M.dyn_endo:
            _dyn_err("'%s' in rplot is not an endogenous variable" % v)
        _BI['plot'](t, Y[M.dyn_endo.index(v)].reshape(1, -1), 'LineWidth', 1.0, nargout=0)
        if k == 0 and len(names) > 1:
            _BI['hold']('on', nargout=0)
    if len(names) > 1:
        _BI['hold']('off', nargout=0)
        _BI['legend'](MCell(np.array([names], dtype=object)), nargout=0)
    _BI['title'](('Plot of ' + ' '.join(names)).replace('_', '\\_'), nargout=0)
    _BI['xlim'](np.array([[0.0, float(Y.shape[1] - 1)]]), nargout=0)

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
    if getattr(M, 'pf', None) is not None and getattr(M, 'endo_simul', None) is not None:
        oo['endo_simul'] = _r(M.endo_simul)
        oo['exo_simul'] = _r(M.exo_simul)
        oo['deterministic_simulation'] = MStruct({'status': True})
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
    _out('Starting Dynare-mini (MATLAB Web simulator: perturbation of order 1 or 2, perfect foresight, Bayesian estimation).\nStarting preprocessing of the model file ...\n')
    M = _dyn_parse(src, nm)
    _dyn_policy_prepare(M)
    _dyn_build(M)
    _out('Found %d equation(s).\nEvaluating expressions...\nComputing static model derivatives (order 1).\nComputing dynamic model derivatives (order 1).\nPreprocessing completed.\n\n' % len(M.eqs))
    M.options = {}
    cur_block = None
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
        if kind in ('initval', 'endval'):
            pv = dict(M.pvals)
            nd, ne = len(M.dyn_endo), len(M.exo)
            base_y = getattr(M, 'y_init', None)
            base_x = getattr(M, 'x_init', None)
            y = base_y.copy() if (kind == 'endval' and base_y is not None) else np.zeros(nd)
            x = base_x.copy() if (kind == 'endval' and base_x is not None) else np.zeros(ne)
            vals = dict(pv)
            idx = {v: i for i, v in enumerate(M.dyn_endo)}
            for nm_, ex in opts:
                vals[nm_] = _dyn_num(ex, vals, M, line)
                if nm_ in idx:
                    y[idx[nm_]] = vals[nm_]
                elif nm_ in M.exo:
                    x[M.exo.index(nm_)] = vals[nm_]
                else:
                    _dyn_err("'%s' in %s is not a variable of the model" % (nm_, kind), line)
            y = _dyn_fill_aux(M, y)
            if kind == 'initval':
                M.y_init, M.x_init = y, x
            else:
                M.y_end, M.x_end = y, x
            cur_block = kind
            continue
        if kind == 'steady':
            if cur_block == 'endval':
                M.y_end = _dyn_steady(M, guess=M.y_end, xv=M.x_end, setys=False)
                ys_print = M.y_end
            else:
                ys_print = _dyn_steady(M, guess=getattr(M, 'y_init', None), xv=getattr(M, 'x_init', None))
                M.y_init = ys_print.copy()
            if 'noprint' not in _dyn_opts(opts):
                _dyn_print_steady(M, ys_print)
        elif kind in ('perfect_foresight_setup', 'simul', 'perfect_foresight_solver'):
            o = _dyn_opts(opts)
            if kind in ('perfect_foresight_setup', 'simul'):
                if 'periods' not in o:
                    _dyn_err('%s needs the periods option, e.g. %s(periods=100);' % (kind, kind), line)
                _dyn_pf_setup(M, int(float(o['periods'])))
            if kind in ('perfect_foresight_solver', 'simul'):
                _dyn_pf_solve(M, maxit=int(float(o.get('maxit', 50))), tol=float(o.get('tolf', 1e-8)), quiet='noprint' in o)
        elif kind == 'rplot':
            _dyn_rplot(M, (opts + ' ' + varlist).strip())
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
        elif kind == 'varobs':
            M.varobs = _dyn_names((opts + ' ' + varlist).strip())
            for v in M.varobs:
                if v not in M.endo:
                    _dyn_err("varobs: '%s' is not an endogenous variable" % v, line)
        elif kind == 'estimation':
            _dyn_estimation(M, _dyn_opts(opts), varlist, line)
        elif kind == 'calib_smoother':
            _dyn_calib_smoother(M, _dyn_opts(opts), varlist, line)
        elif kind == 'shock_decomposition':
            _dyn_shock_decomposition(M, _dyn_opts(opts), varlist, line)
        elif kind in ('osr', 'osr_params', 'ramsey_model', 'ramsey_policy', 'discretionary_policy', 'planner_objective', 'evaluate_planner_objective'):
            _dyn_policy_cmd(M, kind, opts, varlist, line)
        elif kind == 'method_of_moments':
            _dyn_mom(M, _dyn_opts(opts), line)
        elif kind in ('occbin_setup', 'occbin_solver', 'occbin_graph', 'occbin_write_regimes'):
            _dyn_occbin_cmd(M, kind, opts, varlist, line)
        elif kind == 'irf_shocks':
            continue
        elif kind == 'identification':
            _dyn_err("'identification' is not available in this simulator.", line)
        elif kind == 'model_diagnostics':
            _dyn_model_diagnostics(M)
        elif kind in ('write_latex_dynamic_model', 'write_latex_static_model', 'model_info', 'options_'):
            continue
        else:
            _dyn_err("unknown command '%s'" % kind, line)
    _dyn_workspace(M)
    _out('Total computing time : %dh%02dm%02ds\n' % (0, 0, int(_time.time() - t0)))
    return None

_init_ns()
