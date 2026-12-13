#!/usr/bin/env python3
"""EconLab local engine: runs EconLab code with the Python installed on this computer.

The EconLab page (https://buiducthinh4869.github.io/econlab/) sends the code here instead of
running it in the browser, so it uses native NumPy/SciPy, all the computer's memory, and
reads data files straight from a folder on this computer (no upload, no 4 GB browser limit).

Usage:
    pip install numpy scipy sympy pandas openpyxl
    python econlab_local.py [--dir FOLDER] [--port 8770]

Then in EconLab: HOME > Run on this computer. Files in FOLDER (default: the folder you start
this program from) can be read by name, e.g. readtable('big.csv'); files your code writes are
also saved there.

Safety: the engine listens on 127.0.0.1 only and accepts requests only from the EconLab page
(and from http://localhost / 127.0.0.1 for development). It runs code you send from that page
with your user's rights, exactly like running a script yourself. Stop it with Ctrl+C.
"""
import argparse, json, os, sys, threading, time, types, traceback, ctypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

VERSION = '1.1'
ALLOWED_ORIGINS = {'https://buiducthinh4869.github.io'}
DEV_PREFIXES = ('http://localhost', 'http://127.0.0.1')
CALLS = {'reset_definitions', 'set_folders_json', 'run_python', 'fs_put', 'fs_remove', 'var_json',
         'workspace_json', 'fs_dirty_json', 'base_names_json', 'dbg_set_json', 'profiling',
         'builtin_names_json', '_set_termw'}

ROOT = os.getcwd()
TOKEN = ''
M = None                    # runtime module
LOCK = threading.Lock()     # one call into the runtime at a time (the run thread holds RUN)
RUN = {'thread': None, 'done': True, 'result': None}
OUT = []                    # events for the page: {"t": "emit", "s": stream, "x": text} / {"t": "xlate", ...}
OUT_CV = threading.Condition()

# ------------------------------------------------------------------ sync channel (as sw.js)
MAILBOX, WAITING, FLAGS = {}, {}, {}
SYNC_CV = threading.Condition()

def _deliver(ident, msg):
    with SYNC_CV:
        if ident == '*':
            for k in list(WAITING):
                MAILBOX.setdefault(k, []).append(msg)
        else:
            MAILBOX.setdefault(ident, []).append(msg)
        SYNC_CV.notify_all()

def _wait(ident, timeout):
    end = time.time() + timeout
    with SYNC_CV:
        WAITING[ident] = True
        try:
            while True:
                box = MAILBOX.get(ident)
                if box:
                    return box.pop(0)
                if FLAGS.get('intr') == '1':
                    return '\u0000INTR'
                left = end - time.time()
                if left <= 0:
                    return '\u0000TIMEOUT'
                SYNC_CV.wait(min(left, 0.5))
        finally:
            WAITING.pop(ident, None)

def _flag(ident):
    with SYNC_CV:
        return FLAGS.pop(ident, '')

def sync_call(op, ident, arg):
    """the runtime's _SYNC[0]: input(), keyboard, pause, debugger, Stop"""
    if op == 'wait':
        while True:
            r = _wait(ident, 50)
            if r != '\u0000TIMEOUT':
                return r
    if op == 'sleep':
        r = _wait('sleep', max(0.0, float(arg or 0)) / 1000.0)
        return r
    if op == 'flag':
        return _flag(ident)
    return None

