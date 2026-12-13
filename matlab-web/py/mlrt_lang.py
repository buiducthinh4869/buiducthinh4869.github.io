
# =====================================================================================
# LANGUAGE: function argument validation (arguments ... end blocks)
# =====================================================================================

def _arg_convert(v, cls, what):
    if not cls:
        return v
    c = cls
    k = _class(v)
    if c == k:
        return v
    if c in ('double', 'single'):
        if k in ('logical', 'char') or k.startswith('int') or k.startswith('uint') or k == 'single' or k == 'double':
            return _BI['double'](v, nargout=1)
        if k == 'string':
            return _BI['double'](v, nargout=1)
    elif c == 'logical':
        if k in ('double', 'single') or k.startswith('int') or k.startswith('uint'):
            a = _n(v)
            if np.any(np.isnan(np.asarray(a, dtype=float))):
                raise MError('%s NaN''s cannot be converted to logicals.' % what)
            return _BI['logical'](v, nargout=1)
    elif c == 'char':
        if k in ('string', 'cell'):
            return _BI['char'](v, nargout=1)
    elif c == 'string':
        if k in ('char', 'cell') or k in ('double', 'logical'):
            return _BI['string'](v, nargout=1)
    elif c in ('int8', 'int16', 'int32', 'int64', 'uint8', 'uint16', 'uint32', 'uint64'):
        if k in ('double', 'single', 'logical', 'char') or k.startswith('int') or k.startswith('uint'):
            return _BI[c](v, nargout=1)
    elif c == 'cell':
        pass
    elif c == 'function_handle' or c == 'struct':
        pass
    else:
        if _f(_BI['isa'](v, c, nargout=1)):
            return v
    raise MError('%s Unable to convert %s to %s.' % (what, k, c) if c in ('double', 'single', 'logical', 'char', 'string') or c.startswith('int') or c.startswith('uint') else '%s Value must be of class %s.' % (what, c))

def _arg_size(v, dims, what):
    if dims is None:
        return v
    sh = list(_shape(v))
    while len(sh) < len(dims):
        sh.append(1)
    ok = len(sh) == len(dims) and all(d < 0 or d == s_ for d, s_ in zip(dims, sh))
    if ok:
        return v
    # scalar expansion to a fixed size
    if all(x == 1 for x in sh) and all(d >= 0 for d in dims) and _class(v) in ('double', 'logical', 'single') and len(dims) == 2:
        return _r(np.full((dims[0], dims[1]), _n(v), dtype=(bool if _class(v) == 'logical' else float)))
    # vector orientation (1,:) <-> (:,1)
    nonone = [s_ for s_ in sh if s_ != 1]
    if len(dims) == 2 and len(nonone) <= 1 and ((dims[0] == 1 and dims[1] < 0) or (dims[1] == 1 and dims[0] < 0)):
        n = int(np.prod(sh))
        return _BI['reshape'](v, float(1 if dims[0] == 1 else n), float(n if dims[0] == 1 else 1), nargout=1)
    want = '(' + ','.join(':' if d < 0 else str(d) for d in dims) + ')'
    if dims == [1, 1]:
        raise MError('%s Value must be scalar.' % what)
    raise MError('%s Value must be of size %s.' % (what, want.replace('(', '').replace(')', '').replace(',', 'x').replace(':', 'any')))

def _arg_validate(V, name, val, vals, what):
    for vf in vals:
        try:
            if isinstance(vf, str):
                _call(vf, [val], 0)
            else:
                vf(V)
        except MError as ex:
            msg = str(ex).split('\n')[0]
            raise MError('%s %s' % (what, msg))

def _argcheck(V, name, pos, dims, cls, vals, default):
    what = 'Invalid argument at position %d.' % pos
    if name not in V:
        if default is None:
            raise MError('Not enough input arguments.')
        V[name] = default(V)
        return
    v = _arg_convert(V[name], cls, what)
    v = _arg_size(v, dims, what)
    V[name] = v
    _arg_validate(V, name, v, vals, what)

