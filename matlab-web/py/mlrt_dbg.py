
# =====================================================================================
# INTERACTIVE RUN: input / keyboard / pause, Stop without losing the workspace, debugger
# (breakpoints, step, K>> prompt), drawnow throttling, animatedline
# The browser side gives a synchronous channel _SYNC[0](op, id, arg) -> str or None
# (service worker in sw.js); without it these fall back to the old behaviour.
# =====================================================================================
import sys as _sys_dbg
_SYNC = [None]
_TICKT = [0.0]
_DBG = {'bps': {}, 'conds': {}, 'iferr': False, 'files': {}, 'mode': None, 'depth': 0, 'quit': False}
_TRY = [0]
_CONDC = {}
_TRANSLATE = [None]

_TCK = [0]
def _tick():
    t = time.time()
    if t < _TICKT[0]:
        return
    _TICKT[0] = t + 0.25
    s = _SYNC[0]
    if s is not None:
        if s('flag', 'intr', None) == '1':
            raise KeyboardInterrupt()
        nb = s('flag', 'bps', None)
        if nb:
            dbg_set_bps(nb)

_bindargs_dbg0 = _bindargs
def _bindargs(V, a, params, fname):
    _tick()
    return _bindargs_dbg0(V, a, params, fname)

def _dbg_parse_bps(d):
    bps, conds = {}, {}
    iferr = False
    for k, v in d.items():
        if k == '\x00iferr':
            iferr = bool(v)
            continue
        ls = set()
        for x in v:
            if isinstance(x, list):
                ls.add(int(x[0]))
                if len(x) > 1 and str(x[1]).strip():
                    conds[(k, int(x[0]))] = str(x[1])
            else:
                ls.add(int(x))
        bps[k] = ls
    _DBG['bps'], _DBG['conds'], _DBG['iferr'] = bps, conds, iferr

def dbg_set_json(js):
    try:
        d = json.loads(js)
    except ValueError:
        d = {}
    _dbg_parse_bps(d if isinstance(d, dict) else {})
    _DBG['mode'] = None
    _DBG['quit'] = False
    _TRY[0] = 0

def dbg_set_bps(js):
    try:
        d = json.loads(js)
        if isinstance(d, dict):
            _dbg_parse_bps(d)
    except (ValueError, TypeError):
        pass

def _mframes():
    """MATLAB frames on the Python stack (functions, methods, scripts), innermost first."""
    out = []
    f = _sys_dbg._getframe(1)
    while f is not None:
        n = f.f_code.co_name
        if n.startswith('_f_') or n.startswith('_m_') or n.startswith('_s_') or n == '__main__':
            out.append(f)
        f = f.f_back
    return out

def _frame_ws_json(V):
    rows = []
    for k in sorted(V, key=lambda s: s.lower()):
        if k.startswith('_'):
            continue
        v = V[k]
        try:
            rows.append({'name': k, 'value': _ws_value(v), 'size': _szstr(_shape(v)), 'class': _class(v)})
        except Exception:
            rows.append({'name': k, 'value': '?', 'size': '', 'class': type(v).__name__})
    return json.dumps(rows)

def _dbg_eval(V, src):
    cb = _TRANSLATE[0]
    if cb is None:
        raise MError('The debugger cannot evaluate code here.')
    code = cb(src, json.dumps(sorted(k for k in V if not k.startswith('_'))))
    g = _NS
    exec(compile(code, '<K>>', 'exec'), g)
    main = g.pop('__main__', None)
    if main is not None:
        main(V)

def _dbg_stack(V0):
    """[(name, file, line, V)] innermost first"""
    frames = _mframes()
    out = []
    name, line = _LN[0], _LN[1]
    for i, f in enumerate(frames):
        Vf = f.f_locals.get('V')
        if i == 0 or Vf is None:
            Vf = Vf if Vf is not None else V0
        out.append((name or 'command', _DBG['files'].get(name, (name or 'command') + '.m'), line, Vf))
        sv = f.f_locals.get('_sv')
        if sv is None or len(sv) < 2:
            break
        name, line = sv[0], sv[1]
    if out:
        out[0] = (out[0][0], out[0][1], out[0][2], V0)
    return out

