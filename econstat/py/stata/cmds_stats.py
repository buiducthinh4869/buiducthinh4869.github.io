"""Descriptive statistics commands."""
import math
import re

import numpy as np
from scipy import stats as sps

from . import expr as E
from .cmds_data import _stata_pctile, _valtxt
from .errors import StataError
from .fmt import fmt_num, comma_int, abbrev, g_fmt
from .interp import command, alias
from .syntax import parse_command, split_top, unquote

alias('tabulate', 'ta', 'tab', 'tabu', 'tabul', 'tabula', 'tabulat')
alias('correlate', 'cor', 'corr', 'corre', 'correl', 'correla', 'correlat')


def by_loop(ip, by, fn):
    """Run fn(extra_mask) once per by-group, printing Stata's separators."""
    if not by:
        return fn(np.ones(ip.data.n, dtype=bool))
    d = ip.data
    gid = ip.by_groups(by)[0]
    ng = int(gid.max()) + 1 if len(gid) else 0
    for g in range(ng):
        sel = gid == g
        first = np.flatnonzero(sel)[0]
        hdr = ', '.join(f'{v} = {_valtxt(d, v, d.cols[v][first])}' for v in by)
        ip.txt('\n' + '-' * 79 + f'\n-> {hdr}\n')
        fn(sel)


def _weights(ip, p, d):
    if not p.weight:
        return None
    w = np.asarray(E.eval_expr(p.weight[1], E.Ctx(ip, d)), dtype=float) * np.ones(d.n)
    return w


# ------------------------------------------------------------------ summarize
@command('summarize')
def cmd_summarize(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body)) if p.body.strip() else list(d.vars)
    detail = p.opts.has('detail', 1)
    meanonly = p.opts.has('meanonly', 4)
    sep = p.opts.get('separator', 3)
    sep = int(sep) if sep not in (None, '') else 5
    w = _weights(ip, p, d)

    def run(extra):
        base = ip.mark(p) & extra
        first = True
        for k, v in enumerate(vars_):
            if d.isstr(v):
                x = None
            else:
                x = d.cols[v]
            if x is None:
                ok = np.zeros(0)
                ww = None
            else:
                sel = base & ~np.isnan(x)
                if w is not None:
                    sel &= ~np.isnan(w) & (w != 0)
                ok = x[sel]
                ww = w[sel] if w is not None else None
            res = _sumstats(ok, ww, p.weight[0] if p.weight else None, detail)
            ip.set_r(scalars=res)
            if meanonly:
                continue
            if detail:
                _print_detail(ip, d, v, ok, res)
            else:
                if first:
                    ip.txt('\n    Variable |        Obs        Mean    Std. dev.       Min        Max\n')
                    ip.txt('-------------+---------------------------------------------------------\n')
                    first = False
                elif sep and k % sep == 0:
                    ip.txt('-------------+---------------------------------------------------------\n')
                ip.txt(f'{abbrev(v):>12} |')
                if res['N'] == 0:
                    ip.res(f'{0:>11}\n')
                    continue
                ip.res(f'{comma_int(res["N"]):>11}{g_fmt(res["mean"], 9):>12}{g_fmt(res["sd"], 9):>12}'
                       f'{g_fmt(res["min"], 9):>11}{g_fmt(res["max"], 9):>11}\n')
    by_loop(ip, by, run)


def _sumstats(x, w, wt, detail):
    n = x.size
    if n == 0:
        return {'N': 0, 'sum_w': 0, 'sum': 0}
    if w is None:
        mean = x.mean()
        sd = x.std(ddof=1) if n > 1 else np.nan
        sw = float(n)
        var = sd ** 2 if n > 1 else np.nan
        sm = x.sum()
    else:
        sw = w.sum()
        mean = np.sum(w * x) / sw
        var = np.sum(w * (x - mean) ** 2) / sw * n / (n - 1) if n > 1 else np.nan
        sd = math.sqrt(var) if n > 1 else np.nan
        sm = np.sum(w * x)
    r = {'N': float(n), 'sum_w': float(sw), 'mean': float(mean), 'Var': float(var) if var == var else np.nan,
         'sd': float(sd), 'min': float(x.min()), 'max': float(x.max()), 'sum': float(sm)}
    if detail:
        for q in (1, 5, 10, 25, 50, 75, 90, 95, 99):
            r[f'p{q}'] = float(_stata_pctile(x, q))
        if n > 2 and sd > 0:
            m2 = np.mean((x - x.mean()) ** 2)
            r['skewness'] = float(np.mean((x - x.mean()) ** 3) / m2 ** 1.5)
            r['kurtosis'] = float(np.mean((x - x.mean()) ** 4) / m2 ** 2)
        else:
            r['skewness'] = np.nan
            r['kurtosis'] = np.nan
    return r