# ------------------------------------------------------------------ events to the page
OUT_CAP = 20000
def _push(ev):
    with OUT_CV:
        if len(OUT) >= OUT_CAP:          # nobody is reading (page closed): keep the newest output
            del OUT[:OUT_CAP // 2]
        OUT.append(ev)
        OUT_CV.notify_all()

def _emit(stream, text):
    _push({'t': 'emit', 's': stream, 'x': text})

_XL = [0]
def _ask_page(kind, payload):
    """ask the page's JavaScript transpiler (eval, str2func); blocks until it answers"""
    _XL[0] += 1
    ident = 'xl%d' % _XL[0]
    _push({'t': 'xlate', 'id': ident, 'k': kind, 'p': payload})
    r = sync_call('wait', ident, None)
    if r == '\u0000INTR':
        raise KeyboardInterrupt()
    j = json.loads(r)
    if not j.get('ok'):
        raise Exception(j.get('err') or 'translation failed')
    return j['code']

# ------------------------------------------------------------------ files on this computer
def _disk(name):
    if type(name) is not str or not name or '\x00' in name:
        return None
    p = os.path.normpath(os.path.join(ROOT, name.replace('\\', '/').lstrip('/')))
    if not (p == ROOT or p.startswith(os.path.join(ROOT, ''))):
        return None
    return p

def _make_fs(base_cls, old):
    class LocalFS(base_cls):
        """the runtime's file store, falling back to (and writing through to) the --dir folder"""
        __slots__ = ()
        def _disk_key(self, k):
            c = M._CWD[0] if hasattr(M, '_CWD') else ''
            for kk in ([c + '/' + k] if c else []) + [k]:
                p = _disk(kk)
                if p and os.path.isfile(p):
                    return p
            return None
        def __getitem__(self, k):
            try:
                return base_cls.__getitem__(self, k)
            except KeyError:
                p = self._disk_key(k)
                if p is None:
                    raise
                with open(p, 'rb') as f:
                    return f.read()
        def get(self, k, d=None):
            try:
                return self[k]
            except KeyError:
                return d
        def __contains__(self, k):
            return base_cls.__contains__(self, k) or self._disk_key(k) is not None
    fs = LocalFS()
    dict.update(fs, old)
    return fs

def load_runtime(src):
    global M
    m = types.ModuleType('mlrt_web')
    m.__file__ = '<econlab-runtime>'
    sys.modules['mlrt_web'] = m
    exec(compile(src, 'mlrt_web', 'exec'), m.__dict__)
    m._EMIT[0] = _emit
    if hasattr(m, '_ENGINE_KIND'):
        m._ENGINE_KIND[0] = 'native, on this computer'
    m._set_termw = lambda v: m._TERMW.__setitem__(0, int(v))
    if hasattr(m, '_SYNC'):
        m._SYNC[0] = sync_call
    m.eval_hook_setup(lambda s, known: _ask_page('eval', {'src': s, 'known': known}))
    m.anon_hook_setup(lambda s: _ask_page('anon', {'src': s}))
    if hasattr(m, '_FS'):
        m._FS = _make_fs(type(m._FS) if type(m._FS) is not dict else dict, m._FS)
    w0 = m._fs_write
    def _fs_write(name, data):
        # files the code writes are also saved in the data folder
        w0(name, data)
        c = m._CWD[0] if hasattr(m, '_CWD') else ''
        rel = m._s(name).replace('\\', '/')
        for pre in ('/EconLab Drive/', '/MATLAB Drive/', './'):
            if rel.startswith(pre):
                rel = rel[len(pre):]; c = ''
        n = rel.split('/')[-1]
        p = _disk((c + '/' + rel) if c and not rel.startswith('/') else rel.lstrip('/'))
        if p:
            try:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, 'wb') as f:
                    f.write(data if type(data) is bytes else str(data).encode('utf-8'))
            except OSError as e:
                _emit('warn', 'Warning: could not save %s on this computer (%s).\n' % (n, e))
    m._fs_write = _fs_write
    fe0 = getattr(m, '_folder_exists', None)
    if fe0 is not None:
        def _folder_exists(rel):
            if fe0(rel):
                return True
            p = _disk(rel)
            return bool(p) and os.path.isdir(p)
        m._folder_exists = _folder_exists
    import scipy.optimize, scipy.integrate, scipy.interpolate, scipy.linalg, scipy.stats  # noqa: F401
    M = m
    return json.loads(m.builtin_names_json())

def _jsonable(r):
    if isinstance(r, tuple):
        return [_jsonable(x) for x in r]
    if isinstance(r, (str, int, float, bool)) or r is None:
        return r
    return str(r)

