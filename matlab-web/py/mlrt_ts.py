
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
