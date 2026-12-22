"""Linear estimation commands and post-estimation."""
import math
import re

import numpy as np
from scipy import stats as sps

from . import expr as E
from .design import build_design, mark_collinear, coef_table, right_lines, Col
from .errors import StataError
from .fmt import g_fmt, fmt_num, comma_int, abbrev, num_to_macro
from .interp import command, alias, canon_coef
from .syntax import find_top, Options, parse_command, split_top, unquote, Options, parse_terms, parse_numlist

alias('regress', 'reg', 'regr', 'regre', 'regres')


# ================================================================ helpers
def parse_vce(opts, extra=(), multi=False):
    """Return (type, clustvar) with type in ols/robust/cluster (plus those listed in `extra`)."""
    v = opts.get('vce')

    def clus(names):
        if not names:
            raise StataError('cluster variable required', 198)
        if len(names) > 1 and not multi:
            raise StataError('multiway clustering is not supported after this command in EconStat; '
                             'it is available in regress, areg, reghdfe, ivreghdfe, ivregress, ivreg2, logit, probit and poisson', 198)
        return 'cluster', ' '.join(names)
    if v is not None:
        parts = v.split(',')[0].split()
        k = parts[0].lower() if parts else ''
        if k and ('robust'.startswith(k) or k == 'hc1'):
            return 'robust', None
        if len(k) >= 2 and 'cluster'.startswith(k):
            return clus(parts[1:])
        if k in ('ols', 'unadjusted', 'unadj', 'conventional', 'conv', 'oim', 'gls', 'eim'):
            return 'ols', None
        if k in extra:
            return k, None
        raise StataError(f'vcetype {v} not allowed', 198)
    cl = opts.get('cluster', 2)
    if cl:
        return clus(cl.split())
    if opts.has('robust', 1):
        return 'robust', None
    return 'ols', None


def get_weights(ip, p, d):
    if not p.weight:
        return None, None
    w = np.asarray(E.eval_expr(p.weight[1], E.Ctx(ip, d)), dtype=float) * np.ones(d.n)
    return w, p.weight[0]


def cluster_mask(d, clv, mask):
    """Drop observations with a missing cluster variable (one or several variables)."""
    for t in (clv or '').split():
        for part in t.split('#'):
            v = d.resolve(part)
            mask = mask & ((d.cols[v] != '') if d.isstr(v) else ~np.isnan(d.cols[v]))
    return mask


def cluster_ids(d, var, mask):
    """Group codes of the cluster variable; several variables give a 2-D array (one column each)."""
    from . import grp
    toks = var.split()
    ids, names = [], []
    for t in toks:
        vs = [d.resolve(x) for x in t.split('#')]
        ids.append(grp.codes([d.cols[v][mask] for v in vs]))
        names.append('#'.join(vs))
    if len(ids) == 1:
        return ids[0], names[0]
    return MultiId(ids), ' '.join(names)


class MultiId:
    """Several cluster dimensions. max() gives the smallest number of clusters minus one, which is
    what the G/(G-1) factor and the t/F degrees of freedom use (as in reghdfe and ivreg2)."""

    def __init__(self, ids):
        self.ids = ids

    def max(self):
        return min(int(g.max()) for g in self.ids)

    def terms(self):
        from itertools import combinations
        from . import grp
        for r in range(1, len(self.ids) + 1):
            for c in combinations(self.ids, r):
                yield (1 if r % 2 else -1), (c[0] if r == 1 else grp.codes([x.astype(float) for x in c]))


def group_sums(S, g):
    G = int(g.max()) + 1
    return np.column_stack([np.bincount(g, weights=S[:, j], minlength=G) for j in range(S.shape[1])]) if S.shape[1] else np.zeros((G, 0))


def sandwich(Xs, scores, bread, groups=None):
    """bread @ meat @ bread with scores (n x k) optionally summed within groups (one or more ways)."""
    if isinstance(groups, MultiId):
        meat = 0
        for sg, g in groups.terms():
            T = group_sums(scores, g)
            meat = meat + sg * (T.T @ T)
        V = bread @ meat @ bread
        w, U = np.linalg.eigh((V + V.T) / 2)
        if w.min() < 0:   # Cameron-Gelbach-Miller fix for a non positive semi-definite matrix
            V = U @ np.diag(np.maximum(w, 0)) @ U.T
        return V
    S = scores if groups is None else group_sums(scores, groups)
    return bread @ (S.T @ S) @ bread


VCETYPE = {'robust': 'Robust', 'cluster': 'Robust', 'hc2': 'Robust HC2', 'hc3': 'Robust HC3', 'jackknife': 'Jackknife'}


class Fit:
    pass


def depvar_values(ip, d, tok):
    """Dependent variable, allowing time-series operators (D.y, L.y)."""
    from .tsops import has_tsop, expand_token, split_name, apply as _ts_apply
    if has_tsop(tok):
        ex = expand_token(tok)
        if len(ex) != 1:
            raise StataError('depvar may not be a varlist', 103)
        ch, v = split_name(ex[0])
        v = d.resolve(v)
        if not ch:
            return v, d.cols[v].astype(float)
        return f'{ch}.{v}', _ts_apply(ip, d, ch, v)
    v = d.resolve(tok)
    if d.isstr(v):
        raise StataError(f'{v}: string variable not allowed', 109)
    return v, d.cols[v].astype(float)


def prepare_linear(ip, p, d, rhs_tokens, depvar_tok, extra_mask=None, nocons=False, override=None):
    y_var, y = depvar_values(ip, d, depvar_tok)
    mask = ip.mark(p, d)
    if extra_mask is not None:
        mask &= extra_mask
    mask &= ~np.isnan(y)
    w, wtype = get_weights(ip, p, d)
    if w is not None:
        mask &= ~np.isnan(w) & (w > 0)
    cols, mask = build_design(ip, d, rhs_tokens, mask, override=override)
    return y_var, y, cols, mask, w, wtype


def assemble(cols, mask, cons=True, demean_groups=None, w=None):
    """Return X (n_sample x k_active) with constant last, list of names, colinfo, active idx."""
    Xall = np.column_stack([c.values[mask] for c in cols]) if cols else np.zeros((int(mask.sum()), 0))
    names = [c.name for c in cols]
    info = list(cols)
    if cons:
        names = names + ['_cons']
        info = info + [Col(name='_cons', values=None, term=-1, group='_cons', level='', kind='cons', vars=[])]
        Xall = np.column_stack([Xall, np.ones(Xall.shape[0])])
    return Xall, names, info


def detect_omitted(Xall, info, cons=True, Xcheck=None):
    """Mark base and collinear columns; returns active index list."""
    Xc = Xcheck if Xcheck is not None else Xall
    k = Xall.shape[1]
    order = list(range(k))
    if cons:
        order = [k - 1] + list(range(k - 1))
    cand = [j for j in order if not info[j].base]
    sub = Xc[:, cand]
    om = mark_collinear(sub, None)
    for j, o in zip(cand, om):
        if o:
            info[j].omitted = True
            if info[j].kind == 'factor':
                info[j].name = _omit_name(info[j].name)
            elif info[j].kind == 'cons':
                pass
            else:
                info[j].name = 'o.' + info[j].name
    active = [j for j in range(k) if not info[j].base and not info[j].omitted]
    return active


def _omit_name(name):
    parts = name.split('#')
    out = []
    for p in parts:
        m = re.match(r'^(\d+(?:\.\d+)?)(b?)\.(.+)$', p)
        if m and 'o' not in m.group(2):
            out.append(f'{m.group(1)}{m.group(2)}o.{m.group(3)}')
        else:
            out.append(p)
    return '#'.join(out)


def full_bV(k, active, b_act, V_act):
    b = np.zeros(k)
    V = np.zeros((k, k))
    b[active] = b_act
    V[np.ix_(active, active)] = V_act
    return b, V


def wald_test(b, V, idx, df_r=None):
    """Wald test that b[idx]==0. Returns (stat, df1, p, kind)."""
    if not idx:
        return np.nan, 0, np.nan
    bb = b[idx]
    VV = V[np.ix_(idx, idx)]
    try:
        Vi = np.linalg.pinv(VV)
        q = np.linalg.matrix_rank(VV)
    except np.linalg.LinAlgError:
        return np.nan, len(idx), np.nan
    chi2 = float(bb @ Vi @ bb)
    if df_r is not None:
        F = chi2 / q if q else np.nan
        return F, q, sps.f.sf(F, q, df_r) if q else np.nan
    return chi2, q, sps.chi2.sf(chi2, q) if q else np.nan


# ================================================================ regress
def ols_core(ip, d, y, cols, mask, w, wtype, vce, clv, nocons=False, absorb_dfa=0, Xpre=None, ypre=None,
             df_extra=0):
    f = Fit()
    Xall, names, info = assemble(cols, mask, cons=not nocons)
    yy = y[mask] if ypre is None else ypre
    n = len(yy)
    if n == 0:
        raise StataError('no observations', 2000)
    if w is not None:
        ws = w[mask]
        if wtype in ('aweight', 'pweight'):
            wn = ws * n / ws.sum()
        else:
            wn = ws
    else:
        ws = None
        wn = np.ones(n)
    Xc = Xall if Xpre is None else Xpre
    sw = np.sqrt(wn)
    active = detect_omitted(Xc * sw[:, None], info, cons=not nocons and Xpre is None)
    X = Xc[:, active]
    XtWX = X.T @ (X * wn[:, None])
    try:
        XtXi = np.linalg.inv(XtWX)
    except np.linalg.LinAlgError:
        XtXi = np.linalg.pinv(XtWX)
    b_act = XtXi @ (X.T @ (wn * yy))
    e = yy - X @ b_act
    N = int(wn.sum()) if wtype == 'fweight' else n
    k = len(active)
    df_r = N - k - absorb_dfa - df_extra
    rss = float(np.sum(wn * e ** 2))
    if not nocons:
        ybar = np.sum(wn * yy) / wn.sum()
        tss = float(np.sum(wn * (yy - ybar) ** 2))
    else:
        tss = float(np.sum(wn * yy ** 2))
    mss = tss - rss
    s2 = rss / df_r if df_r > 0 else np.nan
    G = None
    if vce == 'ols':
        V_act = s2 * XtXi
    elif vce == 'robust':
        scores = X * (wn * e)[:, None] if wtype != 'pweight' else X * (wn * e)[:, None]
        V_act = sandwich(X, scores, XtXi) * (N / (N - k - absorb_dfa - df_extra) if N - k > 0 else 1)
    elif vce == 'cluster':
        gid, cname = cluster_ids(d, clv, mask)
        G = int(gid.max()) + 1
        scores = X * (wn * e)[:, None]
        qc = G / (G - 1) * (N - 1) / (N - k - absorb_dfa - df_extra)
        V_act = sandwich(X, scores, XtXi, gid) * qc
        f.clustvar = cname
    elif vce in ('hc2', 'hc3', 'jackknife'):
        h = np.einsum('ij,jk,ik->i', X, XtXi, X) * wn
        if vce == 'hc2':
            u, q = e / np.sqrt(np.maximum(1 - h, 1e-12)), 1.0
        else:
            u, q = e / np.maximum(1 - h, 1e-12), 1.0
        if vce == 'jackknife':
            D = (X * (wn * u)[:, None]) @ XtXi
            D = D - D.mean(axis=0)
            V_act = (n - 1) / n * D.T @ D
        else:
            V_act = sandwich(X, X * (wn * u)[:, None], XtXi) * q
    else:
        raise StataError(f'vcetype {vce} not allowed', 198)
    b, V = full_bV(len(names), active, b_act, V_act)
    f.names = [c.name for c in info]
    f.info = info
    f.b, f.V = b, V
    f.N, f.k, f.df_r = N, k, df_r
    f.rss, f.tss, f.mss = rss, tss, mss
    f.e, f.y, f.Xfull, f.wn = e, yy, Xall, wn
    f.mask = mask
    f.vce, f.G = vce, G
    f.nocons = nocons
    f.active = active
    f.s2 = s2
    f.wtype = wtype
    df_m = k - (0 if nocons else 1)
    f.df_m = df_m
    if vce == 'cluster':
        f.df_r_test = G - 1
    elif vce == 'jackknife':
        f.df_r_test = n - 1
    else:
        f.df_r_test = df_r
    return f


