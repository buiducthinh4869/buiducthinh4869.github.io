"""Views of the session for the web page (used by the local engine)."""
import io
import json
import os
import zipfile

import numpy as np

SKIP = {'node_modules', '__pycache__'}


def files_of(root, cap=3000):
    out = []
    for r, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if not x.startswith('.') and x not in SKIP]
        for f in fs:
            p = os.path.join(r, f)
            try:
                out.append({'path': os.path.relpath(p, root).replace(os.sep, '/'), 'size': os.path.getsize(p)})
            except OSError:
                continue
            if len(out) >= cap:
                return out
    return out


def state(ip, root):
    d = ip.data
    vs = [{'name': v, 'label': d.varlab.get(v, ''), 'type': d.types[v], 'format': d.formats.get(v, ''), 'vallab': d.vallab.get(v, '')} for v in d.vars]
    return {'vars': vs, 'N': d.n, 'files': sorted(files_of(root), key=lambda x: x['path']), 'cwd': os.getcwd(), 'est': (ip.est or {}).get('cmd', ''), 'label': d.label}


def rows(ip, start, cnt, cols=None):
    d = ip.data
    cols = cols or list(d.vars)
    out = []
    for i in range(start, min(d.n, start + cnt)):
        r = []
        for v in cols:
            x = d.cols[v][i]
            if d.isstr(v):
                r.append(str(x))
            elif np.isnan(x):
                r.append('.')
            else:
                t = d.value_text(v, x)
                r.append(t if t is not None else '%.7g' % x)
        out.append(r)
    return {'cols': cols, 'rows': out, 'N': d.n, 'start': start}


def browse(ip):
    b = getattr(ip, 'browse_request', None)
    ip.browse_request = None
    return None if b is None else {'vars': list(b[0]), 'n': int(len(b[1]))}


def zip_bytes(root):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files_of(root):
            z.write(os.path.join(root, f['path']), f['path'])
    return buf.getvalue()


def to_json(x):
    return json.dumps(x, ensure_ascii=False)
