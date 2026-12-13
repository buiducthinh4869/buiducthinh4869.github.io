/* sw.js — a tiny synchronous message channel between the page and the engine worker.
   The worker blocks on a synchronous XHR to __mlsync__/wait (or sleep / flag); the page answers with
   fetch POST __mlsync__/send. Used for input(), keyboard, pause(t), the debugger and Stop without
   losing the workspace.
   Offline use (2.3.0): files from the CDNs (Pyodide, NumPy, SciPy, Plotly, CodeMirror...) are kept in a
   cache after the first load and served from it; the site's own files go to the network first and fall
   back to the cache, so updates arrive at once and the site still opens without a connection. */
'use strict';
const waiting = new Map();   // id -> [resolve, timer]
const mailbox = new Map();   // id -> [messages] (sent before anyone waited)
const flags = new Map();     // key -> value (read and cleared by the worker)

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('mlweb-') && k !== 'mlweb-cdn-v1' && k !== 'mlweb-app-v5').map(k => caches.delete(k)))).then(() => self.clients.claim())));

function reply(text) {
  return new Response(text, { status: 200, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });
}

function deliver(id, msg) {
  const w = waiting.get(id);
  if (w) { waiting.delete(id); clearTimeout(w[1]); w[0](reply(msg)); return; }
  if (!mailbox.has(id)) mailbox.set(id, []);
  mailbox.get(id).push(msg);
}

const CDN_CACHE = 'mlweb-cdn-v1';
const APP_CACHE = 'mlweb-app-v5';
const CDN_HOSTS = new Set(['cdn.jsdelivr.net', 'cdnjs.cloudflare.com', 'unpkg.com', 'fonts.googleapis.com', 'fonts.gstatic.com']);

async function cdnFirst(req) {
  const c = await caches.open(CDN_CACHE);
  const hit = await c.match(req.url);
  if (hit) return hit;
  // fetch with CORS so the status can be checked: only good answers are kept
  let r;
  try { r = await fetch(req.url, { mode: 'cors', credentials: 'omit' }); }
  catch (e) { return fetch(req); }
  if (r && r.ok) c.put(req.url, r.clone()).catch(() => {});
  return r;
}
function stripVersion(u) { const x = new URL(u); x.search = ''; return x.href; }
async function appNetFirst(req) {
  const c = await caches.open(APP_CACHE);
  const key = stripVersion(req.url);
  try {
    const r = await Promise.race([fetch(req), new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), 10000))]);
    if (r && r.ok) c.put(key, r.clone()).catch(() => {});
    return r;
  } catch (e) {
    const hit = await c.match(key);
    if (hit) return hit;
    return fetch(req);
  }
}

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  const k = url.pathname.indexOf('/__mlsync__/');
  if (k < 0) {
    if (event.request.method !== 'GET' || event.request.headers.has('range')) return;
    if (CDN_HOSTS.has(url.hostname)) { event.respondWith(cdnFirst(event.request)); return; }
    if (url.origin === self.location.origin && url.pathname.startsWith(new URL('./', self.location).pathname)) {
      event.respondWith(appNetFirst(event.request));
    }
    return;
  }
  const op = url.pathname.slice(k + 12);
  const id = url.searchParams.get('id') || '';
  if (op === 'ping') { event.respondWith(reply('pong')); return; }
  if (op === 'send') {
    event.respondWith(event.request.text().then((body) => {
      if (id === '*') {
        for (const key of [...waiting.keys()]) deliver(key, body);
      } else deliver(id, body);
      return reply('ok');
    }));
    return;
  }
  if (op === 'setflag') {
    event.respondWith(event.request.text().then((body) => { flags.set(id, body); return reply('ok'); }));
    return;
  }
  if (op === 'flag') {
    const v = flags.has(id) ? flags.get(id) : '';
    flags.delete(id);
    event.respondWith(reply(v));
    return;
  }
  if (op === 'clear') {
    mailbox.clear(); flags.clear();
    for (const [key, w] of waiting) { clearTimeout(w[1]); w[0](reply('\u0000CANCEL')); }
    waiting.clear();
    event.respondWith(reply('ok'));
    return;
  }
  if (op === 'wait' || op === 'sleep') {
    const ms = Math.max(0, Math.min(+url.searchParams.get('t') || 60000, 240000));
    const box = mailbox.get(id);
    if (op === 'wait' && box && box.length) {
      const msg = box.shift();
      if (!box.length) mailbox.delete(id);
      event.respondWith(reply(msg));
      return;
    }
    event.respondWith(new Promise((resolve) => {
      const prev = waiting.get(id);
      if (prev) { clearTimeout(prev[1]); prev[0](reply('\u0000CANCEL')); }
      const timer = setTimeout(() => { waiting.delete(id); resolve(reply('\u0000TIMEOUT')); }, ms);
      waiting.set(id, [resolve, timer]);
    }));
  }
});