def make_ols_est(ip, f, cmdname, p, title='Linear regression'):
    N, k, df_r = f.N, f.k, f.df_r
    r2 = f.mss / f.tss if f.tss > 0 else np.nan
    r2a = 1 - (1 - r2) * (N - (0 if f.nocons else 1)) / df_r if df_r > 0 else np.nan
    rmse = math.sqrt(f.s2) if f.s2 == f.s2 and f.s2 >= 0 else np.nan
    slopes = [j for j in f.active if f.info[j].kind != 'cons']
    df_rt = f.df_r_test
    if f.vce == 'ols':
        df_m = f.df_m
        F = (f.mss / df_m) / (f.rss / df_r) if df_m > 0 and df_r > 0 and f.rss > 0 else np.nan
        pF = sps.f.sf(F, df_m, df_r) if F == F else np.nan
    else:
        F, df_m, pF = wald_test(f.b, f.V, slopes, df_rt)
        if f.vce == 'cluster' and df_m > df_rt:
            F, pF = np.nan, np.nan
    est = {'names': f.names, 'b': f.b, 'V': f.V, 'colinfo': f.info, 'df_r': df_rt, 'depvar': f.depvar,
           'sample': f.mask, 'cmd': cmdname, 'stat': 't', 'vce': f.vce, 'fit': f,
           'scalars': {'N': N, 'df_m': df_m, 'df_r': df_rt, 'F': F, 'r2': r2, 'r2_a': r2a, 'rmse': rmse,
                       'rss': f.rss, 'mss': f.mss, 'rank': k, 'll': _ols_ll(f), 'll_0': _ols_ll(f, f.rss + f.mss)},
           'macros': {'cmd': cmdname, 'depvar': f.depvar, 'vce': f.vce if f.vce != 'ols' else 'ols',
                      'title': title, 'clustvar': getattr(f, 'clustvar', '') or '',
                      'vcetype': VCETYPE.get(f.vce, '')}}
    if f.vce == 'cluster':
        est['scalars']['N_clust'] = f.G
    est['tokens'] = None
    est['mask'] = f.mask

    def replay(ip_):
        ip_.txt('\n')
        if f.vce == 'ols' and cmdname == 'regress':
            _anova_header(ip_, f, F, pF, r2, r2a, rmse)
        else:
            right = [('Number of obs', comma_int(N)),
                     (f'F({df_m}, {df_rt})', fmt_num(F, '%10.2f').strip() if F == F else '.'),
                     ('Prob > F', fmt_num(pF, '%10.4f').strip() if pF == pF else '.'),
                     ('R-squared', f'{r2:.4f}'),
                     ('Root MSE', g_fmt(rmse, 9) if rmse == rmse else '.')]
            if f.vce == 'ols':
                right.insert(4, ('Adj R-squared', f'{r2a:.4f}'))
            right_lines(ip_, [title], right)
            ip_.txt('\n')
        if f.vce == 'cluster':
            msg = f'(Std. err. adjusted for {comma_int(f.G)} clusters in {f.clustvar})'
            ip_.txt(f'{msg:>78}\n')
        coef_table(ip_, est, 't', robust=VCETYPE.get(f.vce),
                   beta=est.get('beta'))
    est['replay'] = replay
    est['predict'] = lambda ip_, kind, mask_: _predict_linear(ip_, est, kind)
    return est


def _ols_ll(f, rss=None):
    n = f.N
    rss = f.rss if rss is None else rss
    if not rss > 0:
        return np.nan
    return -0.5 * n * (math.log(2 * math.pi) + math.log(rss / n) + 1)


def _anova_header(ip, f, F, pF, r2, r2a, rmse):
    N, df_m, df_r = f.N, f.df_m, f.df_r
    ip.txt('      Source |       SS           df       MS      Number of obs   = ')
    ip.res(f'{comma_int(N):>9}\n')
    ip.txt('-------------+----------------------------------   ')
    lab = f'F({df_m}, {df_r})'
    ip.txt(f'{lab:<16}= ')
    ip.res(f'{fmt_num(F, "%9.2f").strip() if F == F else ".":>9}\n')
    ms_m = f.mss / df_m if df_m > 0 else np.nan
    ip.txt('       Model |')
    ip.res(f' {g_fmt(f.mss, 10):>11}{df_m:>11}{g_fmt(ms_m, 10):>12}')
    ip.txt('   Prob > F        = ')
    ip.res(f'{fmt_num(pF, "%9.4f").strip() if pF == pF else ".":>9}\n')
    ip.txt('    Residual |')
    ip.res(f' {g_fmt(f.rss, 10):>11}{df_r:>11}{g_fmt(f.rss / df_r if df_r > 0 else np.nan, 10):>12}')
    ip.txt('   R-squared       = ')
    ip.res(f'{r2:>9.4f}\n')
    ip.txt('-------------+----------------------------------   Adj R-squared   = ')
    ip.res(f'{r2a:>9.4f}\n')
    tdf = N - 1 if not f.nocons else N
    ip.txt('       Total |')
    ip.res(f' {g_fmt(f.tss, 10):>11}{tdf:>11}{g_fmt(f.tss / tdf, 10):>12}')
    ip.txt('   Root MSE        = ')
    ip.res(f'{g_fmt(rmse, 9):>9}\n\n')


def _predict_linear(ip, est, kind, override=None):
    """Linear prediction for any observation (uses current data)."""
    d = ip.data
    toks = est.get('rhs_tokens')
    if toks is None:
        raise StataError('prediction not available', 198)
    m = np.ones(d.n, dtype=bool)
    levels = est.get('levels')
    cols, _ = build_design(ip, d, toks, m, override=override, levels_from=levels)
    names = [c.name for c in cols]
    b = est['b']
    xb = np.zeros(d.n)
    bmap = {canon_coef(n): bb for n, bb in zip(est['names'], b)}
    for c in cols:
        key = canon_coef(c.name)
        if key in bmap:
            xb += np.nan_to_num(c.values) * bmap[key]
    if '_cons' in est['names']:
        xb += bmap['_cons']
    # missing where any regressor missing
    miss = np.zeros(d.n, dtype=bool)
    for t in parse_terms(toks):
        for c in t:
            v = d.resolve(c.var)
            if c.tsop:
                from .tsops import apply as _ts_apply
                vals = _ts_apply(ip, d, c.tsop, v)
            else:
                vals = d.cols[v] if (override is None or v not in override) else override[v]
            miss |= np.isnan(np.asarray(vals, dtype=float))
    xb[miss] = np.nan
    if est.get('xb_offset') is not None:
        xb = xb + est['xb_offset']
    if kind in ('xb', None, ''):
        return xb
    if kind in ('residuals', 'resid', 'res', 'r'):
        y = depvar_values(ip, d, est['depvar'])[1]
        return y - xb
    raise StataError(f'predict option {kind} not supported', 198)


def _store_rhs(est, toks, cols, d):
    est['rhs_tokens'] = toks
    levels = {}
    for t in parse_terms(toks):
        for c in t:
            if c.kind == 'i':
                v = d.resolve(c.var)
                ok = d.cols[v][est['sample']]
                levels[v] = sorted(np.unique(ok[~np.isnan(ok)]).tolist())
    est['levels'] = levels


@command('regress')
def cmd_regress2(ip, cmd, rest, by):
    from .cmds_stats import by_loop
    if by:
        def run(extra):
            _regress_impl(ip, rest, extra)
        by_loop(ip, by, run)
        return
    _regress_impl(ip, rest, None)


def _regress_impl(ip, rest, extra):
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    if not toks:
        if ip.est and ip.est.get('replay'):
            ip.est['replay'](ip)
            return
        raise StataError('varlist required', 100)
    nocons = p.opts.has('noconstant', 4)
    yv, y, cols, mask, w, wtype = prepare_linear(ip, p, d, toks[1:], toks[0], extra_mask=extra)
    vce, clv = parse_vce(p.opts, ('hc2', 'hc3', 'jackknife'), multi=True)
    if wtype == 'pweight' and vce == 'ols':
        vce = 'robust'
    if clv:
        mask = cluster_mask(d, clv, mask)
    for o in ('eform',):
        if p.opts.has(o):
            raise StataError(f'option {o}() is not supported by regress in EconStat', 198)
    fit = ols_core(ip, d, y, cols, mask, w, wtype, vce, clv, nocons)
    fit.depvar = yv
    est = make_ols_est(ip, fit, 'regress', p)
    _store_rhs(est, toks[1:], cols, d)
    if p.opts.has('beta'):
        X = fit.Xfull
        sdx = np.array([np.sqrt(np.cov(X[:, j], aweights=fit.wn)) if fit.info[j].kind != 'cons' else np.nan
                        for j in range(X.shape[1])])
        sdy = np.sqrt(np.cov(fit.y, aweights=fit.wn))
        est['beta'] = fit.b * sdx / sdy
    ip.set_estimation(est)
    est['replay'](ip)


# ================================================================ predict
# ================================================================ xtreg
@command('xtreg')
def cmd_xtreg(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    if not d.ts or not d.ts.get('panel'):
        raise StataError('panel variable not set; use xtset varname ...', 459)
    ivar = d.ts['panel']
    model = 'fe' if p.opts.has('fe') else ('be' if p.opts.has('be') else ('mle' if p.opts.has('mle') else 're'))
    yv, y, cols, mask, w, wtype = prepare_linear(ip, p, d, toks[1:], toks[0])
    mask &= ~np.isnan(d.cols[ivar])
    vce, clv = parse_vce(p.opts)
    if vce == 'robust':
        vce, clv = 'cluster', ivar
    if wtype == 'pweight' and vce == 'ols':
        vce, clv = 'cluster', ivar
    if w is not None and model != 'fe':
        raise StataError('weights not allowed with the ' + model + ' estimator', 101)
    if clv:
        mask = cluster_mask(d, clv, mask)
    if model == 'fe':
        est = _xtreg_fe(ip, d, y, yv, cols, mask, w, wtype, vce, clv, ivar)
    elif model == 'be':
        est = _xtreg_be(ip, d, y, yv, cols, mask, ivar)
    else:
        est = _xtreg_re(ip, d, y, yv, cols, mask, vce, clv, ivar)
    _store_rhs(est, toks[1:], cols, d)
    ip.set_estimation(est)
    est['replay'](ip)


def _group_index(d, ivar, mask):
    g = d.cols[ivar][mask]
    _, inv = np.unique(g, return_inverse=True)
    return inv


def _gmeans(x, gid, w=None):
    G = int(gid.max()) + 1
    if w is None:
        w = np.ones(len(gid))
    sw = np.bincount(gid, weights=w, minlength=G)
    if x.ndim == 1:
        return np.bincount(gid, weights=w * x, minlength=G) / sw
    out = np.zeros((G, x.shape[1]))
    for j in range(x.shape[1]):
        out[:, j] = np.bincount(gid, weights=w * x[:, j], minlength=G) / sw
    return out


def _xtreg_fe(ip, d, y, yv, cols, mask, w, wtype, vce, clv, ivar):
    gid = _group_index(d, ivar, mask)
    Xall, names, info = assemble(cols, mask, cons=True)
    yy = y[mask]
    n = len(yy)
    ww = w[mask] if w is not None else np.ones(n)
    if wtype in ('aweight', 'pweight'):
        ww = ww * n / ww.sum()
    G = int(gid.max()) + 1
    ybar_i = _gmeans(yy, gid, ww)
    Xbar_i = _gmeans(Xall, gid, ww)
    ybar = np.sum(ww * yy) / ww.sum()
    Xbar = (ww @ Xall) / ww.sum()
    yt = yy - ybar_i[gid] + ybar
    Xt = Xall - Xbar_i[gid] + Xbar
    # collinearity on demeaned (constant handled separately)
    Xchk = Xall - Xbar_i[gid]
    k_all = Xall.shape[1]
    cand = [j for j in range(k_all - 1) if not info[j].base]
    om = mark_collinear(Xchk[:, cand] * np.sqrt(ww)[:, None], None)
    for j, o in zip(cand, om):
        if o:
            info[j].omitted = True
            info[j].name = _omit_name(info[j].name) if info[j].kind == 'factor' else 'o.' + info[j].name
    active = [j for j in range(k_all) if not info[j].base and not info[j].omitted]
    X = Xt[:, active]
    XtWX = X.T @ (X * ww[:, None])
    XtXi = np.linalg.pinv(XtWX)
    b_act = XtXi @ (X.T @ (ww * yt))
    e = yt - X @ b_act
    K = len(active) - 1
    df_r = n - G - K
    rss = float(np.sum(ww * e ** 2))
    sig_e2 = rss / df_r
    Gc = None
    if vce == 'ols':
        V_act = sig_e2 * XtXi
        df_test = df_r
    else:
        cgid, cname = cluster_ids(d, clv, mask)
        Gc = int(cgid.max()) + 1
        scores = X * (ww * e)[:, None]
        qc = Gc / (Gc - 1) * (n - 1) / (n - K - 1)
        V_act = sandwich(X, scores, XtXi, cgid) * qc
        df_test = Gc - 1
    b, V = full_bV(len(names), active, b_act, V_act)
    names = [c.name for c in info]
    slopes = [j for j in active if info[j].kind != 'cons']
    if vce == 'ols':
        F, dfm, pF = wald_test(b, V, slopes, df_r)
    else:
        F, dfm, pF = wald_test(b, V, slopes, df_test)
    xb = Xall[:, active] @ b_act
    xb_noc = xb - b[-1]
    yw = yy - ybar_i[gid]
    xw = xb - (_gmeans(xb, gid))[gid]
    r2_w = _corr2(xw, yw)
    r2_b = _corr2(_gmeans(xb, gid), ybar_i)
    r2_o = _corr2(xb, yy)
    u = ybar_i - _gmeans(xb, gid)
    sigma_u = float(np.std(u, ddof=1)) if G > 1 else 0.0
    sigma_e = math.sqrt(sig_e2)
    rho = sigma_u ** 2 / (sigma_u ** 2 + sigma_e ** 2)
    corr_u = float(np.corrcoef(u[gid], xb_noc)[0, 1]) if np.std(xb_noc) > 0 else np.nan
    # F test u_i = 0
    Xp = Xall[:, active]
    bp = np.linalg.lstsq(Xp * np.sqrt(ww)[:, None], yy * np.sqrt(ww), rcond=None)[0]
    rss_p = float(np.sum(ww * (yy - Xp @ bp) ** 2))
    Fu = ((rss_p - rss) / (G - 1)) / (rss / df_r) if G > 1 else np.nan
    pFu = sps.f.sf(Fu, G - 1, df_r) if G > 1 else np.nan
    Ti = np.bincount(gid)
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info, 'df_r': df_test, 'depvar': yv, 'sample': mask,
           'cmd': 'xtreg', 'stat': 't', 'vce': vce, 'model': 'fe',
           'scalars': {'N': n, 'N_g': G, 'df_m': dfm, 'df_r': df_test, 'F': F, 'r2': r2_w, 'r2_w': r2_w,
                       'r2_b': r2_b, 'r2_o': r2_o, 'sigma_u': sigma_u, 'sigma_e': sigma_e, 'rho': rho,
                       'corr': corr_u, 'F_f': Fu, 'g_min': Ti.min(), 'g_max': Ti.max(), 'g_avg': Ti.mean(),
                       'rss': rss, 'rmse': math.sqrt(rss / df_r),
                       'r2_a': 1 - (1 - r2_w) * (n - 1) / df_r},
           'macros': {'cmd': 'xtreg', 'model': 'fe', 'depvar': yv, 'ivar': ivar, 'vce': vce,
                      'clustvar': clv or '', 'title': 'Fixed-effects (within) regression',
                      'vcetype': 'Robust' if vce != 'ols' else ''}}
    if Gc:
        est['scalars']['N_clust'] = Gc

    def replay(ip_):
        ip_.txt('\n')
        xt_header(ip_, 'Fixed-effects (within) regression', ivar, n, G, r2_w, r2_b, r2_o, Ti,
                  f'F({dfm},{df_test})', f'{F:.2f}', 'Prob > F', f'{pF:.4f}',
                  f'corr(u_i, Xb) = {corr_u:.4f}' if corr_u == corr_u else 'corr(u_i, Xb) = .')
        if vce != 'ols':
            msg = f'(Std. err. adjusted for {comma_int(Gc)} clusters in {clv})'
            ip_.txt(f'{msg:>78}\n')
        coef_table(ip_, est, 't', robust='Robust' if vce != 'ols' else None,
                   extra_rows=[('sigma_u', sigma_u, ''), ('sigma_e', sigma_e, ''),
                               ('rho', rho, '(fraction of variance due to u_i)')])
        if vce == 'ols':
            ip_.txt(f'F test that all u_i=0: F({G - 1}, {df_r}) = ')
            ip_.res(f'{Fu:.2f}')
            ip_.txt(f'{"Prob > F = ":>25}')
            ip_.res(f'{pFu:.4f}\n')
    est['replay'] = replay
    est['predict'] = lambda ip_, kind, m_: _xt_predict(ip_, est, kind, u, gid, mask)
    return est


