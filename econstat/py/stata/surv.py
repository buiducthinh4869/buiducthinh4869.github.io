"""Survival analysis: stset, sts, stsum, stcox, streg (single record per subject, delayed entry allowed)."""
import math
import re

import numpy as np
from scipy import stats as sps
from scipy import special as spc

from . import expr as E
from . import grp
from .design import coef_table, build_design
from .errors import StataError
from .estim import assemble, detect_omitted, full_bV, wald_test, parse_vce, cluster_ids, cluster_mask, sandwich, _store_rhs
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .interp import command
from .lang import posted
from .mlcore import num_hess
from .syntax import parse_command, split_top, parse_numlist


def _st(ip):
    if '_st' not in ip.data.cols:
        raise StataError('data not st', 119)


@command('stset')
def cmd_stset(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    if p.opts.has('clear') and not p.body.strip():
        d.drop_vars([v for v in ('_st', '_d', '_t', '_t0') if v in d.cols])
        return
    if not p.body.strip():
        _st(ip)
        ip.txt('  ' + getattr(d, 'st', 'stset') + '\n')
        return
    tv = d.resolve(p.body.strip())
    f = p.opts.get('failure', 1)
    t = d.cols[tv].astype(float)
    ev = np.ones(d.n)
    if f:
        q = re.match(r'^(\w+)\s*(?:==?\s*(.+))?$', f.strip())
        fv = d.cols[d.resolve(q.group(1))]
        ev = (np.isin(fv, parse_numlist(q.group(2))) if q.group(2) else (~np.isnan(fv) & (fv != 0))).astype(float)
    if p.opts.get('id'):
        i = d.cols[d.resolve(p.opts.get('id'))]
        if len(np.unique(i)) < len(i):
            raise StataError('multiple-record data are not supported in EconStat; use one record per subject', 198)

    def val(a):
        return np.asarray(E.eval_expr(re.sub(r'^\s*time\s+', '', a), E.Ctx(ip, d)), float) * np.ones(d.n) if a else None
    org, ent = val(p.opts.get('origin', 2)), val(p.opts.get('enter', 2))
    ex = p.opts.get('exit', 2)
    ex = val(ex) if ex and ex.strip().startswith('time') else None
    sc = float(p.opts.get('scale', 1) or 1)
    org = np.zeros(d.n) if org is None else org
    if ex is not None:
        ev = np.where(t > ex, 0, ev)
        t = np.minimum(t, ex)
    T = (t - org) / sc
    T0 = np.maximum((ent - org) / sc, 0) if ent is not None else np.zeros(d.n)
    keep = ip.mark(p) & ~np.isnan(T) & (T > 0) & (T > T0)
    for nm, v, ty in (('_st', keep.astype(float), 'byte'), ('_d', np.where(keep, ev, np.nan), 'byte'), ('_t', np.where(keep, T, np.nan), 'double'), ('_t0', np.where(keep, T0, np.nan), 'double')):
        if nm in d.cols:
            d.drop_vars([nm])
        d.add_var(nm, v, ty)
    d.st = 'stset ' + rest.strip()
    n = int(keep.sum())
    r = lambda a, b: ip.txt(f'{a:>11}  {b}\n')
    ip.txt(f'\nSurvival-time data settings\n\n         Failure event: {f or f"(assumed to fail at time={tv})"}\nObserved time interval: ({"origin" if p.opts.get("origin", 2) else "0"}, {tv}]\n     Exit on or before: {ex is not None and p.opts.get("exit", 2) or "failure"}\n\n' + '-' * 74 + '\n')
    r(comma_int(d.n), 'total observations')
    r(comma_int(d.n - n), 'exclusions')
    ip.txt('-' * 74 + '\n')
    r(comma_int(n), 'observations remaining, representing')
    r(comma_int(int(ev[keep].sum())), 'failures in single-record/single-failure data')
    r(g_fmt(float((T[keep] - T0[keep]).sum()), 9).strip(), 'total analysis time at risk and under observation')
    ip.txt(f'{"At risk from t =":>66} {0:>9}\n{"Earliest observed entry t =":>66} {g_fmt(T0[keep].min()).strip():>9}\n{"Last observed exit t =":>66} {g_fmt(T[keep].max()).strip():>9}\n')


def km(t, t0, e):
    ut = np.unique(t[e == 1])
    n = np.array([np.sum((t >= u) & (t0 < u)) for u in ut], float)
    dd = np.array([np.sum((t == u) & (e == 1)) for u in ut], float)
    S = np.cumprod(1 - dd / n)
    with np.errstate(all='ignore'):
        g = np.cumsum(np.where(n > dd, dd / (n * (n - dd)), np.nan))
        s = np.sqrt(g / np.log(S) ** 2)
        z = 1.959963984540054
        lo, hi = S ** np.exp(z * s), S ** np.exp(-z * s)
    return ut, n, dd, S, S * np.sqrt(g), lo, hi, np.cumsum(dd / n)


@command('sts')
def cmd_sts(ip, cmd, rest, by):
    m = re.match(r'^(graph|g|gr|list|l|test|t|te|generate|gen)\b\s*(.*)$', rest.strip(), re.S)
    sub, body = (m.group(1), m.group(2)) if m else ('graph', rest.strip())
    _st(ip)
    d = ip.data
    p = parse_command(body)
    ms = ip.mark(p) & (d.cols['_st'] == 1)
    gv = p.opts.get('by') or p.opts.get('strata')
    t, t0, e = d.cols['_t'], d.cols['_t0'], d.cols['_d']
    if sub[0] == 't':
        g = d.resolve(p.body.strip())
        ms &= ~np.isnan(d.cols[g])
        return _sts_test(ip, d, g, t[ms], t0[ms], e[ms], d.cols[g][ms], p.opts.has('wilcoxon', 1) or p.opts.has('breslow'))
    gs = [(None, ms)]
    if gv:
        gv = d.resolve(gv)
        gs = [(l, ms & (d.cols[gv] == l)) for l in np.unique(d.cols[gv][ms & ~np.isnan(d.cols[gv])])]
    if sub[0] == 'l':
        at = p.opts.get('at')
        ip.txt(f'\n  Kaplan–Meier survivor function\n\n{"At":>16}{"Net":>14}{"Survivor":>11}{"Std.":>10}\n{"Time":>8}{"risk":>8}{"Fail":>7}{"lost":>7}{"function":>11}{"error":>10}     [95% conf. int.]\n' + '-' * 72 + '\n')
        for l, s in gs:
            if l is not None:
                ip.txt(f'{d.value_text(gv, l) or num_to_macro(l)}\n')
            tt, ee, z0 = t[s], e[s], t0[s]
            ut, n, dd, S, se, lo, hi, _ = km(tt, z0, ee)
            for u in (np.unique(tt) if not at else parse_numlist(at)):
                i = np.searchsorted(ut, u, side='right') - 1
                v = (S[i], se[i], lo[i], hi[i]) if i >= 0 else (1.0, np.nan, np.nan, np.nan)
                f4 = [f'{q:.4f}' if q == q else '.' for q in v]
                lost = np.sum((tt == u) & (ee == 0)) - np.sum((z0 == u) & (z0 > 0))
                ip.res(f'{g_fmt(u, 7):>8}{int(np.sum((tt >= u) & (z0 < u))):>8}{int(np.sum((tt == u) & (ee == 1))):>7}{int(lost):>7}{f4[0]:>11}{f4[1]:>10}{f4[2]:>12}{f4[3]:>10}\n')
        ip.txt('-' * 72 + '\n')
        return
    if sub.startswith('gen'):
        for nm, what in re.findall(r'(\w+)\s*=\s*([\w()]+)', p.body):
            out = np.full(d.n, np.nan)
            for l, s in gs:
                ut, n, dd, S, se, lo, hi, na = km(t[s], t0[s], e[s])
                src = {'s': np.r_[1.0, S], 'se(s)': np.r_[np.nan, se], 'na': np.r_[0.0, na], 'n': np.r_[s.sum(), n], 'd': np.r_[0, dd], 'lb(s)': np.r_[np.nan, lo], 'ub(s)': np.r_[np.nan, hi]}.get(what)
                if src is None:
                    raise StataError(f'sts generate: {what} not supported', 198)
                out[s] = src[np.searchsorted(ut, t[s], side='right')]
            d.add_var(nm, out, 'float')
        return
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    fig = Figure(ip)
    fl, cu = p.opts.has('failure', 4), p.opts.has('cumhaz') or p.opts.has('na')
    for (l, s), c in zip(gs, ('navy', 'maroon', 'forest_green', 'dkorange', 'teal', 'cranberry') * 5):
        ut, n, dd, S, se, lo, hi, na = km(t[s], t0[s], e[s])
        y = np.r_[0, na] if cu else (1 - np.r_[1, S] if fl else np.r_[1, S])
        fig.ax.step(np.r_[0, ut, t[s].max()], np.r_[y, y[-1]], where='post', color=stata_color(c), lw=1.5, label=None if l is None else f'{gv} = {d.value_text(gv, l) or num_to_macro(l)}')
        if p.opts.has('ci') and not cu:
            a, b = (1 - hi, 1 - lo) if fl else (lo, hi)
            fig.ax.fill_between(np.r_[ut, t[s].max()], np.r_[a, a[-1]], np.r_[b, b[-1]], step='post', color=stata_color(c), alpha=0.15, lw=0)
    if gv:
        fig.ax.legend(fontsize=8, frameon=False)
    if not cu:
        fig.ax.set_ylim(0, 1.02)
    fig.set_default_titles(title='Nelson–Aalen cumulative hazard estimate' if cu else f'Kaplan–Meier {"failure" if fl else "survival"} estimate{"s" if gv else ""}', xtitle='Analysis time', ytitle='')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


def _sts_test(ip, d, g, t, t0, e, x, wil):
    lv = np.unique(x)
    k = len(lv)
    O, Ex, U, V = np.zeros(k), np.zeros(k), np.zeros(k), np.zeros((k, k))
    for u in np.unique(t[e == 1]):
        r = np.array([np.sum((t >= u) & (t0 < u) & (x == l)) for l in lv], float)
        f = np.array([np.sum((t == u) & (e == 1) & (x == l)) for l in lv], float)
        N, D = r.sum(), f.sum()
        w = N if wil else 1.0
        O += f
        Ex += D * r / N
        U += w * (f - D * r / N)
        if N > 1:
            V += w * w * D * (N - D) / (N - 1) * (np.diag(r / N) - np.outer(r, r) / N ** 2)
    c = U[:-1] @ np.linalg.solve(V[:-1, :-1], U[:-1])
    pv = sps.chi2.sf(c, k - 1)
    ln = '-' * 13 + '+' + '-' * (25 + 12 * wil) + '\n'
    ip.txt(f'\nEquality of survivor functions\n{"Wilcoxon–Breslow–Gehan" if wil else "Log-rank"} test\n\n{"":>13}|{"Observed":>10}{"Expected":>15}{"Sum of" if wil else "":>{12 * wil}}\n{abbrev(g):<13}|{"events":>10}{"events":>15}{"ranks" if wil else "":>{12 * wil}}\n' + ln)
    for l, a, b, z in zip(lv, O, Ex, U):
        ip.txt(f'{(d.value_text(g, l) or num_to_macro(l))[:12]:<13}|')
        ip.res(f'{a:>10.0f}{b:>15.2f}' + (f'{z:>12.0f}' if wil else '') + '\n')
    ip.txt(ln + f'{"Total":<13}|{O.sum():>10.0f}{Ex.sum():>15.2f}\n\n{"":>16}chi2({k - 1}) ={c:>8.2f}\n{"":>16}Pr>chi2 ={pv:>8.4f}\n')
    ip.set_r(scalars={'chi2': c, 'df': k - 1, 'p': pv})


@command('stsum')
def cmd_stsum(ip, cmd, rest, by):
    _st(ip)
    p = parse_command(rest)
    d = ip.data
    ms = ip.mark(p) & (d.cols['_st'] == 1)
    g = p.opts.get('by')
    gs = [('Total', ms)]
    if g:
        g = d.resolve(g)
        gs = [(d.value_text(g, l) or num_to_macro(l), ms & (d.cols[g] == l)) for l in np.unique(d.cols[g][ms])] + gs
    ln = '-' * 9 + '+' + '-' * 69 + '\n'
    ip.txt(f'\n{"":>9}|{"":>15}Incidence     Number of   |------ Survival time -----|\n{(g or "")[:8]:<9}| Time at risk     rate      subjects        25%       50%       75%\n' + ln)
    for i, (l, s) in enumerate(gs):
        t, t0, e = d.cols['_t'][s], d.cols['_t0'][s], d.cols['_d'][s]
        ut, n, dd, S, *_ = km(t, t0, e)
        q = [ut[S <= 1 - z + 1e-12][0] if (S <= 1 - z + 1e-12).any() else np.nan for z in (.25, .5, .75)]
        r = (t - t0).sum()
        if g and i == len(gs) - 1:
            ip.txt(ln)
        ip.txt(f'{str(l)[:8]:>8} |')
        ip.res(f'{g_fmt(r, 9):>13}{g_fmt(e.sum() / r, 8):>12}{len(t):>10}{"":>4}' + ''.join(f'{g_fmt(z, 7):>10}' for z in q) + '\n')
    ip.set_r(scalars={'risk': r, 'ir': e.sum() / r, 'N_sub': len(t), 'p25': q[0], 'p50': q[1], 'p75': q[2]})


class Cox:
    """Partial likelihood with strata, delayed entry, and Breslow or Efron ties."""

    def __init__(self, X, t, t0, e, S, efron):
        self.X, self.t, self.t0, self.e, self.S, self.efr = X - X.mean(0), t, t0, e, S, efron
        self.n, self.k = X.shape
        self.ev = []                                     # (sorted risk order, position, late entries, failures)
        for s in np.unique(S):
            I = np.flatnonzero(S == s)
            I = I[np.argsort(-t[I], kind='stable')]
            tt = t[I]
            late = bool((t0[I] > 0).any())
            for u in np.unique(tt[e[I] == 1]):
                j = np.searchsorted(-tt, -u, side='right')
                L = I[:j][t0[I[:j]] >= u] if late else None
                self.ev.append((s, u, j, L, I[:j][(tt[:j] == u) & (e[I[:j]] == 1)]))
        self.ord = {s: np.flatnonzero(S == s)[np.argsort(-t[S == s], kind='stable')] for s in np.unique(S)}

    def __call__(self, b, full=True):
        X, k = self.X, self.k
        xb = X @ b
        r = np.exp(xb)
        cum = {}
        for s, I in self.ord.items():
            Xr = X[I] * r[I][:, None]
            cum[s] = (np.cumsum(r[I]), np.cumsum(Xr, axis=0) if full else None, np.cumsum((X[I][:, :, None] * Xr[:, None, :]).reshape(len(I), k * k), axis=0) if full else None)
        ll, g, H, self.steps = 0.0, np.zeros(k), np.zeros((k, k)), []
        for s, u, j, L, F in self.ev:
            c0, c1, c2 = cum[s]
            D = len(F)
            a0, f0 = c0[j - 1] - (r[L].sum() if L is not None else 0), r[F].sum()
            ll += xb[F].sum()
            zs = [q / D for q in range(D)] if self.efr else [0.0]
            w = 1 if self.efr else D
            for z in zs:
                ll -= w * math.log(a0 - z * f0)
            if not full:
                continue
            a1, a2 = c1[j - 1], c2[j - 1].reshape(k, k)
            if L is not None and len(L):
                a1, a2 = a1 - r[L] @ X[L], a2 - (X[L] * r[L][:, None]).T @ X[L]
            f1, f2 = r[F] @ X[F], (X[F] * r[F][:, None]).T @ X[F]
            g += X[F].sum(0)
            for z in zs:
                s0, s1, s2 = a0 - z * f0, a1 - z * f1, a2 - z * f2
                mu = s1 / s0
                g -= w * mu
                H -= w * (s2 / s0 - np.outer(mu, mu))
                self.steps.append((s, u, w / s0, mu, z, F))
        return ll, g, H

    def scores(self, b):
        self(b)
        r = np.exp(self.X @ b)
        sc = np.zeros((self.n, self.k))
        for s, u, h, mu, z, F in self.steps:
            R = np.flatnonzero((self.S == s) & (self.t >= u) & (self.t0 < u))
            q = r[R] * h * np.where(np.isin(R, F), 1 - z, 1)
            sc[R] -= (self.X[R] - mu) * q[:, None]
            sc[F] += (self.X[F] - mu) / (len(F) if self.efr else 1)
        return sc


@command('stcox', 'streg')
def cmd_stcox(ip, cmd, rest, by):
    _st(ip)
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    cox = cmd == 'stcox'
    m = ip.mark(p) & (d.cols['_st'] == 1)
    _, m = build_design(ip, d, toks, m)
    vce, clv = parse_vce(p.opts)
    if clv:
        m = cluster_mask(d, clv, m)
    strat = (p.opts.get('strata', 2) or '').split() if cox else []
    for v in strat:
        m &= ~np.isnan(d.cols[d.resolve(v)])
    cols, _ = build_design(ip, d, toks, m)
    Xa, _, info = assemble(cols, m, cons=True)
    act = detect_omitted(Xa, info, cons=True)
    if cox:
        info, act, Xa = info[:-1], [j for j in act if info[j].kind != 'cons'], Xa[:, :-1]
    X = Xa[:, act]
    t, t0, e = d.cols['_t'][m], d.cols['_t0'][m], d.cols['_d'][m]
    n, k = X.shape
    gid = cluster_ids(d, clv, m)[0] if clv else None
    nf, risk = int(e.sum()), float((t - t0).sum())
    log = not p.opts.has('nolog')
    robust = vce in ('robust', 'cluster')
    sc = None
    if cox:
        if p.opts.has('exactp') or p.opts.has('exactm'):
            raise StataError('exactp and exactm are not supported in EconStat; use breslow (default) or efron', 198)
        S = grp.codes([d.cols[d.resolve(v)][m] for v in strat]) if strat else np.zeros(n, int)
        efr = p.opts.has('efron')
        L = Cox(X, t, t0, e, S, efr)
        b = np.zeros(k)
        ll0 = ll = L(b, False)[0]
        if log:
            ip.txt(f'\nIteration 0:  Log likelihood = {g_fmt(ll, 10)}\n')
        for it in range(1, 101):
            ll, g, H = L(b)
            st = np.linalg.solve(-H, g) if k else np.zeros(0)
            a = 1.0
            while a > 1e-8 and not L(b + a * st, False)[0] >= ll - 1e-10 * abs(ll):
                a /= 2
            b = b + a * st
            l2 = L(b, False)[0]
            if log:
                ip.txt(f'Iteration {it}:  Log likelihood = {g_fmt(l2, 10)}\n')
            if abs(l2 - ll) < 1e-11 * (1 + abs(ll)):
                break
        ll, g, H = L(b)
        if log:
            ip.txt(f'Refining estimates:\nIteration 0:  Log likelihood = {g_fmt(ll, 10)}\n')
        Vm = np.linalg.inv(-H)
        if robust:
            sc = L.scores(b)
        ties = any(len(q[4]) > 1 for q in L.ev)
        title = ('Stratified ' if strat else '') + 'Cox regression with ' + (('Efron' if efr else 'Breslow') + ' method for ties' if ties else 'no ties')
        th, aux, ph, eform = b, [], True, not p.opts.has('nohr')
        dist = 'cox'
    else:
        dn = p.opts.get('distribution', 1) or ''
        names_ = ('exponential', 'weibull', 'gompertz', 'lognormal', 'lnormal', 'loglogistic', 'llogistic')
        dist = next((q for q in names_ if dn and q.startswith(dn)), None)
        if dist is None:
            raise StataError('option distribution() required: exponential, weibull, gompertz, lognormal, loglogistic', 198)
        dist = {'lnormal': 'lognormal', 'llogistic': 'loglogistic'}.get(dist, dist)
        ph = dist in ('exponential', 'weibull', 'gompertz') and not p.opts.has('time')
        lt = np.log(t)

        def li(q, X_):
            """Log likelihood by observation; failures are in the ln(t) metric, as Stata reports."""
            xb, a = X_ @ q[:X_.shape[1]], q[-1]
            if dist in ('exponential', 'weibull'):
                pr = math.exp(a) if dist == 'weibull' else 1.0
                l = np.exp(xb if ph else -pr * xb)
                h = np.log(l) + (math.log(pr) + (pr - 1) * lt)
                H1, H0 = l * t ** pr, l * t0 ** pr
            elif dist == 'gompertz':
                cu = lambda z: np.exp(xb) * (np.expm1(a * z) / a if abs(a) > 1e-10 else z)
                h, H1, H0 = xb + a * t, cu(t), cu(t0)
            else:
                sg = math.exp(a)
                z, z0 = (lt - xb) / sg, (np.log(np.maximum(t0, 1e-300)) - xb) / sg
                if dist == 'lognormal':
                    H1, H0 = -spc.log_ndtr(-z), np.where(t0 > 0, -spc.log_ndtr(-z0), 0)
                    h = -0.5 * z * z - 0.5 * math.log(2 * math.pi) - a - lt + H1
                else:
                    H1, H0 = np.logaddexp(0, z), np.where(t0 > 0, np.logaddexp(0, z0), 0)
                    h = z - a - lt - H1
            return e * (h + lt) - H1 + H0

        def fit(X_):
            j = X_.shape[1]
            q = np.zeros(j + (dist != 'exponential'))
            q[j - 1] = math.log(nf / risk) if ph else math.log(risk / nf)

            def f(z):
                with np.errstate(all='ignore'):
                    return float(np.sum(li(z, X_)))
            l0 = f(q)
            for _ in range(300):
                gg = np.array([(f(q + h_) - f(q - h_)) / (2 * np.max(h_)) for h_ in np.diag(1e-6 * np.maximum(1, np.abs(q)))])
                w_, U_ = np.linalg.eigh(-num_hess(f, q))
                st_ = U_ @ ((U_.T @ gg) / np.maximum(np.abs(w_), 1e-8 * np.abs(w_).max()))
                a = 1.0
                while a > 1e-10 and not f(q + a * st_) >= l0:
                    a /= 2
                if a <= 1e-10:
                    break
                q, l1 = q + a * st_, f(q + a * st_)
                dl, l0 = l1 - l0, l1
                if dl < 1e-10 * (1 + abs(l0)) and np.max(np.abs(a * st_)) < 1e-6:
                    break
            return q, l0
        ll0 = fit(np.ones((n, 1)))[1]
        s_ = np.maximum(np.abs(X).max(0), 1e-300)
        q, ll = fit(X / s_)
        if log:
            ip.txt(f'\nConstant-only model:  Log likelihood = {g_fmt(ll0, 10)}\nFull model:           Log likelihood = {g_fmt(ll, 10)}\n')
        sf = np.r_[1 / s_, np.ones(len(q) - k)]
        th = q * sf
        Vm = np.linalg.inv(-num_hess(lambda z: float(np.sum(li(z, X / s_))), q)) * np.outer(sf, sf)
        if robust:
            sc = np.column_stack([(li(q + h_, X / s_) - li(q - h_, X / s_)) / 2e-6 for h_ in np.diag(np.full(len(q), 1e-6))]) / sf
        b = th[:k]
        aux = [] if dist == 'exponential' else [{'weibull': '/ln_p', 'gompertz': '/gamma', 'lognormal': '/lnsigma', 'loglogistic': '/lngamma'}[dist]]
        title = f'{dist.capitalize()} {"PH" if ph else "AFT"} regression'
        eform = (ph and not p.opts.has('nohr')) or (not ph and p.opts.has('tratio', 2))
    V, G = Vm, None
    if robust:
        G = int(gid.max()) + 1 if gid is not None else n
        V = sandwich(None, sc, Vm, gid) * G / (G - 1)
    nmn = [c.name for c in info]
    B, VV = full_bV(Xa.shape[1], act, b, V[:k, :k])
    if aux:
        B = np.r_[B, th[k:]]
        VV = np.zeros((len(B),) * 2)
        ix = list(act) + [len(info)]
        VV[np.ix_(ix, ix)] = V
    W, q_, pw = wald_test(B, VV, [j for j in act if info[j].kind != 'cons'])
    lr = 2 * (ll - ll0)
    chi, pch = (W, pw) if robust else (lr, sps.chi2.sf(lr, q_))
    est = posted(nmn + aux, B, VV, m, N=n, cmd='cox' if cox else dist, depvar='_t')
    est['colinfo'] = info + [None] * len(aux)
    est['scalars'].update(ll=ll, ll_0=ll0, N_sub=n, N_fail=nf, risk=risk, chi2=chi, df_m=q_, p=pch)
    est['macros'].update(vcetype='Robust' if robust else '', cmd2=cmd)
    _store_rhs(est, toks, cols, d)

    def replay(ip_):
        from .models import _eform_head
        ip_.txt(f'\n{title}\n\n{"No. of subjects =":<17}{comma_int(n):>13}{"":>22}{"Number of obs":<14}= {comma_int(n):>8}\n{"No. of failures =":<17}{comma_int(nf):>13}\n{"Time at risk    =":<17}{g_fmt(risk, 9):>13}\n')
        ip_.txt(f'{"":>52}{("Wald" if robust else "LR") + f" chi2({q_})":<14}= {chi:>8.2f}\n{"Log likelihood = " + g_fmt(ll, 10).strip():<52}{"Prob > chi2":<14}= {pch:>8.4f}\n\n')
        if clv:
            ip_.txt(f'{f"(Std. err. adjusted for {comma_int(G)} clusters in {clv})":>78}\n')
        c = len(info)
        e1 = {**est, 'names': nmn, 'b': B[:c], 'V': VV[:c, :c], 'colinfo': info}
        coef_table(ip_, e1, 'z', robust='Robust' if robust else None, eform=eform, colhead=_eform_head('Haz. ratio' if ph else 'Time ratio', True) if eform else None)
        if aux:
            a, s = th[-1], math.sqrt(V[-1, -1])
            z = sps.norm.ppf(.5 + ip_.level / 200)

            def ln(nm, c_, se, lo, hi, tt=True):
                ip_.txt(f'{nm:>12} |')
                ip_.res(f'{g_fmt(c_, 9):>11}{g_fmt(se, 9):>11}' + (f'{c_ / se:>9.2f}{2 * sps.norm.sf(abs(c_ / se)):>8.3f}' if tt else ' ' * 17) + f'{g_fmt(lo, 9):>13}{g_fmt(hi, 9):>12}\n')
            ln(aux[0], a, s, a - z * s, a + z * s)
            if dist != 'gompertz':
                x = math.exp(a)
                ip_.txt('-' * 13 + '+' + '-' * 64 + '\n')
                ln({'weibull': 'p', 'lognormal': 'sigma', 'loglogistic': 'gamma'}[dist], x, x * s, math.exp(a - z * s), math.exp(a + z * s), False)
                if dist == 'weibull':
                    ln('1/p', 1 / x, s / x, math.exp(-a - z * s), math.exp(-a + z * s), False)
            ip_.txt('-' * 78 + '\n')
        if not cox and ph and eform:
            ip_.txt('Note: _cons estimates baseline hazard.\n')
    est['replay'] = replay

    def pred(ip_, kind, m_):
        dd = ip_.data
        mp = {c: v for c, v in zip(nmn, B)}
        xb = np.zeros(dd.n)
        for c in build_design(ip_, dd, toks, np.ones(dd.n, bool))[0]:
            if mp.get(c.name):
                xb = xb + mp[c.name] * c.values
        c0 = mp.get('_cons', 0.0)
        if kind == 'xb':
            return xb + c0
        if ph and kind in (None, '', 'hr') and cox or kind == 'hr':
            return np.exp(xb)
        out = np.full(dd.n, np.nan)
        if cox:
            r = np.exp(X @ b)
            ch = np.zeros(n)
            for s in np.unique(S):
                I = S == s
                ut = np.unique(t[I & (e == 1)])
                h = np.array([np.sum(I & (t == u) & (e == 1)) / np.sum(r[I & (t >= u) & (t0 < u)]) for u in ut])
                ch[I] = np.r_[0, np.cumsum(h)][np.searchsorted(ut, t[I], side='right')]
            v = {'basesurv': np.exp(-ch), 'basechazard': ch, 'basec': ch, 'mgale': e - r * ch, 'csnell': r * ch}.get(kind)
            if v is None:
                raise StataError(f'predict option {kind} not supported after stcox', 198)
            out[m] = v
            return out
        xb, a, tt = xb + c0, th[-1] if aux else 0.0, dd.cols['_t']
        pr = math.exp(a) if dist == 'weibull' else 1.0
        if kind in (None, '', 'median'):
            if dist in ('lognormal', 'loglogistic'):
                return np.exp(xb)
            if dist in ('weibull', 'exponential'):
                return (math.log(2) * np.exp(-xb if ph else pr * xb)) ** (1 / pr)
            return np.log1p(math.log(2) * a * np.exp(-xb)) / a
        if kind in ('surv', 'csurv', 'csnell'):
            if dist in ('exponential', 'weibull'):
                H1 = np.exp(xb if ph else -pr * xb) * tt ** pr
            elif dist == 'gompertz':
                H1 = np.exp(xb) * np.expm1(a * tt) / a
            else:
                z = (np.log(tt) - xb) / math.exp(a)
                H1 = -spc.log_ndtr(-z) if dist == 'lognormal' else np.logaddexp(0, z)
            return H1 if kind == 'csnell' else np.exp(-H1)
        raise StataError(f'predict option {kind} not supported after streg', 198)
    est['predict'] = pred

    def estat(ip_, sub, pp):
        if sub.startswith('con') and cox:
            r = X @ b
            tot = conc = tie = 0
            for i in np.flatnonzero(e == 1):
                J = (t > t[i]) | ((t == t[i]) & (e == 0))
                tot += J.sum()
                conc += np.sum(r[i] > r[J])
                tie += np.sum(r[i] == r[J])
            c = (conc + tie / 2) / tot
            ip_.txt(f"\n  Harrell's C concordance statistic\n\n   Number of comparison pairs (P) = {comma_int(int(tot))}\n   Number of orderings as expected (E) = {comma_int(int(conc))}\n   Number of tied predictions (T) = {comma_int(int(tie))}\n\n         Harrell's C = (E + T/2) / P = {c:>8.4f}\n                           Somers' D = {2 * c - 1:>8.4f}\n")
            ip_.set_r(scalars={'C': c, 'D': 2 * c - 1})
        elif sub.startswith('ph') and cox:
            r = np.exp(X @ b)
            ii = np.flatnonzero(e == 1)
            R = []
            for i in ii:
                J = (S == S[i]) & (t >= t[i]) & (t0 < t[i])
                R.append(X[i] - (r[J] @ X[J]) / r[J].sum())
            R, T_ = np.array(R), t[ii]
            fn, lab = (np.log(T_), 'Log(t)') if pp.opts.has('log') else ((sps.rankdata(T_), 'Rank(t)') if pp.opts.has('rank') else (T_, 'Analysis time'))
            gc = fn - fn.mean()
            D = len(T_)
            sr = R @ Vm * D
            ln = '-' * 13 + '+' + '-' * 46 + '\n'
            ip_.txt(f'\nTest of proportional-hazards assumption\n\nTime function: {lab}\n' + '-' * 60 + '\n')
            if pp.opts.has('detail', 1):
                ip_.txt(f'{"":>12} |{"rho":>10}{"chi2":>13}{"df":>9}   Prob>chi2\n' + ln)
                for j, a in enumerate(act):
                    c = (gc @ sr[:, j]) ** 2 / (D * Vm[j, j] * (gc @ gc))
                    ip_.txt(f'{abbrev(nmn[a]):>12} |')
                    ip_.res(f'{np.corrcoef(fn, sr[:, j])[0, 1]:>10.5f}{c:>13.2f}{1:>9}{sps.chi2.sf(c, 1):>12.4f}\n')
                ip_.txt(ln)
            u = R.T @ gc
            c = D * u @ Vm @ u / (gc @ gc)
            ip_.txt(f'{"Global test":>12} |{"":>10}{c:>13.2f}{k:>9}{sps.chi2.sf(c, k):>12.4f}\n' + '-' * 60 + '\n')
            ip_.set_r(scalars={'chi2': c, 'df': k, 'p': sps.chi2.sf(c, k)})
        else:
            raise StataError(f'estat {sub} not valid', 321)
    est['estat'] = estat
    ip.set_estimation(est)
    replay(ip)
