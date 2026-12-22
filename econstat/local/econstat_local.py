#!/usr/bin/env python3
"""EconStat local engine: runs EconStat do-files with the Python installed on this computer.

The EconStat page (https://buiducthinh4869.github.io/econstat/) sends the do-file here instead of
running it in the browser, so it uses native NumPy/SciPy, all the computer's memory, and reads and
saves files directly in a folder on this computer.

Usage:
    pip install numpy scipy pandas matplotlib openpyxl sympy
    python econstat_local.py [--dir FOLDER] [--port 8771]

Then press "Run on this computer" in EconStat and paste the access code printed below.
FOLDER (default: the folder you start this program from) is the working folder.

Safety: the engine listens on 127.0.0.1 only and accepts requests only from the EconStat page (and
from http://localhost / 127.0.0.1 for development) that carry the access code. It runs the do-files
you send with your user's rights, exactly like running a script yourself. Stop it with Ctrl+C.
"""
import argparse
import base64
import ctypes
import io
import json
import os
import secrets
import shutil
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

VERSION = '1.0'
ALLOWED_ORIGINS = {'https://buiducthinh4869.github.io'}
DEV_PREFIXES = ('http://localhost', 'http://127.0.0.1')
ROOT = os.getcwd()
TOKEN = ''
IP = None
API = None
LOCK = threading.Lock()
RUN = {'thread': None, 'done': True}
EVENTS = []
CV = threading.Condition()


def push(ev):
    with CV:
        if len(EVENTS) > 20000:
            del EVENTS[:10000]
        EVENTS.append(ev)
        CV.notify_all()


def load_engine(raw, lang):
    """Unpack the engine sent by the page and start a new session."""
    global IP, API
    d = tempfile.mkdtemp(prefix='econstat_')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for n in z.namelist():
            if n.startswith('/') or '..' in n.split('/'):
                raise ValueError('bad archive')
        z.extractall(d)
    for k in [k for k in sys.modules if k.split('.')[0] in ('stata', 'rdpkg')]:
        del sys.modules[k]
    old = [p for p in sys.path if os.path.basename(p).startswith('econstat_')]
    for p in old:
        sys.path.remove(p)
        shutil.rmtree(p, ignore_errors=True)
    sys.path.insert(0, d)
    import matplotlib
    matplotlib.use('Agg')
    import stata.i18n
    import stata.webapi
    from stata import Interp
    stata.i18n.LANG = lang
    API = stata.webapi
    os.chdir(ROOT)
    IP = Interp(workdir=ROOT)
    IP.out.listeners.append(lambda st, tx: push({'type': 'out', 'style': st, 'text': tx}))
    IP.graph_listeners.append(lambda nm, png: push({'type': 'graph', 'name': nm, 'b64': base64.b64encode(png).decode()}))


def run_thread(code, echo):
    t = time.time()
    rc = 0
    try:
        with LOCK:
            rc = IP.run(code, echo=echo)
    except KeyboardInterrupt:
        rc = 1
        push({'type': 'out', 'style': 'err', 'text': '\n--Break--\nr(1);\n'})
    except BaseException as e:  # noqa: BLE001
        rc = -1
        push({'type': 'out', 'style': 'err', 'text': '\n[engine error] %r\n' % e})
    try:
        push({'type': 'done', 'rc': rc, 'ms': 1000 * (time.time() - t), 'browse': API.browse(IP)})
        push({'type': 'state', 'state': API.state(IP, ROOT)})
    finally:
        RUN['done'] = True


def stop_run():
    th = RUN['thread']
    if not RUN['done'] and th is not None and th.is_alive():
        ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(th.ident), ctypes.py_object(KeyboardInterrupt))


def disk(name):
    p = os.path.normpath(os.path.join(ROOT, str(name).replace('\\', '/').lstrip('/')))
    if p != ROOT and not p.startswith(os.path.join(ROOT, '')):
        raise ValueError('path outside the working folder')
    return p


