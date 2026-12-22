"""Generic maximum likelihood with linear-index equations, and the Model object used by predict and margins."""
import math

import numpy as np
from scipy import stats as sps
from scipy import special as spc

from . import expr as E
from .design import coef_table, right_lines, build_design, Col
from .errors import StataError
from .estim import (assemble, detect_omitted, parse_vce, cluster_ids, cluster_mask, sandwich, wald_test, get_weights,
                    depvar_values, VCETYPE)
from .fmt import g_fmt, comma_int, abbrev
from .interp import canon_coef
from .syntax import split_top, parse_command


def num_hess(f, x, h=1e-4):
    """Hessian of a scalar function by central differences."""
    x = np.asarray(x, float)
    k = len(x)
    s = h * np.maximum(1.0, np.abs(x))
    H = np.zeros((k, k))
    f0 = f(x)
    for i in range(k):
        for j in range(i, k):
            ei, ej = np.eye(k)[i] * s[i], np.eye(k)[j] * s[j]
            if i == j:
                H[i, i] = (-f(x + 2 * ei) + 16 * f(x + ei) - 30 * f0 + 16 * f(x - ei) - f(x - 2 * ei)) / (12 * s[i] ** 2)
            else:
                H[i, j] = H[j, i] = (f(x + ei + ej) - f(x + ei - ej) - f(x - ei + ej) + f(x - ei - ej)) / (4 * s[i] * s[j])
    return H


def maximize(fun, th0, maxit=300, what='log likelihood'):
    """Newton-Raphson with a modified Hessian; fun(th) -> (ll, g, H). Returns th, ll, H, path."""
    th = np.array(th0, float)
    ll, g, H = fun(th)
    if not np.isfinite(ll):
        raise StataError('initial values not feasible', 1400)
    lls = [ll]
    k = len(th)
    for _ in range(maxit):
        d = np.sqrt(np.maximum(np.abs(np.diag(H)), 1e-12))
        Hs = H / np.outer(d, d)
        w, U = np.linalg.eigh((Hs + Hs.T) / 2) if np.all(np.isfinite(Hs)) else (np.full(k, -1.0), np.eye(k))
        neg = np.where(w < -1e-9, w, -np.maximum(np.abs(w), 1e-3))
        step = -(U @ ((U.T @ (g / d)) / neg)) / d
        crit = abs(float(g @ step))
        s, ok = 1.0, False
        while s > 1e-10:
            tn = th + s * step
            lln, gn, Hn = fun(tn, ll_only=True)
            if np.isfinite(lln) and lln >= ll - 1e-10 * (1 + abs(ll)):
                ok = True
                break
            s /= 2
        if not ok:
            break
        lln, gn, Hn = fun(tn)
        dll = abs(lln - ll)
        th, ll, g, H = tn, lln, gn, Hn
        lls.append(ll)
        if dll < 1e-10 * (1 + abs(ll)) and crit < 1e-7 * (1 + abs(ll) * 1e-3):
            break
    else:
        raise StataError('convergence not achieved', 430)
    return th, ll, H, lls


class Eq:
    """One linear index: name, variables, constant, offset."""

    def __init__(self, name, toks, cons=True, offset=None):
        self.name, self.toks, self.cons, self.offset = name, list(toks), cons, offset
        self.scale = 1.0


class Aux:
    """An ancillary parameter; `show` = list of (label, f, fprime, show_z) printed instead of the raw row."""

    def __init__(self, name, init=0.0, show=None, scale=1.0):
        self.name, self.init, self.show, self.scale = name, init, show, scale


