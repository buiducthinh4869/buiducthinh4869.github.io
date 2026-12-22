"""Prefix commands: bootstrap, jackknife, permute, simulate, statsby, rolling, nestreg, stepwise, and vce(bootstrap|jackknife)."""
import itertools
import math
import re

import numpy as np
from scipy import stats as sps

from . import expr as E
from . import grp
from .data import Data
from .design import coef_table
from .errors import StataError
from .fmt import g_fmt, comma_int, num_to_macro, abbrev
from .interp import command, prefix, alias
from .syntax import parse_command, split_top, find_top, Options

alias('bootstrap', 'bs', 'bstrap')
alias('jackknife', 'jknife')
alias('simulate', 'simul', 'sim')
alias('stepwise', 'sw')


def _exprs(ip, spec):
    """'m=r(mean) sd=(r(sd)/2) _b _se' -> list of (name, expression or '_b'/'_se')."""
    out = []
    s = re.sub(r'\s*=\s*', '=', spec.strip())
    n = 0
    for t in split_top(s):
        if t in ('_b', '_se'):
            out.append((None, t))
            continue
        m = re.match(r'^\(?([A-Za-z_]\w*)=(.*?)$', t, re.S)
        if m and not t.startswith('(') or (m and t.startswith('(') and not t.startswith('((')):
            ex = m.group(2)
            if t.startswith('(') and ex.endswith(')') and ex.count('(') < ex.count(')'):
                ex = ex[:-1]
            out.append((m.group(1), ex))
        else:
            n += 1
            out.append((f'_bs_{n}', t))
    return out


def _collect(ip, exs):
    names, vals = [], []
    for nm, ex in exs:
        if ex in ('_b', '_se'):
            est = ip.est
            if est is None:
                raise StataError('last estimates not found', 301)
            for i, c in enumerate(est['names']):
                if est['V'][i, i] > 0 or not re.search(r'\bo\.|^\d+[bo]', c):
                    names.append((c if ex == '_b' else f'se:{c}'))
                    vals.append(est['b'][i] if ex == '_b' else math.sqrt(max(est['V'][i, i], 0)))
        else:
            names.append(nm)
            v = ip.eval_scalar(ip.expand(ex))
            vals.append(float(v) if not isinstance(v, str) else np.nan)
    return names, np.array(vals, float)


def _run_quiet(ip, inner):
    ip.quiet += 1
    n = ip.noisy
    ip.noisy = 0
    try:
        ip.dispatch(inner)
    finally:
        ip.quiet -= 1
        ip.noisy = n


def _has_default(ip, inner):
    """Estimation commands default to _b; r-class commands need explicit expressions."""
    return ip.est is not None


def subset(d, idx):
    """Rows idx of a dataset (repeats allowed); columns share nothing with the original."""
    n = Data()
    n.__dict__.update({k: v for k, v in d.__dict__.items()})
    n.vars, n.types = list(d.vars), dict(d.types)
    n.varlab, n.vallab, n.formats = dict(d.varlab), dict(d.vallab), dict(d.formats)
    n.labels, n.chars = d.labels, d.chars
    n.cols = {v: d.cols[v][idx] for v in d.vars}
    n.n = len(idx)
    n.ts = dict(d.ts) if d.ts else None
    n.sortedby = []
    return n


def boot_indices(ip, d, rng_n, strata, cluster, size):
    """One bootstrap draw: observation numbers and new cluster numbers."""
    if cluster is None:
        if strata is None:
            m = size or len(rng_n)
            return rng_n[np.floor(ip.mt.random(m) * len(rng_n)).astype(int)], None
        parts = []
        for s in range(int(strata.max()) + 1):
            r = rng_n[strata == s]
            parts.append(r[np.floor(ip.mt.random(size or len(r)) * len(r)).astype(int)])
        return np.concatenate(parts), None
    parts, newid, k = [], [], 0
    st = strata if strata is not None else np.zeros(len(rng_n), int)
    for s in range(int(st.max()) + 1):
        c = cluster[st == s]
        r = rng_n[st == s]
        u, inv = np.unique(c, return_inverse=True)
        o = np.argsort(inv, kind='stable')
        cnt = np.bincount(inv)
        start = np.r_[0, np.cumsum(cnt)[:-1]]
        pick = np.floor(ip.mt.random(size or len(u)) * len(u)).astype(int)
        for q in pick:
            ii = r[o[start[q]:start[q] + cnt[q]]]
            parts.append(ii)
            newid.append(np.full(len(ii), k + 1.0))
            k += 1
    return np.concatenate(parts), np.concatenate(newid)


def _setup_groups(ip, opts, mask):
    d = ip.data
    idx = np.flatnonzero(mask)
    st = opts.get('strata', 3)
    cl = opts.get('cluster', 2)
    S = grp.codes([d.cols[v][idx] for v in d.expand_varlist(st.split())]) if st else None
    C = grp.codes([d.cols[v][idx] for v in d.expand_varlist(cl.split())]) if cl else None
    return idx, S, C, cl


def _sample_of(ip):
    d = ip.data
    if ip.est is not None and ip.est.get('sample') is not None and len(ip.est['sample']) == d.n:
        return ip.est['sample'].copy()
    return np.ones(d.n, dtype=bool)


