
# =====================================================================================
# EXCEL (.xlsx/.xlsm) through openpyxl and STATA (.dta) through pandas.
# Readers turn a sheet into CSV text and reuse the CSV readers (same type detection);
# writers write CSV with the existing writers and convert it.
# =====================================================================================
import csv as _csv

_XL_RE = re.compile(r'\.(xlsx|xlsm|xltx)$', re.I)
_DTA_RE = re.compile(r'\.dta$', re.I)
_XL_TMP = '__mlweb_tmp__.csv'

def _xl_need(mod):
    try:
        return __import__(mod)
    except ImportError:
        raise MError('%s files need the Python package %s, which could not be loaded. Check the internet connection and run the code again.' % ('Excel' if mod == 'openpyxl' else 'Stata', mod))

def _xl_bytes(name):
    n = _norm_dir(name) if '_norm_dir' in globals() else _s(name)
    if n not in _FS:
        b = n.split('/')[-1]
        if b in _FS:
            n = b
        else:
            raise MError("Unable to find or open '%s'. Check the path and filename or file permissions." % _s(name))
    return _FS[n]

def _xl_split_opts(a, keys=('sheet', 'range', 'usecols')):
    """remove Sheet/Range name-value pairs from an argument list"""
    rest, opts = [], {}
    k = 0
    a = list(a)
    while k < len(a):
        x = a[k]
        if _class(x) in ('char', 'string') and _s(x).lower() in keys and k + 1 < len(a):
            opts[_s(x).lower()] = a[k + 1]
            k += 2
            continue
        rest.append(x)
        k += 1
    return rest, opts

def _xl_cellval(v):
    import datetime as _dt
    if v is None:
        return None
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, _dt.datetime):
        return v.strftime('%Y-%m-%d %H:%M:%S') if (v.hour or v.minute or v.second) else v.strftime('%Y-%m-%d')
    if isinstance(v, _dt.date):
        return v.strftime('%Y-%m-%d')
    return str(v)

def _xl_rows(name, sheet=None, rng=None):
    """list of rows (lists) of python values (float, str or None)"""
    if _DTA_RE.search(_s(name)):
        pd = _xl_need('pandas')
        df = pd.read_stata(io.BytesIO(_xl_bytes(name)), convert_categoricals=True)
        rows = [[str(c) for c in df.columns]]
        for rec in df.itertuples(index=False):
            r = []
            for v in rec:
                if v is None or (isinstance(v, float) and v != v):
                    r.append(None)
                elif hasattr(v, 'strftime'):
                    r.append(_xl_cellval(v.to_pydatetime() if hasattr(v, 'to_pydatetime') else v))
                elif isinstance(v, (int, float, np.integer, np.floating)):
                    r.append(float(v))
                else:
                    r.append(str(v))
            rows.append(r)
        return rows
    if re.search(r'\.xls$', _s(name), re.I):
        raise MError('Old Excel 97-2003 (.xls) files are not supported. Save the file as .xlsx and try again.')
    opx = _xl_need('openpyxl')
    wb = opx.load_workbook(io.BytesIO(_xl_bytes(name)), data_only=True, read_only=True)
    try:
        if sheet is None:
            ws = wb.worksheets[0]
        elif _class(sheet) in ('char', 'string'):
            sn = _s(sheet)
            if sn not in wb.sheetnames:
                raise MError("Worksheet '%s' not found. The file has: %s." % (sn, ', '.join(wb.sheetnames)))
            ws = wb[sn]
        else:
            k = int(_f(sheet))
            if not 1 <= k <= len(wb.worksheets):
                raise MError('Sheet index %d is out of range (the file has %d sheets).' % (k, len(wb.worksheets)))
            ws = wb.worksheets[k - 1]
        if rng is not None:
            r = _s(rng).replace('$', '')
            if ':' not in r:
                from openpyxl.utils.cell import coordinate_from_string, column_index_from_string
                col, row = coordinate_from_string(r)
                it = ws.iter_rows(min_row=row, min_col=column_index_from_string(col), values_only=True)
            else:
                from openpyxl.utils.cell import range_boundaries
                c1, r1, c2, r2 = range_boundaries(r)
                it = ws.iter_rows(min_row=r1, max_row=r2, min_col=c1, max_col=c2, values_only=True)
        else:
            it = ws.iter_rows(values_only=True)
        rows = [[_xl_cellval(v) for v in row] for row in it]
    finally:
        wb.close()
    while rows and all(v is None for v in rows[-1]):
        rows.pop()
    if rng is None:
        while rows and all(v is None for v in rows[0]):
            rows.pop(0)
        if rows:
            c0 = min((min([j for j, v in enumerate(r) if v is not None] + [10 ** 9]) for r in rows))
            if 0 < c0 < 10 ** 9:
                rows = [r[c0:] for r in rows]
    if rows:
        w = max((max([j + 1 for j, v in enumerate(r) if v is not None] + [0]) for r in rows), default=0)
        rows = [(r + [None] * w)[:w] for r in rows]
    return rows