def _deriv(llf, etas, scales, need_h=True):
    """Per-observation derivatives of the log likelihood with respect to each index (finite differences)."""
    J = len(etas)
    h1 = [1e-3 * s for s in scales]

    def f(sh):
        ee = [e + sh.get(j, 0.0) for j, e in enumerate(etas)]
        with np.errstate(all='ignore'):
            return llf(ee)
    base = f({})
    G, Hh = [], {}
    for j in range(J):
        h = h1[j]
        p1, m1, p2, m2 = f({j: h}), f({j: -h}), f({j: 2 * h}), f({j: -2 * h})
        G.append((8 * (p1 - m1) - (p2 - m2)) / (12 * h))
        if need_h:
            Hh[j, j] = (-p2 + 16 * p1 - 30 * base + 16 * m1 - m2) / (12 * h * h)
    if need_h:
        for j in range(J):
            for k in range(j + 1, J):
                def cr(m):
                    a, b = m * h1[j], m * h1[k]
                    return (f({j: a, k: b}) - f({j: a, k: -b}) - f({j: -a, k: b}) + f({j: -a, k: -b})) / (4 * a * b)
                Hh[j, k] = (4 * cr(1) - cr(2)) / 3
    return base, G, Hh


class Fitted:
    pass


def fit_indices(llf, Xs, offs, scales, th0, w=None):
    """Maximise sum_i w_i ll_i(eta_1, ..., eta_J), eta_j = X_j b_j + off_j."""
    J = len(Xs)
    ks = [X.shape[1] for X in Xs]
    cut = np.cumsum([0] + ks)
    ww = 1.0 if w is None else w

    def etas(th):
        return [Xs[j] @ th[cut[j]:cut[j + 1]] + offs[j] for j in range(J)]

    def fun(th, ll_only=False):
        if ll_only:
            with np.errstate(all='ignore'):
                v = llf(etas(th))
            return float(np.sum(ww * v)), None, None
        base, G, Hh = _deriv(llf, etas(th), scales)
        g = np.concatenate([Xs[j].T @ (ww * G[j]) for j in range(J)])
        H = np.zeros((cut[-1], cut[-1]))
        for (j, k), h in Hh.items():
            B = Xs[j].T @ (Xs[k] * (ww * h)[:, None])
            H[cut[j]:cut[j + 1], cut[k]:cut[k + 1]] = B
            H[cut[k]:cut[k + 1], cut[j]:cut[j + 1]] = B.T
        return float(np.sum(ww * base)), g, H
    th, ll, H, lls = maximize(fun, th0)
    _, G, _ = _deriv(llf, etas(th), scales, need_h=False)
    S = np.column_stack([Xs[j] * G[j][:, None] for j in range(J)])
    return th, ll, H, lls, S, etas(th)


