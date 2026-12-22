
# =====================================================================================
# mlrt_dyn3 (2.7): DYNARE-MINI, third-order perturbation (with Andreasen et al. pruning),
# identification, and estimation of occasionally binding constraints with the inversion filter
#   y = ys + gz z + 1/2 gzz z^2 + 1/2 ghs2 + 1/6 gzzz z^3 + 1/2 gzss z,   z = (states(-1), u)
# =====================================================================================
def _dyn_third(M):
    """F_www at the steady state: per equation a dict {(a, b, c): value} over all ordered triples"""
    from itertools import permutations
    sp = _sy(); wsyms = list(M.sym_p) + list(M.sym_0) + list(M.sym_m) + list(M.sym_e); pos = {s: i for i, s in enumerate(wsyms)}
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}; pt = {e: 0.0 for e in M.sym_e}
    for i in range(len(M.dyn_endo)):
        for s in (M.sym_p[i], M.sym_0[i], M.sym_m[i]): pt[s] = float(M.ys[i])
    T = []
    for eq in M.res:
        e = eq.xreplace(pv); vs = [s for s in e.free_symbols if s in pos]; d = {}
        for i, a in enumerate(vs):
            da = sp.diff(e, a)
            for j in range(i, len(vs)):
                dab = sp.diff(da, vs[j])
                if dab == 0: continue
                for k in range(j, len(vs)):
                    g = sp.diff(dab, vs[k])
                    if g == 0: continue
                    v = complex(sp.N(g.xreplace(pt)))
                    if abs(v.imag) > 1e-8 or not np.isfinite(v.real): _dyn_err('third derivatives are not finite at the steady state')
                    if v.real != 0:
                        for q in set(permutations((pos[a], pos[vs[j]], pos[vs[k]]))): d[q] = v.real
        T.append(d)
    return T

def _dyn_order3(M):
    o2 = M.o2; fp, f0, fm, fe = _dyn_jacobians(M); n, ne = fp.shape[0], fe.shape[1]; ns, nz, S = o2['ns'], o2['nz'], o2['S']; st = o2['states']; gz = o2['gz']; G2 = o2['gzz'].reshape(n, nz, nz); Sig = M.Sigma_e
    Mz = np.vstack([S @ gz, np.zeros((ne, nz))]); Mzz = np.zeros((nz, nz, nz)); Mzz[:ns] = np.tensordot(S, G2, 1); Es = np.zeros((n, nz)); Es[st, np.arange(ns)] = 1.0; Eu = np.hstack([np.zeros((ne, ns)), np.eye(ne)]); wz = np.vstack([gz @ Mz, gz, Es, Eu])
    wzz = np.zeros((3 * n + ne, nz, nz)); wzz[:n] = np.einsum('npq,pi,qj->nij', G2, Mz, Mz, optimize=True) + np.tensordot(gz, Mzz, 1); wzz[n:2 * n] = G2
    H2, H3 = _dyn_hessian(M), _dyn_third(M); sym = lambda X: X + X.transpose(0, 1, 3, 2) + X.transpose(0, 3, 2, 1)      # X[.., i, j, k] built as (ij)(k)
    R = np.zeros((n, nz, nz, nz))
    for k in range(n):
        for (a, b, c), v in H3[k].items(): R[k] += v * np.einsum('i,j,k->ijk', wz[a], wz[b], wz[c])
        X = np.zeros((nz, nz, nz))
        for (a, b), v in H2[k].items():
            if wzz[a].any(): X += v * np.multiply.outer(wzz[a], wz[b])
        R[k] += sym(X[None])[0]
    R += np.tensordot(fp, sym(np.einsum('npq,pij,qk->nijk', G2, Mzz, Mz, optimize=True)), 1)
    gs = gz[:, :ns]; A = f0 + fp @ gs @ S; Ai = np.linalg.inv(A); X = -np.tensordot(Ai, R, 1); B, C = -Ai @ fp, Mz.copy()
    for _ in range(60):                                       # doubling: X = D + B X (Mz x Mz x Mz)
        dX = np.tensordot(B, np.einsum('nijk,ia,jb,kc->nabc', X, C, C, C, optimize=True), 1); X = X + dX
        if np.abs(dX).max() < 1e-15 * max(1.0, np.abs(X).max()): break
        B, C = B @ B, C @ C
    g3 = X; gu = gz[:, ns:]; hs = o2['ghs2']; Guu = G2[:, ns:, ns:]; Shs = np.zeros(nz); Shs[:ns] = S @ hs; W2 = np.zeros(3 * n + ne); W2[:n] = np.einsum('nuv,uv->n', Guu, Sig) + hs + gs @ (S @ hs); W2[n:2 * n] = hs; GuM = np.einsum('nup,pj->nuj', G2[:, ns:, :], Mz)
    r = np.zeros((n, nz)); V = gu @ Sig @ gu.T; SG = np.einsum('au,uv,bvj->abj', gu, Sig, GuM, optimize=True)
    for k in range(n):
        for (a, b), v in H2[k].items():
            r[k] += v * W2[a] * wz[b]
            if a < n and b < n: r[k] += 2 * v * SG[a, b]
        for (a, b, c), v in H3[k].items():
            if a < n and b < n: r[k] += v * V[a, b] * wz[c]
    r += fp @ (np.einsum('nuvp,uv,pj->nj', g3[:, ns:, ns:, :], Sig, Mz, optimize=True) + np.einsum('npq,p,qj->nj', G2, Shs, Mz, optimize=True)); K = np.kron(np.eye(nz), A) + np.kron(Mz.T, fp)
    gss = np.linalg.solve(K, -r.reshape(-1, order='F')).reshape(n, nz, order='F'); M.o3 = {'gzzz': g3, 'gzss': gss}
    return M.o3

