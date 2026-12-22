# -*- coding: utf-8 -*-
# Graphics state for the EconLab simulator. Concatenated after mlrt_lib.py.
# Figures are kept as plain dicts and sent to the browser (Plotly renderer) as JSON.

_FIGS = {}
_FIGORDER = []
_CURFIG = [None]
_DIRTY = set()
_CLOSED = set()
_HANDLES = {}
_HID = [100.0]

_COLORORDER = ['#0072BD', '#D95319', '#EDB120', '#7E2F8E', '#77AC30', '#4DBEEE', '#A2142F']
_CNAMES = {'r': '#FF0000', 'g': '#00FF00', 'b': '#0000FF', 'c': '#00FFFF', 'm': '#FF00FF', 'y': '#FFFF00', 'k': '#000000', 'w': '#FFFFFF',
           'red': '#FF0000', 'green': '#00FF00', 'blue': '#0000FF', 'cyan': '#00FFFF', 'magenta': '#FF00FF', 'yellow': '#FFFF00',
           'black': '#000000', 'white': '#FFFFFF', 'none': 'rgba(0,0,0,0)'}
_MARKERS = {'o': 'circle', '+': 'cross-thin-open', '*': 'asterisk-open', '.': 'circle', 'x': 'x-thin-open', 's': 'square',
            'd': 'diamond', '^': 'triangle-up', 'v': 'triangle-down', '<': 'triangle-left', '>': 'triangle-right',
            'p': 'star', 'h': 'hexagram', 'square': 'square', 'diamond': 'diamond', 'pentagram': 'star', 'hexagram': 'hexagram'}
_DASH = {'-': 'solid', '--': 'dash', ':': 'dot', '-.': 'dashdot', 'none': None}

def _newhandle(obj):
    _HID[0] += 1
    _HANDLES[_HID[0]] = obj
    return _HID[0]

def _newfig(num=None):
    if num is None:
        num = 1
        while num in _FIGS:
            num += 1
    fig = {'id': int(num), 'name': '', 'axes': {}, 'axorder': [], 'cur': None, 'grid': None, 'sgtitle': '',
           'tiled': None, 'tilecount': 0, 'numbertitle': True}
    _FIGS[int(num)] = fig
    if int(num) not in _FIGORDER:
        _FIGORDER.append(int(num))
    _CLOSED.discard(int(num))
    _CURFIG[0] = int(num)
    _DIRTY.add(int(num))
    return fig

def _gcf():
    n = _CURFIG[0]
    if n is None or n not in _FIGS:
        return _newfig()
    return _FIGS[n]

def _newax(fig, key, pos):
    ax = {'key': key, 'pos': pos, 'traces': [], 'title': '', 'subtitle': '', 'xlabel': '', 'ylabel': '', 'zlabel': '',
          'legend': None, 'legendloc': 'northeast', 'grid': False, 'minorgrid': False, 'xlim': None, 'ylim': None, 'zlim': None,
          'xscale': 'linear', 'yscale': 'linear', 'equal': False, 'tight': False, 'hold': False, 'ci': 0, 'is3d': False,
          'view': None, 'shapes': [], 'texts': [], 'box': True, 'colorbar': False, 'colormap': 'parula', 'axisoff': False,
          'xticks': None, 'yticks': None, 'xticklabels': None, 'yticklabels': None, 'fontsize': None, 'clim': None, 'ydir': 'normal'}
    fig['axes'][key] = ax
    if key not in fig['axorder']:
        fig['axorder'].append(key)
    fig['cur'] = key
    ax['h'] = _newhandle(('ax', fig['id'], key))
    return ax

def _gca():
    fig = _gcf()
    if fig['cur'] is None or fig['cur'] not in fig['axes']:
        return _newax(fig, 'main', None)
    return fig['axes'][fig['cur']]

def _touch():
    _DIRTY.add(_gcf()['id'])

def _reset_ax(ax):
    keep = {'key': ax['key'], 'pos': ax['pos'], 'h': ax['h'], 'hold': ax['hold']}
    fig = _gcf()
    new = _newax(fig, ax['key'], ax['pos'])
    new['h'] = keep['h']
    _HANDLES[keep['h']] = ('ax', fig['id'], ax['key'])
    return new

def _prep_ax():
    """axes ready for a new high-level plot (respects hold)"""
    ax = _gca()
    if not ax['hold']:
        ax = _reset_ax(ax)
    _touch()
    return ax

def _color(c):
    if c is None:
        return None
    if type(c) is str:
        cl = c.lower()
        if cl in _CNAMES:
            return _CNAMES[cl]
        if cl.startswith('#'):
            return c
        return None
    v = _flat(c)
    if v.size == 3:
        if np.all(v <= 1):
            v = v * 255
        return '#%02X%02X%02X' % tuple(int(round(x)) for x in v)
    return None

def _is_linespec(s):
    if type(s) is not str or not s or len(s) > 6:
        return False
    if s.lower() in _PROPS:
        return False
    return re.fullmatch(r'(?:--|-\.|-|:|[rgbcmykw]|[o+*.xsd^v<>ph])+', s) is not None

def _parse_linespec(s):
    style = {}
    rest = s
    for d in ('--', '-.', '-', ':'):
        if d in rest:
            style['dash'] = _DASH[d]
            rest = rest.replace(d, '', 1)
            break
    for ch in rest:
        if ch in 'rgbcmykw':
            style['color'] = _CNAMES[ch]
        elif ch in _MARKERS:
            style['marker'] = ch
    if 'marker' in style and 'dash' not in style:
        style['dash'] = None
    return style

_PROPS = set(x.lower() for x in ['LineWidth', 'Color', 'DisplayName', 'MarkerSize', 'MarkerFaceColor', 'MarkerEdgeColor', 'LineStyle',
                                 'Marker', 'FaceColor', 'EdgeColor', 'FaceAlpha', 'BarWidth', 'Normalization', 'BinWidth', 'NumBins',
                                 'BinEdges', 'LevelList', 'ShowText', 'LabelSpacing', 'Interpreter', 'FontSize', 'FontWeight',
                                 'HorizontalAlignment', 'VerticalAlignment', 'LineJoin', 'AutoScale', 'AutoScaleFactor', 'MaxHeadSize',
                                 'Location', 'Orientation', 'Box', 'TextColor', 'NumColumns', 'MeshStyle', 'AlphaData', 'LabelHorizontalAlignment',
                                 'LabelVerticalAlignment', 'LabelOrientation', 'Alpha', 'Visible', 'Clipping', 'Tag', 'SizeData', 'CData',
                                 'MarkerIndices', 'Stacked', 'Horizontal', 'Parent', 'XData', 'YData', 'ZData', 'EdgeAlpha', 'DisplayStyle',
                                 'Title', 'Units', 'Position', 'Name', 'NumberTitle', 'Rotation', 'BaseValue', 'FontName', 'FontAngle'])

def _nv(args):
    d = {}
    for k in range(0, len(args) - 1, 2):
        if type(args[k]) is str:
            d[args[k].lower()] = args[k + 1]
    return d

def _apply_props(tr, props):
    if 'linewidth' in props: tr['width'] = _f(props['linewidth'])
    if 'color' in props:
        c = _color(props['color'])
        if c: tr['color'] = c
    if 'displayname' in props: tr['name'] = _s(props['displayname']); tr['showlegend'] = True
    if 'markersize' in props: tr['msize'] = _f(props['markersize'])
    if 'markerfacecolor' in props:
        mf = props['markerfacecolor']
        tr['mfill'] = _color(mf) if not (type(mf) is str and mf.lower() == 'auto') else tr.get('color')
    if 'markeredgecolor' in props: tr['medge'] = _color(props['markeredgecolor'])
    if 'linestyle' in props:
        ls = _s(props['linestyle']); tr['dash'] = _DASH.get(ls, 'solid')
    if 'marker' in props:
        m = _s(props['marker']); tr['marker'] = m if m in _MARKERS else None
    if 'facecolor' in props:
        fc = props['facecolor']
        if not (type(fc) is str and fc.lower() in ('flat', 'interp', 'texturemap')):
            tr['fill'] = _color(fc)
        elif type(fc) is str and fc.lower() == 'interp':
            tr['shading'] = 'interp'
    if 'edgecolor' in props:
        ec = props['edgecolor']
        tr['edge'] = _color(ec) if not (type(ec) is str and ec.lower() in ('flat', 'interp')) else None
        if type(ec) is str and ec.lower() == 'none': tr['edge'] = 'none'
    if 'facealpha' in props: tr['alpha'] = _f(props['facealpha'])
    if 'alpha' in props: tr['alpha'] = _f(props['alpha'])