def _argnv(V, sname, rest, items):
    rest = list(rest)
    V['nargin'] = V.get('nargin', 0.0) + float(len(rest))
    if len(rest) % 2:
        raise MError('Invalid argument list. Function requires an even number of name-value arguments.')
    S = {}
    names = [it[0] for it in items]
    low = {n.lower(): n for n in names}
    given = {}
    for k in range(0, len(rest), 2):
        key = _s(rest[k]) if _class(rest[k]) in ('char', 'string') else None
        if key is None:
            raise MError('Invalid name-value argument at position %d. Name must be a text scalar.' % (k + 1))
        hit = low.get(key.lower())
        if hit is None:
            # MATLAB accepts unique partial names
            cand = [n for n in names if n.lower().startswith(key.lower())]
            if len(cand) == 1:
                hit = cand[0]
            else:
                raise MError("Invalid name-value argument '%s'. Name must be %s." % (key, ', '.join("'" + n + "'" for n in names)))
        given[hit] = rest[k + 1]
    for nm, dims, cls, vals, default in items:
        what = "Invalid value for '%s' argument." % nm
        if nm in given:
            v = _arg_size(_arg_convert(given[nm], cls, what), dims, what)
            S[nm] = v
            V[sname] = MStruct(dict(S))
            _arg_validate(V, nm, v, vals, what)
        elif default is not None:
            V[sname] = MStruct(dict(S))
            S[nm] = default(V)
    V[sname] = MStruct(S)

_init_ns()

# =====================================================================================
# NESTED FUNCTIONS: a nested function's workspace shares the names its parent uses
# =====================================================================================
class _NestV(dict):
    __slots__ = ('pv', 'own')
    def __init__(self, pv, own):
        dict.__init__(self)
        self.pv = pv
        self.own = frozenset(own)
    def __getitem__(self, k):
        return dict.__getitem__(self, k) if k in self.own else self.pv[k]
    def __setitem__(self, k, v):
        if k in self.own:
            dict.__setitem__(self, k, v)
        else:
            self.pv[k] = v
    def __delitem__(self, k):
        if k in self.own:
            dict.__delitem__(self, k)
        else:
            del self.pv[k]
    def __contains__(self, k):
        return dict.__contains__(self, k) if k in self.own else (k in self.pv)
    def get(self, k, d=None):
        return dict.get(self, k, d) if k in self.own else self.pv.get(k, d)
    def pop(self, k, *d):
        return dict.pop(self, k, *d) if k in self.own else self.pv.pop(k, *d)
    def setdefault(self, k, d=None):
        return dict.setdefault(self, k, d) if k in self.own else self.pv.setdefault(k, d)
    def keys(self):
        return list(dict.keys(self)) + [k for k in self.pv.keys() if k not in self.own]
    def __iter__(self):
        return iter(self.keys())
    def items(self):
        return [(k, self[k]) for k in self.keys()]
    def values(self):
        return [self[k] for k in self.keys()]
    def __len__(self):
        return len(self.keys())
    def clear(self):
        dict.clear(self)
        self.pv.clear()
    def copy(self):
        return dict(self.items())

_NSTK = []

_call_nest0 = _call
def _call(name, args, nargout=1):
    if _NSTK:
        fn = _NSTK[-1].get(name)
        if fn is not None:
            return fn(*args, nargout=nargout)
    return _call_nest0(name, args, nargout)

_fh_nest0 = _fh
def _fh(name):
    if _NSTK:
        fn = _NSTK[-1].get(name)
        if fn is not None:
            return MFunc(lambda *a, nargout=1: fn(*a, nargout=nargout), '@' + name)
    return _fh_nest0(name)

_init_ns()

# =====================================================================================
# ENUMERATIONS (classdef ... enumeration Red, Green (args) ... end)
# =====================================================================================
_EKEY = '\x00enum'