def _print_detail(ip, d, v, x, r):
    lab = d.varlab.get(v, v)
    ip.txt('\n' + lab.center(61).rstrip() + '\n')
    ip.txt('-' * 61 + '\n')
    srt = np.sort(x)
    sm = list(srt[:4]) + [np.nan] * 4
    lg = list(srt[::-1][:4]) + [np.nan] * 4
    G = lambda z: g_fmt(z, 9)
    ip.txt('      Percentiles      Smallest\n')
    ip.res(f' 1%  {G(r.get("p1")):>11}  {G(sm[0]):>13}\n')
    ip.res(f' 5%  {G(r.get("p5")):>11}  {G(sm[1]):>13}\n')
    ip.res(f'10%  {G(r.get("p10")):>11}  {G(sm[2]):>13}')
    ip.txt(f'       Obs        ')
    ip.res(f'{comma_int(r["N"]):>11}\n')
    ip.res(f'25%  {G(r.get("p25")):>11}  {G(sm[3]):>13}')
    ip.txt(f'       Sum of wgt.')
    ip.res(f'{comma_int(r["sum_w"]):>11}\n\n')
    ip.res(f'50%  {G(r.get("p50")):>11}  {"":>13}')
    ip.txt('       Mean       ')
    ip.res(f'{G(r["mean"]):>11}\n')
    ip.txt(f'{"Largest":>31}       Std. dev.  ')
    ip.res(f'{G(r["sd"]):>11}\n')
    ip.res(f'75%  {G(r.get("p75")):>11}  {G(lg[3]):>13}\n')
    ip.res(f'90%  {G(r.get("p90")):>11}  {G(lg[2]):>13}')
    ip.txt('       Variance   ')
    ip.res(f'{G(r["Var"]):>11}\n')
    ip.res(f'95%  {G(r.get("p95")):>11}  {G(lg[1]):>13}')
    ip.txt('       Skewness   ')
    ip.res(f'{G(r["skewness"]):>11}\n')
    ip.res(f'99%  {G(r.get("p99")):>11}  {G(lg[0]):>13}')
    ip.txt('       Kurtosis   ')
    ip.res(f'{G(r["kurtosis"]):>11}\n')


# ------------------------------------------------------------------ tabulate
@command('tabulate', 'tab1', 'tab2')
def cmd_tabulate(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body))

    def run(extra):
        base = ip.mark(p) & extra
        if p.opts.has('summarize', 2):
            sv = d.resolve(p.opts.get('summarize', 2))
            _tab_summ(ip, d, vars_, sv, base, p)
            return
        if len(vars_) == 1 or cmd == 'tab1':
            for v in vars_:
                _tab1(ip, d, v, base, p)
        else:
            _tab2(ip, d, vars_[0], vars_[1], base, p)
    by_loop(ip, by, run)


def _levels(d, v, x, miss):
    if d.isstr(v):
        vals = sorted(set(x) - ({''} if not miss else set()))
        return vals
    ok = x[~np.isnan(x)]
    lv = sorted(np.unique(ok).tolist())
    if miss and np.isnan(x).any():
        lv.append(np.nan)
    return lv


def _lab(d, v, val, nolabel=False):
    if d.isstr(v):
        return str(val)
    if isinstance(val, float) and np.isnan(val):
        return '.'
    t = None if nolabel else d.value_text(v, val)
    return t if t is not None else g_fmt(val)


def _wrap_label(d, v, w):
    import textwrap
    return [abbrev(t, w) for t in textwrap.wrap(d.varlab.get(v) or v, w)] or [v]


def _tab1(ip, d, v, base, p):
    x = d.cols[v][base]
    miss = p.opts.has('missing', 1)
    if not d.isstr(v) and not miss:
        x = x[~np.isnan(x)]
    if d.isstr(v) and not miss:
        x = x[x != '']
    lv = _levels(d, v, x, miss)
    tot = len(x)
    labw = max(11, min(38, max([len(_lab(d, v, l, p.opts.has('nolabel'))) for l in lv] + [0])))
    hw = _wrap_label(d, v, labw)
    ip.txt('\n' + ''.join(f'{h:>{labw}} |\n' for h in hw[:-1]) + f'{hw[-1]:>{labw}} |      Freq.     Percent        Cum.\n')
    ip.txt('-' * (labw + 1) + '+-----------------------------------\n')
    cum = 0
    counts = []
    for l in lv:
        if isinstance(l, float) and np.isnan(l):
            c = int(np.isnan(x).sum())
        else:
            c = int(np.sum(x == l))
        counts.append(c)
        cum += c
        ip.txt(f'{_lab(d, v, l, p.opts.has("nolabel"))[:labw]:>{labw}} |')
        ip.res(f'{comma_int(c):>11}{100 * c / tot:>12.2f}{100 * cum / tot:>12.2f}\n')
    ip.txt('-' * (labw + 1) + '+-----------------------------------\n')
    ip.txt(f'{"Total":>{labw}} |')
    ip.res(f'{comma_int(tot):>11}{100.0:>12.2f}\n')
    ip.set_r(scalars={'N': tot, 'r': len(lv)})
    if p.opts.has('generate', 2):
        stub = p.opts.get('generate', 2)
        allx = d.cols[v]
        for k, l in enumerate(lv, 1):
            d.add_var(f'{stub}{k}', np.where(np.isnan(allx) if not d.isstr(v) else allx == '', np.nan,
                                              (allx == l).astype(float)), 'byte')


