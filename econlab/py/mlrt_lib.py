# -*- coding: utf-8 -*-
# Builtin function library. This file is concatenated after mlrt.py (same namespace).

# ============================================================ constants & creation
@bi('pi')
def _b_pi(*a, nargout=1): return math.pi
@bi('eps')
def _b_eps(*a, nargout=1):
    if a and type(a[0]) is not str:
        x = np.abs(_na(a[0]))
        return _r(np.spacing(x))
    return float(np.finfo(float).eps)
@bi('Inf', 'inf')
def _b_inf(*a, nargout=1):
    if not a: return math.inf
    shp, _ = _sizeargs(a); return np.full(shp, np.inf)
@bi('NaN', 'nan')
def _b_nan(*a, nargout=1):
    if not a: return math.nan
    shp, _ = _sizeargs(a); return _r(np.full(shp, np.nan))
@bi('i', 'j', '1i')
def _b_i(*a, nargout=1): return 1j
@bi('realmax')
def _b_realmax(*a, nargout=1): return float(np.finfo(float).max)
@bi('realmin')
def _b_realmin(*a, nargout=1): return float(np.finfo(float).tiny)
@bi('intmax')
def _b_intmax(*a, nargout=1):
    t = a[0] if a else 'int32'
    return float(np.iinfo(np.dtype(t)).max)
@bi('intmin')
def _b_intmin(*a, nargout=1):
    t = a[0] if a else 'int32'
    return float(np.iinfo(np.dtype(t)).min)
@bi('flintmax')
def _b_flintmax(*a, nargout=1): return 2.0 ** 53
@bi('true')
def _b_true(*a, nargout=1):
    if not a: return True
    shp, _ = _sizeargs(a); return _r(np.ones(shp, dtype=bool))
@bi('false')
def _b_false(*a, nargout=1):
    if not a: return False
    shp, _ = _sizeargs(a); return _r(np.zeros(shp, dtype=bool))
@bi('zeros')
def _b_zeros(*a, nargout=1):
    shp, _ = _sizeargs(a); return _r(np.zeros(shp)) if shp != (1, 1) else 0.0
@bi('ones')
def _b_ones(*a, nargout=1):
    shp, _ = _sizeargs(a); return _r(np.ones(shp)) if shp != (1, 1) else 1.0
@bi('eye')
def _b_eye(*a, nargout=1):
    shp, _ = _sizeargs(a)
    if len(shp) > 2: raise MError('N-dimensional arrays are not supported by eye.')
    return _r(np.eye(shp[0], shp[1]))
@bi('cell')
def _b_cell(*a, nargout=1):
    shp, _ = _sizeargs(a)
    if not a: shp = (0, 0)
    c = np.empty(shp, dtype=object); _fill_obj(c); return MCell(c)
@bi('rand')
def _b_rand(*a, nargout=1):
    shp, opts = _sizeargs(a)
    v = _R.rs.random_sample(int(np.prod(shp))).reshape(shp, order='F')
    return _r(v)
@bi('randn')
def _b_randn(*a, nargout=1):
    shp, opts = _sizeargs(a)
    v = _R.nrm(int(np.prod(shp))).reshape(shp, order='F')
    return _r(v)
@bi('randi')
def _b_randi(lim, *a, nargout=1):
    L = _flat(lim)
    lo, hi = (1, int(L[0])) if L.size == 1 else (int(L[0]), int(L[1]))
    ints = ('int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64', 'single')
    cls = None
    a = list(a)
    for k in range(len(a) - 1):
        if type(a[k]) is str and a[k].lower() == 'like':
            c = _class(a[k + 1])
            cls = c if c in ints else None
            a = a[:k] + a[k + 2:]
            break
    shp, opts = _sizeargs(a)
    if opts and opts[-1] in ints:
        cls = opts[-1]
    v = _R.ints(lo, hi, np.prod(shp)).reshape(shp, order='F')
    if cls is not None and '_to_int' in globals():
        if cls != 'single' and (lo < _INTR[cls][0] or hi > _INTR[cls][1]):
            raise MError('IMAX must be within the range of the output class.')
        return _to_int(v, cls)
    return _r(v)
@bi('randperm')
def _b_randperm(n, k=None, nargout=1):
    p = _R.perm(_i(n)) + 1.0
    if k is not None: p = p[:_i(k)]
    return _r(p.reshape(1, -1))
@bi('rng')
def _b_rng(*a, nargout=1):
    if not a:
        return MStruct({'Type': 'twister', 'Seed': float(_R.s)})
    x = a[0]
    if type(x) is str:
        if x.lower() == 'default': _R.seed(0)
        elif x.lower() == 'shuffle': _R.seed(int(time.time() * 1000) % (2 ** 31))
        return None
    if type(x) is MStruct:
        _R.seed(_i(x.f.get('Seed', 0.0))); return None
    _R.seed(_i(x)); return None
@bi('normrnd')
def _b_normrnd(mu, sig, *a, nargout=1):
    shp, _ = _sizeargs(a) if a else (np.broadcast(_na(mu), _na(sig)).shape, [])
    z = _R.nrm(int(np.prod(shp))).reshape(shp, order='F')
    return _r(_na(mu) + _na(sig) * z)
@bi('unifrnd')
def _b_unifrnd(lo, hi, *a, nargout=1):
    shp, _ = _sizeargs(a) if a else (np.broadcast(_na(lo), _na(hi)).shape, [])
    u = _R.rs.random_sample(int(np.prod(shp))).reshape(shp, order='F')
    return _r(_na(lo) + (_na(hi) - _na(lo)) * u)
@bi('mvnrnd')
def _b_mvnrnd(mu, S, n=None, nargout=1):
    mu = _flat(mu); S = _na(S)
    m = 1 if n is None else _i(n)
    L = np.linalg.cholesky(S)
    z = _R.nrm(m * mu.size).reshape((m, mu.size), order='F')
    return _r(mu.reshape(1, -1) + z @ L.T)

@bi('linspace')
def _b_linspace(a, b, n=100.0, nargout=1):
    n = _i(n)
    return _r(np.linspace(_f(a), _f(b), max(n, 0)).reshape(1, -1)) if n != 1 else _f(b)
@bi('logspace')
def _b_logspace(a, b, n=50.0, nargout=1):
    return _r(np.logspace(_f(a), _f(b), _i(n)).reshape(1, -1))
@bi('colon')
def _b_colon(a, b, c=None, nargout=1):
    return _rng(a, b) if c is None else _rng3(a, b, c)
@bi('meshgrid')
def _b_meshgrid(x, y=None, z=None, nargout=1):
    x = _flat(x); z = x if z is None and nargout > 2 and y is None else z; y = x if y is None else _flat(y)
    if z is not None:
        X, Y, Z = np.meshgrid(x, y, _flat(z))
        return (_r(X), _r(Y), _r(Z))[:max(nargout, 1)] if nargout > 1 else _r(X)
    if nargout > 2: X, Y, Z = np.meshgrid(x, y, _flat(z) if z is not None else x); return _r(X), _r(Y), _r(Z)
    X, Y = np.meshgrid(x, y)
    return (_r(X), _r(Y)) if nargout >= 2 else _r(X)
@bi('ndgrid')
def _b_ndgrid(*a, nargout=1):
    vs = [_flat(v) for v in a]
    if len(vs) == 1: vs = vs * max(nargout, 2)
    G = np.meshgrid(*vs, indexing='ij')
    out = tuple(_r(g) for g in G)
    return out[:nargout] if nargout >= 2 else out[0]
@bi('magic')
def _b_magic(n, nargout=1):
    n = _i(n)
    if n < 1: return np.zeros((0, 0))
    if n == 2: return np.array([[4.0, 3.0], [1.0, 2.0]])
    if n % 2 == 1:
        J, I = np.meshgrid(np.arange(1, n + 1), np.arange(1, n + 1))
        A = np.mod(I + J - (n + 3) / 2, n)
        B = np.mod(I + 2 * J - 2, n)
        return (n * A + B + 1).astype(float)
    if n % 4 == 0:
        J, I = np.meshgrid(np.arange(1, n + 1), np.arange(1, n + 1))
        K = np.fix(np.mod(I, 4) / 2) == np.fix(np.mod(J, 4) / 2)
        M = np.arange(1, n * n + 1).reshape(n, n).astype(float)
        M[K] = n * n + 1 - M[K]
        return M
    p = n // 2
    M = _b_magic(float(p))
    M = np.block([[M, M + 2 * p * p], [M + 3 * p * p, M + p * p]])
    if n == 2: return M
    i = np.arange(p)
    k = (n - 2) // 4
    j = list(range(k)) + list(range(n - k + 1, n))
    M[np.ix_(np.r_[i, i + p], j)] = M[np.ix_(np.r_[i + p, i], j)]
    i2 = [k, k + p]
    j2 = [0, k]
    M[np.ix_(i2, j2)] = M[np.ix_([k + p, k], j2)]
    return M
@bi('diag')
def _b_diag(v, k=0.0, nargout=1):
    A = _na(v); k = _i(k)
    if A.shape[0] == 1 or A.shape[1] == 1:
        return _r(np.diag(A.ravel(), k))
    return _r(np.diag(A, k).reshape(-1, 1).copy())
@bi('repmat')
def _b_repmat(A, m, n=None, *rest, nargout=1):
    if n is None:
        r = _flat(m); reps = (int(r[0]), int(r[0])) if r.size == 1 else tuple(int(x) for x in r)
    else:
        reps = (_i(m), _i(n)) + tuple(_i(x) for x in rest)
    if type(A) is MCell:
        return MCell(np.tile(A.a, reps))
    if type(A) is str:
        if reps[0] == 1: return A * reps[1]
        raise MError('Character matrices are not supported in this simulator.')
    X = _arr(A)
    return _r(np.tile(X, reps))
@bi('reshape')
def _b_reshape(A, *dims, nargout=1):
    isc = type(A) is MCell
    X = A.a if isc else _arr(A)
    if len(dims) == 1:
        shape = [int(v) for v in _flat(dims[0])]
    else:
        shape = []
        for d in dims:
            if type(d) is np.ndarray and d.size == 0: shape.append(-1)
            else: shape.append(_i(d))
    if -1 in shape:
        known = int(np.prod([s for s in shape if s != -1]))
        if known == 0 or X.size % known: raise MError('Size arguments must be compatible with the number of elements.')
        shape[shape.index(-1)] = X.size // known
    if int(np.prod(shape)) != X.size:
        raise MError('Number of elements must not change. Use [] as one of the size inputs to automatically calculate the appropriate size for that dimension.')
    r = X.reshape(shape, order='F').copy()
    r = _squeeze_tail(r)
    if r.ndim == 1: r = r.reshape(-1, 1)
    return MCell(r) if isc else _r(r)
@bi('cat')
def _b_cat(dim, *a, nargout=1):
    d = _i(dim)
    if d == 1: return _vcat(list(a))
    if d == 2: return _hcat(list(a))
    arrs = [_pad_axis(_arr(x), d - 1) for x in a if not _isempty(x)]
    return _r(np.concatenate(arrs, axis=d - 1))
@bi('horzcat')
def _b_horzcat(*a, nargout=1): return _hcat(list(a))
@bi('vertcat')
def _b_vertcat(*a, nargout=1): return _vcat(list(a))

# ============================================================ size & type queries
@bi('size')
def _b_size(A, dim=None, *more, nargout=1):
    shp = _shape(A)
    if dim is not None:
        ds = _flat(dim) if not more else np.array([_f(dim)] + [_f(m) for m in more])
        vals = [float(shp[int(d) - 1]) if int(d) - 1 < len(shp) else 1.0 for d in ds]
        if len(vals) == 1 and nargout <= 1: return vals[0]
        if nargout > 1: return tuple(vals[:nargout])
        return np.array([vals])
    if nargout <= 1:
        return np.array([[float(s) for s in shp]])
    out = []
    for k in range(nargout):
        if k < nargout - 1:
            out.append(float(shp[k]) if k < len(shp) else 1.0)
        else:
            out.append(float(np.prod(shp[k:])) if k < len(shp) else 1.0)
    return tuple(out)
@bi('numel')
def _b_numel(A, nargout=1): return float(_numel(A))
@bi('length')
def _b_length(A, nargout=1):
    s = _shape(A)
    return 0.0 if 0 in s else float(max(s))
@bi('ndims')
def _b_ndims(A, nargout=1): return float(len(_shape(A)))
@bi('isempty')
def _b_isempty(A, nargout=1): return _isempty(A)
@bi('isscalar')
def _b_isscalar(A, nargout=1): return _numel(A) == 1 and len(_shape(A)) == 2
@bi('isvector')
def _b_isvector(A, nargout=1):
    s = _shape(A); return len(s) == 2 and (s[0] == 1 or s[1] == 1) and _numel(A) >= 1
@bi('isrow')
def _b_isrow(A, nargout=1): s = _shape(A); return len(s) == 2 and s[0] == 1
@bi('iscolumn')
def _b_iscolumn(A, nargout=1): s = _shape(A); return len(s) == 2 and s[1] == 1
@bi('ismatrix')
def _b_ismatrix(A, nargout=1): return len(_shape(A)) == 2
@bi('issquare')
def _b_issquare(A, nargout=1): s = _shape(A); return len(s) == 2 and s[0] == s[1]
@bi('class')
def _b_class(A, nargout=1): return _class(A)
@bi('isa')
def _b_isa(A, c, nargout=1):
    c = _s(c); k = _class(A)
    if c == 'numeric': return k == 'double'
    if c == 'float': return k == 'double'
    return k == c
@bi('isnumeric')
def _b_isnumeric(A, nargout=1): return _class(A) == 'double'
@bi('isfloat')
def _b_isfloat(A, nargout=1): return _class(A) == 'double'
@bi('isreal')
def _b_isreal(A, nargout=1):
    if type(A) is complex: return False
    if type(A) is np.ndarray: return A.dtype.kind != 'c'
    return True
@bi('islogical')
def _b_islogical(A, nargout=1): return _class(A) == 'logical'
@bi('ischar')
def _b_ischar(A, nargout=1): return type(A) is str
@bi('isstring')
def _b_isstring(A, nargout=1): return False
@bi('iscell')
def _b_iscell(A, nargout=1): return type(A) is MCell
@bi('isstruct')
def _b_isstruct(A, nargout=1): return type(A) is MStruct
@bi('iscellstr')
def _b_iscellstr(A, nargout=1): return type(A) is MCell and all(type(x) is str for x in A.a.ravel())
@bi('is_function_handle')
def _b_isfh(A, nargout=1): return type(A) is MFunc
@bi('isfield')
def _b_isfield(S, name, nargout=1):
    if type(S) is not MStruct: return False
    if type(name) is MCell:
        return _r(np.array([[ (type(n) is str and n in S.f) for n in name.a.ravel(order='F')]]).reshape(name.a.shape, order='F'))
    return _s(name) in S.f
@bi('isequal', 'isequaln')
def _b_isequal(a, b, *more, nargout=1):
    def eq(x, y):
        if type(x) is MCell or type(y) is MCell:
            if type(x) is not MCell or type(y) is not MCell or x.a.shape != y.a.shape: return False
            return all(eq(p, q) for p, q in zip(x.a.ravel(), y.a.ravel()))
        if type(x) is MStruct or type(y) is MStruct:
            if type(x) is not MStruct or type(y) is not MStruct or set(x.f) != set(y.f): return False
            return all(eq(x.f[k], y.f[k]) for k in x.f)
        if type(x) is MFunc or type(y) is MFunc: return x is y
        if type(x) is str and type(y) is str: return x == y
        X, Y = _arr(_n(x)), _arr(_n(y))
        if X.shape != Y.shape: return False
        return bool(np.all(X == Y))
    r = eq(a, b)
    for m in more: r = r and eq(a, m)
    return r
@bi('isnan')
def _b_isnan(x, nargout=1):
    if type(x) is float: return x != x
    return _bool_out(np.isnan(_n(x)))
@bi('isinf')
def _b_isinf(x, nargout=1):
    if type(x) is float: return abs(x) == math.inf
    return _bool_out(np.isinf(_n(x)))
@bi('isfinite')
def _b_isfinite(x, nargout=1):
    if type(x) is float: return math.isfinite(x)
    return _bool_out(np.isfinite(_n(x)))
@bi('isinteger')
def _b_isinteger(x, nargout=1): return False

# ============================================================ elementwise math
_MATHFN = {'exp': math.exp, 'sin': math.sin, 'cos': math.cos, 'tan': math.tan, 'atan': math.atan, 'sinh': math.sinh,
           'cosh': math.cosh, 'tanh': math.tanh, 'floor': lambda v: float(math.floor(v)), 'ceil': lambda v: float(math.ceil(v)),
           'fix': lambda v: float(math.trunc(v)), 'sqrt': math.sqrt, 'log': math.log, 'log10': math.log10, 'log2': math.log2,
           'log1p': math.log1p, 'expm1': math.expm1, 'asin': math.asin, 'acos': math.acos, 'asinh': math.asinh,
           'real': lambda v: v, 'conj': lambda v: v, 'imag': lambda v: 0.0}

def _ew(name, fn, emath=None):
    mf = _MATHFN.get(name)
    def f(x, nargout=1):
        if type(x) is float and mf is not None:
            try:
                return mf(x)
            except (ValueError, OverflowError):
                pass
        X = _n(x)
        Xa = np.asarray(X)
        if emath is not None and Xa.dtype.kind != 'c':
            r = emath(Xa)
        else:
            r = fn(Xa)
        return _r(np.asarray(r))
    _BI[name] = f
    return f

for _nm, _fn in [('exp', np.exp), ('sin', np.sin), ('cos', np.cos), ('tan', np.tan), ('atan', np.arctan),
                 ('sinh', np.sinh), ('cosh', np.cosh), ('tanh', np.tanh), ('asinh', np.arcsinh),
                 ('floor', np.floor), ('ceil', np.ceil), ('fix', np.trunc), ('expm1', np.expm1),
                 ('sign', np.sign), ('conj', np.conj), ('real', np.real), ('imag', np.imag),
                 ('angle', np.angle), ('deg2rad', np.deg2rad), ('rad2deg', np.rad2deg),
                 ('sind', lambda v: np.sin(np.deg2rad(v))), ('cosd', lambda v: np.cos(np.deg2rad(v))),
                 ('tand', lambda v: np.tan(np.deg2rad(v)))]:
    _ew(_nm, _fn, None)
_ew('sqrt', np.sqrt, np.emath.sqrt)
_ew('log', np.log, np.emath.log)
_ew('log10', np.log10, np.emath.log10)
_ew('log2', np.log2, np.emath.log2)
_ew('log1p', np.log1p, None)
_ew('asin', np.arcsin, np.emath.arcsin)
_ew('acos', np.arccos, np.emath.arccos)
_ew('acosh', np.arccosh, np.emath.arccosh) if hasattr(np.emath, 'arccosh') else _ew('acosh', np.arccosh, None)
_ew('atanh', np.arctanh, np.emath.arctanh)

@bi('abs')
def _b_abs(x, nargout=1):
    if type(x) is float: return abs(x)
    return _r(np.abs(_n(x)))
@bi('round')
def _b_round(x, n=None, nargout=1):
    X = np.asarray(_n(x))
    if n is None:
        r = np.sign(X) * np.floor(np.abs(X) + 0.5) if X.dtype.kind != 'c' else np.round(X)
    else:
        s = 10.0 ** _i(n)
        r = np.sign(X) * np.floor(np.abs(X) * s + 0.5) / s
    return _r(np.asarray(r, dtype=float) if X.dtype.kind != 'c' else r)
@bi('mod')
def _b_mod(a, b, nargout=1):
    A, B = np.asarray(_n(a), float), np.asarray(_n(b), float)
    with np.errstate(all='ignore'):
        r = A - np.floor(A / B) * B
        r = np.where(B == 0, A, r)
        r = np.where(np.isinf(B) & np.isfinite(A), np.where((np.sign(A) == np.sign(B)) | (A == 0), A, B), r)
    return _r(np.asarray(r))
