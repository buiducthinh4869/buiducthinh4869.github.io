"""More graphs: extra twoway types, graph pie/save/use, distribution plots, heatplot, vioplot, event_plot."""
import math
import pickle
import re

import numpy as np
from scipy import stats as sps

from . import expr as E
from .errors import StataError
from .fmt import g_fmt, num_to_macro
from .graphs import (Figure, PALETTE, TW_TYPES, apply_global_options, finish_graph, stata_color, kdensity, _line, _marker)
from .interp import command
from .syntax import parse_command, split_top, unquote

EXTRA_TYPES = {'fpfit', 'fpfitci', 'lpoly', 'lpolyci', 'lowess', 'mband', 'mspline', 'pcspike', 'pcarrow', 'pcbarrow', 'pccapsym', 'pcscatter', 'pci', 'pcarrowi', 'scatteri',
               'contour', 'contourline', 'rline', 'rconnected', 'rscatter'}
TW_TYPES |= EXTRA_TYPES


def _immediate(body):
    """Immediate arguments: # # [(#)] ["text"] ..."""
    return re.findall(r'(-?[\d.]+(?:e-?\d+)?)|\((\d+)\)|"([^"]*)"', body)


def draw_extra(ip, fig, typ, p, idx, label):
    ax, d, o = fig.ax, ip.data, p.opts
    c, lw, ls = _line(o, idx, 1.5)
    if typ in ('scatteri', 'pci', 'pcarrowi'):
        need = 2 if typ == 'scatteri' else 4
        pts, cur = [], []
        for num, pos, txt in _immediate(p.body):
            if num:
                if len(cur) == need:
                    pts.append((cur, None))
                    cur = []
                cur.append(float(num))
            elif txt and len(cur) == need:
                pts.append((cur, txt))
                cur = []
        if len(cur) == need:
            pts.append((cur, None))
        h = None
        for q, t in pts:
            if typ == 'scatteri':
                mc, sym, filled, size = _marker(o, idx)
                h = ax.scatter([q[1]], [q[0]], s=size, marker=sym or 'o', color=mc, zorder=3, alpha=1 if sym else 0)
                at = (q[1], q[0])
            else:
                h, = ax.plot([q[1], q[3]], [q[0], q[2]], color=c, lw=lw, ls=ls) if typ == 'pci' else ax.plot([q[1], q[3]], [q[0], q[2]], alpha=0)
                if typ == 'pcarrowi':
                    ax.annotate('', (q[3], q[2]), (q[1], q[0]), arrowprops={'arrowstyle': '->', 'color': c, 'lw': lw})
                at = (q[1], q[0])
            if t:
                ax.annotate(t, at, fontsize=8, xytext=(4, 2), textcoords='offset points')
        if h is not None:
            fig.legend_items.append((h, label or 'immediate'))
        return idx + 1
    vs = d.expand_varlist(split_top(p.body))
    m = ip.mark(p)
    if getattr(fig, 'extra_mask', None) is not None:
        m = m & fig.extra_mask
    for v in vs:
        m = m & ~np.isnan(d.cols[v])
    X = [d.cols[v][m].astype(float) for v in vs]
    lab = lambda v: d.varlab.get(v, v)
    if typ.startswith('pc'):
        y1, x1, y2, x2 = X[:4]
        h = None
        if typ in ('pcarrow', 'pcbarrow'):
            for a, b, e, f in zip(x1, y1, x2, y2):
                ax.annotate('', (e, f), (a, b), arrowprops={'arrowstyle': '->' if typ == 'pcarrow' else '<->', 'color': c, 'lw': lw})
            h, = ax.plot(np.r_[x1, x2], np.r_[y1, y2], ls='none', color=c)
        else:
            for a, b, e, f in zip(x1, y1, x2, y2):
                h, = ax.plot([a, e], [b, f], color=c, lw=0 if typ == 'pcscatter' else lw, marker='o' if typ != 'pcspike' else None, ms=4)
        fig.legend_items.append((h, label or f'{lab(vs[0])}/{lab(vs[2])}'))
        fig.xtitle_default = getattr(fig, 'xtitle_default', None) or lab(vs[1])
        return idx + 1
    if typ in ('contour', 'contourline'):
        from matplotlib.tri import Triangulation
        z, y, x = X[:3]
        lv = o.get('levels', 3)
        cc = o.get('ccuts')
        from .syntax import parse_numlist
        L = parse_numlist(cc) if cc else int(float(lv or 5)) + (typ == 'contour')
        T = Triangulation(x, y)
        kw = {'cmap': 'RdYlBu_r'}
        if typ == 'contour':
            h = ax.tricontourf(T, z, levels=L, **kw)
            ax.figure.colorbar(h, ax=ax, label=lab(vs[0]))
        else:
            h = ax.tricontour(T, z, levels=L, **(kw if o.has('colorlines', 4) else {'colors': [c]}))
        fig.xtitle_default, fig.ytitle_default = lab(vs[2]), lab(vs[1])
        return idx + 1
    if typ in ('rline', 'rconnected', 'rscatter'):
        a, b, x = X[:3]
        s = np.argsort(x, kind='stable') if o.has('sort') or typ != 'rscatter' else np.arange(len(x))
        for q in (a, b):
            h, = ax.plot(x[s], q[s], color=c, lw=0 if typ == 'rscatter' else lw, ls=ls, marker='o' if typ != 'rline' else None, ms=4)
        fig.legend_items.append((h, label or f'{lab(vs[0])}/{lab(vs[1])}'))
        fig.xtitle_default = getattr(fig, 'xtitle_default', None) or lab(vs[2])
        return idx + 1
    y, x = X[:2]
    s = np.argsort(x, kind='stable')
    x, y = x[s], y[s]
    n = len(x)
    lo = hi = None
    name = {'lowess': f'lowess {vs[0]} {vs[1]}', 'mband': 'Median bands', 'mspline': 'Median spline'}.get(typ, 'Fitted values')
    if typ == 'lowess':
        from .postest import lowess_fit
        gx, gy = x, lowess_fit(x, y, float(o.get('bwidth', 2) or 0.8), o.has('mean'), o.has('noweight'))
    elif typ in ('mband', 'mspline'):
        k = int(float(o.get('bands', 1) or min(max(int(min(math.sqrt(n), 10 * math.log10(n))), 1), 200)))
        e = np.linspace(x[0], x[-1], k + 1)
        b = np.clip(np.searchsorted(e, x, side='right') - 1, 0, k - 1)
        gx, gy = np.array([(np.median(x[b == j]), np.median(y[b == j])) for j in range(k) if (b == j).any()]).T
        if typ == 'mspline' and len(gx) > 3:
            from scipy.interpolate import CubicSpline
            f = CubicSpline(gx, gy, bc_type='natural')
            gx = np.linspace(gx[0], gx[-1], 200)
            gy = f(gx)
    elif typ.startswith('lpoly'):
        gx, gy, se = lpoly_xy(x, y, int(float(o.get('degree', 1) or 0)), o.get('kernel', 1) or 'epanechnikov', o.get('bwidth', 2), min(50, n) if not o.get('n') else int(float(o.get('n'))))
        name = 'lpoly smooth: ' + lab(vs[0])
        if typ.endswith('ci'):
            z = sps.norm.ppf(.5 + float(o.get('level') or ip.level) / 200)
            lo, hi = gy - z * se, gy + z * se
    else:                                                    # fractional polynomial of degree 2 (default)
        dg = int(float(o.get('degree', 1) or 2))
        x0 = x if x.min() > 0 else x - x.min() + np.min(np.diff(np.unique(x)))
        sh = 0 if x.min() > 0 else -x.min() + np.min(np.diff(np.unique(x)))
        pw = (-2, -1, -.5, 0, .5, 1, 2, 3)
        T = lambda v, q: np.log(v) if q == 0 else v ** q

        def des(v, q):
            C = [np.ones(len(v)), T(v, q[0])]
            if len(q) > 1:
                C.append(T(v, q[1]) if q[1] != q[0] else T(v, q[0]) * np.log(v))
            return np.column_stack(C)
        best = min(((float(np.sum((y - (D := des(x0, q)) @ np.linalg.lstsq(D, y, rcond=None)[0]) ** 2)), q) for q in ([(a,) for a in pw] if dg == 1 else [(a, b) for i, a in enumerate(pw) for b in pw[i:]])), key=lambda t: t[0])
        q = best[1]
        D = des(x0, q)
        gx = np.linspace(x[0], x[-1], 200)
        G = des(gx + sh, q)
        b = np.linalg.lstsq(D, y, rcond=None)[0]
        gy = G @ b
        if typ.endswith('ci'):
            df = n - D.shape[1]
            se = np.sqrt(np.einsum('ij,jk,ik->i', G, np.linalg.pinv(D.T @ D), G) * best[0] / df)
            t = sps.t.ppf(.5 + float(o.get('level') or ip.level) / 200, df)
            lo, hi = gy - t * se, gy + t * se
    if lo is not None:
        ax.fill_between(gx, lo, hi, color=(0.6, 0.6, 0.6, 0.35), lw=0)
    h, = ax.plot(gx, gy, color=c, lw=lw, ls=ls)
    fig.legend_items.append((h, label or name))
    fig.xvar = vs[1]
    fig.xtitle_default = getattr(fig, 'xtitle_default', None) or lab(vs[1])
    fig.ytitle_default = getattr(fig, 'ytitle_default', None) or name
    return idx + 1


