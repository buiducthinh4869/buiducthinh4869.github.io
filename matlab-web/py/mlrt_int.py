
# =====================================================================================
# INTEGER CLASSES: int8 ... uint64 keep their class, arithmetic rounds to the nearest integer
# (halves away from zero) and saturates, as in MATLAB. Built-ins that do not know integers
# see doubles; reductions and reshaping give the integer class back.
# =====================================================================================
_INTR = {'int8': (-128, 127, np.int8), 'uint8': (0, 255, np.uint8), 'int16': (-32768, 32767, np.int16),
         'uint16': (0, 65535, np.uint16), 'int32': (-2 ** 31, 2 ** 31 - 1, np.int32), 'uint32': (0, 2 ** 32 - 1, np.uint32),
         'int64': (-2 ** 63, 2 ** 63 - 1, np.int64), 'uint64': (0, 2 ** 64 - 1, np.uint64)}

class MInt(object):
    __slots__ = ('a', 'cls')
    def __init__(self, a, cls):
        self.a = a          # 2-D numpy integer array
        self.cls = cls      # 'int32', ...

def _mif(x):
    """du lieu MInt -> mang double (complex128 neu la single phuc)"""
    return x.a.astype(np.complex128) if x.a.dtype.kind == 'c' else x.a.astype(float)

def _to_single(x):
    if type(x) is MInt:
        X = x.a
    else:
        X = np.asarray(_n(x) if type(x) is not np.ndarray or x.dtype.kind not in 'fiub' else x)
        if X.dtype.kind == 'c':
            if np.any(X.imag):
                X = X.reshape(1, 1) if X.ndim == 0 else (X.reshape(1, -1) if X.ndim == 1 else X)
                return MInt(X.astype(np.complex64), 'single')
            X = X.real
    if X.ndim == 0:
        X = X.reshape(1, 1)
    elif X.ndim == 1:
        X = X.reshape(1, -1)
    with np.errstate(over='ignore'):
        return MInt(X.astype(np.float32), 'single')

def _to_int(x, cls):
    if cls == 'single':
        return _to_single(x)
    lo, hi, dt = _INTR[cls]
    if type(x) is MInt:
        X = _mif(x) if x.cls != cls else x.a
        if X.dtype.kind == 'c':
            X = X.real
        if x.cls == cls:
            return MInt(x.a.copy(), cls)
    else:
        X = np.asarray(_n(x) if type(x) is not np.ndarray or x.dtype.kind not in 'fiub' else x)
        if X.dtype.kind == 'c':
            X = X.real
        X = X.astype(float)
    if X.ndim == 0:
        X = X.reshape(1, 1)
    elif X.ndim == 1:
        X = X.reshape(1, -1)
    R = np.sign(X) * np.floor(np.abs(X) + 0.5)
    R = np.where(np.isnan(X), 0, R)
    R = np.clip(R, lo, hi)
    if cls in ('int64', 'uint64'):
        out = np.empty(R.shape, dtype=dt)
        for idx in np.ndindex(*R.shape):
            v = R[idx]
            out[idx] = hi if v >= hi else (lo if v <= lo else int(v))
        return MInt(out, cls)
    return MInt(R.astype(dt), cls)

def _int_f(x):
    """integer array -> double array"""
    return _mif(x)

for _icls in _INTR:
    def _mkintcls(cls):
        def f(x=0.0, nargout=1):
            if type(x) is str:
                x = _n(x)
            return _to_int(x, cls)
        return f
    _BI[_icls] = _mkintcls(_icls)

@bi('intmax')
def _b_intmax(cls='int32', nargout=1):
    c = _s(cls) if type(cls) is not MInt else cls.cls
    if c not in _INTR:
        raise MError("Invalid class name '%s'." % c)
    return _to_int(float(_INTR[c][1]), c)

@bi('intmin')
def _b_intmin(cls='int32', nargout=1):
    c = _s(cls) if type(cls) is not MInt else cls.cls
    if c not in _INTR:
        raise MError("Invalid class name '%s'." % c)
    return _to_int(float(_INTR[c][0]), c)

@bi('isinteger')
def _b_isinteger(x, nargout=1):
    return type(x) is MInt and x.cls != 'single'

