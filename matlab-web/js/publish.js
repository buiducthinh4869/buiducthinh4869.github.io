/* publish.js — MATLAB-style publish('script.m'): run a script section by section and build an HTML report. */
(function (root) {
  'use strict';
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // MATLAB comment markup -> HTML
  function inline(s) {
    const math = [];
    let h = esc(s).replace(/\$\$([^$]+)\$\$/g, (m, x) => { math.push('<span class="deq">\\[' + x + '\\]</span>'); return '\u0001' + (math.length - 1) + '\u0001'; })
      .replace(/\$([^$]+)\$/g, (m, x) => { math.push('<span class="eq">\\(' + x + '\\)</span>'); return '\u0001' + (math.length - 1) + '\u0001'; });
    h = h.replace(/&lt;(https?:\/\/[^\s&]+)\s+([^&]+?)&gt;/g, '<a href="$1">$2</a>').replace(/&lt;(https?:\/\/[^\s&]+)&gt;/g, '<a href="$1">$1</a>');
    h = h.replace(/\*([^*\s][^*]*?)\*/g, '<b>$1</b>').replace(/(^|\s)_([^_\s][^_]*?)_(?=\s|$|[.,;:!?])/g, '$1<i>$2</i>').replace(/\|([^|]+)\|/g, '<tt>$1</tt>');
    h = h.replace(/\u0001(\d+)\u0001/g, (m, k) => math[+k]);
    return h;
  }
  function markup(lines) {
    const out = [];
    let para = [], list = null, pre = [];
    const flushPara = () => { if (para.length) { out.push('<p>' + inline(para.join(' ')) + '</p>'); para = []; } };
    const flushList = () => { if (list) { out.push(`<${list.tag}>` + list.items.map(i => '<li>' + inline(i) + '</li>').join('') + `</${list.tag}>`); list = null; } };
    const flushPre = () => { if (pre.length) { out.push('<pre class="codeinput">' + esc(pre.join('\n')) + '</pre>'); pre = []; } };
    for (const raw of lines) {
      const l = raw.replace(/^\s*%/, '');
      if (/^\s*$/.test(l)) { flushPara(); flushList(); flushPre(); continue; }
      if (/^  \S|^   /.test(l) && !/^\s*[*#] /.test(l)) { flushPara(); flushList(); pre.push(l.replace(/^  /, '')); continue; }
      const b = /^\s*([*#])\s+(.*)$/.exec(l);
      if (b) {
        flushPara(); flushPre();
        const tag = b[1] === '*' ? 'ul' : 'ol';
        if (!list || list.tag !== tag) { flushList(); list = { tag, items: [] }; }
        list.items.push(b[2]); continue;
      }
      flushList(); flushPre();
      para.push(l.trim());
    }
    flushPara(); flushList(); flushPre();
    return out.join('\n');
  }

  function splitSection(lines) {
    // leading comment block (after the %% title) is the description, the rest is code
    let i = 0;
    const desc = [];
    while (i < lines.length && /^\s*%(?!%)/.test(lines[i])) { desc.push(lines[i]); i++; }
    while (i < lines.length && /^\s*$/.test(lines[i])) i++;
    const code = lines.slice(i);
    while (code.length && /^\s*$/.test(code[code.length - 1])) code.pop();
    return { desc, code };
  }

  const CSS = `body{font-family:Arial,Helvetica,sans-serif;font-size:14px;color:#000;max-width:860px;margin:24px auto;padding:0 20px;line-height:1.45}
h1{color:#d55000;font-size:24px;font-weight:normal;margin:0 0 14px} h2{color:#d55000;font-size:18px;font-weight:bold;margin:26px 0 8px}
pre.codeinput{background:#f7f7f7;border:1px solid #d6d6d6;padding:10px;font:13px Menlo,Consolas,monospace;overflow-x:auto}
pre.codeoutput{color:#4c4c4c;padding:4px 10px;font:13px Menlo,Consolas,monospace;overflow-x:auto;margin-top:0}
pre.codeoutput.err{color:#c00}
div.content ul{padding-left:20px} img{max-width:100%;margin:6px 0;border:0} tt{font-family:Menlo,Consolas,monospace}
.eq{font-family:'Times New Roman',serif} .deq{display:block;text-align:center;margin:8px 0;font-family:'Times New Roman',serif} .toc{margin:0 0 10px} .footer{color:#888;font-size:12px;margin-top:40px;border-top:1px solid #ddd;padding-top:8px}
.note{background:#fff6e0;border:1px solid #f0d58c;padding:6px 10px;font-size:12px;color:#6b5000;margin:10px 0}`;

  // LaTeX in comments ($...$ inline, $$...$$ display) is typeset by MathJax when the page is online
  const MATHJAX = '<script>window.MathJax={tex:{inlineMath:[["\\\\(","\\\\)"]],displayMath:[["\\\\[","\\\\]"]]},svg:{fontCache:"global"}};</script><script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>';

  async function figPNG(fig) {
    const host = document.createElement('div');
    host.style.cssText = 'position:fixed;left:-10000px;top:0;width:640px;height:480px;';
    document.body.appendChild(host);
    try {
      await root.MFigures.render(fig, host);
      return await root.Plotly.toImage(host, { format: 'png', width: 640, height: 480, scale: 1 });
    } catch (e) {
      return null;
    } finally {
      try { root.Plotly.purge(host); } catch (e) { /* ignore */ }
      host.remove();
    }
  }

  /** ctx: {name, text, runSection(code, lineOffset) -> Promise<{out, err, figs}>, closeAll() -> Promise, save(path, html), log(html)} */
  async function run(ctx) {
    const T = root.MTranspiler;
    const lines = ctx.text.split('\n');
    let secs = T.sections(ctx.text);
    if (!secs.length) secs = [{ start: 1, end: lines.length, title: '' }];
    if (secs[0].start > 1) {
      const pre = lines.slice(0, secs[0].start - 1);
      if (pre.some(l => l.trim())) secs = [{ start: 1, end: secs[0].start - 1, title: '' }].concat(secs);
    }
    await ctx.closeAll();
    const parts = [];
    for (const s of secs) {
      const body = lines.slice(s.start - 1, s.end);
      const hasTitle = /^\s*%%/.test(body[0] || '');
      const title = hasTitle ? body[0].replace(/^\s*%%\s*/, '').trim() : '';
      const { desc, code } = splitSection(hasTitle ? body.slice(1) : body);
      let res = { out: '', err: '', figs: [] };
      if (code.some(l => l.trim() && !/^\s*%/.test(l))) {

        res = await ctx.runSection(lines.slice(s.start - 1, s.end).join('\n'), s.start - 1);
      }
      const imgs = [];
      for (const f of res.figs) { const png = await figPNG(f); if (png) imgs.push(png); }
      parts.push({ title, desc, code, out: res.out, err: res.err, imgs });
      if (res.err) break;
    }
    // document title: the first section's title if the script starts with %%
    let docTitle = ctx.name, intro = null, rest = parts;
    if (parts.length && parts[0].title && /^\s*%%/.test(lines[0] || '')) {
      docTitle = parts[0].title;
      if (!parts[0].code.some(l => l.trim())) { intro = parts[0]; rest = parts.slice(1); }
    }
    const html = [];
    html.push('<!DOCTYPE html><html><head><meta charset="utf-8"><title>' + esc(docTitle) + '</title><style>' + CSS + '</style>' + MATHJAX + '</head><body><div class="content">');
    html.push('<h1>' + esc(docTitle) + '</h1>');
    if (intro) html.push(markup(intro.desc));
    const titled = rest.filter(p => p.title);
    if (titled.length > 1) {
      html.push('<h2>Contents</h2><div class="toc"><ul>' + rest.map((p, i) => p.title ? `<li><a href="#${i + 1}">${esc(p.title)}</a></li>` : '').join('') + '</ul></div>');
    }
    rest.forEach((p, i) => {
      if (p.title) html.push(`<h2 id="${i + 1}">${esc(p.title)}</h2>`);
      if (p.desc.length) html.push(markup(p.desc));
      if (p.code.some(l => l.trim())) html.push('<pre class="codeinput">' + esc(p.code.join('\n')) + '</pre>');
      if (p.out.trim()) html.push('<pre class="codeoutput">' + esc(p.out.replace(/^\n+|\n+$/g, '')) + '</pre>');
      if (p.err.trim()) html.push('<pre class="codeoutput err">' + esc(p.err.replace(/^\n+|\n+$/g, '')) + '</pre>');
      for (const im of p.imgs) html.push('<img src="' + im + '" alt="figure">');
    });
    const stamp = new Date().toISOString().slice(0, 10);
    html.push('<p class="footer">Published with MATLAB Web (a learning simulator; results for reference only; not affiliated with MathWorks) — ' + stamp + '</p>');
    html.push('</div></body></html>');
    const doc = html.join('\n');
    const path = 'html/' + ctx.name.replace(/\.m$/, '') + '.html';
    if (ctx.save) ctx.save(path, doc);
    return { path, html: doc };
  }

  root.MPublish = { run, markup };
})(typeof window !== 'undefined' ? window : globalThis);
