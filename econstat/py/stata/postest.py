"""After estimation: predict, margins, marginsplot, nlcom, testnl, lrtest, suest, contrast, pwcompare, linktest, estat, diagnostic plots."""
import itertools
import math
import re

import numpy as np
from scipy import stats as sps

from . import expr as E
from .design import coef_table, right_lines, _split_name
from .errors import StataError
from .estim import (_predict_linear, ESTAT_EXT, sandwich, cluster_ids, cluster_mask, parse_vce, wald_test, depvar_values)
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .interp import command, alias, canon_coef
from .mlcore import get_mdl, design_rows, etas_at, find_resp, mdl_predict
from .syntax import parse_command, split_top, find_top, parse_numlist, unquote, Options

alias('predict', 'pred', 'predi', 'predic')
alias('margins', 'margin')


def _miss_note(ip, d, name):
    nm = int(np.isnan(d.cols[name]).sum())
    if nm:
        ip.txt(f'({comma_int(nm)} missing value{"s" if nm != 1 else ""} generated)\n')


# ================================================================ predict
def ols_influence(est):
    """Leverage and the pieces of the influence statistics after regress."""
    f = est.get('fit')
    if f is None or not hasattr(f, 'Xfull'):
        raise StataError('this statistic is available only after regress', 321)
    X = f.Xfull[:, f.active]
    w = f.wn
    XtXi = np.linalg.pinv(X.T @ (X * w[:, None]))
    h = np.einsum('ij,jk,ik->i', X, XtXi, X) * w
    e = f.e * np.sqrt(w)
    s = math.sqrt(f.s2)
    n, k = f.N, f.k
    with np.errstate(all='ignore'):
        rsta = e / (s * np.sqrt(1 - h))
        s_i = np.sqrt((s * s * (n - k) - e * e / (1 - h)) / (n - k - 1))
        rstu = e / (s_i * np.sqrt(1 - h))
    return f, X, XtXi, h, rsta, rstu, s_i, k