def lpoly_xy(x, y, deg, kn, bw, ng):
    from .regmore import kernel_fn, rot_bw
    K = kernel_fn(kn)
    h = float(bw) if bw else rot_bw(x, y, deg, kn)
    gx = np.linspace(x.min(), x.max(), ng)
    gy, se = np.full(ng, np.nan), np.full(ng, np.nan)
    for i, g in enumerate(gx):
        u = x - g
        w, w2 = K(u / h), K(u / (1.5 * h))
        X, X2 = np.vander(u, deg + 1, increasing=True), np.vander(u, deg + 3, increasing=True)
        A = X.T @ (X * w[:, None])
        if np.linalg.matrix_rank(A) <= deg:
            continue
        Ai = np.linalg.inv(A)
        gy[i] = (Ai @ X.T @ (w * y))[0]
        A2 = X2.T @ (X2 * w2[:, None])
        b2 = np.linalg.lstsq(A2, X2.T @ (w2 * y), rcond=None)[0]
        tr = w2.sum() - np.trace(np.linalg.pinv(A2) @ (X2.T @ (X2 * (w2 ** 2)[:, None])))
        if tr > 0:
            se[i] = math.sqrt(np.sum(w2 * (y - X2 @ b2) ** 2) / tr * (Ai @ (X.T @ (X * (w ** 2)[:, None])) @ Ai)[0, 0])
    return gx, gy, se


