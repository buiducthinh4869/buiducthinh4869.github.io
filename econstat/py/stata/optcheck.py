"""Reject options a command does not know, instead of ignoring them silently."""
import re

from .errors import StataError
from .syntax import Options

# display / maximisation options that never change an estimate
COSMETIC = ['nolog', 'log', 'noheader', 'notable', 'nofootnote', 'noomitted', 'vsquish', 'noemptycells', 'baselevels', 'allbaselevels',
            'nofvlabel', 'fvwrap', 'fvwrapon', 'nolstretch', 'coeflegend', 'cformat', 'pformat', 'sformat', 'iterate', 'tolerance',
            'ltolerance', 'nrtolerance', 'gtolerance', 'technique', 'difficult', 'trace', 'showstep', 'showtolerance', 'level', 'nocnsreport',
            'notrim', 'verbose', 'nodots', 'dots', 'noisily', 'nowarn', 'nowarnings', 'compact', 'poolsize', 'nosample', 'collinear',
            'selegend', 'neq', 'version', 'timeit', 'keepsingletons', 'showbaselevels', 'nonotes', 'nolegend', 'nolabel', 'title']
# valid options that need no action here (already the behaviour, or presentation only)
EXTRA = {'webuse': 'clear', 'sysuse': 'clear', 'use': 'clear nolabel', 'save': 'replace orphans emptyok all', 'merge': 'nogenerate noreport nolabel nonotes force sorted',
         'append': 'nolabel nonotes force', 'import': 'clear', 'insheet': 'clear', 'export': 'replace', 'outsheet': 'replace', 'collapse': 'fast cw',
         'summarize': 'separator format detail meanonly', 'tabulate': 'nofreq plot sort means standard freq obs nomeans nostandard noobs wrap V all exact nokey', 'describe': 'short simple fullnames numbers',
         'list': 'abbreviate separator divider table header noheader compress nocompress fast labvar string constant mean sum n linesize',
         'sort': 'stable', 'preserve': 'changed', 'restore': 'not preserve', 'xtset': 'noquery', 'tsset': 'noquery', 'browse': 'nolabel',
         'codebook': 'compact notes mv tabulate all header', 'reshape': 'string favor atwl', 'encode': 'noextend', 'egen': 'missing head trim', 'pwcompare': 'effects groups cieffects pveffects mcompare', 'contrast': 'effects mcompare nowald noatlevels',
         'xtreg': 're fe be mle pa sa theta small', 'regress': 'depname tsscons mse1 plus', 'predict': 'equation nooffset dynamic rmse states smethod structural', 'matlist': 'format names nonames border rowtitle title twidth cspec rspec lines left showcoleq underscore nodotz tindent colorcoleq', 'matrix': 'format nohalf noheader nonames title names nodotz', 'compress': 'nocoalesce',
         'xtsum': 'i', 'xtdescribe': 'patterns width', 'recode': 'test', 'order': 'first', 'isid': 'missok sort', 'levelsof': 'hexadecimal',
         'expand': 'generate', 'contract': 'zero', 'duplicates': 'force', 'destring': 'percent dpcomma float', 'stack': 'clear wide', 'joinby': 'nolabel nonotes', 'cross': 'nolabel', 'xpose': 'clear format', 'saveold': 'version all', 'sampsi': 'nocontinuity onesample', 'power': 'table notable parallel', 'tostring': 'force', 'cluster': 'keepcenters', 'table': 'nototals zerocounts'}
SPEC = {}
SHOW = {}
_tables = {}


def _load():
    if SPEC:
        return
    try:
        from .optspec import SPEC as S, SHOW as W
        SPEC.update(S)
        SHOW.update(W)
    except ImportError:
        from .optscan import scan
        a, b = scan()
        SPEC.update(a)
        SHOW.update(b)


def check(ip, full, fn, rest, k, by):
    """Raise r(198) for an unknown option. Returns a callable when vce(bootstrap|jackknife) must be handled by the prefix."""
    _load()
    opts = Options(rest[k + 1:])
    known = SPEC.get(full)
    v = opts.get('vce')
    if v:
        kind = v.strip().split(',')[0].split()[0].lower() if v.strip() else ''
        ext = known and ('hc3' in known or 'jackknife' in known)
        if (len(kind) >= 4 and 'bootstrap'.startswith(kind)) or (len(kind) >= 4 and 'jackknife'.startswith(kind) and not ext):
            if full in ('csdid', 'sdid', 'ritest'):
                return None
            from .resample import vce_prefix
            return lambda: vce_prefix(ip, full, rest, k, v, by)
    if known is None:
        return None
    extra = EXTRA.get(full, '').split()
    for name, _ in opts.items:
        if not name or not re.match(r'^[A-Za-z_]', name):
            continue
        if name in known or any(c.startswith(name) for c in COSMETIC if len(name) >= min(3, len(c))):
            continue
        if any(q.startswith(name) for q in known) or any(q.startswith(name) for q in extra):
            continue
        raise StataError(f'option {name} not allowed\n(or not supported by EconStat for {full}; nothing was estimated)', 198)
    return None