def _dbg_pause(V, L, F, reason=None):
    s = _SYNC[0]
    if s is None:
        return
    _flush_figs()
    fn = _LN[0]
    stack = _dbg_stack(V)
    stk = [{'fn': a, 'file': b, 'line': c} for a, b, c, _ in stack]
    _DBG['pstack'] = stack
    _EMIT[0]('dbstop', json.dumps({'file': F, 'line': L, 'fn': fn, 'ws': _frame_ws_json(V), 'stack': stk, 'reason': reason or ''}))
    V_top = V
    cur = 0
    while True:
        cmd = s('wait', 'dbg', None)
        if cmd is not None and (cmd in ('up', 'down') or cmd.startswith('frame:')):
            k = cur + 1 if cmd == 'up' else (cur - 1 if cmd == 'down' else int(cmd[6:] or 0))
            if 0 <= k < len(stack):
                cur = k
                V = stack[k][3]
                _EMIT[0]('dbframe', json.dumps({'file': stack[k][1], 'line': stack[k][2], 'fn': stack[k][0], 'ws': _frame_ws_json(V), 'k': k}))
            else:
                _EMIT[0]('err', 'In %s workspace already.\n' % ('top' if cmd == 'up' else 'bottom'))
            continue
        if cmd is None or cmd.startswith('\x00INTR') or cmd == 'quit':
            _DBG['quit'] = True
            _DBG['mode'] = None
            raise KeyboardInterrupt()
        if cmd.startswith('\x00'):
            continue
        if cmd.startswith('bps:'):
            dbg_set_bps(cmd[4:])
            continue
        if cmd.startswith('eval:'):
            saved = list(_LN)
            try:
                _dbg_eval(V, cmd[5:])
            except KeyboardInterrupt:
                raise
            except BaseException as e:
                txt, msg = _format_error(e)
                _EMIT[0]('err', txt)
            finally:
                _LN[:] = saved
            _flush_figs()
            _EMIT[0]('dbvars', _frame_ws_json(V))
            continue
        depth = len(_mframes())
        if cmd == 'cont':
            _DBG['mode'] = None
        elif cmd == 'step':
            _DBG['mode'] = 'step'; _DBG['depth'] = depth
        elif cmd == 'in':
            _DBG['mode'] = 'in'
        elif cmd == 'out':
            _DBG['mode'] = 'out'; _DBG['depth'] = depth
        return

_PROF = {'on': False, 'last': None, 't': 0.0, 'lines': {}, 'funcs': {}, 'calls': {}, 't0': 0.0, 'total': 0.0}

def _dbg(V, L, F):
    _LN[1] = L
    if _PROF['on']:
        now = time.perf_counter()
        last = _PROF['last']
        if last is not None:
            dt = now - _PROF['t']
            rec = _PROF['lines'].get(last)
            if rec is None:
                _PROF['lines'][last] = [dt, 1]
            else:
                rec[0] += dt; rec[1] += 1
            fn = last[2]
            _PROF['funcs'][fn] = _PROF['funcs'].get(fn, 0.0) + dt
        _PROF['last'] = (F, L, _LN[0])
        _PROF['t'] = now
    _tick()
    _DBG['files'][_LN[0]] = F
    m = _DBG['mode']
    if m is None:
        b = _DBG['bps'].get(F)
        if b is None or L not in b:
            return
        if (F, L) in _DBG['conds'] and not _dbg_cond(V, _DBG['conds'][(F, L)]):
            return
        return _dbg_pause(V, L, F)
    if m == 'in':
        return _dbg_pause(V, L, F)
    d = len(_mframes())
    if (m == 'step' and d <= _DBG['depth']) or (m == 'out' and d < _DBG['depth']):
        return _dbg_pause(V, L, F)
    b = _DBG['bps'].get(F)
    if b is not None and L in b and ((F, L) not in _DBG['conds'] or _dbg_cond(V, _DBG['conds'][(F, L)])):
        return _dbg_pause(V, L, F)

_run_python_dbg0 = run_python
def run_python(src, context='script'):
    ok, err = _run_python_dbg0(src, context)
    if not ok and _DBG.get('quit'):
        _DBG['quit'] = False
        return True, ''
    return ok, err

_eval_hook_setup_dbg0 = eval_hook_setup
def eval_hook_setup(translate_cb):
    _TRANSLATE[0] = translate_cb
    return _eval_hook_setup_dbg0(translate_cb)

