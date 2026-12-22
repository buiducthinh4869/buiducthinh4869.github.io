"""Do-file language: loops control, macro lists, parsing commands, return/ereturn, matrix extras, data frames, python blocks."""
import math
import os
import re

import numpy as np

from . import expr as E
from .data import Data
from .errors import StataError, BreakLoop, ContinueLoop
from .fmt import num_to_macro, comma_int, g_fmt, fmt_num
from .interp import command, alias, prefix, Results, COMMANDS, ALIASES
from .syntax import parse_command, split_top, unquote, parse_numlist, find_top, find_cq_end

alias('continue', 'contin')
alias('tokenize', 'token')
alias('gettoken', 'gettok')


# ================================================================ loops
@command('continue')
def cmd_continue(ip, cmd, rest, by):
    if ip.loop_depth <= 0:
        raise StataError('continue not allowed outside of a loop', 198)
    raise BreakLoop() if 'break' in rest else ContinueLoop()


# ================================================================ parsing
@command('tokenize')
def cmd_tokenize(ip, cmd, rest, by):
    s = rest.strip()
    pchars = None
    if s.startswith('`"'):
        k = find_cq_end(s, 0)
        body, opt = s[2:k - 2], s[k:]
    elif s.startswith('"'):
        k = s.find('"', 1)
        body, opt = s[1:k], s[k + 1:]
    else:
        k = find_top(s, ',')
        body, opt = (s, '') if k < 0 else (s[:k], s[k:])
    m = re.search(r'p(?:arse)?\((.*)\)\s*$', opt)
    if m:
        pchars = unquote(m.group(1))
    toks = _tokens(body, pchars)
    for k in [k for k in ip.locals if k.isdigit() and k != '0']:
        del ip.locals[k]
    for i, t in enumerate(toks, 1):
        ip.locals[str(i)] = t
    ip.locals[str(len(toks) + 1)] = ''


def _tokens(s, pchars=None):
    if pchars is None:
        return [unquote(t) for t in split_top_ws(s)]
    out, cur, i = [], '', 0
    while i < len(s):
        c = s[i]
        if c == '"':
            j = s.find('"', i + 1)
            j = len(s) if j < 0 else j
            cur += s[i + 1:j]
            i = j + 1
            continue
        if c in pchars:
            if cur:
                out.append(cur)
            cur = ''
            if c != ' ':
                out.append(c)
        else:
            cur += c
        i += 1
    if cur:
        out.append(cur)
    return out


def split_top_ws(s):
    """Split on blanks, keeping quoted strings whole (parentheses do not bind here)."""
    out, i, n = [], 0, len(s)
    while i < n:
        if s[i].isspace():
            i += 1
            continue
        if s.startswith('`"', i):
            j = find_cq_end(s, i)
        elif s[i] == '"':
            j = s.find('"', i + 1)
            j = n if j < 0 else j + 1
        else:
            j = i
            while j < n and not s[j].isspace():
                j += 1
        out.append(s[i:j])
        i = j
    return out


@command('gettoken')
def cmd_gettoken(ip, cmd, rest, by):
    k = rest.find(':')
    left, right = rest[:k].split(), rest[k + 1:]
    kk = right.find(',')
    src_nm, opt = (right.strip(), '') if kk < 0 else (right[:kk].strip(), right[kk + 1:])

    def store(nm, v):
        if nm.startswith('(global)'):
            ip.globals[nm[8:]] = v
        else:
            ip.locals[nm.replace('(local)', '')] = v
    nm = src_nm.split()[-1]
    s = ip.globals.get(nm, '') if src_nm.startswith('(global)') else ip.locals.get(nm.replace('(local)', ''), '')
    pm = re.search(r'p(?:arse)?\(((?:"[^"]*"|`"[^"]*"\'|[^)])*)\)', opt)
    pch = unquote(pm.group(1)) if pm else ' '
    if pch == '':
        pch = ' '
    mm = re.search(r'match\((\w+)\)', opt)
    t = s
    i = 0
    if ' ' in pch or not pm:
        while i < len(t) and t[i].isspace():
            i += 1
    j = i
    tok = ''
    if mm:
        ip.locals[mm.group(1)] = ''
    if i < len(t):
        if mm and t[i] == '(':
            depth = 0
            for j in range(i, len(t)):
                depth += t[j] == '('
                depth -= t[j] == ')'
                if depth == 0:
                    break
            tok, j = t[i + 1:j], j + 1
            ip.locals[mm.group(1)] = '('
        elif t.startswith('`"', i):
            j = find_cq_end(t, i)
            tok = t[i:j] if 'quotes' in opt else t[i + 2:j - 2]
        elif t[i] == '"':
            j = t.find('"', i + 1)
            j = len(t) if j < 0 else j + 1
            tok = t[i:j] if 'quotes' in opt else t[i + 1:j].rstrip('"')
        elif t[i] in pch and not t[i].isspace():
            j, tok = i + 1, t[i]
        else:
            while j < len(t) and t[j] not in pch:
                j += 1
            tok = t[i:j]
    store(left[0], tok)
    if len(left) > 1:
        store(left[1], t[j:])


