"""Treatment effects and design-based tools: teffects ra/ipw/ipwra/aipw, ebalance, cem, bacondecomp, did_imputation,
did_multiplegt_dyn, eventstudyinteract, jwdid, drdid, boottest, psacalc, oaxaca, binscatter."""
import math
import re

import numpy as np
from scipy import stats as sps
from scipy import special as spc

from . import expr as E
from . import grp
from .design import coef_table, right_lines, build_design
from .errors import StataError
from .estim import (assemble, detect_omitted, parse_vce, cluster_ids, cluster_mask, group_sums, depvar_values, sandwich, wald_test)
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .hdfe import Absorber
from .interp import command
from .lang import posted, show_eqs
from .mlmodels import _probit_b
from .syntax import parse_command, split_top, find_top, Options, parse_numlist


# ================================================================ teffects by estimating equations
def _logit_b(X, y, w=None):
    b = np.zeros(X.shape[1])
    ww = np.ones(len(y)) if w is None else w
    for _ in range(200):
        p = spc.expit(X @ b)
        st = np.linalg.lstsq(X.T @ (X * (ww * p * (1 - p))[:, None]), X.T @ (ww * (y - p)), rcond=None)[0]
        b = b + st
        if np.max(np.abs(st)) < 1e-11:
            break
    return b


def _pois_b(X, y, w=None):
    ww = np.ones(len(y)) if w is None else w
    b = np.linalg.lstsq(X, np.log(y + 0.5), rcond=None)[0]
    for _ in range(200):
        m = np.exp(X @ b)
        st = np.linalg.lstsq(X.T @ (X * (ww * m)[:, None]), X.T @ (ww * (y - m)), rcond=None)[0]
        b = b + st
        if np.max(np.abs(st)) < 1e-11:
            break
    return b


def _npr(z):
    return sps.norm.pdf(z) / np.maximum(spc.ndtr(z), 1e-300)


OM = {'linear': (lambda e: e, lambda X, y, w: np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0], lambda y, e: y - e),
      'logit': (spc.expit, _logit_b, lambda y, e: y - spc.expit(e)),
      'poisson': (np.exp, _pois_b, lambda y, e: y - np.exp(e)),
      'probit': (spc.ndtr, lambda X, y, w: _probit_w(X, y, w), lambda y, e: np.where(y == 1, _npr(e), -_npr(-e)))}


def _probit_w(X, y, w):
    b = _probit_b(X, y == 1)
    q = np.where(y == 1, 1.0, -1.0)
    for _ in range(100):
        z = q * (X @ b)
        lam = _npr(z)
        st = np.linalg.lstsq(X.T @ (X * (w * lam * (lam + z))[:, None]), X.T @ (w * q * lam), rcond=None)[0]
        b = b + st
        if np.max(np.abs(st)) < 1e-11:
            break
    return b


def teffects_ee(ip, sub, body):
    p = parse_command(body)
    pr = split_top(p.body)
    if len(pr) != 2:
        raise StataError(f'syntax: teffects {sub} (y [x]) (treatment [z])', 198)
    d = ip.data

    def eq(t):
        t = t[1:-1]
        k = find_top(t, ',')
        o = Options(t[k + 1:]) if k >= 0 else Options('')
        return split_top(t[:k] if k >= 0 else t), o
    (yt, yo), (tt, to) = eq(pr[0]), eq(pr[1])
    om = next((m for m in ('logit', 'probit', 'poisson') if yo.has(m)), 'linear')
    if yo.has('hetprobit', 4) or to.has('hetprobit', 4):
        raise StataError('hetprobit models are not supported by teffects in EconStat', 198)
    tm = 'probit' if to.has('probit') else 'logit'
    yv, y0 = depvar_values(ip, d, yt[0])
    tv, t0 = depvar_values(ip, d, tt[0])
    mask = ip.mark(p) & ~np.isnan(y0) & ~np.isnan(t0)
    vce, clv = parse_vce(p.opts)
    if clv:
        mask = cluster_mask(d, clv, mask)
    if p.weight:
        w0 = np.asarray(E.eval_expr(p.weight[1], E.Ctx(ip, d)), float) * np.ones(d.n)
        mask &= ~np.isnan(w0)
    _, mask = build_design(ip, d, yt[1:], mask)
    _, mask = build_design(ip, d, tt[1:], mask)

    def des(toks):
        c, _ = build_design(ip, d, toks, mask)
        A, nm, inf = assemble(c, mask)
        a = detect_omitted(A, inf)
        return A[:, a], [inf[j].name for j in a]
    X, xn = des(yt[1:])
    Z, zn = des(tt[1:])
    y, t = y0[mask], t0[mask]
    lv = np.unique(t)
    if len(lv) != 2:
        raise StataError('EconStat supports a binary treatment only in teffects', 459)
    ctl = float(p.opts.get('control', 3) or lv[0])
    trl = float(lv[lv != ctl][0])
    D = (t == trl).astype(float)
    n = len(y)
    sw = w0[mask] if p.weight else np.ones(n)
    F, fit, res = OM[om]
    P = spc.expit if tm == 'logit' else spc.ndtr
    sc = (lambda Dv, e: Dv - spc.expit(e)) if tm == 'logit' else (lambda Dv, e: np.where(Dv == 1, _npr(e), -_npr(-e)))
    kx, kz = X.shape[1], Z.shape[1]
    ps = sub != 'ra'
    reg = sub != 'ipw'
    atet = p.opts.has('atet')
    pom = p.opts.has('pomeans')
    if atet and sub == 'aipw':
        raise StataError('atet is not available with teffects aipw', 198)
    # nuisance parameters: gamma (treatment model), beta0, beta1 (outcome model by arm)
    g = (_logit_b(Z, D, sw) if tm == 'logit' else _probit_w(Z, D, sw)) if ps else np.zeros(0)

    def wts(gm):
        e = P(Z @ gm)
        if atet:
            return D, (1 - D) * e / (1 - e), e            # weights for arm 1 and arm 0 (ATT)
        return D / e, (1 - D) / (1 - e), e
    if ps:
        w1, w0_, e_ = wts(g)
        tol = float(p.opts.get('pstolerance', 4) or 1e-5)
        if np.any((e_ < tol) | (e_ > 1 - tol)):
            raise StataError(f'treatment {num_to_macro(ctl)} has propensity scores less than {tol:g}; the overlap assumption is violated', 459)
    if reg:
        use = (w1, w0_) if sub == 'ipwra' else (D, 1 - D)
        b1, b0 = fit(X, y, use[0] * sw + 0.0), fit(X, y, use[1] * sw + 0.0)
        if om in ('logit', 'probit', 'poisson'):
            k1, k0 = D == 1, D == 0
            b1, b0 = fit(X[k1], y[k1], (use[0] * sw)[k1]), fit(X[k0], y[k0], (use[1] * sw)[k0])
        else:
            pass
    else:
        b1 = b0 = np.zeros(0)
    wne = p.opts.has('wnls') or p.opts.has('nls')
    if wne:
        raise StataError('aipw with nls/wnls is not supported in EconStat', 198)
    th_n = np.r_[g, b0, b1]

    def psi(th):
        """Moment contributions: two potential-outcome means, then the nuisance scores."""
        m0, m1 = th[0], th[1]
        gm = th[2:2 + (kz if ps else 0)]
        rest = th[2 + len(gm):]
        be0, be1 = (rest[:kx], rest[kx:]) if reg else (None, None)
        out = []
        if ps:
            a1, a0, e = wts(gm)
        if sub == 'ipw':
            u0, u1 = a0 * (y - m0), a1 * (y - m1)
        else:
            f0, f1 = F(X @ be0), F(X @ be1)
            if sub == 'aipw':
                u0 = f0 + (1 - D) * (y - f0) / (1 - e) - m0
                u1 = f1 + D * (y - f1) / e - m1
            else:
                s = D if atet else 1.0
                u0, u1 = s * (f0 - m0), s * (f1 - m1)
        out += [u0[:, None], u1[:, None]]
        if ps:
            out.append(Z * sc(D, Z @ gm)[:, None])
        if reg:
            q0, q1 = (a0, a1) if sub == 'ipwra' else (1 - D, D)
            out += [X * (q0 * res(y, X @ be0))[:, None], X * (q1 * res(y, X @ be1))[:, None]]
        return np.hstack(out) * sw[:, None]
    # solve for the means given the nuisance parameters (the moments are linear in them)
    z0 = psi(np.r_[0.0, 0.0, th_n])[:, :2].sum(0)
    z1 = psi(np.r_[1.0, 1.0, th_n])[:, :2].sum(0)
    mu = z0 / (z0 - z1)
    th = np.r_[mu, th_n]
    K = len(th)
    J = np.zeros((K, K))
    for j in range(K):
        h = 1e-5 * max(abs(th[j]), 1e-2)
        ej = np.zeros(K)
        ej[j] = h
        J[:, j] = (psi(th + ej).sum(0) - psi(th - ej).sum(0)) / (2 * h)
    Ji = np.linalg.pinv(J)
    S = psi(th)
    G = None
    if clv:
        gid, cn = cluster_ids(d, clv, mask)
        G = int(gid.max()) + 1
        S = group_sums(S, gid) * math.sqrt(G / (G - 1))
    V = Ji @ (S.T @ S) @ Ji.T
    b = th.copy()
    lab = lambda v: d.value_text(tv, v) or num_to_macro(v)
    if pom:
        names = [f'POmeans:{num_to_macro(ctl)}.{tv}', f'POmeans:{num_to_macro(trl)}.{tv}']
        rowl = [('POmeans', lab(ctl)), ('POmeans', lab(trl))]
        R = np.eye(2, K)
    else:
        nm = 'ATET' if atet else 'ATE'
        names = [f'{nm}:r{num_to_macro(trl)}vs{num_to_macro(ctl)}.{tv}', f'POmean:{num_to_macro(ctl)}.{tv}']
        rowl = [(nm, f'({lab(trl)} vs {lab(ctl)})'), ('POmean', lab(ctl))]
        R = np.zeros((2, K))
        R[0, 1], R[0, 0], R[1, 0] = 1, -1, 1
    bb, VV = R @ b, R @ V @ R.T
    title = {'ra': 'regression adjustment', 'ipw': 'inverse-probability weights', 'ipwra': 'IPW regression adjustment', 'aipw': 'augmented IPW'}[sub]
    est = posted(names, bb, VV, mask, N=n, cmd='teffects', depvar=yv)
    est['macros'].update(subcmd=sub, tvar=tv, tmodel=tm if ps else 'none', omodel=om if reg else 'none', stat='atet' if atet else ('pomeans' if pom else 'ate'), vcetype='Robust')
    est['psvar'] = None
    est['te'] = {'D': D, 'Z': Z, 'zn': zn, 'ps': P(Z @ g) if ps else None, 'w': (np.where(D == 1, w1, w0_) if ps else np.ones(n)), 'mask': mask}

    def replay(ip_):
        ip_.txt('\n')
        ip_.txt(f'{"Treatment-effects estimation":<48}Number of obs     = {comma_int(n):>10}\nEstimator      : {title}\nOutcome model  : {(om if om != "linear" else "linear") if reg else "weighted mean"}\nTreatment model: {tm if ps else "none"}\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {clv})":>78}\n')
        z_ = sps.norm.ppf(0.5 + ip_.level / 200)
        ip_.txt('-' * 78 + f'\n{"":>12} |{"Robust":>23}\n{abbrev(yv):>12} | Coefficient  std. err.      z    P>|z|     [{ip_.level:g}% conf. interval]\n')
        last = None
        for (e_l, l), c, s in zip(rowl, bb, np.sqrt(np.diag(VV))):
            if e_l != last:
                ip_.txt('-' * 13 + '+' + '-' * 64 + f'\n{e_l:<12} |\n{abbrev(tv):>12} |\n')
                last = e_l
            if len(l) > 11:
                ip_.txt(f'{l.split(" vs ")[0]:>12} |\n')
                l = 'vs ' + l.split(' vs ')[1] if ' vs ' in l else l[:11]
            ip_.txt(f'{l[:12]:>12} |')
            zz = c / s
            ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(s, 9):>11}{zz:9.2f}{2 * sps.norm.sf(abs(zz)):8.3f}{g_fmt(c - z_ * s, 9):>13}{g_fmt(c + z_ * s, 9):>12}\n')
        ip_.txt('-' * 78 + '\n')

    def pred(ip_, kind, m_):
        if not ps:
            raise StataError('no treatment model was estimated', 198)
        out = np.full(ip_.data.n, np.nan)
        e = P(Z @ g)
        out[mask] = e if kind in ('ps1',) else (1 - e if kind in (None, 'ps') else e)
        return out
    est['replay'], est['predict'] = replay, pred
    ip.set_estimation(est)
    replay(ip)


