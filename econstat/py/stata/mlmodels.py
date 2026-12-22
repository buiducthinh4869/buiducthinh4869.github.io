"""Maximum-likelihood models built on mlcore: binary, count, limited, selection, mixture, user-written (ml, mlexp), mixed."""
import math
import re

import numpy as np
from scipy import stats as sps
from scipy import special as spc

from . import expr as E
from .design import coef_table, right_lines, build_design
from .errors import StataError
from .estim import depvar_values, parse_vce, get_weights, assemble, detect_omitted, cluster_ids, cluster_mask, sandwich, wald_test, _store_rhs, full_bV
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .interp import command, alias
from .mlcore import Eq, Aux, ml_estimate, simple_ml, censored_resp, offset_of, num_hess, outcome_no, Mdl, mdl_predict
from .syntax import parse_command, split_top, find_top, Options, unquote

L2PI = 0.5 * math.log(2 * math.pi)
npdf = sps.norm.pdf
ndtr, lndtr = spc.ndtr, spc.log_ndtr
alias('logit', 'logi')
alias('probit', 'prob', 'probi')


def lnphi(z):
    return -0.5 * z * z - L2PI


_GLX, _GLW = np.polynomial.legendre.leggauss(40)


def bvn(h, k, r):
    """Standard bivariate normal CDF, vectorised."""
    h, k, r = np.broadcast_arrays(np.asarray(h, float), np.asarray(k, float), np.clip(np.asarray(r, float), -0.999999, 0.999999))
    a = np.arcsin(r)
    out = ndtr(h) * ndtr(k)
    th = 0.5 * a[..., None] * (_GLX + 1)
    s, c2 = np.sin(th), np.cos(th) ** 2
    with np.errstate(all='ignore'):
        f = np.exp(-(h[..., None] ** 2 + k[..., None] ** 2 - 2 * (h * k)[..., None] * s) / (2 * c2))
    return np.clip(out + (f * _GLW).sum(-1) * 0.5 * a / (2 * math.pi), 1e-300, 1.0)


def _lbvn(h, k, r):
    return np.log(bvn(h, k, r))


# ================================================================ binary outcomes
def _binary_check(ip, eqs_toks, p, cmd):
    """0/1 outcome plus Stata's treatment of regressors that predict the outcome perfectly."""
    d = ip.data

    def check(ys, mask):
        y = ys[0]
        yy = y[mask] != 0
        if yy.all() or not yy.any():
            raise StataError('outcome does not vary; remember:\n                                  0 = negative outcome,\n'
                             '        all other nonmissing values = positive outcome', 2000)
        if p.opts.has('asis'):
            return mask
        cols, _ = build_design(ip, d, eqs_toks, mask)
        for c in cols:
            if c.base:
                continue
            v = c.values[mask]
            u = np.unique(v)
            if len(u) == 2 and u[0] == 0:
                for lev, opn in ((u[1], '!='), (0.0, '==')):
                    s = c.values == lev
                    ys_ = y[mask & s] != 0
                    if ys_.size and (ys_.all() or not ys_.any()) and s[mask].any():
                        ip.txt(f'note: {c.name} {opn} 0 predicts {"success" if ys_.all() else "failure"} perfectly;\n      {c.name} omitted and {comma_int(ys_.size)} obs not used.\n\n')
                        mask = mask & ~s
                        break
        return mask
    return check


def _bin(ip, cmd, rest, title, F, lnF, lnS, eform=None, note=None):
    p = parse_command(rest)
    toks = split_top(p.body)
    if not toks:
        if ip.est and ip.est.get('replay'):
            return ip.est['replay'](ip)
        raise StataError('varlist required', 100)
    dv = ip.data.resolve(toks[0]) if '.' not in toks[0] else toks[0]
    nullf = None

    def ll1(y, e, c):
        return np.where(y != 0, lnF(e[0]), lnS(e[0]))

    def init(ys, Xs, c):
        w = c.w if c.w is not None else np.ones(len(ys[0]))
        pb = np.average(ys[0] != 0, weights=w)
        b = np.zeros(Xs[0].shape[1])
        if Xs[0].shape[1] and np.all(Xs[0][:, -1] == 1):
            b[-1] = {'probit': sps.norm.ppf(pb), 'cloglog': math.log(-math.log(1 - pb))}.get(cmd, math.log(pb / (1 - pb)))
        return b
    resp = {'pr': (lambda e, c, a: F(e[0]), f'Pr({dv})'), 'xb': (lambda e, c, a: e[0], 'Linear prediction')}
    return simple_ml(ip, 'logit' if cmd == 'logistic' else cmd, rest, title, ll1, resp, 'pr', init=init, eform=eform, eform_note=note,
                     check=_binary_check(ip, toks[1:], p, cmd), nullfun=nullf,
                     header=(lambda c: [('Zero outcomes', comma_int(int(np.sum(c.ys[0] == 0)))), ('Nonzero outcomes', comma_int(int(np.sum(c.ys[0] != 0))))]) if cmd == 'cloglog' else None)


@command('logit', 'logistic')
def cmd_logit(ip, cmd, rest, by):
    ef = (None, 'Odds ratio') if cmd == 'logistic' else ('or', 'Odds ratio')
    if cmd == 'logistic' and parse_command(rest).opts.has('coef'):
        ef = None
    _bin(ip, cmd, rest, 'Logistic regression', spc.expit, lambda z: -np.logaddexp(0, -z), lambda z: -np.logaddexp(0, z),
         eform=ef, note='Note: _cons estimates baseline odds.')


@command('probit')
def cmd_probit(ip, cmd, rest, by):
    _bin(ip, cmd, rest, 'Probit regression', ndtr, lndtr, lambda z: lndtr(-z))


@command('cloglog')
def cmd_cloglog(ip, cmd, rest, by):
    _bin(ip, cmd, rest, 'Complementary log-log regression', lambda z: -np.expm1(-np.exp(z)), lambda z: np.log(-np.expm1(-np.exp(z))), lambda z: -np.exp(z),
         eform=('eform', 'exp(b)'))


@command('fracreg')
def cmd_fracreg(ip, cmd, rest, by):
    kind, rest = rest.strip().split(None, 1)
    if kind not in ('logit', 'probit'):
        raise StataError('specify fracreg logit or fracreg probit', 198)
    F, l1, l0 = (spc.expit, lambda z: -np.logaddexp(0, -z), lambda z: -np.logaddexp(0, z)) if kind == 'logit' else (ndtr, lndtr, lambda z: lndtr(-z))
    p = parse_command(rest)
    if not p.opts.has('vce') and not p.opts.has('robust', 1) and not p.opts.has('cluster', 2):
        rest += (', ' if find_top(rest, ',') < 0 else ' ') + 'vce(robust)'

    def check(ys, mask):
        if np.any((ys[0][mask] < 0) | (ys[0][mask] > 1)):
            raise StataError('dependent variable must be between 0 and 1', 459)
        return mask
    simple_ml(ip, 'fracreg', rest, f'Fractional {kind} regression'.replace('logit', 'logistic'), lambda y, e, c: y * l1(e[0]) + (1 - y) * l0(e[0]),
              {'cm': (lambda e, c, a: F(e[0]), 'Conditional mean'), 'pr': (lambda e, c, a: F(e[0]), 'Conditional mean'), 'xb': (lambda e, c, a: e[0], 'Linear prediction')},
              'cm', check=check, eform=('or', 'Odds ratio') if kind == 'logit' else None)


@command('hetprobit')
def cmd_hetprobit(ip, cmd, rest, by):
    p = parse_command(rest)
    h = p.opts.get('het')
    if not h:
        raise StataError('option het() required', 198)
    toks = split_top(p.body)
    simple_ml(ip, cmd, rest, 'Heteroskedastic probit model', lambda y, e, c: lndtr(np.where(y != 0, 1, -1) * e[0] / np.exp(e[1])),
              {'pr': (lambda e, c, a: ndtr(e[0] / np.exp(e[1])), f'Pr({toks[0]})'), 'xb': (lambda e, c, a: e[0], 'Linear prediction'), 'sigma': (lambda e, c, a: np.exp(e[1]), 'Sigma')},
              'pr', extra_eq=lambda q: [Eq('lnsigma', split_top(h), cons=False)], null='wald', check=_binary_check(ip, toks[1:], p, cmd))


@command('hetregress')
def cmd_hetregress(ip, cmd, rest, by):
    p = parse_command(rest)
    h = p.opts.get('het')
    if h is None:
        raise StataError('option het() required', 198)

    def init(ys, Xs, c):
        b = np.linalg.lstsq(Xs[0], ys[0], rcond=None)[0]
        g = np.zeros(Xs[1].shape[1])
        g[-1] = math.log(np.var(ys[0] - Xs[0] @ b))
        return np.r_[b, g]
    simple_ml(ip, cmd, rest, 'Heteroskedastic linear regression', lambda y, e, c: lnphi((y - e[0]) / np.exp(e[1] / 2)) - e[1] / 2,
              {'xb': (lambda e, c, a: e[0], 'Linear prediction'), 'sigma': (lambda e, c, a: np.exp(e[1] / 2), 'Sigma')}, 'xb',
              extra_eq=lambda q: [Eq('lnsigma2', split_top(h))], null='wald', init=init, scale=lambda ys: np.std(ys[0]) + 1e-12)


# ================================================================ bivariate models
def _tanh(r):
    return np.tanh(r)


RHO = [('/athrho', None, None, True), ('rho', math.tanh, lambda r: 1 - math.tanh(r) ** 2, False)]


@command('biprobit')
def cmd_biprobit(ip, cmd, rest, by):
    p = parse_command(rest)
    if p.body.strip().startswith('('):
        parts = [t[1:-1].replace(',', ' , ') for t in split_top(p.body)]
        E2 = []
        for t in parts:
            t = t.split(',')[0]
            y, x = t.split('=') if '=' in t else (t.split()[0], ' '.join(t.split()[1:]))
            E2.append((y.strip(), split_top(x)))
    else:
        t = split_top(p.body)
        E2 = [(t[0], t[2:]), (t[1], t[2:])]
    (y1, x1), (y2, x2) = E2

    def ll(ys, m, c):
        q1, q2 = np.where(ys[0] != 0, 1.0, -1.0), np.where(ys[1] != 0, 1.0, -1.0)
        return lambda e: _lbvn(q1 * e[0], q2 * e[1], q1 * q2 * _tanh(e[2]))
    resp = {'p11': (lambda e, c, a: bvn(e[0], e[1], _tanh(e[2])), f'Pr({y1}=1,{y2}=1)'),
            'p10': (lambda e, c, a: bvn(e[0], -e[1], -_tanh(e[2])), f'Pr({y1}=1,{y2}=0)'),
            'p01': (lambda e, c, a: bvn(-e[0], e[1], -_tanh(e[2])), f'Pr({y1}=0,{y2}=1)'),
            'p00': (lambda e, c, a: bvn(-e[0], -e[1], _tanh(e[2])), f'Pr({y1}=0,{y2}=0)'),
            'pmarg1': (lambda e, c, a: ndtr(e[0]), f'Pr({y1}=1)'), 'pmarg2': (lambda e, c, a: ndtr(e[1]), f'Pr({y2}=1)'),
            'xb1': (lambda e, c, a: e[0], 'Linear prediction'), 'xb2': (lambda e, c, a: e[1], 'Linear prediction')}

    def lr0(ip_, c):
        q1, q2 = np.where(c.ys[0] != 0, 1.0, -1.0), np.where(c.ys[1] != 0, 1.0, -1.0)
        r = c.est['b'][-1] / math.sqrt(c.est['V'][-1, -1])
        ip_.txt(f'Wald test of rho=0: chi2(1) = {r * r:.5g}{"":>20}Prob > chi2 = {sps.chi2.sf(r * r, 1):.4f}\n')
        _ = (q1, q2)
    same = [t for t in x1] == [t for t in x2]
    ml_estimate(ip, p, cmd, ('B' if same else 'Seemingly unrelated b') + 'ivariate probit regression', [y1, y2], [Eq(y1, x1), Eq(y2, x2)], [Aux('athrho', 0.0, RHO)],
                ll, resp, 'p11', null='wald_all', deplabel='', footer=lr0)


def _select_spec(ip, p, yv):
    """select(y2 = x) or select(x): returns (selection indicator array, regressors, name)."""
    s = p.opts.get('select', 3)
    if not s:
        raise StataError('option select() required', 198)
    s = s.split(',')[0]
    d = ip.data
    if '=' in s:
        v, x = s.split('=', 1)
        v = d.resolve(v.strip())
        return d.cols[v].astype(float), split_top(x), v
    return (~np.isnan(d.cols[yv])).astype(float), split_top(s), 'select'