def ml_estimate(ip, p, cmd, title, depvars, eqs, auxs, make_ll, resp, default, start=None, null='LR', extra_mask=None,
                check=None, eform=None, eform_note=None, sub=None, header=None, footer=None, stat_label=None, mv=None, scale_y=False,
                deplabel=None, quiet=False, nullfun=None, dvs_optional=()):
    """Estimate, store and print a multi-index ML model.

    make_ll(ys, mask, ctx) -> function(etas) giving the log likelihood of each observation (etas = equations then ancillary).
    resp: {kind: (function(etas, ctx, arg), label)} used by predict and margins.
    """
    d = ip.data
    mask = ip.mark(p, d)
    if ip.bymark:
        mask &= d.cols[ip.bymark] == 1
    if extra_mask is not None:
        mask &= extra_mask
    ys, ynames = [], []
    for k, v in enumerate(depvars):
        nm, y = depvar_values(ip, d, v)
        ys.append(y)
        ynames.append(nm)
        if k not in dvs_optional:
            mask &= ~np.isnan(y)
    w, wt = get_weights(ip, p, d)
    if w is not None:
        if wt == 'aweight':
            raise StataError('aweights not allowed', 101)
        mask &= ~np.isnan(w) & (w > 0)
    vce, clv = parse_vce(p.opts, ('opg',), multi=True)
    if wt == 'pweight' and vce == 'ols':
        vce = 'robust'
    if clv:
        mask = cluster_mask(d, clv, mask)
    offs_full = []
    for q in eqs:
        o = None
        if q.offset is not None:
            o = q.offset
            mask &= ~np.isnan(o)
        offs_full.append(o)
        _, m2 = build_design(ip, d, q.toks, mask if not getattr(q, 'sel_mask', None) is not None else mask)
        if getattr(q, 'only', None) is None:
            mask = m2
    if check:
        mask = check(ys, mask)
    if not mask.any():
        raise StataError('no observations', 2000)
    n = int(mask.sum())
    ctx = Fitted()
    ctx.ip, ctx.d, ctx.mask, ctx.p, ctx.ynames = ip, d, mask, p, ynames
    ym = [y[mask] for y in ys]
    Xs, offs, scales, infos, actives, levels_ = [], [], [], [], [], []
    for q, o in zip(eqs, offs_full):
        only = getattr(q, 'only', None)
        mm = mask if only is None else mask & only
        cols, _ = build_design(ip, d, q.toks, mm)
        if only is not None:
            for c in cols:
                c.values = np.where(mm, c.values, 0.0)
        Xall, names, info = assemble(cols, mask, cons=q.cons)
        act = detect_omitted(Xall[mm[mask]] if only is not None else Xall, info, cons=q.cons)
        Xs.append(Xall[:, act])
        offs.append(o[mask] if o is not None else 0.0)
        scales.append(q.scale if not callable(q.scale) else q.scale(ym))
        infos.append(info)
        actives.append(act)
        lv = {}
        from .syntax import parse_terms
        for t in parse_terms(q.toks):
            for c in t:
                if c.kind == 'i':
                    v = d.resolve(c.var)
                    x = d.cols[v][mm]
                    lv[v] = sorted(np.unique(x[~np.isnan(x)]).tolist())
        levels_.append(lv)
    for a in auxs:
        Xs.append(np.ones((n, 1)))
        offs.append(0.0)
        scales.append(a.scale)
    ctx.w = w[mask] if w is not None else None
    llf = make_ll(ym, mask, ctx)
    if start is not None:
        th0 = start(ym, Xs, ctx)
    else:
        th0 = np.concatenate([np.zeros(X.shape[1]) for X in Xs[:len(eqs)]] + [[a.init] for a in auxs])
    N = int(round(ctx.w.sum())) if wt == 'fweight' else n
    try:
        th, ll, H, lls, S, et = fit_indices(llf, Xs, offs, scales, th0, ctx.w)
    except np.linalg.LinAlgError:
        raise StataError('convergence not achieved', 430)
    dd = np.sqrt(np.maximum(np.abs(np.diag(H)), 1e-300))
    Vinv = np.linalg.pinv(-H / np.outer(dd, dd), rcond=1e-13) / np.outer(dd, dd)
    G = None
    Sw = S if ctx.w is None else S * ctx.w[:, None]
    cname = ''
    if vce == 'cluster':
        gid, cname = cluster_ids(d, clv, mask)
        G = int(gid.max()) + 1
        V0 = sandwich(None, Sw, Vinv, gid) * G / (G - 1)
    elif vce == 'robust':
        if wt == 'fweight':
            V0 = sandwich(None, S * np.sqrt(ctx.w)[:, None], Vinv) * N / (N - 1)
        else:
            V0 = sandwich(None, Sw, Vinv) * n / (n - 1)
    elif vce == 'opg':
        V0 = np.linalg.pinv(S.T @ Sw)
    else:
        V0 = Vinv
    multi = len(eqs) > 1
    # full vectors with omitted and base levels
    names, info_all, pos, eqpos = [], [], [], []
    for q, info, act in zip(eqs, infos, actives):
        st = len(names)
        for j, c in enumerate(info):
            nm = f'{q.name}:{c.name}' if multi else c.name
            nc = Col(name=nm, values=None, term=c.term, group=c.group, level=c.level, kind=c.kind, vars=c.vars)
            nc.base, nc.omitted, nc.compact, nc.tsvar, nc.tschain = c.base, c.omitted, c.compact, c.tsvar, c.tschain
            names.append(nm)
            info_all.append(nc)
        pos += [st + j for j in act]
        eqpos.append((st, len(names), [c.name for c in info]))
    auxpos = []
    for a in auxs:
        auxpos.append(len(names))
        pos.append(len(names))
        names.append('/' + a.name)
        info_all.append(Col(name='/' + a.name, values=None, term=-1, group='', level='', kind='aux', vars=[]))
    b = np.zeros(len(names))
    V = np.zeros((len(names), len(names)))
    b[pos] = th
    V[np.ix_(pos, pos)] = V0
    neq = {'LR': 1, 'wald': 1, 'wald_all': len(eqs), 'LR_all': len(eqs)}.get(null, 1)
    slopes = [st + j for (st, _, _), info, act in list(zip(eqpos, infos, actives))[:neq] for j in act if info[j].kind != 'cons']
    k = len(slopes)
    ll0 = np.nan
    has_c = all(q.cons for q in eqs[:neq])
    if null.startswith('LR') and vce == 'ols' and k and has_c or (null.startswith('LR') and has_c):
        if k == 0:
            ll0 = ll
        else:
            try:
                if nullfun:
                    ll0 = nullfun(ym, ctx)
                else:
                    X0 = [np.ones((n, 1)) if j < neq else X for j, X in enumerate(Xs)]
                    t0 = start(ym, X0, ctx) if start is not None else np.concatenate(
                        [np.zeros(X.shape[1]) for X in X0[:len(eqs)]] + [[a.init] for a in auxs])
                    ll0 = fit_indices(llf, X0, offs, scales, t0, ctx.w)[1]
            except (StataError, np.linalg.LinAlgError):
                ll0 = np.nan
    if null.startswith('LR') and vce == 'ols' and ll0 == ll0:
        chi2 = 2 * (ll - ll0)
        pv = sps.chi2.sf(chi2, k) if k else np.nan
        lab = f'LR chi2({k})'
    else:
        chi2, k, pv = wald_test(b, V, slopes)
        lab = f'Wald chi2({k})'
    r2p = 1 - ll / ll0 if ll0 == ll0 and ll0 != 0 else np.nan
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info_all, 'df_r': None, 'depvar': ynames[0], 'depvars': ynames, 'sample': mask,
           'cmd': cmd, 'stat': 'z', 'vce': vce, 'k_eq': len(eqs),
           'scalars': {'N': N, 'll': ll, 'll_0': ll0, 'chi2': chi2, 'r2_p': r2p, 'df_m': k, 'p': pv, 'k': len(th), 'rank': len(th),
                       'k_eq': len(eqs) + len(auxs), 'converged': 1, 'ic': len(lls) - 1},
           'macros': {'cmd': cmd, 'depvar': ' '.join(ynames), 'title': title, 'vce': vce, 'clustvar': cname,
                      'vcetype': 'Robust' if vce in ('robust', 'cluster') else ('OPG' if vce == 'opg' else ''),
                      'chi2type': lab.split()[0], 'wtype': wt or '', 'wexp': f'= {p.weight[1]}' if p.weight else ''}}
    if G:
        est['scalars']['N_clust'] = G
    est['mdl'] = Mdl([(q.toks, q.cons, q.offset, st, en, nm, lv) for q, (st, en, nm), lv in zip(eqs, eqpos, levels_)],
                     auxpos, resp, default, ctx)
    est['rhs_tokens'] = eqs[0].toks
    est['levels'] = {k_: v for lv in levels_ for k_, v in lv.items()}
    est['scores'] = (Sw, pos)
    est['llf'] = (llf, et)
    est['bread'] = (Vinv, pos)
    ctx.et, ctx.est, ctx.ys, ctx.ll = et, est, ym, ll
    pseudo = vce in ('robust', 'cluster') or wt == 'pweight'
    word = 'Log pseudolikelihood' if pseudo else 'Log likelihood'
    zc = sps.norm.ppf(0.5 + ip.level / 200)
    rob = est['macros']['vcetype'] or None

    def aux_rows():
        groups = []
        raw, tr = [], []
        for a, i in zip(auxs, auxpos):
            v, s = b[i], math.sqrt(max(V[i, i], 0))
            shows = a.show if a.show is not None else [('/' + a.name, None, None, True)]
            for lb, f, fp, sz in shows:
                if f is None:
                    raw.append((lb, v, s, sz, None, None))
                else:
                    lo, hi = sorted((f(v - zc * s), f(v + zc * s))) if sz != 'sym' else (f(v) - zc * abs(fp(v)) * s, f(v) + zc * abs(fp(v)) * s)
                    tr.append((lb, f(v), abs(fp(v)) * s, sz, lo, hi))
        for g in (raw, tr):
            if g:
                groups.append(g)
        return groups or None

    def replay(ip_, first=False):
        ef = eform is not None and (p.opts.has(eform[0]) if eform[0] else True)
        if first and not (p.opts.has('nolog') or ip_.quiet):
            ip_.txt('\n')
            for i, l in enumerate(lls):
                ip_.txt(f'Iteration {i}:  {word} = ')
                ip_.res(f'{g_fmt(l, 10)}\n')
        ip_.txt('\n')
        if not p.opts.has('noheader'):
            right = [('Number of obs', comma_int(N))] + (header(ctx) if header else []) + [
                (lab, f'{chi2:.2f}' if chi2 == chi2 else '.'), ('Prob > chi2', f'{pv:.4f}' if pv == pv else '.')]
            if null.startswith('LR') and cmd not in ('cloglog', 'intreg'):
                right.append(('Pseudo R2', f'{r2p:.4f}' if r2p == r2p else '.'))
            left = [title] + ([sub] if sub else [])
            left += [''] * (len(right) - len(left) - 1) + [f'{word} = {g_fmt(ll, 10)}']
            right_lines(ip_, left, right)
            ip_.txt('\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {cname})":>78}\n')
        from .lang import show_eqs
        e2 = dict(est)
        keep = [i for i, nm in enumerate(names) if not nm.startswith('/')]
        e2.update(names=[names[i] for i in keep], b=b[keep], V=V[np.ix_(keep, keep)], colinfo=[info_all[i] for i in keep])
        if deplabel is not None:
            e2['depvar'] = deplabel
        show_eqs(ip_, e2, eform=eform[1] if ef else None, robust=rob, aux=aux_rows())
        if ef and eform_note:
            ip_.txt(eform_note + '\n')
        if footer:
            footer(ip_, ctx)
    est['replay'] = lambda ip_: replay(ip_)
    est['predict'] = lambda ip_, kind, m_: mdl_predict(ip_, est, kind, None)
    ip.set_estimation(est)
    if not quiet:
        replay(ip, True)
    return est


