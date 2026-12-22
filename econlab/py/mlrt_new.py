
# =====================================================================================
# mlrt_new (2.6): graphics objects with dot access, categorical, dictionary, timetable,
# stack/unstack/rowfun, onCleanup, evalc, memoize, serial parallel-computing functions
# =====================================================================================

# ---------------------------------------------------------------- graphics handles: h.Prop, h.Prop = v
_GP_TR = {'linewidth': 'width', 'color': 'color', 'markersize': 'msize', 'marker': 'marker', 'displayname': 'name', 'facealpha': 'alpha', 'alpha': 'alpha'}
_GP_AX = {'fontsize': 'fontsize', 'xlim': 'xlim', 'ylim': 'ylim', 'zlim': 'zlim', 'xscale': 'xscale', 'yscale': 'yscale', 'xtick': 'xticks', 'ytick': 'yticks',
          'xticklabel': 'xticklabels', 'yticklabel': 'yticklabels', 'ydir': 'ydir', 'clim': 'clim', 'position': 'pos', 'view': 'view'}

def _gobjs(x):
    """graphics objects behind a number or an array of numbers; None if any is not a handle"""
    if type(x) is float:
        v = [x]
    elif type(x) is np.ndarray and x.dtype.kind == 'f' and x.size:
        v = [float(t) for t in x.ravel(order='F')]
    else:
        return None
    out = []
    for t in v:
        ob = _HANDLES.get(t)
        if ob is None:
            if t != int(t) if math.isfinite(t) else True: return None
            if int(t) in _FIGS: ob = ('fig', int(t))
            else: return None
        if ob[0] in ('ax', 'lab', 'leg', 'cb') and (ob[1] not in _FIGS or ob[2] not in _FIGS[ob[1]]['axes']):
            return None
        out.append(ob)
    return out

def _g_ax(ob):
    return _FIGS[ob[1]]['axes'][ob[2]]

def _onoff(b): return 'on' if b else 'off'

def _g_rgb(c):
    if type(c) is str and c.startswith('#') and len(c) == 7:
        return _r(np.array([[int(c[k:k + 2], 16) / 255 for k in (1, 3, 5)]]))
    return c if c is not None else 'none'

def _g_auto(ax, k):
    """limits in use: set by the user, or the data range"""
    if ax.get(k): return [float('nan') if v is None else v for v in ax[k]]
    d = k[0]; lo, hi = math.inf, -math.inf
    for tr in ax['traces']:
        v = tr.get(d)
        if v is None: continue
        a = np.array([[np.nan if q is None else q for q in r] for r in v] if v and type(v[0]) is list else [np.nan if q is None else q for q in v], dtype=float)
        if a.size and np.isfinite(a).any(): lo, hi = min(lo, np.nanmin(a)), max(hi, np.nanmax(a))
    if not lo < hi: return [0.0, 1.0] if lo > hi else [lo - 1, lo + 1]
    if k == 'xlim': return [lo, hi]
    p = 10 ** math.floor(math.log10(hi - lo)); p = next((q * p for q in (0.1, 0.2, 0.5, 1) if (hi - lo) / (q * p) <= 10), p)
    return [math.floor(lo / p) * p, math.ceil(hi / p) * p]

def _g_get(ob, name):
    p = name.lower(); k = ob[0]
    if k == 'fig':
        f = _FIGS[ob[1]]
        d = {'name': f['name'], 'number': float(f['id']), 'currentaxes': (f['axes'][f['cur']]['h'] if f['cur'] in f['axes'] else _E()), 'position': f.get('position', _r(np.array([[100.0, 100.0, 560.0, 420.0]]))),
             'children': _r(np.array([f['axes'][q]['h'] for q in f['axorder'] if q in f['axes']][::-1], dtype=float).reshape(-1, 1)), 'color': _r(np.ones((1, 3))), 'type': 'figure', 'visible': 'on', 'units': 'pixels'}
        return d[p] if p in d else f.get('p_' + p)
    if k == 'tr':
        tr = ob[1]
        if p in ('xdata', 'ydata', 'zdata') and tr.get(p[0]) is not None:
            a = np.array([[np.nan if q is None else q for q in r] for r in tr[p[0]]] if tr[p[0]] and type(tr[p[0]][0]) is list else [[np.nan if q is None else q for q in tr[p[0]]]], dtype=float)
            return _r(a)
        if p == 'linestyle':
            return next((q for q, v in _DASH.items() if v == tr.get('dash')), 'none')
        if p in ('color', 'markerfacecolor', 'markeredgecolor', 'facecolor', 'edgecolor'):
            return _g_rgb(tr.get({'color': 'color', 'markerfacecolor': 'mfill', 'markeredgecolor': 'medge', 'facecolor': 'fill', 'edgecolor': 'edge'}[p], tr.get('color')))
        if p == 'type': return tr['t'].replace('3', '')
        if p == 'visible': return _onoff(not tr.get('hidden'))
        if p == 'marker': return tr.get('marker') or 'none'
        if p in _GP_TR:
            v = tr.get(_GP_TR[p]); return float(v) if type(v) is int else (v if v is not None else _E())
        return tr.get('p_' + p)
    ax = _g_ax(ob)
    if k == 'ax':
        if p in ('xlim', 'ylim', 'zlim'): return _r(np.array([_g_auto(ax, p)], dtype=float))
        if p in ('title', 'xlabel', 'ylabel', 'zlabel', 'subtitle'): return _newhandle(('lab', ob[1], ob[2], p))
        if p == 'legend': return _newhandle(('leg', ob[1], ob[2]))
        if p in ('xgrid', 'ygrid', 'zgrid'): return _onoff(ax['grid'])
        if p in ('xminorgrid', 'yminorgrid'): return _onoff(ax['minorgrid'])
        if p == 'box': return _onoff(ax['box'])
        if p == 'visible': return _onoff(not ax['axisoff'])
        if p == 'children': return _r(np.array([t['h'] for t in ax['traces'] if 'h' in t][::-1], dtype=float).reshape(-1, 1))
        if p == 'parent': return float(ob[1])
        if p == 'type': return 'axes'
        if p == 'fontsize': return float(ax['fontsize'] or 10)
        if p == 'colororder': return _r(np.array([[int(c[q:q + 2], 16) / 255 for q in (1, 3, 5)] for c in ax.get('colororder') or _COLORORDER]))
        if p in _GP_AX:
            v = ax.get(_GP_AX[p])
            if v is None: return _E()
            if type(v) is str: return v
            if p.endswith('ticklabel'): return _ccol(v)
            return _r(np.array([v], dtype=float))
        return ax.get('p_' + p)
    if k == 'lab':
        if p == 'string': return ax[ob[3]]
        if p == 'fontsize': return float(ax.get(ob[3] + 'fs') or (ax['fontsize'] or 10))
        return ax.get('p_' + ob[3] + p)
    if k == 'leg':
        if p == 'location': return ax['legendloc']
        if p == 'string': return MCell(np.array([[t.get('name') or '' for t in ax['traces'] if t.get('legendable')]], dtype=object))
        if p == 'visible': return _onoff(ax['legend'])
        if p == 'fontsize': return float(ax.get('legendfs') or 9)
        if p == 'orientation': return ax.get('legendorient', 'vertical')
        return ax.get('p_leg' + p)
    if k == 'cb':
        if p in ('label', 'title'): return _newhandle(('lab', ob[1], ob[2], 'cblabel'))
        return ax.get('p_cb' + p)