def _enum_member(cls, nm):
    o = cls.enum_objs.get(nm)
    if o is None:
        lam = next(e[1] for e in cls.enums if e[0] == nm)
        args = lam({})
        has_ctor = cls.own_methods.get(cls.name) is not None
        o = _construct(cls, list(args)) if (args or has_ctor) else _new_obj(cls)
        o.p[_EKEY] = nm
        cls.enum_objs[nm] = o
    return o

def _enum_name(x):
    return x.p.get(_EKEY) if type(x) is MObj else None

def _enum_cmp(opname, neg):
    base = globals()[opname]
    def w(a, b):
        ea, eb = _enum_name(a), _enum_name(b)
        if ea is not None or eb is not None:
            if ea is not None and eb is not None:
                r = (ea == eb and a.cls is b.cls)
            else:
                o, other = (a, b) if ea is not None else (b, a)
                if _class(other) in ('char', 'string'):
                    r = _enum_name(o) == _s(other)
                else:
                    raise MError('Comparison between %s and %s is not allowed.' % (_class(a), _class(b)))
            return (not r) if neg else r
        return base(a, b)
    globals()[opname] = w
_enum_cmp('_eq', False)
_enum_cmp('_ne', True)

_sw_enum0 = _sw
def _sw(v, c):
    if _enum_name(v) is not None:
        cs = list(c.a.ravel(order='F')) if type(c) is MCell else [c]
        for x in cs:
            if _enum_name(x) is not None:
                if _enum_name(x) == _enum_name(v) and x.cls is v.cls:
                    return True
            elif _class(x) in ('char', 'string') and _s(x) == _enum_name(v):
                return True
        return False
    return _sw_enum0(v, c)

_dispstr_enum0 = _dispstr
def _dispstr(name, x):
    if _enum_name(x) is not None:
        return '%s = \n\n  %s enumeration\n\n    %s\n\n' % (name, x.cls.name, _enum_name(x))
    return _dispstr_enum0(name, x)

_summ_enum0 = _summ
def _summ(v, inner=False):
    if _enum_name(v) is not None:
        return _enum_name(v)
    return _summ_enum0(v, inner)

_ws_value_enum0 = _ws_value
def _ws_value(v):
    if _enum_name(v) is not None:
        return _enum_name(v)
    return _ws_value_enum0(v)

def _enum_wrap(name, fn):
    base = _BI.get(name)
    def w(*a, nargout=1):
        if a and _enum_name(a[0]) is not None:
            return fn(*a, nargout=nargout)
        return base(*a, nargout=nargout)
    _BI[name] = w
_enum_wrap('char', lambda x, nargout=1: _enum_name(x))
_enum_wrap('string', lambda x, nargout=1: _S(_enum_name(x)))
_enum_wrap('disp', lambda x, nargout=0: _out('    %s\n' % _enum_name(x)))
_enum_wrap('cellstr', lambda x, nargout=1: MCell(np.array([[_enum_name(x)]], dtype=object)))

@bi('enumeration')
def _b_enumeration(x, nargout=0):
    cls = x.cls if type(x) is MObj else _CLS.get(_s(x))
    if cls is None or not getattr(cls, 'enums', None):
        if nargout:
            return (MCell(np.empty((0, 1), dtype=object)), MCell(np.empty((0, 1), dtype=object))) if nargout > 1 else MCell(np.empty((0, 1), dtype=object))
        _out("No enumeration members for class '%s'.\n" % (cls.name if cls else _s(x)))
        return None
    names = [e[0] for e in cls.enums]
    if nargout == 0:
        _out('\nEnumeration members for class \'%s\':\n\n%s\n\n' % (cls.name, '\n'.join('    ' + n for n in names)))
        return None
    m = np.empty((len(names), 1), dtype=object)
    for i, n in enumerate(names):
        m[i, 0] = _enum_member(cls, n)
    s_ = np.empty((len(names), 1), dtype=object)
    for i, n in enumerate(names):
        s_[i, 0] = n
    return (MCell(m), MCell(s_)) if nargout > 1 else MCell(m)
_init_ns()