def tebalance_summarize(ip):
    T = ip.est.get('te') if ip.est else None
    if not T:
        raise StataError('tebalance is available after teffects ipw, aipw, ipwra', 321)
    D, Z, w = T['D'], T['Z'], T['w']
    n1, n0 = int((D == 1).sum()), int((D == 0).sum())
    w = w * len(D) / w.sum()
    s1, s0 = w[D == 1].sum(), w[D == 0].sum()
    ip.txt('\nCovariate balance summary\n\n                         Raw     Weighted\n' + '-' * 41 + '\n')
    for a, b, c in (('Number of obs', n1 + n0, s1 + s0), ('Treated obs', n1, s1), ('Control obs', n0, s0)):
        ip.txt(f'{a:<13} =')
        ip.res(f'{comma_int(b):>13}{c:>13,.1f}\n')
    ip.txt('-' * 41 + '\n\n' + '-' * 65 + f'\n{"":>16}|Standardized differences{"Variance ratio":>24}\n{"":>16}|{"Raw":>11}{"Weighted":>12}{"Raw":>14}{"Weighted":>11}\n' + '-' * 16 + '+' + '-' * 48 + '\n')
    for j, nm in enumerate(T['zn']):
        if nm == '_cons':
            continue
        x = Z[:, j]

        def st(ww):
            a, b = [np.average(x[D == k], weights=ww[D == k]) for k in (1, 0)]
            va, vb = [np.sum(ww[D == k] * (x[D == k] - m) ** 2) / (ww[D == k].sum() - 1) for k, m in ((1, a), (0, b))]
            return a - b, va, vb
        d0, v1, v0 = st(np.ones(len(x)))
        d1, u1, u0 = st(w)
        ip.txt(f'{abbrev(nm, 15):>15} |')
        ip.res(f'{g_fmt(d0 / math.sqrt((v1 + v0) / 2), 9):>11}{g_fmt(d1 / math.sqrt((u1 + u0) / 2), 9):>12}{g_fmt(v1 / v0, 9):>14}{g_fmt(u1 / u0, 9):>11}\n')
    ip.txt('-' * 65 + '\n')


@command('tebalance')
def cmd_tebalance(ip, cmd, rest, by):
    if not rest.strip().startswith('sum'):
        raise StataError('only tebalance summarize is supported', 198)
    tebalance_summarize(ip)


