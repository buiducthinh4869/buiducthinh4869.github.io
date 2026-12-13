
# =====================================================================================
# MORE TOOLBOX FUNCTIONS: curve fitting (fit, fittype, cfit), numbers and text (dec2bin ...,
# strtok, mat2cell, textscan), files (dir, mkdir, copyfile, movefile, delete), plots (polarplot,
# bar3, pie3, boxchart, swarmchart, bubblechart, imshow, fsurf, fill3), signal (periodogram,
# pwelch, xcorr, crosscorr, conv2, filter2), special functions, validators, symbolic transforms
# (laplace, ilaplace, fourier, ifourier, ztrans, iztrans, laplacian), dde23, findgroups ...
# =====================================================================================

# ---------------------------------------------------------------- curve fitting
_FIT_LIB = {}
def _fitlib():
    if _FIT_LIB:
        return _FIT_LIB
    for k in range(1, 10):
        _FIT_LIB['poly%d' % k] = ('Linear model Poly%d' % k, ['p%d' % (i + 1) for i in range(k + 1)],
                                  ' + '.join(('p%d*x^%d' % (i + 1, k - i)) if k - i > 1 else (('p%d*x' % (i + 1)) if k - i == 1 else 'p%d' % (i + 1)) for i in range(k + 1)), True)
    _FIT_LIB['exp1'] = ('General model Exp1', ['a', 'b'], 'a*exp(b*x)', False)
    _FIT_LIB['exp2'] = ('General model Exp2', ['a', 'b', 'c', 'd'], 'a*exp(b*x) + c*exp(d*x)', False)
    _FIT_LIB['power1'] = ('General model Power1', ['a', 'b'], 'a*x^b', False)
    _FIT_LIB['power2'] = ('General model Power2', ['a', 'b', 'c'], 'a*x^b+c', False)
    for k in range(1, 9):
        ps = []
        terms = []
        for i in range(1, k + 1):
            ps += ['a%d' % i, 'b%d' % i, 'c%d' % i]
            terms.append('a%d*exp(-((x-b%d)/c%d)^2)' % (i, i, i))
        _FIT_LIB['gauss%d' % k] = ('General model Gauss%d' % k, ps, ' + '.join(terms), False)
    for k in range(1, 9):
        ps = ['a0'] + [p for i in range(1, k + 1) for p in ('a%d' % i, 'b%d' % i)] + ['w']
        terms = ['a0'] + ['a%d*cos(%d*x*w) + b%d*sin(%d*x*w)' % (i, i, i, i) for i in range(1, k + 1)]
        _FIT_LIB['fourier%d' % k] = ('General model Fourier%d' % k, ps, ' + '.join(terms), False)
    for k in range(1, 9):
        ps = [p for i in range(1, k + 1) for p in ('a%d' % i, 'b%d' % i, 'c%d' % i)]
        _FIT_LIB['sin%d' % k] = ('General model Sin%d' % k, ps, ' + '.join('a%d*sin(b%d*x+c%d)' % (i, i, i) for i in range(1, k + 1)), False)
    _FIT_LIB['logistic'] = ('General model Logistic', ['a', 'b', 'c'], 'a/(1+exp(-b*(x-c)))', False)
    return _FIT_LIB

_FUNCWORDS = set('exp log log10 log2 sqrt sin cos tan asin acos atan sinh cosh tanh abs pi erf gamma max min sign real imag'.split())

def _ftype_info(ft, indep='x', coeffs=None):
    t = _s(ft) if type(ft) is not MStruct else None
    if type(ft) is MStruct and type(ft.h) is dict and ft.h.get('model') == 'fittype':
        return ft.h['info']
    lib = _fitlib()
    if t in lib:
        title, ps, expr, lin = lib[t]
        return {'name': t, 'title': title, 'coeffs': ps, 'expr': expr, 'linear': lin, 'indep': 'x'}
    if t in ('smoothingspline', 'linearinterp', 'cubicinterp', 'pchipinterp', 'nearestinterp', 'splineinterp'):
        return {'name': t, 'title': {'smoothingspline': 'Smoothing spline', 'linearinterp': 'Linear interpolant', 'cubicinterp': 'Cubic interpolant',
                                     'pchipinterp': 'Shape-preserving (PCHIP) interpolant', 'nearestinterp': 'Nearest neighbor interpolant', 'splineinterp': 'Cubic spline interpolant'}[t],
                'coeffs': [], 'expr': 'piecewise polynomial computed from p', 'linear': False, 'indep': 'x', 'nonpar': True}
    # custom expression
    names = []
    for w in re.findall(r'[A-Za-z_]\w*', t):
        if w == indep or w in _FUNCWORDS or w in names:
            continue
        names.append(w)
    cs = list(coeffs) if coeffs else sorted(names)
    return {'name': 'custom', 'title': 'General model', 'coeffs': cs, 'expr': t, 'linear': False, 'indep': indep}

@bi('fittype')
def _b_fittype(expr, *a, nargout=1):
    _, o = _nv_opts(list(a))
    indep = _s(o['independent']) if 'independent' in o else 'x'
    coeffs = None
    if 'coefficients' in o:
        c = o['coefficients']
        coeffs = [_s(v) for v in c.a.flat] if type(c) is MCell else [_s(c)]
    info = _ftype_info(expr, indep, coeffs)
    return MStruct({}, {'model': 'fittype', 'info': info})

def _fit_eval_fn(info):
    cache = info.setdefault('_fn', [None])
    if cache[0] is None:
        args = ','.join(info['coeffs'] + [info['indep']])
        src = '@(%s) %s' % (args, re.sub(r'(?<!\.)([\^*/])', r'.\1', info['expr']))
        cache[0] = _BI['str2func'](src)
    return cache[0]

def _fit_model_value(info, beta, x):
    f = _fit_eval_fn(info)
    return np.asarray(_n(_callf(f, *[float(b) for b in beta], _r(np.asarray(x, dtype=float).reshape(-1, 1)))), dtype=float).ravel() * np.ones(np.size(x))

def _fit_start(info, x, y):
    n = info['name']
    if n.startswith('exp1'):
        ok = y > 0
        if ok.sum() > 2:
            b, la = np.polyfit(x[ok], np.log(y[ok]), 1)
            return [math.exp(la), b]
        return [1.0, 0.0]
    if n == 'exp2':
        return [y[0] if y.size else 1.0, -0.1, 0.1, 0.01]
    if n.startswith('power'):
        ok = (x > 0) & (y > 0)
        if ok.sum() > 2:
            b, la = np.polyfit(np.log(x[ok]), np.log(y[ok]), 1)
            return [math.exp(la), b] + ([0.0] if n == 'power2' else [])
        return [1.0, 1.0] + ([0.0] if n == 'power2' else [])
    if n.startswith('gauss'):
        k = int(n[5:]); out = []
        idx = np.argsort(-y)[:k]
        for i in idx:
            out += [y[i], x[i], (x.max() - x.min()) / (2 * k) or 1.0]
        return out
    if n.startswith('fourier'):
        k = int(n[7:])
        yy = y - y.mean()
        F = np.abs(np.fft.rfft(yy))
        j = int(np.argmax(F[1:]) + 1) if F.size > 1 else 1
        w = 2 * np.pi * j / ((x.max() - x.min()) * len(x) / max(len(x) - 1, 1)) if x.max() > x.min() else 1.0
        return [y.mean()] + [0.1] * (2 * k) + [w]
    if n.startswith('sin'):
        k = int(n[3:])
        yy = y - y.mean()
        F = np.abs(np.fft.rfft(yy)); j = int(np.argmax(F[1:]) + 1) if F.size > 1 else 1
        w = 2 * np.pi * j / (x.max() - x.min()) if x.max() > x.min() else 1.0
        return [v for i in range(k) for v in (np.std(y) * math.sqrt(2) / (i + 1), w * (i + 1), 0.0)]
    if n == 'logistic':
        return [y.max(), 1.0, float(np.median(x))]
    return list(_R.rs.random_sample(len(info['coeffs'])) * 0 + 0.5) if False else [0.5] * len(info['coeffs'])