def _tab2(ip, d, v1, v2, base, p):
    x1 = d.cols[v1]
    x2 = d.cols[v2]
    miss = p.opts.has('missing', 1)
    sel = base.copy()
    if not miss:
        if not d.isstr(v1):
            sel &= ~np.isnan(x1)
        if not d.isstr(v2):
            sel &= ~np.isnan(x2)
    a, b = x1[sel], x2[sel]
    l1 = _levels(d, v1, a, miss)
    l2 = _levels(d, v2, b, miss)
    T = np.zeros((len(l1), len(l2)))
    for i, u in enumerate(l1):
        for j, w in enumerate(l2):
            T[i, j] = np.sum((a == u) & (b == w))
    for k_, M_ in (('matcell', T), ('matrow', np.array(l1, float).reshape(-1, 1) if not d.isstr(v1) else None), ('matcol', np.array(l2, float).reshape(1, -1) if not d.isstr(v2) else None)):
        if p.opts.get(k_) and M_ is not None:
            ip.matrices[p.opts.get(k_).strip()] = E.Matrix(M_)
    nofr, expd = p.opts.has('nofreq'), p.opts.has('expected', 1)
    row = p.opts.has('row', 1)
    col = p.opts.has('column', 3)
    cell = p.opts.has('cell', 2)
    nol = p.opts.has('nolabel')
    labw = max(10, min(20, max([len(_lab(d, v1, l, nol)) for l in l1])))
    cw = 11
    tot = T.sum()
    rs = T.sum(axis=1)
    cs = T.sum(axis=0)
    row_ = lambda f, last: ''.join(f'{f(j):>{10 if j == 0 else 11}}' for j in range(len(l2))) + f' |{last:>10} \n'
    ip.txt('\n')
    if (row or col or cell or expd) and not p.opts.has('nokey'):
        ip.txt('+-------------------+\n| Key               |\n|-------------------|\n')
        if True:
            ip.txt('|     frequency     |\n' if not nofr else '')
        if expd:
            ip.txt('| expected frequency|\n')
        if row:
            ip.txt('|  row percentage   |\n')
        if col:
            ip.txt('| column percentage |\n')
        if cell:
            ip.txt('|  cell percentage  |\n')
        ip.txt('+-------------------+\n\n')
    if nofr and not (row or col or cell or expd):
        return _tab_tests(ip, p, T, l1, l2, rs, cs, tot)
    width = cw * len(l2)
    line = '-' * (labw + 1) + '+' + '-' * width + '+' + '-' * 10 + '\n'
    hw = _wrap_label(d, v1, labw)
    hw = [''] * (2 - len(hw)) + hw
    for h in hw[:-2]:
        ip.txt(f'{h:>{labw}} |\n')
    ct = abbrev(d.varlab.get(v2) or v2, width)
    ip.txt(f'{hw[-2]:>{labw}} |{" " * ((width - len(ct)) // 2) + ct}'.rstrip() + '\n')
    ip.txt(f'{hw[-1]:>{labw}} |' + ''.join(f'{_lab(d, v2, l, nol)[:9]:>{10 if j == 0 else 11}}' for j, l in enumerate(l2)) + f' |{"Total":>10}\n' + line)
    several = (not nofr) + expd + row + col + cell > 1

    def block(lab, i):
        n_ = rs[i] if i is not None else tot
        t_ = T[i] if i is not None else cs
        pc = lambda x, q: f'{100 * x / q if q else 0:.2f}'
        L = []
        if not nofr:
            L.append((lambda j: comma_int(t_[j]), comma_int(n_)))
        if expd:
            L.append((lambda j: f'{n_ * cs[j] / tot:.1f}', f'{n_:.1f}'))
        if row:
            L.append((lambda j: pc(t_[j], n_), '100.00'))
        if col:
            L.append((lambda j: pc(t_[j], cs[j]), pc(n_, tot)))
        if cell:
            L.append((lambda j: pc(t_[j], tot), pc(n_, tot)))
        for q, (f, last) in enumerate(L):
            ip.txt(f'{lab if q == 0 else "":>{labw}} |')
            ip.res(row_(f, last))
    for i, u in enumerate(l1):
        block(_lab(d, v1, u, nol)[:labw], i)
        if several or i == len(l1) - 1:
            ip.txt(line)
    block('Total', None)
    _tab_tests(ip, p, T, l1, l2, rs, cs, tot)


