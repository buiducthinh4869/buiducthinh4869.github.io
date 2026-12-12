# -*- coding: utf-8 -*-
"""
mlrt.py — MATLAB-semantics runtime on NumPy/SciPy for the MATLAB Web simulator.

Values used by translated code:
  * Python float / bool / complex   -> 1x1 double / logical / complex
  * numpy.ndarray (ndim >= 2)        -> numeric or logical arrays (column-major semantics)
  * str                              -> char row vector
  * MCell                            -> cell array (wraps an object ndarray)
  * MStruct                          -> 1x1 struct
  * MFunc                            -> function handle
"""
import sys, math, time, json, re, os, io, base64

import numpy as np

np.seterr(all="ignore")
import warnings
warnings.filterwarnings("ignore")

# ---------------------------------------------------------------- output hooks
def _default_emit(stream, text):
    (sys.stderr if stream == 'err' else sys.stdout).write(text)

_EMIT = [_default_emit]          # worker replaces _EMIT[0]

def _out(text):
    if text:
        _EMIT[0]('out', text)

def _warn(text):
    _EMIT[0]('warn', 'Warning: ' + text + '\n')

# ---------------------------------------------------------------- core types
class MError(Exception):
    def __init__(self, msg, ident=''):
        Exception.__init__(self, msg)
        self.msg = msg
        self.ident = ident

class _SRet(Exception):
    """'return' at script level."""

class _Colon(object):
    __slots__ = ()
    def __repr__(self):
        return ':'
COLON = _Colon()

class MCell(object):
    __slots__ = ('a',)
    def __init__(self, a):
        self.a = a

class MStruct(object):
    __slots__ = ('f', 'h')
    def __init__(self, f=None, h=None):
        self.f = dict(f) if f else {}
        self.h = h            # hidden payload (e.g. ODE solution object)

class MFunc(object):
    __slots__ = ('fn', 'src', 'nparams')
    def __init__(self, fn, src, nparams=-1):
        self.fn = fn
        self.src = src
        self.nparams = nparams
    def __call__(self, *a, nargout=1):
        return self.fn(*a, nargout=nargout)

def _E():
    return np.zeros((0, 0))

def _emptycell(r=0, c=0):
    a = np.empty((r, c), dtype=object)
    for i in range(r):
        for j in range(c):
            a[i, j] = _E()
    return MCell(a)

# ---------------------------------------------------------------- ownership (copy-on-write)
def _rc_probe(V, name):
    A = V.get(name)
    rc = sys.getrefcount(A)
    return rc

_RC_TH = _rc_probe({'x': np.zeros((2, 2))}, 'x')

def _owned(A, rc):
    if rc > _RC_TH:
        return False
    if type(A) is np.ndarray and A.base is not None:
        return False
    return True

# ---------------------------------------------------------------- conversions
_SCAL = (float, int, bool, complex)

def _r(x):
    """Normalise a result: 1x1 arrays -> Python scalars, numpy scalars -> Python."""
    t = type(x)
    if t is float or t is bool:
        return x
    if t is np.ndarray:
        if x.size == 1 and x.dtype != object:
            v = x.reshape(-1)[0].item()
            if type(v) is int:
                return float(v)
            if type(v) is complex and v.imag == 0:
                return v.real
            return v
        if x.dtype.kind == 'c' and x.size and not np.any(x.imag):
            return np.ascontiguousarray(x.real)
        if x.dtype.kind in 'iu':
            return x.astype(float)
        if x.ndim < 2:
            return x.reshape(1, -1) if x.ndim == 1 else x.reshape(1, 1)
        return x
    if t is int:
        return float(x)
    if t is complex:
        return x.real if x.imag == 0 else x
    if isinstance(x, np.generic):
        return _r(np.array(x).reshape(1, 1))
    return x

def _n(x):
    """Numeric view for arithmetic (logical/char -> double)."""
    t = type(x)
    if t is float or t is int or t is complex:
        return x
    if t is bool:
        return 1.0 if x else 0.0
    if t is np.ndarray:
        if x.dtype == bool:
            return x.astype(float)
        if x.dtype == object:
            raise MError('Operator is not supported for operands of type cell.')
        return x
    if t is str:
        if len(x) == 0:
            return np.zeros((0, 0))
        if len(x) == 1:
            return float(ord(x))
        return np.array([[float(ord(c)) for c in x]])
    if t is MCell:
        raise MError("Operator is not supported for operands of type 'cell'.")
    if t is MStruct:
        raise MError("Operator is not supported for operands of type 'struct'.")
    if t is MFunc:
        raise MError("Operator is not supported for operands of type 'function_handle'.")
    if x is None:
        raise MError('Value is not defined (function returned no output).')
    if isinstance(x, np.generic):
        return x.item()
    return x

def _arr(x):
    """Any value -> ndarray (2-D at least)."""
    t = type(x)
    if t is np.ndarray:
        if x.ndim < 2:
            return x.reshape(1, -1) if x.ndim == 1 else x.reshape(1, 1)
        return x
    if t is float or t is int:
        return np.array([[float(x)]])
    if t is bool:
        return np.array([[x]])
    if t is complex:
        return np.array([[x]])
    if t is str:
        v = _n(x)
        return _arr(v)
    if isinstance(x, np.generic):
        return np.array([[x.item()]])
    if t is list:
        return np.array(x, dtype=float).reshape(1, -1)
    if t is MCell:
        return x.a
    raise MError('Expected a numeric value.')

def _na(x):
    """numeric ndarray"""
    return _arr(_n(x))

def _shape(x):
    t = type(x)
    if t is np.ndarray:
        return x.shape
    if t is str:
        return (1, len(x)) if len(x) else (0, 0)
    if t is MCell:
        return x.a.shape
    if x is None:
        return (0, 0)
    return (1, 1)

def _numel(x):
    s = _shape(x)
    p = 1
    for d in s:
        p *= d
    return p

def _isempty(x):
    return _numel(x) == 0

def _f(x):
    """scalar float"""
    t = type(x)
    if t is float:
        return x
    if t is int or t is bool:
        return float(x)
    v = _n(x)
    if type(v) is np.ndarray:
        if v.size == 0:
            raise MError('Expected a scalar value but got an empty array.')
        v = v.reshape(-1)[0].item()
    if type(v) is complex:
        v = v.real
    return float(v)

def _i(x):
    return int(round(_f(x)))

def _s(x):
    """char value -> str"""
    if type(x) is str:
        return x
    if type(x) is np.ndarray and x.dtype.kind in 'fiu':
        return ''.join(chr(int(c)) for c in x.ravel(order='F'))
    if type(x) is float:
        return chr(int(x))
    raise MError('Expected a character vector (text).')

def _isstrv(x):
    return type(x) is str

def _t(x):
    """Truth value for if/while."""
    t = type(x)
    if t is bool:
        return x
    if t is np.bool_:
        return bool(x)
    if t is float or t is int:
        if x != x:
            raise MError('NaN\'s cannot be converted to logicals.')
        return x != 0
    if t is np.ndarray:
        if x.size == 0:
            return False
        if x.dtype.kind == 'c':
            x = x.real
        if x.dtype != bool and np.any(np.isnan(x)):
            raise MError("NaN's cannot be converted to logicals.")
        return bool(np.all(x))
    if t is str:
        return len(x) > 0 and all(ord(c) != 0 for c in x)
    if t is complex:
        return x != 0
    if x is None:
        return False
    raise MError('Conversion to logical from %s is not possible.' % _class(x))

def _class(x):
    t = type(x)
    if t is float or t is int or t is complex:
        return 'double'
    if t is bool:
        return 'logical'
    if t is str:
        return 'char'
    if t is np.ndarray:
        if x.dtype == bool:
            return 'logical'
        if x.dtype == object:
            return 'cell'
        return 'double'
    if t is MCell:
        return 'cell'
    if t is MStruct:
        return 'struct'
    if t is MFunc:
        return 'function_handle'
    if t is MGridInterp:
        return 'griddedInterpolant'
    return 'double'

def _cp(x):
    t = type(x)
    if t is np.ndarray:
        return x.copy()
    if t is MCell:
        a = np.empty(x.a.shape, dtype=object)
        fa = a.reshape(-1)
        src = x.a.reshape(-1)
        for i in range(src.size):
            fa[i] = _cp(src[i])
        return MCell(a)
    if t is MStruct:
        return MStruct({k: _cp(v) for k, v in x.f.items()}, x.h)
    return x

# ---------------------------------------------------------------- arithmetic
def _err_sizes(a, b):
    return MError('Arrays have incompatible sizes for this operation.')

def _bcast(op, a, b):
    try:
        r = op(a, b)
    except ValueError:
        raise _err_sizes(a, b)
    return _r(r)

def _plus(a, b):
    if type(a) is float and type(b) is float:
        return a + b
    return _bcast(np.add, _n(a), _n(b))

def _minus(a, b):
    if type(a) is float and type(b) is float:
        return a - b
    return _bcast(np.subtract, _n(a), _n(b))

def _times(a, b):
    if type(a) is float and type(b) is float:
        return a * b
    return _bcast(np.multiply, _n(a), _n(b))

def _sdiv(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return _r(np.float64(a) / np.float64(b)) if type(a) is not complex else complex(np.complex128(a) / b)

def _rdiv(a, b):
    if type(a) is float and type(b) is float:
        if b != 0.0:
            return a / b
        return _sdiv(a, b)
    return _bcast(np.true_divide, _n(a), _n(b))

def _ldiv(a, b):
    return _rdiv(b, a)

def _spow(a, b):
    try:
        r = a ** b
    except ZeroDivisionError:
        return math.inf
    except OverflowError:
        return math.inf if (a > 0 or float(b) % 2 == 0) else -math.inf
    if type(r) is complex and r.imag == 0:
        return r.real
    return r

def _pow(a, b):
    ta, tb = type(a), type(b)
    if (ta is float or ta is int) and (tb is float or tb is int):
        return _spow(float(a), float(b))
    A, B = _n(a), _n(b)
    Aa = np.asarray(A)
    Ba = np.asarray(B)
    if Aa.dtype.kind != 'c' and Ba.dtype.kind != 'c':
        if np.any(Aa < 0) and np.any(Ba != np.round(Ba)):
            Aa = Aa.astype(complex)
    try:
        r = np.power(Aa, Ba)
    except ValueError:
        raise _err_sizes(a, b)
    return _r(r)

def _neg(a):
    if type(a) is float:
        return -a
    return _r(-_n(a))

def _uplus(a):
    if type(a) is bool:
        return float(a)
    return a

def _cmp(op, a, b):
    ta, tb = type(a), type(b)
    if (ta is float or ta is int) and (tb is float or tb is int):
        return bool(op(a, b))
    A, B = _n(a), _n(b)
    if type(A) is np.ndarray and A.dtype.kind == 'c':
        A = A.real
    if type(B) is np.ndarray and B.dtype.kind == 'c':
        B = B.real
    if type(A) is complex:
        A = A.real
    if type(B) is complex:
        B = B.real
    try:
        r = op(A, B)
    except ValueError:
        raise _err_sizes(a, b)
    return _r(np.asarray(r))

import operator as _op
def _lt(a, b):
    if type(a) is float and type(b) is float:
        return a < b
    return _cmp(_op.lt, a, b)
def _le(a, b):
    if type(a) is float and type(b) is float:
        return a <= b
    return _cmp(_op.le, a, b)
def _gt(a, b):
    if type(a) is float and type(b) is float:
        return a > b
    return _cmp(_op.gt, a, b)
def _ge(a, b):
    if type(a) is float and type(b) is float:
        return a >= b
    return _cmp(_op.ge, a, b)

def _eq(a, b):
    ta, tb = type(a), type(b)
    if (ta is float or ta is int or ta is bool) and (tb is float or tb is int or tb is bool):
        return a == b
    if ta is complex or tb is complex:
        try:
            r = np.equal(_n(a), _n(b))
        except ValueError:
            raise _err_sizes(a, b)
        return _r(np.asarray(r))
    return _cmp(_op.eq, a, b)

def _ne(a, b):
    r = _eq(a, b)
    if type(r) is bool:
        return not r
    return np.logical_not(r)

def _lbool(x):
    t = type(x)
    if t is bool:
        return x
    if t is float or t is int:
        if x != x:
            raise MError("NaN's cannot be converted to logicals.")
        return x != 0
    A = _n(x)
    if type(A) is np.ndarray:
        if A.dtype != bool:
            if np.any(np.isnan(A)):
                raise MError("NaN's cannot be converted to logicals.")
            return A != 0
        return A
    return A != 0

def _and(a, b):
    if type(a) is bool and type(b) is bool:
        return a and b
    try:
        return _r(np.logical_and(_lbool(a), _lbool(b)))
    except ValueError:
        raise _err_sizes(a, b)

def _or(a, b):
    if type(a) is bool and type(b) is bool:
        return a or b
    try:
        return _r(np.logical_or(_lbool(a), _lbool(b)))
    except ValueError:
        raise _err_sizes(a, b)

def _not(a):
    t = type(a)
    if t is bool:
        return not a
    if t is float:
        return a == 0
    return _r(np.logical_not(_lbool(a)))

def _ss(a):
    """short-circuit operand check"""
    v = _n(a) if type(a) is not bool else a
    if type(v) is np.ndarray and v.size != 1:
        raise MError("Operands to the logical AND (&&) and OR (||) operators must be convertible to logical scalar values.")
    return _t(a)

def _ctr(a):
    t = type(a)
    if t is float or t is bool:
        return a
    if t is complex:
        return a.conjugate()
    if t is str:
        if len(a) <= 1:
            return a
        return _arr(_n(a)).T.copy()
    if t is MCell:
        return MCell(a.a.T.copy())
    if t is np.ndarray:
        if a.ndim > 2:
            raise MError('Transpose on ND array is not defined. Use PERMUTE instead.')
        return np.conj(a.T) if a.dtype.kind == 'c' else a.T.copy()
    return a

def _tr(a):
    t = type(a)
    if t is np.ndarray:
        if a.ndim > 2:
            raise MError('Transpose on ND array is not defined. Use PERMUTE instead.')
        return a.T.copy()
    if t is MCell:
        return MCell(a.a.T.copy())
    if t is str and len(a) > 1:
        return _arr(_n(a)).T.copy()
    return a

def _isscal(x):
    t = type(x)
    if t is float or t is int or t is bool or t is complex:
        return True
    if t is np.ndarray and x.size == 1:
        return True
    if t is str and len(x) == 1:
        return True
    return False

def _mtimes(a, b):
    if type(a) is float and type(b) is float:
        return a * b
    if _isscal(a) or _isscal(b):
        return _times(a, b)
    A, B = _na(a), _na(b)
    if A.ndim > 2 or B.ndim > 2:
        raise MError('Arguments must be 2-D, or at least one argument must be scalar. Use TIMES (.*) for elementwise multiplication.')
    if A.shape[1] != B.shape[0]:
        raise MError('Incorrect dimensions for matrix multiplication. Check that the number of columns in the first matrix matches the number of rows in the second matrix. To operate on each element of the matrix individually, use TIMES (.*) for elementwise multiplication.')
    return _r(A @ B)

def _singular_warn():
    _warn('Matrix is singular to working precision.')

def _solve(A, B):
    """A \\ B for 2-D arrays."""
    if A.shape[0] != B.shape[0]:
        raise MError('Matrix dimensions must agree.')
    if A.shape[0] == A.shape[1]:
        try:
            if A.shape[0] > 0:
                c = np.linalg.cond(A) if A.shape[0] <= 400 else 1.0
                if not np.isfinite(c) or c > 1e16:
                    rc = 0.0 if not np.isfinite(c) else 1.0 / c
                    if rc == 0.0:
                        _singular_warn()
                    else:
                        _warn('Matrix is close to singular or badly scaled. Results may be inaccurate. RCOND =  %.6e.' % rc)
            return np.linalg.solve(A, B)
        except np.linalg.LinAlgError:
            return np.full((A.shape[1], B.shape[1]), np.inf)
    sol, res, rank, sv = np.linalg.lstsq(A, B, rcond=None)
    if rank < min(A.shape):
        _warn('Rank deficient, rank = %d, tol = %.6e.' % (rank, (max(A.shape) * np.finfo(float).eps * (sv[0] if sv.size else 0))))
    return sol

def _mldiv(a, b):
    if _isscal(a):
        return _rdiv(b, a)
    A, B = _na(a), _na(b)
    return _r(_solve(A, B))

def _mrdiv(a, b):
    if _isscal(b):
        return _rdiv(a, b)
    A, B = _na(a), _na(b)
    if A.shape[1] != B.shape[1]:
        raise MError('Matrix dimensions must agree.')
    return _r(_solve(B.T.conj() if B.dtype.kind == 'c' else B.T, A.T.conj() if A.dtype.kind == 'c' else A.T).T)

def _mpow(a, b):
    if type(a) is float and type(b) is float:
        return _spow(a, b)
    if _isscal(a) and _isscal(b):
        return _pow(a, b)
    if _isscal(b):
        A = _na(a)
        if A.shape[0] != A.shape[1]:
            raise MError('Incorrect dimensions for raising a matrix to a power. Check that the matrix is square and the power is a scalar. To operate on each element of the matrix individually, use POWER (.^) for elementwise power.')
        p = _f(b) if type(_n(b)) is not complex else _n(b)
        if type(p) is float and p == int(p):
            if p >= 0:
                return _r(np.linalg.matrix_power(A, int(p)))
            return _r(np.linalg.matrix_power(np.linalg.inv(A), int(-p)))
        from scipy import linalg as sl
        return _r(sl.fractional_matrix_power(A, p))
    raise MError('Incorrect dimensions for raising a matrix to a power. Check that the matrix is square and the power is a scalar. To operate on each element of the matrix individually, use POWER (.^) for elementwise power.')

# ---------------------------------------------------------------- ranges
def _ncolon(a, s, b):
    if s == 0 or (s > 0 and a > b) or (s < 0 and a < b) or a != a or b != b or s != s:
        return 0
    n = math.floor((b - a) / s * (1 + 1e-15) + 1e-10)
    return int(n) + 1

def _rng(a, b):
    a, b = _f(a), _f(b)
    n = _ncolon(a, 1.0, b)
    if n <= 0:
        return np.zeros((1, 0))
    r = a + np.arange(n, dtype=float)
    return _r(r.reshape(1, -1))

def _rng3(a, s, b):
    a, s, b = _f(a), _f(s), _f(b)
    n = _ncolon(a, s, b)
    if n <= 0:
        return np.zeros((1, 0))
    if s == int(s) and a == int(a):
        r = a + s * np.arange(n, dtype=float)
        return _r(r.reshape(1, -1))
    # MATLAB colon algorithm: build from both ends so the end point is hit exactly
    m = n - 1
    last = a + m * s
    if abs(last - b) < 4 * np.finfo(float).eps * max(abs(a), abs(b)):
        last = b
    k = np.arange(n, dtype=float)
    r = np.where(2 * k < m, a + k * s, last - (m - k) * s)
    return _r(r.reshape(1, -1))

def _frange(a, b):
    a, b = _f(a), _f(b)
    n = _ncolon(a, 1.0, b)
    if a == int(a) and n > 0:
        a = int(a)
        return (float(i) for i in range(a, a + n))
    return (a + i for i in range(max(n, 0)))

def _frange3(a, s, b):
    a2, s2, b2 = _f(a), _f(s), _f(b)
    n = _ncolon(a2, s2, b2)
    if n > 0 and not (s2 == int(s2) and a2 == int(a2)):
        return iter(_arr(_rng3(a2, s2, b2)).ravel().tolist())
    return (a2 + s2 * i for i in range(max(n, 0)))

def _for(v):
    t = type(v)
    if t is float or t is bool or t is complex or t is int:
        return (v,)
    if t is str:
        return list(v)
    if t is MCell:
        a = v.a
        if a.ndim > 2:
            a = a.reshape(a.shape[0], -1, order='F')
        return [MCell(a[:, j:j + 1].copy()) for j in range(a.shape[1])]
    if t is MStruct:
        return (v,)
    if t is np.ndarray:
        if v.size == 0:
            return ()
        a = v if v.ndim == 2 else v.reshape(v.shape[0], -1, order='F')
        if a.shape[0] == 1:
            return [x.item() if not isinstance(x.item(), int) else float(x.item()) for x in a[0]]
        return [a[:, j:j + 1].copy() for j in range(a.shape[1])]
    return (v,)

# ---------------------------------------------------------------- indexing
def _badidx(k, pos=None):
    if pos is None:
        return MError('Array indices must be positive integers or logical values.')
    return MError('Index in position %d is invalid. Array indices must be positive integers or logical values.' % pos)

def _lin(k, N, read=True, pos=None, nargs=1):
    """index argument -> (0-based int array, shape of k, is_logical)"""
    t = type(k)
    if t is float or t is int:
        kk = int(k) if k == k and abs(k) != math.inf else -1
        if kk != k or kk < 1:
            raise _badidx(k, pos)
        if read and kk > N:
            if nargs == 1:
                raise MError('Index exceeds the number of array elements. Index must not exceed %d.' % N)
            raise MError('Index in position %d exceeds array bounds. Index must not exceed %d.' % (pos, N))
        return np.array([kk - 1], dtype=np.intp), (1, 1), False
    if t is bool:
        return (np.array([0], dtype=np.intp) if k else np.zeros(0, dtype=np.intp)), (1, 1), True
    if t is str:
        if k == ':':
            return np.arange(N, dtype=np.intp), (N, 1), False
        k = _n(k)
        return _lin(k, N, read, pos, nargs)
    if t is complex:
        raise MError('Subscript indices must be real positive integers.')
    if t is not np.ndarray:
        if t is MCell:
            raise MError('Unable to use a value of type cell as an index.')
        if t is MStruct:
            raise MError('Unable to use a value of type struct as an index.')
        k = _arr(k)
    if k.dtype == bool:
        kf = k.ravel(order='F')
        idx = np.flatnonzero(kf).astype(np.intp)
        if read and idx.size and idx[-1] >= N:
            if nargs == 1:
                raise MError('Index exceeds the number of array elements. Index must not exceed %d.' % N)
            raise MError('Index in position %d exceeds array bounds. Index must not exceed %d.' % (pos, N))
        return idx, k.shape, True
    kf = k.ravel(order='F')
    if kf.dtype.kind == 'c':
        kf = kf.real
    if kf.size:
        if not np.all(np.isfinite(kf)):
            raise _badidx(k, pos)
        ii = kf.astype(np.intp)
        if np.any(ii != kf) or ii.min() < 1:
            raise _badidx(k, pos)
        if read and ii.max() > N:
            if nargs == 1:
                raise MError('Index exceeds the number of array elements. Index must not exceed %d.' % N)
            raise MError('Index in position %d exceeds array bounds. Index must not exceed %d.' % (pos, N))
        return ii - 1, k.shape, False
    return np.zeros(0, dtype=np.intp), k.shape, False

def _aidx(A, args):
    """Generic paren-indexing of an ndarray (numeric, logical or object). Returns ndarray."""
    n = len(args)
    if n == 0:
        return A
    if n == 1:
        k = args[0]
        if k is COLON:
            return A.reshape(-1, 1, order='F').copy()
        idx, kshape, isb = _lin(k, A.size, True)
        flat = A.ravel(order='F')
        res = flat[idx]
        L = res.size
        Aisvec = A.ndim == 2 and (A.shape[0] == 1 or A.shape[1] == 1) and A.size != 1
        if isb:
            # logical mask behaves like find(mask): row if the mask is a row vector, else column
            kshape = (1, L) if (len(kshape) == 2 and kshape[0] == 1) else (L, 1)
        if True:
            kisvec = len(kshape) == 2 and (kshape[0] == 1 or kshape[1] == 1)
            if kisvec and Aisvec:
                shape = (1, L) if A.shape[0] == 1 else (L, 1)
            else:
                shape = kshape
        return res.reshape(shape, order='F')
    shp = A.shape
    nd = A.ndim
    if n == nd:
        fast = True
        sl = []
        oshape = []
        for d in range(n):
            k = args[d]
            if k is COLON:
                sl.append(slice(None)); oshape.append(shp[d])
            elif type(k) is float:
                kk = int(k)
                if kk != k or kk < 1:
                    raise _badidx(k, d + 1)
                if kk > shp[d]:
                    raise MError('Index in position %d exceeds array bounds. Index must not exceed %d.' % (d + 1, shp[d]))
                sl.append(slice(kk - 1, kk)); oshape.append(1)
            else:
                fast = False
                break
        if fast:
            res = A[tuple(sl)].reshape(oshape).copy()
            while res.ndim > 2 and res.shape[-1] == 1:
                res = res.reshape(res.shape[:-1])
            return res
    if n < nd:
        newshape = tuple(shp[:n - 1]) + (int(np.prod(shp[n - 1:])),)
        A = A.reshape(newshape, order='F')
        shp = newshape
    elif n > nd:
        A = A.reshape(tuple(shp) + (1,) * (n - nd))
        shp = A.shape
    idxs = []
    for d in range(n):
        k = args[d]
        if k is COLON:
            idxs.append(np.arange(shp[d], dtype=np.intp))
        else:
            idxs.append(_lin(k, shp[d], True, d + 1, n)[0])
    res = A[np.ix_(*idxs)]
    while res.ndim > 2 and res.shape[-1] == 1:
        res = res.reshape(res.shape[:-1])
    return res

def _stridx(s, args):
    if len(s) == 0:
        A = np.zeros((0, 0), dtype=object)
    else:
        A = np.array(list(s), dtype=object).reshape(1, -1)
    r = _aidx(A, args)
    if r.size == 0:
        return ''
    if r.ndim == 2 and r.shape[0] > 1 and r.shape[1] > 1:
        raise MError('Character matrices are not supported in this simulator.')
    return ''.join(r.ravel(order='F'))

def _idx(A, args, nargout=1):
    if type(args) is not list:
        args = args(A)
    t = type(A)
    if t is np.ndarray:
        n = len(args)
        if n == 2 and A.ndim == 2:
            i, j = args
            if type(i) is float and type(j) is float:
                ii = int(i)
                jj = int(j)
                if ii == i and jj == j and 1 <= ii <= A.shape[0] and 1 <= jj <= A.shape[1]:
                    return A.item(ii - 1, jj - 1)
        elif n == 1:
            k = args[0]
            if type(k) is float:
                kk = int(k)
                if kk == k and 1 <= kk <= A.size:
                    if A.ndim == 2:
                        r0 = A.shape[0]
                        if r0 == 1 or A.shape[1] == 1:
                            return A.item(kk - 1)
                        return A.item((kk - 1) % r0, (kk - 1) // r0)
        if A.dtype == object:
            return MCell(_aidx(A, args))
        return _r(_aidx(A, args))
    if t is MFunc:
        return A(*args, nargout=nargout)
    if t is float or t is bool or t is complex or t is int:
        if len(args) == 1 and type(args[0]) is float and args[0] == 1.0:
            return A
        return _r(_aidx(np.array([[A]]), args))
    if t is str:
        return _stridx(A, args)
    if t is MCell:
        return MCell(_aidx(A.a, args))
    if t is MStruct:
        r = _aidx(np.array([[0.0]]), args)
        if r.size == 1:
            return A
        if r.size == 0:
            return MStruct()
        raise MError('Index exceeds the number of array elements. Index must not exceed 1.')
    if t is MGridInterp:
        return A.call(args)
    if A is None:
        raise MError('Index exceeds the number of array elements. Index must not exceed 0.')
    raise MError('Indexing is not supported for variables of this type.')

def _end(A, k, n):
    shp = _shape(A)
    if n == 1:
        p = 1
        for d in shp:
            p *= d
        return float(p)
    if k < n:
        return float(shp[k - 1]) if k - 1 < len(shp) else 1.0
    p = 1
    for d in shp[n - 1:]:
        p *= d
    return float(p)

def _bix(C, args):
    if callable(args) and type(args) is not list:
        args = args(C)
    if type(C) is not MCell:
        if type(C) is np.ndarray and C.dtype == object:
            C = MCell(C)
        else:
            raise MError("Brace indexing is not supported for variables of this type.")
    r = _aidx(C.a, args)
    if r.size == 1:
        return r.reshape(-1)[0]
    if r.size == 0:
        raise MError('Index exceeds the number of array elements. Index must not exceed %d.' % C.a.size) if C.a.size == 0 else MError('Brace indexing produced no results.')
    raise MError('Expected one output from a curly brace or dot indexing expression, but there were %d results.' % r.size)

def _csl(C, args):
    if callable(args) and type(args) is not list:
        args = args(C)
    if type(C) is not MCell:
        raise MError("Brace indexing is not supported for variables of this type.")
    r = _aidx(C.a, args)
    return list(r.ravel(order='F'))

def _fld(S, name):
    if type(name) is not str:
        name = _s(name)
    t = type(S)
    if t is MStruct:
        try:
            return S.f[name]
        except KeyError:
            raise MError('Unrecognized field name "%s".' % name)
    if t is MGridInterp:
        return S.getprop(name)
    raise MError('Dot indexing is not supported for variables of this type.')

# ---------------------------------------------------------------- assignment
def _num_for_assign(R):
    t = type(R)
    if t is str:
        return _n(R)
    if t is bool or t is float or t is complex:
        return R
    if t is int:
        return float(R)
    if t is np.ndarray:
        return R
    if t is MCell:
        raise MError('Conversion to double from cell is not possible.')
    if t is MStruct:
        raise MError('Conversion to double from struct is not possible.')
    if t is MFunc:
        raise MError('Conversion to double from function_handle is not possible.')
    if R is None:
        raise MError('Value is not defined (function returned no output).')
    return _n(R)

def _fill_obj(a):
    fa = a.reshape(-1)
    for i in range(fa.size):
        fa[i] = _E()
    return a

def _newarr(shape, dtype):
    if dtype == object:
        return _fill_obj(np.empty(shape, dtype=object))
    return np.zeros(shape, dtype=dtype)

def _delete(A, args):
    n = len(args)
    if n == 1:
        k = args[0]
        if k is COLON:
            return np.zeros((0, 0), dtype=A.dtype)
        idx = _lin(k, A.size, True)[0]
        keep = np.ones(A.size, dtype=bool)
        keep[idx] = False
        flat = A.ravel(order='F')[keep]
        if A.ndim == 2 and A.shape[1] == 1 and A.shape[0] != 1:
            return flat.reshape(-1, 1)
        return flat.reshape(1, -1)
    shp = A.shape
    if n < A.ndim:
        A = A.reshape(tuple(shp[:n - 1]) + (int(np.prod(shp[n - 1:])),), order='F')
        shp = A.shape
    elif n > A.ndim:
        A = A.reshape(tuple(shp) + (1,) * (n - A.ndim))
        shp = A.shape
    noncolon = []
    for d, k in enumerate(args):
        if k is COLON:
            continue
        idx = _lin(k, shp[d], True, d + 1, n)[0]
        if np.array_equal(np.unique(idx), np.arange(shp[d])):
            continue
        noncolon.append((d, idx))
    if len(noncolon) == 0:
        newshape = list(shp)
        newshape[0] = 0
        return np.zeros(tuple(newshape), dtype=A.dtype)
    if len(noncolon) > 1:
        raise MError('A null assignment can have only one non-colon index.')
    d, idx = noncolon[0]
    r = np.delete(A, idx, axis=d)
    while r.ndim > 2 and r.shape[-1] == 1:
        r = r.reshape(r.shape[:-1])
    return r

def _assign_arr(A, args, R, own):
    """Paren assignment into ndarray A. R: scalar or ndarray (same family). Returns array."""
    isobj = A.dtype == object
    Rscal = type(R) is not np.ndarray
    # dtype reconciliation
    if not isobj:
        if Rscal:
            rk = 'b' if type(R) is bool else ('c' if type(R) is complex else 'f')
        else:
            rk = R.dtype.kind
        ak = A.dtype.kind
        if A.size == 0 and ak != rk and rk in 'bfc':
            A = A.astype(bool if rk == 'b' else (complex if rk == 'c' else float))
            own = True
        elif ak == 'b' and rk != 'b':
            if Rscal:
                if R != R:
                    raise MError("NaN's cannot be converted to logicals.")
                R = bool(R != 0)
            else:
                R = R != 0
        elif ak == 'f' and rk == 'c':
            A = A.astype(complex)
            own = True
        elif ak == 'f' and rk == 'b' and not Rscal:
            R = R.astype(float)
    n = len(args)
    if n == 1:
        k = args[0]
        if k is COLON:
            idx = np.arange(A.size, dtype=np.intp)
        else:
            idx = _lin(k, A.size, False)[0]
        m = int(idx.max()) + 1 if idx.size else 0
        if m > A.size:
            if A.size == 0:
                if A.ndim == 2 and A.shape[1] == 0 and A.shape[0] > 1:
                    newshape = (m, 1)
                else:
                    newshape = (1, m)
            elif A.ndim == 2 and A.shape[0] == 1:
                newshape = (1, m)
            elif A.ndim == 2 and A.shape[1] == 1:
                newshape = (m, 1)
            else:
                raise MError('Attempt to grow array along ambiguous dimension.')
            B = _newarr(newshape, A.dtype)
            if A.size:
                B.reshape(-1)[:A.size] = A.reshape(-1)
            A = B
            own = True
        elif not own:
            A = A.copy()
        if Rscal:
            vals = R
        else:
            if R.size == 1:
                vals = R.reshape(-1)[0]
            else:
                if R.size != idx.size:
                    raise MError('Unable to perform assignment because the left and right sides have a different number of elements.')
                vals = R.ravel(order='F')
        if isobj:
            subs = np.unravel_index(idx, A.shape, order='F')
            single = Rscal or R.size == 1
            for q in range(idx.size):
                A[tuple(sv[q] for sv in subs)] = vals if single else vals[q]
            return A
        if A.ndim == 2 and A.shape[0] == 1:
            A[0, idx] = vals
        elif A.ndim == 2 and A.shape[1] == 1:
            A[idx, 0] = vals
        else:
            A[np.unravel_index(idx, A.shape, order='F')] = vals
        return A
    shp = list(A.shape)
    if n < len(shp):
        if any(_lin_max(k) > 0 for k in args) and False:
            pass
        A = A.reshape(tuple(shp[:n - 1]) + (int(np.prod(shp[n - 1:])),), order='F')
        shp = list(A.shape)
    elif n > len(shp):
        A = A.reshape(tuple(shp) + (1,) * (n - len(shp)))
        shp = list(A.shape)
    Rshape = () if Rscal else R.shape
    idxs = []
    newshape = list(shp)
    # determine non-singleton R dims for colon on empty dims
    rdims = [d for d in Rshape if d != 1] if not Rscal else []
    ri = 0
    for d, k in enumerate(args):
        if k is COLON:
            L = shp[d]
            if L == 0 and A.size == 0:
                if Rscal:
                    L = 1
                elif d < len(Rshape) and Rshape[d] != 1 and (len(Rshape) == n or not (R.ndim == 2 and min(R.shape) == 1)):
                    L = Rshape[d]
                elif ri < len(rdims):
                    L = rdims[ri]
                else:
                    L = 1
                ri += 1
            idx = np.arange(L, dtype=np.intp)
            newshape[d] = max(newshape[d], L)
        else:
            idx = _lin(k, shp[d], False, d + 1, n)[0]
            if idx.size:
                newshape[d] = max(newshape[d], int(idx.max()) + 1)
                if idx.size > 1:
                    ri += 1
        idxs.append(idx)
    if newshape != shp:
        if A.size == 0:
            B = _newarr(tuple(newshape), A.dtype)
        else:
            B = _newarr(tuple(newshape), A.dtype)
            B[tuple(slice(0, s) for s in shp)] = A
        A = B
        own = True
    elif not own:
        A = A.copy()
    target = tuple(len(i) for i in idxs)
    tsize = 1
    for s in target:
        tsize *= s
    if isobj:
        single = Rscal or R.size == 1
        if not single and R.size != tsize:
            raise MError('Unable to perform assignment because the size of the left side is %s and the size of the right side is %s.' % (_szstr(target), _szstr(R.shape)))
        Rr = None if single else R.reshape(target, order='F')
        for pos in np.ndindex(*target):
            A[tuple(idxs[d][pos[d]] for d in range(len(idxs)))] = (R if Rscal else R.reshape(-1)[0]) if single else Rr[pos]
    elif Rscal:
        A[np.ix_(*idxs)] = R
    elif R.size == 1:
        A[np.ix_(*idxs)] = R.reshape(-1)[0]
    else:
        if R.size != tsize:
            raise MError('Unable to perform assignment because the size of the left side is %s and the size of the right side is %s.' % (_szstr(target), _szstr(R.shape)))
        A[np.ix_(*idxs)] = R.reshape(target, order='F')
    while A.ndim > 2 and A.shape[-1] == 1:
        A = A.reshape(A.shape[:-1])
    return A

def _lin_max(k):
    return 0

def _szstr(shape):
    return '×'.join(str(int(s)) for s in shape)

def _assign_val(A, args, rhs, own):
    """A(args) = rhs ; returns the new value."""
    if A is None:
        A = None
        own = True
    tA = type(A)
    tR = type(rhs)
    # deletion
    if tR is np.ndarray and rhs.size == 0 and rhs.ndim == 2 and rhs.shape == (0, 0) and rhs.dtype != object:
        if A is None:
            return np.zeros((0, 0))
        if tA is MCell:
            return MCell(_delete(A.a, args))
        if tA is str:
            arr = np.array(list(A), dtype=object).reshape(1, -1)
            return ''.join(_delete(arr, args).ravel(order='F'))
        if tA is not np.ndarray:
            A = _arr(_n(A))
        return _r(_delete(A, args))
    # cells
    if tA is MCell or (tR is MCell and (A is None or _isempty(A))):
        if A is None or tA is not MCell:
            base = np.empty((0, 0), dtype=object)
            own = True
        else:
            base = A.a
        if tR is MCell:
            R = rhs.a
        elif tR is np.ndarray and rhs.dtype == object:
            R = rhs
        else:
            raise MError('Conversion to cell from %s is not possible.' % _class(rhs))
        return MCell(_assign_arr(base, args, R, own))
    if tR is MCell:
        raise MError('Conversion to %s from cell is not possible.' % _class(A))
    # structs (no struct arrays)
    if tR is MStruct or tA is MStruct:
        ok = True
        for k in args:
            if k is COLON:
                continue
            kk = _arr(_n(k)) if type(k) is not bool else np.array([[1.0 if k else 0]])
            if kk.size != 1 or float(kk.reshape(-1)[0]) != 1.0:
                ok = False
        if ok:
            return rhs
        raise MError('Struct arrays are not supported in this simulator yet (use cell arrays of structs instead).')
    if tR is MFunc:
        ok = all((k is COLON) or (_f(k) == 1.0) for k in args)
        if ok:
            return rhs
        raise MError('Arrays of function handles are not supported; use a cell array instead.')
    # chars
    if tA is str and (tR is str):
        arr = np.array(list(A), dtype=object).reshape(1, -1) if A else np.empty((0, 0), dtype=object)
        Rr = np.array(list(rhs), dtype=object).reshape(1, -1) if len(rhs) != 1 else rhs
        if type(Rr) is str:
            Rr = np.array([[Rr]], dtype=object)
        res = _assign_arr(arr, args, Rr, True)
        if res.size and res.shape[0] > 1 and res.ndim == 2 and res.shape[1] > 1:
            raise MError('Character matrices are not supported in this simulator.')
        return ''.join(str(c) if not isinstance(c, np.ndarray) else ' ' for c in res.ravel(order='F'))
    R = _num_for_assign(rhs)
    if A is None:
        A = np.zeros((0, 0))
        own = True
    elif tA is str:
        A = _arr(_n(A)) if A else np.zeros((0, 0))
        own = True
    elif tA is not np.ndarray:
        if tA is float or tA is bool or tA is complex or tA is int:
            # fast path: scalar stays scalar
            if len(args) <= 2 and all(type(k) is float and k == 1.0 for k in args) and type(R) in (float, bool, complex):
                if tA is bool and type(R) is not bool:
                    return bool(R != 0)
                return R
            A = np.array([[A]])
            own = True
        else:
            raise MError('Unable to perform assignment with a value of type %s.' % _class(A))
    # fast scalar paths
    n = len(args)
    if type(R) is float and A.dtype == float:
        if n == 2 and A.ndim == 2:
            i, j = args
            if type(i) is float and type(j) is float:
                ii, jj = int(i), int(j)
                if ii == i and jj == j and 1 <= ii <= A.shape[0] and 1 <= jj <= A.shape[1]:
                    if not own:
                        A = A.copy()
                    A[ii - 1, jj - 1] = R
                    return A
        elif n == 1 and A.ndim == 2:
            k = args[0]
            if type(k) is float:
                kk = int(k)
                if kk == k and 1 <= kk <= A.size:
                    if not own:
                        A = A.copy()
                    r0 = A.shape[0]
                    A[(kk - 1) % r0, (kk - 1) // r0] = R
                    return A
    if type(R) is np.ndarray and R.dtype == object:
        raise MError('Conversion to double from cell is not possible.')
    res = _assign_arr(A, args, R, own)
    if res.size == 1:
        return _r(res)
    return res

def _asgn(V, name, args, rhs):
    A = V.get(name)
    rc = sys.getrefcount(A)
    own = _owned(A, rc)
    if callable(args) and type(args) is not list:
        args = args(A)
    return _assign_val(A, args, rhs, own)

def _asgn_any(A, args, rhs):
    """assignment on an expression value without ownership info (always copies)."""
    if callable(args) and type(args) is not list:
        args = args(A)
    return _assign_val(A, args, rhs, False)

def _setp(V, name, path, rhs):
    cur = V.get(name)
    rc = sys.getrefcount(cur)
    own = _owned(cur, rc)
    return _setv(cur, own, path, rhs)

def _setv(cur, own, path, rhs):
    kind, arg = path[0]
    rest = path[1:]
    if kind == '.':
        name = arg if type(arg) is str else _s(arg)
        if cur is None or (type(cur) is np.ndarray and cur.size == 0 and cur.dtype != object):
            S = MStruct()
        elif type(cur) is MStruct:
            S = cur if own else MStruct(cur.f, cur.h)
        else:
            raise MError('Unable to perform assignment because dot indexing is not supported for variables of this type.')
        if not rest:
            S.f[name] = rhs
            return S
        child = S.f.get(name)
        rc = sys.getrefcount(child)
        cown = _owned(child, rc)
        S.f[name] = _setv(child, cown, rest, rhs)
        return S
    if kind == '()':
        args = arg(cur if cur is not None else np.zeros((0, 0))) if (callable(arg) and type(arg) is not list) else arg
        if not rest:
            return _assign_val(cur, args, rhs, own)
        if cur is None or type(cur) is MStruct:
            ok = all((k is COLON) or (_f(k) == 1.0) for k in args)
            if ok:
                return _setv(cur, own, rest, rhs)
            raise MError('Struct arrays are not supported in this simulator yet (use cell arrays of structs instead).')
        if type(cur) is MCell:
            el = _aidx(cur.a, args)
            if el.size != 1:
                raise MError('Expected one output from a curly brace or dot indexing expression.')
            raise MError('Use braces {} to index into a cell array.')
        raise MError('Invalid use of a () index followed by further indexing in assignment.')
    if kind == '{}':
        if cur is None or (type(cur) is np.ndarray and cur.size == 0 and cur.dtype != object):
            C = MCell(np.empty((0, 0), dtype=object))
        elif type(cur) is MCell:
            C = cur if own else MCell(cur.a.copy())
        else:
            raise MError('Unable to perform assignment because brace indexing is not supported for variables of this type.')
        args = arg(C) if (callable(arg) and type(arg) is not list) else arg
        if not rest:
            box = np.empty((1, 1), dtype=object)
            box[0, 0] = rhs
            C.a = _assign_arr(C.a, args, box, True)
            return C
        try:
            el = _aidx(C.a, args)
            cur_el = el.reshape(-1)[0] if el.size == 1 else None
        except MError:
            cur_el = None
        new_el = _setv(cur_el, False, rest, rhs)
        box = np.empty((1, 1), dtype=object)
        box[0, 0] = new_el
        C.a = _assign_arr(C.a, args, box, True)
        return C
    raise MError('Invalid assignment.')

# ---------------------------------------------------------------- concatenation
def _ishomog_empty(x):
    return type(x) is np.ndarray and x.size == 0 and x.dtype != object

def _hcat(items):
    items = [x for x in items if x is not None]
    if not items:
        return np.zeros((0, 0))
    if any(type(x) is MCell for x in items):
        parts = []
        for x in items:
            if type(x) is MCell:
                parts.append(x.a)
            elif _ishomog_empty(x):
                continue
            else:
                b = np.empty((1, 1), dtype=object)
                b[0, 0] = x
                parts.append(b)
        parts = [p for p in parts if p.size or p.shape[0]]
        if not parts:
            return MCell(np.empty((0, 0), dtype=object))
        try:
            return MCell(np.concatenate([p for p in parts if p.size] or parts, axis=1))
        except ValueError:
            raise MError('Dimensions of arrays being concatenated are not consistent.')
    if any(type(x) is str for x in items):
        out = []
        for x in items:
            if type(x) is str:
                out.append(x)
            elif type(x) is MStruct or type(x) is MFunc:
                raise MError('Cannot concatenate a char array with a %s.' % _class(x))
            else:
                a = _arr(_n(x))
                out.append(''.join(chr(int(c)) for c in a.ravel(order='F') if c == c))
        return ''.join(out)
    if any(type(x) is MStruct for x in items):
        nz = [x for x in items if not _ishomog_empty(x)]
        if len(nz) == 1:
            return nz[0]
        raise MError('Struct arrays are not supported in this simulator yet.')
    if any(type(x) is MFunc for x in items):
        nz = [x for x in items if not _ishomog_empty(x)]
        if len(nz) == 1:
            return nz[0]
        raise MError('Arrays of function handles are not supported; use a cell array instead.')
    if len(items) == 1:
        x = items[0]
        return x
    arrs = []
    for x in items:
        a = _arr(x)
        if a.size == 0 and a.ndim == 2 and (a.shape[0] == 0 or a.shape[1] == 0):
            continue
        arrs.append(a)
    if not arrs:
        a0 = _arr(items[0])
        return a0 if a0.shape != (0, 0) else np.zeros((0, 0))
    if len(arrs) == 1:
        return _r(arrs[0])
    try:
        r = np.concatenate(_unify(arrs), axis=1)
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')
    return _r(r)

def _unify(arrs):
    kinds = set(a.dtype.kind for a in arrs)
    if kinds == {'b'}:
        return arrs
    if 'c' in kinds:
        return [a.astype(complex) for a in arrs]
    return [a.astype(float) if a.dtype.kind != 'f' else a for a in arrs]

def _vcat(items):
    items = [x for x in items if x is not None]
    if not items:
        return np.zeros((0, 0))
    if any(type(x) is MCell for x in items):
        parts = []
        for x in items:
            if type(x) is MCell:
                if x.a.size:
                    parts.append(x.a)
            elif _ishomog_empty(x):
                continue
            else:
                b = np.empty((1, 1), dtype=object)
                b[0, 0] = x
                parts.append(b)
        if not parts:
            return MCell(np.empty((0, 0), dtype=object))
        try:
            return MCell(np.concatenate(parts, axis=0))
        except ValueError:
            raise MError('Dimensions of arrays being concatenated are not consistent.')
    if any(type(x) is str for x in items):
        strs = [x for x in items if not (type(x) is str and len(x) == 0) and not _ishomog_empty(x)]
        if len(strs) == 1 and type(strs[0]) is str:
            return strs[0]
        if len(strs) == 0:
            return ''
        raise MError('Character matrices are not supported in this simulator; use a cell array {\'a\'; \'b\'} or strings instead.')
    if any(type(x) is MStruct or type(x) is MFunc for x in items):
        nz = [x for x in items if not _ishomog_empty(x)]
        if len(nz) == 1:
            return nz[0]
        raise MError('Struct/function-handle arrays are not supported; use a cell array instead.')
    if len(items) == 1:
        return items[0]
    arrs = []
    for x in items:
        a = _arr(x)
        if a.size == 0 and a.ndim == 2 and (a.shape[0] == 0 or a.shape[1] == 0):
            continue
        arrs.append(a)
    if not arrs:
        return np.zeros((0, 0))
    if len(arrs) == 1:
        return _r(arrs[0])
    try:
        r = np.concatenate(_unify(arrs), axis=0)
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')
    return _r(r)

def _mat(rows):
    if not rows:
        return np.zeros((0, 0))
    if len(rows) == 1:
        row = rows[0]
        if len(row) == 1:
            x = row[0]
            if type(x) is MCell or type(x) is str or type(x) is MStruct or type(x) is MFunc:
                return x
            return _r(x) if type(x) is np.ndarray else (float(x) if type(x) is int else x)
        # fast path: all python floats
        if all(type(x) is float for x in row):
            return np.array([row])
        return _hcat(row)
    hs = [_hcat(r) for r in rows]
    return _vcat(hs)

def _cellv(rows):
    rws = []
    for r in rows:
        objs = []
        for x in r:
            b = np.empty((1, 1), dtype=object)
            b[0, 0] = x
            objs.append(b)
        if not objs:
            continue
        try:
            rws.append(np.concatenate(objs, axis=1))
        except ValueError:
            raise MError('Dimensions of arrays being concatenated are not consistent.')
    if not rws:
        return MCell(np.empty((0, 0), dtype=object))
    try:
        return MCell(np.concatenate(rws, axis=0))
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')

# ---------------------------------------------------------------- functions & calls
_UF = {}         # user functions
_SC = {}         # scripts
_BI = {}         # builtins
_G = {}          # globals
_LN = ['script', 0]

def bi(*names):
    def deco(f):
        for n in names:
            _BI[n] = f
        return f
    return deco

def _lookup(name):
    f = _UF.get(name)
    if f is not None:
        return f
    f = _BI.get(name)
    if f is not None:
        return f
    s = _SC.get(name)
    if s is not None:
        def runscript(*a, nargout=1):
            if a:
                raise MError('Attempt to execute SCRIPT %s as a function.' % name)
            try:
                s(_BASE)
            except _SRet:
                pass
            return None
        return runscript
    return None

def _unrec(name):
    return MError("Unrecognized function or variable '%s'." % name)

def _call(name, args, nargout=1):
    f = _lookup(name)
    if f is None:
        raise _unrec(name)
    r = f(*args, nargout=nargout)
    return r

def _ci(V, name, args, nargout=1):
    if name in V:
        return _idx(V[name], args, nargout)
    if callable(args) and type(args) is not list:
        raise MError("'end' cannot be used here because '%s' is not a variable." % name)
    return _call(name, args, nargout)

def _vr(V, name, nargout=1):
    try:
        return V[name]
    except KeyError:
        pass
    f = _lookup(name)
    if f is None:
        raise _unrec(name)
    return f(nargout=nargout)

def _gv(V, name):
    try:
        return V[name]
    except KeyError:
        raise _unrec(name)

def _fh(name):
    def fn(*a, nargout=1):
        return _call(name, a, nargout)
    return MFunc(fn, '@' + name)

def _cap(V, names):
    return {n: V[n] for n in names if n in V}

def _bind(C, params, a, src):
    if len(a) > len(params) and not (params and params[-1] == 'varargin'):
        raise MError('Too many input arguments.')
    W = dict(C)
    if params and params[-1] == 'varargin':
        fixed = params[:-1]
        for i, p in enumerate(fixed):
            if i < len(a):
                W[p] = a[i]
        W['varargin'] = _tocell_row(list(a[len(fixed):]))
    else:
        for i, p in enumerate(params):
            if i < len(a):
                W[p] = a[i]
    return W

def _tocell_row(lst):
    a = np.empty((1, len(lst)), dtype=object)
    for i, v in enumerate(lst):
        a[0, i] = v
    return MCell(a)

def _anon(maker, captured, src, nparams):
    return MFunc(maker(captured), src, nparams)

def _bindargs(V, a, params, fname):
    if params and params[-1] == 'varargin':
        fixed = params[:-1]
        for i, p in enumerate(fixed):
            if i < len(a):
                V[p] = a[i]
        V['varargin'] = _tocell_row(list(a[len(fixed):]))
    else:
        if len(a) > len(params):
            raise MError('Too many input arguments.')
        for i, p in enumerate(params):
            if i < len(a):
                V[p] = a[i]
    V['nargin'] = float(len(a))

def _outs(V, outs, nargout, fname):
    if not outs:
        if nargout > 1:
            raise MError('Too many output arguments.')
        return None
    if outs[-1] == 'varargout':
        vo = V.get('varargout')
        fixed = outs[:-1]
        vals = []
        for o in fixed:
            vals.append(V.get(o))
        if vo is not None and type(vo) is MCell:
            vals.extend(list(vo.a.ravel(order='F')))
        need = max(nargout, 1)
        if nargout == 0:
            return vals[0] if vals else None
        if len(vals) < need:
            raise MError('Output argument "varargout" (and possibly others) not assigned a value in the execution with "%s" function.' % fname)
        for i in range(need):
            if vals[i] is None:
                raise MError('Output argument "%s" (and possibly others) not assigned a value in the execution with "%s" function.' % (fixed[i] if i < len(fixed) else 'varargout', fname))
        return vals[0] if need == 1 else tuple(vals[:need])
    if nargout > len(outs):
        raise MError('Too many output arguments.')
    if nargout <= 1:
        v = V.get(outs[0])
        if v is None and nargout == 1:
            raise MError('Output argument "%s" (and possibly others) not assigned a value in the execution with "%s" function.' % (outs[0], fname))
        return v
    vals = []
    for o in outs[:nargout]:
        v = V.get(o)
        if v is None:
            raise MError('Output argument "%s" (and possibly others) not assigned a value in the execution with "%s" function.' % (o, fname))
        vals.append(v)
    return tuple(vals)

def _multi(r, n):
    """normalise a multi-output result to a tuple of length n"""
    if type(r) is tuple:
        if len(r) < n:
            raise MError('Too many output arguments.')
        return r
    if n <= 1:
        return (r,)
    if type(r) is list:
        if len(r) < n:
            raise MError('Insufficient number of outputs from right hand side of equal sign to satisfy assignment.')
        return tuple(r)
    raise MError('Too many output arguments.')

def _addtrace(ex, ln):
    tr = getattr(ex, '_mtrace', None)
    if tr is None:
        tr = []
        try:
            ex._mtrace = tr
        except Exception:
            return
    tr.append((ln[0], ln[1]))

def _sw(v, c):
    """switch-case match"""
    if type(c) is MCell:
        return any(_sw(v, x) for x in c.a.ravel(order='F'))
    if type(v) is str or type(c) is str:
        return type(v) is str and type(c) is str and v == c
    try:
        cv = _n(c)
        vv = _n(v)
        if _numel(cv) != 1 or _numel(vv) != 1:
            return False
        return _f(vv) == _f(cv)
    except MError:
        return False

class MException(MStruct):
    pass

def _mexc(ex):
    msg, ident = _errmsg(ex)
    S = MStruct({'message': msg, 'identifier': ident, 'stack': MStruct({'name': _LN[0], 'line': float(_LN[1])})})
    return S

def _errmsg(ex):
    if isinstance(ex, MError):
        return ex.msg, ex.ident
    if isinstance(ex, KeyError):
        k = ex.args[0] if ex.args else '?'
        return "Unrecognized function or variable '%s'." % k, 'MATLAB:UndefinedFunction'
    if isinstance(ex, RecursionError):
        return 'Maximum recursion limit reached.', 'MATLAB:recursionLimit'
    if isinstance(ex, MemoryError):
        return 'Out of memory. The array is too large for the browser.', 'MATLAB:nomem'
    if isinstance(ex, np.linalg.LinAlgError):
        return 'Linear algebra error: %s' % ex, 'MATLAB:linalg'
    if isinstance(ex, ValueError) and 'broadcast' in str(ex):
        return 'Arrays have incompatible sizes for this operation.', 'MATLAB:sizeDimensionsMustMatch'
    if isinstance(ex, TypeError):
        s = str(ex)
        if 'nargout' in s and 'unexpected keyword' in s:
            return 'Too many output arguments.', 'MATLAB:TooManyOutputs'
        m = re.search(r'takes (?:from \d+ to )?(\d+) positional arguments? but (\d+) (?:were|was) given', s)
        if m:
            return 'Too many input arguments.', 'MATLAB:TooManyInputs'
        m = re.search(r'missing (\d+) required positional argument', s)
        if m:
            return 'Not enough input arguments.', 'MATLAB:minrhs'
        return 'Invalid argument type: %s' % s, 'MATLAB:invalidType'
    if isinstance(ex, ZeroDivisionError):
        return 'Division by zero.', ''
    if isinstance(ex, IndexError):
        return 'Index exceeds array bounds.', 'MATLAB:badsubscript'
    return '%s: %s' % (type(ex).__name__, ex), ''

# ---------------------------------------------------------------- display
_FMT = {'mode': 'short', 'compact': False}
_TERMW = [100]

def _fmt_e(x, d):
    s = ('%.' + str(d) + 'e') % x
    return s

def _fmt_scalar(x):
    if type(x) is bool:
        return '1' if x else '0'
    if type(x) is complex:
        return _fmt_cplx(x)
    if x != x:
        return 'NaN'
    if x == math.inf:
        return 'Inf'
    if x == -math.inf:
        return '-Inf'
    mode = _FMT['mode']
    ax = abs(x)
    if mode in ('shortg', 'shortG'):
        return _g(x, 5)
    if mode in ('longg', 'longG'):
        return _g(x, 15)
    if x == int(x) and ax < 1e9:
        return '%d' % int(x)
    if mode == 'long':
        if 1e-3 <= ax < 100:
            return '%.15f' % x if ax < 10 else '%.14f' % x
        return _fmt_e(x, 15)
    if mode == 'shorte':
        return _fmt_e(x, 4)
    if mode == 'longe':
        return _fmt_e(x, 15)
    if 1e-3 <= ax < 1e3:
        return '%.4f' % x
    if ax == 0:
        return '0'
    return _fmt_e(x, 4)

def _g(x, p):
    if x != x:
        return 'NaN'
    if x == math.inf:
        return 'Inf'
    if x == -math.inf:
        return '-Inf'
    s = ('%.' + str(p) + 'g') % x
    return s

def _fmt_cplx(z):
    re_, im = z.real, z.imag
    d = 15 if _FMT['mode'] == 'long' else 4
    def f(v):
        if v != v:
            return 'NaN'
        if abs(v) == math.inf:
            return 'Inf'
        if abs(v) >= 1e5 or (abs(v) < 1e-3 and v != 0):
            return _fmt_e(v, d)
        return ('%.' + str(d) + 'f') % v
    sign = '-' if (im < 0 or (im == 0 and math.copysign(1, im) < 0)) else '+'
    return '%s %s %si' % (f(re_), sign, f(abs(im)))

def _mat_cells(A):
    """2-D real/complex array -> (header, list of row lists of strings, width)"""
    mode = _FMT['mode']
    if A.dtype == bool:
        cells = [['1' if v else '0' for v in row] for row in A]
        return '', cells, 4
    if A.dtype.kind == 'c':
        cells = [[_fmt_cplx(complex(v)) for v in row] for row in A]
        w = max(len(c) for r in cells for c in r) + 3
        return '', cells, w
    fin = A[np.isfinite(A)]
    if mode in ('shortg', 'shortG', 'longg', 'longG'):
        p = 5 if mode.startswith('short') else 15
        cells = [[_g(float(v), p) for v in row] for row in A]
        w = max(len(c) for r in cells for c in r) + 3
        return '', cells, max(w, 6)
    allint = fin.size == 0 or (np.all(fin == np.round(fin)) and np.max(np.abs(fin)) < 1e9)
    if allint:
        def fi(v):
            if v != v:
                return 'NaN'
            if v == math.inf:
                return 'Inf'
            if v == -math.inf:
                return '-Inf'
            return '%d' % int(v)
        cells = [[fi(v) for v in row] for row in A]
        w = max(len(c) for r in cells for c in r)
        return '', cells, max(w + 2, 6) if w <= 4 else w + 3
    d = 15 if mode == 'long' else 4
    maxabs = float(np.max(np.abs(fin))) if fin.size else 0.0
    header = ''
    scale = 1.0
    if maxabs >= 1e3 or (maxabs < 1e-3 and maxabs > 0):
        e = int(math.floor(math.log10(maxabs)))
        scale = 10.0 ** e
        header = '   1.0e%s%02d *\n\n' % ('+' if e >= 0 else '-', abs(e))
    def ff(v):
        if v != v:
            return 'NaN'
        if v == math.inf:
            return 'Inf'
        if v == -math.inf:
            return '-Inf'
        if v == 0:
            return '0'
        return ('%.' + str(d) + 'f') % (v / scale)
    cells = [[ff(float(v)) for v in row] for row in A]
    w = max(len(c) for r in cells for c in r)
    return header, cells, max(w + 3, 10 if d == 4 else 20)

def _mat_body(A):
    header, cells, w = _mat_cells(A)
    ncol = A.shape[1]
    per = max(1, (_TERMW[0] - 2) // w)
    out = [header] if header else []
    if ncol <= per:
        for r in cells:
            out.append(''.join(c.rjust(w) for c in r) + '\n')
        return ''.join(out)
    for s in range(0, ncol, per):
        e = min(ncol, s + per)
        if e - s == 1:
            out.append('  Column %d\n\n' % (s + 1))
        elif e == ncol:
            out.append('  Columns %d through %d\n\n' % (s + 1, e))
        else:
            out.append('  Columns %d through %d\n\n' % (s + 1, e))
        for r in cells:
            out.append(''.join(c.rjust(w) for c in r[s:e]) + '\n')
        if e < ncol:
            out.append('\n')
    return ''.join(out)

def _summ(v, inner=False):
    """short summary for struct fields / cell contents"""
    t = type(v)
    if t is float or t is int:
        return _fmt_scalar(float(v))
    if t is bool:
        return '1' if v else '0'
    if t is complex:
        return _fmt_cplx(v)
    if t is str:
        return "'" + v + "'"
    if t is np.ndarray:
        if v.size == 0:
            return '[]' if not inner else '0×0 double' if v.shape == (0, 0) else '%s %s' % (_szstr(v.shape), _class(v))
        if v.ndim == 2 and v.shape[0] == 1 and v.shape[1] <= 10 and v.dtype.kind in 'fb':
            fl = [('1' if x else '0') if v.dtype == bool else (_g(float(x), 5)) for x in v[0]]
            return '[' + ' '.join(fl) + ']'
        return '%s %s' % (_szstr(v.shape), _class(v))
    if t is MCell:
        return '{%s cell}' % _szstr(v.a.shape) if not inner else '%s cell' % _szstr(v.a.shape)
    if t is MStruct:
        return '[1×1 struct]' if not inner else '1×1 struct'
    if t is MFunc:
        return v.src
    if t is MGridInterp:
        return '[1×1 griddedInterpolant]'
    return str(v)

def _cell_item(v):
    t = type(v)
    if t is float or t is int or t is bool or t is complex:
        return '{[' + _summ(v) + ']}'
    if t is str:
        return "{'" + v + "'}"
    if t is np.ndarray:
        if v.size == 0:
            return '{%s %s}' % (_szstr(v.shape), _class(v))
        if v.ndim == 2 and v.shape[0] == 1 and v.shape[1] <= 6 and v.dtype.kind in 'fb':
            return '{' + _summ(v) + '}'
        return '{%s %s}' % (_szstr(v.shape), _class(v))
    if t is MCell:
        return '{%s cell}' % _szstr(v.a.shape)
    if t is MStruct:
        return '{1×1 struct}'
    if t is MFunc:
        return '{' + v.src + '}'
    return '{?}'

def _body(x):
    """display body without name (used by disp)"""
    t = type(x)
    if t is float or t is int:
        v = float(x)
        if v == v and abs(v) != math.inf and v != int(v) and not (1e-3 <= abs(v) < 1e3) and _FMT['mode'] in ('short', 'long'):
            return '   ' + _fmt_scalar(v) + '\n'
        return _mat_body(np.array([[x]]))
    if t is complex or t is bool:
        return _mat_body(np.array([[x]]))
    if t is str:
        return x + '\n'
    if t is np.ndarray:
        if x.size == 0:
            return ''
        if x.ndim > 2:
            out = []
            sl = x.reshape(x.shape[0], x.shape[1], -1, order='F')
            for k in range(sl.shape[2]):
                idx = np.unravel_index(k, x.shape[2:], order='F')
                out.append('(:,:,%s) =\n\n' % ','.join(str(i + 1) for i in idx))
                out.append(_mat_body(sl[:, :, k]) + '\n')
            return ''.join(out)
        return _mat_body(x)
    if t is MCell:
        a = x.a
        if a.size == 0:
            return ''
        if a.ndim > 2:
            a = a.reshape(a.shape[0], -1, order='F')
        cells = [[_cell_item(v) for v in row] for row in a]
        w = [max(len(cells[i][j]) for i in range(len(cells))) for j in range(a.shape[1])]
        lines = []
        for r in cells:
            lines.append('    ' + '    '.join(c.ljust(w[j]) for j, c in enumerate(r)).rstrip() + '\n')
        return ''.join(lines)
    if t is MStruct:
        if not x.f:
            return ''
        w = max(len(k) for k in x.f)
        return ''.join('    %s: %s\n' % (k.rjust(w), _summ(v)) for k, v in x.f.items())
    if t is MFunc:
        return '    ' + x.src + '\n'
    if t is MGridInterp:
        return '  griddedInterpolant with properties:\n\n' + ''.join('    %s: %s\n' % (k, _summ(v)) for k, v in x.props().items())
    if x is None:
        return ''
    return str(x) + '\n'

def _dispstr(name, x):
    t = type(x)
    if t is float or t is int:
        return '%s = %s\n' % (name, _fmt_scalar(float(x)))
    if t is complex:
        return '%s = %s\n' % (name, _fmt_cplx(x))
    if t is bool:
        return '%s =\n\n  logical\n\n   %d\n\n' % (name, 1 if x else 0)
    if t is str:
        return "%s =\n\n    '%s'\n\n" % (name, x)
    if t is np.ndarray:
        if x.size == 0:
            if x.shape == (0, 0):
                return '%s =\n\n     []\n\n' % name
            kind = 'row vector' if (x.ndim == 2 and x.shape[0] == 1) else ('column vector' if (x.ndim == 2 and x.shape[1] == 1) else 'array')
            return '%s =\n\n  %s empty %s %s\n\n' % (name, _szstr(x.shape), _class(x), kind)
        if x.dtype == bool:
            return '%s =\n\n  %s logical array\n\n%s\n' % (name, _szstr(x.shape), _body(x))
        if x.ndim > 2:
            out = []
            sl = x.reshape(x.shape[0], x.shape[1], -1, order='F')
            for k in range(sl.shape[2]):
                idx = np.unravel_index(k, x.shape[2:], order='F')
                out.append('%s(:,:,%s) =\n\n' % (name, ','.join(str(i + 1) for i in idx)))
                out.append(_mat_body(sl[:, :, k]) + '\n')
            return ''.join(out)
        return '%s =\n\n%s\n' % (name, _mat_body(x))
    if t is MCell:
        if x.a.size == 0:
            return '%s =\n\n  %s empty cell array\n\n' % (name, _szstr(x.a.shape))
        return '%s =\n\n  %s cell array\n\n%s\n' % (name, _szstr(x.a.shape), _body(x))
    if t is MStruct:
        if not x.f:
            return '%s = \n\n  struct with no fields.\n\n' % name
        return '%s = \n\n  struct with fields:\n\n%s\n' % (name, _body(x))
    if t is MFunc:
        return '%s =\n\n  function_handle with value:\n\n    %s\n\n' % (name, x.src)
    if t is MGridInterp:
        return '%s = \n\n%s\n' % (name, _body(x))
    if x is None:
        return ''
    return '%s = %s\n' % (name, x)

def _show(name, x):
    _out(_dispstr(name, x))

def _ans(V, val, show):
    if val is None:
        return
    V['ans'] = val
    if show:
        _show('ans', val)

def _exs(V, name, show):
    """expression statement consisting of a bare identifier"""
    if name in V:
        if show:
            _show(name, V[name])
        return
    f = _lookup(name)
    if f is None:
        raise _unrec(name)
    r = f(nargout=0)
    _ans(V, r, show)

# ---------------------------------------------------------------- misc helpers for builtins
def _dimarg(x, dim):
    """0-based axis: given or first non-singleton"""
    if dim is not None:
        d = _i(dim)
        if d < 1:
            raise MError('Dimension argument must be a positive integer scalar.')
        return d - 1
    shp = _shape(x)
    for i, s in enumerate(shp):
        if s != 1:
            return i
    return 0

def _isopt(x, *names):
    return type(x) is str and x.lower() in names

def _pad_axis(A, ax):
    if ax >= A.ndim:
        A = A.reshape(A.shape + (1,) * (ax + 1 - A.ndim))
    return A

def _squeeze_tail(r):
    while r.ndim > 2 and r.shape[-1] == 1:
        r = r.reshape(r.shape[:-1])
    return r

def _tocol(x):
    return _na(x).reshape(-1, 1, order='F')

def _flat(x):
    return _na(x).ravel(order='F')

def _bool_out(x):
    return _r(np.asarray(x, dtype=bool))

def _callf(f, *args, nargout=1):
    if type(f) is MFunc:
        return f(*args, nargout=nargout)
    if type(f) is str:
        return _call(f, list(args), nargout)
    if type(f) is MGridInterp:
        return f.call(list(args))
    raise MError('Expected a function handle (e.g. @myfun or @(x) ...).')

def _sizeargs(args, fname='zeros'):
    """parse zeros(n), zeros(m,n,...), zeros([m n]) ; returns shape tuple and remaining options"""
    dims = []
    opts = []
    for a in args:
        if type(a) is str:
            opts.append(a)
        else:
            dims.append(a)
    if not dims:
        return (1, 1), opts
    if len(dims) == 1:
        d = _flat(dims[0])
        if d.size == 1:
            n = max(int(d[0]), 0)
            return (n, n), opts
        shape = tuple(max(int(v), 0) for v in d)
    else:
        shape = tuple(max(_i(v), 0) for v in dims)
    while len(shape) > 2 and shape[-1] == 1:
        shape = shape[:-1]
    if len(shape) == 1:
        shape = (shape[0], shape[0])
    return shape, opts

# ---------------------------------------------------------------- MATLAB-like random numbers
class _RNG(object):
    def __init__(self):
        self.seed(0)
    def seed(self, s):
        s = int(s)
        self.rs = np.random.RandomState(5489 if s == 0 else s)
        self.s = s
_R = _RNG()

# ---------------------------------------------------------------- griddedInterpolant
class MGridInterp(object):
    def __init__(self, grids, values, method='linear', extrap=None):
        self.grids = grids
        self.values = values
        self.method = method
        self.extrap = extrap if extrap is not None else method
        self._build()
    def _build(self):
        from scipy import interpolate
        g = self.grids
        if len(g) == 1:
            x = g[0]
            v = self.values.reshape(-1)
            self.f = _interp1_fn(x, v, self.method, 'extrap' if self.extrap != 'none' else None)
        else:
            m = {'linear': 'linear', 'nearest': 'nearest', 'cubic': 'cubic', 'spline': 'cubic', 'pchip': 'pchip', 'makima': 'linear'}.get(self.method, 'linear')
            self.f = interpolate.RegularGridInterpolator(tuple(g), self.values, method=m, bounds_error=False, fill_value=None if self.extrap != 'none' else np.nan)
    def call(self, args):
        if len(self.grids) == 1:
            xq = _na(args[0])
            return _r(self.f(xq))
        if len(args) == 1 and type(args[0]) is MCell:
            gs = [np.ravel(_na(c)) for c in args[0].a.ravel(order='F')]
            mesh = np.meshgrid(*gs, indexing='ij')
            pts = np.stack([m.ravel() for m in mesh], axis=-1)
            return _r(self.f(pts).reshape(mesh[0].shape))
        if len(args) == 1:
            P = _na(args[0])
            return _r(self.f(P).reshape(-1, 1))
        arrs = [_na(a) for a in args]
        shp = np.broadcast(*arrs).shape
        pts = np.stack([np.broadcast_to(a, shp).ravel() for a in arrs], axis=-1)
        return _r(self.f(pts).reshape(shp))
    def props(self):
        gv = self.grids[0].reshape(1, -1) if len(self.grids) == 1 else _tocell_row([g.reshape(1, -1) for g in self.grids])
        return {'GridVectors': gv, 'Values': _r(self.values), 'Method': self.method, 'ExtrapolationMethod': self.extrap}
    def getprop(self, n):
        p = self.props()
        if n in p:
            return p[n]
        raise MError('Unrecognized property "%s" of griddedInterpolant.' % n)

def _interp1_fn(x, v, method, extrap):
    """returns callable f(xq ndarray) -> values (shape xq.shape + v.shape[1:])"""
    from scipy import interpolate
    x = np.asarray(x, float).ravel()
    order = np.argsort(x, kind='stable')
    x = x[order]
    v = np.asarray(v)[order]
    if np.any(np.diff(x) == 0):
        raise MError('The grid vectors must contain unique points.')
    m = method.lower()
    if m in ('linear', '*linear'):
        if v.ndim == 1:
            def f(xq):
                xq = np.asarray(xq, float)
                r = np.interp(xq, x, v)
                if extrap == 'extrap':
                    lo = xq < x[0]
                    hi = xq > x[-1]
                    if np.any(lo):
                        r[lo] = v[0] + (xq[lo] - x[0]) * (v[1] - v[0]) / (x[1] - x[0])
                    if np.any(hi):
                        r[hi] = v[-1] + (xq[hi] - x[-1]) * (v[-1] - v[-2]) / (x[-1] - x[-2])
                elif extrap is None:
                    r = np.where((xq < x[0]) | (xq > x[-1]), np.nan, r)
                elif not isinstance(extrap, str):
                    r = np.where((xq < x[0]) | (xq > x[-1]), extrap, r)
                return r
            return f
        ip = interpolate.interp1d(x, v, axis=0, kind='linear', bounds_error=False,
                                  fill_value='extrapolate' if extrap == 'extrap' else (np.nan if extrap is None else extrap), assume_sorted=True)
        return ip
    if m in ('nearest', 'previous', 'next'):
        ip = interpolate.interp1d(x, v, axis=0, kind=m, bounds_error=False,
                                  fill_value='extrapolate' if extrap == 'extrap' else (np.nan if extrap is None else extrap), assume_sorted=True)
        return ip
    if m in ('spline', 'pchip', 'cubic', 'makima', 'v5cubic'):
        if m == 'spline':
            ip = interpolate.CubicSpline(x, v, axis=0, bc_type='not-a-knot', extrapolate=True)
        elif m == 'makima':
            ip = interpolate.Akima1DInterpolator(x, v, axis=0, method='makima', extrapolate=True)
        else:
            ip = interpolate.PchipInterpolator(x, v, axis=0, extrapolate=True)
        if extrap in ('extrap', None) and m != 'linear':
            if extrap == 'extrap' or extrap is None:
                return ip
        def g(xq):
            xq = np.asarray(xq, float)
            r = ip(xq)
            mask = (xq < x[0]) | (xq > x[-1])
            fill = np.nan if (extrap is None or extrap == 'none') else extrap
            if np.any(mask):
                r = np.array(r, dtype=float)
                r[mask] = fill
            return r
        return g
    raise MError("Invalid interpolation method '%s'." % method)

# ---------------------------------------------------------------- execution entry points
_BASE = {}

def _format_error(ex):
    msg, ident = _errmsg(ex)
    tr = getattr(ex, '_mtrace', None) or []
    lines = []
    if isinstance(ex, MError) and getattr(ex, '_mfunc', None):
        lines.append('Error using %s\n' % ex._mfunc)
    lines.append(msg + '\n')
    for (fn, ln) in tr:
        if fn and ln:
            lines.append('\nError in %s (line %d)' % (fn, ln))
    if tr:
        lines.append('\n')
    return ''.join(lines), msg

def run_python(src, context='script'):
    """Execute translated code; returns (ok, error_text)."""
    G = _NS
    try:
        code = compile(src, '<matlab>', 'exec')
    except SyntaxError as e:
        return False, 'Internal translation error: %s (line %s)\n' % (e.msg, e.lineno)
    try:
        exec(code, G)
        main = G.get('__main__')
        if main is not None:
            try:
                main(_BASE)
            except _SRet:
                pass
            finally:
                G.pop('__main__', None)
        return True, ''
    except KeyboardInterrupt:
        return False, 'Operation terminated by user.\n'
    except BaseException as e:
        if isinstance(e, SystemExit):
            return False, 'Execution stopped.\n'
        _addtrace(e, list(_LN)) if not getattr(e, '_mtrace', None) else _addtrace(e, list(_LN))
        txt, msg = _format_error(e)
        _LASTERR[0] = msg
        return False, txt
    finally:
        _flush_figs()

_LASTERR = ['']
_NS = {}

def _init_ns():
    g = globals()
    for k, v in list(g.items()):
        if k.startswith('_') and not k.startswith('__'):
            _NS[k] = v
    _NS['COLON'] = COLON
    _NS['np'] = np
    _NS['math'] = math
    _NS['MCell'] = MCell
    _NS['MStruct'] = MStruct
    _NS['MFunc'] = MFunc
    _NS['MError'] = MError
    _NS['_BASE'] = _BASE

# figure flushing defined in plotting module part
def _flush_figs():
    pass

# --------------------------------------------------------------------------- builtins are in mlrt_lib.py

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
    v = _R.rs.standard_normal(int(np.prod(shp))).reshape(shp, order='F')
    return _r(v)
@bi('randi')
def _b_randi(lim, *a, nargout=1):
    L = _flat(lim)
    lo, hi = (1, int(L[0])) if L.size == 1 else (int(L[0]), int(L[1]))
    shp, _ = _sizeargs(a)
    v = _R.rs.randint(lo, hi + 1, size=int(np.prod(shp))).reshape(shp, order='F').astype(float)
    return _r(v)
@bi('randperm')
def _b_randperm(n, k=None, nargout=1):
    p = _R.rs.permutation(_i(n)) + 1.0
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
    z = _R.rs.standard_normal(int(np.prod(shp))).reshape(shp, order='F')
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
    z = _R.rs.standard_normal(m * mu.size).reshape((m, mu.size), order='F')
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
    x = _flat(x); y = x if y is None else _flat(y)
    if z is not None:
        X, Y, Z = np.meshgrid(x, y, _flat(z))
        return (_r(X), _r(Y), _r(Z))[:max(nargout, 1)] if nargout > 1 else _r(X)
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
        r = np.where(np.isinf(B) & np.isfinite(A), np.where(np.sign(A) == np.sign(B), A, B) if True else r, r)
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
@bi('any')
def _b_any(x, dim=None, nargout=1):
    if type(dim) is str: return bool(np.any(_lbool(x)))
    X = _arr(_lbool(x)) if type(x) is not np.ndarray or x.dtype != bool else x
    if X.size == 0 and dim is None: return False
    ax = _dimarg(X, dim)
    return _r(_squeeze_tail(np.any(X, axis=ax, keepdims=True)))
@bi('all')
def _b_all(x, dim=None, nargout=1):
    if type(dim) is str: return bool(np.all(_lbool(x)))
    X = _arr(_lbool(x)) if type(x) is not np.ndarray or x.dtype != bool else x
    if X.size == 0 and dim is None: return True
    ax = _dimarg(X, dim)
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
@bi('cond')
def _b_cond(x, p=None, nargout=1): return float(np.linalg.cond(_na(x)))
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
def _b_filter(b, a, x, nargout=1):
    from scipy import signal
    X = _na(x)
    r = signal.lfilter(_flat(b), _flat(a), X, axis=_dimarg(X, None))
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
            return _sprintf(fmt, [x])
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
def _b_strsplit(s, d=' ', nargout=1):
    s = _s(s)
    if type(d) is MCell:
        ds = [x for x in d.a.ravel()]
        parts = re.split('|'.join(re.escape(x) for x in ds), s)
    else:
        parts = s.split(_s(d)) if _s(d) != ' ' else re.split(r' +', s)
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
    flags = re.IGNORECASE if any(type(v) is str and v == 'ignorecase' for v in o) else 0
    if type(s) is MCell:
        return MCell(np.vectorize(lambda t: re.sub(_mre(p), rep, t, flags=flags), otypes=[object])(s.a))
    return re.sub(_mre(p), rep, _s(s), flags=flags)
@bi('regexp', 'regexpi')
def _b_regexp(s, p, *o, nargout=1):
    s = _s(s); pat = re.compile(_mre(p))
    opts = [v.lower() for v in o if type(v) is str]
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
            return _tocell_row(pat.split(s))
    kinds = [v for v in opts if v in ('match', 'tokens', 'names', 'start', 'end', 'split')]
    if not kinds: kinds = ['start', 'end', 'tokenextents', 'match', 'tokens', 'names', 'split']
    res = [mk(k) if k != 'tokenextents' else MCell(np.empty((0, 0), object)) for k in kinds]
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
    res = [np.empty(shape, dtype=object) for _ in range(nout)]
    for k in range(n):
        vals = [c.reshape(-1, order='F')[k] for c in cells]
        r = call(*vals, nargout=nout)
        r = _multi(r, nout) if nout > 1 else (r,)
        for o in range(nout):
            res[o].reshape(-1, order='F')[k] = r[o]
    if uniform:
        outs = []
        for o in range(nout):
            arr = np.empty(shape)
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
    res = [np.empty(shape, dtype=object) for _ in range(nout)]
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
            arr = np.empty(shape)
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
@bi('version')
def _b_version(*a, nargout=1): return '9.14 (MATLAB Web simulator, NumPy/SciPy engine)'
@bi('ver')
def _b_ver(*a, nargout=1):
    import scipy
    _out('-----------------------------------------------------------------\nMATLAB Web (trình mô phỏng phục vụ nghiên cứu — kết quả tham khảo, không thay thế MATLAB của MathWorks)\nEngine: Python %s, NumPy %s, SciPy %s (Pyodide/WebAssembly)\n-----------------------------------------------------------------\n' % (sys.version.split()[0], np.__version__, scipy.__version__))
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
def _b_pwd(*a, nargout=1): return '/MATLAB Drive'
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
def _b_isfile(name, nargout=1): return _s(name).split('/')[-1] in _FS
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

# -*- coding: utf-8 -*-
# Graphics state for the MATLAB Web simulator. Concatenated after mlrt_lib.py.
# Figures are kept as plain dicts and sent to the browser (Plotly renderer) as JSON.

_FIGS = {}
_FIGORDER = []
_CURFIG = [None]
_DIRTY = set()
_CLOSED = set()
_HANDLES = {}
_HID = [100.0]

_COLORORDER = ['#0072BD', '#D95319', '#EDB120', '#7E2F8E', '#77AC30', '#4DBEEE', '#A2142F']
_CNAMES = {'r': '#FF0000', 'g': '#00FF00', 'b': '#0000FF', 'c': '#00FFFF', 'm': '#FF00FF', 'y': '#FFFF00', 'k': '#000000', 'w': '#FFFFFF',
           'red': '#FF0000', 'green': '#00FF00', 'blue': '#0000FF', 'cyan': '#00FFFF', 'magenta': '#FF00FF', 'yellow': '#FFFF00',
           'black': '#000000', 'white': '#FFFFFF', 'none': 'rgba(0,0,0,0)'}
_MARKERS = {'o': 'circle', '+': 'cross-thin-open', '*': 'asterisk-open', '.': 'circle', 'x': 'x-thin-open', 's': 'square',
            'd': 'diamond', '^': 'triangle-up', 'v': 'triangle-down', '<': 'triangle-left', '>': 'triangle-right',
            'p': 'star', 'h': 'hexagram', 'square': 'square', 'diamond': 'diamond', 'pentagram': 'star', 'hexagram': 'hexagram'}
_DASH = {'-': 'solid', '--': 'dash', ':': 'dot', '-.': 'dashdot', 'none': None}

def _newhandle(obj):
    _HID[0] += 1
    _HANDLES[_HID[0]] = obj
    return _HID[0]

def _newfig(num=None):
    if num is None:
        num = 1
        while num in _FIGS:
            num += 1
    fig = {'id': int(num), 'name': '', 'axes': {}, 'axorder': [], 'cur': None, 'grid': None, 'sgtitle': '',
           'tiled': None, 'tilecount': 0, 'numbertitle': True}
    _FIGS[int(num)] = fig
    if int(num) not in _FIGORDER:
        _FIGORDER.append(int(num))
    _CLOSED.discard(int(num))
    _CURFIG[0] = int(num)
    _DIRTY.add(int(num))
    return fig

def _gcf():
    n = _CURFIG[0]
    if n is None or n not in _FIGS:
        return _newfig()
    return _FIGS[n]

def _newax(fig, key, pos):
    ax = {'key': key, 'pos': pos, 'traces': [], 'title': '', 'subtitle': '', 'xlabel': '', 'ylabel': '', 'zlabel': '',
          'legend': None, 'legendloc': 'northeast', 'grid': False, 'minorgrid': False, 'xlim': None, 'ylim': None, 'zlim': None,
          'xscale': 'linear', 'yscale': 'linear', 'equal': False, 'tight': False, 'hold': False, 'ci': 0, 'is3d': False,
          'view': None, 'shapes': [], 'texts': [], 'box': True, 'colorbar': False, 'colormap': 'parula', 'axisoff': False,
          'xticks': None, 'yticks': None, 'xticklabels': None, 'yticklabels': None, 'fontsize': None, 'clim': None, 'ydir': 'normal'}
    fig['axes'][key] = ax
    if key not in fig['axorder']:
        fig['axorder'].append(key)
    fig['cur'] = key
    ax['h'] = _newhandle(('ax', fig['id'], key))
    return ax

def _gca():
    fig = _gcf()
    if fig['cur'] is None or fig['cur'] not in fig['axes']:
        return _newax(fig, 'main', None)
    return fig['axes'][fig['cur']]

def _touch():
    _DIRTY.add(_gcf()['id'])

def _reset_ax(ax):
    keep = {'key': ax['key'], 'pos': ax['pos'], 'h': ax['h'], 'hold': ax['hold']}
    fig = _gcf()
    new = _newax(fig, ax['key'], ax['pos'])
    new['h'] = keep['h']
    _HANDLES[keep['h']] = ('ax', fig['id'], ax['key'])
    return new

def _prep_ax():
    """axes ready for a new high-level plot (respects hold)"""
    ax = _gca()
    if not ax['hold']:
        ax = _reset_ax(ax)
    _touch()
    return ax

def _color(c):
    if c is None:
        return None
    if type(c) is str:
        cl = c.lower()
        if cl in _CNAMES:
            return _CNAMES[cl]
        if cl.startswith('#'):
            return c
        return None
    v = _flat(c)
    if v.size == 3:
        if np.all(v <= 1):
            v = v * 255
        return '#%02X%02X%02X' % tuple(int(round(x)) for x in v)
    return None

def _is_linespec(s):
    if type(s) is not str or not s or len(s) > 6:
        return False
    if s.lower() in _PROPS:
        return False
    return re.fullmatch(r'(?:--|-\.|-|:|[rgbcmykw]|[o+*.xsd^v<>ph])+', s) is not None

def _parse_linespec(s):
    style = {}
    rest = s
    for d in ('--', '-.', '-', ':'):
        if d in rest:
            style['dash'] = _DASH[d]
            rest = rest.replace(d, '', 1)
            break
    for ch in rest:
        if ch in 'rgbcmykw':
            style['color'] = _CNAMES[ch]
        elif ch in _MARKERS:
            style['marker'] = ch
    if 'marker' in style and 'dash' not in style:
        style['dash'] = None
    return style

_PROPS = set(x.lower() for x in ['LineWidth', 'Color', 'DisplayName', 'MarkerSize', 'MarkerFaceColor', 'MarkerEdgeColor', 'LineStyle',
                                 'Marker', 'FaceColor', 'EdgeColor', 'FaceAlpha', 'BarWidth', 'Normalization', 'BinWidth', 'NumBins',
                                 'BinEdges', 'LevelList', 'ShowText', 'LabelSpacing', 'Interpreter', 'FontSize', 'FontWeight',
                                 'HorizontalAlignment', 'VerticalAlignment', 'LineJoin', 'AutoScale', 'AutoScaleFactor', 'MaxHeadSize',
                                 'Location', 'Orientation', 'Box', 'TextColor', 'NumColumns', 'MeshStyle', 'AlphaData', 'LabelHorizontalAlignment',
                                 'LabelVerticalAlignment', 'LabelOrientation', 'Alpha', 'Visible', 'Clipping', 'Tag', 'SizeData', 'CData',
                                 'MarkerIndices', 'Stacked', 'Horizontal', 'Parent', 'XData', 'YData', 'ZData', 'EdgeAlpha', 'DisplayStyle',
                                 'Title', 'Units', 'Position', 'Name', 'NumberTitle', 'Rotation', 'BaseValue', 'FontName', 'FontAngle'])

def _nv(args):
    d = {}
    for k in range(0, len(args) - 1, 2):
        if type(args[k]) is str:
            d[args[k].lower()] = args[k + 1]
    return d

def _apply_props(tr, props):
    if 'linewidth' in props: tr['width'] = _f(props['linewidth'])
    if 'color' in props:
        c = _color(props['color'])
        if c: tr['color'] = c
    if 'displayname' in props: tr['name'] = _s(props['displayname']); tr['showlegend'] = True
    if 'markersize' in props: tr['msize'] = _f(props['markersize'])
    if 'markerfacecolor' in props:
        mf = props['markerfacecolor']
        tr['mfill'] = _color(mf) if not (type(mf) is str and mf.lower() == 'auto') else tr.get('color')
    if 'markeredgecolor' in props: tr['medge'] = _color(props['markeredgecolor'])
    if 'linestyle' in props:
        ls = _s(props['linestyle']); tr['dash'] = _DASH.get(ls, 'solid')
    if 'marker' in props:
        m = _s(props['marker']); tr['marker'] = m if m in _MARKERS else None
    if 'facecolor' in props:
        fc = props['facecolor']
        if not (type(fc) is str and fc.lower() in ('flat', 'interp', 'texturemap')):
            tr['fill'] = _color(fc)
        elif type(fc) is str and fc.lower() == 'interp':
            tr['shading'] = 'interp'
    if 'edgecolor' in props:
        ec = props['edgecolor']
        tr['edge'] = _color(ec) if not (type(ec) is str and ec.lower() in ('flat', 'interp')) else None
        if type(ec) is str and ec.lower() == 'none': tr['edge'] = 'none'
    if 'facealpha' in props: tr['alpha'] = _f(props['facealpha'])
    if 'alpha' in props: tr['alpha'] = _f(props['alpha'])

def _jl(a):
    a = np.asarray(a)
    if a.dtype.kind == 'c':
        a = a.real
    a = a.astype(float)
    if a.ndim <= 1:
        return [v if math.isfinite(v) else None for v in a.tolist()]
    return [[v if math.isfinite(v) else None for v in row] for row in a.tolist()]

def _add_line(ax, x, y, style, props, z=None, extra=None):
    tr = {'t': 'line', 'x': _jl(x), 'y': _jl(y)}
    if z is not None:
        tr['z'] = _jl(z)
        tr['t'] = 'line3'
        ax['is3d'] = True
    color = style.get('color')
    if color is None:
        color = _COLORORDER[ax['ci'] % len(_COLORORDER)]
        ax['ci'] += 1
    tr['color'] = color
    tr['dash'] = style.get('dash', 'solid')
    tr['marker'] = style.get('marker')
    tr['width'] = 1.5
    tr['msize'] = 6
    if extra:
        tr.update(extra)
    _apply_props(tr, props)
    tr['name'] = tr.get('name') or ''
    tr['legendable'] = True
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return tr['h']

def _split_plot_args(args):
    """-> list of (x or None, y, spec), props dict"""
    groups = []
    a = list(args)
    i = 0
    props = {}
    n = len(a)
    while i < n:
        v = a[i]
        if type(v) is str:
            if v.lower() in _PROPS:
                props = _nv(a[i:])
                break
            i += 1
            continue
        if type(v) is MFunc:
            groups.append(('f', v, None)); i += 1; continue
        if i + 1 < n and type(a[i + 1]) is not str and type(a[i + 1]) is not MFunc:
            x, y = v, a[i + 1]; i += 2
        else:
            x, y = None, v; i += 1
        spec = None
        if i < n and _is_linespec(a[i]):
            spec = a[i]; i += 1
        groups.append((x, y, spec))
    return groups, props

def _xy_pairs(x, y):
    Y = _na(y)
    if Y.dtype.kind == 'c' and x is None:
        return [(Y.real.ravel(order='F'), Y.imag.ravel(order='F'))]
    if x is None:
        if Y.shape[0] == 1 or Y.shape[1] == 1:
            yy = Y.ravel(order='F')
            return [(np.arange(1, yy.size + 1, dtype=float), yy)]
        xs = np.arange(1, Y.shape[0] + 1, dtype=float)
        return [(xs, Y[:, j]) for j in range(Y.shape[1])]
    X = _na(x)
    Xv = X.shape[0] == 1 or X.shape[1] == 1
    Yv = Y.shape[0] == 1 or Y.shape[1] == 1
    if Xv and Yv:
        xx, yy = X.ravel(order='F'), Y.ravel(order='F')
        if xx.size != yy.size:
            if xx.size == 1: xx = np.full(yy.size, xx[0])
            elif yy.size == 1: yy = np.full(xx.size, yy[0])
            else: raise MError('Vectors must be the same length.')
        return [(xx, yy)]
    if Xv:
        xx = X.ravel(order='F')
        if Y.shape[0] == xx.size:
            return [(xx, Y[:, j]) for j in range(Y.shape[1])]
        if Y.shape[1] == xx.size:
            return [(xx, Y[i, :]) for i in range(Y.shape[0])]
        raise MError('Vectors must be the same length.')
    if Yv:
        yy = Y.ravel(order='F')
        if X.shape[0] == yy.size:
            return [(X[:, j], yy) for j in range(X.shape[1])]
        return [(X[i, :], yy) for i in range(X.shape[0])]
    if X.shape != Y.shape:
        raise MError('Vectors must be the same length.')
    return [(X[:, j], Y[:, j]) for j in range(X.shape[1])]

def _do_plot(args, scale=None, nargout=1):
    ax = _prep_ax()
    if scale:
        ax['xscale'], ax['yscale'] = scale
    groups, props = _split_plot_args(args)
    hs = []
    for (x, y, spec) in groups:
        if type(x) is str and x == 'f':
            hs.extend(_do_fplot_on(ax, y, None, '', props)); continue
        style = _parse_linespec(spec) if spec else {}
        for xx, yy in _xy_pairs(x, y):
            hs.append(_add_line(ax, xx, yy, style, props))
    if nargout >= 1 and nargout != 0:
        return _r(np.array(hs, dtype=float).reshape(-1, 1))
    return None

@bi('plot')
def _b_plot(*a, nargout=0): return _do_plot(a, None, nargout)
@bi('semilogy')
def _b_semilogy(*a, nargout=0): return _do_plot(a, ('linear', 'log'), nargout)
@bi('semilogx')
def _b_semilogx(*a, nargout=0): return _do_plot(a, ('log', 'linear'), nargout)
@bi('loglog')
def _b_loglog(*a, nargout=0): return _do_plot(a, ('log', 'log'), nargout)
@bi('line')
def _b_line(*a, nargout=0):
    ax = _gca(); _touch()
    nums = [v for v in a if type(v) is not str][:2]
    props = _nv([v for v in a][len(nums):])
    hs = []
    for xx, yy in _xy_pairs(nums[0], nums[1]):
        hs.append(_add_line(ax, xx, yy, {}, props))
    return hs[0] if nargout else None
@bi('plot3')
def _b_plot3(*a, nargout=0):
    ax = _prep_ax()
    nums = []
    i = 0
    hs = []
    a = list(a)
    while i < len(a):
        if type(a[i]) is str and a[i].lower() in _PROPS:
            break
        if i + 2 < len(a) + 0 and type(a[i]) is not str:
            x, y, z = _na(a[i]), _na(a[i + 1]), _na(a[i + 2]); i += 3
            spec = None
            if i < len(a) and _is_linespec(a[i]):
                spec = a[i]; i += 1
            st = _parse_linespec(spec) if spec else {}
            if x.shape[0] > 1 and x.shape[1] > 1:
                for j in range(x.shape[1]):
                    hs.append(_add_line(ax, x[:, j], y[:, j], st, {}, z[:, j]))
            else:
                nums.append((x.ravel(order='F'), y.ravel(order='F'), z.ravel(order='F'), st))
        else:
            i += 1
    props = _nv(a[i:])
    for (x, y, z, st) in nums:
        hs.append(_add_line(ax, x, y, st, props, z))
    ax['is3d'] = True
    if ax['view'] is None: ax['view'] = (-37.5, 30)
    return hs[0] if nargout and hs else None
@bi('scatter', 'scatter3')
def _b_scatter(*a, nargout=0):
    ax = _prep_ax()
    a = list(a)
    filled = 'filled' in [v.lower() for v in a if type(v) is str]
    a = [v for v in a if not (type(v) is str and v.lower() == 'filled')]
    k = 0
    nums = []
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    spec = None
    if k < len(a) and _is_linespec(a[k]):
        spec = a[k]; k += 1
    props = _nv(a[k:])
    is3 = len(nums) >= 3 and _numel(nums[2]) == _numel(nums[0]) and _numel(nums[0]) > 1 and len(nums) != 3 or (len(nums) >= 3 and _isscatter3())
    x = _flat(nums[0]); y = _flat(nums[1])
    z = None
    rest = nums[2:]
    if _SC3[0]:
        z = _flat(nums[2]); rest = nums[3:]
    sz = rest[0] if len(rest) >= 1 and not _empty(rest[0]) else None
    c = rest[1] if len(rest) >= 2 else None
    st = _parse_linespec(spec) if spec else {}
    color = st.get('color')
    if color is None and c is not None and type(c) is str:
        color = _color(c)
    cvals = None
    if c is not None and type(c) is not str:
        C = _na(c)
        if C.size == 3 and x.size != 3:
            color = _color(C)
        elif C.size == x.size:
            cvals = C.ravel(order='F')
    if color is None:
        color = _COLORORDER[ax['ci'] % len(_COLORORDER)]; ax['ci'] += 1
    msz = 6.0
    if sz is not None:
        S = _flat(sz)
        msz = (np.sqrt(S) * 0.9).tolist() if S.size > 1 else float(math.sqrt(S[0]) * 0.9)
    tr = {'t': 'scatter3' if z is not None else 'scatter', 'x': _jl(x), 'y': _jl(y), 'color': color, 'msize': msz,
          'marker': st.get('marker', 'o'), 'filled': filled, 'name': '', 'legendable': True}
    if z is not None:
        tr['z'] = _jl(z); ax['is3d'] = True
        if ax['view'] is None: ax['view'] = (-37.5, 30)
    if cvals is not None:
        tr['cvals'] = _jl(cvals)
    _apply_props(tr, props)
    if 'markerfacecolor' in props: tr['filled'] = True
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    _SC3[0] = False
    return tr['h'] if nargout else None
_SC3 = [False]
def _isscatter3():
    return _SC3[0]
_orig_scatter = _BI['scatter']
def _b_scatter3(*a, nargout=0):
    _SC3[0] = True
    return _orig_scatter(*a, nargout=nargout)
_BI['scatter3'] = _b_scatter3

def _surface_data(a):
    nums = [v for v in a if type(v) is not str]
    k = len(nums)
    props = _nv([v for v in a if True][k:]) if k < len(a) else {}
    if k == 1:
        Z = _na(nums[0]); X = np.arange(1, Z.shape[1] + 1.0); Y = np.arange(1, Z.shape[0] + 1.0)
        return X, Y, Z, props
    X, Y, Z = _na(nums[0]), _na(nums[1]), _na(nums[2])
    return X, Y, Z, props

@bi('surf', 'mesh', 'surfc', 'meshc', 'waterfall')
def _b_surf_dispatch(*a, nargout=0):
    return _surf_common(a, 'surf', nargout)
def _surf_common(a, kind, nargout):
    ax = _prep_ax()
    X, Y, Z, props = _surface_data(a)
    tr = {'t': 'surface', 'x': _jl(X), 'y': _jl(Y), 'z': _jl(Z), 'mesh': kind == 'mesh', 'name': '', 'legendable': False,
          'colormap': ax['colormap']}
    _apply_props(tr, props)
    if _SHADING[0]: tr['shading'] = _SHADING[0]
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    ax['is3d'] = True
    if ax['view'] is None: ax['view'] = (-37.5, 30)
    return tr['h'] if nargout else None
_BI['mesh'] = lambda *a, nargout=0: _surf_common(a, 'mesh', nargout)
_BI['meshc'] = _BI['mesh']
_SHADING = [None]
@bi('shading')
def _b_shading(mode='faceted', nargout=0):
    _SHADING[0] = _s(mode).lower()
    ax = _gca()
    for tr in ax['traces']:
        if tr['t'] == 'surface': tr['shading'] = _SHADING[0]
    _touch(); return None
@bi('contour', 'contourf', 'contour3')
def _b_contour(*a, nargout=0):
    return _contour_common(a, False, nargout)
def _contour_common(a, fill, nargout):
    ax = _prep_ax()
    a = list(a)
    nums = []
    k = 0
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    spec = a[k] if k < len(a) and _is_linespec(a[k]) else None
    if spec: k += 1
    props = _nv(a[k:])
    levels = None
    if len(nums) in (2, 4):
        levels = nums[-1]; nums = nums[:-1]
    if len(nums) == 1:
        Z = _na(nums[0]); X = np.arange(1, Z.shape[1] + 1.0); Y = np.arange(1, Z.shape[0] + 1.0)
    else:
        X, Y, Z = _na(nums[0]), _na(nums[1]), _na(nums[2])
    xv = X[0, :] if X.ndim == 2 and X.shape[0] > 1 and X.shape[1] > 1 else np.ravel(X)
    yv = Y[:, 0] if Y.ndim == 2 and Y.shape[0] > 1 and Y.shape[1] > 1 else np.ravel(Y)
    tr = {'t': 'contour', 'x': _jl(xv), 'y': _jl(yv), 'z': _jl(Z), 'fill': fill, 'name': '', 'legendable': False,
          'colormap': ax['colormap'], 'showtext': type(props.get('showtext')) is str and props['showtext'].lower() == 'on'}
    if levels is not None:
        L = _flat(levels)
        if L.size == 1 and not (type(levels) is np.ndarray):
            tr['ncontours'] = int(L[0])
        else:
            if L.size == 1: L = np.array([L[0], L[0]])
            tr['levels'] = _jl(L)
    if 'levellist' in props:
        tr['levels'] = _jl(_flat(props['levellist']))
    if spec:
        st = _parse_linespec(spec)
        if 'color' in st: tr['linecolor'] = st['color']
    if 'linecolor' in props or 'color' in props:
        tr['linecolor'] = _color(props.get('linecolor', props.get('color')))
    if 'linewidth' in props: tr['width'] = _f(props['linewidth'])
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return tr['h'] if nargout else None
_BI['contourf'] = lambda *a, nargout=0: _contour_common(a, True, nargout)
@bi('fcontour', 'fimplicit')
def _b_fimplicit(f, rng=None, *a, nargout=0):
    R = _flat(rng) if rng is not None and type(rng) is not str else np.array([-5, 5, -5, 5.0])
    if R.size == 2: R = np.array([R[0], R[1], R[0], R[1]])
    xs = np.linspace(R[0], R[1], 151); ys = np.linspace(R[2], R[3], 151)
    Xg, Yg = np.meshgrid(xs, ys)
    Z = _na(_callf(f, Xg, Yg))
    ax = _prep_ax()
    tr = {'t': 'contour', 'x': _jl(xs), 'y': _jl(ys), 'z': _jl(Z), 'fill': False, 'levels': [0.0, 0.0], 'name': '', 'legendable': True,
          'linecolor': _COLORORDER[ax['ci'] % 7], 'colormap': 'parula'}
    ax['ci'] += 1
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return None
@bi('quiver', 'quiver3')
def _b_quiver(*a, nargout=0):
    ax = _prep_ax()
    a = list(a)
    nums = []
    k = 0
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    spec = a[k] if k < len(a) and _is_linespec(a[k]) else None
    if spec: k += 1
    props = _nv(a[k:])
    scale = 1.0
    if len(nums) in (3, 5):
        scale = _f(nums[-1]); nums = nums[:-1]
    if len(nums) == 2:
        U, Vv = _na(nums[0]), _na(nums[1])
        X, Y = np.meshgrid(np.arange(1, U.shape[1] + 1.0), np.arange(1, U.shape[0] + 1.0))
    else:
        X, Y, U, Vv = [_na(v) for v in nums[:4]]
        if X.shape != U.shape:
            X, Y = np.meshgrid(_flat(X), _flat(Y))
    x, y, u, v = X.ravel(), Y.ravel(), U.ravel(), Vv.ravel()
    if 'autoscale' in props and type(props['autoscale']) is str and props['autoscale'].lower() == 'off':
        s = scale
    else:
        n = max(int(math.sqrt(x.size)), 1)
        dx = (np.nanmax(x) - np.nanmin(x)) / max(n - 1, 1) if x.size > 1 else 1.0
        dy = (np.nanmax(y) - np.nanmin(y)) / max(n - 1, 1) if y.size > 1 else 1.0
        L = np.nanmax(np.hypot(u / max(dx, 1e-300), v / max(dy, 1e-300))) if u.size else 1.0
        s = (0.9 * scale / L) if L > 0 and np.isfinite(L) else 1.0
    st = _parse_linespec(spec) if spec else {}
    color = st.get('color') or _color(props.get('color')) or _COLORORDER[ax['ci'] % 7]
    ax['ci'] += 1
    tr = {'t': 'quiver', 'x': _jl(x), 'y': _jl(y), 'u': _jl(u * s), 'v': _jl(v * s), 'color': color, 'width': _f(props.get('linewidth', 1.0)),
          'name': '', 'legendable': True}
    _apply_props(tr, {kk: vv for kk, vv in props.items() if kk in ('displayname',)})
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return tr['h'] if nargout else None
@bi('bar', 'barh')
def _b_bar(*a, nargout=0):
    return _bar_common(a, False, nargout)
def _bar_common(a, horiz, nargout):
    ax = _prep_ax()
    a = list(a)
    nums = []
    k = 0
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    strs = [v for v in a[k:]]
    stacked = any(type(v) is str and v.lower() == 'stacked' for v in strs)
    color = None
    if strs and type(strs[0]) is str and strs[0].lower() in _CNAMES:
        color = _color(strs[0]); strs = strs[1:]
    props = _nv([v for v in strs if not (type(v) is str and v.lower() in ('stacked', 'grouped'))])
    width = 0.8
    if len(nums) >= 2 and _numel(nums[-1]) == 1 and len(nums) == 3:
        width = _f(nums[2]); nums = nums[:2]
    if len(nums) == 1:
        Y = _na(nums[0])
        if Y.shape[0] == 1 or Y.shape[1] == 1:
            Y = Y.reshape(-1, 1); x = np.arange(1, Y.shape[0] + 1.0)
        else:
            x = np.arange(1, Y.shape[0] + 1.0)
    else:
        x = _flat(nums[0]); Y = _na(nums[1])
        if Y.shape[0] == 1 or Y.shape[1] == 1: Y = Y.reshape(-1, 1)
        elif Y.shape[0] != x.size: Y = Y.T
    hs = []
    for j in range(Y.shape[1]):
        c = color or _color(props.get('facecolor')) or _COLORORDER[ax['ci'] % 7]
        ax['ci'] += 1
        tr = {'t': 'bar', 'x': _jl(x), 'y': _jl(Y[:, j]), 'color': c, 'horiz': horiz, 'width': width, 'stacked': stacked,
              'name': '', 'legendable': True, 'group': Y.shape[1] > 1 and not stacked}
        if 'edgecolor' in props: tr['edge'] = _color(props['edgecolor'])
        if 'displayname' in props: tr['name'] = _s(props['displayname'])
        tr['h'] = _newhandle(('tr', tr))
        ax['traces'].append(tr); hs.append(tr['h'])
    return hs[0] if nargout else None
_BI['barh'] = lambda *a, nargout=0: _bar_common(a, True, nargout)
@bi('histogram', 'hist')
def _b_histogram(x, *a, nargout=0):
    ax = _prep_ax()
    X = _flat(x); X = X[np.isfinite(X)]
    a = list(a)
    bins = None
    if a and type(a[0]) is not str:
        bins = a[0]; a = a[1:]
    props = _nv(a)
    if 'binedges' in props: edges = _flat(props['binedges'])
    elif 'numbins' in props: edges = np.histogram_bin_edges(X, bins=_i(props['numbins']))
    elif 'binwidth' in props:
        w = _f(props['binwidth']); lo = math.floor(X.min() / w) * w; edges = np.arange(lo, X.max() + w, w)
    elif bins is None: edges = _auto_edges(X)
    elif _numel(bins) == 1: edges = np.histogram_bin_edges(X, bins=_i(bins))
    else: edges = _flat(bins)
    N, e = np.histogram(X, bins=edges)
    N = N.astype(float)
    norm = _s(props.get('normalization', 'count')).lower() if 'normalization' in props else 'count'
    if norm == 'probability': N = N / max(X.size, 1)
    elif norm == 'pdf': N = N / max(X.size, 1) / np.diff(e)
    elif norm == 'cdf': N = np.cumsum(N) / max(X.size, 1)
    elif norm == 'countdensity': N = N / np.diff(e)
    color = _color(props.get('facecolor')) or _COLORORDER[ax['ci'] % 7]
    ax['ci'] += 1
    tr = {'t': 'hist', 'edges': _jl(e), 'y': _jl(N), 'color': color, 'alpha': _f(props.get('facealpha', 0.6)), 'name': '', 'legendable': True}
    if 'displayname' in props: tr['name'] = _s(props['displayname'])
    if 'edgecolor' in props: tr['edge'] = _color(props['edgecolor'])
    if _s(props.get('displaystyle', 'bar')) == 'stairs': tr['stairs'] = True
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    if nargout:
        return MStruct({'Values': _r(N.reshape(1, -1)), 'BinEdges': _r(e.reshape(1, -1)), 'NumBins': float(N.size)})
    return None
@bi('area')
def _b_area(*a, nargout=0):
    ax = _prep_ax()
    nums = [v for v in a if type(v) is not str]
    props = _nv([v for v in a if True][len(nums):])
    x, y = (None, nums[0]) if len(nums) == 1 else (nums[0], nums[1])
    for xx, yy in _xy_pairs(x, y):
        c = _color(props.get('facecolor')) or _COLORORDER[ax['ci'] % 7]; ax['ci'] += 1
        tr = {'t': 'area', 'x': _jl(xx), 'y': _jl(yy), 'color': c, 'alpha': _f(props.get('facealpha', 1.0)), 'name': '', 'legendable': True}
        if 'displayname' in props: tr['name'] = _s(props['displayname'])
        tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return None
@bi('fill', 'patch')
def _b_fill(*a, nargout=0):
    ax = _gca() if _BI.get('__patch_hold__') else _prep_ax()
    nums = [v for v in a if type(v) is not str and type(v) is not np.ndarray or (type(v) is np.ndarray and v.size != 3)]
    a = list(a)
    x, y = _flat(a[0]), _flat(a[1])
    c = a[2] if len(a) > 2 else 'b'
    props = _nv(a[3:])
    color = _color(c) if (type(c) is str or _numel(c) == 3) else _COLORORDER[ax['ci'] % 7]
    tr = {'t': 'fill', 'x': _jl(np.r_[x, x[:1]]), 'y': _jl(np.r_[y, y[:1]]), 'color': color, 'alpha': _f(props.get('facealpha', 1.0)),
          'edge': _color(props.get('edgecolor', 'k')) if not (type(props.get('edgecolor')) is str and props.get('edgecolor').lower() == 'none') else 'none',
          'name': '', 'legendable': True}
    if 'displayname' in props: tr['name'] = _s(props['displayname'])
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return tr['h'] if nargout else None
@bi('stairs')
def _b_stairs(*a, nargout=0):
    ax = _prep_ax()
    groups, props = _split_plot_args(a)
    for (x, y, spec) in groups:
        st = _parse_linespec(spec) if spec else {}
        for xx, yy in _xy_pairs(x, y):
            _add_line(ax, xx, yy, st, props, extra={'shape': 'hv'})
    return None
@bi('stem')
def _b_stem(*a, nargout=0):
    ax = _prep_ax()
    groups, props = _split_plot_args(a)
    for (x, y, spec) in groups:
        st = _parse_linespec(spec) if spec else {}
        for xx, yy in _xy_pairs(x, y):
            c = st.get('color') or _COLORORDER[ax['ci'] % 7]; ax['ci'] += 1
            tr = {'t': 'stem', 'x': _jl(xx), 'y': _jl(yy), 'color': c, 'name': '', 'legendable': True, 'filled': 'filled' in [v for v in a if type(v) is str]}
            _apply_props(tr, props)
            tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return None
@bi('errorbar')
def _b_errorbar(*a, nargout=0):
    ax = _prep_ax()
    nums = [v for v in a if type(v) is not str]
    strs = [v for v in a if type(v) is str]
    spec = strs[0] if strs and _is_linespec(strs[0]) else None
    if len(nums) == 2:
        y, e = _flat(nums[0]), _flat(nums[1]); x = np.arange(1, y.size + 1.0); lo = hi = e
    elif len(nums) == 3:
        x, y, e = _flat(nums[0]), _flat(nums[1]), _flat(nums[2]); lo = hi = e
    else:
        x, y, lo, hi = _flat(nums[0]), _flat(nums[1]), _flat(nums[2]), _flat(nums[3])
    st = _parse_linespec(spec) if spec else {}
    h = _add_line(ax, x, y, st, {}, extra={'errlo': _jl(lo), 'errhi': _jl(hi)})
    return h if nargout else None
@bi('fplot')
def _b_fplot(f, rng=None, *a, nargout=0):
    ax = _prep_ax()
    spec = None
    rest = list(a)
    if type(rng) is str:
        spec = rng; rng = None
    elif rest and _is_linespec(rest[0]):
        spec = rest[0]; rest = rest[1:]
    _do_fplot_on(ax, f, rng, spec, _nv(rest))
    return None
def _do_fplot_on(ax, f, rng, spec, props):
    R = _flat(rng) if rng is not None else np.array([-5.0, 5.0])
    x = np.linspace(R[0], R[1], 401)
    try:
        y = _flat(_callf(f, _r(x.reshape(1, -1))))
        if y.size != x.size: raise MError('')
    except MError:
        y = np.array([_f(_callf(f, float(v))) for v in x])
    st = _parse_linespec(spec) if spec else {}
    return [_add_line(ax, x, y, st, props or {})]
@bi('ezplot')
def _b_ezplot(f, rng=None, nargout=0): return _b_fplot(f, rng)
@bi('imagesc', 'image', 'pcolor', 'heatmap')
def _b_imagesc(*a, nargout=0):
    ax = _prep_ax()
    nums = [v for v in a if type(v) is not str]
    if len(nums) == 1:
        C = _na(nums[0]); x = np.arange(1, C.shape[1] + 1.0); y = np.arange(1, C.shape[0] + 1.0)
    else:
        x, y, C = _flat(nums[0]), _flat(nums[1]), _na(nums[2])
        if x.size == 2 and C.shape[1] > 2: x = np.linspace(x[0], x[1], C.shape[1])
        if y.size == 2 and C.shape[0] > 2: y = np.linspace(y[0], y[1], C.shape[0])
        if C.ndim == 2 and _na(nums[0]).ndim == 2 and _na(nums[0]).shape == C.shape:
            x = _na(nums[0])[0, :]; y = _na(nums[1])[:, 0]
    tr = {'t': 'heatmap', 'x': _jl(x), 'y': _jl(y), 'z': _jl(C), 'colormap': ax['colormap'], 'name': '', 'legendable': False}
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    ax['ydir'] = 'reverse' if len(nums) == 1 or True else 'normal'
    return None
_BI['pcolor'] = lambda *a, nargout=0: (_b_imagesc(*a), _gca().__setitem__('ydir', 'normal'))[0]
@bi('pie')
def _b_pie(x, labels=None, *a, nargout=0):
    ax = _prep_ax()
    X = _flat(x)
    lab = [ _s(v) for v in labels.a.ravel(order='F')] if type(labels) is MCell else None
    tr = {'t': 'pie', 'values': _jl(X), 'labels': lab, 'name': '', 'legendable': False}
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    ax['axisoff'] = True
    return None
@bi('boxplot')
def _b_boxplot(x, g=None, *a, nargout=0):
    ax = _prep_ax()
    X = _na(x)
    if X.shape[0] == 1: X = X.T
    for j in range(X.shape[1]):
        tr = {'t': 'box', 'y': _jl(X[:, j]), 'x0': float(j + 1), 'color': '#0000FF', 'name': str(j + 1), 'legendable': False}
        tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return None
@bi('xline', 'yline')
def _b_xline(*a, nargout=0):
    return _refline('x', a, nargout)
def _refline(kind, a, nargout):
    ax = _gca(); _touch()
    a = list(a)
    vals = _flat(a[0])
    spec = a[1] if len(a) > 1 and _is_linespec(a[1]) else None
    k = 2 if spec else 1
    label = None
    if k < len(a) and type(a[k]) is str and a[k].lower() not in _PROPS:
        label = a[k]; k += 1
    elif k < len(a) and type(a[k]) is MCell:
        label = _s(a[k].a.reshape(-1)[0]); k += 1
    props = _nv(a[k:])
    st = _parse_linespec(spec) if spec else {}
    for v in vals:
        tr = {'t': 'refline', 'kind': kind, 'v': float(v), 'color': st.get('color') or _color(props.get('color')) or '#262626',
              'dash': st.get('dash', 'solid') or 'solid', 'width': _f(props.get('linewidth', 0.5)) * 2, 'label': label or '',
              'name': _s(props['displayname']) if 'displayname' in props else (label or ''), 'legendable': True}
        tr['h'] = _newhandle(('tr', tr))
        ax['traces'].append(tr)
    return None
_BI['yline'] = lambda *a, nargout=0: _refline('y', a, nargout)
@bi('text')
def _b_text(x, y, *a, nargout=0):
    ax = _gca(); _touch()
    a = list(a)
    z = None
    if a and type(a[0]) is not str and type(a[0]) is not MCell:
        z = _f(a[0]); a = a[1:]
    s = a[0] if a else ''
    if type(s) is MCell: s = '<br>'.join(_s(v) for v in s.a.ravel(order='F'))
    props = _nv(a[1:])
    X, Y = _flat(x), _flat(y)
    for xx, yy in zip(X, Y):
        ax['texts'].append({'x': float(xx), 'y': float(yy), 'text': _s(s), 'color': _color(props.get('color')) or '#000000',
                            'size': _f(props.get('fontsize', 10)), 'halign': _s(props.get('horizontalalignment', 'left')).lower()})
    return None

# ---------------------------------------------------------------- axes decorations
def _label_arg(a):
    if not a: return ''
    s = a[0]
    if type(s) is MCell:
        return '<br>'.join(_s(v) for v in s.a.ravel(order='F'))
    return _s(s) if type(s) is str else _b_num2str(s)

def _target_ax(a):
    if a and type(a[0]) is float and a[0] in _HANDLES and _HANDLES[a[0]][0] == 'ax':
        h = _HANDLES[a[0]]
        return _FIGS[h[1]]['axes'][h[2]], a[1:]
    return _gca(), a
@bi('title')
def _b_title(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['title'] = _label_arg(a)
    if len(a) >= 2 and type(a[1]) is str and a[1].lower() not in _PROPS:
        ax['subtitle'] = a[1]
    _touch(); return None
@bi('subtitle')
def _b_subtitle(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['subtitle'] = _label_arg(a); _touch(); return None
@bi('xlabel')
def _b_xlabel(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['xlabel'] = _label_arg(a); _touch(); return None
@bi('ylabel')
def _b_ylabel(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['ylabel'] = _label_arg(a); _touch(); return None
@bi('zlabel')
def _b_zlabel(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['zlabel'] = _label_arg(a); _touch(); return None
@bi('sgtitle', 'suptitle')
def _b_sgtitle(*a, nargout=0):
    _gcf()['sgtitle'] = _label_arg(list(a)); _touch(); return None
@bi('legend')
def _b_legend(*a, nargout=0):
    ax, a = _target_ax(list(a))
    _touch()
    if a and type(a[0]) is np.ndarray and a[0].dtype.kind == 'f' or (a and type(a[0]) is float and a[0] in _HANDLES and _HANDLES[a[0]][0] == 'tr'):
        hs = _flat(a[0]); a = a[1:]
        labels = []
        if a and type(a[0]) is MCell:
            labels = [_s(v) for v in a[0].a.ravel(order='F')]; a = a[1:]
        else:
            while a and type(a[0]) is str and a[0].lower() not in ('location', 'orientation', 'box', 'interpreter', 'fontsize', 'autoupdate', 'numcolumns', 'textcolor'):
                labels.append(a[0]); a = a[1:]
        for tr in ax['traces']: tr['legendable'] = False
        for h, lab in zip(hs, labels):
            ob = _HANDLES.get(float(h))
            if ob and ob[0] == 'tr':
                ob[1]['name'] = lab; ob[1]['legendable'] = True; ob[1]['showlegend'] = True
        ax['legend'] = True
        props = _nv(a)
        if 'location' in props: ax['legendloc'] = _s(props['location']).lower()
        return None
    if a and type(a[0]) is str and a[0].lower() in ('off', 'hide'):
        ax['legend'] = False; return None
    if a and type(a[0]) is str and a[0].lower() in ('show', 'on', 'boxoff', 'boxon'):
        if a[0].lower() in ('show', 'on'): ax['legend'] = True
        return None
    labels = []
    if a and type(a[0]) is MCell:
        labels = [_s(v) for v in a[0].a.ravel(order='F')]; a = a[1:]
    else:
        while a and type(a[0]) is str and a[0].lower() not in ('location', 'orientation', 'box', 'interpreter', 'fontsize', 'autoupdate', 'numcolumns', 'textcolor', 'edgecolor', 'color'):
            labels.append(a[0]); a = a[1:]
    props = _nv(a)
    if 'location' in props: ax['legendloc'] = _s(props['location']).lower()
    if 'orientation' in props: ax['legendorient'] = _s(props['orientation']).lower()
    items = [tr for tr in ax['traces'] if tr.get('legendable')] + [sh for sh in ax['shapes'] if sh.get('name') is not None and False]
    for tr, lab in zip(items, labels):
        tr['name'] = lab; tr['showlegend'] = True
    for tr in items[len(labels):]:
        if labels: tr['showlegend'] = False
    if not labels:
        for k, tr in enumerate(items):
            if not tr.get('name'): tr['name'] = 'data%d' % (k + 1)
            tr['showlegend'] = True
    ax['legend'] = True
    return None
@bi('grid')
def _b_grid(*a, nargout=0):
    ax, a = _target_ax(list(a))
    m = _s(a[0]).lower() if a else None
    if m is None: ax['grid'] = not ax['grid']
    elif m == 'on': ax['grid'] = True
    elif m == 'off': ax['grid'] = False; ax['minorgrid'] = False
    elif m == 'minor': ax['minorgrid'] = not ax['minorgrid']; ax['grid'] = True
    _touch(); return None
@bi('box')
def _b_box(*a, nargout=0):
    ax = _gca(); m = _s(a[0]).lower() if a else None
    ax['box'] = (not ax['box']) if m is None else (m == 'on'); _touch(); return None
@bi('hold')
def _b_hold(*a, nargout=0):
    ax, a = _target_ax(list(a))
    m = _s(a[0]).lower() if a else None
    ax['hold'] = (not ax['hold']) if m is None else (m in ('on', 'all'))
    return None
@bi('ishold')
def _b_ishold(nargout=1): return _gca()['hold']
@bi('axis')
def _b_axis(*a, nargout=0):
    ax, a = _target_ax(list(a))
    _touch()
    for v in a:
        if type(v) is str:
            m = v.lower()
            if m == 'equal' or m == 'image': ax['equal'] = True
            elif m == 'square': ax['square'] = True
            elif m == 'tight': ax['tight'] = True; ax['xlim'] = None; ax['ylim'] = None
            elif m in ('normal', 'auto'): ax['equal'] = False; ax['tight'] = False; ax['xlim'] = ax['ylim'] = ax['zlim'] = None
            elif m == 'off': ax['axisoff'] = True
            elif m == 'on': ax['axisoff'] = False
            elif m == 'ij': ax['ydir'] = 'reverse'
            elif m == 'xy': ax['ydir'] = 'normal'
        else:
            L = _flat(v)
            if L.size >= 4:
                ax['xlim'] = [float(L[0]), float(L[1])]; ax['ylim'] = [float(L[2]), float(L[3])]
            if L.size >= 6:
                ax['zlim'] = [float(L[4]), float(L[5])]
    if nargout and nargout != 0:
        return np.array([ax['xlim'] + ax['ylim'] if ax['xlim'] and ax['ylim'] else [0.0, 1.0, 0.0, 1.0]])
    return None
def _limfun(key):
    def f(*a, nargout=0):
        ax, a = _target_ax(list(a))
        if not a:
            return _r(np.array([ax[key] or [0.0, 1.0]])) if nargout else None
        v = a[0]
        if type(v) is str:
            if v.lower() in ('auto', 'tight'): ax[key] = None
            _touch(); return None
        L = _flat(v)
        ax[key] = [float(L[0]) if np.isfinite(L[0]) else None, float(L[1]) if np.isfinite(L[1]) else None]
        _touch(); return None
    return f
_BI['xlim'] = _limfun('xlim'); _BI['ylim'] = _limfun('ylim'); _BI['zlim'] = _limfun('zlim')
def _tickfun(key):
    def f(*a, nargout=0):
        ax, a = _target_ax(list(a))
        if not a: return None
        v = a[0]
        if key.endswith('labels'):
            ax[key] = [_s(x) for x in v.a.ravel(order='F')] if type(v) is MCell else [str(x) for x in (_s(v).split('|') if type(v) is str else _flat(v))]
        else:
            ax[key] = _jl(_flat(v))
        _touch(); return None
    return f
for _k in ('xticks', 'yticks', 'xticklabels', 'yticklabels'):
    _BI[_k] = _tickfun(_k)
@bi('view')
def _b_view(*a, nargout=0):
    ax = _gca()
    if not a: return None
    if len(a) == 1:
        v = _flat(a[0])
        if v.size == 1: ax['view'] = (-37.5, 30) if int(v[0]) == 3 else (0, 90)
        else: ax['view'] = (float(v[0]), float(v[1]))
    else:
        ax['view'] = (_f(a[0]), _f(a[1]))
    if ax['view'] == (0, 90) and not any(t['t'] in ('surface', 'line3', 'scatter3') for t in ax['traces']):
        ax['is3d'] = False
    _touch(); return None
@bi('colorbar')
def _b_colorbar(*a, nargout=0):
    ax = _gca()
    ax['colorbar'] = not (a and type(a[0]) is str and a[0].lower() == 'off')
    _touch(); return None
@bi('colormap')
def _b_colormap(*a, nargout=0):
    if not a: return None
    v = a[-1]
    name = _s(v).lower() if type(v) is str else 'custom'
    if type(v) is not str:
        C = _na(v)
        name = [_color(row) for row in C]
    ax = _gca(); ax['colormap'] = name
    for tr in ax['traces']:
        if 'colormap' in tr: tr['colormap'] = name
    _touch(); return None
@bi('caxis', 'clim')
def _b_caxis(*a, nargout=0):
    if a and type(a[0]) is not str:
        L = _flat(a[0]); _gca()['clim'] = [float(L[0]), float(L[1])]; _touch()
    return None
@bi('subplot')
def _b_subplot(m, n=None, p=None, *a, nargout=0):
    fig = _gcf()
    if n is None:
        v = int(_f(m)); m, n, p = v // 100, (v // 10) % 10, np.array([[float(v % 10)]])
    m, n = _i(m), _i(n)
    P = tuple(int(x) for x in _flat(p))
    if fig['grid'] != (m, n):
        if fig['grid'] is not None:
            for key in list(fig['axes']):
                axk = fig['axes'][key]
                if axk['pos'] is not None and _overlaps(axk['pos'], (m, n, P)):
                    del fig['axes'][key]; fig['axorder'].remove(key)
        fig['grid'] = (m, n)
    if 'main' in fig['axes'] and fig['axes']['main']['pos'] is None:
        del fig['axes']['main']; fig['axorder'].remove('main')
    key = '%d_%d_%s' % (m, n, '_'.join(map(str, P)))
    if key in fig['axes']:
        fig['cur'] = key
    else:
        _newax(fig, key, (m, n, P))
    _touch()
    return fig['axes'][key]['h'] if nargout else None
def _overlaps(pos, newpos):
    m1, n1, P1 = pos
    m2, n2, P2 = newpos
    def box(m, n, P):
        rs = [(p - 1) // n for p in P]; cs = [(p - 1) % n for p in P]
        return (min(rs) / m, (max(rs) + 1) / m, min(cs) / n, (max(cs) + 1) / n)
    a = box(m1, n1, P1); b = box(m2, n2, P2)
    return not (a[1] <= b[0] + 1e-9 or b[1] <= a[0] + 1e-9 or a[3] <= b[2] + 1e-9 or b[3] <= a[2] + 1e-9)
@bi('tiledlayout')
def _b_tiledlayout(*a, nargout=0):
    fig = _gcf()
    nums = [v for v in a if type(v) is not str]
    if len(nums) >= 2:
        fig['tiled'] = (_i(nums[0]), _i(nums[1]))
    else:
        fig['tiled'] = 'flow'
    for key in list(fig['axes']):
        del fig['axes'][key]
    fig['axorder'] = []; fig['cur'] = None; fig['tilecount'] = 0; fig['grid'] = None
    _touch(); return None
@bi('nexttile')
def _b_nexttile(*a, nargout=0):
    fig = _gcf()
    if fig['tiled'] is None:
        fig['tiled'] = 'flow'
    nums = [v for v in a if type(v) is not str]
    if nums:
        k = _i(nums[0])
    else:
        fig['tilecount'] += 1; k = fig['tilecount']
    fig['tilecount'] = max(fig['tilecount'], k)
    if fig['tiled'] == 'flow':
        cnt = fig['tilecount']
        cols = int(math.ceil(math.sqrt(cnt))); rows = int(math.ceil(cnt / cols))
        # re-layout existing tiles
        for key in fig['axorder']:
            ax = fig['axes'][key]
            t = ax['tile']
            ax['pos'] = (rows, cols, (t,))
        key = 'tile_%d' % k
        if key not in fig['axes']:
            ax = _newax(fig, key, (rows, cols, (k,))); ax['tile'] = k
        else:
            fig['cur'] = key
    else:
        m, n = fig['tiled']
        key = 'tile_%d' % k
        if key not in fig['axes']:
            ax = _newax(fig, key, (m, n, (k,))); ax['tile'] = k
        else:
            fig['cur'] = key
    _touch(); return None
@bi('figure')
def _b_figure(*a, nargout=0):
    a = list(a)
    num = None
    if a and type(a[0]) is not str:
        num = _i(a[0]); a = a[1:]
    props = _nv(a)
    if num is not None and num in _FIGS:
        _CURFIG[0] = num
        fig = _FIGS[num]
    else:
        fig = _newfig(num)
    if 'name' in props: fig['name'] = _s(props['name'])
    if 'numbertitle' in props: fig['numbertitle'] = _s(props['numbertitle']).lower() != 'off'
    _DIRTY.add(fig['id'])
    return float(fig['id']) if nargout else None
@bi('gcf')
def _b_gcf(nargout=1): return float(_gcf()['id'])
@bi('gca')
def _b_gca(nargout=1): return _gca()['h']
@bi('clf')
def _b_clf(*a, nargout=0):
    fig = _gcf()
    fig['axes'] = {}; fig['axorder'] = []; fig['cur'] = None; fig['grid'] = None; fig['sgtitle'] = ''; fig['tiled'] = None
    _touch(); return None
@bi('cla')
def _b_cla(*a, nargout=0):
    ax = _gca(); _reset_ax(ax); _touch(); return None
@bi('close')
def _b_close(*a, nargout=0):
    if a and type(a[0]) is str and a[0].lower() == 'all':
        ids = list(_FIGS)
    elif a:
        ids = [int(v) for v in _flat(a[0])]
    else:
        ids = [_CURFIG[0]] if _CURFIG[0] is not None else []
    for i in ids:
        if i in _FIGS:
            del _FIGS[i]
            if i in _FIGORDER: _FIGORDER.remove(i)
            _CLOSED.add(i); _DIRTY.discard(i)
    _CURFIG[0] = _FIGORDER[-1] if _FIGORDER else None
    return None
@bi('drawnow', 'refresh', 'shg')
def _b_drawnow(*a, nargout=0):
    _flush_figs(); return None
@bi('set')
def _b_set(h, *a, nargout=0):
    props = _nv(list(a))
    hs = _flat(h) if type(h) is not str else []
    for hv in hs:
        ob = _HANDLES.get(float(hv))
        if ob is None:
            if float(hv) in _FIGS:
                fig = _FIGS[int(hv)]
                if 'name' in props: fig['name'] = _s(props['name'])
                _DIRTY.add(fig['id'])
            continue
        if ob[0] == 'tr':
            _apply_props(ob[1], props)
            if 'xdata' in props: ob[1]['x'] = _jl(_flat(props['xdata']))
            if 'ydata' in props: ob[1]['y'] = _jl(_flat(props['ydata']))
            if 'zdata' in props: ob[1]['z'] = _jl(_na(props['zdata']))
        elif ob[0] == 'ax':
            ax = _FIGS[ob[1]]['axes'].get(ob[2])
            if ax is None: continue
            for k, v in props.items():
                if k == 'fontsize': ax['fontsize'] = _f(v)
                elif k in ('xlim', 'ylim', 'zlim'): ax[k] = _jl(_flat(v))
                elif k == 'xscale': ax['xscale'] = _s(v).lower()
                elif k == 'yscale': ax['yscale'] = _s(v).lower()
                elif k == 'xtick': ax['xticks'] = _jl(_flat(v))
                elif k == 'ytick': ax['yticks'] = _jl(_flat(v))
                elif k == 'xticklabel': ax['xticklabels'] = [_s(x) for x in v.a.ravel(order='F')] if type(v) is MCell else None
                elif k == 'yticklabel': ax['yticklabels'] = [_s(x) for x in v.a.ravel(order='F')] if type(v) is MCell else None
                elif k == 'xgrid': ax['grid'] = _s(v).lower() == 'on'
                elif k == 'ygrid': ax['grid'] = _s(v).lower() == 'on'
                elif k == 'box': ax['box'] = _s(v).lower() == 'on'
                elif k == 'ydir': ax['ydir'] = _s(v).lower()
        _DIRTY.update(_FIGS.keys())
    return None
@bi('get')
def _b_get(h, prop=None, nargout=1):
    ob = _HANDLES.get(_f(h))
    if ob is None or prop is None: return MStruct()
    p = _s(prop).lower()
    if ob[0] == 'tr':
        tr = ob[1]
        if p == 'xdata': return _r(np.array([tr['x']], dtype=float))
        if p == 'ydata': return _r(np.array([tr['y']], dtype=float))
        if p == 'color': return tr.get('color', '')
    if ob[0] == 'ax':
        ax = _FIGS[ob[1]]['axes'][ob[2]]
        if p in ('xlim', 'ylim', 'zlim'): return _r(np.array([ax[p] or [0.0, 1.0]], dtype=float))
    return np.zeros((0, 0))
@bi('saveas', 'print', 'exportgraphics', 'savefig')
def _b_saveas(*a, nargout=0):
    _EMIT[0]('save_fig', json.dumps({'fig': _CURFIG[0], 'name': _s(a[-1]) if a and type(a[-1]) is str else 'figure.png'}))
    return None
for _nm in ('lighting', 'camlight', 'material', 'daspect', 'pbaspect', 'linkaxes', 'rotate3d', 'zoom', 'pan', 'datacursormode',
            'annotation', 'uicontrol', 'movegui', 'axes', 'hidden', 'alpha', 'light', 'colororder'):
    _BI[_nm] = _b_noop

# ---------------------------------------------------------------- tex -> html labels
_GREEK = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε', 'varepsilon': 'ε', 'zeta': 'ζ', 'eta': 'η',
          'theta': 'θ', 'vartheta': 'ϑ', 'iota': 'ι', 'kappa': 'κ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'pi': 'π',
          'rho': 'ρ', 'sigma': 'σ', 'tau': 'τ', 'upsilon': 'υ', 'phi': 'φ', 'varphi': 'φ', 'chi': 'χ', 'psi': 'ψ', 'omega': 'ω',
          'Gamma': 'Γ', 'Delta': 'Δ', 'Theta': 'Θ', 'Lambda': 'Λ', 'Xi': 'Ξ', 'Pi': 'Π', 'Sigma': 'Σ', 'Upsilon': 'Υ', 'Phi': 'Φ',
          'Psi': 'Ψ', 'Omega': 'Ω', 'infty': '∞', 'leq': '≤', 'geq': '≥', 'le': '≤', 'ge': '≥', 'neq': '≠', 'ne': '≠', 'approx': '≈',
          'cdot': '·', 'times': '×', 'pm': '±', 'partial': '∂', 'nabla': '∇', 'sum': 'Σ', 'prod': 'Π', 'int': '∫', 'rightarrow': '→',
          'leftarrow': '←', 'to': '→', 'Rightarrow': '⇒', 'in': '∈', 'forall': '∀', 'exists': '∃', 'circ': '∘', 'prime': '′',
          'ldots': '…', 'dots': '…', 'cdots': '⋯', 'sim': '∼', 'propto': '∝', 'equiv': '≡', 'star': '*', 'ast': '*',
          'quad': ' ', 'qquad': '  ', ',': ' ', ';': ' ', '!': '', 'mathrm': '', 'text': '', 'mathbf': '', 'left': '', 'right': ''}

def _tex_html(s):
    if not s or ('\\' not in s and '_' not in s and '^' not in s and '$' not in s):
        return s
    s = s.replace('$', '')
    s = s.replace('\\_', '\x01').replace('\\^', '\x02')
    s = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', s)
    _ACC = {'hat': '\u0302', 'bar': '\u0304', 'tilde': '\u0303', 'dot': '\u0307', 'ddot': '\u0308', 'vec': '\u20D7', 'overline': '\u0305'}
    s = re.sub(r'\\(hat|bar|tilde|dot|ddot|vec|overline)\{([^{}]*)\}', lambda m: m.group(2) + _ACC[m.group(1)], s)
    s = re.sub(r'\\(hat|bar|tilde|dot|ddot|vec)\s*([A-Za-z])', lambda m: m.group(2) + _ACC[m.group(1)], s)
    s = re.sub(r'\\([A-Za-z]+|[,;!])', lambda m: _GREEK.get(m.group(1), m.group(1)), s)
    def subsup(m):
        tag = 'sup' if m.group(1) == '^' else 'sub'
        body = m.group(2)[1:-1] if m.group(2).startswith('{') else m.group(2)
        return '<%s>%s</%s>' % (tag, body, tag)
    s = re.sub(r'([\^_])(\{[^{}]*\}|.)', subsup, s)
    s = s.replace('{', '').replace('}', '')
    return s.replace('\x01', '_').replace('\x02', '^')

def _fig_json(fig):
    axes = []
    for key in fig['axorder']:
        ax = fig['axes'].get(key)
        if ax is None: continue
        d = {k: v for k, v in ax.items() if k not in ('traces',)}
        d['title'] = _tex_html(ax['title']); d['xlabel'] = _tex_html(ax['xlabel']); d['ylabel'] = _tex_html(ax['ylabel'])
        d['zlabel'] = _tex_html(ax['zlabel']); d['subtitle'] = _tex_html(ax['subtitle'])
        trs = []
        for tr in ax['traces']:
            t = {k: v for k, v in tr.items()}
            if t.get('name'): t['name'] = _tex_html(t['name'])
            trs.append(t)
        d['traces'] = trs
        d['shapes'] = [dict(sh, label=_tex_html(sh.get('label', '')), name=_tex_html(sh.get('name', '')) if sh.get('name') else sh.get('name')) for sh in ax['shapes']]
        d['texts'] = [dict(t, text=_tex_html(t['text'])) for t in ax['texts']]
        axes.append(d)
    return {'id': fig['id'], 'name': fig['name'], 'numbertitle': fig['numbertitle'], 'sgtitle': _tex_html(fig['sgtitle']), 'axes': axes}

def _flush_figs():
    if not _DIRTY and not _CLOSED:
        return
    figs = [_fig_json(_FIGS[i]) for i in sorted(_DIRTY) if i in _FIGS]
    payload = {'figs': figs, 'closed': sorted(_CLOSED), 'current': _CURFIG[0]}
    _DIRTY.clear(); _CLOSED.clear()
    try:
        _EMIT[0]('figs', json.dumps(payload, allow_nan=False))
    except ValueError:
        _EMIT[0]('figs', json.dumps(payload).replace('NaN', 'null').replace('Infinity', 'null'))

# ---------------------------------------------------------------- workspace summary for the UI
def workspace_json():
    rows = []
    for k in sorted(_BASE, key=lambda s: s.lower()):
        v = _BASE[k]
        rows.append({'name': k, 'value': _ws_value(v), 'size': _szstr(_shape(v)), 'class': _class(v)})
    return json.dumps(rows)

def _ws_value(v):
    t = type(v)
    if t is float or t is int:
        return _fmt_scalar(float(v))
    if t is bool:
        return '1' if v else '0'
    if t is complex:
        return _fmt_cplx(v)
    if t is str:
        return "'" + (v if len(v) < 60 else v[:57] + '...') + "'"
    if t is np.ndarray:
        if v.size == 0:
            return '[]'
        if v.ndim == 2 and v.size <= 10 and v.dtype.kind in 'fb':
            rows = [' '.join(_g(float(x), 5) for x in row) for row in v]
            return '[' + ';'.join(rows) + ']'
        return '%s %s' % (_szstr(v.shape), _class(v))
    if t is MCell:
        return '%s cell' % _szstr(v.a.shape)
    if t is MStruct:
        return '1×1 struct'
    if t is MFunc:
        return v.src
    return _summ(v)

def var_json(name, maxr=1000, maxc=200):
    if name not in _BASE:
        return json.dumps({'error': 'not found'})
    v = _BASE[name]
    t = type(v)
    if t is MStruct:
        rows = [[k, _summ(x)] for k, x in v.f.items()]
        return json.dumps({'kind': 'struct', 'rows': rows})
    if t is MCell:
        a = v.a if v.a.ndim == 2 else v.a.reshape(v.a.shape[0], -1, order='F')
        rows = [[_cell_item(x)[1:-1] for x in row[:maxc]] for row in a[:maxr]]
        return json.dumps({'kind': 'cell', 'rows': rows, 'shape': list(v.a.shape)})
    if t is str:
        return json.dumps({'kind': 'text', 'text': v})
    if t is MFunc:
        return json.dumps({'kind': 'text', 'text': v.src})
    A = _arr(v)
    if A.ndim > 2:
        A = A.reshape(A.shape[0], -1, order='F')
    sub = A[:maxr, :maxc]
    if sub.dtype.kind == 'c':
        rows = [[_fmt_cplx(complex(x)) for x in row] for row in sub]
    elif sub.dtype == bool:
        rows = [['1' if x else '0' for x in row] for row in sub]
    else:
        rows = [[_g(float(x), 6 if _FMT['mode'].startswith('short') else 15) for x in row] for row in sub]
    return json.dumps({'kind': 'matrix', 'rows': rows, 'shape': list(_shape(v)), 'truncated': A.shape[0] > maxr or A.shape[1] > maxc})

_init_ns()

# ---------------------------------------------------------------- hooks used by the web worker
def _stub(msg):
    def f(*a, nargout=1):
        raise MError(msg)
    return f
_NS['_stub'] = _stub

def reset_definitions():
    _UF.clear()
    _SC.clear()

def fs_put(name, b64):
    _FS[name] = base64.b64decode(b64)

def fs_remove(name):
    _FS.pop(name, None)

def fs_dirty_json():
    out = {n: base64.b64encode(_FS[n]).decode('ascii') for n in _FS_DIRTY if n in _FS}
    _FS_DIRTY.clear()
    return json.dumps(out)

def base_names_json():
    return json.dumps(sorted(_BASE.keys()))

def builtin_names_json():
    return json.dumps(sorted(k for k in _BI if re.match(r'^[A-Za-z]\w*$', k)))

def eval_hook_setup(translate_cb):
    """translate_cb(src, knownVarsJson) -> python code string or raises"""
    def _eval(*a, nargout=1):
        src = _s(a[0])
        try:
            code = translate_cb(src, json.dumps(sorted(_BASE.keys())))
        except Exception as e:
            if len(a) > 1:
                code = translate_cb(_s(a[1]), json.dumps(sorted(_BASE.keys())))
            else:
                raise MError(str(e))
        g = _NS
        exec(compile(code, '<eval>', 'exec'), g)
        main = g.pop('__main__', None)
        if main is not None:
            main(_BASE)
        return None
    _BI['eval'] = _eval
    _BI['evalin'] = lambda ws, s, nargout=1: _eval(s)

def anon_hook_setup(translate_anon_cb):
    def comp(s):
        code = translate_anon_cb(s)
        V = {}
        return eval(code, _NS, {'V': V})
    _COMPILE_ANON[0] = comp

# -*- coding: utf-8 -*-
# Extensions (group 1): struct arrays and sparse matrices.
# Concatenated after mlrt_plot.py; wraps core functions and re-registers builtins, then rebuilds _NS.

# =====================================================================================
# STRUCT ARRAYS
# =====================================================================================
class MStructArr(object):
    """Struct array of any size other than 1x1. Elements are MStruct objects sharing one field list."""
    __slots__ = ('a', 'fields')
    def __init__(self, a, fields):
        self.a = a              # object ndarray of MStruct
        self.fields = list(fields)

def _sa_empty_struct(fields):
    return MStruct({f: _E() for f in fields})

def _sa_norm(SA):
    """normalise: fix placeholders, unify fields, collapse 1x1 to MStruct"""
    fields = list(SA.fields)
    flat = SA.a.reshape(-1)
    for el in flat:
        if type(el) is MStruct:
            for f in el.f:
                if f not in fields:
                    fields.append(f)
    for k in range(flat.size):
        el = flat[k]
        if type(el) is not MStruct:
            flat[k] = _sa_empty_struct(fields)
            continue
        if list(el.f.keys()) != fields:
            flat[k] = MStruct({f: el.f.get(f, _E()) for f in fields}, el.h)
    SA.fields = fields
    if SA.a.size == 1 and SA.a.ndim == 2:
        return flat[0]
    return SA

def _to_sa(x, copy=True):
    t = type(x)
    if t is MStructArr:
        a = x.a.copy() if copy else x.a
        return MStructArr(a, x.fields)
    if t is MStruct:
        a = np.empty((1, 1), dtype=object); a[0, 0] = x
        return MStructArr(a, list(x.f.keys()))
    if x is None or (t is np.ndarray and x.size == 0 and x.dtype != object):
        return MStructArr(np.empty((0, 0), dtype=object), [])
    raise MError('Unable to perform assignment because the left side is not a structure.')

def _is_structlike(x):
    return type(x) is MStruct or type(x) is MStructArr

def _sa_check_fields(SA, rhs_fields):
    if SA.a.size == 0 or not SA.fields:
        return
    if set(SA.fields) != set(rhs_fields):
        raise MError('Subscripted assignment between dissimilar structures.')

def _sa_assign(A, args, rhs, own):
    """A(args) = rhs where A or rhs is a struct (array)."""
    SA = _to_sa(A, copy=not own)
    if type(rhs) is MStruct:
        _sa_check_fields(SA, rhs.f.keys())
        if SA.a.size == 0 and not SA.fields:
            SA.fields = list(rhs.f.keys())
        R = np.empty((1, 1), dtype=object); R[0, 0] = MStruct(rhs.f, rhs.h)
    elif type(rhs) is MStructArr:
        _sa_check_fields(SA, rhs.fields)
        if SA.a.size == 0 and not SA.fields:
            SA.fields = list(rhs.fields)
        R = rhs.a
    else:
        raise MError('Conversion to struct from %s is not possible.' % _class(rhs))
    SA.a = _assign_arr(SA.a, args, R, True)
    return _sa_norm(SA)

def _sa_setelem(cur, own, arg, rest, rhs):
    """s(args).field... = rhs"""
    SA = _to_sa(cur, copy=True)
    args = arg(SA) if (callable(arg) and type(arg) is not list) else arg
    try:
        el = _aidx(SA.a, args)
        need_grow = False
    except MError:
        need_grow = True
    if need_grow:
        box = np.empty((1, 1), dtype=object); box[0, 0] = _sa_empty_struct(SA.fields)
        SA.a = _assign_arr(SA.a, args, box, True)
        _sa_norm(SA)
        el = _aidx(SA.a, args)
    if el.size != 1:
        raise MError('Expected one output from a curly brace or dot indexing expression, but there were %d results.' % el.size)
    cur_el = el.reshape(-1)[0]
    if type(cur_el) is not MStruct:
        cur_el = _sa_empty_struct(SA.fields)
    new_el = _setv(MStruct(cur_el.f, cur_el.h), True, rest, rhs)
    if type(new_el) is not MStruct:
        raise MError('Unable to perform assignment because the indices on the left side are not compatible with the size of the right side.')
    box = np.empty((1, 1), dtype=object); box[0, 0] = new_el
    SA.a = _assign_arr(SA.a, args, box, True)
    return _sa_norm(SA)

def _fcsl(S, name):
    """comma-separated list s.f (used inside [], {} and argument lists)"""
    if type(name) is not str:
        name = _s(name)
    if type(S) is MStructArr:
        if S.a.size and name not in S.fields:
            raise MError('Unrecognized field name "%s".' % name)
        return [el.f[name] for el in S.a.ravel(order='F')]
    return [_fld(S, name)]

def _ans_multi(V, vals, show):
    for v in vals:
        _ans(V, v, show)

# ---- wrap core functions
_idx_base0 = _idx
def _idx(A, args, nargout=1):
    t = type(A)
    if t is MStructArr:
        if type(args) is not list:
            args = args(A)
        r = _aidx(A.a, args)
        return _sa_norm(MStructArr(r, A.fields)) if r.size else MStructArr(r, A.fields)
    if t is MSparse:
        if type(args) is not list:
            args = args(A)
        return _sp_index(A, args)
    return _idx_base0(A, args, nargout)

_fld_base0 = _fld
def _fld(S, name):
    if type(S) is MStructArr:
        if type(name) is not str:
            name = _s(name)
        n = S.a.size
        if n == 1:
            return S.a.reshape(-1)[0].f[name]
        if name not in S.fields:
            raise MError('Unrecognized field name "%s".' % name)
        raise MError('Expected one output from a curly brace or dot indexing expression, but there were %d results.' % n)
    return _fld_base0(S, name)

_assign_val_base0 = _assign_val
def _assign_val(A, args, rhs, own):
    tA, tR = type(A), type(rhs)
    if tA is MSparse:
        return _sp_assign(A, args, rhs)
    if tA is MStructArr:
        if tR is np.ndarray and rhs.shape == (0, 0) and rhs.dtype != object:
            SA = _to_sa(A, copy=not own)
            SA.a = _delete(SA.a, args)
            return _sa_norm(SA) if SA.a.size else SA
        return _sa_assign(A, args, rhs, own)
    if tR is MStructArr or (tR is MStruct and (A is None or tA is MStruct or (tA is np.ndarray and A.size == 0 and A.dtype != object))):
        ones = all((k is COLON) or (type(k) in (float, int) and k == 1) for k in args)
        if ones and tR is MStruct:
            return rhs
        return _sa_assign(A, args, rhs, own)
    if tA is MStruct and tR is np.ndarray and rhs.shape == (0, 0):
        ones = all((k is COLON) or (type(k) in (float, int) and k == 1) for k in args)
        if ones:
            return MStructArr(np.empty((1, 0), dtype=object), list(A.f.keys()))
    if tR is MSparse:
        rhs = rhs.m.toarray()
    return _assign_val_base0(A, args, rhs, own)

_setv_base0 = _setv
def _setv(cur, own, path, rhs):
    kind, arg = path[0]
    if kind == '()' and len(path) > 1 and path[1][0] == '.' and (
            cur is None or type(cur) is MStruct or type(cur) is MStructArr or
            (type(cur) is np.ndarray and cur.size == 0 and cur.dtype != object)):
        return _sa_setelem(cur, own, arg, path[1:], rhs)
    if kind == '.' and type(cur) is MStructArr:
        if cur.a.size == 1:
            return _setv(cur.a.reshape(-1)[0], False, path, rhs)
        raise MError('Scalar structure required for this assignment.')
    return _setv_base0(cur, own, path, rhs)

_shape_base0 = _shape
def _shape(x):
    t = type(x)
    if t is MStructArr:
        return x.a.shape
    if t is MSparse:
        return x.m.shape
    return _shape_base0(x)

_class_base0 = _class
def _class(x):
    if type(x) is MStructArr:
        return 'struct'
    if type(x) is MSparse:
        return 'logical' if x.m.dtype == bool else 'double'
    return _class_base0(x)

_cp_base0 = _cp
def _cp(x):
    if type(x) is MStructArr:
        a = np.empty(x.a.shape, dtype=object)
        fa = a.reshape(-1); src = x.a.reshape(-1)
        for i in range(src.size):
            fa[i] = _cp(src[i])
        return MStructArr(a, x.fields)
    if type(x) is MSparse:
        return MSparse(x.m.copy())
    return _cp_base0(x)

_for_base0 = _for
def _for(v):
    if type(v) is MStructArr:
        a = v.a if v.a.ndim == 2 else v.a.reshape(v.a.shape[0], -1, order='F')
        return [_sa_norm(MStructArr(a[:, j:j + 1].copy(), v.fields)) for j in range(a.shape[1])]
    if type(v) is MSparse:
        return _for_base0(v.m.toarray())
    return _for_base0(v)

def _struct_concat(items, axis):
    nz = [x for x in items if not _ishomog_empty(x) and not (type(x) is MStructArr and x.a.size == 0)]
    if not nz:
        sa = [x for x in items if type(x) is MStructArr]
        return sa[0] if sa else np.zeros((0, 0))
    if not all(_is_structlike(x) for x in nz):
        raise MError('Concatenation of a structure with a non-structure is not allowed.')
    arrs = [_to_sa(x, copy=False) for x in nz]
    f0 = set(arrs[0].fields)
    for s_ in arrs[1:]:
        if set(s_.fields) != f0:
            raise MError('Names of fields in structure arrays being concatenated do not match.')
    try:
        a = np.concatenate([s_.a for s_ in arrs], axis=axis)
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')
    return _sa_norm(MStructArr(a, arrs[0].fields))

_hcat_base0 = _hcat
def _hcat(items):
    if any(type(x) is MSparse for x in items):
        return _sp_cat(items, 'h')
    if any(type(x) is MStructArr for x in items) or sum(1 for x in items if type(x) is MStruct) > 1:
        return _struct_concat(items, 1)
    return _hcat_base0(items)

_vcat_base0 = _vcat
def _vcat(items):
    if any(type(x) is MSparse for x in items):
        return _sp_cat(items, 'v')
    if any(type(x) is MStructArr for x in items) or sum(1 for x in items if type(x) is MStruct) > 1:
        return _struct_concat(items, 0)
    return _vcat_base0(items)

# ---- display
_dispstr_base0 = _dispstr
def _dispstr(name, x):
    t = type(x)
    if t is MStructArr:
        if x.a.size == 0:
            return '%s = \n\n  %s empty struct array %s\n\n' % (name, _szstr(x.a.shape), 'with fields:\n\n' + ''.join('    %s\n' % f for f in x.fields) if x.fields else 'with no fields.')
        return '%s = \n\n  %s struct array with fields:\n\n%s\n' % (name, _szstr(x.a.shape), ''.join('    %s\n' % f for f in x.fields))
    if t is MSparse:
        return '%s =\n\n%s\n' % (name, _sp_body(x))
    return _dispstr_base0(name, x)

_body_base0 = _body
def _body(x):
    if type(x) is MStructArr:
        return '  %s struct array with fields:\n\n%s' % (_szstr(x.a.shape), ''.join('    %s\n' % f for f in x.fields))
    if type(x) is MSparse:
        return _sp_body(x)
    return _body_base0(x)

_summ_base0 = _summ
def _summ(v, inner=False):
    if type(v) is MStructArr:
        return ('[%s struct]' if not inner else '%s struct') % _szstr(v.a.shape)
    if type(v) is MSparse:
        return '[%s sparse]' % _szstr(v.m.shape) if not inner else '%s sparse double' % _szstr(v.m.shape)
    return _summ_base0(v, inner)

_cell_item_base0 = _cell_item
def _cell_item(v):
    if type(v) is MStructArr:
        return '{%s struct}' % _szstr(v.a.shape)
    if type(v) is MSparse:
        return '{%s sparse}' % _szstr(v.m.shape)
    return _cell_item_base0(v)

_ws_value_base0 = _ws_value
def _ws_value(v):
    if type(v) is MStructArr:
        return '%s struct' % _szstr(v.a.shape)
    if type(v) is MSparse:
        return '%s sparse %s' % (_szstr(v.m.shape), _class(v))
    return _ws_value_base0(v)

_var_json_base0 = var_json
def var_json(name, maxr=1000, maxc=200):
    v = _BASE.get(name)
    if type(v) is MStructArr:
        flat = list(v.a.ravel(order='F'))[:maxr]
        rows = [[_summ(el.f[f]) for f in v.fields] for el in flat]
        return json.dumps({'kind': 'structarr', 'fields': v.fields, 'rows': rows, 'shape': list(v.a.shape)})
    if type(v) is MSparse:
        if v.m.shape[0] * v.m.shape[1] <= 2_000_000:
            saved = _BASE[name]
            _BASE[name] = _r(v.m.toarray())
            try:
                return _var_json_base0(name, maxr, maxc)
            finally:
                _BASE[name] = saved
        return json.dumps({'kind': 'text', 'text': _sp_body(v)})
    return _var_json_base0(name, maxr, maxc)

_bytes_base0 = _bytes
def _bytes(v):
    if type(v) is MStructArr:
        return sum(_bytes(x) for x in v.a.ravel()) + 64
    if type(v) is MSparse:
        return int(v.m.data.nbytes + v.m.indices.nbytes + v.m.indptr.nbytes)
    return _bytes_base0(v)

# ---- builtins that need to know about struct arrays
_b_struct_base0 = _BI['struct']
@bi('struct')
def _b_struct(*a, nargout=1):
    if len(a) == 1 and type(a[0]) is np.ndarray and a[0].size == 0:
        return MStructArr(np.empty((0, 0), dtype=object), [])
    if len(a) == 1 and _is_structlike(a[0]):
        return a[0]
    if len(a) % 2:
        raise MError('Field and value input arguments must come in pairs.')
    names = [_s(a[k]) for k in range(0, len(a), 2)]
    vals = [a[k + 1] for k in range(0, len(a), 2)]
    shape = None
    for v in vals:
        if type(v) is MCell and v.a.size != 1:
            if shape is not None and v.a.shape != shape:
                raise MError('Array dimensions of input 2 must match those of input 1 or be scalar.')
            shape = v.a.shape
    if shape is None:
        S = MStruct()
        for n, v in zip(names, vals):
            S.f[n] = v.a.reshape(-1)[0] if type(v) is MCell else v
        return S
    out = np.empty(shape, dtype=object)
    nel = int(np.prod(shape))
    idxs = np.unravel_index(np.arange(nel), shape, order='F')
    for k in range(nel):
        el = MStruct()
        for n, v in zip(names, vals):
            if type(v) is MCell:
                el.f[n] = v.a.reshape(-1)[0] if v.a.size == 1 else v.a.ravel(order='F')[k]
            else:
                el.f[n] = v
        out[tuple(i[k] for i in idxs)] = el
    return _sa_norm(MStructArr(out, names))

def _wrap_structarr_builtin(name, fn):
    base = _BI[name]
    def f(*a, nargout=1):
        if a and type(a[0]) is MStructArr:
            return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = f

def _sa_fieldnames(S, nargout=1):
    c = np.empty((len(S.fields), 1), dtype=object)
    for i, k in enumerate(S.fields):
        c[i, 0] = k
    return MCell(c)
_wrap_structarr_builtin('fieldnames', _sa_fieldnames)
def _sa_isfield(S, name, nargout=1):
    if type(name) is MCell:
        return _r(np.array([(type(n) is str and n in S.fields) for n in name.a.ravel(order='F')]).reshape(name.a.shape, order='F'))
    return _s(name) in S.fields
_wrap_structarr_builtin('isfield', _sa_isfield)
def _sa_rmfield(S, f, nargout=1):
    names = [_s(x) for x in f.a.ravel()] if type(f) is MCell else [_s(f)]
    for n in names:
        if n not in S.fields:
            raise MError("A field named '%s' doesn't exist." % n)
    a = np.empty(S.a.shape, dtype=object)
    for idx, el in np.ndenumerate(S.a):
        a[idx] = MStruct({k: v for k, v in el.f.items() if k not in names})
    return MStructArr(a, [x for x in S.fields if x not in names])
_wrap_structarr_builtin('rmfield', _sa_rmfield)
_BI['isstruct'] = lambda A, nargout=1: _is_structlike(A)
def _sa_struct2cell(S, nargout=1):
    nf = len(S.fields)
    flat = list(S.a.ravel(order='F'))
    c = np.empty((nf, len(flat)), dtype=object)
    for j, el in enumerate(flat):
        for i, f in enumerate(S.fields):
            c[i, j] = el.f[f]
    return MCell(c)
_wrap_structarr_builtin('struct2cell', _sa_struct2cell)

_repmat_base0 = _BI['repmat']
@bi('repmat')
def _b_repmat2(A, m, n=None, *rest, nargout=1):
    if _is_structlike(A):
        SA = _to_sa(A, copy=False)
        if n is None:
            r = _flat(m); reps = (int(r[0]), int(r[0])) if r.size == 1 else tuple(int(x) for x in r)
        else:
            reps = (_i(m), _i(n)) + tuple(_i(x) for x in rest)
        a = np.tile(SA.a, reps)
        out = np.empty(a.shape, dtype=object)
        for idx, el in np.ndenumerate(a):
            out[idx] = MStruct(el.f, el.h)
        return _sa_norm(MStructArr(out, SA.fields))
    return _repmat_base0(A, m, n, *rest, nargout=nargout)

_arrayfun_base0 = _BI['arrayfun']
@bi('arrayfun')
def _b_arrayfun2(f, *a, nargout=1):
    if any(type(x) is MStructArr for x in a):
        args = list(a)
        uniform = True
        while len(args) >= 2 and type(args[-2]) is str and args[-2].lower() in ('uniformoutput', 'errorhandler'):
            if args[-2].lower() == 'uniformoutput':
                uniform = _t(args[-1])
            args = args[:-2]
        shape = args[0].a.shape if type(args[0]) is MStructArr else _shape(args[0])
        n = int(np.prod(shape))
        def elem(x, k):
            if type(x) is MStructArr:
                return x.a.reshape(-1, order='F')[k]
            return _r(np.array([[_arr(x).reshape(-1, order='F')[k]]]))
        nout = max(nargout, 1)
        res = [np.empty(shape, dtype=object) for _ in range(nout)]
        for k in range(n):
            r = _callf(f, *[elem(x, k) for x in args], nargout=nout)
            r = _multi(r, nout) if nout > 1 else (r,)
            for o in range(nout):
                res[o].reshape(-1, order='F')[k] = r[o]
        if uniform:
            outs = []
            for o in range(nout):
                arr = np.empty(shape)
                isb = n > 0
                for k in range(n):
                    v = res[o].reshape(-1, order='F')[k]
                    if _numel(v) != 1 or type(v) in (MCell, MStruct, str, MStructArr):
                        raise MError("Non-scalar in Uniform output, at index %d, output %d.\nSet 'UniformOutput' to false." % (k + 1, o + 1))
                    if type(v) is not bool and not (type(v) is np.ndarray and v.dtype == bool):
                        isb = False
                    arr.reshape(-1, order='F')[k] = _f(v)
                outs.append(_r(arr.astype(bool) if isb else arr))
            return tuple(outs) if nout > 1 else outs[0]
        return tuple(MCell(r) for r in res) if nout > 1 else MCell(res[0])
    return _arrayfun_base0(f, *a, nargout=nargout)

_isequal_base0 = _BI['isequal']
@bi('isequal', 'isequaln')
def _b_isequal2(a, b, *more, nargout=1):
    def conv(x):
        if type(x) is MSparse:
            return _r(x.m.toarray())
        if type(x) is MStructArr:
            return x
        return x
    def eq(x, y):
        if type(x) is MStructArr or type(y) is MStructArr:
            if type(x) is not MStructArr or type(y) is not MStructArr or x.a.shape != y.a.shape:
                return False
            return all(_isequal_base0(p, q) for p, q in zip(x.a.ravel(), y.a.ravel()))
        return _isequal_base0(conv(x), conv(y))
    r = eq(a, b)
    for m in more:
        r = r and eq(a, m)
    return r

# =====================================================================================
# SPARSE MATRICES
# =====================================================================================
class MSparse(object):
    """MATLAB sparse matrix, stored as scipy.sparse CSC."""
    __slots__ = ('m',)
    def __init__(self, m):
        self.m = m

def _sps():
    from scipy import sparse
    return sparse

def _mksp(m):
    sp = _sps()
    m = sp.csc_matrix(m)
    m.sum_duplicates()
    m.eliminate_zeros()
    return MSparse(m)

_SP_DENSE_LIMIT = 4e7

def _sp_dense(x, ctx=''):
    m = x.m
    if m.shape[0] * m.shape[1] > _SP_DENSE_LIMIT:
        raise MError('%s does not support sparse inputs of this size in this simulator (would need %d×%d dense storage). Use full(A) on a smaller matrix.' % (ctx or 'This operation', m.shape[0], m.shape[1]))
    return m.toarray()

_n_base0 = _n
def _n(x):
    if type(x) is MSparse:
        return _r(_sp_dense(x))
    if type(x) is MStructArr:
        raise MError("Operator is not supported for operands of type 'struct'.")
    return _n_base0(x)

_t_base0 = _t
def _t(x):
    if type(x) is MSparse:
        m = x.m
        if m.shape[0] * m.shape[1] == 0:
            return False
        return m.nnz == m.shape[0] * m.shape[1] and bool(np.all(m.data != 0))
    return _t_base0(x)

def _spm(x):
    """operand -> (kind, value): 's' sparse matrix, 'c' scalar, 'd' dense ndarray"""
    if type(x) is MSparse:
        if x.m.shape == (1, 1):
            return 'c', float(x.m[0, 0]) if x.m.dtype != bool else float(bool(x.m[0, 0]))
        return 's', x.m
    v = _n(x)
    if type(v) is np.ndarray and v.size != 1:
        return 'd', v
    if type(v) is np.ndarray:
        v = v.reshape(-1)[0].item()
    return 'c', v

def _sp_out(m):
    sp = _sps()
    if sp.issparse(m):
        return _mksp(m)
    return _r(np.asarray(m))

def _sp_arith(op, a, b):
    sp = _sps()
    ka, A = _spm(a)
    kb, B = _spm(b)
    if A.shape if ka != 'c' else None:
        pass
    def same_shape(X, Y):
        return X.shape == Y.shape
    if op in ('+', '-'):
        if ka == 's' and kb == 's':
            if not same_shape(A, B):
                raise _err_sizes(a, b)
            return _sp_out(A + B if op == '+' else A - B)
        # sparse + full / scalar -> full (MATLAB)
        X = A.toarray() if ka == 's' else A
        Y = B.toarray() if kb == 's' else B
        return _bcast(np.add if op == '+' else np.subtract, X, Y)
    if op == '.*':
        if ka == 's' and kb == 'c':
            return _sp_out(A * B)
        if kb == 's' and ka == 'c':
            return _sp_out(B * A)
        if ka == 's' and kb in ('s', 'd'):
            return _sp_out(A.multiply(B))
        if kb == 's' and ka == 'd':
            return _sp_out(B.multiply(A))
    if op == '*':
        if ka == 'c' or kb == 'c':
            return _sp_out((A if ka == 's' else B) * (B if ka == 's' else A))
        if A.shape[1] != B.shape[0]:
            raise MError('Incorrect dimensions for matrix multiplication. Check that the number of columns in the first matrix matches the number of rows in the second matrix. To operate on each element of the matrix individually, use TIMES (.*) for elementwise multiplication.')
        r = A @ B
        return _sp_out(r)
    if op == './':
        if ka == 's' and kb == 'c':
            if B == 0:
                return _rdiv_base0(A.toarray(), B)
            return _sp_out(A / B)
        X = A.toarray() if ka == 's' else A
        Y = B.toarray() if kb == 's' else B
        r = _rdiv_base0(X, Y)
        return _mksp(_arr(r)) if ka == 's' else r
    if op == '.^':
        if ka == 's' and kb == 'c' and B > 0:
            return _sp_out(A.power(B))
        X = A.toarray() if ka == 's' else A
        Y = B.toarray() if kb == 's' else B
        return _pow_base0(X, Y)
    if op == '\\':
        if ka == 'c':
            return _sp_arith('./', b, a)
        from scipy.sparse import linalg as spl
        if A.shape[0] != (B.shape[0] if kb != 'c' else 1):
            raise MError('Matrix dimensions must agree.')
        Bd = B.toarray() if kb == 's' else (np.array([[B]]) if kb == 'c' else B)
        if A.shape[0] == A.shape[1]:
            try:
                x = spl.spsolve(A.tocsc(), Bd)
            except Exception:
                _singular_warn(); x = np.full((A.shape[1], Bd.shape[1]), np.inf)
            x = np.asarray(x).reshape(A.shape[1], -1)
            if not np.all(np.isfinite(x)):
                _singular_warn()
        else:
            x = np.linalg.lstsq(A.toarray(), Bd, rcond=None)[0]
        return _mksp(x) if kb == 's' else _r(x)
    if op == '/':
        if kb == 'c':
            return _sp_arith('./', a, b)
        At = sp.csc_matrix(A.T) if ka == 's' else A.T
        Bt = sp.csc_matrix(B.T) if kb == 's' else B.T
        r = _sp_arith('\\', MSparse(Bt) if kb == 's' else Bt, MSparse(At) if ka == 's' else At)
        return _tr(r)
    raise MError('Operation is not supported for sparse matrices.')

_plus_b0 = _plus
def _plus(a, b):
    if type(a) is float and type(b) is float:
        return a + b
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('+', a, b)
    return _plus_b0(a, b)
_minus_b0 = _minus
def _minus(a, b):
    if type(a) is float and type(b) is float:
        return a - b
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('-', a, b)
    return _minus_b0(a, b)
_times_b0 = _times
def _times(a, b):
    if type(a) is float and type(b) is float:
        return a * b
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('.*', a, b)
    return _times_b0(a, b)
_mtimes_b0 = _mtimes
def _mtimes(a, b):
    if type(a) is float and type(b) is float:
        return a * b
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('*', a, b)
    return _mtimes_b0(a, b)
_rdiv_base0 = _rdiv
def _rdiv(a, b):
    if type(a) is float and type(b) is float:
        return a / b if b != 0.0 else _sdiv(a, b)
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('./', a, b)
    return _rdiv_base0(a, b)
def _ldiv(a, b):
    return _rdiv(b, a)
_pow_base0 = _pow
def _pow(a, b):
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('.^', a, b)
    return _pow_base0(a, b)
_mldiv_b0 = _mldiv
def _mldiv(a, b):
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('\\', a, b)
    return _mldiv_b0(a, b)
_mrdiv_b0 = _mrdiv
def _mrdiv(a, b):
    if type(a) is MSparse or type(b) is MSparse:
        return _sp_arith('/', a, b)
    return _mrdiv_b0(a, b)
_mpow_b0 = _mpow
def _mpow(a, b):
    if type(a) is MSparse:
        if _isscal(b) and _f(b) == int(_f(b)) and _f(b) >= 0:
            sp = _sps()
            r = sp.identity(a.m.shape[0], format='csc')
            for _ in range(int(_f(b))):
                r = r @ a.m
            return _mksp(r)
        return _mpow_b0(_n(a), b)
    return _mpow_b0(a, b)
_neg_b0 = _neg
def _neg(a):
    if type(a) is MSparse:
        return MSparse(-a.m)
    return _neg_b0(a)
_ctr_b0 = _ctr
def _ctr(a):
    if type(a) is MSparse:
        return _mksp(a.m.conj().T)
    if type(a) is MStructArr:
        return MStructArr(a.a.T.copy(), a.fields)
    return _ctr_b0(a)
_tr_b0 = _tr
def _tr(a):
    if type(a) is MSparse:
        return _mksp(a.m.T)
    if type(a) is MStructArr:
        return MStructArr(a.a.T.copy(), a.fields)
    return _tr_b0(a)
_uplus_b0 = _uplus
def _uplus(a):
    return a if type(a) is MSparse else _uplus_b0(a)
def _spcmp(fn):
    def g(a, b):
        if type(a) is MSparse or type(b) is MSparse:
            r = fn(_n(a) if type(a) is MSparse else a, _n(b) if type(b) is MSparse else b)
            return _mksp(np.asarray(r)) if type(r) is np.ndarray and r.size > 1 else r
        return fn(a, b)
    return g
_lt = _spcmp(_lt); _le = _spcmp(_le); _gt = _spcmp(_gt); _ge = _spcmp(_ge)
_eq = _spcmp(_eq); _ne = _spcmp(_ne); _and = _spcmp(_and); _or = _spcmp(_or)
_not_b0 = _not
def _not(a):
    return _not_b0(_n(a)) if type(a) is MSparse else _not_b0(a)

# ---- indexing & assignment
def _sp_index(A, args):
    sp = _sps()
    m = A.m
    R, C = m.shape
    if len(args) == 1:
        k = args[0]
        if k is COLON:
            return _mksp(m.reshape((R * C, 1), order='F') if hasattr(m, 'reshape') else sp.csc_matrix(m.toarray().reshape(-1, 1, order='F')))
        idx, kshape, isb = _lin(k, R * C, True)
        rows, cols = idx % R, idx // R
        vals = np.asarray(m[rows, cols]).ravel()
        if idx.size == 1:
            return _r(vals.reshape(1, 1))
        if isb:
            shape = (1, idx.size) if (len(kshape) == 2 and kshape[0] == 1) else (idx.size, 1)
        else:
            kisvec = len(kshape) == 2 and (kshape[0] == 1 or kshape[1] == 1)
            Aisvec = R == 1 or C == 1
            shape = ((1, idx.size) if R == 1 else (idx.size, 1)) if (kisvec and Aisvec) else kshape
        return _mksp(vals.reshape(shape, order='F'))
    if len(args) == 2:
        ri = np.arange(R) if args[0] is COLON else _lin(args[0], R, True, 1, 2)[0]
        ci = np.arange(C) if args[1] is COLON else _lin(args[1], C, True, 2, 2)[0]
        if ri.size == 1 and ci.size == 1:
            return float(m[ri[0], ci[0]]) if m.dtype != bool else bool(m[ri[0], ci[0]])
        sub = m[ri, :][:, ci]
        return _mksp(sub)
    raise MError('Sparse matrices are 2-D: use at most two subscripts.')

def _sp_assign(A, args, rhs):
    sp = _sps()
    m = A.m.tolil(copy=True)
    R, C = m.shape
    if type(rhs) is np.ndarray and rhs.shape == (0, 0):
        dense = A.m.toarray()
        return _mksp(_arr(_delete(dense, args)))
    val = rhs.m.toarray() if type(rhs) is MSparse else _n(rhs)
    if len(args) == 1:
        k = args[0]
        idx = np.arange(R * C) if k is COLON else _lin(k, R * C, False)[0]
        if idx.size and idx.max() >= R * C:
            if R == 1 or C == 1 or R * C == 0:
                n = int(idx.max()) + 1
                m = sp.lil_matrix((1, n) if (R == 1 or R * C == 0) else (n, 1))
                old = A.m.toarray().ravel(order='F')
                for p, v in enumerate(old):
                    if v != 0:
                        if m.shape[0] == 1: m[0, p] = v
                        else: m[p, 0] = v
                R, C = m.shape
            else:
                raise MError('Attempt to grow array along ambiguous dimension.')
        rows, cols = idx % R, idx // R
        V = np.asarray(val).ravel(order='F') if type(val) is np.ndarray else np.full(idx.size, val)
        if V.size == 1 and idx.size > 1:
            V = np.full(idx.size, V[0])
        if V.size != idx.size:
            raise MError('Unable to perform assignment because the left and right sides have a different number of elements.')
        for r_, c_, v in zip(rows, cols, V):
            m[r_, c_] = v
        return _mksp(m)
    if len(args) == 2:
        ri = np.arange(R) if args[0] is COLON else _lin(args[0], R, False, 1, 2)[0]
        ci = np.arange(C) if args[1] is COLON else _lin(args[1], C, False, 2, 2)[0]
        nR = max(R, int(ri.max()) + 1 if ri.size else 0)
        nC = max(C, int(ci.max()) + 1 if ci.size else 0)
        if (nR, nC) != (R, C):
            m2 = sp.lil_matrix((nR, nC))
            co = A.m.tocoo()
            for r_, c_, v in zip(co.row, co.col, co.data):
                m2[r_, c_] = v
            m = m2
        if type(val) is np.ndarray and val.size > 1:
            if val.size != ri.size * ci.size:
                raise MError('Unable to perform assignment because the size of the left side is %d×%d and the size of the right side is %s.' % (ri.size, ci.size, _szstr(val.shape)))
            vv = val.reshape(ri.size, ci.size, order='F')
            m[np.ix_(ri, ci)] = vv
        else:
            v = float(val.reshape(-1)[0]) if type(val) is np.ndarray else val
            m[np.ix_(ri, ci)] = v
        return _mksp(m)
    raise MError('Sparse matrices are 2-D: use at most two subscripts.')

def _sp_cat(items, how):
    sp = _sps()
    mats = []
    for x in items:
        if type(x) is MSparse:
            if x.m.shape[0] * x.m.shape[1] == 0 and x.m.shape in ((0, 0),) or (x.m.shape[0] == 0 and x.m.shape[1] == 0):
                continue
            mats.append(x.m)
        elif _ishomog_empty(x):
            continue
        else:
            mats.append(sp.csc_matrix(_arr(_n(x)).astype(float)))
    if not mats:
        return np.zeros((0, 0))
    try:
        r = sp.hstack(mats, format='csc') if how == 'h' else sp.vstack(mats, format='csc')
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')
    return _mksp(r)

def _sp_body(x):
    m = x.m.tocsc()
    R, C = m.shape
    if m.nnz == 0:
        return '   All zero sparse: %s\n' % _szstr(m.shape)
    co = m.tocoo()
    order = np.lexsort((co.row, co.col))
    rows, cols, vals = co.row[order], co.col[order], co.data[order]
    limit = 500
    w = len('(%d,%d)' % (R, C))
    if m.dtype == bool:
        cells = ['1' for v in vals[:limit]]
        width = 4
    else:
        header, cell_rows, width = _mat_cells(np.asarray(vals[:limit], dtype=float).reshape(1, -1))
        cells = cell_rows[0]
        if header:
            cells = [_fmt_scalar(float(v)) for v in vals[:limit]]
            width = max(len(c) for c in cells) + 3
    out = []
    for r_, c_, s_ in zip(rows[:limit], cols[:limit], cells):
        out.append('   ' + ('(%d,%d)' % (r_ + 1, c_ + 1)).ljust(w) + s_.rjust(width) + '\n')
    if m.nnz > limit:
        out.append('   ... (%d phần tử khác 0, chỉ hiển thị %d phần tử đầu)\n' % (m.nnz, limit))
    return ''.join(out)

# ---- sparse builtins
@bi('sparse')
def _b_sparse(*a, nargout=1):
    sp = _sps()
    if len(a) == 1:
        x = a[0]
        if type(x) is MSparse:
            return x
        X = _arr(_n(x))
        if X.dtype == bool:
            return MSparse(sp.csc_matrix(X))
        return _mksp(X.astype(float) if X.dtype.kind != 'c' else X)
    if len(a) == 2:
        return MSparse(sp.csc_matrix((_i(a[0]), _i(a[1]))))
    I, J, Vv = _flat(a[0]), _flat(a[1]), _flat(a[2])
    n = max(I.size, J.size, Vv.size)
    if I.size == 1: I = np.full(n, I[0])
    if J.size == 1: J = np.full(n, J[0])
    if Vv.size == 1: Vv = np.full(n, Vv[0])
    if not (I.size == J.size == Vv.size):
        raise MError('Vectors must be the same length.')
    if n and (np.any(I < 1) or np.any(J < 1) or np.any(I != np.round(I)) or np.any(J != np.round(J))):
        raise MError('Index into matrix must be positive.')
    m = int(_f(a[3])) if len(a) > 3 else (int(I.max()) if n else 0)
    nn = int(_f(a[4])) if len(a) > 4 else (int(J.max()) if n else 0)
    if n and (I.max() > m or J.max() > nn):
        raise MError('Index exceeds array dimensions.')
    M = sp.coo_matrix((Vv, (I.astype(int) - 1, J.astype(int) - 1)), shape=(m, nn))   # duplicates are summed
    return _mksp(M)
@bi('full')
def _b_full(x, nargout=1):
    return _r(_sp_dense(x, 'full')) if type(x) is MSparse else x
@bi('issparse')
def _b_issparse(x, nargout=1):
    return type(x) is MSparse
@bi('speye')
def _b_speye(*a, nargout=1):
    shp, _ = _sizeargs(a)
    return MSparse(_sps().eye(shp[0], shp[1], format='csc'))
@bi('spalloc')
def _b_spalloc(m, n, nz=0.0, nargout=1):
    return MSparse(_sps().csc_matrix((_i(m), _i(n))))
@bi('spones')
def _b_spones(S, nargout=1):
    m = S.m.copy() if type(S) is MSparse else _sps().csc_matrix(_na(S))
    m.data[:] = 1.0
    return _mksp(m)
@bi('sprand')
def _b_sprand(m, n=None, d=None, nargout=1):
    if n is None:
        return _b_spones(m) if type(m) is MSparse else _mksp(_na(m))
    M = _sps().random(_i(m), _i(n), density=_f(d), format='csc', random_state=_R.rs)
    return _mksp(M)
@bi('sprandn')
def _b_sprandn(m, n, d, nargout=1):
    M = _sps().random(_i(m), _i(n), density=_f(d), format='csc', random_state=_R.rs, data_rvs=_R.rs.standard_normal)
    return _mksp(M)
@bi('spdiags')
def _b_spdiags(B, d=None, m=None, n=None, nargout=1):
    sp = _sps()
    if d is None:
        raise MError('spdiags(A) (extracting diagonals) is not supported yet; use spdiags(B,d,m,n).')
    D = [int(v) for v in _flat(d)]
    if n is None and m is not None and type(m) is MSparse:
        raise MError('spdiags(B,d,A) (replacing diagonals) is not supported yet; use spdiags(B,d,m,n).')
    M, N = _i(m), _i(n)
    Bm = _arr(_n(B)).astype(float)
    if Bm.ndim == 2 and Bm.shape[1] != len(D) and Bm.shape[0] == 1 and len(D) == 1:
        Bm = Bm.T
    if Bm.shape[1] < len(D):
        raise MError('Number of columns of B must equal the number of diagonals.')
    rows, cols, vals = [], [], []
    for k, dk in enumerate(D):
        i0 = max(0, -dk); i1 = min(M, N - dk)
        if i1 <= i0:
            continue
        ii = np.arange(i0, i1)
        jj = ii + dk
        src = jj if M >= N else ii       # MATLAB: column index when m >= n, else row index
        src_ok = src < Bm.shape[0]
        rows.append(ii[src_ok]); cols.append(jj[src_ok]); vals.append(Bm[src[src_ok], k])
    if rows:
        R_ = np.concatenate(rows); C_ = np.concatenate(cols); V_ = np.concatenate(vals)
    else:
        R_ = C_ = np.zeros(0, int); V_ = np.zeros(0)
    # later diagonals in the list overwrite earlier ones at the same position (MATLAB: duplicates replaced)
    M_ = sp.lil_matrix((M, N))
    for r_, c_, v in zip(R_, C_, V_):
        M_[r_, c_] = v
    return _mksp(M_)
@bi('nonzeros')
def _b_nonzeros(A, nargout=1):
    if type(A) is MSparse:
        co = A.m.tocsc().tocoo()
        order = np.lexsort((co.row, co.col))
        v = co.data[order]
    else:
        X = _na(A).ravel(order='F'); v = X[X != 0]
    return _r(v.reshape(-1, 1).astype(float)) if v.size else np.zeros((0, 1))
@bi('spfun')
def _b_spfun(f, S, nargout=1):
    m = S.m.copy() if type(S) is MSparse else _sps().csc_matrix(_na(S))
    m.data = _flat(_callf(f, _r(m.data.reshape(-1, 1))))
    return _mksp(m)
@bi('nzmax')
def _b_nzmax(S, nargout=1):
    return float(S.m.nnz) if type(S) is MSparse else float(np.count_nonzero(_n(S)))

def _wrap_sparse(name, fn):
    base = _BI[name]
    def f(*a, nargout=1):
        if any(type(x) is MSparse for x in a):
            return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = f

def _sp_nnz(A, nargout=1):
    return float(A.m.count_nonzero())
_wrap_sparse('nnz', _sp_nnz)

def _sp_find(A, k=None, *o, nargout=1):
    co = A.m.tocsc().tocoo()
    order = np.lexsort((co.row, co.col))
    r_, c_, v_ = co.row[order], co.col[order], co.data[order]
    keep = v_ != 0
    r_, c_, v_ = r_[keep], c_[keep], v_[keep]
    if k is not None:
        kk = _i(k)
        last = any(type(x) is str and x.lower() == 'last' for x in o)
        sl = slice(-kk, None) if last else slice(0, kk)
        r_, c_, v_ = r_[sl], c_[sl], v_[sl]
    R = A.m.shape[0]
    isrow = R == 1
    sh = (1, -1) if isrow else (-1, 1)
    if nargout <= 1:
        lin = (c_ * R + r_ + 1).astype(float)
        return _r(lin.reshape(sh)) if lin.size else (np.zeros((1, 0)) if isrow else np.zeros((0, 1)))
    out = [_r((r_ + 1.0).reshape(sh)), _r((c_ + 1.0).reshape(sh)), _r(v_.astype(float).reshape(sh))]
    return tuple(out[:nargout])
_wrap_sparse('find', _sp_find)

def _sp_reduce(kind):
    def f(x, *a, nargout=1):
        m = x.m
        nums = [v for v in a if type(v) is not str]
        strs = [v.lower() for v in a if type(v) is str]
        if 'all' in strs:
            return float(m.sum()) if kind == 'sum' else float(m.sum() / max(m.shape[0] * m.shape[1], 1))
        if nums:
            ax = _i(nums[0]) - 1
        else:
            ax = 0 if m.shape[0] != 1 else 1
        s = np.asarray(m.sum(axis=ax)).reshape((1, -1) if ax == 0 else (-1, 1))
        if kind == 'mean':
            s = s / m.shape[ax]
        return _mksp(s)
    return f
_wrap_sparse('sum', _sp_reduce('sum'))
_wrap_sparse('mean', _sp_reduce('mean'))

def _sp_size_pass(name):
    pass

def _sp_diag(v, k=0.0, nargout=1):
    sp = _sps()
    m = v.m
    if m.shape[0] == 1 or m.shape[1] == 1:
        vals = m.toarray().ravel()
        return _mksp(sp.diags(vals, _i(k), format='csc'))
    return _mksp(m.diagonal(_i(k)).reshape(-1, 1))
_wrap_sparse('diag', _sp_diag)

def _sp_kron(a, b, nargout=1):
    sp = _sps()
    A = a.m if type(a) is MSparse else sp.csc_matrix(_na(a))
    B = b.m if type(b) is MSparse else sp.csc_matrix(_na(b))
    return _mksp(sp.kron(A, B, format='csc'))
_wrap_sparse('kron', _sp_kron)

_wrap_sparse('abs', lambda x, nargout=1: _mksp(abs(x.m)))
_wrap_sparse('sqrt', lambda x, nargout=1: _mksp(x.m.sqrt()) if x.m.nnz == 0 or x.m.data.min() >= 0 else _BI['sqrt'](_n(x)))
_wrap_sparse('trace', lambda x, nargout=1: float(x.m.diagonal().sum()))
_wrap_sparse('transpose', lambda x, nargout=1: _tr(x))
_wrap_sparse('ctranspose', lambda x, nargout=1: _ctr(x))
_wrap_sparse('double', lambda x, nargout=1: _mksp(x.m.astype(float)))
_wrap_sparse('logical', lambda x, nargout=1: MSparse((x.m != 0).tocsc()))
_wrap_sparse('isreal', lambda x, nargout=1: not np.iscomplexobj(x.m.data))
_wrap_sparse('tril', lambda x, k=0.0, nargout=1: _mksp(_sps().tril(x.m, _i(k))))
_wrap_sparse('triu', lambda x, k=0.0, nargout=1: _mksp(_sps().triu(x.m, _i(k))))

def _sp_norm(x, p=2.0, nargout=1):
    from scipy.sparse import linalg as spl
    m = x.m
    if m.shape[0] == 1 or m.shape[1] == 1:
        v = m.toarray().ravel()
        if type(p) is str:
            return float(np.linalg.norm(v)) if p.lower() == 'fro' else float(np.max(np.abs(v)))
        return float(np.linalg.norm(v, _f(p)))
    if type(p) is str:
        pl = p.lower()
        return float(spl.norm(m, 'fro')) if pl == 'fro' else float(spl.norm(m, np.inf))
    pv = _f(p)
    if pv == 1 or pv == math.inf:
        return float(spl.norm(m, pv))
    if pv == 2:
        _warn('norm(S,2) of a sparse matrix uses svds (the largest singular value).')
        return float(spl.svds(m.astype(float), k=1, return_singular_vectors=False)[0]) if min(m.shape) > 1 else float(np.linalg.norm(m.toarray(), 2))
    raise MError('Only 1, 2, Inf and fro norms are supported for sparse matrices.')
_wrap_sparse('norm', _sp_norm)

def _sp_inv(x, nargout=1):
    from scipy.sparse import linalg as spl
    _warn('INV of a sparse matrix is usually dense and slow; consider A\\b instead.')
    try:
        return _mksp(spl.inv(x.m.tocsc()))
    except Exception:
        _singular_warn(); return _r(np.full(x.m.shape, np.inf))
_wrap_sparse('inv', _sp_inv)

def _sp_dense_fallback(name):
    base = _BI[name]
    def f(*a, nargout=1):
        return base(*[(_r(_sp_dense(x, name)) if type(x) is MSparse else x) for x in a], nargout=nargout)
    return f
for _nm in ('det', 'lu', 'chol', 'qr', 'eig', 'max', 'min', 'any', 'all', 'cumsum', 'prod', 'sort', 'mat2str', 'num2str',
            'interp1', 'plot', 'spy_dense', 'expm', 'rank', 'cond', 'pinv', 'svd', 'histogram', 'surf', 'imagesc', 'disp_dense',
            'reshape', 'repmat', 'size_dense', 'isnan', 'isinf', 'isfinite', 'round', 'floor', 'ceil', 'exp', 'log', 'sign'):
    if _nm in _BI:
        _BI[_nm] = _sp_dense_fallback(_nm) if _nm not in ('reshape',) else _BI[_nm]

def _sp_reshape(x, *dims, nargout=1):
    sp = _sps()
    shape = [int(v) for v in _flat(dims[0])] if len(dims) == 1 else [(-1 if (type(d) is np.ndarray and d.size == 0) else _i(d)) for d in dims]
    R, C = x.m.shape
    if -1 in shape:
        known = int(np.prod([s for s in shape if s != -1])); shape[shape.index(-1)] = (R * C) // known
    if len(shape) != 2 or shape[0] * shape[1] != R * C:
        raise MError('Number of elements must not change.')
    co = x.m.tocoo()
    lin = co.col.astype(np.int64) * R + co.row
    return _mksp(sp.coo_matrix((co.data, (lin % shape[0], lin // shape[0])), shape=tuple(shape)))
_wrap_sparse('reshape', _sp_reshape)

@bi('eigs')
def _b_eigs(A, *a, nargout=1):
    from scipy.sparse import linalg as spl
    M = A.m.astype(float) if type(A) is MSparse else _sps().csc_matrix(_na(A).astype(float))
    n = M.shape[0]
    k = 6
    sigma = None
    which = 'LM'
    rest = list(a)
    if rest and type(rest[0]) is not str and type(rest[0]) is not MStruct:
        k = _i(rest[0]); rest = rest[1:]
    if rest:
        s_ = rest[0]
        if type(s_) is str:
            m_ = {'largestabs': 'LM', 'lm': 'LM', 'smallestabs': 'SM', 'sm': 'SM', 'largestreal': 'LR', 'lr': 'LR', 'la': 'LR',
                  'smallestreal': 'SR', 'sr': 'SR', 'sa': 'SR', 'bothendsreal': 'BE'}
            which = m_.get(s_.lower(), 'LM')
        elif type(s_) is not MStruct:
            sigma = _f(s_)
    k = min(k, n) if n <= 50 else min(k, n - 2)
    sym = (abs(M - M.T) > 1e-12 * (abs(M).max() if M.nnz else 1)).nnz == 0
    if n <= 50:
        w, Vv = np.linalg.eigh(M.toarray()) if sym else np.linalg.eig(M.toarray())
        if sigma is not None:
            order = np.argsort(np.abs(w - sigma))
        elif which == 'SM':
            order = np.argsort(np.abs(w))
        elif which == 'LR':
            order = np.argsort(-np.real(w))
        elif which == 'SR':
            order = np.argsort(np.real(w))
        else:
            order = np.argsort(-np.abs(w))
        order = order[:k]
        w, Vv = w[order], Vv[:, order]
    else:
        if which == 'SM' and sigma is None:
            sigma = 0.0; which_ = 'LM'
        else:
            which_ = which if which != 'BE' else 'LM'
        if sym:
            wh = {'LM': 'LM', 'SM': 'SM', 'LR': 'LA', 'SR': 'SA'}.get(which_, 'LM')
            w, Vv = spl.eigsh(M, k=k, sigma=sigma, which=wh)
        else:
            w, Vv = spl.eigs(M, k=k, sigma=sigma, which=which_)
        if sigma is not None:
            order = np.argsort(np.abs(w - sigma))
        else:
            order = np.argsort(-np.abs(w)) if which_ == 'LM' else np.argsort(np.real(w) * (-1 if which_ == 'LR' else 1))
        w, Vv = w[order], Vv[:, order]
    if nargout >= 2:
        return _r(Vv), _r(np.diag(w))
    return _r(np.asarray(w).reshape(-1, 1))

def _iter_solver(kind):
    def f(A, b, *rest, nargout=1):
        rest = list(rest)
        if kind == 'gmres' and rest:
            rest = rest[1:]                       # gmres(A,b,restart,tol,maxit)
        tol = rest[0] if len(rest) > 0 else None
        maxit = rest[1] if len(rest) > 1 else None
        from scipy.sparse import linalg as spl
        M = A.m if type(A) is MSparse else (_sps().csc_matrix(_na(A)) if not callable(A) else None)
        bb = _flat(b)
        tol = 1e-6 if _empty(tol) else _f(tol)
        maxit = min(bb.size, 20) if _empty(maxit) else _i(maxit)
        fn = {'pcg': spl.cg, 'bicgstab': spl.bicgstab, 'gmres': spl.gmres, 'minres': spl.minres}[kind]
        maxit = max(maxit, 1)
        its = [0]
        def cb(*_a):
            its[0] += 1
        try:
            x, info = fn(M, bb, rtol=tol, maxiter=maxit, callback=cb)
        except TypeError:
            x, info = fn(M, bb, tol=tol, maxiter=maxit, callback=cb)
        relres = float(np.linalg.norm(bb - M @ x) / max(np.linalg.norm(bb), 1e-300))
        flag = 0.0 if info == 0 else 1.0
        if nargout < 2 and flag != 0:
            _out('%s stopped at iteration %d without converging to the desired tolerance %g\nbecause the maximum number of iterations was reached.\nThe iterate returned has relative residual %.2g.\n' % (kind, maxit, tol, relres))
        out = (_r(x.reshape(-1, 1)), flag, relres, float(its[0]))
        return out[:nargout] if nargout > 1 else out[0]
    return f
for _k in ('pcg', 'bicgstab', 'gmres', 'minres'):
    _BI[_k] = _iter_solver(_k)

@bi('spy')
def _b_spy(S, *a, nargout=0):
    m = S.m if type(S) is MSparse else _sps().csc_matrix(_na(S))
    co = m.tocoo()
    ax = _prep_ax()
    tr = {'t': 'scatter', 'x': _jl(co.col + 1.0), 'y': _jl(co.row + 1.0), 'color': '#0072BD', 'msize': 4.0, 'marker': '.',
          'filled': True, 'name': '', 'legendable': False}
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    ax['ydir'] = 'reverse'; ax['xlabel'] = 'nz = %d' % m.nnz; ax['equal'] = True
    ax['xlim'] = [0.0, m.shape[1] + 1.0]; ax['ylim'] = [0.0, m.shape[0] + 1.0]
    _touch()
    return None

_lin_b0 = _lin
def _lin(k, N, read=True, pos=None, nargs=1):
    if type(k) is MSparse:
        k = _r(k.m.toarray())
    return _lin_b0(k, N, read, pos, nargs)

_init_ns()
_NS['MStructArr'] = MStructArr
_NS['MSparse'] = MSparse

# =====================================================================================
# FOLDERS AND THE SEARCH PATH (addpath / rmpath / genpath / path / which)
# =====================================================================================
_UFP = {}          # function name -> {folder: fn}   ('' = current folder)
_SCP = {}          # script name   -> {folder: fn}
_PATH = []         # folders on the search path, in order

def _norm_dir(p):
    p = _s(p).replace('\\', '/').strip()
    for pre in ('/MATLAB Drive/', '/MATLAB Drive', './'):
        if p.startswith(pre):
            p = p[len(pre):]
    return p.strip('/')

def _reg(name, fn, folder=''):
    _UFP.setdefault(name, {})[folder] = fn
    if folder == '':
        _UF[name] = fn

def _regs(name, fn, folder=''):
    _SCP.setdefault(name, {})[folder] = fn
    if folder == '':
        _SC[name] = fn

def _on_path(name, table):
    d = table.get(name)
    if not d:
        return None
    if '' in d:
        return d['']
    for p in _PATH:
        if p in d:
            return d[p]
    return None

_lookup_b0 = _lookup
def _lookup(name):
    f = _lookup_b0(name)
    if f is not None:
        return f
    f = _on_path(name, _UFP)
    if f is not None:
        return f
    s = _on_path(name, _SCP)
    if s is not None:
        def runscript(*a, nargout=1):
            if a:
                raise MError('Attempt to execute SCRIPT %s as a function.' % name)
            try:
                s(_BASE)
            except _SRet:
                pass
            return None
        return runscript
    d = _UFP.get(name) or _SCP.get(name)
    if d:
        where = sorted(k for k in d if k)
        if where:
            raise MError("Unrecognized function or variable '%s'.\n'%s' exists in folder '%s', which is not on the MATLAB path. Use addpath('%s') first." % (name, name, where[0], where[0]))
    return None

_reset_defs_b0 = reset_definitions
def reset_definitions():
    _reset_defs_b0()
    _UFP.clear()
    _SCP.clear()

def _all_folders():
    out = set()
    for n in list(_FS.keys()) + [f for d in list(_UFP.values()) + list(_SCP.values()) for f in d]:
        parts = n.split('/')
        rng_ = range(1, len(parts)) if n in _FS or '.' in parts[-1] else range(1, len(parts) + 1)
        for k in rng_:
            out.add('/'.join(parts[:k]))
    out.discard('')
    return out

_KNOWN_DIRS = [set()]
def set_folders_json(js):
    _KNOWN_DIRS[0] = set(json.loads(js))

def _folder_exists(p):
    return p == '' or p in _KNOWN_DIRS[0] or p in _all_folders()

@bi('addpath')
def _b_addpath(*a, nargout=1):
    at_end = any(type(x) is str and x.lower() == '-end' for x in a) or any(type(x) is not str and _f(x) == 1 for x in a)
    dirs = []
    for x in a:
        if type(x) is not str or x.lower() in ('-end', '-begin', '-frozen'):
            continue
        for p in _s(x).split(';'):
            p = _norm_dir(p)
            if p and p not in dirs:
                dirs.append(p)
    old = ';'.join(_PATH)
    good = []
    for p in dirs:
        if _folder_exists(p):
            good.append(p)
        else:
            _warn('Name is nonexistent or not a directory: %s' % p)
    for p in good:
        if p in _PATH:
            _PATH.remove(p)
    if at_end:
        _PATH.extend(good)
    else:
        _PATH[0:0] = good
    return old if nargout >= 1 and nargout != 0 else None

@bi('rmpath')
def _b_rmpath(*a, nargout=1):
    for x in a:
        for p in _s(x).split(';'):
            p = _norm_dir(p)
            if p in _PATH:
                _PATH.remove(p)
            elif p:
                _warn('"%s" not found in path.' % p)
    return None

@bi('genpath')
def _b_genpath(d='', nargout=1):
    root = _norm_dir(d)
    if root and not _folder_exists(root):
        return ''
    subs = sorted(f for f in _all_folders() | _KNOWN_DIRS[0]
                  if (f == root or f.startswith(root + '/') or root == '') and not any(seg.startswith(('+', '@', '.')) or seg == 'private' for seg in f.split('/')))
    if root and root not in subs:
        subs.insert(0, root)
    return ';'.join(subs) + (';' if subs else '')

@bi('path')
def _b_path(*a, nargout=1):
    if a:
        newp = []
        for x in a:
            for p in _s(x).split(';'):
                p = _norm_dir(p)
                if p and p not in newp:
                    newp.append(p)
        _PATH[:] = newp
        return None
    s = ';'.join(['/MATLAB Drive'] + ['/MATLAB Drive/' + p for p in _PATH])
    if nargout >= 1 and nargout != 0:
        return s
    _out('\n\t\tMATLAB PATH\n\n' + ''.join('\t/MATLAB Drive/%s\n' % p for p in _PATH) + '\t/MATLAB Drive (thư mục hiện tại)\n\t<hàm dựng sẵn của trình mô phỏng>\n\n')
    return None

@bi('restoredefaultpath')
def _b_restoredefaultpath(*a, nargout=1):
    _PATH.clear()
    return None

@bi('which')
def _b_which(name, *a, nargout=1):
    n = _s(name)
    if n in _BASE:
        msg = "%s is a variable." % n
    elif n in _UF:
        msg = '/MATLAB Drive/%s.m' % n
    elif _on_path(n, _UFP) is not None or _on_path(n, _SCP) is not None:
        d = _UFP.get(n) or _SCP.get(n)
        folder = next((p for p in _PATH if p in d), '')
        msg = '/MATLAB Drive/%s%s.m' % (folder + '/' if folder else '', n)
    elif n in _SC:
        msg = '/MATLAB Drive/%s.m' % n
    elif n in _BI:
        msg = 'built-in (MATLAB Web simulator: %s)' % n
    else:
        msg = "'%s' not found." % n
    if nargout >= 1 and nargout != 0:
        return msg
    _out(msg + '\n')
    return None

_exist_b0 = _BI['exist']
@bi('exist')
def _b_exist2(name, *a, nargout=1):
    n = _s(name)
    kind = _s(a[0]).lower() if a else ''
    if kind == 'dir':
        return 7.0 if _folder_exists(_norm_dir(n)) and _norm_dir(n) else 0.0
    if kind == 'file' and (n in _FS or _norm_dir(n) in _FS):
        return 2.0
    r = _exist_b0(name, *a)
    if r == 0.0:
        if _on_path(n, _UFP) is not None or _on_path(n, _SCP) is not None:
            return 2.0
        if not kind and _folder_exists(_norm_dir(n)) and _norm_dir(n):
            return 7.0
    return r

@bi('isfolder', 'isdir')
def _b_isfolder(p, nargout=1):
    q = _norm_dir(p)
    return bool(q) and _folder_exists(q)

# data files inside folders: readmatrix('data/x.csv') etc.
def _fs_read_text(name):
    n = _norm_dir(name)
    if n not in _FS:
        b = n.split('/')[-1]
        if b in _FS:
            n = b
        else:
            raise MError("Unable to find or open '%s'. Check the path and filename or file permissions." % _s(name))
    return _FS[n].decode('utf-8', errors='replace')

# struct2cell of a struct array: nf x size(s)
def _sa_struct2cell(S, nargout=1):
    nf = len(S.fields)
    shape = (nf,) + tuple(S.a.shape)
    c = np.empty(shape, dtype=object)
    for idx, el in np.ndenumerate(S.a):
        for i, f in enumerate(S.fields):
            c[(i,) + idx] = el.f[f]
    while c.ndim > 2 and c.shape[-1] == 1:
        c = c.reshape(c.shape[:-1])
    return MCell(c)
_BI['struct2cell'] = (lambda base: (lambda *a, nargout=1: _sa_struct2cell(*a) if a and type(a[0]) is MStructArr else base(*a, nargout=nargout)))(_BI['struct2cell'])

_init_ns()
_NS['MStructArr'] = MStructArr
_NS['MSparse'] = MSparse


# =====================================================================================
# SYMBOLIC MATH (subset of the Symbolic Math Toolbox) on SymPy
# =====================================================================================
_SYP = [None]
def _sy():
    if _SYP[0] is None:
        try:
            import sympy
        except ImportError:
            raise MError('Symbolic Math needs the SymPy package, which could not be loaded in this browser.')
        import warnings
        warnings.filterwarnings('ignore', module='sympy')
        try:
            from sympy.utilities.exceptions import SymPyDeprecationWarning
            warnings.filterwarnings('ignore', category=SymPyDeprecationWarning)
        except Exception:
            pass
        _SYP[0] = sympy
    return _SYP[0]

class MSym(object):
    """symbolic array: m = sympy ImmutableMatrix (2-D); args = tuple of symbols for a symbolic function y(t)"""
    __slots__ = ('m', 'args')
    def __init__(self, m, args=None):
        self.m = m
        self.args = args

def _symnum(x):
    sp = _sy()
    if type(x) is bool or type(x) is np.bool_:
        return sp.Integer(int(x))
    if type(x) is complex or type(x) is np.complex128:
        return _symnum(x.real) + sp.I * _symnum(x.imag)
    x = float(x)
    if math.isnan(x):
        return sp.nan
    if math.isinf(x):
        return sp.oo if x > 0 else -sp.oo
    if x == int(x) and abs(x) < 2 ** 53:
        return sp.Integer(int(x))
    k = round(x / math.pi * 12)
    if k != 0 and abs(k) <= 1200 and float(sp.Rational(k, 12) * math.pi) == x:
        return sp.Rational(k, 12) * sp.pi
    r = sp.Rational(x).limit_denominator(10 ** 7)
    if float(r) == x:
        return r
    try:
        q = sp.nsimplify(x, [sp.pi], tolerance=1e-15, rational=False)
        if q.is_number and abs(float(q) - x) <= 4 * 2.2e-16 * abs(x) and sp.count_ops(q) <= 8 and not isinstance(q, sp.Float) and not q.is_Rational:
            return q
    except Exception:
        pass
    return sp.Rational(x)

def _symm(x):
    """any MATLAB value -> sympy ImmutableMatrix"""
    sp = _sy()
    t = type(x)
    if t is MSym:
        return x.m
    if t is float or t is int or t is bool or t is complex or isinstance(x, (np.floating, np.integer, np.bool_)):
        return sp.ImmutableMatrix([[_symnum(x)]])
    if t is np.ndarray:
        if x.dtype == object:
            return sp.ImmutableMatrix(x.shape[0], x.shape[1], [(_symm(v)[0] if v is not None else sp.Integer(0)) for v in x.ravel()])
        a = x if x.ndim == 2 else x.reshape(x.shape[0], -1)
        return sp.ImmutableMatrix(a.shape[0], a.shape[1], [_symnum(v) for v in a.ravel()])
    if t is str:
        return sp.ImmutableMatrix([[_parse_sym(x)]])
    raise MError("Unable to convert '%s' to 'sym'." % _class(x))

def _mk(M, args=None):
    sp = _sy()
    if not isinstance(M, sp.ImmutableMatrix):
        M = sp.ImmutableMatrix(M)
    return MSym(M, args)

def _se(x):
    """scalar sympy expression"""
    m = _symm(x)
    if m.shape != (1, 1):
        raise MError('Expected a scalar symbolic expression.')
    return m[0, 0]

def _parse_sym(s):
    sp = _sy()
    s = _s(s).strip()
    if re.match(r'^[A-Za-z]\w*$', s):
        return sp.Symbol(s)
    py = s.replace('.^', '**').replace('^', '**').replace('.*', '*').replace('./', '/').replace('~=', '!=')
    try:
        return sp.sympify(py, locals={'i': sp.I, 'pi': sp.pi, 'e': sp.Symbol('e'), 'E': sp.Symbol('E')})
    except Exception:
        raise MError("Unable to convert '%s' to a symbolic expression." % s)

def _syms_obj(x):
    """iterable of sympy symbols from a sym array, cell or char"""
    t = type(x)
    if t is MCell:
        out = []
        for v in x.a.ravel(order='F'):
            out.extend(_syms_obj(v))
        return out
    if t is str:
        return [_sy().Symbol(x)]
    return list(_symm(x).T)

# ------------------------------------------------------------- printing (MATLAB style)
def _symstr(e):
    sp = _sy()
    if isinstance(e, sp.MatrixBase):
        rows = ['[' + ', '.join(_symstr(e[i, j]) for j in range(e.shape[1])) + ']' for i in range(e.shape[0])]
        return rows[0] if len(rows) == 1 else '[' + '; '.join(r[1:-1] for r in rows) + ']'
    if isinstance(e, sp.core.relational.Relational):
        ops = {'==': '==', '!=': '~=', '<': '<', '>': '>', '<=': '<=', '>=': '>='}
        return '%s %s %s' % (_symstr(e.lhs), ops.get(e.rel_op, e.rel_op), _symstr(e.rhs))
    if e is sp.true:
        return 'symtrue'
    if e is sp.false:
        return 'symfalse'
    if isinstance(e, sp.Float):
        s = sp.sstr(e)
        return s
    s = sp.sstr(e, order='lex') if not e.is_Number else sp.sstr(e)
    s = s.replace('**', '^')
    s = re.sub(r'\bconjugate\(', 'conj(', s)
    s = re.sub(r'\bAbs\(', 'abs(', s)
    s = re.sub(r'\bDerivative\(', 'diff(', s)
    s = re.sub(r'\bHeaviside\(', 'heaviside(', s)
    s = re.sub(r'\bDiracDelta\(', 'dirac(', s)
    s = re.sub(r'\bre\(', 'real(', s)
    s = re.sub(r'\bim\(', 'imag(', s)
    s = re.sub(r'\bzoo\b', 'Inf', s)
    s = re.sub(r'\boo\b', 'Inf', s)
    s = re.sub(r'\bnan\b', 'NaN', s)
    s = re.sub(r'(?<![\w.])I\b', '1i', s)
    s = re.sub(r'(?<![\w.])E\b', 'exp(1)', s)
    s = re.sub(r'\bE\^', 'exp(1)^', s)
    return s

def _sym_rows(x):
    m = x.m
    if m.shape[0] * m.shape[1] == 0:
        return 'Empty sym: %d-by-%d\n' % m.shape
    if m.shape == (1, 1):
        return _symstr(m[0, 0]) + '\n'
    return ''.join('[' + ', '.join(_symstr(m[i, j]) for j in range(m.shape[1])) + ']\n' for i in range(m.shape[0]))

def _sym_funcname(x):
    f = x.m[0, 0]
    if x.args is not None:
        return '(' + ', '.join(str(a) for a in x.args) + ')'
    return ''

_dispstr_s0 = _dispstr
def _dispstr(name, x):
    if type(x) is MSym:
        head = name + (_sym_funcname(x) if x.args is not None else '')
        return '%s =\n \n%s \n' % (head, _sym_rows(x))
    return _dispstr_s0(name, x)

_body_s0 = _body
def _body(x):
    if type(x) is MSym:
        return _sym_rows(x)
    return _body_s0(x)

_summ_s0 = _summ
def _summ(v, inner=False):
    if type(v) is MSym:
        if v.m.shape == (1, 1) and not inner:
            s = _symstr(v.m[0, 0])
            return s if len(s) <= 40 else '1×1 sym'
        return ('[%s sym]' if not inner else '%s sym') % _szstr(v.m.shape)
    return _summ_s0(v, inner)

_cell_item_s0 = _cell_item
def _cell_item(v):
    if type(v) is MSym:
        return '{%s sym}' % _szstr(v.m.shape)
    return _cell_item_s0(v)

_ws_value_s0 = _ws_value
def _ws_value(v):
    if type(v) is MSym:
        if v.m.shape == (1, 1):
            s = _symstr(v.m[0, 0])
            return s if len(s) <= 60 else '1×1 sym'
        return '%s sym' % _szstr(v.m.shape)
    return _ws_value_s0(v)

_var_json_s0 = var_json
def var_json(name, maxr=1000, maxc=200):
    v = _BASE.get(name)
    if type(v) is MSym:
        return json.dumps({'kind': 'text', 'text': _sym_rows(v)})
    return _var_json_s0(name, maxr, maxc)

_bytes_s0 = _bytes
def _bytes(v):
    if type(v) is MSym:
        return 8 * max(1, v.m.shape[0] * v.m.shape[1])
    return _bytes_s0(v)

_shape_s0 = _shape
def _shape(x):
    if type(x) is MSym:
        return x.m.shape
    return _shape_s0(x)

_class_s0 = _class
def _class(x):
    if type(x) is MSym:
        return 'sym'
    return _class_s0(x)

_cp_s0 = _cp
def _cp(x):
    if type(x) is MSym:
        return x
    return _cp_s0(x)

def _sym_double(x):
    sp = _sy()
    m = x.m
    out = []
    cplx = False
    for e in m:
        if e.free_symbols:
            raise MError('Unable to convert expression containing symbolic variables into double array. Apply \'subs\' function first to substitute values for variables.')
        if isinstance(e, sp.core.relational.Relational) or e in (sp.true, sp.false):
            v = bool(e)
            out.append(float(v)); continue
        v = complex(sp.N(e, 17))
        if v.imag != 0:
            cplx = True
        out.append(v)
    if cplx:
        a = np.array(out, dtype=complex)
    else:
        a = np.array([v.real if type(v) is complex else v for v in out], dtype=float)
    return a.reshape(m.shape)

_n_s0 = _n
def _n(x):
    if type(x) is MSym:
        return _sym_double(x)
    return _n_s0(x)

_f_s0 = _f
def _f(x):
    if type(x) is MSym:
        return float(_sym_double(x).reshape(-1)[0].real)
    return _f_s0(x)

_t_s0 = _t
def _t(x):
    if type(x) is MSym:
        sp = _sy()
        if x.m.shape[0] * x.m.shape[1] == 0:
            return False
        for e in x.m:
            r = e
            if isinstance(e, sp.core.relational.Relational):
                r = e.func(sp.simplify(e.lhs - e.rhs), 0)
            if r is sp.true:
                continue
            if r is sp.false:
                return False
            if not r.free_symbols and not isinstance(r, sp.core.relational.Relational):
                if complex(sp.N(r)) == 0:
                    return False
                continue
            raise MError('Unable to prove \'%s\' literally. Use \'isAlways\' to test the statement mathematically.' % _symstr(e))
        return True
    return _t_s0(x)

_for_s0 = _for
def _for(v):
    if type(v) is MSym:
        return [_mk(v.m[:, j]) for j in range(v.m.shape[1])]
    return _for_s0(v)

# ------------------------------------------------------------- arithmetic
def _sym_ew(a, b, f, opname):
    A, B = _symm(a), _symm(b)
    if A.shape == (1, 1) and B.shape != (1, 1):
        return _mk(B.applyfunc(lambda e: f(A[0, 0], e)))
    if B.shape == (1, 1):
        return _mk(A.applyfunc(lambda e: f(e, B[0, 0])))
    if A.shape != B.shape:
        if A.shape[0] in (1, B.shape[0]) and A.shape[1] in (1, B.shape[1]) or B.shape[0] in (1, A.shape[0]) and B.shape[1] in (1, A.shape[1]):
            r, c = max(A.shape[0], B.shape[0]), max(A.shape[1], B.shape[1])
            g = lambda M, i, j: M[i if M.shape[0] > 1 else 0, j if M.shape[1] > 1 else 0]
            return _mk(_sy().ImmutableMatrix(r, c, lambda i, j: f(g(A, i, j), g(B, i, j))))
        raise MError('Arrays have incompatible sizes for this operation.')
    return _mk(_sy().ImmutableMatrix(A.shape[0], A.shape[1], lambda i, j: f(A[i, j], B[i, j])))

def _issym(a, b=None):
    return type(a) is MSym or type(b) is MSym

def _symwrap2(base, opname, f, matf=None):
    def op(a, b):
        if type(a) is MSym or type(b) is MSym:
            if matf is not None:
                return matf(a, b)
            return _sym_ew(a, b, f, opname)
        return base(a, b)
    return op

def _sym_mtimes(a, b):
    A, B = _symm(a), _symm(b)
    if A.shape == (1, 1) or B.shape == (1, 1):
        return _sym_ew(a, b, lambda x, y: x * y, '*')
    if A.shape[1] != B.shape[0]:
        raise MError('Inner matrix dimensions must agree.')
    return _mk(A * B)

def _sym_mrdiv(a, b):
    A, B = _symm(a), _symm(b)
    if B.shape == (1, 1):
        return _sym_ew(a, b, lambda x, y: x / y, '/')
    return _mk(A * B.inv())

def _sym_mldiv(a, b):
    A, B = _symm(a), _symm(b)
    if A.shape == (1, 1):
        return _sym_ew(a, b, lambda x, y: y / x, '\\')
    if A.shape[0] == A.shape[1]:
        return _mk(A.LUsolve(B))
    return _mk(A.pinv() * B)

def _sym_mpow(a, b):
    A, B = _symm(a), _symm(b)
    if A.shape == (1, 1) and B.shape == (1, 1):
        return _mk([[A[0, 0] ** B[0, 0]]])
    if B.shape == (1, 1) and A.shape[0] == A.shape[1]:
        return _mk(A ** B[0, 0])
    raise MError('Incorrect dimensions for raising a matrix to a power. Check that the matrix is square and the power is a scalar. To operate on each element of the matrix individually, use POWER (.^) for elementwise power.')

_plus = _symwrap2(_plus, '+', lambda x, y: x + y)
_minus = _symwrap2(_minus, '-', lambda x, y: x - y)
_times = _symwrap2(_times, '.*', lambda x, y: x * y)
_rdiv = _symwrap2(_rdiv, './', lambda x, y: x / y)
_pow = _symwrap2(_pow, '.^', lambda x, y: x ** y)
_mtimes = _symwrap2(_mtimes, '*', None, _sym_mtimes)
_mrdiv = _symwrap2(_mrdiv, '/', None, _sym_mrdiv)
_mldiv = _symwrap2(_mldiv, '\\', None, _sym_mldiv)
_mpow = _symwrap2(_mpow, '^', None, _sym_mpow)
def _ldiv(a, b):
    return _rdiv(b, a)

def _relop(name, fn):
    base = globals()[name]
    def op(a, b):
        if type(a) is MSym or type(b) is MSym:
            sp = _sy()
            return _sym_ew(a, b, lambda x, y: fn(sp)(x, y), name)
        return base(a, b)
    globals()[name] = op
_relop('_eq', lambda sp: (lambda x, y: sp.Eq(x, y, evaluate=False)))
_relop('_ne', lambda sp: (lambda x, y: sp.Ne(x, y, evaluate=False)))
_relop('_lt', lambda sp: (lambda x, y: sp.Lt(x, y, evaluate=False)))
_relop('_gt', lambda sp: (lambda x, y: sp.Gt(x, y, evaluate=False)))
_relop('_le', lambda sp: (lambda x, y: sp.Le(x, y, evaluate=False)))
_relop('_ge', lambda sp: (lambda x, y: sp.Ge(x, y, evaluate=False)))

_neg_s0 = _neg
def _neg(a):
    if type(a) is MSym:
        return _mk(-a.m, a.args)
    return _neg_s0(a)
_uplus_s0 = _uplus
def _uplus(a):
    return a if type(a) is MSym else _uplus_s0(a)
_ctr_s0 = _ctr
def _ctr(a):
    if type(a) is MSym:
        return _mk(a.m.H)
    return _ctr_s0(a)
_tr_s0 = _tr
def _tr(a):
    if type(a) is MSym:
        return _mk(a.m.T)
    return _tr_s0(a)

# ------------------------------------------------------------- concatenation, indexing, assignment
def _sym_cat(items, h):
    sp = _sy()
    ms = [_symm(x) for x in items if not (type(x) is np.ndarray and x.size == 0) and not (type(x) is MSym and x.m.shape[0] * x.m.shape[1] == 0)]
    if not ms:
        return _mk(sp.zeros(0, 0))
    try:
        return _mk(sp.Matrix.hstack(*ms) if h else sp.Matrix.vstack(*ms))
    except Exception:
        raise MError('Dimensions of arrays being concatenated are not consistent.')
_hcat_s0 = _hcat
def _hcat(items):
    if any(type(x) is MSym for x in items):
        return _sym_cat(items, True)
    return _hcat_s0(items)
_vcat_s0 = _vcat
def _vcat(items):
    if any(type(x) is MSym for x in items):
        return _sym_cat(items, False)
    return _vcat_s0(items)

def _sym_obj(x):
    m = x.m
    a = np.empty(m.shape, dtype=object)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            a[i, j] = m[i, j]
    return a

def _obj_sym(a):
    sp = _sy()
    if type(a) is not np.ndarray:
        return _mk([[a if a is not None else sp.Integer(0)]])
    if a.ndim == 1:
        a = a.reshape(1, -1)
    if a.ndim > 2:
        a = a.reshape(a.shape[0], -1, order='F')
    return _mk(sp.ImmutableMatrix(a.shape[0], a.shape[1], [sp.Integer(0) if v is None else v for v in a.ravel()]))

_idx_s0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MSym:
        if type(args) is not list:
            args = args(A)
        if A.args is not None:
            # symbolic function call y(0) -> substitute arguments
            if len(args) != len(A.args):
                raise MError('Symbolic function expected %d input arguments but received %d.' % (len(A.args), len(args)))
            sub = {}
            vals = []
            for s_, v in zip(A.args, args):
                vm = _symm(v)
                vals.append(vm)
            if all(vm.shape == (1, 1) for vm in vals):
                return _mk(A.m.subs({s_: vm[0, 0] for s_, vm in zip(A.args, vals)}, simultaneous=True))
            raise MError('Symbolic function arguments must be scalars.')
        r = _aidx(_sym_obj(A), args)
        return _obj_sym(r)
    return _idx_s0(A, args, nargout)

_assign_val_s0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) is MSym or (type(rhs) is MSym and (A is None or type(A) in (np.ndarray, float, bool))):
        sp = _sy()
        if type(args) is not list:
            args = args(A)
        base = _sym_obj(A) if type(A) is MSym else (np.empty((0, 0), dtype=object) if A is None or (type(A) is np.ndarray and A.size == 0) else _sym_obj(_mk(_symm(A))))
        if type(rhs) is np.ndarray and rhs.size == 0 and rhs.dtype != object:
            return _obj_sym(_delete(base, args))
        R = _sym_obj(rhs if type(rhs) is MSym else _mk(_symm(rhs)))
        out = _assign_arr(base, args, R, True)
        flat = out.reshape(-1)
        for i in range(flat.size):
            if flat[i] is None or type(flat[i]) is np.ndarray:
                flat[i] = sp.Integer(0)
        return _obj_sym(out)
    return _assign_val_s0(A, args, rhs, own)

# ------------------------------------------------------------- creating symbols
def _mksym(name, assume=None):
    sp = _sy()
    kw = {}
    if assume in ('real',):
        kw['real'] = True
    elif assume in ('positive',):
        kw['positive'] = True
    elif assume in ('integer',):
        kw['integer'] = True
    elif assume in ('rational',):
        kw['rational'] = True
    return sp.Symbol(name, **kw)

def _syms(V, args):
    sp = _sy()
    names = []
    assume = None
    toks = []
    for a in args:
        toks.extend(_s(a).split())
    for tk in toks:
        if tk in ('real', 'positive', 'integer', 'rational', 'clear'):
            assume = tk
        else:
            names.append(tk)
    if not names:
        _out('Your symbolic variables are:\n\n' + '  '.join(k for k, v in sorted(V.items()) if type(v) is MSym) + '\n\n')
        return None
    for n in names:
        m = re.match(r'^([A-Za-z]\w*)(?:\(([^)]*)\))?(?:\[([^\]]*)\])?$', n)
        if not m:
            raise MError("Invalid variable name '%s'." % n)
        nm, fargs, dims = m.group(1), m.group(2), m.group(3)
        if fargs is not None:
            argsyms = []
            for an in [x.strip() for x in fargs.split(',') if x.strip()]:
                s_ = V.get(an)
                if type(s_) is MSym and s_.m.shape == (1, 1) and s_.m[0, 0].is_Symbol:
                    sy = s_.m[0, 0]
                else:
                    sy = _mksym(an, assume)
                V[an] = _mk([[sy]])
                argsyms.append(sy)
            V[nm] = _mk([[sp.Function(nm)(*argsyms)]], tuple(argsyms))
        else:
            V[nm] = _mk([[_mksym(nm, assume)]])
    return None

@bi('syms')
def _b_syms(*a, nargout=1):
    return _syms(_BASE, list(a))

@bi('sym')
def _b_sym(x, *a, nargout=1):
    sp = _sy()
    if type(x) is str:
        if a and type(a[0]) is not str:
            dims = [int(v) for v in _flat(a[0])]
            if len(dims) == 1:
                dims = [dims[0], dims[0]]
            r, c = dims
            if r == 1 or c == 1:
                n = r * c
                els = [_mksym('%s%d' % (x, k + 1)) for k in range(n)]
                return _mk(sp.ImmutableMatrix(r, c, els))
            return _mk(sp.ImmutableMatrix(r, c, lambda i, j: _mksym('%s%d_%d' % (x, i + 1, j + 1))))
        assume = _s(a[0]).lower() if a else None
        if assume and re.match(r'^[A-Za-z]\w*$', x):
            return _mk([[_mksym(x, assume)]])
        return _mk([[_parse_sym(x)]])
    if a and type(a[0]) is str and _s(a[0]).lower() in ('d', 'f', 'e', 'r'):
        mode = _s(a[0]).lower()
        if mode in ('d', 'f'):
            return _mk(_symm(x).applyfunc(lambda e: sp.Float(e, 32) if e.is_number else e))
    return _mk(_symm(x))

# ------------------------------------------------------------- helpers
def _symvar_list(M):
    syms = set()
    for e in M:
        syms |= e.free_symbols
    return sorted(syms, key=lambda s: str(s))

def _default_var(M):
    vs = _symvar_list(M)
    if not vs:
        return None
    def key(s):
        n = str(s)
        c = n[0]
        return (abs(ord(c.lower()) - ord('x')), ord(c.lower()) < ord('x'), n)
    return sorted(vs, key=key)[0]

def _var_of(v):
    m = _symm(v)
    if m.shape != (1, 1) or not m[0, 0].is_Symbol:
        if m.shape == (1, 1) and m[0, 0].is_Function:
            return m[0, 0]
        raise MError('Second argument must be a variable.')
    return m[0, 0]

def _apply(x, f):
    return _mk(_symm(x).applyfunc(f))

def _sym_dispatch(name, fn):
    """route calls with any sym argument to fn, others to the existing builtin"""
    base = _BI.get(name)
    def w(*a, nargout=1):
        if any(type(v) is MSym for v in a) or base is None:
            return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = w

def _sym_only(*names):
    def deco(fn):
        for n in names:
            _sym_dispatch(n, fn)
        return fn
    return deco

# elementwise math functions
def _install_elementwise():
    table = {
        'sin': 'sin', 'cos': 'cos', 'tan': 'tan', 'asin': 'asin', 'acos': 'acos', 'atan': 'atan',
        'sinh': 'sinh', 'cosh': 'cosh', 'tanh': 'tanh', 'asinh': 'asinh', 'acosh': 'acosh', 'atanh': 'atanh',
        'sec': 'sec', 'csc': 'csc', 'cot': 'cot', 'exp': 'exp', 'log': 'log', 'sqrt': 'sqrt', 'abs': 'Abs',
        'gamma': 'gamma', 'erf': 'erf', 'erfc': 'erfc', 'real': 're', 'imag': 'im', 'conj': 'conjugate',
        'floor': 'floor', 'ceil': 'ceiling', 'sign': 'sign', 'heaviside': 'Heaviside', 'dirac': 'DiracDelta',
        'factorial': 'factorial', 'angle': 'arg',
    }
    for mname, sname in table.items():
        def mk(sname):
            return lambda x, *rest, nargout=1: _apply(x, lambda e: getattr(_sy(), sname)(e))
        _sym_dispatch(mname, mk(sname))
    _sym_dispatch('log10', lambda x, nargout=1: _apply(x, lambda e: _sy().log(e, 10)))
    _sym_dispatch('log2', lambda x, nargout=1: _apply(x, lambda e: _sy().log(e, 2)))
    _sym_dispatch('atan2', lambda y, x, nargout=1: _sym_ew(y, x, lambda a, b: _sy().atan2(a, b), 'atan2'))
    _sym_dispatch('nthroot', lambda x, n, nargout=1: _sym_ew(x, n, lambda a, b: _sy().real_root(a, b), 'nthroot'))
    _sym_dispatch('mod', lambda x, n, nargout=1: _sym_ew(x, n, lambda a, b: _sy().Mod(a, b), 'mod'))
    _sym_dispatch('max', lambda a, b=None, *r, nargout=1: _sym_ew(a, b, lambda x, y: _sy().Max(x, y), 'max') if b is not None and not (type(b) is np.ndarray and b.size == 0) else _mk([[_sy().Max(*list(_symm(a)))]]))
    _sym_dispatch('min', lambda a, b=None, *r, nargout=1: _sym_ew(a, b, lambda x, y: _sy().Min(x, y), 'min') if b is not None and not (type(b) is np.ndarray and b.size == 0) else _mk([[_sy().Min(*list(_symm(a)))]]))
_install_elementwise()

@_sym_only('double', 'single')
def _bs_double(x, nargout=1):
    return _r(_sym_double(x))

@_sym_only('disp')
def _bs_disp(x, nargout=1):
    _out(_sym_rows(x))
    return None

@_sym_only('display')
def _bs_display(x, nargout=1):
    _out(_dispstr('ans', x))
    return None

@_sym_only('char', 'string')
def _bs_char(x, *a, nargout=1):
    m = x.m
    return _symstr(m[0, 0]) if m.shape == (1, 1) else _symstr(m)

@_sym_only('isequal', 'isequaln')
def _bs_isequal(a, b, *more, nargout=1):
    try:
        A, B = _symm(a), _symm(b)
    except MError:
        return False
    if A.shape != B.shape:
        return False
    ok = all(_sy().simplify(x - y) == 0 if not (isinstance(x, _sy().core.relational.Relational)) else x == y for x, y in zip(A, B))
    return ok and all(_bs_isequal(a, m) for m in more)

@_sym_only('numel')
def _bs_numel(x, nargout=1):
    return float(x.m.shape[0] * x.m.shape[1])

@_sym_only('sum')
def _bs_sum(x, dim=None, *r, nargout=1):
    sp = _sy()
    M = _symm(x)
    if dim is None:
        dim = 2 if M.shape[0] == 1 else 1
    d = int(_f(dim))
    if d == 1:
        return _mk(sp.ImmutableMatrix(1, M.shape[1], [sum(M[:, j]) for j in range(M.shape[1])]))
    return _mk(sp.ImmutableMatrix(M.shape[0], 1, [sum(M[i, :]) for i in range(M.shape[0])]))

@_sym_only('prod')
def _bs_prod(x, dim=None, *r, nargout=1):
    sp = _sy()
    M = _symm(x)
    if dim is None:
        dim = 2 if M.shape[0] == 1 else 1
    d = int(_f(dim))
    if d == 1:
        return _mk(sp.ImmutableMatrix(1, M.shape[1], [sp.Mul(*M[:, j]) for j in range(M.shape[1])]))
    return _mk(sp.ImmutableMatrix(M.shape[0], 1, [sp.Mul(*M[i, :]) for i in range(M.shape[0])]))

@_sym_only('det')
def _bs_det(x, nargout=1):
    return _mk([[_sy().simplify(_symm(x).det())]])

@_sym_only('inv')
def _bs_inv(x, nargout=1):
    return _mk(_symm(x).inv().applyfunc(_sy().simplify))

@_sym_only('trace')
def _bs_trace(x, nargout=1):
    return _mk([[_symm(x).trace()]])

@_sym_only('transpose')
def _bs_transpose(x, nargout=1):
    return _mk(_symm(x).T)

@_sym_only('rank')
def _bs_rank(x, nargout=1):
    return float(_symm(x).rank())

@_sym_only('eig')
def _bs_eig(x, nargout=1):
    sp = _sy()
    M = sp.Matrix(_symm(x))
    if nargout >= 2:
        vecs = M.eigenvects()
        vals, cols = [], []
        for val, mult, vs in vecs:
            for v in vs:
                vals.append(val); cols.append(v)
        V = sp.Matrix.hstack(*cols) if cols else sp.zeros(M.shape[0], 0)
        return _mk(V), _mk(sp.diag(*vals))
    ev = M.eigenvals()
    out = []
    for val, mult in ev.items():
        out.extend([val] * mult)
    return _mk(sp.ImmutableMatrix(len(out), 1, out))

# ------------------------------------------------------------- calculus
@_sym_only('diff')
def _bs_diff(f, *a, nargout=1):
    sp = _sy()
    M = _symm(f)
    var, n = None, 1
    for v in a:
        if type(v) is MSym:
            var = _var_of(v)
        else:
            n = int(_f(v))
    if var is None:
        if type(f) is MSym and f.args:
            var = f.args[0]
        else:
            var = _default_var(M)
    if var is None:
        return _mk(sp.zeros(*M.shape))
    return _mk(M.applyfunc(lambda e: sp.diff(e, var, n)), f.args if type(f) is MSym else None)

@_sym_only('int')
def _bs_int(f, *a, nargout=1):
    sp = _sy()
    M = _symm(f)
    rest = list(a)
    while rest and type(rest[-1]) is str:
        rest.pop()
    var = None
    if rest and type(rest[0]) is MSym and _symm(rest[0]).shape == (1, 1) and _symm(rest[0])[0, 0].is_Symbol and (len(rest) in (1, 3)):
        var = _var_of(rest.pop(0))
    if var is None:
        var = _default_var(M) or sp.Symbol('x')
    if len(rest) == 2:
        lo, hi = _se(rest[0]), _se(rest[1])
        return _mk(M.applyfunc(lambda e: sp.simplify(sp.integrate(e, (var, lo, hi)))))
    return _mk(M.applyfunc(lambda e: sp.integrate(e, var)))

@_sym_only('jacobian')
def _bs_jacobian(f, v=None, nargout=1):
    sp = _sy()
    M = _symm(f)
    vs = _syms_obj(v) if v is not None else _symvar_list(M)
    F = sp.Matrix(list(M))
    return _mk(F.jacobian(vs))

@_sym_only('hessian')
def _bs_hessian(f, v=None, nargout=1):
    sp = _sy()
    e = _se(f)
    vs = _syms_obj(v) if v is not None else _symvar_list(_symm(f))
    return _mk(sp.hessian(e, vs))

@_sym_only('gradient')
def _bs_gradient(f, v=None, *r, nargout=1):
    sp = _sy()
    e = _se(f)
    vs = _syms_obj(v) if v is not None else _symvar_list(_symm(f))
    return _mk(sp.ImmutableMatrix(len(vs), 1, [sp.diff(e, s) for s in vs]))

@_sym_only('taylor')
def _bs_taylor(f, *a, nargout=1):
    sp = _sy()
    e = _se(f)
    pos, opts = [], {}
    i = 0
    while i < len(a):
        if type(a[i]) is str:
            opts[_s(a[i]).lower()] = a[i + 1]; i += 2
        else:
            pos.append(a[i]); i += 1
    var = _var_of(pos[0]) if pos and type(pos[0]) is MSym and _symm(pos[0])[0, 0].is_Symbol else (_default_var(_symm(f)) or sp.Symbol('x'))
    if pos and type(pos[0]) is MSym and _symm(pos[0])[0, 0].is_Symbol:
        pos = pos[1:]
    a0 = _se(pos[0]) if pos else (_se(opts['expansionpoint']) if 'expansionpoint' in opts else 0)
    order = int(_f(opts['order'])) if 'order' in opts else 6
    return _mk([[sp.series(e, var, a0, order).removeO()]])

@_sym_only('limit')
def _bs_limit(f, *a, nargout=1):
    sp = _sy()
    e = _se(f)
    a = list(a)
    direction = '+-'
    if a and type(a[-1]) is str:
        d = _s(a.pop()).lower()
        direction = '-' if d == 'left' else '+'
    if len(a) == 2:
        var, a0 = _var_of(a[0]), _se(a[1])
    elif len(a) == 1:
        var, a0 = (_default_var(_symm(f)) or sp.Symbol('x')), _se(a[0])
    else:
        var, a0 = (_default_var(_symm(f)) or sp.Symbol('x')), 0
    try:
        return _mk([[sp.limit(e, var, a0, dir=direction)]])
    except ValueError:
        return _mk([[sp.nan]])

@_sym_only('symsum')
def _bs_symsum(f, k=None, a=None, b=None, nargout=1):
    sp = _sy()
    e = _se(f)
    var = _var_of(k) if k is not None else (_default_var(_symm(f)) or sp.Symbol('k'))
    if a is None:
        return _mk([[sp.summation(e, (var, 0, var - 1))]])
    return _mk([[sp.simplify(sp.summation(e, (var, _se(a), _se(b))))]])

# ------------------------------------------------------------- simplification and manipulation
for _nm, _fnm in [('simplify', 'simplify'), ('expand', 'expand'), ('factor', 'factor'), ('simplifyFraction', 'cancel'), ('combine', 'powsimp')]:
    def _mkf(fnm):
        return lambda x, *a, nargout=1: _apply(x, lambda e: getattr(_sy(), fnm)(e))
    _sym_dispatch(_nm, _mkf(_fnm))

@_sym_only('collect')
def _bs_collect(x, v=None, nargout=1):
    sp = _sy()
    vs = _syms_obj(v) if v is not None else [_default_var(_symm(x))]
    return _apply(x, lambda e: sp.collect(sp.expand(e), vs))

@_sym_only('numden')
def _bs_numden(x, nargout=1):
    sp = _sy()
    M = _symm(x)
    parts = [sp.fraction(sp.together(e)) for e in M]
    N = _mk(sp.ImmutableMatrix(M.shape[0], M.shape[1], [p[0] for p in parts]))
    D = _mk(sp.ImmutableMatrix(M.shape[0], M.shape[1], [p[1] for p in parts]))
    return (N, D) if nargout >= 2 else N

@_sym_only('subs')
def _bs_subs(f, *a, nargout=1):
    sp = _sy()
    M = _symm(f)
    if len(a) == 0:
        return f
    if len(a) == 1:
        old = [_default_var(M)] if _default_var(M) is not None else []
        new = a[0]
    else:
        old, new = a[0], a[1]
        old = _syms_obj(old)
    if type(new) is MCell:
        newv = [_se(v) for v in new.a.ravel(order='F')]
    else:
        nm = _symm(new)
        newv = list(nm.T)
        if len(old) == 1 and len(newv) > 1 and M.shape == (1, 1):
            e = M[0, 0]
            return _mk(nm.applyfunc(lambda v: e.subs(old[0], v)))
    if len(old) != len(newv):
        raise MError('Inconsistency between sizes of second and third arguments.')
    mapping = dict(zip(old, newv))
    out = M.applyfunc(lambda e: e.subs(mapping, simultaneous=True))
    return _mk(out)

@_sym_only('symvar')
def _bs_symvar(f, n=None, nargout=1):
    sp = _sy()
    vs = _symvar_list(_symm(f))
    if n is not None:
        M = _symm(f)
        k = int(_f(n))
        def key(s):
            c = str(s)[0].lower()
            return (abs(ord(c) - ord('x')), ord(c) < ord('x'), str(s))
        vs = sorted(vs, key=key)[:k]
    return _mk(sp.ImmutableMatrix(1, len(vs), vs)) if vs else _mk(sp.zeros(1, 0))

@_sym_only('coeffs')
def _bs_coeffs(p, *a, nargout=1):
    sp = _sy()
    e = sp.expand(_se(p))
    allflag = any(type(v) is str and _s(v).lower() == 'all' for v in a)
    vs = [v for v in a if type(v) is not str]
    gens = _syms_obj(vs[0]) if vs else _symvar_list(_symm(p))
    if not gens:
        return _mk([[e]])
    P = sp.Poly(e, *gens)
    if allflag and len(gens) == 1:
        var = gens[0]
        cs = P.all_coeffs()
        terms = [var ** k for k in range(P.degree(), -1, -1)]
    else:
        pairs = sorted(P.terms(), key=lambda t: (sum(t[0]), t[0]))
        if allflag:
            pairs = pairs[::-1]
        cs = [c for _, c in pairs]
        terms = [sp.Mul(*[g ** k for g, k in zip(gens, m)]) for m, _ in pairs]
    C = _mk(sp.ImmutableMatrix(1, len(cs), cs))
    return (C, _mk(sp.ImmutableMatrix(1, len(terms), terms))) if nargout >= 2 else C

@bi('sym2poly')
def _b_sym2poly(p, nargout=1):
    sp = _sy()
    e = sp.expand(_se(p))
    var = _default_var(_symm(p))
    if var is None:
        return float(e)
    return np.array([[float(c) for c in sp.Poly(e, var).all_coeffs()]])

@bi('poly2sym')
def _b_poly2sym(c, x=None, nargout=1):
    sp = _sy()
    var = _var_of(x) if x is not None else sp.Symbol('x')
    cs = list(_symm(c))
    n = len(cs)
    return _mk([[sp.Add(*[cs[k] * var ** (n - 1 - k) for k in range(n)])]])

@_sym_only('lhs')
def _bs_lhs(e, nargout=1):
    return _apply(e, lambda r: r.lhs if hasattr(r, 'lhs') else r)

@_sym_only('rhs')
def _bs_rhs(e, nargout=1):
    return _apply(e, lambda r: r.rhs if hasattr(r, 'rhs') else _sy().Integer(0))

@_sym_only('isAlways')
def _bs_isalways(c, *a, nargout=1):
    sp = _sy()
    out = []
    for e in _symm(c):
        if isinstance(e, sp.core.relational.Relational):
            d = sp.simplify(e.lhs - e.rhs)
            r = e.func(d, 0)
            out.append(bool(r == sp.true) or (isinstance(e, sp.Eq) and d == 0))
        else:
            out.append(bool(e == sp.true) or (e.is_number and e != 0))
    M = _symm(c)
    a_ = np.array(out, dtype=bool).reshape(M.shape)
    return _r(a_)

@_sym_only('vpa')
def _bs_vpa(x, d=None, nargout=1):
    sp = _sy()
    n = int(_f(d)) if d is not None else 32
    return _apply(x, lambda e: sp.N(e, n))
_BI['digits'] = lambda *a, nargout=1: 32.0

@_sym_only('latex')
def _bs_latex(x, nargout=1):
    sp = _sy()
    M = _symm(x)
    return sp.latex(M[0, 0] if M.shape == (1, 1) else sp.Matrix(M))

@_sym_only('pretty')
def _bs_pretty(x, nargout=1):
    sp = _sy()
    M = _symm(x)
    s = sp.pretty(M[0, 0] if M.shape == (1, 1) else sp.Matrix(M), use_unicode=False)
    _out('  ' + s.replace('\n', '\n  ') + '\n\n')
    return None

# ------------------------------------------------------------- solving
def _eqs_list(eqs):
    sp = _sy()
    out = []
    if type(eqs) is MCell:
        for v in eqs.a.ravel(order='F'):
            out.extend(_eqs_list(v))
        return out
    for e in _symm(eqs):
        if isinstance(e, sp.Eq):
            out.append(e.lhs - e.rhs)
        elif isinstance(e, sp.core.relational.Relational):
            out.append(e)
        else:
            out.append(e)
    return out

@_sym_only('solve')
def _bs_solve(eqs, *a, nargout=1):
    sp = _sy()
    vars_ = []
    real = False
    i = 0
    a = list(a)
    while i < len(a):
        v = a[i]
        if type(v) is str and i + 1 < len(a):
            if _s(v).lower() == 'real':
                real = _t(a[i + 1])
            i += 2; continue
        vars_.extend(_syms_obj(v)); i += 1
    ex = _eqs_list(eqs)
    if not vars_:
        M = sp.Matrix(ex)
        vars_ = _symvar_list(M)
        if len(ex) == 1 and vars_:
            vars_ = [_default_var(M)] if len(vars_) > 1 and nargout <= 1 else vars_
            if len(ex) < len(vars_):
                vars_ = vars_[:len(ex)]
    try:
        sols = sp.solve(ex, vars_, dict=True)
    except NotImplementedError:
        sols = []
    if real:
        sols = [s for s in sols if all(sp.im(v) == 0 for v in s.values())]
    if not sols:
        _warn('Unable to find explicit solution. For options, see help.')
    def col(var):
        vals = [s.get(var, var) for s in sols]
        return _mk(sp.ImmutableMatrix(len(vals), 1, vals)) if vals else _mk(sp.zeros(0, 1))
    if len(vars_) == 1:
        return col(vars_[0])
    if nargout >= 2:
        return tuple(col(v) for v in vars_[:nargout])
    return MStruct({str(v): col(v) for v in vars_})

@_sym_only('vpasolve')
def _bs_vpasolve(eqs, *a, nargout=1):
    sp = _sy()
    ex = _eqs_list(eqs)
    vars_ = _syms_obj(a[0]) if a else _symvar_list(sp.Matrix(ex))
    if len(ex) == 1 and len(vars_) == 1 and len(a) < 2:
        e0 = ex[0].lhs - ex[0].rhs if isinstance(ex[0], sp.core.relational.Relational) else ex[0]
        try:
            P = sp.Poly(e0, vars_[0])
            if P.degree() >= 1 and not (P.free_symbols - {vars_[0]}):
                rts = sp.Poly(P.as_expr(), vars_[0]).nroots(n=32)
                return _mk(sp.ImmutableMatrix(len(rts), 1, list(rts)))
        except sp.PolynomialError:
            pass
    x0 = list(_symm(a[1])) if len(a) > 1 else [sp.Rational(1, 2)] * len(vars_)
    if len(x0) == 1 and len(vars_) > 1:
        x0 = x0 * len(vars_)
    try:
        r = sp.nsolve(ex if len(ex) > 1 else ex[0], vars_ if len(vars_) > 1 else vars_[0], x0 if len(x0) > 1 else x0[0], prec=32)
    except Exception:
        _warn('Unable to find a solution numerically. Try another starting point.')
        return _mk(sp.zeros(0, 1))
    vals = list(r) if hasattr(r, '__len__') else [r]
    if len(vars_) == 1:
        return _mk([[vals[0]]])
    if nargout >= 2:
        return tuple(_mk([[v]]) for v in vals[:nargout])
    return MStruct({str(v): _mk([[val]]) for v, val in zip(vars_, vals)})

@_sym_only('dsolve')
def _bs_dsolve(eqs, *conds, nargout=1):
    sp = _sy()
    eql = []
    for e in (list(_symm(eqs)) if type(eqs) is not MCell else [x for c in eqs.a.ravel(order='F') for x in _symm(c)]):
        eql.append(e if isinstance(e, sp.Eq) else sp.Eq(e, 0))
    ics = {}
    for c in conds:
        for e in (list(_symm(c)) if type(c) is not MCell else [x for cc in c.a.ravel(order='F') for x in _symm(cc)]):
            if isinstance(e, sp.Eq):
                ics[e.lhs] = e.rhs
    funcs = []
    for e in eql:
        for f in e.atoms(sp.core.function.AppliedUndef):
            if f not in funcs:
                funcs.append(f)
    funcs = [f for f in funcs if not any(a.is_number for a in f.args)]
    try:
        sol = sp.dsolve(eql[0] if len(eql) == 1 else eql, funcs[0] if len(funcs) == 1 else funcs, ics=ics or None)
    except Exception as ex:
        _warn('Unable to find symbolic solution. (%s)' % ex)
        return _mk(sp.zeros(0, 0))
    sols = sol if isinstance(sol, list) else [sol]
    sols = [s for s in sols if isinstance(s, sp.Eq)]
    if len(funcs) == 1:
        vals = [s.rhs for s in sols]
        return _mk(sp.ImmutableMatrix(len(vals), 1, vals))
    byf = {s.lhs.func.__name__: _mk([[s.rhs]]) for s in sols}
    if nargout >= 2:
        return tuple(byf.get(f.func.__name__) for f in funcs[:nargout])
    return MStruct(byf)

# ------------------------------------------------------------- numeric bridge
def _mstr(e):
    s = _symstr(e)
    s = re.sub(r'(?<![.])\^', '.^', s)
    s = re.sub(r'(?<![.])\*', '.*', s)
    s = re.sub(r'(?<![.])/', './', s)
    return s

@_sym_only('matlabFunction')
def _bs_matlabFunction(f, *a, nargout=1):
    sp = _sy()
    M = _symm(f)
    groups = None
    i = 0
    a = list(a)
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() == 'vars':
            v = a[i + 1]
            if type(v) is MCell:
                groups = [_syms_obj(g) for g in v.a.ravel(order='F')]
            else:
                groups = [[s] for s in _syms_obj(v)]
            i += 2
        elif type(a[i]) is str:
            i += 2
        else:
            i += 1
    if groups is None:
        if type(f) is MSym and f.args:
            groups = [[s] for s in f.args]
        else:
            groups = [[s] for s in _symvar_list(M)]
    flat = [s for g in groups for s in g]
    scalar = M.shape == (1, 1)
    target = M[0, 0] if scalar else sp.Matrix(M)
    lam = sp.lambdify(flat, target, modules=[{'heaviside': lambda x: np.heaviside(x, 0.5), 'sqrt': np.emath.sqrt, 'log': np.emath.log, 'arcsin': np.emath.arcsin, 'arccos': np.emath.arccos, 'power': np.emath.power}, 'numpy'])
    shape = M.shape
    def fn(*args, nargout=1):
        if len(args) != len(groups):
            raise MError('Too many input arguments.' if len(args) > len(groups) else 'Not enough input arguments.')
        vals = []
        for g, v in zip(groups, args):
            arr = _n(v)
            if len(g) == 1:
                vals.append(arr if type(arr) is np.ndarray and arr.size != 1 else (float(np.asarray(arr).reshape(-1)[0]) if np.isrealobj(arr) else complex(np.asarray(arr).reshape(-1)[0])))
            else:
                fl = np.asarray(arr, dtype=float).ravel(order='F')
                if fl.size != len(g):
                    raise MError('Input %d must have %d elements.' % (len(vals) + 1, len(g)))
                vals.extend(float(x) for x in fl)
        with np.errstate(all='ignore'):
            r = lam(*vals)
        if scalar:
            r = np.asarray(r)
            if r.ndim == 0:
                x = r.item()
                return float(x) if not isinstance(x, complex) else (complex(x) if x.imag else float(x.real))
            return _r(r.astype(float) if not np.iscomplexobj(r) else r)
        r = np.array(r, dtype=complex if np.iscomplexobj(np.asarray(r, dtype=object).astype(complex)) and np.any(np.asarray(r, dtype=complex).imag) else float)
        return _r(r.reshape(shape))
    names = []
    for g in groups:
        names.append(str(g[0]) if len(g) == 1 else 'in%d' % (len(names) + 1))
    if scalar:
        body = _mstr(M[0, 0])
    else:
        body = '[' + ';'.join(','.join(_mstr(M[r_, c_]) for c_ in range(shape[1])) for r_ in range(shape[0])) + ']'
    src = '@(%s)%s' % (','.join(names), body)
    return MFunc(fn, src, len(groups))


_init_ns()
_NS['MSym'] = MSym
_NS['_syms'] = _syms


# =====================================================================================
# STATISTICS AND ECONOMETRICS (subset of the Statistics and Machine Learning / Econometrics toolboxes)
# =====================================================================================
def _st():
    return _sp_stats()

def _vec_or_cols(x):
    """data as 2-D float array with observations in rows (row vectors become columns)"""
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 0:
        X = X.reshape(1, 1)
    row = X.ndim == 2 and X.shape[0] == 1
    if row:
        X = X.T
    return X, row

def _colstat(x, f, dim=None):
    X = np.asarray(_n(x), dtype=float)
    if X.ndim < 2:
        X = X.reshape(1, -1)
    ax = (0 if X.shape[0] != 1 else 1) if dim is None else int(_f(dim)) - 1
    r = np.apply_along_axis(f, ax, X)
    r = np.expand_dims(r, ax)
    return _r(r)

# ---- discrete and extra continuous distributions
def _dist2(name, fn):
    @bi(name)
    def _b(x, *p, nargout=1):
        with np.errstate(all='ignore'):
            return _r(np.asarray(fn(np.asarray(_n(x), dtype=float), *[np.asarray(_n(v), dtype=float) for v in p]), dtype=float))
    return _b
_dist2('fpdf', lambda x, a, b: _st().f.pdf(x, a, b))
_dist2('poisspdf', lambda x, l: np.where(np.floor(x) == x, _st().poisson.pmf(x, l), 0.0))
_dist2('poisscdf', lambda x, l: _st().poisson.cdf(np.floor(x), l))
_dist2('poissinv', lambda p, l: _st().poisson.ppf(p, l))
_dist2('binopdf', lambda x, n, p: np.where(np.floor(x) == x, _st().binom.pmf(x, n, p), 0.0))
_dist2('binocdf', lambda x, n, p: _st().binom.cdf(np.floor(x), n, p))
_dist2('binoinv', lambda y, n, p: _st().binom.ppf(y, n, p))
_dist2('geopdf', lambda x, p: _st().geom.pmf(x + 1, p))
_dist2('nbinpdf', lambda x, r, p: _st().nbinom.pmf(x, r, p))
_dist2('evpdf', lambda x, mu=0.0, s=1.0: _st().gumbel_l.pdf(x, mu, s))
_dist2('wblpdf', lambda x, a=1.0, b=1.0: _st().weibull_min.pdf(x, b, scale=a))
_dist2('wblcdf', lambda x, a=1.0, b=1.0: _st().weibull_min.cdf(x, b, scale=a))
if 'logncdf' not in _BI:
    _dist2('logncdf', lambda x, mu=0.0, s=1.0: _st().lognorm.cdf(x, s, scale=np.exp(mu)))
if 'logninv' not in _BI:
    _dist2('logninv', lambda p, mu=0.0, s=1.0: _st().lognorm.ppf(p, s, scale=np.exp(mu)))
if 'gamcdf' not in _BI:
    _dist2('gamcdf', lambda x, a, b=1.0: _st().gamma.cdf(x, a, scale=b))
if 'gaminv' not in _BI:
    _dist2('gaminv', lambda p, a, b=1.0: _st().gamma.ppf(p, a, scale=b))
if 'betacdf' not in _BI:
    _dist2('betacdf', lambda x, a, b: _st().beta.cdf(x, a, b))
if 'betainv' not in _BI:
    _dist2('betainv', lambda p, a, b: _st().beta.ppf(p, a, b))
if 'expcdf' not in _BI:
    _dist2('expcdf', lambda x, mu=1.0: _st().expon.cdf(x, scale=mu))
if 'expinv' not in _BI:
    _dist2('expinv', lambda p, mu=1.0: _st().expon.ppf(p, scale=mu))
if 'finv' not in _BI:
    _dist2('finv', lambda p, a, b: _st().f.ppf(p, a, b))

# ---- random numbers (same generator as rand/randn)
def _rnd(name, draw, nparams):
    @bi(name)
    def _b(*a, nargout=1):
        ps = [np.asarray(_n(v), dtype=float) for v in a[:nparams]]
        if len(a) > nparams:
            shp, _ = _sizeargs(a[nparams:])
        else:
            shp = np.broadcast(*ps).shape if ps else (1, 1)
            if len(shp) < 2:
                shp = (1, 1) if not shp else (1,) + tuple(shp)
        n = int(np.prod(shp))
        bp = [np.broadcast_to(p, shp).ravel(order='F') if p.size > 1 else np.full(n, float(p.reshape(-1)[0])) for p in ps]
        out = draw(_R.rs, n, *bp)
        return _r(np.asarray(out, dtype=float).reshape(shp, order='F'))
    return _b
_rnd('exprnd', lambda rs, n, mu: rs.exponential(mu, n), 1)
_rnd('gamrnd', lambda rs, n, a, b: rs.gamma(a, b, n), 2)
_rnd('betarnd', lambda rs, n, a, b: rs.beta(a, b, n), 2)
_rnd('lognrnd', lambda rs, n, mu, s: rs.lognormal(mu, s, n), 2)
_rnd('binornd', lambda rs, n, N, p: rs.binomial(N.astype(int), p, n), 2)
_rnd('poissrnd', lambda rs, n, l: rs.poisson(l, n), 1)
_rnd('trnd', lambda rs, n, v: rs.standard_t(v, n), 1)
_rnd('chi2rnd', lambda rs, n, v: rs.chisquare(v, n), 1)
_rnd('geornd', lambda rs, n, p: rs.geometric(p, n) - 1, 1)
_rnd('wblrnd', lambda rs, n, a, b: a * rs.weibull(b, n), 2)
_rnd('frnd', lambda rs, n, a, b: rs.f(a, b, n), 2)

@bi('mvnrnd')
def _b_mvnrnd(mu, sigma, n=None, nargout=1):
    M = np.atleast_2d(np.asarray(_n(mu), dtype=float))
    S = np.asarray(_n(sigma), dtype=float)
    if M.shape[0] == 1 and M.shape[1] != S.shape[0] and M.shape[0] == S.shape[0]:
        M = M.T
    d = S.shape[0]
    if M.shape[1] != d:
        M = M.reshape(1, d)
    rows = int(_f(n)) if n is not None else M.shape[0]
    if M.shape[0] == 1:
        M = np.repeat(M, rows, axis=0)
    try:
        L = np.linalg.cholesky(S)
    except np.linalg.LinAlgError:
        w, V = np.linalg.eigh(S)
        if np.min(w) < -1e-10 * max(1.0, np.max(np.abs(w))):
            raise MError('SIGMA must be a positive semi-definite matrix.')
        L = V @ np.diag(np.sqrt(np.clip(w, 0, None)))
    Z = _R.rs.standard_normal((rows, d))
    return _r(M + Z @ L.T)

# ---- probability distribution objects
_DISTS = {
    'normal': (('mu', 0.0), ('sigma', 1.0)), 'lognormal': (('mu', 0.0), ('sigma', 1.0)), 'exponential': (('mu', 1.0),),
    'gamma': (('a', 1.0), ('b', 1.0)), 'beta': (('a', 1.0), ('b', 1.0)), 'uniform': (('Lower', 0.0), ('Upper', 1.0)),
    't': (('nu', 1.0),), 'tlocationscale': (('mu', 0.0), ('sigma', 1.0), ('nu', 5.0)), 'poisson': (('lambda', 1.0),),
    'binomial': (('N', 1.0), ('p', 0.5)), 'weibull': (('A', 1.0), ('B', 1.0)), 'logistic': (('mu', 0.0), ('sigma', 1.0)),
    'extremevalue': (('mu', 0.0), ('sigma', 1.0)), 'chisquare': (('nu', 1.0),),
}
_DNAMES = {'normal': 'Normal', 'lognormal': 'Lognormal', 'exponential': 'Exponential', 'gamma': 'Gamma', 'beta': 'Beta', 'uniform': 'Uniform',
           't': 't', 'tlocationscale': 'tLocationScale', 'poisson': 'Poisson', 'binomial': 'Binomial', 'weibull': 'Weibull',
           'logistic': 'Logistic', 'extremevalue': 'ExtremeValue', 'chisquare': 'ChiSquare'}

def _frozen(kind, p):
    s = _st()
    if kind == 'normal': return s.norm(p['mu'], p['sigma'])
    if kind == 'lognormal': return s.lognorm(p['sigma'], scale=math.exp(p['mu']))
    if kind == 'exponential': return s.expon(scale=p['mu'])
    if kind == 'gamma': return s.gamma(p['a'], scale=p['b'])
    if kind == 'beta': return s.beta(p['a'], p['b'])
    if kind == 'uniform': return s.uniform(p['Lower'], p['Upper'] - p['Lower'])
    if kind == 't': return s.t(p['nu'])
    if kind == 'tlocationscale': return s.t(p['nu'], p['mu'], p['sigma'])
    if kind == 'poisson': return s.poisson(p['lambda'])
    if kind == 'binomial': return s.binom(int(p['N']), p['p'])
    if kind == 'weibull': return s.weibull_min(p['B'], scale=p['A'])
    if kind == 'logistic': return s.logistic(p['mu'], p['sigma'])
    if kind == 'extremevalue': return s.gumbel_l(p['mu'], p['sigma'])
    if kind == 'chisquare': return s.chi2(p['nu'])
    raise MError("Unrecognized distribution name: '%s'." % kind)

def _dkind(name):
    n = _s(name).lower().replace(' ', '')
    alias = {'norm': 'normal', 'logn': 'lognormal', 'exp': 'exponential', 'gam': 'gamma', 'unif': 'uniform', 'poiss': 'poisson',
             'bino': 'binomial', 'wbl': 'weibull', 'ev': 'extremevalue', 'chi2': 'chisquare', 'tls': 'tlocationscale'}
    n = alias.get(n, n)
    if n not in _DISTS:
        raise MError("Unrecognized distribution name: '%s'." % _s(name))
    return n

def _mkdist(kind, params, data=None):
    f = {'DistributionName': _DNAMES[kind]}
    for k, v in params.items():
        f[k] = float(v)
    s = MStruct(f, {'dist': kind, 'frozen': _frozen(kind, params), 'n': None if data is None else int(data)})
    return s

def _isdist(x):
    return type(x) is MStruct and type(x.h) is dict and 'dist' in x.h

@bi('makedist')
def _b_makedist(name='Normal', *a, nargout=1):
    kind = _dkind(name)
    params = dict(_DISTS[kind])
    for i in range(0, len(a) - 1, 2):
        key = _s(a[i])
        match = [k for k in params if k.lower() == key.lower()]
        if not match:
            raise MError("'%s' is not a parameter of the %s distribution." % (key, _DNAMES[kind]))
        params[match[0]] = _f(a[i + 1])
    return _mkdist(kind, params)

@bi('fitdist')
def _b_fitdist(x, name, *a, nargout=1):
    kind = _dkind(name)
    d = np.asarray(_n(x), dtype=float).ravel()
    d = d[~np.isnan(d)]
    s = _st()
    n = d.size
    if kind == 'normal':
        p = {'mu': d.mean(), 'sigma': d.std(ddof=1)}
    elif kind == 'lognormal':
        l = np.log(d); p = {'mu': l.mean(), 'sigma': l.std(ddof=1)}
    elif kind == 'exponential':
        p = {'mu': d.mean()}
    elif kind == 'poisson':
        p = {'lambda': d.mean()}
    elif kind == 'gamma':
        a_, loc, sc = s.gamma.fit(d, floc=0); p = {'a': a_, 'b': sc}
    elif kind == 'beta':
        a_, b_, loc, sc = s.beta.fit(d, floc=0, fscale=1); p = {'a': a_, 'b': b_}
    elif kind == 'weibull':
        c, loc, sc = s.weibull_min.fit(d, floc=0); p = {'A': sc, 'B': c}
    elif kind == 'uniform':
        p = {'Lower': d.min(), 'Upper': d.max()}
    elif kind == 'logistic':
        mu, sg = s.logistic.fit(d); p = {'mu': mu, 'sigma': sg}
    elif kind == 'extremevalue':
        mu, sg = s.gumbel_l.fit(d); p = {'mu': mu, 'sigma': sg}
    elif kind == 'tlocationscale':
        nu, mu, sg = s.t.fit(d); p = {'mu': mu, 'sigma': sg, 'nu': nu}
    else:
        raise MError('fitdist does not support the %s distribution in this simulator.' % _DNAMES[kind])
    return _mkdist(kind, p, n)

def _dist_or_name(fname, args, method):
    if args and _isdist(args[0]):
        fr = args[0].h['frozen']
        return fr, list(args[1:])
    if args and type(args[0]) is str:
        kind = _dkind(args[0])
        x = args[1]
        ps = dict(_DISTS[kind])
        for k, v in zip(list(ps.keys()), args[2:]):
            ps[k] = _f(v)
        return _frozen(kind, ps), [x]
    raise MError('%s: first argument must be a probability distribution object or a distribution name.' % fname)

def _dmeth(name, method):
    @bi(name)
    def _b(*a, nargout=1):
        fr, rest = _dist_or_name(name, a, method)
        x = np.asarray(_n(rest[0]), dtype=float)
        disc = hasattr(fr.dist, 'pmf')
        m = 'pmf' if (method == 'pdf' and disc) else method
        with np.errstate(all='ignore'):
            r = getattr(fr, m)(x)
        return _r(np.asarray(r, dtype=float))
    return _b
_dmeth('pdf', 'pdf')
_dmeth('cdf', 'cdf')
_dmeth('icdf', 'ppf')

@bi('random')
def _b_random(*a, nargout=1):
    if a and type(a[0]) is str:
        kind = _dkind(a[0])
        ps = dict(_DISTS[kind])
        keys = list(ps.keys())
        np_ = len(keys)
        for k, v in zip(keys, a[1:1 + np_]):
            ps[k] = _f(v)
        fr, rest = _frozen(kind, ps), list(a[1 + np_:])
    elif a and _isdist(a[0]):
        fr, rest = a[0].h['frozen'], list(a[1:])
    else:
        raise MError('random: first argument must be a probability distribution object or a distribution name.')
    shp, _ = _sizeargs(rest) if rest else ((1, 1), [])
    n = int(np.prod(shp))
    r = np.asarray(fr.rvs(size=n, random_state=_R.rs), dtype=float).reshape(shp, order='F')
    return _r(r)

for _nm, _meth in (('mean', 'mean'), ('std', 'std'), ('var', 'var'), ('median', 'median')):
    def _wrapd(base, meth):
        def w(x, *a, nargout=1):
            if _isdist(x):
                return float(getattr(x.h['frozen'], meth)())
            return base(x, *a, nargout=nargout)
        return w
    _BI[_nm] = _wrapd(_BI[_nm], _meth)

@bi('paramci')
def _b_paramci(pd, nargout=1):
    raise MError('paramci is not available in this simulator.')

# ---- descriptive statistics
@bi('skewness')
def _b_skewness(x, flag=1.0, dim=None, nargout=1):
    bias = _f(flag) == 1
    return _colstat(x, lambda c: _st().skew(c[~np.isnan(c)], bias=bias), dim)

@bi('kurtosis')
def _b_kurtosis(x, flag=1.0, dim=None, nargout=1):
    bias = _f(flag) == 1
    return _colstat(x, lambda c: _st().kurtosis(c[~np.isnan(c)], fisher=False, bias=bias), dim)

@bi('zscore')
def _b_zscore(x, flag=0.0, dim=None, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    ax = (0 if X.shape[0] != 1 else 1) if dim is None else int(_f(dim)) - 1
    mu = X.mean(axis=ax, keepdims=True)
    sd = X.std(axis=ax, ddof=0 if _f(flag) == 1 else 1, keepdims=True)
    Z = (X - mu) / np.where(sd == 0, 1.0, sd)
    if nargout >= 3: return _r(Z), _r(mu), _r(sd)
    if nargout == 2: return _r(Z), _r(mu)
    return _r(Z)

@bi('normalize')
def _b_normalize(x, *a, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    ax = 0 if X.shape[0] != 1 else 1
    method = _s(a[0]).lower() if a and type(a[0]) is str else 'zscore'
    if method == 'range':
        lo, hi = X.min(axis=ax, keepdims=True), X.max(axis=ax, keepdims=True)
        return _r((X - lo) / np.where(hi > lo, hi - lo, 1.0))
    if method == 'center':
        return _r(X - X.mean(axis=ax, keepdims=True))
    if method == 'norm':
        return _r(X / np.linalg.norm(X, axis=ax, keepdims=True))
    if method == 'scale':
        return _r(X / X.std(axis=ax, ddof=1, keepdims=True))
    if method == 'zscore':
        return _b_zscore(x)
    raise MError("normalize: method '%s' is not supported in this simulator (use zscore, range, center, scale or norm)." % method)

@bi('iqr')
def _b_iqr(x, dim=None, nargout=1):
    return _minus(_BI['prctile'](x, np.array([[75.0]]), dim), _BI['prctile'](x, np.array([[25.0]]), dim))

@bi('mad')
def _b_mad(x, flag=0.0, dim=None, nargout=1):
    if _f(flag) == 1:
        return _colstat(x, lambda c: np.median(np.abs(c - np.median(c))), dim)
    return _colstat(x, lambda c: np.mean(np.abs(c - np.mean(c))), dim)

@bi('range')
def _b_range(x, dim=None, nargout=1):
    return _colstat(x, lambda c: np.max(c) - np.min(c), dim)

def _movwin(k):
    k = _flat(k)
    if k.size == 2:
        return int(k[0]), int(k[1])
    k = int(k[0])
    return (k // 2, k // 2) if k % 2 == 1 else (k // 2, k // 2 - 1)

def _movfun(name, f):
    @bi(name)
    def _b(x, k, *a, nargout=1):
        X = np.asarray(_n(x), dtype=float)
        if X.ndim < 2:
            X = X.reshape(1, -1)
        dim = None
        ends = 'shrink'
        i = 0
        a = list(a)
        while i < len(a):
            if type(a[i]) is str:
                key = _s(a[i]).lower()
                if key == 'endpoints':
                    ends = a[i + 1] if type(a[i + 1]) is not str else _s(a[i + 1]).lower()
                elif key in ('omitnan', 'includenan', 'samplepoints'):
                    if key == 'samplepoints':
                        raise MError("%s: 'SamplePoints' is not supported in this simulator." % name)
                    i += 1; continue
                i += 2; continue
            dim = int(_f(a[i])); i += 1
        ax = (0 if X.shape[0] != 1 else 1) if dim is None else dim - 1
        Y = np.moveaxis(X, ax, 0)
        b, fw = _movwin(k)
        n = Y.shape[0]
        out = np.empty_like(Y)
        for j in range(n):
            lo, hi = max(0, j - b), min(n, j + fw + 1)
            if type(ends) is str and ends == 'fill':
                ends = np.nan
            if type(ends) is not str and (j - b < 0 or j + fw + 1 > n):
                out[j] = float(_f(ends)); continue
            out[j] = f(Y[lo:hi], axis=0)
        if ends == 'discard':
            out = out[b:n - fw] if n - fw > b else out[:0]
        elif type(ends) is str and ends not in ('shrink', 'discard'):
            raise MError("%s: Endpoints '%s' is not supported in this simulator." % (name, ends))
        return _r(np.moveaxis(out, 0, ax))
    return _b
_movfun('movmean', np.mean)
_movfun('movsum', np.sum)
_movfun('movmedian', np.median)
_movfun('movmax', np.max)
_movfun('movmin', np.min)
_movfun('movstd', lambda a, axis: np.std(a, axis=axis, ddof=1) if a.shape[0] > 1 else np.zeros(a.shape[1:]))

@bi('detrend')
def _b_detrend(x, deg=1.0, *a, nargout=1):
    X, row = _vec_or_cols(x)
    d = int(_f(deg)) if type(deg) is not str else (0 if _s(deg) == 'constant' else 1)
    n = X.shape[0]
    t = np.arange(n, dtype=float)
    t = (t - t.mean()) / (t.std() if n > 1 else 1.0)
    V = np.vander(t, d + 1)
    coef, *_ = np.linalg.lstsq(V, X, rcond=None)
    out = X - V @ coef
    return _r(out.T if row else out)

@bi('autocorr')
def _b_autocorr(y, *a, nargout=1):
    yv = np.asarray(_n(y), dtype=float).ravel()
    L = int(_f(a[0])) if a and type(a[0]) is not str else min(20, yv.size - 1)
    i = 0
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() == 'numlags':
            L = int(_f(a[i + 1]))
        i += 1
    yc = yv - yv.mean()
    c0 = np.dot(yc, yc) / yv.size
    acf = np.array([np.dot(yc[:yv.size - k], yc[k:]) / yv.size / c0 for k in range(L + 1)])
    lags = np.arange(L + 1, dtype=float)
    bounds = np.array([[2 / math.sqrt(yv.size)], [-2 / math.sqrt(yv.size)]])
    if nargout == 0:
        _BI['stem'](lags.reshape(1, -1), acf.reshape(1, -1), nargout=0)
        _BI['title']('Sample Autocorrelation Function', nargout=0)
        return None
    if nargout >= 3:
        return _r(acf.reshape(-1, 1)), _r(lags.reshape(-1, 1)), _r(bounds)
    if nargout == 2:
        return _r(acf.reshape(-1, 1)), _r(lags.reshape(-1, 1))
    return _r(acf.reshape(-1, 1))

@bi('parcorr')
def _b_parcorr(y, L=None, nargout=1):
    yv = np.asarray(_n(y), dtype=float).ravel()
    L = int(_f(L)) if L is not None else min(20, yv.size - 1)
    pac = [1.0]
    yc = yv - yv.mean()
    for k in range(1, L + 1):
        Y = yc[k:]
        X = np.column_stack([np.ones(Y.size)] + [yc[k - j:yv.size - j] for j in range(1, k + 1)])
        b, *_ = np.linalg.lstsq(X, Y, rcond=None)
        pac.append(b[-1])
    return _r(np.array(pac).reshape(-1, 1))

@bi('hpfilter')
def _b_hpfilter(y, lam=1600.0, *a, nargout=1):
    if type(lam) is str:
        lam = 1600.0
    Y, row = _vec_or_cols(y)
    n = Y.shape[0]
    l = _f(lam)
    try:
        from scipy import sparse as _ssp
        from scipy.sparse.linalg import spsolve
        D = _ssp.diags([np.ones(n - 2), -2 * np.ones(n - 2), np.ones(n - 2)], [0, 1, 2], shape=(n - 2, n))
        A = (_ssp.identity(n) + l * (D.T @ D)).tocsc()
        T = np.column_stack([spsolve(A, Y[:, j]) for j in range(Y.shape[1])])
    except ImportError:
        D = np.diff(np.eye(n), 2, axis=0)
        T = np.linalg.solve(np.eye(n) + l * D.T @ D, Y)
    C = Y - T
    if row:
        T, C = T.T, C.T
    return (_r(T), _r(C)) if nargout >= 2 else _r(T)

@bi('tabulate')
def _b_tabulate(x, nargout=1):
    v = np.asarray(_n(x), dtype=float).ravel()
    vals, counts = np.unique(v[~np.isnan(v)], return_counts=True)
    pct = 100.0 * counts / counts.sum()
    if nargout >= 1:
        return _r(np.column_stack([vals, counts, pct]))
    lines = ['  Value    Count   Percent']
    for a_, c, p in zip(vals, counts, pct):
        lines.append('%7g %8d %8.2f%%' % (a_, c, p))
    _out('\n'.join(lines) + '\n')
    return None

@bi('ksdensity')
def _b_ksdensity(x, pts=None, *a, nargout=1):
    d = np.asarray(_n(x), dtype=float).ravel()
    d = d[~np.isnan(d)]
    n = d.size
    opts = {}
    rest = list(a)
    if type(pts) is str:
        rest = [pts] + rest; pts = None
    for i in range(0, len(rest) - 1, 2):
        opts[_s(rest[i]).lower()] = rest[i + 1]
    if _s(opts.get('kernel', 'normal')).lower() != 'normal' or ('support' in opts and not (type(opts['support']) is str and _s(opts['support']).lower() == 'unbounded')):
        raise MError("ksdensity: only the normal kernel with unbounded support is supported in this simulator.")
    sig = np.median(np.abs(d - np.median(d))) / 0.6745
    if sig <= 0:
        sig = max(np.std(d, ddof=1), 1e-12) if n > 1 else 1.0
    bw = _f(opts['bandwidth']) if 'bandwidth' in opts else sig * (4.0 / (3.0 * n)) ** 0.2
    if pts is None:
        xi = np.linspace(d.min() - 3 * bw, d.max() + 3 * bw, 100)
    else:
        xi = np.asarray(_n(pts), dtype=float).ravel()
    z = (xi[:, None] - d[None, :]) / bw
    f = np.exp(-0.5 * z * z).sum(axis=1) / (n * bw * math.sqrt(2 * math.pi))
    func = _s(opts.get('function', 'pdf')).lower()
    if func == 'cdf':
        f = _st().norm.cdf(z).sum(axis=1) / n
    if nargout == 0:
        _BI['plot'](xi.reshape(1, -1), f.reshape(1, -1), nargout=0)
        return None
    shape = (1, -1)
    if nargout >= 3:
        return _r(f.reshape(shape)), _r(xi.reshape(shape)), float(bw)
    if nargout == 2:
        return _r(f.reshape(shape)), _r(xi.reshape(shape))
    return _r(f.reshape(shape))

# ---- regression
def _ols(X, y):
    n, k = X.shape
    Q, R = np.linalg.qr(X)
    if np.linalg.matrix_rank(R) < k:
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        XtXi = np.linalg.pinv(X.T @ X)
    else:
        b = np.linalg.solve(R, Q.T @ y)
        Ri = np.linalg.inv(R)
        XtXi = Ri @ Ri.T
    r = y - X @ b
    return b, r, XtXi

@bi('regress')
def _b_regress(y, X, alpha=0.05, nargout=1):
    Y = np.asarray(_n(y), dtype=float).reshape(-1)
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    ok = ~(np.isnan(Y) | np.isnan(A).any(axis=1))
    Y, A = Y[ok], A[ok]
    n, k = A.shape
    b, r, XtXi = _ols(A, Y)
    if nargout <= 1:
        return _r(b.reshape(-1, 1))
    dfe = n - k
    s2 = r @ r / dfe if dfe > 0 else np.nan
    se = np.sqrt(np.diag(XtXi) * s2)
    tc = _st().t.ppf(1 - _f(alpha) / 2, dfe) if dfe > 0 else np.nan
    bint = np.column_stack([b - tc * se, b + tc * se])
    out = [_r(b.reshape(-1, 1)), _r(bint)]
    if nargout >= 3:
        out.append(_r(r.reshape(-1, 1)))
    if nargout >= 4:
        h = np.einsum('ij,jk,ik->i', A, XtXi, A)
        sdi = np.sqrt(np.maximum((r @ r - r ** 2 / np.maximum(1 - h, 1e-300)) / max(dfe - 1, 1), 0) * (1 - h))
        out.append(_r(np.column_stack([r - tc * sdi, r + tc * sdi])))
    if nargout >= 5:
        sst = ((Y - Y.mean()) ** 2).sum()
        sse = r @ r
        rss = (((A @ b) - Y.mean()) ** 2).sum()
        r2 = 1 - sse / sst
        has_const = np.any(np.all(A == A[0:1, :], axis=0) & np.any(A != 0, axis=0))
        if not has_const:
            _warn('R-square and the F statistic are not well-defined unless X has a column of ones.\nType "help regress" for more information.')
        p_ = k - 1
        F = (rss / p_) / (sse / dfe) if p_ > 0 and dfe > 0 else np.nan
        pv = _st().f.sf(F, p_, dfe) if p_ > 0 and dfe > 0 else np.nan
        out.append(_r(np.array([[r2, F, pv, s2]])))
    return tuple(out[:nargout])

@bi('lscov')
def _b_lscov(A, b, w=None, nargout=1):
    X = np.asarray(_n(A), dtype=float)
    Y = np.asarray(_n(b), dtype=float)
    if Y.ndim == 1:
        Y = Y.reshape(-1, 1)
    if w is not None and type(w) is not str:
        W = np.asarray(_n(w), dtype=float).ravel()
        sw = np.sqrt(W)
        Xw, Yw = X * sw[:, None], Y * sw[:, None]
    else:
        Xw, Yw = X, Y
    coef, *_ = np.linalg.lstsq(Xw, Yw, rcond=None)
    if nargout <= 1:
        return _r(coef)
    n, k = X.shape
    res = Yw - Xw @ coef
    mse = (res ** 2).sum(axis=0) / (n - k)
    XtXi = np.linalg.pinv(Xw.T @ Xw)
    se = np.sqrt(np.outer(np.diag(XtXi), mse))
    out = [_r(coef), _r(se), _r(mse.reshape(1, -1) if mse.size > 1 else mse[0]), _r(XtXi * mse[0])]
    return tuple(out[:nargout])

def _fmtnum(v):
    if not np.isfinite(v):
        return 'NaN' if np.isnan(v) else ('Inf' if v > 0 else '-Inf')
    a = abs(v)
    if a != 0 and (a < 1e-4 or a >= 1e5):
        return '%.5g' % v
    return '%.5g' % v

def _fitlm_disp(name, S):
    h = S.h
    names = h['names']
    est, se, tst, pv = h['est'], h['se'], h['t'], h['p']
    w = max(len(n) for n in names) + 4
    cols = ['Estimate', 'SE', 'tStat', 'pValue']
    def cell(v):
        return _fmtnum(v)
    rows = []
    for i, n_ in enumerate(names):
        rows.append([cell(est[i]), cell(se[i]), cell(tst[i]), cell(pv[i])])
    cw = [max(len(cols[j]), max(len(r[j]) for r in rows)) + 2 for j in range(4)]
    head = ' ' * (w + 4) + ''.join(cols[j].center(cw[j] + 2) for j in range(4))
    under = ' ' * (w + 4) + ''.join(('_' * len(cols[j])).center(cw[j] + 2) for j in range(4))
    body = '\n'.join('    ' + names[i].ljust(w) + ''.join(rows[i][j].rjust(cw[j]) + '  ' for j in range(4)) for i in range(len(names)))
    out = '%s = \n\n%s\n    %s\n\nEstimated Coefficients:\n%s\n%s\n\n%s\n\n' % (name, h['title'], h['formula'], head, under, body)
    out += 'Number of observations: %d, Error degrees of freedom: %d\n' % (h['n'], h['dfe'])
    if h.get('model') == 'glm':
        return out + 'Dispersion: %s\n\n' % _fmtnum(h.get('disp', 1.0))
    out += 'Root Mean Squared Error: %s\n' % _fmtnum(h['rmse'])
    if h['const']:
        out += 'R-squared: %.3g,  Adjusted R-Squared: %.3g\n' % (h['r2'], h['r2a'])
        if np.isfinite(h['F']):
            out += 'F-statistic vs. constant model: %.3g, p-value = %.3g\n' % (h['F'], h['Fp'])
    out += '\n'
    return out

def _mkcell_col(items):
    a = np.empty((len(items), 1), dtype=object)
    for i, v in enumerate(items):
        a[i, 0] = v
    return MCell(a)

def _parse_opts(a):
    o = {}
    for i in range(0, len(a) - 1, 2):
        if type(a[i]) is str:
            o[_s(a[i]).lower()] = a[i + 1]
    return o

@bi('fitlm')
def _b_fitlm(X, y=None, *a, nargout=1):
    if type(y) is str:
        a = (y,) + a; y = None
    if y is None:
        raise MError('fitlm(X, y): tables are not supported in this simulator. Pass the predictors X and the response y as matrices.')
    o = _parse_opts(a)
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1 or A.shape[0] == 1 and A.size == np.asarray(_n(y)).size:
        A = A.reshape(-1, 1)
    Y = np.asarray(_n(y), dtype=float).reshape(-1)
    if A.shape[0] != Y.size:
        raise MError('The number of rows in X must equal the length of y.')
    const = _t(o['intercept']) if 'intercept' in o else True
    vnames = None
    if 'varnames' in o and type(o['varnames']) is MCell:
        vnames = [_s(v) for v in o['varnames'].a.ravel(order='F')]
    pn = vnames[:A.shape[1]] if vnames else ['x%d' % (j + 1) for j in range(A.shape[1])]
    yn = vnames[-1] if vnames and len(vnames) > A.shape[1] else 'y'
    ok = ~(np.isnan(Y) | np.isnan(A).any(axis=1))
    Yo, Ao = Y[ok], A[ok]
    D = np.column_stack([np.ones(Yo.size), Ao]) if const else Ao
    names = (['(Intercept)'] if const else []) + pn
    n, k = D.shape
    b, r, XtXi = _ols(D, Yo)
    dfe = n - k
    sse = float(r @ r)
    mse = sse / dfe if dfe > 0 else np.nan
    se = np.sqrt(np.diag(XtXi) * mse)
    tst = b / se
    pv = 2 * _st().t.sf(np.abs(tst), dfe) if dfe > 0 else np.full(k, np.nan)
    sst = float(((Yo - Yo.mean()) ** 2).sum())
    r2 = 1 - sse / sst if sst > 0 else np.nan
    r2a = 1 - (1 - r2) * (n - 1) / dfe if dfe > 0 else np.nan
    p_ = k - 1 if const else k
    F = ((sst - sse) / p_) / mse if p_ > 0 and dfe > 0 else np.nan
    Fp = float(_st().f.sf(F, p_, dfe)) if np.isfinite(F) else np.nan
    fitted = np.full(Y.size, np.nan); fitted[ok] = D @ b
    resid = np.full(Y.size, np.nan); resid[ok] = r
    coefs = MStruct({'Estimate': _r(b.reshape(-1, 1)), 'SE': _r(se.reshape(-1, 1)), 'tStat': _r(tst.reshape(-1, 1)), 'pValue': _r(np.asarray(pv).reshape(-1, 1)), 'RowNames': _mkcell_col(names)})
    formula = '%s ~ %s' % (yn, ' + '.join((['1'] if const else []) + pn))
    S = MStruct({
        'Coefficients': coefs, 'CoefficientNames': MCell(np.array([names], dtype=object)), 'NumObservations': float(n), 'NumCoefficients': float(k),
        'DFE': float(dfe), 'SSE': sse, 'SST': sst, 'SSR': sst - sse, 'MSE': mse, 'RMSE': math.sqrt(mse) if mse == mse else np.nan,
        'Rsquared': MStruct({'Ordinary': r2, 'Adjusted': r2a}), 'Fitted': _r(fitted.reshape(-1, 1)),
        'Residuals': MStruct({'Raw': _r(resid.reshape(-1, 1))}), 'CoefficientCovariance': _r(XtXi * mse), 'Formula': formula,
        'LogLikelihood': -0.5 * n * (math.log(2 * math.pi * sse / n) + 1),
    }, {'model': 'lm', 'title': 'Linear regression model:', 'formula': formula, 'names': names, 'est': b, 'se': se, 't': tst, 'p': np.asarray(pv),
        'n': n, 'dfe': dfe, 'rmse': math.sqrt(mse) if mse == mse else np.nan, 'r2': r2, 'r2a': r2a, 'F': F, 'Fp': Fp, 'const': const, 'b': b, 'cov': XtXi * mse})
    return S

def _islm(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') in ('lm', 'glm')

_dispstr_st0 = _dispstr
def _dispstr(name, x):
    if _islm(x):
        return _fitlm_disp(name, x)
    if _isdist(x):
        p = ''.join('    %s = %s\n' % (k, _fmtnum(v)) for k, v in x.f.items() if k != 'DistributionName')
        return '%s = \n\n  %sDistribution\n\n  %s distribution\n%s\n' % (name, x.f['DistributionName'], x.f['DistributionName'], p)
    return _dispstr_st0(name, x)

_body_st0 = _body
def _body(x):
    if _islm(x):
        return _fitlm_disp('mdl', x).split('\n', 2)[2]
    return _body_st0(x)

@bi('predict')
def _b_predict(mdl, Xn, *a, nargout=1):
    if not _islm(mdl):
        raise MError('predict: first argument must be a model returned by fitlm or fitglm.')
    A = np.asarray(_n(Xn), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    b = mdl.h['b']
    D = np.column_stack([np.ones(A.shape[0]), A]) if mdl.h['const'] else A
    eta = D @ b
    if mdl.h.get('model') == 'glm':
        eta = mdl.h['inv'](eta)
    return _r(eta.reshape(-1, 1))

@bi('coefCI')
def _b_coefci(mdl, alpha=0.05, nargout=1):
    h = mdl.h
    tc = _st().t.ppf(1 - _f(alpha) / 2, h['dfe']) if (h.get('model') == 'lm' or h.get('tdist')) else _st().norm.ppf(1 - _f(alpha) / 2)
    return _r(np.column_stack([h['est'] - tc * h['se'], h['est'] + tc * h['se']]))

def _glm_core(A, Y, dist, link=None, const=True, pw=None):
    n = Y.size
    pw = np.ones(n) if pw is None else pw
    D = np.column_stack([np.ones(n), A]) if const else A
    dist = dist.lower()
    link = (link or {'normal': 'identity', 'binomial': 'logit', 'poisson': 'log'}[dist]).lower()
    nrm = _st().norm
    if link == 'identity':
        g, ginv, dmu = (lambda m: m), (lambda e: e), (lambda e: np.ones_like(e))
    elif link == 'logit':
        g, ginv, dmu = (lambda m: np.log(m / (1 - m))), (lambda e: 1 / (1 + np.exp(-e))), (lambda e: np.exp(-e) / (1 + np.exp(-e)) ** 2)
    elif link == 'probit':
        g, ginv, dmu = (lambda m: nrm.ppf(m)), (lambda e: nrm.cdf(e)), (lambda e: nrm.pdf(e))
    elif link == 'log':
        g, ginv, dmu = (lambda m: np.log(m)), (lambda e: np.exp(e)), (lambda e: np.exp(e))
    else:
        raise MError("Unsupported link '%s'." % link)
    var = {'normal': lambda m: np.ones_like(m), 'binomial': lambda m: m * (1 - m), 'poisson': lambda m: m}[dist]
    mu = (Y + 0.5) / 2 if dist == 'binomial' else (Y + 0.1 if dist == 'poisson' else Y.copy())
    eta = g(mu)
    b = np.zeros(D.shape[1])
    for it in range(100):
        d = dmu(eta)
        z = eta + (Y - mu) / d
        w = pw * d * d / np.maximum(var(mu), 1e-12)
        sw = np.sqrt(w)
        bn, *_ = np.linalg.lstsq(D * sw[:, None], z * sw, rcond=None)
        conv = np.max(np.abs(bn - b)) < 1e-10 * max(1.0, np.max(np.abs(bn)))
        b = bn
        eta = D @ b
        mu = ginv(eta)
        if dist == 'binomial':
            mu = np.clip(mu, 1e-12, 1 - 1e-12)
        if conv:
            break
    d = dmu(eta)
    w = pw * d * d / np.maximum(var(mu), 1e-12)
    cov = np.linalg.pinv((D * w[:, None]).T @ D)
    disp = 1.0
    dfe = n - D.shape[1]
    if dist == 'normal':
        disp = (pw * (Y - mu) ** 2).sum() / dfe
        cov = cov * disp
        dev = (pw * (Y - mu) ** 2).sum()
    elif dist == 'binomial':
        dev = 2 * np.sum(pw * (np.where(Y > 0, Y * np.log(np.maximum(Y, 1e-300) / mu), 0) + np.where(Y < 1, (1 - Y) * np.log(np.maximum(1 - Y, 1e-300) / (1 - mu)), 0)))
    else:
        dev = 2 * np.sum(pw * (np.where(Y > 0, Y * np.log(np.maximum(Y, 1e-300) / mu), 0) - (Y - mu)))
    se = np.sqrt(np.diag(cov))
    return b, se, cov, dev, dfe, ginv, D, disp

def _glm_data(X, y, dist):
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1 or A.shape[0] == 1 and A.shape[1] == np.asarray(_n(y)).shape[0]:
        A = A.reshape(-1, 1)
    Yr = np.asarray(_n(y), dtype=float)
    if Yr.ndim == 2 and Yr.shape[1] == 2 and _s(dist).lower() == 'binomial':
        Y, pw = Yr[:, 0] / Yr[:, 1], Yr[:, 1].copy()
    else:
        Y, pw = Yr.reshape(-1), None
    ok = ~(np.isnan(Y) | np.isnan(A).any(axis=1) | (np.isnan(pw) if pw is not None else False))
    return A[ok], Y[ok], (pw[ok] if pw is not None else None)

@bi('glmfit')
def _b_glmfit(X, y, dist='normal', *a, nargout=1):
    o = _parse_opts(a)
    A, Y, pw = _glm_data(X, y, dist)
    const = _s(o.get('constant', 'on')).lower() != 'off' if type(o.get('constant', 'on')) is str else True
    b, se, cov, dev, dfe, ginv, D, disp = _glm_core(A, Y, _s(dist), _s(o['link']) if 'link' in o else None, const, pw)
    if nargout <= 1:
        return _r(b.reshape(-1, 1))
    t = b / se
    p = 2 * (_st().norm.sf(np.abs(t)) if _s(dist).lower() != 'normal' else _st().t.sf(np.abs(t), dfe))
    stats = MStruct({'beta': _r(b.reshape(-1, 1)), 'dfe': float(dfe), 'se': _r(se.reshape(-1, 1)), 't': _r(t.reshape(-1, 1)), 'p': _r(p.reshape(-1, 1)), 'covb': _r(cov)})
    return tuple([_r(b.reshape(-1, 1)), float(dev), stats][:nargout])

@bi('glmval')
def _b_glmval(b, X, link, *a, nargout=1):
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    B = np.asarray(_n(b), dtype=float).ravel()
    D = np.column_stack([np.ones(A.shape[0]), A]) if B.size == A.shape[1] + 1 else A
    e = D @ B
    l = _s(link).lower()
    nrm = _st().norm
    r = {'identity': e, 'logit': 1 / (1 + np.exp(-e)), 'probit': nrm.cdf(e), 'log': np.exp(e)}.get(l)
    if r is None:
        raise MError("Unsupported link '%s'." % l)
    return _r(r.reshape(-1, 1))

@bi('fitglm')
def _b_fitglm(X, y, *a, nargout=1):
    o = _parse_opts(a)
    dist = _s(o.get('distribution', 'normal'))
    A, Y, pw = _glm_data(X, y, dist)
    const = _t(o['intercept']) if 'intercept' in o else True
    b, se, cov, dev, dfe, ginv, D, disp = _glm_core(A, Y, dist, _s(o['link']) if 'link' in o else None, const, pw)
    t = b / se
    pv = 2 * _st().norm.sf(np.abs(t)) if dist.lower() != 'normal' else 2 * _st().t.sf(np.abs(t), dfe)
    names = (['(Intercept)'] if const else []) + ['x%d' % (j + 1) for j in range(A.shape[1])]
    formula = 'y ~ %s' % ' + '.join((['1'] if const else []) + names[1 if const else 0:])
    linkname = _s(o['link']) if 'link' in o else {'normal': 'identity', 'binomial': 'logit', 'poisson': 'log'}[dist.lower()]
    coefs = MStruct({'Estimate': _r(b.reshape(-1, 1)), 'SE': _r(se.reshape(-1, 1)), 'tStat': _r(t.reshape(-1, 1)), 'pValue': _r(pv.reshape(-1, 1))})
    return MStruct({'Coefficients': coefs, 'Deviance': float(dev), 'DFE': float(dfe), 'NumObservations': float(Y.size), 'CoefficientCovariance': _r(cov),
                    'Fitted': MStruct({'Response': _r(ginv(D @ b).reshape(-1, 1))})},
                   {'model': 'glm', 'title': 'Generalized linear regression model:\n    %s(mu) = %s\n    Distribution = %s' % (linkname, formula.split('~ ')[1].replace('1 + ', '1 + '), dist.capitalize()),
                    'formula': formula, 'names': names, 'est': b, 'se': se, 't': t, 'p': pv, 'n': Y.size, 'dfe': dfe, 'rmse': np.nan,
                    'r2': np.nan, 'r2a': np.nan, 'F': np.nan, 'Fp': np.nan, 'const': const, 'b': b, 'inv': ginv, 'disp': disp, 'tdist': dist.lower() == 'normal'})

_init_ns()


# =====================================================================================
# DYNARE-MINI: .mod files, steady state, first-order perturbation (Klein/QZ), IRFs, moments
# =====================================================================================
_DYN_FUNCS = ('exp', 'log', 'ln', 'log10', 'sqrt', 'abs', 'sign', 'sin', 'cos', 'tan', 'asin', 'acos', 'atan',
              'normcdf', 'normpdf', 'erf', 'max', 'min', 'pi')

class _DynModel(object):
    pass

def _dyn_strip(src):
    src = re.sub(r'/\*.*?\*/', ' ', src, flags=re.S)
    out = []
    for line in src.split('\n'):
        line = re.sub(r'//.*$', '', line)
        # MATLAB-style comments, but keep '%' inside nothing else (Dynare allows both)
        line = re.sub(r'%.*$', '', line)
        out.append(line)
    return '\n'.join(out)

def _dyn_statements(src):
    """split into (text, line) statements on ';'"""
    stmts = []
    buf, start, line = [], 1, 1
    for ch in src:
        if ch == ';':
            t = ''.join(buf).strip()
            if t:
                stmts.append((t, start))
            buf = []
            start = line
            continue
        if ch == '\n':
            line += 1
            if not ''.join(buf).strip():
                start = line
        buf.append(ch)
    t = ''.join(buf).strip()
    if t:
        stmts.append((t, start))
    return stmts

def _dyn_names(s):
    s = re.sub(r'\$[^$]*\$', ' ', s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    return [w for w in re.split(r'[\s,]+', s) if w]

def _dyn_err(msg, line=None):
    raise MError('Dynare: ' + msg + (' (line %d of the .mod file)' % line if line else ''))

def _dyn_parse(src, fname):
    M = _DynModel()
    M.fname = fname
    M.endo, M.exo, M.params = [], [], []
    M.pvals = {}
    M.eqs = []           # (text, line)
    M.locals = []        # (name, expr text)
    M.linear = False
    M.initval = []       # (name, expr)
    M.ssmodel = None     # list of (lhs, expr)
    M.shocks = []        # statements inside shocks block
    M.histval = []
    M.estparams = []
    M.varobs = []
    M.commands = []      # (name, options text, varlist, line)
    M.blocks = {}        # other blocks: optim_weights, osr_params_bounds
    src = _dyn_strip(src)
    if re.search(r'^\s*@#', src, flags=re.M):
        _dyn_err('macro-processor directives (@#) are not supported in this simulator.')
    block = None
    M._init_done = False
    for text, line in _dyn_statements(src):
        t = text.strip()
        low = t.lower()
        if block is not None:
            if low == 'end':
                block = None
                continue
            if block == 'model':
                t = re.sub(r'^\s*\[[^\]]*\]\s*', '', t)
                if t.startswith('#'):
                    m = re.match(r'^#\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                    if not m:
                        _dyn_err('could not read model-local variable "%s"' % t, line)
                    M.locals.append((m.group(1), m.group(2)))
                else:
                    M.eqs.append((t, line))
            elif block in ('initval', 'endval'):
                m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                if m:
                    M.commands[-1][1].append((m.group(1), m.group(2)))
                    if block == 'initval' and not M._init_done:
                        M.initval.append((m.group(1), m.group(2)))
            elif block == 'histval':
                m = re.match(r'^([A-Za-z_]\w*)\s*\(\s*([+-]?\d+)\s*\)\s*=\s*(.+)$', t, flags=re.S)
                if not m:
                    _dyn_err('histval expects "name(lag) = value;"', line)
                M.histval.append((m.group(1), int(m.group(2)), m.group(3)))
            elif block == 'steady_state_model':
                m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
                if not m:
                    _dyn_err('only "name = expression;" is supported inside steady_state_model', line)
                M.ssmodel.append((m.group(1), m.group(2)))
            elif block == 'shocks':
                M.shocks.append((t, line))
            elif block == 'estimated_params':
                M.estparams.append((t, line))
            else:
                M.blocks.setdefault(block, []).append((t, line))
            continue
        m = re.match(r'^(var|varexo|parameters|varexo_det|predetermined_variables)\b(.*)$', t, flags=re.S)
        if m:
            kind = m.group(1)
            names = _dyn_names(m.group(2))
            if kind == 'var':
                M.endo.extend(names)
            elif kind == 'varexo':
                M.exo.extend(names)
            elif kind == 'parameters':
                M.params.extend(names)
            else:
                _dyn_err('"%s" is not supported in this simulator.' % kind, line)
            continue
        m = re.match(r'^model\s*(\(([^)]*)\))?$', t, flags=re.S | re.I)
        if m:
            block = 'model'
            if m.group(2) and 'linear' in m.group(2).lower():
                M.linear = True
            continue
        mm = re.match(r'^(initval|endval|histval)\s*(\([^)]*\))?$', low)
        if mm:
            block = mm.group(1)
            if block == 'initval' and M.commands and any(c[0] == 'initval' for c in M.commands):
                M._init_done = True
            if block != 'histval':
                M.commands.append((block, [], '', line))
            continue
        if re.match(r'^steady_state_model$', low):
            block = 'steady_state_model'
            M.ssmodel = []
            continue
        if re.match(r'^shocks\s*(\([^)]*\))?$', low):
            block = 'shocks'
            continue
        if re.match(r'^(optim_weights|osr_params_bounds)$', low):
            block = low
            continue
        if re.match(r'^estimated_params\s*(\([^)]*\))?$', low):
            block = 'estimated_params'
            continue
        if re.match(r'^(estimated_params_init|estimated_params_bounds)\b', low):
            _dyn_err('%s is not supported in this simulator; put initial values and bounds in estimated_params' % low.split()[0], line)
        m = re.match(r'^([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m and not re.match(r'^[A-Za-z_]\w*\s*==', t):
            M.commands.append(('=', m.group(1), m.group(2), line))
            continue
        m = re.match(r'^([A-Za-z_]\w*)\s*(\((.*)\))?\s*(.*)$', t, flags=re.S)
        if m:
            M.commands.append((m.group(1).lower(), m.group(3) or '', m.group(4) or '', line))
            continue
        _dyn_err('could not understand "%s"' % t[:60], line)
    if block is not None:
        _dyn_err('the %s block is missing its "end;"' % block)
    if not M.endo:
        _dyn_err('no endogenous variables declared (var ...;)')
    if not M.eqs:
        _dyn_err('no model block found')
    return M

# ------------------------------------------------------------- expressions
def _dyn_sympy_env(sp):
    env = {'exp': sp.exp, 'log': sp.log, 'ln': sp.log, 'log10': lambda x: sp.log(x, 10), 'sqrt': sp.sqrt, 'abs': sp.Abs,
           'sign': sp.sign, 'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'asin': sp.asin, 'acos': sp.acos, 'atan': sp.atan,
           'erf': sp.erf, 'max': sp.Max, 'min': sp.Min, 'pi': sp.pi,
           'normcdf': lambda x, m=0, s=1: (1 + sp.erf((x - m) / (s * sp.sqrt(2)))) / 2,
           'normpdf': lambda x, m=0, s=1: sp.exp(-((x - m) / s) ** 2 / 2) / (s * sp.sqrt(2 * sp.pi))}
    return env

def _dyn_symname(name, k):
    return name if k == 0 else '%s__%s%d' % (name, 'p' if k > 0 else 'm', abs(k))

def _dyn_expr(text, M, line=None, values=None):
    """text -> sympy expression; endo/exo with leads/lags become Symbols name__p1, name__m1"""
    sp = _sy()
    known = set(M.endo) | set(M.exo)
    def rep(m):
        n, k = m.group(1), int(m.group(2).replace(' ', ''))
        return _dyn_symname(n, k) if n in known else m.group(0)
    t = re.sub(r'\b([A-Za-z_]\w*)\s*\(\s*([+-]?\s*\d+)\s*\)', rep, text)
    t = t.replace('^', '**')
    import keyword as _kw
    kwmap = {}
    for w in set(re.findall(r'\b[A-Za-z_]\w*\b', t)):
        if _kw.iskeyword(w):
            kwmap[w + '_kw__'] = w
            t = re.sub(r'\b%s\b' % w, w + '_kw__', t)
    env = _dyn_sympy_env(sp)
    loc = {}
    for alias, w in kwmap.items():
        loc[alias] = sp.Float(values[w], 30) if (values is not None and w in values) else sp.Symbol(w)
    declared = known | set(M.params)
    for w in set(re.findall(r'\b[A-Za-z_]\w*\b', t)):
        if w in kwmap:
            continue
        base = re.sub(r'__[pm]\d+$', '', w)
        if w in declared or base in known:
            loc[w] = sp.Float(values[w], 30) if (values is not None and w in values) else sp.Symbol(w)
        elif w in env:
            loc[w] = env[w]
        elif values is not None and w in values:
            loc[w] = sp.Float(values[w], 30)
        else:
            loc[w] = sp.Symbol(w)
    try:
        return sp.sympify(t, locals=loc)
    except Exception as ex:
        _dyn_err('could not read the expression "%s"' % text.strip()[:80], line)

def _dyn_num(text, values, M, line=None):
    sp = _sy()
    e = sp.sympify(_dyn_expr(text, M, line, values))
    e = e.subs({sp.Symbol(k): v for k, v in values.items()})
    if e.free_symbols:
        _dyn_err('unknown name(s) %s in "%s"' % (', '.join(sorted(str(s) for s in e.free_symbols)), text.strip()[:60]), line)
    v = complex(sp.N(e))
    if abs(v.imag) > 1e-12:
        _dyn_err('the expression "%s" is complex' % text.strip()[:60], line)
    return v.real

# ------------------------------------------------------------- build the dynamic model
def _dyn_build(M):
    sp = _sy()
    # local variables substitute in order
    loc = []
    for n, e in M.locals:
        ex = _dyn_expr(e, M)
        ex = ex.subs([(sp.Symbol(a), b) for a, b in reversed(loc)])
        loc.append((n, ex))
    res = []
    for text, line in M.eqs:
        if text.count('=') - text.count('==') - text.count('<=') - text.count('>=') - text.count('~=') - text.count('!=') >= 1 and re.search(r'(?<![<>=~!])=(?!=)', text):
            lhs, rhs = re.split(r'(?<![<>=~!])=(?!=)', text, maxsplit=1)
            ex = _dyn_expr(lhs, M, line) - _dyn_expr(rhs, M, line)
        else:
            ex = _dyn_expr(text, M, line)
        for a, b in reversed(loc):
            ex = ex.subs(sp.Symbol(a), b)
        res.append(ex)
    if len(res) != len(M.endo) and not getattr(M, 'fewer_eqs_ok', False):
        _dyn_err('the model has %d equations for %d endogenous variables' % (len(res), len(M.endo)))
    # leads and lags
    endo = list(M.endo)
    exo = list(M.exo)
    aux_eqs = []
    def leadlags(exprs):
        out = {}
        for ex in exprs:
            for s in ex.free_symbols:
                m = re.match(r'^(.*)__([pm])(\d+)$', str(s))
                if m:
                    k = int(m.group(3)) * (1 if m.group(2) == 'p' else -1)
                    out.setdefault(m.group(1), set()).add(k)
        return out
    ll = leadlags(res)
    sub = {}
    for v, ks in ll.items():
        if v in M.exo:
            if any(k > 1 for k in ks):
                _dyn_err("leads of more than one period of exogenous variables ('%s(+k)') are not supported" % v)
            if not any(k < 0 for k in ks):
                continue
            # aux endo equal to current shock, then lag chain
            a0 = 'AUX_EXO_%s' % v
            endo.append(a0)
            aux_eqs.append(sp.Symbol(a0) - sp.Symbol(v))
            prev = a0
            for k in range(1, max(-k for k in ks) + 1):
                if k == 1:
                    sub[sp.Symbol(_dyn_symname(v, -1))] = sp.Symbol(_dyn_symname(a0, -1))
                    continue
                ak = 'AUX_EXO_%s_L%d' % (v, k - 1)
                endo.append(ak)
                aux_eqs.append(sp.Symbol(ak) - sp.Symbol(_dyn_symname(prev, -1)))
                sub[sp.Symbol(_dyn_symname(v, -k))] = sp.Symbol(_dyn_symname(ak, -1))
                prev = ak
            continue
        mx = max(ks)
        prev = v
        for k in range(2, mx + 1):
            ak = 'AUX_ENDO_LEAD_%s_%d' % (v, k - 1)
            endo.append(ak)
            aux_eqs.append(sp.Symbol(ak) - sp.Symbol(_dyn_symname(prev, 1)))
            sub[sp.Symbol(_dyn_symname(v, k))] = sp.Symbol(_dyn_symname(ak, 1))
            prev = ak
        mn = min(ks)
        prev = v
        for k in range(2, -mn + 1):
            ak = 'AUX_ENDO_LAG_%s_%d' % (v, k - 1)
            endo.append(ak)
            aux_eqs.append(sp.Symbol(ak) - sp.Symbol(_dyn_symname(prev, -1)))
            sub[sp.Symbol(_dyn_symname(v, -k))] = sp.Symbol(_dyn_symname(ak, -1))
            prev = ak
    if sub:
        res = [e.xreplace(sub) for e in res]
    M.dyn_endo = endo
    M.res = res + aux_eqs
    M.naux = len(endo) - len(M.endo)
    # symbols
    n = len(endo)
    M.sym_p = [sp.Symbol(_dyn_symname(v, 1)) for v in endo]
    M.sym_0 = [sp.Symbol(v) for v in endo]
    M.sym_m = [sp.Symbol(_dyn_symname(v, -1)) for v in endo]
    M.sym_e = [sp.Symbol(v) for v in exo]
    M.sym_ep = [sp.Symbol(_dyn_symname(v, 1)) for v in exo]
    M.sym_par = [sp.Symbol(p) for p in M.params]
    allowed = set(M.sym_p + M.sym_0 + M.sym_m + M.sym_e + M.sym_ep + M.sym_par)
    M.exo_lead = any(s_ in ex.free_symbols for ex in M.res for s_ in M.sym_ep)
    for i, ex in enumerate(M.res):
        bad = ex.free_symbols - allowed
        if bad:
            names = sorted(str(s) for s in bad)
            ln = M.eqs[i][1] if i < len(M.eqs) else None
            _dyn_err('unknown name(s) in equation %d: %s (declare them with var, varexo or parameters)' % (i + 1, ', '.join(names)), ln)
    return M

# ------------------------------------------------------------- steady state
def _dyn_params_vector(M):
    for p in M.params:
        if p not in M.pvals:
            _dyn_err("parameter '%s' has no value" % p)
    return [M.pvals[p] for p in M.params]

def _dyn_static(M, xv=None):
    sp = _sy()
    subs = {}
    for a, b, c in zip(M.sym_p, M.sym_0, M.sym_m):
        subs[a] = b
        subs[c] = b
    for i, e in enumerate(M.sym_e):
        subs[e] = float(xv[i]) if xv is not None else 0
        subs[M.sym_ep[i]] = subs[e]
    return [ex.xreplace(subs) for ex in M.res]

def _dyn_steady(M, quiet=False, guess=None, xv=None, setys=True):
    sp = _sy()
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    n = len(M.dyn_endo)
    ys = np.zeros(n)
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    static = _dyn_static(M, xv)
    pars = {sp.Symbol(k): v for k, v in pv.items()}
    stat_num = [e.xreplace(pars) for e in static]
    f = sp.lambdify([M.sym_0], stat_num, modules='numpy')
    if M.ssmodel is not None:
        vals = dict(pv)
        for i, e in enumerate(M.exo):
            vals[e] = float(xv[i]) if xv is not None else 0.0
        for lhs, ex in M.ssmodel:
            vals[lhs] = _dyn_num(ex, vals, M)
        for v in M.endo:
            if v not in vals:
                _dyn_err("steady_state_model does not set '%s'" % v)
            ys[idx[v]] = vals[v]
        ys = _dyn_fill_aux(M, ys)
        r = np.asarray(f(list(ys)), dtype=float)
        if np.max(np.abs(r)) > 1e-6:
            bad = int(np.argmax(np.abs(r)))
            _dyn_err('the steady state from steady_state_model does not solve the static model (residual %.3g in equation %d)' % (r[bad], bad + 1))
        if setys:
            M.ys = ys
        return ys
    if guess is not None:
        ys = np.array(guess, dtype=float)
    else:
        vals = dict(pv)
        for v, ex in M.initval:
            if v in idx:
                vals[v] = _dyn_num(ex, vals, M)
                ys[idx[v]] = vals[v]
            elif v in M.exo:
                pass
        ys = _dyn_fill_aux(M, ys)
    if M.linear:
        x0 = np.zeros(n)
    else:
        x0 = ys.copy()
    J = sp.Matrix(stat_num).jacobian(M.sym_0)
    jf = sp.lambdify([M.sym_0], J, modules='numpy')
    from scipy.optimize import root
    with np.errstate(all='ignore'):
        sol = root(lambda x: np.asarray(f(list(x)), dtype=float), x0, jac=lambda x: np.asarray(jf(list(x)), dtype=float), method='hybr', options={'xtol': 1e-12})
        x = sol.x
        r = np.asarray(f(list(x)), dtype=float)
        if not np.all(np.isfinite(r)) or np.max(np.abs(r)) > 1e-8:
            sol = root(lambda x: np.asarray(f(list(x)), dtype=float), x0, jac=lambda x: np.asarray(jf(list(x)), dtype=float), method='lm', options={'xtol': 1e-14, 'ftol': 1e-14})
            x = sol.x
            r = np.asarray(f(list(x)), dtype=float)
    if not np.all(np.isfinite(r)) or np.max(np.abs(r)) > 1e-8:
        _dyn_err('Impossible to find the steady state from the initval values. Give better starting values in initval, or write a steady_state_model block. (largest residual %.3g in equation %d)' % (np.nanmax(np.abs(r)) if np.any(np.isfinite(r)) else np.inf, int(np.nanargmax(np.abs(r))) + 1 if np.any(np.isfinite(r)) else 1))
    if setys:
        M.ys = x
    return x

def _dyn_fill_aux(M, ys):
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    for v in M.dyn_endo:
        m = re.match(r'^AUX_ENDO_(LEAD|LAG)_(.+)_(\d+)$', v)
        if m and m.group(2) in idx:
            ys[idx[v]] = ys[idx[m.group(2)]]
        elif v.startswith('AUX_EXO_'):
            ys[idx[v]] = 0.0
    return ys

def _dyn_print_steady(M, ys=None):
    ys = M.ys if ys is None else ys
    w = max(len(v) for v in M.endo) + 2
    lines = ['', 'STEADY-STATE RESULTS:', '']
    for i, v in enumerate(M.endo):
        lines.append('%s %14.6g' % (v.ljust(w), ys[i]))
    _out('\n'.join(lines) + '\n\n')

# ------------------------------------------------------------- first-order solution
def _dyn_jacobians(M):
    sp = _sy()
    if getattr(M, 'exo_lead', False):
        _dyn_err('leads of exogenous variables are only allowed in perfect foresight simulations (not in check or stoch_simul)')
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    pt = {}
    for i, v in enumerate(M.dyn_endo):
        for s in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            pt[s] = M.ys[i]
    for e in M.sym_e:
        pt[e] = 0.0
    F = sp.Matrix([e.xreplace(pv) for e in M.res])
    def jac(syms):
        if not syms:
            return np.zeros((F.shape[0], 0))
        Jm = F.jacobian(syms)
        fn = sp.lambdify([list(pt.keys())], Jm, modules='numpy')
        with np.errstate(all='ignore'):
            return np.asarray(fn(list(pt.values())), dtype=float).reshape(F.shape[0], len(syms))
    fp, f0, fm, fe = jac(M.sym_p), jac(M.sym_0), jac(M.sym_m), jac(M.sym_e)
    for nm, Mx in (('lead', fp), ('current', f0), ('lag', fm), ('shock', fe)):
        if not np.all(np.isfinite(Mx)):
            _dyn_err('the derivatives of the model are not finite at the steady state (check logs/powers of non-positive steady-state values)')
    return fp, f0, fm, fe

def _dyn_solve(M):
    from scipy.linalg import ordqz
    fp, f0, fm, fe = _dyn_jacobians(M)
    n = fp.shape[0]
    I, Z0 = np.eye(n), np.zeros((n, n))
    A = np.block([[I, Z0], [Z0, fp]])
    B = np.block([[Z0, I], [-fm, -f0]])
    tol = 1 + 1e-6
    AA, BB, alpha, beta, Q, Z = ordqz(B, A, sort=lambda a, b: np.abs(a) <= np.abs(b) * (1 + 1e-6), output='complex')
    with np.errstate(divide='ignore', invalid='ignore'):
        lam = np.where(np.abs(beta) > 1e-12 * np.maximum(1, np.abs(alpha)), alpha / np.where(beta == 0, 1, beta), np.inf)
    ns = int(np.sum(np.abs(lam) <= 1 + 1e-6))
    nfwd = int(np.sum(np.any(fp != 0, axis=0)))
    nlag = int(np.sum(np.any(fm != 0, axis=0)))
    M.nfwd, M.nstate = nfwd, nlag
    M.nstatic = int(np.sum(~np.any(fp != 0, axis=0) & ~np.any(fm != 0, axis=0)))
    # eigenvalues in Dynare's (smaller) pencil: drop the trivial zeros and infinities of the augmentation
    order = np.argsort(np.abs(lam))
    lam_s = lam[order]
    lam_s = lam_s[(n - nlag):]
    lam_s = lam_s[:len(lam_s) - (n - nfwd)] if n - nfwd > 0 else lam_s
    M.eig = lam_s
    M.n_unstable = int(np.sum(np.abs(lam_s) > 1 + 1e-6))
    if ns > n:
        M.bk = 'indeterminacy'
        return None
    if ns < n:
        M.bk = 'instability'
        return None
    Z11 = Z[:n, :n]
    Z21 = Z[n:, :n]
    if np.linalg.cond(Z11) > 1e12:
        M.bk = 'rank'
        return None
    P = np.real(Z21 @ np.linalg.inv(Z11))
    P[np.abs(P) < 1e-14] = 0.0
    G = fp @ P + f0
    Qm = -np.linalg.solve(G, fe) if fe.size else np.zeros((n, 0))
    Qm[np.abs(Qm) < 1e-14] = 0.0
    M.bk = 'ok'
    M.P, M.Q = P, Qm
    return P, Qm

def _dyn_print_check(M):
    lines = ['', 'EIGENVALUES:', '         Modulus             Real        Imaginary', '']
    for z in M.eig:
        if np.isinf(z):
            lines.append('%16s %16s %16s' % ('Inf', 'Inf', '0'))
        else:
            im = z.imag if abs(z.imag) > 1e-10 * max(1.0, abs(z)) else 0.0
            lines.append('%16.4g %16.4g %16.4g' % (abs(z), z.real, im))
    lines.append('')
    nu, nf = M.n_unstable, M.nfwd
    lines.append('There are %d eigenvalue(s) larger than 1 in modulus ' % nu)
    lines.append('for %d forward-looking variable(s)' % nf)
    lines.append('')
    if M.bk == 'ok':
        lines.append('The rank condition is verified.')
    elif M.bk == 'indeterminacy':
        lines.append('Blanchard & Kahn conditions are not satisfied: indeterminacy (too few unstable roots).')
    elif M.bk == 'instability':
        lines.append('Blanchard & Kahn conditions are not satisfied: no stable equilibrium (too many unstable roots).')
    else:
        lines.append('The rank condition is NOT verified.')
    _out('\n'.join(lines) + '\n\n')

# ------------------------------------------------------------- shocks
def _dyn_sigma(M):
    ne = len(M.exo)
    S = np.zeros((ne, ne))
    idx = {v: i for i, v in enumerate(M.exo)}
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    cur = None
    for t, line in M.shocks:
        m = re.match(r'^var\s+([A-Za-z_]\w*)\s*(=\s*(.+))?$', t, flags=re.S)
        if m:
            cur = m.group(1)
            if cur not in idx:
                _dyn_err("'%s' in the shocks block is not an exogenous variable" % cur, line)
            if m.group(3):
                S[idx[cur], idx[cur]] = _dyn_num(m.group(3), pv, M, line)
            continue
        m = re.match(r'^var\s+([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m:
            i, j = idx[m.group(1)], idx[m.group(2)]
            S[i, j] = S[j, i] = _dyn_num(m.group(3), pv, M, line)
            continue
        m = re.match(r'^stderr\s+(.+)$', t, flags=re.S)
        if m and cur is not None:
            sd = _dyn_num(m.group(1), pv, M, line)
            S[idx[cur], idx[cur]] = sd * sd
            continue
        if re.match(r'^(periods|values)\b', t):
            continue
        m = re.match(r'^corr\s+([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*)\s*=\s*(.+)$', t, flags=re.S)
        if m:
            M._corr = getattr(M, '_corr', []) + [(idx[m.group(1)], idx[m.group(2)], _dyn_num(m.group(3), pv, M, line))]
            continue
        _dyn_err('could not read "%s" in the shocks block' % t[:60], line)
    for i, j, r in getattr(M, '_corr', []):
        S[i, j] = S[j, i] = r * math.sqrt(S[i, i] * S[j, j])
    ov = getattr(M, 'sd_override', {})
    if ov:
        old = np.sqrt(np.diag(S))
        with np.errstate(invalid='ignore', divide='ignore'):
            C = np.where(np.outer(old, old) > 0, S / np.outer(old, old), 0.0)
        np.fill_diagonal(C, 1.0)
        sds = old.copy()
        for i, sd in ov.items():
            sds[i] = sd
        S = C * np.outer(sds, sds)
    M.Sigma_e = S
    return S

def _dyn_chol(S):
    n = S.shape[0]
    L = np.zeros_like(S)
    nz = np.where(np.diag(S) > 0)[0]
    if nz.size:
        sub = S[np.ix_(nz, nz)]
        try:
            Ls = np.linalg.cholesky(sub)
        except np.linalg.LinAlgError:
            w, V = np.linalg.eigh(sub)
            Ls = V @ np.diag(np.sqrt(np.clip(w, 0, None)))
        L[np.ix_(nz, nz)] = Ls
    return L

# ------------------------------------------------------------- stoch_simul
def _dyn_opts(text):
    o = {}
    for part in re.split(r',(?![^()]*\))', text):
        part = part.strip()
        if not part:
            continue
        if '=' in part:
            k, v = part.split('=', 1)
            o[k.strip().lower()] = v.strip()
        else:
            o[part.lower()] = True
    return o

def _pltorg(k):
    if k <= 1: return 1, 1
    if k == 2: return 2, 1
    if k == 3: return 3, 1
    if k == 4: return 2, 2
    if k <= 6: return 3, 2
    return 3, 3

def _dyn_table(title, rows, cols, data, fmt='%12.4f', w0=None):
    w0 = w0 or max([len(r) for r in rows] + [10]) + 2
    lines = [title, ''.ljust(w0) + ''.join(c.rjust(12) for c in cols)]
    for r, vals in zip(rows, data):
        lines.append(r.ljust(w0) + ''.join((fmt % v) if np.isfinite(v) else 'NaN'.rjust(12) for v in vals))
    return '\n'.join(lines) + '\n\n'

def _dyn_stoch_simul(M, opts, varlist):
    from scipy.linalg import solve_discrete_lyapunov
    order = int(float(opts.get('order', 1)))
    if order != 1:
        _dyn_err('only order=1 (first-order perturbation) is available in this simulator.')
    irf = int(float(opts.get('irf', 40)))
    periods = int(float(opts.get('periods', 0)))
    drop = int(float(opts.get('drop', 100)))
    ar = int(float(opts.get('ar', 5)))
    noprint = 'noprint' in opts
    nograph = 'nograph' in opts or 'nodisplay' in opts
    nomoments = 'nomoments' in opts
    nocorr = 'nocorr' in opts
    if not hasattr(M, 'ys'):
        _dyn_steady(M)
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    if M.bk != 'ok':
        _dyn_print_check(M)
        _dyn_err('Blanchard-Kahn conditions are not satisfied; the model has no unique stable solution.')
    n = len(M.endo)
    P, Qm = M.P, M.Q
    S = _dyn_sigma(M)
    vl = [v for v in _dyn_names(varlist)] if varlist.strip() else list(M.endo)
    for v in vl:
        if v not in M.endo:
            _dyn_err("'%s' in the stoch_simul variable list is not an endogenous variable" % v)
    vi = [M.endo.index(v) for v in vl]
    states = [i for i in range(len(M.dyn_endo)) if np.any(P[:, i] != 0)]
    if not noprint and not getattr(M, 'quiet_header', False):
        _out('\nMODEL SUMMARY\n\n  Number of variables:         %d\n  Number of stochastic shocks: %d\n  Number of state variables:   %d\n  Number of jumpers:           %d\n  Number of static variables:  %d\n\n'
             % (n, len(M.exo), M.nstate, M.nfwd, M.nstatic))
        if M.exo:
            _out(_dyn_table('MATRIX OF COVARIANCE OF EXOGENOUS SHOCKS', M.exo, M.exo, S, '%12.6f'))
        rows = ['Constant'] + ['%s(-1)' % M.dyn_endo[i] for i in states] + list(M.exo)
        data = np.vstack([M.ys[vi].reshape(1, -1), P[np.ix_(vi, states)].T, Qm[vi, :].T])
        _out(_dyn_table('POLICY AND TRANSITION FUNCTIONS', rows, vl, data, '%12.6f'))
    # theoretical moments
    QSQ = Qm @ S @ Qm.T
    try:
        V = solve_discrete_lyapunov(P, QSQ)
    except Exception:
        V = np.full_like(P, np.nan)
    V = (V + V.T) / 2
    sd = np.sqrt(np.clip(np.diag(V), 0, None))
    res_oo = {}
    if periods == 0 and not nomoments and not noprint:
        mean_ = M.mean2 if (getattr(M, 'quiet_header', False) and getattr(M, 'mean2', None) is not None) else M.ys
        _out(_dyn_table('THEORETICAL MOMENTS', vl, ['MEAN', 'STD. DEV.', 'VARIANCE'], np.column_stack([mean_[vi], sd[vi], np.diag(V)[vi]])))
        if len(M.exo) >= 1 and np.any(S):
            L = _dyn_chol(S)
            dec = np.zeros((len(vi), len(M.exo)))
            for j in range(len(M.exo)):
                Vj = solve_discrete_lyapunov(P, Qm @ np.outer(L[:, j], L[:, j]) @ Qm.T)
                with np.errstate(invalid='ignore', divide='ignore'):
                    dec[:, j] = 100 * np.diag(Vj)[vi] / np.where(np.diag(V)[vi] > 0, np.diag(V)[vi], np.nan)
            _out(_dyn_table('VARIANCE DECOMPOSITION (in percent)', vl, M.exo, dec, '%12.2f'))
            res_oo['variance_decomposition'] = _r(dec)
        if not nocorr:
            with np.errstate(invalid='ignore', divide='ignore'):
                C = V[np.ix_(vi, vi)] / np.outer(sd[vi], sd[vi])
            _out(_dyn_table('MATRIX OF CORRELATIONS', vl, vl, C))
        acs = []
        Pk = np.eye(P.shape[0])
        for k in range(1, ar + 1):
            Pk = Pk @ P
            with np.errstate(invalid='ignore', divide='ignore'):
                acs.append(np.diag(Pk @ V)[vi] / np.diag(V)[vi])
        _out(_dyn_table('COEFFICIENTS OF AUTOCORRELATION', vl, [str(k) for k in range(1, ar + 1)], np.column_stack(acs) if acs else np.zeros((len(vi), 0))))
    # IRFs
    L = _dyn_chol(S)
    irfs = {}
    shocks_irf = [j for j in range(len(M.exo)) if np.any(L[:, j] != 0)]
    for j in shocks_irf:
        resp = np.zeros((len(M.dyn_endo), irf))
        x = Qm @ L[:, j]
        for t in range(irf):
            resp[:, t] = x
            x = P @ x
        plotted = []
        for i in vi:
            r = resp[i]
            irfs['%s_%s' % (M.endo[i], M.exo[j])] = _r(r.reshape(1, -1))
            if r.size and np.max(np.abs(r)) > 1e-10:
                plotted.append((M.endo[i], r))
        if not nograph and plotted:
            for start in range(0, len(plotted), 9):
                chunk = plotted[start:start + 9]
                nr, nc = _pltorg(len(chunk))
                _BI['figure']('Name', 'Orthogonalized shock to %s' % M.exo[j], nargout=0)
                for k, (name, r) in enumerate(chunk):
                    _BI['subplot'](float(nr), float(nc), float(k + 1), nargout=0)
                    xs = np.arange(1, irf + 1, dtype=float).reshape(1, -1)
                    _BI['plot'](xs, r.reshape(1, -1), '-k', 'LineWidth', 1.0, nargout=0)
                    _BI['hold']('on', nargout=0)
                    _BI['plot'](np.array([[1.0, float(irf)]]), np.array([[0.0, 0.0]]), '-r', 'LineWidth', 0.5, nargout=0)
                    _BI['hold']('off', nargout=0)
                    _BI['xlim'](np.array([[1.0, float(irf)]]), nargout=0)
                    _BI['title'](name.replace('_', '\\_'), nargout=0)
    # simulation
    sim = None
    if periods > 0:
        T = periods + drop
        E = _R.rs.standard_normal((T, len(M.exo))) @ L.T if M.exo else np.zeros((T, 0))
        y = np.zeros(len(M.dyn_endo))
        sim = np.zeros((len(M.dyn_endo), T))
        for t in range(T):
            y = P @ y + Qm @ E[t]
            sim[:, t] = y
        sim = sim[:, drop:] + M.ys.reshape(-1, 1)
        if not noprint and not nomoments:
            Y = sim[vi]
            from scipy import stats as _ss
            data = np.column_stack([Y.mean(axis=1), Y.std(axis=1), Y.var(axis=1), _ss.skew(Y, axis=1), _ss.kurtosis(Y, axis=1, fisher=True)])
            _out(_dyn_table('MOMENTS OF SIMULATED VARIABLES', vl, ['MEAN', 'STD. DEV.', 'VARIANCE', 'SKEWNESS', 'KURTOSIS'], data))
            if not nocorr:
                _out(_dyn_table('CORRELATION OF SIMULATED VARIABLES', vl, vl, np.atleast_2d(np.corrcoef(Y))))
        for i, v in enumerate(M.endo):
            _BASE[v] = _r(sim[i].reshape(-1, 1))
    M.out = dict(V=V, irfs=irfs, sim=sim, res_oo=res_oo)


# ------------------------------------------------------------- perfect foresight (deterministic simulation)
def _dyn_split_tokens(txt):
    out, depth, cur = [], 0, ''
    for ch in txt:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        if depth == 0 and (ch.isspace() or ch == ','):
            if cur:
                out.append(cur); cur = ''
            continue
        cur += ch
    if cur:
        out.append(cur)
    return out

def _dyn_det_shocks(M):
    """list of (exo index, [periods], [values]) from the shocks block"""
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    idx = {v: i for i, v in enumerate(M.exo)}
    out = []
    cur, per = None, None
    for t, line in M.shocks:
        m = re.match(r'^var\s+([A-Za-z_]\w*)\s*$', t)
        if m:
            cur, per = m.group(1), None
            continue
        m = re.match(r'^periods\s+(.+)$', t, flags=re.S)
        if m:
            groups = []
            for tok in _dyn_split_tokens(m.group(1)):
                if ':' in tok:
                    a, b = tok.split(':', 1)
                    groups.append(list(range(int(a), int(b) + 1)))
                else:
                    groups.append([int(tok)])
            per = groups
            continue
        m = re.match(r'^values\s+(.+)$', t, flags=re.S)
        if m:
            if cur is None or per is None:
                _dyn_err('"values" must follow "var" and "periods" in the shocks block', line)
            vals = [_dyn_num(v.strip('()[] ') if v.startswith('(') and v.endswith(')') else v, pv, M, line) for v in _dyn_split_tokens(m.group(1))]
            if len(vals) == 1:
                vals = vals * len(per)
            if len(vals) != len(per):
                _dyn_err('the number of values does not match the number of periods', line)
            out.append((idx[cur], per, vals))
    return out

def _dyn_pf_setup(M, T):
    n, ne = len(M.dyn_endo), len(M.exo)
    yi = M.y_init if getattr(M, 'y_init', None) is not None else (M.ys if hasattr(M, 'ys') else np.zeros(n))
    xi = M.x_init if getattr(M, 'x_init', None) is not None else np.zeros(ne)
    ye = M.y_end if getattr(M, 'y_end', None) is not None else yi
    xe = M.x_end if getattr(M, 'x_end', None) is not None else xi
    Y = np.zeros((n, T + 2))
    Y[:, 0] = yi
    Y[:, 1:] = ye.reshape(-1, 1)
    X = np.zeros((T + 2, ne))
    X[0] = xi
    X[1:] = xe
    for j, groups, vals in _dyn_det_shocks(M):
        for g, v in zip(groups, vals):
            for t in g:
                if t < 1 or t > T:
                    _dyn_err('shock period %d is outside the simulation (1 to %d)' % (t, T))
                X[t, j] = v
    if M.histval:
        idx = {v: i for i, v in enumerate(M.dyn_endo)}
        pv = dict(zip(M.params, _dyn_params_vector(M)))
        for name, lag, ex in M.histval:
            if lag != 0:
                _dyn_err('histval with lags other than 0 is not supported in this simulator')
            Y[idx[name], 0] = _dyn_num(ex, pv, M)
    M.pf = {'T': T, 'Y': Y, 'X': X}
    return M.pf

def _dyn_pf_funcs(M):
    if getattr(M, '_pf_funcs', None) is not None:
        return M._pf_funcs
    sp = _sy()
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    F = sp.Matrix([e.xreplace(pv) for e in M.res])
    args = list(M.sym_p) + list(M.sym_0) + list(M.sym_m) + list(M.sym_e) + list(M.sym_ep)
    J = F.jacobian(list(M.sym_p) + list(M.sym_0) + list(M.sym_m))
    fF = sp.lambdify([args], F, modules='numpy')
    fJ = sp.lambdify([args], J, modules='numpy')
    M._pf_funcs = (fF, fJ)
    return M._pf_funcs

def _dyn_pf_solve(M, maxit=50, tol=1e-8, quiet=False):
    import time as _time
    from scipy import sparse as _ssp
    from scipy.sparse.linalg import spsolve
    if getattr(M, 'pf', None) is None:
        _dyn_err('call perfect_foresight_setup (or simul) first')
    fF, fJ = _dyn_pf_funcs(M)
    T, Y, X = M.pf['T'], M.pf['Y'].copy(), M.pf['X']
    n = Y.shape[0]
    t0 = _time.time()
    def resid_jac(Y, need_jac=True):
        R = np.zeros((n, T))
        rows, cols, vals = [], [], []
        for t in range(1, T + 1):
            a = list(Y[:, t + 1]) + list(Y[:, t]) + list(Y[:, t - 1]) + list(X[t]) + list(X[t + 1])
            with np.errstate(all='ignore'):
                R[:, t - 1] = np.asarray(fF(a), dtype=float).ravel()
                if need_jac:
                    Jt = np.asarray(fJ(a), dtype=float).reshape(n, 3 * n)
            if need_jac:
                base_r = (t - 1) * n
                for blk, tt in ((0, t + 1), (1, t), (2, t - 1)):
                    if tt < 1 or tt > T:
                        continue
                    B = Jt[:, blk * n:(blk + 1) * n]
                    nz = np.nonzero(B)
                    rows.extend(base_r + nz[0]); cols.extend((tt - 1) * n + nz[1]); vals.extend(B[nz])
        Jm = _ssp.csc_matrix((vals, (rows, cols)), shape=(n * T, n * T)) if need_jac else None
        return R, Jm
    ok = False
    for it in range(1, maxit + 1):
        R, Jm = resid_jac(Y)
        err = np.max(np.abs(R)) if R.size else 0.0
        if not np.isfinite(err):
            break
        if err < tol:
            ok = True
            break
        try:
            dx = spsolve(Jm, -R.ravel(order='F'))
        except Exception:
            break
        if not np.all(np.isfinite(dx)):
            break
        step = 1.0
        Ynew = Y.copy()
        for _ in range(12):
            Ynew[:, 1:T + 1] = Y[:, 1:T + 1] + step * dx.reshape(n, T, order='F')
            Rn, _ = resid_jac(Ynew, False)
            en = np.max(np.abs(Rn))
            if np.isfinite(en) and en < err * (1 - 1e-4 * step) or en < tol:
                break
            step /= 2
        Y = Ynew
        if not quiet:
            _out('Iter: %d,\t err. = %.6g,\t time = %.2f\n' % (it, en if np.isfinite(en) else err, _time.time() - t0))
    if not ok:
        R, _ = resid_jac(Y, False)
        ok = np.all(np.isfinite(R)) and np.max(np.abs(R)) < tol
    if not ok:
        _dyn_err('Perfect foresight solution not found (Newton did not converge). Try a longer simulation, smaller shocks, or better initval/endval values.')
    if not quiet:
        _out('Perfect foresight solution found.\n\n')
    M.pf['Y'] = Y
    M.endo_simul = Y
    M.exo_simul = X
    return Y

def _dyn_rplot(M, varlist):
    if getattr(M, 'endo_simul', None) is None:
        _dyn_err('rplot needs a simulation (perfect_foresight_solver or stoch_simul with periods).')
    names = _dyn_names(varlist)
    if not names:
        _dyn_err('rplot needs at least one variable name')
    Y = M.endo_simul
    t = np.arange(Y.shape[1], dtype=float).reshape(1, -1)
    _BI['figure']('Name', 'Simulated trajectory', nargout=0)
    for k, v in enumerate(names):
        if v not in M.dyn_endo:
            _dyn_err("'%s' in rplot is not an endogenous variable" % v)
        _BI['plot'](t, Y[M.dyn_endo.index(v)].reshape(1, -1), 'LineWidth', 1.0, nargout=0)
        if k == 0 and len(names) > 1:
            _BI['hold']('on', nargout=0)
    if len(names) > 1:
        _BI['hold']('off', nargout=0)
        _BI['legend'](MCell(np.array([names], dtype=object)), nargout=0)
    _BI['title'](('Plot of ' + ' '.join(names)).replace('_', '\\_'), nargout=0)
    _BI['xlim'](np.array([[0.0, float(Y.shape[1] - 1)]]), nargout=0)

def _dyn_workspace(M):
    def colcell(names):
        a = np.empty((len(names), 1), dtype=object)
        for i, nm in enumerate(names):
            a[i, 0] = nm
        return MCell(a)
    n = len(M.endo)
    Mf = {
        'fname': M.fname, 'endo_names': colcell(M.dyn_endo), 'exo_names': colcell(M.exo), 'param_names': colcell(M.params),
        'endo_nbr': float(len(M.dyn_endo)), 'exo_nbr': float(len(M.exo)), 'param_nbr': float(len(M.params)),
        'params': _r(np.array(_dyn_params_vector(M), dtype=float).reshape(-1, 1)) if M.params else np.zeros((0, 1)),
        'Sigma_e': _r(getattr(M, 'Sigma_e', np.zeros((len(M.exo), len(M.exo))))),
        'orig_endo_nbr': float(n), 'maximum_lag': 1.0, 'maximum_lead': 1.0,
    }
    _BASE['M_'] = MStruct(Mf)
    oo = {}
    if hasattr(M, 'ys'):
        oo['steady_state'] = _r(np.asarray(M.ys, dtype=float).reshape(-1, 1))
        oo['exo_steady_state'] = np.zeros((len(M.exo), 1))
    if getattr(M, 'P', None) is not None:
        nn = len(M.dyn_endo)
        oo['dr'] = MStruct({'ghx': _r(M.P), 'ghu': _r(M.Q), 'eigval': _r(np.asarray(M.eig).reshape(-1, 1)) if np.isrealobj(M.eig) else _r(np.asarray(M.eig, dtype=complex).reshape(-1, 1)),
                            'ys': _r(np.asarray(M.ys).reshape(-1, 1)), 'order_var': _r(np.arange(1, nn + 1, dtype=float).reshape(-1, 1))})
    if hasattr(M, 'out'):
        o = M.out
        oo['irfs'] = MStruct(o['irfs']) if o['irfs'] else MStruct({})
        oo['var'] = _r(o['V'])
        oo['mean'] = _r(np.asarray(M.ys).reshape(-1, 1))
        if o['sim'] is not None:
            oo['endo_simul'] = _r(o['sim'][:n])
        for k, v in o['res_oo'].items():
            oo[k] = v
    if getattr(M, 'pf', None) is not None and getattr(M, 'endo_simul', None) is not None:
        oo['endo_simul'] = _r(M.endo_simul)
        oo['exo_simul'] = _r(M.exo_simul)
        oo['deterministic_simulation'] = MStruct({'status': True})
    _BASE['oo_'] = MStruct(oo)
    _BASE['options_'] = MStruct(getattr(M, 'options', {}))

@bi('dynare')
def _b_dynare(name=None, *a, nargout=0):
    if name is None:
        raise MError('Dynare usage: dynare model_file (the .mod file must be in the Current Folder).')
    nm = _s(name).strip()
    if nm.endswith('.mod'):
        nm = nm[:-4]
    fname = nm + '.mod'
    try:
        src = _fs_read_text(fname)
    except MError:
        raise MError("Dynare: could not find '%s' in the Current Folder." % fname)
    flags = [(_s(x).lower()) for x in a]
    _sy()
    if 'noclearall' not in flags:
        _BASE.clear()
    import time as _time
    t0 = _time.time()
    _out('Starting Dynare-mini (MATLAB Web simulator: perturbation of order 1 or 2, perfect foresight, Bayesian estimation).\nStarting preprocessing of the model file ...\n')
    M = _dyn_parse(src, nm)
    _dyn_policy_prepare(M)
    _dyn_build(M)
    _out('Found %d equation(s).\nEvaluating expressions...\nComputing static model derivatives (order 1).\nComputing dynamic model derivatives (order 1).\nPreprocessing completed.\n\n' % len(M.eqs))
    M.options = {}
    cur_block = None
    for cmd in M.commands:
        kind = cmd[0]
        if kind == '=':
            vals = dict(M.pvals)
            v = _dyn_num(cmd[2], vals, M, cmd[3])
            if cmd[1] in M.params:
                M.pvals[cmd[1]] = v
            else:
                _BASE[cmd[1]] = v
            continue
        opts, varlist, line = cmd[1], cmd[2], cmd[3]
        if kind in ('initval', 'endval'):
            pv = dict(M.pvals)
            nd, ne = len(M.dyn_endo), len(M.exo)
            base_y = getattr(M, 'y_init', None)
            base_x = getattr(M, 'x_init', None)
            y = base_y.copy() if (kind == 'endval' and base_y is not None) else np.zeros(nd)
            x = base_x.copy() if (kind == 'endval' and base_x is not None) else np.zeros(ne)
            vals = dict(pv)
            idx = {v: i for i, v in enumerate(M.dyn_endo)}
            for nm_, ex in opts:
                vals[nm_] = _dyn_num(ex, vals, M, line)
                if nm_ in idx:
                    y[idx[nm_]] = vals[nm_]
                elif nm_ in M.exo:
                    x[M.exo.index(nm_)] = vals[nm_]
                else:
                    _dyn_err("'%s' in %s is not a variable of the model" % (nm_, kind), line)
            y = _dyn_fill_aux(M, y)
            if kind == 'initval':
                M.y_init, M.x_init = y, x
            else:
                M.y_end, M.x_end = y, x
            cur_block = kind
            continue
        if kind == 'steady':
            if cur_block == 'endval':
                M.y_end = _dyn_steady(M, guess=M.y_end, xv=M.x_end, setys=False)
                ys_print = M.y_end
            else:
                ys_print = _dyn_steady(M, guess=getattr(M, 'y_init', None), xv=getattr(M, 'x_init', None))
                M.y_init = ys_print.copy()
            if 'noprint' not in _dyn_opts(opts):
                _dyn_print_steady(M, ys_print)
        elif kind in ('perfect_foresight_setup', 'simul', 'perfect_foresight_solver'):
            o = _dyn_opts(opts)
            if kind in ('perfect_foresight_setup', 'simul'):
                if 'periods' not in o:
                    _dyn_err('%s needs the periods option, e.g. %s(periods=100);' % (kind, kind), line)
                _dyn_pf_setup(M, int(float(o['periods'])))
            if kind in ('perfect_foresight_solver', 'simul'):
                _dyn_pf_solve(M, maxit=int(float(o.get('maxit', 50))), tol=float(o.get('tolf', 1e-8)), quiet='noprint' in o)
        elif kind == 'rplot':
            _dyn_rplot(M, (opts + ' ' + varlist).strip())
        elif kind == 'check':
            if not hasattr(M, 'ys'):
                _dyn_steady(M)
            _dyn_solve(M)
            _dyn_print_check(M)
        elif kind == 'resid':
            if not hasattr(M, 'ys'):
                ys = np.zeros(len(M.dyn_endo))
            _dyn_steady(M)
            _out('\nResiduals of the static equations: all below 1e-8 at the computed steady state.\n\n')
        elif kind == 'stoch_simul':
            o = _dyn_opts(opts)
            M.options = {'irf': float(o.get('irf', 40)), 'order': float(o.get('order', 1)), 'periods': float(o.get('periods', 0))}
            _dyn_stoch_simul(M, o, varlist)
        elif kind == 'varobs':
            M.varobs = _dyn_names((opts + ' ' + varlist).strip())
            for v in M.varobs:
                if v not in M.endo:
                    _dyn_err("varobs: '%s' is not an endogenous variable" % v, line)
        elif kind == 'estimation':
            _dyn_estimation(M, _dyn_opts(opts), varlist, line)
        elif kind == 'calib_smoother':
            _dyn_calib_smoother(M, _dyn_opts(opts), varlist, line)
        elif kind == 'shock_decomposition':
            _dyn_shock_decomposition(M, _dyn_opts(opts), varlist, line)
        elif kind in ('osr', 'osr_params', 'ramsey_model', 'ramsey_policy', 'discretionary_policy', 'planner_objective', 'evaluate_planner_objective'):
            _dyn_policy_cmd(M, kind, opts, varlist, line)
        elif kind == 'identification':
            _dyn_err("'identification' is not available in this simulator.", line)
        elif kind in ('write_latex_dynamic_model', 'write_latex_static_model', 'model_diagnostics', 'model_info', 'options_'):
            continue
        else:
            _dyn_err("unknown command '%s'" % kind, line)
    _dyn_workspace(M)
    _out('Total computing time : %dh%02dm%02ds\n' % (0, 0, int(_time.time() - t0)))
    return None

_init_ns()


# =====================================================================================
# TABLES: table, readtable, writetable, indexing, sortrows, groupsummary, joins, fitlm with formulas
# =====================================================================================
class MTable(object):
    """columns: list of values with n rows (2-D float/bool ndarray n x k, or MCell n x 1 of char)"""
    __slots__ = ('cols', 'names', 'rownames', 'desc')
    def __init__(self, cols, names, rownames=None, desc=''):
        self.cols = cols
        self.names = names
        self.rownames = rownames
        self.desc = desc
    def height(self):
        if self.cols:
            return _tb_nrows(self.cols[0])
        return len(self.rownames) if self.rownames else 0

class _InNames(object):
    __slots__ = ('names',)
    def __init__(self, names):
        self.names = names

def _tb_nrows(c):
    if type(c) is MCell:
        return c.a.shape[0]
    if type(c) is MTable:
        return c.height()
    if type(c) is np.ndarray:
        return c.shape[0]
    return 1

def _tb_valid_name(s, used):
    n = re.sub(r'\W', '_', _s(s).strip()) or 'Var'
    if not re.match(r'[A-Za-z]', n[0]):
        n = 'x' + n
    n = n[:63]
    base, k = n, 1
    while n in used:
        k += 1
        n = '%s_%d' % (base, k)
    used.add(n)
    return n

def _tb_ascol(v, n=None):
    """MATLAB value -> column value with n rows"""
    t = type(v)
    if t is MCell:
        a = v.a
        if a.ndim == 2 and a.shape[0] == 1 and a.shape[1] != 1 and (n is None or a.shape[1] == n):
            a = a.reshape(-1, 1)
        return MCell(a.reshape(a.shape[0], -1) if a.ndim == 2 else a.reshape(a.shape[0], -1))
    if t is str:
        c = np.empty((1, 1), dtype=object); c[0, 0] = v
        return MCell(c)
    if t is MTable:
        return v
    if t is MSym or t is MStruct:
        raise MError('Table variables of class %s are not supported in this simulator.' % _class(v))
    a = np.asarray(_n(v))
    if a.ndim == 0:
        a = a.reshape(1, 1)
    if a.ndim == 1:
        a = a.reshape(-1, 1)
    if a.shape[0] == 1 and a.shape[1] > 1 and n is not None and a.shape[1] == n:
        a = a.reshape(-1, 1)
    if a.dtype != bool and a.dtype.kind not in 'fc':
        a = a.astype(float)
    return a

def _tb_take(c, idx):
    if type(c) is MCell:
        return MCell(c.a[idx, :])
    if type(c) is MTable:
        return _tb_rows_take(c, idx)
    return c[idx, :]

def _tb_rows_take(T, idx):
    return MTable([_tb_take(c, idx) for c in T.cols], list(T.names), [T.rownames[i] for i in idx] if T.rownames else None, T.desc)

def _tb_row_index(T, k, grow=False):
    n = T.height()
    if k is COLON or (type(k) is str and k == ':'):
        return np.arange(n)
    if type(k) is str or type(k) is MCell:
        if not T.rownames:
            raise MError('Unrecognized row name. The table has no row names.')
        names = [k] if type(k) is str else [_s(x) for x in k.a.ravel(order='F')]
        out = []
        for nm in names:
            if nm not in T.rownames:
                raise MError("Unrecognized row name '%s'." % nm)
            out.append(T.rownames.index(nm))
        return np.array(out, dtype=int)
    a = k if (type(k) is np.ndarray and k.dtype == bool) else (np.array(k) if type(k) in (bool, np.bool_) else np.asarray(_n(k)))
    if a.dtype == bool:
        a = a.ravel(order='F')
        if a.size > n:
            raise MError('Row index exceeds table dimensions.')
        return np.nonzero(a)[0]
    a = a.ravel(order='F').astype(float)
    if np.any(a != np.floor(a)) or np.any(a < 1):
        raise MError('Subscript indices must either be real positive integers or logicals.')
    if a.size and a.max() > n and not grow:
        raise MError('Row index exceeds table dimensions.')
    return a.astype(int) - 1

def _tb_var_index(T, k):
    if k is COLON or (type(k) is str and k == ':'):
        return list(range(len(T.names)))
    if type(k) is str:
        if k not in T.names:
            raise MError("Unrecognized table variable name '%s'." % k)
        return [T.names.index(k)]
    if type(k) is MCell:
        out = []
        for x in k.a.ravel(order='F'):
            out.extend(_tb_var_index(T, _s(x)))
        return out
    a = k if (type(k) is np.ndarray and k.dtype == bool) else np.asarray(_n(k))
    if a.dtype == bool:
        return [int(i) for i in np.nonzero(a.ravel(order='F'))[0]]
    a = a.ravel(order='F')
    if a.size and (a.max() > len(T.names) or a.min() < 1):
        raise MError('Variable index exceeds table dimensions.')
    return [int(v) - 1 for v in a]

def _tb_cell(c, i):
    """display string of row i of column c"""
    if type(c) is MCell:
        v = c.a[i, 0]
        if type(v) is str:
            return "{'%s'}" % v
        return _summ(v, True) if not isinstance(v, (float, int)) else _g(float(v), 5)
    if type(c) is MTable:
        return '1×%d table' % len(c.names)
    row = c[i]
    if c.dtype == bool:
        return '  '.join('true' if v else 'false' for v in row)
    out = []
    for v in row:
        if type(v) is complex or isinstance(v, np.complexfloating):
            out.append('%s%+gi' % (_g(v.real, 5), v.imag))
        elif np.isnan(v):
            out.append('NaN')
        elif np.isinf(v):
            out.append('Inf' if v > 0 else '-Inf')
        elif v == int(v) and abs(v) < 1e15:
            out.append('%d' % int(v))
        else:
            out.append(_g(float(v), 5))
    return '    '.join(out)

def _tb_disp_body(T, maxrows=200):
    n = T.height()
    shown = min(n, maxrows)
    cols = []
    if T.rownames:
        w = max([len(r) for r in T.rownames[:shown]] + [0])
        cols.append(('', [T.rownames[i] for i in range(shown)], w, 'l'))
    for nm, c in zip(T.names, T.cols):
        vals = [_tb_cell(c, i) for i in range(shown)]
        w = max([len(nm)] + [len(v) for v in vals])
        cols.append((nm, vals, w, 'c'))
    head = '    ' + '    '.join(nm.center(w) for nm, _, w, _a in cols)
    under = '    ' + '    '.join((('_' * len(nm)) if nm else '').center(w) for nm, _, w, _a in cols)
    lines = [head.rstrip(), under.rstrip(), '']
    for i in range(shown):
        lines.append('    ' + '    '.join((v[i].ljust(w) if a == 'l' else v[i].center(w)) for nm, v, w, a in cols))
    if shown < n:
        lines.append('    ... (%d more rows)' % (n - shown))
    return '\n'.join(lines) + '\n'

def _tb_dispstr(name, T):
    n, k = T.height(), len(T.names)
    if k == 0:
        return '%s =\n\n  %d×0 empty table\n\n' % (name, n)
    return '%s =\n\n  %d×%d table\n\n%s\n' % (name, n, k, _tb_disp_body(T))

# ---- hooks
_dispstr_tb0 = _dispstr
def _dispstr(name, x):
    if type(x) is MTable:
        return _tb_dispstr(name, x)
    return _dispstr_tb0(name, x)

_body_tb0 = _body
def _body(x):
    if type(x) is MTable:
        return _tb_disp_body(x)
    return _body_tb0(x)

def _tb_size(T):
    return (T.height(), len(T.names))

_shape_tb0 = _shape
def _shape(x):
    if type(x) is MTable:
        return _tb_size(x)
    return _shape_tb0(x)

_class_tb0 = _class
def _class(x):
    if type(x) is MTable:
        return 'table'
    return _class_tb0(x)

_summ_tb0 = _summ
def _summ(v, inner=False):
    if type(v) is MTable:
        return ('%s table' if inner else '[%s table]') % _szstr(_tb_size(v))
    return _summ_tb0(v, inner)

_cell_item_tb0 = _cell_item
def _cell_item(v):
    if type(v) is MTable:
        return '{%s table}' % _szstr(_tb_size(v))
    return _cell_item_tb0(v)

_ws_value_tb0 = _ws_value
def _ws_value(v):
    if type(v) is MTable:
        return '%s table' % _szstr(_tb_size(v))
    return _ws_value_tb0(v)

_bytes_tb0 = _bytes
def _bytes(v):
    if type(v) is MTable:
        return sum(_bytes(c) for c in v.cols) + 100
    return _bytes_tb0(v)

_cp_tb0 = _cp
def _cp(x):
    if type(x) is MTable:
        return MTable([_cp(c) for c in x.cols], list(x.names), list(x.rownames) if x.rownames else None, x.desc)
    return _cp_tb0(x)

def _tb_props(T):
    vn = np.empty((1, len(T.names)), dtype=object)
    for i, nm in enumerate(T.names):
        vn[0, i] = nm
    rn = np.empty((len(T.rownames) if T.rownames else 0, 1), dtype=object)
    for i, nm in enumerate(T.rownames or []):
        rn[i, 0] = nm
    return MStruct({'Description': T.desc, 'VariableNames': MCell(vn), 'RowNames': MCell(rn) if T.rownames else MCell(np.empty((0, 0), dtype=object)),
                    'DimensionNames': MCell(np.array([['Row', 'Variables']], dtype=object))})

def _tb_getcol(c):
    if type(c) is MCell:
        return c
    if type(c) is np.ndarray and c.shape[1] == 1 and c.shape[0] == 1:
        v = c[0, 0]
        return bool(v) if c.dtype == bool else (complex(v) if c.dtype.kind == 'c' else float(v))
    return c

_fld_tb0 = _fld
def _fld(S, name):
    if type(S) is MTable:
        nm = name if type(name) is str else _s(name)
        if nm == 'Properties':
            return _tb_props(S)
        if nm in S.names:
            return _tb_getcol(S.cols[S.names.index(nm)])
        if nm == 'Row' and S.rownames:
            return _tb_props(S).f['RowNames']
        raise MError("Unrecognized table variable name '%s'." % nm)
    return _fld_tb0(S, name)

_idx_tb0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MTable:
        if type(args) is not list:
            args = args(A)
        if len(args) != 2:
            raise MError('Subscripting into a table using one subscript (as in t(i)) is not supported. Specify a row subscript and a variable subscript, as in t(rows,vars).')
        ri = _tb_row_index(A, args[0])
        vi = _tb_var_index(A, args[1])
        return MTable([_tb_take(A.cols[j], ri) for j in vi], [A.names[j] for j in vi], [A.rownames[i] for i in ri] if A.rownames else None, A.desc)
    return _idx_tb0(A, args, nargout)

_bix_tb0 = _bix
def _bix(A, args):
    if type(A) is MTable:
        if type(args) is not list:
            args = args(A)
        if len(args) != 2:
            raise MError('Subscripting into a table using one subscript is not supported. Specify a row subscript and a variable subscript, as in t{rows,vars}.')
        ri = _tb_row_index(A, args[0])
        vi = _tb_var_index(A, args[1])
        parts = [_tb_take(A.cols[j], ri) for j in vi]
        if any(type(p) is MCell for p in parts):
            if not all(type(p) is MCell for p in parts):
                raise MError('Unable to concatenate the specified table variables.')
            out = MCell(np.hstack([p.a for p in parts])) if parts else MCell(np.empty((0, 0), dtype=object))
            if out.a.size == 1:
                return out.a[0, 0]
            return out
        if not parts:
            return np.zeros((len(ri), 0))
        r = np.hstack(parts)
        if r.size == 1:
            v = r[0, 0]
            return bool(v) if r.dtype == bool else float(v) if r.dtype.kind != 'c' else complex(v)
        return r
    return _bix_tb0(A, args)

_csl_tb0 = _csl
def _csl(C, args):
    if type(C) is MTable:
        return [_bix(C, args)]
    return _csl_tb0(C, args)

def _tb_setcol(T, name, rhs):
    n = T.height()
    col = _tb_ascol(rhs, n if T.names else None)
    m = _tb_nrows(col)
    if T.names and m != n:
        if m == 1 and type(col) is np.ndarray:
            col = np.repeat(col, n, axis=0)
        elif m == 1 and type(col) is MCell:
            col = MCell(np.repeat(col.a, n, axis=0))
        else:
            raise MError('To assign to or create a variable in a table, the number of rows must match the height of the table.')
    if name in T.names:
        T.cols[T.names.index(name)] = col
    else:
        if not re.match(r'^[A-Za-z]\w*$', name):
            raise MError("'%s' is not a valid table variable name." % name)
        T.cols.append(col)
        T.names.append(name)
    return T

_setv_tb0 = _setv
def _setv(cur, own, path, rhs):
    if type(cur) is MTable:
        T = cur if own else _cp(cur)
        kind, arg = path[0]
        rest = path[1:]
        if kind == '.':
            name = arg if type(arg) is str else _s(arg)
            if name == 'Properties':
                P = _setv(_tb_props(T), True, rest, rhs) if rest else rhs
                if type(P) is not MStruct:
                    raise MError('Invalid assignment to table properties.')
                vn = P.f.get('VariableNames')
                if type(vn) is MCell:
                    new = [_s(x) for x in vn.a.ravel(order='F')]
                    if len(new) != len(T.names):
                        raise MError('The VariableNames property must contain one name for each variable in the table.')
                    if len(set(new)) != len(new):
                        raise MError('Duplicate table variable name.')
                    T.names = new
                rn = P.f.get('RowNames')
                if type(rn) is MCell and rn.a.size:
                    T.rownames = [_s(x) for x in rn.a.ravel(order='F')]
                    if len(T.rownames) != T.height():
                        raise MError('The RowNames property must contain one name for each row in the table.')
                elif type(rn) is MCell:
                    T.rownames = None
                T.desc = _s(P.f.get('Description', '')) if type(P.f.get('Description', '')) is str else T.desc
                return T
            if not rest:
                if type(rhs) is np.ndarray and rhs.size == 0 and name in T.names and rhs.dtype != object:
                    j = T.names.index(name)
                    del T.cols[j]; del T.names[j]
                    return T
                return _tb_setcol(T, name, rhs)
            if name not in T.names:
                raise MError("Unrecognized table variable name '%s'." % name)
            j = T.names.index(name)
            newc = _setv(T.cols[j], True, rest, rhs)
            return _tb_setcol(T, name, newc)
        if kind in ('()', '{}'):
            args = arg(T) if (callable(arg) and type(arg) is not list) else arg
            if rest:
                raise MError('Invalid table assignment.')
            if len(args) != 2:
                raise MError('Table assignment requires a row subscript and a variable subscript.')
            ri = _tb_row_index(T, args[0], grow=True)
            vi = _tb_var_index(T, args[1])
            if kind == '()' and type(rhs) is np.ndarray and rhs.size == 0 and rhs.dtype != object:
                if args[1] is COLON or (type(args[1]) is str and args[1] == ':'):
                    keep = np.setdiff1d(np.arange(T.height()), ri)
                    return _tb_rows_take(T, keep)
                if args[0] is COLON:
                    keep = [j for j in range(len(T.names)) if j not in vi]
                    return MTable([T.cols[j] for j in keep], [T.names[j] for j in keep], T.rownames, T.desc)
                raise MError('Deleting table elements requires a colon for either rows or variables.')
            if type(rhs) is MTable:
                vals = rhs.cols
            elif type(rhs) is MCell and kind == '()':
                A_ = rhs.a if rhs.a.ndim == 2 else rhs.a.reshape(1, -1)
                if A_.shape[1] != len(vi):
                    raise MError('The right-hand side must have one column for each table variable being assigned.')
                vals = []
                for j_ in range(len(vi)):
                    colv = A_[:, j_]
                    if all(type(x) is str for x in colv):
                        vals.append(MCell(colv.reshape(-1, 1)))
                    else:
                        vals.append(np.array([_f(x) for x in colv], dtype=float).reshape(-1, 1))
            elif len(vi) == 1:
                vals = [rhs]
            else:
                a = np.asarray(_n(rhs), dtype=float)
                if a.ndim < 2:
                    a = a.reshape(1, -1)
                vals = [a[:, k:k + 1] for k in range(a.shape[1])] if a.shape[1] == len(vi) else [a] * len(vi)
            n = T.height()
            grow = int(ri.max()) + 1 if ri.size else n
            for j, v in zip(vi, vals):
                c = T.cols[j]
                if type(c) is MCell:
                    vv = v.a if type(v) is MCell else np.array([[v]], dtype=object)
                    A_ = c.a
                    if grow > n:
                        A_ = np.vstack([A_, np.array([[''] * A_.shape[1]] * (grow - n), dtype=object)])
                    A_ = A_.copy()
                    vv = vv.reshape(-1, 1) if vv.size == len(ri) else np.repeat(vv.reshape(1, -1)[:, :1], len(ri), axis=0)
                    A_[ri, :] = vv
                    T.cols[j] = MCell(A_)
                else:
                    a = np.asarray(_n(v), dtype=c.dtype if c.dtype.kind in 'fc' else float)
                    C_ = c.astype(float) if c.dtype == bool and a.dtype != bool else c
                    if grow > n:
                        C_ = np.vstack([C_, np.full((grow - n, C_.shape[1]), np.nan)])
                    C_ = C_.copy()
                    C_[ri, :] = a.reshape(-1, C_.shape[1]) if a.size == len(ri) * C_.shape[1] else a.reshape(-1)[0]
                    T.cols[j] = C_
            if grow > n:
                for j in range(len(T.cols)):
                    if j in vi:
                        continue
                    c = T.cols[j]
                    if type(c) is MCell:
                        T.cols[j] = MCell(np.vstack([c.a, np.array([[''] * c.a.shape[1]] * (grow - n), dtype=object)]))
                    else:
                        T.cols[j] = np.vstack([c.astype(float), np.full((grow - n, c.shape[1]), np.nan)])
                if T.rownames:
                    T.rownames += ['Row%d' % (i + 1) for i in range(n, grow)]
            return T
    return _setv_tb0(cur, own, path, rhs)

_assign_val_tb0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) is MTable:
        return _setv(A, own, [('()', args)], rhs)
    return _assign_val_tb0(A, args, rhs, own)

def _tb_cat(items, vertical):
    tabs = [x for x in items if not (type(x) is np.ndarray and x.size == 0)]
    if not all(type(x) is MTable for x in tabs):
        raise MError('All input arguments must be tables.')
    if not tabs:
        return MTable([], [])
    if vertical:
        T0 = tabs[0]
        cols = []
        for j, nm in enumerate(T0.names):
            parts = []
            for T in tabs:
                if sorted(T.names) != sorted(T0.names):
                    raise MError('All tables being vertically concatenated must have the same variable names.')
                parts.append(T.cols[T.names.index(nm)])
            if all(type(p) is MCell for p in parts):
                cols.append(MCell(np.vstack([p.a for p in parts])))
            elif any(type(p) is MCell for p in parts):
                raise MError("Cannot concatenate the table variable '%s' because it has different types in different tables." % nm)
            else:
                cols.append(np.vstack(parts))
        rn = None
        if all(T.rownames for T in tabs):
            rn = [r for T in tabs for r in T.rownames]
        return MTable(cols, list(T0.names), rn, T0.desc)
    n = tabs[0].height()
    cols, names = [], []
    for T in tabs:
        if T.height() != n:
            raise MError('All tables being horizontally concatenated must have the same number of rows.')
        for nm, c in zip(T.names, T.cols):
            if nm in names:
                raise MError("Duplicate table variable name: '%s'." % nm)
            names.append(nm); cols.append(c)
    return MTable(cols, names, tabs[0].rownames, tabs[0].desc)

_hcat_tb0 = _hcat
def _hcat(items):
    if any(type(x) is MTable for x in items):
        return _tb_cat(items, False)
    return _hcat_tb0(items)
_vcat_tb0 = _vcat
def _vcat(items):
    if any(type(x) is MTable for x in items):
        return _tb_cat(items, True)
    return _vcat_tb0(items)

_var_json_tb0 = var_json
def var_json(name, maxr=1000, maxc=200):
    v = _BASE.get(name)
    if type(v) is MTable:
        n = v.height()
        shown = min(n, maxr)
        rows = [[_tb_cell(c, i).replace("{'", '').replace("'}", '') for c in v.cols] for i in range(shown)]
        return json.dumps({'kind': 'table', 'rows': rows, 'shape': [n, len(v.names)], 'colnames': list(v.names),
                           'rownames': (v.rownames[:shown] if v.rownames else None), 'truncated': n > maxr})
    return _var_json_tb0(name, maxr, maxc)

# ---- construction and conversion
def _tb_opts(args):
    pos, opts = [], {}
    i = 0
    keys = ('variablenames', 'rownames', 'description', 'readvariablenames', 'delimiter', 'readrownames', 'writerownames', 'writevariablenames', 'filetype', 'numheaderlines', 'size', 'variabletypes')
    while i < len(args):
        a = args[i]
        if type(a) is str and _s(a).lower() in keys and i + 1 < len(args):
            opts[_s(a).lower()] = args[i + 1]
            i += 2
            continue
        pos.append(a)
        i += 1
    return pos, opts

def _cellstrs(v):
    if type(v) is str:
        return [v]
    if type(v) is MCell:
        return [_s(x) for x in v.a.ravel(order='F')]
    raise MError('Names must be a cell array of character vectors.')

@bi('table')
def _b_table(*a, nargout=1):
    inn = None
    if a and type(a[-1]) is _InNames:
        inn = a[-1].names
        a = a[:-1]
    pos, opts = _tb_opts(list(a))
    cols, names = [], []
    used = set()
    for k, v in enumerate(pos):
        if type(v) is MTable:
            raise MError('Table variables of class table are not supported in this simulator.')
        c = _tb_ascol(v)
        cols.append(c)
        nm = inn[k] if inn and k < len(inn) and inn[k] else 'Var%d' % (k + 1)
        names.append(_tb_valid_name(nm, used))
    if cols:
        n = _tb_nrows(cols[0])
        for nm, c in zip(names, cols):
            if _tb_nrows(c) != n:
                raise MError('All table variables must have the same number of rows.')
    if 'variablenames' in opts:
        vn = _cellstrs(opts['variablenames'])
        if len(vn) != len(cols):
            raise MError('The VariableNames property must contain one name for each variable in the table.')
        names = vn
    rn = _cellstrs(opts['rownames']) if 'rownames' in opts else None
    if 'size' in opts:
        sz = [int(x) for x in _flat(opts['size'])]
        types = _cellstrs(opts.get('variabletypes', MCell(np.array([['double'] * sz[1]], dtype=object))))
        cols = [MCell(np.array([[''] for _ in range(sz[0])], dtype=object).reshape(sz[0], 1)) if t in ('cell', 'string', 'char') else np.zeros((sz[0], 1)) for t in types]
        names = _cellstrs(opts['variablenames']) if 'variablenames' in opts else ['Var%d' % (k + 1) for k in range(sz[1])]
    return MTable(cols, names, rn, _s(opts.get('description', '')) if type(opts.get('description', '')) is str else '')

@bi('array2table')
def _b_array2table(A, *a, nargout=1):
    pos, opts = _tb_opts(list(a))
    X = A.a if type(A) is MCell else np.asarray(_n(A))
    if X.ndim == 1:
        X = X.reshape(1, -1)
    if type(A) is MCell:
        cols = [MCell(X[:, j:j + 1]) for j in range(X.shape[1])]
    else:
        X = X.astype(float) if X.dtype.kind not in 'fcb' else X
        cols = [X[:, j:j + 1].copy() for j in range(X.shape[1])]
    names = _cellstrs(opts['variablenames']) if 'variablenames' in opts else ['A%d' % (j + 1) for j in range(X.shape[1])]
    if len(names) != len(cols):
        raise MError('The VariableNames property must contain one name for each variable in the table.')
    rn = _cellstrs(opts['rownames']) if 'rownames' in opts else None
    return MTable(cols, names, rn)
_BI['cell2table'] = _b_array2table

@bi('struct2table')
def _b_struct2table(S, *a, nargout=1):
    if type(S) is MStruct:
        names = list(S.f.keys())
        cols = [_tb_ascol(S.f[k]) for k in names]
        if len(set(_tb_nrows(c) for c in cols)) > 1:
            cols = [_tb_ascol(MCell(np.array([[S.f[k]]], dtype=object))) for k in names]
        return MTable(cols, names)
    if type(S) is MStructArr:
        els = list(S.a.ravel(order='F'))
        names = list(S.fields)
        cols = []
        for k in names:
            vals = [e.f[k] for e in els]
            if all(isinstance(v, (float, int, bool)) for v in vals):
                cols.append(np.array(vals, dtype=float).reshape(-1, 1))
            else:
                cols.append(MCell(np.array(vals, dtype=object).reshape(-1, 1)))
        return MTable(cols, names)
    raise MError('Input must be a scalar struct or struct array.')

@bi('table2array')
def _b_table2array(T, nargout=1):
    return _bix(T, [COLON, COLON])

@bi('table2cell')
def _b_table2cell(T, nargout=1):
    n = T.height()
    out = np.empty((n, len(T.cols)), dtype=object)
    for j, c in enumerate(T.cols):
        for i in range(n):
            out[i, j] = c.a[i, 0] if type(c) is MCell else _tb_getcol(c[i:i + 1, :])
    return MCell(out)

@bi('table2struct')
def _b_table2struct(T, *a, nargout=1):
    scalar = len(a) >= 2 and _s(a[0]).lower() == 'toscalar' and _t(a[1])
    if scalar:
        return MStruct({nm: _tb_getcol(c) for nm, c in zip(T.names, T.cols)})
    n = T.height()
    els = np.empty((n, 1), dtype=object)
    for i in range(n):
        els[i, 0] = MStruct({nm: (c.a[i, 0] if type(c) is MCell else _tb_getcol(c[i:i + 1, :])) for nm, c in zip(T.names, T.cols)})
    return MStructArr(els, list(T.names))

@bi('istable')
def _b_istable(x, nargout=1):
    return type(x) is MTable

@bi('height')
def _b_height(T, nargout=1):
    return float(T.height()) if type(T) is MTable else float(_shape(T)[0])

@bi('width')
def _b_width(T, nargout=1):
    return float(len(T.names)) if type(T) is MTable else float(_shape(T)[1])

def _tb_only(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and type(a[0]) is MTable:
            return fn(*a, nargout=nargout)
        if base is None:
            raise MError('%s: first input must be a table.' % name)
        return base(*a, nargout=nargout)
    _BI[name] = w

_tb_only('head', lambda T, k=8.0, nargout=1: _tb_rows_take(T, np.arange(min(int(_f(k)), T.height()))))
_tb_only('tail', lambda T, k=8.0, nargout=1: _tb_rows_take(T, np.arange(max(0, T.height() - int(_f(k))), T.height())))

def _tb_sortrows(T, *a, nargout=1):
    vars_, dirs = None, None
    a = list(a)
    if a and not (type(a[0]) is str and _s(a[0]).lower() in ('ascend', 'descend')):
        v = a.pop(0)
        if type(v) is str or type(v) is MCell:
            vars_ = _tb_var_index(T, v)
            dirs = ['ascend'] * len(vars_)
        else:
            vv = [int(x) for x in _flat(v)]
            vars_ = [abs(x) - 1 for x in vv]
            dirs = ['descend' if x < 0 else 'ascend' for x in vv]
    if vars_ is None:
        vars_ = list(range(len(T.names)))
        dirs = ['ascend'] * len(vars_)
    if a:
        d = a.pop(0)
        dl = [x.lower() for x in _cellstrs(d)]
        dirs = dl * len(vars_) if len(dl) == 1 else dl
    n = T.height()
    order = np.arange(n)
    for j, d in reversed(list(zip(vars_, dirs))):
        c = T.cols[j]
        if type(c) is MCell:
            keys = [str(c.a[i, 0]) for i in order]
            idx = sorted(range(len(order)), key=lambda i: keys[i], reverse=(d == 'descend'))
        else:
            vals = c[order, 0].astype(float)
            if d == 'descend':
                idx = np.argsort(-np.where(np.isnan(vals), np.inf, vals), kind='stable')
            else:
                idx = np.argsort(np.where(np.isnan(vals), np.inf, vals), kind='stable')
        order = order[np.asarray(idx, dtype=int)]
    out = _tb_rows_take(T, order)
    return (out, _r((order + 1).astype(float).reshape(-1, 1))) if nargout >= 2 else out
_tb_only('sortrows', _tb_sortrows)

def _tb_numcol(c, name):
    if type(c) is MCell:
        raise MError("Variable '%s' is not numeric." % name)
    return c.astype(float)

def _tb_summary(T, nargout=0):
    lines = ['', '%sVariables:' % ('Description:  %s\n\n' % T.desc if T.desc else ''), '']
    for nm, c in zip(T.names, T.cols):
        if type(c) is MCell:
            lines.append('    %s: %d×1 cell array of character vectors' % (nm, c.a.shape[0]))
            lines.append('')
            continue
        lines.append('    %s: %d×%d %s' % (nm, c.shape[0], c.shape[1], 'logical' if c.dtype == bool else 'double'))
        lines.append('')
        lines.append('        Values:')
        lines.append('')
        x = c.astype(float).ravel()
        ok = x[~np.isnan(x)]
        stats = [('Min', np.min(ok) if ok.size else np.nan), ('Median', np.median(ok) if ok.size else np.nan), ('Max', np.max(ok) if ok.size else np.nan)]
        for k, v in stats:
            lines.append('            %-10s %s' % (k, _g(float(v), 5)))
        miss = int(np.isnan(x).sum())
        if miss:
            lines.append('            %-10s %d' % ('NumMissing', miss))
        lines.append('')
    _out('\n'.join(lines) + '\n')
    return None
_tb_only('summary', _tb_summary)

_GS_FUN = {'mean': np.nanmean, 'sum': np.nansum, 'median': np.nanmedian, 'min': np.nanmin, 'max': np.nanmax,
           'std': lambda x: np.nanstd(x, ddof=1) if np.sum(~np.isnan(x)) > 1 else (0.0 if np.sum(~np.isnan(x)) == 1 else np.nan),
           'var': lambda x: np.nanvar(x, ddof=1) if np.sum(~np.isnan(x)) > 1 else (0.0 if np.sum(~np.isnan(x)) == 1 else np.nan),
           'range': lambda x: np.nanmax(x) - np.nanmin(x), 'nnz': lambda x: float(np.count_nonzero(np.nan_to_num(x))),
           'numunique': lambda x: float(np.unique(x[~np.isnan(x)]).size), 'nummissing': lambda x: float(np.isnan(x).sum())}

def _tb_groups(T, gvars):
    """list of (key tuple, row indices) in sorted order"""
    gi = _tb_var_index(T, gvars) if gvars is not None else []
    n = T.height()
    keys = []
    for i in range(n):
        k = []
        for j in gi:
            c = T.cols[j]
            k.append(str(c.a[i, 0]) if type(c) is MCell else float(c[i, 0]))
        keys.append(tuple(k))
    uniq = sorted(set(keys), key=lambda k: tuple((0, v) if isinstance(v, float) else (1, v) for v in k))
    groups = [(k, np.array([i for i in range(n) if keys[i] == k], dtype=int)) for k in uniq]
    return gi, groups

@bi('groupsummary')
def _b_groupsummary(T, gvars, *a, nargout=1):
    a = list(a)
    methods = ['count']
    dvars = None
    if a:
        m = a.pop(0)
        methods = [x.lower() for x in _cellstrs(m)] if (type(m) is str or type(m) is MCell) else ['fun']
        mfun = m if not (type(m) is str or type(m) is MCell) else None
    if a:
        dvars = a.pop(0)
    gi, groups = _tb_groups(T, gvars)
    di = _tb_var_index(T, dvars) if dvars is not None else [j for j in range(len(T.names)) if j not in gi and type(T.cols[j]) is not MCell]
    if methods == ['all']:
        methods = ['mean', 'sum', 'min', 'max', 'range', 'median', 'mode', 'var', 'std', 'nummissing', 'nnz', 'numunique']
    cols, names = [], []
    for j_, j in enumerate(gi):
        c = T.cols[j]
        if type(c) is MCell:
            cols.append(MCell(np.array([[k[j_]] for k, _ in groups], dtype=object).reshape(-1, 1)))
        else:
            cols.append(np.array([[k[j_]] for k, _ in groups], dtype=float))
        names.append(T.names[j])
    cols.append(np.array([[float(len(ix))] for _, ix in groups]))
    names.append('GroupCount')
    for m in methods:
        if m == 'count':
            continue
        for j in di:
            x = _tb_numcol(T.cols[j], T.names[j])
            if m == 'fun':
                vals = [_f(mfun(_r(x[ix]))) for _, ix in groups]
                nm = 'fun1_' + T.names[j]
            elif m == 'mode':
                vals = []
                for _, ix in groups:
                    xv = x[ix, 0]; xv = xv[~np.isnan(xv)]
                    if xv.size:
                        u, cnt = np.unique(xv, return_counts=True); vals.append(u[np.argmax(cnt)])
                    else:
                        vals.append(np.nan)
                nm = 'mode_' + T.names[j]
            else:
                if m not in _GS_FUN:
                    raise MError("groupsummary: method '%s' is not supported in this simulator." % m)
                with np.errstate(all='ignore'):
                    vals = [float(_GS_FUN[m](x[ix, 0])) if ix.size else np.nan for _, ix in groups]
                nm = '%s_%s' % (m, T.names[j])
            cols.append(np.array(vals, dtype=float).reshape(-1, 1))
            names.append(nm)
    return MTable(cols, names)

@bi('varfun')
def _b_varfun(f, T, *a, nargout=1):
    pos, opts = {}, {}
    for i in range(0, len(a) - 1, 2):
        opts[_s(a[i]).lower()] = a[i + 1]
    fname = getattr(f, 'name', None) or 'Fun'
    if type(f) is MFunc:
        m = re.match(r'^@([A-Za-z]\w*)$', f.src or '')
        fname = m.group(1) if m else 'Fun'
    vi = _tb_var_index(T, opts['inputvariables']) if 'inputvariables' in opts else list(range(len(T.names)))
    if 'groupingvariables' in opts:
        gi, groups = _tb_groups(T, opts['groupingvariables'])
        vi = [j for j in vi if j not in gi]
        cols, names = [], []
        for j_, j in enumerate(gi):
            c = T.cols[j]
            cols.append(MCell(np.array([[k[j_]] for k, _ in groups], dtype=object).reshape(-1, 1)) if type(c) is MCell else np.array([[k[j_]] for k, _ in groups], dtype=float))
            names.append(T.names[j])
        cols.append(np.array([[float(len(ix))] for _, ix in groups])); names.append('GroupCount')
        for j in vi:
            cols.append(np.array([[_f(f(_r(T.cols[j][ix]) if type(T.cols[j]) is not MCell else MCell(T.cols[j].a[ix]), nargout=1))] for _, ix in groups]))
            names.append('%s_%s' % (fname, T.names[j]))
        return MTable(cols, names)
    cols, names = [], []
    for j in vi:
        c = T.cols[j]
        r = f(_r(c) if type(c) is not MCell else c, nargout=1)
        cols.append(_tb_ascol(r))
        names.append('%s_%s' % (fname, T.names[j]))
    return MTable(cols, names)

@bi('addvars')
def _b_addvars(T, *a, nargout=1):
    a = list(a)
    newnames = None
    vals = []
    i = 0
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() in ('newvariablenames', 'before', 'after'):
            if _s(a[i]).lower() == 'newvariablenames':
                newnames = _cellstrs(a[i + 1])
            i += 2; continue
        vals.append(a[i]); i += 1
    T2 = _cp(T)
    used = set(T2.names)
    for k, v in enumerate(vals):
        nm = newnames[k] if newnames and k < len(newnames) else _tb_valid_name('Var%d' % (len(T2.names) + 1), used)
        _tb_setcol(T2, nm, v)
    return T2

@bi('removevars')
def _b_removevars(T, vars_, nargout=1):
    drop = set(_tb_var_index(T, vars_))
    keep = [j for j in range(len(T.names)) if j not in drop]
    return MTable([T.cols[j] for j in keep], [T.names[j] for j in keep], T.rownames, T.desc)

@bi('renamevars')
def _b_renamevars(T, old, new, nargout=1):
    T2 = _cp(T)
    for o, n_ in zip(_tb_var_index(T, old), _cellstrs(new)):
        T2.names[o] = n_
    return T2

@bi('rmmissing')
def _b_rmmissing(x, *a, nargout=1):
    if type(x) is MTable:
        n = x.height()
        bad = np.zeros(n, dtype=bool)
        for c in x.cols:
            if type(c) is MCell:
                bad |= np.array([(type(v) is str and v == '') for v in c.a[:, 0]])
            elif c.dtype.kind == 'f':
                bad |= np.isnan(c).any(axis=1)
        out = _tb_rows_take(x, np.nonzero(~bad)[0])
        return (out, _r(bad.reshape(-1, 1))) if nargout >= 2 else out
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 2 and (X.shape[0] == 1 or X.shape[1] == 1):
        r = X[~np.isnan(X)]
        return _r(r.reshape(X.shape[0] if X.shape[1] == 1 else 1, -1) if X.shape[1] != 1 else r.reshape(-1, 1))
    return _r(X[~np.isnan(X).any(axis=1)])

def _tb_keys(A, B, opts):
    if 'keys' in opts:
        ks = _cellstrs(opts['keys']) if type(opts['keys']) is not np.ndarray else [A.names[int(i) - 1] for i in _flat(opts['keys'])]
    else:
        ks = [nm for nm in A.names if nm in B.names]
    if not ks:
        raise MError('Cannot find a common table variable to use as a key variable.')
    return ks

def _tb_keyrows(T, ks):
    out = []
    for i in range(T.height()):
        k = []
        for nm in ks:
            c = T.cols[T.names.index(nm)]
            k.append(str(c.a[i, 0]) if type(c) is MCell else float(c[i, 0]))
        out.append(tuple(k))
    return out

def _tb_join(A, B, how, opts):
    ks = _tb_keys(A, B, opts)
    ka, kb = _tb_keyrows(A, ks), _tb_keyrows(B, ks)
    pairs = []
    bmap = {}
    for j, k in enumerate(kb):
        bmap.setdefault(k, []).append(j)
    for i, k in enumerate(ka):
        for j in bmap.get(k, [None] if how in ('left', 'outer') else []):
            pairs.append((i, j))
    if how == 'outer':
        seen = set(j for _, j in pairs if j is not None)
        for j in range(len(kb)):
            if j not in seen:
                pairs.append((None, j))
    if how in ('inner', 'left'):
        pairs.sort(key=lambda p: (ka[p[0]] if how == 'inner' else 0, p[0], -1 if p[1] is None else p[1])) if how == 'inner' else None
    def pick(T, c, idx):
        if type(c) is MCell:
            return MCell(np.array([[c.a[i, 0] if i is not None else ''] for i in idx], dtype=object).reshape(-1, 1))
        out = np.full((len(idx), c.shape[1]), np.nan)
        for r, i in enumerate(idx):
            if i is not None:
                out[r] = c[i]
        return out
    ia = [p[0] for p in pairs]
    ib = [p[1] for p in pairs]
    cols, names = [], []
    merge = _t(opts['mergekeys']) if 'mergekeys' in opts else False
    for nm, c in zip(A.names, A.cols):
        if nm in ks and how in ('outer', 'left') and not merge:
            cols.append(pick(A, c, ia)); names.append(nm + '_left')
            continue
        if nm in ks and how == 'outer':
            colA, colB = pick(A, c, ia), pick(B, B.cols[B.names.index(nm)], ib)
            if type(colA) is MCell:
                colA = MCell(np.array([[colA.a[r, 0] if ia[r] is not None else colB.a[r, 0]] for r in range(len(ia))], dtype=object).reshape(-1, 1))
            else:
                colA = np.where(np.isnan(colA), colB, colA)
            cols.append(colA)
        else:
            cols.append(pick(A, c, ia))
        names.append(nm)
    for nm, c in zip(B.names, B.cols):
        if nm in ks and not (how in ('outer', 'left') and not merge):
            continue
        if nm in ks:
            cols.append(pick(B, c, ib)); names.append(nm + '_right')
            continue
        cols.append(pick(B, c, ib))
        names.append(nm if nm not in names else nm + '_right')
    return MTable(cols, names)

@bi('innerjoin')
def _b_innerjoin(A, B, *a, nargout=1):
    _, opts = _tb_opts(list(a))
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    return _tb_join(A, B, 'inner', o)

@bi('outerjoin')
def _b_outerjoin(A, B, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    t = _s(o.get('type', 'full')).lower()
    return _tb_join(A, B, 'left' if t == 'left' else 'outer', o)

@bi('join')
def _b_join(A, B, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    ks = _tb_keys(A, B, o)
    kb = _tb_keyrows(B, ks)
    if len(set(kb)) != len(kb):
        raise MError('The key variables of the right table must have unique values. Use innerjoin or outerjoin instead.')
    o['mergekeys'] = True
    T = _tb_join(A, B, 'left', o)
    for i, nm in enumerate(T.names):
        c = T.cols[i]
    missing = [i for i, k in enumerate(_tb_keyrows(A, ks)) if k not in set(kb)]
    if missing:
        raise MError('The key variables of the left table contain values that are not in the right table.')
    return T

# ---- file input / output
def _tb_parse_num(s):
    s = s.strip()
    if s == '' or s.lower() in ('nan', 'na', 'n/a', '.'):
        return np.nan
    try:
        return float(s.replace(',', '')) if re.match(r'^[+-]?[\d,]*\.?\d*([eE][+-]?\d+)?$', s) and any(ch.isdigit() for ch in s) else float(s)
    except ValueError:
        if s.lower() in ('inf', '+inf'):
            return np.inf
        if s.lower() == '-inf':
            return -np.inf
        raise

@bi('readtable')
def _b_readtable(fname, *a, nargout=1):
    import csv, io
    _, opts = _tb_opts(list(a))
    name = _s(fname)
    if re.search(r'\.(xlsx|xls|xlsm)$', name, flags=re.I):
        raise MError('readtable: Excel files are not supported in this simulator. Save the sheet as CSV and read that file instead.')
    text = _fs_read_text(name)
    if text.startswith('﻿'):
        text = text[1:]
    delim = opts.get('delimiter')
    if delim is not None:
        delim = {'comma': ',', 'tab': '\t', 'semi': ';', 'space': ' ', '\\t': '\t'}.get(_s(delim).lower(), _s(delim))
    else:
        sample = '\n'.join(text.splitlines()[:20])
        cands = [',', '\t', ';', '|']
        counts = {d: min([l.count(d) for l in sample.splitlines() if l.strip()] or [0]) for d in cands}
        best = max(cands, key=lambda d: counts[d])
        delim = best if counts[best] > 0 else None
    lines = [l for l in text.splitlines()]
    skip = int(_f(opts['numheaderlines'])) if 'numheaderlines' in opts else 0
    lines = lines[skip:]
    lines = [l for l in lines if l.strip() != '']
    if delim is None:
        rows = [l.split() for l in lines]
    else:
        rows = list(csv.reader(io.StringIO('\n'.join(lines)), delimiter=delim, skipinitialspace=True))
    if not rows:
        return MTable([], [])
    readnames = _t(opts['readvariablenames']) if 'readvariablenames' in opts else None
    def isnum(s):
        try:
            _tb_parse_num(s)
            return True
        except ValueError:
            return False
    if readnames is None:
        first = rows[0]
        rest = rows[1:4]
        readnames = (not all(isnum(x) for x in first if x.strip() != '')) and (not rest or any(isnum(x) for r in rest for x in r))
        if rest and all(not isnum(x) for x in first) and all(all(not isnum(x) for x in r) for r in rest):
            readnames = True
    ncol = max(len(r) for r in rows)
    used = set()
    if readnames:
        header = rows[0] + [''] * (ncol - len(rows[0]))
        names = [_tb_valid_name(h if h.strip() else 'Var%d' % (j + 1), used) for j, h in enumerate(header)]
        body = rows[1:]
    else:
        names = [_tb_valid_name('Var%d' % (j + 1), used) for j in range(ncol)]
        body = rows
    body = [r + [''] * (ncol - len(r)) for r in body]
    cols = []
    for j in range(ncol):
        vals = [r[j] for r in body]
        nums = []
        ok = True
        for v in vals:
            try:
                nums.append(_tb_parse_num(v))
            except ValueError:
                ok = False
                break
        if ok and not all(v.strip() == '' for v in vals) or (ok and not vals):
            cols.append(np.array(nums, dtype=float).reshape(-1, 1))
        else:
            cols.append(MCell(np.array([[v.strip()] for v in vals], dtype=object).reshape(-1, 1)))
    rn = None
    if 'readrownames' in opts and _t(opts['readrownames']) and cols:
        c0 = cols.pop(0); names.pop(0)
        rn = [str(c0.a[i, 0]) if type(c0) is MCell else _g(float(c0[i, 0]), 15) for i in range(_tb_nrows(c0))]
    return MTable(cols, names, rn)

@bi('writetable')
def _b_writetable(T, fname=None, *a, nargout=1):
    _, opts = _tb_opts(list(a))
    name = _s(fname) if fname is not None else 'table.txt'
    delim = opts.get('delimiter', ',')
    delim = {'comma': ',', 'tab': '\t', 'semi': ';', 'space': ' '}.get(_s(delim).lower(), _s(delim))
    wnames = _t(opts['writevariablenames']) if 'writevariablenames' in opts else True
    wrows = _t(opts['writerownames']) if 'writerownames' in opts else False
    def q(s):
        s = str(s)
        return '"' + s.replace('"', '""') + '"' if (delim in s or '"' in s or '\n' in s) else s
    out = []
    head = []
    if wrows and T.rownames:
        head.append('Row')
    for nm, c in zip(T.names, T.cols):
        k = 1 if type(c) is MCell else c.shape[1]
        head.extend([nm] if k == 1 else ['%s_%d' % (nm, i + 1) for i in range(k)])
    if wnames:
        out.append(delim.join(q(h) for h in head))
    for i in range(T.height()):
        row = []
        if wrows and T.rownames:
            row.append(q(T.rownames[i]))
        for c in T.cols:
            if type(c) is MCell:
                row.append(q(c.a[i, 0]))
            else:
                for v in c[i]:
                    row.append('' if (c.dtype.kind == 'f' and np.isnan(v)) else ('1' if v is True else '0' if v is False else _g(float(v), 15)))
        out.append(delim.join(row))
    _fs_write(name, '\n'.join(out) + '\n')
    return None

# ---- generic functions on tables
_tb_only('size', lambda T, d=None, nargout=1: (float(_tb_size(T)[int(_f(d)) - 1]) if d is not None and int(_f(d)) <= 2 else 1.0) if d is not None else
         ((float(T.height()), float(len(T.names))) if nargout >= 2 else _r(np.array([[float(T.height()), float(len(T.names))]]))))
_tb_only('numel', lambda T, nargout=1: float(T.height() * len(T.names)))
_tb_only('isempty', lambda T, nargout=1: T.height() == 0 or len(T.names) == 0)
_tb_only('length', lambda T, nargout=1: float(max(T.height(), len(T.names)) if T.height() and T.names else 0))
_tb_only('fieldnames', lambda T, nargout=1: MCell(np.array(T.names + ['Properties', 'Row', 'Variables'], dtype=object).reshape(-1, 1)))
_tb_only('disp', lambda T, nargout=1: _out(_tb_disp_body(T)))

# ---- fitlm / fitglm / predict with tables and Wilkinson formulas
def _tb_term_cols(T, term, n):
    """term: list of variable names (interaction). returns (matrix n x m, names)"""
    pieces = []
    for v in term:
        if v not in T.names:
            raise MError("Unrecognized variable '%s' in the formula." % v)
        c = T.cols[T.names.index(v)]
        if type(c) is MCell:
            vals = [str(x) for x in c.a[:, 0]]
            levels = sorted(set(vals))
            D = np.array([[1.0 if vals[i] == lv else 0.0 for lv in levels[1:]] for i in range(n)]).reshape(n, len(levels) - 1)
            pieces.append((D, ['%s_%s' % (v, re.sub(r'\W', '_', lv)) for lv in levels[1:]], (v, levels)))
        else:
            x = c.astype(float)
            pieces.append((x[:, :1], [v], (v, None)))
    M, names = np.ones((n, 1)), ['']
    for D, nm, _ in pieces:
        M = np.column_stack([M[:, i] * D[:, j] for i in range(M.shape[1]) for j in range(D.shape[1])]) if D.shape[1] else np.zeros((n, 0))
        names = [(a + ':' + b) if a else b for a in names for b in nm]
    return M, [_tb_powname(x) for x in names], [p[2] for p in pieces]

def _tb_powname(name):
    parts = name.split(':')
    out = []
    for p_ in parts:
        if out and out[-1][0] == p_:
            out[-1][1] += 1
        else:
            out.append([p_, 1])
    return ':'.join(p_ if k == 1 else '%s^%d' % (p_, k) for p_, k in out)

def _parse_formula(f, T):
    f = _s(f).replace(' ', '')
    if '~' not in f:
        raise MError("The formula must have the form 'y ~ terms'.")
    lhs, rhs = f.split('~', 1)
    const = True
    terms = []
    def add(t):
        t = tuple(t)
        if t not in terms:
            terms.append(t)
    def expand(expr):
        # (a+b+c)^k -> all interactions up to order k; (a+b)*c -> a*c + b*c
        from itertools import combinations
        m = re.match(r'^\(([^()]*)\)\^(\d+)$', expr)
        if m:
            vs = m.group(1).split('+')
            k = int(m.group(2))
            return '+'.join(':'.join(c) for kk in range(1, k + 1) for c in combinations(vs, kk))
        m = re.match(r'^\(([^()]*)\)\*(\w+)$', expr) or re.match(r'^(\w+)\*\(([^()]*)\)$', expr)
        if m:
            a, b = m.group(1), m.group(2)
            inner, other = (a, b) if '+' in a else (b, a)
            return '+'.join(inner.split('+') + [other] + ['%s:%s' % (v, other) for v in inner.split('+')])
        return expr
    parts, depth, cur = [], 0, ''
    for ch in rhs:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch in '+-' and depth == 0 and cur:
            parts.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        parts.append(cur)
    toks = []
    for p_ in parts:
        sign = '-' if p_.startswith('-') else '+'
        body = p_.lstrip('+-')
        if '(' in body:
            body = expand(body)
            if '(' in body:
                raise MError("This formula form is not supported in this simulator: '%s'." % body)
            toks.extend((sign + t) for t in body.split('+'))
        else:
            toks.append(p_ if p_[0] in '+-' else '+' + p_)
    removes = []
    for tk in toks:
        sign = '-' if tk.startswith('-') else '+'
        body = tk.lstrip('+-')
        if body in ('1',):
            const = sign == '+'
            continue
        if body in ('0',):
            const = False
            continue
        if '*' in body:
            vs = body.split('*')
            from itertools import combinations
            new = [list(c) for k in range(1, len(vs) + 1) for c in combinations(vs, k)]
        elif ':' in body:
            new = [body.split(':')]
        elif re.match(r'^[A-Za-z]\w*\^\d+$', body):
            v, p = body.split('^')
            new = [[v] * k for k in range(1, int(p) + 1)]
        else:
            new = [[body]]
        if sign == '-':
            removes.extend(tuple(t) for t in new)
        else:
            for t in new:
                add(t)
    terms = [t for t in terms if t not in removes]
    terms = sorted(terms, key=len)
    return lhs, terms, const

def _tb_design(T, terms, const):
    n = T.height()
    blocks, names = [], []
    if const:
        blocks.append(np.ones((n, 1))); names.append('(Intercept)')
    for t in terms:
        M, nm, _ = _tb_term_cols(T, list(t), n)
        blocks.append(M); names.extend(nm)
    D = np.column_stack(blocks) if blocks else np.zeros((n, 0))
    return D, names

def _tb_model_from_table(T, a, kind):
    a = list(a)
    formula = None
    if a and type(a[0]) is str and '~' in a[0]:
        formula = a.pop(0)
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    if formula is None:
        resp = _s(o['responsevar']) if 'responsevar' in o else T.names[-1]
        preds = _cellstrs(o['predictorvars']) if 'predictorvars' in o else [nm for nm in T.names if nm != resp]
        terms = [(p,) for p in preds]
        const = _t(o['intercept']) if 'intercept' in o else True
    else:
        resp, terms, const = _parse_formula(formula, T)
        if 'intercept' in o and not _t(o['intercept']):
            const = False
    if resp not in T.names:
        raise MError("Unrecognized response variable '%s'." % resp)
    y = T.cols[T.names.index(resp)]
    if type(y) is MCell:
        raise MError('The response variable must be numeric.')
    D, names = _tb_design(T, terms, const)
    formula_txt = '%s ~ %s' % (resp, ' + '.join((['1'] if const else []) + [_tb_powname(':'.join(t)) for t in terms]))
    levels = {}
    for t in terms:
        for v in t:
            c = T.cols[T.names.index(v)]
            if type(c) is MCell:
                levels[v] = sorted(set(str(x) for x in c.a[:, 0]))
    def design(Tn):
        n = Tn.height()
        blocks = [np.ones((n, 1))] if const else []
        for t in terms:
            M = np.ones((n, 1))
            for v in t:
                c = Tn.cols[Tn.names.index(v)]
                if v in levels:
                    vals = [str(x) for x in c.a[:, 0]]
                    Dv = np.array([[1.0 if vals[i] == lv else (np.nan if vals[i] not in levels[v] else 0.0) for lv in levels[v][1:]] for i in range(n)]).reshape(n, len(levels[v]) - 1)
                else:
                    Dv = c.astype(float)[:, :1]
                M = np.column_stack([M[:, i] * Dv[:, j] for i in range(M.shape[1]) for j in range(Dv.shape[1])])
            blocks.append(M)
        return np.column_stack(blocks)
    return y.astype(float).ravel(), D, names, formula_txt, resp, design, o

def _tb_fitlm(T, *a, nargout=1):
    y, D, names, ftxt, resp, design, o = _tb_model_from_table(T, a, 'lm')
    ok = ~(np.isnan(y) | np.isnan(D).any(axis=1))
    Xp = D[:, 1:] if names and names[0] == '(Intercept)' else D
    const = bool(names) and names[0] == '(Intercept)'
    S = _b_fitlm(_r(Xp[ok]), _r(y[ok].reshape(-1, 1)), 'Intercept', const)
    h = S.h
    h['names'] = names
    h['formula'] = ftxt
    h['design'] = design
    S.f['Formula'] = ftxt
    S.f['CoefficientNames'] = MCell(np.array([names], dtype=object))
    S.f['Coefficients'].f['RowNames'] = MCell(np.array(names, dtype=object).reshape(-1, 1))
    S.f['NumObservations'] = float(ok.sum())
    return S
_tb_only('fitlm', _tb_fitlm)

def _tb_fitglm(T, *a, nargout=1):
    y, D, names, ftxt, resp, design, o = _tb_model_from_table(T, a, 'glm')
    const = bool(names) and names[0] == '(Intercept)'
    Xp = D[:, 1:] if const else D
    rest = []
    for k, v in o.items():
        if k in ('distribution', 'link'):
            rest += [k, v]
    S = _b_fitglm(_r(Xp), _r(y.reshape(-1, 1)), 'Intercept', const, *rest)
    S.h['names'] = names
    S.h['formula'] = ftxt
    S.h['design'] = design
    S.h['title'] = S.h['title'].split('\n')[0] + '\n    ' + ftxt + '\n    Distribution = ' + _s(o.get('distribution', 'normal')).capitalize()
    return S
_tb_only('fitglm', _tb_fitglm)

_predict_tb0 = _BI['predict']
@bi('predict')
def _b_predict_tb(mdl, X, *a, nargout=1):
    if type(X) is MTable and type(mdl.h) is dict and 'design' in mdl.h:
        D = mdl.h['design'](X)
        eta = D @ mdl.h['b']
        if mdl.h.get('model') == 'glm':
            eta = mdl.h['inv'](eta)
        return _r(eta.reshape(-1, 1))
    return _predict_tb0(mdl, X, *a, nargout=nargout)

_init_ns()
_NS['MTable'] = MTable
_NS['_InNames'] = _InNames

_class_lm0 = _class
def _class(x):
    if type(x) is MStruct and type(x.h) is dict and x.h.get('model') in ('lm', 'glm'):
        return 'LinearModel' if x.h['model'] == 'lm' else 'GeneralizedLinearModel'
    if type(x) is MStruct and type(x.h) is dict and 'dist' in x.h:
        return 'prob.%sDistribution' % x.f.get('DistributionName', '')
    return _class_lm0(x)

_ws_value_lm0 = _ws_value
def _ws_value(v):
    if type(v) is MStruct and type(v.h) is dict and v.h.get('model') in ('lm', 'glm'):
        return '1×1 ' + _class(v)
    return _ws_value_lm0(v)

_init_ns()

def _tb_coef_table(S):
    if type(S) is MStruct and type(S.h) is dict and type(S.f.get('Coefficients')) is MStruct:
        C = S.f['Coefficients']
        names = list(S.h.get('names') or [])
        keys = [k for k in ('Estimate', 'SE', 'tStat', 'pValue') if k in C.f]
        cols = [np.asarray(_n(C.f[k]), dtype=float).reshape(-1, 1) for k in keys]
        rn = names if len(names) == (cols[0].shape[0] if cols else 0) else None
        S.f['Coefficients'] = MTable(cols, keys, rn)
    return S

for _nm in ('fitlm', 'fitglm'):
    def _mkw(base):
        return lambda *a, nargout=1: _tb_coef_table(base(*a, nargout=nargout))
    _BI[_nm] = _mkw(_BI[_nm])
_init_ns()


# =====================================================================================
# DATES AND TIME SERIES: datetime, duration, calendar durations, lagmatrix, varm, arima
# =====================================================================================
import datetime as _pydt

class MDatetime(object):
    """d: float ndarray (2-D) of days since 1970-01-01 (UTC, no time zone); NaN = NaT"""
    __slots__ = ('d', 'fmt')
    def __init__(self, d, fmt=None):
        self.d = d
        self.fmt = fmt

class MDuration(object):
    """d: float ndarray (2-D) of days; fmt: 'hh:mm:ss', 'y', 'd', 'h', 'm', 's'"""
    __slots__ = ('d', 'fmt')
    def __init__(self, d, fmt='hh:mm:ss'):
        self.d = d
        self.fmt = fmt

class MCalDur(object):
    """calendar duration: months and days (2-D arrays)"""
    __slots__ = ('mo', 'dd')
    def __init__(self, mo, dd):
        self.mo = mo
        self.dd = dd

_EPOCH = _pydt.datetime(1970, 1, 1)
_MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
_MONL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_DOWS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']

def _a2(x):
    a = np.asarray(x, dtype=float)
    if a.ndim == 0:
        a = a.reshape(1, 1)
    elif a.ndim == 1:
        a = a.reshape(1, -1)
    return a

def _days_from_ymd(Y, M, D, h=0.0, mi=0.0, s=0.0):
    Y, M, D, h, mi, s = np.broadcast_arrays(*[np.asarray(_n(v), dtype=float) if not isinstance(v, (int, float)) else np.asarray(float(v)) for v in (Y, M, D, h, mi, s)])
    shape = Y.shape if Y.ndim == 2 else (_a2(Y).shape)
    out = np.full(Y.shape, np.nan)
    for idx in np.ndindex(*Y.shape):
        y, m, d = Y[idx], M[idx], D[idx]
        if np.isnan(y) or np.isnan(m) or np.isnan(d):
            continue
        y2 = int(y) + int((m - 1) // 12)
        m2 = int((m - 1) % 12) + 1
        base = (_pydt.date(y2, m2, 1) - _EPOCH.date()).days
        out[idx] = base + (d - 1) + h[idx] / 24.0 + mi[idx] / 1440.0 + s[idx] / 86400.0
    return _a2(out)

def _dt_parts(days):
    """days float -> python datetime (or None)"""
    if days is None or np.isnan(days):
        return None
    return _EPOCH + _pydt.timedelta(days=float(days))

_FMT_TOK = re.compile(r'yyyy|yy|MMMM|MMM|MM|M|dd|d|eeee|eee|HH|hh|mm|ss|SSS|a|QQQ|Q')
def _dt_format(days, fmt):
    t = _dt_parts(days)
    if t is None:
        return 'NaT'
    def rep(m):
        k = m.group(0)
        if k == 'yyyy': return '%04d' % t.year
        if k == 'yy': return '%02d' % (t.year % 100)
        if k == 'MMMM': return _MONL[t.month - 1]
        if k == 'MMM': return _MON[t.month - 1]
        if k == 'MM': return '%02d' % t.month
        if k == 'M': return '%d' % t.month
        if k == 'dd': return '%02d' % t.day
        if k == 'd': return '%d' % t.day
        if k == 'eeee': return t.strftime('%A')
        if k == 'eee': return _DOWS[(t.weekday() + 1) % 7]
        if k == 'HH': return '%02d' % t.hour
        if k == 'hh': return '%02d' % (t.hour % 12 or 12)
        if k == 'mm': return '%02d' % t.minute
        if k == 'ss': return '%02d' % t.second
        if k == 'SSS': return '%03d' % (t.microsecond // 1000)
        if k == 'a': return 'AM' if t.hour < 12 else 'PM'
        if k == 'QQQ': return 'Q%d' % ((t.month - 1) // 3 + 1)
        if k == 'Q': return '%d' % ((t.month - 1) // 3 + 1)
        return k
    return _FMT_TOK.sub(rep, fmt)

def _dt_default_fmt(D):
    d = D.d[~np.isnan(D.d)]
    frac = np.abs(d - np.round(d)) > 1e-9 / 86400 if d.size else np.array([False])
    return 'dd-MMM-yyyy HH:mm:ss' if np.any(frac) else 'dd-MMM-yyyy'

def _dt_strs(D):
    fmt = D.fmt or _dt_default_fmt(D)
    return [_dt_format(v, fmt) for v in D.d.ravel(order='F')]

def _strptime_fmt(fmt):
    m = {'yyyy': '%Y', 'yy': '%y', 'MMMM': '%B', 'MMM': '%b', 'MM': '%m', 'M': '%m', 'dd': '%d', 'd': '%d',
         'HH': '%H', 'hh': '%I', 'mm': '%M', 'ss': '%S', 'SSS': '%f', 'a': '%p', 'eeee': '%A', 'eee': '%a'}
    return _FMT_TOK.sub(lambda mm: m.get(mm.group(0), mm.group(0)), fmt)

_AUTO_FMTS = ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M', '%d-%b-%Y', '%d-%b-%Y %H:%M:%S',
              '%m/%d/%Y', '%m/%d/%Y %H:%M:%S', '%Y/%m/%d', '%d %b %Y', '%b %d, %Y', '%B %d, %Y', '%Y-%m', '%Y%m%d']

def _parse_date(s, fmt=None):
    s = _s(s).strip()
    if s == '' or s.lower() == 'nat':
        return np.nan
    if fmt:
        f = _strptime_fmt(fmt)
        try:
            t = _pydt.datetime.strptime(s, f)
        except ValueError:
            raise MError("Unable to convert '%s' to datetime using the format '%s'." % (s, fmt))
        return (t - _EPOCH).total_seconds() / 86400.0
    for f in _AUTO_FMTS:
        try:
            t = _pydt.datetime.strptime(s, f)
            return (t - _EPOCH).total_seconds() / 86400.0
        except ValueError:
            continue
    m = re.match(r'^(\d{4})[- ]?Q([1-4])$', s)
    if m:
        return (_pydt.datetime(int(m.group(1)), 3 * int(m.group(2)) - 2, 1) - _EPOCH).days
    raise MError("Could not recognize the date/time format of '%s'. You can specify a format using the 'InputFormat' parameter." % s)

def _now_days():
    t = _pydt.datetime.now()
    return (t - _EPOCH).total_seconds() / 86400.0

@bi('datetime')
def _b_datetime(*a, nargout=1):
    a = list(a)
    opts = {}
    pos = []
    i = 0
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() in ('inputformat', 'format', 'convertfrom', 'locale', 'timezone', 'pivotyear', 'epoch', 'ticksperseconds') and i + 1 < len(a):
            opts[_s(a[i]).lower()] = a[i + 1]; i += 2; continue
        pos.append(a[i]); i += 1
    fmt = _s(opts['format']) if 'format' in opts else None
    if not pos or (len(pos) == 1 and type(pos[0]) is str and _s(pos[0]).lower() in ('now', 'today', 'yesterday', 'tomorrow')):
        w = _s(pos[0]).lower() if pos else 'now'
        d = _now_days()
        if w != 'now':
            d = math.floor(d) + {'today': 0, 'yesterday': -1, 'tomorrow': 1}[w]
        return MDatetime(_a2(d), fmt)
    if 'convertfrom' in opts:
        kind = _s(opts['convertfrom']).lower()
        x = _a2(_n(pos[0]))
        if kind == 'datenum':
            d = x - 719529.0
        elif kind == 'excel':
            d = x - 25569.0
        elif kind == 'posixtime':
            d = x / 86400.0
        elif kind == 'yyyymmdd':
            d = _days_from_ymd(np.floor(x / 10000), np.floor(x / 100) % 100, x % 100)
        else:
            raise MError("ConvertFrom '%s' is not supported in this simulator." % kind)
        return MDatetime(d, fmt)
    if len(pos) == 1 and (type(pos[0]) is str or type(pos[0]) is MCell):
        infmt = _s(opts['inputformat']) if 'inputformat' in opts else None
        if type(pos[0]) is str:
            return MDatetime(_a2(_parse_date(pos[0], infmt)), fmt or infmt)
        C = pos[0].a
        d = np.array([[_parse_date(C[i, j], infmt) for j in range(C.shape[1])] for i in range(C.shape[0])], dtype=float).reshape(C.shape)
        return MDatetime(d, fmt or infmt)
    if len(pos) == 1 and type(pos[0]) is MDatetime:
        return MDatetime(pos[0].d.copy(), fmt or pos[0].fmt)
    if len(pos) == 1:
        V = np.asarray(_n(pos[0]), dtype=float)
        if V.ndim == 2 and V.shape[1] in (3, 6):
            cols = [V[:, k:k + 1] for k in range(V.shape[1])]
            return MDatetime(_days_from_ymd(*cols), fmt)
        raise MError('Numeric input to datetime must be a date vector (3 or 6 columns) or use ConvertFrom.')
    if len(pos) in (3, 6, 7):
        parts = pos[:6] if len(pos) >= 6 else pos[:3]
        return MDatetime(_days_from_ymd(*parts), fmt)
    raise MError('Invalid arguments to datetime.')

@bi('NaT')
def _b_nat(*a, nargout=1):
    shp, _ = _sizeargs(a) if a else ((1, 1), [])
    return MDatetime(np.full(shp, np.nan))

def _mkdur(fmt, factor):
    def f(x=None, *a, nargout=1):
        if type(x) is MDuration:
            return _r(x.d / factor)
        if type(x) is MDatetime:
            raise MError('Use day(t) to get the day number of a datetime.')
        v = _a2(_n(x if x is not None else 1.0))
        return MDuration(v * factor, fmt)
    return f
_BI['years'] = _mkdur('y', 365.2425)
_BI['days'] = _mkdur('d', 1.0)
_BI['hours'] = _mkdur('h', 1.0 / 24)
_BI['minutes'] = _mkdur('m', 1.0 / 1440)
_BI['seconds'] = _mkdur('s', 1.0 / 86400)
_BI['milliseconds'] = _mkdur('s', 1.0 / 86400000)

@bi('duration')
def _b_duration(h=0.0, mi=0.0, s=0.0, *a, nargout=1):
    if type(h) is MDuration:
        return h
    H = np.asarray(_n(h), dtype=float)
    if H.ndim == 2 and H.shape[1] == 3 and mi == 0.0 and s == 0.0:
        return MDuration(_a2(H[:, 0:1] / 24 + H[:, 1:2] / 1440 + H[:, 2:3] / 86400), 'hh:mm:ss')
    return MDuration(_a2(np.asarray(_n(h), float) / 24 + np.asarray(_n(mi), float) / 1440 + np.asarray(_n(s), float) / 86400), 'hh:mm:ss')

def _mkcal(months, days):
    def f(x=1.0, nargout=1):
        if type(x) is MCalDur:
            return _r(x.mo / months) if months else _r(x.dd / days)
        v = _a2(_n(x))
        return MCalDur(v * months, np.zeros_like(v)) if months else MCalDur(np.zeros_like(v), v * days)
    return f
_BI['calmonths'] = _mkcal(1, 0)
_BI['calquarters'] = _mkcal(3, 0)
_BI['calyears'] = _mkcal(12, 0)
_BI['caldays'] = _mkcal(0, 1)
_BI['calweeks'] = _mkcal(0, 7)

def _add_months(days, months):
    out = np.array(days, dtype=float, copy=True)
    it = np.nditer([out, np.broadcast_to(months, out.shape)], flags=['refs_ok', 'multi_index'], op_flags=[['readwrite'], ['readonly']])
    for o, m in it:
        v = float(o)
        if np.isnan(v):
            continue
        t = _dt_parts(v)
        tot = t.year * 12 + (t.month - 1) + int(m)
        y, mo = tot // 12, tot % 12 + 1
        import calendar as _cal
        dd = min(t.day, _cal.monthrange(y, mo)[1])
        frac = v - math.floor(v)
        o[...] = (_pydt.date(y, mo, dd) - _EPOCH.date()).days + frac
    return out

def _dur_str(v, fmt):
    if np.isnan(v):
        return 'NaN'
    if fmt == 'y':
        return '%s yr' % _g(v / 365.2425, 5)
    if fmt == 'd':
        return '%s day%s' % (_g(v, 5), '' if v == 1 else 's')
    if fmt == 'h':
        return '%s hr' % _g(v * 24, 5)
    if fmt == 'm':
        return '%s min' % _g(v * 1440, 5)
    if fmt == 's':
        return '%s sec' % _g(v * 86400, 5)
    sec = round(v * 86400)
    sign = '-' if sec < 0 else ''
    sec = abs(sec)
    return '%s%02d:%02d:%02d' % (sign, sec // 3600, (sec % 3600) // 60, sec % 60)

def _cal_str(mo, dd):
    if np.isnan(mo) or np.isnan(dd):
        return 'NaN'
    neg = mo < 0 or (mo == 0 and dd < 0)
    sg = -1 if neg else 1
    mo, dd = abs(mo), abs(dd)
    parts = []
    y, m = int(mo) // 12, int(mo) % 12
    if y: parts.append('%dy' % (sg * y))
    if m: parts.append('%dmo' % (sg * m))
    whole = math.floor(dd + 1e-9)
    frac = dd - whole
    if whole or not parts and frac < 1e-9: parts.append('%dd' % (sg * whole))
    if frac > 1e-9:
        sec = round(frac * 86400)
        parts.append('%s%02d:%02d:%02d' % ('-' if neg else '', sec // 3600, (sec % 3600) // 60, sec % 60))
    return ' '.join(parts)

def _tsx_strs(x):
    if type(x) is MDatetime:
        return _dt_strs(x), x.d.shape
    if type(x) is MDuration:
        return [_dur_str(v, x.fmt) for v in x.d.ravel(order='F')], x.d.shape
    return [_cal_str(m, d) for m, d in zip(x.mo.ravel(order='F'), x.dd.ravel(order='F'))], x.mo.shape

def _tsx_grid(x):
    strs, shp = _tsx_strs(x)
    if shp[0] * shp[1] == 0:
        return ''
    w = max(len(s) for s in strs)
    rows = []
    for i in range(shp[0]):
        rows.append('   ' + '   '.join(strs[i + j * shp[0]].rjust(w) for j in range(shp[1])))
    return '\n'.join(rows) + '\n'

_TSX = (MDatetime, MDuration, MCalDur)
def _tsx_cls(x):
    return {MDatetime: 'datetime', MDuration: 'duration', MCalDur: 'calendarDuration'}[type(x)]
def _tsx_shape(x):
    return x.mo.shape if type(x) is MCalDur else x.d.shape

_dispstr_ts0 = _dispstr
def _dispstr(name, x):
    if type(x) in _TSX:
        shp = _tsx_shape(x)
        if shp == (1, 1):
            return '%s = \n\n  %s\n\n%s\n' % (name, _tsx_cls(x), _tsx_grid(x))
        if shp[0] * shp[1] == 0:
            return '%s = \n\n  %s empty %s array\n\n' % (name, _szstr(shp), _tsx_cls(x))
        return '%s = \n\n  %s %s array\n\n%s\n' % (name, _szstr(shp), _tsx_cls(x), _tsx_grid(x))
    return _dispstr_ts0(name, x)

_body_ts0 = _body
def _body(x):
    if type(x) in _TSX:
        return _tsx_grid(x)
    return _body_ts0(x)

_shape_ts0 = _shape
def _shape(x):
    if type(x) in _TSX:
        return _tsx_shape(x)
    return _shape_ts0(x)

_class_ts0 = _class
def _class(x):
    if type(x) in _TSX:
        return _tsx_cls(x)
    return _class_ts0(x)

_summ_ts0 = _summ
def _summ(v, inner=False):
    if type(v) in _TSX:
        shp = _tsx_shape(v)
        if shp == (1, 1) and not inner:
            return _tsx_strs(v)[0][0]
        return ('%s %s' if inner else '[%s %s]') % (_szstr(shp), _tsx_cls(v))
    return _summ_ts0(v, inner)

_ws_value_ts0 = _ws_value
def _ws_value(v):
    if type(v) in _TSX:
        shp = _tsx_shape(v)
        return _tsx_strs(v)[0][0] if shp == (1, 1) else '%s %s' % (_szstr(shp), _tsx_cls(v))
    return _ws_value_ts0(v)

_cell_item_ts0 = _cell_item
def _cell_item(v):
    if type(v) in _TSX:
        shp = _tsx_shape(v)
        return '{%s}' % _tsx_strs(v)[0][0] if shp == (1, 1) else '{%s %s}' % (_szstr(shp), _tsx_cls(v))
    return _cell_item_ts0(v)

_bytes_ts0 = _bytes
def _bytes(v):
    if type(v) in _TSX:
        s = _tsx_shape(v)
        return 8 * s[0] * s[1]
    return _bytes_ts0(v)

_cp_ts0 = _cp
def _cp(x):
    if type(x) is MDatetime:
        return MDatetime(x.d.copy(), x.fmt)
    if type(x) is MDuration:
        return MDuration(x.d.copy(), x.fmt)
    if type(x) is MCalDur:
        return MCalDur(x.mo.copy(), x.dd.copy())
    return _cp_ts0(x)

_var_json_ts0 = var_json
def var_json(name, maxr=1000, maxc=200):
    v = _BASE.get(name)
    if type(v) in _TSX:
        strs, shp = _tsx_strs(v)
        rows = [[strs[i + j * shp[0]] for j in range(min(shp[1], maxc))] for i in range(min(shp[0], maxr))]
        return json.dumps({'kind': 'cell', 'rows': rows, 'shape': list(shp), 'truncated': shp[0] > maxr})
    return _var_json_ts0(name, maxr, maxc)

# ---- indexing / assignment / concatenation
def _tsx_wrap(x, arr, arr2=None):
    if type(x) is MDatetime:
        return MDatetime(arr, x.fmt)
    if type(x) is MDuration:
        return MDuration(arr, x.fmt)
    return MCalDur(arr, arr2)

_idx_ts0 = _idx
def _idx(A, args, nargout=1):
    if type(A) in _TSX:
        if type(args) is not list:
            args = args(A.mo if type(A) is MCalDur else A.d)
        if type(A) is MCalDur:
            return MCalDur(_a2(_aidx(A.mo, args)), _a2(_aidx(A.dd, args)))
        r = _aidx(A.d, args)
        return _tsx_wrap(A, _a2(r) if np.ndim(r) < 2 else r)
    return _idx_ts0(A, args, nargout)

def _tsx_days(x, like=None):
    """value -> days array for assignment/comparison against a datetime"""
    if type(x) is MDatetime or type(x) is MDuration:
        return x.d
    if type(x) is str:
        return _a2(_parse_date(x))
    if type(x) is MCell:
        return np.array([[_parse_date(v) for v in row] for row in x.a], dtype=float)
    return _a2(_n(x))

_assign_val_ts0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) in (MDatetime, MDuration) or (type(rhs) in (MDatetime, MDuration) and (A is None or (type(A) is np.ndarray and A.size == 0))):
        base = A.d if type(A) in (MDatetime, MDuration) else np.zeros((0, 0))
        tmpl = A if type(A) in (MDatetime, MDuration) else rhs
        if type(args) is not list:
            args = args(base)
        if type(rhs) is np.ndarray and rhs.size == 0 and rhs.dtype != object:
            return _tsx_wrap(tmpl, _delete(base.copy(), args))
        out = _assign_arr(base.copy() if not own else base, args, _tsx_days(rhs), True)
        out = np.where(out == 0, out, out)
        return _tsx_wrap(tmpl, _a2(out))
    return _assign_val_ts0(A, args, rhs, own)

def _tsx_cat(items, h):
    vals = [x for x in items if not (type(x) is np.ndarray and x.size == 0)]
    if not vals:
        return np.zeros((0, 0))
    t0 = next(x for x in vals if type(x) in _TSX)
    if type(t0) is MCalDur:
        mos = [x.mo for x in vals]; dds = [x.dd for x in vals]
        return MCalDur(np.hstack(mos) if h else np.vstack(mos), np.hstack(dds) if h else np.vstack(dds))
    arrs = []
    for x in vals:
        if type(x) is type(t0):
            arrs.append(x.d)
        elif type(t0) is MDatetime and type(x) in (str, MCell):
            arrs.append(_tsx_days(x))
        else:
            raise MError('Cannot concatenate a %s with a %s.' % (_tsx_cls(t0), _class(x)))
    try:
        return _tsx_wrap(t0, np.hstack(arrs) if h else np.vstack(arrs))
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')

_hcat_ts0 = _hcat
def _hcat(items):
    if any(type(x) in _TSX for x in items):
        return _tsx_cat(items, True)
    return _hcat_ts0(items)
_vcat_ts0 = _vcat
def _vcat(items):
    if any(type(x) in _TSX for x in items):
        return _tsx_cat(items, False)
    return _vcat_ts0(items)

_for_ts0 = _for
def _for(v):
    if type(v) in (MDatetime, MDuration):
        return [_tsx_wrap(v, v.d[:, j:j + 1]) for j in range(v.d.shape[1])]
    return _for_ts0(v)

# ---- arithmetic and comparisons
def _num_days(x):
    if type(x) is MDuration:
        return x.d
    if type(x) is MCalDur:
        return None
    return np.asarray(_n(x), dtype=float)

def _ts_plus(a, b):
    ta, tb = type(a), type(b)
    if ta is MDatetime and tb is MDatetime:
        raise MError('Addition is not defined between datetime arrays.')
    if tb is MDatetime:
        a, b, ta, tb = b, a, tb, ta
    if ta is MDatetime:
        if tb is MCalDur:
            d, mo, dd = np.broadcast_arrays(a.d, b.mo, b.dd)
            return MDatetime(_add_months(d.copy(), mo) + dd, a.fmt)
        return MDatetime(a.d + _num_days(b), a.fmt)
    if ta is MCalDur or tb is MCalDur:
        A = a if ta is MCalDur else MCalDur(np.zeros_like(_a2(_num_days(a))), _a2(_num_days(a)))
        B = b if tb is MCalDur else MCalDur(np.zeros_like(_a2(_num_days(b))), _a2(_num_days(b)))
        return MCalDur(A.mo + B.mo, A.dd + B.dd)
    fmt = a.fmt if ta is MDuration else b.fmt
    return MDuration(_a2(_num_days(a) + _num_days(b)), fmt)

def _ts_minus(a, b):
    ta, tb = type(a), type(b)
    if ta is MDatetime and tb is MDatetime:
        return MDuration(_a2(a.d - b.d), 'hh:mm:ss')
    if ta is MDatetime and tb in (str, MCell):
        return MDuration(_a2(a.d - _tsx_days(b)), 'hh:mm:ss')
    if ta is MDatetime:
        if tb is MCalDur:
            d, mo, dd = np.broadcast_arrays(a.d, b.mo, b.dd)
            return MDatetime(_add_months(d.copy(), -mo) - dd, a.fmt)
        return MDatetime(a.d - _num_days(b), a.fmt)
    if tb is MDatetime:
        raise MError('Subtracting a datetime from a non-datetime is not defined.')
    return _ts_plus(a, _ts_neg(b))

def _ts_neg(a):
    if type(a) is MDuration:
        return MDuration(-a.d, a.fmt)
    if type(a) is MCalDur:
        return MCalDur(-a.mo, -a.dd)
    raise MError('Unary minus is not defined for datetime.')

def _ts_scale(a, b, div=False):
    ta, tb = type(a), type(b)
    if ta is MDuration and tb is MDuration and div:
        return _r(a.d / b.d)
    if ta is MDuration:
        k = np.asarray(_n(b), dtype=float)
        return MDuration(_a2(a.d / k if div else a.d * k), a.fmt)
    if tb is MDuration and not div:
        return MDuration(_a2(b.d * np.asarray(_n(a), dtype=float)), b.fmt)
    if ta is MCalDur and not div:
        k = np.asarray(_n(b), dtype=float)
        return MCalDur(a.mo * k, a.dd * k)
    if tb is MCalDur and not div:
        k = np.asarray(_n(a), dtype=float)
        return MCalDur(b.mo * k, b.dd * k)
    raise MError('Operator is not supported for operands of type %s and %s.' % (_class(a), _class(b)))

def _ts_wrap2(base, fn):
    def op(a, b):
        if type(a) in _TSX or type(b) in _TSX:
            return fn(a, b)
        return base(a, b)
    return op
_plus = _ts_wrap2(_plus, _ts_plus)
_minus = _ts_wrap2(_minus, _ts_minus)
_times = _ts_wrap2(_times, lambda a, b: _ts_scale(a, b))
_mtimes = _ts_wrap2(_mtimes, lambda a, b: _ts_scale(a, b))
_rdiv = _ts_wrap2(_rdiv, lambda a, b: _ts_scale(a, b, True))
_mrdiv = _ts_wrap2(_mrdiv, lambda a, b: _ts_scale(a, b, True))

_neg_ts0 = _neg
def _neg(a):
    if type(a) in _TSX:
        return _ts_neg(a)
    return _neg_ts0(a)

def _ts_cmpvals(a, b):
    if type(a) is MDatetime or type(b) is MDatetime:
        return _tsx_days(a), _tsx_days(b)
    return _num_days(a), _num_days(b)

for _tsop_name, _tsop_fn in (('_eq', np.equal), ('_ne', np.not_equal), ('_lt', np.less), ('_gt', np.greater), ('_le', np.less_equal), ('_ge', np.greater_equal)):
    def _mkcmp(base, f2):
        def op(a, b):
            if type(a) in (MDatetime, MDuration) or type(b) in (MDatetime, MDuration):
                x, y = _ts_cmpvals(a, b)
                with np.errstate(invalid='ignore'):
                    return _r(np.asarray(f2(x, y)))
            return base(a, b)
        return op
    globals()[_tsop_name] = _mkcmp(globals()[_tsop_name], _tsop_fn)

_ctr_ts0 = _ctr
def _ctr(a):
    if type(a) in (MDatetime, MDuration):
        return _tsx_wrap(a, a.d.T.copy())
    if type(a) is MCalDur:
        return MCalDur(a.mo.T.copy(), a.dd.T.copy())
    return _ctr_ts0(a)
_tr_ts0 = _tr
def _tr(a):
    if type(a) in (MDatetime, MDuration):
        return _tsx_wrap(a, a.d.T.copy())
    if type(a) is MCalDur:
        return MCalDur(a.mo.T.copy(), a.dd.T.copy())
    return _tr_ts0(a)

# colon ranges of dates
_rng3_ts0 = _rng3
def _rng3(a, s, b):
    if type(a) is MDatetime:
        out = []
        if type(s) is MCalDur:
            k = 0
            while True:
                v = float(_add_months(a.d[0:1, 0:1], s.mo * k)[0, 0] + s.dd.ravel()[0] * k)
                if (v > b.d[0, 0] + 1e-9) if (s.mo.ravel()[0] > 0 or s.dd.ravel()[0] > 0) else (v < b.d[0, 0] - 1e-9):
                    break
                out.append(v); k += 1
                if k > 100000:
                    break
        else:
            st = float(np.asarray(_num_days(s)).ravel()[0])
            n = int(math.floor((b.d[0, 0] - a.d[0, 0]) / st + 1e-9)) + 1
            out = [a.d[0, 0] + st * k for k in range(max(n, 0))]
        return MDatetime(np.array(out, dtype=float).reshape(1, -1), a.fmt)
    return _rng3_ts0(a, s, b)
_rng_ts0 = _rng
def _rng(a, b):
    if type(a) is MDatetime:
        return _rng3(a, MDuration(_a2(1.0), 'd'), b)
    return _rng_ts0(a, b)

# ---- functions on dates
def _dt_comp(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and type(a[0]) is MDatetime:
            D = a[0].d
            out = np.full(D.shape, np.nan)
            for idx in np.ndindex(*D.shape):
                t = _dt_parts(D[idx])
                if t is not None:
                    out[idx] = fn(t, a[1:])
            return _r(out)
        if a and type(a[0]) is MDuration and name in ('hours', 'minutes', 'seconds', 'days', 'years'):
            return base(*a, nargout=nargout)
        if base is None:
            raise MError('%s: input must be a datetime array.' % name)
        return base(*a, nargout=nargout)
    _BI[name] = w
_dt_comp('year', lambda t, o: t.year)
_dt_comp('month', lambda t, o: t.month)
_dt_comp('day', lambda t, o: (t.timetuple().tm_yday if o and _s(o[0]) == 'dayofyear' else (t.isoweekday() % 7 + 1 if o and _s(o[0]) == 'dayofweek' else t.day)))
_dt_comp('hour', lambda t, o: t.hour)
_dt_comp('minute', lambda t, o: t.minute)
_dt_comp('second', lambda t, o: t.second + t.microsecond / 1e6)
_dt_comp('quarter', lambda t, o: (t.month - 1) // 3 + 1)
_dt_comp('weekday', lambda t, o: t.isoweekday() % 7 + 1)

_weekday_ts0 = _BI['weekday']
def _b_weekday_ts(*a, nargout=1):
    n = _weekday_ts0(*a, nargout=1)
    if nargout >= 2 and a and type(a[0]) is MDatetime:
        arr = np.asarray(_n(n))
        names = np.empty(arr.shape, dtype=object)
        for idx in np.ndindex(*arr.shape):
            names[idx] = _DOWS[int(arr[idx]) - 1] if not np.isnan(arr[idx]) else 'NaT'
        if names.size == 1:
            return n, names.ravel()[0]
        return n, MCell(names)
    return n
_BI['weekday'] = _b_weekday_ts

@bi('ymd')
def _b_ymd(t, nargout=1):
    return _BI['year'](t), _BI['month'](t), _BI['day'](t)

@bi('isdatetime')
def _b_isdatetime(x, nargout=1):
    return type(x) is MDatetime

@bi('isduration')
def _b_isduration(x, nargout=1):
    return type(x) is MDuration

@bi('isnat')
def _b_isnat(x, nargout=1):
    return _r(np.isnan(x.d))

@bi('dateshift')
def _b_dateshift(t, where, unit, *a, nargout=1):
    w, u = _s(where).lower(), _s(unit).lower()
    D = t.d.copy()
    if w == 'dayofweek':
        names = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
        target = names.index(u) if u in names else int(_f(unit)) - 1
        rule = _s(a[0]).lower() if a else 'next'
        for idx in np.ndindex(*D.shape):
            p = _dt_parts(D[idx])
            if p is None:
                continue
            cur = p.isoweekday() % 7
            day0 = math.floor(D[idx])
            if rule == 'next':
                k = (target - cur) % 7 or 7
            elif rule == 'previous':
                k = -((cur - target) % 7 or 7)
            else:
                k = (target - cur) % 7
            D[idx] = day0 + k
        return MDatetime(D, t.fmt)
    for idx in np.ndindex(*D.shape):
        p = _dt_parts(D[idx])
        if p is None:
            continue
        if u == 'year':
            s0 = _pydt.datetime(p.year, 1, 1); s1 = _pydt.datetime(p.year + 1, 1, 1)
        elif u == 'quarter':
            q = (p.month - 1) // 3
            s0 = _pydt.datetime(p.year, 3 * q + 1, 1)
            s1 = _pydt.datetime(p.year + (1 if q == 3 else 0), 1 if q == 3 else 3 * q + 4, 1)
        elif u == 'month':
            s0 = _pydt.datetime(p.year, p.month, 1)
            s1 = _pydt.datetime(p.year + (p.month == 12), p.month % 12 + 1, 1)
        elif u == 'week':
            s0 = _pydt.datetime(p.year, p.month, p.day) - _pydt.timedelta(days=(p.isoweekday() % 7))
            s1 = s0 + _pydt.timedelta(days=7)
        elif u == 'day':
            s0 = _pydt.datetime(p.year, p.month, p.day); s1 = s0 + _pydt.timedelta(days=1)
        else:
            raise MError("dateshift: unit '%s' is not supported in this simulator." % u)
        if w == 'start':
            v = s0
        elif w == 'end':
            v = s1 - _pydt.timedelta(days=1) if u != 'day' else s0
        else:
            raise MError("dateshift: use 'start' or 'end' in this simulator.")
        D[idx] = (v - _EPOCH).total_seconds() / 86400.0
    return MDatetime(D, t.fmt)

def _ts_on(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and type(a[0]) in (MDatetime, MDuration):
            return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = w

def _ts_sort(x, *a, nargout=1):
    desc = any(type(v) is str and _s(v).lower() == 'descend' for v in a)
    D = x.d
    vec = D.shape[0] == 1 or D.shape[1] == 1
    flat = D.ravel(order='F')
    key = np.where(np.isnan(flat), np.inf, flat)
    order = np.argsort(-key if desc else key, kind='stable') if vec else None
    if vec:
        out = _tsx_wrap(x, flat[order].reshape(D.shape, order='F'))
        return (out, _r((order + 1.0).reshape(D.shape, order='F'))) if nargout >= 2 else out
    idx = np.argsort(np.where(np.isnan(D), np.inf, D), axis=0, kind='stable')
    return _tsx_wrap(x, np.take_along_axis(D, idx, axis=0))
_ts_on('sort', _ts_sort)

def _ts_reduce(fn):
    def w(x, *a, nargout=1):
        D = x.d
        ax = 0 if D.shape[0] != 1 else 1
        with np.errstate(all='ignore'):
            r = np.expand_dims(fn(D, axis=ax), ax)
        return _tsx_wrap(x, r)
    return w
_ts_on('min', _ts_reduce(np.nanmin))
_ts_on('max', _ts_reduce(np.nanmax))
_ts_on('mean', _ts_reduce(np.nanmean))
_ts_on('median', _ts_reduce(np.nanmedian))
_ts_on('diff', lambda x, *a, nargout=1: MDuration(np.diff(x.d, axis=0 if x.d.shape[0] != 1 else 1), 'hh:mm:ss' if type(x) is MDatetime else x.fmt))
_ts_on('isempty', lambda x, nargout=1: x.d.size == 0)
_ts_on('numel', lambda x, nargout=1: float(x.d.size))
_ts_on('length', lambda x, nargout=1: float(max(x.d.shape) if x.d.size else 0))
_ts_on('unique', lambda x, *a, nargout=1: _tsx_wrap(x, np.unique(x.d[~np.isnan(x.d)]).reshape(-1, 1) if x.d.shape[1] == 1 else np.unique(x.d[~np.isnan(x.d)]).reshape(1, -1)))
_ts_on('isnan', lambda x, nargout=1: _r(np.isnan(x.d)))
_ts_on('disp', lambda x, nargout=1: _out(_tsx_grid(x)))
_ts_on('reshape', lambda x, *a, nargout=1: _tsx_wrap(x, x.d.reshape(_sizeargs(a)[0], order='F')))

def _ts_char(x, *a, nargout=1):
    strs, shp = _tsx_strs(x) if not (a and type(x) is MDatetime) else ([_dt_format(v, _s(a[0])) for v in x.d.ravel(order='F')], x.d.shape)
    if shp == (1, 1):
        return strs[0]
    return MCell(np.array(strs, dtype=object).reshape(shp, order='F'))
_ts_on('char', _ts_char)
_ts_on('string', _ts_char)
_ts_on('cellstr', lambda x, *a, nargout=1: MCell(np.array(_tsx_strs(x)[0], dtype=object).reshape(x.d.shape, order='F')))

@bi('datenum')
def _b_datenum_ts(*a, nargout=1):
    if a and type(a[0]) is MDatetime:
        return _r(a[0].d + 719529.0)
    if a and type(a[0]) in (str, MCell):
        return _r(_tsx_days(a[0]) + 719529.0)
    if len(a) >= 3:
        return _r(_days_from_ymd(*a[:6]) + 719529.0)
    raise MError('datenum: unsupported input.')

@bi('posixtime')
def _b_posixtime(t, nargout=1):
    return _r(t.d * 86400.0)

@bi('exceltime')
def _b_exceltime(t, nargout=1):
    return _r(t.d + 25569.0)

def _between1(d1, d2):
    """calendar months and remaining days (with time) from d1 to d2, d2 >= d1"""
    p1, p2 = _dt_parts(d1), _dt_parts(d2)
    mo = (p2.year - p1.year) * 12 + (p2.month - p1.month)
    t1 = (p1.day, p1.hour, p1.minute, p1.second, p1.microsecond)
    t2 = (p2.day, p2.hour, p2.minute, p2.second, p2.microsecond)
    if t2 < t1:
        mo -= 1
    mid = _add_months(np.array([[d1]]), mo)[0, 0]
    while mid > d2 + 1e-12:
        mo -= 1
        mid = _add_months(np.array([[d1]]), mo)[0, 0]
    return mo, d2 - mid

@bi('between')
def _b_between(t1, t2, units=None, nargout=1):
    D1 = t1.d if type(t1) is MDatetime else _tsx_days(t1)
    D2 = t2.d if type(t2) is MDatetime else _tsx_days(t2)
    D1, D2 = np.broadcast_arrays(D1, D2)
    u = _s(units).lower() if units is not None else None
    out_m = np.zeros(D1.shape); out_d = np.zeros(D1.shape)
    for idx in np.ndindex(*D1.shape):
        a_, b_ = D1[idx], D2[idx]
        if np.isnan(a_) or np.isnan(b_):
            out_m[idx] = np.nan; out_d[idx] = np.nan; continue
        sign = 1.0
        if b_ < a_:
            a_, b_, sign = b_, a_, -1.0
        if u in ('days', 'time'):
            mo, dd = 0, b_ - a_
            if u == 'days':
                dd = math.floor(dd + 1e-9)
        elif u == 'weeks':
            mo, dd = 0, 7 * math.floor((b_ - a_) / 7 + 1e-9)
        else:
            mo, dd = _between1(a_, b_)
            if u == 'years':
                mo, dd = 12 * (mo // 12), 0.0
            elif u == 'quarters':
                mo, dd = 3 * (mo // 3), 0.0
            elif u == 'months':
                dd = 0.0
        out_m[idx] = sign * mo; out_d[idx] = sign * dd
    return MCalDur(out_m, out_d)

@bi('isbetween')
def _b_isbetween(t, lo, hi, *a, nargout=1):
    return _r((t.d >= _tsx_days(lo)) & (t.d <= _tsx_days(hi)))

# ---- plotting with datetime x
_xy_pairs_ts0 = _xy_pairs
def _xy_pairs(x, y):
    if type(x) is MDatetime:
        try:
            _gca()['xdate'] = True
        except Exception:
            pass
        x = _r(x.d)
    if type(y) is MDuration:
        y = _r(y.d)
    return _xy_pairs_ts0(x, y)

# ---- tables with datetime columns
_tb_ascol_ts0 = _tb_ascol
def _tb_ascol(v, n=None):
    if type(v) in (MDatetime, MDuration):
        d = v.d
        if d.shape[0] == 1 and d.shape[1] > 1 and (n is None or d.shape[1] == n):
            d = d.reshape(-1, 1)
        return _tsx_wrap(v, d)
    return _tb_ascol_ts0(v, n)

_tb_nrows_ts0 = _tb_nrows
def _tb_nrows(c):
    if type(c) in (MDatetime, MDuration):
        return c.d.shape[0]
    return _tb_nrows_ts0(c)

_tb_take_ts0 = _tb_take
def _tb_take(c, idx):
    if type(c) in (MDatetime, MDuration):
        return _tsx_wrap(c, c.d[idx, :])
    return _tb_take_ts0(c, idx)

_tb_cell_ts0 = _tb_cell
def _tb_cell(c, i):
    if type(c) is MDatetime:
        fmt = c.fmt or _dt_default_fmt(c)
        return _dt_format(c.d[i, 0], fmt)
    if type(c) is MDuration:
        return _dur_str(c.d[i, 0], c.fmt)
    return _tb_cell_ts0(c, i)

_tb_getcol_ts0 = _tb_getcol
def _tb_getcol(c):
    if type(c) in (MDatetime, MDuration):
        return c
    return _tb_getcol_ts0(c)

_tb_numcol_ts0 = _tb_numcol
def _tb_numcol(c, name):
    if type(c) in (MDatetime, MDuration):
        return c.d
    return _tb_numcol_ts0(c, name)

# sortrows / groups / joins use .astype on numeric columns: give datetime columns a numeric view
_tb_sortrows_ts0 = _tb_sortrows
def _tb_sortrows_dt(T, *a, nargout=1):
    conv = [j for j, c in enumerate(T.cols) if type(c) in (MDatetime, MDuration)]
    if not conv:
        return _tb_sortrows_ts0(T, *a, nargout=nargout)
    T2 = MTable([c.d if j in conv else c for j, c in enumerate(T.cols)], list(T.names), T.rownames, T.desc)
    r = _tb_sortrows_ts0(T2, *a, nargout=2)
    order = (np.asarray(_n(r[1])).ravel() - 1).astype(int)
    out = _tb_rows_take(T, order)
    return (out, r[1]) if nargout >= 2 else out
_tb_only('sortrows', _tb_sortrows_dt)

_tb_dsetcol0 = _tb_setcol

# readtable: recognise date columns
_readtable_ts0 = _BI['readtable']
@bi('readtable')
def _b_readtable_ts(*a, nargout=1):
    T = _readtable_ts0(*a, nargout=nargout)
    for j, c in enumerate(T.cols):
        if type(c) is MCell and c.a.shape[0]:
            vals = [str(v) for v in c.a[:, 0]]
            nonempty = [v for v in vals if v.strip()]
            if not nonempty:
                continue
            try:
                d = np.array([_parse_date(v) for v in vals], dtype=float).reshape(-1, 1)
            except MError:
                continue
            T.cols[j] = MDatetime(d, None)
    return T

# writetable: datetime columns as ISO text
_writetable_ts0 = _BI['writetable']
@bi('writetable')
def _b_writetable_ts(T, *a, nargout=1):
    if type(T) is MTable and any(type(c) in (MDatetime, MDuration) for c in T.cols):
        cols = []
        for c in T.cols:
            if type(c) is MDatetime:
                f = 'yyyy-MM-dd HH:mm:ss' if _dt_default_fmt(c).endswith('ss') else 'yyyy-MM-dd'
                cols.append(MCell(np.array([[_dt_format(v, f) if not np.isnan(v) else ''] for v in c.d[:, 0]], dtype=object).reshape(-1, 1)))
            elif type(c) is MDuration:
                cols.append(MCell(np.array([[_dur_str(v, c.fmt)] for v in c.d[:, 0]], dtype=object).reshape(-1, 1)))
            else:
                cols.append(c)
        T = MTable(cols, list(T.names), T.rownames, T.desc)
    return _writetable_ts0(T, *a, nargout=nargout)

# =====================================================================================
# TIME SERIES MODELS
# =====================================================================================
@bi('lagmatrix')
def _b_lagmatrix(Y, lags, nargout=1):
    X = np.asarray(_n(Y), dtype=float)
    row = X.ndim == 2 and X.shape[0] == 1
    if row:
        X = X.T
    L = [int(v) for v in _flat(lags)]
    n, k = X.shape
    out = []
    for lag in L:
        Z = np.full((n, k), np.nan)
        if lag >= 0:
            if lag < n:
                Z[lag:] = X[:n - lag]
        else:
            if -lag < n:
                Z[:n + lag] = X[-lag:]
        out.append(Z)
    return _r(np.hstack(out) if out else np.zeros((n, 0)))

def _tsmodel(kind, f, h):
    h = dict(h)
    h['model'] = kind
    return MStruct(f, h)

def _is_tsm(x, kind=None):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') in ('varm', 'arima') and (kind is None or x.h['model'] == kind)

@bi('varm')
def _b_varm(n=None, p=None, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    if type(n) is str:
        o = {_s(x).lower(): y for x, y in zip(([n, p] + list(a))[0::2], ([n, p] + list(a))[1::2])}
        if 'constant' not in o or 'ar' not in o:
            raise MError("varm: use varm(numSeries, numLags) in this simulator.")
        raise MError("varm with fixed coefficients is not supported in this simulator; use varm(numSeries, numLags).")
    k, p = int(_f(n)), int(_f(p))
    ar = np.empty((1, p), dtype=object)
    for i in range(p):
        ar[0, i] = np.full((k, k), np.nan)
    names = None
    if 'seriesnames' in o:
        names = [_s(x) for x in o['seriesnames'].a.ravel(order='F')]
    f = {'Description': '%d-Dimensional VAR(%d) Model' % (k, p), 'SeriesNames': MCell(np.array([names or ['Y%d' % (i + 1) for i in range(k)]], dtype=object)),
         'NumSeries': float(k), 'P': float(p), 'Constant': np.full((k, 1), np.nan), 'AR': MCell(ar), 'Trend': np.zeros((k, 1)),
         'Beta': np.zeros((k, 0)), 'Covariance': np.full((k, k), np.nan)}
    return _tsmodel('varm', f, {'k': k, 'p': p, 'est': False})

def _var_design(Y, p, Y0=None):
    T, k = Y.shape
    full = np.vstack([Y0, Y]) if Y0 is not None else Y
    off = Y0.shape[0] if Y0 is not None else p
    rows = range(off, full.shape[0])
    X = np.array([[1.0] + list(np.concatenate([full[t - l] for l in range(1, p + 1)])) for t in rows])
    Z = full[off:]
    return X, Z

def _var_estimate(Mdl, Y, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    Yv = np.asarray(_n(Y), dtype=float)
    k, p = Mdl.h['k'], Mdl.h['p']
    if Yv.shape[1] != k:
        raise MError('The number of columns of Y (%d) must equal NumSeries (%d).' % (Yv.shape[1], k))
    Y0 = np.asarray(_n(o['y0']), dtype=float) if 'y0' in o else None
    if Y0 is not None:
        Y0 = Y0[-p:]
    X, Z = _var_design(Yv, p, Y0)
    ok = ~(np.isnan(X).any(axis=1) | np.isnan(Z).any(axis=1))
    X, Z = X[ok], Z[ok]
    T = X.shape[0]
    B, *_ = np.linalg.lstsq(X, Z, rcond=None)
    E = Z - X @ B
    S = E.T @ E / T
    XtXi = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.outer(np.diag(XtXi), np.diag(S)))   # (1+kp) x k
    c = B[0].reshape(-1, 1)
    ars = np.empty((1, p), dtype=object)
    ses = np.empty((1, p), dtype=object)
    for l in range(p):
        ars[0, l] = B[1 + l * k:1 + (l + 1) * k].T.copy()
        ses[0, l] = se[1 + l * k:1 + (l + 1) * k].T.copy()
    f = dict(Mdl.f)
    f['Constant'] = _r(c)
    f['AR'] = MCell(ars)
    f['Covariance'] = _r(S)
    sign, logdet = np.linalg.slogdet(S)
    logL = -0.5 * T * (k * math.log(2 * math.pi) + logdet + k)
    stab = np.max(np.abs(np.linalg.eigvals(_var_companion(B[1:].T, k, p)))) < 1
    f['Description'] = '%s %d-Dimensional VAR(%d) Model' % ('AR-Stationary' if stab else 'AR-Nonstationary', k, p)
    E_full = np.full((Yv.shape[0] - (0 if Y0 is not None else p), k), np.nan)
    E_full[ok] = E
    EstMdl = _tsmodel('varm', f, {'k': k, 'p': p, 'est': True, 'B': B, 'se': se, 'S': S, 'T': T, 'logL': logL, 'E': E_full})
    SE = MStruct({'Constant': _r(se[0].reshape(-1, 1)), 'AR': MCell(ses), 'Trend': np.zeros((k, 1)), 'Beta': np.zeros((k, 0))})
    out = [EstMdl, SE, float(logL), _r(E_full)]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else EstMdl

def _var_companion(A, k, p):
    C = np.zeros((k * p, k * p))
    C[:k, :] = A
    if p > 1:
        C[k:, :-k] = np.eye(k * (p - 1))
    return C

def _var_summarize(M):
    h = M.h
    k, p, B, se = h['k'], h['p'], h['B'], h['se']
    names = []
    vals, ses = [], []
    for i in range(k):
        names.append('Constant(%d)' % (i + 1)); vals.append(B[0, i]); ses.append(se[0, i])
    for l in range(p):
        for i in range(k):
            for j in range(k):
                names.append('AR{%d}(%d,%d)' % (l + 1, i + 1, j + 1)); vals.append(B[1 + l * k + j, i]); ses.append(se[1 + l * k + j, i])
    vals, ses = np.array(vals), np.array(ses)
    tst = vals / ses
    pv = 2 * _sp_stats().norm.sf(np.abs(tst))
    npar = len(vals) + k * (k + 1) // 2
    T = h['T']
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % T, '    Number of Estimated Parameters: %d' % len(vals),
             '    LogLikelihood: %.6g' % h['logL'], '    AIC: %.6g' % (2 * npar - 2 * h['logL']), '    BIC: %.6g' % (npar * math.log(T) - 2 * h['logL']), '']
    w = max(len(s) for s in names) + 4
    lines.append(' ' * w + '    Value     StandardError    TStatistic      PValue  ')
    lines.append(' ' * w + '   _______    _____________    __________    __________')
    lines.append('')
    for nm, v, s_, t_, p_ in zip(names, vals, ses, tst, pv):
        lines.append('    ' + nm.ljust(w - 4) + '%10.4g %16.4g %13.4g %13.4g' % (v, s_, t_, p_))
    lines += ['', '   Innovations Covariance Matrix:', _body(_r(h['S'])), '   Innovations Correlation Matrix:']
    d = np.sqrt(np.diag(h['S']))
    lines.append(_body(_r(h['S'] / np.outer(d, d))))
    _out('\n'.join(lines) + '\n')

def _var_irf(M, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    if not M.h.get('est'):
        raise MError('irf requires an estimated model (use estimate first).')
    k, p, B = M.h['k'], M.h['p'], M.h['B']
    H = int(_f(o.get('numobs', 20)))
    method = _s(o.get('method', 'orthogonalized')).lower()
    S = M.h['S']
    A = B[1:].T
    C = _var_companion(A, k, p)
    if method == 'orthogonalized':
        P = np.linalg.cholesky(S)
    elif method == 'generalized':
        P = S / np.sqrt(np.diag(S)).reshape(1, -1)
    else:
        raise MError("irf: Method '%s' is not supported in this simulator." % method)
    R = np.zeros((H, k, k))
    Psi = np.eye(k * p)
    for t in range(H):
        Phi = Psi[:k, :k]
        R[t] = (Phi @ P).T   # [shock j, response i]
        Psi = C @ Psi
    if nargout == 0:
        names = [_s(x) for x in M.f['SeriesNames'].a.ravel(order='F')]
        _BI['figure']('Name', 'Impulse responses', nargout=0)
        for j in range(k):
            for i in range(k):
                _BI['subplot'](float(k), float(k), float(i * k + j + 1), nargout=0)
                _BI['plot'](np.arange(H, dtype=float).reshape(1, -1), R[:, j, i].reshape(1, -1), 'LineWidth', 1.2, nargout=0)
                _BI['title']('%s → %s' % (names[j], names[i]), nargout=0)
        return None
    return R

def _var_forecast(M, h, Y0=None, *a, nargout=1):
    k, p, B, S = M.h['k'], M.h['p'], M.h['B'], M.h['S']
    H = int(_f(h))
    hist = np.asarray(_n(Y0), dtype=float)[-p:] if Y0 is not None else None
    if hist is None or hist.shape[0] < p:
        raise MError('forecast requires at least P presample observations in Y0.')
    A = B[1:].T
    C = _var_companion(A, k, p)
    out = np.zeros((H, k))
    buf = list(hist)
    for t in range(H):
        x = np.concatenate([buf[-l] for l in range(1, p + 1)])
        y = B[0] + A @ x
        out[t] = y
        buf.append(y)
    mse = []
    Psi = np.eye(k * p)
    acc = np.zeros((k, k))
    for t in range(H):
        Phi = Psi[:k, :k]
        acc = acc + Phi @ S @ Phi.T
        mse.append(acc.copy())
        Psi = C @ Psi
    if nargout >= 2:
        cm = np.empty((H, 1), dtype=object)
        for t in range(H):
            cm[t, 0] = _r(mse[t])
        return _r(out), MCell(cm)
    return _r(out)

def _var_simulate(M, n, *a, nargout=1):
    k, p, B, S = M.h['k'], M.h['p'], M.h['B'], M.h['S']
    T = int(_f(n))
    A = B[1:].T
    L = np.linalg.cholesky(S)
    burn = 100
    y = [np.zeros(k)] * p
    out = []
    for t in range(T + burn):
        x = np.concatenate([y[-l] for l in range(1, p + 1)])
        e = L @ _R.rs.standard_normal(k)
        yt = B[0] + A @ x + e
        y.append(yt)
        out.append(yt)
    return _r(np.array(out[burn:]))

# ---- ARIMA(p,d,q) with exact Gaussian likelihood (Kalman filter on the ARMA part)
@bi('arima')
def _b_arima(*a, nargout=1):
    if len(a) >= 3 and all(type(v) is not str for v in a[:3]):
        p, d, q = (int(_f(v)) for v in a[:3])
        rest = a[3:]
    else:
        p, d, q = 0, 0, 0
        rest = a
    o = {_s(rest[i]).lower(): rest[i + 1] for i in range(0, len(rest) - 1, 2) if type(rest[i]) is str}
    if 'arlags' in o:
        p = int(max(_flat(o['arlags'])))
    if 'malags' in o:
        q = int(max(_flat(o['malags'])))
    if 'd' in o:
        d = int(_f(o['d']))
    fixc = None
    if 'constant' in o:
        fixc = float(_f(o['constant']))
    def cellvals(v):
        if type(v) is MCell:
            return [float(_f(x)) for x in v.a.ravel(order='F')]
        return [float(x) for x in _flat(v)]
    if 'ar' in o or 'ma' in o or 'variance' in o:
        phi = cellvals(o['ar']) if 'ar' in o else [0.0] * p
        th = cellvals(o['ma']) if 'ma' in o else [0.0] * q
        s2 = float(_f(o['variance'])) if 'variance' in o else np.nan
        if not (any(np.isnan(phi)) or any(np.isnan(th)) or np.isnan(s2) or fixc is None):
            p, q = len(phi), len(th)
            def cr(v):
                cc = np.empty((1, len(v)), dtype=object)
                for i, x in enumerate(v):
                    cc[0, i] = float(x)
                return MCell(cc)
            f = {'Description': 'ARIMA(%d,%d,%d) Model (Gaussian Distribution)' % (p, d, q), 'Distribution': MStruct({'Name': 'Gaussian'}),
                 'P': float(p + d), 'D': float(d), 'Q': float(q), 'Constant': fixc, 'AR': cr(phi), 'MA': cr(th), 'Variance': s2}
            return _tsmodel('arima', f, {'p': p, 'd': d, 'q': q, 'fixc': fixc, 'est': True, 'c': fixc, 'phi': np.array(phi), 'theta': np.array(th),
                                         's2': s2, 'names': [], 'vals': np.zeros(0), 'se': np.zeros(0), 'logL': np.nan, 'n': 0, 'y': None, 'res': None})
        raise MError('arima: specify all of Constant, AR, MA (if any) and Variance to fix a model in this simulator, or use arima(p,d,q) and estimate.')
    def nancell(n):
        c = np.empty((1, n), dtype=object)
        for i in range(n):
            c[0, i] = np.nan
        return MCell(c)
    f = {'Description': 'ARIMA(%d,%d,%d) Model (Gaussian Distribution)' % (p, d, q), 'Distribution': MStruct({'Name': 'Gaussian'}),
         'P': float(p + d), 'D': float(d), 'Q': float(q), 'Constant': np.nan if fixc is None else fixc, 'AR': nancell(p), 'MA': nancell(q), 'Variance': np.nan}
    return _tsmodel('arima', f, {'p': p, 'd': d, 'q': q, 'fixc': fixc, 'est': False})

def _arma_ss(phi, theta):
    r = max(len(phi), len(theta) + 1, 1)
    ph = np.zeros(r); ph[:len(phi)] = phi
    th = np.zeros(r - 1); th[:len(theta)] = theta
    T = np.zeros((r, r)); T[:, 0] = ph
    if r > 1:
        T[:-1, 1:] = np.eye(r - 1)
    R = np.concatenate([[1.0], th]).reshape(-1, 1)
    return T, R

def _arma_loglik(w, c, phi, theta, s2, need_res=False):
    """exact Gaussian log likelihood of w_t - mu where mu = c / (1 - sum phi)"""
    sp = 1 - np.sum(phi)
    mu = c / sp if abs(sp) > 1e-10 else 0.0
    x = w - mu
    T, R = _arma_ss(phi, theta)
    r = T.shape[0]
    Q = R @ R.T
    try:
        from scipy.linalg import solve_discrete_lyapunov
        P = solve_discrete_lyapunov(T, Q)
    except Exception:
        return -np.inf, None
    if not np.all(np.isfinite(P)) or np.max(np.abs(np.linalg.eigvals(T))) >= 1:
        return -np.inf, None
    a = np.zeros(r)
    ll = 0.0
    res = np.zeros(len(x))
    for t in range(len(x)):
        F = P[0, 0]
        if F <= 0:
            return -np.inf, None
        v = x[t] - a[0]
        res[t] = v
        ll += -0.5 * (math.log(2 * math.pi * s2 * F) + v * v / (s2 * F))
        K = P[:, 0] / F
        a = T @ (a + K * v)
        P = T @ (P - np.outer(K, P[0, :])) @ T.T + Q
    return ll, res

def _arima_estimate(Mdl, y, *a, nargout=1):
    from scipy.optimize import minimize
    p, d, q, fixc = Mdl.h['p'], Mdl.h['d'], Mdl.h['q'], Mdl.h['fixc']
    yv = np.asarray(_n(y), dtype=float).ravel()
    yv = yv[~np.isnan(yv)]
    w = np.diff(yv, d) if d else yv.copy()
    n = len(w)
    # starting values: AR by OLS, MA zero
    c0 = float(np.mean(w)) * (1 - 0)
    phi0 = np.zeros(p)
    if p:
        X = np.column_stack([np.ones(n - p)] + [w[p - i - 1:n - i - 1] for i in range(p)])
        b, *_ = np.linalg.lstsq(X, w[p:], rcond=None)
        c0, phi0 = b[0], b[1:]
        if np.max(np.abs(np.roots(np.concatenate([[1], -phi0])))) >= 0.99 if p else False:
            phi0 = phi0 * 0.5
    theta0 = np.zeros(q)
    s20 = float(np.var(w)) if n > 1 else 1.0
    estc = fixc is None
    def unpack(z):
        i = 0
        c = z[i] if estc else fixc
        i += 1 if estc else 0
        phi = z[i:i + p]; i += p
        th = z[i:i + q]; i += q
        s2 = math.exp(z[i])
        return c, phi, th, s2
    def nll(z):
        c, phi, th, s2 = unpack(z)
        if q and np.max(np.abs(np.roots(np.concatenate([[1], th])) if q else [0])) >= 1:
            return 1e10
        ll, _ = _arma_loglik(w, c, phi, th, s2)
        return -ll if np.isfinite(ll) else 1e10
    z0 = np.concatenate([[c0] if estc else [], phi0, theta0, [math.log(max(s20, 1e-8))]])
    best = None
    for meth in ('BFGS', 'Nelder-Mead'):
        r = minimize(nll, z0 if best is None else best.x, method=meth, options={'maxiter': 2000, 'gtol': 1e-8} if meth == 'BFGS' else {'maxiter': 20000, 'xatol': 1e-10, 'fatol': 1e-12})
        if best is None or r.fun < best.fun - 1e-12:
            best = r
    z = best.x
    c, phi, th, s2 = unpack(z)
    # standard errors from numerical Hessian in natural parameters (variance itself)
    nat = np.concatenate([[c] if estc else [], phi, th, [s2]])
    def nll_nat(v):
        zz = np.array(v, dtype=float)
        if zz[-1] <= 0:
            return 1e10
        zz[-1] = math.log(zz[-1])
        return nll(zz)
    k = len(nat)
    Hm = np.zeros((k, k))
    hstep = np.maximum(np.abs(nat), 1e-2) * 1e-4
    for i in range(k):
        for j in range(i, k):
            ei = np.zeros(k); ej = np.zeros(k)
            ei[i] = hstep[i]; ej[j] = hstep[j]
            v = (nll_nat(nat + ei + ej) - nll_nat(nat + ei - ej) - nll_nat(nat - ei + ej) + nll_nat(nat - ei - ej)) / (4 * hstep[i] * hstep[j])
            Hm[i, j] = Hm[j, i] = v
    try:
        cov = np.linalg.inv(Hm)
        se = np.sqrt(np.clip(np.diag(cov), 0, None))
    except np.linalg.LinAlgError:
        cov = np.full((k, k), np.nan); se = np.full(k, np.nan)
    ll, res = _arma_loglik(w, c, phi, th, s2)
    def cellrow(v):
        cc = np.empty((1, len(v)), dtype=object)
        for i, x in enumerate(v):
            cc[0, i] = float(x)
        return MCell(cc)
    f = dict(Mdl.f)
    f['Constant'] = float(c); f['AR'] = cellrow(phi); f['MA'] = cellrow(th); f['Variance'] = float(s2)
    names = (['Constant'] if estc else []) + ['AR{%d}' % (i + 1) for i in range(p)] + ['MA{%d}' % (i + 1) for i in range(q)] + ['Variance']
    EstMdl = _tsmodel('arima', f, {'p': p, 'd': d, 'q': q, 'fixc': fixc, 'est': True, 'c': c, 'phi': phi, 'theta': th, 's2': s2,
                                   'names': names, 'vals': nat, 'se': se, 'logL': ll, 'n': n, 'y': yv, 'res': res, 'cov': cov})
    out = [EstMdl, _r(cov), float(ll)]
    return tuple(out[:nargout]) if nargout > 1 else EstMdl

def _arima_summarize(M):
    h = M.h
    tst = h['vals'] / h['se']
    pv = 2 * _sp_stats().norm.sf(np.abs(tst))
    k = len(h['vals'])
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['n'], '    Number of Estimated Parameters: %d' % k,
             '    LogLikelihood: %.6g' % h['logL'], '    AIC: %.6g' % (2 * k - 2 * h['logL']), '    BIC: %.6g' % (k * math.log(h['n']) - 2 * h['logL']), '']
    lines.append('                 Value      StandardError    TStatistic      PValue  ')
    lines.append('                ________    _____________    __________    __________')
    lines.append('')
    for nm, v, s_, t_, p_ in zip(h['names'], h['vals'], h['se'], tst, pv):
        lines.append('    ' + nm.ljust(10) + '%12.6g %14.6g %13.4g %13.4g' % (v, s_, t_, p_))
    _out('\n'.join(lines) + '\n\n')

def _arima_forecast(M, h, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    H = int(_f(h))
    hp = M.h
    y = np.asarray(_n(o['y0']), dtype=float).ravel() if 'y0' in o else hp['y']
    if y is None:
        raise MError("forecast: give presample data with 'Y0' for a model that was not estimated.")
    d, phi, th, c, s2 = hp['d'], hp['phi'], hp['theta'], hp['c'], hp['s2']
    w = np.diff(y, d) if d else y.copy()
    # residuals by filtering the full history, then recursive forecasts
    _, res = _arma_loglik(w, c, phi, th, s2)
    sp_ = 1 - np.sum(phi)
    mu = c / sp_ if abs(sp_) > 1e-10 else 0.0
    T_, R_ = _arma_ss(phi, th)
    # state at end of sample via filter
    x = w - mu
    r = T_.shape[0]
    from scipy.linalg import solve_discrete_lyapunov
    P = solve_discrete_lyapunov(T_, R_ @ R_.T)
    at = np.zeros(r)
    for t in range(len(x)):
        F = P[0, 0]; v = x[t] - at[0]; K = P[:, 0] / F
        at = T_ @ (at + K * v); P = T_ @ (P - np.outer(K, P[0, :])) @ T_.T + R_ @ R_.T
    wf = np.zeros(H); mse = np.zeros(H)
    a_ = at.copy(); P_ = P.copy()
    for t in range(H):
        wf[t] = a_[0] + mu
        mse[t] = s2 * P_[0, 0]
        a_ = T_ @ a_
        P_ = T_ @ P_ @ T_.T + R_ @ R_.T
    # integrate d times; MSE through the psi weights of the integrated process
    yf = wf.copy()
    if d:
        hist = y.copy()
        for k in range(d, 0, -1):
            pass
        levels = [np.diff(y, j) for j in range(d)]
        cur = wf
        for j in range(d - 1, -1, -1):
            cur = levels[j][-1] + np.cumsum(cur)
        yf = cur
        # MSE: psi weights of ARIMA
        ar_full = np.concatenate([[1.0], -np.asarray(phi)])
        for _ in range(d):
            ar_full = np.convolve(ar_full, [1.0, -1.0])
        ma_full = np.concatenate([[1.0], np.asarray(th)])
        psi = np.zeros(H); psi[0] = 1.0
        for j in range(1, H):
            v = ma_full[j] if j < len(ma_full) else 0.0
            for i in range(1, min(j, len(ar_full) - 1) + 1):
                v -= ar_full[i] * psi[j - i]
            psi[j] = v
        mse = s2 * np.cumsum(psi ** 2)
    if nargout >= 2:
        return _r(yf.reshape(-1, 1)), _r(mse.reshape(-1, 1))
    return _r(yf.reshape(-1, 1))

def _arima_simulate(M, n, *a, nargout=1):
    hp = M.h
    if not hp.get('est'):
        raise MError('simulate requires an estimated or fully specified model.')
    T = int(_f(n)); d, phi, th, c, s2 = hp['d'], hp['phi'], hp['theta'], hp['c'], hp['s2']
    burn = 200
    e = _R.rs.standard_normal(T + burn) * math.sqrt(s2)
    w = np.zeros(T + burn)
    for t in range(T + burn):
        v = c + e[t]
        for i, ph in enumerate(phi):
            if t - i - 1 >= 0:
                v += ph * w[t - i - 1]
        for j, tq in enumerate(th):
            if t - j - 1 >= 0:
                v += tq * e[t - j - 1]
        w[t] = v
    y = w[burn:]
    for _ in range(d):
        y = np.cumsum(y)
    return _r(y.reshape(-1, 1))

def _tsm_dispatch(name, fn_var, fn_arima):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and _is_tsm(a[0], 'varm'):
            return fn_var(*a, nargout=nargout)
        if a and _is_tsm(a[0], 'arima'):
            return fn_arima(*a, nargout=nargout)
        if base is None:
            raise MError('%s: unsupported input.' % name)
        return base(*a, nargout=nargout)
    _BI[name] = w
_tsm_dispatch('estimate', _var_estimate, _arima_estimate)
_tsm_dispatch('forecast', _var_forecast, _arima_forecast)
_tsm_dispatch('simulate', _var_simulate, _arima_simulate)
_tsm_dispatch('irf', _var_irf, lambda M, *a, nargout=1: _arima_irf(M, *a, nargout=nargout))
_tsm_dispatch('summarize', lambda M, nargout=1: _var_summarize(M), lambda M, nargout=1: _arima_summarize(M))
_tsm_dispatch('infer', lambda M, Y, *a, nargout=1: _r(M.h['E']), lambda M, y, *a, nargout=1: _r(_arma_loglik(np.diff(np.asarray(_n(y), float).ravel(), M.h['d']) if M.h['d'] else np.asarray(_n(y), float).ravel(), M.h['c'], M.h['phi'], M.h['theta'], M.h['s2'])[1].reshape(-1, 1)))

def _arima_irf(M, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    H = int(_f(o.get('numobs', 20)))
    hp = M.h
    ar_full = np.concatenate([[1.0], -np.asarray(hp['phi'])])
    for _ in range(hp['d']):
        ar_full = np.convolve(ar_full, [1.0, -1.0])
    ma_full = np.concatenate([[1.0], np.asarray(hp['theta'])])
    psi = np.zeros(H); psi[0] = 1.0
    for j in range(1, H):
        v = ma_full[j] if j < len(ma_full) else 0.0
        for i in range(1, min(j, len(ar_full) - 1) + 1):
            v -= ar_full[i] * psi[j - i]
        psi[j] = v
    if nargout == 0:
        _BI['stem'](np.arange(H, dtype=float).reshape(1, -1), psi.reshape(1, -1), nargout=0)
        _BI['title']('Impulse Response', nargout=0)
        return None
    return _r(psi.reshape(-1, 1))

_dispstr_tsm0 = _dispstr
def _dispstr(name, x):
    if _is_tsm(x):
        if x.h.get('model') == 'arima':
            h = x.h
            if h.get('est'):
                lines = ['%s = ' % name, '', '  arima with properties:', '', '     Description: "%s"' % x.f['Description'],
                         '        Constant: %s' % _g(h['c'], 5)] + ['           AR{%d}: %s' % (i + 1, _g(v, 5)) for i, v in enumerate(h['phi'])] + \
                        ['           MA{%d}: %s' % (i + 1, _g(v, 5)) for i, v in enumerate(h['theta'])] + ['        Variance: %s' % _g(h['s2'], 5)]
            else:
                lines = ['%s = ' % name, '', '  arima with properties:', '', '     Description: "%s"' % x.f['Description'],
                         '               P: %d' % int(x.f['P']), '               D: %d' % int(x.f['D']), '               Q: %d' % int(x.f['Q']),
                         '        Constant: NaN', '              AR: {%s} at lag [%s]' % (' '.join(['NaN'] * h['p']), ' '.join(str(i + 1) for i in range(h['p']))),
                         '              MA: {%s} at lag [%s]' % (' '.join(['NaN'] * h['q']), ' '.join(str(i + 1) for i in range(h['q']))), '        Variance: NaN']
            return '\n'.join(lines) + '\n\n'
        h = x.h
        k, p = h['k'], h['p']
        lines = ['%s = ' % name, '', '  varm with properties:', '', '     Description: "%s"' % x.f['Description'],
                 '     SeriesNames: %s' % ' '.join('"%s"' % _s(v) for v in x.f['SeriesNames'].a.ravel(order='F')),
                 '       NumSeries: %d' % k, '               P: %d' % p,
                 '        Constant: [%d×1 vector%s]' % (k, '' if h.get('est') else ' of NaNs'),
                 '              AR: {%d×%d matrices%s} at lags [%s]' % (k, k, '' if h.get('est') else ' of NaNs', ' '.join(str(i + 1) for i in range(p))),
                 '           Trend: [%d×1 vector of zeros]' % k, '            Beta: [%d×0 matrix]' % k,
                 '      Covariance: [%d×%d matrix%s]' % (k, k, '' if h.get('est') else ' of NaNs')]
        return '\n'.join(lines) + '\n\n'
    return _dispstr_tsm0(name, x)

_class_tsm0 = _class
def _class(x):
    if _is_tsm(x):
        return x.h['model']
    return _class_tsm0(x)

_ws_value_tsm0 = _ws_value
def _ws_value(v):
    if _is_tsm(v):
        return '1×1 ' + v.h['model']
    return _ws_value_tsm0(v)

_init_ns()
for _k in ('MDatetime', 'MDuration', 'MCalDur'):
    _NS[_k] = globals()[_k]

def _ts_isequal(a, b, *more, nargout=1):
    def key(x):
        if type(x) in (MDatetime, MDuration):
            return (type(x), x.d)
        if type(x) is MCalDur:
            return (MCalDur, np.vstack([x.mo, x.dd]))
        return (None, None)
    ka, kb = key(a), key(b)
    if ka[0] is None or ka[0] is not kb[0] or ka[1].shape != kb[1].shape:
        return False
    ok = bool(np.all((ka[1] == kb[1]) | (np.isnan(ka[1]) & np.isnan(kb[1])))) if ka[0] is not MCalDur else bool(np.all(ka[1] == kb[1]))
    return ok and all(_ts_isequal(a, m) for m in more)
for _nm in ('isequal', 'isequaln'):
    _b0 = _BI[_nm]
    _BI[_nm] = (lambda base: (lambda *a, nargout=1: _ts_isequal(*a) if any(type(x) in _TSX for x in a[:2]) else base(*a, nargout=nargout)))(_b0)
_init_ns()


# =====================================================================================
# DYNARE-MINI: BAYESIAN ESTIMATION (varobs, estimated_params, estimation)
# Kalman filter likelihood of the first-order solution, posterior mode, Metropolis-Hastings
# =====================================================================================
def _ig1_spec(mu, sd):
    """inverse gamma type 1 (for standard deviations): (s, nu) from mean and std, as in Dynare"""
    from scipy.special import gammaln
    from scipy.optimize import brentq
    if not np.isfinite(sd):
        nu = 2.0
        return 2.0 * mu * mu / math.pi, nu
    def f(nu):
        s = 2.0 * mu * mu * math.exp(2 * (gammaln(nu / 2) - gammaln((nu - 1) / 2)))
        return s / (nu - 2) - mu * mu - sd * sd
    lo, hi = 2.0 + 1e-8, 2.0 + 1.0
    while f(hi) > 0 and hi < 1e7:
        hi *= 2
    nu = brentq(f, lo, hi, xtol=1e-12)
    s = 2.0 * mu * mu * math.exp(2 * (gammaln(nu / 2) - gammaln((nu - 1) / 2)))
    return s, nu

class _Prior(object):
    def __init__(self, shape, mean, std, p3, p4):
        self.shape, self.mean, self.std = shape, mean, std
        st = _sp_stats()
        if shape == 'normal':
            self.lb, self.ub = -np.inf, np.inf
            self.fr = st.norm(mean, std)
        elif shape == 'beta':
            a_, b_ = (0.0 if p3 is None else p3), (1.0 if p4 is None else p4)
            m, s_ = (mean - a_) / (b_ - a_), std / (b_ - a_)
            k = m * (1 - m) / (s_ * s_) - 1
            if k <= 0:
                raise MError('Dynare: the beta prior with mean %g and std %g is not possible.' % (mean, std))
            self.fr = st.beta(m * k, (1 - m) * k, loc=a_, scale=b_ - a_)
            self.lb, self.ub = a_, b_
        elif shape == 'gamma':
            a_ = 0.0 if p3 is None else p3
            m = mean - a_
            self.fr = st.gamma(m * m / (std * std), loc=a_, scale=std * std / m)
            self.lb, self.ub = a_, np.inf
        elif shape in ('inv_gamma', 'inv_gamma1'):
            s, nu = _ig1_spec(mean, std)
            self.s, self.nu = s, nu
            self.lb, self.ub = 0.0, np.inf
            self.fr = None
            self.std = std
        elif shape == 'inv_gamma2':
            alpha = 2.0 + mean * mean / (std * std) if np.isfinite(std) else 2.0
            self.fr = st.invgamma(alpha, scale=mean * (alpha - 1))
            self.lb, self.ub = 0.0, np.inf
        elif shape == 'uniform':
            if p3 is None or p4 is None:
                if mean is not None and std is not None and np.isfinite(std):
                    h = std * math.sqrt(3)
                    p3, p4 = mean - h, mean + h
                else:
                    raise MError('Dynare: uniform_pdf needs its bounds (… uniform_pdf, , , lower, upper;)')
            self.fr = st.uniform(p3, p4 - p3)
            self.lb, self.ub = p3, p4
            self.mean = (p3 + p4) / 2; self.std = (p4 - p3) / math.sqrt(12)
        else:
            raise MError("Dynare: prior shape '%s' is not supported in this simulator." % shape)
    def logpdf(self, x):
        if x < self.lb or x > self.ub:
            return -np.inf
        if self.shape in ('inv_gamma', 'inv_gamma1'):
            from scipy.special import gammaln
            if x <= 0:
                return -np.inf
            nu, s = self.nu, self.s
            return math.log(2) - gammaln(nu / 2) + (nu / 2) * math.log(s / 2) - (nu + 1) * math.log(x) - s / (2 * x * x)
        v = self.fr.logpdf(x)
        return float(v) if np.isfinite(v) else -np.inf
    def pdf_grid(self, lo, hi, n=200):
        xs = np.linspace(lo, hi, n)
        return xs, np.array([math.exp(self.logpdf(x)) if np.isfinite(self.logpdf(x)) else 0.0 for x in xs])
    def short(self):
        return {'normal': 'norm', 'beta': 'beta', 'gamma': 'gamm', 'inv_gamma': 'invg', 'inv_gamma1': 'invg', 'inv_gamma2': 'invg2', 'uniform': 'unif'}[self.shape]

def _dyn_parse_estparams(M):
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    items = []
    for t, line in M.estparams:
        parts = [x.strip() for x in t.split(',')]
        kind = 'param'
        head = parts[0]
        m = re.match(r'^stderr\s+([A-Za-z_]\w*)$', head)
        if m:
            kind, name = 'stderr', m.group(1)
            if name not in M.exo:
                if name in M.endo:
                    _dyn_err('measurement errors (stderr on observed variables) are not supported in this simulator', line)
                _dyn_err("stderr: '%s' is not an exogenous variable" % name, line)
        elif re.match(r'^corr\b', head):
            _dyn_err('estimating correlations of shocks is not supported in this simulator', line)
        else:
            name = head
            if name not in M.params:
                _dyn_err("'%s' in estimated_params is not a parameter" % name, line)
        rest = parts[1:]
        k = next((i for i, x in enumerate(rest) if x.lower().endswith('_pdf')), None)
        if k is None:
            _dyn_err('maximum likelihood estimation (no prior) is not supported in this simulator; give a prior such as beta_pdf', line)
        num = lambda x: None if x == '' else (np.inf if x.lower() in ('inf', '+inf') else (-np.inf if x.lower() == '-inf' else _dyn_num(x, pv, M, line)))
        pre = [num(x) for x in rest[:k]]
        shape = rest[k].lower()[:-4]
        post = [num(x) for x in rest[k + 1:]] + [None] * 4
        mean, std, p3, p4 = post[0], post[1], post[2], post[3]
        pr = _Prior(shape, mean, std, p3, p4)
        init = pre[0] if len(pre) >= 1 and pre[0] is not None else (pr.mean if pr.mean is not None else 0.5)
        lb = pre[1] if len(pre) >= 3 and pre[1] is not None else pr.lb
        ub = pre[2] if len(pre) >= 3 and pre[2] is not None else pr.ub
        items.append({'kind': kind, 'name': name, 'prior': pr, 'init': float(init), 'lb': float(lb), 'ub': float(ub)})
    if not items:
        _dyn_err('estimation needs an estimated_params block')
    return items

def _dyn_load_data(M, opts):
    fname = opts.get('datafile')
    if fname is None:
        _dyn_err("estimation needs the datafile option, e.g. estimation(datafile='data.csv');")
    fname = fname.strip().strip("'\"")
    cand = [fname] if '.' in fname else [fname + '.csv', fname + '.mat', fname + '.txt']
    data = None
    for f in cand:
        if f in _FS or f.split('/')[-1] in _FS:
            if f.lower().endswith('.mat'):
                import io
                from scipy.io import loadmat
                mat = loadmat(io.BytesIO(_FS[f.split('/')[-1]]))
                data = {k: np.asarray(v, dtype=float).ravel() for k, v in mat.items() if not k.startswith('__')}
            else:
                T = _BI['readtable'](f)
                data = {}
                for nm, c in zip(T.names, T.cols):
                    if type(c) is np.ndarray:
                        data[nm] = c.astype(float).ravel()
            break
    if data is None:
        _dyn_err("could not find the data file '%s' in the Current Folder (CSV with a header row, or .mat)" % fname)
    missing = [v for v in M.varobs if v not in data]
    if missing:
        _dyn_err('the data file has no column for %s' % ', '.join(missing))
    Y = np.column_stack([data[v] for v in M.varobs])
    first = int(float(opts.get('first_obs', 1)))
    Y = Y[first - 1:]
    if 'nobs' in opts:
        Y = Y[:int(float(opts['nobs']))]
    return Y

def _qz_solve(fp, f0, fm, fe):
    from scipy.linalg import ordqz
    n = fp.shape[0]
    I, Z0 = np.eye(n), np.zeros((n, n))
    A = np.block([[I, Z0], [Z0, fp]])
    B = np.block([[Z0, I], [-fm, -f0]])
    try:
        AA, BB, alpha, beta, Q, Z = ordqz(B, A, sort=lambda a, b: np.abs(a) <= np.abs(b) * (1 + 1e-6), output='complex')
    except Exception:
        return None, None, 'qz'
    with np.errstate(divide='ignore', invalid='ignore'):
        lam = np.where(np.abs(beta) > 1e-12 * np.maximum(1, np.abs(alpha)), alpha / np.where(beta == 0, 1, beta), np.inf)
    ns = int(np.sum(np.abs(lam) <= 1 + 1e-6))
    if ns != n:
        return None, None, 'bk'
    Z11 = Z[:n, :n]
    if np.linalg.cond(Z11) > 1e12:
        return None, None, 'rank'
    P = np.real(Z[n:, :n] @ np.linalg.inv(Z11))
    G = fp @ P + f0
    try:
        Qm = -np.linalg.solve(G, fe)
    except np.linalg.LinAlgError:
        return None, None, 'rank'
    return P, np.real(Qm), 'ok'

class _DynLik(object):
    """compiled model pieces for fast likelihood evaluation"""
    def __init__(self, M):
        sp = _sy()
        self.M = M
        n = len(M.dyn_endo)
        sub = {}
        for i in range(n):
            sub[M.sym_p[i]] = M.sym_0[i]
            sub[M.sym_m[i]] = M.sym_0[i]
        for e in M.sym_e:
            sub[e] = 0
        Fm = sp.Matrix(M.res)
        args = list(M.sym_par) + list(M.sym_0)
        self.jac = []
        for syms in (M.sym_p, M.sym_0, M.sym_m, M.sym_e):
            if syms:
                J = Fm.jacobian(syms).xreplace(sub)
                self.jac.append(sp.lambdify([args], J, modules='numpy'))
            else:
                self.jac.append(None)
        self.static = sp.lambdify([args], sp.Matrix([e.xreplace(sub) for e in M.res]), modules='numpy')
        self.static_jac = sp.lambdify([args], sp.Matrix([e.xreplace(sub) for e in M.res]).jacobian(M.sym_0), modules='numpy')
        self.ss_fns = None
        if M.ssmodel is not None:
            vals = {sp.Symbol(p): sp.Symbol(p) for p in M.params}
            env = {}
            exprs = []
            for lhs, ex in M.ssmodel:
                e = _dyn_expr(ex, M)
                e = e.xreplace({sp.Symbol(k): v for k, v in env.items()})
                for i, xname in enumerate(M.exo):
                    e = e.xreplace({sp.Symbol(xname): 0})
                env[lhs] = e
            outs = [env.get(v, sp.Integer(0)) for v in M.endo]
            self.ss_fns = sp.lambdify([list(M.sym_par)], outs, modules='numpy')
        self.ys_last = M.ys.copy() if hasattr(M, 'ys') else np.zeros(n)
        self.n = n
    def steady(self, pvec):
        M = self.M
        n = self.n
        if self.ss_fns is not None:
            with np.errstate(all='ignore'):
                vals = np.asarray(self.ss_fns(list(pvec)), dtype=float).ravel()
            ys = np.zeros(n)
            ys[:len(M.endo)] = vals
            ys = _dyn_fill_aux(M, ys)
            return ys if np.all(np.isfinite(ys)) else None
        from scipy.optimize import root
        f = lambda y: np.asarray(self.static(list(pvec) + list(y)), dtype=float).ravel()
        jf = lambda y: np.asarray(self.static_jac(list(pvec) + list(y)), dtype=float)
        with np.errstate(all='ignore'):
            r0 = f(self.ys_last)
        if np.all(np.isfinite(r0)) and np.max(np.abs(r0)) < 1e-10:
            return self.ys_last.copy()
        with np.errstate(all='ignore'):
            sol = root(f, self.ys_last, jac=jf, method='hybr', options={'xtol': 1e-12})
            r = f(sol.x)
        if not np.all(np.isfinite(r)) or np.max(np.abs(r)) > 1e-8:
            return None
        self.ys_last = sol.x
        return sol.x
    def solve(self, pvec):
        ys = self.steady(pvec)
        if ys is None:
            return None
        a = list(pvec) + list(ys)
        with np.errstate(all='ignore'):
            mats = [np.asarray(j(a), dtype=float).reshape(self.n, -1) if j is not None else np.zeros((self.n, 0)) for j in self.jac]
        if not all(np.all(np.isfinite(m)) for m in mats):
            return None
        P, Q, st = _qz_solve(*mats)
        if st != 'ok':
            return None
        return ys, P, Q

def _kalman_loglik(P, Q, S, ys, obs_idx, Y, presample=0, prefilter=False):
    from scipy.linalg import solve_discrete_lyapunov
    n = P.shape[0]
    QSQ = Q @ S @ Q.T
    try:
        V = solve_discrete_lyapunov(P, QSQ)
    except Exception:
        return -np.inf
    if not np.all(np.isfinite(V)):
        return -np.inf
    V = (V + V.T) / 2
    a = np.zeros(n)
    Pt = V
    mu = np.zeros(len(obs_idx)) if prefilter else ys[obs_idx]
    ll = 0.0
    oi = np.array(obs_idx)
    nobs = len(obs_idx)
    Tn = Y.shape[0]
    t = 0
    steady = False
    while t < Tn:
        y = Y[t]
        ok = ~np.isnan(y)
        if steady and ok.all():
            # steady-state Kalman filter: F and K no longer change
            v = y - mu - a[oi]
            z = Linv @ v
            if t >= presample:
                ll += const_ss - 0.5 * (z @ z)
            a = PK_a @ a + PK_v @ v
            t += 1
            continue
        steady = False
        if np.any(ok):
            idx = oi[ok]
            v = y[ok] - mu[ok] - a[idx]
            F = Pt[np.ix_(idx, idx)]
            try:
                L = np.linalg.cholesky(F)
            except np.linalg.LinAlgError:
                return -np.inf
            z = np.linalg.solve(L, v)
            if t >= presample:
                ll += -0.5 * (len(v) * math.log(2 * math.pi) + 2 * np.sum(np.log(np.diag(L))) + z @ z)
            K = np.linalg.solve(F, Pt[idx, :]).T
            a = a + K @ v
            Pnew = Pt - K @ Pt[idx, :]
        else:
            Pnew = Pt
            K = None
        a = P @ a
        Pnext = P @ Pnew @ P.T + QSQ
        if ok.all() and K is not None and np.max(np.abs(Pnext - Pt)) < 1e-11 * max(1.0, np.max(np.abs(Pt))):
            steady = True
            Fs = Pnext[np.ix_(oi, oi)]
            Ls = np.linalg.cholesky(Fs)
            Linv = np.linalg.inv(Ls)
            const_ss = -0.5 * (nobs * math.log(2 * math.pi) + 2 * np.sum(np.log(np.diag(Ls))))
            Ks = np.linalg.solve(Fs, Pnext[oi, :]).T
            Sel = np.zeros((nobs, n)); Sel[np.arange(nobs), oi] = 1.0
            PK_a = P
            PK_v = P @ Ks
        Pt = Pnext
        t += 1
    return ll

def _hpd(draws, p=0.9):
    x = np.sort(draws)
    n = len(x)
    k = int(math.floor(p * n))
    if k < 1 or n < 2:
        return x[0], x[-1]
    widths = x[k:] - x[:n - k]
    i = int(np.argmin(widths))
    return x[i], x[i + k]

def _dyn_estimation(M, opts, varlist, line):
    from scipy.optimize import minimize
    import time as _time
    if not M.varobs:
        _dyn_err('estimation needs a varobs declaration', line)
    if getattr(M, 'exo_lead', False):
        _dyn_err('models with leads of exogenous variables cannot be estimated')
    items = _dyn_parse_estparams(M)
    if len(M.varobs) > len(M.exo):
        _dyn_err('there are %d observed variables but only %d shocks (stochastic singularity). Observe at most as many variables as there are shocks.' % (len(M.varobs), len(M.exo)), line)
    Y = _dyn_load_data(M, opts)
    prefilter = int(float(opts.get('prefilter', 0))) == 1
    if prefilter:
        Y = Y - np.nanmean(Y, axis=0)
    presample = int(float(opts.get('presample', 0)))
    if 'loglinear' in opts:
        _dyn_err('the loglinear option is not supported in this simulator; write the model in logs instead', line)
    if int(float(opts.get('order', 1))) != 1:
        _dyn_err('only order=1 estimation is available in this simulator', line)
    mh_replic = int(float(opts.get('mh_replic', 20000)))
    mh_nblocks = int(float(opts.get('mh_nblocks', 2)))
    mh_jscale = float(opts.get('mh_jscale', 0.2))
    mh_drop = float(opts.get('mh_drop', 0.5))
    mode_compute = int(float(opts.get('mode_compute', 4)))
    conf = float(opts.get('mh_conf_sig', opts.get('conf_sig', 0.9)))
    nograph = 'nograph' in opts or 'nodisplay' in opts
    if mh_replic * mh_nblocks > 60000:
        _warn('Dynare-mini runs in the browser: %d Metropolis draws may take several minutes. Consider mh_replic=5000.' % (mh_replic * mh_nblocks))
    lik = _DynLik(M)
    obs_idx = [M.dyn_endo.index(v) for v in M.varobs]
    base_p = np.array(_dyn_params_vector(M), dtype=float)
    pidx = {p: i for i, p in enumerate(M.params)}
    base_S = _dyn_sigma(M).copy()
    k = len(items)

    def unpack(theta):
        pv = base_p.copy()
        sds = {}
        for it, v in zip(items, theta):
            if it['kind'] == 'param':
                pv[pidx[it['name']]] = v
            else:
                sds[M.exo.index(it['name'])] = v
        old = np.sqrt(np.diag(base_S))
        with np.errstate(invalid='ignore', divide='ignore'):
            C = np.where(np.outer(old, old) > 0, base_S / np.outer(old, old), 0.0)
        np.fill_diagonal(C, 1.0)
        sd = old.copy()
        for i, v in sds.items():
            sd[i] = v
        return pv, C * np.outer(sd, sd)

    def logprior(theta):
        lp = 0.0
        for it, v in zip(items, theta):
            if v < it['lb'] or v > it['ub']:
                return -np.inf
            lp += it['prior'].logpdf(v)
        return lp

    def logpost(theta):
        lp = logprior(theta)
        if not np.isfinite(lp):
            return -np.inf, -np.inf
        pv, S = unpack(theta)
        sol = lik.solve(pv)
        if sol is None:
            return -np.inf, -np.inf
        ys, P, Q = sol
        ll = _kalman_loglik(P, Q, S, ys, obs_idx, Y, presample, prefilter)
        if not np.isfinite(ll):
            return -np.inf, -np.inf
        return ll + lp, ll

    theta0 = np.array([it['init'] for it in items])
    lp0, _ = logpost(theta0)
    if not np.isfinite(lp0):
        _dyn_err('the log posterior is not finite at the initial values (check the steady state, the Blanchard-Kahn conditions and the priors).', line)
    t0 = _time.time()
    _out('\nEstimation: %d parameter(s), %d observation(s) of %s.\n' % (k, Y.shape[0], ', '.join(M.varobs)))
    if mode_compute != 0:
        _out('Computing the posterior mode...\n')
        bounds = [(it['lb'] if np.isfinite(it['lb']) else None, it['ub'] if np.isfinite(it['ub']) else None) for it in items]
        # keep away from the edges of the support
        bounds = [((b[0] + 1e-8 * max(1, abs(b[0]))) if b[0] is not None else None, (b[1] - 1e-8 * max(1, abs(b[1]))) if b[1] is not None else None) for b in bounds]
        f = lambda th: (lambda v: -v if np.isfinite(v) else 1e12)(logpost(th)[0])
        best = minimize(f, theta0, method='L-BFGS-B', bounds=bounds, options={'maxiter': 2000, 'ftol': 1e-12, 'gtol': 1e-7})
        r2 = minimize(f, best.x, method='Nelder-Mead', options={'maxiter': 4000 * k, 'xatol': 1e-8, 'fatol': 1e-10})
        if r2.fun < best.fun and all((b[0] is None or v >= b[0]) and (b[1] is None or v <= b[1]) for v, b in zip(r2.x, bounds)):
            best = r2
        mode = best.x
    else:
        mode = theta0
    lpm, llm = logpost(mode)
    # Hessian of minus the log posterior at the mode
    H = np.zeros((k, k))
    h = np.maximum(np.abs(mode), 1e-2) * 1e-4
    fm = lambda th: -logpost(th)[0]
    f0 = -lpm
    for i in range(k):
        for j in range(i, k):
            ei = np.zeros(k); ej = np.zeros(k)
            ei[i] = h[i]; ej[j] = h[j]
            if i == j:
                v = (fm(mode + ei) - 2 * f0 + fm(mode - ei)) / (h[i] ** 2)
            else:
                v = (fm(mode + ei + ej) - fm(mode + ei - ej) - fm(mode - ei + ej) + fm(mode - ei - ej)) / (4 * h[i] * h[j])
            H[i, j] = H[j, i] = v
    try:
        cov = np.linalg.inv(H)
        if not np.all(np.isfinite(cov)) or np.any(np.diag(cov) <= 0):
            raise np.linalg.LinAlgError
    except np.linalg.LinAlgError:
        _warn('The Hessian at the posterior mode is not positive definite; using the prior variances for the proposal.')
        cov = np.diag([max(it['prior'].std if np.isfinite(it['prior'].std or np.inf) else 0.1, 1e-6) ** 2 * 0.01 for it in items])
    w, V = np.linalg.eigh((cov + cov.T) / 2)
    cov = V @ np.diag(np.maximum(w, 1e-14)) @ V.T
    sd_mode = np.sqrt(np.diag(cov))
    laplace = lpm + 0.5 * k * math.log(2 * math.pi) + 0.5 * np.linalg.slogdet(cov)[1]
    # print mode results
    def table(title, rows, header, fmt):
        out = [title, header]
        out += rows
        return '\n'.join(out) + '\n\n'
    def pstd(it):
        s_ = it['prior'].std
        return 'Inf' if s_ is None or not np.isfinite(s_) else '%.4f' % s_
    def pmean(it):
        m_ = it['prior'].mean
        return '%.3f' % m_ if m_ is not None else 'NaN'
    lines = ['', 'RESULTS FROM POSTERIOR ESTIMATION']
    for kind, title in (('param', 'parameters'), ('stderr', 'standard deviation of shocks')):
        rows = []
        for i, it in enumerate(items):
            if it['kind'] != kind:
                continue
            rows.append('%-12s %10s %10.4f %9.4f %9.4f %6s %8s' % (it['name'], pmean(it), mode[i], sd_mode[i], mode[i] / sd_mode[i], it['prior'].short(), pstd(it)))
        if rows:
            lines.append(title)
            lines.append('%-12s %10s %10s %9s %9s %6s %8s' % ('', 'prior mean', 'mode', 's.d.', 't-stat', 'prior', 'pstdev'))
            lines += rows + ['']
    lines.append('Final value of minus the log posterior (or likelihood): %.6f' % (-lpm))
    lines.append('Log data density [Laplace approximation] is %.6f.' % laplace)
    _out('\n'.join(lines) + '\n\n')
    names_by_kind = lambda kind: [(i, it) for i, it in enumerate(items) if it['kind'] == kind]
    def mkstruct(vals):
        d = {'parameters': MStruct({it['name']: float(vals[i]) for i, it in names_by_kind('param')}),
             'shocks_std': MStruct({it['name']: float(vals[i]) for i, it in names_by_kind('stderr')})}
        return MStruct(d)
    res = {'posterior_mode': mkstruct(mode), 'posterior_std_at_mode': mkstruct(sd_mode),
           'MarginalDensity': {'LaplaceApproximation': float(laplace)}}
    final = mode
    # Metropolis-Hastings
    if mh_replic > 0:
        L = np.linalg.cholesky(cov) * mh_jscale
        chains = []
        acc_rates = []
        lps_all = []
        for b in range(mh_nblocks):
            th = mode + (L @ _R.rs.standard_normal(k) * 2 if mh_nblocks > 1 else 0)
            lp_cur, _ = logpost(th)
            tries = 0
            while not np.isfinite(lp_cur) and tries < 100:
                th = mode + L @ _R.rs.standard_normal(k)
                lp_cur, _ = logpost(th); tries += 1
            if not np.isfinite(lp_cur):
                th, lp_cur = mode.copy(), lpm
            draws = np.zeros((mh_replic, k))
            lps = np.zeros(mh_replic)
            acc = 0
            tb = _time.time()
            for it_ in range(mh_replic):
                prop = th + L @ _R.rs.standard_normal(k)
                lp_new, _ = logpost(prop)
                if np.isfinite(lp_new) and math.log(_R.rs.random_sample()) < lp_new - lp_cur:
                    th, lp_cur = prop, lp_new
                    acc += 1
                draws[it_] = th
                lps[it_] = lp_cur
            chains.append(draws); lps_all.append(lps)
            acc_rates.append(acc / mh_replic)
            _out('MH: block %d of %d, acceptance rate %.2f%% (%.1f s)\n' % (b + 1, mh_nblocks, 100 * acc / mh_replic, _time.time() - tb))
        drop = int(mh_drop * mh_replic)
        D = np.vstack([c[drop:] for c in chains])
        LP = np.concatenate([l[drop:] for l in lps_all])
        pmean_ = D.mean(axis=0)
        psd = D.std(axis=0, ddof=1) if D.shape[0] > 1 else np.zeros(k)
        hpd = [_hpd(D[:, i], conf) for i in range(k)]
        # modified harmonic mean (Geweke 1999)
        mhm = np.nan
        try:
            Sig = np.cov(D.T).reshape(k, k)
            Si = np.linalg.inv(Sig)
            ldet = np.linalg.slogdet(Sig)[1]
            dev = D - pmean_
            q = np.einsum('ij,jk,ik->i', dev, Si, dev)
            vals = []
            from scipy.stats import chi2 as _chi2
            for p_ in np.arange(0.1, 1.0, 0.1):
                crit = _chi2.ppf(p_, k)
                inside = q <= crit
                lf = -math.log(p_) - 0.5 * k * math.log(2 * math.pi) - 0.5 * ldet - 0.5 * q
                tmp = np.where(inside, lf - LP, -np.inf)
                mx = np.max(tmp)
                vals.append(-(mx + math.log(np.mean(np.exp(tmp - mx)))))
            mhm = float(np.mean(vals))
        except Exception:
            pass
        lines = ['', 'ESTIMATION RESULTS', '', 'Log data density is %.6f.' % mhm, '']
        for kind, title in (('param', 'parameters'), ('stderr', 'standard deviation of shocks')):
            rows = []
            for i, it in enumerate(items):
                if it['kind'] != kind:
                    continue
                rows.append('%-12s %10s %10.4f %10.4f %8.4f %6s %8s' % (it['name'], pmean(it), pmean_[i], hpd[i][0], hpd[i][1], it['prior'].short(), pstd(it)))
            if rows:
                lines.append(title)
                lines.append('%-12s %10s %10s %19s %6s %8s' % ('', 'prior mean', 'post. mean', '%d%% HPD interval' % round(conf * 100), 'prior', 'pstdev'))
                lines += rows + ['']
        _out('\n'.join(lines) + '\n')
        res['posterior_mean'] = mkstruct(pmean_)
        res['posterior_std'] = mkstruct(psd)
        res['posterior_hpdinf'] = mkstruct([h_[0] for h_ in hpd])
        res['posterior_hpdsup'] = mkstruct([h_[1] for h_ in hpd])
        res['MarginalDensity']['ModifiedHarmonicMean'] = mhm
        res['posterior_draws'] = _r(D)
        res['mh_acceptance_rate'] = _r(np.array(acc_rates).reshape(1, -1))
        final = pmean_
        if not nograph:
            nr, nc = _pltorg(k)
            per = nr * nc
            for start in range(0, k, per):
                chunk = list(range(start, min(k, start + per)))
                nr, nc = _pltorg(len(chunk))
                _BI['figure']('Name', 'Priors and posteriors', nargout=0)
                for j, i in enumerate(chunk):
                    _BI['subplot'](float(nr), float(nc), float(j + 1), nargout=0)
                    x = D[:, i]
                    bw = 1.06 * np.std(x) * len(x) ** (-0.2) if np.std(x) > 0 else 1e-3
                    lo = min(x.min(), mode[i]) - 3 * bw
                    hi = max(x.max(), mode[i]) + 3 * bw
                    pr = items[i]['prior']
                    lo_p, hi_p = lo, hi
                    xs, pp = pr.pdf_grid(max(lo_p, pr.lb if np.isfinite(pr.lb) else lo_p), min(hi_p, pr.ub if np.isfinite(pr.ub) else hi_p))
                    grid = np.linspace(lo, hi, 200)
                    kde = np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(axis=1) / (len(x) * bw * math.sqrt(2 * math.pi))
                    _BI['plot'](xs.reshape(1, -1), pp.reshape(1, -1), '-', 'Color', np.array([[0.5, 0.5, 0.5]]), 'LineWidth', 1.5, nargout=0)
                    _BI['hold']('on', nargout=0)
                    _BI['plot'](grid.reshape(1, -1), kde.reshape(1, -1), '-k', 'LineWidth', 1.5, nargout=0)
                    top = max(float(np.max(kde)), float(np.max(pp)) if pp.size else 0.0)
                    _BI['plot'](np.array([[mode[i], mode[i]]]), np.array([[0.0, top]]), '--', 'Color', np.array([[0.0, 0.6, 0.0]]), 'LineWidth', 1.0, nargout=0)
                    _BI['hold']('off', nargout=0)
                    _BI['title']((items[i]['name'] if items[i]['kind'] == 'param' else 'SE_' + items[i]['name']).replace('_', '\\_'), nargout=0)
    # set parameters to the posterior mean (MH) or mode, like Dynare
    for it, v in zip(items, final):
        if it['kind'] == 'param':
            M.pvals[it['name']] = float(v)
        else:
            if not hasattr(M, 'sd_override'):
                M.sd_override = {}
            M.sd_override[M.exo.index(it['name'])] = float(v)
    for attr in ('ys', 'P', 'Q'):
        if hasattr(M, attr):
            try:
                delattr(M, attr)
            except AttributeError:
                pass
    M.P = None
    res['MarginalDensity'] = MStruct(res['MarginalDensity'])
    M.est_results = res
    _out('Estimation done in %.1f s.\n\n' % (_time.time() - t0))

_dyn_workspace_est0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_est0(M)
    res = getattr(M, 'est_results', None)
    if res:
        oo = _BASE['oo_']
        for k_, v in res.items():
            oo.f[k_] = v

_init_ns()


# =====================================================================================
# DYNARE-MINI: SECOND-ORDER PERTURBATION (stoch_simul(order=2))
#   y_t = ys + 0.5*ghs2 + ghx*s_t + ghu*u_t + 0.5*(ghxx*(s⊗s) + 2*ghxu*(s⊗u) + ghuu*(u⊗u))
#   s_t = deviations of the state variables (those appearing with a lag) at t-1
# =====================================================================================
def _dyn_hessian(M):
    """F_ww at the steady state: list of n sparse dicts {(a, b): value} over w = [y(+1); y; y(-1); u]"""
    sp = _sy()
    n, ne = len(M.dyn_endo), len(M.exo)
    wsyms = list(M.sym_p) + list(M.sym_0) + list(M.sym_m) + list(M.sym_e)
    pos = {s: i for i, s in enumerate(wsyms)}
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    pt = {}
    for i in range(n):
        for s in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            pt[s] = float(M.ys[i])
    for e in M.sym_e:
        pt[e] = 0.0
    H = []
    for eq in M.res:
        e = eq.xreplace(pv)
        vs = [s for s in e.free_symbols if s in pos]
        d = {}
        for a_i, a in enumerate(vs):
            da = sp.diff(e, a)
            if da == 0:
                continue
            for b in vs[a_i:]:
                dab = sp.diff(da, b)
                if dab == 0:
                    continue
                v = complex(sp.N(dab.xreplace(pt)))
                if abs(v.imag) > 1e-10 or not np.isfinite(v.real):
                    _dyn_err('second derivatives are not finite at the steady state')
                if v.real != 0.0:
                    d[(pos[a], pos[b])] = v.real
                    if a != b:
                        d[(pos[b], pos[a])] = v.real
        H.append(d)
    return H

def _dyn_order2(M):
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    if M.bk != 'ok':
        _dyn_print_check(M)
        _dyn_err('Blanchard-Kahn conditions are not satisfied; the model has no unique stable solution.')
    fp, f0, fm, fe = _dyn_jacobians(M)
    n, ne = fp.shape[0], fe.shape[1]
    P, Qm = M.P, M.Q
    states = [i for i in range(n) if np.any(fm[:, i] != 0)]
    ns = len(states)
    nz = ns + ne
    S = np.zeros((ns, n))
    S[np.arange(ns), states] = 1.0
    gz = np.hstack([P[:, states], Qm])                     # n x nz
    Mz = np.vstack([S @ gz, np.zeros((ne, nz))])           # dz'/dz
    Es = np.zeros((n, nz)); Es[states, np.arange(ns)] = 1.0
    Eu = np.hstack([np.zeros((ne, ns)), np.eye(ne)])
    wz = np.vstack([gz @ Mz, gz, Es, Eu])                  # (3n+ne) x nz
    Hs = _dyn_hessian(M)
    # D = -F_ww (wz ⊗ wz): n x nz^2
    D = np.zeros((n, nz * nz))
    for k, d in enumerate(Hs):
        if not d:
            continue
        acc = np.zeros((nz, nz))
        for (a, b), v in d.items():
            acc += v * np.outer(wz[a], wz[b])
        D[k] = -acc.reshape(-1)                            # row-major: index z_i * nz + z_j
    gs = gz[:, :ns]
    A = f0 + fp @ gs @ S
    C = np.kron(Mz, Mz)                                    # (z⊗z) -> (z'⊗z') with the same row-major index
    # A X + fp X C = D,  X: n x nz^2   ->  (I ⊗ A + C^T ⊗ fp) vec(X) = vec(D)   (column-major vec)
    K = np.kron(np.eye(nz * nz), A) + np.kron(C.T, fp)
    try:
        gzz = np.linalg.solve(K, D.reshape(-1, order='F')).reshape(n, nz * nz, order='F')
    except np.linalg.LinAlgError:
        _dyn_err('the second-order system is singular')
    # g_sigma_sigma
    Sig = _dyn_sigma(M)
    vecS = Sig.reshape(-1)
    guu = gzz.reshape(n, nz, nz)[:, ns:, ns:].reshape(n, ne * ne)
    rhs = fp @ (guu @ vecS)
    gu = gz[:, ns:]
    Hpp = np.zeros(n)
    for k, d in enumerate(Hs):
        s_ = 0.0
        for (a, b), v in d.items():
            if a < n and b < n:
                s_ += v * (gu[a] @ Sig @ gu[b])
        Hpp[k] = s_
    rhs = rhs + Hpp
    ghs2 = -np.linalg.solve(fp + f0 + fp @ gs @ S, rhs)
    G3 = gzz.reshape(n, nz, nz)
    M.o2 = {
        'states': states, 'ns': ns, 'nz': nz, 'gz': gz, 'gzz': gzz, 'ghs2': ghs2, 'S': S,
        'ghx': gz[:, :ns], 'ghu': gz[:, ns:],
        'ghxx': G3[:, :ns, :ns].reshape(n, ns * ns), 'ghxu': G3[:, :ns, ns:].reshape(n, ns * ne), 'ghuu': G3[:, ns:, ns:].reshape(n, ne * ne),
    }
    return M.o2

def _dyn_o2_step(o2, s, u, pruned=None):
    """one step of the second-order decision rule in deviations; s = state deviations at t-1"""
    z = np.concatenate([s, u])
    y = o2['gz'] @ z + 0.5 * (o2['gzz'] @ np.kron(z, z)) + 0.5 * o2['ghs2']
    return y

def _dyn_o2_simulate(M, E, y0=None, pruning=False):
    """E: T x ne shocks; returns n x T deviations from the deterministic steady state"""
    o2 = M.o2
    n = len(M.dyn_endo)
    T = E.shape[0]
    st = o2['states']
    out = np.zeros((n, T))
    yprev = np.zeros(n) if y0 is None else y0.copy()
    if not pruning:
        for t in range(T):
            y = _dyn_o2_step(o2, yprev[st], E[t])
            out[:, t] = y
            yprev = y
        return out
    yf = np.zeros(n); ys_ = np.zeros(n)
    gs = o2['gz'][:, :o2['ns']]
    for t in range(T):
        zf = np.concatenate([yf[st], E[t]])
        yf_new = o2['gz'] @ zf
        ys_new = gs @ ys_[st] + 0.5 * (o2['gzz'] @ np.kron(zf, zf)) + 0.5 * o2['ghs2']
        yf, ys_ = yf_new, ys_new
        out[:, t] = yf + ys_
    return out

def _dyn_o2_mean(M):
    """mean of the pruned second-order approximation (deviation from the steady state)"""
    from scipy.linalg import solve_discrete_lyapunov
    o2 = M.o2
    n = len(M.dyn_endo)
    st, ns, nz = o2['states'], o2['ns'], o2['nz']
    Sig = M.Sigma_e
    V = solve_discrete_lyapunov(M.P, M.Q @ Sig @ M.Q.T)
    Ezz = np.zeros((nz, nz))
    Ezz[:ns, :ns] = V[np.ix_(st, st)]
    Ezz[ns:, ns:] = Sig
    gs = o2['gz'][:, :ns]
    rhs = 0.5 * (o2['gzz'] @ Ezz.reshape(-1)) + 0.5 * o2['ghs2']
    A = np.eye(n) - gs @ o2['S']
    return np.linalg.solve(A, rhs)

def _dyn_o2_print_policy(M, vl, vi):
    o2 = M.o2
    st, ns, nz = o2['states'], o2['ns'], o2['nz']
    names = ['%s(-1)' % M.dyn_endo[i] for i in st] + list(M.exo)
    rows, data = [], []
    rows.append('Constant')
    data.append(M.ys[vi] + 0.5 * o2['ghs2'][vi])
    rows.append('(correction)')
    data.append(0.5 * o2['ghs2'][vi])
    for k in range(nz):
        rows.append(names[k])
        data.append(o2['gz'][vi, k])
    G3 = o2['gzz'].reshape(-1, nz, nz)
    for i in range(nz):
        for j in range(i, nz):
            c = 0.5 * G3[vi, i, j] if i == j else G3[vi, i, j]
            if np.all(np.abs(c) < 1e-14):
                continue
            rows.append('%s,%s' % (names[i], names[j]))
            data.append(c)
    _out(_dyn_table('POLICY AND TRANSITION FUNCTIONS', rows, vl, np.array(data), '%12.6f'))

def _dyn_stoch_simul2(M, opts, varlist):
    irf = int(float(opts.get('irf', 40)))
    periods = int(float(opts.get('periods', 0)))
    drop = int(float(opts.get('drop', 100)))
    replic = int(float(opts.get('replic', 50)))
    pruning = 'pruning' in opts
    noprint = 'noprint' in opts
    nograph = 'nograph' in opts or 'nodisplay' in opts
    if not hasattr(M, 'ys'):
        _dyn_steady(M)
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    _dyn_sigma(M)
    _dyn_order2(M)
    o2 = M.o2
    vl = [v for v in _dyn_names(varlist)] if varlist.strip() else list(M.endo)
    vi = [M.endo.index(v) for v in vl if v in M.endo]
    # first-order part of the output (summary, covariance, moments) without its policy table, IRFs and simulation
    o1 = dict(opts)
    o1['order'] = '1'; o1['nograph'] = True; o1['irf'] = '0'; o1['periods'] = '0'
    if periods > 0:
        o1['nomoments'] = True
    try:
        M.mean2 = M.ys + _dyn_o2_mean(M)
    except Exception:
        M.mean2 = None
    M.skip_policy = True
    if not noprint:
        _out('\nMODEL SUMMARY\n\n  Number of variables:         %d\n  Number of stochastic shocks: %d\n  Number of state variables:   %d\n  Number of jumpers:           %d\n  Number of static variables:  %d\n\n'
             % (len(M.endo), len(M.exo), M.nstate, M.nfwd, M.nstatic))
        if M.exo:
            _out(_dyn_table('MATRIX OF COVARIANCE OF EXOGENOUS SHOCKS', M.exo, M.exo, M.Sigma_e, '%12.6f'))
        _dyn_o2_print_policy(M, vl, vi)
        if periods == 0 and 'nomoments' not in opts:
            _out('Note: means are second-order accurate (pruned approximation); variances, correlations and\nautocorrelations are those of the first-order approximation.\n\n')
    M.quiet_header = True
    _dyn_stoch_simul1(M, o1, varlist)
    M.quiet_header = False
    M.skip_policy = False
    # generalized impulse responses (average over replic draws), starting at the deterministic steady state
    L = _dyn_chol(M.Sigma_e)
    irfs = {}
    n = len(M.dyn_endo)
    if irf > 0:
        for j in range(len(M.exo)):
            if not np.any(L[:, j] != 0):
                continue
            acc = np.zeros((n, irf))
            for r in range(replic):
                E = _R.rs.standard_normal((irf, len(M.exo))) @ L.T
                E1 = E.copy(); E1[0] += L[:, j]
                acc += _dyn_o2_simulate(M, E1, pruning=pruning) - _dyn_o2_simulate(M, E, pruning=pruning)
            acc /= replic
            plotted = []
            for i in vi:
                r_ = acc[i]
                irfs['%s_%s' % (M.endo[i], M.exo[j])] = _r(r_.reshape(1, -1))
                if np.max(np.abs(r_)) > 1e-10:
                    plotted.append((M.endo[i], r_))
            if not nograph and plotted:
                for start in range(0, len(plotted), 9):
                    chunk = plotted[start:start + 9]
                    nr, nc = _pltorg(len(chunk))
                    _BI['figure']('Name', 'Orthogonalized shock to %s (order 2, generalized IRF)' % M.exo[j], nargout=0)
                    for k, (name, r_) in enumerate(chunk):
                        _BI['subplot'](float(nr), float(nc), float(k + 1), nargout=0)
                        xs = np.arange(1, irf + 1, dtype=float).reshape(1, -1)
                        _BI['plot'](xs, r_.reshape(1, -1), '-k', 'LineWidth', 1.0, nargout=0)
                        _BI['hold']('on', nargout=0)
                        _BI['plot'](np.array([[1.0, float(irf)]]), np.array([[0.0, 0.0]]), '-r', 'LineWidth', 0.5, nargout=0)
                        _BI['hold']('off', nargout=0)
                        _BI['xlim'](np.array([[1.0, float(irf)]]), nargout=0)
                        _BI['title'](name.replace('_', '\\_'), nargout=0)
    M.out['irfs'] = irfs
    # simulation with the second-order decision rule
    if periods > 0:
        T = periods + drop
        E = _R.rs.standard_normal((T, len(M.exo))) @ L.T if M.exo else np.zeros((T, 0))
        sim = _dyn_o2_simulate(M, E, pruning=pruning)[:, drop:] + M.ys.reshape(-1, 1)
        if not np.all(np.isfinite(sim)) or np.max(np.abs(sim)) > 1e10:
            _warn('The second-order simulation explodes; try the pruning option: stoch_simul(order=2, pruning, ...).')
        M.out['sim'] = sim
        if not noprint and 'nomoments' not in opts:
            Y = sim[vi]
            from scipy import stats as _ss
            data = np.column_stack([Y.mean(axis=1), Y.std(axis=1), Y.var(axis=1), _ss.skew(Y, axis=1), _ss.kurtosis(Y, axis=1, fisher=True)])
            _out(_dyn_table('MOMENTS OF SIMULATED VARIABLES', vl, ['MEAN', 'STD. DEV.', 'VARIANCE', 'SKEWNESS', 'KURTOSIS'], data))
            if 'nocorr' not in opts:
                _out(_dyn_table('CORRELATION OF SIMULATED VARIABLES', vl, vl, np.atleast_2d(np.corrcoef(Y))))
        for i, v in enumerate(M.endo):
            _BASE[v] = _r(sim[i].reshape(-1, 1))
    M.out['res_oo']['mean2'] = M.mean2

_dyn_stoch_simul1 = _dyn_stoch_simul
def _dyn_stoch_simul(M, opts, varlist):
    order = int(float(opts.get('order', 1)))
    if order == 2:
        return _dyn_stoch_simul2(M, opts, varlist)
    if order > 2:
        _dyn_err('only order=1 and order=2 are available in this simulator.')
    M.o2 = None
    return _dyn_stoch_simul1(M, opts, varlist)

_dyn_workspace_o20 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_o20(M)
    o2 = getattr(M, 'o2', None)
    oo = _BASE.get('oo_')
    if o2 and oo is not None:
        dr = oo.f.get('dr')
        if type(dr) is MStruct:
            for k in ('ghx', 'ghu', 'ghxx', 'ghxu', 'ghuu'):
                dr.f[k] = _r(o2[k])
            dr.f['ghs2'] = _r(o2['ghs2'].reshape(-1, 1))
            dr.f['state_var'] = _r((np.array(o2['states'], dtype=float) + 1).reshape(1, -1))
        mean2 = getattr(M, 'mean2', None)
        if mean2 is not None:
            oo.f['mean'] = _r(np.asarray(mean2).reshape(-1, 1))

_init_ns()


# =====================================================================================
# MORE TOOLBOXES: global optimization, intlinprog/lsqlin/lsqnonneg/fminimax, bvp4c,
# interpolation (interpn/interp3/scatteredInterpolant/makima/pp-form), fft, filtfilt, containers.Map
# =====================================================================================
def _optv(opts, name, default=None):
    """read an option from an optimoptions/optimset struct (case-insensitive)"""
    if type(opts) is MStruct:
        for k, v in opts.f.items():
            if k.lower() == name.lower():
                if type(v) is np.ndarray and v.size == 0:
                    return default
                return v
    return default

def _vecx(x):
    return np.asarray(_n(x), dtype=float).ravel(order='F')

def _arg_or_empty(a, i):
    if i < len(a) and not (type(a[i]) is np.ndarray and a[i].size == 0):
        return a[i]
    return None

def _shape_like(x, x0shape):
    return _r(np.asarray(x, dtype=float).reshape(x0shape, order='F'))

def _lin_ok(x, A, b, Aeq, beq, tol=1e-8):
    if A is not None and np.any(A @ x - b > tol):
        return False
    if Aeq is not None and np.any(np.abs(Aeq @ x - beq) > tol):
        return False
    return True

def _nonlcon_vals(nonlcon, x, shape):
    if nonlcon is None:
        return np.zeros(0), np.zeros(0)
    r = _callf(nonlcon, _shape_like(x, shape), nargout=2)
    c, ceq = (r if type(r) is tuple else (r, np.zeros(0)))
    c = np.asarray(_n(c), dtype=float).ravel() if not (type(c) is np.ndarray and c.size == 0) else np.zeros(0)
    ceq = np.asarray(_n(ceq), dtype=float).ravel() if not (type(ceq) is np.ndarray and ceq.size == 0) else np.zeros(0)
    return c, ceq

def _penalised(fun, shape, A, b, Aeq, beq, nonlcon, lb, ub, rho=1e6):
    def f(x):
        v = float(_f(_callf(fun, _shape_like(x, shape))))
        pen = 0.0
        if A is not None:
            pen += np.sum(np.maximum(A @ x - b, 0) ** 2)
        if Aeq is not None:
            pen += np.sum((Aeq @ x - beq) ** 2)
        if nonlcon is not None:
            c, ceq = _nonlcon_vals(nonlcon, x, shape)
            pen += np.sum(np.maximum(c, 0) ** 2) + np.sum(ceq ** 2)
        if lb is not None:
            pen += np.sum(np.maximum(lb - x, 0) ** 2)
        if ub is not None:
            pen += np.sum(np.maximum(x - ub, 0) ** 2)
        return v + rho * pen if np.isfinite(v) else 1e300
    return f

def _bounds_of(lb, ub, n, default=None):
    lo = np.full(n, -np.inf) if lb is None else np.asarray(_n(lb), dtype=float).ravel()
    hi = np.full(n, np.inf) if ub is None else np.asarray(_n(ub), dtype=float).ravel()
    if lo.size == 1 and n > 1: lo = np.full(n, lo[0])
    if hi.size == 1 and n > 1: hi = np.full(n, hi[0])
    if default is not None:
        lo = np.where(np.isfinite(lo), lo, default[0])
        hi = np.where(np.isfinite(hi), hi, default[1])
    return lo, hi

def _opt_out(x, fval, flag, output, nargout, shape=None, extra=None):
    xr = _r(np.asarray(x, dtype=float).reshape(1, -1)) if shape is None else _shape_like(x, shape)
    outs = [xr, float(fval), float(flag), MStruct(output)]
    if extra:
        outs = outs[:2] + extra + outs[2:]
    return tuple(outs[:nargout]) if nargout > 1 else xr

# ---- ga (differential evolution with the same interface), particleswarm, patternsearch, simulannealbnd
@bi('ga')
def _b_ga(fun, nvars, *a, nargout=1):
    from scipy.optimize import differential_evolution, LinearConstraint, NonlinearConstraint
    n = int(_f(nvars))
    a = list(a)
    opts = a[-1] if a and type(a[-1]) is MStruct else None
    A, b, Aeq, beq, lb, ub, nonlcon, intcon = (_arg_or_empty(a, i) for i in range(8))
    A = np.atleast_2d(_n(A)) if A is not None else None
    b = _vecx(b) if b is not None else None
    Aeq = np.atleast_2d(_n(Aeq)) if Aeq is not None else None
    beq = _vecx(beq) if beq is not None else None
    if nonlcon is not None and type(nonlcon) is MStruct:
        nonlcon = None
    if intcon is not None and type(intcon) is MStruct:
        intcon = None
    unb = _bounds_of(lb, ub, n)
    lo, hi = _bounds_of(lb, ub, n, (-10.0, 10.0))
    integ = np.zeros(n, dtype=bool)
    if intcon is not None:
        for i in _flat(intcon):
            integ[int(i) - 1] = True
        lo = np.where(integ, np.ceil(lo), lo); hi = np.where(integ, np.floor(hi), hi)
    quiet = _s(_optv(opts, 'Display', 'final')).lower() in ('off', 'none') if opts is not None else False
    cons = []
    if A is not None: cons.append(LinearConstraint(A, -np.inf, b))
    if Aeq is not None: cons.append(LinearConstraint(Aeq, beq, beq))
    if nonlcon is not None:
        def cfun(x):
            c, ceq = _nonlcon_vals(nonlcon, x, (1, n))
            return np.concatenate([c, ceq])
        c0, ceq0 = _nonlcon_vals(nonlcon, (lo + hi) / 2, (1, n))
        cons.append(NonlinearConstraint(cfun, np.concatenate([np.full(c0.size, -np.inf), np.zeros(ceq0.size)]), np.zeros(c0.size + ceq0.size)))
    f = lambda x: float(_f(_callf(fun, _r(x.reshape(1, -1)))))
    popsize = int(_f(_optv(opts, 'PopulationSize', 50 if n <= 5 else 200)))
    maxgen = int(_f(_optv(opts, 'MaxGenerations', 100 * n))) if opts is not None else 100 * n
    seed = int(_R.rs.randint(0, 2 ** 31 - 1))
    res = differential_evolution(f, list(zip(lo, hi)), constraints=cons if cons else (), popsize=max(15, int(math.ceil(popsize / max(n, 1)))), init='sobol',
                                 maxiter=maxgen, tol=1e-8, seed=seed, polish=not integ.any(), integrality=integ if integ.any() else None)
    # MATLAB's ga is not confined to its initial range: refine unbounded problems locally
    if not integ.any() and not cons and (not np.all(np.isfinite(unb[0])) or not np.all(np.isfinite(unb[1]))):
        from scipy.optimize import minimize
        pen = _penalised(fun, (1, n), None, None, None, None, None, np.where(np.isfinite(unb[0]), unb[0], -np.inf), np.where(np.isfinite(unb[1]), unb[1], np.inf))
        pen2 = lambda x: pen(np.asarray(x))
        r2 = minimize(pen2, res.x, method='Nelder-Mead', options={'maxiter': 20000, 'xatol': 1e-10, 'fatol': 1e-12})
        if r2.fun < res.fun:
            res.x, res.fun = r2.x, r2.fun
    if not quiet:
        _out('Optimization terminated: average change in the fitness value less than options.FunctionTolerance.\n') if res.success else _out('Optimization terminated: maximum number of generations exceeded.\n')
    return _opt_out(res.x, res.fun, 1 if res.success else 0, {'problemtype': 'unconstrained' if not cons else 'constrained', 'generations': float(res.nit),
                                                             'funccount': float(res.nfev), 'message': res.message, 'algorithm': 'differential evolution (SciPy)'}, nargout)

@bi('particleswarm')
def _b_particleswarm(fun, nvars, lb=None, ub=None, opts=None, nargout=1):
    n = int(_f(nvars))
    lb = None if (type(lb) is np.ndarray and lb.size == 0) else lb
    ub = None if (type(ub) is np.ndarray and ub.size == 0) else ub
    lo, hi = _bounds_of(lb, ub, n)
    ilo, ihi = np.where(np.isfinite(lo), lo, -1000.0), np.where(np.isfinite(hi), hi, 1000.0)
    swarm = int(_f(_optv(opts, 'SwarmSize', min(100, 10 * n))))
    maxit = int(_f(_optv(opts, 'MaxIterations', 200 * n)))
    ftol = float(_f(_optv(opts, 'FunctionTolerance', 1e-6)))
    stall_lim = int(_f(_optv(opts, 'MaxStallIterations', 20)))
    c1 = float(_f(_optv(opts, 'SelfAdjustmentWeight', 1.49)))
    c2 = float(_f(_optv(opts, 'SocialAdjustmentWeight', 1.49)))
    rs = _R.rs
    f = lambda x: float(_f(_callf(fun, _r(x.reshape(1, -1)))))
    X = ilo + rs.random_sample((swarm, n)) * (ihi - ilo)
    span = ihi - ilo
    Vv = (rs.random_sample((swarm, n)) * 2 - 1) * span
    F = np.array([f(x) for x in X])
    P, PF = X.copy(), F.copy()
    gi = int(np.argmin(PF))
    best, bestf = P[gi].copy(), PF[gi]
    w, wmin, wmax = 1.1, 0.1, 1.1
    stall, fcount, it = 0, swarm, 0
    min_nb = max(2, int(0.25 * swarm))
    nb = min_nb
    hist = [bestf]
    flag, msg = 0, 'Optimization ended: number of iterations exceeded OPTIONS.MaxIterations.'
    quiet = _s(_optv(opts, 'Display', 'final')).lower() in ('off', 'none')
    for it in range(1, maxit + 1):
        for i in range(swarm):
            others = rs.choice(swarm, nb, replace=False)
            lbest = others[np.argmin(PF[others])]
            r1, r2 = rs.random_sample(n), rs.random_sample(n)
            Vv[i] = w * Vv[i] + c1 * r1 * (P[i] - X[i]) + c2 * r2 * (P[lbest] - X[i])
            X[i] = np.clip(X[i] + Vv[i], lo, hi)
            Vv[i] = np.where((X[i] == lo) | (X[i] == hi), 0.0, Vv[i])
            F[i] = f(X[i]); fcount += 1
            if F[i] < PF[i]:
                P[i], PF[i] = X[i].copy(), F[i]
        gi = int(np.argmin(PF))
        if PF[gi] < bestf:
            best, bestf = P[gi].copy(), PF[gi]
            stall = max(0, stall - 1)
            nb = min_nb
            w = 2 * w if stall < 2 else (w / 2 if stall > 5 else w)
            w = min(max(w, wmin), wmax)
        else:
            stall += 1
            nb = min(nb + min_nb, swarm)
        hist.append(bestf)
        if len(hist) > stall_lim and abs(hist[-1 - stall_lim] - bestf) <= ftol * max(1.0, abs(bestf)):
            flag, msg = 1, 'Optimization ended: relative change in the objective value over the last OPTIONS.MaxStallIterations iterations is less than OPTIONS.FunctionTolerance.'
            break
    if not quiet:
        _out(msg + '\n')
    return _opt_out(best, bestf, flag, {'rngstate': MStruct({}), 'iterations': float(it), 'funccount': float(fcount), 'message': msg}, nargout)

@bi('patternsearch')
def _b_patternsearch(fun, x0, *a, nargout=1):
    a = list(a)
    opts = a[-1] if a and type(a[-1]) is MStruct else None
    A, b, Aeq, beq, lb, ub, nonlcon = (_arg_or_empty(a, i) for i in range(7))
    if nonlcon is not None and type(nonlcon) is MStruct:
        nonlcon = None
    shape = _shape(x0)
    x = _vecx(x0)
    n = x.size
    A = np.atleast_2d(_n(A)) if A is not None else None
    b = _vecx(b) if b is not None else None
    Aeq = np.atleast_2d(_n(Aeq)) if Aeq is not None else None
    beq = _vecx(beq) if beq is not None else None
    lo, hi = _bounds_of(lb, ub, n)
    def feasible(z):
        if np.any(z < lo - 1e-12) or np.any(z > hi + 1e-12):
            return False
        if not _lin_ok(z, A, b, Aeq, beq, 1e-6):
            return False
        if nonlcon is not None:
            c, ceq = _nonlcon_vals(nonlcon, z, shape)
            if np.any(c > 1e-6) or np.any(np.abs(ceq) > 1e-6):
                return False
        return True
    pen = _penalised(fun, shape, None, None, Aeq, beq, nonlcon, None, None) if (Aeq is not None or nonlcon is not None) else None
    def fval(z):
        if pen is not None:
            if np.any(z < lo) or np.any(z > hi) or not _lin_ok(z, A, b, None, None, 1e-9):
                return np.inf
            return pen(z)
        if not feasible(z):
            return np.inf
        return float(_f(_callf(fun, _shape_like(z, shape))))
    x = np.clip(x, lo, hi)
    fx = fval(x)
    mesh = float(_f(_optv(opts, 'InitialMeshSize', 1.0)))
    mtol = float(_f(_optv(opts, 'MeshTolerance', 1e-6)))
    maxit = int(_f(_optv(opts, 'MaxIterations', 100 * n)))
    maxfev = int(_f(_optv(opts, 'MaxFunctionEvaluations', 2000 * n)))
    dirs = np.vstack([np.eye(n), -np.eye(n)])
    fcount, it = 1, 0
    msg = 'Optimization terminated: maximum number of iterations exceeded.'
    flag = 0
    while it < maxit and fcount < maxfev:
        it += 1
        improved = False
        for d in dirs:
            z = x + mesh * d
            fz = fval(z); fcount += 1
            if fz < fx:
                x, fx = z, fz
                improved = True
                break
        mesh = mesh * 2.0 if improved else mesh * 0.5
        if mesh < mtol:
            flag, msg = 1, 'Optimization terminated: mesh size less than options.MeshTolerance.'
            break
    if _s(_optv(opts, 'Display', 'final')).lower() not in ('off', 'none'):
        _out(msg + '\n')
    fx_true = float(_f(_callf(fun, _shape_like(x, shape))))
    return _opt_out(x, fx_true, flag, {'function': fun, 'problemtype': 'boundconstraints', 'pollmethod': 'gpspositivebasis2n', 'iterations': float(it),
                                       'funccount': float(fcount), 'meshsize': mesh, 'message': msg}, nargout, shape)

@bi('simulannealbnd')
def _b_simulannealbnd(fun, x0, lb=None, ub=None, opts=None, nargout=1):
    from scipy.optimize import dual_annealing
    shape = _shape(x0)
    x = _vecx(x0)
    n = x.size
    lb = None if (type(lb) is np.ndarray and lb.size == 0) else lb
    ub = None if (type(ub) is np.ndarray and ub.size == 0) else ub
    lo, hi = _bounds_of(lb, ub, n)
    lo = np.where(np.isfinite(lo), lo, x - 10 * np.maximum(1, np.abs(x)))
    hi = np.where(np.isfinite(hi), hi, x + 10 * np.maximum(1, np.abs(x)))
    f = lambda z: float(_f(_callf(fun, _shape_like(z, shape))))
    maxit = int(_f(_optv(opts, 'MaxIterations', 1000)))
    res = dual_annealing(f, list(zip(lo, hi)), x0=np.clip(x, lo, hi), maxiter=maxit, seed=int(_R.rs.randint(0, 2 ** 31 - 1)))
    msg = 'Optimization terminated: change in best function value less than options.FunctionTolerance.'
    if _s(_optv(opts, 'Display', 'final')).lower() not in ('off', 'none'):
        _out(msg + '\n')
    return _opt_out(res.x, res.fun, 1, {'iterations': float(res.nit), 'funccount': float(res.nfev), 'message': msg, 'algorithm': 'dual annealing (SciPy)'}, nargout, shape)

# ---- MultiStart / GlobalSearch with createOptimProblem
@bi('createOptimProblem')
def _b_createOptimProblem(solver, *a, nargout=1):
    f = {'solver': _s(solver)}
    for i in range(0, len(a) - 1, 2):
        f[_s(a[i]).lower()] = a[i + 1]
    keys = {'objective': 'objective', 'x0': 'x0', 'aineq': 'Aineq', 'bineq': 'bineq', 'aeq': 'Aeq', 'beq': 'beq', 'lb': 'lb', 'ub': 'ub', 'nonlcon': 'nonlcon', 'options': 'options', 'xdata': 'xdata', 'ydata': 'ydata'}
    out = {'solver': f['solver']}
    for k, v in keys.items():
        out[v] = f.get(k, np.zeros((0, 0)))
    return MStruct(out, {'optimproblem': True})

def _mk_global(kind):
    def ctor(*a, nargout=1):
        o = {_s(a[i]): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
        f = {'Display': o.get('Display', 'final'), 'StartPointsToRun': o.get('StartPointsToRun', 'all'), 'UseParallel': False}
        if kind == 'GlobalSearch':
            f['NumTrialPoints'] = float(_f(o.get('NumTrialPoints', 1000.0)))
            f['NumStageOnePoints'] = float(_f(o.get('NumStageOnePoints', 200.0)))
        return MStruct(f, {'globalsolver': kind})
    return ctor
_BI['MultiStart'] = _mk_global('MultiStart')
_BI['GlobalSearch'] = _mk_global('GlobalSearch')

def _run_local(prob, x0):
    solver = _s(prob.f['solver'])
    nz = lambda k: None if (type(prob.f.get(k)) is np.ndarray and prob.f.get(k).size == 0) else prob.f.get(k)
    args = [prob.f['objective'], x0]
    opts = nz('options')
    if solver == 'fmincon':
        args += [prob.f['Aineq'], prob.f['bineq'], prob.f['Aeq'], prob.f['beq'], prob.f['lb'], prob.f['ub'], prob.f['nonlcon'] if nz('nonlcon') is not None else np.zeros((0, 0))]
        if opts is not None: args.append(opts)
    elif solver in ('fminunc', 'fminsearch', 'fsolve'):
        if opts is not None: args.append(opts)
    elif solver in ('lsqnonlin',):
        args += [prob.f['lb'], prob.f['ub']]
        if opts is not None: args.append(opts)
    elif solver == 'lsqcurvefit':
        args = [prob.f['objective'], x0, prob.f['xdata'], prob.f['ydata'], prob.f['lb'], prob.f['ub']]
        if opts is not None: args.append(opts)
    else:
        raise MError("MultiStart/GlobalSearch: solver '%s' is not supported in this simulator." % solver)
    saved = _OUT_MUTE[0]
    _OUT_MUTE[0] = True
    try:
        r = _BI[solver](*args, nargout=3)
    finally:
        _OUT_MUTE[0] = saved
    x, fv, flag = r[0], r[1], r[2]
    fv = float(np.sum(np.asarray(_n(fv)) ** 2)) if solver in ('lsqnonlin', 'fsolve') and np.asarray(_n(fv)).size > 1 else float(_f(fv))
    return x, fv, float(_f(flag))

_OUT_MUTE = [False]
_out_mute0 = _out
def _out(s):
    if _OUT_MUTE[0]:
        return
    _out_mute0(s)

def _global_run(gs, prob, k=None, nargout=1):
    kind = gs.h['globalsolver']
    x0 = prob.f['x0']
    shape = _shape(x0)
    xv = _vecx(x0)
    n = xv.size
    lbv = None if (type(prob.f['lb']) is np.ndarray and prob.f['lb'].size == 0) else prob.f['lb']
    ubv = None if (type(prob.f['ub']) is np.ndarray and prob.f['ub'].size == 0) else prob.f['ub']
    lo, hi = _bounds_of(lbv, ubv, n)
    lo2 = np.where(np.isfinite(lo), lo, xv - 1000 * np.maximum(1, np.abs(xv)) / 100)
    hi2 = np.where(np.isfinite(hi), hi, xv + 1000 * np.maximum(1, np.abs(xv)) / 100)
    if kind == 'MultiStart':
        if k is None:
            raise MError('run(MultiStart, problem, k): give the number of start points k.')
        if type(k) is MStruct:
            raise MError('custom start point sets are not supported in this simulator; give a number of start points.')
        kk = int(_f(k))
        pts = [xv] + [lo2 + _R.rs.random_sample(n) * (hi2 - lo2) for _ in range(kk - 1)]
    else:
        npts = int(_f(gs.f.get('NumStageOnePoints', 200.0)))
        cand = [lo2 + _R.rs.random_sample(n) * (hi2 - lo2) for _ in range(npts)]
        f = lambda z: float(_f(_callf(prob.f['objective'], _shape_like(z, shape))))
        vals = []
        for z in cand:
            try:
                vals.append(f(z))
            except MError:
                vals.append(np.inf)
        order = np.argsort(vals)
        pts = [xv] + [cand[i] for i in order[:max(1, min(20, npts // 10))]]
    sols = []
    for p in pts:
        try:
            x, fv, flag = _run_local(prob, _shape_like(p, shape))
            if flag > 0 and np.isfinite(fv):
                sols.append((fv, x, flag))
        except MError:
            continue
    if not sols:
        raise MError('%s: no local solver run converged.' % kind)
    sols.sort(key=lambda t: t[0])
    best = sols[0]
    if _s(gs.f.get('Display', 'final')) != 'off':
        _out('\n%s completed and the local solver found a solution: %d out of %d local solver runs converged with a positive local solver exit flag.\n\n' % (kind, len(sols), len(pts)))
    if nargout <= 1:
        return best[1]
    # distinct solutions
    sol_list = []
    for fv, x, flag in sols:
        if not any(abs(fv - s[0]) < 1e-6 * max(1, abs(fv)) and np.max(np.abs(_vecx(x) - _vecx(s[1]))) < 1e-4 for s in sol_list):
            sol_list.append((fv, x, flag))
    arr = np.empty((1, len(sol_list)), dtype=object)
    for i, (fv, x, flag) in enumerate(sol_list):
        arr[0, i] = MStruct({'X': x, 'Fval': fv, 'Exitflag': flag})
    outs = [best[1], best[0], 1.0, MStruct({'funcCount': float(len(pts)), 'localSolverTotal': float(len(pts)), 'localSolverSuccess': float(len(sols))}),
            MStructArr(arr, ['X', 'Fval', 'Exitflag'])]
    return tuple(outs[:nargout])

_run_base = _BI.get('run')
def _b_run_global(*a, nargout=1):
    if a and type(a[0]) is MStruct and type(a[0].h) is dict and 'globalsolver' in a[0].h:
        return _global_run(a[0], a[1], a[2] if len(a) > 2 else None, nargout=nargout)
    if _run_base is None:
        raise MError('run: unsupported input.')
    return _run_base(*a, nargout=nargout)
_BI['run'] = _b_run_global

# ---- intlinprog, lsqlin, lsqnonneg, fminimax
@bi('intlinprog')
def _b_intlinprog(f, intcon, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, *rest, nargout=1):
    from scipy.optimize import milp, LinearConstraint, Bounds
    c = _vecx(f)
    n = c.size
    integ = np.zeros(n)
    for i in _flat(intcon) if not (type(intcon) is np.ndarray and intcon.size == 0) else []:
        integ[int(i) - 1] = 1
    cons = []
    nz = lambda v: None if v is None or (type(v) is np.ndarray and v.size == 0) else v
    A, b, Aeq, beq, lb, ub = map(nz, (A, b, Aeq, beq, lb, ub))
    if A is not None: cons.append(LinearConstraint(np.atleast_2d(_n(A)), -np.inf, _vecx(b)))
    if Aeq is not None: cons.append(LinearConstraint(np.atleast_2d(_n(Aeq)), _vecx(beq), _vecx(beq)))
    lo, hi = _bounds_of(lb, ub, n)
    res = milp(c, integrality=integ, bounds=Bounds(lo, hi), constraints=cons)
    if res.x is None:
        _out('No feasible solution found.\n')
        outs = [np.zeros((0, 0)), np.zeros((0, 0)), -2.0, MStruct({'message': res.message})]
        return tuple(outs[:nargout]) if nargout > 1 else outs[0]
    _out('\nOptimal solution found.\n\n')
    x = res.x.copy()
    x[integ == 1] = np.round(x[integ == 1])
    outs = [_r(x.reshape(-1, 1)), float(c @ x), 1.0, MStruct({'relativegap': 0.0, 'absolutegap': 0.0, 'numfeaspoints': 1.0, 'message': res.message})]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lsqnonneg')
def _b_lsqnonneg(C, d, *a, nargout=1):
    from scipy.optimize import nnls
    Cm = np.atleast_2d(np.asarray(_n(C), dtype=float))
    dv = _vecx(d)
    x, rn = nnls(Cm, dv)
    res = dv - Cm @ x
    outs = [_r(x.reshape(-1, 1)), float(rn ** 2), _r(res.reshape(-1, 1)), 1.0]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lsqlin')
def _b_lsqlin(C, d, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, x0=None, *rest, nargout=1):
    Cm = np.atleast_2d(np.asarray(_n(C), dtype=float))
    dv = _vecx(d)
    nz = lambda v: v is None or (type(v) is np.ndarray and v.size == 0)
    if nz(A) and nz(Aeq):
        from scipy.optimize import lsq_linear
        lo, hi = _bounds_of(None if nz(lb) else lb, None if nz(ub) else ub, Cm.shape[1])
        r = lsq_linear(Cm, dv, bounds=(lo, hi), tol=1e-12, lsmr_tol='auto')
        x = r.x
    else:
        H = Cm.T @ Cm
        fv = -Cm.T @ dv
        e = np.zeros((0, 0))
        q = _BI['quadprog'](_r(H), _r(fv.reshape(-1, 1)), A if not nz(A) else e, b if not nz(b) else e, Aeq if not nz(Aeq) else e,
                            beq if not nz(beq) else e, lb if not nz(lb) else e, ub if not nz(ub) else e, nargout=1)
        x = _vecx(q)
    res = Cm @ x - dv
    outs = [_r(x.reshape(-1, 1)), float(res @ res), _r(res.reshape(-1, 1)), 1.0]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('fminimax')
def _b_fminimax(fun, x0, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, nonlcon=None, *rest, nargout=1):
    from scipy.optimize import minimize
    shape = _shape(x0)
    xv = _vecx(x0)
    n = xv.size
    Fv = lambda x: np.asarray(_n(_callf(fun, _shape_like(x, shape))), dtype=float).ravel()
    t0 = float(np.max(Fv(xv)))
    cons = [{'type': 'ineq', 'fun': lambda z: z[-1] - Fv(z[:-1])}]
    nz = lambda v: v is None or (type(v) is np.ndarray and v.size == 0)
    if not nz(A):
        Am, bv = np.atleast_2d(_n(A)), _vecx(b)
        cons.append({'type': 'ineq', 'fun': lambda z: bv - Am @ z[:-1]})
    if not nz(Aeq):
        Aem, bev = np.atleast_2d(_n(Aeq)), _vecx(beq)
        cons.append({'type': 'eq', 'fun': lambda z: Aem @ z[:-1] - bev})
    if not nz(nonlcon) and type(nonlcon) is not MStruct:
        cons.append({'type': 'ineq', 'fun': lambda z: -_nonlcon_vals(nonlcon, z[:-1], shape)[0]})
        cons.append({'type': 'eq', 'fun': lambda z: _nonlcon_vals(nonlcon, z[:-1], shape)[1]})
    lo, hi = _bounds_of(None if nz(lb) else lb, None if nz(ub) else ub, n)
    bnds = [(l if np.isfinite(l) else None, h if np.isfinite(h) else None) for l, h in zip(lo, hi)] + [(None, None)]
    r = minimize(lambda z: z[-1], np.concatenate([xv, [t0]]), method='SLSQP', bounds=bnds, constraints=cons, options={'maxiter': 1000, 'ftol': 1e-12})
    x = r.x[:-1]
    F = Fv(x)
    _out('\nLocal minimum possible. Constraints satisfied.\n\n')
    outs = [_shape_like(x, shape), _r(F.reshape(-1, 1) if F.size > 1 else F), float(np.max(F)), 1.0 if r.success else 0.0]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---- boundary value problems
@bi('bvpinit')
def _b_bvpinit(x, yinit, params=None, nargout=1):
    xv = _vecx(x)
    if type(yinit) is MFunc:
        Y = np.column_stack([np.asarray(_n(yinit(_r(np.array(v)), nargout=1)), dtype=float).ravel() for v in xv])
    else:
        y0 = np.asarray(_n(yinit), dtype=float).ravel()
        Y = np.repeat(y0.reshape(-1, 1), xv.size, axis=1)
    f = {'x': _r(xv.reshape(1, -1)), 'y': _r(Y)}
    if params is not None:
        f['parameters'] = _r(np.asarray(_n(params), dtype=float).reshape(1, -1))
    return MStruct(f)

def _bvp(odefun, bcfun, solinit, opts=None, solver='bvp4c'):
    from scipy.integrate import solve_bvp
    x = _vecx(solinit.f['x'])
    Y = np.asarray(_n(solinit.f['y']), dtype=float)
    if Y.ndim == 1:
        Y = Y.reshape(1, -1)
    pars = _vecx(solinit.f['parameters']) if 'parameters' in solinit.f else None
    def f(xs, ys, p=None):
        out = np.zeros_like(ys)
        for j in range(xs.size):
            args = [float(xs[j]), _r(ys[:, j].reshape(-1, 1))]
            if p is not None:
                args.append(_r(np.asarray(p).reshape(1, -1)) if len(p) > 1 else float(p[0]))
            out[:, j] = np.asarray(_n(_callf(odefun, *args)), dtype=float).ravel()
        return out
    def bc(ya, yb, p=None):
        args = [_r(ya.reshape(-1, 1)), _r(yb.reshape(-1, 1))]
        if p is not None:
            args.append(_r(np.asarray(p).reshape(1, -1)) if len(p) > 1 else float(p[0]))
        return np.asarray(_n(_callf(bcfun, *args)), dtype=float).ravel()
    rtol = float(_f(_optv(opts, 'RelTol', 1e-3)))
    nmax = int(_f(_optv(opts, 'NMax', 1000)))
    if pars is not None:
        r = solve_bvp(lambda xs, ys, p: f(xs, ys, p), lambda ya, yb, p: bc(ya, yb, p), x, Y, p=pars, tol=rtol, max_nodes=nmax * 10)
    else:
        r = solve_bvp(f, bc, x, Y, tol=rtol, max_nodes=nmax * 10)
    if not r.success:
        raise MError('Unable to solve the collocation equations -- a singular Jacobian encountered or the maximum number of mesh points exceeded. (%s)' % r.message)
    sol = {'solver': solver, 'x': _r(r.x.reshape(1, -1)), 'y': _r(r.y), 'yp': _r(r.yp),
           'stats': MStruct({'nmeshpoints': float(r.x.size), 'maxres': float(np.max(r.rms_residuals)) if r.rms_residuals.size else 0.0})}
    if pars is not None:
        sol['parameters'] = _r(np.asarray(r.p).reshape(1, -1))
    return MStruct(sol, {'bvp': r.sol})

_BI['bvp4c'] = lambda odefun, bcfun, solinit, opts=None, nargout=1: _bvp(odefun, bcfun, solinit, opts, 'bvp4c')
_BI['bvp5c'] = lambda odefun, bcfun, solinit, opts=None, nargout=1: _bvp(odefun, bcfun, solinit, opts, 'bvp5c')

_deval0 = _BI.get('deval')
@bi('deval')
def _b_deval_bvp(sol, xint, idx=None, nargout=1):
    if type(sol) is MStruct and type(sol.h) is dict and 'bvp' in sol.h:
        xv = _vecx(xint)
        Y = sol.h['bvp'](xv)
        if idx is not None:
            Y = Y[[int(i) - 1 for i in _flat(idx)], :]
        return _r(Y)
    if _deval0 is None:
        raise MError('deval: unsupported solution structure.')
    return _deval0(sol, xint, *([idx] if idx is not None else []), nargout=nargout)

@bi('bvpset')
def _b_bvpset(*a, nargout=1):
    return MStruct({_s(a[i]): a[i + 1] for i in range(0, len(a) - 1, 2)})

# ---- interpolation
def _makima_fn(x, y):
    x = np.asarray(x, dtype=float); y = np.asarray(y, dtype=float)
    n = x.size
    dx = np.diff(x)
    m = np.diff(y) / dx
    mm = np.concatenate([[3 * m[0] - 2 * m[1] if n > 2 else m[0], 2 * m[0] - m[1] if n > 2 else m[0]], m,
                         [2 * m[-1] - m[-2] if n > 2 else m[-1], 3 * m[-1] - 2 * m[-2] if n > 2 else m[-1]]])
    d = np.zeros(n)
    for i in range(n):
        m1, m2, m3, m4 = mm[i], mm[i + 1], mm[i + 2], mm[i + 3]
        w1 = abs(m4 - m3) + abs(m4 + m3) / 2
        w2 = abs(m2 - m1) + abs(m2 + m1) / 2
        d[i] = 0.0 if w1 + w2 == 0 else (w1 * m2 + w2 * m3) / (w1 + w2)
    from scipy.interpolate import CubicHermiteSpline
    return CubicHermiteSpline(x, y, d, extrapolate=True)

@bi('makima')
def _b_makima(x, y, xq=None, nargout=1):
    xv = _vecx(x); yv = _vecx(y)
    order = np.argsort(xv)
    sp_ = _makima_fn(xv[order], yv[order])
    if xq is None:
        return _pp_from_scipy(sp_)
    XQ = np.asarray(_n(xq), dtype=float)
    return _r(sp_(XQ))

def _pp_from_scipy(sp_):
    c = np.asarray(sp_.c)          # (k, m) or (k, m, d): descending powers
    br = np.asarray(sp_.x)
    if c.ndim == 3:
        k, m, d = c.shape
        coefs = c.transpose(1, 2, 0).reshape(m * d, k)    # rows: piece-major, component fastest
        return MStruct({'form': 'pp', 'breaks': _r(br.reshape(1, -1)), 'coefs': _r(coefs), 'pieces': float(m), 'order': float(k), 'dim': float(d)})
    return MStruct({'form': 'pp', 'breaks': _r(br.reshape(1, -1)), 'coefs': _r(c.T.copy()), 'pieces': float(c.shape[1]), 'order': float(c.shape[0]), 'dim': 1.0})

_spline0 = _BI['spline']
@bi('spline')
def _b_spline_pp(x, y, xq=None, nargout=1):
    if xq is None:
        from scipy.interpolate import CubicSpline
        xv = _vecx(x)
        Ym = np.asarray(_n(y), dtype=float)
        if Ym.ndim == 2 and min(Ym.shape) > 1:
            if Ym.shape[1] == xv.size + 2:
                sp_ = CubicSpline(xv, Ym[:, 1:-1].T, bc_type=((1, Ym[:, 0]), (1, Ym[:, -1])))
            else:
                sp_ = CubicSpline(xv, Ym.T, bc_type='not-a-knot')
            return _pp_from_scipy(sp_)
        yv = _vecx(y)
        if yv.size == xv.size + 2:
            sp_ = CubicSpline(xv, yv[1:-1], bc_type=((1, yv[0]), (1, yv[-1])))
        else:
            sp_ = CubicSpline(xv, yv, bc_type='not-a-knot')
        return _pp_from_scipy(sp_)
    return _spline0(x, y, xq, nargout=nargout)

_pchip0 = _BI['pchip']
@bi('pchip')
def _b_pchip_pp(x, y, xq=None, nargout=1):
    if xq is None:
        from scipy.interpolate import PchipInterpolator
        return _pp_from_scipy(PchipInterpolator(_vecx(x), _vecx(y)))
    return _pchip0(x, y, xq, nargout=nargout)

@bi('mkpp')
def _b_mkpp(breaks, coefs, d=1.0, nargout=1):
    br = _vecx(breaks)
    C = np.atleast_2d(np.asarray(_n(coefs), dtype=float))
    return MStruct({'form': 'pp', 'breaks': _r(br.reshape(1, -1)), 'coefs': _r(C), 'pieces': float(br.size - 1), 'order': float(C.shape[1]), 'dim': float(_f(d))})

@bi('unmkpp')
def _b_unmkpp(pp, nargout=1):
    outs = [pp.f['breaks'], pp.f['coefs'], pp.f['pieces'], pp.f['order'], pp.f['dim']]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('ppval')
def _b_ppval(pp, xq, nargout=1):
    br = _vecx(pp.f['breaks'])
    C = np.atleast_2d(np.asarray(_n(pp.f['coefs']), dtype=float))
    d = int(_f(pp.f.get('dim', 1.0)))
    XQ = np.asarray(_n(xq), dtype=float)
    flat = XQ.ravel(order='F')
    idx = np.clip(np.searchsorted(br, flat, side='right') - 1, 0, br.size - 2)
    t = flat - br[idx]
    k = C.shape[1]
    out = np.zeros((d, flat.size))
    for comp in range(d):
        rows = idx * d + comp
        v = np.zeros_like(flat)
        for j in range(k):
            v = v * t + C[rows, j]
        v[np.isnan(flat)] = np.nan
        out[comp] = v
    if d == 1:
        return _r(out[0].reshape(XQ.shape, order='F'))
    return _r(out if flat.size > 1 or True else out)

def _makima_nd(grids, V, p, extrap=np.nan):
    arr = V
    for d in range(len(grids) - 1, -1, -1):
        g = grids[d]
        if np.isfinite(extrap) is False and (p[d] < g[0] or p[d] > g[-1]):
            return extrap
        if (p[d] < g[0] - 1e-12 or p[d] > g[-1] + 1e-12) and not (isinstance(extrap, float) and np.isnan(extrap) is False):
            return extrap
        moved = np.moveaxis(arr, d, -1)
        flat = moved.reshape(-1, moved.shape[-1])
        vals = np.array([_makima_fn(g, row)(p[d]) for row in flat])
        arr = vals.reshape(moved.shape[:-1])
    return float(arr)

@bi('interpn')
def _b_interpn(*a, nargout=1):
    from scipy.interpolate import RegularGridInterpolator
    a = list(a)
    method, extrap = 'linear', np.nan
    if a and type(a[-1]) is str:
        method = _s(a.pop()).lower()
    elif len(a) >= 2 and type(a[-2]) is str:
        extrap = float(_f(a.pop())); method = _s(a.pop()).lower()
    if a and np.asarray(_n(a[0])).ndim >= 2 and len(a) == np.asarray(_n(a[0])).ndim + 1:
        V0 = np.asarray(_n(a[0]), dtype=float)
        a = [_r(np.arange(1, V0.shape[d] + 1, dtype=float)) for d in range(V0.ndim)] + list(a)
    k = (len(a) - 1) // 2
    grids_in, V, Q = a[:k], np.asarray(_n(a[k]), dtype=float), a[k + 1:]
    grids = []
    for d, G in enumerate(grids_in):
        Ga = np.asarray(_n(G), dtype=float)
        if Ga.ndim >= 2 and Ga.size > max(Ga.shape):
            idx = [0] * Ga.ndim; idx[d] = slice(None)
            grids.append(Ga[tuple(idx)].ravel())
        else:
            grids.append(Ga.ravel())
    if method == 'makima':
        QA = np.broadcast_arrays(*[np.asarray(_n(q), dtype=float) for q in Q])
        pts = np.stack([q.ravel(order='F') for q in QA], axis=-1)
        Vg = V.reshape([g.size for g in grids], order='F') if V.ndim == 1 else V
        out = np.array([_makima_nd(grids, Vg, p_, extrap) for p_ in pts])
        return _r(out.reshape(QA[0].shape, order='F'))
    m = {'linear': 'linear', 'nearest': 'nearest', 'cubic': 'cubic', 'spline': 'cubic', 'pchip': 'pchip'}.get(method, 'linear')
    f = RegularGridInterpolator(tuple(grids), V.reshape([g.size for g in grids], order='F') if V.ndim == 1 else V, method=m, bounds_error=False, fill_value=extrap)
    QA = np.broadcast_arrays(*[np.asarray(_n(q), dtype=float) for q in Q])
    pts = np.stack([q.ravel(order='F') for q in QA], axis=-1)
    return _r(f(pts).reshape(QA[0].shape, order='F'))

@bi('interp3')
def _b_interp3(*a, nargout=1):
    a = list(a)
    method = 'linear'; extrap = None
    if a and type(a[-1]) is str:
        method = _s(a.pop())
    elif len(a) >= 2 and type(a[-2]) is str:
        extrap = a.pop(); method = _s(a.pop())
    if len(a) == 4:
        V0 = np.asarray(_n(a[0]), dtype=float)
        X, Y, Z = np.meshgrid(np.arange(1, V0.shape[1] + 1.0), np.arange(1, V0.shape[0] + 1.0), np.arange(1, V0.shape[2] + 1.0))
        a = [X, Y, Z] + list(a)
    X, Y, Z, V, Xq, Yq, Zq = a
    Va = np.asarray(_n(V), dtype=float)
    Xa, Ya, Za = (np.asarray(_n(q), dtype=float) for q in (X, Y, Z))
    xg = Xa[0, :, 0] if Xa.ndim == 3 else Xa.ravel()
    yg = Ya[:, 0, 0] if Ya.ndim == 3 else Ya.ravel()
    zg = Za[0, 0, :] if Za.ndim == 3 else Za.ravel()
    args = [_r(yg), _r(xg), _r(zg), _r(Va), Yq, Xq, Zq, method] + ([extrap] if extrap is not None else [])
    return _b_interpn(*args)

@bi('scatteredInterpolant')
def _b_scatteredInterpolant(*a, nargout=1):
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, CloughTocher2DInterpolator
    a = list(a)
    method = 'linear'
    strs = [x for x in a if type(x) is str]
    a = [x for x in a if type(x) is not str]
    if strs:
        method = _s(strs[0]).lower()
    if len(a) == 2:
        P = np.asarray(_n(a[0]), dtype=float); v = _vecx(a[1])
    else:
        P = np.column_stack([_vecx(c) for c in a[:-1]]); v = _vecx(a[-1])
    if method == 'nearest':
        fn = NearestNDInterpolator(P, v)
    elif method == 'natural' and P.shape[1] == 2:
        fn = CloughTocher2DInterpolator(P, v)
    else:
        lin = LinearNDInterpolator(P, v)
        near = NearestNDInterpolator(P, v)
        extrap = (_s(strs[1]).lower() if len(strs) > 1 else ('nearest' if method == 'nearest' else 'linear'))
        Pts, vals = P.copy(), v.copy()
        def fn(pts, lin=lin, near=near, extrap=extrap):
            pts = np.atleast_2d(pts)
            r = lin(pts)
            bad = np.isnan(r)
            if np.any(bad) and extrap == 'nearest':
                r[bad] = near(pts[bad])
            elif np.any(bad) and extrap != 'none':
                # linear extrapolation: local least-squares plane through the nearest data points
                k = min(len(vals), 3 * (Pts.shape[1] + 1))
                for i in np.nonzero(bad)[0]:
                    d2 = np.sum((Pts - pts[i]) ** 2, axis=1)
                    nb = np.argsort(d2)[:k]
                    X = np.column_stack([np.ones(k), Pts[nb]])
                    coef, *_ = np.linalg.lstsq(X, vals[nb], rcond=None)
                    r[i] = coef[0] + pts[i] @ coef[1:]
            return r
    obj = object.__new__(MGridInterp)
    obj.grids = [P[:, k] for k in range(P.shape[1])]
    obj.values = v
    obj.method = method
    obj.extrap = 'linear'
    obj.f = fn
    return obj

# ---- fft and filters
def _fftdim(X, n, dim):
    A = np.asarray(_n(X))
    if A.ndim == 0:
        A = A.reshape(1, 1)
    ax = (0 if A.shape[0] != 1 else 1) if dim is None else int(_f(dim)) - 1
    nn = None if n is None or (type(n) is np.ndarray and n.size == 0) else int(_f(n))
    return A, nn, ax

def _cplx(r):
    return _r(r)

@bi('fft')
def _b_fft(X, n=None, dim=None, nargout=1):
    A, nn, ax = _fftdim(X, n, dim)
    return _cplx(np.fft.fft(A, n=nn, axis=ax))

@bi('ifft')
def _b_ifft(X, n=None, dim=None, *rest, nargout=1):
    flags = [r for r in (n, dim) + rest if type(r) is str]
    sym = any(_s(r).lower() == 'symmetric' for r in flags)
    if type(n) is str: n = None
    if type(dim) is str: dim = None
    A, nn, ax = _fftdim(X, n, dim)
    r = np.fft.ifft(A, n=nn, axis=ax)
    if not sym and nn is None:
        sym = _conjsym(np.moveaxis(np.asarray(A, dtype=complex), ax, 0), (0,))
    return _r(r.real if sym else r)

def _conjsym(B, axes):
    C = B
    for ax in axes:
        C = np.roll(np.flip(C, axis=ax), 1, axis=ax)
    C = np.conj(C)
    scale = float(np.max(np.abs(B))) if B.size else 0.0
    return bool(np.all(np.abs(B - C) <= 1e-12 * max(scale, 1e-300)))

@bi('fft2')
def _b_fft2(X, m=None, n=None, nargout=1):
    A = np.asarray(_n(X))
    s = None if m is None else (int(_f(m)), int(_f(n)))
    return _r(np.fft.fft2(A, s=s))

@bi('ifft2')
def _b_ifft2(X, m=None, n=None, nargout=1):
    A = np.asarray(_n(X))
    s = None if m is None or type(m) is str else (int(_f(m)), int(_f(n)))
    r = np.fft.ifft2(A, s=s)
    if (type(m) is str and _s(m).lower() == 'symmetric') or (s is None and _conjsym(np.asarray(A, dtype=complex), (0, 1))):
        r = r.real
    return _r(r)

if 'fftshift' not in _BI:
    _BI['fftshift'] = lambda X, dim=None, nargout=1: _r(np.fft.fftshift(np.asarray(_n(X)), axes=None if dim is None else int(_f(dim)) - 1))
    _BI['ifftshift'] = lambda X, dim=None, nargout=1: _r(np.fft.ifftshift(np.asarray(_n(X)), axes=None if dim is None else int(_f(dim)) - 1))

@bi('filtfilt')
def _b_filtfilt(b, a, x, nargout=1):
    from scipy.signal import filtfilt
    bv, av = _vecx(b), _vecx(a)
    X = np.asarray(_n(x), dtype=float)
    row = X.ndim == 2 and X.shape[0] == 1
    Y = X.T if row else X
    nf = max(bv.size, av.size)
    r = filtfilt(bv, av, Y, axis=0, padtype='odd', padlen=3 * (nf - 1))
    return _r(r.T if row else r)

# ---- containers.Map (a handle object)
class MMap(object):
    __slots__ = ('d', 'ktype', 'vtype')
    def __init__(self, ktype='char', vtype='any'):
        self.d = {}
        self.ktype = ktype
        self.vtype = vtype

def _mkey(M, k):
    if M.ktype == 'char':
        if type(k) is not str:
            raise MError("Specified key type does not match the type expected for this container.")
        return k
    if type(k) is str:
        raise MError("Specified key type does not match the type expected for this container.")
    return float(_f(k))

def _map_ctor(*a, nargout=1):
    a = list(a)
    opts = {}
    i = 0
    pos = []
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() in ('keytype', 'valuetype', 'uniformvalues') and i + 1 < len(a) and (len(a) - i) % 2 == 0:
            opts[_s(a[i]).lower()] = a[i + 1]; i += 2; continue
        pos.append(a[i]); i += 1
    kt = _s(opts.get('keytype', 'char'))
    vt = _s(opts.get('valuetype', 'any'))
    M = MMap(kt, vt)
    if pos:
        ks, vs = pos[0], pos[1] if len(pos) > 1 else None
        if type(ks) is MCell:
            klist = list(ks.a.ravel(order='F'))
            vlist = list(vs.a.ravel(order='F')) if type(vs) is MCell else [vs] * len(klist) if len(klist) == 1 else list(_flat(vs))
        else:
            klist = [ks] if type(ks) is str else [float(v) for v in _flat(ks)]
            vlist = [vs] if len(klist) == 1 else (list(vs.a.ravel(order='F')) if type(vs) is MCell else [float(v) for v in _flat(vs)])
        if type(klist[0]) is not str:
            M.ktype = 'double' if 'keytype' not in opts else kt
        if len(klist) != len(vlist):
            raise MError('The number of keys and values must be the same.')
        for k, v in zip(klist, vlist):
            M.d[_mkey(M, k)] = _mapval(v)
        if 'valuetype' not in opts and vlist and all(isinstance(v, float) for v in vlist):
            M.vtype = 'double'
        if 'valuetype' not in opts and vlist and all(type(v) is str for v in vlist):
            M.vtype = 'char'
    return M

@bi('containers')
def _b_containers(*a, nargout=1):
    return MStruct({'Map': MFunc(_map_ctor, '@containers.Map', -1)})

def _map_sorted_keys(M):
    return sorted(M.d.keys())

_idx_mp0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MMap:
        if type(args) is not list:
            args = args(np.zeros((1, 1)))
        if len(args) != 1:
            raise MError('Only one level of indexing is supported by a containers.Map.')
        k = _mkey(A, args[0])
        if k not in A.d:
            raise MError("The specified key is not present in this container.")
        return _mapval(A.d[k])
    return _idx_mp0(A, args, nargout)

def _mapval(v):
    if isinstance(v, (np.floating, np.integer)) and not isinstance(v, bool):
        return float(v)
    if type(v) is np.ndarray and v.ndim == 0:
        return float(v)
    return v

_assign_val_mp0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) is MMap:
        if type(args) is not list:
            args = args(np.zeros((1, 1)))
        A.d[_mkey(A, args[0])] = _mapval(rhs)
        return A
    return _assign_val_mp0(A, args, rhs, own)

_cp_mp0 = _cp
def _cp(x):
    if type(x) is MMap:
        return x               # handle semantics
    return _cp_mp0(x)

_fld_mp0 = _fld
def _fld(S, name):
    if type(S) is MMap:
        nm = _s(name)
        if nm == 'Count':
            return float(len(S.d))
        if nm == 'KeyType':
            return S.ktype
        if nm == 'ValueType':
            return S.vtype
        if nm == 'keys':
            return _map_keys(S)
        if nm == 'values':
            return _map_values(S)
        if nm == 'isKey':
            return MFunc(lambda k, nargout=1: _map_iskey(S, k), '@isKey', 1)
        if nm == 'remove':
            return MFunc(lambda k, nargout=1: _map_remove(S, k), '@remove', 1)
        if nm == 'length':
            return float(len(S.d))
        raise MError("Unrecognized property '%s' for class 'containers.Map'." % nm)
    return _fld_mp0(S, name)

_class_mp0 = _class
def _class(x):
    if type(x) is MMap:
        return 'containers.Map'
    return _class_mp0(x)

_shape_mp0 = _shape
def _shape(x):
    if type(x) is MMap:
        return (len(x.d), 1)
    return _shape_mp0(x)

_dispstr_mp0 = _dispstr
def _dispstr(name, x):
    if type(x) is MMap:
        return '%s = \n\n  Map with properties:\n\n        Count: %d\n      KeyType: %s\n    ValueType: %s\n\n' % (name, len(x.d), x.ktype, x.vtype)
    return _dispstr_mp0(name, x)

_ws_value_mp0 = _ws_value
def _ws_value(v):
    if type(v) is MMap:
        return '%d×1 Map' % len(v.d)
    return _ws_value_mp0(v)

_summ_mp0 = _summ
def _summ(v, inner=False):
    if type(v) is MMap:
        return '%s containers.Map' % ('1×1')
    return _summ_mp0(v, inner)

def _map_on(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and type(a[0]) is MMap:
            return fn(*a, nargout=nargout)
        if base is None:
            raise MError('%s: unsupported input.' % name)
        return base(*a, nargout=nargout)
    _BI[name] = w

def _map_keys(M, nargout=1):
    ks = _map_sorted_keys(M)
    c = np.empty((1, len(ks)), dtype=object)
    for i, k in enumerate(ks):
        c[0, i] = k
    return MCell(c)

def _map_values(M, keys=None, nargout=1):
    ks = _map_sorted_keys(M) if keys is None else [_mkey(M, k) for k in keys.a.ravel(order='F')]
    c = np.empty((1, len(ks)), dtype=object)
    for i, k in enumerate(ks):
        if k not in M.d:
            raise MError("The specified key is not present in this container.")
        c[0, i] = _mapval(M.d[k])
    return MCell(c)

def _map_iskey(M, k, nargout=1):
    if type(k) is MCell:
        return _r(np.array([[(_mkey(M, x) in M.d) for x in k.a.ravel(order='F')]]).reshape(k.a.shape))
    return _mkey(M, k) in M.d

def _map_remove(M, k, nargout=1):
    ks = [k] if type(k) is not MCell else list(k.a.ravel(order='F'))
    for x in ks:
        kk = _mkey(M, x)
        if kk not in M.d:
            raise MError("The specified key is not present in this container.")
        del M.d[kk]
    return M

_map_on('keys', _map_keys)
_map_on('values', _map_values)
_map_on('isKey', _map_iskey)
_map_on('remove', _map_remove)
_map_on('length', lambda M, nargout=1: float(len(M.d)))
_map_on('numel', lambda M, nargout=1: float(len(M.d)))
_map_on('isempty', lambda M, nargout=1: len(M.d) == 0)
_map_on('isobject', lambda M, nargout=1: True)

_init_ns()
_NS['MMap'] = MMap


# =====================================================================================
# HYPOTHESIS TESTS, NONLINEAR REGRESSION, BOOTSTRAP, STATISTICAL PLOTS,
# UNIT-ROOT / RESIDUAL TESTS AND GARCH
# =====================================================================================
def _ht_opts(a):
    pos, o = [], {}
    i = 0
    keys = ('alpha', 'tail', 'vartype', 'dim', 'method', 'model', 'lags', 'test', 'trend', 'type', 'nbins', 'cdf', 'display', 'dof',
            'weights', 'options', 'errormodel', 'nboot', 'kernel', 'bandwidth', 'rows')
    while i < len(a):
        if type(a[i]) is str and _s(a[i]).lower() in keys and i + 1 < len(a):
            o[_s(a[i]).lower()] = a[i + 1]; i += 2; continue
        pos.append(a[i]); i += 1
    return pos, o

def _col(x):
    v = np.asarray(_n(x), dtype=float)
    return v.ravel(order='F')

def _nonan(v):
    return v[~np.isnan(v)]

def _tailp(stat, dist, tail):
    if tail == 'right':
        return float(dist.sf(stat))
    if tail == 'left':
        return float(dist.cdf(stat))
    return float(min(1.0, 2 * min(dist.cdf(stat), dist.sf(stat))))

def _ht_ret(h, p, ci, stats, nargout):
    outs = [float(h), float(p), ci, stats]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('ttest')
def _b_ttest(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X = _col(x)
    if pos and np.asarray(_n(pos[0])).size > 1:
        X = X - _col(pos[0])
        m = 0.0
    else:
        m = float(_f(pos[0])) if pos else 0.0
    X = _nonan(X)
    n = X.size
    st = _sp_stats()
    mu, sd = X.mean(), X.std(ddof=1)
    se = sd / math.sqrt(n)
    t = (mu - m) / se
    df = n - 1
    dist = st.t(df)
    p = _tailp(t, dist, tail)
    if tail == 'both':
        c = st.t.ppf(1 - alpha / 2, df); ci = np.array([[mu - c * se, mu + c * se]])
    elif tail == 'right':
        ci = np.array([[mu - st.t.ppf(1 - alpha, df) * se, np.inf]])
    else:
        ci = np.array([[-np.inf, mu + st.t.ppf(1 - alpha, df) * se]])
    ci = ci.T if True else ci
    return _ht_ret(p <= alpha, p, _r(ci), MStruct({'tstat': float(t), 'df': float(df), 'sd': float(sd)}), nargout)

@bi('ttest2')
def _b_ttest2(x, y, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    vt = _s(o.get('vartype', 'equal')).lower()
    X, Y = _nonan(_col(x)), _nonan(_col(y))
    nx, ny = X.size, Y.size
    st = _sp_stats()
    dm = X.mean() - Y.mean()
    vx, vy = X.var(ddof=1), Y.var(ddof=1)
    if vt == 'unequal':
        se = math.sqrt(vx / nx + vy / ny)
        df = (vx / nx + vy / ny) ** 2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1))
        sd = _r(np.array([[math.sqrt(vx), math.sqrt(vy)]]))
    else:
        df = nx + ny - 2
        sp = math.sqrt(((nx - 1) * vx + (ny - 1) * vy) / df)
        se = sp * math.sqrt(1 / nx + 1 / ny)
        sd = float(sp)
    t = dm / se
    p = _tailp(t, st.t(df), tail)
    if tail == 'both':
        c = st.t.ppf(1 - alpha / 2, df); ci = [dm - c * se, dm + c * se]
    elif tail == 'right':
        ci = [dm - st.t.ppf(1 - alpha, df) * se, np.inf]
    else:
        ci = [-np.inf, dm + st.t.ppf(1 - alpha, df) * se]
    return _ht_ret(p <= alpha, p, _r(np.array(ci).reshape(-1, 1)), MStruct({'tstat': float(t), 'df': float(df), 'sd': sd}), nargout)

@bi('ztest')
def _b_ztest(x, m, sigma, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X = _nonan(_col(x))
    se = float(_f(sigma)) / math.sqrt(X.size)
    z = (X.mean() - float(_f(m))) / se
    st = _sp_stats()
    p = _tailp(z, st.norm, tail)
    if tail == 'right':
        ci = _r(np.array([[X.mean() - st.norm.ppf(1 - alpha) * se], [np.inf]]))
    elif tail == 'left':
        ci = _r(np.array([[-np.inf], [X.mean() + st.norm.ppf(1 - alpha) * se]]))
    else:
        c = st.norm.ppf(1 - alpha / 2)
        ci = _r(np.array([[X.mean() - c * se], [X.mean() + c * se]]))
    outs = [float(p <= alpha), p, ci, float(z), float(z)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('vartest')
def _b_vartest(x, v, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X = _nonan(_col(x)); n = X.size; df = n - 1
    s2 = X.var(ddof=1)
    chi = df * s2 / float(_f(v))
    st = _sp_stats()
    p = _tailp(chi, st.chi2(df), tail)
    if tail == 'right':
        ci = _r(np.array([[df * s2 / st.chi2.ppf(1 - alpha, df)], [np.inf]]))
    elif tail == 'left':
        ci = _r(np.array([[0.0], [df * s2 / st.chi2.ppf(alpha, df)]]))
    else:
        ci = _r(np.array([[df * s2 / st.chi2.ppf(1 - alpha / 2, df)], [df * s2 / st.chi2.ppf(alpha / 2, df)]]))
    return _ht_ret(p <= alpha, p, ci, MStruct({'chisqstat': float(chi), 'df': float(df)}), nargout)

@bi('vartest2')
def _b_vartest2(x, y, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'both')).lower()
    X, Y = _nonan(_col(x)), _nonan(_col(y))
    d1, d2 = X.size - 1, Y.size - 1
    F = X.var(ddof=1) / Y.var(ddof=1)
    st = _sp_stats()
    p = _tailp(F, st.f(d1, d2), tail)
    if tail == 'right':
        ci = _r(np.array([[F / st.f.ppf(1 - alpha, d1, d2)], [np.inf]]))
    elif tail == 'left':
        ci = _r(np.array([[0.0], [F / st.f.ppf(alpha, d1, d2)]]))
    else:
        ci = _r(np.array([[F / st.f.ppf(1 - alpha / 2, d1, d2)], [F / st.f.ppf(alpha / 2, d1, d2)]]))
    return _ht_ret(p <= alpha, p, ci, MStruct({'fstat': float(F), 'df1': float(d1), 'df2': float(d2)}), nargout)

@bi('signrank')
def _b_signrank(x, y=None, *a, nargout=1):
    pos, o = _ht_opts(([y] if y is not None and type(y) is not str else []) + ([y] if type(y) is str else []) + list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    X = _col(x)
    if pos:
        Y = np.asarray(_n(pos[0]), dtype=float).ravel(order='F')
        X = X - (Y if Y.size > 1 else Y[0])
    X = _nonan(X)
    X = X[X != 0]
    n = X.size
    st = _sp_stats()
    ranks = st.rankdata(np.abs(X))
    W = float(ranks[X > 0].sum())
    method = _s(o.get('method', 'exact' if n <= 15 else 'approximate')).lower()
    stats = {'signedrank': W}
    if method == 'exact':
        r = st.wilcoxon(X, zero_method='wilcox', method='exact')
        p = float(r.pvalue)
    else:
        mu = n * (n + 1) / 4
        _, cnt = np.unique(np.abs(X), return_counts=True)
        var = n * (n + 1) * (2 * n + 1) / 24 - np.sum(cnt ** 3 - cnt) / 48
        z = (W - mu - 0.5 * np.sign(W - mu)) / math.sqrt(var)
        p = float(2 * st.norm.sf(abs(z)))
        stats['zval'] = float(z)
    outs = [p, float(p <= alpha), MStruct(stats)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('ranksum')
def _b_ranksum(x, y, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    X, Y = _nonan(_col(x)), _nonan(_col(y))
    nx, ny = X.size, Y.size
    st = _sp_stats()
    allv = np.concatenate([X, Y])
    ranks = st.rankdata(allv)
    R = float(ranks[:nx].sum())
    if nx > ny:
        smaller_rank = float(ranks[nx:].sum()); ns = ny
    else:
        smaller_rank = R; ns = nx
    exact = (nx + ny < 20) and min(nx, ny) < 10
    method = _s(o.get('method', 'exact' if exact else 'approximate')).lower()
    stats = {'ranksum': R}
    if method == 'exact':
        r = st.mannwhitneyu(X, Y, alternative='two-sided', method='exact')
        p = float(r.pvalue)
    else:
        mu = ns * (nx + ny + 1) / 2
        _, cnt = np.unique(allv, return_counts=True)
        N = nx + ny
        var = nx * ny / 12 * ((N + 1) - np.sum(cnt ** 3 - cnt) / (N * (N - 1)))
        mu = nx * (nx + ny + 1) / 2
        z = (R - mu - 0.5 * np.sign(R - mu)) / math.sqrt(var)
        p = float(2 * st.norm.sf(abs(z)))
        stats['zval'] = float(z)
    outs = [p, float(p <= alpha), MStruct(stats)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

def _groups(y, g):
    Y = np.asarray(_n(y), dtype=float)
    if g is None or (type(g) is np.ndarray and g.size == 0):
        if Y.ndim == 2 and Y.shape[1] > 1 and Y.shape[0] > 1:
            groups = [_nonan(Y[:, j]) for j in range(Y.shape[1])]
            return groups, [str(j + 1) for j in range(Y.shape[1])]
        raise MError('Provide a group variable, or a matrix with one column per group.')
    yv = Y.ravel(order='F')
    if type(g) is MCell:
        labels = [str(v) for v in g.a.ravel(order='F')]
    else:
        labels = [_g(float(v), 10) for v in _col(g)]
    names = []
    for l in labels:
        if l not in names:
            names.append(l)
    if type(g) is not MCell:
        names.sort(key=float)
    groups = [_nonan(np.array([yv[i] for i in range(len(yv)) if labels[i] == nm])) for nm in names]
    return groups, names

def _anova_table(rows):
    hdr = ['Source', 'SS', 'df', 'MS', 'F', 'Prob>F']
    tbl = np.empty((len(rows) + 1, 6), dtype=object)
    for j, hname in enumerate(hdr):
        tbl[0, j] = hname
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            tbl[i + 1, j] = (v if type(v) is str else float(v)) if v is not None else np.zeros((0, 0))
    return MCell(tbl)

def _print_anova(title, rows, cols=('Source', 'SS', 'df', 'MS', 'F', 'Prob>F')):
    lines = ['', title, '%-10s %12s %6s %12s %10s %10s' % cols]
    for r in rows:
        vals = ['%-10s' % r[0]] + ['%12.5g' % r[1], '%6d' % int(r[2])] + [('%12.5g' % r[3]) if r[3] is not None else ' ' * 12,
                ('%10.4g' % r[4]) if r[4] is not None else ' ' * 10, ('%10.4g' % r[5]) if r[5] is not None else ' ' * 10]
        lines.append(' '.join(vals))
    _out('\n'.join(lines) + '\n\n')

@bi('anova1')
def _b_anova1(y, group=None, disp='on', nargout=1):
    groups, names = _groups(y, group)
    allv = np.concatenate(groups)
    N, k = allv.size, len(groups)
    gm = allv.mean()
    ssb = sum(g.size * (g.mean() - gm) ** 2 for g in groups)
    ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
    dfb, dfw = k - 1, N - k
    msb, msw = ssb / dfb, ssw / dfw
    F = msb / msw
    p = float(_sp_stats().f.sf(F, dfb, dfw))
    rows = [['Groups', ssb, dfb, msb, F, p], ['Error', ssw, dfw, msw, None, None], ['Total', ssb + ssw, N - 1, None, None, None]]
    if _s(disp).lower() != 'off':
        _print_anova('One-way ANOVA', rows)
    stats = MStruct({'gnames': MCell(np.array(names, dtype=object).reshape(-1, 1)), 'n': _r(np.array([[g.size for g in groups]], dtype=float)),
                     'source': 'anova1', 'means': _r(np.array([[g.mean() for g in groups]])), 'df': float(dfw), 's': math.sqrt(msw)})
    outs = [p, _anova_table(rows), stats]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kruskalwallis')
def _b_kruskalwallis(y, group=None, disp='on', nargout=1):
    groups, names = _groups(y, group)
    st = _sp_stats()
    r = st.kruskal(*groups)
    N = sum(g.size for g in groups); k = len(groups)
    if _s(disp).lower() != 'off':
        _out('\nKruskal-Wallis ANOVA: Chi-sq = %.5g, df = %d, Prob>Chi-sq = %.4g\n\n' % (r.statistic, k - 1, r.pvalue))
    tbl = np.empty((4, 6), dtype=object)
    for j, hname in enumerate(['Source', 'SS', 'df', 'MS', 'Chi-sq', 'Prob>Chi-sq']):
        tbl[0, j] = hname
    tbl[1, 0], tbl[1, 2], tbl[1, 4], tbl[1, 5] = 'Groups', float(k - 1), float(r.statistic), float(r.pvalue)
    tbl[2, 0], tbl[2, 2] = 'Error', float(N - k)
    tbl[3, 0], tbl[3, 2] = 'Total', float(N - 1)
    for i in range(4):
        for j in range(6):
            if tbl[i, j] is None:
                tbl[i, j] = np.zeros((0, 0))
    outs = [float(r.pvalue), MCell(tbl), MStruct({'gnames': MCell(np.array(names, dtype=object).reshape(-1, 1)), 'source': 'kruskalwallis'})]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kstest')
def _b_kstest(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    tail = _s(o.get('tail', 'unequal')).lower()
    X = _nonan(_col(x))
    st = _sp_stats()
    cdf = o.get('cdf')
    if cdf is None:
        F = st.norm.cdf
    elif type(cdf) is MStruct and type(cdf.h) is dict and 'dist' in cdf.h:
        F = cdf.h['frozen'].cdf
    else:
        C = np.asarray(_n(cdf), dtype=float)
        xs, ps = C[:, 0], C[:, 1]
        F = lambda v: np.interp(v, xs, ps)
    alt = {'unequal': 'two-sided', 'larger': 'greater', 'smaller': 'less'}.get(tail, 'two-sided')
    r = st.kstest(X, F, alternative=alt)
    n = X.size
    cv = float(st.kstwo.ppf(1 - alpha, n)) if alt == 'two-sided' else math.sqrt(-math.log(alpha) / (2 * n))
    outs = [float(r.pvalue <= alpha), float(r.pvalue), float(r.statistic), cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kstest2')
def _b_kstest2(x1, x2, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    r = _sp_stats().ks_2samp(_nonan(_col(x1)), _nonan(_col(x2)))
    outs = [float(r.pvalue <= alpha), float(r.pvalue), float(r.statistic)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

_MCCACHE = {}
def _mc_rs():
    return np.random.RandomState(20261209)

def _jb_stat(X):
    n = X.shape[-1]
    m = X.mean(axis=-1, keepdims=True)
    d = X - m
    m2 = (d ** 2).mean(axis=-1); m3 = (d ** 3).mean(axis=-1); m4 = (d ** 4).mean(axis=-1)
    S = m3 / m2 ** 1.5; K = m4 / m2 ** 2
    return n / 6 * (S ** 2 + (K - 3) ** 2 / 4)

@bi('jbtest')
def _b_jbtest(x, alpha=0.05, *a, nargout=1):
    X = _nonan(_col(x)); n = X.size
    alpha = float(_f(alpha)) if type(alpha) is not str else 0.05
    jb = float(_jb_stat(X))
    st = _sp_stats()
    if n > 2000:
        p = float(st.chi2.sf(jb, 2)); cv = float(st.chi2.ppf(1 - alpha, 2))
    else:
        key = ('jb', n)
        if key not in _MCCACHE:
            rs = _mc_rs(); sims = []
            reps = 20000
            chunk = max(1, 2_000_000 // n)
            done = 0
            while done < reps:
                k = min(chunk, reps - done)
                sims.append(_jb_stat(rs.standard_normal((k, n)))); done += k
            _MCCACHE[key] = np.sort(np.concatenate(sims))
        sims = _MCCACHE[key]
        p = float(np.mean(sims >= jb)); cv = float(np.quantile(sims, 1 - alpha))
        p = min(max(p, 0.001), 0.5) if p < 0.001 or p > 0.5 else p
    outs = [float(p <= alpha), p, jb, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lillietest')
def _b_lillietest(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    X = np.sort(_nonan(_col(x))); n = X.size
    st = _sp_stats()
    def ks(S):
        S = np.sort(S, axis=-1)
        m = S.mean(axis=-1, keepdims=True); s = S.std(axis=-1, ddof=1, keepdims=True)
        F = st.norm.cdf((S - m) / s)
        i = np.arange(1, n + 1)
        return np.maximum(np.max(i / n - F, axis=-1), np.max(F - (i - 1) / n, axis=-1))
    kstat = float(ks(X))
    key = ('lillie', n)
    if key not in _MCCACHE:
        rs = _mc_rs()
        _MCCACHE[key] = np.sort(ks(rs.standard_normal((10000, n))))
    sims = _MCCACHE[key]
    p = float(np.mean(sims >= kstat))
    p = min(max(p, 0.001), 0.5)
    cv = float(np.quantile(sims, 1 - alpha))
    outs = [float(kstat > cv), p, kstat, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('chi2gof')
def _b_chi2gof(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    alpha = float(_f(o.get('alpha', 0.05)))
    nb = int(_f(o.get('nbins', 10)))
    X = _nonan(_col(x)); n = X.size
    st = _sp_stats()
    mu, sd = X.mean(), X.std(ddof=1)
    cdf = o.get('cdf')
    if cdf is not None and type(cdf) is MStruct and 'dist' in (cdf.h or {}):
        F = cdf.h['frozen'].cdf; npar = 0
    else:
        F = lambda v: st.norm.cdf(v, mu, sd); npar = 2
    edges = np.linspace(X.min(), X.max(), nb + 1)
    O = np.histogram(X, bins=edges)[0].astype(float)
    P = np.diff(np.concatenate([[0.0], F(edges[1:-1]), [1.0]]))
    E = n * P
    O, E, edges = list(O), list(E), list(edges)
    # pool bins with expected counts below 5, from the tails inward
    while len(E) > 1 and E[0] < 5:
        E[1] += E[0]; O[1] += O[0]; del E[0], O[0], edges[1]
    while len(E) > 1 and E[-1] < 5:
        E[-2] += E[-1]; O[-2] += O[-1]; del E[-1], O[-1], edges[-2]
    O, E = np.array(O), np.array(E)
    chi = float(np.sum((O - E) ** 2 / E))
    df = len(E) - 1 - npar
    p = float(st.chi2.sf(chi, df)) if df > 0 else np.nan
    stats = MStruct({'chi2stat': chi, 'df': float(df), 'edges': _r(np.array(edges).reshape(1, -1)), 'O': _r(O.reshape(1, -1)), 'E': _r(E.reshape(1, -1))})
    outs = [float(p <= alpha) if df > 0 else np.nan, p, stats]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

_SPX = {}
def _spearman_exact(rho, n):
    if n not in _SPX:
        import itertools
        perms = np.array(list(itertools.permutations(range(n))), dtype=float)
        d2 = np.sum((perms - np.arange(n)) ** 2, axis=1)
        _SPX[n] = 1 - 6 * d2 / (n * (n * n - 1))
    d = _SPX[n]
    tol = 1e-10
    return float(min(1.0, 2 * min(np.mean(d >= rho - tol), np.mean(d <= rho + tol))))

_corr0 = _BI.get('corr')
@bi('corr')
def _b_corr_p(x, *a, nargout=1):
    pos, o = _ht_opts(list(a))
    typ = _s(o.get('type', 'Pearson')).lower()
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 1 or X.shape[0] == 1:
        X = X.reshape(-1, 1)
    Y = None
    if pos:
        Y = np.asarray(_n(pos[0]), dtype=float)
        if Y.ndim == 1 or Y.shape[0] == 1:
            Y = Y.reshape(-1, 1)
    st = _sp_stats()
    A = X if Y is None else X
    B = X if Y is None else Y
    n = A.shape[0]
    R = np.zeros((A.shape[1], B.shape[1])); Pm = np.zeros_like(R)
    for i in range(A.shape[1]):
        for j in range(B.shape[1]):
            a_, b_ = A[:, i], B[:, j]
            if typ == 'spearman':
                r = st.spearmanr(a_, b_); R[i, j], Pm[i, j] = r.correlation if hasattr(r, 'correlation') else r[0], r.pvalue
                if n <= 9 and np.unique(a_).size == n and np.unique(b_).size == n:
                    Pm[i, j] = _spearman_exact(R[i, j], n)
            elif typ == 'kendall':
                r = st.kendalltau(a_, b_); R[i, j], Pm[i, j] = r.correlation if hasattr(r, 'correlation') else r[0], r.pvalue
            else:
                rr = np.corrcoef(a_, b_)[0, 1]
                R[i, j] = rr
                t = rr * math.sqrt((n - 2) / max(1e-300, 1 - rr * rr)) if abs(rr) < 1 else np.inf
                Pm[i, j] = 0.0 if not np.isfinite(t) else 2 * st.t.sf(abs(t), n - 2)
    if Y is None:
        np.fill_diagonal(Pm, 1.0)
    return (_r(R), _r(Pm)) if nargout >= 2 else _r(R)

# ---- nonlinear regression
def _nl_fit(X, y, modelfun, beta0, opts=None):
    from scipy.optimize import least_squares
    yv = _col(y)
    b0 = _col(beta0)
    shp = _shape(beta0)
    def resid(b):
        yhat = _col(_callf(modelfun, _shape_like(b, shp), X))
        return yv - yhat
    ok = ~np.isnan(yv)
    r = least_squares(lambda b: resid(b)[ok], b0, method='lm', xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=2000 * (b0.size + 1))
    b = r.x
    res = resid(b)
    J = -r.jac
    n, p = int(ok.sum()), b.size
    sse = float(np.sum(res[ok] ** 2))
    mse = sse / max(n - p, 1)
    try:
        covb = np.linalg.inv(J.T @ J) * mse
    except np.linalg.LinAlgError:
        covb = np.linalg.pinv(J.T @ J) * mse
    return b, shp, res, J, covb, mse, n, p

@bi('nlinfit')
def _b_nlinfit(X, y, modelfun, beta0, *a, nargout=1):
    b, shp, res, J, covb, mse, n, p = _nl_fit(X, y, modelfun, beta0)
    outs = [_shape_like(b, shp), _r(res.reshape(-1, 1)), _r(J), _r(covb), float(mse), MStruct({})]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('nlparci')
def _b_nlparci(beta, resid, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    alpha = float(_f(o.get('alpha', 0.05)))
    b = _col(beta)
    r = _nonan(_col(resid))
    n, p = r.size, b.size
    if 'covar' in o:
        se = np.sqrt(np.diag(np.asarray(_n(o['covar']), dtype=float)))
    elif 'jacobian' in o:
        J = np.asarray(_n(o['jacobian']), dtype=float)
        se = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)) * (r @ r) / (n - p))
    else:
        raise MError("nlparci needs 'covar' or 'jacobian'.")
    t = _sp_stats().t.ppf(1 - alpha / 2, n - p)
    return _r(np.column_stack([b - t * se, b + t * se]))

@bi('fitnlm')
def _b_fitnlm(X, y, modelfun, beta0, *a, nargout=1):
    b, shp, res, J, covb, mse, n, p = _nl_fit(X, y, modelfun, beta0)
    st = _sp_stats()
    se = np.sqrt(np.diag(covb))
    tst = b / se
    pv = 2 * st.t.sf(np.abs(tst), n - p)
    names = ['b%d' % (i + 1) for i in range(p)]
    yv = _col(y)[~np.isnan(_col(y))]
    sst = float(np.sum((yv - yv.mean()) ** 2))
    sse = mse * (n - p)
    r2 = 1 - sse / sst
    src = getattr(modelfun, 'src', '') or ''
    S = MStruct({'Coefficients': MStruct({'Estimate': _r(b.reshape(-1, 1)), 'SE': _r(se.reshape(-1, 1)), 'tStat': _r(tst.reshape(-1, 1)), 'pValue': _r(pv.reshape(-1, 1))}),
                 'MSE': mse, 'RMSE': math.sqrt(mse), 'Rsquared': MStruct({'Ordinary': r2, 'Adjusted': 1 - (1 - r2) * (n - 1) / (n - p)}),
                 'Residuals': MStruct({'Raw': _r(res.reshape(-1, 1))}), 'CoefficientCovariance': _r(covb), 'NumObservations': float(n), 'DFE': float(n - p)},
                {'model': 'lm', 'title': 'Nonlinear regression model:', 'formula': 'y ~ %s' % src, 'names': names, 'est': b, 'se': se, 't': tst, 'p': pv,
                 'n': n, 'dfe': n - p, 'rmse': math.sqrt(mse), 'r2': r2, 'r2a': 1 - (1 - r2) * (n - 1) / (n - p), 'F': np.nan, 'Fp': np.nan, 'const': True,
                 'b': b, 'nonlinear': True, 'fun': modelfun, 'shape': shp})
    return _tb_coef_table(S)

_predict_nl0 = _BI['predict']
@bi('predict')
def _b_predict_nl(mdl, Xn, *a, nargout=1):
    if type(mdl) is MStruct and type(mdl.h) is dict and mdl.h.get('nonlinear'):
        return _r(_col(_callf(mdl.h['fun'], _shape_like(mdl.h['b'], mdl.h['shape']), Xn)).reshape(-1, 1))
    return _predict_nl0(mdl, Xn, *a, nargout=nargout)

# ---- bootstrap and jackknife
def _boot_data(args):
    data = [a for a in args]
    n = _shape(data[0])[0] if _shape(data[0])[0] > 1 else _shape(data[0])[1]
    return data, n

def _take_rows(d, idx):
    A = np.asarray(_n(d))
    if A.ndim == 2 and A.shape[0] == 1 and A.shape[1] > 1:
        return _r(A[:, idx])
    return _r(A[idx])

@bi('bootstrp')
def _b_bootstrp(nboot, bootfun, *data, nargout=1):
    B = int(_f(nboot))
    data, n = _boot_data(list(data))
    out = []
    idxs = []
    for b in range(B):
        idx = _R.rs.randint(0, n, n)
        idxs.append(idx)
        v = _callf(bootfun, *[_take_rows(d, idx) for d in data])
        out.append(np.asarray(_n(v), dtype=float).ravel(order='F'))
    M = np.vstack(out)
    if nargout >= 2:
        return _r(M), _r(np.column_stack(idxs) + 1.0)
    return _r(M)

@bi('jackknife')
def _b_jackknife(fun, *data, nargout=1):
    data, n = _boot_data(list(data))
    out = []
    for i in range(n):
        idx = np.array([j for j in range(n) if j != i])
        out.append(np.asarray(_n(_callf(fun, *[_take_rows(d, idx) for d in data])), dtype=float).ravel(order='F'))
    return _r(np.vstack(out))

@bi('bootci')
def _b_bootci(nboot, bootfun_data, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    alpha = float(_f(o.get('alpha', 0.05)))
    typ = _s(o.get('type', 'bca')).lower()
    if type(bootfun_data) is MCell:
        items = list(bootfun_data.a.ravel(order='F'))
        fun, data = items[0], items[1:]
    else:
        fun = bootfun_data
        k = 0
        while k < len(a) and type(a[k]) is not str:
            k += 1
        data = list(a[:k])
        o = {_s(a[i]).lower(): a[i + 1] for i in range(k, len(a) - 1, 2) if type(a[i]) is str}
        alpha = float(_f(o.get('alpha', 0.05)))
        typ = _s(o.get('type', 'bca')).lower()
    if typ not in ('per', 'percentile', 'norm', 'normal', 'bca'):
        raise MError("bootci: type '%s' is not supported in this simulator (use 'bca', 'percentile' or 'normal')." % typ)
    B = int(_f(nboot))
    stat0 = np.asarray(_n(_callf(fun, *data)), dtype=float).ravel(order='F')
    boots = np.asarray(_n(_b_bootstrp(B, fun, *data)), dtype=float)
    st = _sp_stats()
    if typ in ('per', 'percentile'):
        lo = np.quantile(boots, alpha / 2, axis=0); hi = np.quantile(boots, 1 - alpha / 2, axis=0)
    elif typ in ('norm', 'normal'):
        se = boots.std(axis=0, ddof=1); bias = boots.mean(axis=0) - stat0
        z = st.norm.ppf(1 - alpha / 2)
        lo, hi = stat0 - bias - z * se, stat0 - bias + z * se
    else:
        z0 = st.norm.ppf(np.clip((boots < stat0).mean(axis=0) + 0.5 * (boots == stat0).mean(axis=0), 1e-10, 1 - 1e-10))
        jk = np.asarray(_n(_b_jackknife(fun, *data)), dtype=float)
        d = jk.mean(axis=0) - jk
        acc = np.sum(d ** 3, axis=0) / (6 * np.sum(d ** 2, axis=0) ** 1.5 + 1e-300)
        zl, zh = st.norm.ppf(alpha / 2), st.norm.ppf(1 - alpha / 2)
        pl = st.norm.cdf(z0 + (z0 + zl) / (1 - acc * (z0 + zl)))
        ph = st.norm.cdf(z0 + (z0 + zh) / (1 - acc * (z0 + zh)))
        lo = np.array([np.quantile(boots[:, k], pl[k]) for k in range(boots.shape[1])])
        hi = np.array([np.quantile(boots[:, k], ph[k]) for k in range(boots.shape[1])])
    ci = _r(np.vstack([lo, hi]))
    return (ci, _r(boots)) if nargout >= 2 else ci

# ---- statistical plots
@bi('qqplot')
def _b_qqplot(x, y=None, nargout=1):
    st = _sp_stats()
    X = np.sort(_nonan(_col(x)))
    n = X.size
    if y is None:
        q = st.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
        xs, ys = q, X
        xl, yl = 'Standard Normal Quantiles', 'Quantiles of Input Sample'
    else:
        Y = np.sort(_nonan(_col(y)))
        m = min(n, Y.size)
        xs = np.quantile(X, (np.arange(1, m + 1) - 0.5) / m); ys = np.quantile(Y, (np.arange(1, m + 1) - 0.5) / m)
        xl, yl = 'X Quantiles', 'Y Quantiles'
    _BI['plot'](_r(xs.reshape(1, -1)), _r(ys.reshape(1, -1)), '+', 'Color', np.array([[0, 0, 1.0]]), nargout=0)
    _BI['hold']('on', nargout=0)
    q1x, q3x = np.quantile(xs, [0.25, 0.75]); q1y, q3y = np.quantile(ys, [0.25, 0.75])
    slope = (q3y - q1y) / (q3x - q1x) if q3x != q1x else 0
    ends = np.array([xs.min(), xs.max()])
    _BI['plot'](_r(ends.reshape(1, -1)), _r((q1y + slope * (ends - q1x)).reshape(1, -1)), '-.r', nargout=0)
    _BI['hold']('off', nargout=0)
    _BI['xlabel'](xl, nargout=0); _BI['ylabel'](yl, nargout=0)
    _BI['title']('QQ Plot of Sample Data versus %s' % ('Standard Normal' if y is None else 'Distribution'), nargout=0)
    return None
_BI['normplot'] = lambda x, nargout=1: (_b_qqplot(x), _BI['title']('Normal Probability Plot', nargout=0))[0]

@bi('histfit')
def _b_histfit(x, nbins=None, dist='normal', nargout=1):
    X = _nonan(_col(x)); n = X.size
    nb = int(_f(nbins)) if nbins is not None and not (type(nbins) is np.ndarray and nbins.size == 0) else int(math.ceil(math.sqrt(n)))
    counts, edges = np.histogram(X, bins=nb)
    centers = (edges[:-1] + edges[1:]) / 2
    _BI['bar'](_r(centers.reshape(1, -1)), _r(counts.reshape(1, -1).astype(float)), 1.0, nargout=0)
    _BI['hold']('on', nargout=0)
    st = _sp_stats()
    xs = np.linspace(edges[0] - 0.5 * (edges[1] - edges[0]), edges[-1] + 0.5 * (edges[1] - edges[0]), 200)
    kind = _s(dist).lower()
    if kind in ('normal', 'norm'):
        pdf = st.norm.pdf(xs, X.mean(), X.std(ddof=1))
    else:
        pd_ = _BI['fitdist'](_r(X.reshape(-1, 1)), dist)
        pdf = pd_.h['frozen'].pdf(xs)
    _BI['plot'](_r(xs.reshape(1, -1)), _r((pdf * n * (edges[1] - edges[0])).reshape(1, -1)), '-r', 'LineWidth', 2.0, nargout=0)
    _BI['hold']('off', nargout=0)
    return None

@bi('boxplot')
def _b_boxplot(x, g=None, *a, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    if g is not None and not (type(g) is str):
        groups, names = _groups(x, g)
    else:
        if X.ndim == 1 or X.shape[0] == 1:
            X = X.reshape(-1, 1)
        groups = [_nonan(X[:, j]) for j in range(X.shape[1])]
        names = [str(j + 1) for j in range(X.shape[1])]
    _BI['hold']('on', nargout=0)
    blue = np.array([[0, 0, 1.0]]); red = np.array([[1.0, 0, 0]]); blk = np.array([[0, 0, 0.0]])
    for k, gv in enumerate(groups):
        if gv.size == 0:
            continue
        c = k + 1.0
        q1, med, q3 = np.quantile(gv, [0.25, 0.5, 0.75])
        iqr = q3 - q1
        lo_w = gv[gv >= q1 - 1.5 * iqr].min(); hi_w = gv[gv <= q3 + 1.5 * iqr].max()
        w = 0.25
        P = lambda xs, ys, *o: _BI['plot'](_r(np.array([xs], dtype=float)), _r(np.array([ys], dtype=float)), *o, nargout=0)
        P([c - w, c + w, c + w, c - w, c - w], [q1, q1, q3, q3, q1], '-', 'Color', blue)
        P([c - w, c + w], [med, med], '-', 'Color', red)
        P([c, c], [q3, hi_w], '--', 'Color', blk); P([c, c], [lo_w, q1], '--', 'Color', blk)
        P([c - w / 2, c + w / 2], [hi_w, hi_w], '-', 'Color', blk); P([c - w / 2, c + w / 2], [lo_w, lo_w], '-', 'Color', blk)
        out = gv[(gv < lo_w) | (gv > hi_w)]
        if out.size:
            P([c] * out.size, list(out), '+', 'Color', red)
    _BI['hold']('off', nargout=0)
    _BI['xlim'](np.array([[0.5, len(groups) + 0.5]]), nargout=0)
    _BI['xticks'](_r(np.arange(1, len(groups) + 1, dtype=float).reshape(1, -1)), nargout=0)
    _BI['xticklabels'](MCell(np.array([names], dtype=object)), nargout=0)
    return None

@bi('crosstab')
def _b_crosstab(x1, x2, nargout=1):
    def labels(v):
        if type(v) is MCell:
            return [str(t) for t in v.a.ravel(order='F')]
        return [_g(float(t), 10) for t in _col(v)]
    a, b = labels(x1), labels(x2)
    ua = sorted(set(a), key=lambda s: (float(s) if re.match(r'^-?[\d.]+$', s) else s) if True else s) if all(re.match(r'^-?[\d.e+-]+$', s) for s in a) else sorted(set(a))
    ub = sorted(set(b), key=lambda s: float(s)) if all(re.match(r'^-?[\d.e+-]+$', s) for s in b) else sorted(set(b))
    T = np.zeros((len(ua), len(ub)))
    for s, t in zip(a, b):
        T[ua.index(s), ub.index(t)] += 1
    E = np.outer(T.sum(axis=1), T.sum(axis=0)) / T.sum()
    chi = float(np.sum((T - E) ** 2 / np.where(E > 0, E, 1)))
    df = (len(ua) - 1) * (len(ub) - 1)
    p = float(_sp_stats().chi2.sf(chi, df)) if df > 0 else np.nan
    lab = np.empty((max(len(ua), len(ub)), 2), dtype=object)
    for i in range(lab.shape[0]):
        lab[i, 0] = ua[i] if i < len(ua) else np.zeros((0, 0))
        lab[i, 1] = ub[i] if i < len(ub) else np.zeros((0, 0))
    outs = [_r(T), chi, p, MCell(lab)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('grpstats')
def _b_grpstats(x, group, whichstats=None, nargout=1):
    X = np.asarray(_n(x), dtype=float)
    if X.ndim == 2 and min(X.shape) > 1:
        cols = [_b_grpstats(_r(X[:, j].reshape(-1, 1)), group, whichstats, nargout=max(nargout, 1)) for j in range(X.shape[1])]
        if nargout <= 1:
            return _r(np.hstack([np.asarray(_n(c)) for c in cols]))
        cols = [c if type(c) is tuple else (c,) for c in cols]
        return tuple(_r(np.hstack([np.asarray(_n(c[k])) for c in cols])) if type(cols[0][k]) is not MCell else cols[0][k] for k in range(len(cols[0])))
    groups, names = _groups(x, group)
    stats = ['mean'] if whichstats is None else ([_s(whichstats)] if type(whichstats) is str else [_s(s) for s in whichstats.a.ravel(order='F')])
    fns = {'mean': np.mean, 'std': lambda v: v.std(ddof=1), 'var': lambda v: v.var(ddof=1), 'median': np.median, 'min': np.min, 'max': np.max,
           'numel': lambda v: float(v.size), 'sem': lambda v: v.std(ddof=1) / math.sqrt(v.size), 'range': lambda v: v.max() - v.min()}
    outs = []
    for s in stats:
        if s == 'gname':
            outs.append(MCell(np.array(names, dtype=object).reshape(-1, 1)))
        else:
            if s not in fns:
                raise MError("grpstats: statistic '%s' is not supported in this simulator." % s)
            outs.append(_r(np.array([fns[s](gv) for gv in groups]).reshape(-1, 1)))
    return tuple(outs[:max(nargout, 1)]) if nargout > 1 else outs[0]

# ---- unit-root tests (Dickey-Fuller distribution by Monte Carlo with a fixed seed)
def _df_regress(y, model, lags):
    dy = np.diff(y)
    T = y.size
    rows = []
    start = lags + 1
    Y = y[start:]
    cols = [y[start - 1:T - 1]]
    for i in range(1, lags + 1):
        cols.append(dy[start - 1 - i:T - 1 - i])
    if model in ('ard', 'ts'):
        cols.append(np.ones(Y.size))
    if model == 'ts':
        cols.append(np.arange(start + 1, T + 1, dtype=float))
    X = np.column_stack(cols)
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    e = Y - X @ b
    s2 = e @ e / (Y.size - X.shape[1])
    cov = s2 * np.linalg.inv(X.T @ X)
    return b, cov, e, X, Y

def _df_mc(model, T, kind='t1'):
    key = ('df', model, T, kind)
    if key in _MCCACHE:
        return _MCCACHE[key]
    rs = _mc_rs()
    R = 20000
    out = []
    chunk = max(1, 4_000_000 // (T + 1))
    done = 0
    while done < R:
        k = min(chunk, R - done)
        y = np.cumsum(rs.standard_normal((k, T + 1)), axis=1)
        Yl, Yc = y[:, :-1], y[:, 1:]
        n = T
        if model == 'ar':
            Xs = [Yl]
        elif model == 'ard':
            Xs = [Yl, np.ones_like(Yl)]
        else:
            Xs = [Yl, np.ones_like(Yl), np.broadcast_to(np.arange(1, n + 1, dtype=float), Yl.shape)]
        X = np.stack(Xs, axis=2)                      # k x n x p
        XtX = np.einsum('kni,knj->kij', X, X)
        Xty = np.einsum('kni,kn->ki', X, Yc)
        b = np.linalg.solve(XtX, Xty[..., None])[..., 0]
        e = Yc - np.einsum('kni,ki->kn', X, b)
        s2 = np.sum(e * e, axis=1) / (n - X.shape[2])
        inv = np.linalg.inv(XtX)
        se = np.sqrt(s2 * inv[:, 0, 0])
        stat = (b[:, 0] - 1) / se if kind == 't1' else n * (b[:, 0] - 1)
        out.append(stat); done += k
    sims = np.sort(np.concatenate(out))
    _MCCACHE[key] = sims
    return sims

def _ur_common(y, a, name):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    model = _s(o.get('model', 'AR')).lower()
    lags = int(_f(o.get('lags', 0)))
    alpha = float(_f(o.get('alpha', 0.05)))
    test = _s(o.get('test', 't1')).lower()
    if model not in ('ar', 'ard', 'ts'):
        raise MError("%s: model must be 'AR', 'ARD' or 'TS'." % name)
    yv = _nonan(_col(y))
    return yv, model, lags, alpha, test

def _ur_pval(stat, model, T, test, alpha):
    sims = _df_mc(model, T, test)
    p = float(np.searchsorted(sims, stat, side='right') / sims.size)
    if p < 0.001:
        _warn('Test statistic #1 below tabulated critical values: maximum p-value = 0.001 reported.'); p = 0.001
    if p > 0.999:
        _warn('Test statistic #1 above tabulated critical values: minimum p-value = 0.999 reported.'); p = 0.999
    cv = float(np.quantile(sims, alpha))
    return p, cv

@bi('adftest')
def _b_adftest(y, *a, nargout=1):
    yv, model, lags, alpha, test = _ur_common(y, a, 'adftest')
    b, cov, e, X, Y = _df_regress(yv, model, lags)
    T = Y.size
    if test == 't1':
        stat = (b[0] - 1) / math.sqrt(cov[0, 0])
    elif test == 't2':
        stat = T * (b[0] - 1) / (1 - np.sum(b[1:1 + lags]))
    else:
        raise MError("adftest: test '%s' is not supported in this simulator (use 't1' or 't2')." % test)
    p, cv = _ur_pval(stat, model, T, test, alpha)
    reg = MStruct({'num': float(T), 'coeff': _r(b.reshape(-1, 1)), 'se': _r(np.sqrt(np.diag(cov)).reshape(-1, 1)), 'res': _r(e.reshape(-1, 1))})
    outs = [float(stat < cv), p, float(stat), cv, reg]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('pptest')
def _b_pptest(y, *a, nargout=1):
    yv, model, lags, alpha, test = _ur_common(y, a, 'pptest')
    b, cov, e, X, Y = _df_regress(yv, model, 0)
    T = Y.size
    s2 = e @ e / (T - X.shape[1])
    g0 = e @ e / T
    lam2 = g0
    for j in range(1, lags + 1):
        gj = e[j:] @ e[:-j] / T
        lam2 += 2 * (1 - j / (lags + 1)) * gj
    se = math.sqrt(cov[0, 0])
    tstat = (b[0] - 1) / se
    if test == 't1':
        stat = math.sqrt(g0 / lam2) * tstat - 0.5 * (lam2 - g0) / math.sqrt(lam2) * (T * se / math.sqrt(s2))
    else:
        stat = T * (b[0] - 1) - 0.5 * (T * se) ** 2 / s2 * (lam2 - g0)
    p, cv = _ur_pval(stat, model, T, test, alpha)
    outs = [float(stat < cv), p, float(stat), cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kpsstest')
def _b_kpsstest(y, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    trend = _t(o.get('trend', True))
    lags = int(_f(o.get('lags', 0)))
    alpha = float(_f(o.get('alpha', 0.05)))
    yv = _nonan(_col(y)); T = yv.size
    X = np.column_stack([np.ones(T), np.arange(1, T + 1, dtype=float)]) if trend else np.ones((T, 1))
    b, *_ = np.linalg.lstsq(X, yv, rcond=None)
    e = yv - X @ b
    S = np.cumsum(e)
    lam2 = e @ e / T
    for j in range(1, lags + 1):
        lam2 += 2 * (1 - j / (lags + 1)) * (e[j:] @ e[:-j]) / T
    stat = float(np.sum(S ** 2) / (T * T * lam2))
    alphas = np.array([0.01, 0.025, 0.05, 0.10])
    cvs = np.array([0.216, 0.176, 0.146, 0.119]) if trend else np.array([0.739, 0.574, 0.463, 0.347])
    if stat >= cvs[0]:
        p = 0.01; _warn('Test statistic #1 above tabulated critical values: minimum p-value = 0.01 reported.')
    elif stat <= cvs[-1]:
        p = 0.1; _warn('Test statistic #1 below tabulated critical values: maximum p-value = 0.1 reported.')
    else:
        p = float(np.interp(stat, cvs[::-1], alphas[::-1]))
    cv = float(np.interp(alpha, alphas, cvs))
    outs = [float(stat > cv), p, stat, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('lbqtest')
def _b_lbqtest(res, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    e = _nonan(_col(res)); T = e.size
    L = int(_f(o.get('lags', min(20, T - 1))))
    dof = float(_f(o.get('dof', L)))
    alpha = float(_f(o.get('alpha', 0.05)))
    ec = e - e.mean()
    c0 = ec @ ec / T
    rho = np.array([(ec[k:] @ ec[:-k]) / T / c0 for k in range(1, L + 1)])
    Q = float(T * (T + 2) * np.sum(rho ** 2 / (T - np.arange(1, L + 1))))
    st = _sp_stats()
    p = float(st.chi2.sf(Q, dof)); cv = float(st.chi2.ppf(1 - alpha, dof))
    outs = [float(Q > cv), p, Q, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('archtest')
def _b_archtest(res, *a, nargout=1):
    o = {_s(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2) if type(a[i]) is str}
    e2 = _nonan(_col(res)) ** 2
    L = int(_f(o.get('lags', 1)))
    alpha = float(_f(o.get('alpha', 0.05)))
    Y = e2[L:]
    X = np.column_stack([np.ones(Y.size)] + [e2[L - k:e2.size - k] for k in range(1, L + 1)])
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    r = Y - X @ b
    R2 = 1 - (r @ r) / np.sum((Y - Y.mean()) ** 2)
    stat = float(Y.size * R2)
    st = _sp_stats()
    p = float(st.chi2.sf(stat, L)); cv = float(st.chi2.ppf(1 - alpha, L))
    outs = [float(stat > cv), p, stat, cv]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---- GARCH(P,Q)
@bi('garch')
def _b_garch(*a, nargout=1):
    if len(a) >= 2 and type(a[0]) is not str:
        P, Q = int(_f(a[0])), int(_f(a[1])); rest = a[2:]
    else:
        P, Q, rest = 0, 0, a
    o = {_s(rest[i]).lower(): rest[i + 1] for i in range(0, len(rest) - 1, 2) if type(rest[i]) is str}
    if 'garchlags' in o: P = int(max(_flat(o['garchlags'])))
    if 'archlags' in o: Q = int(max(_flat(o['archlags'])))
    def cellvals(v):
        if type(v) is MCell:
            return [float(_f(t)) for t in v.a.ravel(order='F')]
        return [float(t) for t in np.asarray(_n(v), dtype=float).ravel(order='F')]
    gv = cellvals(o['garch']) if 'garch' in o else None
    av = cellvals(o['arch']) if 'arch' in o else None
    if gv is not None and 'garchlags' not in o: P = len(gv)
    if av is not None and 'archlags' not in o: Q = len(av)
    offset = o.get('offset', 0.0)
    est_offset = type(offset) is not str and np.isnan(float(_f(offset)))
    def nanc(n):
        c = np.empty((1, n), dtype=object)
        for i in range(n):
            c[0, i] = np.nan
        return MCell(c)
    f = {'Description': 'GARCH(%d,%d) Conditional Variance Model%s (Gaussian Distribution)' % (P, Q, ' with Offset' if est_offset else ''),
         'Distribution': MStruct({'Name': 'Gaussian'}), 'P': float(P), 'Q': float(Q), 'Constant': np.nan, 'GARCH': nanc(P), 'ARCH': nanc(Q),
         'Offset': np.nan if est_offset else float(_f(offset))}
    def cellrow(vals):
        c = np.empty((1, len(vals)), dtype=object)
        for i, x in enumerate(vals):
            c[0, i] = float(x)
        return MCell(c)
    if gv is not None: f['GARCH'] = cellrow(gv)
    if av is not None: f['ARCH'] = cellrow(av)
    if 'constant' in o: f['Constant'] = float(_f(o['constant']))
    return MStruct(f, {'model': 'garch', 'P': P, 'Q': Q, 'est_offset': est_offset, 'offset': 0.0 if est_offset else float(_f(offset)), 'est': False})

def _garch_filter(e, k, g, al):
    T = e.size
    P, Q = len(g), len(al)
    v0 = float(np.mean(e * e))
    sig2 = np.zeros(T)
    for t in range(T):
        s = k
        for i in range(P):
            s += g[i] * (sig2[t - i - 1] if t - i - 1 >= 0 else v0)
        for j in range(Q):
            s += al[j] * (e[t - j - 1] ** 2 if t - j - 1 >= 0 else v0)
        sig2[t] = s
    return sig2

def _garch_nll(theta, y, P, Q, est_off, off):
    k = theta[0]; g = theta[1:1 + P]; al = theta[1 + P:1 + P + Q]
    mu = theta[1 + P + Q] if est_off else off
    if k <= 0 or np.any(g < 0) or np.any(al < 0) or np.sum(g) + np.sum(al) >= 1:
        return 1e10
    e = y - mu
    s2 = _garch_filter(e, k, g, al)
    if np.any(s2 <= 0):
        return 1e10
    return 0.5 * np.sum(np.log(2 * np.pi * s2) + e * e / s2)

def _garch_estimate(Mdl, y, *a, nargout=1):
    from scipy.optimize import minimize
    h = Mdl.h
    P, Q = h['P'], h['Q']
    yv = _nonan(_col(y))
    v = float(np.var(yv))
    th0 = np.concatenate([[v * 0.1], np.full(P, 0.8 / max(P, 1)) if P else [], np.full(Q, 0.1 / max(Q, 1)) if Q else [], [np.mean(yv)] if h['est_offset'] else []])
    f = lambda th: _garch_nll(th, yv, P, Q, h['est_offset'], h['offset'])
    cons = [{'type': 'ineq', 'fun': lambda th: 1 - 1e-6 - np.sum(th[1:1 + P + Q])}]
    bnds = [(1e-12, None)] + [(0, 1)] * (P + Q) + ([(None, None)] if h['est_offset'] else [])
    r = minimize(f, th0, method='SLSQP', bounds=bnds, constraints=cons, options={'maxiter': 2000, 'ftol': 1e-12})
    r2 = minimize(f, r.x, method='Nelder-Mead', options={'maxiter': 20000, 'xatol': 1e-12, 'fatol': 1e-12})
    th = r2.x if r2.fun < r.fun else r.x
    k_ = len(th)
    Hm = np.zeros((k_, k_))
    hs = np.maximum(np.abs(th), 1e-4) * 1e-4
    f0 = f(th)
    for i in range(k_):
        for j in range(i, k_):
            ei = np.zeros(k_); ej = np.zeros(k_); ei[i] = hs[i]; ej[j] = hs[j]
            Hm[i, j] = Hm[j, i] = (f(th + ei + ej) - f(th + ei - ej) - f(th - ei + ej) + f(th - ei - ej)) / (4 * hs[i] * hs[j])
    try:
        se = np.sqrt(np.clip(np.diag(np.linalg.inv(Hm)), 0, None))
    except np.linalg.LinAlgError:
        se = np.full(k_, np.nan)
    def cellrow(vals):
        c = np.empty((1, len(vals)), dtype=object)
        for i, x in enumerate(vals):
            c[0, i] = float(x)
        return MCell(c)
    fo = dict(Mdl.f)
    fo['Constant'] = float(th[0]); fo['GARCH'] = cellrow(th[1:1 + P]); fo['ARCH'] = cellrow(th[1 + P:1 + P + Q])
    if h['est_offset']:
        fo['Offset'] = float(th[-1])
    names = ['Constant'] + ['GARCH{%d}' % (i + 1) for i in range(P)] + ['ARCH{%d}' % (j + 1) for j in range(Q)] + (['Offset'] if h['est_offset'] else [])
    hh = dict(h)
    hh.update({'est': True, 'theta': th, 'se': se, 'names': names, 'logL': -float(f0), 'y': yv, 'n': yv.size,
               'k': float(th[0]), 'g': th[1:1 + P], 'al': th[1 + P:1 + P + Q], 'mu': float(th[-1]) if h['est_offset'] else h['offset']})
    E = MStruct(fo, hh)
    outs = [E, _r(np.diag(se ** 2)), -float(f0)]
    return tuple(outs[:nargout]) if nargout > 1 else E

def _garch_summarize(M, nargout=1):
    h = M.h
    tst = h['theta'] / h['se']
    pv = 2 * _sp_stats().norm.sf(np.abs(tst))
    k = len(h['theta'])
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['n'], '    Number of Estimated Parameters: %d' % k,
             '    LogLikelihood: %.6g' % h['logL'], '    AIC: %.6g' % (2 * k - 2 * h['logL']), '    BIC: %.6g' % (k * math.log(h['n']) - 2 * h['logL']), '',
             '                 Value      StandardError    TStatistic      PValue  ', '                ________    _____________    __________    __________', '']
    for nm, v, s_, t_, p_ in zip(h['names'], h['theta'], h['se'], tst, pv):
        lines.append('    ' + nm.ljust(10) + '%12.6g %14.6g %13.4g %13.4g' % (v, s_, t_, p_))
    _out('\n'.join(lines) + '\n\n')

def _garch_infer(M, y, *a, nargout=1):
    k, g, al, mu = _gp(M)
    yv = _col(y)
    s2 = _garch_filter(yv - mu, k, g, al)
    nll = 0.5 * np.sum(np.log(2 * np.pi * s2) + (yv - mu) ** 2 / s2)
    return (_r(s2.reshape(-1, 1)), -float(nll)) if nargout >= 2 else _r(s2.reshape(-1, 1))

def _garch_forecast(M, H, y=None, *a, nargout=1):
    k, g, al, mu = _gp(M)
    Hn = int(_f(H))
    args = ([y] if y is not None else []) + list(a)
    o = {_s(args[i]).lower(): args[i + 1] for i in range(0, len(args) - 1, 2) if type(args[i]) is str}
    if y is not None and type(y) is not str:
        yv = _col(y)
    elif 'y0' in o:
        yv = _col(o['y0'])
    else:
        yv = None
    if yv is not None:
        e = yv - mu
        s2 = list(_garch_filter(e, k, g, al)); e2 = list(e * e)
    else:
        u = k / max(1e-12, 1 - np.sum(g) - np.sum(al))
        s2 = [u] * max(len(g), 1); e2 = [u] * max(len(al), 1)
    out = []
    for t in range(Hn):
        s = k
        for i, gi in enumerate(g):
            s += gi * s2[-1 - i]
        for j, aj in enumerate(al):
            s += aj * e2[-1 - j]
        out.append(s)
        s2.append(s); e2.append(s)          # E[e^2] = sigma^2 in the future
    return _r(np.array(out).reshape(-1, 1))

def _garch_simulate(M, n, *a, nargout=1):
    kk, gg, aa, mu = _gp(M)
    h = {'k': kk, 'g': gg, 'al': aa, 'mu': mu}
    T = int(_f(n))
    burn = 500
    P, Q = len(h['g']), len(h['al'])
    uncond = h['k'] / max(1e-12, 1 - np.sum(h['g']) - np.sum(h['al']))
    s2 = [uncond] * max(P, 1); e = [0.0] * max(Q, 1)
    V, Y = [], []
    for t in range(T + burn):
        s = h['k'] + sum(h['g'][i] * s2[-1 - i] for i in range(P)) + sum(h['al'][j] * e[-1 - j] ** 2 for j in range(Q))
        et = math.sqrt(s) * _R.rs.standard_normal()
        s2.append(s); e.append(et)
        V.append(s); Y.append(et + h['mu'])
    V, Y = np.array(V[burn:]), np.array(Y[burn:])
    return (_r(V.reshape(-1, 1)), _r(Y.reshape(-1, 1))) if nargout >= 2 else _r(V.reshape(-1, 1))

def _gp(M):
    # current parameters from the visible properties (so Mdl.Constant = ... edits count)
    f = M.f
    def vals(v):
        if type(v) is MCell:
            return np.array([float(_f(t)) for t in v.a.ravel(order='F')])
        return np.asarray(_n(v), dtype=float).ravel(order='F')
    k = float(_f(f['Constant'])); g = vals(f['GARCH']); al = vals(f['ARCH'])
    mu = f.get('Offset', 0.0); mu = float(_f(mu))
    if np.isnan(k) or np.any(np.isnan(g)) or np.any(np.isnan(al)) or np.isnan(mu):
        raise MError('The model has unknown (NaN) parameters: estimate it first or set Constant, GARCH, ARCH and Offset.')
    return k, g, al, mu

def _is_garch(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'garch'

for _gname, _gfn in (('estimate', _garch_estimate), ('summarize', _garch_summarize), ('infer', _garch_infer), ('forecast', _garch_forecast), ('simulate', _garch_simulate)):
    def _mkg(base, fn):
        return lambda *a, nargout=1: fn(*a, nargout=nargout) if (a and _is_garch(a[0])) else base(*a, nargout=nargout)
    _BI[_gname] = _mkg(_BI[_gname], _gfn)

_dispstr_g0 = _dispstr
def _dispstr(name, x):
    if _is_garch(x):
        h = x.h
        if not any(isinstance(v, float) and np.isnan(v) for v in [x.f.get('Constant')]) and not h.get('est'):
            try:
                k, g, al, mu = _gp(x)
                h = dict(h, est=True, k=k, g=g, al=al, mu=mu, P=len(g), Q=len(al))
            except MError:
                pass
        if h.get('est'):
            lines = ['%s = ' % name, '', '  garch with properties:', '', '     Description: "%s"' % x.f['Description'], '               P: %d' % h['P'], '               Q: %d' % h['Q'],
                     '        Constant: %s' % _g(h['k'], 5)] + ['           GARCH{%d}: %s' % (i + 1, _g(v, 5)) for i, v in enumerate(h['g'])] + \
                    ['            ARCH{%d}: %s' % (j + 1, _g(v, 5)) for j, v in enumerate(h['al'])] + ['          Offset: %s' % _g(h['mu'], 5)]
        else:
            lines = ['%s = ' % name, '', '  garch with properties:', '', '     Description: "%s"' % x.f['Description'], '               P: %d' % h['P'], '               Q: %d' % h['Q'],
                     '        Constant: NaN', '           GARCH: {%s}' % ' '.join(['NaN'] * h['P']), '            ARCH: {%s}' % ' '.join(['NaN'] * h['Q']),
                     '          Offset: %s' % ('NaN' if h['est_offset'] else _g(h['offset'], 5))]
        return '\n'.join(lines) + '\n\n'
    return _dispstr_g0(name, x)

_class_g0 = _class
def _class(x):
    if _is_garch(x):
        return 'garch'
    return _class_g0(x)

_init_ns()


# =====================================================================================
# DYNARE-MINI: KALMAN SMOOTHER, calib_smoother, shock_decomposition
# =====================================================================================
def _kalman_smoother(P, Q, S, ys, obs_idx, Y, prefilter=False):
    """Rauch-Tung-Striebel smoother for x_t = P x_{t-1} + Q e_t, z_t = ys_obs + x_t[obs] (no measurement error).
    returns smoothed states (n x T), smoothed shocks (ne x T), smoothed initial state x_0"""
    from scipy.linalg import solve_discrete_lyapunov
    n = P.shape[0]
    QSQ = Q @ S @ Q.T
    V = solve_discrete_lyapunov(P, QSQ)
    V = (V + V.T) / 2
    T = Y.shape[0]
    oi = np.array(obs_idx)
    mu = np.zeros(len(obs_idx)) if prefilter else ys[obs_idx]
    a_pred = np.zeros((T, n)); P_pred = np.zeros((T, n, n))
    a_filt = np.zeros((T, n)); P_filt = np.zeros((T, n, n))
    a = np.zeros(n); Pt = P @ V @ P.T + QSQ                     # x_1 | nothing (x_0 ~ N(0, V))
    for t in range(T):
        a_pred[t], P_pred[t] = a, Pt
        y = Y[t]; ok = ~np.isnan(y)
        if np.any(ok):
            idx = oi[ok]
            v = y[ok] - mu[ok] - a[idx]
            F = Pt[np.ix_(idx, idx)]
            K = np.linalg.lstsq(F, Pt[idx, :], rcond=None)[0].T
            a = a + K @ v
            Pt = Pt - K @ Pt[idx, :]
        a_filt[t], P_filt[t] = a, (Pt + Pt.T) / 2
        a = P @ a
        Pt = P @ Pt @ P.T + QSQ
    xs = np.zeros((T, n))
    xs[-1] = a_filt[-1]
    for t in range(T - 2, -1, -1):
        J = P_filt[t] @ P.T @ np.linalg.pinv(P_pred[t + 1])
        xs[t] = a_filt[t] + J @ (xs[t + 1] - a_pred[t + 1])
    J0 = V @ P.T @ np.linalg.pinv(P_pred[0])
    x0 = J0 @ xs[0]
    Qp = np.linalg.pinv(Q)
    es = np.zeros((T, Q.shape[1]))
    prev = x0
    for t in range(T):
        es[t] = Qp @ (xs[t] - P @ prev)
        prev = xs[t]
    return xs.T, es.T, x0

def _dyn_run_smoother(M, opts, line=None):
    if not M.varobs:
        _dyn_err('the smoother needs a varobs declaration', line)
    if 'datafile' not in opts and getattr(M, 'est_data', None) is None:
        _dyn_err("calib_smoother needs the datafile option, e.g. calib_smoother(datafile='data.csv');", line)
    Y = _dyn_load_data(M, opts) if 'datafile' in opts else M.est_data
    prefilter = int(float(opts.get('prefilter', 0))) == 1
    if prefilter:
        Y = Y - np.nanmean(Y, axis=0)
    if not hasattr(M, 'ys'):
        _dyn_steady(M)
    if getattr(M, 'P', None) is None:
        _dyn_solve(M)
    if M.bk != 'ok':
        _dyn_err('Blanchard-Kahn conditions are not satisfied.', line)
    S = _dyn_sigma(M)
    obs_idx = [M.dyn_endo.index(v) for v in M.varobs]
    xs, es, x0 = _kalman_smoother(M.P, M.Q, S, M.ys, obs_idx, Y, prefilter)
    M.smooth = {'xs': xs, 'es': es, 'x0': x0, 'T': Y.shape[0], 'prefilter': prefilter}
    return M.smooth

def _dyn_store_smooth(M):
    sm = M.smooth
    n = len(M.endo)
    lev = sm['xs'][:n] + (0 if sm['prefilter'] else M.ys[:n].reshape(-1, 1))
    M.smooth_oo = {
        'SmoothedVariables': MStruct({v: _r(lev[i].reshape(-1, 1)) for i, v in enumerate(M.endo)}),
        'SmoothedShocks': MStruct({e: _r(sm['es'][j].reshape(-1, 1)) for j, e in enumerate(M.exo)}),
    }

def _dyn_calib_smoother(M, opts, varlist, line):
    _dyn_run_smoother(M, opts, line)
    _dyn_store_smooth(M)
    _out('\nKalman smoother: %d periods of %s. Results in oo_.SmoothedVariables and oo_.SmoothedShocks.\n\n' % (M.smooth['T'], ', '.join(M.varobs)))

def _dyn_shock_decomposition(M, opts, varlist, line):
    if getattr(M, 'smooth', None) is None:
        if getattr(M, 'est_data', None) is not None or 'datafile' in opts:
            _dyn_run_smoother(M, opts, line)
            _dyn_store_smooth(M)
        else:
            _dyn_err('shock_decomposition needs smoothed shocks: run estimation or calib_smoother first', line)
    sm = M.smooth
    P, Q = M.P, M.Q
    T, n_all, ne = sm['T'], P.shape[0], Q.shape[1]
    contrib = np.zeros((n_all, ne + 2, T))
    for j in range(ne):
        x = np.zeros(n_all)
        for t in range(T):
            x = P @ x + Q[:, j] * sm['es'][j, t]
            contrib[:, j, t] = x
    x = sm['x0'].copy()
    for t in range(T):
        x = P @ x
        contrib[:, ne, t] = x
    contrib[:, ne + 1, :] = sm['xs']
    n = len(M.endo)
    M.shockdec = contrib[:n]
    vl = _dyn_names(varlist) if varlist.strip() else (list(M.varobs) if M.varobs else list(M.endo))
    nograph = 'nograph' in opts or 'nodisplay' in opts
    if not nograph:
        names = list(M.exo) + ['Initial values']
        for v in vl:
            if v not in M.endo:
                _dyn_err("'%s' is not an endogenous variable" % v, line)
            i = M.endo.index(v)
            _BI['figure']('Name', 'Shock decomposition: %s' % v, nargout=0)
            t = np.arange(1, T + 1, dtype=float).reshape(1, -1)
            _BI['bar'](t, _r(contrib[i, :ne + 1, :].T), 'stacked', nargout=0)
            _BI['hold']('on', nargout=0)
            _BI['plot'](t, _r(contrib[i, ne + 1, :].reshape(1, -1)), '-k', 'LineWidth', 1.5, nargout=0)
            _BI['hold']('off', nargout=0)
            _BI['legend'](MCell(np.array([[nm.replace('_', '\\_') for nm in names] + ['Smoothed ' + v.replace('_', '\\_')]], dtype=object)), nargout=0)
            _BI['title'](('Shock decomposition of ' + v).replace('_', '\\_'), nargout=0)
    _out('\nShock decomposition computed for %d periods (oo_.shock_decomposition: endo x (shocks + initial values + smoothed) x time).\n\n' % T)

_dyn_estimation_sd0 = _dyn_estimation
def _dyn_estimation(M, opts, varlist, line):
    _dyn_estimation_sd0(M, opts, varlist, line)
    # smoothed variables at the final parameter values (posterior mean or mode), as with Dynare's smoother option
    try:
        Y = _dyn_load_data(M, opts)
        if int(float(opts.get('prefilter', 0))) == 1:
            pass
        M.est_data = Y
        o2 = dict(opts)
        o2.pop('datafile', None)
        _dyn_steady(M)
        _dyn_solve(M)
        _dyn_run_smoother(M, opts, line)
        _dyn_store_smooth(M)
    except MError:
        pass

_dyn_workspace_sd0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_sd0(M)
    oo = _BASE.get('oo_')
    if oo is None:
        return
    for k, v in (getattr(M, 'smooth_oo', None) or {}).items():
        oo.f[k] = v
    if getattr(M, 'shockdec', None) is not None:
        oo.f['shock_decomposition'] = _r(M.shockdec)

_init_ns()


# =====================================================================================
# DYNARE-MINI: OPTIMAL POLICY (ramsey_model / ramsey_policy, discretionary_policy, osr),
# conditional variance decomposition, forecast
# =====================================================================================
def _dyn_cmd_text(cmd):
    opts, rest = cmd[1], cmd[2]
    if isinstance(opts, str) and opts:
        return ('(' + opts + ')' + rest).strip()
    return (rest or '').strip()

def _dyn_raw_res(M):
    sp = _sy()
    loc = []
    for n, e in M.locals:
        ex = _dyn_expr(e, M)
        ex = ex.subs([(sp.Symbol(a), b) for a, b in reversed(loc)])
        loc.append((n, ex))
    res = []
    for text, line in M.eqs:
        if re.search(r'(?<![<>=~!])=(?!=)', text):
            lhs, rhs = re.split(r'(?<![<>=~!])=(?!=)', text, maxsplit=1)
            ex = _dyn_expr(lhs, M, line) - _dyn_expr(rhs, M, line)
        else:
            ex = _dyn_expr(text, M, line)
        for a, b in reversed(loc):
            ex = ex.subs(sp.Symbol(a), b)
        res.append(ex)
    return res, loc

def _dyn_symoff(sym, names):
    m = re.match(r'^(.*)__([pm])(\d+)$', str(sym))
    if m and m.group(1) in names:
        return m.group(1), int(m.group(3)) * (1 if m.group(2) == 'p' else -1)
    if str(sym) in names:
        return str(sym), 0
    return None, None

def _dyn_shift(expr, s, endo, exo):
    sp = _sy()
    if s == 0:
        return expr
    rep = {}
    for sym in expr.free_symbols:
        b, o = _dyn_symoff(sym, endo)
        if b is not None:
            rep[sym] = sp.Symbol(_dyn_symname(b, o + s))
            continue
        b, o = _dyn_symoff(sym, exo)
        if b is not None:
            rep[sym] = sp.Integer(0) if o + s > 0 else sp.Symbol(_dyn_symname(b, o + s))
    return expr.xreplace(rep)

def _dyn_policy_prepare(M):
    """Rewrite the model for ramsey_model / ramsey_policy (Lagrangian first-order conditions) and allow
    fewer equations than variables for discretionary_policy."""
    kinds = [c[0] for c in M.commands]
    M.planner = None
    for c in M.commands:
        if c[0] == 'planner_objective':
            M.planner = (_dyn_cmd_text(c), c[3])
    if 'discretionary_policy' in kinds:
        if M.planner is None:
            _dyn_err('discretionary_policy needs a planner_objective (a quadratic loss)')
        M.fewer_eqs_ok = True
        return
    if not ('ramsey_model' in kinds or 'ramsey_policy' in kinds):
        if 'osr' in kinds:
            return
        return
    if M.planner is None:
        _dyn_err('ramsey_model / ramsey_policy need a planner_objective')
    sp = _sy()
    ropts = {}
    for c in M.commands:
        if c[0] in ('ramsey_model', 'ramsey_policy'):
            ropts = _dyn_opts(c[1])
            break
    beta_txt = ropts.get('planner_discount', '1')
    res, loc = _dyn_raw_res(M)
    m = len(res)
    n = len(M.endo)
    if m >= n:
        _dyn_err('with ramsey_model the model must have fewer equations than endogenous variables (one less per policy instrument); found %d equations for %d variables' % (m, n))
    if 'instruments' in ropts:
        for v in _dyn_names(ropts['instruments'].strip('()')):
            if v not in M.endo:
                _dyn_err("instrument '%s' is not an endogenous variable" % v)
    U = _dyn_expr(M.planner[0], M, M.planner[1])
    for a, b in reversed(loc):
        U = U.subs(sp.Symbol(a), b)
    beta = _dyn_expr(beta_txt, M)
    mults = ['MULT_%d' % (i + 1) for i in range(m)]
    endo_all = list(M.endo) + mults
    exo = list(M.exo)
    lag_terms = [U] + [sp.Symbol(mults[i]) * res[i] for i in range(m)]
    focs = []
    for v in M.endo:
        tot = sp.Integer(0)
        for g in lag_terms:
            for sym in g.free_symbols:
                b, d = _dyn_symoff(sym, [v])
                if b is None:
                    continue
                dg = sp.diff(g, sym)
                tot += beta ** (-d) * _dyn_shift(dg, -d, endo_all, exo)
        focs.append(tot)
    M.ramsey = {'U': U, 'beta': beta, 'mults': mults, 'norig': n, 'neq': m, 'ss_guess_model': M.ssmodel}
    M.ssmodel = None
    eqs = [(e, ln) for e, ln in M.eqs]
    M.locals = []
    M.eqs = [(str(r) + ' = 0', ln) for r, (_, ln) in zip(res, eqs)] + [(str(f) + ' = 0', None) for f in focs]
    M.endo = list(M.endo) + mults

def _dyn_ramsey_steady(M):
    sp = _sy()
    R = M.ramsey
    n = len(M.dyn_endo)
    idx = {v: i for i, v in enumerate(M.dyn_endo)}
    ys = np.zeros(n)
    pv = dict(zip(M.params, _dyn_params_vector(M)))
    vals = dict(pv)
    for v, ex in M.initval:
        if v in idx:
            vals[v] = _dyn_num(ex, vals, M)
            ys[idx[v]] = vals[v]
    if R['ss_guess_model'] is not None:
        vv = dict(vals)
        for e in M.exo:
            vv[e] = 0.0
        for lhs, ex in R['ss_guess_model']:
            try:
                vv[lhs] = _dyn_num(ex, vv, M)
            except MError:
                pass
            if lhs in idx:
                ys[idx[lhs]] = vv[lhs]
    ys = _dyn_fill_aux(M, ys)
    # multipliers: least squares of the static first-order conditions at the guess
    static = _dyn_static(M)
    pars = {sp.Symbol(k): v for k, v in pv.items()}
    f = sp.lambdify([M.sym_0], [e.xreplace(pars) for e in static], modules='numpy')
    mi = [idx[mm] for mm in R['mults']]
    def r_of(mu):
        y = ys.copy(); y[mi] = mu
        return np.asarray(f(list(y)), dtype=float)
    with np.errstate(all='ignore'):
        r0 = r_of(np.zeros(len(mi)))
        J = np.column_stack([r_of(np.eye(len(mi))[k]) - r0 for k in range(len(mi))])
        if np.all(np.isfinite(J)) and np.all(np.isfinite(r0)):
            mu = np.linalg.lstsq(J, -r0, rcond=None)[0]
            ys[mi] = mu
    return _dyn_steady(M, guess=ys)

def _dyn_planner_value(M):
    sp = _sy()
    R = M.ramsey
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    sub = {}
    for i, v in enumerate(M.dyn_endo):
        for s_ in (M.sym_p[i], M.sym_0[i], M.sym_m[i]):
            sub[s_] = M.ys[i]
    for e in M.sym_e:
        sub[e] = 0.0
    u = float(sp.N(R['U'].xreplace(pv).xreplace(sub)))
    b = float(sp.N(sp.sympify(R['beta']).xreplace(pv)))
    return u / (1 - b) if b < 1 else np.nan

def _dyn_discretion(M, opts, line):
    sp = _sy()
    if not M.linear:
        _dyn_err('discretionary_policy requires a linear model: declare model(linear);', line)
    n = len(M.dyn_endo)
    M.ys = np.zeros(n)
    pv = {sp.Symbol(k): v for k, v in zip(M.params, _dyn_params_vector(M))}
    fp, f0, fm, fe = _dyn_jacobians(M)
    m = fp.shape[0]
    if m >= n:
        _dyn_err('discretionary_policy: the model must have one equation less per policy instrument (found %d equations for %d variables)' % (m, n), line)
    L = _dyn_expr(M.planner[0], M, M.planner[1]).xreplace(pv)
    bad = [s_ for s_ in L.free_symbols if s_ not in M.sym_0]
    if bad:
        _dyn_err('discretionary_policy: the loss may only use current-period variables (found %s)' % ', '.join(str(b) for b in bad), line)
    Hs = sp.hessian(L, M.sym_0)
    W = np.asarray(sp.lambdify([M.sym_0], Hs, modules='numpy')([0.0] * n), dtype=float) / 2
    beta = float(sp.N(_dyn_expr(opts.get('planner_discount', '1'), M).xreplace(pv)))
    H = np.zeros((n, n)); P = np.zeros((n, n))
    maxit = int(float(opts.get('maxit', 3000)))
    tol = float(opts.get('discretionary_tol', 1e-10))
    ok = False
    for it in range(maxit):
        D = fp @ H + f0
        Q = W + beta * P
        K = np.block([[Q, D.T], [D, np.zeros((m, m))]])
        try:
            Ki = np.linalg.solve(K, np.vstack([np.zeros((n, n + fe.shape[1])), np.hstack([-fm, -fe])]))
        except np.linalg.LinAlgError:
            _dyn_err('discretionary_policy: singular system (check the loss weights and the instruments)', line)
        Hn, G = Ki[:n, :n], Ki[:n, n:]
        Pn = Hn.T @ Q @ Hn
        Pn = (Pn + Pn.T) / 2
        dif = np.max(np.abs(Hn - H))
        H, P = Hn, Pn
        if dif < tol:
            ok = True
            break
    if not ok or not np.all(np.isfinite(H)):
        _dyn_err('discretionary_policy: the algorithm did not converge (%d iterations)' % maxit, line)
    H[np.abs(H) < 1e-14] = 0; G[np.abs(G) < 1e-14] = 0
    M.P, M.Q, M.bk = H, G, 'ok'
    M.eig = np.linalg.eigvals(H)
    M.nstate = int(np.sum(np.any(H != 0, axis=0)))
    M.nfwd = int(np.sum(np.any(fp != 0, axis=0)))
    M.nstatic = n - M.nstate
    M.n_unstable = 0
    if np.max(np.abs(M.eig)) >= 1:
        _warn('discretionary_policy: the solution is not stable (largest root %.4g).' % np.max(np.abs(M.eig)))

def _dyn_osr(M, opts, varlist, line):
    from scipy.optimize import minimize
    from scipy.linalg import solve_discrete_lyapunov
    pnames = getattr(M, 'osr_params', None)
    if not pnames:
        _dyn_err('osr needs osr_params (the rule parameters to optimize)', line)
    W = getattr(M, 'osr_weights', None)
    if W is None:
        _dyn_err('osr needs an optim_weights block', line)
    bounds = getattr(M, 'osr_bounds', {})
    pv0 = dict(M.pvals)
    x0 = np.array([M.pvals[p] for p in pnames], dtype=float)
    S = _dyn_sigma(M)
    def loss(x, final=False):
        for p, v in zip(pnames, x):
            M.pvals[p] = float(v)
        try:
            if not M.linear:
                _dyn_steady(M, quiet=True)
            else:
                M.ys = np.zeros(len(M.dyn_endo))
            M.P = None
            with np.errstate(all='ignore'):
                _dyn_solve(M)
            if M.bk != 'ok':
                return 1e10
            V = solve_discrete_lyapunov(M.P, M.Q @ S @ M.Q.T)
        except Exception:
            return 1e10
        val = 0.0
        for (i, j), w in W.items():
            val += w * V[i, j] * (1 if i == j else 2)
        return float(val) if np.isfinite(val) else 1e10
    f0 = loss(x0)
    if f0 >= 1e10:
        _dyn_err('osr: the initial values of the rule parameters do not give a unique stable solution', line)
    scale = f0 if f0 > 0 else 1.0
    raw = loss
    loss = lambda x: raw(x) / scale
    bnds = [bounds.get(p, (None, None)) for p in pnames]
    if any(b != (None, None) for b in bnds):
        r = minimize(loss, x0, method='L-BFGS-B', bounds=bnds, options={'maxiter': 500, 'ftol': 1e-12, 'gtol': 1e-9})
        x = r.x
    else:
        r = minimize(loss, x0, method='Nelder-Mead', options={'xatol': 1e-8, 'fatol': 1e-12, 'maxiter': 4000})
        x = r.x
    fval = raw(x)
    if fval > f0:
        x, fval = x0, f0
    lines = ['', 'OPTIMAL VALUE OF THE PARAMETERS:', '']
    for p, v in zip(pnames, x):
        lines.append('%-12s %12.6f' % (p, v))
    lines += ['', 'Objective function : %.6g' % fval, '']
    _out('\n'.join(lines) + '\n')
    M.osr_result = {'optim_params': MStruct({p: float(v) for p, v in zip(pnames, x)}), 'objective_function': fval}
    M.P = None
    o = _dyn_opts(opts)
    o.setdefault('irf', '40')
    if 'noprint' not in o:
        o['noprint'] = True
    M.quiet_header = True
    _dyn_stoch_simul(M, o, varlist)
    M.quiet_header = False

def _dyn_policy_cmd(M, kind, opts, varlist, line):
    if kind == 'planner_objective':
        return
    if kind == 'osr_params':
        M.osr_params = _dyn_names((opts + ' ' + varlist).strip())
        for p in M.osr_params:
            if p not in M.params:
                _dyn_err("osr_params: '%s' is not a parameter" % p, line)
        # optim_weights and bounds
        W = {}
        for t, ln in M.blocks.get('optim_weights', []):
            mm = re.match(r'^([A-Za-z_]\w*)\s*(,\s*([A-Za-z_]\w*))?\s+(.+)$', t.strip(), flags=re.S)
            if not mm:
                _dyn_err('optim_weights expects "var weight;" or "var1, var2 weight;"', ln)
            a = mm.group(1); b = mm.group(3) or a
            if a not in M.endo or b not in M.endo:
                _dyn_err("optim_weights: unknown variable in '%s'" % t, ln)
            W[(M.dyn_endo.index(a), M.dyn_endo.index(b))] = _dyn_num(mm.group(4), dict(M.pvals), M, ln)
        M.osr_weights = W if W else None
        B = {}
        for t, ln in M.blocks.get('osr_params_bounds', []):
            parts = [x.strip() for x in t.split(',')]
            if len(parts) != 3:
                _dyn_err('osr_params_bounds expects "param, lower, upper;"', ln)
            B[parts[0]] = (_dyn_num(parts[1], dict(M.pvals), M, ln), _dyn_num(parts[2], dict(M.pvals), M, ln))
        M.osr_bounds = B
        return
    if kind == 'osr':
        if getattr(M, 'osr_params', None) is None:
            _dyn_err('osr needs an osr_params statement before it', line)
        return _dyn_osr(M, opts, varlist, line)
    o = _dyn_opts(opts)
    if kind in ('ramsey_model', 'ramsey_policy'):
        ys = _dyn_ramsey_steady(M)
        M.y_init = ys.copy()
        M.P = None
        v = _dyn_planner_value(M)
        if kind == 'ramsey_policy' or 'noprint' not in o:
            _out('\nRamsey problem: %d constraint(s), %d Lagrange multiplier(s) (MULT_1 ... MULT_%d), planner_discount = %s.\n' % (M.ramsey['neq'], M.ramsey['neq'], M.ramsey['neq'], o.get('planner_discount', '1')))
        if kind == 'ramsey_policy':
            _dyn_print_steady(M, ys)
            _out('Approximated value of planner objective function (steady state): %.6g\n\n' % v)
            so = {k: val for k, val in o.items() if k not in ('planner_discount', 'instruments')}
            _dyn_stoch_simul(M, so, varlist)
        M.planner_value = v
        return
    if kind == 'discretionary_policy':
        _dyn_discretion(M, o, line)
        _out('\nDiscretionary policy (linear-quadratic, Dennis 2007 iteration): converged.\n')
        so = {k: val for k, val in o.items() if k not in ('planner_discount', 'instruments', 'discretionary_tol', 'maxit')}
        _dyn_stoch_simul(M, so, varlist)
        return
    if kind == 'evaluate_planner_objective':
        if getattr(M, 'ramsey', None) is None:
            _dyn_err('evaluate_planner_objective needs ramsey_model', line)
        _out('\nApproximated value of planner objective function (steady state): %.6g\n\n' % _dyn_planner_value(M))
        return

# ---- conditional variance decomposition and forecasts in stoch_simul
_dyn_stoch_simul_po0 = _dyn_stoch_simul
def _dyn_stoch_simul(M, opts, varlist):
    cvd = opts.get('conditional_variance_decomposition')
    fh = opts.get('forecast')
    o2 = {k: v for k, v in opts.items() if k not in ('conditional_variance_decomposition', 'forecast')}
    r = _dyn_stoch_simul_po0(M, o2, varlist)
    if getattr(M, 'P', None) is None or M.bk != 'ok':
        return r
    vl = _dyn_names(varlist) if varlist.strip() else [v for v in M.endo if not v.startswith('MULT_')]
    vi = [M.dyn_endo.index(v) for v in vl]
    S = getattr(M, 'Sigma_e', None)
    if S is None:
        S = _dyn_sigma(M)
    if cvd is not None:
        hs = [int(float(x)) for x in re.findall(r'[\d.]+', str(cvd))]
        if not hs:
            _dyn_err('conditional_variance_decomposition expects horizons, e.g. conditional_variance_decomposition=[1 4 8]')
        C = _dyn_chol(S) if S.size else S
        P, Q = M.P, M.Q @ C
        ne = Q.shape[1]
        out = np.zeros((len(hs), len(vi), ne))
        acc = np.zeros((len(M.dyn_endo), ne)); Pk = np.eye(len(M.dyn_endo))
        hmax = max(hs)
        for h in range(1, hmax + 1):
            acc += (Pk @ Q) ** 2
            Pk = P @ Pk
            if h in hs:
                tot = acc[vi].sum(axis=1, keepdims=True)
                with np.errstate(invalid='ignore', divide='ignore'):
                    out[hs.index(h)] = np.where(tot > 0, acc[vi] / tot, 0) * 100
        if 'noprint' not in opts:
            for k, h in enumerate(hs):
                _out(_dyn_table('CONDITIONAL VARIANCE DECOMPOSITION (in percent), period %d' % h, vl, M.exo, out[k], '%12.2f'))
        M.cvd = (hs, out)
    if fh is not None:
        H = int(float(fh))
        n = len(M.dyn_endo)
        y0 = np.zeros(n)
        idx = {v: i for i, v in enumerate(M.dyn_endo)}
        pv = dict(M.pvals)
        for v, lag, ex in M.histval:
            if v in idx and lag == 0:
                y0[idx[v]] = _dyn_num(ex, pv, M) - M.ys[idx[v]]
        mean = np.zeros((H, n)); var = np.zeros((H, n))
        x = y0.copy(); V = np.zeros((n, n)); QSQ = M.Q @ S @ M.Q.T
        for h in range(H):
            x = M.P @ x
            V = M.P @ V @ M.P.T + QSQ
            mean[h] = x + M.ys; var[h] = np.diag(V)
        z = 1.959963984540054
        M.fcst = {'Mean': mean, 'inf': mean - z * np.sqrt(np.maximum(var, 0)), 'sup': mean + z * np.sqrt(np.maximum(var, 0))}
        if 'nograph' not in opts and 'nodisplay' not in opts:
            nr, nc = _pltorg(len(vi))
            _BI['figure']('Name', 'Forecasts', nargout=0)
            t = np.arange(1, H + 1, dtype=float).reshape(1, -1)
            for k, i in enumerate(vi):
                _BI['subplot'](float(nr), float(nc), float(k + 1), nargout=0)
                _BI['plot'](t, _r(mean[:, i].reshape(1, -1)), '-k', 'LineWidth', 1.5, nargout=0)
                _BI['hold']('on', nargout=0)
                _BI['plot'](t, _r(M.fcst['inf'][:, i].reshape(1, -1)), '--r', nargout=0)
                _BI['plot'](t, _r(M.fcst['sup'][:, i].reshape(1, -1)), '--r', nargout=0)
                _BI['hold']('off', nargout=0)
                _BI['title'](vl[k].replace('_', '\\_'), nargout=0)
    return r

_dyn_workspace_po0 = _dyn_workspace
def _dyn_workspace(M):
    _dyn_workspace_po0(M)
    oo = _BASE.get('oo_')
    if oo is None:
        return
    if getattr(M, 'cvd', None) is not None:
        hs, out = M.cvd
        oo.f['conditional_variance_decomposition'] = _r(out / 100)
    if getattr(M, 'fcst', None) is not None:
        fc = M.fcst
        mk = lambda A: MStruct({v: _r(A[:, i].reshape(-1, 1)) for i, v in enumerate(M.dyn_endo) if i < len(M.endo)})
        oo.f['forecast'] = MStruct({'Mean': mk(fc['Mean']), 'HPDinf': mk(fc['inf']), 'HPDsup': mk(fc['sup'])})
    if getattr(M, 'osr_result', None) is not None:
        oo.f['osr'] = MStruct(M.osr_result)
    if getattr(M, 'planner_value', None) is not None:
        oo.f['planner_objective_value'] = float(M.planner_value)

_init_ns()


# =====================================================================================
# ECONOMETRICS II: gjr / egarch, Johansen (jcitest) and Engle-Granger (egcitest) tests,
# vecm, business-cycle filters (bkfilter, cffilter, hfilter), Markov chains (dtmc)
# =====================================================================================
def _nv_opts(a):
    o, pos = {}, []
    i = 0
    while i < len(a):
        if type(a[i]) is str and i + 1 < len(a):
            o[_s(a[i]).lower()] = a[i + 1]; i += 2
        else:
            pos.append(a[i]); i += 1
    return pos, o

def _cellrow_f(vals):
    c = np.empty((1, len(vals)), dtype=object)
    for i, x in enumerate(vals):
        c[0, i] = float(x)
    return MCell(c)

def _vals_of(v):
    if type(v) is MCell:
        return np.array([float(_f(t)) for t in v.a.ravel(order='F')])
    return np.asarray(_n(v), dtype=float).ravel(order='F')

# ---------------------------------------------------------------- GJR and EGARCH
_SQ2PI = math.sqrt(2 / math.pi)

def _cv_model(kind, a):
    if len(a) >= 2 and type(a[0]) is not str:
        P, Q = int(_f(a[0])), int(_f(a[1])); rest = a[2:]
    else:
        P, Q, rest = 0, 0, a
    _, o = _nv_opts(list(rest))
    if 'garchlags' in o: P = int(max(_flat(o['garchlags'])))
    if 'archlags' in o: Q = int(max(_flat(o['archlags'])))
    if 'leveragelags' in o: Q = max(Q, int(max(_flat(o['leveragelags']))))
    g = _vals_of(o['garch']) if 'garch' in o else None
    al = _vals_of(o['arch']) if 'arch' in o else None
    lv = _vals_of(o['leverage']) if 'leverage' in o else None
    if g is not None and 'garchlags' not in o: P = len(g)
    if al is not None and 'archlags' not in o: Q = max(Q, len(al))
    if lv is not None: Q = max(Q, len(lv))
    off = o.get('offset', 0.0)
    est_off = type(off) is not str and np.isnan(float(_f(off)))
    nanrow = lambda n: _cellrow_f([np.nan] * n)
    name = 'GJR' if kind == 'gjr' else 'EGARCH'
    f = {'Description': '%s(%d,%d) Conditional Variance Model%s (Gaussian Distribution)' % (name, P, Q, ' with Offset' if est_off else ''),
         'Distribution': MStruct({'Name': 'Gaussian'}), 'P': float(P), 'Q': float(Q),
         'Constant': float(_f(o['constant'])) if 'constant' in o else np.nan,
         'GARCH': _cellrow_f(g) if g is not None else nanrow(P), 'ARCH': _cellrow_f(al) if al is not None else nanrow(Q),
         'Leverage': _cellrow_f(lv) if lv is not None else nanrow(Q), 'Offset': np.nan if est_off else float(_f(off))}
    return MStruct(f, {'model': kind, 'P': P, 'Q': Q, 'est_offset': est_off, 'offset': 0.0 if est_off else float(_f(off)), 'est': False})

@bi('gjr')
def _b_gjr(*a, nargout=1):
    return _cv_model('gjr', a)

@bi('egarch')
def _b_egarch(*a, nargout=1):
    return _cv_model('egarch', a)

def _is_cv(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') in ('gjr', 'egarch')

def _cv_params(M):
    f = M.f
    k = float(_f(f['Constant'])); g = _vals_of(f['GARCH']); al = _vals_of(f['ARCH']); lv = _vals_of(f['Leverage'])
    mu = float(_f(f['Offset']))
    if np.isnan(k) or np.any(np.isnan(g)) or np.any(np.isnan(al)) or np.any(np.isnan(lv)) or np.isnan(mu):
        raise MError('The model has unknown (NaN) parameters: estimate it first or set all its properties.')
    return k, g, al, lv, mu

def _cv_filter(kind, e, k, g, al, lv):
    T = e.size; P, Q = len(g), len(al)
    v0 = float(np.mean(e * e)) if T else 1.0
    s2 = np.zeros(T)
    if kind == 'gjr':
        for t in range(T):
            s = k
            for i in range(P):
                s += g[i] * (s2[t - i - 1] if t - i - 1 >= 0 else v0)
            for j in range(Q):
                if t - j - 1 >= 0:
                    ej = e[t - j - 1]
                    s += (al[j] + (lv[j] if ej < 0 else 0.0)) * ej * ej
                else:
                    s += (al[j] + 0.5 * lv[j]) * v0
            s2[t] = s
    else:
        ls = np.zeros(T); lv0 = math.log(v0)
        for t in range(T):
            s = k
            for i in range(P):
                s += g[i] * (ls[t - i - 1] if t - i - 1 >= 0 else lv0)
            for j in range(Q):
                if t - j - 1 >= 0:
                    z = e[t - j - 1] / math.sqrt(math.exp(ls[t - j - 1]))
                    s += al[j] * (abs(z) - _SQ2PI) + lv[j] * z
            ls[t] = min(s, 700.0)
        s2 = np.exp(ls)
    return s2

def _cv_nll(theta, kind, y, P, Q, est_off, off):
    k = theta[0]; g = theta[1:1 + P]; al = theta[1 + P:1 + P + Q]; lv = theta[1 + P + Q:1 + P + 2 * Q]
    mu = theta[1 + P + 2 * Q] if est_off else off
    if kind == 'gjr':
        if k <= 0 or np.any(g < 0) or np.any(al < 0) or np.any(al + lv < 0) or np.sum(g) + np.sum(al) + 0.5 * np.sum(lv) >= 1:
            return 1e10
    else:
        if np.sum(np.abs(g)) >= 1:
            return 1e10
    e = y - mu
    s2 = _cv_filter(kind, e, k, g, al, lv)
    if not np.all(np.isfinite(s2)) or np.any(s2 <= 0):
        return 1e10
    return 0.5 * np.sum(np.log(2 * np.pi * s2) + e * e / s2)

def _cv_estimate(Mdl, y, *a, nargout=1):
    from scipy.optimize import minimize
    h = Mdl.h; kind = h['model']; P, Q = h['P'], h['Q']
    yv = _nonan(_col(y)); v = float(np.var(yv))
    if kind == 'gjr':
        th0 = np.concatenate([[v * 0.05], np.full(P, 0.85 / max(P, 1)) if P else [], np.full(Q, 0.05 / max(Q, 1)) if Q else [], np.full(Q, 0.05 / max(Q, 1)) if Q else []])
    else:
        th0 = np.concatenate([[math.log(v) * 0.05], np.full(P, 0.9 / max(P, 1)) if P else [], np.full(Q, 0.1 / max(Q, 1)) if Q else [], np.zeros(Q)])
    if h['est_offset']:
        th0 = np.concatenate([th0, [np.mean(yv)]])
    f = lambda th: _cv_nll(th, kind, yv, P, Q, h['est_offset'], h['offset'])
    r = minimize(f, th0, method='Nelder-Mead', options={'maxiter': 40000, 'xatol': 1e-10, 'fatol': 1e-10, 'adaptive': True})
    r2 = minimize(f, r.x, method='Nelder-Mead', options={'maxiter': 40000, 'xatol': 1e-12, 'fatol': 1e-12, 'adaptive': True})
    th = r2.x if r2.fun <= r.fun else r.x
    kk = len(th); Hm = np.zeros((kk, kk)); hs = np.maximum(np.abs(th), 1e-3) * 1e-4
    for i in range(kk):
        for j in range(i, kk):
            ei = np.zeros(kk); ej = np.zeros(kk); ei[i] = hs[i]; ej[j] = hs[j]
            Hm[i, j] = Hm[j, i] = (f(th + ei + ej) - f(th + ei - ej) - f(th - ei + ej) + f(th - ei - ej)) / (4 * hs[i] * hs[j])
    try:
        se = np.sqrt(np.clip(np.diag(np.linalg.inv(Hm)), 0, None))
    except np.linalg.LinAlgError:
        se = np.full(kk, np.nan)
    fo = dict(Mdl.f)
    fo['Constant'] = float(th[0]); fo['GARCH'] = _cellrow_f(th[1:1 + P]); fo['ARCH'] = _cellrow_f(th[1 + P:1 + P + Q])
    fo['Leverage'] = _cellrow_f(th[1 + P + Q:1 + P + 2 * Q])
    if h['est_offset']:
        fo['Offset'] = float(th[-1])
    names = ['Constant'] + ['GARCH{%d}' % (i + 1) for i in range(P)] + ['ARCH{%d}' % (j + 1) for j in range(Q)] + \
            ['Leverage{%d}' % (j + 1) for j in range(Q)] + (['Offset'] if h['est_offset'] else [])
    hh = dict(h); hh.update({'est': True, 'theta': th, 'se': se, 'names': names, 'logL': -float(f(th)), 'n': yv.size, 'y': yv})
    E = MStruct(fo, hh)
    outs = [E, _r(np.diag(se ** 2)), -float(f(th))]
    return tuple(outs[:nargout]) if nargout > 1 else E

def _cv_summarize(M, nargout=1):
    h = M.h
    if not h.get('est'):
        _out(_dispstr('Mdl', M)); return
    tst = h['theta'] / h['se']; pv = 2 * _sp_stats().norm.sf(np.abs(tst)); k = len(h['theta'])
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['n'], '    Number of Estimated Parameters: %d' % k,
             '    LogLikelihood: %.6g' % h['logL'], '    AIC: %.6g' % (2 * k - 2 * h['logL']), '    BIC: %.6g' % (k * math.log(h['n']) - 2 * h['logL']), '',
             '                   Value      StandardError    TStatistic      PValue  ', '                  ________    _____________    __________    __________', '']
    for nm, v, s_, t_, p_ in zip(h['names'], h['theta'], h['se'], tst, pv):
        lines.append('    ' + nm.ljust(12) + '%12.6g %14.6g %13.4g %13.4g' % (v, s_, t_, p_))
    _out('\n'.join(lines) + '\n\n')

def _cv_infer(M, y, *a, nargout=1):
    k, g, al, lv, mu = _cv_params(M)
    yv = _col(y)
    s2 = _cv_filter(M.h['model'], yv - mu, k, g, al, lv)
    nll = 0.5 * np.sum(np.log(2 * np.pi * s2) + (yv - mu) ** 2 / s2)
    return (_r(s2.reshape(-1, 1)), -float(nll)) if nargout >= 2 else _r(s2.reshape(-1, 1))

def _cv_forecast(M, H, y=None, *a, nargout=1):
    k, g, al, lv, mu = _cv_params(M)
    kind = M.h['model']; Hn = int(_f(H)); P, Q = len(g), len(al)
    if y is not None and type(y) is not str:
        yv = _col(y); _, o = _nv_opts(list(a))
    else:
        _, o = _nv_opts(([y] if y is not None else []) + list(a))
        yv = _col(o['y0']) if 'y0' in o else None
    out = []
    if kind == 'gjr':
        if yv is not None:
            e = yv - mu; s2 = list(_cv_filter(kind, e, k, g, al, lv)); e2 = list(e * e); neg = list((e < 0).astype(float))
        else:
            u = k / max(1e-12, 1 - np.sum(g) - np.sum(al) - 0.5 * np.sum(lv)); s2 = [u] * max(P, 1); e2 = [u] * max(Q, 1); neg = [0.5] * max(Q, 1)
        for t in range(Hn):
            s = k + sum(g[i] * s2[-1 - i] for i in range(P)) + sum((al[j] + lv[j] * neg[-1 - j]) * e2[-1 - j] for j in range(Q))
            out.append(s); s2.append(s); e2.append(s); neg.append(0.5)
    else:
        if yv is not None:
            e = yv - mu; s2v = _cv_filter(kind, e, k, g, al, lv); ls = list(np.log(s2v)); z = list(e / np.sqrt(s2v))
        else:
            u = k / max(1e-12, 1 - np.sum(g)); ls = [u] * max(P, 1); z = [None] * max(Q, 1)
        for t in range(Hn):
            # future shocks: E(|z| - sqrt(2/pi)) = 0 and E(z) = 0 (log-variance forecast)
            s = k + sum(g[i] * ls[-1 - i] for i in range(P)) + sum(al[j] * (abs(z[-1 - j]) - _SQ2PI) + lv[j] * z[-1 - j] for j in range(Q) if z[-1 - j] is not None)
            out.append(math.exp(s)); ls.append(s); z.append(None)
    return _r(np.array(out).reshape(-1, 1))

def _cv_simulate(M, n, *a, nargout=1):
    k, g, al, lv, mu = _cv_params(M)
    kind = M.h['model']; T = int(_f(n)); burn = 500; P, Q = len(g), len(al)
    if kind == 'gjr':
        u = k / max(1e-12, 1 - np.sum(g) - np.sum(al) - 0.5 * np.sum(lv))
        s2 = [u] * max(P, 1); e = [0.0] * max(Q, 1)
    else:
        u = k / max(1e-12, 1 - np.sum(g))
        ls = [u] * max(P, 1); z = [0.0] * max(Q, 1)
    V, Y = [], []
    for t in range(T + burn):
        if kind == 'gjr':
            s = k + sum(g[i] * s2[-1 - i] for i in range(P)) + sum((al[j] + (lv[j] if e[-1 - j] < 0 else 0)) * e[-1 - j] ** 2 for j in range(Q))
            et = math.sqrt(s) * _R.rs.standard_normal(); s2.append(s); e.append(et)
        else:
            l_ = k + sum(g[i] * ls[-1 - i] for i in range(P)) + sum(al[j] * (abs(z[-1 - j]) - _SQ2PI) + lv[j] * z[-1 - j] for j in range(Q))
            s = math.exp(l_); zt = _R.rs.standard_normal(); et = math.sqrt(s) * zt; ls.append(l_); z.append(zt)
        V.append(s); Y.append(et + mu)
    V, Y = np.array(V[burn:]), np.array(Y[burn:])
    return (_r(V.reshape(-1, 1)), _r(Y.reshape(-1, 1))) if nargout >= 2 else _r(V.reshape(-1, 1))

# ---------------------------------------------------------------- dtmc (Markov chains)
def _is_mc(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'dtmc'

@bi('dtmc')
def _b_dtmc(P, *a, nargout=1):
    Pm = np.asarray(_n(P), dtype=float)
    if Pm.ndim != 2 or Pm.shape[0] != Pm.shape[1]:
        raise MError('The transition matrix must be square.')
    if np.any(Pm < 0):
        raise MError('Transition matrix entries must be nonnegative.')
    rs = Pm.sum(axis=1, keepdims=True)
    if np.any(rs == 0):
        raise MError('Each row of the transition matrix must have a positive sum.')
    Pm = Pm / rs
    _, o = _nv_opts(list(a))
    n = Pm.shape[0]
    if 'statenames' in o:
        nm = o['statenames']
        names = [str(x) for x in nm.a.ravel(order='F')] if type(nm) is MCell else [_s(nm)]
    else:
        names = [str(i + 1) for i in range(n)]
    return MStruct({'P': _r(Pm), 'StateNames': MCell(np.array([names], dtype=object)), 'NumStates': float(n)}, {'model': 'dtmc'})

def _mc_P(mc):
    return np.asarray(_n(mc.f['P']), dtype=float)

def _mc_reach(P):
    n = P.shape[0]
    R = (P > 0).astype(int) + np.eye(n, dtype=int)
    for _ in range(int(math.ceil(math.log2(max(n, 2)))) + 1):
        R = ((R @ R) > 0).astype(int)
    return R > 0

def _mc_irreducible(P):
    return bool(np.all(_mc_reach(P)))

def _mc_period(P):
    n = P.shape[0]
    # period of state 1 in an irreducible chain: gcd of return times up to 2n^2
    A = (P > 0).astype(float); Ak = np.eye(n); g = 0
    for k in range(1, 2 * n * n + 2):
        Ak = ((Ak @ A) > 0).astype(float)
        if Ak[0, 0] > 0:
            g = math.gcd(g, k)
            if g == 1:
                break
    return g

@bi('asymptotics')
def _b_asymptotics(mc, nargout=1):
    P = _mc_P(mc)
    w, V = np.linalg.eig(P.T)
    i = int(np.argmin(np.abs(w - 1)))
    x = np.real(V[:, i]); x = x / x.sum()
    x[np.abs(x) < 1e-15] = 0
    lam = np.sort(np.abs(w))[::-1]
    tmix = -1 / math.log(lam[1]) if len(lam) > 1 and 0 < lam[1] < 1 else (np.inf if len(lam) > 1 and lam[1] >= 1 else 0.0)
    if nargout >= 2:
        return _r(x.reshape(1, -1)), float(tmix)
    return _r(x.reshape(1, -1))

@bi('isergodic')
def _b_isergodic(mc, nargout=1):
    P = _mc_P(mc)
    return _mc_irreducible(P) and _mc_period(P) == 1

@bi('isreducible')
def _b_isreducible(mc, nargout=1):
    return not _mc_irreducible(_mc_P(mc))

@bi('mcmix')
def _b_mcmix(n, *a, nargout=1):
    nn = int(_f(n))
    P = _R.rs.random_sample((nn, nn))
    return _b_dtmc(_r(P / P.sum(axis=1, keepdims=True)))

def _mc_simulate(mc, numSteps, *a, nargout=1):
    P = _mc_P(mc); n = P.shape[0]; T = int(_f(numSteps))
    _, o = _nv_opts(list(a))
    if 'x0' in o:
        x0 = _vals_of(o['x0']).astype(int)
        starts = [i for i in range(n) for _ in range(x0[i])]
    else:
        starts = [int(_R.rs.randint(0, n))]
    cum = np.cumsum(P, axis=1)
    X = np.zeros((T + 1, len(starts)))
    for k, s0 in enumerate(starts):
        s = s0; X[0, k] = s + 1
        for t in range(1, T + 1):
            s = int(min(np.searchsorted(cum[s], _R.rs.random_sample(), side='right'), n - 1))
            X[t, k] = s + 1
    return _r(X)

def _mc_redistribute(mc, numSteps, *a, nargout=1):
    P = _mc_P(mc); n = P.shape[0]; T = int(_f(numSteps))
    _, o = _nv_opts(list(a))
    x = _vals_of(o['x0']) if 'x0' in o else np.full(n, 1.0 / n)
    x = x / x.sum()
    out = [x]
    for t in range(T):
        x = x @ P; out.append(x)
    return _r(np.vstack(out))

# ---------------------------------------------------------------- business-cycle filters
def _filt_cols(Y):
    A = np.asarray(_n(Y), dtype=float)
    row = A.ndim == 2 and A.shape[0] == 1 and A.shape[1] > 1
    if A.ndim == 1 or row:
        A = A.reshape(-1, 1)
    return A, row

def _filt_out(T, C, row, nargout):
    if row:
        T, C = T.T, C.T
    return (_r(T), _r(C)) if nargout >= 2 else _r(T)

@bi('bkfilter')
def _b_bkfilter(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    K = int(_f(o.get('filterlength', 12)))
    pl = float(_f(o.get('lowercutoff', 6))); pu = float(_f(o.get('uppercutoff', 32)))
    A, row = _filt_cols(Y)
    w1, w2 = 2 * math.pi / pu, 2 * math.pi / pl
    j = np.arange(1, K + 1)
    b = np.concatenate([[(w2 - w1) / math.pi], (np.sin(j * w2) - np.sin(j * w1)) / (math.pi * j)])
    theta = -(b[0] + 2 * b[1:].sum()) / (2 * K + 1)
    b = b + theta
    w = np.concatenate([b[:0:-1], b])           # lags -K..K
    T_, n = A.shape
    C = np.full((T_, n), np.nan)
    for c in range(n):
        for t in range(K, T_ - K):
            C[t, c] = w @ A[t - K:t + K + 1, c][::-1]
    return _filt_out(A - C, C, row, nargout)

@bi('cffilter')
def _b_cffilter(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    pl = float(_f(o.get('lowercutoff', 6))); pu = float(_f(o.get('uppercutoff', 32)))
    A, row = _filt_cols(Y)
    T_, n = A.shape
    a_, b_ = 2 * math.pi / pu, 2 * math.pi / pl
    jj = np.arange(1, T_ + 1)
    B = np.concatenate([[(b_ - a_) / math.pi], (np.sin(jj * b_) - np.sin(jj * a_)) / (math.pi * jj)])   # B[0..T]
    drift = o.get('drift', False)
    C = np.zeros((T_, n))
    for c in range(n):
        y = A[:, c].copy()
        if _t(drift) if type(drift) is not MCell else False:
            dr = (y[-1] - y[0]) / (T_ - 1)
            y = y - dr * np.arange(T_)
        for t in range(T_):                     # 0-based t, CF random-walk asymmetric filter
            fut = T_ - 1 - t; past = t
            s = B[0] * y[t]
            if fut >= 1:
                s += np.sum(B[1:fut] * y[t + 1:T_ - 1]) if fut > 1 else 0.0
                s += (-B[0] / 2 - np.sum(B[1:fut])) * y[T_ - 1]
            if past >= 1:
                s += np.sum(B[1:past] * y[t - 1:0:-1]) if past > 1 else 0.0
                s += (-B[0] / 2 - np.sum(B[1:past])) * y[0]
            C[t, c] = s
    return _filt_out(A - C, C, row, nargout)

@bi('hfilter')
def _b_hfilter(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    h = int(_f(o.get('leadlength', 8))); p = int(_f(o.get('laglength', 4)))
    A, row = _filt_cols(Y)
    T_, n = A.shape
    Tr = np.full((T_, n), np.nan)
    for c in range(n):
        y = A[:, c]
        rows = list(range(h + p - 1, T_))
        X = np.column_stack([np.ones(len(rows))] + [y[[t - h - k for t in rows]] for k in range(p)])
        beta, *_ = np.linalg.lstsq(X, y[rows], rcond=None)
        Tr[rows, c] = X @ beta
    return _filt_out(Tr, A - Tr, row, nargout)

# ---------------------------------------------------------------- cointegration tests
_COINT_MC = {}

def _joh_core(Y, model, q):
    """Johansen reduced-rank regression. Y: T x n levels, q short-run lags (VECM lags)."""
    T0, n = Y.shape
    dY = np.diff(Y, axis=0)
    t0 = q            # first usable index in dY
    Z0 = dY[t0:]
    Teff = Z0.shape[0]
    Z1 = Y[t0:T0 - 1]
    lagged = [dY[t0 - i:dY.shape[0] - i] for i in range(1, q + 1)]
    tt = np.arange(1, Teff + 1, dtype=float).reshape(-1, 1)
    Z2 = list(lagged)
    if model in ('H1', 'H*'):
        Z2.append(np.ones((Teff, 1)))
    if model == 'H1*':
        Z1 = np.hstack([Z1, np.ones((Teff, 1))])
    if model == 'H*':
        Z1 = np.hstack([Z1, tt])
    if Z2:
        Z2 = np.hstack(Z2)
        proj = lambda A: A - Z2 @ np.linalg.lstsq(Z2, A, rcond=None)[0]
        R0, R1 = proj(Z0), proj(Z1)
    else:
        R0, R1 = Z0, Z1
    S00 = R0.T @ R0 / Teff; S01 = R0.T @ R1 / Teff; S11 = R1.T @ R1 / Teff
    L = np.linalg.cholesky(S11)
    Li = np.linalg.inv(L)
    Cm = Li @ S01.T @ np.linalg.solve(S00, S01) @ Li.T
    lam, V = np.linalg.eigh((Cm + Cm.T) / 2)
    order = np.argsort(lam)[::-1]
    lam = np.clip(lam[order][:n], 0, 1 - 1e-15)
    Bfull = Li.T @ V[:, order]
    return lam, Bfull, Teff, (R0, R1, S00, S01, S11, Z0, Z1, Z2 if len(Z2) else None)

def _joh_stats(lam, Teff, n):
    tr = np.array([-Teff * np.sum(np.log(1 - lam[r:n])) for r in range(n)])
    mx = np.array([-Teff * math.log(1 - lam[r]) for r in range(n)])
    return tr, mx

def _joh_mc(model, m, Tsim=400, reps=10000):
    key = (model, m)
    if key in _COINT_MC:
        return _COINT_MC[key]
    rs = np.random.RandomState(1234 + m)
    tr_all, mx_all = [], []
    drift = model in ('H1', 'H*')
    chunk = 500
    for c0 in range(0, reps, chunk):
        k = min(chunk, reps - c0)
        e = rs.standard_normal((k, Tsim, m))
        if drift:
            e = e + 1.0
        Y = np.cumsum(e, axis=1)
        Z0 = np.diff(Y, axis=1); Z1 = Y[:, :-1]; Te = Z0.shape[1]
        if model == 'H1*':
            Z1 = np.concatenate([Z1, np.ones((k, Te, 1))], axis=2)
        if model == 'H*':
            Z1 = np.concatenate([Z1, np.broadcast_to(np.arange(1, Te + 1, dtype=float).reshape(1, -1, 1), (k, Te, 1))], axis=2)
        if model in ('H1', 'H*'):
            Z0 = Z0 - Z0.mean(axis=1, keepdims=True); Z1 = Z1 - Z1.mean(axis=1, keepdims=True)
        S00 = np.einsum('kti,ktj->kij', Z0, Z0) / Te; S01 = np.einsum('kti,ktj->kij', Z0, Z1) / Te; S11 = np.einsum('kti,ktj->kij', Z1, Z1) / Te
        L = np.linalg.cholesky(S11); Li = np.linalg.inv(L)
        C = Li @ np.swapaxes(S01, 1, 2) @ np.linalg.solve(S00, S01) @ np.swapaxes(Li, 1, 2)
        lam = np.clip(np.sort(np.linalg.eigvalsh((C + np.swapaxes(C, 1, 2)) / 2), axis=1)[:, ::-1][:, :m], 0, 1 - 1e-15)
        tr_all.append(-Te * np.sum(np.log(1 - lam), axis=1)); mx_all.append(-Te * np.log(1 - lam[:, 0]))
    res = (np.sort(np.concatenate(tr_all)), np.sort(np.concatenate(mx_all)))
    _COINT_MC[key] = res
    return res

@bi('jcitest')
def _b_jcitest(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    model = _s(o.get('model', 'H1')).upper()
    if model not in ('H2', 'H1*', 'H1', 'H*'):
        raise MError("jcitest: model '%s' is not supported in this simulator (use H2, H1*, H1 or H*)." % model)
    q = int(_f(o.get('lags', 0)))
    test = _s(o.get('test', 'trace')).lower()
    alpha = float(_f(o.get('alpha', 0.05)))
    disp = _s(o.get('display', 'summary')).lower()
    A = np.asarray(_n(Y), dtype=float)
    A = A[~np.any(np.isnan(A), axis=1)]
    T0, n = A.shape
    if n > 6:
        raise MError('jcitest: at most 6 series in this simulator.')
    lam, B, Teff, _ = _joh_core(A, model, q)
    tr, mx = _joh_stats(lam, Teff, n)
    stat = tr if test == 'trace' else mx
    pv, cv = np.zeros(n), np.zeros(n)
    for r in range(n):
        sims = _joh_mc(model, n - r)[0 if test == 'trace' else 1]
        pv[r] = max(0.001, float(np.mean(sims >= stat[r])))
        cv[r] = float(np.quantile(sims, 1 - alpha))
    h = (pv <= alpha).astype(float)
    if disp != 'off':
        lines = ['', '************************', 'Results Summary (Test 1)', '', 'Data: Y', 'Effective sample size: %d' % Teff, 'Model: %s' % model,
                 'Lags: %d' % q, 'Statistic: %s' % ('trace' if test == 'trace' else 'maxeig'), 'Significance level: %.2f' % alpha, '',
                 'r  h  stat      cValue   pValue   eigVal   ', '----------------------------------------']
        for r in range(n):
            lines.append('%-2d %-2d %-9.4f %-8.4f %-8.4f %-8.4f' % (r, int(h[r]), stat[r], cv[r], pv[r], lam[r]))
        lines.append('')
        lines.append('(Critical values and p-values from %d Monte Carlo replications of the asymptotic distribution, fixed seed.)' % 10000)
        _out('\n'.join(lines) + '\n\n')
    row = lambda v: _r(np.asarray(v, dtype=float).reshape(1, -1))
    mles = MStruct({'eigVal': row(lam)})
    outs = [row(h), row(pv), row(stat), row(cv), mles]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

def _eg_tau(Y, creg, lags):
    y1 = Y[:, 0]; X = Y[:, 1:]
    T_ = Y.shape[0]
    cols = [X]
    if creg in ('c', 'ct', 'ctt'):
        cols.insert(0, np.ones((T_, 1)))
    if creg in ('ct', 'ctt'):
        cols.insert(1, np.arange(1, T_ + 1, dtype=float).reshape(-1, 1))
    if creg == 'ctt':
        cols.insert(2, (np.arange(1, T_ + 1, dtype=float) ** 2).reshape(-1, 1))
    Xr = np.hstack(cols)
    b, *_ = np.linalg.lstsq(Xr, y1, rcond=None)
    e = y1 - Xr @ b
    bb, cov, ee, XX, YY = _df_regress(e, 'ar', lags)
    tau = (bb[0] - 1) / math.sqrt(cov[0, 0])
    zstat = YY.size * (bb[0] - 1) / (1 - np.sum(bb[1:1 + lags]))
    return tau, zstat, b, e

@bi('egcitest')
def _b_egcitest(Y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    creg = _s(o.get('creg', 'c')).lower()
    lags = int(_f(o.get('lags', 0)))
    test = _s(o.get('test', 't1')).lower()
    alpha = float(_f(o.get('alpha', 0.05)))
    A = np.asarray(_n(Y), dtype=float)
    A = A[~np.any(np.isnan(A), axis=1)]
    T_, n = A.shape
    if n < 2:
        raise MError('egcitest needs at least two series (columns).')
    tau, zst, b, e = _eg_tau(A, creg, lags)
    stat = tau if test == 't1' else zst
    key = ('eg', creg, n, T_, lags, test)
    if key not in _COINT_MC:
        rs = np.random.RandomState(777 + n)
        sims = []
        for r_ in range(4000):
            W = np.cumsum(rs.standard_normal((T_, n)), axis=0)
            t_, z_, _, _ = _eg_tau(W, creg, lags)
            sims.append(t_ if test == 't1' else z_)
        _COINT_MC[key] = np.sort(sims)
    sims = _COINT_MC[key]
    p = float(np.mean(sims <= stat)); p = min(max(p, 0.001), 0.999)
    cv = float(np.quantile(sims, alpha))
    reg1 = MStruct({'coeff': _r(b.reshape(-1, 1)), 'res': _r(e.reshape(-1, 1)), 'num': float(T_)})
    outs = [float(stat < cv), p, float(stat), cv, reg1]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---------------------------------------------------------------- vecm
def _is_vecm(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'vecm'

@bi('vecm')
def _b_vecm(n, r, q, *a, nargout=1):
    nn, rr, qq = int(_f(n)), int(_f(r)), int(_f(q))
    sr = np.empty((1, qq), dtype=object)
    for i in range(qq):
        sr[0, i] = np.full((nn, nn), np.nan)
    f = {'Description': '%d-Dimensional Rank = %d VEC(%d) Model' % (nn, rr, qq), 'NumSeries': float(nn), 'Rank': float(rr), 'P': float(qq + 1),
         'Constant': np.full((nn, 1), np.nan), 'Adjustment': np.full((nn, rr), np.nan), 'Cointegration': np.full((nn, rr), np.nan),
         'Impact': np.full((nn, nn), np.nan), 'ShortRun': MCell(sr), 'Covariance': np.full((nn, nn), np.nan)}
    return MStruct(f, {'model': 'vecm', 'n': nn, 'r': rr, 'q': qq, 'est': False})

def _vecm_estimate(Mdl, Y, *a, nargout=1):
    h = Mdl.h; n, r, q = h['n'], h['r'], h['q']
    _, o = _nv_opts(list(a))
    model = _s(o.get('model', 'H1')).upper()
    if model not in ('H1', 'H2', 'H1*'):
        raise MError("vecm estimate: model '%s' is not supported in this simulator (H1, H1*, H2)." % model)
    A = np.asarray(_n(Y), dtype=float)
    A = A[~np.any(np.isnan(A), axis=1)]
    if A.shape[1] != n:
        raise MError('The data must have %d columns.' % n)
    lam, Bf, Teff, (R0, R1, S00, S01, S11, Z0, Z1, Z2) = _joh_core(A, model, q)
    Bfull = Bf[:, :r]
    B = Bfull[:n]
    if r > 0:
        Nrm = np.linalg.inv(B[:r, :r]) if abs(np.linalg.det(B[:r, :r])) > 1e-12 else np.eye(r)
        B = B @ Nrm; Bfull = Bfull @ Nrm
    alpha_ = (S01 @ Bfull) @ np.linalg.inv(Bfull.T @ S11 @ Bfull) if r > 0 else np.zeros((n, 0))
    ECT = Z1 @ Bfull if r > 0 else np.zeros((Teff, 0))
    resid0 = Z0 - ECT @ alpha_.T
    Gam = [np.zeros((n, n)) for _ in range(q)]; c = np.zeros(n)
    if Z2 is not None:
        coef = np.linalg.lstsq(Z2, resid0, rcond=None)[0]
        for i in range(q):
            Gam[i] = coef[i * n:(i + 1) * n].T
        if model == 'H1':
            c = coef[q * n]
    if model == 'H1*' and r > 0:
        c = alpha_ @ Bfull[n]
    E = resid0 - (Z2 @ np.linalg.lstsq(Z2, resid0, rcond=None)[0] if Z2 is not None else 0)
    Sig = E.T @ E / Teff
    sr = np.empty((1, q), dtype=object)
    for i in range(q):
        sr[0, i] = _r(Gam[i])
    fo = dict(Mdl.f)
    fo.update({'Constant': _r(c.reshape(-1, 1)), 'Adjustment': _r(alpha_), 'Cointegration': _r(B), 'Impact': _r(alpha_ @ B.T),
               'ShortRun': MCell(sr), 'Covariance': _r(Sig)})
    ll = -0.5 * Teff * (n * math.log(2 * math.pi) + math.log(np.linalg.det(Sig)) + n)
    hh = dict(h); hh.update({'est': True, 'alpha': alpha_, 'B': B, 'c': c, 'G': Gam, 'Sig': Sig, 'T': Teff, 'logL': ll, 'Y': A, 'model': 'vecm', 'jmodel': model})
    E_ = MStruct(fo, hh)
    return (E_, MStruct({}), ll) if nargout >= 3 else ((E_, MStruct({})) if nargout == 2 else E_)

def _vecm_var(M):
    h = M.h; n, q = h['n'], h['q']
    Pi = h['alpha'] @ h['B'].T if h['r'] > 0 else np.zeros((n, n))
    G = h['G']
    As = []
    A1 = np.eye(n) + Pi + (G[0] if q >= 1 else 0)
    As.append(A1)
    for i in range(1, q):
        As.append(G[i] - G[i - 1])
    if q >= 1:
        As.append(-G[q - 1])
    return As, h['c']

def _vecm_forecast(M, H, Y0, *a, nargout=1):
    As, c = _vecm_var(M)
    Hn = int(_f(H)); Yh = np.asarray(_n(Y0), dtype=float)
    p = len(As)
    if Yh.shape[0] < p:
        raise MError('Y0 needs at least %d rows of presample data.' % p)
    hist = list(Yh)
    out = []
    for t in range(Hn):
        y = c.copy()
        for i, Ai in enumerate(As):
            y = y + Ai @ hist[-1 - i]
        hist.append(y); out.append(y)
    return _r(np.array(out))

def _vecm_simulate(M, nobs, *a, nargout=1):
    As, c = _vecm_var(M)
    _, o = _nv_opts(list(a))
    T_ = int(_f(nobs)); n = M.h['n']; p = len(As)
    Y0 = np.asarray(_n(o['y0']), dtype=float) if 'y0' in o else M.h['Y'][-p:]
    L = np.linalg.cholesky(M.h['Sig'] + 1e-14 * np.eye(n))
    hist = list(Y0); out = []
    for t in range(T_):
        y = c + L @ _R.rs.standard_normal(n)
        for i, Ai in enumerate(As):
            y = y + Ai @ hist[-1 - i]
        hist.append(y); out.append(y)
    return _r(np.array(out))

def _vecm_summarize(M, nargout=1):
    h = M.h
    if not h.get('est'):
        _out(_dispstr('Mdl', M)); return
    lines = ['', '   %s' % M.f['Description'], '', '    Effective Sample Size: %d' % h['T'], '    Model: %s' % h['jmodel'], '    LogLikelihood: %.6g' % h['logL'], '',
             '    Cointegration B (normalized):']
    for i in range(h['n']):
        lines.append('      ' + ''.join('%12.5f' % v for v in h['B'][i]))
    lines += ['', '    Adjustment A:']
    for i in range(h['n']):
        lines.append('      ' + ''.join('%12.5f' % v for v in h['alpha'][i]))
    lines += ['', '    Constant: ' + ''.join('%12.5f' % v for v in h['c'])]
    _out('\n'.join(lines) + '\n\n')

# ---------------------------------------------------------------- dispatch and display
def _econ2_dispatch(name, table):
    base = _BI[name]
    def w(*a, nargout=1):
        if a:
            for test, fn in table:
                if test(a[0]):
                    return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = w

_econ2_dispatch('estimate', [(_is_cv, _cv_estimate), (_is_vecm, _vecm_estimate)])
_econ2_dispatch('summarize', [(_is_cv, _cv_summarize), (_is_vecm, _vecm_summarize)])
_econ2_dispatch('infer', [(_is_cv, _cv_infer)])
_econ2_dispatch('forecast', [(_is_cv, _cv_forecast), (_is_vecm, _vecm_forecast)])
_econ2_dispatch('simulate', [(_is_cv, _cv_simulate), (_is_vecm, _vecm_simulate), (_is_mc, _mc_simulate)])
_BI['redistribute'] = lambda mc, n, *a, nargout=1: _mc_redistribute(mc, n, *a, nargout=nargout)

_dispstr_e2 = _dispstr
def _dispstr(name, x):
    if _is_cv(x):
        f = x.f
        cell = lambda c: '{' + ' '.join(_g(v, 5) for v in _vals_of(c)) + '}'
        lines = ['%s = ' % name, '', '  %s with properties:' % x.h['model'], '', '     Description: "%s"' % f['Description'],
                 '               P: %d' % x.h['P'], '               Q: %d' % x.h['Q'], '        Constant: %s' % _g(float(_f(f['Constant'])), 5),
                 '           GARCH: %s' % cell(f['GARCH']), '            ARCH: %s' % cell(f['ARCH']), '        Leverage: %s' % cell(f['Leverage']),
                 '          Offset: %s' % _g(float(_f(f['Offset'])), 5)]
        return '\n'.join(lines) + '\n\n'
    if _is_mc(x):
        n = int(x.f['NumStates'])
        names = '  '.join('"%s"' % s for s in x.f['StateNames'].a.ravel(order='F'))
        return '%s = \n\n  dtmc with properties:\n\n             P: [%d×%d double]\n    StateNames: [%s]\n     NumStates: %d\n\n' % (name, n, n, names, n)
    if _is_vecm(x):
        f = x.f
        return '%s = \n\n  vecm with properties:\n\n     Description: "%s"\n       NumSeries: %d\n            Rank: %d\n               P: %d\n%s\n' % (
            name, f['Description'], int(f['NumSeries']), int(f['Rank']), int(f['P']),
            '' if not x.h.get('est') else '        Constant: [%d×1 vector]\n      Adjustment: [%d×%d matrix]\n   Cointegration: [%d×%d matrix]\n      Covariance: [%d×%d matrix]\n' % (
                x.h['n'], x.h['n'], x.h['r'], x.h['n'], x.h['r'], x.h['n'], x.h['n']))
    return _dispstr_e2(name, x)

_class_e2 = _class
def _class(x):
    if _is_cv(x):
        return x.h['model']
    if _is_mc(x):
        return 'dtmc'
    if _is_vecm(x):
        return 'vecm'
    return _class_e2(x)

_init_ns()


# =====================================================================================
# CLASSDEF: value and handle classes, properties (defaults, Dependent, Constant),
# methods (ordinary, Static, get./set. accessors, operator overloading), inheritance
# =====================================================================================
_CLS = {}

class MClass(object):
    def __init__(self, name, supers, props, methods, attrs, folder):
        self.name, self.supers, self.attrs, self.folder = name, [s for s in supers], attrs, folder
        self.own_props = props            # [(name, deflam, attrs)]
        self.own_methods = methods        # {name: (fn, attrs)}
        self.defaults = None
        self.consts = None
        self.at_super = {}

    def parents(self):
        return [_CLS[s] for s in self.supers if s in _CLS]

    def ancestors(self):
        out = [self.name]
        for s in self.supers:
            out.append(s)
            if s in _CLS:
                out.extend(a for a in _CLS[s].ancestors() if a not in out)
        return out

    def is_handle(self):
        return any(a in ('handle', 'matlab.mixin.Copyable', 'dynamicprops') for a in self.ancestors())

    def props(self):
        d = {}
        for p in self.parents():
            d.update(p.props())
        for n, lam, at in self.own_props:
            d[n] = (lam, at)
        return d

    def method(self, name):
        if name in self.own_methods:
            return self.own_methods[name]
        for p in self.parents():
            m = p.method(name)
            if m is not None:
                return m
        return None

    def method_names(self):
        out = []
        for p in self.parents():
            out.extend(n for n in p.method_names() if n not in out)
        out.extend(n for n in self.own_methods if n not in out)
        return out

class MObj(object):
    __slots__ = ('cls', 'p')
    def __init__(self, cls, p):
        self.cls, self.p = cls, p

class MClassRef(object):
    __slots__ = ('cls',)
    def __init__(self, cls):
        self.cls = cls

def _prop_attrs(cls, name):
    pr = cls.props().get(name)
    return pr[1] if pr else []

def _cls_defaults(cls):
    if cls.defaults is None:
        d, c = {}, {}
        for n, (lam, at) in cls.props().items():
            if 'Dependent' in at:
                continue
            v = lam({}) if lam is not None else np.zeros((0, 0))
            (c if 'Constant' in at else d)[n] = v
        cls.defaults, cls.consts = d, c
    return cls.defaults

def _new_obj(cls):
    d = _cls_defaults(cls)
    return MObj(cls, {k: _cp(v) for k, v in d.items()})

def _classdef(name, supers, props, methods, attrs, folder=''):
    md = {}
    at_super = False
    for (mn, fn, mat, has_at) in methods:
        md[mn] = (fn, mat)
        if mn == name:
            at_super = has_at
    cls = MClass(name, supers, props, md, attrs, folder)
    cls.ctor_calls_super = at_super
    _CLS[name] = cls
    for s in supers:
        if s not in _CLS and s not in ('handle', 'matlab.mixin.Copyable', 'dynamicprops', 'matlab.mixin.SetGet'):
            pass        # superclass file loaded later (resolved lazily)
    def ctor(*a, nargout=1):
        return _construct(cls, list(a))
    ctor.__name__ = name
    _reg(name, ctor, folder)
    # invalidate cached defaults of classes that may inherit from this one
    for c in _CLS.values():
        c.defaults = None
    return None

def _run_ctor(cls, obj, args):
    m = cls.own_methods.get(cls.name)
    if m is None:
        # implicit constructor: superclass constructors with the same arguments only if none given
        if args:
            for p in cls.parents():
                if p.method(p.name) is not None:
                    return _run_ctor(p, obj, args)
            raise MError("Too many input arguments: class '%s' has no constructor." % cls.name)
        for p in cls.parents():
            obj = _run_ctor(p, obj, [])
        return obj
    if not cls.ctor_calls_super:
        for p in cls.parents():
            obj = _run_ctor(p, obj, [])
    r = m[0](*args, nargout=1, _self=obj)
    return r if type(r) is MObj else obj

def _construct(cls, args):
    for s in cls.supers:
        if s not in _CLS and s not in ('handle', 'matlab.mixin.Copyable', 'dynamicprops', 'matlab.mixin.SetGet'):
            raise MError("The specified superclass '%s' contains a parse error, cannot be found on MATLAB's search path, or is shadowed by another file with the same name." % s)
    obj = _new_obj(cls)
    return _run_ctor(cls, obj, args)

_ACC = set()
def _obj_get(obj, name):
    cls = obj.cls
    pr = cls.props()
    if name in pr:
        g = cls.method('get_' + name)
        key = (id(obj), name, 'g')
        if g is not None and key not in _ACC:
            _ACC.add(key)
            try:
                return g[0](obj, nargout=1)
            finally:
                _ACC.discard(key)
        if 'Constant' in pr[name][1]:
            _cls_defaults(cls)
            return cls.consts[name]
        if name not in obj.p:
            if 'Dependent' in pr[name][1]:
                raise MError("Get method for Dependent property '%s' of class '%s' is not defined." % (name, cls.name))
            obj.p[name] = np.zeros((0, 0))
        return obj.p[name]
    m = cls.method(name)
    if m is not None:
        if 'Static' in m[1]:
            return m[0](nargout=1)
        return m[0](obj, nargout=1)
    raise MError("Unrecognized method, property, or field '%s' for class '%s'." % (name, cls.name))

def _obj_set(obj, own, name, rest, rhs):
    cls = obj.cls
    pr = cls.props()
    if name not in pr:
        if 'dynamicprops' in cls.ancestors():
            pass
        else:
            raise MError("Unrecognized property '%s' for class '%s'." % (name, cls.name))
    elif 'Constant' in pr[name][1]:
        raise MError("Unable to set the '%s' property of class '%s' because it is a Constant property." % (name, cls.name))
    O = obj if (own or cls.is_handle()) else MObj(cls, dict(obj.p))
    if rest:
        child = _obj_get(O, name)
        rhs = _setv(child, False, rest, rhs)
    s = cls.method('set_' + name)
    key = (id(O), name, 's')
    if s is not None and key not in _ACC:
        _ACC.add(key)
        try:
            r = s[0](O, rhs, nargout=1)
        finally:
            _ACC.discard(key)
        return r if type(r) is MObj else O
    if name in pr and 'Dependent' in pr[name][1]:
        raise MError("Set method for Dependent property '%s' of class '%s' is not defined." % (name, cls.name))
    O.p[name] = rhs
    return O

_fld_oop0 = _fld
def _fld(S, name):
    t = type(S)
    if t is MObj:
        return _obj_get(S, name if type(name) is str else _s(name))
    if t is MClassRef:
        nm = name if type(name) is str else _s(name)
        cls = S.cls
        pr = cls.props()
        if nm in pr and 'Constant' in pr[nm][1]:
            _cls_defaults(cls)
            return cls.consts[nm]
        m = cls.method(nm)
        if m is not None and 'Static' in m[1]:
            return m[0](nargout=1)
        raise MError("The class %s has no Constant property or Static method named '%s'." % (cls.name, nm))
    return _fld_oop0(S, name)

def _mcall(S, name, args, nargout=1):
    t = type(S)
    if t is MObj and not (callable(args) and type(args) is not list):
        m = S.cls.method(name)
        if m is not None and name not in S.cls.props():
            if 'Static' in m[1]:
                return m[0](*args, nargout=nargout)
            return m[0](S, *args, nargout=nargout)
    elif t is MClassRef:
        m = S.cls.method(name)
        if m is not None and 'Static' in m[1]:
            if callable(args) and type(args) is not list:
                raise MError("'end' cannot be used in a call to a Static method.")
            return m[0](*args, nargout=nargout)
    return _idx(_fld(S, name), args, nargout)

def _vrq(V, name):
    try:
        return V[name]
    except KeyError:
        pass
    c = _CLS.get(name)
    if c is not None:
        return MClassRef(c)
    return _vr(V, name)

def _atcall(V, lhs, sup, args, nargout=1):
    if callable(args) and type(args) is not list:
        args = args(np.zeros((0, 0)))
    cls = _CLS.get(sup)
    if lhs in V and type(V[lhs]) is MObj:
        # superclass constructor call inside a constructor: obj = obj@Super(args)
        if cls is None:
            if sup in ('handle', 'matlab_mixin_Copyable', 'dynamicprops'):
                return V[lhs]
            raise MError("Superclass '%s' is not defined." % sup)
        return _run_ctor(cls, V[lhs], list(args))
    if cls is None:
        raise MError("Superclass '%s' is not defined." % sup)
    m = cls.method(lhs)
    if m is None:
        raise MError("Method '%s' is not defined for class '%s'." % (lhs, sup))
    return m[0](*args, nargout=nargout)

_setv_oop0 = _setv
def _setv(cur, own, path, rhs):
    t = type(cur)
    if t is MObj:
        kind, arg = path[0]
        if kind == '.':
            return _obj_set(cur, own, arg if type(arg) is str else _s(arg), path[1:], rhs)
        if kind == '()' and not path[1:]:
            args = arg(cur) if (callable(arg) and type(arg) is not list) else arg
            m = cur.cls.method('subsasgn')
            if m is not None:
                return m[0](cur, MStruct({'type': '()', 'subs': MCell(np.array([list(args)], dtype=object))}), rhs, nargout=1)
            if all((k is not COLON) and _f(k) == 1.0 for k in args):
                return rhs
        raise MError('Object arrays are not supported in this simulator (use a cell array of objects).')
    if t is MClassRef:
        raise MError('Unable to assign to a class.')
    return _setv_oop0(cur, own, path, rhs)

_idx_oop0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MObj:
        if callable(args) and type(args) is not list:
            args = args(A)
        m = A.cls.method('subsref')
        if m is not None:
            return m[0](A, MStruct({'type': '()', 'subs': MCell(np.array([list(args)], dtype=object))}), nargout=nargout)
        if all((k is COLON) or _f(k) == 1.0 for k in args):
            return A
        raise MError('Index exceeds the number of array elements. Object arrays are not supported in this simulator.')
    return _idx_oop0(A, args, nargout)

_cp_oop0 = _cp
def _cp(x):
    if type(x) is MObj:
        return x if x.cls.is_handle() else MObj(x.cls, {k: _cp(v) for k, v in x.p.items()})
    if type(x) is MClassRef:
        return x
    return _cp_oop0(x)

def _obj_dispatch(name, args):
    for a in args:
        if type(a) is MObj:
            m = a.cls.method(name)
            if m is not None:
                return m
    return None

_call_oop0 = _call
def _call(name, args, nargout=1):
    if _CLS and type(args) is list:
        for a in args:
            if type(a) is MObj:
                m = a.cls.method(name)
                if m is not None and 'Static' not in m[1]:
                    return m[0](*args, nargout=nargout)
                break
    return _call_oop0(name, args, nargout)

# operator overloading
def _ovl(opname, mname, unary=False):
    base = globals()[opname]
    if unary:
        def w(a):
            if type(a) is MObj:
                m = a.cls.method(mname)
                if m is not None:
                    return m[0](a, nargout=1)
                raise MError("Operator '%s' is not supported for operands of type '%s'." % (mname, a.cls.name))
            return base(a)
    else:
        def w(a, b):
            if type(a) is MObj or type(b) is MObj:
                o = a if type(a) is MObj else b
                m = o.cls.method(mname)
                if m is None and type(a) is MObj and type(b) is MObj:
                    m = b.cls.method(mname)
                if m is not None:
                    return m[0](a, b, nargout=1)
                if mname in ('eq', 'ne') and type(a) is MObj and type(b) is MObj and o.cls.is_handle():
                    return (a is b) if mname == 'eq' else (a is not b)
                raise MError("Operator '%s' is not supported for operands of type '%s'." % (mname, o.cls.name))
            return base(a, b)
    globals()[opname] = w

for _opn, _mn in (('_plus', 'plus'), ('_minus', 'minus'), ('_mtimes', 'mtimes'), ('_times', 'times'), ('_mrdiv', 'mrdivide'),
                  ('_rdiv', 'rdivide'), ('_mldiv', 'mldivide'), ('_ldiv', 'ldivide'), ('_mpow', 'mpower'), ('_pow', 'power'),
                  ('_lt', 'lt'), ('_le', 'le'), ('_gt', 'gt'), ('_ge', 'ge'), ('_eq', 'eq'), ('_ne', 'ne'), ('_and', 'and'), ('_or', 'or')):
    _ovl(_opn, _mn)
for _opn, _mn in (('_neg', 'uminus'), ('_uplus', 'uplus'), ('_not', 'not'), ('_ctr', 'ctranspose'), ('_tr', 'transpose')):
    _ovl(_opn, _mn, True)

def _obj_propvals(o):
    out = {}
    for n, (lam, at) in o.cls.props().items():
        if 'Constant' in at or 'Hidden' in at or any(x.startswith('Access=private') or x.startswith('Access=protected') or x.startswith('GetAccess=private') for x in at):
            continue
        try:
            out[n] = _obj_get(o, n)
        except MError:
            out[n] = np.zeros((0, 0))
    return out

_dispstr_oop0 = _dispstr
def _dispstr(name, x):
    if type(x) is MObj:
        m = x.cls.method('disp') or x.cls.method('display')
        if m is not None:
            _out('%s = \n\n' % name)
            m[0](x, nargout=0)
            return ''
        pv = _obj_propvals(x)
        if not pv:
            return '%s = \n\n  %s with no properties.\n\n' % (name, x.cls.name)
        body = _body(MStruct(pv))
        return '%s = \n\n  %s with properties:\n\n%s\n' % (name, x.cls.name, body)
    if type(x) is MClassRef:
        return '%s = \n\n  class %s\n\n' % (name, x.cls.name)
    return _dispstr_oop0(name, x)

_disp_b0 = _BI['disp']
@bi('disp')
def _b_disp_obj(x, nargout=0):
    if type(x) is MObj:
        m = x.cls.method('disp')
        if m is not None:
            return m[0](x, nargout=0)
        pv = _obj_propvals(x)
        _out('  %s with properties:\n\n%s\n' % (x.cls.name, _body(MStruct(pv))))
        return None
    return _disp_b0(x, nargout=nargout)

_class_oop0 = _class
def _class(x):
    if type(x) is MObj:
        return x.cls.name
    return _class_oop0(x)

_shape_oop0 = _shape
def _shape(x):
    if type(x) is MObj or type(x) is MClassRef:
        return (1, 1)
    return _shape_oop0(x)

_summ_oop0 = _summ
def _summ(v, inner=False):
    if type(v) is MObj:
        return '1×1 %s' % v.cls.name
    return _summ_oop0(v, inner)

_ws_value_oop0 = _ws_value
def _ws_value(v):
    if type(v) is MObj:
        return '1×1 %s' % v.cls.name
    return _ws_value_oop0(v)

_var_json_oop0 = var_json
def var_json(name, maxr=1000, maxc=200):
    v = _BASE.get(name)
    if type(v) is MObj:
        return json.dumps({'kind': 'struct', 'rows': [[k, _summ(x)] for k, x in _obj_propvals(v).items()]})
    return _var_json_oop0(name, maxr, maxc)

def _obj_only(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and (type(a[0]) is MObj or type(a[0]) is MClassRef):
            return fn(*a, nargout=nargout)
        if base is None:
            raise MError("Undefined function '%s' for input arguments of this type." % name)
        return base(*a, nargout=nargout)
    _BI[name] = w

def _cellcol(names):
    return MCell(np.array(names, dtype=object).reshape(-1, 1)) if names else MCell(np.empty((0, 1), dtype=object))

def _cls_of(x):
    if type(x) is MObj or type(x) is MClassRef:
        return x.cls
    if type(x) is str and x in _CLS:
        return _CLS[x]
    return None

def _props_fn(x, nargout=0):
    cls = _cls_of(x)
    if cls is None:
        raise MError("No properties for class '%s' or class not found." % _s(x))
    names = [n for n, (l, at) in cls.props().items() if 'Hidden' not in at and not any(a.startswith('Access=private') or a.startswith('GetAccess=private') for a in at)]
    if nargout >= 1:
        return _cellcol(names)
    _out('\nProperties for class %s:\n\n%s\n\n' % (cls.name, '\n'.join('    ' + n for n in names)))
    return None

def _methods_fn(x, nargout=0):
    cls = _cls_of(x)
    if cls is None:
        raise MError("No methods for class '%s' or class not found." % _s(x))
    names = sorted([n for n in cls.method_names() if not n.startswith('get_') and not n.startswith('set_')])
    if nargout >= 1:
        return _cellcol(names)
    _out('\nMethods for class %s:\n\n%s\n\n' % (cls.name, '  '.join(names)))
    return None

_BI['properties'] = lambda x, nargout=0: _props_fn(x, nargout)
_BI['methods'] = lambda x, *a, nargout=0: _methods_fn(x, nargout)
_obj_only('fieldnames', lambda x, nargout=1: _cellcol(list(_obj_propvals(x).keys())))
_obj_only('isprop', lambda x, n, nargout=1: _s(n) in x.cls.props())
_obj_only('ismethod', lambda x, n, nargout=1: x.cls.method(_s(n)) is not None)
_obj_only('isfield', lambda x, n, nargout=1: False)
_obj_only('isstruct', lambda x, nargout=1: False)
_obj_only('isobject', lambda x, nargout=1: True)
_obj_only('isvalid', lambda x, nargout=1: True)
_obj_only('delete', lambda x, nargout=0: None)
_obj_only('struct', lambda x, nargout=1: MStruct({k: v for k, v in x.p.items()}))
_obj_only('numel', lambda x, *a, nargout=1: 1.0)
_obj_only('isempty', lambda x, nargout=1: False)
_obj_only('length', lambda x, nargout=1: 1.0)
_obj_only('size', lambda x, *a, nargout=1: (1.0, 1.0) if nargout >= 2 else (_r(np.array([[1.0, 1.0]])) if not a else 1.0))
_obj_only('copy', lambda x, nargout=1: MObj(x.cls, {k: _cp(v) for k, v in x.p.items()}))
_BI.setdefault('isobject', lambda x, nargout=1: False)

_isa_oop0 = _BI['isa']
@bi('isa')
def _b_isa_obj(x, c, nargout=1):
    if type(x) is MObj:
        return _s(c) in x.cls.ancestors()
    return _isa_oop0(x, c, nargout=nargout)

_isequal_oop0 = _BI['isequal']
def _obj_eq(a, b):
    if type(a) is MObj and type(b) is MObj:
        if a is b:
            return True
        if a.cls is not b.cls:
            return False
        if a.cls.is_handle():
            return False
        return a.p.keys() == b.p.keys() and all(_obj_eq(a.p[k], b.p[k]) for k in a.p)
    if type(a) is MObj or type(b) is MObj:
        return False
    return bool(_isequal_oop0(a, b))
@bi('isequal', 'isequaln')
def _b_isequal_obj(*a, nargout=1):
    if any(type(x) is MObj for x in a):
        return all(_obj_eq(a[0], x) for x in a[1:])
    return _isequal_oop0(*a, nargout=nargout)

_exist_oop0 = _BI.get('exist')
if _exist_oop0 is not None:
    @bi('exist')
    def _b_exist_cls(name, *a, nargout=1):
        if _s(name) in _CLS and not (a and _s(a[0]) == 'var'):
            return 8.0
        return _exist_oop0(name, *a, nargout=nargout)

_reset_defs_oop0 = reset_definitions if 'reset_definitions' in globals() else None
if _reset_defs_oop0 is not None:
    def reset_definitions():
        _CLS.clear()
        return _reset_defs_oop0()

_init_ns()
for _k in ('MObj', 'MClassRef', 'MClass'):
    _NS[_k] = globals()[_k]

_mat_oop0 = _mat
def _mat(rows):
    if _CLS:
        for r in rows:
            for x in r:
                if type(x) is MObj:
                    if len(rows) == 1 and len(r) == 1:
                        return x
                    raise MError('Object arrays are not supported in this simulator: use a cell array of objects, e.g. {obj1, obj2}.')
    return _mat_oop0(rows)
_init_ns()


# =====================================================================================
# DATA, MACHINE LEARNING AND UTILITIES: pca, kmeans, lasso, ridge, mvregress, fillmissing,
# smoothdata, perms, randsample, datasample, ecdf, mvncdf, jsonencode/jsondecode,
# readcell/writecell, timeit, inputParser, yyaxis; column-wise tests, lbqtest with vector lags
# =====================================================================================
def _mat2(x):
    A = np.asarray(_n(x), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    if A.shape[0] == 1 and A.shape[1] > 1:
        A = A.T
    return A

@bi('pca')
def _b_pca(X, *a, nargout=1):
    _, o = _nv_opts(list(a))
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    ok = ~np.any(np.isnan(A), axis=1)
    A = A[ok]
    n, p = A.shape
    center = _t(o.get('centered', True))
    mu = A.mean(axis=0) if center else np.zeros(p)
    Z = A - mu
    U, s, Vt = np.linalg.svd(Z, full_matrices=False)
    V = Vt.T
    # MATLAB sign convention: the largest-magnitude element of each coefficient column is positive
    for j in range(V.shape[1]):
        k = int(np.argmax(np.abs(V[:, j])))
        if V[k, j] < 0:
            V[:, j] *= -1
    nc = int(_f(o['numcomponents'])) if 'numcomponents' in o else V.shape[1]
    V = V[:, :nc]
    score = Z @ V
    latent = (s ** 2) / max(n - 1, 1)
    explained = 100 * latent / latent.sum() if latent.sum() > 0 else latent
    latent_k = latent[:nc]
    tsq = np.sum(score[:, :len(latent_k)] ** 2 / np.where(latent_k > 0, latent_k, np.inf), axis=1)
    outs = [_r(V), _r(score), _r(latent.reshape(-1, 1)), _r(tsq.reshape(-1, 1)), _r(explained.reshape(-1, 1)), _r(mu.reshape(1, -1))]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('kmeans')
def _b_kmeans(X, k, *a, nargout=1):
    _, o = _nv_opts(list(a))
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    K = int(_f(k)); n = A.shape[0]
    reps = int(_f(o.get('replicates', 1)))
    maxit = int(_f(o.get('maxiter', 100)))
    best = None
    for r_ in range(reps):
        if 'start' in o and type(o['start']) is not str:
            C = np.asarray(_n(o['start']), dtype=float).copy()
        else:
            # k-means++ seeding
            C = np.empty((K, A.shape[1]))
            C[0] = A[_R.rs.randint(n)]
            d2 = np.sum((A - C[0]) ** 2, axis=1)
            for j in range(1, K):
                pr = d2 / d2.sum() if d2.sum() > 0 else np.full(n, 1.0 / n)
                C[j] = A[min(int(np.searchsorted(np.cumsum(pr), _R.rs.random_sample())), n - 1)]
                d2 = np.minimum(d2, np.sum((A - C[j]) ** 2, axis=1))
        idx = None
        for it in range(maxit):
            D = np.sum((A[:, None, :] - C[None, :, :]) ** 2, axis=2)
            new = np.argmin(D, axis=1)
            if idx is not None and np.array_equal(new, idx):
                break
            idx = new
            for j in range(K):
                if np.any(idx == j):
                    C[j] = A[idx == j].mean(axis=0)
        D = np.sum((A[:, None, :] - C[None, :, :]) ** 2, axis=2)
        idx = np.argmin(D, axis=1)
        sumd = np.array([D[idx == j, j].sum() for j in range(K)])
        if best is None or sumd.sum() < best[2].sum():
            best = (idx, C.copy(), sumd, D)
    idx, C, sumd, D = best
    outs = [_r((idx + 1.0).reshape(-1, 1)), _r(C), _r(sumd.reshape(-1, 1)), _r(D)]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

def _enet_path(Z, yc, lams, alpha, tol=1e-7, maxit=10000):
    n, p = Z.shape
    b = np.zeros(p)
    out = np.zeros((p, len(lams)))
    zz = (Z ** 2).sum(axis=0) / n
    r = yc.copy()
    for k, lam in enumerate(lams):
        for it in range(maxit):
            mx = 0.0
            for j in range(p):
                bj = b[j]
                rho = Z[:, j] @ r / n + zz[j] * bj
                nb = np.sign(rho) * max(abs(rho) - lam * alpha, 0) / (zz[j] + lam * (1 - alpha))
                if nb != bj:
                    r -= Z[:, j] * (nb - bj)
                    b[j] = nb
                    mx = max(mx, abs(nb - bj))
            if mx < tol:
                break
        out[:, k] = b
    return out

@bi('lasso')
def _b_lasso(X, y, *a, nargout=1):
    _, o = _nv_opts(list(a))
    A = np.asarray(_n(X), dtype=float); yv = _col(y)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    n, p = A.shape
    alpha = float(_f(o.get('alpha', 1.0)))
    stdz = _t(o.get('standardize', True))
    mu = A.mean(axis=0); sd = A.std(axis=0, ddof=0) if stdz else np.ones(p)
    sd = np.where(sd > 0, sd, 1.0)
    Z = (A - mu) / sd
    ym = yv.mean(); yc = yv - ym
    if 'lambda' in o:
        lams = np.sort(_flat(o['lambda']).astype(float))[::-1]
    else:
        nl = int(_f(o.get('numlambda', 100)))
        lmax = np.max(np.abs(Z.T @ yc)) / (n * max(alpha, 1e-3))
        ratio = float(_f(o.get('lambdaratio', 1e-4)))
        lams = lmax * np.logspace(0, math.log10(ratio), nl)
    Bz = _enet_path(Z, yc, lams, alpha)
    B = Bz / sd.reshape(-1, 1)
    b0 = ym - mu @ B
    fi = {'Intercept': _r(b0.reshape(1, -1)[:, ::-1]), 'Lambda': _r(lams.reshape(1, -1)[:, ::-1]), 'Alpha': alpha,
          'DF': _r(np.sum(B != 0, axis=0).reshape(1, -1).astype(float)[:, ::-1])}
    mse_fit = np.mean((yv.reshape(-1, 1) - (A @ B + b0)) ** 2, axis=0)
    fi['MSE'] = _r(mse_fit.reshape(1, -1)[:, ::-1])
    if 'cv' in o:
        K = int(_f(o['cv']))
        perm = _R.rs.permutation(n)
        folds = np.array_split(perm, K)
        errs = np.zeros((K, len(lams)))
        for f_, te in enumerate(folds):
            tr = np.setdiff1d(perm, te)
            At, yt = A[tr], yv[tr]
            m2 = At.mean(axis=0); s2 = At.std(axis=0) if stdz else np.ones(p); s2 = np.where(s2 > 0, s2, 1.0)
            Bt = _enet_path((At - m2) / s2, yt - yt.mean(), lams, alpha) / s2.reshape(-1, 1)
            b0t = yt.mean() - m2 @ Bt
            errs[f_] = np.mean((yv[te].reshape(-1, 1) - (A[te] @ Bt + b0t)) ** 2, axis=0)
        mse = errs.mean(axis=0); se = errs.std(axis=0, ddof=1) / math.sqrt(K)
        imin = int(np.argmin(mse))
        cand = [i for i in range(len(lams)) if mse[i] <= mse[imin] + se[imin]]
        i1 = min(cand)          # largest lambda within one SE
        L = len(lams)
        fi['MSE'] = _r(mse.reshape(1, -1)[:, ::-1]); fi['SE'] = _r(se.reshape(1, -1)[:, ::-1])
        fi['IndexMinMSE'] = float(L - imin); fi['Index1SE'] = float(L - i1)
        fi['LambdaMinMSE'] = float(lams[imin]); fi['Lambda1SE'] = float(lams[i1])
    Bout = _r(B[:, ::-1])
    return (Bout, MStruct(fi)) if nargout >= 2 else Bout

@bi('ridge')
def _b_ridge(y, X, k, scaled=1.0, nargout=1):
    A = np.asarray(_n(X), dtype=float); yv = _col(y)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    n, p = A.shape
    ks = _flat(k).astype(float)
    mu = A.mean(axis=0); sd = A.std(axis=0, ddof=1); sd = np.where(sd > 0, sd, 1.0)
    Z = (A - mu) / sd
    out = []
    for kk in ks:
        b = np.linalg.solve(Z.T @ Z + kk * np.eye(p), Z.T @ (yv - yv.mean()))
        if float(_f(scaled)) == 0:
            bo = b / sd
            out.append(np.concatenate([[yv.mean() - mu @ bo], bo]))
        else:
            out.append(b)
    return _r(np.column_stack(out))

@bi('mvregress')
def _b_mvregress(X, Y, *a, nargout=1):
    Xm = np.asarray(_n(X), dtype=float); Ym = np.asarray(_n(Y), dtype=float)
    if type(X) is MCell:
        raise MError('mvregress with a cell array design is not supported in this simulator; pass an n-by-p design matrix.')
    if Ym.ndim == 1:
        Ym = Ym.reshape(-1, 1)
    B = np.linalg.lstsq(Xm, Ym, rcond=None)[0]
    E = Ym - Xm @ B
    S = E.T @ E / Ym.shape[0]
    n, d = Ym.shape
    sg, ld = np.linalg.slogdet(S)
    ll = -0.5 * n * (d * math.log(2 * math.pi) + ld + d) if sg > 0 else -np.inf
    covB = np.kron(S, np.linalg.inv(Xm.T @ Xm))
    outs = [_r(B), _r(S), _r(E), _r(covB), ll]
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

# ---- missing data and smoothing
def _cols_apply(A, fn):
    X = np.asarray(_n(A), dtype=float)
    row = X.ndim == 2 and X.shape[0] == 1 and X.shape[1] > 1
    M = X.reshape(-1, 1) if X.ndim == 1 else (X.T if row else X)
    out = np.column_stack([fn(M[:, j].copy()) for j in range(M.shape[1])]) if M.shape[1] else M
    return _r(out.T if row else out.reshape(M.shape))

@bi('fillmissing')
def _b_fillmissing(A, method, *a, nargout=1):
    m = _s(method).lower()
    rest = list(a)
    def fill(v):
        nan = np.isnan(v)
        if not nan.any():
            return v
        idx = np.arange(v.size); ok = ~nan
        if m == 'constant':
            v[nan] = float(_f(rest[0])); return v
        if not ok.any():
            return v
        if m == 'previous':
            last = np.nan
            for i in range(v.size):
                if nan[i]: v[i] = last
                else: last = v[i]
            return v
        if m == 'next':
            nxt = np.nan
            for i in range(v.size - 1, -1, -1):
                if nan[i]: v[i] = nxt
                else: nxt = v[i]
            return v
        if m == 'nearest':
            oi = idx[ok]
            for i in idx[nan]:
                j = oi[np.argmin(np.abs(oi - i))]; v[i] = v[j]
            return v
        if m == 'linear':
            v[nan] = np.interp(idx[nan], idx[ok], v[ok])
            # MATLAB extrapolates linearly
            if ok.sum() >= 2:
                i0, i1 = idx[ok][:2]; j0, j1 = idx[ok][-2:]
                for i in idx[nan]:
                    if i < i0: v[i] = v[i0] + (v[i1] - v[i0]) * (i - i0) / (i1 - i0)
                    elif i > j1: v[i] = v[j1] + (v[j1] - v[j0]) * (i - j1) / (j1 - j0)
            return v
        if m in ('spline', 'pchip', 'makima'):
            from scipy.interpolate import CubicSpline, PchipInterpolator, Akima1DInterpolator
            f = CubicSpline(idx[ok], v[ok]) if m == 'spline' else (PchipInterpolator(idx[ok], v[ok], extrapolate=True) if m == 'pchip' else Akima1DInterpolator(idx[ok], v[ok]))
            v[nan] = f(idx[nan]); return v
        if m in ('movmean', 'movmedian'):
            w = int(_f(rest[0])); h0 = (w - 1) // 2; h1 = w - 1 - h0
            src = v.copy()
            for i in idx[nan]:
                seg = src[max(0, i - h0):i + h1 + 1]; seg = seg[~np.isnan(seg)]
                if seg.size: v[i] = seg.mean() if m == 'movmean' else np.median(seg)
            return v
        raise MError("fillmissing: method '%s' is not supported in this simulator." % m)
    return _cols_apply(A, fill)

@bi('smoothdata')
def _b_smoothdata(A, *a, nargout=1):
    method = _s(a[0]).lower() if a and type(a[0]) is str else 'movmean'
    rest = list(a[1:]) if a and type(a[0]) is str else list(a)
    w = int(round(float(_f(rest[0])))) if rest and type(rest[0]) is not str else None
    def sm(v):
        n = v.size
        win = w if w is not None else max(3, int(round(n * 0.05)) | 1)
        h0 = (win - 1) // 2; h1 = win - 1 - h0
        out = np.empty(n)
        if method in ('movmean', 'movmedian'):
            for i in range(n):
                seg = v[max(0, i - h0):i + h1 + 1]; seg = seg[~np.isnan(seg)]
                out[i] = (seg.mean() if method == 'movmean' else np.median(seg)) if seg.size else np.nan
            return out
        if method == 'gaussian':
            sig = win / 5.0
            for i in range(n):
                j = np.arange(max(0, i - h0), min(n, i + h1 + 1))
                wt = np.exp(-0.5 * ((j - i) / sig) ** 2); ok = ~np.isnan(v[j])
                out[i] = np.sum(wt[ok] * v[j][ok]) / np.sum(wt[ok]) if ok.any() else np.nan
            return out
        if method in ('lowess', 'loess', 'rlowess', 'rloess'):
            deg = 1 if 'lowess' in method else 2
            for i in range(n):
                j = np.arange(max(0, i - h0), min(n, i + h1 + 1)); ok = ~np.isnan(v[j]); j = j[ok]
                d = np.abs(j - i); dm = max(d.max(), 1) * 1.0001
                wt = (1 - (d / dm) ** 3) ** 3
                Xd = np.vander(j - i, deg + 1, increasing=True)
                Wd = np.sqrt(wt)
                coef = np.linalg.lstsq(Xd * Wd[:, None], v[j] * Wd, rcond=None)[0]
                out[i] = coef[0]
            return out
        if method == 'sgolay':
            from scipy.signal import savgol_filter
            ww = win if win % 2 == 1 else win + 1
            return savgol_filter(v, ww, min(2, ww - 1), mode='interp')
        raise MError("smoothdata: method '%s' is not supported in this simulator." % method)
    return _cols_apply(A, sm)

# ---- sampling and combinatorics
@bi('perms')
def _b_perms(v, nargout=1):
    import itertools
    x = _flat(v)
    n = x.size
    if n > 10:
        raise MError('perms: too many elements (at most 10 in this simulator).')
    rows = [list(p) for p in itertools.permutations(range(n))][::-1]
    out = x[np.array(rows, dtype=int)] if n else np.zeros((1, 0))
    return _r(out)

@bi('randsample')
def _b_randsample(pop, k, *a, nargout=1):
    kk = int(_f(k))
    P = _flat(pop)
    if P.size == 1 and float(P[0]) == int(P[0]) and float(P[0]) >= 1 and not (a and False):
        P = np.arange(1, int(P[0]) + 1, dtype=float)
    repl = _t(a[0]) if a and type(a[0]) is not str else False
    w = _flat(a[1]).astype(float) if len(a) > 1 else None
    if w is not None:
        repl = True if not a or (a and type(a[0]) is not str and _t(a[0])) else repl
        idx = _R.rs.choice(P.size, kk, replace=repl, p=w / w.sum())
    elif repl:
        idx = _R.rs.randint(0, P.size, kk)
    else:
        if kk > P.size:
            raise MError('K must be less than or equal to N for sampling without replacement.')
        idx = _R.rs.permutation(P.size)[:kk]
    return _r(P[idx].reshape(-1, 1))

@bi('datasample')
def _b_datasample(data, k, *a, nargout=1):
    pos, o = _nv_opts(list(a))
    kk = int(_f(k))
    repl = _t(o.get('replace', True))
    w = _flat(o['weights']).astype(float) if 'weights' in o else None
    A = np.asarray(_n(data))
    vec = A.ndim == 1 or 1 in A.shape
    n = A.size if vec else A.shape[0]
    if w is not None:
        idx = _R.rs.choice(n, kk, replace=repl, p=w / w.sum())
    elif repl:
        idx = _R.rs.randint(0, n, kk)
    else:
        idx = _R.rs.permutation(n)[:kk]
    if vec:
        flat = A.ravel(order='F')[idx]
        out = flat.reshape(1, -1) if (A.ndim == 2 and A.shape[0] == 1) else flat.reshape(-1, 1)
    else:
        out = A[idx]
    return (_r(out), _r((idx + 1.0).reshape(1, -1))) if nargout >= 2 else _r(out)

@bi('ecdf')
def _b_ecdf(y, *a, nargout=1):
    v = np.sort(_nonan(_col(y)))
    u, c = np.unique(v, return_counts=True)
    F = np.concatenate([[0.0], np.cumsum(c) / v.size])
    x = np.concatenate([[u[0]], u])
    if nargout == 0:
        _BI['stairs'](_r(x.reshape(-1, 1)), _r(F.reshape(-1, 1)), nargout=0)
        _BI['xlabel']('x', nargout=0); _BI['ylabel']('F(x)', nargout=0)
        return None
    return (_r(F.reshape(-1, 1)), _r(x.reshape(-1, 1))) if nargout >= 2 else _r(F.reshape(-1, 1))

@bi('mvncdf')
def _b_mvncdf(X, mu=None, Sigma=None, nargout=1):
    from scipy.stats import multivariate_normal
    A = np.asarray(_n(X), dtype=float)
    if A.ndim == 1:
        A = A.reshape(1, -1)
    d = A.shape[1]
    m = np.zeros(d) if mu is None or (type(mu) is np.ndarray and mu.size == 0) else _flat(mu).astype(float)
    S = np.eye(d) if Sigma is None else np.asarray(_n(Sigma), dtype=float)
    if d == 1:
        return _r(_sp_stats().norm.cdf(A[:, 0], m[0], math.sqrt(S.ravel()[0])).reshape(-1, 1))
    mvn = multivariate_normal(mean=m, cov=S)
    return _r(np.array([mvn.cdf(row) for row in A]).reshape(-1, 1))

@bi('issorted')
def _b_issorted(x, *a, nargout=1):
    if type(x) is MCell:
        v = [str(t) for t in x.a.ravel(order='F')]
        return all(v[i] <= v[i + 1] for i in range(len(v) - 1))
    v = _flat(x)
    desc = any(type(t) is str and _s(t).lower() == 'descend' for t in a)
    d = np.diff(v.astype(float))
    return bool(np.all(d <= 0)) if desc else bool(np.all(d >= 0))

@bi('gscatter')
def _b_gscatter(x, y, g, clr=None, sym=None, siz=None, *a, nargout=1):
    groups, names = _groups(x, g)
    gy, _ = _groups(y, g)
    syms = _s(sym) if type(sym) is str else '.'
    cols = _s(clr) if type(clr) is str and clr else None
    _BI['hold']('on', nargout=0)
    for k, (xg, yg) in enumerate(zip(groups, gy)):
        mk = syms[k % len(syms)] if syms else '.'
        args = [_r(xg.reshape(1, -1)), _r(yg.reshape(1, -1)), (cols[k % len(cols)] if cols else '') + mk]
        _BI['plot'](*args, 'MarkerSize', float(_f(siz)) if siz is not None and type(siz) is not str else (15.0 if mk == '.' else 6.0), nargout=0)
    _BI['hold']('off', nargout=0)
    _BI['legend'](MCell(np.array([names], dtype=object)), nargout=0)
    return None

# ---- JSON
def _to_json(x):
    t = type(x)
    if t in (float, int):
        return None if np.isnan(x) else (int(x) if float(x).is_integer() and abs(x) < 2 ** 53 else float(x))
    if t is bool:
        return x
    if t is str:
        return x
    if t is MStruct:
        return {k: _to_json(v) for k, v in x.f.items()}
    if t is MCell:
        return [_to_json(v) for v in x.a.ravel(order='F')]
    if type(x).__name__ == 'MStructArr':
        return [_to_json(e) for e in x.a.ravel(order='F')]
    if t is np.ndarray:
        if x.dtype.kind in 'US':
            return str(x)
        if x.size == 0:
            return []
        if x.size == 1:
            return _to_json(x.ravel()[0].item())
        if x.ndim == 2 and 1 in x.shape:
            return [_to_json(v.item()) for v in x.ravel(order='F')]
        return [[_to_json(v.item()) for v in row] for row in x]
    if isinstance(x, (np.floating, np.integer, np.bool_)):
        return _to_json(x.item())
    if type(x).__name__ == 'MObj':
        return {k: _to_json(v) for k, v in x.p.items()}
    raise MError('jsonencode: unsupported data type %s.' % _class(x))

@bi('jsonencode')
def _b_jsonencode(x, *a, nargout=1):
    _, o = _nv_opts(list(a))
    pretty = _t(o.get('prettyprint', False))
    return json.dumps(_to_json(x), indent=2 if pretty else None, separators=None if pretty else (',', ':'), ensure_ascii=False)

def _from_json(v):
    if v is None:
        return np.zeros((0, 0))
    if type(v) is bool:
        return v
    if type(v) in (int, float):
        return float(v)
    if type(v) is str:
        return v
    if type(v) is dict:
        return MStruct({re.sub(r'\W', '_', k) if not re.match(r'^[A-Za-z]', k) else re.sub(r'\W', '_', k): _from_json(x) for k, x in v.items()})
    if type(v) is list:
        if not v:
            return np.zeros((0, 0))
        if all(type(e) in (int, float) or e is None for e in v):
            return _r(np.array([np.nan if e is None else float(e) for e in v]).reshape(-1, 1))
        if all(type(e) is bool for e in v):
            return _r(np.array(v, dtype=bool).reshape(-1, 1))
        if all(type(e) is list and e and all(type(z) in (int, float) for z in e) for e in v) and len(set(len(e) for e in v)) == 1:
            return _r(np.array(v, dtype=float))
        if all(type(e) is dict for e in v) and len(set(tuple(e.keys()) for e in v)) == 1:
            try:
                return _BI['struct2array_from_list'](v) if 'struct2array_from_list' in _BI else _cellv_col([_from_json(e) for e in v])
            except Exception:
                pass
        return _cellv_col([_from_json(e) for e in v])
    raise MError('jsondecode: unsupported JSON value.')

def _cellv_col(items):
    c = np.empty((len(items), 1), dtype=object)
    for i, x in enumerate(items):
        c[i, 0] = x
    return MCell(c)

@bi('jsondecode')
def _b_jsondecode(txt, *a, nargout=1):
    try:
        v = json.loads(_s(txt))
    except ValueError as ex:
        raise MError('JSON syntax error: %s' % ex)
    return _from_json(v)

# ---- cell files
@bi('readcell')
def _b_readcell(name, *a, nargout=1):
    import csv, io
    txt = _fs_read_text(name)
    rows = list(csv.reader(io.StringIO(txt)))
    rows = [r for r in rows if r]
    w = max(len(r) for r in rows) if rows else 0
    C = np.empty((len(rows), w), dtype=object)
    for i, r in enumerate(rows):
        for j in range(w):
            s_ = r[j].strip() if j < len(r) else ''
            if s_ == '':
                C[i, j] = float('nan')
                continue
            try:
                C[i, j] = float(s_)
            except ValueError:
                C[i, j] = s_
    return MCell(C)

@bi('writecell')
def _b_writecell(C, name, *a, nargout=0):
    if type(C) is not MCell:
        raise MError('writecell: the first input must be a cell array.')
    lines = []
    for row in C.a:
        cells = []
        for v in row:
            if type(v) is str:
                cells.append('"%s"' % v.replace('"', '""') if (',' in v or '"' in v) else v)
            else:
                x = np.asarray(_n(v), dtype=float).ravel()
                cells.append('' if x.size == 0 or np.isnan(x[0]) else _g(float(x[0]), 15))
        lines.append(','.join(cells))
    _fs_write(_s(name), '\n'.join(lines) + '\n')
    return None

# ---- timing
@bi('timeit')
def _b_timeit(f, nout=None, nargout=1):
    import time as _tm
    k = 0 if nout is None else int(_f(nout))
    ts = []
    t_total = 0.0
    for i in range(11):
        t0 = _tm.perf_counter()
        if k == 0 and hasattr(f, 'fn'):
            f.fn(nargout=0)
        else:
            _callf(f)
        dt = _tm.perf_counter() - t0
        ts.append(dt); t_total += dt
        if t_total > 2.0 and i >= 2:
            break
    return float(np.median(ts))

# ---- column-wise tests on matrices, lbqtest with vector lags
def _colwise(name):
    base = _BI[name]
    def w(x, *a, nargout=1):
        X = np.asarray(_n(x)) if type(x) is not MCell else None
        paired = a and type(a[0]) is not str and np.asarray(_n(a[0])).size > 1
        if X is not None and X.ndim == 2 and X.shape[0] > 1 and X.shape[1] > 1 and X.dtype != object:
            Y = np.asarray(_n(a[0]), dtype=float) if paired else None
            res = []
            for j in range(X.shape[1]):
                aj = ((_r(Y[:, j].reshape(-1, 1)),) + tuple(a[1:])) if paired else a
                r = base(_r(X[:, j].reshape(-1, 1)), *aj, nargout=max(nargout, 1))
                res.append(r if type(r) is tuple else (r,))
            outs = []
            for k in range(len(res[0])):
                vals = [r[k] for r in res]
                if type(vals[0]) is MStruct:
                    outs.append(MStruct({f: _r(np.hstack([np.asarray(_n(v.f[f]), dtype=float).reshape(-1, 1) for v in vals]))
                                         if np.asarray(_n(vals[0].f[f])).size == 1 else vals[0].f[f] for f in vals[0].f}))
                else:
                    outs.append(_r(np.hstack([np.asarray(_n(v), dtype=float).reshape(-1, 1) for v in vals])))
            return tuple(outs[:nargout]) if nargout > 1 else outs[0]
        return base(x, *a, nargout=nargout)
    _BI[name] = w

for _cw in ('ttest', 'ztest', 'vartest', 'jbtest', 'lillietest'):
    _colwise(_cw)

_lbq0 = _BI['lbqtest']
@bi('lbqtest')
def _b_lbq_vec(res, *a, nargout=1):
    _, o = _nv_opts(list(a))
    if 'lags' in o and np.asarray(_n(o['lags'])).size > 1:
        Ls = _flat(o['lags'])
        dofs = _flat(o['dof']) if 'dof' in o else Ls
        outs = []
        for L, d in zip(Ls, dofs):
            rest = []
            for k_, v in o.items():
                if k_ not in ('lags', 'dof'):
                    rest += [k_, v]
            r = _lbq0(res, 'Lags', float(L), 'Dof', float(d), *rest, nargout=4)
            outs.append(r)
        cols = [_r(np.array([[float(r[k]) for r in outs]])) for k in range(4)]
        return tuple(cols[:nargout]) if nargout > 1 else cols[0]
    return _lbq0(res, *a, nargout=nargout)

# ---- inputParser (a handle class built on the classdef runtime)
def _ip_ctor(obj, nargout=1):
    obj.p.update({'Results': MStruct({}), 'Unmatched': MStruct({}), 'UsingDefaults': MCell(np.empty((1, 0), dtype=object)),
                  'KeepUnmatched': False, 'FunctionName': '', 'CaseSensitive': False, 'PartialMatching': True, 'StructExpand': True,
                  'Parameters': MCell(np.empty((1, 0), dtype=object))})
    obj.p['_spec'] = []
    return obj

def _ip_add(kind):
    def f(obj, name, *a, nargout=0):
        nm = _s(name)
        default = None; validator = None
        if kind == 'required':
            validator = a[0] if a else None
        else:
            default = a[0] if a else np.zeros((0, 0))
            validator = a[1] if len(a) > 1 and type(a[1]) is not str else None
        obj.p['_spec'].append((kind, nm, default, validator))
        names = [s_[1] for s_ in obj.p['_spec']]
        obj.p['Parameters'] = MCell(np.array([sorted(names)], dtype=object))
        return None
    return f

def _ip_validate(fn, v, nm, pos=None):
    if fn is None:
        return
    try:
        r = _callf(fn, v)
    except MError as ex:
        raise MError("The value of '%s' is invalid. %s" % (nm, ex))
    if r is not None and not (type(r) is np.ndarray and r.size == 0) and not _t(r):
        raise MError("The value of '%s' is invalid. It must satisfy the function: %s." % (nm, getattr(fn, 'src', 'validator')))

def _ip_parse(obj, *args, nargout=0):
    spec = obj.p['_spec']
    res = {}
    used_default = []
    args = list(args)
    i = 0
    req = [s_ for s_ in spec if s_[0] == 'required']
    opt = [s_ for s_ in spec if s_[0] == 'optional']
    par = {s_[1].lower(): s_ for s_ in spec if s_[0] == 'parameter'}
    if len(args) < len(req):
        raise MError('Not enough input arguments.')
    for s_ in req:
        _ip_validate(s_[3], args[i], s_[1]); res[s_[1]] = args[i]; i += 1
    for s_ in opt:
        if i < len(args) and not (type(args[i]) is str and args[i].lower() in par):
            _ip_validate(s_[3], args[i], s_[1]); res[s_[1]] = args[i]; i += 1
        else:
            res[s_[1]] = s_[2]; used_default.append(s_[1])
    unmatched = {}
    if i < len(args) and type(args[i]) is MStruct and _t(obj.p['StructExpand']):
        st = args[i]; i += 1
        flat = []
        for k_, v in st.f.items():
            flat += [k_, v]
        args = args[:i] + flat + args[i:]
    while i < len(args):
        k_ = args[i]
        if type(k_) is not str:
            raise MError('Expected a parameter name, followed by a value.')
        if i + 1 >= len(args):
            raise MError("No value was given for '%s'. Name-value pair arguments require a name followed by a value." % k_)
        key = k_.lower()
        match = [n for n in par if n == key] or ([n for n in par if n.startswith(key)] if _t(obj.p['PartialMatching']) else [])
        if len(match) == 1:
            s_ = par[match[0]]
            _ip_validate(s_[3], args[i + 1], s_[1]); res[s_[1]] = args[i + 1]
        elif _t(obj.p['KeepUnmatched']):
            unmatched[k_] = args[i + 1]
        else:
            raise MError("'%s' is not a recognized parameter. For a list of valid name-value pair arguments, see the documentation for this function." % k_)
        i += 2
    for n, s_ in par.items():
        if s_[1] not in res:
            res[s_[1]] = s_[2]; used_default.append(s_[1])
    obj.p['Results'] = MStruct({k_: res[k_] for k_ in sorted(res)})
    obj.p['Unmatched'] = MStruct(unmatched)
    obj.p['UsingDefaults'] = MCell(np.array([used_default], dtype=object)) if used_default else MCell(np.empty((1, 0), dtype=object))
    return None

_classdef('inputParser', ['handle'], [(n, None, []) for n in ('Results', 'Unmatched', 'UsingDefaults', 'KeepUnmatched', 'FunctionName',
                                                                'CaseSensitive', 'PartialMatching', 'StructExpand', 'Parameters')],
          [('inputParser', lambda *a, nargout=1, _self=None: _ip_ctor(_self), [], False),
           ('addRequired', _ip_add('required'), [], False), ('addOptional', _ip_add('optional'), [], False),
           ('addParameter', _ip_add('parameter'), [], False), ('addParamValue', _ip_add('parameter'), [], False),
           ('parse', _ip_parse, [], False)], [], '')
_BUILTIN_CLASSES = {'inputParser': _CLS['inputParser']}
_UF.pop('inputParser', None); _UFP.pop('inputParser', None)
_BI['inputParser'] = lambda *a, nargout=1: _construct(_BUILTIN_CLASSES['inputParser'], list(a))

_reset_defs_d2 = reset_definitions
def reset_definitions():
    r = _reset_defs_d2()
    _CLS.update(_BUILTIN_CLASSES)
    return r

_obj_propvals_d2 = _obj_propvals
def _obj_propvals(o):
    pv = _obj_propvals_d2(o)
    pv.pop('_spec', None)
    return pv

# ---- yyaxis (two y axes)
class _YYList(list):
    def __init__(self, ax, items):
        list.__init__(self, items)
        self.ax = ax
    def append(self, tr):
        if type(tr) is dict and 'y2' not in tr:
            tr['y2'] = self.ax.get('yyside') == 'right'
        list.append(self, tr)

@bi('yyaxis')
def _b_yyaxis(*a, nargout=0):
    args = [x for x in a if type(x) is str]
    side = _s(args[-1]).lower() if args else 'left'
    if side not in ('left', 'right'):
        raise MError("yyaxis: side must be 'left' or 'right'.")
    ax = _gca()
    if not ax.get('yy'):
        ax['yy'] = True
        for tr in ax['traces']:
            tr.setdefault('y2', False)
        ax['traces'] = _YYList(ax, ax['traces'])
        ax['ylabel2'] = ''; ax['ylim2'] = None
    ax['yyside'] = side
    _touch()
    return None

_prep_ax_yy0 = _prep_ax
def _prep_ax():
    ax = _gca()
    if ax.get('yy'):
        if not ax['hold']:
            right = ax.get('yyside') == 'right'
            keep = [t for t in ax['traces'] if bool(t.get('y2')) != right]
            ax['traces'] = _YYList(ax, keep)
        _touch()
        return ax
    return _prep_ax_yy0()

def _yy_wrap(name, key):
    base = _BI[name]
    def w(*a, nargout=0 if name == 'ylabel' else 1):
        ax = _gca()
        if ax.get('yy') and ax.get('yyside') == 'right':
            old = ax[key]
            r = base(*a, nargout=nargout)
            new = ax[key]
            if a:
                ax[key + '2'] = new; ax[key] = old
            elif key == 'ylim':
                return _r(np.array([ax['ylim2'] or [0.0, 1.0]], dtype=float))
            return r
        return base(*a, nargout=nargout)
    _BI[name] = w
_yy_wrap('ylabel', 'ylabel')
_yy_wrap('ylim', 'ylim')

_fig_json_yy0 = _fig_json
def _fig_json(fig):
    d = _fig_json_yy0(fig)
    for axd, key in zip(d['axes'], [k for k in fig['axorder'] if k in fig['axes']]):
        ax = fig['axes'][key]
        if ax.get('yy'):
            axd['ylabel2'] = _tex_html(ax.get('ylabel2', ''))
            axd['traces'] = [dict(t) for t in axd['traces']]
    return d

_init_ns()

_ws_value_d2 = _ws_value
def _ws_value(v):
    if type(v) is MStruct and type(v.h) is dict and v.h.get('model') in ('garch', 'gjr', 'egarch', 'vecm', 'dtmc', 'varm', 'arima'):
        return '1×1 %s' % _class(v)
    return _ws_value_d2(v)
_init_ns()


# =====================================================================================
# INTERACTIVE RUN: input / keyboard / pause, Stop without losing the workspace, debugger
# (breakpoints, step, K>> prompt), drawnow throttling, animatedline
# The browser side gives a synchronous channel _SYNC[0](op, id, arg) -> str or None
# (service worker in sw.js); without it these fall back to the old behaviour.
# =====================================================================================
import sys as _sys_dbg
_SYNC = [None]
_TICKT = [0.0]
_DBG = {'bps': {}, 'mode': None, 'depth': 0, 'quit': False}
_TRANSLATE = [None]

def _tick():
    t = time.time()
    if t < _TICKT[0]:
        return
    _TICKT[0] = t + 0.25
    s = _SYNC[0]
    if s is not None:
        if s('flag', 'intr', None) == '1':
            raise KeyboardInterrupt()

_bindargs_dbg0 = _bindargs
def _bindargs(V, a, params, fname):
    _tick()
    return _bindargs_dbg0(V, a, params, fname)

def dbg_set_json(js):
    try:
        d = json.loads(js)
    except ValueError:
        d = {}
    _DBG['bps'] = {k: set(int(x) for x in v) for k, v in d.items()}
    _DBG['mode'] = None
    _DBG['quit'] = False

def _mframes():
    """MATLAB frames on the Python stack (functions, methods, scripts), innermost first."""
    out = []
    f = _sys_dbg._getframe(1)
    while f is not None:
        n = f.f_code.co_name
        if n.startswith('_f_') or n.startswith('_m_') or n.startswith('_s_') or n == '__main__':
            out.append(f)
        f = f.f_back
    return out

def _frame_ws_json(V):
    rows = []
    for k in sorted(V, key=lambda s: s.lower()):
        if k.startswith('_'):
            continue
        v = V[k]
        try:
            rows.append({'name': k, 'value': _ws_value(v), 'size': _szstr(_shape(v)), 'class': _class(v)})
        except Exception:
            rows.append({'name': k, 'value': '?', 'size': '', 'class': type(v).__name__})
    return json.dumps(rows)

def _dbg_eval(V, src):
    cb = _TRANSLATE[0]
    if cb is None:
        raise MError('The debugger cannot evaluate code here.')
    code = cb(src, json.dumps(sorted(k for k in V if not k.startswith('_'))))
    g = _NS
    exec(compile(code, '<K>>', 'exec'), g)
    main = g.pop('__main__', None)
    if main is not None:
        main(V)

def _dbg_pause(V, L, F):
    s = _SYNC[0]
    if s is None:
        return
    _flush_figs()
    fn = _LN[0]
    _EMIT[0]('dbstop', json.dumps({'file': F, 'line': L, 'fn': fn, 'ws': _frame_ws_json(V)}))
    while True:
        cmd = s('wait', 'dbg', None)
        if cmd is None or cmd.startswith('\x00INTR') or cmd == 'quit':
            _DBG['quit'] = True
            _DBG['mode'] = None
            raise KeyboardInterrupt()
        if cmd.startswith('\x00'):
            continue
        if cmd.startswith('eval:'):
            saved = list(_LN)
            try:
                _dbg_eval(V, cmd[5:])
            except KeyboardInterrupt:
                raise
            except BaseException as e:
                txt, msg = _format_error(e)
                _EMIT[0]('err', txt)
            finally:
                _LN[:] = saved
            _flush_figs()
            _EMIT[0]('dbvars', _frame_ws_json(V))
            continue
        depth = len(_mframes())
        if cmd == 'cont':
            _DBG['mode'] = None
        elif cmd == 'step':
            _DBG['mode'] = 'step'; _DBG['depth'] = depth
        elif cmd == 'in':
            _DBG['mode'] = 'in'
        elif cmd == 'out':
            _DBG['mode'] = 'out'; _DBG['depth'] = depth
        return

def _dbg(V, L, F):
    _LN[1] = L
    _tick()
    m = _DBG['mode']
    if m is None:
        b = _DBG['bps'].get(F)
        if b is None or L not in b:
            return
        return _dbg_pause(V, L, F)
    if m == 'in':
        return _dbg_pause(V, L, F)
    d = len(_mframes())
    if (m == 'step' and d <= _DBG['depth']) or (m == 'out' and d < _DBG['depth']):
        return _dbg_pause(V, L, F)
    b = _DBG['bps'].get(F)
    if b is not None and L in b:
        return _dbg_pause(V, L, F)

_run_python_dbg0 = run_python
def run_python(src, context='script'):
    ok, err = _run_python_dbg0(src, context)
    if not ok and _DBG.get('quit'):
        _DBG['quit'] = False
        return True, ''
    return ok, err

_eval_hook_setup_dbg0 = eval_hook_setup
def eval_hook_setup(translate_cb):
    _TRANSLATE[0] = translate_cb
    return _eval_hook_setup_dbg0(translate_cb)

def _caller_V():
    """workspace dict of the innermost MATLAB frame (for input and keyboard)."""
    for f in _mframes():
        V = f.f_locals.get('V')
        if type(V) is dict:
            return V, f
    return _BASE, None

@bi('input')
def _b_input(prompt='', *a, nargout=1):
    s = _SYNC[0]
    if s is None:
        raise MError('Interactive input (input) needs the browser channel, which is not available here (open the site over https in a recent browser). Assign the value directly in your script instead.')
    _flush_figs()
    _EMIT[0]('inputreq', json.dumps({'prompt': _s(prompt) if prompt is not None else '', 'kind': 'input'}))
    r = s('wait', 'input', None)
    if r is None or r.startswith('\x00INTR'):
        raise KeyboardInterrupt()
    if a and _s(a[0]).lower() == 's':
        return r
    if not r.strip():
        return np.zeros((0, 0))
    V, _ = _caller_V()
    tmp = dict(V)
    try:
        _dbg_eval(tmp, 'mlwebinput__ = ' + r + ';')
    except MError as e:
        raise MError('Error in input: %s' % e)
    return tmp.get('mlwebinput__', np.zeros((0, 0)))

@bi('keyboard')
def _b_keyboard(nargout=0):
    if _SYNC[0] is None:
        raise MError('keyboard needs the browser channel, which is not available here.')
    V, f = _caller_V()
    _dbg_pause(V, _LN[1], (_LN[0] or 'command') + '.m')
    return None

_pause_dbg0 = _BI['pause']
@bi('pause')
def _b_pause_sync(t=None, nargout=0):
    s = _SYNC[0]
    if s is None:
        return _pause_dbg0(t, nargout=nargout)
    _flush_figs()
    if type(t) is str:
        return None                               # pause on / off / query
    if t is None:
        _EMIT[0]('inputreq', json.dumps({'prompt': '', 'kind': 'pause'}))
        r = s('wait', 'input', None)
        if r is None or r.startswith('\x00INTR'):
            raise KeyboardInterrupt()
        return None
    ms = max(0.0, float(_f(t))) * 1000
    if not np.isfinite(ms):
        ms = 1e12
    end = time.time() + ms / 1000
    while True:
        left = (end - time.time()) * 1000
        if left <= 0:
            break
        r = s('sleep', 'sleep', min(left, 60000))
        if r is not None and r.startswith('\x00INTR'):
            raise KeyboardInterrupt()
        if s('flag', 'intr', None) == '1':
            raise KeyboardInterrupt()
        if r is None:
            break
    return None

_DRAWT = [0.0]
@bi('drawnow', 'refresh')
def _b_drawnow_t(*a, nargout=0):
    t = time.time()
    lim = any(type(x) is str and x.lower() == 'limitrate' for x in a)
    if lim and t - _DRAWT[0] < 0.05:
        return None
    _DRAWT[0] = t
    _flush_figs()
    _tick()
    return None

@bi('animatedline')
def _b_animatedline(*a, nargout=1):
    args = list(a)
    x0, y0 = [], []
    if len(args) >= 2 and type(args[0]) is not str and type(args[1]) is not str:
        x0, y0 = list(_flat(args[0]).astype(float)), list(_flat(args[1]).astype(float)); args = args[2:]
    props = _nv(args)
    style = {}
    if 'color' in props:
        style['color'] = _color(props.pop('color'))
    if 'linestyle' in props:
        ls = _s(props.pop('linestyle'))
        style['dash'] = {'-': 'solid', '--': 'dash', ':': 'dot', '-.': 'dashdot', 'none': 'none'}.get(ls, 'solid')
    if 'marker' in props:
        style['marker'] = _s(props.pop('marker'))
    maxp = props.pop('maximumnumpoints', None)
    ax = _gca()
    h = _add_line(ax, np.array(x0), np.array(y0), style, props)
    tr = _HANDLES[h][1]
    tr['maxp'] = int(_f(maxp)) if maxp is not None else None
    _touch()
    return h

@bi('addpoints')
def _b_addpoints(h, x, y, z=None, nargout=0):
    ob = _HANDLES.get(float(_f(h)))
    if ob is None or ob[0] != 'tr':
        raise MError('Invalid animatedline handle.')
    tr = ob[1]
    xs = [float(v) for v in _flat(x)]; ys = [float(v) for v in _flat(y)]
    tr['x'] = list(tr.get('x') or []) + xs
    tr['y'] = list(tr.get('y') or []) + ys
    if tr.get('maxp'):
        tr['x'] = tr['x'][-tr['maxp']:]; tr['y'] = tr['y'][-tr['maxp']:]
    _DIRTY.update(_FIGS.keys())
    return None

@bi('clearpoints')
def _b_clearpoints(h, nargout=0):
    ob = _HANDLES.get(float(_f(h)))
    if ob is not None and ob[0] == 'tr':
        ob[1]['x'] = []; ob[1]['y'] = []
        _DIRTY.update(_FIGS.keys())
    return None

@bi('getpoints')
def _b_getpoints(h, nargout=2):
    ob = _HANDLES.get(float(_f(h)))
    tr = ob[1]
    return _r(np.array([tr.get('x') or []], dtype=float)), _r(np.array([tr.get('y') or []], dtype=float))

@bi('waitbar')
def _b_waitbar(x, *a, nargout=1):
    msg = next((_s(v) for v in a if type(v) is str), '')
    p = float(_f(x))
    bar = '#' * int(round(p * 30))
    _EMIT[0]('info', '[%-30s] %3d%%  %s\n' % (bar, int(round(p * 100)), msg))
    return 0.0

for _dbnm in ('dbcont', 'dbstep', 'dbquit', 'dbstop', 'dbclear', 'dbstatus', 'dbstack'):
    def _mkdbstub(nm):
        def f(*a, nargout=0):
            if nm == 'dbstack':
                fr = _mframes()
                lines = ['> In %s (line %s)' % (_LN[0], _LN[1])] if fr else []
                _out('\n'.join(lines) + ('\n' if lines else ''))
                return None
            raise MError("'%s' works at the K>> prompt or in the Command Window (breakpoints are set by clicking the editor's left margin)." % nm)
        return f
    _BI[_dbnm] = _mkdbstub(_dbnm)

_init_ns()


# =====================================================================================
# STRING ARRAYS ("double quotes"): class string with concatenation by +, element-wise
# comparison, string arrays from [ ], indexing (), {}, display, and the modern text functions.
# Built-in functions receive char / cellstr (converted at the call boundary) unless they know
# strings; text functions give strings back when a string went in, as in MATLAB.
# =====================================================================================
class MStr(object):
    __slots__ = ('a',)
    def __init__(self, a):
        self.a = a          # 2-D numpy object array of python str (None = <missing>)

def _S(txt):
    a = np.empty((1, 1), dtype=object)
    a[0, 0] = txt
    return MStr(a)

def _str_arr(items, shape):
    a = np.empty(shape, dtype=object)
    flat = list(items)
    for k, v in enumerate(flat):
        a.flat[k] = v
    return MStr(a)

def _num2s(x):
    """number -> text as MATLAB's string()/num2str does for a scalar"""
    if type(x) is bool or type(x) is np.bool_:
        return 'true' if x else 'false'
    if isinstance(x, complex):
        return _num2s(x.real) + ('+' if x.imag >= 0 else '-') + _num2s(abs(x.imag)) + 'i'
    v = float(x)
    if np.isnan(v):
        return 'NaN'
    if np.isinf(v):
        return 'Inf' if v > 0 else '-Inf'
    if v == int(v) and abs(v) < 1e15:
        return '%d' % int(v)
    d = int(math.floor(math.log10(abs(v)))) if v != 0 else 0
    n = max(d + 5, 5)
    return ('%.' + str(n) + 'g') % v

def _to_mstr(x):
    """convert any text-like or numeric value to a string array"""
    t = type(x)
    if t is MStr:
        return x
    if t is str:
        return _S(x)
    if t is MCell:
        out = np.empty(x.a.shape, dtype=object)
        for idx in np.ndindex(*x.a.shape):
            v = x.a[idx]
            if type(v) is str:
                out[idx] = v
            elif type(v) is MStr and v.a.size == 1:
                out[idx] = v.a.flat[0]
            elif type(v) is np.ndarray and v.size == 0:
                out[idx] = ''
            else:
                try:
                    out[idx] = _num2s(_f(v))
                except Exception:
                    raise MError('Unable to convert the cell element to a string: all elements must be text or scalars.')
        if out.ndim != 2:
            out = out.reshape(1, -1)
        return MStr(out)
    if t is float or t is int or t is bool or t is complex or isinstance(x, (np.floating, np.integer, np.bool_)):
        return _S(_num2s(x))
    if t is np.ndarray:
        if x.dtype.kind in 'US':
            return _S(str(x))
        A = x if x.ndim == 2 else x.reshape(1, -1)
        out = np.empty(A.shape, dtype=object)
        for idx in np.ndindex(*A.shape):
            out[idx] = _num2s(A[idx])
        return MStr(out)
    if type(x).__name__ in ('MDatetime', 'MDuration', 'MCalDur'):
        c = _BI['char'](x)
        return _S(c) if type(c) is str else _to_mstr(c)
    raise MError('Conversion to string from %s is not possible.' % _class(x))

def _mstr_cell(s):
    """string array -> cellstr (same shape); <missing> -> ''"""
    c = np.empty(s.a.shape, dtype=object)
    for idx in np.ndindex(*s.a.shape):
        v = s.a[idx]
        c[idx] = '' if v is None else v
    return MCell(c)

def _arg_plain(x):
    """argument for a built-in that does not know strings: scalar -> char, array -> cellstr"""
    if type(x) is MStr:
        if x.a.size == 1:
            v = x.a.flat[0]
            return '' if v is None else v
        return _mstr_cell(x)
    if type(x) is MCell and x.a.size and any(type(v) is MStr for v in x.a.flat):
        c = np.empty(x.a.shape, dtype=object)
        for idx in np.ndindex(*x.a.shape):
            c[idx] = _arg_plain(x.a[idx])
        return MCell(c)
    return x

def _back_str(r):
    """result of a text function -> string (char -> scalar, cellstr -> array)"""
    if type(r) is str:
        return _S(r)
    if type(r) is MCell and all(type(v) is str for v in r.a.flat):
        return _to_mstr(r)
    return r

# built-ins that take strings as they are
_STR_RAW = set('''string strings isstring isStringScalar class isa numel size length isempty ndims strlength join split compose
char cellstr double struct cell disp display isequal isequaln horzcat vertcat cat repmat reshape transpose ctranspose fliplr flipud rot90
sort unique ismember convertStringsToChars convertCharsToStrings iscellstr ischar isnumeric islogical isfloat isreal iscell isstruct
isobject ismissing missing fieldnames setfield getfield jsonencode strings newline squeeze permute circshift flip numArgumentsFromSubscript
containers.Map num2cell cellfun arrayfun table array2table cell2table splitlines strjoin plus eq ne lt gt le ge isrow iscolumn isvector isscalar
startsWith endsWith contains count replace erase strip pad reverse extractBefore extractAfter extractBetween insertAfter insertBefore upper lower
strtrim strrep strcat sprintf compose regexprep matches deblank'''.split())
# text built-ins that give a string back when a string went in
_STR_BACK = set('''upper lower strtrim strrep regexprep sprintf strcat strjoin deblank replace erase strip pad reverse extractBefore extractAfter
extractBetween insertAfter insertBefore'''.split())
# fprintf-like: string arrays expand into one argument per element
_STR_EXPAND = set('fprintf sprintf error warning disp_str num2str assert'.split())

def _has_mstr(args):
    for x in args:
        if type(x) is MStr:
            return True
        if type(x) is MCell and x.a.size < 64 and any(type(v) is MStr for v in x.a.flat):
            return True
    return False

_call_str0 = _call
def _call(name, args, nargout=1):
    if type(args) is list and args and _has_mstr(args):
        f = _BI.get(name)
        if f is not None and _lookup(name) is f and name not in _STR_RAW:
            plain = []
            for x in args:
                if name in _STR_EXPAND and type(x) is MStr and x.a.size > 1:
                    plain.extend('' if v is None else v for v in x.a.ravel(order='F'))
                else:
                    plain.append(_arg_plain(x))
            r = f(*plain, nargout=nargout)
            if name in _STR_BACK:
                if type(r) is tuple:
                    return (_back_str(r[0]),) + tuple(r[1:])
                return _back_str(r)
            return r
    return _call_str0(name, args, nargout)

# ---- core type hooks
_shape_str0 = _shape
def _shape(x):
    if type(x) is MStr:
        return x.a.shape
    return _shape_str0(x)

_class_str0 = _class
def _class(x):
    if type(x) is MStr:
        return 'string'
    return _class_str0(x)

_cp_str0 = _cp
def _cp(x):
    if type(x) is MStr:
        return MStr(x.a.copy())
    return _cp_str0(x)

def _qs(v):
    return '<missing>' if v is None else '"' + v + '"'

def _str_rows(s, indent='    '):
    a = s.a
    cols = [[_qs(a[i, j]) for i in range(a.shape[0])] for j in range(a.shape[1])]
    w = [max(len(x) for x in c) if c else 0 for c in cols]
    lines = []
    for i in range(a.shape[0]):
        lines.append(indent + '    '.join(cols[j][i].ljust(w[j]) for j in range(a.shape[1])).rstrip())
    return '\n'.join(lines)

_dispstr_str0 = _dispstr
def _dispstr(name, x):
    if type(x) is MStr:
        if x.a.size == 1:
            return '%s = \n\n    %s\n\n' % (name, _qs(x.a.flat[0]))
        if x.a.size == 0:
            return '%s = \n\n  %d×%d empty string array\n\n' % (name, x.a.shape[0], x.a.shape[1])
        return '%s = \n\n  %d×%d string array\n\n%s\n\n' % (name, x.a.shape[0], x.a.shape[1], _str_rows(x))
    return _dispstr_str0(name, x)

_summ_str0 = _summ
def _summ(v, inner=False):
    if type(v) is MStr:
        if v.a.size == 1:
            return _qs(v.a.flat[0])
        return '%d×%d string' % v.a.shape
    return _summ_str0(v, inner)

_ws_value_str0 = _ws_value
def _ws_value(v):
    if type(v) is MStr:
        return _qs(v.a.flat[0]) if v.a.size == 1 else '%d×%d string' % v.a.shape
    return _ws_value_str0(v)

_disp_str0 = _BI['disp']
@bi('disp')
def _b_disp_s(x, nargout=0):
    if type(x) is MStr:
        if x.a.size == 1:
            _out(('<missing>' if x.a.flat[0] is None else x.a.flat[0]) + '\n')
        else:
            _out(_str_rows(x) + '\n')
        return None
    return _disp_str0(x, nargout=nargout)

_t_str0 = _t
def _t(x):
    if type(x) is MStr:
        raise MError('Conversion to logical from string is not possible.')
    return _t_str0(x)

# ---- operators
def _str_binop(a, b, fn):
    A, B = _to_mstr(a), _to_mstr(b)
    try:
        sa, sb = np.broadcast_arrays(A.a, B.a)
    except ValueError:
        raise _err_sizes(a, b)
    out = np.empty(sa.shape, dtype=object)
    for idx in np.ndindex(*sa.shape):
        out[idx] = fn(sa[idx], sb[idx])
    return out

_plus_str0 = _plus
def _plus(a, b):
    if type(a) is MStr or type(b) is MStr:
        if (type(a) is MCell) or (type(b) is MCell):
            raise MError("Operator '+' is not supported for operands of type 'cell'.")
        return MStr(_str_binop(a, b, lambda x, y: None if x is None or y is None else x + y))
    return _plus_str0(a, b)

def _str_cmpop(opname, pyop):
    base = globals()[opname]
    def w(a, b):
        if type(a) is MStr or type(b) is MStr:
            if type(a) is MCell or type(b) is MCell:
                a = _to_mstr(a) if type(a) is MCell else a
                b = _to_mstr(b) if type(b) is MCell else b
            r = _str_binop(a, b, lambda x, y: False if (x is None or y is None) else pyop(x, y))
            r = r.astype(bool)
            return bool(r.flat[0]) if r.size == 1 else _r(r)
        return base(a, b)
    globals()[opname] = w
for _on, _po in (('_eq', _op.eq), ('_ne', _op.ne), ('_lt', _op.lt), ('_le', _op.le), ('_gt', _op.gt), ('_ge', _op.ge)):
    _str_cmpop(_on, _po)

def _cat_str(items, axis):
    parts = []
    for x in items:
        if type(x) is np.ndarray and x.size == 0:
            continue
        if type(x) is str and x == '' and False:
            continue
        parts.append(_to_mstr(x).a)
    if not parts:
        return MStr(np.empty((0, 0), dtype=object))
    try:
        return MStr(np.concatenate(parts, axis=axis))
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')

_hcat_str0 = _hcat
def _hcat(items):
    if any(type(x) is MStr for x in items):
        return _cat_str(items, 1)
    return _hcat_str0(items)

_vcat_str0 = _vcat
def _vcat(items):
    if any(type(x) is MStr for x in items):
        return _cat_str(items, 0)
    return _vcat_str0(items)

# ---- indexing and assignment
_idx_str0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MStr:
        if callable(args) and type(args) is not list:
            args = args(A)
        r = _aidx(A.a, args)
        if r.ndim != 2:
            r = r.reshape(1, -1) if r.ndim < 2 else r.reshape(r.shape[0], -1)
        return MStr(r)
    return _idx_str0(A, args, nargout)

_bix_str0 = _bix
def _bix(C, args):
    if type(C) is MStr:
        if callable(args) and type(args) is not list:
            args = args(C)
        r = _aidx(C.a, args)
        if r.size != 1:
            raise MError('Expected one output from a curly brace indexing expression, but there were %d results.' % r.size)
        v = r.flat[0]
        return '' if v is None else v
    return _bix_str0(C, args)

def _cell_to_mstr(c):
    out = np.empty(c.a.shape, dtype=object)
    for idx in np.ndindex(*c.a.shape):
        v = c.a[idx]
        if type(v) is str:
            out[idx] = v
        elif type(v) is MStr and v.a.size == 1:
            out[idx] = v.a.flat[0]
        elif type(v) is np.ndarray and v.size == 0:
            out[idx] = None
        else:
            out[idx] = _to_mstr(v).a.flat[0]
    if out.ndim != 2:
        out = out.reshape(1, -1)
    return MStr(out)

_setv_str0 = _setv
def _setv(cur, own, path, rhs):
    if type(cur) is MStr and path and path[0][0] in ('()', '{}') and len(path) == 1:
        kind = path[0][0]
        if kind == '()':
            if type(rhs) is np.ndarray and rhs.size == 0:
                rc = MCell(np.empty((0, 0), dtype=object))      # deletion s(k) = []
            else:
                rc = _mstr_cell(_to_mstr(rhs))
                rc = MCell(np.array(rc.a, dtype=object))
                for idx in np.ndindex(*rc.a.shape):
                    v = _to_mstr(rhs).a[idx] if type(rhs) is MStr else rc.a[idx]
                    rc.a[idx] = v
        else:
            rc = rhs if type(rhs) is str else ('' if (type(rhs) is np.ndarray and rhs.size == 0) else _to_mstr(rhs).a.flat[0])
        c = _setv_str0(MCell(cur.a.copy()), True, path, rc)
        return _cell_to_mstr(c)
    if cur is None and path and path[0][0] in ('()',) and len(path) == 1 and type(rhs) is MStr:
        c = _setv_str0(None, True, path, MCell(rhs.a.copy()))
        return _cell_to_mstr(c) if type(c) is MCell else c
    return _setv_str0(cur, own, path, rhs)

_for_str0 = _for
def _for(v):
    if type(v) is MStr:
        return [MStr(v.a[:, j:j + 1]) for j in range(v.a.shape[1])]
    return _for_str0(v)

_sw_str0 = _sw
def _sw(v, c):
    if type(v) is MStr:
        v = _arg_plain(v) if v.a.size == 1 else v
    if type(c) is MStr:
        return any(_sw(v, x) for x in ([] if c.a.size == 0 else [('' if e is None else e) for e in c.a.flat]))
    if type(c) is MCell and any(type(x) is MStr for x in c.a.flat):
        c = MCell(np.array([_arg_plain(x) for x in c.a.flat], dtype=object).reshape(c.a.shape))
    return _sw_str0(v, c)

_fld_str0 = _fld
def _fld(S, name):
    if type(name) is MStr:
        name = _arg_plain(name)
    return _fld_str0(S, name)

_s_str0 = _s
def _s(x):
    if type(x) is MStr:
        if x.a.size == 1:
            return '' if x.a.flat[0] is None else x.a.flat[0]
        raise MError('Expected a string scalar or character vector.')
    return _s_str0(x)

# ---- string-aware built-ins
@bi('string')
def _b_string(x=None, *a, nargout=1):
    if x is None:
        return _S('')
    return _to_mstr(x)

@bi('strings')
def _b_strings(*a, nargout=1):
    if not a:
        return _S('')
    dims = [int(v) for v in _flat(a[0])] if len(a) == 1 else [int(_f(v)) for v in a]
    if len(dims) == 1:
        dims = dims * 2
    out = np.empty(tuple(dims[:2]), dtype=object)
    out[...] = ''
    return MStr(out)

@bi('isstring')
def _b_isstring(x, nargout=1):
    return type(x) is MStr

@bi('isStringScalar')
def _b_isstringscalar(x, nargout=1):
    return type(x) is MStr and x.a.size == 1

@bi('strlength')
def _b_strlength(x, nargout=1):
    if type(x) is str:
        return float(len(x))
    s = _to_mstr(x) if type(x) is not MStr else x
    out = np.array([[np.nan if v is None else float(len(v)) for v in row] for row in s.a]) if s.a.size else np.zeros(s.a.shape)
    return _r(out) if out.size != 1 else float(out.flat[0])

def _elementwise_text(x, fn, keep_string=True):
    """apply fn(str)->value to char / cellstr / string"""
    if type(x) is str:
        return fn(x)
    if type(x) is MStr:
        vals = np.empty(x.a.shape, dtype=object)
        for idx in np.ndindex(*x.a.shape):
            vals[idx] = None if x.a[idx] is None else fn(x.a[idx])
        if all(type(v) is str or v is None for v in vals.flat):
            return MStr(vals)
        if vals.size == 1:
            return vals.flat[0]
        return _r(np.array(vals.tolist(), dtype=float if all(type(v) in (float, int) for v in vals.flat) else bool))
    if type(x) is MCell:
        vals = np.empty(x.a.shape, dtype=object)
        for idx in np.ndindex(*x.a.shape):
            vals[idx] = fn(_s(x.a[idx]))
        if all(type(v) is str for v in vals.flat):
            return MCell(vals)
        return _r(np.array(vals.tolist(), dtype=float if all(type(v) in (float, int) for v in vals.flat) else bool))
    return fn(_s(x))

def _textfn(name, fn):
    _BI[name] = lambda x, *a, nargout=1: _elementwise_text(x, lambda s_: fn(s_, *a))

def _pat_list(p):
    if type(p) is MStr:
        return ['' if v is None else v for v in p.a.flat]
    if type(p) is MCell:
        return [_s(v) for v in p.a.flat]
    return [_s(p)]

def _ignorecase(a):
    for i in range(len(a) - 1):
        if type(a[i]) in (str, MStr) and _s(a[i]).lower() == 'ignorecase':
            return _t(a[i + 1])
    return False

_textfn('startsWith', lambda s_, p, *a: any((s_.lower().startswith(q.lower()) if _ignorecase(a) else s_.startswith(q)) for q in _pat_list(p)))
_textfn('endsWith', lambda s_, p, *a: any((s_.lower().endswith(q.lower()) if _ignorecase(a) else s_.endswith(q)) for q in _pat_list(p)))
_textfn('contains', lambda s_, p, *a: any(((q.lower() in s_.lower()) if _ignorecase(a) else (q in s_)) for q in _pat_list(p)))
_textfn('count', lambda s_, p, *a: float(sum(s_.count(q) for q in _pat_list(p))))
_textfn('erase', lambda s_, p, *a: _erase(s_, _pat_list(p)))
_textfn('reverse', lambda s_, *a: s_[::-1])
_textfn('upper', lambda s_, *a: s_.upper())
_textfn('lower', lambda s_, *a: s_.lower())
_textfn('strtrim', lambda s_, *a: s_.strip(' \t\n\r\x0b\x0c\x00'))
_textfn('deblank', lambda s_, *a: s_.rstrip(' \t\n\r\x0b\x0c\x00'))

def _erase(s_, pats):
    for q in pats:
        if q:
            s_ = s_.replace(q, '')
    return s_

@bi('replace')
def _b_replace(x, old, new, nargout=1):
    olds = _pat_list(old); news = _pat_list(new)
    if len(news) == 1:
        news = news * len(olds)
    def f(s_):
        for o, n in zip(olds, news):
            s_ = s_.replace(o, n)
        return s_
    return _elementwise_text(x, f)

@bi('strip')
def _b_strip(x, side='both', ch=None, nargout=1):
    sd = _s(side).lower() if type(side) in (str, MStr) and _s(side).lower() in ('both', 'left', 'right') else 'both'
    chars = _s(ch) if ch is not None else (_s(side) if type(side) in (str, MStr) and _s(side).lower() not in ('both', 'left', 'right') else None)
    def f(s_):
        if sd == 'left':
            return s_.lstrip(chars) if chars else s_.lstrip()
        if sd == 'right':
            return s_.rstrip(chars) if chars else s_.rstrip()
        return s_.strip(chars) if chars else s_.strip()
    return _elementwise_text(x, f)

@bi('pad')
def _b_pad(x, *a, nargout=1):
    n = None; side = 'right'; ch = ' '
    for v in a:
        if type(v) in (str, MStr):
            t = _s(v)
            if t.lower() in ('left', 'right', 'both'):
                side = t.lower()
            else:
                ch = t
        else:
            n = int(_f(v))
    if n is None:
        L = [len(v) for v in (x.a.flat if type(x) is MStr else (x.a.flat if type(x) is MCell else [_s(x)])) if v is not None]
        n = max(L) if L else 0
    def f(s_):
        k = max(n - len(s_), 0)
        if side == 'left':
            return ch * k + s_
        if side == 'both':
            return ch * (k // 2) + s_ + ch * (k - k // 2)
        return s_ + ch * k
    return _elementwise_text(x, f)

def _pos_or_pat(s_, p, after):
    if type(p) in (float, int) or (type(p) is np.ndarray and p.dtype.kind == 'f'):
        k = int(_f(p))
        return k if after else k - 1
    q = _s(p)
    j = s_.find(q)
    if j < 0:
        return None
    return j + len(q) if after else j

@bi('extractBefore')
def _b_extractBefore(x, p, nargout=1):
    def f(s_):
        j = _pos_or_pat(s_, p, False)
        return None if j is None else s_[:j]
    return _elementwise_text(x, lambda s_: f(s_) if f(s_) is not None else '')

@bi('extractAfter')
def _b_extractAfter(x, p, nargout=1):
    def f(s_):
        j = _pos_or_pat(s_, p, True)
        return '' if j is None else s_[j:]
    return _elementwise_text(x, f)

@bi('extractBetween')
def _b_extractBetween(x, p1, p2, *a, nargout=1):
    def f(s_):
        if type(p1) in (float, int):
            return s_[int(_f(p1)) - 1:int(_f(p2))]
        q1, q2 = _s(p1), _s(p2)
        i = s_.find(q1)
        if i < 0:
            return ''
        i += len(q1)
        j = s_.find(q2, i)
        return '' if j < 0 else s_[i:j]
    return _elementwise_text(x, f)

@bi('insertAfter')
def _b_insertAfter(x, p, new, nargout=1):
    def f(s_):
        j = _pos_or_pat(s_, p, True)
        return s_ if j is None else s_[:j] + _s(new) + s_[j:]
    return _elementwise_text(x, f)

@bi('insertBefore')
def _b_insertBefore(x, p, new, nargout=1):
    def f(s_):
        j = _pos_or_pat(s_, p, False)
        return s_ if j is None else s_[:j] + _s(new) + s_[j:]
    return _elementwise_text(x, f)

@bi('split')
def _b_split(x, delim=None, *a, nargout=1):
    ds = _pat_list(delim) if delim is not None else None
    def parts(s_):
        if ds is None:
            return s_.split()
        pat = '|'.join(re.escape(d) for d in sorted(ds, key=len, reverse=True))
        return re.split(pat, s_)
    if type(x) is MStr and x.a.size == 1 or type(x) is str:
        p = parts(_s(x))
        out = np.empty((len(p), 1), dtype=object)
        for i, v in enumerate(p):
            out[i, 0] = v
        return MStr(out) if type(x) is MStr else MCell(out)
    items = [_s(v) for v in (x.a.flat if type(x) in (MStr, MCell) else [x])]
    P = [parts(v) for v in items]
    if len(set(len(p) for p in P)) != 1:
        raise MError('Element %d of the text contains a different number of delimiters.' % 1)
    out = np.empty((len(P), len(P[0])), dtype=object)
    for i, p in enumerate(P):
        for j, v in enumerate(p):
            out[i, j] = v
    return MStr(out) if type(x) is MStr else MCell(out)

@bi('splitlines')
def _b_splitlines(x, nargout=1):
    p = re.split(r'\r\n|\n|\r', _s(x))
    out = np.empty((len(p), 1), dtype=object)
    for i, v in enumerate(p):
        out[i, 0] = v
    return MStr(out) if type(x) is MStr else MCell(out)

@bi('join')
def _b_join(x, delim=' ', *a, nargout=1):
    if type(x) in (str,):
        return x
    s = x if type(x) is MStr else _to_mstr(x)
    d = _s(delim)
    if s.a.ndim == 2 and s.a.shape[0] > 1 and s.a.shape[1] > 1:
        out = np.empty((s.a.shape[0], 1), dtype=object)
        for i in range(s.a.shape[0]):
            out[i, 0] = d.join('' if v is None else v for v in s.a[i])
        return MStr(out)
    r = d.join('' if v is None else v for v in s.a.ravel(order='F'))
    return _S(r) if type(x) is MStr else r

@bi('compose')
def _b_compose(fmt, *a, nargout=1):
    f = _s(fmt)
    if not a:
        return _S(_BI['sprintf'](f))
    cols = [np.asarray(_n(v), dtype=float).reshape(-1, 1) if type(v) not in (str, MStr, MCell) else None for v in a]
    if any(c is None for c in cols):
        return _S(_BI['sprintf'](f, *[_arg_plain(v) for v in a]))
    A = np.hstack([np.asarray(_n(v), dtype=float).reshape(-1, 1) if np.asarray(_n(v)).size > 1 or True else None for v in a]) if len(a) > 1 else np.asarray(_n(a[0]), dtype=float)
    if A.ndim == 1:
        A = A.reshape(1, -1)
    rows = A.shape[0]
    out = np.empty((rows, 1), dtype=object)
    for i in range(rows):
        out[i, 0] = _BI['sprintf'](f, *[float(v) for v in A[i]])
    return MStr(out)

@bi('newline')
def _b_newline(nargout=1):
    return '\n'

@bi('convertStringsToChars')
def _b_cs2c(*a, nargout=1):
    r = [_arg_plain(x) for x in a]
    return tuple(r[:max(nargout, 1)]) if nargout > 1 else r[0]

@bi('convertCharsToStrings')
def _b_cc2s(*a, nargout=1):
    r = [_to_mstr(x) if type(x) in (str, MCell) else x for x in a]
    return tuple(r[:max(nargout, 1)]) if nargout > 1 else r[0]

def _raw_wrap(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if any(type(x) is MStr for x in a):
            return fn(base, *a, nargout=nargout)
        if base is None:
            raise MError("Undefined function '%s'." % name)
        return base(*a, nargout=nargout)
    _BI[name] = w

_raw_wrap('char', lambda b, x, *a, nargout=1: _arg_plain(x) if x.a.size == 1 else _char_rows([('' if v is None else v) for v in x.a.ravel(order='F')]))
_raw_wrap('cellstr', lambda b, x, nargout=1: _mstr_cell(x))
_raw_wrap('double', lambda b, x, nargout=1: _elementwise_double(x))
_raw_wrap('numel', lambda b, x, *a, nargout=1: float(x.a.size))
_raw_wrap('length', lambda b, x, nargout=1: float(max(x.a.shape) if x.a.size else 0))
_raw_wrap('isempty', lambda b, x, nargout=1: x.a.size == 0)
_raw_wrap('ndims', lambda b, x, nargout=1: 2.0)
_raw_wrap('ischar', lambda b, x, nargout=1: False)
_raw_wrap('iscellstr', lambda b, x, nargout=1: False)
_raw_wrap('isnumeric', lambda b, x, nargout=1: False)
_raw_wrap('ismissing', lambda b, x, *a, nargout=1: _r(np.vectorize(lambda v: v is None, otypes=[bool])(x.a)) if x.a.size != 1 else x.a.flat[0] is None)
_raw_wrap('strjoin', lambda b, x, d=' ', nargout=1: _S(_s(d).join('' if v is None else v for v in x.a.ravel(order='F'))))
_raw_wrap('strcat', lambda b, *a, nargout=1: _strcat_s(a))
_raw_wrap('sprintf', lambda b, fmt, *a, nargout=1: _S(b(_s(fmt) if type(fmt) is MStr else fmt, *_expand_plain(a))) if type(fmt) is MStr else b(fmt, *_expand_plain(a)))
_raw_wrap('regexprep', lambda b, *a, nargout=1: _back_str(b(*[_arg_plain(x) for x in a])) if type(a[0]) is MStr else b(*[_arg_plain(x) for x in a]))
_raw_wrap('matches', lambda b, x, p, *a, nargout=1: _elementwise_text(x, lambda s_: any(s_ == q for q in _pat_list(p))))
_raw_wrap('repmat', lambda b, x, *a, nargout=1: MStr(np.tile(x.a, tuple([int(_f(v)) for v in (a if len(a) > 1 else (list(_flat(a[0])) if np.asarray(_n(a[0])).size > 1 else [a[0], a[0]]))][:2]))))
_raw_wrap('reshape', lambda b, x, *a, nargout=1: MStr(x.a.reshape(tuple(int(_f(v)) for v in (a if len(a) > 1 else _flat(a[0]))), order='F')))
_raw_wrap('transpose', lambda b, x, nargout=1: MStr(x.a.T.copy()))
_raw_wrap('ctranspose', lambda b, x, nargout=1: MStr(x.a.T.copy()))
_raw_wrap('fliplr', lambda b, x, nargout=1: MStr(x.a[:, ::-1].copy()))
_raw_wrap('flipud', lambda b, x, nargout=1: MStr(x.a[::-1, :].copy()))
_raw_wrap('isequal', lambda b, *a, nargout=1: all(_str_same(a[0], y) for y in a[1:]))
_raw_wrap('isequaln', lambda b, *a, nargout=1: all(_str_same(a[0], y) for y in a[1:]))
_raw_wrap('ismember', lambda b, x, s, *a, nargout=1: b(_arg_plain(x), _arg_plain(s) if type(s) is not MStr or s.a.size > 1 else MCell(np.array([[_arg_plain(s)]], dtype=object)), *a, nargout=nargout))
_raw_wrap('unique', lambda b, x, *a, nargout=1: _back_tuple(b(_mstr_cell(x), *a, nargout=nargout), x))
_raw_wrap('sort', lambda b, x, *a, nargout=1: _back_tuple(b(_mstr_cell(x), *a, nargout=nargout), x))
_raw_wrap('jsonencode', lambda b, x, *a, nargout=1: b(_arg_plain(x), *a, nargout=nargout))
_raw_wrap('num2cell', lambda b, x, nargout=1: MCell(np.vectorize(lambda v: _S(v), otypes=[object])(x.a)))
_raw_wrap('cellfun', lambda b, f, *a, nargout=1: b(f, *[_mstr_cell(x) if type(x) is MStr else x for x in a], nargout=nargout))

def _back_tuple(r, x):
    if type(r) is tuple:
        first = _to_mstr(r[0]) if type(r[0]) is MCell else r[0]
        if type(first) is MStr and x.a.shape[0] == 1 and first.a.shape[1] == 1 and first.a.size > 1:
            first = MStr(first.a.T)
        return (first,) + tuple(r[1:])
    out = _to_mstr(r) if type(r) is MCell else r
    if type(out) is MStr and x.a.shape[0] == 1 and out.a.shape[1] == 1 and out.a.size > 1:
        out = MStr(out.a.T)
    return out

def _expand_plain(a):
    out = []
    for x in a:
        if type(x) is MStr:
            out.extend('' if v is None else v for v in x.a.ravel(order='F'))
        else:
            out.append(_arg_plain(x))
    return out

def _strcat_s(a):
    res = None
    for x in a:
        m = _to_mstr(x) if type(x) is not MStr else x
        res = m if res is None else _plus(res, m)
    return res

def _char_rows(items):
    w = max((len(v) for v in items), default=0)
    if len(items) == 1:
        return items[0]
    raise MError('Multi-row character arrays are not supported in this simulator: use a string array or a cell array of character vectors.')

def _elementwise_double(x):
    out = np.empty(x.a.shape)
    for idx in np.ndindex(*x.a.shape):
        v = x.a[idx]
        try:
            out[idx] = float(v.strip()) if v is not None and v.strip() else np.nan
        except ValueError:
            out[idx] = _f(_BI['str2double'](v))
    return float(out.flat[0]) if out.size == 1 else _r(out)

def _str_same(a, b):
    if type(a) is MStr or type(b) is MStr:
        try:
            A, B = _to_mstr(a), _to_mstr(b)
        except MError:
            return False
        return A.a.shape == B.a.shape and all(x == y for x, y in zip(A.a.flat, B.a.flat))
    return bool(_BI['isequal'](a, b))

_isa_str0 = _BI['isa']
@bi('isa')
def _b_isa_s(x, c, nargout=1):
    if type(x) is MStr:
        return _s(c) == 'string'
    return _isa_str0(x, _arg_plain(c), nargout=nargout)

_size_str0 = _BI['size']
@bi('size')
def _b_size_s(x, *a, nargout=1):
    if type(x) is MStr:
        return _size_str0(np.empty(x.a.shape), *a, nargout=nargout)
    return _size_str0(x, *a, nargout=nargout)

_init_ns()
_NS['MStr'] = MStr

_csl_str0 = _csl
def _csl(C, args):
    if type(C) is MStr:
        if callable(args) and type(args) is not list:
            args = args(C)
        r = _aidx(C.a, args)
        return ['' if v is None else v for v in r.ravel(order='F')]
    return _csl_str0(C, args)
_init_ns()
_NS['MStr'] = MStr

_assign_val_str0 = _assign_val
def _assign_val(A, args, rhs, own):
    tA = type(A)
    if tA is MStr or (type(rhs) is MStr and (A is None or (tA is np.ndarray and A.size == 0))):
        base = A if tA is MStr else MStr(np.empty((0, 0), dtype=object))
        return _setv(base, True, [('()', args)], rhs)
    return _assign_val_str0(A, args, rhs, own)
_init_ns()
_NS['MStr'] = MStr

for _trn in ('_ctr', '_tr'):
    def _mktr_s(base):
        def w(a):
            if type(a) is MStr:
                return MStr(a.a.T.copy())
            if type(a).__name__ == 'MInt':
                return type(a)(a.a.T.copy(), a.cls)
            return base(a)
        return w
    globals()[_trn] = _mktr_s(globals()[_trn])
_init_ns()
_NS['MStr'] = MStr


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

def _to_int(x, cls):
    lo, hi, dt = _INTR[cls]
    if type(x) is MInt:
        X = x.a.astype(float) if x.cls != cls else x.a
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
    return x.a.astype(float)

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
    return type(x) is MInt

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

@bi('bitshift')
def _b_bitshift(a, k, nargout=1):
    cls = a.cls if type(a) is MInt else None
    A = (a.a if cls else np.asarray(_n(a), float)).astype(np.int64)
    K = np.asarray(_n(k), float).astype(np.int64)
    r = np.where(K >= 0, A << np.abs(K), A >> np.abs(K))
    return _to_int(r.astype(float), cls) if cls else _r(r.astype(float))

@bi('bitcmp')
def _b_bitcmp(a, nargout=1):
    if type(a) is not MInt:
        raise MError('bitcmp needs an integer input in this simulator.')
    return MInt(np.invert(a.a), a.cls)

@bi('bitget')
def _b_bitget(a, bit, nargout=1):
    A = (a.a if type(a) is MInt else np.asarray(_n(a), float)).astype(np.int64)
    B = np.asarray(_n(bit), float).astype(np.int64)
    return _r(((A >> (B - 1)) & 1).astype(float))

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
    return MInt(r.copy(), c) if c in _INTR else _r(r.astype(float))

# ---- type hooks
_n_int0 = _n
def _n(x):
    if type(x) is MInt:
        return x.a.astype(float)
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
        return x.a.astype(float)
    return _arr_int0(x)

_na_int0 = _na
def _na(x):
    if type(x) is MInt:
        return x.a.astype(float)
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
            if scalar_only and type(a) is MInt and type(b) is MInt and a.a.size > 1 and b.a.size > 1:
                raise MError('MTIMES (*) is not fully supported for integer classes. At least one argument must be scalar.')
            A = _n(a) if type(a) is MInt else a
            B = _n(b) if type(b) is MInt else b
            return _to_int(base(A, B), cls)
        return base(a, b)
    globals()[opname] = w
for _iop, _iso in (('_plus', False), ('_minus', False), ('_times', False), ('_rdiv', False), ('_ldiv', False), ('_pow', False),
                   ('_mtimes', True), ('_mrdiv', True), ('_mldiv', True), ('_mpow', True)):
    _int_binop(_iop, _iso)

def _int_cmp(opname):
    base = globals()[opname]
    def w(a, b):
        if type(a) is MInt or type(b) is MInt:
            return base(_n(a) if type(a) is MInt else a, _n(b) if type(b) is MInt else b)
        return base(a, b)
    globals()[opname] = w
for _icm in ('_eq', '_ne', '_lt', '_le', '_gt', '_ge'):
    _int_cmp(_icm)

_neg_int0 = _neg
def _neg(a):
    if type(a) is MInt:
        return _to_int(-a.a.astype(float), a.cls)
    return _neg_int0(a)

def _int_cat(items, axis):
    cls = next(x.cls for x in items if type(x) is MInt)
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
        r = _assign_val_int0(A.a.astype(float), args, R, True)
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
    if type(x) is MInt:
        _out(_int_str(x) + '\n')
        return None
    return _disp_int0(x, nargout=nargout)

# built-ins: integers go in as doubles; these give the integer class back
_INT_KEEP = set('sum cumsum prod cumprod min max abs sort unique reshape repmat transpose ctranspose fliplr flipud circshift diff mod rem round floor ceil fix sign squeeze permute cat horzcat vertcat cummax cummin'.split())
_INT_RAW = set('class isa isinteger isnumeric isfloat isreal intmax intmin idivide bitand bitor bitxor bitshift bitcmp bitget cast typecast int8 uint8 int16 uint16 int32 uint32 int64 uint64 disp display double single numel size length isempty ndims'.split())

_call_int0 = _call
def _call(name, args, nargout=1):
    if type(args) is list and args and any(type(x) is MInt for x in args):
        f = _BI.get(name)
        if f is not None and _lookup(name) is f and name not in _INT_RAW:
            cls = next(x.cls for x in args if type(x) is MInt)
            plain = [_n(x) if type(x) is MInt else x for x in args]
            r = f(*plain, nargout=nargout)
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
_int_raw('double', lambda x, nargout=1: _r(x.a.astype(float)))
_int_raw('single', lambda x, nargout=1: _r(x.a.astype(float)))
_int_raw('isnumeric', lambda x, nargout=1: True)
_int_raw('isfloat', lambda x, nargout=1: False)
_int_raw('isreal', lambda x, nargout=1: True)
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


# =====================================================================================
# CONTROL SYSTEM TOOLBOX (subset): tf, zpk, ss, algebra (+ - * / ^, feedback, series, parallel),
# step, impulse, lsim, initial, bode, nyquist, margin, rlocus, pole, zero, dcgain, damp, stepinfo,
# c2d, d2c, ctrb, obsv, lqr, dlqr, care, dare, place, isstable, minreal
# Internally every system is state space (A, B, C, D, Ts); transfer-function and zero-pole-gain
# forms are kept for display. SISO algebra works on polynomials exactly.
# =====================================================================================
class MLTI(object):
    __slots__ = ('kind', 'num', 'den', 'A', 'B', 'C', 'D', 'Ts', 'var')
    def __init__(self, kind, Ts=0.0):
        self.kind = kind    # 'tf', 'ss', 'zpk'
        self.Ts = Ts
        self.num = self.den = None
        self.A = self.B = self.C = self.D = None
        self.var = 'z' if Ts else 's'

def _sig():
    import scipy.signal as ss_
    return ss_

def _poly(x):
    v = np.asarray(_n(x), dtype=float).ravel()
    v = np.trim_zeros(v, 'f')
    return v if v.size else np.zeros(1)

def _lti_tf(num, den, Ts=0.0):
    s = MLTI('tf', Ts)
    n, d = _poly(num), _poly(den)
    if not np.any(d):
        raise MError('The denominator of a transfer function cannot be zero.')
    lead = d[0]
    s.num, s.den = n / lead, d / lead
    return s

def _lti_ss(A, B, C, D, Ts=0.0):
    s = MLTI('ss', Ts)
    s.A, s.B, s.C, s.D = [np.atleast_2d(np.asarray(M_, dtype=float)) if np.asarray(M_).size else np.zeros((0, 0)) for M_ in (A, B, C, D)]
    n = s.A.shape[0]
    if s.B.size == 0: s.B = np.zeros((n, s.D.shape[1] if s.D.size else 1))
    if s.C.size == 0: s.C = np.zeros((s.D.shape[0] if s.D.size else 1, n))
    if s.D.size == 0: s.D = np.zeros((s.C.shape[0], s.B.shape[1]))
    return s

def _siso(s):
    if s.kind in ('tf', 'zpk'):
        return True
    return s.B.shape[1] == 1 and s.C.shape[0] == 1

def _as_tf(s):
    if s.kind in ('tf', 'zpk'):
        return s.num, s.den
    if not _siso(s):
        raise MError('This operation needs a single-input single-output system.')
    if s.A.size == 0:
        return np.array([float(s.D[0, 0])]), np.array([1.0])
    n, d = _sig().ss2tf(s.A, s.B, s.C, s.D)
    n = np.trim_zeros(np.where(np.abs(n[0]) < 1e-12, 0, n[0]), 'f')
    return (n if n.size else np.zeros(1)), d

def _as_ss(s):
    if s.kind == 'ss':
        return s.A, s.B, s.C, s.D
    if len(s.den) == 1:
        return np.zeros((0, 0)), np.zeros((0, 1)), np.zeros((1, 0)), np.array([[s.num[-1] / s.den[0] if len(s.num) == 1 else 0.0]])
    A, B, C, D = _sig().tf2ss(s.num, s.den)
    return A, B, C, D

def _to_lti(x, Ts=0.0):
    if type(x) is MLTI:
        return x
    v = np.asarray(_n(x), dtype=float)
    if v.size == 1:
        return _lti_tf([float(v.ravel()[0])], [1.0], Ts)
    return _lti_ss(np.zeros((0, 0)), np.zeros((0, v.shape[1])), np.zeros((v.shape[0], 0)), v, Ts)

def _ts_of(a, b):
    ta = a.Ts if type(a) is MLTI else None
    tb = b.Ts if type(b) is MLTI else None
    if ta is not None and tb is not None and ta != tb:
        raise MError('Sampling times must agree.')
    return ta if ta is not None else (tb or 0.0)

def _kind_of(a, b):
    ks = [x.kind for x in (a, b) if type(x) is MLTI]
    return 'ss' if 'ss' in ks else ('zpk' if 'zpk' in ks else 'tf')

def _finish(s, kind):
    if kind == 'zpk' and s.kind == 'tf':
        s.kind = 'zpk'
    if kind == 'ss' and s.kind != 'ss':
        A, B, C, D = _as_ss(s)
        return _lti_ss(A, B, C, D, s.Ts)
    return s

def _lti_mul(a, b):
    Ts = _ts_of(a, b); kind = _kind_of(a, b)
    a, b = _to_lti(a, Ts), _to_lti(b, Ts)
    if _siso(a) and _siso(b) and kind != 'ss':
        na, da = _as_tf(a); nb, db = _as_tf(b)
        return _finish(_lti_tf(np.polymul(na, nb), np.polymul(da, db), Ts), kind)
    # series in state space: y = a * b * u  (b first)
    A1, B1, C1, D1 = _as_ss(b); A2, B2, C2, D2 = _as_ss(a)
    n1, n2 = A1.shape[0], A2.shape[0]
    A = np.block([[A1, np.zeros((n1, n2))], [B2 @ C1, A2]])
    B = np.vstack([B1, B2 @ D1]); C = np.hstack([D2 @ C1, C2]); D = D2 @ D1
    return _lti_ss(A, B, C, D, Ts)

def _lti_add(a, b, sign=1.0):
    Ts = _ts_of(a, b); kind = _kind_of(a, b)
    a, b = _to_lti(a, Ts), _to_lti(b, Ts)
    if _siso(a) and _siso(b) and kind != 'ss':
        na, da = _as_tf(a); nb, db = _as_tf(b)
        num = np.polyadd(np.polymul(na, db), sign * np.polymul(nb, da))
        return _finish(_lti_tf(num, np.polymul(da, db), Ts), kind)
    A1, B1, C1, D1 = _as_ss(a); A2, B2, C2, D2 = _as_ss(b)
    n1, n2 = A1.shape[0], A2.shape[0]
    A = np.block([[A1, np.zeros((n1, n2))], [np.zeros((n2, n1)), A2]])
    return _lti_ss(A, np.vstack([B1, B2]), np.hstack([C1, sign * C2]), D1 + sign * D2, Ts)

def _lti_inv(a):
    n, d = _as_tf(a)
    return _finish(_lti_tf(d, n, a.Ts), a.kind)

def _lti_feedback(G, H=1.0, sign=-1.0):
    Ts = _ts_of(G, H); kind = _kind_of(G, H)
    G, H = _to_lti(G, Ts), _to_lti(H, Ts)
    if _siso(G) and _siso(H) and kind != 'ss':
        ng, dg = _as_tf(G); nh, dh = _as_tf(H)
        num = np.polymul(ng, dh)
        den = np.polyadd(np.polymul(dg, dh), -sign * np.polymul(ng, nh))
        return _finish(_lti_tf(num, den, Ts), kind)
    A1, B1, C1, D1 = _as_ss(G); A2, B2, C2, D2 = _as_ss(H)
    s_ = sign
    E = np.linalg.inv(np.eye(D2.shape[0]) - s_ * D2 @ D1)
    F = np.eye(D1.shape[0]) - s_ * D1 @ D2
    Fi = np.linalg.inv(F)
    A = np.block([[A1 + s_ * B1 @ E @ D2 @ C1, s_ * B1 @ E @ C2], [B2 @ Fi @ C1, A2 + s_ * B2 @ Fi @ D1 @ C2]])
    B = np.vstack([B1 @ E, B2 @ Fi @ D1])
    C = np.hstack([Fi @ C1, s_ * Fi @ D1 @ C2])
    D = Fi @ D1
    return _lti_ss(A, B, C, D, Ts)

def _lti_wrap(opname, fn):
    base = globals()[opname]
    def w(a, b):
        if type(a) is MLTI or type(b) is MLTI:
            return fn(a, b)
        return base(a, b)
    globals()[opname] = w

def _lti_pow(a, b):
    k = int(_f(b))
    if type(a) is not MLTI:
        raise MError('Exponent must be a scalar for LTI models.')
    if k == 0:
        return _to_lti(1.0, a.Ts)
    base = a if k > 0 else _lti_inv(a)
    r = base
    for _ in range(abs(k) - 1):
        r = _lti_mul(r, base)
    return r

_lti_wrap('_plus', lambda a, b: _lti_add(a, b))
_lti_wrap('_minus', lambda a, b: _lti_add(a, b, -1.0))
_lti_wrap('_mtimes', _lti_mul)
_lti_wrap('_times', _lti_mul)
_lti_wrap('_mrdiv', lambda a, b: _lti_mul(a, _lti_inv(_to_lti(b, a.Ts if type(a) is MLTI else 0.0))))
_lti_wrap('_rdiv', lambda a, b: _lti_mul(a, _lti_inv(_to_lti(b, a.Ts if type(a) is MLTI else 0.0))))
_lti_wrap('_mpow', _lti_pow)
_lti_wrap('_pow', _lti_pow)
_neg_lti0 = _neg
def _neg(a):
    if type(a) is MLTI:
        return _lti_mul(_to_lti(-1.0, a.Ts), a)
    return _neg_lti0(a)

# ---- constructors
def _ts_arg(a):
    for v in a:
        if type(v) in (float, int) or (type(v) is np.ndarray and v.size == 1):
            return float(_f(v))
    return 0.0

@bi('tf')
def _b_tf(*a, nargout=1):
    if a and type(a[0]) is str and a[0] in ('s', 'z'):
        Ts = float(_f(a[1])) if len(a) > 1 else (0.0 if a[0] == 's' else -1.0)
        return _lti_tf([1.0, 0.0], [1.0], Ts)
    if len(a) == 1 and type(a[0]) is MLTI:
        n, d = _as_tf(a[0]); return _lti_tf(n, d, a[0].Ts)
    if len(a) == 1:
        return _to_lti(a[0])
    if type(a[0]) is MCell:
        raise MError('MIMO transfer functions are not supported in this simulator: use ss.')
    Ts = _ts_arg(a[2:3]) if len(a) > 2 else 0.0
    return _lti_tf(a[0], a[1], Ts)

@bi('zpk')
def _b_zpk(*a, nargout=1):
    if a and type(a[0]) is str:
        s = _b_tf(*a); s.kind = 'zpk'; return s
    if len(a) == 1 and type(a[0]) is MLTI:
        n, d = _as_tf(a[0]); s = _lti_tf(n, d, a[0].Ts); s.kind = 'zpk'; return s
    z = _flat(a[0]).astype(complex) if np.asarray(_n(a[0])).size else np.array([])
    p = _flat(a[1]).astype(complex) if np.asarray(_n(a[1])).size else np.array([])
    k = float(_f(a[2])) if len(a) > 2 else 1.0
    Ts = float(_f(a[3])) if len(a) > 3 else 0.0
    s = _lti_tf(np.real_if_close(k * np.poly(z)) if z.size else [k], np.real_if_close(np.poly(p)) if p.size else [1.0], Ts)
    s.kind = 'zpk'
    return s

@bi('ss')
def _b_ss(*a, nargout=1):
    if len(a) == 1 and type(a[0]) is MLTI:
        A, B, C, D = _as_ss(a[0]); return _lti_ss(A, B, C, D, a[0].Ts)
    if len(a) == 1:
        return _to_lti(np.asarray(_n(a[0]), float).reshape(np.asarray(_n(a[0])).shape if np.asarray(_n(a[0])).ndim == 2 else (1, 1)) if np.asarray(_n(a[0])).size > 1 else a[0])
    A, B, C, D = [np.asarray(_n(x), dtype=float) for x in a[:4]]
    Ts = float(_f(a[4])) if len(a) > 4 and type(a[4]) is not str else 0.0
    return _lti_ss(A, B, C, D, Ts)

@bi('tfdata')
def _b_tfdata(s, *a, nargout=1):
    n, d = _as_tf(s)
    if a and _s(a[0]) == 'v':
        out = [_r(n.reshape(1, -1)), _r(d.reshape(1, -1))]
    else:
        out = [MCell(np.array([[_r(n.reshape(1, -1))]], dtype=object)), MCell(np.array([[_r(d.reshape(1, -1))]], dtype=object))]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]

@bi('ssdata')
def _b_ssdata(s, nargout=1):
    out = [_r(M_) for M_ in _as_ss(_to_lti(s))]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]

@bi('zpkdata')
def _b_zpkdata(s, *a, nargout=1):
    n, d = _as_tf(s)
    z, p = np.roots(n), np.roots(d)
    k = n[0] / d[0] if n.size else 0.0
    v = a and _s(a[0]) == 'v'
    z_, p_ = _r(z.reshape(-1, 1)), _r(p.reshape(-1, 1))
    out = [z_, p_, float(k)] if v else [MCell(np.array([[z_]], dtype=object)), MCell(np.array([[p_]], dtype=object)), float(k)]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]

# ---- analysis
@bi('pole')
def _b_pole(s, nargout=1):
    s = _to_lti(s)
    if s.kind == 'ss':
        p = np.linalg.eigvals(s.A) if s.A.size else np.zeros(0)
    else:
        p = np.roots(s.den)
    return _r(np.real_if_close(p).reshape(-1, 1)) if p.size else np.zeros((0, 1))

@bi('zero')
def _b_zero(s, nargout=1):
    n, d = _as_tf(_to_lti(s))
    z = np.roots(n) if len(n) > 1 else np.zeros(0)
    return _r(np.real_if_close(z).reshape(-1, 1)) if z.size else np.zeros((0, 1))

@bi('dcgain')
def _b_dcgain(s, nargout=1):
    s = _to_lti(s)
    if s.kind == 'ss' and not _siso(s):
        if s.Ts:
            return _r(s.C @ np.linalg.solve(np.eye(s.A.shape[0]) - s.A, s.B) + s.D)
        return _r(-s.C @ np.linalg.solve(s.A, s.B) + s.D)
    n, d = _as_tf(s)
    x = 1.0 if s.Ts else 0.0
    dv = np.polyval(d, x)
    return float(np.polyval(n, x) / dv) if dv != 0 else np.inf

@bi('isstable')
def _b_isstable(s, nargout=1):
    p = np.asarray(_n(_b_pole(s)), dtype=complex).ravel()
    s = _to_lti(s)
    return bool(np.all(np.abs(p) < 1)) if s.Ts else bool(np.all(p.real < 0))

@bi('damp')
def _b_damp(s, nargout=0):
    s = _to_lti(s)
    p = np.asarray(_n(_b_pole(s)), dtype=complex).ravel()
    if s.Ts:
        pc = np.log(p.astype(complex)) / s.Ts
    else:
        pc = p
    wn = np.abs(pc)
    zeta = np.where(wn > 0, -np.cos(np.angle(pc)), -1.0)
    order = np.argsort(wn)
    if nargout:
        out = [_r(wn[order].reshape(-1, 1)), _r(zeta[order].reshape(-1, 1)), _r(p[order].reshape(-1, 1))]
        return tuple(out[:nargout]) if nargout > 1 else out[0]
    lines = ['', '         Pole              Damping       Frequency      Time Constant', '                                       (rad/seconds)     (seconds)', '']
    for k in order:
        pp = p[k]
        ps = ('%10.3g' % pp.real) + (('%+10.3gi' % pp.imag) if abs(pp.imag) > 1e-12 else ' ' * 11)
        tc = 1 / (zeta[k] * wn[k]) if zeta[k] * wn[k] > 0 else np.inf
        lines.append('  %s   %12.3g   %12.3g   %12.3g' % (ps, zeta[k], wn[k], tc))
    _out('\n'.join(lines) + '\n\n')
    return None

def _resp_time(s, T):
    if T is not None:
        t = np.asarray(_n(T), dtype=float).ravel()
        if t.size == 1:
            n = 400
            t = np.arange(0, t[0] + (s.Ts or t[0] / n) / 2, s.Ts or t[0] / n)
        return t
    p = np.asarray(_n(_b_pole(s)), dtype=complex).ravel()
    if s.Ts:
        r = np.max(np.abs(p)) if p.size else 0.5
        nsteps = int(min(max(np.ceil(np.log(0.01) / np.log(r)) if 0 < r < 1 else 50, 20), 2000)) if r < 1 else 100
        return np.arange(0, nsteps + 1) * s.Ts
    re = -p.real[p.real < 0]
    tend = 8 / np.min(re) if re.size else 10.0
    if np.any(np.abs(p.real) < 1e-12):
        tend = max(tend, 20.0)
    tend = min(max(tend, 1e-3), 1e4)
    return np.linspace(0, tend * 1.2, 500)

def _simulate(s, u, t, x0=None):
    A, B, C, D = _as_ss(s)
    U = np.asarray(u, dtype=float)
    if U.ndim == 1:
        U = U.reshape(-1, 1)
    n = A.shape[0]
    x = np.zeros(n) if x0 is None else np.asarray(x0, dtype=float).ravel()
    if n == 0:
        return U @ D.T, np.zeros((len(t), 0))
    if s.Ts:
        Y = np.zeros((len(t), C.shape[0])); X = np.zeros((len(t), n))
        for k in range(len(t)):
            X[k] = x
            Y[k] = C @ x + D @ U[k]
            x = A @ x + B @ U[k]
        return Y, X
    from scipy.linalg import expm
    Y = np.zeros((len(t), C.shape[0])); X = np.zeros((len(t), n))
    X[0] = x; Y[0] = C @ x + D @ U[0]
    for k in range(1, len(t)):
        h = t[k] - t[k - 1]
        M_ = np.zeros((n + 2 * B.shape[1], n + 2 * B.shape[1]))
        m = B.shape[1]
        M_[:n, :n] = A * h; M_[:n, n:n + m] = B * h; M_[n:n + m, n + m:] = np.eye(m)
        E = expm(M_)
        F, G1, G2 = E[:n, :n], E[:n, n:n + m], E[:n, n + m:]
        du = U[k] - U[k - 1]
        x = F @ x + G1 @ U[k - 1] + G2 @ du          # first-order hold on the input
        X[k] = x
        Y[k] = C @ x + D @ U[k]
    return Y, X

def _plot_resp(t, Y, title, s, stairs=False, names=None, ylabel='Amplitude'):
    ny = Y.shape[1]
    for k in range(ny):
        if ny > 1:
            _BI['subplot'](float(ny), 1.0, float(k + 1), nargout=0)
        T_, Yk = _r(t.reshape(1, -1)), _r(Y[:, k].reshape(1, -1))
        if stairs:
            _BI['stairs'](T_, Yk, nargout=0)
        else:
            _BI['plot'](T_, Yk, nargout=0)
        _BI['grid']('on', nargout=0)
        if k == 0:
            _BI['title'](title, nargout=0)
        _BI['ylabel'](ylabel if ny == 1 else 'To: Out(%d)' % (k + 1), nargout=0)
    _BI['xlabel']('Time (seconds)', nargout=0)

def _resp_args(a):
    systems, T = [], None
    for v in a:
        if type(v) is MLTI:
            systems.append(v)
        elif type(v) is str:
            continue
        else:
            T = v
    return systems, T

def _step_like(kind, *a, nargout=0):
    systems, T = _resp_args(a)
    if not systems:
        raise MError('%s needs a dynamic system (tf, zpk or ss).' % kind)
    outs = None
    for s in systems:
        t = _resp_time(s, T)
        A, B, C, D = _as_ss(s)
        m = B.shape[1] if B.size else D.shape[1]
        cols = []
        for j in range(m):
            if kind == 'step':
                u = np.zeros((len(t), m)); u[:, j] = 1.0
                Y, _ = _simulate(s, u, t)
            else:
                if s.Ts:
                    u = np.zeros((len(t), m)); u[0, j] = 1.0 / s.Ts
                    Y, _ = _simulate(s, u, t)
                else:
                    x0 = B[:, j] if B.size else np.zeros(0)
                    Y, _ = _simulate(_lti_ss(A, B, C, np.zeros_like(D), 0.0), np.zeros((len(t), m)), t, x0)
            cols.append(Y)
        Yall = np.stack(cols, axis=2) if m > 1 else cols[0]
        if nargout:
            outs = (Yall, t)
            break
        _BI['hold']('on', nargout=0)
        _plot_resp(t, cols[0], 'Step Response' if kind == 'step' else 'Impulse Response', s, stairs=bool(s.Ts))
    if nargout:
        Yall, t = outs
        r = [_r(Yall), _r(t.reshape(-1, 1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _BI['hold']('off', nargout=0)
    return None

_BI['step'] = lambda *a, nargout=0: _step_like('step', *a, nargout=nargout)
_BI['impulse'] = lambda *a, nargout=0: _step_like('impulse', *a, nargout=nargout)

@bi('lsim')
def _b_lsim(s, u, t, x0=None, *a, nargout=0):
    s = _to_lti(s)
    tt = np.asarray(_n(t), dtype=float).ravel()
    U = np.asarray(_n(u), dtype=float)
    if U.ndim == 2 and U.shape[0] != tt.size and U.shape[1] == tt.size:
        U = U.T
    U = U.reshape(tt.size, -1)
    Y, X = _simulate(s, U, tt, None if x0 is None or (type(x0) is np.ndarray and x0.size == 0) else _flat(x0))
    if nargout:
        r = [_r(Y), _r(tt.reshape(-1, 1)), _r(X)]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _BI['plot'](_r(tt.reshape(1, -1)), _r(U[:, 0].reshape(1, -1)), 'Color', np.array([[0.7, 0.7, 0.7]]), nargout=0)
    _BI['hold']('on', nargout=0)
    _plot_resp(tt, Y, 'Linear Simulation Results', s, stairs=bool(s.Ts))
    _BI['hold']('off', nargout=0)
    return None

@bi('initial')
def _b_initial(s, x0, T=None, nargout=0):
    s = _to_lti(s)
    t = _resp_time(s, T)
    A, B, C, D = _as_ss(s)
    Y, X = _simulate(s, np.zeros((len(t), B.shape[1])), t, _flat(x0))
    if nargout:
        r = [_r(Y), _r(t.reshape(-1, 1)), _r(X)]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _plot_resp(t, Y, 'Response to Initial Conditions', s, stairs=bool(s.Ts))
    return None

def _freqresp(s, w):
    n, d = _as_tf(s)
    zz = np.exp(1j * w * s.Ts) if s.Ts else 1j * w
    return np.polyval(n, zz) / np.polyval(d, zz)

def _wgrid(s, w=None):
    if w is not None:
        v = np.asarray(_n(w), dtype=float).ravel()
        if type(w) is MCell or v.size == 2:
            lo, hi = (float(_f(w.a.flat[0])), float(_f(w.a.flat[1]))) if type(w) is MCell else (v[0], v[1])
            return np.logspace(np.log10(lo), np.log10(hi), 400)
        return v
    p = np.abs(np.asarray(_n(_b_pole(s)), dtype=complex).ravel())
    zr = np.abs(np.asarray(_n(_b_zero(s)), dtype=complex).ravel())
    c = np.concatenate([p, zr]); c = c[c > 0]
    if s.Ts:
        c = np.abs(np.log(np.concatenate([np.asarray(_n(_b_pole(s)), dtype=complex).ravel()]) + 0j)) / s.Ts
        c = c[c > 0]
    lo = 10 ** np.floor(np.log10(np.min(c)) - 1) if c.size else 0.01
    hi = 10 ** np.ceil(np.log10(np.max(c)) + 1) if c.size else 100
    if s.Ts:
        hi = min(hi, np.pi / s.Ts)
    return np.logspace(np.log10(lo), np.log10(hi), 500)

@bi('bode')
def _b_bode(*a, nargout=0):
    systems = [v for v in a if type(v) is MLTI]
    wv = next((v for v in a if type(v) is not MLTI and type(v) is not str), None)
    s = systems[0]
    w = _wgrid(s, wv)
    H = _freqresp(s, w)
    mag = np.abs(H); ph = np.unwrap(np.angle(H)) * 180 / np.pi
    if nargout:
        r = [_r(mag.reshape(1, 1, -1)), _r(ph.reshape(1, 1, -1)), _r(w.reshape(-1, 1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    W = _r(w.reshape(1, -1))
    _BI['subplot'](2.0, 1.0, 1.0, nargout=0)
    for s_ in systems:
        H_ = _freqresp(s_, w)
        _BI['semilogx'](W, _r((20 * np.log10(np.abs(H_))).reshape(1, -1)), nargout=0); _BI['hold']('on', nargout=0)
    _BI['hold']('off', nargout=0); _BI['grid']('on', nargout=0); _BI['ylabel']('Magnitude (dB)', nargout=0); _BI['title']('Bode Diagram', nargout=0)
    _BI['subplot'](2.0, 1.0, 2.0, nargout=0)
    for s_ in systems:
        H_ = _freqresp(s_, w)
        _BI['semilogx'](W, _r((np.unwrap(np.angle(H_)) * 180 / np.pi).reshape(1, -1)), nargout=0); _BI['hold']('on', nargout=0)
    _BI['hold']('off', nargout=0); _BI['grid']('on', nargout=0); _BI['ylabel']('Phase (deg)', nargout=0); _BI['xlabel']('Frequency (rad/s)', nargout=0)
    return None

@bi('nyquist')
def _b_nyquist(s, w=None, nargout=0):
    w_ = _wgrid(s, w)
    H = _freqresp(s, w_)
    if nargout:
        r = [_r(H.real.reshape(1, 1, -1)), _r(H.imag.reshape(1, 1, -1)), _r(w_.reshape(-1, 1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _BI['plot'](_r(H.real.reshape(1, -1)), _r(H.imag.reshape(1, -1)), '-b', nargout=0); _BI['hold']('on', nargout=0)
    _BI['plot'](_r(H.real.reshape(1, -1)), _r((-H.imag).reshape(1, -1)), '--b', nargout=0)
    _BI['plot'](-1.0, 0.0, 'r+', nargout=0); _BI['hold']('off', nargout=0)
    _BI['grid']('on', nargout=0); _BI['title']('Nyquist Diagram', nargout=0); _BI['xlabel']('Real Axis', nargout=0); _BI['ylabel']('Imaginary Axis', nargout=0)
    return None

@bi('margin')
def _b_margin(s, nargout=0):
    w = np.logspace(-4, 4, 20000)
    if s.Ts:
        w = w[w < np.pi / s.Ts]
    H = _freqresp(s, w)
    mag = np.abs(H); ph = np.unwrap(np.angle(H)) * 180 / np.pi
    Gm, Pm, Wcg, Wcp = np.inf, np.inf, np.nan, np.nan
    q = np.mod(ph, 360.0) - 180.0                    # 0 where the phase is -180 (mod 360)
    for i in range(len(w) - 1):
        if q[i] == 0 or (np.sign(q[i]) != np.sign(q[i + 1]) and abs(q[i] - q[i + 1]) < 90):
            f = q[i] / (q[i] - q[i + 1]) if q[i] != q[i + 1] else 0.0
            Wcg = w[i] * (w[i + 1] / w[i]) ** f
            Gm = 1.0 / np.abs(_freqresp(s, np.array([Wcg])))[0]
            break
    g = np.log(mag)
    for i in range(len(w) - 1):
        if np.sign(g[i]) != np.sign(g[i + 1]):
            f = g[i] / (g[i] - g[i + 1])
            Wcp = w[i] * (w[i + 1] / w[i]) ** f
            phc = ph[i] + f * (ph[i + 1] - ph[i])
            Pm = np.mod(phc + 180.0, 360.0)
            if Pm > 180:
                Pm -= 360
            break
    if nargout:
        r = [float(Gm), float(Pm), float(Wcg), float(Wcp)]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _b_bode(s)
    _BI['sgtitle']('Gm = %.3g dB (at %.3g rad/s), Pm = %.3g deg (at %.3g rad/s)' % (20 * np.log10(Gm) if np.isfinite(Gm) else np.inf, Wcg, Pm, Wcp), nargout=0)
    return None

@bi('rlocus')
def _b_rlocus(s, k=None, nargout=0):
    n, d = _as_tf(s)
    ks = _flat(k) if k is not None else np.concatenate([[0], np.logspace(-3, 3, 400)])
    R = np.array([np.sort_complex(np.roots(np.polyadd(d, kk * n))) for kk in ks])
    if nargout:
        r = [_r(R.T), _r(ks.reshape(1, -1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    for j in range(R.shape[1]):
        _BI['plot'](_r(R[:, j].real.reshape(1, -1)), _r(R[:, j].imag.reshape(1, -1)), nargout=0); _BI['hold']('on', nargout=0)
    p = np.roots(d); z = np.roots(n) if len(n) > 1 else np.zeros(0)
    _BI['plot'](_r(p.real.reshape(1, -1)), _r(p.imag.reshape(1, -1)), 'x', 'MarkerSize', 10.0, nargout=0)
    if z.size:
        _BI['plot'](_r(z.real.reshape(1, -1)), _r(z.imag.reshape(1, -1)), 'o', nargout=0)
    _BI['hold']('off', nargout=0); _BI['grid']('on', nargout=0); _BI['title']('Root Locus', nargout=0)
    _BI['xlabel']('Real Axis', nargout=0); _BI['ylabel']('Imaginary Axis', nargout=0)
    return None

@bi('stepinfo')
def _b_stepinfo(s, *a, nargout=1):
    if type(s) is MLTI:
        y, t = _step_like('step', s, nargout=2)
        y = np.asarray(_n(y), float).ravel(); t = np.asarray(_n(t), float).ravel()
    else:
        y = _flat(s).astype(float); t = _flat(a[0]).astype(float) if a else np.arange(y.size, dtype=float)
    yf = y[-1]; y0 = y[0]
    rng_ = yf - y0
    def first(th):
        idx = np.where((y - y0) / rng_ >= th)[0] if rng_ != 0 else np.array([])
        return t[idx[0]] if idx.size else np.nan
    rise = first(0.9) - first(0.1)
    err = np.abs(y - yf) > 0.02 * abs(rng_)
    settle = t[np.where(err)[0][-1] + 1] if err.any() and np.where(err)[0][-1] + 1 < t.size else (t[0] if not err.any() else np.nan)
    peak = np.max(np.abs(y)); tp = t[np.argmax(np.abs(y))]
    os_ = max(0.0, (np.max(y) - yf) / abs(rng_) * 100) if rng_ else 0.0
    us = max(0.0, (y0 - np.min(y)) / abs(rng_) * 100) if rng_ else 0.0
    return MStruct({'RiseTime': float(rise), 'TransientTime': float(settle), 'SettlingTime': float(settle), 'SettlingMin': float(np.min(y[t >= first(0.9)])) if np.isfinite(first(0.9)) else np.nan,
                    'SettlingMax': float(np.max(y[t >= first(0.9)])) if np.isfinite(first(0.9)) else np.nan, 'Overshoot': float(os_), 'Undershoot': float(us), 'Peak': float(peak), 'PeakTime': float(tp)})

# ---- conversion and design
@bi('c2d')
def _b_c2d(s, Ts, method='zoh', nargout=1):
    s = _to_lti(s)
    A, B, C, D = _as_ss(s)
    m = _s(method).lower()
    Ad, Bd, Cd, Dd, _ = _sig().cont2discrete((A, B, C, D), float(_f(Ts)), method={'zoh': 'zoh', 'foh': 'foh', 'tustin': 'bilinear', 'impulse': 'impulse', 'matched': 'zoh'}.get(m, 'zoh'))
    r = _lti_ss(Ad, Bd, Cd, Dd, float(_f(Ts)))
    if s.kind != 'ss':
        n, d = _as_tf(r); t = _lti_tf(n, d, r.Ts); t.kind = s.kind; return t
    return r

@bi('d2c')
def _b_d2c(s, method='zoh', nargout=1):
    from scipy.linalg import logm
    s = _to_lti(s)
    A, B, C, D = _as_ss(s)
    n, m = A.shape[0], B.shape[1]
    M_ = np.zeros((n + m, n + m)); M_[:n, :n] = A; M_[:n, n:] = B; M_[n:, n:] = np.eye(m)
    L = np.real(logm(M_)) / s.Ts
    r = _lti_ss(L[:n, :n], L[:n, n:], C, D, 0.0)
    if s.kind != 'ss':
        nn, dd = _as_tf(r); t = _lti_tf(nn, dd, 0.0); t.kind = s.kind; return t
    return r

@bi('ctrb')
def _b_ctrb(A, B=None, nargout=1):
    if type(A) is MLTI:
        A, B, _, _ = _as_ss(A)
    A = np.atleast_2d(np.asarray(_n(A), float)); B = np.asarray(_n(B), float).reshape(A.shape[0], -1)
    cols = [B]
    for _ in range(A.shape[0] - 1):
        cols.append(A @ cols[-1])
    return _r(np.hstack(cols))

@bi('obsv')
def _b_obsv(A, C=None, nargout=1):
    if type(A) is MLTI:
        A, _, C, _ = _as_ss(A)
    A = np.atleast_2d(np.asarray(_n(A), float)); C = np.asarray(_n(C), float).reshape(-1, A.shape[0])
    rows = [C]
    for _ in range(A.shape[0] - 1):
        rows.append(rows[-1] @ A)
    return _r(np.vstack(rows))

def _mat2(x):
    return np.atleast_2d(np.asarray(_n(x), float))

@bi('care')
def _b_care(A, B, Q, R=None, nargout=1):
    from scipy.linalg import solve_continuous_are
    A, B, Q = _mat2(A), _mat2(B), _mat2(Q)
    R = np.eye(B.shape[1]) if R is None else _mat2(R)
    X = solve_continuous_are(A, B, Q, R)
    K = np.linalg.solve(R, B.T @ X)
    L = np.linalg.eigvals(A - B @ K)
    out = [_r(X), _r(K), _r(L.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('dare')
def _b_dare(A, B, Q, R=None, nargout=1):
    from scipy.linalg import solve_discrete_are
    A, B, Q = _mat2(A), _mat2(B), _mat2(Q)
    R = np.eye(B.shape[1]) if R is None else _mat2(R)
    X = solve_discrete_are(A, B, Q, R)
    K = np.linalg.solve(B.T @ X @ B + R, B.T @ X @ A)
    L = np.linalg.eigvals(A - B @ K)
    out = [_r(X), _r(K), _r(L.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

def _lqr_args(a):
    if type(a[0]) is MLTI:
        s = a[0]; A, B, _, _ = _as_ss(s)
        return s.Ts, A, B, _mat2(a[1]), _mat2(a[2]), (_mat2(a[3]) if len(a) > 3 else None)
    return None, _mat2(a[0]), _mat2(a[1]), _mat2(a[2]), _mat2(a[3]), (_mat2(a[4]) if len(a) > 4 else None)

@bi('lqr')
def _b_lqr(*a, nargout=1):
    Ts, A, B, Q, R, N = _lqr_args(a)
    from scipy.linalg import solve_continuous_are, solve_discrete_are
    if Ts:
        S = solve_discrete_are(A, B, Q, R, s=N)
        K = np.linalg.solve(B.T @ S @ B + R, B.T @ S @ A + (N.T if N is not None else 0))
    else:
        S = solve_continuous_are(A, B, Q, R, s=N)
        K = np.linalg.solve(R, B.T @ S + (N.T if N is not None else 0))
    e = np.linalg.eigvals(A - B @ K)
    out = [_r(K), _r(S), _r(e.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('dlqr')
def _b_dlqr(A, B, Q, R, N=None, nargout=1):
    from scipy.linalg import solve_discrete_are
    A, B, Q, R = _mat2(A), _mat2(B), _mat2(Q), _mat2(R)
    Nm = _mat2(N) if N is not None else None
    S = solve_discrete_are(A, B, Q, R, s=Nm)
    K = np.linalg.solve(B.T @ S @ B + R, B.T @ S @ A + (Nm.T if Nm is not None else 0))
    e = np.linalg.eigvals(A - B @ K)
    out = [_r(K), _r(S), _r(e.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('place')
def _b_place(A, B, p, nargout=1):
    r = _sig().place_poles(_mat2(A), _mat2(B), _flat(p).astype(complex) if np.iscomplexobj(_n(p)) else _flat(p).astype(float))
    return _r(r.gain_matrix)

@bi('acker')
def _b_acker(A, B, p, nargout=1):
    A = _mat2(A); B = _mat2(B).reshape(-1, 1); n = A.shape[0]
    co = np.asarray(_n(_b_ctrb(A, B)), float)
    c = np.real(np.poly(_flat(p).astype(complex)))
    phi = sum(c[i] * np.linalg.matrix_power(A, n - i) for i in range(n + 1))
    e = np.zeros((1, n)); e[0, -1] = 1
    return _r(e @ np.linalg.solve(co, phi))

@bi('minreal')
def _b_minreal(s, tol=None, nargout=1):
    if type(s) is not MLTI or s.kind == 'ss':
        return s
    n, d = s.num, s.den
    z, p = np.roots(n) if len(n) > 1 else np.zeros(0), np.roots(d)
    t = 1e-6 if tol is None else float(_f(tol))
    zl, pl = list(z), list(p)
    for zz in list(zl):
        for pp in pl:
            if abs(zz - pp) < t * max(1, abs(pp)):
                zl.remove(zz); pl.remove(pp); break
    k = n[0] / d[0] if n.size else 0
    out = _lti_tf(np.real_if_close(k * np.poly(zl)) if zl else [k], np.real_if_close(np.poly(pl)) if pl else [1.0], s.Ts)
    out.kind = s.kind
    return out

@bi('feedback')
def _b_feedback(G, H=1.0, sign=-1.0, nargout=1):
    return _lti_feedback(G, H, float(_f(sign)))

@bi('series')
def _b_series(a, b, nargout=1):
    return _lti_mul(b, a)

@bi('parallel')
def _b_parallel(a, b, nargout=1):
    return _lti_add(a, b)

# ---- display and identity
def _polystr(p, var):
    p = np.where(np.abs(p) < 1e-12 * max(1.0, np.max(np.abs(p)) if p.size else 1), 0, p)
    deg = len(p) - 1
    terms = []
    for i, c in enumerate(p):
        e = deg - i
        if c == 0:
            continue
        ac = abs(c)
        cs = '' if (abs(ac - 1) < 1e-12 and e > 0) else ('%.4g' % ac)
        vs = '' if e == 0 else (var if e == 1 else '%s^%d' % (var, e))
        term = (cs + (' ' if cs and vs else '') + vs) or '1'
        terms.append(('-' if c < 0 else '+', term))
    if not terms:
        return '0'
    s = ('-' if terms[0][0] == '-' else '') + terms[0][1]
    for sg, t in terms[1:]:
        s += ' %s %s' % (sg, t)
    return s

def _zpkstr(n, d, var):
    def fac(r):
        parts = []
        r = np.sort_complex(r)
        used = [False] * len(r)
        for i, x in enumerate(r):
            if used[i]:
                continue
            used[i] = True
            if abs(x.imag) > 1e-9:
                for j in range(i + 1, len(r)):
                    if not used[j] and abs(r[j] - np.conj(x)) < 1e-6:
                        used[j] = True; break
                parts.append('(%s^2 %s %.4g%s + %.4g)' % (var, '-' if -2 * x.real < 0 else '+', abs(2 * x.real), var, abs(x) ** 2))
            elif abs(x) < 1e-12:
                parts.append(var)
            else:
                parts.append('(%s%s%.4g)' % (var, '-' if x.real > 0 else '+', abs(x.real)))
        return ' '.join(parts)
    k = n[0] / d[0] if len(n) else 0
    zs = fac(np.roots(n)) if len(n) > 1 else ''
    ps = fac(np.roots(d)) if len(d) > 1 else ''
    num = ('%.4g' % k if abs(k - 1) > 1e-12 or not zs else '') + ((' ' if abs(k - 1) > 1e-12 and zs else '') + zs)
    return num.strip() or '%.4g' % k, ps

def _lti_disp(name, s):
    var = 'z' if s.Ts else 's'
    lines = ['%s =' % name, '']
    if s.kind in ('tf', 'zpk'):
        if s.kind == 'tf':
            ns, ds = _polystr(s.num, var), _polystr(s.den, var)
        else:
            ns, ds = _zpkstr(s.num, s.den, var)
        if ds in ('1', ''):
            lines.append('  ' + ns)
        else:
            w = max(len(ns), len(ds))
            lines += ['  ' + ns.center(w), '  ' + '-' * w, '  ' + ds.center(w)]
        lines += ['', ('Continuous-time ' if not s.Ts else 'Sample time: %g seconds\nDiscrete-time ' % s.Ts) + ('transfer function.' if s.kind == 'tf' else 'zero/pole/gain model.')]
    else:
        def mat(label, M_, rn, cn):
            out = ['  %s = ' % label]
            if M_.size == 0:
                out.append('       []')
                return out
            out.append('       ' + ''.join(('%s%d' % (cn, j + 1)).rjust(10) for j in range(M_.shape[1])))
            for i in range(M_.shape[0]):
                out.append('   ' + ('%s%d' % (rn, i + 1)).ljust(4) + ''.join(('%.4g' % v).rjust(10) for v in M_[i]))
            return out + ['']
        lines += mat('A', s.A, 'x', 'x') + mat('B', s.B, 'x', 'u') + mat('C', s.C, 'y', 'x') + mat('D', s.D, 'y', 'u')
        lines.append(('Continuous-time ' if not s.Ts else 'Sample time: %g seconds\nDiscrete-time ' % s.Ts) + 'state-space model.')
    return '\n'.join(lines) + '\n\n'

_dispstr_lti0 = _dispstr
def _dispstr(name, x):
    if type(x) is MLTI:
        return _lti_disp(name, x)
    return _dispstr_lti0(name, x)

_class_lti0 = _class
def _class(x):
    if type(x) is MLTI:
        return x.kind
    return _class_lti0(x)

_shape_lti0 = _shape
def _shape(x):
    if type(x) is MLTI:
        if x.kind == 'ss':
            return (x.C.shape[0], x.B.shape[1])
        return (1, 1)
    return _shape_lti0(x)

_summ_lti0 = _summ
def _summ(v, inner=False):
    if type(v) is MLTI:
        return '1×1 %s' % v.kind
    return _summ_lti0(v, inner)

_ws_value_lti0 = _ws_value
def _ws_value(v):
    if type(v) is MLTI:
        return '1×1 %s' % v.kind
    return _ws_value_lti0(v)

_fld_lti0 = _fld
def _fld(S, name):
    if type(S) is MLTI:
        nm = _s(name) if type(name) is not str else name
        if nm in ('Numerator', 'num'):
            return MCell(np.array([[_r(_as_tf(S)[0].reshape(1, -1))]], dtype=object))
        if nm in ('Denominator', 'den'):
            return MCell(np.array([[_r(_as_tf(S)[1].reshape(1, -1))]], dtype=object))
        if nm in ('A', 'B', 'C', 'D'):
            return _r(_as_ss(S)['ABCD'.index(nm)])
        if nm == 'Ts':
            return float(S.Ts)
        if nm == 'Variable':
            return 'z' if S.Ts else 's'
        raise MError("No property of the class '%s' matches the identifier '%s'." % (S.kind, nm))
    return _fld_lti0(S, name)

_idx_lti0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MLTI:
        if A.kind == 'ss' and not _siso(A):
            if callable(args) and type(args) is not list:
                args = args(np.empty(_shape(A)))
            i = _aidx(np.arange(A.C.shape[0]).reshape(-1, 1).astype(float), [args[0]]).astype(int).ravel()
            j = _aidx(np.arange(A.B.shape[1]).reshape(1, -1).astype(float), [args[1]]).astype(int).ravel() if len(args) > 1 else np.arange(A.B.shape[1])
            return _lti_ss(A.A, A.B[:, j], A.C[i, :], A.D[np.ix_(i, j)], A.Ts)
        return A
    return _idx_lti0(A, args, nargout)

_isa_lti0 = _BI['isa']
@bi('isa')
def _b_isa_lti(x, c, nargout=1):
    if type(x) is MLTI:
        return _s(c) in (x.kind, 'lti', 'DynamicSystem', 'numlti')
    return _isa_lti0(x, c, nargout=nargout)

_init_ns()
_NS['MLTI'] = MLTI


# =====================================================================================
# MORE TOOLBOX FUNCTIONS: curve fitting (fit, fittype, cfit), numbers and text (dec2bin ...,
# strtok, mat2cell, textscan), files (dir, mkdir, copyfile, movefile, delete), plots (polarplot,
# bar3, pie3, boxchart, swarmchart, bubblechart, imshow, fsurf, fill3), signal (periodogram,
# pwelch, xcorr, crosscorr, conv2, filter2), special functions, validators, symbolic transforms
# (laplace, ilaplace, fourier, ifourier, ztrans, iztrans, laplacian), dde23, findgroups ...
# =====================================================================================

# ---------------------------------------------------------------- curve fitting
_FIT_LIB = {}
def _fitlib():
    if _FIT_LIB:
        return _FIT_LIB
    for k in range(1, 10):
        _FIT_LIB['poly%d' % k] = ('Linear model Poly%d' % k, ['p%d' % (i + 1) for i in range(k + 1)],
                                  ' + '.join(('p%d*x^%d' % (i + 1, k - i)) if k - i > 1 else (('p%d*x' % (i + 1)) if k - i == 1 else 'p%d' % (i + 1)) for i in range(k + 1)), True)
    _FIT_LIB['exp1'] = ('General model Exp1', ['a', 'b'], 'a*exp(b*x)', False)
    _FIT_LIB['exp2'] = ('General model Exp2', ['a', 'b', 'c', 'd'], 'a*exp(b*x) + c*exp(d*x)', False)
    _FIT_LIB['power1'] = ('General model Power1', ['a', 'b'], 'a*x^b', False)
    _FIT_LIB['power2'] = ('General model Power2', ['a', 'b', 'c'], 'a*x^b+c', False)
    for k in range(1, 9):
        ps = []
        terms = []
        for i in range(1, k + 1):
            ps += ['a%d' % i, 'b%d' % i, 'c%d' % i]
            terms.append('a%d*exp(-((x-b%d)/c%d)^2)' % (i, i, i))
        _FIT_LIB['gauss%d' % k] = ('General model Gauss%d' % k, ps, ' + '.join(terms), False)
    for k in range(1, 9):
        ps = ['a0'] + [p for i in range(1, k + 1) for p in ('a%d' % i, 'b%d' % i)] + ['w']
        terms = ['a0'] + ['a%d*cos(%d*x*w) + b%d*sin(%d*x*w)' % (i, i, i, i) for i in range(1, k + 1)]
        _FIT_LIB['fourier%d' % k] = ('General model Fourier%d' % k, ps, ' + '.join(terms), False)
    for k in range(1, 9):
        ps = [p for i in range(1, k + 1) for p in ('a%d' % i, 'b%d' % i, 'c%d' % i)]
        _FIT_LIB['sin%d' % k] = ('General model Sin%d' % k, ps, ' + '.join('a%d*sin(b%d*x+c%d)' % (i, i, i) for i in range(1, k + 1)), False)
    _FIT_LIB['logistic'] = ('General model Logistic', ['a', 'b', 'c'], 'a/(1+exp(-b*(x-c)))', False)
    return _FIT_LIB

_FUNCWORDS = set('exp log log10 log2 sqrt sin cos tan asin acos atan sinh cosh tanh abs pi erf gamma max min sign real imag'.split())

def _ftype_info(ft, indep='x', coeffs=None):
    t = _s(ft) if type(ft) is not MStruct else None
    if type(ft) is MStruct and type(ft.h) is dict and ft.h.get('model') == 'fittype':
        return ft.h['info']
    lib = _fitlib()
    if t in lib:
        title, ps, expr, lin = lib[t]
        return {'name': t, 'title': title, 'coeffs': ps, 'expr': expr, 'linear': lin, 'indep': 'x'}
    if t in ('smoothingspline', 'linearinterp', 'cubicinterp', 'pchipinterp', 'nearestinterp', 'splineinterp'):
        return {'name': t, 'title': {'smoothingspline': 'Smoothing spline', 'linearinterp': 'Linear interpolant', 'cubicinterp': 'Cubic interpolant',
                                     'pchipinterp': 'Shape-preserving (PCHIP) interpolant', 'nearestinterp': 'Nearest neighbor interpolant', 'splineinterp': 'Cubic spline interpolant'}[t],
                'coeffs': [], 'expr': 'piecewise polynomial computed from p', 'linear': False, 'indep': 'x', 'nonpar': True}
    # custom expression
    names = []
    for w in re.findall(r'[A-Za-z_]\w*', t):
        if w == indep or w in _FUNCWORDS or w in names:
            continue
        names.append(w)
    cs = list(coeffs) if coeffs else sorted(names)
    return {'name': 'custom', 'title': 'General model', 'coeffs': cs, 'expr': t, 'linear': False, 'indep': indep}

@bi('fittype')
def _b_fittype(expr, *a, nargout=1):
    _, o = _nv_opts(list(a))
    indep = _s(o['independent']) if 'independent' in o else 'x'
    coeffs = None
    if 'coefficients' in o:
        c = o['coefficients']
        coeffs = [_s(v) for v in c.a.flat] if type(c) is MCell else [_s(c)]
    info = _ftype_info(expr, indep, coeffs)
    return MStruct({}, {'model': 'fittype', 'info': info})

def _fit_eval_fn(info):
    cache = info.setdefault('_fn', [None])
    if cache[0] is None:
        args = ','.join(info['coeffs'] + [info['indep']])
        src = '@(%s) %s' % (args, re.sub(r'(?<![.\w])([\^*/])', r'.\1', info['expr']))
        cache[0] = _BI['str2func'](src)
    return cache[0]

def _fit_model_value(info, beta, x):
    f = _fit_eval_fn(info)
    return np.asarray(_n(_callf(f, *[float(b) for b in beta], _r(np.asarray(x, dtype=float).reshape(-1, 1)))), dtype=float).ravel() * np.ones(np.size(x))

def _fit_start(info, x, y):
    n = info['name']
    if n.startswith('exp1'):
        ok = y > 0
        if ok.sum() > 2:
            b, la = np.polyfit(x[ok], np.log(y[ok]), 1)
            return [math.exp(la), b]
        return [1.0, 0.0]
    if n == 'exp2':
        return [y[0] if y.size else 1.0, -0.1, 0.1, 0.01]
    if n.startswith('power'):
        ok = (x > 0) & (y > 0)
        if ok.sum() > 2:
            b, la = np.polyfit(np.log(x[ok]), np.log(y[ok]), 1)
            return [math.exp(la), b] + ([0.0] if n == 'power2' else [])
        return [1.0, 1.0] + ([0.0] if n == 'power2' else [])
    if n.startswith('gauss'):
        k = int(n[5:]); out = []
        idx = np.argsort(-y)[:k]
        for i in idx:
            out += [y[i], x[i], (x.max() - x.min()) / (2 * k) or 1.0]
        return out
    if n.startswith('fourier'):
        k = int(n[7:])
        yy = y - y.mean()
        F = np.abs(np.fft.rfft(yy))
        j = int(np.argmax(F[1:]) + 1) if F.size > 1 else 1
        w = 2 * np.pi * j / ((x.max() - x.min()) * len(x) / max(len(x) - 1, 1)) if x.max() > x.min() else 1.0
        return [y.mean()] + [0.1] * (2 * k) + [w]
    if n.startswith('sin'):
        k = int(n[3:])
        yy = y - y.mean()
        F = np.abs(np.fft.rfft(yy)); j = int(np.argmax(F[1:]) + 1) if F.size > 1 else 1
        w = 2 * np.pi * j / (x.max() - x.min()) if x.max() > x.min() else 1.0
        return [v for i in range(k) for v in (np.std(y) * math.sqrt(2) / (i + 1), w * (i + 1), 0.0)]
    if n == 'logistic':
        return [y.max(), 1.0, float(np.median(x))]
    return list(_R.rs.random_sample(len(info['coeffs'])) * 0 + 0.5) if False else [0.5] * len(info['coeffs'])

def _cfit_value(f, x):
    h = f.h
    X = np.asarray(_n(x), dtype=float)
    shp = X.shape
    xv = X.ravel(order='F')
    if h['info'].get('nonpar'):
        v = h['pp'](xv)
    else:
        v = _fit_model_value(h['info'], h['beta'], xv)
    return _r(v.reshape(shp, order='F') if shp else v)

@bi('fit')
def _b_fit(x, y, ft, *a, nargout=1):
    from scipy.optimize import least_squares
    _, o = _nv_opts(list(a))
    xv = np.asarray(_n(x), dtype=float).ravel(); yv = np.asarray(_n(y), dtype=float).ravel()
    ok = ~(np.isnan(xv) | np.isnan(yv))
    if 'exclude' in o:
        ex = np.asarray(_n(o['exclude'])).ravel()
        if ex.dtype == bool or set(np.unique(ex)) <= {0.0, 1.0} and ex.size == xv.size:
            ok &= ~ex.astype(bool)
        else:
            ok[(ex - 1).astype(int)] = False
    xv, yv = xv[ok], yv[ok]
    info = dict(_ftype_info(ft))
    n = xv.size
    h = {'model': 'cfit', 'info': info}
    if info.get('nonpar'):
        from scipy import interpolate as _ip
        order = np.argsort(xv); xs, ys = xv[order], yv[order]
        nm = info['name']
        if nm == 'smoothingspline':
            sp = o.get('smoothingparam')
            if sp is not None:
                p = float(_f(sp))
                pp = _BI['csaps'](_r(xs.reshape(1, -1)), _r(ys.reshape(1, -1)), p) if 'csaps' in _BI else None
            try:
                from scipy.interpolate import make_smoothing_spline
                lam = None if sp is None else (1 - float(_f(sp))) / max(float(_f(sp)), 1e-12)
                spl = make_smoothing_spline(xs, ys, lam=lam)
                h['pp'] = lambda v: spl(v)
            except Exception:
                spl = _ip.UnivariateSpline(xs, ys)
                h['pp'] = lambda v: spl(v)
        elif nm == 'linearinterp':
            h['pp'] = lambda v: np.interp(v, xs, ys)
        elif nm == 'nearestinterp':
            fn_ = _ip.interp1d(xs, ys, kind='nearest', fill_value='extrapolate'); h['pp'] = lambda v: fn_(v)
        elif nm == 'pchipinterp':
            fn_ = _ip.PchipInterpolator(xs, ys); h['pp'] = lambda v: fn_(v)
        else:
            fn_ = _ip.CubicSpline(xs, ys); h['pp'] = lambda v: fn_(v)
        yhat = h['pp'](xv)
        h['beta'] = np.zeros(0); h['ci'] = np.zeros((2, 0)); p = 0
    elif info['linear']:
        k = len(info['coeffs']) - 1
        Xm = np.vander(xv, k + 1)
        beta, *_ = np.linalg.lstsq(Xm, yv, rcond=None)
        yhat = Xm @ beta
        p = k + 1
        res = yv - yhat
        s2 = res @ res / max(n - p, 1)
        cov = s2 * np.linalg.pinv(Xm.T @ Xm)
        h['beta'] = beta; h['cov'] = cov
    else:
        p = len(info['coeffs'])
        b0 = _flat(o['startpoint']).astype(float) if 'startpoint' in o else np.array(_fit_start(info, xv, yv), dtype=float)
        lo = _flat(o['lower']).astype(float) if 'lower' in o else -np.inf * np.ones(p)
        hi = _flat(o['upper']).astype(float) if 'upper' in o else np.inf * np.ones(p)
        b0 = np.clip(b0, lo + 1e-12 * np.isfinite(lo), hi - 1e-12 * np.isfinite(hi))
        fun = lambda b: _fit_model_value(info, b, xv) - yv
        method = 'trf' if (np.isfinite(lo).any() or np.isfinite(hi).any()) else 'lm'
        try:
            r = least_squares(fun, b0, bounds=(lo, hi) if method == 'trf' else (-np.inf, np.inf), method=method, xtol=1e-12, ftol=1e-12, max_nfev=4000)
        except Exception as ex:
            raise MError('fit failed: %s' % ex)
        beta = r.x
        yhat = _fit_model_value(info, beta, xv)
        J = r.jac
        res = yv - yhat
        s2 = res @ res / max(n - p, 1)
        cov = s2 * np.linalg.pinv(J.T @ J)
        h['beta'] = beta; h['cov'] = cov
    res = yv - yhat
    sse = float(res @ res)
    sst = float(np.sum((yv - yv.mean()) ** 2))
    dfe = n - p
    gof = MStruct({'sse': sse, 'rsquare': 1 - sse / sst if sst > 0 else np.nan, 'dfe': float(dfe),
                   'adjrsquare': 1 - (sse / max(dfe, 1)) / (sst / max(n - 1, 1)) if sst > 0 else np.nan, 'rmse': math.sqrt(sse / dfe) if dfe > 0 else np.nan})
    if not info.get('nonpar'):
        tq = _sp_stats().t.ppf(0.975, max(dfe, 1))
        se = np.sqrt(np.clip(np.diag(h['cov']), 0, None))
        h['ci'] = np.vstack([h['beta'] - tq * se, h['beta'] + tq * se])
        h['s2'] = sse / max(dfe, 1); h['dfe'] = dfe
    h['x'] = xv; h['y'] = yv
    F = MStruct({c: float(b) for c, b in zip(info['coeffs'], h['beta'])}, h)
    out = [F, gof, MStruct({'numobs': float(n), 'numparam': float(p), 'residuals': _r(res.reshape(-1, 1))})]
    return tuple(out[:nargout]) if nargout > 1 else F

def _is_cfit(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'cfit'

def _is_fittype(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'fittype'

@bi('coeffvalues')
def _b_coeffvalues(f, nargout=1):
    return _r(np.asarray(f.h['beta'], dtype=float).reshape(1, -1))

@bi('coeffnames')
def _b_coeffnames(f, nargout=1):
    return MCell(np.array(f.h['info']['coeffs'], dtype=object).reshape(-1, 1))

@bi('formula')
def _b_formula(f, nargout=1):
    return f.h['info']['expr']

@bi('confint')
def _b_confint(f, level=0.95, nargout=1):
    h = f.h
    if float(_f(level)) == 0.95:
        return _r(h['ci'])
    tq = _sp_stats().t.ppf(0.5 + float(_f(level)) / 2, max(h['dfe'], 1))
    se = np.sqrt(np.clip(np.diag(h['cov']), 0, None))
    return _r(np.vstack([h['beta'] - tq * se, h['beta'] + tq * se]))

@bi('predint')
def _b_predint(f, x, level=0.95, intopt='observation', *a, nargout=1):
    h = f.h
    xv = np.asarray(_n(x), dtype=float).ravel()
    info = h['info']
    beta = h['beta']; eps = 1e-6
    J = np.zeros((xv.size, beta.size))
    base = _fit_model_value(info, beta, xv)
    for j in range(beta.size):
        b2 = beta.copy(); d = eps * max(1, abs(beta[j])); b2[j] += d
        J[:, j] = (_fit_model_value(info, b2, xv) - base) / d
    var = np.einsum('ij,jk,ik->i', J, h['cov'], J)
    if _s(intopt).lower().startswith('obs'):
        var = var + h['s2']
    tq = _sp_stats().t.ppf(0.5 + float(_f(level)) / 2, max(h['dfe'], 1))
    out = np.column_stack([base - tq * np.sqrt(var), base + tq * np.sqrt(var)])
    return (_r(out), _r(base.reshape(-1, 1))) if nargout >= 2 else _r(out)

@bi('differentiate')
def _b_differentiate(f, x, nargout=1):
    xv = np.asarray(_n(x), dtype=float).ravel()
    d = 1e-6 * np.maximum(1, np.abs(xv))
    v = (np.asarray(_n(_cfit_value(f, xv + d)), float) - np.asarray(_n(_cfit_value(f, xv - d)), float)) / (2 * d)
    return _r(v.reshape(-1, 1))

@bi('integrate')
def _b_integrate(f, x, x0, nargout=1):
    from scipy.integrate import quad
    xv = np.asarray(_n(x), dtype=float).ravel()
    a0 = float(_f(x0))
    v = [quad(lambda t: float(_f(_cfit_value(f, t))), a0, xi)[0] for xi in xv]
    return _r(np.array(v).reshape(-1, 1))

_feval_cf0 = _BI.get('feval')
@bi('feval')
def _b_feval_cf(f, *a, nargout=1):
    if _is_cfit(f):
        return _cfit_value(f, a[0])
    return _feval_cf0(f, *a, nargout=nargout)

_idx_cf0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MStruct and type(A.h) is dict and A.h.get('model') == 'cfit' and not (callable(args) and type(args) is not list) and len(args) == 1:
        return _cfit_value(A, args[0])
    return _idx_cf0(A, args, nargout)

_plot_cf0 = _BI['plot']
@bi('plot')
def _b_plot_cf(*a, nargout=0):
    if a and _is_cfit(a[0]):
        f = a[0]; rest = list(a[1:])
        xs = np.asarray(_n(rest[0]), float).ravel() if len(rest) >= 2 and type(rest[0]) is not str else f.h['x']
        ys = np.asarray(_n(rest[1]), float).ravel() if len(rest) >= 2 and type(rest[1]) is not str else (f.h['y'] if not rest or type(rest[0]) is str else None)
        hold = _gca()['hold']
        if ys is not None:
            _plot_cf0(_r(xs.reshape(1, -1)), _r(ys.reshape(1, -1)), '.', 'MarkerSize', 12.0, 'Color', np.array([[0.0, 0.0, 0.7]]), 'DisplayName', 'data', nargout=0)
            _BI['hold']('on', nargout=0)
        g = np.linspace(xs.min(), xs.max(), 300)
        _plot_cf0(_r(g.reshape(1, -1)), _r(np.asarray(_n(_cfit_value(f, g)), float).reshape(1, -1)), '-r', 'LineWidth', 1.5, 'DisplayName', 'fitted curve', nargout=0)
        if not hold:
            _BI['hold']('off', nargout=0)
        _BI['legend']('show', nargout=0)
        return None
    return _plot_cf0(*a, nargout=nargout)

def _cfit_disp(name, f):
    h = f.h; info = h['info']
    lines = ['%s = ' % name, '', '     %s:' % info['title']]
    if info.get('nonpar'):
        lines += ['     %s(x) = %s' % (name, info['expr'])]
    else:
        lines += ['     %s(x) = %s' % (name, info['expr']), '     Coefficients (with 95% confidence bounds):']
        for c, b, lo, hi in zip(info['coeffs'], h['beta'], h['ci'][0], h['ci'][1]):
            lines.append('       %s = %12.4g  (%.4g, %.4g)' % (c.rjust(3), b, lo, hi))
    return '\n'.join(lines) + '\n\n'

_dispstr_cf0 = _dispstr
def _dispstr(name, x):
    if _is_cfit(x):
        return _cfit_disp(name, x)
    if _is_fittype(x):
        i = x.h['info']
        return '%s = \n\n     %s:\n     %s(%s) = %s\n\n' % (name, i['title'], name, ','.join(i['coeffs'] + [i['indep']]), i['expr'])
    return _dispstr_cf0(name, x)

_class_cf0 = _class
def _class(x):
    if _is_cfit(x):
        return 'cfit'
    if _is_fittype(x):
        return 'fittype'
    return _class_cf0(x)

# ---------------------------------------------------------------- numbers and text
@bi('dec2bin')
def _b_dec2bin(d, n=None, nargout=1):
    v = [int(x) for x in _flat(d)]
    w = max([len(bin(x)[2:]) for x in v] + [int(_f(n)) if n is not None else 1])
    s = [bin(x)[2:].zfill(w) for x in v]
    return s[0] if len(s) == 1 else MCell(np.array(s, dtype=object).reshape(-1, 1))

@bi('bin2dec')
def _b_bin2dec(s, nargout=1):
    if type(s) is MCell:
        return _r(np.array([float(int(_s(x).replace(' ', ''), 2)) for x in s.a.flat]).reshape(-1, 1))
    return float(int(_s(s).replace(' ', ''), 2))

@bi('dec2hex')
def _b_dec2hex(d, n=None, nargout=1):
    v = [int(x) for x in _flat(d)]
    w = max([len('%X' % x) for x in v] + [int(_f(n)) if n is not None else 1])
    s = [('%X' % x).zfill(w) for x in v]
    return s[0] if len(s) == 1 else MCell(np.array(s, dtype=object).reshape(-1, 1))

@bi('hex2dec')
def _b_hex2dec(s, nargout=1):
    if type(s) is MCell:
        return _r(np.array([float(int(_s(x), 16)) for x in s.a.flat]).reshape(-1, 1))
    return float(int(_s(s), 16))

@bi('dec2base')
def _b_dec2base(d, base, n=None, nargout=1):
    b = int(_f(base)); digs = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    def conv(x):
        x = int(x)
        if x == 0:
            return '0'
        out = ''
        while x:
            out = digs[x % b] + out; x //= b
        return out
    s = [conv(x) for x in _flat(d)]
    w = max([len(t) for t in s] + [int(_f(n)) if n is not None else 1])
    s = [t.zfill(w) for t in s]
    return s[0] if len(s) == 1 else MCell(np.array(s, dtype=object).reshape(-1, 1))

@bi('base2dec')
def _b_base2dec(s, base, nargout=1):
    return float(int(_s(s), int(_f(base))))

@bi('rat')
def _b_rat(x, tol=None, nargout=1):
    from fractions import Fraction
    v = _flat(x).astype(float)
    t = 1e-6 * np.linalg.norm(v, 1) if tol is None else float(_f(tol))
    fr = [Fraction(float(a)).limit_denominator(int(max(1, 1 / max(t, 1e-15)))) for a in v]
    if nargout >= 2:
        A = np.asarray(_n(x), dtype=float)
        N = np.array([f.numerator for f in fr], dtype=float).reshape(A.shape if A.ndim else (1, 1), order='F')
        D = np.array([f.denominator for f in fr], dtype=float).reshape(A.shape if A.ndim else (1, 1), order='F')
        return _r(N), _r(D)
    return '  '.join(('%d' % f.numerator) if f.denominator == 1 else ('%d/%d' % (f.numerator, f.denominator)) for f in fr)

@bi('rats')
def _b_rats(x, strlen=13, nargout=1):
    from fractions import Fraction
    out = []
    for a in _flat(x).astype(float):
        f = Fraction(float(a)).limit_denominator(10 ** 5)
        t = ('%d' % f.numerator) if f.denominator == 1 else ('%d/%d' % (f.numerator, f.denominator))
        out.append(t.rjust(int(_f(strlen)) + 1))
    return ''.join(out)

@bi('strtok')
def _b_strtok(s, delim=None, nargout=1):
    t = _s(s)
    ds = _s(delim) if delim is not None else ' \t\n\x0b\x0c\r\x00'
    i = 0
    while i < len(t) and t[i] in ds:
        i += 1
    j = i
    while j < len(t) and t[j] not in ds:
        j += 1
    tok, rem = t[i:j], t[j:]
    return (tok, rem) if nargout >= 2 else tok

@bi('strjust')
def _b_strjust(s, how='right', nargout=1):
    t = _s(s); h = _s(how).lower(); n = len(t); core = t.strip(' ')
    return core.rjust(n) if h == 'right' else (core.ljust(n) if h == 'left' else core.center(n))

@bi('mat2cell')
def _b_mat2cell(A, *dims, nargout=1):
    X = A.a if type(A) is MCell else np.asarray(_n(A))
    if X.ndim < 2:
        X = X.reshape(1, -1)
    rs = [int(v) for v in _flat(dims[0])] if dims else [X.shape[0]]
    cs = [int(v) for v in _flat(dims[1])] if len(dims) > 1 else [X.shape[1]]
    if sum(rs) != X.shape[0] or sum(cs) != X.shape[1]:
        raise MError('Input arguments, D1 through D2, must sum to each dimension of the input matrix size.')
    out = np.empty((len(rs), len(cs)), dtype=object)
    r0 = 0
    for i, r in enumerate(rs):
        c0 = 0
        for j, c in enumerate(cs):
            blk = X[r0:r0 + r, c0:c0 + c]
            out[i, j] = MCell(blk.copy()) if type(A) is MCell else (_r(blk.copy()) if type(A) is not str else ''.join(blk.ravel()))
            c0 += c
        r0 += r
    return MCell(out)

@bi('textscan')
def _b_textscan(src, fmt='%f', *a, nargout=1):
    pos, o = _nv_opts(list(a))
    if type(src) in (float, int):
        fid = int(_f(src))
        ent = _FIDS.get(fid)
        if ent is None:
            raise MError('Invalid file identifier.')
        txt = ent['data'][ent['pos']:].decode('utf-8', errors='replace') if type(ent.get('data')) is bytes else str(ent.get('data', ''))
    else:
        txt = _s(src)
    delim = _s(o['delimiter']) if 'delimiter' in o else None
    hl = int(_f(o.get('headerlines', 0)))
    specs = re.findall(r'%(\*?)(\d*)(\.?\d*)([fdusqnc]|\[[^\]]*\])', _s(fmt))
    lines = txt.splitlines()[hl:]
    toks = []
    for ln in lines:
        if not ln.strip():
            continue
        toks.extend([t.strip() for t in (ln.split(delim) if delim else ln.split())])
    k = len(specs)
    cols = [[] for _ in range(k)]
    for i, t in enumerate(toks):
        j = i % k
        sk, _, _, ty = specs[j]
        if ty in ('f', 'd', 'u', 'n'):
            try:
                cols[j].append(float(t))
            except ValueError:
                cols[j].append(np.nan)
        else:
            cols[j].append(t.strip('"') if ty == 'q' else t)
    out = []
    for j, (sk, _, _, ty) in enumerate(specs):
        if sk:
            continue
        if ty in ('f', 'd', 'u', 'n'):
            out.append(_r(np.array(cols[j], dtype=float).reshape(-1, 1)))
        else:
            out.append(MCell(np.array(cols[j], dtype=object).reshape(-1, 1)))
    c = np.empty((1, len(out)), dtype=object)
    for i, v in enumerate(out):
        c[0, i] = v
    return MCell(c)

@bi('eomday')
def _b_eomday(y, m, nargout=1):
    import calendar as _cal
    Y = _flat(y).astype(int); M_ = _flat(m).astype(int)
    Y, M_ = np.broadcast_arrays(Y, M_)
    r = np.array([_cal.monthrange(int(a), int(b))[1] for a, b in zip(Y.ravel(), M_.ravel())], dtype=float)
    return _r(r.reshape(np.asarray(_n(y)).shape if np.asarray(_n(y)).size == r.size else (1, -1)))

@bi('date')
def _b_date(nargout=1):
    return time.strftime('%d-%b-%Y')

@bi('calendar')
def _b_calendar(*a, nargout=0):
    import calendar as _cal
    t = time.localtime()
    y = int(_f(a[0])) if a else t.tm_year
    m = int(_f(a[1])) if len(a) > 1 else t.tm_mon
    weeks = _cal.Calendar(6).monthdayscalendar(y, m)
    while len(weeks) < 6:
        weeks.append([0] * 7)
    if nargout:
        return _r(np.array(weeks, dtype=float))
    _out('                   %s\n     S     M    Tu     W    Th     F     S\n' % time.strftime('%b %Y', time.struct_time((y, m, 1, 0, 0, 0, 0, 1, -1))))
    for w in weeks:
        _out(''.join(('%6d' % d) for d in w) + '\n')
    return None

# ---------------------------------------------------------------- files (virtual folder)
_FS_DEL = set()
def _fs_names():
    return sorted(_FS.keys())

def _wild(pat):
    return re.compile('^' + re.escape(pat).replace('\\*', '.*').replace('\\?', '.') + '$')

@bi('dir', 'ls')
def _b_dir(name='.', nargout=0):
    pat = _s(name).strip().rstrip('/')
    names = _fs_names()
    if pat in ('', '.'):
        sel = [n for n in names if '/' not in n]
        folders = sorted(set(n.split('/')[0] for n in names if '/' in n))
        prefix = ''
    elif any(c in pat for c in '*?'):
        rx = _wild(pat)
        sel = [n for n in names if rx.match(n)]; folders = []; prefix = ''
    else:
        prefix = pat + '/'
        sel = [n for n in names if n.startswith(prefix) and '/' not in n[len(prefix):]]
        folders = sorted(set(n[len(prefix):].split('/')[0] for n in names if n.startswith(prefix) and '/' in n[len(prefix):]))
        if not sel and not folders and pat in _FS:
            sel = [pat]; prefix = ''
    entries = [(f, True, 0) for f in folders] + [(n, False, len(_FS[n])) for n in sel]
    if nargout == 0:
        items = [('%s' % e[0].split('/')[-1]) for e in entries]
        _out(('\n' + '  '.join(items) + '\n\n') if items else '\n')
        return None
    rows = []
    today = time.strftime('%d-%b-%Y %H:%M:%S')
    for nm, isd, b in entries:
        rows.append(MStruct({'name': nm.split('/')[-1], 'folder': '/MATLAB Drive' + ('/' + prefix.rstrip('/') if prefix else ''), 'date': today,
                             'bytes': float(b), 'isdir': isd, 'datenum': 739000.0}))
    if not rows:
        return MStructArr(np.empty((0, 1), dtype=object), ['name', 'folder', 'date', 'bytes', 'isdir', 'datenum'])
    if len(rows) == 1:
        return rows[0]
    return MStructArr(np.array(rows, dtype=object).reshape(-1, 1), ['name', 'folder', 'date', 'bytes', 'isdir', 'datenum'])

@bi('mkdir')
def _b_mkdir(*a, nargout=0):
    return (True, '', '') if nargout >= 2 else (True if nargout else None)

@bi('copyfile')
def _b_copyfile(src, dst, *a, nargout=0):
    s_, d = _s(src), _s(dst).rstrip('/')
    if s_ not in _FS:
        raise MError("No matching files named '%s' were found." % s_)
    target = d + '/' + s_.split('/')[-1] if (d in ('.', '') or any(n.startswith(d + '/') for n in _FS)) and not d.endswith(('.m', '.csv', '.txt', '.mat', '.json', '.dat', '.mod')) else d
    if target.startswith('./'):
        target = target[2:]
    _FS[target] = _FS[s_]
    _FS_DIRTY.add(target)
    return True if nargout else None

@bi('movefile')
def _b_movefile(src, dst, *a, nargout=0):
    s_ = _s(src)
    _b_copyfile(src, dst)
    d = _s(dst).rstrip('/')
    target = d if d in _FS else d + '/' + s_.split('/')[-1]
    if target != s_:
        _FS.pop(s_, None); _FS_DEL.add(s_); _FS_DIRTY.discard(s_)
    return True if nargout else None

_delete_fs0 = _BI.get('delete')
@bi('delete')
def _b_delete_fs(*a, nargout=0):
    if a and type(a[0]) is str:
        for nm in a:
            pat = _s(nm)
            rx = _wild(pat)
            hit = [n for n in list(_FS) if rx.match(n)]
            if not hit and '*' not in pat:
                _warn("File '%s' not found." % pat)
            for n in hit:
                _FS.pop(n, None); _FS_DEL.add(n); _FS_DIRTY.discard(n)
        return None
    return _delete_fs0(*a, nargout=nargout) if _delete_fs0 else None

@bi('tempname')
def _b_tempname(*a, nargout=1):
    return 'tp' + ''.join('%x' % _R.rs.randint(16) for _ in range(12))

@bi('tempdir')
def _b_tempdir(nargout=1):
    return '/tmp/'

@bi('what')
def _b_what(*a, nargout=0):
    ms = [n for n in _fs_names() if n.endswith('.m') and '/' not in n]
    mats = [n for n in _fs_names() if n.endswith('.mat') and '/' not in n]
    if nargout:
        return MStruct({'path': '/MATLAB Drive', 'm': MCell(np.array(ms, dtype=object).reshape(-1, 1)), 'mat': MCell(np.array(mats, dtype=object).reshape(-1, 1))})
    _out('\nMATLAB Code files in the current folder /MATLAB Drive\n\n' + '  '.join(m[:-2] for m in ms) + '\n\n')
    return None

_fs_dirty_json_tb0 = fs_dirty_json
def fs_dirty_json():
    d = json.loads(_fs_dirty_json_tb0())
    if _FS_DEL:
        d['\u0000del'] = sorted(_FS_DEL)
        _FS_DEL.clear()
    return json.dumps(d)

# ---------------------------------------------------------------- plots
@bi('polarplot', 'polar')
def _b_polarplot(th, r=None, *a, nargout=0):
    if r is None or type(r) is str:
        R_ = np.asarray(_n(th), float); T = np.linspace(0, 2 * np.pi, R_.size)
        rest = ([r] if type(r) is str else []) + list(a)
    else:
        T = np.asarray(_n(th), float); R_ = np.asarray(_n(r), float); rest = list(a)
    X, Y = R_ * np.cos(T), R_ * np.sin(T)
    rmax = float(np.nanmax(np.abs(R_))) if R_.size else 1
    hold = _gca()['hold']
    if not hold:
        _BI['cla'](nargout=0)
    _BI['hold']('on', nargout=0)
    g = np.linspace(0, 2 * np.pi, 200)
    grey = np.array([[0.85, 0.85, 0.85]])
    for k in (0.25, 0.5, 0.75, 1.0):
        _BI['plot'](_r((k * rmax * np.cos(g)).reshape(1, -1)), _r((k * rmax * np.sin(g)).reshape(1, -1)), '-', 'Color', grey, 'HandleVisibility', 'off', nargout=0)
    for ang in range(0, 360, 30):
        a_ = math.radians(ang)
        _BI['plot'](_r(np.array([[0, rmax * math.cos(a_)]])), _r(np.array([[0, rmax * math.sin(a_)]])), '-', 'Color', grey, 'HandleVisibility', 'off', nargout=0)
        _BI['text'](1.08 * rmax * math.cos(a_), 1.08 * rmax * math.sin(a_), '%d°' % ang, 'HorizontalAlignment', 'center', 'FontSize', 8.0, nargout=0)
    _BI['plot'](_r(X.reshape(1, -1)), _r(Y.reshape(1, -1)), *rest, nargout=0)
    if not hold:
        _BI['hold']('off', nargout=0)
    _BI['axis']('equal', nargout=0); _BI['axis']('off', nargout=0)
    return None

@bi('bar3')
def _b_bar3(*a, nargout=0):
    Z = np.asarray(_n(a[-1] if len(a) and type(a[-1]) is not str else a[0]), float)
    if Z.ndim == 1 or Z.shape[0] == 1:
        Z = Z.reshape(-1, 1)
    m, n = Z.shape
    w = 0.4
    for j in range(n):
        for i in range(m):
            x0, y0, h = j + 1, i + 1, Z[i, j]
            xs = np.array([[x0 - w, x0 + w, x0 + w, x0 - w, x0 - w]])
            ys = np.array([[y0 - w, y0 - w, y0 + w, y0 + w, y0 - w]])
            _BI['plot3'](_r(np.hstack([xs, xs]).reshape(1, -1)), _r(np.hstack([ys, ys]).reshape(1, -1)), _r(np.hstack([np.zeros((1, 5)), np.full((1, 5), h)]).reshape(1, -1)), '-', 'Color', np.array([[0, 0.447, 0.741]]), nargout=0)
            _BI['hold']('on', nargout=0)
            for k in range(4):
                _BI['plot3'](_r(np.array([[xs[0, k], xs[0, k]]])), _r(np.array([[ys[0, k], ys[0, k]]])), _r(np.array([[0, h]])), '-', 'Color', np.array([[0, 0.447, 0.741]]), nargout=0)
    _BI['hold']('off', nargout=0)
    _BI['view'](3.0, nargout=0)
    return None

@bi('pie3')
def _b_pie3(x, *a, nargout=0):
    return _BI['pie'](x, *a, nargout=nargout)

@bi('boxchart')
def _b_boxchart(*a, nargout=0):
    if len(a) >= 2 and type(a[1]) is not str and np.asarray(_n(a[0])).size == np.asarray(_n(a[1])).size and np.asarray(_n(a[0])).ndim and np.asarray(_n(a[1])).size > 1:
        return _BI['boxplot'](a[1], a[0], nargout=0)
    return _BI['boxplot'](a[0], nargout=0)

@bi('swarmchart')
def _b_swarmchart(x, y, *a, nargout=0):
    X = np.asarray(_n(x), float).ravel(); Y = np.asarray(_n(y), float).ravel()
    J = X + (_R.rs.random_sample(X.size) - 0.5) * 0.5
    return _BI['scatter'](_r(J.reshape(1, -1)), _r(Y.reshape(1, -1)), *a, nargout=nargout)

@bi('bubblechart')
def _b_bubblechart(x, y, sz, *a, nargout=0):
    S = np.asarray(_n(sz), float).ravel()
    area = 20 + 600 * (S - S.min()) / (S.max() - S.min() if S.max() > S.min() else 1)
    return _BI['scatter'](x, y, _r(area.reshape(1, -1)), *a, nargout=nargout)

@bi('imshow')
def _b_imshow(I, *a, nargout=0):
    X = np.asarray(_n(I), float)
    _BI['imagesc'](_r(X), nargout=0)
    if X.ndim == 2:
        _BI['colormap']('gray', nargout=0)
    _BI['axis']('image', nargout=0); _BI['axis']('off', nargout=0)
    return None

@bi('fill3')
def _b_fill3(x, y, z, c=None, *a, nargout=0):
    X = np.asarray(_n(x), float).ravel(); Y = np.asarray(_n(y), float).ravel(); Z = np.asarray(_n(z), float).ravel()
    X, Y, Z = np.append(X, X[0]), np.append(Y, Y[0]), np.append(Z, Z[0])
    return _BI['plot3'](_r(X.reshape(1, -1)), _r(Y.reshape(1, -1)), _r(Z.reshape(1, -1)), '-', nargout=nargout)

@bi('fsurf', 'ezsurf', 'fmesh')
def _b_fsurf(f, lims=None, *a, nargout=0):
    L = _flat(lims).astype(float) if lims is not None and type(lims) is not str else np.array([-5, 5, -5, 5.0])
    if L.size == 2:
        L = np.concatenate([L, L])
    xs = np.linspace(L[0], L[1], 35); ys = np.linspace(L[2], L[3], 35)
    Xg, Yg = np.meshgrid(xs, ys)
    Z = np.asarray(_n(_callf(f, _r(Xg), _r(Yg))), float) * np.ones_like(Xg)
    return _BI['surf'](_r(Xg), _r(Yg), _r(Z), nargout=nargout)

# ---------------------------------------------------------------- signal processing
@bi('periodogram')
def _b_periodogram(x, window=None, nfft=None, fs=None, *a, nargout=0):
    import scipy.signal as sg
    xv = np.asarray(_n(x), float).ravel()
    F = 2 * np.pi if fs is None or (type(fs) is np.ndarray and fs.size == 0) else float(_f(fs))
    win = 'boxcar' if window is None or (type(window) is np.ndarray and window.size == 0) else np.asarray(_n(window), float).ravel()
    n_ = None if nfft is None or (type(nfft) is np.ndarray and nfft.size == 0) else int(_f(nfft))
    f, P = sg.periodogram(xv, fs=F, window=win, nfft=n_, detrend=False, scaling='density')
    if nargout:
        return (_r(P.reshape(-1, 1)), _r(f.reshape(-1, 1))) if nargout >= 2 else _r(P.reshape(-1, 1))
    _BI['plot'](_r(f.reshape(1, -1)), _r((10 * np.log10(P + 1e-300)).reshape(1, -1)), nargout=0)
    _BI['grid']('on', nargout=0); _BI['title']('Periodogram Power Spectral Density Estimate', nargout=0)
    _BI['xlabel']('Normalized Frequency (\\times\\pi rad/sample)' if fs is None else 'Frequency (Hz)', nargout=0); _BI['ylabel']('Power/frequency (dB)', nargout=0)
    return None

@bi('pwelch')
def _b_pwelch(x, window=None, noverlap=None, nfft=None, fs=None, *a, nargout=0):
    import scipy.signal as sg
    xv = np.asarray(_n(x), float).ravel()
    F = 2 * np.pi if fs is None or (type(fs) is np.ndarray and fs.size == 0) else float(_f(fs))
    if window is None or (type(window) is np.ndarray and window.size == 0):
        nper = max(8, xv.size // 4.5)
        win = sg.get_window('hamming', int(nper))
    elif np.asarray(_n(window)).size == 1:
        win = sg.get_window('hamming', int(_f(window)))
    else:
        win = np.asarray(_n(window), float).ravel()
    nov = None if noverlap is None or (type(noverlap) is np.ndarray and noverlap.size == 0) else int(_f(noverlap))
    n_ = None if nfft is None or (type(nfft) is np.ndarray and nfft.size == 0) else int(_f(nfft))
    f, P = sg.welch(xv, fs=F, window=win, noverlap=nov, nfft=n_, detrend=False)
    if nargout:
        return (_r(P.reshape(-1, 1)), _r(f.reshape(-1, 1))) if nargout >= 2 else _r(P.reshape(-1, 1))
    _BI['plot'](_r(f.reshape(1, -1)), _r((10 * np.log10(P + 1e-300)).reshape(1, -1)), nargout=0)
    _BI['grid']('on', nargout=0); _BI['title']('Welch Power Spectral Density Estimate', nargout=0)
    return None

@bi('xcorr', 'xcov')
def _b_xcorr(x, y=None, *a, nargout=1):
    rest = list(a)
    if type(y) is str or (y is not None and np.asarray(_n(y)).size == 1 and type(y) is not np.ndarray):
        rest = [y] + rest; y = None
    xv = np.asarray(_n(x), float).ravel()
    yv = xv if y is None else np.asarray(_n(y), float).ravel()
    maxlag = None; scale = 'none'
    for v in rest:
        if type(v) is str:
            scale = _s(v).lower()
        elif v is not None:
            maxlag = int(_f(v))
    n = max(xv.size, yv.size)
    xp = np.zeros(n); xp[:xv.size] = xv
    yp = np.zeros(n); yp[:yv.size] = yv
    full = np.correlate(xp, yp, mode='full')        # lags -(n-1)..(n-1)
    lags = np.arange(-(n - 1), n)
    if scale == 'biased':
        full = full / n
    elif scale == 'unbiased':
        full = full / (n - np.abs(lags))
    elif scale in ('coeff', 'normalized'):
        full = full / math.sqrt(np.sum(xv ** 2) * np.sum(yv ** 2))
    m = n - 1 if maxlag is None else maxlag
    keep = np.abs(lags) <= m
    r = full[keep]; L = lags[keep]
    shape = (-1, 1) if np.asarray(_n(x)).ndim == 2 and np.asarray(_n(x)).shape[1] == 1 else (1, -1)
    return (_r(r.reshape(shape)), _r(L.astype(float).reshape(shape))) if nargout >= 2 else _r(r.reshape(shape))

@bi('crosscorr')
def _b_crosscorr(x, y, *a, nargout=0):
    _, o = _nv_opts(list(a))
    L = int(_f(o.get('numlags', 20)))
    xv = np.asarray(_n(x), float).ravel(); yv = np.asarray(_n(y), float).ravel()
    xv = xv - xv.mean(); yv = yv - yv.mean(); n = xv.size
    d = math.sqrt((xv @ xv) * (yv @ yv))
    lags = np.arange(-L, L + 1)
    r = np.array([(np.sum(xv[max(0, -k):n - max(0, k)] * yv[max(0, k):n - max(0, -k)]) / d) for k in lags])
    b = 2 / math.sqrt(n)
    if nargout:
        out = [_r(r.reshape(-1, 1)), _r(lags.astype(float).reshape(-1, 1)), _r(np.array([[b], [-b]]))]
        return tuple(out[:nargout]) if nargout > 1 else out[0]
    _BI['stem'](_r(lags.astype(float).reshape(1, -1)), _r(r.reshape(1, -1)), 'filled', nargout=0)
    _BI['hold']('on', nargout=0)
    _BI['yline'](b, '--r', nargout=0); _BI['yline'](-b, '--r', nargout=0)
    _BI['hold']('off', nargout=0); _BI['title']('Sample Cross Correlation Function', nargout=0); _BI['xlabel']('Lag', nargout=0)
    return None

@bi('conv2')
def _b_conv2(*a, nargout=1):
    import scipy.signal as sg
    shape = 'full'
    args = [x for x in a if type(x) is not str]
    for x in a:
        if type(x) is str:
            shape = _s(x).lower()
    if len(args) == 3:
        u, v, A = [np.asarray(_n(x), float) for x in args]
        r = sg.convolve2d(sg.convolve2d(A, u.reshape(-1, 1), mode='full'), v.reshape(1, -1), mode='full')
        if shape == 'same':
            r0, c0 = int(math.ceil((u.size - 1) / 2)), int(math.ceil((v.size - 1) / 2))
            r = r[r0:r0 + A.shape[0], c0:c0 + A.shape[1]]
        return _r(r)
    A, B = [np.atleast_2d(np.asarray(_n(x), float)) for x in args]
    if shape == 'same':
        full = sg.convolve2d(A, B, mode='full')
        r0, c0 = int(math.ceil((B.shape[0] - 1) / 2)), int(math.ceil((B.shape[1] - 1) / 2))
        return _r(full[r0:r0 + A.shape[0], c0:c0 + A.shape[1]])
    return _r(sg.convolve2d(A, B, mode=shape))

@bi('filter2')
def _b_filter2(b, x, shape='same', nargout=1):
    B = np.atleast_2d(np.asarray(_n(b), float))
    return _b_conv2(_r(np.rot90(B, 2)), x, shape)

@bi('moment')
def _b_moment(x, order, *a, nargout=1):
    X = np.asarray(_n(x), float)
    if X.ndim == 2 and X.shape[0] == 1:
        X = X.reshape(-1, 1)
    k = int(_f(order))
    r = np.mean((X - X.mean(axis=0)) ** k, axis=0)
    return _r(r.reshape(1, -1))

# ---------------------------------------------------------------- special functions
def _spf(name, fn):
    def f(nu, x, *a, nargout=1):
        X = np.asarray(_n(x), dtype=complex if np.iscomplexobj(_n(x)) else float)
        r = fn(np.asarray(_n(nu), float), X)
        return _r(np.asarray(r))
    _BI[name] = f
def _sp_special():
    import scipy.special as sps
    return sps
_spf('besselj', lambda n, x: _sp_special().jv(n, x))
_spf('bessely', lambda n, x: _sp_special().yv(n, x))
_spf('besseli', lambda n, x: _sp_special().iv(n, x))
_spf('besselk', lambda n, x: _sp_special().kv(n, x))
_spf('besselh', lambda n, x: _sp_special().hankel1(n, x))
_spf('airy', lambda k, x: _sp_special().airy(x)[int(k.ravel()[0]) if k.size else 0])

@bi('legendre')
def _b_legendre(n, x, *a, nargout=1):
    N = int(_f(n)); X = np.asarray(_n(x), float).ravel()
    sps = _sp_special()
    out = np.vstack([sps.lpmv(m, N, X) * (1 if True else 1) for m in range(N + 1)])
    return _r(out)

@bi('expint')
def _b_expint(x, nargout=1):
    return _r(np.asarray(_sp_special().exp1(np.asarray(_n(x), float))))

@bi('psi')
def _b_psi(*a, nargout=1):
    sps = _sp_special()
    if len(a) == 1:
        return _r(np.asarray(sps.digamma(np.asarray(_n(a[0]), float))))
    return _r(np.asarray(sps.polygamma(int(_f(a[0])), np.asarray(_n(a[1]), float))))

# ---------------------------------------------------------------- argument validators
def _mustbe(name, test, msg):
    def f(*a, nargout=0):
        x = a[0]
        if not test(x, *a[1:]):
            raise MError(msg)
        return None
    _BI[name] = f
def _numv(x):
    return np.asarray(_n(x), dtype=float) if type(x) not in (str, MCell, MStruct) else None
_mustbe('mustBePositive', lambda x: _numv(x) is not None and np.all(_numv(x) > 0), 'Value must be positive.')
_mustbe('mustBeNonnegative', lambda x: _numv(x) is not None and np.all(_numv(x) >= 0), 'Value must be nonnegative.')
_mustbe('mustBeNegative', lambda x: _numv(x) is not None and np.all(_numv(x) < 0), 'Value must be negative.')
_mustbe('mustBeNonpositive', lambda x: _numv(x) is not None and np.all(_numv(x) <= 0), 'Value must be nonpositive.')
_mustbe('mustBeNonzero', lambda x: _numv(x) is not None and np.all(_numv(x) != 0), 'Value must not be zero.')
_mustbe('mustBeInteger', lambda x: _numv(x) is not None and np.all(np.mod(_numv(x), 1) == 0), 'Value must be integer.')
_mustbe('mustBeNumeric', lambda x: type(x) in (float, int, bool, complex) or (type(x) is np.ndarray and x.dtype.kind in 'fiuc') or type(x).__name__ == 'MInt', 'Value must be numeric.')
_mustbe('mustBeFinite', lambda x: _numv(x) is not None and np.all(np.isfinite(_numv(x))), 'Value must be finite.')
_mustbe('mustBeReal', lambda x: not np.iscomplexobj(_n(x)), 'Value must be real.')
_mustbe('mustBeNonempty', lambda x: _numel(x) > 0, 'Value must not be empty.')
_mustbe('mustBeVector', lambda x: len([d for d in _shape(x) if d != 1]) <= 1, 'Value must be a vector.')
_mustbe('mustBeScalarOrEmpty', lambda x: _numel(x) <= 1, 'Value must be a scalar or empty.')
_mustbe('mustBeText', lambda x: type(x) is str or type(x).__name__ == 'MStr' or (type(x) is MCell and all(type(v) is str for v in x.a.flat)), 'Value must be text.')
_mustbe('mustBeTextScalar', lambda x: type(x) is str or (type(x).__name__ == 'MStr' and x.a.size == 1), 'Value must be a single piece of text.')
_mustbe('mustBeFile', lambda x: _s(x) in _FS, 'The following files do not exist: %s' % '?')
_mustbe('mustBeMember', lambda x, s: bool(_t(_BI['ismember'](x, s))), 'Value must be a member of the specified set.')
_mustbe('mustBeInRange', lambda x, lo, hi, *a: np.all((_numv(x) >= _f(lo)) & (_numv(x) <= _f(hi))), 'Value must be in the specified range.')
_mustbe('mustBeGreaterThan', lambda x, c: np.all(_numv(x) > _f(c)), 'Value must be greater than the bound.')
_mustbe('mustBeGreaterThanOrEqual', lambda x, c: np.all(_numv(x) >= _f(c)), 'Value must be greater than or equal to the bound.')
_mustbe('mustBeLessThan', lambda x, c: np.all(_numv(x) < _f(c)), 'Value must be less than the bound.')
_mustbe('mustBeLessThanOrEqual', lambda x, c: np.all(_numv(x) <= _f(c)), 'Value must be less than or equal to the bound.')

# ---------------------------------------------------------------- linear algebra extras
@bi('hess')
def _b_hess(A, nargout=1):
    from scipy.linalg import hessenberg
    if nargout >= 2:
        H, P = hessenberg(np.asarray(_n(A), float), calc_q=True)
        return _r(P), _r(H)
    return _r(hessenberg(np.asarray(_n(A), float)))

@bi('funm')
def _b_funm(A, f, nargout=1):
    from scipy.linalg import funm
    fn = lambda v: np.asarray(_n(_callf(f, _r(np.asarray(v)))), dtype=complex)
    return _r(np.real_if_close(funm(np.asarray(_n(A), float), fn)))

@bi('normest')
def _b_normest(A, tol=None, nargout=1):
    return float(np.linalg.norm(np.asarray(_n(A), float), 2))

@bi('griddata')
def _b_griddata(x, y, v, xq, yq, method='linear', nargout=1):
    from scipy.interpolate import griddata as gd
    P = np.column_stack([np.asarray(_n(x), float).ravel(), np.asarray(_n(y), float).ravel()])
    XQ, YQ = np.asarray(_n(xq), float), np.asarray(_n(yq), float)
    XQ, YQ = np.broadcast_arrays(XQ, YQ)
    m = _s(method).lower()
    m = {'v4': 'cubic', 'natural': 'linear'}.get(m, m)
    r = gd(P, np.asarray(_n(v), float).ravel(), (XQ, YQ), method=m)
    return _r(np.asarray(r))

# ---------------------------------------------------------------- grouping
@bi('findgroups')
def _b_findgroups(*a, nargout=1):
    keys = []
    for g in a:
        if type(g) is MCell:
            keys.append([str(v) for v in g.a.ravel(order='F')])
        elif type(g).__name__ == 'MStr':
            keys.append(['' if v is None else v for v in g.a.ravel(order='F')])
        else:
            keys.append([float(v) for v in _flat(g)])
    tup = list(zip(*keys))
    uniq = sorted(set(tup), key=lambda t: tuple((0, v) if type(v) is float else (1, v) for v in t))
    idx = {u: i + 1 for i, u in enumerate(uniq)}
    G = np.array([float(idx[t]) for t in tup]).reshape(-1, 1)
    outs = [_r(G)]
    for j in range(len(keys)):
        col = [u[j] for u in uniq]
        outs.append(_r(np.array(col, dtype=float).reshape(-1, 1)) if type(col[0]) is float else MCell(np.array(col, dtype=object).reshape(-1, 1)))
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('splitapply')
def _b_splitapply(f, *a, nargout=1):
    G = _flat(a[-1]).astype(int)
    data = a[:-1]
    res = []
    for g in range(1, G.max() + 1):
        sel = np.where(G == g)[0]
        args = [_take_rows(d, sel) for d in data]
        res.append(_callf(f, *args))
    if all(type(r) in (float, int, bool) or (type(r) is np.ndarray and r.size == 1) for r in res):
        return _r(np.array([float(_f(r)) for r in res]).reshape(-1, 1))
    try:
        return _r(np.vstack([np.asarray(_n(r), float).reshape(1, -1) for r in res]))
    except Exception:
        c = np.empty((len(res), 1), dtype=object)
        for i, r in enumerate(res):
            c[i, 0] = r
        return MCell(c)

@bi('histcounts2')
def _b_histcounts2(x, y, *a, nargout=1):
    X = np.asarray(_n(x), float).ravel(); Y = np.asarray(_n(y), float).ravel()
    bins = 10
    if a and type(a[0]) is not str:
        v = np.asarray(_n(a[0]))
        bins = int(v.ravel()[0]) if v.size == 1 else [int(t) for t in v.ravel()]
        if len(a) > 1 and type(a[1]) is not str and np.asarray(_n(a[0])).size > 2:
            bins = [np.asarray(_n(a[0]), float).ravel(), np.asarray(_n(a[1]), float).ravel()]
    N, xe, ye = np.histogram2d(X, Y, bins=bins)
    out = [_r(N), _r(xe.reshape(1, -1)), _r(ye.reshape(1, -1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('histogram2')
def _b_histogram2(x, y, *a, nargout=0):
    N, xe, ye = _b_histcounts2(x, y, *a, nargout=3)
    xc = (np.asarray(_n(xe)).ravel()[:-1] + np.asarray(_n(xe)).ravel()[1:]) / 2
    yc = (np.asarray(_n(ye)).ravel()[:-1] + np.asarray(_n(ye)).ravel()[1:]) / 2
    _BI['imagesc'](_r(xc.reshape(1, -1)), _r(yc.reshape(1, -1)), _r(np.asarray(_n(N)).T), nargout=0)
    _BI['axis']('xy', nargout=0); _BI['colorbar'](nargout=0)
    return None

# ---------------------------------------------------------------- delay differential equations
@bi('dde23', 'ddesd')
def _b_dde23(ddefun, lags, history, tspan, *a, nargout=1):
    from scipy.integrate import solve_ivp
    L = np.sort(_flat(lags).astype(float))
    t0, tf = [float(v) for v in _flat(tspan)[[0, -1]]]
    if callable(history) or type(history).__name__ == 'MFunc':
        hfun = lambda t: np.asarray(_n(_callf(history, float(t))), float).ravel()
    elif type(history) is MStruct and 'x' in history.f:
        hx = np.asarray(_n(history.f['x']), float).ravel(); hy = np.asarray(_n(history.f['y']), float)
        hfun = lambda t: np.array([np.interp(t, hx, hy[k]) for k in range(hy.shape[0])])
    else:
        hv = np.asarray(_n(history), float).ravel()
        hfun = lambda t: hv
    T_all = [t0]; Y_all = [hfun(t0)]
    segs = []
    def past(t):
        if t <= t0:
            return hfun(t)
        for (ta, tb, sol) in reversed(segs):
            if ta - 1e-12 <= t <= tb + 1e-12:
                return sol(t)
        return segs[-1][2](segs[-1][1])
    def rhs(t, y):
        Z = np.column_stack([past(t - l) for l in L]) if L.size else np.zeros((y.size, 0))
        return np.asarray(_n(_callf(ddefun, float(t), _r(y.reshape(-1, 1)), _r(Z))), float).ravel()
    tcur, ycur = t0, Y_all[0]
    step = L.min() if L.size and L.min() > 0 else (tf - t0)
    while tcur < tf - 1e-12:
        tb = min(tcur + step, tf)
        r = solve_ivp(rhs, (tcur, tb), ycur, rtol=1e-6, atol=1e-8, dense_output=True)
        if not r.success:
            raise MError('dde23 failed: %s' % r.message)
        segs.append((tcur, tb, r.sol))
        T_all.extend(r.t[1:]); Y_all.extend(list(r.y[:, 1:].T))
        tcur, ycur = tb, r.y[:, -1]
    T = np.array(T_all); Y = np.array(Y_all).T
    sol = MStruct({'solver': 'dde23', 'x': _r(T.reshape(1, -1)), 'y': _r(Y), 'history': history, 'discont': _r(L.reshape(1, -1))},
                  {'model': 'ddesol', 'segs': segs, 'hist': hfun, 't0': t0})
    return sol

_deval_dde0 = _BI.get('deval')
@bi('deval')
def _b_deval_dde(sol, xint=None, idx=None, nargout=1):
    if type(sol) is MStruct and type(sol.h) is dict and sol.h.get('model') == 'ddesol':
        xs = np.asarray(_n(xint), float).ravel()
        out = []
        for t in xs:
            if t <= sol.h['t0']:
                out.append(sol.h['hist'](t)); continue
            for (ta, tb, s_) in sol.h['segs']:
                if ta - 1e-12 <= t <= tb + 1e-12:
                    out.append(s_(t)); break
            else:
                out.append(sol.h['segs'][-1][2](sol.h['segs'][-1][1]))
        Y = np.array(out).T
        if idx is not None:
            Y = Y[(_flat(idx).astype(int) - 1)]
        return _r(Y)
    return _deval_dde0(sol, xint, idx, nargout=nargout) if idx is not None else _deval_dde0(sol, xint, nargout=nargout)

_init_ns()

# ---------------------------------------------------------------- symbolic transforms
def _sym_var(e, default):
    sp = _sy()
    fs = sorted(e.free_symbols, key=lambda s_: s_.name)
    for nm in default:
        for s_ in fs:
            if s_.name == nm:
                return s_
    return fs[0] if fs else sp.Symbol(default[0])

def _symtrans(kind, f, *a):
    sp = _sy()
    M = _symm(f)
    ins = [] if kind == 'laplacian' else [_se(v) for v in a]
    out = []
    for e in M:
        if kind == 'laplace':
            t = ins[0] if ins else _sym_var(e, ['t'])
            s_ = ins[1] if len(ins) > 1 else sp.Symbol('s')
            r = sp.laplace_transform(e, t, s_, noconds=True)
        elif kind == 'ilaplace':
            s_ = ins[0] if ins else _sym_var(e, ['s'])
            t = ins[1] if len(ins) > 1 else sp.Symbol('t')
            r = sp.inverse_laplace_transform(e, s_, t)
            r = r.subs(sp.Heaviside(t), 1)
        elif kind == 'fourier':
            x = ins[0] if ins else _sym_var(e, ['x', 't'])
            w = ins[1] if len(ins) > 1 else sp.Symbol('w')
            r = sp.fourier_transform(e, x, w / (2 * sp.pi))       # MATLAB convention: F(w) = int f(x) exp(-i w x) dx
        elif kind == 'ifourier':
            w = ins[0] if ins else _sym_var(e, ['w'])
            x = ins[1] if len(ins) > 1 else sp.Symbol('x')
            r = sp.inverse_fourier_transform(e, w, x / (2 * sp.pi))
        elif kind == 'ztrans':
            n = ins[0] if ins else _sym_var(e, ['n'])
            z = ins[1] if len(ins) > 1 else sp.Symbol('z')
            k = sp.Symbol('k_', integer=True, nonnegative=True)
            r = sp.summation(e.subs(n, k) * z ** (-k), (k, 0, sp.oo))
            r = r.args[0][0] if isinstance(r, sp.Piecewise) else r
        elif kind == 'laplacian':
            vs = list(_symm(a[0])) if a else sorted(e.free_symbols, key=lambda s_: s_.name)
            r = sum(sp.diff(e, v, 2) for v in vs)
        else:
            raise MError(kind)
        out.append(sp.simplify(r))
    return _mk(sp.ImmutableMatrix(M.shape[0], M.shape[1], out))

for _stk in ('laplace', 'ilaplace', 'fourier', 'ifourier', 'ztrans', 'laplacian'):
    def _mksymtr(k):
        return lambda f, *a, nargout=1: _symtrans(k, f, *a)
    _BI[_stk] = _mksymtr(_stk)
_init_ns()