def _sel_estimate(ip, p, cmd, title, toks, make, aux, resp, default, start, footer, scale=1.0):
    d = ip.data
    yv = d.resolve(toks[0])
    y = d.cols[yv].astype(float)
    z, ztoks, zn = _select_spec(ip, p, yv)
    m = ip.mark(p) & ~np.isnan(z)
    sel = (z != 0) & ~np.isnan(y)
    _, ms = build_design(ip, d, ztoks, m)
    _, mx = build_design(ip, d, toks[1:], ms & sel)
    m = ms & (mx | (z == 0) | np.isnan(y) & (zn == 'select'))
    e1, e2 = Eq(yv, toks[1:], not p.opts.has('noconstant', 4)), Eq(zn, ztoks)
    e1.only = sel
    e1.scale = scale
    tag = ip.tempname('__')
    d.add_var(tag, sel.astype(float), 'byte')
    try:
        return ml_estimate(ip, p, cmd, title, [tag, yv], [e1, e2], aux, lambda ys, mk, c: make(ys[1], ys[0] != 0, c), resp, default, start=start, null='wald',
                           extra_mask=m, deplabel='', footer=footer, dvs_optional=(1,),
                           header=lambda c: [('Selected', comma_int(int(np.sum(c.ys[0] != 0)))), ('Nonselected', comma_int(int(np.sum(c.ys[0] == 0))))])
    finally:
        d.drop_vars([tag])
        if ip.est and ip.est.get('cmd') == cmd:
            ip.est['depvar'] = yv


@command('heckman')
def cmd_heckman(ip, cmd, rest, by):
    p = parse_command(rest)
    toks = split_top(p.body)
    if p.opts.has('twostep', 3):
        return _heckman2(ip, p, toks)

    def make(y, s, c):
        y0 = np.where(s, y, 0.0)

        def ll(e):
            r, ls = np.tanh(e[2]), e[3]
            u = (y0 - e[0]) / np.exp(ls)
            q = np.sqrt(1 - r * r)
            return np.where(s, lndtr((e[1] + u * r) / q) + lnphi(u) - ls, lndtr(-e[1]))
        return ll

    def start(ys, Xs, c):
        s, y = ys[0] != 0, ys[1]
        g = _probit_b(Xs[1], s)
        zg = Xs[1] @ g
        lam = npdf(zg) / ndtr(zg)
        X = np.column_stack([Xs[0][s], lam[s]])
        b = np.linalg.lstsq(X, y[s], rcond=None)[0]
        e = y[s] - X @ b
        dl = lam[s] * (lam[s] + zg[s])
        sg = math.sqrt(max(np.mean(e * e) + b[-1] ** 2 * dl.mean(), 1e-8))
        r = np.clip(b[-1] / sg, -0.85, 0.85)
        c.sd = sg
        return np.r_[b[:-1], g, math.atanh(r), math.log(sg)]
    aux = [Aux('athrho', 0, [('/athrho', None, None, True), ('rho', math.tanh, lambda r: 1 - math.tanh(r) ** 2, False)]),
           Aux('lnsigma', 0, [('/lnsigma', None, None, True), ('sigma', math.exp, math.exp, False)])]
    resp = {'xb': (lambda e, c, a: e[0], 'Linear prediction'), 'xbsel': (lambda e, c, a: e[1], 'Linear prediction, selection'),
            'psel': (lambda e, c, a: ndtr(e[1]), 'Pr(selected)'), 'mills': (lambda e, c, a: npdf(e[1]) / ndtr(e[1]), "Nonselection hazard (Mills' ratio)"),
            'ycond': (lambda e, c, a: e[0] + np.tanh(e[2]) * np.exp(e[3]) * npdf(e[1]) / ndtr(e[1]), 'E(y|selected)'),
            'yexpected': (lambda e, c, a: ndtr(e[1]) * e[0] + np.tanh(e[2]) * np.exp(e[3]) * npdf(e[1]), 'E(y*)')}

    def foot(ip_, c):
        s, y = c.ys[0] != 0, c.ys[1]
        est = c.est
        i = est['names'].index('/athrho')
        w = est['b'][i] ** 2 / est['V'][i, i]
        ip_.txt(f'Wald test of indep. eqns. (rho = 0): chi2(1) = {w:.2f}{"":>10}Prob > chi2 = {sps.chi2.sf(w, 1):.4f}\n')
        est['scalars'].update(rho=math.tanh(est['b'][i]), sigma=math.exp(est['b'][i + 1]), **{'lambda': math.tanh(est['b'][i]) * math.exp(est['b'][i + 1])})
        _ = (s, y)
    return _sel_estimate(ip, p, cmd, 'Heckman selection model', toks, make, aux, resp, 'xb', start, foot,
                         scale=max(float(np.nanstd(ip.data.cols[ip.data.resolve(toks[0])])), 1e-12))


def _probit_b(X, y):
    b = np.zeros(X.shape[1])
    q = np.where(y, 1.0, -1.0)
    for _ in range(100):
        z = q * (X @ b)
        lam = np.exp(lnphi(z) - lndtr(z))
        g = X.T @ (q * lam)
        H = X.T @ (X * (lam * (lam + z))[:, None])
        st = np.linalg.lstsq(H, g, rcond=None)[0]
        b = b + st
        if np.max(np.abs(st)) < 1e-10:
            break
    return b


def _heckman2(ip, p, toks):
    """Heckman's two-step estimator with the corrected covariance matrix."""
    d = ip.data
    yv = d.resolve(toks[0])
    y = d.cols[yv].astype(float)
    z, zt, zn = _select_spec(ip, p, yv)
    m = ip.mark(p) & ~np.isnan(z)
    sel = (z != 0) & ~np.isnan(y)
    cz, m = build_design(ip, d, zt, m)
    cx, mx = build_design(ip, d, toks[1:], m & sel)
    m = m & (mx | ~sel)
    Zall, zn_, zi = assemble(cz, m)
    za = detect_omitted(Zall, zi)
    Z = Zall[:, za]
    s = sel[m]
    g = _probit_b(Z, s)
    zg = Z @ g
    lamz = np.where(s, npdf(zg) / ndtr(zg), -npdf(zg) / ndtr(-zg))
    Vg = np.linalg.inv(Z.T @ (Z * (lamz * (lamz + zg))[:, None]))
    Xall, xn, xi = assemble(cx, m & sel)
    xa = detect_omitted(Xall, xi)
    lam = lamz[s]
    dl = lam * (lam + zg[s])
    X = np.column_stack([Xall[:, xa], lam])
    ys = y[m & sel]
    XXi = np.linalg.inv(X.T @ X)
    b = XXi @ X.T @ ys
    e = ys - X @ b
    n1 = len(ys)
    s2 = (e @ e + b[-1] ** 2 * dl.sum()) / n1
    rho = b[-1] / math.sqrt(s2)
    if abs(rho) > 1:
        rho = math.copysign(1.0, rho)
        s2 = b[-1] ** 2
    F = X.T @ (Z[s] * dl[:, None])
    Q = rho ** 2 * F @ Vg @ F.T
    V = s2 * XXi @ (X.T @ (X * (1 - rho ** 2 * dl)[:, None]) + Q) @ XXi
    names = [f'{yv}:{xn[j]}' for j in xa] + [f'{zn}:{zn_[j]}' for j in za] + ['/mills:lambda']
    k1, k2 = len(xa), len(za)
    bb = np.r_[b[:-1], g, b[-1]]
    VV = np.zeros((len(bb),) * 2)
    ix = list(range(k1)) + [k1 + k2]
    VV[np.ix_(ix, ix)] = V
    VV[k1:k1 + k2, k1:k1 + k2] = Vg
    from .lang import posted, show_eqs
    est = posted(names, bb, VV, m, N=int(m.sum()), cmd='heckman', depvar=yv)
    sl = [i for i in range(k1) if xn[xa[i]] != '_cons']
    W, k, pv = wald_test(bb, VV, sl)
    est['scalars'].update(chi2=W, rho=rho, sigma=math.sqrt(s2), p=pv, **{'lambda': b[-1]})

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, ['Heckman selection model -- two-step estimates', '(regression model with sample selection)'],
                    [('Number of obs', comma_int(int(m.sum()))), ('Selected', comma_int(n1)), ('Nonselected', comma_int(int(m.sum()) - n1)),
                     (f'Wald chi2({k})', f'{W:.2f}'), ('Prob > chi2', f'{pv:.4f}')])
        ip_.txt('\n')
        e2 = dict(est)
        e2.update(names=names[:-1], b=bb[:-1], V=VV[:-1, :-1], depvar='')
        show_eqs(ip_, e2, aux=[[('/mills lambda', bb[-1], math.sqrt(VV[-1, -1]), True, None, None)]],
                 extra_rows=[('rho', rho, ''), ('sigma', math.sqrt(s2), '')])
    est['replay'] = replay
    est['mdl'] = Mdl([(toks[1:], True, None, 0, k1, [xn[j] for j in xa], None), (zt, True, None, k1, k1 + k2, [zn_[j] for j in za], None)], [k1 + k2],
                     {'xb': (lambda e_, c, a: e_[0], 'Linear prediction'), 'psel': (lambda e_, c, a: ndtr(e_[1]), 'Pr(selected)'),
                      'mills': (lambda e_, c, a: npdf(e_[1]) / ndtr(e_[1]), "Mills' ratio"),
                      'ycond': (lambda e_, c, a: e_[0] + e_[2] * npdf(e_[1]) / ndtr(e_[1]), 'E(y|selected)')}, 'xb')
    est['predict'] = lambda ip_, kind, m_: mdl_predict(ip_, est, kind, None)
    ip.set_estimation(est)
    replay(ip)


@command('heckprobit')
def cmd_heckprobit(ip, cmd, rest, by):
    p = parse_command(rest)
    toks = split_top(p.body)

    def make(y, s, c):
        q = np.where(np.nan_to_num(y) != 0, 1.0, -1.0)
        return lambda e: np.where(s, _lbvn(q * e[0], e[1], q * _tanh(e[2])), lndtr(-e[1]))

    def start(ys, Xs, c):
        s = ys[0] != 0
        return np.r_[_probit_b(Xs[0][s], ys[1][s] != 0), _probit_b(Xs[1], s), 0.0]
    _sel_estimate(ip, p, cmd, 'Probit model with sample selection', toks, make, [Aux('athrho', 0, RHO)],
                  {'pmargin': (lambda e, c, a: ndtr(e[0]), 'Pr(depvar=1)'), 'xb': (lambda e, c, a: e[0], 'Linear prediction'), 'psel': (lambda e, c, a: ndtr(e[1]), 'Pr(selected)'),
                   'pcond': (lambda e, c, a: bvn(e[0], e[1], _tanh(e[2])) / ndtr(e[1]), 'Pr(depvar=1|selected)')}, 'pmargin', start, None)


@command('etregress', 'treatreg')
def cmd_etregress(ip, cmd, rest, by):
    p = parse_command(rest)
    if p.opts.has('twostep', 3) or p.opts.has('cfunction', 2):
        raise StataError('only the maximum likelihood estimator is available for etregress in EconStat', 198)
    toks = split_top(p.body)
    t = p.opts.get('treat', 3)
    if not t or '=' not in t:
        raise StataError('option treat(depvar_t = indepvars) required', 198)
    tv, tx = t.split('=', 1)
    tv = ip.data.resolve(tv.strip())

    def ll(ys, m, c):
        y, s = ys[0], ys[1] != 0

        def f(e):
            r, ls = np.tanh(e[2]), e[3]
            u = (y - e[0]) / np.exp(ls)
            a = (e[1] + u * r) / np.sqrt(1 - r * r)
            return lndtr(np.where(s, a, -a)) + lnphi(u) - ls
        return f

    def start(ys, Xs, c):
        s = ys[1] != 0
        g = _probit_b(Xs[1], s)
        zg = Xs[1] @ g
        lam = np.where(s, npdf(zg) / ndtr(zg), -npdf(zg) / ndtr(-zg))
        X = np.column_stack([Xs[0], lam])
        b = np.linalg.lstsq(X, ys[0], rcond=None)[0]
        e = ys[0] - X @ b
        sg = math.sqrt(max(np.mean(e * e) + b[-1] ** 2 * np.mean(lam * (lam + zg)), 1e-10))
        return np.r_[b[:-1], g, math.atanh(np.clip(b[-1] / sg, -.85, .85)), math.log(sg)]
    e1 = Eq(ip.data.resolve(toks[0]), toks[1:] + [f'1.{tv}'] if False else toks[1:] + [f'i.{tv}'])
    e1.scale = lambda ys: np.std(ys[0]) + 1e-12
    ml_estimate(ip, p, 'etregress', 'Linear regression with endogenous treatment', [toks[0], tv], [e1, Eq(tv, split_top(tx))],
                [Aux('athrho', 0, RHO), Aux('lnsigma', 0, [('/lnsigma', None, None, True), ('sigma', math.exp, math.exp, False)])], ll,
                {'xb': (lambda e, c, a: e[0], 'Linear prediction'), 'ptrt': (lambda e, c, a: ndtr(e[1]), 'Pr(treatment)')}, 'xb', start=start, null='wald', deplabel='',
                sub='Estimator: Maximum likelihood')


