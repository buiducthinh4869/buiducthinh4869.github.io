"""More regression commands: quantile, glm, nl, gmm, systems, anova, constrained and robust regression, smoothing, lasso."""
import itertools
import math
import re

import numpy as np
from scipy import stats as sps
from scipy import special as spc

from . import expr as E
from . import grp
from .design import coef_table, right_lines, build_design, Col, mark_collinear
from .errors import StataError
from .estim import (prepare_linear, assemble, detect_omitted, full_bV, wald_test, parse_vce, cluster_ids, cluster_mask, sandwich, group_sums, MultiId,
                    _predict_linear, _store_rhs, get_weights, depvar_values, _anova_header)
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .interp import command, alias, canon_coef
from .lang import posted, show_eqs
from .mlcore import Mdl, mdl_predict
from .mlmodels import ParamExpr, _from_opt, param_table
from .syntax import parse_command, split_top, find_top, Options, parse_numlist

alias('anova', 'an', 'ano', 'anov')


def _prep(ip, rest, cons_ok=True):
    p = parse_command(rest)
    toks = split_top(p.body)
    if not toks:
        raise StataError('varlist required', 100)
    d = ip.data
    yv, y, cols, mask, w, wt = prepare_linear(ip, p, d, toks[1:], toks[0])
    vce, clv = parse_vce(p.opts, ('iid', 'opg'), multi=True)
    if clv:
        mask = cluster_mask(d, clv, mask)
        cols, _ = build_design(ip, d, toks[1:], mask)
    Xall, names, info = assemble(cols, mask, cons=not p.opts.has('noconstant', 4))
    act = detect_omitted(Xall, info, cons=not p.opts.has('noconstant', 4))
    return p, d, toks, yv, y[mask], cols, mask, w[mask] if w is not None else None, wt, Xall, info, act, vce, clv


def _install(ip, est, toks, cols, replay):
    est['replay'] = replay
    if 'predict' not in est:
        est['predict'] = lambda ip_, kind, m_: _predict_linear(ip_, est, kind)
    _store_rhs(est, toks[1:], cols, ip.data)
    ip.set_estimation(est)
    replay(ip)


# ================================================================ quantile regression
def qreg_fit(X, y, q, w=None):
    """Exact solution of the quantile-regression linear programme (dual form, HiGHS)."""
    from scipy.optimize import linprog
    n, k = X.shape
    ww = np.ones(n) if w is None else w
    r = linprog(-y, A_eq=X.T, b_eq=np.zeros(k), bounds=np.column_stack([(q - 1) * ww, q * ww]), method='highs')
    if r.status != 0:
        raise StataError('convergence not achieved', 430)
    b = -np.asarray(r.eqlin.marginals)
    # refine on the interpolated points
    e = y - X @ b
    i = np.argsort(np.abs(e))[:k]
    if np.linalg.matrix_rank(X[i]) == k:
        b2 = np.linalg.solve(X[i], y[i])
        chk = lambda bb: float(np.sum(ww * np.where(y - X @ bb >= 0, q, q - 1) * (y - X @ bb)))
        if chk(b2) <= chk(b) + 1e-9 * (1 + abs(chk(b))):
            b = b2
    return b


def hall_sheather(n, q, alpha=0.05):
    x = sps.norm.ppf(q)
    f = sps.norm.pdf(x)
    return n ** (-1 / 3) * sps.norm.ppf(1 - alpha / 2) ** (2 / 3) * (1.5 * f ** 2 / (2 * x ** 2 + 1)) ** (1 / 3)


@command('qreg')
def cmd_qreg(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    q = float(p.opts.get('quantile', 1) or 0.5)
    q = q / 100 if q >= 1 else q
    if vce == 'cluster':
        raise StataError('vce(cluster) not allowed with qreg; use vce(bootstrap, cluster())', 198)
    X = Xall[:, act]
    n, k = X.shape
    b = qreg_fit(X, y, q, w)
    e = y - X @ b
    ww = np.ones(n) if w is None else w
    rho = lambda u: np.where(u >= 0, q, q - 1) * u
    smin = float(np.sum(ww * rho(e)))
    raw = np.sort(y)[max(int(n * q + 1e-9), 1) - 1] if w is None else qreg_fit(np.ones((n, 1)), y, q, w)[0]     # Stata reports this order statistic
    sraw = float(np.sum(ww * rho(y - raw)))
    h = hall_sheather(n, q)
    lo, hi = max(q - h, 1e-3), min(q + h, 1 - 1e-3)
    bl, bh = qreg_fit(X, y, lo, w), qreg_fit(X, y, hi, w)
    XXi = np.linalg.inv(X.T @ (X * ww[:, None]))
    if vce == 'robust':
        den = X @ (bh - bl)
        f = np.where(den > 0, (hi - lo) / np.where(den > 0, den, 1), 0)
        D1 = np.linalg.inv(X.T @ (X * (f * ww)[:, None]))
        psi = (q - (e < 0)) * ww
        V = D1 @ (X.T @ (X * (q * (1 - q) * ww ** 2)[:, None])) @ D1
        _ = psi
        sp = 1 / np.mean(f)
    else:
        xb = np.average(X, axis=0, weights=ww)
        sp = float(xb @ (bh - bl)) / (hi - lo)
        V = q * (1 - q) * sp ** 2 * XXi
    B, VV = full_bV(Xall.shape[1], act, b, V)
    dfr = n - k
    names = [c.name for c in info]
    est = {'names': names, 'b': B, 'V': VV, 'colinfo': info, 'df_r': dfr, 'depvar': yv, 'sample': mask, 'cmd': 'qreg', 'stat': 't', 'vce': vce,
           'scalars': {'N': n, 'q': q, 'q_v': raw, 'sum_adev': 2 * smin, 'sum_rdev': 2 * sraw, 'r2_p': 1 - smin / sraw, 'df_r': dfr, 'df_m': k - 1, 'f_r': 1 / sp, 'sparsity': sp, 'bwidth': h},
           'macros': {'cmd': 'qreg', 'depvar': yv, 'title': 'Median regression' if q == 0.5 else f'{g_fmt(q).strip()} Quantile regression', 'vcetype': 'Robust' if vce == 'robust' else ''}}

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, [est['macros']['title'], f'  Raw sum of deviations {g_fmt(sraw, 8)} (about {g_fmt(raw, 8)})', f'  Min sum of deviations {g_fmt(smin, 8)}'],
                    [('Number of obs', comma_int(n)), None, ('Pseudo R2', f'{1 - smin / sraw:.4f}')])
        ip_.txt('\n')
        coef_table(ip_, est, 't', robust='Robust' if vce == 'robust' else None)
    _install(ip, est, toks, cols, replay)


@command('sqreg', 'bsqreg', 'iqreg')
def cmd_sqreg(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    qs = [float(t) for t in (p.opts.get('quantiles', 1) or ('.5' if cmd != 'iqreg' else '.25 .75')).replace(',', ' ').split()]
    qs = [q / 100 if q >= 1 else q for q in qs]
    reps = int(float(p.opts.get('reps', 1) or 20))
    if p.opts.get('seed'):
        ip.dispatch(f'set seed {p.opts.get("seed")}')
    X = Xall[:, act]
    n, k = X.shape
    b = np.concatenate([qreg_fit(X, y, q) for q in qs])
    B = []
    while len(B) < reps:
        ii = np.floor(ip.mt.random(n) * n).astype(int)
        if np.linalg.matrix_rank(X[ii]) < k:
            continue
        B.append(np.concatenate([qreg_fit(X[ii], y[ii], q) for q in qs]))
    V = np.cov(np.array(B).T)
    base = [info[j].name for j in act]
    if cmd == 'iqreg':
        R = np.hstack([-np.eye(k), np.eye(k)])
        b, V = R @ b, R @ V @ R.T
        names = base
        title = f'{g_fmt(qs[1]).strip()}-{g_fmt(qs[0]).strip()} Interquantile regression'
    elif cmd == 'bsqreg':
        names, title = base, 'Median regression, bootstrap SEs' if qs[0] == 0.5 else f'{g_fmt(qs[0]).strip()} Quantile regression, bootstrap SEs'
    else:
        names, title = [f'q{num_to_macro(round(100 * q, 6)).replace(".", "_")}:{c}' for q in qs for c in base], 'Simultaneous quantile regression'
    est = posted(names, b, np.atleast_2d(V), mask, df_r=n - k, depvar=yv, N=n, cmd=cmd)
    est['macros']['vcetype'] = 'Bootstrap'
    r2 = []
    for i, q in enumerate(qs):
        if cmd == 'iqreg':
            break
        e = y - X @ b[i * k:(i + 1) * k]
        r = y - qreg_fit(np.ones((n, 1)), y, q)[0]
        r2.append(1 - np.sum(np.where(e >= 0, q, q - 1) * e) / np.sum(np.where(r >= 0, q, q - 1) * r))
    est['scalars'].update(reps=reps)

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, [title, f'  bootstrap({reps}) SEs'], [('Number of obs', comma_int(n))] + [(f'{g_fmt(q).strip()} Pseudo R2', f'{x:.4f}') for q, x in zip(qs, r2)])
        ip_.txt('\n')
        show_eqs(ip_, est, robust='Bootstrap')
    est['mdl'] = Mdl([(toks[1:], any(c.kind == 'cons' for c in info), None, i * k, (i + 1) * k, base, None) for i in range(1 if cmd != 'sqreg' else len(qs))], [],
                     {'xb': (lambda e, c, a: e[0], 'Linear prediction')}, 'xb')
    est['predict'] = lambda ip_, kind, m_: mdl_predict(ip_, est, kind, None)
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


# ================================================================ glm
def _families(fam, link, y):
    f = (fam or 'gaussian').split()
    nm, arg = f[0].lower(), (f[1] if len(f) > 1 else None)
    full = next((x for x in ('gaussian', 'igaussian', 'binomial', 'poisson', 'nbinomial', 'gamma', 'bernoulli') if x.startswith(nm) and len(nm) >= (2 if x != 'gaussian' else 3)), None)
    full = {'normal': 'gaussian', 'bernoulli': 'binomial', 'nb': 'nbinomial'}.get(nm, {'bernoulli': 'binomial'}.get(full, full))
    if full is None:
        raise StataError(f'unknown family {fam}', 198)
    lk = (link or {'gaussian': 'identity', 'binomial': 'logit', 'poisson': 'log', 'nbinomial': 'log', 'gamma': 'reciprocal', 'igaussian': 'power -2'}[full]).split()
    ln = next((x for x in ('identity', 'log', 'logit', 'probit', 'cloglog', 'loglog', 'power', 'reciprocal', 'opower', 'nbinomial', 'logc') if x.startswith(lk[0]) and len(lk[0]) >= min(3, len(x))), None)
    if ln == 'reciprocal':
        ln, lk = 'power', ['power', '-1']
    pw = float(lk[1]) if len(lk) > 1 else 1.0
    L = {'identity': (lambda m: m, lambda e: e, lambda e: np.ones_like(e), 'Identity', 'u'),
         'log': (np.log, np.exp, np.exp, 'Log', 'ln(u)'),
         'logit': (spc.logit, spc.expit, lambda e: spc.expit(e) * spc.expit(-e), 'Logit', 'ln(u/(1-u))'),
         'probit': (spc.ndtri, spc.ndtr, sps.norm.pdf, 'Probit', 'invnorm(u)'),
         'cloglog': (lambda m: np.log(-np.log1p(-m)), lambda e: -np.expm1(-np.exp(e)), lambda e: np.exp(e - np.exp(e)), 'Complementary log-log', 'ln(-ln(1-u))'),
         'loglog': (lambda m: -np.log(-np.log(m)), lambda e: np.exp(-np.exp(-e)), lambda e: np.exp(-e - np.exp(-e)), 'Log-log', '-ln(-ln(u))'),
         'power': ((lambda m: m ** pw), (lambda e: np.abs(e) ** (1 / pw)), (lambda e: np.abs(e) ** (1 / pw - 1) / pw), f'Power({g_fmt(pw).strip()})' if pw != -1 else 'Reciprocal', f'u^({g_fmt(pw).strip()})' if pw != -1 else '1/u')}.get(ln)
    if L is None:
        raise StataError(f'link({link}) not supported', 198)
    k = float(arg) if arg and full == 'nbinomial' else 1.0
    m = arg if full == 'binomial' else None
    xl = lambda a, b: spc.xlogy(a, a / b)
    F = {'gaussian': (lambda u: np.ones_like(u), lambda y, u, m_: (y - u) ** 2, 'Gaussian', '1'),
         'poisson': (lambda u: u, lambda y, u, m_: 2 * (xl(y, u) - (y - u)), 'Poisson', 'u'),
         'binomial': (lambda u: u * (1 - u), lambda y, u, m_: 2 * m_ * (xl(y, u) + xl(1 - y, 1 - u)), 'Bernoulli' if m is None else 'Binomial', 'u*(1-u)'),
         'gamma': (lambda u: u ** 2, lambda y, u, m_: -2 * (np.log(y / u) - (y - u) / u), 'Gamma', 'u^2'),
         'igaussian': (lambda u: u ** 3, lambda y, u, m_: (y - u) ** 2 / (u ** 2 * y), 'Inverse Gaussian', 'u^3'),
         'nbinomial': (lambda u: u + k * u ** 2, lambda y, u, m_: 2 * (xl(y, u) - (y + 1 / k) * np.log((1 + k * y) / (1 + k * u))), 'Neg. Binomial', f'u+({g_fmt(k).strip()})u^2')}[full]
    return full, k, m, L, F, ln