def _g_set(ob, name, v):
    p = name.lower(); k = ob[0]
    if k == 'fig':
        f = _FIGS[ob[1]]
        if p == 'name': f['name'] = _s(v)
        elif p == 'position': f['position'] = v
        elif p == 'numbertitle': f['numbertitle'] = _s(v).lower() != 'off'
        elif p == 'currentaxes':
            q = _gobjs(v)
            if q and q[0][0] == 'ax': f['cur'] = q[0][2]
        else: f['p_' + p] = v
        _DIRTY.add(ob[1]); return
    if k == 'tr':
        tr = ob[1]
        if p in ('xdata', 'ydata'): tr[p[0]] = _jl(_flat(v))
        elif p == 'zdata': tr['z'] = _jl(_na(v)) if tr['t'] not in ('line3', 'scatter3') else _jl(_flat(v))
        elif p == 'visible': tr['hidden'] = _s(v).lower() == 'off' if type(v) is str else not _t(v)
        elif p in ('sizedata',): tr['msize'] = math.sqrt(_f(v))
        elif p == 'cdata': tr['cvals'] = _jl(_flat(v))
        elif p in _KNOWN_TR: _apply_props(tr, {p: v})
        else: tr['p_' + p] = v
        _DIRTY.update(_FIGS.keys()); return
    ax = _g_ax(ob); _DIRTY.add(ob[1])
    if k == 'ax':
        if p in ('title', 'xlabel', 'ylabel', 'zlabel', 'subtitle'): ax[p] = _label_arg([v])
        elif p in ('xminorgrid', 'yminorgrid'): ax['minorgrid'] = _isontext(v)
        elif p in ('xgrid', 'ygrid', 'zgrid'): ax['grid'] = _isontext(v)
        elif p == 'box': ax['box'] = _isontext(v)
        elif p == 'visible': ax['axisoff'] = not _isontext(v)
        elif p == 'clim': ax['clim'] = _jl(_flat(v))
        elif p == 'position': ax['pos'] = _jl(_flat(v))
        elif p == 'colororder': ax['colororder'] = ['#%02X%02X%02X' % tuple(int(round(255 * c)) for c in r) for r in np.atleast_2d(_na(v))]
        elif p in ('xticklabel', 'yticklabel'): ax[p + 's'] = _cellstrs(v) if type(v) in (MCell, MStr) else ([] if _numel(v) == 0 else [_num2s(q) for q in _flat(v)])
        elif p in ('xtick', 'ytick'): ax[p + 's'] = _jl(_flat(v))
        elif p in ('xscale', 'yscale', 'ydir'): ax[p] = _s(v).lower()
        elif p == 'fontsize': ax['fontsize'] = _f(v)
        elif p in ('xlim', 'ylim', 'zlim'): _BI[p](float(ax['h']), v)
        elif p == 'colormap': _BI['colormap'](float(ax['h']), v)
        else: ax['p_' + p] = v
    elif k == 'lab':
        if p == 'string': ax[ob[3]] = _label_arg([v])
        elif p == 'fontsize': ax[ob[3] + 'fs'] = _f(v)
        elif p == 'color': ax[ob[3] + 'color'] = _color(v)
        else: ax['p_' + ob[3] + p] = v
    elif k == 'leg':
        if p == 'location': ax['legendloc'] = _s(v).lower(); ax['legend'] = True
        elif p == 'orientation': ax['legendorient'] = _s(v).lower()
        elif p == 'fontsize': ax['legendfs'] = _f(v)
        elif p == 'visible': ax['legend'] = _isontext(v)
        elif p == 'box': ax['legendbox'] = _isontext(v)
        elif p == 'string':
            for t, l in zip([t for t in ax['traces'] if t.get('legendable')], _cellstrs(v)): t['name'] = l; t['showlegend'] = True
        else: ax['p_leg' + p] = v
    elif k == 'cb':
        if p in ('label', 'title') and type(v) in (str, MStr): ax['cblabel'] = _s(v)
        else: ax['p_cb' + p] = v

_KNOWN_TR = ('linewidth', 'color', 'displayname', 'markersize', 'markerfacecolor', 'markeredgecolor', 'linestyle', 'marker', 'facecolor', 'edgecolor', 'facealpha', 'alpha')

def _isontext(v):
    return _s(v).lower() == 'on' if type(v) in (str, MStr) else bool(_t(v))

def _g_fld(x, name):
    ob = _gobjs(x)
    if ob is None: return None
    out = [_g_get(o, name) for o in ob]
    if any(v is None for v in out):
        raise MError("Unrecognized method, property, or field '%s' for class '%s'." % (name, _G_CLASS.get(ob[0][0], 'matlab.graphics.Graphics')))
    if len(out) == 1: return out[0]
    c = np.empty((len(out), 1), dtype=object)
    for i, v in enumerate(out): c[i, 0] = v
    return MCell(c)

_G_CLASS = {'fig': 'matlab.ui.Figure', 'ax': 'matlab.graphics.axis.Axes', 'tr': 'matlab.graphics.chart.primitive.Line', 'lab': 'matlab.graphics.primitive.Text',
            'leg': 'matlab.graphics.illustration.Legend', 'cb': 'matlab.graphics.illustration.ColorBar'}

_fld_new0 = _fld
def _fld(S, name):
    if type(S) is float or type(S) is np.ndarray:
        r = _g_fld(S, name if type(name) is str else _s(name))
        if r is not None: return r
    elif type(S) is MNew:
        return S.fld(name if type(name) is str else _s(name))
    return _fld_new0(S, name)

_setv_new0 = _setv
def _setv(cur, own, path, rhs):
    t = type(cur)
    if (t is float or t is np.ndarray) and path[0][0] == '.':
        ob = _gobjs(cur)
        if ob is not None:
            nm = path[0][1] if type(path[0][1]) is str else _s(path[0][1])
            if len(path) == 1:
                for o in ob: _g_set(o, nm, rhs)
            else:
                for o in ob:
                    v = _g_get(o, nm)
                    w = _setv(v if v is not None else _E(), False, path[1:], rhs)
                    if not (type(v) is float and _HANDLES.get(v) is not None): _g_set(o, nm, w)
            return cur
    if t is np.ndarray and path[0][0] == '()' and len(path) > 1 and path[1][0] == '.':
        try: sub = _idx(cur, path[0][1]) if cur.size and _gobjs(cur) is not None else None
        except MError: sub = None
        if sub is not None and _gobjs(sub) is not None:
            _setv(sub, False, path[1:], rhs)
            return cur
    if t is MNew:
        return cur.setv(path, rhs)
    return _setv_new0(cur, own, path, rhs)

@bi('set')
def _b_set(h, *a, nargout=0):
    ob = _gobjs(h)
    if ob is None: raise MError('Invalid or deleted object.')
    a = list(a)
    if len(a) == 1 and type(a[0]) is MStruct: a = [x for kv in a[0].f.items() for x in kv]
    for i in range(0, len(a) - 1, 2):
        nm, v = a[i], a[i + 1]
        if type(nm) is MCell:
            for q, w in zip(_cellstrs(nm), v.a.ravel(order='F')):
                for o in ob: _g_set(o, q, w)
        else:
            for o in ob: _g_set(o, _s(nm), v)
    return None

@bi('get')
def _b_get(h, prop=None, nargout=1):
    if prop is None:
        ob = _gobjs(h)
        if ob is None: raise MError('Invalid or deleted object.')
        ks = {'ax': ['XLim', 'YLim', 'XScale', 'YScale', 'XGrid', 'YGrid', 'Box', 'FontSize', 'Title', 'XLabel', 'YLabel', 'Children', 'Type'], 'fig': ['Name', 'Number', 'Position', 'Children', 'Type'],
              'tr': ['Color', 'LineStyle', 'LineWidth', 'Marker', 'MarkerSize', 'XData', 'YData', 'DisplayName', 'Type']}.get(ob[0][0], ['String', 'FontSize'])
        return MStruct({k: v for k, v in ((k, _g_get(ob[0], k)) for k in ks) if v is not None})
    r = _g_fld(h, _s(prop))
    if r is None: raise MError('Invalid or deleted object.')
    return r

@bi('ishandle', 'isgraphics', 'ishghandle')
def _b_ishandle(h, typ=None, nargout=1):
    a = _na(h)
    f = lambda v: (lambda o: o is not None and (typ is None or _g_get(o[0], 'type') == _s(typ).lower()))(_gobjs(float(v)))
    return _r(np.array([f(v) for v in a.ravel()], dtype=bool).reshape(a.shape))

@bi('findobj', 'findall')
def _b_findobj(*a, nargout=1):
    a = list(a); root = None
    if a and type(a[0]) not in (str, MStr): root = _gobjs(a.pop(0))
    want = _nv([x if type(x) is not MStr else _s(x) for x in a if not (type(x) is str and x.startswith('-'))])
    out = []
    for fid in _FIGORDER:
        if root and root[0][0] == 'fig' and root[0][1] != fid: continue
        for ax in _FIGS[fid]['axes'].values():
            if root and root[0][0] == 'ax' and _g_ax(root[0]) is not ax: continue
            for h, ob in [(ax['h'], ('ax', fid, ax['key']))] + [(t['h'], ('tr', t)) for t in ax['traces'][::-1] if 'h' in t]:
                if all(_isequal_txt(_g_get(ob, k), v) for k, v in want.items()): out.append(h)
    return _r(np.array(out, dtype=float).reshape(-1, 1)) if out else _E()

def _isequal_txt(a, b):
    if type(a) is str or type(b) is str: return type(a) is str and type(b) is str and a.lower() == b.lower()
    return a is not None and bool(_BI['isequal'](a, b))

def _g_ret(name, kind, key=None):
    f0 = _BI[name]
    def f(*a, nargout=0):
        a = list(a)
        r = f0(*a, nargout=0)
        if nargout:
            ax, _ = _target_ax(a) if a else (_gca(), a)
            fid = next(i for i, g in _FIGS.items() if g['axes'].get(ax['key']) is ax)
            return _newhandle((kind, fid, ax['key']) + ((key,) if key else ()))
        if kind == 'lab':
            pr = _nv(a[1:]) if a and type(a[0]) in (str, MCell, MStr) else _nv(a[2:])
            ax, _ = _target_ax(a)
            if 'fontsize' in pr: ax[key + 'fs'] = _f(pr['fontsize'])
            if 'color' in pr: ax[key + 'color'] = _color(pr['color'])
        return r
    return f
for _k in ('title', 'xlabel', 'ylabel', 'zlabel', 'subtitle'):
    _BI[_k] = _g_ret(_k, 'lab', _k)