def graph_pie(ip, body):
    p = parse_command(body)
    d, o = ip.data, p.opts
    m = ip.mark(p)
    ov = o.get('over')
    vs = d.expand_varlist(split_top(p.body)) if p.body.strip() else []
    if ov:
        g = d.resolve(ov)
        lv = [l for l in np.unique(d.cols[g][m]) if l == l] if not d.isstr(g) else sorted(set(d.cols[g][m]) - {''})
        val = [float(np.nansum(d.cols[vs[0]][m & (d.cols[g] == l)])) if vs else float((m & (d.cols[g] == l)).sum()) for l in lv]
        lab = [l if d.isstr(g) else (d.value_text(g, l) or num_to_macro(l)) for l in lv]
    else:
        val, lab = [float(np.nansum(d.cols[v][m])) for v in vs], [d.varlab.get(v, v) for v in vs]
    fig = Figure(ip)
    col = [stata_color(q) for q in PALETTE] * 5
    for q in o.all('pie'):
        k = re.match(r'\s*(\d+)\s*,.*?color\(([^)]*)\)', q)
        if k:
            col[int(k.group(1)) - 1] = stata_color(k.group(2))
    w, *_ = fig.ax.pie(val, startangle=90, counterclock=False, colors=col[:len(val)], wedgeprops={'lw': 0.6, 'edgecolor': 'white'})
    pl = o.get('plabel')
    if pl:
        kind = pl.split(',')[0].split()[1]
        for a, v, t in zip(w, val, lab):
            th = math.radians((a.theta1 + a.theta2) / 2)
            s = {'p': f'{100 * v / sum(val):.4g}%', 's': g_fmt(v).strip(), 'n': t}.get(kind[0], t)
            if kind[0] == 'p' and '%' in pl:
                from .fmt import fmt_num
                f = re.search(r'format\((%[^)]*)\)', pl)
                s = fmt_num(100 * v / sum(val), f.group(1)).strip() + '%' if f else s
            fig.ax.annotate(s, (0.62 * math.cos(th), 0.62 * math.sin(th)), ha='center', va='center', color='white', fontsize=9)
    fig.ax.set_aspect('equal')
    fig.legend_items = []
    if (o.get('legend') or '') != 'off':
        fig.ax.legend(w, lab, loc='upper center', bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False, fontsize=9)
    fig.set_default_titles(xtitle='', ytitle='')
    fig.ax.axis('off')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