def _tab_tests(ip, p, T, l1, l2, rs, cs, tot):
    res = {'N': tot, 'r': len(l1), 'c': len(l2)}
    if p.opts.has('chi2', 2) or True:
        E_ = np.outer(rs, cs) / tot if tot else T
        with np.errstate(all='ignore'):
            chi2 = np.nansum((T - E_) ** 2 / E_)
        df = (len(l1) - 1) * (len(l2) - 1)
        res['chi2'] = chi2
        res['p'] = sps.chi2.sf(chi2, df) if df > 0 else np.nan
        if p.opts.has('chi2', 2) or p.opts.has('all'):
            ip.txt(f'\n{"Pearson chi2(" + str(df) + ") = ":>28}')
            ip.res(f'{chi2:8.4f}')
            ip.txt('   Pr = ')
            ip.res(f'{res["p"]:5.3f}\n')
    o = p.opts
    al = o.has('all')
    if o.has('lrchi2', 2) or al:
        with np.errstate(all='ignore'):
            g2 = 2 * np.nansum(np.where(T > 0, T * np.log(T / E_), 0))
        ip.txt(f'{"Likelihood-ratio chi2(" + str(df) + ") = ":>28}')
        ip.res(f'{g2:8.4f}')
        ip.txt('   Pr = ')
        ip.res(f'{sps.chi2.sf(g2, df):5.3f}\n')
        res.update(chi2_lr=g2, p_lr=sps.chi2.sf(g2, df))
    if re.search(r'\bV\b', o.raw or '') or al:
        v = math.sqrt(chi2 / tot / min(len(l1) - 1, len(l2) - 1))
        if T.shape == (2, 2):
            v *= np.sign(T[0, 0] * T[1, 1] - T[0, 1] * T[1, 0])
        ip.txt(f'{"Cramér" + chr(39) + "s V = ":>28}')
        ip.res(f'{v:8.4f}\n')
        res['CramersV'] = v
    if o.has('gamma', 1) or o.has('taub', 1) or al:
        r, c = T.shape
        A = np.array([[T[k + 1:, m + 1:].sum() + T[:k, :m].sum() for m in range(c)] for k in range(r)])
        D = np.array([[T[k + 1:, :m].sum() + T[:k, m + 1:].sum() for m in range(c)] for k in range(r)])
        P_, Q_ = (T * A).sum(), (T * D).sum()
        if o.has('gamma', 1) or al:
            g = (P_ - Q_) / (P_ + Q_)
            ase = 4 / (P_ + Q_) ** 2 * math.sqrt((T * (Q_ * A - P_ * D) ** 2).sum())
            ip.txt(f'{"gamma = ":>28}')
            ip.res(f'{g:8.4f}  ASE = {ase:.3f}\n')
            res.update(gamma=g, ase_gam=ase)
        if o.has('taub', 1) or al:
            wr, wc = tot ** 2 - (rs ** 2).sum(), tot ** 2 - (cs ** 2).sum()
            w = math.sqrt(wr * wc)
            t = (P_ - Q_) / w
            v_ = rs[:, None] * wc + cs[None, :] * wr
            ase = math.sqrt(max((T * (2 * w * (A - D) + t * v_) ** 2).sum() - tot ** 3 * t ** 2 * (wr + wc) ** 2, 0)) / w ** 2
            ip.txt(f'{"Kendall" + chr(39) + "s tau-b = ":>28}')
            ip.res(f'{t:8.4f}  ASE = {ase:.3f}\n')
            res.update(taub=t, ase_taub=ase)
    if o.has('exact', 1):
        pe = fisher_exact(T.astype(int))
        ip.txt(f'{"Fisher" + chr(39) + "s exact = ":>28}')
        ip.res(f'{pe:>22.3f}\n')
        res['p_exact'] = pe
        if T.shape == (2, 2):
            p1 = min(sps.fisher_exact(T, 'less')[1], sps.fisher_exact(T, 'greater')[1])
            ip.txt(f'{"1-sided Fisher" + chr(39) + "s exact = ":>28}')
            ip.res(f'{p1:>22.3f}\n')
            res['p1_exact'] = p1
    ip.set_r(scalars=res)


def fisher_exact(T, cap=3000000):
    """Two-sided Fisher exact p-value for an r x c table, by dynamic programming over columns."""
    from scipy.special import gammaln
    T = T[T.sum(1) > 0][:, T.sum(0) > 0]
    if T.shape[0] > T.shape[1]:
        T = T.T
    lf = gammaln(np.arange(T.sum() + 1) + 1.0)
    rs, cs = tuple(int(x) for x in T.sum(1)), sorted((int(x) for x in T.sum(0)), reverse=True)
    base = sum(lf[x] for x in rs) + sum(lf[x] for x in cs) - lf[T.sum()]
    obs = base - lf[T].sum()

    def splits(rem, k):
        if len(rem) == 1:
            if k <= rem[0]:
                yield (k,)
            return
        for x in range(max(0, k - sum(rem[1:])), min(rem[0], k) + 1):
            for y in splits(rem[1:], k - x):
                yield (x,) + y
    st = {rs: {0.0: 1.0}}
    work = 0
    for k in cs[:-1]:
        nx = {}
        for rem, ds in st.items():
            for s in splits(rem, k):
                q = -sum(lf[x] for x in s)
                t = nx.setdefault(tuple(sorted(a - b for a, b in zip(rem, s))), {})
                for v, m in ds.items():
                    z = round(v + q, 9)
                    t[z] = t.get(z, 0.0) + m
                work += len(ds)
                if work > cap:
                    raise StataError('exceeded memory limits computing the exact test; use chi2 or a smaller table', 910)
        st = nx
    tot = 0.0
    for rem, ds in st.items():
        q = -sum(lf[x] for x in rem)
        for v, m in ds.items():
            lp = base + v + q
            if lp <= obs + 1e-7:
                tot += m * math.exp(lp)
    return min(1.0, tot)


