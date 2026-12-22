
# =====================================================================================
# mlrt_num2 (2.6): linear algebra extras, computational geometry, graph/digraph, pdepe, ode15i,
# problem-based optimization, coneprog, fgoalattain, fseminf, surrogateopt, bayesopt, more plots
# =====================================================================================
def _colv(v): return _r(np.asarray(v, dtype=float).reshape(-1, 1))
def _o2(a):
    """name-value options (lower-case names), string arrays converted to char"""
    return _nv([_s(x) if type(x) is MStr and x.a.size == 1 else x for x in a])
def _mm(x): return np.atleast_2d(np.asarray(_na(x), dtype=float))

# ---------------------------------------------------------------- linear algebra
@bi('lsqminnorm')
def _b_lsqminnorm(A, b, tol=None, *a, nargout=1):
    A, b = _mm(A), _mm(b)
    return _r(np.linalg.lstsq(A, b, rcond=_f(tol) if type(tol) is float else max(A.shape) * np.finfo(float).eps)[0])
@bi('logm')
def _b_logm(a, nargout=1):
    from scipy import linalg as sl
    A = _na(a); A = A.astype(complex if np.iscomplexobj(A) else float)
    w = np.linalg.eigvals(A)
    if np.allclose(A, A.conj().T):
        d, U = np.linalg.eigh(A); R = (U * np.log(d.astype(complex))) @ U.conj().T
    else:
        # inverse scaling and squaring with square roots
        B, k = A.astype(complex), 0
        while np.linalg.norm(B - np.eye(len(B)), 1) > 0.25 and k < 60: B = sl.sqrtm(B); k += 1
        X = B - np.eye(len(B)); x, wt = np.polynomial.legendre.leggauss(12); x = (x + 1) / 2; wt = wt / 2
        R = sum(q * np.linalg.solve(np.eye(len(X)) + t * X, X) for t, q in zip(x, wt)) * 2 ** k
    if not np.iscomplexobj(A) and not np.any((np.abs(w.imag) < 1e-14) & (w.real < 0)): R = R.real
    return _r(R)
@bi('funm')
def _b_funm(a, f, *k, nargout=1):
    A = _na(a); w, V = np.linalg.eig(A); nm = f.src.lstrip('@') if type(f) is MFunc else _s(f)
    if nm == 'exp':
        from scipy import linalg as sl; return _r(sl.expm(A))
    if nm == 'log': return _b_logm(a)
    if np.linalg.cond(V) < 1e10:
        R = (V * np.array([np.asarray(_n(_callf(f, complex(q) if q.imag else float(q.real)))).reshape(-1)[0] for q in w.astype(complex)])) @ np.linalg.inv(V)
    elif nm in ('sin', 'cos', 'sinh', 'cosh'):
        from scipy import linalg as sl; R = {'sin': sl.sinm, 'cos': sl.cosm, 'sinh': sl.sinhm, 'cosh': sl.coshm}[nm](A)
    else: raise MError('funm: the matrix is defective; only exp, log, sin, cos, sinh and cosh are supported for it in this simulator.')
    return _r(R.real if not np.iscomplexobj(A) and np.abs(R.imag).max() < 1e-10 * max(1, np.abs(R).max()) else R)
def _decomp_solve(D, b, side='l'):
    A = D.x['A']; b = _na(b)
    if D.f['IsConjugateTransposed']: A = A.conj().T
    if side == 'r': return _r(_solve_any(A.T, b.T).T)
    return _r(_solve_any(A, b))
def _solve_any(A, b):
    if A.shape[0] == A.shape[1]:
        try: return np.linalg.solve(A, b)
        except np.linalg.LinAlgError: pass
    return np.linalg.lstsq(A, b, rcond=None)[0]
@bi('decomposition')
def _b_decomposition(A, typ='auto', *a, nargout=1):
    M = _na(A); sq = M.shape[0] == M.shape[1]; t = _s(typ)
    if t == 'auto': t = ('chol' if np.allclose(M, M.conj().T) and np.linalg.eigvalsh(M).min() > 0 else 'lu') if sq else 'qr'
    return MNew('decomposition', {'MatrixSize': _r(np.array([[float(M.shape[0]), float(M.shape[1])]])), 'Type': t, 'CheckCondition': True, 'Datatype': 'double', 'IsConjugateTransposed': False, 'IsReal': not np.iscomplexobj(M), 'IsSparse': False}, x={'A': M})
for _o in ('_mldiv', '_mrdiv', '_ldiv', '_solve', '_mldivide', '_mrdivide'):
    if _o in globals():
        def _mk_div(f0, right):
            def g(a, b):
                if not right and type(a) is MNew and a.cls == 'decomposition': return _decomp_solve(a, b)
                if right and type(b) is MNew and b.cls == 'decomposition': return _decomp_solve(b, a, 'r')
                return f0(a, b)
            return g
        globals()[_o] = _mk_div(globals()[_o], 'r' in _o[2:3])

# ---------------------------------------------------------------- peaks, geometry
@bi('peaks')
def _b_peaks(*a, nargout=1):
    if len(a) >= 2: X, Y = _mm(a[0]), _mm(a[1])
    else:
        v = _flat(a[0]) if a else np.array([49.0]); v = np.linspace(-3, 3, int(v[0])) if v.size == 1 else v; X, Y = np.meshgrid(v, v)
    Z = 3 * (1 - X) ** 2 * np.exp(-X ** 2 - (Y + 1) ** 2) - 10 * (X / 5 - X ** 3 - Y ** 5) * np.exp(-X ** 2 - Y ** 2) - np.exp(-(X + 1) ** 2 - Y ** 2) / 3
    if nargout >= 3: return _r(X), _r(Y), _r(Z)
    return _r(Z)
def _pts(a):
    a = [x for x in a if type(x) not in (str, MCell, bool)]
    return np.column_stack([_flat(x) for x in a]) if len(a) > 1 else _mm(a[0])
@bi('delaunay', 'delaunayn')
def _b_delaunay(*a, nargout=1):
    from scipy.spatial import Delaunay
    P = _pts(a); T = Delaunay(P).simplices
    if P.shape[1] == 2:
        d = P[T]; s = (d[:, 1, 0] - d[:, 0, 0]) * (d[:, 2, 1] - d[:, 0, 1]) - (d[:, 1, 1] - d[:, 0, 1]) * (d[:, 2, 0] - d[:, 0, 0]); T = np.where(s[:, None] < 0, T[:, ::-1], T)
    return _r(T + 1.0)
@bi('convhull', 'convhulln')
def _b_convhull(*a, nargout=1):
    from scipy.spatial import ConvexHull
    P = _pts(a); H = ConvexHull(P)
    if P.shape[1] == 2:
        v = H.vertices; k = int(np.lexsort((P[v, 1], P[v, 0]))[0]); v = np.r_[v[k:], v[:k + 1]]
        R = _colv(v + 1.0)
    else: R = _r(H.simplices + 1.0)
    return (R, float(H.volume)) if nargout > 1 else R
@bi('voronoi')
def _b_voronoi(x, y, *a, nargout=0):
    from scipy.spatial import Voronoi
    P = np.column_stack([_flat(x), _flat(y)]); V = Voronoi(P); c = P.mean(0); xs, ys = [], []
    ext = 2 * np.ptp(P, axis=0).max()
    for (p, q), (i, j) in zip(V.ridge_points, V.ridge_vertices):
        if i >= 0 and j >= 0: A, B = V.vertices[i], V.vertices[j]
        else:
            t = P[q] - P[p]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); m = (P[p] + P[q]) / 2; A = V.vertices[max(i, j)]; B = A + np.sign((m - c) @ n) * n * ext
        xs.append((A[0], B[0])); ys.append((A[1], B[1]))
    X, Y = np.array(xs).T, np.array(ys).T
    if nargout: return _r(X), _r(Y)
    ax = _prep_ax(); xx = np.vstack([X, np.full((1, X.shape[1]), np.nan)]).ravel(order='F'); yy = np.vstack([Y, np.full((1, Y.shape[1]), np.nan)]).ravel(order='F')
    _add_line(ax, P[:, 0], P[:, 1], {'marker': '.', 'dash': None, 'color': _COLORORDER[0]}, {}); _add_line(ax, xx, yy, {'color': _COLORORDER[0]}, {})
    lo, hi = P.min(0), P.max(0); d = 0.05 * (hi - lo); ax['xlim'] = [lo[0] - d[0], hi[0] + d[0]]; ax['ylim'] = [lo[1] - d[1], hi[1] + d[1]]; _touch()
@bi('triplot')
def _b_triplot(T, x, y, *a, nargout=0):
    T, x, y = _mm(T).astype(int) - 1, _flat(x), _flat(y); I = np.column_stack([T, T[:, :1]])
    X = np.column_stack([x[I], np.full(len(I), np.nan)]).ravel(); Y = np.column_stack([y[I], np.full(len(I), np.nan)]).ravel()
    ax = _prep_ax(); h = _add_line(ax, X, Y, _parse_linespec(a[0]) if a and type(a[0]) is str and _is_linespec(a[0]) else {'color': _COLORORDER[0]}, {}); _touch()
    return h if nargout else None

# ---------------------------------------------------------------- graph and digraph
def _gr_make(cls, n, S, T, W=None, names=None):
    S, T = np.asarray(S, dtype=int), np.asarray(T, dtype=int)
    if cls == 'graph': S, T = np.minimum(S, T), np.maximum(S, T)
    o = np.lexsort((T, S)); S, T = S[o], T[o]; W = np.asarray(W, dtype=float)[o] if W is not None else None
    x = {'n': n, 's': S, 't': T, 'w': W, 'names': names}
    def edges(g):
        en = MCell(np.array([[names[i], names[j]] for i, j in zip(S, T)], dtype=object).reshape(-1, 2)) if names else np.column_stack([S + 1.0, T + 1.0]).reshape(-1, 2)
        return MTable([en] + ([W.reshape(-1, 1)] if W is not None else []), ['EndNodes'] + (['Weight'] if W is not None else []))
    nodes = lambda g: MTable([_ccol(names)] if names else [], ['Name'] if names else [], None) if names else MTable([np.zeros((n, 0))], ['Var'])
    return MNew(cls, {'Edges': edges, 'Nodes': nodes}, _GR_M, x=x)
