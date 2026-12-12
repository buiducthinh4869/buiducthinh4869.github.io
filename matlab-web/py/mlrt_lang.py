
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