@command('glm')
def cmd_glm(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    full, k_nb, mvar, L, F, lname = _families(p.opts.get('family', 1), p.opts.get('link', 1), y)
    g, gi, dgi, Ln, Lf = L
    var, dev, Fn, Ff = F
    X = Xall[:, act]
    n, k = X.shape
    m = np.ones(n)
    if mvar:
        m = np.full(n, float(mvar)) if re.match(r'^[\d.]+$', mvar) else d.cols[d.resolve(mvar)][mask]
        y = y / m
    if full == 'binomial' and mvar is None:
        if np.any((y < 0) | (y > 1)) or True and not np.all((y >= 0) & (y <= 1)):
            y = (y != 0).astype(float)
    if full in ('gamma', 'igaussian') and np.any(y <= 0):
        raise StataError('dependent variable must be positive', 459)
    off = 0.0
    for o in ('offset', 'exposure'):
        a = p.opts.get(o, 3)
        if a:
            v = d.cols[d.resolve(a)][mask]
            off = v if o == 'offset' else np.log(v)
    pw = np.ones(n) if w is None else w
    if wt == 'aweight':
        pw = pw * n / pw.sum()
    ybar = np.average(y, weights=pw * m)
    mu = (y + 0.5) / 2 if full == 'binomial' and mvar is None else ((y * m + 0.5) / (m + 1) if full == 'binomial' else (y + ybar) / 2 if full != 'gaussian' else y * 0 + ybar)
    if full == 'poisson' or full == 'nbinomial':
        mu = np.maximum(mu, 1e-3)
    eta = g(mu) if np.ndim(g(mu)) else np.full(n, g(mu))
    b = None
    last = np.inf
    for it in range(300):
        dm = dgi(eta)
        W = pw * m * dm ** 2 / var(mu)
        z = eta - off + (y - mu) / dm
        A = X.T @ (X * W[:, None])
        bn = np.linalg.solve(A, X.T @ (W * z))
        s = 1.0
        while True:
            bb = bn if b is None else b + s * (bn - b)
            eta = X @ bb + off
            mu = gi(eta)
            if full == 'binomial':
                mu = np.clip(mu, 1e-15, 1 - 1e-15)
            with np.errstate(all='ignore'):
                D = float(np.sum(pw * dev(y, mu, m)))
            if (np.isfinite(D) and (D <= last + 1e-7 * (abs(last) if np.isfinite(last) else 1) or b is None) and (full in ('gaussian',) or np.all(mu > 0))) or s < 1e-8:
                break
            s /= 2
        ch = np.max(np.abs(bb - b)) if b is not None else np.inf
        b = bb
        if abs(last - D) < 1e-13 * (abs(D) + 1e-8) or ch < 1e-12 * (1 + np.max(np.abs(b))):
            break
        last = D
    N = int(pw.sum()) if wt == 'fweight' else n
    dfr = N - k
    P = float(np.sum(pw * m * (y - mu) ** 2 / var(mu)))
    canon = {('gaussian', 'identity'), ('poisson', 'log'), ('binomial', 'logit')}
    phi = 1.0 if full in ('poisson', 'binomial', 'nbinomial') else P / dfr
    sc = p.opts.get('scale', 3)
    if sc is not None:
        phi = P / dfr if sc in ('x2', 'X2') else (D / dfr if sc == 'dev' else float(sc))
    dm = dgi(eta)
    # observed information (equals expected for canonical links)
    score = pw * m * (y - mu) * dm / var(mu)
    if (full, lname) in canon or p.opts.has('irls') or full == 'gamma' and Ln == 'Reciprocal':
        Hw = pw * m * dm ** 2 / var(mu)
    else:
        h = 1e-5 * (1 + np.abs(eta))
        f = lambda e_: pw * m * (y - gi(e_)) * dgi(e_) / var(gi(e_))
        Hw = -(f(eta + h) - f(eta - h)) / (2 * h)
    A = np.linalg.inv(X.T @ (X * Hw[:, None]))
    V = A * phi
    Gc, cname = None, ''
    if wt == 'pweight' and vce == 'ols':
        vce = 'robust'
    if vce == 'cluster':
        gid, cname = cluster_ids(d, clv, mask)
        Gc = int(gid.max()) + 1
        V = sandwich(None, X * score[:, None], A, gid) * Gc / (Gc - 1)
    elif vce == 'robust':
        V = sandwich(None, X * score[:, None], A) * N / (N - 1)
    # log likelihood
    Y = y * m
    if full == 'gaussian':
        ll = -0.5 * float(np.sum(pw * ((y - mu) ** 2 / (D / N) + math.log(2 * math.pi * D / N))))
    elif full == 'poisson':
        ll = float(np.sum(pw * (y * np.log(mu) - mu - spc.gammaln(y + 1))))
    elif full == 'binomial':
        ll = float(np.sum(pw * (spc.gammaln(m + 1) - spc.gammaln(Y + 1) - spc.gammaln(m - Y + 1) + spc.xlogy(Y, mu) + spc.xlogy(m - Y, 1 - mu))))
    elif full == 'gamma':
        ll = float(np.sum(pw * (-y / mu + np.log(1 / mu))))
    elif full == 'nbinomial':
        ik = 1 / k_nb
        ll = float(np.sum(pw * (spc.gammaln(y + ik) - spc.gammaln(y + 1) - spc.gammaln(ik) + y * np.log(k_nb * mu / (1 + k_nb * mu)) - ik * np.log1p(k_nb * mu))))
    else:
        ph = D / N
        ll = float(np.sum(pw * -0.5 * ((y - mu) ** 2 / (y * mu ** 2 * ph) + np.log(ph * y ** 3) + math.log(2 * math.pi))))
    B, VV = full_bV(Xall.shape[1], act, b, V)
    aic, bic = (-2 * ll + 2 * k) / N, D - dfr * math.log(N)
    rob = 'Robust' if vce in ('robust', 'cluster') else ('OIM' if True else '')
    est = {'names': [c.name for c in info], 'b': B, 'V': VV, 'colinfo': info, 'df_r': None, 'depvar': yv, 'sample': mask, 'cmd': 'glm', 'stat': 'z', 'vce': vce,
           'scalars': {'N': N, 'll': ll, 'deviance': D, 'deviance_p': P, 'dispers': D / dfr, 'dispers_p': P / dfr, 'phi': phi, 'aic': aic, 'bic': bic, 'df': dfr, 'df_m': k - 1, 'k': k, 'rank': k},
           'macros': {'cmd': 'glm', 'depvar': yv, 'title': 'Generalized linear models', 'family': Fn, 'link': Ln, 'vcetype': rob, 'wtype': wt or '', 'wexp': f'= {p.weight[1]}' if p.weight else ''}}
    ef = p.opts.has('eform') or p.opts.has('irr') or p.opts.has('or')

    def replay(ip_):
        ip_.txt('\n')

        def r(a, k_, v):
            ip_.txt(f'{a:<51}{k_:<16}= ')
            ip_.res(f'{v:>10}\n')
        r('Generalized linear models', 'Number of obs', comma_int(N))
        r('Optimization     : ML', 'Residual df', comma_int(dfr))
        r('', 'Scale parameter', g_fmt(phi, 9))
        r(f'Deviance         = {g_fmt(D, 12):>12}', '(1/df) Deviance', g_fmt(D / dfr, 9))
        r(f'Pearson          = {g_fmt(P, 12):>12}', '(1/df) Pearson ', g_fmt(P / dfr, 9))
        ip_.txt(f'\nVariance function: V(u) = {Ff:<24} [{Fn}]\nLink function    : g(u) = {Lf:<24} [{Ln}]\n\n')
        r('', 'AIC            ', g_fmt(aic, 9))
        r(f'Log likelihood   = {g_fmt(ll, 12):>12}', 'BIC            ', g_fmt(bic, 9))
        ip_.txt('\n')
        if Gc:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(Gc)} clusters in {cname})":>78}\n')
        lab = {'logit': 'Odds ratio', 'log': 'IRR'}.get(lname, 'exp(b)')
        from .models import _eform_head
        coef_table(ip_, est, 'z', robust=rob, eform=ef, colhead=_eform_head(lab, True) if ef else None)
    lv = {}
    est['mdl'] = Mdl([(toks[1:], any(c.kind == 'cons' for c in info), None if np.ndim(off) == 0 else _full(d, mask, off), 0, len(info), [c.name for c in info], lv)], [],
                     {'mu': (lambda e, c, a: gi(e[0]), f'Predicted mean {yv}'), 'xb': (lambda e, c, a: e[0], 'Linear prediction'), 'eta': (lambda e, c, a: e[0], 'Linear prediction')}, 'mu')
    est['scores'] = (X * score[:, None] / phi, list(act))
    est['bread'] = (A * phi, None)

    def pred(ip_, kind, m_):
        if kind in ('response', 'resid', 'residuals', 'pearson', 'deviance', 'anscombe'):
            yy = depvar_values(ip_, ip_.data, yv)[1]
            mm = mdl_predict(ip_, est, 'mu', None)
            if kind == 'pearson':
                return (yy - mm) / np.sqrt(var(mm))
            if kind == 'deviance':
                return np.sign(yy - mm) * np.sqrt(np.maximum(dev(yy, mm, 1.0), 0))
            return yy - mm
        return mdl_predict(ip_, est, kind, None)
    est['predict'] = pred
    _install(ip, est, toks, cols, replay)
    est['mdl'].eqs[0] = est['mdl'].eqs[0][:6] + (est['levels'],)


def _full(d, mask, v):
    o = np.full(d.n, np.nan)
    o[mask] = v
    return o


