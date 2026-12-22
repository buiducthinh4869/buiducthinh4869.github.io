/* Local engine: a Worker look-alike that talks to local/econstat_local.py on this computer. */
(function () {
  const URL0 = 'http://127.0.0.1:8771', NEED = '1.0';
  const get = (k) => { try { return localStorage.getItem('econstat.' + k) || ''; } catch (e) { return ''; } };
  const set = (k, v) => { try { localStorage.setItem('econstat.' + k, v); } catch (e) { /* storage blocked */ } };
  const base = () => get('localurl') || URL0;
  const call = (path, body, ms) => {
    const c = new AbortController(); const t = ms ? setTimeout(() => c.abort(), ms) : 0;
    return fetch(base() + path, { method: body === undefined ? 'GET' : 'POST', body, headers: { 'X-EconStat-Token': get('localtoken') }, cache: 'no-store', signal: c.signal }).finally(() => clearTimeout(t));
  };
  async function ping() { try { return await (await call('/ping', undefined, 1500)).json(); } catch (e) { return null; } }

  class LocalEngine {
    constructor() { this.onmessage = null; this.alive = true; }
    post(m) { if (this.alive && this.onmessage) this.onmessage({ data: m }); }
    fail(e) { this.post({ type: 'out', style: 'err', text: '\n[' + I18N.t('locErr') + '] ' + (e && e.message ? e.message : e) + '\n' }); this.post({ type: 'done', rc: -1, ms: 0 }); }
    async json(path, body) { const r = await call(path, body); const j = await r.json(); if (!r.ok) throw new Error(j.error || r.status); return j; }
    terminate() { this.alive = false; call('/stop', '').catch(() => {}); }
    async poll() {
      let miss = 0;
      while (this.alive) {
        try {
          const ev = await this.json('/poll', '');
          miss = 0;
          if (!this.alive) return;
          for (const m of ev) {
            if (m.type === 'graph') m.png = Uint8Array.from(atob(m.b64), (c) => c.charCodeAt(0));
            this.post(m);
          }
        } catch (e) {
          if (++miss > 4) { this.fail(I18N.t('locLost')); return; }
          await new Promise((r) => setTimeout(r, 800));
        }
      }
    }
    async handle(m) {
      if (m.type === 'init') {
        this.post({ type: 'status', key: 'st_loadEngine' });
        const z = await (await fetch('py.zip?v=' + (window.APP_V || ''))).arrayBuffer();
        const j = await this.json('/init?lang=' + m.lang, z);
        const ex = await (await fetch('examples/manifest.json?v=' + (window.APP_V || ''))).json();
        this.post({ type: 'ready', examples: { vi: ex.do, en: ex.do_en || [] } });
        this.post({ type: 'state', state: j.state });
        this.poll();
      } else if (m.type === 'run') await this.json('/run', JSON.stringify({ code: m.code, echo: m.echo !== false }));
      else if (m.type === 'lang') await this.json('/lang?lang=' + m.lang, '');
      else if (m.type === 'data') this.post({ type: 'data', data: await this.json('/data', JSON.stringify({ start: m.start, count: m.count, vars: m.vars || [] })) });
      else if (m.type === 'upload') this.post({ type: 'state', state: await this.json('/upload?path=' + encodeURIComponent(m.name), m.file || m.data) });
      else if (m.type === 'readtext') {
        const r = m.path.startsWith('/examples/') ? await fetch(m.path.slice(1).split('/').map(encodeURIComponent).join('/')) : await call('/file?path=' + encodeURIComponent(m.path));
        if (!r.ok) throw new Error(m.path);
        this.post({ type: 'text', path: m.path, text: await r.text(), purpose: m.purpose });
      } else if (m.type === 'download') {
        const r = await call('/file?path=' + encodeURIComponent(m.path));
        if (!r.ok) throw new Error(m.path);
        this.post({ type: 'file', path: m.path, data: new Uint8Array(await r.arrayBuffer()) });
      } else if (m.type === 'zip') this.post({ type: 'file', path: 'econstat_results.zip', data: new Uint8Array(await (await call('/zip')).arrayBuffer()) });
      else if (m.type === 'mount') this.post({ type: 'out', style: 'txt', text: '\n' + I18N.t('locMount') + '\n' });
    }
    postMessage(m) { this.handle(m).catch((e) => this.fail(e)); }
  }

  window.EconStatLocal = {
    on: () => get('local') === '1',
    off() { set('local', ''); },
    make: () => new LocalEngine(),
    ping,
    /* returns true when the engine was switched on or off */
    async toggle(say) {
      if (get('local') === '1') { set('local', ''); return true; }
      let p = await ping();
      if (!p) { say(I18N.t('locHelp', new URL('local/econstat_local.py', location.href).href, base())); return false; }
      if (parseFloat(p.econstat) < parseFloat(NEED)) { say(I18N.t('locOld')); return false; }
      if (!p.auth) {
        const c = prompt(I18N.t('locCode'));
        if (!c) return false;
        set('localtoken', c.trim());
        p = await ping();
        if (!p || !p.auth) { set('localtoken', ''); say(I18N.t('locBad')); return false; }
      }
      set('local', '1');
      return true;
    },
  };
})();