class Handler(BaseHTTPRequestHandler):
    server_version = 'EconStatLocal/' + VERSION

    def log_message(self, *a):
        pass

    def _origin_ok(self):
        o = self.headers.get('Origin')
        return o is not None and (o in ALLOWED_ORIGINS or any(o == p or o.startswith(p + ':') for p in DEV_PREFIXES))

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', self.headers.get('Origin'))
        self.send_header('Vary', 'Origin')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-EconStat-Token')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Cache-Control', 'no-store')

    def _send(self, code, body, ctype='application/json'):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self._cors()
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        ok = self._origin_ok()
        self.send_response(204 if ok else 403)
        if ok:
            self._cors()
            self.send_header('Access-Control-Max-Age', '600')
        self.end_headers()

    def do_GET(self):
        self._route()

    def do_POST(self):
        self._route()

    def _route(self):
        if not self._origin_ok():
            self.send_response(403)
            self.end_headers()
            return
        u = urlparse(self.path)
        path = u.path.rstrip('/')
        auth = secrets.compare_digest(self.headers.get('X-EconStat-Token', ''), TOKEN)
        if path == '/ping':
            return self._send(200, {'econstat': VERSION, 'auth': auth, 'dir': ROOT if auth else '', 'python': sys.version.split()[0]})
        if not auth:
            return self._send(401, {'error': 'wrong or missing access code'})
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        n = int(self.headers.get('Content-Length') or 0)
        if not 0 <= n <= 2 ** 31:
            return self._send(413, {'error': 'request too large'})
        body = self.rfile.read(n) if n else b''
        try:
            return self._handle(path, q, body)
        except Exception as e:  # noqa: BLE001
            return self._send(500, {'error': '%s: %s' % (type(e).__name__, e)})

    def _handle(self, path, q, body):
        if path == '/poll':
            end = time.time() + 25
            with CV:
                while not EVENTS and time.time() < end:
                    CV.wait(1)
                ev = EVENTS[:]
                del EVENTS[:]
            return self._send(200, ev)
        if path == '/stop':
            stop_run()
            return self._send(200, {'ok': True})
        if path == '/init':
            stop_run()
            for _ in range(80):
                if RUN['done']:
                    break
                time.sleep(0.1)
            if not RUN['done']:
                return self._send(409, {'error': 'busy: the previous do-file is still running; try again in a moment'})
            with LOCK:
                load_engine(body, q.get('lang', 'en'))
            with CV:
                del EVENTS[:]
            return self._send(200, {'ok': True, 'dir': ROOT, 'state': API.state(IP, ROOT)})
        if IP is None:
            return self._send(409, {'error': 'engine not initialised'})
        if path == '/run':
            if not RUN['done']:
                return self._send(409, {'error': 'busy'})
            j = json.loads(body)
            RUN['done'] = False
            RUN['thread'] = threading.Thread(target=run_thread, args=(j['code'], bool(j.get('echo', True))), daemon=True)
            RUN['thread'].start()
            return self._send(200, {'ok': True})
        if path == '/state':
            return self._send(200, API.state(IP, ROOT))
        if path == '/data':
            j = json.loads(body)
            return self._send(200, API.rows(IP, int(j['start']), min(int(j['count']), 5000), j.get('vars') or None))
        if path == '/lang':
            import stata.i18n
            stata.i18n.LANG = 'vi' if q.get('lang') == 'vi' else 'en'
            return self._send(200, {'ok': True})
        if path == '/file':
            with open(disk(q['path']), 'rb') as f:
                return self._send(200, f.read(), 'application/octet-stream')
        if path == '/zip':
            return self._send(200, API.zip_bytes(ROOT), 'application/zip')
        if path == '/upload':
            p = disk(q['path'])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'wb') as f:
                f.write(body)
            return self._send(200, API.state(IP, ROOT))
        return self._send(404, {'error': 'unknown request'})


def main():
    global ROOT, TOKEN
    a = argparse.ArgumentParser(description='EconStat local engine')
    a.add_argument('--dir', default='.', help='working folder (default: current folder)')
    a.add_argument('--port', type=int, default=8771)
    a.add_argument('--code', help='fixed access code (default: a new random code)')
    o = a.parse_args()
    ROOT = os.path.abspath(os.path.expanduser(o.dir))
    if not os.path.isdir(ROOT):
        sys.exit('no such folder: ' + ROOT)
    miss = []
    for m in ('numpy', 'scipy', 'pandas', 'matplotlib'):
        try:
            __import__(m)
        except ImportError:
            miss.append(m)
    if miss:
        sys.exit('missing packages: %s\n  pip install numpy scipy pandas matplotlib openpyxl sympy' % ' '.join(miss))
    TOKEN = o.code or secrets.token_hex(4)
    srv = ThreadingHTTPServer(('127.0.0.1', o.port), Handler)
    srv.daemon_threads = True
    print('EconStat local engine %s\n  Working folder: %s\n  Address:        http://127.0.0.1:%d\n  Access code:    %s\nPress "Run on this computer" in EconStat and paste the access code. Ctrl+C to stop.' % (VERSION, ROOT, o.port, TOKEN), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\nstopped')


if __name__ == '__main__':
    main()