def xt_header(ip, title, ivar, n, G, r2w, r2b, r2o, Ti, tlab, tval, plab, pval, corrline):
    def R(k, v):
        ip.txt(f'{k:<18}= ')
        ip.res(f'{v:>10}\n')
    f4 = lambda x: f'{x:.4f}' if x == x else '.'
    ip.txt(f'{title:<48}')
    R('Number of obs', comma_int(n))
    ip.txt(f'{"Group variable: " + ivar:<48}')
    R('Number of groups', comma_int(G))
    ip.txt('\n')
    ip.txt(f'{"R-squared:":<48}Obs per group:\n')
    ip.txt(f'{"     Within  = " + f4(r2w):<48}{"min":>17} = ')
    ip.res(f'{comma_int(Ti.min()):>10}\n')
    ip.txt(f'{"     Between = " + f4(r2b):<48}{"avg":>17} = ')
    ip.res(f'{Ti.mean():>10.1f}\n')
    ip.txt(f'{"     Overall = " + f4(r2o):<48}{"max":>17} = ')
    ip.res(f'{comma_int(Ti.max()):>10}\n\n')
    ip.txt(f'{"":<48}')
    R(tlab, tval)
    ip.txt(f'{corrline:<48}')
    R(plab, pval)
    ip.txt('\n')


def _xt_predict(ip, est, kind, u, gid, mask):
    xb = _predict_linear(ip, est, 'xb')
    if kind in (None, 'xb', ''):
        return xb
    d = ip.data
    full_u = np.full(d.n, np.nan)
    full_u[np.flatnonzero(mask)] = u[gid]
    if kind == 'u':
        return full_u
    if kind == 'ue':
        return depvar_values(ip, d, est['depvar'])[1] - xb
    if kind == 'e':
        return depvar_values(ip, d, est['depvar'])[1] - xb - full_u
    if kind == 'xbu':
        return xb + full_u
    return _predict_linear(ip, est, kind)


def _corr2(a, b):
    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1] ** 2)


def _xtreg_be(ip, d, y, yv, cols, mask, ivar):
    gid = _group_index(d, ivar, mask)
    Xall, names, info = assemble(cols, mask, cons=True)
    yy = y[mask]
    G = int(gid.max()) + 1
    ym = _gmeans(yy, gid)
    Xm = _gmeans(Xall, gid)
    active = detect_omitted(Xm, info, cons=True)
    X = Xm[:, active]
    XtXi = np.linalg.pinv(X.T @ X)
    b_act = XtXi @ X.T @ ym
    e = ym - X @ b_act
    K = len(active)
    df_r = G - K
    rss = float(e @ e)
    s2 = rss / df_r
    V_act = s2 * XtXi
    b, V = full_bV(len(names), active, b_act, V_act)
    names = [c.name for c in info]
    slopes = [j for j in active if info[j].kind != 'cons']
    F, dfm, pF = wald_test(b, V, slopes, df_r)
    xb = Xall[:, active] @ b_act
    r2_b = _corr2(X @ b_act, ym)
    r2_o = _corr2(xb, yy)
    r2_w = _corr2(xb - _gmeans(xb, gid)[gid], yy - ym[gid])
    Ti = np.bincount(gid)
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info, 'df_r': df_r, 'depvar': yv, 'sample': mask,
           'cmd': 'xtreg', 'stat': 't', 'vce': 'ols', 'model': 'be',
           'scalars': {'N': len(yy), 'N_g': G, 'df_m': dfm, 'df_r': df_r, 'F': F, 'r2': r2_b,
                       'r2_w': r2_w, 'r2_b': r2_b, 'r2_o': r2_o, 'rmse': math.sqrt(s2)},
           'macros': {'cmd': 'xtreg', 'model': 'be', 'depvar': yv, 'ivar': ivar}}

    def replay(ip_):
        ip_.txt('\n')
        xt_header(ip_, 'Between regression (regression on group means)', ivar, len(yy), G, r2_w, r2_b, r2_o, Ti,
                  f'F({dfm},{df_r})', f'{F:.2f}', 'Prob > F', f'{pF:.4f}',
                  f'sd(u_i + avg(e_i.)) = {g_fmt(math.sqrt(s2), 9)}')
        ip_.txt('\n')
        coef_table(ip_, est, 't')
    est['replay'] = replay
    est['predict'] = lambda ip_, kind, m_: _predict_linear(ip_, est, kind)
    return est


def _xtreg_re(ip, d, y, yv, cols, mask, vce, clv, ivar):
    gid = _group_index(d, ivar, mask)
    Xall, names, info = assemble(cols, mask, cons=True)
    yy = y[mask]
    n = len(yy)
    G = int(gid.max()) + 1
    Ti = np.bincount(gid).astype(float)
    ym = _gmeans(yy, gid)
    Xm = _gmeans(Xall, gid)
    # collinearity on full X
    active = detect_omitted(Xall, info, cons=True)
    # within regression for sigma_e
    Xw = Xall[:, active] - Xm[gid][:, active]
    tv = [k for k, j in enumerate(active) if info[j].kind != 'cons' and np.any(np.abs(Xw[:, k]) > 1e-10)]
    yw = yy - ym[gid]
    Xw_tv = Xw[:, tv]
    if Xw_tv.shape[1]:
        bw = np.linalg.lstsq(Xw_tv, yw, rcond=None)[0]
        ew = yw - Xw_tv @ bw
    else:
        ew = yw
    Kw = len(tv)
    sig_e2 = float(ew @ ew) / (n - G - Kw)
    # between regression
    Xb = Xm[:, active]
    bb = np.linalg.lstsq(Xb, ym, rcond=None)[0]
    eb = ym - Xb @ bb
    Kb = len(active)
    T_bar = G / np.sum(1.0 / Ti)
    sig_u2 = float(eb @ eb) / (G - Kb) - sig_e2 / T_bar
    if sig_u2 < 0:
        sig_u2 = 0.0
    theta = 1 - np.sqrt(sig_e2 / (Ti * sig_u2 + sig_e2))
    ys = yy - theta[gid] * ym[gid]
    Xs = Xall[:, active] - theta[gid][:, None] * Xm[gid][:, active]
    XtXi = np.linalg.pinv(Xs.T @ Xs)
    b_act = XtXi @ Xs.T @ ys
    es = ys - Xs @ b_act
    K = len(active)
    Gc = None
    if vce == 'ols':
        V_act = float(es @ es) / (n - K) * XtXi      # Stata uses the residual variance of the transformed regression
    else:
        cgid, cname = cluster_ids(d, clv, mask)
        Gc = int(cgid.max()) + 1
        V_act = sandwich(Xs, Xs * es[:, None], XtXi, cgid) * (Gc / (Gc - 1))
    b, V = full_bV(len(names), active, b_act, V_act)
    names = [c.name for c in info]
    slopes = [j for j in active if info[j].kind != 'cons']
    chi2, dfm, pchi = wald_test(b, V, slopes)
    xb = Xall[:, active] @ b_act
    r2_w = _corr2(xb - _gmeans(xb, gid)[gid], yy - ym[gid])
    r2_b = _corr2(_gmeans(xb, gid), ym)
    r2_o = _corr2(xb, yy)
    sigma_u, sigma_e = math.sqrt(sig_u2), math.sqrt(sig_e2)
    rho = sig_u2 / (sig_u2 + sig_e2)
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info, 'df_r': None, 'depvar': yv, 'sample': mask,
           'cmd': 'xtreg', 'stat': 'z', 'vce': vce, 'model': 're',
           'scalars': {'N': n, 'N_g': G, 'df_m': dfm, 'chi2': chi2, 'r2_w': r2_w, 'r2_b': r2_b, 'r2_o': r2_o,
                       'sigma_u': sigma_u, 'sigma_e': sigma_e, 'rho': rho, 'r2': r2_o},
           'macros': {'cmd': 'xtreg', 'model': 're', 'depvar': yv, 'ivar': ivar, 'vce': vce,
                      'title': 'Random-effects GLS regression', 'vcetype': 'Robust' if vce != 'ols' else ''}}
    if Gc:
        est['scalars']['N_clust'] = Gc

    def replay(ip_):
        ip_.txt('\n')
        xt_header(ip_, 'Random-effects GLS regression', ivar, n, G, r2_w, r2_b, r2_o, Ti,
                  f'Wald chi2({dfm})', f'{chi2:.2f}', 'Prob > chi2', f'{pchi:.4f}', 'corr(u_i, X) = 0 (assumed)')
        if vce != 'ols':
            msg = f'(Std. err. adjusted for {comma_int(Gc)} clusters in {clv})'
            ip_.txt(f'{msg:>78}\n')
        coef_table(ip_, est, 'z', robust='Robust' if vce != 'ols' else None,
                   extra_rows=[('sigma_u', sigma_u, ''), ('sigma_e', sigma_e, ''),
                               ('rho', rho, '(fraction of variance due to u_i)')])
    est['replay'] = replay
    est['Xpool'] = Xall[:, active]
    resb = _gmeans(yy - xb, gid)
    u_re = resb * (Ti * sig_u2) / (Ti * sig_u2 + sig_e2) if sig_u2 > 0 else np.zeros(G)
    est['predict'] = lambda ip_, kind, m_: _xt_predict(ip_, est, kind, u_re, gid, mask)
    return est


# ================================================================ IV
def _parse_iv(body):
    """Split 'y x1 (endog = instr) x2' into parts."""
    k = body.find('(')
    j = body.rfind(')')
    if k < 0 or j < 0:
        raise StataError('equation not found', 198)
    inner = body[k + 1:j]
    if '=' not in inner:
        raise StataError('invalid IV syntax', 198)
    endo, inst = inner.split('=', 1)
    outside = (body[:k] + ' ' + body[j + 1:]).split()
    return outside[0], outside[1:], endo.split(), inst.split()


class IVData:
    pass


