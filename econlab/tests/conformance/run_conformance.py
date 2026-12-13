"""Doi chieu MATLAB Web voi GNU Octave tren bo ca thu tests/conformance/cases/*.m.

Chay:  python tests/conformance/run_conformance.py [--only c01_arith,c05_stats] [--no-examples] [-j N]

- Moi tep case duoc chia theo section %%; moi section duoc boc trong try/catch de mot loi
  khong lam mat ca tep (loi ghi thanh dong @@ERR).
- Octave: chay trong thu muc conformance (co emit.m va cac ham phu cf_*.m).
- MATLAB Web: tests/runm.run_project voi tat ca .m o goc thu muc conformance.
- So: class, size bang nhau; so voi sai so tuong doi 1e-12 (tuyet doi 1e-14 gan 0);
  tag co '_tol' -> 1e-6; '_tolN' -> 1e-N. NaN bang NaN.
- triage.json: phan loai cac tag lech da biet (truong "web" ghim gia tri Web hien tai;
  neu Web doi khac gia tri ghim thi tag bi bao lech):
    "octave_diff"  -> Octave khac MATLAB (xem KNOWN_OCTAVE_DIFFS.md), khong dua vao phep so
    "needs_review" -> chua chac, khong sua
- Ket qua: report.md, report.json canh file nay.
"""
import os, sys, re, json, time, math, glob, argparse, subprocess, multiprocessing

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
ROOT = os.path.dirname(TESTS)
BUILD = os.path.join(HERE, '_build')
CASES = os.path.join(HERE, 'cases')
EXAMPLES = os.path.join(ROOT, 'examples')
TIMEOUT = 300


def find_octave():
    env = os.environ.get('OCTAVE_CLI')
    if env and os.path.exists(env):
        return env
    pats = [os.path.expandvars(r'%LOCALAPPDATA%\Programs\GNU Octave\Octave-*\mingw64\bin\octave-cli.exe'),
            r'C:\Program Files\GNU Octave\Octave-*\mingw64\bin\octave-cli.exe']
    for p in pats:
        hits = sorted(glob.glob(p))
        if hits:
            return hits[-1]
    from shutil import which
    w = which('octave-cli')
    if w:
        return w
    raise SystemExit('Khong tim thay octave-cli (dat bien OCTAVE_CLI)')


# ----------------------------------------------------------------------------- build
def wrap_sections(src):
    """Boc moi section %% trong try/catch."""
    lines = src.splitlines()
    sections, name, body = [], 'pre', []
    for ln in lines:
        m = re.match(r'^%%\s*(.*)$', ln)
        if m:
            if any(l.strip() and not l.strip().startswith('%') for l in body):
                sections.append((name, body))
            name, body = (m.group(1).strip() or 'sec%d' % len(sections)), []
        else:
            body.append(ln)
    if any(l.strip() and not l.strip().startswith('%') for l in body):
        sections.append((name, body))
    out = []
    for name, body in sections:
        out.append('try')
        out.extend(body)
        out.append('catch cfErrX')
        out.append("  fprintf('@@ERR %%s | %%s | %%s\\n', '%s', cfErrX.identifier, strrep(cfErrX.message, char(10), ' '));" % name)
        out.append('end')
    return '\n'.join(out) + '\n'


def helper_files():
    files = {}
    for f in sorted(os.listdir(HERE)):
        if f.endswith('.m'):
            files[f] = open(os.path.join(HERE, f), encoding='utf-8').read()
    return files


# ----------------------------------------------------------------------------- engines
def run_octave(job):
    name, script_name, octave = job['name'], job['script'], job['octave']
    t0 = time.time()
    try:
        p = subprocess.run([octave, '--no-gui', '--quiet', '--norc', '--eval',
                            "addpath('_build'); %s" % script_name],
                           cwd=HERE, capture_output=True, timeout=TIMEOUT,
                           encoding='utf-8', errors='replace')
        out = p.stdout + ('\n[STDERR]' + p.stderr if p.stderr.strip() else '')
    except subprocess.TimeoutExpired:
        out = '[ERR]timeout %ds' % TIMEOUT
    return ('octave', name, out, time.time() - t0)


def run_web(job):
    name, src = job['name'], job['src']
    t0 = time.time()
    sys.path.insert(0, TESTS)
    import io, contextlib
    import runm
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            out, _ = runm.run_project(job['files'], src, name='cfmain')
    except Exception as e:  # loi ha tang
        out = '[ERR]%s: %s' % (type(e).__name__, e)
    return ('web', name, out, time.time() - t0)