_BI['legend'] = _g_ret('legend', 'leg')
_BI['colorbar'] = _g_ret('colorbar', 'cb')

_b_axes0 = _BI.get('axes')
@bi('axes')
def _b_axes(*a, nargout=0):
    if a and type(a[0]) is float and _gobjs(a[0]) and _gobjs(a[0])[0][0] == 'ax':
        ob = _gobjs(a[0])[0]
        _CURFIG[0] = ob[1]; _FIGS[ob[1]]['cur'] = ob[2]
        return a[0] if nargout else None
    pr = _nv(list(a))
    f = _gcf()
    ax = _newax(f, 'ax%d' % (len(f['axorder']) + 1), _jl(_flat(pr['position'])) if 'position' in pr else None)
    _touch()
    return ax['h'] if nargout else None

@bi('hggroup', 'uistack', 'movegui', 'set_param')
def _b_noop_g(*a, nargout=0):
    return None

# ---------------------------------------------------------------- generic object
class MNew(object):
    """Object with fields, methods and a display: f = properties, m = methods {name: fn(self, *args, nargout)}"""
    __slots__ = ('cls', 'f', 'm', 'show', 'handle', 'x')
    def __init__(self, cls, f=None, m=None, show=None, handle=False, x=None):
        self.cls, self.f, self.m, self.show, self.handle, self.x = cls, dict(f or {}), dict(m or {}), show, handle, x
    def fld(self, n):
        if n in self.f:
            v = self.f[n]
            return v(self) if callable(v) and type(v) is not MFunc else v
        if n in self.m:
            g = self.m[n]
            return MFunc(lambda *a, nargout=1: g(self, *a, nargout=nargout), n)
        raise MError("Unrecognized method, property, or field '%s' for class '%s'." % (n, self.cls))
    def copy(self):
        return MNew(self.cls, self.f, self.m, self.show, self.handle, self.x)
    def setv(self, path, rhs):
        o = self if self.handle else self.copy()
        k, a = path[0]
        if k != '.': raise MError("Unable to index into an object of class '%s'." % self.cls)
        n = a if type(a) is str else _s(a)
        if n not in o.f: raise MError("Unrecognized property '%s' for class '%s'." % (n, self.cls))
        o.f[n] = rhs if len(path) == 1 else _setv(o.fld(n), False, path[1:], rhs)
        return o

def _mnew_body(x):
    if x.show: return x.show(x)
    w = max([len(k) for k in x.f] + [4])
    out = '  %s with properties:\n\n' % x.cls
    for k in x.f:
        v = x.fld(k)
        t = _summ(v)
        out += '    ' + k.rjust(w) + ': ' + ('[%s]' % t if re.match(r'^\d+×\d', t) else t) + '\n'
    return out + '\n'

_mcall_new0 = _mcall
def _mcall(S, name, args, nargout=1):
    if type(S) is MNew:
        if callable(args) and type(args) is not list: args = args(S.fld(name))
        if name in S.m: return S.m[name](S, *args, nargout=nargout)
        return _idx(S.fld(name), args, nargout)
    return _mcall_new0(S, name, args, nargout)

_call_new0 = _call
def _call(name, args, nargout=1):
    for a in args:
        if type(a) is MNew and name in a.m:
            return a.m[name](a, *[x for x in args if x is not a], nargout=nargout) if a is args[0] or len(args) == 1 else a.m[name](*args, nargout=nargout)
    return _call_new0(name, args, nargout)

# ---------------------------------------------------------------- categorical
class MCat(object):
    """c: int codes (0-based, -1 = <undefined>), cats: category names, ordinal flag"""
    __slots__ = ('c', 'cats', 'ord')
    def __init__(self, c, cats, ord=False):
        self.c, self.cats, self.ord = c, list(cats), ord

def _cat_text(x):
    """2-D object array of texts (None = undefined)"""
    if type(x) is MCat:
        out = np.empty(x.c.shape, dtype=object)
        for i in np.ndindex(*x.c.shape): out[i] = x.cats[x.c[i]] if x.c[i] >= 0 else None
        return out
    if type(x) is MStr: return np.array([None if v in (None, '') else v for v in x.a.ravel()], dtype=object).reshape(x.a.shape)
    if type(x) is MCell: return np.array([None if _s(v) == '' else _s(v) for v in x.a.ravel()], dtype=object).reshape(x.a.shape)
    if type(x) is str: return np.array([[x]], dtype=object)
    a = _arr(x)
    if a.dtype == bool: return np.array(['true' if v else 'false' for v in a.ravel()], dtype=object).reshape(a.shape)
    return np.array([None if v != v else _num2s(v) for v in a.ravel()], dtype=object).reshape(a.shape)

@bi('categorical')
def _b_categorical(x=None, *a, nargout=1):
    if x is None: return MCat(np.zeros((0, 0), dtype=int), [])
    a = list(a); ordn = False
    for i in range(len(a) - 1):
        if type(a[i]) in (str, MStr) and _s(a[i]).lower() in ('ordinal', 'protected'):
            if _s(a[i]).lower() == 'ordinal': ordn = bool(_t(a[i + 1]))
            a = a[:i] + a[i + 2:]
            break
    T = _cat_text(x)
    if a:
        vals = [v for v in _cat_text(a[0]).ravel(order='F')]
    elif type(x) is MCat:
        vals = x.cats
    elif type(x) in (MStr, MCell, str):
        vals = sorted({v for v in T.ravel() if v is not None})
    else:
        vals = [_num2s(v) if _arr(x).dtype != bool else ('true' if v else 'false') for v in np.unique(_arr(x)[~np.isnan(_arr(x).astype(float))])]
    names = [_s(v) for v in _cat_text(a[1]).ravel(order='F')] if len(a) > 1 else vals
    pos = {v: i for i, v in enumerate(vals)}
    un = list(dict.fromkeys(names)); re_ = [un.index(n) for n in names]
    c = np.array([re_[pos[v]] if v in pos else -1 for v in T.ravel()], dtype=int).reshape(T.shape)
    return MCat(c, un, ordn or (type(x) is MCat and x.ord))

def _cat_bi(name, fallback=None):
    def deco(f):
        f0 = _BI.get(name)
        def g(*a, nargout=1):
            if any(type(v) is MCat for v in a): return f(*a, nargout=nargout)
            if f0 is None: raise MError("Undefined function '%s' for input arguments of type '%s'." % (name, _class(a[0]) if a else 'double'))
            return f0(*a, nargout=nargout)
        _BI[name] = g
        return g
    return deco

def _ccol(v, row=False):
    c = np.empty((1, len(v)) if row else (len(v), 1), dtype=object)
    for i, x in enumerate(v): c.flat[i] = x
    return MCell(c)

@bi('iscategorical')
def _b_iscategorical(x, nargout=1): return type(x) is MCat
@_cat_bi('categories')
def _c_categories(x, nargout=1): return _ccol(x.cats)
@_cat_bi('countcats')
def _c_countcats(x, nargout=1):
    r = np.array([float((x.c == k).sum()) for k in range(len(x.cats))])
    return _r(r.reshape(1, -1) if x.c.shape[0] == 1 else r.reshape(-1, 1))
@_cat_bi('double')
def _c_double(x, nargout=1): return _r(np.where(x.c >= 0, x.c + 1.0, np.nan))
@_cat_bi('cellstr')
def _c_cellstr(x, nargout=1):
    T = _cat_text(x); return MCell(np.array(['<undefined>' if v is None else v for v in T.ravel()], dtype=object).reshape(T.shape))
@_cat_bi('string')
def _c_string(x, nargout=1): return MStr(_cat_text(x))
@_cat_bi('char')
def _c_char(x, nargout=1): return _s(_c_cellstr(x).a.flat[0]) if x.c.size == 1 else _BI['char'](_c_cellstr(x))
@_cat_bi('isundefined')
def _c_isundef(x, nargout=1): return _r(x.c < 0)
@_cat_bi('ismissing')
def _c_ismissing(x, *a, nargout=1): return _r(x.c < 0)
@_cat_bi('unique')
def _c_unique(x, *a, nargout=1):
    u, i, j = np.unique(x.c.ravel(order='F'), return_index=True, return_inverse=True)
    sh = (1, -1) if x.c.shape[0] == 1 else (-1, 1)
    o = (MCat(u.reshape(sh), x.cats, x.ord), _r((i + 1.0).reshape(-1, 1)), _r((j + 1.0).reshape(-1, 1)))
    return o[:nargout] if nargout > 1 else o[0]
@_cat_bi('sort')
def _c_sort(x, *a, nargout=1):
    f = x.c.ravel(order='F'); o = np.argsort(np.where(f < 0, 10 ** 9, f), kind='stable')
    r = MCat(f[o].reshape(x.c.shape, order='F'), x.cats, x.ord)
    return (r, _r((o + 1.0).reshape(x.c.shape, order='F'))) if nargout > 1 else r
@_cat_bi('ismember')
def _c_ismember(x, s, nargout=1):
    S = set(_cat_text(s).ravel()); T = _cat_text(x)
    return _r(np.array([v in S and v is not None for v in T.ravel()], dtype=bool).reshape(T.shape))
