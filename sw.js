// Offline support: every file the site loads is kept in a cache; online the network is tried first
// (so updates arrive at once), offline the cached copy is used. The app shell and the syntax handouts
// are stored at install time, other texts and dictionaries as soon as they have been opened once.
const CACHE = 'anagnosis-v1';
const SHELL = ['./', 'index.html', 'css/style.css', 'css/margins.css', 'js/margins.js', 'js/ptc.js', 'js/icons.js', 'js/amphora.js', 'js/app.js', 'data/handouts/index.json', 'data/voice.json', 'data/senses.json'];
self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    await c.addAll(SHELL).catch(() => {});
    try {
      const idx = await (await fetch('data/handouts/index.json', { cache: 'no-store' })).json();
      await Promise.all(idx.map(h => c.add(`data/handouts/${h.id}.json`).catch(() => {})));
    } catch (err) { /* offline at install: handouts are cached when opened */ }
    self.skipWaiting();
  })());
});
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const same = url.origin === location.origin;
  if (!same && !/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    // the version query (?v=…) only busts the HTTP cache; offline any cached version will do
    const key = same ? url.origin + url.pathname : req.url;
    try {
      const res = await fetch(req);
      if (res && (res.ok || res.type === 'opaque')) c.put(key, res.clone());
      return res;
    } catch (err) {
      const hit = await c.match(key) || (req.mode === 'navigate' ? await c.match(url.origin + url.pathname.replace(/[^/]*$/, '') ) || await c.match('index.html') : null);
      if (hit) return hit;
      throw err;
    }
  })());
});