@bi('idivide')
def _b_idivide(a, b, opt='fix', nargout=1):
    cls = a.cls if type(a) is MInt else (b.cls if type(b) is MInt else None)
    if cls is None:
        raise MError('At least one input to idivide must be an integer.')
    A = _int_f(a) if type(a) is MInt else np.asarray(_n(a), float)
    B = _int_f(b) if type(b) is MInt else np.asarray(_n(b), float)
    q = A / B
    o = _s(opt).lower()
    q = {'fix': np.trunc, 'floor': np.floor, 'ceil': np.ceil, 'round': lambda v: np.sign(v) * np.floor(np.abs(v) + 0.5)}[o](q)
    return _to_int(q, cls)

def _bitop(fn):
    def f(a, b, *rest, nargout=1):
        cls = a.cls if type(a) is MInt else (b.cls if type(b) is MInt else None)
        A = (a.a if type(a) is MInt else np.asarray(_n(a), float)).astype(np.int64) if cls not in ('uint64',) else (a.a if type(a) is MInt else np.asarray(_n(a), float).astype(np.uint64))
        B = (b.a if type(b) is MInt else np.asarray(_n(b), float)).astype(A.dtype)
        r = fn(A, B)
        return _to_int(r.astype(float), cls) if cls else _r(np.asarray(r, dtype=float))
    return f
_BI['bitand'] = _bitop(np.bitwise_and)
_BI['bitor'] = _bitop(np.bitwise_or)
_BI['bitxor'] = _bitop(np.bitwise_xor)

_UDT = {np.int8: np.uint8, np.int16: np.uint16, np.int32: np.uint32, np.int64: np.uint64}
def _bits_u64(a):
    """(mang uint64 mau bit, lop, so bit). double/single: phai la so nguyen khong am (assumedtype uint64)."""
    cls = a.cls if type(a) is MInt else None
    if cls is None or cls == 'single':
        A = np.asarray(_n(a) if cls is None else a.a.real.astype(float), float)
        A = A.reshape(1, 1) if A.ndim == 0 else A
        if np.any(~np.isfinite(A)) or np.any(A < 0) or np.any(A != np.round(A)) or np.any(A >= 2.0 ** 64):
            raise MError('Double inputs must have integer values in the range of ASSUMEDTYPE.')
        return A.astype(np.uint64), cls, 64
    lo, hi, dt = _INTR[cls]
    if lo == 0:
        return a.a.astype(np.uint64), cls, np.iinfo(dt).bits
    return a.a.astype(dt).view(_UDT[dt]).astype(np.uint64), cls, np.iinfo(dt).bits

def _bits_back(U, cls, nbits):
    if nbits < 64:
        U = U & np.uint64((1 << nbits) - 1)
    if cls is None:
        return _r(U.astype(float))
    if cls == 'single':
        return _to_single(U.astype(float))
    lo, hi, dt = _INTR[cls]
    if lo == 0:
        return MInt(U.astype(dt), cls)
    return MInt(U.astype(_UDT[dt]).view(dt), cls)

@bi('bitshift')
def _b_bitshift(a, k, nargout=1):
    """bitshift: bit tran bi cat ("Any overflow bits are truncated"); lop co dau theo mau bit bu hai"""
    U, cls, nbits = _bits_u64(a)
    K = np.asarray(_n(k), float).astype(np.int64)
    U, K = np.broadcast_arrays(U, K)
    S = np.minimum(np.abs(K), 64).astype(np.uint64)
    big = np.abs(K) >= 64
    left = np.where(big, np.uint64(0), U << np.where(big, np.uint64(0), S))
    right = np.where(big, np.uint64(0), U >> np.where(big, np.uint64(0), S))
    r = np.where(K >= 0, left, right).astype(np.uint64)
    return _bits_back(r, cls, nbits)

@bi('bitcmp')
def _b_bitcmp(a, nargout=1):
    if type(a) is not MInt:
        raise MError('bitcmp needs an integer input in this simulator.')
    return MInt(np.invert(a.a), a.cls)