def iv_setup(ip, p, d, method_tokens=None):
    yv_tok, exog, endo, inst = _parse_iv(p.body)
    yv = d.resolve(yv_tok)
    y = d.cols[yv].astype(float)
    mask = ip.mark(p) & ~np.isnan(y)
    w, wtype = get_weights(ip, p, d)
    cols_x1, mask = build_design(ip, d, exog, mask)
    cols_y2, mask = build_design(ip, d, endo, mask)
    cols_z, mask = build_design(ip, d, inst, mask)
    vce, clv = parse_vce(p.opts, multi=True)
    if wtype == 'pweight' and vce == 'ols':
        vce = 'robust'
    if clv:
        mask = cluster_mask(d, clv, mask)
    if w is not None:
        mask &= ~np.isnan(w) & (w > 0)
    absorb = p.opts.get('absorb', 1)
    hd = None
    if absorb:
        from .hdfe import Absorber
        hd = Absorber(ip, d, absorb, w)
        mask = hd.fit_mask(mask, singletons=not p.opts.has('keepsingletons'))
    nocons = p.opts.has('noconstant', 4) or hd is not None
    # rebuild with final mask
    cols_x1, _ = build_design(ip, d, exog, mask)
    cols_y2, _ = build_design(ip, d, endo, mask)
    cols_z, _ = build_design(ip, d, inst, mask)
    iv = IVData()
    iv.yv, iv.y = yv, y[mask]
    iv.mask = mask
    iv.vce, iv.clv = vce, clv
    iv.n = int(mask.sum())
    X1, n1, i1 = assemble(cols_x1, mask, cons=not nocons)
    Y2, n2, i2 = assemble(cols_y2, mask, cons=False)
    Z, nz, iz = assemble(cols_z, mask, cons=False)
    # omit base / collinear among exog
    a1 = detect_omitted(X1, i1, cons=not nocons)
    a2 = [j for j in range(Y2.shape[1]) if not i2[j].base]
    az = [j for j in range(Z.shape[1]) if not iz[j].base]
    iv.X1, iv.Y2, iv.Z = X1[:, a1], Y2[:, a2], Z[:, az]
    iv.i1, iv.i2, iv.iz = i1, i2, iz
    iv.a1, iv.a2, iv.az = a1, a2, az
    iv.names_x1 = [i1[j].name for j in range(len(i1))]
    iv.names_y2 = [i2[j].name for j in range(len(i2))]
    iv.names_z = [iz[j].name for j in az]
    iv.exog_names = [i1[j].name for j in a1 if i1[j].kind != 'cons']
    iv.nocons = nocons
    iv.toks = (exog, endo, inst)
    iv.cluster = None
    if vce == 'cluster':
        iv.cluster, iv.clname = cluster_ids(d, clv, mask)
    iv.hd, iv.dfa = hd, 0
    iv.wtype = wtype
    sw = None
    if w is not None:
        ws = w[mask]
        if wtype == 'fweight':
            iv.n = int(ws.sum())
            if vce != 'ols':
                raise StataError('fweights with robust or clustered standard errors are not supported here; use expand', 101)
        else:
            ws = ws * iv.n / ws.sum()
        sw = np.sqrt(ws)
    if hd is not None:
        iv.dfa = hd.dof(iv.cluster)
        dm = hd.demean(np.column_stack([iv.y[:, None], iv.X1, iv.Y2, iv.Z]))
        k1, k2 = iv.X1.shape[1], iv.Y2.shape[1]
        ty = iv.y - np.average(iv.y, weights=ws if w is not None else None)
        iv.tss_full = float(np.sum(ty ** 2 * (ws if w is not None else 1)))
        iv.y, iv.X1, iv.Y2, iv.Z = dm[:, 0], dm[:, 1:1 + k1], dm[:, 1 + k1:1 + k1 + k2], dm[:, 1 + k1 + k2:]
        keep = ~mark_collinear(iv.X1, None) if k1 else np.zeros(0, dtype=bool)
        iv.X1 = iv.X1[:, keep]
        iv.a1 = [j for j, kp in zip(a1, keep) if kp]
        for j, kp in zip(a1, keep):
            if not kp:
                i1[j].omitted = True
        iv.exog_names = [i1[j].name for j in iv.a1]
    ybar = 0.0 if nocons else (np.average(iv.y, weights=ws) if w is not None else iv.y.mean())
    r_ = (iv.y - ybar) * (sw if sw is not None else 1)
    iv.tss = float(r_ @ r_)
    if sw is not None:
        iv.y, iv.X1, iv.Y2, iv.Z = iv.y * sw, iv.X1 * sw[:, None], iv.Y2 * sw[:, None], iv.Z * sw[:, None]
    return iv


def kp_rk(Y, Z, groups=None, robust=True, lm=False):
    """Kleibergen-Paap (2006) rk statistic for rank K-1 of the reduced form (Y, Z partialled out)."""
    n, K = Y.shape
    L = Z.shape[1]
    Pi = np.linalg.lstsq(Z, Y, rcond=None)[0]              # L x K
    Szz, Syy = Z.T @ Z / n, Y.T @ Y / n
    v = Y - Z @ Pi
    U = Y if lm else v
    F = np.linalg.cholesky(np.linalg.inv(Szz)).T            # F'F = Szz^-1
    Fi = np.linalg.inv(F).T                                  # so that Fi' Fi = Szz
    Suu = Syy if lm else v.T @ v / n
    H = np.linalg.cholesky(np.linalg.inv(Suu)).T             # H'H = Suu^-1
    Theta = Fi @ Pi @ H.T                                    # normalised coefficients
    A_, S_, Bt = np.linalg.svd(Theta, full_matrices=True)
    q = K - 1
    B_ = Bt.T
    A22, B22 = A_[q:, q:], B_[q:, q:]
    A2, B2 = A_[:, q:], B_[:, q:]

    def msqrt(M):
        w_, Q = np.linalg.eigh((M + M.T) / 2)
        return Q @ np.diag(np.sqrt(np.maximum(w_, 0))) @ Q.T
    Aq = A2 @ np.linalg.inv(A22) @ msqrt(A22 @ A22.T)
    Bq = msqrt(B22 @ B22.T) @ np.linalg.inv(B22.T) @ B2.T
    lam = Aq.T @ Theta @ Bq.T                                # (L-q) x (K-q)
    # moments of vec(Theta): scores z_i (x) u_i, normalised
    Zn = Z @ np.linalg.inv(Szz) @ Fi.T
    Un = U @ H.T
    M_ = np.einsum('ij,ik->ikj', Zn @ Aq, Un @ Bq.T).reshape(n, -1)
    if isinstance(groups, MultiId):
        V = 0
        for sg, g in groups.terms():
            T = group_sums(M_, g)
            V = V + sg * (T.T @ T)
    else:
        T = M_ if groups is None else group_sums(M_, groups)
        V = T.T @ T
    V = V / n
    lv = lam.T.reshape(-1)
    return float(n * lv @ np.linalg.pinv(V) @ lv)


def tsls(y, X, Zf):
    ZtZi = np.linalg.pinv(Zf.T @ Zf)
    Pz_X = Zf @ (ZtZi @ (Zf.T @ X))
    A = np.linalg.pinv(Pz_X.T @ X)
    b = A @ (Pz_X.T @ y)
    e = y - X @ b
    return b, e, Pz_X, A


def kclass(y, X, Zf, Y2, X1):
    """LIML as a k-class estimator."""
    W = np.column_stack([y, Y2])
    W1 = _partial(W, X1)
    W2 = _partial(W, Zf)
    ev = np.linalg.eigvals(np.linalg.solve(W2.T @ W2, W1.T @ W1)).real
    kap = float(ev.min())
    MX = _partial(X, Zf)
    Xk = X - kap * MX                      # (I - k M_Z) X
    A = np.linalg.inv(Xk.T @ X)
    b = A @ (Xk.T @ y)
    return b, y - X @ b, Xk, A, kap


def gmm2(iv, X, Zf, p, d):
    """Two-step GMM (or iterated with igmm); weighting matrix from wmatrix(), vce() or robust."""
    wm = (p.opts.get('wmatrix', 3) or '').split()
    groups = iv.cluster
    kind = 'robust'
    if wm:
        if 'unadjusted'.startswith(wm[0]):
            kind = 'ols'
        elif 'cluster'.startswith(wm[0]) and len(wm[0]) > 1:
            groups = cluster_ids(d, wm[1], iv.mask)[0]
        elif not 'robust'.startswith(wm[0]):
            raise StataError(f'wmatrix({wm[0]}) not supported', 198)
    n = len(iv.y)

    def smat(e):
        if kind == 'ols':
            return (e @ e) / n * (Zf.T @ Zf)
        S = Zf * e[:, None]
        if groups is not None:
            S = group_sums(S, groups)
        return S.T @ S
    b, e, _, _ = tsls(iv.y, X, Zf)
    ZX, Zy = Zf.T @ X, Zf.T @ iv.y
    for _ in range(200 if p.opts.has('igmm') else 1):
        W = np.linalg.pinv(smat(e))
        bn = np.linalg.solve(ZX.T @ W @ ZX, ZX.T @ W @ Zy)
        dl = np.max(np.abs(bn - b) / (np.abs(b) + 1e-8))
        b, e = bn, iv.y - X @ bn
        if dl < 1e-10:
            break
    g = Zf.T @ e
    J = float(g @ W @ g)
    S2 = smat(e)
    B = np.linalg.inv(ZX.T @ W @ ZX)
    V = B @ ZX.T @ W @ S2 @ W @ ZX @ B
    return b, e, V, J