@_cat_bi('addcats')
def _c_addcats(x, new, *a, nargout=1): return MCat(x.c, x.cats + [n for n in _cellstrs_any(new) if n not in x.cats], x.ord)
@_cat_bi('removecats')
def _c_removecats(x, rem=None, nargout=1):
    r = set(_cellstrs_any(rem)) if rem is not None else {n for k, n in enumerate(x.cats) if not (x.c == k).any()}
    keep = [n for n in x.cats if n not in r]; mp = [keep.index(n) if n in keep else -1 for n in x.cats] + [-1]
    return MCat(np.array([mp[v] for v in x.c.ravel()], dtype=int).reshape(x.c.shape), keep, x.ord)
@_cat_bi('renamecats')
def _c_renamecats(x, a, b=None, nargout=1):
    if b is None: return MCat(x.c, _cellstrs_any(a), x.ord)
    mp = dict(zip(_cellstrs_any(a), _cellstrs_any(b))); return MCat(x.c, [mp.get(n, n) for n in x.cats], x.ord)
@_cat_bi('reordercats')
def _c_reordercats(x, o=None, nargout=1):
    new = sorted(x.cats) if o is None else (_cellstrs_any(o) if type(o) in (MCell, MStr) else [x.cats[int(k) - 1] for k in _flat(o)])
    mp = [new.index(n) for n in x.cats] + [-1]
    return MCat(np.array([mp[v] for v in x.c.ravel()], dtype=int).reshape(x.c.shape), new, x.ord)
@_cat_bi('mergecats')
def _c_mergecats(x, old, new=None, nargout=1):
    old = _cellstrs_any(old); new = _s(new) if new is not None else old[0]
    cats = []
    for n in x.cats:
        m = new if n in old else n
        if m not in cats: cats.append(m)
    mp = [cats.index(new if n in old else n) for n in x.cats] + [-1]
    return MCat(np.array([mp[v] for v in x.c.ravel()], dtype=int).reshape(x.c.shape), cats, x.ord)
@_cat_bi('summary')
def _c_summary(x, nargout=0):
    n = _c_countcats(x); _EMIT[0]('out', '\n' + ''.join('     %s      %d \n' % (c, v) for c, v in zip(x.cats, _flat(n))) + '\n')
@_cat_bi('histogram')
def _c_histogram(x, *a, nargout=0): return _c_bar(x, None, nargout=nargout)
@_cat_bi('bar')
def _c_bar(x, y=None, *a, nargout=0):
    v = _c_countcats(x) if y is None else y
    pos = np.arange(1.0, len(x.cats) + 1) if y is None else _flat(_c_double(x))
    r = _BI['bar'](_r(pos.reshape(1, -1)), _r(_flat(v).reshape(1, -1)), *a, nargout=nargout)
    ax = _gca(); ax['xticks'] = list(range(1, len(x.cats) + 1)); ax['xticklabels'] = list(x.cats); _touch()
    return r

def _cellstrs_any(v):
    if type(v) is MCat: return [t for t in _cat_text(v).ravel(order='F')]
    if type(v) is MStr: return [t for t in v.a.ravel(order='F')]
    return _cellstrs(v)

def _cat_cmp(op, f):
    f0 = globals()[op]
    def g(a, b):
        if type(a) is MCat or type(b) is MCat:
            A, B = _cat_text(a), _cat_text(b)
            if f in ('eq', 'ne'):
                r = np.vectorize(lambda p, q: p is not None and p == q, otypes=[bool])(A, B)
                return _r(r if f == 'eq' else ~r)
            c = a if type(a) is MCat else b
            if not c.ord: raise MError('Relational comparisons are not allowed for categorical arrays that are not ordinal.')
            ix = {n: k for k, n in enumerate(c.cats)}
            h = {'lt': lambda p, q: p < q, 'le': lambda p, q: p <= q, 'gt': lambda p, q: p > q, 'ge': lambda p, q: p >= q}[f]
            return _r(np.vectorize(lambda p, q: p in ix and q in ix and h(ix[p], ix[q]), otypes=[bool])(A, B))
        return f0(a, b)
    globals()[op] = g
for _o, _k in (('_eq', 'eq'), ('_ne', 'ne'), ('_lt', 'lt'), ('_le', 'le'), ('_gt', 'gt'), ('_ge', 'ge')):
    if _o in globals(): _cat_cmp(_o, _k)

def _cat_join(items, axis):
    ref = next(x for x in items if type(x) is MCat); cats = list(ref.cats); L = []
    for x in items:
        if _numel(x) == 0: continue
        T = _cat_text(x)
        for v in T.ravel():
            if v is not None and v not in cats: cats.append(v)
        L.append(np.array([cats.index(v) if v is not None else -1 for v in T.ravel()], dtype=int).reshape(T.shape))
    return MCat(np.concatenate(L, axis=axis), cats, ref.ord)

_hcat_new0 = _hcat
def _hcat(items):
    items = list(items)
    return _cat_join(items, 1) if any(type(x) is MCat for x in items) else _hcat_new0(items)
_vcat_new0 = _vcat
def _vcat(items):
    items = list(items)
    if any(type(x) is MCat for x in items): return _cat_join(items, 0)
    r = _vcat_new0(items)
    if type(r) is MTable:
        rt = next((x.rt for x in items if type(x) is MTable and x.rt), None)
        if rt and rt in r.names: r.rt = rt
    return r

# table columns of categorical type
_tb_ascol_n0 = _tb_ascol
def _tb_ascol(v, n=None):
    if type(v) is MCat:
        return MCat(v.c.reshape(-1, 1), v.cats, v.ord) if 1 in v.c.shape and (v.c.shape[0] == 1 and (n is None or v.c.shape[1] == n) and v.c.shape[1] > 1) else v
    return _tb_ascol_n0(v, n)
_tb_nrows_n0 = _tb_nrows
def _tb_nrows(c): return c.c.shape[0] if type(c) is MCat else _tb_nrows_n0(c)
_tb_take_n0 = _tb_take
def _tb_take(c, idx): return MCat(c.c[idx, :], c.cats, c.ord) if type(c) is MCat else _tb_take_n0(c, idx)
_tb_cell_n0 = _tb_cell
def _tb_cell(c, i):
    if type(c) is MCat: return '    '.join('<undefined>' if v is None else v for v in _cat_text(c)[i])
    return _tb_cell_n0(c, i)
_tb_groups_n0 = _tb_groups
def _tb_groups(T, gvars):
    if any(type(c) is MCat for c in T.cols):
        T = MTable([MCell(_c_cellstr(c).a) if type(c) is MCat else c for c in T.cols], T.names, T.rownames)
    return _tb_groups_n0(T, gvars)
_gsum0 = _BI['groupsummary']
@bi('groupsummary')
def _b_gsum(T, *a, nargout=1):
    R = _gsum0(MTable([_c_cellstr(c) if type(c) is MCat else c for c in T.cols], T.names, T.rownames) if any(type(c) is MCat for c in T.cols) else T, *a, nargout=1)
    for nm, c in zip(T.names, T.cols):
        if type(c) is MCat and nm in R.names:
            k = R.names.index(nm); R.cols[k] = _b_categorical(R.cols[k], _ccol(c.cats))
    return R

# ---------------------------------------------------------------- dictionary
class MDict(object):
    __slots__ = ('d', 'kc', 'vc')
    def __init__(self, d=None, kc=None, vc=None): self.d, self.kc, self.vc = d if d is not None else {}, kc, vc

def _dk(x):
    """list of hashable keys of x"""
    if type(x) in (str, MStr, MCell): return [('s', t) for t in _cellstrs_any(x)]
    if type(x) is MCat: return [('s', t) for t in _cat_text(x).ravel(order='F')]
    return [('n', float(v)) for v in _flat(x)]
def _dkv(ks, shape=None):
    if not ks: return _E()
    if ks[0][0] == 's': return _str_arr([k[1] for k in ks], shape or (len(ks), 1))
    return _r(np.array([k[1] for k in ks]).reshape(shape or (-1, 1)))
def _dvals(x):
    if type(x) is MCell: return [v for v in x.a.ravel(order='F')], 'cell'
    if type(x) is MStr: return [_S(v) for v in x.a.ravel(order='F')], 'string'
    if type(x) is str: return [_S(x)], 'string'
    a = _arr(x) if type(x) in (float, bool, np.ndarray, complex) else None
    if a is None: return [x], _class(x)
    return [_r(np.array([[v]])) for v in a.ravel(order='F')], _class(x)
def _djoin(vals, vc, shape):
    if vc == 'cell' or any(type(v) not in (float, bool, MStr, complex) for v in vals):
        if len(vals) == 1 and vc != 'cell': return vals[0]
        c = np.empty(shape, dtype=object)
        for i, v in zip(np.ndindex(*shape[::-1]), vals): c[i[::-1]] = v
        return MCell(c)
    if vals and type(vals[0]) is MStr: return MStr(np.array([v.a.flat[0] for v in vals], dtype=object).reshape(shape, order='F'))
    return _r(np.array(vals).reshape(shape, order='F'))