def _tab_summ(ip, d, vars_, sv, base, p):
    y = d.cols[sv]
    o = p.opts
    only = [o.has(k, 2) for k in ('means', 'standard', 'freq')]
    show = [(w if any(only) else True) and not o.has('no' + k) for k, w in zip(('means', 'standard', 'freq'), only)]
    tt = [t_ for t_, q in zip(('Means', 'Standard Deviations', 'Frequencies'), show) if q]
    ttl = ', '.join(tt[:-1]) + (' and ' if len(tt) > 1 else '') + tt[-1] if tt else ''
    if len(vars_) == 1:
        v = vars_[0]
        x = d.cols[v]
        sel = base & ~np.isnan(x) if not d.isstr(v) else base
        lv = _levels(d, v, x[sel], False)
        labw = max(11, min(38, max([len(_lab(d, v, l)) for l in lv] + [0])))
        hw = _wrap_label(d, v, labw)
        hw = [''] * (2 - len(hw)) + hw
        ip.txt('\n' + ''.join(f'{h:>{labw}} |\n' for h in hw[:-2]) + f'{hw[-2]:>{labw}} |{"":<10}Summary of {d.varlab.get(sv) or sv}\n')
        gc = lambda z: fmt_num(z, '%10.0gc').strip() if z == z else '.'
        ip.txt(f'{hw[-1]:>{labw}} |' + ''.join(f'{h:>12}' for h, q in zip(('Mean', 'Std. dev.', 'Freq.'), show) if q) + '\n')
        ip.txt('-' * (labw + 1) + '+------------------------------------\n')
        for l in lv + ['__total__']:
            s = sel & (x == l) if l != '__total__' else sel
            yy = y[s]
            yy = yy[~np.isnan(yy)]
            if l == '__total__':
                ip.txt('-' * (labw + 1) + '+------------------------------------\n')
                ip.txt(f'{"Total":>{labw}} |')
            else:
                ip.txt(f'{_lab(d, v, l)[:labw]:>{labw}} |')
            ip.res(''.join(f'{h:>12}' for h, q in zip((gc(yy.mean() if yy.size else np.nan), gc(yy.std(ddof=1) if yy.size > 1 else 0.0), comma_int(yy.size)), show) if q) + '\n')
        return
    v1, v2 = vars_[0], vars_[1]
    x1, x2 = d.cols[v1], d.cols[v2]
    sel = base & ~np.isnan(x1) & ~np.isnan(x2)
    l1 = _levels(d, v1, x1[sel], False)
    l2 = _levels(d, v2, x2[sel], False)
    ip.txt(f'\n{ttl + " of " + (d.varlab.get(sv) or sv):^60}\n\n')
    hw = _wrap_label(d, v1, 10)
    hw = [''] * (2 - len(hw)) + hw
    ip.txt(''.join(f'{h:>10} |\n' for h in hw[:-2]) + f'{hw[-2]:>10} |{abbrev(d.varlab.get(v2) or v2, 11 * len(l2)):^{11 * len(l2)}} |\n')
    ip.txt(f'{hw[-1]:>10} |' + ''.join(f'{_lab(d, v2, l)[:10]:>11}' for l in l2) + f' |{"Total":>11}\n')
    ip.txt('-' * 11 + '+' + '-' * (11 * len(l2)) + '-+' + '-' * 11 + '\n')
    for u in l1 + ['__t']:
        cells = []
        for w in l2 + ['__t']:
            s = sel.copy()
            if u != '__t':
                s &= x1 == u
            if w != '__t':
                s &= x2 == w
            yy = y[s]
            yy = yy[~np.isnan(yy)]
            cells.append(yy)
        if u == '__t':
            ip.txt('-' * 11 + '+' + '-' * (11 * len(l2)) + '-+' + '-' * 11 + '\n')
        lab = 'Total' if u == '__t' else _lab(d, v1, u)[:10]
        fs = (lambda c: g_fmt(c.mean() if c.size else np.nan, 9), lambda c: g_fmt(c.std(ddof=1) if c.size > 1 else np.nan, 9), lambda c: comma_int(c.size))
        for f, q in zip(fs, show):
            if q:
                ip.txt(f'{lab:>10} |')
                ip.res(''.join(f'{f(c):>11}' for c in cells[:-1]) + f' |{f(cells[-1]):>11}\n')
                lab = ''