# ================================================================ nl
@command('nl')
def cmd_nl(ip, cmd, rest, by):
    s = rest.strip()
    depth, k = 0, None
    for i, c in enumerate(s):
        depth += c == '('
        depth -= c == ')'
        if depth == 0:
            k = i
            break
    ex, tail = s[1:k], s[k + 1:]
    if ':' in ex.split('=')[0] and '{' not in ex.split(':')[0]:
        raise StataError('the built-in functions nl exp3:, log4: ... are not supported; write the expression', 198)
    m = re.match(r'^\s*([A-Za-z_][\w.]*)\s*=\s*(.*)$', ex, re.S)
    if not m:
        raise StataError('invalid nl expression; use nl (y = {b0} + {b1}*x)', 198)
    p = parse_command(tail)
    d = ip.data
    yv, y = depvar_values(ip, d, m.group(1))
    P = ParamExpr(ip, [m.group(2)], _from_opt(ip, p))
    ini = p.opts.get('initial', 2)
    if ini:
        t = ini.replace('=', ' ').split()
        for a, b in zip(t[::2], t[1::2]):
            P.init[a] = float(b)
    mask = ip.mark(p) & ~np.isnan(y)
    for v in re.findall(r'[A-Za-z_]\w*', P.txt[0]):
        if v in d.cols and not d.isstr(v):
            mask &= ~np.isnan(d.cols[v])
    for _, _, cc in P.lin.values():
        for c in cc:
            mask &= ~np.isnan(c.values)
    w, wt = get_weights(ip, p, d)
    if w is not None:
        mask &= ~np.isnan(w)
    vce, clv = parse_vce(p.opts, ('hc2', 'hc3'), multi=True)
    if clv:
        mask = cluster_mask(d, clv, mask)
    yy = y[mask]
    n = len(yy)
    ww = np.ones(n) if w is None else (w[mask] if wt == 'fweight' else w[mask] * n / w[mask].sum())
    N = int(ww.sum()) if wt == 'fweight' else n
    th = np.array([P.init[q] for q in P.params])
    f = lambda t: P.evaluate(t)[mask]

    def jac(t):
        J = []
        for j in range(len(t)):
            h = 1e-5 * max(abs(t[j]), 1e-2)
            e = np.zeros(len(t))
            e[j] = h
            J.append((f(t + e) - f(t - e)) / (2 * h))
        return np.column_stack(J)
    fv = f(th)
    if np.isnan(fv).any():
        raise StataError('starting values invalid or some RHS variables have missing values', 480)
    ssr = float(np.sum(ww * (yy - fv) ** 2))
    lam = 1e-3
    ip.txt(f'Iteration 0:  Residual SS = {g_fmt(ssr, 9)}\n') if not p.opts.has('nolog') else None
    for it in range(1, 501):
        J = jac(th)
        r = yy - f(th)
        A = J.T @ (J * ww[:, None])
        g = J.T @ (ww * r)
        ok = False
        for _ in range(40):
            try:
                st = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-300), g)
            except np.linalg.LinAlgError:
                lam *= 10
                continue
            v = f(th + st)
            s2 = float(np.sum(ww * (yy - v) ** 2)) if not np.isnan(v).any() else np.inf
            if s2 <= ssr * (1 + 1e-14):
                ok = True
                break
            lam *= 10
        if not ok:
            break
        dl = (ssr - s2) / (s2 + 1e-300)
        th, ssr = th + st, s2
        lam = max(lam / 10, 1e-15)
        if not p.opts.has('nolog') and it <= 100:
            ip.txt(f'Iteration {it}:  Residual SS = {g_fmt(ssr, 9)}\n')
        if dl < 1e-13 and np.max(np.abs(st) / (np.abs(th) + 1e-6)) < 1e-7:
            break
    J = jac(th)
    r = yy - f(th)
    ka = len(th)
    AA = J.T @ (J * ww[:, None])
    dd = np.sqrt(np.diag(AA))
    Ai = np.linalg.pinv(AA / np.outer(dd, dd)) / np.outer(dd, dd)
    dfr = N - ka
    # a constant is present if 1 is in the span of the Jacobian
    one = np.ones(n)
    has_c = np.linalg.norm(one - J @ np.linalg.lstsq(J, one, rcond=None)[0]) < 1e-6 * math.sqrt(n) and not p.opts.has('noconstant', 4)
    tss = float(np.sum(ww * (yy - np.average(yy, weights=ww)) ** 2)) if has_c else float(np.sum(ww * yy ** 2))
    s2 = ssr / dfr
    G, cn = None, ''
    if vce == 'cluster':
        gid, cn = cluster_ids(d, clv, mask)
        G = int(gid.max()) + 1
        V = sandwich(None, J * (ww * r)[:, None], Ai, gid) * G / (G - 1) * (N - 1) / (N - ka)
    elif vce == 'robust' or wt == 'pweight':
        V = sandwich(None, J * (ww * r)[:, None], Ai) * N / (N - ka)
    else:
        V = Ai * s2
    dft = G - 1 if G else dfr
    est = posted(P.names(), th, V, mask, df_r=dft, depvar=yv, N=N, cmd='nl')
    dm = ka - (1 if has_c else 0)
    r2 = 1 - ssr / tss
    r2a = 1 - (1 - r2) * (N - (1 if has_c else 0)) / dfr
    est['scalars'].update(rss=ssr, mss=tss - ssr, tss=tss, r2=r2, r2_a=r2a, rmse=math.sqrt(s2), df_m=dm, ll=-0.5 * N * (math.log(2 * math.pi * ssr / N) + 1), k=ka)
    est['macros']['vcetype'] = 'Robust' if vce != 'ols' else ''

    def replay(ip_):
        ip_.txt('\n')
        ip_.txt('      Source |      SS            df       MS\n-------------+----------------------------------    ')
        ip_.txt(f'{"Number of obs":<14}= {comma_int(N):>10}\n')
        ip_.txt(f'       Model |{g_fmt(tss - ssr, 9):>12}{dm:>11}{g_fmt((tss - ssr) / max(dm, 1), 9):>12}   {"R-squared":<14}= {r2:>10.4f}\n')
        ip_.txt(f'    Residual |{g_fmt(ssr, 9):>12}{dfr:>11}{g_fmt(s2, 9):>12}   {"Adj R-squared":<14}= {r2a:>10.4f}\n')
        ip_.txt(f'-------------+----------------------------------    {"Root MSE":<14}= {g_fmt(math.sqrt(s2), 9):>10}\n')
        ip_.txt(f'       Total |{g_fmt(tss, 9):>12}{N - (1 if has_c else 0):>11}{g_fmt(tss / (N - (1 if has_c else 0)), 9):>12}   {"Res. dev.":<14}= {g_fmt(N * (math.log(2 * math.pi * ssr / N) + 1), 9):>10}\n\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {cn})":>78}\n')
        param_table(ip_, est, 'Robust' if vce != 'ols' else None, yv)
        if has_c:
            c0 = [q for q in P.params if np.ptp(J[:, P.params.index(q)]) < 1e-9]
            if c0:
                ip_.txt(f'Note: Parameter {c0[0]} is used as a constant term during estimation.\n')

    def pred(ip_, kind, m_):
        v = P.evaluate(est['b'])
        if kind in (None, '', 'yhat', 'xb'):
            return v
        if kind.startswith('res'):
            return depvar_values(ip_, ip_.data, yv)[1] - v
        raise StataError(f'predict option {kind} not supported after nl', 198)
    est['replay'], est['predict'] = replay, pred
    ip.set_estimation(est)
    replay(ip)


# ================================================================ gmm with residual expressions
@command('gmm')
def cmd_gmm(ip, cmd, rest, by):
    s = rest.strip()
    exs, i = [], 0
    while i < len(s) and s[i] == '(':
        depth = 0
        for j in range(i, len(s)):
            depth += s[j] == '('
            depth -= s[j] == ')'
            if depth == 0:
                break
        exs.append(s[i + 1:j])
        i = j + 1
        while i < len(s) and s[i].isspace():
            i += 1
    if not exs:
        raise StataError('gmm: moment-evaluator programs are not supported; write residual equations in parentheses', 198)
    p = parse_command(s[i:])
    names, texts = [], []
    for q, t in enumerate(exs, 1):
        m = re.match(r'^\s*([A-Za-z_]\w*)\s*:\s*(.*)$', t, re.S)
        names.append(m.group(1) if m and '{' not in m.group(1) else str(q))
        texts.append(m.group(2) if m and '{' not in m.group(1) else t)
    d = ip.data
    P = ParamExpr(ip, texts, _from_opt(ip, p))
    inst = [None] * len(exs)
    for a in p.opts.all('instruments', 3) + p.opts.all('inst'):
        m = re.match(r'^\s*([\w ]+?)\s*:\s*(.*)$', a, re.S)
        eqs = m.group(1).split() if m else names
        body = m.group(2) if m else a
        kk = find_top(body, ',')
        noc = kk >= 0 and 'noc' in body[kk:]
        toks = split_top(body[:kk] if kk >= 0 else body)
        for e in eqs:
            inst[names.index(e)] = (toks, not noc)
    inst = [q if q is not None else ([], True) for q in inst]
    mask = ip.mark(p)
    for toks, _ in inst:
        _, mask = build_design(ip, d, toks, mask)
    for t in P.txt:
        for v in re.findall(r'[A-Za-z_]\w*', t):
            if v in d.cols and not d.isstr(v):
                mask &= ~np.isnan(d.cols[v])
    for _, _, cc in P.lin.values():
        for c in cc:
            mask &= ~np.isnan(c.values)
    vce, clv = parse_vce(p.opts, multi=False)
    wm = (p.opts.get('wmatrix', 3) or '').split()
    if clv:
        mask = cluster_mask(d, clv, mask)
    Z = []
    for toks, cons in inst:
        cols, _ = build_design(ip, d, toks, mask)
        A, _, inf = assemble(cols, mask, cons=cons)
        Z.append(A[:, detect_omitted(A, inf, cons=cons)])
    n = int(mask.sum())
    K, Lm = len(P.params), sum(z.shape[1] for z in Z)
    if Lm < K:
        raise StataError(f'there are {K} parameters but only {Lm} moments', 481)

    def U(t):
        return np.column_stack([P.evaluate(t, q)[mask] for q in range(len(texts))])

    def M(u):
        return np.hstack([Z[q] * u[:, [q]] for q in range(len(Z))])
    gid = cluster_ids(d, clv, mask)[0] if clv else None

    def S(u, kind):
        if kind == 'unadjusted':
            sg = u.T @ u / n
            return np.block([[sg[a, b] * (Z[a].T @ Z[b]) / n for b in range(len(Z))] for a in range(len(Z))])
        mm = M(u)
        if kind == 'cluster':
            T = group_sums(mm, gid)
            return T.T @ T / n
        return mm.T @ mm / n
    th = np.array([P.init[q] for q in P.params], float)

    def jac(t):
        J = []
        for j in range(K):
            h = 1e-5 * max(abs(t[j]), 1e-2)
            e = np.zeros(K)
            e[j] = h
            J.append((M(U(t + e)).mean(0) - M(U(t - e)).mean(0)) / (2 * h))
        return np.column_stack(J)

    def solve(t, W):
        g = M(U(t)).mean(0)
        if np.isnan(g).any():
            raise StataError('could not evaluate the moments at the starting values', 480)
        Q = g @ W @ g
        lam = 0.0
        for _ in range(500):
            G = jac(t)
            A = G.T @ W @ G
            r = G.T @ W @ g
            done = True
            for _ in range(40):
                st = np.linalg.lstsq(A + lam * np.diag(np.diag(A)), -r, rcond=None)[0]
                g2 = M(U(t + st)).mean(0)
                Q2 = g2 @ W @ g2 if not np.isnan(g2).any() else np.inf
                if Q2 <= Q * (1 + 1e-12) + 1e-300:
                    done = False
                    break
                lam = max(lam * 10, 1e-6)
            if done:
                break
            conv = np.max(np.abs(st) / (np.abs(t) + 1e-6)) < 1e-9
            t, g, Q = t + st, g2, Q2
            lam = lam / 10 if lam > 1e-12 else 0.0
            if conv:
                break
        return t, Q
    wi = (p.opts.get('winitial', 4) or 'unadjusted, independent').split(',')[0].strip()
    if wi.startswith('i'):
        W = np.eye(Lm)
    else:
        from scipy.linalg import block_diag
        W = np.linalg.pinv(block_diag(*[z.T @ z / n for z in Z]))
    kind = 'unadjusted' if wm and 'unadjusted'.startswith(wm[0]) else ('cluster' if (clv or (wm and wm[0].startswith('cl'))) else 'robust')
    if wm and wm[0].startswith('cl') and gid is None:
        gid = cluster_ids(d, wm[1], mask)[0]
    th, Q = solve(th, W)
    one = p.opts.has('onestep', 3)
    if not one:
        for _ in range(200 if p.opts.has('igmm') else 1):
            W = np.linalg.pinv(S(U(th), kind))
            old = th
            th, Q = solve(th, W)
            if np.max(np.abs(th - old) / (np.abs(old) + 1e-6)) < 1e-8:
                break
    G = jac(th)
    vk = 'unadjusted' if (p.opts.get('vce') or '').startswith('unad') else ('cluster' if clv else kind if kind != 'unadjusted' or vce == 'robust' else 'unadjusted')
    if vce == 'robust' and not clv:
        vk = 'robust'
    if one and vk == 'unadjusted' and not (p.opts.get('vce') or '').startswith('unad'):
        vk = 'robust'
    Bk = np.linalg.pinv(G.T @ W @ G)
    V = Bk @ G.T @ W @ S(U(th), vk) @ W @ G @ Bk / n
    J = n * Q
    est = posted(P.names(), th, V, mask, N=n, cmd='gmm')
    est['scalars'].update(J=J if not one else np.nan, J_df=Lm - K, Q=Q, n_moments=Lm, k=K)
    est['macros']['vcetype'] = 'Robust' if vk != 'unadjusted' else ''

    def replay(ip_):
        ip_.txt(f'\nGMM estimation \n\nNumber of parameters = {K:>3}\nNumber of moments    = {Lm:>3}\nInitial weight matrix: {wi.capitalize():<30}{"Number of obs":<14}= {comma_int(n):>10}\n')
        if not one:
            ip_.txt(f'GMM weight matrix:     {kind.capitalize()}\n')
        ip_.txt('\n')
        if clv:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(int(gid.max()) + 1)} clusters in {clv})":>78}\n')
        param_table(ip_, est, est['macros']['vcetype'] or None)
        for nm, (toks, cons) in zip(names, inst):
            ip_.txt(f'Instruments for equation {nm}: {" ".join(toks)}{" _cons" if cons else ""}\n')

    def estat(ip_, sub, pp):
        if not sub.startswith('over'):
            raise StataError(f'estat {sub} not valid after gmm', 321)
        if one:
            raise StataError('estat overid is not available after one-step GMM', 321)
        pv = sps.chi2.sf(J, Lm - K) if Lm > K else np.nan
        ip_.txt(f"\nTest of overidentifying restriction:\n\nHansen's J chi2({Lm - K}) = {J:.6g} (p = {pv:.4f})\n")
        ip_.set_r(scalars={'J': J, 'J_df': Lm - K, 'J_p': pv})

    def pred(ip_, kind, m_):
        return P.evaluate(est['b'], 0)
    est['replay'], est['estat'], est['predict'] = replay, estat, pred
    ip.set_estimation(est)
    replay(ip)