@bi('dictionary')
def _b_dictionary(*a, nargout=1):
    D = MDict()
    if len(a) == 2 and _numel(a[1]) != len(_dk(a[0])) and len(_dk(a[0])) == 1:
        D.d[_dk(a[0])[0]] = a[1]; D.vc = _class(a[1])
        return D
    for i in range(0, len(a) - 1, 2):
        v, D.vc = _dvals(a[i + 1]); D.d.update(zip(_dk(a[i]), v))
    return D
def _dict_bi(name, f):
    f0 = _BI.get(name)
    def g(*a, nargout=1):
        if a and type(a[0]) is MDict: return f(*a)
        if f0 is None: raise _unrec(name)
        return f0(*a, nargout=nargout)
    _BI[name] = g
_dict_bi('keys', lambda D, *a: _dkv(list(D.d)))
_dict_bi('values', lambda D, *a: _djoin(list(D.d.values()) if not a else [_dget(D, k) for k in _dk(a[0])], D.vc, (len(D.d) if not a else len(_dk(a[0])), 1)))
_dict_bi('isKey', lambda D, k: _r(np.array([q in D.d for q in _dk(k)], dtype=bool).reshape(_shape(k) if type(k) is not str else (1, 1), order='F')))
_dict_bi('numEntries', lambda D: float(len(D.d)))
_dict_bi('numel', lambda D: 1.0)
_dict_bi('remove', lambda D, k: MDict({q: v for q, v in D.d.items() if q not in set(_dk(k))}, D.kc, D.vc))
_dict_bi('insert', lambda D, k, v: MDict({**D.d, **dict(zip(_dk(k), _dvals(v)[0]))}, D.kc, _dvals(v)[1]))
_dict_bi('lookup', lambda D, k, *a: _djoin([D.d.get(q, a[1] if len(a) > 1 else None) if q in D.d or len(a) > 1 else _dget(D, q) for q in _dk(k)], D.vc, _shape(k) if type(k) is not str else (1, 1)))
_dict_bi('isConfigured', lambda D: bool(D.d))
def _dget(D, k):
    if k not in D.d: raise MError('Key not found.', 'MATLAB:dictionary:ScalarKeyNotFound')
    return D.d[k]

# ---------------------------------------------------------------- timetable: an MTable whose rt names the row-times column
def _tt(T, rt):
    T.rt = rt
    return T
@bi('timetable')
def _b_timetable(*a, nargout=1):
    a = list(a); inn = None
    if a and type(a[-1]) is _InNames: inn = a.pop().names
    opts = {}; pos = []
    i = 0
    while i < len(a):
        if type(a[i]) in (str, MStr) and _s(a[i]).lower() in ('rowtimes', 'variablenames', 'timestep', 'starttime', 'samplerate') and i + 1 < len(a):
            opts[_s(a[i]).lower()] = a[i + 1]; i += 2
        else:
            pos.append(a[i]); i += 1
    if 'rowtimes' in opts:
        rt = opts['rowtimes']; nms = (inn or [])[:len(pos)]; tn = 'Time'
    elif 'timestep' in opts or 'samplerate' in opts:
        n = _tb_nrows(_tb_ascol(pos[0])); st = opts.get('timestep'); dd = st.d.flat[0] if st is not None else 1 / _f(opts['samplerate']) / 86400
        t0 = opts.get('starttime'); base = t0.d.flat[0] if t0 is not None else 0.0
        d = (base + dd * np.arange(n)).reshape(-1, 1)
        rt = MDatetime(d) if type(t0) is MDatetime else MDuration(d, getattr(st, 'fmt', 's')); nms = (inn or [])[:len(pos)]; tn = 'Time'
    else:
        if not pos or type(pos[0]) not in (MDatetime, MDuration): raise MError('Input must contain a datetime or duration vector as the row times.')
        rt = pos.pop(0); tn = inn[0] if inn and inn[0] else 'Time'; nms = (inn or [])[1:]
    if 'variablenames' in opts: nms = _cellstrs_any(opts['variablenames'])
    n = rt.d.size; cols, used = [_tb_ascol(rt, n)], {tn}
    names = [tn]
    for k, v in enumerate(pos):
        c = _tb_ascol(v, n)
        if _tb_nrows(c) != n: raise MError('All timetable variables must have the same number of rows as the row times.')
        cols.append(c); names.append(_tb_valid_name(nms[k] if k < len(nms) and nms[k] else 'Var%d' % (k + 1), used))
    return _tt(MTable(cols, names), tn)
@bi('istimetable')
def _b_istimetable(x, nargout=1): return type(x) is MTable and x.rt is not None
@bi('table2timetable')
def _b_t2tt(T, *a, nargout=1):
    o = _nv([_s(x) if type(x) is MStr else x for x in a]); T = MTable(list(T.cols), list(T.names))
    if 'rowtimes' in o:
        r = o['rowtimes']
        if type(r) in (MDatetime, MDuration): T.cols.insert(0, _tb_ascol(r, T.height())); T.names.insert(0, 'Time'); return _tt(T, 'Time')
        nm = _s(r)
    else: nm = next((n for n, c in zip(T.names, T.cols) if type(c) in (MDatetime, MDuration)), None)
    if nm not in T.names: raise MError('Input table must contain a datetime or duration variable for the row times.')
    k = T.names.index(nm); T.cols.insert(0, T.cols.pop(k)); T.names.insert(0, T.names.pop(k))
    return _tt(T, nm)
@bi('timetable2table')
def _b_tt2t(T, *a, nargout=1):
    o = _nv(list(a)); k = 0 if _t(o.get('convertrowtimes', True)) else 1
    return MTable(list(T.cols[k:]), list(T.names[k:]))

_tb_var_index_n0 = _tb_var_index
def _tb_var_index(T, k):
    if T.rt is None: return _tb_var_index_n0(T, k)
    if k is COLON or (type(k) is str and k == ':'): return list(range(len(T.names)))
    if type(k) is MStr: k = _ccol(_cellstrs_any(k))
    if type(k) in (str, MCell): r = _tb_var_index_n0(T, k)
    else: r = [j + 1 for j in _tb_var_index_n0(MTable(T.cols[1:], T.names[1:]), k)]
    return r
_idx_new0 = _idx
def _idx(A, args, nargout=1):
    t = type(A)
    if t is MTable and A.rt is not None:
        if type(args) is not list: args = args(A)
        if len(args) == 2 and type(args[0]) is MCalDur: raise MError('Invalid row subscript.')
        if len(args) == 2 and type(args[0]) is MDatetime:
            d = A.cols[0].d.ravel(); args = [_r(np.array([i + 1.0 for q in args[0].d.ravel(order='F') for i in np.flatnonzero(d == q)]).reshape(-1, 1)), args[1]]
        if len(args) == 2 and type(args[0]) is MNew and args[0].cls == 'timerange':
            args = [_r(args[0].x(A.cols[0].d.ravel()).reshape(-1, 1)), args[1]]
        ri = _tb_row_index(A, args[0]); vi = _tb_var_index(A, args[1])
        vi = [0] + [j for j in vi if j != 0]
        return _tt(MTable([_tb_take(A.cols[j], ri) for j in vi], [A.names[j] for j in vi]), A.rt)
    if t is MCat:
        if type(args) is not list: args = args(A)
        r = _idx_new0(A.c + 0.0, args)
        return MCat(np.asarray(_arr(r)).astype(int), A.cats, A.ord)
    if t is MDict:
        if type(args) is not list: args = args(A)
        k = _dk(args[0]); return _djoin([_dget(A, q) for q in k], A.vc, _shape(args[0]) if type(args[0]) is not str else (1, 1))
    if t is MNew:
        if 'subsref' in A.m:
            if type(args) is not list: args = args(A)
            return A.m['subsref'](A, *args, nargout=nargout)
        raise MError("Unable to index into an object of class '%s'." % A.cls)
    return _idx_new0(A, args, nargout)
_bix_new0 = _bix
def _bix(A, args):
    if type(A) is MTable and A.rt is not None:
        if type(args) is not list: args = args(A)
        if args[1] is COLON or (type(args[1]) is str and args[1] == ':'): return _bix(MTable(A.cols[1:], A.names[1:]), args)
    if type(A) is MDict:
        if type(args) is not list: args = args(A)
        return _dget(A, _dk(args[0])[0])
    if type(A) is MTable and len(args if type(args) is list else []) == 2:
        vi = _tb_var_index(A, args[1])
        if any(type(A.cols[j]) is MCat for j in vi):
            return _cat_join([_tb_take(A.cols[j], _tb_row_index(A, args[0])) for j in vi], 1)
    return _bix_new0(A, args)