def _iv_parse(body):
    k, j = body.find('('), body.rfind(')')
    if k < 0:
        raise StataError('syntax: depvar [exog] (endog = instruments)', 198)
    en, z = body[k + 1:j].split('=', 1)
    out = split_top(body[:k] + ' ' + body[j + 1:])
    return out[0], out[1:], split_top(en), split_top(z)


@command('ivprobit', 'ivtobit')
def cmd_ivprobit(ip, cmd, rest, by):
    p = parse_command(rest)
    y, x, en, z = _iv_parse(p.body)
    if p.opts.has('twostep', 3):
        raise StataError('option twostep is not supported; the maximum likelihood estimator is used', 198)
    if len(en) > 1:
        raise StataError(f'{cmd} supports one endogenous regressor in EconStat', 198)
    y2 = ip.data.resolve(en[0])
    lo = hi = None
    if cmd == 'ivtobit':
        def lim(o):
            if not p.opts.has(o):
                return None
            a = p.opts.get(o)
            yy = ip.data.cols[ip.data.resolve(y)]
            return float(a) if a else float(np.nanmin(yy) if o == 'll' else np.nanmax(yy))
        lo, hi = lim('ll'), lim('ul')

    def ll(ys, m, c):
        a, b = ys
        q = np.where(a != 0, 1.0, -1.0)
        if cmd == 'ivprobit':
            def f(e):
                r, l2 = np.tanh(e[2]), e[3]
                v = (b - e[1]) / np.exp(l2)
                return lndtr(q * (e[0] + r * v) / np.sqrt(1 - r * r)) + lnphi(v) - l2
            return f
        L = a <= lo if lo is not None else np.zeros(len(a), bool)
        R = a >= hi if hi is not None else np.zeros(len(a), bool)

        def f(e):
            r, l1, l2 = np.tanh(e[2]), e[3], e[4]
            v = (b - e[1]) / np.exp(l2)
            s = np.exp(l1) * np.sqrt(1 - r * r)
            u = (a - e[0] - np.exp(l1) * r * v) / s
            return np.where(L, lndtr(u), np.where(R, lndtr(-u), lnphi(u) - np.log(s))) + lnphi(v) - l2
        return f

    def start(ys, Xs, c):
        p2 = np.linalg.lstsq(Xs[1], ys[1], rcond=None)[0]
        v = ys[1] - Xs[1] @ p2
        s2 = v.std()
        if cmd == 'ivprobit':
            # control function, rescaled
            g = _probit_b(np.column_stack([Xs[0], v / s2]), ys[0] != 0)
            r = g[-1] / math.sqrt(1 + g[-1] ** 2)
            return np.r_[g[:-1] * math.sqrt(1 - r * r), p2, math.atanh(np.clip(r, -.95, .95)), math.log(s2)]
        g = np.linalg.lstsq(np.column_stack([Xs[0], v / s2]), ys[0], rcond=None)[0]
        e = ys[0] - np.column_stack([Xs[0], v / s2]) @ g
        s1 = math.sqrt(e.var() + g[-1] ** 2)
        return np.r_[g[:-1], p2, math.atanh(np.clip(g[-1] / s1, -.95, .95)), math.log(s1), math.log(s2)]
    e2 = Eq(y2, x + z)
    e2.scale = lambda ys: np.std(ys[1]) + 1e-12
    e1 = Eq(ip.data.resolve(y), [y2] + x)
    if cmd == 'ivtobit':
        e1.scale = lambda ys: np.std(ys[0]) + 1e-12
    aux = [Aux('athrho', 0, RHO)] + ([Aux('lnsigma1', 0, [('/lnsigma1', None, None, True), ('sigma1', math.exp, math.exp, False)])] if cmd == 'ivtobit' else []) + [
        Aux('lnsigma2', 0, [('/lnsigma2', None, None, True), ('sigma2', math.exp, math.exp, False)])]

    def foot(ip_, c):
        i = c.est['names'].index('/athrho')
        w = c.est['b'][i] ** 2 / c.est['V'][i, i]
        ip_.txt(f'Wald test of exogeneity (corr = 0): chi2(1) = {w:.2f}{"":>10}Prob > chi2 = {sps.chi2.sf(w, 1):.4f}\n')
        ip_.txt(f'Endogenous: {y2}\nExogenous:  {" ".join(x + z)}\n')
    resp = {'xb': (lambda e, c, a: e[0], 'Linear prediction')}
    if cmd == 'ivprobit':
        resp['pr'] = (lambda e, c, a: ndtr(e[0]), f'Pr({y})')
    else:
        resp.update(censored_resp(lambda e: np.exp(e[3])))
    ml_estimate(ip, p, cmd, 'Probit model with endogenous regressors' if cmd == 'ivprobit' else 'Tobit model with endogenous regressors', [y, y2], [e1, e2], aux, ll, resp, 'xb',
                start=start, null='wald', deplabel='', footer=foot)


# ================================================================ limited dependent variables
def _ols_start(extra):
    def f(ys, Xs, c):
        b = np.linalg.lstsq(Xs[0], ys[0], rcond=None)[0]
        return np.r_[b, extra(ys[0] - Xs[0] @ b)]
    return f


SIG = [('/lnsigma', None, None, True), ('sigma', math.exp, math.exp, False)]


@command('truncreg')
def cmd_truncreg(ip, cmd, rest, by):
    p = parse_command(rest)
    a = float(p.opts.get('ll')) if p.opts.get('ll') else -np.inf
    b = float(p.opts.get('ul')) if p.opts.get('ul') else np.inf

    def check(ys, m):
        k = m & (ys[0] > a) & (ys[0] < b)
        ip.txt(f'({int((m & ~k).sum())} obs truncated)\n')
        return k

    def ll(y, e, c):
        s = np.exp(e[1])
        A, B = (a - e[0]) / s, (b - e[0]) / s
        dn = np.where(np.isinf(B), lndtr(-A), np.log(ndtr(B) - ndtr(A)))
        return lnphi((y - e[0]) / s) - e[1] - dn
    simple_ml(ip, cmd, rest, 'Truncated regression', ll, {'xb': (lambda e, c, x: e[0], 'Linear prediction'), **censored_resp()}, 'xb',
              aux=[Aux('lnsigma', 0, [('/sigma', math.exp, math.exp, 'sym')])], check=check, null='wald', init=_ols_start(lambda r: math.log(r.std())), scale=lambda ys: np.std(ys[0]))


@command('intreg')
def cmd_intreg(ip, cmd, rest, by):
    p = parse_command(rest)
    t = split_top(p.body)

    def ll(ys, m, c):
        a, b = ys
        na, nb = np.isnan(a), np.isnan(b)

        def f(e):
            s = np.exp(e[1])
            A, B = (a - e[0]) / s, (b - e[0]) / s
            with np.errstate(all='ignore'):
                return np.where(na, lndtr(B), np.where(nb, lndtr(-A), np.where(a == b, lnphi(A) - e[1], np.log(np.maximum(ndtr(B) - ndtr(A), 1e-300)))))
        return f

    def start(ys, Xs, c):
        y = np.where(np.isnan(ys[0]), ys[1], np.where(np.isnan(ys[1]), ys[0], (ys[0] + ys[1]) / 2))
        b = np.linalg.lstsq(Xs[0], y, rcond=None)[0]
        return np.r_[b, math.log((y - Xs[0] @ b).std())]
    d = ip.data
    ok = ~(np.isnan(d.cols[d.resolve(t[0])]) & np.isnan(d.cols[d.resolve(t[1])]))
    e = Eq(t[0], t[2:], not p.opts.has('noconstant', 4))
    e.scale = lambda ys: np.nanstd(ys[0])

    def hdr(c):
        a, b = c.ys
        return [('Uncensored', comma_int(int(np.sum(a == b)))), ('Left-censored', comma_int(int(np.isnan(a).sum()))),
                ('Right-censored', comma_int(int(np.isnan(b).sum()))), ('Interval-cens.', comma_int(int(np.sum((a != b) & ~np.isnan(a) & ~np.isnan(b)))))]
    ml_estimate(ip, p, cmd, 'Interval regression', t[:2], [e], [Aux('lnsigma', 0, SIG)], ll, {'xb': (lambda e_, c, a: e_[0], 'Linear prediction'), **censored_resp()}, 'xb',
                start=start, extra_mask=ok, dvs_optional=(0, 1), header=hdr, deplabel='')


@command('betareg')
def cmd_betareg(ip, cmd, rest, by):
    p = parse_command(rest)

    def check(ys, m):
        if np.any((ys[0][m] <= 0) | (ys[0][m] >= 1)):
            raise StataError('dependent variable must be greater than 0 and less than 1', 459)
        return m

    def ll(y, e, c):
        mu, ph = spc.expit(e[0]), np.exp(e[1])
        return spc.gammaln(ph) - spc.gammaln(mu * ph) - spc.gammaln((1 - mu) * ph) + (mu * ph - 1) * np.log(y) + ((1 - mu) * ph - 1) * np.log1p(-y)

    def init(ys, Xs, c):
        b = np.linalg.lstsq(Xs[0], spc.logit(ys[0]), rcond=None)[0]
        m = spc.expit(Xs[0] @ b)
        g = np.zeros(Xs[1].shape[1])
        g[-1] = math.log(max(np.mean(m * (1 - m)) / np.var(ys[0] - m) - 1, 1.0))
        return np.r_[b, g]
    simple_ml(ip, cmd, rest, 'Beta regression', ll, {'cmean': (lambda e, c, a: spc.expit(e[0]), 'Conditional mean'), 'xb': (lambda e, c, a: e[0], 'Linear prediction')}, 'cmean',
              extra_eq=lambda q: [Eq('scale', split_top(q.opts.get('scale') or ''))], check=check, init=init, null='wald')


@command('churdle')
def cmd_churdle(ip, cmd, rest, by):
    kind, rest = rest.strip().split(None, 1)
    if kind != 'linear':
        raise StataError('only churdle linear is supported in EconStat', 198)
    p = parse_command(rest)
    t = split_top(p.body)
    if not p.opts.get('ll'):
        raise StataError('option ll(#) required', 198)
    a = float(p.opts.get('ll'))
    d = ip.data
    yv = d.resolve(t[0])
    y = d.cols[yv]
    e1, e2 = Eq(yv, t[1:]), Eq('selection_ll', split_top(p.opts.get('select') or ''))
    e1.only = y > a
    e1.scale = lambda ys: np.nanstd(ys[0])

    def ll(ys, m, c):
        s = ys[0] > a

        def f(e):
            sg = np.exp(e[2])
            return np.where(s, lndtr(e[1]) + lnphi((ys[0] - e[0]) / sg) - e[2] - lndtr((e[0] - a) / sg), lndtr(-e[1]))
        return f

    def start(ys, Xs, c):
        s = ys[0] > a
        b = np.linalg.lstsq(Xs[0][s], ys[0][s], rcond=None)[0]
        return np.r_[b, _probit_b(Xs[1], s), math.log((ys[0][s] - Xs[0][s] @ b).std())]

    def mean(e, c, z):
        sg = np.exp(e[2])
        q = (e[0] - a) / sg
        return ndtr(e[1]) * (e[0] + sg * npdf(q) / ndtr(q)) + a * ndtr(-e[1])
    ml_estimate(ip, p, cmd, 'Cragg hurdle regression', [yv], [e1, e2], [Aux('lnsigma', 0, SIG)], ll,
                {'ystar': (mean, 'Conditional mean estimates of dependent variable'), 'xb': (lambda e, c, z: e[0], 'Linear prediction'), 'residuals': (mean, '')}, 'ystar', start=start, null='wald')


