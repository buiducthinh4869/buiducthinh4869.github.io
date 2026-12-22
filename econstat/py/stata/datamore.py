"""More data management: joinby, cross, stack, xpose, separate, ipolate, simulated data, infile/infix, rangestat,
putexcel, putdocx, asdoc, label language and friends."""
import hashlib
import math
import os
import re

import numpy as np

from . import expr as E
from . import grp
from .cmds_data import _load_dataset
from .data import Data
from .errors import StataError
from .fmt import g_fmt, comma_int, num_to_macro, fmt_num, miss_val
from .interp import command
from .cmds_core import _matrix_expr
from .officeout import write_docx, write_xlsx, col_name
from .syntax import parse_command, split_top, parse_numlist, quoted_strings, unquote


def _take(d, idx):
    """New dataset with the rows idx (−1 gives missing)."""
    o = d.copy()
    for v in d.vars:
        c = d.cols[v]
        if d.isstr(v):
            z = np.array([c[i] if i >= 0 else '' for i in idx], dtype=object)
        else:
            z = np.where(idx >= 0, c[np.maximum(idx, 0)] if len(c) else np.nan, np.nan)
        o.cols[v] = z
    o.n = len(idx)
    o.sortedby = []
    return o


def _attach(o, src, vs):
    for v in vs:
        o.vars.append(v)
        o.cols[v], o.types[v] = src.cols[v], src.types[v]
        for a in ('varlab', 'vallab', 'formats'):
            if v in getattr(src, a):
                getattr(o, a)[v] = getattr(src, a)[v]
    for k, l in src.labels.items():
        o.labels.setdefault(k, l)