@command('ivregress')
def cmd_ivregress(ip, cmd, rest, by):
    rest = rest.strip()
    method = rest.split()[0]
    p = parse_command(rest[len(method):])
    d = ip.data
    if method not in ('2sls', 'liml', 'gmm'):
        raise StataError(f'invalid estimator {method}; use 2sls, liml or gmm', 198)
    iv = iv_setup(ip, p, d)
    if iv.Z.shape[1] < iv.Y2.shape[1]:
        raise StataError('equation not identified; must have at least as many instruments not in the regression as there are instrumented variables', 481)
    small = p.opts.has('small')
    X = np.column_stack([iv.Y2, iv.X1])
    Zf = np.column_stack([iv.Z, iv.X1])
    n = iv.n
    k = X.shape[1]
    kappa = None
    if method == 'gmm':
        b_act, e, V_gmm, J = gmm2(iv, X, Zf, p, d)
        A = Xh = None
    elif method == 'liml':
        b_act, e, Xh, A, kappa = kclass(iv.y, X, Zf, iv.Y2, iv.X1)
    else:
        b_act, e, Xh, A = tsls(iv.y, X, Zf)
    rss = float(e @ e)
    if method == 'gmm':
        V_act = V_gmm * (n / (n - k) if small else 1)
    elif iv.vce == 'ols':
        s2 = rss / (n - k) if small else rss / n
        V_act = s2 * A
    elif iv.vce == 'robust':
        V_act = sandwich(Xh, Xh * e[:, None], A) * (n / (n - k) if small else 1)
    else:
        G = int(iv.cluster.max()) + 1
        qc = (G / (G - 1)) * ((n - 1) / (n - k) if small else 1)
        V_act = sandwich(Xh, Xh * e[:, None], A, iv.cluster) * qc
    # names: endog first then exog (with bases/omitted from exog)
    info = [iv.i2[j] for j in iv.a2] + list(iv.i1)
    names = [c.name for c in info]
    active = list(range(len(iv.a2))) + [len(iv.a2) + j for j in iv.a1]
    b, V = full_bV(len(names), active, b_act, V_act)
    tss = iv.tss
    r2 = 1 - rss / tss
    rmse = math.sqrt(rss / (n - k) if small else rss / n)
    slopes = [a for a, c in zip(active, [info[a] for a in active]) if c.kind != 'cons']
    G = int(iv.cluster.max()) + 1 if iv.cluster is not None else None
    if small:
        dft = (G - 1) if G else n - k
        stat, dfm, pv = wald_test(b, V, slopes, dft)
    else:
        dft = None
        stat, dfm, pv = wald_test(b, V, slopes)
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info, 'df_r': dft, 'depvar': iv.yv, 'sample': iv.mask,
           'cmd': 'ivregress', 'stat': 't' if small else 'z', 'vce': iv.vce, 'iv': iv, 'small': small,
           'scalars': {'N': n, 'r2': r2 if r2 > 0 else np.nan, 'rmse': rmse, 'rss': rss, 'df_m': dfm,
                       'chi2' if not small else 'F': stat},
           'macros': {'cmd': 'ivregress', 'depvar': iv.yv, 'instd': ' '.join(iv.names_y2[j] for j in iv.a2),
                      'insts': ' '.join(iv.exog_names + iv.names_z), 'exogr': ' '.join(iv.exog_names),
                      'vce': iv.vce, 'clustvar': iv.clv or '', 'vcetype': 'Robust' if iv.vce != 'ols' else ''}}
    est['macros']['estimator'] = method
    if kappa is not None:
        est['scalars']['kappa'] = kappa
    if method == 'gmm':
        est['scalars']['J'] = J
    if G:
        est['scalars']['N_clust'] = G
    if not small:
        est['scalars']['df_r'] = np.nan

    def first_stage(ip_):
        ip_.txt('\nFirst-stage regressions\n-----------------------\n')
        N1 = [iv.i1[j] for j in iv.a1]
        zi = [Col(name=nm, values=None, term=-1, group='', level='', kind='cont', vars=[]) for nm in iv.names_z]
        o = [len(zi) + j for j, c in enumerate(N1) if c.kind != 'cons'] + list(range(len(zi))) + [len(zi) + j for j, c in enumerate(N1) if c.kind == 'cons']
        inf = zi + N1
        P = np.linalg.pinv(Zf.T @ Zf)
        kz = Zf.shape[1]
        cons = any(c.kind == 'cons' for c in N1)
        for q, j in enumerate(iv.a2):
            y2 = iv.Y2[:, q]
            g = P @ (Zf.T @ y2)
            u = y2 - Zf @ g
            if iv.vce == 'ols':
                Vg, d2 = P * (u @ u) / (n - kz), n - kz
            else:
                Vg = sandwich(Zf, Zf * u[:, None], P, iv.cluster) * (n / (n - kz) if iv.cluster is None else G / (G - 1) * (n - 1) / (n - kz))
                d2 = n - kz if iv.cluster is None else G - 1
            Fs, d1, pf = wald_test(g, Vg, [i for i, c in enumerate(inf) if c.kind != 'cons'], d2)
            t2 = float(np.sum((y2 - (y2.mean() if cons else 0)) ** 2))
            rr = 1 - float(u @ u) / t2
            ip_.txt('\n')
            for a_, v_ in (('Number of obs', comma_int(n)), (f'F({d1}, {d2})', f'{Fs:.2f}'), ('Prob > F', f'{pf:.4f}'), ('R-squared', f'{rr:.4f}'),
                           ('Adj R-squared', f'{1 - (1 - rr) * (n - cons) / (n - kz):.4f}'), ('Root MSE', f'{math.sqrt(u @ u / (n - kz)):.4f}')):
                ip_.txt(f'{"":<56}{a_:<13} = ')
                ip_.res(f'{v_:>6}\n')
            ip_.txt('\n')
            fe_ = {'names': [inf[i].name for i in o], 'b': g[o], 'V': Vg[np.ix_(o, o)], 'colinfo': [inf[i] for i in o], 'df_r': d2, 'depvar': iv.names_y2[j]}
            coef_table(ip_, fe_, 't', robust='Robust' if iv.vce != 'ols' else None)
        ip_.txt('\n')

    def replay(ip_):
        if p.opts.has('first'):
            first_stage(ip_)
        ip_.txt('\n')
        right = [('Number of obs', comma_int(n)),
                 (f'Wald chi2({dfm})' if not small else f'F({dfm}, {dft})', f'{stat:.2f}'),
                 ('Prob > chi2' if not small else 'Prob > F', f'{pv:.4f}'),
                 ('R-squared', f'{r2:.4f}' if r2 > 0 else '.'), ('Root MSE', g_fmt(rmse, 6))]
        right_lines(ip_, [f'Instrumental variables {method.upper()} regression'], right)
        ip_.txt('\n')
        if G:
            msg = f'(Std. err. adjusted for {comma_int(G)} clusters in {iv.clv})'
            ip_.txt(f'{msg:>78}\n')
        coef_table(ip_, est, 't' if small else 'z', robust='Robust' if iv.vce != 'ols' else None)
        ip_.txt(f'Endogenous: {est["macros"]["instd"]}\n')
        ip_.txt(f'Exogenous:  {est["macros"]["insts"]}\n')
    est['replay'] = replay
    est['rhs_tokens'] = iv.toks[1] + iv.toks[0]
    est['levels'] = None
    est['predict'] = lambda ip_, kind, m_: _predict_linear(ip_, est, kind)
    ip.set_estimation(est)
    replay(ip)


def _partial(M, X1):
    if X1.shape[1] == 0:
        return M
    B = np.linalg.lstsq(X1, M, rcond=None)[0]
    return M - X1 @ B


def first_stage_stats(iv, vce, small=True):
    """Per-endogenous first-stage statistics."""
    out = []
    Zf = np.column_stack([iv.Z, iv.X1])
    n = iv.n
    kz = Zf.shape[1] + iv.dfa
    L = iv.Z.shape[1]
    Zp = _partial(iv.Z, iv.X1)
    for j in range(iv.Y2.shape[1]):
        y2 = iv.Y2[:, j]
        bfull = np.linalg.lstsq(Zf, y2, rcond=None)[0]
        e = y2 - Zf @ bfull
        rss = float(e @ e)
        tss = float(np.sum((y2 - y2.mean()) ** 2))
        r2 = 1 - rss / tss
        r2a = 1 - (1 - r2) * (n - 1) / (n - kz)
        y2p = _partial(y2[:, None], iv.X1)[:, 0]
        pr2 = 1 - rss / float(y2p @ y2p)
        if vce == 'ols':
            F = (pr2 / L) / ((1 - pr2) / (n - kz))
            df2 = n - kz
        else:
            ZtZi = np.linalg.pinv(Zf.T @ Zf)
            groups = iv.cluster if vce == 'cluster' else None
            Vr = sandwich(Zf, Zf * e[:, None], ZtZi, groups)
            if vce == 'cluster':
                G = int(groups.max()) + 1
                Vr *= G / (G - 1) * (n - 1) / (n - kz)
                df2 = G - 1
            else:
                Vr *= n / (n - kz)
                df2 = n - kz
            idx = list(range(L))
            bz = bfull[idx]
            F = float(bz @ np.linalg.pinv(Vr[np.ix_(idx, idx)]) @ bz) / L
        out.append({'r2': r2, 'r2a': r2a, 'pr2': pr2, 'F': F, 'df1': L, 'df2': df2,
                    'p': sps.f.sf(F, L, df2), 'b': bfull, 'e': e})
    return out


_SY_SIZE = {1: (16.38, 8.96, 6.66, 5.53), 2: (19.93, 11.59, 8.75, 7.25), 3: (22.30, 12.83, 9.54, 7.80),
            4: (24.58, 13.96, 10.26, 8.31), 5: (26.87, 15.09, 10.98, 8.84)}
_SY_LIML = {1: (16.38, 8.96, 6.66, 5.53), 2: (8.68, 5.33, 4.42, 3.92), 3: (6.46, 4.36, 3.69, 3.32),
            4: (5.44, 3.87, 3.30, 2.98), 5: (4.84, 3.56, 3.05, 2.77)}
_SY_BIAS = {3: (13.91, 9.08, 6.46, 5.39), 4: (16.85, 10.27, 6.71, 5.34), 5: (18.37, 10.83, 6.77, 5.25)}


def estat_firststage(ip):
    est = ip.est
    iv = est['iv']
    fs = first_stage_stats(iv, iv.vce)
    L = iv.Z.shape[1]
    ip.txt('\n  First-stage regression summary statistics\n')
    ip.txt('  ' + '-' * 76 + '\n')
    rob = iv.vce != 'ols'
    ip.txt(f'  {"":>12} |{"Adjusted":>20}{"Partial":>13}{"Robust" if rob else "":>12}\n')
    ip.txt(f'  {"Variable":>12} |{"R-sq.":>10}{"R-sq.":>10}{"R-sq.":>13}{"F(" + str(L) + "," + str(fs[0]["df2"]) + ")":>14}{"Prob > F":>11}\n')
    ip.txt('  ' + '-' * 13 + '+' + '-' * 62 + '\n')
    for j, s in zip(iv.a2, fs):
        ip.txt(f'  {abbrev(iv.names_y2[j]):>12} |')
        ip.res(f'{s["r2"]:>10.4f}{s["r2a"]:>10.4f}{s["pr2"]:>13.4f}{s["F"]:>14.4f}{s["p"]:>11.4f}\n')
    ip.txt('  ' + '-' * 76 + '\n')
    if rob:
        ip.txt('\n  (no minimum eigenvalue statistic reported with robust or cluster VCE)\n')
    else:
        mineig = fs[0]['F'] if len(fs) == 1 else min(s['F'] for s in fs)
        ip.txt('\n  Minimum eigenvalue statistic = ')
        ip.res(f'{mineig:.4f}\n\n')
        ip.txt('  Critical Values                      # of endogenous regressors:    ')
        ip.res(f'{len(fs)}\n')
        ip.txt('  H0: Instruments are weak             # of excluded instruments:     ')
        ip.res(f'{L}\n')
        ip.txt('  ' + '-' * 69 + '\n')
        ip.txt('                                     |    5%     10%     20%     30%\n')
        ip.txt('  2SLS relative bias                 |')
        if L in _SY_BIAS:
            ip.res(''.join(f'{v:>8.2f}' for v in _SY_BIAS[L]) + '\n')
        else:
            ip.txt('         (not available)\n')
        ip.txt('  -----------------------------------+' + '-' * 33 + '\n')
        ip.txt('                                     |   10%     15%     20%     25%\n')
        ip.txt('  2SLS size of nominal 5% Wald test  |')
        ip.res(''.join(f'{v:>8.2f}' for v in _SY_SIZE.get(L, (np.nan,) * 4)) + '\n')
        ip.txt('  LIML size of nominal 5% Wald test  |')
        ip.res(''.join(f'{v:>8.2f}' for v in _SY_LIML.get(L, (np.nan,) * 4)) + '\n')
        ip.txt('  ' + '-' * 69 + '\n')
    ip.set_r(scalars={'mineig': fs[0]['F']} if fs else {},
             matrices={'singleresults': E.Matrix(np.array([[s['r2'], s['r2a'], s['pr2'], s['F'], s['df1'],
                                                             s['df2'], s['p']] for s in fs]))})


def estat_endogenous(ip):
    est = ip.est
    iv = est['iv']
    n = iv.n
    fs = first_stage_stats(iv, 'ols')
    V2 = np.column_stack([s['e'] for s in fs])
    ke = V2.shape[1]
    X = np.column_stack([iv.Y2, iv.X1])
    if iv.vce == 'ols':
        Xr = X
        br = np.linalg.lstsq(Xr, iv.y, rcond=None)[0]
        ssr_r = float(np.sum((iv.y - Xr @ br) ** 2))
        Xu = np.column_stack([X, V2])
        bu = np.linalg.lstsq(Xu, iv.y, rcond=None)[0]
        ssr_u = float(np.sum((iv.y - Xu @ bu) ** 2))
        # Durbin uses the IV-based statistic
        Zf = np.column_stack([iv.Z, iv.X1])
        b2, e2, Xh, A = tsls(iv.y, X, Zf)
        Pz = lambda v: Zf @ np.linalg.lstsq(Zf, v, rcond=None)[0]
        e_ols = iv.y - X @ br
        num = float(e2 @ Pz(e2)) - float(e_ols @ Pz(e_ols))
        D = n * (ssr_r - ssr_u) / ssr_r
        WH = ((ssr_r - ssr_u) / ke) / (ssr_u / (n - Xu.shape[1]))
        df2 = n - Xu.shape[1]
        ip.txt('\n  Tests of endogeneity\n  H0: Variables are exogenous\n\n')
        ip.txt(f'  Durbin (score) chi2({ke})          =  ')
        ip.res(f'{D:.5g}'.rjust(8))
        ip.txt('  (p = ')
        ip.res(f'{sps.chi2.sf(D, ke):.4f}')
        ip.txt(')\n')
        ip.txt(f'  Wu-Hausman F({ke},{df2})'.ljust(36) + '=  ')
        ip.res(f'{WH:.5g}'.rjust(8))
        ip.txt('  (p = ')
        ip.res(f'{sps.f.sf(WH, ke, df2):.4f}')
        ip.txt(')\n')
        ip.set_r(scalars={'durbin': D, 'p_durbin': sps.chi2.sf(D, ke), 'wu': WH, 'p_wu': sps.f.sf(WH, ke, df2),
                          'df': ke, 'wudf_r': df2})
    else:
        Xu = np.column_stack([X, V2])
        XtXi = np.linalg.pinv(Xu.T @ Xu)
        bu = XtXi @ Xu.T @ iv.y
        eu = iv.y - Xu @ bu
        groups = iv.cluster if iv.vce == 'cluster' else None
        Vr = sandwich(Xu, Xu * eu[:, None], XtXi, groups)
        k = Xu.shape[1]
        if groups is not None:
            G = int(groups.max()) + 1
            Vr *= G / (G - 1) * (n - 1) / (n - k)
            df2 = G - 1
        else:
            Vr *= n / (n - k)
            df2 = n - k
        idx = list(range(k - ke, k))
        bb = bu[idx]
        Fr = float(bb @ np.linalg.pinv(Vr[np.ix_(idx, idx)]) @ bb) / ke
        # robust score (Wooldridge 1995): estimated under H0 (endogenous regressors exogenous),
        # i.e. OLS residuals, with the first-stage residuals partialled on all regressors
        b_ols = np.linalg.lstsq(X, iv.y, rcond=None)[0]
        e_ols = iv.y - X @ b_ols
        R = _partial(V2, X)
        U = R * e_ols[:, None]
        if groups is not None:
            Gs = int(groups.max()) + 1
            S = np.zeros((Gs, U.shape[1]))
            np.add.at(S, groups, U)
            U = S
        ones = np.ones(U.shape[0])
        coef = np.linalg.lstsq(U, ones, rcond=None)[0]
        ssr = float(np.sum((ones - U @ coef) ** 2))
        score = U.shape[0] - ssr
        ip.txt('\n  Tests of endogeneity\n  H0: Variables are exogenous\n\n')
        ip.txt(f'  Robust score chi2({ke})'.ljust(36) + '=  ')
        ip.res(f'{score:.5g}'.rjust(8))
        ip.txt('  (p = ')
        ip.res(f'{sps.chi2.sf(score, ke):.4f}')
        ip.txt(')\n')
        ip.txt(f'  Robust regression F({ke},{df2})'.ljust(36) + '=  ')
        ip.res(f'{Fr:.5g}'.rjust(8))
        ip.txt('  (p = ')
        ip.res(f'{sps.f.sf(Fr, ke, df2):.4f}')
        ip.txt(')\n')
        if groups is not None:
            ip.txt(f'  (Adjusted for {G} clusters in {iv.clv})\n')
        ip.set_r(scalars={'score': score, 'p_score': sps.chi2.sf(score, ke), 'regF': Fr,
                          'p_regF': sps.f.sf(Fr, ke, df2), 'df': ke, 'regFdf_n': ke, 'regFdf_r': df2})


