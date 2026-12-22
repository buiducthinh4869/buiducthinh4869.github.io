# -*- coding: utf-8 -*-
"""
mlrt.py — MATLAB-semantics runtime on NumPy/SciPy for the EconLab simulator.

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
                if not (k >= 1 and k < 9e15):
                    raise _badidx(k, d + 1)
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
            if type(i) is float and type(j) is float and 1.0 <= i < 9e15 and 1.0 <= j < 9e15:
                ii = int(i)
                jj = int(j)
                if ii == i and jj == j and 1 <= ii <= A.shape[0] and 1 <= jj <= A.shape[1]:
                    return A.item(ii - 1, jj - 1)
        elif n == 1:
            k = args[0]
            if type(k) is float and 1.0 <= k < 9e15:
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
        # MATLAB dem phan tu moi cua mang char bang char(0), khong phai dau cach
        return ''.join(str(c) if not isinstance(c, np.ndarray) else '\x00' for c in res.ravel(order='F'))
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
            if type(i) is float and type(j) is float and 1.0 <= i < 9e15 and 1.0 <= j < 9e15:
                ii, jj = int(i), int(j)
                if ii == i and jj == j and 1 <= ii <= A.shape[0] and 1 <= jj <= A.shape[1]:
                    if not own:
                        A = A.copy()
                    A[ii - 1, jj - 1] = R
                    return A
        elif n == 1 and A.ndim == 2:
            k = args[0]
            if type(k) is float and 1.0 <= k < 9e15:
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
            return 'Inf' if v > 0 else '-Inf'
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
    def nrm(self, shape=None):
        if shape is None: return float(_ml_randn(1)[0])
        if type(shape) is not tuple: return _ml_randn(shape)
        return _ml_randn(int(np.prod(shape))).reshape(shape, order='F')
    def ints(self, lo, hi, n):
        """n integers lo..hi (inclusive), as MATLAB's randi: lo + floor((hi-lo+1)*rand)"""
        return np.minimum(lo + np.floor((hi - lo + 1) * self.rs.random_sample(int(n))), hi)
    def perm(self, n):
        return np.argsort(self.rs.random_sample(int(n)), kind='stable')
_R = _RNG()

_ZIG = {}
def _zig_tables():
    if not _ZIG:
        r = 3.6541528853610088
        f = lambda z: math.exp(-0.5 * z * z)
        v = r * f(r) + math.sqrt(math.pi / 2) * math.erfc(r / math.sqrt(2))
        x = [v / f(r), r]
        for _ in range(254):
            x.append(math.sqrt(-2 * math.log(v / x[-1] + f(x[-1]))))
        X = np.array(x[:256][::-1])
        _ZIG.update(r=r, X=X, L=np.concatenate([[0.0], X[:-1]]))
    return _ZIG

def _ml_randn(n):
    """n standard normals from the Mersenne Twister by the 256-layer ziggurat, as MATLAB's default randn"""
    n = int(n)
    Z = _zig_tables(); X = Z['X']; L = Z['L']; r = Z['r']
    rs = _R.rs
    out = np.empty(n)
    done = 0
    while done < n:
        need = n - done
        m = int(need * 1.04) + 64
        st = rs.get_state()
        u = rs.random_sample(m)
        j = ((u * 9007199254740992.0).astype(np.uint64) >> np.uint64(18)).astype(np.int64) & 255
        v = (2 * u - 1) * X[j]
        rej = np.flatnonzero(np.abs(v) >= L[j])
        p = 0; k = 0
        while need and p < m:
            while k < rej.size and rej[k] < p: k += 1
            q = int(rej[k]) if k < rej.size else m
            t = min(q - p, need)
            out[done:done + t] = v[p:p + t]
            done += t; need -= t; p += t
            if not need or q >= m: break
            jj = int(j[q]); z = float(v[q]); p2 = q + 1
            if jj == 255:
                ok = False
                while p2 + 1 < m:
                    a = -math.log(u[p2] or 5e-324) / r; b = -math.log(u[p2 + 1] or 5e-324); p2 += 2
                    if 2 * b > a * a:
                        ok = True; break
                if not ok: break
                z = math.copysign(r + a, z); acc = True
            else:
                if p2 >= m: break
                fo, fi = math.exp(-0.5 * X[jj] ** 2), math.exp(-0.5 * L[jj] ** 2)
                acc = fo + u[p2] * (fi - fo) < math.exp(-0.5 * z * z); p2 += 1
            if acc:
                out[done] = z; done += 1; need -= 1
            p = p2
        rs.set_state(st)
        if p: rs.random_sample(p)
    return out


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