@bi('bitget')
def _b_bitget(a, bit, nargout=1):
    A = (a.a if type(a) is MInt else np.asarray(_n(a), float)).astype(np.int64)
    B = np.asarray(_n(bit), float).astype(np.int64)
    r = ((A >> (B - 1)) & 1).astype(float)
    if type(a) is MInt:  # "b is the same data type as A"
        return _to_int(r, a.cls)
    return _r(r)

def _int64lit(V, cls, text):
    """int64(<literal nguyen lon>) tao chinh xac; neu ten bi che (bien/ham nguoi dung) thi goi nhu thuong"""
    if (V is not None and cls in V) or _lookup(cls) is not _BI.get(cls):
        return _ci(V, cls, [float(text)], 1)
    lo, hi, dt = _INTR[cls]
    v = int(text)
    v = hi if v > hi else (lo if v < lo else v)
    return MInt(np.array([[v]], dtype=dt), cls)

@bi('bitset')
def _b_bitset(a, bit, v=1.0, nargout=1):
    """bitset(A, bit, V): dat bit thu 'bit' (1 = bit thap nhat) bang V; cung lop voi A"""
    U, cls, nbits = _bits_u64(a)
    B = np.asarray(_n(bit), float).astype(np.int64)
    if np.any(B < 1) or np.any(B > nbits):
        raise MError('Bit position must be between 1 and %d.' % nbits)
    Vv = np.asarray(_n(v), float) != 0
    m = np.left_shift(np.uint64(1), (B - 1).astype(np.uint64))
    r = np.where(Vv, U | m, U & ~m).astype(np.uint64)
    return _bits_back(r, cls, nbits)

@bi('cast')
def _b_cast(x, cls, *a, nargout=1):
    c = _s(cls)
    if c in _INTR:
        return _to_int(x, c)
    if c in ('double', 'single'):
        return _int_f(x) if type(x) is MInt else _BI['double'](x)
    if c == 'logical':
        return _BI['logical'](_int_f(x) if type(x) is MInt else x)
    if c == 'char':
        return _BI['char'](_int_f(x) if type(x) is MInt else x)
    raise MError("cast: unsupported class '%s'." % c)

@bi('typecast')
def _b_typecast(x, cls, nargout=1):
    c = _s(cls)
    src = x.a if type(x) is MInt else np.asarray(_n(x), dtype=float)
    dt = _INTR[c][2] if c in _INTR else (np.float64 if c == 'double' else np.float32)
    r = np.frombuffer(np.ascontiguousarray(src.ravel(order='F')).tobytes(), dtype=dt).reshape(1, -1)
    if c == 'single':
        return MInt(r.copy(), 'single')
    return MInt(r.copy(), c) if c in _INTR else _r(r.astype(float))

# ---- type hooks
_n_int0 = _n
def _n(x):
    if type(x) is MInt:
        return _mif(x)
    return _n_int0(x)

_f_int0 = _f
def _f(x):
    if type(x) is MInt:
        if x.a.size != 1:
            raise MError('Expected a scalar value.')
        return float(x.a.flat[0])
    return _f_int0(x)

_arr_int0 = _arr
def _arr(x):
    if type(x) is MInt:
        return _mif(x)
    return _arr_int0(x)

_na_int0 = _na
def _na(x):
    if type(x) is MInt:
        return _mif(x)
    return _na_int0(x)

_shape_int0 = _shape
def _shape(x):
    if type(x) is MInt:
        return x.a.shape
    return _shape_int0(x)

_class_int0 = _class
def _class(x):
    if type(x) is MInt:
        return x.cls
    return _class_int0(x)

_cp_int0 = _cp
def _cp(x):
    if type(x) is MInt:
        return MInt(x.a.copy(), x.cls)
    return _cp_int0(x)

_t_int0 = _t
def _t(x):
    if type(x) is MInt:
        return bool(x.a.size) and bool(np.all(x.a != 0))
    return _t_int0(x)

def _int_cls2(a, b):
    ca = a.cls if type(a) is MInt else None
    cb = b.cls if type(b) is MInt else None
    if ca == 'single' and cb:
        return cb
    if cb == 'single' and ca:
        return ca
    if ca and cb and ca != cb:
        raise MError('Integers can only be combined with integers of the same class, or scalar doubles.')
    return ca or cb

