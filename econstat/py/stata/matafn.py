"""Mata: user-defined functions and the wider built-in library."""
import re

import numpy as np
from scipy import stats as sps, special as spc

from .errors import StataError
from .expr import Matrix, FUNCS
from .fmt import num_to_macro, fmt_num

_TYPES = r'(?:real|string|numeric|void|transmorphic|complex|function|scalar|matrix|vector|rowvector|colvector|pointer(?:\([^)]*\))?|struct\s+\w+|class\s+\w+)'
_FN = re.compile(r'(?m)^[ \t]*(?:' + _TYPES + r'\s+)+\*?(\w+)\s*\(([^)]*)\)\s*\{')
_DECL = re.compile(r'(?m)^[ \t]*(?:' + _TYPES + r'[ \t]+)+[\w \t,*]+;?[ \t]*$')


class MataReturn(Exception):
    def __init__(self, v):
        self.v = v


def extract_functions(mt, src):
    from .progs import _P, _tokenize
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    src = re.sub(r'(?m)//.*$', '', src)
    while True:
        m = _FN.search(src)
        if not m:
            break
        depth, j, q = 1, m.end(), False
        while j < len(src) and depth:
            c = src[j]
            if c == '"':
                q = not q
            elif not q:
                depth += c == '{'
                depth -= c == '}'
            j += 1
        body = src[m.end():j - 1]
        args = [a.strip().split()[-1].lstrip('*') for a in m.group(2).replace('|', ',').split(',') if a.strip()]
        mt.funcs[m.group(1)] = (args, _P(_tokenize(_DECL.sub('', body))).program())
        src = src[:m.start()] + src[j:]
    return _DECL.sub('', src)


def call_user(mt, f, args):
    names, body = mt.funcs[f]
    vals = [mt.ev(a) for a in args]
    outer = mt.vars
    mt.vars = {n: (v.copy() if isinstance(v, np.ndarray) else v) for n, v in zip(names, vals)}
    mt.depth = getattr(mt, 'depth', 0) + 1
    ret = None
    try:
        if mt.depth > 200:
            raise StataError('mata: recursion too deep', 3000)
        for s in body:
            mt.exec(s, show=True)
    except MataReturn as r:
        ret = r.v
    finally:
        inner, mt.vars = mt.vars, outer
        mt.depth -= 1
    for n, a in zip(names, args):           # arguments are passed by reference
        if a[0] == 'name' and n in inner:
            outer[a[1]] = inner[n]
    return ret


def _apply_fn(mt, fn, vals):
    """Call a function given as &name with ready values."""
    nm = fn[1]
    if nm in mt.funcs:
        return call_user(mt, nm, [('const', v) for v in vals])
    return mt.call(nm, [('const', v) for v in vals])


def multi_out(mt, f, args):
    from .progs import _a2
    A = _a2(mt.ev(args[0])).astype(float)
    if f == 'symeigensystem':
        w, U = np.linalg.eigh((A + A.T) / 2)
        o = np.argsort(-w)
        outs = [U[:, o], w[o].reshape(1, -1)]
    elif f == 'eigensystem':
        w, U = np.linalg.eig(A)
        o = np.argsort(-np.abs(w))
        w, U = w[o], U[:, o]
        if np.allclose(w.imag, 0):
            w, U = w.real, U.real
        else:
            raise StataError('mata: complex eigenvalues are not supported', 3499)
        outs = [U, w.reshape(1, -1)]
    elif f in ('svd', 'fullsvd'):
        U, s, Vt = np.linalg.svd(A, full_matrices=f == 'fullsvd')
        outs = [U, s.reshape(-1, 1), Vt]
    elif f == 'qrd':
        outs = list(np.linalg.qr(A))
    elif f == 'lud':
        from scipy.linalg import lu
        P, L, U = lu(A)
        outs = [L, U, (np.argmax(P, axis=0) + 1.0).reshape(-1, 1)]
    else:
        raise StataError(f'mata: function {f}() not supported', 3499)
    for a, v in zip(args[1:], outs):
        mt.assign(a[1] if a[0] == 'assign' else a, v)
    return None


def _s(v):
    return np.array([[float(v)]])


def _order(A, cols):
    ks = []
    for c in reversed([int(x) for x in np.ravel(cols)]):
        a = A[:, abs(c) - 1]
        if A.dtype == object:
            _, a = np.unique(a.astype(str), return_inverse=True)
        ks.append(-a if c < 0 else a)
    return np.lexsort(ks)


