
# =====================================================================================
# CONTROL SYSTEM TOOLBOX (subset): tf, zpk, ss, algebra (+ - * / ^, feedback, series, parallel),
# step, impulse, lsim, initial, bode, nyquist, margin, rlocus, pole, zero, dcgain, damp, stepinfo,
# c2d, d2c, ctrb, obsv, lqr, dlqr, care, dare, place, isstable, minreal
# Internally every system is state space (A, B, C, D, Ts); transfer-function and zero-pole-gain
# forms are kept for display. SISO algebra works on polynomials exactly.
# =====================================================================================
class MLTI(object):
    __slots__ = ('kind', 'num', 'den', 'A', 'B', 'C', 'D', 'Ts', 'var')
    def __init__(self, kind, Ts=0.0):
        self.kind = kind    # 'tf', 'ss', 'zpk'
        self.Ts = Ts
        self.num = self.den = None
        self.A = self.B = self.C = self.D = None
        self.var = 'z' if Ts else 's'

def _sig():
    import scipy.signal as ss_
    return ss_

def _poly(x):
    v = np.asarray(_n(x), dtype=float).ravel()
    v = np.trim_zeros(v, 'f')
    return v if v.size else np.zeros(1)

def _lti_tf(num, den, Ts=0.0):
    s = MLTI('tf', Ts)
    n, d = _poly(num), _poly(den)
    if not np.any(d):
        raise MError('The denominator of a transfer function cannot be zero.')
    lead = d[0]
    s.num, s.den = n / lead, d / lead
    return s

def _lti_ss(A, B, C, D, Ts=0.0):
    s = MLTI('ss', Ts)
    s.A, s.B, s.C, s.D = [np.atleast_2d(np.asarray(M_, dtype=float)) if np.asarray(M_).size else np.zeros((0, 0)) for M_ in (A, B, C, D)]
    n = s.A.shape[0]
    if s.B.size == 0: s.B = np.zeros((n, s.D.shape[1] if s.D.size else 1))
    if s.C.size == 0: s.C = np.zeros((s.D.shape[0] if s.D.size else 1, n))
    if s.D.size == 0: s.D = np.zeros((s.C.shape[0], s.B.shape[1]))
    return s

def _siso(s):
    if s.kind in ('tf', 'zpk'):
        return True
    return s.B.shape[1] == 1 and s.C.shape[0] == 1

def _as_tf(s):
    if s.kind in ('tf', 'zpk'):
        return s.num, s.den
    if not _siso(s):
        raise MError('This operation needs a single-input single-output system.')
    if s.A.size == 0:
        return np.array([float(s.D[0, 0])]), np.array([1.0])
    n, d = _sig().ss2tf(s.A, s.B, s.C, s.D)
    n = np.trim_zeros(np.where(np.abs(n[0]) < 1e-12, 0, n[0]), 'f')
    return (n if n.size else np.zeros(1)), d

def _as_ss(s):
    if s.kind == 'ss':
        return s.A, s.B, s.C, s.D
    if len(s.den) == 1:
        return np.zeros((0, 0)), np.zeros((0, 1)), np.zeros((1, 0)), np.array([[s.num[-1] / s.den[0] if len(s.num) == 1 else 0.0]])
    A, B, C, D = _sig().tf2ss(s.num, s.den)
    return A, B, C, D

def _to_lti(x, Ts=0.0):
    if type(x) is MLTI:
        return x
    v = np.asarray(_n(x), dtype=float)
    if v.size == 1:
        return _lti_tf([float(v.ravel()[0])], [1.0], Ts)
    return _lti_ss(np.zeros((0, 0)), np.zeros((0, v.shape[1])), np.zeros((v.shape[0], 0)), v, Ts)

def _ts_of(a, b):
    ta = a.Ts if type(a) is MLTI else None
    tb = b.Ts if type(b) is MLTI else None
    if ta is not None and tb is not None and ta != tb:
        raise MError('Sampling times must agree.')
    return ta if ta is not None else (tb or 0.0)

def _kind_of(a, b):
    ks = [x.kind for x in (a, b) if type(x) is MLTI]
    return 'ss' if 'ss' in ks else ('zpk' if 'zpk' in ks else 'tf')

def _finish(s, kind):
    if kind == 'zpk' and s.kind == 'tf':
        s.kind = 'zpk'
    if kind == 'ss' and s.kind != 'ss':
        A, B, C, D = _as_ss(s)
        return _lti_ss(A, B, C, D, s.Ts)
    return s

def _lti_mul(a, b):
    Ts = _ts_of(a, b); kind = _kind_of(a, b)
    a, b = _to_lti(a, Ts), _to_lti(b, Ts)
    if _siso(a) and _siso(b) and kind != 'ss':
        na, da = _as_tf(a); nb, db = _as_tf(b)
        return _finish(_lti_tf(np.polymul(na, nb), np.polymul(da, db), Ts), kind)
    # series in state space: y = a * b * u  (b first)
    A1, B1, C1, D1 = _as_ss(b); A2, B2, C2, D2 = _as_ss(a)
    n1, n2 = A1.shape[0], A2.shape[0]
    A = np.block([[A1, np.zeros((n1, n2))], [B2 @ C1, A2]])
    B = np.vstack([B1, B2 @ D1]); C = np.hstack([D2 @ C1, C2]); D = D2 @ D1
    return _lti_ss(A, B, C, D, Ts)