def _int_binop(opname, scalar_only=False):
    base = globals()[opname]
    def w(a, b):
        if type(a) is MInt or type(b) is MInt:
            cls = _int_cls2(a, b)
            if type(a) not in (MInt, float, int, bool) and not (type(a) is np.ndarray and a.dtype.kind in 'fb'):
                return base(_n(a) if type(a) is MInt else a, _n(b) if type(b) is MInt else b)
            if scalar_only and cls != 'single' and type(a) is MInt and type(b) is MInt and a.a.size > 1 and b.a.size > 1:
                raise MError('MTIMES (*) is not fully supported for integer classes. At least one argument must be scalar.')
            A = _n(a) if type(a) is MInt else a
            B = _n(b) if type(b) is MInt else b
            return _to_int(base(A, B), cls)
        return base(a, b)
    globals()[opname] = w
for _iop, _iso in (('_plus', False), ('_minus', False), ('_times', False), ('_rdiv', False), ('_ldiv', False), ('_pow', False),
                   ('_mtimes', True), ('_mrdiv', True), ('_mldiv', True), ('_mpow', True)):
    _int_binop(_iop, _iso)

_CMP_PY = {'_eq': _op.eq, '_ne': _op.ne, '_lt': _op.lt, '_le': _op.le, '_gt': _op.gt, '_ge': _op.ge}
def _cmp_obj(x):
    """mang object: so nguyen Python cho int, float Python cho double (Python so int/float chinh xac)"""
    if type(x) is MInt:
        return x.a.astype(object) if x.cls != 'single' else x.a.astype(float).astype(object)
    v = np.asarray(_n(x))
    if v.dtype.kind == 'c':
        return None
    v = v.reshape(1, 1) if v.ndim == 0 else v
    return v.astype(float).astype(object)
def _int_cmp(opname):
    base = globals()[opname]
    pyop = _CMP_PY[opname]
    def w(a, b):
        if ((type(a) is MInt and a.cls in ('int64', 'uint64')) or (type(b) is MInt and b.cls in ('int64', 'uint64'))):
            if type(a) is MInt and type(b) is MInt and a.cls == b.cls:
                try:
                    return _r(pyop(a.a, b.a))
                except ValueError:
                    raise _err_sizes(a, b)
            big = False
            for x in (a, b):
                if type(x) is MInt and x.cls in ('int64', 'uint64') and x.a.size and \
                        (int(x.a.max()) >= 2 ** 53 or int(x.a.min()) <= -2 ** 53):
                    big = True
            if big:
                A, B = _cmp_obj(a), _cmp_obj(b)
                if A is not None and B is not None:
                    try:
                        r = pyop(A, B)
                    except ValueError:
                        raise _err_sizes(a, b)
                    return _r(np.asarray(r, dtype=bool))
        if type(a) is MInt or type(b) is MInt:
            return base(_n(a) if type(a) is MInt else a, _n(b) if type(b) is MInt else b)
        return base(a, b)
    globals()[opname] = w
for _icm in ('_eq', '_ne', '_lt', '_le', '_gt', '_ge'):
    _int_cmp(_icm)

_neg_int0 = _neg
def _neg(a):
    if type(a) is MInt:
        if a.cls == 'single':
            return MInt(-a.a, 'single')
        lo, hi, dt = _INTR[a.cls]
        if lo == 0:
            return MInt(np.zeros_like(a.a), a.cls)
        return MInt(np.where(a.a == lo, np.array(hi, dtype=dt), -np.where(a.a == lo, 0, a.a)).astype(dt), a.cls)
    return _neg_int0(a)

def _int_cat(items, axis):
    if any(type(x) is str for x in items):
        conv = [_r(_mif(x)) if type(x) is MInt else x for x in items]
        return (_hcat_int0 if axis == 1 else _vcat_int0)(conv)
    ints = [x.cls for x in items if type(x) is MInt and x.cls != 'single']
    cls = ints[0] if ints else 'single'
    parts = []
    for x in items:
        if type(x) is np.ndarray and x.size == 0:
            continue
        v = _to_int(x, cls).a if type(x) is not MInt or x.cls != cls else x.a
        parts.append(v)
    try:
        return MInt(np.concatenate(parts, axis=axis), cls)
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')

