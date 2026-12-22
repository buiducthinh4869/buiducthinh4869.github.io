"""Survey estimation (svyset, svy:) and multiple imputation (mi)."""
import math
import re

import numpy as np
from scipy import stats as sps

from . import expr as E
from . import grp
from .design import coef_table, right_lines, build_design
from .errors import StataError
from .estim import assemble, detect_omitted, wald_test, sandwich
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .interp import command, prefix
from .lang import posted
from .syntax import parse_command, split_top, Options, parse_numlist


# ================================================================ svyset
@command('svyset')
def cmd_svyset(ip, cmd, rest, by):
    d = ip.data
    if not rest.strip():
        s = getattr(d, 'svy', None)
        if not s:
            ip.txt('no survey characteristics are set\n')
        else:
            _svy_show(ip, s)
        return
    if rest.strip().startswith(',') and 'clear' in rest:
        d.svy = None
        return
    st = [q.strip() for q in rest.split('||')]
    p = parse_command(st[0])
    psu = p.body.strip() or None
    if psu == '_n':
        psu = None
    o = p.opts
    vt = o.get('vce') or 'linearized'
    if not vt.startswith('lin'):
        raise StataError(f'svyset, vce({vt}) is not supported in EconStat; only linearized', 198)
    s = {'psu': d.resolve(psu) if psu else None, 'w': p.weight, 'strata': d.resolve(o.get('strata', 3)) if o.get('strata', 3) else None, 'fpc': d.resolve(o.get('fpc')) if o.get('fpc') else None,
         'single': (o.get('singleunit', 6) or 'missing')}
    if len(st) > 1:
        ip.txt('Note: stage 1 is sampled with replacement or its fpc() is negligible; further stages are ignored, as Stata does without fpc().\n' if not s['fpc'] else 'Note: only the first-stage fpc() is used in EconStat.\n')
    d.svy = s
    _svy_show(ip, s)


def _svy_show(ip, s):
    ip.txt(f'\nSampling weights: {s["w"][1].strip("= ") if s["w"] else "<none>"}\n             VCE: linearized\n     Single unit: {s["single"]}\n        Strata 1: {s["strata"] or "<one>"}\n Sampling unit 1: {s["psu"] or "<observations>"}\n           FPC 1: {s["fpc"] or "<zero>"}\n')


class Svy:
    def __init__(self, ip):
        d = ip.data
        s = getattr(d, 'svy', None)
        if not s:
            raise StataError('data not set up for svy, use svyset', 119)
        self.s = s
        n = d.n
        self.w = np.ones(n) if not s['w'] else np.asarray(E.eval_expr(s['w'][1].lstrip('= '), E.Ctx(ip, d)), float) * np.ones(n)
        self.ok = ~np.isnan(self.w) & (self.w >= 0)
        self.str = d.cols[s['strata']] if s['strata'] else np.zeros(n)
        self.psu = d.cols[s['psu']] if s['psu'] else np.arange(n, dtype=float)
        for a in (self.str, self.psu):
            self.ok &= ~np.isnan(a) if a.dtype != object else a != ''
        self.fpc = d.cols[s['fpc']] if s['fpc'] else None

    def freeze(self, m):
        """Design on the estimation sample m (whole-sample design, not the subpopulation)."""
        self.m = m
        self.h = grp.codes([self.str[m]])
        self.c = grp.codes([self.str[m], self.psu[m]])
        self.H, self.C = int(self.h.max()) + 1, int(self.c.max()) + 1
        self.hc = np.zeros(self.C, int)
        self.hc[self.c] = self.h
        self.nh = np.bincount(self.hc, minlength=self.H)
        self.df = self.C - self.H
        self.fh = np.zeros(self.H)
        if self.fpc is not None:
            f = np.zeros(self.H)
            f[self.h] = self.fpc[m]
            self.fh = np.where(f <= 1, f, self.nh / f)
        self.W = self.w[m]

    def cov(self, S):
        """Linearized variance of the total of the rows of S (already weighted)."""
        T = np.zeros((self.C, S.shape[1]))
        np.add.at(T, self.c, S)
        M = np.zeros((self.H, S.shape[1]))
        np.add.at(M, self.hc, T)
        k = self.nh
        D = T - (M / k[:, None])[self.hc]
        sg = k == 1
        r = np.where(sg, 0.0, k / np.maximum(k - 1, 1)) * (1 - self.fh)
        if sg.any():
            md = self.s['single']
            if md.startswith('mis'):
                raise StataError('stratum with a single sampling unit: missing standard errors; use svyset ..., singleunit(certainty|centered|scaled)', 460)
            if md.startswith('cen'):
                g = T.sum(0) / self.C
                bad = sg[self.hc]
                D[bad] = T[bad] - g
                r = np.where(sg, 1.0, r)
            elif md.startswith('sca'):
                r = r * self.H / max((~sg).sum(), 1)
        return (D * r[self.hc][:, None]).T @ D


def _hdr(ip, S, title, n, npop, extra, sub=None):
    ip.txt(f'\nSurvey: {title}\n\n')
    L = [f'Number of strata = {comma_int(S.H):>5}', f'Number of PSUs   = {comma_int(S.C):>5}'] + ([''] * 6)
    R = [('Number of obs', comma_int(n)), ('Population size', g_fmt(npop, 10).strip())] + ([('Subpop. no. obs', comma_int(sub[0])), ('Subpop. size', g_fmt(sub[1], 10).strip())] if sub else []) + [('Design df', comma_int(S.df))] + extra
    for i, (a, b) in enumerate(R):
        ip.txt(f'{L[i] if i < 2 else "":<48}{a:<16} = {b:>11}\n')
    ip.txt('\n')


