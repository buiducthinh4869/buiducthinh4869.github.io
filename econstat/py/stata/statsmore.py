"""More statistics: rank correlations, variance and distribution tests, proportions, centiles, power and multivariate analysis."""
import math
import re

import numpy as np
from scipy import stats as sps
from scipy import special as spc

from . import expr as E
from .data import Data
from .errors import StataError
from .estim import parse_vce, cluster_ids, cluster_mask, get_weights
from .fmt import g_fmt, comma_int, abbrev, num_to_macro
from .interp import command
from .lang import posted
from .syntax import parse_command, split_top, Options, parse_numlist


def _x(ip, p, v):
    d = ip.data
    x = d.cols[d.resolve(v)][ip.mark(p)]
    return x[~np.isnan(x)]


def with_data(ip, cols, f):
    """Run f() on a temporary dataset built from {name: values}."""
    old = ip.data
    d = Data()
    d.set_obs(len(next(iter(cols.values()))))
    for k, v in cols.items():
        d.add_var(k, np.asarray(v, float), 'double')
    ip.data = d
    try:
        return f()
    finally:
        ip.data = old


# ================================================================ rank correlation
@command('spearman', 'ktau')
def cmd_spearman(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    m = ip.mark(p)
    X = [d.cols[v] for v in vs]
    if not p.opts.has('pw'):
        for x in X:
            m &= ~np.isnan(x)
    k = len(vs)
    C, P, N, S = np.eye(k), np.zeros((k, k)), np.zeros((k, k)), np.zeros((k, k))
    for i in range(k):
        for j in range(i):
            s = m & ~np.isnan(X[i]) & ~np.isnan(X[j])
            a, b = X[i][s], X[j][s]
            n = len(a)
            if cmd == 'spearman':
                r = np.corrcoef(sps.rankdata(a), sps.rankdata(b))[0, 1]
                pv = 2 * sps.t.sf(abs(r) * math.sqrt((n - 2) / max(1 - r * r, 1e-300)), n - 2)
            else:
                sc = np.sum(np.sign(a[:, None] - a) * np.sign(b[:, None] - b)) / 2
                ta, tb = np.unique(a, return_counts=True)[1].astype(float), np.unique(b, return_counts=True)[1].astype(float)
                n0 = n * (n - 1) / 2
                r = sc / math.sqrt((n0 - np.sum(ta * (ta - 1)) / 2) * (n0 - np.sum(tb * (tb - 1)) / 2))
                v = (n * (n - 1) * (2 * n + 5) - np.sum(ta * (ta - 1) * (2 * ta + 5)) - np.sum(tb * (tb - 1) * (2 * tb + 5))) / 18
                v += np.sum(ta * (ta - 1) * (ta - 2)) * np.sum(tb * (tb - 1) * (tb - 2)) / (9 * n * (n - 1) * (n - 2)) if n > 2 else 0
                v += np.sum(ta * (ta - 1)) * np.sum(tb * (tb - 1)) / (2 * n * (n - 1))
                pv = min(1, 2 * sps.norm.sf((abs(sc) - 1) / math.sqrt(v)))
                S[i, j] = sc
                taua = sc / n0
            C[i, j] = C[j, i] = r
            P[i, j] = P[j, i] = pv
            N[i, j] = N[j, i] = n
    if k == 2:
        nm = f'{vs[0]} and {vs[1]}'
        if cmd == 'spearman':
            ip.txt(f"\nNumber of observations = {comma_int(int(N[1, 0])):>6}\n        Spearman's rho = {C[1, 0]:>9.4f}\n\nTest of H0: {nm} are independent\n    Prob = {P[1, 0]:.4f}\n")
        else:
            ties = '   (corrected for ties)' if len(ta) < n or len(tb) < n else ''
            ip.txt(f"\nNumber of obs   = {int(N[1, 0]):>7}\nKendall's tau-a = {taua:>12.4f}\nKendall's tau-b = {C[1, 0]:>12.4f}\nKendall's score = {S[1, 0]:>7.0f}\n    SE of score = {math.sqrt(v):>11.3f}{ties}"
                   f'\n\nTest of H0: {nm} are independent\n     Prob > |z| = {P[1, 0]:>12.4f}  (continuity corrected)\n')
    else:
        from .cmds_stats import _corr_table
        st = p.opts.get('star')
        sig = 'p' in (p.opts.get('stats') or '').split()
        ip.txt(f'(obs={comma_int(int(N.max()))})\n\n')
        _corr_table(ip, vs, C, P if st or sig else None, float(st) if st else None, sig=sig)
    ip.set_r(scalars={'N': N[1, 0], ('rho' if cmd == 'spearman' else 'tau_b'): C[1, 0], 'p': P[1, 0], **({'score': S[1, 0], 'tau_a': taua} if cmd == 'ktau' else {})},
             matrices={('Rho' if cmd == 'spearman' else 'Tau_b'): E.Matrix(C, vs, vs), 'P': E.Matrix(P, vs, vs)})


# ================================================================ variances and distributions
@command('sdtest', 'robvar')
def cmd_sdtest(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    body = p.body.strip()

    def row(nm, x):
        n, m_, s = len(x), x.mean(), x.std(ddof=1)
        t = sps.t.ppf(0.5 + ip.level / 200, n - 1)
        se = s / math.sqrt(n)
        ip.txt(f'{abbrev(nm, 8):>8} |')
        ip.res(f'{comma_int(n):>8}{g_fmt(m_, 9):>12}{g_fmt(se, 9):>12}{g_fmt(s, 9):>12}{g_fmt(m_ - t * se, 9):>13}{g_fmt(m_ + t * se, 9):>12}\n')

    def head(t):
        ip.txt(f'\n{t}\n' + '-' * 78 + f'\n{"Group" if p.opts.has("by") else "Variable":>8} |     Obs        Mean    Std. err.   Std. dev.   [{ip.level:g}% conf. interval]\n' + '-' * 9 + '+' + '-' * 68 + '\n')
    m = re.match(r'^(\S+)\s*==\s*(\S+)$', body)
    if m and cmd == 'sdtest':
        x = _x(ip, p, m.group(1))
        nm = d.resolve(m.group(1))
        if not d.has(m.group(2)):
            s0 = float(ip.eval_scalar(m.group(2)))
            head('One-sample test of variance')
            row(nm, x)
            n = len(x)
            c = (n - 1) * x.var(ddof=1) / s0 ** 2
            pl, pu = sps.chi2.cdf(c, n - 1), sps.chi2.sf(c, n - 1)
            z = g_fmt(s0).strip()
            ip.txt('-' * 78 + f'\n{f"    sd = sd({nm})":<56}c = chi2 = {c:>9.4f}\n{f"H0: sd = {z}":<48}Degrees of freedom = {n - 1:>8}\n\n'
                   + f'     Ha: sd < {z:<14}Ha: sd != {z:<16}Ha: sd > {z}\n  Pr(C < c) = {pl:.4f}         2*Pr(C {"<" if pl < pu else ">"} c) = {2 * min(pl, pu):.4f}         Pr(C > c) = {pu:.4f}\n')
            ip.set_r(scalars={'N': n, 'sd': x.std(ddof=1), 'chi2': c, 'df': n - 1, 'p_l': pl, 'p_u': pu, 'p': 2 * min(pl, pu)})
            return
        a, b, names = x, _x(ip, p, m.group(2)), (nm, d.resolve(m.group(2)))
    else:
        v, g = d.resolve(body), d.resolve(p.opts.get('by') or '')
        s = ip.mark(p) & ~np.isnan(d.cols[v]) & ~np.isnan(d.cols[g])
        x, gv = d.cols[v][s], d.cols[g][s]
        lv = np.unique(gv)
        if cmd == 'robvar':
            return _robvar(ip, d, v, g, x, gv, lv)
        if len(lv) != 2:
            raise StataError(f'{"more than 2 groups found, only 2 allowed" if len(lv) > 2 else "1 group found, 2 required"}', 420)
        a, b = x[gv == lv[0]], x[gv == lv[1]]
        names = tuple(d.value_text(g, l) or num_to_macro(l) for l in lv)
    head('Variance ratio test')
    row(names[0], a)
    row(names[1], b)
    ip.txt('-' * 9 + '+' + '-' * 68 + '\n')
    row('Combined', np.r_[a, b])
    f = a.var(ddof=1) / b.var(ddof=1)
    d1, d2 = len(a) - 1, len(b) - 1
    pl, pu = sps.f.cdf(f, d1, d2), sps.f.sf(f, d1, d2)
    p2 = 2 * min(pl, pu)
    ip.txt('-' * 78 + '\n' + f'    ratio = sd({names[0]}) / sd({names[1]})'.ljust(63) + f'f = {f:>9.4f}\n{"H0: ratio = 1":<48}Degrees of freedom = {d1}, {d2}\n\n'
           + f'    Ha: ratio < 1               Ha: ratio != 1                 Ha: ratio > 1\n  Pr(F < f) = {pl:.4f}         2*Pr(F {"<" if pl < pu else ">"} f) = {p2:.4f}           Pr(F > f) = {pu:.4f}\n')
    ip.set_r(scalars={'N_1': len(a), 'N_2': len(b), 'F': f, 'df_1': d1, 'df_2': d2, 'p_l': pl, 'p_u': pu, 'p': p2, 'sd_1': a.std(ddof=1), 'sd_2': b.std(ddof=1)})


def _robvar(ip, d, v, g, x, gv, lv):
    from .cmds_data import _stata_pctile
    ip.txt(f'\n{"":>12}|{"Summary of " + (d.varlab.get(v) or v):^36}\n{abbrev(d.varlab.get(g) or g, 11):>11} |{"Mean":>12}{"Std. dev.":>12}{"Freq.":>12}\n' + '-' * 12 + '+' + '-' * 36 + '\n')
    for l in lv:
        q = x[gv == l]
        ip.txt(f'{(d.value_text(g, l) or num_to_macro(l))[:11]:>11} |')
        ip.res(f'{g_fmt(q.mean(), 8):>12}{g_fmt(q.std(ddof=1), 8):>12}{len(q):>12}\n')
    ip.txt('-' * 12 + '+' + '-' * 36 + f'\n{"Total":>11} |{g_fmt(x.mean(), 8):>12}{g_fmt(x.std(ddof=1), 8):>12}{len(x):>12}\n\n')
    out = {}
    for nm, f in (('W0', np.mean), ('W50', lambda q: _stata_pctile(q, 50)), ('W10', lambda q: sps.trim_mean(q, 0.05))):
        w = sps.f_oneway(*[np.abs(x[gv == l] - f(x[gv == l])) for l in lv])
        ip.txt(f'{nm:<4}= {w.statistic:>9.7g}   df({len(lv) - 1}, {len(x) - len(lv)})     Pr > F = {w.pvalue:.8f}\n\n')
        out[nm.lower()], out['p_' + nm.lower()] = w.statistic, w.pvalue
    ip.set_r(scalars={'N': len(x), 'df_1': len(lv) - 1, 'df_2': len(x) - len(lv), **out})


@command('ksmirnov')
def cmd_ksmirnov(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    one = '=' in p.body
    if one:
        v, ex = p.body.split('=', 1)
        v = d.resolve(v.strip())
        m = ip.mark(p) & ~np.isnan(d.cols[v])
        F = np.asarray(E.eval_expr(ex, E.Ctx(ip, d)), float) * np.ones(d.n)
        F = F[m][np.argsort(d.cols[v][m], kind='stable')]
        n = neff = len(F)
        up, dn = np.max(np.arange(1, n + 1) / n - F), np.min(np.arange(n) / n - F)
        labs = (v, 'Cumulative')
        ip.txt(f'\nOne-sample Kolmogorov–Smirnov test against theoretical distribution\n           {ex.strip()}\n\n')
    else:
        v, g = d.resolve(p.body.strip()), d.resolve(p.opts.get('by') or '')
        m = ip.mark(p) & ~np.isnan(d.cols[v]) & ~np.isnan(d.cols[g])
        x, gv = d.cols[v][m], d.cols[g][m]
        lv = np.unique(gv)
        if len(lv) != 2:
            raise StataError('by() must identify exactly two groups', 420)
        a, b = np.sort(x[gv == lv[0]]), np.sort(x[gv == lv[1]])
        z = np.unique(x)
        df = np.searchsorted(b, z, side='right') / len(b) - np.searchsorted(a, z, side='right') / len(a)
        up, dn = max(df.max(), 0), min(df.min(), 0)
        neff = len(a) * len(b) / (len(a) + len(b))
        labs = tuple(d.value_text(g, l) or num_to_macro(l) for l in lv)
        ip.txt('\nTwo-sample Kolmogorov–Smirnov test for equality of distribution functions\n\n')
    D = max(up, -dn)
    p1, p2 = math.exp(-2 * neff * up ** 2), math.exp(-2 * neff * dn ** 2)
    pc = float(sps.kstwobign.sf(math.sqrt(neff) * D))
    ip.txt(f'{"Smaller group":<20}{"D":>8}{"p-value":>12}\n' + '-' * 41 + f'\n{labs[0][:18]:<20}{up:>8.4f}{p1:>12.3f}\n{labs[1][:18]:<20}{dn:>8.4f}{p2:>12.3f}\n{"Combined K-S":<20}{D:>8.4f}{pc:>12.3f}\n')
    if not one and p.opts.has('exact'):
        ip.txt(f"\nExact p-value = {sps.ks_2samp(a, b, method='exact').pvalue:.4f}\n")
    ip.set_r(scalars={'D_1': up, 'D_2': dn, 'D': D, 'p_1': p1, 'p_2': p2, 'p': pc})


@command('sfrancia')
def cmd_sfrancia(ip, cmd, rest, by):
    p = parse_command(rest)
    ip.txt("\n                  Shapiro–Francia W' test for normal data\n\n    Variable |       Obs       W'          V'        z       Prob>z\n" + '-' * 13 + '+' + '-' * 54 + '\n')
    for v in ip.data.expand_varlist(split_top(p.body)):
        x = np.sort(_x(ip, p, v))
        n = len(x)
        m = spc.ndtri((np.arange(1, n + 1) - 0.375) / (n + 0.25))
        W = np.corrcoef(x, m)[0, 1] ** 2
        u = math.log(n)
        w2 = math.log(u)
        mu, sg = -1.2725 + 1.0521 * (w2 - u), 1.0308 - 0.26758 * (w2 + 2 / u)
        z = (math.log(1 - W) - mu) / sg
        V = (1 - W) / math.exp(mu)
        ip.txt(f'{abbrev(v):>12} |')
        ip.res(f'{comma_int(n):>10}{W:>11.5f}{V:>12.3f}{z:>10.3f}{sps.norm.sf(z):>12.5f}\n')
        ip.set_r(scalars={'N': n, 'W': W, 'V': V, 'z': z, 'p': sps.norm.sf(z)})


@command('median')
def cmd_median(ip, cmd, rest, by):
    from .cmds_data import _stata_pctile
    p = parse_command(rest)
    d = ip.data
    v, g = d.resolve(p.body.strip()), d.resolve(p.opts.get('by') or '')
    m = ip.mark(p) & ~np.isnan(d.cols[v]) & ~np.isnan(d.cols[g])
    x, gv = d.cols[v][m], d.cols[g][m]
    md = _stata_pctile(x, 50)
    lv = np.unique(gv)
    T = np.array([[np.sum((gv == l) & (x <= md)) for l in lv], [np.sum((gv == l) & (x > md)) for l in lv]])
    c, pv, df, _ = sps.chi2_contingency(T, correction=False)
    ln = '-' * 10 + '+' + '-' * (10 * len(lv) + 1) + '+' + '-' * 10 + '\n'
    ip.txt(f'\nMedian test\n\n{"Greater":>9} |\n{"than the":>9} |{abbrev(d.varlab.get(g) or g, 20):^{10 * len(lv)}}\n{"median":>9} |' + ''.join(f'{(d.value_text(g, l) or num_to_macro(l))[:9]:>10}' for l in lv) + f' |{"Total":>10}\n' + ln)
    for nm, r in zip(('no', 'yes'), T):
        ip.txt(f'{nm:>9} |' + ''.join(f'{q:>10}' for q in r) + f' |{r.sum():>10}\n')
    ip.txt(ln + f'{"Total":>9} |' + ''.join(f'{q:>10}' for q in T.sum(0)) + f' |{T.sum():>10}\n\n{"":>10}Pearson chi2({df}) = {c:>8.4f}   Pr = {pv:.3f}\n')
    r = {'chi2': c, 'p': pv, 'N': T.sum(), 'groups': len(lv)}
    if len(lv) == 2:
        c2, pv2, _, _ = sps.chi2_contingency(T, correction=True)
        ip.txt(f'\n   Continuity corrected:\n{"":>10}Pearson chi2(1) = {c2:>8.4f}   Pr = {pv2:.3f}\n')
        r.update(chi2_cc=c2, p_cc=pv2)
    ip.set_r(scalars=r)


@command('bitest', 'bitesti')
def cmd_bitest(ip, cmd, rest, by):
    p = parse_command(rest)
    nm = ''
    if cmd == 'bitesti':
        n, k, p0 = [float(q) for q in p.body.split()[:3]]
        k = k if k >= 1 or k == 0 else round(k * n)
    else:
        m = re.match(r'^(\S+)\s*==\s*(.+)$', p.body.strip())
        nm, p0 = ip.data.resolve(m.group(1)), float(ip.eval_scalar(m.group(2)))
        x = _x(ip, p, nm)
        n, k = len(x), np.sum(x != 0)
    n, k = int(n), int(k)
    B = sps.binom(n, p0)
    up, lo = B.sf(k - 1), B.cdf(k)
    allp = B.pmf(np.arange(n + 1))
    two = min(1.0, allp[allp <= allp[k] * (1 + 1e-7)].sum())
    ip.txt(f'\nBinomial probability test\n\n{"Variable" if nm else "":>12} |{"N":>8}   Observed k   Expected k   Assumed p   Observed p\n' + '-' * 13 + '+' + '-' * 58 + f'\n{abbrev(nm):>12} |')
    ip.res(f'{n:>8}{k:>12}{g_fmt(n * p0, 9):>14}{p0:>14.5f}{k / n:>12.5f}\n')
    ip.txt(f'\n  {f"Pr(k >= {k})":<22} = {up:.6f}  (one-sided test)\n  {f"Pr(k <= {k})":<22} = {lo:.6f}  (one-sided test)\n  {"Pr(two-sided)":<22} = {two:.6f}  (two-sided test)\n')
    ip.set_r(scalars={'N': n, 'P_p': p0, 'k': k, 'p_l': lo, 'p_u': up, 'p': two})


@command('ttesti', 'sdtesti', 'tabi', 'prtesti', 'cci', 'csi')
def cmd_immediate(ip, cmd, rest, by):
    p = parse_command(rest)
    if cmd == 'tabi':
        r, c = [], []
        for i, a in enumerate(p.body.split('\\'), 1):
            for j, q in enumerate(a.split(), 1):
                r += [i] * int(float(q))
                c += [j] * int(float(q))
        with_data(ip, {'row': r, 'col': c}, lambda: ip.dispatch('tabulate row col, ' + (p.opts.raw or 'chi2')))
        return
    a = [float(q) if q != '.' else 0.0 for q in p.body.split()]

    def fake(n, m, s):
        z = np.arange(int(n), dtype=float)
        return m + s * (z - z.mean()) / z.std(ddof=1)

    def ones(n, q):
        k = int(q) if p.opts.has('count') or q > 1 else int(round(n * q))
        return np.r_[np.ones(k), np.zeros(int(n) - k)]
    two = lambda x, y: {'x': np.r_[x, y], 'group': np.r_[np.ones(len(x)), 2 * np.ones(len(y))]}
    if cmd in ('ttesti', 'sdtesti'):
        base = cmd[:-1]
        if len(a) == 4:
            with_data(ip, {'x': fake(*a[:3])}, lambda: ip.dispatch(f'{base} x == {a[3]!r}'))
        else:
            o = (' unequal' if p.opts.has('unequal', 3) else '') + (' welch' if p.opts.has('welch') else '')
            with_data(ip, two(fake(*a[:3]), fake(*a[3:6])), lambda: ip.dispatch(f'{base} x, by(group){o}'))
        return
    if cmd == 'prtesti':
        if len(a) == 3:
            with_data(ip, {'x': ones(a[0], a[1])}, lambda: ip.dispatch(f'prtest x == {a[2]!r}'))
        else:
            with_data(ip, two(ones(a[0], a[1]), ones(a[2], a[3])), lambda: ip.dispatch('prtest x, by(group)'))
        return
    A, B, C, D = a[:4]
    N = A + B + C + D
    z = sps.norm.ppf(0.5 + ip.level / 200)
    chi = N * (A * D - B * C) ** 2 / ((A + B) * (C + D) * (A + C) * (B + D))
    ln = '-' * 17 + '+' + '-' * 24 + '+' + '-' * 24 + '\n'
    ip.txt(f'\n{"":>17}|   Exposed   Unexposed  |      Total\n' + ln + f'{"Cases":>16} |{A:>10.0f}{B:>12.0f}  |{A + B:>11.0f}\n{"Noncases" if cmd == "csi" else "Controls":>16} |{C:>10.0f}{D:>12.0f}  |{C + D:>11.0f}\n' + ln + f'{"Total":>16} |{A + C:>10.0f}{B + D:>12.0f}  |{N:>11.0f}\n\n')
    r = {'chi2': chi, 'p': sps.chi2.sf(chi, 1), 'or': A * D / (B * C)}
    so = math.sqrt(1 / A + 1 / B + 1 / C + 1 / D)
    ip.txt(f'{"":>17}|      Point estimate    |    [{ip.level:g}% conf. interval]\n' + ln)
    if cmd == 'csi':
        r1, r0 = A / (A + C), B / (B + D)
        rr = r1 / r0
        sr = math.sqrt(C / (A * (A + C)) + D / (B * (B + D)))
        sd = math.sqrt(r1 * (1 - r1) / (A + C) + r0 * (1 - r0) / (B + D))
        ip.txt(f'{"Risk difference":>16} |{r1 - r0:>16.7g}        |{r1 - r0 - z * sd:>11.7g}{r1 - r0 + z * sd:>12.7g}\n{"Risk ratio":>16} |{rr:>16.7g}        |{rr * math.exp(-z * sr):>11.7g}{rr * math.exp(z * sr):>12.7g}\n')
        r.update(rd=r1 - r0, rr=rr)
    ip.txt(f'{"Odds ratio":>16} |{r["or"]:>16.7g}        |{r["or"] * math.exp(-z * so):>11.7g}{r["or"] * math.exp(z * so):>12.7g} (Woolf)\n' + ln + f'{"":>20}chi2(1) = {chi:>8.2f}  Pr>chi2 = {r["p"]:.4f}\n')
    ip.set_r(scalars=r)


# ================================================================ proportion / ratio / total / centile
@command('proportion', 'ratio', 'total')
def cmd_total(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    _, clv = parse_vce(p.opts)
    m = ip.mark(p)
    w, wt = get_weights(ip, p, d)
    if clv:
        m = cluster_mask(d, clv, m)
    over = p.opts.get('over')
    if over:
        ov = d.resolve(over.replace('i.', '').replace(',', ' ').split()[0])
        m &= ~np.isnan(d.cols[ov])
    specs = []
    if cmd == 'ratio':
        for t in split_top(re.sub(r'\s*/\s*', '/', p.body)):
            t = t.strip('()')
            nm, t = t.split(':') if ':' in t else (None, t)
            a, b = [d.resolve(q.strip()) for q in t.split('/')]
            m &= ~np.isnan(d.cols[a]) & ~np.isnan(d.cols[b])
            specs.append(((nm or f'_ratio_{len(specs) + 1}').strip(), a, b))
    else:
        vs = d.expand_varlist([q.replace('i.', '') for q in split_top(p.body)])
        for v in vs:
            m &= ~np.isnan(d.cols[v])
    if w is not None:
        m &= ~np.isnan(w)
    n = int(m.sum())
    W = np.ones(n) if w is None else w[m]
    N = int(W.sum()) if wt == 'fweight' else n
    grpv = d.cols[ov][m] if over else None
    names, show, L, b = [], [], [], []

    def add(nm, head, lab, val, inf):
        names.append(nm)
        show.append((head, lab))
        b.append(val)
        L.append(inf)
    for l in (np.unique(grpv) if over else [None]):
        s = np.ones(n) if l is None else (grpv == l).astype(float)
        ot = '' if l is None else f'@{num_to_macro(l)}.{ov}'
        ol = '' if l is None else (d.value_text(ov, l) or num_to_macro(l))
        if cmd == 'total':
            for v in vs:
                x = d.cols[v][m] * s
                add(('c.' if ot else '') + v + ot, v if ot else None, ol or v, W @ x, x)
        elif cmd == 'ratio':
            for nm, a, c in specs:
                x, z = d.cols[a][m] * s, d.cols[c][m] * s
                r = (W @ x) / (W @ z)
                add(nm + ot, nm if ot else None, ol or nm, r, (x - r * z) / (W @ z))
        else:
            for v in vs:
                x = d.cols[v][m]
                for q in np.unique(x):
                    r = (W @ ((x == q) * s)) / (W @ s)
                    add(f'{num_to_macro(q)}.{v}{ot}', v, ((d.value_text(v, q) or num_to_macro(q)) + (' ' + ol if ol else '')), r, ((x == q) - r) * s / (W @ s))
    L = np.column_stack(L)
    G = None
    if clv:
        gid, _ = cluster_ids(d, clv, m)
        G = int(gid.max()) + 1
        S = np.zeros((G, L.shape[1]))
        np.add.at(S, gid, L * W[:, None])
        S = S - S.mean(0)
        V = S.T @ S * G / (G - 1)
    elif wt == 'fweight':
        Q = L - (W @ L) / N
        V = (Q * W[:, None]).T @ Q * N / (N - 1)
    else:
        Q = L * W[:, None]
        Q = Q - Q.mean(0)
        V = Q.T @ Q * n / (n - 1)
    df = (G - 1) if G else N - 1
    b = np.array(b)
    est = posted(names, b, V, m, df_r=df, N=N, cmd=cmd)

    def replay(ip_):
        t = {'proportion': 'Proportion estimation', 'ratio': 'Ratio estimation', 'total': 'Total estimation'}[cmd]
        ip_.txt(f'\n{t:<38}{"Number of obs = " + comma_int(N):>27}\n\n')
        for nm, a, c in specs:
            ip_.txt(f'  {nm:>12}: {a}/{c}\n')
        logit = cmd == 'proportion'
        lin = G or wt == 'pweight' or cmd == 'ratio'
        tq = sps.t.ppf(0.5 + ip_.level / 200, df)
        ip_.txt('-' * 65 + f'\n{"":>13}|{"Linearized" if lin else "":>23}{"Logit" if logit else "":>19}\n{"":>13}|{cmd.capitalize():>11}  {"std. err." if lin else "Std. err."}     [{ip_.level:g}% conf. interval]\n' + '-' * 13 + '+' + '-' * 51 + '\n')
        last = None
        for (hd, lab), q, s in zip(show, b, np.sqrt(np.diag(V))):
            if hd and hd != last:
                ip_.txt(f'{abbrev(hd):>12} |\n')
                last = hd
            lo, hi = q - tq * s, q + tq * s
            if logit:
                lo = hi = np.nan
                if 0 < q < 1:
                    g = math.log(q / (1 - q))
                    e = tq * s / (q * (1 - q))
                    lo, hi = spc.expit(g - e), spc.expit(g + e)
            ip_.txt(f'{lab[:12]:>12} |')
            ip_.res(f'{g_fmt(q, 9):>11}{g_fmt(s, 9):>11}{g_fmt(lo, 9):>16}{g_fmt(hi, 9):>12}\n')
        ip_.txt('-' * 65 + '\n')
    est['replay'] = replay
    ip.set_estimation(est)
    replay(ip)


@command('centile')
def cmd_centile(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    cs = parse_numlist(p.opts.get('centile', 1) or '50')
    al = (1 - ip.level / 100) / 2
    nrm = p.opts.has('normal')
    ip.txt(f'\n{"":>13}|{"Normal, based on observed centiles" if nrm else "Binom. interp.":>58}\n{"Variable":>12} |{"Obs":>8}  Percentile    Centile        [{ip.level:g}% conf. interval]\n' + '-' * 13 + '+' + '-' * 61 + '\n')
    r = {}
    for v in vs:
        x = np.sort(_x(ip, p, v))
        n = len(x)

        def val(t):
            k = int(math.floor(t))
            return x[0] if k < 1 else (x[-1] if k >= n else x[k - 1] + (t - k) * (x[k] - x[k - 1]))
        for i, c in enumerate(cs):
            q = c / 100
            k = int(math.floor((n + 1) * q))
            C = val((n + 1) * q)
            if nrm:
                se = math.sqrt(q * (1 - q)) / (math.sqrt(n) * sps.norm.pdf(C, x.mean(), x.std(ddof=1)))
                lo, hi = C + spc.ndtri(al) * se, C - spc.ndtri(al) * se
            else:
                j = np.arange(n + 1)
                cdf, sf = sps.binom.cdf(j, n, q), sps.binom.sf(j - 1, n, q)
                R = int(np.searchsorted(cdf, al, side='right'))
                p0 = cdf[R - 1] if R else 0.0
                lo = val(R + (al - p0) / (cdf[R] - p0))
                s = int(np.flatnonzero(sf <= al)[0]) if (sf <= al).any() else n + 1
                q0 = sf[s] if s <= n else 0.0
                hi = val(s - (al - q0) / (sf[s - 1] - q0))
            ip.txt(f'{abbrev(v) if i == 0 else "":>12} |')
            ip.res(f'{comma_int(n) if i == 0 else "":>8}{g_fmt(c, 6):>12}{g_fmt(C, 9):>12}{g_fmt(lo, 9):>16}{g_fmt(hi, 9):>12}{"*" if (k < 1 or k >= n) else ""}\n')
            r.update({f'c_{i + 1}': C, f'lb_{i + 1}': lo, f'ub_{i + 1}': hi})
    ip.set_r(scalars={'N': n, 'n_cent': len(cs), **r})


# ================================================================ power
@command('power', 'sampsi')
def cmd_power(ip, cmd, rest, by):
    from scipy.optimize import brentq
    cc = cmd == 'sampsi' or ' continuity' in rest.replace(',', ' ')
    if cmd == 'sampsi':
        cc = 'nocont' not in rest
        p = parse_command(rest)
        g = p.opts.get
        t = ('twomeans ' if g('sd1', 3) else 'twoproportions ') + p.body + ', ' + (f'sd1({g("sd1", 3)}) sd2({g("sd2", 3) or g("sd1", 3)}) knownsds ' if g('sd1', 3) else '')
        rest = t + (f'n1({g("n1")}) n2({g("n2") or g("n1")})' if g('n1') else f'power({g("power", 1) or 0.9})' + (f' nratio({g("ratio", 1)})' if g('ratio', 1) else ''))
    kind, body = (rest.strip().split(None, 1) + [''])[:2]
    p = parse_command(body)
    o = p.opts

    def num(k, a, df=None):
        return parse_numlist(o.get(k, a)) if o.get(k, a) else ([df] if df is not None else None)
    kinds = {'onemean': 1, 'twomeans': 2, 'pairedmeans': 1, 'oneproportion': 1, 'twoproportions': 2, 'onecorrelation': 1}
    if kind not in kinds:
        raise StataError(f'power {kind} is not supported in EconStat; available: {", ".join(kinds)}', 198)
    two, mean = kinds[kind] == 2, 'mean' in kind
    alpha = num('alpha', 1, 0.05)[0]
    one = o.has('onesided')
    za = alpha if one else alpha / 2
    ratio = num('nratio', 2, 1.0)[0]
    pw = num('power', 1) or ([1 - num('beta', 1)[0]] if o.get('beta', 1) else [0.8])
    N = num('n', 1)
    if o.get('n1'):
        n1s = num('n1', 2)
        n2s = num('n2', 2) or [x * ratio for x in n1s]
        ratio = n2s[0] / n1s[0]
        N = [a + b for a, b in zip(n1s, n2s)]
    vals = [parse_numlist(q.strip('()')) for q in split_top(p.body)]
    if num('diff', 4) and vals:
        vals = [vals[0], [vals[0][0] + x for x in num('diff', 4)]]
    known = o.has('knownsds') or o.has('knownsd')
    sd1 = (num('sd1', 3) or num('sd', 2, 1.0))[0]
    sd2 = (num('sd2', 3) or [sd1])[0]
    if kind == 'pairedmeans':
        c = o.get('corr')
        sd1 = (num('sddiff', 3) or [math.sqrt(sd1 ** 2 + sd2 ** 2 - 2 * float(c) * sd1 * sd2) if c else sd1])[0]
        sd2 = sd1
    K, M = num('k1', 2) or num('k', 1), num('m1', 2) or num('m', 1)
    rho = (num('rho', 3) or [0.5])[0] if M else 0.0
    cv = (num('cvcluster', 3) or [0.0])[0]
    deff = 1 + (M[0] * (1 + cv ** 2) - 1) * rho if M else 1.0
    arms = 2 if two else 1
    if not N and K and M:
        N = [k * q * arms for k in K for q in M]
    zq = sps.norm.ppf(1 - za)

    def zpow(dl, s0, s1):
        return sps.norm.cdf((dl - zq * s0) / s1) + (0 if one else sps.norm.cdf((-dl - zq * s0) / s1))

    def power_at(n, a, b):
        """Power for a total sample size n."""
        n1 = n / (1 + ratio) if two else n
        n2 = n - n1 if two else 0
        if mean:
            if two:
                v1, v2 = sd1 ** 2 / n1, sd2 ** 2 / n2
                se = math.sqrt(v1 + v2)
                df = n - 2 if sd1 == sd2 else (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
            else:
                se, df = sd1 / math.sqrt(n), n - 1
            dl = abs(b - a) / se
            if known:
                return zpow(dl, 1, 1)
            if df <= 0:
                return 0.0
            t = sps.t.ppf(1 - za, df)
            lower = 0 if one else np.nan_to_num(sps.nct.cdf(-t, df, dl))
            return float(sps.nct.sf(t, df, dl) + lower)
        if kind == 'oneproportion':
            return zpow(abs(b - a), math.sqrt(a * (1 - a) / n), math.sqrt(b * (1 - b) / n))
        if kind == 'twoproportions':
            pb = (n1 * a + n2 * b) / n
            return zpow(abs(b - a), math.sqrt(pb * (1 - pb) * (1 / n1 + 1 / n2)), math.sqrt(a * (1 - a) / n1 + b * (1 - b) / n2))
        return zpow(abs(math.atanh(b) - math.atanh(a)) * math.sqrt(n - 3), 1, 1) if n > 3 else 0.0

    def solve_n(a, b, target):
        def f(n):
            return power_at(n, a, b) - target
        lo, hi = 2.0 * arms + 0.5, 100.0
        while f(hi) < 0 and hi < 1e12:
            hi *= 4
        x = lo if f(lo) > 0 else brentq(f, lo, hi, xtol=1e-9)
        if cc and kind == 'twoproportions':
            m1 = x / (1 + ratio)
            x *= (1 + math.sqrt(1 + 2 * (ratio + 1) / (m1 * ratio * abs(b - a)))) ** 2 / 4
        if M:
            k = math.ceil(x / arms * deff / M[0] - 1e-9)
            return k * M[0] * arms, k * M[0], k * M[0]
        if two:
            n1 = math.ceil(x / (1 + ratio) - 1e-9)
            n2 = math.ceil(n1 * ratio - 1e-9)
            return n1 + n2, n1, n2
        return math.ceil(x - 1e-9), None, None
    rows = []
    if len(vals) < 2:
        if not N:
            raise StataError('specify the alternative value, or n() to compute the minimum detectable effect', 198)
        mode = 'mde'
        a = vals[0][0] if vals else 0.0
        for t in pw:
            for n in N:
                hi = 1 - a - 1e-9 if not mean else 1000 * sd1
                e = brentq(lambda q: power_at(n / deff, a, a + q) - t, 1e-9 * max(sd1, 1), hi)
                rows.append((t, n, a, a + e, None, None))
    else:
        mode = 'power' if N else 'n'
        for a in vals[0]:
            for b in vals[1]:
                if mode == 'n':
                    for t in pw:
                        n, n1, n2 = solve_n(a, b, t)
                        rows.append((t, n, a, b, n1, n2))
                else:
                    for n in N:
                        rows.append((power_at(n / deff, a, b), n, a, b, n / (1 + ratio) if two else None, n - n / (1 + ratio) if two else None))
    ttl = {'onemean': 'a one-sample mean test', 'twomeans': 'a two-sample means test', 'pairedmeans': 'a two-sample paired-means test', 'oneproportion': 'a one-sample proportion test',
           'twoproportions': 'a two-sample proportions test', 'onecorrelation': 'a one-sample correlation test'}[kind]
    tst = {'oneproportion': 'Score z test', 'twoproportions': "Pearson's chi-squared test", 'onecorrelation': "Fisher's z test", 'pairedmeans': 'Paired t test'}.get(kind, 'z test' if known else 't test')
    hd = {'n': 'Estimated sample size' + ('s' if two else ''), 'power': 'Estimated power', 'mde': 'Minimum detectable effect'}[mode]
    ip.txt(f'\n{hd} for {ttl}\n{tst}{" assuming sd1 = sd2 = sd" if kind == "twomeans" and sd1 == sd2 and not known else ""}\n' + (f'Cluster randomized design: cluster size {M[0]:g}, rho = {rho:g}, design effect = {deff:.4g}\n' if M else '') + f'Ha: {"one" if one else "two"}-sided\n\n')
    sc = sd1 if mean else 1.0
    if len(rows) == 1 and mode != 'mde':
        t, n, a, b, n1, n2 = rows[0]
        nm = {'twomeans': ('m1', 'm2'), 'twoproportions': ('p1', 'p2'), 'oneproportion': ('p0', 'pa'), 'onecorrelation': ('r0', 'ra')}.get(kind, ('m0', 'ma'))
        L = [('alpha', f'{alpha:.4f}'), ('power', f'{t:.4f}') if mode == 'n' else ('N', comma_int(int(round(n)))), ('delta', f'{(b - a) / sc:.4f}'), (nm[0], f'{a:.4f}'), (nm[1], f'{b:.4f}')]
        if mean:
            L += [('sd', f'{sd1:.4f}')] if sd1 == sd2 else [('sd1', f'{sd1:.4f}'), ('sd2', f'{sd2:.4f}')]
        ip.txt('Study parameters:\n\n' + ''.join(f'{x:>13} = {y:>9}\n' for x, y in L))
        if mode == 'n':
            ip.txt(f'\n{hd}:\n\n{"N":>13} = {comma_int(int(n)):>9}\n')
            if two:
                ip.txt(f'{"N per group":>13} = {comma_int(int(n1)):>9}\n' if n1 == n2 else f'{"N1":>13} = {comma_int(int(n1)):>9}\n{"N2":>13} = {comma_int(int(n2)):>9}\n')
            if M:
                ip.txt(f'{"clusters/arm" if two else "clusters":>13} = {int(round(n / arms / M[0])):>9}\n')
        else:
            ip.txt(f'\nEstimated power:\n\n{"power":>13} = {t:>9.4f}\n')
    else:
        ip.txt('  +' + '-' * 58 + '+\n  |' + f'{"alpha":>8}{"power":>10}{"N":>10}{"control":>10}{"altern.":>10}{"delta":>9} |\n  |' + '-' * 58 + '|\n')
        for r in rows:
            ip.txt('  |')
            ip.res(f'{alpha:>8.3g}{r[0]:>10.4g}{comma_int(int(round(r[1]))):>10}{g_fmt(r[2], 6):>10}{g_fmt(r[3], 6):>10}{(r[3] - r[2]) / sc:>9.4f}')
            ip.txt(' |\n')
        ip.txt('  +' + '-' * 58 + '+\n')
    r = rows[0]
    ip.set_r(scalars={'power': r[0], 'N': r[1], 'alpha': alpha, 'delta': (r[3] - r[2]) / sc, **({'N1': r[4], 'N2': r[5]} if r[4] else {})},
             matrices={'pss_table': E.Matrix(np.array([[alpha, *q[:4]] for q in rows], float), None, ['alpha', 'power', 'N', 'm1', 'm2'])})
    if o.has('graph') and len(rows) > 1:
        from .graphs import Figure, finish_graph, stata_color
        fig = Figure(ip)
        for (a, b), c in zip(sorted({(z[2], z[3]) for z in rows}), ('navy', 'maroon', 'forest_green', 'dkorange', 'teal') * 9):
            q = [z for z in rows if (z[2], z[3]) == (a, b)]
            fig.ax.plot([z[1] for z in q], [z[0] for z in q], '-o', ms=4, color=stata_color(c), label=g_fmt(b).strip())
        fig.ax.legend(title='Alternative', fontsize=8, frameon=False)
        fig.set_default_titles(title=hd, xtitle='Sample size (N)', ytitle='Power (1-β)')
        finish_graph(ip, fig, Options(''))


# ================================================================ multivariate
def _xmat(ip, p):
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    m = ip.mark(p)
    for v in vs:
        m &= ~np.isnan(d.cols[v])
    return vs, m, np.column_stack([d.cols[v][m] for v in vs])


def _varimax(L, norm=False):
    h = np.sqrt((L ** 2).sum(1)) if norm else np.ones(len(L))
    A = L / h[:, None]
    p, k = A.shape
    R, d = np.eye(k), 0
    for _ in range(5000):
        B = A @ R
        u, s, vt = np.linalg.svd(A.T @ (B ** 3 - B * (B ** 2).sum(0) / p))
        R = u @ vt
        if s.sum() < d * (1 + 1e-12):
            break
        d = s.sum()
    return (A @ R) * h[:, None], R


@command('pca', 'factor')
def cmd_pca(ip, cmd, rest, by):
    p = parse_command(rest)
    vs, m, X = _xmat(ip, p)
    n, k = X.shape
    cov = p.opts.has('covariance', 3)
    C = np.cov(X.T) if cov else np.corrcoef(X.T)
    mine = p.opts.get('mineigen', 3)
    nf = p.opts.get('components', 4) or p.opts.get('factors', 3)
    meth = 'pca' if cmd == 'pca' else next((q for q in ('pcf', 'ipf', 'ml') if p.opts.has(q)), 'pf')
    if meth == 'ml':
        raise StataError('factor, ml is not supported in EconStat; use pf (default), pcf or ipf', 198)
    Rm = C.copy()
    if meth in ('pf', 'ipf'):
        np.fill_diagonal(Rm, 1 - 1 / np.diag(np.linalg.inv(C)))

    def eig(A):
        e, U_ = np.linalg.eigh(A)
        return e[::-1], U_[:, ::-1]
    ev, U = eig(Rm)
    if meth == 'ipf':
        q = int(float(nf)) if nf else max(1, int(np.sum(ev > 0)))
        for _ in range(5000):
            h = ((U[:, :q] * np.sqrt(np.maximum(ev[:q], 0))) ** 2).sum(1)
            ch = np.max(np.abs(h - np.diag(Rm)))
            np.fill_diagonal(Rm, h)
            ev, U = eig(Rm)
            if ch < 1e-9:
                break
    U = U * np.where(U.sum(0) < 0, -1, 1)
    cut = float(mine) if mine else {'pca': 1e-12, 'pcf': 1.0}.get(meth, 5e-6)
    q = int(np.sum(ev > cut))
    if nf:
        q = min(int(float(nf)), k)
    L = U[:, :q] * (1 if meth == 'pca' else np.sqrt(np.maximum(ev[:q], 0)))
    comp = 'Comp' if cmd == 'pca' else 'Factor'
    est = posted(vs, np.zeros(k), np.zeros((k, k)), m, N=n, cmd=cmd)
    est['pca'] = dict(vs=vs, C=C, ev=ev, L=L, q=q, meth=meth, mean=X.mean(0), sd=X.std(0, ddof=1), cov=cov, rot=None)
    est['matrices'] = {'L': E.Matrix(L, vs, [f'{comp}{i + 1}' for i in range(q)]), 'Ev': E.Matrix(ev.reshape(1, -1), ['Eigenvalues'], [f'{comp}{i + 1}' for i in range(k)])}
    est['scalars'].update(f=q, trace=float(np.trace(C)), rho=float(ev[:q].sum() / np.trace(C)))
    if meth != 'pca':
        est['matrices']['Psi'] = E.Matrix((1 - (L ** 2).sum(1)).reshape(1, -1), ['Uniqueness'], vs)

    def replay(ip_):
        tot = np.trace(Rm)
        r = lambda a, b, c: ip_.txt(f'{a:<49}{b:<17}= {c:>10}\n')
        ip_.txt('\n')
        if cmd == 'pca':
            r('Principal components/' + ('covariance' if cov else 'correlation'), 'Number of obs', comma_int(n))
            r('', 'Number of comp.', q)
            r('', 'Trace', g_fmt(tot, 8))
            r('    Rotation: (unrotated = principal)', 'Rho', f'{ev[:q].sum() / tot:.4f}')
        else:
            t = {'pf': 'principal factors', 'pcf': 'principal-component factors', 'ipf': 'iterated principal factors'}[meth]
            r('Factor analysis/correlation', 'Number of obs', comma_int(n))
            r(f'    Method: {t}', 'Retained factors', q)
            r('    Rotation: (unrotated)', 'Number of params', q * k - q * (q - 1) // 2)
        ip_.txt('\n    ' + '-' * 74 + f'\n{comp + ("onent" if cmd == "pca" else ""):>16} |   Eigenvalue   Difference         Proportion   Cumulative\n    ' + '-' * 13 + '+' + '-' * 60 + '\n')
        cum = 0
        for i in range(k):
            cum += ev[i] / tot
            df = f'{ev[i] - ev[i + 1]:.5f}' if i < k - 1 else '.'
            ip_.txt(f'{comp + str(i + 1):>16} |')
            ip_.res(f'{ev[i]:>13.5f}{df:>13}{ev[i] / tot:>19.4f}{cum:>13.4f}\n')
        ip_.txt('    ' + '-' * 74 + '\n')
        if cmd == 'factor':
            c2 = -(n - 1 - (2 * k + 5) / 6) * np.linalg.slogdet(C)[1]
            ip_.txt(f'    LR test: independent vs. saturated: chi2({k * (k - 1) // 2}) = {c2:>7.2f} Prob>chi2 = {sps.chi2.sf(c2, k * (k - 1) // 2):.4f}\n')
        _loadings(ip_, est['pca'])

    def pred(ip_, pp, typ, tk):
        P = ip_.est['pca']
        Z = (np.column_stack([ip_.data.cols[v] for v in P['vs']]) - P['mean']) / (1 if P['cov'] else P['sd'])
        LL = P['L'] if P['rot'] is None else P['rotL']
        if P['meth'] == 'pca':
            W = LL
        elif pp.opts.has('bartlett'):
            Pi = np.diag(1 / np.maximum(1 - (LL ** 2).sum(1), 1e-12))
            W = Pi @ LL @ np.linalg.inv(LL.T @ Pi @ LL)
        else:
            W = np.linalg.solve(P['C'], LL)
        S = Z @ W
        if len(tk) > S.shape[1]:
            raise StataError(f'only {S.shape[1]} {"components" if P["meth"] == "pca" else "factors"} available', 198)
        mk = ip_.mark(pp)
        for j, nm in enumerate(tk):
            ip_.data.add_var(nm, np.where(mk, S[:, j], np.nan), typ or 'float', label=f'Scores for {"component" if P["meth"] == "pca" else "factor"} {j + 1}')

    def estat(ip_, sub, pp):
        P = ip_.est['pca']
        if sub.startswith('kmo'):
            Ci = np.linalg.inv(P['C'] / np.sqrt(np.outer(np.diag(P['C']), np.diag(P['C']))))
            Q = -Ci / np.sqrt(np.outer(np.diag(Ci), np.diag(Ci)))
            A, B = np.corrcoef(X.T) ** 2, Q ** 2
            np.fill_diagonal(A, 0)
            np.fill_diagonal(B, 0)
            kj, tot = A.sum(0) / (A.sum(0) + B.sum(0)), A.sum() / (A.sum() + B.sum())
            ip_.txt('\nKaiser–Meyer–Olkin measure of sampling adequacy\n\n    ' + '-' * 23 + '\n        Variable |     kmo \n    -------------+---------\n')
            for v, z in zip(P['vs'], kj):
                ip_.txt(f'{abbrev(v):>16} |')
                ip_.res(f'{z:>8.4f} \n')
            ip_.txt(f'    -------------+---------\n{"Overall":>16} |{tot:>8.4f} \n    ' + '-' * 23 + '\n')
            ip_.set_r(scalars={'kmo': tot}, matrices={'kmow': E.Matrix(kj.reshape(-1, 1), P['vs'], ['kmo'])})
        elif sub.startswith('load'):
            _loadings(ip_, P)
        else:
            raise StataError(f'estat {sub} not supported after {cmd}', 321)
    est['replay'], est['predict_multi'], est['estat'] = replay, pred, estat
    ip.set_estimation(est)
    replay(ip)


def _loadings(ip, P, L=None, title=None):
    L = P['L'] if L is None else L
    k, q = L.shape
    isp = P['meth'] == 'pca'
    comp = 'Comp' if isp else 'Factor'
    un = np.diag(P['C']) - (P['L'] ** 2) @ P['ev'][:q] if isp else 1 - (P['L'] ** 2).sum(1)
    ip.txt(f'\n{title or ("Principal components (eigenvectors)" if isp else "Factor loadings (pattern matrix) and unique variances")} \n\n')
    q8 = min(q, 8)
    ln = '    ' + '-' * (14 + 10 * q8 + 16) + '\n'
    ip.txt(ln + f'{"Variable":>16} |' + ''.join(f'{comp + str(j + 1):>9} ' for j in range(q8)) + f'|{"Unexplained" if isp else "Uniqueness":>13} \n    ' + '-' * 13 + '+' + '-' * (10 * q8) + '+' + '-' * 15 + '\n')
    for i, v in enumerate(P['vs']):
        ip.txt(f'{abbrev(v):>16} |')
        ip.res(''.join(f'{L[i, j]:>9.4f} ' for j in range(q8)) + f'|{un[i] if abs(un[i]) > 5e-7 else 0:>12.4g}\n')
    ip.txt(ln)


@command('rotate')
def cmd_rotate(ip, cmd, rest, by):
    o = parse_command(rest if ',' in rest else ',' + rest).opts
    P = ip.est.get('pca') if ip.est else None
    if P is None:
        raise StataError('rotate works after factor and pca', 321)
    if o.has('clear'):
        P['rot'] = None
        return
    norm = o.has('normalize', 4) or o.has('kaiser')
    A, R = _varimax(P['L'], norm)
    nm = 'orthogonal varimax'
    if o.has('promax', 2) or o.get('promax', 2):
        pw = float(o.get('promax', 2) or 3)
        T = np.linalg.lstsq(A, np.sign(A) * np.abs(A) ** pw, rcond=None)[0]
        T = T * np.sqrt(np.diag(np.linalg.inv(T.T @ T)))
        A, R, nm = A @ T, R @ T, f'oblique promax({pw:g})'
    isp = P['meth'] == 'pca'
    A = A * np.where(A.sum(0) < 0, -1, 1)
    vr = (R ** 2).T @ P['ev'][:P['q']] if isp else (A ** 2).sum(0)
    od = np.argsort(-vr)
    A, vr = A[:, od], vr[od]
    P['rot'], P['rotL'] = nm, A
    tot = P['C'].trace() if P['meth'] in ('pca', 'pcf') else P['ev'].sum()
    comp = 'Comp' if isp else 'Factor'
    ln = '    ' + '-' * 60 + '\n'
    ip.txt(f'\nRotation: {nm} (Kaiser {"on" if norm else "off"})\n\n' + ln + f'{comp:>16} |     Variance   Proportion   Cumulative\n    ' + '-' * 13 + '+' + '-' * 46 + '\n')
    c = 0
    for j, v in enumerate(vr):
        c += v / tot
        ip.txt(f'{comp + str(j + 1):>16} |{v:>13.5f}{v / tot:>13.4f}{c:>13.4f}\n')
    ip.txt(ln)
    _loadings(ip, P, A, 'Rotated components' if isp else 'Rotated factor loadings (pattern matrix) and unique variances')
    ip.e.matrices['r_L'] = E.Matrix(A, P['vs'], [f'{comp}{i + 1}' for i in range(A.shape[1])])


@command('screeplot', 'loadingplot', 'scoreplot')
def cmd_scree(ip, cmd, rest, by):
    from .graphs import Figure, apply_global_options, finish_graph, stata_color
    p = parse_command(rest if ',' in rest else ',' + rest)
    P = ip.est.get('pca') if ip.est else None
    if P is None:
        raise StataError(f'{cmd} works after pca and factor', 301)
    fig = Figure(ip)
    if cmd == 'screeplot':
        fig.ax.plot(np.arange(1, len(P['ev']) + 1), P['ev'], '-o', color=stata_color('navy'))
        fig.set_default_titles(title='Scree plot of eigenvalues after ' + ip.est['cmd'], xtitle='Number', ytitle='Eigenvalues')
    else:
        L = P['L'] if P['rot'] is None else P['rotL']
        if cmd == 'loadingplot':
            fig.ax.scatter(L[:, 0], L[:, 1], color=stata_color('navy'), s=20)
            for v, a, b in zip(P['vs'], L[:, 0], L[:, 1]):
                fig.ax.annotate(v, (a, b), fontsize=8, xytext=(4, 2), textcoords='offset points')
        else:
            Z = (np.column_stack([ip.data.cols[v] for v in P['vs']]) - P['mean']) / (1 if P['cov'] else P['sd'])
            S = Z @ (L if P['meth'] == 'pca' else np.linalg.solve(P['C'], L))
            fig.ax.scatter(S[:, 0], S[:, 1], color=stata_color('navy'), s=14)
        c = 'Component' if P['meth'] == 'pca' else 'Factor'
        fig.set_default_titles(xtitle=f'{c} 1', ytitle=f'{c} 2')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


@command('alpha')
def cmd_alpha(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    k = len(vs)
    m = ip.mark(p)
    X = np.column_stack([d.cols[v] for v in vs]).astype(float)
    if p.opts.has('casewise', 1):
        m &= ~np.isnan(X).any(1)
    X = np.where(m[:, None], X, np.nan)
    C = np.zeros((k, k))
    for i in range(k):
        C[i, i] = np.nanvar(X[:, i], ddof=1)
        for j in range(i):
            s = ~np.isnan(X[:, i]) & ~np.isnan(X[:, j])
            C[i, j] = C[j, i] = np.cov(X[s, i], X[s, j])[0, 1]
    sd = np.sqrt(np.diag(C))
    std = p.opts.has('std', 1)
    kind = 'standardized' if std else 'unstandardized'
    sg = np.ones(k)
    if not p.opts.has('asis'):
        w = np.linalg.eigh(C / np.outer(sd, sd))[1][:, -1]
        sg = np.where(w * (1 if w.sum() >= 0 else -1) < 0, -1.0, 1.0)
    rv = [d.resolve(q) for q in (p.opts.get('reverse', 1) or '').split()]
    sg = np.where([v in rv for v in vs], -1.0, sg)
    ip.txt(f'\nTest scale = mean({kind} items)\n')
    if (sg < 0).any():
        ip.txt(f'Reversed item{"s" if (sg < 0).sum() > 1 else ""}:  {" ".join(v for v, s in zip(vs, sg) if s < 0)}\n')
    C = C * np.outer(sg, sg)
    M = C / np.outer(sd, sd) if std else C

    def al(ix):
        q = len(ix)
        A = M[np.ix_(ix, ix)]
        c_ = (A.sum() - np.trace(A)) / (q * (q - 1)) if q > 1 else np.nan
        return c_, q * c_ / (np.trace(A) / q + (q - 1) * c_)
    c, a = al(range(k))
    Z = X * sg
    if std:
        Z = (Z - np.nanmean(Z, 0)) / np.nanstd(Z, 0, ddof=1)
    if p.opts.has('item', 1):
        ln = '-' * 13 + '+' + '-' * 63 + '\n'
        ip.txt(f'\n{"":>13}|{"":>18}Item-test     Item-rest     {"interitem":>10}\nItem{"":>9}|  Obs  Sign   correlation   correlation   {"correlation" if std else "covariance":>11}      alpha\n' + ln)
        for j, v in enumerate(vs):
            ot = [i for i in range(k) if i != j]
            with np.errstate(all='ignore'):
                tot, rst = np.nanmean(Z, 1), np.nanmean(Z[:, ot], 1)
            s = ~np.isnan(Z[:, j]) & ~np.isnan(rst)
            r1, r2 = np.corrcoef(Z[s, j], tot[s])[0, 1], np.corrcoef(Z[s, j], rst[s])[0, 1]
            cc, aa = al(ot)
            ip.txt(f'{abbrev(v):<13}|')
            ip.res(f'{int((~np.isnan(X[:, j])).sum()):>5}{"+" if sg[j] > 0 else "-":>5}{r1:>14.4f}{r2:>14.4f}{g_fmt(cc, 7):>15}{aa:>11.4f}\n')
        ip.txt(ln + f'Test scale   |{"":>38}{g_fmt(c, 7):>15}{a:>11.4f}\n' + '-' * 77 + '\n')
    else:
        lab = 'Average interitem correlation:' if std else 'Average interitem covariance:'
        ip.txt(f'\n{lab:<34}{g_fmt(c, 7):>8}\n{"Number of items in the scale:":<34}{k:>8}\n{"Scale reliability coefficient:":<34}{a:>8.4f}\n')
    g = p.opts.get('generate', 1)
    if g:
        cnt = (~np.isnan(Z)).sum(1)
        t = np.where(cnt >= float(p.opts.get('min') or 1), np.nansum(Z, 1) / np.maximum(cnt, 1), np.nan)
        d.add_var(g, t, 'float', label=f'mean({kind} items)')
    ip.set_r(scalars={'alpha': a, 'k': k, ('rho' if std else 'cov'): c})


LINK = {'singlelinkage': 'single', 'averagelinkage': 'average', 'completelinkage': 'complete', 'waveragelinkage': 'weighted', 'medianlinkage': 'median', 'centroidlinkage': 'centroid', 'wardslinkage': 'ward'}


@command('cluster')
def cmd_cluster(ip, cmd, rest, by):
    from scipy.cluster import hierarchy as H
    from scipy.spatial.distance import pdist
    from .graphs import Figure, apply_global_options, finish_graph
    sub, body = (rest.strip().split(None, 1) + [''])[:2]
    st = ip.__dict__.setdefault('_clusters', {})
    d = ip.data
    last = lambda nm: st.get(nm) or next((v for v in reversed(list(st.values())) if v), None)
    if sub in ('kmeans', 'kmedians', 'k', 'km'):
        p = parse_command(body)
        vs, m, X = _xmat(ip, p)
        nm = p.opts.get('name') or f'_clus_{len(st) + 1}'
        l1 = (p.opts.get('measure', 3) or 'L2').split()[0].upper() in ('L1', 'ABSOLUTE', 'CITYBLOCK')
        k = int(float(p.opts.get('k') or 2))
        sr = p.opts.get('start', 1) or 'krandom'
        if sr.startswith('kr'):
            q = re.search(r'\((\d+)\)', sr)
            C = X[(np.random.RandomState(int(q.group(1))).permutation(len(X)) if q else np.argsort(ip.mt.random(len(X))))[:k]].copy()
        elif sr.startswith('firstk'):
            C = X[:k].copy()
        elif sr.startswith('lastk'):
            C = X[-k:].copy()
        else:
            raise StataError(f'start({sr}) not supported', 198)
        f = np.median if sub == 'kmedians' else np.mean
        g = None
        for _ in range(10000):
            D = np.abs(X[:, None, :] - C).sum(2) if l1 else ((X[:, None, :] - C) ** 2).sum(2)
            gn = D.argmin(1)
            if g is not None and np.array_equal(g, gn):
                break
            g = gn
            C = np.array([f(X[g == j], axis=0) if (g == j).any() else C[j] for j in range(k)])
        z = np.full(d.n, np.nan)
        z[m] = g + 1
        d.add_var(p.opts.get('generate', 3) or nm, z, 'byte')
        st[nm] = None
        if not p.opts.get('name'):
            ip.txt(f'cluster name: {nm}\n')
        return
    if sub in ('generate', 'gen', 'g'):
        q = re.match(r'^(\w+)\s*=\s*(gr\w*|cut)\s*\(([^)]*)\)\s*(?:,\s*(.*))?$', body.strip())
        if not q:
            raise StataError('syntax: cluster generate newvar = groups(#) | cut(#), name(clname)', 198)
        Z, idx, X = last(Options(q.group(4) or '').get('name')) or (None, None, None)
        if Z is None:
            raise StataError('no hierarchical cluster analysis found', 198)
        nl = parse_numlist(q.group(3))
        for t in nl:
            z = np.full(d.n, np.nan)
            z[idx] = H.fcluster(Z, t, 'maxclust' if q.group(2)[0] == 'g' else 'distance')
            d.add_var(q.group(1) if len(nl) == 1 else f'{q.group(1)}{int(t)}', z, 'byte')
        return
    if sub in ('dendrogram', 'dend', 'tree', 'stop'):
        p = parse_command(body)
        got = last(p.body.strip())
        if not got:
            raise StataError('no hierarchical cluster analysis found', 198)
        Z, idx, X = got
        if sub == 'stop':
            ip.txt('\n+---------------------------+\n|             |  Calinski/  |\n|  Number of  |  Harabasz   |\n|  clusters   |  pseudo-F   |\n|-------------+-------------|\n')
            T = ((X - X.mean(0)) ** 2).sum()
            for g in range(2, min(16, len(X))):
                c = H.fcluster(Z, g, 'maxclust')
                W = sum(((X[c == j] - X[c == j].mean(0)) ** 2).sum() for j in np.unique(c))
                ip.txt(f'|{g:>8}     |{(T - W) / (g - 1) / (W / (len(X) - g)):>11.2f}  |\n')
            ip.txt('+---------------------------+\n')
            return
        fig = Figure(ip)
        ct = p.opts.get('cutnumber', 4)
        H.dendrogram(Z, ax=fig.ax, no_labels=len(idx) > 60, color_threshold=0, above_threshold_color='#1a476f', **({'truncate_mode': 'lastp', 'p': int(float(ct))} if ct else {}))
        fig.set_default_titles(title='Dendrogram for cluster analysis', ytitle='Dissimilarity measure', xtitle='')
        apply_global_options(fig, p.opts)
        finish_graph(ip, fig, p.opts)
        return
    if sub == 'list':
        ip.txt('  '.join(st) + '\n')
        return
    if sub == 'drop':
        for q in (list(st) if body.strip() == '_all' else body.split()):
            st.pop(q, None)
        return
    k0 = next((v for q, v in LINK.items() if q.startswith(sub)), None)
    if k0 is None:
        raise StataError(f'cluster {sub} not supported', 198)
    p = parse_command(body)
    vs, m, X = _xmat(ip, p)
    nm = p.opts.get('name') or f'_clus_{len(st) + 1}'
    if k0 in ('ward', 'centroid', 'median'):
        Z = H.linkage(pdist(X), k0)
        Z[:, 2] = Z[:, 2] ** 2                # Stata uses squared Euclidean distance for these methods
    else:
        meas = (p.opts.get('measure', 3) or 'L2').split()[0].upper()
        ms = {'L2': 'euclidean', 'EUCLIDEAN': 'euclidean', 'L2SQUARED': 'sqeuclidean', 'L1': 'cityblock', 'ABSOLUTE': 'cityblock', 'LINF': 'chebyshev', 'CORRELATION': 'correlation'}.get(meas)
        if ms is None:
            raise StataError(f'measure({meas}) not supported', 198)
        Z = H.linkage(pdist(X, ms), k0)
    st[nm] = (Z, np.flatnonzero(m), X)
    if not p.opts.get('name'):
        ip.txt(f'cluster name: {nm}\n')


@command('canon')
def cmd_canon(ip, cmd, rest, by):
    p = parse_command(rest)
    g = re.findall(r'\(([^)]*)\)', p.body)
    d = ip.data
    A, B = d.expand_varlist(g[0].split()), d.expand_varlist(g[1].split())
    m = ip.mark(p)
    for v in A + B:
        m &= ~np.isnan(d.cols[v])
    X, Y = np.column_stack([d.cols[v][m] for v in A]), np.column_stack([d.cols[v][m] for v in B])
    n = len(X)
    Q1, R1 = np.linalg.qr(X - X.mean(0))
    Q2, R2 = np.linalg.qr(Y - Y.mean(0))
    u, s, vt = np.linalg.svd(Q1.T @ Q2)
    k = min(len(A), len(B))
    a, b = np.linalg.solve(R1, u[:, :k]) * math.sqrt(n - 1), np.linalg.solve(R2, vt.T[:, :k]) * math.sqrt(n - 1)
    ip.txt(f'\nCanonical correlation analysis                      Number of obs =   {n:>6}\n')
    ln = '    ' + '-' * (14 + 10 * k) + '\n'
    for ti, vs, c in (('Raw coefficients for the first variable set', A, a), ('Raw coefficients for the second variable set', B, b)):
        ip.txt(f'\n{ti}\n\n' + ln + ' ' * 17 + '|' + ''.join(f'{j + 1:>10}' for j in range(k)) + '\n    ' + '-' * 13 + '+' + '-' * (10 * k) + '\n')
        for v, r in zip(vs, c):
            ip.txt(f'{abbrev(v):>16} |' + ''.join(f'{z:>10.4f}' for z in r) + '\n')
        ip.txt(ln)
    W = np.prod(1 - s[:k] ** 2)
    p1, p2 = len(A), len(B)
    t = math.sqrt((p1 ** 2 * p2 ** 2 - 4) / (p1 ** 2 + p2 ** 2 - 5)) if p1 ** 2 + p2 ** 2 > 5 else 1
    d1, d2 = p1 * p2, (n - 1 - (p1 + p2 + 1) / 2) * t - p1 * p2 / 2 + 1
    F = (1 - W ** (1 / t)) / W ** (1 / t) * d2 / d1
    ip.txt('\nCanonical correlations:\n  ' + '  '.join(f'{z:.4f}' for z in s[:k]) + f"\n\nTests of significance of all canonical correlations\n\n{'Statistic':>32}      df1      df2            F     Prob>F\n         Wilks' lambda{W:>10.6g}{d1:>9}{g_fmt(d2, 7):>9}{F:>13.4f}{sps.f.sf(F, d1, d2):>11.4f}\n")
    ip.set_r(scalars={'N': n, 'wilks': W, 'F': F, 'p': sps.f.sf(F, d1, d2)}, matrices={'ccorr': E.Matrix(s[:k].reshape(1, -1))})


@command('hotelling')
def cmd_hotelling(ip, cmd, rest, by):
    p = parse_command(rest)
    vs, m, X = _xmat(ip, p)
    k = X.shape[1]
    g = p.opts.get('by')
    if g:
        gv = ip.data.cols[ip.data.resolve(g)][m]
        lv = np.unique(gv)
        a, b = X[gv == lv[0]], X[gv == lv[1]]
        n1, n2 = len(a), len(b)
        S = np.atleast_2d(((n1 - 1) * np.cov(a.T) + (n2 - 1) * np.cov(b.T)) / (n1 + n2 - 2))
        df = a.mean(0) - b.mean(0)
        T = n1 * n2 / (n1 + n2) * df @ np.linalg.solve(S, df)
        d2 = n1 + n2 - k - 1
        F = d2 / ((n1 + n2 - 2) * k) * T
        lab, h0 = '2-group', 'Vectors of means are equal for the two groups'
    else:
        n = len(X)
        T = n * X.mean(0) @ np.linalg.solve(np.atleast_2d(np.cov(X.T)), X.mean(0))
        d2 = n - k
        F = d2 / ((n - 1) * k) * T
        lab, h0 = '1-group', 'Vector of means is equal to a vector of zeros'
    pv = sps.f.sf(F, k, d2)
    ip.txt(f"\n{lab} Hotelling's T-squared = {g_fmt(T, 9).strip()}\nF test statistic = {g_fmt(F, 9).strip()}\n\nH0: {h0}\n{'':>14}F({k},{d2}) = {F:>9.4f}\n{'':>6}Prob > F({k},{d2}) = {pv:>9.4f}\n")
    ip.set_r(scalars={'T2': T, 'F': F, 'df': d2, 'k': k, 'p': pv, 'N': len(X)})
