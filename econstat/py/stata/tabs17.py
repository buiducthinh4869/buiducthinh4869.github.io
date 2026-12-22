"""Stata 17 tables (table, dtable, etable, collect) and descriptive community commands."""
import csv
import itertools
import math
import re
from html import escape

import numpy as np
from scipy import stats as sps

from . import expr as E
from . import grp
from .errors import StataError
from .fmt import g_fmt, comma_int, abbrev, num_to_macro, fmt_num
from .interp import command
from .officeout import write_docx, write_xlsx
from .statsmore import with_data, _x
from .syntax import parse_command, split_top, Options, quoted_strings

STN = {'frequency': 'Frequency', 'percent': 'Percent', 'mean': 'Mean', 'sd': 'Standard deviation', 'semean': 'Standard error of the mean', 'min': 'Minimum value', 'max': 'Maximum value',
       'median': 'Median', 'total': 'Total', 'sum': 'Total', 'count': 'Number of nonmissing values', 'p50': '50th percentile', 'p25': '25th percentile', 'p75': '75th percentile', 'iqr': 'Interquartile range', 'variance': 'Variance',
       'fvfrequency': 'Factor-variable frequency', 'fvpercent': 'Factor-variable percent', 'proportion': 'Proportion', 'cv': 'Coefficient of variation', 'range': 'Range', 'skewness': 'Skewness', 'kurtosis': 'Kurtosis'}


def stat_of(nm, x):
    from .cmds_data import _stata_pctile
    x = x[~np.isnan(x)]
    n = len(x)
    if nm in ('count', 'n'):
        return n
    if n == 0:
        return np.nan
    sd = x.std(ddof=1) if n > 1 else np.nan
    c2 = lambda: np.mean((x - x.mean()) ** 2)
    f = {'total': x.sum, 'sum': x.sum, 'mean': x.mean, 'sd': lambda: sd, 'semean': lambda: sd / math.sqrt(n), 'min': x.min, 'max': x.max, 'median': lambda: _stata_pctile(x, 50),
         'iqr': lambda: _stata_pctile(x, 75) - _stata_pctile(x, 25), 'variance': lambda: sd ** 2, 'cv': lambda: sd / x.mean(), 'range': lambda: x.max() - x.min(), 'first': lambda: x[0], 'last': lambda: x[-1],
         'skewness': lambda: np.mean((x - x.mean()) ** 3) / c2() ** 1.5, 'kurtosis': lambda: np.mean((x - x.mean()) ** 4) / c2() ** 2}.get(nm)
    if f:
        return float(f())
    q = re.match(r'^p([\d.]+)$', nm)
    if q:
        return _stata_pctile(x, float(q.group(1)))
    raise StataError(f'invalid statistic({nm})', 198)


def grid(ip, title, heads, rows, store=True):
    """Print a table and remember it for collect: rows = [(label, indent, [cells] or None)]."""
    w0 = max([len('  ' * i + l) for l, i, _ in rows] + [12]) + 1
    nc = max(len(cs) for _, _, cs in rows if cs)
    w = max([len(c) for _, _, cs in rows if cs for c in cs] + [len(h) for hs in heads if len(hs) == nc for h in hs] + [8]) + 2
    full = '-' * (w0 + 1 + w * nc) + '\n'
    ip.txt('\n' + (title + '\n' if title else '') + full)
    for h in heads:
        sp = nc // len(h)
        ip.txt(' ' * w0 + '|' + (''.join(f'{c:>{w}}' for c in h) if sp == 1 else ''.join(f'{c:^{w * sp}}' for c in h)) + '\n')
    ip.txt('-' * w0 + '+' + '-' * (w * nc) + '\n')
    for l, i, cs in rows:
        ip.txt(f'{"  " * i + l:<{w0}}|')
        if cs:
            ip.res(''.join(f'{c:>{w}}' for c in cs))
        ip.txt('\n')
    ip.txt(full)
    if store:
        ip._collect = {'title': title, 'heads': heads, 'rows': rows, 'nc': nc}