@bi('rem')
def _b_rem(a, b, nargout=1):
    A, B = np.asarray(_n(a), float), np.asarray(_n(b), float)
    with np.errstate(all='ignore'):
        r = A - np.trunc(A / B) * B
        r = np.where(B == 0, np.nan, r)
        r = np.where(np.isinf(B) & np.isfinite(A), A, r)
    return _r(np.asarray(r))
@bi('atan2')
def _b_atan2(y, x, nargout=1): return _r(np.asarray(np.arctan2(_n(y), _n(x))))
@bi('hypot')
def _b_hypot(a, b, nargout=1): return _r(np.asarray(np.hypot(_n(a), _n(b))))
@bi('power')
def _b_power(a, b, nargout=1): return _pow(a, b)
@bi('mpower')
def _b_mpower(a, b, nargout=1): return _mpow(a, b)
@bi('plus')
def _b_plus(a, b, nargout=1): return _plus(a, b)
@bi('minus')
def _b_minus(a, b, nargout=1): return _minus(a, b)
@bi('times')
def _b_times(a, b, nargout=1): return _times(a, b)
@bi('mtimes')
def _b_mtimes(a, b, nargout=1): return _mtimes(a, b)
@bi('rdivide')
def _b_rdivide(a, b, nargout=1): return _rdiv(a, b)
@bi('ldivide')
def _b_ldivide(a, b, nargout=1): return _ldiv(a, b)
@bi('mrdivide')
def _b_mrdivide(a, b, nargout=1): return _mrdiv(a, b)
@bi('mldivide')
def _b_mldivide(a, b, nargout=1): return _mldiv(a, b)
@bi('uminus')
def _b_uminus(a, nargout=1): return _neg(a)
@bi('eq')
def _b_eq(a, b, nargout=1): return _eq(a, b)
@bi('ne')
def _b_ne(a, b, nargout=1): return _ne(a, b)
@bi('lt')
def _b_lt(a, b, nargout=1): return _lt(a, b)
@bi('le')
def _b_le(a, b, nargout=1): return _le(a, b)
@bi('gt')
def _b_gt(a, b, nargout=1): return _gt(a, b)
@bi('ge')
def _b_ge(a, b, nargout=1): return _ge(a, b)
@bi('and')
def _b_and(a, b, nargout=1): return _and(a, b)
@bi('or')
def _b_or(a, b, nargout=1): return _or(a, b)
@bi('not')
def _b_not(a, nargout=1): return _not(a)
@bi('xor')
def _b_xor(a, b, nargout=1): return _r(np.logical_xor(_lbool(a), _lbool(b)))
@bi('transpose')
def _b_transpose(a, nargout=1): return _tr(a)
@bi('ctranspose')
def _b_ctranspose(a, nargout=1): return _ctr(a)
@bi('complex')
def _b_complex(a, b=0.0, nargout=1):
    r = np.asarray(_n(a), dtype=float) + 1j * np.asarray(_n(b), dtype=float)
    if r.size == 1: return complex(r.reshape(-1)[0])
    return r
@bi('gamma')
def _b_gamma(x, nargout=1):
    from scipy import special; return _r(np.asarray(special.gamma(_n(x))))
@bi('gammaln')
def _b_gammaln(x, nargout=1):
    from scipy import special; return _r(np.asarray(special.gammaln(_n(x))))
@bi('beta')
def _b_beta(a, b, nargout=1):
    from scipy import special; return _r(np.asarray(special.beta(_n(a), _n(b))))
@bi('betaln')
def _b_betaln(a, b, nargout=1):
    from scipy import special; return _r(np.asarray(special.betaln(_n(a), _n(b))))
@bi('erf')
def _b_erf(x, nargout=1):
    from scipy import special; return _r(np.asarray(special.erf(_n(x))))
@bi('erfc')
def _b_erfc(x, nargout=1):
    from scipy import special; return _r(np.asarray(special.erfc(_n(x))))
@bi('erfinv')
def _b_erfinv(x, nargout=1):
    from scipy import special; return _r(np.asarray(special.erfinv(_n(x))))
@bi('erfcinv')
def _b_erfcinv(x, nargout=1):
    from scipy import special; return _r(np.asarray(special.erfcinv(_n(x))))
@bi('gammainc')
def _b_gammainc(x, a, *o, nargout=1):
    from scipy import special
    if o and _s(o[0]) == 'upper': return _r(np.asarray(special.gammaincc(_n(a), _n(x))))
    return _r(np.asarray(special.gammainc(_n(a), _n(x))))
@bi('betainc')
def _b_betainc(x, a, b, nargout=1):
    from scipy import special; return _r(np.asarray(special.betainc(_n(a), _n(b), _n(x))))
@bi('factorial')
def _b_factorial(n, nargout=1):
    from scipy import special; return _r(np.asarray(special.factorial(_n(n), exact=False)))
@bi('nchoosek')
def _b_nchoosek(n, k, nargout=1):
    N = _na(n)
    if N.size == 1:
        from scipy import special; return float(round(special.comb(_f(n), _f(k), exact=False)))
    import itertools
    v = N.ravel(order='F')
    rows = [list(c) for c in itertools.combinations(v, _i(k))]
    return _r(np.array(rows, dtype=float))
@bi('gcd')
def _b_gcd(a, b, nargout=1): return _r(np.gcd(np.asarray(_n(a)).astype(np.int64), np.asarray(_n(b)).astype(np.int64)).astype(float))
@bi('lcm')
def _b_lcm(a, b, nargout=1): return _r(np.lcm(np.asarray(_n(a)).astype(np.int64), np.asarray(_n(b)).astype(np.int64)).astype(float))
@bi('isprime')
def _b_isprime(x, nargout=1):
    X = _na(x)
    def ip(v):
        v = int(v)
        if v < 2: return False
        if v < 4: return True
        if v % 2 == 0: return False
        r = int(math.isqrt(v))
        for d in range(3, r + 1, 2):
            if v % d == 0: return False
        return True
    return _r(np.vectorize(ip, otypes=[bool])(X))
@bi('primes')
def _b_primes(n, nargout=1):
    n = _i(n)
    if n < 2: return np.zeros((1, 0))
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]: s[i * i::i] = False
    return _r(np.flatnonzero(s).astype(float).reshape(1, -1))

# conversions
@bi('double', 'single')
def _b_double(x, nargout=1):
    if type(x) is str: return _n(x)
    if type(x) is bool: return float(x)
    if type(x) is np.ndarray and x.dtype == bool: return x.astype(float)
    if type(x) is MCell: raise MError('Conversion to double from cell is not possible.')
    return x
for _it, (_lo, _hi) in {'int8': (-128, 127), 'uint8': (0, 255), 'int16': (-32768, 32767), 'uint16': (0, 65535),
                       'int32': (-2 ** 31, 2 ** 31 - 1), 'uint32': (0, 2 ** 32 - 1), 'int64': (-2 ** 63, 2 ** 63 - 1),
                       'uint64': (0, 2 ** 64 - 1)}.items():
    def _mkint(lo, hi):
        def f(x, nargout=1):
            X = np.asarray(_n(x), float)
            r = np.clip(np.sign(X) * np.floor(np.abs(X) + 0.5), lo, hi)
            r = np.where(np.isnan(X), 0, r)
            return _r(r)
        return f
    _BI[_it] = _mkint(_lo, _hi)
@bi('logical')
def _b_logical(x, nargout=1):
    return _r(np.asarray(_lbool(x)))

# ============================================================ reductions
def _reduce(x, dim, fn, empty_val=0.0, keep_bool=False):
    if type(x) is str: x = _n(x)
    if dim is not None and type(dim) is str and dim.lower() == 'all':
        X = _na(x)
        return _r(np.asarray(fn(X.ravel(order='F'), axis=0)))
    X = _na(x)
    if X.shape == (0, 0) and dim is None:
        return empty_val
    ax = _dimarg(X, dim)
    if ax >= X.ndim:
        return _r(np.asarray(fn(X[..., None], axis=X.ndim)))
    r = fn(X, axis=ax, keepdims=True)
    return _r(_squeeze_tail(np.asarray(r)))

def _stropts(args):
    nums = [a for a in args if type(a) is not str]
    strs = [a.lower() for a in args if type(a) is str]
    return nums, strs

@bi('sum')
def _b_sum(x, *a, nargout=1):
    nums, strs = _stropts(a)
    if 'all' in strs: return _reduce(x, 'all', np.nansum if 'omitnan' in strs else np.sum)
    fn = np.nansum if 'omitnan' in strs else np.sum
    if type(x) is float: return x
    return _reduce(x, nums[0] if nums else None, fn, 0.0)
@bi('prod')
def _b_prod(x, *a, nargout=1):
    nums, strs = _stropts(a)
    if 'all' in strs: return _reduce(x, 'all', np.prod)
    return _reduce(x, nums[0] if nums else None, np.nanprod if 'omitnan' in strs else np.prod, 1.0)
@bi('mean')
def _b_mean(x, *a, nargout=1):
    nums, strs = _stropts(a)
    fn = np.nanmean if 'omitnan' in strs else np.mean
    if 'all' in strs: return _reduce(x, 'all', fn)
    return _reduce(x, nums[0] if nums else None, fn, math.nan)
@bi('median')
def _b_median(x, *a, nargout=1):
    nums, strs = _stropts(a)
    fn = np.nanmedian if 'omitnan' in strs else np.median
    if 'all' in strs: return _reduce(x, 'all', fn)
    return _reduce(x, nums[0] if nums else None, fn, math.nan)
@bi('mode')
def _b_mode(x, dim=None, nargout=1):
    from scipy import stats
    def fn(X, axis=0, keepdims=False):
        return stats.mode(X, axis=axis, keepdims=keepdims).mode
    return _reduce(x, dim, fn, math.nan)
def _std_var(x, a, isvar):
    nums, strs = _stropts(a)
    w = 0
    if nums and not (type(nums[0]) is np.ndarray and nums[0].size == 0):
        w = _i(nums[0])
    dim = nums[1] if len(nums) > 1 else None
    ddof = 0 if w == 1 else 1
    X = _na(x)
    if X.size == 1:
        return 0.0
    fn0 = np.nanvar if 'omitnan' in strs else np.var
    def fn(Y, axis=0, keepdims=False):
        n = Y.shape[axis]
        r = fn0(Y, axis=axis, ddof=ddof if n > 1 else 0, keepdims=keepdims)
        return r if isvar else np.sqrt(r)
    if 'all' in strs: return _reduce(x, 'all', fn)
    return _reduce(x, dim, fn, math.nan)
@bi('std')
def _b_std(x, *a, nargout=1): return _std_var(x, a, False)
@bi('var')
def _b_var(x, *a, nargout=1): return _std_var(x, a, True)
@bi('cumsum')
def _b_cumsum(x, dim=None, *o, nargout=1):
    X = _na(x)
    if type(dim) is str: dim = None
    ax = _dimarg(X, dim)
    return _r(np.cumsum(X, axis=ax))
@bi('cumprod')
def _b_cumprod(x, dim=None, nargout=1):
    X = _na(x); ax = _dimarg(X, dim); return _r(np.cumprod(X, axis=ax))
@bi('cummax')
def _b_cummax(x, dim=None, nargout=1):
    X = _na(x); ax = _dimarg(X, dim); return _r(np.maximum.accumulate(X, axis=ax))
@bi('cummin')
def _b_cummin(x, dim=None, nargout=1):
    X = _na(x); ax = _dimarg(X, dim); return _r(np.minimum.accumulate(X, axis=ax))
@bi('diff')
def _b_diff(x, n=1.0, dim=None, nargout=1):
    X = _na(x)
    n = _i(n)
    if dim is None:
        ax = _dimarg(X, None)
    else:
        ax = _i(dim) - 1
    if X.shape[ax] <= n:
        shp = list(X.shape); shp[ax] = 0
        return np.zeros(tuple(shp))
    return _r(np.diff(X, n=n, axis=ax))
def _anyall_nz(x, isany):
    """mang logic 'khac 0' cho any/all: NaN khong gay loi (any bo qua NaN, all coi NaN la khac 0)"""
    if type(x) is np.ndarray and x.dtype == bool:
        return x
    try:
        A = _n(x)
    except Exception:
        A = None
    if type(A) in (float, int, bool, complex):
        A = np.asarray(A).reshape(1, 1)
    if type(A) is not np.ndarray or A.dtype.kind not in 'fciub':
        return _arr(_lbool(x))
    if A.dtype == bool:
        return A
    nz = A != 0
    if isany and A.dtype.kind in 'fc':
        nz = nz & ~np.isnan(A)
    return nz
@bi('any')
def _b_any(x, dim=None, nargout=1):
    X = _anyall_nz(x, True)
    if type(dim) is str: return bool(np.any(X))
    if X.shape == (0, 0) and dim is None: return False
    ax = _dimarg(X, dim)
    if ax >= X.ndim: return _r(X.copy())
    return _r(_squeeze_tail(np.any(X, axis=ax, keepdims=True)))
@bi('all')
def _b_all(x, dim=None, nargout=1):
    X = _anyall_nz(x, False)
    if type(dim) is str: return bool(np.all(X))
    if X.shape == (0, 0) and dim is None: return True
    ax = _dimarg(X, dim)
    if ax >= X.ndim: return _r(X.copy())
    return _r(_squeeze_tail(np.all(X, axis=ax, keepdims=True)))
@bi('nnz')
def _b_nnz(x, nargout=1): return float(np.count_nonzero(_n(x)))

def _minmax(isMax, x, y=None, dim=None, nargout=1, extra=()):
    strs = [e.lower() for e in extra if type(e) is str]
    if type(dim) is str: strs.append(dim.lower()); dim = None
    if y is not None and not (type(y) is np.ndarray and y.size == 0):
        A, B = _n(x), _n(y)
        f = np.fmax if isMax else np.fmin
        if 'includenan' in strs: f = np.maximum if isMax else np.minimum
        try:
            return _r(np.asarray(f(A, B)))
        except ValueError:
            raise _err_sizes(A, B)
    X = _na(x)
    if 'all' in strs:
        X = X.reshape(-1, 1, order='F'); dim = 1.0
    if X.size == 0:
        e = np.zeros((0, 0)) if X.shape == (0, 0) else np.zeros((1, 0))
        return (e, e) if nargout >= 2 else e
    ax = _dimarg(X, dim)
    cmpv = np.abs(X) if X.dtype.kind == 'c' else X
    allnan = np.all(np.isnan(cmpv), axis=ax, keepdims=True)
    fill = -np.inf if isMax else np.inf
    C = np.where(np.isnan(cmpv), fill, cmpv)
    idx = np.argmax(C, axis=ax) if isMax else np.argmin(C, axis=ax)
    idx = np.expand_dims(idx, ax)
    vals = np.take_along_axis(X, idx, axis=ax)
    vals = np.where(allnan, np.nan, vals)
    idx = idx.astype(float) + 1
    vals = _squeeze_tail(vals); idx = _squeeze_tail(idx)
    if nargout >= 2:
        return _r(vals), _r(idx)
    return _r(vals)
@bi('max')
def _b_max(x, y=None, dim=None, *extra, nargout=1): return _minmax(True, x, y, dim, nargout, extra)
@bi('min')
def _b_min(x, y=None, dim=None, *extra, nargout=1): return _minmax(False, x, y, dim, nargout, extra)
@bi('bounds')
def _b_bounds(x, nargout=1): return _minmax(False, x), _minmax(True, x)

@bi('sort')
def _b_sort(x, *a, nargout=1):
    desc = any(type(v) is str and v.lower() == 'descend' for v in a)
    nums = [v for v in a if type(v) is not str]
    if type(x) is MCell:
        items = list(x.a.ravel(order='F'))
        order = sorted(range(len(items)), key=lambda k: _s(items[k]), reverse=desc)
        out = np.empty(x.a.shape, dtype=object).reshape(-1)
        for p, k in enumerate(order): out[p] = items[k]
        res = MCell(out.reshape(x.a.shape, order='F'))
        if nargout >= 2:
            return res, _r(np.array(order, float).reshape(x.a.shape, order='F') + 1)
        return res
    if type(x) is str:
        s = ''.join(sorted(x, reverse=desc)); return s
    X = _na(x)
    ax = _dimarg(X, nums[0] if nums else None)
    if desc:
        key = np.where(np.isnan(X), np.inf, -X) if X.dtype.kind != 'c' else -np.abs(X)
        idx = np.argsort(key, axis=ax, kind='stable')
        # NaN first in descending order in MATLAB
        key2 = np.where(np.isnan(X), -np.inf, -X)
        idx = np.argsort(key2, axis=ax, kind='stable')
    else:
        idx = np.argsort(X if X.dtype.kind != 'c' else np.abs(X), axis=ax, kind='stable')
    s = np.take_along_axis(X, idx, axis=ax)
    if nargout >= 2: return _r(s), _r(idx.astype(float) + 1)
    return _r(s)
@bi('sortrows')
def _b_sortrows(A, col=None, *a, nargout=1):
    X = _na(A)
    desc_all = any(type(v) is str and v.lower() == 'descend' for v in a) or (type(col) is str and col.lower() == 'descend')
    if col is None or type(col) is str:
        cols = list(range(1, X.shape[1] + 1))
    else:
        cols = [int(c) for c in _flat(col)]
    keys = []
    for c in reversed(cols):
        k = X[:, abs(c) - 1]
        keys.append(-k if (c < 0 or desc_all) else k)
    idx = np.lexsort(keys) if keys else np.arange(X.shape[0])
    if nargout >= 2: return _r(X[idx]), _r(idx.reshape(-1, 1).astype(float) + 1)
    return _r(X[idx])
@bi('unique')
def _b_unique(x, *a, nargout=1):
    stable = any(type(v) is str and v.lower() == 'stable' for v in a)
    if any(type(v) is str and v.lower() in ('last', 'first') for v in a):
        rest = [v for v in a if not (type(v) is str and v.lower() in ('last', 'first'))]
        if nargout < 2 or not any(type(v) is str and v.lower() == 'last' for v in a):
            return _b_unique(x, *rest, nargout=nargout)
        # 'last': ia(g) = vi tri cuoi cung co ic == g (dung cho so, cell, 'rows', 'stable')
        C, ia, ic = _b_unique(x, *rest, nargout=3)
        g = _flat(ic).astype(int) - 1
        last = np.zeros(int(g.max()) + 1 if g.size else 0)
        last[g] = np.arange(g.size) + 1.0     # gan theo thu tu: phan tu sau ghi de
        return (C, _r(last.reshape(-1, 1)), ic)[:nargout]
    if type(x) is MCell:
        items = [_s(v) for v in x.a.ravel(order='F')]
        if stable:
            seen = {}; u = []
            for s in items:
                if s not in seen: seen[s] = len(u); u.append(s)
        else:
            u = sorted(set(items))
        col = x.a.shape[0] != 1
        res = MCell(np.array(u, dtype=object).reshape((-1, 1) if col else (1, -1)))
        if nargout >= 2:
            pos = {s: i for i, s in enumerate(u)}
            first = {}
            for k, s in enumerate(items):
                first.setdefault(s, k)
            ia = np.array([first[s] + 1 for s in u], float).reshape(-1, 1)
            ic = np.array([pos[s] + 1 for s in items], float).reshape(-1, 1)
            return (res, _r(ia), _r(ic))[:nargout]
        return res
    X = _na(x)
    if any(type(v) is str and v.lower() == 'rows' for v in a):
        u, ia, ic = np.unique(X, axis=0, return_index=True, return_inverse=True)
        ic = np.asarray(ic).ravel()
        if stable:
            order = np.argsort(ia, kind='stable'); u = u[order]; ia = ia[order]
            remap = np.empty_like(order); remap[order] = np.arange(order.size); ic = remap[ic]
        if nargout >= 2:
            return (_r(u), _r(ia.reshape(-1, 1).astype(float) + 1), _r(ic.reshape(-1, 1).astype(float) + 1))[:nargout]
        return _r(u)
    flat = X.ravel(order='F')
    u, ia, ic = np.unique(flat, return_index=True, return_inverse=True)
    if stable:
        order = np.argsort(ia, kind='stable')
        u = u[order]; ia = ia[order]
        remap = np.empty_like(order); remap[order] = np.arange(order.size)
        ic = remap[ic]
    isrow = X.ndim == 2 and X.shape[0] == 1
    U = u.reshape(1, -1) if isrow else u.reshape(-1, 1)
    if nargout >= 2:
        return (_r(U), _r(ia.reshape(-1, 1).astype(float) + 1), _r(ic.reshape(-1, 1).astype(float) + 1))[:nargout]
    return _r(U)
