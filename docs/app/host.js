/* What the app needs from the outside when it runs on its own: installing, notifications, downloads and updates. */
(() => {
  let ask = null, asked = [], onNew = null;
  const alone = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e; asked.splice(0).forEach(f => f()); });

  let reg = null;
  if ('serviceWorker' in navigator) {
    let switching = false;
    const ready = w => onNew?.(() => { switching = true; w.postMessage('use-now'); });
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (switching) location.reload(); });
    navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(r => {
      reg = r;
      const look = () => { if (r.waiting && navigator.serviceWorker.controller) ready(r.waiting); };
      look();
      r.addEventListener('updatefound', () => { const w = r.installing; w?.addEventListener('statechange', () => { if (w.state === 'installed') look(); }); });
      const check = () => r.update().catch(() => {});
      document.addEventListener('visibilitychange', () => { if (!document.hidden) check(); });
      setInterval(check, 36e5);
    }).catch(e => console.error(e));
  }

  const state = () => ({ notifications: { granted: 'granted', denied: 'denied' }[self.Notification?.permission] || 'prompt' });
  const desktop = async () => {
    if (alone && 'Notification' in self) {
      navigator.storage?.persist?.().catch(() => {});
      return {
        notification: { show: async ({ body }) => (reg || await navigator.serviceWorker.ready).showNotification('FoldiTrack', { body, icon: 'icons/icon-192.png', badge: 'icons/badge-96.png', tag: 'folditrack' }) },
        permissions: { state: async () => state(), request: async () => { await Notification.requestPermission(); return state(); }, manage: async () => { throw new Error('Turn on notifications for FoldiTrack in your device’s settings, then open it again.'); } }
      };
    }
    const native = !!navigator.install && !/Android/.test(navigator.userAgent);
    if (!ask && !alone && !native) await new Promise(f => { asked.push(f); setTimeout(f, 2500); });
    return { install: {
      state: async () => alone ? '' : ask || native ? 'available' : '',
      request: async () => { if (!ask) { if (!native) return 'unavailable'; try { await navigator.install(); return 'installed'; } catch (x) { return x.name === 'AbortError' ? '' : 'unavailable'; } } const e = ask; await e.prompt(); const { outcome } = await e.userChoice; ask = null; return outcome === 'accepted' ? 'installed' : ''; },
      open: async () => 'unavailable'
    } };
  };
  const downloads = { save: async ({ filename, data }) => {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type: 'application/json' })); a.download = filename;
    document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1e4);
  } };
  window.foldiHost = { use: async n => n === 'desktop' ? desktop() : n === 'downloads' ? downloads : null, onUpdate: f => { onNew = f; } };
})();