_hcat_int0 = _hcat
def _hcat(items):
    if any(type(x) is MInt for x in items) and not any(type(x) in (MCell, MStruct) or type(x).__name__ == 'MStr' for x in items):
        return _int_cat(items, 1)
    return _hcat_int0(items)

_vcat_int0 = _vcat
def _vcat(items):
    if any(type(x) is MInt for x in items) and not any(type(x) in (MCell, MStruct) or type(x).__name__ == 'MStr' for x in items):
        return _int_cat(items, 0)
    return _vcat_int0(items)

_idx_int0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MInt:
        if callable(args) and type(args) is not list:
            args = args(A)
        r = _aidx(A.a, args)
        if r.ndim != 2:
            r = r.reshape(1, -1) if r.ndim < 2 else r.reshape(r.shape[0], -1)
        return MInt(r, A.cls)
    return _idx_int0(A, args, nargout)

_assign_val_int0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) is MInt:
        R = _n(rhs) if type(rhs) is MInt else rhs
        r = _assign_val_int0(_mif(A), args, R, True)
        return _to_int(r, A.cls)
    if type(rhs) is MInt and (A is None or (type(A) is np.ndarray and A.size == 0) or type(A) in (float, int)):
        r = _assign_val_int0(np.zeros((0, 0)) if A is None else A, args, _n(rhs), True)
        return _to_int(r, rhs.cls)
    if type(rhs) is MInt:
        return _assign_val_int0(A, args, _n(rhs), own)
    return _assign_val_int0(A, args, rhs, own)

_for_int0 = _for
def _for(v):
    if type(v) is MInt:
        return [MInt(v.a[:, j:j + 1], v.cls) if v.a.shape[0] > 1 else MInt(v.a[:, j:j + 1], v.cls) for j in range(v.a.shape[1])]
    return _for_int0(v)

_sw_int0 = _sw
def _sw(v, c):
    return _sw_int0(_n(v) if type(v) is MInt else v, _n(c) if type(c) is MInt else c)

def _int_str(x):
    a = x.a
    if a.size == 0:
        return ''
    cells = [[str(int(v)) for v in row] for row in a]
    w = max(len(c) for row in cells for c in row)
    return '\n'.join(''.join(c.rjust(w + 3) for c in row) for row in cells)

_dispstr_int0 = _dispstr
def _dispstr(name, x):
    if type(x) is MInt and x.cls == 'single':
        d = _r(_mif(x))
        if x.a.size == 1:
            return '%s = \n\n  single\n\n    %s\n\n' % (name, _summ_int0(d))
        txt = _dispstr_int0(name, d)
        head, sep, rest = txt.partition('\n')
        if x.a.size == 0:
            return txt
        kind = 'row vector' if x.a.shape[0] == 1 else ('column vector' if x.a.shape[1] == 1 else 'matrix')
        return head + sep + '\n  %d×%d single %s\n' % (x.a.shape[0], x.a.shape[1], kind) + rest
    if type(x) is MInt:
        if x.a.size == 1:
            return '%s = \n\n  %s\n\n%s\n\n' % (name, x.cls, _int_str(x))
        if x.a.size == 0:
            return '%s = \n\n  %d×%d empty %s matrix\n\n' % (name, x.a.shape[0], x.a.shape[1], x.cls)
        kind = 'row vector' if x.a.shape[0] == 1 else ('column vector' if x.a.shape[1] == 1 else 'matrix')
        return '%s = \n\n  %d×%d %s %s\n\n%s\n\n' % (name, x.a.shape[0], x.a.shape[1], x.cls, kind, _int_str(x))
    return _dispstr_int0(name, x)

_summ_int0 = _summ
def _summ(v, inner=False):
    if type(v) is MInt and v.cls == 'single':
        return _summ_int0(_r(_mif(v)), inner) if v.a.size == 1 else '%d×%d single' % v.a.shape
    if type(v) is MInt:
        if v.a.size == 1:
            return str(int(v.a.flat[0]))
        if v.a.size <= 10 and v.a.shape[0] == 1:
            return '[' + ' '.join(str(int(t)) for t in v.a.flat) + ']'
        return '%d×%d %s' % (v.a.shape[0], v.a.shape[1], v.cls)
    return _summ_int0(v, inner)