@bi('find')
def _b_find(x, k=None, *a, nargout=1):
    X = _arr(_n(x)) if type(x) is not np.ndarray else x
    if X.dtype == bool:
        nz = np.flatnonzero(X.ravel(order='F'))
    else:
        nz = np.flatnonzero(X.ravel(order='F') != 0)
    if k is not None:
        kk = _i(k)
        last = any(type(v) is str and v.lower() == 'last' for v in a)
        nz = nz[-kk:] if last else nz[:kk]
    isrow = X.ndim == 2 and X.shape[0] == 1 and X.size > 0
    if nargout <= 1:
        r = (nz + 1).astype(float)
        if r.size == 0:
            return np.zeros((1, 0)) if isrow else np.zeros((0, 1)) if X.size else np.zeros((0, 0))
        return _r(r.reshape(1, -1) if isrow else r.reshape(-1, 1))
    rows = (nz % X.shape[0]).astype(float) + 1
    cols = (nz // X.shape[0]).astype(float) + 1
    sh = (1, -1) if isrow else (-1, 1)
    out = [_r(rows.reshape(sh)), _r(cols.reshape(sh))]
    if nargout >= 3:
        out.append(_r(X.ravel(order='F')[nz].reshape(sh)))
    return tuple(out[:nargout])
@bi('fliplr')
def _b_fliplr(x, nargout=1):
    if type(x) is str: return x[::-1]
    if type(x) is MCell: return MCell(x.a[:, ::-1].copy())
    return _r(_arr(x)[:, ::-1].copy())
@bi('flipud')
def _b_flipud(x, nargout=1):
    if type(x) is MCell: return MCell(x.a[::-1].copy())
    return _r(_arr(x)[::-1].copy())
@bi('flip')
def _b_flip(x, dim=None, nargout=1):
    if type(x) is str: return x[::-1]
    X = _arr(x); ax = _dimarg(X, dim); return _r(np.flip(X, axis=ax).copy())
@bi('rot90')
def _b_rot90(x, k=1.0, nargout=1): return _r(np.rot90(_arr(x), _i(k)).copy())
@bi('circshift')
def _b_circshift(x, k, dim=None, nargout=1):
    X = _arr(x) if type(x) is not MCell else x.a
    K = _flat(k)
    if dim is not None:
        r = np.roll(X, int(K[0]), axis=_i(dim) - 1)
    elif K.size == 1:
        r = np.roll(X, int(K[0]), axis=_dimarg(X, None))
    else:
        r = np.roll(X, tuple(int(v) for v in K), axis=tuple(range(K.size)))
    return MCell(r) if type(x) is MCell else _r(r)
@bi('permute')
def _b_permute(x, order, nargout=1):
    X = _arr(x); o = [int(v) - 1 for v in _flat(order)]
    if len(o) > X.ndim: X = X.reshape(X.shape + (1,) * (len(o) - X.ndim))
    return _r(_squeeze_tail(np.transpose(X, o).copy()))
@bi('squeeze')
def _b_squeeze(x, nargout=1):
    X = _arr(x)
    if X.ndim <= 2: return x
    shp = [s for s in X.shape if s != 1]
    if len(shp) == 0: shp = [1, 1]
    if len(shp) == 1: shp = [shp[0], 1]
    return _r(X.reshape(shp, order='F').copy())
@bi('triu')
def _b_triu(x, k=0.0, nargout=1): return _r(np.triu(_na(x), _i(k)))
@bi('tril')
def _b_tril(x, k=0.0, nargout=1): return _r(np.tril(_na(x), _i(k)))
@bi('kron')
def _b_kron(a, b, nargout=1): return _r(np.kron(_na(a), _na(b)))
@bi('trapz')
def _b_trapz(x, y=None, dim=None, nargout=1):
    tz = getattr(np, 'trapezoid', None) or np.trapz
    if y is None:
        Y = _na(x); ax = _dimarg(Y, None); return _r(np.asarray(tz(Y, axis=ax)).reshape(1, -1) if Y.ndim == 2 and min(Y.shape) > 1 else tz(Y, axis=ax))
    X = _flat(x); Y = _na(y)
    ax = _dimarg(Y, dim)
    r = tz(Y, x=X, axis=ax)
    return _r(np.asarray(r).reshape(1, -1) if np.ndim(r) else r)
@bi('cumtrapz')
def _b_cumtrapz(x, y=None, nargout=1):
    from scipy import integrate
    if y is None:
        Y = _na(x); ax = _dimarg(Y, None)
        return _r(integrate.cumulative_trapezoid(Y, axis=ax, initial=0))
    Y = _na(y); ax = _dimarg(Y, None)
    return _r(integrate.cumulative_trapezoid(Y, x=_flat(x), axis=ax, initial=0))
@bi('gradient')
def _b_gradient(f, *h, nargout=1):
    F = _na(f)
    if F.ndim == 2 and (F.shape[0] == 1 or F.shape[1] == 1):
        sp = _flat(h[0]) if h else 1.0
        g = np.gradient(F.ravel(), sp if np.size(sp) > 1 else float(np.ravel(sp)[0]) if np.size(sp) == 1 else 1.0)
        return _r(g.reshape(F.shape))
    hx = h[0] if h else 1.0
    hy = h[1] if len(h) > 1 else hx
    gx = np.gradient(F, _f(hx) if _numel(hx) == 1 else _flat(hx), axis=1)
    gy = np.gradient(F, _f(hy) if _numel(hy) == 1 else _flat(hy), axis=0)
    return (_r(gx), _r(gy)) if nargout >= 2 else _r(gx)
@bi('cross')
def _b_cross(a, b, nargout=1):
    A, B = _na(a), _na(b); r = np.cross(A.ravel(), B.ravel())
    return _r(r.reshape(A.shape))
@bi('dot')
def _b_dot(a, b, dim=None, nargout=1):
    A, B = _na(a), _na(b)
    if (A.shape[0] == 1 or A.shape[1] == 1) and (B.shape[0] == 1 or B.shape[1] == 1):
        return _r(np.vdot(A.ravel(), B.ravel()))
    return _r(np.sum(np.conj(A) * B, axis=_dimarg(A, dim), keepdims=True))
@bi('norm')
def _b_norm(x, p=2.0, nargout=1):
    X = _na(x)
    isvec = X.ndim == 2 and (X.shape[0] == 1 or X.shape[1] == 1)
    if type(p) is str:
        pp = p.lower()
        if pp == 'fro': return float(np.linalg.norm(X, 'fro') if not isvec else np.linalg.norm(X.ravel()))
        if pp == 'inf': p = math.inf
    p = _f(p)
    if X.size == 0: return 0.0
    if isvec:
        return float(np.linalg.norm(X.ravel(), p))
    return float(np.linalg.norm(X, p if p != 2 else 2))
@bi('accumarray')
def _b_accumarray(subs, vals, sz=None, fun=None, fillval=None, nargout=1):
    S = _na(subs).astype(int)
    v = _flat(vals)
    if S.shape[1] == 1 or S.shape[0] == 1 and S.shape[1] != 2:
        s = S.ravel() - 1
        n = int(s.max()) + 1 if sz is None or _isempty(sz) else int(_flat(sz)[0])
        out = np.zeros(n)
        if fun is None:
            np.add.at(out, s, v if v.size > 1 else np.full(s.size, v[0]))
        else:
            for k in range(n):
                m = s == k
                if np.any(m): out[k] = _f(_callf(fun, _r((v[m] if v.size > 1 else np.full(m.sum(), v[0])).reshape(-1, 1))))
        return _r(out.reshape(-1, 1))
    r, c = S[:, 0] - 1, S[:, 1] - 1
    shp = (int(r.max()) + 1, int(c.max()) + 1) if sz is None or _isempty(sz) else tuple(int(t) for t in _flat(sz))
    out = np.zeros(shp)
    np.add.at(out, (r, c), v if v.size > 1 else np.full(r.size, v[0]))
    return _r(out)
@bi('histcounts')
def _b_histcounts(x, bins=None, nargout=1):
    X = _flat(x); X = X[np.isfinite(X)]
    if bins is None:
        edges = _auto_edges(X)
    elif _numel(bins) == 1:
        edges = np.histogram_bin_edges(X, bins=_i(bins))
    else:
        edges = _flat(bins)
    N, e = np.histogram(X, bins=edges)
    return (_r(N.astype(float).reshape(1, -1)), _r(e.reshape(1, -1))) if nargout >= 2 else _r(N.astype(float).reshape(1, -1))
def _auto_edges(X):
    if X.size == 0: return np.array([0.0, 1.0])
    lo, hi = float(X.min()), float(X.max())
    if lo == hi: return np.array([lo - 0.5, hi + 0.5])
    n = X.size
    iqr = np.subtract(*np.percentile(X, [75, 25]))
    w = 3.5 * np.std(X) * n ** (-1 / 3)
    if w <= 0: w = (hi - lo) / 10
    p = 10 ** math.floor(math.log10(w))
    m = w / p
    w = p * (1 if m <= 1.5 else 2 if m <= 3 else 5 if m <= 7 else 10)
    a = math.floor(lo / w) * w
    b = math.ceil(hi / w) * w
    if b <= hi: b += w
    k = int(round((b - a) / w))
    if k > 200: return np.linspace(lo, hi, 51)
    return a + w * np.arange(k + 1)
@bi('prctile')
def _b_prctile(x, p, dim=None, nargout=1):
    X = _na(x); P = _flat(p)
    if X.ndim == 2 and (X.shape[0] == 1 or X.shape[1] == 1):
        r = np.atleast_1d(np.percentile(X.ravel(), P, method='hazen'))
        return _r(r.reshape((1, -1) if X.shape[0] == 1 else (-1, 1))) if P.size > 1 else float(r[0])
    ax = _dimarg(X, dim)
    return _r(np.percentile(X, P, axis=ax, method='hazen').reshape((P.size, -1)))
@bi('quantile')
def _b_quantile(x, q, dim=None, nargout=1):
    return _b_prctile(x, _times(q, 100.0), dim)
@bi('cov')
def _b_cov(x, y=None, nargout=1):
    X = _na(x)
    if y is not None:
        X = np.column_stack([X.ravel(), _flat(y)])
    if X.shape[0] == 1: X = X.T
    return _r(np.cov(X, rowvar=False))
@bi('corrcoef', 'corr')
def _b_corrcoef(x, y=None, nargout=1):
    X = _na(x)
    if y is not None:
        X = np.column_stack([X.ravel(), _flat(y)])
    if X.shape[0] == 1: X = X.T
    return _r(np.corrcoef(X, rowvar=False))

# ============================================================ linear algebra
@bi('inv')
def _b_inv(x, nargout=1):
    A = _na(x)
    if A.shape[0] != A.shape[1]: raise MError('Matrix must be square.')
    try:
        c = np.linalg.cond(A)
        if not np.isfinite(c) or c > 1 / np.finfo(float).eps:
            if not np.isfinite(c): _singular_warn(); return _r(np.full(A.shape, np.inf))
            _warn('Matrix is close to singular or badly scaled. Results may be inaccurate. RCOND =  %.6e.' % (1 / c))
        return _r(np.linalg.inv(A))
    except np.linalg.LinAlgError:
        _singular_warn(); return _r(np.full(A.shape, np.inf))
@bi('pinv')
def _b_pinv(x, tol=None, nargout=1): return _r(np.linalg.pinv(_na(x)))
@bi('det')
def _b_det(x, nargout=1):
    A = _na(x)
    if A.shape[0] != A.shape[1]: raise MError('Matrix must be square.')
    return _r(np.linalg.det(A))
@bi('rank')
def _b_rank(x, tol=None, nargout=1): return float(np.linalg.matrix_rank(_na(x), tol=None if tol is None else _f(tol)))
@bi('trace')
def _b_trace(x, nargout=1): return _r(np.trace(_na(x)))
@bi('nthroot')
def _b_nthroot(x, n, nargout=1):
    X, N = _n(x), _n(n)
    if np.iscomplexobj(X) or np.iscomplexobj(N):
        raise MError('Both X and N are required to be real.')
    Xa, Na = np.asarray(X, dtype=float), np.asarray(N, dtype=float)
    bad = (Xa < 0) & ~((np.mod(Na, 2) == 1) & (Na == np.round(Na)))
    if np.any(bad):
        raise MError('If X is negative, N must be an odd integer.')
    with np.errstate(divide='ignore', invalid='ignore', over='ignore'):
        y = np.copysign(np.abs(Xa) ** (1.0 / Na), Xa)
        # mot buoc Newton (nhu nthroot.m) chi khi an toan, de nthroot(27,3) = 3 dung
        ok = (y != 0) & np.isfinite(y) & (np.abs(Xa) < 1.0 / np.finfo(float).eps) & np.isfinite(Na) & (Na != 0)
        ys = np.where(ok, y, 1.0)
        yn = np.where(ok, ys - (ys ** Na - Xa) / (Na * ys ** (Na - 1)), y)
    return _r(yn)
@bi('cond')
def _b_cond(x, p=None, nargout=1):
    A = _na(x)
    if p is None: return float(np.linalg.cond(A))
    pp = _s(p) if type(p) is str else _f(p)
    if pp == 'fro': return float(np.linalg.cond(A, 'fro'))
    if pp == 'inf': pp = np.inf
    return float(np.linalg.cond(A, pp))
@bi('rcond')
def _b_rcond(x, nargout=1):
    A = _na(x)
    try:
        return float(1 / (np.linalg.norm(A, 1) * np.linalg.norm(np.linalg.inv(A), 1)))
    except np.linalg.LinAlgError:
        return 0.0
@bi('eig')
def _b_eig(a, b=None, *o, nargout=1):
    from scipy import linalg as sl
    A = _na(a)
    if A.shape[0] != A.shape[1]: raise MError('Matrix must be square.')
    if b is not None and type(b) is not str:
        B = _na(b)
        w, Vv = sl.eig(A, B)
    elif np.allclose(A, A.conj().T, rtol=0, atol=0):
        w, Vv = np.linalg.eigh(A)
    else:
        w, Vv = np.linalg.eig(A)
    if nargout >= 2:
        return _r(Vv), _r(np.diag(w))
    return _r(np.asarray(w).reshape(-1, 1))
@bi('chol')
def _b_chol(a, *o, nargout=1):
    A = _na(a).astype(float) if not np.iscomplexobj(_na(a)) else _na(a)
    lower = any(type(v) is str and v.lower() == 'lower' for v in o)
    n = A.shape[0]
    if A.shape[0] != A.shape[1]: raise MError('Matrix must be square.')
    # MATLAB uses only the upper triangle (lower with 'lower')
    S = np.tril(A) + np.tril(A, -1).conj().T if lower else np.triu(A) + np.triu(A, 1).conj().T
    R = np.zeros_like(S)
    p = 0
    for j in range(n):
        d = S[j, j] - np.sum(np.abs(R[:j, j]) ** 2)
        if not (np.real(d) > 0):
            p = j + 1
            break
        R[j, j] = np.sqrt(np.real(d))
        R[j, j + 1:] = (S[j, j + 1:] - R[:j, j].conj() @ R[:j, j + 1:]) / R[j, j]
    if p:
        if nargout >= 2:
            q = p - 1
            Rq = R[:q, :q]
            return (_r(Rq.conj().T if lower else Rq) if q else np.zeros((0, 0))), float(p)
        raise MError('Matrix must be positive definite.')
    return (_r(R.conj().T if lower else R), 0.0) if nargout >= 2 else _r(R.conj().T if lower else R)
@bi('lu')
def _b_lu(a, nargout=1):
    from scipy import linalg as sl
    A = _na(a)
    P, L, U = sl.lu(A)
    if nargout <= 1: return _r(U)
    if nargout == 2: return _r(P @ L), _r(U)
    return _r(L), _r(U), _r(P.T)
@bi('qr')
def _b_qr(a, econ=None, nargout=1):
    A = _na(a)
    mode = 'reduced' if econ is not None else 'complete'
    Q, R = np.linalg.qr(A, mode=mode)
    if nargout <= 1: return _r(R)
    return _r(Q), _r(R)
@bi('svd')
def _b_svd(a, econ=None, nargout=1):
    A = _na(a)
    if nargout <= 1:
        return _r(np.linalg.svd(A, compute_uv=False).reshape(-1, 1))
    full = econ is None
    U, s, Vh = np.linalg.svd(A, full_matrices=full)
    S = np.zeros((U.shape[1], Vh.shape[0]))
    S[:s.size, :s.size] = np.diag(s)
    return _r(U), _r(S), _r(Vh.conj().T)
@bi('null')
def _b_null(a, nargout=1):
    from scipy import linalg as sl; return _r(sl.null_space(_na(a)))
@bi('orth')
def _b_orth(a, nargout=1):
    from scipy import linalg as sl; return _r(sl.orth(_na(a)))
@bi('expm')
def _b_expm(a, nargout=1):
    from scipy import linalg as sl; return _r(sl.expm(_na(a)))
@bi('logm')
def _b_logm(a, nargout=1):
    from scipy import linalg as sl; return _r(sl.logm(_na(a)))
@bi('sqrtm')
def _b_sqrtm(a, nargout=1):
    from scipy import linalg as sl; return _r(sl.sqrtm(_na(a)))
@bi('schur')
def _b_schur(a, mode='real', nargout=1):
    from scipy import linalg as sl
    T, U = sl.schur(_na(a), output=_s(mode) if type(mode) is str else 'real')
    return (_r(U), _r(T)) if nargout >= 2 else _r(T)
@bi('qz')
def _b_qz(a, b, flag='complex', nargout=1):
    from scipy import linalg as sl
    AA, BB, Q, Z = sl.qz(_na(a), _na(b), output=_s(flag) if type(flag) is str else 'complex')
    out = [_r(AA), _r(BB), _r(Q.conj().T), _r(Z)]
    if nargout >= 5:
        w, VL, VR = sl.eig(_na(a), _na(b), left=True, right=True)
        out.append(_r(VR)); out.append(_r(VL))
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]
@bi('ordqz')
def _b_ordqz(AA, BB, Q, Z, keyword, nargout=1):
    from scipy import linalg as sl
    AAm, BBm, Qm, Zm = _na(AA), _na(BB), _na(Q), _na(Z)
    A = Qm.conj().T @ AAm @ Zm.conj().T
    B = Qm.conj().T @ BBm @ Zm.conj().T
    kw = _s(keyword).lower() if type(keyword) is str else None
    if kw is None:
        raise MError('ordqz: only keyword selections (lhp, rhp, udi, udo) are supported.')
    sortmap = {'lhp': 'lhp', 'rhp': 'rhp', 'udi': 'iuc', 'udo': 'ouc'}
    if kw not in sortmap: raise MError("ordqz: keyword must be 'lhp', 'rhp', 'udi' or 'udo'.")
    cplx = np.iscomplexobj(AAm) or np.iscomplexobj(BBm) or np.any(np.abs(np.tril(AAm, -1)) > 0)
    out = 'complex' if (np.iscomplexobj(AAm) or np.iscomplexobj(BBm)) else 'real'
    AA2, BB2, alpha, beta, Q2, Z2 = sl.ordqz(A, B, sort=sortmap[kw], output=out)
    return _r(AA2), _r(BB2), _r(Q2.conj().T), _r(Z2)