def run_job(job):
    return run_octave(job) if job['engine'] == 'octave' else run_web(job)


# ----------------------------------------------------------------------------- parse/compare
LINE = re.compile(r'^@@ (.*?) \| (.*?) \| (.*?) \|(?: (.*))?$')


def parse(out):
    tags, errs, order = {}, [], []
    for ln in out.replace('\r', '').split('\n'):
        if ln.startswith('@@ERR '):
            parts = ln[6:].split(' | ', 2)
            errs.append({'section': parts[0], 'id': parts[1] if len(parts) > 1 else '',
                         'msg': parts[2] if len(parts) > 2 else ''})
            continue
        m = LINE.match(ln)
        if not m:
            continue
        tag, cls, size, vals = m.group(1), m.group(2), m.group(3), (m.group(4) or '')
        k, n = tag, 2
        while k in tags:
            k = '%s#%d' % (tag, n); n += 1
        tags[k] = (cls, size, vals)
        order.append(k)
    fatal = ''
    for ln in out.split('\n'):
        if ln.startswith('[ERR]') or ln.startswith('SYNTAX:'):
            fatal = ln[:500]
    return tags, errs, order, fatal


NUMERIC = {'double', 'single', 'logical', 'int8', 'int16', 'int32', 'int64',
           'uint8', 'uint16', 'uint32', 'uint64'}


def tol_for(tag):
    m = re.search(r'_tol(\d*)', tag)
    if not m:
        return 1e-12, 1e-14
    if m.group(1):
        t = 10.0 ** -int(m.group(1))
        return t, t
    return 1e-6, 1e-10


def num(tok):
    if tok == 'NaN':
        return float('nan')
    if tok == 'Inf':
        return float('inf')
    if tok == '-Inf':
        return float('-inf')
    return float(tok)


def close(a, b, rtol, atol):
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    if math.isinf(a) or math.isinf(b):
        return a == b
    return abs(a - b) <= max(rtol * max(abs(a), abs(b)), atol)


def compare(tag, o, w):
    """Tra ve (ok, ly do)."""
    if o[0] != w[0]:
        return False, 'class'
    if o[1] != w[1]:
        return False, 'size'
    if o[0] in NUMERIC:
        ta, tb = o[2].split(), w[2].split()
        if len(ta) != len(tb):
            return False, 'count'
        rtol, atol = tol_for(tag)
        for x, y in zip(ta, tb):
            xr, _, xi = x.partition(',')
            yr, _, yi = y.partition(',')
            try:
                if not (close(num(xr), num(yr), rtol, atol) and
                        close(num(xi or '0'), num(yi or '0'), rtol, atol)):
                    return False, 'value'
            except ValueError:
                return False, 'parse'
        return True, ''
    return (o[2] == w[2]), ('' if o[2] == w[2] else 'value')


# ----------------------------------------------------------------------------- examples
def example_jobs(octave):
    """Vi du .m khong can input; chi lay cac dong fprintf cuoi."""
    jobs = []
    if not os.path.isdir(EXAMPLES):
        return jobs
    for f in sorted(os.listdir(EXAMPLES)):
        if not f.endswith('.m'):
            continue
        src = open(os.path.join(EXAMPLES, f), encoding='utf-8').read()
        if re.search(r'\binput\s*\(|\bkeyboard\b|\bdynare\b|^\s*classdef\b', src, re.M):
            continue
        jobs.append(f[:-2])
    return jobs


def run_example_web(job):
    t0 = time.time()
    sys.path.insert(0, TESTS)
    import io, contextlib
    import runm
    files = {}
    for f in os.listdir(EXAMPLES):
        p = os.path.join(EXAMPLES, f)
        if os.path.isfile(p) and (f.endswith('.m') or f.endswith('.csv') or f.endswith('.txt')):
            files[f] = open(p, encoding='utf-8', errors='replace').read()
    src = files.pop(job['name'] + '.m')
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            out, _ = runm.run_project(files, src, name=job['name'])
    except Exception as e:
        out = '[ERR]%s: %s' % (type(e).__name__, e)
    return ('ex-web', job['name'], out, time.time() - t0)


