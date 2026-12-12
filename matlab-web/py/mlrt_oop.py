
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

def _classdef(name, supers, props, methods, attrs, folder='', enums=None):
    md = {}
    at_super = False
    for (mn, fn, mat, has_at) in methods:
        md[mn] = (fn, mat)
        if mn == name:
            at_super = has_at
    cls = MClass(name, supers, props, md, attrs, folder)
    cls.ctor_calls_super = at_super
    cls.enums = list(enums or [])
    cls.enum_objs = {}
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
        if any(e[0] == nm for e in getattr(cls, 'enums', [])):
            return _enum_member(cls, nm)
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
_obj_only('struct', lambda x, nargout=1: MStruct({k: v for k, v in x.p.items() if not k.startswith('\x00')}))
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