def builtin(mt, f, ev, args):
    from .progs import _a2, _num
    ip = mt.ip
    A = _a2(ev[0]) if ev and not isinstance(ev[0], (str, tuple)) else None
    B = _a2(ev[1]) if len(ev) > 1 and not isinstance(ev[1], (str, tuple)) else None
    if f in ('stata',):
        ip.dispatch(ip.expand(ev[0]))
        return None
    if f in ('_error', 'error'):
        raise StataError(ev[-1] if isinstance(ev[-1], str) else 'mata: error', int(_num(ev[0])) if A is not None else 3498)
    if f in ('printf', 'display', 'errprintf'):
        if f == 'display':
            for r in (_a2(ev[0]) if not isinstance(ev[0], str) else [[ev[0]]]):
                ip.txt(''.join(str(x) for x in r) + '\n')
            return None
        t = ev[0].replace('\\n', '\n')
        rest = list(ev[1:])
        out = ''
        for piece in re.split(r'(%[-0]*\d*(?:\.\d+)?[a-z]c?)', t):
            if re.match(r'^%[-0]*\d*(\.\d+)?[a-z]c?$', piece) and rest:
                v = rest.pop(0)
                out += fmt_num(v if isinstance(v, str) else _num(v), piece)
            else:
                out += piece
        ip.txt(re.sub(r'\{[a-z]+(:([^}]*))?\}', lambda m: m.group(2) or '', out))
        return None
    if f in ('st_store', 'st_sstore'):
        d = ip.data
        rows, val = ev[0], ev[-1]
        vs = [d.vars[int(x) - 1] if not isinstance(x, str) else d.resolve(x) for x in (ev[1].split() if isinstance(ev[1], str) else np.ravel(ev[1]))]
        r = np.ravel(_a2(rows))
        idx = np.arange(d.n) if (r.size == 1 and np.isnan(r[0])) else r.astype(int) - 1
        if len(ev) > 3:
            sel = d.resolve(ev[2]) if isinstance(ev[2], str) else d.vars[int(_num(ev[2])) - 1]
            idx = np.flatnonzero(d.cols[sel] != 0)
        V = np.broadcast_to(_a2(val), (len(idx), len(vs)))
        for j, v in enumerate(vs):
            c = d.cols[v].copy()
            c[idx] = V[:, j]
            d.set_col(v, c)
        return None
    if f == 'st_addvar':
        d = ip.data
        out = []
        for nm in (ev[1].split() if isinstance(ev[1], str) else np.ravel(ev[1])):
            t = ev[0] if isinstance(ev[0], str) else 'float'
            d.add_var(str(nm), np.array([''] * d.n, dtype=object) if t.startswith('str') else np.full(d.n, np.nan), t)
            out.append(float(len(d.vars)))
        return np.array([out])
    if f == 'st_varindex':
        d = ip.data
        return np.array([[float(d.vars.index(d.resolve(x)) + 1) for x in (ev[0].split() if isinstance(ev[0], str) else np.ravel(ev[0]))]])
    if f == 'st_varname':
        return np.array([[ip.data.vars[int(x) - 1] for x in A.ravel()]], dtype=object)
    if f == 'st_sdata':
        d = ip.data
        M = np.column_stack([d.cols[v] for v in d.expand_varlist(ev[1].split() if isinstance(ev[1], str) else [str(x) for x in np.ravel(ev[1])])])
        r = np.ravel(_a2(ev[0]))
        return M if (r.size == 1 and np.isnan(r[0])) else M[r.astype(int) - 1]
    if f == 'tokens':
        w = ev[0].split() if isinstance(ev[0], str) else str(ev[0].flat[0]).split()
        return np.array([w], dtype=object) if w else np.zeros((1, 0), dtype=object)
    if f in ('strofreal', 'strtoreal', 'strlen', 'strupper', 'strlower', 'strtrim', 'substr', 'subinstr', 'strpos', 'invtokens', 'abbrev', 'strmatch', 'regexm', 'word', 'ustrlen', 'stritrim'):
        if f == 'invtokens':
            return ' '.join(str(x) for x in np.ravel(ev[0])) if not isinstance(ev[0], str) else ev[0]
        X = _a2(ev[0])
        if f == 'strofreal':
            return np.array([[fmt_num(x, ev[1]).strip() if len(ev) > 1 else num_to_macro(x) for x in r] for r in X], dtype=object)
        if f == 'strtoreal':
            from .expr import _real
            return np.array([[_real(str(x)) for x in r] for r in X])
        rest = [v if isinstance(v, str) else _num(v) for v in ev[1:]]
        if f == 'subinstr' and len(rest) < 3:
            rest = rest + [np.nan]
        r = [[FUNCS[f](None if f != 'regexm' else type('C', (), {'data': None})(), [str(x)] + rest) for x in row] for row in X]
        if X.size == 1 and isinstance(r[0][0], str):
            return r[0][0]
        return np.array(r, dtype=object if isinstance(r[0][0], str) else float)
    if f == 'sort':
        return A[_order(A, ev[1])]
    if f == 'order':
        return (_order(A, ev[1]) + 1.0).reshape(-1, 1)
    if f == 'uniqrows':
        if A.dtype == object:
            return np.array(sorted(set(map(tuple, A.tolist()))), dtype=object)
        return np.unique(A, axis=0)
    if f == 'jumble':
        return A[ip.rng.permutation(len(A))]
    if f in ('select', 'selectindex'):
        if f == 'selectindex':
            i = np.flatnonzero(A.ravel() != 0) + 1.0
            return i.reshape(1, -1) if A.shape[0] == 1 and A.shape[1] > 1 else i.reshape(-1, 1)
        k = B.ravel() != 0
        return A[k] if B.shape[1] == 1 and B.shape[0] == A.shape[0] else A[:, k]
    if f in ('runiform', 'rnormal', 'uniform', 'rchi2', 'rbinomial', 'rpoisson', 'rgamma', 'rbeta', 'rt', 'runiformint'):
        r, c = int(_num(ev[0])), int(_num(ev[1]))
        return ip.rand('runiform' if f == 'uniform' else f, [_num(v) for v in ev[2:]], r * c).reshape(r, c)
    if f in ('rseed', 'uniformseed'):
        ip.dispatch(f'set seed {int(_num(ev[0]))}')
        return None
    agg = {'quadsum': np.nansum, 'colmax': lambda a: np.nanmax(a, 0, keepdims=True), 'colmin': lambda a: np.nanmin(a, 0, keepdims=True),
           'rowmax': lambda a: np.nanmax(a, 1, keepdims=True), 'rowmin': lambda a: np.nanmin(a, 1, keepdims=True),
           'quadcolsum': lambda a: np.nansum(a, 0, keepdims=True), 'quadrowsum': lambda a: np.nansum(a, 1, keepdims=True),
           'rank': np.linalg.matrix_rank, 'cond': np.linalg.cond, 'norm': np.linalg.norm,
           'rownonmissing': lambda a: (~np.isnan(a)).sum(1, keepdims=True), 'colnonmissing': lambda a: (~np.isnan(a)).sum(0, keepdims=True),
           'rowmissing': lambda a: np.isnan(a).sum(1, keepdims=True), 'colmissing': lambda a: np.isnan(a).sum(0, keepdims=True),
           'nonmissing': lambda a: (~np.isnan(a)).sum(), 'issymmetric': lambda a: a.shape[0] == a.shape[1] and bool(np.all(a == a.T)),
           'hasmissing': lambda a: bool(np.isnan(a).any()), 'allof': None, 'colscalefactors': None}
    if f == 'anyof':
        return _s(np.any(A == B) if not isinstance(ev[1], str) else np.any(_a2(ev[0]) == ev[1]))
    if f == 'allof':
        return _s(np.all(A == B))
    if agg.get(f):
        r = agg[f](A)
        return r.astype(float) if isinstance(r, np.ndarray) else _s(r)
    if f == 'nonposdefinite':
        return _s(0)
    if f in ('variance', 'quadvariance', 'correlation', 'meanvariance'):
        w = B.ravel() if B is not None and B.size > 1 else None
        V = np.atleast_2d(np.cov(A.T, aweights=w) if f != 'correlation' else np.corrcoef(A.T))
        return V if f != 'meanvariance' else np.vstack([A.mean(0), V])
    if f in ('cross', 'quadcross'):
        if len(ev) == 2:
            return A.T @ B
        if len(ev) == 3:
            w = _a2(ev[1])
            return A.T @ (_a2(ev[2]) * (w if w.shape[1] == 1 else w.T))
        X, xc, w, Z, zc = [_a2(v) for v in (ev + [np.zeros((1, 1))])[:5]]
        if _num(xc):
            X = np.column_stack([X, np.ones(len(X))])
        if _num(zc):
            Z = np.column_stack([Z, np.ones(len(Z))])
        return X.T @ (Z * w)
    if f in ('crossdev', 'quadcrossdev'):
        w = _a2(ev[2]) if len(ev) == 5 else 1
        Z, zm = _a2(ev[-2]), _a2(ev[-1])
        return (A - B).T @ ((Z - zm) * w)
    if f in ('qrsolve', 'lusolve', 'cholsolve', 'svsolve', 'solvelower', 'solveupper'):
        return np.linalg.lstsq(A, B, rcond=None)[0]
    if f == 'makesymmetric':
        return np.tril(A) + np.tril(A, -1).T
    if f in ('lowertriangle', 'uppertriangle'):
        return np.tril(A) if f[0] == 'l' else np.triu(A)
    if f == 'vec':
        return A.reshape(-1, 1, order='F')
    if f == 'vech':
        return np.concatenate([A[j:, j] for j in range(A.shape[1])]).reshape(-1, 1)
    if f == 'invvech':
        n = int((np.sqrt(8 * A.size + 1) - 1) / 2)
        M = np.zeros((n, n))
        k = 0
        for j in range(n):
            M[j:, j] = A.ravel()[k:k + n - j]
            M[j, j:] = M[j:, j]
            k += n - j
        return M
    if f in ('rowshape', 'colshape'):
        n = int(_num(ev[1]))
        return A.reshape((n, -1) if f == 'rowshape' else (-1, n))
    if f in ('runningsum', 'quadrunningsum'):
        return np.cumsum(np.nan_to_num(A)).reshape(A.shape)
    if f == 'range':
        a, b, s = (_num(v) for v in ev[:3])
        return np.arange(a, b + s * 1e-9, abs(s) if b >= a else -abs(s)).reshape(-1, 1)
    if f in ('symeigenvalues', 'eigenvalues'):
        w = np.linalg.eigvalsh((A + A.T) / 2)[::-1] if f[0] == 's' else np.sort(np.linalg.eigvals(A).real)[::-1]
        return w.reshape(1, -1)
    if f == 'svdsv':
        return np.linalg.svd(A, compute_uv=False).reshape(-1, 1)
    if f in ('matpowersym', 'matexpsym'):
        w, U = np.linalg.eigh(A)
        return U @ np.diag(w ** _num(ev[1]) if f == 'matpowersym' else np.exp(w)) @ U.T
    if f in ('minindex', 'maxindex'):
        v = A.ravel()
        k = int(_num(ev[1]))
        o = np.argsort(v if f == 'minindex' else -v, kind='stable')
        lev = np.unique(v[o])[:k] if f == 'minindex' else np.unique(v)[::-1][:k]
        ii = [i for i in o if v[i] in lev]
        for a, val in zip(args[2:], [np.array(ii, float).reshape(-1, 1) + 1,
                                     np.array([[1 + sum(v[i] in lev[:j] for i in ii), sum(v[i] == lev[j] for i in ii)] for j in range(len(lev))], float)]):
            mt.assign(a, val)
        return None
    if f == 'panelsetup':
        c = int(_num(ev[1])) - 1
        x = A[:, c]
        st = np.flatnonzero(np.r_[True, x[1:] != x[:-1]])
        return np.column_stack([st + 1.0, np.r_[st[1:], len(x)]]).astype(float)
    if f == 'panelsubmatrix':
        info = _a2(ev[2])[int(_num(ev[1])) - 1]
        return A[int(info[0]) - 1:int(info[1])]
    if f == 'panelsum':
        info = _a2(ev[-1])
        return np.array([A[int(a) - 1:int(b)].sum(0) for a, b in info])
    if f in ('eltype', 'orgtype', 'isreal', 'isstring', 'isfleeting', 'isscalar', 'isvector', 'cols', 'rows', 'length'):
        X = _a2(ev[0])
        return {'eltype': 'string' if X.dtype == object else 'real', 'isreal': _s(X.dtype != object), 'isstring': _s(X.dtype == object),
                'isscalar': _s(X.size == 1), 'isvector': _s(1 in X.shape), 'cols': _s(X.shape[1]), 'rows': _s(X.shape[0]),
                'length': _s(X.size), 'orgtype': 'scalar' if X.size == 1 else 'matrix', 'isfleeting': _s(0)}[f]
    if f == 'args':
        return _s(sum(1 for _ in mt.vars))
    if f in ('timer_clear', 'timer_on', 'timer_off', 'timer', 'displayflush', 'swap', 'setbreakintr'):
        if f == 'swap':
            mt.assign(args[0], ev[1])
            mt.assign(args[1], ev[0])
        return None
    if f == 'asarray_create':
        return ('arr', {})
    if f == 'asarray' and isinstance(ev[0], tuple):
        k = ev[1] if isinstance(ev[1], str) else tuple(np.ravel(ev[1]))
        if len(ev) > 2:
            ev[0][1][k] = ev[2]
            return None
        return ev[0][1].get(k, np.zeros((0, 0)))
    # optimize(): a small version of the evaluator interface
    if f == 'optimize_init':
        return ('opt', {'which': 'max', 'args': [], 'type': 'd0'})
    if f.startswith('optimize') and isinstance(ev[0], tuple):
        return _optimize(mt, f, ev)
    if f == 'polyroots':
        return np.roots(A.ravel()[::-1]).real.reshape(1, -1)
    if f in ('mod', 'min', 'max', 'normal', 'normalden', 'invnormal') or f in FUNCS:
        class _C:
            data, by, N = None, None, None
        _C.ip = ip
        xs = [v if isinstance(v, str) else _a2(v) for v in ev]
        sh = np.broadcast_shapes(*[x.shape for x in xs if not isinstance(x, str)]) if any(not isinstance(x, str) for x in xs) else (1, 1)
        fl = [x if isinstance(x, str) else np.broadcast_to(x, sh).ravel().astype(float) for x in xs]
        r = FUNCS[f](_C(), fl)
        return np.asarray(r).reshape(sh) if not isinstance(r, (str, float)) else (r if isinstance(r, str) else _s(r))
    raise StataError(f'mata: function {f}() not supported in EconStat', 3499)