def _xl_csvtext(rows):
    buf = io.StringIO()
    wr = _csv.writer(buf, lineterminator='\n')
    for r in rows:
        wr.writerow(['' if v is None else (_g(v, 17) if type(v) is float else v) for v in r])
    return buf.getvalue()

def _xl_is_file(name):
    return _class(name) in ('char', 'string') and (_XL_RE.search(_s(name)) or _DTA_RE.search(_s(name)) or re.search(r'\.xls$', _s(name), re.I))

def _xl_via_csv(base, name, rest, opts, nargout):
    rows = _xl_rows(name, opts.get('sheet'), opts.get('range'))
    _FS[_XL_TMP] = _xl_csvtext(rows).encode('utf-8')
    try:
        return base(_XL_TMP, *rest, nargout=nargout)
    finally:
        _FS.pop(_XL_TMP, None)

_readtable_xl0 = _BI['readtable']
@bi('readtable')
def _b_readtable_xl(fname, *a, nargout=1):
    if _xl_is_file(fname):
        rest, opts = _xl_split_opts(a)
        return _xl_via_csv(_readtable_xl0, fname, rest, opts, nargout)
    return _readtable_xl0(fname, *a, nargout=nargout)

_XL_SPECIAL = {'inf': np.inf, '+inf': np.inf, '-inf': -np.inf, 'nan': np.nan}
def _xl_numeric(rows, skip_header=True):
    rows = [[(_XL_SPECIAL[v.strip().lower()] if type(v) is str and v.strip().lower() in _XL_SPECIAL else v) for v in r] for r in rows]
    X = [[(v if type(v) is float else np.nan) for v in r] for r in rows]
    if skip_header:
        while X and rows and all(type(v) is not float for v in rows[len(rows) - len(X)]):
            X = X[1:]
    return np.array(X, dtype=float) if X and X[0] else np.zeros((0, 0))

_readmatrix_xl0 = _BI['readmatrix']
@bi('readmatrix')
def _b_readmatrix_xl(fname, *a, nargout=1):
    if _xl_is_file(fname):
        rest, opts = _xl_split_opts(a)
        return _r(_xl_numeric(_xl_rows(fname, opts.get('sheet'), opts.get('range'))))
    return _readmatrix_xl0(fname, *a, nargout=nargout)

_readcell_xl0 = _BI['readcell']
@bi('readcell')
def _b_readcell_xl(fname, *a, nargout=1):
    if _xl_is_file(fname):
        rest, opts = _xl_split_opts(a)
        rows = _xl_rows(fname, opts.get('sheet'), opts.get('range'))
        w = max((len(r) for r in rows), default=0)
        C = np.empty((len(rows), w), dtype=object)
        for i, r in enumerate(rows):
            for j in range(w):
                v = r[j] if j < len(r) else None
                C[i, j] = np.nan if v is None else v
        return MCell(C)
    return _readcell_xl0(fname, *a, nargout=nargout)

