/* Optional accounts, syncing and feedback for the version that runs on its own.
   Everything works without an account. Settings come from site.json when the site is built. */
(() => {
  const C = window.foldiSite || {}, H = window.foldiHost, ON = !!(C.accountsUrl && C.accountsKey);
  const ls = { get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }, del(k) { localStorage.removeItem(k); } };
  let A = null, S = null;                                   // the app's helpers, and its saved things
  let me = ls.get('ft-acc', null);                          // {uid, email, at, rt, exp, cur}
  let state = me ? 'ok' : '', last = 0, busy = null, again = false, soon = 0, wait = 0;
  const keep = x => { me = x; x ? ls.set('ft-acc', x) : ls.del('ft-acc'); };
  const fresh = () => { me = ls.get('ft-acc', null); return me; };

  /* ---------- talking to the account server ---------- */
  const SAY = {
    invalid_credentials: 'That email and password don’t match.', email_not_confirmed: 'Confirm your email first. Look for our message in your inbox or spam folder.',
    user_already_exists: 'There’s already an account with that email. Try logging in.', email_exists: 'There’s already an account with that email. Try logging in.',
    weak_password: 'Pick a longer password that’s harder to guess.', same_password: 'That’s already your password. Pick a new one.', email_address_invalid: 'That email address doesn’t look right.', validation_failed: 'Check the email address and try again.',
    over_email_send_rate_limit: 'We’ve sent a few emails already. Wait a few minutes, then try again.', over_request_rate_limit: 'Too many tries. Wait a minute, then try again.', signup_disabled: 'New accounts are closed right now.', otp_expired: 'That link has expired. Ask for a new one.', user_banned: 'This account can’t be used.'
  };
  class Fail extends Error { constructor(code, msg, status) { super(msg); this.code = code; this.status = status; } }
  async function call(path, { method = 'POST', body, token, headers } = {}) {
    let r; const stop = new AbortController(), t = setTimeout(() => stop.abort(), 20000);
    try { r = await fetch(C.accountsUrl.replace(/\/$/, '') + path, { method, signal: stop.signal, headers: { apikey: C.accountsKey, ...(token ? { Authorization: 'Bearer ' + token } : {}), ...(body === undefined ? {} : { 'Content-Type': 'application/json' }), ...headers }, body: body === undefined ? undefined : JSON.stringify(body) }); }
    catch { throw new Fail('offline', 'Can’t reach the server. Check your internet and try again.', 0); } finally { clearTimeout(t); }
    const txt = await r.text(); let j = null; try { j = txt ? JSON.parse(txt) : null; } catch {}
    if (!r.ok) { const c = j?.message === 'too_many_items' ? 'full' : j?.error_code || j?.code || j?.error || ''; throw new Fail(c, SAY[c] || (r.status === 429 ? SAY.over_request_rate_limit : 'That didn’t work. Try again in a minute.'), r.status); }
    return j;
  }
  const session = (j, old) => ({ ...(old || {}), uid: j.user.id, email: j.user.email, at: j.access_token, rt: j.refresh_token, exp: Date.now() + (j.expires_in || 3600) * 1000 });
  async function token() {
    fresh(); if (!me) throw new Fail('signed_out', '', 401);
    if (me.exp - Date.now() > 60000) return me.at;
    const go = async () => {
      fresh(); if (!me) throw new Fail('signed_out', '', 401); if (me.exp - Date.now() > 60000) return me.at;
      try { keep(session(await call('/auth/v1/token?grant_type=refresh_token', { body: { refresh_token: me.rt } }), me)); return me.at; }
      catch (e) { if ([400, 401, 403].includes(e.status)) throw new Fail('expired', 'Log in again to keep syncing.', 401); throw e; }
    };
    return navigator.locks ? navigator.locks.request('ft-token', go) : go();
  }

  /* ---------- syncing: what changed here goes up, what changed elsewhere comes down ---------- */
  const out = () => ls.get('ft-out', {});
  const note = keys => { const o = out(), t = Date.now() + Math.random(); for (const k of keys) o[k] = t; ls.set('ft-out', o); };
  H.wrote = (kind, id) => { if (!ON || !fresh()) return; note([kind + '/' + id]); clearTimeout(soon); soon = setTimeout(sync, 1200); };
  H.store = s => { S = s; if (ON && me) setTimeout(sync, 0); };
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b) || sorted(a) === sorted(b);
  const sorted = x => JSON.stringify(x, (k, v) => v && typeof v === 'object' && !Array.isArray(v) ? Object.fromEntries(Object.entries(v).sort(([a], [b]) => a < b ? -1 : 1)) : v);
  async function push() {
    for (;;) {
      const o = out(), keys = Object.keys(o).slice(0, 300); if (!keys.length) return;
      const all = { items: S.read('items'), logs: S.read('logs') }, rows = keys.map(k => { const i = k.indexOf('/'), col = k.slice(0, i), id = k.slice(i + 1); return { user_id: me.uid, col, id, data: all[col]?.[id] ?? null }; });
      const up = async r => call('/rest/v1/docs?on_conflict=user_id,col,id', { token: await token(), body: r, headers: { Prefer: 'resolution=merge-duplicates,return=minimal' } });
      try { await up(rows); } catch (e) {
        if (e.code === 'full' || ![400, 409, 413, 422].includes(e.status)) throw e;
        for (const r of rows) try { await up([r]); } catch (x) { if (![400, 409, 413, 422].includes(x.status)) throw x; console.error('Not synced:', r.col, r.id, x.code); }   // one odd entry shouldn't hold up the rest
      }
      const n = out(); for (const k of keys) if (n[k] === o[k]) delete n[k]; ls.set('ft-out', n);
    }
  }
  async function pull(first) {
    let cur = first ? '' : me.cur || '', seen = new Set();
    for (let page = 0; page < 200; page++) {
      const from = cur && !page ? new Date(Date.parse(cur) - 15000).toISOString() : cur;
      const rows = await call('/rest/v1/docs?select=col,id,data,updated_at&order=updated_at.asc,col.asc,id.asc&limit=1000' + (from ? '&updated_at=gte.' + encodeURIComponent(from) : ''), { method: 'GET', token: await token() });
      const mine = out();
      for (const kind of ['items', 'logs']) {
        const have = S.read(kind), ch = [];
        for (const r of rows) { if (r.col !== kind) continue; seen.add(kind + '/' + r.id); if (mine[kind + '/' + r.id]) continue; if (r.data === null ? r.id in have : !same(have[r.id], r.data)) ch.push([r.id, r.data]); }
        if (ch.length) S.apply(kind, ch);
      }
      const end = rows.at(-1)?.updated_at; if (!end) break; const stuck = end === cur; cur = end; if (rows.length < 1000 || stuck) break;
    }
    fresh(); if (me) keep({ ...me, cur }); return seen;
  }
  async function run() {
    if (!ON || !S || !fresh()) return;
    const uid = me.uid, go = async () => {
      if (!fresh() || me.uid !== uid) return;
      if (me.joining) { const seen = await pull(true); note(['items', 'logs'].flatMap(k => Object.keys(S.read(k)).filter(id => !seen.has(k + '/' + id)).map(id => k + '/' + id))); fresh(); const { joining, ...m } = me; keep(m); }
      await push(); await pull();
    };
    setState('busy');
    try { await (navigator.locks ? navigator.locks.request('ft-sync', go) : go()); last = Date.now(); wait = 0; setState('ok'); }
    catch (e) { if (e.code === 'expired') setState('expired'); else if (e.code === 'signed_out') setState(''); else { if (e.code !== 'offline') console.error(e); wait = Math.min(300000, (wait || 5000) * 2); setState(e.code === 'offline' ? 'offline' : e.code === 'full' ? 'full' : 'stuck'); clearTimeout(soon); soon = setTimeout(sync, wait); } }
  }
  function sync() { clearTimeout(soon); if (busy) { again = true; return busy; } return busy = run().finally(() => { busy = null; if (again) { again = false; soon = setTimeout(sync, 300); } }); }
  function setState(x) { if (state === x) return; state = x; const e = document.getElementById('ac-st'); if (e) e.innerHTML = status(); if ((x === 'expired' || x === '') && A?.page() === '@x') A.render(); }
  addEventListener('online', () => { wait = 0; sync(); });
  document.addEventListener('visibilitychange', () => { if (me && (!document.hidden || Object.keys(out()).length)) sync(); });
  setInterval(() => { if (me && !document.hidden && state !== 'expired' && Date.now() - last > 28000 && !wait) sync(); }, 5000);
  addEventListener('storage', e => { if (e.key === 'ft-acc') { const was = me?.uid; fresh(); if (was !== me?.uid) location.reload(); } });

  /* ---------- cards inside the app ---------- */
  const ic = k => A.I(k), esc = x => A.esc(x);
  const status = () => ({ busy: 'Syncing…', ok: last ? 'Everything is synced.' : 'Synced', offline: 'You’re offline. Changes are saved here and will sync later.', stuck: 'Syncing isn’t working right now. Changes are saved here and we’ll keep trying.', full: 'Your account is full, so new things only save on this device.', expired: 'Log in again to keep syncing. Nothing here is lost.' })[state] || '';
  H.attach = a => { A = a; const to = { sessions: '@s', calendar: '@c', stats: '@t' }[new URLSearchParams(location.search).get('open')]; if (to) { history.replaceState(null, '', location.pathname); setTimeout(() => A.go(to), 0); } if (/[?&]install\b/.test(location.search)) { history.replaceState(null, '', location.pathname); if (!matchMedia('(display-mode: standalone)').matches) installer(); } if (ON) { if (landed) land(landed); } };
  H.account = () => !ON ? '' : me ? `<section class="card"><h2>${ic('user')}Account</h2><p><b class="ink">${esc(me.email)}</b><br><span id="ac-st" role="status">${status()}</span></p><div class="row">${state === 'expired' ? `<button class="go" data-acc="login">Log in again</button>` : `<button data-acc="sync">${ic('repeat')}Sync now</button>`}<button data-acc="manage">${ic('set')}Manage account</button><button class="txt" data-acc="logout">Log out</button></div></section>`
    : `<section class="card"><h2>${ic('user')}Account</h2><p>You don’t need one. With a free account, your goals stay the same on your phone and computer, and you can get them back on a new device.</p><div class="row"><button class="go" data-acc="signup">Create an account</button><button data-acc="login">Log in</button></div></section>`;
  H.welcome = () => ON && !me ? `<p class="soft">Already have an account? <button class="txt" data-acc="login">Log in</button></p>` : '';
  H.home = () => {
    const n = A.count(), b = ls.get('backupAt', 0), off = ls.get('nudgeOff', 0); if (me || n.logs < 10 || Date.now() - Math.max(b, off) < 30 * 864e5) return '';
    return `<section class="card note"><p><b>${b ? 'It’s been a while since your last backup.' : 'Keep your progress safe.'}</b> ${ON ? 'Your sessions are only on this device. Create a free account or save a backup.' : 'Your sessions are only on this device, so save a copy now and then.'}</p><div class="row">${ON ? `<button class="go" data-acc="signup">Create an account</button><button data-act="obackup">Save a backup</button>` : `<button class="go" data-act="obackup">Save a backup</button>`}<button class="txt" data-acc="nudge">Not now</button></div></section>`;
  };
  H.help = () => [
    ['Where is my data saved?', ON ? 'On this device. If you make an account, it’s also saved to your account so your other devices can get it.' : 'On this device only. Nothing is sent to us, so save a backup now and then, and before you clear your browser or switch devices.'],
    ['Does it work without internet?', 'Yes. Once you’ve opened it, everything works offline' + (ON ? ', and syncs when you’re back online.' : '.')],
    ...(ON ? [['Do I need an account?', 'No. An account only adds syncing between devices.'], ['I forgot my password', 'Press Log in, then “Forgot your password?”. We’ll email you a link to set a new one.'], ['How do I delete my account?', 'Go to Settings, press Manage account, then “Delete my account”. It removes your account and everything saved in it.']]
      : [['How do I use it on two devices?', 'They don’t sync yet. Save a backup on one, then restore it on the other.']]),
    ['How do I get new versions?', 'They arrive by themselves. If one comes while the app is open, press Update.']];
  if (C.feedbackKey) H.feedback = err => feedback(err);
  H.about = () => `<section class="card"><h2>${ic('note')}About</h2><p>FoldiTrack version ${esc(A.version)}</p><div class="row lk"><a href="terms.html">Terms</a><a href="privacy.html">Privacy policy</a>${C.contact ? `<a href="mailto:${esc(C.contact)}">Email us</a>` : ''}</div></section>`;

  /* ---------- the login, sign-up and feedback windows ---------- */
  const D = document.createElement('dialog'); D.id = 'acct'; D.setAttribute('aria-labelledby', 'ac-t'); let V = null;
  const field = (id, label, type, x = '') => `<label class="f">${label}<input id="ac-${id}" type="${type}" ${x}></label>`;
  const pass = (label, x) => `<div class="f"><label for="ac-pass">${label}</label><span class="pwd"><input id="ac-pass" type="password" minlength="8" maxlength="72" required ${x}><button type="button" data-acc="show" aria-pressed="false">Show</button></span></div>`;
  const VIEWS = {
    login: () => ({ t: me ? 'Log in again' : 'Log in', b: field('email', 'Email', 'email', `required autocomplete="email" value="${esc(me?.email || V.email || '')}" ${me ? 'readonly' : ''}`) + pass('Password', 'autocomplete="current-password"') + `<p class="mt"><button type="button" class="txt" data-acc="forgot">Forgot your password?</button></p>`, ok: 'Log in', alt: me ? '' : `New here? <button type="button" class="txt" data-acc="signup">Create an account</button>` }),
    signup: () => ({ t: 'Create an account', b: `<p class="soft">What’s on this device comes with you.</p>` + field('email', 'Email', 'email', `required autocomplete="email" value="${esc(V.email || '')}"`) + pass('Password', 'autocomplete="new-password" aria-describedby="ac-ph"') + `<p class="soft mt" id="ac-ph">At least 8 characters. A few random words work well.</p><label class="chk"><input type="checkbox" id="ac-ok13" required><span>I’m 13 or older, and I agree to the <a href="terms.html" target="_blank">terms</a> and <a href="privacy.html" target="_blank">privacy policy</a>.</span></label>`, ok: 'Create account', alt: `Have an account? <button type="button" class="txt" data-acc="login">Log in</button>` }),
    check: () => ({ t: 'Check your email', b: `<p>We sent a link to <b>${esc(V.email)}</b>. Open it to confirm your account, then come back here.</p><p class="soft mt">Nothing there? Look in spam, or check the address for typos.</p>`, ok: 'I’ve confirmed it', alt: `<button type="button" class="txt" data-acc="resend">Send it again</button>` }),
    forgot: () => ({ t: 'Reset your password', b: `<p class="soft">We’ll email you a link to set a new one.</p>` + field('email', 'Email', 'email', `required autocomplete="email" value="${esc(V.email || me?.email || '')}"`), ok: 'Send the link', alt: `<button type="button" class="txt" data-acc="login">Back to log in</button>` }),
    sent: () => ({ t: 'Check your email', b: `<p>If <b>${esc(V.email)}</b> has an account, a link to set a new password is on its way.</p>`, ok: 'Done' }),
    newpass: () => ({ t: 'Set a new password', b: pass('New password', 'autocomplete="new-password"'), ok: 'Save password' }),
    manage: () => ({ t: 'Your account', b: `<p>${esc(me.email)}</p><div class="stack"><button type="button" class="more-b" data-acc="newpass">${ic('key')}<b>Change password</b></button><button type="button" class="more-b" data-act="obackup">${ic('save')}<b>Save a backup</b></button><button type="button" class="more-b" data-acc="everywhere">${ic('x')}<b>Log out on every device</b></button><button type="button" class="more-b bad" data-acc="delete">${ic('trash')}<b>Delete my account</b></button></div>`, ok: 'Done' }),
    delete: () => ({ t: 'Delete your account?', b: `<p>This deletes your account and all your folders, goals and sessions, here and on the server. It can’t be undone.</p><p class="mt"><button type="button" data-act="obackup">${ic('save')}Save a backup first</button></p>` + pass('Your password', 'autocomplete="current-password"'), ok: 'Delete everything' }),
    leave: () => ({ t: 'Log out?', b: `<p>${V.n} ${V.n === 1 ? 'change hasn’t' : 'changes haven’t'} synced yet. If you log out now, ${V.n === 1 ? 'it’s' : 'they’re'} lost.</p>`, ok: 'Log out anyway' }),
    feedback: () => ({ t: 'Send feedback', b: `<div class="chips" role="group" aria-label="What kind">${['Idea', 'Problem', 'Question', 'Something else'].map(k => `<button type="button" data-kind="${k}" aria-pressed="${V.kind === k}">${k}</button>`).join('')}</div><label class="f">Your message<textarea id="ac-msg" rows="5" maxlength="4000" required placeholder="What happened, or what would you like?">${esc(V.msg || '')}</textarea></label>` + field('reply', 'Your email, if you want an answer', 'email', `autocomplete="email" placeholder="Optional" value="${esc(V.reply ?? me?.email ?? '')}"`) + `<label class="chk"><input type="checkbox" id="ac-inf" ${V.inf === false ? '' : 'checked'}><span>Include this to help us find problems:<small>${esc(info())}</small></span></label><p class="soft mt">Please don’t include passwords or private details.</p>`, ok: 'Send' }),
    install: () => ({ t: 'Install FoldiTrack', b: V.can ? `<p>It gets its own window and icon, and works without internet.</p>` : `<p>${DEV === 'iphone' ? 'Install it before you add your goals, because the installed app starts fresh.' : 'It gets its own window and icon, and works without internet.'}</p><ol class="how">${HOW[DEV].map(x => `<li>${x}</li>`).join('')}</ol>`, ok: V.can ? 'Install' : 'Got it' }),
    thanks: () => ({ t: 'Thank you', b: `<p>Your message was sent.${V.reply ? ' If it needs an answer, we’ll email you.' : ''}</p>`, ok: 'Done' })
  };
  const ua = navigator.userAgent, DEV = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'iphone' : /Android/.test(ua) ? 'android' : /Firefox/.test(ua) ? 'firefox' : /Macintosh/.test(ua) && !/Chrome|Edg/.test(ua) ? 'mac' : 'pc';
  const HOW = {
    iphone: ['Tap the Share button in your browser.', 'Scroll down and tap “Add to Home Screen”.', 'Tap Add, then open FoldiTrack from your home screen.'],
    android: ['Open your browser’s menu (the three dots).', 'Tap “Install app” or “Add to Home screen”.', 'Open FoldiTrack from your home screen.'],
    pc: ['Look for the install icon at the right end of the address bar, or open the browser’s menu.', 'Pick “Install FoldiTrack”. In Edge it’s under “Apps”.', 'Right-click its icon in the taskbar and pin it.'],
    mac: ['In Safari, open the File menu.', 'Pick “Add to Dock”.', 'Open FoldiTrack from your Dock.'],
    firefox: ['Open this page in Edge or Chrome.', 'Click the install icon at the right end of the address bar.', 'Right-click its icon in the taskbar and pin it.']
  };
  async function installer() { const d = await H.use('desktop'), can = await d?.install?.state() === 'available'; V = null; show('install', { can, api: d?.install }); }
  const info = () => `Version ${A.version}, ${innerWidth}×${innerHeight} screen, ${(navigator.userAgentData?.platform || navigator.userAgent.match(/\(([^);]+)/)?.[1] || 'unknown')}, ${navigator.userAgent.match(/(Edg|Firefox|Chrome|Version)\/\d+/)?.[0].replace('Edg', 'Edge').replace('Version', 'Safari') || 'browser'}${V?.err ? ', error: ' + V.err : ''}`;
  function show(v, x = {}) {
    V = { ...(V || {}), v, err2: '', ...x }; const w = VIEWS[v]();
    D.innerHTML = `<form><h2 id="ac-t">${w.t}</h2><div class="acb">${w.b}</div><p id="ac-err" role="alert">${esc(V.err2)}</p><div class="row"><button class="go" id="ac-go">${w.ok}</button>${['check', 'sent', 'thanks', 'manage', 'install'].includes(v) ? '' : '<button type="button" data-acc="close">Cancel</button>'}</div>${w.alt ? `<p class="alt soft">${w.alt}</p>` : ''}</form>`;
    if (!D.open) { if (!D.isConnected) document.body.append(D); D.showModal(); }
    (D.querySelector('input:not([readonly]):not([type=checkbox]),textarea') || D.querySelector('#ac-go')).focus();
  }
  const bad = m => { const e = D.querySelector('#ac-err'); if (e) e.textContent = m; };
  const val = k => D.querySelector('#ac-' + k)?.value ?? '';
  const back = () => location.origin + location.pathname;
  function signedIn(j, hello) { const other = me && me.uid !== j.user.id; if (other) wipe(); keep({ ...session(j), joining: true }); state = ''; V = null; if (D.open) D.close(); A.render(); A.toast(hello); if (other) return location.reload(); sync(); }
  const wipe = () => { for (const k of Object.keys(localStorage)) if (/^(ft:|ft-|timer$|live$|liven$|jot$|tally$|stepsoff$|backupAt$|nudgeOff$|look$|ses$|cal$|stats$|home$|shut$|reminded$)/.test(k)) localStorage.removeItem(k); };
  async function submit() {
    const v = V.v, email = val('email').trim(), password = val('pass');
    if (v === 'login') return signedIn(await call('/auth/v1/token?grant_type=password', { body: { email, password } }), 'You’re logged in.');
    if (v === 'signup') { const j = await call('/auth/v1/signup?redirect_to=' + encodeURIComponent(back()), { body: { email, password } }); return j.access_token ? signedIn(j, 'Your account is ready.') : show('check', { email, pw: password }); }
    if (v === 'check') { if (!V.pw) return show('login'); try { return signedIn(await call('/auth/v1/token?grant_type=password', { body: { email: V.email, password: V.pw } }), 'Your account is ready.'); } catch (e) { if (e.code === 'email_not_confirmed') throw new Fail('', 'It isn’t confirmed yet. Open the link in the email first.'); if (e.code === 'invalid_credentials') throw new Fail('', 'That didn’t work. If you already have an account, go back and log in.'); throw e; } }
    if (v === 'forgot') { await call('/auth/v1/recover?redirect_to=' + encodeURIComponent(back()), { body: { email } }); return show('sent', { email }); }
    if (v === 'newpass') { await call('/auth/v1/user', { method: 'PUT', token: await token(), body: { password } }); D.close(); return A.toast('Your password is changed.'); }
    if (v === 'delete') { const j = await call('/auth/v1/token?grant_type=password', { body: { email: me.email, password } }); await call('/rest/v1/rpc/delete_me', { token: j.access_token, body: {} }); wipe(); return location.replace(back()); }
    if (v === 'leave') return leave();
    if (v === 'feedback') return send();
    if (v === 'install' && V.can) { const x = await V.api.request(); return x === 'installed' ? (D.close(), A.toast('Installed. Open FoldiTrack from your taskbar or home screen.')) : D.close(); }
    D.close();
  }
  async function leave(scope = 'local') { try { await call('/auth/v1/logout?scope=' + scope, { token: await token() }); } catch (e) { if (scope === 'global') throw e; } wipe(); location.replace(back()); }
  async function send() {
    const msg = val('msg').trim(), reply = val('reply').trim(), inf = D.querySelector('#ac-inf').checked; if (msg.length < 3) throw new Fail('', 'Write a message first.');
    Object.assign(V, { msg, reply, inf }); let r; const stop = new AbortController(), t = setTimeout(() => stop.abort(), 20000);
    try { r = await fetch('https://api.web3forms.com/submit', { method: 'POST', signal: stop.signal, headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ access_key: C.feedbackKey, subject: `FoldiTrack: ${V.kind}`, from_name: 'FoldiTrack feedback', kind: V.kind, message: msg, ...(reply ? { email: reply } : {}), ...(inf ? { details: info() } : {}) }) }); }
    catch { throw new Fail('offline', 'Couldn’t send it. Check your internet and try again. Your message is still here.'); } finally { clearTimeout(t); }
    if (!r.ok) throw new Fail('', r.status === 429 ? 'Too many messages right now. Try again later.' : 'Couldn’t send it. Try again in a minute. Your message is still here.');
    ls.del('ft-draft'); show('thanks');
  }
  const feedback = err => { V = null; show('feedback', { kind: err ? 'Problem' : 'Idea', msg: ls.get('ft-draft', ''), err }); };
  D.addEventListener('submit', async e => {
    e.preventDefault(); const b = D.querySelector('#ac-go'); if (b.disabled) return; bad(''); b.disabled = true;
    try { await submit(); } catch (x) { if (!(x instanceof Fail)) console.error(x); bad(x instanceof Fail ? x.message || 'Log in again first.' : 'That didn’t work. Try again.'); } finally { const n = D.querySelector('#ac-go'); if (n) n.disabled = false; }
  });
  D.addEventListener('input', e => { bad(''); if (e.target.id === 'ac-msg') ls.set('ft-draft', e.target.value); });
  D.addEventListener('close', () => { V = null; D.innerHTML = ''; });
  document.addEventListener('click', async e => {
    const b = e.target.closest?.('[data-acc],#acct [data-kind],#acct [data-act]'); if (!b) return;
    if (b.dataset.act) { return A.exportAll(); }
    if (b.dataset.kind) { V.kind = b.dataset.kind; for (const x of D.querySelectorAll('[data-kind]')) x.setAttribute('aria-pressed', x === b); return; }
    const k = b.dataset.acc, email = D.open ? val('email').trim() || V?.email : '';
    if (k === 'close') return D.close();
    if (k === 'show') { const i = D.querySelector('#ac-pass'), on = i.type === 'password'; i.type = on ? 'text' : 'password'; b.textContent = on ? 'Hide' : 'Show'; b.setAttribute('aria-pressed', on); return i.focus(); }
    if (k === 'nudge') { ls.set('nudgeOff', Date.now()); return A.render(); }
    if (k === 'sync') { wait = 0; return sync(); }
    if (k === 'resend') { b.disabled = true; try { await call('/auth/v1/resend?redirect_to=' + encodeURIComponent(back()), { body: { type: 'signup', email: V.email } }); b.textContent = 'Sent'; } catch (x) { b.disabled = false; bad(x.message); } return; }
    if (k === 'logout') { b.disabled = true; await sync(); const n = Object.keys(out()).length; b.disabled = false; return n ? show('leave', { n }) : leave(); }
    if (k === 'everywhere') { b.disabled = true; await sync(); const n = Object.keys(out()).length; if (n) return show('leave', { n }); try { await leave('global'); } catch (x) { b.disabled = false; bad(x.message); } return; }
    if (VIEWS[k]) show(k, email ? { email } : {});
  });

  /* ---------- coming back from a link in an email ---------- */
  let landed = null;
  if (ON && /access_token=|error_code=|error=/.test(location.hash)) { landed = Object.fromEntries(new URLSearchParams(location.hash.slice(1))); history.replaceState(null, '', location.pathname + location.search); }
  async function land(h) {
    landed = null; if (h.error || h.error_code) { show('login'); return bad(SAY[h.error_code] || 'That link didn’t work. Try again.'); }
    try { const user = await call('/auth/v1/user', { method: 'GET', token: h.access_token }); signedIn({ user, access_token: h.access_token, refresh_token: h.refresh_token, expires_in: +h.expires_in }, h.type === 'recovery' ? 'You’re logged in. Set your new password.' : 'Your account is ready.'); if (h.type === 'recovery') show('newpass'); }
    catch (e) { show('login'); bad(e.message); }
  }
  const css = document.createElement('style'); css.textContent = `#acct{width:min(460px,calc(100vw - 24px));padding:24px}#acct h2{margin:0 0 14px;font-size:calc(26px*var(--fs,1));line-height:1.15}#acct .f{margin:14px 0 0}#acct .mt{margin-top:8px}#acct .mt .txt{padding-left:0}#ac-err{min-height:26px;margin-top:10px;color:var(--err);font-weight:600}#acct .alt{margin-top:14px;padding-top:12px;border-top:1px solid var(--line)}.pwd{position:relative;display:block}.pwd input{padding-right:76px!important}.pwd button{position:absolute;right:4px;bottom:3px;min-height:40px;padding:6px 12px;border:0;color:var(--soft)}.chk{display:flex;gap:12px;align-items:flex-start;margin-top:16px;cursor:pointer}.chk input{flex:none;width:22px;height:22px;margin:1px 0 0}.chk small{display:block;color:var(--dim);overflow-wrap:anywhere}.how{margin:14px 0 0;padding-left:22px;list-style:decimal}.how li{padding:5px 0}#acct a,.lk a{color:var(--hott)}.lk{gap:6px 22px}.lk a{padding:8px 0}#acct .stack{display:grid;gap:8px;margin-top:16px}#acct .bad,#acct .bad .i{color:var(--err)}.ink{color:var(--ink)}#acct input[readonly]{color:var(--dim)}`; document.head.append(css);
})();
