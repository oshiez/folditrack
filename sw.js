/* Keeps a copy of the app on the device so it opens instantly and works with no internet.
   VERSION changes with every build, which is how an open app notices an update. */
const VERSION = '__VERSION__', CACHE = 'folditrack-' + VERSION, FILES = __FILES__;
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('folditrack-') && x !== CACHE).map(x => caches.delete(x)))).then(() => clients.claim())));
self.addEventListener('message', e => { if (e.data === 'use-now') skipWaiting(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => await c.match(e.request, { ignoreSearch: true }) || (e.request.mode === 'navigate' && await c.match('./')) || fetch(e.request)));
});
self.addEventListener('notificationclick', e => { e.notification.close(); e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(w => w[0] ? w[0].focus() : clients.openWindow('./'))); });