def _optimize(mt, f, ev):
    from scipy.optimize import minimize
    from .progs import _a2, _num
    S = ev[0][1]
    v = ev[1] if len(ev) > 1 else None
    if f == 'optimize_init_evaluator':
        S['f'] = v
    elif f == 'optimize_init_params':
        S['p0'] = _a2(v)
    elif f == 'optimize_init_which':
        S['which'] = v
    elif f == 'optimize_init_argument':
        S['args'].append(ev[2])
    elif f == 'optimize_init_evaluatortype':
        S['type'] = v
    elif f in ('optimize',):
        fn = S['f']
        names, body = mt.funcs[fn[1]]
        sg = -1 if S['which'].startswith('max') else 1

        def val(p):
            outer = mt.vars
            vals = [np.zeros((1, 1)), p.reshape(1, -1)] + S['args'] + [np.zeros((1, 1))] * 3
            mt.vars = dict(zip(names, vals))
            try:
                for s in body:
                    mt.exec(s)
                return float(np.sum(mt.vars[names[2 + len(S['args'])]]))
            except MataReturn:
                return float(np.sum(mt.vars[names[2 + len(S['args'])]]))
            finally:
                mt.vars = outer
        p0 = S['p0'].ravel()

        def obj(p):
            r = sg * val(p)
            return r if np.isfinite(r) else 1e300
        r = minimize(obj, p0, method='BFGS', options={'gtol': 1e-7, 'maxiter': 2000})
        r2 = minimize(obj, r.x, method='Nelder-Mead', options={'xatol': 1e-9, 'fatol': 1e-12, 'maxiter': 4000 * len(p0)})
        S['p'] = r2.x if r2.fun < r.fun else r.x
        S['v'] = sg * min(r.fun, r2.fun)
        S['obj'] = obj
        return S['p'].reshape(1, -1)
    elif f == 'optimize_result_value':
        return _s(S['v'])
    elif f == 'optimize_result_params':
        return S['p'].reshape(1, -1)
    elif f.startswith('optimize_result_V'):
        from .mlcore import num_hess
        return np.linalg.pinv(num_hess(S['obj'], S['p']))
    elif not f.startswith('optimize_init'):
        raise StataError(f'mata: {f}() not supported', 3499)
    return None


_ = (sps, spc, Matrix)
