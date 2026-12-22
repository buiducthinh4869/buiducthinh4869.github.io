/* worker.js — runs Pyodide (NumPy/SciPy) + the MATLAB runtime off the main thread. */
/* global loadPyodide, MTranspiler */
'use strict';

const PYODIDE_VERSION = '0.26.4';
const PYODIDE_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const RUNTIME_PARTS = ['../py/mlrt.py', '../py/mlrt_lib.py', '../py/mlrt_plot.py', '../py/mlrt_ext.py', '../py/mlrt_sym.py', '../py/mlrt_stats.py', '../py/mlrt_dynare.py', '../py/mlrt_table.py', '../py/mlrt_ts.py', '../py/mlrt_dynest.py', '../py/mlrt_dyn2.py', '../py/mlrt_opt2.py', '../py/mlrt_htest.py', '../py/mlrt_dynsd.py', '../py/mlrt_dynopt.py', '../py/mlrt_occbin.py', '../py/mlrt_mom.py', '../py/mlrt_econ2.py', '../py/mlrt_oop.py', '../py/mlrt_data2.py', '../py/mlrt_dbg.py', '../py/mlrt_str.py', '../py/mlrt_int.py', '../py/mlrt_ctrl.py', '../py/mlrt_tb3.py', '../py/mlrt_ha.py', '../py/mlrt_xl.py', '../py/mlrt_lang.py', '../py/mlrt_fast.py', '../py/mlrt_more.py', '../py/mlrt_new.py', '../py/mlrt_num2.py', '../py/mlrt_stat2.py', '../py/mlrt_dyn3.py'];
const VERSION_TAG = self.location.search || '';
const WL = (vi, en) => (new URLSearchParams(self.location.search).get('lang') === 'en' ? en : vi);

// local mode: the engine runs in econlab_local.py on this computer (native Python), not in Pyodide
const LOCAL = new URLSearchParams(self.location.search).get('local') || '';
const LTOK = new URLSearchParams(self.location.search).get('ltok') || '';
const LH = (extra) => Object.assign({ 'X-EconLab-Token': LTOK }, extra || {});
if (!LOCAL) importScripts(PYODIDE_URL + 'pyodide.js');
importScripts('transpiler.js' + VERSION_TAG);

let py = null;
let M = null;          // runtime module (Python dict-like proxy)
let ready = false;
const queue = [];

function post(type, data) { self.postMessage(Object.assign({ type }, data || {})); }

// ---- synchronous channel through the service worker (sw.js): input, keyboard, pause, debugger, Stop
const SYNC_BASE = LOCAL ? LOCAL + '/sync/' : new URL('../__mlsync__/', self.location.href).href;
let syncOK = false;
function syncXHR(method, path, body) {
  try {
    const x = new XMLHttpRequest();
    x.open(method, SYNC_BASE + path, false);
    if (LOCAL) x.setRequestHeader('X-EconLab-Token', LTOK);
    x.send(body == null ? null : body);
    return x.status === 200 ? x.responseText : null;
  } catch (e) { return null; }
}
function syncCall(op, id, arg) {
  if (!syncOK) return null;
  if (op === 'wait') {
    // long waits are split so the service worker is never kept on one request for minutes
    for (;;) {
      const r = syncXHR('GET', 'wait?id=' + encodeURIComponent(id) + '&t=50000');
      if (r === null) return null;
      if (r !== '\u0000TIMEOUT') return r;
      const f = syncXHR('GET', 'flag?id=intr');
      if (f === '1') return '\u0000INTR';
    }
  }
  if (op === 'sleep') return syncXHR('GET', 'sleep?id=sleep&t=' + Math.round(+arg || 0));
  if (op === 'flag') return syncXHR('GET', 'flag?id=' + encodeURIComponent(id));
  return null;
}

function emit(stream, text) {
  // called from Python for every output chunk
  if (stream === 'figs') post('figs', { json: text });
  else if (stream === 'clc') post('clc');
  else if (stream === 'help') post('help', { name: text });
  else if (stream === 'save_fig') post('savefig', { json: text });
  else if (stream === 'inputreq' || stream === 'dbstop' || stream === 'dbvars' || stream === 'dbframe') post(stream, { json: text });
  else post('out', { stream, text });
}