def _jl(a):
    a = np.asarray(a)
    if a.dtype.kind == 'c':
        a = a.real
    a = a.astype(float)
    if a.ndim <= 1:
        return [v if math.isfinite(v) else None for v in a.tolist()]
    return [[v if math.isfinite(v) else None for v in row] for row in a.tolist()]

def _add_line(ax, x, y, style, props, z=None, extra=None):
    tr = {'t': 'line', 'x': _jl(x), 'y': _jl(y)}
    if z is not None:
        tr['z'] = _jl(z)
        tr['t'] = 'line3'
        ax['is3d'] = True
    color = style.get('color')
    if color is None:
        color = _COLORORDER[ax['ci'] % len(_COLORORDER)]
        ax['ci'] += 1
    tr['color'] = color
    tr['dash'] = style.get('dash', 'solid')
    tr['marker'] = style.get('marker')
    tr['width'] = 1.5
    tr['msize'] = 6
    if extra:
        tr.update(extra)
    _apply_props(tr, props)
    tr['name'] = tr.get('name') or ''
    tr['legendable'] = True
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return tr['h']

def _split_plot_args(args):
    """-> list of (x or None, y, spec), props dict"""
    groups = []
    a = list(args)
    i = 0
    props = {}
    n = len(a)
    while i < n:
        v = a[i]
        if type(v) is str:
            if v.lower() in _PROPS:
                props = _nv(a[i:])
                break
            i += 1
            continue
        if type(v) is MFunc:
            groups.append(('f', v, None)); i += 1; continue
        if i + 1 < n and type(a[i + 1]) is not str and type(a[i + 1]) is not MFunc:
            x, y = v, a[i + 1]; i += 2
        else:
            x, y = None, v; i += 1
        spec = None
        if i < n and _is_linespec(a[i]):
            spec = a[i]; i += 1
        groups.append((x, y, spec))
    return groups, props

def _xy_pairs(x, y):
    Y = _na(y)
    if Y.dtype.kind == 'c' and x is None:
        return [(Y.real.ravel(order='F'), Y.imag.ravel(order='F'))]
    if x is None:
        if Y.shape[0] == 1 or Y.shape[1] == 1:
            yy = Y.ravel(order='F')
            return [(np.arange(1, yy.size + 1, dtype=float), yy)]
        xs = np.arange(1, Y.shape[0] + 1, dtype=float)
        return [(xs, Y[:, j]) for j in range(Y.shape[1])]
    X = _na(x)
    Xv = X.shape[0] == 1 or X.shape[1] == 1
    Yv = Y.shape[0] == 1 or Y.shape[1] == 1
    if Xv and Yv:
        xx, yy = X.ravel(order='F'), Y.ravel(order='F')
        if xx.size != yy.size:
            if xx.size == 1: xx = np.full(yy.size, xx[0])
            elif yy.size == 1: yy = np.full(xx.size, yy[0])
            else: raise MError('Vectors must be the same length.')
        return [(xx, yy)]
    if Xv:
        xx = X.ravel(order='F')
        if Y.shape[0] == xx.size:
            return [(xx, Y[:, j]) for j in range(Y.shape[1])]
        if Y.shape[1] == xx.size:
            return [(xx, Y[i, :]) for i in range(Y.shape[0])]
        raise MError('Vectors must be the same length.')
    if Yv:
        yy = Y.ravel(order='F')
        if X.shape[0] == yy.size:
            return [(X[:, j], yy) for j in range(X.shape[1])]
        return [(X[i, :], yy) for i in range(X.shape[0])]
    if X.shape != Y.shape:
        raise MError('Vectors must be the same length.')
    return [(X[:, j], Y[:, j]) for j in range(X.shape[1])]

def _do_plot(args, scale=None, nargout=1):
    ax = _prep_ax()
    if scale:
        ax['xscale'], ax['yscale'] = scale
    groups, props = _split_plot_args(args)
    hs = []
    for (x, y, spec) in groups:
        if type(x) is str and x == 'f':
            hs.extend(_do_fplot_on(ax, y, None, '', props)); continue
        style = _parse_linespec(spec) if spec else {}
        for xx, yy in _xy_pairs(x, y):
            hs.append(_add_line(ax, xx, yy, style, props))
    if nargout >= 1 and nargout != 0:
        return _r(np.array(hs, dtype=float).reshape(-1, 1))
    return None

@bi('plot')
def _b_plot(*a, nargout=0): return _do_plot(a, None, nargout)
@bi('semilogy')
def _b_semilogy(*a, nargout=0): return _do_plot(a, ('linear', 'log'), nargout)
@bi('semilogx')
def _b_semilogx(*a, nargout=0): return _do_plot(a, ('log', 'linear'), nargout)
@bi('loglog')
def _b_loglog(*a, nargout=0): return _do_plot(a, ('log', 'log'), nargout)
@bi('line')
def _b_line(*a, nargout=0):
    ax = _gca(); _touch()
    nums = [v for v in a if type(v) is not str][:2]
    props = _nv([v for v in a][len(nums):])
    hs = []
    for xx, yy in _xy_pairs(nums[0], nums[1]):
        hs.append(_add_line(ax, xx, yy, {}, props))
    return hs[0] if nargout else None
@bi('plot3')
def _b_plot3(*a, nargout=0):
    ax = _prep_ax()
    nums = []
    i = 0
    hs = []
    a = list(a)
    while i < len(a):
        if type(a[i]) is str and a[i].lower() in _PROPS:
            break
        if i + 2 < len(a) + 0 and type(a[i]) is not str:
            x, y, z = _na(a[i]), _na(a[i + 1]), _na(a[i + 2]); i += 3
            spec = None
            if i < len(a) and _is_linespec(a[i]):
                spec = a[i]; i += 1
            st = _parse_linespec(spec) if spec else {}
            if x.shape[0] > 1 and x.shape[1] > 1:
                for j in range(x.shape[1]):
                    hs.append(_add_line(ax, x[:, j], y[:, j], st, {}, z[:, j]))
            else:
                nums.append((x.ravel(order='F'), y.ravel(order='F'), z.ravel(order='F'), st))
        else:
            i += 1
    props = _nv(a[i:])
    for (x, y, z, st) in nums:
        hs.append(_add_line(ax, x, y, st, props, z))
    ax['is3d'] = True
    if ax['view'] is None: ax['view'] = (-37.5, 30)
    return hs[0] if nargout and hs else None
@bi('scatter', 'scatter3')
def _b_scatter(*a, nargout=0):
    ax = _prep_ax()
    a = list(a)
    filled = 'filled' in [v.lower() for v in a if type(v) is str]
    a = [v for v in a if not (type(v) is str and v.lower() == 'filled')]
    k = 0
    nums = []
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    spec = None
    if k < len(a) and _is_linespec(a[k]):
        spec = a[k]; k += 1
    props = _nv(a[k:])
    is3 = len(nums) >= 3 and _numel(nums[2]) == _numel(nums[0]) and _numel(nums[0]) > 1 and len(nums) != 3 or (len(nums) >= 3 and _isscatter3())
    x = _flat(nums[0]); y = _flat(nums[1])
    z = None
    rest = nums[2:]
    if _SC3[0]:
        z = _flat(nums[2]); rest = nums[3:]
    sz = rest[0] if len(rest) >= 1 and not _empty(rest[0]) else None
    c = rest[1] if len(rest) >= 2 else None
    st = _parse_linespec(spec) if spec else {}
    color = st.get('color')
    if color is None and c is not None and type(c) is str:
        color = _color(c)
    cvals = None
    if c is not None and type(c) is not str:
        C = _na(c)
        if C.size == 3 and x.size != 3:
            color = _color(C)
        elif C.size == x.size:
            cvals = C.ravel(order='F')
    if color is None:
        color = _COLORORDER[ax['ci'] % len(_COLORORDER)]; ax['ci'] += 1
    msz = 6.0
    if sz is not None:
        S = _flat(sz)
        msz = (np.sqrt(S) * 0.9).tolist() if S.size > 1 else float(math.sqrt(S[0]) * 0.9)
    tr = {'t': 'scatter3' if z is not None else 'scatter', 'x': _jl(x), 'y': _jl(y), 'color': color, 'msize': msz,
          'marker': st.get('marker', 'o'), 'filled': filled, 'name': '', 'legendable': True}
    if z is not None:
        tr['z'] = _jl(z); ax['is3d'] = True
        if ax['view'] is None: ax['view'] = (-37.5, 30)
    if cvals is not None:
        tr['cvals'] = _jl(cvals)
    _apply_props(tr, props)
    if 'markerfacecolor' in props: tr['filled'] = True
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    _SC3[0] = False
    return tr['h'] if nargout else None