def _seed(ip, opts):
    if opts.get('seed'):
        ip.dispatch(f'set seed {opts.get("seed")}')


def do_bootstrap(ip, exs, opts, inner, from_vce=False):
    d0 = ip.data
    _seed(ip, opts)
    reps = int(float(opts.get('reps', 1) or 50))
    ip.est = None if not from_vce else ip.est
    _run_quiet(ip, inner)
    is_est = ip.est is not None
    if not exs:
        if not is_est:
            raise StataError('expression list required, for example bootstrap r(mean): summarize x', 100)
        exs = [(None, '_b')]
    base = ip.est
    ebase = ip.e
    names, b0 = _collect(ip, exs)
    mask = _sample_of(ip) if is_est else np.ones(d0.n, dtype=bool)
    idx, S, C, cl = _setup_groups(ip, opts, mask)
    idc = opts.get('idcluster')
    group = opts.get('group')
    B = []
    fail = 0
    size = int(float(opts.get('size'))) if opts.get('size') else None
    rstate = ip.r
    try:
        for _ in range(reps):
            ii, nid = boot_indices(ip, d0, idx, S, C, size)
            d = subset(d0, ii)
            if nid is not None:
                pv = idc or (d.ts.get('panel') if d.ts and d.ts.get('panel') in (cl or '').split() else None)
                if pv:
                    if pv not in d.cols:
                        d.vars.append(pv)
                        d.types[pv], d.formats[pv] = 'long', '%12.0g'
                    d.cols[pv] = nid.copy()
                    if group and group in d.cols:
                        d.cols[group] = grp.codes([nid, d.cols[group]]) + 1.0
            ip.data = d
            try:
                _run_quiet(ip, inner)
                nm, v = _collect(ip, exs)
                if nm != names:
                    look = dict(zip([_cn(x) for x in nm], v))
                    v = np.array([look.get(_cn(x), np.nan) for x in names])
                if np.isnan(v).any():
                    raise StataError('missing', 1)
                B.append(v)
            except (StataError, np.linalg.LinAlgError, ZeroDivisionError, ValueError, IndexError):
                fail += 1
    finally:
        ip.data = d0
        ip.r = rstate
    if len(B) < 2:
        raise StataError('insufficient observations to compute bootstrap standard errors\nno results will be saved', 2000)
    B = np.array(B)
    V = np.atleast_2d(np.cov(B.T, ddof=1))
    if opts.has('mse'):
        V = (B - b0).T @ (B - b0) / len(B)
    sv = opts.get('saving', 2)
    if sv:
        _save_reps(ip, sv, names, B)
    ip.boot_last = {'names': names, 'B': B, 'b': b0, 'N': len(idx)}
    return names, b0, V, len(B), reps, fail, base, ebase, C


def _cn(x):
    from .interp import canon_coef
    if ':' in x:
        q, v = x.split(':', 1)
        return q + ':' + canon_coef(v)
    return canon_coef(x) if not x.startswith('/') else x


def _save_reps(ip, sv, names, B):
    from .data import write_dta
    fn = sv.split(',')[0].strip().strip('"')
    d = Data()
    d.n = len(B)
    for j, nm in enumerate(names):
        v = re.sub(r'\W', '_', '_b_' + nm if not re.match(r'^[A-Za-z_]\w*$', nm) or nm == '_cons' else nm)[:32]
        while v in d.cols:
            v = v[:29] + f'_{j}'
        d.add_var(v, B[:, j], 'double', label=nm)
    write_dta(d, ip.path(fn, ext='.dta'))