@command('joinby', 'cross')
def cmd_joinby(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    u = _load_dataset(ip, unquote(p.using))
    if cmd == 'cross':
        key = []
        a, b = np.zeros(d.n, int), np.zeros(u.n, int)
    else:
        key = d.expand_varlist(p.body.split()) if p.body.strip() else [v for v in d.vars if v in u.vars]
        for v in key:
            if v not in u.vars:
                raise StataError(f'variable {v} not found in using data', 111)
        c = grp.codes([np.concatenate([d.cols[v], u.cols[v]]) for v in key])
        a, b = c[:d.n], c[d.n:]
    ob = np.argsort(b, kind='stable')
    lo, hi = np.searchsorted(b[ob], a, side='left'), np.searchsorted(b[ob], a, side='right')
    cnt = hi - lo
    um = (p.opts.get('unmatched', 5) or 'none').strip()
    keepm = um[0] in 'bm'
    ia, ib = [], []
    for i in range(d.n):
        if cnt[i]:
            ia.append(np.full(cnt[i], i))
            ib.append(ob[lo[i]:hi[i]])
        elif keepm:
            ia.append(np.array([i]))
            ib.append(np.array([-1]))
    extra = np.flatnonzero(~np.isin(b, a)) if um[0] in 'bu' else np.zeros(0, int)
    ia = np.concatenate(ia + [np.full(len(extra), -1)]) if ia or len(extra) else np.zeros(0, int)
    ib = np.concatenate(ib + [extra]) if ib or len(extra) else np.zeros(0, int)
    ia, ib = ia.astype(int), ib.astype(int)
    o, uu = _take(d, ia), _take(u, ib)
    for v in key:
        o.cols[v] = np.where(ia >= 0, o.cols[v], uu.cols[v]) if not d.isstr(v) else np.array([x if i >= 0 else y for x, y, i in zip(o.cols[v], uu.cols[v], ia)], dtype=object)
    if p.opts.has('update'):
        for v in [q for q in u.vars if q in d.vars and q not in key]:
            if not d.isstr(v):
                o.cols[v] = np.where(np.isnan(o.cols[v]) | (p.opts.has('replace') & ~np.isnan(uu.cols[v])), uu.cols[v], o.cols[v])
    _attach(o, uu, [v for v in u.vars if v not in o.vars])
    o.filename = d.filename
    if um[0] != 'n':
        nm = p.opts.get('_merge', 6) or '_merge'
        o.add_var(nm, np.where(ib < 0, 1.0, np.where(ia < 0, 2.0, 3.0)), 'byte')
    ip.data = o


@command('stack')
def cmd_stack(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body))
    into = p.opts.get('into', 1)
    k = int(float(p.opts.get('group', 1))) if p.opts.get('group', 1) else None
    names = into.split() if into else vs[:len(vs) // k]
    g = len(names)
    m = ip.mark(p)
    o = Data()
    t = len(vs) // g
    o.set_obs(int(m.sum()) * t)
    o.add_var('_stack', np.repeat(np.arange(1, t + 1, dtype=float), m.sum()), 'byte')
    for j, nm in enumerate(names):
        o.add_var(nm, np.concatenate([d.cols[vs[i * g + j]][m] for i in range(t)]), d.types[vs[j]])
    ip.data = o


@command('xpose')
def cmd_xpose(ip, cmd, rest, by):
    p = parse_command(rest if ',' in rest else ',' + rest)
    d = ip.data
    M = np.column_stack([np.full(d.n, np.nan) if d.isstr(v) else d.cols[v] for v in d.vars]).T
    o = Data()
    o.set_obs(M.shape[0])
    for j in range(M.shape[1]):
        o.add_var(f'v{j + 1}', M[:, j], 'double' if p.opts.has('promote') else 'float')
    if p.opts.has('varname', 1):
        o.add_var('_varname', np.array(d.vars, dtype=object), 'str32')
    ip.data = o


@command('separate')
def cmd_separate(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = d.resolve(p.body.strip())
    m = ip.mark(p)
    b = p.opts.get('by')
    stub = p.opts.get('generate', 1) or v
    x = d.cols[v]
    if re.fullmatch(r'\w+', b.strip()):
        g = d.cols[d.resolve(b.strip())]
        lv = [l for l in np.unique(g[m])if l == l]
        sets = [(num_to_macro(l) if not p.opts.has('sequential', 3) else str(i + 1), g == l, f'{b.strip()} == {num_to_macro(l)}') for i, l in enumerate(lv)]
    else:
        g = np.asarray(E.eval_expr(b, E.Ctx(ip, d)), float)
        sets = [('0', g == 0, f'!({b})'), ('1', (g != 0) & ~np.isnan(g), b)]
    for s, q, l in sets:
        d.add_var(stub + s, np.where(m & q, x, np.nan), d.types[v], fmt=d.formats.get(v), label=f'{v}, {l}')


@command('ipolate')
def cmd_ipolate(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    y, x = [d.resolve(q) for q in p.body.split()[:2]]
    out = np.full(d.n, np.nan)
    m0 = ip.mark(p)

    def run(sel):
        m = m0 & sel & ~np.isnan(d.cols[x])
        xv, yv = d.cols[x][m], d.cols[y][m]
        ok = ~np.isnan(yv)
        ux = np.unique(xv[ok])
        if len(ux) == 0:
            return
        uy = np.array([yv[ok][xv[ok] == u].mean() for u in ux])
        r = np.interp(xv, ux, uy, left=np.nan, right=np.nan)
        if p.opts.has('epolate', 1) and len(ux) > 1:
            r = np.where(xv < ux[0], uy[0] + (xv - ux[0]) * (uy[1] - uy[0]) / (ux[1] - ux[0]), r)
            r = np.where(xv > ux[-1], uy[-1] + (xv - ux[-1]) * (uy[-1] - uy[-2]) / (ux[-1] - ux[-2]), r)
        out[m] = r
    if by:
        gid = ip.by_groups(by)[0]
        for g in range(int(gid.max()) + 1):
            run(gid == g)
    else:
        run(np.ones(d.n, bool))
    d.add_var(p.opts.get('generate', 3), out, 'float')
    k = int(np.isnan(out).sum())
    if k:
        ip.txt(f'({comma_int(k)} missing value{"s" if k > 1 else ""} generated)\n')


@command('drawnorm', 'corr2data')
def cmd_drawnorm(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = p.body.split()
    k = len(vs)
    vs = [f'{re.match(r"^(.*?)(\d+)$", a).group(1)}{i}' for a, b in [v.split('-') for v in vs if '-' in v] for i in range(int(re.search(r'\d+$', a).group(0)), int(re.search(r'\d+$', b).group(0)) + 1)] or vs
    k = len(vs)
    nn = p.opts.get('n')
    if p.opts.has('clear'):
        ip.data = d = Data()
    if nn:
        d.set_obs(int(float(nn)))
    n = d.n
    if p.opts.get('seed'):
        ip.dispatch(f'set seed {p.opts.get("seed")}')

    def mat(a, l):
        s = p.opts.get(a, l)
        if s is None:
            return None
        try:
            return np.array([[float(ip.eval_scalar(q)) for q in r.replace(',', ' ').split()] for r in s.strip().strip('()').split('\\')])
        except StataError:
            return np.asarray(_matrix_expr(ip, s.strip()).a, float)

    def full(M):
        if M is None or M.shape[0] == k and M.shape[1] == k:
            return M
        v = M.ravel()
        F = np.zeros((k, k))
        st = (p.opts.get('cstorage', 2) or 'lower')
        ix = np.tril_indices(k) if st.startswith('l') else np.triu_indices(k)
        F[ix] = v
        return F + F.T - np.diag(np.diag(F))
    mu, sd, C, V = mat('means', 1), mat('sds', 2), full(mat('corr', 4)), full(mat('cov', 3))
    mu = np.zeros(k) if mu is None else np.broadcast_to(mu.ravel(), (k,))
    if V is None:
        C = np.eye(k) if C is None else C
        s = np.ones(k) if sd is None else np.broadcast_to(sd.ravel(), (k,))
        V = C * np.outer(s, s)
    w, U = np.linalg.eigh(V)
    if w.min() < -1e-8 * w.max():
        raise StataError('matrix not positive semidefinite', 506)
    A = U * np.sqrt(np.maximum(w, 0))
    from scipy.special import ndtri
    Z = ndtri(np.clip(ip.mt.random(n * k), 1e-300, 1 - 1e-16)).reshape(k, n).T
    if cmd == 'corr2data':
        Z = Z - Z.mean(0)
        Z = Z @ np.linalg.inv(np.linalg.cholesky(np.cov(Z.T).reshape(k, k))).T
    X = mu + Z @ A.T
    for j, v in enumerate(vs):
        d.add_var(v, X[:, j], 'double' if p.opts.has('double') else 'float')
    ip.txt(f'(obs {comma_int(n)})\n') if cmd == 'corr2data' or nn else None


@command('expandcl')
def cmd_expandcl(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    m = ip.mark(p)
    k = np.asarray(E.eval_expr(p.body.lstrip('= '), E.Ctx(ip, d)), float) * np.ones(d.n)
    c = grp.codes([d.cols[v] for v in d.expand_varlist(p.opts.get('cluster', 2).split())])
    k = np.where(m & (k >= 1), np.nan_to_num(k, nan=1), 1).astype(int)
    idx, cid = [np.arange(d.n)], [c.astype(int)]
    nx = int(c.max()) + 1
    for g in range(int(c.max()) + 1):
        I = np.flatnonzero(c == g)
        for _ in range(k[I[0]] - 1):
            idx.append(I)
            cid.append(np.full(len(I), nx))
            nx += 1
    idx = np.concatenate(idx)
    n0 = d.n
    ip.data = _take(d, idx)
    ip.data.add_var(p.opts.get('generate', 3), np.concatenate(cid) + 1.0, 'long')
    ip.txt(f'({comma_int(len(idx) - n0)} observations created)\n')


# ================================================================ text files
def _dct(ip, fn):
    """Read a Stata dictionary: returns (kind, specs, data file, first line)."""
    with open(ip.path(fn, must_exist=True, ext='.dct'), encoding='utf-8', errors='replace') as fh:
        t = fh.read()
    m = re.search(r'\b(infix|infile)?\s*dictionary\s*(?:using\s+("[^"]+"|\S+))?\s*\{(.*?)\}(.*)$', t, re.S)
    if not m:
        raise StataError('invalid dictionary file', 198)
    return m.group(1) or 'infile', m.group(3), unquote(m.group(2)) if m.group(2) else None, m.group(4)


@command('infix', 'infile')
def cmd_infix(ip, cmd, rest, by):
    p = parse_command(rest)
    body, fn = p.body, unquote(p.using)
    raw = None
    if not body.strip() or p.opts.get('using'):
        cmd, body, f2, tail = _dct(ip, fn)
        body = re.sub(r'(?m)^\s*\*.*$', '', body)
        if p.opts.get('using') or f2:
            fn = unquote(p.opts.get('using') or f2)
        else:
            raw = tail.lstrip('\n')
    if raw is None:
        path = ip.path(fn, must_exist=True)
        with open(path, encoding='utf-8', errors='replace') as fh:
            raw = fh.read()
    if p.opts.has('clear'):
        ip.data = Data()
    d = ip.data
    if d.n:
        raise StataError('you must start with an empty dataset', 18)
    TY = 'byte|int|long|float|double|str\\d*|strL'
    out, types, labs = [], [], {}
    lines = raw.splitlines()
    real = lambda s: (np.nan if s.strip() in ('', '.') else E._real(s.strip()))
    if cmd == 'infix':
        fl = re.search(r'(\d+)\s+firstlineoffile|firstlineoffile\s+(\d+)|\b(\d+)\s+first', body)
        if fl:
            lines = lines[int(next(q for q in fl.groups() if q)) - 1:]
            body = body.replace(fl.group(0), '')
        nl = re.search(r'(\d+)\s+lines?\b', body)
        per = int(nl.group(1)) if nl else 1
        body = re.sub(r'\d+\s+lines?\b', '', body)
        ln = 0
        for a in re.finditer(rf'(\d+)\s*:|/|(?:\b({TY})\s+)?([A-Za-z_]\w*)\s+(\d+)\s*(?:-\s*(\d+))?', body):
            if a.group(1):
                ln = int(a.group(1)) - 1
            elif a.group(0) == '/':
                ln += 1
            else:
                out.append((a.group(3), ln, int(a.group(4)) - 1, int(a.group(5) or a.group(4))))
                types.append(a.group(2) or 'float')
        per = max(per, 1 + max(q[1] for q in out))
        R = [lines[i:i + per] for i in range(0, len(lines) - per + 1, per)]
        cols = [[(r[l][a:b] if len(r) > l else '') for r in R] for _, l, a, b in out]
        names = [q[0] for q in out]
    else:
        spec = re.findall(rf'(?:_column\((\d+)\)\s*)?(?:\b({TY})\s+)?([A-Za-z_]\w*)(?:\s*%-?(\d+)(?:\.\d+)?([fgsS]))?(?:\s*"([^"]*)")?', re.sub(r'_(?:first|lines|lrecl)\w*\(\d+\)', '', body))
        spec = [s for s in spec if s[2] not in ('_skip', '_newline')]
        names, types = [s[2] for s in spec], [s[1] or ('str244' if s[4] in 'sS' and s[4] else 'float') for s in spec]
        labs = {s[2]: s[5] for s in spec if s[5]}
        fr = re.search(r'_first\w*\((\d+)\)', body)
        lines = lines[int(fr.group(1)) - 1:] if fr else lines
        if any(s[0] or s[3] for s in spec):
            cols, pos = [], 0
            for s in spec:
                a = int(s[0]) - 1 if s[0] else pos
                b = a + int(s[3] or 0) if s[3] else None
                cols.append([(l[a:b] if b else (l[a:].split() or [''])[0]) for l in lines if l.strip()])
                pos = b or a
        else:
            tk = [t.strip('"') for t in re.findall(r'"[^"]*"|[^\s,]+', '\n'.join(lines))]
            n = len(tk) // len(names)
            cols = [tk[j:n * len(names):len(names)] for j in range(len(names))]
    n = len(cols[0])
    d.set_obs(n)
    for nm, ty, c in zip(names, types, cols):
        if ty.startswith('str'):
            v = np.array([str(x).strip() for x in c], dtype=object)
            d.add_var(nm, v, ty if ty != 'str' else f'str{max([len(x) for x in v] + [1])}', label=labs.get(nm))
        else:
            d.add_var(nm, np.array([real(str(x)) for x in c], float), ty, label=labs.get(nm))
    m = ip.mark(p)
    if not m.all():
        d.keep_obs(m)
    ip.txt(f'({comma_int(d.n)} observations read)\n')


@command('saveold')
def cmd_saveold(ip, cmd, rest, by):
    p = parse_command(rest)
    return ip.dispatch(f'save {p.body}' + (', replace' if p.opts.has('replace') else ''))


@command('datasignature')
def cmd_datasig(ip, cmd, rest, by):
    d = ip.data
    h = hashlib.sha1()
    for v in d.vars:
        c = d.cols[v]
        h.update(v.encode())
        h.update('\x00'.join(map(str, c)).encode() if d.isstr(v) else np.asarray(c, float).tobytes())
    q = h.hexdigest()
    s = f'{d.n}:{len(d.vars)}({hashlib.sha1(" ".join(d.vars).encode()).hexdigest()[:5]}):{int(q[:9], 16) % 10 ** 10}:{int(q[9:18], 16) % 10 ** 10}'
    sub = rest.split(',')[0].strip()
    if sub.startswith('conf'):
        old = d.chars.get('_dta[datasignature]')
        if old is None:
            raise StataError('data signature has not been set', 459)
        if old != s:
            raise StataError(f'data have changed since signature was set', 9)
        ip.txt('  (data unchanged since signature was set)\n')
    else:
        ip.txt(f'  {s}\n')
        if sub == 'set':
            d.chars['_dta[datasignature]'] = s
    ip.set_r(macros={'datasignature': s})


# ================================================================ rangestat
@command('rangestat', 'asrol')
def cmd_rangestat(ip, cmd, rest, by):
    if cmd == 'asrol':
        raise StataError('asrol is not available in EconStat; use rangestat (stat) var, interval(time -k 0) by(id)', 199)
    p = parse_command(rest)
    d = ip.data
    iv = p.opts.get('interval', 1).split()
    key = d.resolve(iv[0])
    k = d.cols[key]
    m = ip.mark(p) & ~np.isnan(k)

    def bound(t, s):
        if t == '.':
            return np.full(d.n, s * np.inf)
        try:
            return k + float(t)
        except ValueError:
            return d.cols[d.resolve(t)]
    lo, hi = bound(iv[1], -1), bound(iv[2], 1)
    g = grp.codes([d.cols[v] for v in d.expand_varlist(p.opts.get('by').split())]) if p.opts.get('by') else np.zeros(d.n, int)
    specs, st = [], 'mean'
    for t in split_top(p.body):
        if t.startswith('('):
            st = t[1:-1].strip()
            continue
        nm, v = t.split('=') if '=' in t else (None, t)
        for q in d.expand_varlist([v]):
            specs.append((nm or f'{q}_{st}', st, q))
    ex = p.opts.has('excludeself')
    I = np.flatnonzero(m)
    o = I[np.lexsort((k[I], g[I]))]
    go, ko = g[o], k[o]
    G = int(g.max()) + 1
    gs, ge = np.searchsorted(go, np.arange(G), 'left'), np.searchsorted(go, np.arange(G), 'right')
    A, B = np.zeros(d.n, int), np.zeros(d.n, int)
    for q in range(G):
        J = I[g[I] == q]
        A[J] = gs[q] + np.searchsorted(ko[gs[q]:ge[q]], lo[J], 'left')
        B[J] = gs[q] + np.searchsorted(ko[gs[q]:ge[q]], hi[J], 'right')
    B = np.maximum(A, B)
    pos = np.full(d.n, -1)
    pos[o] = np.arange(len(o))
    if any(s in ('reg', 'corr') for _, s, _ in specs):
        raise StataError('rangestat (reg) and (corr) are not supported; use rolling: regress', 198)
    for nm, s, v in specs:
        x = d.cols[v][o]
        ok = ~np.isnan(x)
        z = np.where(ok, x, 0)
        mu = z.sum() / max(ok.sum(), 1)
        c0, c1, c2 = [np.r_[0, np.cumsum(q)] for q in (ok, np.where(ok, x - mu, 0), np.where(ok, (x - mu) ** 2, 0))]
        n, s1, s2 = [(q[B] - q[A]).astype(float) for q in (c0, c1, c2)]
        if ex:
            self_ = (pos >= A) & (pos < B) & m
            own = np.where(np.isnan(d.cols[v]), 0, 1) * self_
            xv = np.where(np.isnan(d.cols[v]), 0, d.cols[v] - mu) * self_
            n, s1, s2 = n - own, s1 - xv, s2 - xv ** 2
        with np.errstate(all='ignore'):
            if s in ('mean', 'sum', 'count', 'obs', 'sd', 'variance'):
                r = {'mean': s1 / n + mu, 'sum': s1 + n * mu, 'count': n, 'obs': n, 'variance': (s2 - s1 ** 2 / n) / (n - 1), 'sd': np.sqrt(np.maximum((s2 - s1 ** 2 / n) / (n - 1), 0))}[s]
                r = np.where(n > (1 if s in ('sd', 'variance') else 0), r, np.nan) if s not in ('count', 'obs') else r
            else:
                from .tabs17 import stat_of
                r = np.full(d.n, np.nan)
                for i in I:
                    w = x[A[i]:B[i]]
                    if ex and A[i] <= pos[i] < B[i]:
                        w = np.delete(w, pos[i] - A[i])
                    r[i] = stat_of(s, w) if len(w) else np.nan
        d.add_var(nm, np.where(m, r, np.nan), 'double', label=f'{s} of {v}')


# ================================================================ putexcel / putdocx
def _cellref(s):
    m = re.fullmatch(r'\$?([A-Za-z]+)\$?(\d+)', s)
    j = 0
    for ch in m.group(1).upper():
        j = j * 26 + ord(ch) - 64
    return int(m.group(2)) - 1, j - 1


@command('putexcel')
def cmd_putexcel(ip, cmd, rest, by):
    p = parse_command(rest.replace('=', ' = ', 0))
    st = getattr(ip, '_putxl', None)
    b = p.body.strip()
    w = b.split(None, 1)
    if w and w[0] == 'set':
        fn = unquote(w[1])
        fn += '' if '.' in os.path.basename(fn) else '.xlsx'
        path = ip.path(fn)
        sh = (p.opts.get('sheet') or 'Sheet1').split(',')[0].strip().strip('"')
        books = {}
        if ip.exists(path):
            if p.opts.has('modify'):
                import openpyxl
                wb = openpyxl.load_workbook(path)
                books = {s.title: {(c.row - 1, c.column - 1): [c.value, {}] for r in s.iter_rows() for c in r if c.value is not None} for s in wb}
            elif not p.opts.has('replace'):
                raise StataError(f'file {fn} already exists; must specify modify or replace', 602)
        if 'replace' in (p.opts.get('sheet') or ''):
            books[sh] = {}
        books.setdefault(sh, {})
        ip._putxl = {'fn': fn, 'path': path, 'sheet': sh, 'books': books, 'open': p.opts.has('open')}
        ip.txt(f'note: file will be {"modified" if p.opts.has("modify") else "replaced"} when the first putexcel command is issued\n')
        return
    if w and w[0] in ('clear', 'close', 'save', 'describe'):
        if w[0] in ('close', 'save') and st:
            _xl_save(ip, st)
        if w[0] == 'clear':
            ip._putxl = None
        return
    if not st:
        raise StataError('putexcel set must be specified first', 198)
    S = st['books'][st['sheet']]
    fmt = {}
    for k in ('bold', 'italic'):
        if p.opts.has(k):
            fmt[k] = 1
    if p.opts.get('nformat', 4):
        q = p.opts.get('nformat', 4).strip('"')
        fmt['nf'] = {'number': '0', 'number_d2': '0.00', 'number_sep': '#,##0', 'number_sep_d2': '#,##0.00', 'percent': '0%', 'percent_d2': '0.00%'}.get(q, q)
    for k in ('hcenter', 'left', 'right'):
        if p.opts.has(k):
            fmt['align'] = k.replace('hcenter', 'center')
    bd = p.opts.get('border')
    if bd is not None or p.opts.has('border'):
        q = (bd or 'all').split(',')[0]
        for k in ('top', 'bottom'):
            if q in (k, 'all'):
                fmt[k] = 1
    items = re.findall(r'(\$?[A-Za-z]+\$?\d+(?::\$?[A-Za-z]+\$?\d+)?)(\s*=\s*((?:[^\s()"]*\((?:[^()]|\([^()]*\))*\)|`"[\s\S]*?"\'|"[^"]*"|[^\s])+))?', b)
    if not items:
        raise StataError('invalid cell specification', 198)
    for ref, has, val in items:
        a, z = [_cellref(q) for q in (ref.split(':') + ref.split(':'))[:2]]
        cells = [(i, j) for i in range(a[0], z[0] + 1) for j in range(a[1], z[1] + 1)]
        if has:
            m = re.fullmatch(r'matrix\((.*?)\)', val.strip())
            if m:
                nm, _, o = m.group(1).partition(',')
                M = _matrix_expr(ip, nm.strip())
                w_ = o.split() + p.opts.names()
                rn, cn = 'names' in w_ or 'rownames' in w_, 'names' in w_ or 'colnames' in w_
                A = np.asarray(M.a, float)
                rs, cs = M.rownames, M.colnames
                for i in range(A.shape[0]):
                    for j in range(A.shape[1]):
                        S[(a[0] + i + cn, a[1] + j + rn)] = [None if A[i, j] != A[i, j] else float(A[i, j]), dict(fmt)]
                for i, t in enumerate(rs if rn else []):
                    S[(a[0] + i + cn, a[1])] = [t.split(':')[-1], {}]
                for j, t in enumerate(cs if cn else []):
                    S[(a[0], a[1] + j + rn)] = [t.split(':')[-1], {}]
                continue
            if val.startswith('formula('):
                v = '=' + unquote(val[8:-1]).lstrip('=')
            elif val.startswith(('image(', 'picture(')):
                raise StataError('putexcel image() is not supported in EconStat; use putdocx image', 198)
            elif re.match(r'^\([^()]*\)$', val) or not val.startswith(('"', '`')):
                v = ip.eval_scalar(val)
                v = v if isinstance(v, str) else (None if v != v else float(v))
            else:
                v = unquote(val)
            for c in cells:
                S[c] = [v, {**S.get(c, [None, {}])[1], **fmt}]
        else:
            for c in cells:
                o = S.setdefault(c, [None, {}])
                o[1] = {**o[1], **fmt}
    _xl_save(ip, st)
    ip.txt(f'file {st["fn"]} saved\n')


def _xl_save(ip, st):
    sheets = {}
    for nm, S in st['books'].items():
        R = max((r for r, _ in S), default=-1) + 1
        C = max((c for _, c in S), default=-1) + 1
        rows = [[None] * C for _ in range(R)]
        for (r, c), (v, f) in S.items():
            rows[r][c] = (v, f) if f else v
        sheets[nm] = rows
    write_xlsx(st['path'], sheets)


@command('putdocx', 'putpdf')
def cmd_putdocx(ip, cmd, rest, by):
    if cmd == 'putpdf':
        raise StataError('putpdf is not supported in EconStat; use putdocx, then print to PDF', 199)
    p = parse_command(rest)
    b = p.body.strip()
    w = (b.split(None, 1) + ['', ''])[:2]
    sub, arg = w
    if sub == 'begin':
        ip._docx = {'blocks': [], 'tabs': {}}
        return
    st = getattr(ip, '_docx', None)
    if st is None:
        raise StataError('document not created; use putdocx begin', 198)
    B, o = st['blocks'], p.opts
    if sub == 'clear':
        ip._docx = None
    elif sub == 'paragraph':
        B.append(['p', [], o.get('style'), {'center': 'center', 'right': 'right', 'both': 'both'}.get(o.get('halign') or '')])
    elif sub == 'text':
        if not B or B[-1][0] != 'p':
            B.append(['p', [], None, None])
        m = re.match(r'^\((.*)\)$', arg, re.S)
        v = m.group(1).strip() if m else arg
        v = unquote(v) if v[:1] in '"`' and not re.search(r'"\s*[+]', v) else ip.eval_scalar(v)
        if not isinstance(v, str):
            v = fmt_num(v, o.get('nformat', 4)).strip() if o.get('nformat', 4) else g_fmt(v).strip()
        B[-1][1].append((v, {'bold': o.has('bold'), 'italic': o.has('italic')}))
        if o.get('linebreak') or o.has('linebreak'):
            B.append(['p', [], None, None])
    elif sub == 'image':
        fn = ip.path(unquote(arg), must_exist=True)
        if not fn.lower().endswith('.png'):
            raise StataError('putdocx image needs a .png file; use graph export name.png', 198)
        wd = o.get('width')
        f = float(re.match(r'[\d.]+', wd).group(0)) * (1 / 2.54 if wd.endswith('cm') else 1) if wd else 6
        B.append(['image', fn, f])
    elif sub in ('pagebreak', 'sectionbreak'):
        B.append(['pagebreak'])
    elif sub == 'table':
        _docx_table(ip, st, arg, o)
    elif sub == 'save':
        fn = unquote(arg)
        fn += '' if fn.endswith('.docx') else '.docx'
        path = ip.path(fn)
        if ip.exists(path) and not (o.has('replace') or o.has('append')):
            raise StataError(f'file {fn} already exists', 602)
        write_docx(path, [tuple(q) if q[0] != 'table' else ('table', q[1], q[2]) for q in B])
        ip._docx = None
        ip.txt(f'successfully created "{fn}"\n')
    else:
        raise StataError(f'putdocx {sub} not supported', 198)


def _docx_table(ip, st, arg, o):
    m = re.match(r'^(\w+)\s*\(([^()]*(?:\([^()]*\))?[^()]*)\)\s*(?:=\s*(.*))?$', arg, re.S)
    if m and m.group(1) in st['tabs']:                       # tablename(i,j) = (exp)
        T = st['tabs'][m.group(1)]
        i, j = [int(ip.eval_scalar(q)) for q in m.group(2).split(',')[:2]] if '.' not in m.group(2) else (0, 0)
        if m.group(3):
            v = m.group(3).strip()
            v = v[1:-1].strip() if v.startswith('(') and v.endswith(')') else v
            v = unquote(v) if v[:1] in '"`' and not re.search(r'"\s*[+]', v) else ip.eval_scalar(v)
            if not isinstance(v, str):
                v = fmt_num(v, o.get('nformat', 4)).strip() if o.get('nformat', 4) else g_fmt(v).strip()
            T[1][i - 1][j - 1] = v
        return
    m = re.match(r'^(\w+)\s*=\s*(.*)$', arg, re.S)
    if not m:
        raise StataError('syntax: putdocx table name = (r,c) | data(varlist) | matrix(name) | etable', 198)
    nm, src = m.group(1), m.group(2).strip()
    f = o.get('nformat', 4)
    sh = lambda v: '' if v != v else (fmt_num(v, f).strip() if f else g_fmt(v).strip())
    nh = 1
    if src.startswith('etable'):
        e = ip.est
        if e is None:
            raise StataError('last estimates not found', 301)
        from scipy import stats as sps
        rows = [[e['macros'].get('depvar') or '', 'Coefficient', 'Std. err.', 't' if e.get('df_r') else 'z', 'P>|t|' if e.get('df_r') else 'P>|z|', f'[{ip.level:g}% conf.', 'interval]']]
        D = sps.t(e['df_r']) if e.get('df_r') else sps.norm
        for q, c, s in zip(e['names'], e['b'], np.sqrt(np.diag(e['V']))):
            if s > 0:
                h = D.ppf(.5 + ip.level / 200) * s
                rows.append([q, g_fmt(c).strip(), g_fmt(s).strip(), f'{c / s:.2f}', f'{2 * D.sf(abs(c / s)):.3f}', g_fmt(c - h).strip(), g_fmt(c + h).strip()])
    elif src.startswith('data('):
        d = ip.data
        q = parse_command(src[src.index(')') + 1:].strip())
        k = ip.mark(q)
        vs = d.expand_varlist(unquote(src[5:src.index(')')]).split())
        rows = [vs] + [[(d.cols[v][i] if d.isstr(v) else (d.value_text(v, d.cols[v][i]) or sh(d.cols[v][i]))) for v in vs] for i in np.flatnonzero(k)]
        if not o.has('varnames'):
            rows, nh = rows[1:], 0
    elif src.startswith('matrix('):
        M = _matrix_expr(ip, src[7:-1].strip())
        A = np.asarray(M.a, float)
        rows = [[sh(v) for v in r] for r in A]
        nh = 0
        if o.has('rownames'):
            rows = [[a] + r for a, r in zip(M.rownames, rows)]
        if o.has('colnames'):
            rows = [[''] * o.has('rownames') + list(M.colnames)] + rows
            nh = 1
    else:
        r, c = [int(ip.eval_scalar(q)) for q in src.strip('()').split(',')]
        rows, nh = [[''] * c for _ in range(r)], 1
    if o.get('title'):
        st['blocks'].append(['p', [(unquote(o.get('title')), {'bold': True})], None, 'center'])
    T = ['table', rows, nh]
    st['tabs'][nm] = T
    st['blocks'].append(T)


@command('asdoc')
def cmd_asdoc(ip, cmd, rest, by):
    """asdoc <command>: run the command and append its output to a Word document."""
    m = re.match(r'^(.*?)(?:,(.*))?$', rest.strip(), re.S)
    o = parse_command(',' + (m.group(2) or '')).opts
    own = ('save', 'replace', 'append', 'title', 'dec', 'font', 'fs', 'text', 'nest', 'label', 'fhr', 'fhc')
    keep = [t for t in split_top(m.group(2) or '') if not t.split('(')[0].strip() in own]
    line = m.group(1).strip() + (', ' + ' '.join(keep) if keep else '')
    fn = o.get('save') or 'Myfile.doc'
    fn = re.sub(r'\.docx?$', '', fn) + '.docx'
    st = ip.__dict__.setdefault('_asdoc', {})
    if o.has('replace') or fn not in st:
        st[fn] = []
    ti = o.get('title')
    ip.dispatch(line)
    c0 = line.split()[0]
    dx = {'blocks': st[fn], 'tabs': {}}
    if ti:
        st[fn].append(['p', [(unquote(ti), {'bold': True})], None, None])
    d = ip.data
    if c0.startswith('su'):
        p = parse_command(line[len(c0):])
        vs = [v for v in (d.expand_varlist(split_top(p.body)) if p.body.strip() else d.vars) if not d.isstr(v)]
        k = ip.mark(p)
        dec = int(float(o.get('dec') or 3))
        rows = [['Variable', 'Obs', 'Mean', 'Std. Dev.', 'Min', 'Max']]
        for v in vs:
            x = d.cols[v][k]
            x = x[~np.isnan(x)]
            rows.append([v, str(len(x))] + ([f'{q:.{dec}f}' for q in (x.mean(), x.std(ddof=1), x.min(), x.max())] if len(x) > 1 else [''] * 4))
        st[fn].append(['table', rows, 1])
    elif ip.est is not None and ip.est['macros'].get('cmd', '').startswith(c0[:3]):
        _docx_table(ip, dx, 'e = etable', o)
    else:
        raise StataError(f'asdoc {c0} is not supported in EconStat (summarize and estimation commands are); use putdocx, esttab or dtable', 198)
    write_docx(ip.path(fn), [tuple(q) for q in st[fn]])
    ip.txt(f'Click to Open File:  {fn}\n')


_ = (math, parse_numlist, quoted_strings, col_name, miss_val)