_ws_value_int0 = _ws_value
def _ws_value(v):
    if type(v) is MInt:
        return _summ(v)
    return _ws_value_int0(v)

_disp_int0 = _BI['disp']
@bi('disp')
def _b_disp_i(x, nargout=0):
    if type(x) is MInt and x.cls == 'single':
        return _disp_int0(_r(_mif(x)), nargout=nargout)
    if type(x) is MInt:
        _out(_int_str(x) + '\n')
        return None
    return _disp_int0(x, nargout=nargout)

# built-ins: integers go in as doubles; these give the integer class back
_INT_KEEP = set('sum cumsum prod cumprod min max abs sort unique reshape repmat transpose ctranspose fliplr flipud circshift diff mod rem round floor ceil fix sign squeeze permute ipermute cat horzcat vertcat cummax cummin'.split())
_INT_RAW = set('class isa isinteger isnumeric isfloat isreal intmax intmin idivide bitand bitor bitxor bitshift bitcmp bitget bitset randi cast typecast int8 uint8 int16 uint16 int32 uint32 int64 uint64 disp display double single numel size length isempty ndims'.split())

_call_int0 = _call
def _call(name, args, nargout=1):
    if type(args) is list and args and any(type(x) is MInt for x in args):
        f = _BI.get(name)
        if f is not None and _lookup(name) is f and name not in _INT_RAW:
            cls = next(x.cls for x in args if type(x) is MInt)
            plain = [_n(x) if type(x) is MInt else x for x in args]
            r = f(*plain, nargout=nargout)
            if name in ('sum', 'prod', 'cumsum', 'cumprod') and any(type(v) is str and v.lower() == 'double' for v in args[1:]):
                return r
            if cls == 'single' and name not in _SGL_DOUBLE and all(type(x) is not MInt or x.cls == 'single' for x in args):
                def fl(v):
                    return type(v) in (float, complex) or (type(v) is np.ndarray and v.dtype.kind in 'fc')
                if type(r) is tuple:
                    return (_to_single(r[0]) if fl(r[0]) else r[0],) + tuple(r[1:])
                if fl(r):
                    return _to_single(r)
                return r
            if name in _INT_KEEP and name not in ('sort', 'unique', 'min', 'max') or (name in ('sort', 'unique', 'min', 'max') and type(args[0]) is MInt):
                if type(r) is tuple:
                    return (_to_int(r[0], cls),) + tuple(r[1:])
                if type(r) in (float, int, bool) or (type(r) is np.ndarray and r.dtype.kind in 'fib'):
                    return _to_int(r, cls)
            return r
    return _call_int0(name, args, nargout)

def _int_raw(name, fn):
    base = _BI[name]
    def w(*a, nargout=1):
        if a and type(a[0]) is MInt:
            return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = w
_int_raw('double', lambda x, nargout=1: _r(_mif(x)))
_int_raw('isnumeric', lambda x, nargout=1: True)
_int_raw('isfloat', lambda x, nargout=1: x.cls == 'single')
_int_raw('isinteger', lambda x, nargout=1: x.cls != 'single')
_int_raw('isreal', lambda x, nargout=1: x.a.dtype.kind != 'c')
_int_raw('numel', lambda x, *a, nargout=1: float(x.a.size))
_int_raw('length', lambda x, nargout=1: float(max(x.a.shape) if x.a.size else 0))
_int_raw('isempty', lambda x, nargout=1: x.a.size == 0)
_int_raw('ndims', lambda x, nargout=1: 2.0)
_size_int0 = _BI['size']
_int_raw('size', lambda x, *a, nargout=1: _size_int0(np.empty(x.a.shape), *a, nargout=nargout))
_isa_int0 = _BI['isa']
@bi('isa')
def _b_isa_i(x, c, nargout=1):
    if type(x) is MInt:
        cc = _s(c)
        if x.cls == 'single':
            return cc in ('single', 'numeric', 'float')
        return cc == x.cls or cc in ('numeric', 'integer')
    return _isa_int0(x, c, nargout=nargout)