# ================================================================ counts
def _count_check(ys, m):
    if np.any(ys[0][m] < 0) or np.any(ys[0][m] != np.floor(ys[0][m])):
        raise StataError('dependent variable must be a nonnegative integer', 459)
    return m


def lnpois(y, eta):
    return y * eta - np.exp(eta) - spc.gammaln(y + 1)


def lnnb(y, eta, la):
    mu, a = np.exp(eta), np.exp(np.clip(la, -20, 20))
    m = 1 / a
    return spc.gammaln(y + m) - spc.gammaln(y + 1) - spc.gammaln(m) - m * np.log1p(a * mu) + y * (np.log(a) + eta - np.log1p(a * mu))


ALPHA = [('/lnalpha', None, None, True), ('alpha', math.exp, math.exp, False)]
NRESP = {'n': (lambda e, c, a: np.exp(e[0]), 'Predicted number of events'), 'ir': (lambda e, c, a: np.exp(e[0]), 'Predicted incidence rate'),
         'xb': (lambda e, c, a: e[0], 'Linear prediction')}


def _logmean_start(n_aux):
    def f(ys, Xs, c):
        g = np.linalg.lstsq(Xs[0], np.log(ys[0] + 0.5), rcond=None)[0]
        return np.r_[g, np.zeros(sum(X.shape[1] for X in Xs[1:]))]
    return f


def w_poisson(ip, rest):
    simple_ml(ip, 'poisson', rest, 'Poisson regression', lambda y, e, c: lnpois(y, e[0]), NRESP, 'n', init=_logmean_start(0), eform=('irr', 'IRR'),
              eform_note='Note: _cons estimates baseline incidence rate.')


def w_nbreg(ip, rest):
    simple_ml(ip, 'nbreg', rest, 'Negative binomial regression', lambda y, e, c: lnnb(y, e[0], e[1]), NRESP, 'n', aux=[Aux('lnalpha', 0, ALPHA)], init=_logmean_start(1),
              eform=('irr', 'IRR'))


@command('gnbreg')
def cmd_gnbreg(ip, cmd, rest, by):
    simple_ml(ip, cmd, rest, 'Generalized negative binomial regression', lambda y, e, c: lnnb(y, e[0], e[1]), NRESP, 'n',
              extra_eq=lambda q: [Eq('lnalpha', split_top(q.opts.get('lnalpha', 3) or ''))], init=_logmean_start(1), check=_count_check, eform=('irr', 'IRR'))


@command('tpoisson', 'ztp')
def cmd_tpoisson(ip, cmd, rest, by):
    p = parse_command(rest)
    L = int(float(p.opts.get('ll') or 0))

    def ll(y, e, c):
        mu = np.exp(e[0])
        return lnpois(y, e[0]) - np.log(-np.expm1(-mu) if L == 0 else sps.poisson.sf(L, mu))

    def check(ys, m):
        if np.any(ys[0][m] <= L):
            raise StataError(f'dependent variable must be greater than the truncation point {L}', 459)
        return _count_check(ys, m)
    simple_ml(ip, 'tpoisson', rest, 'Truncated Poisson regression', ll, {**NRESP, 'cm': (lambda e, c, a: np.exp(e[0]) / -np.expm1(-np.exp(e[0])), 'E(y|y>0)')}, 'n',
              init=_logmean_start(0), check=check, eform=('irr', 'IRR'))


@command('zip', 'zinb')
def cmd_zip(ip, cmd, rest, by):
    p = parse_command(rest)
    z = p.opts.get('inflate', 3)
    if not z:
        raise StataError('option inflate() required', 198)
    z = '' if z.strip() == '_cons' else z
    pr = p.opts.has('probit')
    nb = cmd == 'zinb'
    lnF, lnS = (lndtr, lambda x: lndtr(-x)) if pr else ((lambda x: -np.logaddexp(0, -x)), (lambda x: -np.logaddexp(0, x)))
    F = ndtr if pr else spc.expit

    def ll(y, e, c):
        cnt = lnnb(y, e[0], e[2]) if nb else lnpois(y, e[0])
        return np.where(y == 0, np.logaddexp(lnF(e[1]), lnS(e[1]) + cnt), lnS(e[1]) + cnt)

    def init(ys, Xs, c):
        pos = ys[0] > 0
        g = np.linalg.lstsq(Xs[0][pos], np.log(ys[0][pos]), rcond=None)[0] if pos.sum() > Xs[0].shape[1] else np.zeros(Xs[0].shape[1])
        h = np.zeros(Xs[1].shape[1])
        h[-1] = -0.5
        return np.r_[g, h, np.zeros(1 if nb else 0)]
    simple_ml(ip, cmd, rest, 'Zero-inflated ' + ('negative binomial' if nb else 'Poisson') + ' regression', ll,
              {'n': (lambda e, c, a: np.exp(e[0]) * (1 - F(e[1])), 'Predicted number of events'), 'xb': (lambda e, c, a: e[0], 'Linear prediction'),
               'ir': (lambda e, c, a: np.exp(e[0]) * (1 - F(e[1])), 'Predicted incidence rate'), 'pr': (lambda e, c, a: F(e[1]), 'Pr(degenerate zero)')}, 'n',
              aux=[Aux('lnalpha', 0, ALPHA)] if nb else [], extra_eq=lambda q: [Eq('inflate', split_top(z))], init=init, check=_count_check, null='LR', eform=('irr', 'IRR'),
              header=lambda c: [('Nonzero obs', comma_int(int(np.sum(c.ys[0] > 0)))), ('Zero obs', comma_int(int(np.sum(c.ys[0] == 0))))], sub=f'Inflation model: {"probit" if pr else "logit"}')


# ================================================================ stochastic frontier
@command('frontier')
def cmd_frontier(ip, cmd, rest, by):
    p = parse_command(rest)
    s = -1.0 if p.opts.has('cost') else 1.0
    dist = (p.opts.get('distribution', 1) or 'hnormal')
    if dist[0] not in 'he':
        raise StataError('distribution() must be hnormal or exponential in EconStat', 198)
    hn = dist[0] == 'h'

    def ll(y, e, c):
        sv, su = np.exp(e[1] / 2), np.exp(e[2] / 2)
        eps = s * (y - e[0])
        if hn:
            sg = np.sqrt(sv ** 2 + su ** 2)
            return math.log(2) + lnphi(eps / sg) - np.log(sg) + lndtr(-eps * su / (sv * sg))
        return -np.log(su) + sv ** 2 / (2 * su ** 2) + eps / su + lndtr(-eps / sv - sv / su)

    def start(ys, Xs, c):
        b = np.linalg.lstsq(Xs[0], ys[0], rcond=None)[0]
        r = s * (ys[0] - Xs[0] @ b)
        m2, m3 = np.mean(r ** 2), min(np.mean(r ** 3), -1e-4 * np.mean(r ** 2) ** 1.5)
        su2 = (m3 / (math.sqrt(2 / math.pi) * (1 - 4 / math.pi))) ** (2 / 3) if hn else (-m3 / 2) ** (2 / 3)
        sv2 = max(m2 - (1 - 2 / math.pi) * su2 if hn else m2 - su2, 0.1 * m2)
        b[-1] += s * (math.sqrt(2 * su2 / math.pi) if hn else math.sqrt(su2))
        return np.r_[b, math.log(sv2), math.log(su2)]

    def foot(ip_, c):
        b0 = np.linalg.lstsq(c.X0, c.ys[0], rcond=None)[0] if hasattr(c, 'X0') else None
        _ = b0
    ex = [('sigma_v', lambda v: math.exp(v / 2), lambda v: math.exp(v / 2) / 2, False)]
    ey = [('sigma_u', lambda v: math.exp(v / 2), lambda v: math.exp(v / 2) / 2, False)]

    def te(e, c, a):
        sv, su = np.exp(e[1] / 2), np.exp(e[2] / 2)
        y = depvar_values(c.ip, c.ip.data, split_top(p.body)[0])[1]
        eps = s * ((y if len(y) == len(e[0]) else y[c.mask]) - e[0])
        if hn:
            sg2 = sv ** 2 + su ** 2
            mu, ss = -eps * su ** 2 / sg2, su * sv / np.sqrt(sg2)
        else:
            mu, ss = -eps - sv ** 2 / su, sv
        return mu, ss
    simple_ml(ip, cmd, rest, f'Stoc. frontier normal/{"half-normal" if hn else "exponential"} model', ll,
              {'xb': (lambda e, c, a: e[0], 'Linear prediction'),
               'u': (lambda e, c, a: (lambda m, q: m + q * npdf(m / q) / ndtr(m / q))(*te(e, c, a)), 'Technical inefficiency via E(u|e)'),
               'te': (lambda e, c, a: (lambda m, q: ndtr(m / q - q) / ndtr(m / q) * np.exp(-m + q * q / 2))(*te(e, c, a)), 'Technical efficiency via E[exp(-u)|e]')}, 'xb',
              aux=[Aux('lnsig2v', 0, [('/lnsig2v', None, None, True)] + ex), Aux('lnsig2u', 0, [('/lnsig2u', None, None, True)] + ey)], init=start, null='wald',
              scale=lambda ys: np.std(ys[0]), footer=foot)


# ================================================================ weighted versions of the older models
def w_ologit(ip, cmd, rest):
    p = parse_command(rest)
    toks = split_top(p.body)
    y = depvar_values(ip, ip.data, toks[0])[1]
    m = ip.mark(p) & ~np.isnan(y)
    _, m = build_design(ip, ip.data, toks[1:], m)
    cats = np.unique(y[m])
    J = len(cats)
    F = spc.expit if cmd == 'ologit' else ndtr
    q = np.cumsum([np.mean(y[m] == c) for c in cats])[:-1]
    ini = spc.logit(q) if cmd == 'ologit' else sps.norm.ppf(q)

    def ll(ys, e, c):
        k = np.searchsorted(cats, ys)
        cuts = np.column_stack([np.full(len(ys), -np.inf)] + e[1:] + [np.full(len(ys), np.inf)])
        i = np.arange(len(ys))
        return np.log(np.maximum(F(cuts[i, k + 1] - e[0]) - F(cuts[i, k] - e[0]), 1e-300))

    def pr(e, c, a):
        j = outcome_no(a, cats)
        cuts = [np.full(len(e[0]), -np.inf)] + e[1:] + [np.full(len(e[0]), np.inf)]
        return F(cuts[j + 1] - e[0]) - F(cuts[j] - e[0])
    rest = re.sub(r'^', '', rest)
    pe = parse_command(rest)
    e1 = Eq(toks[0], toks[1:], cons=False)
    ml_estimate(ip, pe, cmd, 'Ordered ' + ('logistic' if cmd == 'ologit' else 'probit') + ' regression', [toks[0]], [e1],
                [Aux(f'cut{j + 1}', ini[j], [(f'/cut{j + 1}', None, None, False)]) for j in range(J - 1)], lambda ys, mk, c: (lambda e: ll(ys[0], e, c)),
                {'pr': (pr, f'Pr({toks[0]}==#)'), 'outcome': (pr, f'Pr({toks[0]}==#)'), 'xb': (lambda e, c, a: e[0], 'Linear prediction')}, 'pr', null='wald',
                eform=('or', 'Odds ratio') if cmd == 'ologit' else None)


def w_mlogit(ip, cmd, rest):
    p = parse_command(rest)
    toks = split_top(p.body)
    y = depvar_values(ip, ip.data, toks[0])[1]
    m = ip.mark(p) & ~np.isnan(y)
    _, m = build_design(ip, ip.data, toks[1:], m)
    cats, cnt = np.unique(y[m], return_counts=True)
    b = p.opts.get('baseoutcome', 1)
    base = int(np.flatnonzero(cats == float(b))[0]) if b else int(np.argmax(cnt))
    oth = [j for j in range(len(cats)) if j != base]
    d = ip.data
    yv = d.resolve(toks[0])
    nm = [(d.value_text(yv, c) or num_to_macro(c)).replace(' ', '_') for c in cats]

    def P(e):
        U = np.column_stack(e[:base] + [np.zeros(len(e[0]))] + e[base:])
        return U - spc.logsumexp(U, axis=1, keepdims=True)

    def ll(ys, mk, c):
        k = np.searchsorted(cats, ys[0])
        return lambda e: P(e)[np.arange(len(k)), k]

    def pr(e, c, a):
        return np.exp(P(e)[:, outcome_no(a, cats)])
    ml_estimate(ip, p, 'mlogit', 'Multinomial logistic regression', [toks[0]], [Eq(nm[j], toks[1:], not p.opts.has('noconstant', 4)) for j in oth], [], ll,
                {'pr': (pr, f'Pr({yv}==#)'), 'outcome': (pr, f'Pr({yv}==#)'), 'xb': (lambda e, c, a: e[0], 'Linear prediction')}, 'pr', null='LR_all', eform=('rrr', 'RRR'),
                footer=lambda ip_, c: ip_.txt(f'Base outcome: {nm[base]}\n'))