@prefix('svy')
def svy_prefix(ip, name, spec, body, by):
    o = Options(spec.strip().lstrip(','))
    pc = body.strip().split(None, 1)
    c, arg = pc[0], (pc[1] if len(pc) > 1 else '')
    full = next((q for q, k in (('mean', 4), ('total', 5), ('proportion', 4), ('ratio', 5), ('regress', 3), ('tabulate', 2), ('logit', 5), ('logistic', 6), ('probit', 5), ('cloglog', 7), ('poisson', 5), ('nbreg', 5),
                                 ('ologit', 5), ('oprobit', 5), ('mlogit', 5), ('ivregress', 5), ('tobit', 5), ('glm', 3), ('fracreg', 7), ('heckman', 7), ('intreg', 6), ('stcox', 5)) if q.startswith(c) and len(c) >= k), None)
    if full is None:
        raise StataError(f'{c} is not supported by svy with vce(linearized)', 322)
    d = ip.data
    S = Svy(ip)
    sp = o.get('subpop', 3)
    sub = np.ones(d.n, bool)
    if sp:
        q = sp.strip()
        if q.startswith('if '):
            sub = np.asarray(E.eval_expr(q[3:], E.Ctx(ip, d)), float) * np.ones(d.n)
        else:
            t = q.split(None, 1)
            sub = d.cols[d.resolve(t[0])]
            if len(t) > 1:
                z = np.asarray(E.eval_expr(t[1].replace('if ', '', 1), E.Ctx(ip, d)), float)
                sub = np.where((z != 0) & (z == z), sub, 0)
        S.ok &= ~np.isnan(sub)
        sub = np.nan_to_num(sub) != 0
    if full in ('mean', 'total', 'proportion', 'ratio'):
        return _svy_desc(ip, S, full, arg, sub, bool(sp))
    if full == 'tabulate':
        return _svy_tab(ip, S, arg, sub, bool(sp))
    return _svy_model(ip, S, full, arg, sub, bool(sp))


def _mask(ip, S, p, need):
    """Estimation sample: `if` restricts the design; missing values outside the subpopulation do not matter."""
    m = ip.mark(p) & S.ok
    return m & need


def _svy_desc(ip, S, what, arg, sub, hs):
    p = parse_command(arg)
    d = ip.data
    ok = np.ones(d.n, bool)
    spec = []
    if what == 'ratio':
        for t in split_top(re.sub(r'\s*/\s*', '/', p.body)):
            t = t.strip('()')
            nm, t = t.split(':') if ':' in t else (None, t)
            a, b = [d.resolve(q.strip()) for q in t.split('/')]
            spec.append((nm or f'_ratio_{len(spec) + 1}', a, b))
        vs = [v for q in spec for v in q[1:]]
    else:
        vs = d.expand_varlist([re.sub(r'^i\.', '', t) for t in split_top(p.body)])
    for v in vs:
        ok &= ~np.isnan(d.cols[v])
    ov = None
    if p.opts.get('over'):
        ov = d.resolve(p.opts.get('over').replace(',', ' ').split()[0])
        ok &= ~np.isnan(d.cols[ov])
    S.freeze(_mask(ip, S, p, ok | ~sub))
    m = S.m
    s0 = sub[m].astype(float)
    W = S.W
    names, show, b, L = [], [], [], []
    for l in (np.unique(d.cols[ov][m & sub]) if ov else [None]):
        s = s0 if l is None else s0 * (d.cols[ov][m] == l)
        ot, ol = ('', '') if l is None else (f'@{num_to_macro(l)}.{ov}', d.value_text(ov, l) or num_to_macro(l))
        N = W @ s
        fx = lambda v: np.where(s != 0, d.cols[v][m], 0)
        if what == 'ratio':
            for nm, a, c in spec:
                x, z = fx(a), fx(c)
                r = (W @ x) / (W @ z)
                names.append(nm + ot)
                show.append((nm if ot else None, ol or nm))
                b.append(r)
                L.append(W * (x - r * z) / (W @ z))
            continue
        for v in vs:
            x = fx(v)
            if what == 'proportion':
                for q in np.unique(d.cols[v][m & sub]):
                    r = W @ (s * (x == q)) / N
                    names.append(f'{num_to_macro(q)}.{v}{ot}')
                    show.append((v, ((d.value_text(v, q) or num_to_macro(q)) + ' ' + ol).strip()))
                    b.append(r)
                    L.append(W * s * ((x == q) - r) / N)
                continue
            names.append(('c.' if ot else '') + v + ot)
            show.append((v if ot else None, ol or v))
            t = W @ (x * s)
            b.append(t if what == 'total' else t / N)
            L.append(W * s * x if what == 'total' else W * s * (x - t / N) / N)
    b, V = np.array(b), S.cov(np.column_stack(L))
    n = int(m.sum())
    est = posted(names, b, V, m, df_r=S.df, N=n, cmd=what)
    est['macros'].update(prefix='svy', vcetype='Linearized')
    est['scalars'].update(N_pop=W.sum(), N_psu=S.C, N_strata=S.H, df_r=S.df)
    if hs:
        est['scalars'].update(N_sub=int(s0.sum()), N_subpop=W @ s0)
    est['deff'] = (S, np.column_stack(L), W)

    def replay(ip_):
        _hdr(ip_, S, {'mean': 'Mean', 'total': 'Total', 'proportion': 'Proportion', 'ratio': 'Ratio'}[what] + ' estimation', n, W.sum(), [], (int(s0.sum()), W @ s0) if hs else None)
        t = sps.t.ppf(.5 + ip_.level / 200, S.df)
        ip_.txt('-' * 65 + f'\n{"":>13}|{"Linearized":>23}{"Logit" if what == "proportion" else "":>19}\n{"":>13}|{what.capitalize():>11}  std. err.     [{ip_.level:g}% conf. interval]\n' + '-' * 13 + '+' + '-' * 51 + '\n')
        last = None
        for (h, l), c, se in zip(show, b, np.sqrt(np.diag(V))):
            if h and h != last:
                ip_.txt(f'{abbrev(h):>12} |\n')
                last = h
            lo, hi = c - t * se, c + t * se
            if what == 'proportion' and 0 < c < 1:
                g, e = math.log(c / (1 - c)), t * se / (c * (1 - c))
                lo, hi = 1 / (1 + math.exp(-g + e)), 1 / (1 + math.exp(-g - e))
            ip_.txt(f'{l[:12]:>12} |')
            ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(se, 9):>11}{g_fmt(lo, 9):>16}{g_fmt(hi, 9):>12}\n')
        ip_.txt('-' * 65 + '\n')

    def estat(ip_, sb, pp):
        if not sb.startswith('eff'):
            raise StataError(f'estat {sb} not supported after svy', 321)
        ip_.txt('\n' + '-' * 58 + f'\n{"":>13}|{"Linearized":>23}\n{"":>13}|{what.capitalize():>11}  std. err.        DEFF      DEFT\n' + '-' * 13 + '+' + '-' * 44 + '\n')
        for (h, l), c, se, Lj in zip(show, b, np.sqrt(np.diag(V)), np.column_stack(L).T):
            z = Lj / W * W.sum()
            s2 = (W @ (z - (W @ z) / W.sum()) ** 2) / W.sum() * n / (n - 1)
            dv = se ** 2 / (s2 / n)
            ip_.txt(f'{l[:12]:>12} |')
            ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(se, 9):>11}{g_fmt(dv, 7):>13}{g_fmt(math.sqrt(dv), 7):>10}\n')
        ip_.txt('-' * 58 + '\n')
    est['replay'], est['estat'] = replay, estat
    ip.set_estimation(est)
    replay(ip)