@bi('balance')
def _b_balance(a, nargout=1):
    from scipy import linalg as sl
    B, T = sl.matrix_balance(_na(a))
    return (_r(T), _r(B)) if nargout >= 2 else _r(B)
@bi('dlyap')
def _b_dlyap(A, Q, nargout=1):
    from scipy import linalg as sl
    return _r(sl.solve_discrete_lyapunov(_na(A), _na(Q)))
@bi('lyap')
def _b_lyap(A, Q, nargout=1):
    from scipy import linalg as sl
    return _r(sl.solve_continuous_lyapunov(_na(A), -_na(Q)))
@bi('linsolve')
def _b_linsolve(A, b, opts=None, nargout=1): return _mldiv(A, b)
@bi('toeplitz')
def _b_toeplitz(c, r=None, nargout=1):
    from scipy import linalg as sl
    return _r(sl.toeplitz(_flat(c), None if r is None else _flat(r)))
@bi('vander')
def _b_vander(v, nargout=1): return _r(np.vander(_flat(v)))
@bi('hilb')
def _b_hilb(n, nargout=1):
    n = _i(n); i = np.arange(1, n + 1); return 1.0 / (i[:, None] + i[None, :] - 1)

# polynomials
@bi('polyfit')
def _b_polyfit(x, y, n, nargout=1):
    p = np.polyfit(_flat(x), _flat(y), _i(n))
    return _r(p.reshape(1, -1))
@bi('polyval')
def _b_polyval(p, x, nargout=1):
    X = _n(x)
    return _r(np.asarray(np.polyval(_flat(p), X)))
@bi('roots')
def _b_roots(p, nargout=1):
    r = np.roots(_flat(p))
    return _r(r.reshape(-1, 1)) if r.size else np.zeros((0, 1))
@bi('poly')
def _b_poly(r, nargout=1):
    R = _na(r)
    if R.shape[0] == R.shape[1] and R.shape[0] > 1:
        return _r(np.poly(R).reshape(1, -1))
    return _r(np.poly(R.ravel()).reshape(1, -1))
@bi('conv')
def _b_conv(a, b, shape='full', nargout=1):
    A, B = _flat(a), _flat(b)
    r = np.convolve(A, B, mode=_s(shape))
    col = _na(a).shape[1] == 1 and _na(a).shape[0] > 1
    return _r(r.reshape(-1, 1) if col else r.reshape(1, -1))
@bi('deconv')
def _b_deconv(a, b, nargout=1):
    q, r = np.polydiv(_flat(a), _flat(b))
    return (_r(q.reshape(1, -1)), _r(np.concatenate([np.zeros(_flat(a).size - r.size), r]).reshape(1, -1))) if nargout >= 2 else _r(q.reshape(1, -1))
@bi('polyder')
def _b_polyder(p, nargout=1): return _r(np.polyder(_flat(p)).reshape(1, -1))
@bi('polyint')
def _b_polyint(p, k=0.0, nargout=1): return _r(np.polyint(_flat(p), k=_f(k)).reshape(1, -1))
@bi('filter')
def _b_filter(b, a, x, zi=None, dim=None, nargout=1):
    from scipy import signal
    X = _na(x)
    B, A = _flat(b), _flat(a)
    ax = _dimarg(X, dim)
    n = max(B.size, A.size) - 1
    if zi is None or _isempty(zi):
        if nargout < 2:
            return _r(signal.lfilter(B, A, X, axis=ax))
        Z = np.zeros([n if k == ax else X.shape[k] for k in range(X.ndim)])
    else:
        Z = _na(zi)
        shp = [n if k == ax else X.shape[k] for k in range(X.ndim)]
        Z = Z.reshape(shp, order='F') if Z.size == int(np.prod(shp)) else Z
    r, zf = signal.lfilter(B, A, X, axis=ax, zi=Z)
    if nargout >= 2:
        return _r(r), _r(zf.reshape(n, -1, order='F') if zf.ndim > 2 or ax != 0 else zf)
    return _r(r)

# ============================================================ interpolation
@bi('interp1')
def _b_interp1(*a, nargout=1):
    a = list(a)
    method = 'linear'; extrap = None
    strs = [k for k, v in enumerate(a) if type(v) is str]
    if strs:
        k = strs[0]
        method = a[k].lower()
        rest = a[k + 1:]
        a = a[:k]
        if rest:
            e = rest[0]
            if type(e) is str and e.lower() == 'extrap':
                extrap = 'extrap'
            else:
                extrap = _f(e)
    if method in ('spline', 'pchip', 'cubic', 'makima') and extrap is None:
        extrap = 'extrap'
    if len(a) == 2:
        v, xq = a
        V = _na(v)
        n = V.shape[0] if not (V.shape[0] == 1) else V.shape[1]
        x = np.arange(1, n + 1, dtype=float)
    else:
        x, v, xq = a[0], a[1], a[2]
        x = _flat(x)
        V = _na(v)
    Vv = V.ravel() if (V.shape[0] == 1 or V.shape[1] == 1) else V
    if Vv.ndim == 1 and Vv.size != x.size:
        raise MError('The grid vectors must contain unique points and the sample values must match the grid length.')
    if Vv.ndim == 2 and Vv.shape[0] != x.size:
        raise MError('The number of rows of the sample values must match the length of the grid vector.')
    if x.size < 2 and method != 'nearest':
        raise MError('Interpolation requires at least two sample points for each dimension.')
    if np.any(np.isnan(x)):
        raise MError('NaN is not an appropriate value for X.')
    f = _interp1_fn(x, Vv, method, extrap)
    Xq = _na(xq)
    r = np.asarray(f(Xq.ravel(order='F') if Vv.ndim == 2 else Xq), dtype=float if not np.iscomplexobj(Vv) else complex)
    if Vv.ndim == 2:
        if Xq.ndim == 2 and (Xq.shape[0] == 1 or Xq.shape[1] == 1):
            return _r(r.reshape(Xq.size, -1))
        return _r(r)
    return _r(r.reshape(Xq.shape))
@bi('griddedInterpolant')
def _b_griddedInterpolant(*a, nargout=1):
    a = list(a)
    strs = [v for v in a if type(v) is str]
    nums = [v for v in a if type(v) is not str]
    method = strs[0].lower() if strs else 'linear'
    extrap = strs[1].lower() if len(strs) > 1 else method
    if len(nums) == 2 and type(nums[0]) is MCell:
        grids = [np.ravel(_na(g)) for g in nums[0].a.ravel(order='F')]
        vals = _na(nums[1])
    elif len(nums) == 2:
        grids = [_flat(nums[0])]
        vals = _flat(nums[1])
    elif len(nums) >= 3:
        Gs = [_na(g) for g in nums[:-1]]
        vals = _na(nums[-1])
        grids = []
        for d, G in enumerate(Gs):
            idx = [0] * G.ndim; idx[d] = slice(None)
            grids.append(np.ravel(G[tuple(idx)]))
    else:
        raise MError('griddedInterpolant requires grid vectors and sample values.')
    return MGridInterp(grids, vals, method, extrap)
@bi('interp2')
def _b_interp2(*a, nargout=1):
    from scipy import interpolate
    a = list(a)
    method = 'linear'; extrapval = np.nan
    strs = [k for k, v in enumerate(a) if type(v) is str]
    if strs:
        k = strs[0]; method = a[k].lower()
        if k + 1 < len(a): extrapval = _f(a[k + 1])
        a = a[:k]
    if len(a) == 5:
        X, Y, Z, Xq, Yq = a
        Xa, Ya = _na(X), _na(Y)
        x = Xa[0, :] if Xa.shape[0] > 1 or Xa.ndim == 2 and Xa.shape[0] == 1 else Xa.ravel()
        y = Ya[:, 0] if Ya.shape[1] > 1 or Ya.shape[1] == 1 and Ya.shape[0] > 1 else Ya.ravel()
        if Xa.shape[0] == 1 or Xa.shape[1] == 1: x = Xa.ravel()
        if Ya.shape[0] == 1 or Ya.shape[1] == 1: y = Ya.ravel()
    else:
        Z, Xq, Yq = a
        Zs = _na(Z); x = np.arange(1, Zs.shape[1] + 1.0); y = np.arange(1, Zs.shape[0] + 1.0)
    Zm = _na(Z)
    m = {'linear': 'linear', 'nearest': 'nearest', 'cubic': 'cubic', 'spline': 'cubic', 'makima': 'linear'}.get(method, 'linear')
    if m == 'cubic' and (len(x) < 4 or len(y) < 4): m = 'linear'
    f = interpolate.RegularGridInterpolator((y, x), Zm, method=m, bounds_error=False, fill_value=extrapval)
    XQ, YQ = np.broadcast_arrays(_na(Xq), _na(Yq))
    r = f(np.stack([YQ.ravel(), XQ.ravel()], axis=-1)).reshape(XQ.shape)
    return _r(r)
@bi('spline')
def _b_spline(x, y, xq=None, nargout=1):
    if xq is None: raise MError('spline(x,y) without query points (pp-form) is not supported; use spline(x,y,xq).')
    return _b_interp1(x, y, xq, 'spline')
@bi('pchip')
def _b_pchip(x, y, xq=None, nargout=1):
    if xq is None: raise MError('pchip(x,y) without query points is not supported; use pchip(x,y,xq).')
    return _b_interp1(x, y, xq, 'pchip')
@bi('discretize')
def _b_discretize(x, edges, nargout=1):
    E = _flat(edges); X = _na(x)
    k = np.searchsorted(E, X, side='right').astype(float)
    k[(X < E[0]) | (X > E[-1])] = np.nan
    k[X == E[-1]] = E.size - 1
    return _r(k)

# ============================================================ strings
@bi('num2str')
def _b_num2str(x, fmt=None, nargout=1):
    if type(x) is str: return x
    if fmt is not None:
        if type(fmt) is str:
            return _sprintf(fmt, [x]).lstrip(' ')
        p = _i(fmt)
        X = _na(x)
        if X.size == 1: return _g(float(X.reshape(-1)[0].real), p)
        return '  '.join(_g(float(v), p) for v in X.ravel(order='F'))
    X = _arr(_n(x))
    def one(v):
        if type(v) is complex or isinstance(v, np.complexfloating):
            return _fmt_cplx(complex(v)).replace(' ', '')
        v = float(v)
        if v != v: return 'NaN'
        if abs(v) == math.inf: return 'Inf' if v > 0 else '-Inf'
        if v == int(v): return '%d' % int(v)
        d = max(int(math.floor(math.log10(abs(v)))), 0) + 5 if v != 0 else 5
        return ('%.' + str(d) + 'g') % v
    if X.size == 1: return one(X.reshape(-1)[0])
    if X.ndim == 2 and X.shape[0] == 1:
        s = [one(v) for v in X[0]]
        w = max(len(t) for t in s)
        return '  '.join(t.rjust(w) for t in s).strip() if all(float(v) == int(v) for v in X[0] if v == v and abs(v) != math.inf) else '    '.join(t.rjust(w) for t in s).strip()
    if X.ndim == 2 and X.shape[1] == 1:
        raise MError('num2str of a column vector returns a character matrix, which is not supported here; use num2str(x\') or mat2str(x).')
    raise MError('num2str of a matrix returns a character matrix, which is not supported here; use mat2str(x).')
@bi('int2str')
def _b_int2str(x, nargout=1): return _b_num2str(_b_round(x))
@bi('mat2str')
def _b_mat2str(x, prec=None, nargout=1):
    if type(x) is str: return "'" + x + "'"
    p = 15 if prec is None else _i(prec)
    X = _arr(x)
    def one(v):
        if X.dtype == bool: return 'true' if v else 'false'
        v = float(v)
        if v != v: return 'NaN'
        if abs(v) == math.inf: return 'Inf' if v > 0 else '-Inf'
        return ('%.' + str(p) + 'g') % v
    if X.size == 1: return one(X.reshape(-1)[0])
    rows = [' '.join(one(v) for v in row) for row in X]
    return '[' + ';'.join(rows) + ']'
@bi('str2num')
def _b_str2num(s, nargout=1):
    s = _s(s).strip()
    try:
        t = s.strip('[]').replace(';', ' ; ').replace(',', ' ')
        rows = [r.split() for r in t.split(';')]
        vals = [[float(v) for v in r] for r in rows if r]
        if not vals: return np.zeros((0, 0))
        return _r(np.array(vals))
    except Exception:
        return np.zeros((0, 0))
@bi('str2double')
def _b_str2double(s, nargout=1):
    if type(s) is MCell:
        return _r(np.array([[_b_str2double(v) for v in row] for row in s.a]))
    try:
        return float(_s(s).strip().replace('i', 'j')) if 'i' not in _s(s) else complex(_s(s).strip().replace('i', 'j'))
    except Exception:
        return math.nan
@bi('sprintf')
def _b_sprintf(fmt, *a, nargout=1): return _sprintf(_s(fmt), list(a))
@bi('fprintf')
def _b_fprintf(*a, nargout=1):
    a = list(a)
    fid = 1
    if a and type(a[0]) is not str and len(a) >= 1 and _numel(a[0]) == 1 and (len(a) > 1 and type(a[1]) is str):
        fid = _i(a[0]); a = a[1:]
    if not a: return None
    fmt = a[0]
    if type(fmt) is not str:
        fmt = '%g\n' if False else _s(fmt) if False else None
        if fmt is None:
            s = _sprintf('%g', [a[0]]) if False else ''
            _out(_body(a[0])); return None
    s = _sprintf(fmt, a[1:])
    if fid in (1, 2):
        if fid == 2: _EMIT[0]('err', s)
        else: _out(s)
    else:
        _fwrite_text(fid, s)
    return None if nargout == 0 else float(len(s))
@bi('disp')
def _b_disp(x, nargout=1):
    t = type(x)
    if t is np.ndarray and x.size == 0: return None
    if t is str:
        _out(x + '\n'); return None
    if t is MStruct:
        _out(_body(x)); return None
    if t is MCell:
        _out(_body(x)); return None
    _out(_body(x))
    return None
@bi('display')
def _b_display(x, nargout=1):
    _show('ans' if True else '', x)
@bi('strcat')
def _b_strcat(*a, nargout=1):
    if any(type(x) is MCell for x in a):
        n = max(x.a.size for x in a if type(x) is MCell)
        shape = [x.a.shape for x in a if type(x) is MCell][0]
        out = np.empty(n, dtype=object)
        for k in range(n):
            out[k] = ''.join(x.a.ravel(order='F')[k] if type(x) is MCell else _s(x) for x in a)
        return MCell(out.reshape(shape, order='F'))
    return ''.join(_s(x).rstrip(' \t\n') if type(x) is str else _s(x) for x in a)
@bi('strcmp')
def _b_strcmp(a, b, nargout=1):
    if type(a) is MCell or type(b) is MCell:
        if type(a) is MCell and type(b) is MCell:
            return _r(np.array([[x == y for x, y in zip(a.a.ravel(order='F'), b.a.ravel(order='F'))]]).reshape(a.a.shape, order='F'))
        C, s = (a, b) if type(a) is MCell else (b, a)
        return _r(np.array([type(x) is str and type(s) is str and x == s for x in C.a.ravel(order='F')]).reshape(C.a.shape, order='F'))
    return type(a) is str and type(b) is str and a == b
@bi('strcmpi')
def _b_strcmpi(a, b, nargout=1):
    low = lambda v: MCell(np.vectorize(lambda t: t.lower() if type(t) is str else t, otypes=[object])(v.a)) if type(v) is MCell else (v.lower() if type(v) is str else v)
    return _b_strcmp(low(a), low(b))
@bi('strncmp')
def _b_strncmp(a, b, n, nargout=1):
    n = _i(n); return type(a) is str and type(b) is str and len(a) >= n and len(b) >= n and a[:n] == b[:n]
@bi('strncmpi')
def _b_strncmpi(a, b, n, nargout=1):
    n = _i(n); return type(a) is str and type(b) is str and len(a) >= n and len(b) >= n and a[:n].lower() == b[:n].lower()
@bi('upper')
def _b_upper(s, nargout=1): return _s(s).upper()
@bi('lower')
def _b_lower(s, nargout=1): return _s(s).lower()
@bi('strtrim')
def _b_strtrim(s, nargout=1):
    if type(s) is MCell: return MCell(np.vectorize(lambda t: t.strip(), otypes=[object])(s.a))
    return _s(s).strip()
@bi('deblank')
def _b_deblank(s, nargout=1): return _s(s).rstrip()
def _strrep1(t, pat, rep):
    if not pat: return t
    L = len(pat)
    starts = [i for i in range(len(t) - L + 1) if t.startswith(pat, i)]
    if not starts: return t
    covered = set()
    for i in starts: covered.update(range(i, i + L))
    sset = set(starts); out = []
    for i, ch in enumerate(t):
        if i in sset: out.append(rep)
        if i not in covered: out.append(ch)
    return ''.join(out)
@bi('strrep')
def _b_strrep(s, a, b, nargout=1):
    if type(s) is MCell: return MCell(np.vectorize(lambda t: _strrep1(t, _s(a), _s(b)), otypes=[object])(s.a))
    return _strrep1(_s(s), _s(a), _s(b))
@bi('strfind')
def _b_strfind(s, p, nargout=1):
    s, p = _s(s), _s(p)
    idx = [float(i + 1) for i in range(len(s) - len(p) + 1) if s[i:i + len(p)] == p] if p else []
    return _r(np.array([idx])) if idx else np.zeros((1, 0))
@bi('strsplit')
def _b_strsplit(s, d=None, *o, nargout=1):
    s = _s(s)
    collapse = True
    if type(d) is str and d.lower() in ('collapsedelimiters', 'delimitertype') and not o:
        o = (d,) + o; d = None
    for k in range(0, len(o) - 1, 2):
        if type(o[k]) is str and o[k].lower() == 'collapsedelimiters':
            collapse = _t(o[k + 1])
    if d is None:
        ds = [' ', '\f', '\n', '\r', '\t', '\v']
    elif type(d) is MCell:
        ds = [_s(x) for x in d.a.ravel(order='F')]
    else:
        ds = [_s(d)]
    ds = [x.replace('\\n', '\n').replace('\\t', '\t') for x in ds]
    alt = '|'.join(re.escape(x) for x in sorted(ds, key=len, reverse=True))
    parts = re.split('(?:%s)+' % alt if collapse else alt, s)
    return _tocell_row(parts)
@bi('strjoin')
def _b_strjoin(c, d=' ', nargout=1):
    return _s(d).replace('\\n', '\n').replace('\\t', '\t').join(_s(x) for x in c.a.ravel(order='F'))
@bi('contains')
def _b_contains(s, p, *o, nargout=1):
    pats = [_s(x) for x in p.a.ravel()] if type(p) is MCell else [_s(p)]
    ic = len(o) >= 2 and _t(o[1])
    def one(t):
        return any((q.lower() in t.lower()) if ic else (q in t) for q in pats)
    if type(s) is MCell:
        return _r(np.vectorize(one, otypes=[bool])(s.a))
    return one(_s(s))
@bi('startsWith')
def _b_startsWith(s, p, nargout=1):
    if type(s) is MCell: return _r(np.vectorize(lambda t: t.startswith(_s(p)), otypes=[bool])(s.a))
    return _s(s).startswith(_s(p))
@bi('endsWith')
def _b_endsWith(s, p, nargout=1):
    if type(s) is MCell: return _r(np.vectorize(lambda t: t.endswith(_s(p)), otypes=[bool])(s.a))
    return _s(s).endswith(_s(p))
