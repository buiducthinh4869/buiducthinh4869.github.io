"""Data management commands."""
import io
import os
import math
import re

import numpy as np

from . import expr as E
from .data import Data, read_dta, write_dta, store_cast, promote_type, is_str_type, default_format, check_name
from .errors import StataError
from .fmt import miss_key, miss_val, miss_txt, fmt_num, comma_int, abbrev, g_fmt, num_to_macro
from .interp import command, alias
from .syntax import parse_command, split_top, unquote, Options, quoted_strings, parse_numlist

alias('generate', 'g', 'ge', 'gen', 'gene', 'gener', 'genera', 'generat')
alias('summarize', 'su', 'sum', 'summ', 'summa', 'summar', 'summari', 'summariz')
alias('describe', 'd', 'de', 'des', 'desc', 'descr', 'descri', 'describ')
alias('list', 'l', 'li', 'lis')
alias('use', 'u', 'us')
alias('save', 'sa', 'sav')
alias('count', 'cou', 'coun')
alias('rename', 'ren', 'rena', 'renam')
alias('format', 'form', 'forma')
alias('codebook', 'codeb', 'codebo', 'codeboo')
alias('browse', 'br', 'bro', 'brow', 'brows')
alias('tsset', 'tss')


def _require_data(ip):
    if ip.data.n == 0 and not ip.data.vars:
        raise StataError('no variables defined', 111)


def _by_ctx(ip, by):
    if not by:
        return None
    return ip.by_groups(by)


# ------------------------------------------------------------------ generate / replace
_GEN_RE = re.compile(r'^\s*(?:(byte|int|long|float|double|str\d+|strL|str)\s+)?([A-Za-z_]\w*)(?::(\w+))?\s*=(.*)$', re.S)


@command('generate')
def cmd_generate(ip, cmd, rest, by):
    p = parse_command(rest)
    m = _GEN_RE.match(p.body)
    if not m:
        raise StataError('invalid syntax', 198)
    typ, name, lblname, exp = m.group(1), m.group(2), m.group(3), m.group(4).strip()
    d = ip.data
    check_name(name)
    if name in d.cols:
        raise StataError(f'variable {name} already defined', 110)
    byc = _by_ctx(ip, by)
    mask = ip.mark(p, d, byc)
    val = E.eval_expr(exp, E.Ctx(ip, d, byc))
    is_s = isinstance(val, str) or (isinstance(val, np.ndarray) and val.dtype == object)
    if typ and typ.startswith('str') and not is_s:
        raise StataError('type mismatch', 109)
    if is_s:
        arr = np.broadcast_to(np.asarray(val, dtype=object), (d.n,)).copy() if d.n else np.array([], dtype=object)
        arr = np.where(mask, arr, '')
        arr = np.array([str(x) for x in arr], dtype=object)
        w = max([len(x) for x in arr] + [1])
        if typ and typ != 'str' and typ != 'strL':
            w2 = int(typ[3:])
            arr = np.array([x[:w2] for x in arr], dtype=object)
            w = w2
        d.add_var(name, arr, f'str{w}')
        nmiss = int(np.sum(arr == ''))
    else:
        arr = np.broadcast_to(np.asarray(val, dtype=float), (d.n,)).copy() if d.n else np.array([])
        arr[~mask] = np.nan
        t = typ or 'float'
        d.add_var(name, arr, t)
        nmiss = int(np.isnan(d.cols[name]).sum())
    if lblname:
        d.vallab[name] = lblname
    if nmiss:
        ip.txt(f'({comma_int(nmiss)} missing value{"s" if nmiss != 1 else ""} generated)\n')


def _self_ref(d, name, p):
    """does the command read other observations of the variable it replaces (x[...] or a time-series operator)?"""
    rest_txt = f'{p.body.split("=", 1)[1]} ; {p.if_exp or ""}'
    for q in re.findall(r'([A-Za-z_]\w*)\s*\[', rest_txt) + re.findall(r'\b[LFDSlfds]\d*\.([A-Za-z_]\w*)', rest_txt):
        if q in ('_b', '_se', '_coef'):
            continue
        try:
            if d.resolve(q) == name:
                return True
        except StataError:
            pass
    return False


def _pick(fn):
    def g(*a):
        a = [v for v in a if v == v]
        return fn(a) if a else math.nan
    return g


_SCAN_FN = {'max': _pick(max), 'min': _pick(min), 'abs': abs, 'exp': math.exp, 'ln': math.log, 'log': math.log, 'sqrt': math.sqrt}


def _replace_scan(ip, p, d, byc, name, exp):
    """One pass over the observations for expressions made of + - * / whose only references to other observations of the
    variable are lags (x[_n-1], L.x). Returns (mask, values) or None when the expression is of another kind."""
    if re.search(rf'\b{re.escape(name)}\s*\[|\b[LlFfDdSs]\d*\.', p.if_exp or ''):
        return None
    ctx = E.Ctx(ip, d, byc)
    ix_name = '__row_index'
    lags, atoms, out, i = [], [], [], 0
    pat = re.compile(r'([Ll])(\d*)\.([A-Za-z_]\w*)|([A-Za-z_]\w*)\s*(\[|\()?|(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?)|("[^"]*")|([-+*/(),\s])')

    def own(v):
        try:
            return d.resolve(v) == name
        except StataError:
            return False

    def close(j):
        dep = 0
        for q in range(j, len(exp)):
            dep += (exp[q] in '([') - (exp[q] in ')]')
            if dep == 0:
                return q + 1
        return None
    while i < len(exp):
        m = pat.match(exp, i)
        if not m:
            return None
        i = m.end()
        if m.group(3):                                     # L.x
            if own(m.group(3)):
                out.append(f'P{len(lags)}')
                lags.append(f'L{m.group(2) or 1}.{ix_name}')
            else:
                out.append(f'A{len(atoms)}')
                atoms.append(m.group(0))
        elif m.group(4):
            v, br = m.group(4), m.group(5)
            if i < len(exp) and exp[i] == '.' and not br:   # other time-series operators, 1.x ...
                return None
            if br:
                e = close(i - 1)
                if e is None:
                    return None
                inner = exp[i:e - 1]
                i = e
                if br == '[' and own(v):
                    k = re.fullmatch(r'\s*_n\s*-\s*(\d+)\s*', inner)
                    if not k or int(k.group(1)) < 1:
                        return None
                    out.append(f'P{len(lags)}')
                    lags.append(f'{ix_name}[_n-{k.group(1)}]')
                    continue
                if any(own(q) for q in re.findall(r'([A-Za-z_]\w*)\s*\[', inner) + re.findall(r'\.([A-Za-z_]\w*)', inner)):
                    if br == '(' and v in _SCAN_FN:        # look inside max(x[_n-1], z)
                        out.append(f'F_{v}(')
                        i = m.end()
                        continue
                    return None
                out.append(f'A{len(atoms)}')
                atoms.append(v + br + inner + (')' if br == '(' else ']'))
            else:
                out.append(f'A{len(atoms)}')
                atoms.append(v)
        else:
            out.append(m.group(0) if not m.group(6) else repr(float(m.group(6))))
    mask = ip.mark(p, d, byc)
    n = d.n
    arr = []
    for a in atoms:
        v = E.eval_expr(a, ctx)
        arr.append(v.tolist() if isinstance(v, np.ndarray) else [v] * n)
    d.cols[ix_name], d.types[ix_name] = np.arange(n, dtype=float), 'double'
    try:
        li = [np.nan_to_num(np.broadcast_to(np.asarray(E.eval_expr(q, ctx), dtype=float), (n,)), nan=-1).astype(int).tolist() for q in lags]
    finally:
        d.cols.pop(ix_name, None)
        d.types.pop(ix_name, None)
    s = d.isstr(name)
    args = [f'P{j}' for j in range(len(lags))] + [f'A{j}' for j in range(len(atoms))]
    f = eval('lambda ' + ','.join(args) + ': ' + ' '.join(''.join(out).split()), {f'F_{k}': v for k, v in _SCAN_FN.items()})
    old = d.cols[name]
    rows = np.flatnonzero(mask).tolist()
    typ = d.types[name]
    mv = '' if s else math.nan
    while True:
        cur = old.tolist()
        cast = (lambda z: float(np.float32(z))) if typ == 'float' else (lambda z: z)
        for i in rows:
            a = [cur[l[i]] if l[i] >= 0 else mv for l in li] + [v[i] for v in arr]
            try:
                z = f(*a)
            except (ZeroDivisionError, OverflowError, ValueError):
                z = mv
            except TypeError:
                return None
            cur[i] = z if s else cast(z)
        new = np.array(cur, dtype=object if s else float)
        if s:
            return mask, new
        t2 = promote_type(typ, new[mask]) if mask.any() else typ
        if t2 == typ:
            return mask, new
        typ = t2


def _replace_seq(ip, p, d, byc, name, exp):
    """replace works through the data in order, so x[_n-1] is the value already replaced and x[_n+1] still the old one.
    The passes repeat until nothing changes; a chain of k dependent observations takes k passes."""
    import copy
    r = _replace_scan(ip, p, d, byc, name, exp)
    if r is not None:
        return r
    old = d.cols[name]
    s = d.isstr(name)
    cur, typ = old, d.types[name]
    mt, rng = copy.deepcopy(ip.mt), copy.deepcopy(ip.rng.bit_generator.state)
    try:
        for it in range(d.n + 2):
            if it:
                ip.mt, ip.rng.bit_generator.state = copy.deepcopy(mt), rng
            ip.seq = (d, name, cur)
            mask = ip.mark(p, d, byc)
            val = E.eval_expr(exp, E.Ctx(ip, d, byc))
            if s or isinstance(val, str) or (isinstance(val, np.ndarray) and val.dtype == object):
                if not s:
                    break
                new = np.where(mask, np.broadcast_to(np.asarray(val, dtype=object), (d.n,)), old)
                same = bool(np.all(new == cur))
            else:
                new = np.where(mask, np.broadcast_to(np.asarray(val, dtype=float), (d.n,)), old)
                if mask.any():
                    typ = promote_type(typ, new[mask])
                new = store_cast(new, typ)
                same = np.array_equal(miss_key(new), miss_key(cur))
            cur = new
            if same:
                break
    finally:
        ip.seq = None
    return mask, val


@command('replace')
def cmd_replace(ip, cmd, rest, by):
    p = parse_command(rest)
    m = re.match(r'^\s*([A-Za-z_]\w*)\s*=(.*)$', p.body, re.S)
    if not m:
        raise StataError('invalid syntax', 198)
    d = ip.data
    name = d.resolve(m.group(1), allow_abbrev=False)
    byc = _by_ctx(ip, by)
    if _self_ref(d, name, p):
        mask, val = _replace_seq(ip, p, d, byc, name, m.group(2).strip())
    else:
        mask = ip.mark(p, d, byc)
        val = E.eval_expr(m.group(2).strip(), E.Ctx(ip, d, byc))
    old = d.cols[name]
    if d.isstr(name):
        if not (isinstance(val, str) or (isinstance(val, np.ndarray) and val.dtype == object)):
            raise StataError('type mismatch', 109)
        new = np.broadcast_to(np.asarray(val, dtype=object), (d.n,))
        res = np.where(mask, new, old)
        res = np.array([str(x) for x in res], dtype=object)
        changes = int(np.sum(res != old))
        d.cols[name] = res
        w = max([len(x) for x in res] + [1])
        cur = d.types[name]
        if cur != 'strL':
            cw = int(cur[3:]) if cur[3:].isdigit() else 1
            if w > cw:
                d.types[name] = f'str{w}'
        ip.txt(f'({comma_int(changes)} real change{"s" if changes != 1 else ""} made)\n')
        return
    if isinstance(val, str) or (isinstance(val, np.ndarray) and val.dtype == object):
        raise StataError('type mismatch', 109)
    new = np.broadcast_to(np.asarray(val, dtype=float), (d.n,))
    res = np.where(mask, new, old)
    t = d.types[name]
    nt = promote_type(t, res[mask]) if mask.any() else t
    if nt != t:
        ip.txt(f'variable {name} was {t} now {nt}\n')
        d.types[name] = nt
    res = store_cast(res, d.types[name])
    a, b = miss_key(old), miss_key(res)
    changed = a != b
    changes = int(changed.sum())
    tomiss = int(np.sum(changed & np.isnan(res)))
    d.cols[name] = res
    if tomiss:
        ip.txt(f'({comma_int(changes)} real change{"s" if changes != 1 else ""} made, {comma_int(tomiss)} to missing)\n')
    else:
        ip.txt(f'({comma_int(changes)} real change{"s" if changes != 1 else ""} made)\n')


