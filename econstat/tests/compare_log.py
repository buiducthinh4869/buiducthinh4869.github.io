#!/usr/bin/env python3
"""Compare EconStat with a log made by real Stata.

1. In Stata:   log using mylog.log, text replace    then run your do-file, then   log close
2. Here:       python3 tests/compare_log.py mydofile.do mylog.log [data folder]

For every command echoed in both outputs (lines starting with ". ") the numbers that follow are compared in order,
allowing one unit in the last printed digit. Differences are listed command by command."""
import os
import re
import sys

import matplotlib
matplotlib.use('Agg')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'py'))
from stata import Interp  # noqa: E402

NUM = re.compile(r'(?<![\w.])-?(?:\d[\d,]*\.?\d*|\.\d+)(?:e[+-]?\d+)?(?![\w])')


def blocks(txt):
    out = []
    for ln in txt.replace('\r', '').split('\n'):
        if ln.startswith('. ') and ln[2:].strip() and not ln[2:].strip().startswith('*'):
            out.append([ln[2:].strip(), []])
        elif out:
            out[-1][1] += NUM.findall(ln)
    return out


def tol(t):
    t = t.replace(',', '').lower()
    m, _, e = t.partition('e')
    return 10.0 ** (int(e or 0) - (len(m.split('.')[1]) if '.' in m else 0))


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    wd = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.getcwd()
    with open(sys.argv[1], encoding='utf-8', errors='replace') as f:
        src = f.read()
    with open(sys.argv[2], encoding='utf-8', errors='replace') as f:
        ref = blocks(f.read())
    ip = Interp(workdir=wd)
    rc = ip.run(src)
    mine = blocks(ip.out.text())
    if rc:
        print(f'EconStat stopped with r({rc})')
    j = same = diff = missing = 0
    for cmd, a in ref:
        k = next((i for i in range(j, len(mine)) if ' '.join(mine[i][0].split()) == ' '.join(cmd.split())), None)
        if k is None:
            missing += 1
            continue
        b, j = mine[k][1], k + 1
        bad = [(x, y) for x, y in zip(a, b) if abs(float(x.replace(',', '')) - float(y.replace(',', ''))) > 1.01 * max(tol(x), tol(y))]
        if bad or len(a) != len(b):
            diff += 1
            print(f'DIFF  {cmd[:100]}\n      ' + (f'{len(a)} numbers in Stata, {len(b)} here; ' if len(a) != len(b) else '') + '; '.join(f'{x} vs {y}' for x, y in bad[:6]))
        else:
            same += 1
    print(f'\n{same} commands identical, {diff} different, {missing} not reached')
    return 1 if diff or missing else 0


if __name__ == '__main__':
    sys.exit(main())