_dyn_o2_simulate0 = _dyn_o2_simulate
def _dyn_o2_simulate(M, E, y0=None, pruning=False):
    o3 = getattr(M, 'o3', None)
    if not o3: return _dyn_o2_simulate0(M, E, y0, pruning)
    o2 = M.o2; n, T, st, ns, nz = len(M.dyn_endo), len(E), o2['states'], o2['ns'], o2['nz']; gz, G2, hs, gss = o2['gz'], o2['gzz'].reshape(n, nz, nz), o2['ghs2'], o3['gzss']; G3 = o3['gzzz'].reshape(n * nz * nz, nz); out = np.zeros((n, T)); gs = gz[:, :ns]
    cub = lambda z: (((G3 @ z).reshape(n * nz, nz) @ z).reshape(n, nz) @ z) / 6
    y = np.zeros(n) if y0 is None else np.array(y0, float); yf, y2, y3 = y.copy(), np.zeros(n), np.zeros(n)
    with np.errstate(all='ignore'):
        for t in range(T):
            if pruning:
                z = np.concatenate([yf[st], E[t]]); s2 = np.concatenate([y2[st], np.zeros(len(E[t]))]); a, b = gz @ z, gs @ y2[st] + .5 * (G2 @ z) @ z + .5 * hs; c = gs @ y3[st] + (G2 @ z) @ s2 + cub(z) + .5 * gss @ z; yf, y2, y3 = a, b, c; out[:, t] = a + b + c
            else: z = np.concatenate([y[st], E[t]]); y = gz @ z + .5 * (G2 @ z) @ z + .5 * hs + cub(z) + .5 * gss @ z; out[:, t] = y
    return out