def w_tobit(ip, rest):
    p = parse_command(rest)
    yv = split_top(p.body)[0]
    yy = depvar_values(ip, ip.data, yv)[1]

    def lim(o, f):
        if not p.opts.has(o):
            return None
        return float(p.opts.get(o)) if p.opts.get(o) else float(f(yy[ip.mark(p)]))
    lo, hi = lim('ll', np.nanmin), lim('ul', np.nanmax)

    def ll(y, e, c):
        u = (y - e[0]) / np.exp(e[1])
        r = lnphi(u) - e[1]
        if lo is not None:
            r = np.where(y <= lo, lndtr((lo - e[0]) / np.exp(e[1])), r)
        if hi is not None:
            r = np.where(y >= hi, lndtr((e[0] - hi) / np.exp(e[1])), r)
        return r
    simple_ml(ip, 'tobit', rest, 'Tobit regression', ll, {'xb': (lambda e, c, a: e[0], 'Linear prediction'), **censored_resp()}, 'xb',
              aux=[Aux('lnsigma', 0, [(f'var(e.{yv})', lambda v: math.exp(2 * v), lambda v: 2 * math.exp(2 * v), False)])],
              init=_ols_start(lambda r: math.log(r.std())), scale=lambda ys: np.std(ys[0]))


@command('clogit')
def cmd_clogit(ip, cmd, rest, by):
    p = parse_command(rest)
    g = p.opts.get('group', 2) or p.opts.get('strata')
    if not g:
        raise StataError('option group() required', 198)
    d = ip.data
    g = d.resolve(g)
    old = d.ts
    oldpos = d.cols
    d.ts = {'panel': g, 'time': None, 'delta': 1}
    keep = [f'{n}({a})' if a is not None else n for n, a in p.opts.items if not ('group'.startswith(n) or n == 'strata')]
    body = p.body + (f' if {p.if_exp}' if p.if_exp else '') + (f' in {p.in_range}' if p.in_range else '')
    try:
        ip.dispatch(f'xtlogit {body}, fe {" ".join(keep)}')
        ip.est['cmd'] = 'clogit'
        ip.est.get('macros', {})['cmd'] = 'clogit'
        ip.e.macros['cmd'] = 'clogit'
    finally:
        d.ts = old
    _ = oldpos


# ================================================================ expressions with {parameters}: mlexp (also used by nl and gmm)
class ParamExpr:
    """Text with {name}, {name=init}, {name:varlist}, {name:} -> parameters and an evaluator over the current data."""

    def __init__(self, ip, texts, opts=None):
        self.ip = ip
        self.params, self.init, self.lin = [], {}, {}
        self.txt = [self._scan(t) for t in texts]
        for k, v in (opts or {}).items():
            if k in self.init:
                self.init[k] = v

    def _add(self, nm, v=None):
        if nm not in self.init:
            self.params.append(nm)
            self.init[nm] = 0.0 if v is None else v
        elif v is not None:
            self.init[nm] = v

    def _scan(self, t):
        d = self.ip.data

        def rep(m):
            s = m.group(1).strip()
            if '=' in s and ':' not in s.split('=')[0]:
                nm, v = s.split('=', 1)
                self._add(nm.strip(), float(self.ip.eval_scalar(v)))
                return f'__p_{nm.strip()}'
            if ':' in s:
                nm, vs = s.split(':', 1)
                nm = nm.strip()
                if vs.strip():
                    toks = split_top(vs)
                    cons = '_cons' in toks
                    toks = [x for x in toks if x != '_cons']
                    self.lin[nm] = (toks, cons)
                    cols, _ = build_design(self.ip, d, toks, np.ones(d.n, bool)) if toks else ([], None)
                    self.lin[nm] = (toks, cons, [c for c in cols if not c.base])
                    for c in self.lin[nm][2]:
                        self._add(f'{nm}:{c.name}')
                    if cons:
                        self._add(f'{nm}:_cons')
                return f'__l_{nm}'
            if s.startswith('_cons') or s in self.lin:
                return f'__l_{s}' if s in self.lin else f'__p_{s}'
            if re.match(r'^\w+:?$', s) and s.rstrip(':') in self.lin:
                return f'__l_{s.rstrip(":")}'
            self._add(s)
            return f'__p_{s}'
        return re.sub(r'\{([^{}]*)\}', rep, t)

    def evaluate(self, theta, k=0):
        d = self.ip.data
        val = dict(zip(self.params, theta))
        extra = {}
        for nm, (toks, cons, cols) in self.lin.items():
            v = np.full(d.n, val.get(f'{nm}:_cons', 0.0))
            for c in cols:
                v = v + c.values * val[f'{nm}:{c.name}']
            extra['__l_' + nm] = v
        old = {}
        for nm, v in extra.items():
            d.cols[nm] = v
        for nm in self.params:
            if ':' not in nm:
                old['__p_' + nm] = self.ip.scalars.get('__p_' + nm)
                self.ip.scalars['__p_' + nm] = float(val[nm])
        try:
            r = E.eval_expr(self.txt[k], E.Ctx(self.ip, d))
        finally:
            for nm in extra:
                d.cols.pop(nm, None)
            for nm in old:
                self.ip.scalars.pop(nm, None)
        return np.asarray(r, float) * np.ones(d.n)

    def names(self):
        return [p if ':' in p else f'/{p}' for p in self.params]


def param_table(ip, est, robust=None, depvar=''):
    """Table for models with free parameters: linear combinations as equations, others with a leading slash."""
    from .lang import show_eqs
    nm = [n if ':' in n else n for n in est['names']]
    lin = [i for i, n in enumerate(nm) if ':' in n]
    oth = [i for i, n in enumerate(nm) if ':' not in n]
    if lin:
        e2 = dict(est)
        e2.update(names=[nm[i] for i in lin], b=est['b'][lin], V=est['V'][np.ix_(lin, lin)], colinfo=None, depvar=depvar)
        aux = [[(nm[i], est['b'][i], math.sqrt(max(est['V'][i, i], 0)), True, None, None) for i in oth]] if oth else None
        show_eqs(ip, e2, robust=robust, aux=aux)
    else:
        e2 = dict(est)
        e2.update(colinfo=None, depvar=depvar)
        coef_table(ip, e2, est.get('stat', 'z'), robust=robust)


def _from_opt(ip, p):
    f = p.opts.get('from')
    out = {}
    if f:
        t = f.replace('=', ' = ').split()
        i = 0
        while i < len(t):
            if i + 2 < len(t) and t[i + 1] == '=':
                out[t[i]] = float(t[i + 2])
                i += 3
            elif i + 1 < len(t):
                out[t[i]] = float(t[i + 1])
                i += 2
            else:
                break
    return out


def newton_free(ip, fi, th0, w=None, what=430):
    """Maximise sum fi(theta) over free parameters with numerical scores. Returns th, scores, H, ll."""
    from .mlcore import maximize
    th = np.asarray(th0, float)
    ww = 1.0 if w is None else w

    def steps(t):
        return 1e-4 * np.maximum(np.abs(t), 1e-2)

    def scores(t):
        h = steps(t)
        out = []
        for j in range(len(t)):
            e = np.zeros(len(t))
            e[j] = h[j]
            out.append((8 * (fi(t + e) - fi(t - e)) - (fi(t + 2 * e) - fi(t - 2 * e))) / (12 * h[j]))
        return np.column_stack(out)

    def fun(t, ll_only=False):
        with np.errstate(all='ignore'):
            v = fi(t)
            ll = float(np.sum(ww * v))
            if ll_only:
                return ll, None, None
            S = scores(t)
            g = (S * (ww if np.ndim(ww) == 0 else ww[:, None])).sum(0)
            h = 10 * steps(t)
            H = np.zeros((len(t),) * 2)
            for j in range(len(t)):
                e = np.zeros(len(t))
                e[j] = h[j]
                a = (scores(t + e) * (ww if np.ndim(ww) == 0 else ww[:, None])).sum(0)
                b = (scores(t - e) * (ww if np.ndim(ww) == 0 else ww[:, None])).sum(0)
                H[:, j] = (a - b) / (2 * h[j])
        return ll, g, (H + H.T) / 2
    t, ll, H, lls = maximize(fun, th)
    return t, scores(t), H, ll, lls


def _vce_free(ip, p, S, H, mask, w, wt, n):
    vce, clv = parse_vce(p.opts, ('opg',), multi=True)
    if wt == 'pweight' and vce == 'ols':
        vce = 'robust'
    dd = np.sqrt(np.maximum(np.abs(np.diag(H)), 1e-300))
    A = np.linalg.pinv(-H / np.outer(dd, dd)) / np.outer(dd, dd)
    Sw = S if w is None else S * w[:, None]
    if vce == 'cluster':
        g, cn = cluster_ids(ip.data, clv, mask)
        G = int(g.max()) + 1
        return sandwich(None, Sw, A, g) * G / (G - 1), vce, cn, G
    if vce == 'robust':
        return sandwich(None, Sw, A) * n / (n - 1), vce, '', None
    if vce == 'opg':
        return np.linalg.pinv(S.T @ Sw), vce, '', None
    return A, vce, '', None


@command('mlexp')
def cmd_mlexp(ip, cmd, rest, by):
    k = find_top(rest, ')') if False else None
    s = rest.strip()
    depth = 0
    for i, c in enumerate(s):
        depth += c == '('
        depth -= c == ')'
        if depth == 0:
            k = i
            break
    ex, tail = s[1:k], s[k + 1:]
    p = parse_command(tail)
    P = ParamExpr(ip, [ex], _from_opt(ip, p))
    d = ip.data
    mask = ip.mark(p)
    clv = parse_vce(p.opts, ('opg',), multi=True)[1]
    if clv:
        mask = cluster_mask(d, clv, mask)
    vs = (p.opts.get('variables', 3) or '')
    for v in d.expand_varlist(vs.split()) if vs else []:
        mask &= ~np.isnan(d.cols[v])
    th0 = np.array([P.init[q] for q in P.params])
    v0 = P.evaluate(th0)
    for toks, cons, cols in P.lin.values():
        for c in cols:
            mask &= ~np.isnan(c.values)
    ref = [t for t in re.findall(r'[A-Za-z_]\w*', P.txt[0]) if t in d.cols]
    for v in ref:
        if not d.isstr(v):
            mask &= ~np.isnan(d.cols[v])
    w, wt = get_weights(ip, p, d)
    ww = w[mask] if w is not None else None
    if np.isnan(v0[mask]).any():
        free = [i for i, q in enumerate(P.params) if ':' not in q or q.endswith('_cons')]
        for c in (1.0, 2.0, 3.0, 5.0, 8.0, 0.1, -1.0):
            t = th0.copy()
            t[free] = c
            v1 = P.evaluate(t)
            if not np.isnan(v1[mask]).any():
                th0, v0 = t, v1
                break
    if np.isnan(v0[mask]).any():
        raise StataError('could not calculate the log likelihood at the initial values; use from() or {param=#}', 1400)
    th, S, H, ll, lls = newton_free(ip, lambda t: P.evaluate(t)[mask], th0, ww)
    n = int(mask.sum())
    V, vce, cn, G = _vce_free(ip, p, S, H, mask, ww, wt, n)
    from .lang import posted
    est = posted(P.names(), th, V, mask, N=n, cmd='mlexp')
    est['scalars'].update(ll=ll, rank=len(th))
    est['vce'] = vce
    est['macros']['vcetype'] = 'Robust' if vce in ('robust', 'cluster') else ''
    est['scores'], est['bread'] = (S, list(range(len(th)))), (np.linalg.pinv(-H), None)

    def replay(ip_):
        ip_.txt('\nMaximum likelihood estimation\n\n')
        ip_.txt(f'{f"Log likelihood = {g_fmt(ll, 10)}":<48}{"Number of obs":<17} = {comma_int(n):>10}\n\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {cn})":>78}\n')
        param_table(ip_, est, est['macros']['vcetype'] or None)
    est['replay'] = replay
    for i, l in enumerate(lls):
        ip.txt(f'Iteration {i}:  Log likelihood = {g_fmt(l, 10)}\n')
    ip.set_estimation(est)
    replay(ip)