def _post_resampled(ip, names, b0, V, kind, base, ebase, reps, nobs, extra, title, fail=0, stat_t=None, note=None, header=None):
    """Install results: same coefficients as the original model with a resampled covariance matrix."""
    from .lang import posted, show_eqs
    is_b = base is not None and names == [n for i, n in enumerate(base['names'])]
    if is_b:
        est = dict(base)
        est['V'] = V
        est['b'] = b0
        est['stat'], est['df_r'] = ('t', stat_t) if stat_t else ('z', None)
        est['vce'] = kind.lower()
        est['scalars'] = {**base.get('scalars', {}), 'N_reps': reps}
        est['macros'] = {**base.get('macros', {}), 'vcetype': kind, 'vce': kind.lower()}
    else:
        est = posted(names, b0, V, base['sample'] if base is not None else np.ones(ip.data.n, bool), df_r=stat_t, N=nobs, cmd=(base or {}).get('cmd', kind.lower()),
                     depvar=(base or {}).get('depvar', '') if base is not None else '')
        est['macros']['vcetype'] = kind
        est['scalars']['N_reps'] = reps

    def replay(ip_):
        from .design import right_lines
        ip_.txt('\n')
        L = [title]
        R = [('Number of obs', comma_int(nobs)), ('Replications', comma_int(reps))]
        if is_b and base.get('k_eq', 1) == 1:
            from .estim import wald_test
            sl = [i for i, n in enumerate(names) if not n.endswith('_cons') and not n.startswith('/') and V[i, i] > 0]
            if sl:
                W, k, pv = wald_test(b0, V, sl, stat_t)
                R += [(f'F({k}, {stat_t})', f'{W:.2f}'), ('Prob > F', f'{pv:.4f}')] if stat_t else [(f'Wald chi2({k})', f'{W:.2f}'), ('Prob > chi2', f'{pv:.4f}')]
            for a, c in (('r2', 'R-squared'), ('r2_a', 'Adj R-squared'), ('rmse', 'Root MSE'), ('r2_p', 'Pseudo R2')):
                if a in base.get('scalars', {}) and base['scalars'][a] == base['scalars'][a]:
                    R.append((c, f'{base["scalars"][a]:.4f}'))
        right_lines(ip_, L, R)
        if header:
            ip_.txt('\n' + header)
        ip_.txt('\n')
        if note:
            ip_.txt(f'{note:>78}\n')
        keep = [i for i, n in enumerate(names) if not n.startswith('/')]
        aux = [[(names[i], b0[i], math.sqrt(max(V[i, i], 0)), True, None, None) for i in range(len(names)) if names[i].startswith('/')]]
        e2 = dict(est)
        e2.update(names=[names[i] for i in keep], b=np.asarray(b0)[keep], V=V[np.ix_(keep, keep)], colinfo=[est['colinfo'][i] for i in keep] if est.get('colinfo') else None)
        if keep:
            show_eqs(ip_, e2, robust=kind, aux=aux if aux[0] else None)
        else:
            e2.update(names=names, b=b0, V=V, colinfo=None)
            coef_table(ip_, e2, est['stat'], robust=kind)
        if fail:
            ip_.txt(f'Note: One or more parameters could not be estimated in {fail} {kind.lower()} replicates;\n      standard-error estimates include only complete replications.\n')
    est['replay'] = replay
    if is_b or base is not None:
        ip.set_estimation(est)
        if not is_b and ebase is not None:
            for k, v in ebase.scalars.items():
                ip.e.scalars.setdefault(k, v)
    else:
        ip.set_estimation(est)
    if extra:
        ip.e.matrices.update(extra)
    replay(ip)


@prefix('bootstrap', 'bs')
def pre_bootstrap(ip, name, spec, inner, by):
    k = find_top(spec, ',')
    ex, opts = (spec, Options('')) if k < 0 else (spec[:k], Options(spec[k + 1:]))
    ip.est_backup = ip.est
    names, b0, V, nb, reps, fail, base, ebase, C = do_bootstrap(ip, _exprs(ip, ex), opts, inner)
    nobs = int(base['scalars'].get('N', ip.data.n)) if base is not None else ip.data.n
    cl = opts.get('cluster', 2)
    note = f'(Replications based on {comma_int(int(C.max()) + 1)} clusters in {cl})' if C is not None else None
    hdr = None
    if base is None or any(e not in ('_b',) for _, e in _exprs(ip, ex)):
        hdr = f'      Command: {inner}\n' + ''.join(f'{n:>13}: {e}\n' for n, e in _exprs(ip, ex) if n)
    title = base['macros'].get('title', '') if base is not None and hdr is None else 'Bootstrap results'
    _post_resampled(ip, names, b0, V, 'Bootstrap', base, ebase, nb, nobs, None, title or 'Bootstrap results', fail, None, note, hdr)


def vce_prefix(ip, full, rest, k, v, by):
    """cmd ..., vce(bootstrap, reps(#)) handled by the prefix commands."""
    o = Options(rest[k + 1:])
    keep = ' '.join(f'{n}({a})' if a is not None else n for n, a in o.items if n != 'vce')
    inner = f'{full} {rest[:k]}' + (f', {keep}' if keep else '')
    a = v.split(',', 1)
    kind = a[0].split()[0]
    if by:
        raise StataError(f'vce({kind}) may not be combined with by', 190)
    sub = ', ' + (a[1] if len(a) > 1 else '')
    d = ip.data
    if full.startswith('xt') and d.ts and d.ts.get('panel') and 'cluster' not in sub:
        sub += f' cluster({d.ts["panel"]})'
    if 'bootstrap'.startswith(kind):
        pre_bootstrap(ip, 'bootstrap', '_b' + sub, inner, None)
    else:
        pre_jackknife(ip, 'jackknife', '_b' + sub, inner, None)