# ---------------------------------------------------------------- ivreg2
@command('ivreg2', 'ivreg', 'ivreghdfe')
def cmd_ivreg2(ip, cmd, rest, by):
    p = parse_command(rest)
    for o in ('gmm2s', 'liml', 'cue', 'fuller', 'bw', 'dkraay', 'kclass'):
        if p.opts.has(o):
            raise StataError(f'option {o} is not supported by {cmd} in EconStat (2SLS only); see ivregress liml / gmm', 198)
    if cmd == 'ivreghdfe' and not p.opts.has('absorb', 1):
        raise StataError('option absorb() required', 198)
    d = ip.data
    iv = iv_setup(ip, p, d)
    small = p.opts.has('small') or iv.hd is not None
    n = iv.n
    X = np.column_stack([iv.Y2, iv.X1])
    Zf = np.column_stack([iv.Z, iv.X1])
    k = X.shape[1] + iv.dfa
    L1 = iv.Z.shape[1]
    if L1 < iv.Y2.shape[1]:
        raise StataError('equation not identified; must have at least as many instruments not in the regression as there are instrumented variables', 481)
    kz = Zf.shape[1] + iv.dfa
    b_act, e, Xh, A = tsls(iv.y, X, Zf)
    rss = float(e @ e)
    groups = iv.cluster
    G = int(groups.max()) + 1 if groups is not None else None
    if iv.vce == 'ols':
        s2 = rss / (n - k) if small else rss / n
        V_act = s2 * A
    else:
        V_act = sandwich(Xh, Xh * e[:, None], A, groups)
        if small:
            V_act *= (G / (G - 1) * (n - 1) / (n - k)) if G else n / (n - k)
    info = [iv.i2[j] for j in iv.a2] + list(iv.i1)
    names = [c.name for c in info]
    active = list(range(len(iv.a2))) + [len(iv.a2) + j for j in iv.a1]
    b, V = full_bV(len(names), active, b_act, V_act)
    tss = iv.tss
    utss = float(iv.y @ iv.y)
    r2c = 1 - rss / tss
    r2u = 1 - rss / utss
    rmse = math.sqrt(rss / (n - k) if small else rss / n)
    slopes = [a for a in active if info[a].kind != 'cons']
    df2 = (G - 1) if G else (n - k)
    Fw, dfm, pF = wald_test(b, V, slopes, df2)
    if not small:
        # ivreg2 reports F with large-sample V rescaled
        chi2, _, _ = wald_test(b, V, slopes)
        Fw = chi2 / dfm * ((n - k) / n if not G else (G - 1) / G * (n - k) / (n - 1)) if dfm else np.nan
        pF = sps.f.sf(Fw, dfm, df2)
    # identification statistics
    Zp = _partial(iv.Z, iv.X1)
    Y2p = _partial(iv.Y2, iv.X1)
    # Cragg-Donald (min eigenvalue)
    try:
        SZZ = Zp.T @ Zp
        Pz_Y = Zp @ np.linalg.lstsq(Zp, Y2p, rcond=None)[0]
        Mz_Y = Y2p - Pz_Y
        Sv = Mz_Y.T @ Mz_Y / (n - kz)
        Sp = Pz_Y.T @ Pz_Y
        Lc = np.linalg.cholesky(np.linalg.inv(Sv))
        cd_mat = Lc.T @ Sp @ Lc
        cd_eig = float(np.min(np.linalg.eigvalsh(cd_mat)))
        cdf = cd_eig / L1
        # Anderson canonical corr LM
        Syy = Y2p.T @ Y2p
        can = np.linalg.eigvals(np.linalg.solve(Syy, Sp)).real
        anderson = n * float(np.min(can))
    except np.linalg.LinAlgError:
        cdf = anderson = np.nan
    # Kleibergen-Paap (single endogenous regressor: robust tests on pi)
    kp_lm = kp_f = np.nan
    if iv.vce != 'ols' and iv.Y2.shape[1] >= 1:
        nn = len(iv.y)
        try:
            wald = kp_rk(Y2p, Zp, groups)
            kp_lm = kp_rk(Y2p, Zp, groups, lm=True)
        except np.linalg.LinAlgError:
            wald = np.nan
        kp_f = wald / L1 * ((nn - kz) / nn if not G else (nn - kz) / (nn - 1) * (G - 1) / G)
    # overidentification
    if L1 > iv.Y2.shape[1]:
        if iv.vce == 'ols':
            ePz = Zf @ np.linalg.lstsq(Zf, e, rcond=None)[0]
            J = float(e @ ePz) / (rss / n)
            jname = 'Sargan statistic (overidentification test of all instruments):'
        else:
            Ze = Zf * e[:, None]
            if isinstance(groups, MultiId):
                S = 0
                for sg, g_ in groups.terms():
                    T_ = group_sums(Ze, g_)
                    S = S + sg * (T_.T @ T_)
                S = S / n
            else:
                if groups is not None:
                    Ze = group_sums(Ze, groups)
                S = Ze.T @ Ze / n
            Wm = np.linalg.pinv(S)
            # efficient GMM
            ZX = Zf.T @ X / n
            Zy = Zf.T @ iv.y / n
            bg = np.linalg.pinv(ZX.T @ Wm @ ZX) @ ZX.T @ Wm @ Zy
            eg = iv.y - X @ bg
            gbar = Zf.T @ eg / n
            J = float(n * gbar @ Wm @ gbar)
            jname = 'Hansen J statistic (overidentification test of all instruments):'
        Jdf = L1 - iv.Y2.shape[1]
        Jp = sps.chi2.sf(J, Jdf)
    else:
        J, Jdf, Jp = 0.0, 0, np.nan
        jname = ('Hansen J statistic' if iv.vce != 'ols' else 'Sargan statistic') + ' (overidentification test of all instruments):'
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info, 'df_r': df2 if small else None, 'depvar': iv.yv,
           'sample': iv.mask, 'cmd': 'ivreg2', 'stat': 't' if small else 'z', 'vce': iv.vce, 'iv': iv,
           'scalars': {'N': n, 'r2': r2c, 'r2c': r2c, 'r2u': r2u, 'rmse': rmse, 'rss': rss, 'F': Fw, 'df_m': dfm,
                       'cdf': cdf, 'widstat': kp_f if iv.vce != 'ols' else cdf, 'idstat': kp_lm if iv.vce != 'ols' else anderson,
                       'j': J, 'jdf': Jdf, 'jp': Jp, 'N_clust': G if G else np.nan, 'df_r': df2},
           'macros': {'cmd': 'ivreg2', 'depvar': iv.yv, 'instd': ' '.join(iv.names_y2[j] for j in iv.a2),
                      'inexog': ' '.join(iv.exog_names), 'exexog': ' '.join(iv.names_z),
                      'vce': iv.vce, 'clustvar': iv.clv or '', 'vcetype': 'Robust' if iv.vce != 'ols' else ''}}

    def replay(ip_):
        if p.opts.has('first') or p.opts.has('ffirst'):
            _ivreg2_first(ip_, iv, small)
        ip_.txt('\nIV (2SLS) estimation\n--------------------\n\n')
        ip_.txt('Estimates efficient for homoskedasticity only\n')
        if iv.vce == 'robust':
            ip_.txt('Statistics robust to heteroskedasticity\n')
        elif iv.vce == 'cluster':
            ip_.txt(f'Statistics robust to heteroskedasticity and clustering on {iv.clv}\n')
        else:
            ip_.txt('Statistics consistent for homoskedasticity only\n')
        ip_.txt('\n')
        if G:
            ip_.txt(f'Number of clusters ({iv.clv}) = {G:>11}{"":>15}Number of obs = {n:>8}\n')
        else:
            ip_.txt(f'{"":>54}Number of obs = {n:>8}\n')
        ip_.txt(f'{"":>54}F({dfm:>3},{df2:>6}) = {Fw:>8.2f}\n')
        ip_.txt(f'{"":>54}Prob > F      = {pF:>8.4f}\n')
        ip_.txt(f'Total (centered) SS     = {g_fmt(tss, 12):>12}{"":>17}Centered R2   = {r2c:>8.4f}\n')
        ip_.txt(f'Total (uncentered) SS   = {g_fmt(utss, 12):>12}{"":>17}Uncentered R2 = {r2u:>8.4f}\n')
        ip_.txt(f'Residual SS             = {g_fmt(rss, 12):>12}{"":>17}Root MSE      = {g_fmt(rmse, 8):>8}\n\n')
        coef_table(ip_, est, 't' if small else 'z', robust='Robust' if iv.vce != 'ols' else None)
        if iv.vce != 'ols':
            ip_.txt('Underidentification test (Kleibergen-Paap rk LM statistic):'.ljust(66))
            ip_.res(f'{kp_lm:>12.3f}\n')
        else:
            ip_.txt('Underidentification test (Anderson canon. corr. LM statistic):'.ljust(66))
            ip_.res(f'{anderson:>12.3f}\n')
        idv = kp_lm if iv.vce != 'ols' else anderson
        ip_.txt(f'{"Chi-sq(" + str(L1 - iv.Y2.shape[1] + 1) + ") P-val =":>63}')
        ip_.res(f'{sps.chi2.sf(idv, L1 - iv.Y2.shape[1] + 1):>15.4f}\n')
        ip_.txt('-' * 78 + '\n')
        ip_.txt('Weak identification test (Cragg-Donald Wald F statistic):'.ljust(66))
        ip_.res(f'{cdf:>12.3f}\n')
        if iv.vce != 'ols':
            ip_.txt('                         (Kleibergen-Paap rk Wald F statistic):'.ljust(66))
            ip_.res(f'{kp_f:>12.3f}\n')
        sy = _SY_SIZE.get(L1) if iv.Y2.shape[1] == 1 else None
        if sy:
            labs = ['10%', '15%', '20%', '25%']
            for kk, (lb, v) in enumerate(zip(labs, sy)):
                pre = 'Stock-Yogo weak ID test critical values: ' if kk == 0 else ' ' * 41
                ip_.txt(f'{pre}{lb} maximal IV size'.ljust(66))
                ip_.res(f'{v:>12.2f}\n')
            ip_.txt('Source: Stock-Yogo (2005).  Reproduced by permission.\n')
            if iv.vce != 'ols':
                ip_.txt('NB: Critical values are for Cragg-Donald F statistic and i.i.d. errors.\n')
        ip_.txt('-' * 78 + '\n')
        ip_.txt(jname.ljust(66))
        ip_.res(f'{J:>12.3f}\n')
        if Jdf:
            ip_.txt(f'{"Chi-sq(" + str(Jdf) + ") P-val =":>63}')
            ip_.res(f'{Jp:>15.4f}\n')
        else:
            ip_.txt(f'{"(equation exactly identified)":>78}\n')
        for opt in ('endog', 'orthog'):
            if p.opts.has(opt):
                _ivreg2_ctest(ip_, iv, p.opts.get(opt), opt, b_act, e)
        ip_.txt('-' * 78 + '\n')
        ip_.txt(f'Instrumented:         {est["macros"]["instd"]}\n')
        ip_.txt(f'Included instruments: {est["macros"]["inexog"]}\n')
        ip_.txt(f'Excluded instruments: {est["macros"]["exexog"]}\n')
        ip_.txt('-' * 78 + '\n')
    est['replay'] = replay
    est['rhs_tokens'] = iv.toks[1] + iv.toks[0]
    est['levels'] = None
    est['predict'] = lambda ip_, kind, m_: _predict_linear(ip_, est, kind)
    ip.set_estimation(est)
    replay(ip)