@command('marksample')
def cmd_marksample(ip, cmd, rest, by):
    toks = rest.split(',')
    nm = toks[0].split()[0]
    opt = toks[1] if len(toks) > 1 else ''
    d = ip.data
    L = ip.locals
    m = np.ones(d.n, dtype=bool)
    p = parse_command(f'x {L.get("if", "")} {L.get("in", "")}')
    m &= ip.mark(p, d)
    if L.get('exp', '').strip().startswith('='):
        w = np.asarray(E.eval_expr(L['exp'].strip()[1:], E.Ctx(ip, d)), float) * np.ones(d.n)
        m &= ~np.isnan(w) & (w != 0)
    if ip.bymark:
        m &= d.cols[ip.bymark] == 1
    if 'novarlist' not in opt:
        m = _markout(ip, m, L.get('varlist', '').split(), 'strok' in opt)
    tv = ip.tempname('__')
    d.add_var(tv, m.astype(float), 'byte')
    L[nm] = tv


def _markout(ip, m, names, strok):
    d = ip.data
    from .design import build_design
    for v in names:
        if re.search(r'[#.]', v):
            _, mm = build_design(ip, d, [v], m.copy())
            m = m & mm
            continue
        for x in d.expand_varlist([v]):
            if d.isstr(x):
                m = m & (d.cols[x] != '') if strok else np.zeros(d.n, dtype=bool)
            else:
                m = m & ~np.isnan(d.cols[x])
    return m


@command('markout')
def cmd_markout(ip, cmd, rest, by):
    p = parse_command(rest)
    toks = p.body.split()
    d = ip.data
    v = d.resolve(toks[0])
    m = _markout(ip, d.cols[v] == 1, toks[1:], p.opts.has('strok'))
    d.cols[v] = m.astype(float)


@command('mark')
def cmd_mark(ip, cmd, rest, by):
    p = parse_command(rest)
    ip.data.add_var(p.body.split()[0], ip.mark(p).astype(float), 'byte')


@command('numlist')
def cmd_numlist(ip, cmd, rest, by):
    p = parse_command(rest)
    v = parse_numlist(' '.join(unquote(p.body).split()))
    if p.opts.has('integer') and any(x != int(x) for x in v):
        raise StataError('invalid numlist has noninteger elements', 126)
    if p.opts.has('sort'):
        v = sorted(v)
    rg = p.opts.get('range')
    if rg:
        mm = re.match(r'(>=|>)?\s*([-\d.]+)?\s*(<=|<)?\s*([-\d.]+)?', rg)
        lo, hi = mm.group(2), mm.group(4)
        for x in v:
            if (lo and (x < float(lo) or (mm.group(1) == '>' and x == float(lo)))) or (hi and (x > float(hi) or (mm.group(3) == '<' and x == float(hi)))):
                raise StataError('invalid numlist has elements outside of allowed range', 125)
    ip.set_r(macros={'numlist': ' '.join(num_to_macro(x) for x in v)})


@command('unab', 'fvunab', 'tsunab')
def cmd_unab(ip, cmd, rest, by):
    nm, s = rest.split(':', 1)
    s = s.split(',')[0]
    out = []
    for t in s.split():
        if re.search(r'[#.]', t):
            out.append(t)
        else:
            out += ip.data.expand_varlist([t])
    ip.locals[nm.strip()] = ' '.join(out)


@command('fvexpand')
def cmd_fvexpand(ip, cmd, rest, by):
    from .design import build_design
    p = parse_command(rest)
    cols, _ = build_design(ip, ip.data, split_top(p.body), ip.mark(p))
    names = [c.name for c in cols]
    ip.set_r(macros={'varlist': ' '.join(names), 'fvops': 'true' if any('.' in n for n in names) else '', 'tsops': ''})


@command('fvrevar', 'tsrevar')
def cmd_fvrevar(ip, cmd, rest, by):
    from .design import build_design
    p = parse_command(rest)
    if p.opts.has('list'):
        vs = []
        for t in split_top(p.body):
            for part in t.replace('##', '#').split('#'):
                v = ip.data.resolve(part.split('.')[-1])
                if v not in vs:
                    vs.append(v)
        ip.set_r(macros={'varlist': ' '.join(vs)})
        return
    cols, _ = build_design(ip, ip.data, split_top(p.body), ip.mark(p))
    out = []
    for c in cols:
        if '.' not in c.name and '#' not in c.name:
            out.append(c.name)
            continue
        nm = ip.tempname('__')
        ip.data.add_var(nm, np.zeros(ip.data.n) if c.base else c.values, 'double', label=c.name)
        out.append(nm)
    ip.set_r(macros={'varlist': ' '.join(out)})


@command('fvset')
def cmd_fvset(ip, cmd, rest, by):
    t = rest.split()
    if t and t[0] == 'base' and len(t) >= 3:
        b = t[1]
        for v in ip.data.expand_varlist(t[2:]):
            ip.fvbase[v] = 'none' if b == 'none' else (b if b in ('first', 'last') else ('freq' if b.startswith('freq') else float(b)))
            if b in ('default',):
                ip.fvbase.pop(v)
    elif t and t[0] == 'clear':
        for v in ip.data.expand_varlist(t[1:]) if len(t) > 1 else list(ip.fvbase):
            ip.fvbase.pop(v, None)
    elif t and t[0] not in ('design', 'report'):
        raise StataError('invalid fvset subcommand', 198)


@command('_rmcoll', '_rmdcoll')
def cmd_rmcoll(ip, cmd, rest, by):
    from .design import build_design, mark_collinear
    p = parse_command(rest)
    toks = split_top(p.body)
    if cmd == '_rmdcoll':
        toks = toks[1:]
    cols, m = build_design(ip, ip.data, toks, ip.mark(p))
    X = np.column_stack([np.ones(int(m.sum()))] + [c.values[m] for c in cols])
    om = mark_collinear(X, None)[1:]
    names = []
    for c, o in zip(cols, om):
        if o and not c.base:
            ip.txt(f'note: {c.name} omitted because of collinearity.\n')
        names.append('o.' + c.name if o and not c.base and '.' not in c.name else c.name)
    ip.set_r(scalars={'k_omitted': int(sum(om))}, macros={'varlist': ' '.join(names)})


