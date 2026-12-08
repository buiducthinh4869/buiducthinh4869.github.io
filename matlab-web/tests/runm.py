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

def translate(src, name='script', mode='script', folder=''):
    with tempfile.NamedTemporaryFile('w', suffix='.m', delete=False) as f:
        f.write(src); p = f.name
    out = subprocess.run(['node', os.path.join(HERE, 'm2py.js'), p, name, mode, '[]', folder], capture_output=True, text=True)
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


def run_project(files, main_src, name='main'):
    """files: {'dir/sub/f.m': src, 'data/x.csv': text}; defines functions per folder like the web worker"""
    R = runtime()
    R.reset_definitions()
    dirs = set()
    for p in files:
        parts = p.split('/')
        for k in range(1, len(parts)):
            dirs.add('/'.join(parts[:k]))
    R.set_folders_json(json.dumps(sorted(dirs)))
    import base64
    for p, src in files.items():
        if not p.endswith('.m'):
            R.fs_put(p, base64.b64encode(src.encode()).decode())
            continue
        folder, _, fn = p.rpartition('/')
        t = translate(src, fn[:-2], 'lib', folder)
        ok, err = R.run_python(t['code'])
        assert ok, err
    return run(main_src, name)