@bi('xlsread')
def _b_xlsread(fname, sheet=None, rng=None, *a, nargout=1):
    if sheet is not None and _class(sheet) in ('char', 'string') and rng is None and re.match(r'^\$?[A-Za-z]+\$?\d+(:\$?[A-Za-z]+\$?\d+)?$', _s(sheet)):
        sheet, rng = None, sheet
    rows = _xl_rows(fname, sheet, rng)
    num = np.array([[(v if type(v) is float else np.nan) for v in r] for r in rows], dtype=float) if rows and rows[0] else np.zeros((0, 0))
    # numeric block: trim all-NaN leading/trailing rows and columns (as xlsread does)
    if num.size:
        ok_r = np.where(~np.all(np.isnan(num), axis=1))[0]
        ok_c = np.where(~np.all(np.isnan(num), axis=0))[0]
        num = num[ok_r[0]:ok_r[-1] + 1, ok_c[0]:ok_c[-1] + 1] if ok_r.size and ok_c.size else np.zeros((0, 0))
    if nargout <= 1:
        return _r(num)
    txt = np.empty((len(rows), len(rows[0]) if rows else 0), dtype=object)
    raw = np.empty(txt.shape, dtype=object)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            txt[i, j] = v if type(v) is str else ''
            raw[i, j] = v if v is not None else np.nan
    if txt.size:
        keep_r = [i for i in range(txt.shape[0]) if any(x != '' for x in txt[i])]
        keep_c = [j for j in range(txt.shape[1]) if any(x != '' for x in txt[:, j])]
        txt = txt[keep_r[0]:keep_r[-1] + 1, keep_c[0]:keep_c[-1] + 1] if keep_r and keep_c else np.empty((0, 0), dtype=object)
    return (_r(num), MCell(txt), MCell(raw))[:max(nargout, 1)]

@bi('sheetnames')
def _b_sheetnames(fname, nargout=1):
    opx = _xl_need('openpyxl')
    wb = opx.load_workbook(io.BytesIO(_xl_bytes(fname)), read_only=True)
    names = list(wb.sheetnames)
    wb.close()
    return _BI['string'](MCell(np.array(names, dtype=object).reshape(-1, 1)), nargout=1)

# ------------------------------------------------------------------ writers
def _xl_parse_csv_cells(text):
    rows = list(_csv.reader(io.StringIO(text)))
    out = []
    for r in rows:
        rr = []
        for v in r:
            if v == '':
                rr.append(None)
                continue
            try:
                f = float(v)
                rr.append(int(f) if f.is_integer() and abs(f) < 2 ** 53 else f)
            except ValueError:
                rr.append(v)
        out.append(rr)
    return out