def _svy_tab(ip, S, arg, sub, hs):
    p = parse_command(arg)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    ok = np.ones(d.n, bool)
    for v in vs:
        ok &= ~np.isnan(d.cols[v])
    S.freeze(_mask(ip, S, p, ok | ~sub))
    m, W = S.m, S.W
    s = sub[m].astype(float)
    n, npop = int(m.sum()), W.sum()
    A = d.cols[vs[0]][m]
    lr = np.unique(A[s > 0])
    lb = lambda v, l: (d.value_text(v, l) or num_to_macro(l))[:9]
    N = W @ s
    if len(vs) == 1:
        _hdr(ip, S, 'One-way table', n, npop, [], (int(s.sum()), N) if hs else None)
        ip.txt('-' * 11 + '-' * 13 + f'\n{abbrev(vs[0], 9):>9} | proportion\n' + '-' * 10 + '+' + '-' * 13 + '\n')
        P = [W @ (s * (A == l)) / N for l in lr]
        for l, q in zip(lr, P):
            ip.txt(f'{lb(vs[0], l):>9} |{q:>11.4f}\n')
        ip.txt(f'{"":>9} |\n{"Total":>9} |{1:>11}\n' + '-' * 24 + '\n')
        return
    B = d.cols[vs[1]][m]
    lc = np.unique(B[s > 0])
    P = np.array([[W @ (s * (A == a) * (B == b)) / N for b in lc] for a in lr])
    pr, pc = P.sum(1), P.sum(0)
    kind = 'row' if p.opts.has('row') else ('column' if p.opts.has('column', 3) else 'cell')
    Q = P / pr[:, None] if kind == 'row' else (P / pc if kind == 'column' else P)
    if p.opts.has('percent', 3):
        Q = Q * 100
    u = 100 if p.opts.has('percent', 3) else 1
    _hdr(ip, S, 'Two-way table', n, npop, [], (int(s.sum()), N) if hs else None)
    w = 9 * len(lc) + 10
    ip.txt('-' * (11 + w) + f'\n{"":>9} |{abbrev(d.varlab.get(vs[1]) or vs[1], 20):^{w}}\n{abbrev(vs[0], 9):>9} |' + ''.join(f'{lb(vs[1], l):>9}' for l in lc) + f'{"Total":>9}\n' + '-' * 10 + '+' + '-' * w + '\n')
    f4 = lambda z: f'{z:>9.4g}'
    for i, l in enumerate(lr):
        ip.txt(f'{lb(vs[0], l):>9} |')
        ip.res(''.join(f4(z) for z in Q[i]) + f4(u if kind == 'row' else (pr[i] * u)) + '\n')
    tot = [u] * len(lc) if kind == 'column' else pc * u
    ip.txt(f'{"":>9} |\n{"Total":>9} |' + ''.join(f4(z) for z in tot) + f4(u) + '\n' + '-' * (11 + w) + f'\nKey: {kind} {"percentage" if u == 100 else "proportion"}\n')
    # Pearson statistic with the second-order Rao–Scott (design-based F) correction
    ns = int(s.sum())
    R, C = len(lr), len(lc)
    E0 = np.outer(pr, pc)
    X2 = ns * np.sum((P - E0) ** 2 / E0)
    Lz = np.column_stack([W * s * (((A == a) & (B == b)) - P[i, j]) / N for i, a in enumerate(lr) for j, b in enumerate(lc)])
    V = S.cov(Lz)
    p0 = P.ravel()
    X1 = np.column_stack([np.kron((np.arange(R) == i).astype(float), np.ones(C)) for i in range(R)] + [np.kron(np.ones(R), (np.arange(C) == j).astype(float)) for j in range(1, C)])
    X2m = np.column_stack([np.kron((np.arange(R) == i).astype(float), (np.arange(C) == j).astype(float)) for i in range(1, R) for j in range(1, C)])
    Vs = (np.diag(p0) - np.outer(p0, p0)) / ns
    Z = X2m - X1 @ np.linalg.pinv(X1.T @ Vs @ X1) @ (X1.T @ Vs @ X2m)
    D_ = np.linalg.pinv(Z.T @ Vs @ Z) @ (Z.T @ V @ Z)
    t1, t2 = np.trace(D_), np.trace(D_ @ D_)
    d1 = t1 ** 2 / t2
    d2 = d1 * S.df
    F = X2 / t1
    pv = sps.f.sf(F, d1, d2)
    ip.txt(f'\n  Pearson:\n    Uncorrected   chi2({(R - 1) * (C - 1)})         = {X2:>10.4f}\n    Design-based  F({d1:.2f}, {d2:.2f}) = {F:>10.4f}     P = {pv:.4f}\n')
    ip.set_r(scalars={'F_Pear': F, 'df1_Pear': d1, 'df2_Pear': d2, 'p_Pear': pv, 'cun_Pear': X2, 'N': n})


