"""Conditional breakpoints, dbstop if error, call stack (dbup/frame), dbstack."""
import sys, json
sys.path.insert(0, '/home/claude/matlab-web/tests')
import debug_test as D
R = D.R
f = {'g.m': "function y = g(x)\n  s = 0;\n  for k = 1:x\n    s = s + k;\n  end\n  y = s / (x - 3);\n  if x == 5, error('my:id', 'bad x %d', x); end\nend\n"}
# 1) conditional breakpoint: stops only when k == 4
D.events.clear(); D.script.clear(); R._BASE.clear()
D.script['dbg'] = ['eval:disp(k)', 'cont']
ok, err = D.run(f, "r = g(6);\n", {'g.m': [[4, 'k == 4']]})
stops = [json.loads(t) for s, t in D.events if s == 'dbstop']
assert ok and len(stops) == 1 and stops[0]['line'] == 4, (ok, err, stops)
assert any(t.strip() == '4' for s, t in D.events if s == 'out'), D.events
# 2) dbstop if error: pause in g at line 7 with its variables, stack g <- main, dbup sees r0
D.events.clear(); D.script.clear(); R._BASE.clear()
D.script['dbg'] = ['eval:disp(s)', 'up', 'eval:disp(r0)', 'frame:0', 'eval:dbstack', 'cont']
ok, err = D.run(f, "r0 = 11;\nr = g(5);\n", {'\u0000iferr': [1]})
stops = [json.loads(t) for s, t in D.events if s == 'dbstop']
assert not ok and 'bad x 5' in err, (ok, err)
assert len(stops) == 1 and stops[0]['reason'] == 'error' and stops[0]['line'] == 7 and stops[0]['file'] == 'g.m', stops
assert [x['fn'] for x in stops[0]['stack']] == ['g', 'main'] and stops[0]['stack'][1]['line'] == 2, stops[0]['stack']
outs = [t.strip() for s, t in D.events if s == 'out']
assert '15' in outs and '11' in outs, outs
frames = [json.loads(t) for s, t in D.events if s == 'dbframe']
assert frames[0]['fn'] == 'main' and frames[0]['line'] == 2 and frames[1]['fn'] == 'g', frames
assert any('In g (line 7)' in t for s, t in D.events if s == 'out'), D.events
# 3) errors caught by try/catch do not stop
D.events.clear(); D.script.clear(); R._BASE.clear()
ok, err = D.run(f, "try\n  g(5);\ncatch e\n  m = e.message;\nend\n", {'\u0000iferr': [1]})
assert ok and not [1 for s, t in D.events if s == 'dbstop'], (err, D.events)
# 4) a condition with an error stops and warns
D.events.clear(); D.script.clear(); R._BASE.clear()
D.script['dbg'] = ['cont']
ok, err = D.run(f, "r = g(4);\n", {'g.m': [[2, 'nosuchvar > 1']]})
assert ok and len([1 for s, t in D.events if s == 'dbstop']) == 1 and any('breakpoint condition' in t for s, t in D.events if s == 'warn')
print('DEBUG2 OK')