def _caller_V():
    """workspace dict of the innermost MATLAB frame (for input and keyboard)."""
    for f in _mframes():
        V = f.f_locals.get('V')
        if type(V) is dict:
            return V, f
    return _BASE, None

@bi('input')
def _b_input(prompt='', *a, nargout=1):
    s = _SYNC[0]
    if s is None:
        raise MError('Interactive input (input) needs the browser channel, which is not available here (open the site over https in a recent browser). Assign the value directly in your script instead.')
    _flush_figs()
    _EMIT[0]('inputreq', json.dumps({'prompt': _s(prompt) if prompt is not None else '', 'kind': 'input'}))
    r = s('wait', 'input', None)
    if r is None or r.startswith('\x00INTR'):
        raise KeyboardInterrupt()
    if a and _s(a[0]).lower() == 's':
        return r
    if not r.strip():
        return np.zeros((0, 0))
    V, _ = _caller_V()
    tmp = dict(V)
    try:
        _dbg_eval(tmp, 'mlwebinput__ = ' + r + ';')
    except MError as e:
        raise MError('Error in input: %s' % e)
    return tmp.get('mlwebinput__', np.zeros((0, 0)))

@bi('keyboard')
def _b_keyboard(nargout=0):
    if _SYNC[0] is None:
        raise MError('keyboard needs the browser channel, which is not available here.')
    V, f = _caller_V()
    _dbg_pause(V, _LN[1], (_LN[0] or 'command') + '.m')
    return None

_pause_dbg0 = _BI['pause']
@bi('pause')
def _b_pause_sync(t=None, nargout=0):
    s = _SYNC[0]
    if s is None:
        return _pause_dbg0(t, nargout=nargout)
    _flush_figs()
    if type(t) is str:
        return None                               # pause on / off / query
    if t is None:
        _EMIT[0]('inputreq', json.dumps({'prompt': '', 'kind': 'pause'}))
        r = s('wait', 'input', None)
        if r is None or r.startswith('\x00INTR'):
            raise KeyboardInterrupt()
        return None
    ms = max(0.0, float(_f(t))) * 1000
    if not np.isfinite(ms):
        ms = 1e12
    end = time.time() + ms / 1000
    while True:
        left = (end - time.time()) * 1000
        if left <= 0:
            break
        r = s('sleep', 'sleep', min(left, 60000))
        if r is not None and r.startswith('\x00INTR'):
            raise KeyboardInterrupt()
        if s('flag', 'intr', None) == '1':
            raise KeyboardInterrupt()
        if r is None:
            break
    return None

_DRAWT = [0.0]
@bi('drawnow', 'refresh')
def _b_drawnow_t(*a, nargout=0):
    t = time.time()
    lim = any(type(x) is str and x.lower() == 'limitrate' for x in a)
    if lim and t - _DRAWT[0] < 0.05:
        return None
    _DRAWT[0] = t
    _flush_figs()
    _tick()
    return None

@bi('animatedline')
def _b_animatedline(*a, nargout=1):
    args = list(a)
    x0, y0 = [], []
    if len(args) >= 2 and type(args[0]) is not str and type(args[1]) is not str:
        x0, y0 = list(_flat(args[0]).astype(float)), list(_flat(args[1]).astype(float)); args = args[2:]
    props = _nv(args)
    style = {}
    if 'color' in props:
        style['color'] = _color(props.pop('color'))
    if 'linestyle' in props:
        ls = _s(props.pop('linestyle'))
        style['dash'] = {'-': 'solid', '--': 'dash', ':': 'dot', '-.': 'dashdot', 'none': 'none'}.get(ls, 'solid')
    if 'marker' in props:
        style['marker'] = _s(props.pop('marker'))
    maxp = props.pop('maximumnumpoints', None)
    ax = _gca()
    h = _add_line(ax, np.array(x0), np.array(y0), style, props)
    tr = _HANDLES[h][1]
    tr['maxp'] = int(_f(maxp)) if maxp is not None else None
    _touch()
    return h