def _svy_model(ip, S, cmd, arg, sub, hs):
    """Pseudo-ML point estimates with weights, then the linearized VCE from the scores."""
    d = ip.data
    p = parse_command(arg)
    if p.weight:
        raise StataError('weights are taken from svyset', 101)
    tw, ts, tp = '__svyw', '__svys', '__svyc'
    keep = list(d.vars)
    q0 = ip.quiet
    ip.quiet += 1
    try:
        d.add_var(tw, S.w, 'double')
        d.add_var(ts, (sub & S.ok & (S.w > 0)).astype(float), 'byte')
        opt = p.opts.raw or ''
        wt = f' [pweight={tw}]'
        if cmd == 'stcox':
            raise StataError('svy: stcox is not supported in EconStat', 322)
        iff = f' if {ts}==1' + (f' & ({p.if_exp})' if p.if_exp else '') + (f' in {p.in_range}' if p.in_range else '')
        ip.dispatch(f'{cmd} {p.body}{iff}{wt}, {opt} vce(robust)')
        est = ip.est
        em = est['sample']
        sc = est.get('scores')
        if cmd == 'regress':
            sc = _lin_scores(ip, est, S, em)
        if sc is None:
            raise StataError(f'svy: {cmd} is not supported in EconStat (no scores)', 322)
        U, act = sc[0], list(sc[1])
        br = est.get('bread')
        A = br[0] if isinstance(br, tuple) else br
        if A is None:
            raise StataError(f'svy: {cmd} is not supported in EconStat', 322)
    finally:
        ip.quiet = q0
        for v in (tw, ts, tp):
            if v in d.vars and v not in keep:
                d.drop_vars([v])
    m = (S.ok & ip.mark(p) & ~sub) | em
    S.freeze(m)
    F = np.zeros((d.n, U.shape[1]))
    F[em] = U
    Vb = A @ S.cov(F[m]) @ A.T
    V = np.zeros_like(est['V'])
    if V.shape == Vb.shape:
        V = Vb
    else:
        V[np.ix_(act, act)] = Vb
    est['V'] = V
    est['df_r'] = S.df
    est['stat'] = 't'
    nms = est['names']
    first = nms[0].split(':')[0] if ':' in nms[0] else None
    ix = [j for j, nm in enumerate(nms) if V[j, j] > 0 and not nm.endswith('_cons') and not nm.startswith('/') and (first is None or cmd == 'mlogit' or nm.split(':')[0] == first)]
    k = len(ix)
    W0, _, _ = wald_test(est['b'], V, ix)
    Fs = (S.df - k + 1) / (S.df * k) * W0 if k else np.nan
    pv = sps.f.sf(Fs, k, S.df - k + 1) if k else np.nan
    n = int(m.sum())
    sc_ = est['scalars']
    for z in ('ll', 'chi2', 'll_0', 'r2_p', 'rmse', 'r2_a', 'p', 'rss', 'mss'):
        sc_.pop(z, None)
    sc_.update(N=n, N_pop=S.W.sum(), N_psu=S.C, N_strata=S.H, df_r=S.df, F=Fs, df_m=k, p=pv)
    est['macros'].update(prefix='svy', vcetype='Linearized')
    ns, Ns = int(em.sum()), float(S.w[em].sum())
    title = {'regress': 'Linear regression', 'logit': 'Logistic regression', 'logistic': 'Logistic regression', 'probit': 'Probit regression', 'poisson': 'Poisson regression', 'ologit': 'Ordered logistic regression',
             'oprobit': 'Ordered probit regression', 'mlogit': 'Multinomial logistic regression', 'ivregress': 'Instrumental-variables regression'}.get(cmd, f'{cmd} regression')
    ef = cmd == 'logistic' or p.opts.has('or') or p.opts.has('irr') or p.opts.has('eform') or p.opts.has('rrr')

    def replay(ip_):
        ex = [(f'F({k}, {S.df - k + 1})', f'{Fs:.2f}'), ('Prob > F', f'{pv:.4f}')] + ([('R-squared', f'{sc_["r2"]:.4f}')] if cmd == 'regress' else [])
        _hdr(ip_, S, title, n, S.W.sum(), ex, (ns, Ns) if hs else None)
        ax = [(q, est['b'][j], math.sqrt(V[j, j]), False, None, None) for j, q in enumerate(nms) if q.startswith('/')]
        if any(':' in q for q in nms):
            from .lang import show_eqs
            show_eqs(ip_, est, robust='Linearized')
        else:
            from .models import _eform_head
            lab = {'logit': 'Odds ratio', 'logistic': 'Odds ratio', 'poisson': 'IRR'}.get(cmd, 'exp(b)')
            coef_table(ip_, est, 't', robust='Linearized', aux=[ax] if ax else None, eform=ef, colhead=_eform_head(lab, True) if ef else None)
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


