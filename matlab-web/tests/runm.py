"""Run MATLAB code through transpiler (node) + runtime (CPython). Usage: python runm.py file.m [--py]"""
import sys, os, json, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'py'))
import importlib.util
from build import source
_mod = None
def runtime():
    global _mod
    if _mod is None:
        spec = importlib.util.spec_from_loader('mlrt_all', loader=None)
        m = importlib.util.module_from_spec(spec)
        exec(compile(source(), 'mlrt_all', 'exec'), m.__dict__)
        _mod = m
        m.anon_hook_setup(lambda s: translate(s, 'anon', 'anon')['code'])
        def tr_cmd(s, known):
            t = translate(s, '', 'command')
            if not t['ok']: raise Exception(t['error'])
            return t['code']
        m.eval_hook_setup(tr_cmd)
    return _mod

def translate(src, name='script', mode='script'):
    with tempfile.NamedTemporaryFile('w', suffix='.m', delete=False) as f:
        f.write(src); p = f.name
    out = subprocess.run(['node', os.path.join(HERE, 'm2py.js'), p, name, mode], capture_output=True, text=True)
    os.unlink(p)
    return json.loads(out.stdout)

def run(src, name='script', show_py=False, fresh=False):
    R = runtime()
    if fresh:
        R._BASE.clear()
    buf = []
    figs = []
    def emit(stream, text):
        if stream == 'figs': figs.append(json.loads(text)); return
        if stream == 'out': buf.append(text)
        elif stream == 'warn': buf.append('[W]' + text)
        elif stream == 'err': buf.append('[E]' + text)
        else: buf.append('[%s]%s' % (stream, text))
    R._EMIT[0] = emit
    t = translate(src, name)
    if not t['ok']:
        return 'SYNTAX: %s (line %s col %s)\n%s' % (t['error'], t.get('line'), t.get('col'), t.get('stack', '')), figs
    if show_py:
        print(t['code'])
    ok, err = R.run_python(t['code'])
    if not ok:
        buf.append('[ERR]' + err)
    return ''.join(buf), figs

if __name__ == '__main__':
    src = open(sys.argv[1]).read()
    out, figs = run(src, os.path.splitext(os.path.basename(sys.argv[1]))[0], '--py' in sys.argv)
    print(out)
    if figs: print('[figs]', len(figs), 'payloads')