@prefix('jackknife')
def pre_jackknife(ip, name, spec, inner, by):
    k = find_top(spec, ',')
    ex, opts = (spec, Options('')) if k < 0 else (spec[:k], Options(spec[k + 1:]))
    d0 = ip.data
    ip.est = None
    _run_quiet(ip, inner)
    exs = _exprs(ip, ex)
    if not exs:
        if ip.est is None:
            raise StataError('expression list required', 100)
        exs = [(None, '_b')]
    base, ebase = ip.est, ip.e
    names, b0 = _collect(ip, exs)
    mask = _sample_of(ip) if base is not None else np.ones(d0.n, bool)
    idx = np.flatnonzero(mask)
    cl = opts.get('cluster', 2)
    g = grp.codes([d0.cols[v][idx] for v in d0.expand_varlist(cl.split())]) if cl else np.arange(len(idx))
    G = int(g.max()) + 1
    B, fail = [], 0
    try:
        for j in range(G):
            ip.data = subset(d0, idx[g != j])
            try:
                _run_quiet(ip, inner)
                nm, v = _collect(ip, exs)
                if nm != names:
                    look = dict(zip([_cn(x) for x in nm], v))
                    v = np.array([look.get(_cn(x), np.nan) for x in names])
                if np.isnan(v).any():
                    raise StataError('missing', 1)
                B.append(v)
            except (StataError, np.linalg.LinAlgError, ZeroDivisionError, ValueError, IndexError):
                fail += 1
    finally:
        ip.data = d0
    if len(B) < 2:
        raise StataError('insufficient observations to compute jackknife standard errors', 2000)
    B = np.array(B)
    n = len(B)
    dev = B - (b0 if opts.has('mse') else B.mean(0))
    V = np.atleast_2d((n - 1) / n * dev.T @ dev)
    nobs = int(base['scalars'].get('N', len(idx))) if base is not None else len(idx)
    note = f'(Replications based on {comma_int(G)} clusters in {cl})' if cl else None
    title = (base['macros'].get('title', '') if base is not None and names == base['names'] else '') or 'Jackknife results'
    _post_resampled(ip, names, b0, V, 'Jackknife', base, ebase, n, nobs, None, title, fail, n - 1, note)


@prefix('permute')
def pre_permute(ip, name, spec, inner, by):
    k = find_top(spec, ',')
    ex, opts = (spec, Options('')) if k < 0 else (spec[:k], Options(spec[k + 1:]))
    _seed(ip, opts)
    v, ex = ex.strip().split(None, 1)
    d0 = ip.data
    v = d0.resolve(v)
    exs = _exprs(ip, ex)
    _run_quiet(ip, inner)
    names, b0 = _collect(ip, exs)
    reps = int(float(opts.get('reps', 1) or 100))
    st = opts.get('strata', 3)
    S = grp.codes([d0.cols[x] for x in d0.expand_varlist(st.split())]) if st else np.zeros(d0.n, int)
    order = np.argsort(S, kind='stable')
    B = []
    orig = d0.cols[v]
    try:
        for _ in range(reps):
            u = ip.mt.random(d0.n)
            p = np.lexsort((u, S))
            x = np.empty_like(orig)
            x[order] = orig[p]
            d0.cols[v] = x
            _run_quiet(ip, inner)
            B.append(_collect(ip, exs)[1])
    finally:
        d0.cols[v] = orig
    B = np.array(B)
    ip.txt(f'\nMonte Carlo permutation results{"":<17}Number of obs     = {comma_int(d0.n):>10}\nPermutation variable: {v:<26}Number of permutations = {comma_int(reps):>5}\n\n      Command: {inner}\n')
    for n_, e_ in exs:
        ip.txt(f'{n_ or e_:>13}: {e_}\n')
    ip.txt('\n' + '-' * 79 + f'\n{"":>13}|{"":>47}Monte Carlo error\n{"":>13}|{"":>43}' + '-' * 20 + f'\n{"T":>12} |{"T(obs)":>11}{"Test":>10}{"c":>8}{"n":>8}{"p":>9}{"SE(p)":>8} [95% CI(p)]\n' + '-' * 13 + '+' + '-' * 65 + '\n')
    P = []
    for j, n_ in enumerate(names):
        x = B[:, j][~np.isnan(B[:, j])]
        n = len(x)
        lo, up = int(np.sum(x <= b0[j] + 1e-12 * abs(b0[j]))), int(np.sum(x >= b0[j] - 1e-12 * abs(b0[j])))
        two = min(1.0, 2 * min(lo, up) / n)
        if opts.has('left') or opts.has('right'):
            rows = [('lower', lo, lo / n)] if opts.has('left') else [('upper', up, up / n)]
        else:
            rows = [('lower', lo, lo / n), ('upper', up, up / n), ('two-sided', None, two)]
        for i, (t, c, pv) in enumerate(rows):
            se = math.sqrt(pv * (1 - pv) / n)
            cc = c if c is not None else 2 * min(lo, up) / 2
            a = sps.beta.ppf(0.025, cc, n - cc + 1) if cc > 0 else 0.0
            b = sps.beta.ppf(0.975, cc + 1, n - cc) if cc < n else 1.0
            ip.txt(f'{abbrev(n_) if i == 0 else "":>12} |')
            ip.res(f'{g_fmt(b0[j], 9) if i == 0 else "":>11}{t:>10}{c if c is not None else "":>8}{n:>8}{pv:>9.4f}{se:>8.4f}  {a:.4f}  {b:.4f}\n')
        P.append(rows[-1][2])
    ip.txt('-' * 79 + '\nNotes: For lower one-sided test, c = #{T <= T(obs)} and p = p_lower = c/n.\n       For upper one-sided test, c = #{T >= T(obs)} and p = p_upper = c/n.\n'
           '       For two-sided test, p = 2*min(p_lower, p_upper).\n')
    ip.set_r(scalars={'N': d0.n, 'reps': reps}, matrices={'b': E.Matrix(b0.reshape(1, -1), ['y1'], names), 'p': E.Matrix(np.array(P).reshape(1, -1), ['r1'], names)})