@command('predict')
def cmd_predict(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    est = ip.est
    if est is None:
        raise StataError('last estimates not found', 301)
    toks = p.body.split()
    typ = None
    if toks and toks[0] in ('double', 'float', 'byte', 'int', 'long'):
        typ = toks.pop(0)
    if not toks:
        raise StataError('newvarname required', 100)
    if est.get('predict_multi') and not any(p.opts.has(o) for o in ('stdp',)):
        return est['predict_multi'](ip, p, typ, toks)
    items = [(n, a) for n, a in p.opts.items if n not in ('nolabel',)]
    kind = next((n for n, _ in items if n not in ('nooffset', 'equation', 'eq', 'outcome')), None)
    arg = next((a for _, a in items if a is not None), None)
    if kind is None and any(n == 'outcome' for n, _ in items):
        kind = 'outcome'
    name = toks[0]
    mask = ip.mark(p)
    lab = None
    if len(toks) > 1 or name.endswith('*'):
        if kind and 'scores'.startswith(kind) and est.get('scores') or (kind and kind.startswith('sc')):
            return _pred_scores(ip, est, toks, mask)
        raise StataError('too many variables specified', 103)
    full = {'rsta': 'rstandard', 'rstu': 'rstudent', 'cook': 'cooksd', 'lev': 'leverage', 'hat': 'leverage', 'dfit': 'dfits', 'welsch': 'welsch',
            'covr': 'covratio', 'dfb': 'dfbeta'}
    k2 = next((v for a, v in full.items() if kind and kind.startswith(a) and v.startswith(kind if kind != 'hat' else 'lev')), None)
    if k2 or (kind in ('stdr', 'stdf') and est.get('fit') is not None):
        vals = _influence_var(ip, est, k2 or kind, arg)
        lab = {'rstandard': 'Standardized residuals', 'rstudent': 'Studentized residuals', 'cooksd': "Cook's D", 'leverage': 'Leverage', 'dfits': 'DFITS',
               'welsch': 'Welsch distance', 'covratio': 'Covratio', 'dfbeta': f'Dfbeta {arg}', 'stdr': 'S.E. of the residual', 'stdf': 'S.E. of the forecast'}[k2 or kind]
    elif kind == 'stdp':
        M = get_mdl(est)
        if M is None:
            raise StataError('stdp not available after this command', 198)
        qn = 0
        X, _, st, en = design_rows(ip, est, M, None, np.arange(d.n))[qn]
        V = est['V'][st:en, st:en]
        with np.errstate(all='ignore'):
            vals = np.sqrt(np.einsum('ij,jk,ik->i', X, V, X))
        lab = 'S.E. of the prediction'
    elif kind and 'scores'.startswith(kind) and len(kind) >= 2:
        return _pred_scores(ip, est, toks, mask)
    elif est.get('mdl') is not None:
        r = find_resp(est['mdl'], [(kind, arg)] if kind else [])
        if r is None:
            raise StataError(f'predict option {kind} not supported after {est.get("cmd")}', 198)
        vals = mdl_predict(ip, est, kind, arg)
        lab = r[2]
    else:
        fn = est.get('predict')
        M = get_mdl(est) if kind and arg is not None else None
        if M is not None and find_resp(M, [(kind, arg)]):
            est2 = {**est, 'mdl': M}
            vals = mdl_predict(ip, est2, kind, arg)
            lab = find_resp(M, [(kind, arg)])[2]
        elif fn is None:
            raise StataError('predict not available after ' + str(est.get('cmd', '')), 198)
        else:
            vals = fn(ip, kind, None)
    vals = np.where(mask, vals, np.nan)
    d.add_var(name, vals, typ or 'float')
    if lab is None:
        if kind in (None, 'xb'):
            lab = 'Fitted values' if est.get('cmd') in ('regress',) else 'Linear prediction'
        elif kind.startswith('r'):
            lab = 'Residuals'
        elif kind == 'pr':
            lab = f'Pr({est.get("depvar", "")})'
        else:
            lab = kind
    d.varlab[name] = lab
    _miss_note(ip, d, name)


def _pred_scores(ip, est, toks, mask):
    if not est.get('llf'):
        raise StataError('scores are not available after this command', 198)
    from .mlcore import _deriv
    llf, et = est['llf']
    G = _deriv(llf, et, [1.0] * len(et), need_h=False)[1]
    names = [toks[0][:-1] + str(i + 1) for i in range(len(G))] if toks[0].endswith('*') else toks
    if len(names) not in (1, len(G)):
        raise StataError(f'{len(G)} new variables required', 102)
    for nm, g in zip(names, G):
        v = np.full(ip.data.n, np.nan)
        v[est['sample']] = g
        ip.data.add_var(nm, np.where(mask, v, np.nan), 'double', label='equation-level score')


def _influence_var(ip, est, kind, arg):
    f, X, XtXi, h, rsta, rstu, s_i, k = ols_influence(est)
    out = np.full(ip.data.n, np.nan)
    s = math.sqrt(f.s2)
    with np.errstate(all='ignore'):
        if kind == 'dfbeta':
            j0 = ip.match_coef(arg or '')
            if j0 is None:
                raise StataError(f'{arg} not found', 111)
            j = f.active.index(est['names'].index(j0))
            v = _dfbeta(f, X, XtXi, h, s_i, j)
        else:
            v = {'rstandard': rsta, 'rstudent': rstu, 'leverage': h, 'cooksd': rsta ** 2 / k * h / (1 - h), 'dfits': rstu * np.sqrt(h / (1 - h)),
                 'welsch': rstu * np.sqrt(h / (1 - h)) * np.sqrt((f.N - 1) / (1 - h)),
                 'covratio': 1 / ((1 - h) * ((f.N - k - 1 + rstu ** 2) / (f.N - k)) ** k),
                 'stdr': s * np.sqrt(1 - h), 'stdf': s * np.sqrt(1 + h)}[kind]
    out[est['sample']] = v
    return out


def _dfbeta(f, X, XtXi, h, s_i, j):
    c = (X * f.wn[:, None]) @ XtXi[:, j]
    return c * f.e / (1 - h) / (s_i * math.sqrt(XtXi[j, j]))


@command('dfbeta')
def cmd_dfbeta(ip, cmd, rest, by):
    f, X, XtXi, h, _, _, s_i, k = ols_influence(ip.est)
    n0 = 1
    while f'_dfbeta_{n0}' in ip.data.cols:
        n0 += 1
    ip.txt('\n')
    for j, a in enumerate(f.active):
        if f.info[a].kind == 'cons':
            continue
        nm = f'_dfbeta_{n0}'
        n0 += 1
        v = np.full(ip.data.n, np.nan)
        v[ip.est['sample']] = _dfbeta(f, X, XtXi, h, s_i, j)
        ip.data.add_var(nm, v, 'float', label=f'Dfbeta {f.names[a]}')
        ip.txt(f'Generating DFBETA variable {nm} for {f.names[a]} ...\n')


# ================================================================ margins
def _parse_at(ip, d, spec, sample, w):
    """One at() option -> list of dicts var -> value (or ('stat') resolved to a number); plus the atmeans flag."""
    s = re.sub(r'\s*=\s*', '=', spec.strip())
    items, means, stat = [], False, None
    for tok in split_top(s):
        m = re.match(r'^\((\w+)\)$', tok)
        if m:
            stat = m.group(1)
            continue
        if '=' in tok:
            v, val = tok.split('=', 1)
            stat = None
            val = val.strip()
            if val.startswith('generate(') or val.startswith('gen('):
                ex = val[val.index('(') + 1:-1]
                arr = np.asarray(E.eval_expr(ex, E.Ctx(ip, d)), float) * np.ones(d.n)
                items.append((d.resolve(re.sub(r'^[ic]\.', '', v)), [arr]))
                continue
            vals = parse_numlist(val[1:-1] if val.startswith('(') else val)
            items.append((d.resolve(re.sub(r'^[ic]\.', '', v)), vals))
            continue
        if stat is None:
            raise StataError(f'invalid at() specification: {tok}', 198)
        if tok in ('_all', '_continuous', '_factor'):
            if stat in ('mean', 'asobserved'):
                means = stat == 'mean'
                continue
        for v in d.expand_varlist([tok.replace('c.', '').replace('i.', '')]):
            x = d.cols[v][sample]
            if stat == 'mean':
                val = float(np.average(x, weights=w))
            elif stat in ('median', 'p50') or re.match(r'^p\d+$', stat):
                from .cmds_data import _stata_pctile
                val = float(_stata_pctile(x, 50 if stat == 'median' else float(stat[1:])))
            elif stat in ('min', 'max'):
                val = float(getattr(np, stat)(x))
            elif stat == 'zero':
                val = 0.0
            else:
                raise StataError(f'at() statistic {stat} not supported', 198)
            items.append((v, [val]))
    combos = []
    names = [v for v, _ in items]
    for c in itertools.product(*[vals for _, vals in items]):
        combos.append(dict(zip(names, c)))
    return combos or [{}], means


class _Marg:
    """Evaluates average predictions for a list of scenarios, as a function of the parameters."""

    def __init__(self, ip, est, opts, sample, w, means):
        self.ip, self.est, self.sample, self.w, self.means = ip, est, sample, w, means
        self.rows = np.flatnonzero(sample)
        self.wr = w
        self.M = get_mdl(est)
        if self.M is None:
            raise StataError('margins not available after this command', 321)
        po = Options(opts.get('predict') or '') if opts.has('predict') else None
        r = find_resp(self.M, po.items if po else [])
        if r is None:
            raise StataError(f'predict({opts.get("predict")}) not available after {est.get("cmd")}', 198)
        self.f, self.arg, self.lab, self.kind = r
        self.cache = {}
        self.mcache = {}

    def _mean(self, var, ts, fixed):
        if var in fixed and ts is None:
            v = fixed[var]
            return float(np.average(v[self.rows], weights=self.wr)) if isinstance(v, np.ndarray) else float(v)
        k = (var, ts)
        if k not in self.mcache:
            if ts:
                from .tsops import apply
                x = apply(self.ip, self.ip.data, ts, var)[self.rows]
            else:
                x = self.ip.data.cols[var][self.rows]
            self.mcache[k] = float(np.average(x, weights=self.wr))
        return self.mcache[k]

    def _share(self, var, lev, fixed):
        if var in fixed:
            v = fixed[var]
            return float(np.average(v[self.rows] == lev, weights=self.wr)) if isinstance(v, np.ndarray) else float(v == lev)
        return float(np.average(self.ip.data.cols[var][self.rows] == lev, weights=self.wr))

    def designs(self, ov, rows=None):
        key = tuple(sorted((k, id(v) if isinstance(v, np.ndarray) else float(v)) for k, v in ov.items())) + (id(rows) if rows is not None else 0,)
        if key in self.cache:
            return self.cache[key]
        if self.means:
            out = []
            for toks, cons, off, st, en, short, lv in self.M.eqs:
                x = np.zeros((1, en - st))
                for j, nm in enumerate(short):
                    v = 1.0
                    if nm != '_cons':
                        for part in nm.split('#'):
                            part = re.sub(r'^c?o\.', '', part)
                            m = re.match(r'^(\d+(?:\.\d+)?)[bno]*\.(\w+)$', part)
                            if m:
                                v *= self._share(m.group(2), float(m.group(1)), ov)
                                continue
                            part = re.sub(r'^c\.', '', part)
                            m = re.match(r'^((?:[LDFS]\d*)+)\.(\w+)$', part)
                            v *= self._mean(m.group(2), m.group(1), ov) if m else self._mean(part, None, ov)
                    x[0, j] = v
                o = 0.0 if off is None else float(np.average(off[self.rows], weights=self.wr))
                out.append((x, o, st, en))
            r = (out, None)
        else:
            rr = self.rows if rows is None else rows
            n = self.ip.data.n
            full = {k: (v if isinstance(v, np.ndarray) else np.full(n, float(v))) for k, v in ov.items()}
            r = (design_rows(self.ip, self.est, self.M, full or None, rr), rr)
        if len(self.cache) < 400:
            self.cache[key] = r
        return r

    def mean(self, theta, ov, wsel=None):
        DR, _ = self.designs(ov)
        with np.errstate(all='ignore'):
            v = np.asarray(self.f(etas_at(self.M, DR, theta), self.M.ctx, self.arg), float)
        if self.means:
            return float(v[0])
        w = self.wr if wsel is None else self.wr * wsel
        ok = ~np.isnan(v)
        return float(np.sum(v[ok] * w[ok]) / np.sum(w[ok]))


def _weights(ip, est, sample):
    wt = est.get('macros', {}).get('wexp')
    if wt and est['macros'].get('wtype') != 'aweight':
        x = np.asarray(E.eval_expr(wt.lstrip('= '), E.Ctx(ip, ip.data)), float) * np.ones(ip.data.n)
        return x[sample]
    f = est.get('fit')
    if f is not None and hasattr(f, 'wn') and len(f.wn) == int(sample.sum()):
        return np.asarray(f.wn, float)
    return np.ones(int(sample.sum()))


@command('margins')
def cmd_margins(ip, cmd, rest, by):
    est = ip.est
    if est is None:
        raise StataError('last estimates not found', 301)
    p = parse_command(rest)
    d = ip.data
    if p.opts.has('expression'):
        raise StataError('option expression() is not supported by margins in EconStat; use nlcom', 198)
    sample = est['sample'].copy() if len(est['sample']) == d.n else None
    if sample is None:
        raise StataError('the estimation sample is no longer in memory', 322)
    base_n = sample.copy()
    if p.if_exp or p.in_range:
        sample &= ip.mark(p)
    if p.opts.has('noesample'):
        sample = ip.mark(p)
    w = _weights(ip, est, base_n)
    wf = np.zeros(d.n)
    wf[base_n] = w
    if p.opts.has('noesample'):
        wf[~base_n] = 1
    if not sample.any():
        raise StataError('no observations', 2000)
    means = p.opts.has('atmeans')
    ats = []
    for a in p.opts.all('at'):
        c, mm = _parse_at(ip, d, a, sample, wf[sample])
        means = means or mm
        ats += c
    has_at = bool(ats)
    ats = ats or [{}]
    mg = _Marg(ip, est, p.opts, sample, wf[sample], means)
    if 'mdl' in est and '#)' in mg.lab:
        mg.lab = mg.lab
    lv_all = est.get('levels') or {}
    if est.get('mdl') is not None:
        for q in est['mdl'].eqs:
            lv_all = {**(q[6] or {}), **lv_all}

    def levels(v):
        return lv_all.get(v) or sorted(np.unique(d.cols[v][sample & ~np.isnan(d.cols[v])]).tolist())
    # margin terms
    terms = []
    for t in split_top(p.body):
        if t == '_cons':
            continue
        for tt in ([t] if '##' not in t else [x for r in range(1, len(t.split('##')) + 1) for x in ['#'.join(c) for c in itertools.combinations(t.split('##'), r)]]):
            vs = [d.resolve(re.sub(r'^i\w*\.', '', x)) for x in tt.split('#')]
            for v in vs:
                if v not in lv_all and not any(v == x for x in lv_all):
                    raise StataError(f"factor '{v}' not found in list of covariates", 322)
            terms.append(vs)
    eff, evars = None, []
    for o in ('dydx', 'eyex', 'dyex', 'eydx'):
        if p.opts.has(o):
            eff = o
            toks = (p.opts.get(o) or '').split()
            allv = []
            for q in mg.M.eqs:
                from .syntax import parse_terms
                for t in parse_terms(q[0]):
                    for c in t:
                        if c.tsop:
                            continue
                        v = d.resolve(c.var)
                        if (v, c.kind) not in allv:
                            allv.append((v, c.kind))
            for t in toks:
                if t in ('*', '_all', '_continuous', '_factor'):
                    evars += [x for x in allv if x not in evars and (t in ('*', '_all') or (x[1] == 'c') == (t == '_continuous'))]
                else:
                    v = d.resolve(re.sub(r'^(i\w*|c)\.', '', t)) if '*' not in t else None
                    for vv in ([v] if v else d.expand_varlist([t])):
                        kinds = [k for x, k in allv if x == vv]
                        if not kinds:
                            raise StataError(f"'{vv}' not found in list of covariates", 322)
                        evars.append((vv, 'i' if 'i' in kinds else 'c'))
    over = d.expand_varlist((p.opts.get('over') or '').split())
    groups = [(None, None)]
    if over:
        cols = [levels(v) for v in over]
        groups = []
        for c in itertools.product(*cols):
            sel = np.ones(d.n, dtype=bool)
            for v, l in zip(over, c):
                sel &= d.cols[v] == l
            if sel[sample].any():
                groups.append((c, sel[sample].astype(float)))
    # list of quantities: (labels dict, function(theta))
    Q = []
    cells = [(None, None)]
    if terms:
        cells = [(vs, c) for vs in terms for c in itertools.product(*[levels(v) for v in vs])]

    def effect(v, kind, ov, wsel):
        if kind == 'c':
            x0 = d.cols[v]
            h = 1e-4 * (float(np.nanstd(x0[sample])) + 1e-8)
            cur = ov.get(v)
            if means:
                m0 = mg._mean(v, None, ov)
                o1, o2 = {**ov, v: m0 + h}, {**ov, v: m0 - h}
            elif cur is None or isinstance(cur, np.ndarray):
                b0 = x0 if cur is None else cur
                o1, o2 = {**ov, v: b0 + h}, {**ov, v: b0 - h}
            else:
                o1, o2 = {**ov, v: cur + h}, {**ov, v: cur - h}
            keep = (o1, o2)
            if eff == 'dydx':
                return lambda th: (mg.mean(th, keep[0], wsel) - mg.mean(th, keep[1], wsel)) / (2 * h)

            def obs(th):
                g = []
                for o in keep + (ov,):
                    DR, _ = mg.designs(o)
                    g.append(np.asarray(mg.f(etas_at(mg.M, DR, th), mg.M.ctx, mg.arg), float))
                dy = (g[0] - g[1]) / (2 * h)
                xv = np.array([mg._mean(v, None, ov)]) if means else (x0 if cur is None else np.full(d.n, cur) if not isinstance(cur, np.ndarray) else cur)[mg.rows]
                if eff in ('eyex', 'eydx'):
                    dy = dy / g[2]
                if eff in ('eyex', 'dyex'):
                    dy = dy * xv
                ww = np.ones(1) if means else (mg.wr if wsel is None else mg.wr * wsel)
                return float(np.sum(dy * ww) / np.sum(ww))
            return obs
        return None
    for ai, ov in enumerate(ats):
        for gl, gsel in groups:
            for vs, c in cells:
                o = dict(ov)
                if vs:
                    o.update({v: float(l) for v, l in zip(vs, c)})
                tag = {'at': ai, 'over': gl, 'term': vs, 'cell': c}
                if eff:
                    for v, k in evars:
                        if vs and v in vs:
                            continue
                        if k == 'c':
                            Q.append(({**tag, 'var': v, 'lev': None}, effect(v, 'c', o, gsel)))
                        else:
                            lv = levels(v)
                            b0 = _base_level(est, mg.M, v, lv)
                            for l in lv:
                                if l == b0:
                                    continue
                                o1, o0 = {**o, v: float(l)}, {**o, v: float(b0)}
                                Q.append(({**tag, 'var': v, 'lev': l},
                                          (lambda th, a=o1, b=o0, s=gsel: mg.mean(th, a, s) - mg.mean(th, b, s))))
                else:
                    Q.append((tag, (lambda th, a=o, s=gsel: mg.mean(th, a, s))))
    th0 = np.asarray(est['b'], float)
    V = np.asarray(est['V'], float)
    act = np.flatnonzero(np.diag(V) > 0)
    val = np.array([f(th0) for _, f in Q])
    J = np.zeros((len(Q), len(th0)))
    linear = mg.kind == 'xb' and eff in (None, 'dydx')
    for j in act:
        h = 1e-4 * max(abs(th0[j]), math.sqrt(V[j, j]))
        t1, t2 = th0.copy(), th0.copy()
        t1[j] += h
        t2[j] -= h
        up, dn = np.array([f(t1) for _, f in Q]), np.array([f(t2) for _, f in Q])
        J[:, j] = (up - dn) / (2 * h)
        if not linear:
            t1[j] += h
            t2[j] -= h
            u2, d2 = np.array([f(t1) for _, f in Q]), np.array([f(t2) for _, f in Q])
            J[:, j] = (4 * J[:, j] - (u2 - d2) / (4 * h)) / 3
    VM = J @ V @ J.T
    if (p.opts.get('vce') or '').startswith('uncond'):
        raise StataError('vce(unconditional) is not supported by margins in EconStat', 198)
    df = est.get('df_r') if est.get('stat') == 't' else None
    tags = [t for t, _ in Q]
    pw = p.opts.has('pwcompare') or cmd == 'pwcompare'
    if pw:
        return _pw_out(ip, d, tags, val, VM, df, est, mg, 'margins')
    _print_margins(ip, d, est, mg, tags, val, VM, df, eff, ats if has_at else [], over, terms, int(sample.sum()), means, evars)
    names = [_tagname(d, t, has_at, eff) for t in tags]
    se = np.sqrt(np.maximum(np.diag(VM), 0))
    crit = sps.t.ppf(0.5 + ip.level / 200, df) if df else sps.norm.ppf(0.5 + ip.level / 200)
    with np.errstate(all='ignore'):
        t_ = val / se
        pvl = 2 * (sps.t.sf(np.abs(t_), df) if df else sps.norm.sf(np.abs(t_)))
    tab = np.vstack([val, se, t_, pvl, val - crit * se, val + crit * se])
    ip.set_r(scalars={'N': int(sample.sum())}, macros={'cmd': 'margins', 'expression': mg.lab},
             matrices={'b': E.Matrix(val.reshape(1, -1), ['r1'], names), 'V': E.Matrix(VM, names, names),
                       'table': E.Matrix(tab, ['b', 'se', 't' if df else 'z', 'pvalue', 'll', 'ul'], names)})
    ip.margins_last = {'tags': tags, 'val': val, 'lo': val - crit * se, 'hi': val + crit * se, 'eff': eff, 'ats': ats if has_at else [],
                       'over': over, 'terms': terms, 'lab': mg.lab, 'level': ip.level}
    if p.opts.has('post'):
        from .lang import posted
        e2 = posted(names, val, VM, est['sample'], df_r=df, depvar='', N=int(sample.sum()), cmd='margins')
        ip.set_estimation(e2)


def _base_level(est, M, v, lv):
    for q in M.eqs:
        for nm in q[5]:
            m = re.match(rf'^(\d+(?:\.\d+)?)b\w*\.{re.escape(v)}$', nm)
            if m:
                return float(m.group(1))
    return lv[0]


def _tagname(d, t, has_at, eff):
    parts = []
    if has_at:
        parts.append(f'{t["at"] + 1}._at')
    if t['over'] is not None:
        parts += [num_to_macro(x) for x in t['over']]
    if t['term']:
        parts += [f'{num_to_macro(l)}.{v}' for v, l in zip(t['term'], t['cell'])]
    base = '#'.join(parts)
    if eff:
        v = t['var'] if t['lev'] is None else f'{num_to_macro(t["lev"])}.{t["var"]}'
        return v if not base else (f'{v}:{base}')
    return base or '_cons'


def _print_margins(ip, d, est, mg, tags, val, VM, df, eff, ats, over, terms, N, means, evars):
    se = np.sqrt(np.maximum(np.diag(VM), 0))
    head = {None: 'Adjusted predictions' if (means or (ats and not terms and not over)) else 'Predictive margins',
            'dydx': 'Conditional marginal effects' if means else 'Average marginal effects',
            'eyex': 'Average marginal effects', 'dyex': 'Average marginal effects', 'eydx': 'Average marginal effects'}[eff]
    ip.txt('\n')
    vt = est.get('macros', {}).get('vcetype') or {'poisson': 'OIM', 'regress': 'OLS'}.get(est.get('cmd'), 'OIM' if est.get('stat') == 'z' else 'OLS')
    if est.get('cmd') in ('logit', 'probit') and est.get('vce') in ('robust', 'cluster'):
        vt = 'Robust'
    right_lines(ip, [head], [('Number of obs', comma_int(N))])
    ip.txt(f'Model VCE: {vt}\n\n')
    ip.txt(f'Expression: {mg.lab}, predict({mg.kind if mg.kind != mg.M.default or mg.arg else ""}{"(" + str(mg.arg) + ")" if mg.arg else ""})\n')
    if eff:
        vs = [f'{num_to_macro(l)}.{v}' if l is not None else v for v, l in dict.fromkeys((t['var'], t['lev']) for t in tags)]
        ip.txt(f'{eff[0:2]}/{eff[2:]} wrt: {" ".join(vs)}\n')
    if over:
        ip.txt(f'Over:       {" ".join(over)}\n')
    if means and not ats:
        L = []
        for q in mg.M.eqs[:1]:
            from .syntax import parse_terms
            for c in dict.fromkeys((c.kind, d.resolve(c.var)) for t in parse_terms(q[0]) for c in t if not c.tsop):
                if c[0] == 'i':
                    x = d.cols[c[1]][mg.rows]
                    L += [(f'{num_to_macro(l)}.{c[1]}', float(np.average(x == l, weights=mg.wr))) for l in np.unique(x)]
                else:
                    L.append((c[1], float(mg._mean(c[1], None, {}))))
        wd = max([len(a) for a, _ in L] + [1])
        for i, (a, v) in enumerate(L):
            ip.txt(('At: ' if i == 0 else '    ') + f'{a:<{wd}} = {g_fmt(v, 9):>9} (mean)\n')
    if ats:
        for i, a in enumerate(ats, 1):
            ip.txt(f'{i}._at: ' + '\n        '.join(f'{v:<12} = {g_fmt(x, 9).strip() if not isinstance(x, np.ndarray) else "(expression)":>9}' for v, x in a.items()) + '\n')
    stat = 't' if df else 'z'
    ip.txt('\n' + '-' * 78 + '\n')
    ip.txt(f'{"":>12} |{"Delta-method":>24}\n' if eff or mg.kind != 'xb' or True else '')
    col = {None: 'Margin', 'dydx': 'dy/dx', 'eyex': 'ey/ex', 'dyex': 'dy/ex', 'eydx': 'ey/dx'}[eff]
    sl = '      t    P>|t|' if df else '      z    P>|z|'
    ip.txt(f'{"":>12} |{col:>11}   std. err.{sl}     [{ip.level:g}% conf. interval]\n')
    ip.txt('-' * 13 + '+' + '-' * 64 + '\n')
    crit = sps.t.ppf(0.5 + ip.level / 200, df) if df else sps.norm.ppf(0.5 + ip.level / 200)
    last_v, last_h = None, None
    first = True
    order = range(len(tags))
    if eff:
        order = sorted(order, key=lambda i: list(dict.fromkeys((t['var'], t['lev']) for t in tags)).index((tags[i]['var'], tags[i]['lev'])))
    simple = not ats and not over and not terms
    for i in order:
        t = tags[i]
        if eff and not (simple and t['lev'] is None):
            key = (t['var'], t['lev'] if not simple else None)
            if key != last_v:
                if not first:
                    ip.txt('-' * 13 + '+' + '-' * 64 + '\n' if not simple else f'{"":>12} |\n')
                lab = t['var'] if simple or t['lev'] is None else f'{num_to_macro(t["lev"])}.{t["var"]}'
                ip.txt(f'{abbrev(lab):<12} |\n' if not simple else f'{abbrev(lab):>12} |\n')
                last_v, last_h = key, None
        hdr = []
        if ats:
            hdr.append('_at')
        hdr += list(over) + list(t['term'] or [])
        if hdr and tuple(hdr) != last_h:
            if not first and not eff:
                ip.txt(f'{"":>12} |\n')
            for g in _split_name('#'.join(hdr)):
                ip.txt(f'{g:>12} |\n')
            last_h = tuple(hdr)
        first = False
        lv = []
        if ats:
            lv.append(str(t['at'] + 1))
        if t['over'] is not None:
            lv += [d.value_text(v, l) or num_to_macro(l) for v, l in zip(over, t['over'])]
        if t['term']:
            lv += [d.value_text(v, l) or num_to_macro(l) for v, l in zip(t['term'], t['cell'])]
        if lv:
            rl = ' '.join(x[:max(3, 11 // len(lv))] for x in lv)
            rl = f'{rl[:11]:>11} '
        elif eff:
            rl = abbrev(t['var']) if t['lev'] is None else f'{(d.value_text(t["var"], t["lev"]) or num_to_macro(t["lev"]))[:10]:>11} '
        else:
            rl = '_cons'
        ip.txt(f'{rl:>12} |')
        if not se[i] > 0:
            ip.res(f'{g_fmt(val[i], 9):>11}  (not estimable or no variance)\n' if val[i] != val[i] else f'{g_fmt(val[i], 9):>11}{"0":>11}\n')
            continue
        tt = val[i] / se[i]
        pv = 2 * (sps.t.sf(abs(tt), df) if df else sps.norm.sf(abs(tt)))
        ip.res(f'{g_fmt(val[i], 9):>11}{g_fmt(se[i], 9):>11}{tt:9.2f}{pv:8.3f}{g_fmt(val[i] - crit * se[i], 9):>13}{g_fmt(val[i] + crit * se[i], 9):>12}\n')
    ip.txt('-' * 78 + '\n')
    if eff and any(t['lev'] is not None for t in tags):
        ip.txt('Note: dy/dx for factor levels is the discrete change from the base level.\n')
    _ = stat


def _pw_out(ip, d, tags, val, VM, df, est, mg, what):
    """All pairwise differences of the margins within each term."""
    ip.txt(f'\nPairwise comparisons of {"predictive margins" if what == "margins" else "marginal linear predictions"}\n\n')
    rows, vals, vs = [], [], []
    grp = {}
    for i, t in enumerate(tags):
        grp.setdefault((tuple(t['term'] or []), t['at'], t.get('var'), t.get('lev')), []).append(i)
    ip.txt('-' * 78 + '\n')
    ip.txt(f'{"":>12} |{"Contrast":>11}   std. err.{"      t    P>|t|" if df else "      z    P>|z|"}     [{ip.level:g}% conf. interval]\n')
    ip.txt('-' * 13 + '+' + '-' * 64 + '\n')
    crit = sps.t.ppf(0.5 + ip.level / 200, df) if df else sps.norm.ppf(0.5 + ip.level / 200)
    for (term, _, _, _), idx in grp.items():
        for g in _split_name('#'.join(term)):
            ip.txt(f'{g:>12} |\n')
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                i, j = idx[b], idx[a]
                c = val[i] - val[j]
                v = VM[i, i] + VM[j, j] - 2 * VM[i, j]
                s = math.sqrt(max(v, 0))

                def lb(t):
                    return ' '.join((d.value_text(x, l) or num_to_macro(l)) for x, l in zip(t['term'], t['cell']))
                nm = f'{lb(tags[i])} vs {lb(tags[j])}'
                if len(nm) > 12:
                    ip.txt(f'{lb(tags[i])[:12]:>12} |\n{"vs":>12} |\n')
                    nm = lb(tags[j])[:12]
                tt = c / s if s > 0 else np.nan
                pv = 2 * (sps.t.sf(abs(tt), df) if df else sps.norm.sf(abs(tt)))
                ip.txt(f'{nm:>12} |')
                ip.res(f'{g_fmt(c, 9):>11}{g_fmt(s, 9):>11}{tt:9.2f}{pv:8.3f}{g_fmt(c - crit * s, 9):>13}{g_fmt(c + crit * s, 9):>12}\n')
                rows.append(nm)
                vals.append(c)
                vs.append(s)
    ip.txt('-' * 78 + '\n')
    ip.set_r(matrices={'b_vs': E.Matrix(np.array(vals).reshape(1, -1)), 'table_vs': E.Matrix(np.vstack([vals, vs]))})


@command('pwcompare')
def cmd_pwcompare(ip, cmd, rest, by):
    p = parse_command(rest)
    old = ip.quiet
    cmd_margins(ip, 'pwcompare', p.body + ', predict(xb)' if ip.est and get_mdl(ip.est) and 'xb' in get_mdl(ip.est).resp else p.body, by)
    ip.quiet = old


@command('contrast')
def cmd_contrast(ip, cmd, rest, by):
    """Joint Wald tests of main effects and interactions (reference-category contrasts listed with `effects` or r.)."""
    est = ip.est
    if est is None:
        raise StataError('last estimates not found', 301)
    p = parse_command(rest)
    d = ip.data
    M = get_mdl(est)
    terms = []
    for t in split_top(p.body):
        sep = '##' in t
        parts = [re.sub(r'^(i|r|a|ar|g|h|j|p|q|ib?\d*)\.', '', x) for x in re.split(r'##?', t)]
        parts = [d.resolve(x) for x in parts]
        for r in (range(1, len(parts) + 1) if sep else [len(parts)]):
            terms += [list(c) for c in itertools.combinations(parts, r)]
    sample = est['sample']
    lv = est.get('levels') or {}
    mg = _Marg(ip, est, Options('predict(xb)'), sample, np.ones(int(sample.sum())), False)
    allf = sorted({v for q in M.eqs for v in (q[6] or {})}, key=str)
    b, V = est['b'], est['V']
    df = est.get('df_r') if est.get('stat') == 't' else None
    ip.txt('\nContrasts of marginal linear predictions\n\nMargins: asbalanced\n\n')
    ip.txt('-' * 49 + '\n' + (f'{"":>12} |{"df":>12}{"F":>12}{"P>F":>11}\n' if df else f'{"":>12} |{"df":>12}{"chi2":>12}{"P>chi2":>11}\n'))
    ip.txt('-' * 13 + '+' + '-' * 35 + '\n')
    fl = {v: lv.get(v) or sorted(np.unique(d.cols[v][sample]).tolist()) for v in allf}

    def row(fix):
        """Linear-prediction design row with the other factors balanced and covariates at their observed mean."""
        x = np.zeros(len(b))
        for toks, cons, off, st, en, short, _ in M.eqs[:1]:
            for j, nm in enumerate(short):
                v = 1.0
                if nm != '_cons':
                    for part in nm.split('#'):
                        part = re.sub(r'^c?o\.', '', part)
                        m = re.match(r'^(\d+(?:\.\d+)?)[bno]*\.(\w+)$', part)
                        if m:
                            l, vv = float(m.group(1)), m.group(2)
                            v *= float(fix[vv] == l) if vv in fix else 1.0 / len(fl[vv])
                        else:
                            v *= mg._mean(re.sub(r'^c\.', '', part), None, {})
                x[st + j] = v
        return x
    for t in terms:
        R = []
        for combo in itertools.product(*[fl[v][1:] for v in t]):
            r = np.zeros(len(b))
            for signs in itertools.product([1, 0], repeat=len(t)):
                fix = {v: (l if s else fl[v][0]) for v, l, s in zip(t, combo, signs)}
                r += (-1) ** (len(t) - sum(signs)) * row(fix)
            R.append(r)
        R = np.array(R)
        A = R @ V @ R.T
        q = np.linalg.matrix_rank(A, tol=1e-10 * max(np.abs(A).max(), 1e-300))
        c2 = float((R @ b) @ np.linalg.pinv(A, rcond=1e-10) @ (R @ b))
        st_, pv = (c2 / q, sps.f.sf(c2 / q, q, df)) if df else (c2, sps.chi2.sf(c2, q))
        ip.txt(f'{abbrev("#".join(t)):>12} |')
        ip.res(f'{q:>12}{st_:>12.2f}{pv:>11.4f}\n')
    if df:
        ip.txt(f'{"":>12} |\n{"Denominator":>12} |')
        ip.res(f'{int(df):>12}\n')
    ip.txt('-' * 49 + '\n')
    if p.opts.has('effects') or re.search(r'\br\.', p.body):
        old_rows = []
        for t in terms:
            if len(t) == 1:
                for l in fl[t[0]][1:]:
                    r = row({t[0]: l}) - row({t[0]: fl[t[0]][0]})
                    old_rows.append((f'({num_to_macro(l)} vs base)', float(r @ b), float(r @ V @ r)))
        if old_rows:
            e2 = {'names': [x[0] for x in old_rows], 'b': np.array([x[1] for x in old_rows]), 'V': np.diag([x[2] for x in old_rows]), 'colinfo': None, 'df_r': df, 'depvar': ''}
            coef_table(ip, e2, 't' if df else 'z')


@command('marginsplot')
def cmd_marginsplot(ip, cmd, rest, by):
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    p = parse_command(rest)
    m = getattr(ip, 'margins_last', None)
    if m is None:
        raise StataError('previous command was not margins', 301)
    d = ip.data
    tags = m['tags']
    # x axis: the at() variable that changes most, otherwise the last factor
    dims = []
    if m['ats']:
        for v in m['ats'][0]:
            vals = list(dict.fromkeys(a[v] for a in m['ats'] if not isinstance(a[v], np.ndarray) and v in a))
            if len(vals) > 1:
                dims.append(('at', v, len(vals)))
    for k, v in enumerate(m['over']):
        dims.append(('over', v, 99))
    if m['terms']:
        for k, v in enumerate(m['terms'][0]):
            dims.append(('term', v, 50))
    if m['eff'] and len({(t['var'], t['lev']) for t in tags}) > 1:
        dims.append(('var', None, 1))

    def coord(t, dm):
        k, v, _ = dm
        if k == 'at':
            return m['ats'][t['at']][v]
        if k == 'over':
            return t['over'][m['over'].index(v)]
        if k == 'term':
            return t['cell'][t['term'].index(v)] if t['term'] and v in t['term'] else np.nan
        return t['var'] if t['lev'] is None else f'{num_to_macro(t["lev"])}.{t["var"]}'
    want = p.opts.get('xdimension', 2) or p.opts.get('xdim')
    at_d = [x for x in dims if x[0] == 'at']
    xd = next((x for x in dims if want and x[1] == want), None) or (max(at_d, key=lambda z: z[2]) if at_d else (dims[0] if dims else None))
    others = [x for x in dims if x is not xd]
    fig = Figure(ip)
    ax = fig.ax
    series = {}
    for i, t in enumerate(tags):
        key = tuple(coord(t, x) for x in others)
        series.setdefault(key, []).append((coord(t, xd) if xd else 0, i))
    cont = xd is not None and xd[0] == 'at' and xd[1] not in d.vallab
    pal = ['navy', 'maroon', 'forest_green', 'dkorange', 'teal', 'cranberry', 'lavender', 'khaki', 'sienna', 'emidblue']
    allx = list(dict.fromkeys(x for pts in series.values() for x, _ in pts))
    noci = p.opts.has('noci')
    rarea = 'rarea' in (p.opts.get('recastci') or '')
    for s, (key, pts) in enumerate(series.items()):
        col = stata_color(pal[s % len(pal)])
        off = 0 if cont or len(series) == 1 else (s - (len(series) - 1) / 2) * 0.06
        xs = np.array([x if cont else allx.index(x) + 1 + off for x, _ in pts], float)
        ii = [i for _, i in pts]
        y, lo, hi = m['val'][ii], m['lo'][ii], m['hi'][ii]
        lab = ', '.join(_dimtxt(d, dm, k) for dm, k in zip(others, key)) or None
        if not noci:
            if rarea:
                ax.fill_between(xs, lo, hi, color=col, alpha=0.18, lw=0)
            else:
                ax.errorbar(xs, y, yerr=np.vstack([y - lo, hi - y]), fmt='none', ecolor=col, elinewidth=1.3, capsize=4)
        ax.plot(xs, y, '-o' if xd and xd[0] != 'var' else 'o', color=col, ms=5, lw=1.4, label=lab)
    if xd is not None and not cont:
        ax.set_xticks(range(1, len(allx) + 1))
        ax.set_xticklabels([_dimtxt(d, (xd[0], xd[1], 0), x, short=True) for x in allx], fontsize=8.5)
        ax.set_xlim(0.6, len(allx) + 0.4)
    elif xd is not None and len(allx) <= 12:
        ax.set_xticks(allx)
    if len(series) > 1:
        ax.legend(fontsize=8, frameon=False, ncol=min(3, len(series)), loc='upper center', bbox_to_anchor=(0.5, -0.12))
    lv = f'{m["level"]:g}% CIs'
    title = f'{"Average marginal effects" + (" of " + tags[0]["var"] if len({t["var"] for t in tags}) == 1 else "") if m["eff"] else "Predictive margins"} with {lv}'
    fig.set_default_titles(title=title, xtitle=(d.varlab.get(xd[1], xd[1]) if xd and xd[1] else ''),
                           ytitle=('Effects on ' if m['eff'] else '') + m['lab'])
    if p.opts.has('yline') or True:
        apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


def _dimtxt(d, dm, x, short=False):
    k, v, _ = dm
    if k == 'var':
        return str(x)
    t = d.value_text(v, x) or g_fmt(x, 9).strip()
    return t if short or d.value_text(v, x) else f'{v}={t}'


# ================================================================ nlcom / testnl
_BREF = re.compile(r'_b\[([^\]]+)\]|_coef\[([^\]]+)\]|\[([^\]]+)\]_b\[([^\]]+)\]|\[([^\]]+)\](\w+)(?!\[)')


def coef_function(ip, exp):
    """exp written with _b[] -> function(theta) -> float."""
    est = ip.est
    s = re.sub(r'\[([^\]]+)\]_b\[([^\]]+)\]', r'_b[\1:\2]', exp)
    s = re.sub(r'(?<![\w\]])\[([^\]]+)\](\w+)(?!\[)', r'_b[\1:\2]', s)

    def f(theta):
        old = est['b']
        est['b'] = theta
        try:
            v = ip.eval_scalar(s)
        finally:
            est['b'] = old
        return float(v)
    return f


def delta(ip, fns):
    est = ip.est
    th = np.asarray(est['b'], float)
    V = np.asarray(est['V'], float)
    val = np.array([f(th) for f in fns])
    if np.isnan(val).any():
        raise StataError('expression evaluates to missing', 498)
    J = np.zeros((len(fns), len(th)))
    for j in np.flatnonzero(np.diag(V) > 0):
        h = 1e-4 * max(abs(th[j]), math.sqrt(V[j, j]))
        g = []
        for s in (1, -1, 2, -2):
            t = th.copy()
            t[j] += s * h
            g.append(np.array([f(t) for f in fns]))
        J[:, j] = (8 * (g[0] - g[1]) - (g[2] - g[3])) / (12 * h)
    return val, J @ V @ J.T


@command('nlcom')
def cmd_nlcom(ip, cmd, rest, by):
    if ip.est is None:
        raise StataError('last estimates not found', 301)
    k = find_top(rest, ',')
    body, opts = (rest, Options('')) if k < 0 else (rest[:k], Options(rest[k + 1:]))
    body = body.strip()
    parts = []
    if body.startswith('(') and len(split_top(body)) >= 1 and all(t.startswith('(') and t.endswith(')') for t in split_top(body)):
        parts = [t[1:-1] for t in split_top(body)]
    else:
        parts = [body]
    names, exps = [], []
    for i, t in enumerate(parts, 1):
        m = re.match(r'^\s*([A-Za-z_]\w*)\s*:\s*(.*)$', t, re.S)
        names.append(m.group(1) if m else f'_nl_{i}')
        exps.append(m.group(2) if m else t)
    val, V = delta(ip, [coef_function(ip, e) for e in exps])
    est = ip.est
    df = None
    if opts.has('df'):
        df = float(opts.get('df'))
    ip.txt('\n')
    for n, e in zip(names, exps):
        ip.txt(f'{abbrev(n):>12}:  {e.strip()}\n')
    ip.txt('\n')
    e2 = {'names': names, 'b': val, 'V': V, 'colinfo': None, 'df_r': df, 'depvar': est.get('depvar', '')}
    coef_table(ip, e2, 't' if df else 'z')
    ip.set_r(scalars={'N': est.get('scalars', {}).get('N', np.nan)}, matrices={'b': E.Matrix(val.reshape(1, -1), ['r1'], names), 'V': E.Matrix(V, names, names)})
    if opts.has('post'):
        from .lang import posted
        ip.set_estimation(posted(names, val, V, est['sample'], df_r=df, depvar=est.get('depvar', ''), cmd='nlcom', N=est.get('scalars', {}).get('N')))


@command('testnl')
def cmd_testnl(ip, cmd, rest, by):
    k = find_top(rest, ',')
    body = (rest if k < 0 else rest[:k]).strip()
    eqs = [t[1:-1] for t in split_top(body)] if body.startswith('(') and all(t.startswith('(') and t.endswith(')') for t in split_top(body)) else [body]
    fns = []
    ip.txt('\n')
    n = 0
    for e in eqs:
        sides = [x.strip() for x in re.split(r'(?<![<>=!])=(?!=)', e)]
        if len(sides) < 2:
            raise StataError('testnl: = required', 198)
        for r in sides[1:]:
            n += 1
            ip.txt(f'  ({n})  {sides[0]} = {r}\n')
            fns.append(coef_function(ip, f'({sides[0]})-({r})'))
    val, V = delta(ip, fns)
    q = np.linalg.matrix_rank(V)
    W = float(val @ np.linalg.pinv(V) @ val)
    df = ip.est.get('df_r') if ip.est.get('stat') == 't' else None
    if df:
        F, pv = W / q, sps.f.sf(W / q, q, df)
        ip.txt(f'\n{f"F({q}, {int(df)})":>21} = ')
        ip.res(f'{F:>12.2f}\n')
        ip.txt(f'{"Prob > F":>21} = ')
        ip.res(f'{pv:>12.4f}\n')
        ip.set_r(scalars={'F': F, 'df': q, 'df_r': df, 'p': pv})
    else:
        pv = sps.chi2.sf(W, q)
        ip.txt(f'\n{f"chi2({q})":>21} = ')
        ip.res(f'{W:>12.2f}\n')
        ip.txt(f'{"Prob > chi2":>21} = ')
        ip.res(f'{pv:>12.4f}\n')
        ip.set_r(scalars={'chi2': W, 'df': q, 'p': pv})


# ================================================================ lrtest / suest / linktest
def _get_stored(ip, nm):
    if nm == '.':
        return ip.est
    if nm not in ip.stored:
        raise StataError(f'estimation result {nm} not found', 111)
    return ip.stored[nm]


@command('lrtest')
def cmd_lrtest(ip, cmd, rest, by):
    p = parse_command(rest)
    t = p.body.split()
    e1 = _get_stored(ip, t[0])
    e2 = _get_stored(ip, t[1]) if len(t) > 1 else ip.est

    def info(e):
        s = e.get('scalars', {})
        k = s.get('rank') or int(np.sum(np.diag(np.asarray(e['V'])) > 0))
        if e.get('cmd') == 'regress':
            k = int(np.sum(np.diag(np.asarray(e['V'])) > 0))
        return s.get('ll', np.nan), k, s.get('N')
    for e in (e1, e2):
        if e.get('vce') in ('robust', 'cluster') and not p.opts.has('force'):
            raise StataError(f'LR test likely invalid for models with robust vce', 498)
    (l1, k1, n1), (l2, k2, n2) = info(e1), info(e2)
    if n1 != n2 and not p.opts.has('force'):
        raise StataError(f'observations differ: {n1:g} vs. {n2:g}', 498)
    if k1 < k2:
        (l1, k1), (l2, k2), t = (l2, k2), (l1, k1), list(reversed((t + ['.'])[:2]))
    names = (t + ['.'])[:2]
    df = int(p.opts.get('df') or k1 - k2)
    if df <= 0:
        raise StataError('df(unrestricted) = df(restricted)', 498)
    c = max(2 * (l1 - l2), 0)
    pv = sps.chi2.sf(c, df)
    ip.txt(f'\nLikelihood-ratio test\nAssumption: {names[1]} nested within {names[0]}\n\n')
    ip.txt(f' LR chi2({df}) = ')
    ip.res(f'{c:6.2f}\n')
    ip.txt('Prob > chi2 = ')
    ip.res(f'{pv:6.4f}\n')
    if p.opts.has('stats'):
        _stats_table(ip, [(names[1], e2), (names[0], e1)])
    ip.set_r(scalars={'chi2': c, 'df': df, 'p': pv})


def _stats_table(ip, items):
    ip.txt("\nAkaike's information criterion and Bayesian information criterion\n\n" + '-' * 77 + '\n')
    ip.txt('       Model |          N   ll(null)  ll(model)      df        AIC        BIC\n-------------+' + '-' * 63 + '\n')
    for nm, e in items:
        s = e.get('scalars', {})
        ll, N = s.get('ll', np.nan), s.get('N', np.nan)
        k = int(np.sum(np.diag(np.asarray(e['V'])) > 0))
        ip.txt(f'{abbrev(nm):>12} |')
        ip.res(f'{comma_int(N):>11}{g_fmt(s.get("ll_0", np.nan), 9):>11}{g_fmt(ll, 9):>11}{k:>8}{g_fmt(-2 * ll + 2 * k, 9):>11}{g_fmt(-2 * ll + k * math.log(N), 9):>11}\n')
    ip.txt('-' * 77 + '\n')


def scores_of(est):
    """(scores by observation of the sample, bread, positions) for the seemingly unrelated estimation."""
    if est.get('scores'):
        S, pos = est['scores']
        return S, est['bread'][0], pos
    f = est.get('fit')
    if f is not None and hasattr(f, 'Xfull'):
        # OLS seen as ML: coefficients and ln(sigma^2)
        X = f.Xfull[:, f.active]
        s2 = f.rss / f.N
        S = np.column_stack([X * (f.wn * f.e)[:, None] / s2, f.wn * (f.e ** 2 / s2 - 1) / 2])
        A = np.zeros((X.shape[1] + 1,) * 2)
        A[:-1, :-1] = np.linalg.pinv(X.T @ (X * f.wn[:, None]) / s2)
        A[-1, -1] = 2.0 / f.N
        return S, A, list(f.active)
    raise StataError(f'suest does not support {est.get("cmd")} here; re-estimate the model without robust options', 322)


@command('suest')
def cmd_suest(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    nm = p.body.split()
    blocks = []
    clv = parse_vce(p.opts)[1]
    for n in nm:
        e = _get_stored(ip, n)
        if e.get('vce') in ('robust', 'cluster'):
            raise StataError(f'{n} was estimated with a nonstandard vce ({e.get("vce")})', 322)
        S, A, pos = scores_of(e)
        blocks.append((n, e, S, A, pos))
    names, b, cut = [], [], [0]
    union = np.zeros(d.n, dtype=bool)
    for n, e, S, A, pos in blocks:
        union |= e['sample']
    U = []
    for n, e, S, A, pos in blocks:
        F = np.zeros((d.n, S.shape[1]))
        F[e['sample']] = S
        U.append(F @ A)
        lab = 'mean' if e.get('cmd') == 'regress' else None
        for j in pos:
            c = e['names'][j]
            q, v = c.split(':', 1) if ':' in c else ((lab or e.get('depvar', '')), c)
            names.append(f'{n}_{q}:{v}' if not c.startswith('/') else f'{n}_{c[1:]}:_cons')
            b.append(e['b'][j])
        if e.get('cmd') == 'regress':
            f = e['fit']
            names.append(f'{n}_lnvar:_cons')
            b.append(math.log(f.rss / f.df_r))
    U = np.column_stack(U)[union]
    n = int(union.sum())
    if clv:
        gid, cname = cluster_ids(d, clv, union)
        G = int(gid.max()) + 1
        V = sandwich(None, U, np.eye(U.shape[1]), gid) * G / (G - 1)
    else:
        V = U.T @ U * n / (n - 1)
    from .lang import posted
    est = posted(names, np.array(b), V, union, N=n, cmd='suest')
    est['macros']['vcetype'] = 'Robust'
    est['vce'] = 'robust'
    old = est['replay']

    def replay(ip_):
        ip_.txt(f'\nSimultaneous results for {", ".join(nm)}\n\n{"":<48}{"Number of obs":<17} = {comma_int(n):>10}\n\n')
        if clv:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {cname})":>78}\n')
        old(ip_)
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


@command('linktest')
def cmd_linktest(ip, cmd, rest, by):
    est = ip.est
    c = est.get('cmd')
    if c not in ('regress', 'logit', 'probit', 'poisson', 'ologit', 'oprobit', 'tobit', 'cloglog', 'nbreg'):
        raise StataError(f'linktest not available after {c}', 321)
    d = ip.data
    xb = est['predict'](ip, 'xb', None) if est.get('predict') else mdl_predict(ip, {**est, 'mdl': get_mdl(est)}, 'xb', None)
    store = (ip.est, ip.e)
    for nm, v in (('_hat', xb), ('_hatsq', xb ** 2)):
        if nm in d.cols:
            d.drop_vars([nm])
        d.add_var(nm, np.where(est['sample'], v, np.nan), 'double')
    ip.dispatch(f'{c} {est["depvar"]} _hat _hatsq')
    ip.set_r(scalars={'t': ip.est['b'][1] / math.sqrt(ip.est['V'][1, 1])})
    d.drop_vars(['_hat', '_hatsq'])
    ip.est, ip.e = store


# ================================================================ binary-outcome diagnostics
def _binary(ip):
    est = ip.est
    if est is None or est.get('cmd') not in ('logit', 'probit', 'cloglog', 'hetprobit', 'glm'):
        raise StataError('last estimates not a binary-outcome model (logit, probit)', 301)
    y = (depvar_values(ip, ip.data, est['depvar'])[1][est['sample']] != 0).astype(float)
    M = get_mdl(est)
    pr = mdl_predict(ip, {**est, 'mdl': M}, 'pr' if 'pr' in M.resp else 'mu', None)[est['sample']]
    return est, y, pr


def estat_classification(ip, p):
    est, y, pr = _binary(ip)
    c = float(p.opts.get('cutoff', 3) or 0.5)
    h = pr >= c
    a, b, cc, dd = (int(np.sum(h & (y == 1))), int(np.sum(h & (y == 0))), int(np.sum(~h & (y == 1))), int(np.sum(~h & (y == 0))))
    P, N = a + cc, b + dd
    ip.txt(f'\n{"Logistic" if est["cmd"] == "logit" else "Probit"} model for {est["depvar"]}\n\n{"-------- True --------":>36}\n')
    ip.txt(f'Classified |{"D":>11}{"~D":>14}  |{"Total":>11}\n-----------+--------------------------+-----------\n')
    ip.txt(f'     +     |{a:>11}{b:>14}  |{a + b:>11}\n     -     |{cc:>11}{dd:>14}  |{cc + dd:>11}\n')
    ip.txt(f'-----------+--------------------------+-----------\n   Total   |{P:>11}{N:>14}  |{P + N:>11}\n\n')
    ip.txt(f'Classified + if predicted Pr(D) >= {g_fmt(c).strip()}\nTrue D defined as {est["depvar"]} != 0\n' + '-' * 50 + '\n')

    def r(l, s, u, v):
        x = 100 * u / v if v else np.nan
        ip.txt(f'{l:<32}{s:>10}')
        ip.res(f'{x:>7.2f}%\n')
        return x
    se = r('Sensitivity', 'Pr( +| D)', a, P)
    sp = r('Specificity', 'Pr( -|~D)', dd, N)
    ppv = r('Positive predictive value', 'Pr( D| +)', a, a + b)
    npv = r('Negative predictive value', 'Pr(~D| -)', dd, cc + dd)
    ip.txt('-' * 50 + '\n')
    r('False + rate for true ~D', 'Pr( +|~D)', b, N)
    r('False - rate for true D', 'Pr( -| D)', cc, P)
    r('False + rate for classified +', 'Pr(~D| +)', b, a + b)
    r('False - rate for classified -', 'Pr( D| -)', cc, cc + dd)
    ip.txt('-' * 50 + '\n')
    co = 100 * (a + dd) / (P + N)
    ip.txt(f'{"Correctly classified":<42}')
    ip.res(f'{co:>7.2f}%\n')
    ip.txt('-' * 50 + '\n')
    ip.set_r(scalars={'P_corr': co, 'P_p1': se, 'P_n0': sp, 'P_1p': ppv, 'P_0n': npv})


def estat_gof(ip, p):
    est, y, pr = _binary(ip)
    g = p.opts.get('group')
    if g:
        g = int(float(g))
        from .cmds_data import _stata_pctile
        cuts = [_stata_pctile(pr, 100 * k / g) for k in range(1, g)]
        gid = np.searchsorted(np.array(cuts), pr, side='left')
        k = len(np.unique(gid))
        df = k - 2
        kind = 'Hosmer–Lemeshow chi2'
        note = f'Goodness-of-fit test after {"logistic" if est["cmd"] == "logit" else est["cmd"]} model\nVariable: {est["depvar"]}\n\n      Number of observations = {len(y):>6}\n            Number of groups = {k:>6}\n'
    else:
        from . import grp
        f = get_mdl(est)
        X = design_rows(ip, est, f, None, np.flatnonzero(est['sample']))[0][0]
        gid = grp.codes([X[:, j] for j in range(X.shape[1])])
        k = int(gid.max()) + 1
        df = k - int(np.sum(np.diag(est['V']) > 0))
        kind = 'Pearson chi2'
        note = f'Goodness-of-fit test after {"logistic" if est["cmd"] == "logit" else est["cmd"]} model\nVariable: {est["depvar"]}\n\n      Number of observations = {len(y):>6}\nNumber of covariate patterns = {k:>6}\n'
    o = np.bincount(gid, weights=y)
    e = np.bincount(gid, weights=pr)
    n = np.bincount(gid)
    ok = n > 0
    c2 = float(np.sum((o[ok] - e[ok]) ** 2 / (e[ok] * (1 - e[ok] / n[ok]))))
    pv = sps.chi2.sf(c2, df)
    ip.txt('\n' + note)
    ip.txt(f'{f"{kind}({df})":>28} = ')
    ip.res(f'{c2:>6.2f}\n')
    ip.txt(f'{"Prob > chi2":>28} = ')
    ip.res(f'{pv:>6.4f}\n')
    ip.set_r(scalars={'N': len(y), 'm': k, 'df': df, 'chi2': c2, 'p': pv})


@command('lroc')
def cmd_lroc(ip, cmd, rest, by):
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    p = parse_command(rest)
    est, y, pr = _binary(ip)
    o = np.argsort(-pr, kind='stable')
    yy, pp = y[o], pr[o]
    last = np.r_[pp[1:] != pp[:-1], True]
    tp = np.r_[0, np.cumsum(yy)[last]] / y.sum()
    fp = np.r_[0, np.cumsum(1 - yy)[last]] / (1 - y).sum()
    auc = float(np.sum(np.diff(fp) * (tp[1:] + tp[:-1]) / 2))
    ip.txt(f'\n{"Logistic" if est["cmd"] == "logit" else "Probit"} model for {est["depvar"]}\n\nNumber of observations = {len(y):>8}\nArea under ROC curve   = ')
    ip.res(f'{auc:>8.4f}\n')
    ip.set_r(scalars={'N': len(y), 'area': auc})
    if p.opts.has('nograph'):
        return
    fig = Figure(ip)
    fig.ax.plot(fp, tp, '-o', ms=3, color=stata_color('navy'), lw=1.3)
    fig.ax.plot([0, 1], [0, 1], color=stata_color('maroon'), lw=1)
    fig.set_default_titles(xtitle='1 - Specificity', ytitle='Sensitivity')
    fig.titles.setdefault('note', f'Area under ROC curve = {auc:.4f}')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


def estat_vce(ip, p):
    V = ip.e.matrices['V']
    from .cmds_core import _list_matrix
    M = V
    if p.opts.has('correlation', 1):
        s = np.sqrt(np.diag(V.a))
        with np.errstate(all='ignore'):
            M = E.Matrix(V.a / np.outer(s, s), V.rownames, V.colnames)
    ip.txt(f'\n{"Correlation" if M is not V else "Covariance"} matrix of coefficients of {ip.est.get("cmd")} model\n')
    _list_matrix(ip, 'e(V)', M)
    ip.set_r(matrices={'V': V})




ESTAT_EXT.extend([('clas', 'classification', estat_classification), ('gof', 'gof', estat_gof), ('vce', 'vce', estat_vce)])


# ================================================================ regression diagnostic plots
def _need_ols(ip, what):
    est = ip.est
    f = est.get('fit') if est else None
    if f is None or not hasattr(f, 'Xfull'):
        raise StataError(f'{what} only after regress', 321)
    return est, f


def _scatter(ip, p, x, y, xt, yt, line=None, extra=None, name=None, title=None):
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    fig = Figure(ip)
    fig.ax.scatter(x, y, s=11, color=stata_color('navy'))
    if line is not None:
        fig.ax.plot(line[0], line[1], color=stata_color('maroon'), lw=1.3)
    if extra:
        extra(fig.ax, stata_color)
    fig.set_default_titles(xtitle=xt, ytitle=yt)
    if title:
        fig.titles.setdefault('note', title)
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts, name)


def _coef_col(ip, f, est, v):
    k = ip.match_coef(v)
    if k is None:
        raise StataError(f'{v} is not in the model', 398)
    return est['names'].index(k)


@command('avplot', 'avplots')
def cmd_avplot(ip, cmd, rest, by):
    p = parse_command(rest)
    est, f = _need_ols(ip, cmd)
    js = [j for j in f.active if f.info[j].kind != 'cons'] if cmd == 'avplots' else [_coef_col(ip, f, est, p.body.strip())]
    from .graphs import mpl, stata_color, register_graph, _style_axes
    sw = np.sqrt(f.wn)

    def parts(j):
        O = f.Xfull[:, [k for k in f.active if k != j]] * sw[:, None]
        rx = f.Xfull[:, j] * sw - O @ np.linalg.lstsq(O, f.Xfull[:, j] * sw, rcond=None)[0]
        ry = f.y * sw - O @ np.linalg.lstsq(O, f.y * sw, rcond=None)[0]
        return rx, ry
    if cmd == 'avplot':
        rx, ry = parts(js[0])
        b = est['b'][js[0]]
        xs = np.array([rx.min(), rx.max()])
        s = math.sqrt(est['V'][js[0], js[0]])
        nm = est['names'][js[0]]
        return _scatter(ip, p, rx, ry, f'e( {nm} | X )', f'e( {est["depvar"]} | X )', (xs, b * xs), title=f'coef = {g_fmt(b, 9).strip()}, se = {g_fmt(s, 9).strip()}, t = {b / s:.2f}')
    plt = mpl()
    nc = math.ceil(math.sqrt(len(js)))
    nr = math.ceil(len(js) / nc)
    fg, axs = plt.subplots(nr, nc, figsize=(3.3 * nc, 2.7 * nr), squeeze=False)
    for a in axs.ravel()[len(js):]:
        a.axis('off')
    for a, j in zip(axs.ravel(), js):
        rx, ry = parts(j)
        b, s = est['b'][j], math.sqrt(est['V'][j, j])
        a.scatter(rx, ry, s=8, color=stata_color('navy'))
        xs = np.array([rx.min(), rx.max()])
        a.plot(xs, b * xs, color=stata_color('maroon'), lw=1.2)
        a.set_xlabel(f'e( {est["names"][j]} | X )\ncoef = {g_fmt(b, 8).strip()}, t = {b / s:.2f}', fontsize=7.5)
        a.set_ylabel(f'e( {est["depvar"]} | X )', fontsize=7.5)
        a.tick_params(labelsize=7)
        _style_axes(a)
    fg.tight_layout()
    register_graph(ip, fg, p.opts.get('name', None) and p.opts.get('name').split(',')[0].strip() or 'Graph')


@command('rvpplot', 'cprplot', 'acprplot')
def cmd_rvpplot(ip, cmd, rest, by):
    p = parse_command(rest)
    est, f = _need_ols(ip, cmd)
    j = _coef_col(ip, f, est, p.body.strip())
    x = f.Xfull[:, j]
    nm = est['names'][j]
    lab = ip.data.varlab.get(nm, nm)
    if cmd == 'rvpplot':
        return _scatter(ip, p, x, f.e, lab, 'Residuals')
    if cmd == 'cprplot':
        y = f.e + est['b'][j] * x
    else:
        X2 = np.column_stack([f.Xfull[:, f.active], x ** 2])
        b2 = np.linalg.lstsq(X2, f.y, rcond=None)[0]
        y = f.y - X2 @ b2 + b2[f.active.index(j)] * x + b2[-1] * x ** 2
    o = np.argsort(x)
    c = np.polyfit(x, y, 1)

    def extra(ax, sc):
        if p.opts.has('lowess'):
            ax.plot(x[o], lowess_fit(x, y)[o], color=sc('forest_green'), lw=1.3)
    _scatter(ip, p, x, y, lab, ('Augmented c' if cmd[0] == 'a' else 'C') + 'omponent plus residual', (x[o], np.polyval(c, x[o])), extra)


@command('lvr2plot')
def cmd_lvr2plot(ip, cmd, rest, by):
    p = parse_command(rest)
    f, X, XtXi, h, *_ = ols_influence(ip.est)
    e2 = f.e ** 2 * f.wn
    r = e2 / e2.sum()

    def extra(ax, sc):
        ax.axhline(h.mean(), color=sc('maroon'), lw=1)
        ax.axvline(r.mean(), color=sc('maroon'), lw=1)
        m = p.opts.get('mlabel', 4)
        if m:
            v = ip.data.resolve(m)
            for a, b_, t in zip(r, h, ip.data.cols[v][ip.est['sample']]):
                ax.annotate(str(t), (a, b_), fontsize=6.5, xytext=(3, 2), textcoords='offset points')
    _scatter(ip, p, r, h, 'Normalized residual squared', 'Leverage', extra=extra)


def lowess_fit(x, y, bw=0.8, mean=False, noweight=False):
    """Cleveland's running-line smoother as in lowess (tricube weights, no robustness iterations)."""
    n = len(x)
    o = np.argsort(x, kind='stable')
    xs, ys = x[o], y[o]
    k = int((n * bw - 0.5) / 2)
    out = np.empty(n)
    for i in range(n):
        lo, hi = max(0, i - k), min(n - 1, i + k)
        xx, yy = xs[lo:hi + 1], ys[lo:hi + 1]
        dl = 1.0001 * max(xs[hi] - xs[i], xs[i] - xs[lo])
        w = np.ones(len(xx)) if noweight or dl == 0 else (1 - (np.abs(xx - xs[i]) / dl) ** 3) ** 3
        sw = w.sum()
        mx, my = (w * xx).sum() / sw, (w * yy).sum() / sw
        sxx = (w * (xx - mx) ** 2).sum()
        out[i] = my if mean or sxx < 1e-14 * (1 + mx * mx) else my + (w * (xx - mx) * yy).sum() / sxx * (xs[i] - mx)
    r = np.empty(n)
    r[o] = out
    return r


_ = (cluster_mask, wald_test, _predict_linear, unquote, canon_coef)