def _lti_add(a, b, sign=1.0):
    Ts = _ts_of(a, b); kind = _kind_of(a, b)
    a, b = _to_lti(a, Ts), _to_lti(b, Ts)
    if _siso(a) and _siso(b) and kind != 'ss':
        na, da = _as_tf(a); nb, db = _as_tf(b)
        num = np.polyadd(np.polymul(na, db), sign * np.polymul(nb, da))
        return _finish(_lti_tf(num, np.polymul(da, db), Ts), kind)
    A1, B1, C1, D1 = _as_ss(a); A2, B2, C2, D2 = _as_ss(b)
    n1, n2 = A1.shape[0], A2.shape[0]
    A = np.block([[A1, np.zeros((n1, n2))], [np.zeros((n2, n1)), A2]])
    return _lti_ss(A, np.vstack([B1, B2]), np.hstack([C1, sign * C2]), D1 + sign * D2, Ts)

def _lti_inv(a):
    n, d = _as_tf(a)
    return _finish(_lti_tf(d, n, a.Ts), a.kind)

def _lti_feedback(G, H=1.0, sign=-1.0):
    Ts = _ts_of(G, H); kind = _kind_of(G, H)
    G, H = _to_lti(G, Ts), _to_lti(H, Ts)
    if _siso(G) and _siso(H) and kind != 'ss':
        ng, dg = _as_tf(G); nh, dh = _as_tf(H)
        num = np.polymul(ng, dh)
        den = np.polyadd(np.polymul(dg, dh), -sign * np.polymul(ng, nh))
        return _finish(_lti_tf(num, den, Ts), kind)
    A1, B1, C1, D1 = _as_ss(G); A2, B2, C2, D2 = _as_ss(H)
    s_ = sign
    E = np.linalg.inv(np.eye(D2.shape[0]) - s_ * D2 @ D1)
    F = np.eye(D1.shape[0]) - s_ * D1 @ D2
    Fi = np.linalg.inv(F)
    A = np.block([[A1 + s_ * B1 @ E @ D2 @ C1, s_ * B1 @ E @ C2], [B2 @ Fi @ C1, A2 + s_ * B2 @ Fi @ D1 @ C2]])
    B = np.vstack([B1 @ E, B2 @ Fi @ D1])
    C = np.hstack([Fi @ C1, s_ * Fi @ D1 @ C2])
    D = Fi @ D1
    return _lti_ss(A, B, C, D, Ts)

def _lti_wrap(opname, fn):
    base = globals()[opname]
    def w(a, b):
        if type(a) is MLTI or type(b) is MLTI:
            return fn(a, b)
        return base(a, b)
    globals()[opname] = w

def _lti_pow(a, b):
    k = int(_f(b))
    if type(a) is not MLTI:
        raise MError('Exponent must be a scalar for LTI models.')
    if k == 0:
        return _to_lti(1.0, a.Ts)
    base = a if k > 0 else _lti_inv(a)
    r = base
    for _ in range(abs(k) - 1):
        r = _lti_mul(r, base)
    return r

_lti_wrap('_plus', lambda a, b: _lti_add(a, b))
_lti_wrap('_minus', lambda a, b: _lti_add(a, b, -1.0))
_lti_wrap('_mtimes', _lti_mul)
_lti_wrap('_times', _lti_mul)
_lti_wrap('_mrdiv', lambda a, b: _lti_mul(a, _lti_inv(_to_lti(b, a.Ts if type(a) is MLTI else 0.0))))
_lti_wrap('_rdiv', lambda a, b: _lti_mul(a, _lti_inv(_to_lti(b, a.Ts if type(a) is MLTI else 0.0))))
_lti_wrap('_mpow', _lti_pow)
_lti_wrap('_pow', _lti_pow)
_neg_lti0 = _neg
def _neg(a):
    if type(a) is MLTI:
        return _lti_mul(_to_lti(-1.0, a.Ts), a)
    return _neg_lti0(a)

# ---- constructors
def _ts_arg(a):
    for v in a:
        if type(v) in (float, int) or (type(v) is np.ndarray and v.size == 1):
            return float(_f(v))
    return 0.0

@bi('tf')
def _b_tf(*a, nargout=1):
    if a and type(a[0]) is str and a[0] in ('s', 'z'):
        Ts = float(_f(a[1])) if len(a) > 1 else (0.0 if a[0] == 's' else -1.0)
        return _lti_tf([1.0, 0.0], [1.0], Ts)
    if len(a) == 1 and type(a[0]) is MLTI:
        n, d = _as_tf(a[0]); return _lti_tf(n, d, a[0].Ts)
    if len(a) == 1:
        return _to_lti(a[0])
    if type(a[0]) is MCell:
        raise MError('MIMO transfer functions are not supported in this simulator: use ss.')
    Ts = _ts_arg(a[2:3]) if len(a) > 2 else 0.0
    return _lti_tf(a[0], a[1], Ts)

@bi('zpk')
def _b_zpk(*a, nargout=1):
    if a and type(a[0]) is str:
        s = _b_tf(*a); s.kind = 'zpk'; return s
    if len(a) == 1 and type(a[0]) is MLTI:
        n, d = _as_tf(a[0]); s = _lti_tf(n, d, a[0].Ts); s.kind = 'zpk'; return s
    z = _flat(a[0]).astype(complex) if np.asarray(_n(a[0])).size else np.array([])
    p = _flat(a[1]).astype(complex) if np.asarray(_n(a[1])).size else np.array([])
    k = float(_f(a[2])) if len(a) > 2 else 1.0
    Ts = float(_f(a[3])) if len(a) > 3 else 0.0
    s = _lti_tf(np.real_if_close(k * np.poly(z)) if z.size else [k], np.real_if_close(np.poly(p)) if p.size else [1.0], Ts)
    s.kind = 'zpk'
    return s