def _vname(n, used, i):
    v = n
    if n.startswith('se:'):
        v = '_se_' + n[3:]
    elif not re.match(r'^[A-Za-z_]\w*$', n) or n == '_cons' or ':' in n:
        v = n.replace(':', '_b_') if ':' in n else '_b_' + n
    elif i:
        v = '_b_' + n
    v = re.sub(r'\W', '_', v)[:32]
    k = 1
    while v in used:
        v = v[:28] + f'_{k}'
        k += 1
    used.add(v)
    return v


@prefix('simulate')
def pre_simulate(ip, name, spec, inner, by):
    k = find_top(spec, ',')
    ex, opts = (spec, Options('')) if k < 0 else (spec[:k], Options(spec[k + 1:]))
    if not opts.get('reps', 1):
        raise StataError('option reps() required', 198)
    _seed(ip, opts)
    exs = _exprs(ip, ex) or [(None, '_b')]
    reps = int(float(opts.get('reps', 1)))
    d0 = ip.data.copy()
    rows, names = [], None
    for _ in range(reps):
        ip.data = subset(d0, np.arange(d0.n))
        _run_quiet(ip, inner)
        nm, v = _collect(ip, exs)
        names = names or nm
        rows.append(v)
    ip.data = Data()
    ip.data.n = reps
    A = np.array(rows)
    used = set()
    isb = [e in ('_b', '_se') for _, e in exs]
    for j, n in enumerate(names):
        ip.data.add_var(_vname(n, used, any(isb) and not any(n == q for q, _ in exs)), A[:, j], 'float' if not opts.has('double') else 'double', label=n if isb and any(isb) else f'{dict(exs).get(n, n)}')
    ip.txt(f'\n      Command: {inner}\n' + ''.join(f'{n or e:>13}: {e}\n' for n, e in exs) + f'\nSimulations ({comma_int(reps)}): done\n')
    sv = opts.get('saving', 2)
    if sv:
        ip.dispatch(f'save {sv.split(",")[0]}, replace')


@prefix('statsby')
def pre_statsby(ip, name, spec, inner, by):
    k = find_top(spec, ',')
    ex, opts = (spec, Options('')) if k < 0 else (spec[:k], Options(spec[k + 1:]))
    exs = _exprs(ip, ex) or [(None, '_b')]
    d0 = ip.data
    byv = d0.expand_varlist((opts.get('by') or '').split())
    if not byv:
        raise StataError('option by() required', 198)
    if not opts.has('clear') and not opts.get('saving', 2):
        raise StataError('no; data in memory would be lost (specify clear or saving())', 4)
    ok = np.ones(d0.n, bool)
    for v in byv:
        ok &= (d0.cols[v] != '') if d0.isstr(v) else ~np.isnan(d0.cols[v])
    idx = np.flatnonzero(ok)
    g = grp.codes([d0.cols[v][idx] for v in byv])
    names, rows, firsts = None, [], []
    groups = [(idx[g == j]) for j in range(int(g.max()) + 1)]
    if opts.has('total'):
        groups.append(idx)
    try:
        for gi, ii in enumerate(groups):
            ip.data = subset(d0, ii)
            try:
                _run_quiet(ip, inner)
                nm, v = _collect(ip, exs)
            except StataError:
                nm, v = None, None
            if names is None and nm:
                names = nm
            rows.append((nm, v))
            firsts.append(ii[0] if gi <= g.max() else None)
    finally:
        ip.data = d0
    if names is None:
        raise StataError('statsby: the command failed in every group', 2000)
    allnames = list(names)
    for nm, _ in rows:
        for x in nm or []:
            if _cn(x) not in [_cn(y) for y in allnames]:
                allnames.append(x)
    A = np.full((len(rows), len(allnames)), np.nan)
    key = [_cn(x) for x in allnames]
    for i, (nm, v) in enumerate(rows):
        for x, y in zip(nm or [], v if v is not None else []):
            A[i, key.index(_cn(x))] = y
    nd = Data()
    nd.n = len(rows)
    for v in byv:
        nd.add_var(v, np.array([d0.cols[v][f] if f is not None else ('' if d0.isstr(v) else np.nan) for f in firsts], dtype=object if d0.isstr(v) else float), d0.types[v], d0.formats[v], d0.varlab.get(v))
        if v in d0.vallab:
            nd.vallab[v] = d0.vallab[v]
            nd.labels[d0.vallab[v]] = d0.labels.get(d0.vallab[v], {})
    used = set(byv)
    isb = any(e in ('_b', '_se') for _, e in exs)
    given = [q for q, _ in exs]
    for j, n in enumerate(allnames):
        nd.add_var(_vname(n, used, isb and n not in given), A[:, j], 'float', label=n if n not in given else dict(exs).get(n, n))
    ip.txt(f'\n      Command: {inner}\n' + ''.join(f'{n or e:>13}: {e}\n' for n, e in exs) + f'           By: {" ".join(byv)}\n\nStatsby groups ({len(rows)}): done\n')
    sv = opts.get('saving', 2)
    if sv:
        from .data import write_dta
        write_dta(nd, ip.path(sv.split(',')[0].strip().strip('"'), ext='.dta'))
    else:
        ip.data = nd


