/* cm-matlab.js — MATLAB syntax mode for CodeMirror 5, code completion popup and function signature hints.
   Written for MATLAB Web; colours follow the MATLAB desktop editor defaults. */
(function (root) {
  'use strict';
  const KEYWORDS = new Set(['break', 'case', 'catch', 'classdef', 'continue', 'else', 'elseif', 'end', 'for', 'function', 'global', 'if',
    'otherwise', 'parfor', 'persistent', 'return', 'spmd', 'switch', 'try', 'while', 'arguments', 'properties', 'methods', 'events', 'enumeration']);
  const CMD_WORDS = new Set(['hold', 'format', 'clear', 'clearvars', 'close', 'clc', 'axis', 'grid', 'box', 'warning', 'load', 'save', 'cd',
    'addpath', 'rmpath', 'which', 'help', 'doc', 'edit', 'type', 'shading', 'colormap', 'rng', 'syms', 'dir', 'ls', 'more', 'echo', 'diary',
    'view', 'lookfor', 'pkg', 'dynare', 'dbstop', 'dbclear', 'colorbar', 'legend', 'figure', 'drawnow', 'tic', 'toc', 'beep', 'exist', 'what']);

  // ------------------------------------------------------------ mode
  function defineMode(CodeMirror) {
    const factory = function (KW, dyn) {
      return {
        startState: () => ({ block: 0, value: false, depth: 0, cmd: false, stmtStart: true }),
        copyState: (s) => Object.assign({}, s),
        token(stream, st) {
          if (stream.sol()) {
            st.cmd = false; st.stmtStart = true;
            if (st.depth > 0 && !st.cont) st.depth = 0;
            st.cont = false;
            const l = stream.string;
            if (/^\s*%\{\s*$/.test(l)) { st.block++; stream.skipToEnd(); return 'comment'; }
            if (st.block > 0) { if (/^\s*%\}\s*$/.test(l)) st.block--; stream.skipToEnd(); return 'comment'; }
          }
          if (st.block > 0) { stream.skipToEnd(); return 'comment'; }
          if (st.cmd) {
            if (stream.match(/^[^;,%]+/)) return 'string';
            st.cmd = false;
          }
          if (stream.eatSpace()) {
            if (st.depth > 0 && st.brk) st.value = false;
            return null;
          }
          const ch = stream.peek();
          if (dyn && stream.match('//')) { stream.skipToEnd(); return 'comment'; }
          if (ch === '%') { stream.skipToEnd(); return /^\s*%%(\s|$)/.test(stream.string) ? 'comment section' : 'comment'; }
          if (stream.match('...')) { st.cont = true; stream.skipToEnd(); return 'comment'; }
          if (ch === "'" && !st.value) {
            stream.next();
            while (!stream.eol()) {
              const c = stream.next();
              if (c === "'") { if (stream.peek() === "'") { stream.next(); continue; } st.value = true; st.stmtStart = false; return 'string'; }
            }
            return 'string unterminated';
          }
          if (ch === '"') {
            stream.next();
            while (!stream.eol()) {
              const c = stream.next();
              if (c === '"') { if (stream.peek() === '"') { stream.next(); continue; } st.value = true; st.stmtStart = false; return 'string'; }
            }
            return 'string unterminated';
          }
          if (stream.match(/^(\d+\.?\d*|\.\d+)([eEdD][+-]?\d+)?[ij]?/)) { st.value = true; st.stmtStart = false; return 'number'; }
          const w = stream.match(/^[A-Za-z]\w*/);
          if (w) {
            const word = w[0];
            const wasStart = st.stmtStart;
            st.stmtStart = false;
            if (KW.has(word) && !(word === 'end' && st.depth > 0) ) {
              st.value = word === 'end';
              if (['else', 'try', 'otherwise', 'end'].includes(word)) st.stmtStart = true;
              return 'keyword';
            }
            if (word === 'end') { st.value = true; return 'keyword'; }
            st.value = true;
            if (wasStart && st.depth === 0 && CMD_WORDS.has(word)) {
              const rest = stream.string.slice(stream.pos);
              if (/^\s+[A-Za-z0-9\-'][^=(]*$/.test(rest.replace(/[;,%].*$/, '')) && !/^\s+[A-Za-z]\w*\s*(=[^=]|\()/.test(rest)) { st.cmd = true; }
            }
            return 'variable';
          }
          stream.next();
          if (ch === '(' || ch === '[' || ch === '{') { st.depth++; st.brk = ch !== '('; st.brkStack = (st.brkStack || '') + ch; st.value = false; st.stmtStart = false; return 'bracket'; }
          if (ch === ')' || ch === ']' || ch === '}') {
            st.depth = Math.max(0, st.depth - 1); st.brkStack = (st.brkStack || '').slice(0, -1); st.brk = /[\[{]$/.test(st.brkStack);
            st.value = true; return 'bracket';
          }
          if (ch === "'" ) { st.value = true; return 'operator'; }      // transpose
          if (ch === '.' && stream.peek() === "'") { stream.next(); st.value = true; return 'operator'; }
          if (ch === '.') { st.value = false; return 'operator'; }
          if (ch === ';' || ch === ',') { if (st.depth === 0) st.stmtStart = true; st.value = false; return null; }
          st.value = false; st.stmtStart = false;
          return 'operator';
        },
        lineComment: dyn ? '//' : '%',
        blockCommentStart: '%{',
        blockCommentEnd: '%}',
      };
    };
    CodeMirror.defineMode('matlab', () => factory(KEYWORDS, false));
    const DYN = new Set([...KEYWORDS, 'var', 'varexo', 'parameters', 'model', 'initval', 'endval', 'steady_state_model', 'shocks', 'steady', 'check',
      'stoch_simul', 'stderr', 'corr', 'resid', 'linear', 'varobs', 'estimation', 'estimated_params', 'histval', 'periods', 'values',
      'perfect_foresight_setup', 'perfect_foresight_solver', 'simul', 'rplot']);
    CodeMirror.defineMode('dynare', () => factory(DYN, true));
    CodeMirror.defineMIME('text/x-matlab', 'matlab');
  }
  if (root.CodeMirror) defineMode(root.CodeMirror);

  // ------------------------------------------------------------ signatures of user functions
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function scanSigs(files) {
    const out = {};
    for (const [path, text] of Object.entries(files)) {
      if (!path.endsWith('.m') || typeof text !== 'string') continue;
      const base = path.split('/').pop().slice(0, -2);
      const re = /^[ \t]*function\s+(?:(\[[^\]\n]*\]|[A-Za-z]\w*)\s*=\s*)?([A-Za-z]\w*)\s*(\([^)\n]*\))?[^\n]*\n((?:[ \t]*%[^\n]*\n?)?)/gm;
      let m, first = true;
      while ((m = re.exec(text))) {
        const name = m[2];
        const sig = (m[1] ? m[1] + ' = ' : '') + name + (m[3] || '()');
        const h1 = (m[4] || '').replace(/^\s*%+\s*/, '').trim();
        const key = first ? base : name;
        if (!out[key] || first) out[key] = { sig: first && key !== name ? sig.replace(new RegExp('\\b' + name + '\\('), base + '(') : sig, h1, file: path, local: !first };
        first = false;
      }
      if (first && !out[base]) out[base] = { sig: base, h1: ((/^\s*%+\s*([^\n]*)/.exec(text) || [])[1] || '').trim(), file: path, script: true };
    }
    return out;
  }

  // ------------------------------------------------------------ call context: which function and which argument
  function callContext(text) {
    let depth = 0, commas = 0, i = text.length - 1;
    // remove strings and comments line by line (rough, good enough for hints)
    const clean = text.split('\n').map((l) => l.replace(/%.*$/, (m) => ' '.repeat(m.length))
      .replace(/"(?:[^"]|"")*"/g, (m) => ' '.repeat(m.length))
      .replace(/(^|[^\w)\]}.'\s])\s*'(?:[^']|'')*'/g, (m) => ' '.repeat(m.length))).join('\n');
    for (i = clean.length - 1; i >= 0; i--) {
      const c = clean[i];
      if (c === ')' || c === ']' || c === '}') depth++;
      else if (c === '[' || c === '{') { if (depth === 0) return null; depth--; }
      else if (c === '(') {
        if (depth === 0) {
          const m = /([A-Za-z]\w*)\s*$/.exec(clean.slice(Math.max(0, i - 64), i));
          if (!m || KEYWORDS.has(m[1])) return null;
          return { name: m[1], arg: commas, open: i };
        }
        depth--;
      } else if (c === ',' && depth === 0) commas++;
      else if (c === ';' && depth === 0) return null;
      else if (c === '\n' && depth === 0 && !/\.\.\.[^\n]*$/.test(clean.slice(Math.max(0, i - 200), i))) return null;
    }
    return null;
  }

  function boldArg(syntax, name, k) {
    return syntax.split(/\s+\|\s+/).map((alt) => {
      const at = alt.indexOf(name + '(');
      if (at < 0) return esc(alt);
      const start = at + name.length + 1;
      let depth = 0, end = start;
      for (; end < alt.length; end++) { const c = alt[end]; if ('([{'.includes(c)) depth++; else if (')]}'.includes(c)) { if (!depth) break; depth--; } }
      const args = []; let cur = '', d = 0;
      for (const c of alt.slice(start, end)) { if ('([{'.includes(c)) d++; if (')]}'.includes(c)) d--; if (c === ',' && !d) { args.push(cur); cur = ''; } else cur += c; }
      if (cur || args.length) args.push(cur);
      let idx = k;
      if (idx >= args.length && args.length && /varargin|\.\.\.|options|Name,Value/i.test(args[args.length - 1])) idx = args.length - 1;
      const inner = args.map((a, j) => j === idx ? '<b>' + esc(a) + '</b>' : esc(a)).join(',');
      return esc(alt.slice(0, start)) + inner + esc(alt.slice(end));
    }).join('<br>');
  }

  // ------------------------------------------------------------ shared UI: hint tooltip and completion list
  let tip = null, pop = null;
  function el(cls) { const d = document.createElement('div'); d.className = cls; d.hidden = true; document.body.appendChild(d); return d; }
  function showTip(html, x, y, above) {
    tip = tip || el('sig-hint');
    tip.innerHTML = html; tip.hidden = false;
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(4, Math.min(x, innerWidth - w - 8)) + 'px';
    tip.style.top = (above ? y - h - 4 : y + 4) + 'px';
  }
  function hideTip() { if (tip) tip.hidden = true; }

  function sigInfo(name, ctx) {
    const u = ctx.userFns()[name];
    if (u && !u.script) return { syntax: u.sig, desc: u.h1, src: u.file };
    const h = root.MHelp && root.MHelp[name];
    if (h) return { syntax: h[1], desc: h[2] };
    return null;
  }
  function tipHtml(c, ctx) {
    const s = sigInfo(c.name, ctx);
    if (!s) return null;
    return `<div class="sh-sig">${boldArg(s.syntax, c.name, c.arg)}</div>${s.desc ? `<div class="sh-desc">${esc(s.desc)}</div>` : ''}`;
  }

  function candidates(prefix, ctx) {
    const seen = new Set(), out = [];
    const add = (name, kind) => { if (!seen.has(name) && name.startsWith(prefix) && name !== prefix) { seen.add(name); out.push({ name, kind }); } };
    const lower = prefix.toLowerCase();
    ctx.vars().forEach((n) => add(n, 'var'));
    Object.entries(ctx.userFns()).forEach(([n, u]) => { if (!u.local) add(n, 'fn'); });
    KEYWORDS.forEach((n) => add(n, 'kw'));
    ctx.builtins().forEach((n) => add(n, 'bi'));
    // case-insensitive extras after exact-case matches
    if (out.length < 8) ctx.builtins().forEach((n) => { if (!seen.has(n) && n.toLowerCase().startsWith(lower) && n !== prefix) { seen.add(n); out.push({ name: n, kind: 'bi' }); } });
    const rank = { var: 0, fn: 1, kw: 2, bi: 3 };
    out.sort((a, b) => (a.name.length === prefix.length) - (b.name.length === prefix.length) || rank[a.kind] - rank[b.kind] || a.name.length - b.name.length || a.name.localeCompare(b.name));
    return out.slice(0, 40);
  }
  const LL = (vi, en) => (window.L ? window.L(vi, en) : vi);
  const KIND = { var: ['x', LL('Biến', 'Variable')], fn: ['ƒ', LL('Hàm của bạn', 'Your function')], kw: ['k', LL('Từ khóa', 'Keyword')], bi: ['ƒ', LL('Hàm', 'Function')] };

  const popState = { items: [], sel: 0, accept: null, open: false };
  function renderPop(ctx) {
    const it = popState.items;
    pop.innerHTML = '<ul>' + it.map((c, i) => `<li class="${i === popState.sel ? 'sel' : ''}" data-i="${i}"><span class="ck ck-${c.kind}" title="${KIND[c.kind][1]}">${KIND[c.kind][0]}</span>${esc(c.name)}</li>`).join('') + '</ul>' +
      (() => { const c = it[popState.sel]; if (!c) return ''; const s = c.kind === 'var' ? null : sigInfo(c.name, ctx); return s ? `<div class="cp-doc"><code>${esc(s.syntax.split(/\s+\|\s+/)[0])}</code>${s.desc ? ' — ' + esc(s.desc) : ''}</div>` : `<div class="cp-doc">${KIND[c.kind][1]}</div>`; })();
    const li = pop.querySelector('li.sel'); if (li) li.scrollIntoView({ block: 'nearest' });
  }
  function openPop(items, x, y, accept, ctx, above) {
    pop = pop || (() => {
      const p = el('code-pop');
      p.addEventListener('mousedown', (e) => { const li = e.target.closest('li'); if (!li) return; e.preventDefault(); popState.sel = +li.dataset.i; acceptPop(); });
      return p;
    })();
    popState.items = items; popState.sel = 0; popState.accept = accept; popState.open = true; popState.ctx = ctx;
    renderPop(ctx); pop.hidden = false;
    const h = pop.offsetHeight, w = pop.offsetWidth;
    pop.style.left = Math.max(4, Math.min(x, innerWidth - w - 8)) + 'px';
    pop.style.top = (above || y + h > innerHeight - 8 ? Math.max(4, y - h - 22) : y + 2) + 'px';
  }
  function closePop() { popState.open = false; if (pop) pop.hidden = true; }
  function acceptPop() { const c = popState.items[popState.sel]; const f = popState.accept; closePop(); if (c && f) f(c.name); }
  function popKey(key) {
    if (!popState.open) return false;
    if (key === 'Down' || key === 'Up') { const n = popState.items.length; popState.sel = (popState.sel + (key === 'Down' ? 1 : n - 1)) % n; renderPop(popState.ctx); return true; }
    if (key === 'Enter' || key === 'Tab') { acceptPop(); return true; }
    if (key === 'Esc') { closePop(); return true; }
    return false;
  }

  // ------------------------------------------------------------ editor (CodeMirror)
  function attach(cm, ctx) {
    let timer = null;
    const prefixAt = () => {
      const p = cm.getCursor(), line = cm.getLine(p.line).slice(0, p.ch);
      const tok = cm.getTokenAt(p);
      if (tok && /comment|string/.test(tok.type || '')) return null;
      const m = /(^|[^\w.])([A-Za-z]\w*)$/.exec(line);
      return m ? { word: m[2], from: CodeMirror.Pos(p.line, p.ch - m[2].length), to: p } : null;
    };
    const fieldAt = () => {
      const p = cm.getCursor(), line = cm.getLine(p.line).slice(0, p.ch);
      const m = /(^|[^\w.])([A-Za-z]\w*)\.(\w*)$/.exec(line);
      return m ? { base: m[2], word: m[3], from: CodeMirror.Pos(p.line, p.ch - m[3].length), to: p } : null;
    };
    const complete = (auto) => {
      const fa = !auto && ctx.fields ? fieldAt() : null;
      if (fa) {
        ctx.fields(fa.base).then((list) => {
          const items = list.filter(n => n.startsWith(fa.word) && n !== fa.word).map(n => ({ name: n, kind: 'var' }));
          if (!items.length) return;
          if (items.length === 1) { cm.replaceRange(items[0].name, fa.from, fa.to); return; }
          const xy = cm.charCoords(fa.from, 'window');
          openPop(items, xy.left, xy.bottom, (name) => { const q = fieldAt(); if (q) cm.replaceRange(name, q.from, q.to); cm.focus(); }, ctx);
        });
        return true;
      }
      const pr = prefixAt();
      if (!pr || (auto && pr.word.length < 2)) { closePop(); return false; }
      const items = candidates(pr.word, ctx);
      if (!items.length) { closePop(); return false; }
      if (!auto && items.length === 1) { cm.replaceRange(items[0].name, pr.from, pr.to); closePop(); return true; }
      const xy = cm.charCoords(pr.from, 'window');
      openPop(items, xy.left, xy.bottom, (name) => { const q = prefixAt(); if (q) cm.replaceRange(name, q.from, q.to); cm.focus(); }, ctx);
      return true;
    };
    const updateTip = () => {
      if (!cm.hasFocus()) { hideTip(); return; }
      const p = cm.getCursor();
      const from = CodeMirror.Pos(Math.max(0, p.line - 8), 0);
      const text = cm.getRange(from, p);
      const c = callContext(text);
      if (!c) { hideTip(); return; }
      const html = tipHtml(c, ctx);
      if (!html) { hideTip(); return; }
      const openPos = cm.posFromIndex(cm.indexFromPos(from) + c.open);
      const xy = cm.charCoords(openPos, 'window');
      showTip(html, xy.left - 8, xy.top, true);
    };
    cm.addKeyMap({
      Up: (c) => popKey('Up') ? undefined : CodeMirror.Pass,
      Down: (c) => popKey('Down') ? undefined : CodeMirror.Pass,
      Enter: (c) => popKey('Enter') ? undefined : CodeMirror.Pass,
      Esc: (c) => { if (popKey('Esc')) return; if (tip && !tip.hidden) { hideTip(); return; } return CodeMirror.Pass; },
      Tab: (c) => {
        if (popKey('Tab')) return;
        if (!c.somethingSelected() && (prefixAt() || (ctx.fields && fieldAt())) && complete(false)) return;
        return CodeMirror.Pass;
      },
      'Ctrl-Space': () => { complete(false); },
    });
    cm.on('inputRead', (c, ch) => {
      clearTimeout(timer);
      if (ch.origin !== '+input') return;
      const t = ch.text.join('');
      if (/^\w$/.test(t)) timer = setTimeout(() => complete(true), 120);
      else closePop();
    });
    cm.on('cursorActivity', () => { updateTip(); if (popState.open) { const pr = prefixAt(); if (!pr) closePop(); else { const items = candidates(pr.word, ctx); if (!items.length) closePop(); else { popState.items = items; popState.sel = Math.min(popState.sel, items.length - 1); renderPop(ctx); } } } });
    cm.on('blur', () => { setTimeout(() => { if (!cm.hasFocus()) { closePop(); hideTip(); } }, 150); });
    cm.on('scroll', () => { closePop(); hideTip(); });
    return { complete, updateTip };
  }

  // ------------------------------------------------------------ command window (textarea)
  function attachInput(ta, ctx, onFallback) {
    let timer = null;
    const prefix = () => { const pos = ta.selectionStart; const m = /(^|[^\w.])([A-Za-z]\w*)$/.exec(ta.value.slice(0, pos)); return m ? { word: m[2], pos } : null; };
    const caretXY = () => { const r = ta.getBoundingClientRect(); const cs = getComputedStyle(ta);
      const span = document.createElement('span'); span.style.cssText = `position:absolute;visibility:hidden;white-space:pre;font:${cs.font}`; span.textContent = ta.value.slice(0, ta.selectionStart).split('\n').pop(); document.body.appendChild(span);
      const x = r.left + parseFloat(cs.paddingLeft) + span.offsetWidth; span.remove(); return { x, top: r.top, bottom: r.bottom }; };
    const insert = (name) => { const p = prefix(); if (!p) return; ta.value = ta.value.slice(0, p.pos - p.word.length) + name + ta.value.slice(p.pos); ta.selectionStart = ta.selectionEnd = p.pos - p.word.length + name.length; ta.focus(); ta.dispatchEvent(new Event('input')); };
    const complete = (auto) => {
      if (!auto && ctx.fields) {
        const pos = ta.selectionStart;
        const fm = /(^|[^\w.])([A-Za-z]\w*)\.(\w*)$/.exec(ta.value.slice(0, pos));
        if (fm) {
          const word = fm[3];
          const put = (name) => { const at = ta.selectionStart - word.length; ta.value = ta.value.slice(0, at) + name + ta.value.slice(ta.selectionStart); ta.selectionStart = ta.selectionEnd = at + name.length; ta.focus(); ta.dispatchEvent(new Event('input')); };
          ctx.fields(fm[2]).then((list) => {
            const items = list.filter(n => n.startsWith(word) && n !== word).map(n => ({ name: n, kind: 'var' }));
            if (!items.length) return;
            if (items.length === 1) { put(items[0].name); return; }
            const xy = caretXY();
            openPop(items, xy.x - word.length * 7.5, xy.top, put, ctx, true);
          });
          return true;
        }
      }
      const p = prefix();
      if (!p || (auto && p.word.length < 2)) { closePop(); return false; }
      const items = candidates(p.word, ctx);
      if (!items.length) { closePop(); return false; }
      if (!auto && items.length === 1) { insert(items[0].name); return true; }
      const xy = caretXY();
      openPop(items, xy.x - p.word.length * 7.5, xy.top, insert, ctx, true);
      return true;
    };
    const updateTip = () => {
      if (document.activeElement !== ta) { hideTip(); return; }
      const c = callContext(ta.value.slice(0, ta.selectionStart));
      const html = c && tipHtml(c, ctx);
      if (!html) { hideTip(); return; }
      const xy = caretXY();
      showTip(html, xy.x - 40, xy.top, true);
    };
    const keyName = { ArrowDown: 'Down', ArrowUp: 'Up', Enter: 'Enter', Tab: 'Tab', Escape: 'Esc' };
    ta.parentElement.addEventListener('keydown', (e) => {
      if (e.target !== ta) return;
      const k = keyName[e.key];
      if (k && !e.shiftKey && popKey(k)) { e.preventDefault(); e.stopImmediatePropagation(); return; }
      if (e.key === 'Escape' && tip && !tip.hidden) { hideTip(); }
      if (e.key === 'Tab' && !e.shiftKey) { e.preventDefault(); e.stopImmediatePropagation(); if (!complete(false) && onFallback) onFallback(); }
    }, true);
    ta.addEventListener('input', (e) => { clearTimeout(timer); if (e.inputType && e.inputType.startsWith('insert') && /\w$/.test(ta.value.slice(0, ta.selectionStart))) timer = setTimeout(() => complete(true), 150); else if (e.inputType) closePop(); updateTip(); });
    ['keyup', 'click'].forEach((ev) => ta.addEventListener(ev, (e) => { if (!['ArrowUp', 'ArrowDown'].includes(e.key) || !popState.open) updateTip(); }));
    ta.addEventListener('blur', () => setTimeout(() => { if (document.activeElement !== ta) { closePop(); hideTip(); } }, 150));
  }

  const api = { defineMode, scanSigs, callContext, boldArg, attach, attachInput, closePop, hideTip, KEYWORDS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.MCode = api;
})(typeof window !== 'undefined' ? window : globalThis);