# ================================================================ macro functions
def _words(s):
    return split_top_ws(s)


def extended(ip, s):
    m = re.match(r'^list\s+(.*)$', s, re.S)
    if m:
        return _list_op(ip, m.group(1).strip())
    m = re.match(r'^length\s+(?:local|loc)\s+(\w+)', s)
    if m:
        return str(len(ip.locals.get(m.group(1), '')))
    m = re.match(r'^length\s+(?:global|gl)\s+(\w+)', s)
    if m:
        return str(len(ip.globals.get(m.group(1), '')))
    m = re.match(r'^(?:subinstr|subinst)\s+(local|global)\s+(\w+)\s+(.*)$', s, re.S)
    if m:
        store = ip.locals if m.group(1) == 'local' else ip.globals
        k = find_top(m.group(3), ',')
        body, opt = (m.group(3), '') if k < 0 else (m.group(3)[:k], m.group(3)[k + 1:])
        a, b = [unquote(x) for x in split_top_ws(body)][:2]
        txt = store.get(m.group(2), '')
        cnt = 0 if 'all' in opt else 1
        if 'word' in opt:
            rx = r'(?<!\S)' + re.escape(a) + r'(?!\S)'
        else:
            rx = re.escape(a)
        out, n = re.subn(rx, lambda _: b, txt, count=cnt)
        cm = re.search(r'count\((?:(local|global)\s+)?(\w+)\)', opt)
        if cm:
            (ip.globals if cm.group(1) == 'global' else ip.locals)[cm.group(2)] = str(n)
        return out
    m = re.match(r'^(?:dis|disp|displ|displa|display|di)\s+(.*)$', s, re.S)
    if m:
        from .cmds_core import _display_items
        items = _display_items(ip, m.group(1))
        if isinstance(items, str):
            return items
        return ''.join(t if isinstance(t, str) else str(t[0] if len(t) and t[0] not in ('txt', 'res', 'err', 'inp') else t[-1]) for t in items).rstrip('\n')
    m = re.match(r'^(?:permname|tempfile|tempvar)\b\s*(\w*)', s)
    if m:
        k = 1
        while f'{m.group(1)}{k}' in ip.data.cols:
            k += 1
        return m.group(1) + str(k) if m.group(1) in ip.data.cols else (m.group(1) or ip.tempname('__'))
    m = re.match(r'^(?:abbrev|abb)\s+"?(.*?)"?\s*(?:,\s*(\d+))?$', s)
    if m:
        from .expr import _abbrev
        return _abbrev(m.group(1), int(m.group(2) or 32))
    m = re.match(r'^(coleq|roweq|colfullnames|rowfullnames|colnumb|rownumb)\s+(\S+)\s*(\S*)', s)
    if m:
        M = ip.get_matrix(m.group(2))
        nm = M.colnames if m.group(1).startswith('col') else M.rownames
        f = m.group(1)
        if f.endswith('numb'):
            return str(nm.index(m.group(3)) + 1) if m.group(3) in nm else '.'
        if f.endswith('eq'):
            return ' '.join(x.split(':')[0] if ':' in x else '_' for x in nm)
        return ' '.join(nm)
    m = re.match(r'^all\s+(\w+)(?:\s+"?(.*?)"?)?$', s)
    if m:
        import fnmatch
        pool = {'scalars': ip.scalars, 'matrices': ip.matrices, 'globals': ip.globals, 'numeric': ip.scalars}.get(m.group(1), {})
        return ' '.join(k for k in pool if fnmatch.fnmatchcase(k, m.group(2) or '*'))
    m = re.match(r'^(properties|results|sortedby|dirs|files|data\s+label)\b\s*(.*)$', s)
    if m:
        f = m.group(1)
        if f == 'sortedby':
            return ' '.join(ip.data.sortedby)
        if f.startswith('data'):
            return ip.data.label or ''
        if f in ('dirs', 'files'):
            import fnmatch
            a = [unquote(x) for x in split_top_ws(m.group(2).split(',')[0])]
            if f == 'files' and a and a[0] == 'dir':
                pass
            return ''
        return ''
    m = re.match(r'^dir\s+(.*)$', s, re.S)
    if m:
        import fnmatch
        a = split_top_ws(m.group(1).split(',')[0])
        base = ip.path(unquote(a[0])) or '.'
        kind = a[1] if len(a) > 1 else 'files'
        pat = unquote(a[2]) if len(a) > 2 else '*'
        try:
            it = sorted(os.listdir(base))
        except OSError:
            raise StataError(f'directory {base} not found', 601)
        ok = os.path.isdir if kind.startswith('dir') else os.path.isfile
        return ' '.join(f'"{x}"' for x in it if ok(os.path.join(base, x)) and fnmatch.fnmatch(x, pat))
    m = re.match(r'^(?:env|environment)\s+(\w+)', s)
    if m:
        return ''
    m = re.match(r'^(?:strlen|udstrlen|ustrlen)\s+(local|global)\s+(\w+)', s)
    if m:
        return str(len((ip.locals if m.group(1) == 'local' else ip.globals).get(m.group(2), '')))
    raise StataError(f'extended macro function not supported: {s}', 198)