_SC3 = [False]
def _isscatter3():
    return _SC3[0]
_orig_scatter = _BI['scatter']
def _b_scatter3(*a, nargout=0):
    _SC3[0] = True
    return _orig_scatter(*a, nargout=nargout)
_BI['scatter3'] = _b_scatter3

def _surface_data(a):
    nums = [v for v in a if type(v) is not str]
    k = len(nums)
    props = _nv([v for v in a if True][k:]) if k < len(a) else {}
    if k == 1:
        Z = _na(nums[0]); X = np.arange(1, Z.shape[1] + 1.0); Y = np.arange(1, Z.shape[0] + 1.0)
        return X, Y, Z, props
    X, Y, Z = _na(nums[0]), _na(nums[1]), _na(nums[2])
    return X, Y, Z, props

@bi('surf', 'mesh', 'surfc', 'meshc', 'waterfall')
def _b_surf_dispatch(*a, nargout=0):
    return _surf_common(a, 'surf', nargout)
def _surf_common(a, kind, nargout):
    ax = _prep_ax()
    X, Y, Z, props = _surface_data(a)
    tr = {'t': 'surface', 'x': _jl(X), 'y': _jl(Y), 'z': _jl(Z), 'mesh': kind == 'mesh', 'name': '', 'legendable': False,
          'colormap': ax['colormap']}
    _apply_props(tr, props)
    if _SHADING[0]: tr['shading'] = _SHADING[0]
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    ax['is3d'] = True
    if ax['view'] is None: ax['view'] = (-37.5, 30)
    return tr['h'] if nargout else None
_BI['mesh'] = lambda *a, nargout=0: _surf_common(a, 'mesh', nargout)
_BI['meshc'] = _BI['mesh']
_SHADING = [None]
@bi('shading')
def _b_shading(mode='faceted', nargout=0):
    _SHADING[0] = _s(mode).lower()
    ax = _gca()
    for tr in ax['traces']:
        if tr['t'] == 'surface': tr['shading'] = _SHADING[0]
    _touch(); return None
@bi('contour', 'contourf', 'contour3')
def _b_contour(*a, nargout=0):
    return _contour_common(a, False, nargout)
def _contour_common(a, fill, nargout):
    ax = _prep_ax()
    a = list(a)
    nums = []
    k = 0
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    spec = a[k] if k < len(a) and _is_linespec(a[k]) else None
    if spec: k += 1
    props = _nv(a[k:])
    levels = None
    if len(nums) in (2, 4):
        levels = nums[-1]; nums = nums[:-1]
    if len(nums) == 1:
        Z = _na(nums[0]); X = np.arange(1, Z.shape[1] + 1.0); Y = np.arange(1, Z.shape[0] + 1.0)
    else:
        X, Y, Z = _na(nums[0]), _na(nums[1]), _na(nums[2])
    xv = X[0, :] if X.ndim == 2 and X.shape[0] > 1 and X.shape[1] > 1 else np.ravel(X)
    yv = Y[:, 0] if Y.ndim == 2 and Y.shape[0] > 1 and Y.shape[1] > 1 else np.ravel(Y)
    tr = {'t': 'contour', 'x': _jl(xv), 'y': _jl(yv), 'z': _jl(Z), 'fill': fill, 'name': '', 'legendable': False,
          'colormap': ax['colormap'], 'showtext': type(props.get('showtext')) is str and props['showtext'].lower() == 'on'}
    if levels is not None:
        L = _flat(levels)
        if L.size == 1 and not (type(levels) is np.ndarray):
            tr['ncontours'] = int(L[0])
        else:
            if L.size == 1: L = np.array([L[0], L[0]])
            tr['levels'] = _jl(L)
    if 'levellist' in props:
        tr['levels'] = _jl(_flat(props['levellist']))
    if spec:
        st = _parse_linespec(spec)
        if 'color' in st: tr['linecolor'] = st['color']
    if 'linecolor' in props or 'color' in props:
        tr['linecolor'] = _color(props.get('linecolor', props.get('color')))
    if 'linewidth' in props: tr['width'] = _f(props['linewidth'])
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return tr['h'] if nargout else None
_BI['contourf'] = lambda *a, nargout=0: _contour_common(a, True, nargout)
@bi('fcontour', 'fimplicit')
def _b_fimplicit(f, rng=None, *a, nargout=0):
    R = _flat(rng) if rng is not None and type(rng) is not str else np.array([-5, 5, -5, 5.0])
    if R.size == 2: R = np.array([R[0], R[1], R[0], R[1]])
    xs = np.linspace(R[0], R[1], 151); ys = np.linspace(R[2], R[3], 151)
    Xg, Yg = np.meshgrid(xs, ys)
    Z = _na(_callf(f, Xg, Yg))
    ax = _prep_ax()
    tr = {'t': 'contour', 'x': _jl(xs), 'y': _jl(ys), 'z': _jl(Z), 'fill': False, 'levels': [0.0, 0.0], 'name': '', 'legendable': True,
          'linecolor': _COLORORDER[ax['ci'] % 7], 'colormap': 'parula'}
    ax['ci'] += 1
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return None
@bi('quiver', 'quiver3')
def _b_quiver(*a, nargout=0):
    ax = _prep_ax()
    a = list(a)
    nums = []
    k = 0
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    spec = a[k] if k < len(a) and _is_linespec(a[k]) else None
    if spec: k += 1
    props = _nv(a[k:])
    scale = 1.0
    if len(nums) in (3, 5):
        scale = _f(nums[-1]); nums = nums[:-1]
    if len(nums) == 2:
        U, Vv = _na(nums[0]), _na(nums[1])
        X, Y = np.meshgrid(np.arange(1, U.shape[1] + 1.0), np.arange(1, U.shape[0] + 1.0))
    else:
        X, Y, U, Vv = [_na(v) for v in nums[:4]]
        if X.shape != U.shape:
            X, Y = np.meshgrid(_flat(X), _flat(Y))
    x, y, u, v = X.ravel(), Y.ravel(), U.ravel(), Vv.ravel()
    if 'autoscale' in props and type(props['autoscale']) is str and props['autoscale'].lower() == 'off':
        s = scale
    else:
        n = max(int(math.sqrt(x.size)), 1)
        dx = (np.nanmax(x) - np.nanmin(x)) / max(n - 1, 1) if x.size > 1 else 1.0
        dy = (np.nanmax(y) - np.nanmin(y)) / max(n - 1, 1) if y.size > 1 else 1.0
        L = np.nanmax(np.hypot(u / max(dx, 1e-300), v / max(dy, 1e-300))) if u.size else 1.0
        s = (0.9 * scale / L) if L > 0 and np.isfinite(L) else 1.0
    st = _parse_linespec(spec) if spec else {}
    color = st.get('color') or _color(props.get('color')) or _COLORORDER[ax['ci'] % 7]
    ax['ci'] += 1
    tr = {'t': 'quiver', 'x': _jl(x), 'y': _jl(y), 'u': _jl(u * s), 'v': _jl(v * s), 'color': color, 'width': _f(props.get('linewidth', 1.0)),
          'name': '', 'legendable': True}
    _apply_props(tr, {kk: vv for kk, vv in props.items() if kk in ('displayname',)})
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    return tr['h'] if nargout else None
@bi('bar', 'barh')
def _b_bar(*a, nargout=0):
    return _bar_common(a, False, nargout)
