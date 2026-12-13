
# ===================================================================== mlrt_more (2.5)
# Functions and fixes found by the Octave conformance corpus (cases c15-c21).

def _more_vec(x):
    return np.asarray(_arr(x), dtype=float).reshape(-1, order='F')

def _more_shape_like(v, x):
    """row if x is a row (or scalar), column otherwise"""
    s = _shape(x)
    return _r(v.reshape(1, -1)) if len(s) == 2 and s[0] == 1 else _r(v.reshape(-1, 1))

@bi('hankel')
def _b_hankel(c, r=None, nargout=1):
    c = _more_vec(c); m = c.size
    if r is None:
        r = np.zeros(m)
    else:
        r = _more_vec(r)
    n = r.size
    H = np.zeros((m, n))
    for i in range(m):
        for j in range(n):
            k = i + j
            H[i, j] = c[k] if k < m else r[k - m + 1]
    return _r(H)

@bi('compan')
def _b_compan(p, nargout=1):
    p = _more_vec(p)
    while p.size and p[0] == 0:
        p = p[1:]
    n = p.size
    if n <= 1:
        return np.zeros((0, 0))
    A = np.diag(np.ones(n - 2), -1)
    A[0, :] = -p[1:] / p[0]
    return _r(A)

@bi('invhilb')
def _b_invhilb(n, nargout=1):
    from math import comb
    n = int(_f(n))
    H = np.zeros((n, n))
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            H[i - 1, j - 1] = ((-1) ** (i + j)) * (i + j - 1) * comb(n + i - 1, n - j) * comb(n + j - 1, n - i) * comb(i + j - 2, i - 1) ** 2
    return _r(H)

@bi('pascal')
def _b_pascal(n, k=0, nargout=1):
    from math import comb
    n = int(_f(n)); k = int(_f(k))
    if n == 0:
        return np.zeros((0, 0))
    if k == 0:
        return _r(np.array([[float(comb(i + j, i)) for j in range(n)] for i in range(n)]))
    P = np.array([[((-1.0) ** j) * comb(i, j) if j <= i else 0.0 for j in range(n)] for i in range(n)])
    if k == 2:
        P = np.rot90(P, -1).copy()
        if n % 2 == 0:
            P = -P
    elif k != 1:
        raise MError('Second input must be 0, 1, or 2.')
    return _r(P)

@bi('rosser')
def _b_rosser(nargout=1):
    return _r(np.array([[611, 196, -192, 407, -8, -52, -49, 29], [196, 899, 113, -192, -71, -43, -8, -44],
                        [-192, 113, 899, 196, 61, 49, 8, 52], [407, -192, 196, 611, 8, 44, 59, -23],
                        [-8, -71, 61, 8, 411, -599, 208, 208], [-52, -43, 49, 44, -599, 411, 208, 208],
                        [-49, -8, 8, 59, 208, 208, 99, -911], [29, -44, 52, -23, 208, 208, -911, 99]], dtype=float))

@bi('wilkinson')
def _b_wilkinson(n, nargout=1):
    n = int(_f(n)); m = (n - 1) / 2
    return _r(np.diag(np.abs(np.arange(n) - m)) + np.diag(np.ones(n - 1), 1) + np.diag(np.ones(n - 1), -1))

@bi('realpow')
def _b_realpow(a, b, nargout=1):
    A = np.asarray(_arr(a), dtype=float); B = np.asarray(_arr(b), dtype=float)
    with np.errstate(invalid='ignore'):
        r = np.power(A, B)
    bad = np.isnan(r) & ~np.isnan(A + 0 * B) & ~np.isnan(B + 0 * A)
    if np.any(bad):
        raise MError('Realpow produced complex result.', 'MATLAB:realpow:complexResult')
    return _r(r)

def _more_k(x, k, largest, nargout, dim=None, absval=False):
    A = np.asarray(_arr(x), dtype=float)
    A0 = A
    k = int(_f(k))
    if dim is None:
        dim = 2 if A.shape[0] == 1 else 1
    else:
        dim = int(_f(dim))
    B = A if dim == 1 else A.T
    K = np.abs(B) if absval else B
    keys = np.where(np.isnan(K), np.inf if largest else np.inf, K)
    if largest:
        keys = np.where(np.isnan(K), np.inf, K)   # NaN counts as the largest
    idx = np.argsort(-keys if largest else keys, axis=0, kind='stable')[:k, :]
    vals = np.take_along_axis(B, idx, axis=0)
    if dim != 1:
        vals, idx = vals.T, idx.T
    out = _r(vals)
    if type(x) is MInt:
        out = MInt(vals.astype(x.a.dtype), x.cls)
    return (out, _r(idx + 1.0)) if nargout > 1 else out