_dyn_o2_print_policy0 = _dyn_o2_print_policy
def _dyn_o2_print_policy(M, vl, vi):
    _dyn_o2_print_policy0(M, vl, vi); o3 = getattr(M, 'o3', None)
    if not o3: return
    nz = M.o2['nz']; nm = ['%s(-1)' % M.dyn_endo[i] for i in M.o2['states']] + list(M.exo); R, D = [], []
    for i in range(nz):
        c = .5 * o3['gzss'][vi, i]
        if np.abs(c).max() > 1e-14: R.append('%s,sigma,sigma' % nm[i]); D.append(c)
    for i in range(nz):
        for j in range(i, nz):
            for k in range(j, nz):
                c = o3['gzzz'][vi, i, j, k] * (1 / 6 if i == j == k else .5 if i == j or j == k else 1)
                if np.abs(c).max() > 1e-14: R.append('%s,%s,%s' % (nm[i], nm[j], nm[k])); D.append(c)
    if R: _out(_dyn_table('THIRD-ORDER TERMS', R, vl, np.array(D), '%12.6f'))

_dyn_order2_d3 = _dyn_order2
def _dyn_order2(M):
    r = _dyn_order2_d3(M)
    if getattr(M, 'want3', False): _dyn_order3(M)
    else: M.o3 = None
    return r
_dyn_stoch_simul_d3 = _dyn_stoch_simul
def _dyn_stoch_simul(M, opts, varlist):
    k = int(float(opts.get('order', 1)))
    if k > 3: _dyn_err('order=1, 2 and 3 are available in this simulator.')
    M.want3 = k == 3; M.o3 = None
    if k == 3: opts = dict(opts, order='2')
    try: return _dyn_stoch_simul_d3(M, opts, varlist)
    finally: M.want3 = False

# ---------------------------------------------------------------- identification
def _dyn_identification(M, opts, line=None):
    """local identification at one point: rank of the derivatives of the reduced form and of the moments of the observables"""
    from scipy.linalg import solve_discrete_lyapunov
    if not hasattr(M, 'ys'): _dyn_steady(M, quiet=True)
    lik = _DynLik(M); base = np.array(_dyn_params_vector(M), float); Sig = _dyn_sigma(M).copy(); it = []
    if getattr(M, 'estparams', None):
        for q in _dyn_parse_estparams(M):
            if q['kind'] in ('param', 'stderr'): it.append((q['kind'], q['name'], q['prior'].mean if q['prior'].mean is not None and np.isfinite(q['prior'].mean) else q['init']))
    else: it = [('stderr', e, math.sqrt(Sig[i, i])) for i, e in enumerate(M.exo)] + [('param', p, base[i]) for i, p in enumerate(M.params)]
    th0 = np.array([q[2] for q in it], float); obs = [M.dyn_endo.index(v) for v in (M.varobs or M.endo)]; L = int(float(opts.get('ar', 1))); sd0 = np.sqrt(np.diag(Sig)); C = np.where(np.outer(sd0, sd0) > 0, Sig / np.where(np.outer(sd0, sd0) > 0, np.outer(sd0, sd0), 1), np.eye(len(sd0)))
    def f(th):
        p, sd = base.copy(), sd0.copy()
        for (k, nm, _), v in zip(it, th):
            if k == 'param': p[M.params.index(nm)] = v
            else: sd[M.exo.index(nm)] = v
        r = lik.solve(p)
        if r is None: _dyn_err('identification: the model has no unique stable solution at the point where it is checked', line)
        ys, P, Q = r; W = Q @ (C * np.outer(sd, sd)) @ Q.T; tau = np.concatenate([ys, P.ravel(), W[np.tril_indices(len(W))]]); V = solve_discrete_lyapunov(P * (1 - 1e-12), W); m = [ys[obs], V[np.ix_(obs, obs)][np.tril_indices(len(obs))]]; A = V
        for _ in range(L): A = P @ A; m.append(A[np.ix_(obs, obs)].ravel())
        return tau, np.concatenate(m)
    D = [[], []]
    for j in range(len(th0)):
        h = 1e-4 * max(abs(th0[j]), 1e-2); g = []
        for s in (1, 2):
            e = np.zeros(len(th0)); e[j] = s * h; a, b = f(th0 + e), f(th0 - e); g.append([(u - v) / (2 * s * h) for u, v in zip(a, b)])
        for q in (0, 1): D[q].append((4 * g[0][q] - g[1][q]) / 3)
    nm = [('SE_' + q[1]) if q[0] == 'stderr' else q[1] for q in it]; ok = []; _out('\n==== Identification analysis ====\n\nTesting %s (%d parameters)\n\n' % ('prior mean' if getattr(M, 'estparams', None) else 'current parameter values', len(nm)))
    for q, (J, txt, w) in enumerate(((D[0], 'REDUCED-FORM (steady state, transition and shock matrices)', 'reduced form'), (D[1], 'MOMENTS (mean and autocovariances up to lag %d of %s)' % (L, ', '.join(M.varobs or M.endo)), 'moments of the observed variables'))):
        J = np.array(J).T; J = np.where(np.abs(J) < 1e-9 * max(1.0, np.abs(J).max()), 0, J); s = np.linalg.norm(J, axis=0); s1 = np.where(s > 0, s, 1); Z = J / s1; U, d, Vt = np.linalg.svd(Z, full_matrices=True); d = np.r_[d, np.zeros(max(0, len(nm) - len(d)))]; rk = int((d > 1e-6 * d[0]).sum()); ok.append((J, rk)); _out('%s\n  rank %d of %d' % (txt, rk, len(nm)))
        if rk == len(nm): _out(': all parameters are identified in the %s.\n\n' % w); continue
        _out('\n'); zero = [nm[j] for j in range(len(nm)) if s[j] == 0]
        for z in zero: _out('    %s is not identified: it has no effect on the %s.\n' % (z, w))
        N = Vt[rk:]; G = [j for j in range(len(nm)) if s[j] > 0 and np.abs(N[:, j]).max() > 1e-4]
        if G: _out('    not separately identified (collinear effects): %s\n' % ', '.join(nm[j] for j in G))
        _out('\n')
    M.ident = {'names': nm, 'theta': th0, 'J_reduced': ok[0][0], 'J_moments': ok[1][0], 'rank_reduced': float(ok[0][1]), 'rank_moments': float(ok[1][1])}
    Z = ok[1][0] / np.where(np.linalg.norm(ok[1][0], axis=0) > 0, np.linalg.norm(ok[1][0], axis=0), 1); cc = np.abs(Z.T @ Z) - np.eye(len(nm)); pr = sorted(((cc[i, j], nm[i], nm[j]) for i in range(len(nm)) for j in range(i)), reverse=True)[:5]
    if pr and pr[0][0] > .9: _out('Closest pairs (|cosine| of their effects on the moments):\n' + ''.join('    %-12s %-12s %.4f\n' % (b, a, c) for c, a, b in pr if c > .9) + '\n')