# ------------------------------------------------------------------ tabstat
@command('tabstat')
def cmd_tabstat(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body))
    stats = (p.opts.get('statistics', 2) or p.opts.get('stats') or 'mean').split()
    byv = d.resolve(p.opts.get('by')) if p.opts.has('by') else None
    base = ip.mark(p)

    def calc(x, st):
        x = x[~np.isnan(x)]
        if st in ('n', 'count', 'N'):
            return float(x.size)
        if not x.size:
            return np.nan
        return {'mean': x.mean(), 'sd': x.std(ddof=1) if x.size > 1 else np.nan, 'min': x.min(),
                'max': x.max(), 'sum': x.sum(), 'median': _stata_pctile(x, 50), 'p50': _stata_pctile(x, 50),
                'p25': _stata_pctile(x, 25), 'p75': _stata_pctile(x, 75), 'range': x.max() - x.min(),
                'var': x.var(ddof=1) if x.size > 1 else np.nan, 'iqr': _stata_pctile(x, 75) - _stata_pctile(x, 25),
                'cv': x.std(ddof=1) / x.mean() if x.size > 1 else np.nan,
                'semean': x.std(ddof=1) / np.sqrt(x.size) if x.size > 1 else np.nan}.get(st, np.nan)
    if byv and len(vars_) > 1 and not (p.opts.get('columns') or p.opts.get('col') or '').strip().lower().startswith('s'):
        bx = d.cols[byv]
        lv = _levels(d, byv, bx[base], False)
        statnm = {'mean': 'Mean', 'sd': 'SD', 'n': 'N', 'count': 'N', 'min': 'Min', 'max': 'Max', 'sum': 'Sum',
                  'median': 'p50', 'p50': 'p50', 'p25': 'p25', 'p75': 'p75', 'var': 'Variance', 'range': 'Range',
                  'iqr': 'IQR', 'cv': 'CV', 'semean': 'SE(mean)'}
        ip.txt(f'\nSummary statistics: {", ".join(statnm.get(st, st) for st in stats)}\n'
               f'Group variable: {byv} {("(" + d.varlab[byv] + ")") if byv in d.varlab else ""}\n')
        for j0 in range(0, len(vars_), 8):
            vs = vars_[j0:j0 + 8]
            w = 10 * len(vs)
            ip.txt(f'\n{abbrev(byv, 8):>8} |' + ''.join(f'{abbrev(v, 9):>10}' for v in vs) + '\n')
            ip.txt('-' * 9 + '+' + '-' * w + '\n')
            for l, s_ in [(l, base & (bx == l)) for l in lv] + [('__total__', base)]:
                if l == '__total__':
                    ip.txt('-' * 9 + '+' + '-' * w + '\n')
                for k, st in enumerate(stats):
                    lab = ('Total' if l == '__total__' else _lab(d, byv, l)[:8]) if k == 0 else ''
                    ip.txt(f'{lab:>8} |')
                    ip.res(''.join(f'{g_fmt(calc(d.cols[v][s_], st), 9):>10}' for v in vs) + '\n')
            ip.txt('-' * 9 + '-' * (w + 1) + '\n')
        return
    if byv and len(vars_) > 1:   # columns(statistics): one row per variable within each group
        bx = d.cols[byv]
        lv = _levels(d, byv, bx[base], False)
        ip.txt(f'\nSummary for variables: {" ".join(vars_)}\nGroup variable: {byv} {("(" + d.varlab[byv] + ")") if byv in d.varlab else ""}\n\n')
        w = 10 * len(stats)
        ip.txt(f'{abbrev(byv, 8):<8} {"Variable":>12} |' + ''.join(f'{s_:>10}' for s_ in stats) + '\n')
        ip.txt('-' * 22 + '+' + '-' * w + '\n')
        for l, s_ in [(l, base & (bx == l)) for l in lv] + [('__total__', base)]:
            for k, v in enumerate(vars_):
                lab = ('Total' if l == '__total__' else _lab(d, byv, l)[:8]) if k == 0 else ''
                ip.txt(f'{lab:<8} {abbrev(v):>12} |')
                ip.res(''.join(f'{g_fmt(calc(d.cols[v][s_], st), 9):>10}' for st in stats) + '\n')
            ip.txt('-' * 22 + '+' + '-' * w + '\n')
        return
    if byv:
        bx = d.cols[byv]
        lv = _levels(d, byv, bx[base], False)
        v = vars_[0]
        ip.txt(f'\nSummary for variables: {" ".join(vars_)}\nGroup variable: {byv} {("(" + d.varlab[byv] + ")") if byv in d.varlab else ""}\n\n')
        ip.txt(f'{abbrev(byv, 8):>8} |' + ''.join(f'{s:>10}' for s in stats) + '\n')
        ip.txt('-' * 9 + '+' + '-' * (10 * len(stats)) + '\n')
        for l in lv:
            s = base & (bx == l)
            ip.txt(f'{_lab(d, byv, l)[:8]:>8} |')
            ip.res(''.join(f'{g_fmt(calc(d.cols[v][s], st), 9):>10}' for st in stats) + '\n')
        ip.txt('-' * 9 + '+' + '-' * (10 * len(stats)) + '\n')
        ip.txt(f'{"Total":>8} |')
        ip.res(''.join(f'{g_fmt(calc(d.cols[v][base], st), 9):>10}' for st in stats) + '\n')
        ip.txt('-' * 9 + '-' * (10 * len(stats) + 1) + '\n')
        return
    ip.txt(f'\n{"Variable":>12} |' + ''.join(f'{s:>10}' for s in stats) + '\n')
    ip.txt('-' * 13 + '+' + '-' * (10 * len(stats)) + '\n')
    for v in vars_:
        ip.txt(f'{abbrev(v):>12} |')
        ip.res(''.join(f'{g_fmt(calc(d.cols[v][base], st), 9):>10}' for st in stats) + '\n')
    ip.txt('-' * 13 + '-' * (10 * len(stats) + 1) + '\n')