# =====================================================================================
# CURRENT FOLDER: cd changes where functions, scripts and data files are found first
# =====================================================================================
_CWD = ['']

class _FSDict(dict):
    """file store; a relative name is looked up in the current folder first, then as given"""
    __slots__ = ()
    def _k(self, k):
        c = _CWD[0]
        if c and type(k) is str and not dict.__contains__(self, k):
            kk = c + '/' + k
            if dict.__contains__(self, kk):
                return kk
        return k
    def __getitem__(self, k):
        return dict.__getitem__(self, self._k(k))
    def __contains__(self, k):
        return dict.__contains__(self, self._k(k))
    def get(self, k, d=None):
        return dict.get(self, self._k(k), d)
_FS_old = _FS
_FS = _FSDict(_FS_old)

_on_path_cwd0 = _on_path
def _on_path(name, table):
    c = _CWD[0]
    if c:
        d = table.get(name)
        if d and c in d:
            return d[c]
    return _on_path_cwd0(name, table)

def _cwd_resolve(p):
    raw = _s(p).replace('\\', '/').strip()
    if raw.startswith('/MATLAB Drive') or raw.startswith('/'):
        parts = []
        rest = _norm_dir(raw)
    else:
        parts = [x for x in _CWD[0].split('/') if x]
        rest = raw
    for seg in rest.split('/'):
        if seg in ('', '.'):
            continue
        if seg == '..':
            if parts:
                parts.pop()
            continue
        parts.append(seg)
    return '/'.join(parts)

@bi('cd')
def _b_cd(p=None, nargout=0):
    old = '/MATLAB Drive' + ('/' + _CWD[0] if _CWD[0] else '')
    if p is None:
        if nargout:
            return old
        _out('\n    \'%s\'\n\n' % old)
        return None
    new = _cwd_resolve(p)
    if not _folder_exists(new):
        raise MError("Unable to change current folder to '%s' (Name is nonexistent or not a directory)." % _s(p))
    _CWD[0] = new
    return old if nargout else None

@bi('pwd')
def _b_pwd_cwd(nargout=1):
    return '/MATLAB Drive' + ('/' + _CWD[0] if _CWD[0] else '')

def cwd_get():
    return _CWD[0]

_init_ns()

# isequaln: NaN equals NaN (also inside cells and structs)
_isequaln_base = _BI['isequal']
def _eqn(x, y):
    num = (float, bool, int, complex, np.ndarray)
    if (type(x) in num or type(x) is MInt) and (type(y) in num or type(y) is MInt):
        if tuple(_shape(x)) != tuple(_shape(y)):
            return False
        ax = np.asarray(x.a if type(x) is MInt else x); ay = np.asarray(y.a if type(y) is MInt else y)
        if ax.dtype.kind in 'fc' or ay.dtype.kind in 'fc':
            return bool(np.array_equal(ax.astype(complex).ravel(order='F'), ay.astype(complex).ravel(order='F'), equal_nan=True))
        return bool(np.array_equal(ax.ravel(order='F'), ay.ravel(order='F')))
    if type(x) is MCell and type(y) is MCell:
        return x.a.shape == y.a.shape and all(_eqn(p, q) for p, q in zip(x.a.ravel(order='F'), y.a.ravel(order='F')))
    if type(x) is MStruct and type(y) is MStruct:
        return set(x.f) == set(y.f) and all(_eqn(x.f[k], y.f[k]) for k in x.f)
    return bool(_isequaln_base(x, y, nargout=1))
@bi('isequaln')
def _b_isequaln(a, b, *more, nargout=1):
    return all(_eqn(a, y) for y in (b,) + more)
_INT_RAW.add('isequaln')
_STR_RAW.add('isequaln') if '_STR_RAW' in globals() and hasattr(_STR_RAW, 'add') else None
_init_ns()

# =====================================================================================
# OBJECT ARRAYS: [o1 o2], o(k), o(k) = x, o(k).Prop = v, [o.Prop], for, methods on arrays,
# Class.empty, enumeration members as an array
# =====================================================================================
class MObjArr(object):
    __slots__ = ('a', 'cls')
    def __init__(self, a, cls):
        self.a = a          # object ndarray of MObj (2-D)
        self.cls = cls

