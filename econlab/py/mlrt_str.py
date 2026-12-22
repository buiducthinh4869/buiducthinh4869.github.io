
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
num2cell cellfun arrayfun table array2table cell2table splitlines strjoin plus eq ne lt gt le ge isrow iscolumn isvector isscalar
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

_join_tb0 = _BI.get('join')
@bi('join')
def _b_join(x, delim=' ', *a, nargout=1):
    if type(x).__name__ == 'MTable': return _join_tb0(x, delim, *a, nargout=nargout)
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
    def _mktr_s(base, cj):
        def w(a):
            if type(a) is MStr:
                return MStr(a.a.T.copy())
            if type(a).__name__ == 'MInt':
                if cj and a.a.dtype.kind == 'c':
                    return type(a)(np.conj(a.a.T), a.cls)   # z' lay lien hop (single phuc)
                return type(a)(a.a.T.copy(), a.cls)
            return base(a)
        return w
    globals()[_trn] = _mktr_s(globals()[_trn], _trn == '_ctr')
_init_ns()
_NS['MStr'] = MStr

_mcall_str0 = _mcall
def _mcall(S, name, args, nargout=1):
    if type(args) is list and type(S) is not MObj and type(S) is not MClassRef and (type(S) is not MStruct or (name == 'Map' and type(S.f.get('Map')) is MFunc)) and _has_mstr(args):
        args = [_arg_plain(x) for x in args]
    return _mcall_str0(S, name, args, nargout)
_init_ns()
_NS['MStr'] = MStr