def graph_file(ip, sub, body):
    """graph save / graph use: the figure is stored in a .gph file readable by EconStat only."""
    p = parse_command(body)
    w = split_top(p.body)
    nm = p.opts.get('name') or (w[0] if sub == 'save' and len(w) > 1 else ip.current_graph)
    fn = unquote(w[-1])
    fn += '' if fn.endswith('.gph') else '.gph'
    figs = getattr(ip, 'figs', {})
    if sub == 'save':
        if nm not in figs:
            raise StataError('no graph in memory', 693)
        path = ip.path(fn)
        if ip.exists(path) and not p.opts.has('replace'):
            raise StataError(f'file {fn} already exists', 602)
        with open(path, 'wb') as f:
            pickle.dump({'econstat': 1, 'fig': figs[nm]}, f)
        ip.txt(f'file {fn} saved (EconStat format; real Stata cannot open it)\n')
        return
    with open(ip.path(fn, must_exist=True), 'rb') as f:
        raw = f.read()
    try:
        g = _Safe(raw).load()['fig']
    except Exception:  # noqa: BLE001
        raise StataError(f'file {fn} is not an EconStat graph file (graphs saved by real Stata cannot be read)', 198)
    from .graphs import register_graph
    register_graph(ip, g, (p.opts.get('name') or 'Graph').split(',')[0].strip())


class _Safe(pickle.Unpickler):
    """Only plotting and array classes may be loaded."""

    def __init__(self, raw):
        import io
        super().__init__(io.BytesIO(raw))

    def find_class(self, mod, name):
        if mod.split('.')[0] in ('matplotlib', 'numpy', 'cycler', 'collections', 'copyreg', 'datetime', 'functools', 'itertools', '_io', 'kiwisolver', 'pyparsing', 'pathlib') \
                or (mod == 'builtins' and name in ('set', 'frozenset', 'list', 'dict', 'tuple', 'slice', 'range', 'complex', 'getattr', 'object', 'bytearray', 'int', 'float', 'str')):
            return super().find_class(mod, name)
        raise pickle.UnpicklingError(f'{mod}.{name}')


