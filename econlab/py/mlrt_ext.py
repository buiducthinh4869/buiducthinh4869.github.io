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
        res = [np.empty(shape, dtype=object, order='F') for _ in range(nout)]
        for k in range(n):
            r = _callf(f, *[elem(x, k) for x in args], nargout=nout)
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
        out.append('   ... (%d nonzeros, showing the first %d)\n' % (m.nnz, limit))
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
    for pre in ('/EconLab Drive/', '/MATLAB Drive/', './'):
        if p.startswith(pre):
            p = p[len(pre):]
    if p in ('/EconLab Drive', '/MATLAB Drive'):
        p = ''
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
    s = ';'.join(['/EconLab Drive'] + ['/EconLab Drive/' + p for p in _PATH])
    if nargout >= 1 and nargout != 0:
        return s
    _out('\n\t\tMATLAB PATH\n\n' + ''.join('\t/EconLab Drive/%s\n' % p for p in _PATH) + '\t/EconLab Drive (current folder)\n\t<built-in functions of the simulator>\n\n')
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
        msg = '/EconLab Drive/%s.m' % n
    elif _on_path(n, _UFP) is not None or _on_path(n, _SCP) is not None:
        d = _UFP.get(n) or _SCP.get(n)
        folder = next((p for p in _PATH if p in d), '')
        msg = '/EconLab Drive/%s%s.m' % (folder + '/' if folder else '', n)
    elif n in _SC:
        msg = '/EconLab Drive/%s.m' % n
    elif n in _BI:
        msg = 'built-in (EconLab simulator: %s)' % n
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