# ================================================================ systems of equations
def _sys_parse(ip, body):
    out = []
    for t in split_top(body):
        t = t[1:-1].strip() if t.startswith('(') else t
        k = find_top(t, ',')
        noc = k >= 0 and 'noc' in t[k:]
        t = t[:k] if k >= 0 else t
        m = re.match(r'^(\w+)\s*:\s*(.*)$', t, re.S)
        nm, t = (m.group(1), m.group(2)) if m else (None, t)
        if '=' in t:
            ys, x = t.split('=', 1)
            for y in ys.split():
                out.append((nm or y, y, split_top(x), not noc))
            continue
        w = split_top(t)
        out.append((nm or w[0], w[0], w[1:], not noc))
    seen = {}
    res = []
    for nm, y, x, c in out:
        nm = ip.data.resolve(nm) if nm in ip.data.cols or ip.data.resolve(nm, required=False) else nm
        k = seen.get(nm, 0)
        seen[nm] = k + 1
        res.append((nm if not k else f'{k + 1}{nm}', y, x, c))
    return res


@command('sureg', 'reg3', 'mvreg')
def cmd_sureg(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    if cmd == 'mvreg':
        ys, x = p.body.split('=', 1)
        eqs = [(d.resolve(y), y, split_top(x), True) for y in d.expand_varlist(ys.split())]
    else:
        eqs = _sys_parse(ip, p.body)
    mask = ip.mark(p)
    Y, Yn = [], []
    for nm, y, x, c in eqs:
        v, val = depvar_values(ip, d, y)
        Y.append(val)
        Yn.append(v)
        mask &= ~np.isnan(val)
        _, mask = build_design(ip, d, x, mask)
    method = '3sls'
    if cmd == 'reg3':
        method = next((m for m in ('ols', '2sls', 'sure', 'mvreg') if p.opts.has(m)), '3sls')
    elif cmd == 'sureg':
        method = 'sure'
    else:
        method = 'mvreg'
    exo = (p.opts.get('exog', 2) or '').split()
    endo_x = (p.opts.get('endog', 2) or '').split()
    inst = p.opts.get('inst')
    if method in ('3sls', '2sls'):
        for t in exo + (inst or '').split():
            _, mask = build_design(ip, d, [t], mask)
    Xs, infos, acts = [], [], []
    for nm, y, x, c in eqs:
        cols, _ = build_design(ip, d, x, mask)
        A, _, inf = assemble(cols, mask, cons=c)
        a = detect_omitted(A, inf, cons=c)
        Xs.append(A[:, a])
        infos.append(inf)
        acts.append(a)
    Y = [v[mask] for v in Y]
    n = len(Y[0])
    M = len(eqs)
    endog = set(Yn) | set(endo_x)
    if method in ('3sls', '2sls'):
        zt = []
        for _, _, x, _ in eqs:
            for t in x:
                if t not in endog and t not in zt:
                    zt.append(t)
        zt = split_top(inst) if inst else zt + [e for e in exo if e not in zt]
        cols, _ = build_design(ip, d, zt, mask)
        A, _, inf = assemble(cols, mask, cons=True)
        Zm = A[:, detect_omitted(A, inf)]
        for X, (nm, *_r) in zip(Xs, eqs):
            if X.shape[1] > Zm.shape[1]:
                raise StataError(f'equation {nm} is not identified -- does not meet order conditions', 481)
        Q, _ = np.linalg.qr(Zm)
        Xh = [Q @ (Q.T @ X) for X in Xs]
    else:
        Xh = Xs
    b1 = [np.linalg.solve(A.T @ A, A.T @ y) for A, y in zip(Xh, Y)]
    small = p.opts.has('small') or method in ('mvreg',)
    dfk = p.opts.has('dfk') or method in ('mvreg',) or (cmd == 'reg3' and method in ('2sls', 'ols') and not p.opts.has('nodfk'))
    small = small or (cmd == 'reg3' and method in ('2sls', 'ols'))
    ks = [X.shape[1] for X in Xs]
    cut = np.cumsum([0] + ks)

    def sigma(b):
        e = np.column_stack([y - X @ bb for y, X, bb in zip(Y, Xs, b)])
        S = e.T @ e
        for i in range(M):
            for j in range(M):
                S[i, j] /= math.sqrt((n - ks[i]) * (n - ks[j])) if dfk else n
        return S, e

    def gls(S):
        Si = np.linalg.inv(S)
        A = np.block([[Si[i, j] * (Xh[i].T @ Xh[j]) for j in range(M)] for i in range(M)])
        r = np.concatenate([sum(Si[i, j] * (Xh[i].T @ Y[j]) for j in range(M)) for i in range(M)])
        Ai = np.linalg.inv(A)
        th = Ai @ r
        return [th[cut[i]:cut[i + 1]] for i in range(M)], Ai
    S, e = sigma(b1)
    if method in ('sure', '3sls'):
        b, V = gls(S)
        for _ in range(1000 if p.opts.has('isure', 1) or p.opts.has('ireg3', 1) else 0):
            S, e = sigma(b)
            bn, V = gls(S)
            dl = max(np.max(np.abs(a - c) / (np.abs(c) + 1e-6)) for a, c in zip(bn, b))
            b = bn
            if dl < 1e-9:
                break
    else:
        b = b1
        if method != 'mvreg':
            S = np.diag(np.diag(S))
        Ax = [np.linalg.inv(A.T @ A) for A in Xh]
        V = np.block([[S[i, j] * Ax[i] @ (Xh[i].T @ Xh[j]) @ Ax[j] for j in range(M)] for i in range(M)])
    th = np.concatenate(b)
    names = [f'{eqs[i][0]}:{infos[i][j].name}' for i in range(M) for j in acts[i]]
    ci = [infos[i][j] for i in range(M) for j in acts[i]]
    dfr = (n - ks[0]) if method == 'mvreg' else (M * n - cut[-1])
    est = posted(names, th, V, mask, df_r=dfr if small else None, N=n, cmd=cmd)
    est['colinfo'] = ci
    est['depvars'] = Yn
    eF = np.column_stack([y - X @ bb for y, X, bb in zip(Y, Xs, b)])
    rows = []
    for i in range(M):
        r = eF[:, i]
        hc = any(infos[i][j].kind == 'cons' for j in acts[i])
        tss = np.sum((Y[i] - Y[i].mean()) ** 2) if hc else np.sum(Y[i] ** 2)
        sl = [cut[i] + q for q, j in enumerate(acts[i]) if infos[i][j].kind != 'cons']
        W, q, pv = wald_test(th, V, sl, dfr if small else None)
        rows.append((eqs[i][0], n, len(sl), math.sqrt(r @ r / ((n - ks[i]) if dfk else n)), 1 - r @ r / tss, W, pv))
        est['scalars'].update({f'r2_{i + 1}': rows[-1][4], f'rmse_{i + 1}': rows[-1][3], f'chi2_{i + 1}': W})
    title = {'sure': 'Seemingly unrelated regression', '3sls': 'Three-stage least-squares regression', '2sls': 'Two-stage least-squares regression',
             'ols': 'Multivariate regression', 'mvreg': 'Multivariate regression'}[method]
    R = S / np.sqrt(np.outer(np.diag(S), np.diag(S)))
    est['matrices'] = {'Sigma': E.Matrix(S, [q[0] for q in eqs], [q[0] for q in eqs])}

    def replay(ip_):
        ip_.txt(f'\n{title}\n' + '-' * 78 + f'\nEquation             Obs   Params         RMSE  "R-squared"      {"  F" if small else "chi2"}       P>{"F" if small else "chi2"}\n' + '-' * 78 + '\n')
        for nm, nn, k, rm, r2, W, pv in rows:
            ip_.txt(f'{abbrev(nm):<14}')
            ip_.res(f'{comma_int(nn):>10}{k:>9}{g_fmt(rm, 8):>13}{r2:>13.4f}{W:>10.2f}{pv:>9.4f}\n')
        ip_.txt('-' * 78 + '\n\n')
        show_eqs(ip_, est)
        if method == '3sls' or method == '2sls':
            ip_.txt(f'Endogenous: {" ".join(dict.fromkeys(Yn))}\nExogenous:  {" ".join(zt)}\n')
        if p.opts.has('corr'):
            ip_.txt('\nCorrelation matrix of residuals:\n\n' + ' ' * 13 + ''.join(f'{abbrev(q[0], 10):>12}' for q in eqs) + '\n')
            for i in range(M):
                ip_.txt(f'{abbrev(eqs[i][0]):>12} ' + ''.join(f'{R[i, j]:>12.4f}' for j in range(i + 1)) + '\n')
            R1 = np.corrcoef(eF.T)
            lm = n * np.sum(np.tril(R, -1) ** 2)
            _ = R1
            ip_.txt(f'\nBreusch–Pagan test of independence: chi2({M * (M - 1) // 2}) = {lm:>9.3f}, Pr = {sps.chi2.sf(lm, M * (M - 1) // 2):.4f}\n')
            ip_.set_r(scalars={'chi2': lm, 'p': sps.chi2.sf(lm, M * (M - 1) // 2)})
    est['mdl'] = Mdl([(eqs[i][2], eqs[i][3], None, cut[i], cut[i + 1], [infos[i][j].name for j in acts[i]], None) for i in range(M)], [],
                     {'xb': (lambda e_, c, a: e_[_eqno(a, [q[0] for q in eqs])], 'Linear prediction')}, 'xb')

    def pm(ip_, kind, m_):
        return mdl_predict(ip_, est, kind, None)
    est['predict'] = pm

    def multi(ip_, pp, typ, tk):
        a = pp.opts.get('equation', 2)
        i = _eqno(a, [q[0] for q in eqs])
        v = mdl_predict(ip_, est, 'xb', f'#{i + 1}')
        if any(x.startswith('r') for x in pp.opts.names()):
            v = depvar_values(ip_, ip_.data, eqs[i][1])[1] - v
        ip_.data.add_var(tk[0], np.where(ip_.mark(pp), v, np.nan), typ or 'float')
    est['predict_multi'] = multi
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


def _eqno(a, names):
    if a in (None, ''):
        return 0
    a = str(a).strip()
    if a.startswith('#'):
        return int(a[1:]) - 1
    if a in names:
        return names.index(a)
    raise StataError(f'equation {a} not found', 303)


# ================================================================ constrained, errors-in-variables, robust regression
@command('cnsreg')
def cmd_cnsreg(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    cn = p.opts.get('constraints', 1)
    if not cn:
        raise StataError('option constraints() required', 198)
    X = Xall[:, act]
    names = [info[j].name for j in act]
    Rm, q, txt = [], [], []
    from .estim import _parse_lincomb
    old = ip.est
    ip.est = {'names': names, 'b': np.zeros(len(names)), 'V': np.eye(len(names))}
    try:
        for c in parse_numlist(cn):
            t = _constraint_text(ip, int(c))
            l, r = t.split('=', 1)
            R = _parse_lincomb(ip, l, names)
            try:
                v = float(r)
            except ValueError:
                R = R - _parse_lincomb(ip, r, names)
                v = 0.0
            Rm.append(R)
            q.append(v)
            txt.append(t)
    finally:
        ip.est = old
    R, q = np.array(Rm), np.array(q)
    n, k = X.shape
    ww = np.ones(n) if w is None else w * (n / w.sum() if wt != 'fweight' else 1)
    from scipy.linalg import null_space
    b0 = np.linalg.pinv(R) @ q
    N_ = null_space(R)
    Xr = X @ N_
    yr = y - X @ b0
    A = np.linalg.inv(Xr.T @ (Xr * ww[:, None]))
    g = A @ Xr.T @ (ww * yr)
    b = b0 + N_ @ g
    e = y - X @ b
    kk = Xr.shape[1]
    N = int(ww.sum()) if wt == 'fweight' else n
    dfr = N - kk
    s2 = float(np.sum(ww * e * e)) / dfr
    G = None
    if vce == 'ols':
        Vg = s2 * A
    elif vce == 'robust':
        Vg = sandwich(None, Xr * (ww * e)[:, None], A) * N / dfr
    else:
        gid, cname = cluster_ids(d, clv, mask)
        G = int(gid.max()) + 1
        Vg = sandwich(None, Xr * (ww * e)[:, None], A, gid) * G / (G - 1) * (N - 1) / dfr
    dft = G - 1 if G else dfr
    V = N_ @ Vg @ N_.T
    B, VV = full_bV(Xall.shape[1], act, b, V)
    sl = [j for j in act if info[j].kind != 'cons']
    F, q_, pv = wald_test(B, VV, sl, dft)
    est = {'names': [c.name for c in info], 'b': B, 'V': VV, 'colinfo': info, 'df_r': dft, 'depvar': yv, 'sample': mask, 'cmd': 'cnsreg', 'stat': 't', 'vce': vce,
           'scalars': {'N': N, 'df_r': dft, 'df_m': q_, 'F': F, 'rmse': math.sqrt(s2), 'll': -0.5 * N * (math.log(2 * math.pi * s2 * dfr / N) + 1), 'rank': kk},
           'macros': {'cmd': 'cnsreg', 'depvar': yv, 'title': 'Constrained linear regression'}}

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, ['Constrained linear regression'], [('Number of obs', comma_int(N)), (f'F({q_}, {dft})', f'{F:.2f}'), ('Prob > F', f'{pv:.4f}'), ('Root MSE', g_fmt(math.sqrt(s2), 9))])
        for i, t in enumerate(txt, 1):
            ip_.txt(f' ({i:>2})  {t}\n')
        coef_table(ip_, est, 't', robust='Robust' if vce != 'ols' else None)
    _install(ip, est, toks, cols, replay)


def _constraint_text(ip, k):
    C = getattr(ip, '_constraints', None) or {}
    if k not in C and str(k) not in C:
        raise StataError(f'constraint {k} not defined', 412)
    v = C.get(k, C.get(str(k)))
    return v if isinstance(v, str) else str(v)


@command('eivreg')
def cmd_eivreg(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    rl = split_top(p.opts.get('reliab', 1) or '')
    X = Xall[:, act]
    names = [info[j].name for j in act]
    n, k = X.shape
    D = np.zeros(k)
    for v, r in zip(rl[::2], rl[1::2]):
        j = names.index(d.resolve(v))
        D[j] = (1 - float(r)) * np.sum((X[:, j] - X[:, j].mean()) ** 2)
    A = X.T @ X - np.diag(D)
    Ai = np.linalg.inv(A)
    b = Ai @ X.T @ y
    rss = float(y @ y - b @ A @ b)
    dfr = n - k
    s2 = rss / dfr
    V = s2 * Ai @ (X.T @ X) @ Ai
    tss = float(np.sum((y - y.mean()) ** 2))
    B, VV = full_bV(Xall.shape[1], act, b, V)
    sl = [j for j in act if info[j].kind != 'cons']
    F, q, pv = wald_test(B, VV, sl, dfr)
    est = {'names': [c.name for c in info], 'b': B, 'V': VV, 'colinfo': info, 'df_r': dfr, 'depvar': yv, 'sample': mask, 'cmd': 'eivreg', 'stat': 't', 'vce': 'ols',
           'scalars': {'N': n, 'r2': 1 - rss / tss, 'rmse': math.sqrt(s2), 'F': F, 'df_r': dfr, 'df_m': q}, 'macros': {'cmd': 'eivreg', 'depvar': yv, 'title': 'Errors-in-variables regression'}}

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, ['Errors-in-variables regression', '', '   Assumed reliability: ' + ', '.join(f'{a} {b_}' for a, b_ in zip(rl[::2], rl[1::2]))],
                    [('Number of obs', comma_int(n)), (f'F({q}, {dfr})', f'{F:.2f}'), ('Prob > F', f'{pv:.4f}'), ('R-squared', f'{1 - rss / tss:.4f}'), ('Root MSE', g_fmt(math.sqrt(s2), 9))])
        ip_.txt('\n')
        coef_table(ip_, est, 't')
    _install(ip, est, toks, cols, replay)


@command('rreg')
def cmd_rreg(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    X = Xall[:, act]
    n, k = X.shape
    tune = float(p.opts.get('tune', 1) or 7)
    XXi = np.linalg.inv(X.T @ X)
    b = XXi @ X.T @ y
    e = y - X @ b
    h = np.einsum('ij,jk,ik->i', X, XXi, X)
    s2 = e @ e / (n - k)
    ck = e ** 2 * h / (k * s2 * (1 - h) ** 2)
    use = ck <= 1
    W = use.astype(float)

    def wls(W_):
        A = np.linalg.inv(X.T @ (X * W_[:, None]))
        return A @ X.T @ (W_ * y), A
    from .cmds_data import _stata_pctile
    mad = lambda r: _stata_pctile(np.abs(r[use] - _stata_pctile(r[use], 50)), 50) / 0.6745
    b, _ = wls(W)
    ip.txt('\n')
    nit = 0
    for kind, c, tol in (('Huber', 2 * 0.6745, 0.05), ('Biweight', 4.685 * tune / 7, 0.01)):
        for it in range(200):
            e = y - X @ b
            s = mad(e)
            u = np.abs(e) / (c * s)
            Wn = (np.where(u <= 1, 1, 1 / np.maximum(u, 1e-300)) if kind == 'Huber' else np.where(u < 1, (1 - u ** 2) ** 2, 0)) * use
            md = np.max(np.abs(Wn - W))
            W = Wn
            b, A = wls(W)
            nit += 1
            ip.txt(f'{kind:>8} iteration {nit}:  maximum difference in weights = {g_fmt(md, 9).strip()}\n')
            if md < tol:
                break
    e = y - X @ b
    s = mad(e)
    u = e / (4.685 * tune / 7 * s)
    # pseudovalues (Street, Carroll, Ruppert)
    psi = np.where(np.abs(u) < 1, u * (1 - u ** 2) ** 2, 0) * 4.685 * tune / 7
    dpsi = np.where(np.abs(u) < 1, (1 - u ** 2) * (1 - 5 * u ** 2), 0)
    m = int(use.sum())
    a = dpsi[use].mean()
    lam = 1 + k / m * (1 - a) / a
    yt = X @ b + lam * s / a * psi
    b2 = np.linalg.lstsq(X[use], yt[use], rcond=None)[0]
    r = yt[use] - X[use] @ b2
    dfr = m - k
    s2 = r @ r / dfr
    V = s2 * np.linalg.inv(X[use].T @ X[use])
    B, VV = full_bV(Xall.shape[1], act, b, V)
    sl = [j for j in act if info[j].kind != 'cons']
    F, q, pv = wald_test(B, VV, sl, dfr)
    est = {'names': [c.name for c in info], 'b': B, 'V': VV, 'colinfo': info, 'df_r': dfr, 'depvar': yv, 'sample': mask, 'cmd': 'rreg', 'stat': 't', 'vce': 'ols',
           'scalars': {'N': m, 'F': F, 'df_r': dfr, 'df_m': q, 'rmse': math.sqrt(s2)}, 'macros': {'cmd': 'rreg', 'depvar': yv, 'title': 'Robust regression'}}
    gw = p.opts.get('genwt', 1)
    if gw:
        d.add_var(gw, _full(d, mask, W), 'float', label='Robust Regression Weight')

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, ['Robust regression'], [('Number of obs', comma_int(m)), (f'F({q}, {dfr})', f'{F:.2f}'), ('Prob > F', f'{pv:.4f}')])
        ip_.txt('\n')
        coef_table(ip_, est, 't')
    _install(ip, est, toks, cols, replay)


@command('boxcox')
def cmd_boxcox(ip, cmd, rest, by):
    p, d, toks, yv, y, cols, mask, w, wt, Xall, info, act, vce, clv = _prep(ip, rest)
    if p.opts.get('model', 1) and not p.opts.get('model', 1).startswith('lhs'):
        raise StataError('only model(lhsonly) is available in EconStat', 198)
    if np.any(y <= 0):
        raise StataError(f'{yv} contains observations that are not strictly positive', 411)
    X = Xall[:, act]
    n = len(y)
    ly = np.log(y).sum()
    T = lambda t: (y ** t - 1) / t if abs(t) > 1e-10 else np.log(y)

    def ll(t):
        z = T(t)
        r = z - X @ np.linalg.lstsq(X, z, rcond=None)[0]
        return -0.5 * n * (math.log(2 * math.pi * (r @ r) / n) + 1) + (t - 1) * ly
    from scipy.optimize import minimize_scalar
    t = minimize_scalar(lambda q: -ll(q), bracket=(-1, 1)).x
    from .mlcore import num_hess
    se = math.sqrt(1 / -num_hess(lambda q: ll(q[0]), np.array([t]))[0, 0])
    z = T(t)
    b = np.linalg.lstsq(X, z, rcond=None)[0]
    s2 = np.mean((z - X @ b) ** 2)
    est = posted(['/theta'], np.array([t]), np.array([[se * se]]), mask, N=n, cmd='boxcox', depvar=yv)
    X_ = X
    X = np.ones((n, 1))
    lr = -ll(minimize_scalar(lambda q: -ll(q), bracket=(-1, 1)).x)
    X = X_
    lr = 2 * (lr + ll(t))
    est['scalars'].update(ll=ll(t), est=t, sigma2=s2, chi2=lr)

    def replay(ip_):
        ip_.txt('\n')
        r0 = ll(t)
        right_lines(ip_, ['', '', f'Log likelihood = {g_fmt(r0, 10)}'], [('Number of obs', comma_int(n))] + ([(f'LR chi2({X.shape[1] - 1})', f'{lr:.2f}'), ('Prob > chi2', f'{sps.chi2.sf(lr, X.shape[1] - 1):.3f}')] if X.shape[1] > 1 else []))
        ip_.txt('\n')
        coef_table(ip_, est, 'z')
        ip_.txt('\nEstimates of scale-variant parameters\n' + '-' * 28 + '\n             | Coefficient\n-------------+--------------\n')
        for j, v in zip(act, b):
            ip_.txt(f'{abbrev(info[j].name):>12} |')
            ip_.res(f'{g_fmt(v, 9):>12}\n')
        ip_.txt(f'-------------+--------------\n      /sigma |{g_fmt(math.sqrt(s2), 9):>12}\n' + '-' * 28 + '\n\n')
        ip_.txt('-' * 57 + '\n   Test         Restricted     LR statistic\n    H0:       log likelihood       chi2       Prob > chi2\n' + '-' * 57 + '\n')
        for q in (-1, 0, 1):
            c = 2 * (r0 - ll(q))
            ip_.txt(f'theta = {q:>2} {g_fmt(ll(q), 9):>14}{c:>17.2f}{sps.chi2.sf(c, 1):>15.3f}\n')
        ip_.txt('-' * 57 + '\n')
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


# ================================================================ anova / manova
def _anova_terms(ip, toks, d):
    """Expand 'a b a#b c.x a|b / err' into terms (lists of (var, is_factor))."""
    out = []
    for t in toks:
        if t == '/' or '|' in t:
            raise StataError('nested terms and error terms are not supported by anova in EconStat', 198)
        parts = re.split(r'##?', t)
        cs = []
        for q in parts:
            c = q.startswith('c.')
            v = d.resolve(re.sub(r'^(c|i\w*)\.', '', q))
            cs.append((v, not c))
        subs = [cs] if '##' not in t else [list(z) for r in range(1, len(cs) + 1) for z in itertools.combinations(cs, r)]
        for z in subs:
            if z not in out:
                out.append(z)
    return out


def _effect_cols(d, mask, term):
    """Sum-to-zero (effect) coding, the basis of Stata's partial sums of squares."""
    C = [np.ones((int(mask.sum()), 1))]
    for v, fac in term:
        x = d.cols[v][mask]
        if not fac:
            Z = x[:, None]
        else:
            lv = np.unique(x)
            Z = np.column_stack([(x == l).astype(float) - (x == lv[-1]) for l in lv[:-1]]) if len(lv) > 1 else np.zeros((len(x), 0))
        C.append(Z)
    M = C[0]
    for Z in C[1:]:
        M = (M[:, :, None] * Z[:, None, :]).reshape(len(M), -1)
    return M


@command('anova')
def cmd_anova(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    if not toks:
        return ip.est['replay'](ip)
    cont = [d.resolve(v.replace('c.', '')) for v in (p.opts.get('continuous', 4) or '').split()]
    terms = _anova_terms(ip, toks[1:], d)
    terms = [[(v, f and v not in cont) for v, f in t] for t in terms]
    rt = ['#'.join(('i.' if f else 'c.') + v for v, f in t) for t in terms]
    from .estim import ols_core, make_ols_est
    yv, y, cols, mask, w, wt = prepare_linear(ip, p, d, rt, toks[0])
    if p.opts.has('repeated'):
        raise StataError('option repeated() is not supported by anova in EconStat', 198)
    fit = ols_core(ip, d, y, cols, mask, w, wt, 'ols', None, False)
    fit.depvar = yv
    est = make_ols_est(ip, fit, 'regress', p)
    est['cmd'] = 'anova'
    est['macros'].update(cmd='anova', title='')
    _store_rhs(est, rt, cols, d)
    n = fit.N
    sw = np.sqrt(fit.wn)
    yy = fit.y * sw
    Ms = [_effect_cols(d, mask, t) for t in terms]

    def rss(Zs):
        X = np.column_stack([np.ones(len(yy))] + Zs) * sw[:, None]
        r = yy - X @ np.linalg.lstsq(X, yy, rcond=None)[0]
        return float(r @ r), np.linalg.matrix_rank(X)
    R0, k0 = rss(Ms)
    seq = p.opts.has('sequential', 3)
    rows = []
    for i, t in enumerate(terms):
        if seq:
            a, ka = rss(Ms[:i])
            b, kb = rss(Ms[:i + 1])
        else:
            a, ka = rss(Ms[:i] + Ms[i + 1:])
            b, kb = R0, k0
        rows.append(('#'.join(v for v, _ in t), a - b, kb - ka))
    dfr = n - k0
    s2 = R0 / dfr
    dfm = k0 - 1
    r2, r2a = 1 - R0 / fit.tss, 1 - (R0 / dfr) / (fit.tss / (n - 1))
    est['scalars'].update(r2=r2, r2_a=r2a, rmse=math.sqrt(s2), df_m=dfm, df_r=dfr, F=(fit.mss / dfm) / s2)
    for i, (nm, ss, df) in enumerate(rows, 1):
        est['scalars'].update({f'ss_{i}': ss, f'df_{i}': df, f'F_{i}': ss / df / s2 if df else np.nan})
        est['macros'][f'term_{i}'] = nm

    def replay(ip_):
        ip_.txt(f'\n{"Number of obs =":>31} {comma_int(n):>10}    R-squared     = {r2:>7.4f}\n{"Root MSE      =":>31} {g_fmt(math.sqrt(s2), 8):>10}    Adj R-squared = {r2a:>7.4f}\n\n')
        ip_.txt(f'{"Source":>19} | {"Seq." if seq else "Partial"} SS'.ljust(33) + '        df         MS        F    Prob>F\n' + '-' * 20 + '+' + '-' * 52 + '\n')

        def row(nm, ss, df, f=True):
            ip_.txt(f'{abbrev(nm, 18):>19} |')
            ms = ss / df if df else np.nan
            F = ms / s2
            ip_.res(f'{g_fmt(ss, 9):>12}{df:>10}{g_fmt(ms, 9):>12}' + (f'{F:>10.2f}{sps.f.sf(F, df, dfr):>9.4f}' if f and df else '') + '\n')
        row('Model', fit.mss, dfm)
        ip_.txt(f'{"":>19} |\n')
        for r in rows:
            row(*r)
        ip_.txt(f'{"":>19} |\n')
        row('Residual', R0, dfr, False)
        ip_.txt('-' * 20 + '+' + '-' * 52 + '\n')
        row('Total', fit.tss, n - 1, False)

    def estat(ip_, sub, pp):
        if not sub.startswith('es'):
            raise StataError('', 321)
        ip_.txt('\nEffect sizes for linear models\n\n' + '-' * 40 + f'\n{"Source":>20} | Eta-squared     df\n' + '-' * 21 + '+' + '-' * 18 + '\n')
        for nm, ss, df in [('Model', fit.mss, dfm)] + rows:
            ip_.txt(f'{abbrev(nm, 18):>20} |{ss / (ss + R0):>12.6f}{df:>7}\n')
        ip_.txt('-' * 40 + '\n')
    est['replay'], est['estat'] = replay, estat
    ip.set_estimation(est)
    replay(ip)


@command('manova')
def cmd_manova(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    ys, x = p.body.split('=', 1)
    ys = d.expand_varlist(ys.split())
    terms = _anova_terms(ip, split_top(x), d)
    mask = ip.mark(p)
    for v in ys + [v for t in terms for v, _ in t]:
        mask &= ~np.isnan(d.cols[v])
    Y = np.column_stack([d.cols[v][mask] for v in ys])
    n, m = Y.shape
    Ms = [_effect_cols(d, mask, t) for t in terms]

    def E_(Zs):
        X = np.column_stack([np.ones(n)] + Zs)
        r = Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]
        return r.T @ r, np.linalg.matrix_rank(X)
    Er, kf = E_(Ms)
    ve = n - kf
    ip.txt(f'\n{"Number of obs =":>37} {comma_int(n):>10}\n\n{"W = Wilks lambda      L = Lawley-Hotelling trace":>58}\n{"P = Pillai trace      R = Roy largest root":>52}\n\n')
    ip.txt(f'{"Source":>19} |  Statistic     df   F(df1,    df2) =   F   Prob>F\n' + '-' * 20 + '+' + '-' * 52 + '\n')
    mats = {}
    for lab, H, vh in [('Model', E_([])[0] - Er, kf - 1)] * (len(terms) > 1) + [('#'.join(v for v, _ in t), E_(Ms[:i] + Ms[i + 1:])[0] - Er, kf - E_(Ms[:i] + Ms[i + 1:])[1]) for i, t in enumerate(terms)]:
        ev = np.maximum(np.linalg.eigvals(np.linalg.solve(Er, H)).real, 0)
        s = min(m, vh)
        W, Pl, Lh, Ry = np.prod(1 / (1 + ev)), np.sum(ev / (1 + ev)), ev.sum(), ev.max()
        tt = math.sqrt((m * m * vh * vh - 4) / (m * m + vh * vh - 5)) if m * m + vh * vh - 5 > 0 and m * vh != 2 else 1.0
        ww = ve + vh - (m + vh + 1) / 2
        d1, d2 = m * vh, ww * tt - (m * vh - 2) / 2
        F1 = (1 - W ** (1 / tt)) / W ** (1 / tt) * d2 / d1
        mm, nn = (abs(m - vh) - 1) / 2, (ve - m - 1) / 2
        a1, a2 = s * (2 * mm + s + 1), s * (2 * nn + s + 1)
        F2 = (2 * nn + s + 1) / (2 * mm + s + 1) * Pl / (s - Pl) if s > Pl else np.nan
        b2 = 2 * (s * nn + 1)
        F3 = b2 * Lh / (s * s * (2 * mm + s + 1))
        c1 = max(m, vh)
        c2 = ve - c1 + vh
        F4 = Ry * c2 / c1
        for i, (nm, st, f, q1, q2, ex) in enumerate((('W', W, F1, d1, d2, 'e' if min(m, vh) <= 2 else 'a'), ('P', Pl, F2, a1, a2, 'e' if s == 1 else 'a'), ('L', Lh, F3, a1, b2, 'e' if s == 1 else 'a'), ('R', Ry, F4, c1, c2, 'e' if s == 1 else 'u'))):
            ip.txt(f'{abbrev(lab, 18) if i == 0 else "":>19} |{nm:>2}{st:>9.4f}{vh if i == 0 else "":>9}{q1:>8.1f}{q2:>8.1f}{f:>8.2f}{sps.f.sf(f, q1, q2):>8.4f} {ex}\n')
        ip.txt('-' * 20 + '+' + '-' * 52 + '\n')
        mats[lab] = np.array([[W], [Pl], [Lh], [Ry]])
    ip.txt(f'{"Residual":>19} |{ve:>20}\n' + '-' * 20 + '+' + '-' * 52 + f'\n{"Total":>19} |{n - 1:>20}\n' + '-' * 73 + '\n' + ' ' * 11 + 'e = exact, a = approximate, u = upper bound on F\n')
    ip.set_r(scalars={'N': n, 'df_r': ve}, matrices={'stat': E.Matrix(np.hstack(list(mats.values())).T)})


# ================================================================ smoothing
@command('lowess')
def cmd_lowess(ip, cmd, rest, by):
    from .postest import lowess_fit, _scatter
    p = parse_command(rest)
    d = ip.data
    yv, xv = [d.resolve(v) for v in p.body.split()[:2]]
    m = ip.mark(p) & ~np.isnan(d.cols[yv]) & ~np.isnan(d.cols[xv])
    x, y = d.cols[xv][m], d.cols[yv][m]
    bw = float(p.opts.get('bwidth', 2) or 0.8)
    s = lowess_fit(x, y, bw, p.opts.has('mean'), p.opts.has('noweight'))
    if p.opts.has('adjust'):
        s = s * y.mean() / s.mean()
    g = p.opts.get('generate', 3)
    if g:
        d.add_var(g, _full(d, m, s), 'float', label=f'lowess: {yv}')
    if p.opts.has('nograph'):
        return
    o = np.argsort(x)
    _scatter(ip, p, x, y, d.varlab.get(xv, xv), d.varlab.get(yv, yv), (x[o], s[o]), title=f'bandwidth = {g_fmt(bw).strip()}')


@command('lpoly')
def cmd_lpoly(ip, cmd, rest, by):
    from .postest import _scatter
    p = parse_command(rest)
    d = ip.data
    yv, xv = [d.resolve(v) for v in p.body.split()[:2]]
    m = ip.mark(p) & ~np.isnan(d.cols[yv]) & ~np.isnan(d.cols[xv])
    x, y = d.cols[xv][m], d.cols[yv][m]
    deg = int(float(p.opts.get('degree', 1) or 0))
    kn = (p.opts.get('kernel', 1) or 'epanechnikov')
    K = kernel_fn(kn)
    n = len(x)
    bw = p.opts.get('bwidth', 2)
    h = float(bw) if bw else rot_bw(x, y, deg, kn)
    at = p.opts.get('at')
    if at:
        grid = d.cols[d.resolve(at)]
    else:
        ng = min(int(float(p.opts.get('n') or 50)), n) if n >= 1 else 50
        grid = np.linspace(x.min(), x.max(), ng)
    fh, se = np.full(len(grid), np.nan), np.full(len(grid), np.nan)
    pw = float(p.opts.get('pwidth', 2) or 1.5 * h)
    R = []
    for i, g0 in enumerate(grid):
        if np.isnan(g0):
            continue
        u = x - g0
        wt = K(u / h)
        X = np.vander(u, deg + 1, increasing=True)
        A = X.T @ (X * wt[:, None])
        if np.linalg.matrix_rank(A) < deg + 1:
            continue
        Ai = np.linalg.inv(A)
        b = Ai @ X.T @ (wt * y)
        fh[i] = b[0]
        w2 = K(u / pw)
        X2 = np.vander(u, deg + 3, increasing=True)
        A2 = X2.T @ (X2 * w2[:, None])
        bb = np.linalg.lstsq(A2, X2.T @ (w2 * y), rcond=None)[0]
        tr = w2.sum() - np.trace(np.linalg.pinv(A2) @ (X2.T @ (X2 * (w2 ** 2)[:, None])))
        s2 = float(np.sum(w2 * (y - X2 @ bb) ** 2) / tr) if tr > 0 else np.nan
        se[i] = math.sqrt(s2 * (Ai @ (X.T @ (X * (wt ** 2)[:, None])) @ Ai)[0, 0]) if s2 == s2 else np.nan
        R.append(i)
    gen = (p.opts.get('generate', 3) or '').split()
    if gen:
        nn = max(d.n, len(grid))
        if nn > d.n:
            d.set_obs(nn)
        pad = lambda v: np.r_[v, np.full(d.n - len(v), np.nan)]
        if len(gen) == 2:
            d.add_var(gen[0], pad(grid), 'float', label='lpoly smoothing grid')
        d.add_var(gen[-1], pad(fh), 'float', label=f'lpoly smooth: {yv}')
        if p.opts.get('se'):
            d.add_var(p.opts.get('se'), pad(se), 'float')
    ip.set_r(scalars={'bwidth': h, 'pwidth': pw, 'ngrid': len(grid), 'degree': deg, 'N': n})
    if p.opts.has('nograph'):
        return

    def extra(ax, sc):
        if p.opts.has('ci'):
            z = sps.norm.ppf(0.5 + ip.level / 200)
            o = np.argsort(grid)
            ax.fill_between(grid[o], (fh - z * se)[o], (fh + z * se)[o], color=sc('navy'), alpha=0.18, lw=0)
    o = np.argsort(grid)
    sct = not p.opts.has('noscatter')
    _scatter(ip, p, x if sct else grid, y if sct else fh, d.varlab.get(xv, xv), d.varlab.get(yv, yv), (grid[o], fh[o]), extra,
             title=f'kernel = {kn}, degree = {deg}, bandwidth = {g_fmt(h, 4).strip()}' + (f', pwidth = {g_fmt(pw, 4).strip()}' if p.opts.has('ci') else ''))


def kernel_fn(nm):
    r5 = math.sqrt(5)
    T = {'epanechnikov': lambda u: np.where(np.abs(u) < r5, 0.75 * (1 - u * u / 5) / r5, 0), 'epan2': lambda u: np.where(np.abs(u) < 1, 0.75 * (1 - u * u), 0),
         'gaussian': sps.norm.pdf, 'rectangle': lambda u: np.where(np.abs(u) < 1, 0.5, 0), 'triangle': lambda u: np.where(np.abs(u) < 1, 1 - np.abs(u), 0),
         'biweight': lambda u: np.where(np.abs(u) < 1, 15 / 16 * (1 - u * u) ** 2, 0), 'cosine': lambda u: np.where(np.abs(u) < 0.5, 1 + np.cos(2 * math.pi * u), 0),
         'parzen': lambda u: np.where(np.abs(u) <= 0.5, 4 / 3 - 8 * u * u + 8 * np.abs(u) ** 3, np.where(np.abs(u) <= 1, 8 * (1 - np.abs(u)) ** 3 / 3, 0))}
    k = next((v for q, v in T.items() if q.startswith(nm)), None)
    if k is None:
        raise StataError(f'kernel {nm} not found', 198)
    return k


def rot_bw(x, y, deg, kn):
    """Fan–Gijbels rule-of-thumb bandwidth for a local polynomial of the given degree."""
    K = kernel_fn(kn)
    g = np.linspace(-8, 8, 160001)
    kv = K(g)
    p = deg
    S = np.array([[np.trapezoid(kv * g ** (i + j), g) if hasattr(np, 'trapezoid') else np.trapz(kv * g ** (i + j), g) for j in range(p + 1)] for i in range(p + 1)])
    e1 = np.linalg.inv(S)[0]
    ks = (np.vander(g, p + 1, increasing=True) @ e1) * kv
    tz = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    r = p + 1 if p % 2 else p + 2
    num = math.factorial(r) ** 2 * tz(ks ** 2, g)
    den = 2 * r * tz(ks * g ** r, g) ** 2
    C = (num / den) ** (1 / (2 * r + 1))
    q = p + 3
    xm, xs = x.mean(), x.std()
    Z = np.vander((x - xm) / xs, q + 1, increasing=True)
    b = np.linalg.lstsq(Z, y, rcond=None)[0]
    s2 = np.sum((y - Z @ b) ** 2) / (len(x) - q - 1)
    dr = np.zeros(len(x))
    z = (x - xm) / xs
    for j in range(r, q + 1):
        dr += b[j] * math.factorial(j) / math.factorial(j - r) * z ** (j - r)
    dr = dr / xs ** r
    return C * (s2 * (x.max() - x.min()) / np.sum(dr ** 2)) ** (1 / (2 * r + 1)) if np.sum(dr ** 2) > 0 else 1.06 * xs * len(x) ** -0.2


@command('mkspline')
def cmd_mkspline(ip, cmd, rest, by):
    p = parse_command(rest)
    left, x = p.body.split('=')
    d = ip.data
    x = d.resolve(x.strip())
    v = d.cols[x]
    m = ip.mark(p)
    t = left.split()
    if p.opts.has('cubic'):
        stub = t[0]
        ok = m & ~np.isnan(v)
        if p.opts.get('knots'):
            k = np.array(parse_numlist(p.opts.get('knots')))
        else:
            nk = int(float(p.opts.get('nknots') or 5))
            pc = {3: [10, 50, 90], 4: [5, 35, 65, 95], 5: [5, 27.5, 50, 72.5, 95], 6: [5, 23, 41, 59, 77, 95], 7: [2.5, 18.33, 34.17, 50, 65.83, 81.67, 97.5]}[nk]
            from .cmds_data import _stata_pctile
            k = np.array([_stata_pctile(v[ok], q) for q in pc])
        n = len(k)
        d.add_var(f'{stub}1', np.where(m, v, np.nan), 'float')
        c3 = lambda u: np.maximum(u, 0) ** 3
        for i in range(n - 2):
            z = (c3(v - k[i]) - (k[-1] - k[-2]) ** -1 * (c3(v - k[-2]) * (k[-1] - k[i]) - c3(v - k[-1]) * (k[-2] - k[i]))) / (k[-1] - k[0]) ** 2
            d.add_var(f'{stub}{i + 2}', np.where(m, z, np.nan), 'float')
        ip.set_r(scalars={'N_knots': n}, matrices={'knots': E.Matrix(k.reshape(1, -1))})
        return
    if len(t) == 2 and re.match(r'^\d+$', t[1]):
        stub, n = t[0], int(t[1])
        from .cmds_data import _stata_pctile
        ok = v[m & ~np.isnan(v)]
        ks = [_stata_pctile(ok, 100 * i / n) for i in range(1, n)] if p.opts.has('pctile', 1) else list(np.linspace(ok.min(), ok.max(), n + 1)[1:-1])
        names = [f'{stub}{i + 1}' for i in range(n)]
    else:
        names, ks = t[::2], [float(q) for q in t[1::2]]
    marg = p.opts.has('marginal', 1)
    for i, nm in enumerate(names):
        lo = ks[i - 1] if i else None
        hi = ks[i] if i < len(ks) else None
        if marg:
            z = v if i == 0 else np.maximum(0, v - lo)
        else:
            z = (np.minimum(v, hi) if hi is not None else v) if i == 0 else np.maximum((np.minimum(v, hi) if hi is not None else v) - lo, 0)
        z = np.where(np.isnan(v), np.nan, z)
        d.add_var(nm, np.where(m, z, np.nan), 'float')


# ================================================================ lasso and inference after lasso
def lasso_cd(X, y, lam, load, b=None, alpha=1.0, tol=1e-9, w=None):
    """Coordinate descent for (1/2n)||y-Xb||^2 + lam * sum load_j (alpha|b_j| + (1-alpha)/2 b_j^2); X, y centred."""
    n, k = X.shape
    b = np.zeros(k) if b is None else b.copy()
    XX = X.T @ X / n
    Xy = X.T @ y / n
    dg = np.diag(XX) + lam * load * (1 - alpha)
    r = Xy - XX @ b
    act = np.arange(k)
    for it in range(20000):
        mx = 0.0
        for j in act:
            if dg[j] <= 0:
                continue
            z = r[j] + XX[j, j] * b[j]
            nb = np.sign(z) * max(abs(z) - lam * load[j] * alpha, 0) / dg[j]
            dl = nb - b[j]
            if dl != 0:
                r -= XX[:, j] * dl
                b[j] = nb
                mx = max(mx, abs(dl) * math.sqrt(XX[j, j]))
        if mx < tol * (y.std() + 1e-300):
            if len(act) == k:
                break
            act = np.arange(k)
        else:
            act = np.flatnonzero(b) if it % 10 else np.arange(k)
    return b


def plugin_lasso(X, y, c=1.1, hetero=True):
    """Belloni–Chernozhukov–Hansen plug-in penalty with heteroskedastic loadings. Returns the selected columns."""
    n, k = X.shape
    if k == 0:
        return np.zeros(0, int), np.zeros(0)
    Xc, yc = X - X.mean(0), y - y.mean()
    gam = 0.1 / math.log(max(k, n))
    lam = c / math.sqrt(n) * sps.norm.ppf(1 - gam / (2 * k))
    ok = Xc.std(0) > 0
    r = yc.copy()
    cr = np.abs(np.nan_to_num([np.corrcoef(Xc[:, j], yc)[0, 1] if ok[j] else 0 for j in range(k)]))
    top = np.argsort(-cr)[:min(5, k)]
    r = yc - Xc[:, top] @ np.linalg.lstsq(Xc[:, top], yc, rcond=None)[0]
    b = np.zeros(k)
    for _ in range(15):
        load = np.sqrt(np.mean((Xc * r[:, None]) ** 2, axis=0)) if hetero else r.std() * Xc.std(0)
        load = np.where(ok, load, 1e10)
        bn = lasso_cd(Xc, yc, lam, load, b)
        S = np.flatnonzero(bn)
        rn = yc - (Xc[:, S] @ np.linalg.lstsq(Xc[:, S], yc, rcond=None)[0] if len(S) else 0)
        if np.max(np.abs(rn - r)) < 1e-8 * yc.std() or np.array_equal(np.flatnonzero(b), S) and _ > 1:
            b = bn
            break
        b, r = bn, rn
    return np.flatnonzero(b), b


@command('lasso', 'elasticnet', 'sqrtlasso')
def cmd_lasso(ip, cmd, rest, by):
    kind, rest = rest.strip().split(None, 1) if cmd != 'sqrtlasso' else ('linear', rest)
    if kind != 'linear' or cmd == 'sqrtlasso':
        raise StataError(f'{cmd} {kind} is not supported in EconStat; only lasso linear and elasticnet linear', 198)
    p = parse_command(rest)
    d = ip.data
    m = re.match(r'^(\S+)\s*(\([^)]*\))?\s*(.*)$', p.body.strip(), re.S)
    yv, forced, others = m.group(1), split_top((m.group(2) or '()')[1:-1]), split_top(m.group(3))
    yv, y0 = depvar_values(ip, d, yv)
    mask = ip.mark(p) & ~np.isnan(y0)
    cf, mask = build_design(ip, d, forced, mask)
    co, mask = build_design(ip, d, others, mask)
    cf, _ = build_design(ip, d, forced, mask)
    co, _ = build_design(ip, d, others, mask)
    co = [c for c in co if np.ptp(c.values[mask]) > 0]
    cf = [c for c in cf if not c.base]
    y = y0[mask]
    X = np.column_stack([c.values[mask] for c in co])
    F = np.column_stack([np.ones(len(y))] + [c.values[mask] for c in cf])
    n, k = X.shape
    if p.opts.get('rseed'):
        ip.dispatch(f'set seed {p.opts.get("rseed")}')
    sel = (p.opts.get('selection', 3) or 'cv').split(',')[0].strip()
    ngrid = int(float((p.opts.get('grid') or '100').split(',')[0].split()[0]))
    folds = int(float(p.opts.get('folds') or (re.search(r'folds\((\d+)\)', p.opts.get('selection', 3) or '') or [0, 10])[1]))
    alphas = [1.0] if cmd == 'lasso' else sorted(parse_numlist(p.opts.get('alphas') or '0.5 0.75 1'), reverse=True)

    def path(X_, y_, F_, lams, al):
        P = np.linalg.lstsq(F_, np.column_stack([y_, X_]), rcond=None)[0]
        R = np.column_stack([y_, X_]) - F_ @ P
        sd = R[:, 1:].std(0)
        sd[sd == 0] = 1
        Z = R[:, 1:] / sd
        b, out = None, []
        for l in lams:
            b = lasso_cd(Z, R[:, 0], l, np.ones(Z.shape[1]), b, al, 1e-7)
            bb = b / sd
            out.append((bb, P[:, 0] - P[:, 1:] @ bb))
        return out
    P0 = np.linalg.lstsq(F, np.column_stack([y, X]), rcond=None)[0]
    R0 = np.column_stack([y, X]) - F @ P0
    sd = R0[:, 1:].std(0)
    lmax = np.max(np.abs((R0[:, 1:] / sd).T @ R0[:, 0]) / n)
    best = None
    tab = {}
    fold = np.empty(n, int)
    fold[np.argsort(ip.mt.random(n))] = np.arange(n) % folds
    for al in alphas:
        l1 = lmax / max(al, 1e-3)
        lams = l1 * np.exp(np.linspace(0, math.log(1e-4 if n > k else 1e-2), ngrid))
        if sel.startswith('plug'):
            S, b = plugin_lasso(X, y)
            gam = 0.1 / math.log(max(k, n))
            best = (0, al, 1.1 / math.sqrt(n) * sps.norm.ppf(1 - gam / (2 * k)), b, np.array([y.mean() - X.mean(0) @ b] + [0] * (F.shape[1] - 1)))
            tab[al] = None
            break
        full = path(X, y, F, lams, al)
        cvm = np.zeros(ngrid)
        if sel.startswith('cv') or sel.startswith('adap'):
            for f in range(folds):
                tr = fold != f
                for i, (b, g) in enumerate(path(X[tr], y[tr], F[tr], lams, al)):
                    cvm[i] += np.sum((y[~tr] - F[~tr] @ g - X[~tr] @ b) ** 2)
            cvm /= n
        elif sel.startswith('bic'):
            cvm = np.array([n * math.log(np.mean((y - F @ g - X @ b) ** 2)) + math.log(n) * (np.count_nonzero(b) + F.shape[1]) for b, g in full])
        else:
            raise StataError(f'selection({sel}) not supported', 198)
        i = int(np.argmin(cvm))
        tab[al] = (lams, cvm, full)
        if best is None or cvm[i] < best[0]:
            best = (cvm[i], al, lams[i], full[i][0], full[i][1], i)
    cv, al, lam, b, g = best[:5]
    S = np.flatnonzero(b)
    names = [c.name for c in cf] + [co[j].name for j in S] + ['_cons']
    bb = np.r_[g[1:], b[S], g[0]]
    XS = np.column_stack([F[:, 1:], X[:, S], np.ones(n)])
    post = np.linalg.lstsq(XS, y, rcond=None)[0]
    est = posted(names, bb, np.zeros((len(bb),) * 2), mask, N=n, cmd=cmd, depvar=yv)
    est['scalars'].update(lambda_sel=lam, alpha_sel=al, k_nonzero_sel=len(S), k_allvars=k)
    est['macros'].update(allvars_sel=' '.join(co[j].name for j in S), post_sel_vars=yv + ' ' + ' '.join([c.name for c in cf] + [co[j].name for j in S]))
    est['matrices'] = {'b_postselection': E.Matrix(post.reshape(1, -1), ['y1'], names)}
    est['rhs_tokens'] = None
    r2 = lambda bv: 1 - np.sum((y - XS @ bv) ** 2) / np.sum((y - y.mean()) ** 2)

    def replay(ip_):
        ip_.txt(f'\n{"Elastic net" if cmd == "elasticnet" else "Lasso"} linear model{"":<26}No. of obs        = {comma_int(n):>8}\n{"":<48}No. of covariates = {comma_int(k):>8}\nSelection: {sel if not sel.startswith("cv") else "Cross-validation"}\n\n')
        T = tab.get(al)
        if T:
            lams, cvm, full = T
            i = best[5]
            ip_.txt('-' * 74 + f'\n{"":>9}|{"":>29}No. of     {"Out-of-" if sel.startswith("cv") else "":>8}{"CV mean" if sel.startswith("cv") else "BIC":>12}\n{"":>9}|{"":>26}nonzero    {"sample":>8}{"prediction":>13}\n{"ID":>8} |{"Description":>16}{"lambda":>12}{"coef.":>7}{"R-squared":>12}{"error" if sel.startswith("cv") else "":>12}\n' + '-' * 9 + '+' + '-' * 64 + '\n')
            v = np.var(y)
            for q, lab in sorted({0: 'first lambda', max(i - 1, 0): 'lambda before', i: 'selected lambda', min(i + 1, len(lams) - 1): 'lambda after', len(lams) - 1: 'last lambda'}.items()):
                nm = 'selected lambda' if q == i else lab
                ip_.txt(f'{("* " if q == i else "") + str(q + 1):>8} |{nm:>16}')
                ip_.res(f'{g_fmt(lams[q], 8):>12}{np.count_nonzero(full[q][0]):>7}{1 - cvm[q] / v if sel.startswith("cv") else np.nan:>12.4f}{g_fmt(cvm[q], 8):>12}\n')
            ip_.txt('-' * 74 + '\n* lambda selected by ' + ('cross-validation' if sel.startswith('cv') else 'BIC') + '.\n')
        else:
            ip_.txt(f'lambda (plug-in) = {g_fmt(lam, 9).strip()}, nonzero coefficients = {len(S)}\n')
        ip_.txt(f'\nSelected variables, penalized and postselection coefficients:\n' + '-' * 42 + f'\n{"":>12} |{"penalized":>13}{"postselection":>15}\n' + '-' * 13 + '+' + '-' * 28 + '\n')
        for q, a, c in zip(names, bb, post):
            ip_.txt(f'{abbrev(q):>12} |')
            ip_.res(f'{g_fmt(a, 9):>13}{g_fmt(c, 9):>15}\n')
        ip_.txt('-' * 42 + f'\nIn-sample R-squared: penalized {r2(bb):.4f}, postselection {r2(post):.4f}\n')

    def pred(ip_, kind, m_):
        cols, _ = build_design(ip_, ip_.data, forced + others, np.ones(ip_.data.n, bool))
        use = post if kind and kind.startswith('post') else bb
        mp = {canon_coef(q): v for q, v in zip(names, use)}
        out = np.full(ip_.data.n, mp['_cons'])
        for c in cols:
            v = mp.get(canon_coef(c.name))
            if v:
                out = out + c.values * v
        return out
    est['replay'], est['predict'] = replay, pred
    ip.set_estimation(est)
    replay(ip)


@command('dsregress', 'poregress', 'xporegress')
def cmd_dsregress(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    ctl = p.opts.get('controls', 4)
    if not ctl:
        raise StataError('option controls() required', 198)
    m = re.match(r'^\s*\(([^)]*)\)\s*(.*)$', ctl, re.S)
    always, ctl = (split_top(m.group(1)), split_top(m.group(2))) if m else ([], split_top(ctl))
    toks = split_top(p.body)
    yv, y0 = depvar_values(ip, d, toks[0])
    vce, clv = parse_vce(p.opts)
    mask = ip.mark(p) & ~np.isnan(y0)
    if clv:
        mask = cluster_mask(d, clv, mask)
    for t in (toks[1:], always, ctl):
        _, mask = build_design(ip, d, t, mask)
    cD, cA, cC = [[c for c in build_design(ip, d, t, mask)[0] if not c.base] for t in (toks[1:], always, ctl)]
    y = y0[mask]
    n = len(y)
    g = lambda cs: np.column_stack([c.values[mask] for c in cs]) if cs else np.zeros((n, 0))
    D, A, C = g(cD), g(cA), g(cC)
    C = C[:, C.std(0) > 0]
    one = np.column_stack([np.ones(n), A])
    resid = lambda v, Z: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]
    Cr = resid(C, one)
    if p.opts.get('rseed'):
        ip.dispatch(f'set seed {p.opts.get("rseed")}')
    kD = D.shape[1]
    nsel = set()
    if cmd == 'dsregress':
        S = set(plugin_lasso(Cr, resid(y, one))[0])
        for j in range(kD):
            S |= set(plugin_lasso(Cr, resid(D[:, j], one))[0])
        S = sorted(S)
        nsel = set(S)
        Z = np.column_stack([one, C[:, S]])
        yt, Dt = resid(y, Z), np.column_stack([resid(D[:, j], Z) for j in range(kD)])
        inst = Dt
    else:
        kf = int(float(p.opts.get('xfolds') or 10)) if cmd == 'xporegress' else 1
        fold = np.zeros(n, int)
        if kf > 1:
            fold[np.argsort(ip.mt.random(n))] = np.arange(n) % kf
        yt, Dt = np.zeros(n), np.zeros((n, kD))
        for f in range(kf):
            te = fold == f
            tr = ~te if kf > 1 else te
            for v, tgt in [(y, None)] + [(D[:, j], j) for j in range(kD)]:
                S = plugin_lasso(resid(C[tr], one[tr]), resid(v[tr], one[tr]))[0]
                nsel |= set(S)
                Z = np.column_stack([one, C[:, S]])
                b = np.linalg.lstsq(Z[tr], v[tr], rcond=None)[0]
                r = v[te] - Z[te] @ b
                if tgt is None:
                    yt[te] = r
                else:
                    Dt[te, tgt] = r
        inst = Dt
    Bk = np.linalg.inv(inst.T @ Dt)
    b = Bk @ inst.T @ yt
    e = yt - Dt @ b
    G = None
    if vce == 'cluster':
        gid, cn = cluster_ids(d, clv, mask)
        G = int(gid.max()) + 1
        V = sandwich(None, inst * e[:, None], Bk, gid) * G / (G - 1)
    else:
        V = sandwich(None, inst * e[:, None], Bk)
    names = [c.name for c in cD]
    est = posted(names, b, V, mask, N=n, cmd=cmd, depvar=yv)
    est['colinfo'] = cD
    W, q, pv = wald_test(b, V, list(range(kD)))
    est['scalars'].update(chi2=W, p=pv, df=q, k_controls=len(cC), k_controls_sel=len(nsel))
    est['macros'].update(vcetype='Robust', controls_sel=' '.join(cC[j].name for j in sorted(nsel) if j < len(cC)))
    title = {'dsregress': 'Double-selection linear model', 'poregress': 'Partialing-out linear model', 'xporegress': 'Cross-fit partialing-out linear model'}[cmd]

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, [title], [('Number of obs', comma_int(n)), ('Number of controls', f'{len(cC):>9}'), ('No. selected cont.', f'{len(nsel):>9}'), (f'Wald chi2({q})', f'{W:.2f}'), ('Prob > chi2', f'{pv:.4f}')])
        ip_.txt('\n')
        coef_table(ip_, est, 'z', robust='Robust')
        ip_.txt('Note: Chi-squared test is a Wald test of the coefficients of the variables of interest\n      jointly equal to zero. Lassos select controls for model estimation (plug-in lambda).\n')
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


_ = (Options, Col, grp, MultiId, _anova_header, mark_collinear)