@prefix('rolling')
def pre_rolling(ip, name, spec, inner, by):
    k = find_top(spec, ',')
    ex, opts = (spec, Options('')) if k < 0 else (spec[:k], Options(spec[k + 1:]))
    exs = _exprs(ip, ex) or [(None, '_b')]
    d0 = ip.data
    if not d0.ts or not d0.ts.get('time'):
        raise StataError('time variable not set, use tsset varname ...', 111)
    w = int(float(opts.get('window', 1)))
    step = int(float(opts.get('stepsize', 4) or 1))
    t = d0.cols[d0.ts['time']]
    pv = d0.ts.get('panel')
    dl = d0.ts.get('delta', 1.0)
    out, names, meta = [], None, []
    try:
        for g in (np.unique(d0.cols[pv][~np.isnan(d0.cols[pv])]) if pv else [None]):
            s = np.ones(d0.n, bool) if g is None else d0.cols[pv] == g
            tt = t[s & ~np.isnan(t)]
            a = tt.min()
            while a + (w - 1) * dl <= tt.max() + 1e-9:
                b = a + (w - 1) * dl
                lo = tt.min() if opts.has('recursive') else a
                hi = tt.max() if opts.has('rrecursive') else b
                ip.data = subset(d0, np.flatnonzero(s & (t >= lo) & (t <= hi)))
                try:
                    _run_quiet(ip, inner)
                    nm, v = _collect(ip, exs)
                    names = names or nm
                    out.append(v if nm == names else np.full(len(names), np.nan))
                except StataError:
                    out.append(None)
                meta.append((g, lo, hi))
                a += step * dl
    finally:
        ip.data = d0
    if names is None:
        raise StataError('rolling: no window could be estimated', 2000)
    A = np.array([v if v is not None else np.full(len(names), np.nan) for v in out])
    nd = Data()
    nd.n = len(A)
    if pv:
        nd.add_var(pv, np.array([m[0] for m in meta]), d0.types[pv])
    tf = d0.formats.get(d0.ts['time'])
    nd.add_var('start', np.array([m[1] for m in meta]), 'float', tf)
    nd.add_var('end', np.array([m[2] for m in meta]), 'float', tf)
    used = set(nd.vars)
    isb = any(e in ('_b', '_se') for _, e in exs)
    for j, n in enumerate(names):
        nd.add_var(_vname(n, used, isb), A[:, j], 'float', label=n)
    ip.txt(f'\nRolling replications ({len(A)}): done\n')
    if opts.has('clear') or not opts.get('saving', 2):
        ip.data = nd
    if opts.get('saving', 2):
        from .data import write_dta
        write_dta(nd, ip.path(opts.get('saving', 2).split(',')[0].strip().strip('"'), ext='.dta'))


@prefix('nestreg')
def pre_nestreg(ip, name, spec, inner, by):
    opts = Options(spec.lstrip(', '))
    k = find_top(inner, ',')
    body, tail = (inner, '') if k < 0 else (inner[:k], inner[k:])
    toks = split_top(body)
    cmd, dep = toks[0], toks[1]
    m = re.search(r'\s(if|in)\s.*$', body)
    cond = m.group(0) if m else ''
    blocks = [t[1:-1] if t.startswith('(') else t for t in split_top(body[:m.start()] if m else body)[2:]]
    # common sample: that of the full model
    _run_quiet(ip, f'{cmd} {dep} {" ".join(blocks)} {cond}{tail}')
    full = ip.est['sample']
    tag = ip.tempname('__')
    ip.data.add_var(tag, full.astype(float), 'byte')
    rows, prev = [], None
    try:
        for i in range(1, len(blocks) + 1):
            ip.txt(f'\nBlock {i}: {blocks[i - 1]}\n')
            f = _run_quiet if opts.has('quietly', 3) else (lambda a, b: a.dispatch(b))
            f(ip, f'{cmd} {dep} {" ".join(blocks[:i])} if {tag}{tail}')
            est = ip.est
            from .estim import wald_test
            new = [j for j, n in enumerate(est['names']) if n not in (prev or ['_cons']) and est['V'][j, j] > 0 and n != '_cons']
            W, q, pv = wald_test(est['b'], est['V'], new, est.get('df_r') if est.get('stat') == 't' else None)
            rows.append((i, W, q, est.get('df_r'), pv, est['scalars'].get('r2', est['scalars'].get('r2_p', np.nan)), est['scalars'].get('ll')))
            prev = est['names']
    finally:
        ip.data.drop_vars([tag])
    t = rows[0][3] is not None
    ip.txt('\n  +' + '-' * 61 + f'+\n  |{"":>7}|{"":>10}{"Block":>7}{"Residual":>10}{"":>21}{"Change":>6}|\n  |{"Block":>6} |{"F" if t else "chi2":>10}{"df":>7}{"df":>10}{"Pr > F" if t else "Pr > chi2":>10}{"R2":>9}{"in R2":>8}|\n  |-------+' + '-' * 53 + '|\n')
    last = np.nan
    for i, W, q, df, pv, r2, _ in rows:
        ip.txt(f'  |{i:>6} |')
        ip.res(f'{W:>10.2f}{q:>7}{df if df is not None else "":>10}{pv:>10.4f}{r2:>9.4f}{r2 - last if last == last else np.nan:>8.4f}'.replace('     nan', '        ') + '|\n')
        last = r2
    ip.txt('  +' + '-' * 61 + '+\n')