def _more_kargs(a):
    a = list(a); dim = None; absval = False
    if a and type(a[0]) is not str:
        dim = a.pop(0)
    for i in range(0, len(a) - 1, 2):
        if _s(a[i]).lower() == 'comparisonmethod':
            m = _s(a[i + 1]).lower()
            if m not in ('auto', 'real', 'abs'):
                raise MError("ComparisonMethod must be 'auto', 'real' or 'abs'.")
            absval = m == 'abs'
    return dim, absval

@bi('maxk')
def _b_maxk(x, k, *a, nargout=1):
    dim, ab = _more_kargs(a)
    return _more_k(x, k, True, nargout, dim, ab)

@bi('mink')
def _b_mink(x, k, *a, nargout=1):
    dim, ab = _more_kargs(a)
    return _more_k(x, k, False, nargout, dim, ab)

_factor_more0 = _BI.get('factor')
def _more_isprime(n):
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    d, r = n - 1, 0
    while d % 2 == 0: d //= 2; r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1: break
        else:
            return False
    return True

def _more_rho(n):
    import math, random
    if n % 2 == 0: return 2
    rnd = random.Random(n)
    while True:
        x = y = rnd.randrange(2, n); c = rnd.randrange(1, n); d = 1
        while d == 1:
            x = (x * x + c) % n; y = (y * y + c) % n; y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
        if d != n: return d