function localXHR(method, path, body) {
  const x = new XMLHttpRequest();
  x.open(method, LOCAL + path, false);
  x.setRequestHeader('X-EconLab-Token', LTOK);
  if (body != null) x.setRequestHeader('Content-Type', 'application/json');
  x.send(body == null ? null : JSON.stringify(body));
  if (x.status !== 200) throw new Error(WL('Máy cục bộ trả lỗi ', 'The local engine answered ') + x.status + ': ' + x.responseText.slice(0, 200));
  return JSON.parse(x.responseText);
}
function localEvents(evs) {
  for (const ev of evs || []) {
    if (ev.t === 'emit') emit(ev.s, ev.x);
    else if (ev.t === 'xlate') {
      let ans;
      try {
        const code = ev.k === 'eval'
          ? MTranspiler.translate(ev.p.src, { name: '', mode: 'command', knownVars: JSON.parse(ev.p.known) }).code
          : MTranspiler.translateAnon(ev.p.src);
        ans = { ok: true, code };
      } catch (e) { ans = { ok: false, err: String(e && e.message || e) }; }
      fetch(LOCAL + '/sync/send?id=' + encodeURIComponent(ev.id), { method: 'POST', headers: LH(), body: JSON.stringify(ans) });
    }
  }
}
function localCall(fn, ...args) {
  const r = localXHR('POST', '/call', { fn, args });
  localEvents(r.events);
  if (r.error) throw new Error(r.error);
  const v = r.result;
  if (Array.isArray(v)) return { get: (i) => v[i], destroy() {} };
  return v;
}
async function localRun(code) {
  const r0 = await fetch(LOCAL + '/run', { method: 'POST', headers: LH({ 'Content-Type': 'application/json' }), body: JSON.stringify({ code }) });
  if (!r0.ok) throw new Error(WL('Máy cục bộ đang bận hoặc lỗi (', 'The local engine is busy or failed (') + r0.status + ')');
  for (;;) {
    let j;
    try { j = await (await fetch(LOCAL + '/poll', { cache: 'no-store', headers: LH() })).json(); }
    catch (e) {
      post('fatal', { local: true, text: WL('Mất kết nối với máy cục bộ (econlab_local.py đã tắt?).', 'Lost the connection to the local engine (did econlab_local.py stop?).') });
      return [false, ''];
    }
    localEvents(j.events);
    if (j.done) return j.result || [false, 'No result.\n'];
  }
}
async function initLocal() {
  try {
    post('status', { text: WL('Đang kết nối máy cục bộ…', 'Connecting to the local engine…'), progress: 20 });
    const parts = await Promise.all(RUNTIME_PARTS.map(p => fetch(p + VERSION_TAG).then(r => {
      if (!r.ok) throw new Error(WL('Không tải được ', 'Could not load ') + p);
      return r.text();
    })));
    post('status', { text: WL('Đang khởi động bộ máy trên máy của bạn…', 'Starting the engine on your computer…'), progress: 60 });
    const r = await fetch(LOCAL + '/init', { method: 'POST', headers: LH({ 'Content-Type': 'application/json' }), body: JSON.stringify({ src: parts.join('\n') }) });
    if (!r.ok) throw new Error(WL('Máy cục bộ không khởi động được bộ máy: ', 'The local engine could not start: ') + (await r.text()).slice(0, 300));
    const j = await r.json();
    M = new Proxy({}, { get: (_, fn) => (fn === '_TERMW' ? { set: (i, v) => localCall('_set_termw', v) } : (...a) => localCall(fn, ...a)) });
    syncOK = syncXHR('GET', 'ping') === 'pong';
    if (syncOK) syncXHR('GET', 'clear');
    symLoaded = true; lazyLoaded.openpyxl = lazyLoaded.pandas = true;   // native Python: packages are installed or not
    ready = true;
    post('ready', { builtins: j.builtins, sync: syncOK, local: j.dir });
    while (queue.length) handle(queue.shift());
  } catch (e) {
    post('fatal', { text: String(e && e.message || e), local: true });
  }
}