def _xl_write(name, rows, sheet=None, start=None, mode=None):
    nm = _s(name)
    if _DTA_RE.search(nm):
        pd = _xl_need('pandas')
        head, body = rows[0], rows[1:]
        cols = [re.sub(r'\W', '_', str(h))[:32] or 'v%d' % (j + 1) for j, h in enumerate(head)]
        df = pd.DataFrame(body, columns=cols)
        for c in df.columns:
            if all(isinstance(v, (int, float)) or v is None for v in df[c]):
                df[c] = pd.to_numeric(df[c])
            else:
                df[c] = df[c].fillna('').astype(str)
        b = io.BytesIO()
        df.to_stata(b, write_index=False, version=118)
        _fs_write(nm, b.getvalue())
        return
    opx = _xl_need('openpyxl')
    if nm.split('/')[-1] in _FS or nm in _FS:
        try:
            wb = opx.load_workbook(io.BytesIO(_xl_bytes(nm)))
        except Exception:
            wb = opx.Workbook()
    else:
        wb = opx.Workbook()
    if sheet is None:
        ws = wb.worksheets[0]
    elif _class(sheet) in ('char', 'string'):
        sn = _s(sheet)
        ws = wb[sn] if sn in wb.sheetnames else wb.create_sheet(sn)
        if len(wb.worksheets) > 1 and wb.worksheets[0].title == 'Sheet' and wb.worksheets[0].max_row == 1 and wb.worksheets[0]['A1'].value is None:
            wb.remove(wb.worksheets[0])
    else:
        k = int(_f(sheet))
        while len(wb.worksheets) < k:
            wb.create_sheet('Sheet%d' % (len(wb.worksheets) + 1))
        ws = wb.worksheets[k - 1]
    r0, c0 = 1, 1
    mode = (_s(mode).lower() if mode is not None else 'inplace')
    if mode == 'overwritesheet':
        for row in list(ws.iter_rows()):
            for cell in row:
                cell.value = None
    if mode == 'append':
        used = 0
        for row in ws.iter_rows():
            if any(c.value is not None for c in row):
                used = row[0].row
        r0 = used + 1
    if start is not None and mode != 'append':
        from openpyxl.utils.cell import coordinate_from_string, column_index_from_string
        cell = _s(start).replace('$', '').split(':')[0]
        col, r0 = coordinate_from_string(cell)
        c0 = column_index_from_string(col)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            if v is None or (type(v) is float and v != v):
                continue
            if type(v) is float and abs(v) == float('inf'):
                v = 'Inf' if v > 0 else '-Inf'
            ws.cell(row=r0 + i, column=c0 + j, value=v)
    b = io.BytesIO()
    wb.save(b)
    _fs_write(nm, b.getvalue())

def _xl_write_via(base, data, fname, a, keys=('sheet', 'range')):
    rest, opts = _xl_split_opts(a, keys + ('writemode',))
    base(data, _XL_TMP, *rest, nargout=0)
    try:
        text = _FS[_XL_TMP].decode('utf-8')
    finally:
        _FS.pop(_XL_TMP, None)
        if '_FS_DIRTY' in globals():
            _FS_DIRTY.discard(_XL_TMP)
    _xl_write(fname, _xl_parse_csv_cells(text), opts.get('sheet'), opts.get('range'), opts.get('writemode'))

def _xl_num(v):
    v = float(v)
    if v != v:
        return None
    if abs(v) == float('inf'):
        return v
    return int(v) if v.is_integer() and abs(v) < 2 ** 53 else v

def _xl_cellrow(x):
    """python value for one cell element"""
    if type(x) is str:
        return x
    if _class(x) == 'string':
        return _s(x)
    a = np.asarray(_n(x)).ravel() if not isinstance(x, (MCell, MStruct)) else np.zeros(0)
    if a.size == 0:
        return None
    if a.dtype.kind == 'b':
        return bool(a[0])
    return _xl_num(np.real(a[0]))

def _xl_rows_from(data, write_names=True):
    """rows of python values from a matrix, cell array or table, or None to fall back to CSV"""
    if type(data) is MCell:
        return [[_xl_cellrow(v) for v in r] for r in data.a]
    if type(data) in (np.ndarray, float, int, bool) or type(data).__name__ == 'MInt':
        X = np.asarray(_n(data))
        if X.ndim < 2:
            X = X.reshape(1, -1)
        if X.dtype.kind == 'b':
            return [[bool(v) for v in r] for r in X]
        if X.dtype.kind in 'fiu':
            return [[_xl_num(v) for v in r] for r in X.astype(float)]
        return None
    if type(data) is MTable:
        head, cols = [], []
        for nm, c in zip(data.names, data.cols):
            if type(c) is MCell:
                head.append(nm)
                cols.append([_xl_cellrow(v) for v in c.a[:, 0]])
            elif type(c) is np.ndarray and c.dtype.kind in 'fiub':
                k = c.shape[1] if c.ndim == 2 else 1
                C = c.reshape(c.shape[0], -1)
                for j in range(k):
                    head.append(nm if k == 1 else '%s_%d' % (nm, j + 1))
                    cols.append([(bool(v) if C.dtype.kind == 'b' else _xl_num(v)) for v in C[:, j]])
            elif _class(c) == 'string':
                head.append(nm)
                cols.append([None if v is None else str(v) for v in np.asarray(c.a).reshape(-1)])
            else:
                return None
        n = len(cols[0]) if cols else 0
        rows = [[col[i] for col in cols] for i in range(n)]
        if data.rownames:
            head = ['Row'] + head
            rows = [[rn] + r for rn, r in zip(data.rownames, rows)]
        return ([head] if write_names else []) + rows
    return None