# ================================================================ weighting and matching
@command('ebalance')
def cmd_ebalance(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = d.expand_varlist(split_top(p.body))
    t, xs = v[0], v[1:]
    m = ip.mark(p) & ~np.isnan(d.cols[t])
    for x in xs:
        m &= ~np.isnan(d.cols[x])
    D = d.cols[t][m] == 1
    X = np.column_stack([d.cols[x][m] for x in xs])
    tg = [int(float(q)) for q in (p.opts.get('targets', 3) or '1').split()]
    tg = tg * len(xs) if len(tg) == 1 else tg
    mu, sd = X[D].mean(0), X[D].std(0, ddof=1)
    C = []
    lab = []
    for j, x in enumerate(xs):
        for q in range(1, tg[j] + 1):
            z = X[:, j] if q == 1 else (X[:, j] - (mu[j] if q > 1 else 0)) ** q
            C.append(z)
            lab.append(f'{x}^{q}' if q > 1 else x)
    C = np.column_stack(C)
    s = C[~D].std(0)
    keep = ~(np.array([a <= 1e-12 for a in s]))
    from .design import mark_collinear
    om = mark_collinear(np.column_stack([np.ones((~D).sum()), C[~D] / np.where(s > 0, s, 1)]), None)[1:]
    keep &= ~om
    s = np.where(s > 0, s, 1)
    T = (C[D].mean(0) / s)[keep]
    Z = (C[~D] / s)[:, keep] - T
    lam = np.zeros(Z.shape[1])
    f = lambda l: spc.logsumexp(Z @ l)
    cur = f(lam)
    for it in range(1, 501):
        w = np.exp(Z @ lam - cur)
        g = Z.T @ w
        H = (Z * w[:, None]).T @ Z - np.outer(g, g)
        if np.max(np.abs(g)) < float(p.opts.get('tolerance', 3) or 1e-8):
            break
        st = np.linalg.lstsq(H, g, rcond=None)[0]
        a = 1.0
        while a > 1e-10 and f(lam - a * st) > cur:
            a /= 2
        lam = lam - a * st
        cur = f(lam)
    ok = np.max(np.abs(g)) < 1e-4
    w = np.exp(Z @ lam - cur)
    W = np.ones(len(D))
    W[~D] = w * D.sum()
    nm = p.opts.get('generate', 3) or '_webal'
    if nm in d.cols:
        d.drop_vars([nm])
    full = np.full(d.n, np.nan)
    full[m] = W
    d.add_var(nm, full, 'double', label='entropy balancing weights')
    ip.txt(f'\nData Setup\nTreatment variable:   {t}\nCovariate adjustment: {" ".join(xs)}\n\nOptimizing...\n' + (f'maximum difference smaller than the tolerance level; convergence achieved\n' if ok else 'maximum iterations reached; balance NOT achieved\n'))
    ip.txt(f'\nTreated units: {int(D.sum())}     total of weights: {g_fmt(D.sum()).strip()}\nControl units: {int((~D).sum())}     total of weights: {g_fmt(W[~D].sum()).strip()}\n')

    def tabl(ti, ww):
        ip.txt(f'\n{ti}\n{"":>13}|{"Treat":^33}|{"Control":^33}\n{"":>13}|{"mean":>10}{"variance":>11}{"skewness":>11} |{"mean":>10}{"variance":>11}{"skewness":>11}\n' + '-' * 13 + '+' + '-' * 33 + '+' + '-' * 33 + '\n')
        for j, x in enumerate(xs):
            r = ''
            for grp_ in (D, ~D):
                xx, q = X[grp_, j], ww[grp_]
                mm = np.average(xx, weights=q)
                v2 = np.average((xx - mm) ** 2, weights=q)
                nn = grp_.sum()
                sk = np.average((xx - mm) ** 3, weights=q) / v2 ** 1.5 if v2 > 0 else np.nan
                r += f'{g_fmt(mm, 6):>10}{g_fmt(v2 * nn / (nn - 1), 6):>11}{g_fmt(sk, 6):>11} |'
            ip.txt(f'{abbrev(x):>12} |')
            ip.res(r.rstrip('|') + '\n')
    tabl('Before: without weighting', np.ones(len(D)))
    tabl(f'After:  {nm} as the weighting variable', W)
    _ = sd
    ip.set_r(scalars={'convg': float(ok), 'maxdiff': float(np.max(np.abs(g))), 'wdiff': float(it)})
    if not ok:
        raise StataError('entropy balancing did not converge: the target moments may not be attainable with these controls', 430)


@command('cem')
def cmd_cem(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    t = d.resolve(p.opts.get('treatment', 2) or p.opts.get('tr') or '')
    toks, i = split_top(p.body), 0
    m = ip.mark(p)
    codes = []
    while i < len(toks):
        v = d.resolve(toks[i])
        cut = None
        if i + 1 < len(toks) and toks[i + 1].startswith('('):
            cut = toks[i + 1][1:-1]
            i += 1
        i += 1
        x = d.cols[v]
        if d.isstr(v):
            codes.append(x)
            continue
        ok = m & ~np.isnan(x)
        if cut and cut.startswith('#0'):
            codes.append(x)
        else:
            if cut and not cut.startswith('#'):
                e = np.array(parse_numlist(cut))
                codes.append(np.where(np.isnan(x), np.nan, np.searchsorted(e, x, side='left')))
            else:
                nb = int(cut[1:]) if cut else int(math.ceil(math.log2(ok.sum()) + 1))
                e = np.linspace(x[ok].min(), x[ok].max(), nb + 1 if not cut else nb)
                codes.append(np.where(np.isnan(x), np.nan, np.clip(np.searchsorted(e, x, side='right'), 1, len(e) - 1)))
    m &= ~np.isnan(d.cols[t])
    idx = np.flatnonzero(m)
    s = grp.codes([np.asarray(c)[idx] for c in codes])
    D = d.cols[t][idx] == 1
    n1, n0 = np.bincount(s, weights=D), np.bincount(s, weights=~D)
    ok = (n1 > 0) & (n0 > 0)
    mt = ok[s]
    M1, M0 = n1[ok].sum(), n0[ok].sum()
    w = np.where(mt, np.where(D, 1.0, (n1 / np.maximum(n0, 1))[s] * M0 / M1), 0.0)
    for nm, v, ty in (('cem_strata', s + 1.0, 'long'), ('cem_matched', mt.astype(float), 'byte'), ('cem_weights', w, 'double')):
        if nm in d.cols:
            d.drop_vars([nm])
        f = np.full(d.n, np.nan)
        f[idx] = v
        d.add_var(nm, f, ty)
    ip.txt(f'\nMatching Summary:\n-----------------\nNumber of strata: {len(ok)}\nNumber of matched strata: {int(ok.sum())}\n\n{"0":>18}{"1":>8}\n{"All":>10}{int((~D).sum()):>8}{int(D.sum()):>8}\n{"Matched":>10}{int(M0):>8}{int(M1):>8}\n{"Unmatched":>10}{int((~D).sum() - M0):>8}{int(D.sum() - M1):>8}\n')
    ip.set_r(scalars={'n_strata': len(ok), 'n_mstrata': int(ok.sum()), 'n_matched': int(mt.sum())})


# ================================================================ panel helpers for DiD tools
def _panel(ip, d, p, unit, time, mask):
    u = grp.codes([d.cols[unit][mask]])
    t = d.cols[time][mask]
    return u, t


def _event(d, ei, mask):
    """First treatment date; missing (or 0) means never treated."""
    e = d.cols[ei][mask].astype(float)
    return np.where(np.isnan(e) | (e == 0), np.inf, e)


def _bacon_dd(Y, W, Dt, dd):
    """standard errors of the two-way fixed-effects estimate: (homoskedastic, clustered by unit)"""
    N, T = Y.shape
    E_ = Y - Y.mean(1, keepdims=True) - Y.mean(0) + Y.mean() - dd * Dt
    S = np.sum(Dt ** 2)
    g = (Dt * E_).sum(1)
    k = T                                # T-1 periods, the treatment and the constant; the units are absorbed
    q = N / (N - 1) * (N * T - 1) / (N * T - k - 1)
    return math.sqrt(np.sum(E_ ** 2) / (N * T - N - k) / S), math.sqrt(q * np.sum(g ** 2)) / S


@command('bacondecomp')
def cmd_bacon(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = split_top(p.body)
    if len(v) > 2:
        raise StataError('bacondecomp with controls is not supported in EconStat', 198)
    y, D = d.resolve(v[0]), d.resolve(v[1])
    if not d.ts or not d.ts.get('panel') or not d.ts.get('time'):
        raise StataError('panel and time variables must be set, use xtset', 459)
    m = ip.mark(p) & ~np.isnan(d.cols[y]) & ~np.isnan(d.cols[D])
    u = grp.codes([d.cols[d.ts['panel']][m]])
    tt = d.cols[d.ts['time']][m]
    ts, ti = np.unique(tt, return_inverse=True)
    N, T = int(u.max()) + 1, len(ts)
    if m.sum() != N * T:
        raise StataError('panel must be strongly balanced for bacondecomp', 459)
    Y, W = np.empty((N, T)), np.empty((N, T))
    Y[u, ti], W[u, ti] = d.cols[y][m], d.cols[D][m]
    if np.any(np.diff(W, axis=1) < 0) or not np.isin(W, [0, 1]).all():
        raise StataError('treatment must be binary and weakly increasing in time', 459)
    first = np.where(W.any(1), W.argmax(1), T)              # index of first treated period; T = never
    gs = np.unique(first)
    share = {g: np.mean(first == g) for g in gs}
    Yg = {g: Y[first == g].mean(0) for g in gs}
    Dt = W - W.mean(1, keepdims=True) - W.mean(0) + W.mean()
    VD = np.mean(Dt ** 2)
    rows = []
    for a in gs:
        for b in gs:
            if a == T or a == 0:
                continue
            Da = (T - a) / T
            na, nb = share[a], share[b]
            if b == T or b == 0:
                nab = na / (na + nb)
                wt = (na + nb) ** 2 * nab * (1 - nab) * Da * (1 - Da) / VD
                post, pre = slice(a, T), slice(0, a)
                est = (Yg[a][post].mean() - Yg[a][pre].mean()) - (Yg[b][post].mean() - Yg[b][pre].mean())
                rows.append(('Never vs timing' if b == T else 'Always vs timing', a, b, wt, est))
            elif b > a:                                      # a early, b late, late still untreated
                Db = (T - b) / T
                nab = na / (na + nb)
                q = (Da - Db) / (1 - Db)
                wt = ((na + nb) * (1 - Db)) ** 2 * nab * (1 - nab) * q * (1 - q) / VD
                est = (Yg[a][a:b].mean() - Yg[a][:a].mean()) - (Yg[b][a:b].mean() - Yg[b][:a].mean())
                rows.append(('Earlier T vs. Later C', a, b, wt, est))
            elif b < a and b > 0:                             # a late, already-treated b as control
                Db = (T - b) / T
                nab = na / (na + nb)
                q = Da / Db
                wt = ((na + nb) * Db) ** 2 * nab * (1 - nab) * q * (1 - q) / VD
                est = (Yg[a][a:].mean() - Yg[a][b:a].mean()) - (Yg[b][a:].mean() - Yg[b][b:a].mean())
                rows.append(('Later T vs. Earlier C', a, b, wt, est))
    w = np.array([r[3] for r in rows])
    e = np.array([r[4] for r in rows])
    dd = float(np.sum(Dt * Y) / np.sum(Dt ** 2))
    se_ = _bacon_dd(Y, W, Dt, dd)[p.opts.has('robust') or p.opts.has('vce') or p.opts.has('cluster', 2)]
    tb = dd / se_
    cv = sps.norm.ppf(0.5 + ip.level / 200)
    ip.txt(f'\nComputing decomposition across {len(gs)} timing groups\n' + ('including a never-treated group\n' if T in gs else '') + '-' * 78 + f'\n{abbrev(v[0], 12):>12} | Coefficient  Std. err.      z    P>|z|     [95% conf. interval]\n' + '-' * 13 + '+' + '-' * 64 + '\n')
    ip.txt(f'{abbrev(v[1], 12):>12} |')
    ip.res(f'{g_fmt(dd, 9):>11}{g_fmt(se_, 9):>11}{tb:9.2f}{2 * sps.norm.sf(abs(tb)):8.3f}{g_fmt(dd - cv * se_, 9):>13}{g_fmt(dd + cv * se_, 9):>12}\n')
    ip.txt('-' * 78 + '\n\nBacon Decomposition\n\n')
    if not p.opts.has('ddetail'):
        ip.txt('-' * 56 + f'\n{"DD comparison":>24} |{"Weight":>12}{"Avg DD est.":>15}\n' + '-' * 25 + '+' + '-' * 30 + '\n')
    kinds = list(dict.fromkeys(r[0] for r in rows))
    if p.opts.has('ddetail'):
        det = {}
        for k0, a, b, w_, e_ in rows:
            q = {'E': 'Early_v_Late', 'L': 'Late_v_Early', 'N': 'Never_v_timing', 'A': 'Always_v_timing'}[k0[0]]
            det.setdefault(q, []).append((w_, e_))
        ip.txt('+' + '-' * 51 + '+\n|                      |         Beta   TotalWeight |\n|' + '-' * 22 + '+' + '-' * 28 + '|\n')
        for q in ('Early_v_Late', 'Late_v_Early', 'Always_v_timing', 'Never_v_timing'):
            if q in det:
                a = np.array(det[q])
                ip.txt(f'| {q:>20} |')
                ip.res(f'{g_fmt(float(a[:, 0] @ a[:, 1] / a[:, 0].sum()), 12):>13}{g_fmt(float(a[:, 0].sum()), 12):>14}')
                ip.txt(' |\n')
        ip.txt('+' + '-' * 51 + '+\n')
        kinds_, kinds = kinds, []
    for k in kinds:
        s = np.array([r[0] == k for r in rows])
        ip.txt(f'{k:>24} |')
        ip.res(f'{w[s].sum():>12.4f}{g_fmt(float(w[s] @ e[s] / w[s].sum()), 9):>15}\n')
    if kinds:
        ip.txt('-' * 56 + '\n')
    else:
        kinds = kinds_
    ip.set_r(scalars={'dd': dd}, matrices={'sumdd': E.Matrix(np.array([[w[[r[0] == k for r in rows]].sum(), 0] for k in kinds]))})
    if p.opts.has('nograph'):
        return
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    fig = Figure(ip)
    for k, c, mk in zip(kinds, ('navy', 'maroon', 'forest_green', 'dkorange'), 'oxs^'):
        s = np.array([r[0] == k for r in rows])
        fig.ax.scatter(w[s], e[s], s=26, color=stata_color(c), marker=mk, label=k)
    fig.ax.axhline(dd, color='0.35', lw=1)
    fig.ax.legend(fontsize=8, frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.13), ncol=2)
    fig.set_default_titles(xtitle='Weight', ytitle='2x2 DD estimate')
    fig.titles.setdefault('note', f'Overall DD estimate = {g_fmt(dd, 6).strip()}')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


def _tau_table(ip, names, b, V, title, n, note='', extra=None, cmd='', depvar='', mask=None, clus=None, vct='Robust', G=None):
    est = posted(names, np.array(b), np.array(V), mask, N=n, cmd=cmd, depvar=depvar)
    est['macros']['vcetype'] = vct
    est['vce'] = 'cluster' if clus else 'robust'

    def replay(ip_):
        ip_.txt(f'\n{title:<48}Number of obs     = {comma_int(n):>10}\n')
        if G:
            ip_.txt(f'{"":<48}No. of clusters   = {comma_int(G):>10}\n')
        show_eqs(ip_, est, robust=vct)
        if note:
            ip_.txt(note + '\n')
    est['replay'] = replay
    ip.set_estimation(est)
    if extra:
        ip.e.scalars.update(extra)
    replay(ip)
    return est


@command('did_imputation')
def cmd_did_imputation(ip, cmd, rest, by):
    """Borusyak, Jaravel and Spiess (2024): imputation estimator with conservative clustered standard errors."""
    from scipy.sparse import csr_matrix, hstack
    from scipy.sparse.linalg import lsqr
    p = parse_command(rest)
    d = ip.data
    y, i, t, ei = [d.resolve(v) for v in split_top(p.body)[:4]]
    ctl = d.expand_varlist((p.opts.get('controls', 4) or '').split())
    fe = [f for f in split_top(p.opts.get('fe') or f'{i} {t}') if f != '.']
    delta = float(p.opts.get('delta') or 1)
    m = ip.mark(p) & ~np.isnan(d.cols[y]) & ~np.isnan(d.cols[t])
    for c in ctl:
        m &= ~np.isnan(d.cols[c])
    clv = p.opts.get('cluster', 2) or i
    Y = d.cols[y][m]
    n = len(Y)
    T = d.cols[t][m]
    Ei = d.cols[ei][m]
    Ev = np.where(np.isnan(Ei), np.inf, Ei)
    w = np.ones(n)
    if p.weight:
        w = np.asarray(E.eval_expr(p.weight[1], E.Ctx(ip, d)), float)[m]
    K = (T - Ev) / delta
    tr = K >= 0
    # design of the untreated potential outcome
    blocks = []
    for f in fe:
        parts = f.split('#')
        fac = [q for q in parts if not q.startswith('c.')]
        cont = [q[2:] for q in parts if q.startswith('c.')]
        g = grp.codes([d.cols[d.resolve(q.replace('i.', ''))][m] for q in fac])
        v = np.ones(n)
        for c in cont:
            v = v * d.cols[d.resolve(c)][m]
        blocks.append(csr_matrix((v, (np.arange(n), g))))
    if ctl:
        C = np.column_stack([d.cols[c][m] for c in ctl])
        blocks.append(csr_matrix((C - C.mean(0)) / (C.std(0) + 1e-300)))
    Z = hstack(blocks).tocsr()
    sw = np.sqrt(w)
    Z0 = Z[~tr].multiply(sw[~tr][:, None]).tocsr()
    sol = lsqr(Z0, Y[~tr] * sw[~tr], atol=1e-13, btol=1e-13, iter_lim=20000)[0]
    fitv = Z @ sol
    # which treated observations have an identified counterfactual: levels seen among the untreated, connected through them
    seen = np.asarray((abs(Z[~tr]).sum(0) > 0)).ravel()
    ok = np.asarray(Z[:, ~seen].sum(1)).ravel() == 0
    bad = tr & ~ok
    if bad.any():
        if not p.opts.has('autosample'):
            raise StataError(f'could not impute FE for {int(bad.sum())} observations; use the autosample option to drop them', 198)
        ip.txt(f'Warning: {int(bad.sum())} treated observations were dropped because their counterfactual cannot be imputed (autosample).\n')
    use = tr & ok
    tau = np.where(use, Y - fitv, np.nan)
    hz = p.opts.get('horizons', 3)
    names, W1 = [], []
    minn = float(p.opts.get('minn') or 30)
    if p.opts.has('allhorizons'):
        hz = ' '.join(str(int(h)) for h in np.unique(K[use]))
    if hz:
        for h in parse_numlist(hz):
            s = use & (K == h)
            if not s.any():
                continue
            v = np.where(s, w, 0.0)
            v = v / v.sum()
            names.append(f'tau{int(h)}')
            W1.append(v)
    else:
        v = np.where(use, w, 0.0)
        names, W1 = ['tau'], [v / v.sum()]
    gid = grp.codes([d.cols[d.resolve(clv)][m]])
    # tau-bar by cohort and period (default avgeffectsby)
    cell = grp.codes([np.where(np.isinf(Ev), -1, Ev), T])
    G = int(gid.max()) + 1
    inf, b = [], []
    for v in W1:
        b.append(float(np.nansum(np.where(use, v * tau, 0))))
        # weights on the untreated outcomes implied by the imputation regression
        rhs = np.asarray(Z[use].T @ v[use]).ravel()
        lam = lsqr(Z0.T, rhs, atol=1e-13, btol=1e-13, iter_lim=20000)[0]
        a0 = np.zeros(n)
        a0[~tr] = -lam * sw[~tr]
        num, den = np.bincount(cell[use], weights=v[use] ** 2 * tau[use], minlength=int(cell.max()) + 1), np.bincount(cell[use], weights=v[use] ** 2, minlength=int(cell.max()) + 1)
        tb = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
        e = np.where(use, tau - tb[cell], np.where(~tr, Y - fitv, 0.0))
        inf.append(np.bincount(gid, weights=(a0 + v) * e, minlength=G))
        neff = 1 / np.sum(np.bincount(gid, weights=np.abs(v), minlength=G) ** 2)
        if neff < minn:
            ip.txt(f'Note: the effective number of clusters for {names[len(b) - 1]} is {neff:.1f} (< {minn:g}); inference may be unreliable.\n')
    I_ = np.column_stack(inf)
    pt = p.opts.get('pretrends', 3)
    if pt:
        L = int(float(pt))
        U = ~tr
        X = [np.where(K[U] == -h, 1.0, 0.0) for h in range(1, L + 1)]
        Xm = np.column_stack(X)
        yx = np.column_stack([Y[U], Xm]) * sw[U][:, None]
        R = np.column_stack([q - Z0 @ lsqr(Z0, q, atol=1e-13, btol=1e-13, iter_lim=20000)[0] for q in yx.T])
        XX = np.linalg.pinv(R[:, 1:].T @ R[:, 1:])
        bp = XX @ R[:, 1:].T @ R[:, 0]
        e = R[:, 0] - R[:, 1:] @ bp
        gu = gid[U]
        s = group_sums(R[:, 1:] * e[:, None], gu)
        s = np.vstack([s, np.zeros((G - len(s), L))]) if len(s) < G else s
        I_ = np.column_stack([I_, s @ XX])
        names += [f'pre{h}' for h in range(1, L + 1)]
        b += list(bp)
    V = I_.T @ I_
    if p.opts.get('saveestimates'):
        f = np.full(d.n, np.nan)
        f[m] = tau
        d.add_var(p.opts.get('saveestimates'), f, 'double')
    est = _tau_table(ip, names, b, V, 'Imputation estimator (Borusyak, Jaravel, Spiess)', n, cmd='did_imputation', depvar=y, mask=m, clus=clv, G=G)
    if pt:
        ix = [k for k, q in enumerate(names) if q.startswith('pre')]
        W, q, pv = wald_test(est['b'], est['V'], ix)
        ip.txt(f'Test of no pre-trends: chi2({q}) = {W:.2f}, Prob > chi2 = {pv:.4f}\n')
        ip.e.scalars.update(pre_chi2=W, pre_p=pv)


@command('did_multiplegt_dyn')
def cmd_dcdh(ip, cmd, rest, by):
    """de Chaisemartin and D'Haultfoeuille event-study estimators; standard errors by group bootstrap."""
    p = parse_command(rest)
    d = ip.data
    y, g, t, D = [d.resolve(v) for v in split_top(p.body)[:4]]
    if p.opts.get('controls', 4):
        raise StataError('controls() is not supported by did_multiplegt_dyn in EconStat', 198)
    L = int(float(p.opts.get('effects', 3) or 1))
    P = int(float(p.opts.get('placebo', 2) or 0))
    reps = int(float(p.opts.get('breps', 2) or p.opts.get('bootstrap', 4) or 100))
    m = ip.mark(p)
    for v in (y, g, t, D):
        m &= ~np.isnan(d.cols[v]) if not d.isstr(v) else d.cols[v] != ''
    gi = grp.codes([d.cols[g][m]])
    ts, ti = np.unique(d.cols[t][m], return_inverse=True)
    G, T = int(gi.max()) + 1, len(ts)
    num, dn, cnt = np.zeros((G, T)), np.zeros((G, T)), np.zeros((G, T))
    np.add.at(num, (gi, ti), d.cols[y][m])
    np.add.at(dn, (gi, ti), d.cols[D][m])
    np.add.at(cnt, (gi, ti), 1)
    with np.errstate(all='ignore'):
        Y, Dm = num / cnt, dn / cnt
    first_obs = np.argmax(~np.isnan(Dm), axis=1)
    D1 = Dm[np.arange(G), first_obs]
    chg = np.nan_to_num(np.abs(Dm - D1[:, None])) > 1e-12
    Fg = np.where(chg.any(1), chg.argmax(1), T)              # first change; T = never
    S = np.zeros(G)
    for q in range(G):
        if Fg[q] < T:
            S[q] = np.sign(np.nansum(Dm[q, Fg[q]:] - D1[q]))
    if p.opts.get('switchers', 3):
        k = p.opts.get('switchers', 3)
        S = np.where(S == (1 if k.startswith('in') else -1), S, np.where(Fg == T, 0, np.nan))
    _, dcode = np.unique(np.round(D1, 10), return_inverse=True)

    def estimate(w):
        out, N_, dose = [], [], []
        for h in list(range(1, L + 1)) + [-k for k in range(1, P + 1)]:
            tot, wt, ds = 0.0, 0.0, 0.0
            for f in np.unique(Fg[(Fg < T) & (Fg > 0) & (w > 0)]):
                base = f - 1
                a = base + h if h > 0 else base + h          # outcome date (placebo: symmetric horizon before)
                sw_to = base + abs(h)
                if a < 0 or a >= T or sw_to >= T:
                    continue
                for c in np.unique(dcode[(Fg == f) & (w > 0)]):
                    sel = (Fg == f) & (dcode == c) & (w > 0) & ~np.isnan(S) & (S != 0) & ~np.isnan(Y[:, a]) & ~np.isnan(Y[:, base])
                    con = (Fg > sw_to) & (dcode == c) & (w > 0) & ~np.isnan(Y[:, a]) & ~np.isnan(Y[:, base])
                    if not sel.any() or not con.any():
                        continue
                    dc = np.average((Y[:, a] - Y[:, base])[con], weights=w[con])
                    dl = (Y[:, a] - Y[:, base])[sel] - dc
                    tot += np.sum(w[sel] * S[sel] * dl)
                    wt += np.sum(w[sel])
                    if h > 0:
                        ds += np.sum(w[sel] * S[sel] * np.nansum((Dm - D1[:, None])[sel][:, f:a + 1], axis=1))
            out.append(tot / wt if wt else np.nan)
            N_.append(wt)
            dose.append(ds / wt if wt and h > 0 else np.nan)
        e = np.array(out[:L])
        nn, dd = np.array(N_[:L]), np.array(dose[:L])
        ok = ~np.isnan(e)
        av = np.sum(e[ok] * nn[ok]) / np.sum(dd[ok] * nn[ok]) if ok.any() and np.sum(dd[ok] * nn[ok]) else np.nan
        if p.opts.has('normalized', 4):
            out[:L] = list(e / dd)
        return np.array(out + [av]), N_
    b, N_ = estimate(np.ones(G))
    names = [f'Effect_{k}' for k in range(1, L + 1)] + [f'Placebo_{k}' for k in range(1, P + 1)] + ['Av_tot_eff']
    if p.opts.get('seed'):
        ip.dispatch(f'set seed {p.opts.get("seed")}')
    cl = p.opts.get('cluster', 2)
    if cl:
        cc = np.zeros(G)
        cc[gi] = grp.codes([d.cols[d.resolve(cl)][m]])
        cc = cc.astype(int)
    else:
        cc = np.arange(G)
    Gc = int(cc.max()) + 1
    B = []
    for _ in range(reps):
        k = np.bincount(np.floor(ip.mt.random(Gc) * Gc).astype(int), minlength=Gc)
        B.append(estimate(k[cc].astype(float))[0])
    B = np.array(B)
    keep = ~np.isnan(b)
    good = ~np.isnan(B[:, keep]).any(1)
    V = np.cov(B[good][:, keep].T)
    ix = [i for i in range(len(names)) if keep[i]]
    _tau_table(ip, [names[i] for i in ix], b[ix], np.atleast_2d(V), "DID estimators of dynamic effects (dCDH)", int(m.sum()), cmd='did_multiplegt_dyn', depvar=y, mask=m, clus=cl or g, vct='Bootstrap', G=Gc,
               note=f'Std. err. from {int(good.sum())} group-bootstrap replications (the original package uses analytic formulas).\nSwitchers by effect: ' + ', '.join(f'{int(v)}' for v in N_[:L]))
    if P:
        e = ip.est
        pi = [k for k, q in enumerate(e['names']) if q.startswith('Placebo')]
        if pi:
            W, q, pv = wald_test(e['b'], e['V'], pi)
            ip.txt(f'Test of joint nullity of the placebos: p-value = {pv:.4f}\n')
            ip.e.scalars['p_jointplacebo'] = pv
    if p.opts.has('graph_off'):
        return
    from .graphs import Figure, finish_graph, stata_color
    e = ip.est
    fig = Figure(ip)
    xs, bb, ss = [0], [0.0], [0.0]
    for q, v, s in zip(e['names'], e['b'], np.sqrt(np.diag(e['V']))):
        if q.startswith(('Effect', 'Placebo')):
            xs.append(int(q.split('_')[1]) * (1 if q[0] == 'E' else -1))
            bb.append(v)
            ss.append(s)
    o = np.argsort(xs)
    xs, bb, ss = np.array(xs)[o], np.array(bb)[o], np.array(ss)[o]
    fig.ax.errorbar(xs, bb, yerr=1.96 * ss, fmt='-o', color=stata_color('navy'), capsize=3, ms=4, lw=1.2)
    fig.ax.axhline(0, color=stata_color('maroon'), lw=1)
    fig.set_default_titles(title='DID, from last period before treatment changes (t=0) to t', xtitle='Relative time to last period before treatment changes (t=0)', ytitle='')
    finish_graph(ip, fig, p.opts)


def _demeaned_ols(ip, d, y, X, mask, absorb, w, vce, clv, ctl):
    hd = Absorber(ip, d, absorb, w)
    m2 = hd.fit_mask(mask, singletons=True)
    keep = m2[mask]
    M = np.column_stack([y[keep], X[keep]] + ([ctl[keep]] if ctl is not None else []))
    R = hd.demean(M)
    yt, Xt = R[:, 0], R[:, 1:]
    from .design import mark_collinear
    ok = ~mark_collinear(Xt, None)
    ok &= (Xt ** 2).sum(0) > 1e-9 * np.maximum(((M[:, 1:] - M[:, 1:].mean(0)) ** 2).sum(0), 1e-300)
    A = Xt[:, ok]
    ws = hd.ws if w is not None else np.ones(len(yt))
    XXi = np.linalg.pinv(A.T @ (A * ws[:, None]))
    b = XXi @ A.T @ (ws * yt)
    e = yt - A @ b
    gid = cluster_ids(d, clv, m2)[0] if clv else None
    dfa = hd.dof(gid)
    n = len(yt)
    dfr = n - A.shape[1] - dfa
    S = A * (ws * e)[:, None]
    if gid is not None:
        G = int(gid.max()) + 1
        V = sandwich(None, S, XXi, gid) * G / (G - 1) * (n - 1) / dfr
    elif vce == 'robust':
        G, V = None, sandwich(None, S, XXi) * (n - 1) / dfr
    else:
        G, V = None, XXi * (e @ (ws * e)) / dfr
    k = Xt.shape[1]
    B, VV = np.zeros(k), np.zeros((k, k))
    ix = np.flatnonzero(ok)
    B[ix] = b
    VV[np.ix_(ix, ix)] = V
    return B, VV, ok, m2, keep, G, dfr


@command('eventstudyinteract')
def cmd_esi(ip, cmd, rest, by):
    """Sun and Abraham (2021) interaction-weighted estimator."""
    p = parse_command(rest)
    d = ip.data
    v = d.expand_varlist(split_top(p.body))
    y, rel = v[0], v[1:]
    coh = d.resolve(p.opts.get('cohort', 3) or '')
    cc = d.resolve(p.opts.get('control_cohort', 4) or '')
    vce, clv = parse_vce(p.opts)
    m = ip.mark(p)
    ctl = d.expand_varlist((p.opts.get('covariates', 3) or '').split())
    for q in [y] + rel + ctl + [cc]:
        m &= ~np.isnan(d.cols[q])
    if clv:
        m = cluster_mask(d, clv, m)
    C, ctrl = d.cols[coh][m], d.cols[cc][m] != 0
    cs = np.unique(C[~ctrl & ~np.isnan(C)])
    R = np.column_stack([d.cols[r][m] for r in rel])
    X, lab = [], []
    for j in range(len(rel)):
        for c in cs:
            X.append(R[:, j] * ((C == c) & ~ctrl))
            lab.append((j, c))
    X = np.column_stack(X)
    B, V, ok, m2, keep, G, dfr = _demeaned_ols(ip, d, d.cols[y][m], X, m, p.opts.get('absorb', 1) or '', None, vce, clv, np.column_stack([d.cols[q][m] for q in ctl]) if ctl else None)
    kx = len(lab)
    B, V, ok = B[:kx], V[:kx, :kx], ok[:kx]
    R, C, ctrl = R[keep], C[keep], ctrl[keep]
    gid = cluster_ids(d, clv, m2)[0] if clv else None
    b, Vb = [], np.zeros((len(rel),) * 2)
    Ws, Sg = np.zeros((len(rel), kx)), []
    for j in range(len(rel)):
        s = (R[:, j] != 0) & ~ctrl
        ix = [k for k, (a, c) in enumerate(lab) if a == j and ok[k]]
        den = sum((s & (C == lab[k][1])).sum() for k in ix)
        sh = np.array([(s & (C == lab[k][1])).sum() / den for k in ix]) if den else np.zeros(len(ix))
        Ws[j, ix] = sh
        # variance of the cohort shares (regression of cohort dummies on the relative-time dummy)
        n1 = s.sum()
        U = np.column_stack([((C == lab[k][1]) & s) - s * q for k, q in zip(ix, sh)]) / max(n1, 1) if ix else np.zeros((len(C), 0))
        T = group_sums(U.astype(float), gid) if gid is not None else U
        Sg.append(float(B[ix] @ (T.T @ T) @ B[ix]) if ix else 0.0)
    b = Ws @ B
    Vb = Ws @ V @ Ws.T + np.diag(Sg)
    dft = G - 1 if G else dfr
    est = posted(rel, b, Vb, m2, df_r=dft, N=int(m2.sum()), cmd='eventstudyinteract', depvar=y)
    est['macros']['vcetype'] = 'Robust' if vce != 'ols' else ''

    def replay(ip_):
        ip_.txt(f'\n{"IW estimates for dynamic effects":<48}Number of obs     = {comma_int(int(m2.sum())):>10}\nAbsorbing: {p.opts.get("absorb", 1)}\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {clv})":>78}\n')
        coef_table(ip_, est, 't', robust='Robust' if vce != 'ols' else None)
    est['replay'] = replay
    ip.set_estimation(est)
    ip.e.matrices['b_iw'] = E.Matrix(b.reshape(1, -1), ['r1'], rel)
    ip.e.matrices['V_iw'] = E.Matrix(Vb, rel, rel)
    replay(ip)


@command('jwdid')
def cmd_jwdid(ip, cmd, rest, by):
    """Wooldridge (2021) extended two-way fixed effects; aggregate with estat simple|event|group|calendar."""
    p = parse_command(rest)
    d = ip.data
    v = split_top(p.body)
    if len(v) > 1:
        raise StataError('covariates are not supported by jwdid in EconStat', 198)
    y = d.resolve(v[0])
    i = p.opts.get('ivar', 1)
    tv, gv = d.resolve(p.opts.get('tvar', 1) or p.opts.get('time') or ''), d.resolve(p.opts.get('gvar', 1) or '')
    m = ip.mark(p) & ~np.isnan(d.cols[y]) & ~np.isnan(d.cols[tv]) & ~np.isnan(d.cols[gv])
    clv = p.opts.get('cluster', 2) or i
    T, Gv = d.cols[tv][m], d.cols[gv][m]
    never = p.opts.has('never')
    cells, X = [], []
    for g in np.unique(Gv[Gv > 0]):
        for t in np.unique(T):
            if (t >= g or (never and t != g - 1)) and ((Gv == g) & (T == t)).any():
                cells.append((g, t))
                X.append(((Gv == g) & (T == t)).astype(float))
    if not cells:
        raise StataError('no treated cells found', 2000)
    X = np.column_stack(X)
    absb = f'{i} {tv}' if i else f'{gv} {tv}'
    B, V, ok, m2, keep, G, dfr = _demeaned_ols(ip, d, d.cols[y][m], X, m, absb, None, 'cluster' if clv else 'robust', clv, None)
    Nc = X[keep].sum(0)
    names = [f'{num_to_macro(g)}bn.{gv}#{num_to_macro(t)}.{tv}' for g, t in cells]
    ix = np.flatnonzero(ok)
    est = posted([names[k] for k in ix], B[ix], V[np.ix_(ix, ix)], m2, N=int(m2.sum()), cmd='jwdid', depvar=y)
    est['macros']['vcetype'] = 'Robust'
    cl = [cells[k] for k in ix]
    nc = Nc[ix]

    def replay(ip_):
        ip_.txt(f'\n{"Extended two-way fixed effects (jwdid)":<48}Number of obs     = {comma_int(int(m2.sum())):>10}\nCells ATT(g,t); use estat simple, event, group or calendar to aggregate\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {clv})":>78}\n')
        e2 = {**est, 'names': [f'g{num_to_macro(g)}_t{num_to_macro(t)}' for g, t in cl]}
        coef_table(ip_, e2, 'z', robust='Robust')

    def estat(ip_, sub, pp):
        post = np.array([t >= g for g, t in cl])
        key = {'simple': lambda g, t: 'simple' if t >= g else None, 'event': lambda g, t: t - g, 'group': lambda g, t: g if t >= g else None,
               'calendar': lambda g, t: t if t >= g else None}.get(sub)
        if key is None:
            raise StataError(f'estat {sub} not valid after jwdid', 321)
        ks = [key(g, t) for g, t in cl]
        lv = sorted({k for k in ks if k is not None}, key=lambda z: (isinstance(z, str), z))
        R = np.zeros((len(lv), len(cl)))
        for a, k in enumerate(lv):
            s = np.array([q == k for q in ks])
            R[a, s] = nc[s] / nc[s].sum()
        _ = post
        b, W = R @ est['b'], R @ est['V'] @ R.T
        nm = [k if isinstance(k, str) else (f'{"Tp" if k >= 0 else "Tm"}{abs(int(k))}' if sub == 'event' else f'{sub[0].upper()}{num_to_macro(k)}') for k in lv]
        e2 = posted(nm, b, W, m2, N=int(m2.sum()), cmd='estat')
        coef_table(ip_, {**e2, 'depvar': ''}, 'z', robust='Delta-method')
        ip_.set_r(matrices={'b': E.Matrix(b.reshape(1, -1), ['r1'], nm), 'V': E.Matrix(W, nm, nm), 'table': E.Matrix(np.vstack([b, np.sqrt(np.diag(W))]), ['b', 'se'], nm)})
        if pp.opts.has('post'):
            ip_.set_estimation(e2)
    est['replay'], est['estat'] = replay, estat
    ip.set_estimation(est)
    replay(ip)


@command('drdid')
def cmd_drdid(ip, cmd, rest, by):
    """Sant'Anna and Zhao (2020), panel data with two periods: doubly robust IPW (default), reg, stdipw."""
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    y = d.resolve(toks[0])
    iv, tv, tr = [d.resolve(p.opts.get(k, a) or '') for k, a in (('ivar', 1), ('time', 1), ('treatment', 2))]
    m = ip.mark(p) & ~np.isnan(d.cols[y]) & ~np.isnan(d.cols[tr])
    _, m = build_design(ip, d, toks[1:], m)
    ts = np.unique(d.cols[tv][m])
    if len(ts) != 2:
        raise StataError('drdid requires exactly two periods', 459)
    idx = np.flatnonzero(m)
    u = grp.codes([d.cols[iv][idx]])
    pre, post = np.full(int(u.max()) + 1, -1), np.full(int(u.max()) + 1, -1)
    s0 = d.cols[tv][idx] == ts[0]
    pre[u[s0]], post[u[~s0]] = idx[s0], idx[~s0]
    ok = (pre >= 0) & (post >= 0)
    a, b_ = pre[ok], post[ok]
    dy = d.cols[y][b_] - d.cols[y][a]
    ever = np.zeros(len(pre))
    np.maximum.at(ever, u, d.cols[tr][idx])
    D = ever[ok]
    n = len(dy)
    row = np.zeros(d.n, bool)
    row[a] = True
    cols, _ = build_design(ip, d, toks[1:], row)
    X = np.column_stack([np.ones(n)] + [c.values[a] for c in cols if not c.base])
    from .design import mark_collinear
    X = X[:, ~mark_collinear(X, None)]
    g = _logit_b(X, D)
    ps = np.clip(spc.expit(X @ g), 1e-12, 1 - 1e-12)
    be = np.linalg.lstsq(X[D == 0], dy[D == 0], rcond=None)[0]
    r = dy - X @ be
    kind = 'reg' if p.opts.has('reg') else ('stdipw' if p.opts.has('stdipw') else 'dripw')
    w1 = D
    w0 = ps * (1 - D) / (1 - ps)
    if kind == 'reg':
        att = np.mean(D * r) / D.mean()
        lin = np.linalg.inv((X * (1 - D)[:, None]).T @ X / n)
        inf = (D * (r - att) - ((1 - D) * r)[:, None] * X @ lin @ (X * D[:, None]).mean(0)) / D.mean()
    else:
        z = r if kind == 'dripw' else dy
        e1, e0 = np.mean(w1 * z) / w1.mean(), np.mean(w0 * z) / w0.mean()
        att = e1 - e0
        Hps = np.linalg.inv((X * (ps * (1 - ps))[:, None]).T @ X / n)
        lps = ((D - ps)[:, None] * X) @ Hps
        i1 = w1 * (z - e1) / w1.mean()
        i0 = w0 * (z - e0) / w0.mean() + lps @ ((w0 * (z - e0))[:, None] * X).mean(0) / w0.mean()
        inf = i1 - i0
        if kind == 'dripw':
            lin = np.linalg.inv((X * (1 - D)[:, None]).T @ X / n)
            lr = ((1 - D) * r)[:, None] * X @ lin
            inf = inf - lr @ ((w1[:, None] * X).mean(0) / w1.mean() - (w0[:, None] * X).mean(0) / w0.mean())
    V = np.array([[np.mean(inf ** 2) / n]])
    cl = p.opts.get('cluster', 2)
    if cl:
        c = grp.codes([d.cols[d.resolve(cl)][a]])
        V = np.array([[np.sum(np.bincount(c, weights=inf) ** 2) / n ** 2]])
    _tau_table(ip, ['ATT'], [att], V, 'Doubly robust difference-in-differences' if kind == 'dripw' else f'Difference-in-differences ({kind})', 2 * n, cmd='drdid', depvar=y, mask=m, clus=cl or iv)


# ================================================================ inference and sensitivity
@command('boottest')
def cmd_boottest(ip, cmd, rest, by):
    """Wild (cluster) bootstrap t test with the null imposed, after regress, areg or reghdfe."""
    est = ip.est
    if est is None or est.get('cmd') not in ('regress', 'areg', 'reghdfe'):
        raise StataError('boottest works after regress, areg and reghdfe in EconStat', 301)
    p = parse_command(rest)
    d = ip.data
    s = p.body.strip().strip('{}')
    l, r = s.split('=', 1) if '=' in s else (s, '0')
    nm = ip.match_coef(l.strip())
    if nm is None:
        raise StataError(f'{l.strip()} not found', 111)
    b0 = float(ip.eval_scalar(r))
    mask = est['sample']
    p.opts.has('nograph')                    # EconStat never draws the confidence curve
    clv = p.opts.get('cluster', 2) or est['macros'].get('clustvar', '')
    if len(clv.split()) > 1:
        raise StataError('boottest: choose one cluster variable with cluster()', 198)
    reps = int(float(p.opts.get('reps', 1) or 999))
    if p.opts.get('seed'):
        ip.dispatch(f'set seed {p.opts.get("seed")}')
    y = depvar_values(ip, d, est['depvar'])[1][mask]
    cols, _ = build_design(ip, d, est['rhs_tokens'], mask)
    use = [k for k, n_ in enumerate(est['names']) if est['V'][k, k] > 0 and n_ != '_cons']
    X = np.column_stack([cols[k].values[mask] for k in use])
    if est['cmd'] == 'regress':
        if '_cons' in est['names']:
            X = np.column_stack([X, np.ones(len(y))])
        dfa = 0
    else:
        w = None
        hd = Absorber(ip, d, est['macros'].get('absvars', ''), w)
        hd.fit_mask(mask, singletons=False)
        R = hd.demean(np.column_stack([y, X]))
        y, X = R[:, 0], R[:, 1:]
        dfa = hd.dof(None)
    j = use.index(est['names'].index(nm))
    n, k = X.shape
    gid = grp.codes([d.cols[d.resolve(clv)][mask]]) if clv else np.arange(n)
    G = int(gid.max()) + 1
    XXi = np.linalg.inv(X.T @ X)
    a = X @ XXi[:, j]                        # coefficient j = a'y
    O = np.delete(X, j, axis=1)
    xj = X[:, j]
    PO = lambda v: O @ np.linalg.lstsq(O, v, rcond=None)[0] if O.shape[1] else np.zeros_like(v)
    q = G / (G - 1) * (n - 1) / (n - k - dfa) if clv else n / (n - k - dfa)

    def tstat(Y):
        """t statistics for each column of Y (outcomes net of the null)."""
        bj = a @ Y
        E_ = Y - X @ (XXi @ (X.T @ Y))
        S = np.zeros((G, Y.shape[1]))
        np.add.at(S, gid, a[:, None] * E_)
        return bj / np.sqrt(q * (S ** 2).sum(0))
    wt = (p.opts.get('weighttype', 4) or 'rademacher').lower()
    full = wt.startswith('rad') and 2 ** G <= reps
    if full:
        V = np.array([[1.0 if (c >> i) & 1 else -1.0 for i in range(G)] for c in range(2 ** G)]).T
    else:
        u = ip.mt.random(G * reps).reshape(G, reps)
        if wt.startswith('rad'):
            V = np.where(u < 0.5, 1.0, -1.0)
        elif wt.startswith('webb'):
            V = np.array([-math.sqrt(1.5), -1, -math.sqrt(.5), math.sqrt(.5), 1, math.sqrt(1.5)])[np.floor(6 * u).astype(int)]
        elif wt.startswith('mam'):
            c = (math.sqrt(5) + 1) / (2 * math.sqrt(5))
            V = np.where(u < c, -(math.sqrt(5) - 1) / 2, (math.sqrt(5) + 1) / 2)
        elif wt.startswith('norm'):
            V = sps.norm.ppf(u)
        else:
            raise StataError(f'weighttype({wt}) not supported', 198)
        V[:, 0] = 1.0

    def pval(c0, both=False):
        yr = y - xj * c0
        if p.opts.has('nonull'):
            bh = XXi @ (X.T @ yr)
            f, e = X @ bh, yr - X @ bh
            t0 = tstat(yr[:, None])[0]
            tb = tstat((f - xj * bh[j])[:, None] + e[:, None] * V[gid])
        else:
            f = PO(yr)
            e = yr - f
            t0 = tstat(yr[:, None])[0]
            tb = tstat(f[:, None] + e[:, None] * V[gid])
        pv = float(np.mean(np.abs(tb) > abs(t0) + 1e-9)) if True else 0
        return (pv, t0) if both else pv
    pv, t0 = pval(b0, True)
    bh = float(a @ y)
    se = abs(bh / tstat(y[:, None])[0]) if bh else 1.0
    lv = float(p.opts.get('level') or ip.level)
    al = 1 - lv / 100
    ci = []
    if not p.opts.has('noci'):
        for sg in (-1, 1):
            lo, hi = bh, bh + sg * 2 * se
            it = 0
            while pval(hi) > al and it < 40:
                hi = bh + (hi - bh) * 1.6
                it += 1
            for _ in range(35):
                mid = (lo + hi) / 2
                if pval(mid) > al:
                    lo = mid
                else:
                    hi = mid
            ci.append((lo + hi) / 2 if it < 40 else np.nan)
    ip.txt(f'\n{"Wild" if clv else "Wild"} bootstrap{"-t" if True else ""}, null {"not " if p.opts.has("nonull") else ""}imposed, {comma_int(V.shape[1])} replications, {"Wald" if False else "t"} test'
           + (f', bootstrap clustering by {clv}, {wt.capitalize()} weights' if clv else f', {wt.capitalize()} weights') + (' (all sign combinations)' if full else '') + f':\n  {nm} = {g_fmt(b0).strip()}\n\n')
    df = G - 1 if clv else n - k - dfa
    ip.txt(f'{f"t({df})":>28} = ')
    ip.res(f'{t0:>9.4f}\n')
    ip.txt(f'{"Prob>|t|":>28} = ')
    ip.res(f'{pv:>9.4f}\n')
    if ci:
        ip.txt(f'\n{lv:g}% confidence set for null hypothesis expression: [{g_fmt(ci[0], 9).strip()}, {g_fmt(ci[1], 9).strip()}]\n')
    ip.set_r(scalars={'p': pv, 't': t0, 'reps': V.shape[1], 'NBootClust': G, 'b': bh, 'df_r': df}, matrices={'CI': E.Matrix(np.array([ci]), ['r1'], ['lo', 'hi'])} if ci else None)


@command('psacalc')
def cmd_psacalc(ip, cmd, rest, by):
    """Oster (2019): degree of selection (delta) or bias-adjusted coefficient (beta) after regress/areg/reghdfe."""
    p = parse_command(rest)
    what, x = p.body.split()
    est = ip.est
    if est is None:
        raise StataError('last estimates not found', 301)
    d = ip.data
    m = est['sample']
    nm = ip.match_coef(x)
    if nm is None:
        raise StataError(f'{x} not found', 111)
    rmax = float(p.opts.get('rmax', 2) or 1.0)
    y = depvar_values(ip, d, est['depvar'])[1][m]
    xv = d.cols[d.resolve(x)][m]
    mc = split_top(p.opts.get('mcontrol', 2) or '')
    cols = [c for c in build_design(ip, d, est['rhs_tokens'], m)[0] if not c.base]
    ctl = [c.values[m] for c in cols if c.name != nm]
    M0 = np.column_stack([np.ones(len(y))] + [c.values[m] for c in cols if c.name in mc])
    MC = np.column_stack([np.ones(len(y))] + ctl)
    if est['cmd'] in ('areg', 'reghdfe'):
        hd = Absorber(ip, d, est['macros'].get('absvars', ''), None)
        hd.fit_mask(m, singletons=False)
        dem = lambda v: hd.demean(v)
    else:
        dem = lambda v: v
    r = lambda v, Z: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]
    b_t = float(est['b'][est['names'].index(nm)])
    R_t = float(est['scalars']['r2'])
    X0 = np.column_stack([M0, xv])
    b_o = float(np.linalg.lstsq(X0, y, rcond=None)[0][-1])
    y_m = r(y, M0)
    R_o = 1 - np.sum(r(y, X0) ** 2) / np.sum((y - y.mean()) ** 2) if not mc else 1 - np.sum(r(y, X0) ** 2) / np.sum((y - y.mean()) ** 2)
    sy = np.var(y, ddof=1)
    sx = np.var(r(xv, M0), ddof=1)
    tx = np.var(r(dem(xv), np.column_stack([np.ones(len(y))] + [dem(c) for c in ctl]) if ctl else MC), ddof=1)
    _ = y_m
    beta0 = float(p.opts.get('beta') or 0)
    delta = float(p.opts.get('delta') or 1)
    dr, dm, db = (R_t - R_o) * sy, (rmax - R_t) * sy, b_o - b_t
    if what == 'delta':
        k = b_t - beta0
        num = k * dr * tx + k * sx * tx * db ** 2 + 2 * k ** 2 * (tx * db * sx) + k ** 3 * (tx * sx - tx ** 2)
        den = dm * db * sx + k * dm * (sx - tx) + k ** 2 * (tx * db * sx) + k ** 3 * (tx * sx - tx ** 2)
        out = num / den
    else:
        # solutions of the cubic (quadratic when delta = 1) in the bias nu = b_t - beta
        A3 = (delta - 1) * (tx * sx - tx ** 2)
        A2 = tx * db * sx * (delta - 2)
        A1 = delta * dm * (sx - tx) - dr * tx - sx * tx * db ** 2
        A0 = delta * dm * db * sx
        rt = np.roots([A3, A2, A1, A0] if abs(A3) > 1e-12 * abs(A2 or 1) else [A2, A1, A0])
        rt = rt[np.abs(rt.imag) < 1e-8 * (1 + np.abs(rt.real))].real
        cand = b_t - rt
        ok = [c for c in cand if np.sign(b_t - c) == np.sign(b_o - b_t) or len(cand) == 1] or list(cand)
        out = min(ok, key=lambda c: abs(c - b_t))
    ip.txt(f'\n{"---- Bound Estimate ----":>42}\n{"-" * 13}+{"-" * 40}\n{what:>12} |')
    ip.res(f'{out:>15.5f}\n')
    ip.txt('-' * 13 + '+' + '-' * 40 + '\n\n---- Inputs from Regressions ----\n' + f'{"":>12} |{"Coeff.":>18}{"R-Squared":>15}\n' + '-' * 13 + '+' + '-' * 40 + f'\nUncontrolled |{b_o:>18.5f}{R_o:>15.3f}\nControlled   |{b_t:>18.5f}{R_t:>15.3f}\n' + '-' * 13 + '+' + '-' * 40 + f'\n\n---- Other Inputs ----\nR_max{"":>7} | {rmax:.3f}\n{"Beta" if what == "delta" else "Delta":<12} | {beta0 if what == "delta" else delta:.3f}\n')
    ip.set_r(scalars={what: out, 'output': out, 'rmax': rmax, 'beta_o': b_o, 'beta_t': b_t, 'r_o': R_o, 'r_t': R_t})


@command('oaxaca')
def cmd_oaxaca(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    g = d.resolve(p.opts.get('by') or '')
    yv, y0 = depvar_values(ip, d, toks[0])
    m = ip.mark(p) & ~np.isnan(y0) & ~np.isnan(d.cols[g])
    cols, m = build_design(ip, d, toks[1:], m)
    cols = [c for c in cols if not c.base]
    lv = np.unique(d.cols[g][m])
    if len(lv) != 2:
        raise StataError('by() must identify two groups', 420)
    if p.opts.has('swap'):
        lv = lv[::-1]
    names = [c.name for c in cols] + ['_cons']
    X = np.column_stack([c.values[m] for c in cols] + [np.ones(int(m.sum()))])
    y, G = y0[m], d.cols[g][m]
    B, V, M, VM, ns = [], [], [], [], []
    pooled = p.opts.has('pooled') or p.opts.has('omega')
    rb = p.opts.has('robust', 1) or parse_vce(p.opts)[0] != 'ols' or pooled      # oaxaca combines the models with suest: always robust
    for l in lv:
        s = G == l
        A, b_ = X[s], y[s]
        XXi = np.linalg.inv(A.T @ A)
        b = XXi @ A.T @ b_
        e = b_ - A @ b
        n, k = A.shape
        B.append(b)
        V.append(XXi * (e @ e) / (n - k) if not rb else sandwich(None, A * e[:, None], XXi) * n / (n - k))
        M.append(A.mean(0))
        VM.append(np.cov(A.T) / n if not p.opts.has('fixed') else np.zeros((k, k)))
        ns.append(n)
    k = len(names)
    th = np.r_[B[0], B[1], M[0], M[1]]
    S = np.zeros((4 * k,) * 2)
    for i, Q in enumerate(V + VM):
        S[i * k:(i + 1) * k, i * k:(i + 1) * k] = Q
    wtx = p.opts.get('weight')
    if pooled:
        A = np.column_stack([X, (G == lv[0]).astype(float)]) if p.opts.has('pooled') else X
        XXi = np.linalg.inv(A.T @ A)
        bs = XXi @ A.T @ y
        e = y - A @ bs
        th = np.r_[th, bs[:k]]
        S = np.block([[S, np.zeros((4 * k, k))], [np.zeros((k, 5 * k))]])
        IF = np.zeros((len(y), 3 * k))                    # joint sandwich of the two groups and the pooled model
        for i, l in enumerate(lv):
            s = G == l
            IF[s, i * k:(i + 1) * k] = (X[s] * (y[s] - X[s] @ B[i])[:, None]) @ np.linalg.inv(X[s].T @ X[s])
        IF[:, 2 * k:] = ((A * e[:, None]) @ XXi)[:, :k]
        ix = np.r_[0:2 * k, 4 * k:5 * k]
        S[np.ix_(ix, ix)] = IF.T @ IF * len(y) / (len(y) - 1)

    def f(q):
        b1, b2, m1, m2 = q[:k], q[k:2 * k], q[2 * k:3 * k], q[3 * k:4 * k]
        a, b = m1 @ b1, m2 @ b2
        o = [a, b, a - b]
        if wtx is None and not pooled:
            det = [(m1 - m2) * b2, m2 * (b1 - b2), (m1 - m2) * (b1 - b2)]
        else:
            if pooled:
                bs = q[4 * k:]
            else:
                w = [float(z) for z in wtx.split()]
                w = np.array(w * k if len(w) == 1 else w + [w[-1]] * (k - len(w)))
                bs = w * b1 + (1 - w) * b2
            det = [(m1 - m2) * bs, m1 * (b1 - bs) + m2 * (bs - b2)]
        return np.r_[o, [z.sum() for z in det], np.concatenate(det)]
    b = f(th)
    J = np.column_stack([(f(th + e) - f(th - e)) / (2 * h) for e, h in ((np.eye(len(th))[j] * hh, hh) for j, hh in enumerate(1e-5 * np.maximum(np.abs(th), 1e-3)))])
    VV = J @ S @ J.T
    parts = ['endowments', 'coefficients', 'interaction'] if wtx is None and not pooled else ['explained', 'unexplained']
    nm = ['overall:group_1', 'overall:group_2', 'overall:difference'] + [f'overall:{q}' for q in parts] + [f'{q}:{c}' for q in parts for c in names]
    if p.opts.has('nodetail'):
        q = 3 + len(parts)
        nm, b, VV = nm[:q], b[:q], VV[:q, :q]
    keep = [i for i in range(len(nm)) if VV[i, i] > 1e-300 or i < 3 + len(parts)]
    est = posted([nm[i] for i in keep], b[keep], VV[np.ix_(keep, keep)], m, N=len(y), cmd='oaxaca', depvar=yv)
    est['macros']['vcetype'] = 'Robust' if rb else ''

    def replay(ip_):
        ip_.txt(f'\n{"Blinder–Oaxaca decomposition":<48}Number of obs     = {comma_int(len(y)):>10}\n{"":<50}Model           = {"linear":>10}\n')
        for i, l in enumerate(lv):
            ip_.txt(f'{f"Group {i + 1}: {g} = {num_to_macro(l)}":<50}N of obs {i + 1}      = {comma_int(ns[i]):>10}\n')
        ip_.txt('\n')
        show_eqs(ip_, est, robust='Robust' if rb else None)
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


# ================================================================ binscatter
@command('binscatter', 'binscatter2')
def cmd_binscatter(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = d.expand_varlist(split_top(p.body))
    ys, xv = v[:-1], v[-1]
    byv = p.opts.get('by')
    byv = d.resolve(byv) if byv else None
    m = ip.mark(p)
    ctl = split_top(p.opts.get('controls', 4) or '')
    for q in v + ([byv] if byv else []):
        m &= ~np.isnan(d.cols[q])
    cc, m = build_design(ip, d, ctl, m) if ctl else ([], m)
    ab = p.opts.get('absorb', 1)
    if ab:
        hd = Absorber(ip, d, ab)
        m = hd.fit_mask(m, singletons=False)
    nq = int(float(p.opts.get('nquantiles', 1) or 20))
    x = d.cols[xv][m].copy()
    Y = [d.cols[q][m].copy() for q in ys]
    if ctl or ab:
        Z = np.column_stack([np.ones(len(x))] + [c.values[m] for c in cc if not c.base])

        def res(a):
            A = np.column_stack([a, Z[:, 1:]])
            R = hd.demean(A) if ab else A - A.mean(0)
            r = R[:, 0] - (R[:, 1:] @ np.linalg.lstsq(R[:, 1:], R[:, 0], rcond=None)[0] if R.shape[1] > 1 else 0)
            return r + a.mean()
        x, Y = res(x), [res(a) for a in Y]
    lt = (p.opts.get('linetype', 5) or 'lfit')
    from .cmds_data import _stata_pctile
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    fig = Figure(ip)
    pal = ['navy', 'maroon', 'forest_green', 'dkorange', 'teal', 'cranberry']
    gb = d.cols[byv][m] if byv else np.zeros(len(x))
    i = 0
    mult = len(ys) > 1 or byv
    for l in np.unique(gb):
        s = gb == l
        xs = x[s]
        cuts = np.array([_stata_pctile(xs, 100 * k / nq) for k in range(1, nq)])
        bi = np.searchsorted(cuts, xs, side='left') if not p.opts.has('discrete') else grp.codes([xs])
        for yv, a in zip(ys, Y):
            aa = a[s]
            n_ = np.bincount(bi)
            ok = n_ > 0
            mx, my = np.bincount(bi, weights=xs)[ok] / n_[ok], np.bincount(bi, weights=aa)[ok] / n_[ok]
            col = stata_color(pal[i % len(pal)])
            lab = ' '.join(([d.varlab.get(yv, yv)] if len(ys) > 1 else []) + ([d.value_text(byv, l) or f'{byv}={num_to_macro(l)}'] if byv else [])) or None
            fig.ax.scatter(mx, my, s=26, color=col, label=lab, zorder=3)
            if lt.startswith('connect'):
                fig.ax.plot(mx, my, color=col, lw=1.2)
            elif not lt.startswith('none'):
                dg = 2 if lt.startswith('qf') else 1
                c = np.polyfit(xs, aa, dg)
                g_ = np.linspace(mx.min(), mx.max(), 100)
                fig.ax.plot(g_, np.polyval(c, g_), color=stata_color('maroon') if not mult else col, lw=1.3)
            i += 1
    if mult:
        fig.ax.legend(fontsize=8, frameon=False)
    fig.set_default_titles(xtitle=d.varlab.get(xv, xv), ytitle=d.varlab.get(ys[0], ys[0]) if len(ys) == 1 else '')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


_ = right_lines