# ================================================================ Model object: predictions as a function of the parameters
class Mdl:
    def __init__(self, eqs, aux, resp, default, ctx=None):
        self.eqs, self.aux, self.resp, self.default, self.ctx = eqs, aux, resp, default, ctx


def _bnames(short):
    return {canon_coef(n): j for j, n in enumerate(short)}


def design_rows(ip, est, M, ov, rows):
    """Design matrices (rows x coefficients of the equation) of every equation under overrides."""
    d = ip.data
    out = []
    for toks, cons, off, st, en, short, lv in M.eqs:
        bm = _bnames(short)
        X = np.zeros((len(rows), en - st))
        cols, mk = build_design(ip, d, toks, np.ones(d.n, dtype=bool), override=ov, levels_from=lv or None)
        for c in cols:
            j = bm.get(canon_coef(c.name))
            if j is not None:
                X[:, j] = c.values[rows]
        if cons and '_cons' in bm:
            X[:, bm['_cons']] = 1.0
        X[~mk[rows]] = np.nan
        o = 0.0 if off is None else off[rows] if len(off) == d.n else 0.0
        out.append((X, o, st, en))
    return out


def etas_at(M, DR, theta):
    et = [X @ theta[st:en] + o for X, o, st, en in DR]
    return et + [np.full(len(et[0]), theta[i]) for i in M.aux]


