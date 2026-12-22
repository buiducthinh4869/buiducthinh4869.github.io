
# =====================================================================================
# TABLES: table, readtable, writetable, indexing, sortrows, groupsummary, joins, fitlm with formulas
# =====================================================================================
class MTable(object):
    """columns: list of values with n rows (2-D float/bool ndarray n x k, or MCell n x 1 of char)"""
    __slots__ = ('cols', 'names', 'rownames', 'desc', 'rt')
    def __init__(self, cols, names, rownames=None, desc=''):
        self.cols = [np.array([[c]]) if type(c) in (float, bool) else c for c in cols]
        self.names = names
        self.rownames = rownames
        self.desc = desc
        self.rt = None          # name of the row-times column: the table is a timetable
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
    return (T.height(), len(T.names) - (1 if T.rt else 0))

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
    return float(_tb_size(T)[1]) if type(T) is MTable else float(_shape(T)[1])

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
         (tuple(float(v) for v in _tb_size(T)) if nargout >= 2 else _r(np.array([[float(v) for v in _tb_size(T)]]))))
_tb_only('numel', lambda T, nargout=1: float(T.height() * _tb_size(T)[1]))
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