def _cfit_value(f, x):
    h = f.h
    X = np.asarray(_n(x), dtype=float)
    shp = X.shape
    xv = X.ravel(order='F')
    if h['info'].get('nonpar'):
        v = h['pp'](xv)
    else:
        v = _fit_model_value(h['info'], h['beta'], xv)
    return _r(v.reshape(shp, order='F') if shp else v)

@bi('fit')
def _b_fit(x, y, ft, *a, nargout=1):
    from scipy.optimize import least_squares
    _, o = _nv_opts(list(a))
    xv = np.asarray(_n(x), dtype=float).ravel(); yv = np.asarray(_n(y), dtype=float).ravel()
    ok = ~(np.isnan(xv) | np.isnan(yv))
    if 'exclude' in o:
        ex = np.asarray(_n(o['exclude'])).ravel()
        if ex.dtype == bool or set(np.unique(ex)) <= {0.0, 1.0} and ex.size == xv.size:
            ok &= ~ex.astype(bool)
        else:
            ok[(ex - 1).astype(int)] = False
    xv, yv = xv[ok], yv[ok]
    info = dict(_ftype_info(ft))
    n = xv.size
    h = {'model': 'cfit', 'info': info}
    if info.get('nonpar'):
        from scipy import interpolate as _ip
        order = np.argsort(xv); xs, ys = xv[order], yv[order]
        nm = info['name']
        if nm == 'smoothingspline':
            sp = o.get('smoothingparam')
            if sp is not None:
                p = float(_f(sp))
                pp = _BI['csaps'](_r(xs.reshape(1, -1)), _r(ys.reshape(1, -1)), p) if 'csaps' in _BI else None
            try:
                from scipy.interpolate import make_smoothing_spline
                lam = None if sp is None else (1 - float(_f(sp))) / max(float(_f(sp)), 1e-12)
                spl = make_smoothing_spline(xs, ys, lam=lam)
                h['pp'] = lambda v: spl(v)
            except Exception:
                spl = _ip.UnivariateSpline(xs, ys)
                h['pp'] = lambda v: spl(v)
        elif nm == 'linearinterp':
            h['pp'] = lambda v: np.interp(v, xs, ys)
        elif nm == 'nearestinterp':
            fn_ = _ip.interp1d(xs, ys, kind='nearest', fill_value='extrapolate'); h['pp'] = lambda v: fn_(v)
        elif nm == 'pchipinterp':
            fn_ = _ip.PchipInterpolator(xs, ys); h['pp'] = lambda v: fn_(v)
        else:
            fn_ = _ip.CubicSpline(xs, ys); h['pp'] = lambda v: fn_(v)
        yhat = h['pp'](xv)
        h['beta'] = np.zeros(0); h['ci'] = np.zeros((2, 0)); p = 0
    elif info['linear']:
        k = len(info['coeffs']) - 1
        Xm = np.vander(xv, k + 1)
        beta, *_ = np.linalg.lstsq(Xm, yv, rcond=None)
        yhat = Xm @ beta
        p = k + 1
        res = yv - yhat
        s2 = res @ res / max(n - p, 1)
        cov = s2 * np.linalg.pinv(Xm.T @ Xm)
        h['beta'] = beta; h['cov'] = cov
    else:
        p = len(info['coeffs'])
        b0 = _flat(o['startpoint']).astype(float) if 'startpoint' in o else np.array(_fit_start(info, xv, yv), dtype=float)
        lo = _flat(o['lower']).astype(float) if 'lower' in o else -np.inf * np.ones(p)
        hi = _flat(o['upper']).astype(float) if 'upper' in o else np.inf * np.ones(p)
        b0 = np.clip(b0, lo + 1e-12 * np.isfinite(lo), hi - 1e-12 * np.isfinite(hi))
        fun = lambda b: _fit_model_value(info, b, xv) - yv
        method = 'trf' if (np.isfinite(lo).any() or np.isfinite(hi).any()) else 'lm'
        try:
            r = least_squares(fun, b0, bounds=(lo, hi) if method == 'trf' else (-np.inf, np.inf), method=method, xtol=1e-12, ftol=1e-12, max_nfev=4000)
        except Exception as ex:
            raise MError('fit failed: %s' % ex)
        beta = r.x
        yhat = _fit_model_value(info, beta, xv)
        J = r.jac
        res = yv - yhat
        s2 = res @ res / max(n - p, 1)
        cov = s2 * np.linalg.pinv(J.T @ J)
        h['beta'] = beta; h['cov'] = cov
    res = yv - yhat
    sse = float(res @ res)
    sst = float(np.sum((yv - yv.mean()) ** 2))
    dfe = n - p
    gof = MStruct({'sse': sse, 'rsquare': 1 - sse / sst if sst > 0 else np.nan, 'dfe': float(dfe),
                   'adjrsquare': 1 - (sse / max(dfe, 1)) / (sst / max(n - 1, 1)) if sst > 0 else np.nan, 'rmse': math.sqrt(sse / dfe) if dfe > 0 else np.nan})
    if not info.get('nonpar'):
        tq = _sp_stats().t.ppf(0.975, max(dfe, 1))
        se = np.sqrt(np.clip(np.diag(h['cov']), 0, None))
        h['ci'] = np.vstack([h['beta'] - tq * se, h['beta'] + tq * se])
        h['s2'] = sse / max(dfe, 1); h['dfe'] = dfe
    h['x'] = xv; h['y'] = yv
    F = MStruct({c: float(b) for c, b in zip(info['coeffs'], h['beta'])}, h)
    out = [F, gof, MStruct({'numobs': float(n), 'numparam': float(p), 'residuals': _r(res.reshape(-1, 1))})]
    return tuple(out[:nargout]) if nargout > 1 else F