def get_mdl(est):
    """Model object of any estimation result (built on the fly for the older commands)."""
    if est.get('mdl') is not None:
        return est['mdl']
    if est.get('rhs_tokens') is None:
        return None
    c = est.get('cmd')
    nm = est['names']
    toks, lv = est['rhs_tokens'], est.get('levels') or {}
    main = [n for n in nm if not n.startswith('/') and ':' not in n]
    auxi = [i for i, n in enumerate(nm) if n.startswith('/')]
    cons = '_cons' in main
    off = est.get('xb_offset_var')
    one = [(toks, cons, off, 0, len(main), main, lv)]
    xb = {'xb': (lambda e, c_, a: e[0], 'Linear prediction')}
    dv = est.get('depvar', '')
    if c == 'logit':
        return Mdl(one, auxi, {**xb, 'pr': (lambda e, c_, a: spc.expit(e[0]), f'Pr({dv})')}, 'pr')
    if c == 'probit':
        return Mdl(one, auxi, {**xb, 'pr': (lambda e, c_, a: spc.ndtr(e[0]), f'Pr({dv})')}, 'pr')
    if c in ('poisson', 'nbreg', 'ppmlhdfe'):
        f = (lambda e, c_, a: np.exp(e[0]), 'Predicted number of events')
        return Mdl(one, auxi, {**xb, 'n': f, 'ir': f, 'mu': f}, 'n')
    if c == 'tobit':
        return Mdl(one, auxi, {**xb, **censored_resp()}, 'xb')
    if c in ('ologit', 'oprobit'):
        cats = est['matrices']['cat'].a.ravel()
        F = spc.expit if c == 'ologit' else spc.ndtr

        def pr(e, c_, a):
            j = outcome_no(a, cats)
            cuts = [np.full(len(e[0]), -np.inf)] + e[1:] + [np.full(len(e[0]), np.inf)]
            return F(cuts[j + 1] - e[0]) - F(cuts[j] - e[0])
        return Mdl(one, auxi, {**xb, 'pr': (pr, f'Pr({dv}==#)'), 'outcome': (pr, f'Pr({dv}==#)')}, 'pr')
    if c == 'mlogit':
        cats = est['matrices']['out'].a.ravel()
        base = int(est['scalars']['ibaseout']) - 1
        eqn = list(dict.fromkeys(n.split(':')[0] for n in nm))
        K = len(nm) // len(eqn)
        eqs = [(toks, any(n.endswith('_cons') for n in nm), None, i * K, (i + 1) * K, [n.split(':', 1)[1] for n in nm[i * K:(i + 1) * K]], lv)
               for i in range(len(eqn))]

        def prm(e, c_, a):
            j = outcome_no(a, cats)
            U = np.column_stack(e[:base] + [np.zeros(len(e[0]))] + e[base:])
            U = U - U.max(axis=1, keepdims=True)
            P = np.exp(U)
            return P[:, j] / P.sum(axis=1)
        return Mdl(eqs, [], {**xb, 'pr': (prm, f'Pr({dv}==#)'), 'outcome': (prm, f'Pr({dv}==#)')}, 'pr')
    if ':' in ''.join(nm):
        return None
    if est.get('nomargins'):
        return None
    return Mdl(one, auxi, xb, 'xb')