def _mre(p):
    p = _s(p)
    p = re.sub(r'\(\?<(\w+)>', r'(?P<\1>', p)
    return p
@bi('regexprep')
def _b_regexprep(s, p, r, *o, nargout=1):
    rep = re.sub(r'\$(\d)', r'\\\1', _s(r))
    opts = [v.lower() for v in o if type(v) is str]
    flags = re.IGNORECASE if 'ignorecase' in opts else 0
    cnt = 1 if 'once' in opts else 0
    if type(s) is MCell:
        return MCell(np.vectorize(lambda t: re.sub(_mre(p), rep, _s(t), count=cnt, flags=flags), otypes=[object])(s.a))
    return re.sub(_mre(p), rep, _s(s), count=cnt, flags=flags)
@bi('regexpi')
def _b_regexpi(s, p, *o, nargout=1):
    return _b_regexp(s, p, *(o + ('ignorecase',)), nargout=nargout)
@bi('regexp')
def _b_regexp(s, p, *o, nargout=1):
    if type(s) is MCell:
        # dau vao cell: moi dau ra la cell cung kich thuoc
        outs = [np.empty(s.a.shape, dtype=object) for _ in range(max(nargout, 1))]
        for idx in np.ndindex(*s.a.shape):
            r = _b_regexp(s.a[idx], p, *o, nargout=max(nargout, 1))
            r = r if nargout > 1 else (r,)
            for k in range(len(outs)):
                outs[k][idx] = r[k]
        res = [MCell(a) for a in outs]
        return tuple(res) if nargout > 1 else res[0]
    opts = [v.lower() for v in o if type(v) is str]
    s = _s(s); pat = re.compile(_mre(p), re.IGNORECASE if 'ignorecase' in opts else 0)
    once = 'once' in opts
    ms = list(pat.finditer(s))
    def mk(kind):
        if kind == 'match':
            v = [m.group(0) for m in ms]
            return (v[0] if v else '') if once else _tocell_row(v)
        if kind == 'tokens':
            v = [_tocell_row(list(m.groups())) for m in ms]
            return (v[0] if v else MCell(np.empty((0, 0), object))) if once else _tocell_row(v)
        if kind == 'names':
            d = ms[0].groupdict() if ms else {}
            return MStruct(d)
        if kind == 'start':
            v = [float(m.start() + 1) for m in ms]
            return (v[0] if v else np.zeros((0, 0))) if once else (_r(np.array([v])) if v else np.zeros((1, 0)))
        if kind == 'end':
            v = [float(m.end()) for m in ms]
            return (v[0] if v else np.zeros((0, 0))) if once else (_r(np.array([v])) if v else np.zeros((1, 0)))
        if kind == 'split':
            out, last = [], 0
            for m in ms:
                out.append(s[last:m.start()]); last = m.end()
            out.append(s[last:])
            return _tocell_row(out)
        if kind == 'tokenextents':
            def ext(m):
                n = len(m.groups())
                if n == 0:
                    return _r(np.array([[m.start() + 1.0, float(m.end())]]))
                return _r(np.array([[m.start(g) + 1.0, float(m.end(g))] for g in range(1, n + 1)]))
            v = [ext(m) for m in ms]
            return (v[0] if v else np.zeros((0, 2))) if once else _tocell_row(v)
    kinds = [v for v in opts if v in ('match', 'tokens', 'names', 'start', 'end', 'split', 'tokenextents')]
    if not kinds: kinds = ['start', 'end', 'tokenextents', 'match', 'tokens', 'names', 'split']
    res = [mk(k) for k in kinds]
    return tuple(res[:nargout]) if nargout > 1 else res[0]
@bi('blanks')
def _b_blanks(n, nargout=1): return ' ' * _i(n)
@bi('char')
def _b_char(x, *more, nargout=1):
    if type(x) is str and not more: return x
    if type(x) is MCell:
        items = [_s(v) for v in x.a.ravel(order='F')]
        if len(items) == 1: return items[0]
        raise MError('Character matrices are not supported in this simulator; keep text in a cell array.')
    X = _na(x)
    if X.ndim == 2 and X.shape[0] <= 1:
        return ''.join(chr(int(v)) for v in X.ravel())
    raise MError('Character matrices are not supported in this simulator.')
@bi('string')
def _b_string(x, nargout=1):
    if type(x) is str: return x
    return _b_num2str(x)
@bi('newline')
def _b_newline(*a, nargout=1): return '\n'
@bi('num2cell')
def _b_num2cell(x, nargout=1):
    X = _arr(x)
    c = np.empty(X.shape, dtype=object)
    fc = c.reshape(-1); fx = X.reshape(-1)
    for k in range(fx.size): fc[k] = _r(np.array([[fx[k]]]))
    return MCell(c)
@bi('cellstr')
def _b_cellstr(x, nargout=1):
    if type(x) is MCell: return x
    return _tocell_row([_s(x)]) if False else MCell(np.array([[_s(x)]], dtype=object))
@bi('fliplr_str')
def _b_dummy(*a, nargout=1): return None

