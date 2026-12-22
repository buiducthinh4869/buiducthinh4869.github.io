#!/usr/bin/env python3
"""Regression tests against published numbers. Usage: python3 tests/reference.py [folder with auto.dta, card.dta]
Missing datasets are downloaded from GitHub (scunning1975/mixtape). Sources: Stata manuals (R, TE) examples; Card (1995) as
reported in textbooks; rdrobust documentation. Every expected value is a printed number, compared at its printed precision."""
import math
import os
import sys
import tempfile
import urllib.request

import matplotlib
matplotlib.use('Agg')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'py'))
from stata import Interp  # noqa: E402

EX = os.path.join(HERE, '..', 'examples', 'data')
WD = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
for f in ('auto.dta', 'card.dta'):
    if not os.path.exists(os.path.join(WD, f)):
        urllib.request.urlretrieve('https://raw.githubusercontent.com/scunning1975/mixtape/master/' + f, os.path.join(WD, f))

# (source, commands, [(expression, printed value)])
T = [
    ('[R] summarize', 'use auto, clear\nsummarize mpg weight\n', [('r(mean)', '3019.459'), ('r(sd)', '777.1936')]),
    ('[R] ttest-type output', 'use auto, clear\nttest price, by(foreign)', [('r(t)', '-.4139'), ('r(p)', '.6802')]),
    ('[R] regress ex. 1', 'use auto, clear\nregress mpg weight foreign', [('_b[weight]', '-.0065879'), ('_se[weight]', '.0006371'), ('_b[foreign]', '-1.650029'), ('_se[foreign]', '1.075994'), ('_b[_cons]', '41.6797'), ('e(r2)', '.6627')]),
    ('[R] logit ex. 1', 'use auto, clear\nlogit foreign weight mpg', [('_b[weight]', '-.0039067'), ('_se[weight]', '.0010116'), ('_b[mpg]', '-.1685869'), ('_se[mpg]', '.0919175'), ('_b[_cons]', '13.70837'), ('_se[_cons]', '4.518709'), ('e(ll)', '-27.175156')]),
    ('[R] probit ex. 1', 'use auto, clear\nprobit foreign weight mpg', [('_b[weight]', '-.0023355'), ('_se[weight]', '.0005661'), ('_b[mpg]', '-.1039503'), ('_se[mpg]', '.0515689'), ('_b[_cons]', '8.275464'), ('_se[_cons]', '2.554142'), ('e(ll)', '-26.844189')]),
    ('[R] glm vs probit', 'use auto, clear\nglm foreign weight mpg, family(binomial) link(probit)', [('_b[weight]', '-.0023355'), ('_se[mpg]', '.0515689')]),
    ('[R] qreg ex. 1', 'use auto, clear\nqreg price weight length foreign', [('_b[weight]', '3.933588'), ('_se[weight]', '1.328718'), ('_b[length]', '-41.25191'), ('_se[length]', '45.46469'), ('_b[foreign]', '3377.771'), ('_se[foreign]', '885.4198'), ('_b[_cons]', '344.6489'), ('_se[_cons]', '5182.394')]),
    ('[R] sureg ex. 1', 'use auto, clear\nsureg (price foreign mpg displ) (weight foreign length), corr', [('[price]_b[foreign]', '3058.25'), ('[price]_se[foreign]', '685.7357'), ('[price]_b[mpg]', '-104.9591'), ('[weight]_b[length]', '30.94905'), ('[weight]_se[length]', '1.539895'), ('r(chi2)', '7.984')]),
    ('[TE] teffects ra', 'use cattaneo2, clear\nteffects ra (bweight prenatal1 mmarried mage fbaby) (mbsmoke)', [('el(e(b),1,1)', '-239.6392'), ('sqrt(el(e(V),1,1))', '23.82402'), ('el(e(b),1,2)', '3403.242'), ('sqrt(el(e(V),2,2))', '9.525207')]),
    ('[TE] teffects ipw', 'use cattaneo2, clear\nteffects ipw (bweight) (mbsmoke mmarried c.mage##c.mage fbaby medu, probit)', [('el(e(b),1,1)', '-230.6886'), ('sqrt(el(e(V),1,1))', '25.81524')]),
    ('[TE] teffects ipwra', 'use cattaneo2, clear\nteffects ipwra (bweight prenatal1 mmarried mage fbaby) (mbsmoke mmarried c.mage##c.mage fbaby medu, probit)', [('el(e(b),1,1)', '-229.9671'), ('sqrt(el(e(V),1,1))', '26.62668')]),
    ('[TE] teffects aipw', 'use cattaneo2, clear\nteffects aipw (bweight prenatal1 mmarried mage fbaby) (mbsmoke mmarried c.mage##c.mage fbaby medu, probit)', [('el(e(b),1,1)', '-230.9892'), ('sqrt(el(e(V),1,1))', '26.21056')]),
    ('Card (1995), 2SLS', 'use card, clear\nivregress 2sls lwage (educ=nearc4) exper expersq black smsa south smsa66 reg662-reg669, small', [('_b[educ]', '.1315'), ('_se[educ]', '.0550')]),
    ('Senate RDD (rdrobust documentation)', 'use rdrobust_senate, clear\nrdrobust vote margin', [('e(tau_cl)', '7.414'), ('e(se_tau_cl)', '1.459')]),
    ('mt64 generator', 'clear\nset seed 12345\nset obs 3\ngen double u=runiform()', [('u[1]', '.3576297'), ('u[2]', '.4004426'), ('u[3]', '.6893833')]),
    # internal consistency: the same quantity from two routes
    ('areg = xtreg fe = reghdfe', 'use auto, clear\nxtset rep78\nqui xtreg price mpg, fe\nscalar b1=_b[mpg]\nscalar s1=_se[mpg]\nqui reghdfe price mpg, absorb(rep78)\nscalar b2=_b[mpg]-b1\nscalar s2=_se[mpg]-s1\nqui areg price mpg, absorb(rep78)\nscalar b3=_b[mpg]-b1', [('b2', '0.000000'), ('s2', '0.000000'), ('b3', '0.000000')]),
    ('sem = OLS coefficients', 'use auto, clear\nqui regress mpg turn trunk\nscalar b=_b[turn]\nqui sem (mpg <- turn trunk)\nscalar d=el(e(b),1,1)-b', [('d', '0.000000')]),
    ('poisson = glm', 'use auto, clear\nqui poisson rep78 mpg\nscalar b=_b[mpg]\nqui glm rep78 mpg, family(poisson)\nscalar d=_b[mpg]-b', [('d', '0.000000')]),
]


def close(v, txt):
    dec = len(txt.split('.')[1]) if '.' in txt else 0
    return abs(v - float(txt)) <= 0.51 * 10 ** -dec


def main():
    for f in os.listdir(EX):
        p = os.path.join(WD, f)
        if not os.path.exists(p):
            with open(os.path.join(EX, f), 'rb') as a, open(p, 'wb') as b:
                b.write(a.read())
    bad = n = 0
    for name, src, chk in T:
        ip = Interp(workdir=WD)
        rc = ip.run(src)
        if rc:
            print('FAIL', name, 'rc =', rc, ip.out.text().strip().split('\n')[-2:])
            bad += 1
            continue
        for ex, want in chk:
            n += 1
            try:
                v = float(ip.eval_scalar(ex))
            except Exception as e:  # noqa: BLE001
                v = math.nan
                print('    ', ex, repr(e))
            if not close(v, want):
                bad += 1
                print(f'FAIL {name}: {ex} = {v:.8g}, published {want}')
    print(f'{n} published numbers checked, {bad} differences')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