def _bar_common(a, horiz, nargout):
    ax = _prep_ax()
    a = list(a)
    nums = []
    k = 0
    while k < len(a) and type(a[k]) is not str:
        nums.append(a[k]); k += 1
    strs = [v for v in a[k:]]
    stacked = any(type(v) is str and v.lower() == 'stacked' for v in strs)
    color = None
    if strs and type(strs[0]) is str and strs[0].lower() in _CNAMES:
        color = _color(strs[0]); strs = strs[1:]
    props = _nv([v for v in strs if not (type(v) is str and v.lower() in ('stacked', 'grouped'))])
    width = 0.8
    if len(nums) >= 2 and _numel(nums[-1]) == 1 and len(nums) == 3:
        width = _f(nums[2]); nums = nums[:2]
    if len(nums) == 1:
        Y = _na(nums[0])
        if Y.shape[0] == 1 or Y.shape[1] == 1:
            Y = Y.reshape(-1, 1); x = np.arange(1, Y.shape[0] + 1.0)
        else:
            x = np.arange(1, Y.shape[0] + 1.0)
    else:
        x = _flat(nums[0]); Y = _na(nums[1])
        if Y.shape[0] == 1 or Y.shape[1] == 1: Y = Y.reshape(-1, 1)
        elif Y.shape[0] != x.size: Y = Y.T
    hs = []
    for j in range(Y.shape[1]):
        c = color or _color(props.get('facecolor')) or _COLORORDER[ax['ci'] % 7]
        ax['ci'] += 1
        tr = {'t': 'bar', 'x': _jl(x), 'y': _jl(Y[:, j]), 'color': c, 'horiz': horiz, 'width': width, 'stacked': stacked,
              'name': '', 'legendable': True, 'group': Y.shape[1] > 1 and not stacked}
        if 'edgecolor' in props: tr['edge'] = _color(props['edgecolor'])
        if 'displayname' in props: tr['name'] = _s(props['displayname'])
        tr['h'] = _newhandle(('tr', tr))
        ax['traces'].append(tr); hs.append(tr['h'])
    return hs[0] if nargout else None
_BI['barh'] = lambda *a, nargout=0: _bar_common(a, True, nargout)
@bi('histogram', 'hist')
def _b_histogram(x, *a, nargout=0):
    ax = _prep_ax()
    X = _flat(x); X = X[np.isfinite(X)]
    a = list(a)
    bins = None
    if a and type(a[0]) is not str:
        bins = a[0]; a = a[1:]
    props = _nv(a)
    if 'binedges' in props: edges = _flat(props['binedges'])
    elif 'numbins' in props: edges = np.histogram_bin_edges(X, bins=_i(props['numbins']))
    elif 'binwidth' in props:
        w = _f(props['binwidth']); lo = math.floor(X.min() / w) * w; edges = np.arange(lo, X.max() + w, w)
    elif bins is None: edges = _auto_edges(X)
    elif _numel(bins) == 1: edges = np.histogram_bin_edges(X, bins=_i(bins))
    else: edges = _flat(bins)
    N, e = np.histogram(X, bins=edges)
    N = N.astype(float)
    norm = _s(props.get('normalization', 'count')).lower() if 'normalization' in props else 'count'
    if norm == 'probability': N = N / max(X.size, 1)
    elif norm == 'pdf': N = N / max(X.size, 1) / np.diff(e)
    elif norm == 'cdf': N = np.cumsum(N) / max(X.size, 1)
    elif norm == 'countdensity': N = N / np.diff(e)
    color = _color(props.get('facecolor')) or _COLORORDER[ax['ci'] % 7]
    ax['ci'] += 1
    tr = {'t': 'hist', 'edges': _jl(e), 'y': _jl(N), 'color': color, 'alpha': _f(props.get('facealpha', 0.6)), 'name': '', 'legendable': True}
    if 'displayname' in props: tr['name'] = _s(props['displayname'])
    if 'edgecolor' in props: tr['edge'] = _color(props['edgecolor'])
    if _s(props.get('displaystyle', 'bar')) == 'stairs': tr['stairs'] = True
    tr['h'] = _newhandle(('tr', tr))
    ax['traces'].append(tr)
    if nargout:
        return MStruct({'Values': _r(N.reshape(1, -1)), 'BinEdges': _r(e.reshape(1, -1)), 'NumBins': float(N.size)})
    return None
@bi('area')
def _b_area(*a, nargout=0):
    ax = _prep_ax()
    nums = [v for v in a if type(v) is not str]
    props = _nv([v for v in a if True][len(nums):])
    x, y = (None, nums[0]) if len(nums) == 1 else (nums[0], nums[1])
    for xx, yy in _xy_pairs(x, y):
        c = _color(props.get('facecolor')) or _COLORORDER[ax['ci'] % 7]; ax['ci'] += 1
        tr = {'t': 'area', 'x': _jl(xx), 'y': _jl(yy), 'color': c, 'alpha': _f(props.get('facealpha', 1.0)), 'name': '', 'legendable': True}
        if 'displayname' in props: tr['name'] = _s(props['displayname'])
        tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return None
@bi('fill', 'patch')
def _b_fill(*a, nargout=0):
    ax = _gca() if _BI.get('__patch_hold__') else _prep_ax()
    nums = [v for v in a if type(v) is not str and type(v) is not np.ndarray or (type(v) is np.ndarray and v.size != 3)]
    a = list(a)
    x, y = _flat(a[0]), _flat(a[1])
    c = a[2] if len(a) > 2 else 'b'
    props = _nv(a[3:])
    color = _color(c) if (type(c) is str or _numel(c) == 3) else _COLORORDER[ax['ci'] % 7]
    tr = {'t': 'fill', 'x': _jl(np.r_[x, x[:1]]), 'y': _jl(np.r_[y, y[:1]]), 'color': color, 'alpha': _f(props.get('facealpha', 1.0)),
          'edge': _color(props.get('edgecolor', 'k')) if not (type(props.get('edgecolor')) is str and props.get('edgecolor').lower() == 'none') else 'none',
          'name': '', 'legendable': True}
    if 'displayname' in props: tr['name'] = _s(props['displayname'])
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return tr['h'] if nargout else None
@bi('stairs')
def _b_stairs(*a, nargout=0):
    ax = _prep_ax()
    groups, props = _split_plot_args(a)
    for (x, y, spec) in groups:
        st = _parse_linespec(spec) if spec else {}
        for xx, yy in _xy_pairs(x, y):
            _add_line(ax, xx, yy, st, props, extra={'shape': 'hv'})
    return None
@bi('stem')
def _b_stem(*a, nargout=0):
    ax = _prep_ax()
    groups, props = _split_plot_args(a)
    for (x, y, spec) in groups:
        st = _parse_linespec(spec) if spec else {}
        for xx, yy in _xy_pairs(x, y):
            c = st.get('color') or _COLORORDER[ax['ci'] % 7]; ax['ci'] += 1
            tr = {'t': 'stem', 'x': _jl(xx), 'y': _jl(yy), 'color': c, 'name': '', 'legendable': True, 'filled': 'filled' in [v for v in a if type(v) is str]}
            _apply_props(tr, props)
            tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return None
@bi('errorbar')
def _b_errorbar(*a, nargout=0):
    ax = _prep_ax()
    nums = [v for v in a if type(v) is not str]
    strs = [v for v in a if type(v) is str]
    spec = strs[0] if strs and _is_linespec(strs[0]) else None
    if len(nums) == 2:
        y, e = _flat(nums[0]), _flat(nums[1]); x = np.arange(1, y.size + 1.0); lo = hi = e
    elif len(nums) == 3:
        x, y, e = _flat(nums[0]), _flat(nums[1]), _flat(nums[2]); lo = hi = e
    else:
        x, y, lo, hi = _flat(nums[0]), _flat(nums[1]), _flat(nums[2]), _flat(nums[3])
    st = _parse_linespec(spec) if spec else {}
    h = _add_line(ax, x, y, st, {}, extra={'errlo': _jl(lo), 'errhi': _jl(hi)})
    return h if nargout else None