def _ivreg2_first(ip, iv, small):
    fs = first_stage_stats(iv, iv.vce)
    Zf = np.column_stack([iv.Z, iv.X1])
    names_z = iv.names_z + [iv.i1[j].name for j in iv.a1]
    for j, s in zip(iv.a2, fs):
        ip.txt(f'\nFirst-stage regressions\n-----------------------\n\nFirst-stage regression of {iv.names_y2[j]}:\n\n')
        n = iv.n
        ZtZi = np.linalg.pinv(Zf.T @ Zf)
        groups = iv.cluster if iv.vce == 'cluster' else None
        if iv.vce == 'ols':
            Vz = float(s['e'] @ s['e']) / (n - Zf.shape[1]) * ZtZi
        else:
            Vz = sandwich(Zf, Zf * s['e'][:, None], ZtZi, groups)
        est = {'names': names_z, 'b': s['b'], 'V': Vz, 'colinfo': None, 'depvar': iv.names_y2[j]}
        coef_table(ip, est, 'z')
        ip.txt(f'F test of excluded instruments:\n  F({s["df1"]},{s["df2"]}) = ')
        ip.res(f'{s["F"]:8.2f}\n')
        ip.txt('  Prob > F      = ')
        ip.res(f'{s["p"]:8.4f}\n')
    ip.txt('\nSummary results for first-stage regressions\n-------------------------------------------\n\n')
    ip.txt('Variable     | F(' + f'{fs[0]["df1"]},{fs[0]["df2"]}' + ')  P-val | Partial R2\n')
    for j, s in zip(iv.a2, fs):
        ip.txt(f'{abbrev(iv.names_y2[j]):<12} |')
        ip.res(f'{s["F"]:>10.2f}{s["p"]:>8.4f} |{s["pr2"]:>10.4f}\n')


def _ivreg2_ctest(ip, iv, varlist, kind, b, e):
    ip.txt('-' * 78 + '\n')
    if kind == 'endog':
        ip.txt(f'Endogeneity test of endogenous regressors:'.ljust(66))
    else:
        ip.txt(f'-orthog- option:\nC statistic (exogeneity/orthogonality of specified instruments):'.ljust(66))
    # difference-in-Sargan with homoskedastic approximation
    n = iv.n
    X = np.column_stack([iv.Y2, iv.X1])
    Zf = np.column_stack([iv.Z, iv.X1])
    if kind == 'endog':
        Zbig = np.column_stack([Zf, iv.Y2])
    else:
        Zbig = Zf
    def J_of(Zm, Xm):
        bb, ee, _, _ = tsls(iv.y, Xm, Zm)
        Pe = Zm @ np.linalg.lstsq(Zm, ee, rcond=None)[0]
        return float(ee @ Pe) / (float(ee @ ee) / n)
    Ju = J_of(Zf, X)
    Jr = J_of(Zbig, X)
    C = max(Jr - Ju, 0.0)
    ip.res(f'{C:>12.3f}\n')
    ip.txt(f'{"Chi-sq(1) P-val =":>63}')
    ip.res(f'{sps.chi2.sf(C, 1):>15.4f}\n')
    ip.txt(f'Regressors tested:    {varlist}\n' if kind == 'endog' else f'Instruments tested:   {varlist}\n')


@command('weakivtest')
def cmd_weakivtest(ip, cmd, rest, by):
    est = ip.est
    if est is None or 'iv' not in est:
        raise StataError('weakivtest requires ivreg2 or ivregress estimates', 301)
    iv = est['iv']
    if iv.Y2.shape[1] != 1:
        raise StataError('weakivtest supports one endogenous regressor', 198)
    n = iv.n
    Zp = _partial(iv.Z, iv.X1)
    y2 = _partial(iv.Y2, iv.X1)[:, 0]
    yp = _partial(iv.y[:, None], iv.X1)[:, 0]
    L = Zp.shape[1]
    # normalise instruments: Q_zz = Z'Z/n
    Qzz = Zp.T @ Zp / n
    pi = np.linalg.lstsq(Zp, y2, rcond=None)[0]
    v2 = y2 - Zp @ pi
    gam = np.linalg.lstsq(Zp, yp, rcond=None)[0]
    v1 = yp - Zp @ gam
    groups = iv.cluster if iv.vce == 'cluster' else None
    Qi = np.linalg.inv(Qzz)

    def avar(a, b_):
        S1 = Zp * a[:, None]
        S2 = Zp * b_[:, None]
        if groups is not None:
            G = int(groups.max()) + 1
            T1 = np.zeros((G, L))
            T2 = np.zeros((G, L))
            np.add.at(T1, groups, S1)
            np.add.at(T2, groups, S2)
            S1, S2 = T1, T2
        return Qi @ (S1.T @ S2 / n) @ Qi
    W2 = avar(v2, v2)
    Feff = float(n * pi @ Qzz @ pi / np.trace(W2 @ Qzz))
    # critical values via Patnaik approximation (simplified, K_eff = L for one instrument)
    cv = {5: 37.418, 10: 23.109, 20: 15.062, 30: 12.039} if L == 1 else None
    ip.txt('\nMontiel-Pflueger robust weak instrument test\n')
    ip.txt('-' * 46 + '\n')
    ip.txt(f'Effective F statistic:{Feff:>24.3f}\n')
    ip.txt(f'Confidence level alpha:{"5%":>23}\n')
    ip.txt('-' * 46 + '\n\n')
    ip.txt('-' * 46 + '\n')
    ip.txt('Critical Values           TSLS        LIML\n')
    ip.txt('-' * 46 + '\n')
    if cv:
        for tau, val in cv.items():
            ip.txt(f'% of Worst Case Bias\ntau={tau}%{val:>25.3f}{val:>12.3f}\n')
    else:
        ip.txt('(critical values for more than one instrument not computed in web emulator)\n')
    ip.txt('-' * 46 + '\n')
    ip.set_r(scalars={'F_eff': Feff, 'c_TSLS_10': cv[10] if cv else np.nan})


# ================================================================ test / testparm / lincom
def _parse_lincomb(ip, s, names):
    """Parse 'a + b - 2*c' into a coefficient vector R."""
    s = s.replace(' ', '')
    terms = re.findall(r'([+-]?)([^+-]+)', s)
    R = np.zeros(len(names))
    for sign, t in terms:
        coef = 1.0
        if '*' in t:
            a, bnm = t.split('*', 1)
            try:
                coef = float(a)
                t = bnm
            except ValueError:
                coef = float(bnm)
                t = a
        t = t.strip()
        t = re.sub(r'^_(?:b|coef)\[(.*)\]$', r'\1', t)
        if re.match(r'^[\d.]+$', t) and ip.match_coef(t) is None:
            raise StataError('constants are not allowed here; use nlcom', 198)
        key = ip.match_coef(t)
        if key is None:
            raise StataError(f'{t} not found', 111)
        R[names.index(key)] += (-coef if sign == '-' else coef)
    return R


@command('test')
def cmd_test(ip, cmd, rest, by):
    est = ip.est
    if est is None:
        raise StataError('last estimates not found', 301)
    names = est['names']
    s = rest.strip()
    k_ = find_top(s, ',')
    topt = Options(s[k_ + 1:]) if k_ >= 0 else Options('')
    s = s[:k_].strip() if k_ >= 0 else s
    m_ = re.match(r'^\[(\w+)\]$', s)
    if m_:
        s = ' '.join(n for i, n in enumerate(names) if n.startswith(m_.group(1) + ':') and not n.endswith(':_cons') and est['V'][i, i] > 0)
    m_ = re.match(r'^\[(\w+)\s*=\s*(\w+)\]\s*:?\s*(.*)$', s)
    if m_:
        c1 = [n.split(':', 1)[1] for i, n in enumerate(names) if n.startswith(m_.group(1) + ':') and est['V'][i, i] > 0]
        want = m_.group(3).split() or [c for c in c1 if c != '_cons']
        s = ' '.join(f'({m_.group(1)}:{c}={m_.group(2)}:{c})' for c in want if f'{m_.group(2)}:{c}' in names)
    rows = []
    rhs = []
    labels = []
    if '(' in s and s.startswith('('):
        eqs = re.findall(r'\(([^()]*)\)', s)
    elif '=' in s:
        eqs = [s]
    else:
        eqs = None
    if eqs:
        for eq in eqs:
            if '=' in eq:
                l, r = eq.split('=', 1)
                R = _parse_lincomb(ip, l, names)
                try:
                    q = float(r)
                except ValueError:
                    R -= _parse_lincomb(ip, r, names)
                    q = 0.0
            else:
                R = _parse_lincomb(ip, eq, names)
                q = 0.0
            rows.append(R)
            rhs.append(q)
            labels.append(eq.strip() if '=' in eq else f'{eq.strip()} = 0')
    else:
        toks = split_top(s)
        for t in toks:
            key = ip.match_coef(t)
            if key is None:
                raise StataError(f'{t} not found', 111)
            R = np.zeros(len(names))
            R[names.index(key)] = 1
            rows.append(R)
            rhs.append(0.0)
            labels.append(f'{key} = 0')
    if topt.has('accumulate', 1):
        prev = getattr(ip, 'test_last', None)
        if prev:
            rows, rhs, labels = prev[0] + rows, prev[1] + rhs, prev[2] + labels
    ip.test_last = (rows, rhs, labels)
    _wald_report(ip, est, rows, rhs, labels)


def _wald_report(ip, est, rows, rhs, labels):
    R = np.array(rows)
    q = np.array(rhs)
    b, V = est['b'], est['V']
    diff = R @ b - q
    RVR = R @ V @ R.T
    rank = np.linalg.matrix_rank(RVR)
    W = float(diff @ np.linalg.pinv(RVR) @ diff)
    ip.txt('\n')
    for i, l in enumerate(labels, 1):
        l = re.sub(r'\s*([-+=])\s*', r' \1 ', l).replace('  ', ' ')
        ip.txt(f' ({i:>2})  {l.strip()}\n')
    df_r = est.get('df_r')
    if est.get('stat') == 't' and df_r is not None:
        F = W / rank if rank else np.nan
        pv = sps.f.sf(F, rank, df_r)
        ip.txt(f'\n       F({rank:>3},{df_r:>6}) = ')
        ip.res(f'{F:>8.2f}\n')
        ip.txt('            Prob > F = ')
        ip.res(f'{pv:>9.4f}\n')
        ip.set_r(scalars={'F': F, 'p': pv, 'df': rank, 'df_r': df_r, 'drop': 0})
    else:
        pv = sps.chi2.sf(W, rank)
        ip.txt(f'\n           chi2({rank:>3}) = ')
        ip.res(f'{W:>8.2f}\n')
        ip.txt('         Prob > chi2 = ')
        ip.res(f'{pv:>9.4f}\n')
        ip.set_r(scalars={'chi2': W, 'p': pv, 'df': rank, 'drop': 0})


@command('testparm')
def cmd_testparm(ip, cmd, rest, by):
    est = ip.est
    names = est['names']
    info = est.get('colinfo')
    toks = split_top(rest.split(',')[0])
    terms = parse_terms(toks)
    d = ip.data
    want = set()
    for t in terms:
        key = '#'.join(sorted(d.resolve(c.var) for c in t))
        want.add(key)
    rows, labels = [], []
    for j, nm in enumerate(names):
        if nm == '_cons':
            continue
        ci = info[j] if info else None
        if ci is not None and (ci.base or ci.omitted):
            continue
        parts = nm.split('#')
        vs = '#'.join(sorted(re.sub(r'^.*\.', '', p_) for p_ in parts))
        if vs in want:
            R = np.zeros(len(names))
            R[j] = 1
            rows.append(R)
            labels.append(f'{nm} = 0')
    if not rows:
        raise StataError('no such variables', 111)
    _wald_report(ip, est, rows, [0.0] * len(rows), labels)


@command('lincom')
def cmd_lincom(ip, cmd, rest, by):
    est = ip.est
    s = rest.split(',')[0]
    R = _parse_lincomb(ip, s, est['names'])
    val = float(R @ est['b'])
    se = math.sqrt(float(R @ est['V'] @ R))
    e2 = {'names': ['(1)'], 'b': np.array([val]), 'V': np.array([[se * se]]), 'colinfo': None,
          'df_r': est.get('df_r'), 'depvar': est.get('depvar', '')}
    ip.txt(f'\n ( 1)  {s.strip()} = 0\n\n')
    o = parse_command(rest).opts
    ef = next((h for k, h in (('eform', 'exp(b)'), ('or', 'Odds ratio'), ('irr', 'IRR'), ('hr', 'Haz. ratio'), ('rrr', 'RRR')) if o.has(k)), None)
    from .models import _eform_head
    coef_table(ip, e2, est.get('stat', 't'), eform=bool(ef), colhead=_eform_head(ef, None) if ef else None)
    dfr = est.get('df_r') if est.get('stat', 't') == 't' else None
    crit = sps.t.ppf(0.5 + ip.level / 200, dfr) if dfr else sps.norm.ppf(0.5 + ip.level / 200)
    tt = val / se if se > 0 else np.nan
    ip.set_r(scalars={'estimate': val, 'se': se, 't' if dfr else 'z': tt, 'p': 2 * (sps.t.sf(abs(tt), dfr) if dfr else sps.norm.sf(abs(tt))),
                      'lb': val - crit * se, 'ub': val + crit * se, 'df': dfr if dfr else np.nan})