# ---------------------------------------------------------------- occbin: inversion-filter likelihood
import ast as _ast
class _OccVec(_ast.NodeTransformer):
    def visit_BoolOp(self, nd):
        self.generic_visit(nd); r = nd.values[0]
        for v in nd.values[1:]: r = _ast.BinOp(r, _ast.BitAnd() if isinstance(nd.op, _ast.And) else _ast.BitOr(), v)
        return r
    def visit_UnaryOp(self, nd):
        self.generic_visit(nd); return _ast.UnaryOp(_ast.Invert(), nd.operand) if isinstance(nd.op, _ast.Not) else nd
def _occ_cond_vec(text, M):
    known = set(M.endo) | set(M.exo); t = re.sub(r'\b([A-Za-z_]\w*)\s*\(\s*([+-]?\s*\d+)\s*\)', lambda m: _dyn_symname(m.group(1), int(m.group(2).replace(' ', ''))) if m.group(1) in known else m.group(0), text); t = t.replace('^', '**').replace('&&', ' and ').replace('||', ' or ').replace('~=', '!='); t = re.sub(r'(?<![<>=!])!(?!=)', ' not ', t); t = re.sub(r'~', ' not ', t).strip()
    code = compile(_ast.fix_missing_locations(_OccVec().visit(_ast.parse(t, mode='eval'))), '<occbin>', 'eval'); env = {'__builtins__': {}, 'exp': np.exp, 'log': np.log, 'sqrt': np.sqrt, 'abs': np.abs, 'max': np.maximum, 'min': np.minimum}; return lambda v: eval(code, env, v)