def _is_cfit(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'cfit'

def _is_fittype(x):
    return type(x) is MStruct and type(x.h) is dict and x.h.get('model') == 'fittype'

@bi('coeffvalues')
def _b_coeffvalues(f, nargout=1):
    return _r(np.asarray(f.h['beta'], dtype=float).reshape(1, -1))

@bi('coeffnames')
def _b_coeffnames(f, nargout=1):
    return MCell(np.array(f.h['info']['coeffs'], dtype=object).reshape(-1, 1))

@bi('formula')
def _b_formula(f, nargout=1):
    return f.h['info']['expr']

@bi('confint')
def _b_confint(f, level=0.95, nargout=1):
    h = f.h
    if float(_f(level)) == 0.95:
        return _r(h['ci'])
    tq = _sp_stats().t.ppf(0.5 + float(_f(level)) / 2, max(h['dfe'], 1))
    se = np.sqrt(np.clip(np.diag(h['cov']), 0, None))
    return _r(np.vstack([h['beta'] - tq * se, h['beta'] + tq * se]))

@bi('predint')
def _b_predint(f, x, level=0.95, intopt='observation', *a, nargout=1):
    h = f.h
    xv = np.asarray(_n(x), dtype=float).ravel()
    info = h['info']
    beta = h['beta']; eps = 1e-6
    J = np.zeros((xv.size, beta.size))
    base = _fit_model_value(info, beta, xv)
    for j in range(beta.size):
        b2 = beta.copy(); d = eps * max(1, abs(beta[j])); b2[j] += d
        J[:, j] = (_fit_model_value(info, b2, xv) - base) / d
    var = np.einsum('ij,jk,ik->i', J, h['cov'], J)
    if _s(intopt).lower().startswith('obs'):
        var = var + h['s2']
    tq = _sp_stats().t.ppf(0.5 + float(_f(level)) / 2, max(h['dfe'], 1))
    out = np.column_stack([base - tq * np.sqrt(var), base + tq * np.sqrt(var)])
    return (_r(out), _r(base.reshape(-1, 1))) if nargout >= 2 else _r(out)

@bi('differentiate')
def _b_differentiate(f, x, nargout=1):
    xv = np.asarray(_n(x), dtype=float).ravel()
    d = 1e-6 * np.maximum(1, np.abs(xv))
    v = (np.asarray(_n(_cfit_value(f, xv + d)), float) - np.asarray(_n(_cfit_value(f, xv - d)), float)) / (2 * d)
    return _r(v.reshape(-1, 1))

@bi('integrate')
def _b_integrate(f, x, x0, nargout=1):
    from scipy.integrate import quad
    xv = np.asarray(_n(x), dtype=float).ravel()
    a0 = float(_f(x0))
    v = [quad(lambda t: float(_f(_cfit_value(f, t))), a0, xi)[0] for xi in xv]
    return _r(np.array(v).reshape(-1, 1))

_feval_cf0 = _BI.get('feval')
@bi('feval')
def _b_feval_cf(f, *a, nargout=1):
    if _is_cfit(f):
        return _cfit_value(f, a[0])
    return _feval_cf0(f, *a, nargout=nargout)

_idx_cf0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MStruct and type(A.h) is dict and A.h.get('model') == 'cfit' and not (callable(args) and type(args) is not list) and len(args) == 1:
        return _cfit_value(A, args[0])
    return _idx_cf0(A, args, nargout)

_plot_cf0 = _BI['plot']
@bi('plot')
def _b_plot_cf(*a, nargout=0):
    if a and _is_cfit(a[0]):
        f = a[0]; rest = list(a[1:])
        xs = np.asarray(_n(rest[0]), float).ravel() if len(rest) >= 2 and type(rest[0]) is not str else f.h['x']
        ys = np.asarray(_n(rest[1]), float).ravel() if len(rest) >= 2 and type(rest[1]) is not str else (f.h['y'] if not rest or type(rest[0]) is str else None)
        hold = _gca()['hold']
        if ys is not None:
            _plot_cf0(_r(xs.reshape(1, -1)), _r(ys.reshape(1, -1)), '.', 'MarkerSize', 12.0, 'Color', np.array([[0.0, 0.0, 0.7]]), 'DisplayName', 'data', nargout=0)
            _BI['hold']('on', nargout=0)
        g = np.linspace(xs.min(), xs.max(), 300)
        _plot_cf0(_r(g.reshape(1, -1)), _r(np.asarray(_n(_cfit_value(f, g)), float).reshape(1, -1)), '-r', 'LineWidth', 1.5, 'DisplayName', 'fitted curve', nargout=0)
        if not hold:
            _BI['hold']('off', nargout=0)
        _BI['legend']('show', nargout=0)
        return None
    return _plot_cf0(*a, nargout=nargout)

def _cfit_disp(name, f):
    h = f.h; info = h['info']
    lines = ['%s = ' % name, '', '     %s:' % info['title']]
    if info.get('nonpar'):
        lines += ['     %s(x) = %s' % (name, info['expr'])]
    else:
        lines += ['     %s(x) = %s' % (name, info['expr']), '     Coefficients (with 95% confidence bounds):']
        for c, b, lo, hi in zip(info['coeffs'], h['beta'], h['ci'][0], h['ci'][1]):
            lines.append('       %s = %12.4g  (%.4g, %.4g)' % (c.rjust(3), b, lo, hi))
    return '\n'.join(lines) + '\n\n'

_dispstr_cf0 = _dispstr
def _dispstr(name, x):
    if _is_cfit(x):
        return _cfit_disp(name, x)
    if _is_fittype(x):
        i = x.h['info']
        return '%s = \n\n     %s:\n     %s(%s) = %s\n\n' % (name, i['title'], name, ','.join(i['coeffs'] + [i['indep']]), i['expr'])
    return _dispstr_cf0(name, x)

_class_cf0 = _class
def _class(x):
    if _is_cfit(x):
        return 'cfit'
    if _is_fittype(x):
        return 'fittype'
    return _class_cf0(x)

# ---------------------------------------------------------------- numbers and text
@bi('dec2bin')
def _b_dec2bin(d, n=None, nargout=1):
    v = [int(x) for x in _flat(d)]
    w = max([len(bin(x)[2:]) for x in v] + [int(_f(n)) if n is not None else 1])
    s = [bin(x)[2:].zfill(w) for x in v]
    return s[0] if len(s) == 1 else MCell(np.array(s, dtype=object).reshape(-1, 1))

@bi('bin2dec')
def _b_bin2dec(s, nargout=1):
    if type(s) is MCell:
        return _r(np.array([float(int(_s(x).replace(' ', ''), 2)) for x in s.a.flat]).reshape(-1, 1))
    return float(int(_s(s).replace(' ', ''), 2))

@bi('dec2hex')
def _b_dec2hex(d, n=None, nargout=1):
    v = [int(x) for x in _flat(d)]
    w = max([len('%X' % x) for x in v] + [int(_f(n)) if n is not None else 1])
    s = [('%X' % x).zfill(w) for x in v]
    return s[0] if len(s) == 1 else MCell(np.array(s, dtype=object).reshape(-1, 1))

@bi('hex2dec')
def _b_hex2dec(s, nargout=1):
    if type(s) is MCell:
        return _r(np.array([float(int(_s(x), 16)) for x in s.a.flat]).reshape(-1, 1))
    return float(int(_s(s), 16))

@bi('dec2base')
def _b_dec2base(d, base, n=None, nargout=1):
    b = int(_f(base)); digs = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    def conv(x):
        x = int(x)
        if x == 0:
            return '0'
        out = ''
        while x:
            out = digs[x % b] + out; x //= b
        return out
    s = [conv(x) for x in _flat(d)]
    w = max([len(t) for t in s] + [int(_f(n)) if n is not None else 1])
    s = [t.zfill(w) for t in s]
    return s[0] if len(s) == 1 else MCell(np.array(s, dtype=object).reshape(-1, 1))

@bi('base2dec')
def _b_base2dec(s, base, nargout=1):
    return float(int(_s(s), int(_f(base))))

def _cfrac(x, tol):
    # continued fraction expansion as MATLAB's rat: terms rounded to nearest integer
    terms = []
    y = x
    p0, p1, q0, q1 = 1, 0, 0, 1
    for _ in range(20):
        a = int(np.round(y)) if np.isfinite(y) else 0
        terms.append(a)
        p0, p1 = a * p0 + p1, p0
        q0, q1 = a * q0 + q1, q0
        if abs(x - p0 / q0) <= tol or y == a:
            break
        y = 1.0 / (y - a)
    return terms, p0, q0

@bi('rat')
def _b_rat(x, tol=None, nargout=1):
    from fractions import Fraction
    v = _flat(x).astype(float)
    t = 1e-6 * np.linalg.norm(v, 1) if tol is None else float(_f(tol))
    if nargout <= 1:
        outs = []
        for a in v:
            terms, _, _ = _cfrac(a, t)
            s_ = str(terms[-1])
            for k in reversed(terms[:-1]):
                s_ = '%d + 1/(%s)' % (k, s_) if s_ != str(terms[-1]) or len(terms) > 2 and False else '%d + 1/%s' % (k, s_) if not s_.startswith('-') else '%d + 1/(%s)' % (k, s_)
            outs.append(s_)
        return outs[0] if len(outs) == 1 else MCell(np.array(outs, dtype=object).reshape(-1, 1))
    fr = [Fraction(float(a)).limit_denominator(int(max(1, 1 / max(t, 1e-15)))) for a in v]
    if nargout >= 2:
        A = np.asarray(_n(x), dtype=float)
        N = np.array([f.numerator for f in fr], dtype=float).reshape(A.shape if A.ndim else (1, 1), order='F')
        D = np.array([f.denominator for f in fr], dtype=float).reshape(A.shape if A.ndim else (1, 1), order='F')
        return _r(N), _r(D)
    return '  '.join(('%d' % f.numerator) if f.denominator == 1 else ('%d/%d' % (f.numerator, f.denominator)) for f in fr)

@bi('rats')
def _b_rats(x, strlen=13, nargout=1):
    from fractions import Fraction
    out = []
    for a in _flat(x).astype(float):
        f = Fraction(float(a)).limit_denominator(10 ** 5)
        t = ('%d' % f.numerator) if f.denominator == 1 else ('%d/%d' % (f.numerator, f.denominator))
        out.append(t.rjust(int(_f(strlen)) + 1))
    return ''.join(out)

@bi('strtok')
def _b_strtok(s, delim=None, nargout=1):
    t = _s(s)
    ds = _s(delim) if delim is not None else ' \t\n\x0b\x0c\r\x00'
    i = 0
    while i < len(t) and t[i] in ds:
        i += 1
    j = i
    while j < len(t) and t[j] not in ds:
        j += 1
    tok, rem = t[i:j], t[j:]
    return (tok, rem) if nargout >= 2 else tok

@bi('strjust')
def _b_strjust(s, how='right', nargout=1):
    t = _s(s); h = _s(how).lower(); n = len(t); core = t.strip(' ')
    return core.rjust(n) if h == 'right' else (core.ljust(n) if h == 'left' else core.center(n))

@bi('mat2cell')
def _b_mat2cell(A, *dims, nargout=1):
    X = A.a if type(A) is MCell else np.asarray(_n(A))
    if X.ndim < 2:
        X = X.reshape(1, -1)
    rs = [int(v) for v in _flat(dims[0])] if dims else [X.shape[0]]
    cs = [int(v) for v in _flat(dims[1])] if len(dims) > 1 else [X.shape[1]]
    if sum(rs) != X.shape[0] or sum(cs) != X.shape[1]:
        raise MError('Input arguments, D1 through D2, must sum to each dimension of the input matrix size.')
    out = np.empty((len(rs), len(cs)), dtype=object)
    r0 = 0
    for i, r in enumerate(rs):
        c0 = 0
        for j, c in enumerate(cs):
            blk = X[r0:r0 + r, c0:c0 + c]
            out[i, j] = MCell(blk.copy()) if type(A) is MCell else (_r(blk.copy()) if type(A) is not str else ''.join(blk.ravel()))
            c0 += c
        r0 += r
    return MCell(out)

@bi('textscan')
def _b_textscan(src, fmt='%f', *a, nargout=1):
    pos, o = _nv_opts(list(a))
    if type(src) in (float, int):
        fid = int(_f(src))
        ent = _FIDS.get(fid)
        if ent is None:
            raise MError('Invalid file identifier.')
        txt = ent['data'][ent['pos']:].decode('utf-8', errors='replace') if type(ent.get('data')) is bytes else str(ent.get('data', ''))
    else:
        txt = _s(src)
    delim = _s(o['delimiter']) if 'delimiter' in o else None
    hl = int(_f(o.get('headerlines', 0)))
    specs = re.findall(r'%(\*?)(\d*)(\.?\d*)([fdusqnc]|\[[^\]]*\])', _s(fmt))
    lines = txt.splitlines()[hl:]
    toks = []
    for ln in lines:
        if not ln.strip():
            continue
        toks.extend([t.strip() for t in (ln.split(delim) if delim else ln.split())])
    k = len(specs)
    cols = [[] for _ in range(k)]
    for i, t in enumerate(toks):
        j = i % k
        sk, _, _, ty = specs[j]
        if ty in ('f', 'd', 'u', 'n'):
            try:
                cols[j].append(float(t))
            except ValueError:
                cols[j].append(np.nan)
        else:
            cols[j].append(t.strip('"') if ty == 'q' else t)
    out = []
    for j, (sk, _, _, ty) in enumerate(specs):
        if sk:
            continue
        if ty in ('f', 'd', 'u', 'n'):
            out.append(_r(np.array(cols[j], dtype=float).reshape(-1, 1)))
        else:
            out.append(MCell(np.array(cols[j], dtype=object).reshape(-1, 1)))
    c = np.empty((1, len(out)), dtype=object)
    for i, v in enumerate(out):
        c[0, i] = v
    return MCell(c)

@bi('eomday')
def _b_eomday(y, m, nargout=1):
    import calendar as _cal
    Y = _flat(y).astype(int); M_ = _flat(m).astype(int)
    Y, M_ = np.broadcast_arrays(Y, M_)
    r = np.array([_cal.monthrange(int(a), int(b))[1] for a, b in zip(Y.ravel(), M_.ravel())], dtype=float)
    return _r(r.reshape(np.asarray(_n(y)).shape if np.asarray(_n(y)).size == r.size else (1, -1)))

@bi('date')
def _b_date(nargout=1):
    return time.strftime('%d-%b-%Y')

@bi('calendar')
def _b_calendar(*a, nargout=0):
    import calendar as _cal
    t = time.localtime()
    y = int(_f(a[0])) if a else t.tm_year
    m = int(_f(a[1])) if len(a) > 1 else t.tm_mon
    weeks = _cal.Calendar(6).monthdayscalendar(y, m)
    while len(weeks) < 6:
        weeks.append([0] * 7)
    if nargout:
        return _r(np.array(weeks, dtype=float))
    _out('                   %s\n     S     M    Tu     W    Th     F     S\n' % time.strftime('%b %Y', time.struct_time((y, m, 1, 0, 0, 0, 0, 1, -1))))
    for w in weeks:
        _out(''.join(('%6d' % d) for d in w) + '\n')
    return None

# ---------------------------------------------------------------- files (virtual folder)
_FS_DEL = set()
def _fs_names():
    return sorted(_FS.keys())

def _wild(pat):
    return re.compile('^' + re.escape(pat).replace('\\*', '.*').replace('\\?', '.') + '$')

@bi('dir', 'ls')
def _b_dir(name='.', nargout=0):
    pat = _s(name).strip().rstrip('/')
    names = _fs_names()
    if pat in ('', '.'):
        sel = [n for n in names if '/' not in n]
        folders = sorted(set(n.split('/')[0] for n in names if '/' in n))
        prefix = ''
    elif any(c in pat for c in '*?'):
        rx = _wild(pat)
        sel = [n for n in names if rx.match(n)]; folders = []; prefix = ''
    else:
        prefix = pat + '/'
        sel = [n for n in names if n.startswith(prefix) and '/' not in n[len(prefix):]]
        folders = sorted(set(n[len(prefix):].split('/')[0] for n in names if n.startswith(prefix) and '/' in n[len(prefix):]))
        if not sel and not folders and pat in _FS:
            sel = [pat]; prefix = ''
    entries = [(f, True, 0) for f in folders] + [(n, False, len(_FS[n])) for n in sel]
    if nargout == 0:
        items = [('%s' % e[0].split('/')[-1]) for e in entries]
        _out(('\n' + '  '.join(items) + '\n\n') if items else '\n')
        return None
    rows = []
    today = time.strftime('%d-%b-%Y %H:%M:%S')
    for nm, isd, b in entries:
        rows.append(MStruct({'name': nm.split('/')[-1], 'folder': '/EconLab Drive' + ('/' + prefix.rstrip('/') if prefix else ''), 'date': today,
                             'bytes': float(b), 'isdir': isd, 'datenum': 739000.0}))
    if not rows:
        return MStructArr(np.empty((0, 1), dtype=object), ['name', 'folder', 'date', 'bytes', 'isdir', 'datenum'])
    if len(rows) == 1:
        return rows[0]
    return MStructArr(np.array(rows, dtype=object).reshape(-1, 1), ['name', 'folder', 'date', 'bytes', 'isdir', 'datenum'])

@bi('mkdir')
def _b_mkdir(*a, nargout=0):
    return (True, '', '') if nargout >= 2 else (True if nargout else None)

@bi('copyfile')
def _b_copyfile(src, dst, *a, nargout=0):
    s_, d = _s(src), _s(dst).rstrip('/')
    if s_ not in _FS:
        raise MError("No matching files named '%s' were found." % s_)
    target = d + '/' + s_.split('/')[-1] if (d in ('.', '') or any(n.startswith(d + '/') for n in _FS)) and not d.endswith(('.m', '.csv', '.txt', '.mat', '.json', '.dat', '.mod')) else d
    if target.startswith('./'):
        target = target[2:]
    _FS[target] = _FS[s_]
    _FS_DIRTY.add(target)
    return True if nargout else None

@bi('movefile')
def _b_movefile(src, dst, *a, nargout=0):
    s_ = _s(src)
    _b_copyfile(src, dst)
    d = _s(dst).rstrip('/')
    target = d if d in _FS else d + '/' + s_.split('/')[-1]
    if target != s_:
        _FS.pop(s_, None); _FS_DEL.add(s_); _FS_DIRTY.discard(s_)
    return True if nargout else None

_delete_fs0 = _BI.get('delete')
@bi('delete')
def _b_delete_fs(*a, nargout=0):
    if a and type(a[0]) is str:
        for nm in a:
            pat = _s(nm)
            rx = _wild(pat)
            hit = [n for n in list(_FS) if rx.match(n)]
            if not hit and '*' not in pat:
                _warn("File '%s' not found." % pat)
            for n in hit:
                _FS.pop(n, None); _FS_DEL.add(n); _FS_DIRTY.discard(n)
        return None
    return _delete_fs0(*a, nargout=nargout) if _delete_fs0 else None

@bi('tempname')
def _b_tempname(*a, nargout=1):
    return 'tp' + ''.join('%x' % _R.rs.randint(16) for _ in range(12))

@bi('tempdir')
def _b_tempdir(nargout=1):
    return '/tmp/'

@bi('what')
def _b_what(*a, nargout=0):
    ms = [n for n in _fs_names() if n.endswith('.m') and '/' not in n]
    mats = [n for n in _fs_names() if n.endswith('.mat') and '/' not in n]
    if nargout:
        return MStruct({'path': '/EconLab Drive', 'm': MCell(np.array(ms, dtype=object).reshape(-1, 1)), 'mat': MCell(np.array(mats, dtype=object).reshape(-1, 1))})
    _out('\nMATLAB Code files in the current folder /EconLab Drive\n\n' + '  '.join(m[:-2] for m in ms) + '\n\n')
    return None

_fs_dirty_json_tb0 = fs_dirty_json
def fs_dirty_json():
    d = json.loads(_fs_dirty_json_tb0())
    if _FS_DEL:
        d['\u0000del'] = sorted(_FS_DEL)
        _FS_DEL.clear()
    return json.dumps(d)

# ---------------------------------------------------------------- plots
@bi('polarplot', 'polar')
def _b_polarplot(th, r=None, *a, nargout=0):
    if r is None or type(r) is str:
        R_ = np.asarray(_n(th), float); T = np.linspace(0, 2 * np.pi, R_.size)
        rest = ([r] if type(r) is str else []) + list(a)
    else:
        T = np.asarray(_n(th), float); R_ = np.asarray(_n(r), float); rest = list(a)
    X, Y = R_ * np.cos(T), R_ * np.sin(T)
    rmax = float(np.nanmax(np.abs(R_))) if R_.size else 1
    hold = _gca()['hold']
    if not hold:
        _BI['cla'](nargout=0)
    _BI['hold']('on', nargout=0)
    g = np.linspace(0, 2 * np.pi, 200)
    grey = np.array([[0.85, 0.85, 0.85]])
    for k in (0.25, 0.5, 0.75, 1.0):
        _BI['plot'](_r((k * rmax * np.cos(g)).reshape(1, -1)), _r((k * rmax * np.sin(g)).reshape(1, -1)), '-', 'Color', grey, 'HandleVisibility', 'off', nargout=0)
    for ang in range(0, 360, 30):
        a_ = math.radians(ang)
        _BI['plot'](_r(np.array([[0, rmax * math.cos(a_)]])), _r(np.array([[0, rmax * math.sin(a_)]])), '-', 'Color', grey, 'HandleVisibility', 'off', nargout=0)
        _BI['text'](1.08 * rmax * math.cos(a_), 1.08 * rmax * math.sin(a_), '%d°' % ang, 'HorizontalAlignment', 'center', 'FontSize', 8.0, nargout=0)
    _BI['plot'](_r(X.reshape(1, -1)), _r(Y.reshape(1, -1)), *rest, nargout=0)
    if not hold:
        _BI['hold']('off', nargout=0)
    _BI['axis']('equal', nargout=0); _BI['axis']('off', nargout=0)
    return None

@bi('bar3')
def _b_bar3(*a, nargout=0):
    Z = np.asarray(_n(a[-1] if len(a) and type(a[-1]) is not str else a[0]), float)
    if Z.ndim == 1 or Z.shape[0] == 1:
        Z = Z.reshape(-1, 1)
    m, n = Z.shape
    w = 0.4
    for j in range(n):
        for i in range(m):
            x0, y0, h = j + 1, i + 1, Z[i, j]
            xs = np.array([[x0 - w, x0 + w, x0 + w, x0 - w, x0 - w]])
            ys = np.array([[y0 - w, y0 - w, y0 + w, y0 + w, y0 - w]])
            _BI['plot3'](_r(np.hstack([xs, xs]).reshape(1, -1)), _r(np.hstack([ys, ys]).reshape(1, -1)), _r(np.hstack([np.zeros((1, 5)), np.full((1, 5), h)]).reshape(1, -1)), '-', 'Color', np.array([[0, 0.447, 0.741]]), nargout=0)
            _BI['hold']('on', nargout=0)
            for k in range(4):
                _BI['plot3'](_r(np.array([[xs[0, k], xs[0, k]]])), _r(np.array([[ys[0, k], ys[0, k]]])), _r(np.array([[0, h]])), '-', 'Color', np.array([[0, 0.447, 0.741]]), nargout=0)
    _BI['hold']('off', nargout=0)
    _BI['view'](3.0, nargout=0)
    return None

@bi('pie3')
def _b_pie3(x, *a, nargout=0):
    return _BI['pie'](x, *a, nargout=nargout)

@bi('boxchart')
def _b_boxchart(*a, nargout=0):
    if len(a) >= 2 and type(a[1]) is not str and np.asarray(_n(a[0])).size == np.asarray(_n(a[1])).size and np.asarray(_n(a[0])).ndim and np.asarray(_n(a[1])).size > 1:
        return _BI['boxplot'](a[1], a[0], nargout=0)
    return _BI['boxplot'](a[0], nargout=0)

@bi('swarmchart')
def _b_swarmchart(x, y, *a, nargout=0):
    X = np.asarray(_n(x), float).ravel(); Y = np.asarray(_n(y), float).ravel()
    J = X + (_R.rs.random_sample(X.size) - 0.5) * 0.5
    return _BI['scatter'](_r(J.reshape(1, -1)), _r(Y.reshape(1, -1)), *a, nargout=nargout)

@bi('bubblechart')
def _b_bubblechart(x, y, sz, *a, nargout=0):
    S = np.asarray(_n(sz), float).ravel()
    area = 20 + 600 * (S - S.min()) / (S.max() - S.min() if S.max() > S.min() else 1)
    return _BI['scatter'](x, y, _r(area.reshape(1, -1)), *a, nargout=nargout)

@bi('imshow')
def _b_imshow(I, *a, nargout=0):
    X = np.asarray(_n(I), float)
    _BI['imagesc'](_r(X), nargout=0)
    if X.ndim == 2:
        _BI['colormap']('gray', nargout=0)
    _BI['axis']('image', nargout=0); _BI['axis']('off', nargout=0)
    return None

@bi('fill3')
def _b_fill3(x, y, z, c=None, *a, nargout=0):
    X = np.asarray(_n(x), float).ravel(); Y = np.asarray(_n(y), float).ravel(); Z = np.asarray(_n(z), float).ravel()
    X, Y, Z = np.append(X, X[0]), np.append(Y, Y[0]), np.append(Z, Z[0])
    return _BI['plot3'](_r(X.reshape(1, -1)), _r(Y.reshape(1, -1)), _r(Z.reshape(1, -1)), '-', nargout=nargout)

@bi('fsurf', 'ezsurf', 'fmesh')
def _b_fsurf(f, lims=None, *a, nargout=0):
    L = _flat(lims).astype(float) if lims is not None and type(lims) is not str else np.array([-5, 5, -5, 5.0])
    if L.size == 2:
        L = np.concatenate([L, L])
    xs = np.linspace(L[0], L[1], 35); ys = np.linspace(L[2], L[3], 35)
    Xg, Yg = np.meshgrid(xs, ys)
    Z = np.asarray(_n(_callf(f, _r(Xg), _r(Yg))), float) * np.ones_like(Xg)
    return _BI['surf'](_r(Xg), _r(Yg), _r(Z), nargout=nargout)

# ---------------------------------------------------------------- signal processing
@bi('periodogram')
def _b_periodogram(x, window=None, nfft=None, fs=None, *a, nargout=0):
    import scipy.signal as sg
    xv = np.asarray(_n(x), float).ravel()
    F = 2 * np.pi if fs is None or (type(fs) is np.ndarray and fs.size == 0) else float(_f(fs))
    win = 'boxcar' if window is None or (type(window) is np.ndarray and window.size == 0) else np.asarray(_n(window), float).ravel()
    n_ = None if nfft is None or (type(nfft) is np.ndarray and nfft.size == 0) else int(_f(nfft))
    f, P = sg.periodogram(xv, fs=F, window=win, nfft=n_, detrend=False, scaling='density')
    if nargout:
        return (_r(P.reshape(-1, 1)), _r(f.reshape(-1, 1))) if nargout >= 2 else _r(P.reshape(-1, 1))
    _BI['plot'](_r(f.reshape(1, -1)), _r((10 * np.log10(P + 1e-300)).reshape(1, -1)), nargout=0)
    _BI['grid']('on', nargout=0); _BI['title']('Periodogram Power Spectral Density Estimate', nargout=0)
    _BI['xlabel']('Normalized Frequency (\\times\\pi rad/sample)' if fs is None else 'Frequency (Hz)', nargout=0); _BI['ylabel']('Power/frequency (dB)', nargout=0)
    return None

@bi('pwelch')
def _b_pwelch(x, window=None, noverlap=None, nfft=None, fs=None, *a, nargout=0):
    import scipy.signal as sg
    xv = np.asarray(_n(x), float).ravel()
    F = 2 * np.pi if fs is None or (type(fs) is np.ndarray and fs.size == 0) else float(_f(fs))
    if window is None or (type(window) is np.ndarray and window.size == 0):
        nper = max(8, xv.size // 4.5)
        win = sg.get_window('hamming', int(nper))
    elif np.asarray(_n(window)).size == 1:
        win = sg.get_window('hamming', int(_f(window)))
    else:
        win = np.asarray(_n(window), float).ravel()
    nov = None if noverlap is None or (type(noverlap) is np.ndarray and noverlap.size == 0) else int(_f(noverlap))
    n_ = None if nfft is None or (type(nfft) is np.ndarray and nfft.size == 0) else int(_f(nfft))
    f, P = sg.welch(xv, fs=F, window=win, noverlap=nov, nfft=n_, detrend=False)
    if nargout:
        return (_r(P.reshape(-1, 1)), _r(f.reshape(-1, 1))) if nargout >= 2 else _r(P.reshape(-1, 1))
    _BI['plot'](_r(f.reshape(1, -1)), _r((10 * np.log10(P + 1e-300)).reshape(1, -1)), nargout=0)
    _BI['grid']('on', nargout=0); _BI['title']('Welch Power Spectral Density Estimate', nargout=0)
    return None

@bi('xcorr', 'xcov')
def _b_xcorr(x, y=None, *a, nargout=1):
    rest = list(a)
    if type(y) is str or (y is not None and np.asarray(_n(y)).size == 1 and type(y) is not np.ndarray):
        rest = [y] + rest; y = None
    xv = np.asarray(_n(x), float).ravel()
    yv = xv if y is None else np.asarray(_n(y), float).ravel()
    maxlag = None; scale = 'none'
    for v in rest:
        if type(v) is str:
            scale = _s(v).lower()
        elif v is not None:
            maxlag = int(_f(v))
    n = max(xv.size, yv.size)
    xp = np.zeros(n); xp[:xv.size] = xv
    yp = np.zeros(n); yp[:yv.size] = yv
    full = np.correlate(xp, yp, mode='full')        # lags -(n-1)..(n-1)
    lags = np.arange(-(n - 1), n)
    if scale == 'biased':
        full = full / n
    elif scale == 'unbiased':
        full = full / (n - np.abs(lags))
    elif scale in ('coeff', 'normalized'):
        full = full / math.sqrt(np.sum(xv ** 2) * np.sum(yv ** 2))
    m = n - 1 if maxlag is None else maxlag
    keep = np.abs(lags) <= m
    r = full[keep]; L = lags[keep]
    shape = (-1, 1) if np.asarray(_n(x)).ndim == 2 and np.asarray(_n(x)).shape[1] == 1 else (1, -1)
    return (_r(r.reshape(shape)), _r(L.astype(float).reshape(shape))) if nargout >= 2 else _r(r.reshape(shape))

@bi('crosscorr')
def _b_crosscorr(x, y, *a, nargout=0):
    _, o = _nv_opts(list(a))
    L = int(_f(o.get('numlags', 20)))
    xv = np.asarray(_n(x), float).ravel(); yv = np.asarray(_n(y), float).ravel()
    xv = xv - xv.mean(); yv = yv - yv.mean(); n = xv.size
    d = math.sqrt((xv @ xv) * (yv @ yv))
    lags = np.arange(-L, L + 1)
    r = np.array([(np.sum(xv[max(0, -k):n - max(0, k)] * yv[max(0, k):n - max(0, -k)]) / d) for k in lags])
    b = 2 / math.sqrt(n)
    if nargout:
        out = [_r(r.reshape(-1, 1)), _r(lags.astype(float).reshape(-1, 1)), _r(np.array([[b], [-b]]))]
        return tuple(out[:nargout]) if nargout > 1 else out[0]
    _BI['stem'](_r(lags.astype(float).reshape(1, -1)), _r(r.reshape(1, -1)), 'filled', nargout=0)
    _BI['hold']('on', nargout=0)
    _BI['yline'](b, '--r', nargout=0); _BI['yline'](-b, '--r', nargout=0)
    _BI['hold']('off', nargout=0); _BI['title']('Sample Cross Correlation Function', nargout=0); _BI['xlabel']('Lag', nargout=0)
    return None

@bi('conv2')
def _b_conv2(*a, nargout=1):
    import scipy.signal as sg
    shape = 'full'
    args = [x for x in a if type(x) is not str]
    for x in a:
        if type(x) is str:
            shape = _s(x).lower()
    if len(args) == 3:
        u, v, A = [np.asarray(_n(x), float) for x in args]
        r = sg.convolve2d(sg.convolve2d(A, u.reshape(-1, 1), mode='full'), v.reshape(1, -1), mode='full')
        if shape == 'same':
            r0, c0 = int(math.ceil((u.size - 1) / 2)), int(math.ceil((v.size - 1) / 2))
            r = r[r0:r0 + A.shape[0], c0:c0 + A.shape[1]]
        return _r(r)
    A, B = [np.atleast_2d(np.asarray(_n(x), float)) for x in args]
    if shape == 'same':
        full = sg.convolve2d(A, B, mode='full')
        r0, c0 = int(math.ceil((B.shape[0] - 1) / 2)), int(math.ceil((B.shape[1] - 1) / 2))
        return _r(full[r0:r0 + A.shape[0], c0:c0 + A.shape[1]])
    return _r(sg.convolve2d(A, B, mode=shape))

@bi('filter2')
def _b_filter2(b, x, shape='same', nargout=1):
    B = np.atleast_2d(np.asarray(_n(b), float))
    return _b_conv2(x, _r(np.rot90(B, 2)), shape)

@bi('moment')
def _b_moment(x, order, *a, nargout=1):
    X = np.asarray(_n(x), float)
    if X.ndim == 2 and X.shape[0] == 1:
        X = X.reshape(-1, 1)
    k = int(_f(order))
    r = np.mean((X - X.mean(axis=0)) ** k, axis=0)
    return _r(r.reshape(1, -1))

# ---------------------------------------------------------------- special functions
def _spf(name, fn):
    def f(nu, x, *a, nargout=1):
        X = np.asarray(_n(x), dtype=complex if np.iscomplexobj(_n(x)) else float)
        r = fn(np.asarray(_n(nu), float), X)
        return _r(np.asarray(r))
    _BI[name] = f
def _sp_special():
    import scipy.special as sps
    return sps
_spf('besselj', lambda n, x: _sp_special().jv(n, x))
_spf('bessely', lambda n, x: _sp_special().yv(n, x))
_spf('besseli', lambda n, x: _sp_special().iv(n, x))
_spf('besselk', lambda n, x: _sp_special().kv(n, x))
_spf('besselh', lambda n, x: _sp_special().hankel1(n, x))
_spf('airy', lambda k, x: _sp_special().airy(x)[int(k.ravel()[0]) if k.size else 0])

@bi('legendre')
def _b_legendre(n, x, *a, nargout=1):
    N = int(_f(n)); X = np.asarray(_n(x), float).ravel()
    sps = _sp_special()
    out = np.vstack([sps.lpmv(m, N, X) * (1 if True else 1) for m in range(N + 1)])
    return _r(out)

@bi('expint')
def _b_expint(x, nargout=1):
    return _r(np.asarray(_sp_special().exp1(np.asarray(_n(x), float))))

@bi('psi')
def _b_psi(*a, nargout=1):
    sps = _sp_special()
    if len(a) == 1:
        return _r(np.asarray(sps.digamma(np.asarray(_n(a[0]), float))))
    return _r(np.asarray(sps.polygamma(int(_f(a[0])), np.asarray(_n(a[1]), float))))

# ---------------------------------------------------------------- argument validators
def _mustbe(name, test, msg):
    def f(*a, nargout=0):
        x = a[0]
        if not test(x, *a[1:]):
            raise MError(msg)
        return None
    _BI[name] = f
def _numv(x):
    return np.asarray(_n(x), dtype=float) if type(x) not in (str, MCell, MStruct) else None
_mustbe('mustBePositive', lambda x: _numv(x) is not None and np.all(_numv(x) > 0), 'Value must be positive.')
_mustbe('mustBeNonnegative', lambda x: _numv(x) is not None and np.all(_numv(x) >= 0), 'Value must be nonnegative.')
_mustbe('mustBeNegative', lambda x: _numv(x) is not None and np.all(_numv(x) < 0), 'Value must be negative.')
_mustbe('mustBeNonpositive', lambda x: _numv(x) is not None and np.all(_numv(x) <= 0), 'Value must be nonpositive.')
_mustbe('mustBeNonzero', lambda x: _numv(x) is not None and np.all(_numv(x) != 0), 'Value must not be zero.')
_mustbe('mustBeInteger', lambda x: _numv(x) is not None and np.all(np.mod(_numv(x), 1) == 0), 'Value must be integer.')
_mustbe('mustBeNumeric', lambda x: type(x) in (float, int, bool, complex) or (type(x) is np.ndarray and x.dtype.kind in 'fiuc') or type(x).__name__ == 'MInt', 'Value must be numeric.')
_mustbe('mustBeFinite', lambda x: _numv(x) is not None and np.all(np.isfinite(_numv(x))), 'Value must be finite.')
_mustbe('mustBeReal', lambda x: not np.iscomplexobj(_n(x)), 'Value must be real.')
_mustbe('mustBeNonempty', lambda x: _numel(x) > 0, 'Value must not be empty.')
_mustbe('mustBeVector', lambda x: len([d for d in _shape(x) if d != 1]) <= 1, 'Value must be a vector.')
_mustbe('mustBeScalarOrEmpty', lambda x: _numel(x) <= 1, 'Value must be a scalar or empty.')
_mustbe('mustBeText', lambda x: type(x) is str or type(x).__name__ == 'MStr' or (type(x) is MCell and all(type(v) is str for v in x.a.flat)), 'Value must be text.')
_mustbe('mustBeTextScalar', lambda x: type(x) is str or (type(x).__name__ == 'MStr' and x.a.size == 1), 'Value must be a single piece of text.')
_mustbe('mustBeFile', lambda x: _s(x) in _FS, 'The following files do not exist: %s' % '?')
_mustbe('mustBeMember', lambda x, s: bool(_t(_BI['ismember'](x, s))), 'Value must be a member of the specified set.')
_mustbe('mustBeInRange', lambda x, lo, hi, *a: np.all((_numv(x) >= _f(lo)) & (_numv(x) <= _f(hi))), 'Value must be in the specified range.')
_mustbe('mustBeGreaterThan', lambda x, c: np.all(_numv(x) > _f(c)), 'Value must be greater than the bound.')
_mustbe('mustBeGreaterThanOrEqual', lambda x, c: np.all(_numv(x) >= _f(c)), 'Value must be greater than or equal to the bound.')
_mustbe('mustBeLessThan', lambda x, c: np.all(_numv(x) < _f(c)), 'Value must be less than the bound.')
_mustbe('mustBeLessThanOrEqual', lambda x, c: np.all(_numv(x) <= _f(c)), 'Value must be less than or equal to the bound.')

# ---------------------------------------------------------------- linear algebra extras
@bi('hess')
def _b_hess(A, nargout=1):
    from scipy.linalg import hessenberg
    if nargout >= 2:
        H, P = hessenberg(np.asarray(_n(A), float), calc_q=True)
        return _r(P), _r(H)
    return _r(hessenberg(np.asarray(_n(A), float)))

@bi('funm')
def _b_funm(A, f, nargout=1):
    from scipy.linalg import funm
    fn = lambda v: np.asarray(_n(_callf(f, _r(np.asarray(v)))), dtype=complex)
    return _r(np.real_if_close(funm(np.asarray(_n(A), float), fn)))

@bi('normest')
def _b_normest(A, tol=None, nargout=1):
    return float(np.linalg.norm(np.asarray(_n(A), float), 2))

@bi('griddata')
def _b_griddata(x, y, v, xq, yq, method='linear', nargout=1):
    from scipy.interpolate import griddata as gd
    P = np.column_stack([np.asarray(_n(x), float).ravel(), np.asarray(_n(y), float).ravel()])
    XQ, YQ = np.asarray(_n(xq), float), np.asarray(_n(yq), float)
    XQ, YQ = np.broadcast_arrays(XQ, YQ)
    m = _s(method).lower()
    m = {'v4': 'cubic', 'natural': 'linear'}.get(m, m)
    r = gd(P, np.asarray(_n(v), float).ravel(), (XQ, YQ), method=m)
    return _r(np.asarray(r))

# ---------------------------------------------------------------- grouping
@bi('findgroups')
def _b_findgroups(*a, nargout=1):
    keys = []
    for g in a:
        if type(g) is MCell:
            keys.append([str(v) for v in g.a.ravel(order='F')])
        elif type(g).__name__ == 'MStr':
            keys.append(['' if v is None else v for v in g.a.ravel(order='F')])
        else:
            keys.append([float(v) for v in _flat(g)])
    tup = list(zip(*keys))
    uniq = sorted(set(tup), key=lambda t: tuple((0, v) if type(v) is float else (1, v) for v in t))
    idx = {u: i + 1 for i, u in enumerate(uniq)}
    G = np.array([float(idx[t]) for t in tup]).reshape(-1, 1)
    outs = [_r(G)]
    for j in range(len(keys)):
        col = [u[j] for u in uniq]
        outs.append(_r(np.array(col, dtype=float).reshape(-1, 1)) if type(col[0]) is float else MCell(np.array(col, dtype=object).reshape(-1, 1)))
    return tuple(outs[:nargout]) if nargout > 1 else outs[0]

@bi('splitapply')
def _b_splitapply(f, *a, nargout=1):
    G = _flat(a[-1]).astype(int)
    data = a[:-1]
    res = []
    for g in range(1, G.max() + 1):
        sel = np.where(G == g)[0]
        args = [_take_rows(d, sel) for d in data]
        res.append(_callf(f, *args))
    if all(type(r) in (float, int, bool) or (type(r) is np.ndarray and r.size == 1) for r in res):
        return _r(np.array([float(_f(r)) for r in res]).reshape(-1, 1))
    try:
        return _r(np.vstack([np.asarray(_n(r), float).reshape(1, -1) for r in res]))
    except Exception:
        c = np.empty((len(res), 1), dtype=object)
        for i, r in enumerate(res):
            c[i, 0] = r
        return MCell(c)

@bi('histcounts2')
def _b_histcounts2(x, y, *a, nargout=1):
    X = np.asarray(_n(x), float).ravel(); Y = np.asarray(_n(y), float).ravel()
    bins = 10
    if a and type(a[0]) is not str:
        v = np.asarray(_n(a[0]))
        bins = int(v.ravel()[0]) if v.size == 1 else [int(t) for t in v.ravel()]
        if len(a) > 1 and type(a[1]) is not str and np.asarray(_n(a[0])).size > 2:
            bins = [np.asarray(_n(a[0]), float).ravel(), np.asarray(_n(a[1]), float).ravel()]
    N, xe, ye = np.histogram2d(X, Y, bins=bins)
    out = [_r(N), _r(xe.reshape(1, -1)), _r(ye.reshape(1, -1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('histogram2')
def _b_histogram2(x, y, *a, nargout=0):
    N, xe, ye = _b_histcounts2(x, y, *a, nargout=3)
    xc = (np.asarray(_n(xe)).ravel()[:-1] + np.asarray(_n(xe)).ravel()[1:]) / 2
    yc = (np.asarray(_n(ye)).ravel()[:-1] + np.asarray(_n(ye)).ravel()[1:]) / 2
    _BI['imagesc'](_r(xc.reshape(1, -1)), _r(yc.reshape(1, -1)), _r(np.asarray(_n(N)).T), nargout=0)
    _BI['axis']('xy', nargout=0); _BI['colorbar'](nargout=0)
    return None

# ---------------------------------------------------------------- delay differential equations
@bi('dde23', 'ddesd')
def _b_dde23(ddefun, lags, history, tspan, *a, nargout=1):
    from scipy.integrate import solve_ivp
    L = np.sort(_flat(lags).astype(float))
    t0, tf = [float(v) for v in _flat(tspan)[[0, -1]]]
    if callable(history) or type(history).__name__ == 'MFunc':
        hfun = lambda t: np.asarray(_n(_callf(history, float(t))), float).ravel()
    elif type(history) is MStruct and 'x' in history.f:
        hx = np.asarray(_n(history.f['x']), float).ravel(); hy = np.asarray(_n(history.f['y']), float)
        hfun = lambda t: np.array([np.interp(t, hx, hy[k]) for k in range(hy.shape[0])])
    else:
        hv = np.asarray(_n(history), float).ravel()
        hfun = lambda t: hv
    T_all = [t0]; Y_all = [hfun(t0)]
    segs = []
    def past(t):
        if t <= t0:
            return hfun(t)
        for (ta, tb, sol) in reversed(segs):
            if ta - 1e-12 <= t <= tb + 1e-12:
                return sol(t)
        return segs[-1][2](segs[-1][1])
    def rhs(t, y):
        Z = np.column_stack([past(t - l) for l in L]) if L.size else np.zeros((y.size, 0))
        return np.asarray(_n(_callf(ddefun, float(t), _r(y.reshape(-1, 1)), _r(Z))), float).ravel()
    tcur, ycur = t0, Y_all[0]
    step = L.min() if L.size and L.min() > 0 else (tf - t0)
    while tcur < tf - 1e-12:
        tb = min(tcur + step, tf)
        r = solve_ivp(rhs, (tcur, tb), ycur, rtol=1e-6, atol=1e-8, dense_output=True)
        if not r.success:
            raise MError('dde23 failed: %s' % r.message)
        segs.append((tcur, tb, r.sol))
        T_all.extend(r.t[1:]); Y_all.extend(list(r.y[:, 1:].T))
        tcur, ycur = tb, r.y[:, -1]
    T = np.array(T_all); Y = np.array(Y_all).T
    sol = MStruct({'solver': 'dde23', 'x': _r(T.reshape(1, -1)), 'y': _r(Y), 'history': history, 'discont': _r(L.reshape(1, -1))},
                  {'model': 'ddesol', 'segs': segs, 'hist': hfun, 't0': t0})
    return sol

_deval_dde0 = _BI.get('deval')
@bi('deval')
def _b_deval_dde(sol, xint=None, idx=None, nargout=1):
    if type(sol) is MStruct and type(sol.h) is dict and sol.h.get('model') == 'ddesol':
        xs = np.asarray(_n(xint), float).ravel()
        out = []
        for t in xs:
            if t <= sol.h['t0']:
                out.append(sol.h['hist'](t)); continue
            for (ta, tb, s_) in sol.h['segs']:
                if ta - 1e-12 <= t <= tb + 1e-12:
                    out.append(s_(t)); break
            else:
                out.append(sol.h['segs'][-1][2](sol.h['segs'][-1][1]))
        Y = np.array(out).T
        if idx is not None:
            Y = Y[(_flat(idx).astype(int) - 1)]
        return _r(Y)
    return _deval_dde0(sol, xint, idx, nargout=nargout) if idx is not None else _deval_dde0(sol, xint, nargout=nargout)

_init_ns()

# ---------------------------------------------------------------- symbolic transforms
def _sym_var(e, default):
    sp = _sy()
    fs = sorted(e.free_symbols, key=lambda s_: s_.name)
    for nm in default:
        for s_ in fs:
            if s_.name == nm:
                return s_
    return fs[0] if fs else sp.Symbol(default[0])

def _symtrans(kind, f, *a):
    sp = _sy()
    M = _symm(f)
    ins = [] if kind == 'laplacian' else [_se(v) for v in a]
    out = []
    for e in M:
        if kind == 'laplace':
            t = ins[0] if ins else _sym_var(e, ['t'])
            s_ = ins[1] if len(ins) > 1 else sp.Symbol('s')
            r = sp.laplace_transform(e, t, s_, noconds=True)
        elif kind == 'ilaplace':
            s_ = ins[0] if ins else _sym_var(e, ['s'])
            t = ins[1] if len(ins) > 1 else sp.Symbol('t')
            r = sp.inverse_laplace_transform(e, s_, t)
            r = r.subs(sp.Heaviside(t), 1)
        elif kind == 'fourier':
            x = ins[0] if ins else _sym_var(e, ['x', 't'])
            w = ins[1] if len(ins) > 1 else sp.Symbol('w')
            r = sp.fourier_transform(e, x, w / (2 * sp.pi))       # MATLAB convention: F(w) = int f(x) exp(-i w x) dx
        elif kind == 'ifourier':
            w = ins[0] if ins else _sym_var(e, ['w'])
            x = ins[1] if len(ins) > 1 else sp.Symbol('x')
            r = sp.inverse_fourier_transform(e, w, x / (2 * sp.pi))
        elif kind == 'ztrans':
            n = ins[0] if ins else _sym_var(e, ['n'])
            z = ins[1] if len(ins) > 1 else sp.Symbol('z')
            k = sp.Symbol('k_', integer=True, nonnegative=True)
            r = sp.summation(e.subs(n, k) * z ** (-k), (k, 0, sp.oo))
            r = r.args[0][0] if isinstance(r, sp.Piecewise) else r
        elif kind == 'laplacian':
            vs = list(_symm(a[0])) if a else sorted(e.free_symbols, key=lambda s_: s_.name)
            r = sum(sp.diff(e, v, 2) for v in vs)
        else:
            raise MError(kind)
        out.append(sp.simplify(r))
    return _mk(sp.ImmutableMatrix(M.shape[0], M.shape[1], out))

for _stk in ('laplace', 'ilaplace', 'fourier', 'ifourier', 'ztrans', 'laplacian'):
    def _mksymtr(k):
        return lambda f, *a, nargout=1: _symtrans(k, f, *a)
    _BI[_stk] = _mksymtr(_stk)
_init_ns()

_ws_value_cf0 = _ws_value
def _ws_value(v):
    if _is_cfit(v) or _is_fittype(v):
        return '1×1 %s' % _class(v)
    return _ws_value_cf0(v)
_init_ns()