# ------------------------------------------------------------------ ttest
@command('ttest')
def cmd_ttest(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    base = ip.mark(p)
    body = p.body.strip()
    m = re.match(r'^(\S+)\s*==\s*(\S+)$', body)
    if m and not p.opts.has('by'):
        v = d.resolve(m.group(1))
        x = d.cols[v][base]
        x = x[~np.isnan(x)]
        try:
            mu0 = float(m.group(2))
            _ttest_one(ip, v, x, mu0)
        except ValueError:
            v2 = d.resolve(m.group(2))
            sel = base & ~np.isnan(d.cols[v]) & ~np.isnan(d.cols[v2])
            diff = d.cols[v][sel] - d.cols[v2][sel]
            _ttest_one(ip, 'diff', diff, 0.0)
        return
    v = d.resolve(body)
    g = d.resolve(p.opts.get('by'))
    x = d.cols[v]
    gv = d.cols[g]
    sel = base & ~np.isnan(x) & ~np.isnan(gv)
    lv = sorted(np.unique(gv[sel]))
    if len(lv) != 2:
        raise StataError('more than 2 groups found, only 2 allowed', 420)
    unequal = p.opts.has('unequal', 3)
    a = x[sel & (gv == lv[0])]
    b = x[sel & (gv == lv[1])]
    n1, n2 = a.size, b.size
    m1, m2 = a.mean(), b.mean()
    s1, s2 = a.std(ddof=1), b.std(ddof=1)
    if unequal:
        se = math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
        df = (s1 ** 2 / n1 + s2 ** 2 / n2) ** 2 / ((s1 ** 2 / n1) ** 2 / (n1 - 1) + (s2 ** 2 / n2) ** 2 / (n2 - 1))
    else:
        sp = math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
        se = sp * math.sqrt(1 / n1 + 1 / n2)
        df = n1 + n2 - 2
    t = (m1 - m2) / se
    lab1 = _lab(d, g, lv[0])[:8]
    lab2 = _lab(d, g, lv[1])[:8]
    ip.txt(f'\nTwo-sample t test with {"unequal" if unequal else "equal"} variances\n')
    ip.txt('-' * 78 + '\n')
    ip.txt('   Group |     Obs        Mean    Std. err.   Std. dev.   [95% conf. interval]\n')
    ip.txt('---------+' + '-' * 68 + '\n')
    allx = np.concatenate([a, b])
    for lab, xx in ((lab1, a), (lab2, b)):
        _trow(ip, lab, xx)
    ip.txt('---------+' + '-' * 68 + '\n')
    _trow(ip, 'Combined', allx)
    ip.txt('---------+' + '-' * 68 + '\n')
    crit = sps.t.ppf(0.975, df)
    ip.txt(f'{"diff":>8} |')
    ip.res(f'{"":>8}{g_fmt(m1 - m2, 9):>12}{g_fmt(se, 9):>12}{"":>12}{g_fmt(m1 - m2 - crit * se, 9):>12}{g_fmt(m1 - m2 + crit * se, 9):>12}\n')
    ip.txt('-' * 78 + '\n')
    ip.txt(f'    diff = mean({lab1}) - mean({lab2})'.ljust(66) + 't = ')
    ip.res(f'{t:8.4f}\n')
    ip.txt('H0: diff = 0' + ' ' * (40 if not unequal else 28) + ("Satterthwaite's " if unequal else '') + 'degrees of freedom = ')
    ip.res(f'{g_fmt(df, 8):>8}\n\n')
    pl = sps.t.cdf(t, df)
    pu = sps.t.sf(t, df)
    p2 = 2 * sps.t.sf(abs(t), df)
    ip.txt('    Ha: diff < 0                 Ha: diff != 0                 Ha: diff > 0\n')
    ip.txt(' Pr(T < t) = ')
    ip.res(f'{pl:6.4f}')
    ip.txt('         Pr(|T| > |t|) = ')
    ip.res(f'{p2:6.4f}')
    ip.txt('          Pr(T > t) = ')
    ip.res(f'{pu:6.4f}\n')
    ip.set_r(scalars={'N_1': n1, 'N_2': n2, 'mu_1': m1, 'mu_2': m2, 'sd_1': s1, 'sd_2': s2, 'se': se,
                      't': t, 'df_t': df, 'p': p2, 'p_l': pl, 'p_u': pu, 'sd': allx.std(ddof=1), 'level': 95})


def _trow(ip, lab, xx):
    n = xx.size
    m = xx.mean()
    sd = xx.std(ddof=1)
    se = sd / math.sqrt(n)
    crit = sps.t.ppf(0.975, n - 1)
    ip.txt(f'{lab:>8} |')
    ip.res(f'{comma_int(n):>8}{g_fmt(m, 9):>12}{g_fmt(se, 9):>12}{g_fmt(sd, 9):>12}{g_fmt(m - crit * se, 9):>12}{g_fmt(m + crit * se, 9):>12}\n')


def _ttest_one(ip, v, x, mu0):
    n = x.size
    m = x.mean()
    sd = x.std(ddof=1)
    se = sd / math.sqrt(n)
    t = (m - mu0) / se
    df = n - 1
    ip.txt('\nOne-sample t test\n' + '-' * 78 + '\n')
    ip.txt('Variable |     Obs        Mean    Std. err.   Std. dev.   [95% conf. interval]\n')
    ip.txt('---------+' + '-' * 68 + '\n')
    _trow(ip, abbrev(v, 8), x)
    ip.txt('-' * 78 + '\n')
    ip.txt(f'    mean = mean({v})'.ljust(66) + 't = ')
    ip.res(f'{t:8.4f}\n')
    ip.txt(f'H0: mean = {g_fmt(mu0)}'.ljust(52) + 'Degrees of freedom = ')
    ip.res(f'{df:>8}\n')
    ip.set_r(scalars={'N_1': n, 'mu_1': m, 'sd_1': sd, 'se': se, 't': t, 'df_t': df,
                      'p': 2 * sps.t.sf(abs(t), df)})


# ------------------------------------------------------------------ mean
@command('mean')
def cmd_mean(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body))
    base = ip.mark(p)
    for v in vars_:
        base &= ~np.isnan(d.cols[v])
    over = d.resolve(p.opts.get('over')) if p.opts.has('over') else None
    cells = []
    if over:
        base &= ~np.isnan(d.cols[over])
        lv = sorted(np.unique(d.cols[over][base]))
        for v in vars_:
            for l in lv:
                cells.append((v, l, base & (d.cols[over] == l)))
    else:
        for v in vars_:
            cells.append((v, None, base))
    N = int(base.sum())
    b, se, names = [], [], []
    for v, l, s in cells:
        x = d.cols[v][s]
        b.append(x.mean())
        se.append(x.std(ddof=1) / math.sqrt(x.size) if x.size > 1 else np.nan)
        names.append(f'c.{v}@{g_fmt(l)}.{over}' if over else v)
    df = N - 1
    crit = sps.t.ppf(0.975, df)
    ip.txt(f'\nMean estimation{"Number of obs = ":>41}')
    ip.res(f'{comma_int(N)}\n\n')
    ip.txt('-' * 63 + '\n')
    ip.txt('              |       Mean   Std. err.     [95% conf. interval]\n')
    ip.txt('--------------+' + '-' * 48 + '\n')
    prev = None
    for (v, l, s), bb, ss in zip(cells, b, se):
        if over:
            if v != prev:
                ip.txt(f'{("c." + v + "@" + over)[:13]:<13} |\n')
                prev = v
            lab = _lab(d, over, l)[:12]
            ip.txt(f'{lab:>13} |')
        else:
            ip.txt(f'{abbrev(v, 13):>13} |')
        ip.res(f'{g_fmt(bb, 9):>11}{g_fmt(ss, 9):>12}{g_fmt(bb - crit * ss, 9):>14}{g_fmt(bb + crit * ss, 9):>12}\n')
    ip.txt('-' * 63 + '\n')
    b = np.array(b)
    se = np.array(se)
    tab = np.vstack([b, se, b / se, 2 * sps.t.sf(np.abs(b / se), df), b - crit * se, b + crit * se,
                     np.full_like(b, df), np.full_like(b, crit), np.zeros_like(b)])
    T = E.Matrix(tab, ['b', 'se', 't', 'pvalue', 'll', 'ul', 'df', 'crit', 'eform'], names)
    ip.set_r(matrices={'table': T})
    ip.set_estimation({'names': names, 'b': b, 'V': np.diag(se ** 2), 'sample': base,
                       'scalars': {'N': N, 'df_r': df}, 'macros': {'cmd': 'mean'}})
    ip.r.matrices['table'] = T