class _OccLik(object):
    def __init__(self, M, H=40, maxit=30):
        sp = _sy()
        if getattr(M, 'occ', None) is None: _occ_setup(M)
        self.M, self.H, self.maxit, n = M, H, maxit, len(M.dyn_endo); self.cons = [(_occ_cond_vec(c['bind'][0], M), _occ_cond_vec(c['relax'][0], M) if c['relax'] else None) for c in M.occ['cons']]; sub = {}
        for i in range(n): sub[M.sym_p[i]] = M.sym_0[i]; sub[M.sym_m[i]] = M.sym_0[i]
        for e in M.sym_e: sub[e] = 0
        self.fn = {}; args = list(M.sym_par) + list(M.sym_0)
        for key in range(1, 2 ** len(self.cons)):
            try: F = sp.Matrix(_occ_regime_res(M, {c['name']: bool(key >> i & 1) for i, c in enumerate(M.occ['cons'])}))
            except MError:
                if len(self.cons) == 1: raise
                continue
            self.fn[key] = [sp.lambdify([args], (F.jacobian(s) if s is not None else F).xreplace(sub), modules='numpy') for s in (M.sym_p, M.sym_0, M.sym_m, M.sym_e, None)]
        self.pv = None
    def loglik(self, P, Q, S, ys, obs, Y, presample=0, keep=False):
        M, H, n = self.M, self.H, len(ys); a = list(self.pv) + list(ys); par = dict(zip(M.params, self.pv)); T, k = Y.shape; mats, cache, PP = {}, {}, None; ne = Q.shape[1]; zero = (0,) * H
        if k != ne: raise MError('The occbin inversion filter needs as many observed variables as shocks (%d observed, %d shocks).' % (k, ne))
        Pw = np.empty((H + 1, n, n)); Pw[0] = np.eye(n)
        for h in range(H): Pw[h + 1] = P @ Pw[h]
        try: Si = np.linalg.inv(S); ldS = np.linalg.slogdet(S)[1]
        except np.linalg.LinAlgError: return -np.inf
        def dec(rg):
            r = cache.get(rg)
            if r is None:
                L = max(j for j in range(H) if rg[j]) + 1; Pn, Rn = P, np.zeros(n); Ps, Rs = [None] * L, [None] * L
                for j in range(L - 1, -1, -1):
                    if rg[j] not in mats:
                        if rg[j]:
                            if rg[j] not in self.fn: raise np.linalg.LinAlgError
                            mats[rg[j]] = [np.asarray(f(a), float).reshape(n, -1) for f in self.fn[rg[j]]]
                        else: J = _DLIK[0].jac; mats[0] = [np.asarray(f(a), float).reshape(n, -1) if f is not None else np.zeros((n, 0)) for f in J] + [np.zeros((n, 1))]
                    A, B, C_, D, c = mats[rg[j]]; G = np.linalg.inv(A @ Pn + B); Pn, Rn = -G @ C_, -G @ (c.ravel() + A @ Rn); Ps[j], Rs[j] = Pn, Rn
                r = cache[rg] = (Ps, Rs, -G @ D)
            return r
        y0, guess, ll, X = np.zeros(n), zero, 0.0, []
        for t in range(T):
            rg = guess; seen = set(); ok = ~np.isnan(Y[t]); idx = [obs[i] for i in range(k) if ok[i]]; tgt = Y[t][ok] - ys[idx]
            for _ in range(self.maxit):
                if rg == zero: Ps, Rs, Qt = [], [], Q; T0, R0 = P, np.zeros(n)
                else: Ps, Rs, Qt = dec(rg); T0, R0 = Ps[0], Rs[0]
                ZQ = Qt[idx]; base = T0 @ y0 + R0
                try: e = np.linalg.solve(ZQ, tgt - base[idx]) if ok.all() else np.linalg.lstsq(ZQ, tgt - base[idx], rcond=None)[0] if len(idx) else np.zeros(ne)
                except np.linalg.LinAlgError: return -np.inf
                y = base + Qt @ e; path = np.empty((H + 1, n)); path[0] = y; L = max(len(Ps), 1)
                for j in range(1, L): path[j] = Ps[j] @ path[j - 1] + Rs[j]
                path[L:] = Pw[1:H + 2 - L] @ path[L - 1]; lv = path + ys; v = dict(par); prev = np.vstack([y0 + ys, lv[:-2]])
                for i, nm in enumerate(M.dyn_endo): v[nm] = lv[:-1, i]; v[nm + '__p1'] = lv[1:, i]; v[nm + '__m1'] = prev[:, i]
                for nm in M.exo: v[nm] = 0.0
                w = np.array(rg); new = np.zeros(H, int)
                for i, (fb, fr) in enumerate(self.cons): was = (w >> i & 1) > 0; b = np.broadcast_to(fb(v), (H,)); r = ~np.broadcast_to(fr(v), (H,)) if fr is not None else b; new |= np.where(was, r, b).astype(int) << i
                new = tuple(int(q) for q in new)
                if new == rg: break
                if new in seen: return -np.inf
                seen.add(rg); rg = new
            else: return -np.inf
            if keep: X.append((y, e, rg[0]))
            if t >= presample and ok.any():
                if not ok.all(): W = ZQ @ S @ ZQ.T; u = tgt - base[idx]; ll -= .5 * (len(idx) * math.log(2 * math.pi) + np.linalg.slogdet(W)[1] + u @ np.linalg.solve(W, u))
                else: ll -= .5 * (k * math.log(2 * math.pi) + ldS + e @ Si @ e) + np.linalg.slogdet(ZQ)[1]
            y0 = y; guess = rg[1:] + (0,)
        return (ll, X) if keep else ll