@bi('addpoints')
def _b_addpoints(h, x, y, z=None, nargout=0):
    ob = _HANDLES.get(float(_f(h)))
    if ob is None or ob[0] != 'tr':
        raise MError('Invalid animatedline handle.')
    tr = ob[1]
    xs = [float(v) for v in _flat(x)]; ys = [float(v) for v in _flat(y)]
    tr['x'] = list(tr.get('x') or []) + xs
    tr['y'] = list(tr.get('y') or []) + ys
    if tr.get('maxp'):
        tr['x'] = tr['x'][-tr['maxp']:]; tr['y'] = tr['y'][-tr['maxp']:]
    _DIRTY.update(_FIGS.keys())
    return None

@bi('clearpoints')
def _b_clearpoints(h, nargout=0):
    ob = _HANDLES.get(float(_f(h)))
    if ob is not None and ob[0] == 'tr':
        ob[1]['x'] = []; ob[1]['y'] = []
        _DIRTY.update(_FIGS.keys())
    return None

@bi('getpoints')
def _b_getpoints(h, nargout=2):
    ob = _HANDLES.get(float(_f(h)))
    tr = ob[1]
    return _r(np.array([tr.get('x') or []], dtype=float)), _r(np.array([tr.get('y') or []], dtype=float))

@bi('waitbar')
def _b_waitbar(x, *a, nargout=1):
    msg = next((_s(v) for v in a if type(v) is str), '')
    p = float(_f(x))
    bar = '#' * int(round(p * 30))
    _EMIT[0]('info', '[%-30s] %3d%%  %s\n' % (bar, int(round(p * 100)), msg))
    return 0.0

for _dbnm in ('dbcont', 'dbstep', 'dbquit', 'dbstop', 'dbclear', 'dbstatus', 'dbstack'):
    def _mkdbstub(nm):
        def f(*a, nargout=0):
            if nm == 'dbstack':
                fr = _mframes()
                lines = ['> In %s (line %s)' % (_LN[0], _LN[1])] if fr else []
                _out('\n'.join(lines) + ('\n' if lines else ''))
                return None
            raise MError("'%s' works at the K>> prompt or in the Command Window (breakpoints are set by clicking the editor's left margin)." % nm)
        return f
    _BI[_dbnm] = _mkdbstub(_dbnm)

_init_ns()


def _prof_flush():
    if _PROF['last'] is not None:
        now = time.perf_counter()
        dt = now - _PROF['t']
        last = _PROF['last']
        rec = _PROF['lines'].setdefault(last, [0.0, 0])
        rec[0] += dt; rec[1] += 1
        _PROF['funcs'][last[2]] = _PROF['funcs'].get(last[2], 0.0) + dt
        _PROF['last'] = None

def profiling():
    return bool(_PROF['on'])

_bindargs_prof0 = _bindargs
def _bindargs(V, a, params, fname):
    if _PROF['on']:
        _PROF['calls'][fname] = _PROF['calls'].get(fname, 0) + 1
    return _bindargs_prof0(V, a, params, fname)

def _prof_src_line(F, L):
    try:
        txt = _FS.get(F)
        if txt is None:
            return ''
        lines = txt.decode('utf-8', errors='replace').split('\n')
        return lines[L - 1].strip() if 0 < L <= len(lines) else ''
    except Exception:
        return ''