def _list_op(ip, s):
    def val(nm):
        m = re.match(r'^global\((\w+)\)$', nm)
        return _words(ip.globals.get(m.group(1), '') if m else ip.locals.get(nm, ''))
    m = re.match(r'^(uniq|dups|sort|retokenize|clean|sizeof)\s+(\S+)$', s)
    if m:
        w = val(m.group(2))
        f = m.group(1)
        if f == 'sizeof':
            return str(len(w))
        if f == 'uniq':
            w = list(dict.fromkeys(w))
        elif f == 'dups':
            seen, out = set(), []
            for x in w:
                (out.append(x) if x in seen else seen.add(x))
            w = out
        elif f == 'sort':
            w = sorted(w)
        return ' '.join(w)
    m = re.match(r'^posof\s+(.+?)\s+in\s+(\S+)$', s)
    if m:
        x, w = unquote(m.group(1)), [unquote(t) for t in val(m.group(2))]
        return str(w.index(x) + 1) if x in w else '0'
    m = re.match(r'^(\S+?)\s*(===|==|\||&|-|\bin\b)\s*(\S+)$', s)
    if not m:
        raise StataError(f'invalid macro list expression: {s}', 198)
    a, op, b = val(m.group(1)), m.group(2), val(m.group(3))
    if op == '|':
        return ' '.join(a + [x for x in b if x not in a])
    if op == '&':
        return ' '.join(x for x in a if x in b)
    if op == '-':
        return ' '.join(x for x in a if x not in b)
    if op == 'in':
        return str(int(all(x in b for x in a)))
    if op == '===':
        return str(int(a == b))
    return str(int(sorted(a) == sorted(b)))


# ================================================================ return / ereturn / sreturn
def _set_results(ip, R, rest):
    """scalar x = e | local x ... | matrix x = M | add | local x : ... ; True when handled."""
    rest = rest.strip()
    m = re.match(r'^(scalar|sca|scal|scala)\s+([A-Za-z_]\w*)\s*=\s*(.*)$', rest, re.S)
    if m:
        v = ip.eval_scalar(m.group(3))
        R.scalars[m.group(2)] = v if isinstance(v, str) else float(v)
        return True
    m = re.match(r'^(local|loc|loca)\s+([A-Za-z_]\w*)\s*(.*)$', rest, re.S)
    if m:
        from .cmds_core import _macro_value
        v = _macro_value(ip, m.group(3))
        R.macros[m.group(2)] = v
        return True
    m = re.match(r'^(matrix|matri|matr|mat)\s+([A-Za-z_]\w*)\s*=\s*(.*)$', rest, re.S)
    if m:
        from .cmds_core import _matrix_expr
        src = m.group(3).strip()
        opt = src.split(',')[-1].strip()
        if opt == 'copy':
            src = src.rsplit(',', 1)[0]
        R.matrices[m.group(2)] = _matrix_expr(ip, src)
        return True
    return False


@command('return')
def cmd_return(ip, cmd, rest, by):
    from .cmds_core import _list_results
    rest = rest.strip()
    if rest.startswith('li'):
        return _list_results(ip, ip.r, 'r')
    if rest.startswith('clear'):
        if ip.depth:
            ip.pending_r = Results()
        else:
            ip.r = Results()
        return
    if ip.pending_r is None:
        ip.pending_r = Results()
    if rest == 'add':
        for a, b in ((ip.pending_r.scalars, ip.r.scalars), (ip.pending_r.macros, ip.r.macros), (ip.pending_r.matrices, ip.r.matrices)):
            for k, v in b.items():
                a.setdefault(k, v)
        return
    if not _set_results(ip, ip.pending_r, rest):
        raise StataError('invalid syntax', 198)
    if not ip.depth:
        ip.r, ip.pending_r = ip.pending_r, None


@command('sreturn')
def cmd_sreturn(ip, cmd, rest, by):
    R = Results()
    if rest.strip().startswith(('clear', 'li')):
        return
    if _set_results(ip, R, rest):
        for k, v in R.macros.items():
            ip.globals['S_' + k] = v


@command('ereturn')
def cmd_ereturn(ip, cmd, rest, by):
    from .cmds_core import _list_results
    r = rest.strip()
    if r.startswith('li'):
        return _list_results(ip, ip.e, 'e')
    if r.startswith('clear'):
        ip.e = Results()
        ip.est = None
        return
    p = parse_command(r)
    sub = p.body.split()
    if sub and sub[0] == 'post':
        if len(sub) < 2:
            ip.e, ip.est = Results(), None
            return
        b = ip.get_matrix(sub[1])
        names = list(b.colnames)
        k = b.a.size
        V = ip.get_matrix(sub[2]).a if len(sub) > 2 else np.zeros((k, k))
        samp = np.ones(ip.data.n, dtype=bool)
        es = p.opts.get('esample', 1)
        if es:
            v = ip.data.resolve(es)
            samp = ip.data.cols[v] == 1
            ip.data.drop_vars([v])
        ob = p.opts.get('obs', 1)
        df = p.opts.get('dof', 1)
        dv = p.opts.get('depname', 1) or ''
        est = posted(names, b.a.ravel(), V, samp, df_r=float(ip.eval_scalar(df)) if df else None, depvar=unquote(dv),
                     N=float(ip.eval_scalar(ob)) if ob else None)
        for s in sub[1:3]:
            ip.matrices.pop(s, None)
        ip.set_estimation(est)
        return
    if sub and sub[0] == 'repost':
        for m in re.finditer(r'\b(b|V)\s*=\s*(\w+)', p.body):
            M = ip.get_matrix(m.group(2))
            ip.est[m.group(1)] = M.a.ravel() if m.group(1) == 'b' else M.a
            ip.e.matrices[m.group(1)] = M
        return
    if sub and sub[0].startswith('di'):
        from .design import coef_table
        if ip.est is None:
            raise StataError('last estimates not found', 301)
        if p.opts.has('eform'):
            ip.est['_eform'] = p.opts.get('eform')
        show_eqs(ip, ip.est, eform=p.opts.get('eform') if p.opts.has('eform') else None)
        return
    if not _set_results(ip, ip.e, r):
        raise StataError('invalid syntax', 198)
    m = re.match(r'^loc\w*\s+(cmd|depvar|title|vcetype|predict)\s', r)
    if m and ip.est is not None:
        ip.est.setdefault('macros', {})[m.group(1)] = ip.e.macros[m.group(1)]
        if m.group(1) == 'depvar':
            ip.est['depvar'] = ip.e.macros['depvar']