def outcome_no(a, cats):
    if a in (None, ''):
        return 0
    a = str(a).strip()
    if a.startswith('#'):
        return int(a[1:]) - 1
    try:
        v = float(a)
    except ValueError:
        raise StataError(f'outcome {a} not found; use its number', 303)
    j = np.flatnonzero(np.asarray(cats, float) == v)
    if not len(j):
        raise StataError(f'outcome {a} not found', 303)
    return int(j[0])


def _ab(a):
    lo, hi = (x.strip() for x in str(a).split(','))
    return (-np.inf if lo == '.' else float(lo)), (np.inf if hi == '.' else float(hi))


def censored_resp(sig=None):
    """pr(a,b), e(a,b), ystar(a,b) for a normal latent variable; the ancillary parameter is ln(sigma)."""
    sg = sig or (lambda e: np.exp(e[1]))

    def pr(e, c, a):
        lo, hi = _ab(a)
        s = sg(e)
        return spc.ndtr((hi - e[0]) / s) - spc.ndtr((lo - e[0]) / s)

    def ey(e, c, a):
        lo, hi = _ab(a)
        s = sg(e)
        A, B = (lo - e[0]) / s, (hi - e[0]) / s
        return e[0] - s * (sps.norm.pdf(B) - sps.norm.pdf(A)) / (spc.ndtr(B) - spc.ndtr(A))

    def ys(e, c, a):
        lo, hi = _ab(a)
        s = sg(e)
        p = pr(e, c, a)
        A, B = (lo - e[0]) / s, (hi - e[0]) / s
        out = p * e[0] - s * (sps.norm.pdf(B) - sps.norm.pdf(A))
        if np.isfinite(lo):
            out = out + lo * spc.ndtr(A)
        if np.isfinite(hi):
            out = out + hi * spc.ndtr(-B)
        return out
    return {'pr': (pr, 'Pr(a<y<b)'), 'e': (ey, 'E(y|a<y<b)'), 'ystar': (ys, 'E(y*|a<y<b)')}


