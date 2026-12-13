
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