@bi('ss')
def _b_ss(*a, nargout=1):
    if len(a) == 1 and type(a[0]) is MLTI:
        A, B, C, D = _as_ss(a[0]); return _lti_ss(A, B, C, D, a[0].Ts)
    if len(a) == 1:
        return _to_lti(np.asarray(_n(a[0]), float).reshape(np.asarray(_n(a[0])).shape if np.asarray(_n(a[0])).ndim == 2 else (1, 1)) if np.asarray(_n(a[0])).size > 1 else a[0])
    A, B, C, D = [np.asarray(_n(x), dtype=float) for x in a[:4]]
    Ts = float(_f(a[4])) if len(a) > 4 and type(a[4]) is not str else 0.0
    return _lti_ss(A, B, C, D, Ts)

@bi('tfdata')
def _b_tfdata(s, *a, nargout=1):
    n, d = _as_tf(s)
    if a and _s(a[0]) == 'v':
        out = [_r(n.reshape(1, -1)), _r(d.reshape(1, -1))]
    else:
        out = [MCell(np.array([[_r(n.reshape(1, -1))]], dtype=object)), MCell(np.array([[_r(d.reshape(1, -1))]], dtype=object))]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]

@bi('ssdata')
def _b_ssdata(s, nargout=1):
    out = [_r(M_) for M_ in _as_ss(_to_lti(s))]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]

@bi('zpkdata')
def _b_zpkdata(s, *a, nargout=1):
    n, d = _as_tf(s)
    z, p = np.roots(n), np.roots(d)
    k = n[0] / d[0] if n.size else 0.0
    v = a and _s(a[0]) == 'v'
    z_, p_ = _r(z.reshape(-1, 1)), _r(p.reshape(-1, 1))
    out = [z_, p_, float(k)] if v else [MCell(np.array([[z_]], dtype=object)), MCell(np.array([[p_]], dtype=object)), float(k)]
    return tuple(out[:max(nargout, 1)]) if nargout > 1 else out[0]

# ---- analysis
@bi('pole')
def _b_pole(s, nargout=1):
    s = _to_lti(s)
    if s.kind == 'ss':
        p = np.linalg.eigvals(s.A) if s.A.size else np.zeros(0)
    else:
        p = np.roots(s.den)
    p = np.asarray(p, dtype=complex)
    p = np.where(np.abs(p.imag) <= 1e-9 * np.maximum(1, np.abs(p)), p.real + 0j, p)
    return _r(np.real_if_close(p).reshape(-1, 1)) if p.size else np.zeros((0, 1))

@bi('zero')
def _b_zero(s, nargout=1):
    n, d = _as_tf(_to_lti(s))
    z = np.roots(n) if len(n) > 1 else np.zeros(0)
    return _r(np.real_if_close(z).reshape(-1, 1)) if z.size else np.zeros((0, 1))

@bi('dcgain')
def _b_dcgain(s, nargout=1):
    s = _to_lti(s)
    if s.kind == 'ss' and not _siso(s):
        if s.Ts:
            return _r(s.C @ np.linalg.solve(np.eye(s.A.shape[0]) - s.A, s.B) + s.D)
        return _r(-s.C @ np.linalg.solve(s.A, s.B) + s.D)
    n, d = _as_tf(s)
    x = 1.0 if s.Ts else 0.0
    dv = np.polyval(d, x)
    return float(np.polyval(n, x) / dv) if dv != 0 else np.inf

@bi('isstable')
def _b_isstable(s, nargout=1):
    p = np.asarray(_n(_b_pole(s)), dtype=complex).ravel()
    s = _to_lti(s)
    return bool(np.all(np.abs(p) < 1)) if s.Ts else bool(np.all(p.real < 0))

@bi('damp')
def _b_damp(s, nargout=0):
    s = _to_lti(s)
    p = np.asarray(_n(_b_pole(s)), dtype=complex).ravel()
    if s.Ts:
        pc = np.log(p.astype(complex)) / s.Ts
    else:
        pc = p
    wn = np.abs(pc)
    zeta = np.where(wn > 0, -np.cos(np.angle(pc)), -1.0)
    order = np.argsort(wn)
    if nargout:
        out = [_r(wn[order].reshape(-1, 1)), _r(zeta[order].reshape(-1, 1)), _r(p[order].reshape(-1, 1))]
        return tuple(out[:nargout]) if nargout > 1 else out[0]
    lines = ['', '         Pole              Damping       Frequency      Time Constant', '                                       (rad/seconds)     (seconds)', '']
    for k in order:
        pp = p[k]
        ps = ('%10.3g' % pp.real) + (('%+10.3gi' % pp.imag) if abs(pp.imag) > 1e-12 else ' ' * 11)
        tc = 1 / (zeta[k] * wn[k]) if zeta[k] * wn[k] > 0 else np.inf
        lines.append('  %s   %12.3g   %12.3g   %12.3g' % (ps, zeta[k], wn[k], tc))
    _out('\n'.join(lines) + '\n\n')
    return None

def _resp_time(s, T):
    if T is not None:
        t = np.asarray(_n(T), dtype=float).ravel()
        if t.size == 1:
            n = 400
            t = np.arange(0, t[0] + (s.Ts or t[0] / n) / 2, s.Ts or t[0] / n)
        return t
    p = np.asarray(_n(_b_pole(s)), dtype=complex).ravel()
    if s.Ts:
        r = np.max(np.abs(p)) if p.size else 0.5
        nsteps = int(min(max(np.ceil(np.log(0.01) / np.log(r)) if 0 < r < 1 else 50, 20), 2000)) if r < 1 else 100
        return np.arange(0, nsteps + 1) * s.Ts
    re = -p.real[p.real < 0]
    tend = 8 / np.min(re) if re.size else 10.0
    if np.any(np.abs(p.real) < 1e-12):
        tend = max(tend, 20.0)
    tend = min(max(tend, 1e-3), 1e4)
    return np.linspace(0, tend * 1.2, 500)