def posted(names, b, V, sample, df_r=None, depvar='', N=None, cmd=''):
    """Estimation results from b and V alone (ereturn post, bootstrap, mi, svy ...)."""
    est = {'names': names, 'b': np.asarray(b, float), 'V': np.asarray(V, float), 'colinfo': None, 'df_r': df_r, 'depvar': depvar,
           'sample': sample, 'cmd': cmd, 'stat': 't' if df_r is not None else 'z', 'vce': '', 'scalars': {}, 'macros': {'depvar': depvar, 'cmd': cmd}}
    if N is not None:
        est['scalars']['N'] = N
    if df_r is not None:
        est['scalars']['df_r'] = df_r
    est['replay'] = lambda ip_: show_eqs(ip_, est)
    return est


def show_eqs(ip, est, eform=None, robust=None, footer=True, aux=None, extra_rows=None):
    """Coefficient table with one panel per equation when names carry eq: prefixes."""
    from .design import coef_table
    from .models import _eform_head
    names = est['names']
    robust = robust or est.get('macros', {}).get('vcetype') or None
    ef = eform is not None and eform is not False
    head = _eform_head((eform if isinstance(eform, str) and eform else 'exp(b)')[:11], robust) if ef else None
    if not any(':' in n for n in names):
        coef_table(ip, est, est.get('stat', 'z'), robust=robust, eform=ef, colhead=head, footer=footer, aux=aux, extra_rows=extra_rows)
        return
    eqs = []
    for i, n in enumerate(names):
        q, v = n.split(':', 1) if ':' in n else ('_', n)
        if not eqs or eqs[-1][0] != q:
            eqs.append((q, [], []))
        eqs[-1][1].append(i)
        eqs[-1][2].append(v)
    first = True
    ci = est.get('colinfo')
    main = [q for q in eqs if not q[0].startswith('/')]
    for k, (q, idx, vs) in enumerate(main):
        sub = {'names': vs, 'b': est['b'][idx], 'V': est['V'][np.ix_(idx, idx)], 'df_r': est.get('df_r'),
               'depvar': est.get('depvar', '') if len(set(est.get('depvars', [])) or [1]) == 1 else '',
               'colinfo': None}
        if ci:
            from .models import _rename
            sub['colinfo'] = [_rename(ci[i], v) if ci[i] is not None else None for i, v in zip(idx, vs)]
            if any(c is None for c in sub['colinfo']):
                sub['colinfo'] = None
        last = k == len(main) - 1
        coef_table(ip, sub, est.get('stat', 'z'), robust=robust, header=first, footer=last and footer, eq_title=q[:12],
                   eform=ef, colhead=head, aux=aux if last else None, extra_rows=extra_rows if last else None)
        first = False


