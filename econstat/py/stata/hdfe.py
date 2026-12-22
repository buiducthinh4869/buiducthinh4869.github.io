"""High-dimensional fixed effects: reghdfe, areg and the absorber used by ivreghdfe."""
import math

import numpy as np
from scipy import stats as sps

from . import grp
from .design import coef_table, right_lines, mark_collinear
from .errors import StataError
from .estim import (prepare_linear, assemble, parse_vce, cluster_ids, cluster_mask, sandwich, wald_test, _omit_name,
                    _predict_linear, _store_rhs, depvar_values)
from .fmt import g_fmt, comma_int, abbrev
from .interp import command
from .syntax import parse_command, split_top


class Absorber:
    """absorb(a b a#c i.a#c.x [i.]a##c.x) by alternating projections with conjugate-gradient acceleration."""

    def __init__(self, ip, d, spec, w=None):
        self.ip, self.d, self.w = ip, d, w
        self.terms = []         # (label, [factor vars], [slope vars] , intercept?, save name)
        for tok in split_top(spec.split(',')[0].replace(' = ', '=')):
            save = None
            if '=' in tok:
                save, tok = tok.split('=', 1)
            full = '##' in tok
            f, c = [], []
            for part in tok.replace('##', '#').split('#'):
                if part.startswith('c.'):
                    c.append(d.resolve(part[2:]))
                else:
                    f.extend(d.expand_varlist([part.replace('i.', '')]) if '*' in part or '-' in part else [d.resolve(part.replace('i.', ''))])
            if '#' not in tok:
                for v in f:
                    self.terms.append((v, [v], [], True, save))
                continue
            if full and not c:
                raise StataError('absorb(): use a#b for the interaction of categorical variables (## needs a c. variable)', 198)
            self.terms.append(('#'.join(f) + (('##' if full else '#') + '#'.join('c.' + x for x in c) if c else ''), f, c,
                               full or not c, save))
        if not self.terms:
            raise StataError('option absorb() requires at least one variable', 198)

    def fit_mask(self, mask, singletons=True):
        d = self.d
        mask = mask.copy()
        for _, f, c, _, _ in self.terms:
            for v in f + c:
                mask &= (d.cols[v] != '') if d.isstr(v) else ~np.isnan(d.cols[v])
        self.nsing = 0
        if singletons:
            idx = np.flatnonzero(mask)
            codes = [grp.codes([d.cols[v][idx] for v in f]) for _, f, _, _, _ in self.terms]
            alive = np.ones(len(idx), dtype=bool)
            while True:
                drop = np.zeros(len(idx), dtype=bool)
                for g in codes:
                    cnt = np.bincount(g[alive], minlength=int(g.max()) + 1 if len(g) else 1)
                    drop |= alive & (cnt[g] == 1)
                if not drop.any():
                    break
                alive &= ~drop
            self.nsing = int((~alive).sum())
            mask[idx[~alive]] = False
        if not mask.any():
            raise StataError('no observations', 2000)
        self.mask = mask
        self.ids, self.parts = [], []
        self.ws = np.ones(int(mask.sum())) if self.w is None else self.w[mask]
        for _, f, c, icpt, _ in self.terms:
            g = grp.codes([d.cols[v][mask] for v in f])
            self.ids.append(g)
            G = int(g.max()) + 1
            if icpt:
                self.parts.append((g, G, None, np.bincount(g, weights=self.ws, minlength=G)))
            for v in c:
                x = d.cols[v][mask].astype(float)
                if icpt:
                    x = x - (np.bincount(g, weights=self.ws * x, minlength=G) / np.bincount(g, weights=self.ws, minlength=G))[g]
                self.parts.append((g, G, x, np.bincount(g, weights=self.ws * x * x, minlength=G)))
        return mask

    def _proj(self, z, part):
        g, G, x, den = part
        w = self.ws
        out = np.empty_like(z)
        for j in range(z.shape[1]):
            wz = w * z[:, j]
            if x is not None:
                wz = wz * x
            m = np.bincount(g, weights=wz, minlength=G)
            m = np.divide(m, den, out=np.zeros(G), where=den > 1e-14)
            out[:, j] = z[:, j] - (m[g] if x is None else m[g] * x)
        return out

    def _sweep(self, z):
        for q in self.parts:
            z = self._proj(z, q)
        for q in self.parts[-2::-1]:
            z = self._proj(z, q)
        return z

    def demean(self, Z, tol=1e-10, maxit=16000):
        Z = np.asarray(Z, float)
        one = Z.ndim == 1
        if one:
            Z = Z[:, None]
        if len(self.parts) == 1:
            out = self._proj(Z, self.parts[0])
            return out[:, 0] if one else out
        w = self.ws[:, None]
        y = Z.copy()
        scale = np.sqrt((w * Z * Z).sum(axis=0)) + 1e-300
        r = Z - self._sweep(Z)
        u = r.copy()
        ssr = (w * r * r).sum(axis=0)
        for _ in range(maxit):
            v = u - self._sweep(u)
            den = (w * u * v).sum(axis=0)
            a = np.divide(ssr, den, out=np.zeros_like(ssr), where=den > 1e-300)
            y -= a * u
            r -= a * v
            new = (w * r * r).sum(axis=0)
            if np.all(np.sqrt(new) <= tol * scale):
                break
            u = r + np.divide(new, ssr, out=np.zeros_like(ssr), where=ssr > 1e-300) * u
            ssr = new
        return y[:, 0] if one else y

    def dof(self, cluster=None):
        """Absorbed degrees of freedom (constant included) and the rows of the dof table."""
        self.rows = []
        first = None
        self.full = 0                      # parameters absorbed when nested effects are counted too
        dfa = 0
        clus = getattr(cluster, 'ids', [cluster]) if cluster is not None else []
        for k, ((lab, f, c, icpt, _), g) in enumerate(zip(self.terms, self.ids)):
            L = int(g.max()) + 1
            nested = any(len(np.unique(g.astype(np.int64) * (int(cg.max()) + 1) + cg)) == L for cg in clus)
            if icpt:
                if nested:
                    red = L
                    first = k if first is None else first
                elif first is None:
                    red, first = 0, k
                else:
                    red = max(_components(self.ids[j], g) for j in range(k) if self.terms[j][3])
                self.full += L if nested else L - red
                self.rows.append((lab.split('#c.')[0].rstrip('#') if c else lab, L, red, L - red, nested))
                dfa += L - red
            for v in c:
                red = L if nested else 0
                self.rows.append(('#'.join(f) + '#c.' + v, L, red, L - red, nested))
                self.full += L
                dfa += L - red
        self.c0 = 1 if first is None or any(r[4] for r in self.rows) else 0
        self.full += first is None
        return dfa + self.c0