_OLIK, _DLIK = [None], [None]
_DynLik_solve0 = _DynLik.solve
def _dynlik_solve(self, pvec):
    if _OLIK[0] is not None: _OLIK[0].pv = np.array(pvec, float); _DLIK[0] = self
    return _DynLik_solve0(self, pvec)
_DynLik.solve = _dynlik_solve
_kalman_loglik_o0 = _kalman_loglik
def _kalman_loglik(P, Q, S, ys, obs_idx, Y, presample=0, prefilter=False, Hm=None):
    if _OLIK[0] is None: return _kalman_loglik_o0(P, Q, S, ys, obs_idx, Y, presample, prefilter, Hm)
    if Hm is not None or prefilter: raise MError('Measurement error and prefilter are not available with the occbin inversion filter.')
    try: r = _OLIK[0].loglik(P, Q, S, ys, obs_idx, Y, presample)
    except np.linalg.LinAlgError: return -np.inf
    return r
_dyn_estimation_o0 = _dyn_estimation
def _dyn_estimation(M, opts, varlist, line):
    o = getattr(M, 'occ_opts', None) or {}
    if getattr(M, 'occ', None) is None or not any(k.startswith('likelihood_') for k in list(o) + list(opts)): return _dyn_estimation_o0(M, opts, varlist, line)
    if any('piecewise_kalman' in k for k in list(o) + list(opts)): _warn('The piecewise Kalman filter is not available in this simulator; the inversion filter is used instead.')
    _OLIK[0] = _OccLik(M, int(float(o.get('likelihood_check_ahead_periods', 40))), int(float(o.get('likelihood_maxit', 30))))
    _out('Likelihood: occbin inversion filter (piecewise-linear solution).\n')
    try:
        _dyn_estimation_o0(M, opts, varlist, line); r = _DynLik(M).solve(_dyn_params_vector(M)); L = _OLIK[0].loglik(r[1], r[2], _dyn_sigma(M), r[0], [M.dyn_endo.index(v) for v in M.varobs], _dyn_load_data(M, opts), keep=True) if r else None; b = (L[0], L[1], r[0]) if type(L) is tuple else None
        if b: n = len(M.endo); M.occ_sm = (np.array([q[0] for q in b[1]])[:, :n] + np.asarray(b[2])[:n], np.array([q[1] for q in b[1]]), np.array([[float(q[2] >> i & 1) for i in range(len(M.occ['cons']))] for q in b[1]]))
    finally: _OLIK[0] = _DLIK[0] = None