# ================================================================ matrix extras
def matrix_more(ip, rest):
    m = re.match(r'^(?:symeigen|syme|symei|symeig)\s+(\w+)\s+(\w+)\s*=\s*(.*)$', rest)
    from .cmds_core import _matrix_expr
    if m:
        A = _matrix_expr(ip, m.group(3).strip())
        if A.a.shape[0] != A.a.shape[1] or not np.allclose(A.a, A.a.T, atol=1e-8 * (1 + np.abs(A.a).max())):
            raise StataError('matrix not symmetric', 505)
        w, U = np.linalg.eigh((A.a + A.a.T) / 2)
        o = np.argsort(-w)
        w, U = w[o], U[:, o]
        for j in range(U.shape[1]):
            if U[np.argmax(np.abs(U[:, j])), j] < 0:
                U[:, j] = -U[:, j]
        en = [f'e{i + 1}' for i in range(len(w))]
        ip.matrices[m.group(1)] = E.Matrix(U, list(A.rownames), en)
        ip.matrices[m.group(2)] = E.Matrix(w.reshape(1, -1), ['r1'], en)
        return True
    m = re.match(r'^eigenvalues\s+(\w+)\s+(\w+)\s*=\s*(.*)$', rest)
    if m:
        w = np.linalg.eigvals(_matrix_expr(ip, m.group(3).strip()).a)
        w = w[np.argsort(-np.abs(w))]
        ip.matrices[m.group(1)] = E.Matrix(w.real.reshape(1, -1))
        ip.matrices[m.group(2)] = E.Matrix(w.imag.reshape(1, -1))
        return True
    m = re.match(r'^svd\s+(\w+)\s+(\w+)\s+(\w+)\s*=\s*(.*)$', rest)
    if m:
        A = _matrix_expr(ip, m.group(4).strip())
        U, w, Vt = np.linalg.svd(A.a, full_matrices=False)
        cn = [f'c{i + 1}' for i in range(len(w))]
        ip.matrices[m.group(1)] = E.Matrix(U, list(A.rownames), cn)
        ip.matrices[m.group(2)] = E.Matrix(w.reshape(1, -1), ['r1'], cn)
        ip.matrices[m.group(3)] = E.Matrix(Vt.T, list(A.colnames), cn)
        return True
    m = re.match(r'^(accum|vecaccum|glsaccum|opaccum)\s+(\w+)\s*=\s*(.*)$', rest)
    if m:
        from .design import build_design
        from .estim import get_weights
        p = parse_command(m.group(3))
        d = ip.data
        cols, mask = build_design(ip, d, split_top(p.body), ip.mark(p))
        w, wt = get_weights(ip, p, d)
        if w is not None:
            mask &= ~np.isnan(w)
        X = np.column_stack([c.values[mask] for c in cols])
        names = [c.name for c in cols]
        ww = w[mask] if w is not None else np.ones(len(X))
        n = ww.sum() if wt == 'fweight' else len(X)
        if wt == 'aweight':
            ww = ww * len(X) / ww.sum()
        if p.opts.has('deviations', 3):
            X = X - np.average(X, axis=0, weights=ww)
        mn = p.opts.get('means')
        if mn:
            ip.matrices[mn] = E.Matrix(np.average(X, axis=0, weights=ww).reshape(1, -1), ['_cons'], names)
        y0 = None
        if m.group(1) == 'vecaccum':
            y0, X, yn, names = X[:, 0], X[:, 1:], names[0], names[1:]
        if not p.opts.has('noconstant', 4):
            X = np.column_stack([X, np.ones(len(X))])
            names = names + ['_cons']
        if y0 is not None:
            ip.matrices[m.group(2)] = E.Matrix(((ww * y0) @ X).reshape(1, -1), [yn], names)
        else:
            ip.matrices[m.group(2)] = E.Matrix(X.T @ (X * ww[:, None]), names, names)
        ip.txt(f'(obs={comma_int(int(n))})\n')
        ip.set_r(scalars={'N': n})
        return True
    m = re.match(r'^score\s+(?:(byte|int|long|float|double)\s+)?(\w+)\s*=\s*(.*)$', rest)
    if m:
        p = parse_command(m.group(3))
        B = ip.get_matrix(p.body.strip())
        d = ip.data
        out = np.zeros(d.n)
        for nm, b in zip(B.colnames, B.a.ravel()):
            nm = nm.split(':')[-1]
            if nm == '_cons':
                out = out + b
            elif b != 0:
                from .design import build_design
                c, _ = build_design(ip, d, [re.sub(r'^(\d+)[bo]*\.', r'\1.', nm)] if not re.match(r'^\d', nm) else [nm], np.ones(d.n, bool)) \
                    if not re.match(r'^\d', nm) else ([type('C', (), {'values': E.eval_expr(f'{nm.split(".", 1)[1]}=={re.match(r"[0-9]+", nm).group(0)}', E.Ctx(ip, d))})], None)
                out = out + b * c[0].values
        mk = ip.mark(p)
        d.add_var(m.group(2), np.where(mk, out, np.nan), m.group(1) or 'float')
        return True
    m = re.match(r'^(coleq|roweq)\s+(\w+)\s*=\s*(.*)$', rest)
    if m:
        M = ip.get_matrix(m.group(2))
        eq = [unquote(x).rstrip(':') for x in split_top(m.group(3))]
        nm = M.colnames if m.group(1) == 'coleq' else M.rownames
        eq = eq + [eq[-1]] * (len(nm) - len(eq))
        new = [(f'{e}:' if e not in ('', '_') else '') + x.split(':')[-1] for e, x in zip(eq, nm)]
        if m.group(1) == 'coleq':
            M.colnames = new
        else:
            M.rownames = new
        return True
    m = re.match(r'^rename\s+(\w+)\s+(\w+)', rest)
    if m:
        ip.matrices[m.group(2)] = ip.matrices.pop(m.group(1))
        return True
    m = re.match(r'^(dir|d)\s*$', rest)
    if m:
        for k, M in ip.matrices.items():
            ip.txt(f'  {k}[{M.a.shape[0]},{M.a.shape[1]}]\n')
        return True
    return False


# ================================================================ data frames
def in_frame(ip, name, fn):
    if name not in ip.dframes:
        raise StataError(f'frame {name} not found', 111)
    old = ip.cur_frame
    ip.dframes[old] = ip.data
    ip.data, ip.cur_frame = ip.dframes[name], name
    try:
        fn()
    finally:
        ip.dframes[name] = ip.data
        ip.cur_frame = old
        ip.data = ip.dframes[old]


def frame_put(ip, body, keep=None):
    p = parse_command(body)
    into = p.opts.get('into')
    if not into:
        raise StataError('option into() required', 198)
    if into in ip.dframes:
        raise StataError(f'frame {into} already exists', 110)
    d = ip.data.copy()
    m = ip.mark(p)
    if p.body.strip():
        ks = d.expand_varlist(p.body.split())
        d.drop_vars([v for v in d.vars if v not in ks])
    d.keep_obs(m)
    ip.dframes[into] = d


