/*
 * transpiler.js — MATLAB source -> Python source (targets py/mlrt runtime).
 * Works in the browser (window / worker global `MTranspiler`) and in Node (module.exports).
 */
(function (root) {
  'use strict';

  const KW = new Set(['if', 'elseif', 'else', 'end', 'for', 'parfor', 'spmd', 'while', 'switch', 'case', 'otherwise', 'try', 'catch',
    'function', 'return', 'break', 'continue', 'global', 'persistent']);
  const CMDWORDS = new Set(['yyaxis', 'cd', 'profile', 'enumeration', 'hold', 'grid', 'clc', 'clear', 'close', 'format', 'axis', 'figure', 'clearvars', 'box', 'warning',
    'more', 'rng', 'legend', 'colorbar', 'drawnow', 'shg', 'pkg', 'clf', 'help', 'doc', 'who', 'whos', 'load', 'save', 'cd',
    'diary', 'echo', 'beep', 'lookfor', 'shading', 'colormap', 'view', 'disp', 'tic', 'toc', 'syms', 'cla', 'home', 'type', 'edit', 'which', 'addpath', 'rmpath', 'path', 'restoredefaultpath', 'dynare']);
  const VALUE_END_OPS = new Set([')', ']', '}', "'", ".'"]);

  class MSyntaxError extends Error {
    constructor(msg, line, col) { super(msg); this.line = line; this.col = col; this.isMSyntax = true; }
  }

  const isDigit = (c) => c >= '0' && c <= '9';
  const isAlpha = (c) => (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z');
  const isAlnum = (c) => isAlpha(c) || isDigit(c) || c === '_';

  // ------------------------------------------------------------------ lexer
  function lex(src) {
    const toks = [];
    const n = src.length;
    let i = 0, line = 1, lineStart = 0;
    const brack = [];
    let sp = false;
    const push = (k, v, s, e, extra) => {
      const t = { k, v, s, e, line, col: s - lineStart + 1, sp };
      if (extra) Object.assign(t, extra);
      toks.push(t); sp = false; return t;
    };
    const lastTok = () => toks.length ? toks[toks.length - 1] : null;
    const onlySpaceBefore = (pos) => { for (let j = lineStart; j < pos; j++) if (src[j] !== ' ' && src[j] !== '\t') return false; return true; };
    const restBlank = (pos) => { for (let j = pos; j < n && src[j] !== '\n'; j++) if (src[j] !== ' ' && src[j] !== '\t' && src[j] !== '\r') return false; return true; };
    const inMatrix = () => brack.length > 0 && (brack[brack.length - 1] === '[' || brack[brack.length - 1] === '{');

    while (i < n) {
      const c = src[i];
      if ((c === '%' || c === '#') && src[i + 1] === '{' && onlySpaceBefore(i) && restBlank(i + 2)) {
        // block comment
        let depth = 0;
        while (i < n) {
          let eol = src.indexOf('\n', i); if (eol < 0) eol = n;
          const ln = src.slice(i, eol).trim();
          if (ln === '%{' || ln === '#{') depth++;
          else if (ln === '%}' || ln === '#}') depth--;
          i = eol;
          if (i < n) { i++; line++; lineStart = i; }
          if (depth === 0) break;
        }
        if (brack.length === 0 || !(brack[brack.length - 1] === '(')) push('nl', '\n', i - 1, i);
        continue;
      }
      if (c === '%' || (c === '#' && !inMatrix())) {
        while (i < n && src[i] !== '\n') i++;
        continue;
      }
      if (c === ' ' || c === '\t' || c === '\r' || c === '\f') { i++; sp = true; continue; }
      if (c === '.' && src[i + 1] === '.' && src[i + 2] === '.') {
        while (i < n && src[i] !== '\n') i++;
        if (i < n) { i++; line++; lineStart = i; }
        sp = true; continue;
      }
      if (c === '\n') {
        const top = brack[brack.length - 1];
        if (top === '(') { i++; line++; lineStart = i; sp = true; continue; }
        push('nl', '\n', i, i + 1); i++; line++; lineStart = i; continue;
      }
      if (isDigit(c) || (c === '.' && isDigit(src[i + 1] || ''))) {
        const s = i;
        while (i < n && isDigit(src[i])) i++;
        if (src[i] === '.' && !('*/\\^\''.includes(src[i + 1] || '') ) && !(src[i + 1] === '.' && src[i + 2] === '.')) {
          i++;
          while (i < n && isDigit(src[i])) i++;
        }
        if ((src[i] === 'e' || src[i] === 'E' || src[i] === 'd' || src[i] === 'D') &&
          (isDigit(src[i + 1] || '') || ((src[i + 1] === '+' || src[i + 1] === '-') && isDigit(src[i + 2] || '')))) {
          i += 2;
          while (i < n && isDigit(src[i])) i++;
        }
        let text = src.slice(s, i).replace(/[dD]/, 'e');
        let im = false;
        if ((src[i] === 'i' || src[i] === 'j') && !isAlnum(src[i + 1] || '')) { im = true; i++; }
        if (src[i] === 'x' && text === '0') { // hex 0x..
          const m = /^[0-9a-fA-F]+/.exec(src.slice(i + 1));
          if (m) { text = String(parseInt(m[0], 16)); i += 1 + m[0].length; }
        }
        push('num', text, s, i, { im });
        continue;
      }
      if (isAlpha(c)) {
        const s = i;
        while (i < n && isAlnum(src[i])) i++;
        let w = src.slice(s, i);
        if (src[i] === '@' && isAlpha(src[i + 1] || '')) {
          let j = i + 1;
          while (j < n && (isAlnum(src[j]) || (src[j] === '.' && isAlpha(src[j + 1] || '')))) j++;
          w = w + '__AT__' + src.slice(i + 1, j).replace(/\./g, '_');
          i = j;
        }
        const prev = lastTok();
        if (KW.has(w) && !(prev && prev.k === 'op' && prev.v === '.' && !prev.sp)) push('kw', w, s, i);
        else push('id', w, s, i);
        continue;
      }
      if (c === "'") {
        const prev = lastTok();
        const valueEnd = prev && (prev.k === 'id' || prev.k === 'num' || prev.k === 'str' ||
          (prev.k === 'op' && VALUE_END_OPS.has(prev.v)) || (prev.k === 'kw' && prev.v === 'end'));
        if (valueEnd && !(sp && inMatrix()) && !(sp && prev.k === 'id' && brack.length === 0 && false)) {
          push('op', "'", i, i + 1); i++; continue;
        }
        const s = i; i++;
        let val = '';
        for (;;) {
          if (i >= n || src[i] === '\n') throw new MSyntaxError('Character vector is not terminated properly.', line, s - lineStart + 1);
          if (src[i] === "'") {
            if (src[i + 1] === "'") { val += "'"; i += 2; continue; }
            i++; break;
          }
          val += src[i]; i++;
        }
        push('str', val, s, i, { dq: false });
        continue;
      }
      if (c === '"') {
        const s = i; i++;
        let val = '';
        for (;;) {
          if (i >= n || src[i] === '\n') throw new MSyntaxError('String is not terminated properly.', line, s - lineStart + 1);
          if (src[i] === '"') {
            if (src[i + 1] === '"') { val += '"'; i += 2; continue; }
            i++; break;
          }
          val += src[i]; i++;
        }
        push('str', val, s, i, { dq: true });
        continue;
      }
      // operators
      const two = src.slice(i, i + 2);
      if (['.*', './', '.\\', '.^', ".'", '==', '~=', '!=', '<=', '>=', '&&', '||'].includes(two)) {
        let v = two === '!=' ? '~=' : two;
        if (v === ".'") {
          push('op', v, i, i + 2); i += 2; continue;
        }
        push('op', v, i, i + 2); i += 2; continue;
      }
      if ('+-*/\\^<>&|~!=:,;()[]{}.@'.includes(c)) {
        let v = c === '!' ? '~' : c;
        if (v === '(' ) brack.push('(');
        else if (v === '[') brack.push('[');
        else if (v === '{') {
          const prev = lastTok();
          const valueEnd = prev && !sp && (prev.k === 'id' || (prev.k === 'op' && (prev.v === ')' || prev.v === '}' || prev.v === ']')));
          const prevVal = prev && (prev.k === 'id' || (prev.k === 'op' && (prev.v === ')' || prev.v === '}' || prev.v === ']')));
          brack.push((valueEnd || (prevVal && !inMatrix())) ? '(' : '{');
        } else if (v === ')' || v === ']' || v === '}') brack.pop();
        push('op', v, i, i + 1); i++; continue;
      }
      throw new MSyntaxError(`Invalid text character. Check for unsupported symbol, invisible character, or pasting of non-ASCII characters ('${c}').`, line, i - lineStart + 1);
    }
    push('eof', '', n, n);
    return toks;
  }

  // ------------------------------------------------------------------ parser
  class Parser {
    constructor(src) {
      this.src = src;
      this.t = lex(src);
      this.p = 0;
      this.ctx = [];
      this.idxDepth = 0;
    }
    peek(o = 0) { return this.t[Math.min(this.p + o, this.t.length - 1)]; }
    next() { return this.t[this.p++]; }
    isOp(v, o = 0) { const t = this.peek(o); return t.k === 'op' && t.v === v; }
    isKw(v, o = 0) { const t = this.peek(o); return t.k === 'kw' && t.v === v; }
    err(msg, tok) { tok = tok || this.peek(); throw new MSyntaxError(msg, tok.line, tok.col); }
    invalid(tok) {
      tok = tok || this.peek();
      if (tok.k === 'eof') this.err('Invalid expression. Check for missing or unbalanced delimiters.', tok);
      if (tok.k === 'kw') this.err(`Illegal use of reserved keyword "${tok.v}".`, tok);
      this.err('Invalid expression. When calling a function or indexing a variable, use parentheses. Otherwise, check for mismatched delimiters.', tok);
    }
    expectOp(v) {
      const t = this.peek();
      if (t.k === 'op' && t.v === v) return this.next();
      if (v === ')' || v === ']' || v === '}') this.err(`Invalid expression. When calling a function or indexing a variable, use parentheses. Otherwise, check for mismatched delimiters.`, t);
      this.err(`Invalid syntax: expected '${v}'.`, t);
    }
    wsSens() { const c = this.ctx[this.ctx.length - 1]; return c === '[' || c === '{'; }
    skipSeps() { for (;;) { const t = this.peek(); if (t.k === 'nl' || (t.k === 'op' && (t.v === ';' || t.v === ','))) this.p++; else break; } }
    skipNl() { while (this.peek().k === 'nl') this.p++; }

    parseFile() {
      this.skipSeps();
      if (this.peek().k === 'id' && this.peek().v === 'classdef') return this.parseClass();
      const funcs = [];
      let body = [];
      let kind = 'script';
      if (this.isKw('function')) {
        kind = 'function';
        while (true) {
          this.skipSeps();
          if (this.peek().k === 'eof') break;
          if (!this.isKw('function')) this.err('Function file contains code after the function definitions (or an extra "end").');
          funcs.push(this.parseFunction());
        }
      } else {
        body = this.parseBlock(new Set(), true);
        while (true) {
          this.skipSeps();
          if (this.peek().k === 'eof') break;
          if (this.isKw('function')) { funcs.push(this.parseFunction()); continue; }
          const t = this.peek();
          if (t.k === 'kw' && t.v === 'end') this.err('Illegal use of reserved keyword "end". (Extra "end" without a matching if/for/while/function?)', t);
          this.invalid(t);
        }
      }
      return { kind, body, funcs };
    }

    parseBlock(terms, stopAtFunction) {
      const stmts = [];
      for (;;) {
        this.skipSeps();
        const t = this.peek();
        if (t.k === 'eof') break;
        if (t.k === 'kw' && terms.has(t.v)) break;
        if (t.k === 'kw' && t.v === 'function') {
          if (stopAtFunction) break;
          if (terms.has('function')) break;
          this.err('Function definitions are not supported in this context. Functions can only be created as local or nested functions in code files.', t);
        }
        if (t.k === 'kw' && t.v === 'end' && !terms.has('end')) this.err('Illegal use of reserved keyword "end".', t);
        stmts.push(this.parseStatement());
      }
      return stmts;
    }

    terminator() {
      const t = this.peek();
      if (t.k === 'op' && t.v === ';') { this.next(); return false; }
      if (t.k === 'op' && t.v === ',') { this.next(); return true; }
      if (t.k === 'nl') { this.next(); return true; }
      if (t.k === 'eof') return true;
      if (t.k === 'kw' && ['end', 'else', 'elseif', 'case', 'otherwise', 'catch', 'function'].includes(t.v)) return true;
      if (t.k === 'op' && t.v === '=') this.err("Incorrect use of '=' operator. Assign a value to a variable using '=' and compare values for equality using '=='.", t);
      this.err('Invalid expression. Check for missing multiplication operator, missing or unbalanced delimiters, or other syntax error. To construct matrices, use brackets instead of parentheses.', t);
    }
    endTerm() { const t = this.peek(); if (t.k === 'op' && (t.v === ';' || t.v === ',')) this.next(); else if (t.k === 'nl') this.next(); }

    parseStatement() {
      const t = this.peek();
      const line = t.line;
      if (t.k === 'kw') {
        switch (t.v) {
          case 'if': return this.parseIf();
          case 'for': case 'parfor': return this.parseFor();
          case 'spmd': {   // one worker: the body runs once
            this.next();
            if (this.isOp('(')) this.skipParenGroup();
            this.t.splice(this.p, 0, Object.assign({}, t, { k: 'kw', v: 'if' }), Object.assign({}, t, { k: 'id', v: 'true' }));
            return this.parseIf();
          }
          case 'while': return this.parseWhile();
          case 'switch': return this.parseSwitch();
          case 'try': return this.parseTry();
          case 'break': case 'continue': case 'return': this.next(); this.endTerm(); return { t: t.v, line };
          case 'global': case 'persistent': {
            this.next(); const names = [];
            while (this.peek().k === 'id') names.push(this.next().v);
            this.endTerm();
            return { t: t.v, names, line };
          }
          default: this.invalid(t);
        }
      }
      // command syntax
      if (t.k === 'id' && CMDWORDS.has(t.v)) {
        const n1 = this.peek(1);
        if (n1.sp && n1.line === t.line && (n1.k === 'id' || n1.k === 'kw' || (n1.k === 'num' && ['format', 'figure', 'close', 'rng', 'help', 'doc'].includes(t.v)) || (n1.k === 'op' && n1.v === '-' && (t.v === 'clear' || t.v === 'save' || t.v === 'load')) || (t.v === 'cd' && n1.k === 'op' && /^[.\/]/.test(n1.v)))
          && !(this.peek(2).k === 'op' && ['=', '('].includes(this.peek(2).v) && !this.peek(2).sp && !(t.v === 'syms' && this.peek(2).v === '(')) && !(n1.k === 'op' && n1.v === '=')) {
          this.next();
          let j = this.p;
          while (true) {
            const tk = this.t[j];
            if (tk.k === 'eof' || tk.k === 'nl' || (tk.k === 'op' && (tk.v === ';' || tk.v === ','))) break;
            j++;
          }
          const startPos = this.t[this.p].s;
          const endPos = this.t[j - 1].e;
          const raw = this.src.slice(startPos, endPos).trim();
          const args = raw.length ? raw.split(/\s+/) : [];
          this.p = j;
          const show = this.terminator();
          return { t: 'cmd', name: t.v, args, show, line };
        }
      }
      if (t.k === 'op' && t.v === '[' && this.isMultiAssign()) {
        const lhs = this.parseLhsList();
        this.expectOp('=');
        const rhs = this.parseExpr();
        const show = this.terminator();
        return { t: 'masg', lhs, rhs, show, line };
      }
      const e = this.parseExpr();
      if (this.isOp('=')) {
        const eqTok = this.next();
        const lv = this.toLval(e, eqTok);
        const rhs = this.parseExpr();
        const show = this.terminator();
        return { t: 'asg', lhs: lv, rhs, show, line };
      }
      const show = this.terminator();
      return { t: 'expr', e, show, line };
    }

    isMultiAssign() {
      let depth = 0;
      for (let j = this.p; j < this.t.length; j++) {
        const tk = this.t[j];
        if (tk.k === 'eof') return false;
        if (tk.k === 'nl' && depth <= 1 && j > this.p) { /* allowed inside brackets? */ }
        if (tk.k === 'op') {
          if (tk.v === '[' || tk.v === '(' || tk.v === '{') depth++;
          else if (tk.v === ']' || tk.v === ')' || tk.v === '}') {
            depth--;
            if (depth === 0) {
              const nx = this.t[j + 1];
              return nx && nx.k === 'op' && nx.v === '=';
            }
          }
        }
      }
      return false;
    }

    parseLhsList() {
      this.expectOp('[');
      this.ctx.push('[');
      const items = [];
      for (;;) {
        const t = this.peek();
        if (t.k === 'op' && t.v === ']') break;
        if (t.k === 'op' && t.v === ',') { this.next(); continue; }
        if (t.k === 'op' && t.v === '~') {
          const nt = this.peek(1);
          if ((nt.k === 'op' && (nt.v === ',' || nt.v === ']')) || nt.sp) { this.next(); items.push(null); continue; }
        }
        const e = this.parsePostfix();
        items.push(this.toLval(e, t));
      }
      this.ctx.pop();
      this.expectOp(']');
      return items;
    }

    toLval(e, tok) {
      const path = [];
      let cur = e;
      while (true) {
        if (cur.t === 'id') { path.reverse(); return { root: cur.name, path }; }
        if (cur.t === 'idx') { path.push({ k: cur.br, args: cur.args }); cur = cur.base; continue; }
        if (cur.t === 'fld') { path.push({ k: '.', name: cur.name, dyn: cur.dyn }); cur = cur.base; continue; }
        this.err("Incorrect use of '=' operator. Assign a value to a variable using '=' and compare values for equality using '=='.", tok);
      }
    }

    parseIf() {
      const line = this.next().line;
      const clauses = [];
      let cond = this.parseExpr();
      let body = this.parseBlock(new Set(['elseif', 'else', 'end']));
      clauses.push({ cond, body });
      let els = null;
      for (;;) {
        const t = this.peek();
        if (t.k === 'kw' && t.v === 'elseif') { this.next(); cond = this.parseExpr(); body = this.parseBlock(new Set(['elseif', 'else', 'end'])); clauses.push({ cond, body }); continue; }
        if (t.k === 'kw' && t.v === 'else') { this.next(); els = this.parseBlock(new Set(['end'])); continue; }
        if (t.k === 'kw' && t.v === 'end') { this.next(); this.endTerm(); break; }
        this.err('At least one END is missing: the statement may begin here.', { line, col: 1 });
      }
      return { t: 'if', clauses, els, line };
    }
    parseFor() {
      const line = this.next().line;
      let paren = false;
      if (this.isOp('(') && this.peek(1).k === 'id' && this.peek(2).k === 'op' && this.peek(2).v === '=') { this.next(); paren = true; this.ctx.push('('); }
      const v = this.peek();
      if (v.k !== 'id') this.err('Invalid FOR loop: expected a loop variable.', v);
      this.next();
      this.expectOp('=');
      const e = this.parseExpr();
      if (paren) { this.ctx.pop(); this.expectOp(')'); }
      const body = this.parseBlock(new Set(['end']));
      if (!this.isKw('end')) this.err('At least one END is missing: the statement may begin here.', { line, col: 1 });
      this.next(); this.endTerm();
      return { t: 'for', v: v.v, e, body, line };
    }
    parseWhile() {
      const line = this.next().line;
      const cond = this.parseExpr();
      const body = this.parseBlock(new Set(['end']));
      if (!this.isKw('end')) this.err('At least one END is missing: the statement may begin here.', { line, col: 1 });
      this.next(); this.endTerm();
      return { t: 'while', cond, body, line };
    }
    parseSwitch() {
      const line = this.next().line;
      const e = this.parseExpr();
      this.skipSeps();
      const cases = [];
      let other = null;
      for (;;) {
        this.skipSeps();
        const t = this.peek();
        if (t.k === 'kw' && t.v === 'case') { this.next(); const v = this.parseExpr(); const body = this.parseBlock(new Set(['case', 'otherwise', 'end'])); cases.push({ v, body }); continue; }
        if (t.k === 'kw' && t.v === 'otherwise') { this.next(); other = this.parseBlock(new Set(['case', 'otherwise', 'end'])); continue; }
        if (t.k === 'kw' && t.v === 'end') { this.next(); this.endTerm(); break; }
        this.err('At least one END is missing: the statement may begin here.', { line, col: 1 });
      }
      return { t: 'switch', e, cases, other, line };
    }
    parseTry() {
      const line = this.next().line;
      const body = this.parseBlock(new Set(['catch', 'end']));
      let id = null, cbody = [];
      if (this.isKw('catch')) {
        const ct = this.next();
        const nt = this.peek();
        if (nt.k === 'id' && nt.line === ct.line && !(this.peek(1).k === 'op' && ['=', '(', '.'].includes(this.peek(1).v))) { id = nt.v; this.next(); }
        cbody = this.parseBlock(new Set(['end']));
      }
      if (!this.isKw('end')) this.err('At least one END is missing: the statement may begin here.', { line, col: 1 });
      this.next(); this.endTerm();
      return { t: 'try', body, id, cbody, line };
    }
    skipParenGroup() {
      // skip a balanced ( ... ) group, return the raw token values
      const vals = [];
      let depth = 0;
      do {
        const t = this.next();
        if (t.k === 'eof') this.err('Invalid class definition: unbalanced parentheses.', t);
        if (t.k === 'op' && t.v === '(') depth++;
        else if (t.k === 'op' && t.v === ')') depth--;
        else vals.push(t);
      } while (depth > 0);
      return vals;
    }
    parseClass() {
      const ct = this.next();
      let attrs = [];
      if (this.isOp('(')) attrs = this.skipParenGroup().filter(t => t.k === 'id').map(t => t.v);
      const nt = this.next();
      if (nt.k !== 'id') this.err('Invalid class name.', nt);
      const supers = [];
      if (this.isOp('<')) {
        this.next();
        for (;;) {
          let nm = this.next();
          if (nm.k !== 'id') this.err('Invalid superclass name.', nm);
          let full = nm.v;
          while (this.isOp('.') && this.peek(1).k === 'id') { this.next(); full += '.' + this.next().v; }
          supers.push(full);
          if (this.isOp('&')) { this.next(); continue; }
          break;
        }
      }
      const props = [], methods = [], enums = [];
      for (;;) {
        this.skipSeps();
        const t = this.peek();
        if (t.k === 'eof') this.err("At least one END is missing: the classdef '" + nt.v + "' needs an END.", ct);
        if (t.k === 'kw' && t.v === 'end') { this.next(); break; }
        if (t.k === 'id' && ['properties', 'methods', 'events', 'enumeration'].includes(t.v)) {
          this.next();
          let battrs = [];
          if (this.isOp('(')) {
            const raw = this.skipParenGroup();
            // Static, Dependent, Constant, Abstract, Access = private, Hidden, SetAccess = ...
            for (let k = 0; k < raw.length; k++) {
              const r = raw[k];
              if (r.k !== 'id') continue;
              const nx = raw[k + 1];
              if (nx && nx.k === 'op' && nx.v === '=') {
                const val = raw[k + 2];
                if (val && val.k === 'id' && val.v === 'false') { k += 2; continue; }
                battrs.push(r.v + '=' + (val ? val.v : '')); k += 2; continue;
              }
              if (nx && nx.k === 'op' && nx.v === '~') continue;
              battrs.push(r.v);
            }
          }
          if (t.v === 'properties') {
            for (;;) {
              this.skipSeps();
              const q = this.peek();
              if (q.k === 'kw' && q.v === 'end') { this.next(); break; }
              if (q.k === 'eof') this.err('properties block is missing END.', t);
              const pn = this.next();
              if (pn.k !== 'id') this.err('Invalid property name.', pn);
              // skip size/class/validators until '=' or end of line
              let def = null;
              for (;;) {
                const z = this.peek();
                if (z.k === 'nl' || z.k === 'eof' || (z.k === 'op' && (z.v === ';' || z.v === ','))) break;
                if (z.k === 'op' && z.v === '=') { this.next(); def = this.parseExpr(); break; }
                if (z.k === 'op' && (z.v === '(' || z.v === '{')) { this.next(); let d = 1; while (d > 0) { const y = this.next(); if (y.k === 'eof') break; if (y.k === 'op' && (y.v === '(' || y.v === '{')) d++; if (y.k === 'op' && (y.v === ')' || y.v === '}')) d--; } continue; }
                this.next();
              }
              props.push({ name: pn.v, def, attrs: battrs, line: pn.line });
            }
          } else if (t.v === 'methods') {
            for (;;) {
              this.skipSeps();
              const q = this.peek();
              if (q.k === 'kw' && q.v === 'end') { this.next(); break; }
              if (q.k === 'eof') this.err('methods block is missing END.', t);
              if (q.k === 'kw' && q.v === 'function') { const f = this.parseFunction(); f.attrs = battrs; methods.push(f); continue; }
              // method signature only (defined in a separate file): skip the line
              while (!(this.peek().k === 'nl' || this.peek().k === 'eof')) this.next();
            }
          } else if (t.v === 'enumeration') {
            for (;;) {
              this.skipSeps();
              const q = this.peek();
              if (q.k === 'kw' && q.v === 'end') { this.next(); break; }
              if (q.k === 'eof') this.err('enumeration block is missing END.', t);
              const en = this.next();
              if (en.k !== 'id') this.err('Invalid enumeration member name.', en);
              const eargs = [];
              if (this.isOp('(')) {
                this.next(); this.ctx.push('(');
                while (!this.isOp(')')) { if (this.isOp(',')) { this.next(); continue; } eargs.push(this.parseExpr()); }
                this.ctx.pop(); this.next();
              }
              enums.push({ name: en.v, args: eargs });
            }
          } else {
            // events: skipped
            let depth = 0;
            for (;;) {
              const q = this.next();
              if (q.k === 'eof') break;
              if (q.k === 'kw' && q.v === 'end' && depth === 0) break;
            }
          }
          continue;
        }
        this.err('Invalid class definition: expected properties, methods, events or end.', t);
      }
      this.skipSeps();
      for (;;) {
        this.skipSeps();
        if (this.peek().k === 'eof') break;
        if (this.isKw('function')) { const f = this.parseFunction(); f.attrs = ['Local']; methods.push(f); continue; }
        this.err('Code after the classdef END is not allowed (only local functions).', this.peek());
      }
      return { kind: 'class', name: nt.v, attrs, supers, props, methods, enums, body: [], funcs: [] };
    }
    parseFunction() {
      const ft = this.next();
      const line = ft.line;
      let outs = [];
      let name = null;
      if (this.isOp('[')) {
        this.next();
        while (!this.isOp(']')) {
          const t = this.next();
          if (t.k === 'id') outs.push(t.v);
          else if (t.k === 'op' && t.v === ',') continue;
          else if (t.k === 'eof') this.err('Invalid function definition.', t);
        }
        this.next();
        this.expectOp('=');
        name = this.next();
      } else {
        const a = this.next();
        if (a.k !== 'id') this.err('Invalid function name.', a);
        if (this.isOp('=')) { this.next(); outs = [a.v]; name = this.next(); } else name = a;
      }
      if (!name || name.k !== 'id') this.err('Invalid function name.', name);
      let fname = name.v;
      while (this.isOp('.') && this.peek(1).k === 'id') { this.next(); fname += '_' + this.next().v; }
      const params = [];
      if (this.isOp('(')) {
        this.next();
        let k = 0;
        while (!this.isOp(')')) {
          const t = this.next();
          if (t.k === 'id') params.push(t.v);
          else if (t.k === 'op' && t.v === '~') params.push('_tilde' + (k++));
          else if (t.k === 'op' && t.v === ',') continue;
          else this.err('Invalid parameter list in function definition.', t);
        }
        this.next();
      }
      const args = this.parseArgBlocks();
      let body = this.parseBlock(new Set(['end', 'function']));
      const nested = [];
      let hasEnd = false;
      for (;;) {
        if (this.isKw('end')) { this.next(); this.endTerm(); hasEnd = true; break; }
        if (this.isKw('function')) {
          // a function inside this one is nested if it ends with "end" and this function goes on to its own "end"
          const save = this.p;
          const g = this.parseFunction();
          if (g.hasEnd) {
            const more = this.parseBlock(new Set(['end', 'function']));
            if (this.isKw('end') || this.isKw('function')) { nested.push(g); body = body.concat(more); continue; }
          }
          this.p = save;
        }
        break;
      }
      return { name: fname, outs, params, body, line, args, nested, hasEnd };
    }

    // arguments ... end blocks at the top of a function body
    parseArgBlocks() {
      const specs = [];
      for (;;) {
        this.skipSeps();
        const t = this.peek();
        if (!(t.k === 'id' && t.v === 'arguments' && (this.peek(1).k === 'nl' || this.isOp('(', 1) || this.isOp(';', 1)))) break;
        this.next();
        let output = false;
        if (this.isOp('(')) {
          this.next();
          while (!this.isOp(')')) {
            const q = this.next();
            if (q.k === 'eof') this.err('Invalid arguments block.', q);
            if (q.k === 'id' && q.v === 'Output') output = true;
            if (q.k === 'id' && q.v === 'Repeating') this.err('Repeating arguments blocks are not supported in EconLab.', q);
          }
          this.next();
        }
        for (;;) {
          this.skipSeps();
          if (this.isKw('end')) { this.next(); break; }
          const nt = this.next();
          if (nt.k !== 'id') this.err('Invalid argument declaration in arguments block.', nt);
          const sp = { name: nt.v, field: null, dims: null, cls: null, vals: [], def: null, line: nt.line };
          if (this.isOp('.') && this.peek(1).k === 'id') { this.next(); sp.field = this.next().v; }
          if (this.isOp('(')) {
            this.next(); sp.dims = [];
            while (!this.isOp(')')) {
              const q = this.next();
              if (q.k === 'num') sp.dims.push(Number(q.v));
              else if (q.k === 'op' && q.v === ':') sp.dims.push(-1);
              else if (q.k === 'op' && q.v === ',') continue;
              else this.err('Invalid size in arguments block.', q);
            }
            this.next();
          }
          if (this.peek().k === 'id' && this.peek().line === nt.line) {
            sp.cls = this.next().v;
            while (this.isOp('.') && this.peek(1).k === 'id') { this.next(); sp.cls += '.' + this.next().v; }
          }
          if (this.isOp('{')) {
            this.next(); this.ctx.push('(');
            while (!this.isOp('}')) {
              if (this.isOp(',')) { this.next(); continue; }
              sp.vals.push(this.parseExpr());
            }
            this.ctx.pop(); this.next();
          }
          if (this.isOp('=')) { this.next(); sp.def = this.parseExpr(); }
          if (!output) specs.push(sp);
          this.endTerm();
        }
      }
      return specs;
    }

    // ---------------- expressions
    parseExpr() { return this.parseOrOr(); }
    binLoop(sub, ops) {
      let a = sub();
      for (;;) {
        const t = this.peek();
        if (t.k === 'op' && ops.includes(t.v)) {
          if (this.wsSens() && (t.v === '+' || t.v === '-') && t.sp && !this.peek(1).sp) break;
          this.next();
          const b = sub();
          a = { t: 'bin', op: t.v, a, b };
        } else break;
      }
      return a;
    }
    parseOrOr() { return this.binLoop(() => this.parseAndAnd(), ['||']); }
    parseAndAnd() { return this.binLoop(() => this.parseOr(), ['&&']); }
    parseOr() { return this.binLoop(() => this.parseAnd(), ['|']); }
    parseAnd() { return this.binLoop(() => this.parseCmp(), ['&']); }
    parseCmp() { return this.binLoop(() => this.parseRange(), ['==', '~=', '<', '<=', '>', '>=']); }
    parseRange() {
      const a = this.parseAdd();
      if (this.isOp(':') && !(this.peek(1).k === 'op' && [',', ')', '}', ']'].includes(this.peek(1).v)) && this.peek(1).k !== 'nl' && this.peek(1).k !== 'eof') {
        this.next();
        const b = this.parseAdd();
        if (this.isOp(':')) {
          this.next();
          const c = this.parseAdd();
          return { t: 'range', a, s: b, b: c };
        }
        return { t: 'range', a, s: null, b };
      }
      return a;
    }
    parseAdd() { return this.binLoop(() => this.parseMul(), ['+', '-']); }
    parseMul() { return this.binLoop(() => this.parseUnary(), ['*', '/', '\\', '.*', './', '.\\']); }
    parseUnary() {
      const t = this.peek();
      if (t.k === 'op' && (t.v === '-' || t.v === '+' || t.v === '~')) {
        this.next();
        const a = this.parseUnary();
        if (t.v === '-' && a.t === 'num' && !a.im) return { t: 'num', v: -a.v, text: '-' + a.text, im: false };
        return { t: 'un', op: t.v, a };
      }
      return this.parsePow();
    }
    parsePow() {
      let a = this.parsePostfix();
      for (;;) {
        const t = this.peek();
        if (t.k === 'op' && (t.v === '^' || t.v === '.^')) {
          this.next();
          const b = this.parsePowOperand();
          a = { t: 'bin', op: t.v, a, b };
        } else break;
      }
      return a;
    }
    parsePowOperand() {
      const t = this.peek();
      if (t.k === 'op' && (t.v === '-' || t.v === '+' || t.v === '~')) {
        this.next();
        const a = this.parsePowOperand();
        return { t: 'un', op: t.v, a };
      }
      return this.parsePostfix();
    }
    parsePostfix() {
      let e = this.parsePrimary();
      for (;;) {
        const t = this.peek();
        if (t.k !== 'op') break;
        if (t.v === '(') {
          if (this.wsSens() && t.sp) break;
          const args = this.parseArgs('(', ')');
          e = { t: 'idx', base: e, args, br: '()' };
        } else if (t.v === '{') {
          if (this.wsSens() && t.sp) break;
          const args = this.parseArgs('{', '}');
          e = { t: 'idx', base: e, args, br: '{}' };
        } else if (t.v === '.' ) {
          const nt = this.peek(1);
          if (nt.k === 'id' || nt.k === 'kw') { this.next(); this.next(); e = { t: 'fld', base: e, name: nt.v }; }
          else if (nt.k === 'op' && nt.v === '(') {
            this.next(); this.next(); this.ctx.push('(');
            const de = this.parseExpr();
            this.ctx.pop(); this.expectOp(')');
            e = { t: 'fld', base: e, dyn: de };
          } else this.invalid(nt);
        } else if (t.v === "'" || t.v === ".'") {
          this.next();
          e = { t: 'post', op: t.v, a: e };
        } else break;
      }
      return e;
    }
    parseArgs(open, close) {
      this.expectOp(open);
      this.ctx.push('(');
      this.idxDepth++;
      const args = [];
      this.skipNl();
      if (this.isOp(close)) { this.next(); this.ctx.pop(); this.idxDepth--; return args; }
      for (;;) {
        this.skipNl();
        if (this.isOp(':') && (this.isOp(',', 1) || this.isOp(close, 1))) { this.next(); args.push({ t: 'colon' }); }
        else args.push(this.parseExpr());
        this.skipNl();
        if (this.isOp(',')) { this.next(); continue; }
        if (this.isOp(close)) { this.next(); break; }
        this.err('Invalid expression. When calling a function or indexing a variable, use parentheses. Otherwise, check for mismatched delimiters.');
      }
      this.ctx.pop();
      this.idxDepth--;
      return args;
    }
    parsePrimary() {
      const t = this.peek();
      if (t.k === 'num') { this.next(); return { t: 'num', v: Number(t.v), text: t.v, im: t.im }; }
      if (t.k === 'str') { this.next(); return { t: 'str', v: t.v, dq: t.dq }; }
      if (t.k === 'id') { this.next(); return { t: 'id', name: t.v, line: t.line }; }
      if (t.k === 'kw' && t.v === 'end') {
        if (this.idxDepth > 0) { this.next(); return { t: 'end' }; }
        this.err('Illegal use of reserved keyword "end".', t);
      }
      if (t.k === 'op') {
        if (t.v === '(') {
          this.next();
          this.ctx.push('(');
          const saved = this.idxDepth;
          const e = this.parseExpr();
          this.idxDepth = saved;
          this.ctx.pop();
          this.expectOp(')');
          return { t: 'paren', e };
        }
        if (t.v === '[') return this.parseMatrix('[', ']', 'mat');
        if (t.v === '{') return this.parseMatrix('{', '}', 'cell');
        if (t.v === '@') {
          this.next();
          if (this.isOp('(')) {
            const startTok = t;
            this.next();
            const params = [];
            while (!this.isOp(')')) {
              const p = this.next();
              if (p.k === 'id') params.push(p.v);
              else if (p.k === 'op' && p.v === '~') params.push('_tilde' + params.length);
              else if (p.k === 'op' && p.v === ',') continue;
              else this.err('Invalid anonymous function parameter list.', p);
            }
            const close = this.next();
            const savedIdx = this.idxDepth; this.idxDepth = 0;
            const savedCtx = this.ctx; this.ctx = this.wsSens() ? ['['] : ['('];
            if (savedCtx.length && (savedCtx[savedCtx.length - 1] === '[' || savedCtx[savedCtx.length - 1] === '{')) this.ctx = ['['];
            const body = this.parseExpr();
            this.ctx = savedCtx;
            this.idxDepth = savedIdx;
            const last = this.t[this.p - 1];
            const head = this.src.slice(startTok.s, close.e).replace(/\s+/g, '');
            const tail = this.src.slice(close.e, last.e).trim();
            return { t: 'anon', params, body, src: head + tail };
          }
          const nm = this.next();
          if (nm.k !== 'id') this.invalid(nm);
          let name = nm.v;
          while (this.isOp('.') && this.peek(1).k === 'id' && !this.peek(1).sp) { this.next(); name += '.' + this.next().v; }
          return { t: 'fh', name };
        }
        if (t.v === ':') { this.next(); return { t: 'colon' }; }
      }
      this.invalid(t);
    }
    parseMatrix(open, close, kind) {
      this.expectOp(open);
      this.ctx.push(open === '[' ? '[' : '{');
      const rows = [[]];
      for (;;) {
        const t = this.peek();
        if (t.k === 'op' && t.v === close) { this.next(); break; }
        if (t.k === 'eof') this.err(`Invalid expression. Check for missing or unbalanced delimiters ('${close}' expected).`, t);
        if ((t.k === 'op' && t.v === ';') || t.k === 'nl') { this.next(); if (rows[rows.length - 1].length) rows.push([]); continue; }
        if (t.k === 'op' && t.v === ',') { this.next(); continue; }
        const e = this.parseExpr();
        rows[rows.length - 1].push(e);
        const a = this.peek();
        if (a.k === 'op' && (a.v === ',' || a.v === ';' || a.v === close)) continue;
        if (a.k === 'nl') continue;
        if (a.sp) continue;
        if (a.k === 'op' && (a.v === "'" )) continue;
        this.err('Invalid expression. Check for missing multiplication operator, missing or unbalanced delimiters, or other syntax error.', a);
      }
      this.ctx.pop();
      while (rows.length && rows[rows.length - 1].length === 0) rows.pop();
      return { t: kind, rows };
    }
  }

  // ------------------------------------------------------------------ code generation
  const BINFN = {
    '+': '_plus', '-': '_minus', '*': '_mtimes', '/': '_mrdiv', '\\': '_mldiv', '^': '_mpow',
    '.*': '_times', './': '_rdiv', '.\\': '_ldiv', '.^': '_pow',
    '<': '_lt', '<=': '_le', '>': '_gt', '>=': '_ge', '==': '_eq', '~=': '_ne', '&': '_and', '|': '_or',
  };
  const pyStr = (s) => JSON.stringify(s).split('\u2028').join('\\u2028').split('\u2029').join('\\u2029');
  const pyNum = (v) => {
    if (!isFinite(v)) return v > 0 ? 'math.inf' : (v < 0 ? '(-math.inf)' : 'math.nan');
    if (Object.is(v, -0)) return '(-0.0)';  // -0 phai giu dau: 1/-0 = -Inf
    let s = String(v);
    if (/^-?\d+$/.test(s)) s += '.0';
    if (s.startsWith('-')) s = '(' + s + ')';
    return s;
  };

  class Gen {
    constructor(fileName) {
      this.fileName = fileName;
      this.tmp = 0;
      this.out = [];
    }
    t(prefix) { return '_' + prefix + (++this.tmp); }
    emit(ind, s) { this.out.push('    '.repeat(ind) + s); }

    // ---------- analysis
    assignedNames(stmts, set) {
      for (const s of stmts) {
        switch (s.t) {
          case 'asg': set.add(s.lhs.root); break;
          case 'masg': for (const l of s.lhs) if (l) set.add(l.root); break;
          case 'for': set.add(s.v); this.assignedNames(s.body, set); break;
          case 'while': this.assignedNames(s.body, set); break;
          case 'if': for (const c of s.clauses) this.assignedNames(c.body, set); if (s.els) this.assignedNames(s.els, set); break;
          case 'switch': for (const c of s.cases) this.assignedNames(c.body, set); if (s.other) this.assignedNames(s.other, set); break;
          case 'try': this.assignedNames(s.body, set); if (s.id) set.add(s.id); this.assignedNames(s.cbody, set); break;
          case 'global': case 'persistent': for (const n of s.names) set.add(n); break;
        }
      }
      return set;
    }
    collectDecl(stmts, kind, set) {
      for (const s of stmts) {
        if (s.t === kind) for (const n of s.names) set.add(n);
        if (s.body) this.collectDecl(s.body, kind, set);
        if (s.clauses) for (const c of s.clauses) this.collectDecl(c.body, kind, set);
        if (s.els) this.collectDecl(s.els, kind, set);
        if (s.cases) for (const c of s.cases) this.collectDecl(c.body, kind, set);
        if (s.other) this.collectDecl(s.other, kind, set);
        if (s.cbody) this.collectDecl(s.cbody, kind, set);
      }
      return set;
    }
    containsEnd(e) {
      if (!e || typeof e !== 'object') return false;
      switch (e.t) {
        case 'end': return true;
        // an `end` inside a call like max(1,end-2) belongs to the enclosing index when the name is a function
        case 'idx': return this.containsEnd(e.base) || (e.base.t === 'id' && e.br === '()' && e.args.some(a => this.containsEnd(a)));
        case 'anon': return false;
        case 'bin': return this.containsEnd(e.a) || this.containsEnd(e.b);
        case 'un': case 'post': return this.containsEnd(e.a);
        case 'paren': return this.containsEnd(e.e);
        case 'range': return this.containsEnd(e.a) || this.containsEnd(e.s) || this.containsEnd(e.b);
        case 'fld': return this.containsEnd(e.base) || this.containsEnd(e.dyn);
        case 'mat': case 'cell': return e.rows.some(r => r.some(x => this.containsEnd(x)));
        default: return false;
      }
    }
    freeIds(e, set) {
      if (!e || typeof e !== 'object') return set;
      switch (e.t) {
        case 'id': set.add(e.name); break;
        case 'idx': this.freeIds(e.base, set); e.args.forEach(a => this.freeIds(a, set)); break;
        case 'anon': { const inner = this.freeIds(e.body, new Set()); for (const n of inner) if (!e.params.includes(n)) set.add(n); break; }
        case 'bin': this.freeIds(e.a, set); this.freeIds(e.b, set); break;
        case 'un': case 'post': this.freeIds(e.a, set); break;
        case 'paren': this.freeIds(e.e, set); break;
        case 'range': this.freeIds(e.a, set); this.freeIds(e.s, set); this.freeIds(e.b, set); break;
        case 'fld': this.freeIds(e.base, set); if (e.dyn) this.freeIds(e.dyn, set); break;
        case 'mat': case 'cell': e.rows.forEach(r => r.forEach(x => this.freeIds(x, set))); break;
      }
      return set;
    }

    // ---------- expressions
    varRef(name, ctx) {
      if (ctx.globals && ctx.globals.has(name)) return `_G[${pyStr(name)}]`;
      if (ctx.persist && ctx.persist.has(name)) return `${ctx.pname}[${pyStr(name)}]`;
      if (ctx.kind === 'func' && ctx.locals.has(name)) return `V[${pyStr(name)}]`;
      if (ctx.kind === 'anon' && ctx.params.has(name)) return `V[${pyStr(name)}]`;
      return null;
    }
    holder(name, ctx) {
      if (ctx.globals && ctx.globals.has(name)) return '_G';
      if (ctx.persist && ctx.persist.has(name)) return ctx.pname;
      return 'V';
    }
    gx(e, ctx, nargout = '1') {
      switch (e.t) {
        case 'num': return e.im ? `complex(0.0, ${pyNum(e.v)})` : pyNum(e.v);
        case 'str': return e.dq ? `_S(${pyStr(e.v)})` : pyStr(e.v);
        case 'id': {
          const r = this.varRef(e.name, ctx);
          if (r) return r;
          if (ctx.kind === 'script' && ctx.assigned && ctx.assigned.has(e.name) && nargout === '1') {
            const k = pyStr(e.name);
            if (ctx.defVars && ctx.defVars.has(e.name)) return `V[${k}]`;
            return `(V[${k}] if ${k} in V else _vr(V, ${k}))`;
          }
          return `_vr(V, ${pyStr(e.name)}${nargout !== '1' ? ', ' + nargout : ''})`;
        }
        case 'end': {
          const top = ctx.endStack[ctx.endStack.length - 1];
          if (!top) throw new MSyntaxError('Illegal use of reserved keyword "end".', 0, 0);
          return `_end(${top.v}, ${top.k}, ${top.n})`;
        }
        case 'colon': return 'COLON';
        case 'paren': return this.gx(e.e, ctx, '1');
        case 'bin': {
          if (e.op === '&&') return `(_ss(${this.gx(e.a, ctx)}) and _ss(${this.gx(e.b, ctx)}))`;
          if (e.op === '||') return `(_ss(${this.gx(e.a, ctx)}) or _ss(${this.gx(e.b, ctx)}))`;
          return `${BINFN[e.op]}(${this.gx(e.a, ctx)}, ${this.gx(e.b, ctx)})`;
        }
        case 'un': {
          const a = this.gx(e.a, ctx);
          if (e.op === '-') return `_neg(${a})`;
          if (e.op === '+') return `_uplus(${a})`;
          return `_not(${a})`;
        }
        case 'post': return e.op === "'" ? `_ctr(${this.gx(e.a, ctx)})` : `_tr(${this.gx(e.a, ctx)})`;
        case 'range': return e.s ? `_rng3(${this.gx(e.a, ctx)}, ${this.gx(e.s, ctx)}, ${this.gx(e.b, ctx)})` : `_rng(${this.gx(e.a, ctx)}, ${this.gx(e.b, ctx)})`;
        case 'idx': return this.gIdx(e, ctx, nargout);
        case 'fld': {
          const b = this.gFldBase(e.base, ctx);
          return e.dyn ? `_fld(${b}, ${this.gx(e.dyn, ctx)})` : `_fld(${b}, ${pyStr(e.name)})`;
        }
        case 'mat': return this.gMat(e, ctx);
        case 'cell': {
          const rows = e.rows.map(r => '[' + r.map(x => this.gElem(x, ctx)).join(', ') + ']');
          return `_cellv([${rows.join(', ')}])`;
        }
        case 'anon': return this.gAnon(e, ctx);
        case 'fh': return `_fh(${pyStr(e.name)})`;
        default: throw new MSyntaxError('Unsupported expression.', 0, 0);
      }
    }
    gFldBase(b, ctx) {
      // base of a dot reference: an unknown identifier may be a class name (static method, constant)
      if (b.t === 'id' && !this.varRef(b.name, ctx)) {
        const k = pyStr(b.name);
        if (ctx.kind === 'script' && ctx.assigned && ctx.assigned.has(b.name)) return `(V[${k}] if ${k} in V else _vrq(V, ${k}))`;
        if (ctx.kind === 'anon') return this.gx(b, ctx);
        return `_vrq(V, ${k})`;
      }
      return this.gx(b, ctx);
    }
    gFcsl(x, ctx) {
      const b = this.gFldBase(x.base, ctx);
      return `*_fcsl(${b}, ${x.dyn ? this.gx(x.dyn, ctx) : pyStr(x.name)})`;
    }
    gElem(x, ctx) {
      if (x.t === 'idx' && x.br === '{}') return '*' + this.gCsl(x, ctx);
      if (x.t === 'fld') return this.gFcsl(x, ctx);
      return this.gx(x, ctx);
    }
    gMat(e, ctx) {
      if (e.rows.length === 0) return 'np.zeros((0, 0))';
      const allNum = e.rows.every(r => r.every(x => x.t === 'num' && !x.im));
      const sameLen = e.rows.every(r => r.length === e.rows[0].length);
      if (allNum && sameLen && !(e.rows.length === 1 && e.rows[0].length === 1)) {
        return `np.array([${e.rows.map(r => '[' + r.map(x => pyNum(x.v)).join(', ') + ']').join(', ')}])`;
      }
      const rows = e.rows.map(r => '[' + r.map(x => this.gElem(x, ctx)).join(', ') + ']');
      return `_mat([${rows.join(', ')}])`;
    }
    gArgs(args, ctx, needEnd) {
      // returns code for list or lambda
      const n = args.length;
      if (!needEnd) {
        return '[' + args.map(a => this.gArg(a, ctx)).join(', ') + ']';
      }
      const v = '_e' + (++this.tmp);
      const parts = args.map((a, k) => {
        ctx.endStack.push({ v, k: k + 1, n });
        const c = this.gArg(a, ctx);
        ctx.endStack.pop();
        return c;
      });
      return `(lambda ${v}: [${parts.join(', ')}])`;
    }
    gArg(a, ctx) {
      if (a.t === 'idx' && a.br === '{}') return '*' + this.gCsl(a, ctx);
      if (a.t === 'fld') return this.gFcsl(a, ctx);
      return this.gx(a, ctx);
    }
    gCsl(e, ctx) {
      const needEnd = e.args.some(a => this.containsEnd(a));
      return `_csl(${this.gx(e.base, ctx)}, ${this.gArgs(e.args, ctx, needEnd)})`;
    }
    gIdx(e, ctx, nargout) {
      const needEnd = e.args.some(a => this.containsEnd(a));
      let args = this.gArgs(e.args, ctx, needEnd);
      if (e.br !== '{}' && e.base.t === 'id' && e.base.name === 'table' && !this.varRef('table', ctx) && !needEnd && args.startsWith('[') && args.endsWith(']')) {
        const nm = e.args.map(a => (a && a.t === 'id') ? a.name : '');
        args = args.slice(0, -1) + (e.args.length ? ', ' : '') + `_InNames(${JSON.stringify(nm)})]`;
      }
      if (e.br === '{}') return `_bix(${this.gx(e.base, ctx)}, ${args})`;
      if (e.base.t === 'fld' && !e.base.dyn) {
        return `_mcall(${this.gFldBase(e.base.base, ctx)}, ${pyStr(e.base.name)}, ${args}, ${nargout})`;
      }
      if (e.base.t === 'id' && e.base.name.includes('__AT__')) {
        const [lhs, sup] = e.base.name.split('__AT__');
        return `_atcall(V, ${pyStr(lhs)}, ${pyStr(sup)}, ${args}, ${nargout})`;
      }
      if (e.base.t === 'id') {
        const name = e.base.name;
        const r = this.varRef(name, ctx);
        if (r) return `_idx(${r}, ${args}${nargout !== '1' ? ', ' + nargout : ''})`;
        if ((name === 'int64' || name === 'uint64') && e.args.length === 1 && e.args[0].t === 'num' && !e.args[0].im &&
            /^-?\d+$/.test(e.args[0].text || '') && Math.abs(e.args[0].v) >= 9007199254740992 &&
            !(ctx.kind === 'func' && ctx.locals.has(name))) {
          // int64(9223372036854775806): literal nguyen lon giu du chu so (nhu MATLAB/Octave), khong qua double
          return `_int64lit(V, ${pyStr(name)}, ${pyStr(e.args[0].text)})`;
        }
        if (needEnd && !ctx.endStack.length) {
          // outermost call such as assert(isequal(v(end), 3)): its own args may not use `end` directly
          let plain = null;
          try { plain = '[' + e.args.map(a => this.gArg(a, ctx)).join(', ') + ']'; } catch (err) { plain = null; }
          if (plain) {
            const k = pyStr(name);
            if (ctx.kind === 'func' && !ctx.locals.has(name)) return `_call(${k}, ${plain}, ${nargout})`;
            return `(_idx(V[${k}], ${args}${nargout !== '1' ? ', ' + nargout : ''}) if ${k} in V else _call(${k}, ${plain}, ${nargout}))`;
          }
        }
        if (needEnd && ctx.endStack.length) {
          // `end` may belong to the enclosing index if `name` turns out to be a function, e.g. x(max(1,end-2):end)
          const outer = '[' + e.args.map(a => this.gArg(a, ctx)).join(', ') + ']';
          const k = pyStr(name);
          if (ctx.kind === 'func' && !ctx.locals.has(name)) return `_call(${k}, ${outer}, ${nargout})`;
          return `(_idx(V[${k}], ${args}${nargout !== '1' ? ', ' + nargout : ''}) if ${k} in V else _call(${k}, ${outer}, ${nargout}))`;
        }
        if (ctx.kind === 'func' && !needEnd) return `_call(${pyStr(name)}, ${args}, ${nargout})`;
        if (ctx.kind === 'script' && ctx.assigned && ctx.assigned.has(name) && !needEnd) {
          const k = pyStr(name);
          return `(_idx(V[${k}], ${args}${nargout !== '1' ? ', ' + nargout : ''}) if ${k} in V else _call(${k}, ${args}, ${nargout}))`;
        }
        return `_ci(V, ${pyStr(name)}, ${args}, ${nargout})`;
      }
      return `_idx(${this.gx(e.base, ctx)}, ${args}${nargout !== '1' ? ', ' + nargout : ''})`;
    }
    gAnon(e, ctx) {
      const free = [...this.freeIds(e.body, new Set())].filter(n => !e.params.includes(n));
      const actx = { kind: 'anon', params: new Set(e.params), endStack: [], globals: null, persist: null };
      const body = this.gx(e.body, actx, 'nargout');
      // captured values: in a function context, locals are read through V as well
      const capSrc = (ctx.globals && free.some(n => ctx.globals.has(n))) ? `{**_cap(V, ${JSON.stringify(free)}), **{k: _G[k] for k in ${JSON.stringify(free.filter(n => ctx.globals.has(n)))} if k in _G}}` : `_cap(V, ${JSON.stringify(free)})`;
      const src = pyStr(e.src);
      return `_anon(lambda _C: (lambda *_a, nargout=1: (lambda V: ${body})(_bind(_C, ${JSON.stringify(e.params)}, _a, ${src}))), ${capSrc}, ${src}, ${e.params.length})`;
    }

    // ---------- lvalues
    gPath(path, ctx) {
      const parts = path.map(p => {
        if (p.k === '.') return p.dyn ? `('.', ${this.gx(p.dyn, ctx)})` : `('.', ${pyStr(p.name)})`;
        const needEnd = p.args.some(a => this.containsEnd(a));
        return `(${pyStr(p.k)}, ${this.gArgs(p.args, ctx, needEnd)})`;
      });
      return '[' + parts.join(', ') + ']';
    }
    gAssign(ind, lv, rhsCode, ctx, show) {
      const name = lv.root;
      const H = this.holder(name, ctx);
      const ref = `${H}[${pyStr(name)}]`;
      if (ctx.kind === 'func') ctx.locals.add(name);
      if (lv.path.length === 0) {
        this.emit(ind, `${ref} = ${rhsCode}`);
      } else if (lv.path.length === 1 && lv.path[0].k === '()') {
        const p = lv.path[0];
        const needEnd = p.args.some(a => this.containsEnd(a));
        this.emit(ind, `${ref} = _asgn(${H}, ${pyStr(name)}, ${this.gArgs(p.args, ctx, needEnd)}, ${rhsCode})`);
      } else {
        this.emit(ind, `${ref} = _setp(${H}, ${pyStr(name)}, ${this.gPath(lv.path, ctx)}, ${rhsCode})`);
      }
      if (show) this.emit(ind, `_show(${pyStr(name)}, ${ref})`);
    }

    // ---------- statements
    gBlock(stmts, ind, ctx) {
      if (!stmts.length) { this.emit(ind, 'pass'); return; }
      for (const s of stmts) this.gStmt(s, ind, ctx);
    }
    gStmt(s, ind, ctx) {
      const L = (s.line || 0) + (ctx.lineOffset || 0);
      if (s.line) {
        if (this.debug && s.t !== 'func') this.emit(ind, `_dbg(V, ${L}, ${pyStr(this.dbgFile)})`);
        else this.emit(ind, `_LN[1] = ${L}`);
      }
      switch (s.t) {
        case 'expr': {
          const e = s.e;
          if (e.t === 'id') {
            const r = this.varRef(e.name, ctx);
            if (r && ctx.kind === 'func' && !(ctx.globals && ctx.globals.has(e.name)) && !(ctx.persist && ctx.persist.has(e.name))) {
              this.emit(ind, `_exs(V, ${pyStr(e.name)}, ${s.show ? 'True' : 'False'})`);
            } else if (r) {
              if (s.show) this.emit(ind, `_show(${pyStr(e.name)}, ${r})`);
            } else {
              this.emit(ind, `_exs(V, ${pyStr(e.name)}, ${s.show ? 'True' : 'False'})`);
            }
            return;
          }
          if (e.t === 'fld') {
            this.emit(ind, `_ans_multi(V, [${this.gFcsl(e, ctx)}], ${s.show ? 'True' : 'False'})`);
            return;
          }
          this.emit(ind, `_ans(V, ${this.gx(e, ctx, '0')}, ${s.show ? 'True' : 'False'})`);
          return;
        }
        case 'cmd': {
          if (s.name === 'syms') { this.emit(ind, `_syms(V, [${s.args.map(pyStr).join(', ')}])`); return; }
          this.emit(ind, `_ans(V, _call(${pyStr(s.name)}, [${s.args.map(pyStr).join(', ')}], 0), ${s.show ? 'True' : 'False'})`);
          return;
        }
        case 'asg': {
          let rhs = this.gx(s.rhs, ctx);
          this.gAssign(ind, s.lhs, rhs, ctx, s.show);
          return;
        }
        case 'masg': {
          const n = s.lhs.length;
          const tv = this.t('t');
          const cs = n === 1 && s.lhs[0] && s.lhs[0].path && s.lhs[0].path.length === 1 && (s.lhs[0].path[0].k === '.' || s.lhs[0].path[0].k === '{}') ? s.lhs[0] : null;
          if (cs && !(s.lhs[0].path[0].k === '.' && s.lhs[0].path[0].dyn)) {
            // comma-separated list on the left: [s.f] = deal(...), [c{:}] = deal(...), [s.f] = c{:}
            const nm = cs.root;
            if (ctx.kind === 'func') ctx.locals.add(nm);
            const H = this.holder(nm, ctx);
            const cnt = this.t('n');
            const p0 = s.lhs[0].path[0];
            const kind = p0.k === '.' ? `'.'` : `'{}'`;
            const arg = p0.k === '.' ? pyStr(p0.name) : this.gArgs(p0.args, ctx, p0.args.some(a => this.containsEnd(a)));
            this.emit(ind, `${cnt} = _cscount(${H}.get(${pyStr(nm)}), ${kind}, ${arg})`);
            if (s.rhs.t === 'idx' && s.rhs.br === '{}') this.emit(ind, `${tv} = _multi(${this.gCsl(s.rhs, ctx)}, ${cnt})`);
            else this.emit(ind, `${tv} = _multi(${this.gx(s.rhs, ctx, cnt)}, ${cnt})`);
            this.emit(ind, `${H}[${pyStr(nm)}] = _csassign(${H}.get(${pyStr(nm)}), ${kind}, ${arg}, ${tv})`);
            if (s.show) this.emit(ind, `_show(${pyStr(nm)}, ${H}[${pyStr(nm)}])`);
            return;
          }
          if (s.rhs.t === 'idx' && s.rhs.br === '{}') {
            this.emit(ind, `${tv} = _multi(${this.gCsl(s.rhs, ctx)}, ${n})`);
          } else if (s.rhs.t === 'idx' || s.rhs.t === 'id' || s.rhs.t === 'fld') {
            this.emit(ind, `${tv} = _multi(${this.gx(s.rhs, ctx, String(n))}, ${n})`);
          } else {
            this.emit(ind, `${tv} = _multi(${this.gx(s.rhs, ctx)}, ${n})`);
          }
          s.lhs.forEach((lv, k) => { if (lv) this.gAssign(ind, lv, `${tv}[${k}]`, ctx, s.show); });
          return;
        }
        case 'if': {
          s.clauses.forEach((c, k) => {
            this.emit(ind, `${k === 0 ? 'if' : 'elif'} _t(${this.gx(c.cond, ctx)}):`);
            this.gBlock(c.body, ind + 1, ctx);
          });
          if (s.els) { this.emit(ind, 'else:'); this.gBlock(s.els, ind + 1, ctx); }
          return;
        }
        case 'for': {
          if (ctx.kind === 'func') ctx.locals.add(s.v);
          const H = this.holder(s.v, ctx);
          let it;
          if (s.e.t === 'range') it = s.e.s ? `_frange3(${this.gx(s.e.a, ctx)}, ${this.gx(s.e.s, ctx)}, ${this.gx(s.e.b, ctx)})` : `_frange(${this.gx(s.e.a, ctx)}, ${this.gx(s.e.b, ctx)})`;
          else it = `_for(${this.gx(s.e, ctx)})`;
          this.emit(ind, `for ${H}[${pyStr(s.v)}] in ${it}:`);
          this.emit(ind + 1, '_tick()');
          // inside its own loop the loop variable is always defined (unless the body may clear it)
          const canDef = ctx.kind === 'script' && H === 'V' && !/"(clear|clearvars|eval|evalin|assignin|load|run)"/.test(JSON.stringify(s.body));
          const had = ctx.defVars && ctx.defVars.has(s.v);
          if (canDef) { ctx.defVars = ctx.defVars || new Set(); ctx.defVars.add(s.v); }
          this.gBlock(s.body, ind + 1, ctx);
          if (canDef && !had) ctx.defVars.delete(s.v);
          return;
        }
        case 'while': {
          this.emit(ind, `while _t(${this.gx(s.cond, ctx)}):`);
          this.emit(ind + 1, '_tick()');
          this.gBlock(s.body, ind + 1, ctx);
          return;
        }
        case 'switch': {
          const sv = this.t('sw');
          this.emit(ind, `${sv} = ${this.gx(s.e, ctx)}`);
          if (!s.cases.length) { this.gBlock(s.other || [], ind, ctx); return; }
          s.cases.forEach((c, k) => {
            this.emit(ind, `${k === 0 ? 'if' : 'elif'} _sw(${sv}, ${this.gx(c.v, ctx)}):`);
            this.gBlock(c.body, ind + 1, ctx);
          });
          if (s.other) { this.emit(ind, 'else:'); this.gBlock(s.other, ind + 1, ctx); }
          return;
        }
        case 'try': {
          const ev = this.t('ex');
          this.emit(ind, 'try:');
          if (this.debug) {
            this.emit(ind + 1, '_TRY[0] += 1');
            this.emit(ind + 1, 'try:');
            this.gBlock(s.body, ind + 2, ctx);
            this.emit(ind + 2, 'pass');
            this.emit(ind + 1, 'finally:');
            this.emit(ind + 2, '_TRY[0] -= 1');
          } else this.gBlock(s.body, ind + 1, ctx);
          this.emit(ind, 'except _SRet:');
          this.emit(ind + 1, 'raise');
          this.emit(ind, `except Exception as ${ev}:`);
          if (s.id) {
            if (ctx.kind === 'func') ctx.locals.add(s.id);
            this.emit(ind + 1, `V[${pyStr(s.id)}] = _mexc(${ev})`);
          }
          this.emit(ind + 1, `_LASTERR[0] = _errmsg(${ev})[0]`);
          this.gBlock(s.cbody, ind + 1, ctx);
          return;
        }
        case 'break': this.emit(ind, 'break'); return;
        case 'continue': this.emit(ind, 'continue'); return;
        case 'return':
          if (ctx.kind === 'func') this.emit(ind, `return _outs(V, ${JSON.stringify(ctx.outs)}, nargout, ${pyStr(ctx.name)})`);
          else this.emit(ind, 'raise _SRet()');
          return;
        case 'global':
          for (const nm of s.names) {
            const k = pyStr(nm);
            this.emit(ind, `_G.setdefault(${k}, V[${k}] if ${k} in V else np.zeros((0, 0)))`);
            if (ctx.kind === 'script') this.emit(ind, `V.pop(${k}, None)`);
          }
          return;
        case 'persistent':
          for (const nm of s.names) this.emit(ind, `${ctx.pname}.setdefault(${pyStr(nm)}, np.zeros((0, 0)))`);
          return;
        default:
          throw new MSyntaxError('Unsupported statement.', s.line || 0, 1);
      }
    }

    gFunction(f, lineOffset, fopts) {
      fopts = fopts || {};
      const name = f.name;
      const pyname = fopts.pyname || ('_f_' + name);
      const locals = new Set([...f.params, ...f.outs, 'nargin', 'nargout', 'varargin', 'varargout']);
      this.assignedNames(f.body, locals);
      const globals = this.collectDecl(f.body, 'global', new Set());
      const persist = this.collectDecl(f.body, 'persistent', new Set());
      for (const g of globals) locals.delete(g);
      for (const p of persist) locals.delete(p);
      const pname = '_P_' + name;
      if (fopts.nested) for (const x of fopts.nested.sharedLocals) locals.add(x);
      const ctx = { kind: 'func', locals, globals, persist, pname, name, outs: f.outs, endStack: [], lineOffset: lineOffset || 0 };
      if (persist.size) this.emit(0, `${pname} = _NS.setdefault(${pyStr(pname)}, {})`);
      this.emit(0, `def ${pyname}(*_a, nargout=1${fopts.ctor ? ', _self=None' : ''}):`);
      if (fopts.nested) this.emit(1, `V = _NestV(${fopts.nested.pv}, ${JSON.stringify(fopts.nested.own)})`);
      else this.emit(1, 'V = {}');
      const hasNested = f.nested && f.nested.length;
      if (hasNested) {
        this.nestDepth = (this.nestDepth || 0) + 1;
        const pv = '_pv' + this.nestDepth;
        this.emit(1, `${pv} = V`);
        // names the parent uses (shared with nested functions)
        const js = JSON.stringify(f.body);
        const used = new Set([...f.params, ...f.outs]);
        for (const m of js.matchAll(/"(?:name|root)":"(\w+)"/g)) used.add(m[1]);
        const pAssigned = new Set([...f.params, ...f.outs]);
        this.assignedNames(f.body, pAssigned);
        if (fopts.nested) for (const x of fopts.nested.sharedLocals) pAssigned.add(x);
        const entries = [];
        for (const nf of f.nested) {
          const own = new Set([...nf.params, ...nf.outs, 'nargin', 'nargout', 'varargin', 'varargout']);
          const nAssigned = new Set();
          this.assignedNames(nf.body, nAssigned);
          for (const x of nAssigned) if (!used.has(x)) own.add(x);
          const shared = [...pAssigned].filter(x => !own.has(x));
          const saveOut = this.out; this.out = [];
          this.gFunction(nf, lineOffset, { pyname: '_n_' + nf.name, noReg: true, label: (fopts.label || name) + '/' + nf.name, nested: { pv, own: [...own], sharedLocals: shared } });
          const lines = this.out; this.out = saveOut;
          for (const ln of lines) this.out.push('    ' + ln);
          entries.push(`${pyStr(nf.name)}: _n_${nf.name}`);
        }
        this.emit(1, `_NSTK.append({${entries.join(', ')}})`);
        this.nestDepth--;
      }
      this.emit(1, '_sv = _LN[:]');
      this.emit(1, `_LN[0] = ${pyStr(fopts.label || name)}`);
      this.emit(1, 'try:');
      const nv = (f.args || []).filter(a => a.field);
      const nvName = nv.length ? nv[0].name : null;
      const fixedParams = nvName ? f.params.filter(p => p !== nvName) : f.params;
      if (nvName) {
        this.emit(2, `_bindargs(V, _a[:${fixedParams.length}], ${JSON.stringify(fixedParams)}, ${pyStr(name)})`);
      } else {
        this.emit(2, `_bindargs(V, _a, ${JSON.stringify(f.params)}, ${pyStr(name)})`);
      }
      if (f.args && f.args.length) this.gArgBlock(f, fixedParams, nvName, ctx);
      if (fopts.ctor && f.outs.length) this.emit(2, `V[${pyStr(f.outs[0])}] = _self`);
      this.emit(2, 'V["nargout"] = float(nargout)');
      this.gBlock(f.body, 2, ctx);
      this.emit(2, `return _outs(V, ${JSON.stringify(f.outs)}, nargout, ${pyStr(name)})`);
      this.emit(1, 'except Exception as _ex:');
      if (this.debug) this.emit(2, '_dbg_err(V, _ex)');
      this.emit(2, '_addtrace(_ex, _LN)');
      this.emit(2, 'raise');
      this.emit(1, 'finally:');
      this.emit(2, '_LN[:] = _sv');
      if (hasNested) this.emit(2, '_NSTK.pop()');
      if (!fopts.noReg) {
        // so doi so vao/ra cho nargin(fn)/nargout(fn); am neu co varargin/varargout
        const nio = (xs, v) => (xs.length && xs[xs.length - 1] === v ? -xs.length : xs.length);
        this.emit(0, `${pyname}._nio = (${nio(f.params, 'varargin')}, ${nio(f.outs, 'varargout')})`);
        this.emit(0, `_reg(${pyStr(name)}, ${pyname}, ${pyStr(this.folder || '')})`);
      }
    }
    gArgBlock(f, fixedParams, nvName, ctx) {
      const lam = e => '(lambda V: ' + this.gx(e, ctx) + ')';
      const valList = sp => '[' + sp.vals.map(v => (v.t === 'id' ? pyStr(v.name) : lam(v))).join(', ') + ']';
      const dims = sp => sp.dims ? JSON.stringify(sp.dims) : 'None';
      for (const sp of f.args) {
        if (sp.field) continue;
        const pos = fixedParams.indexOf(sp.name);
        if (pos < 0) continue;
        this.emit(2, `_argcheck(V, ${pyStr(sp.name)}, ${pos + 1}, ${dims(sp)}, ${pyStr(sp.cls || '')}, ${valList(sp)}, ${sp.def ? lam(sp.def) : 'None'})`);
      }
      if (nvName) {
        const items = f.args.filter(a => a.name === nvName && a.field).map(sp => `(${pyStr(sp.field)}, ${dims(sp)}, ${pyStr(sp.cls || '')}, ${valList(sp)}, ${sp.def ? lam(sp.def) : 'None'})`);
        this.emit(2, `_argnv(V, ${pyStr(nvName)}, _a[${fixedParams.length}:], [${items.join(', ')}])`);
      }
    }
    containsAt(stmts) {
      return JSON.stringify(stmts).includes('__AT__');
    }
    gClass(ast, lineOffset) {
      const cn = ast.name;
      const fns = [];
      for (const f of ast.methods) {
        const isCtor = f.name === cn;
        const py = '_m_' + cn + '__' + f.name.replace(/\W/g, '_');
        this.gFunction(f, lineOffset, { pyname: py, noReg: true, ctor: isCtor, label: cn + '.' + f.name });
        fns.push(`(${pyStr(f.name)}, ${py}, ${JSON.stringify(f.attrs || [])}, ${isCtor && this.containsAt(f.body) ? 'True' : 'False'})`);
      }
      const pctx = { kind: 'script', locals: new Set(), globals: new Set(), endStack: [], assigned: new Set() };
      const props = ast.props.map(p => `(${pyStr(p.name)}, ${p.def ? '(lambda V: ' + this.gx(p.def, pctx) + ')' : 'None'}, ${JSON.stringify(p.attrs)})`);
      const enums = (ast.enums || []).map(e => `(${pyStr(e.name)}, (lambda V: [${e.args.map(x => this.gx(x, pctx)).join(', ')}]))`);
      this.emit(0, `_classdef(${pyStr(cn)}, ${JSON.stringify(ast.supers)}, [${props.join(', ')}], [${fns.join(', ')}], ${JSON.stringify(ast.attrs)}, ${pyStr(this.folder || '')}${enums.length ? ', enums=[' + enums.join(', ') + ']' : ''})`);
    }
  }

  function parse(src) {
    return new Parser(src).parseFile();
  }

  /**
   * Translate one MATLAB file.
   * opts: { name: 'myscript', mode: 'script'|'command'|'library', lineOffset: 0 }
   * Returns { kind, code, functions: [names], mainName }
   */
  function translate(src, opts) {
    opts = opts || {};
    const name = opts.name || 'script';
    const ast = parse(src);
    const g = new Gen(name);
    g.debug = !!opts.debug; g.dbgFile = opts.dbgFile || ((name || 'command') + '.m');
    g.folder = opts.folder || '';
    const lineOffset = opts.lineOffset || 0;
    if (ast.kind === 'class') {
      if (opts.name && ast.name !== opts.name && opts.mode !== 'command') throw new MSyntaxError(`The class name '${ast.name}' must match the file name '${opts.name}'.`, 1, 1);
      g.gClass(ast, lineOffset);
      if (!opts.asScriptFunction) { g.emit(0, 'def __main__(V):'); g.emit(1, 'pass'); }
      return { kind: 'class', code: g.out.join('\n') + '\n', functions: [ast.name] };
    }
    for (const f of ast.funcs) g.gFunction(f, lineOffset);
    if (ast.kind === 'function') {
      // function file: register main under the file name as well
      if (ast.funcs.length && opts.name && ast.funcs[0].name !== opts.name) {
        g.emit(0, `_reg(${pyStr(opts.name)}, _f_${ast.funcs[0].name}, ${pyStr(opts.folder || '')})`);
      }
      return { kind: 'function', code: g.out.join('\n') + '\n', functions: ast.funcs.map(f => f.name) };
    }
    const ctx = { kind: 'script', locals: new Set(), globals: g.collectDecl(ast.body, 'global', new Set()), persist: null, endStack: [], lineOffset,
      assigned: g.assignedNames(ast.body, new Set(opts.knownVars || [])) };
    const fn = opts.asScriptFunction ? '_s_' + name.replace(/\W/g, '_') : '__main__';
    g.emit(0, `def ${fn}(V):`);
    g.emit(1, `_LN[0] = ${pyStr(opts.mode === 'command' ? '' : name)}`);
    if (g.debug) {
      g.emit(1, 'try:');
      g.gBlock(ast.body, 2, ctx);
      g.emit(2, 'pass');
      g.emit(1, 'except Exception as _ex:');
      g.emit(2, '_dbg_err(V, _ex)');
      g.emit(2, 'raise');
    } else g.gBlock(ast.body, 1, ctx);
    if (opts.asScriptFunction) g.emit(0, `_regs(${pyStr(name)}, ${fn}, ${pyStr(opts.folder || '')})`);
    return { kind: 'script', code: g.out.join('\n') + '\n', functions: ast.funcs.map(f => f.name) };
  }

  /** translate a single anonymous-function source string (for str2func) into a Python expression */
  function translateAnon(src) {
    const p = new Parser(src);
    const e = p.parseExpr();
    const g = new Gen('anon');
    return g.gx(e, { kind: 'script', locals: new Set(), globals: new Set(), endStack: [] });
  }

  /** Split a script into %% sections: returns [{start, end, title}] (1-based inclusive line numbers) */
  function sections(src) {
    const lines = src.split('\n');
    const out = [];
    let start = 1, title = '';
    for (let i = 0; i < lines.length; i++) {
      const m = /^\s*%%(\s|$)(.*)/.exec(lines[i]);
      if (m && i > 0) {
        out.push({ start, end: i, title });
        start = i + 1; title = (m[2] || '').trim();
      } else if (m && i === 0) title = (m[2] || '').trim();
    }
    out.push({ start, end: lines.length, title });
    return out;
  }

  const api = { lex, parse, translate, translateAnon, sections, MSyntaxError, CMDWORDS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.MTranspiler = api;
})(typeof self !== 'undefined' ? self : this);