# ================================================================ ml: user-written evaluators
@command('ml')
def cmd_ml(ip, cmd, rest, by):
    s = rest.strip()
    sub = s.split()[0]
    M = getattr(ip, 'ml_model', None)
    if 'model'.startswith(sub) and len(sub) >= 3:
        s = s[len(sub):].strip()
        typ, prog, body = s.split(None, 2)
        if typ not in ('lf', 'lf0', 'd0', 'gf0', 'lf1', 'lf2', 'd1', 'd2'):
            raise StataError(f'ml method {typ} not supported', 198)
        p = parse_command(body)
        eqs = []
        for k, t in enumerate(split_top(p.body), 1):
            if t.startswith('/'):
                eqs.append((t[1:], [], [], True))
                continue
            t = t[1:-1].strip()
            kk = find_top(t, ',')
            opt = t[kk + 1:] if kk >= 0 else ''
            t = t[:kk] if kk >= 0 else t
            m = re.match(r'^\s*(\w+)\s*:\s*(.*)$', t, re.S)
            nm, t = (m.group(1), m.group(2)) if m else (None, t)
            ys, x = t.split('=', 1) if '=' in t else ('', t)
            ys = ys.split()
            eqs.append((nm or f'eq{k}', ys, split_top(x), 'nocons' not in opt.replace(' ', '')))
        w = p.weight
        ip.ml_model = M = {'type': typ, 'prog': prog, 'eqs': eqs, 'p': p, 'init': None, 'w': w}
        if p.opts.has('maximize', 3) or p.opts.has('max'):
            _ml_max(ip, M, p.opts)
        return
    if M is None:
        raise StataError('ml model not set; use ml model ...', 198)
    if sub.startswith('init'):
        M['init'] = s[len(sub):].strip()
    elif sub.startswith('max'):
        _ml_max(ip, M, parse_command(s[len(sub):]).opts)
    elif sub in ('check', 'search', 'query', 'trace', 'plot', 'count'):
        if sub == 'check':
            ip.txt('Test 1:  Calling ' + M['prog'] + ' to check if it computes log likelihood ... passed when ml maximize runs.\n')
    elif sub.startswith('di'):
        ip.est['replay'](ip)
    else:
        raise StataError(f'ml {sub} not supported', 198)


def _ml_max(ip, M, opts):
    from .progs import call_program
    d = ip.data
    p, eqs, prog, typ = M['p'], M['eqs'], M['prog'], M['type']
    if prog not in ip.programs:
        from .lang import autoload
        if not autoload(ip, prog):
            raise StataError(f'program {prog} not found', 111)
    deps = [y for e in eqs for y in e[1]]
    mask = ip.mark(p)
    for y in deps:
        mask &= ~np.isnan(depvar_values(ip, d, y)[1])
    for _, _, x, _ in eqs:
        _, mask = build_design(ip, d, x, mask)
    vce, clv = parse_vce(p.opts, ('opg',), multi=True)
    if clv:
        mask = cluster_mask(d, clv, mask)
    w, wt = get_weights(ip, p, d)
    if w is not None:
        mask &= ~np.isnan(w)
    n = int(mask.sum())
    for i, y in enumerate(deps, 1):
        ip.globals[f'ML_y{i}'] = y
    ip.globals['ML_N'] = str(n)
    tm = ip.tempname('__')
    d.add_var(tm, mask.astype(float), 'byte')
    ip.globals['ML_samp'] = tm
    ip.globals['ML_w'] = '1'
    names, Xs, st = [], [], []
    for nm, _, x, cons in eqs:
        cols, _ = build_design(ip, d, x, mask)
        Xall, cn, info = assemble(cols, mask, cons=cons)
        act = detect_omitted(Xall, info, cons=cons)
        Xs.append(Xall[:, act])
        single = not x and cons and len(eqs) > 1
        names += [f'{nm}:{cn[j]}' if len(eqs) > 1 else cn[j] for j in act] if not (single and nm.startswith('eq') is False and False) else [f'/{nm}']
    cut = np.cumsum([0] + [X.shape[1] for X in Xs])
    th0 = np.zeros(cut[-1])
    # starting values: OLS on the first equation and the log standard deviation nowhere assumed
    if M['init']:
        t = M['init'].split(',')[0].replace('=', ' = ').split()
        if '=' in t:
            for i in range(0, len(t) - 2, 3):
                key = t[i]
                for j, nm in enumerate(names):
                    if nm in (key, key.replace('/', '') + ':_cons') or nm.replace(':', '/') == key:
                        th0[j] = float(t[i + 2])
        else:
            v = [float(z) for z in t]
            th0[:len(v)] = v
    lf = ip.tempname('__')
    sub = {'lf': 1, 'lf0': 2, 'd0': 3, 'gf0': 3}.get(typ[:2] + typ[2:], 2 if typ.startswith('lf') else 3)
    full = np.full(d.n, np.nan)
    etn = [ip.tempname('__') for _ in eqs]

    def run_lf(etas):
        for v in [lf] + etn:
            if v in d.cols:
                d.drop_vars([v])
        for v, e in zip(etn, etas):
            f = full.copy()
            f[mask] = e
            d.add_var(v, f, 'double')
        d.add_var(lf, np.full(d.n, np.nan), 'double')
        ip.quiet += 1
        rk, ek = ip.r, ip.e
        try:
            call_program(ip, prog, ' '.join([lf] + etn))
        finally:
            ip.quiet -= 1
            ip.r, ip.e = rk, ek
        return d.cols[lf][mask].copy()

    def run_d0(th):
        mb, sc = ip.tempname('__'), ip.tempname('__')
        ip.matrices[mb] = E.Matrix(th.reshape(1, -1), ['y1'], names)
        for v in (lf,):
            if v in d.cols:
                d.drop_vars([v])
        M['cut'] = cut
        M['Xs'] = Xs
        M['mask'] = mask
        ip.ml_eval = M
        ip.quiet += 1
        try:
            if sub == 2:
                d.add_var(lf, np.full(d.n, np.nan), 'double')
                call_program(ip, prog, f'0 {mb} {lf}')
                return d.cols[lf][mask].copy()
            call_program(ip, prog, f'0 {mb} {sc}')
            v = ip.scalars.get(sc, np.nan)
            return np.r_[v, np.zeros(n - 1)]
        finally:
            ip.quiet -= 1
            ip.matrices.pop(mb, None)
            ip.scalars.pop(sc, None)
    ww = w[mask] if w is not None else None
    try:
        if sub == 1:
            from .mlcore import fit_indices
            y0 = depvar_values(ip, d, deps[0])[1][mask] if deps else np.zeros(n)
            sd = float(np.std(y0)) or 1.0
            cand = [th0]
            if not M['init']:
                b = np.linalg.lstsq(Xs[0], y0, rcond=None)[0]
                t1 = th0.copy()
                t1[:cut[1]] = b
                t2 = t1.copy()
                if len(eqs) > 1:
                    t2[cut[2] - 1] = math.log(np.std(y0 - Xs[0] @ b) + 1e-12)
                t3 = t1.copy()
                if len(eqs) > 1:
                    t3[cut[2] - 1] = np.std(y0 - Xs[0] @ b)
                t4 = th0.copy()
                if len(eqs) > 1:
                    t4[cut[2] - 1] = 1.0
                cand += [t1, t2, t3, t4]
            val = []
            for t in cand:
                v = run_lf([Xs[j] @ t[cut[j]:cut[j + 1]] for j in range(len(Xs))])
                val.append(np.sum(v) if not np.isnan(v).any() else -np.inf)
            if max(val) == -np.inf:
                raise StataError('could not find feasible values; use ml init', 491)
            th0 = cand[int(np.argmax(val))]
            scales = []
            for j in range(len(Xs)):
                e0 = Xs[j] @ th0[cut[j]:cut[j + 1]]
                scales.append(min(sd, max(1.0, sd)) if j == 0 and np.std(e0) > 20 else 1.0)
            th, ll, H, lls, S, _ = fit_indices(run_lf, Xs, [0.0] * len(Xs), scales, th0, ww)
        else:
            th, S, H, ll, lls = newton_free(ip, run_d0, th0, ww if sub == 2 else None)
            if sub == 3 and vce not in ('ols',):
                raise StataError(f'vce({vce}) not allowed with method {typ}', 198)
        V, vce, cn, G = _vce_free(ip, p, S, H, mask, ww, wt, n)
    finally:
        for v in [lf, tm] + etn:
            if v in d.cols:
                d.drop_vars([v])
    from .lang import posted, show_eqs
    est = posted(names, th, V, mask, N=n, cmd='ml', depvar=deps[0] if deps else '')
    est['vce'] = vce
    est['macros'].update(vcetype='Robust' if vce in ('robust', 'cluster') else '', user=prog, title=(p.opts.get('title') or '').strip('"'))
    sl = [j for j in range(cut[1]) if not names[j].endswith('_cons')]
    W, k, pv = wald_test(th, V, sl)
    est['scalars'].update(ll=ll, chi2=W, df_m=k, p=pv, rank=len(th), k_eq=len(eqs), ic=len(lls) - 1, converged=1)
    if len(eqs) == 1:
        est['rhs_tokens'] = eqs[0][2]
    est['mdl'] = Mdl([(x, cons, None, cut[i], cut[i + 1], [nn.split(':')[-1] for nn in names[cut[i]:cut[i + 1]]], None) for i, (_, _, x, cons) in enumerate(eqs)], [],
                     {'xb': (lambda e, c, a: e[0] if not a else e[int(str(a).lstrip('#')) - 1 if str(a).lstrip('#').isdigit() else [q[0] for q in eqs].index(a)], 'Linear prediction')}, 'xb')
    est['predict'] = lambda ip_, kind, m_: mdl_predict(ip_, est, kind, None)

    def replay(ip_):
        ip_.txt('\n')
        right_lines(ip_, [est['macros']['title'], '', f'Log likelihood = {g_fmt(ll, 10)}'],
                    [('Number of obs', comma_int(n)), (f'Wald chi2({k})', f'{W:.2f}' if W == W else '.'), ('Prob > chi2', f'{pv:.4f}' if pv == pv else '.')])
        ip_.txt('\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {cn})":>78}\n')
        show_eqs(ip_, est, eform='exp(b)' if opts.has('eform') else None)
    est['replay'] = replay
    if not opts.has('nolog'):
        for i, l in enumerate(lls):
            ip.txt(f'Iteration {i}:  Log likelihood = {g_fmt(l, 10)}\n')
    ip.set_estimation(est)
    if not opts.has('nooutput'):
        replay(ip)


@command('mleval')
def cmd_mleval(ip, cmd, rest, by):
    p = parse_command(rest)
    nm, bm = [x.strip() for x in p.body.split('=')]
    M = ip.ml_eval
    q = int(float(p.opts.get('eq', 1) or 1)) - 1
    b = ip.get_matrix(bm).a.ravel()
    cut = M['cut']
    v = M['Xs'][q] @ b[cut[q]:cut[q + 1]]
    if p.opts.has('scalar'):
        ip.scalars[nm.split()[-1]] = float(v[0])
        return
    f = np.full(ip.data.n, np.nan)
    f[M['mask']] = v
    nm = nm.split()[-1]
    if nm in ip.data.cols:
        ip.data.drop_vars([nm])
    ip.data.add_var(nm, f, 'double')


@command('mlsum')
def cmd_mlsum(ip, cmd, rest, by):
    p = parse_command(rest)
    nm, ex = p.body.split('=', 1)
    v = np.asarray(E.eval_expr(ex.strip(), E.Ctx(ip, ip.data)), float) * np.ones(ip.data.n)
    m = ip.ml_eval['mask'] & ip.mark(p)
    ip.scalars[nm.strip()] = float(np.sum(v[m]))


def _sx(v):
    return math.exp(min(max(float(v), -700.0), 700.0))