@bi('fplot')
def _b_fplot(f, rng=None, *a, nargout=0):
    ax = _prep_ax()
    spec = None
    rest = list(a)
    if type(rng) is str:
        spec = rng; rng = None
    elif rest and _is_linespec(rest[0]):
        spec = rest[0]; rest = rest[1:]
    _do_fplot_on(ax, f, rng, spec, _nv(rest))
    return None
def _do_fplot_on(ax, f, rng, spec, props):
    R = _flat(rng) if rng is not None else np.array([-5.0, 5.0])
    x = np.linspace(R[0], R[1], 401)
    try:
        y = _flat(_callf(f, _r(x.reshape(1, -1))))
        if y.size != x.size: raise MError('')
    except MError:
        y = np.array([_f(_callf(f, float(v))) for v in x])
    st = _parse_linespec(spec) if spec else {}
    return [_add_line(ax, x, y, st, props or {})]
@bi('ezplot')
def _b_ezplot(f, rng=None, nargout=0): return _b_fplot(f, rng)
@bi('imagesc', 'image', 'pcolor', 'heatmap')
def _b_imagesc(*a, nargout=0):
    ax = _prep_ax()
    nums = [v for v in a if type(v) is not str]
    if len(nums) == 1:
        C = _na(nums[0]); x = np.arange(1, C.shape[1] + 1.0); y = np.arange(1, C.shape[0] + 1.0)
    else:
        x, y, C = _flat(nums[0]), _flat(nums[1]), _na(nums[2])
        if x.size == 2 and C.shape[1] > 2: x = np.linspace(x[0], x[1], C.shape[1])
        if y.size == 2 and C.shape[0] > 2: y = np.linspace(y[0], y[1], C.shape[0])
        if C.ndim == 2 and _na(nums[0]).ndim == 2 and _na(nums[0]).shape == C.shape:
            x = _na(nums[0])[0, :]; y = _na(nums[1])[:, 0]
    tr = {'t': 'heatmap', 'x': _jl(x), 'y': _jl(y), 'z': _jl(C), 'colormap': ax['colormap'], 'name': '', 'legendable': False}
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    ax['ydir'] = 'reverse' if len(nums) == 1 or True else 'normal'
    return None
_BI['pcolor'] = lambda *a, nargout=0: (_b_imagesc(*a), _gca().__setitem__('ydir', 'normal'))[0]
@bi('pie')
def _b_pie(x, labels=None, *a, nargout=0):
    ax = _prep_ax()
    X = _flat(x)
    lab = [ _s(v) for v in labels.a.ravel(order='F')] if type(labels) is MCell else None
    tr = {'t': 'pie', 'values': _jl(X), 'labels': lab, 'name': '', 'legendable': False}
    tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    ax['axisoff'] = True
    return None
@bi('boxplot')
def _b_boxplot(x, g=None, *a, nargout=0):
    ax = _prep_ax()
    X = _na(x)
    if X.shape[0] == 1: X = X.T
    for j in range(X.shape[1]):
        tr = {'t': 'box', 'y': _jl(X[:, j]), 'x0': float(j + 1), 'color': '#0000FF', 'name': str(j + 1), 'legendable': False}
        tr['h'] = _newhandle(('tr', tr)); ax['traces'].append(tr)
    return None
@bi('xline', 'yline')
def _b_xline(*a, nargout=0):
    return _refline('x', a, nargout)
def _refline(kind, a, nargout):
    ax = _gca(); _touch()
    a = list(a)
    vals = _flat(a[0])
    spec = a[1] if len(a) > 1 and _is_linespec(a[1]) else None
    k = 2 if spec else 1
    label = None
    if k < len(a) and type(a[k]) is str and a[k].lower() not in _PROPS:
        label = a[k]; k += 1
    elif k < len(a) and type(a[k]) is MCell:
        label = _s(a[k].a.reshape(-1)[0]); k += 1
    props = _nv(a[k:])
    st = _parse_linespec(spec) if spec else {}
    for v in vals:
        tr = {'t': 'refline', 'kind': kind, 'v': float(v), 'color': st.get('color') or _color(props.get('color')) or '#262626',
              'dash': st.get('dash', 'solid') or 'solid', 'width': _f(props.get('linewidth', 0.5)) * 2, 'label': label or '',
              'name': _s(props['displayname']) if 'displayname' in props else (label or ''), 'legendable': True}
        tr['h'] = _newhandle(('tr', tr))
        ax['traces'].append(tr)
    return None
_BI['yline'] = lambda *a, nargout=0: _refline('y', a, nargout)
@bi('text')
def _b_text(x, y, *a, nargout=0):
    ax = _gca(); _touch()
    a = list(a)
    z = None
    if a and type(a[0]) is not str and type(a[0]) is not MCell:
        z = _f(a[0]); a = a[1:]
    s = a[0] if a else ''
    if type(s) is MCell: s = '<br>'.join(_s(v) for v in s.a.ravel(order='F'))
    props = _nv(a[1:])
    X, Y = _flat(x), _flat(y)
    for xx, yy in zip(X, Y):
        ax['texts'].append({'x': float(xx), 'y': float(yy), 'text': _s(s), 'color': _color(props.get('color')) or '#000000',
                            'size': _f(props.get('fontsize', 10)), 'halign': _s(props.get('horizontalalignment', 'left')).lower()})
    return None

# ---------------------------------------------------------------- axes decorations
def _label_arg(a):
    if not a: return ''
    s = a[0]
    if type(s) is MCell:
        return '<br>'.join(_s(v) for v in s.a.ravel(order='F'))
    return _s(s) if type(s) is str else _b_num2str(s)

def _target_ax(a):
    if a and type(a[0]) is float and a[0] in _HANDLES and _HANDLES[a[0]][0] == 'ax':
        h = _HANDLES[a[0]]
        return _FIGS[h[1]]['axes'][h[2]], a[1:]
    return _gca(), a