def _oa_norm(x):
    if type(x) is MObjArr and x.a.size == 1:
        return x.a.reshape(-1)[0]
    return x

def _oa_arr(x):
    if type(x) is MObjArr:
        return x.a
    a = np.empty((1, 1), dtype=object)
    a[0, 0] = x
    return a

def _oa_default(cls):
    try:
        return _construct(cls, [])
    except MError:
        return _new_obj(cls)

def _oa_cat(items, axis):
    objs = [x for x in items if not (type(x) is np.ndarray and x.size == 0) and not (type(x) is MObjArr and x.a.size == 0)]
    if not objs:
        cl = next((x.cls for x in items if type(x) is MObjArr), None)
        return MObjArr(np.empty((0, 0), dtype=object), cl)
    cls = objs[0].cls
    for x in objs:
        if type(x) not in (MObj, MObjArr):
            raise MError('Unable to concatenate %s objects with values of class %s.' % (cls.name, _class(x)))
        if x.cls is not cls and not _cls_isa(x.cls, cls.name) and not _cls_isa(cls, x.cls.name):
            raise MError('Unable to concatenate objects of class %s and %s.' % (cls.name, x.cls.name))
    try:
        a = np.concatenate([_oa_arr(x) for x in objs], axis=axis)
    except ValueError:
        raise MError('Dimensions of arrays being concatenated are not consistent.')
    return _oa_norm(MObjArr(a, cls))

def _cls_isa(cls, name):
    try:
        return bool(cls.isa(name))
    except Exception:
        return cls.name == name

def _has_obj(items):
    return any(type(x) in (MObj, MObjArr) for x in items)

_mat_oa0 = _mat
def _mat(rows):
    if any(_has_obj(r) for r in rows):
        if len(rows) == 1 and len(rows[0]) == 1:
            return rows[0][0]
        return _oa_cat([_oa_cat(list(r), 1) for r in rows], 0)
    return _mat_oa0(rows)

_hcat_oa0 = _hcat
def _hcat(items):
    if _has_obj(items) and len(items) > 1:
        return _oa_cat(list(items), 1)
    return _hcat_oa0(items)

_vcat_oa0 = _vcat
def _vcat(items):
    if _has_obj(items) and len(items) > 1:
        return _oa_cat(list(items), 0)
    return _vcat_oa0(items)

_idx_oa0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MObjArr:
        if type(args) is not list:
            args = args(A)
        r = _aidx(A.a, args)
        return _oa_norm(MObjArr(r, A.cls))
    return _idx_oa0(A, args, nargout)

_shape_oa0 = _shape
def _shape(x):
    if type(x) is MObjArr:
        return x.a.shape
    return _shape_oa0(x)

_class_oa0 = _class
def _class(x):
    if type(x) is MObjArr:
        return x.cls.name
    return _class_oa0(x)

_cp_oa0 = _cp
def _cp(x):
    if type(x) is MObjArr:
        if x.cls.is_handle():
            return MObjArr(x.a.copy(), x.cls)
        a = np.empty(x.a.shape, dtype=object)
        for i, el in enumerate(x.a.ravel()):
            a.reshape(-1)[i] = _cp(el)
        return MObjArr(a, x.cls)
    return _cp_oa0(x)

_for_oa0 = _for
def _for(v):
    if type(v) is MObjArr:
        a = v.a
        if a.shape[0] == 1:
            return [a[0, j] for j in range(a.shape[1])]
        return [_oa_norm(MObjArr(a[:, j:j + 1].copy(), v.cls)) for j in range(a.shape[1])]
    return _for_oa0(v)

_fcsl_oa0 = _fcsl
def _fcsl(S, name):
    if type(S) is MObjArr:
        nm = name if type(name) is str else _s(name)
        return [_fld(el, nm) for el in S.a.ravel(order='F')]
    return _fcsl_oa0(S, name)