def _lin_scores(ip, est, S, em):
    """Scores and bread of (IV) linear regression, in the metric b = A X̂'Wy."""
    from .estim import depvar_values
    d = ip.data
    if est['cmd'] != 'regress':
        return None
    y = depvar_values(ip, d, est['depvar'])[1][em]
    cols, _ = build_design(ip, d, est['rhs_tokens'], em)
    X, _, info = assemble(cols, em, cons='_cons' in est['names'])
    act = detect_omitted(X, info, cons='_cons' in est['names'])
    X = X[:, act]
    w = S.w[em]
    A = np.linalg.inv(X.T @ (X * w[:, None]))
    e = y - X @ np.array([est['b'][j] for j in act])
    est['bread'] = (A, None)
    return X * (w * e)[:, None], act


# ================================================================ multiple imputation
def _mi(ip):
    s = getattr(ip.data, 'mi', None)
    if not s:
        raise StataError('data not mi set', 119)
    return s


def _tv(x):
    return ~np.isnan(x)


@command('mi')
def cmd_mi(ip, cmd, rest, by):
    q = re.match(r'^(\w+)\s*(.*)$', rest.strip(), re.S)
    if not q:
        raise StataError('mi subcommand required', 198)
    sub, body = q.group(1), q.group(2)
    d = ip.data
    if sub == 'set':
        st = body.split()[0] if body.split() else 'mlong'
        if not any(st.startswith(q) for q in ('w', 'ml', 'fl')):
            raise StataError(f'mi set {st}: styles wide, mlong and flong are accepted (flongsep is not)', 198)
        d.mi = {'style': st, 'M': 0, 'imp': [], 'pas': [], 'reg': [], 'draws': []}
        return
    if sub == 'unset':
        d.mi = None
        return
    if sub in ('query', 'describe', 'des', 'd'):
        s = _mi(ip)
        ip.txt(f'\nStyle: {s["style"]}\nImputations: M = {s["M"]}\nImputed: {" ".join(s["imp"]) or "(none)"}\nRegular: {" ".join(s["reg"]) or "(none)"}\n')
        for v in s['imp']:
            ip.txt(f'  {v}: {int(np.isnan(d.cols[v]).sum())} missing in m=0\n')
        return
    if sub in ('register', 'reg'):
        k, vs = body.split(None, 1)
        s = _mi(ip)
        key = {'i': 'imp', 'p': 'pas', 'r': 'reg'}[k[0]]
        vs = d.expand_varlist(vs.split())
        s[key] += [v for v in vs if v not in s[key]]
        if key == 'imp':
            ip.txt(f'({int(np.isnan(np.column_stack([d.cols[v] for v in vs])).any(1).sum())} m=0 obs now marked as incomplete)\n')
        return
    if sub in ('impute', 'imp'):
        return _mi_impute(ip, body)
    if sub in ('estimate', 'est'):
        return _mi_estimate(ip, body)
    if sub in ('xeq',):
        nl, c = body.split(':', 1)
        for j in (parse_numlist(nl) if nl.strip() else range(_mi(ip)['M'] + 1)):
            ip.txt(f'\nm={int(j)} data:\n-> {c.strip()}\n')
            _with(ip, int(j), lambda: ip.dispatch(c.strip()))
        return
    if sub == 'extract':
        s = _mi(ip)
        j = int(body.split(',')[0])
        _fill(d, s, j)
        d.mi = None
        return
    if sub in ('passive', 'pas'):
        c = body.split(':', 1)[1].strip()
        m = re.match(r'^(?:egen|gen\w*)\s+(?:(?:byte|int|long|float|double)\s+)?(\w+)', c)
        s = _mi(ip)
        nm = m.group(1)
        draws = []
        for j in range(1, s['M'] + 1):
            def f():
                ip.quiet += 1
                try:
                    ip.dispatch(c)
                finally:
                    ip.quiet -= 1
                draws.append(ip.data.cols[nm].copy())
            _with(ip, j, f)
        ip.dispatch(c)
        s = _mi(ip)
        s['pas'].append(nm)
        for a, v in zip(s['draws'], draws):
            a[nm] = v
        return
    if sub in ('svyset', 'xtset', 'tsset', 'stset'):
        return ip.dispatch(f'{sub} {body}')
    if sub == 'misstable':
        return ip.dispatch(f'misstable {body}')
    raise StataError(f'mi {sub} is not supported in EconStat', 199)