@bi('profile')
def _b_profile(*a, nargout=0):
    cmd = _s(a[0]).lower() if a else 'on'
    if cmd in ('on', 'resume'):
        if cmd == 'on':
            _PROF.update({'lines': {}, 'funcs': {}, 'calls': {}, 'last': None})
        _PROF['on'] = True; _PROF['t0'] = time.perf_counter()
        return None
    if cmd == 'off':
        _prof_flush(); _PROF['on'] = False
        return None
    if cmd == 'clear':
        _PROF.update({'lines': {}, 'funcs': {}, 'calls': {}, 'last': None})
        return None
    if cmd == 'status':
        return 'on' if _PROF['on'] else 'off'
    _prof_flush()
    lines = sorted(_PROF['lines'].items(), key=lambda kv: -kv[1][0])
    tot = sum(v[0] for v in _PROF['lines'].values()) or 1e-12
    if cmd == 'info' or nargout:
        ft = [MStruct({'FunctionName': fn, 'TotalTime': float(t), 'NumCalls': float(_PROF['calls'].get(fn, 1))}) for fn, t in sorted(_PROF['funcs'].items(), key=lambda kv: -kv[1])]
        lt = [MStruct({'File': k[0], 'Line': float(k[1]), 'Time': float(v[0]), 'Count': float(v[1])}) for k, v in lines]
        mk = lambda rows: (MStructArr(np.array(rows, dtype=object).reshape(-1, 1), list(rows[0].f.keys())) if len(rows) > 1 else (rows[0] if rows else MStruct({})))
        return MStruct({'FunctionTable': mk(ft), 'LineTable': mk(lt), 'TotalTime': float(tot)})
    # viewer / report: text report in the Command Window
    out = ['', 'Profile Summary (MATLAB Web)  Total time %.3f s' % tot, '',
           '  Function                       Calls   Total time    % time', '  -----------------------------------------------------------']
    for fn, t in sorted(_PROF['funcs'].items(), key=lambda kv: -kv[1])[:15]:
        out.append('  %-30s %6d %11.4f s  %6.1f%%' % (fn[:30], _PROF['calls'].get(fn, 1), t, 100 * t / tot))
    out += ['', '  Lines where the most time was spent', '  File : line                Calls     Time     %   Code', '  -----------------------------------------------------------------------']
    for (F, L, fn), (t, c) in lines[:15]:
        out.append('  %-26s %6d %8.4f %5.1f%%  %s' % (('%s : %d' % (F, L))[:26], c, t, 100 * t / tot, _prof_src_line(F, L)[:60]))
    out.append('')
    _out('\n'.join(out) + '\n')
    return None

_init_ns()


def _dbg_cond(V, cond):
    """value of a breakpoint condition in the frame V (an error counts as true, as in MATLAB)"""
    cb = _TRANSLATE[0]
    if cb is None:
        return True
    names = tuple(sorted(k for k in V if not k.startswith('_')))
    key = (cond, names)
    code = _CONDC.get(key)
    try:
        if code is None:
            code = compile(cb('mlwebcond__ = ' + cond + ';', json.dumps(list(names))), '<cond>', 'exec')
            if len(_CONDC) > 200:
                _CONDC.clear()
            _CONDC[key] = code
        g = _NS
        exec(code, g)
        main = g.pop('__main__', None)
        tmp = V if type(V) is dict else dict(V.items())
        had = 'mlwebcond__' in tmp
        saved = list(_LN)
        try:
            main(tmp)
        finally:
            _LN[:] = saved
        r = tmp.pop('mlwebcond__', False) if not had else tmp.get('mlwebcond__')
        return bool(_t(r))
    except KeyboardInterrupt:
        raise
    except Exception as e:
        _EMIT[0]('warn', 'Warning: error in the breakpoint condition "%s" (%s); stopping.\n' % (cond, str(e).split('\n')[0]))
        return True

def _dbg_err(V, ex):
    """dbstop if error: pause in the frame where an uncaught error happened"""
    if not _DBG['iferr'] or _TRY[0] > 0 or _SYNC[0] is None:
        return
    if isinstance(ex, (KeyboardInterrupt, _SRet)) or getattr(ex, '_mlweb_dbg', False):
        return
    try:
        ex._mlweb_dbg = True
    except Exception:
        pass
    txt, msg = _format_error(ex)
    _EMIT[0]('err', msg.rstrip('\n') + '\n')
    F = _DBG['files'].get(_LN[0], (_LN[0] or 'command') + '.m')
    _dbg_pause(V, _LN[1], F, 'error')

_dbg_pause_inner = _dbg_pause
def _dbg_pause(V, L, F, reason=None):
    try:
        return _dbg_pause_inner(V, L, F, reason)
    finally:
        _DBG['pstack'] = None

@bi('dbstack')
def _b_dbstack(*a, nargout=0):
    frames = _DBG.get('pstack') or _dbg_stack(None)
    if nargout:
        rows = [MStruct({'file': f, 'name': n, 'line': float(l)}) for n, f, l, _ in frames]
        if not rows:
            return MStruct({'file': np.zeros((0, 0)), 'name': np.zeros((0, 0)), 'line': np.zeros((0, 0))})
        return MStructArr(np.array(rows, dtype=object).reshape(-1, 1), ['file', 'name', 'line']) if len(rows) > 1 else rows[0]
    for n, f, l, _ in frames:
        _out('> In %s (line %d)\n' % (n, l))
    return None
_init_ns()