_fld_oa0 = _fld
def _fld(S, name):
    if type(S) is MObjArr:
        n = S.a.size
        if n == 1:
            return _fld(S.a.reshape(-1)[0], name)
        raise MError('Expected one output from a curly brace or dot indexing expression, but there were %d results.' % n)
    return _fld_oa0(S, name)

def _oa_assign(A, args, rhs):
    cls = A.cls if type(A) in (MObj, MObjArr) else rhs.cls
    C = MCell(_oa_arr(A).copy() if type(A) in (MObj, MObjArr) else np.empty((0, 0), dtype=object))
    if type(rhs) is np.ndarray and rhs.size == 0:
        R = rhs                                   # deletion
    elif type(rhs) in (MObj, MObjArr):
        R = MCell(_oa_arr(rhs))
    else:
        raise MError('Unable to perform assignment: the value must be a %s object.' % cls.name)
    out = _assign_val(C, args, R, True)
    a = out.a
    flat = a.reshape(-1)
    for i in range(flat.size):
        el = flat[i]
        if type(el) is not MObj:
            flat[i] = _oa_default(cls)
    return _oa_norm(MObjArr(a, cls))

_assign_val_oa0 = _assign_val
def _assign_val(A, args, rhs, own):
    tA, tR = type(A), type(rhs)
    if tA is MObjArr or (tA is MObj and tR in (MObj, MObjArr)) or (tR in (MObj, MObjArr) and (A is None or (tA is np.ndarray and A.size == 0))):
        if not (tA is MObj and len(args) and all((k is not COLON) and _numel(k) == 1 and _f(k) == 1.0 for k in args)) or tA is MObjArr or A is None or tA is np.ndarray:
            return _oa_assign(A, args, rhs)
    if tA is MObj and tR is np.ndarray and rhs.size == 0 and args:
        return _oa_assign(A, args, rhs)
    return _assign_val_oa0(A, args, rhs, own)

_setv_oa0 = _setv
def _setv(cur, own, path, rhs):
    kind, arg = path[0]
    if kind == '()' and len(path) > 1 and (type(cur) is MObjArr or (type(cur) is MObj)):
        args = arg(cur) if (callable(arg) and type(arg) is not list) else arg
        try:
            el = _idx(cur, args)
        except MError as ex:
            if 'exceeds' not in str(ex) and 'must not exceed' not in str(ex):
                raise
            el = _oa_default(cur.cls)                # growing: A(end+1).x = v
            new = _setv(el, True, path[1:], rhs)
            return _oa_assign(cur, args, new)
        if type(el) is MObjArr:
            raise MError('Expected one output from a curly brace or dot indexing expression, but there were %d results.' % el.a.size)
        if type(cur) is MObj:
            if all((k is not COLON) and _f(k) == 1.0 for k in args):
                return _setv(cur, own, path[1:], rhs)
        el = _cp(el) if not el.cls.is_handle() else el
        new = _setv(el, True, path[1:], rhs)
        return _oa_assign(cur, args, new)
    return _setv_oa0(cur, own, path, rhs)

def _numel_oa(x):
    return int(np.prod(_shape(x)))

_dispstr_oa0 = _dispstr
def _dispstr(name, x):
    if type(x) is MObjArr:
        sh = x.a.shape
        en = [_enum_name(e) for e in x.a.ravel(order='F')] if x.a.size else []
        if en and all(e is not None for e in en):
            body = '\n'.join('    ' + '    '.join(_enum_name(x.a[i, j]) for j in range(sh[1])) for i in range(sh[0]))
            return '%s = \n\n  %d×%d %s enumeration array\n\n%s\n\n' % (name, sh[0], sh[1], x.cls.name, body)
        props = [p for p in x.cls.props() if not str(p).startswith('\x00')]
        return '%s = \n\n  %d×%d %s array with properties:\n\n%s\n\n' % (name, sh[0], sh[1], x.cls.name, '\n'.join('    ' + p for p in props))
    return _dispstr_oa0(name, x)

