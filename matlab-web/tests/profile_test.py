"""Profiler: profile on / viewer / info with the line hooks."""
import sys, json
sys.path.insert(0, '/home/claude/matlab-web/tests')
import debug_test as D   # reuses its runtime and translator (and runs its own checks first)
R = D.R
D.events.clear(); D.script.clear()
f = {'slow.m': "function s = slow(n)\n  s = 0;\n  for k = 1:n\n    s = s + sqrt(k);\n  end\nend\n"}
main = "profile on\nx = 0;\nfor i = 1:30\n  x = x + slow(200);\nend\nprofile off\np = profile('info');\nprofile viewer\n"
R._FS['main.m'] = main.encode(); R._FS['slow.m'] = f['slow.m'].encode()
ok, err = D.run(f, main, {})
assert ok, err
out = ''.join(t for s, t in D.events)
assert 'Profile Summary' in out and 'slow.m : 4' in out, out
ft = R._PROF['funcs']; assert 'slow' in ft and R._PROF['calls'].get('slow') == 30, (ft, R._PROF['calls'])
top = max(R._PROF['lines'].items(), key=lambda kv: kv[1][0])[0]
assert top[0] == 'slow.m' and top[1] in (3, 4), top
assert R._PROF['lines'][('slow.m', 4, 'slow')][1] == 30 * 200
print('PROFILE OK')
