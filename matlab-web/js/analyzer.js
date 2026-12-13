/* analyzer.js — a small Code Analyzer for the MATLAB Web editor.
   Reports syntax errors (from the transpiler's parser) and a few of MATLAB's most common warnings. */
(function (root) {
  'use strict';
  const SHADOW = new Set(['sum', 'max', 'min', 'mean', 'length', 'size', 'input', 'disp', 'plot', 'error', 'zeros', 'ones', 'eye',
    'abs', 'exp', 'log', 'sqrt', 'diff', 'find', 'sort', 'numel', 'max', 'std', 'var', 'rand', 'randn', 'struct', 'cell', 'table', 'line', 'title']);

  function walkExpr(e, cb, depth) {
    if (!e || typeof e !== 'object') return;
    if (Array.isArray(e)) { for (const x of e) walkExpr(x, cb, depth); return; }
    if (e.t === 'id') { cb(e.name, e.line); return; }
    if (e.t === 'anon') {
      const ps = new Set(e.params || []);
      walkExpr(e.body, (n, l) => { if (!ps.has(n)) cb(n, l); }, depth);
      return;
    }
    for (const k of Object.keys(e)) {
      if (k === 'line' || k === 't' || k === 's' || k === 'e' && typeof e.e === 'number') continue;
      const v = e[k];
      if (v && typeof v === 'object') walkExpr(v, cb, depth);
    }
  }

  // analyse one function body (or script body)
  function analyse(body, info, out, lines) {
    const defs = new Map();     // name -> [lines] (plain assignment)
    const anyDef = new Set();   // assigned in any form
    const uses = new Set();
    const declared = new Set();
    const plainBefore = [];     // [{name, line}] in order
    const loops = [];
    let seq = 0;
    const addDef = (n, l, plain) => { anyDef.add(n); if (plain) { if (!defs.has(n)) defs.set(n, []); defs.get(n).push(l); plainBefore.push({ name: n, line: l, seq: seq++ }); } };
    const lhsUses = (lhs) => { for (const p of lhs.path || []) { if (p.args) walkExpr(p.args, (n) => uses.add(n)); if (p.expr) walkExpr(p.expr, (n) => uses.add(n)); } };
    const visit = (stmts, loopDepth) => {
      for (const s of stmts || []) {
        if (!s || typeof s !== 'object') continue;
        switch (s.t) {
          case 'asg': {
            walkExpr(s.rhs, (n) => uses.add(n));
            lhsUses(s.lhs);
            const plain = !s.lhs.path || !s.lhs.path.length;
            if (!plain) uses.add(s.lhs.root);   // modifying keeps the variable alive
            if (loopDepth.length) {
              const lp = loopDepth[loopDepth.length - 1];
              const grows = (!plain && s.lhs.path[0] && (s.lhs.path[0].k === '()' || s.lhs.path[0].k === '{}')) ||
                (plain && s.rhs && (s.rhs.t === 'mat' || s.rhs.t === 'cell') && (() => { let self = false; walkExpr(s.rhs, (n) => { if (n === s.lhs.root) self = true; }); return self; })());
              if (grows) lp.grows.push({ name: s.lhs.root, line: s.line, seq: seq++ });
            }
            addDef(s.lhs.root, s.line, plain);
            if (info.isFunc && s.show) out.push({ line: s.line, sev: 'info', word: null, msg: 'Terminate statement with semicolon to suppress output (within a function).' });
            if (plain && SHADOW.has(s.lhs.root)) out.push({ line: s.line, sev: 'warning', word: s.lhs.root, msg: `'${s.lhs.root}' is also the name of a function. Using it as a variable hides the function here.` });
            break;
          }
          case 'masg': {
            walkExpr(s.rhs, (n) => uses.add(n));
            for (const l of s.lhs) if (l) { lhsUses(l); const plain = !l.path || !l.path.length; if (!plain) uses.add(l.root); addDef(l.root, s.line, plain); }
            if (info.isFunc && s.show) out.push({ line: s.line, sev: 'info', word: null, msg: 'Terminate statement with semicolon to suppress output (within a function).' });
            break;
          }
          case 'expr': {
            walkExpr(s.e !== undefined ? s.e : s.expr, (n) => uses.add(n));
            if (s.e === undefined && s.expr === undefined) walkExpr(s, (n) => uses.add(n));
            break;
          }
          case 'for': case 'parfor': case 'while': {
            const lp = { line: s.line, grows: [] };
            if (s.v) addDef(s.v, s.line, true), uses.add(s.v);
            for (const k of Object.keys(s)) if (k !== 'body' && k !== 'v' && k !== 'line' && k !== 't') walkExpr(s[k], (n) => uses.add(n));
            visit(s.body, loopDepth.concat([lp]));
            loops.push(lp);
            break;
          }
          case 'global': case 'persistent':
            for (const n of s.names || []) { declared.add(n); uses.add(n); anyDef.add(n); }
            break;
          default: {
            // if / switch / try and anything else: visit nested statement lists, walk the rest as expressions
            for (const k of Object.keys(s)) {
              const v = s[k];
              if (k === 'line' || k === 't') continue;
              if (Array.isArray(v) && v.length && v[0] && typeof v[0] === 'object' && 'line' in v[0] && typeof v[0].t === 'string' && !('name' in v[0] && v[0].t === 'id')) visit(v, loopDepth);
              else if (Array.isArray(v) && v.length && v[0] && typeof v[0] === 'object' && (v[0].body || v[0].cond || v[0].vals)) {
                for (const br of v) { for (const kk of Object.keys(br)) { if (kk === 'body') visit(br.body, loopDepth); else walkExpr(br[kk], (n) => uses.add(n)); } }
              } else if (k === 'body' || k === 'else' || k === 'catchBody' || k === 'otherwise') visit(v, loopDepth);
              else walkExpr(v, (n) => uses.add(n));
            }
            if (typeof s.id === 'string') { addDef(s.id, s.line, true); uses.add(s.id); }
          }
        }
      }
    };
    for (const p of info.params || []) addDef(p, info.line, false);
    visit(body, []);
    // eval / evalin / assignin / load / save make static analysis unreliable
    const dynamic = ['eval', 'evalin', 'assignin', 'load', 'save', 'exist', 'who', 'whos', 'clear', 'syms', 'inputname'].some(n => uses.has(n));
    if (info.isFunc) {
      for (const o of info.outs || []) if (o !== 'varargout' && !anyDef.has(o) && !dynamic)
        out.push({ line: info.line, sev: 'warning', word: o, msg: `Function return value '${o}' might be unset.` });
      for (const p of info.params || []) if (p !== 'varargin' && p !== '~' && !uses.has(p) && !dynamic)
        out.push({ line: info.line, sev: 'warning', word: p, msg: `Input argument '${p}' might be unused. If this is OK, consider replacing it by ~.` });
      const outs = new Set(info.outs || []);
      if (!dynamic) for (const [n, ls] of defs) {
        if (outs.has(n) || uses.has(n) || declared.has(n) || n === 'ans' || (info.params || []).includes(n)) continue;
        for (const l of ls) out.push({ line: l, sev: 'warning', word: n, msg: `The value assigned to variable '${n}' might be unused.` });
      }
    }
    // growing arrays inside loops
    const seen = new Set();
    for (const lp of loops) for (const g of lp.grows) {
      const before = plainBefore.some(d => d.name === g.name && d.seq < g.seq && !(d.line === g.line && d.selfGrow)) || (info.params || []).includes(g.name) || declared.has(g.name);
      const key = g.name + ':' + g.line;
      if (!before && !seen.has(key)) { seen.add(key); out.push({ line: g.line, sev: 'warning', word: g.name, msg: `The variable '${g.name}' appears to change size on every loop iteration. Consider preallocating for speed.` }); }
    }
  }

  function lint(src) {
    const T = root.MTranspiler;
    const out = [];
    if (!T) return out;
    let ast;
    try { ast = T.parse(src); }
    catch (e) {
      if (e && e.line) {
        const text = src.split('\n')[e.line - 1] || '';
        const from = e.col ? Math.max(0, e.col - 1) : text.length - text.trimStart().length;
        out.push({ line: e.line, sev: 'error', from: Math.min(from, Math.max(0, text.length - 1)), to: Math.max(Math.min(from, Math.max(0, text.length - 1)) + 1, e.col ? from + 1 : text.length), msg: (e.message || String(e)).replace(/\s*\(line \d+.*$/, '') });
      }
      return out;
    }
    const lines = src.split('\n');
    if (ast.kind !== 'function' && ast.kind !== 'class') analyse(ast.body, { isFunc: false }, out, lines);
    for (const f of (ast.kind === 'class' ? ast.methods : ast.funcs) || []) analyse(f.body, { isFunc: true, params: f.params, outs: f.outs, line: f.line, name: f.name }, out, lines);
    // locate the word on its line for underlining
    for (const m of out) {
      const text = lines[m.line - 1] || '';
      if (m.col) { m.from = Math.max(0, m.col - 1); m.to = Math.min(text.length, m.from + 1) || m.from + 1; continue; }
      if (m.word) {
        const re = new RegExp('(^|[^\\w.])(' + m.word.replace(/[~]/g, '\\$&') + ')(?!\\w)');
        const mm = re.exec(text.replace(/%.*$/, (c) => ' '.repeat(c.length)));
        if (mm) { m.from = mm.index + mm[1].length; m.to = m.from + m.word.length; continue; }
      }
      const lead = text.length - text.trimStart().length;
      m.from = lead; m.to = Math.max(lead + 1, text.replace(/\s*(%.*)?$/, '').length);
    }
    const rank = { error: 0, warning: 1, info: 2 };
    out.sort((a, b) => a.line - b.line || rank[a.sev] - rank[b.sev]);
    return out;
  }

  // ------------------------------------------------------------ editor integration
  function attach(cm, opts) {
    let marks = [], timer = null, issues = [];
    const badge = opts && opts.badge;
    const run = () => {
      for (const m of marks) m.clear();
      marks = [];
      cm.clearGutter('ml-lint');
      const doc = cm.getDoc();
      const isM = /matlab/.test(String(doc.modeOption || cm.getOption('mode')));
      issues = isM ? lint(cm.getValue()) : [];
      const byLine = new Map();
      for (const it of issues) {
        const from = { line: it.line - 1, ch: it.from }, to = { line: it.line - 1, ch: it.to };
        marks.push(cm.markText(from, to, { className: 'ml-' + it.sev, attributes: { title: it.msg } }));
        const cur = byLine.get(it.line - 1);
        if (!cur || ({ error: 0, warning: 1, info: 2 })[it.sev] < ({ error: 0, warning: 1, info: 2 })[cur.sev]) byLine.set(it.line - 1, { sev: it.sev, msgs: [] });
        byLine.get(it.line - 1).msgs.push(it.msg);
      }
      for (const [ln, v] of byLine) {
        const el = document.createElement('div');
        el.className = 'ml-gut ml-gut-' + v.sev;
        el.title = v.msgs.join('\n');
        cm.setGutterMarker(ln, 'ml-lint', el);
      }
      if (badge) {
        const e = issues.filter(i => i.sev === 'error').length, w = issues.filter(i => i.sev !== 'error').length;
        badge.className = 'ml-badge ' + (e ? 'ml-badge-error' : w ? 'ml-badge-warning' : 'ml-badge-ok');
        const LL = (typeof window !== 'undefined' && window.L) ? window.L : ((vi) => vi);
        badge.title = e ? LL(`${e} lỗi cú pháp, ${w} cảnh báo — bấm để tới vấn đề tiếp theo`, `${e} syntax errors, ${w} warnings: click to go to the next one`) : w ? LL(`${w} cảnh báo (Code Analyzer) — bấm để tới cảnh báo tiếp theo`, `${w} warnings (Code Analyzer): click to go to the next one`) : LL('Code Analyzer: không phát hiện vấn đề', 'Code Analyzer: no problems found');
        badge.textContent = e ? `✖ ${e}` + (w ? ` ⚠ ${w}` : '') : w ? `⚠ ${w}` : '✓';
      }
    };
    const schedule = () => { clearTimeout(timer); timer = setTimeout(run, 450); };
    cm.on('change', schedule);
    cm.on('swapDoc', () => { clearTimeout(timer); run(); });
    if (badge) badge.addEventListener('click', () => {
      if (!issues.length) return;
      const cur = cm.getCursor().line + 1;
      const next = issues.find(i => i.line > cur) || issues[0];
      cm.setCursor({ line: next.line - 1, ch: next.from });
      cm.focus();
      cm.scrollIntoView(null, 80);
    });
    setTimeout(run, 50);
    return { run, issues: () => issues };
  }

  const api = { lint, attach };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.MAnalyzer = api;
})(typeof window !== 'undefined' ? window : globalThis);