_summ_oa0 = _summ
def _summ(v, inner=False):
    if type(v) is MObjArr:
        return '%d×%d %s' % (v.a.shape[0], v.a.shape[1], v.cls.name)
    return _summ_oa0(v, inner)

_ws_value_oa0 = _ws_value
def _ws_value(v):
    if type(v) is MObjArr:
        return '%d×%d %s' % (v.a.shape[0], v.a.shape[1], v.cls.name)
    return _ws_value_oa0(v)

_call_oa0 = _call
def _call(name, args, nargout=1):
    if type(args) is list and args and type(args[0]) is MObj and name in ('repmat', 'reshape') and args[0].cls.method(name) is None:
        args = [MObjArr(_oa_arr(args[0]), args[0].cls)] + list(args[1:])
    if type(args) is list and args and any(type(a) is MObjArr for a in args):
        first = next(a for a in args if type(a) is MObjArr)
        m = first.cls.method(name)
        if m is not None and 'Static' not in m[1]:
            return m[0](*args, nargout=nargout)
        if name in ('isa',):
            c = _s(args[1])
            return _cls_isa(first.cls, c) or c in ('handle',) and first.cls.is_handle()
        if name in ('class',):
            return first.cls.name
        if name in ('numel', 'length', 'size', 'isempty', 'ndims', 'isscalar', 'isvector', 'isrow', 'iscolumn'):
            proxy = np.zeros(first.a.shape)
            return _call_oa0(name, [proxy] + list(args[1:]), nargout)
        if name in ('properties', 'fieldnames', 'methods'):
            if first.a.size:
                return _call_oa0(name, [first.a.reshape(-1)[0]] + list(args[1:]), nargout)
        if name in ('reshape', 'transpose', 'ctranspose', 'fliplr', 'flipud', 'repmat', 'circshift', 'squeeze'):
            proxy = np.arange(first.a.size, dtype=float).reshape(first.a.shape, order='F') + 1
            idx = _call_oa0(name, [proxy] + list(args[1:]), nargout)
            idx = np.asarray(idx, dtype=float)
            flat = first.a.ravel(order='F')
            out = np.empty(idx.shape, dtype=object)
            for i, k in np.ndenumerate(idx):
                out[i] = flat[int(k) - 1]
            return _oa_norm(MObjArr(out, first.cls))
        if name in ('arrayfun',):
            conv = [MCell(a.a.copy()) if type(a) is MObjArr else (MCell(_oa_arr(a)) if type(a) is MObj else a) for a in args]
            return _call_oa0('cellfun', conv, nargout)
        if name in ('isequal', 'isequaln'):
            A, B = args[0], args[1]
            if type(A) is MObjArr and type(B) is MObjArr and A.a.shape == B.a.shape:
                return all(bool(_call_oa0('isequal', [x, y], 1)) for x, y in zip(A.a.ravel(), B.a.ravel()))
            return False
        if name == 'num2cell':
            return MCell(first.a.copy())
    return _call_oa0(name, args, nargout)

_mcall_oa0 = _mcall
def _mcall(S, name, args, nargout=1):
    if type(S) is MObjArr and not (callable(args) and type(args) is not list):
        m = S.cls.method(name)
        if m is not None and name not in S.cls.props():
            if 'Static' in m[1]:
                return m[0](*args, nargout=nargout)
            return m[0](S, *args, nargout=nargout)
    if type(S) is MClassRef and name == 'empty' and S.cls.method('empty') is None:
        dims = [int(_f(x)) for x in args] if type(args) is list else []
        if len(dims) == 1 and np.asarray(_n(args[0])).size > 1:
            dims = [int(v) for v in np.asarray(_n(args[0])).ravel()]
        if len(dims) >= 2 and 0 not in dims:
            raise MError('At least one dimension must be zero.')
        shape = (dims[0], dims[1]) if len(dims) >= 2 else (0, 0)
        return MObjArr(np.empty(shape, dtype=object), S.cls)
    return _mcall_oa0(S, name, args, nargout)