def run_example_octave(job):
    t0 = time.time()
    try:
        p = subprocess.run([job['octave'], '--no-gui', '--quiet', '--norc', '--eval',
                            "set(0,'defaultfigurevisible','off'); %s" % job['name']],
                           cwd=EXAMPLES, capture_output=True, timeout=TIMEOUT,
                           encoding='utf-8', errors='replace')
        out = p.stdout + ('\n[STDERR]' + p.stderr[:3000] if p.returncode else '')
    except subprocess.TimeoutExpired:
        out = '[ERR]timeout %ds' % TIMEOUT
    return ('ex-octave', job['name'], out, time.time() - t0)


def run_ex_job(job):
    return run_example_octave(job) if job['engine'] == 'octave' else run_example_web(job)


NUMTOK = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|NaN|-?Inf')


def numeric_lines(out):
    """Cac dong co chu va so (dong fprintf co nhan), bo dong canh bao/loi va dong chi co so (disp ma tran)."""
    res = []
    for ln in out.replace('\r', '').split('\n'):
        s = ln.strip()
        if not s or s.startswith('[') or s.lower().startswith(('warning', 'error')):
            continue
        toks = NUMTOK.findall(s)
        skel = NUMTOK.sub('#', s)
        if toks and re.search(r'[^\W\d_]{2,}', skel):
            res.append((skel, s, toks))
    return res


def compare_example(o, w):
    """Ghep dong theo khuon chu (so thay bang #), so cac so voi sai so tuong doi 1e-4.
    Tra ve (so dong khop, danh sach khac biet, so khuon chi co o mot ben)."""
    lo, lw = numeric_lines(o), numeric_lines(w)
    do = {}
    for skel, s, toks in lo:
        do[skel] = (s, toks)       # lan in cuoi cung
    dw = {}
    for skel, s, toks in lw:
        dw[skel] = (s, toks)
    diffs, nmatch = [], 0
    for skel in dw:
        if skel not in do:
            continue
        (so, to), (sw, tw) = do[skel], dw[skel]
        ok = len(to) == len(tw)
        if ok:
            for x, y in zip(to, tw):
                try:
                    if not close(num(x), num(y), 1e-4, 1e-6):
                        ok = False
                except ValueError:
                    ok = x == y
        if ok:
            nmatch += 1
        else:
            diffs.append('Octave: `%s` | Web: `%s`' % (so[:160], sw[:160]))
    only = len(set(do) ^ set(dw))
    return nmatch, diffs, only