@prefix('stepwise')
def pre_stepwise(ip, name, spec, inner, by):
    opts = Options(spec.strip().lstrip(','))
    pr = float(opts.get('pr')) if opts.get('pr') else None
    pe = float(opts.get('pe')) if opts.get('pe') else None
    if pr is None and pe is None:
        raise StataError('option pr() or pe() required', 198)
    k = find_top(inner, ',')
    body, tail = (inner, '') if k < 0 else (inner[:k], inner[k:])
    m = re.search(r'\s(if|in)\s.*$', body)
    cond = m.group(0) if m else ''
    toks = split_top(body[:m.start()] if m else body)
    cmd, dep = toks[0], toks[1]
    terms = []
    for t in toks[2:]:
        if t.startswith('('):
            terms.append(t[1:-1])
        else:
            terms += ip.data.expand_varlist([t]) if re.match(r'^[\w*?~-]+$', t) else [t]
    _run_quiet(ip, f'{cmd} {dep} {" ".join(terms)} {cond}{tail}')
    tag = ip.tempname('__')
    ip.data.add_var(tag, ip.est['sample'].astype(float), 'byte')
    lock = terms[:1] if opts.has('lockterm1') else []

    def fit(ts):
        _run_quiet(ip, f'{cmd} {dep} {" ".join(ts)} if {tag}{tail}')
        est = ip.est
        from .estim import wald_test
        from .design import build_design
        out = {}
        for t in ts:
            cols, _ = build_design(ip, ip.data, split_top(t), np.ones(ip.data.n, bool))
            ks = {_cn(c.name) for c in cols}
            ix = [j for j, n in enumerate(est['names']) if _cn(n) in ks and est['V'][j, j] > 0]
            out[t] = wald_test(est['b'], est['V'], ix, est.get('df_r') if est.get('stat') == 't' else None)[2] if ix else 1.0
        return out
    try:
        if pr is not None and not opts.has('forward'):
            cur = list(terms)
            ip.txt(f'\nWald test, begin with full model:\n')
            while True:
                P = {t: v for t, v in fit(cur).items() if t not in lock} if cur else {}
                w = max(P, key=P.get) if P else None
                if w is not None and P[w] >= pr:
                    ip.txt(f'p = {P[w]:.4f} >= {pr:.4f}, removing {w}\n')
                    cur.remove(w)
                    continue
                if pe is not None:
                    best = None
                    for t in [t for t in terms if t not in cur]:
                        q = fit(cur + [t])[t]
                        if q < pe and (best is None or q < best[1]):
                            best = (t, q)
                    if best:
                        ip.txt(f'p = {best[1]:.4f} <  {pe:.4f}, adding {best[0]}\n')
                        cur.append(best[0])
                        continue
                break
            if len(cur) == len(terms):
                ip.txt(f'p < {pr:.4f} for all terms in model\n')
        else:
            cur = list(lock)
            ip.txt(f'\nWald test, begin with {"empty" if not lock else "term 1"} model:\n')
            for _ in range(4 * len(terms) + 4):
                best = None
                for t in [t for t in terms if t not in cur]:
                    q = fit(cur + [t])[t]
                    if q < pe and (best is None or q < best[1]):
                        best = (t, q)
                if best is None:
                    break
                ip.txt(f'p = {best[1]:.4f} <  {pe:.4f}, adding {best[0]}\n')
                cur.append(best[0])
                if pr is not None:
                    P = {t: v for t, v in fit(cur).items() if t not in lock}
                    w = max(P, key=P.get)
                    if P[w] >= pr:
                        ip.txt(f'p = {P[w]:.4f} >= {pr:.4f}, removing {w}\n')
                        cur.remove(w)
        cur.sort(key=terms.index)
    finally:
        pass
    try:
        ip.dispatch(f'{cmd} {dep} {" ".join(cur)} if {tag}{tail}')
    finally:
        if tag in ip.data.cols:
            ip.data.drop_vars([tag])