def _gr_adj(g, weighted=True, inf=False):
    x = g.x; A = np.full((x['n'],) * 2, np.inf) if inf else np.zeros((x['n'],) * 2); w = x['w'] if weighted and x['w'] is not None else np.ones(x['s'].size)
    for i, j, v in zip(x['s'], x['t'], w):
        for p, q in ((i, j),) + (((j, i),) if g.cls == 'graph' else ()):
            A[p, q] = min(A[p, q], v) if inf else A[p, q] + (v if p != q or (p, q) == (i, j) else 0)
    return A
def _gr_id(g, v):
    x = g.x
    if type(v) in (str, MStr, MCell):
        r = []
        for q in _cellstrs_any(v):
            if not x['names'] or q not in x['names']: raise MError("Node name '%s' not found." % q)
            r.append(x['names'].index(q))
        return r
    r = [int(q) - 1 for q in _flat(v)]
    if any(q < 0 or q >= x['n'] for q in r): raise MError('Node ID must be a positive integer no greater than the number of nodes.')
    return r
def _gr_out(g, ids): return _ccol([g.x['names'][i] for i in ids], True) if g.x['names'] else _r(np.array([[i + 1.0 for i in ids]]).reshape(1, -1))
@bi('graph', 'digraph')
def _b_graph_dummy(*a, nargout=1): return _gr_build('graph', a)
def _gr_build(cls, a):
    a = [x for x in a if not (type(x) is str and x.lower() in ('omitselfloops', 'upper', 'lower'))]
    if not a: return _gr_make(cls, 0, [], [])
    if type(a[0]) is MTable:
        E = a[0].cols[0]; W = a[0].cols[1].ravel() if len(a[0].cols) > 1 else None; a = [E[:, 0:1] if type(E) is np.ndarray else MCell(E.a[:, :1]), E[:, 1:2] if type(E) is np.ndarray else MCell(E.a[:, 1:2])] + ([W] if W is not None else [])
    if len(a) == 1 or (len(a) == 2 and type(a[1]) in (MCell, MStr) and type(a[0]) is np.ndarray and a[0].shape[0] == a[0].shape[1] == _numel(a[1])):
        A = _mm(a[0]); nm = _cellstrs_any(a[1]) if len(a) > 1 else None
        i, j = np.nonzero(np.triu(A) if cls == 'graph' else A); w = A[i, j]
        if cls == 'graph' and not np.allclose(A, A.T): raise MError('Adjacency matrix must be symmetric.')
        return _gr_make(cls, len(A), i, j, None if np.all(w == 1) and w.size else w, nm)
    s, t = a[0], a[1]; W = _flat(a[2]).astype(float) if len(a) > 2 and _numel(a[2]) else None; nm = None
    if type(s) in (str, MStr, MCell):
        S, T = _cellstrs_any(s), _cellstrs_any(t); nm = _cellstrs_any(a[3]) if len(a) > 3 else list(dict.fromkeys(S + T))
        if len(S) == 1: S = S * len(T)
        if len(T) == 1: T = T * len(S)
        S, T, n = [nm.index(q) for q in S], [nm.index(q) for q in T], len(nm)
    else:
        S, T = _flat(s).astype(int) - 1, _flat(t).astype(int) - 1; S, T = np.broadcast_arrays(S, T); n = int(max(S.max(initial=-1), T.max(initial=-1))) + 1
        if len(a) > 3: nm = _cellstrs_any(a[3]) if type(a[3]) in (MCell, MStr) else None; n = max(n, len(nm) if nm else int(_f(a[3])))
    if W is not None and W.size == 1: W = np.repeat(W, len(S))
    return _gr_make(cls, n, S, T, W, nm)
_BI['digraph'] = lambda *a, nargout=1: _gr_build('digraph', a)
def _gr_paths(g, src, method=None):
    from scipy.sparse.csgraph import bellman_ford, dijkstra
    x = g.x; W = x['w'] if x['w'] is not None and method != 'unweighted' else np.ones(x['s'].size); n = x['n']
    adj = [[] for _ in range(n)]
    for i, j, w in zip(x['s'], x['t'], W):
        adj[i].append((j, w))
        if g.cls == 'graph': adj[j].append((i, w))
    d = np.full(n, np.inf); prev = np.full(n, -1); d[src] = 0
    if (W < 0).any():
        for _ in range(n - 1):
            for i in range(n):
                for j, w in adj[i]:
                    if d[i] + w < d[j]: d[j] = d[i] + w; prev[j] = i
        if any(d[i] + w < d[j] - 1e-12 for i in range(n) for j, w in adj[i]): raise MError('Graph contains a negative cycle.')
        return d, prev
    import heapq
    q = [(0.0, src)]
    while q:
        c, i = heapq.heappop(q)
        if c > d[i]: continue
        for j, w in adj[i]:
            if c + w < d[j]: d[j] = c + w; prev[j] = i; heapq.heappush(q, (d[j], j))
    return d, prev
def _gm_shortest(g, s, t, *a, nargout=1):
    s, t = _gr_id(g, s)[0], _gr_id(g, t)[0]; d, p = _gr_paths(g, s, _o2(a).get('method')); P = []
    if np.isfinite(d[t]):
        P = [t]
        while P[-1] != s: P.append(int(p[P[-1]]))
    R = _gr_out(g, P[::-1]); return (R, float(d[t])) if nargout > 1 else R
def _gm_distances(g, s=None, t=None, *a, nargout=1):
    S = _gr_id(g, s) if s is not None else range(g.x['n']); D = np.array([_gr_paths(g, i)[0] for i in S]); return _r(D[:, _gr_id(g, t)] if t is not None else D)
def _gm_conn(g, *a, nargout=1):
    from scipy.sparse.csgraph import connected_components
    o = _o2(a); k, l = connected_components(_gr_adj(g, False), directed=g.cls == 'digraph', connection=o.get('type', 'strong')); f = {}
    lab = np.array([f.setdefault(v, len(f) + 1.0) for v in l]); r = _r(lab.reshape(1, -1))
    return (r, _r(np.bincount(lab.astype(int))[1:].astype(float).reshape(1, -1))) if nargout > 1 else r
def _gm_deg(k):
    def f(g, *ids, nargout=1):
        x = g.x; r = np.zeros(x['n'])
        if k in ('o', 'b'): np.add.at(r, x['s'], 1)
        if k in ('i', 'b'): np.add.at(r, x['t'], 1)
        return _colv(r[_gr_id(g, ids[0])] if ids else r)
    return f
def _gm_centr(g, typ, *a, nargout=1):
    t = _s(typ).lower(); A = _gr_adj(g, False); n = g.x['n']; o = _o2(a)
    if t in ('degree', 'outdegree'): r = A.sum(1)
    elif t == 'indegree': r = A.sum(0)
    elif t == 'pagerank':
        f = float(o.get('followprobability', 0.85)); d = A.sum(1); P = np.where(d[:, None] > 0, A / np.where(d > 0, d, 1)[:, None], 1.0 / n); r = np.linalg.solve(np.eye(n) - f * P.T, np.full(n, (1 - f) / n)); r /= r.sum()
    elif t == 'eigenvector':
        w, V = np.linalg.eigh(A); r = np.abs(V[:, -1]); r /= r.sum()
    elif t in ('closeness', 'incloseness', 'outcloseness'):
        D = np.array([_gr_paths(g, i, 'unweighted')[0] for i in range(n)]); D = D.T if t == 'incloseness' else D; fin = np.isfinite(D); s = np.where(fin, D, 0).sum(1); k = fin.sum(1) - 1; r = np.where(s > 0, (k / (n - 1)) * k / np.where(s > 0, s, 1), 0) if n > 1 else np.zeros(n)
    elif t == 'betweenness':
        r = np.zeros(n)
        for s in range(n):
            S, P, sg, d, Q = [], [[] for _ in range(n)], np.zeros(n), np.full(n, -1), [s]; sg[s] = 1; d[s] = 0
            while Q:
                v = Q.pop(0); S.append(v)
                for w in np.flatnonzero(A[v]):
                    if d[w] < 0: d[w] = d[v] + 1; Q.append(w)
                    if d[w] == d[v] + 1: sg[w] += sg[v]; P[w].append(v)
            de = np.zeros(n)
            for w in S[::-1]:
                for v in P[w]: de[v] += sg[v] / sg[w] * (1 + de[w])
                if w != s: r[w] += de[w]
        if g.cls == 'graph': r /= 2
    else: raise MError("centrality: type '%s' is not supported." % t)
    return _colv(r)
