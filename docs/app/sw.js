/* Keeps a copy of the app on the device so it opens instantly and works with no internet.
   VERSION changes with every build, which is how an open app notices an update. */
const VERSION = '3d9c71a0de', CACHE = 'folditrack-' + VERSION, FILES = ["./", "account.js", "config.js", "fonts/archivo-ext.woff2", "fonts/archivo.woff2", "host.js", "icons/apple-180.png", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-512.png", "manifest.webmanifest", "privacy.html", "terms.html"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('folditrack-') && x !== CACHE).map(x => caches.delete(x)))).then(() => clients.claim())));
self.addEventListener('message', e => { if (e.data === 'use-now') skipWaiting(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => await c.match(e.request, { ignoreSearch: true }) || (e.request.mode === 'navigate' && await c.match('./')) || fetch(e.request)));
});
self.addEventListener('notificationclick', e => { e.notification.close(); e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(w => w[0] ? w[0].focus() : clients.openWindow('./'))); });