@command('frame', 'frames')
def cmd_frame(ip, cmd, rest, by):
    r = rest.strip()
    ip.dframes[ip.cur_frame] = ip.data
    m = re.match(r'^(\w+)\s*:\s*(.*)$', r, re.S)
    if m and m.group(1) not in ('create',):
        return in_frame(ip, m.group(1), lambda: ip.dispatch(m.group(2)))
    t = r.replace(',', ' , ').split()
    sub = t[0] if t else 'pwf'
    F = ip.dframes
    if sub in ('create', 'cr', 'crea', 'creat'):
        nm = t[1]
        if nm in F:
            raise StataError(f'frame {nm} already exists', 110)
        F[nm] = Data()
        typ = 'float'
        for v in t[2:]:
            if re.match(r'^(byte|int|long|float|double|str\w+)$', v):
                typ = v
            else:
                F[nm].add_var(v, np.array([], dtype=object if typ.startswith('str') else float), typ)
    elif sub in ('change', 'cwf') or cmd == 'cwf':
        nm = t[1]
        if nm not in F:
            raise StataError(f'frame {nm} not found', 111)
        ip.data, ip.cur_frame = F[nm], nm
    elif sub == 'dir' or (cmd == 'frames' and sub in ('dir', 'list')):
        for k, d in F.items():
            ip.txt(f'{"*" if k == ip.cur_frame else " "} {k:<12} {d.n} x {len(d.vars)}{"; " + d.label if d.label else ""}\n')
        ip.set_r(macros={'frames': ' '.join(F)})
    elif sub in ('pwf', 'current'):
        ip.txt(f'  (current frame is {ip.cur_frame})\n')
        ip.set_r(macros={'currentframe': ip.cur_frame})
    elif sub == 'drop':
        for nm in t[1:]:
            if nm == ip.cur_frame:
                raise StataError('cannot drop the current frame', 110)
            if nm not in F:
                raise StataError(f'frame {nm} not found', 111)
            del F[nm]
    elif sub == 'reset':
        ip.data = Data()
        ip.dframes = {'default': ip.data}
        ip.cur_frame = 'default'
    elif sub == 'rename':
        F[t[2]] = F.pop(t[1])
        ip.cur_frame = t[2] if ip.cur_frame == t[1] else ip.cur_frame
    elif sub == 'copy':
        if t[2] in F and 'replace' not in t:
            raise StataError(f'frame {t[2]} already exists', 110)
        F[t[2]] = F[t[1]].copy()
    elif sub == 'put':
        frame_put(ip, r[3:])
    elif sub == 'post':
        m = re.match(r'^post\s+(\w+)\s+(.*)$', r, re.S)
        d = F[m.group(1)]
        vals = [ip.eval_scalar(x[1:-1]) for x in split_top(m.group(2))]
        d.set_obs(d.n + 1)
        for v, x in zip(d.vars, vals):
            d.cols[v][-1] = x
    else:
        raise StataError(f'invalid frame subcommand {sub}', 198)


@command('cwf')
def cmd_cwf(ip, cmd, rest, by):
    cmd_frame(ip, 'frame', 'change ' + rest, by)


@command('pwf')
def cmd_pwf(ip, cmd, rest, by):
    cmd_frame(ip, 'frame', 'pwf', by)


@command('frlink')
def cmd_frlink(ip, cmd, rest, by):
    from . import grp
    p = parse_command(rest)
    kind, *vs = p.body.split()
    fr = p.opts.get('frame').split()
    f2 = ip.dframes[fr[0]]
    d = ip.data
    vs = d.expand_varlist(vs)
    v2 = fr[1:] or vs
    for b in v2:
        if b not in f2.cols:
            raise StataError(f'variable {b} not found in frame {fr[0]}', 111)
    link = p.opts.get('generate', 3) or fr[0]
    n1 = d.n
    cols = [np.concatenate([d.cols[a], f2.cols[b]]) for a, b in zip(vs, v2)]
    g = grp.codes(cols)
    pos = {}
    for j, c in enumerate(g[n1:]):
        if c in pos:
            raise StataError(f'variables {" ".join(v2)} do not uniquely identify observations in frame {fr[0]}', 459)
        pos[c] = j + 1
    L = np.array([pos.get(c, np.nan) for c in g[:n1]], dtype=float)
    d.add_var(link, L, 'long')
    d.chars.setdefault(link, {})['frlink'] = fr[0]
    un = int(np.isnan(L).sum())
    ip.txt(f'  ({comma_int(un)} observation{"s" if un != 1 else ""} in frame {ip.cur_frame} unmatched)\n' if un else
           f'  (all observations in frame {ip.cur_frame} matched)\n')


@command('frget')
def cmd_frget(ip, cmd, rest, by):
    p = parse_command(rest)
    link = p.opts.get('from')
    d = ip.data
    f2 = ip.dframes[d.chars.get(link, {}).get('frlink', link)]
    L = d.cols[link]
    ok = ~np.isnan(L)
    ix = np.where(ok, np.nan_to_num(L) - 1, 0).astype(int)
    k = 0
    toks = p.body.replace(' = ', '=').split()
    for t in toks:
        nn, src = t.split('=') if '=' in t else (None, t)
        for v in f2.expand_varlist([src]):
            nm = nn or (p.opts.get('prefix') or '') + v + (p.opts.get('suffix') or '')
            x = f2.cols[v][ix]
            x = np.where(ok, x, '' if f2.isstr(v) else np.nan)
            d.add_var(nm, x, f2.types[v], f2.formats.get(v), f2.varlab.get(v))
            if v in f2.vallab:
                d.vallab[nm] = f2.vallab[v]
                d.labels.setdefault(f2.vallab[v], f2.labels.get(f2.vallab[v], {}))
            k += 1
    ip.txt(f'({k} variable{"s" if k != 1 else ""} copied from linked frame)\n')