def _gm_mst(g, *a, nargout=1):
    x = g.x; W = x['w'] if x['w'] is not None else np.ones(x['s'].size); p = list(range(x['n']))
    def find(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    K = []
    for e in np.argsort(W, kind='stable'):
        i, j = find(x['s'][e]), find(x['t'][e])
        if i != j: p[i] = j; K.append(e)
    K = np.array(sorted(K), dtype=int); return _gr_make('graph', x['n'], x['s'][K], x['t'][K], x['w'][K] if x['w'] is not None else None, x['names'])
def _gm_neighbors(g, v, nargout=1, dirn='b'):
    i = _gr_id(g, v)[0]; x = g.x; r = set()
    for s, t in zip(x['s'], x['t']):
        if s == i and dirn in 'bo': r.add(int(t))
        if t == i and dirn in 'bi': r.add(int(s))
    r = sorted(r); return _ccol([x['names'][q] for q in r]) if x['names'] else _colv([q + 1.0 for q in r])
def _gm_search(kind):
    def f(g, s, *a, nargout=1):
        A = _gr_adj(g, False); s = _gr_id(g, s)[0]; seen, out, Q = set(), [], [s]
        while Q:
            v = Q.pop(0) if kind == 'b' else Q.pop()
            if v in seen: continue
            seen.add(v); out.append(v); nb = [int(w) for w in np.flatnonzero(A[v]) if w not in seen]; Q += nb if kind == 'b' else nb[::-1]
        return _ccol([g.x['names'][i] for i in out]) if g.x['names'] else _colv([i + 1.0 for i in out])
    return f
def _gm_topo(g, *a, nargout=1):
    A = _gr_adj(g, False); d = A.sum(0); out = []; Q = [i for i in range(len(A)) if d[i] == 0]
    while Q:
        v = Q.pop(0); out.append(v)
        for w in np.flatnonzero(A[v]):
            d[w] -= A[v, w]
            if d[w] == 0: Q.append(int(w))
    if len(out) < len(A): raise MError('Graph must be acyclic.')
    return _gr_out(g, out)
def _gm_maxflow(g, s, t, *a, nargout=1):
    s, t = _gr_id(g, s)[0], _gr_id(g, t)[0]; C = _gr_adj(g); F = np.zeros_like(C); tot = 0.0
    while True:
        p = {s: s}; Q = [s]
        while Q and t not in p:
            v = Q.pop(0)
            for w in np.flatnonzero(C[v] - F[v] > 1e-12):
                if int(w) not in p: p[int(w)] = v; Q.append(int(w))
        if t not in p: return tot
        f, v = np.inf, t
        while v != s: f = min(f, C[p[v], v] - F[p[v], v]); v = p[v]
        v = t
        while v != s: F[p[v], v] += f; F[v, p[v]] -= f; v = p[v]
        tot += f
def _gm_plot(g, *a, nargout=0):
    x = g.x; n = x['n']; o = _o2(a); A = _gr_adj(g, False); A = ((A + A.T) > 0) * 1.0
    D = np.array([_gr_paths(_gr_make('graph', n, x['s'], x['t']), i)[0] for i in range(n)]) if n else np.zeros((0, 0)); D = np.where(np.isfinite(D), D, (D[np.isfinite(D)].max() if np.isfinite(D).any() else 1) + 1)
    th = 2 * np.pi * np.arange(n) / max(n, 1); P = np.column_stack([np.cos(th), np.sin(th)])
    if 'xdata' in o: P = np.column_stack([_flat(o['xdata']), _flat(o['ydata'])])
    elif o.get('layout', 'force') != 'circle' and n > 2:
        W = np.where(D > 0, 1 / np.maximum(D, 1e-9) ** 2, 0); V = np.diag(W.sum(1)) - W; Vi = np.linalg.pinv(V)
        for _ in range(300):                      # stress majorisation (SMACOF)
            q = np.sqrt(((P[:, None] - P) ** 2).sum(2)); B = -np.where(q > 1e-12, W * D / np.where(q > 1e-12, q, 1), 0); B -= np.diag(B.sum(1)); N = Vi @ B @ P
            if np.abs(N - P).max() < 1e-6: P = N; break
            P = N
    ax = _prep_ax(); c = _COLORORDER[0]
    for i, j in zip(x['s'], x['t']):
        if i != j and g.cls == 'digraph':
            u = P[j] - P[i]; L = np.linalg.norm(u) or 1; u /= L; m = P[i] + 0.55 * L * u; h = 0.06 * np.ptp(P) if n > 1 else .05; q = np.array([-u[1], u[0]])
            ax['traces'].append({'t': 'fill', 'x': _jl(np.array([m[0] + h * u[0], m[0] - h * .5 * q[0], m[0] + h * .5 * q[0]])), 'y': _jl(np.array([m[1] + h * u[1], m[1] - h * .5 * q[1], m[1] + h * .5 * q[1]])), 'color': c, 'edge': 'none', 'alpha': 1, 'legendable': False})
    X = np.column_stack([P[x['s'], 0], P[x['t'], 0], np.full(x['s'].size, np.nan)]).ravel(); Y = np.column_stack([P[x['s'], 1], P[x['t'], 1], np.full(x['s'].size, np.nan)]).ravel()
    h1 = _add_line(ax, X, Y, {'color': c}, {'linewidth': 0.9}); _add_line(ax, P[:, 0], P[:, 1], {'marker': 'o', 'dash': None, 'color': c}, {'markersize': 7.0, 'markerfacecolor': c})
    lb = _cellstrs_any(o['nodelabel']) if 'nodelabel' in o and type(o['nodelabel']) in (MCell, MStr) else (x['names'] or [str(i + 1) for i in range(n)])
    for p, l in zip(P, lb): ax['texts'].append({'x': float(p[0]) + 0.03, 'y': float(p[1]) + 0.03, 'text': l, 'color': '#262626', 'halign': 'left', 'size': None})
    if 'edgelabel' in o:
        e = o['edgelabel']; L = _cellstrs_any(e) if type(e) in (MCell, MStr) else [_num2s(v) for v in _flat(e)]
        for i, j, l in zip(x['s'], x['t'], L): m = (P[i] + P[j]) / 2; ax['texts'].append({'x': float(m[0]), 'y': float(m[1]), 'text': l, 'color': '#404040', 'halign': 'center', 'size': None})
    ax['xticks'] = []; ax['yticks'] = []; _touch()
    return h1 if nargout else None
def _gm_edit(kind):
    def f(g, *a, nargout=1):
        x = g.x; S, T, W, n, nm = list(x['s']), list(x['t']), (list(x['w']) if x['w'] is not None else None), x['n'], (list(x['names']) if x['names'] else None)
        if kind == 'addnode':
            if type(a[0]) in (str, MStr, MCell): q = _cellstrs_any(a[0]); nm = (nm or [str(i + 1) for i in range(n)]) + q; n += len(q)
            else: n += int(_f(a[0]))
        elif kind == 'addedge':
            if nm is not None and type(a[0]) in (str, MStr, MCell):
                for q in _cellstrs_any(a[0]) + _cellstrs_any(a[1]):
                    if q not in nm: nm.append(q); n += 1
                s, t = [nm.index(q) for q in _cellstrs_any(a[0])], [nm.index(q) for q in _cellstrs_any(a[1])]
            else: s, t = [int(v) - 1 for v in _flat(a[0])], [int(v) - 1 for v in _flat(a[1])]; n = max([n] + [q + 1 for q in s + t])
            w = list(_flat(a[2])) if len(a) > 2 else [1.0] * len(s)
            if W is None and len(a) > 2: W = [1.0] * len(S)
            S += s; T += t; W = W + w if W is not None else None
        elif kind == 'rmedge':
            P = {tuple(sorted(p)) if g.cls == 'graph' else p for p in zip(_gr_id(g, a[0]), _gr_id(g, a[1]))}; k = [i for i, p in enumerate(zip(S, T)) if (int(p[0]), int(p[1])) not in P]
            S, T, W = [S[i] for i in k], [T[i] for i in k], ([W[i] for i in k] if W is not None else None)
        else:
            R = set(_gr_id(g, a[0])) if kind == 'rmnode' else set(range(n)) - set(_gr_id(g, a[0])); keep = [i for i in range(n) if i not in R]; mp = {v: i for i, v in enumerate(keep)}; k = [i for i in range(len(S)) if S[i] in mp and T[i] in mp]
            S, T, W, n, nm = [mp[S[i]] for i in k], [mp[T[i]] for i in k], ([W[i] for i in k] if W is not None else None), len(keep), ([nm[i] for i in keep] if nm else None)
        return _gr_make(g.cls, n, S, T, W, nm)
    return f
_GR_M = {'numnodes': lambda g, nargout=1: float(g.x['n']), 'numedges': lambda g, nargout=1: float(g.x['s'].size), 'shortestpath': _gm_shortest, 'distances': _gm_distances, 'conncomp': _gm_conn,
         'degree': _gm_deg('b'), 'indegree': _gm_deg('i'), 'outdegree': _gm_deg('o'), 'centrality': _gm_centr, 'minspantree': _gm_mst, 'neighbors': _gm_neighbors,
         'successors': lambda g, v, nargout=1: _gm_neighbors(g, v, dirn='o'), 'predecessors': lambda g, v, nargout=1: _gm_neighbors(g, v, dirn='i'), 'bfsearch': _gm_search('b'), 'dfsearch': _gm_search('d'), 'toposort': _gm_topo,
         'maxflow': _gm_maxflow, 'plot': _gm_plot, 'addnode': _gm_edit('addnode'), 'addedge': _gm_edit('addedge'), 'rmedge': _gm_edit('rmedge'), 'rmnode': _gm_edit('rmnode'), 'subgraph': _gm_edit('subgraph'),
         'adjacency': lambda g, *a, nargout=1: _BI['sparse'](_r(_gr_adj(g, bool(a)))), 'laplacian': lambda g, nargout=1: _BI['sparse'](_r(np.diag(_gr_adj(g, False).sum(1)) - _gr_adj(g, False))),
         'isdag': lambda g, nargout=1: _gr_isdag(g), 'flipedge': lambda g, nargout=1: _gr_make(g.cls, g.x['n'], g.x['t'], g.x['s'], g.x['w'], g.x['names']),
         'findnode': lambda g, v, nargout=1: _colv([g.x['names'].index(q) + 1.0 if q in (g.x['names'] or []) else 0.0 for q in _cellstrs_any(v)])}
def _gr_isdag(g):
    try: _gm_topo(g); return True
    except MError: return False

# ---------------------------------------------------------------- pdepe and ode15i
@bi('pdepe')
def _b_pdepe(m, pdefun, icfun, bcfun, xmesh, tspan, opts=None, nargout=1):
    from scipy.integrate import solve_ivp
    m = int(_f(m)); x, t = _flat(xmesh).astype(float), _flat(tspan).astype(float); n = x.size
    u0 = np.column_stack([_flat(_callf(icfun, float(v))) for v in x]); p = u0.shape[0]; cv = lambda v: _r(np.asarray(v, dtype=float).reshape(-1, 1))
    xm = (x[1:] + x[:-1]) / 2; h = np.diff(x); zl = x[0] == 0 and m > 0
    vol = np.empty(n); vol[1:-1] = (xm[1:] ** (m + 1) - xm[:-1] ** (m + 1)) / (m + 1); vol[0] = (xm[0] ** (m + 1) - x[0] ** (m + 1)) / (m + 1); vol[-1] = (x[-1] ** (m + 1) - xm[-1] ** (m + 1)) / (m + 1)
    pde = lambda xx, tt, u, du: [np.broadcast_to(_flat(q).astype(float), (p,)) for q in _callf(pdefun, float(xx), float(tt), cv(u), cv(du), nargout=3)]
    def parts(tt, U):
        F, S, C = np.empty((p, n - 1)), np.empty((p, n)), np.empty((p, n)); src = np.zeros((p, n)); cap = np.zeros((p, n))
        for i in range(n - 1):
            um, du = (U[:, i] + U[:, i + 1]) / 2, (U[:, i + 1] - U[:, i]) / h[i]; c, f, s = pde(xm[i], tt, um, du); F[:, i] = f * xm[i] ** m
            wl, wr = (xm[i] ** (m + 1) - x[i] ** (m + 1)) / (m + 1), (x[i + 1] ** (m + 1) - xm[i] ** (m + 1)) / (m + 1)
            src[:, i] += s * wl; src[:, i + 1] += s * wr; cap[:, i] += c * wl; cap[:, i + 1] += c * wr
        return F, src, cap
    def bc(tt, U): return [np.broadcast_to(_flat(q).astype(float), (p,)) for q in _callf(bcfun, float(x[0]), cv(U[:, 0]), float(x[-1]), cv(U[:, -1]), float(tt), nargout=4)]
    pl, ql, pr, qr = bc(t[0], u0); dl, dr = (ql == 0) & (not zl), qr == 0
    G = 1e8 * max(1.0, 1.0 / (t[-1] - t[0]))
    def rhs(tt, y):
        U = y.reshape(p, n, order='C'); F, src, cap = parts(tt, U); pl, ql, pr, qr = bc(tt, U); R = src.copy(); R[:, :-1] += F; R[:, 1:] -= F
        if not zl:
            R[:, 0] -= np.where(ql != 0, -pl / np.where(ql != 0, ql, 1) * x[0] ** m, 0)
        R[:, -1] += np.where(qr != 0, -pr / np.where(qr != 0, qr, 1) * x[-1] ** m, 0)
        D = np.where(cap > 1e-300, R / np.where(cap > 1e-300, cap, 1), G * R)
        D[dl, 0] = -G * pl[dl]; D[dr, -1] = -G * pr[dr]
        return D.ravel()
    for q in np.flatnonzero(dl): u0[q, 0] -= pl[q]
    for q in np.flatnonzero(dr): u0[q, -1] -= pr[q]
    r = solve_ivp(rhs, (t[0], t[-1]), u0.ravel(), method='BDF', t_eval=t, rtol=1e-5, atol=1e-8)
    if not r.success: raise MError('pdepe: time integration has failed (%s).' % r.message)
    Y = r.y.reshape(p, n, -1); out = np.transpose(Y, (2, 1, 0))
    return _r(out[:, :, 0]) if p == 1 else _r(np.asfortranarray(out))
def _i_newton(f, t, y, yp0, tol=1e-12):
    v = yp0.copy()
    for _ in range(50):
        r = f(t, y, v); J = np.empty((r.size, v.size))
        for j in range(v.size):
            h = 1e-7 * max(1, abs(v[j])); q = v.copy(); q[j] += h; J[:, j] = (f(t, y, q) - r) / h
        d = np.linalg.lstsq(J, -r, rcond=None)[0]; v = v + d
        if np.abs(d).max() < tol * (1 + np.abs(v).max()): break
    return v
@bi('ode15i')
def _b_ode15i(fun, tspan, y0, yp0, opts=None, nargout=2):
    """fully implicit F(t, y, y') = 0: variable-step BDF2 with Newton iterations"""
    f = lambda t, y, v: _flat(_callf(fun, float(t), _colv(y), _colv(v))).astype(float)
    ts = _flat(tspan).astype(float); y = _flat(y0).astype(float); yp = _flat(yp0).astype(float); o = opts
    rt = float(_optv(o, 'RelTol', 1e-3) or 1e-3) * 0.02; at = float(_f(_optv(o, 'AbsTol', 1e-6) or 1e-6)) * 0.1
    t0, t1 = ts[0], ts[-1]; sg = 1 if t1 > t0 else -1; T, Y = [t0], [y.copy()]; h = 1e-4 * abs(t1 - t0); t = t0; hp = None; yo = None
    while (t1 - t) * sg > 1e-14 * abs(t1 - t0):
        h = min(h, abs(t1 - t)); H = h * sg
        if yo is None: a, base = 1 / H, -y / H
        else: w = H / hp; a = (1 + 2 * w) / ((1 + w) * H); base = (-(1 + w) * y + w * w / (1 + w) * yo) / H
        pred = y + H * yp if yo is None else y + H * yp; z = pred.copy(); ok = False
        for _ in range(12):
            v = a * z + base; r = f(t + H, z, v); J = np.empty((r.size, z.size))
            for j in range(z.size):
                e = 1e-7 * max(1, abs(z[j])); q = z.copy(); q[j] += e; J[:, j] = (f(t + H, q, a * q + base) - r) / e
            d = np.linalg.lstsq(J, -r, rcond=None)[0]; z = z + d
            if np.abs(d / (np.abs(z) * rt + at)).max() < 1e-2: ok = True; break
        v = a * z + base; e = np.abs((z - (y + H * (yp + v) / 2)) / (np.abs(z) * rt + at)).max() if ok else 1e9
        if e <= 1: yo, hp, t, y, yp = y, H, t + H, z, v; T.append(t); Y.append(y.copy())
        h *= min(2.5, max(0.2, 0.9 * (e + 1e-12) ** (-1 / 3)))
        if h < 1e-14 * max(abs(t), abs(t1 - t0)): raise MError('ode15i: unable to meet integration tolerances without reducing the step size below the smallest value allowed.')
    T, Y = np.array(T), np.array(Y)
    if ts.size > 2:
        from scipy.interpolate import CubicSpline
        s = np.argsort(T); Y = CubicSpline(T[s], Y[s])(ts); T = ts
    if nargout <= 1: return MStruct({'x': _r(T.reshape(1, -1)), 'y': _r(Y.T), 'solver': 'ode15i'})
    return _colv(T), _r(Y)
@bi('decic')
def _b_decic(fun, t0, y0, fy, yp0, fyp, *a, nargout=2):
    f = lambda t, y, v: _flat(_callf(fun, float(t), _colv(y), _colv(v))).astype(float)
    y, v = _flat(y0).astype(float), _flat(yp0).astype(float); n = y.size; fy = _flat(fy) if _numel(fy) else np.zeros(n); fp = _flat(fyp) if _numel(fyp) else np.zeros(n); fr = [i for i in range(n) if not fy[i]] + [n + i for i in range(n) if not fp[i]]; z = np.r_[y, v]
    for _ in range(100):
        r = f(_f(t0), z[:n], z[n:]); J = np.empty((r.size, len(fr)))
        for k, j in enumerate(fr): q = z.copy(); e = 1e-7 * max(1, abs(q[j])); q[j] += e; J[:, k] = (f(_f(t0), q[:n], q[n:]) - r) / e
        d = np.linalg.lstsq(J, -r, rcond=None)[0]; z[fr] += d
        if np.abs(d).max() < 1e-12: break
    return _colv(z[:n]), _colv(z[n:]), float(np.linalg.norm(f(_f(t0), z[:n], z[n:])))

# ---------------------------------------------------------------- problem-based optimization
class MOExpr(object):
    """expression in optimization variables: fn(vals) -> 2-D array; lin = {var: matrix}, c when linear"""
    __slots__ = ('sh', 'fn', 'vars', 'lin', 'c', 'cls', 'nm', 'lb', 'ub', 'typ', 'txt')
    def __init__(self, sh, fn, vars, lin=None, c=None, cls='optim.problemdef.OptimizationExpression', txt=''):
        self.sh, self.fn, self.vars, self.lin, self.c, self.cls, self.txt = sh, fn, dict(vars), lin, c, cls, txt
        self.nm = self.lb = self.ub = self.typ = None
class MOCon(object):
    __slots__ = ('L', 'rel')
    def __init__(self, L, rel): self.L, self.rel = L, rel        # L (<=|==) 0
@bi('optimvar')
def _b_optimvar(name, *a, nargout=1):
    a = list(a); dims = []
    while a and type(a[0]) not in (str, MStr): dims += [int(v) for v in _flat(a.pop(0))]
    dims = tuple(dims + [1]) if len(dims) == 1 else tuple(dims or (1, 1)); o = _o2(a); nm = _s(name); N = int(np.prod(dims))
    v = MOExpr(dims, lambda V: V[nm], {}, {nm: np.eye(N)}, np.zeros(N), 'optim.problemdef.OptimizationVariable', nm)
    b = lambda k, d: np.broadcast_to(_na(o[k]).astype(float) if k in o and _numel(o[k]) else d, dims).copy()
    v.nm, v.lb, v.ub, v.typ = nm, b('lowerbound', -np.inf), b('upperbound', np.inf), _s(o.get('type', 'continuous')).lower(); v.vars = {nm: v}
    return v
def _ox(x):
    if type(x) is MOExpr: return x
    A = np.atleast_2d(np.asarray(_na(x), dtype=float)); return MOExpr(A.shape, lambda V: A, {}, {}, A.ravel(order='F'))
def _ox_bin(a, b, f, kind, txt):
    a, b = _ox(a), _ox(b); vs = {**a.vars, **b.vars}
    sh = np.broadcast_shapes(a.sh, b.sh) if kind != '@' else (np.zeros(a.sh) @ np.zeros(b.sh)).shape if 1 not in (int(np.prod(a.sh)), int(np.prod(b.sh))) else np.broadcast_shapes(a.sh, b.sh)
    if kind == '@' and 1 in (int(np.prod(a.sh)), int(np.prod(b.sh))): kind = '*'; f = np.multiply
    lin = c = None; ex = lambda q: np.arange(int(np.prod(q))).reshape(q, order='F')
    if a.lin is not None and b.lin is not None:
        if kind in '+-':
            s = 1 if kind == '+' else -1; ia, ib = np.broadcast_to(ex(a.sh), sh).ravel(order='F'), np.broadcast_to(ex(b.sh), sh).ravel(order='F'); lin = {k: M[ia] for k, M in a.lin.items()}
            for k, M in b.lin.items(): lin[k] = lin.get(k, 0) + s * M[ib]
            c = a.c[ia] + s * b.c[ib]
        elif not a.lin or not b.lin:
            K, L, left = (a, b, True) if not a.lin else (b, a, False)
            if kind == '*' or (kind == '/' and L is a):
                ik, il = np.broadcast_to(ex(K.sh), sh).ravel(order='F'), np.broadcast_to(ex(L.sh), sh).ravel(order='F'); w = K.c[ik] if kind == '*' else 1 / K.c[ik]; lin = {k: M[il] * w[:, None] for k, M in L.lin.items()}; c = L.c[il] * w
            elif kind == '@':
                C = K.c.reshape(K.sh, order='F'); T = np.kron(np.eye(L.sh[1]), C) if left else np.kron(C.T, np.eye(L.sh[0])); lin = {k: T @ M for k, M in L.lin.items()}; c = T @ L.c
    return MOExpr(sh, lambda V: f(a.fn(V), b.fn(V)), vs, lin, c, txt=txt)
def _ox_un(x, f, sh=None, T=None, txt=''):
    lin = {k: T @ M for k, M in x.lin.items()} if T is not None and x.lin is not None else None
    return MOExpr(sh or x.sh, lambda V: f(x.fn(V)), x.vars, lin, T @ x.c if lin is not None else None, txt=txt)
def _ox_hook(op, f, kind):
    f0 = globals().get(op)
    if f0 is None: return
    def g(a, b):
        if type(a) is MOExpr or type(b) is MOExpr:
            if kind in ('<', '>', '='): return MOCon(_ox_bin(a, b, np.subtract, '-', '') if kind != '>' else _ox_bin(b, a, np.subtract, '-', ''), '==' if kind == '=' else '<=')
            return _ox_bin(a, b, f, kind, '')
        return f0(a, b)
    globals()[op] = g
for _o, _gq, _k in (('_plus', np.add, '+'), ('_minus', np.subtract, '-'), ('_times', np.multiply, '*'), ('_rdiv', np.divide, '/'), ('_rdivide', np.divide, '/'), ('_mtimes', np.matmul, '@'), ('_mul', np.matmul, '@'), ('_mrdiv', np.divide, '/'), ('_mrdivide', np.divide, '/'), ('_div', np.divide, '/'),
                   ('_pow', np.power, '^'), ('_power', np.power, '^'), ('_mpow', np.power, '^'), ('_mpower', np.power, '^'), ('_le', None, '<'), ('_ge', None, '>'), ('_eq', None, '=')):
    _ox_hook(_o, _gq, _k)
for _o in ('_uminus', '_neg'):
    if _o in globals():
        def _mk_neg(f0): return lambda a: _ox_un(a, np.negative, None, -np.eye(int(np.prod(a.sh)))) if type(a) is MOExpr else f0(a)
        globals()[_o] = _mk_neg(globals()[_o])
for _o in ('_transpose', '_ctranspose', '_tr', '_ctr'):
    if _o in globals():
        def _mk_tr(f0):
            def g(a):
                if type(a) is not MOExpr: return f0(a)
                p = np.arange(int(np.prod(a.sh))).reshape(a.sh, order='F').T.ravel(order='F'); return _ox_un(a, np.transpose, a.sh[::-1], np.eye(p.size)[p])
            return g
        globals()[_o] = _mk_tr(globals()[_o])
def _ox_bi(name, mk):
    f0 = _BI.get(name)
    def g(x=None, *a, nargout=1):
        if type(x) is MOExpr: return mk(x, *a)
        return f0(x, *a, nargout=nargout)
    _BI[name] = g
def _ox_sum(x, dim=None, *a):
    I = np.arange(int(np.prod(x.sh))).reshape(x.sh, order='F')
    if type(dim) is str or (dim is None and 1 in x.sh): return _ox_un(x, lambda v: np.array([[v.sum()]]), (1, 1), np.ones((1, I.size)))
    d = 0 if dim is None else int(_f(dim)) - 1; sh = (1, x.sh[1]) if d == 0 else (x.sh[0], 1); J = I if d == 0 else I.T; T = np.zeros((J.shape[1], I.size))
    for k in range(J.shape[1]): T[k, J[:, k]] = 1
    return _ox_un(x, lambda v: v.sum(axis=d, keepdims=True), sh, T)
_ox_bi('sum', _ox_sum); _ox_bi('mean', lambda x, *a: _ox_bin(_ox_sum(x), float(1 / np.prod(x.sh)), np.multiply, '*', ''))
_ox_bi('prod', lambda x, *a: _ox_un(x, lambda v: np.array([[v.prod()]]), (1, 1))); _ox_bi('dot', lambda x, y, *a: _ox_sum(_ox_bin(x, y, np.multiply, '*', '')))
_ox_bi('norm', lambda x, *a: _ox_un(x, lambda v: np.array([[np.sqrt((v ** 2).sum())]]), (1, 1)))
for _k, _gq in (('exp', np.exp), ('log', np.log), ('sqrt', np.sqrt), ('sin', np.sin), ('cos', np.cos), ('tan', np.tan), ('abs', np.abs), ('tanh', np.tanh), ('atan', np.arctan)):
    _ox_bi(_k, (lambda q: lambda x: _ox_un(x, q))(_gq))
@bi('fcn2optimexpr')
def _b_fcn2optimexpr(f, *a, nargout=1):
    vs = {}
    for x in a:
        if type(x) is MOExpr: vs.update(x.vars)
    fn = lambda V: np.atleast_2d(np.asarray(_na(_callf(f, *[_r(x.fn(V)) if type(x) is MOExpr else x for x in a])), dtype=float))
    return MOExpr(fn({k: np.ones(v.sh) for k, v in vs.items()}).shape, fn, vs)
_idx_num0 = _idx
def _idx(A, args, nargout=1):
    if type(A) is MOExpr:
        if type(args) is not list: args = args(A)
        I = _idx_num0(_r(np.arange(1.0, np.prod(A.sh) + 1).reshape(A.sh, order='F')), args); I = np.atleast_2d(np.asarray(_na(I))).astype(int) - 1; p = I.ravel(order='F')
        return _ox_un(A, lambda v: v.ravel(order='F')[p].reshape(I.shape, order='F'), I.shape, np.eye(int(np.prod(A.sh)))[p])
    return _idx_num0(A, args, nargout)
_shape_num0 = _shape
def _shape(x): return tuple(x.sh) if type(x) is MOExpr else (tuple(x.L.sh) if type(x) is MOCon else _shape_num0(x))
_class_num0 = _class
def _class(x): return x.cls if type(x) is MOExpr else ('optim.problemdef.OptimizationConstraint' if type(x) is MOCon else _class_num0(x))
_dispstr_num0 = _dispstr
def _dispstr(name, x):
    if type(x) in (MOExpr, MOCon): return '%s = \n\n  %s %s\n\n' % (name, _szstr(_shape(x)), _class(x).split('.')[-1])
    return _dispstr_num0(name, x)
_fld_num0 = _fld
def _fld(S, name):
    if type(S) is MOExpr and S.nm: return {'Name': S.nm, 'LowerBound': _r(S.lb), 'UpperBound': _r(S.ub), 'Type': S.typ}[name if type(name) is str else _s(name)]
    return _fld_num0(S, name)
_setv_num0 = _setv
def _setv(cur, own, path, rhs):
    if type(cur) is MOExpr and cur.nm and path[0][0] == '.':
        n = path[0][1] if type(path[0][1]) is str else _s(path[0][1]); k = {'LowerBound': 'lb', 'UpperBound': 'ub'}.get(n)
        if k is None: raise MError("Unable to set property '%s'." % n)
        v = rhs if len(path) == 1 else _setv(_r(getattr(cur, k)), False, path[1:], rhs); setattr(cur, k, np.broadcast_to(_na(v).astype(float), cur.sh).copy()); return cur
    if (cur is None or (type(cur) is np.ndarray and cur.size == 0)) and type(rhs) in (MOCon, MOExpr) and path[0][0] == '()': raise MError('Indexed assignment into optimization arrays is not supported here; build the array with vectorized expressions or [ ].')
    return _setv_num0(cur, own, path, rhs)
def _oc_cat(items, vertical):
    if all(type(x) is MOCon for x in items):
        return MStruct({'c%d' % (i + 1): x for i, x in enumerate(items)})
    E_ = [_ox(x) for x in items if type(x) is MOExpr or _numel(x)]; f = np.vstack if vertical else np.hstack; fn = lambda V: f([e.fn(V) for e in E_]); vs = {}
    for e in E_: vs.update(e.vars)
    sh = f([np.zeros(e.sh) for e in E_]).shape; lin = c = None
    if all(e.lin is not None for e in E_):
        off, I = 0, []
        for e in E_: k = int(np.prod(e.sh)); I.append(np.arange(off, off + k).reshape(e.sh, order='F')); off += k
        p = f(I).ravel(order='F'); lin = {}
        for v in {k for e in E_ for k in e.lin}: m = next(e.lin[v].shape[1] for e in E_ if v in e.lin); lin[v] = np.vstack([e.lin.get(v, np.zeros((int(np.prod(e.sh)), m))) for e in E_])[p]
        c = np.concatenate([e.c for e in E_])[p]
    return MOExpr(sh, fn, vs, lin, c)
_hcat_num0, _vcat_num0 = _hcat, _vcat
def _hcat(items):
    items = list(items); return _oc_cat(items, False) if any(type(x) in (MOExpr, MOCon) for x in items) else _hcat_num0(items)
def _vcat(items):
    items = list(items); return _oc_cat(items, True) if any(type(x) in (MOExpr, MOCon) for x in items) else _vcat_num0(items)
@bi('optimproblem', 'eqnproblem')
def _b_optimproblem(*a, nargout=1):
    o = _o2(a); g = lambda k, d: o.get(k, d)
    return MNew('optim.problemdef.OptimizationProblem', {'Description': g('description', ''), 'ObjectiveSense': g('objectivesense', 'minimize'), 'Objective': g('objective', _E()), 'Constraints': g('constraints', MStruct()), 'Equations': g('equations', MStruct())}, {'solve': _op_solve, 'show': _op_show, 'prob2struct': _op_struct}, handle=True)
def _op_cons(P):
    out = []
    for S in (P.f['Constraints'], P.f['Equations']):
        if type(S) is MOCon: out.append(('c', S))
        elif type(S) is MStruct: out += [(k, c) for k, c in S.f.items() if type(c) is MOCon]
    return out
def _op_mats(P):
    obj = P.f['Objective']; obj = obj if type(obj) is MOExpr else None; C = _op_cons(P); vs = dict(obj.vars) if obj else {}
    for _, c in C: vs.update(c.L.vars)
    names = sorted(vs); off = {}; n = 0
    for k in names: off[k] = n; n += int(np.prod(vs[k].sh))
    split = lambda x: {k: x[off[k]:off[k] + int(np.prod(vs[k].sh))].reshape(vs[k].sh, order='F') for k in names}
    row = lambda e: sum((np.pad(M, ((0, 0), (off[k], n - off[k] - M.shape[1]))) for k, M in e.lin.items()), np.zeros((int(np.prod(e.sh)), n)))
    return obj, C, vs, names, n, split, row
def _op_struct(P, *a, nargout=1):
    obj, C, vs, names, n, split, row = _op_mats(P); f = lambda q: [c for _, c in C if c.rel == q and c.L.lin is not None]; st = lambda L, q: _r(np.vstack(q)) if L else _E()
    I, Q = f('<='), f('=='); return MStruct({'f': _colv(row(obj)[0]) if obj is not None and obj.lin is not None else _E(), 'Aineq': st(I, [row(c.L) for c in I]), 'bineq': st(I, [-c.L.c.reshape(-1, 1) for c in I]), 'Aeq': st(Q, [row(c.L) for c in Q]), 'beq': st(Q, [-c.L.c.reshape(-1, 1) for c in Q]),
                                             'lb': _colv(np.concatenate([vs[k].lb.ravel(order='F') for k in names])), 'ub': _colv(np.concatenate([vs[k].ub.ravel(order='F') for k in names]))})
def _op_show(P, nargout=0):
    obj, C, vs, *_ = _op_mats(P); _EMIT[0]('out', '\n  OptimizationProblem : %s\n\n\tSolve for:\n       %s\n\n\t%d constraint group(s)\n\n' % (P.f['Description'], ', '.join(sorted(vs)), len(C)))
def _op_solve(P, x0=None, *a, nargout=1):
    from scipy import optimize as so
    obj, C, vs, names, n, split, row = _op_mats(P); sg = -1.0 if _s(P.f['ObjectiveSense']).lower().startswith('max') else 1.0
    lb, ub = np.concatenate([vs[k].lb.ravel(order='F') for k in names]), np.concatenate([vs[k].ub.ravel(order='F') for k in names]); integ = np.concatenate([np.full(int(np.prod(vs[k].sh)), vs[k].typ == 'integer') for k in names])
    linc = all(c.L.lin is not None for _, c in C); start = np.concatenate([_na(x0.f[k]).astype(float).ravel(order='F') for k in names]) if type(x0) is MStruct else None; flag, solver = 1.0, 'fmincon'
    if (obj is None or obj.lin is not None) and linc:
        c = sg * row(obj)[0] if obj is not None else np.zeros(n); I, Q = [row(q.L) for _, q in C if q.rel == '<='], [row(q.L) for _, q in C if q.rel == '==']; bi_, be = [-q.L.c for _, q in C if q.rel == '<='], [-q.L.c for _, q in C if q.rel == '==']
        cons = ([so.LinearConstraint(np.vstack(I), -np.inf, np.concatenate(bi_))] if I else []) + ([so.LinearConstraint(np.vstack(Q), np.concatenate(be), np.concatenate(be))] if Q else [])
        r = so.milp(c, constraints=cons, bounds=so.Bounds(lb, ub), integrality=integ.astype(int)); solver = 'intlinprog' if integ.any() else 'linprog'
        flag = {0: 1.0, 2: -2.0, 3: -3.0}.get(r.status, 0.0); x = r.x
    else:
        if integ.any(): raise MError('Nonlinear problems with integer variables are not supported in this simulator.')
        F = (lambda z: sg * float(obj.fn(split(z)).ravel()[0])) if obj is not None else (lambda z: 0.0)
        if start is None: start = np.where(np.isfinite(lb) & np.isfinite(ub), (lb + ub) / 2, np.where(np.isfinite(lb), lb + 1, np.where(np.isfinite(ub), ub - 1, 0.0)))
        if obj is None and all(q.rel == '==' for _, q in C):
            r = so.least_squares(lambda z: np.concatenate([q.L.fn(split(z)).ravel() for _, q in C]), np.clip(start, lb, ub), bounds=(lb, ub), xtol=1e-14, ftol=1e-14, gtol=1e-14); x = r.x; solver = 'fsolve'; flag = 1.0 if np.abs(r.fun).max() < 1e-6 else -2.0
        else:
            cons = [{'type': 'ineq' if q.rel == '<=' else 'eq', 'fun': (lambda q: lambda z: (-1 if q.rel == '<=' else 1) * q.L.fn(split(z)).ravel())(q)} for _, q in C]
            r = so.minimize(F, np.clip(start, lb, ub), method='SLSQP', bounds=list(zip([None if v == -np.inf else v for v in lb], [None if v == np.inf else v for v in ub])), constraints=cons, options={'maxiter': 1000, 'ftol': 1e-12}); x = r.x
            bad = max([0.0] + [float(np.max(q.L.fn(split(x)) if q.rel == '<=' else np.abs(q.L.fn(split(x))))) for _, q in C]); flag = 1.0 if bad < 1e-6 and (r.success or r.status == 8) else -2.0; solver = 'fmincon' if C or np.isfinite(lb).any() or np.isfinite(ub).any() else 'fminunc'
    if x is None or flag < 0: S = MStruct({k: _E() for k in names}); fv = _E(); _EMIT[0]('out', '\nNo feasible solution found.\n\n' if flag != -3 else '\nProblem is unbounded.\n\n')
    else: x = np.where(integ, np.round(x), x); S = MStruct({k: _r(v) for k, v in split(x).items()}); fv = float(obj.fn(split(x)).ravel()[0]) if obj is not None else 0.0
    return (S, fv, flag, MStruct({'solver': solver}))[:nargout] if nargout > 1 else S
@bi('evaluate')
def _b_evaluate(e, S, nargout=1): return _r(e.fn({k: np.atleast_2d(np.asarray(_na(v), dtype=float)).reshape(e.vars[k].sh) if k in e.vars else None for k, v in S.f.items()}))

# ---------------------------------------------------------------- more solvers
@bi('secondordercone')
def _b_soc(A, b, d, gamma, nargout=1): return MNew('optim.coneprog.SecondOrderConeConstraint', {'A': A, 'b': b, 'd': d, 'gamma': gamma})
@bi('coneprog')
def _b_coneprog(f, soc, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, *a, nargout=1):
    from scipy import optimize as so
    c = _flat(f).astype(float); n = c.size; cones = [soc] if type(soc) is MNew else (list(soc.a.ravel()) if type(soc) is MCell else [soc]); K = []
    e = lambda v: v is not None and _numel(v) > 0
    for q in cones: K.append((_mm(q.f['A']), _flat(q.f['b']).astype(float), _flat(q.f['d']).astype(float), _f(q.f['gamma'])))
    # barrier path following on s = d'x - gamma, s^2 - |Ax - b|^2 > 0
    Ai = _mm(A) if e(A) else np.zeros((0, n)); bi_ = _flat(b).astype(float) if e(b) else np.zeros(0)
    if e(lb): L = _flat(lb).astype(float); k = np.isfinite(L); Ai = np.vstack([Ai, -np.eye(n)[k]]); bi_ = np.r_[bi_, -L[k]]
    if e(ub): U = _flat(ub).astype(float); k = np.isfinite(U); Ai = np.vstack([Ai, np.eye(n)[k]]); bi_ = np.r_[bi_, U[k]]
    Ae = _mm(Aeq) if e(Aeq) else np.zeros((0, n)); be = _flat(beq).astype(float) if e(beq) else np.zeros(0)
    xp = np.linalg.lstsq(Ae, be, rcond=None)[0] if len(Ae) else np.zeros(n)
    from scipy.linalg import null_space
    Z = null_space(Ae) if len(Ae) else np.eye(n)
    def slack(x): return np.r_[[d @ x - g - np.linalg.norm(M @ x - v) for M, v, d, g in K], bi_ - Ai @ x]
    r = so.minimize(lambda z: -z[-1], np.r_[np.zeros(Z.shape[1]), slack(xp).min() - 1], method='SLSQP', constraints=[{'type': 'ineq', 'fun': lambda z: slack(xp + Z @ z[:-1]) - z[-1]}, {'type': 'ineq', 'fun': lambda z: 1 - z[-1]}], options={'maxiter': 500})
    x = xp + Z @ r.x[:-1]
    if slack(x).min() <= 1e-9:
        if slack(x).min() < -1e-7: return ((_E(), _E(), -2.0) + (MStruct(),))[:max(nargout, 1)] if nargout > 1 else _E()
    def bar(x, t):
        g, H, v = t * c, np.zeros((n, n)), t * c @ x
        for M, q, d, gm in K:
            s, u = d @ x - gm, M @ x - q; w = s * s - u @ u
            if s <= 0 or w <= 0: return np.inf, g, H
            gw = 2 * s * d - 2 * M.T @ u; v -= math.log(w); g = g - gw / w; H = H + np.outer(gw, gw) / w ** 2 - (2 * np.outer(d, d) - 2 * M.T @ M) / w
        s = bi_ - Ai @ x
        if (s <= 0).any(): return np.inf, g, H
        return v - np.log(s).sum(), g + Ai.T @ (1 / s), H + (Ai.T / s ** 2) @ Ai
    t = 1.0; m = 2 * len(K) + len(bi_)
    while m / t > 1e-9:
        for _ in range(60):
            v, g, H = bar(x, t); gz = Z.T @ g; st = -np.linalg.lstsq(Z.T @ H @ Z, gz, rcond=None)[0]
            if -gz @ st < 1e-10: break
            s = 1.0; dx = Z @ st
            while s > 1e-14 and not bar(x + s * dx, t)[0] <= v + 1e-4 * s * gz @ st: s *= .5
            x = x + s * dx
            if np.abs(x).max() > 1e12: return (_E(), -np.inf, -3.0)[:nargout] if nargout > 1 else _E()
        t *= 8
    return (_colv(x), float(c @ x), 1.0, MStruct({'iterations': 0.0}))[:nargout] if nargout > 1 else _colv(x)
@bi('fgoalattain')
def _b_fgoalattain(fun, x0, goal, weight, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, nonlcon=None, opts=None, nargout=1):
    from scipy import optimize as so
    sh = _na(x0).shape; n = int(np.prod(sh)); F = lambda x: _flat(_callf(fun, _shape_like(x, sh))).astype(float); g, w = _flat(goal).astype(float), _flat(weight).astype(float); e = lambda v: v is not None and _numel(v) > 0
    X0 = _vecx(x0); q0 = (F(X0) - g) / np.where(w == 0, 1, w); C = [{'type': 'ineq', 'fun': lambda z: g + w * z[-1] - F(z[:-1])}]
    if e(A): Am, bm = _mm(A), _flat(b); C.append({'type': 'ineq', 'fun': lambda z: bm - Am @ z[:-1]})
    if e(Aeq): Aq, bq = _mm(Aeq), _flat(beq); C.append({'type': 'eq', 'fun': lambda z: Aq @ z[:-1] - bq})
    if nonlcon is not None and type(nonlcon) is MFunc:
        C += [{'type': 'ineq', 'fun': lambda z: -_nonlcon_vals(nonlcon, z[:-1], sh)[0]}, {'type': 'eq', 'fun': lambda z: _nonlcon_vals(nonlcon, z[:-1], sh)[1]}]
    L = _vecx(lb) if e(lb) else np.full(n, -np.inf); U = _vecx(ub) if e(ub) else np.full(n, np.inf); fin = lambda v: float(v) if np.isfinite(v) else None
    r = so.minimize(lambda z: z[-1], np.r_[X0, q0.max()], method='SLSQP', constraints=C, bounds=[(fin(p), fin(q)) for p, q in zip(L, U)] + [(None, None)], options={'maxiter': 1000, 'ftol': 1e-12})
    x = r.x[:-1]; o = (_shape_like(x, sh), _r(F(x).reshape(1, -1)), float(r.x[-1]), 1.0 if r.success else 0.0); return o[:nargout] if nargout > 1 else o[0]
def _global_opts(a):
    o = next((x for x in a if type(x) is MStruct), None); return o, _o2([x for x in a if type(x) is not MStruct])
def _gp_minimise(f, lo, hi, isint, N, seeds=None, con=None):
    """minimise an expensive function: Latin-hypercube start, Gaussian-process surrogate, expected improvement"""
    from scipy.stats import norm
    from scipy import optimize as so
    d = lo.size; rs = _R.rs; sc = lambda u: np.where(isint, np.round(lo + u * (hi - lo)), lo + u * (hi - lo)); n0 = min(max(4, 2 * d + 2), max(N // 2, 2))
    U = [(np.array([p for p in q]) - lo) / np.where(hi > lo, hi - lo, 1) for q in (seeds or [])] + list(np.column_stack([(rs.permutation(n0) + rs.random_sample(n0)) / n0 for _ in range(d)])); U = U[:max(n0, len(seeds or []))]; Y = [f(sc(u)) for u in U]
    def fit(X, y, l):
        K = np.exp(-0.5 * ((X[:, None] - X) ** 2).sum(2) / l ** 2) + 1e-6 * np.eye(len(X)); L = np.linalg.cholesky(K); a = np.linalg.solve(L.T, np.linalg.solve(L, y)); s2 = max(y @ a / len(y), 1e-12); return L, a, s2, -0.5 * len(y) * math.log(s2) - np.log(np.diag(L)).sum()
    while len(Y) < N:
        X, y = np.array(U), np.array(Y); ok = np.isfinite(y); y = np.where(ok, y, y[ok].max() if ok.any() else 0); mu, sd = y.mean(), y.std() or 1; z = (y - mu) / sd
        ls = max((0.05, 0.1, 0.2, 0.35, 0.6, 1.0, 2.0), key=lambda l: fit(X, z, l)[3]); L, a, s2, _ = fit(X, z, ls)
        def ei(u):
            k = np.exp(-0.5 * ((np.atleast_2d(u)[:, None] - X) ** 2).sum(2) / ls ** 2); m = k @ a; v = np.linalg.solve(L, k.T); s = np.sqrt(np.maximum(s2 * (1 - (v ** 2).sum(0)), 1e-14)); q = (z.min() - 0.01 - m) / s; return s * (q * norm.cdf(q) + norm.pdf(q))
        C = np.vstack([rs.random_sample((400 * d, d)), np.clip(X[np.argmin(z)] + 0.05 * rs.standard_normal((60, d)), 0, 1)]); u = C[int(np.argmax(ei(C)))]; r = so.minimize(lambda q: -float(ei(q)[0]), u, bounds=[(0, 1)] * d, method='L-BFGS-B', options={'maxiter': 30}); u = r.x if -r.fun >= ei(u)[0] else u
        if min(np.abs(sc(u) - sc(q)).max() for q in U) < 1e-10: u = rs.random_sample(d)
        U.append(u); Y.append(f(sc(u)))
    k = int(np.nanargmin(np.where(np.isfinite(Y), Y, np.inf)))
    return sc(U[k]), float(Y[k]), np.array([sc(u) for u in U]), np.array(Y)
@bi('surrogateopt')
def _b_surrogateopt(fun, lb, ub, intcon=None, *a, nargout=1):
    from scipy import optimize as so
    L, U = _vecx(lb), _vecx(ub); sh = _na(lb).shape; isint = np.zeros(L.size, bool); opts = next((x for x in (intcon,) + a if type(x) is MStruct), None)
    if intcon is not None and type(intcon) is not MStruct and _numel(intcon): isint[_flat(intcon).astype(int) - 1] = True
    def f(x):
        r = _callf(fun, _shape_like(x, sh))
        if type(r) is MStruct: g = _flat(r.f['Ineq']) if 'Ineq' in r.f and _numel(r.f['Ineq']) else np.zeros(0); return float(_f(r.f['Fval'])) + 1e4 * float(np.maximum(g, 0).sum())
        return float(_f(r))
    N = int(_optv(opts, 'MaxFunctionEvaluations', 0) or 0) or max(200, 50 * L.size); G = min(N, 60 + 10 * L.size); x, v, X, Y = _gp_minimise(f, L, U, isint, G); cnt = G
    if not isint.any() and N > G:
        r = so.minimize(f, x, method='Nelder-Mead', bounds=list(zip(L, U)), options={'maxfev': N - G, 'xatol': 1e-8, 'fatol': 1e-10}); cnt += r.nfev
        if r.fun < v: x, v = r.x, float(r.fun)
    o = (_shape_like(x, sh), v, 0.0, MStruct({'funccount': float(cnt), 'elapsedtime': 0.0})); return o[:nargout] if nargout > 1 else o[0]
@bi('optimizableVariable')
def _b_optvariable(name, rng, *a, nargout=1):
    o = _o2(a); return MNew('optimizableVariable', {'Name': _s(name), 'Range': rng, 'Type': _s(o.get('type', 'categorical' if type(rng) in (MCell, MStr) else 'real')), 'Transform': _s(o.get('transform', 'none')), 'Optimize': True})
@bi('bayesopt')
def _b_bayesopt(fun, vars_, *a, nargout=1):
    vs = [vars_] if type(vars_) is MNew else [v for v in vars_.a.ravel(order='F')]; o = _o2(a); lo, hi, it, cats = [], [], [], []
    for v in vs:
        t = v.f['Type']; c = _cellstrs_any(v.f['Range']) if t == 'categorical' else None; r = (0.0, len(c) - 1.0) if c else [float(q) for q in _flat(v.f['Range'])]; lg = v.f['Transform'] == 'log'; lo.append(math.log(r[0]) if lg else r[0]); hi.append(math.log(r[1]) if lg else r[1]); it.append(t in ('integer', 'categorical') and not lg); cats.append(c)
    def tab(x):
        c = []
        for v, q, k in zip(vs, x, cats): q = math.exp(q) if v.f['Transform'] == 'log' else q; c.append(MCat(np.array([[int(q)]]), k) if k else np.array([[round(q) if v.f['Type'] == 'integer' else q]], dtype=float))
        return MTable(c, [v.f['Name'] for v in vs])
    x, f, X, Y = _gp_minimise(lambda x: _f(_callf(fun, tab(x))), np.array(lo), np.array(hi), np.array(it), int(_f(o.get('maxobjectiveevaluations', 30.0))))
    if _t(o['verbose']) if 'verbose' in o else True: _EMIT[0]('out', '\nOptimization completed: %d function evaluations.\nBest observed objective function value = %s\n\n' % (len(Y), _g(f, 5)))
    return MNew('BayesianOptimization', {'XAtMinObjective': tab(x), 'MinObjective': f, 'XTrace': _vcat([tab(q) for q in X]), 'ObjectiveTrace': _colv(Y), 'NumObjectiveEvaluations': float(len(Y))}, {'bestPoint': lambda s, *k, nargout=1: s.f['XAtMinObjective']})

# ---------------------------------------------------------------- more plots
@bi('stackedplot')
def _b_stackedplot(*a, nargout=0):
    T = a[0]
    if type(T) is MTable:
        k0 = 1 if T.rt else 0; x = T.cols[0] if T.rt else None; ys = [(n, c) for n, c in zip(T.names[k0:], T.cols[k0:]) if type(c) is np.ndarray]
    else:
        M = a[1] if len(a) > 1 and type(a[1]) is np.ndarray else T; x = T if M is not T else None; M = _mm(M); ys = [('Column %d' % (j + 1), M[:, j:j + 1]) for j in range(M.shape[1])]
    n = len(ys)
    for i, (nm, y) in enumerate(ys):
        _BI['subplot'](float(n), 1.0, float(i + 1)); _BI['plot'](*([_r(y)] if x is None else [x, _r(y)])); _BI['ylabel'](nm)
@bi('plotmatrix')
def _b_plotmatrix(X, Y=None, *a, nargout=0):
    X = _mm(X); Z = X if Y is None or type(Y) is str else _mm(Y); r, c = Z.shape[1], X.shape[1]
    for i in range(r):
        for j in range(c):
            _BI['subplot'](float(r), float(c), float(i * c + j + 1))
            if Z is X and i == j: _BI['histogram'](_r(X[:, j]))
            else: _BI['scatter'](_colv(X[:, j]), _colv(Z[:, i]), 6.0, 'filled')
@bi('contour3')
def _b_contour3(*a, nargout=0):
    a = [x for x in a if type(x) is not str]; Z = _mm(a[-1] if len(a) in (1, 3) else a[-2]); X, Y = (_mm(a[0]), _mm(a[1])) if len(a) >= 3 else np.meshgrid(np.arange(1.0, Z.shape[1] + 1), np.arange(1.0, Z.shape[0] + 1)); X, Y = np.broadcast_arrays(X if X.shape == Z.shape else X.reshape(1, -1), Y if Y.shape == Z.shape else Y.reshape(-1, 1)) if X.shape != Z.shape else (X, Y)
    L = _flat(a[-1]) if len(a) in (2, 4) else np.array([10.0]); lv = np.linspace(Z.min(), Z.max(), int(L[0]) + 2)[1:-1] if L.size == 1 else L; ax = _prep_ax(); ax['is3d'] = True
    for k, v in enumerate(lv):
        for P in _contour_segments(X, Y, Z, v): _add_line(ax, P[:, 0], P[:, 1], {'color': _COLORORDER[k % 7]}, {}, z=np.full(len(P), v))
    _touch()
def _contour_segments(X, Y, Z, v):
    seg = []
    for i in range(Z.shape[0] - 1):
        for j in range(Z.shape[1] - 1):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; p = []
            for a, b in zip(c, c[1:] + c[:1]):
                za, zb = Z[a] - v, Z[b] - v
                if za * zb < 0: t = za / (za - zb); p.append((X[a] + t * (X[b] - X[a]), Y[a] + t * (Y[b] - Y[a])))
            for q in range(0, len(p) - 1, 2): seg += [p[q], p[q + 1], (np.nan, np.nan)]
    return [np.array(seg)] if seg else []
@bi('isosurface')
def _b_isosurface(*a, nargout=0):
    a = [x for x in a if type(x) is not str]
    if len(a) >= 4: X, Y, Z, V = [_na(q).astype(float) for q in a[:4]]; iso = _f(a[4]) if len(a) > 4 else float(V.mean())
    else: V = _na(a[0]).astype(float); iso = _f(a[1]) if len(a) > 1 else float(V.mean()); Y, X, Z = np.meshgrid(*[np.arange(1.0, s + 1) for s in V.shape], indexing='ij')
    P = np.stack([X, Y, Z], -1); cor = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]; tet = [(0, 5, 1, 6), (0, 1, 2, 6), (0, 2, 3, 6), (0, 3, 7, 6), (0, 7, 4, 6), (0, 4, 5, 6)]; T = []
    lo, hi = [np.full(tuple(s - 1 for s in V.shape), q) for q in (np.inf, -np.inf)]; S = tuple(s - 1 for s in V.shape)
    for c in cor: v = V[c[0]:c[0] + S[0], c[1]:c[1] + S[1], c[2]:c[2] + S[2]]; lo, hi = np.minimum(lo, v), np.maximum(hi, v)
    for i, j, k in np.argwhere((lo < iso) & (hi >= iso)):
        p = [P[i + c[0], j + c[1], k + c[2]] for c in cor]; w = [V[i + c[0], j + c[1], k + c[2]] - iso for c in cor]
        for t in tet:
            I, O = [q for q in t if w[q] >= 0], [q for q in t if w[q] < 0]; m = lambda q, r: p[q] + (p[r] - p[q]) * (w[q] / (w[q] - w[r]))
            if len(I) == 1 or len(O) == 1: s, r = (I[0], O) if len(I) == 1 else (O[0], I); T.append([m(s, q) for q in r])
            elif len(I) == 2: a1, a2, b1, b2 = m(I[0], O[0]), m(I[0], O[1]), m(I[1], O[0]), m(I[1], O[1]); T += [[a1, a2, b1], [b1, a2, b2]]
    T = np.array(T).reshape(-1, 3, 3); VT = T.reshape(-1, 3)
    if nargout: F = np.arange(1.0, len(VT) + 1).reshape(-1, 3); return MStruct({'vertices': _r(VT), 'faces': _r(F)}) if nargout == 1 else (_r(F), _r(VT))
    ax = _prep_ax(); ax['is3d'] = True; ax['traces'].append({'t': 'mesh3', 'x': _jl(VT[:, 0]), 'y': _jl(VT[:, 1]), 'z': _jl(VT[:, 2]), 'color': _COLORORDER[0], 'alpha': 1, 'legendable': False}); _touch()
@bi('ribbon')
def _b_ribbon(*a, nargout=0):
    Z = _mm(a[0] if len(a) == 1 else a[1]); y = np.arange(1.0, len(Z) + 1) if len(a) == 1 else _flat(a[0]); ax = _prep_ax(); ax['is3d'] = True
    for j in range(Z.shape[1]): ax['traces'].append({'t': 'surface', 'x': _jl(np.tile([j + .625, j + 1.375], (len(Z), 1))), 'y': _jl(np.column_stack([y, y])), 'z': _jl(np.column_stack([Z[:, j]] * 2)), 'edge': None, 'legendable': False, 'h': _newhandle(('ax', _gcf()['id'], ax['key']))})
    _touch()
@bi('fseminf')
def _b_fseminf(fun, x0, nt, seminfcon, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, *a, nargout=1):
    nt = int(_f(nt)); S0 = np.full((nt, 2), np.nan); r = _callf(seminfcon, x0, _r(S0), nargout=3 + nt); s = r[-1]
    con = lambda x, nargout=2: (lambda q: (_colv(np.concatenate([_flat(q[0])] + [_flat(k) for k in q[2:2 + nt]])), q[1]))(_callf(seminfcon, x, s, nargout=3 + nt))
    return _BI['fmincon'](fun, x0, A, b, Aeq, beq, lb, ub, MFunc(con, '@seminf', 1), nargout=nargout)
_init_ns()
_summ_num0 = _summ
def _summ(v, inner=False):
    if type(v) in (MOExpr, MOCon): return ('%s %s' if inner else '[%s %s]') % (_szstr(_shape(v)), _class(v).split('.')[-1])
    return _summ_num0(v, inner)
_ws_value_num0 = _ws_value
def _ws_value(v):
    if type(v) in (MOExpr, MOCon, MNew, MCat, MDict): return '%s %s' % (_szstr(_shape(v)), _class(v).split('.')[-1])
    if type(v) is MTable and v.rt: return '%s timetable' % _szstr(_shape(v))
    return _ws_value_num0(v)
