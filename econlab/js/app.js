/* app.js — EconLab desktop UI */
/* global CodeMirror, MTranspiler, MHelp, MFigures, Plotly */
(function () {
  'use strict';

  const APP_VERSION = '2.6.0';
  const DISCLAIMER_VERSION = '1';
  const VQ = '?v=' + APP_VERSION;
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const store = {
    get(k, d) { try { const v = localStorage.getItem('mlweb.' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('mlweb.' + k, JSON.stringify(v)); } catch (e) { /* quota or disabled */ } },
  };
  const MKEYWORDS = ['if', 'elseif', 'else', 'end', 'for', 'while', 'switch', 'case', 'otherwise', 'try', 'catch', 'function', 'return', 'break', 'continue', 'global', 'persistent'];

  const EXAMPLES = [
    { file: 'gioi_thieu.m', title: 'Làm quen: ma trận, vòng lặp, hàm, đồ thị', desc: 'Các thao tác cơ bản trong 10 phút', title_en: 'Getting started: matrices, loops, functions, plots', desc_en: 'The basics in 10 minutes' },
    { file: 'solow_ramsey.m', title: 'Solow & Ramsey: trạng thái dừng, sơ đồ pha, shooting', desc: 'fzero, ode45, quiver, đường k̇ = 0 và ċ = 0', title_en: 'Solow & Ramsey: steady state, phase diagram, shooting', desc_en: 'fzero, ode45, quiver, the k̇ = 0 and ċ = 0 loci' },
    { file: 'vfi_growth.m', title: 'Value Function Iteration: tăng trưởng ngẫu nhiên', desc: 'Tauchen, VFI vector hóa, hàm chính sách, mô phỏng', title_en: 'Value function iteration: stochastic growth', desc_en: 'Tauchen, vectorized VFI, policy functions, simulation' },
    { file: 'rbc_klein.m', title: 'RBC tuyến tính hóa: giải bằng QZ (Klein 2000)', desc: 'fsolve trạng thái dừng, ordqz, IRF, mô men', title_en: 'Linearized RBC solved with QZ (Klein 2000)', desc_en: 'fsolve for the steady state, ordqz, IRFs, moments' },
    { file: 'consumer_ge.m', title: 'Tối ưu & cân bằng tổng quát tĩnh', desc: 'fmincon, fsolve, fminsearch, Cournot, nền kinh tế trao đổi', title_en: 'Optimization & static general equilibrium', desc_en: 'fmincon, fsolve, fminsearch, Cournot, an exchange economy' },
    { file: 'aiyagari.m', title: 'Aiyagari (1994): tiết kiệm phòng ngừa & cân bằng', desc: 'Hộ gia đình không đồng nhất, phân phối dừng, fzero theo lãi suất', title_en: 'Aiyagari (1994): precautionary saving & equilibrium', desc_en: 'Heterogeneous households, stationary distribution, fzero on the interest rate' },
    { file: 'symbolic_growth.m', title: 'Tăng trưởng tân cổ điển bằng Symbolic Math', desc: 'syms, solve, jacobian, subs, latex: trạng thái dừng và tuyến tính hóa bằng biểu tượng', title_en: 'Neoclassical growth with Symbolic Math', desc_en: 'syms, solve, jacobian, subs, latex: symbolic steady state and linearization' },
    { file: 'rbc_dynare.mod', title: 'Dynare-mini: RBC có lao động (.mod)', desc: 'var/varexo/model/steady_state_model/shocks; steady, check, stoch_simul: IRF, mô men', title_en: 'Dynare-mini: RBC with labour (.mod)', desc_en: 'var/varexo/model/steady_state_model/shocks; steady, check, stoch_simul: IRFs, moments' },
    { file: 'nk_dynare.mod', title: 'Dynare-mini: New Keynesian 3 phương trình', desc: 'model(linear), nguyên tắc Taylor và điều kiện Blanchard–Kahn', title_en: 'Dynare-mini: three-equation New Keynesian model', desc_en: 'model(linear), Taylor principle and the Blanchard–Kahn conditions' },
    { file: 'ramsey_pf.mod', title: 'Dynare-mini: Ramsey perfect foresight', desc: 'initval/endval, cú sốc vĩnh viễn và tạm thời, perfect_foresight_solver, rplot', title_en: 'Dynare-mini: Ramsey under perfect foresight', desc_en: 'initval/endval, permanent and temporary shocks, perfect_foresight_solver, rplot' },
    { file: 'bang_du_lieu.m', title: 'Bảng dữ liệu (table) và hồi quy theo công thức', desc: 'readtable, lọc/sắp xếp, groupsummary, fitlm(T, \'y ~ x1*x2 + nhom\')', title_en: 'Tables and formula regressions', desc_en: 'readtable, filtering/sorting, groupsummary, fitlm(T, \'y ~ x1*x2 + group\')' },
    { file: 'chuoi_thoi_gian.m', title: 'Chuỗi thời gian: datetime, VAR, ARIMA', desc: 'Trục thời gian theo quý, varm/estimate/irf/forecast, arima và khoảng dự báo', title_en: 'Time series: datetime, VAR, ARIMA', desc_en: 'Quarterly time axis, varm/estimate/irf/forecast, arima with forecast intervals' },
    { file: 'uoc_luong_bayes.m', needs: ['nk_mo_phong.mod', 'nk_uoc_luong.mod'], title: 'Dynare-mini: ước lượng Bayes mô hình NK', desc: 'Mô phỏng dữ liệu, varobs, estimated_params, mode hậu nghiệm và Metropolis-Hastings', title_en: 'Dynare-mini: Bayesian estimation of an NK model', desc_en: 'Simulated data, varobs, estimated_params, posterior mode and Metropolis–Hastings' },
    { file: 'nk_mo_phong.mod', title: 'Dynare-mini: NK để mô phỏng dữ liệu', desc: 'Dùng trong ví dụ ước lượng Bayes (tạo dữ liệu)', title_en: 'Dynare-mini: NK model that simulates the data', desc_en: 'Used by the Bayesian estimation example (data generation)' },
    { file: 'nk_uoc_luong.mod', title: 'Dynare-mini: NK để ước lượng', desc: 'varobs, estimated_params, estimation(datafile=...)', title_en: 'Dynare-mini: NK model to estimate', desc_en: 'varobs, estimated_params, estimation(datafile=...)' },
    { file: 'rbc_bac2.mod', title: 'Dynare-mini: RBC xấp xỉ bậc 2', desc: 'order=2: hiệu chỉnh rủi ro, hệ số bậc hai, IRF tổng quát, mô phỏng có pruning', title_en: 'Dynare-mini: second-order RBC', desc_en: 'order=2: risk correction, second-order terms, generalized IRFs, pruned simulation' },
    { file: 'kiem_dinh.m', title: 'Kiểm định thống kê, nghiệm đơn vị và GARCH', desc: 'ttest2, ranksum, anova1, fitnlm, jbtest, adftest, kpsstest, archtest, garch; thử publish(\'kiem_dinh.m\')', title_en: 'Statistical tests, unit roots and GARCH', desc_en: 'ttest2, ranksum, anova1, fitnlm, jbtest, adftest, kpsstest, archtest, garch; try publish(\'kiem_dinh.m\')' },
    { file: 'ramsey_bvp.m', title: 'Ramsey thời gian liên tục (bvp4c) và tối ưu toàn cục', desc: 'bvp4c/bvpinit/deval cho đường yên ngựa; MultiStart, particleswarm', title_en: 'Continuous-time Ramsey (bvp4c) and global optimization', desc_en: 'bvp4c/bvpinit/deval for the saddle path; MultiStart, particleswarm' },
    { file: 'lap_trinh_doi_tuong.m', needs: ['MoHinhSolow.m'], title: 'Lập trình hướng đối tượng: lớp MoHinhSolow (classdef)', desc: 'properties, Dependent, methods, Static, lớp giá trị; lớp nằm trong MoHinhSolow.m', title_en: 'Object-oriented programming: the MoHinhSolow class (classdef)', desc_en: 'properties, Dependent, methods, Static, value classes; the class is in MoHinhSolow.m' },
    { file: 'MoHinhSolow.m', title: 'classdef MoHinhSolow', desc: 'Tệp định nghĩa lớp dùng trong ví dụ hướng đối tượng', title_en: 'classdef MoHinhSolow (Solow model class)', desc_en: 'Class definition used by the object-oriented example' },
    { file: 'chinh_sach_toi_uu.m', needs: ['nk_ramsey.mod', 'nk_discretion.mod'], title: 'Chính sách tiền tệ tối ưu: cam kết và tùy nghi', desc: 'ramsey_policy, discretionary_policy, planner_objective; so sánh IRF', title_en: 'Optimal monetary policy: commitment and discretion', desc_en: 'ramsey_policy, discretionary_policy, planner_objective; IRF comparison' },
    { file: 'nk_ramsey.mod', title: 'Dynare-mini: Ramsey (cam kết)', desc: 'planner_objective, ramsey_policy(planner_discount, instruments)', title_en: 'Dynare-mini: Ramsey policy (commitment)', desc_en: 'planner_objective, ramsey_policy(planner_discount, instruments)' },
    { file: 'nk_discretion.mod', title: 'Dynare-mini: chính sách tùy nghi', desc: 'discretionary_policy, conditional_variance_decomposition', title_en: 'Dynare-mini: discretionary policy', desc_en: 'discretionary_policy, conditional_variance_decomposition' },
    { file: 'dong_lien_ket.m', title: 'Đồng liên kết, VECM, EGARCH, chuỗi Markov, bộ lọc chu kỳ', desc: 'jcitest, egcitest, vecm, egarch, dtmc, bkfilter, hfilter, yyaxis', title_en: 'Cointegration, VECM, EGARCH, Markov chains, cycle filters', desc_en: 'jcitest, egcitest, vecm, egarch, dtmc, bkfilter, hfilter, yyaxis' },
    { file: 'hoc_may.m', title: 'Học máy cho kinh tế: PCA, k-means, LASSO', desc: 'pca, kmeans, gscatter, lasso với CV, fillmissing, jsonencode', title_en: 'Machine learning for economics: PCA, k-means, LASSO', desc_en: 'pca, kmeans, gscatter, cross-validated lasso, fillmissing, jsonencode' },
    { file: 'dieu_khien_toi_uu.m', title: 'Điều khiển tối ưu: hàm truyền, LQR, biên ổn định', desc: 'tf, feedback, step, stepinfo, bode, margin, dlqr', title_en: 'Optimal control: transfer functions, LQR, stability margins', desc_en: 'tf, feedback, step, stepinfo, bode, margin, dlqr' },
    { file: 'chuoi_va_so_nguyen.m', title: 'Kiểu string, số nguyên và deal', desc: 'mảng string, + nối chuỗi, split/join; int8/int32 bão hòa và làm tròn; [s.f] = deal(...)', title_en: 'Strings, integers and deal', desc_en: 'string arrays, + concatenation, split/join; saturating int8/int32 and rounding; [s.f] = deal(...)' },
    { file: 'go_loi.m', title: 'Trình gỡ lỗi: breakpoint, K>>, Step, input', desc: 'Bấm lề trái để đặt breakpoint rồi Run; input() hỏi giá trị từ Command Window', title_en: 'The debugger: breakpoints, K>>, Step, input', desc_en: 'Click the left margin to set a breakpoint, then Run; input() asks for a value in the Command Window' },
    { file: 'aiyagari_egm.m', title: 'Aiyagari bằng EGM và phân phối Young', desc: 'rouwenhorst, điểm lưới nội sinh, young_transition, markov_stationary, hệ số Gini; thử profile on', title_en: 'Aiyagari with EGM and the Young distribution', desc_en: 'rouwenhorst, endogenous grid points, young_transition, markov_stationary, Gini; try profile on' },
    { file: 'zlb_occbin.mod', title: 'Dynare-mini: cận dưới lãi suất 0 (occbin)', desc: 'Phương trình có nhãn bind/relax, occbin_constraints, shocks(surprise), occbin_solver, occbin_graph', title_en: 'Dynare-mini: the zero lower bound (occbin)', desc_en: 'bind/relax equation tags, occbin_constraints, shocks(surprise), occbin_solver, occbin_graph' },
    { file: 'huggett_hact.m', title: 'Huggett thời gian liên tục (Achdou–Moll, HACT)', desc: 'Ma trận thưa: spdiags, speye, A\\b, phân phối dừng A\'g = 0, spy', title_en: 'Continuous-time Huggett (Achdou–Moll, HACT)', desc_en: 'Sparse matrices: spdiags, speye, A\\b, stationary distribution A\'g = 0, spy' },
  ];

  // ======================================================== state
  const state = {
    files: {},            // name -> { text?: string, b64?: string }
    saved: {},            // name -> last saved text (for dirty markers)
    docs: {},             // name -> CodeMirror.Doc
    tabs: [],             // [{kind:'file'|'var', name}]
    active: -1,
    busy: false,
    ready: false,
    runId: 0,
    queue: [],
    hist: store.get('hist', []),
    histPos: -1,
    builtins: [],
    ws: [],
    wsSel: new Set(),
    selFile: null,
    figs: {},             // id -> {tab, panel, data, float}
    figOrder: [],
    activeFig: null,
    fontSize: store.get('font', 13),
    dirHandle: null,
    fsVersion: 0,
    sentFsVersion: -1,
  };
  window.__mlstate = state;   // for automated UI tests

  // ======================================================== worker
  let worker = null;
  // ======================================================== sync channel (sw.js): input, pause, debugger, Stop
  async function registerSync() {
    if (!('serviceWorker' in navigator) || !window.isSecureContext) return;
    try {
      await navigator.serviceWorker.register('sw.js', { scope: './' });
      await Promise.race([navigator.serviceWorker.ready, new Promise(r => setTimeout(r, 3000))]);
      if (!navigator.serviceWorker.controller) {
        await Promise.race([new Promise(r => navigator.serviceWorker.addEventListener('controllerchange', r, { once: true })), new Promise(r => setTimeout(r, 2000))]);
      }
    } catch (e) { /* no sync channel: input/debugger unavailable */ }
  }
  const syncBase = () => (state.localURL ? state.localURL + '/sync/' : '__mlsync__/');
  const syncHdr = () => (state.localURL ? { 'X-EconLab-Token': store.get('localtoken', '') } : {});
  function syncSend(id, body) {
    return fetch(syncBase() + 'send?id=' + encodeURIComponent(id), { method: 'POST', headers: syncHdr(), body: body, cache: 'no-store' }).catch(() => {});
  }
  function syncFlag(id, body) {
    return fetch(syncBase() + 'setflag?id=' + encodeURIComponent(id), { method: 'POST', headers: syncHdr(), body: body, cache: 'no-store' }).catch(() => {});
  }
  // ======================================================== local engine (econlab_local.py on this computer)
  const LOCAL_DEFAULT = 'http://127.0.0.1:8770';
  const LOCAL_PY = 'local/econlab_local.py';
  const LOCAL_NEED = '1.1';   // econlab_local.py version this page needs
  async function pingLocal(url) {
    try {
      const r = await Promise.race([fetch(url + '/ping', { cache: 'no-store', headers: { 'X-EconLab-Token': store.get('localtoken', '') } }), new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), 2500))]);
      return r.ok ? await r.json() : null;
    } catch (e) { return null; }
  }
  const verLess = (a, b) => { const x = String(a).split('.').map(Number), y = String(b).split('.').map(Number); for (let i = 0; i < 3; i++) { if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) < (y[i] || 0); } return false; };
  function localHelp() {
    const dl = new URL(LOCAL_PY, location.href).href;
    appendOut(L(`Chạy trên máy: chưa thấy bộ máy cục bộ ở ${LOCAL_DEFAULT}.
  1. Tải ${dl}
  2. Cài Python 3.9+ rồi mở Terminal (Windows: PowerShell) và gõ:
       pip install numpy scipy sympy pandas openpyxl
       python econlab_local.py --dir "thư_mục_dữ_liệu"
  3. Bấm lại nút "Chạy trên máy" và dán mã truy cập (dòng "Access code" trong Terminal; chỉ cần một lần). Chrome có thể hỏi quyền truy cập mạng cục bộ: chọn Cho phép.
Khi chạy trên máy, code dùng Python của bạn (nhanh hơn, không giới hạn 4 GB), và mọi tệp trong thư mục dữ liệu đọc được trực tiếp theo tên, vd. readtable('du_lieu_lon.csv'). Safari chưa hỗ trợ; dùng Chrome, Edge hoặc Firefox.
`, `Run on this computer: no local engine found at ${LOCAL_DEFAULT}.
  1. Download ${dl}
  2. Install Python 3.9+, open a terminal (Windows: PowerShell) and type:
       pip install numpy scipy sympy pandas openpyxl
       python econlab_local.py --dir "your_data_folder"
  3. Press "Run on this computer" again and paste the access code (the "Access code" line in the terminal; needed only once). Chrome may ask for permission to access devices on your local network: choose Allow.
On your computer, code runs with your Python (faster, no 4 GB limit), and every file in the data folder can be read by name, e.g. readtable('big_data.csv'). Safari is not supported; use Chrome, Edge or Firefox.
`), 'info');
  }
  async function toggleLocal() {
    if (state.busy) { appendOut(L('Hãy đợi chương trình đang chạy xong (hoặc bấm Stop).\n', 'Wait for the running program to finish (or press Stop).\n'), 'warn'); return; }
    if (state.localURL) {
      state.localURL = ''; store.set('local', '');
      appendOut(L('Chuyển về chạy trong trình duyệt. Workspace được làm mới.\n', 'Back to running in the browser. The Workspace starts fresh.\n'), 'info');
      restartEngine(); return;
    }
    const url = store.get('localurl', LOCAL_DEFAULT);
    let p = await pingLocal(url);
    if (!p) { localHelp(); return; }
    if (verLess(p.econlab, LOCAL_NEED)) {
      appendOut(L(`Bản econlab_local.py trên máy bạn (${p.econlab}) đã cũ; trang cần bản ${LOCAL_NEED}. Hãy tải lại ${new URL(LOCAL_PY, location.href).href} rồi chạy lại.\n`, `The econlab_local.py on your computer (${p.econlab}) is out of date; this page needs ${LOCAL_NEED}. Download ${new URL(LOCAL_PY, location.href).href} again and restart it.\n`), 'err');
      return;
    }
    if (!p.auth) {
      const code = prompt(L('Nhập mã truy cập mà econlab_local.py in ra trong cửa sổ Terminal (dòng "Access code"):', 'Enter the access code that econlab_local.py printed in the terminal (the "Access code" line):'));
      if (!code) return;
      store.set('localtoken', code.trim());
      p = await pingLocal(url);
      if (!p || !p.auth) { appendOut(L('Mã truy cập không đúng.\n', 'Wrong access code.\n'), 'err'); store.set('localtoken', ''); return; }
    }
    state.localURL = url; store.set('local', url);
    appendOut(L(`Đã kết nối bộ máy trên máy của bạn (Python ${p.python}). Thư mục dữ liệu: ${p.dir}\n`, `Connected to the engine on your computer (Python ${p.python}). Data folder: ${p.dir}\n`), 'info');
    restartEngine();
  }
  function restartEngine() {
    if (worker) worker.terminate();
    state.busy = false; state.queue = []; setBusy(false); renderWorkspace([]);
    startWorker();
  }
  function setPrompt(txt) { $('#cmd-line .prompt').textContent = txt; }
  function setWaiting(on) { $('#cmd').classList.toggle('waiting', !!on); }
  function onInputReq(j) {
    state.inputMode = j;
    if (j.prompt) appendOut(j.prompt, 'out');
    setPrompt(j.kind === 'pause' ? '' : '');
    setWaiting(true);
    const ta = cmdInputEl();
    ta.placeholder = j.kind === 'pause' ? L('Nhấn Enter để tiếp tục…', 'Press Enter to continue…') : L('Nhập giá trị rồi nhấn Enter', 'Type a value and press Enter');
    ta.focus();
  }
  function answerInput(v) {
    const j = state.inputMode;
    state.inputMode = null;
    cmdInputEl().placeholder = '';
    setWaiting(!!state.debug);
    setPrompt(state.debug ? 'K>>' : '>>');
    if (j && j.kind !== 'pause') appendOut(v + '\n', 'echo');
    syncSend('input', v);
  }

  // ---- breakpoints (red dots in the editor's left gutter) and the debugger
  state.bps = store.get('bps', {});
  state.bpcond = store.get('bpcond', {});
  state.dbIfErr = store.get('dbiferr', false);
  function bpMarker(cond) { const d = document.createElement('div'); d.className = 'ml-bp-dot' + (cond ? ' cond' : ''); if (cond) d.dataset.cond = cond; d.title = cond ? L('Breakpoint có điều kiện: ', 'Conditional breakpoint: ') + cond + L(' (nhấp phải để sửa, nhấp để bỏ)', ' (right-click to edit, click to remove)') : L('Breakpoint (bấm để bỏ; nhấp phải để đặt điều kiện)', 'Breakpoint (click to remove; right-click to add a condition)'); return d; }
  function bpsJSON() {
    const o = {};
    for (const [n, l] of Object.entries(state.bps)) if (l.length) o[n] = l.map(x => (state.bpcond[n] && state.bpcond[n][x]) ? [x, state.bpcond[n][x]] : x);
    if (state.dbIfErr) o['\u0000iferr'] = [1];
    return o;
  }
  function condBp(line, preset) {
    const t = activeTab();
    if (!t || t.kind !== 'file' || !t.name.endsWith('.m')) return;
    const n = t.name;
    const old = (state.bpcond[n] || {})[line + 1] || '';
    const c = preset != null ? preset : prompt(L('Điều kiện dừng (biểu thức MATLAB, ví dụ k == 10 hoặc any(isnan(x))). Để trống: breakpoint thường.', 'Stop condition (a MATLAB expression, e.g. k == 10 or any(isnan(x))). Leave empty for a plain breakpoint.'), old);
    if (c === null) return;
    if (!cm.getLine(line).trim()) { appendOut(L('Không đặt được breakpoint ở dòng trống.\n', 'A breakpoint cannot be set on an empty line.\n'), 'info'); return; }
    state.bpcond[n] = state.bpcond[n] || {};
    if (c.trim()) state.bpcond[n][line + 1] = c.trim(); else delete state.bpcond[n][line + 1];
    cm.setGutterMarker(line, 'ml-bp', bpMarker(c.trim()));
    store.set('bpcond', state.bpcond);
    saveBps();
  }
  function docBps(doc) {
    const out = [];
    let n = 0;
    doc.eachLine((h) => { n++; if (h.gutterMarkers && h.gutterMarkers['ml-bp']) out.push(n); });
    return out;
  }
  function saveBps() {
    for (const [n, d] of Object.entries(state.docs)) if (n.endsWith('.m')) {
      const l = docBps(d); if (l.length) state.bps[n] = l; else delete state.bps[n];
      // conditions travel with their markers when lines are inserted or deleted above them
      const cs = {}; let k = 0;
      d.eachLine((h) => { k++; const g = h.gutterMarkers && h.gutterMarkers['ml-bp']; if (g && g.dataset && g.dataset.cond) cs[k] = g.dataset.cond; });
      if (Object.keys(cs).length) state.bpcond[n] = cs; else delete state.bpcond[n];
    }
    for (const n of Object.keys(state.bps)) if (!state.files[n]) delete state.bps[n];
    store.set('bps', state.bps);
    renderDbgBar();
    // tell a running or paused engine about the new breakpoints
    for (const n of Object.keys(state.bpcond)) { const ls = new Set(state.bps[n] || []); for (const l of Object.keys(state.bpcond[n])) if (!ls.has(+l)) delete state.bpcond[n][l]; }
    store.set('bpcond', state.bpcond);
    if (state.busy && state.sync) {
      const j = JSON.stringify(bpsJSON());
      if (state.debug) syncSend('dbg', 'bps:' + j); else syncFlag('bps', j);
    }
  }
  function applyBps(name) {
    const d = state.docs[name];
    if (!d || d._bpDone) return;
    d._bpDone = true;
    for (const l of state.bps[name] || []) if (l - 1 < d.lineCount()) cm.setGutterMarker(l - 1, 'ml-bp', bpMarker((state.bpcond[name] || {})[l]));
  }
  function toggleBp(line) {
    const t = activeTab();
    if (!t || t.kind !== 'file' || !t.name.endsWith('.m')) return;
    let info = cm.lineInfo(line);
    let has = info.gutterMarkers && info.gutterMarkers['ml-bp'];
    if (!has) {
      // like MATLAB: a breakpoint on a line without a statement moves to the next executable line
      let l = line;
      while (l < cm.lineCount() && /^\s*(end|else|otherwise|catch|function\b.*|%.*|\.\.\..*)?\s*[;,]?\s*$/.test(cm.getLine(l)) && !/^\s*$/.test(cm.getLine(line))) l++;
      if (l < cm.lineCount() && l !== line) { line = l; info = cm.lineInfo(line); has = info.gutterMarkers && info.gutterMarkers['ml-bp']; }
    }
    if (!has && !cm.getLine(line).trim()) { appendOut(L('Không đặt được breakpoint ở dòng trống.\n', 'A breakpoint cannot be set on an empty line.\n'), 'info'); return; }
    cm.setGutterMarker(line, 'ml-bp', has ? null : bpMarker());
    saveBps();
  }
  function bpsPayload() { saveBps(); return bpsJSON(); }
  function clearAllBps() {
    for (const d of Object.values(state.docs)) d.eachLine((h) => { if (h.gutterMarkers && h.gutterMarkers['ml-bp']) { const ln = d.getLineNumber(h); if (d === cm.getDoc()) cm.setGutterMarker(ln, 'ml-bp', null); else delete h.gutterMarkers['ml-bp']; } });
    state.bps = {}; state.bpcond = {}; store.set('bps', {}); store.set('bpcond', {}); renderDbgBar();
  }
  let dbLineHandle = null;
  function clearDbLine() {
    if (dbLineHandle) { try { cm.removeLineClass(dbLineHandle.h, 'background', 'ml-dbline'); cm.setGutterMarker(dbLineHandle.h, 'ml-lint', null); } catch (e) { /* */ } dbLineHandle = null; }
  }
  function onDbStop(j) {
    state.debug = j;
    clearDbLine();
    if (state.files[j.file]) {
      openFile(j.file, j.line);
      const h = cm.getLineHandle(j.line - 1);
      if (h) { cm.addLineClass(h, 'background', 'ml-dbline'); const a = document.createElement('div'); a.className = 'ml-dbarrow'; a.textContent = '➜'; cm.setGutterMarker(h, 'ml-lint', a); dbLineHandle = { h }; }
    }
    state.dbStack = j.stack || []; state.dbFrame = 0;
    appendOut(j.reason === 'error' ? L(`Dừng vì lỗi ở ${j.file} dòng ${j.line} (dbstop if error). Xem biến ở dấu nhắc K>>; Continue hoặc Quit sẽ kết thúc với lỗi này.\n`, `Stopped on an error in ${j.file} at line ${j.line} (dbstop if error). Inspect variables at the K>> prompt; Continue or Quit ends with this error.\n`) : L(`Dừng ở ${j.file} dòng ${j.line}${j.fn && j.fn !== j.file.replace(/\.m$/, '').split('/').pop() ? ' (hàm ' + j.fn + ')' : ''}. Gõ lệnh ở dấu nhắc K>> hoặc dùng nút Continue / Step.\n`, `Stopped in ${j.file} at line ${j.line}${j.fn && j.fn !== j.file.replace(/\.m$/, '').split('/').pop() ? ' (function ' + j.fn + ')' : ''}. Type commands at the K>> prompt or use Continue / Step.\n`), 'info');
    try { renderWorkspace(JSON.parse(j.ws)); } catch (e) { /* */ }
    setPrompt('K>>'); setWaiting(true); renderDbgBar();
    cmdInputEl().focus();
  }
  function onDbFrame(j) {
    state.dbFrame = j.k;
    clearDbLine();
    if (state.files[j.file]) {
      openFile(j.file, j.line);
      const h = cm.getLineHandle(j.line - 1);
      if (h) { cm.addLineClass(h, 'background', 'ml-dbline'); const a = document.createElement('div'); a.className = 'ml-dbarrow'; a.textContent = j.k ? '▷' : '➜'; cm.setGutterMarker(h, 'ml-lint', a); dbLineHandle = { h }; }
    }
    try { renderWorkspace(JSON.parse(j.ws)); } catch (e) { /* */ }
    renderDbgBar();
  }
  function dbCommand(cmd) {
    if (!state.debug) return;
    if (cmd === 'up' || cmd === 'down' || cmd.startsWith('frame:')) { syncSend('dbg', cmd); return; }
    if (cmd !== 'eval') { state.debug = null; clearDbLine(); setPrompt('>>'); setWaiting(false); renderDbgBar(); }
    syncSend('dbg', cmd);
  }
  function renderDbgBar() {
    let bar = $('#dbg-bar');
    if (!bar) {
      bar = document.createElement('div'); bar.id = 'dbg-bar';
      $('#editor-title').after(bar);
      bar.addEventListener('click', (e) => { const b = e.target.closest('[data-dbg]'); if (!b) return; const c = b.dataset.dbg; if (c === 'clear') clearAllBps(); else dbCommand(c); });
      bar.addEventListener('change', (e) => { if (e.target.id === 'dbg-stack') dbCommand('frame:' + e.target.value); });
    }
    const nb = Object.values(state.bps).reduce((a, l) => a + l.length, 0) + (state.dbIfErr ? 1 : 0);
    if (state.debug) {
      const stk = state.dbStack || [];
      const sel = stk.length > 1 ? `<label class="dbg-stk">Function Call Stack: <select id="dbg-stack">${stk.map((f, k) => L(`<option value="${k}"${k === (state.dbFrame || 0) ? ' selected' : ''}>${esc(f.fn)} (dòng ${f.line})</option>`, `<option value="${k}"${k === (state.dbFrame || 0) ? ' selected' : ''}>${esc(f.fn)} (${L('dòng', 'line')} ${f.line})</option>`)).join('')}</select></label>` : '';
      bar.innerHTML = '<button data-dbg="cont" title="Continue (F5)">▶ Continue</button><button data-dbg="step" title="Step (F10)">↷ Step</button><button data-dbg="in" title="Step In (F11)">↓ Step In</button><button data-dbg="out" title="Step Out (Shift+F11)">↑ Step Out</button><button data-dbg="quit" title="Quit Debugging (Shift+F5)">■ Quit</button>' + sel;
    } else if (nb) {
      bar.innerHTML = `<span class="dbg-n">● ${nb - (state.dbIfErr ? 1 : 0)} breakpoint${state.dbIfErr ? L(' · dừng khi có lỗi', ' · stop on errors') : ''}</span><button data-dbg="clear" title="${L('Xóa mọi breakpoint', 'Clear all breakpoints')}">${L('Xóa', 'Clear')}</button>`;
    } else bar.innerHTML = '';
  }

  function startWorker() {
    state.ready = false;
    setStatus(L('Đang khởi động bộ máy…', 'Starting the engine…'), true);
    worker = new Worker('js/worker.js' + VQ + '&lang=' + (window.ML_LANG || 'vi') + (state.localURL ? '&local=' + encodeURIComponent(state.localURL) + '&ltok=' + encodeURIComponent(store.get('localtoken', '')) : ''));
    const lb = $('#btn-local'); if (lb) lb.classList.toggle('on', !!state.localURL);
    worker.onmessage = (ev) => onWorker(ev.data);
    worker.onerror = (e) => { printErr(L('Lỗi bộ máy: ', 'Engine error: ') + (e.message || e) + '\n'); };
  }
  function onWorker(m) {
    switch (m.type) {
      case 'status': setStatus(m.text, true, m.progress); if (m.progress == null) $('#st-progress').classList.remove('on'); break;
      case 'ready':
        state.ready = true;
        state.builtins = m.builtins || [];
        state.sync = !!m.sync;
        state.sentFsVersion = -1;
        setStatus('Ready', false);
        $('#st-engine').textContent = m.local ? L('Bộ máy: Python trên máy này', 'Engine: Python on this computer') : 'Engine: NumPy/SciPy (WebAssembly)';
        sendTermWidth();
        pump();
        break;
      case 'fatal':
        if (m.local) {
          printErr(L('Không dùng được bộ máy trên máy của bạn: ', 'The engine on your computer could not be used: ') + m.text + L('\nChuyển về chạy trong trình duyệt (Workspace làm mới).\n', '\nGoing back to running in the browser (the Workspace starts fresh).\n'));
          state.localURL = ''; store.set('local', ''); restartEngine(); break;
        }
        setStatus(L('Không khởi động được bộ máy', 'The engine could not start'), false);
        printErr(L('Không khởi động được bộ máy tính toán: ', 'The computing engine could not start: ') + m.text + L('\nHãy kiểm tra kết nối mạng (lần đầu cần tải khoảng 30 MB) rồi tải lại trang.\n', '\nCheck your internet connection (the first visit downloads about 30 MB) and reload the page.\n'));
        break;
      case 'out': appendOut(m.text, m.stream); break;
      case 'inputreq': onInputReq(JSON.parse(m.json)); break;
      case 'dbstop': onDbStop(JSON.parse(m.json)); break;
      case 'dbvars': try { renderWorkspace(JSON.parse(m.json)); } catch (e) { /* */ } break;
      case 'dbframe': onDbFrame(JSON.parse(m.json)); break;
      case 'clc': clearCmd(); break;
      case 'help': printHelp(m.name); break;
      case 'figs': onFigs(JSON.parse(m.json)); break;
      case 'savefig': {
        const j = JSON.parse(m.json);
        savePng(j.fig, j.name);
        break;
      }
      case 'var': if (m.target === 'complete') { const r = state.pendingFields; state.pendingFields = null; if (r) r(JSON.parse(m.json)); } else renderVar(m.name, JSON.parse(m.json)); break;
      case 'done': onDone(m); break;
    }
  }
  function sendTermWidth() {
    const cmd = $('#cmd');
    if (!worker || !cmd) return;
    const cw = measureCharWidth();
    const cols = Math.max(40, Math.floor((cmd.clientWidth - 30) / cw));
    worker.postMessage({ type: 'termwidth', cols });
  }
  let _cw = 0;
  function measureCharWidth() {
    if (_cw) return _cw;
    const s = document.createElement('span');
    s.style.cssText = 'font-family:' + getComputedStyle(document.body).getPropertyValue('--mono') + ';font-size:' + state.fontSize + 'px;position:absolute;visibility:hidden';
    s.textContent = 'x'.repeat(100);
    document.body.appendChild(s); _cw = s.getBoundingClientRect().width / 100; s.remove();
    return _cw || 7.5;
  }

  function fsPayload() {
    if (state.sentFsVersion === state.fsVersion) return null;
    const out = {};
    for (const [n, f] of Object.entries(state.files)) {
      if (n.endsWith('.m')) continue;
      out[n] = f.b64 != null ? f.b64 : b64encode(f.text || '');
    }
    state.sentFsVersion = state.fsVersion;
    return out;
  }
  function mfiles() {
    const out = {};
    for (const [n, f] of Object.entries(state.files)) if (n.endsWith('.m')) out[n] = currentText(n);
    return out;
  }
  function submit(job) { state.queue.push(job); pump(); }
  function pump() {
    if (!state.ready || state.busy || !state.queue.length) return;
    const job = state.queue.shift();
    state.busy = true;
    state.runId++;
    job.id = state.runId;
    state.currentJob = job;
    if (job.before) job.before();
    if (job.echo) appendOut(job.echo, 'echo');
    setBusy(true);
    clearErrLines();
    worker.postMessage({ type: 'run', id: job.id, mode: job.mode, code: job.code, name: job.name || '', path: job.path || '', lineOffset: job.lineOffset || 0, files: mfiles(), fsFiles: fsPayload(), bps: bpsPayload() });
  }
  function onDone(m) {
    if (state.debug || state.inputMode) { state.debug = null; state.inputMode = null; clearDbLine(); setPrompt('>>'); setWaiting(false); renderDbgBar(); cmdInputEl().placeholder = ''; }
    if (state.stopTimer) { clearTimeout(state.stopTimer); state.stopTimer = null; }
    state.busy = false;
    setBusy(false);
    try { renderWorkspace(JSON.parse(m.ws)); } catch (e) { /* ignore */ }
    try {
      const dirty = JSON.parse(m.dirty || '{}');
      const dels = dirty['\u0000del'] || [];
      delete dirty['\u0000del'];
      for (const n of dels) { if (state.files[n]) { closeTabByName(n, true); delete state.files[n]; delete state.saved[n]; delete state.docs[n]; } }
      if (dels.length) { state.fsVersion++; persistAll(); renderFiles(); }
      const names = Object.keys(dirty);
      if (names.length) {
        for (const n of names) {
          const isText = /\.(csv|txt|dat|m|mod|json|tex|md|html)$/i.test(n);
          state.files[n] = isText ? { text: b64decode(dirty[n]) } : { b64: dirty[n] };
          state.saved[n] = state.files[n].text;
          persistFile(n);
        }
        state.sentFsVersion = state.fsVersion;
        renderFiles();
      }
    } catch (e) { /* ignore */ }
    refreshOpenVars();
    if (state.currentJob && state.currentJob.after) state.currentJob.after(m.ok);
    state.currentJob = null;
    pump();
  }
  function stopRun() {
    if (!state.busy) return;
    if (state.sync) {
      if (state.debug) { dbCommand('quit'); return; }
      // ask the engine to stop at the next loop iteration or statement; keep the workspace
      syncFlag('intr', '1');
      syncSend('*', '\u0000INTR');
      if (!state.stopTimer) state.stopTimer = setTimeout(() => { state.stopTimer = null; if (state.busy) hardStop(); }, 4000);
      return;
    }
    hardStop();
  }
  function hardStop() {
    if (state.localURL) {
      appendOut(L('Đang dừng trên máy của bạn… (một phép tính NumPy dài sẽ dừng khi nó xong)\n', 'Stopping on your computer… (a long NumPy call stops when it finishes)\n'), 'warn');
      syncFlag('intr', '1');
      return;
    }
    worker.terminate();
    state.busy = false;
    state.queue = [];
    setBusy(false);
    appendOut(L('\nOperation terminated by user. (Bộ máy được khởi động lại — Workspace đã bị xóa.)\n', '\nOperation terminated by user. (The engine was restarted; the Workspace was cleared.)\n'), 'warn');
    renderWorkspace([]);
    startWorker();
  }
  function setBusy(b) {
    $$('[data-act="stop"]').forEach(x => { x.disabled = !b; });
    $('#cmd').classList.toggle('busy', b);
    const st = $('#st-busy');
    st.textContent = b ? 'Busy' : (state.ready ? 'Ready' : st.textContent);
    st.classList.toggle('busy', b);
  }
  function setStatus(text, busy, progress) {
    const st = $('#st-busy');
    st.textContent = text;
    st.classList.toggle('busy', !!busy);
    const pr = $('#st-progress');
    if (progress != null && busy) { pr.classList.add('on'); $('#st-bar').style.width = progress + '%'; }
    else pr.classList.remove('on');
  }

  // ======================================================== base64 helpers
  function b64encode(str) {
    const bytes = new TextEncoder().encode(str);
    let bin = '';
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(bin);
  }
  function b64decode(b64) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new TextDecoder().decode(bytes);
  }
  function b64ToBlob(b64, type) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Blob([bytes], { type: type || 'application/octet-stream' });
  }

  // ======================================================== command window
  const cmdOut = () => $('#cmd-out');
  let pendingOut = [];
  let outScheduled = false;
  // resize a figure only while it is displayed (Plotly rejects hidden divs with an unhandled promise)
  function pResize(el) {
    try { if (el && el.offsetParent !== null && el._fullLayout) { const r = Plotly.Plots.resize(el); if (r && r.catch) r.catch(() => {}); } } catch (e) { /* */ }
  }
  function appendOut(text, stream) {
    if (state.capture) { if (stream === 'err') state.capture.err += text; else if (stream !== 'echo') state.capture.out += text; }
    pendingOut.push([text, stream || 'out']);
    if (!outScheduled) { outScheduled = true; requestAnimationFrame(flushOut); }
  }
  function flushOut() {
    outScheduled = false;
    const box = cmdOut();
    const frag = document.createDocumentFragment();
    for (const [text, stream] of pendingOut) {
      const span = document.createElement('span');
      if (stream === 'err') {
        span.className = 'err';
        span.innerHTML = linkifyErrors(esc(text));
      } else if (stream === 'warn') {
        span.className = 'warn'; span.textContent = text;
      } else if (stream === 'echo') {
        span.className = 'echo'; span.textContent = text;
      } else if (stream === 'info') {
        span.className = 'info'; span.innerHTML = text;
      } else if (stream === 'html') {
        span.innerHTML = text;
      } else span.textContent = text;
      frag.appendChild(span);
    }
    pendingOut = [];
    box.appendChild(frag);
    while (box.childNodes.length > 4000) box.removeChild(box.firstChild);
    const cmd = $('#cmd');
    cmd.scrollTop = cmd.scrollHeight;
  }
  function linkifyErrors(html) {
    html = html.replace(/Error in ([A-Za-z]\w*) \(line (\d+)\)/g, (m, f, l) => {
      markErrLine(f, +l);
      return `Error in <a href="#" data-goto="${f}:${l}">${f}</a> (<a href="#" data-goto="${f}:${l}">line ${l}</a>)`;
    });
    html = html.replace(/Error: File: ([\w.]+)\.m Line: (\d+) Column: (\d+)/g, (m, f, l, c) => {
      markErrLine(f, +l);
      return `Error: File: <a href="#" data-goto="${f}:${l}">${f}.m</a> Line: ${l} Column: ${c}`;
    });
    return html;
  }
  function printErr(t) { appendOut(t, 'err'); }
  function clearCmd() { pendingOut = []; cmdOut().innerHTML = ''; }

  function cmdInputEl() { return $('#cmd-input'); }
  function autoGrow() { const ta = cmdInputEl(); ta.style.height = 'auto'; ta.style.height = ta.scrollHeight + 'px'; }

  function debugCommand(v) {
    const t = v.trim();
    appendOut('K>> ' + v + '\n', 'echo');
    if (!t) return;
    if (/^dbcont\s*;?$/.test(t)) return dbCommand('cont');
    if (/^dbquit\s*;?$/.test(t)) return dbCommand('quit');
    if (/^dbstep\s+in\s*;?$/.test(t)) return dbCommand('in');
    if (/^dbstep\s+out\s*;?$/.test(t)) return dbCommand('out');
    if (/^dbstep\s*;?$/.test(t)) return dbCommand('step');
    if (/^dbup\s*;?$/.test(t)) return dbCommand('up');
    if (/^dbdown\s*;?$/.test(t)) return dbCommand('down');
    if (!state.hist.length || state.hist[state.hist.length - 1] !== t) state.hist.push(t);
    syncSend('dbg', 'eval:' + v);
  }
  function runCommand(text) {
    const t = text.replace(/\s+$/, '');
    if (!t.trim()) { appendOut('>> \n', 'echo'); return; }
    if (!state.hist.length || state.hist[state.hist.length - 1] !== t) { state.hist.push(t); if (state.hist.length > 300) state.hist.shift(); store.set('hist', state.hist); }
    state.histPos = -1;
    renderHist();
    // UI-side commands
    const echoNow = () => appendOut('>> ' + t + '\n', 'echo');
    const mDb = /^\s*dbstop\s+(?:in\s+)?([\w./]+?)(?:\.m)?\s+at\s+(\d+)\s*;?\s*$/.exec(t);
    if (mDb) { echoNow(); const f = mDb[1] + '.m'; if (!state.files[f]) { appendOut(`Error: File '${f}' not found.\n`, 'err'); return; } openFile(f); toggleBp(+mDb[2] - 1); return; }
    const mDbIf = /^\s*dbstop\s+(?:in\s+)?([\w./]+?)(?:\.m)?\s+at\s+(\d+)\s+if\s+(.+?)\s*;?\s*$/.exec(t);
    if (mDbIf) { echoNow(); const f = mDbIf[1] + '.m'; if (!state.files[f]) { appendOut(`Error: File '${f}' not found.\n`, 'err'); return; } openFile(f); condBp(+mDbIf[2] - 1, mDbIf[3]); return; }
    if (/^\s*dbstop\s+if\s+error\s*;?\s*$/.test(t)) { echoNow(); state.dbIfErr = true; store.set('dbiferr', true); saveBps(); return; }
    if (/^\s*dbclear\s+if\s+error\s*;?\s*$/.test(t)) { echoNow(); state.dbIfErr = false; store.set('dbiferr', false); saveBps(); return; }
    if (/^\s*dbclear\s+all\s*;?\s*$/.test(t)) { echoNow(); clearAllBps(); state.dbIfErr = false; store.set('dbiferr', false); renderDbgBar(); return; }
    if (/^\s*dbstatus\s*;?\s*$/.test(t)) { echoNow(); saveBps(); const e = Object.entries(state.bps); appendOut((e.length ? e.map(([f, l]) => `Breakpoint for ${f.replace(/\.m$/, '')} is on line ${l.map(x => (state.bpcond[f] && state.bpcond[f][x]) ? x + ' (if ' + state.bpcond[f][x] + ')' : x).join(', ')}.`).join('\n') + '\n' : (state.dbIfErr ? '' : 'No breakpoints.\n')) + (state.dbIfErr ? 'Stop if error.\n' : '')); return; }
    const mPub = /^\s*publish\s*(?:\(\s*['"]([\w./-]+)['"][^)]*\)|\s+([\w./-]+))\s*;?\s*$/.exec(t);
    if (mPub) { echoNow(); publishFile(mPub[1] || mPub[2]); return; }
    const mHelp = /^\s*(help|doc)\s*([\w.]*)\s*;?\s*$/.exec(t);
    if (mHelp) { echoNow(); if (mHelp[1] === 'doc') openHelpBrowser(mHelp[2]); else printHelp(mHelp[2]); return; }
    if (/^\s*clc\s*;?\s*$/.test(t)) { clearCmd(); return; }
    const mEdit = /^\s*(edit|open)\s+([\w.]+)\s*;?\s*$/.exec(t);
    if (mEdit) { echoNow(); let n = mEdit[2]; if (!/\.\w+$/.test(n)) n += '.m'; if (!state.files[n]) createFile(n, n.endsWith('.m') ? templateFor(n) : ''); openFile(n); return; }
    if (/^\s*(dir|ls|what)\s*;?\s*$/.test(t)) { echoNow(); appendOut('\n' + Object.keys(state.files).sort().join('  ') + '\n\n'); return; }
    if (/^\s*type\s+[\w.]+/.test(t)) { echoNow(); let n = t.trim().split(/\s+/)[1].replace(/;$/, ''); if (!state.files[n] && state.files[n + '.m']) n += '.m'; appendOut(state.files[n] ? '\n' + currentText(n) + '\n' : `Error: File '${n}' not found.\n`, state.files[n] ? 'out' : 'err'); return; }
    submit({ mode: 'command', code: t, echo: '>> ' + t + '\n' });
  }

  // publish('script.m'): run section by section, build html/<name>.html, open it in a new tab
  function runCaptured(code, lineOffset, name) {
    return new Promise((resolve) => {
      submit({ mode: 'section', code, name, lineOffset, before: () => { state.capture = { out: '', err: '', figs: {} }; },
        after: () => { const c = state.capture || { out: '', err: '', figs: {} }; state.capture = null; resolve({ out: c.out, err: c.err, figs: Object.values(c.figs) }); } });
    });
  }
  async function publishFile(n) {
    if (!/\.m$/.test(n)) n += '.m';
    if (!state.files[n]) { appendOut(`Error using publish\nFile '${n}' not found.\n\n`, 'err'); return; }
    if (!window.MPublish) { appendOut('Error using publish\nThe publish module did not load.\n\n', 'err'); return; }
    appendOut(L('Đang xuất báo cáo, chạy từng section...\n', 'Publishing: running each section...\n'));
    const base = n.split('/').pop().replace(/\.m$/, '');
    try {
      const r = await MPublish.run({
        name: base + '.m', text: currentText(n),
        runSection: (code, off) => runCaptured(code, off, base),
        closeAll: () => runCaptured('close all', 0, base),
        save: (path, html) => { state.files[path] = { text: html }; state.saved[path] = html; persistFile(path); renderFiles(); },
      });
      const url = URL.createObjectURL(new Blob([r.html], { type: 'text/html' }));
      appendOut(L(`\nĐã tạo ${r.path} (mở trong tab mới; tải về từ cửa sổ Current Folder).\n\n`, `\nCreated ${r.path} (opened in a new tab; download it from the Current Folder).\n\n`));
      window.open(url, '_blank');
    } catch (e) {
      appendOut('Error using publish\n' + (e && e.message || e) + '\n\n', 'err');
    }
  }

  function completeCmd() {
    const ta = cmdInputEl();
    const pos = ta.selectionStart;
    const before = ta.value.slice(0, pos);
    const m = /[A-Za-z_]\w*$/.exec(before);
    if (!m) return;
    const pre = m[0];
    const pool = new Set([...state.ws.map(v => v.name), ...state.builtins, ...MKEYWORDS, ...Object.keys(state.files).filter(n => n.endsWith('.m')).map(n => n.split('/').pop().slice(0, -2))]);
    const c = [...pool].filter(n => n.startsWith(pre)).sort();
    if (!c.length) return;
    let common = c[0];
    for (const s of c) { let k = 0; while (k < common.length && common[k] === s[k]) k++; common = common.slice(0, k); }
    if (common.length > pre.length) {
      ta.value = before.slice(0, -pre.length) + common + ta.value.slice(pos);
      ta.selectionStart = ta.selectionEnd = pos - pre.length + common.length;
    } else if (c.length > 1) {
      appendOut(c.slice(0, 60).join('   ') + (c.length > 60 ? '   …' : '') + '\n', 'info');
    }
  }

  // ======================================================== files & storage
  function loadFilesFromStore() {
    const f = store.get('files', null);
    if (f && typeof f === 'object') {
      state.files = f;
      for (const [n, v] of Object.entries(f)) state.saved[n] = v.text;
      return true;
    }
    return false;
  }
  function persistAll() {
    try { localStorage.setItem('mlweb.files', JSON.stringify(state.files)); return true; }
    catch (e) { if (!state.quotaWarned) { state.quotaWarned = true; appendOut(L('Lưu ý: bộ nhớ trình duyệt đã đầy, các thay đổi tệp chỉ giữ trong phiên này. Hãy tải các tệp quan trọng về máy (chuột phải → Tải xuống).\n', 'Note: browser storage is full; file changes are kept for this session only. Download important files (right-click → Download).\n'), 'warn'); } return false; }
  }
  function persistFile() { persistAll(); }
  function isScriptOrFunction(n) { return n.endsWith('.m'); }
  function isFunctionFile(text) { return /^\s*(%[^\n]*\n\s*)*function\b/.test(text || ''); }
  function currentText(n) { return state.docs[n] ? state.docs[n].getValue() : (state.files[n] ? (state.files[n].text || '') : ''); }
  function isDirty(n) { return state.docs[n] ? state.docs[n].getValue() !== (state.saved[n] || '') : false; }
  function validName(n) { return /^([A-Za-z0-9_.+@-]+\/)*[A-Za-z][\w]{0,62}\.(m|mod|csv|txt|dat|mat|json)$/.test(n); }
  function uniqueName(base, ext) {
    let k = 0, n;
    do { n = base + (k ? k : '') + ext; k++; } while (state.files[n]);
    return n;
  }
  function templateFor(name) {
    const fn = name.replace(/\.m$/, '');
    return L(`function out = ${fn}(in)\n%${fn.toUpperCase()} Mô tả ngắn gọn hàm (dòng H1)\n%   out = ${fn}(in) ...\n\nout = in;\nend\n`, `function out = ${fn}(in)\n%${fn.toUpperCase()} One-line summary of the function (H1 line)\n%   out = ${fn}(in) ...\n\nout = in;\nend\n`);
  }
  function createFile(name, text) {
    state.files[name] = { text };
    state.saved[name] = text;
    persistAll();
    state.fsVersion++;
    renderFiles();
  }
  function saveFile(name) {
    if (!name || !state.files[name]) return;
    const text = currentText(name);
    state.files[name] = { text };
    state.saved[name] = text;
    persistAll();
    if (!name.endsWith('.m')) state.fsVersion++;
    renderFiles(); renderTabs();
    if (state.dirHandle) writeToDir(name, text);
  }
  function saveAllDirty() { for (const n of Object.keys(state.docs)) if (isDirty(n)) saveFile(n); }
  function deleteFile(name) {
    if (!confirm(L(`Xóa tệp "${name}" khỏi Current Folder?`, `Delete "${name}" from the Current Folder?`))) return;
    closeTabByName(name, true);
    delete state.files[name]; delete state.saved[name]; delete state.docs[name];
    persistAll(); state.fsVersion++;
    if (worker && state.ready) worker.postMessage({ type: 'fsremove', name });
    renderFiles();
  }
  function renameFile(name) {
    const nn = prompt(L('Tên mới:', 'New name:'), name);
    if (!nn || nn === name) return;
    if (!validName(nn)) { alert(L('Tên tệp không hợp lệ. Dùng chữ cái, số, dấu gạch dưới; bắt đầu bằng chữ cái; có đuôi .m/.csv/.txt.', 'Invalid file name. Use letters, digits and underscores, start with a letter, and end with .m/.csv/.txt.')); return; }
    if (state.files[nn]) { alert(L('Đã có tệp trùng tên.', 'A file with that name already exists.')); return; }
    state.files[nn] = state.files[name]; state.saved[nn] = state.saved[name];
    if (state.docs[name]) { state.docs[nn] = state.docs[name]; delete state.docs[name]; }
    delete state.files[name]; delete state.saved[name];
    state.tabs.forEach(t => { if (t.kind === 'file' && t.name === name) t.name = nn; });
    persistAll(); state.fsVersion++;
    renderFiles(); renderTabs();
  }
  function downloadFile(name) {
    const f = state.files[name];
    if (!f) return;
    const blob = f.b64 != null ? b64ToBlob(f.b64) : new Blob([currentText(name)], { type: 'text/plain;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  function isBin(name) { return /\.(mat|xlsx|xlsm|dta|png|jpe?g|gif|pdf|zip)$/i.test(name); }
  async function importFiles(fileList) {
    for (const file of fileList) {
      let name = file.name.replace(/[^\w.]/g, '_');
      if (!/^[A-Za-z]/.test(name)) name = 'f_' + name;
      if (isBin(name)) {
        const buf = new Uint8Array(await file.arrayBuffer());
        let bin = '';
        for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
        state.files[name] = { b64: btoa(bin) };
      } else {
        const text = await file.text();
        state.files[name] = { text };
        state.saved[name] = text;
        if (state.docs[name]) state.docs[name].setValue(text);
      }
      state.fsVersion++;
      persistAll();
      if (name.endsWith('.m')) openFile(name);
    }
    renderFiles();
  }
  async function openFolder() {
    if (!window.showDirectoryPicker) { alert(L('Trình duyệt này chưa hỗ trợ mở thư mục trực tiếp. Hãy dùng Chrome hoặc Edge, hoặc dùng nút Open để tải tệp lên.', 'This browser cannot open a folder directly. Use Chrome or Edge, or upload files with the Open button.')); return; }
    try {
      const dir = await window.showDirectoryPicker({ mode: 'readwrite' });
      state.dirHandle = dir;
      let count = 0;
      const walk = async (h, prefix, depth) => {
        for await (const [name, handle] of h.entries()) {
          if (name.startsWith('.')) continue;
          if (handle.kind === 'directory') { if (depth < 6) await walk(handle, prefix + name + '/', depth + 1); continue; }
          if (!/\.(m|mod|csv|txt|dat|mat|json|xlsx|xlsm|dta|tsv)$/i.test(name)) continue;
          const key = prefix + name;
          const file = await handle.getFile();
          if (isBin(name)) {
            const buf = new Uint8Array(await file.arrayBuffer()); let bin = '';
            for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
            state.files[key] = { b64: btoa(bin) };
          } else { const text = await file.text(); state.files[key] = { text }; state.saved[key] = text; if (state.docs[key]) state.docs[key].setValue(text); }
          count++;
        }
      };
      await walk(dir, '', 0);
      state.fsVersion++; persistAll(); renderFiles();
      $('#crumb-folder').textContent = dir.name;
      appendOut(L(`Đã mở thư mục "${dir.name}" (${count} tệp). Khi bấm Save, tệp sẽ được ghi trực tiếp vào thư mục này.\n`, `Opened the folder "${dir.name}" (${count} files). Save writes files directly into this folder.\n`), 'info');
    } catch (e) { if (e.name !== 'AbortError') alert(L('Không mở được thư mục: ', 'Could not open the folder: ') + e.message); }
  }
  async function writeToDir(name, text) {
    try {
      const h = await state.dirHandle.getFileHandle(name, { create: true });
      const w = await h.createWritable(); await w.write(text); await w.close();
    } catch (e) { appendOut(L('Không ghi được ', 'Could not write ') + name + L(' vào thư mục: ', ' to the folder: ') + e.message + '\n', 'warn'); }
  }

  function fileIcon(n) {
    if (n.endsWith('.m')) return isFunctionFile(state.files[n] && state.files[n].text) ? 'f-fn' : 'f-m';
    if (n.endsWith('.mat')) return 'f-mat';
    if (n.endsWith('.mod')) return 'f-m';
    return 'f-data';
  }
  state.openDirs = new Set(store.get('opendirs', []));
  function renderFiles() {
    const box = $('#filelist');
    const names = Object.keys(state.files).sort((a, b) => {
      const da = a.includes('/'), db = b.includes('/');
      const pa = a.toLowerCase(), pb = b.toLowerCase();
      return pa.localeCompare(pb);
    });
    if (!names.length) { box.innerHTML = L('<div class="folder-hint">Thư mục trống. Bấm <b>New Script</b>, kéo-thả tệp .m/.csv vào đây, hoặc <b>Tải thư mục lên</b>.</div>', '<div class="folder-hint">The folder is empty. Click <b>New Script</b>, drop .m/.csv files here, or use <b>Upload folder</b>.</div>'); return; }
    // build tree
    const tree = { dirs: {}, files: [] };
    for (const n of names) {
      const parts = n.split('/');
      let node = tree;
      for (let k = 0; k < parts.length - 1; k++) {
        const key = parts.slice(0, k + 1).join('/');
        node = node.dirs[parts[k]] = node.dirs[parts[k]] || { key, dirs: {}, files: [] };
      }
      node.files.push(n);
    }
    const html = [];
    const walk = (node, depth) => {
      for (const name of Object.keys(node.dirs).sort((a, b) => a.toLowerCase().localeCompare(b.toLowerCase()))) {
        const d = node.dirs[name];
        const open = state.openDirs.has(d.key);
        html.push(`<div class="dir" data-dir="${esc(d.key)}" style="padding-left:${8 + depth * 14}px" title="${esc(d.key)}"><span class="tw">${open ? '▾' : '▸'}</span><svg viewBox="0 0 16 16"><use href="#i-folder"/></svg><span class="dn">${esc(name)}</span></div>`);
        if (open) walk(d, depth + 1);
      }
      for (const n of node.files) {
        const base = n.split('/').pop();
        html.push(`<div class="file${n === state.selFile ? ' sel' : ''}${isDirty(n) ? ' dirty' : ''}" data-file="${esc(n)}" title="${esc(n)}" style="padding-left:${8 + depth * 14 + (depth ? 14 : 0)}px"><svg viewBox="0 0 16 16"><use href="#${fileIcon(n)}"/></svg><span class="fn">${esc(base)}</span></div>`);
      }
    };
    walk(tree, 0);
    box.innerHTML = html.join('');
  }
  function toggleDir(key) {
    if (state.openDirs.has(key)) state.openDirs.delete(key); else state.openDirs.add(key);
    store.set('opendirs', [...state.openDirs]);
    renderFiles();
  }
  async function uploadFolder(fileList) {
    let count = 0, skipped = 0, bytes = 0;
    const roots = new Set();
    for (const file of fileList) {
      const rel = (file.webkitRelativePath || file.name).replace(/\\/g, '/');
      if (!/\.(m|mod|csv|txt|dat|mat|json|xlsx|xlsm|dta|tsv)$/i.test(rel) || rel.split('/').some(seg => seg.startsWith('.'))) { skipped++; continue; }
      const parts = rel.split('/').map(seg => seg.replace(/[^\w.+@-]/g, '_'));
      const name = parts.join('/');
      roots.add(parts[0]);
      if (isBin(name)) {
        const buf = new Uint8Array(await file.arrayBuffer());
        let bin = '';
        for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
        state.files[name] = { b64: btoa(bin) };
      } else {
        const text = await file.text();
        state.files[name] = { text }; state.saved[name] = text;
        if (state.docs[name]) state.docs[name].setValue(text);
      }
      bytes += file.size; count++;
    }
    state.fsVersion++;
    const ok = persistAll();
    for (const r of roots) state.openDirs.add(r);
    renderFiles();
    const rootList = [...roots];
    appendOut(L(`<span class="help">Đã tải <b>${count}</b> tệp (${(bytes / 1024).toFixed(0)} KB) từ thư mục <code>${esc(rootList.join(', '))}</code>${skipped ? `; bỏ qua ${skipped} tệp không phải .m/.csv/.txt/.mat` : ''}. Để dùng các hàm trong thư mục, gõ <code>addpath(genpath('${esc(rootList[0] || '')}'))</code>.${ok ? '' : ' <b>Lưu ý:</b> thư mục quá lớn để lưu trong trình duyệt; các tệp vẫn dùng được trong phiên này nhưng sẽ mất khi tải lại trang.'}</span>`, `<span class="help">Uploaded <b>${count}</b> files (${(bytes / 1024).toFixed(0)} KB) from <code>${esc(rootList.join(', '))}</code>${skipped ? `; skipped ${skipped} files that are not code or data` : ''}. To use its functions, type <code>addpath(genpath('${esc(rootList[0] || '')}'))</code>.${ok ? '' : ' <b>Note:</b> the folder is too large to keep in the browser; the files work in this session but are lost when the page reloads.'}</span>`), 'html');
  }
  function fileDetails(n) {
    const f = state.files[n];
    if (!f && state.openDirs) { $('#filedetails').innerHTML = L(`<b>${esc(n)}</b> (thư mục)<br>addpath(genpath('${esc(n)}')) để dùng các hàm bên trong.`, `<b>${esc(n)}</b> (folder)<br>addpath(genpath('${esc(n)}')) to use the functions inside.`); return; }
    const box = $('#filedetails');
    if (!f) { box.textContent = L('Chọn tệp để xem mô tả', 'Select a file to see its details'); return; }
    if (n.endsWith('.m')) {
      const text = f.text || '';
      const h1 = /^\s*(?:function[^\n]*\n)?\s*%+\s*([^\n]*)/.exec(text);
      const kind = isFunctionFile(text) ? 'Function' : 'Script';
      box.innerHTML = `<b>${esc(n)}</b> (${kind})<br>${h1 ? esc(h1[1]) : L('<i>Không có dòng mô tả</i>', '<i>No description line</i>')}`;
    } else if (n.endsWith('.mod')) box.innerHTML = L(`<b>${esc(n)}</b><br>Mô hình Dynare — bấm Run hoặc gõ dynare ${esc(n.split('/').pop().slice(0, -4))}`, `<b>${esc(n)}</b><br>Dynare model: press Run or type dynare ${esc(n.split('/').pop().slice(0, -4))}`);
    else box.innerHTML = `<b>${esc(n)}</b><br>${f.b64 != null ? (/\.mat$/i.test(n) ? L('Tệp nhị phân (.mat) — dùng load(\'', 'Binary file (.mat): use load(\'') + esc(n) + '\')' : L('Tệp dữ liệu — dùng readtable(\'', 'Data file: use readtable(\'') + esc(n) + '\')') : (f.text || '').split('\n').length + L(' dòng — dùng readmatrix(\'', ' lines: use readmatrix(\'') + esc(n) + '\')'}`;
  }

  // ======================================================== editor
  let cm = null;
  function initEditor() {
    cm = CodeMirror($('#cm-wrap'), {
      value: '', mode: 'matlab', theme: 'matlab', lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false,
      gutters: ['ml-bp', 'ml-lint', 'CodeMirror-linenumbers'],
      matchBrackets: true, styleActiveLine: true, lineWrapping: false, smartIndent: false, electricChars: false,
      extraKeys: {
        'Ctrl-S': () => saveActive(), 'Cmd-S': () => saveActive(),
        'F5': () => runActive(), 'Ctrl-Enter': () => runSection(false), 'Cmd-Enter': () => runSection(false),
        'Shift-Ctrl-Enter': () => runSection(true), 'F9': () => runSelection(),
        'Ctrl-R': () => commentSel(true), 'Ctrl-T': () => commentSel(false), 'Ctrl-/': () => cm.toggleComment(),
        'Ctrl-I': () => smartIndent(), 'Ctrl-G': 'jumpToLine', 'Ctrl-F': 'findPersistent',
        'Enter': (c) => newlineIndent(c), 'Tab': (c) => { if (c.somethingSelected()) c.indentSelection('add'); else c.replaceSelection('    '); },
        'Shift-Tab': (c) => c.indentSelection('subtract'),
      },
    });
    cm.on('change', () => { onEditorChange(); });
    document.addEventListener('keydown', (e) => {
      if (!state.debug) return;
      const k = (e.shiftKey ? 'S-' : '') + e.key;
      const map = { F10: 'step', F11: 'in', 'S-F11': 'out', 'S-F5': 'quit' };
      if (map[k]) { e.preventDefault(); dbCommand(map[k]); }
    }, true);
    cm.on('gutterClick', (c, line, gutter) => { if (gutter === 'ml-bp' || gutter === 'CodeMirror-linenumbers') toggleBp(line); });
    cm.on('gutterContextMenu', (c, line, gutter, e) => { if (gutter === 'ml-bp' || gutter === 'CodeMirror-linenumbers') { e.preventDefault(); condBp(line); } });
    cm.on('cursorActivity', () => { highlightSections(); const p = cm.getCursor(); $('#st-pos').textContent = `Ln ${p.line + 1}  Col ${p.ch + 1}`; });
    cm.on('focus', () => focusPane('pane-editor'));
    if (window.MCode) MCode.attach(cm, codeCtx);
    if (window.MAnalyzer) MAnalyzer.attach(cm, { badge: $('#lint-badge') });
  }
  let sigCache = null, sigKey = '';
  const codeCtx = {
    vars: () => state.ws.map(v => v.name),
    fields: (name) => fieldsOf(name),
    builtins: () => state.builtins,
    userFns: () => {
      const key = state.fsVersion + ':' + editVer;
      if (key !== sigKey) { const fs = {}; for (const n of Object.keys(state.files)) if (n.endsWith('.m')) fs[n] = currentText(n); sigCache = MCode.scanSigs(fs); sigKey = key; }
      return sigCache;
    },
  };
  let editVer = 0;
  let changeTimer = null;
  function onEditorChange() {
    editVer++;
    clearTimeout(changeTimer);
    changeTimer = setTimeout(() => { renderTabs(); markDirtyFiles(); highlightSections(); }, 120);
  }
  function markDirtyFiles() { $$('#filelist .file').forEach(el => el.classList.toggle('dirty', isDirty(el.dataset.file))); }

  function lineIndentInfo(text) {
    const t = text.replace(/%.*$/, '').replace(/'[^'\n]*'/g, "''").replace(/"[^"\n]*"/g, '""').trim();
    const first = (/^[a-z]+/.exec(t) || [''])[0];
    const opens = ['if', 'for', 'parfor', 'while', 'switch', 'try', 'function'];
    let delta = 0;
    // count block openers / closers on the line (single-line `if x, y, end` cancels)
    const words = t.match(/\b(if|for|parfor|while|switch|try|function|end)\b/g) || [];
    for (const w of words) delta += w === 'end' ? -1 : 1;
    // `end` used inside indexing does not close blocks
    const idxEnds = (t.match(/[\(\{][^\)\}]*\bend\b/g) || []).length;
    delta += idxEnds;
    const dedentSelf = ['end', 'else', 'elseif', 'case', 'otherwise', 'catch'].includes(first) ? 1 : 0;
    const indentAfter = ['else', 'elseif', 'case', 'otherwise', 'catch'].includes(first) ? 1 : 0;
    return { delta, dedentSelf, indentAfter, opener: opens.includes(first) };
  }
  function computeIndents(lines) {
    const out = [];
    let level = 0;
    let inSwitch = [];
    for (const raw of lines) {
      const info = lineIndentInfo(raw);
      const first = (/^\s*([a-z]+)/.exec(raw) || [, ''])[1];
      let my = level;
      if (first === 'case' || first === 'otherwise') my = Math.max(0, level - 1);
      else if (info.dedentSelf) my = Math.max(0, level - 1);
      if (first === 'end' && inSwitch.length && inSwitch[inSwitch.length - 1] === level) { my = Math.max(0, level - 2); }
      out.push(my);
      if (first === 'switch') { level += 1; inSwitch.push(level + 1); level += 1; continue; }
      if (first === 'end' && inSwitch.length && inSwitch[inSwitch.length - 1] === level) { inSwitch.pop(); level = Math.max(0, level - 2); continue; }
      level = Math.max(0, level + info.delta);
    }
    return out;
  }
  function smartIndent() {
    const from = cm.somethingSelected() ? cm.getCursor('from').line : 0;
    const to = cm.somethingSelected() ? cm.getCursor('to').line : cm.lineCount() - 1;
    const lines = cm.getValue().split('\n');
    const ind = computeIndents(lines);
    cm.operation(() => {
      for (let i = from; i <= to; i++) {
        const cur = lines[i];
        const body = cur.replace(/^\s+/, '');
        if (!body) continue;
        const want = ' '.repeat(4 * ind[i]) + body;
        if (want !== cur) cm.replaceRange(want, { line: i, ch: 0 }, { line: i, ch: cur.length });
      }
    });
  }
  function newlineIndent(c) {
    const cur = c.getCursor();
    const lines = c.getValue().split('\n').slice(0, cur.line + 1);
    lines[cur.line] = lines[cur.line].slice(0, cur.ch);
    lines.push('x');
    const ind = computeIndents(lines);
    const want = ind[ind.length - 1];
    // re-indent the current line if it starts with end/else/...
    const curLine = c.getLine(cur.line);
    const first = (/^\s*([a-z]+)/.exec(curLine) || [, ''])[1];
    if (['end', 'else', 'elseif', 'case', 'otherwise', 'catch'].includes(first)) {
      const body = curLine.replace(/^\s+/, '');
      const wantCur = ' '.repeat(4 * ind[ind.length - 2]) + body;
      if (wantCur !== curLine) {
        c.replaceRange(wantCur, { line: cur.line, ch: 0 }, { line: cur.line, ch: curLine.length });
        cur.ch += wantCur.length - curLine.length;
        c.setCursor(cur);
      }
    }
    c.replaceSelection('\n' + ' '.repeat(4 * want));
  }
  function commentSel(on) {
    const from = cm.getCursor('from').line, to = cm.getCursor('to').line;
    cm.operation(() => {
      for (let i = from; i <= to; i++) {
        const t = cm.getLine(i);
        if (on) cm.replaceRange('%' + t, { line: i, ch: 0 }, { line: i, ch: t.length });
        else { const m = /^(\s*)%\s?/.exec(t); if (m) cm.replaceRange(t.replace(/^(\s*)%/, '$1'), { line: i, ch: 0 }, { line: i, ch: t.length }); }
      }
    });
  }
  let secMarks = [];
  function highlightSections() {
    if (!cm || activeTab() == null || activeTab().kind !== 'file') return;
    cm.operation(() => {
      for (const h of secMarks) { cm.removeLineClass(h.l, h.w, h.c); }
      secMarks = [];
      const n = cm.lineCount();
      const isSec = (i) => /^\s*%%(\s|$)/.test(cm.getLine(i));
      let any = false;
      for (let i = 0; i < n; i++) if (isSec(i)) { any = true; const h = cm.addLineClass(i, 'wrap', 'cm-section-line'); secMarks.push({ l: h, w: 'wrap', c: 'cm-section-line' }); }
      if (!any) return;
      const cur = cm.getCursor().line;
      let s = cur; while (s > 0 && !isSec(s)) s--;
      let e = cur + 1; while (e < n && !isSec(e)) e++;
      for (let i = s; i < e; i++) { const h = cm.addLineClass(i, 'background', 'cm-cursec'); secMarks.push({ l: h, w: 'background', c: 'cm-cursec' }); }
    });
  }
  let errMarks = [];
  function markErrLine(file, line) {
    setTimeout(() => {
      const t = activeTab();
      if (!t || t.kind !== 'file' || (t.name !== file + '.m' && !t.name.endsWith('/' + file + '.m')) || !cm) return;
      if (line - 1 < cm.lineCount()) errMarks.push(cm.addLineClass(line - 1, 'background', 'cm-errline'));
    }, 30);
  }
  function clearErrLines() { if (!cm) return; for (const h of errMarks) cm.removeLineClass(h, 'background', 'cm-errline'); errMarks = []; }

  function activeTab() { return state.tabs[state.active] || null; }
  function openFile(name, line) {
    if (!state.files[name]) return;
    if (!name.endsWith('.m') && !/\.(mod|csv|txt|dat|json)$/i.test(name)) { appendOut(L(`Tệp ${name} là tệp dữ liệu nhị phân. Dùng load('${name}') trong Command Window.\n`, `${name} is a binary data file. Use load('${name}') or readtable('${name}') in the Command Window.\n`), 'info'); return; }
    if (!state.docs[name]) state.docs[name] = CodeMirror.Doc(state.files[name].text || '', name.endsWith('.m') ? 'matlab' : name.endsWith('.mod') ? 'dynare' : 'text/plain');
    let k = state.tabs.findIndex(t => t.kind === 'file' && t.name === name);
    if (k < 0) { state.tabs.push({ kind: 'file', name }); k = state.tabs.length - 1; }
    activateTab(k);
    if (line) { cm.setCursor({ line: line - 1, ch: 0 }); cm.scrollIntoView({ line: line - 1, ch: 0 }, 120); cm.focus(); }
    store.set('open', state.tabs.filter(t => t.kind === 'file').map(t => t.name));
  }
  function activateTab(k) {
    state.active = k;
    const t = state.tabs[k];
    $('#editor-empty').classList.toggle('hidden', !!t);
    $('#cm-wrap').classList.toggle('hidden', !t || t.kind !== 'file');
    $('#var-view').classList.toggle('hidden', !t || t.kind !== 'var');
    $('#live-view').classList.toggle('hidden', !t || t.kind !== 'live');
    if (t && t.kind === 'live') { $('#editor-title').textContent = 'Live View — ' + t.name; renderLive(t); renderTabs(); return; }
    if (t && t.kind === 'file') {
      cm.swapDoc(state.docs[t.name]);
      applyBps(t.name);
      cm.refresh();
      setTimeout(() => cm.refresh(), 0);
      $('#editor-title').textContent = 'Editor — ' + t.name;
      highlightSections();
    } else if (t && t.kind === 'var') {
      $('#editor-title').textContent = 'Variables — ' + t.name;
      requestVar(t.name);
    } else $('#editor-title').textContent = 'Editor';
    renderTabs();
  }
  function closeTab(k, force) {
    const t = state.tabs[k];
    if (!t) return;
    if (t.kind === 'file' && isDirty(t.name) && !force) {
      const r = confirm(L(`Lưu thay đổi của ${t.name} trước khi đóng?\n\nOK = Lưu, Cancel = Bỏ thay đổi`, `Save changes to ${t.name} before closing?\n\nOK = Save, Cancel = Discard changes`));
      if (r) saveFile(t.name); else { delete state.docs[t.name]; }
    }
    state.tabs.splice(k, 1);
    if (state.active >= state.tabs.length) state.active = state.tabs.length - 1;
    activateTab(state.active);
    store.set('open', state.tabs.filter(x => x.kind === 'file').map(x => x.name));
  }
  function closeTabByName(name, force) { const k = state.tabs.findIndex(t => t.kind === 'file' && t.name === name); if (k >= 0) closeTab(k, force); }
  function renderTabs() {
    const box = $('#editor-tabs');
    box.innerHTML = state.tabs.map((t, k) => {
      const icon = t.kind === 'file' ? fileIcon(t.name) : 'v-mat';
      const dirty = t.kind === 'file' && isDirty(t.name);
      return `<div class="doc-tab${k === state.active ? ' active' : ''}${dirty ? ' dirty' : ''}" data-tab="${k}" title="${esc(t.name)}"><svg viewBox="0 0 16 16"><use href="#${icon}"/></svg><span class="tn">${t.kind === 'live' ? 'Live: ' : ''}${esc(t.name.split('/').pop())}</span><button class="x" data-closetab="${k}" title="${L('Đóng', 'Close')}">×</button></div>`;
    }).join('');
  }
  function saveActive() {
    const t = activeTab();
    if (t && t.kind === 'file') { saveFile(t.name); appendOut('', 'out'); }
  }

  // ======================================================== running code
  function runActive() {
    if (state.debug) { dbCommand('cont'); return; }
    const t = activeTab();
    if (!t || t.kind !== 'file') { appendOut(L('Hãy mở một script trong Editor trước khi bấm Run.\n', 'Open a script in the Editor before pressing Run.\n'), 'info'); return; }
    const name = t.name;
    if (name.endsWith('.mod')) {
      saveAllDirty();
      const mb = name.split('/').pop().slice(0, -4);
      if (name.includes('/')) { printErr(L('Hãy đặt tệp .mod ở thư mục gốc của Current Folder để chạy dynare.\n', 'Put the .mod file in the top level of the Current Folder to run dynare.\n')); return; }
      submit({ mode: 'command', code: 'dynare ' + mb, echo: '>> dynare ' + mb + '\n' });
      return;
    }
    if (!name.endsWith('.m')) { appendOut(L('Chỉ chạy được tệp .m hoặc .mod (Dynare).\n', 'Only .m files and .mod (Dynare) files can be run.\n'), 'info'); return; }
    saveAllDirty();
    const base = name.split('/').pop().slice(0, -2);
    if (!/^[A-Za-z]\w*$/.test(base)) { printErr(L(`Tên tệp "${name}" không hợp lệ cho MATLAB: tên phải bắt đầu bằng chữ cái và chỉ gồm chữ, số, dấu gạch dưới (đổi tên tệp để chạy).\n`, `The file name "${name}" is not a valid MATLAB name: it must start with a letter and contain only letters, digits and underscores (rename the file to run it).\n`)); return; }
    submit({ mode: 'script', code: currentText(name), name: base, path: name, echo: '>> ' + (name.includes('/') ? "run('" + name + "')" : base) + '\n' });
  }
  function currentSection() {
    const n = cm.lineCount();
    const isSec = (i) => /^\s*%%(\s|$)/.test(cm.getLine(i));
    const cur = cm.getCursor().line;
    let s = cur; while (s > 0 && !isSec(s)) s--;
    let e = cur + 1; while (e < n && !isSec(e)) e++;
    return { s, e };
  }
  function runSection(advance) {
    const t = activeTab();
    if (!t || t.kind !== 'file') return;
    const { s, e } = currentSection();
    const lines = [];
    for (let i = s; i < e; i++) lines.push(cm.getLine(i));
    let code = lines.join('\n');
    // drop local function definitions that may follow in the last section (they are defined from the file)
    const fpos = code.search(/^\s*function\b/m);
    if (fpos >= 0 && !isFunctionFile(currentText(t.name))) code = code.slice(0, fpos);
    submit({ mode: 'section', code, name: t.name.split('/').pop().replace(/\.m$/, ''), lineOffset: s });
    if (advance && e < cm.lineCount()) { cm.setCursor({ line: e + 1 > cm.lineCount() - 1 ? e : e + 1, ch: 0 }); cm.scrollIntoView(null, 100); }
  }
  function runSelection() {
    const t = activeTab();
    if (!t || t.kind !== 'file') return;
    const code = cm.somethingSelected() ? cm.getSelection() : cm.getLine(cm.getCursor().line);
    submit({ mode: 'section', code, name: t.name.split('/').pop().replace(/\.m$/, ''), lineOffset: cm.getCursor('from').line, echo: '>> ' + code.split('\n').join('\n   ') + '\n' });
  }

  // ======================================================== workspace
  function wsIcon(cls, size) {
    if (cls === 'char') return 'v-char';
    if (cls === 'cell') return 'v-cell';
    if (cls === 'struct') return 'v-struct';
    if (cls === 'function_handle') return 'v-fh';
    if (cls === 'logical') return 'v-bool';
    return 'v-mat';
  }
  function renderWorkspace(rows) {
    const prev = new Map(state.ws.map(r => [r.name, r.value + '|' + r.size]));
    state.ws = rows;
    for (const n of [...state.wsSel]) if (!rows.some(r => r.name === n)) state.wsSel.delete(n);
    const tb = $('#ws-table tbody');
    tb.innerHTML = rows.map(r => {
      const changed = prev.size && prev.get(r.name) !== r.value + '|' + r.size;
      return `<tr data-var="${esc(r.name)}" class="${state.wsSel.has(r.name) ? 'sel' : ''}${changed ? ' changed' : ''}"><td title="${esc(r.name)}"><svg viewBox="0 0 16 16"><use href="#${wsIcon(r.class)}"/></svg>${esc(r.name)}</td><td class="val" title="${esc(r.value)}">${esc(r.value)}</td><td>${esc(r.size)}</td><td>${esc(r.class)}</td></tr>`;
    }).join('');
    $('#ws-empty').classList.toggle('hidden', rows.length > 0);
    updatePlotSel();
  }
  function updatePlotSel() {
    const sel = [...state.wsSel];
    $('#plot-selected').innerHTML = sel.length ? L('Đã chọn: ', 'Selected: ') + sel.map(s => '<b>' + esc(s) + '</b>').join(', ') : L('Chọn biến trong Workspace<br>(Ctrl+click để chọn 2–3 biến)', 'Select variables in the Workspace<br>(Ctrl+click to select 2–3)');
  }
  function plotSelected(kind) {
    const sel = [...state.wsSel];
    if (!sel.length) { appendOut(L('Hãy chọn biến trong Workspace trước (nhấp vào tên biến; Ctrl+click để chọn nhiều biến), rồi bấm loại đồ thị.\n', 'Select variables in the Workspace first (click a name; Ctrl+click for several), then pick a plot type.\n'), 'info'); return; }
    const newfig = $('#plot-newfig').checked ? 'figure; ' : '';
    const cmd = `${newfig}${kind}(${sel.join(',')})`;
    submit({ mode: 'command', code: cmd, echo: '>> ' + cmd + '\n' });
  }
  function openVar(name) {
    let k = state.tabs.findIndex(t => t.kind === 'var' && t.name === name);
    if (k < 0) { state.tabs.push({ kind: 'var', name }); k = state.tabs.length - 1; }
    activateTab(k);
  }
  // ---- completion (editor Tab / Ctrl+Space, Command Window Tab)
  // ---- struct field completion (s.<Tab> in the Editor and the Command Window)
  function fieldsOf(name) {
    return new Promise((res) => {
      if (!state.ready || state.busy || !(state.ws || []).some(r => r.name === name)) { res([]); return; }
      state.pendingFields = (d) => res(d && d.kind === 'struct' ? d.rows.map(r => r[0]) : (d && d.kind === 'table' && d.colnames ? d.colnames.concat(['Properties']) : []));
      worker.postMessage({ type: 'var', name, target: 'complete' });
      setTimeout(() => { if (state.pendingFields) { state.pendingFields = null; res([]); } }, 1500);
    });
  }
  function requestVar(name) { if (state.ready && !state.busy) worker.postMessage({ type: 'var', name }); }
  function refreshOpenVars() { const t = activeTab(); if (t && t.kind === 'var') requestVar(t.name); }
  function renderVar(name, d) {
    const t = activeTab();
    if (!t || t.kind !== 'var' || t.name !== name) return;
    const box = $('#var-view');
    if (d.error) { box.innerHTML = L(`<div class="var-head">Biến <b>${esc(name)}</b> không còn trong Workspace.</div>`, `<div class="var-head">The variable <b>${esc(name)}</b> is no longer in the Workspace.</div>`); return; }
    if (d.kind === 'text') { box.innerHTML = `<div class="var-head"><b>${esc(name)}</b></div><pre style="padding:8px 12px;font-family:var(--mono)">${esc(d.text)}</pre>`; return; }
    if (d.kind === 'structarr') {
      box.innerHTML = `<div class="var-head"><b>${esc(name)}</b> — ${esc(d.shape.join('×'))} struct array</div><table class="var-table"><thead><tr><th class="rh"></th>${d.fields.map(f => `<th>${esc(f)}</th>`).join('')}</tr></thead><tbody>${d.rows.map((r, i) => `<tr><th class="rh">${i + 1}</th>${r.map(v => `<td class="l">${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
      return;
    }
    if (d.kind === 'struct') {
      box.innerHTML = `<div class="var-head"><b>${esc(name)}</b> — 1×1 struct</div><table class="var-table"><thead><tr><th>Field</th><th>Value</th></tr></thead><tbody>${d.rows.map(r => `<tr><td class="l">${esc(r[0])}</td><td class="l">${esc(r[1])}</td></tr>`).join('')}</tbody></table>`;
      return;
    }
    const rows = d.rows;
    const nc = rows.length ? rows[0].length : 0;
    let h = `<div class="var-head"><b>${esc(name)}</b> — ${esc(d.shape.join('×'))} ${d.kind === 'cell' ? 'cell' : d.kind === 'table' ? 'table' : ''}${d.truncated ? L(' (chỉ hiển thị 1000 hàng × 200 cột đầu)', ' (showing the first 1000 rows × 200 columns)') : ''}</div>`;
    h += '<table class="var-table"><thead><tr><th class="rh"></th>';
    for (let j = 0; j < nc; j++) h += `<th>${d.colnames ? esc(d.colnames[j]) : j + 1}</th>`;
    h += '</tr></thead><tbody>';
    const editable = d.kind === 'matrix' && !d.truncated;
    rows.forEach((r, i) => { h += `<tr><th class="rh">${d.rownames ? esc(d.rownames[i]) : i + 1}</th>` + r.map((v, j) => editable ? `<td class="ed" contenteditable="true" spellcheck="false" data-i="${i + 1}" data-j="${j + 1}" data-orig="${esc(v)}">${esc(v)}</td>` : `<td class="${d.kind === 'cell' || (d.kind === 'table' && isNaN(+v)) ? 'l' : ''}">${esc(v)}</td>`).join('') + '</tr>'; });
    h += '</tbody></table>';
    box.innerHTML = h;
  }

  // ======================================================== 2.2: live view, history, variable editing, sharing, GitHub, zip
  function renderLive(t) {
    const box = $('#live-view');
    const bar = `<div class="live-bar"><b>${esc(t.name)}</b><span>${t.running ? L('Đang chạy từng section…', 'Running section by section…') : (t.html ? L('Kết quả của lần chạy gần nhất', 'Output of the latest run') : '')}</span><span style="flex:1"></span><button data-act="liverun"${t.running ? ' disabled' : ''}>${L('Chạy lại', 'Run again')}</button><button data-act="liveopen"${t.html ? '' : ' disabled'}>${L('Mở trong tab mới', 'Open in a new tab')}</button></div>`;
    box.innerHTML = bar;
    if (t.html) {
      const fr = document.createElement('iframe');
      fr.setAttribute('sandbox', 'allow-scripts allow-popups');
      fr.srcdoc = t.html;
      box.appendChild(fr);
    }
  }
  async function liveView(n) {
    if (!n || !/\.m$/.test(n) || !state.files[n]) { appendOut(L('Live View: hãy mở một script .m trong Editor trước.\n', 'Live View: open a .m script in the Editor first.\n'), 'info'); return; }
    if (!window.MPublish) { appendOut(L('Live View: không tải được mô-đun publish.\n', 'Live View: the publish module could not be loaded.\n'), 'err'); return; }
    let k = state.tabs.findIndex(x => x.kind === 'live' && x.name === n);
    if (k < 0) { state.tabs.push({ kind: 'live', name: n, html: '' }); k = state.tabs.length - 1; }
    const t = state.tabs[k];
    if (t.running) return;
    t.running = true;
    activateTab(k);
    const base = n.split('/').pop().replace(/\.m$/, '');
    try {
      const r = await MPublish.run({ name: base + '.m', text: currentText(n), live: true,
        runSection: (code, off) => runCaptured(code, off, base), closeAll: () => runCaptured('close all', 0, base), save: null });
      t.html = r.html;
    } catch (e) {
      t.html = '<pre style="color:#c00">' + esc(e && e.message || e) + '</pre>';
    }
    t.running = false;
    if (activeTab() === t) renderLive(t);
  }
  function renderHist() {
    const box = $('#hist-list');
    if (!box) return;
    const H = state.hist.slice(-300);
    box.innerHTML = L(`<div class="h-sess">%-- lịch sử lệnh (${H.length}) --%</div>`, `<div class="h-sess">%-- command history (${H.length}) --%</div>`) + H.map((c, i) => `<div class="h-item" data-h="${state.hist.length - H.length + i}" title="${esc(c)}">${esc(c)}</div>`).join('');
    box.scrollTop = box.scrollHeight;
  }
  function initExtras() {
    document.addEventListener('click', (e) => {
      const tab = e.target.closest('[data-wstab]');
      if (tab) {
        document.querySelectorAll('.ws-tab').forEach(x => x.classList.toggle('active', x === tab));
        const h = tab.dataset.wstab === 'hist';
        $('#hist-wrap').classList.toggle('hidden', !h);
        document.querySelector('.ws-table-wrap').classList.toggle('hidden', h);
        if (h) renderHist();
        return;
      }
      const it = e.target.closest('#hist-list .h-item');
      if (it) {
        document.querySelectorAll('#hist-list .h-item.sel').forEach(x => x.classList.remove('sel'));
        it.classList.add('sel');
        const ta = cmdInputEl(); ta.value = state.hist[+it.dataset.h] || ''; ta.focus();
      }
    });
    $('#hist-list').addEventListener('dblclick', (e) => {
      const it = e.target.closest('.h-item');
      if (it && !state.busy) { const c = state.hist[+it.dataset.h]; if (c) { cmdInputEl().value = ''; runCommand(c); } }
    });
    const vv = $('#var-view');
    vv.addEventListener('keydown', (e) => {
      const td = e.target.closest('td.ed');
      if (!td) return;
      if (e.key === 'Enter') { e.preventDefault(); td.blur(); }
      if (e.key === 'Escape') { td.textContent = td.dataset.orig; td.blur(); }
    });
    vv.addEventListener('focusout', (e) => {
      const td = e.target.closest('td.ed');
      if (!td) return;
      const v = td.textContent.trim();
      if (v === td.dataset.orig) return;
      const t = activeTab();
      if (!t || t.kind !== 'var') return;
      if (!v || /[;\n%]/.test(v)) { td.textContent = td.dataset.orig; return; }
      td.dataset.orig = v;
      submit({ mode: 'command', code: `${t.name}(${td.dataset.i},${td.dataset.j}) = ${v};`, echo: '' });
    });
  }
  // share link: the code of the open file, compressed into the URL hash
  async function gz(str, dir) {
    const cs = dir === 'c' ? new CompressionStream('deflate-raw') : new DecompressionStream('deflate-raw');
    const data = dir === 'c' ? new TextEncoder().encode(str) : str;
    const buf = await new Response(new Blob([data]).stream().pipeThrough(cs)).arrayBuffer();
    return new Uint8Array(buf);
  }
  const b64u = (u8) => { let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
  const unb64u = (s) => { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; const b = atob(s); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  async function shareLink() {
    const t = activeTab();
    if (!t || t.kind !== 'file') { appendOut(L('Chia sẻ link: hãy mở tệp cần chia sẻ trong Editor.\n', 'Share link: open the file to share in the Editor.\n'), 'info'); return; }
    if (typeof CompressionStream === 'undefined') { appendOut(L('Trình duyệt này chưa hỗ trợ nén (CompressionStream); hãy dùng Chrome, Edge hoặc Firefox mới.\n', 'This browser does not support compression (CompressionStream); use a recent Chrome, Edge or Firefox.\n'), 'err'); return; }
    // the open file plus every text file it uses (by name), followed transitively
    const main = t.name;
    const textOf = (n) => (n === main || (state.docs[n] && isDirty(n))) ? currentText(n) : (state.files[n] && state.files[n].text);
    const cands = Object.keys(state.files).filter(n => n !== main && typeof state.files[n].text === 'string' && !isBin(n) && state.files[n].text.length < 200000);
    const used = [main], seen = new Set([main]);
    for (let q = 0; q < used.length; q++) {
      const src = textOf(used[q]) || '';
      // names in code only: drop comments and string literals (a quote after a name, ) or ] is a transpose)
      const code = src.split('\n').map(l => l.replace(/(^|[\s([{=,;:+\-*/<>~&|])('[^'\n]*'|"[^"\n]*")/g, '$1 ').replace(/%.*$/, '').replace(/\/\/.*$/, '')).join('\n');
      for (const n of cands) {
        if (seen.has(n)) continue;
        const base = n.split('/').pop(), stem = base.replace(/\.\w+$/, '');
        const re = new RegExp('(^|[^\\w.])' + stem.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '([^\\w]|$)');
        if (src.includes(base) || re.test(code)) { seen.add(n); used.push(n); }
      }
    }
    const payload = used.length === 1 ? JSON.stringify({ n: main.split('/').pop(), t: currentText(main) })
      : JSON.stringify({ v: 2, o: main.split('/').pop(), f: used.map(n => [n.split('/').pop(), textOf(n)]) });
    const enc = b64u(await gz(payload, 'c'));
    const url = location.origin + location.pathname + '#code=' + enc;
    if (url.length > 60000) { appendOut(L('Tệp quá dài để đưa vào một đường link (giới hạn khoảng 60 000 ký tự sau khi nén). Hãy gửi tệp .m trực tiếp.\n', 'The file is too long for a link (about 60,000 characters after compression). Send the .m file instead.\n'), 'err'); return; }
    try { await navigator.clipboard.writeText(url); appendOut(L(`Đã sao chép link chia sẻ ${t.name}${used.length > 1 ? ' cùng ' + (used.length - 1) + ' tệp nó dùng (' + used.slice(1).map(n => n.split('/').pop()).join(', ') + ')' : ''} vào clipboard (${url.length} ký tự). Người nhận mở link sẽ thấy tệp trong Current Folder; code nằm trong link, không được tải lên máy chủ nào.\n`, `Copied a share link for ${t.name}${used.length > 1 ? ' and ' + (used.length - 1) + ' file(s) it uses (' + used.slice(1).map(n => n.split('/').pop()).join(', ') + ')' : ''} to the clipboard (${url.length} characters). Whoever opens it gets the file in their Current Folder; the code travels inside the link and is not uploaded to any server.\n`), 'info'); }
    catch (e) { appendOut(L('Link chia sẻ (sao chép thủ công):\n', 'Share link (copy it by hand):\n') + url + '\n', 'info'); }
  }
  async function loadSharedFromHash() {
    const m = /#code=([A-Za-z0-9_-]+)/.exec(location.hash);
    if (!m) return;
    try {
      const txt = new TextDecoder().decode(await gz(unb64u(m[1]), 'd'));
      const o = JSON.parse(txt);
      const clean = (x) => String(x || 'shared.m').replace(/[^\w.\-]/g, '_');
      const list = Array.isArray(o.f) ? o.f.filter(e => Array.isArray(e) && typeof e[1] === 'string').map(e => [clean(e[0]), e[1]]) : [[clean(o.n), String(o.t || '')]];
      if (!/\.(m|mod)$/.test(list[0][0]) && !Array.isArray(o.f)) list[0][0] += '.m';
      let n = Array.isArray(o.f) ? clean(o.o) : list[0][0];
      const clash = list.filter(([fn, tx]) => state.files[fn] && currentText(fn) !== tx).map(e => e[0]);
      if (clash.length && list.length > 1 && !confirm(L(`Link chia sẻ chứa tệp trùng tên với tệp của bạn: ${clash.join(', ')}. Ghi đè?\n(Hủy: giữ tệp của bạn, chỉ thêm các tệp chưa có.)`, `The shared link has files with the same names as yours: ${clash.join(', ')}. Overwrite them?\n(Cancel: keep your files and add only the missing ones.)`))) {
        for (const [fn, tx] of list) if (!state.files[fn]) { state.files[fn] = { text: tx }; state.saved[fn] = tx; }
      } else if (list.length > 1) {
        for (const [fn, tx] of list) { state.files[fn] = { text: tx }; state.saved[fn] = tx; if (state.docs[fn]) state.docs[fn].setValue(tx); }
      } else {
        const tx = list[0][1];
        if (state.files[n] && currentText(n) !== tx) { const bb = n.replace(/(\.\w+)$/, ''); const ext = n.slice(bb.length); let k = 1; while (state.files[`${bb}_${k}${ext}`]) k++; n = `${bb}_${k}${ext}`; }
        if (!state.files[n]) { state.files[n] = { text: tx }; state.saved[n] = tx; }
      }
      state.fsVersion++; persistAll(); renderFiles();
      if (list.length > 1) appendOut(L(`Link chứa ${list.length} tệp: ${list.map(e => e[0]).join(', ')}.\n`, `The link holds ${list.length} files: ${list.map(e => e[0]).join(', ')}.\n`), 'info');
      openFile(n);
      history.replaceState(null, '', location.pathname + location.search);
      appendOut(L(`Đã mở ${n} từ link chia sẻ. Hãy đọc code trước khi chạy.\n`, `Opened ${n} from a shared link. Read the code before you run it.\n`), 'info');
    } catch (e) { appendOut(L('Không đọc được link chia sẻ (link bị cắt hoặc hỏng).\n', 'The shared link could not be read (it is cut or damaged).\n'), 'err'); }
  }
  function addImported(path, text) {
    path = path.split('/').map(seg => seg.replace(/[^\w.+@-]/g, '_')).join('/');
    state.files[path] = { text }; state.saved[path] = text;
  }
  async function openGithub() {
    const s = prompt(L('Nhập kho GitHub công khai (vd. owner/repo, owner/repo/thu_muc hoặc link github.com/...):', 'Public GitHub repository (e.g. owner/repo, owner/repo/folder or a github.com/... link):'));
    if (!s) return;
    let m = /github\.com\/([\w.-]+)\/([\w.-]+)(?:\/tree\/([^/]+)\/?(.*))?/.exec(s) || /^\s*([\w.-]+)\/([\w.-]+)(?:\/(.*))?\s*$/.exec(s);
    if (!m) { appendOut(L('Không hiểu địa chỉ kho GitHub.\n', 'That GitHub address was not understood.\n'), 'err'); return; }
    const owner = m[1], repo = m[2].replace(/\.git$/, '');
    let branch = m[4] !== undefined ? m[3] : null, sub = (m[4] !== undefined ? m[4] : m[3]) || '';
    sub = sub.replace(/^\/+|\/+$/g, '');
    appendOut(L(`Đang đọc danh sách tệp của ${owner}/${repo}…\n`, `Reading the file list of ${owner}/${repo}…\n`), 'info');
    try {
      if (!branch) { const r = await fetch(`https://api.github.com/repos/${owner}/${repo}`); if (!r.ok) throw new Error(L('không tìm thấy kho (hoặc kho riêng tư) — mã ', 'repository not found (or private), code ') + r.status); branch = (await r.json()).default_branch; }
      const tr = await fetch(`https://api.github.com/repos/${owner}/${repo}/git/trees/${encodeURIComponent(branch)}?recursive=1`);
      if (!tr.ok) throw new Error(L('không đọc được cây thư mục — mã ', 'could not read the file tree, code ') + tr.status);
      const tree = (await tr.json()).tree || [];
      const want = tree.filter(x => x.type === 'blob' && /\.(m|mod|csv|txt|json|dat|tsv|mat|xlsx|xlsm|dta)$/i.test(x.path) && (!sub || x.path.startsWith(sub + '/')) && x.size < 2e7);
      if (!want.length) { appendOut(L('Không có tệp .m/.mod/.csv nào trong phần đã chọn.\n', 'No .m/.mod/.csv files in the chosen part.\n'), 'err'); return; }
      if (want.length > 300 && !confirm(L(`Kho có ${want.length} tệp phù hợp. Tải tất cả?`, `The repository has ${want.length} matching files. Download all?`))) return;
      const root = repo + (sub ? '_' + sub.split('/').pop() : '');
      let k = 0;
      for (const f of want) {
        const r = await fetch(`https://raw.githubusercontent.com/${owner}/${repo}/${encodeURIComponent(branch)}/${f.path.split('/').map(encodeURIComponent).join('/')}`);
        if (!r.ok) continue;
        const rel = sub ? f.path.slice(sub.length + 1) : f.path;
        if (isBin(rel)) {
          const u8 = new Uint8Array(await r.arrayBuffer()); let bin = '';
          for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
          const p = (root + '/' + rel).split('/').map(seg => seg.replace(/[^\w.+@-]/g, '_')).join('/');
          state.files[p] = { b64: btoa(bin) }; k++; continue;
        }
        addImported(root + '/' + rel, await r.text()); k++;
      }
      state.fsVersion++; persistAll(); renderFiles();
      appendOut(L(`Đã tải ${k} tệp vào thư mục ${root}/. Dùng cd('${root}') hoặc addpath(genpath('${root}')).\n`, `Downloaded ${k} files into ${root}/. Use cd('${root}') or addpath(genpath('${root}')).\n`), 'info');
    } catch (e) { appendOut(L('Mở từ GitHub thất bại: ', 'Opening from GitHub failed: ') + (e && e.message || e) + '\n', 'err'); }
  }
  function loadScript(url) {
    return new Promise((res, rej) => { const sc = document.createElement('script'); sc.src = url; sc.onload = res; sc.onerror = () => rej(new Error(L('không tải được ', 'could not load ') + url)); document.head.appendChild(sc); });
  }
  async function exportZip() {
    try {
      if (!window.JSZip) await loadScript('https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js');
      const z = new JSZip();
      let k = 0;
      for (const n of Object.keys(state.files).sort()) {
        const f = state.files[n];
        if (f.b64 != null) z.file(n, f.b64, { base64: true });
        else z.file(n, currentText(n));
        k++;
      }
      const blob = await z.generateAsync({ type: 'blob', compression: 'DEFLATE' });
      const d = new Date(); const pad = (x) => String(x).padStart(2, '0');
      const name = `EconLab_Drive_${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}.zip`;
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      appendOut(L(`Đã tạo ${name} với ${k} tệp. Mở lại bằng "Mở tệp .zip…".\n`, `Created ${name} with ${k} files. Reopen it with "Open .zip…".\n`), 'info');
    } catch (e) { appendOut(L('Không tạo được tệp zip: ', 'Could not create the zip file: ') + (e && e.message || e) + '\n', 'err'); }
  }
  function openZip() {
    const inp = document.createElement('input');
    inp.type = 'file'; inp.accept = '.zip';
    inp.onchange = async () => {
      const f = inp.files[0];
      if (!f) return;
      try {
        if (!window.JSZip) await loadScript('https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js');
        const z = await JSZip.loadAsync(f);
        const root = f.name.replace(/\.zip$/i, '').replace(/[^\w.\-]/g, '_');
        const names = Object.keys(z.files).filter(n => !z.files[n].dir && /\.(m|mod|csv|txt|json|dat|tsv|mat|xlsx|xlsm|dta)$/i.test(n) && !/(^|\/)(__MACOSX|\.)/.test(n));
        let k = 0, skipped = 0;
        for (const n of names) {
          if (isBin(n)) { const b = await z.files[n].async('base64'); if (b.length > 2e7) { skipped++; continue; } const p = (root + '/' + n).split('/').map(seg => seg.replace(/[^\w.+@-]/g, '_')).join('/'); state.files[p] = { b64: b }; k++; continue; }
          const txt = await z.files[n].async('string'); if (txt.length > 5e6) { skipped++; continue; } addImported(root + '/' + n, txt); k++;
        }
        state.fsVersion++; persistAll(); renderFiles();
        appendOut(L(`Đã giải nén ${k} tệp (.m, .mod, .mat, .xlsx, .dta, dữ liệu văn bản) vào thư mục ${root}/${skipped ? `; bỏ qua ${skipped} tệp quá lớn` : ''}. Các tệp khác (.pdf, ảnh, .do) không được nhập.\n`, `Extracted ${k} files (.m, .mod, .mat, .xlsx, .dta, text data) into ${root}/${skipped ? `; skipped ${skipped} files that are too large` : ''}. Other files (.pdf, images, .do) are not imported.\n`), 'info');
      } catch (e) { appendOut(L('Không mở được tệp zip: ', 'Could not open the zip file: ') + (e && e.message || e) + '\n', 'err'); }
    };
    inp.click();
  }

  // ======================================================== figures
  function onFigs(p) {
    if (state.capture) for (const f of p.figs || []) state.capture.figs[f.id] = f;
    for (const id of p.closed || []) removeFig(id);
    let last = null;
    for (const f of p.figs || []) { upsertFig(f); last = f.id; }
    const target = p.current != null && state.figs[p.current] ? p.current : last;
    if (target != null && (p.figs || []).length) showFig(target);
    $('#pane-figures').classList.toggle('hidden', !state.figOrder.length || state.figOrder.every(id => state.figs[id].float));
    $('#split-fig').classList.toggle('hidden', $('#pane-figures').classList.contains('hidden'));
    resizeFigs();
  }
  function figTitle(f) { return (f.numbertitle !== false ? 'Figure ' + f.id : '') + (f.name ? (f.numbertitle !== false ? ': ' : '') + f.name : ''); }
  function upsertFig(f) {
    let F = state.figs[f.id];
    if (!F) {
      const panel = document.createElement('div');
      panel.className = 'fig-panel';
      $('#fig-host').appendChild(panel);
      F = state.figs[f.id] = { panel, data: f, float: null };
      state.figOrder.push(f.id);
    }
    F.data = f;
    renderFigTabs();
    const visible = F.float || state.activeFig === f.id || state.activeFig == null;
    if (visible) MFigures.render(f, F.panel); else F.stale = true;
    if (F.float) F.float.querySelector('.ttl').textContent = figTitle(f);
  }
  function removeFig(id) {
    const F = state.figs[id];
    if (!F) return;
    try { Plotly.purge(F.panel); } catch (e) { /* ignore */ }
    F.panel.remove();
    if (F.float) F.float.remove();
    delete state.figs[id];
    state.figOrder = state.figOrder.filter(x => x !== id);
    if (state.activeFig === id) state.activeFig = state.figOrder.filter(x => !state.figs[x].float).slice(-1)[0] ?? null;
    renderFigTabs();
    if (state.activeFig != null) showFig(state.activeFig);
    $('#pane-figures').classList.toggle('hidden', !state.figOrder.some(x => !state.figs[x].float));
    $('#split-fig').classList.toggle('hidden', $('#pane-figures').classList.contains('hidden'));
  }
  function renderFigTabs() {
    $('#fig-tabs').innerHTML = state.figOrder.filter(id => !state.figs[id].float).map(id => {
      const f = state.figs[id].data;
      return `<div class="doc-tab${id === state.activeFig ? ' active' : ''}" data-fig="${id}"><svg viewBox="0 0 16 16"><use href="#i-figure"/></svg><span>${esc(figTitle(f))}</span><button class="x" data-closefig="${id}" title="${L('Đóng', 'Close')}">×</button></div>`;
    }).join('');
  }
  function showFig(id) {
    const F = state.figs[id];
    if (!F) return;
    if (F.float) { F.float.style.zIndex = 60; return; }
    state.activeFig = id;
    for (const fid of state.figOrder) if (!state.figs[fid].float) state.figs[fid].panel.style.visibility = fid === id ? 'visible' : 'hidden';
    if (F.stale) { F.stale = false; MFigures.render(F.data, F.panel); }
    renderFigTabs();
    setTimeout(() => { pResize(F.panel) }, 0);
  }
  function closeFigUI(id) {
    removeFig(id);
    submit({ mode: 'command', code: `close(${id})` });
  }
  function undockFig(id) {
    const F = state.figs[id];
    if (!F || F.float) return;
    const win = document.createElement('div');
    win.className = 'fig-float';
    const n = document.querySelectorAll('.fig-float').length;
    win.style.left = (120 + 30 * n) + 'px'; win.style.top = (110 + 30 * n) + 'px';
    win.innerHTML = L(`<div class="fh"><span class="ttl">${esc(figTitle(F.data))}</span><span><button data-dock="${id}" title="Gắn lại vào khung Figures">⇲</button><button data-png="${id}" title="Lưu PNG">PNG</button><button data-closefig="${id}" title="Đóng">✕</button></span></div><div class="fb"></div>`, `<div class="fh"><span class="ttl">${esc(figTitle(F.data))}</span><span><button data-dock="${id}" title="Dock into the Figures pane">⇲</button><button data-png="${id}" title="Save PNG">PNG</button><button data-closefig="${id}" title="Close">✕</button></span></div><div class="fb"></div>`);
    document.body.appendChild(win);
    win.querySelector('.fb').appendChild(F.panel);
    F.panel.style.visibility = 'visible';
    F.float = win;
    dragWindow(win, win.querySelector('.fh'));
    new ResizeObserver(() => { pResize(F.panel) }).observe(win);
    if (state.activeFig === id) state.activeFig = state.figOrder.filter(x => !state.figs[x].float).slice(-1)[0] ?? null;
    renderFigTabs();
    if (state.activeFig != null) showFig(state.activeFig);
    $('#pane-figures').classList.toggle('hidden', !state.figOrder.some(x => !state.figs[x].float));
    $('#split-fig').classList.toggle('hidden', $('#pane-figures').classList.contains('hidden'));
    MFigures.render(F.data, F.panel);
  }
  function dockFig(id) {
    const F = state.figs[id];
    if (!F || !F.float) return;
    $('#fig-host').appendChild(F.panel);
    F.float.remove(); F.float = null;
    $('#pane-figures').classList.remove('hidden'); $('#split-fig').classList.remove('hidden');
    showFig(id);
    MFigures.render(F.data, F.panel);
  }
  function dragWindow(win, handle) {
    handle.addEventListener('mousedown', (e) => {
      if (e.target.tagName === 'BUTTON') return;
      const sx = e.clientX, sy = e.clientY, ox = win.offsetLeft, oy = win.offsetTop;
      const mv = (ev) => { win.style.left = (ox + ev.clientX - sx) + 'px'; win.style.top = Math.max(0, oy + ev.clientY - sy) + 'px'; };
      const up = () => { document.removeEventListener('mousemove', mv); document.removeEventListener('mouseup', up); };
      document.addEventListener('mousemove', mv); document.addEventListener('mouseup', up);
    });
  }
  function savePng(id, name) {
    const fid = id != null && state.figs[id] ? id : state.activeFig;
    const F = state.figs[fid];
    if (!F) return;
    const fname = (name || ('figure' + fid)).replace(/\.(png|jpg|pdf|eps|fig|svg)$/i, '');
    Plotly.downloadImage(F.panel, { format: 'png', filename: fname, scale: 2, width: F.panel.clientWidth || 800, height: F.panel.clientHeight || 600 });
  }
  function resizeFigs() {
    for (const id of state.figOrder) { const F = state.figs[id]; if (F && (F.float || id === state.activeFig)) { pResize(F.panel) } }
  }

  // ======================================================== help
  function printHelp(name) {
    if (!name) {
      appendOut(L(`<span class="help"><b>Trợ giúp.</b> Gõ <code>help tên_hàm</code> (vd. <code>help fsolve</code>) để xem cú pháp, hoặc <a href="#" data-act="helpbrowser">mở danh sách hàm</a>. Có ${state.builtins.length} hàm được hỗ trợ.</span>`, `<span class="help"><b>Help.</b> Type <code>help name</code> (e.g. <code>help fsolve</code>) for the syntax, or <a href="#" data-act="helpbrowser">open the function list</a>. ${state.builtins.length} functions are supported.</span>`), 'html');
      return;
    }
    const h = MHelp[name];
    const userFile = state.files[name + '.m'];
    if (userFile) {
      const lines = (userFile.text || '').split('\n');
      let i = 0; if (/^\s*function/.test(lines[0])) i = 1;
      const doc = [];
      while (i < lines.length && /^\s*%/.test(lines[i])) { doc.push(lines[i].replace(/^\s*%\s?/, '')); i++; }
      appendOut('\n' + (doc.length ? doc.map(l => ' ' + l).join('\n') : L(` ${name}.m không có chú thích mô tả.`, ` ${name}.m has no help comments.`)) + '\n\n');
      return;
    }
    if (h) {
      appendOut(L(`<span class="help"><b><code>${esc(name)}</code></b> — ${esc(h[0])}<br>Cú pháp: <code>${esc(h[1])}</code><br>${esc(h[2])}</span>`, `<span class="help"><b><code>${esc(name)}</code></b> — ${esc(h[0])}<br>Syntax: <code>${esc(h[1])}</code><br>${esc(h[2])}</span>`), 'html');
    } else if (state.builtins.includes(name)) {
      appendOut(L(`<span class="help"><b><code>${esc(name)}</code></b> được hỗ trợ trong trình mô phỏng. Cú pháp giống MATLAB; xem tài liệu MathWorks để biết chi tiết.</span>`, `<span class="help"><b><code>${esc(name)}</code></b> is supported by the simulator with the usual MATLAB syntax; see the MathWorks documentation for details.</span>`), 'html');
    } else {
      appendOut(L(`<span class="help"><b><code>${esc(name)}</code></b> chưa được hỗ trợ trong trình mô phỏng (hoặc không phải hàm MATLAB). <a href="#" data-act="helpbrowser">Xem danh sách hàm được hỗ trợ</a>.</span>`, `<span class="help"><b><code>${esc(name)}</code></b> is not supported by the simulator (or is not a MATLAB function). <a href="#" data-act="helpbrowser">See the supported functions</a>.</span>`), 'html');
    }
  }
  function openHelpBrowser(query) {
    const cats = {};
    for (const [k, v] of Object.entries(MHelp)) (cats[v[0]] = cats[v[0]] || []).push(k);
    const other = state.builtins.filter(b => !MHelp[b]);
    const html = `<div class="help-layout"><div class="help-cats"><input id="help-q" placeholder="${L('Tìm hàm…', 'Find a function…')}" value="${esc(query || '')}"><div id="help-list"></div></div><div class="help-main" id="help-main"></div></div>`;
    showModal(L('Trợ giúp — các hàm được hỗ trợ', 'Help: supported functions'), html);
    const renderList = (q) => {
      q = (q || '').toLowerCase();
      let h = '';
      for (const [c, fns] of Object.entries(cats)) {
        const f = fns.filter(n => !q || n.toLowerCase().includes(q) || MHelp[n][2].toLowerCase().includes(q));
        if (f.length) h += `<div class="cat">${esc(c)}</div>` + f.map(n => `<span class="fnlink" data-fn="${n}">${n}</span>`).join('');
      }
      const o = other.filter(n => !q || n.toLowerCase().includes(q));
      if (o.length) h += L(`<div class="cat">Các hàm khác (${o.length})</div>`, `<div class="cat">Other functions (${o.length})</div>`) + o.map(n => `<span class="fnlink" data-fn="${n}">${n}</span>`).join('');
      $('#help-list').innerHTML = h || L('<i>Không tìm thấy.</i>', '<i>Nothing found.</i>');
    };
    const showFn = (n) => {
      const h = MHelp[n];
      $('#help-main').innerHTML = h
        ? `<div class="fnname">${esc(n)}</div><p><i>${esc(h[0])}</i></p><table><tr><td><b>${L('Cú pháp', 'Syntax')}</b></td><td><code>${esc(h[1])}</code></td></tr><tr><td><b>${L('Mô tả', 'Description')}</b></td><td>${esc(h[2])}</td></tr></table><p style="margin-top:12px;color:#6B7280">${L(`Gõ <code>help ${esc(n)}</code> trong Command Window để xem nhanh.`, `Type <code>help ${esc(n)}</code> in the Command Window for a quick look.`)}</p>`
        : L(`<div class="fnname">${esc(n)}</div><p>Hàm được hỗ trợ với cú pháp như MATLAB. Xem tài liệu MathWorks để biết đầy đủ các dạng gọi.</p>`, `<div class="fnname">${esc(n)}</div><p>Supported with the usual MATLAB syntax. See the MathWorks documentation for every calling form.</p>`);
    };
    $('#help-q').addEventListener('input', (e) => renderList(e.target.value));
    $('#help-list').addEventListener('click', (e) => { const f = e.target.closest('[data-fn]'); if (f) showFn(f.dataset.fn); });
    renderList(query);
    if (query && (MHelp[query] || state.builtins.includes(query))) showFn(query);
    else $('#help-main').innerHTML = L(`<p>Trình mô phỏng hỗ trợ <b>${state.builtins.length || 'hơn 500'}</b> hàm MATLAB phổ biến cho mô hình lý thuyết: đại số tuyến tính, tối ưu hóa (<code>fsolve</code>, <code>fmincon</code>, <code>fminsearch</code>), phương trình vi phân (<code>ode45</code>), nội suy, thống kê, cell/struct, đồ thị 2D/3D.</p><p>Chọn một hàm ở cột trái để xem cú pháp.</p><div class="warnbox">Kết quả số được tính bằng NumPy/SciPy, nên có thể khác MATLAB ở chữ số thập phân cuối, ở số ngẫu nhiên <code>randn</code>, và ở các thuật toán lặp (fmincon, fsolve) khi bài toán có nhiều nghiệm.</div>`,
      `<p>The simulator supports <b>${state.builtins.length || 'more than 500'}</b> common MATLAB-language functions for theory models: linear algebra, optimization (<code>fsolve</code>, <code>fmincon</code>, <code>fminsearch</code>), differential equations (<code>ode45</code>), interpolation, statistics, cells and structs, 2-D and 3-D graphics.</p><p>Pick a function on the left to see its syntax.</p><div class="warnbox">Numbers are computed with NumPy/SciPy, so they can differ from MATLAB in the last digits, in <code>randn</code> random numbers, and in iterative algorithms (fmincon, fsolve) when a problem has several solutions.</div>`);
  }

  // ======================================================== modals
  function showModal(title, html) {
    $('#modal-title').textContent = title;
    $('#modal-body').innerHTML = html;
    $('#modal').classList.remove('hidden');
  }
  function closeModal() { $('#modal').classList.add('hidden'); }
  const DISCLAIMER = L(`<div class="warnbox"><b>Miễn trừ trách nhiệm.</b> EconLab là <b>trình mô phỏng miễn phí, phi thương mại</b> chạy mã viết bằng ngôn ngữ MATLAB, xây dựng để <b>phục vụ giảng dạy, học tập và nghiên cứu</b>. Đây không phải MATLAB® của MathWorks, <b>không liên kết và không được MathWorks bảo trợ</b>, và <b>không thay thế được MATLAB thật</b>. Mọi kết quả <b>chỉ mang tính tham khảo</b>: thuật toán số, số ngẫu nhiên và cách xử lý một số trường hợp có thể khác MATLAB. Người dùng tự chịu trách nhiệm khi đưa kết quả vào nghiên cứu, luận án hay công bố; trang web không chịu trách nhiệm về bất kỳ sai lệch nào. Với kết quả cần công bố, hãy chạy lại bằng MATLAB hoặc GNU Octave.</div>`,
    `<div class="warnbox"><b>Disclaimer.</b> EconLab is a <b>free, non-commercial simulator</b> that runs code written in the MATLAB language, built for <b>teaching, learning and research</b>. It is not MATLAB® from MathWorks, it is <b>not affiliated with or endorsed by MathWorks</b>, and it is <b>not a substitute for MATLAB</b>. All results are <b>for reference only</b>: numerical algorithms, random numbers and some edge cases can differ from MATLAB. You are responsible for any result you use in research, a thesis or a publication; the site accepts no liability for differences. Rerun results you publish in MATLAB or GNU Octave.</div>`);
  const TM_NOTE = L('MATLAB® là thương hiệu đã đăng ký của The MathWorks, Inc. Trang này là công cụ học tập độc lập, phi thương mại, không liên kết và không được MathWorks bảo trợ; tên MATLAB chỉ dùng để mô tả ngôn ngữ mà trình mô phỏng chạy được.',
    'MATLAB® is a registered trademark of The MathWorks, Inc. This site is an independent, non-commercial learning tool, not affiliated with or endorsed by MathWorks; the name MATLAB is used only to describe the language the simulator runs.');
  function showAbout() {
    showModal(L('Giới thiệu & miễn trừ trách nhiệm', 'About & disclaimer'), L(`
      <p><b>EconLab</b> (tên cũ: MATLAB Web) là trình mô phỏng chạy mã ngôn ngữ MATLAB hoàn toàn trên trình duyệt, phục vụ giảng dạy, học tập và nghiên cứu: các nhà nghiên cứu, nghiên cứu sinh và học viên làm mô hình lý thuyết kinh tế (tăng trưởng, DSGE, quy hoạch động, cân bằng tổng quát, tác nhân không đồng nhất) khi chưa có giấy phép MATLAB.</p>
      ${DISCLAIMER}
      <h4>Cách hoạt động</h4>
      <p>Mã MATLAB được dịch sang Python rồi chạy bằng <b>NumPy/SciPy/SymPy</b> trong trình duyệt qua Pyodide (WebAssembly). Các thuật toán số là các thư viện đã được kiểm chứng lâu năm: MINPACK (fsolve), LAPACK (đại số tuyến tính, QZ), Dormand–Prince (ode45), Brent (fzero), Nelder–Mead (fminsearch), SLSQP (fmincon). Mã và dữ liệu không rời khỏi máy của bạn.</p>
      <h4>Khác biệt chính so với MATLAB</h4>
      <ul>
        <li><code>rand</code> cho cùng chuỗi số với MATLAB sau <code>rng(seed)</code>; <code>randn</code> thì khác (MATLAB dùng Ziggurat).</li>
        <li>Dynare-mini chỉ là một phần của Dynare: nghiệm bậc 1 và 2, ước lượng Bayes, occbin, GMM; chưa có bậc 3 và identification.</li>
        <li>Chưa có: Simulink, App Designer, mảng nhiều hơn 2 chiều cho mọi hàm, tệp .mlx.</li>
        <li>Vòng lặp vô hướng chậm hơn MATLAB (không có JIT): nên vector hóa (xem ví dụ VFI).</li>
      </ul>
      <p style="color:#6B7280">${TM_NOTE} Phiên bản ${APP_VERSION}.</p>
      <div class="btnrow"><button class="btn primary" data-act="closemodal">Đóng</button></div>`, `
      <p><b>EconLab</b> (formerly MATLAB Web) runs code written in the MATLAB language entirely in your browser, for teaching, learning and research: for researchers, PhD students and students who build economic theory models (growth, DSGE, dynamic programming, general equilibrium, heterogeneous agents) without a MATLAB licence.</p>
      ${DISCLAIMER}
      <h4>How it works</h4>
      <p>MATLAB code is translated to Python and run with <b>NumPy/SciPy/SymPy</b> in the browser through Pyodide (WebAssembly). The numerical routines are long-tested libraries: MINPACK (fsolve), LAPACK (linear algebra, QZ), Dormand–Prince (ode45), Brent (fzero), Nelder–Mead (fminsearch), SLSQP (fmincon). Your code and data never leave your computer.</p>
      <h4>Main differences from MATLAB</h4>
      <ul>
        <li><code>rand</code> gives the same numbers as MATLAB after <code>rng(seed)</code>; <code>randn</code> does not (MATLAB uses the Ziggurat method).</li>
        <li>Dynare-mini covers part of Dynare: first- and second-order solutions, Bayesian estimation, occbin, GMM; no third order or identification.</li>
        <li>Not available: Simulink, App Designer, .mlx files, and N-dimensional arrays in every function.</li>
        <li>Scalar loops are slower than in MATLAB (no JIT compiler): vectorize where you can (see the VFI example).</li>
      </ul>
      <p style="color:#6B7280">${TM_NOTE} Version ${APP_VERSION}.</p>
      <div class="btnrow"><button class="btn primary" data-act="closemodal">Close</button></div>`));
  }
  function showQuickstart(first) {
    showModal(first ? L('Chào mừng đến với EconLab', 'Welcome to EconLab') : L('Hướng dẫn nhanh', 'Quick start'), L(`
      <p>Giao diện được thiết kế giống môi trường MATLAB để bạn chuyển sang MATLAB thật dễ dàng:</p>
      <ul>
        <li><b>Current Folder</b> (trái): các tệp của bạn, được lưu trong trình duyệt. Nhấp đúp để mở; chuột phải để chạy, đổi tên, tải về.</li>
        <li><b>Editor</b> (giữa trên): soạn script <code>.m</code>. <kbd>F5</kbd> chạy cả tệp, <kbd>Ctrl</kbd>+<kbd>Enter</kbd> chạy section hiện tại (các đoạn bắt đầu bằng <code>%%</code>), <kbd>F9</kbd> chạy đoạn đang chọn.</li>
        <li><b>Command Window</b> (giữa dưới): gõ lệnh rồi <kbd>Enter</kbd>. <kbd>↑</kbd>/<kbd>↓</kbd> lấy lại lệnh cũ, <kbd>Tab</kbd> gợi ý tên. Gõ <code>help fsolve</code> để xem trợ giúp.</li>
        <li><b>Workspace</b> (phải): các biến hiện có. Nhấp đúp để xem dạng bảng; chọn biến rồi vào thẻ <b>PLOTS</b> để vẽ nhanh.</li>
        <li><b>Figures</b>: đồ thị hiện thành thẻ cạnh Editor; có thể phóng to, xoay 3D, lưu PNG hoặc tách thành cửa sổ nổi.</li>
      </ul>
      <h4>Bắt đầu</h4>
      <p>Mở <b>HOME → Ví dụ</b> và chọn <i>Làm quen</i> hoặc một mô hình (Solow–Ramsey, VFI, RBC, Aiyagari), rồi bấm <b>Run</b>.</p>
      <p>Lần đầu mở trang, trình duyệt cần tải bộ máy tính toán (~30 MB), những lần sau sẽ nhanh hơn nhờ cache. Nút <b>EN</b> ở góc trên bên phải chuyển sang tiếng Anh.</p>
      ${DISCLAIMER}
      ${first ? '<label class="ackrow"><input type="checkbox" id="ack-disclaimer"> Tôi hiểu đây là trình mô phỏng phục vụ học tập, kết quả chỉ mang tính tham khảo và không thay thế được MATLAB thật.</label>' : ''}
      <div class="btnrow"><button class="btn" data-act="openexample" data-file="gioi_thieu.m" ${first ? 'disabled' : ''}>Mở ví dụ Làm quen</button><button class="btn primary" data-act="${first ? 'ackdisclaimer' : 'closemodal'}" ${first ? 'disabled' : ''}>Đã hiểu</button></div>`, `
      <p>The interface follows the layout of the MATLAB desktop, so moving to real MATLAB later is easy:</p>
      <ul>
        <li><b>Current Folder</b> (left): your files, stored in the browser. Double-click to open; right-click to run, rename or download.</li>
        <li><b>Editor</b> (top middle): write <code>.m</code> scripts. <kbd>F5</kbd> runs the file, <kbd>Ctrl</kbd>+<kbd>Enter</kbd> runs the current section (blocks starting with <code>%%</code>), <kbd>F9</kbd> runs the selection.</li>
        <li><b>Command Window</b> (bottom middle): type a command and press <kbd>Enter</kbd>. <kbd>↑</kbd>/<kbd>↓</kbd> recall earlier commands, <kbd>Tab</kbd> completes names. Type <code>help fsolve</code> for help.</li>
        <li><b>Workspace</b> (right): your variables. Double-click one to open it as a table; select variables and use the <b>PLOTS</b> tab for a quick plot.</li>
        <li><b>Figures</b>: plots open as tabs next to the Editor; zoom, rotate in 3-D, save as PNG or undock them.</li>
      </ul>
      <h4>Getting started</h4>
      <p>Open <b>HOME → Examples</b>, pick <i>Getting started</i> or a model (Solow–Ramsey, VFI, RBC, Aiyagari), then press <b>Run</b>.</p>
      <p>On the first visit the browser downloads the engine (about 30 MB); later visits are faster thanks to the cache. The <b>VI</b> button at the top right switches to Vietnamese.</p>
      ${DISCLAIMER}
      ${first ? '<label class="ackrow"><input type="checkbox" id="ack-disclaimer"> I understand this is a learning simulator: results are for reference only and it is not a substitute for MATLAB.</label>' : ''}
      <div class="btnrow"><button class="btn" data-act="openexample" data-file="gioi_thieu.m" ${first ? 'disabled' : ''}>Open the Getting started example</button><button class="btn primary" data-act="${first ? 'ackdisclaimer' : 'closemodal'}" ${first ? 'disabled' : ''}>I understand</button></div>`));
    if (first) {
      const cb = $('#ack-disclaimer');
      cb.addEventListener('change', () => { $$('#modal-body .btnrow .btn').forEach(b => { b.disabled = !cb.checked; }); });
      $('#modal-body [data-act="openexample"]').addEventListener('click', () => store.set('ack', DISCLAIMER_VERSION), true);
    }
    store.set('seen', APP_VERSION);
  }
  function showShortcuts() {
    const rows = [
      ['<kbd>F5</kbd>', 'Chạy script (Run)', 'Run the script'],
      ['<kbd>Ctrl</kbd>+<kbd>Enter</kbd>', 'Chạy section hiện tại', 'Run the current section'],
      ['<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Enter</kbd>', 'Chạy section và chuyển xuống section kế', 'Run the section and move to the next'],
      ['<kbd>F9</kbd>', 'Chạy đoạn đang chọn (hoặc dòng hiện tại)', 'Run the selection (or the current line)'],
      ['<kbd>Ctrl</kbd>+<kbd>C</kbd> ' + L('(khi đang chạy)', '(while running)'), 'Dừng chương trình', 'Stop the program'],
      ['<kbd>Ctrl</kbd>+<kbd>S</kbd>', 'Lưu tệp', 'Save the file'],
      ['<kbd>Ctrl</kbd>+<kbd>N</kbd>', 'Script mới', 'New script'],
      ['<kbd>Ctrl</kbd>+<kbd>R</kbd> / <kbd>Ctrl</kbd>+<kbd>T</kbd>', 'Comment / Uncomment', 'Comment / Uncomment'],
      ['<kbd>Ctrl</kbd>+<kbd>I</kbd>', 'Thụt lề tự động', 'Smart indent'],
      ['<kbd>Ctrl</kbd>+<kbd>F</kbd> / <kbd>Ctrl</kbd>+<kbd>G</kbd>', 'Tìm / Đi tới dòng', 'Find / Go to line'],
      ['<kbd>Ctrl</kbd>+<kbd>0</kbd> / <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>0</kbd>', 'Chuyển tới Command Window / Editor', 'Go to the Command Window / Editor'],
      ['<kbd>F5</kbd> <kbd>F10</kbd> <kbd>F11</kbd> ' + L('(khi dừng ở breakpoint)', '(at a breakpoint)'), 'Continue / Step / Step In', 'Continue / Step / Step In'],
      ['<kbd>↑</kbd> <kbd>↓</kbd> (Command Window)', 'Lịch sử lệnh (gõ vài ký tự rồi ↑ để lọc)', 'Command history (type a few letters, then ↑ to filter)'],
      ['<kbd>Tab</kbd>', 'Gợi ý tên biến, hàm, trường của struct (s.<Tab>)', 'Complete variable, function and struct field names (s.<Tab>)'],
    ];
    showModal(L('Phím tắt', 'Keyboard shortcuts'), '<table>' + rows.map(r => `<tr><td>${r[0]}</td><td>${esc(L(r[1], r[2]))}</td></tr>`).join('') + `</table><div class="btnrow"><button class="btn primary" data-act="closemodal">${L('Đóng', 'Close')}</button></div>`);
  }

  // ======================================================== examples
  function renderExamplesMenu() {
    $('#menu-examples').innerHTML = EXAMPLES.map(e => `<div data-act="openexample" data-file="${e.file}"><b>${esc(L(e.title, e.title_en))}</b><small>${esc(L(e.desc, e.desc_en))} — ${e.file}</small></div>`).join('');
  }
  async function fetchExample(file) {
    const r = await fetch('examples/' + (window.ML_LANG === 'en' ? 'en/' : '') + file + VQ);
    if (!r.ok) throw new Error(L('không tải được ', 'could not load ') + file);
    return r.text();
  }
  async function openExample(file) {
    closeMenus(); closeModal();
    try {
      if (!state.files[file]) createFile(file, await fetchExample(file));
      const ex = EXAMPLES.find(e => e.file === file);
      for (const dep of (ex && ex.needs) || []) if (!state.files[dep]) createFile(dep, await fetchExample(dep));
      openFile(file);
      appendOut(L(`Đã mở ví dụ ${file}. Bấm Run (F5) để chạy cả tệp, hoặc Ctrl+Enter để chạy từng section.\n`, `Opened the example ${file}. Press Run (F5) to run the whole file, or Ctrl+Enter to run one section at a time.\n`), 'info');
    } catch (e) { printErr(L('Lỗi: ', 'Error: ') + e.message + '\n'); }
  }
  // Example files seeded in one language are swapped for the other language's copy when the
  // language changes, but only if the user has not edited them (text equals the old original).
  async function relangExamples() {
    const prev = store.get('exlang', 'vi'), cur = window.ML_LANG === 'en' ? 'en' : 'vi';
    if (prev === cur) return;
    const files = new Set();
    for (const e of EXAMPLES) { files.add(e.file); for (const d of e.needs || []) files.add(d); }
    let changed = false;
    for (const f of files) {
      const st = state.files[f]; if (!st || typeof st.text !== 'string') continue;
      try {
        const r = await fetch('examples/' + (prev === 'en' ? 'en/' : '') + f + VQ); if (!r.ok) continue;
        if ((await r.text()) !== st.text) continue;
        const t = await fetchExample(f); st.text = t; state.saved[f] = t; changed = true;
      } catch (err) { return; } // offline: try again next time
    }
    store.set('exlang', cur);
    if (changed) { persistAll(); renderFiles(); }
  }
  async function seedExamples() {
    for (const e of EXAMPLES) {
      try { const t = await fetchExample(e.file); state.files[e.file] = { text: t }; state.saved[e.file] = t; } catch (err) { /* offline */ }
    }
    store.set('exlang', window.ML_LANG === 'en' ? 'en' : 'vi');
    persistAll(); renderFiles();
  }

  // ======================================================== menus & actions
  function closeMenus() { $$('.menu.open').forEach(m => m.classList.remove('open')); $('#ctxmenu').classList.add('hidden'); }
  function toggleMenu(id) { const m = $('#' + id); const was = m.classList.contains('open'); closeMenus(); if (!was) m.classList.add('open'); }
  function ctxMenu(x, y, items) {
    const m = $('#ctxmenu');
    m.innerHTML = items.map((it, k) => it === '-' ? '<div class="sep"></div>' : `<div data-ctx="${k}">${esc(it[0])}</div>`).join('');
    m.classList.remove('hidden');
    m.style.left = Math.min(x, innerWidth - 200) + 'px'; m.style.top = Math.min(y, innerHeight - 30 * items.length) + 'px';
    m.onclick = (e) => { const d = e.target.closest('[data-ctx]'); if (!d) return; closeMenus(); items[+d.dataset.ctx][1](); };
  }
  function newScript(fn) {
    const name = fn ? uniqueName('myfunction', '.m') : uniqueName('untitled', '.m');
    createFile(name, fn ? templateFor(name) : '');
    openFile(name);
    cm.focus();
  }
  function doAction(act, el) {
    switch (act) {
      case 'newscript': closeMenus(); newScript(false); break;
      case 'newfunction': closeMenus(); newScript(true); break;
      case 'newmenu': toggleMenu('menu-new'); break;
      case 'examplesmenu': toggleMenu('menu-examples'); break;
      case 'examplesmenu2': showModal(L('Mô hình mẫu', 'Example models'), EXAMPLES.map(e => `<p><a href="#" data-act="openexample" data-file="${e.file}"><b>${esc(L(e.title, e.title_en))}</b></a><br><span style="color:#6B7280">${esc(L(e.desc, e.desc_en))} — <code>${e.file}</code></span></p>`).join('')); break;
      case 'openexample': openExample(el.dataset.file); break;
      case 'open': case 'import': $('#file-input').click(); break;
      case 'openfolder': openFolder(); break;
      case 'uploadfolder': $('#folder-input').click(); break;
      case 'save': saveActive(); break;
      case 'download': { const t = activeTab(); if (t && t.kind === 'file') downloadFile(t.name); else if (state.selFile) downloadFile(state.selFile); break; }
      case 'undo': if (cm) cm.undo(); break;
      case 'redo': if (cm) cm.redo(); break;
      case 'run': runActive(); break;
      case 'runsection': runSection(false); break;
      case 'runadvance': runSection(true); break;
      case 'runselection': runSelection(); break;
      case 'stop': stopRun(); break;
      case 'clearcmd': clearCmd(); break;
      case 'closefigs': runCommand('close all'); break;
      case 'clearworkspace': runCommand('clear'); break;
      case 'saveworkspace': { const n = prompt(L('Lưu Workspace vào tệp:', 'Save the Workspace to file:'), 'workspace.mat'); if (n) runCommand(`save('${n.replace(/'/g, '')}')`); break; }
      case 'comment': commentSel(true); break;
      case 'uncomment': commentSel(false); break;
      case 'indent': smartIndent(); break;
      case 'find': cm.execCommand('findPersistent'); break;
      case 'gotoline': cm.execCommand('jumpToLine'); break;
      case 'insertsection': { const c = cm.getCursor(); cm.replaceRange(L('\n%% Section mới\n', '\n%% New section\n'), { line: c.line, ch: cm.getLine(c.line).length }); cm.focus(); break; }
      case 'helpbrowser': closeMenus(); openHelpBrowser(''); break;
      case 'quickstart': showQuickstart(false); break;
      case 'about': showAbout(); break;
      case 'shortcuts': showShortcuts(); break;
      case 'closemodal': if (store.get('ack', null) !== DISCLAIMER_VERSION && $('#ack-disclaimer')) break; closeModal(); break;
      case 'ackdisclaimer': store.set('ack', DISCLAIMER_VERSION); closeModal(); break;
      case 'layout': resetLayout(); break;
      case 'fontbig': setFont(state.fontSize + 1); break;
      case 'fontsmall': setFont(state.fontSize - 1); break;
      case 'figpng': savePng(state.activeFig); break;
      case 'figundock': if (state.activeFig != null) undockFig(state.activeFig); break;
      case 'liveview': { const t = activeTab(); liveView(t && (t.kind === 'file' || t.kind === 'live') ? t.name : null); break; }
      case 'liverun': { const t = activeTab(); if (t && t.kind === 'live') liveView(t.name); break; }
      case 'liveopen': { const t = activeTab(); if (t && t.kind === 'live' && t.html) window.open(URL.createObjectURL(new Blob([t.html], { type: 'text/html' })), '_blank'); break; }
      case 'darkmode': { const on = !document.documentElement.classList.contains('dark'); document.documentElement.classList.toggle('dark', on); store.set('dark', on); break; }
      case 'clearhist': state.hist = []; store.set('hist', []); renderHist(); break;
      case 'sharelink': shareLink(); break;
      case 'localengine': toggleLocal(); break;
      case 'opengithub': openGithub(); break;
      case 'openzip': openZip(); break;
      case 'exportzip': exportZip(); break;
      case 'figclose': if (state.activeFig != null) closeFigUI(state.activeFig); break;
      case 'maxeditor': { const p = $('#pane-cmd'); p.classList.toggle('hidden'); $('.splitter.h').classList.toggle('hidden'); cm.refresh(); resizeFigs(); break; }
      case 'foldermenu': {
        const r = el.getBoundingClientRect();
        ctxMenu(r.left, r.bottom, [[L('Script mới', 'New script'), () => newScript(false)], [L('Function mới', 'New function'), () => newScript(true)], [L('Tải tệp lên…', 'Upload files…'), () => $('#file-input').click()], [L('Tải thư mục lên…', 'Upload folder…'), () => $('#folder-input').click()], [L('Mở thư mục trên máy… (Chrome/Edge)', 'Open a folder on this computer… (Chrome/Edge)'), openFolder], '-', [L('Khôi phục các ví dụ mẫu', 'Restore the example files'), seedExamples]]);
        break;
      }
    }
  }
  function setFont(px) {
    px = Math.max(10, Math.min(20, px));
    state.fontSize = px; store.set('font', px); _cw = 0;
    document.documentElement.style.setProperty('--cmd-font', px + 'px');
    document.documentElement.style.setProperty('--ed-font', px + 'px');
    if (cm) cm.refresh();
    sendTermWidth();
  }
  function resetLayout() {
    const r = document.documentElement.style;
    r.setProperty('--left-w', '230px'); r.setProperty('--right-w', '330px'); r.setProperty('--cmd-h', '34%'); r.setProperty('--fig-w', '48%');
    store.set('layout', null);
    $('#pane-cmd').classList.remove('hidden'); $('.splitter.h').classList.remove('hidden');
    if (cm) cm.refresh(); resizeFigs(); sendTermWidth();
  }
  function applyLayout() {
    const L = store.get('layout', null);
    if (!L) return;
    const r = document.documentElement.style;
    for (const [k, v] of Object.entries(L)) r.setProperty(k, v);
  }
  function initSplitters() {
    $$('.splitter').forEach(sp => {
      sp.addEventListener('mousedown', (e) => {
        e.preventDefault();
        sp.classList.add('drag');
        const kind = sp.dataset.split;
        const desk = $('#desktop').getBoundingClientRect();
        const center = $('#center').getBoundingClientRect();
        const docarea = $('#docarea').getBoundingClientRect();
        const mv = (ev) => {
          const r = document.documentElement.style;
          if (kind === 'left') r.setProperty('--left-w', Math.max(140, Math.min(500, ev.clientX - desk.left)) + 'px');
          else if (kind === 'right') r.setProperty('--right-w', Math.max(160, Math.min(600, desk.right - ev.clientX)) + 'px');
          else if (kind === 'cmd') r.setProperty('--cmd-h', Math.max(70, Math.min(center.height - 120, center.bottom - ev.clientY)) + 'px');
          else if (kind === 'fig') r.setProperty('--fig-w', Math.max(220, Math.min(docarea.width - 220, docarea.right - ev.clientX)) + 'px');
        };
        const up = () => {
          sp.classList.remove('drag');
          document.removeEventListener('mousemove', mv); document.removeEventListener('mouseup', up);
          const r = document.documentElement.style;
          store.set('layout', { '--left-w': r.getPropertyValue('--left-w'), '--right-w': r.getPropertyValue('--right-w'), '--cmd-h': r.getPropertyValue('--cmd-h'), '--fig-w': r.getPropertyValue('--fig-w') });
          if (cm) cm.refresh(); resizeFigs(); sendTermWidth();
        };
        document.addEventListener('mousemove', mv); document.addEventListener('mouseup', up);
      });
    });
  }
  function focusPane(id) { $$('.pane').forEach(p => p.classList.toggle('focused', p.id === id)); }

  // ======================================================== events
  function bindEvents() {
    document.addEventListener('click', (e) => {
      const a = e.target.closest('[data-act]');
      if (a && !a.disabled) {
        e.preventDefault();
        if (!a.closest('.menu') || a.dataset.act !== 'newmenu') { /* keep */ }
        doAction(a.dataset.act, a);
        if (!['newmenu', 'examplesmenu'].includes(a.dataset.act)) $$('.ts-dd .menu.open').forEach(m => m.classList.remove('open'));
        return;
      }
      const g = e.target.closest('[data-goto]');
      if (g) { e.preventDefault(); const [f, l] = g.dataset.goto.split(':'); const key = state.files[f + '.m'] ? f + '.m' : Object.keys(state.files).find(k => k.endsWith('/' + f + '.m')); if (key) openFile(key, +l); return; }
      if (!e.target.closest('.ts-dd') && !e.target.closest('#ctxmenu')) closeMenus();
      const ct = e.target.closest('[data-closetab]');
      if (ct) { e.stopPropagation(); closeTab(+ct.dataset.closetab); return; }
      const tb = e.target.closest('#editor-tabs [data-tab]');
      if (tb) { activateTab(+tb.dataset.tab); return; }
      const cf = e.target.closest('[data-closefig]');
      if (cf) { closeFigUI(+cf.dataset.closefig); return; }
      const ft = e.target.closest('#fig-tabs [data-fig]');
      if (ft) { showFig(+ft.dataset.fig); return; }
      const dk = e.target.closest('[data-dock]');
      if (dk) { dockFig(+dk.dataset.dock); return; }
      const pg = e.target.closest('[data-png]');
      if (pg) { savePng(+pg.dataset.png); return; }
    });
    // toolstrip tabs
    $$('.ts-tab').forEach(t => t.addEventListener('click', () => {
      $$('.ts-tab').forEach(x => x.classList.toggle('active', x === t));
      $$('.ts-body').forEach(b => b.classList.toggle('hidden', b.id !== 'ts-' + t.dataset.tab));
    }));
    $$('.plotbtn').forEach(b => b.addEventListener('click', () => plotSelected(b.dataset.plot)));
    // files
    const fl = $('#filelist');
    fl.addEventListener('click', (e) => { const dd = e.target.closest('[data-dir]'); if (dd) { toggleDir(dd.dataset.dir); fileDetails(dd.dataset.dir); return; } const f = e.target.closest('[data-file]'); if (!f) return; state.selFile = f.dataset.file; $$('#filelist .file').forEach(x => x.classList.toggle('sel', x === f)); fileDetails(state.selFile); focusPane('pane-folder'); });
    fl.addEventListener('dblclick', (e) => { const f = e.target.closest('[data-file]'); if (f) openFile(f.dataset.file); });
    fl.addEventListener('contextmenu', (e) => {
      const f = e.target.closest('[data-file]');
      e.preventDefault();
      const dd = e.target.closest('[data-dir]');
      if (dd) {
        const k = dd.dataset.dir;
        ctxMenu(e.clientX, e.clientY, [[L('Thêm vào path (addpath)', 'Add to path (addpath)'), () => runCommand(`addpath('${k}')`)], [L('Thêm cả thư mục con (addpath(genpath))', 'Add with subfolders (addpath(genpath))'), () => runCommand(`addpath(genpath('${k}'))`)], [L('Bỏ khỏi path (rmpath)', 'Remove from path (rmpath)'), () => runCommand(`rmpath(genpath('${k}'))`)], '-',
          [L('Xóa thư mục', 'Delete folder'), () => { const ks = Object.keys(state.files).filter(n => n.startsWith(k + '/')); if (!confirm(L(`Xóa thư mục "${k}" (${ks.length} tệp)?`, `Delete the folder "${k}" (${ks.length} files)?`))) return; for (const n of ks) { closeTabByName(n, true); delete state.files[n]; delete state.saved[n]; delete state.docs[n]; } state.fsVersion++; persistAll(); renderFiles(); }]]);
        return;
      }
      if (!f) { ctxMenu(e.clientX, e.clientY, [[L('Script mới', 'New script'), () => newScript(false)], [L('Function mới', 'New function'), () => newScript(true)], [L('Tải tệp lên…', 'Upload files…'), () => $('#file-input').click()]]); return; }
      const n = f.dataset.file;
      const items = [[L('Mở', 'Open'), () => openFile(n)]];
      if (n.endsWith('.m') && !isFunctionFile(state.files[n].text)) items.push([L('Chạy', 'Run'), () => { openFile(n); runActive(); }]);
      if (/\.(csv|txt|dat)$/i.test(n)) items.push([L('Nhập vào Workspace (readmatrix)', 'Import to the Workspace (readmatrix)'), () => runCommand(`${n.replace(/\.\w+$/, '').replace(/\W/g, '_')} = readmatrix('${n}');`)]);
      if (/\.mat$/i.test(n)) items.push([L('Nạp vào Workspace (load)', 'Load into the Workspace (load)'), () => runCommand(`load('${n}')`)]);
      if (/\.(xlsx|xlsm|dta|csv)$/i.test(n)) items.push([L('Đọc thành bảng (readtable)', 'Read as a table (readtable)'), () => runCommand(`T = readtable('${n}')`)]);
      items.push('-', [L('Đổi tên…', 'Rename…'), () => renameFile(n)], [L('Tải xuống', 'Download'), () => downloadFile(n)], [L('Xóa', 'Delete'), () => deleteFile(n)]);
      ctxMenu(e.clientX, e.clientY, items);
    });
    fl.addEventListener('dragover', (e) => { e.preventDefault(); });
    fl.addEventListener('drop', (e) => { e.preventDefault(); importFiles(e.dataTransfer.files); });
    $('#file-input').addEventListener('change', (e) => { const fl = [...e.target.files]; e.target.value = ''; importFiles(fl); });
    $('#folder-input').addEventListener('change', (e) => { const fl = [...e.target.files]; e.target.value = ''; uploadFolder(fl); });
    // workspace
    const ws = $('#ws-table tbody');
    ws.addEventListener('click', (e) => {
      const r = e.target.closest('[data-var]'); if (!r) return;
      const n = r.dataset.var;
      if (e.ctrlKey || e.metaKey) { if (state.wsSel.has(n)) state.wsSel.delete(n); else state.wsSel.add(n); }
      else { state.wsSel.clear(); state.wsSel.add(n); }
      $$('#ws-table tbody tr').forEach(x => x.classList.toggle('sel', state.wsSel.has(x.dataset.var)));
      updatePlotSel(); focusPane('pane-ws');
    });
    ws.addEventListener('dblclick', (e) => { const r = e.target.closest('[data-var]'); if (r) openVar(r.dataset.var); });
    ws.addEventListener('contextmenu', (e) => {
      const r = e.target.closest('[data-var]'); if (!r) return;
      e.preventDefault();
      const n = r.dataset.var;
      ctxMenu(e.clientX, e.clientY, [[L('Mở dạng bảng', 'Open as a table'), () => openVar(n)], [L('Hiển thị trong Command Window', 'Display in the Command Window'), () => runCommand(n)], ['plot(' + n + ')', () => runCommand(`figure; plot(${n})`)], '-',
        [L('Lưu ra tệp .mat', 'Save to a .mat file'), () => runCommand(`save('${n}.mat','${n}')`)], [L('Xóa biến', 'Clear variable'), () => runCommand(`clear ${n}`)]]);
    });
    // command window
    const ta = cmdInputEl();
    ta.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        const v = ta.value;
        if (/\.\.\.\s*$/.test(v)) { ta.value += '\n'; autoGrow(); return; }
        ta.value = ''; autoGrow();
        if (state.inputMode) { answerInput(v); return; }
        if (state.debug) { debugCommand(v); return; }
        runCommand(v);
      } else if (e.key === 'ArrowUp' && !ta.value.slice(0, ta.selectionStart).includes('\n')) {
        e.preventDefault();
        if (!state.hist.length) return;
        const prefix = state.histPos === -1 ? ta.value : (state.histPrefix || '');
        if (state.histPos === -1) state.histPrefix = ta.value;
        let p = state.histPos === -1 ? state.hist.length : state.histPos;
        do { p--; } while (p >= 0 && !state.hist[p].startsWith(prefix));
        if (p >= 0) { state.histPos = p; ta.value = state.hist[p]; autoGrow(); }
      } else if (e.key === 'ArrowDown' && state.histPos !== -1) {
        e.preventDefault();
        const prefix = state.histPrefix || '';
        let p = state.histPos;
        do { p++; } while (p < state.hist.length && !state.hist[p].startsWith(prefix));
        if (p < state.hist.length) { state.histPos = p; ta.value = state.hist[p]; } else { state.histPos = -1; ta.value = prefix; }
        autoGrow();
      } else if (e.key === 'Tab') {
        e.preventDefault(); completeCmd();
      } else if (e.key === 'Escape') {
        ta.value = ''; state.histPos = -1; autoGrow();
      } else if ((e.key === 'c' || e.key === 'C') && e.ctrlKey && state.busy && ta.selectionStart === ta.selectionEnd) {
        e.preventDefault(); stopRun();
      }
    });
    ta.addEventListener('input', autoGrow);
    if (window.MCode) MCode.attachInput(ta, codeCtx, completeCmd);
    ta.addEventListener('focus', () => focusPane('pane-cmd'));
    $('#cmd').addEventListener('mouseup', () => { if (!window.getSelection().toString()) ta.focus(); });
    // docs search
    $('#docsearch').addEventListener('keydown', (e) => { if (e.key === 'Enter') { openHelpBrowser(e.target.value.trim()); e.target.value = ''; } });
    // global keys
    document.addEventListener('keydown', (e) => {
      if (e.defaultPrevented) return;
      if (e.key === 'F5') { e.preventDefault(); runActive(); }
      else if ((e.ctrlKey || e.metaKey) && e.key === 'n') { e.preventDefault(); newScript(false); }
      else if ((e.ctrlKey || e.metaKey) && e.key === 's') { e.preventDefault(); saveActive(); }
      else if (e.ctrlKey && e.key === '0' && !e.shiftKey) { e.preventDefault(); cmdInputEl().focus(); }
      else if (e.ctrlKey && (e.key === ')' || (e.shiftKey && e.key === '0'))) { e.preventDefault(); if (cm) cm.focus(); }
      else if (e.key === 'Escape') { closeMenus(); if (!$('#modal').classList.contains('hidden') && !$('#ack-disclaimer')) closeModal(); }
      else if (e.ctrlKey && (e.key === 'c' || e.key === 'C') && state.busy && !window.getSelection().toString() && document.activeElement !== cmdInputEl() && !(cm && cm.hasFocus())) { stopRun(); }
    });
    $('#modal').addEventListener('mousedown', (e) => { if (e.target.id === 'modal' && !$('#ack-disclaimer')) closeModal(); });
    window.addEventListener('resize', () => { resizeFigs(); sendTermWidth(); });
    window.addEventListener('beforeunload', (e) => {
      const dirty = Object.keys(state.docs).some(isDirty);
      if (dirty) { persistDrafts(); }
    });
    new ResizeObserver(() => { resizeFigs(); }).observe($('#fig-host'));
  }
  function persistDrafts() {
    // keep unsaved edits as drafts so nothing is lost on reload
    const drafts = {};
    for (const n of Object.keys(state.docs)) if (isDirty(n)) drafts[n] = state.docs[n].getValue();
    store.set('drafts', drafts);
  }

  // ======================================================== init
  async function init() {
    CodeMirror.defineMode('text/plain', () => ({ token(s) { s.skipToEnd(); return null; } }));
    applyLayout();
    if (store.get('dark', false)) document.documentElement.classList.add('dark');
    setFont(state.fontSize);
    initEditor();
    bindEvents();
    initSplitters();
    renderExamplesMenu();
    const had = loadFilesFromStore();
    if (!had) await seedExamples(); else await relangExamples();
    renderFiles();
    // reopen tabs + drafts
    const drafts = store.get('drafts', {});
    const open = store.get('open', had ? [] : ['gioi_thieu.m']);
    for (const n of open) if (state.files[n]) openFile(n);
    for (const [n, t] of Object.entries(drafts || {})) { if (state.files[n]) { if (!state.docs[n]) openFile(n); state.docs[n].setValue(t); } }
    store.set('drafts', {});
    if (!state.tabs.length) activateTab(-1);
    renderTabs();
    appendOut(L(`<span class="help"><b>EconLab</b> — trình mô phỏng MATLAB phục vụ các nhà nghiên cứu. <b>Kết quả chỉ mang tính tham khảo, không thay thế được MATLAB thật</b> (<a href="#" data-act="about">chi tiết</a>). Gõ <code>help</code> để xem trợ giúp.</span>`, `<span class="help"><b>EconLab</b>: a free simulator for MATLAB-language code, for teaching and learning. <b>Results are for reference only; it is not MATLAB® and not affiliated with MathWorks</b> (<a href="#" data-act="about">details</a>). Type <code>help</code> for help.</span>`), 'html');
    renderHist();
    initExtras();
    await registerSync();
    const savedLocal = store.get('local', '');
    if (savedLocal) {
      const p = await pingLocal(savedLocal);
      if (p && p.auth && !verLess(p.econlab, LOCAL_NEED)) { state.localURL = savedLocal; appendOut(L(`Chạy trên máy của bạn (Python ${p.python}); thư mục dữ liệu: ${p.dir}. Bấm "Chạy trên máy" để quay về trình duyệt.\n`, `Running on your computer (Python ${p.python}); data folder: ${p.dir}. Press "Run on this computer" to go back to the browser.\n`), 'info'); }
      else { store.set('local', ''); appendOut(L('Không thấy bộ máy trên máy của bạn (econlab_local.py chưa chạy); dùng bộ máy trong trình duyệt.\n', 'The engine on your computer is not running (econlab_local.py); using the browser engine.\n'), 'warn'); }
    }
    startWorker();
    loadSharedFromHash();
    if (store.get('ack', null) !== DISCLAIMER_VERSION) showQuickstart(true);
    cmdInputEl().focus();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