# ------------------------------------------------------------------ egen
@command('egen')
def cmd_egen(ip, cmd, rest, by):
    p = parse_command(rest)
    m = re.match(r'^\s*(?:(byte|int|long|float|double|str\d+)\s+)?([A-Za-z_]\w*)\s*=\s*(\w+)\((.*)\)\s*$', p.body, re.S)
    if not m:
        raise StataError('invalid egen syntax', 198)
    typ, name, fn, arg = m.group(1), m.group(2), m.group(3), m.group(4)
    d = ip.data
    byv = list(by or [])
    if p.opts.has('by'):
        byv += d.expand_varlist(p.opts.get('by').split())
    mask = ip.mark(p, d)
    n = d.n
    from . import grp
    gid = grp.codes([d.cols[v] for v in byv]) if byv and n else np.zeros(n, dtype=int)
    ngroups = int(gid.max()) + 1 if n else 0
    res = np.full(n, np.nan)
    fn_l = fn.lower()

    def xvals(a):
        return np.asarray(E.eval_expr(a, E.Ctx(ip, d)), dtype=float) * np.ones(n)

    if fn_l in ('mean', 'sd', 'total', 'sum', 'count', 'max', 'min', 'median', 'p50', 'std', 'iqr', 'mad', 'pctile', 'skew', 'kurt', 'mode', 'first', 'last'):
        x = xvals(arg)
        valid = mask & ~np.isnan(x)
        xv = np.where(valid, x, np.nan)
        if fn_l == 'std':
            mu, sd = grp.stat('mean', xv, gid, ngroups), grp.stat('sd', xv, gid, ngroups)
            want_mu = float(p.opts.get('mean') or 0)
            want_sd = float(p.opts.get('sd') or p.opts.get('std') or 1)
            with np.errstate(all='ignore'):
                res = (x - mu[gid]) / sd[gid] * want_sd + want_mu
        else:
            key = {'total': 'total', 'sum': 'total', 'p50': 'median'}.get(fn_l, fn_l)
            if fn_l == 'mode' and (p.opts.has('minmode') or p.opts.has('maxmode')):
                key = 'mode'
            gv = grp.stat(key, xv, gid, ngroups, p=float(p.opts.get('p') or 50))
            res = gv[gid]
        if fn_l not in ('std',):
            res[~mask] = np.nan
        else:
            res[~valid] = np.nan
    elif fn_l in ('group',):
        vars_ = d.expand_varlist(arg.split())
        ok = mask.copy()
        if not p.opts.has('missing', 4):
            for v in vars_:
                ok &= (d.cols[v] != '') if d.isstr(v) else ~np.isnan(d.cols[v])
        res = np.full(n, np.nan)
        idx = np.flatnonzero(ok)
        if idx.size:
            cc = grp.codes([d.cols[v][idx] for v in vars_])
            res[idx] = cc + 1.0
            if p.opts.has('label', 1) or p.opts.has('lname'):
                ln = p.opts.get('lname') or (p.opts.get('label', 1) or '').split(',')[0].strip() or name
                _, first = np.unique(cc, return_index=True)
                d.labels[ln] = {float(k + 1): ' '.join(
                    str(d.cols[v][idx[i]]) if d.isstr(v) else (d.value_text(v, d.cols[v][idx[i]]) or g_fmt(d.cols[v][idx[i]]).strip())
                    for v in vars_) for k, i in enumerate(first)}
                d.vallab[name] = ln
        if not typ:
            typ = 'float'
    elif fn_l == 'tag':
        vars_ = d.expand_varlist(arg.split())
        ok = mask.copy()
        if not p.opts.has('missing', 4):
            for v in vars_:
                ok &= (d.cols[v] != '') if d.isstr(v) else ~np.isnan(d.cols[v])
        idx = np.flatnonzero(ok)
        res = np.zeros(n)
        if idx.size:
            _, first = np.unique(grp.codes([d.cols[v][idx] for v in vars_]), return_index=True)
            res[idx[first]] = 1
        typ = typ or 'byte'
    elif fn_l in ('rowmean', 'rowtotal', 'rowmax', 'rowmin', 'rowsd', 'rownonmiss', 'rowmiss'):
        vars_ = d.expand_varlist(arg.split())
        M = np.column_stack([d.cols[v] for v in vars_])
        with np.errstate(all='ignore'), np.testing.suppress_warnings() as sup:
            sup.filter(RuntimeWarning)
            if fn_l == 'rowmean':
                res = np.nanmean(M, axis=1)
            elif fn_l == 'rowtotal':
                res = np.nansum(M, axis=1)
            elif fn_l == 'rowmax':
                res = np.nanmax(M, axis=1)
            elif fn_l == 'rowmin':
                res = np.nanmin(M, axis=1)
            elif fn_l == 'rowsd':
                res = np.nanstd(M, axis=1, ddof=1)
            elif fn_l == 'rownonmiss':
                res = (~np.isnan(M)).sum(axis=1).astype(float)
            else:
                res = np.isnan(M).sum(axis=1).astype(float)
        res[~mask] = np.nan
    elif fn_l == 'rank':
        x = xvals(arg)
        ix = np.flatnonzero(mask & ~np.isnan(x))
        if ix.size:
            xx = -x[ix] if p.opts.has('field', 1) else x[ix]
            o = np.lexsort((xx, gid[ix]))
            gs, xs = gid[ix][o], xx[o]
            newg = np.r_[True, gs[1:] != gs[:-1]]
            newv = newg | np.r_[True, xs[1:] != xs[:-1]]
            st = np.maximum.accumulate(np.where(newg, np.arange(len(o)), 0))
            pos = np.arange(len(o)) - st + 1.0
            rid = np.cumsum(newv) - 1
            if p.opts.has('unique', 1):
                rk = pos
            else:
                lo = pos[newv]
                rk = lo[rid] if (p.opts.has('track', 1) or p.opts.has('field', 1)) else (np.bincount(rid, weights=pos) / np.bincount(rid))[rid]
            res[ix[o]] = rk
    elif fn_l == 'cut':
        x = xvals(arg)
        res = np.full(n, np.nan)
        x = np.where(mask, x, np.nan)
        if p.opts.has('at'):
            at = parse_numlist(p.opts.get('at'))
        elif p.opts.has('group'):
            ng = int(float(p.opts.get('group')))
            xs = np.sort(x[~np.isnan(x)])
            at = sorted(set([xs[0]] + [xs[min(int(math.ceil(len(xs) * k / ng)), len(xs) - 1)] for k in range(1, ng)])) + [np.inf] if len(xs) else []
        else:
            raise StataError('must specify either at() or group() option', 198)
        codes_ = p.opts.has('icodes') or p.opts.has('group')
        for k in range(len(at) - 1):
            res[(x >= at[k]) & (x < at[k + 1])] = k if codes_ else at[k]
    elif fn_l in ('rowfirst', 'rowlast', 'rowmedian'):
        vars_ = d.expand_varlist(arg.split())
        M = np.column_stack([d.cols[v].astype(float) for v in vars_])
        res = np.full(n, np.nan)
        for i in range(n):
            r = M[i][~np.isnan(M[i])]
            if r.size:
                res[i] = r[0] if fn_l == 'rowfirst' else (r[-1] if fn_l == 'rowlast' else _stata_pctile(r, 50))
        res[~mask] = np.nan
    elif fn_l in ('anymatch', 'anycount'):
        vars_ = d.expand_varlist(arg.split())
        vals = parse_numlist(p.opts.get('values', 1) or '')
        if not vals:
            raise StataError('option values() required', 198)
        M = np.column_stack([d.cols[v].astype(float) for v in vars_])
        hit = np.isin(M, np.array(vals, dtype=float))
        res = (hit.any(axis=1) if fn_l == 'anymatch' else hit.sum(axis=1)).astype(float)
        res[~mask] = np.nan
        typ = typ or ('byte' if fn_l == 'anymatch' else None)
    elif fn_l == 'concat':
        vars_ = d.expand_varlist(arg.split())
        pun = p.opts.get('punct', 2) or ''
        pun = unquote(pun) if pun else ''
        out = []
        for i in range(n):
            if not mask[i]:
                out.append('')
                continue
            parts = []
            for v in vars_:
                x = d.cols[v][i]
                if d.isstr(v):
                    parts.append(str(x))
                elif p.opts.has('decode', 3) and d.vallab.get(v) and not np.isnan(x):
                    parts.append(d.labels.get(d.vallab[v], {}).get(float(x), g_fmt(x)))
                else:
                    parts.append('.' if np.isnan(x) else g_fmt(x))
            out.append(pun.join(parts))
        w = max([len(s) for s in out] + [1])
        d.add_var(name, np.array(out, dtype=object), f'str{w}')
        return
    elif fn_l == 'pc':
        x = np.where(mask, xvals(arg), np.nan)
        tot = grp.stat('total', x, gid, ngroups)
        with np.errstate(all='ignore'):
            res = x / tot[gid] * (1 if p.opts.has('prop') else 100)
    elif fn_l == 'ends':
        txt = E.eval_expr(arg, E.Ctx(ip, d))
        pun = unquote(p.opts.get('punct') or '') or ' '
        out = []
        for t, mk in zip(txt, mask):
            t = str(t) if mk else ''
            if p.opts.has('last'):
                t = t.rsplit(pun, 1)[-1]
            elif p.opts.has('tail'):
                t = t.split(pun, 1)[1] if pun in t else ''
            else:
                t = t.split(pun, 1)[0]
            out.append(t)
        d.add_var(name, np.array(out, dtype=object), f'str{max([len(t) for t in out] + [1])}')
        return
    elif fn_l == 'ma':
        x = np.where(mask, xvals(arg), np.nan)
        t = int(float(p.opts.get('t') or 3))
        h = t // 2
        W = np.column_stack([ip._lag(d, x, k) if d.ts and d.ts.get('time') else
                             np.array([x[i - k] if 0 <= i - k < n else np.nan for i in range(n)]) for k in range(-h, h + 1)])
        with np.errstate(all='ignore'):
            cnt = (~np.isnan(W)).sum(axis=1)
            res = np.nansum(W, axis=1) / cnt if p.opts.has('nomiss') else W.mean(axis=1)
    elif fn_l in ('anyvalue',):
        x = xvals(arg)
        res = np.where(np.isin(x, parse_numlist(p.opts.get('values', 1) or '')), x, np.nan)
    elif fn_l in ('seq', 'fill'):
        frm, to, blk = (int(float(p.opts.get(k, 1) or v)) for k, v in (('from', 1), ('to', 0), ('block', 1)))
        pos = np.zeros(n)
        idx = np.flatnonzero(mask)
        for g in range(ngroups):
            ii = idx[gid[idx] == g] if ngroups > 1 else idx
            pos[ii] = np.arange(len(ii))
        k = np.floor(pos / blk)
        res = frm + (k % (to - frm + 1) if to >= frm and to else k)
    elif fn_l == 'diff':
        vars_ = d.expand_varlist(arg.split())
        M = np.column_stack([d.cols[v] for v in vars_])
        res = np.array([float(any(x != r[0] for x in r[1:])) for r in M])
    elif fn_l == 'rowpctile':
        M = np.column_stack([d.cols[v].astype(float) for v in d.expand_varlist(arg.split())])
        q_ = float(p.opts.get('p') or 50)
        res = np.array([_stata_pctile(r[~np.isnan(r)], q_) for r in M])
    else:
        raise StataError(f'unknown egen function {fn}()', 133)
    d.add_var(name, res, typ or 'float')
    nmiss = int(np.isnan(d.cols[name]).sum())
    if nmiss:
        ip.txt(f'({comma_int(nmiss)} missing value{"s" if nmiss != 1 else ""} generated)\n')


def _stata_pctile(x, p):
    """Stata's default (altdef off) percentile definition."""
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0:
        return np.nan
    nq = n * p / 100.0
    i = int(np.floor(nq))
    if nq > i:
        return x[min(i, n - 1)]
    if i == 0:
        return x[0]
    if i >= n:
        return x[-1]
    return (x[i - 1] + x[i]) / 2.0


# ------------------------------------------------------------------ drop / keep
@command('drop')
def cmd_drop(ip, cmd, rest, by):
    _dropkeep(ip, rest, by, keep=False)


@command('keep')
def cmd_keep(ip, cmd, rest, by):
    _dropkeep(ip, rest, by, keep=True)


def _dropkeep(ip, rest, by, keep):
    p = parse_command(rest)
    d = ip.data
    if p.if_exp is not None or p.in_range is not None:
        if p.body.strip():
            raise StataError('invalid syntax', 198)
        byc = _by_ctx(ip, by)
        m = ip.mark(p, d, byc)
        if keep:
            nd = int((~m).sum())
            d.keep_obs(m)
        else:
            nd = int(m.sum())
            d.keep_obs(~m)
        ip.txt(f'({comma_int(nd)} observation{"s" if nd != 1 else ""} deleted)\n')
        return
    names = d.expand_varlist(split_top(p.body))
    if keep:
        drop = [v for v in d.vars if v not in names]
    else:
        drop = list(dict.fromkeys(names))
    d.drop_vars(drop)