_assign_val_new0 = _assign_val
def _assign_val(A, args, rhs, own):
    if type(A) is MDict:
        v, vc = _dvals(rhs); ks = _dk(args[0])
        D = MDict(dict(A.d), A.kc, A.vc or vc)
        if type(rhs) is np.ndarray and rhs.size == 0:
            for k in ks: D.d.pop(k, None)
            return D
        if len(ks) == 1 and len(v) != 1: D.d[ks[0]] = rhs
        else: D.d.update(zip(ks, v * len(ks) if len(v) == 1 else v))
        return D
    if type(A) is MCat:
        T = _cat_text(rhs) if _numel(rhs) else np.array([[None]], dtype=object); cats = list(A.cats)
        for q in T.ravel():
            if q is not None and q not in cats:
                if A.ord: raise MError("Unable to add the new category to an ordinal array.")
                cats.append(q)
        R = _r(np.array([cats.index(q) + 0.0 if q is not None else -1.0 for q in T.ravel()]).reshape(T.shape))
        c = _assign_val_new0(A.c + 0.0, args, R, False)
        return MCat(np.asarray(_arr(c)).astype(int), cats, A.ord)
    return _assign_val_new0(A, args, rhs, own)

@bi('timerange')
def _b_timerange(a, b, typ='openright', nargout=1):
    a = _b_datetime_any(a); b = _b_datetime_any(b); t = _s(typ).lower()
    lo, hi = a.d.flat[0], b.d.flat[0]
    f = lambda d: ((d >= lo) if t in ('closed', 'openright', 'closedleft') else (d > lo)) & ((d <= hi) if t in ('closed', 'closedright', 'openleft') else (d < hi))
    return MNew('timerange', x=f)
def _b_datetime_any(x): return x if type(x) in (MDatetime, MDuration) else _BI['datetime'](x if type(x) is str else _s(x))

_TT_AGG = {'mean': np.nanmean, 'sum': np.nansum, 'min': np.nanmin, 'max': np.nanmax, 'median': np.nanmedian, 'count': lambda v: float(np.sum(~np.isnan(v))), 'first': lambda v: v[0], 'firstvalue': lambda v: v[0], 'last': lambda v: v[-1],
           'lastvalue': lambda v: v[-1], 'std': lambda v: np.nanstd(v, ddof=1) if v.size > 1 else 0.0, 'mode': lambda v: float(_pyst_mode(v)), 'prod': np.nanprod}
def _pyst_mode(v):
    u, c = np.unique(v[~np.isnan(v)], return_counts=True); return u[np.argmax(c)] if u.size else np.nan