def _components(a, b):
    """Number of connected components of the bipartite graph of two sets of fixed effects."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    A, B = int(a.max()) + 1, int(b.max()) + 1
    M = coo_matrix((np.ones(len(a)), (a, b + A)), shape=(A + B, A + B))
    return int(connected_components(M, directed=False)[0])


@command('reghdfe', 'areg')
def cmd_reghdfe(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    if not toks:
        raise StataError('varlist required', 100)
    absorb = p.opts.get('absorb', 1)
    noab = p.opts.has('noabsorb')
    if not absorb and not noab:
        raise StataError('option absorb() required', 198)
    if '(' in p.body:
        raise StataError('for instrumental variables with fixed effects use ivreghdfe', 198)
    yv, y, cols, mask, w, wtype = prepare_linear(ip, p, d, toks[1:], toks[0])
    vce, clv = parse_vce(p.opts, multi=True)
    if wtype == 'pweight' and vce == 'ols':
        vce = 'robust'
    if clv:
        mask = cluster_mask(d, clv, mask)
    tmp = None
    if noab:
        tmp = ip.tempname('__')
        d.add_var(tmp, np.ones(d.n))
        absorb = tmp
    try:
        hd = Absorber(ip, d, absorb, w)
        if cmd == 'areg' and len(hd.terms) > 1:
            raise StataError('absorb(): areg takes one variable; use reghdfe for several fixed effects', 103)
        mask = hd.fit_mask(mask, singletons=cmd == 'reghdfe' and not p.opts.has('keepsingletons'))
    finally:
        if tmp:
            d.drop_vars([tmp])
    from .design import build_design
    cols, _ = build_design(ip, d, toks[1:], mask)
    nr = int(mask.sum())
    ws = hd.ws
    n = int(ws.sum()) if wtype == 'fweight' else nr
    wn = ws if wtype == 'fweight' else ws * nr / ws.sum()
    yy = y[mask]
    Xall, names, info = assemble(cols, mask, cons=True)
    k_all = Xall.shape[1]
    T = hd.demean(np.column_stack([yy, Xall[:, :-1]]))
    yt, Xt = T[:, 0], T[:, 1:]
    cand = [j for j in range(k_all - 1) if not info[j].base]
    # collinear with the fixed effects (relative to the raw variation) or with each other
    raw = np.array([np.sum(wn * (Xall[:, j] - np.average(Xall[:, j], weights=wn)) ** 2) for j in cand])
    dem = np.array([np.sum(wn * Xt[:, j] ** 2) for j in cand])
    absb = dem <= 1e-9 * np.maximum(raw, 1e-300)
    rem = [j for j, a in zip(cand, absb) if not a]
    om = mark_collinear(Xt[:, rem] * np.sqrt(wn)[:, None], None) if rem else []
    omitted = {j for j, a in zip(cand, absb) if a} | {j for j, o in zip(rem, om) if o}
    for j in sorted(omitted):
        ip.txt(f'note: {info[j].name} omitted because of collinearity.\n')
        info[j].omitted = True
        info[j].name = _omit_name(info[j].name) if info[j].kind == 'factor' else 'o.' + info[j].name
    active = [j for j in cand if j not in omitted]
    X = Xt[:, active]
    XtXi = np.linalg.pinv(X.T @ (X * wn[:, None]))
    b_act = XtXi @ (X.T @ (wn * yt))
    e = yt - X @ b_act
    K = len(active)
    cgid, Gc, cname = None, None, ''
    if vce == 'cluster':
        cgid, cname = cluster_ids(d, clv, mask)
        Gc = int(cgid.max()) + 1
    if cmd == 'areg':
        dfa = hd.dof(None)               # areg does not treat nested effects as redundant
    else:
        dfa = hd.dof(cgid)
    df_r = n - K - dfa
    rss = float(np.sum(wn * e * e))
    if df_r <= 0:
        raise StataError('insufficient observations', 2001)
    s2 = rss / df_r
    df_all = n - K - (dfa if cmd == 'areg' else hd.full)      # reghdfe: Root MSE and adjusted R2 count the nested effects
    rmse = math.sqrt(rss / df_all) if df_all > 0 else np.nan
    xm = np.average(Xall[:, active], axis=0, weights=wn) if K else np.zeros(0)
    # influence of each observation on (slopes, constant): the constant is ybar - xbar'b
    A1 = np.vstack([XtXi, -(xm @ XtXi)[None, :]]) if K else np.zeros((1, 0))
    if vce == 'ols':
        Vs = s2 * (A1 @ (X.T @ (X * wn[:, None])) @ A1.T)
        Vs[-1, -1] += s2 / wn.sum()
        df_test = df_r
    else:
        S = np.column_stack([X * (wn * e)[:, None], wn * e])
        B1 = np.column_stack([A1, np.r_[np.zeros(K), 1 / wn.sum()]])
        SB = S @ B1.T
        Vs = sandwich(None, SB, np.eye(K + 1), cgid)
        if hasattr(cgid, 'ids'):               # multiway: reghdfe repairs the matrix in units of the standard deviations, slopes and constant apart
            sc = np.r_[[math.sqrt(np.average((Xall[:, j] - np.average(Xall[:, j], weights=wn)) ** 2, weights=wn) * n / (n - 1)) for j in active], 1.0]
            Vs = sandwich(None, SB * sc, np.eye(K + 1), cgid) / np.outer(sc, sc)
            if K:
                Vs[:K, :K] = sandwich(None, SB[:, :K] * sc[:K], np.eye(K), cgid) / np.outer(sc[:K], sc[:K])
        if vce == 'cluster':
            Vs = Vs * Gc / (Gc - 1) * (n - 1) / df_r
            df_test = Gc - 1
        else:
            Vs = Vs * ((n - 1) / df_r if cmd == 'reghdfe' else n / df_r)
            df_test = df_r
    cons = float(np.average(yy, weights=wn) - xm @ b_act)
    pos = active + [k_all - 1]
    b = np.zeros(k_all)
    V = np.zeros((k_all, k_all))
    b[pos] = np.r_[b_act, cons]
    V[np.ix_(pos, pos)] = Vs
    names = [c.name for c in info]
    F, dfm, pF = wald_test(b, V, active, df_test)
    ybar = np.average(yy, weights=wn)
    tss = float(np.sum(wn * (yy - ybar) ** 2))
    r2 = 1 - rss / tss
    r2a = 1 - (1 - r2) * (n - 1) / df_all if df_all > 0 else np.nan
    tssw = float(np.sum(wn * yt * yt))
    r2w = 1 - rss / tssw if tssw > 0 else np.nan
    absv = ' '.join(t[0] for t in hd.terms) if not noab else ''
    est = {'names': names, 'b': b, 'V': V, 'colinfo': info, 'df_r': df_test, 'depvar': yv, 'sample': mask,
           'cmd': cmd, 'stat': 't', 'vce': vce,
           'scalars': {'N': n, 'df_m': dfm, 'df_r': df_test, 'F': F, 'r2': r2, 'r2_a': r2a, 'r2_within': r2w,
                       'rmse': rmse, 'rss': rss, 'tss': tss, 'mss': tss - rss, 'df_a': dfa - hd.c0,
                       'num_singletons': hd.nsing, 'll': -0.5 * n * (math.log(2 * math.pi * rss / n) + 1) if rss > 0 else np.nan},
           'macros': {'cmd': cmd, 'depvar': yv, 'absvars': absv, 'absvar': absv, 'vce': vce,
                      'clustvar': cname, 'vcetype': 'Robust' if vce != 'ols' else ''}}
    if Gc:
        est['scalars']['N_clust'] = Gc
        if hasattr(cgid, 'ids'):
            for i, g in enumerate(cgid.ids, 1):
                est['scalars'][f'N_clust{i}'] = int(g.max()) + 1
    rob = 'Robust' if vce != 'ols' else None

    def clnote(ip_):
        if Gc:
            nc = comma_int(min(int(g.max()) + 1 for g in getattr(cgid, 'ids', [cgid])))
            msg = f'(Std. err. adjusted for {nc} clusters in {cname})'
            ip_.txt(f'{msg:>78}\n')

    def replay(ip_):
        if hd.nsing:
            ip_.txt(f'(dropped {hd.nsing} singleton observations)\n')
        ip_.txt('\n')
        if cmd == 'areg':
            L = hd.rows[0][1]
            right_lines(ip_, ['Linear regression, absorbing indicators', f'Absorbed variable: {absv}'],
                        [('Number of obs', comma_int(n)), ('No. of categories', comma_int(L)), (f'F({dfm}, {df_test})', f'{F:.2f}'),
                         ('Prob > F', f'{pF:.4f}'), ('R-squared', f'{r2:.4f}'), ('Adj R-squared', f'{r2a:.4f}'),
                         ('Root MSE', g_fmt(math.sqrt(s2), 9))])
            ip_.txt('\n')
            clnote(ip_)
            coef_table(ip_, est, 't', robust=rob)
            if vce == 'ols':
                bp = np.linalg.lstsq(Xall[:, pos] * np.sqrt(wn)[:, None], yy * np.sqrt(wn), rcond=None)[0]
                rp = float(np.sum(wn * (yy - Xall[:, pos] @ bp) ** 2))
                Fa = ((rp - rss) / (L - 1)) / s2 if L > 1 else np.nan
                ip_.txt(f'F test of absorbed indicators: F({L - 1}, {df_r}) = {Fa:.3f}{"":>14}Prob > F = {sps.f.sf(Fa, L - 1, df_r):.3f}\n')
            return
        nh = len(hd.terms)
        left = ['HDFE Linear regression', f'Absorbing {nh} HDFE group{"s" if nh > 1 else ""}' if not noab else 'Absorbing only the constant',
                'Statistics robust to heteroskedasticity' if vce != 'ols' else '', '', '', '']
        right = [('Number of obs', comma_int(n)), (f'F({dfm:>4},{df_test:>6})', f'{F:.2f}'),
                 ('Prob > F', f'{pF:.4f}'), ('R-squared', f'{r2:.4f}'), ('Adj R-squared', f'{r2a:.4f}'),
                 ('Within R-sq.', f'{r2w:.4f}'), ('Root MSE', f'{rmse:.4f}')]
        if Gc:
            for v, g in zip(cname.split(), getattr(cgid, 'ids', [cgid])):
                left.append(f'{f"Number of clusters ({v})":<29}= {comma_int(int(g.max()) + 1):>10}')
        right_lines(ip_, left, right)
        ip_.txt('\n')
        clnote(ip_)
        coef_table(ip_, est, 't', robust=rob)
        if noab:
            return
        ip_.txt('\nAbsorbed degrees of freedom:\n')
        ip_.txt('-----------------------------------------------------+\n')
        ip_.txt(' Absorbed FE | Categories  - Redundant  = Num. Coefs |\n')
        ip_.txt('-------------+---------------------------------------|\n')
        for v, L, red, cf, nested in hd.rows:
            ip_.txt(f'{abbrev(v):>12} |')
            ip_.res(f'{L:>10}{red:>12}{cf:>12}')
            ip_.txt(f'    {"*" if nested else " "}|\n')
        ip_.txt('-----------------------------------------------------+\n')
        if any(r[4] for r in hd.rows):
            ip_.txt('* = FE nested within cluster; treated as redundant for DoF computation\n')
    full_d = np.full(d.n, np.nan)
    full_d[mask] = yy - Xall[:, pos] @ b[pos] - e          # sum of the fixed effects
    full_e = np.full(d.n, np.nan)
    full_e[mask] = e

    def predict(ip_, kind, m_):
        if kind in (None, '', 'xb'):
            return _predict_linear(ip_, est, 'xb')
        if len(full_d) != ip_.data.n:
            raise StataError('the data changed since estimation', 459)
        if kind == 'd':
            return full_d
        if kind in ('residuals', 'resid', 'res', 'r'):
            return full_e
        if kind in ('xbd',):
            return _predict_linear(ip_, est, 'xb') + full_d
        if kind == 'dresiduals':
            return depvar_values(ip_, ip_.data, est['depvar'])[1] - _predict_linear(ip_, est, 'xb')
        return _predict_linear(ip_, est, kind)
    est['replay'], est['predict'] = replay, predict
    rs = p.opts.find('residuals', 5)
    if rs:
        nm = rs[1] or '_reghdfe_resid'
        if nm in d.cols:
            d.drop_vars([nm])
        d.add_var(nm, full_e, 'double', label='Residuals')
    saves = [t[4] for t in hd.terms]
    if any(saves) or p.opts.has('savefe'):
        _save_fe(d, hd, full_d[mask], mask, [s or f'__hdfe{i}__' for i, s in enumerate(saves, 1)])
    _store_rhs(est, toks[1:], cols, d)
    ip.set_estimation(est)
    replay(ip)


def _save_fe(d, hd, tot, mask, names):
    """Recover each set of fixed effects by Gauss-Seidel on the total effect (first normalisation as reached)."""
    from .fmt import comma_int as _c  # noqa: F401
    comp = [np.zeros(len(tot)) for _ in hd.parts]
    for _ in range(5000):
        mx = 0.0
        for i, q in enumerate(hd.parts):
            r = tot - sum(c for j, c in enumerate(comp) if j != i)
            new = r - hd._proj(r[:, None], q)[:, 0]
            mx = max(mx, float(np.max(np.abs(new - comp[i]))))
            comp[i] = new
        if mx < 1e-9 * (1 + np.max(np.abs(tot))):
            break
    k = 0
    for (lab, f, c, icpt, _), nm in zip(hd.terms, names):
        for part in ([''] if icpt else []) + [f'_slope{i + 1}' for i in range(len(c))]:
            out = np.full(d.n, np.nan)
            out[mask] = comp[k]
            k += 1
            if nm + part in d.cols:
                d.drop_vars([nm + part])
            d.add_var(nm + part, out, 'double', label=f'[FE] {lab}')