# ----------------------------------------------------------------------------- main
def main():
    if not sys.flags.utf8_mode:  # Windows: tep tam/node can UTF-8
        env = dict(os.environ, PYTHONUTF8='1')
        raise SystemExit(subprocess.call([sys.executable] + sys.argv, env=env))
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--no-examples', action='store_true')
    ap.add_argument('-j', type=int, default=max(2, min(8, (os.cpu_count() or 4))))
    args = ap.parse_args()
    t_start = time.time()
    octave = find_octave()
    ver = subprocess.run([octave, '--no-gui', '--quiet', '--norc', '--eval', 'disp(version)'],
                         capture_output=True, text=True).stdout.strip()
    os.makedirs(BUILD, exist_ok=True)
    cases = sorted(f[:-2] for f in os.listdir(CASES) if f.endswith('.m'))
    if args.only:
        keep = set(args.only.split(','))
        cases = [c for c in cases if c in keep]
    files = helper_files()
    jobs = []
    for c in cases:
        wrapped = wrap_sections(open(os.path.join(CASES, c + '.m'), encoding='utf-8').read())
        sname = 'cfrun_' + c
        with open(os.path.join(BUILD, sname + '.m'), 'w', encoding='utf-8') as fh:
            fh.write(wrapped)
        jobs.append({'engine': 'octave', 'name': c, 'script': sname, 'octave': octave})
        jobs.append({'engine': 'web', 'name': c, 'src': wrapped, 'files': files})
    ex_names = [] if args.no_examples else example_jobs(octave)
    ex_jobs = []
    for e in ex_names:
        ex_jobs.append({'engine': 'octave', 'name': e, 'octave': octave})
        ex_jobs.append({'engine': 'web', 'name': e})
    raw = {}
    with multiprocessing.Pool(args.j, maxtasksperchild=1) as pool:
        r1 = pool.map_async(run_job, jobs, chunksize=1)
        r2 = pool.map_async(run_ex_job, ex_jobs, chunksize=1) if ex_jobs else None
        for eng, name, out, dt in r1.get():
            raw[(eng, name)] = (out, dt)
        ex_raw = {}
        if r2 is not None:
            for eng, name, out, dt in r2.get():
                ex_raw[(eng, name)] = (out, dt)
    triage_path = os.path.join(HERE, 'triage.json')
    triage = json.load(open(triage_path, encoding='utf-8')) if os.path.exists(triage_path) else {}
    triage = {k: v for k, v in triage.items() if not k.startswith('_')}

    result = {'octave_version': ver, 'cases': {}, 'totals': {}}
    T = dict(tags=0, match=0, mismatch=0, octave_diff=0, needs_review=0, only_octave=0, only_web=0)
    for c in cases:
        oo, wo = raw[('octave', c)][0], raw[('web', c)][0]
        to, eo, order_o, fo = parse(oo)
        tw, ew, order_w, fw = parse(wo)
        rec = dict(match=0, mismatch=[], octave_diff=[], needs_review=[], only_octave=[], only_web=[],
                   errors_octave=eo, errors_web=ew, fatal_octave=fo, fatal_web=fw,
                   time_octave=round(raw[('octave', c)][1], 1), time_web=round(raw[('web', c)][1], 1))
        keys = order_o + [k for k in order_w if k not in to]
        for k in keys:
            T['tags'] += 1
            tri = triage.get('%s:%s' % (c, k))
            status = tri['status'] if tri else None
            if k in to and k in tw:
                ok, why = compare(k, to[k], tw[k])
                if ok:
                    rec['match'] += 1; T['match'] += 1
                    continue
                item = dict(tag=k, why=why, octave=list(to[k]), web=list(tw[k]))
            else:
                item = dict(tag=k, octave=list(to[k]) if k in to else None, web=list(tw[k]) if k in tw else None)
            pin = tri.get('web') if tri else None
            if status in ('octave_diff', 'needs_review') and pin is not None and \
                    (k not in tw or not compare(k, tuple(pin), tw[k])[0]):
                # gia tri Web da ghim trong triage.json thay doi -> coi la lech (bat hoi quy)
                item['why'] = 'web khac gia tri da ghim %s' % (pin,)
                rec['mismatch'].append(item); T['mismatch'] += 1
            elif status in ('octave_diff', 'needs_review'):
                item['note'] = tri.get('note', '')
                rec[status].append(item); T[status] += 1
            elif k in to and k in tw:
                rec['mismatch'].append(item); T['mismatch'] += 1
            elif k in to:
                rec['only_octave'].append(item); T['only_octave'] += 1
            else:
                rec['only_web'].append(item); T['only_web'] += 1
        result['cases'][c] = rec
    result['totals'] = T

    # examples
    ex_res = {}
    for e in ex_names:
        o, w = ex_raw[('ex-octave', e)][0], ex_raw[('ex-web', e)][0]
        nm, diffs, only = compare_example(o, w)
        oerr = ''
        for ln in o.split('\n'):
            ln = ln.replace('[STDERR]', '')
            if ln.strip().startswith('error:') and 'called from' not in ln and not oerr:
                oerr = ln.strip()[:200]
        werr = ''
        for ln in w.split('\n'):
            if ln.startswith('[ERR]') and not werr:
                werr = ln[5:200]
        ex_res[e] = dict(matched=nm, diffs=diffs, only_one_side=only,
                         octave_error=oerr, web_error=werr,
                         n_octave=len(numeric_lines(o)), n_web=len(numeric_lines(w)))
    result['examples'] = ex_res
    result['elapsed_s'] = round(time.time() - t_start, 1)
    json.dump(result, open(os.path.join(HERE, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(result)
    compared = T['match'] + T['mismatch']
    print('Octave %s | tags %d | khop %d | lech %d | octave_diff %d | needs_review %d | chi Octave %d | chi Web %d | %.0fs' % (
        ver, T['tags'], T['match'], T['mismatch'], T['octave_diff'], T['needs_review'],
        T['only_octave'], T['only_web'], result['elapsed_s']))
    if compared:
        print('Ty le khop (trong cac tag duoc so): %.1f%%' % (100.0 * T['match'] / compared))


def fmtv(v):
    if v is None:
        return '(khong co)'
    s = '%s %s: %s' % (v[0], v[1], v[2])
    return s if len(s) < 220 else s[:220] + '...'


def write_md(R):
    T = R['totals']
    L = ['# Bao cao doi chieu MATLAB Web vs GNU Octave', '',
         '- Octave: %s' % R['octave_version'],
         '- So tep case: %d; tong tag: %d; thoi gian: %.0f s' % (len(R['cases']), T['tags'], R['elapsed_s']),
         '- Khop: %d; lech chua phan loai: %d; Octave khac MATLAB (loai khoi phep so): %d; NEEDS_REVIEW: %d; chi co o Octave: %d; chi co o Web: %d' % (
             T['match'], T['mismatch'], T['octave_diff'], T['needs_review'], T['only_octave'], T['only_web']),
         '- Ty le khop tren cac tag duoc so (khop / (khop + lech)): %s' % (
             '%.1f%%' % (100.0 * T['match'] / (T['match'] + T['mismatch'])) if T['match'] + T['mismatch'] else '-'),
         '', '## Theo chu de', '',
         '| Case | Khop | Lech | Octave diff | NEEDS_REVIEW | Chi Octave | Chi Web | t Octave (s) | t Web (s) |',
         '|---|---|---|---|---|---|---|---|---|']
    for c, r in R['cases'].items():
        L.append('| %s | %d | %d | %d | %d | %d | %d | %s | %s |' % (
            c, r['match'], len(r['mismatch']), len(r['octave_diff']), len(r['needs_review']),
            len(r['only_octave']), len(r['only_web']), r['time_octave'], r['time_web']))
    L += ['', '## Lech chua phan loai', '']
    any_ = False
    for c, r in R['cases'].items():
        for it in r['mismatch']:
            any_ = True
            L.append('- `%s:%s` (%s)' % (c, it['tag'], it.get('why', '')))
            L.append('  - Octave: `%s`' % fmtv(it['octave']))
            L.append('  - Web: `%s`' % fmtv(it['web']))
    if not any_:
        L.append('(khong co)')
    L += ['', '## Tag chi co o mot ben (loi chay)', '']
    any_ = False
    for c, r in R['cases'].items():
        for it in r['only_octave'] + r['only_web']:
            any_ = True
            side = 'chi Octave' if it['web'] is None else 'chi Web'
            L.append('- `%s:%s` (%s): Octave `%s` | Web `%s`' % (c, it['tag'], side, fmtv(it['octave']), fmtv(it['web'])))
        if r['errors_octave'] or r['errors_web'] or r['fatal_octave'] or r['fatal_web']:
            any_ = True
        for e in r['errors_octave']:
            L.append('  - loi Octave, %s/section `%s`: `%s` %s' % (c, e['section'], e['id'], e['msg'][:200]))
        for e in r['errors_web']:
            L.append('  - loi Web, %s/section `%s`: `%s` %s' % (c, e['section'], e['id'], e['msg'][:200]))
        if r['fatal_octave']:
            L.append('  - loi nghiem trong Octave %s: %s' % (c, r['fatal_octave']))
        if r['fatal_web']:
            L.append('  - loi nghiem trong Web %s: %s' % (c, r['fatal_web']))
    if not any_:
        L.append('(khong co)')
    for key, title in (('needs_review', 'NEEDS_REVIEW (khong sua)'),
                       ('octave_diff', 'Octave khac MATLAB (loai khoi phep so; xem KNOWN_OCTAVE_DIFFS.md)')):
        L += ['', '## ' + title, '']
        any_ = False
        for c, r in R['cases'].items():
            for it in r[key]:
                any_ = True
                L.append('- `%s:%s`: %s' % (c, it['tag'], it.get('note', '')))
                L.append('  - Octave: `%s` | Web: `%s`' % (fmtv(it['octave']), fmtv(it['web'])))
        if not any_:
            L.append('(khong co)')
    if R.get('examples'):
        L += ['', '## Vi du examples/*.m', '',
              'So cac dong in ra co nhan chu va so (fprintf), ghep theo khuon chu (so thay bang #), lay lan in cuoi;',
              'sai so tuong doi 1e-4. Chi ghi lai khac biet, khong sua vi du. Bo qua tep can input, dynare, classdef.', '',
              '| Vi du | Dong khop | Dong khac | Khuon chi o mot ben | Loi Octave | Loi Web |', '|---|---|---|---|---|---|']
        for e, x in R['examples'].items():
            L.append('| %s | %d | %d | %d | %s | %s |' % (e, x['matched'], len(x['diffs']), x['only_one_side'],
                     x['octave_error'].replace('|', '/') or '-', x['web_error'].replace('|', '/') or '-'))
        L.append('')
        for e, x in R['examples'].items():
            for d in x['diffs'][:8]:
                L.append('- `%s`: %s' % (e, d))
    open(os.path.join(HERE, 'report.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    multiprocessing.freeze_support()
    main()