# ================================================================ hausman
@command('hausman')
def cmd_hausman(ip, cmd, rest, by):
    p = parse_command(rest)
    names = p.body.split()
    e1 = ip.stored.get(names[0]) if names[0] != '.' else ip.est
    e2 = ip.stored.get(names[1]) if names[1] != '.' else ip.est
    if e1 is None or e2 is None:
        raise StataError('estimation results not found', 111)
    common = [n for n in e1['names'] if n in e2['names'] and n != '_cons']
    idx1, idx2 = [], []
    for nmm in common:
        i1, i2 = e1['names'].index(nmm), e2['names'].index(nmm)
        if e1['V'][i1, i1] > 0 and e2['V'][i2, i2] > 0:
            idx1.append(i1)
            idx2.append(i2)
    b1 = e1['b'][idx1]
    b2 = e2['b'][idx2]
    Vd = e1['V'][np.ix_(idx1, idx1)] - e2['V'][np.ix_(idx2, idx2)]
    diff = b1 - b2
    chi2 = float(diff @ np.linalg.pinv(Vd) @ diff)
    df = np.linalg.matrix_rank(Vd)
    pv = sps.chi2.sf(chi2, df) if chi2 >= 0 else np.nan
    ip.txt(f'\n{"---- Coefficients ----":>35}\n')
    ip.txt(f'{"":>12} |{"(b)":>11}{"(B)":>13}{"(b-B)":>16}{"sqrt(diag(V_b-V_B))":>22}\n')
    ip.txt(f'{"":>12} |{names[0][:10]:>11}{names[1][:10]:>13}{"Difference":>16}{"Std. err.":>17}\n')
    ip.txt('-' * 13 + '+' + '-' * 64 + '\n')
    sd = np.sqrt(np.maximum(np.diag(Vd), 0))
    for k, j in enumerate(idx1):
        ip.txt(f'{abbrev(e1["names"][j]):>12} |')
        ip.res(f'{g_fmt(b1[k], 9):>11}{g_fmt(b2[k], 9):>13}{g_fmt(diff[k], 9):>16}{g_fmt(sd[k], 9) if sd[k] > 0 else ".":>17}\n')
    ip.txt('-' * 78 + '\n')
    ip.txt(f'{"b = Consistent under H0 and Ha; obtained from " + e1.get("cmd", "") + ".":>78}\n')
    ip.txt(f'{"B = Inconsistent under Ha, efficient under H0; obtained from " + e2.get("cmd", "") + ".":>78}\n\n')
    ip.txt('Test of H0: Difference in coefficients not systematic\n\n')
    ip.txt(f"    chi2({df}) = (b-B)'[(V_b-V_B)^(-1)](b-B)\n")
    ip.txt('            = ')
    ip.res(f'{chi2:8.2f}\n')
    if chi2 < 0:
        ip.txt('\nWarning: chi2 < 0 ==> model fitted on these data\n         fails to meet the asymptotic assumptions\n         of the Hausman test; see suest for a\n         generalized test.\n')
    else:
        ip.txt('Prob > chi2 = ')
        ip.res(f'{pv:8.4f}\n')
        if np.any(np.linalg.eigvalsh((Vd + Vd.T) / 2) < -1e-12):
            ip.txt('(V_b-V_B is not positive definite)\n')
    ip.set_r(scalars={'chi2': chi2, 'df': df, 'p': pv})


# ================================================================ estat
ESTAT_EXT = []   # (min abbreviation, full name, fn(ip, p)) registered by other modules


@command('estat')
def cmd_estat(ip, cmd, rest, by):
    est = ip.est
    if est is None:
        raise StataError('last estimates not found', 301)
    p = parse_command(rest)
    parts = p.body.split()
    sub = parts[0] if parts else ''
    c = est.get('cmd')
    if c in ('ivregress',) and sub.startswith('first'):
        return estat_firststage(ip)
    if c in ('ivregress',) and sub.startswith('endog'):
        return estat_endogenous(ip)
    if c in ('ivregress',) and sub.startswith('overid'):
        return _estat_overid(ip)
    if sub.startswith('hett'):
        return _estat_hettest(ip)
    if sub.startswith('ovt'):
        return _estat_ovtest(ip)
    if sub.startswith('vif'):
        return cmd_vif(ip, 'vif', '', None)
    if sub == 'ic':
        ll = est['scalars'].get('ll', np.nan)
        k = len([j for j in range(len(est['names'])) if est['V'][j, j] > 0])
        n = est['scalars']['N']
        ip.txt('\nAkaike\'s information criterion and Bayesian information criterion\n\n')
        ip.txt('-----------------------------------------------------------------------------\n')
        ip.txt('       Model |          N   ll(null)  ll(model)      df        AIC        BIC\n')
        ip.txt('-------------+---------------------------------------------------------------\n')
        ip.txt(f'{".":>12} |')
        ip.res(f'{comma_int(n):>11}{g_fmt(est['scalars'].get('ll_0', np.nan), 9):>11}{g_fmt(ll, 9):>11}{k:>8}{g_fmt(-2 * ll + 2 * k, 9):>11}{g_fmt(-2 * ll + k * math.log(n), 9):>11}\n')
        ip.txt('-----------------------------------------------------------------------------\n')
        return
    if sub.startswith('sum'):
        return _estat_summarize(ip, est)
    hook = est.get('estat')
    if hook:
        try:
            return hook(ip, sub, p)
        except StataError as e:
            if e.rc != 321:
                raise
    for ab, full, fn in ESTAT_EXT:
        if len(sub) >= len(ab) and full.startswith(sub):
            return fn(ip, p)
    raise StataError(f'estat {sub} not valid after {c}', 321)


def _estat_overid(ip):
    est = ip.est
    iv = est['iv']
    X = np.column_stack([iv.Y2, iv.X1])
    Zf = np.column_stack([iv.Z, iv.X1])
    b, e, _, _ = tsls(iv.y, X, Zf)
    L1, ke = iv.Z.shape[1], iv.Y2.shape[1]
    if L1 <= ke:
        ip.txt('\n  Tests of overidentifying restrictions:\n  (model is exactly identified)\n')
        return
    n = iv.n
    df = L1 - ke
    if getattr(iv, 'vce', 'ols') in ('robust', 'cluster'):
        # Wooldridge (1995) robust score test: regress df of the excluded instruments on the
        # exogenous regressors and the fitted endogenous regressors, interact with 2SLS residuals
        Yhat = Zf @ np.linalg.lstsq(Zf, iv.Y2, rcond=None)[0]
        Rq = _partial(iv.Z[:, :df], np.column_stack([iv.X1, Yhat]))
        U = Rq * e[:, None]
        if iv.vce == 'cluster' and getattr(iv, 'cluster', None) is not None:
            Gs = int(iv.cluster.max()) + 1
            Sg = np.zeros((Gs, U.shape[1]))
            np.add.at(Sg, iv.cluster, U)
            U = Sg
        ones = np.ones(U.shape[0])
        cf = np.linalg.lstsq(U, ones, rcond=None)[0]
        S = U.shape[0] - float(np.sum((ones - U @ cf) ** 2))
        ip.txt('\n  Test of overidentifying restrictions:\n\n  Score chi2(' + str(df) + ')                 =  ')
        ip.res(f'{S:.5g}')
        ip.txt('  (p = ')
        ip.res(f'{sps.chi2.sf(S, df):.4f}')
        ip.txt(')\n')
        ip.set_r(scalars={'score': S, 'p_score': sps.chi2.sf(S, df), 'df': df})
        return
    Pe = Zf @ np.linalg.lstsq(Zf, e, rcond=None)[0]
    S = n * float(e @ Pe) / float(e @ e)
    B = S * (n - Zf.shape[1]) / (n - S)
    ip.txt('\n  Tests of overidentifying restrictions:\n\n  Sargan (score) chi2(' + str(df) + ') = ')
    ip.res(f'{S:.5g}')
    ip.txt('  (p = ')
    ip.res(f'{sps.chi2.sf(S, df):.4f}')
    ip.txt(')\n  Basmann chi2(' + str(df) + ')        = ')
    ip.res(f'{B:.5g}')
    ip.txt('  (p = ')
    ip.res(f'{sps.chi2.sf(B, df):.4f}')
    ip.txt(')\n')
    ip.set_r(scalars={'sargan': S, 'p_sargan': sps.chi2.sf(S, df), 'basmann': B, 'p_basmann': sps.chi2.sf(B, df), 'df': df})


def _estat_summarize(ip, est):
    d = ip.data
    m = est['sample']
    vars_ = [est['depvar']]
    for nm in est['names']:
        if nm != '_cons' and '#' not in nm and '.' not in nm and nm in d.cols:
            vars_.append(nm)
    ip.txt('\n  Estimation sample ' + est.get('cmd', '') + f'{"Number of obs = ":>40}')
    ip.res(f'{comma_int(int(m.sum()))}\n\n')
    ip.txt('  -------------------------------------------------------------\n')
    ip.txt('      Variable |         Mean      Std. dev.         Min          Max\n')
    ip.txt('  -------------+-----------------------------------------------\n')
    for v in vars_:
        x = d.cols[v][m]
        x = x[~np.isnan(x)]
        ip.txt(f'  {abbrev(v):>12} |')
        ip.res(f'{g_fmt(x.mean(), 9):>13}{g_fmt(x.std(ddof=1), 9):>15}{g_fmt(x.min(), 9):>12}{g_fmt(x.max(), 9):>13}\n')
    ip.txt('  -------------------------------------------------------------\n')


def _estat_hettest(ip):
    est = ip.est
    f = est.get('fit')
    if f is None:
        raise StataError('estat hettest only after regress', 321)
    e = f.e
    n = len(e)
    yhat = f.y - e
    s2 = float(e @ e) / n
    z = e ** 2 / s2
    Xz = np.column_stack([yhat, np.ones(n)])
    bz = np.linalg.lstsq(Xz, z, rcond=None)[0]
    fit_ = Xz @ bz
    ess = float(np.sum((fit_ - z.mean()) ** 2))
    chi2 = ess / 2
    pv = sps.chi2.sf(chi2, 1)
    ip.txt('\nBreusch–Pagan/Cook–Weisberg test for heteroskedasticity \nAssumption: Normal error terms\n')
    ip.txt(f'Variable: Fitted values of {est["depvar"]}\n\nH0: Constant variance\n\n')
    ip.txt('    chi2(1) = ')
    ip.res(f'{chi2:7.2f}\n')
    ip.txt('Prob > chi2 = ')
    ip.res(f'{pv:7.4f}\n')
    ip.set_r(scalars={'chi2': chi2, 'df': 1, 'p': pv})


def _estat_ovtest(ip):
    est = ip.est
    f = est.get('fit')
    e = f.e
    yhat = f.y - e
    Xa = f.Xfull[:, f.active]
    s = (yhat - yhat.mean()) / yhat.std()
    Xu = np.column_stack([Xa, s ** 2, s ** 3, s ** 4])
    bu = np.linalg.lstsq(Xu, f.y, rcond=None)[0]
    ssr_u = float(np.sum((f.y - Xu @ bu) ** 2))
    ssr_r = float(e @ e)
    n = len(e)
    df2 = n - np.linalg.matrix_rank(Xu)
    F = ((ssr_r - ssr_u) / 3) / (ssr_u / df2)
    pv = sps.f.sf(F, 3, df2)
    ip.txt(f'\nRamsey RESET test for omitted variables\nOmitted: Powers of fitted values of {est["depvar"]}\n\n')
    ip.txt('H0: Model has no omitted variables\n\n')
    ip.txt(f'F(3, {df2}) = ')
    ip.res(f'{F:6.2f}\n')
    ip.txt('   Prob > F = ')
    ip.res(f'{pv:6.4f}\n')
    ip.set_r(scalars={'F': F, 'df': 3, 'df_r': df2, 'p': pv})


@command('vif')
def cmd_vif(ip, cmd, rest, by):
    est = ip.est
    f = est.get('fit')
    if f is None:
        raise StataError('vif only after regress', 321)
    act = [j for j in f.active if f.info[j].kind != 'cons']
    X = f.Xfull[:, act]
    rows = []
    for k, j in enumerate(act):
        others = np.column_stack([np.delete(X, k, axis=1), np.ones(X.shape[0])])
        b_ = np.linalg.lstsq(others, X[:, k], rcond=None)[0]
        r = X[:, k] - others @ b_
        r2 = 1 - float(r @ r) / float(np.sum((X[:, k] - X[:, k].mean()) ** 2))
        v = 1 / (1 - r2)
        rows.append((f.names[j], v))
    rows.sort(key=lambda t: -t[1])
    ip.txt('\n    Variable |       VIF       1/VIF  \n-------------+----------------------\n')
    for nm, v in rows:
        ip.txt(f'{abbrev(nm):>12} |')
        ip.res(f'{v:>10.2f}{1 / v:>12.6f}\n')
    ip.txt('-------------+----------------------\n')
    ip.txt(f'{"Mean VIF":>12} |')
    ip.res(f'{np.mean([v for _, v in rows]):>10.2f}\n')


# ================================================================ margins