def _simulate(s, u, t, x0=None):
    A, B, C, D = _as_ss(s)
    U = np.asarray(u, dtype=float)
    if U.ndim == 1:
        U = U.reshape(-1, 1)
    n = A.shape[0]
    x = np.zeros(n) if x0 is None else np.asarray(x0, dtype=float).ravel()
    if n == 0:
        return U @ D.T, np.zeros((len(t), 0))
    if s.Ts:
        Y = np.zeros((len(t), C.shape[0])); X = np.zeros((len(t), n))
        for k in range(len(t)):
            X[k] = x
            Y[k] = C @ x + D @ U[k]
            x = A @ x + B @ U[k]
        return Y, X
    from scipy.linalg import expm
    Y = np.zeros((len(t), C.shape[0])); X = np.zeros((len(t), n))
    X[0] = x; Y[0] = C @ x + D @ U[0]
    for k in range(1, len(t)):
        h = t[k] - t[k - 1]
        M_ = np.zeros((n + 2 * B.shape[1], n + 2 * B.shape[1]))
        m = B.shape[1]
        M_[:n, :n] = A * h; M_[:n, n:n + m] = B * h; M_[n:n + m, n + m:] = np.eye(m)
        E = expm(M_)
        F, G1, G2 = E[:n, :n], E[:n, n:n + m], E[:n, n + m:]
        du = U[k] - U[k - 1]
        x = F @ x + G1 @ U[k - 1] + G2 @ du          # first-order hold on the input
        X[k] = x
        Y[k] = C @ x + D @ U[k]
    return Y, X

def _plot_resp(t, Y, title, s, stairs=False, names=None, ylabel='Amplitude'):
    ny = Y.shape[1]
    for k in range(ny):
        if ny > 1:
            _BI['subplot'](float(ny), 1.0, float(k + 1), nargout=0)
        T_, Yk = _r(t.reshape(1, -1)), _r(Y[:, k].reshape(1, -1))
        if stairs:
            _BI['stairs'](T_, Yk, nargout=0)
        else:
            _BI['plot'](T_, Yk, nargout=0)
        _BI['grid']('on', nargout=0)
        if k == 0:
            _BI['title'](title, nargout=0)
        _BI['ylabel'](ylabel if ny == 1 else 'To: Out(%d)' % (k + 1), nargout=0)
    _BI['xlabel']('Time (seconds)', nargout=0)

def _resp_args(a):
    systems, T = [], None
    for v in a:
        if type(v) is MLTI:
            systems.append(v)
        elif type(v) is str:
            continue
        else:
            T = v
    return systems, T