@prefix('fp')
def pre_fp(ip, name, spec, inner, by):
    """fp <x>, [powers() dimension() scale() center()]: regress y <x> ..."""
    m = re.search(r'<(\w+)>', spec + inner)
    if not m:
        raise StataError('fp: write the variable as <x>', 198)
    k = find_top(spec, ',')
    opts = Options(spec[k + 1:] if k >= 0 else '')
    d = ip.data
    x = d.resolve(m.group(1))
    v = d.cols[x]
    if opts.has('fp') or np.nanmin(v) <= 0:
        if np.nanmin(v) <= 0:
            raise StataError(f'{x} must be positive; rescale it before using fp', 498)
    pw = [float(t) for t in (opts.get('powers') or '-2 -1 -.5 0 .5 1 2 3').split()]
    dim = int(float(opts.get('dimension', 3) or 2))
    names = [f'{x}_{j + 1}' for j in range(dim)]

    def make(ps):
        out, last, prev = [], None, None
        for p in ps:
            z = np.log(v) if p == 0 else v ** p
            if last is not None and p == last:
                z = prev * np.log(v)
            out.append(z)
            last, prev = p, z
        return out
    best = {}
    for dm in range(1, dim + 1):
        for ps in itertools.combinations_with_replacement(pw, dm):
            for nm in names:
                if nm in d.cols:
                    d.drop_vars([nm])
            for nm, z in zip(names, make(ps)):
                d.add_var(nm, z, 'double')
            _run_quiet(ip, re.sub(r'<\w+>', ' '.join(names[:dm]), inner))
            dev = -2 * ip.est['scalars']['ll']
            if dm not in best or dev < best[dm][0] - 1e-10:
                best[dm] = (dev, ps)
    _run_quiet(ip, re.sub(r'<\w+>', '', inner))
    d0 = -2 * ip.est['scalars']['ll']
    _run_quiet(ip, re.sub(r'<\w+>', x, inner))
    d1 = -2 * ip.est['scalars']['ll']
    ip.txt(f'\nFractional polynomial comparisons:\n\n{"":>12} |{"Deviance":>12}{"Dev. dif.":>12}   Powers\n' + '-' * 13 + '+' + '-' * 45 + '\n')
    fb = best[dim][0]
    for nm, dv, ps in [('omitted', d0, ''), ('linear', d1, '1')] + [(f'm = {q}', best[q][0], ' '.join(num_to_macro(z).replace('0.', '.') for z in best[q][1])) for q in range(1, dim + 1)]:
        ip.txt(f'{nm:>12} |')
        ip.res(f'{dv:>12.3f}{dv - fb:>12.3f}   {ps}\n')
    ps = best[dim][1]
    for nm in names:
        d.drop_vars([nm])
    for nm, z, p in zip(names, make(ps), ps):
        d.add_var(nm, z, 'double', label=f'{x}^{num_to_macro(p)}')
    ip.dispatch(re.sub(r'<\w+>', ' '.join(names), inner))


@command('bsample')
def cmd_bsample(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    idx, S, C, cl = _setup_groups(ip, p.opts, ip.mark(p))
    size = int(ip.eval_scalar(p.body)) if p.body.strip() else None
    ii, nid = boot_indices(ip, d, idx, S, C, size)
    wv = p.opts.get('weight')
    if wv:
        d.cols[d.resolve(wv)] = np.bincount(ii, minlength=d.n).astype(float)
        return
    nd = subset(d, ii)
    if p.opts.get('idcluster') and nid is not None:
        nd.add_var(p.opts.get('idcluster'), nid, 'long')
    ip.data = nd


def estat_bootstrap(ip, p):
    L = getattr(ip, 'boot_last', None)
    if not L:
        raise StataError('estat bootstrap is valid only after bootstrap', 321)
    B, b = L['B'], np.asarray(L['b'])
    al = (1 - ip.level / 100) / 2
    ip.txt(f'\nBootstrap results{"":<31}Number of obs     = {comma_int(L["N"]):>10}\n{"":<48}Replications      = {len(B):>10}\n\n' + '-' * 78 + f'\n{"":>12} |{"Observed":>12}{"Bootstrap":>24}\n'
           f'{"":>12} |{"coefficient":>12}{"Bias":>11}{"std. err.":>13}   [{ip.level:g}% conf. interval]\n' + '-' * 13 + '+' + '-' * 64 + '\n')
    allk = p.opts.has('all')
    for j, n in enumerate(L['names']):
        x = B[:, j]
        s = x.std(ddof=1)
        z = sps.norm.ppf(1 - al)
        z0 = sps.norm.ppf(np.clip(np.mean(x <= b[j]), 1 / (2 * len(x)), 1 - 1 / (2 * len(x))))
        ci = {'N': (b[j] - z * s, b[j] + z * s), 'P': tuple(np.quantile(x, [al, 1 - al])),
              'BC': tuple(np.quantile(x, [sps.norm.cdf(2 * z0 - z), sps.norm.cdf(2 * z0 + z)]))}
        want = [k for k, o in (('N', 'normal'), ('P', 'percentile'), ('BC', 'bc')) if allk or p.opts.has(o, 1)] or ['BC']
        for i, k in enumerate(want):
            ip.txt(f'{abbrev(n) if i == 0 else "":>12} |')
            ip.res((f'{g_fmt(b[j], 9):>12}{g_fmt(x.mean() - b[j], 8):>11}{g_fmt(s, 9):>13}' if i == 0 else ' ' * 36) + f'{g_fmt(ci[k][0], 9):>13}{g_fmt(ci[k][1], 9):>11}  ({k})\n')
    ip.txt('-' * 78 + '\nKey:  N: Normal;  P: Percentile;  BC: Bias-corrected\n')


from .estim import ESTAT_EXT  # noqa: E402
ESTAT_EXT.append(('boot', 'bootstrap', estat_bootstrap))