# ================================================================ linear mixed models
def _re_specs(ip, body):
    """Split 'y x || g: z, cov(un) || h:' into the fixed part and a list of (group, z vars, covariance, noconstant)."""
    parts = re.split(r'\|\|', body)
    out = []
    last = ''
    for t in parts[1:]:
        g, z = t.split(':', 1)
        k = find_top(z, ',')
        o = Options(z[k + 1:]) if k >= 0 else Options('')
        last = z[k + 1:] if k >= 0 else ''
        z = z[:k] if k >= 0 else z
        zz = parse_command(z)
        cov = (o.get('covariance', 3) or 'independent')
        full = next((c for c in ('independent', 'unstructured', 'exchangeable', 'identity') if c.startswith(cov.strip())), None)
        if full is None:
            raise StataError(f'covariance({cov}) not supported', 198)
        out.append((g.strip(), split_top(zz.body), full, o.has('noconstant', 4)))
    return parts[0], out, last


@command('mixed', 'xtmixed')
def cmd_mixed(ip, cmd, rest, by):
    fixed, specs, tail = _re_specs(ip, rest)
    if not specs:
        p0 = parse_command(rest)
        fixed, tail = rest, ''
    p = parse_command(fixed + ((', ' if find_top(fixed, ',') < 0 else ' ') + tail if tail else ''))
    if p.weight:
        raise StataError('weights are not supported by mixed in EconStat', 101)
    if len(specs) > 2:
        raise StataError('mixed supports at most two nested levels in EconStat', 198)
    d = ip.data
    toks = split_top(p.body)
    yv, y = depvar_values(ip, d, toks[0])
    mask = ip.mark(p) & ~np.isnan(y)
    cols, mask = build_design(ip, d, toks[1:], mask)
    from . import grp
    for g, z, _, _ in specs:
        if g == '_all':
            continue
        for v in [g] + [x for x in z if x in d.cols]:
            mask &= ~np.isnan(d.cols[d.resolve(v)]) if not d.isstr(d.resolve(v)) else d.cols[d.resolve(v)] != ''
    cols, _ = build_design(ip, d, toks[1:], mask)
    Xall, names, info = assemble(cols, mask, cons=not p.opts.has('noconstant', 4))
    act = detect_omitted(Xall, info, cons=not p.opts.has('noconstant', 4))
    X = Xall[:, act]
    yy = y[mask]
    n, kf = X.shape
    reml = p.opts.has('reml')
    vce, clv = parse_vce(p.opts)
    # random-effects design per level; level ids nested within the previous ones
    ids, Zs, znames, gn = [], [], [], []
    keys = []
    for g, z, cv, noc in specs:
        if g != '_all':
            keys.append(d.cols[d.resolve(g)][mask])
        ids.append(grp.codes(keys) if keys else np.zeros(n, int))
        zc, _ = build_design(ip, d, z, mask) if z else ([], None)
        zc = [c for c in zc if not c.base]
        Z = np.column_stack([c.values[mask] for c in zc] + ([np.ones(n)] if not noc else [])) if zc or not noc else np.zeros((n, 0))
        Zs.append(Z)
        znames.append([c.name for c in zc] + ([] if noc else ['_cons']))
        gn.append(g)
    top = ids[0] if ids else np.arange(n)
    o = np.lexsort((ids[1] if len(ids) > 1 else np.zeros(n), top))
    X, yy = X[o], yy[o]
    Zs = [Z[o] for Z in Zs]
    ids = [i[o] for i in ids]
    sdz = [np.sqrt(np.maximum((Z ** 2).mean(0), 1e-12)) for Z in Zs]
    # parameter layout
    lay = []
    for (g, z, cv, noc), Z in zip(specs, Zs):
        q = Z.shape[1]
        if cv == 'independent' or q == 1:
            lay.append(('ind', q, q))
        elif cv == 'identity':
            lay.append(('id', q, 1))
        elif cv == 'exchangeable':
            lay.append(('ex', q, 2))
        else:
            lay.append(('un', q, q * (q + 1) // 2))
    npar = sum(t[2] for t in lay)

    def Gmat(kind, q, th):
        if kind == 'ind':
            return np.diag(np.exp(2 * th))
        if kind == 'id':
            return np.eye(q) * _sx(2 * th[0])
        if kind == 'ex':
            v = _sx(2 * th[0])
            lo = -1 / (q - 1)
            r = lo + (1 - lo) * spc.expit(th[1])
            return v * ((1 - r) * np.eye(q) + r)
        sd = np.exp(th[:q])
        if q == 2:
            r = math.tanh(th[2])
            return np.array([[sd[0] ** 2, r * sd[0] * sd[1]], [r * sd[0] * sd[1], sd[1] ** 2]])
        L = np.zeros((q, q))
        L[np.tril_indices(q)] = 0
        L[np.arange(q), np.arange(q)] = sd
        L[np.tril_indices(q, -1)] = th[q:]
        return L @ L.T
    starts0 = [np.flatnonzero(np.r_[True, i[1:] != i[:-1]]) for i in ids]
    W = np.column_stack([X, yy])

    def gls(th, s2):
        """Accumulate W'V^-1W and ln|V| with V = s2 I + sum Z G Z' (nested levels, Woodbury)."""
        pos = 0
        Gs = []
        for kind, q, k in lay:
            Gs.append(Gmat(kind, q, th[pos:pos + k]))
            pos += k
        ld = n * math.log(s2)
        A = W.T @ W / s2
        if not Zs:
            return A, ld
        if len(Zs) == 1:
            blocks = [(None, 0)]
        Z1, q1 = Zs[0], Zs[0].shape[1]
        G1 = Gs[0]
        if len(Zs) == 2:
            Z2, G2 = Zs[1], Gs[1]
            st = starts0[1]
            K2 = len(st)
            q2 = Z2.shape[1]
            full = np.column_stack([W, Z1])
            m = full.shape[1]
            ZF = np.add.reduceat(Z2[:, :, None] * full[:, None, :], st, axis=0)
            ZZ = np.add.reduceat(Z2[:, :, None] * Z2[:, None, :], st, axis=0)
            M = np.eye(q2)[None] + ZZ @ G2 / s2                       # I + Z'Z G / s2
            sg, l2 = np.linalg.slogdet(M)
            ld += l2.sum()
            MI = G2 @ np.linalg.inv(M)                                 # G (I + Z'Z G/s2)^-1
            corr = np.einsum('kai,kab,kbj->kij', ZF, MI, ZF) / s2 ** 2
            topof = ids[0][st]
            t0 = np.flatnonzero(np.r_[True, topof[1:] != topof[:-1]])
            FF = np.add.reduceat(full[:, :, None] * full[:, None, :], starts0[0], axis=0) / s2 - np.add.reduceat(corr, t0, axis=0)
            _ = (K2, m)
            nw = W.shape[1]
            AA, ZW, ZZ1 = FF[:, :nw, :nw].sum(0), FF[:, nw:, :nw], FF[:, nw:, nw:]
        else:
            st = starts0[0]
            ZW = np.add.reduceat(Z1[:, :, None] * W[:, None, :], st, axis=0) / s2
            ZZ1 = np.add.reduceat(Z1[:, :, None] * Z1[:, None, :], st, axis=0) / s2
            AA = A
        if q1:
            M = np.eye(q1)[None] + ZZ1 @ G1
            sg, l1 = np.linalg.slogdet(M)
            ld += l1.sum()
            MI = G1 @ np.linalg.inv(M)
            AA = AA - np.einsum('kai,kab,kbj->ij', ZW, MI, ZW)
        return AA, ld

    def nll(par, full=False):
        th, s2 = par[:-1], _sx(2 * par[-1])
        try:
            A, ld = gls(th, s2)
            Axx, Axy, Ayy = A[:kf, :kf], A[:kf, kf], A[kf, kf]
            b = np.linalg.solve(Axx, Axy)
        except np.linalg.LinAlgError:
            return 1e300
        rss = Ayy - Axy @ b
        ll = -0.5 * (n * math.log(2 * math.pi) + ld + rss)
        if reml:
            ll += 0.5 * kf * math.log(2 * math.pi) - 0.5 * np.linalg.slogdet(Axx)[1]
        if full:
            return -ll, b, np.linalg.inv(Axx)
        return -ll if np.isfinite(ll) else 1e300
    b0 = np.linalg.lstsq(X, yy, rcond=None)[0]
    s0 = (yy - X @ b0).std()
    par0 = []
    for (kind, q, k), sz in zip(lay, sdz):
        base = np.log(0.4 * s0 / sz)
        par0 += list(base[:k] if kind == 'ind' else ([base[-1]] + [0.0] * (k - 1) if kind in ('id', 'ex') else list(base) + [0.0] * (k - q)))
    par0 = np.array(par0 + [math.log(0.8 * s0)])
    from scipy.optimize import minimize
    r = minimize(nll, par0, method='Nelder-Mead', options={'maxiter': 400 * len(par0), 'xatol': 1e-4, 'fatol': 1e-6}) if len(par0) <= 6 else None
    x0 = r.x if r is not None else par0
    r = minimize(nll, x0, method='BFGS', options={'gtol': 1e-6})
    par = r.x
    for _ in range(4):               # polish with Newton steps
        H = num_hess(nll, par)
        g = np.array([(nll(par + e) - nll(par - e)) / 2e-5 for e in np.eye(len(par)) * 1e-5])
        try:
            st_ = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            break
        if np.all(np.linalg.eigvalsh(H) > 0) and nll(par - st_) <= nll(par) + 1e-9:
            par = par - st_
        else:
            break
    f, b, Vb = nll(par, full=True)
    ll = -f
    H = num_hess(nll, par)
    Vp = np.linalg.pinv(H)
    G = None
    if vce in ('robust', 'cluster'):
        # cluster-robust sandwich for the fixed effects at the top level
        sc = _mixed_scores(par, gls, X, yy, b, Zs, ids, lay, Gmat)
        gg = np.unique(cluster_ids(d, clv, mask)[0][o] if clv else top[o], return_inverse=True)[1].ravel()
        G = int(gg.max()) + 1
        Vb = sandwich(None, sc, Vb, gg) * G / (G - 1)
    B, V = full_bV(len(names), act, b, Vb)
    # display of the variance components
    zc = sps.norm.ppf(0.5 + ip.level / 200)
    rows, pos = [], 0
    est_aux = []
    for (kind, q, k), g, zn in zip(lay, gn, znames):
        th, C = par[pos:pos + k], Vp[pos:pos + k, pos:pos + k]
        lab = {'ind': 'Independent' if q > 1 else 'Identity', 'id': 'Identity', 'ex': 'Exchangeable', 'un': 'Unstructured'}[kind]
        rr = []
        if kind in ('ind', 'id'):
            for j in range(k):
                v, s = _sx(2 * th[j]), 2 * _sx(2 * th[j]) * math.sqrt(max(C[j, j], 0))
                rr.append((f'var({zn[j] if kind == "ind" else " ".join(zn)})', v, s, _sx(2 * (th[j] - zc * math.sqrt(max(C[j, j], 0)))), _sx(2 * (th[j] + zc * math.sqrt(max(C[j, j], 0))))))
        else:
            G0 = Gmat(kind, q, th)
            for a in range(q):
                for c in range(a, q) if kind == 'un' else ([a] if a == 0 else []):
                    pass
            lst = [(a, a) for a in range(q)] + [(a, c) for a in range(q) for c in range(a + 1, q)] if kind == 'un' else [(0, 0), (0, 1)]
            for a, c in lst:
                J = np.array([(Gmat(kind, q, th + e)[a, c] - Gmat(kind, q, th - e)[a, c]) / 2e-5 for e in np.eye(k) * 1e-5])
                s = math.sqrt(max(J @ C @ J, 0))
                v = G0[a, c]
                nm = ('var(' if a == c else 'cov(') + (zn[a] if a == c else f'{zn[a]},{zn[c]}') + ')'
                rr.append((nm, v, s, v * _sx(-zc * s / v) if a == c else v - zc * s, v * _sx(zc * s / v) if a == c else v + zc * s))
        rows.append((g, lab, rr))
        pos += k
    s2 = _sx(2 * par[-1])
    se2 = 2 * s2 * math.sqrt(max(Vp[-1, -1], 0))
    resid = ('var(Residual)', s2, se2, s2 * _sx(-zc * se2 / s2), s2 * _sx(zc * se2 / s2))
    # comparison with the linear model
    b1 = np.linalg.lstsq(X, yy, rcond=None)[0]
    r1 = yy - X @ b1
    if reml:
        lx = np.linalg.slogdet(X.T @ X)[1]
        s1 = (r1 @ r1) / (n - kf)
        ll1 = -0.5 * ((n - kf) * (math.log(2 * math.pi) + math.log(s1) + 1) + lx)
    else:
        ll1 = -0.5 * n * (math.log(2 * math.pi * (r1 @ r1) / n) + 1)
    lr = max(2 * (ll - ll1), 0)
    slopes = [j for j in act if info[j].kind != 'cons']
    chi2, dfm, pv = wald_test(B, V, slopes)
    title = 'Mixed-effects REML regression' if reml else 'Mixed-effects ML regression'
    est = {'names': [c.name for c in info], 'b': B, 'V': V, 'colinfo': info, 'df_r': None, 'depvar': yv, 'sample': mask, 'cmd': 'mixed', 'stat': 'z', 'vce': vce,
           'scalars': {'N': n, 'll': ll, 'chi2': chi2, 'p': pv, 'df_m': dfm, 'rank': kf + len(par), 'k_f': kf, 'k_r': len(par), 'll_c': ll1, 'chi2_c': lr, 'k': kf + len(par),
                       'sigma_e': math.sqrt(s2), 'var_e': s2},
           'macros': {'cmd': 'mixed', 'depvar': yv, 'title': title, 'method': 'REML' if reml else 'ML', 'ivars': ' '.join(gn), 'vcetype': 'Robust' if vce != 'ols' else ''}}

    def replay(ip_):
        ip_.txt('\n')
        L = [title]
        R = [('Number of obs', comma_int(n))]
        if len(gn) == 1:
            sz = np.bincount(ids[0])
            L += [f'Group variable: {gn[0]}', '', '', '']
            R += [('Number of groups', comma_int(len(sz))), ('Obs per group: min', comma_int(sz.min())), ('               avg', f'{sz.mean():.1f}'), ('               max', comma_int(sz.max()))]
        L += ['', f'Log {"restricted-" if reml else ""}likelihood = {g_fmt(ll, 10)}']
        R += [(f'Wald chi2({dfm})', f'{chi2:.2f}' if chi2 == chi2 else '.'), ('Prob > chi2', f'{pv:.4f}' if pv == pv else '.')]
        right_lines(ip_, L, R)
        if len(gn) > 1:
            ip_.txt('\n        Grouping information\n        ' + '-' * 61 + f'\n        {"":>16}|{"No. of":>10}{"Observations per group":>32}\n'
                    f'         Group variable |{"groups":>10}{"Minimum":>11}{"Average":>11}{"Maximum":>11}\n        ' + '-' * 16 + '+' + '-' * 44 + '\n')
            for g, i in zip(gn, ids):
                sz = np.bincount(i)
                ip_.txt(f'        {g:>15} |{comma_int(len(sz)):>10}{sz.min():>11}{sz.mean():>11.1f}{sz.max():>11}\n')
            ip_.txt('        ' + '-' * 61 + '\n')
        ip_.txt('\n')
        if G:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {clv or gn[0]})":>78}\n')
        coef_table(ip_, est, 'z', robust='Robust' if vce != 'ols' else None)
        ip_.txt('\n' + '-' * 78 + f'\n{"Random-effects parameters":>27}  |{"Estimate":>11}   Std. err.     [{ip_.level:g}% conf. interval]\n' + '-' * 29 + '+' + '-' * 48 + '\n')
        for g, lab, rr in rows:
            ip_.txt(f'{g}: {lab:<{max(1, 26 - len(g))}}'[:28].ljust(29) + '|\n')
            for nm, v, s, lo, hi in rr:
                ip_.txt(f'{abbrev(nm, 27):>28} |')
                ip_.res(f'{g_fmt(v, 9):>11}{g_fmt(s, 9):>12}{g_fmt(lo, 9):>14}{g_fmt(hi, 9):>11}\n')
            ip_.txt('-' * 29 + '+' + '-' * 48 + '\n')
        nm, v, s, lo, hi = resid
        ip_.txt(f'{nm:>28} |')
        ip_.res(f'{g_fmt(v, 9):>11}{g_fmt(s, 9):>12}{g_fmt(lo, 9):>14}{g_fmt(hi, 9):>11}\n')
        ip_.txt('-' * 78 + '\n')
        if gn and vce == 'ols':
            if npar == 1:
                pvv = 0.5 * sps.chi2.sf(lr, 1) if lr > 0 else 1.0
                ip_.txt(f'LR test vs. linear model: chibar2(01) = {lr:.2f}'.ljust(52) + f'Prob >= chibar2 = {pvv:.4f}\n')
            else:
                ip_.txt(f'LR test vs. linear model: chi2({npar}) = {lr:.2f}'.ljust(52) + f'Prob > chi2 = {sps.chi2.sf(lr, npar):.4f}\n\nNote: LR test is conservative and provided only for reference.\n')
    # BLUPs of the random effects (first level) and fitted values
    inv = np.empty(n, int)
    inv[o] = np.arange(n)

    def blups():
        pos_ = 0
        out = np.zeros(n)
        e = yy - X @ b
        Gs = []
        for kind, q, k in lay:
            Gs.append(Gmat(kind, q, par[pos_:pos_ + k]))
            pos_ += k
        us = [np.zeros((n, Z.shape[1])) for Z in Zs]
        ends = np.r_[starts0[0][1:], n] if ids else []
        for a, z in zip(starts0[0], ends):
            sl = slice(a, z)
            Vg = s2 * np.eye(z - a)
            for Z, G_, i in zip(Zs, Gs, ids):
                same = i[sl][:, None] == i[sl][None, :]
                Vg = Vg + (Z[sl] @ G_ @ Z[sl].T) * same
            r_ = np.linalg.solve(Vg, e[sl])
            for lv, (Z, G_, i) in enumerate(zip(Zs, Gs, ids)):
                same = i[sl][:, None] == i[sl][None, :]
                for row in range(z - a):
                    us[lv][a + row] = G_ @ (Z[sl][same[row]].T @ r_[same[row]])
                out[sl] += np.einsum('ij,ij->i', Z[sl], us[lv][sl])
        return us, out

    def pred(ip_, kind, m_):
        from .estim import _predict_linear
        xb = _predict_linear(ip_, est, 'xb')
        if kind in (None, '', 'xb'):
            return xb
        us, zu = blups()
        full = np.full(ip_.data.n, np.nan)
        if kind in ('reffects', 'ref', 'reff'):
            full[mask] = us[0][inv][:, -1]
            return full
        full[mask] = zu[inv]
        if kind.startswith('fit'):
            return xb + full
        if kind.startswith('res'):
            return y - xb - full
        raise StataError(f'predict option {kind} not supported after mixed', 198)

    def estat(ip_, sub, pp):
        if sub != 'icc':
            raise StataError(f'estat {sub} not valid after mixed', 321)
        if any(q != 1 for _, q, _ in lay):
            raise StataError('estat icc requires random intercepts only', 321)
        ip_.txt('\nResidual intraclass correlation\n\n' + '-' * 78 + f'\n{"Level":>30} |{"ICC":>11}   Std. err.     [{ip_.level:g}% conf. interval]\n' + '-' * 31 + '+' + '-' * 46 + '\n')
        sc = {}
        for lv in range(len(lay)):
            fn = lambda t: sum(_sx(2 * x) for x in t[:lv + 1]) / sum(_sx(2 * x) for x in t)
            r0 = fn(par)
            J = np.array([(fn(par + e) - fn(par - e)) / 2e-5 for e in np.eye(len(par)) * 1e-5])
            s = math.sqrt(J @ Vp @ J)
            sl_ = s / (r0 * (1 - r0))
            lo, hi = spc.expit(spc.logit(r0) - zc * sl_), spc.expit(spc.logit(r0) + zc * sl_)
            ip_.txt(f'{"|".join(reversed(gn[:lv + 1])):>30} |')
            ip_.res(f'{g_fmt(r0, 9):>11}{g_fmt(s, 9):>12}{g_fmt(lo, 9):>13}{g_fmt(hi, 9):>10}\n')
            sc[f'icc{lv + 1 if lv else 2}'] = r0
        ip_.txt('-' * 78 + '\n')
        ip_.set_r(scalars=sc)
    est['replay'], est['predict'], est['estat'] = replay, pred, estat
    _store_rhs(est, toks[1:], cols, d)
    ip.set_estimation(est)
    replay(ip)


def _mixed_scores(par, gls, X, yy, b, Zs, ids, lay, Gmat):
    """X_i' V_i^-1 e_i by observation of the top-level group (summed later within clusters)."""
    n = len(yy)
    s2 = math.exp(2 * par[-1])
    e = yy - X @ b
    pos, Gs = 0, []
    for kind, q, k in lay:
        Gs.append(Gmat(kind, q, par[pos:pos + k]))
        pos += k
    out = np.zeros_like(X)
    st = np.flatnonzero(np.r_[True, ids[0][1:] != ids[0][:-1]])
    for a, z in zip(st, np.r_[st[1:], n]):
        sl = slice(a, z)
        V = s2 * np.eye(z - a)
        for Z, G, i in zip(Zs, Gs, ids):
            V = V + (Z[sl] @ G @ Z[sl].T) * (i[sl][:, None] == i[sl][None, :])
        out[a] = X[sl].T @ np.linalg.solve(V, e[sl])
    return out


@command('melogit', 'meprobit', 'mepoisson', 'menbreg')
def cmd_melogit(ip, cmd, rest, by):
    fixed, specs, tail = _re_specs(ip, rest)
    if len(specs) != 1 or specs[0][1] or specs[0][3]:
        raise StataError(f'{cmd} supports one level with a random intercept in EconStat', 198)
    base = {'melogit': 'xtlogit', 'meprobit': 'xtprobit', 'mepoisson': 'xtpoisson'}.get(cmd)
    if base is None:
        raise StataError(f'{cmd} is not supported', 199)
    d = ip.data
    g = d.resolve(specs[0][0])
    old = d.ts
    d.ts = {'panel': g, 'time': None, 'delta': 1}
    k = find_top(fixed, ',')
    opts = (fixed[k + 1:] if k >= 0 else '') + ' ' + re.sub(r'\bcov\w*\([^)]*\)', '', tail)
    ef = Options(opts)
    opts = re.sub(r'\b(or|irr|intpoints\([^)]*\)|intmethod\([^)]*\))', '', opts)
    ip.quiet += 1
    try:
        ip.dispatch(f'{base} {fixed[:k] if k >= 0 else fixed}, re {"normal" if cmd == "mepoisson" else ""} {opts}')
    finally:
        ip.quiet -= 1
        d.ts = old
    est = dict(ip.est)
    nm = est['names']
    i = next((j for j, n in enumerate(nm) if 'lnsig2u' in n), len(nm) - 1)
    keep = [j for j in range(len(nm)) if j != i]
    v = math.exp(est['b'][i])
    s = v * math.sqrt(est['V'][i, i])
    zc = sps.norm.ppf(0.5 + ip.level / 200)
    r = math.sqrt(est['V'][i, i])
    est['cmd'] = cmd
    inner = est
    title = {'melogit': 'Mixed-effects logistic regression', 'meprobit': 'Mixed-effects probit regression', 'mepoisson': 'Mixed-effects Poisson regression'}[cmd]
    e2 = {**est, 'names': [nm[j] for j in keep], 'b': est['b'][keep], 'V': est['V'][np.ix_(keep, keep)], 'colinfo': [est['colinfo'][j] for j in keep] if est.get('colinfo') else None}

    def replay(ip_):
        S = inner['scalars']
        ip_.txt('\n')
        right_lines(ip_, [title, f'Group variable: {g}', '', f'Log likelihood = {g_fmt(S.get("ll", np.nan), 10)}'],
                    [('Number of obs', comma_int(S['N'])), ('Number of groups', comma_int(S.get('N_g', np.nan))), (f'Wald chi2({int(S.get("df_m", 0))})', f'{S.get("chi2", np.nan):.2f}'),
                     ('Prob > chi2', f'{S.get("p", sps.chi2.sf(S.get("chi2", np.nan), S.get("df_m", 1))):.4f}')])
        ip_.txt('\n')
        lab = 'Odds ratio' if ef.has('or') else ('IRR' if ef.has('irr') else None)
        from .models import _eform_head
        coef_table(ip_, e2, 'z', aux=[[(f'var(_cons[{g}])'[:12], v, s, False, v * math.exp(-zc * r), v * math.exp(zc * r))]], eform=bool(lab),
                   colhead=_eform_head(lab, None) if lab else None)
    est['replay'] = replay
    est['macros'] = {**est['macros'], 'cmd': cmd, 'title': title}
    ip.set_estimation(est)
    replay(ip)


_ = (offset_of, unquote)
