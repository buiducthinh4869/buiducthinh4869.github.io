"""econlab_local.py: origin and access-code checks, path safety, write-through into subfolders, run/poll."""
import os, sys, json, time, subprocess, tempfile, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'py')); from build import source
home = tempfile.mkdtemp(); data = tempfile.mkdtemp()
os.makedirs(os.path.join(data, 'sub')); open(os.path.join(data, 'a.csv'), 'w').write('1,2\n')
env = dict(os.environ, HOME=home, USERPROFILE=home)
port = 8790 + os.getpid() % 100
p = subprocess.Popen([sys.executable, os.path.join(ROOT, 'local', 'econlab_local.py'), '--dir', data, '--port', str(port)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
try:
    time.sleep(1.5)
    tok = open(os.path.join(home, '.econlab_token')).read().strip()
    def req(path, body=None, origin='http://127.0.0.1:8800', token=tok):
        h = {'Content-Type': 'application/json'}
        if origin: h['Origin'] = origin
        if token is not None: h['X-EconLab-Token'] = token
        r = urllib.request.Request('http://127.0.0.1:%d%s' % (port, path), data=None if body is None else json.dumps(body).encode(), headers=h)
        try:
            with urllib.request.urlopen(r) as f: return f.status, json.loads(f.read() or b'null') if 'json' in f.headers.get('Content-Type', '') else f.read().decode()
        except urllib.error.HTTPError as e: return e.code, None
    assert req('/ping', origin='https://evil.example')[0] == 403
    assert req('/ping', origin=None)[0] == 403
    assert req('/ping', origin='null')[0] == 403
    assert req('/ping', origin='http://localhost.evil.com')[0] == 403
    st, j = req('/ping', token='')
    assert st == 200 and j['auth'] is False and j['dir'] == ''
    assert req('/init', {'src': 'x=1'}, token='bad')[0] == 401
    st, j = req('/init', {'src': source()}); assert st == 200 and j['ok'], j
    def run(code):
        assert req('/run', {'code': code})[0] == 200
        ev = []
        while True:
            st, j = req('/poll'); ev += j['events']
            if j['done']: return j['result'], ''.join(e.get('x', '') for e in ev if e['t'] == 'emit')
    import shutil; node = shutil.which('node')
    def tr(m):
        out = subprocess.run([node, '-e', "const T=require(process.argv[1]);process.stdout.write(T.translate(process.argv[2],{name:'t',mode:'script'}).code)", os.path.join(ROOT, 'js', 'transpiler.js'), m], capture_output=True, text=True)
        return out.stdout
    res, out = run(tr("A = readmatrix('a.csv'); disp(sum(A)); writematrix([7 8], 'sub/a.csv'); writematrix(1, '../escape.csv')"))
    assert '3' in out, out
    assert open(os.path.join(data, 'a.csv')).read() == '1,2\n', 'root file overwritten'
    assert open(os.path.join(data, 'sub', 'a.csv')).read().strip() == '7,8'
    assert not os.path.exists(os.path.join(os.path.dirname(data), 'escape.csv'))
    st, j = req('/call', {'fn': 'var_json', 'args': ['A']}); assert st == 200
    assert req('/call', {'fn': '__import__', 'args': ['os']})[0] == 400
    print('LOCAL ENGINE OK')
finally:
    p.terminate()