def _more_factors(n):
    out = []
    for p in (2, 3, 5, 7, 11, 13):
        while n % p == 0: out.append(p); n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if _more_isprime(m): out.append(m)
        else:
            d = _more_rho(m); stack += [d, m // d]
    return sorted(out)

@bi('factor')
def _b_factor(n, *a, nargout=1):
    if type(n) is MSym or a:
        return _factor_more0(n, *a, nargout=nargout)
    if type(n) is str or _numel(n) != 1:
        raise MError('Input N must be a real nonnegative integer scalar.', 'MATLAB:factor:InputNotPosInt')
    if type(n) is MInt:
        v = int(n.a.reshape(-1)[0]); cls = n.cls
    else:
        x = _f(n); cls = None
        if not np.isfinite(x) or x != np.floor(x) or x < 0:
            raise MError('Input N must be a real nonnegative integer scalar.', 'MATLAB:factor:InputNotPosInt')
        if x > 2.0 ** 53:
            raise MError('Maximum value of N is flintmax.', 'MATLAB:factor:InputOutOfRange')
        v = int(x)
    if v < 0:
        raise MError('Input N must be a real nonnegative integer scalar.', 'MATLAB:factor:InputNotPosInt')
    f = [v] if v < 4 else _more_factors(v)
    mk = (lambda L: MInt(np.array([L], dtype=n.a.dtype), cls)) if cls and cls != 'single' else (lambda L: _r(np.array([L], dtype=float)))
    if nargout >= 2:
        u = sorted(set(f))
        return mk(u), _r(np.array([[float(f.count(p)) for p in u]]))
    return mk(f)

_optset_more0 = _BI['optimset']
@bi('optimget')
def _b_optimget(o, name, default=None, *a, nargout=1):
    if type(o) is not MStruct:
        raise MError('First input must be an options structure.')
    nm = _s(name).lower()
    for k, v in o.f.items():
        if k.lower() == nm:
            if _numel(v) == 0 and default is not None:
                return default
            return v
    return default if default is not None else np.zeros((0, 0))

_fld_more0 = _fld
def _fld(S, name):
    if type(S) is MMap and _s(name) == 'Count':
        return MInt(np.array([[len(S.d)]], dtype=np.uint64), 'uint64')
    return _fld_more0(S, name)


def _more_cls(C, a, b):
    """result class of a set operation: char if both are char, else the integer class, else logical"""
    if type(a) is str and (type(b) is str or _numel(b) == 0):
        v = np.asarray(C, dtype=float).reshape(-1)
        return ''.join(chr(int(x)) for x in v)
    for x in (a, b):
        if type(x) is MInt:
            return MInt(np.asarray(C, dtype=float).astype(x.a.dtype), x.cls)
    if _islog(a) and _islog(b):
        return _r(np.asarray(C, dtype=float).astype(bool))
    return C

def _islog(x):
    return type(x) is bool or (type(x) is np.ndarray and x.dtype == bool) or (type(x) is np.bool_)

def _more_setop(kind, a, b, opts, nargout):
    stable = any(type(v) is str and v.lower() == 'stable' for v in opts)
    rows = any(type(v) is str and v.lower() == 'rows' for v in opts)
    iscell = type(a) is MCell or type(b) is MCell
    def items(x):
        if iscell:
            return [_s(v) for v in x.a.ravel(order='F')] if type(x) is MCell else [_s(x)]
        if rows:
            return [tuple(r) for r in _na(x).tolist()]
        return _flat(x).tolist()
    A, B = items(a), items(b)
    def firsts(L):
        d = {}
        for i, v in enumerate(L):
            if v not in d: d[v] = i
        return d
    fa, fb = firsts(A), firsts(B)
    if kind == 'diff':
        pairs = [(v, 'a', fa[v]) for v in fa if v not in fb]
    elif kind == 'inter':
        pairs = [(v, 'a', fa[v]) for v in fa if v in fb]
    elif kind == 'xor':
        pairs = [(v, 'a', fa[v]) for v in fa if v not in fb] + [(v, 'b', fb[v]) for v in fb if v not in fa]
    else:
        pairs = [(v, 'a', fa[v]) for v in fa] + [(v, 'b', fb[v]) for v in fb if v not in fa]
    if stable:
        if kind == 'inter':
            pairs.sort(key=lambda t: t[2])
    elif iscell:
        pairs.sort(key=lambda t: t[0])
    else:
        nan = lambda v: (isinstance(v, float) and v != v) or (isinstance(v, tuple) and any(isinstance(x, float) and x != x for x in v))
        pairs.sort(key=lambda t: (1, 0) if nan(t[0]) else (0, t[0]))
    vals = [t[0] for t in pairs]
    sa, sb = _shape(a), _shape(b)
    isrow = lambda s: len(s) == 2 and s[0] == 1
    if kind == 'diff':
        row = isrow(sa) or (_numel(a) == 0 and isrow(sb))
    else:
        row = (isrow(sa) or _numel(a) <= 1) and (isrow(sb) or _numel(b) <= 1) and not (_numel(a) <= 1 and _numel(b) <= 1 and not (isrow(sa) and isrow(sb)))
    if iscell:
        C = _tocell_row(vals) if vals or not (_numel(a) == 0 and _numel(b) == 0) else MCell(np.empty((0, 0), dtype=object))
        if not row and C.a.size:
            C = MCell(C.a.reshape(-1, 1)) if C.a.size else MCell(np.empty((0, 1), dtype=object))
    elif rows:
        ncol = _na(a).shape[1]
        C = _r(np.array(vals, dtype=float).reshape(-1, ncol)) if vals else np.zeros((0, ncol))
    else:
        v = np.array(vals, dtype=float)
        if v.size == 0 and _numel(a) == 0 and _numel(b) == 0:
            C = np.zeros((0, 0))
        else:
            C = _r(v.reshape(1, -1) if row else v.reshape(-1, 1))
        C = _more_cls(C, a, b)
    if nargout <= 1:
        return C
    if kind == 'inter':
        ia = [fa[v] + 1.0 for v in vals]; ib = [fb[v] + 1.0 for v in vals]
    else:
        ia = [t[2] + 1.0 for t in pairs if t[1] == 'a']; ib = [t[2] + 1.0 for t in pairs if t[1] == 'b']
    col = lambda L: _r(np.array(L, dtype=float).reshape(-1, 1)) if L else np.zeros((0, 1))
    out = (C, col(ia), col(ib))
    return out[:max(nargout, 1)]

@bi('setdiff')
def _b_setdiff2(a, b, *o, nargout=1): return _more_setop('diff', a, b, o, nargout)
@bi('intersect')
def _b_intersect2(a, b, *o, nargout=1): return _more_setop('inter', a, b, o, nargout)
@bi('union')
def _b_union2(a, b, *o, nargout=1): return _more_setop('union', a, b, o, nargout)
@bi('setxor')
def _b_setxor2(a, b, *o, nargout=1): return _more_setop('xor', a, b, o, nargout)

_ismember_more0 = _BI['ismember']
@bi('ismember')
def _b_ismember2(a, s, *o, nargout=1):
    if any(type(v) is str and v.lower() == 'rows' for v in o):
        A = [tuple(r) for r in _na(a).tolist()]; S = [tuple(r) for r in _na(s).tolist()]
        f = {}
        for i, v in enumerate(S):
            f.setdefault(v, i + 1.0)
        tf = _r(np.array([[v in f] for v in A], dtype=bool).reshape(-1, 1))
        loc = _r(np.array([f.get(v, 0.0) for v in A]).reshape(-1, 1))
        return (tf, loc) if nargout >= 2 else tf
    return _ismember_more0(a, s, nargout=nargout)

@bi('isstrprop')
def _b_isstrprop(s, kind, *o, nargout=1):
    import unicodedata
    k = _s(kind).lower()
    tests = {'alpha': str.isalpha, 'digit': str.isdigit, 'alphanum': str.isalnum, 'wspace': str.isspace,
             'upper': str.isupper, 'lower': str.islower, 'punct': lambda c: unicodedata.category(c).startswith('P') or unicodedata.category(c).startswith('S'),
             'cntrl': lambda c: unicodedata.category(c) == 'Cc', 'xdigit': lambda c: c in '0123456789abcdefABCDEF',
             'graphic': lambda c: c.isprintable() and not c.isspace(), 'print': str.isprintable, 'ascii': lambda c: ord(c) < 128}
    if k not in tests:
        raise MError("Unrecognized category '%s'." % k)
    t = tests[k]
    def one(x):
        x = _s(x)
        return _r(np.array([[t(c) for c in x]], dtype=bool).reshape(1, len(x)))
    if type(s) is MCell:
        out = np.empty(s.a.shape, dtype=object)
        for i, v in np.ndenumerate(s.a): out[i] = one(v)
        return MCell(out)
    return one(s)


@bi('validatestring')
def _b_validatestring(s, opts, *a, nargout=1):
    x = _s(s).lower()
    L = [_s(v) for v in opts.a.ravel(order='F')] if type(opts) is MCell else [_s(opts)]
    hits = [v for v in L if v.lower().startswith(x)] if x else []
    exact = [v for v in hits if v.lower() == x]
    if exact:
        return exact[0]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        short = min(hits, key=len)
        if all(h.lower().startswith(short.lower()) for h in hits):
            return short
        raise MError("Expected input to match one of these values:\n\n'%s'\n\nThe input, '%s', matches more than one valid value." % ("', '".join(L), _s(s)), 'MATLAB:validatestring:ambiguousStringChoice')
    raise MError("Expected input to match one of these values:\n\n'%s'\n\nThe input, '%s', did not match any of the valid values." % ("', '".join(L), _s(s)), 'MATLAB:validatestring:unrecognizedStringChoice')


# MATLAB error identifiers for runtime errors raised without one, so that
# catch blocks that test err.identifier work as in MATLAB.
_ERR_IDS = [
    (r'^Index exceeds|^Index in position \d+ exceeds|^Array indices must be positive integers|^Subscript indices must', 'MATLAB:badsubscript'),
    (r'^Unrecognized function or variable|^Undefined function', 'MATLAB:UndefinedFunction'),
    (r'^Incorrect dimensions for matrix multiplication|^Inner matrix dimensions must agree', 'MATLAB:innerdim'),
    (r'^Arrays have incompatible sizes', 'MATLAB:sizeDimensionsMustMatch'),
    (r'^Matrix dimensions must agree', 'MATLAB:dimagree'),
    (r'^Unrecognized field name|^Reference to non-existent field', 'MATLAB:nonExistentField'),
    (r'^Too many input arguments', 'MATLAB:TooManyInputs'),
    (r'^Not enough input arguments', 'MATLAB:minrhs'),
    (r'^Too many output arguments', 'MATLAB:TooManyOutputs'),
    (r'^Dimensions of arrays being concatenated are not consistent', 'MATLAB:catenate:dimensionMismatch'),
    (r'^Brace indexing is not supported', 'MATLAB:cellRefFromNonCell'),
    (r'^Unable to perform assignment because the (left and right sides|size of the left side)', 'MATLAB:subsassignnumelmismatch'),
    (r'^Matrix is singular', 'MATLAB:singularMatrix'),
]
_errmsg_more0 = _errmsg
def _errmsg(ex):
    msg, ident = _errmsg_more0(ex)
    if not ident and isinstance(ex, MError) and not getattr(ex, '_user', False):
        for pat, i in _ERR_IDS:
            if re.search(pat, msg):
                ident = i
                break
    return msg, ident


def _more_userwrap(name):
    base = _BI.get(name)
    if base is None:
        return
    def w(*a, nargout=1):
        try:
            return base(*a, nargout=nargout)
        except MError as e:
            e._user = True
            raise
    _BI[name] = w
for _nm in ('error', 'rethrow', 'throw', 'throwAsCaller', 'assert'):
    _more_userwrap(_nm)

# ------------------------------------------------------------------ Dynare macro processor
# @#define, @#for/@#endfor, @#if/@#ifdef/@#ifndef/@#elseif/@#else/@#endif, @#include,
# @#includepath, @#echo, @#error, @{expr} substitution; command-line -DNAME=value.
_DYN_DEFS = {}

class _MacroErr(Exception):
    pass

def _mac_strip_comment(s):
    out, q = [], False
    i = 0
    while i < len(s):
        c = s[i]
        if c == '"':
            q = not q
        if not q and s.startswith('//', i):
            break
        if not q and s.startswith('/*', i):
            j = s.find('*/', i + 2)
            i = len(s) if j < 0 else j + 2
            continue
        out.append(c); i += 1
    return ''.join(out).strip()

def _mac_tokens(e):
    toks, i = [], 0
    while i < len(e):
        c = e[i]
        if c.isspace():
            i += 1; continue
        if c == '"':
            j = e.index('"', i + 1)
            toks.append(('s', e[i + 1:j])); i = j + 1; continue
        m = re.match(r'\d+(\.\d*)?([eE][+-]?\d+)?|\.\d+', e[i:])
        if m:
            toks.append(('n', m.group(0))); i += len(m.group(0)); continue
        m = re.match(r'[A-Za-z_]\w*', e[i:])
        if m:
            toks.append(('i', m.group(0))); i += len(m.group(0)); continue
        for op in ('==', '!=', '<=', '>=', '&&', '||'):
            if e.startswith(op, i):
                toks.append(('o', op)); i += 2; break
        else:
            toks.append(('o', c)); i += 1
    return toks

def _mac_py(e):
    """translate a macro expression to Python source"""
    toks = _mac_tokens(e)
    # split on top-level ':' to make ranges
    depth, parts, cur = 0, [], []
    for t in toks:
        if t[0] == 'o' and t[1] in '([':
            depth += 1
        elif t[0] == 'o' and t[1] in ')]':
            depth -= 1
        if t == ('o', ':') and depth == 0:
            parts.append(cur); cur = []
        else:
            cur.append(t)
    parts.append(cur)
    def tr(ts):
        out = []
        for k, (kind, v) in enumerate(ts):
            if kind == 's':
                out.append(repr(v))
            elif kind == 'n':
                out.append(v)
            elif kind == 'i':
                if v in ('true', 'false'):
                    out.append('True' if v == 'true' else 'False')
                elif v in ('in', 'and', 'or', 'not'):
                    out.append(' %s ' % v)
                else:
                    out.append('_m_%s' % v)
            else:
                out.append({'&&': ' and ', '||': ' or ', '!': ' not ', '^': '**', '!=': '!='}.get(v, v))
        return ''.join(out)
    if len(parts) == 2:
        return '_m__rng(%s, %s)' % (tr(parts[0]), tr(parts[1]))
    if len(parts) == 3:
        return '_m__rng(%s, %s, %s)' % (tr(parts[0]), tr(parts[2]), tr(parts[1]))
    return tr(parts[0])

class _ML(list):
    """macro array: 1-based indexing, inclusive slices a:b, index arrays"""
    def __getitem__(self, k):
        if isinstance(k, slice):
            return _ML(list.__getitem__(self, slice((k.start or 1) - 1, k.stop)))
        if isinstance(k, list):
            return _ML([self[i] for i in k])
        k = int(k)
        if k < 1 or k > len(self):
            raise IndexError('index %d out of range 1..%d' % (k, len(self)))
        return list.__getitem__(self, k - 1)
    def __add__(self, o):
        return _ML(list(self) + list(o))

def _mac_wrap(v):
    if isinstance(v, (list, tuple, range)) and not isinstance(v, _ML):
        return _ML(_mac_wrap(x) for x in v) if not isinstance(v, tuple) else tuple(_mac_wrap(x) for x in v)
    return v

def _mac_num(x):
    return float(x) if not isinstance(x, (bool, str, list)) else x

def _mac_rng(a, b, step=1):
    out, v = _ML(), a
    if step == 0:
        return out
    while (v <= b + 1e-12) if step > 0 else (v >= b - 1e-12):
        out.append(int(v) if float(v).is_integer() else v); v += step
    return out

def _mac_eval(e, env):
    g = {'__builtins__': {}, '_m__rng': _mac_rng,
         '_m_length': lambda x: len(x), '_m_isempty': lambda x: len(x) == 0,
         '_m_floor': lambda x: int(np.floor(x)), '_m_ceil': lambda x: int(np.ceil(x)),
         '_m_round': lambda x: int(np.round(x)), '_m_abs': abs, '_m_mod': lambda a, b: a % b,
         '_m_max': max, '_m_min': min, '_m_sum': sum, '_m_sqrt': lambda x: x ** 0.5,
         '_m_exp': np.exp, '_m_log': np.log, '_m_defined': None}
    for k, v in env.items():
        g['_m_' + k] = _mac_wrap(v)
    src = _mac_py(e)
    src = re.sub(r'_m_defined\s*\(\s*_m_(\w+)\s*\)', lambda m: repr(m.group(1) in env), src)
    try:
        v = eval(src, g)
    except NameError as ex:
        nm = re.search(r"'_m_(\w+)'", str(ex))
        raise _MacroErr("unknown macro variable '%s'" % (nm.group(1) if nm else str(ex)))
    except Exception as ex:
        raise _MacroErr("cannot evaluate '%s' (%s)" % (e.strip(), ex))
    if isinstance(v, (range, tuple)) and not isinstance(v, tuple):
        v = list(v)
    if ('&&' in e or '||' in e) and not isinstance(v, bool):
        v = bool(v)
    return _mac_wrap(v)

def _mac_str(v):
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return str(int(v)) if float(v).is_integer() and abs(v) < 1e15 else repr(float(v))
    if isinstance(v, list):
        return '[' + ', '.join(('"%s"' % x) if isinstance(x, str) else _mac_str(x) for x in v) + ']'
    return str(v)

def _mac_subst(line, env):
    out, i = [], 0
    while True:
        j = line.find('@{', i)
        if j < 0:
            out.append(line[i:]); break
        out.append(line[i:j])
        depth, k = 1, j + 2
        while k < len(line) and depth:
            if line[k] == '{': depth += 1
            elif line[k] == '}': depth -= 1
            k += 1
        if depth:
            raise _MacroErr('unclosed @{ ... }')
        out.append(_mac_str(_mac_eval(line[j + 2:k - 1], env)))
        i = k
    return ''.join(out)

def _dyn_macro(src, defines=None, reader=None, depth=0):
    env = dict(defines or {})
    lines = src.split('\n')
    if depth > 20:
        raise _MacroErr('@#include nested too deeply')
    return _mac_run(lines, env, reader or _fs_read_text, depth, [])

def _mac_block(lines, i, opens, closes, mids=()):
    """return the index of the matching close directive and the indexes of mid directives at depth 0"""
    depth, mid = 0, []
    while i < len(lines):
        m = re.match(r'\s*@#\s*(\w+)', lines[i])
        if m:
            d = m.group(1)
            if d in opens:
                depth += 1
            elif d in closes:
                if depth == 0:
                    return i, mid
                depth -= 1
            elif d in mids and depth == 0:
                mid.append(i)
        i += 1
    raise _MacroErr('missing @#%s' % closes[0])

def _mac_run(lines, env, reader, depth, incpath):
    out, i = [], 0
    IFS = ('if', 'ifdef', 'ifndef')
    while i < len(lines):
        ln = lines[i]
        m = re.match(r'\s*@#\s*(\w+)\s*(.*)$', ln)
        if not m:
            out.append(_mac_subst(ln, env) if '@{' in ln else ln)
            i += 1; continue
        d, rest = m.group(1), _mac_strip_comment(m.group(2))
        if d == 'define':
            mm = re.match(r'(\w+)\s*(?:=\s*)?(.*)$', rest)
            if not mm:
                raise _MacroErr('bad @#define: ' + rest)
            env[mm.group(1)] = _mac_eval(mm.group(2), env) if mm.group(2).strip() else True
            out.append(''); i += 1
        elif d in ('include', 'includepath'):
            arg = _mac_eval(rest, env) if not rest.startswith('"') or '@' in rest else rest.strip('"')
            if d == 'includepath':
                incpath.append(str(arg).rstrip('/')); out.append(''); i += 1; continue
            txt = None
            for base in [''] + [p + '/' for p in incpath]:
                try:
                    txt = reader(base + str(arg)); break
                except MError:
                    continue
            if txt is None:
                raise _MacroErr("@#include: cannot find '%s'" % arg)
            out.extend(_mac_run(txt.split('\n'), env, reader, depth + 1, incpath)); i += 1
        elif d == 'for':
            mm = re.match(r'(\(?[\w\s,]+\)?)\s+in\s+(.+)$', rest)
            if not mm:
                raise _MacroErr('bad @#for: ' + rest)
            names = [x.strip() for x in mm.group(1).strip('()').split(',')]
            seq = _mac_eval(mm.group(2), env)
            if not isinstance(seq, list):
                seq = [seq]
            end, _ = _mac_block(lines, i + 1, ('for',), ('endfor',))
            body = lines[i + 1:end]
            for v in seq:
                if len(names) == 1:
                    env[names[0]] = v
                else:
                    for nmv, x in zip(names, v):
                        env[nmv] = x
                out.extend(_mac_run(body, env, reader, depth, incpath))
            i = end + 1
        elif d in IFS:
            end, mids = _mac_block(lines, i + 1, IFS, ('endif',), ('elseif', 'else'))
            bounds = [i] + mids + [end]
            chosen = None
            for b0, b1 in zip(bounds[:-1], bounds[1:]):
                mm = re.match(r'\s*@#\s*(\w+)\s*(.*)$', lines[b0])
                dd, cond = mm.group(1), _mac_strip_comment(mm.group(2))
                if dd == 'else':
                    ok = True
                elif dd == 'ifdef':
                    ok = cond in env
                elif dd == 'ifndef':
                    ok = cond not in env
                else:
                    v = _mac_eval(cond, env)
                    ok = bool(v) if not isinstance(v, list) else len(v) > 0
                if ok:
                    chosen = (b0, b1); break
            if chosen:
                out.extend(_mac_run(lines[chosen[0] + 1:chosen[1]], env, reader, depth, incpath))
            i = end + 1
        elif d == 'echo':
            _out('@#echo: %s\n' % _mac_str(_mac_eval(rest, env))); i += 1
        elif d == 'error':
            raise _MacroErr(_mac_str(_mac_eval(rest, env)))
        elif d == 'echomacrovars':
            _out('Macro variables: ' + ', '.join('%s = %s' % (k, _mac_str(v)) for k, v in env.items()) + '\n'); i += 1
        else:
            raise _MacroErr('unexpected @#%s' % d)
    return out

_dyn_parse_mac0 = _dyn_parse
def _dyn_parse(src, nm, *a, **k):
    if '@#' in src or '@{' in src:
        try:
            src = '\n'.join(_dyn_macro(_dyn_strip(src), _DYN_DEFS))
        except _MacroErr as e:
            _dyn_err('macro processor: %s' % e)
    return _dyn_parse_mac0(src, nm, *a, **k)

_dynare_mac0 = _BI['dynare']
@bi('dynare')
def _b_dynare_mac(name=None, *a, nargout=0):
    _DYN_DEFS.clear()
    rest = []
    for x in a:
        sx = _s(x) if type(x) is str else None
        m = re.match(r'^-D(\w+)(?:=(.*))?$', sx) if sx else None
        if m:
            v = m.group(2)
            try:
                _DYN_DEFS[m.group(1)] = _mac_eval(v, _DYN_DEFS) if v is not None else True
            except _MacroErr:
                _DYN_DEFS[m.group(1)] = v
        else:
            rest.append(x)
    try:
        return _dynare_mac0(name, *rest, nargout=nargout)
    finally:
        _DYN_DEFS.clear()

_INT_KEEP.update(['union', 'intersect', 'setdiff', 'setxor', 'maxk', 'mink', 'factor'])

_init_ns()