@command('rename')
def cmd_rename(ip, cmd, rest, by):
    r = rest.strip()
    m = re.match(r'^\((.*?)\)\s*\((.*?)\)$', r)
    d = ip.data
    if m:
        olds = m.group(1).split()
        news = m.group(2).split()
        for o, nw in zip(olds, news):
            d.rename(d.resolve(o), nw)
        return
    parts = r.split()
    d.rename(d.resolve(parts[0]), parts[1])


@command('order')
def cmd_order(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    names = d.expand_varlist(split_top(p.body))
    others = [v for v in d.vars if v not in names]
    if p.opts.has('last'):
        d.vars = others + names
    else:
        d.vars = names + others


@command('sort')
def cmd_sort(ip, cmd, rest, by):
    p = parse_command(rest)
    names = ip.data.expand_varlist(split_top(p.body))
    ip.data.sort(names)


@command('gsort')
def cmd_gsort(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    toks = split_top(p.body)
    arrays = []
    for t in reversed(toks):
        desc = t.startswith('-')
        v = d.resolve(t.lstrip('+-'))
        a = d.cols[v]
        if d.isstr(v):
            from scipy.stats import rankdata
            r = rankdata([str(x) for x in a], method='dense').astype(float)
        else:
            r = np.where(np.isnan(a), np.inf, a)
        arrays.append(-r if desc else r)
    idx = np.lexsort(arrays)
    d.reorder(idx)
    d.sortedby = []


@command('expand')
def cmd_expand(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    k = np.asarray(E.eval_expr(p.body, E.Ctx(ip, d)), dtype=float) * np.ones(d.n)
    mask = ip.mark(p)
    k = np.where(mask & ~np.isnan(k), np.maximum(np.floor(k), 1), 1).astype(int)
    extra = np.repeat(np.arange(d.n), k - 1)
    idx = np.concatenate([np.arange(d.n), extra])
    for v in d.vars:
        d.cols[v] = d.cols[v][idx]
    added = len(extra)
    d.n = len(idx)
    d.sortedby = []
    ip.txt(f'({comma_int(added)} observation{"s" if added != 1 else ""} created)\n')


@command('duplicates')
def cmd_duplicates(ip, cmd, rest, by):
    p = parse_command(rest)
    parts = p.body.split()
    sub = parts[0]
    d = ip.data
    vars_ = d.expand_varlist(parts[1:]) if len(parts) > 1 else list(d.vars)
    tuples = list(zip(*[d.cols[v] if d.isstr(v) else np.where(np.isnan(d.cols[v]), np.inf, d.cols[v]) for v in vars_]))
    from collections import Counter
    cnt = Counter(tuples)
    if sub.startswith('r'):
        ip.txt(f'\nDuplicates in terms of {" ".join(vars_) if len(parts) > 1 else "all variables"}\n\n')
        ip.txt('--------------------------------------\n')
        ip.txt('   Copies | Observations       Surplus\n')
        ip.txt('----------+---------------------------\n')
        byc = Counter(cnt.values())
        for c in sorted(byc):
            obs = byc[c] * c
            ip.txt(f'{c:>9} | ')
            ip.res(f'{comma_int(obs):>12}{comma_int(obs - byc[c]):>14}\n')
        ip.txt('--------------------------------------\n')
    elif sub.startswith('drop'):
        seen = set()
        keep = np.ones(d.n, dtype=bool)
        for i, t in enumerate(tuples):
            if t in seen:
                keep[i] = False
            seen.add(t)
        nd = int((~keep).sum())
        d.keep_obs(keep)
        ip.txt(f'({comma_int(nd)} observations deleted)\n')
    elif sub.startswith('tag'):
        nm = p.opts.get('generate', 3)
        d.add_var(nm, np.array([cnt[t] - 1 for t in tuples], dtype=float), 'byte')
    elif sub.startswith('l') or sub.startswith('e'):
        idx = [i for i, t in enumerate(tuples) if cnt[t] > 1]
        if sub.startswith('e'):
            seen = {}
            for i in idx:
                seen.setdefault(tuples[i], i)
            idx = sorted(seen.values())
        idx.sort(key=lambda i: tuple(str(z) if isinstance(z, str) else z for z in tuples[i]))
        if not idx:
            ip.txt(f'\nDuplicates in terms of {" ".join(vars_) if len(parts) > 1 else "all variables"}\n\n(0 observations are duplicates)\n')
        else:
            tmp = ip.data
            sub_ = tmp.copy()
            sub_.reorder(np.array(idx))
            sub_.n = len(idx)
            sub_.vars = []
            sub_.vars = [v for v in tmp.vars if v in vars_]
            sub_.add_var('obs', np.array(idx) + 1.0, 'long')
            sub_.vars = ['obs'] + [v for v in vars_]
            ip.data = sub_
            try:
                cmd_list(ip, 'list', ', noobs', None)
            finally:
                ip.data = tmp
    else:
        raise StataError(f'duplicates {sub}: unknown subcommand', 199)


# ------------------------------------------------------------------ label
def do_label(ip, rest):
    r = rest.strip()
    d = ip.data
    m = re.match(r'^(?:var|vari|varia|variab|variabl|variable)\s+(\S+)\s*(.*)$', r, re.S)
    if m:
        v = d.resolve(m.group(1))
        d.varlab[v] = unquote(m.group(2).strip())[:80]
        return
    m = re.match(r'^(?:def|defi|defin|define)\s+(\w+)\s*(.*)$', r, re.S)
    if m:
        name, body = m.group(1), m.group(2)
        k = body.find(',')
        opts = ''
        # options only after last quote
        if ',' in body:
            lastq = max(body.rfind('"'), body.rfind("'"))
            k2 = body.find(',', lastq + 1)
            if k2 >= 0:
                opts = body[k2 + 1:]
                body = body[:k2]
        toks = split_top(body)
        lab = d.labels.get(name) if ('modify' in opts or 'add' in opts) else None
        if name in d.labels and not lab and 'replace' not in opts and 'modify' not in opts and 'add' not in opts:
            raise StataError(f'label {name} already defined', 110)
        lab = dict(lab or {})
        if len(toks) % 2:
            raise StataError('invalid syntax', 198)
        for i in range(0, len(toks) - 1, 2):
            t_ = toks[i]
            lab[miss_val(t_[1:]) if re.match(r'^\.[a-z]?$', t_) else float(t_)] = unquote(toks[i + 1])
        d.labels[name] = lab
        return
    m = re.match(r'^(?:val|valu|value|values)\s+(.*)$', r)
    if m:
        toks = m.group(1).split()
        if len(toks) == 1:
            for v in d.expand_varlist(toks):
                d.vallab.pop(v, None)
            return
        lname = toks[-1]
        for v in d.expand_varlist(toks[:-1]):
            if lname == '.':
                d.vallab.pop(v, None)
            else:
                d.vallab[v] = lname
        return
    m = re.match(r'^(?:data)\s*(.*)$', r)
    if m:
        d.label = unquote(m.group(1))
        return
    m = re.match(r'^(?:drop)\s+(.*)$', r)
    if m:
        for nm in m.group(1).split():
            if nm == '_all':
                d.labels.clear()
            d.labels.pop(nm, None)
        return
    m = re.match(r'^(?:list|li|dir)\s*(.*)$', r)
    if m:
        names = m.group(1).split() or list(d.labels)
        for nm in names:
            ip.txt(f'{nm}:\n')
            for k, t in sorted(d.labels.get(nm, {}).items()):
                ip.res(f'{fmt_num(k, "%12.0g")} {t}\n')
        return
    raise StataError('label syntax not supported', 198)


@command('labmask')
def cmd_labmask(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = d.resolve(p.body.strip())
    src = d.resolve(p.opts.get('values'))
    lab = {}
    for a, b in zip(d.cols[v], d.cols[src]):
        if not np.isnan(a):
            lab[float(a)] = str(b) if d.isstr(src) else g_fmt(b)
    lname = p.opts.get('lblname') or v
    d.labels[lname] = lab
    d.vallab[v] = lname


@command('format')
def cmd_format(ip, cmd, rest, by):
    toks = rest.split()
    d = ip.data
    if toks and toks[0].startswith('%'):
        fmt, vars_ = toks[0], toks[1:]
    else:
        fmt, vars_ = toks[-1], toks[:-1]
    for v in d.expand_varlist(vars_):
        d.formats[v] = fmt


@command('recode')
def cmd_recode(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    body = p.body
    k = body.find('(')
    vars_ = d.expand_varlist(body[:k].split())
    rules = re.findall(r'\(([^()]*)\)', body[k:])
    mask = ip.mark(p)
    newnames = p.opts.get('generate', 3)
    newnames = newnames.split() if newnames else None
    for vi, v in enumerate(vars_):
        x = d.cols[v]
        out = x.copy()
        done = np.zeros(d.n, dtype=bool)
        lab = {}
        for r in rules:
            lhs, rhs = r.split('=', 1)
            rhs = rhs.strip()
            mlab = re.match(r'^(\S+)\s+"(.*)"$', rhs)
            if mlab:
                newv = float(mlab.group(1))
                lab[newv] = mlab.group(2)
            else:
                newv = float(rhs) if rhs not in ('.',) else np.nan
            sel = np.zeros(d.n, dtype=bool)
            for tok in lhs.split():
                if '/' in tok:
                    a, b = tok.split('/')
                    lo = -np.inf if a == 'min' else float(a)
                    hi = np.inf if b == 'max' else float(b)
                    xx = np.where(np.isnan(x), np.inf, x)
                    sel |= (xx >= lo) & (xx <= hi) & ~np.isnan(x)
                elif tok in ('missing', '.'):
                    sel |= np.isnan(x)
                elif tok == 'nonmissing':
                    sel |= ~np.isnan(x)
                elif tok == 'else' or tok == '*':
                    sel |= True
                else:
                    sel |= x == float(tok)
            sel &= ~done & mask
            out[sel] = newv
            done |= sel
        if newnames:
            nn = newnames[vi]
            d.add_var(nn, np.where(mask, out, np.nan), 'float')
            if lab:
                d.labels[nn] = lab
                d.vallab[nn] = nn
            ip.txt(f'({comma_int(int(mask.sum()))} differences between {v} and {nn})\n')
        else:
            changes = int(np.sum(out != x))
            d.cols[v] = store_cast(out, d.types[v])
            ip.txt(f'({v}: {changes} changes made)\n')


@command('encode')
def cmd_encode(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    v = d.resolve(p.body.strip())
    nm = p.opts.get('generate', 3)
    if not d.isstr(v):
        raise StataError('not possible with numeric variable', 107)
    m = ip.mark(p)
    vals = sorted(set(x for x in d.cols[v][m] if x != ''))
    ln = p.opts.get('label', 1) or nm
    old = {t: k for k, t in d.labels.get(ln, {}).items()} if p.opts.get('label', 1) else {}
    if old and p.opts.has('noextend') and any(x not in old for x in vals):
        raise StataError(f'unexpected value for {v}: not in value label {ln}', 180)
    k0 = int(max(old.values(), default=0))
    mp = dict(old)
    for s in vals:
        if s not in mp:
            k0 += 1
            mp[s] = k0
    d.add_var(nm, np.array([mp.get(x, np.nan) if q else np.nan for x, q in zip(d.cols[v], m)], dtype=float), 'long', label=d.varlab.get(v))
    d.labels[ln] = {float(i): s for s, i in mp.items()}
    d.vallab[nm] = ln


@command('destring')
def cmd_destring(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    rep, gen = p.opts.has('replace'), (p.opts.get('generate', 3) or '').split()
    if not rep and not gen:
        raise StataError('must specify either generate or replace option', 198)
    vs = d.expand_varlist(p.body.split()) if p.body.strip() else list(d.vars)
    ig = p.opts.get('ignore', 1) or ''
    qs = quoted_strings(ig)
    ig = ''.join(qs) if qs else ig.split(',')[0].strip()
    force, pct, dp = p.opts.has('force'), p.opts.has('percent', 1), p.opts.has('dpcomma')
    for i, v in enumerate(vs):
        if not d.isstr(v):
            ip.txt(f'{v} already numeric; no {"replace" if rep else "generate"}\n')
            continue
        out, bad, rem = np.full(d.n, np.nan), set(), set()
        for j, x in enumerate(d.cols[v]):
            s = str(x).strip()
            rem |= set(s) & set(ig + ('%' if pct else ''))
            s = ''.join(c for c in s if c not in ig)
            pc = pct and s.endswith('%')
            s = s.rstrip('%').strip() if pct else s
            s = s.replace('.', '').replace(',', '.') if dp else s
            if s in ('', '.') or re.fullmatch(r'\.[a-z]', s):
                if len(s) == 2:
                    out[j] = miss_val(s[1])
                continue
            z = E._real(s)
            if z != z:
                bad |= {c for c in s if not (c.isdigit() or c in '.-+eE')} or {s}
            else:
                out[j] = z / 100 if pc else z
        if bad and not force:
            ip.txt(f'{v}: contains nonnumeric characters; no {"replace" if rep else "generate"}\n')
            continue
        ok = out[~np.isnan(out)]
        ty = 'double'
        if ok.size == 0 or np.all(ok == np.floor(ok)):
            mx = np.abs(ok).max() if ok.size else 0
            ty = 'byte' if mx <= 100 else ('int' if mx <= 32740 else ('long' if mx <= 2147483620 else 'double'))
        note = (f'characters {" ".join(sorted(rem))} removed; ' if rem else '') + ('contains nonnumeric characters; ' if bad else '')
        if rep:
            d.types[v] = ty
            d.cols[v] = out
            d.formats[v] = '%10.0g'
            ip.txt(f'{v}: {note or "all characters numeric; "}replaced as {ty}\n')
        else:
            d.add_var(gen[i], out, ty, label=d.varlab.get(v))
            ip.txt(f'{v}: {note or "all characters numeric; "}{gen[i]} generated as {ty}\n')
        k = int(np.isnan(out).sum())
        if k:
            ip.txt(f'({comma_int(k)} missing value{"s" if k > 1 else ""} generated)\n')


@command('tostring')
def cmd_tostring(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    rep, gen = p.opts.has('replace'), (p.opts.get('generate', 3) or '').split()
    if not rep and not gen:
        raise StataError('must specify either generate or replace option', 198)
    f = p.opts.get('format', 1)
    for i, v in enumerate(d.expand_varlist(p.body.split()) if p.body.strip() else list(d.vars)):
        if d.isstr(v):
            ip.txt(f'{v} already string; no {"replace" if rep else "generate"}\n')
            continue
        ff = d.formats.get(v) if p.opts.has('usedisplayformat', 1) else f
        x = d.cols[v]
        if ff:
            vals = [fmt_num(z, ff).strip() if z == z else miss_txt(z) for z in x]
        else:
            vals = [miss_txt(z) if z != z else num_to_macro(z) for z in x]
            ok = x[~np.isnan(x)]
            if not p.opts.has('force') and ok.size and d.types.get(v) in ('float', 'double') and np.any(np.array([E._real(s) for s, z in zip(vals, x) if z == z]) != ok):
                ip.txt(f'{v} cannot be converted reversibly; no {"replace" if rep else "generate"}\n')
                continue
        vals = np.array(vals, dtype=object)
        ty = 'str%d' % max(1, max((len(s) for s in vals), default=1))
        if rep:
            o = d.types.get(v)
            d.types[v], d.cols[v] = ty, vals
            d.vallab.pop(v, None)
            d.formats.pop(v, None)
            ip.txt(f'{v} was {o} now {ty}\n')
        else:
            d.add_var(gen[i], vals, ty, label=d.varlab.get(v))
            ip.txt(f'{gen[i]} generated as {ty}\n')


# ------------------------------------------------------------------ use / save / import
@command('use')
def cmd_use(ip, cmd, rest, by):
    p = parse_command(rest)
    fn = p.using if p.using is not None else unquote(p.body)
    if p.using is not None and p.body.strip():
        vars_ = p.body.split()
    else:
        vars_ = None
    if ip.data.n and not p.opts.has('clear') and False:
        raise StataError('no; dataset in memory has changed since last saved', 4)
    # Large files: read only the requested variables, and apply `if` block by block,
    # so that only what is kept is ever held in memory.
    chunk_if = bool(p.if_exp) and not p.in_range and not re.search(r'(?<![A-Za-z0-9_])_[nN](?![A-Za-z0-9_])', p.if_exp)
    path = _dataset_path(ip, fn)
    columns = None
    if vars_:
        from .data import read_dta_header
        hd = Data()
        hd.vars = read_dta_header(path)
        hd.cols = {v: None for v in hd.vars}
        want = set(hd.expand_varlist(vars_))
        columns = [v for v in hd.vars if v in want]     # file order, as before
    row_filter = None
    if chunk_if:
        def row_filter(blk):
            old = ip.data
            ip.data = blk
            try:
                return ip.mark(p, blk)
            finally:
                ip.data = old
    d = read_dta(path, columns=columns, row_filter=row_filter)
    d.filename = os.path.basename(path)
    if (p.if_exp and not chunk_if) or p.in_range:
        old = ip.data
        ip.data = d
        try:
            m = ip.mark(p, d)
        finally:
            ip.data = old
        d.keep_obs(m)
    ip.data = d


def _dataset_path(ip, fn):
    """Local path of a dataset given to `use` (downloading a URL once into the working folder)."""
    fn = fn.strip()
    if fn.startswith('http'):
        base = os.path.basename(fn)
        local = ip.path(base, must_exist=False)
        for cand in (local, os.path.join(ip.workdir, 'data', base), os.path.join(ip.workdir, base),
                     os.path.join('/examples/data', base)):
            if os.path.exists(cand):
                return cand
        try:
            from .web import fetch_bytes
            data = fetch_bytes(fn)
            with open(local, 'wb') as f:
                f.write(data)
            return local
        except Exception as e:  # noqa: BLE001
            raise StataError(f'file {fn} could not be opened ({e})', 601)
    return ip.path(fn, must_exist=True, ext='.dta')


def _load_dataset(ip, fn):
    path = _dataset_path(ip, fn)
    d = read_dta(path)
    d.filename = os.path.basename(path)
    return d


MIRROR = 'https://raw.githubusercontent.com/scunning1975/mixtape/master/'
MIRRORED = {'auto.dta'}


AUTO17 = {'make': 'Make and model', 'rep78': 'Repair record 1978', 'turn': 'Turn circle (ft.)', 'gear_ratio': 'Gear ratio', 'foreign': 'Car origin'}


@command('webuse', 'sysuse')
def cmd_webuse(ip, cmd, rest, by):
    p = parse_command(rest)
    nm = unquote(p.body.strip())
    w = nm.split()
    if cmd == 'sysuse' and nm == 'dir':
        ip.txt('  auto.dta (tải từ GitHub / fetched from GitHub)   cattaneo2.dta   usmacro2.dta\n')
        return
    if cmd == 'webuse' and w and w[0] in ('set', 'query'):
        if w[0] == 'set':
            ip._webuse = (w[1].rstrip('/') + '/') if len(w) > 1 else None
            if ip._webuse and not ip._webuse.startswith('http'):
                ip._webuse = 'https://' + ip._webuse
        ip.txt(f'(prefix now "{getattr(ip, "_webuse", None) or "https://www.stata-press.com/data/r17"}")\n')
        return
    if not nm.endswith('.dta'):
        nm += '.dta'
    path = next((c for c in (os.path.join(ip.workdir, 'data', nm), os.path.join(ip.workdir, nm), os.path.join('/examples/data', nm)) if os.path.exists(c)), None)
    if path is None:
        from .web import fetch_bytes
        pre = getattr(ip, '_webuse', None)
        srcs = [pre + nm] if pre else ([MIRROR + nm] if nm in MIRRORED else []) + ['https://www.stata-press.com/data/r17/' + nm]
        raw = None
        for u in srcs:
            try:
                raw = fetch_bytes(u)
                break
            except Exception:  # noqa: BLE001
                continue
        if raw is None:
            from .i18n import tr
            u = srcs[-1]
            raise StataError(f'file {nm} not found\n' + tr(
                f'(Trình duyệt không tải trực tiếp được {u}. Hãy tải tệp này về máy, đặt vào thư mục làm việc hoặc kéo thả vào web rồi chạy lại.)',
                f'(The browser could not download {u}. Save that file, put it in the working folder or drag it onto the page, then run again.)'), 601)
        path = os.path.join(ip.workdir, 'data', nm)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(raw)
    d = read_dta(path)
    if cmd == 'sysuse' and nm == 'auto.dta' and set(AUTO17) <= set(d.cols):      # the mirror holds an older file; use the labels Stata ships today
        d.label = '1978 automobile data'
        d.varlab.update(AUTO17)
    d.filename = nm
    ip.data = d
    if d.label:
        ip.txt(f'({d.label})\n')


@command('save')
def cmd_save(ip, cmd, rest, by):
    p = parse_command(rest)
    fn = unquote(p.body.strip()) or ip.data.filename
    path = ip.path(fn, ext='.dta')
    if ip.exists(path) and not p.opts.has('replace'):
        raise StataError(f'file {fn} already exists', 602)
    dd = os.path.dirname(path)
    if dd:
        os.makedirs(dd, exist_ok=True)
    write_dta(ip.data, path)
    ip.data.filename = os.path.basename(path)
    ip.txt(f'file {fn if fn.endswith(".dta") else fn + ".dta"} saved\n')


def _colname_to_idx(c):
    n = 0
    for ch in c.upper():
        n = n * 26 + ord(ch) - 64
    return n - 1


def _stata_name(raw, used, k, case):
    import unicodedata
    nm = str(raw).strip()
    nm = unicodedata.normalize('NFKD', nm.replace('đ', 'd').replace('Đ', 'D')).encode('ascii', 'ignore').decode()
    nm = re.sub(r'[^A-Za-z0-9_]', '_', nm)
    nm = re.sub(r'_+', '_', nm).strip('_')
    if case == 'lower':
        nm = nm.lower()
    elif case == 'upper':
        nm = nm.upper()
    if not nm or nm[0].isdigit():
        nm = ('_' + nm) if nm else f'v{k + 1}'
    nm = nm[:32]
    base, j = nm, 1
    while nm in used:
        nm = f'{base[:30]}{j}'
        j += 1
    used.add(nm)
    return nm


def _frame_to_data(ip, df, names_from, case, allstring=False):
    import pandas as pd
    d = Data()
    d.n = len(df)
    used = set()
    for k, c in enumerate(df.columns):
        col = df[c]
        num = pd.to_numeric(col, errors='coerce')
        nonnull = col.notna() & (col.astype(str).str.strip() != '')
        if allstring or (nonnull.sum() and num[nonnull].isna().any()):
            vals = np.array(['' if (x is None or (isinstance(x, float) and np.isnan(x))) else str(x) for x in col], dtype=object)
            _add_parsed(d, k, names_from[k] if names_from is not None else None, used, case, vals, True)
        else:
            _add_parsed(d, k, names_from[k] if names_from is not None else None, used, case,
                        num.to_numpy(dtype=float), False)
    return d


def _add_parsed(d, k, raw, used, case, vals, is_str, stats=None):
    """Add one imported column (already parsed) with Stata naming and storage-type rules.

    stats: optional (count, min, max, all_integer) of the non-missing values, computed
    block by block, so that no full-size temporary arrays are needed here.
    """
    good = raw is not None and str(raw).strip() not in ('', 'nan', 'None')
    nm = _stata_name(raw, used, k, case) if good else _stata_name(f'v{k + 1}', used, k, 'preserve')
    if is_str:
        d.add_var(nm, vals, 'str%d' % max(1, max((len(s_) for s_ in vals), default=1)))
    else:
        a = vals
        if stats is None:
            stats = _num_stats(a)
        cnt, mn, mx, allint = stats
        if cnt and allint:
            t = 'byte' if (mx <= 100 and mn >= -127) else ('int' if (mx <= 32740 and mn >= -32767) else
                                                           ('long' if abs(mx) < 2.1e9 and abs(mn) < 2.1e9 else 'double'))
        else:
            t = 'double'
        if t != 'double' and a.dtype == np.float64:
            # values are already whole numbers: store as is (store_cast would only copy)
            check_name(nm)
            if nm in d.cols:
                raise StataError(f'variable {nm} already defined', 110)
            d.vars.append(nm)
            d.cols[nm] = a
            d.types[nm] = t
            d.formats[nm] = default_format(t)
        else:
            d.add_var(nm, a, t)
    if good and str(raw) != nm:
        d.varlab[nm] = str(raw)[:80]


def _num_stats(a):
    ok = a[~np.isnan(a)]
    if not ok.size:
        return (0, 0.0, 0.0, True)
    return (int(ok.size), float(ok.min()), float(ok.max()), bool(np.all(ok == np.trunc(ok))))


def _merge_stats(s0, s1):
    if s0 is None or not s0[0]:
        return s1
    if not s1[0]:
        return s0
    return (s0[0] + s1[0], min(s0[1], s1[1]), max(s0[2], s1[2]), s0[3] and s1[3])


CSV_CHUNK = 200_000    # rows per block when importing delimited text


def _csv_str_block(col):
    return np.array(['' if (x is None or (isinstance(x, float) and np.isnan(x))) else str(x) for x in col], dtype=object)


def _import_delimited_fast(path, delim, enc, vn, rr, case, allstring, skipinit):
    """Block-by-block `import delimited` with the C parser.

    Gives the same result as reading the whole file with the Python parser (same
    missing-value codes, same numeric/string rule per column), but only one block of
    text is held at a time, so files of hundreds of MB (e.g. CEPII BACI) fit in the
    browser's memory. Returns None when the file needs the general (slow) reader.
    """
    import csv
    import pandas as pd
    if delim is None:
        with open(path, encoding=enc, newline='') as f:
            line = f.readline()
        try:
            delim = csv.Sniffer().sniff(line).delimiter
        except csv.Error:
            return None
    if len(delim) != 1:
        return None
    hdr = None if vn == 'nonames' else int(vn) - 1
    if hdr is not None and (hdr < 0 or hdr >= CSV_CHUNK):
        return None
    lo, hi = 0, None
    if rr:
        a_, _, b_ = rr.partition(':')
        lo = int(a_) - 2 if a_ else 0
        hi = int(b_) - 1 if b_ else None
        if lo < 0 or (hi is not None and hi < 0):
            return None
    first = hdr + 1 if hdr is not None else 0
    state = {'names': None, 'ncol': None}

    def blocks(usecols=None):
        rd = pd.read_csv(path, sep=delim, header=None, dtype=str, encoding=enc, engine='c',
                         keep_default_na=False, skipinitialspace=skipinit, chunksize=CSV_CHUNK,
                         usecols=usecols)
        pos = 0
        with rd:
            for ch in rd:
                n = len(ch)
                if usecols is None and state['ncol'] is None:
                    state['ncol'] = ch.shape[1]
                    if hdr is not None:
                        state['names'] = list(ch.iloc[hdr])
                i0 = pos - first                    # data-row index of this block's first row
                s0 = max(0, lo - i0)
                s1 = n if hi is None else max(0, min(n, hi - i0))
                pos += n
                if s0 >= s1:
                    continue
                sub = ch.iloc[s0:s1] if (s0 or s1 < n) else ch
                sub = sub.copy() if sub is not ch else sub
                for c in sub.columns:          # same as .replace({'': None, 'NA': None, '.': None}), faster
                    col = sub[c].to_numpy(dtype=object)
                    hit = pd.Series(col).isin(('', 'NA', '.')).to_numpy()
                    if hit.any():
                        col = col.copy()
                        col[hit] = None
                        sub[c] = col
                yield sub

    parts, is_str, flipped, stats = {}, {}, [], {}
    nrow = 0
    for sub in blocks():
        nrow += len(sub)
        for c in sub.columns:
            if c not in parts:
                parts[c], is_str[c] = [], bool(allstring)
            if c in flipped:
                continue
            col = sub[c]
            if is_str[c]:
                parts[c].append(_csv_str_block(col))
                continue
            num = pd.to_numeric(col, errors='coerce')
            bad = num.isna().to_numpy() & col.notna().to_numpy()
            if bad.any() and (col[bad].astype(str).str.strip() != '').any():
                # a text value after numeric blocks: the column is a string; reread it below
                flipped.append(c)
                parts[c] = []
                is_str[c] = True
                continue
            a = num.to_numpy(dtype=float)
            stats[c] = _merge_stats(stats.get(c), _num_stats(a))
            parts[c].append(a)
        del sub
    if state['ncol'] is None:
        return None
    if flipped:
        got = {c: [] for c in flipped}
        for sub in blocks(usecols=flipped):
            for c in flipped:
                got[c].append(_csv_str_block(sub[c]))
        parts.update(got)
    d = Data()
    d.n = nrow
    used = set()
    names = state['names']
    for k in range(state['ncol']):
        if k in parts and parts[k]:
            vals = parts[k][0] if len(parts[k]) == 1 else np.concatenate(parts[k])
        else:
            vals = np.array([], dtype=object) if is_str.get(k) else np.array([], dtype=float)
        parts[k] = None
        _add_parsed(d, k, names[k] if names is not None else None, used, case, vals, is_str.get(k, bool(allstring)),
                    stats=None if is_str.get(k) else stats.get(k, (0, 0.0, 0.0, True)))
    return d


@command('import', 'insheet')
def cmd_import(ip, cmd, rest, by):
    import pandas as pd
    p = parse_command(rest)
    if cmd == 'insheet':
        kind = 'delimited'
        body = p.body
    else:
        bb = p.body.split(None, 1)
        kind = bb[0] if bb else ''
        body = bb[1] if len(bb) > 1 else ''
    fn = p.using if p.using is not None else unquote(body.strip())
    path = ip.path(fn, must_exist=True)
    o = p.opts
    if kind.startswith('exc'):
        sheet = unquote(o.get('sheet') or '') or 0
        try:
            raw = pd.read_excel(path, sheet_name=sheet, header=None, dtype=object)
        except ImportError:
            raise StataError('import excel needs openpyxl (loading...) — run the command again', 198)
        cr = o.get('cellrange')
        if cr:
            m = re.match(r'^([A-Za-z]+)(\d+)?(?::([A-Za-z]+)(\d+)?)?$', cr.strip())
            c0 = _colname_to_idx(m.group(1))
            r0 = int(m.group(2)) - 1 if m.group(2) else 0
            c1 = _colname_to_idx(m.group(3)) + 1 if m.group(3) else raw.shape[1]
            r1 = int(m.group(4)) if m.group(4) else raw.shape[0]
            raw = raw.iloc[r0:r1, c0:c1]
        raw = raw.dropna(how='all').dropna(axis=1, how='all')
        if o.has('firstrow'):
            names = list(raw.iloc[0])
            df = raw.iloc[1:].reset_index(drop=True)
        else:
            names = [_excel_col(raw.columns.get_loc(c)) for c in raw.columns] if False else \
                [None] * raw.shape[1]
            df = raw.reset_index(drop=True)
            if names[0] is None:
                names = [_excel_letter(k + (_colname_to_idx(re.match(r'[A-Za-z]+', cr).group(0)) if cr else 0)) for k in range(raw.shape[1])]
        case = (o.get('case') or 'preserve').strip()
        d = _frame_to_data(ip, df, names, case, allstring=o.has('allstring'))
        for k, nm in enumerate(d.vars):
            if not o.has('firstrow'):
                d.varlab.pop(nm, None)
    elif kind.startswith('delim') or kind == '':
        delim = o.get('delimiters', 5)
        delim = unquote(delim) if delim else None
        if delim in ('tab', '\\t'):
            delim = '\t'
        enc = unquote(o.get('encoding') or 'utf-8')
        vn = (o.get('varnames') or '1').strip()
        case = (o.get('case') or 'lower').strip()
        rr = o.get('rowrange')
        allstr = o.has('stringcols') and o.get('stringcols') == '_all'
        d = None
        for enc_, skip_ in ((enc, True), ('latin-1', False)):
            try:
                d = _import_delimited_fast(path, delim, enc_, vn, rr, case, allstr, skip_)
                break
            except (UnicodeDecodeError, LookupError):
                continue
            except MemoryError:
                raise
            except StataError:
                raise
            except Exception:  # noqa: BLE001  unusual layout: use the general reader below
                d = None
                break
        if d is None:
            try:
                raw = pd.read_csv(path, sep=delim, header=None, dtype=str, encoding=enc, engine='python',
                                  keep_default_na=False, skipinitialspace=True)
            except (UnicodeDecodeError, LookupError):
                raw = pd.read_csv(path, sep=delim, header=None, dtype=str, encoding='latin-1', engine='python',
                                  keep_default_na=False)
            if vn == 'nonames':
                names = [None] * raw.shape[1]
                df = raw
            else:
                r = int(vn) - 1
                names = list(raw.iloc[r])
                df = raw.iloc[r + 1:].reset_index(drop=True)
            if rr:
                a_, _, b_ = rr.partition(':')
                df = df.iloc[(int(a_) - 2 if a_ else 0):(int(b_) - 1 if b_ else None)]
            df = df.replace({'': None, 'NA': None, '.': None})
            d = _frame_to_data(ip, df, names, case, allstring=allstr)
    else:
        raise StataError(f'import {kind} not supported', 198)
    if ip.data.n and not o.has('clear') and False:
        raise StataError('no; dataset in memory has changed since last saved', 4)
    d.filename = os.path.basename(path)
    ip.data = d
    ip.txt(f'({len(d.vars)} var{"s" if len(d.vars) != 1 else ""}, {comma_int(d.n)} obs)\n')


def _excel_letter(k):
    s_ = ''
    k += 1
    while k:
        k, r = divmod(k - 1, 26)
        s_ = chr(65 + r) + s_
    return s_


def _excel_col(k):
    return _excel_letter(k)


@command('export', 'outsheet')
def cmd_export2(ip, cmd, rest, by):
    import pandas as pd
    p = parse_command(rest)
    body = p.body.split()
    if cmd == 'outsheet':
        kind, vlist = 'delimited', body
    else:
        kind, vlist = (body[0] if body else ''), body[1:]
    d = ip.data
    if p.using is None:
        # export excel/delimited filename (without using): exports all variables
        fn = p.body.split(None, 1)[1].strip() if cmd != 'outsheet' and len(p.body.split(None, 1)) > 1 else ''
        if not fn:
            raise StataError('using required', 100)
        p.using, vlist = unquote(fn), []
    vars_ = d.expand_varlist(vlist) if vlist else list(d.vars)
    m = ip.mark(p)
    path = ip.path(p.using)
    if ip.exists(path) and not p.opts.has('replace') and not kind.startswith('exc'):
        raise StataError(f'file {p.using} already exists', 602)
    nolab = p.opts.has('nolabel')
    cols = {}
    for v in vars_:
        x = d.cols[v][m]
        if d.isstr(v):
            cols[v] = list(x)
        else:
            out = []
            for val in x:
                if np.isnan(val):
                    out.append(None)
                else:
                    t = None if nolab else d.value_text(v, val)
                    out.append(t if t is not None else (int(val) if val == int(val) else float(val)))
            cols[v] = out
    df = pd.DataFrame(cols)
    if kind.startswith('exc'):
        fr = (p.opts.get('firstrow') or '').strip()
        if fr.startswith('varl'):
            df.columns = [d.varlab.get(v) or v for v in vars_]
        sheet = unquote(p.opts.get('sheet') or 'Sheet1').split(',')[0].strip('"')
        header = bool(fr)
        mode = 'a' if (os.path.exists(path) and not p.opts.has('replace')) else 'w'
        kw = {'if_sheet_exists': 'replace'} if mode == 'a' else {}
        with pd.ExcelWriter(path, engine='openpyxl', mode=mode, **kw) as w:
            df.to_excel(w, sheet_name=sheet, index=False, header=header)
    elif kind.startswith('delim') or cmd == 'outsheet':
        delim = unquote(p.opts.get('delimiter') or ',')
        if delim == 'tab':
            delim = '\t'
        df.to_csv(path, index=False, sep=delim, header=not p.opts.has('novarnames'))
    else:
        raise StataError(f'export {kind} not supported', 198)
    ip.txt(f'file {p.using} saved\n')


# ------------------------------------------------------------------ merge / append
@command('merge')
def cmd_merge(ip, cmd, rest, by):
    p = parse_command(rest)
    m = re.match(r'^\s*(1:1|m:1|1:m|m:m)\s+(.*)$', p.body)
    if not m:
        raise StataError('merge syntax: merge 1:1 varlist using filename', 198)
    kind = m.group(1)
    d = ip.data
    keys = d.expand_varlist(m.group(2).split())
    u = _load_dataset(ip, p.using)
    for k in keys:
        if k not in u.cols:
            raise StataError(f'variable {k} not found in using data', 111)

    def keytuples(dd):
        return [tuple((dd.cols[k][i] if dd.isstr(k) else float(dd.cols[k][i])) for k in keys) for i in range(dd.n)]
    km = keytuples(d)
    ku = keytuples(u)
    if kind[2] == '1':
        if len(set(ku)) != len(ku):
            raise StataError('variable(s) ' + ' '.join(keys) + ' do not uniquely identify observations in the using data', 459)
    if kind[0] == '1':
        if len(set(km)) != len(km):
            raise StataError('variable(s) ' + ' '.join(keys) + ' do not uniquely identify observations in the master data', 459)
    umap = {}
    for i, t in enumerate(ku):
        umap.setdefault(t, []).append(i)
    rows_m, rows_u, merge = [], [], []
    used = set()
    for i, t in enumerate(km):
        js = umap.get(t)
        if js:
            for j in (js if kind == '1:m' else js[:1]):
                rows_m.append(i)
                rows_u.append(j)
                merge.append(3)
                used.add(j)
        else:
            rows_m.append(i)
            rows_u.append(-1)
            merge.append(1)
    for j in range(u.n):
        if j not in used:
            rows_m.append(-1)
            rows_u.append(j)
            merge.append(2)
    rows_m = np.array(rows_m, dtype=int)
    rows_u = np.array(rows_u, dtype=int)
    merge = np.array(merge, dtype=float)
    upd = p.opts.has('update')
    keep_opt = p.opts.get('keep')
    sel = np.ones(len(merge), dtype=bool)
    if keep_opt:
        allowed = set()
        for t in keep_opt.split():
            if t.startswith('mat') or t == '3':
                allowed.add(3)
            if t.startswith('mas') or t == '1':
                allowed.add(1)
            if t.startswith('us') or t == '2':
                allowed.add(2)
        sel = np.isin(merge, list(allowed))
    nd = Data()
    n = int(sel.sum())
    nd.n = n
    rm, ru, mg = rows_m[sel], rows_u[sel], merge[sel]
    for v in d.vars:
        col = d.cols[v]
        if d.isstr(v):
            vals = np.array([col[i] if i >= 0 else '' for i in rm], dtype=object)
        else:
            vals = np.array([col[i] if i >= 0 else np.nan for i in rm], dtype=float)
        if v in keys:
            ucol = u.cols[v]
            for k in range(n):
                if rm[k] < 0:
                    vals[k] = ucol[ru[k]]
        nd.vars.append(v)
        nd.cols[v] = vals
        nd.types[v] = d.types[v]
        nd.formats[v] = d.formats[v]
        if v in d.varlab:
            nd.varlab[v] = d.varlab[v]
        if v in d.vallab:
            nd.vallab[v] = d.vallab[v]
    for v in u.vars:
        if v in keys:
            continue
        col = u.cols[v]
        if v in nd.cols:
            if upd:
                cur = nd.cols[v]
                for k in range(n):
                    if ru[k] >= 0 and (cur[k] == '' if u.isstr(v) else np.isnan(cur[k])):
                        cur[k] = col[ru[k]]
            continue
        if u.isstr(v):
            vals = np.array([col[i] if i >= 0 else '' for i in ru], dtype=object)
        else:
            vals = np.array([col[i] if i >= 0 else np.nan for i in ru], dtype=float)
        nd.vars.append(v)
        nd.cols[v] = vals
        nd.types[v] = u.types[v]
        nd.formats[v] = u.formats[v]
        if v in u.varlab:
            nd.varlab[v] = u.varlab[v]
        if v in u.vallab:
            nd.vallab[v] = u.vallab[v]
    nd.labels = dict(d.labels)
    for k, v in u.labels.items():
        nd.labels.setdefault(k, v)
    nd.label = d.label
    nd.ts = d.ts
    nd.filename = d.filename
    if not p.opts.has('nogenerate') and not p.opts.has('nogen'):
        gname = p.opts.get('generate', 3) or '_merge'
        nd.add_var(gname, mg, 'byte')
        nd.labels['_merge'] = {1.0: 'Master only (1)', 2.0: 'Using only (2)', 3.0: 'Matched (3)'}
        nd.vallab[gname] = '_merge'
    ip.data = nd
    n1, n2, n3 = int((merge == 1).sum()), int((merge == 2).sum()), int((merge == 3).sum())
    if not p.opts.has('noreport'):
        ip.txt('\n    Result                      Number of obs\n')
        ip.txt('    -----------------------------------------\n')
        ip.txt(f'    Not matched              {comma_int(n1 + n2):>16}\n')
        if n1 + n2:
            ip.txt(f'        from master          {comma_int(n1):>16}  (_merge==1)\n')
            ip.txt(f'        from using           {comma_int(n2):>16}  (_merge==2)\n')
        ip.txt('\n')
        ip.txt(f'    Matched                  {comma_int(n3):>16}  (_merge==3)\n')
        ip.txt('    -----------------------------------------\n')


@command('append')
def cmd_append(ip, cmd, rest, by):
    p = parse_command(rest)
    files = split_top(p.using) if p.using else []
    d = ip.data
    for fn in files:
        u = _load_dataset(ip, unquote(fn))
        n0, n1 = d.n, u.n
        for v in d.vars:
            if v in u.cols:
                if d.isstr(v) != u.isstr(v):
                    raise StataError(f'variable {v} is str in one dataset and numeric in other', 106)
                d.cols[v] = np.concatenate([d.cols[v], u.cols[v]])
            else:
                fill = np.array([''] * n1, dtype=object) if d.isstr(v) else np.full(n1, np.nan)
                d.cols[v] = np.concatenate([d.cols[v], fill])
        for v in u.vars:
            if v not in d.cols:
                fill = np.array([''] * n0, dtype=object) if u.isstr(v) else np.full(n0, np.nan)
                d.vars.append(v)
                d.cols[v] = np.concatenate([fill, u.cols[v]])
                d.types[v] = u.types[v]
                d.formats[v] = u.formats[v]
                if v in u.varlab:
                    d.varlab[v] = u.varlab[v]
        for k, v in u.labels.items():
            d.labels.setdefault(k, v)
        d.n = n0 + n1
        d.sortedby = []


# ------------------------------------------------------------------ collapse
_STATS = ('mean', 'sd', 'sum', 'rawsum', 'count', 'min', 'max', 'median', 'first', 'last', 'firstnm',
          'lastnm', 'semean', 'sebinomial', 'iqr', 'p1', 'p5', 'p10', 'p25', 'p50', 'p75', 'p90', 'p95', 'p99')


@command('collapse')
def cmd_collapse(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    byv = d.expand_varlist(p.opts.get('by').split()) if p.opts.has('by') else []
    mask = ip.mark(p)
    w = None
    if p.weight:
        w = np.asarray(E.eval_expr(p.weight[1], E.Ctx(ip, d)), dtype=float) * np.ones(d.n)
    specs = []
    stat = 'mean'
    for tok in split_top(re.sub(r'\s*=\s*', '=', p.body)):
        m = re.match(r'^\((\w+)\)$', tok)
        if m:
            stat = m.group(1)
            continue
        if '=' in tok:
            nn, src = tok.split('=', 1)
            specs.append((stat, nn, d.resolve(src)))
        else:
            for v in d.expand_varlist([tok]):
                specs.append((stat, v, v))
    from . import grp
    if p.opts.has('cw'):
        for _, _, src in specs:
            mask &= ~np.isnan(d.cols[src].astype(float))
    midx = np.flatnonzero(mask)
    if not midx.size:
        raise StataError('no observations', 2000)
    gid = grp.codes([d.cols[v][midx] for v in byv]) if byv else np.zeros(len(midx), dtype=int)
    G = int(gid.max()) + 1
    _, gfirst = np.unique(gid, return_index=True)
    ww = w[midx] if w is not None else None
    wt = p.weight[0] if p.weight else None
    nd = Data()
    nd.n = G
    for v in byv:
        nd.add_var(v, d.cols[v][midx][gfirst], d.types[v])
        if v in d.varlab:
            nd.varlab[v] = d.varlab[v]
        if v in d.vallab:
            nd.vallab[v] = d.vallab[v]
        nd.formats[v] = d.formats[v]
    for stat, nn, src in specs:
        x = d.cols[src].astype(float)
        xv = x[midx]
        pm = re.match(r'^p(\d+)$', stat)
        if stat in ('first', 'last'):
            pick = gfirst if stat == 'first' else (len(gid) - 1 - np.unique(gid[::-1], return_index=True)[1])
            out = xv[pick]
        elif pm:
            out = grp.stat('pctile', xv, gid, G, ww, wt, p=float(pm.group(1)))
        else:
            try:
                out = grp.stat({'firstnm': 'first', 'lastnm': 'last', 'sem': 'semean'}.get(stat, stat), xv, gid, G, ww, wt)
            except KeyError:
                raise StataError(f'({stat}) invalid statistic', 198)
        t = 'double' if stat not in ('count',) else 'long'
        if stat in ('min', 'max', 'first', 'last', 'firstnm', 'lastnm', 'median', 'p50') and d.types.get(src) in ('byte', 'int', 'long', 'float'):
            t = d.types[src]
        if stat == 'mean' and d.types.get(src) != 'double':
            t = 'float'
        nd.add_var(nn, out, t)
        lab = d.varlab.get(src, src)
        nd.varlab[nn] = f'({stat}) {lab}' if nn != src or stat != 'mean' else f'(mean) {lab}'
    nd.labels = dict(d.labels)
    ip.data = nd
    ip.data.sortedby = list(byv)


# ------------------------------------------------------------------ describe
@command('describe')
def cmd_describe(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body)) if p.body.strip() else d.vars
    if not p.body.strip() or p.opts.has('short'):
        fn = d.filename or ''
        if fn:
            ip.txt(f'\nContains data from ')
            ip.res(fn + '\n')
        else:
            ip.txt('\nContains data\n')
        ip.txt(f' Observations: {comma_int(d.n):>13}{"  " + d.label if d.label else ""}\n')
        ip.txt(f'    Variables: {len(d.vars):>13}\n')
    if p.opts.has('short'):
        return
    ip.txt('-' * 79 + '\n')
    ip.txt('Variable      Storage   Display    Value\n')
    ip.txt('    name         type    format    label      Variable label\n')
    ip.txt('-' * 79 + '\n')
    for v in vars_:
        name = abbrev(v, 15)
        ip.res(f'{name:<16}')
        ip.txt(f'{d.types[v]:<8}{d.formats.get(v, ""):<11}{(d.vallab.get(v, "") or "")[:10]:<11}{d.varlab.get(v, "")}\n')
    ip.txt('-' * 79 + '\n')
    sb = ' '.join(d.sortedby)
    ip.txt(f'Sorted by: {sb}\n')
    ip.set_r(scalars={'N': d.n, 'k': len(d.vars)})


@command('count')
def cmd_count(ip, cmd, rest, by):
    p = parse_command(rest)
    byc = _by_ctx(ip, by)
    m = ip.mark(p, ip.data, byc)
    if by:
        gid = byc[0]
        for g in range(int(gid.max()) + 1 if len(gid) else 0):
            sel = gid == g
            first = np.flatnonzero(sel)[0]
            hdr = ', '.join(f'{v} = {_valtxt(ip.data, v, ip.data.cols[v][first])}' for v in by)
            ip.txt('-' * 79 + f'\n-> {hdr}\n')
            ip.res(f'  {comma_int(int(m[sel].sum()))}\n')
    n = int(m.sum())
    if not by:
        ip.res(f'  {comma_int(n)}\n')
    ip.set_r(scalars={'N': n})


def _valtxt(d, v, x):
    if d.isstr(v):
        return x
    t = d.value_text(v, x)
    return t if t is not None else g_fmt(x)


@command('list')
def cmd_list(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body)) if p.body.strip() else list(d.vars)
    m = ip.mark(p)
    idx = np.flatnonzero(m)
    nolab = p.opts.has('nolabel')
    sepby = p.opts.get('sepby')
    sepby = d.expand_varlist(sepby.split()) if sepby else None
    cols = []
    for v in vars_:
        vals = []
        for i in idx:
            x = d.cols[v][i]
            if d.isstr(v):
                vals.append(str(x))
            else:
                t = None if nolab else d.value_text(v, x)
                if t is not None:
                    vals.append(t)
                else:
                    f = d.formats.get(v, '%9.0g')
                    vals.append(fmt_num(x, f).strip())
        w = max([len(abbrev(v, 8))] + [len(s) for s in vals]) if vals else len(v)
        w = min(w, 32)
        cols.append((abbrev(v, max(8, min(w, 12))), vals, w, d.isstr(v)))
    if not idx.size:
        return
    noobs = p.opts.has('noobs')
    if p.opts.has('clean', 3):
        wd = 0 if noobs else len(str(idx[-1] + 1)) + 1
        ip.txt('\n' + ' ' * (wd + 3) + '   '.join(c[0][:c[2]].ljust(c[2]) if c[3] else c[0][:c[2]].rjust(c[2]) for c in cols).rstrip() + '\n')
        for r, i in enumerate(idx):
            ip.txt('' if noobs else f'{str(i + 1) + ".":>{wd}}')
            ip.res('   ' + '   '.join(c[1][r][:c[2]].ljust(c[2]) if c[3] else c[1][r][:c[2]].rjust(c[2]) for c in cols).rstrip() + '\n')
        return
    total = sum(c[2] + 3 for c in cols) - 1
    width = len(str(idx[-1] + 1)) + 2
    pad = ' ' * (width + 1)
    ip.txt('\n' + pad + '+' + '-' * total + '+\n')
    ip.txt(pad + '|' + ''.join((' ' + (c[0][:c[2]].ljust(c[2]) if c[3] else c[0][:c[2]].rjust(c[2])) + ' ' + ('' if k == len(cols) - 1 else ' ')) for k, c in enumerate(cols)).rstrip().ljust(total) + '|\n')
    ip.txt(pad + '|' + '-' * total + '|\n')
    prevkey = None
    for r, i in enumerate(idx):
        if sepby:
            key = tuple(d.cols[v][i] for v in sepby)
            if prevkey is not None and key != prevkey:
                ip.txt(pad + '|' + '-' * total + '|\n')
            prevkey = key
        elif r and r % 5 == 0 and not p.opts.has('separator') and not p.opts.has('sep'):
            ip.txt(pad + '|' + '-' * total + '|\n')
        line = ''.join((' ' + (c[1][r][:c[2]].ljust(c[2]) if c[3] else c[1][r][:c[2]].rjust(c[2])) + ' ' + ('' if k == len(cols) - 1 else ' ')) for k, c in enumerate(cols))
        ip.txt(f'{"" if noobs else str(i + 1) + ".":>{width}} |')
        ip.res(line.rstrip().ljust(total))
        ip.txt('|\n')
    ip.txt(pad + '+' + '-' * total + '+\n')


@command('browse', 'edit')
def cmd_browse(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body)) if p.body.strip() else list(d.vars)
    m = ip.mark(p)
    ip.browse_request = (vars_, np.flatnonzero(m))
    ip.txt('(Data Browser opened in the "Data" tab)\n')


@command('codebook')
def cmd_codebook(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vars_ = d.expand_varlist(split_top(p.body)) if p.body.strip() else d.vars
    for v in vars_:
        ip.txt('-' * 79 + '\n')
        ip.res(f'{v}')
        ip.txt(f'{d.varlab.get(v, "(unlabeled)"):>{79 - len(v)}}\n')
        ip.txt('-' * 79 + '\n\n')
        x = d.cols[v]
        if d.isstr(v):
            uniq = len(set(x))
            miss = int(np.sum(x == ''))
            ip.txt(f'{"Type:":>20} String ({d.types[v]})\n\n')
            ip.txt(f'{"Unique values:":>20} {uniq:<12}Missing "": {miss}/{comma_int(d.n)}\n\n')
            continue
        ok = x[~np.isnan(x)]
        uniq = np.unique(ok)
        miss = int(np.isnan(x).sum())
        ip.txt(f'{"Type:":>20} Numeric ({d.types[v]})\n')
        if v in d.vallab:
            ip.txt(f'{"Label:":>20} {d.vallab[v]}\n')
        ip.txt('\n')
        if ok.size:
            ip.txt(f'{"Range:":>20} [{g_fmt(ok.min())},{g_fmt(ok.max())}]{"Units:":>20} {_units(ok)}\n')
        ip.txt(f'{"Unique values:":>20} {comma_int(len(uniq)):<16}Missing .: {comma_int(miss)}/{comma_int(d.n)}\n\n')
        if len(uniq) <= 9 or (p.opts.has('tab') and len(uniq) <= int(p.opts.get('tab') or 9)):
            ip.txt(f'{"Tabulation:":>20} Freq.   Value\n')
            for u in uniq:
                c = int(np.sum(ok == u))
                lab = d.value_text(v, u)
                ip.res(f'{comma_int(c):>27}  ')
                ip.txt(f'{g_fmt(u):>8}' + (f'  {lab}' if lab else '') + '\n')
            if miss:
                ip.res(f'{comma_int(miss):>27}  ')
                ip.txt(f'{".":>8}\n')
        elif ok.size:
            from .cmds_data import _stata_pctile as pc
            ip.txt(f'{"Mean:":>20} {g_fmt(ok.mean())}\n{"Std. dev.:":>20} {g_fmt(ok.std(ddof=1) if ok.size > 1 else np.nan)}\n\n')
            ip.txt(f'{"Percentiles:":>20}{"10%":>10}{"25%":>10}{"50%":>10}{"75%":>10}{"90%":>10}\n')
            ip.res(' ' * 20 + ''.join(f'{g_fmt(pc(ok, q)):>10}' for q in (10, 25, 50, 75, 90)) + '\n')
        ip.txt('\n')


def _units(ok):
    for u in (1, 0.1, 0.01, 0.001, 1e-4, 1e-5, 1e-6, 1e-7):
        if np.allclose(ok / u, np.round(ok / u), atol=1e-6):
            return g_fmt(u)
    return '1.000e-07'


@command('misstable')
def cmd_misstable(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    parts = p.body.split()
    sub = parts[0] if parts else 'summarize'
    vars_ = d.expand_varlist(parts[1:]) if len(parts) > 1 else [v for v in d.vars if not d.isstr(v)]
    if sub.startswith('sum'):
        ip.txt(f'{"Obs<.":>63}\n')
        ip.txt(f'{"+------------------------------":>79}\n')
        ip.txt(f'{"|":>48} | Unique\n')
        ip.txt('    Variable |     Obs=.     Obs>.     Obs<.  | values        Min         Max\n')
        ip.txt('-------------+--------------------------------+------------------------------\n')
        for v in vars_:
            x = d.cols[v]
            miss = int(np.isnan(x).sum())
            if not miss:
                continue
            ok = x[~np.isnan(x)]
            ip.txt(f'{abbrev(v):>12} |')
            ip.res(f'{comma_int(miss):>10}{"":>10}{comma_int(ok.size):>10}')
            ip.txt('  |')
            nu = len(np.unique(ok))
            ip.res(f'{(comma_int(nu) if nu <= 500 else ">500"):>7}{g_fmt(ok.min()):>11}{g_fmt(ok.max()):>12}\n')
        ip.txt('-' * 78 + '\n')
    elif sub.startswith('pat'):
        M = np.column_stack([np.isnan(d.cols[v]) for v in vars_])
        anym = [v for k, v in enumerate(vars_) if M[:, k].any()]
        cols = [vars_.index(v) for v in anym]
        from collections import Counter
        pats = Counter(tuple(int(not M[i, c]) for c in cols) for i in range(d.n))
        ip.txt('\n    Missing-value patterns\n      (1 means complete)\n\n')
        ip.txt('              |   Pattern\n    Percent   |  ' + '  '.join(str(k + 1) for k in range(len(cols))) + '\n')
        ip.txt('  ------------+-------------\n')
        for pat, c in sorted(pats.items(), key=lambda t: -t[1]):
            ip.res(f'  {100 * c / d.n:>8.0f}%   |  ' + '  '.join(str(x) for x in pat) + '\n')
        ip.txt('  ------------+-------------\n       100%\n\n  Variables are  ' +
               ' '.join(f'({k + 1}) {v}' for k, v in enumerate(anym)) + '\n')


# ------------------------------------------------------------------ xtset / tsset
@command('xtset', 'tsset')
def cmd_xtset(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    toks = p.body.split()
    if not toks:
        if not d.ts:
            if cmd == 'tsset':
                raise StataError('time variable not set, use tsset varname ...', 111)
            raise StataError('panel variable not set; use xtset varname ...', 459)
        toks = [x for x in (d.ts.get('panel'), d.ts.get('time')) if x]
    if p.body.strip() == 'clear' or (not p.body.strip() and p.opts.has('clear')):
        d.ts = None
        return
    noargs = not p.body.split()
    toks = d.expand_varlist(toks)
    if noargs:
        if cmd == 'xtset' and not d.ts.get('panel'):
            raise StataError('panel variable not set; use xtset varname ...', 459)
        panel, time = d.ts.get('panel'), d.ts.get('time')
    elif cmd == 'xtset' or len(toks) == 2:
        panel = toks[0]
        time = toks[1] if len(toks) > 1 else None
    else:
        panel, time = None, toks[0]
    unitfmt = {'daily': '%td', 'weekly': '%tw', 'monthly': '%tm', 'quarterly': '%tq', 'halfyearly': '%th',
               'yearly': '%ty', 'generic': '%9.0g'}
    for u, f in unitfmt.items():
        if time and p.opts.has(u):
            d.formats[time] = f
    if time and (d.isstr(time)):
        raise StataError(f'time variable {time} must be numeric', 109)
    d.ts = {'panel': panel, 'time': time,
            'delta': float(p.opts.get('delta') or ((d.ts or {}).get('delta', 1) if noargs else 1))}
    keys = ([panel] if panel else []) + ([time] if time else [])
    d.sort(keys)
    if time:
        tv0 = d.cols[time].astype(float)
        pv0 = d.cols[panel].astype(float) if panel else np.zeros(d.n)
        ok0 = ~np.isnan(tv0) & ~np.isnan(pv0)
        pairs = np.column_stack([pv0[ok0], tv0[ok0]])
        if len(np.unique(pairs, axis=0)) < len(pairs):
            d.ts = None
            raise StataError('repeated time values within panel' if panel else 'repeated time values in sample', 451)
    tfmt = d.formats.get(time, '') if time else ''
    from .dates import is_tfmt, fmt_t
    unit_name = {'d': 'day', 'w': 'week', 'm': 'month', 'q': 'quarter', 'h': 'halfyear', 'y': 'year'}
    tkind = tfmt.strip().lstrip('%-')[1] if is_tfmt(tfmt) else None
    show = (lambda v: fmt_t(v, tfmt).strip()) if tkind else (lambda v: g_fmt(v).strip())
    if panel:
        pv = d.cols[panel]
        groups = np.unique(pv[~np.isnan(pv)])
        bal = 'strongly balanced'
        if time:
            tv = d.cols[time]
            cnt = np.unique(pv[~np.isnan(pv)], return_counts=True)[1]
            nts = len(np.unique(tv[~np.isnan(tv)]))
            if cnt.size and cnt.min() != cnt.max():
                bal = 'unbalanced'
            elif nts * len(groups) != d.n:
                bal = 'weakly balanced'
        else:
            cnt = np.unique(pv[~np.isnan(pv)], return_counts=True)[1]
            bal = 'balanced' if cnt.size and cnt.min() == cnt.max() else 'unbalanced'
        ip.txt(f'\nPanel variable: ')
        ip.res(f'{panel} ({bal})\n')
    if time:
        tv = d.cols[time].astype(float)
        ok = ~np.isnan(tv)
        delta = d.ts['delta']
        pv = d.cols[panel].astype(float) if panel else np.zeros(d.n)
        ngap = 0
        oo = np.flatnonzero(ok & ~np.isnan(pv))
        oo = oo[np.lexsort((tv[oo], pv[oo]))]
        ngap = int(np.sum((np.diff(pv[oo]) == 0) & (np.round(np.diff(tv[oo]) / delta) > 1)))
        ip.txt(f' Time variable: ' if panel else 'Time variable: ')
        ip.res(f'{time}, {show(tv[ok].min())} to {show(tv[ok].max())}')
        ip.res('\n' if not ngap else (', but with a gap\n' if ngap == 1 else ', but with gaps\n'))
        ip.txt(f'         Delta: ' if panel else '        Delta: ')
        un = unit_name.get(tkind, 'unit')
        dl = g_fmt(delta).strip()
        ip.res(f'{dl} {un}{"s" if delta != 1 else ""}\n')
    ip.set_r(macros={'panelvar': panel or '', 'timevar': time or ''})


@command('svmat')
def cmd_svmat(ip, cmd, rest, by):
    p = parse_command(rest)
    M = ip.get_matrix(p.body.split()[-1].strip())
    d = ip.data
    names_opt = p.opts.get('names') or 'col'
    r, c = M.a.shape
    if d.n < r:
        d.set_obs(r)
    for j in range(c):
        if names_opt == 'col':
            nm = M.colnames[j] if re.match(r'^[A-Za-z_]\w*$', M.colnames[j]) else f'c{j+1}'
        elif names_opt == 'eqcol':
            nm = M.colnames[j]
        else:
            nm = f'{names_opt}{j+1}'
        vals = np.full(d.n, np.nan)
        vals[:r] = M.a[:, j]
        d.add_var(nm, vals, 'float')


@command('isid')
def cmd_isid(ip, cmd, rest, by):
    d = ip.data
    vars_ = d.expand_varlist(rest.split(',')[0].split())
    t = list(zip(*[d.cols[v] for v in vars_]))
    if len(set(t)) != len(t):
        raise StataError('variables ' + ' '.join(vars_) + ' do not uniquely identify the observations', 459)


@command('xtdescribe', 'xtdes')
def cmd_xtdescribe(ip, cmd, rest, by):
    d = ip.data
    if not d.ts or not d.ts.get('panel'):
        raise StataError('panel variable not set', 459)
    pv, tv = d.cols[d.ts['panel']], d.cols[d.ts['time']]
    ug = np.unique(pv[~np.isnan(pv)])
    ut = np.unique(tv[~np.isnan(tv)])
    from collections import Counter
    Ti = Counter(pv[~np.isnan(pv)])
    t = np.array(list(Ti.values()))
    ip.txt(f'\n{d.ts["panel"]:>8}:  {g_fmt(ug.min())}, ..., {g_fmt(ug.max())}{"n =":>40}{len(ug):>12}\n')
    ip.txt(f'{d.ts["time"]:>8}:  {g_fmt(ut.min())}, ..., {g_fmt(ut.max())}{"T =":>40}{len(ut):>12}\n')
    ip.txt(f'{"Delta(" + d.ts["time"] + ") = 1 unit":>30}\n\n')
    ip.txt('Distribution of T_i:   min      5%     25%       50%       75%     95%     max\n')
    q = [np.min(t)] + [np.quantile(t, x) for x in (0.05, 0.25, 0.5, 0.75, 0.95)] + [np.max(t)]
    ip.res(' ' * 21 + ''.join(f'{g_fmt(v):>8}' for v in q) + '\n')


@command('xtsum')
def cmd_xtsum(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    pv = d.cols[d.ts['panel']]
    ip.txt('\nVariable         |      Mean   Std. dev.       Min        Max |    Observations\n')
    ip.txt('-----------------+--------------------------------------------+----------------\n')
    for v in d.expand_varlist(split_top(p.body)):
        x = d.cols[v]
        ok = ~np.isnan(x) & ~np.isnan(pv)
        xs, gs = x[ok], pv[ok]
        ug, inv = np.unique(gs, return_inverse=True)
        gm = np.bincount(inv, weights=xs) / np.bincount(inv)
        within = xs - gm[inv] + xs.mean()
        Tbar = len(xs) / len(ug)
        rows = [('overall', xs.mean(), xs.std(ddof=1), xs.min(), xs.max(), f'N = {comma_int(len(xs))}'),
                ('between', None, gm.std(ddof=1), gm.min(), gm.max(), f'n = {comma_int(len(ug))}'),
                ('within', None, within.std(ddof=1), within.min(), within.max(), f'T-bar = {g_fmt(Tbar)}')]
        for k, (lab, mu, sd, mn, mx, obs) in enumerate(rows):
            ip.txt(f'{abbrev(v, 8) if k == 0 else "":<8} {lab:<8}|')
            ip.res(f'{g_fmt(mu, 9) if mu is not None else "":>10}{g_fmt(sd, 9):>12}{g_fmt(mn, 9):>11}{g_fmt(mx, 9):>11}')
            ip.txt(f' |{obs:>16}\n')
        ip.txt('                 |                                            |\n')


@command('reshape')
def cmd_reshape(ip, cmd, rest, by):
    p = parse_command(rest)
    words = p.body.split()
    if not words or words[0] not in ('long', 'wide'):
        raise StataError('reshape long|wide stubs, i(varlist) j(varname)', 198)
    mode, stubs = words[0], words[1:]
    d = ip.data
    ivars = d.expand_varlist(p.opts.get('i').split()) if p.opts.has('i') else []
    if not ivars:
        raise StataError('option i() required', 198)
    jspec = (p.opts.get('j') or '').split()
    if not jspec:
        raise StataError('option j() required', 198)
    jname, jstr = jspec[0], (p.opts.has('string') or 'string' in jspec[1:])
    keys = list(zip(*[d.cols[v] for v in ivars]))
    nd = Data()
    oldn, oldk = d.n, len(d.vars)
    if mode == 'long':
        stubmap, jvals = {}, []
        for s in stubs:
            pat = re.compile('^' + re.escape(s).replace('@', '(.+)') + ('' if '@' in s else '(.+)') + '$')
            for v in d.vars:
                m = pat.match(v)
                if m and v not in ivars:
                    suf = m.group(1)
                    if not jstr:
                        try:
                            float(suf)
                        except ValueError:
                            continue
                    stubmap.setdefault(s.replace('@', ''), {})[suf] = v
                    if suf not in jvals:
                        jvals.append(suf)
        if not stubmap:
            raise StataError('variable %s not found' % (stubs[0] + '*'), 111)
        jvals = sorted(jvals) if jstr else sorted(jvals, key=float)
        used = {v for m in stubmap.values() for v in m.values()}
        others = [v for v in d.vars if v not in used and v not in ivars]
        rows = [(r, jv) for r in sorted(range(d.n), key=lambda r: tuple((0, x) if isinstance(x, str) else (1, x) for x in keys[r])) for jv in jvals]
        nd.n = len(rows)
        ridx = np.array([r for r, _ in rows], dtype=int)

        def carry(v):
            nd.add_var(v, d.cols[v][ridx], d.types[v])
            for a in ('varlab', 'vallab', 'formats'):
                if v in getattr(d, a):
                    getattr(nd, a)[v] = getattr(d, a)[v]
        for v in ivars:
            carry(v)
        if jstr:
            jv = np.array([j for _, j in rows], dtype=object)
            nd.add_var(jname, jv, 'str%d' % max(len(x) for x in jvals))
        else:
            jv = np.array([float(j) for _, j in rows])
            nd.add_var(jname, jv, 'int' if np.all(jv == np.trunc(jv)) and np.abs(jv).max() < 32740 else 'double')
        for s, m in stubmap.items():
            src = list(m.values())
            isstr = d.isstr(src[0])
            vals = []
            for r, j in rows:
                v = m.get(j)
                vals.append(d.cols[v][r] if v else ('' if isstr else np.nan))
            typ = d.types[src[0]]
            if not isstr:
                for v2 in src:
                    typ = promote_type(typ, d.cols[v2]) if d.types[v2] != typ else typ
            nd.add_var(s, np.array(vals, dtype=object if isstr else float), typ)
        for v in others:
            carry(v)
        nd.labels = dict(d.labels)
        nd.sortedby = ivars + [jname]
        ip.data = nd
        ip.txt('(j = %s)\n' % ' '.join(jvals))
        lines = [('                     ' + ' '.join(m.values()), s) for s, m in stubmap.items()]
        _reshape_report(ip, 'Wide', 'Long', oldn, nd.n, oldk, len(nd.vars), len(jvals), jname, lines)
    else:
        if jname not in d.vars:
            raise StataError('variable %s not found' % jname, 111)
        jcol = d.cols[jname]
        isj_str = d.isstr(jname)
        jvals = sorted(set(jcol.tolist()), key=lambda x: (0, x) if isinstance(x, str) else (1, x))
        jtxt = [str(x) if isj_str else num_to_macro(x) for x in jvals]
        _st = []
        for s in stubs:
            if ('*' in s or '?' in s or '~' in s) and '@' not in s:
                _st += [v for v in d.expand_varlist([s]) if v not in _st]
            else:
                _st.append(s)
        stubs = _st
        for s in stubs:
            d.resolve(s.replace('@', ''))
        others = [v for v in d.vars if v not in ivars and v != jname and v not in [s.replace('@', '') for s in stubs]]
        groups = {}
        for r, k in enumerate(keys):
            groups.setdefault(k, []).append(r)
        gk = sorted(groups, key=lambda t: tuple((0, x) if isinstance(x, str) else (1, x) for x in t))
        for v in others:
            for k in gk:
                vv = d.cols[v][groups[k]]
                if d.isstr(v):
                    bad = len(set(map(str, vv.tolist()))) > 1
                else:
                    fv = np.asarray(vv, dtype=float)
                    nn = np.isnan(fv)
                    bad = (nn.any() and not nn.all()) or (not nn.all() and
                                                          np.nanmax(fv) - np.nanmin(fv) > 1e-7 * max(1.0, np.nanmax(np.abs(fv))))
                if bad:
                    raise StataError('variable %s not constant within %s\n    Type reshape error for a list of the problem variables.' % (v, ' '.join(ivars)), 9)
        nd.n = len(gk)
        first = np.array([groups[k][0] for k in gk], dtype=int)

        def carry(v):
            nd.add_var(v, d.cols[v][first], d.types[v])
            for a in ('varlab', 'vallab', 'formats'):
                if v in getattr(d, a):
                    getattr(nd, a)[v] = getattr(d, a)[v]
        for v in ivars:
            carry(v)
        lines = []
        for s in stubs:
            base = s.replace('@', '')
            isstr = d.isstr(base)
            newnames = []
            for jv, jt in zip(jvals, jtxt):
                nm = s.replace('@', jt) if '@' in s else base + jt
                vals = []
                for k in gk:
                    hit = [r for r in groups[k] if jcol[r] == jv]
                    if len(hit) > 1:
                        raise StataError('values of variable %s not unique within %s' % (jname, ' '.join(ivars)), 9)
                    vals.append(d.cols[base][hit[0]] if hit else ('' if isstr else np.nan))
                nd.add_var(nm, np.array(vals, dtype=object if isstr else float), d.types[base])
                if base in d.vallab:
                    nd.vallab[nm] = d.vallab[base]
                nd.varlab[nm] = '%s %s' % (jt, d.varlab.get(base, base))
                newnames.append(nm)
            lines.append((base, ' '.join(newnames)))
        for v in others:
            carry(v)
        nd.labels = dict(d.labels)
        nd.sortedby = list(ivars)
        ip.data = nd
        ip.txt('(j = %s)\n' % ' '.join(jtxt))
        _reshape_report(ip, 'Long', 'Wide', oldn, nd.n, oldk, len(nd.vars), len(jvals), jname, lines, wide=True)


def _reshape_report(ip, a, b, n0, n1, k0, k1, nj, jname, lines, wide=False):
    bar = '-' * 77 + '\n'
    ip.txt('\nData%s%s   ->   %s\n' % (' ' * (35 - len(a)), a, b) + bar)
    ip.txt('Number of observations%s' % ''.rjust(0)); ip.res('%17s' % comma_int(n0)); ip.txt('   ->   '); ip.res('%-11s\n' % comma_int(n1))
    ip.txt('Number of variables   '); ip.res('%17s' % comma_int(k0)); ip.txt('   ->   '); ip.res('%-11s\n' % comma_int(k1))
    lab = 'j variable (%d values)' % nj
    if wide:
        ip.txt(lab.ljust(39 - len(jname))); ip.res(jname); ip.txt('   ->   (dropped)\n')
    else:
        ip.txt(lab.ljust(39) + '   ->   '); ip.res(jname + '\n')
    ip.txt('xij variables:\n')
    for l, r in lines:
        if wide:
            ip.res('%39s' % l); ip.txt('   ->   '); ip.res(r + '\n')
        else:
            ip.res('%39s' % l.strip()); ip.txt('   ->   '); ip.res(r + '\n')
    ip.txt(bar)


def do_input(ip, spec, rows):
    import shlex
    toks = spec.replace(',', ' ').split()
    specs, typ = [], 'float'
    for t in toks:
        if t in ('byte', 'int', 'long', 'float', 'double') or re.match(r'^str(\d+|L)$', t):
            typ = t
            continue
        if t in ('clear', 'automatic', 'auto'):
            continue
        specs.append((t, typ))
        typ = 'float'
    d = ip.data
    adding = bool(d.vars and d.n)
    if adding:
        for nm, _ in specs:
            if nm in d.cols:
                raise StataError(f'variable {nm} already defined', 110)
    vals = [[] for _ in specs]
    for r in rows:
        if not r.strip():
            continue
        try:
            parts = shlex.split(r, posix=True)
        except ValueError:
            parts = r.split()
        for k, (nm, t) in enumerate(specs):
            x = parts[k] if k < len(parts) else ''
            if t.startswith('str'):
                vals[k].append(x)
            else:
                try:
                    vals[k].append(np.nan if x in ('', '.') else (miss_val(x[1]) if re.match(r'^\.[a-z]$', x) else float(x)))
                except ValueError:
                    raise StataError("'%s' cannot be read as a number" % x, 198)
    if adding:
        n = d.n
        vals = [(v + ([''] if t.startswith('str') else [np.nan]) * n)[:n] for (_, t), v in zip(specs, vals)]
        nd = d
    else:
        nd = Data()
        nd.n = len(vals[0]) if vals else 0
    for (nm, t), v in zip(specs, vals):
        check_name(nm) if callable(check_name) else None
        if t.startswith('str'):
            w = max([len(s) for s in v] + [1])
            nd.add_var(nm, np.array(v, dtype=object), 'str%d' % w if t == 'strL' else t)
        else:
            nd.add_var(nm, store_cast(np.array(v, dtype=float), t), t)
    ip.data = nd
