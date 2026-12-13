/* MATLAB Web moved to /econlab/: this replaces the old service worker and removes itself.
   Its caches are shared with /econlab/ (same origin), whose own worker cleans up old versions. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  await self.registration.unregister();
  for (const c of await self.clients.matchAll({ type: 'window' })) c.navigate(c.url);
})()));