@command('table')
def cmd_table(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    body = p.body.strip()
    old = p.opts.get('contents', 1)                          # Stata 16 and earlier syntax
    if '(' in body:
        par = [q.split() for q in re.findall(r'\(([^)]*)\)', body)] + [[], [], []]
        rv, cv, tv = par[:3]
    else:
        t = split_top(body)
        rv, cv, tv = (t[:1], t[1:2], t[2:]) if old else (t, [], [])
    if tv:
        raise StataError('a third table dimension is not supported by table in EconStat; use if, or loop over levels', 198)
    if p.opts.get('command', 3):
        raise StataError('table, command() is not supported; use etable, esttab or statsby', 198)
    incol = 'result' in cv or 'var' in cv
    rv, cv = [[d.resolve(x) for x in l if x not in ('result', 'var', 'command', 'statcmd')] for l in (rv, cv)]
    m = ip.mark(p)
    miss = p.opts.has('missing', 1)
    if not miss:
        for v in rv + cv:
            m &= (d.cols[v] != '') if d.isstr(v) else ~np.isnan(d.cols[v])
    fm, sf = {}, {}
    for f in p.opts.all('nformat', 4) + ([p.opts.get('format', 1)] if p.opts.get('format', 1) else []):
        q = f.split()
        for s in q[1:] or ['*']:
            fm[s] = q[0]
    for f in p.opts.all('sformat', 4):
        q = quoted_strings(f)[0]
        for s in f.replace(f'"{q}"', '').split():
            sf[s] = q
    stats, t, i = [], (old or '').split(), 0
    while i < len(t):
        stats.append((t[i], None) if t[i] in ('freq', 'frequency') else (t[i], d.resolve(t[i + 1])))
        i += 1 if t[i] in ('freq', 'frequency') else 2
    for s in p.opts.all('statistic', 4):
        q = s.split(',')[0].split()
        vs = d.expand_varlist([z.replace('i.', '') for z in q[1:]]) if len(q) > 1 else [None]
        stats += [(q[0], v) for v in vs]
    aka = {'freq': 'frequency', 'fvfreq': 'fvfrequency', 'n': 'count', 'var': 'variance', 'med': 'median'}
    stats = [(aka.get(a, a), b) for a, b in stats] or [('frequency', None)]
    tot = not (p.opts.has('nototals', 7) or old)
    if old and (p.opts.has('row') or p.opts.has('col')):
        tot = True

    def fmtv(nm, v):
        if v != v:
            return ''
        f = fm.get(nm) or fm.get('*')
        if f:
            s = fmt_num(v, f).strip()
        elif nm in ('frequency', 'count', 'fvfrequency'):
            s = comma_int(int(v))
        elif nm in ('percent', 'fvpercent'):
            s = f'{v:.2f}'
        else:
            s = g_fmt(v, 9 if nm in ('min', 'max', 'median', 'total', 'sum') or nm[0] == 'p' else 7).strip()
        return sf[nm].replace('%s', s) if nm in sf else s

    def lev(v, mk):
        x = d.cols[v][mk]
        if d.isstr(v):
            return sorted(set(x))
        return list(np.unique(x[~np.isnan(x)])) + ([np.nan] if miss and np.isnan(x).any() else [])

    def eq(v, l):
        return (d.cols[v] == l) if d.isstr(v) or l == l else np.isnan(d.cols[v])

    def lb(v, l):
        return l if d.isstr(v) else ((d.value_text(v, l) or num_to_macro(l)) if l == l else '.')
    cc = []
    for z in itertools.product(*[lev(v, m) for v in cv]) if cv else []:
        s = m.copy()
        for v, l in zip(cv, z):
            s &= eq(v, l)
        cc.append((' '.join(lb(v, l) for v, l in zip(cv, z)), s))
    if not cv or tot:
        cc.append(('Total' if cv else '', m))
    N = m.sum()

    def cell(nm, v, s):
        if not s.any():
            return ''
        if nm == 'frequency':
            return fmtv(nm, s.sum())
        if nm in ('percent', 'proportion'):
            return fmtv(nm, s.sum() / N * (100 if nm == 'percent' else 1))
        return fmtv(nm, stat_of(nm, d.cols[v][s]))
    vl = lambda v: d.varlab.get(v) or v
    onestat, onevar = len({a for a, _ in stats}) == 1, len({b for _, b in stats if b}) == 1

    def slab(nm, v):
        s = STN.get(nm, nm)
        return s if v is None or (onevar and not onestat) else (vl(v) if onestat and not onevar else f'{vl(v)}: {s}')
    rows = []
    fvs = any(a.startswith('fv') for a, _ in stats)
    single = len(stats) == 1 and not fvs

    def emit(lab, ind, rs):
        if (incol or single) and not fvs:
            rows.append((lab, ind, [cell(a, v, rs & s) for _, s in cc for a, v in stats]))
            return
        if lab:
            rows.append((lab, ind, None))
            ind += 1
        for nm, v in stats:
            if not nm.startswith('fv'):
                rows.append((slab(nm, v), ind, [cell(nm, v, rs & s) for _, s in cc]))
                continue
            rows.append((slab(nm, v), ind, None))
            base = [rs & s & ~np.isnan(d.cols[v]) for _, s in cc]
            for l in lev(v, m):
                rows.append((lb(v, l), ind + 1, [fmtv(nm, np.sum(b & eq(v, l)) * (1 if nm == 'fvfrequency' else 100 / max(b.sum(), 1))) for b in base]))

    def rec(vs, ind, s):
        v = vs[0]
        rows.append((vl(v), ind, None))
        for l in lev(v, s):
            if len(vs) > 1:
                rows.append((lb(v, l), ind + 1, None))
                rec(vs[1:], ind + 2, s & eq(v, l))
            else:
                emit(lb(v, l), ind + 1, s & eq(v, l))
        if tot:
            emit('Total', ind + 1, s)
    if rv:
        rec(rv, 0, m)
    else:
        emit(slab(*stats[0]) if single else '', 0, m)
    heads = []
    if cv:
        heads = [[' × '.join(vl(v) for v in cv)], [c for c, _ in cc]]
    if incol and not single:
        heads.append([slab(a, b)[:20] for _ in cc for a, b in stats])
    elif not cv and single and rv:
        heads.append([slab(*stats[0])[:30]])
    grid(ip, '', heads, rows)


@command('dtable')
def cmd_dtable(ip, cmd, rest, by):
    p = parse_command(rest)
    d, o, m = ip.data, p.opts, ip.mark(p)
    byo = o.get('by') or ''
    groups, tests = [('', m)], 'tests' in byo
    if byo:
        bv = d.resolve(byo.split(',')[0].strip())
        m &= ~np.isnan(d.cols[bv])
        groups = [(d.value_text(bv, l) or num_to_macro(l), m & (d.cols[bv] == l)) for l in np.unique(d.cols[bv][m])]
    gl = list(groups)
    if byo and 'nototal' not in byo:
        groups.append(('Total', m))
    cst = {}
    for q in o.all('continuous', 4):
        a, _, b = q.partition(',')
        st = Options(b).get('statistics', 4)
        for v in d.expand_varlist(a.split()) if st and a.strip() else (['*'] if st else []):
            cst[v] = st.split()
    nf = (o.get('nformat', 4) or '').split()
    f = (lambda v: fmt_num(v, nf[0]).strip()) if nf else (lambda v: f'{v:,.3f}')
    heads = ([[d.varlab.get(bv) or bv]] if byo else []) + [[g or 'Summary' for g, _ in groups] + (['Test'] if tests else [])]
    N = m.sum()
    end = [''] if tests else []
    rows = [('N', 0, [f'{comma_int(int(s.sum()))} ({100 * s.sum() / N:.1f}%)' if byo else comma_int(int(s.sum())) for _, s in groups] + end)]
    facs = d.expand_varlist((o.get('factor') or '').split(',')[0].split()) if o.get('factor') else []
    seq = []
    for t in split_top(p.body):
        seq += [(v, t.startswith('i.') or v in facs) for v in d.expand_varlist([re.sub(r'^i\.', '', t)])]
    seq += [(v, True) for v in facs if v not in [q[0] for q in seq]]
    for v, fac in seq:
        x = d.cols[v]
        lab = d.varlab.get(v) or v
        if not fac:
            r = []
            for _, s in groups:
                z = [stat_of(q, x[s]) for q in cst.get(v) or cst.get('*') or ['mean', 'sd']]
                r.append(' '.join(f(q) if i == 0 else f'({f(q)})' for i, q in enumerate(z)))
            rows.append((lab, 0, r + ([f'{sps.f_oneway(*[x[s & ~np.isnan(x)] for _, s in gl]).pvalue:.3f}'] if tests else [])))
            continue
        lv = np.unique(x[m & ~np.isnan(x)])
        if tests:
            T = np.array([[np.sum(s & (x == l)) for _, s in gl] for l in lv])
            rows.append((lab, 0, [''] * len(groups) + [f'{sps.chi2_contingency(T, correction=False)[1]:.3f}']))
        else:
            rows.append((lab, 0, None))
        for l in lv:
            r = [(np.sum(s & (x == l)), max(np.sum(s & ~np.isnan(x)), 1)) for _, s in groups]
            rows.append((d.value_text(v, l) or num_to_macro(l), 1, [f'{comma_int(int(a))} ({100 * a / b:.1f}%)' for a, b in r] + end))
    grid(ip, (o.get('title') or '').strip('"'), heads, rows)
    if o.get('export'):
        collect_export(ip, o.get('export'))


def collect_export(ip, spec):
    C = getattr(ip, '_collect', None)
    if not C:
        raise StataError('no collection to export; run table, dtable or etable first', 111)
    q = quoted_strings(spec)
    fn = q[0] if q else spec.split(',')[0].strip()
    save_table(ip, fn, C['title'], [[''] + [x for c in h for x in [c] + [''] * (C['nc'] // len(h) - 1)] for h in C['heads']], [['  ' * i + l] + (list(cs) if cs else [''] * C['nc']) for l, i, cs in C['rows']])
    ip.txt(f'(collection exported to file {fn})\n')


def save_table(ip, fn, title, heads, body):
    path = ip.path(fn)
    ext = fn.rsplit('.', 1)[-1].lower()
    if ext in ('html', 'htm'):
        t = '<!doctype html><meta charset="utf-8"><style>table{border-collapse:collapse;font:14px serif;border-top:1px solid;border-bottom:1px solid}td,th{padding:3px 10px;text-align:right}td:first-child{text-align:left;white-space:pre}thead tr:last-child th{border-bottom:1px solid}</style>'
        tr = lambda r, k: '<tr>' + ''.join(f'<{k}>{escape(c)}</{k}>' for c in r) + '</tr>'
        t += (f'<p>{escape(title)}</p>' if title else '') + '<table><thead>' + ''.join(tr(h, 'th') for h in heads) + '</thead>' + ''.join(tr(r, 'td') for r in body) + '</table>'
    elif ext == 'tex':
        q = lambda s: re.sub(r'([%&_#$])', r'\\\1', s)
        ln = lambda r: '\\quad ' * ((len(r[0]) - len(r[0].lstrip())) // 2) + ' & '.join(q(c.lstrip()) for c in r) + ' \\\\\n'
        t = '\\begin{tabular}{l' + 'r' * (len(body[0]) - 1) + '}\n\\hline\n' + ''.join(map(ln, heads)) + '\\hline\n' + ''.join(map(ln, body)) + '\\hline\n\\end{tabular}\n'
    elif ext == 'md':
        ln = lambda r: '| ' + ' | '.join(r) + ' |\n'
        t = ln(heads[-1] if heads else [''] * len(body[0])) + '|' + '---|' * len(body[0]) + '\n' + ''.join(map(ln, body))
    elif ext in ('csv', 'txt'):
        with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
            csv.writer(fh).writerows(heads + body)
        return
    elif ext in ('xlsx', 'xls'):
        num = lambda c: float(c.replace(',', '')) if re.fullmatch(r'-?[\d,]*\.?\d+', c) else c
        write_xlsx(path, {'Sheet1': ([[title]] if title else []) + heads + [[r[0]] + [num(c) for c in r[1:]] for r in body]})
        return
    elif ext == 'docx':
        write_docx(path, ([('p', title)] if title else []) + [('table', heads + body, len(heads))])
        return
    else:
        raise StataError(f'export to .{ext} not supported (use .docx .xlsx .html .tex .csv .md)', 198)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(t)


@command('collect')
def cmd_collect(ip, cmd, rest, by):
    s = rest.strip()
    sub = re.match(r'^\w*', s).group(0)
    C = getattr(ip, '_collect', None)
    if sub == 'export':
        return collect_export(ip, s[6:].strip())
    if sub == 'preview':
        if C:
            grid(ip, C['title'], C['heads'], C['rows'], store=False)
        return
    if sub == 'title' and C:
        C['title'] = quoted_strings(s)[0]
        return
    if sub == 'clear':
        ip._collect = None
        return
    if ':' in s and sub in ('', '_r_b', 'get') or s.startswith(':'):
        return ip.dispatch(s.split(':', 1)[1].strip())
    raise StataError(f'collect {sub} is not supported in EconStat; use table/dtable/etable options, then collect title, preview, export or clear', 198)


@command('etable')
def cmd_etable(ip, cmd, rest, by):
    from .tables import _models
    o = parse_command(rest if ',' in rest or not rest.strip() else ',' + rest).opts
    names = (o.get('estimates', 3) or '.').split()
    es = []
    for m in _models(ip, [] if names == ['.'] else names):
        m = m[-1] if isinstance(m, tuple) else m
        es.append(m['est'] if isinstance(m, dict) and 'est' in m else (m.est if hasattr(m, 'est') else m))
    first = lambda k, a: [q.split(',')[0].strip() for q in o.all(k, a)]
    cst, mst = first('cstat', 2) or ['_r_b', '_r_se'], first('mstat', 2) or ['N']
    star = o.has('showstars', 5) or bool(o.get('stars', 4))
    cut = [(float(a), b) for a, b in re.findall(r'([\d.]+)\s+"([^"]*)"', o.get('stars', 4) or '')] or [(.05, '*'), (.01, '**')]
    keep, drop = split_top(o.get('keep') or ''), split_top(o.get('drop') or '')
    vs = []
    for e in es:
        for nm, v in zip(e['names'], np.diag(e['V'])):
            if v > 0 and nm not in vs and (not keep or nm in keep) and nm not in drop:
                vs.append(nm)
    vs = [v for v in vs if v != '_cons'] + [v for v in vs if v == '_cons']
    f3 = lambda v: f'{v:.3f}'
    rows = []
    for v in vs:
        cs = [[] for _ in cst]
        for e in es:
            j = e['names'].index(v) if v in e['names'] else None
            if j is None or e['V'][j, j] <= 0:
                [r.append('') for r in cs]
                continue
            b, s, df = e['b'][j], math.sqrt(e['V'][j, j]), e.get('df_r')
            D = sps.t(df) if df else sps.norm
            pv, tq = 2 * D.sf(abs(b / s)), D.ppf(.5 + ip.level / 200)
            sx = min([z for z in cut if pv < z[0]], default=(0, ''))[1] if star else ''
            V = {'_r_b': f3(b) + sx, '_r_se': f'({f3(s)})', '_r_z': f'{b / s:.2f}', '_r_t': f'{b / s:.2f}', '_r_p': f3(pv), '_r_ci': f'[{f3(b - tq * s)} {f3(b + tq * s)}]'}
            for q, r in zip(cst, cs):
                r.append(V.get(q, ''))
        rows += [(('Intercept' if v == '_cons' else v) if i == 0 else '', 0, r) for i, r in enumerate(cs)]
    ln = {'N': 'Number of observations', 'r2': 'R-squared', 'r2_a': 'Adjusted R-squared', 'll': 'Log likelihood', 'aic': 'AIC', 'bic': 'BIC', 'F': 'F statistic', 'rmse': 'Root MSE'}
    for q in mst:
        r = []
        for e in es:
            z = e['scalars'].get(q)
            if q in ('aic', 'bic') and z is None and e['scalars'].get('ll') is not None:
                z = -2 * e['scalars']['ll'] + int(np.sum(np.diag(e['V']) > 0)) * (2 if q == 'aic' else math.log(e['scalars']['N']))
            r.append('' if z is None else (comma_int(int(z)) if q == 'N' else f'{z:.2f}'))
        rows.append((ln.get(q, q), 0, r))
    co = o.get('column', 3) or ''
    hd = [str(i + 1) if 'index' in co else (names[i] if 'est' in co else e['macros'].get('depvar') or str(i + 1)) for i, e in enumerate(es)]
    grid(ip, (o.get('title') or '').strip('"'), [hd], rows)
    if star:
        ip.txt(', '.join(f'{b} p<{num_to_macro(a)}' for a, b in cut) + '\n')
    if o.get('export'):
        collect_export(ip, o.get('export'))


# ================================================================ descriptive community commands
@command('xttab', 'xttrans')
def cmd_xttab(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    if not d.ts or not d.ts.get('panel'):
        raise StataError('panel variable not set; use xtset', 459)
    v = d.resolve(p.body.strip())
    m = ip.mark(p) & ~np.isnan(d.cols[v])
    u, x = grp.codes([d.cols[d.ts['panel']][m]]), d.cols[v][m]
    if cmd == 'xttrans':
        t = d.cols[d.ts['time']][m]
        o = np.lexsort((t, u))
        a = (u[o][1:] == u[o][:-1]) & (t[o][1:] - t[o][:-1] == (d.ts.get('delta') or 1))
        nx = f'{v}_next'[:32]
        return with_data(ip, {v: x[o][:-1][a], nx: x[o][1:][a]}, lambda: ip.dispatch(f'tabulate {v} {nx}, row nofreq'))
    n = int(u.max()) + 1
    ni = np.bincount(u)
    ln = '-' * 10 + '+' + '-' * 53 + '\n'
    ip.txt(f'\n{"":>18}Overall             Between            Within\n{abbrev(v, 9):>9} |    Freq.  Percent      Freq.  Percent        Percent\n' + ln)
    tb, sw, R = 0, 0.0, []
    for l in np.unique(x):
        c = np.bincount(u, weights=x == l, minlength=n)
        b, wi, k = int((c > 0).sum()), 100 * np.mean((c / ni)[c > 0]), int((x == l).sum())
        tb += b
        sw += b * wi
        R.append((l, k, b, wi))
        ip.txt(f'{(d.value_text(v, l) or num_to_macro(l))[:9]:>9} |')
        ip.res(f'{k:>9}{100 * k / len(x):>9.2f}{b:>11}{100 * b / n:>9.2f}{wi:>15.2f}\n')
    ip.txt(ln + f'{"Total":>9} |{len(x):>9}{100:>9.2f}{tb:>11}{100 * tb / n:>9.2f}{sw / tb:>15.2f}\n{"":>33}(n = {n})\n')
    ip.set_r(scalars={'n': n}, matrices={'results': E.Matrix(np.array(R, float))})


@command('distinct', 'unique', 'fre', 'mdesc', 'inspect')
def cmd_distinct(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    vs = d.expand_varlist(split_top(p.body)) if p.body.strip() else list(d.cols)
    m = ip.mark(p)

    def nonmiss(v):
        x = d.cols[v][m]
        return x, (x[x != ''] if d.isstr(v) else x[~np.isnan(x)])
    if cmd == 'distinct':
        w = max([len(v) for v in vs] + [9]) + 1
        ip.txt(f'\n{"":>{w}} |        Observations\n{"":>{w}} |      total   distinct\n' + '-' * (w + 1) + '+' + '-' * 22 + '\n')
        if p.opts.has('joint', 1):
            c = grp.codes([d.cols[v][m] for v in vs])
            T = [('(jointly)', len(c), len(np.unique(c)))]
        else:
            T = []
            for v in vs:
                x, ok = nonmiss(v)
                x = x if p.opts.has('missing', 1) else ok
                T.append((v, len(x), len(set(x.tolist())) if d.isstr(v) else len(np.unique(x))))
        for v, n, k in T:
            ip.txt(f'{v:>{w}} |')
            ip.res(f'{n:>11}{k:>11}\n')
        ip.set_r(scalars={'N': n, 'ndistinct': k})
    elif cmd == 'unique':
        c = grp.codes([d.cols[v][m] for v in vs])
        k = len(np.unique(c))
        ip.txt(f'Number of unique values of {" ".join(vs)} is  {k}\nNumber of records is  {len(c)}\n')
        ip.set_r(scalars={'N': len(c), 'unique': k, 'sum': k})
    elif cmd == 'mdesc':
        ln = '----------------+-----------------------------------------------\n'
        ip.txt('\n    Variable    |     Missing          Total     Percent Missing\n' + ln)
        k = n = 0
        for v in vs:
            x, ok = nonmiss(v)
            k, n = len(x) - len(ok), len(x)
            if p.opts.has('any') and not k:
                continue
            ip.txt(f'{abbrev(v, 14):>15} |')
            ip.res(f'{k:>12,}{n:>15,}{100 * k / max(n, 1):>16.2f}\n')
        ip.txt(ln)
        ip.set_r(scalars={'miss': k, 'total': n, 'percent': 100 * k / max(n, 1)})
    elif cmd == 'fre':
        for v in vs:
            x, ok = nonmiss(v)
            st = d.isstr(v)
            lv = sorted(set(ok)) if st else list(np.unique(ok))
            tx = lambda l: str(l) if st else f'{num_to_macro(l)} {d.value_text(v, l) or ""}'.rstrip()
            w = max([len(tx(l)) for l in lv] + [12]) + 2
            ip.txt(f'\n{v}' + (f' -- {d.varlab[v]}' if d.varlab.get(v) else '') + '\n' + '-' * (w + 53) + f'\n{"":<{w + 8}}|      Freq.    Percent      Valid       Cum.\n' + '-' * (w + 8) + '+' + '-' * 44 + '\n')
            cut = len(lv) > 20 and not p.opts.has('all')
            cum = 0
            for i, l in enumerate(lv):
                k = int((ok == l).sum())
                cum += k
                if cut and 10 <= i < len(lv) - 10:
                    if i == 10:
                        ip.txt(f'{"        :":<{w + 8}}|{":":>11}{":":>11}{":":>11}{":":>11}\n')
                    continue
                ip.txt(f'{"Valid   " if i == 0 else " " * 8}{tx(l):<{w}}|')
                ip.res(f'{k:>11}{100 * k / len(x):>11.2f}{100 * k / len(ok):>11.2f}{100 * cum / len(ok):>11.2f}\n')
            ip.txt(f'{"":8}{"Total":<{w}}|{len(ok):>11}{100 * len(ok) / len(x):>11.2f}{100:>11.2f}\n')
            if len(ok) < len(x):
                ip.txt(f'Missing {"" if st else ".":<{w}}|{len(x) - len(ok):>11}{100 - 100 * len(ok) / len(x):>11.2f}\n{"Total":<{w + 8}}|{len(x):>11}{100:>11.2f}\n')
            ip.txt('-' * (w + 53) + '\n')
    else:
        for v in vs:
            if d.isstr(v):
                continue
            x, ok = nonmiss(v)
            I = ok == np.floor(ok)
            ip.txt(f'\n{v}:  {d.varlab.get(v, "")}\n{"Number of observations":>65}\n{"":>40}{"Total":>10}{"Integers":>12}{"Nonintegers":>13}\n')
            r = {}
            for l, s in (('Negative', ok < 0), ('Zero', ok == 0), ('Positive', ok > 0), ('Total', ok == ok)):
                r[l] = int(s.sum())
                ip.txt(f'{l:>40}{r[l]:>10}{int((s & I).sum()):>12}{int((s & ~I).sum()):>13}\n')
            k = len(np.unique(ok))
            ip.txt(f'{"Missing":>40}{len(x) - len(ok):>10}\n  ({k if k <= 99 else "More than 99"} unique values)\n')
            ip.set_r(scalars={'N': len(ok), 'N_neg': r['Negative'], 'N_0': r['Zero'], 'N_pos': r['Positive'], 'N_unique': k})


@command('stem')
def cmd_stem(ip, cmd, rest, by):
    p = parse_command(rest)
    v = ip.data.resolve(p.body.strip())
    x = np.sort(_x(ip, p, v))
    rd = float(p.opts.get('round', 1) or 1)
    if not p.opts.get('round', 1):
        while (x[-1] - x[0]) / rd > 600:
            rd *= 10
    z = np.round(x / rd).astype(int)
    dg = int(float(p.opts.get('digits', 1) or 1))
    B = 10 ** dg
    lab = ip.data.varlab.get(v)
    ip.txt(f'\nStem-and-leaf plot for {v}' + (f' ({lab})' if lab else '') + '\n\n' + (f'{v} rounded to nearest multiple of {g_fmt(rd).strip()}\nplot in units of {g_fmt(rd).strip()}\n\n' if rd != 1 else ''))
    st = np.floor_divide(z, B)
    sp = st[-1] - st[0]
    ln = int(float(p.opts.get('lines', 1) or (1 if sp > 12 else (2 if sp > 4 else 5))))
    w = max(len(str(st[0])), len(str(st[-1])))
    for s in range(st[0], st[-1] + 1):
        lf = (z - s * B)[st == s]
        for q in range(ln):
            mk = '*' * dg if ln == 1 else ('*.' if ln == 2 else '*tfs.')[q]
            ip.txt(f'  {s:>{w}}{mk} | ')
            ip.res(('' if dg == 1 else ',').join(f'{t:0{dg}d}' for t in lf if q * B // ln <= t < (q + 1) * B // ln) + '\n')


@command('loneway')
def cmd_loneway(ip, cmd, rest, by):
    p = parse_command(rest)
    d = ip.data
    y, g = [d.resolve(v) for v in split_top(p.body)[:2]]
    m = ip.mark(p) & ~np.isnan(d.cols[y]) & ((d.cols[g] != '') if d.isstr(g) else ~np.isnan(d.cols[g]))
    x, c = d.cols[y][m], grp.codes([d.cols[g][m]])
    n, G = len(x), int(c.max()) + 1
    ni = np.bincount(c)
    mu = np.bincount(c, weights=x) / ni
    sb, sw = np.sum(ni * (mu - x.mean()) ** 2), np.sum((x - mu[c]) ** 2)
    mb, mw = sb / (G - 1), sw / (n - G)
    F = mb / mw
    g0 = (n - np.sum(ni ** 2) / n) / (G - 1)
    r = (F - 1) / (F - 1 + g0)
    k1 = np.sum(ni ** 2) - 2 * np.sum(ni ** 3) / n + np.sum(ni ** 2) ** 2 / n ** 2
    se = math.sqrt(2 * (1 - r) ** 2 / g0 ** 2 * ((1 + r * (g0 - 1)) ** 2 / (n - G) + ((G - 1) * (1 - r) * (1 + r * (2 * g0 - 1)) + r ** 2 * k1) / (G - 1) ** 2))
    z = sps.norm.ppf(.5 + ip.level / 200)
    sdb = math.sqrt(max(mb - mw, 0) / g0)
    ln = '-' * 73 + '\n'
    ip.txt(f'\n{"One-way analysis of variance for " + y:^70}\n\n{"Number of obs =":>60} {n:>10,}\n{"R-squared =":>60} {sb / (sb + sw):>10.4f}\n\n    Source                SS         df      MS            F     Prob > F\n' + ln
           + f'Between {abbrev(g):<13}{g_fmt(sb, 8):>11}{G - 1:>8}{g_fmt(mb, 8):>12}{F:>10.2f}{sps.f.sf(F, G - 1, n - G):>10.4f}\nWithin  {abbrev(g):<13}{g_fmt(sw, 8):>11}{n - G:>8}{g_fmt(mw, 8):>12}\n' + ln
           + f'Total{"":>16}{g_fmt(sb + sw, 8):>11}{n - 1:>8}{g_fmt((sb + sw) / (n - 1), 8):>12}\n\n         Intraclass       Asy.\n         correlation      S.E.       [{ip.level:g}% conf. interval]\n         ' + '-' * 48
           + f'\n{r:>20.5f}{se:>10.5f}{max(0, r - z * se):>13.5f}{r + z * se:>10.5f}\n\n         Estimated SD of {g} effect  {sdb:>14.7g}\n         Estimated SD within {g}     {math.sqrt(mw):>14.7g}\n')
    ip.set_r(scalars={'rho': r, 'N': n, 'se': se, 'sd_w': math.sqrt(mw), 'sd_b': sdb})