# ================================================================ ado files and python
def autoload(ip, name):
    """Look for name.ado in the working folder (or ado/, plus/x/) and define its programs."""
    if not re.match(r'^[A-Za-z_]\w*$', name):
        return False
    for base in ('', 'ado', 'ado/plus', 'ado/personal', 'plus', f'ado/plus/{name[0]}', f'plus/{name[0]}', name[0]):
        fn = os.path.join(ip.workdir, base, name + '.ado')
        if os.path.isfile(fn):
            load_ado(ip, open(fn, encoding='utf-8', errors='replace').read())
            return name in ip.programs
    return False


def load_ado(ip, src):
    from .interp import preprocess
    lines = preprocess(src)
    fr = {}
    ip.frames.append(fr)
    old = ip.echo
    ip.echo = False
    keep = dict(ip.programs)
    ip.programs = {}
    try:
        ip.exec_block(lines, 0, len(lines), top=False)
    finally:
        ip.echo = old
        ip.frames.pop()
        ip.programs = {**keep, **ip.programs}


_PYNS = {}


def run_python(ip, src):
    """python: ... end — runs in the same Python as the engine, with a small sfi module."""
    import contextlib
    import io
    import sys
    from . import sfi
    sfi._ip = ip
    sys.modules['sfi'] = sfi
    buf = io.StringIO()
    err = None
    with contextlib.redirect_stdout(buf):
        try:
            import ast
            tree = ast.parse(src)
            last = tree.body[-1] if tree.body and isinstance(tree.body[-1], ast.Expr) else None
            _PYNS.setdefault('__name__', '__main__')
            if last is not None:
                tree.body.pop()
            exec(compile(tree, '<python>', 'exec'), _PYNS)
            if last is not None:
                v = eval(compile(ast.Expression(last.value), '<python>', 'eval'), _PYNS)
                if v is not None:
                    print(repr(v))
        except Exception as e:  # noqa: BLE001
            err = f'{type(e).__name__}: {e}'
    ip.txt(buf.getvalue())
    if err:
        raise StataError(err, 7102)


@command('python')
def cmd_python(ip, cmd, rest, by):
    s = rest.strip().lstrip(':').strip()
    if s in ('query', 'search', 'describe') or s.startswith(('which', 'set', 'clear')):
        import sys
        if s == 'clear':
            _PYNS.clear()
        ip.txt(f'    Python {sys.version.split()[0]} (in the browser, Pyodide)\n')
        return
    if s.startswith('script'):
        fn = unquote(s[6:].split(',')[0].strip())
        return run_python(ip, open(ip.path(fn, True), encoding='utf-8').read())
    run_python(ip, s)


@command('timer')
def cmd_timer(ip, cmd, rest, by):
    import time
    T = getattr(ip, 'timers', None)
    if T is None:
        T = ip.timers = {}
    t = rest.split()
    sub, k = t[0], (int(t[1]) if len(t) > 1 else None)
    if sub == 'clear':
        T.pop(k, None) if k else T.clear()
    elif sub == 'on':
        x = T.setdefault(k, [0.0, 0, None])
        x[2] = time.time()
    elif sub == 'off':
        x = T.get(k)
        if x and x[2]:
            x[0] += time.time() - x[2]
            x[1] += 1
            x[2] = None
    elif sub == 'list':
        sc = {}
        for i in ([k] if k else sorted(T)):
            tot, n, on = T.get(i, [0.0, 0, None])
            tot += (time.time() - on) if on else 0
            ip.txt(f'{i:>4}: ')
            ip.res(f'{tot:>8.2f} / {max(n, 1):>8} = {tot / max(n, 1):>9.4f}\n')
            sc[f't{i}'], sc[f'nt{i}'] = tot, n
        ip.set_r(scalars=sc)


@command('recast')
def cmd_recast(ip, cmd, rest, by):
    from .data import promote_type, store_cast, is_str_type
    p = parse_command(rest)
    typ, *vs = p.body.split()
    d = ip.data
    for v in d.expand_varlist(vs):
        if is_str_type(typ) != d.isstr(v):
            raise StataError(f'{v}: cannot convert between string and numeric; use destring or tostring', 109)
        if d.isstr(v):
            w = int(typ[3:]) if typ[3:].isdigit() else 2045
            d.cols[v] = np.array([str(x)[:w] for x in d.cols[v]], dtype=object)
            d.types[v] = typ
            continue
        new = store_cast(d.cols[v], typ)
        lim = {'byte': (-127, 100), 'int': (-32767, 32740), 'long': (-2147483647, 2147483620)}.get(typ)
        if lim:
            new = np.where((new < lim[0]) | (new > lim[1]), np.nan, new)
        ch = int(np.sum((new != d.cols[v]) & ~(np.isnan(new) & np.isnan(d.cols[v]))))
        if ch and not p.opts.has('force'):
            ip.txt(f'{v}:  {comma_int(ch)} values would be changed; not changed\n')
            continue
        d.cols[v], d.types[v] = new, typ
        if ch:
            ip.txt(f'{v}:  {comma_int(ch)} values changed\n')


_ = (math, g_fmt, fmt_num, prefix, COMMANDS, ALIASES)
