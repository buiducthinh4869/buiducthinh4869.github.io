"""sem: linear structural equation models by maximum likelihood (observed and latent variables), with estat gof and estat teffects."""
import math
import re

import numpy as np
from scipy import stats as sps
from scipy.optimize import minimize

from . import expr as E
from .errors import StataError
from .fmt import g_fmt, comma_int, abbrev
from .interp import command
from .lang import posted
from .mlcore import num_hess
from .syntax import parse_command, split_top


@command('sem')
def cmd_sem(ip, cmd, rest, by):
    p = parse_command(rest)
    d, o = ip.data, p.opts
    if o.get('method') and not o.get('method').startswith('ml'):
        raise StataError(f'method({o.get("method")}) is not supported by sem in EconStat; only method(ml)', 198)
    for k in ('group', 'reliability', 'constraints'):
        if o.get(k):
            raise StataError(f'sem option {k}() is not supported in EconStat', 198)
    paths, consts = [], {}
    decl = (o.get('latent', 3) or '').split()
    is_lat = lambda v: v in decl or (v[0].isupper() and not d.has(v))

    def term(t):
        m = re.match(r'^([\w.]+)(?:@(.+))?$', t)
        if not m:
            raise StataError(f'invalid path element {t}', 198)
        v = m.group(1)
        if v != '_cons' and not is_lat(v):
            v = d.resolve(v)
        fx = m.group(2)
        return v, (None if fx is None else (float(fx) if re.fullmatch(r'-?[\d.]+', fx) else fx))
    for t in split_top(p.body):
        t = t[1:-1] if t.startswith('(') else t
        t = t.split(',')[0]
        if '<-' in t:
            a, b = t.split('<-')
        elif '->' in t:
            b, a = t.split('->')
        else:
            raise StataError(f'invalid path ({t.strip()})', 198)
        for y, _f in map(term, a.split()):
            for x, f in map(term, b.split()):
                if x == '_cons':
                    consts[y] = f
                    continue
                f = f if f is not None else _f
                paths.append((y, x, f))
    allv = list(dict.fromkeys([v for y, x, _ in paths for v in (y, x)]))
    lat, obs = [v for v in allv if is_lat(v)], [v for v in allv if not is_lat(v)]
    endo = [v for v in allv if any(y == v for y, _, _ in paths)]
    exo_o = [v for v in obs if v not in endo]
    exo_l = [v for v in lat if v not in endo]
    m = ip.mark(p)
    for v in obs:
        m &= ~np.isnan(d.cols[v])
    X = np.column_stack([d.cols[v][m] for v in obs]).astype(float)
    n, po = X.shape
    S, xb = np.cov(X.T, bias=True).reshape(po, po), X.mean(0)
    sd = np.sqrt(np.diag(S))
    V = obs + lat
    ix = {v: i for i, v in enumerate(V)}
    q = len(V)
    par = []                                       # (kind, i, j, label, start, free name)
    fixed = []
    names_ = {}

    def add(kind, i, j, lab, start, f):
        if isinstance(f, float):
            fixed.append((kind, i, j, lab, f))
            return
        if isinstance(f, str):                     # shared parameter
            if f in names_:
                par[names_[f]][3].append((kind, i, j, lab))
                return
            names_[f] = len(par)
        par.append([kind, i, j, [(kind, i, j, lab)], start])
    anchored = set()
    for l in lat:
        ind = [(y, f) for y, x, f in paths if x == l and y in obs]
        if ind and not any(isinstance(f, float) for _, f in ind) and f'{l}@1' not in (o.get('variance', 3) or ''):
            anchored.add((ind[0][0], l))
    for y, x, f in paths:
        if (y, x) in anchored:
            f = 1.0
        a = next((yy for yy, xx in anchored if xx == x), None)
        st = (S[ix[y], ix[a]] / S[ix[a], ix[a]] if a and y in obs else (S[ix[y], ix[x]] / S[ix[x], ix[x]] if y in obs and x in obs else 0.1))
        add('A', ix[y], ix[x], f'{y}:{x}', st, f)
    means = not o.has('nomeans')
    if means:
        for v in endo:
            if v in obs:
                add('M', ix[v], 0, f'{v}:_cons', xb[ix[v]], consts.get(v))
    cv = {}
    for k in ('covariance', 'variance'):
        for t in o.all(k, 3):
            for z in re.findall(r'[\w.]+(?:\s*\*\s*[\w.]+)?(?:@[\w.-]+)?', t):
                mm = re.match(r'^(?:e\.)?(\w+)(?:\s*\*\s*(?:e\.)?(\w+))?(?:@([\w.-]+))?$', z)
                a, b, f = mm.group(1), mm.group(2) or mm.group(1), mm.group(3)
                a, b = [v if is_lat(v) else d.resolve(v) for v in (a, b)]
                cv[frozenset((a, b))] = ('free' if f is None else (float(f) if re.fullmatch(r'-?[\d.]+', f) else f))
    for v in V:
        if v in exo_o:
            continue
        f = cv.get(frozenset((v,)))
        lab = f'/:var({"e." if v in endo else ""}{v})'
        a = next((yy for yy, xx in anchored if xx == v), None)
        add('S', ix[v], ix[v], lab, 0.5 * S[ix[v], ix[v]] if v in obs else (0.5 * S[ix[a], ix[a]] if a else 1.0), None if f in (None, 'free') else f)
    pairs = [(a, b) for i, a in enumerate(exo_l) for b in exo_l[i + 1:]] + [(a, b) for a in exo_o for b in exo_l]
    for a, b in pairs:
        f = cv.pop(frozenset((a, b)), None)
        add('S', ix[a], ix[b], f'/:cov({a},{b})', 0.0, None if f in (None, 'free') else f)
    for k, f in cv.items():
        if len(k) == 2:
            a, b = sorted(k, key=V.index)
            add('S', ix[a], ix[b], f'/:cov({"e." if a in endo else ""}{a},{"e." if b in endo else ""}{b})', 0.0, None if f == 'free' else f)
    K = len(par)
    A0, S0, M0 = np.zeros((q, q)), np.zeros((q, q)), np.zeros(q)
    ie = [ix[v] for v in exo_o]
    S0[np.ix_(ie, ie)] = S[np.ix_(ie, ie)]
    M0[ie] = xb[ie]
    for kind, i, j, lab, f in fixed:
        if kind == 'A':
            A0[i, j] = f
        elif kind == 'S':
            S0[i, j] = S0[j, i] = f
        else:
            M0[i] = f

    def mats(th):
        A, P, M = A0.copy(), S0.copy(), M0.copy()
        for t, r in zip(th, par):
            for kind, i, j, _l in r[3]:
                if kind == 'A':
                    A[i, j] = t
                elif kind == 'S':
                    P[i, j] = P[j, i] = t
                else:
                    M[i] = t
        return A, P, M

    def implied(th):
        A, P, M = mats(th)
        B = np.linalg.inv(np.eye(q) - A)
        return (B @ P @ B.T)[:po, :po], (B @ M)[:po]

    def ll(th):
        try:
            Sg, mu = implied(th)
            L = np.linalg.cholesky(Sg)
        except np.linalg.LinAlgError:
            return -np.inf
        dv = xb - mu if means else np.zeros(po)
        Z = np.linalg.solve(L, np.linalg.solve(L, S + np.outer(dv, dv)).T)
        return -n / 2 * (po * math.log(2 * math.pi) + 2 * np.sum(np.log(np.diag(L))) + np.trace(Z))
    if not par:
        raise StataError('model has no free parameters', 198)
    th = np.array([r[4] for r in par], float)
    sc = np.array([(sd[r[1]] / sd[r[2]] if r[0] == 'A' and r[1] < po and r[2] < po else (sd[r[1]] if r[0] == 'M' else (max(abs(r[4]), 1e-3 * sd.mean() ** 2) if r[0] == 'S' and r[1] == r[2] else
                    (max(sd[r[1]] if r[1] < po else 1, 1e-6) * 0.5 if r[0] == 'S' else 1.0)))) for r in par])
    f = lambda z: (lambda v: 1e12 if not np.isfinite(v) else -v / n)(ll(z * sc))
    z = th / sc
    log = not o.has('nolog')

    def grad(z_):
        G = np.empty(K)
        for j in range(K):
            h = 1e-6 * max(abs(z_[j]), 1.0)
            e = np.zeros(K)
            e[j] = h
            G[j] = (f(z_ + e) - f(z_ - e)) / (2 * h)
        return G
    r_ = minimize(f, z, jac=grad, method='BFGS', options={'maxiter': 2000, 'gtol': 1e-7})
    z = r_.x
    for _ in range(50):
        H = num_hess(f, z)
        g = grad(z)
        w, U = np.linalg.eigh(H)
        st = -U @ ((U.T @ g) / np.maximum(np.abs(w), 1e-10))
        a = 1.0
        while a > 1e-8 and f(z + a * st) > f(z) + 1e-15:
            a /= 2
        if a <= 1e-8 or np.max(np.abs(st)) < 1e-9:
            break
        z = z + a * st
    H = num_hess(f, z)
    if np.linalg.eigvalsh(H).min() < 1e-9 * np.linalg.eigvalsh(H).max():
        raise StataError('model not identified or not converged: the Hessian is not positive definite', 430)
    if np.max(np.abs(grad(z))) > 1e-3:
        raise StataError('convergence not achieved', 430)
    th = z * sc
    Vz = np.linalg.inv(H) / n * np.outer(sc, sc)
    vce = (o.get('vce') or 'oim').strip()
    rob = vce.startswith('r')
    L1 = ll(th)
    if rob:
        Sg_ = lambda t: _obs_ll(X, implied(t), means, xb)
        G = np.column_stack([(Sg_(th + e) - Sg_(th - e)) / (2 * np.max(e)) for e in np.diag(1e-5 * np.maximum(np.abs(th), np.abs(sc) * 1e-2))])
        Vz = Vz @ (G.T @ G) @ Vz * n / (n - 1)
    elif not vce.startswith('oim'):
        raise StataError(f'vce({vce}) not supported by sem', 198)
    # list every displayed parameter, including fixed ones
    rows, b, src = [], [], []
    for k, r in enumerate(par):
        for kind, i, j, lab in r[3]:
            rows.append((kind, i, j, lab))
            src.append(k)
    for kind, i, j, lab, fx in fixed:
        rows.append((kind, i, j, lab))
        src.append(-1 - len(b))
        b.append(fx)
    fixv = b
    val = lambda t: np.array([t[k] if k >= 0 else fixv[-1 - k] for k in src])
    order = sorted(range(len(rows)), key=lambda r: ({'A': 0, 'M': 0, 'S': 1}[rows[r][0]], rows[r][1] >= po and 0 if rows[r][0] != 'S' else (rows[r][1] != rows[r][2]), V.index(rows[r][3].split(':')[0]) if rows[r][0] != 'S' else r, rows[r][0] == 'M'))
    rows, src = [rows[r] for r in order], [src[r] for r in order]
    J = np.array([[1.0 if k == s else 0.0 for k in range(K)] for s in src])

    def stdz(t):
        A, P, M = mats(t)
        B = np.linalg.inv(np.eye(q) - A)
        T = np.sqrt(np.diag(B @ P @ B.T))
        out = []
        for (kind, i, j, _l), v in zip(rows, val(t)):
            out.append(v * T[j] / T[i] if kind == 'A' else (v / T[i] if kind == 'M' else (v / T[i] ** 2 if i == j else v / math.sqrt(P[i, i] * P[j, j]))))
        return np.array(out)
    bb, VV = val(th), J @ Vz @ J.T
    std = o.has('standardized', 5)
    if std:
        Jt = np.column_stack([(stdz(th + e) - stdz(th - e)) / (2 * np.max(e)) for e in np.diag(1e-6 * np.maximum(np.abs(th), 1e-3 * np.abs(sc)))])
        bs, Vs = stdz(th), Jt @ Vz @ Jt.T
    est = posted([r[3] for r in rows], bb, VV, m, N=n, cmd='sem')
    lsat = -n / 2 * (po * math.log(2 * math.pi) + np.linalg.slogdet(S)[1] + po)
    nsat = po * (po + 1) // 2 + (po if means else 0)
    ke = len(ie)
    df = nsat - K - ke * (ke + 1) // 2 - (ke if means else 0)
    chi = max(2 * (lsat - L1), 0.0)
    # baseline: observed endogenous variables uncorrelated with everything; exogenous block saturated
    en_o = [ix[v] for v in obs if v in endo]
    lb = -n / 2 * (po * math.log(2 * math.pi) + sum(math.log(S[i, i]) for i in en_o) + (np.linalg.slogdet(S[np.ix_(ie, ie)])[1] if ie else 0) + po)
    dfb = po * (po + 1) // 2 - len(en_o) - ke * (ke + 1) // 2
    chib = 2 * (lsat - lb)
    est['scalars'].update(ll=L1, df_ms=df, chi2_ms=chi, p_ms=sps.chi2.sf(chi, df) if df else 1.0, chi2_bs=chib, df_bs=dfb, k=K)
    est['macros'].update(vcetype='Robust' if rob else 'OIM', title='Structural equation model')

    def replay(ip_):
        bd, Vd = (bs, Vs) if std else (bb, VV)
        se = np.sqrt(np.maximum(np.diag(Vd), 0))
        ip_.txt(f'\n{"Structural equation model":<48}{"Number of obs":<14}= {comma_int(n):>8}\nEstimation method: ml\n\nLog likelihood = {g_fmt(L1, 10).strip()}\n\n')
        for (kind, i, j, lab), v in zip(rows, bb):
            if ((kind, i, j) in [(z_[0], z_[1], z_[2]) for z_ in fixed]) and not std:
                y, x = lab.split(':')
                ip_.txt(f' {"[" + y + "]" + x if y != "/" else x} = {g_fmt(v).strip()}\n')
        z_ = sps.norm.ppf(.5 + ip_.level / 200)
        ip_.txt('-' * 78 + f'\n{"":>13}|{"Robust" if rob else "OIM":>23}\n{"Standardized" if std else "":<13}| Coefficient  std. err.      z    P>|z|     [{ip_.level:g}% conf. interval]\n')
        last = None
        for (kind, i, j, lab), c, s in zip(rows, bd, se):
            y, x = lab.split(':')
            if y != last and not (y == '/' and last == '/'):
                sec = 'Measurement' if kind != 'S' and any(k_ == 'A' and i_ == i and j_ >= po for k_, i_, j_, _l in rows) else 'Structural'
                ip_.txt('-' * 13 + '+' + '-' * 64 + '\n' + (f'{sec + ": " if kind != "S" else ""}{abbrev(y, 12) if kind != "S" else ""}'.ljust(13)[:28] + '|\n' if kind != 'S' else ''))
                last = y
            ip_.txt(f'{(x if len(x) <= 12 or kind == "S" else abbrev(x)):>12} |')
            if s <= 0:
                ip_.res(f'{g_fmt(c, 9):>11}  (constrained)\n')
                continue
            lo, hi = c - z_ * s, c + z_ * s
            if kind == 'S' and i == j and c > 0:
                w_ = z_ * s / c
                ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(s, 9):>11}{"":>17}{g_fmt(c * math.exp(-w_), 9):>13}{g_fmt(c * math.exp(w_), 9):>12}\n')
            else:
                ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(s, 9):>11}{c / s:>9.2f}{2 * sps.norm.sf(abs(c / s)):>8.3f}{g_fmt(lo, 9):>13}{g_fmt(hi, 9):>12}\n')
        ip_.txt('-' * 78 + f'\nLR test of model vs. saturated: chi2({df}) = {chi:.2f}' + (f'{"":>14}Prob > chi2 = {sps.chi2.sf(chi, df):.4f}\n' if df else '\n'))

    def estat(ip_, sub, pp):
        if sub.startswith('gof'):
            rm = math.sqrt(max(chi - df, 0) / (n * df)) if df else 0.0
            def ncp(pr):                     # noncentrality at which the observed chi2 is the pr quantile
                if not df or sps.chi2.cdf(chi, df) < pr:
                    return 0.0
                from scipy.optimize import brentq
                return brentq(lambda l: sps.ncx2.cdf(chi, df, l) - pr, 1e-10, 10 * chi + 100)
            lo_, hi_ = [math.sqrt(ncp(q_) / (n * df)) if df else 0.0 for q_ in (0.95, 0.05)]
            pc_ = sps.ncx2.sf(chi, df, 0.0025 * n * df) if df else 1.0
            cfi = 1 - max(chi - df, 0) / max(chib - dfb, chi - df, 1e-300)
            tli = ((chib / dfb) - (chi / df)) / ((chib / dfb) - 1) if df else 1.0
            Sg, mu = implied(th)
            R = (S - Sg) / np.outer(sd, sd)
            srmr = math.sqrt((np.sum(np.tril(R) ** 2) + (np.sum(((xb - mu) / sd) ** 2) if means else 0)) / nsat)
            k_ = K + ke * (ke + 1) // 2 + (ke if means else 0)
            aic, bic = -2 * L1 + 2 * k_, -2 * L1 + k_ * math.log(n)
            ip_.txt('\n' + '-' * 60 + f'\n{"Fit statistic":<21}|{"Value":>11}   Description\n' + '-' * 21 + '+' + '-' * 38 + f'\nLikelihood ratio     |\n{f"chi2_ms({df})":>20} |{chi:>11.3f}   model vs. saturated\n{"p > chi2":>20} |{sps.chi2.sf(chi, df) if df else 1:>11.3f}\n{f"chi2_bs({dfb})":>20} |{chib:>11.3f}   baseline vs. saturated\n{"p > chi2":>20} |{sps.chi2.sf(chib, dfb):>11.3f}\n'
                    + f'Population error     |\n{"RMSEA":>20} |{rm:>11.3f}   Root mean squared error of approximation\n{"90% CI, lower bound":>20} |{lo_:>11.3f}\n{"upper bound":>20} |{hi_:>11.3f}\n{"pclose":>20} |{pc_:>11.3f}   Probability RMSEA <= 0.05\nInformation criteria |\n{"AIC":>20} |{aic:>11.3f}   Akaike\'s information criterion\n{"BIC":>20} |{bic:>11.3f}   Bayesian information criterion\nBaseline comparison  |\n{"CFI":>20} |{cfi:>11.3f}   Comparative fit index\n{"TLI":>20} |{tli:>11.3f}   Tucker–Lewis index\nSize of residuals    |\n{"SRMR":>20} |{srmr:>11.3f}   Standardized root mean squared residual\n{"CD":>20} |{_cd(mats(th), q, [ix[v] for v in endo]):>11.3f}   Coefficient of determination\n' + '-' * 60 + '\n')
            ip_.set_r(scalars={'rmsea': rm, 'cfi': cfi, 'tli': tli, 'srmr': srmr, 'aic': aic, 'bic': bic, 'chi2_ms': chi, 'chi2_bs': chib})
            return
        if sub.startswith('teff'):
            pr = [(i, j) for i in [ix[v] for v in endo] for j in range(q)]

            def eff(t):
                A = mats(t)[0]
                T = np.linalg.inv(np.eye(q) - A) - np.eye(q)
                return np.r_[[A[i, j] for i, j in pr], [T[i, j] - A[i, j] for i, j in pr], [T[i, j] for i, j in pr]]
            Je = np.column_stack([(eff(th + e) - eff(th - e)) / (2 * np.max(e)) for e in np.diag(1e-6 * np.maximum(np.abs(th), 1e-3 * np.abs(sc)))])
            v0, s0 = eff(th), np.sqrt(np.maximum(np.diag(Je @ Vz @ Je.T), 0))
            z_ = sps.norm.ppf(.5 + ip_.level / 200)
            for t, kk in zip(('Direct', 'Indirect', 'Total'), range(3)):
                ip_.txt(f'\n{t} effects\n' + '-' * 78 + f'\n{"":>13}|{"OIM":>23}\n{"":>13}| Coefficient  std. err.      z    P>|z|     [{ip_.level:g}% conf. interval]\n')
                last = None
                for a, (i, j) in enumerate(pr):
                    a += kk * len(pr)
                    if v0[2 * len(pr) + a % len(pr)] == 0:
                        continue
                    if last != i:
                        ip_.txt('-' * 13 + '+' + '-' * 64 + f'\n{abbrev(V[i]):<13}|\n')
                        last = i
                    ip_.txt(f'{abbrev(V[j]):>12} |')
                    c, s = v0[a], s0[a]
                    ip_.res(f'{g_fmt(c, 9):>11}{g_fmt(s, 9):>11}{c / s:>9.2f}{2 * sps.norm.sf(abs(c / s)):>8.3f}{g_fmt(c - z_ * s, 9):>13}{g_fmt(c + z_ * s, 9):>12}\n' if s > 0 else (f'{g_fmt(c, 9):>11}  (no path)\n' if c == 0 else f'{g_fmt(c, 9):>11}  (constrained)\n'))
                ip_.txt('-' * 78 + '\n')
            return
        raise StataError(f'estat {sub} not supported after sem', 321)
    est['replay'], est['estat'] = replay, estat
    if log:
        ip.txt(f'\nEndogenous variables:  {" ".join(endo)}\nExogenous variables:   {" ".join(exo_o + exo_l)}\nLatent variables:      {" ".join(lat) or "(none)"}\n')
    ip.set_estimation(est)
    replay(ip)


def _cd(M, q, ie):
    A, P, _ = M
    B = np.linalg.inv(np.eye(q) - A)
    T = (B @ P @ B.T)[np.ix_(ie, ie)]
    return 1 - np.linalg.det(P[np.ix_(ie, ie)]) / np.linalg.det(T)


def _obs_ll(X, im, means, xb):
    Sg, mu = im
    D = X - (mu if means else xb)
    L = np.linalg.cholesky(Sg)
    Z = np.linalg.solve(L, D.T)
    return -0.5 * (Sg.shape[0] * math.log(2 * math.pi) + 2 * np.sum(np.log(np.diag(L))) + (Z ** 2).sum(0))


_ = E