@command('quantile', 'symplot', 'qqplot', 'qchi', 'pchi')
def cmd_quantile(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    m = ip.mark(p)
    x = np.sort(d.cols[vs[0]][m & ~np.isnan(d.cols[vs[0]])])
    n = len(x)
    lab = lambda v: d.varlab.get(v, v)
    fig = Figure(ip)
    f = (np.arange(1, n + 1) - .5) / n
    if cmd == 'quantile':
        X, Y, L, xt, yt = f, x, ([0, 1], [x[0], x[-1]]), 'Fraction of the data', f'Quantiles of {lab(vs[0])}'
    elif cmd == 'symplot':
        md = np.median(x)
        k = (n + 1) // 2
        X, Y = md - x[:k], x[::-1][:k] - md
        L, xt, yt = ([0, X.max()], [0, X.max()]), 'Distance below median', 'Distance above median'
    elif cmd == 'qqplot':
        z = np.sort(d.cols[vs[1]][m & ~np.isnan(d.cols[vs[1]])])
        k = min(n, len(z))
        g = (np.arange(1, k + 1) - .5) / k
        q = lambda a: a if len(a) == k else np.interp(g, (np.arange(1, len(a) + 1) - .5) / len(a), a)
        X, Y = q(z), q(x)
        L, xt, yt = ([X.min(), X.max()],) * 2, lab(vs[1]), lab(vs[0])
    else:
        df = float(p.opts.get('df') or 1)
        g = np.arange(1, n + 1) / (n + 1)
        X, Y = (sps.chi2.ppf(g, df), x) if cmd == 'qchi' else (g, sps.chi2.cdf(x, df))
        L, xt, yt = ([X.min(), X.max()],) * 2, 'Expected χ²', lab(vs[0])
    fig.ax.scatter(X, Y, s=12, color=stata_color('navy'))
    fig.ax.plot(*L, color=stata_color('maroon'), lw=1)
    fig.set_default_titles(xtitle=xt, ytitle=yt, title=f'Quantile–Quantile plot' if cmd == 'qqplot' else None)
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


@command('cumul')
def cmd_cumul(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = d.resolve(p.body.strip())
    x = d.cols[v]
    out = np.full(d.n, np.nan)
    m0 = ip.mark(p) & ~np.isnan(x)
    gid = ip.by_groups(by)[0] if by else np.zeros(d.n, int)
    for g in np.unique(gid):
        I = np.flatnonzero(m0 & (gid == g))
        s = I[np.argsort(x[I], kind='stable')]
        r = np.arange(1, len(I) + 1, dtype=float)
        if p.opts.has('equal'):
            r = np.searchsorted(x[s], x[s], side='right').astype(float)
        out[s] = r if p.opts.has('freq') else r / len(I)
    d.add_var(p.opts.get('generate', 3), out, 'float', label=f'ECDF of {v}')


@command('dotplot')
def cmd_dotplot(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    m = ip.mark(p)
    ov = p.opts.get('over')
    if ov:
        g = d.resolve(ov)
        S = [(d.value_text(g, l) or num_to_macro(l), d.cols[vs[0]][m & (d.cols[g] == l)]) for l in np.unique(d.cols[g][m & ~np.isnan(d.cols[g])])]
    else:
        S = [(d.varlab.get(v, v), d.cols[v][m]) for v in vs]
    A = np.concatenate([s for _, s in S])
    A = A[~np.isnan(A)]
    ny = int(float(p.opts.get('ny') or 35))
    w = (A.max() - A.min()) / ny or 1
    fig = Figure(ip)
    mx = max(np.unique(np.round((s[~np.isnan(s)] - A.min()) / w), return_counts=True)[1].max() for _, s in S if (~np.isnan(s)).any())
    for i, (l, s) in enumerate(S):
        s = np.sort(s[~np.isnan(s)])
        b = np.round((s - A.min()) / w)
        for u in np.unique(b):
            k = int((b == u).sum())
            off = np.arange(k) / mx * 0.85
            off = off - off.mean() if p.opts.has('center') else off - 0.4
            fig.ax.scatter(i + 1 + off, np.full(k, A.min() + u * w), s=12, color=stata_color(p.opts.get('mcolor'), stata_color('navy')))
    if len(S) > 1:
        fig.ax.set_xticks(range(1, len(S) + 1), [l for l, _ in S])
        fig.ax.set_xlim(0.4, len(S) + 0.6)
    fig.set_default_titles(xtitle='Frequency' if len(S) == 1 else '', ytitle=d.varlab.get(vs[0], vs[0]))
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


@command('vioplot')
def cmd_vioplot(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    m = ip.mark(p)
    ov = p.opts.get('over')
    if ov:
        g = d.resolve(ov.split(',')[0].strip())
        S = [((d.varlab.get(v, v) + ' ' if len(vs) > 1 else '') + (d.value_text(g, l) or num_to_macro(l)), d.cols[v][m & (d.cols[g] == l)]) for v in vs for l in np.unique(d.cols[g][m & ~np.isnan(d.cols[g])])]
    else:
        S = [(d.varlab.get(v, v), d.cols[v][m]) for v in vs]
    fig = Figure(ip)
    for i, (l, x) in enumerate(S, 1):
        x = x[~np.isnan(x)]
        gx, gy = kdensity(x)
        q1, md, q3 = np.percentile(x, [25, 50, 75])
        k = (gx >= x.min()) & (gx <= x.max())
        gy = gy / gy.max() * 0.4
        c = stata_color(PALETTE[0])
        fig.ax.fill_betweenx(gx[k], i - gy[k], i + gy[k], color=(*c[:3], 0.45) if isinstance(c, tuple) else c, lw=0.8)
        r = 1.5 * (q3 - q1)
        fig.ax.plot([i, i], [x[x >= q1 - r].min(), x[x <= q3 + r].max()], color='0.2', lw=1)
        fig.ax.plot([i, i], [q1, q3], color='0.2', lw=5, solid_capstyle='butt')
        fig.ax.scatter([i], [md], color='white', s=16, zorder=4)
    fig.ax.set_xticks(range(1, len(S) + 1), [l for l, _ in S])
    fig.set_default_titles(xtitle='', ytitle=d.varlab.get(vs[0], vs[0]) if len(vs) == 1 else '')
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


@command('heatplot')
def cmd_heatplot(ip, cmd, rest, by):
    p = parse_command(rest)
    d, o = ip.data, p.opts
    b = p.body.strip()
    fig = Figure(ip)
    ax = fig.ax
    nm = re.match(r'^(?:matrix\()?([\w()]+)\)?$', b)
    M = None
    if nm and not d.has(b):
        from .cmds_core import _matrix_expr
        M = _matrix_expr(ip, nm.group(1).strip())
    if M is not None:
        A, rl, cl = np.array(M.a, float), M.rownames, M.colnames
        if o.has('lower'):
            A[np.triu_indices(len(A), 1)] = np.nan
        if o.has('upper'):
            A[np.tril_indices(len(A), -1)] = np.nan
        ax.set_yticks(range(len(rl)), rl)
        ax.set_xticks(range(len(cl)), cl, rotation=45 if len(cl) > 6 else 0)
        h = ax.imshow(A, aspect='auto', cmap='RdBu_r' if np.nanmin(A) < 0 else 'viridis', vmin=-np.nanmax(np.abs(A)) if np.nanmin(A) < 0 else None, vmax=np.nanmax(np.abs(A)))
    else:
        vs = [d.resolve(re.sub(r'^i\.', '', t)) for t in split_top(b)]
        fac = [t.startswith('i.') for t in split_top(b)]
        if len(vs) == 2:
            vs, fac = [None] + vs, [False] + fac
        m = ip.mark(p)
        for v in vs:
            m &= ~np.isnan(d.cols[v]) if v else True
        y, x = d.cols[vs[1]][m], d.cols[vs[2]][m]
        z = d.cols[vs[0]][m] if vs[0] else None

        def bins(a, f):
            if f or len(np.unique(a)) <= 20:
                u, i = np.unique(a, return_inverse=True)
                return u, i
            e = np.linspace(a.min(), a.max(), 21)
            return (e[1:] + e[:-1]) / 2, np.clip(np.searchsorted(e, a, side='right') - 1, 0, 19)
        uy, iy = bins(y, fac[1])
        ux, ix = bins(x, fac[2])
        N, S = np.zeros((len(uy), len(ux))), np.zeros((len(uy), len(ux)))
        np.add.at(N, (iy, ix), 1)
        np.add.at(S, (iy, ix), z if z is not None else 1)
        with np.errstate(all='ignore'):
            A = np.where(N > 0, S / N if z is not None else 100 * N / N.sum(), np.nan)
        h = ax.imshow(A, aspect='auto', origin='lower', cmap='viridis')
        tk = lambda u, v: [d.value_text(v, q) or g_fmt(q, 5).strip() for q in u]
        sy, sx = max(1, len(uy) // 10), max(1, len(ux) // 10)
        ax.set_yticks(range(0, len(uy), sy), tk(uy, vs[1])[::sy])
        ax.set_xticks(range(0, len(ux), sx), tk(ux, vs[2])[::sx])
        fig.set_default_titles(xtitle=d.varlab.get(vs[2], vs[2]), ytitle=d.varlab.get(vs[1], vs[1]))
    if o.has('values') or o.get('values'):
        from .fmt import fmt_num
        f = re.search(r'format\((%[^)]*)\)', o.get('values') or '')
        for (i, j), v in np.ndenumerate(A):
            if v == v:
                r, g, b_, _a = h.cmap(h.norm(v))
                ax.text(j, i, (fmt_num(v, f.group(1)) if f else g_fmt(v, 5)).strip(), ha='center', va='center', fontsize=8, color='white' if 0.299 * r + 0.587 * g + 0.114 * b_ < 0.55 else 'black')
    ax.figure.colorbar(h, ax=ax)
    apply_global_options(fig, p.opts)
    finish_graph(ip, fig, p.opts)


@command('event_plot')
def cmd_event_plot(ip, cmd, rest, by):
    """event_plot [names or b#V], stub_lag(L#event) stub_lead(F#event) [together ciplottype()...]"""
    p = parse_command(rest)
    o = p.opts
    items = split_top(p.body) or ['.']
    lag, lead = (o.get('stub_lag') or '').split(), (o.get('stub_lead') or '').split()
    from .cmds_core import _matrix_expr
    fig = Figure(ip)
    off = float(o.get('shift') or 0)
    for i, it in enumerate(items):
        if '#' in it:
            a, v = it.split('#', 1)
            Mb, Mv = _matrix_expr(ip, a), _matrix_expr(ip, v)
            names, b = (Mb.colnames, Mb.a[0]) if Mb.a.shape[0] == 1 else (Mb.rownames, Mb.a[:, 0])
            V = np.diag(Mv.a) if Mv.a.shape[0] == Mv.a.shape[1] else Mv.a.ravel()
        else:
            e = ip.est if it == '.' else ip.stored.get(it) if hasattr(ip, 'stored') else None
            if e is None:
                raise StataError(f'estimation result {it} not found', 111)
            names, b, V = e['names'], e['b'], np.diag(e['V'])
        pts = []
        cm = e['cmd'] if '#' not in it else ''
        dl = {'did_imputation': ('tau#', 'pre#'), 'csdid': ('Tp#', 'Tm#'), 'did_multiplegt_dyn': ('Effect_#', 'Placebo_#')}.get(cm, ('L#event', 'F#event'))
        for st, sg in ((lag[min(i, len(lag) - 1)] if lag else dl[0], 1), (lead[min(i, len(lead) - 1)] if lead else dl[1], -1)):
            if st in ('', '.'):
                continue
            rx = re.compile('^' + re.escape(st).replace(r'\#', '#').replace('#', r'(\d+)') + '$')
            for nm, bb, vv in zip(names, b, V):
                k = rx.match(nm)
                if k and vv > 0:
                    pts.append((sg * int(k.group(1)), bb, math.sqrt(vv)))
        if not pts:
            raise StataError('no coefficients match stub_lag() and stub_lead()', 498)
        x, bb, s = np.array(sorted(pts)).T
        c = stata_color(PALETTE[i % len(PALETTE)])
        z = sps.norm.ppf(.5 + ip.level / 200)
        if (o.get('ciplottype') or ('rarea' if o.has('default_look') and len(items) == 1 else 'rcap')) == 'rarea':
            fig.ax.fill_between(x, bb - z * s, bb + z * s, color=c, alpha=.2, lw=0)
            h, = fig.ax.plot(x, bb, color=c, lw=1.5)
        else:
            h = fig.ax.errorbar(x + i * (off or 0.12), bb, yerr=z * s, fmt='o', color=c, ms=4, capsize=3, lw=1.2)
        if len(items) > 1:
            fig.legend_items.append((h, it.split('#')[0]))
    fig.ax.axhline(0, color='0.4', lw=1)
    fig.ax.axvline(-0.5, color='0.4', lw=1, ls='--')
    fig.set_default_titles(xtitle='Periods since the event', ytitle='Average effect')
    go = o.get('graph_opt')
    q = parse_command(',' + go).opts if go else o
    apply_global_options(fig, q)
    finish_graph(ip, fig, q)


_ = E