def _run_thread(code):
    try:
        with LOCK:
            r = M.run_python(code)
        RUN['result'] = _jsonable(r)
    except BaseException as e:   # KeyboardInterrupt from Stop lands here if raised outside run_python
        RUN['result'] = [False, 'Interrupted.\n' if isinstance(e, KeyboardInterrupt) else 'Internal error: %r\n' % e]
    finally:
        with SYNC_CV:
            FLAGS.pop('intr', None)
            MAILBOX.clear()
        RUN['done'] = True
        with OUT_CV:
            OUT_CV.notify_all()

# ------------------------------------------------------------------ HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = 'EconLabLocal/' + VERSION
    def log_message(self, *a):
        pass

    def _origin_ok(self):
        o = self.headers.get('Origin')
        if o is None:
            return False
        return o in ALLOWED_ORIGINS or any(o == p or o.startswith(p + ':') for p in DEV_PREFIXES)

    def _cors(self):
        o = self.headers.get('Origin')
        self.send_header('Access-Control-Allow-Origin', o)
        self.send_header('Vary', 'Origin')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-EconLab-Token')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Cache-Control', 'no-store')

    def _send(self, code, body, ctype='application/json'):
        data = body if type(body) is bytes else (body if type(body) is str else json.dumps(body)).encode('utf-8')
        self.send_response(code)
        self._cors()
        self.send_header('Content-Type', ctype + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        if not self._origin_ok():
            self.send_response(403); self.end_headers(); return
        self.send_response(204)
        self._cors()
        self.send_header('Access-Control-Max-Age', '600')
        self.end_headers()

    def _body(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n < 0 or n > 512 * 1024 * 1024:
            raise ValueError('request too large')
        return self.rfile.read(n) if n else b''

    def do_GET(self):
        self._route('GET')

    def do_POST(self):
        self._route('POST')

    def _route(self, method):
        if not self._origin_ok():
            self.send_response(403); self.end_headers(); return
        u = urlparse(self.path)
        if u.path.rstrip('/') != '/ping' and self.headers.get('X-EconLab-Token', '') != TOKEN:
            return self._send(401, {'error': 'wrong or missing access code'})
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        path = u.path.rstrip('/')
        try:
            if path == '/ping':
                ok = self.headers.get('X-EconLab-Token', '') == TOKEN
                return self._send(200, {'econlab': VERSION, 'auth': ok, 'dir': ROOT if ok else '', 'python': sys.version.split()[0]})
            if path == '/init':
                if not RUN['done']:
                    _stop_now()
                    for _ in range(50):
                        if RUN['done']:
                            break
                        time.sleep(0.1)
                if not RUN['done']:
                    return self._send(409, {'error': 'busy: the previous program is still running (a long NumPy call?); try again in a moment'})
                src = json.loads(self._body())['src']
                with LOCK:
                    names = load_runtime(src)
                return self._send(200, {'ok': True, 'builtins': names, 'dir': ROOT})
            if M is None:
                return self._send(409, {'error': 'engine not initialised'})
            if path == '/call':
                j = json.loads(self._body())
                fn = j.get('fn')
                if fn not in CALLS:
                    return self._send(400, {'error': 'unknown call'})
                if not RUN['done']:
                    return self._send(409, {'error': 'busy: a program is running'})
                with OUT_CV:
                    del OUT[:]
                with LOCK:
                    try:
                        r = getattr(M, fn)(*j.get('args', []))
                        res = {'result': _jsonable(r)}
                    except Exception as e:
                        res = {'error': repr(e)}
                with OUT_CV:
                    res['events'] = OUT[:]
                    del OUT[:]
                return self._send(200, res)
            if path == '/run':
                if not RUN['done']:
                    return self._send(409, {'error': 'busy'})
                code = json.loads(self._body())['code']
                with OUT_CV:
                    del OUT[:]
                RUN.update(done=False, result=None)
                t = threading.Thread(target=_run_thread, args=(code,), daemon=True)
                RUN['thread'] = t
                t.start()
                return self._send(200, {'ok': True})
            if path == '/poll':
                with OUT_CV:
                    if not OUT and not RUN['done']:
                        OUT_CV.wait(0.4)
                    ev = OUT[:]
                    del OUT[:]
                    done = RUN['done']
                return self._send(200, {'events': ev, 'done': done, 'result': RUN['result'] if done else None})
            if path.startswith('/sync/'):
                op = path[6:]
                ident = q.get('id', '')
                if op == 'ping':
                    return self._send(200, 'pong', 'text/plain')
                if op == 'send':
                    _deliver(ident, self._body().decode('utf-8'))
                    return self._send(200, 'ok', 'text/plain')
                if op == 'setflag':
                    with SYNC_CV:
                        FLAGS[ident] = self._body().decode('utf-8')
                        SYNC_CV.notify_all()
                    if ident == 'intr' and FLAGS.get('intr') == '1':
                        _interrupt()
                    return self._send(200, 'ok', 'text/plain')
                if op == 'flag':
                    return self._send(200, _flag(ident), 'text/plain')
                if op == 'clear':
                    with SYNC_CV:
                        MAILBOX.clear(); FLAGS.clear()
                        for k in list(WAITING):
                            MAILBOX.setdefault(k, []).append('\u0000CANCEL')
                        SYNC_CV.notify_all()
                    return self._send(200, 'ok', 'text/plain')
            return self._send(404, {'error': 'not found'})
        except Exception as e:
            traceback.print_exc()
            return self._send(500, {'error': repr(e)})

def _stop_now():
    with SYNC_CV:
        FLAGS['intr'] = '1'
        SYNC_CV.notify_all()
    t = RUN.get('thread')
    if t is not None and not RUN['done'] and t.ident is not None:
        ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(t.ident), ctypes.py_object(KeyboardInterrupt))

def _interrupt():
    """Stop: besides the flag the runtime checks, raise KeyboardInterrupt in the run thread
    (takes effect between Python bytecodes; a long NumPy call finishes first)."""
    t = RUN.get('thread')
    if t is None or RUN['done'] or t.ident is None:
        return
    def later():
        time.sleep(1.0)       # give the runtime's own check a chance first (keeps the workspace)
        if not RUN['done'] and RUN.get('thread') is t:
            ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(t.ident), ctypes.py_object(KeyboardInterrupt))
    threading.Thread(target=later, daemon=True).start()

