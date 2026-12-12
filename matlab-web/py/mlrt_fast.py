
# =====================================================================================
# FAST PATHS (loaded last): plain double scalars skip the chain of type hooks that the
# string, integer, object, LTI and symbolic layers add to every operator; also scalar
# indexing of real vectors and matrices. Results are identical to the full path.
# =====================================================================================
_FL = float

def _fast_bin(opname, fn, guard=None):
    base = globals()[opname]
    if guard is None:
        def w(a, b):
            if type(a) is _FL and type(b) is _FL:
                return fn(a, b)
            return base(a, b)
    else:
        def w(a, b):
            if type(a) is _FL and type(b) is _FL and guard(a, b):
                return fn(a, b)
            return base(a, b)
    w.__name__ = opname
    globals()[opname] = w

_fast_bin('_plus', lambda a, b: a + b)
_fast_bin('_minus', lambda a, b: a - b)
_fast_bin('_times', lambda a, b: a * b)
_fast_bin('_mtimes', lambda a, b: a * b)
_fast_bin('_rdiv', lambda a, b: a / b, lambda a, b: b != 0.0)
_fast_bin('_mrdiv', lambda a, b: a / b, lambda a, b: b != 0.0)
_fast_bin('_ldiv', lambda a, b: b / a, lambda a, b: a != 0.0)
_fast_bin('_mldiv', lambda a, b: b / a, lambda a, b: a != 0.0)
def _fast_pow(opname):
    base = globals()[opname]
    def w(a, b):
        if type(a) is _FL and type(b) is _FL and (a > 0.0 or (b == int(b) and abs(b) < 1e9 and (a != 0.0 or b >= 0))):
            try:
                return a ** b
            except OverflowError:
                pass
        return base(a, b)
    globals()[opname] = w
_fast_pow('_pow')
_fast_pow('_mpow')
_fast_bin('_lt', lambda a, b: a < b)
_fast_bin('_le', lambda a, b: a <= b)
_fast_bin('_gt', lambda a, b: a > b)
_fast_bin('_ge', lambda a, b: a >= b)
_fast_bin('_eq', lambda a, b: a == b)
_fast_bin('_ne', lambda a, b: a != b)

_neg_fast0 = _neg
def _neg(a):
    if type(a) is _FL:
        return -a
    return _neg_fast0(a)

_t_fast0 = _t
def _t(x):
    tx = type(x)
    if tx is bool:
        return x
    if tx is _FL:
        if x != x:
            return _t_fast0(x)          # NaN: let the full path raise
        return x != 0.0
    return _t_fast0(x)

_ND = np.ndarray
_idx_fast0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is _ND and type(args) is list and A.ndim == 2 and A.dtype.kind in 'fb':
        n = len(args)
        if n == 1:
            k = args[0]
            if type(k) is _FL:
                i = int(k)
                if i == k and 1 <= i and (A.shape[0] == 1 or A.shape[1] == 1) and i <= A.size:
                    return A.item(i - 1)
        elif n == 2:
            k1, k2 = args
            if type(k1) is _FL and type(k2) is _FL:
                i, j = int(k1), int(k2)
                if i == k1 and j == k2 and 1 <= i <= A.shape[0] and 1 <= j <= A.shape[1]:
                    return A.item(i - 1, j - 1)
    return _idx_fast0(A, args, nargout)

_init_ns()

# ---- scalar built-ins called with plain doubles (skipped when a user function shadows the name)
def _fmax(a, b=None):
    if b is None:
        return a
    if a != a:
        return b
    if b != b:
        return a
    return a if a >= b else b
def _fmin(a, b=None):
    if b is None:
        return a
    if a != a:
        return b
    if b != b:
        return a
    return a if a <= b else b
def _fround(a):
    return float(math.floor(abs(a) + 0.5)) * (1.0 if a >= 0 else -1.0) if a == a and abs(a) != float('inf') else a
def _ffix(a):
    return float(math.trunc(a)) if a == a and abs(a) != float('inf') else a
def _fmod(a, b):
    if b == 0.0:
        return a
    if a != a or b != b or abs(a) == float('inf'):
        return float('nan')
    if abs(b) == float('inf'):
        return a if (a == 0 or (a > 0) == (b > 0)) else b
    r = math.fmod(a, b)
    if r != 0 and (r < 0) != (b < 0):
        r += b
    return r
def _frem(a, b):
    if b == 0.0 or a != a or b != b or abs(a) == float('inf'):
        return float('nan')
    if abs(b) == float('inf'):
        return a
    return math.fmod(a, b)
def _fsqrt(a):
    if a < 0:
        raise ValueError
    return math.sqrt(a)
def _flog(a):
    if a <= 0:
        raise ValueError
    return math.log(a)
def _fsign(a):
    return 1.0 if a > 0 else (-1.0 if a < 0 else (0.0 if a == 0 else a))
_SCALAR_FAST = {'max': _fmax, 'min': _fmin, 'abs': abs, 'sqrt': _fsqrt, 'exp': math.exp, 'log': _flog,
                'floor': lambda a: float(math.floor(a)) if a == a and abs(a) != float('inf') else a,
                'ceil': lambda a: float(math.ceil(a)) if a == a and abs(a) != float('inf') else a,
                'round': _fround, 'fix': _ffix, 'mod': _fmod, 'rem': _frem, 'sin': math.sin, 'cos': math.cos,
                'tan': math.tan, 'atan': math.atan, 'tanh': math.tanh, 'sign': _fsign}
_FAST_BI = {k: _BI.get(k) for k in _SCALAR_FAST}

_call_fast0 = _call
def _call(name, args, nargout=1):
    sf = _SCALAR_FAST.get(name)
    if sf is not None and nargout <= 1 and type(args) is list and 0 < len(args) <= 2 and name not in _UF:
        a0 = args[0]
        if type(a0) is _FL and (len(args) == 1 or type(args[1]) is _FL) and _BI.get(name) is _FAST_BI[name]:
            try:
                return sf(*args)
            except (ValueError, OverflowError, TypeError, ZeroDivisionError):
                pass
    return _call_fast0(name, args, nargout)
_init_ns()

# ---- x(k) = scalar into an owned real vector/matrix inside its bounds
_asgn_fast0 = _asgn
def _asgn(V, name, args, rhs):
    A = V.get(name)
    rc = sys.getrefcount(A)
    if type(A) is _ND and type(rhs) is _FL and type(args) is list and A.dtype.kind == 'f' and A.ndim == 2 and _owned(A, rc):
        n = len(args)
        if n == 1 and type(args[0]) is _FL and (A.shape[0] == 1 or A.shape[1] == 1):
            i = int(args[0])
            if i == args[0] and 1 <= i <= A.size:
                A.flat[i - 1] = rhs
                return A
        elif n == 2 and type(args[0]) is _FL and type(args[1]) is _FL:
            i, j = int(args[0]), int(args[1])
            if i == args[0] and j == args[1] and 1 <= i <= A.shape[0] and 1 <= j <= A.shape[1]:
                A[i - 1, j - 1] = rhs
                return A
    A = None
    return _asgn_fast0(V, name, args, rhs)
_init_ns()