_init_ns()
_NS['MInt'] = MInt

# ---- comma-separated lists on the left: [s.f] = deal(...), [c{:}] = deal(...)
def _cscount(cur, kind, arg):
    if kind == '.':
        if type(cur) is MStructArr:
            return cur.a.size
        return 1
    if cur is None:
        if callable(arg) and type(arg) is not list:
            raise MError("Unable to use 'end' on an undefined variable.")
        if any(k is COLON for k in arg):
            raise MError('Unable to perform assignment: the cell array is not defined.')
        return int(np.prod([_numel(k) for k in arg]))
    C = cur if type(cur) is MCell else MCell(np.empty((0, 0), dtype=object))
    if callable(arg) and type(arg) is not list:
        arg = arg(C)
    probe = np.empty(C.a.shape, dtype=object)
    try:
        return int(_aidx(probe, arg).size)
    except MError:
        return int(np.prod([_numel(k) if k is not COLON else 1 for k in arg]))

def _csassign(cur, kind, arg, vals):
    vals = list(vals)
    if kind == '.':
        if type(cur) is MStructArr:
            SA = MStructArr(np.array([MStruct(dict(e.f), e.h) for e in cur.a.ravel(order='F')], dtype=object).reshape(cur.a.shape, order='F'), cur.fields)
            if arg not in SA.fields:
                SA.fields.append(arg)
            for k, e in enumerate(SA.a.ravel(order='F')):
                e.f[arg] = vals[k]
            for e in SA.a.ravel(order='F'):
                for f in SA.fields:
                    e.f.setdefault(f, np.zeros((0, 0)))
            return SA
        return _setv(cur, False, [('.', arg)], vals[0])
    C = cur if cur is not None else MCell(np.empty((0, 0), dtype=object))
    if callable(arg) and type(arg) is not list:
        arg = arg(C)
    probe = np.empty(C.a.shape if type(C) is MCell else (0, 0), dtype=object)
    shape = _aidx(probe, arg).shape if type(C) is MCell and all(k is COLON or np.all(_flat(k) <= (C.a.size if len(arg) == 1 else 1e18)) for k in arg) else None
    out = np.empty((1, len(vals)), dtype=object)
    for k, v in enumerate(vals):
        out[0, k] = v
    if shape is not None and int(np.prod(shape)) == len(vals):
        out = out.reshape(shape, order='F') if len(shape) == 2 else out
    return _setv(C, False, [('()', arg)], MCell(out))
_init_ns()

# ---- exact 64-bit integer arithmetic (+ - *), integer colon ranges, zeros/ones/eye with a class name, mat2str
def _int64_exact(op, a, b, cls):
    lo, hi, dt = _INTR[cls]
    def ints(x):
        if type(x) is MInt:
            return np.vectorize(int, otypes=[object])(x.a)
        v = np.asarray(_n(x), dtype=float)
        if not np.all(v == np.round(v)):
            return None
        return np.vectorize(lambda t: int(t), otypes=[object])(v.reshape(v.shape if v.ndim == 2 else (1, -1)))
    A, B = ints(a), ints(b)
    if A is None or B is None:
        return None
    try:
        R = op(A, B)
    except ValueError:
        raise _err_sizes(a, b)
    R = np.vectorize(lambda t: hi if t > hi else (lo if t < lo else t), otypes=[object])(R)
    out = np.empty(R.shape, dtype=dt)
    for idx in np.ndindex(*R.shape):
        out[idx] = R[idx]
    return MInt(out, cls)

for _i64op, _pyop in (('_plus', _op.add), ('_minus', _op.sub), ('_times', _op.mul)):
    def _mk64(base, pyop):
        def w(a, b):
            if (type(a) is MInt and a.cls in ('int64', 'uint64')) or (type(b) is MInt and b.cls in ('int64', 'uint64')):
                cls = _int_cls2(a, b)
                r = _int64_exact(pyop, a, b, cls)
                if r is not None:
                    return r
            return base(a, b)
        return w
    globals()[_i64op] = _mk64(globals()[_i64op], _pyop)

_dispint64_str = _int_str
def _int_str(x):
    return _dispint64_str(x)