def _fill(d, s, j):
    if j:
        for v, x in s['draws'][j - 1].items():
            d.cols[v] = x.copy()


def _with(ip, j, f):
    old = ip.data
    ip.data = old.copy()
    ip.data.mi, ip.data.svy = None, getattr(old, 'svy', None)
    _fill(ip.data, _get(old), j)
    try:
        return f()
    finally:
        ip.data = old


def _get(d):
    return d.mi


def _draw_model(ip, kind, y, X, Xm, w, knn=5):
    """One proper draw of the missing values given the predictors."""
    rng = ip.mt
    from scipy.special import ndtri, expit
    z = lambda k: ndtri(np.clip(rng.random(k), 1e-300, 1 - 1e-16))
    n, k = X.shape
    sw = np.sqrt(w)
    if kind in ('regress', 'pmm', 'truncreg', 'intreg'):
        A = np.linalg.pinv(X.T @ (X * w[:, None]))
        b = A @ X.T @ (w * y)
        e = (y - X @ b) * sw
        df = max(n - k, 1)
        s2 = (e @ e) / sps.chi2.ppf(min(max(rng.random(1)[0], 1e-12), 1 - 1e-12), df)
        bs = b + np.linalg.cholesky(A * s2 + 1e-14 * np.eye(k) * np.trace(A * s2) / k) @ z(k)
        if kind == 'regress':
            return Xm @ bs + math.sqrt(s2) * z(len(Xm))
        f0, f1 = X @ b, Xm @ bs
        u = rng.random(len(Xm))
        out = np.empty(len(Xm))
        for i, v in enumerate(f1):
            c = np.argpartition(np.abs(f0 - v), min(knn, n) - 1)[:knn]
            out[i] = y[c[int(u[i] * len(c))]]
        return out
    if kind == 'logit':
        from .treat import _logit_b
        lv = np.unique(y)
        b = _logit_b(X, (y == lv[-1]).astype(float), w)
        p = expit(X @ b)
        V = np.linalg.pinv(X.T @ (X * (w * p * (1 - p))[:, None]))
        bs = b + np.linalg.cholesky(V + 1e-12 * np.eye(k) * np.trace(V) / k) @ z(k)
        return np.where(rng.random(len(Xm)) < expit(Xm @ bs), lv[-1], lv[0])
    if kind == 'poisson':
        from .treat import _pois_b
        b = _pois_b(X, y, w)
        V = np.linalg.pinv(X.T @ (X * (w * np.exp(X @ b))[:, None]))
        bs = b + np.linalg.cholesky(V + 1e-12 * np.eye(k) * np.trace(V) / k) @ z(k)
        return sps.poisson.ppf(rng.random(len(Xm)), np.exp(Xm @ bs))
    if kind in ('mlogit', 'ologit'):
        # sequential one-vs-rest logits normalised to probabilities (ordered: cumulative logits)
        lv = np.unique(y)
        P = []
        from .treat import _logit_b
        for q in (lv if kind == 'mlogit' else lv[:-1]):
            t = (y == q) if kind == 'mlogit' else (y <= q)
            b = _logit_b(X, t.astype(float), w)
            p = expit(X @ b)
            V = np.linalg.pinv(X.T @ (X * (w * p * (1 - p))[:, None]))
            P.append(expit(Xm @ (b + np.linalg.cholesky(V + 1e-12 * np.eye(k) * np.trace(V) / k) @ z(k))))
        P = np.column_stack(P)
        C = np.cumsum(P, 1) / P.sum(1, keepdims=True) if kind == 'mlogit' else np.column_stack([np.maximum.accumulate(P, 1), np.ones(len(Xm))])
        return lv[np.minimum((rng.random(len(Xm))[:, None] > C).sum(1), len(lv) - 1)]
    raise StataError(f'imputation method {kind} not supported', 198)