def _load_token():
    """a random access code kept in ~/.econlab_token, so the page needs it only once"""
    import secrets
    p = os.path.join(os.path.expanduser('~'), '.econlab_token')
    try:
        t = open(p).read().strip()
        if len(t) >= 8:
            return t
    except OSError:
        pass
    t = secrets.token_hex(4)
    try:
        with open(p, 'w') as f:
            f.write(t)
        os.chmod(p, 0o600)
    except OSError:
        pass
    return t

def main():
    global ROOT, TOKEN
    ap = argparse.ArgumentParser(description='EconLab local engine')
    ap.add_argument('--dir', default=os.getcwd(), help='folder whose files your code can read and write (default: current folder)')
    ap.add_argument('--port', type=int, default=8770)
    a = ap.parse_args()
    ROOT = os.path.realpath(a.dir)
    TOKEN = _load_token()
    missing = []
    for mod in ('numpy', 'scipy'):
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    if missing:
        sys.exit('Missing packages: %s\nInstall them with:  pip install numpy scipy sympy pandas openpyxl' % ', '.join(missing))
    srv = ThreadingHTTPServer(('127.0.0.1', a.port), Handler)
    srv.daemon_threads = True
    print('EconLab local engine %s (Python %s)' % (VERSION, sys.version.split()[0]))
    print('Data folder: %s' % ROOT)
    print('Listening on http://127.0.0.1:%d  -  in EconLab choose HOME > Run on this computer.' % a.port)
    print('Access code (paste it in EconLab the first time): %s' % TOKEN)
    print('Press Ctrl+C to stop.')
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.')

if __name__ == '__main__':
    main()