_rng_int0 = _rng
def _rng(a, b):
    if type(a) is MInt or type(b) is MInt:
        cls = a.cls if type(a) is MInt else b.cls
        return _to_int(_rng_int0(_n(a) if type(a) is MInt else a, _n(b) if type(b) is MInt else b), cls)
    return _rng_int0(a, b)

_rng3_int0 = _rng3
def _rng3(a, s, b):
    if any(type(v) is MInt for v in (a, s, b)):
        cls = next(v.cls for v in (a, s, b) if type(v) is MInt)
        return _to_int(_rng3_int0(*[(_n(v) if type(v) is MInt else v) for v in (a, s, b)]), cls)
    return _rng3_int0(a, s, b)

for _zname in ('zeros', 'ones', 'eye'):
    def _mkzi(base):
        def w(*a, nargout=1):
            if a and type(a[-1]) is str and (a[-1] in _INTR or a[-1] == 'single'):
                return _to_int(base(*a[:-1], nargout=1), a[-1])
            if len(a) >= 2 and type(a[-2]) is str and a[-2].lower() == 'like' and type(a[-1]) is MInt:
                return _to_int(base(*a[:-2], nargout=1), a[-1].cls)
            return base(*a, nargout=nargout)
        return w
    _BI[_zname] = _mkzi(_BI[_zname])

_mat2str_i0 = _BI['mat2str']
@bi('mat2str')
def _b_mat2str_i(x, *a, nargout=1):
    if type(x) is MInt:
        if x.cls == 'single' and not a:
            a = (8.0,)
        return '%s(%s)' % (x.cls, _mat2str_i0(_n(x), *a, nargout=1))
    return _mat2str_i0(x, *a, nargout=nargout)
_INT_RAW.add('mat2str')
_init_ns()
_NS['MInt'] = MInt

# ---- single precision (an MInt with cls 'single' and float32 data)
_SGL_DOUBLE = set('find size numel length ndims nnz sub2ind ind2sub histc histcounts strfind num2str sprintf fprintf mat2str disp display int2str class isa'.split())
@bi('single')
def _b_single(x=0.0, nargout=1):
    if type(x) is str:
        x = _n(x)
    return _to_single(x)
_int_raw('single', lambda x, nargout=1: _to_single(x))
_eps_s0 = _BI['eps']
@bi('eps')
def _b_eps_s(*a, nargout=1):
    if a and type(a[0]) is str and a[0] == 'single':
        return _to_single(float(np.finfo(np.float32).eps))
    if a and type(a[0]) is MInt and a[0].cls == 'single':
        return MInt(np.spacing(np.abs(a[0].a)), 'single')
    return _eps_s0(*a, nargout=nargout)
for _rn, _rv in (('realmax', float(np.finfo(np.float32).max)), ('realmin', float(np.finfo(np.float32).tiny)), ('flintmax', 16777216.0)):
    def _mkrs(base, val):
        def w(*a, nargout=1):
            if a and type(a[0]) is str and a[0] == 'single':
                return _to_single(val)
            return base(*a, nargout=nargout)
        return w
    if _rn in _BI:
        _BI[_rn] = _mkrs(_BI[_rn], _rv)
for _rname in ('rand', 'randn'):
    def _mkrsg(base):
        def w(*a, nargout=1):
            if a and type(a[-1]) is str and a[-1] == 'single':
                return _to_single(base(*a[:-1], nargout=1))
            return base(*a, nargout=nargout)
        return w
    _BI[_rname] = _mkrsg(_BI[_rname])
for _nn in ('NaN', 'nan', 'Inf', 'inf'):
    def _mknan(base):
        def w(*a, nargout=1):
            if a and type(a[-1]) is str and a[-1] in ('single', 'double'):
                r = base(*a[:-1], nargout=1)
                return _to_single(r) if a[-1] == 'single' else r
            if len(a) >= 2 and type(a[-2]) is str and a[-2].lower() == 'like':
                r = base(*a[:-2], nargout=1)
                return _to_single(r) if type(a[-1]) is MInt and a[-1].cls == 'single' else r
            return base(*a, nargout=nargout)
        return w
    _BI[_nn] = _mknan(_BI[_nn])
_INT_RAW.add('eps')
_init_ns()
