
# =====================================================================================
# HETEROGENEOUS-AGENT TOOLKIT (MATLAB Web additions; the usual hand-written helpers of
# HA macro, with the common signatures): tauchen, rouwenhorst, markov_stationary,
# young_transition, markov_simulate.
# =====================================================================================

@bi('tauchen')
def _b_tauchen(N, mu, rho, sigma, m=None, nargout=1):
    """[Z, P] = tauchen(N, mu, rho, sigma, m): y' = mu + rho*y + e, e ~ N(0, sigma^2)
    (Kopecky's signature; m = width in unconditional standard deviations, default 3)"""
    from scipy.stats import norm
    N = int(_f(N)); mu, rho, sigma = _f(mu), _f(rho), _f(sigma)
    m = 3.0 if m is None else _f(m)
    if N < 2:
        raise MError('tauchen: N must be at least 2.')
    if abs(rho) >= 1:
        raise MError('tauchen: |rho| must be below 1.')
    sy = sigma / math.sqrt(1 - rho * rho)
    Z = np.linspace(-m * sy, m * sy, N)
    w = Z[1] - Z[0]
    P = np.zeros((N, N))
    for j in range(N):
        c = rho * Z[j]
        P[j, 0] = norm.cdf((Z[0] - c + w / 2) / sigma)
        P[j, -1] = 1 - norm.cdf((Z[-1] - c - w / 2) / sigma)
        if N > 2:
            P[j, 1:-1] = norm.cdf((Z[1:-1] - c + w / 2) / sigma) - norm.cdf((Z[1:-1] - c - w / 2) / sigma)
    Z = Z + mu / (1 - rho)
    return (Z.reshape(-1, 1), P) if nargout > 1 else Z.reshape(-1, 1)

@bi('rouwenhorst')
def _b_rouwenhorst(rho, sigma, N, mu=None, nargout=1):
    """[Z, P] = rouwenhorst(rho, sigma_eps, N): Kopecky and Suen's signature, grid centred on 0
    (or on mu/(1-rho) when a 4th argument mu is given)"""
    rho, sigma, N = _f(rho), _f(sigma), int(_f(N))
    if N < 2:
        raise MError('rouwenhorst: N must be at least 2.')
    p = (1 + rho) / 2
    P = np.array([[p, 1 - p], [1 - p, p]])
    for n in range(3, N + 1):
        z = np.zeros((n, n))
        A = np.zeros((n, n)); A[:n - 1, :n - 1] = p * P; A[:n - 1, 1:] += (1 - p) * P
        A[1:, :n - 1] += (1 - p) * P; A[1:, 1:] += p * P
        A[1:-1] /= 2
        P = A
    sy = sigma / math.sqrt(1 - rho * rho)
    psi = sy * math.sqrt(N - 1)
    Z = np.linspace(-psi, psi, N)
    if mu is not None:
        Z = Z + _f(mu) / (1 - rho)
    return (Z.reshape(-1, 1), P) if nargout > 1 else Z.reshape(-1, 1)

def _ha_mat(P):
    if type(P) is MSparse:
        return P.m.tocsr(), True
    return np.asarray(_n(P), dtype=float), False

@bi('markov_stationary')
def _b_markov_stationary(P, tol=None, nargout=1):
    """pi = markov_stationary(P): stationary distribution (column) of a row-stochastic matrix, dense or
    sparse. Dense: left eigenvector; sparse: power iteration to tol (default 1e-12)."""
    A, sp_ = _ha_mat(P)
    n = A.shape[0]
    if A.shape[0] != A.shape[1]:
        raise MError('markov_stationary: P must be square.')
    rs = np.asarray(A.sum(axis=1)).reshape(-1)
    if np.max(np.abs(rs - 1)) > 1e-8:
        raise MError('markov_stationary: the rows of P must sum to 1.')
    tol = 1e-12 if tol is None else _f(tol)
    if not sp_ and n <= 400:
        w, V = np.linalg.eig(A.T)
        k = int(np.argmin(np.abs(w - 1)))
        v = np.real(V[:, k]); v = v / v.sum()
        v[np.abs(v) < 1e-300] = 0.0
        return _r(np.clip(v, 0, None).reshape(-1, 1) / np.clip(v, 0, None).sum())
    AT = A.T.tocsr() if sp_ else A.T
    v = np.full(n, 1.0 / n)
    for it in range(200000):
        v2 = AT @ v
        if np.max(np.abs(v2 - v)) < tol:
            v = v2
            break
        v = v2
    else:
        _warn('markov_stationary: no convergence after 200000 iterations.')
    return _r((v / v.sum()).reshape(-1, 1))

@bi('young_transition')
def _b_young_transition(apol, agrid, P, nargout=1):
    """T = young_transition(apol, agrid, P): sparse transition matrix over (a, z) for a savings policy
    apol (Na x Nz) on agrid, with Young (2010) lotteries; states ordered with a fastest, so
    dist = markov_stationary(T) reshaped to Na x Nz."""
    from scipy import sparse
    ap = np.asarray(_n(apol), dtype=float)
    g = np.asarray(_n(agrid), dtype=float).reshape(-1)
    Pz = np.asarray(_n(P), dtype=float)
    Na, Nz = g.size, Pz.shape[0]
    if ap.shape != (Na, Nz):
        raise MError('young_transition: apol must be %d x %d (numel(agrid) x size(P,1)).' % (Na, Nz))
    x = np.clip(ap, g[0], g[-1])
    j = np.clip(np.searchsorted(g, x, side='right') - 1, 0, Na - 2)
    wl = (g[j + 1] - x) / (g[j + 1] - g[j])
    rows, cols, vals = [], [], []
    ia = np.arange(Na)
    for iz in range(Nz):
        src = ia + iz * Na
        for jz in range(Nz):
            p = Pz[iz, jz]
            if p == 0:
                continue
            rows += [src, src]
            cols += [j[:, iz] + jz * Na, j[:, iz] + 1 + jz * Na]
            vals += [p * wl[:, iz], p * (1 - wl[:, iz])]
    T = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(Na * Nz, Na * Nz))
    return MSparse(T.tocsc())

@bi('markov_simulate')
def _b_markov_simulate(P, T, s0=None, nargout=1):
    """s = markov_simulate(P, T, s0): a simulated chain of state indices (T x 1) using rand"""
    Pz = np.asarray(_n(P), dtype=float)
    T = int(_f(T))
    s = int(_f(s0)) - 1 if s0 is not None else 0
    C = np.cumsum(Pz, axis=1)
    u = np.asarray(_n(_BI['rand'](float(T), 1.0, nargout=1)), dtype=float).reshape(-1)
    out = np.zeros(T)
    for t in range(T):
        out[t] = s + 1
        s = int(min(np.searchsorted(C[s], u[t], side='right'), Pz.shape[0] - 1))
    return out.reshape(-1, 1)

_init_ns()