def _step_like(kind, *a, nargout=0):
    systems, T = _resp_args(a)
    if not systems:
        raise MError('%s needs a dynamic system (tf, zpk or ss).' % kind)
    outs = None
    for s in systems:
        t = _resp_time(s, T)
        A, B, C, D = _as_ss(s)
        m = B.shape[1] if B.size else D.shape[1]
        cols = []
        for j in range(m):
            if kind == 'step':
                u = np.zeros((len(t), m)); u[:, j] = 1.0
                Y, _ = _simulate(s, u, t)
            else:
                if s.Ts:
                    u = np.zeros((len(t), m)); u[0, j] = 1.0 / s.Ts
                    Y, _ = _simulate(s, u, t)
                else:
                    x0 = B[:, j] if B.size else np.zeros(0)
                    Y, _ = _simulate(_lti_ss(A, B, C, np.zeros_like(D), 0.0), np.zeros((len(t), m)), t, x0)
            cols.append(Y)
        Yall = np.stack(cols, axis=2) if m > 1 else cols[0]
        if nargout:
            outs = (Yall, t)
            break
        _BI['hold']('on', nargout=0)
        _plot_resp(t, cols[0], 'Step Response' if kind == 'step' else 'Impulse Response', s, stairs=bool(s.Ts))
    if nargout:
        Yall, t = outs
        r = [_r(Yall), _r(t.reshape(-1, 1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _BI['hold']('off', nargout=0)
    return None

_BI['step'] = lambda *a, nargout=0: _step_like('step', *a, nargout=nargout)
_BI['impulse'] = lambda *a, nargout=0: _step_like('impulse', *a, nargout=nargout)

@bi('lsim')
def _b_lsim(s, u, t, x0=None, *a, nargout=0):
    s = _to_lti(s)
    tt = np.asarray(_n(t), dtype=float).ravel()
    U = np.asarray(_n(u), dtype=float)
    if U.ndim == 2 and U.shape[0] != tt.size and U.shape[1] == tt.size:
        U = U.T
    U = U.reshape(tt.size, -1)
    Y, X = _simulate(s, U, tt, None if x0 is None or (type(x0) is np.ndarray and x0.size == 0) else _flat(x0))
    if nargout:
        r = [_r(Y), _r(tt.reshape(-1, 1)), _r(X)]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _BI['plot'](_r(tt.reshape(1, -1)), _r(U[:, 0].reshape(1, -1)), 'Color', np.array([[0.7, 0.7, 0.7]]), nargout=0)
    _BI['hold']('on', nargout=0)
    _plot_resp(tt, Y, 'Linear Simulation Results', s, stairs=bool(s.Ts))
    _BI['hold']('off', nargout=0)
    return None

@bi('initial')
def _b_initial(s, x0, T=None, nargout=0):
    s = _to_lti(s)
    t = _resp_time(s, T)
    A, B, C, D = _as_ss(s)
    Y, X = _simulate(s, np.zeros((len(t), B.shape[1])), t, _flat(x0))
    if nargout:
        r = [_r(Y), _r(t.reshape(-1, 1)), _r(X)]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _plot_resp(t, Y, 'Response to Initial Conditions', s, stairs=bool(s.Ts))
    return None

def _freqresp(s, w):
    n, d = _as_tf(s)
    zz = np.exp(1j * w * s.Ts) if s.Ts else 1j * w
    return np.polyval(n, zz) / np.polyval(d, zz)

def _wgrid(s, w=None):
    if w is not None:
        v = np.asarray(_n(w), dtype=float).ravel()
        if type(w) is MCell or v.size == 2:
            lo, hi = (float(_f(w.a.flat[0])), float(_f(w.a.flat[1]))) if type(w) is MCell else (v[0], v[1])
            return np.logspace(np.log10(lo), np.log10(hi), 400)
        return v
    p = np.abs(np.asarray(_n(_b_pole(s)), dtype=complex).ravel())
    zr = np.abs(np.asarray(_n(_b_zero(s)), dtype=complex).ravel())
    c = np.concatenate([p, zr]); c = c[c > 0]
    if s.Ts:
        c = np.abs(np.log(np.concatenate([np.asarray(_n(_b_pole(s)), dtype=complex).ravel()]) + 0j)) / s.Ts
        c = c[c > 0]
    lo = 10 ** np.floor(np.log10(np.min(c)) - 1) if c.size else 0.01
    hi = 10 ** np.ceil(np.log10(np.max(c)) + 1) if c.size else 100
    if s.Ts:
        hi = min(hi, np.pi / s.Ts)
    return np.logspace(np.log10(lo), np.log10(hi), 500)

@bi('bode')
def _b_bode(*a, nargout=0):
    systems = [v for v in a if type(v) is MLTI]
    wv = next((v for v in a if type(v) is not MLTI and type(v) is not str), None)
    s = systems[0]
    w = _wgrid(s, wv)
    H = _freqresp(s, w)
    mag = np.abs(H); ph = np.unwrap(np.angle(H)) * 180 / np.pi
    if nargout:
        r = [_r(mag.reshape(1, 1, -1)), _r(ph.reshape(1, 1, -1)), _r(w.reshape(-1, 1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    W = _r(w.reshape(1, -1))
    _BI['subplot'](2.0, 1.0, 1.0, nargout=0)
    for s_ in systems:
        H_ = _freqresp(s_, w)
        _BI['semilogx'](W, _r((20 * np.log10(np.abs(H_))).reshape(1, -1)), nargout=0); _BI['hold']('on', nargout=0)
    _BI['hold']('off', nargout=0); _BI['grid']('on', nargout=0); _BI['ylabel']('Magnitude (dB)', nargout=0); _BI['title']('Bode Diagram', nargout=0)
    _BI['subplot'](2.0, 1.0, 2.0, nargout=0)
    for s_ in systems:
        H_ = _freqresp(s_, w)
        _BI['semilogx'](W, _r((np.unwrap(np.angle(H_)) * 180 / np.pi).reshape(1, -1)), nargout=0); _BI['hold']('on', nargout=0)
    _BI['hold']('off', nargout=0); _BI['grid']('on', nargout=0); _BI['ylabel']('Phase (deg)', nargout=0); _BI['xlabel']('Frequency (rad/s)', nargout=0)
    return None

@bi('nyquist')
def _b_nyquist(s, w=None, nargout=0):
    w_ = _wgrid(s, w)
    H = _freqresp(s, w_)
    if nargout:
        r = [_r(H.real.reshape(1, 1, -1)), _r(H.imag.reshape(1, 1, -1)), _r(w_.reshape(-1, 1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _BI['plot'](_r(H.real.reshape(1, -1)), _r(H.imag.reshape(1, -1)), '-b', nargout=0); _BI['hold']('on', nargout=0)
    _BI['plot'](_r(H.real.reshape(1, -1)), _r((-H.imag).reshape(1, -1)), '--b', nargout=0)
    _BI['plot'](-1.0, 0.0, 'r+', nargout=0); _BI['hold']('off', nargout=0)
    _BI['grid']('on', nargout=0); _BI['title']('Nyquist Diagram', nargout=0); _BI['xlabel']('Real Axis', nargout=0); _BI['ylabel']('Imaginary Axis', nargout=0)
    return None

@bi('margin')
def _b_margin(s, nargout=0):
    w = np.logspace(-4, 4, 20000)
    if s.Ts:
        w = w[w < np.pi / s.Ts]
    H = _freqresp(s, w)
    mag = np.abs(H); ph = np.unwrap(np.angle(H)) * 180 / np.pi
    Gm, Pm, Wcg, Wcp = np.inf, np.inf, np.nan, np.nan
    q = np.mod(ph, 360.0) - 180.0                    # 0 where the phase is -180 (mod 360)
    for i in range(len(w) - 1):
        if q[i] == 0 or (np.sign(q[i]) != np.sign(q[i + 1]) and abs(q[i] - q[i + 1]) < 90):
            f = q[i] / (q[i] - q[i + 1]) if q[i] != q[i + 1] else 0.0
            Wcg = w[i] * (w[i + 1] / w[i]) ** f
            Gm = 1.0 / np.abs(_freqresp(s, np.array([Wcg])))[0]
            break
    g = np.log(mag)
    for i in range(len(w) - 1):
        if np.sign(g[i]) != np.sign(g[i + 1]):
            f = g[i] / (g[i] - g[i + 1])
            Wcp = w[i] * (w[i + 1] / w[i]) ** f
            phc = ph[i] + f * (ph[i + 1] - ph[i])
            Pm = np.mod(phc + 180.0, 360.0)
            if Pm > 180:
                Pm -= 360
            break
    if nargout:
        r = [float(Gm), float(Pm), float(Wcg), float(Wcp)]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    _b_bode(s)
    _BI['sgtitle']('Gm = %.3g dB (at %.3g rad/s), Pm = %.3g deg (at %.3g rad/s)' % (20 * np.log10(Gm) if np.isfinite(Gm) else np.inf, Wcg, Pm, Wcp), nargout=0)
    return None

@bi('rlocus')
def _b_rlocus(s, k=None, nargout=0):
    n, d = _as_tf(s)
    ks = _flat(k) if k is not None else np.concatenate([[0], np.logspace(-3, 3, 400)])
    R = np.array([np.sort_complex(np.roots(np.polyadd(d, kk * n))) for kk in ks])
    if nargout:
        r = [_r(R.T), _r(ks.reshape(1, -1))]
        return tuple(r[:nargout]) if nargout > 1 else r[0]
    for j in range(R.shape[1]):
        _BI['plot'](_r(R[:, j].real.reshape(1, -1)), _r(R[:, j].imag.reshape(1, -1)), nargout=0); _BI['hold']('on', nargout=0)
    p = np.roots(d); z = np.roots(n) if len(n) > 1 else np.zeros(0)
    _BI['plot'](_r(p.real.reshape(1, -1)), _r(p.imag.reshape(1, -1)), 'x', 'MarkerSize', 10.0, nargout=0)
    if z.size:
        _BI['plot'](_r(z.real.reshape(1, -1)), _r(z.imag.reshape(1, -1)), 'o', nargout=0)
    _BI['hold']('off', nargout=0); _BI['grid']('on', nargout=0); _BI['title']('Root Locus', nargout=0)
    _BI['xlabel']('Real Axis', nargout=0); _BI['ylabel']('Imaginary Axis', nargout=0)
    return None

@bi('stepinfo')
def _b_stepinfo(s, *a, nargout=1):
    if type(s) is MLTI:
        y, t = _step_like('step', s, nargout=2)
        y = np.asarray(_n(y), float).ravel(); t = np.asarray(_n(t), float).ravel()
    else:
        y = _flat(s).astype(float); t = _flat(a[0]).astype(float) if a else np.arange(y.size, dtype=float)
    yf = y[-1]; y0 = y[0]
    rng_ = yf - y0
    def first(th):
        idx = np.where((y - y0) / rng_ >= th)[0] if rng_ != 0 else np.array([])
        return t[idx[0]] if idx.size else np.nan
    rise = first(0.9) - first(0.1)
    err = np.abs(y - yf) > 0.02 * abs(rng_)
    settle = t[np.where(err)[0][-1] + 1] if err.any() and np.where(err)[0][-1] + 1 < t.size else (t[0] if not err.any() else np.nan)
    peak = np.max(np.abs(y)); tp = t[np.argmax(np.abs(y))]
    os_ = max(0.0, (np.max(y) - yf) / abs(rng_) * 100) if rng_ else 0.0
    us = max(0.0, (y0 - np.min(y)) / abs(rng_) * 100) if rng_ else 0.0
    return MStruct({'RiseTime': float(rise), 'TransientTime': float(settle), 'SettlingTime': float(settle), 'SettlingMin': float(np.min(y[t >= first(0.9)])) if np.isfinite(first(0.9)) else np.nan,
                    'SettlingMax': float(np.max(y[t >= first(0.9)])) if np.isfinite(first(0.9)) else np.nan, 'Overshoot': float(os_), 'Undershoot': float(us), 'Peak': float(peak), 'PeakTime': float(tp)})

# ---- conversion and design
@bi('c2d')
def _b_c2d(s, Ts, method='zoh', nargout=1):
    s = _to_lti(s)
    A, B, C, D = _as_ss(s)
    m = _s(method).lower()
    Ad, Bd, Cd, Dd, _ = _sig().cont2discrete((A, B, C, D), float(_f(Ts)), method={'zoh': 'zoh', 'foh': 'foh', 'tustin': 'bilinear', 'impulse': 'impulse', 'matched': 'zoh'}.get(m, 'zoh'))
    r = _lti_ss(Ad, Bd, Cd, Dd, float(_f(Ts)))
    if s.kind != 'ss':
        n, d = _as_tf(r); t = _lti_tf(n, d, r.Ts); t.kind = s.kind; return t
    return r

@bi('d2c')
def _b_d2c(s, method='zoh', nargout=1):
    from scipy.linalg import logm
    s = _to_lti(s)
    A, B, C, D = _as_ss(s)
    n, m = A.shape[0], B.shape[1]
    M_ = np.zeros((n + m, n + m)); M_[:n, :n] = A; M_[:n, n:] = B; M_[n:, n:] = np.eye(m)
    L = np.real(logm(M_)) / s.Ts
    r = _lti_ss(L[:n, :n], L[:n, n:], C, D, 0.0)
    if s.kind != 'ss':
        nn, dd = _as_tf(r); t = _lti_tf(nn, dd, 0.0); t.kind = s.kind; return t
    return r

@bi('ctrb')
def _b_ctrb(A, B=None, nargout=1):
    if type(A) is MLTI:
        A, B, _, _ = _as_ss(A)
    A = np.atleast_2d(np.asarray(_n(A), float)); B = np.asarray(_n(B), float).reshape(A.shape[0], -1)
    cols = [B]
    for _ in range(A.shape[0] - 1):
        cols.append(A @ cols[-1])
    return _r(np.hstack(cols))

@bi('obsv')
def _b_obsv(A, C=None, nargout=1):
    if type(A) is MLTI:
        A, _, C, _ = _as_ss(A)
    A = np.atleast_2d(np.asarray(_n(A), float)); C = np.asarray(_n(C), float).reshape(-1, A.shape[0])
    rows = [C]
    for _ in range(A.shape[0] - 1):
        rows.append(rows[-1] @ A)
    return _r(np.vstack(rows))

def _mat2(x):
    return np.atleast_2d(np.asarray(_n(x), float))

@bi('care')
def _b_care(A, B, Q, R=None, nargout=1):
    from scipy.linalg import solve_continuous_are
    A, B, Q = _mat2(A), _mat2(B), _mat2(Q)
    R = np.eye(B.shape[1]) if R is None else _mat2(R)
    X = solve_continuous_are(A, B, Q, R)
    K = np.linalg.solve(R, B.T @ X)
    L = np.linalg.eigvals(A - B @ K)
    out = [_r(X), _r(K), _r(L.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('dare')
def _b_dare(A, B, Q, R=None, nargout=1):
    from scipy.linalg import solve_discrete_are
    A, B, Q = _mat2(A), _mat2(B), _mat2(Q)
    R = np.eye(B.shape[1]) if R is None else _mat2(R)
    X = solve_discrete_are(A, B, Q, R)
    K = np.linalg.solve(B.T @ X @ B + R, B.T @ X @ A)
    L = np.linalg.eigvals(A - B @ K)
    out = [_r(X), _r(K), _r(L.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

def _lqr_args(a):
    if type(a[0]) is MLTI:
        s = a[0]; A, B, _, _ = _as_ss(s)
        return s.Ts, A, B, _mat2(a[1]), _mat2(a[2]), (_mat2(a[3]) if len(a) > 3 else None)
    return None, _mat2(a[0]), _mat2(a[1]), _mat2(a[2]), _mat2(a[3]), (_mat2(a[4]) if len(a) > 4 else None)

@bi('lqr')
def _b_lqr(*a, nargout=1):
    Ts, A, B, Q, R, N = _lqr_args(a)
    from scipy.linalg import solve_continuous_are, solve_discrete_are
    if Ts:
        S = solve_discrete_are(A, B, Q, R, s=N)
        K = np.linalg.solve(B.T @ S @ B + R, B.T @ S @ A + (N.T if N is not None else 0))
    else:
        S = solve_continuous_are(A, B, Q, R, s=N)
        K = np.linalg.solve(R, B.T @ S + (N.T if N is not None else 0))
    e = np.linalg.eigvals(A - B @ K)
    out = [_r(K), _r(S), _r(e.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('dlqr')
def _b_dlqr(A, B, Q, R, N=None, nargout=1):
    from scipy.linalg import solve_discrete_are
    A, B, Q, R = _mat2(A), _mat2(B), _mat2(Q), _mat2(R)
    Nm = _mat2(N) if N is not None else None
    S = solve_discrete_are(A, B, Q, R, s=Nm)
    K = np.linalg.solve(B.T @ S @ B + R, B.T @ S @ A + (Nm.T if Nm is not None else 0))
    e = np.linalg.eigvals(A - B @ K)
    out = [_r(K), _r(S), _r(e.reshape(-1, 1))]
    return tuple(out[:nargout]) if nargout > 1 else out[0]

@bi('place')
def _b_place(A, B, p, nargout=1):
    r = _sig().place_poles(_mat2(A), _mat2(B), _flat(p).astype(complex) if np.iscomplexobj(_n(p)) else _flat(p).astype(float))
    return _r(r.gain_matrix)

@bi('acker')
def _b_acker(A, B, p, nargout=1):
    A = _mat2(A); B = _mat2(B).reshape(-1, 1); n = A.shape[0]
    co = np.asarray(_n(_b_ctrb(A, B)), float)
    c = np.real(np.poly(_flat(p).astype(complex)))
    phi = sum(c[i] * np.linalg.matrix_power(A, n - i) for i in range(n + 1))
    e = np.zeros((1, n)); e[0, -1] = 1
    return _r(e @ np.linalg.solve(co, phi))

@bi('minreal')
def _b_minreal(s, tol=None, nargout=1):
    if type(s) is not MLTI or s.kind == 'ss':
        return s
    n, d = s.num, s.den
    z, p = np.roots(n) if len(n) > 1 else np.zeros(0), np.roots(d)
    t = 1e-6 if tol is None else float(_f(tol))
    zl, pl = list(z), list(p)
    for zz in list(zl):
        for pp in pl:
            if abs(zz - pp) < t * max(1, abs(pp)):
                zl.remove(zz); pl.remove(pp); break
    k = n[0] / d[0] if n.size else 0
    out = _lti_tf(np.real_if_close(k * np.poly(zl)) if zl else [k], np.real_if_close(np.poly(pl)) if pl else [1.0], s.Ts)
    out.kind = s.kind
    return out

@bi('feedback')
def _b_feedback(G, H=1.0, sign=-1.0, nargout=1):
    return _lti_feedback(G, H, float(_f(sign)))

@bi('series')
def _b_series(a, b, nargout=1):
    return _lti_mul(b, a)

@bi('parallel')
def _b_parallel(a, b, nargout=1):
    return _lti_add(a, b)

# ---- display and identity
def _polystr(p, var):
    p = np.where(np.abs(p) < 1e-12 * max(1.0, np.max(np.abs(p)) if p.size else 1), 0, p)
    deg = len(p) - 1
    terms = []
    for i, c in enumerate(p):
        e = deg - i
        if c == 0:
            continue
        ac = abs(c)
        cs = '' if (abs(ac - 1) < 1e-12 and e > 0) else ('%.4g' % ac)
        vs = '' if e == 0 else (var if e == 1 else '%s^%d' % (var, e))
        term = (cs + (' ' if cs and vs else '') + vs) or '1'
        terms.append(('-' if c < 0 else '+', term))
    if not terms:
        return '0'
    s = ('-' if terms[0][0] == '-' else '') + terms[0][1]
    for sg, t in terms[1:]:
        s += ' %s %s' % (sg, t)
    return s

def _zpkstr(n, d, var):
    def fac(r):
        parts = []
        r = np.sort_complex(r)
        used = [False] * len(r)
        for i, x in enumerate(r):
            if used[i]:
                continue
            used[i] = True
            if abs(x.imag) > 1e-9:
                for j in range(i + 1, len(r)):
                    if not used[j] and abs(r[j] - np.conj(x)) < 1e-6:
                        used[j] = True; break
                parts.append('(%s^2 %s %.4g%s + %.4g)' % (var, '-' if -2 * x.real < 0 else '+', abs(2 * x.real), var, abs(x) ** 2))
            elif abs(x) < 1e-12:
                parts.append(var)
            else:
                parts.append('(%s%s%.4g)' % (var, '-' if x.real > 0 else '+', abs(x.real)))
        return ' '.join(parts)
    k = n[0] / d[0] if len(n) else 0
    zs = fac(np.roots(n)) if len(n) > 1 else ''
    ps = fac(np.roots(d)) if len(d) > 1 else ''
    num = ('%.4g' % k if abs(k - 1) > 1e-12 or not zs else '') + ((' ' if abs(k - 1) > 1e-12 and zs else '') + zs)
    return num.strip() or '%.4g' % k, ps

def _lti_disp(name, s):
    var = 'z' if s.Ts else 's'
    lines = ['%s =' % name, '']
    if s.kind in ('tf', 'zpk'):
        if s.kind == 'tf':
            ns, ds = _polystr(s.num, var), _polystr(s.den, var)
        else:
            ns, ds = _zpkstr(s.num, s.den, var)
        if ds in ('1', ''):
            lines.append('  ' + ns)
        else:
            w = max(len(ns), len(ds))
            lines += ['  ' + ns.center(w), '  ' + '-' * w, '  ' + ds.center(w)]
        lines += ['', ('Continuous-time ' if not s.Ts else 'Sample time: %g seconds\nDiscrete-time ' % s.Ts) + ('transfer function.' if s.kind == 'tf' else 'zero/pole/gain model.')]
    else:
        def mat(label, M_, rn, cn):
            out = ['  %s = ' % label]
            if M_.size == 0:
                out.append('       []')
                return out
            out.append('       ' + ''.join(('%s%d' % (cn, j + 1)).rjust(10) for j in range(M_.shape[1])))
            for i in range(M_.shape[0]):
                out.append('   ' + ('%s%d' % (rn, i + 1)).ljust(4) + ''.join(('%.4g' % v).rjust(10) for v in M_[i]))
            return out + ['']
        lines += mat('A', s.A, 'x', 'x') + mat('B', s.B, 'x', 'u') + mat('C', s.C, 'y', 'x') + mat('D', s.D, 'y', 'u')
        lines.append(('Continuous-time ' if not s.Ts else 'Sample time: %g seconds\nDiscrete-time ' % s.Ts) + 'state-space model.')
    return '\n'.join(lines) + '\n\n'

_dispstr_lti0 = _dispstr
def _dispstr(name, x):
    if type(x) is MLTI:
        return _lti_disp(name, x)
    return _dispstr_lti0(name, x)

_class_lti0 = _class
def _class(x):
    if type(x) is MLTI:
        return x.kind
    return _class_lti0(x)

_shape_lti0 = _shape
def _shape(x):
    if type(x) is MLTI:
        if x.kind == 'ss':
            return (x.C.shape[0], x.B.shape[1])
        return (1, 1)
    return _shape_lti0(x)

_summ_lti0 = _summ
def _summ(v, inner=False):
    if type(v) is MLTI:
        return '1×1 %s' % v.kind
    return _summ_lti0(v, inner)

_ws_value_lti0 = _ws_value
def _ws_value(v):
    if type(v) is MLTI:
        return '1×1 %s' % v.kind
    return _ws_value_lti0(v)

_fld_lti0 = _fld
def _fld(S, name):
    if type(S) is MLTI:
        nm = _s(name) if type(name) is not str else name
        if nm in ('Numerator', 'num'):
            return MCell(np.array([[_r(_as_tf(S)[0].reshape(1, -1))]], dtype=object))
        if nm in ('Denominator', 'den'):
            return MCell(np.array([[_r(_as_tf(S)[1].reshape(1, -1))]], dtype=object))
        if nm in ('A', 'B', 'C', 'D'):
            return _r(_as_ss(S)['ABCD'.index(nm)])
        if nm == 'Ts':
            return float(S.Ts)
        if nm == 'Variable':
            return 'z' if S.Ts else 's'
        raise MError("No property of the class '%s' matches the identifier '%s'." % (S.kind, nm))
    return _fld_lti0(S, name)

_idx_lti0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MLTI:
        if A.kind == 'ss' and not _siso(A):
            if callable(args) and type(args) is not list:
                args = args(np.empty(_shape(A)))
            i = _aidx(np.arange(A.C.shape[0]).reshape(-1, 1).astype(float), [args[0]]).astype(int).ravel()
            j = _aidx(np.arange(A.B.shape[1]).reshape(1, -1).astype(float), [args[1]]).astype(int).ravel() if len(args) > 1 else np.arange(A.B.shape[1])
            return _lti_ss(A.A, A.B[:, j], A.C[i, :], A.D[np.ix_(i, j)], A.Ts)
        return A
    return _idx_lti0(A, args, nargout)

_isa_lti0 = _BI['isa']
@bi('isa')
def _b_isa_lti(x, c, nargout=1):
    if type(x) is MLTI:
        return _s(c) in (x.kind, 'lti', 'DynamicSystem', 'numlti')
    return _isa_lti0(x, c, nargout=nargout)

_init_ns()
_NS['MLTI'] = MLTI