@bi('title')
def _b_title(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['title'] = _label_arg(a)
    if len(a) >= 2 and type(a[1]) is str and a[1].lower() not in _PROPS:
        ax['subtitle'] = a[1]
    _touch(); return None
@bi('subtitle')
def _b_subtitle(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['subtitle'] = _label_arg(a); _touch(); return None
@bi('xlabel')
def _b_xlabel(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['xlabel'] = _label_arg(a); _touch(); return None
@bi('ylabel')
def _b_ylabel(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['ylabel'] = _label_arg(a); _touch(); return None
@bi('zlabel')
def _b_zlabel(*a, nargout=0):
    ax, a = _target_ax(list(a)); ax['zlabel'] = _label_arg(a); _touch(); return None
@bi('sgtitle', 'suptitle')
def _b_sgtitle(*a, nargout=0):
    _gcf()['sgtitle'] = _label_arg(list(a)); _touch(); return None
@bi('legend')
def _b_legend(*a, nargout=0):
    ax, a = _target_ax(list(a))
    _touch()
    if a and type(a[0]) is np.ndarray and a[0].dtype.kind == 'f' or (a and type(a[0]) is float and a[0] in _HANDLES and _HANDLES[a[0]][0] == 'tr'):
        hs = _flat(a[0]); a = a[1:]
        labels = []
        if a and type(a[0]) is MCell:
            labels = [_s(v) for v in a[0].a.ravel(order='F')]; a = a[1:]
        else:
            while a and type(a[0]) is str and a[0].lower() not in ('location', 'orientation', 'box', 'interpreter', 'fontsize', 'autoupdate', 'numcolumns', 'textcolor'):
                labels.append(a[0]); a = a[1:]
        for tr in ax['traces']: tr['legendable'] = False
        for h, lab in zip(hs, labels):
            ob = _HANDLES.get(float(h))
            if ob and ob[0] == 'tr':
                ob[1]['name'] = lab; ob[1]['legendable'] = True; ob[1]['showlegend'] = True
        ax['legend'] = True
        props = _nv(a)
        if 'location' in props: ax['legendloc'] = _s(props['location']).lower()
        return None
    if a and type(a[0]) is str and a[0].lower() in ('off', 'hide'):
        ax['legend'] = False; return None
    if a and type(a[0]) is str and a[0].lower() in ('show', 'on', 'boxoff', 'boxon'):
        if a[0].lower() in ('show', 'on'): ax['legend'] = True
        return None
    labels = []
    if a and type(a[0]) is MCell:
        labels = [_s(v) for v in a[0].a.ravel(order='F')]; a = a[1:]
    else:
        while a and type(a[0]) is str and a[0].lower() not in ('location', 'orientation', 'box', 'interpreter', 'fontsize', 'autoupdate', 'numcolumns', 'textcolor', 'edgecolor', 'color'):
            labels.append(a[0]); a = a[1:]
    props = _nv(a)
    if 'location' in props: ax['legendloc'] = _s(props['location']).lower()
    if 'orientation' in props: ax['legendorient'] = _s(props['orientation']).lower()
    items = [tr for tr in ax['traces'] if tr.get('legendable')] + [sh for sh in ax['shapes'] if sh.get('name') is not None and False]
    for tr, lab in zip(items, labels):
        tr['name'] = lab; tr['showlegend'] = True
    for tr in items[len(labels):]:
        if labels: tr['showlegend'] = False
    if not labels:
        for k, tr in enumerate(items):
            if not tr.get('name'): tr['name'] = 'data%d' % (k + 1)
            tr['showlegend'] = True
    ax['legend'] = True
    return None
@bi('grid')
def _b_grid(*a, nargout=0):
    ax, a = _target_ax(list(a))
    m = _s(a[0]).lower() if a else None
    if m is None: ax['grid'] = not ax['grid']
    elif m == 'on': ax['grid'] = True
    elif m == 'off': ax['grid'] = False; ax['minorgrid'] = False
    elif m == 'minor': ax['minorgrid'] = not ax['minorgrid']; ax['grid'] = True
    _touch(); return None
@bi('box')
def _b_box(*a, nargout=0):
    ax = _gca(); m = _s(a[0]).lower() if a else None
    ax['box'] = (not ax['box']) if m is None else (m == 'on'); _touch(); return None
@bi('hold')
def _b_hold(*a, nargout=0):
    ax, a = _target_ax(list(a))
    m = _s(a[0]).lower() if a else None
    ax['hold'] = (not ax['hold']) if m is None else (m in ('on', 'all'))
    return None
@bi('ishold')
def _b_ishold(nargout=1): return _gca()['hold']
@bi('axis')
def _b_axis(*a, nargout=0):
    ax, a = _target_ax(list(a))
    _touch()
    for v in a:
        if type(v) is str:
            m = v.lower()
            if m == 'equal' or m == 'image': ax['equal'] = True
            elif m == 'square': ax['square'] = True
            elif m == 'tight': ax['tight'] = True; ax['xlim'] = None; ax['ylim'] = None
            elif m in ('normal', 'auto'): ax['equal'] = False; ax['tight'] = False; ax['xlim'] = ax['ylim'] = ax['zlim'] = None
            elif m == 'off': ax['axisoff'] = True
            elif m == 'on': ax['axisoff'] = False
            elif m == 'ij': ax['ydir'] = 'reverse'
            elif m == 'xy': ax['ydir'] = 'normal'
        else:
            L = _flat(v)
            if L.size >= 4:
                ax['xlim'] = [float(L[0]), float(L[1])]; ax['ylim'] = [float(L[2]), float(L[3])]
            if L.size >= 6:
                ax['zlim'] = [float(L[4]), float(L[5])]
    if nargout and nargout != 0:
        return np.array([ax['xlim'] + ax['ylim'] if ax['xlim'] and ax['ylim'] else [0.0, 1.0, 0.0, 1.0]])
    return None
def _limfun(key):
    def f(*a, nargout=0):
        ax, a = _target_ax(list(a))
        if not a:
            return _r(np.array([ax[key] or [0.0, 1.0]])) if nargout else None
        v = a[0]
        if type(v) is str:
            if v.lower() in ('auto', 'tight'): ax[key] = None
            _touch(); return None
        L = _flat(v)
        ax[key] = [float(L[0]) if np.isfinite(L[0]) else None, float(L[1]) if np.isfinite(L[1]) else None]
        _touch(); return None
    return f
_BI['xlim'] = _limfun('xlim'); _BI['ylim'] = _limfun('ylim'); _BI['zlim'] = _limfun('zlim')
def _tickfun(key):
    def f(*a, nargout=0):
        ax, a = _target_ax(list(a))
        if not a: return None
        v = a[0]
        if key.endswith('labels'):
            ax[key] = [_s(x) for x in v.a.ravel(order='F')] if type(v) is MCell else [str(x) for x in (_s(v).split('|') if type(v) is str else _flat(v))]
        else:
            ax[key] = _jl(_flat(v))
        _touch(); return None
    return f
for _k in ('xticks', 'yticks', 'xticklabels', 'yticklabels'):
    _BI[_k] = _tickfun(_k)
@bi('view')
def _b_view(*a, nargout=0):
    ax = _gca()
    if not a: return None
    if len(a) == 1:
        v = _flat(a[0])
        if v.size == 1: ax['view'] = (-37.5, 30) if int(v[0]) == 3 else (0, 90)
        else: ax['view'] = (float(v[0]), float(v[1]))
    else:
        ax['view'] = (_f(a[0]), _f(a[1]))
    if ax['view'] == (0, 90) and not any(t['t'] in ('surface', 'line3', 'scatter3') for t in ax['traces']):
        ax['is3d'] = False
    _touch(); return None
@bi('colorbar')
def _b_colorbar(*a, nargout=0):
    ax = _gca()
    ax['colorbar'] = not (a and type(a[0]) is str and a[0].lower() == 'off')
    _touch(); return None
@bi('colormap')
def _b_colormap(*a, nargout=0):
    if not a: return None
    v = a[-1]
    name = _s(v).lower() if type(v) is str else 'custom'
    if type(v) is not str:
        C = _na(v)
        name = [_color(row) for row in C]
    ax = _gca(); ax['colormap'] = name
    for tr in ax['traces']:
        if 'colormap' in tr: tr['colormap'] = name
    _touch(); return None
@bi('caxis', 'clim')
def _b_caxis(*a, nargout=0):
    if a and type(a[0]) is not str:
        L = _flat(a[0]); _gca()['clim'] = [float(L[0]), float(L[1])]; _touch()
    return None
@bi('subplot')
def _b_subplot(m, n=None, p=None, *a, nargout=0):
    fig = _gcf()
    if n is None:
        v = int(_f(m)); m, n, p = v // 100, (v // 10) % 10, np.array([[float(v % 10)]])
    m, n = _i(m), _i(n)
    P = tuple(int(x) for x in _flat(p))
    if fig['grid'] != (m, n):
        if fig['grid'] is not None:
            for key in list(fig['axes']):
                axk = fig['axes'][key]
                if axk['pos'] is not None and _overlaps(axk['pos'], (m, n, P)):
                    del fig['axes'][key]; fig['axorder'].remove(key)
        fig['grid'] = (m, n)
    if 'main' in fig['axes'] and fig['axes']['main']['pos'] is None:
        del fig['axes']['main']; fig['axorder'].remove('main')
    key = '%d_%d_%s' % (m, n, '_'.join(map(str, P)))
    if key in fig['axes']:
        fig['cur'] = key
    else:
        _newax(fig, key, (m, n, P))
    _touch()
    return fig['axes'][key]['h'] if nargout else None
def _overlaps(pos, newpos):
    m1, n1, P1 = pos
    m2, n2, P2 = newpos
    def box(m, n, P):
        rs = [(p - 1) // n for p in P]; cs = [(p - 1) % n for p in P]
        return (min(rs) / m, (max(rs) + 1) / m, min(cs) / n, (max(cs) + 1) / n)
    a = box(m1, n1, P1); b = box(m2, n2, P2)
    return not (a[1] <= b[0] + 1e-9 or b[1] <= a[0] + 1e-9 or a[3] <= b[2] + 1e-9 or b[3] <= a[2] + 1e-9)
@bi('tiledlayout')
def _b_tiledlayout(*a, nargout=0):
    fig = _gcf()
    nums = [v for v in a if type(v) is not str]
    if len(nums) >= 2:
        fig['tiled'] = (_i(nums[0]), _i(nums[1]))
    else:
        fig['tiled'] = 'flow'
    for key in list(fig['axes']):
        del fig['axes'][key]
    fig['axorder'] = []; fig['cur'] = None; fig['tilecount'] = 0; fig['grid'] = None
    _touch(); return None
@bi('nexttile')
def _b_nexttile(*a, nargout=0):
    fig = _gcf()
    if fig['tiled'] is None:
        fig['tiled'] = 'flow'
    nums = [v for v in a if type(v) is not str]
    if nums:
        k = _i(nums[0])
    else:
        fig['tilecount'] += 1; k = fig['tilecount']
    fig['tilecount'] = max(fig['tilecount'], k)
    if fig['tiled'] == 'flow':
        cnt = fig['tilecount']
        cols = int(math.ceil(math.sqrt(cnt))); rows = int(math.ceil(cnt / cols))
        # re-layout existing tiles
        for key in fig['axorder']:
            ax = fig['axes'][key]
            t = ax['tile']
            ax['pos'] = (rows, cols, (t,))
        key = 'tile_%d' % k
        if key not in fig['axes']:
            ax = _newax(fig, key, (rows, cols, (k,))); ax['tile'] = k
        else:
            fig['cur'] = key
    else:
        m, n = fig['tiled']
        key = 'tile_%d' % k
        if key not in fig['axes']:
            ax = _newax(fig, key, (m, n, (k,))); ax['tile'] = k
        else:
            fig['cur'] = key
    _touch(); return None
@bi('figure')
def _b_figure(*a, nargout=0):
    a = list(a)
    num = None
    if a and type(a[0]) is not str:
        num = _i(a[0]); a = a[1:]
    props = _nv(a)
    if num is not None and num in _FIGS:
        _CURFIG[0] = num
        fig = _FIGS[num]
    else:
        fig = _newfig(num)
    if 'name' in props: fig['name'] = _s(props['name'])
    if 'numbertitle' in props: fig['numbertitle'] = _s(props['numbertitle']).lower() != 'off'
    _DIRTY.add(fig['id'])
    return float(fig['id']) if nargout else None
@bi('gcf')
def _b_gcf(nargout=1): return float(_gcf()['id'])
@bi('gca')
def _b_gca(nargout=1): return _gca()['h']
@bi('clf')
def _b_clf(*a, nargout=0):
    fig = _gcf()
    fig['axes'] = {}; fig['axorder'] = []; fig['cur'] = None; fig['grid'] = None; fig['sgtitle'] = ''; fig['tiled'] = None
    _touch(); return None
@bi('cla')
def _b_cla(*a, nargout=0):
    ax = _gca(); _reset_ax(ax); _touch(); return None
@bi('close')
def _b_close(*a, nargout=0):
    if a and type(a[0]) is str and a[0].lower() == 'all':
        ids = list(_FIGS)
    elif a:
        ids = [int(v) for v in _flat(a[0])]
    else:
        ids = [_CURFIG[0]] if _CURFIG[0] is not None else []
    for i in ids:
        if i in _FIGS:
            del _FIGS[i]
            if i in _FIGORDER: _FIGORDER.remove(i)
            _CLOSED.add(i); _DIRTY.discard(i)
    _CURFIG[0] = _FIGORDER[-1] if _FIGORDER else None
    return None
@bi('drawnow', 'refresh', 'shg')
def _b_drawnow(*a, nargout=0):
    _flush_figs(); return None
@bi('set')
def _b_set(h, *a, nargout=0):
    props = _nv(list(a))
    hs = _flat(h) if type(h) is not str else []
    for hv in hs:
        ob = _HANDLES.get(float(hv))
        if ob is None:
            if float(hv) in _FIGS:
                fig = _FIGS[int(hv)]
                if 'name' in props: fig['name'] = _s(props['name'])
                _DIRTY.add(fig['id'])
            continue
        if ob[0] == 'tr':
            _apply_props(ob[1], props)
            if 'xdata' in props: ob[1]['x'] = _jl(_flat(props['xdata']))
            if 'ydata' in props: ob[1]['y'] = _jl(_flat(props['ydata']))
            if 'zdata' in props: ob[1]['z'] = _jl(_na(props['zdata']))
        elif ob[0] == 'ax':
            ax = _FIGS[ob[1]]['axes'].get(ob[2])
            if ax is None: continue
            for k, v in props.items():
                if k == 'fontsize': ax['fontsize'] = _f(v)
                elif k in ('xlim', 'ylim', 'zlim'): ax[k] = _jl(_flat(v))
                elif k == 'xscale': ax['xscale'] = _s(v).lower()
                elif k == 'yscale': ax['yscale'] = _s(v).lower()
                elif k == 'xtick': ax['xticks'] = _jl(_flat(v))
                elif k == 'ytick': ax['yticks'] = _jl(_flat(v))
                elif k == 'xticklabel': ax['xticklabels'] = [_s(x) for x in v.a.ravel(order='F')] if type(v) is MCell else None
                elif k == 'yticklabel': ax['yticklabels'] = [_s(x) for x in v.a.ravel(order='F')] if type(v) is MCell else None
                elif k == 'xgrid': ax['grid'] = _s(v).lower() == 'on'
                elif k == 'ygrid': ax['grid'] = _s(v).lower() == 'on'
                elif k == 'box': ax['box'] = _s(v).lower() == 'on'
                elif k == 'ydir': ax['ydir'] = _s(v).lower()
        _DIRTY.update(_FIGS.keys())
    return None
@bi('get')
def _b_get(h, prop=None, nargout=1):
    ob = _HANDLES.get(_f(h))
    if ob is None or prop is None: return MStruct()
    p = _s(prop).lower()
    if ob[0] == 'tr':
        tr = ob[1]
        if p == 'xdata': return _r(np.array([tr['x']], dtype=float))
        if p == 'ydata': return _r(np.array([tr['y']], dtype=float))
        if p == 'color': return tr.get('color', '')
    if ob[0] == 'ax':
        ax = _FIGS[ob[1]]['axes'][ob[2]]
        if p in ('xlim', 'ylim', 'zlim'): return _r(np.array([ax[p] or [0.0, 1.0]], dtype=float))
    return np.zeros((0, 0))
@bi('saveas', 'print', 'exportgraphics', 'savefig')
def _b_saveas(*a, nargout=0):
    _EMIT[0]('save_fig', json.dumps({'fig': _CURFIG[0], 'name': _s(a[-1]) if a and type(a[-1]) is str else 'figure.png'}))
    return None
for _nm in ('lighting', 'camlight', 'material', 'daspect', 'pbaspect', 'linkaxes', 'rotate3d', 'zoom', 'pan', 'datacursormode',
            'annotation', 'uicontrol', 'movegui', 'axes', 'hidden', 'alpha', 'light', 'colororder'):
    _BI[_nm] = _b_noop

# ---------------------------------------------------------------- tex -> html labels
_GREEK = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε', 'varepsilon': 'ε', 'zeta': 'ζ', 'eta': 'η',
          'theta': 'θ', 'vartheta': 'ϑ', 'iota': 'ι', 'kappa': 'κ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'pi': 'π',
          'rho': 'ρ', 'sigma': 'σ', 'tau': 'τ', 'upsilon': 'υ', 'phi': 'φ', 'varphi': 'φ', 'chi': 'χ', 'psi': 'ψ', 'omega': 'ω',
          'Gamma': 'Γ', 'Delta': 'Δ', 'Theta': 'Θ', 'Lambda': 'Λ', 'Xi': 'Ξ', 'Pi': 'Π', 'Sigma': 'Σ', 'Upsilon': 'Υ', 'Phi': 'Φ',
          'Psi': 'Ψ', 'Omega': 'Ω', 'infty': '∞', 'leq': '≤', 'geq': '≥', 'le': '≤', 'ge': '≥', 'neq': '≠', 'ne': '≠', 'approx': '≈',
          'cdot': '·', 'times': '×', 'pm': '±', 'partial': '∂', 'nabla': '∇', 'sum': 'Σ', 'prod': 'Π', 'int': '∫', 'rightarrow': '→',
          'leftarrow': '←', 'to': '→', 'Rightarrow': '⇒', 'in': '∈', 'forall': '∀', 'exists': '∃', 'circ': '∘', 'prime': '′',
          'ldots': '…', 'dots': '…', 'cdots': '⋯', 'sim': '∼', 'propto': '∝', 'equiv': '≡', 'star': '*', 'ast': '*',
          'quad': ' ', 'qquad': '  ', ',': ' ', ';': ' ', '!': '', 'mathrm': '', 'text': '', 'mathbf': '', 'left': '', 'right': ''}

def _tex_html(s):
    if not s or ('\\' not in s and '_' not in s and '^' not in s and '$' not in s):
        return s
    s = s.replace('$', '')
    s = s.replace('\\_', '\x01').replace('\\^', '\x02')
    s = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', s)
    _ACC = {'hat': '\u0302', 'bar': '\u0304', 'tilde': '\u0303', 'dot': '\u0307', 'ddot': '\u0308', 'vec': '\u20D7', 'overline': '\u0305'}
    s = re.sub(r'\\(hat|bar|tilde|dot|ddot|vec|overline)\{([^{}]*)\}', lambda m: m.group(2) + _ACC[m.group(1)], s)
    s = re.sub(r'\\(hat|bar|tilde|dot|ddot|vec)\s*([A-Za-z])', lambda m: m.group(2) + _ACC[m.group(1)], s)
    s = re.sub(r'\\([A-Za-z]+|[,;!])', lambda m: _GREEK.get(m.group(1), m.group(1)), s)
    def subsup(m):
        tag = 'sup' if m.group(1) == '^' else 'sub'
        body = m.group(2)[1:-1] if m.group(2).startswith('{') else m.group(2)
        return '<%s>%s</%s>' % (tag, body, tag)
    s = re.sub(r'([\^_])(\{[^{}]*\}|.)', subsup, s)
    s = s.replace('{', '').replace('}', '')
    return s.replace('\x01', '_').replace('\x02', '^')

def _fig_json(fig):
    axes = []
    for key in fig['axorder']:
        ax = fig['axes'].get(key)
        if ax is None: continue
        d = {k: v for k, v in ax.items() if k != 'traces' and not k.startswith('p_')}
        d['title'] = _tex_html(ax['title']); d['xlabel'] = _tex_html(ax['xlabel']); d['ylabel'] = _tex_html(ax['ylabel'])
        d['zlabel'] = _tex_html(ax['zlabel']); d['subtitle'] = _tex_html(ax['subtitle'])
        if ax.get('cblabel'): d['cblabel'] = _tex_html(ax['cblabel'])
        trs = []
        for tr in ax['traces']:
            t = {k: v for k, v in tr.items() if not k.startswith('p_')}
            if t.get('name'): t['name'] = _tex_html(t['name'])
            trs.append(t)
        d['traces'] = trs
        d['shapes'] = [dict(sh, label=_tex_html(sh.get('label', '')), name=_tex_html(sh.get('name', '')) if sh.get('name') else sh.get('name')) for sh in ax['shapes']]
        d['texts'] = [dict(t, text=_tex_html(t['text'])) for t in ax['texts']]
        axes.append(d)
    return {'id': fig['id'], 'name': fig['name'], 'numbertitle': fig['numbertitle'], 'sgtitle': _tex_html(fig['sgtitle']), 'axes': axes}

def _flush_figs():
    if not _DIRTY and not _CLOSED:
        return
    figs = [_fig_json(_FIGS[i]) for i in sorted(_DIRTY) if i in _FIGS]
    payload = {'figs': figs, 'closed': sorted(_CLOSED), 'current': _CURFIG[0]}
    _DIRTY.clear(); _CLOSED.clear()
    try:
        _EMIT[0]('figs', json.dumps(payload, allow_nan=False))
    except ValueError:
        _EMIT[0]('figs', json.dumps(payload).replace('NaN', 'null').replace('Infinity', 'null'))

# ---------------------------------------------------------------- workspace summary for the UI
def workspace_json():
    rows = []
    for k in sorted(_BASE, key=lambda s: s.lower()):
        v = _BASE[k]
        rows.append({'name': k, 'value': _ws_value(v), 'size': _szstr(_shape(v)), 'class': _class(v)})
    return json.dumps(rows)

def _ws_value(v):
    t = type(v)
    if t is float or t is int:
        return _fmt_scalar(float(v))
    if t is bool:
        return '1' if v else '0'
    if t is complex:
        return _fmt_cplx(v)
    if t is str:
        return "'" + (v if len(v) < 60 else v[:57] + '...') + "'"
    if t is np.ndarray:
        if v.size == 0:
            return '[]'
        if v.ndim == 2 and v.size <= 10 and v.dtype.kind in 'fb':
            rows = [' '.join(_g(float(x), 5) for x in row) for row in v]
            return '[' + ';'.join(rows) + ']'
        return '%s %s' % (_szstr(v.shape), _class(v))
    if t is MCell:
        return '%s cell' % _szstr(v.a.shape)
    if t is MStruct:
        return '1×1 struct'
    if t is MFunc:
        return v.src
    return _summ(v)

def var_json(name, maxr=1000, maxc=200):
    if name not in _BASE:
        return json.dumps({'error': 'not found'})
    v = _BASE[name]
    t = type(v)
    if t is MStruct:
        rows = [[k, _summ(x)] for k, x in v.f.items()]
        return json.dumps({'kind': 'struct', 'rows': rows})
    if t is MCell:
        a = v.a if v.a.ndim == 2 else v.a.reshape(v.a.shape[0], -1, order='F')
        rows = [[_cell_item(x)[1:-1] for x in row[:maxc]] for row in a[:maxr]]
        return json.dumps({'kind': 'cell', 'rows': rows, 'shape': list(v.a.shape)})
    if t is str:
        return json.dumps({'kind': 'text', 'text': v})
    if t is MFunc:
        return json.dumps({'kind': 'text', 'text': v.src})
    A = _arr(v)
    if A.ndim > 2:
        A = A.reshape(A.shape[0], -1, order='F')
    sub = A[:maxr, :maxc]
    if sub.dtype.kind == 'c':
        rows = [[_fmt_cplx(complex(x)) for x in row] for row in sub]
    elif sub.dtype == bool:
        rows = [['1' if x else '0' for x in row] for row in sub]
    else:
        rows = [[_g(float(x), 6 if _FMT['mode'].startswith('short') else 15) for x in row] for row in sub]
    return json.dumps({'kind': 'matrix', 'rows': rows, 'shape': list(_shape(v)), 'truncated': A.shape[0] > maxr or A.shape[1] > maxc})

_init_ns()

# ---------------------------------------------------------------- hooks used by the web worker
def _stub(msg):
    def f(*a, nargout=1):
        raise MError(msg)
    return f
_NS['_stub'] = _stub

def reset_definitions():
    _UF.clear()
    _SC.clear()

def fs_put(name, b64):
    _FS[name] = base64.b64decode(b64)

def fs_remove(name):
    _FS.pop(name, None)

def fs_dirty_json():
    out = {n: base64.b64encode(_FS[n]).decode('ascii') for n in _FS_DIRTY if n in _FS}
    _FS_DIRTY.clear()
    return json.dumps(out)

def base_names_json():
    return json.dumps(sorted(_BASE.keys()))

def builtin_names_json():
    return json.dumps(sorted(k for k in _BI if re.match(r'^[A-Za-z]\w*$', k)))

def eval_hook_setup(translate_cb):
    """translate_cb(src, knownVarsJson) -> python code string or raises"""
    def _eval(*a, nargout=1):
        src = _s(a[0])
        try:
            code = translate_cb(src, json.dumps(sorted(_BASE.keys())))
        except Exception as e:
            if len(a) > 1:
                code = translate_cb(_s(a[1]), json.dumps(sorted(_BASE.keys())))
            else:
                raise MError(str(e))
        g = _NS
        exec(compile(code, '<eval>', 'exec'), g)
        main = g.pop('__main__', None)
        if main is not None:
            main(_BASE)
        return None
    _BI['eval'] = _eval
    _BI['evalin'] = lambda ws, s, nargout=1: _eval(s)

def anon_hook_setup(translate_anon_cb):
    def comp(s):
        code = translate_anon_cb(s)
        V = {}
        return eval(code, _NS, {'V': V})
    _COMPILE_ANON[0] = comp