# ------------------------------------------------------------------ correlate / pwcorr
@command('correlate', 'pwcorr')
def cmd_correlate(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body))
    base = ip.mark(p)
    k = len(vars_)
    X = np.column_stack([d.cols[v] for v in vars_])
    if cmd == 'correlate':
        sel = base & ~np.isnan(X).any(axis=1)
        C = np.atleast_2d(np.corrcoef(X[sel].T))
        ip.txt(f'(obs={comma_int(int(sel.sum()))})\n\n')
        if p.opts.has('covariance', 1):
            Cv = np.atleast_2d(np.cov(X[sel].T))
            _cov_table(ip, vars_, Cv)
            ip.set_r(scalars={'N': int(sel.sum()), 'rho': C[0, 1] if k > 1 else 1.0, 'cov_12': Cv[0, 1] if k > 1 else np.nan, 'Var_1': Cv[0, 0]}, matrices={'C': E.Matrix(Cv, vars_, vars_)})
            return
        _corr_table(ip, vars_, C, None, None)
        ip.set_r(scalars={'N': int(sel.sum()), 'rho': C[0, 1] if k > 1 else 1.0},
                 matrices={'C': E.Matrix(C, vars_, vars_)})
        return
    C = np.eye(k)
    P = np.zeros((k, k))
    Nn = np.zeros((k, k))
    for i in range(k):
        for j in range(i):
            s = base & ~np.isnan(X[:, i]) & ~np.isnan(X[:, j])
            r = np.corrcoef(X[s, i], X[s, j])[0, 1]
            n = s.sum()
            t = r * math.sqrt((n - 2) / (1 - r * r)) if abs(r) < 1 else np.inf
            C[i, j] = C[j, i] = r
            P[i, j] = P[j, i] = 2 * sps.t.sf(abs(t), n - 2)
            Nn[i, j] = n
    star = float(p.opts.get('star')) if p.opts.has('star') else None
    _corr_table(ip, vars_, C, P if (star or p.opts.has('sig')) else None, star, sig=p.opts.has('sig'))
    ip.set_r(matrices={'C': E.Matrix(C, vars_, vars_)})


def _cov_table(ip, vars_, C):
    for j0 in range(0, len(vars_), 6):
        js = range(j0, min(len(vars_), j0 + 6))
        ip.txt(f'{"":>13}|' + ''.join(f'{abbrev(vars_[j], 8):>9}' for j in js) + '\n' + '-' * 13 + '+' + '-' * (9 * len(js)) + '\n')
        for i in range(j0, len(vars_)):
            ip.txt(f'{abbrev(vars_[i]):>12} |')
            ip.res(''.join(f'{g_fmt(C[i, j], 7):>9}' for j in js if j <= i) + '\n')
        ip.txt('\n')


def _corr_table(ip, vars_, C, P, star, sig=False):
    k = len(vars_)
    for j0 in range(0, k, 6):
        js = range(j0, min(k, j0 + 6))
        ip.txt(f'{"":>13}|' + ''.join(f'{abbrev(vars_[j], 8):>9}' for j in js) + '\n')
        ip.txt('-' * 13 + '+' + '-' * (9 * len(js)) + '\n')
        for i in range(j0, k):
            ip.txt(f'{abbrev(vars_[i]):>12} |')
            cells = ''
            for j in js:
                if j > i:
                    break
                s = f'{C[i, j]:.4f}'
                if i == j:
                    s = '1.0000'
                st = '*' if (star and P is not None and i != j and P[i, j] < star) else ' '
                cells += f'{s:>8}{st}'
            ip.res(cells.rstrip() + '\n')
            if sig and P is not None:
                ip.txt(f'{"":>12} |')
                ip.res(''.join(f'{P[i, j]:>8.4f} ' if j < i else '         ' for j in js if j <= i) + '\n')
        ip.txt('\n')