def _mi_impute(ip, body):
    d = ip.data
    s = _mi(ip)
    meth, tail = body.split(None, 1)
    M_ = {'reg': 'regress', 'regress': 'regress', 'pmm': 'pmm', 'logit': 'logit', 'ologit': 'ologit', 'mlogit': 'mlogit', 'poisson': 'poisson', 'chained': 'chained', 'mvn': 'mvn', 'monotone': 'chained'}.get(meth)
    if M_ is None:
        raise StataError(f'mi impute {meth} is not supported; available: regress pmm logit ologit mlogit poisson chained mvn', 198)
    p = parse_command(tail)
    left, _, right = p.body.partition('=')
    o = p.opts
    if o.get('rseed'):
        ip.dispatch(f'set seed {o.get("rseed")}')
    add = int(float(o.get('add') or 0))
    if not add and not (o.has('replace') and s['M']):
        raise StataError('one of add() or replace is required', 198)
    eqs = []
    if M_ in ('chained', 'mvn'):
        if M_ == 'mvn':
            eqs = [(v, 'regress', 5) for v in d.expand_varlist(left.split())]
        else:
            for a, b in re.findall(r'\(([^()]*(?:\([^()]*\))?[^()]*)\)\s*([^()]*)', left):
                k = re.search(r'knn\((\d+)\)', a)
                nm = a.split(',')[0].split()[0]
                nm = {'reg': 'regress'}.get(nm, nm)
                eqs += [(v, nm, int(k.group(1)) if k else 5) for v in d.expand_varlist(b.split())]
    else:
        eqs = [(d.resolve(left.strip().split()[0]), M_, int(float(o.get('knn') or 5)))]
        if not _:
            right = ' '.join(left.split()[1:])
    for v, _k, _n in eqs:
        if v not in s['imp']:
            raise StataError(f'variable {v} not registered as imputed', 198)
    base = ip.mark(p)
    cols, ok = build_design(ip, d, split_top(right), base)
    if (base & ~ok).any():
        raise StataError('missing values in the independent variables of the imputation model', 459)
    Z0, _a, _b = assemble(cols, base, cons=True)
    idx = np.flatnonzero(base)
    w = np.ones(len(idx))
    miss = {v: np.isnan(d.cols[v][idx]) for v, *_r in eqs}
    eqs.sort(key=lambda q: miss[q[0]].sum())
    burn = int(float(o.get('burnin') or (100 if M_ == 'mvn' else 10))) if len(eqs) > 1 else 0
    burn = min(burn, 50) if M_ == 'mvn' else burn
    if not add:
        add, s['M'], s['draws'] = s['M'], 0, [{} for _z in range(s['M'])]
        keep = s['draws']
        s['draws'] = []
    else:
        keep = None

    def one(j, cur, Xo):
        v, kd, kn = j
        ms = miss[v]
        A = np.column_stack([Z0] + [cur[u] if ek in ('regress', 'pmm', 'poisson') else np.column_stack([(cur[u] == l).astype(float) for l in np.unique(cur[u])[1:]]) for u, ek, _q in eqs if u != v and Xo(u)])
        if ms.any():
            cur[v][ms] = _draw_model(ip, kd, cur[v][~ms], A[~ms], A[ms], w[~ms], kn)
    cur = {v: d.cols[v][idx].copy() for v, *_r in eqs}
    done = []
    for e in eqs:                                            # monotone start
        one(e, cur, lambda u: u in done)
        done.append(e[0])
    for m in range(add):
        for _it in range(burn if m == 0 or M_ != 'mvn' else 10):
            for e in eqs:
                one(e, cur, lambda u: True)
        if len(eqs) == 1:
            one(eqs[0], cur, lambda u: False)
        D = {}
        for v, *_r in eqs:
            x = d.cols[v].copy()
            x[idx] = cur[v]
            D[v] = x
        s['draws'].append({**(keep[m] if keep else {}), **D})
    s['M'] += add
    ttl = {'chained': 'Multivariate imputation', 'mvn': 'Multivariate imputation', 'pmm': 'Univariate imputation', 'regress': 'Univariate imputation'}.get(M_, 'Univariate imputation')
    ip.txt(f'\n{ttl:<44}Imputations = {s["M"]:>8}\n{"Chained equations (MVN approximated by linear chained equations)" if M_ == "mvn" else ("Chained equations" if M_ == "chained" else M_):<44}{"added":>11} = {add:>8}\n\n' + '-' * 19 + '+' + '-' * 46 + f'\n{"":>19}|{"Observations per m":^46}\n{"Variable":>18} |   Complete   Incomplete   Imputed |     Total\n' + '-' * 19 + '+' + '-' * 46 + '\n')
    for v, kd, _n in eqs:
        k = int(miss[v].sum())
        ip.txt(f'{abbrev(v):>18} |')
        ip.res(f'{len(idx) - k:>11}{k:>13}{k - int(np.isnan(cur[v]).sum()):>10} |{len(idx):>10}\n')
    ip.txt('-' * 19 + '+' + '-' * 46 + '\n')
    ip.set_r(scalars={'M': s['M'], 'M_add': add})


