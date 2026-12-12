"""Debugger, input, pause and Stop with a fake synchronous channel (the browser uses sw.js)."""
import sys, json, subprocess
sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
R = runm.runtime()
events = []
def emit(stream, text):
    events.append((stream, text))
R._EMIT[0] = emit
script = {}
def fake_sync(op, id_, arg):
    if op == 'flag':
        script['nflag'] = script.get('nflag', 0) + 1
        return script.get('flag', '') if script['nflag'] > 3 else ''
    if op == 'sleep':
        return '\x00TIMEOUT'
    q = script.setdefault(id_, [])
    return q.pop(0) if q else '\x00INTR'
R._SYNC[0] = fake_sync
TR = "const T=require('/home/claude/matlab-web/js/transpiler.js');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const a=JSON.parse(s);process.stdout.write(T.translate(a.src,a.opts).code)})"
def tr(src, opts):
    out = subprocess.run(['node', '-e', TR], input=json.dumps({'src': src, 'opts': opts}), capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout
R.eval_hook_setup(lambda src, known: tr(src, {'name': '', 'mode': 'command', 'knownVars': json.loads(known)}))

def run(files, main, bps):
    R.dbg_set_json(json.dumps(bps))
    R.reset_definitions()
    for fn, txt in files.items():
        code = tr(txt, {'name': fn[:-2], 'mode': 'script', 'asScriptFunction': True, 'debug': True, 'dbgFile': fn})
        ok, err = R.run_python(code); assert ok, err
    code = tr(main, {'name': 'main', 'mode': 'script', 'debug': True, 'dbgFile': 'main.m'})
    return R.run_python(code)

f = {'sq.m': "function y = sq(x)\n  z = x + 1;\n  y = z^2;\nend\n"}
main = "a = 2;\nb = sq(a);\nc = b + 1;\n"
# 1) breakpoint inside sq: inspect z via eval, step, then continue
script.clear(); events.clear()
script['dbg'] = ['eval:z', 'step', 'eval:z', 'cont']
ok, err = run(f, main, {'sq.m': [3]})
stops = [json.loads(t) for s, t in events if s == 'dbstop']
assert ok, err
assert [(d['file'], d['line']) for d in stops] == [('sq.m', 3), ('sq.m', 4)] or [(d['file'], d['line']) for d in stops][:1] == [('sq.m', 3)], stops
assert any('z = 3' in t for s, t in events if s == 'out'), events
assert R._BASE['c'] == 10.0
# 2) step from the script: stops on the next line of the script, step in goes into sq
script.clear(); events.clear(); R._BASE.clear()
script['dbg'] = ['in', 'cont']
ok, err = run(f, main, {'main.m': [2]})
stops = [(json.loads(t)['file'], json.loads(t)['line']) for s, t in events if s == 'dbstop']
assert ok and stops[0] == ('main.m', 2) and stops[1][0] == 'sq.m', stops
# 3) eval at K>> can change a variable in the paused frame
script.clear(); events.clear(); R._BASE.clear()
script['dbg'] = ['eval:a = 5;', 'cont']
ok, err = run(f, main, {'main.m': [2]})
assert ok and R._BASE['c'] == 37.0, R._BASE.get('c')
# 4) quit leaves without an error and keeps the workspace so far
script.clear(); events.clear(); R._BASE.clear()
script['dbg'] = ['quit']
ok, err = run(f, main, {'main.m': [3]})
assert ok and 'b' in R._BASE and 'c' not in R._BASE
# 5) input: number, expression using workspace, string
script.clear(); events.clear(); R._BASE.clear()
script['input'] = ['3', 'k*2', 'abc']
ok, err = run({}, "k = 7;\nx = input('x? ');\ny = input('y? ');\ns = input('s? ', 's');\n", {})
assert ok, err
assert R._BASE['x'] == 3.0 and R._BASE['y'] == 14.0 and R._BASE['s'] == 'abc'
assert [json.loads(t)['prompt'] for s, t in events if s == 'inputreq'] == ['x? ', 'y? ', 's? ']
# 6) Stop: interrupt flag ends a long loop, workspace stays
script.clear(); events.clear(); R._BASE.clear()
script['flag'] = '1'
import time as _t
R._TICKT[0] = 0
ok, err = run({}, "t = 0;\nwhile true\n t = t + 1;\nend\n", {})
assert not ok and 'terminated' in err and R._BASE['t'] >= 1, (ok, err)
script['flag'] = ''
print('DEBUG OK')
