#!/usr/bin/env python3
"""Compare EconStat with a log made by real Stata.  With no arguments: tests/stata17.do against tests/stata17.log (Stata/MP 17).

1. In Stata:   log using mylog.log, text replace    then run your do-file, then   log close
2. Here:       python3 tests/compare_log.py mydofile.do mylog.log [data folder]

For every command echoed in both outputs (lines starting with ". ") each number printed by one side must also be printed by the
other, allowing one unit in the last printed digit. Differences are listed command by command.
tests/stata17_known.txt lists the commands whose differences are understood; only new differences make the test fail."""
import os
import re
import sys
import tempfile

import matplotlib
matplotlib.use('Agg')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'py'))
from stata import Interp  # noqa: E402

NUM = re.compile(r'(?<![\w.])-?(?:\d[\d,]*\.?\d*|\.\d+)(?:e[+-]?\d+)?(?![\w])')


SKIP = re.compile(r'^\s*(Iteration|Grid|Refining|Fitting|Huber|Biweight|Rescale|\(setting|\(switching|stage|note:|Warning)', re.I)


def blocks(txt):
    """[command, numbers printed after it] for every command; iteration logs, comments and the lines of { } blocks are left out."""
    out = []
    for ln in txt.replace('\r', '').split('\n'):
        if ln.startswith('. ') and ln[2:].strip():
            c = ln[2:].strip()
            out.append([None if c.startswith('*') or c == '}' or c.startswith(('log ', 'cd ')) else c, []])
        elif out and not SKIP.match(ln) and not (out[-1][0] or '').endswith('{'):
            out[-1][1] += NUM.findall(ln)
    return [b for b in out if b[0]]


def tol(t):
    t = t.replace(',', '').lower()
    m, _, e = t.partition('e')
    return 10.0 ** (int(e or 0) - (len(m.split('.')[1]) if '.' in m else 0))


def near(x, L):
    """is x printed in L, allowing for another number of digits?"""
    a, s = float(x.replace(',', '')), tol(x)
    for y in L:
        b, t = float(y.replace(',', '')), tol(y)
        d = abs(a - b)
        if d <= 1.01 * min(s, t) or d <= 1.01 * max(s, t) and d <= 5e-4 * max(abs(a), abs(b)):
            return True
    return False


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    known = set()
    if len(sys.argv) < 3:
        if len(sys.argv) == 2:
            sys.exit(__doc__)
        do, log, wd = os.path.join(here, 'stata17.do'), os.path.join(here, 'stata17.log'), tempfile.mkdtemp()
        with open(os.path.join(here, 'stata17_known.txt'), encoding='utf-8') as f:
            known = {ln.rsplit('|', 1)[0].strip() for ln in f if ln.strip() and not ln.startswith('#')}
    else:
        do, log, wd = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.getcwd()
    with open(do, encoding='utf-8', errors='replace') as f:
        src = f.read()
    with open(log, encoding='utf-8', errors='replace') as f:
        ref = blocks(f.read())
    ip = Interp(workdir=wd)
    rc = ip.run(src)
    mine = blocks(ip.out.text())
    if rc:
        print(f'EconStat stopped with r({rc})')
    j = same = diff = missing = expected = 0
    for cmd, a in ref:
        k = next((i for i in range(j, len(mine)) if mine[i][0].split() == cmd.split()), None)
        if k is None:
            missing += 1
            print(f'MISSING  {cmd[:100]}')
            continue
        b, j = mine[k][1], k + 1
        u, v = [x for x in a if not near(x, b)], [y for y in b if not near(y, a)]
        short = cmd.replace('capture noisily ', '')
        if not u and not v:
            same += 1
        elif short in known:
            expected += 1
        else:
            diff += 1
            print(f'DIFF  {short[:100]}\n      only in Stata: {" ".join(u[:8])}\n      only here:     {" ".join(v[:8])}')
    print(f'\n{same} commands identical, {expected} with known differences, {diff} different, {missing} not reached')
    return 1 if diff or missing else 0


if __name__ == '__main__':
    sys.exit(main())