_fld_oa_empty0 = _fld
def _fld(S, name):
    if type(S) is MClassRef and name == 'empty' and S.cls.method('empty') is None:
        return MObjArr(np.empty((0, 0), dtype=object), S.cls)
    return _fld_oa_empty0(S, name)

# enumeration members as an array, and == between arrays and members
def _enum_arr_cmp(opname, neg):
    base = globals()[opname]
    def w(a, b):
        if type(a) is MObjArr or type(b) is MObjArr:
            A = a.a if type(a) is MObjArr else None
            B = b.a if type(b) is MObjArr else None
            if A is not None and B is not None:
                if A.shape != B.shape:
                    raise MError('Arrays have incompatible sizes for this operation.')
                r = np.array([[bool(base(A[i, j], B[i, j])) for j in range(A.shape[1])] for i in range(A.shape[0])], dtype=bool).reshape(A.shape)
            else:
                X, y, flip = (A, b, False) if A is not None else (B, a, True)
                r = np.array([[bool(base(y, X[i, j]) if flip else base(X[i, j], y)) for j in range(X.shape[1])] for i in range(X.shape[0])], dtype=bool).reshape(X.shape)
            return r
        return base(a, b)
    globals()[opname] = w
_enum_arr_cmp('_eq', False)
_enum_arr_cmp('_ne', True)

_enumeration_oa0 = _BI['enumeration']
@bi('enumeration')
def _b_enumeration_oa(x, nargout=0):
    r = _enumeration_oa0(x, nargout=nargout)
    if nargout and r is not None:
        m = r[0] if type(r) is tuple else r
        if type(m) is MCell and m.a.size:
            arr = _oa_norm(MObjArr(m.a.copy(), m.a.reshape(-1)[0].cls))
            return (arr,) + tuple(r[1:]) if type(r) is tuple else arr
    return r

@bi('isenum')
def _b_isenum(x, nargout=1):
    if type(x) is MObj:
        return _enum_name(x) is not None
    if type(x) is MObjArr:
        return bool(getattr(x.cls, 'enums', None))
    return False

_isobject_oa0 = _BI.get('isobject')
@bi('isobject')
def _b_isobject_oa(x, nargout=1):
    if type(x) is MObjArr:
        return True
    return _isobject_oa0(x, nargout=1) if _isobject_oa0 else type(x) is MObj

_NS['MObjArr'] = MObjArr
_init_ns()
_NS['MObjArr'] = MObjArr

for _tn in ('_ctr', '_tr'):
    def _mk_oa_tr(base):
        def w(x):
            if type(x) is MObjArr:
                return MObjArr(x.a.T.copy(), x.cls)
            return base(x)
        return w
    globals()[_tn] = _mk_oa_tr(globals()[_tn])
_init_ns()
_NS['MObjArr'] = MObjArr

_var_json_oa0 = var_json
def var_json(name, maxr=1000, maxc=200):
    v = _BASE.get(name)
    if type(v) is MObjArr:
        a = v.a[:maxr, :maxc]
        rows = [[(_enum_name(x) or '1×1 ' + v.cls.name) for x in r] for r in a]
        return json.dumps({'kind': 'cell', 'rows': rows, 'size': list(v.a.shape), 'truncated': bool(v.a.shape[0] > maxr or v.a.shape[1] > maxc)})
    return _var_json_oa0(name, maxr, maxc)

# table(...) with string-array arguments: string columns become cellstr columns
_table_str0 = _BI['table']
@bi('table')
def _b_table_str(*a, nargout=1):
    conv = []
    for x in a:
        if type(x).__name__ == 'MStr':
            if x.a.size == 1:
                conv.append(_s(x))
            else:
                conv.append(MCell(np.array([('' if v is None else str(v)) for v in x.a.ravel(order='F')], dtype=object).reshape(x.a.shape, order='F')))
        else:
            conv.append(x)
    return _table_str0(*conv, nargout=nargout)
_STR_RAW.add('table')
_init_ns()