def _escapes(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\\' and i + 1 < n:
            d = s[i + 1]
            m = {'n': '\n', 't': '\t', '\\': '\\', 'r': '\r', 'a': '\a', 'b': '\b', 'f': '\f', 'v': '\v', '"': '"', "'": "'"}
            if d in m:
                out.append(m[d]); i += 2; continue
            if d == 'x':
                mm = re.match(r'[0-9a-fA-F]+', s[i + 2:])
                if mm:
                    out.append(chr(int(mm.group(0), 16))); i += 2 + len(mm.group(0)); continue
            out.append(c); i += 1; continue
        out.append(c); i += 1
    return ''.join(out)

_SPEC = re.compile(r'%(%|([-+ 0#]*)(\*|\d+)?(?:\.(\*|\d+))?([diouxXfeEgGcs]))')

def _sprintf(fmt, args):
    fmt = _escapes(fmt)
    items = []
    for a in args:
        if type(a) is str:
            items.append(a)
        elif type(a) is MCell:
            raise MError('Function is not defined for \'cell\' inputs.')
        elif type(a) is MStruct:
            raise MError('Function is not defined for \'struct\' inputs.')
        elif a is None:
            continue
        else:
            X = _arr(_n(a))
            for v in X.ravel(order='F'):
                items.append(v.item() if hasattr(v, 'item') else v)
    specs = [m for m in _SPEC.finditer(fmt)]
    real_specs = [m for m in specs if m.group(1) != '%']
    out = []
    if not real_specs:
        out.append(_SPEC.sub(lambda m: '%', fmt))
        return ''.join(out)
    pos = 0
    first = True
    while True:
        last = 0
        consumed_this_pass = 0
        stop = False
        for m in specs:
            lit = fmt[last:m.start()]
            if m.group(1) == '%':
                out.append(lit + '%'); last = m.end(); continue
            if pos >= len(items) and not (first and len(items) == 0 and False):
                if not first or len(items) > 0:
                    out.append(lit)
                    stop = True
                    break
                out.append(lit)
                last = m.end()
                continue
            out.append(lit)
            flags = m.group(2) or ''
            width = m.group(3)
            prec = m.group(4)
            conv = m.group(5)
            if width == '*':
                width = str(int(items[pos])); pos += 1
            if prec == '*':
                prec = str(int(items[pos])); pos += 1
            if pos >= len(items):
                stop = True
                break
            v = items[pos]; pos += 1; consumed_this_pass += 1
            out.append(_fmt1(flags, width, prec, conv, v))
            last = m.end()
        if stop:
            break
        out.append(fmt[last:])
        first = False
        if pos >= len(items) or consumed_this_pass == 0:
            break
    return ''.join(out)

def _fmt1(flags, width, prec, conv, v):
    spec = '%' + flags + (width or '') + ('.' + prec if prec is not None else '')
    if type(v) is str:
        if conv == 's':
            return (spec + 's') % v
        if conv == 'c':
            return (spec + 's') % v
        # numeric conversion of text: print text char codes
        return ''.join(_fmt1(flags, width, prec, conv, float(ord(ch))) for ch in v)
    if type(v) is bool:
        v = 1.0 if v else 0.0
    if type(v) is complex:
        v = v.real
    v = float(v)
    if conv in 'diouxXc' or conv == 's':
        if v != v or abs(v) == math.inf:
            s = 'NaN' if v != v else ('Inf' if v > 0 else '-Inf')
            return ('%' + flags.replace('0', '') + (width or '') + 's') % s
        if conv == 'c':
            return chr(int(v))
        if conv == 's':
            if v == int(v):
                return ('%' + flags + (width or '') + 's') % chr(int(v)) if 0 <= v < 0x110000 else str(int(v))
            return ('%' + flags + (width or '') + 'e') % v
        if v != int(v):
            return ('%' + flags + (width or '') + ('.' + prec if prec else '') + 'e') % v
        iv = int(v)
        if conv in 'diu':
            return ('%' + flags + (width or '') + ('.' + prec if prec else '') + 'd') % iv
        return ('%' + flags + (width or '') + conv) % iv
    if v != v or abs(v) == math.inf:
        s = 'NaN' if v != v else ('Inf' if v > 0 else '-Inf')
        return ('%' + flags.replace('0', '') + (width or '') + 's') % s
    return (spec + conv) % v

# ============================================================ cells & structs
@bi('struct')
def _b_struct(*a, nargout=1):
    if len(a) % 2: raise MError('Field and value input arguments must come in pairs.')
    S = MStruct()
    for k in range(0, len(a), 2):
        v = a[k + 1]
        if type(v) is MCell:
            if v.a.size == 1: v = v.a.reshape(-1)[0]
            elif v.a.size == 0: v = MCell(np.empty((0, 0), object))
            else: raise MError('Struct arrays are not supported in this simulator yet (cell values with more than one element).')
        S.f[_s(a[k])] = v
    return S
@bi('fieldnames')
def _b_fieldnames(S, nargout=1):
    if type(S) is not MStruct: raise MError('Invalid input argument of type \'%s\'. Input must be a structure or a Java or COM object.' % _class(S))
    c = np.empty((len(S.f), 1), dtype=object)
    for i, k in enumerate(S.f): c[i, 0] = k
    return MCell(c)
@bi('rmfield')
def _b_rmfield(S, f, nargout=1):
    names = [_s(x) for x in f.a.ravel()] if type(f) is MCell else [_s(f)]
    T = MStruct(S.f, S.h)
    for n in names:
        if n not in T.f: raise MError("A field named '%s' doesn't exist." % n)
        del T.f[n]
    return T
@bi('setfield')
def _b_setfield(S, f, v, nargout=1):
    T = MStruct(S.f if type(S) is MStruct else {}, None); T.f[_s(f)] = v; return T
@bi('getfield')
def _b_getfield(S, f, nargout=1): return _fld(S, _s(f))
@bi('orderfields')
def _b_orderfields(S, nargout=1): return MStruct(dict(sorted(S.f.items())))
@bi('struct2cell')
def _b_struct2cell(S, nargout=1):
    c = np.empty((len(S.f), 1), dtype=object)
    for i, v in enumerate(S.f.values()): c[i, 0] = v
    return MCell(c)
@bi('cell2struct')
def _b_cell2struct(C, f, dim=1.0, nargout=1):
    names = [_s(x) for x in f.a.ravel(order='F')] if type(f) is MCell else [_s(f)]
    vals = list(C.a.ravel(order='F'))
    return MStruct(dict(zip(names, vals)))
@bi('cell2mat')
def _b_cell2mat(C, nargout=1):
    if type(C) is not MCell: raise MError('cell2mat input must be a cell array.')
    if C.a.size == 0: return np.zeros((0, 0))
    rows = [_hcat(list(row)) for row in C.a]
    return _vcat(rows)
@bi('cellfun')
def _b_cellfun(f, *a, nargout=1):
    args = list(a)
    uniform = True; errh = None
    while len(args) >= 2 and type(args[-2]) is str and args[-2] in ('UniformOutput', 'ErrorHandler'):
        if args[-2] == 'UniformOutput': uniform = _t(args[-1])
        args = args[:-2]
    if type(f) is str:
        name = f
        sp = {'isempty': _isempty, 'length': lambda v: float(max(_shape(v)) if _numel(v) else 0),
              'numel': lambda v: float(_numel(v)), 'ndims': lambda v: float(len(_shape(v))),
              'isreal': lambda v: _b_isreal(v), 'isclass': None}
        fn = sp.get(name)
        if fn is None:
            fn = lambda *v: _call(name, list(v), 1)
        call = lambda *v, nargout=1: fn(*v)
    else:
        call = lambda *v, nargout=1: _callf(f, *v, nargout=nargout)
    cells = [c.a for c in args]
    for c in args:
        if type(c) is not MCell: raise MError('All of the input arguments must be of the same size and shape (cell arrays).')
    shape = cells[0].shape
    n = cells[0].size
    nout = max(nargout, 1)
    res = [np.empty(shape, dtype=object, order='F') for _ in range(nout)]
    for k in range(n):
        vals = [c.reshape(-1, order='F')[k] for c in cells]
        r = call(*vals, nargout=nout)
        r = _multi(r, nout) if nout > 1 else (r,)
        for o in range(nout):
            res[o].reshape(-1, order='F')[k] = r[o]
    if uniform:
        outs = []
        for o in range(nout):
            arr = np.empty(shape, order='F')
            isb = True
            for k in range(n):
                v = res[o].reshape(-1, order='F')[k]
                if _numel(v) != 1 or type(v) in (MCell, MStruct, str) and not (type(v) is str and len(v) == 1):
                    raise MError("Non-scalar in Uniform output, at index %d, output %d.\nSet 'UniformOutput' to false." % (k + 1, o + 1))
                if type(v) is not bool: isb = False
                arr.reshape(-1, order='F')[k] = float(_f(v)) if type(v) is not complex else v
            outs.append(_r(arr.astype(bool) if isb and n else arr))
        return tuple(outs) if nout > 1 else outs[0]
    return tuple(MCell(r) for r in res) if nout > 1 else MCell(res[0])
@bi('arrayfun')
def _b_arrayfun(f, *a, nargout=1):
    args = list(a)
    uniform = True
    while len(args) >= 2 and type(args[-2]) is str and args[-2] in ('UniformOutput', 'ErrorHandler'):
        if args[-2] == 'UniformOutput': uniform = _t(args[-1])
        args = args[:-2]
    arrs = [_arr(x) if type(x) is not MCell else x.a for x in args]
    shape = arrs[0].shape
    n = arrs[0].size
    nout = max(nargout, 1)
    res = [np.empty(shape, dtype=object, order='F') for _ in range(nout)]
    for k in range(n):
        vals = []
        for x, A in zip(args, arrs):
            v = A.reshape(-1, order='F')[k]
            vals.append(_r(np.array([[v]])) if type(x) is not MCell else MCell(np.array([[v]], dtype=object)))
        r = _callf(f, *vals, nargout=nout)
        r = _multi(r, nout) if nout > 1 else (r,)
        for o in range(nout):
            res[o].reshape(-1, order='F')[k] = r[o]
    if uniform:
        outs = []
        for o in range(nout):
            arr = np.empty(shape, order='F')
            isb = n > 0
            for k in range(n):
                v = res[o].reshape(-1, order='F')[k]
                if _numel(v) != 1 or type(v) in (MCell, MStruct, str):
                    raise MError("Non-scalar in Uniform output, at index %d, output %d.\nSet 'UniformOutput' to false." % (k + 1, o + 1))
                if type(v) is not bool: isb = False
                arr.reshape(-1, order='F')[k] = _f(v)
            outs.append(_r(arr.astype(bool) if isb else arr))
        return tuple(outs) if nout > 1 else outs[0]
    return tuple(MCell(r) for r in res) if nout > 1 else MCell(res[0])
@bi('structfun')
def _b_structfun(f, S, *a, nargout=1):
    uniform = not (len(a) >= 2 and a[0] == 'UniformOutput' and not _t(a[1]))
    vals = [_callf(f, v) for v in S.f.values()]
    if uniform:
        return _r(np.array([[_f(v)] for v in vals])) if vals else np.zeros((0, 1))
    return MStruct(dict(zip(S.f.keys(), vals)))
@bi('deal')
def _b_deal(*a, nargout=1):
    if len(a) == 1:
        return tuple([a[0]] * nargout) if nargout > 1 else a[0]
    if len(a) != max(nargout, 1): raise MError('The number of outputs should match the number of inputs.')
    return tuple(a) if nargout > 1 else a[0]
@bi('ismember')
def _b_ismember(a, s, nargout=1):
    if type(a) is str and type(s) is MCell:
        items = [x for x in s.a.ravel(order='F')]
        tf = a in items
        return (tf, float(items.index(a) + 1) if tf else 0.0) if nargout >= 2 else tf
    if type(a) is MCell:
        items = [x for x in s.a.ravel(order='F')] if type(s) is MCell else [s]
        tf = np.array([x in items for x in a.a.ravel(order='F')]).reshape(a.a.shape, order='F')
        loc = np.array([(items.index(x) + 1.0) if x in items else 0.0 for x in a.a.ravel(order='F')]).reshape(a.a.shape, order='F')
        return (_r(tf), _r(loc)) if nargout >= 2 else _r(tf)
    A, S = _na(a), _flat(s)
    tf = np.isin(A, S)
    if nargout >= 2:
        loc = np.zeros(A.shape)
        for idx, v in np.ndenumerate(A):
            w = np.flatnonzero(S == v)
            loc[idx] = w[0] + 1 if w.size else 0
        return _r(tf), _r(loc)
    return _r(tf)
def _setop(kind, a, b, opts, nargout):
    stable = any(type(v) is str and v.lower() == 'stable' for v in opts)
    rows = any(type(v) is str and v.lower() == 'rows' for v in opts)
    if type(a) is MCell or type(b) is MCell:
        A = [_s(x) for x in a.a.ravel(order='F')] if type(a) is MCell else [_s(a)]
        B = [_s(x) for x in b.a.ravel(order='F')] if type(b) is MCell else [_s(b)]
    elif rows:
        A = [tuple(r) for r in _na(a).tolist()]; B = [tuple(r) for r in _na(b).tolist()]
    else:
        A = _flat(a).tolist(); B = _flat(b).tolist()
    SB = set(B)
    if kind == 'diff': cand = [v for v in A if v not in SB]
    elif kind == 'inter': cand = [v for v in A if v in SB]
    else: cand = A + B
    seen = set(); res = []
    for v in cand:
        if v not in seen: seen.add(v); res.append(v)
    if not stable: res = sorted(res)
    if type(a) is MCell or type(b) is MCell:
        return _tocell_row(res)
    if rows:
        ncol = _na(a).shape[1]
        return _r(np.array(res, dtype=float).reshape(-1, ncol)) if res else np.zeros((0, ncol))
    r = np.array(res, dtype=float)
    col = _na(a).shape[1] == 1 and _na(a).shape[0] > 1 and (kind != 'union' or (_na(b).shape[1] == 1))
    return _r(r.reshape(-1, 1) if col else r.reshape(1, -1)) if r.size else np.zeros((1, 0))
@bi('setdiff')
def _b_setdiff(a, b, *o, nargout=1): return _setop('diff', a, b, o, nargout)
@bi('intersect')
def _b_intersect(a, b, *o, nargout=1): return _setop('inter', a, b, o, nargout)
@bi('union')
def _b_union(a, b, *o, nargout=1): return _setop('union', a, b, o, nargout)

# ============================================================ function handles & control
@bi('feval')
def _b_feval(f, *a, nargout=1): return _callf(f, *a, nargout=nargout)
@bi('func2str')
def _b_func2str(f, nargout=1): return f.src[1:] if f.src.startswith('@') and not f.src.startswith('@(') else f.src
@bi('str2func')
def _b_str2func(s, nargout=1):
    s = _s(s)
    if s.startswith('@'):
        return _COMPILE_ANON[0](s)
    return _fh(s)
_COMPILE_ANON = [None]
@bi('nargin_check', 'narginchk')
def _b_narginchk(*a, nargout=1): return None
@bi('nargoutchk')
def _b_nargoutchk(*a, nargout=1): return None
@bi('validateattributes', 'validatestring', 'assignin', 'inputname', 'drawnow_stub', 'beep', 'diary', 'more', 'echo', 'dbstop', 'profile', 'warning_off', 'pkg', 'addpath', 'rmpath', 'savepath', 'format_compact', 'commandwindow', 'shg', 'clearvars_stub')
def _b_noop(*a, nargout=1): return None
@bi('error')
def _b_error(*a, nargout=1):
    if not a: return None
    if type(a[0]) is MStruct:
        raise MError(_s(a[0].f.get('message', '')), _s(a[0].f.get('identifier', '')) if type(a[0].f.get('identifier', '')) is str else '')
    first = _s(a[0])
    ident = ''
    rest = list(a[1:])
    if rest and re.match(r'^[A-Za-z][\w-]*(:[\w-]+)+$', first) and type(rest[0]) is str:
        ident = first; first = _s(rest[0]); rest = rest[1:]
    msg = _sprintf(first, rest) if (rest or '%' in first or '\\' in first) else first
    raise MError(msg, ident)
@bi('warning')
def _b_warning(*a, nargout=1):
    if not a: return None
    first = _s(a[0]) if type(a[0]) is str else ''
    if first.lower() in ('off', 'on', 'query', 'error'):
        return None
    rest = list(a[1:])
    if rest and re.match(r'^[A-Za-z][\w-]*(:[\w-]+)+$', first) and type(rest[0]) is str:
        first = _s(rest[0]); rest = rest[1:]
    _warn(_sprintf(first, rest) if (rest or '%' in first or '\\' in first) else first)
    return None
@bi('assert')
def _b_assert(cond, *a, nargout=1):
    if not _t(cond):
        if a:
            _b_error(*a)
        raise MError('Assertion failed.')
    return None
@bi('MException')
def _b_MException(ident, msg, *a, nargout=1):
    return MStruct({'identifier': _s(ident), 'message': _sprintf(_s(msg), list(a)), 'stack': MStruct()})
@bi('rethrow', 'throw')
def _b_rethrow(e, nargout=1):
    raise MError(_s(e.f.get('message', '')), _s(e.f.get('identifier', '')))
@bi('lasterr')
def _b_lasterr(nargout=1): return _LASTERR[0]
_TIC = [time.time()]
@bi('tic')
def _b_tic(nargout=1):
    _TIC[0] = time.time()
    return float(int(_TIC[0] * 1e6)) if nargout >= 1 and nargout != 0 and False else None
@bi('toc')
def _b_toc(t0=None, nargout=1):
    el = time.time() - (_TIC[0] if t0 is None else _f(t0) / 1e6)
    if nargout == 0:
        _out('Elapsed time is %.6f seconds.\n' % el); return None
    return el
@bi('clock')
def _b_clock(nargout=1):
    t = time.localtime(); return np.array([[t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec + (time.time() % 1)]], dtype=float)
@bi('cputime', 'now')
def _b_cputime(nargout=1): return time.time()
@bi('datestr')
def _b_datestr(*a, nargout=1): return time.strftime('%d-%b-%Y %H:%M:%S')
@bi('pause')
def _b_pause(t=None, nargout=1):
    _flush_figs()
    if t is not None and type(t) is not str:
        dt = min(_f(t), 3.0)
        end = time.time() + max(dt, 0.0)
        while time.time() < end:
            pass
    return None
@bi('input', 'keyboard', 'inputdlg', 'ginput', 'uiwait', 'waitforbuttonpress')
def _b_input(*a, nargout=1):
    raise MError('Interactive input (input/keyboard) is not available in this browser simulator. Assign the value directly in your script instead.')
@bi('exist')
def _b_exist(name, *a, nargout=1):
    n = _s(name)
    if n in _CURV[-1] or n in _BASE: return 1.0
    if n in _UF or n in _SC: return 2.0
    if n in _BI: return 5.0
    if n in _FS: return 2.0
    return 0.0
_CURV = [_BASE]
@bi('isvarname')
def _b_isvarname(s, nargout=1): return bool(re.match(r'^[A-Za-z]\w{0,62}$', _s(s)))
@bi('clear', 'clearvars')
def _b_clear(*a, nargout=1):
    names = [_s(x) for x in a]
    if not names or any(n in ('all', '-all', 'variables', '-v') for n in names):
        _BASE.clear()
        if any(n in ('all', '-all') for n in names): _G.clear()
        return None
    if names and names[0] in ('functions', 'classes', 'global', '-global'):
        if names[0] in ('global', '-global'): _G.clear()
        return None
    for n in names:
        if '*' in n:
            pat = re.compile('^' + re.escape(n).replace('\\*', '.*') + '$')
            for k in list(_BASE):
                if pat.match(k): del _BASE[k]
        else:
            _BASE.pop(n, None)
    return None
@bi('clc', 'home')
def _b_clc(nargout=1):
    _EMIT[0]('clc', '')
    return None
@bi('who')
def _b_who(nargout=1):
    names = sorted(k for k in _BASE)
    if nargout >= 1 and nargout != 0:
        c = np.empty((len(names), 1), dtype=object)
        for i, k in enumerate(names): c[i, 0] = k
        return MCell(c)
    _out('\nYour variables are:\n\n' + '  '.join(names) + '\n\n')
    return None
@bi('whos')
def _b_whos(nargout=1):
    rows = []
    for k in sorted(_BASE):
        v = _BASE[k]
        rows.append((k, _szstr(_shape(v)), _bytes(v), _class(v)))
    w = max([len(r[0]) for r in rows] + [4])
    s = '  ' + 'Name'.ljust(w) + '      Size            Bytes  Class\n\n'
    for r in rows:
        s += '  ' + r[0].ljust(w) + '      ' + r[1].ljust(12) + str(r[2]).rjust(9) + '  ' + r[3] + '\n'
    _out(s + '\n')
    return None
def _bytes(v):
    t = type(v)
    if t is float or t is int: return 8
    if t is bool: return 1
    if t is complex: return 16
    if t is str: return 2 * len(v)
    if t is np.ndarray: return int(v.nbytes) if v.dtype != object else 0
    if t is MCell: return sum(_bytes(x) for x in v.a.ravel()) + 112 * v.a.size
    if t is MStruct: return sum(_bytes(x) for x in v.f.values()) + 176 * len(v.f)
    return 32
@bi('format')
def _b_format(*a, nargout=1):
    m = _s(a[0]) if a else 'short'
    ml = m.lower()
    if ml in ('short', 'long', 'shortg', 'longg', 'shorte', 'longe'):
        _FMT['mode'] = ml
    elif ml == 'compact' or ml == 'loose':
        _FMT['compact'] = ml == 'compact'
    return None
@bi('help', 'doc', 'lookfor')
def _b_help(*a, nargout=1):
    _EMIT[0]('help', _s(a[0]) if a else '')
    return None
_ENGINE_KIND = ['Pyodide/WebAssembly']
@bi('version')
def _b_version(*a, nargout=1): return '9.14 (EconLab simulator, NumPy/SciPy engine)'
@bi('ver')
def _b_ver(*a, nargout=1):
    import scipy
    _out('-----------------------------------------------------------------\nEconLab (a free learning tool; results for reference only)\nEngine: Python %s, NumPy %s, SciPy %s (%s)\n-----------------------------------------------------------------\n' % (sys.version.split()[0], np.__version__, scipy.__version__, _ENGINE_KIND[0]))
@bi('computer')
def _b_computer(*a, nargout=1): return 'WASM'
@bi('ispc')
def _b_ispc(nargout=1): return False
@bi('isunix')
def _b_isunix(nargout=1): return True
@bi('ismac')
def _b_ismac(nargout=1): return False
@bi('usejava')
def _b_usejava(*a, nargout=1): return False
@bi('isdeployed')
def _b_isdeployed(nargout=1): return False
@bi('pwd', 'cd')
def _b_pwd(*a, nargout=1): return '/EconLab Drive'
@bi('fullfile')
def _b_fullfile(*a, nargout=1): return '/'.join(_s(x).strip('/') for x in a if _s(x))
@bi('fileparts')
def _b_fileparts(p, nargout=1):
    p = _s(p)
    d, f = os.path.split(p)
    n, e = os.path.splitext(f)
    return (d, n, e)[:max(nargout, 1)] if nargout > 1 else d

# ============================================================ statistics distributions
def _sp_stats():
    from scipy import stats
    return stats
@bi('normpdf')
def _b_normpdf(x, mu=0.0, s=1.0, nargout=1): return _r(np.asarray(_sp_stats().norm.pdf(_n(x), _n(mu), _n(s))))
@bi('normcdf')
def _b_normcdf(x, mu=0.0, s=1.0, *o, nargout=1):
    st = _sp_stats()
    if o and type(o[0]) is str and o[0] == 'upper':
        return _r(np.asarray(st.norm.sf(_n(x), _n(mu), _n(s))))
    return _r(np.asarray(st.norm.cdf(_n(x), _n(mu), _n(s))))
@bi('norminv')
def _b_norminv(p, mu=0.0, s=1.0, nargout=1): return _r(np.asarray(_sp_stats().norm.ppf(_n(p), _n(mu), _n(s))))
@bi('lognpdf')
def _b_lognpdf(x, mu=0.0, s=1.0, nargout=1): return _r(np.asarray(_sp_stats().lognorm.pdf(_n(x), _n(s), scale=np.exp(_n(mu)))))
@bi('logncdf')
def _b_logncdf(x, mu=0.0, s=1.0, nargout=1): return _r(np.asarray(_sp_stats().lognorm.cdf(_n(x), _n(s), scale=np.exp(_n(mu)))))
@bi('tpdf')
def _b_tpdf(x, v, nargout=1): return _r(np.asarray(_sp_stats().t.pdf(_n(x), _n(v))))
@bi('tcdf')
def _b_tcdf(x, v, nargout=1): return _r(np.asarray(_sp_stats().t.cdf(_n(x), _n(v))))
@bi('tinv')
def _b_tinv(p, v, nargout=1): return _r(np.asarray(_sp_stats().t.ppf(_n(p), _n(v))))
@bi('chi2pdf')
def _b_chi2pdf(x, v, nargout=1): return _r(np.asarray(_sp_stats().chi2.pdf(_n(x), _n(v))))
@bi('chi2cdf')
def _b_chi2cdf(x, v, nargout=1): return _r(np.asarray(_sp_stats().chi2.cdf(_n(x), _n(v))))
@bi('chi2inv')
def _b_chi2inv(p, v, nargout=1): return _r(np.asarray(_sp_stats().chi2.ppf(_n(p), _n(v))))
@bi('fcdf')
def _b_fcdf(x, a, b, nargout=1): return _r(np.asarray(_sp_stats().f.cdf(_n(x), _n(a), _n(b))))
@bi('finv')
def _b_finv(p, a, b, nargout=1): return _r(np.asarray(_sp_stats().f.ppf(_n(p), _n(a), _n(b))))
@bi('unifpdf')
def _b_unifpdf(x, a=0.0, b=1.0, nargout=1): return _r(np.asarray(_sp_stats().uniform.pdf(_n(x), _n(a), _minus(b, a))))
@bi('unifcdf')
def _b_unifcdf(x, a=0.0, b=1.0, nargout=1): return _r(np.asarray(_sp_stats().uniform.cdf(_n(x), _n(a), _minus(b, a))))
@bi('exppdf')
def _b_exppdf(x, mu=1.0, nargout=1): return _r(np.asarray(_sp_stats().expon.pdf(_n(x), scale=_n(mu))))
@bi('expcdf')
def _b_expcdf(x, mu=1.0, nargout=1): return _r(np.asarray(_sp_stats().expon.cdf(_n(x), scale=_n(mu))))
@bi('gampdf')
def _b_gampdf(x, a, b=1.0, nargout=1): return _r(np.asarray(_sp_stats().gamma.pdf(_n(x), _n(a), scale=_n(b))))
@bi('gamcdf')
def _b_gamcdf(x, a, b=1.0, nargout=1): return _r(np.asarray(_sp_stats().gamma.cdf(_n(x), _n(a), scale=_n(b))))
@bi('betapdf')
def _b_betapdf(x, a, b, nargout=1): return _r(np.asarray(_sp_stats().beta.pdf(_n(x), _n(a), _n(b))))
@bi('betacdf')
def _b_betacdf(x, a, b, nargout=1): return _r(np.asarray(_sp_stats().beta.cdf(_n(x), _n(a), _n(b))))
@bi('mvnpdf')
def _b_mvnpdf(x, mu=None, S=None, nargout=1):
    X = _na(x); d = X.shape[1]
    mu = np.zeros(d) if mu is None else _flat(mu)
    S = np.eye(d) if S is None else _na(S)
    return _r(np.asarray(_sp_stats().multivariate_normal.pdf(X, mu, S)).reshape(-1, 1))

# ============================================================ optimisation
def _opts(o):
    d = {}
    if type(o) is MStruct:
        for k, v in o.f.items():
            d[k.lower()] = v
    syn = {'functiontolerance': 'tolfun', 'optimalitytolerance': 'tolfun', 'steptolerance': 'tolx',
           'maxiterations': 'maxiter', 'maxfunctionevaluations': 'maxfunevals', 'specifyobjectivegradient': 'gradobj',
           'constrainttolerance': 'tolcon'}
    for k, v in list(d.items()):
        if k in syn:
            d[syn[k]] = v
    return d

def _getopt(d, k, default):
    v = d.get(k)
    if v is None or (type(v) is np.ndarray and v.size == 0):
        return default
    return v

@bi('optimset', 'optimoptions', 'odeset', 'optimget')
def _b_optimset(*a, nargout=1):
    a = list(a)
    S = MStruct()
    if a and type(a[0]) is MStruct:
        S = MStruct(a[0].f); a = a[1:]
    elif a and type(a[0]) is str and len(a) % 2 == 1:
        S.f['SolverName'] = a[0]; a = a[1:]
    elif a and type(a[0]) is MFunc:
        a = a[1:]
    for k in range(0, len(a) - 1, 2):
        S.f[_s(a[k])] = a[k + 1]
    return S

def _display_level(o, default='final'):
    v = o.get('display', default)
    return _s(v).lower() if type(v) is str else default

def _vecfun(fun, shp, nout=1):
    def F(z):
        x = _r(np.asarray(z, dtype=float).reshape(shp, order='F'))
        return _callf(fun, x, nargout=nout)
    return F

def _output_struct(**kw):
    return MStruct({k: (float(v) if isinstance(v, (int, np.integer)) else v) for k, v in kw.items()})

@bi('fsolve')
def _b_fsolve(fun, x0, opts=None, *rest, nargout=1):
    from scipy import optimize
    X0 = _na(x0).astype(float)
    shp = X0.shape
    o = _opts(opts)
    disp = _display_level(o, 'final')
    tolf = _f(_getopt(o, 'tolfun', 1e-6))
    tolx = _f(_getopt(o, 'tolx', 1e-6))
    maxfev = _i(_getopt(o, 'maxfunevals', 100 * X0.size))
    maxit = _i(_getopt(o, 'maxiter', 400))
    F0 = _vecfun(fun, shp)
    nfev = [0]
    def F(z):
        nfev[0] += 1
        r = _na(F0(z)).ravel(order='F').astype(float) if not np.iscomplexobj(_na(F0(z))) else None
        if r is None:
            raise MError('fsolve requires the objective function to return real values.')
        return r
    f0 = F(X0.ravel(order='F'))
    if not np.all(np.isfinite(f0)):
        raise MError('Objective function is returning undefined values at initial point. fsolve cannot continue.')
    z0 = X0.ravel(order='F')
    if f0.size == z0.size:
        sol = optimize.root(F, z0, method='hybr', options={'xtol': min(tolx, 1.49012e-08), 'maxfev': max(maxfev, 200 * (z0.size + 1))})
        if not sol.success or np.sum(F(sol.x) ** 2) > tolf:
            sol2 = optimize.root(F, z0, method='lm', options={'xtol': 1e-12, 'ftol': 1e-14, 'maxiter': max(maxfev, 1000)})
            if np.sum(F(sol2.x) ** 2) < np.sum(F(sol.x) ** 2):
                sol = sol2
        x = sol.x
    else:
        sol = optimize.least_squares(F, z0, method='lm' if f0.size >= z0.size else 'trf', xtol=1e-12, ftol=1e-14, max_nfev=max(maxfev, 1000))
        x = sol.x
    fv = F(x)
    ss = float(np.sum(fv ** 2))
    if not np.all(np.isfinite(fv)):
        ef = -3.0
    elif ss <= tolf:
        ef = 1.0
    elif ss <= math.sqrt(tolf):
        ef = 3.0 if False else 1.0 if ss < 1e-10 else 3.0
    else:
        ef = -2.0
    if disp not in ('off', 'none'):
        if ef > 0 and ef != 3.0:
            _out('\nEquation solved.\n\nfsolve completed because the vector of function values is near zero\nas measured by the value of the function tolerance, and\nthe problem appears regular as measured by the gradient.\n\n')
        elif ef == 3.0:
            _out('\nEquation solved, inaccuracy possible.\n\nThe vector of function values is near zero, as measured by the value\nof the function tolerance. However, the last step was ineffective.\n\n')
        else:
            _out('\nNo solution found.\n\nfsolve stopped because the problem appears regular as measured by the gradient,\nbut the vector of function values is not near zero as measured by the\nvalue of the function tolerance.\n\n')
    xr = _r(x.reshape(shp, order='F'))
    fr = _r(np.asarray(F0(x)))
    out = (xr, fr, ef, _output_struct(iterations=float(getattr(sol, 'nit', 0) or 0), funcCount=float(nfev[0]), algorithm='trust-region (MINPACK hybrd / Levenberg-Marquardt)', message=str(getattr(sol, 'message', ''))))
    return out[:nargout] if nargout > 1 else xr

@bi('fzero')
def _b_fzero(fun, x0, opts=None, *rest, nargout=1):
    from scipy import optimize
    o = _opts(opts)
    disp = _display_level(o, 'notify')
    nf = [0]
    def f(x):
        nf[0] += 1
        v = _callf(fun, float(x))
        v = _n(v)
        if type(v) is np.ndarray:
            if v.size != 1: raise MError('FUN must return a scalar value.')
            v = v.reshape(-1)[0]
        if type(v) is complex or isinstance(v, complex):
            raise MError('Function values encountered during search must be real.')
        return float(v)
    X0 = _flat(x0)
    if X0.size == 2:
        a, b = float(X0[0]), float(X0[1])
        fa, fb = f(a), f(b)
        if not (np.isfinite(fa) and np.isfinite(fb)):
            raise MError('Function values at interval endpoints must be finite and real.')
        if fa == 0: return _fz_out(a, 0.0, 1.0, nargout, nf)
        if fb == 0: return _fz_out(b, 0.0, 1.0, nargout, nf)
        if np.sign(fa) == np.sign(fb):
            raise MError('The function values at the interval endpoints must differ in sign.')
    else:
        x = float(X0[0])
        fx = f(x)
        if fx == 0: return _fz_out(x, 0.0, 1.0, nargout, nf)
        if not np.isfinite(fx):
            raise MError('Function value at starting guess must be finite and real.')
        dx = x / 50 if x != 0 else 1 / 50
        found = False
        a, b, fa, fb = x, x, fx, fx
        for _ in range(200):
            dx *= math.sqrt(2)
            a = x - dx; fa = f(a)
            if not np.isfinite(fa):
                return _fz_fail(disp, 'Exiting fzero: aborting search for an interval containing a sign change\n    because NaN or Inf function value encountered during search.\n(Function value at %g is %g.)\nCheck function or try again with a different starting value.\n' % (a, fa), -3.0, nargout, nf)
            if np.sign(fa) != np.sign(fx): b, fb = x, fx; found = True; break
            b = x + dx; fb = f(b)
            if not np.isfinite(fb):
                return _fz_fail(disp, 'Exiting fzero: aborting search for an interval containing a sign change\n    because NaN or Inf function value encountered during search.\n(Function value at %g is %g.)\nCheck function or try again with a different starting value.\n' % (b, fb), -3.0, nargout, nf)
            if np.sign(fb) != np.sign(fx): a, fa = x, fx; found = True; break
        if not found:
            return _fz_fail(disp, 'Exiting fzero: aborting search for an interval containing a sign change\n    because no sign change is detected during search.\nFunction may not have a root.\n', -6.0, nargout, nf)
    tolx = _f(_getopt(o, 'tolx', np.finfo(float).eps))
    r = optimize.brentq(f, min(a, b), max(a, b), xtol=max(tolx, 1e-300), rtol=4 * np.finfo(float).eps, maxiter=500)
    return _fz_out(r, f(r), 1.0, nargout, nf)

def _fz_fail(disp, msg, ef, nargout, nf):
    if disp not in ('off', 'none'):
        _out('\n' + msg + '\n')
    return _fz_out(math.nan, math.nan, ef, nargout, nf)

def _fz_out(x, fv, ef, nargout, nf):
    out = (x, fv, ef, _output_struct(funcCount=float(nf[0]), algorithm='bisection, interpolation'))
    return out[:nargout] if nargout > 1 else x

def _scalar_obj(fun, shp, counter=None):
    F0 = _vecfun(fun, shp)
    def f(z):
        if counter is not None: counter[0] += 1
        v = _n(F0(z))
        if type(v) is np.ndarray:
            if v.size != 1: raise MError('Objective function must return a scalar value.')
            v = v.reshape(-1)[0]
        if type(v) is complex or isinstance(v, (complex, np.complexfloating)):
            v = complex(v)
            if v.imag != 0: raise MError('Objective function must return a real scalar value.')
            v = v.real
        return float(v)
    return f

@bi('fminsearch')
def _b_fminsearch(fun, x0, opts=None, *rest, nargout=1):
    from scipy import optimize
    X0 = _na(x0).astype(float); shp = X0.shape
    o = _opts(opts)
    n = X0.size
    nf = [0]
    f = _scalar_obj(fun, shp, nf)
    tolx = _f(_getopt(o, 'tolx', 1e-4)); tolf = _f(_getopt(o, 'tolfun', 1e-4))
    maxit = _i(_getopt(o, 'maxiter', 200 * n)); maxfev = _i(_getopt(o, 'maxfunevals', 200 * n))
    z0 = X0.ravel(order='F')
    # MATLAB initial simplex: 5% perturbation, 0.00025 for zero components
    sim = [z0.copy()]
    for k in range(n):
        y = z0.copy()
        y[k] = (1.05 * y[k]) if y[k] != 0 else 0.00025
        sim.append(y)
    res = optimize.minimize(f, z0, method='Nelder-Mead',
                            options={'xatol': tolx, 'fatol': tolf, 'maxiter': maxit, 'maxfev': maxfev, 'initial_simplex': np.array(sim), 'adaptive': False})
    ef = 1.0 if res.success else 0.0
    disp = _display_level(o, 'notify')
    if ef == 0 and disp not in ('off', 'none'):
        if res.nit >= maxit:
            _out('\nExiting: Maximum number of iterations has been exceeded\n         - increase MaxIter option.\n         Current function value: %f \n\n' % res.fun)
        else:
            _out('\nExiting: Maximum number of function evaluations has been exceeded\n         - increase MaxFunEvals option.\n         Current function value: %f \n\n' % res.fun)
    elif disp in ('final', 'iter'):
        _out('\nOptimization terminated:\n the current x satisfies the termination criteria using OPTIONS.TolX of %e \n and F(X) satisfies the convergence criteria using OPTIONS.TolFun of %e \n\n' % (tolx, tolf))
    x = _r(res.x.reshape(shp, order='F'))
    out = (x, float(res.fun), ef, _output_struct(iterations=float(res.nit), funcCount=float(res.nfev), algorithm='Nelder-Mead simplex direct search', message=str(res.message)))
    return out[:nargout] if nargout > 1 else x

@bi('fminunc')
def _b_fminunc(fun, x0, opts=None, *rest, nargout=1):
    from scipy import optimize
    X0 = _na(x0).astype(float); shp = X0.shape
    o = _opts(opts)
    nf = [0]
    usegrad = _t(_getopt(o, 'gradobj', False)) if type(_getopt(o, 'gradobj', False)) is not str else _getopt(o, 'gradobj', 'off') == 'on'
    if usegrad:
        F2 = _vecfun(fun, shp, 2)
        def fg(z):
            nf[0] += 1
            v, g = _multi(F2(z), 2)
            return _f(v), _flat(g)
        res = optimize.minimize(fg, X0.ravel(order='F'), jac=True, method='BFGS', options={'gtol': _f(_getopt(o, 'tolfun', 1e-6)), 'maxiter': _i(_getopt(o, 'maxiter', 400))})
    else:
        f = _scalar_obj(fun, shp, nf)
        res = optimize.minimize(f, X0.ravel(order='F'), method='BFGS', options={'gtol': _f(_getopt(o, 'tolfun', 1e-6)), 'maxiter': _i(_getopt(o, 'maxiter', 400))})
    disp = _display_level(o, 'final')
    gnorm = float(np.max(np.abs(res.jac))) if getattr(res, 'jac', None) is not None else 0.0
    ef = 1.0 if res.success or gnorm < 1e-5 else 0.0
    if disp not in ('off', 'none'):
        if ef > 0:
            _out('\nLocal minimum found.\n\nOptimization completed because the size of the gradient is less than\nthe value of the optimality tolerance.\n\n')
        else:
            _out('\nSolver stopped prematurely.\n\nfminunc stopped because it exceeded the iteration limit or could not make progress.\n\n')
    x = _r(res.x.reshape(shp, order='F'))
    out = (x, float(res.fun), ef, _output_struct(iterations=float(res.nit), funcCount=float(res.nfev), algorithm='quasi-newton (BFGS)', firstorderopt=gnorm), _r(np.asarray(getattr(res, 'jac', np.zeros(X0.size))).reshape(shp, order='F')), _r(getattr(res, 'hess_inv', np.eye(X0.size))))
    return out[:nargout] if nargout > 1 else x

def _empty(v):
    return v is None or (type(v) is np.ndarray and v.size == 0)

@bi('fmincon')
def _b_fmincon(fun, x0, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, nonlcon=None, opts=None, *rest, nargout=1):
    from scipy import optimize
    X0 = _na(x0).astype(float); shp = X0.shape; n = X0.size
    o = _opts(opts)
    nf = [0]
    f = _scalar_obj(fun, shp, nf)
    cons = []
    if not _empty(A):
        Am = _na(A); bm = _flat(b)
        cons.append({'type': 'ineq', 'fun': lambda z, Am=Am, bm=bm: bm - Am @ z, 'jac': lambda z, Am=Am: -Am})
    if not _empty(Aeq):
        Ae = _na(Aeq); be = _flat(beq)
        cons.append({'type': 'eq', 'fun': lambda z, Ae=Ae, be=be: Ae @ z - be, 'jac': lambda z, Ae=Ae: Ae})
    if not _empty(nonlcon) and type(nonlcon) is not np.ndarray:
        NC = _vecfun(nonlcon, shp, 2)
        cache = {}
        def nc(z):
            key = z.tobytes()
            if key not in cache:
                cache.clear()
                c, ceq = _multi(NC(z), 2)
                cache[key] = (_flat(c) if not _empty(c) else np.zeros(0), _flat(ceq) if not _empty(ceq) else np.zeros(0))
            return cache[key]
        c0, ceq0 = nc(X0.ravel(order='F'))
        if c0.size: cons.append({'type': 'ineq', 'fun': lambda z: -nc(z)[0]})
        if ceq0.size: cons.append({'type': 'eq', 'fun': lambda z: nc(z)[1]})
    bounds = None
    if not _empty(lb) or not _empty(ub):
        L = _flat(lb) if not _empty(lb) else np.full(n, -np.inf)
        U = _flat(ub) if not _empty(ub) else np.full(n, np.inf)
        if L.size == 1 and n > 1: L = np.full(n, L[0])
        if U.size == 1 and n > 1: U = np.full(n, U[0])
        bounds = [(None if not np.isfinite(l) else float(l), None if not np.isfinite(u) else float(u)) for l, u in zip(L, U)]
    z0 = X0.ravel(order='F')
    if bounds is not None:
        z0 = np.array([min(max(v, lo if lo is not None else -np.inf), hi if hi is not None else np.inf) for v, (lo, hi) in zip(z0, bounds)])
    tol = _f(_getopt(o, 'tolfun', 1e-6))
    res = optimize.minimize(f, z0, method='SLSQP', bounds=bounds, constraints=cons, options={'ftol': min(tol, 1e-10), 'maxiter': max(_i(_getopt(o, 'maxiter', 1000)), 200)})
    feas = True
    for c in cons:
        v = c['fun'](res.x)
        if c['type'] == 'ineq' and np.any(v < -1e-6): feas = False
        if c['type'] == 'eq' and np.any(np.abs(v) > 1e-6): feas = False
    if not (res.success and feas):
        try:
            res2 = optimize.minimize(f, z0, method='trust-constr', bounds=optimize.Bounds(*zip(*[(lo if lo is not None else -np.inf, hi if hi is not None else np.inf) for lo, hi in bounds])) if bounds else None,
                                     constraints=[optimize.NonlinearConstraint(c['fun'], 0, np.inf if c['type'] == 'ineq' else 0) for c in cons], options={'maxiter': 3000, 'gtol': 1e-9, 'xtol': 1e-12})
            feas2 = all((np.all(c['fun'](res2.x) >= -1e-6) if c['type'] == 'ineq' else np.all(np.abs(c['fun'](res2.x)) <= 1e-6)) for c in cons)
            if feas2 and (not feas or res2.fun < res.fun):
                res = res2; feas = feas2; res.success = True
        except Exception:
            pass
    ef = 1.0 if (res.success and feas) else (-2.0 if not feas else 0.0)
    disp = _display_level(o, 'final')
    if disp not in ('off', 'none'):
        if ef > 0:
            _out('\nLocal minimum found that satisfies the constraints.\n\nOptimization completed because the objective function is non-decreasing in \nfeasible directions, to within the value of the optimality tolerance,\nand constraints are satisfied to within the value of the constraint tolerance.\n\n')
        elif ef == -2:
            _out('\nConverged to an infeasible point.\n\nfmincon stopped because the size of the current step is less than\nthe value of the step size tolerance but constraints are not\nsatisfied to within the value of the constraint tolerance.\n\n')
        else:
            _out('\nSolver stopped prematurely.\n\nfmincon stopped because it exceeded the iteration limit.\n\n')
    x = _r(res.x.reshape(shp, order='F'))
    out = (x, float(res.fun), ef, _output_struct(iterations=float(getattr(res, 'nit', 0) or 0), funcCount=float(nf[0]), algorithm='sqp (SLSQP)', message=str(res.message)), MStruct())
    return out[:nargout] if nargout > 1 else x

@bi('fminbnd')
def _b_fminbnd(fun, a, b, opts=None, nargout=1):
    from scipy import optimize
    o = _opts(opts)
    nf = [0]
    f = _scalar_obj(fun, (1, 1), nf)
    res = optimize.minimize_scalar(lambda z: f(np.array([z])), bounds=(_f(a), _f(b)), method='bounded', options={'xatol': _f(_getopt(o, 'tolx', 1e-4)), 'maxiter': _i(_getopt(o, 'maxiter', 500))})
    out = (float(res.x), float(res.fun), 1.0 if res.success else 0.0, _output_struct(iterations=float(res.nit), funcCount=float(res.nfev), algorithm='golden section search, parabolic interpolation'))
    return out[:nargout] if nargout > 1 else float(res.x)

@bi('lsqnonlin')
def _b_lsqnonlin(fun, x0, lb=None, ub=None, opts=None, *rest, nargout=1):
    from scipy import optimize
    X0 = _na(x0).astype(float); shp = X0.shape
    F0 = _vecfun(fun, shp)
    F = lambda z: _flat(F0(z))
    L = _flat(lb) if not _empty(lb) else -np.inf
    U = _flat(ub) if not _empty(ub) else np.inf
    res = optimize.least_squares(F, X0.ravel(order='F'), bounds=(L, U), xtol=1e-10, ftol=1e-12)
    disp = _display_level(_opts(opts), 'final')
    if disp not in ('off', 'none'):
        _out('\nLocal minimum possible.\n\nlsqnonlin stopped because the final change in the sum of squares relative to \nits initial value is less than the value of the function tolerance.\n\n')
    x = _r(res.x.reshape(shp, order='F'))
    out = (x, float(np.sum(res.fun ** 2)), _r(res.fun.reshape(-1, 1)), float(max(res.status, 0)), _output_struct(funcCount=float(res.nfev)))
    return out[:nargout] if nargout > 1 else x
@bi('lsqcurvefit')
def _b_lsqcurvefit(fun, x0, xdata, ydata, lb=None, ub=None, opts=None, *rest, nargout=1):
    Y = _flat(ydata)
    def resid(p, nargout=1):
        return _r(_flat(_callf(fun, p, xdata)) - Y)
    return _b_lsqnonlin(MFunc(resid, '@resid'), x0, lb, ub, opts if opts is not None else MStruct({'Display': 'final'}), nargout=nargout)
@bi('linprog')
def _b_linprog(f, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, opts=None, nargout=1):
    from scipy import optimize
    c = _flat(f); n = c.size
    L = _flat(lb) if not _empty(lb) else np.full(n, -np.inf)
    U = _flat(ub) if not _empty(ub) else np.full(n, np.inf)
    res = optimize.linprog(c, A_ub=None if _empty(A) else _na(A), b_ub=None if _empty(b) else _flat(b),
                           A_eq=None if _empty(Aeq) else _na(Aeq), b_eq=None if _empty(beq) else _flat(beq),
                           bounds=list(zip([None if not np.isfinite(v) else v for v in L], [None if not np.isfinite(v) else v for v in U])), method='highs')
    if res.status == 0:
        _out('\nOptimal solution found.\n\n')
        x = _r(res.x.reshape(-1, 1)); fv = float(res.fun); ef = 1.0
    else:
        _out('\nNo feasible solution found.\n\n') if res.status == 2 else _out('\nProblem is unbounded.\n\n')
        x = np.zeros((0, 0)); fv = np.zeros((0, 0)); ef = -2.0 if res.status == 2 else -3.0
    out = (x, fv, ef, _output_struct(message=str(res.message)))
    return out[:nargout] if nargout > 1 else x
@bi('quadprog')
def _b_quadprog(H, f, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, x0=None, opts=None, nargout=1):
    Hm = _na(H); fv = _flat(f) if not _empty(f) else np.zeros(Hm.shape[0])
    n = Hm.shape[0]
    obj = MFunc(lambda x, nargout=1: float(0.5 * _flat(x) @ Hm @ _flat(x) + fv @ _flat(x)), '@quad')
    z0 = np.zeros((n, 1)) if _empty(x0) else _na(x0)
    r = _b_fmincon(obj, z0, A, b, Aeq, beq, lb, ub, None, MStruct({'Display': 'off'}), nargout=4)
    x, fval, ef = r[0], r[1], r[2]
    _out('\nMinimum found that satisfies the constraints.\n\n')
    out = (x, fval, ef, r[3])
    return out[:nargout] if nargout > 1 else x

# ============================================================ integration & ODEs
@bi('integral', 'quad', 'quadgk', 'quadl')
def _b_integral(fun, a, b, *opts, nargout=1):
    from scipy import integrate
    o = {}
    for k in range(0, len(opts) - 1, 2):
        if type(opts[k]) is str: o[opts[k].lower()] = opts[k + 1]
    arrv = _t(o.get('arrayvalued', False))
    abst = _f(o.get('abstol', 1e-10)); relt = _f(o.get('reltol', 1e-6))
    A, B = _f(a), _f(b)
    if arrv:
        r, err = integrate.quad_vec(lambda x: _flat(_callf(fun, float(x))), A, B, epsabs=abst, epsrel=relt)
        shape = _shape(_callf(fun, (A + B) / 2 if np.isfinite(A + B) else 0.0))
        return _r(np.asarray(r).reshape(shape, order='F'))
    def f(x):
        v = _n(_callf(fun, float(x)))
        return float(np.real(v if type(v) is not np.ndarray else v.reshape(-1)[0]))
    r, err = integrate.quad(f, A, B, epsabs=abst, epsrel=relt, limit=650)
    if err > max(abst, relt * abs(r)) * 10:
        _warn('Reached the limit on the maximum number of intervals in use.\nApproximate bound on error is %8.1e. The integral may not exist, or it may be difficult to approximate numerically to the requested accuracy.' % err)
    return float(r)
@bi('integral2', 'dblquad')
def _b_integral2(fun, xa, xb, ya, yb, *o, nargout=1):
    from scipy import integrate
    gy = (lambda x: _f(_callf(ya, x))) if type(ya) is MFunc else (lambda x: _f(ya))
    hy = (lambda x: _f(_callf(yb, x))) if type(yb) is MFunc else (lambda x: _f(yb))
    r, err = integrate.dblquad(lambda y, x: _f(_callf(fun, float(x), float(y))), _f(xa), _f(xb), gy, hy, epsabs=1e-10, epsrel=1e-6)
    return float(r)
@bi('integral3', 'triplequad')
def _b_integral3(fun, xa, xb, ya, yb, za, zb, *o, nargout=1):
    from scipy import integrate
    r, err = integrate.tplquad(lambda z, y, x: _f(_callf(fun, float(x), float(y), float(z))), _f(xa), _f(xb), _f(ya), _f(yb), _f(za), _f(zb))
    return float(r)

_ODE_METHOD = {'ode45': 'RK45', 'ode23': 'RK23', 'ode113': 'DOP853', 'ode78': 'DOP853', 'ode89': 'DOP853',
               'ode15s': 'BDF', 'ode23s': 'Radau', 'ode23t': 'Radau', 'ode23tb': 'Radau', 'ode15i': 'BDF'}

def _make_ode(name):
    def f(fun, tspan, y0, opts=None, *rest, nargout=2):
        return _ode_solve(name, fun, tspan, y0, opts, nargout)
    _BI[name] = f
for _nm in _ODE_METHOD:
    _make_ode(_nm)

def _ode_solve(name, fun, tspan, y0, opts, nargout):
    from scipy import integrate
    T = _flat(tspan)
    if T.size < 2:
        raise MError('The entries in tspan must strictly increase or decrease.')
    Y0 = _na(y0).astype(float).ravel(order='F')
    n = Y0.size
    o = _opts(opts)
    rtol = _f(_getopt(o, 'reltol', 1e-3)); atol = _getopt(o, 'abstol', 1e-6)
    atol = _flat(atol) if _numel(atol) > 1 else _f(atol)
    kw = {'rtol': rtol, 'atol': atol}
    kw['max_step'] = _f(o['maxstep']) if ('maxstep' in o and not _empty(o['maxstep'])) else 0.1 * abs(T[-1] - T[0])
    if 'initialstep' in o and not _empty(o['initialstep']): kw['first_step'] = _f(o['initialstep'])
    def F(t, y):
        v = _callf(fun, float(t), _r(y.reshape(-1, 1)))
        V = _na(v)
        if V.size != n:
            raise MError('%s: the ODE function must return a column vector of length %d (got %s).' % (name, n, _szstr(V.shape)))
        return V.ravel(order='F').astype(float) if not np.iscomplexobj(V) else V.ravel(order='F')
    events = []
    evfun = o.get('events')
    if evfun is not None and not _empty(evfun):
        ev3 = lambda t, y: _multi(_callf(evfun, float(t), _r(y.reshape(-1, 1)), nargout=3), 3)
        v0, term0, dir0 = ev3(T[0], Y0)
        nev = _numel(v0)
        termv = _flat(term0); dirv = _flat(dir0)
        for k in range(nev):
            def e(t, y, k=k): return float(_flat(ev3(t, y)[0])[k])
            e.terminal = bool(termv[k] if termv.size > k else 0)
            e.direction = float(dirv[k] if dirv.size > k else 0)
            events.append(e)
    meth = _ODE_METHOD.get(name, 'RK45')
    if T.size == 2:
        sol = integrate.solve_ivp(F, (T[0], T[-1]), Y0, method=meth, dense_output=True, events=events or None, **kw)
        ts = sol.t
        refine = 4 if name in ('ode45', 'ode78', 'ode89') else 1
        if refine > 1 and ts.size > 1:
            pts = [ts[0]]
            for k in range(ts.size - 1):
                for j in range(1, refine):
                    pts.append(ts[k] + (ts[k + 1] - ts[k]) * j / refine)
                pts.append(ts[k + 1])
            tout = np.array(pts)
            yout = sol.sol(tout).T
            yout[np.searchsorted(tout, ts[-1], side='left') if False else -1] = sol.y[:, -1]
        else:
            tout = ts; yout = sol.y.T
    else:
        sol = integrate.solve_ivp(F, (T[0], T[-1]), Y0, method=meth, t_eval=T, dense_output=True, events=events or None, **kw)
        tout = sol.t; yout = sol.y.T
        if sol.status == 1 and sol.t_events is not None:
            tes = [(te[-1], ye[-1]) for te, ye in zip(sol.t_events, sol.y_events) if len(te)]
            if tes:
                te, ye = max(tes, key=lambda p: p[0]) if T[-1] > T[0] else min(tes, key=lambda p: p[0])
                if tout.size == 0 or tout[-1] != te:
                    tout = np.append(tout, te); yout = np.vstack([yout.reshape(-1, n), ye.reshape(1, n)])
    if sol.status == -1:
        _warn('Failure at t=%e.  Unable to meet integration tolerances without reducing the step size below the smallest value allowed (%e) at time t.' % (sol.t[-1] if sol.t.size else T[0], 1e-14))
    if nargout <= 1:
        S = MStruct({'solver': name, 'extdata': MStruct(), 'x': _r(sol.t.reshape(1, -1)), 'y': _r(sol.y), 'stats': MStruct({'nsteps': float(sol.t.size - 1), 'nfevals': float(sol.nfev)})}, h=sol)
        if events:
            te = np.concatenate([np.ravel(t) for t in sol.t_events]) if sol.t_events else np.zeros(0)
            S.f['xe'] = _r(te.reshape(1, -1))
        return S
    out = [_r(tout.reshape(-1, 1)), _r(yout)]
    if nargout >= 3:
        te, ye, ie = [], [], []
        for k, (tk, yk) in enumerate(zip(sol.t_events or [], sol.y_events or [])):
            for t_, y_ in zip(tk, yk):
                te.append(t_); ye.append(y_); ie.append(k + 1.0)
        order = np.argsort(te) if te else []
        te = np.array(te)[order] if te else np.zeros(0)
        ye = np.array(ye)[order] if len(ye) else np.zeros((0, n))
        ie = np.array(ie)[order] if ie else np.zeros(0)
        out += [_r(te.reshape(-1, 1)) if te.size else np.zeros((0, 1)), _r(ye.reshape(-1, n)) if ye.size else np.zeros((0, n)), _r(ie.reshape(-1, 1)) if ie.size else np.zeros((0, 1))]
    return tuple(out[:nargout])
@bi('deval')
def _b_deval(sol, t, idx=None, nargout=1):
    if type(sol) is MStruct and sol.h is None and type(t) is MStruct:
        sol, t = t, sol
    if type(sol) is not MStruct or sol.h is None:
        raise MError('deval requires the solution structure returned by ode45(...) with one output.')
    Y = sol.h.sol(_flat(t))
    if idx is not None:
        Y = Y[(_flat(idx) - 1).astype(int)]
    return _r(Y)
@bi('odeget')
def _b_odeget(o, name, default=None, nargout=1):
    return o.f.get(_s(name), default if default is not None else np.zeros((0, 0)))

# ============================================================ file I/O (virtual folder)
_FS = {}          # name -> bytes (text files UTF-8)
_FS_DIRTY = set()
_FIDS = {}

def _fs_read_text(name):
    n = _s(name).split('/')[-1]
    if n not in _FS:
        raise MError("Unable to find or open '%s'. Check the path and filename or file permissions." % n)
    return _FS[n].decode('utf-8', errors='replace')

def _fs_write(name, data):
    n = _s(name).split('/')[-1]
    _FS[n] = data if type(data) is bytes else data.encode('utf-8')
    _FS_DIRTY.add(n)

def _parse_numeric_text(txt):
    rows = []
    for line in txt.splitlines():
        line = line.strip()
        if not line or line.startswith('%') or line.startswith('#'):
            continue
        parts = re.split(r'[,\s;\t]+', line)
        vals = []
        for p in parts:
            if p == '':
                continue
            try:
                vals.append(float(p))
            except ValueError:
                vals.append(np.nan)
        rows.append(vals)
    if not rows:
        return np.zeros((0, 0))
    # drop header rows that are entirely NaN
    while rows and all(v != v for v in rows[0]):
        rows = rows[1:]
    w = max(len(r) for r in rows)
    M = np.full((len(rows), w), np.nan)
    for i, r in enumerate(rows):
        M[i, :len(r)] = r
    return M

@bi('readmatrix', 'csvread', 'dlmread', 'importdata')
def _b_readmatrix(name, *a, nargout=1):
    return _r(_parse_numeric_text(_fs_read_text(name)))
@bi('writematrix', 'csvwrite', 'dlmwrite')
def _b_writematrix(M, name=None, *a, nargout=1):
    if type(M) is str and name is not None and type(name) is not str:
        M, name = name, M
    if name is None: name = 'matrix.txt'
    X = _arr(M)
    delim = ','
    for k in range(0, len(a) - 1, 2):
        if type(a[k]) is str and a[k].lower() == 'delimiter':
            d = _s(a[k + 1]); delim = {'tab': '\t', 'space': ' ', 'comma': ','}.get(d, d)
    lines = [delim.join(_g(float(v), 15) for v in row) for row in X]
    _fs_write(name, '\n'.join(lines) + '\n')
    return None
@bi('fopen')
def _b_fopen(name, perm='r', *a, nargout=1):
    n = _s(name).split('/')[-1]; p = _s(perm)
    if 'r' in p and n not in _FS:
        return -1.0 if nargout <= 1 else (-1.0, 'No such file or directory')
    fid = 3.0 + len(_FIDS)
    while fid in _FIDS: fid += 1
    _FIDS[fid] = {'name': n, 'mode': p, 'buf': [] if 'w' in p else [_FS.get(n, b'').decode('utf-8')], 'pos': 0}
    if 'w' in p: _fs_write(n, b'')
    return fid if nargout <= 1 else (fid, '')
def _fwrite_text(fid, s):
    h = _FIDS.get(float(fid))
    if h is None: raise MError('Invalid file identifier.  Use fopen to generate a valid file identifier.')
    if 'a' in h['mode'] or 'w' in h['mode']:
        _fs_write(h['name'], _FS.get(h['name'], b'') + s.encode('utf-8'))
@bi('fclose')
def _b_fclose(fid, nargout=1):
    if type(fid) is str: _FIDS.clear(); return 0.0
    _FIDS.pop(float(_f(fid)), None); return 0.0
@bi('fgetl', 'fgets')
def _b_fgetl(fid, nargout=1):
    h = _FIDS.get(float(_f(fid)))
    txt = _FS.get(h['name'], b'').decode('utf-8')
    lines = txt.split('\n')
    if h['pos'] >= len(lines) or (h['pos'] == len(lines) - 1 and lines[-1] == ''):
        return -1.0
    l = lines[h['pos']]; h['pos'] += 1
    return l
@bi('feof')
def _b_feof(fid, nargout=1):
    h = _FIDS.get(float(_f(fid)))
    txt = _FS.get(h['name'], b'').decode('utf-8')
    lines = txt.split('\n')
    return h['pos'] >= len(lines) or (h['pos'] == len(lines) - 1 and lines[-1] == '')
@bi('fileread')
def _b_fileread(name, nargout=1): return _fs_read_text(name)
@bi('isfile')
def _b_isfile(name, nargout=1):
    n = _s(name).replace('\\', '/')
    for pre in ('/EconLab Drive/', '/MATLAB Drive/', './'):
        if n.startswith(pre): n = n[len(pre):]
    return n in _FS
@bi('save')
def _b_save(*a, nargout=1):
    from scipy import io as sio
    args = [_s(x) for x in a]
    fname = args[0] if args else 'matlab.mat'
    if not fname.endswith('.mat') and '-ascii' not in args: fname += '.mat'
    names = [x for x in args[1:] if not x.startswith('-')]
    if '-ascii' in args:
        txt = []
        for nm in names:
            X = _arr(_BASE[nm])
            txt += ['  '.join('%.7e' % v for v in row) for row in X]
        _fs_write(fname, '\n'.join(txt) + '\n'); return None
    data = {}
    for k in (names or list(_BASE)):
        if k not in _BASE: raise MError("Variable '%s' not found." % k)
        data[k] = _to_mat(_BASE[k])
    bio = io.BytesIO()
    sio.savemat(bio, data)
    _fs_write(fname, bio.getvalue())
    return None
def _to_mat(v):
    t = type(v)
    if t is MCell:
        a = np.empty(v.a.shape, dtype=object)
        for idx, x in np.ndenumerate(v.a): a[idx] = _to_mat(x)
        return a
    if t is MStruct:
        return {k: _to_mat(x) for k, x in v.f.items()}
    if t is MFunc:
        return v.src
    if t.__name__ == 'MCat': return _to_mat(_BI['cellstr'](v))
    if t.__name__ in ('MNew', 'MDict', 'MOExpr', 'MOCon'): raise MError("Unable to save a variable of class '%s' to a .mat file in this simulator." % _class(v))
    return v
def _from_mat(v):
    if isinstance(v, np.ndarray):
        if v.dtype.names:
            if v.size == 1:
                return MStruct({k: _from_mat(v[k].reshape(-1)[0]) for k in v.dtype.names})
            return MStruct({k: _from_mat(v[k].reshape(-1)[0]) for k in v.dtype.names})
        if v.dtype == object:
            a = np.empty(v.shape if v.ndim == 2 else (1, v.size), dtype=object)
            for idx, x in np.ndenumerate(v.reshape(a.shape)): a[idx] = _from_mat(x)
            return MCell(a)
        if v.dtype.kind in 'US':
            return str(v.reshape(-1)[0]) if v.size else ''
        if v.dtype.kind in 'iu':
            v = v.astype(float)
        if v.ndim < 2:
            v = v.reshape(1, -1)
        return _r(v)
    if isinstance(v, str): return v
    return _r(np.asarray(v, dtype=float))
@bi('load')
def _b_load(*a, nargout=1):
    from scipy import io as sio
    args = [_s(x) for x in a]
    fname = args[0] if args else 'matlab.mat'
    n = fname.split('/')[-1]
    if n not in _FS and n + '.mat' in _FS: n = n + '.mat'
    if n not in _FS: raise MError("Unable to find file or directory '%s'." % fname)
    if not n.endswith('.mat') or '-ascii' in args:
        M = _r(_parse_numeric_text(_FS[n].decode('utf-8')))
        if nargout >= 1 and nargout != 0: return M
        _BASE[re.sub(r'\W', '_', n.rsplit('.', 1)[0])] = M; return None
    d = sio.loadmat(io.BytesIO(_FS[n]), squeeze_me=False)
    vars_ = {k: _from_mat(v) for k, v in d.items() if not k.startswith('__')}
    sel = [x for x in args[1:] if not x.startswith('-')]
    if sel: vars_ = {k: v for k, v in vars_.items() if k in sel}
    if nargout >= 1 and nargout != 0:
        return MStruct(vars_)
    _BASE.update(vars_)
    return None

@bi('sub2ind')
def _b_sub2ind(sz, *subs, nargout=1):
    S = [int(v) for v in _flat(sz)]
    arrs = [_na(s) for s in subs]
    shape = np.broadcast(*arrs).shape
    idx = np.zeros(shape, dtype=np.int64)
    mult = 1
    for d, a in enumerate(arrs):
        n = S[d] if d < len(S) else 1
        if d == len(arrs) - 1 and d < len(S) - 1:
            n = int(np.prod(S[d:]))
        ai = a.astype(np.int64)
        if np.any(ai < 1) or np.any(ai > n):
            raise MError('Out of range subscript.')
        idx = idx + (ai - 1) * mult
        mult *= n
    return _r((idx + 1).astype(float))
@bi('ind2sub')
def _b_ind2sub(sz, ind, nargout=1):
    S = [int(v) for v in _flat(sz)]
    I = _na(ind).astype(np.int64) - 1
    nout = max(nargout, 1)
    if nout < len(S):
        S = S[:nout - 1] + [int(np.prod(S[nout - 1:]))]
    elif nout > len(S):
        S = S + [1] * (nout - len(S))
    if np.any(I < 0) or np.any(I >= int(np.prod(S))):
        raise MError('Index out of range.')
    subs = np.unravel_index(I, S, order='F')
    out = tuple(_r(s.astype(float) + 1) for s in subs)
    return out if nout > 1 else out[0]

# ============================================================ bo sung (doi chieu voi Octave, tests/conformance)
def _nio_of(f, which):
    if type(f) is MFunc:
        src = f.src or ''
        if src.startswith('@('):
            if which == 1:
                return -1.0   # ham an danh: nargout = -1 (nhu MATLAB/Octave)
            plist = src[2:src.index(')')] if ')' in src else ''
            ps = [t.strip() for t in plist.split(',') if t.strip()]
            if ps and ps[-1] == 'varargin':
                return -float(len(ps))
            return float(len(ps))
        f = src.lstrip('@')
    if type(f) is str:
        fn = _lookup(f)
        if fn is None:
            raise MError("Unrecognized function or variable '%s'." % f)
        nio = getattr(fn, '_nio', None)
        if nio is None:
            return -1.0
        return float(nio[which])
    raise MError('Argument must be a function name or a function handle.')
@bi('nargin')
def _b_nargin(f, nargout=1): return _nio_of(f, 0)
@bi('nargout')
def _b_nargout(f, nargout=1): return _nio_of(f, 1)

@bi('ipermute')
def _b_ipermute(x, order, nargout=1):
    o = [int(v) for v in _flat(order)]
    inv = [0] * len(o)
    for k, v in enumerate(o):
        inv[v - 1] = k + 1
    return _call('permute', [x, _r(np.array([inv], dtype=float))], 1)

@bi('isspace')
def _b_isspace(s, nargout=1):
    if type(s) is not str:
        return _r(np.zeros(_shape(s), dtype=bool))
    return _r(np.array([[c in ' \t\n\r\f\v' for c in s]], dtype=bool).reshape(1, len(s)))

@bi('histc')
def _b_histc(x, edges, dim=None, nargout=1):
    """histc: n(k) dem edges(k) <= x < edges(k+1); phan tu cuoi dem x == edges(end)"""
    X = _na(x)
    E = _flat(edges).astype(float)
    if np.any(np.diff(E) < 0):
        raise MError('Edge vector must be monotonically non-decreasing.')
    if X.size == 0:
        return _r(np.zeros((1, E.size) if X.shape[0] <= 1 else (E.size, 1)))
    def cnt(v):
        v = v[~np.isnan(v)]
        n = np.zeros(E.size)
        if E.size == 0:
            return n, np.zeros(v.size)
        b = np.searchsorted(E, v, side='right') - 1
        b = np.where(v == E[-1], E.size - 1, b)
        ok = (b >= 0) & ((b < E.size - 1) | (v == E[-1]))
        np.add.at(n, b[ok], 1)
        return n, None
    isvec = X.ndim == 2 and (X.shape[0] == 1 or X.shape[1] == 1) and dim is None
    if isvec:
        n, _ = cnt(X.ravel(order='F'))
        out = n.reshape(1, -1) if X.shape[0] == 1 else n.reshape(-1, 1)
        if nargout >= 2:
            v = X.ravel(order='F')
            b = np.searchsorted(E, v, side='right') - 1
            b = np.where(v == E[-1], E.size - 1, b)
            ok = (b >= 0) & ((b < E.size - 1) | (v == E[-1]))
            idx = np.where(ok, b + 1, 0).astype(float).reshape(X.shape, order='F')
            return _r(out), _r(idx)
        return _r(out)
    ax = _dimarg(X, dim)
    Xm = np.moveaxis(X, ax, 0).reshape(X.shape[ax], -1, order='F')
    cols = [cnt(Xm[:, j])[0] for j in range(Xm.shape[1])]
    R = np.stack(cols, axis=1) if cols else np.zeros((E.size, 0))
    rest = [X.shape[k] for k in range(X.ndim) if k != ax]
    R = R.reshape([E.size] + rest, order='F')
    return _r(np.moveaxis(R, 0, ax))

_accum0 = _BI['accumarray']
@bi('accumarray')
def _b_accumarray2(subs, vals, sz=None, fun=None, fillval=None, issparse=None, nargout=1):
    """accumarray: them fillval va ham tra ve cell (ket qua la mang cell)"""
    if fun is not None and type(fun) is not MFunc and type(fun) is not str and _isempty(fun):
        fun = None
    if fillval is not None and _isempty(fillval):
        fillval = None
    if fillval is None and fun is None:
        return _accum0(subs, vals, sz, nargout=1)
    S = _na(subs).astype(int)
    if S.ndim == 2 and S.shape[0] == 1 and S.shape[1] != 2:
        S = S.reshape(-1, 1)
    v = _flat(vals)
    if v.size == 1 and S.shape[0] > 1:
        v = np.full(S.shape[0], v[0])
    if sz is None or _isempty(sz):
        shp = tuple(int(t) for t in S.max(axis=0)) if S.shape[0] else (0,)
    else:
        shp = tuple(int(t) for t in _flat(sz))
    if len(shp) == 1:
        shp = (shp[0], 1)
    lin = np.ravel_multi_index(tuple(S[:, k] - 1 for k in range(S.shape[1])) if S.shape[1] > 1 else (S[:, 0] - 1, np.zeros(S.shape[0], int)), shp, order='F')
    groups = {}
    for k, li in enumerate(lin):
        groups.setdefault(int(li), []).append(k)
    res = {}
    iscell = False
    for li, ks in groups.items():
        vv = _r(v[ks].reshape(-1, 1))
        r = _callf(fun, vv) if fun is not None else _f(np.sum(v[ks]))
        if type(r) is MCell:
            iscell = True
        res[li] = r
    if iscell:
        out = np.empty(shp, dtype=object)
        _fill_obj(out)
        for li, r in res.items():
            out[np.unravel_index(li, shp, order='F')] = r.a.flat[0] if type(r) is MCell and r.a.size == 1 else r
        return MCell(out)
    out = np.full(shp, 0.0 if fillval is None else _f(fillval))
    for li, r in res.items():
        out[np.unravel_index(li, shp, order='F')] = _f(r)
    return _r(out)

@bi('isletter')
def _b_isletter(s, nargout=1):
    if type(s) is not str:
        return _r(np.zeros(_shape(s), dtype=bool))
    return _r(np.array([[c.isalpha() for c in s]], dtype=bool).reshape(1, len(s)))