_dyn_workspace_d3 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_d3(M); oo = _BASE.get('oo_'); o3 = getattr(M, 'o3', None); dr = oo.f.get('dr') if oo is not None else None
    if o3 and type(dr) is MStruct: n = len(M.dyn_endo); ns = M.o2['ns']; dr.f.update(ghxxx=_r(o3['gzzz'][:, :ns, :ns, :ns].reshape(n, -1)), ghuuu=_r(o3['gzzz'][:, ns:, ns:, ns:].reshape(n, -1)), ghxss=_r(o3['gzss'][:, :ns]), ghuss=_r(o3['gzss'][:, ns:]))
    q = getattr(M, 'ident', None)
    if q and oo is not None: oo.f['identification'] = MStruct({'names': _ccol(q['names']), 'theta': _r(q['theta'].reshape(-1, 1)), 'J_reduced_form': _r(q['J_reduced']), 'J_moments': _r(q['J_moments']), 'rank_reduced_form': q['rank_reduced'], 'rank_moments': q['rank_moments']})
    s = getattr(M, 'occ_sm', None)
    if s and oo is not None: ob = oo.f.get('occbin'); ob = ob if type(ob) is MStruct else MStruct(); ob.f['smoother'] = MStruct({'alphahat': _r(s[0]), 'etahat': _r(s[1]), 'regime_history': _r(s[2])}); oo.f['occbin'] = ob
_init_ns()

# object methods are callable as functions: register the names that are not builtins yet, so that help, Tab completion and exist() know them
def _method_stub(n):
    def f(*a, nargout=1): raise MError("Undefined function '%s' for input arguments of type '%s'." % (n, _class(a[0]) if a else 'double'), 'MATLAB:UndefinedFunction')
    return f
for _mt in (_GR_M, _SSM_M, _RA_M, _MS_M, _BL_M, _LME_M, _PF_M, _GMD_M, _ML_M, {'kfoldLoss': 0, 'kfoldPredict': 0, 'solve': 0, 'fetchOutputs': 0, 'clearCache': 0, 'bestPoint': 0, 'oobError': 0, 'prob2struct': 0}):
    for _mn in _mt:
        if _mn not in _BI: _BI[_mn] = _method_stub(_mn)
if 'missing' not in _BI: _BI['missing'] = lambda nargout=1: MStr(np.array([[None]], dtype=object))
_init_ns()
def _mk_isequal(f0):
    def _isequal_new(a, b, *more, nargout=1):
        if type(a) is MCat or type(b) is MCat: r = _shape(a) == _shape(b) and np.array_equal(_cat_text(a), _cat_text(b))
        elif type(a) is MTable and type(b) is MTable: r = a.names == b.names and a.rt == b.rt and a.height() == b.height() and all(_isequal_new(p, q) for p, q in zip(a.cols, b.cols))
        elif type(a) is MDict or type(b) is MDict: r = type(a) is type(b) and set(a.d) == set(b.d) and all(_isequal_new(v, b.d[k]) for k, v in a.d.items())
        elif type(a) is MNew or type(b) is MNew: r = a is b or (type(a) is type(b) and a.cls == b.cls and set(a.f) == set(b.f) and all(_isequal_new(a.fld(k), b.fld(k)) for k in a.f))
        else: return f0(a, b, *more, nargout=nargout)
        return bool(r and (not more or _isequal_new(a, *more)))
    return _isequal_new
for _nm in ('isequal', 'isequaln'): _BI[_nm] = _mk_isequal(_BI[_nm])
_init_ns()