def find_resp(M, opts):
    """Pick the prediction from option items [(name, arg)]; returns (function, argument, label, kind)."""
    kind, arg = None, None
    for n, a in opts:
        if n in ('nooffset', 'equation', 'eq'):
            if n != 'nooffset':
                arg = a
            continue
        hit = n if n in M.resp else next((k for k in M.resp if k.startswith(n) and len(n) >= 2), None)
        if hit is None:
            return None
        if kind is None or hit == 'outcome':
            kind = hit if kind is None else kind
        if a is not None:
            arg = a
    kind = kind or M.default
    f, lab = M.resp[kind]
    if arg is not None and '#)' in lab:
        lab = lab.replace('#', str(arg).lstrip('#'))
    return f, arg, lab, kind


def mdl_predict(ip, est, kind, arg):
    """Values of one prediction for every observation."""
    M = est['mdl']
    r = find_resp(M, [(kind, arg)] if kind else [])
    if r is None:
        raise StataError(f'predict option {kind} not supported after {est.get("cmd")}', 198)
    f, a, _, _ = r
    DR = design_rows(ip, est, M, None, np.arange(ip.data.n))
    with np.errstate(all='ignore'):
        return np.asarray(f(etas_at(M, DR, est['b']), M.ctx, a if a is not None else arg), float)


def simple_ml(ip, cmd, rest, title, ll1, resp, default, aux=(), extra_eq=None, init=None, null='LR', eform=None, eform_note=None,
              check=None, scale=1.0, header=None, footer=None, sub=None, nullfun=None):
    """Single-equation models: y x1 x2 [, options]. ll1(y, etas, ctx)."""
    p = parse_command(rest)
    toks = split_top(p.body)
    if not toks:
        if ip.est and ip.est.get('replay'):
            return ip.est['replay'](ip)
        raise StataError('varlist required', 100)
    off = offset_of(ip, p)
    e1 = Eq(toks[0], toks[1:], not p.opts.has('noconstant', 4), off)
    e1.scale = scale
    eqs = [e1] + (extra_eq(p) if extra_eq else [])
    return ml_estimate(ip, p, cmd, title, [toks[0]], eqs, list(aux), lambda ys, m, c: (lambda e: ll1(ys[0], e, c)), resp, default,
                       start=init, null=null, eform=eform, eform_note=eform_note, check=check, header=header, footer=footer, sub=sub,
                       nullfun=nullfun)


def offset_of(ip, p):
    d = ip.data
    ex, of = p.opts.get('exposure', 3), p.opts.get('offset', 3)
    if ex:
        x = d.cols[d.resolve(ex)].astype(float)
        with np.errstate(all='ignore'):
            return np.where(x > 0, np.log(x), np.nan)
    if of:
        return d.cols[d.resolve(of)].astype(float)
    return None


_ = (E, coef_table, abbrev, VCETYPE)