def _mi_estimate(ip, body):
    m = re.match(r'^(?:,(.*?))?:\s*(.*)$', body if body.startswith((',', ':')) else ':' + body, re.S)
    o = Options(m.group(1) or '')
    line = m.group(2).strip()
    s = _mi(ip)
    if s['M'] < 2:
        raise StataError('insufficient number of imputations; at least 2 are required', 2000)
    nl = parse_numlist(o.get('nimputations', 2)) if o.get('nimputations', 2) else None
    M = int(nl[0]) if nl else s['M']
    B, U, ests = [], [], []
    for j in range(1, M + 1):
        def f():
            ip.quiet += 1
            try:
                ip.dispatch(line)
            finally:
                ip.quiet -= 1
            return ip.est
        e = _with(ip, j, f)
        B.append(np.array(e['b']))
        U.append(np.array(e['V']))
        ests.append(e)
    if len({len(b) for b in B}) > 1 or any(e['names'] != ests[0]['names'] for e in ests):
        raise StataError('estimation sample or omitted terms vary across imputations', 459)
    B, U = np.array(B), np.array(U)
    q = B.mean(0)
    Ub = U.mean(0)
    Bm = np.cov(B.T).reshape(len(q), len(q))
    T = Ub + (1 + 1 / M) * Bm
    e0 = ests[0]
    dfc = e0.get('df_r')
    with np.errstate(all='ignore'):
        r = (1 + 1 / M) * np.diag(Bm) / np.diag(Ub)
        nu = (M - 1) * (1 + 1 / r) ** 2
        g = (1 + 1 / M) * np.diag(Bm) / np.diag(T)
        if dfc:
            nob = dfc * (dfc + 1) * (1 - g) / (dfc + 3)
            nu = np.where(np.isfinite(nu), 1 / (1 / nu + 1 / nob), nob)
        lam = (r + 2 / (nu + 3)) / (r + 1)
    names = e0['names']
    act = [j for j in range(len(q)) if Ub[j, j] > 0]
    est = posted(names, q, T, e0['sample'], N=e0['scalars'].get('N'), cmd='mi estimate', depvar=e0.get('depvar') or '')
    est['colinfo'] = e0.get('colinfo') or est['colinfo']
    kx = [j for j in act if not names[j].endswith('_cons') and not names[j].startswith('/')]
    k = len(kx)
    Fm = df2 = rm = np.nan
    if k:
        Ui = np.linalg.inv(Ub[np.ix_(kx, kx)])
        rm = (1 + 1 / M) * np.trace(Bm[np.ix_(kx, kx)] @ Ui) / k
        Fm = q[kx] @ Ui @ q[kx] / (k * (1 + rm))
        t = k * (M - 1)
        df2 = 4 + (t - 4) * (1 + (1 - 2 / t) / rm) ** 2 if t > 4 else t * (1 + 1 / k) * (1 + 1 / rm) ** 2 / 2
        if dfc:                                              # Reiter (2007) small-sample correction
            a = rm * t / max(t - 2, 1e-9)
            v0 = dfc * (dfc + 1) / (dfc + 3)
            if t > 4:
                z = 1 / (v0 - 4 * (1 + a)) + 1 / (t - 4) * ((a ** 2 * (v0 - 2 * (1 + a))) / ((1 + a) ** 2 * (v0 - 4 * (1 + a))))
                z += 1 / (t - 4) * ((8 * a ** 2 * (v0 - 2 * (1 + a))) / ((1 + a) * (v0 - 4 * (1 + a)) ** 2) + 4 * a ** 2 / ((1 + a) * (v0 - 4 * (1 + a))))
                z += 1 / (t - 4) * (4 * a ** 2 / ((v0 - 4 * (1 + a)) * (v0 - 2 * (1 + a))) + 16 * a ** 2 * (v0 - 2 * (1 + a)) / (v0 - 4 * (1 + a)) ** 3)
                z += 1 / (t - 4) * (8 * a ** 2 / (v0 - 4 * (1 + a)) ** 2)
                df2 = 4 + 1 / z
    est['scalars'].update(M=M, F=Fm, df_m=k, rvi=rm, fmi_max=np.nanmax(lam[act]))
    est['scalars'].pop('df_r', None)
    est['matrices'] = {'df_mi': E.Matrix(nu.reshape(1, -1), ['r1'], names), 'fmi_mi': E.Matrix(lam.reshape(1, -1), ['r1'], names), 'B_mi': E.Matrix(Bm, names, names), 'W_mi': E.Matrix(Ub, names, names)}
    est['df_mi'] = nu
    cn = e0['macros'].get('title') or e0['cmd']

    def replay(ip_):
        t = sps.t.ppf(.5 + ip_.level / 200, nu)
        R = lambda a, b, c: ip_.txt(f'{a:<48}{b:<16}= {c:>12}\n')
        ip_.txt('\n')
        R('Multiple-imputation estimates', 'Imputations', M)
        R(cn, 'Number of obs', comma_int(int(e0['scalars'].get('N') or 0)))
        R('', 'Average RVI', f'{rm:.4f}')
        R('', 'Largest FMI', f'{np.nanmax(lam[act]):.4f}')
        if dfc:
            R('', 'Complete DF', comma_int(int(dfc)))
        R(f'DF adjustment: {"Small sample" if dfc else "Large sample"}', 'DF:     min', f'{np.nanmin(nu[act]):,.2f}')
        R('', '        max', f'{np.nanmax(nu[act]):,.2f}')
        R('Model F test:       Equal FMI', f'F({k}, {df2:,.1f})', f'{Fm:.2f}')
        R('', 'Prob > F', f'{sps.f.sf(Fm, k, df2):.4f}')
        ip_.txt('\n')
        tl = (e0.get('depvar') or '')[:12]
        ip_.txt('-' * 78 + f'\n{tl:>12} | Coefficient  Std. err.      t    P>|t|     [{ip_.level:g}% conf. interval]\n' + '-' * 13 + '+' + '-' * 64 + '\n')
        last = None
        ef = o.has('or') or o.has('irr') or o.has('eform')
        for j, nm in enumerate(names):
            eq, _s, v = nm.rpartition(':')
            if eq and eq != last:
                ip_.txt((('-' * 13 + '+' + '-' * 64 + '\n') if last else '') + f'{abbrev(eq):<12} |\n')
                last = eq
            ip_.txt(f'{abbrev(v):>12} |')
            if Ub[j, j] <= 0:
                ip_.txt('          0  (omitted)\n')
                continue
            c, se = q[j], math.sqrt(T[j, j])
            lo, hi = c - t[j] * se, c + t[j] * se
            z = c / se
            pv = 2 * sps.t.sf(abs(z), nu[j])
            if ef:
                c, se, lo, hi = math.exp(c), math.exp(c) * se, math.exp(lo), math.exp(hi)
            ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(se, 9):>11}{z:>9.2f}{pv:>8.3f}{g_fmt(lo, 9):>13}{g_fmt(hi, 9):>12}\n')
        ip_.txt('-' * 78 + '\n')
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


_ = (right_lines, sandwich, _tv)