def _xl_write_direct(base, data, fname, a):
    rest, opts = _xl_split_opts(a, ('sheet', 'range', 'writemode', 'writevariablenames'))
    mode = opts.get('writemode')
    wn = opts.get('writevariablenames')
    write_names = (_t(wn) if wn is not None else True) and not (mode is not None and _s(mode).lower() == 'append' and _xl_sheet_used(fname, opts.get('sheet')))
    rows = _xl_rows_from(data, write_names)
    if rows is None:
        return _xl_write_via(base, data, fname, a)
    _xl_write(fname, rows, opts.get('sheet'), opts.get('range'), mode)

def _xl_sheet_used(fname, sheet):
    nm = _s(fname)
    if not (nm in _FS or nm.split('/')[-1] in _FS) or _DTA_RE.search(nm):
        return False
    try:
        rows = _xl_rows(nm, sheet)
        return bool(rows)
    except MError:
        return False

_writetable_xl0 = _BI['writetable']
@bi('writetable')
def _b_writetable_xl(T, fname=None, *a, nargout=0):
    if fname is not None and _xl_is_file(fname):
        _xl_write_direct(_writetable_xl0, T, fname, a)
        return None
    if fname is None:
        return _writetable_xl0(T, nargout=nargout)
    return _writetable_xl0(T, fname, *a, nargout=nargout)

_writematrix_xl0 = _BI['writematrix']
@bi('writematrix')
def _b_writematrix_xl(M, fname=None, *a, nargout=0):
    if fname is not None and _xl_is_file(fname):
        _xl_write_direct(_writematrix_xl0, M, fname, a)
        return None
    if fname is None:
        return _writematrix_xl0(M, nargout=nargout)
    return _writematrix_xl0(M, fname, *a, nargout=nargout)

_writecell_xl0 = _BI['writecell']
@bi('writecell')
def _b_writecell_xl(C, fname=None, *a, nargout=0):
    if fname is not None and _xl_is_file(fname):
        _xl_write_direct(_writecell_xl0, C, fname, a)
        return None
    return _writecell_xl0(C, fname, *a, nargout=nargout)

@bi('xlswrite')
def _b_xlswrite(fname, M, sheet=None, rng=None, nargout=0):
    if sheet is not None and _class(sheet) in ('char', 'string') and rng is None and re.match(r'^\$?[A-Za-z]+\$?\d+', _s(sheet)):
        sheet, rng = None, sheet
    if type(M) is MCell:
        rows = [[(None if (type(v) is float and v != v) else (v if type(v) is str else float(np.asarray(_n(v)).ravel()[0]) if np.asarray(_n(v)).size else None)) for v in r] for r in M.a]
    else:
        X = np.asarray(_n(M), dtype=float)
        if X.ndim < 2:
            X = X.reshape(1, -1)
        rows = [[(None if v != v else (int(v) if float(v).is_integer() and abs(v) < 2 ** 53 else float(v))) for v in r] for r in X]
    _xl_write(fname, rows, sheet, rng)
    return (True, '') if nargout > 1 else (True if nargout else None)

_init_ns()