def _tt_grid(d, step, isdt):
    """regular bin edges covering the times d (days since 1970)"""
    lo, hi = float(np.nanmin(d)), float(np.nanmax(d))
    if type(step) is MCalDur:
        m0, dd = int(step.mo.flat[0]), float(step.dd.flat[0])
        e = [_EPOCH + _pydt.timedelta(days=math.floor(lo))]
        if m0:
            e = [e[0].replace(day=1, month=(e[0].month - 1) // m0 * m0 + 1 if 12 % m0 == 0 else e[0].month)]
            while (e[-1] - _EPOCH).total_seconds() / 86400 <= hi:
                y, q = divmod(e[-1].month - 1 + m0, 12); e.append(e[-1].replace(year=e[-1].year + y, month=q + 1))
        else:
            while (e[-1] - _EPOCH).total_seconds() / 86400 <= hi: e.append(e[-1] + _pydt.timedelta(days=dd))
        return np.array([(q - _EPOCH).total_seconds() / 86400 for q in e])
    st = step.d.flat[0]; a = math.floor(lo / st + 1e-9) * st
    return a + st * np.arange(int(math.floor((hi - a) / st + 1e-9)) + 2)
_TT_STEP = {'yearly': (12, 0), 'quarterly': (3, 0), 'monthly': (1, 0), 'weekly': (0, 7), 'daily': (0, 1), 'hourly': 1 / 24, 'minutely': 1 / 1440, 'secondly': 1 / 86400}
def _tt_resample(T, new, method, edges):
    d = T.cols[0].d.ravel(); cols = [type(T.cols[0])(new.reshape(-1, 1), T.cols[0].fmt)]
    m = method.lower() if type(method) is str else method
    for c in T.cols[1:]:
        if type(c) is not np.ndarray: raise MError('retime: only numeric variables are supported in this simulator.')
        out = np.full((new.size, c.shape[1]), np.nan)
        for j in range(c.shape[1]):
            v = c[:, j].astype(float)
            if type(m) is not str or m in _TT_AGG:
                k = np.searchsorted(edges, d, side='right') - 1
                for i in range(new.size):
                    q = v[k == i]
                    if q.size: out[i, j] = _f(m(_r(q.reshape(-1, 1)))) if type(m) is not str else _TT_AGG[m](q)
                    elif m in ('sum', 'count'): out[i, j] = 0
            elif m in ('previous', 'next', 'nearest', 'linear', 'spline', 'pchip'):
                o = np.argsort(d, kind='stable'); D, W = d[o], v[o]
                if m == 'linear': out[:, j] = np.where((new >= D[0]) & (new <= D[-1]), np.interp(new, D, W), np.nan) if D.size < 2 else _scipy_interp(D, W, new)
                elif m in ('spline', 'pchip'):
                    from scipy.interpolate import CubicSpline, PchipInterpolator
                    out[:, j] = (CubicSpline(D, W, bc_type='not-a-knot') if m == 'spline' else PchipInterpolator(D, W))(new)
                else:
                    a = np.searchsorted(D, new, side='right') - 1; b = np.searchsorted(D, new, side='left')
                    if m == 'previous': ix = a
                    elif m == 'next': ix = np.where(b < D.size, b, -1)
                    else: ix = np.array([int(np.argmin(np.abs(D - t))) for t in new])
                    out[:, j] = np.where(ix >= 0, W[np.maximum(ix, 0)], np.nan)
            else:
                mp = {t: q for t, q in zip(d, v)}
                out[:, j] = [mp.get(t, 0.0 if m == 'fillwithconstant' else np.nan) for t in new]
        cols.append(out)
    return _tt(MTable(cols, list(T.names)), T.rt)
def _scipy_interp(D, W, new):
    k = np.clip(np.searchsorted(D, new, side='right') - 1, 0, D.size - 2)
    return W[k] + (new - D[k]) * (W[k + 1] - W[k]) / (D[k + 1] - D[k])
def _tt_step(step):
    if type(step) is str:
        s = _TT_STEP.get(step.lower())
        if s is None: raise MError("retime: unknown time step '%s'." % step)
        return MCalDur(np.array([[float(s[0])]]), np.array([[float(s[1])]])) if type(s) is tuple else MDuration(np.array([[s]]))
    return step
@bi('retime')
def _b_retime(T, step, *a, nargout=1):
    a = list(a)
    if type(T) is not MTable or T.rt is None: raise MError('Input must be a timetable.')
    step = _s(step) if type(step) is MStr else step; m = (a.pop(0) if a else 'fillwithmissing'); m = _s(m) if type(m) is MStr else m
    if type(step) is str and step.lower() == 'regular':
        o = _nv(a); step = o.get('timestep')
    if type(step) is MDatetime or (type(step) is MDuration and step.d.size > 1):
        new = step.d.ravel(order='F').astype(float); return _tt_resample(T, new, m, np.append(new, np.inf))
    e = _tt_grid(T.cols[0].d.ravel(), _tt_step(step), type(T.cols[0]) is MDatetime)
    agg = type(m) is not str or m.lower() in _TT_AGG
    new = e[:-1] if agg or e[-1] > T.cols[0].d.max() else e
    return _tt_resample(T, new, m, e)
@bi('synchronize')
def _b_synchronize(A, B, *a, nargout=1):
    a = [_s(x) if type(x) is MStr else x for x in a]
    da, db = A.cols[0].d.ravel(), B.cols[0].d.ravel(); basis = a[0] if a else 'union'; m = a[1] if len(a) > 1 else 'fillwithmissing'
    if basis in ('union', 'commonrange'): new = np.union1d(da, db)
    elif basis == 'intersection': new = np.intersect1d(da, db)
    elif basis in ('first', 'last'): new = da if basis == 'first' else db
    else:
        e = _tt_grid(np.r_[da, db], _tt_step(basis), True); new = e[:-1]
    e = np.append(new, np.inf); P, Q = _tt_resample(A, new, m, e), _tt_resample(B, new, m, e)
    names = list(P.names)
    for n in Q.names[1:]: names.append(n if n not in names else n + '_2')
    return _tt(MTable(P.cols + Q.cols[1:], names), A.rt)
_lag0 = _BI.get('lag')
@bi('lag')
def _b_lag_tt(x, k=1.0, *a, nargout=1):
    if type(x) is MTable:
        k = int(_f(k)) if type(k) is float else 1; n = x.height(); cols = [x.cols[0]]
        for c in x.cols[1:]:
            z = np.full(c.shape, np.nan)
            if abs(k) < n: z[max(k, 0):n + min(k, 0)] = c[max(-k, 0):n - max(k, 0)]
            cols.append(z)
        return _tt(MTable(cols, list(x.names)), x.rt)
    if _lag0 is None: raise _unrec('lag')
    return _lag0(x, k, *a, nargout=nargout)

for _nm in ('sortrows', 'rmmissing', 'head', 'tail', 'addvars', 'removevars', 'renamevars', 'fillmissing', 'movevars'):
    def _mk_tt(f0):
        def f(T, *a, nargout=1):
            r = f0(T, *a, nargout=nargout); q = r[0] if type(r) is tuple else r
            if type(T) is MTable and T.rt and type(q) is MTable and T.rt in q.names: q.rt = T.rt
            return r
        return f
    if _nm in _BI: _BI[_nm] = _mk_tt(_BI[_nm])

_tb_setcol_n0 = _tb_setcol
def _tb_setcol(T, name, rhs):
    r = _tb_setcol_n0(T, name, rhs)
    return r
_cp_n0 = _cp
def _cp(x):
    r = _cp_n0(x)
    if type(x) is MTable and type(r) is MTable: r.rt = x.rt
    return r
_setv_n1 = _setv
def _setv(cur, own, path, rhs):
    r = _setv_n1(cur, own, path, rhs)
    if type(cur) is MTable and cur.rt and type(r) is MTable: r.rt = cur.rt
    return r

# ---------------------------------------------------------------- stack, unstack, rowfun
@bi('stack')
def _b_stack(T, vars_, *a, nargout=1):
    o = _nv([_s(x) if type(x) is MStr else x for x in a])
    vi = _tb_var_index(T, _ccol(_cellstrs_any(vars_)) if type(vars_) in (MStr, str, MCell) else vars_); n = T.height(); k = len(vi)
    keep = [j for j in range(len(T.names)) if j not in vi]
    if 'constantvariables' in o: keep = _tb_var_index(T, o['constantvariables'])
    rep = np.repeat(np.arange(n), k); ind = MCat(np.tile(np.arange(k), n).reshape(-1, 1), [T.names[j] for j in vi])
    cs = [T.cols[j] for j in vi]
    if all(type(c) is np.ndarray for c in cs): v = np.hstack(cs).reshape(-1, 1)
    elif all(type(c) is MCell for c in cs): v = MCell(np.hstack([c.a for c in cs]).reshape(-1, 1))
    else: raise MError('Variables to stack must have the same type.')
    nm = _s(o.get('newdatavariablename', '_'.join(T.names[j] for j in vi))); im = _s(o.get('indexvariablename', nm + '_Indicator'))
    R = MTable([_tb_take(T.cols[j], rep) for j in keep] + [ind, v], [T.names[j] for j in keep] + [im, nm])
    return _tt(R, T.rt) if T.rt and T.rt in R.names else R
@bi('unstack')
def _b_unstack(T, dv, iv, *a, nargout=1):
    o = _nv([_s(x) if type(x) is MStr else x for x in a])
    di, ii = _tb_var_index(T, _s(dv) if type(dv) is MStr else dv)[0], _tb_var_index(T, _s(iv) if type(iv) is MStr else iv)[0]
    gi = _tb_var_index(T, o['groupingvariables']) if 'groupingvariables' in o else [j for j in range(len(T.names)) if j not in (di, ii)]
    c = T.cols[ii]; lab = [t for t in _cat_text(c if type(c) in (MCat, MCell) else _r(c[:, :1])).ravel()] if type(c) is not MCell else [str(v) for v in c.a[:, 0]]
    lv = c.cats if type(c) is MCat else (sorted(set(lab)) if type(c) is MCell else [_num2s(v) for v in np.unique(c)])
    ks = _tb_keyrows(MTable([_c_cellstr(T.cols[j]) if type(T.cols[j]) is MCat else (T.cols[j] if type(T.cols[j]) in (MCell, np.ndarray) else T.cols[j].d) for j in gi], [T.names[j] for j in gi]), [T.names[j] for j in gi]) if gi else [()] * T.height()
    uk = sorted(set(ks), key=lambda q: tuple((0, v) if type(v) is float else (1, v) for v in q)) if gi else [()]
    first = [ks.index(q) for q in uk]; f = o.get('aggregationfunction')
    x = T.cols[di]; out = np.full((len(uk), len(lv)), np.nan); pos = {q: i for i, q in enumerate(uk)}; cell = {}
    for r in range(T.height()): cell.setdefault((pos[ks[r]], lv.index(lab[r])), []).append(float(x[r, 0]))
    for (i, j), v in cell.items(): out[i, j] = _f(f(_r(np.array(v).reshape(-1, 1)))) if f is not None else float(np.sum(v))
    used = {T.names[j] for j in gi}
    nn = _cellstrs_any(o['newdatavariablenames']) if 'newdatavariablenames' in o else [_tb_valid_name(q, used) for q in lv]
    R = MTable([_tb_take(T.cols[j], np.array(first, dtype=int)) for j in gi] + [out[:, [j]] for j in range(len(lv))], [T.names[j] for j in gi] + nn)
    return _tt(R, T.rt) if T.rt and T.rt in R.names else R
@bi('rowfun')
def _b_rowfun(f, T, *a, nargout=1):
    o = _nv([_s(x) if type(x) is MStr else x for x in a]); vi = _tb_var_index(T, o['inputvariables']) if 'inputvariables' in o else list(range(1 if T.rt else 0, len(T.names)))
    no = int(_f(o.get('numoutputs', 1.0))); on = _cellstrs_any(o['outputvariablenames']) if 'outputvariablenames' in o else None
    if on: no = max(no, len(on))
    sep = _t(o.get('separateinputs', True)); gv = o.get('groupingvariables')
    gi, G = _tb_groups(T, gv) if gv is not None else ([], [((), np.array([i])) for i in range(T.height())])
    if gv is not None: vi = [j for j in vi if j not in gi]
    res = [[] for _ in range(no)]
    for _, ix in G:
        xs = [_tb_getcol(_tb_take(T.cols[j], ix)) for j in vi]
        xs = [x.a[0, 0] if type(x) is MCell and x.a.size == 1 else x for x in xs]
        r = f(*(xs if sep else [_hcat(xs)]), nargout=no); r = r if type(r) is tuple else (r,)
        for q, v in zip(res, r): q.append(v)
    fmt = _s(o.get('outputformat', 'table')).lower()
    if fmt == 'cell':
        c = np.empty((len(G), no), dtype=object)
        for j, q in enumerate(res):
            for i, v in enumerate(q): c[i, j] = v
        return MCell(c)
    cols = [_tb_ascol(_vcat(q)) if q else np.zeros((0, 1)) for q in res]
    if fmt == 'uniform': return _r(cols[0])
    g0 = [_tb_take(T.cols[j], np.array([ix[0] for _, ix in G], dtype=int)) for j in gi]
    if gv is not None: g0 += [np.array([[float(len(ix))] for _, ix in G])]
    return MTable(g0 + cols, [T.names[j] for j in gi] + (['GroupCount'] if gv is not None else []) + (on or ['Var%d' % (k + 1) for k in range(no)]))

# ---------------------------------------------------------------- display and class of the new types
def _cat_body(x):
    T = _cat_text(x); w = max([11 if v is None else len(v) for v in T.ravel()] + [1])
    return ''.join('     ' + '      '.join(('<undefined>' if v is None else v).ljust(w) for v in r) + ' \n' for r in T)
_dispstr_new0 = _dispstr
def _dispstr(name, x):
    t = type(x)
    if t is MCat:
        if x.c.size == 1: return '%s = \n\n  categorical\n\n%s\n' % (name, _cat_body(x))
        return '%s = \n\n  %s categorical array\n\n%s\n' % (name, _szstr(x.c.shape), _cat_body(x))
    if t is MDict:
        k = 'string' if x.d and next(iter(x.d))[0] == 's' else 'double'
        if not x.d: return '%s =\n\n  dictionary with unset key and value types.\n\n' % name
        q = lambda v: ('"%s"' % v.a.flat[0]) if type(v) is MStr else ('"%s"' % v if type(v) is str else _summ(v))
        ks = [q(a[1]) if a[0] == 's' else _num2s(a[1]) for a in x.d]; w = max(map(len, ks))
        return '%s =\n\n  dictionary (%s ⟼ %s) with %d entr%s:\n\n%s\n' % (name, k, x.vc, len(x.d), 'y' if len(x.d) == 1 else 'ies', ''.join('    %s ⟼ %s\n' % (a.ljust(w), q(v)) for a, v in zip(ks, x.d.values())))
    if t is MNew: return '%s = \n\n%s' % (name, _mnew_body(x))
    if t is MTable and x.rt: return '%s =\n\n  %d×%d timetable\n\n%s\n' % (name, x.height(), len(x.names) - 1, _tb_disp_body(x))
    return _dispstr_new0(name, x)
_body_new0 = _body
def _body(x):
    if type(x) is MCat: return _cat_body(x)
    if type(x) is MNew: return _mnew_body(x)
    if type(x) is MDict: return _dispstr('', x).split('\n\n', 1)[1]
    return _body_new0(x)
_shape_new0 = _shape
def _shape(x):
    t = type(x)
    if t is MCat: return x.c.shape
    if t is MDict or t is MNew: return (1, 1)
    if t is MTable and x.rt: return (x.height(), len(x.names) - 1)
    return _shape_new0(x)
_class_new0 = _class
def _class(x):
    t = type(x)
    if t is MCat: return 'categorical'
    if t is MDict: return 'dictionary'
    if t is MNew: return x.cls
    if t is MTable and x.rt: return 'timetable'
    return _class_new0(x)
_summ_new0 = _summ
def _summ(v, inner=False):
    t = type(v)
    if t in (MCat, MDict, MNew): return ('%s %s' if inner else '[%s %s]') % (_szstr(_shape(v)), _class(v))
    if t is MTable and v.rt: return ('%s timetable' if inner else '[%s timetable]') % _szstr(_shape(v))
    return _summ_new0(v, inner)
_numel_new0 = _numel
def _numel(x):
    if type(x) is MCat: return x.c.size
    if type(x) in (MDict, MNew): return 1
    return _numel_new0(x)

# ---------------------------------------------------------------- language helpers
class _Cleanup(object):
    """onCleanup: runs the function when the last reference disappears"""
    __slots__ = ('fn', '__weakref__')
    def __init__(self, fn): self.fn = fn
    def __del__(self):
        f, self.fn = self.fn, None
        if f is not None:
            try: f(nargout=0)
            except Exception as e:
                try: _EMIT[0]('warn', 'Warning: The following error was caught while executing \'onCleanup\' class destructor:\n%s\n' % e)
                except Exception: pass
@bi('onCleanup')
def _b_oncleanup(f, nargout=1): return MNew('onCleanup', {'task': f}, handle=True, x=_Cleanup(f))
@bi('evalc')
def _b_evalc(code, *a, nargout=1):
    buf = []; e0 = _EMIT[0]
    _EMIT[0] = lambda st, tx: buf.append(tx) if st in ('out', 'warn') else e0(st, tx)
    try: _call('eval', [code] + list(a), 0)
    finally: _EMIT[0] = e0
    return ''.join(buf)
def _hkey(v):
    t = type(v)
    if t in (float, str, bool): return (t.__name__, v)
    if t is np.ndarray and v.dtype != object: return ('a', v.shape, v.dtype.str, v.tobytes())
    if t is MCell: return ('c', v.a.shape, tuple(_hkey(q) for q in v.a.ravel()))
    if t is MStr: return ('s', v.a.shape, tuple(v.a.ravel()))
    return ('id', id(v))
@bi('memoize')
def _b_memoize(f, nargout=1):
    st = {'c': {}, 'h': 0, 'm': 0}
    def call(self, *a, nargout=1):
        k = (nargout, tuple(_hkey(v) for v in a))
        if self.f['Enabled'] is not False and k in st['c']: st['h'] += 1; return st['c'][k]
        st['m'] += 1; r = f(*a, nargout=nargout); st['c'][k] = r
        while len(st['c']) > _f(self.f['CacheSize']): st['c'].pop(next(iter(st['c'])))
        return r
    def clear(self, *a, nargout=0): st['c'].clear(); st['h'] = st['m'] = 0
    return MNew('matlab.lang.MemoizedFunction', {'Function': f, 'Enabled': True, 'CacheSize': 10.0},
                {'subsref': call, 'clearCache': clear, 'stats': lambda self, nargout=1: MStruct({'Cache': MStruct({'TotalHits': float(st['h']), 'TotalMisses': float(st['m'])}), 'MostHitCachedInput': _E()})}, handle=True)

@bi('pagemtimes')
def _b_pagemtimes(*a, nargout=1):
    a = list(a); tx = ty = 'none'
    if len(a) == 4: X, tx, Y, ty = a
    else: X, Y = a[:2]
    def pg(x, t):
        x = _na(x); x = x.reshape(x.shape + (1,) * (3 - x.ndim)); x = np.moveaxis(x, (0, 1), (-2, -1)); t = _s(t)
        return np.swapaxes(x, -1, -2) if t == 'transpose' else (np.conj(np.swapaxes(x, -1, -2)) if t == 'ctranspose' else x)
    R = np.moveaxis(np.matmul(pg(X, tx), pg(Y, ty)), (-2, -1), (0, 1))
    while R.ndim > 2 and R.shape[-1] == 1: R = R[..., 0]
    return _r(np.asfortranarray(R))
def _pgop(f):
    def g(X, *a, nargout=1):
        x = _na(X); x = np.moveaxis(x.reshape(x.shape + (1,) * (3 - x.ndim)), (0, 1), (-2, -1)); R = np.moveaxis(f(x), (-2, -1), (0, 1))
        while R.ndim > 2 and R.shape[-1] == 1: R = R[..., 0]
        return _r(R)
    return g
_BI['pageinv'] = _pgop(np.linalg.inv)
_BI['pagetranspose'] = _pgop(lambda x: np.swapaxes(x, -1, -2))
_BI['pagectranspose'] = _pgop(lambda x: np.conj(np.swapaxes(x, -1, -2)))
@bi('tensorprod')
def _b_tensorprod(A, B, *a, nargout=1):
    a = list(a); A, B = _na(A), _na(B)
    if a and type(a[0]) is str and a[0].lower() == 'all': return _r(np.sum(A * B))
    if not a:
        A2 = A.reshape(-1) if 1 in A.shape and A.ndim == 2 else A; B2 = B.reshape(-1) if 1 in B.shape and B.ndim == 2 else B
        R = np.tensordot(A, B, axes=0)
        _ = (A2, B2)
    else:
        da = [int(v) - 1 for v in _flat(a[0])]; db = [int(v) - 1 for v in _flat(a[1])] if len(a) > 1 and type(a[1]) is not str else da
        R = np.tensordot(A, B, axes=(da, db))
    while R.ndim > 2 and R.shape[-1] == 1: R = R[..., 0]
    if R.ndim < 2: R = R.reshape(-1, 1)
    return _r(R)

# ---------------------------------------------------------------- parallel computing: same results, run one after another
def _pool():
    return MNew('parallel.ThreadPool', {'NumWorkers': 1.0, 'Busy': False, 'Connected': True}, {'delete': lambda s, nargout=0: None}, handle=True)
@bi('parpool', 'gcp')
def _b_parpool(*a, nargout=0):
    if not nargout: _EMIT[0]('out', 'Parallel functions run serially in EconLab (1 worker).\n')
    return _pool() if nargout else None
@bi('parfeval', 'parfevalOnAll', 'batch')
def _b_parfeval(*a, nargout=1):
    a = list(a)
    if type(a[0]) is MNew: a.pop(0)
    f, n, x = a[0], int(_f(a[1])), a[2:]; F = {'State': 'finished', 'Error': _E(), 'ID': 1.0}
    try: r = (f if type(f) is MFunc else _fh(_s(f)))(*x, nargout=n)
    except MError as e: r = None; F.update(State='failed', Error=e.args[0] if e.args else 'error'); err = e
    r = r if type(r) is tuple else ((r,) if n else ())
    def fetch(s, *k, nargout=1):
        if s.f['State'] == 'failed': raise err
        return tuple(r[:nargout]) if nargout > 1 else (r[0] if r else None)
    return MNew('parallel.FevalFuture', F, {'fetchOutputs': fetch, 'wait': lambda s, *k, nargout=1: True, 'cancel': lambda s, nargout=0: None}, handle=True)
@bi('fetchNext')
def _b_fetchnext(F, *a, nargout=1):
    r = F.m['fetchOutputs'](F, nargout=max(1, nargout - 1)); r = r if type(r) is tuple else (r,)
    return (1.0,) + r if nargout > 1 else 1.0
@bi('gpuArray', 'gather', 'distributed', 'codistributed')
def _b_ident(x, *a, nargout=1): return x
@bi('gpuDeviceCount', 'canUseGPU')
def _b_nogpu(*a, nargout=1): return 0.0
@bi('spmdIndex', 'labindex', 'spmdSize', 'numlabs')
def _b_lab(nargout=1): return 1.0
_init_ns()
_for_new0 = _for
def _for(v):
    if type(v) is MCat: return [MCat(v.c[:, j:j + 1], v.cats, v.ord) for j in range(v.c.shape[1])]
    if type(v) in (MNew, MDict): return [v]
    return _for_new0(v)
def _cat_args(f0):
    def f(*a, nargout=1): return f0(*[_BI['cellstr'](v) if type(v) is MCat else v for v in a], nargout=nargout)
    return f
for _nm in ('grpstats', 'findgroups', 'boxplot', 'boxchart', 'gscatter', 'anova1', 'anovan', 'kruskalwallis', 'crosstab', 'tabulate', 'strcmp', 'strcmpi', 'dummyvar', 'grp2idx', 'splitapply', 'groupcounts', 'silhouette'):
    if _nm in _BI: _BI[_nm] = _cat_args(_BI[_nm])
_tb_model_n0 = _tb_model_from_table
def _tb_model_from_table(T, a, kind):
    if any(type(c) in (MCat, MStr) for c in T.cols): T = MTable([_BI['cellstr'](c) if type(c) in (MCat, MStr) else c for c in T.cols], T.names, T.rownames)
    return _tb_model_n0(T, a, kind)
_init_ns()
