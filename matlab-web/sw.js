/* sw.js — a tiny synchronous message channel between the page and the engine worker.
   The worker blocks on a synchronous XHR to __mlsync__/wait (or sleep / flag); the page answers with
   fetch POST __mlsync__/send. Used for input(), keyboard, pause(t), the debugger and Stop without
   losing the workspace. Every other request goes to the network untouched. */
'use strict';
const waiting = new Map();   // id -> [resolve, timer]
const mailbox = new Map();   // id -> [messages] (sent before anyone waited)
const flags = new Map();     // key -> value (read and cleared by the worker)

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));

function reply(text) {
  return new Response(text, { status: 200, headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' } });
}

function deliver(id, msg) {
  const w = waiting.get(id);
  if (w) { waiting.delete(id); clearTimeout(w[1]); w[0](reply(msg)); return; }
  if (!mailbox.has(id)) mailbox.set(id, []);
  mailbox.get(id).push(msg);
}

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  const k = url.pathname.indexOf('/__mlsync__/');
  if (k < 0) return;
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