async function init() {
  if (LOCAL) return initLocal();
  try {
    post('status', { text: WL('Đang tải Python (Pyodide)…', 'Loading Python (Pyodide)…'), progress: 5 });
    py = await loadPyodide({ indexURL: PYODIDE_URL });
    post('status', { text: WL('Đang tải NumPy…', 'Loading NumPy…'), progress: 35 });
    await py.loadPackage(['numpy']);
    post('status', { text: WL('Đang tải SciPy (lần đầu khá lâu, sau đó được lưu cache)…', 'Loading SciPy (slow the first time, cached afterwards)…'), progress: 55 });
    await py.loadPackage(['scipy']);
    post('status', { text: WL('Đang khởi tạo bộ máy…', 'Starting the engine…'), progress: 85 });
    const parts = await Promise.all(RUNTIME_PARTS.map(p => fetch(p + VERSION_TAG).then(r => {
      if (!r.ok) throw new Error(WL('Không tải được ', 'Could not load ') + p);
      return r.text();
    })));
    const src = parts.join('\n');
    py.FS.writeFile('/home/pyodide/mlrt_web.py', src);
    py.runPython(`
import sys
sys.path.insert(0, '/home/pyodide')
import mlrt_web as M
`);
    M = py.pyimport('mlrt_web');
    M._EMIT.set(0, emit);
    syncOK = syncXHR('GET', 'ping') === 'pong';
    if (syncOK) { syncXHR('GET', 'clear'); M._SYNC.set(0, syncCall); }
    // eval / str2func hooks (need the JS transpiler)
    M.eval_hook_setup((src, known) => {
      const r = MTranspiler.translate(src, { name: '', mode: 'command', knownVars: JSON.parse(known) });
      return r.code;
    });
    M.anon_hook_setup((s) => MTranspiler.translateAnon(s));
    py.runPython('import scipy.optimize, scipy.integrate, scipy.interpolate, scipy.linalg, scipy.stats');
    ready = true;
    post('ready', { builtins: JSON.parse(M.builtin_names_json()), sync: syncOK });
    while (queue.length) handle(queue.shift());
  } catch (e) {
    post('fatal', { text: String(e && e.message || e) });
  }
}

function syntaxErrorText(e, file, mode) {
  if (e && e.isMSyntax) {
    if (mode === 'command') return `Error: ${e.message}\n`;
    return `Error: File: ${file}.m Line: ${e.line} Column: ${e.col}\n${e.message}\n`;
  }
  return `Error: ${e && e.message || e}\n`;
}

let DEBUG = false;
function defineFiles(files, skipPath) {
  M.reset_definitions();
  const dirs = new Set();
  for (const p of Object.keys(files)) { const parts = p.split('/'); for (let k = 1; k < parts.length; k++) dirs.add(parts.slice(0, k).join('/')); }
  M.set_folders_json(JSON.stringify([...dirs]));
  for (const [fpath, content] of Object.entries(files)) {
    if (!fpath.endsWith('.m') || fpath === skipPath) continue;
    const slash = fpath.lastIndexOf('/');
    const folder = slash >= 0 ? fpath.slice(0, slash) : '';
    const name = fpath.slice(slash + 1, -2);
    if (!/^[A-Za-z]\w*$/.test(name)) continue;
    if (folder.split('/').some(seg => seg.startsWith('+') || seg.startsWith('@') || seg === 'private')) continue;
    let code;
    try {
      const r = MTranspiler.translate(content, { name, folder, mode: 'script', asScriptFunction: true, debug: DEBUG, dbgFile: fpath });
      code = r.code;
    } catch (e) {
      code = `_reg(${JSON.stringify(name)}, _stub(${JSON.stringify(syntaxErrorText(e, (folder ? folder + '/' : '') + name, 'script').trim())}), ${JSON.stringify(folder)})\n`;
    }
    const res = M.run_python(code);
    const ok = res.get(0);
    if (!ok) post('out', { stream: 'warn', text: `Warning: could not load ${fpath}: ${res.get(1)}` });
    res.destroy();
  }
}

function syncFS(fsFiles) {
  if (!fsFiles) return;
  for (const [n, b64] of Object.entries(fsFiles)) M.fs_put(n, b64);
}

let symLoaded = false;
const lazyLoaded = {};
function handle(msg) {
  // while a program runs, every other request waits (in local mode a call into the engine would block
  // the worker's /poll loop, and with it input() and eval answers)
  if (!ready || running) { queue.push(msg); return; }
  switch (msg.type) {
    case 'run': {
      const texts = [msg.code || '', ...Object.values(msg.files || {})];
      const want = [];
      if (!symLoaded && texts.some(t => /\b(syms|sym|str2sym|dynare)\b/.test(t))) want.push(['sympy', WL('SymPy cho Symbolic Math', 'SymPy for Symbolic Math')]);
      if (!lazyLoaded.openpyxl && texts.some(t => /\.xls[xm]?\b|\bxlsread\b|\bxlswrite\b|\bsheetnames\b/i.test(t))) want.push(['openpyxl', WL('openpyxl để đọc/ghi Excel', 'openpyxl for Excel files')]);
      if (!lazyLoaded.pandas && texts.some(t => /\.dta\b/i.test(t))) want.push(['pandas', WL('pandas để đọc/ghi tệp Stata .dta', 'pandas for Stata .dta files')]);
      if (!want.length) return doRun(msg);
      ready = false;
      (async () => {
        for (const [pkg, label] of want) {
          post('status', { text: WL('Đang tải ', 'Loading ') + label + WL(' (chỉ lần đầu)…', ' (first time only)…'), progress: 50 });
          try { await py.loadPackage([pkg]); if (pkg === 'sympy') symLoaded = true; else lazyLoaded[pkg] = true; }
          catch (e) { post('out', { stream: 'warn', text: 'Warning: could not load ' + pkg + ' (' + e + ').\n' }); }
        }
        post('status', { text: 'Busy' }); ready = true; doRun(msg); while (queue.length) handle(queue.shift());
      })();
      return;
    }
    case 'var': {
      const j = M.var_json(msg.name);
      post('var', { name: msg.name, json: j, target: msg.target });
      return;
    }
    case 'termwidth': M._TERMW.set(0, msg.cols); return;
    case 'fsremove': M.fs_remove(msg.name); return;
  }
}

async function doRun(msg) {
  running = true;
  const t0 = performance.now();
  let ok = true;
  try {
    syncFS(msg.fsFiles);
    const bps = msg.bps || {};
    DEBUG = syncOK && Object.keys(bps).some(k => bps[k].length);
    // profiler: per-line timing needs the line hooks, so turn them on when profiling is on or about to be
    let prof = false;
    try { prof = !!M.profiling(); } catch (e) {}
    if (prof || /\bprofile\s*(\(\s*['"])?\s*(on|resume)\b/.test(msg.code || '')) DEBUG = true;
    if (syncOK) { syncXHR('GET', 'flag?id=intr'); syncXHR('GET', 'flag?id=bps'); }
    if (syncOK) M.dbg_set_json(JSON.stringify(bps));
    const files = msg.files || {};
    const target = msg.name || '';
    defineFiles(files, msg.mode === 'script' ? (msg.path || target + '.m') : null);
    let code;
    try {
      const known = JSON.parse(M.base_names_json());
      const r = MTranspiler.translate(msg.code, { name: target || 'command', mode: msg.mode, lineOffset: msg.lineOffset || 0, knownVars: known, debug: DEBUG, dbgFile: msg.path || (target + '.m') });
      if (r.kind === 'function') {
        if (msg.mode === 'command') throw new MTranspiler.MSyntaxError('Function definitions are not supported in the Command Window. Create a file instead.', 1, 1);
        // running a function file directly: call it with no arguments (like MATLAB's Run button)
        const fn = r.functions[0];
        code = r.code + `\ndef __main__(V):\n    _LN[0] = ${JSON.stringify(target)}\n    _ans(V, _call(${JSON.stringify(fn)}, [], 0), True)\n`;
      } else {
        code = r.code;
      }
    } catch (e) {
      post('out', { stream: 'err', text: syntaxErrorText(e, target, msg.mode) });
      ok = false;
    }
    if (ok) {
      let err;
      if (LOCAL) { const rr = await localRun(code); ok = rr[0]; err = rr[1]; }
      else { const res = M.run_python(code); ok = res.get(0); err = res.get(1); res.destroy(); }
      if (!ok) post('out', { stream: 'err', text: err });
    }
  } catch (e) {
    ok = false;
    post('out', { stream: 'err', text: 'Internal error: ' + (e && e.message || e) + '\n' });
  }
  let ws = '[]', dirty = '{}';
  try { ws = M.workspace_json(); dirty = M.fs_dirty_json(); } catch (e) { /* ignore */ }
  post('done', { id: msg.id, ok, ws, dirty, ms: performance.now() - t0 });
  running = false;
  while (queue.length && !running) handle(queue.shift());
}
let running = false;

self.onmessage = (ev) => handle(ev.data);
init();
