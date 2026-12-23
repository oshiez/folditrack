"""Turns the app (app.html) into the website people install from (docs/). Run: python3 build.py"""
import hashlib, html, json, pathlib, re, sys, urllib.parse
here = pathlib.Path(__file__).parent; root = here / 'docs'; site = root / 'app'; src = here / 'app.html'
cfg = json.loads((here / 'site.json').read_text(encoding='utf-8'))
acc = bool(cfg['accountsUrl'] and cfg['accountsKey']); fb = bool(cfg['feedbackKey'])
if (acc or fb) and not (cfg['operator'] and cfg['contact']): sys.exit('Fill in operator and contact in site.json first. People have to know who holds their information.')
if acc and not re.fullmatch(r'https?://[\w.:-]+/?', cfg['accountsUrl']): sys.exit('accountsUrl should look like https://something.supabase.co')
if re.search(r'service_role|sb_secret', cfg['accountsKey']) or '.eyJ' in cfg['accountsKey'] and 'service_role' in __import__('base64').urlsafe_b64decode(cfg['accountsKey'].split('.')[1] + '==').decode(): sys.exit('That is the secret key. Use the public one (publishable or anon).')
conn = "'self'" + (' ' + cfg['accountsUrl'].rstrip('/') if acc else '') + (' https://api.web3forms.com' if fb else '')
s = src.read_text(encoding='utf-8')
def sub(pat, new):
    global s
    s, n = re.subn(pat, lambda m: new, s, count=1, flags=re.S)
    if n != 1: sys.exit('Could not find: ' + pat)
sub(r'<meta name="claude:search"[^>]*>\n?', '')
sub(r'<script type="application/json" id="claude-artifacts-manifest">.*?</script>\n?', '')
sub(r'<link rel="stylesheet" href="https://fonts\.googleapis[^>]*>', f'''<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; worker-src 'self' blob:; connect-src {conn}; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="description" content="Practice a little every day. Folders for your skills, goals with a timer, and a look back at how it went.">
<meta name="theme-color" content="#140d0a"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="FoldiTrack"><meta name="apple-mobile-web-app-status-bar-style" content="black">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icons/icon-192.png"><link rel="apple-touch-icon" href="icons/apple-180.png">
<script src="config.js"></script><script src="host.js"></script><script src="account.js"></script>
<style>@font-face{{font-family:Archivo;font-weight:100 900;font-stretch:62% 125%;font-display:swap;src:url(fonts/archivo-ext.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AB,U+20AD-20C0,U+2C60-2C7F,U+A720-A7FF}}@font-face{{font-family:Archivo;font-weight:100 900;font-stretch:62% 125%;font-display:swap;src:url(fonts/archivo.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}</style>''')
(site / 'index.html').write_text(s, encoding='utf-8')
for f in ('host.js', 'account.js'): (site / f).write_bytes((here / f).read_bytes())
pub = {k: cfg[k] for k in ('contact',)} | ({'accountsUrl': cfg['accountsUrl'], 'accountsKey': cfg['accountsKey']} if acc else {}) | ({'feedbackKey': cfg['feedbackKey']} if fb else {})
(site / 'config.js').write_text('window.foldiSite=' + json.dumps(pub).replace('<', '\\u003c') + ';\n', encoding='utf-8')
# the terms and the privacy policy say what this version really does
import shutil; shutil.rmtree(root / 'shots', ignore_errors=True); shutil.copytree(here / 'web' / 'shots', root / 'shots'); shutil.copytree(here / 'web' / 'fonts', root / 'fonts', dirs_exist_ok=True)
for f, to in ((here / 'legal/terms.html', site), (here / 'legal/privacy.html', site), (here / 'web/index.html', root)):
    t = f.read_text(encoding='utf-8')
    for k, on in (('accounts', acc), ('feedback', fb), ('online', acc or fb), ('contact', bool(cfg['contact'])), ('place', bool(cfg['place'])), ('operator', bool(cfg['operator']))):
        t = re.sub(r'\[if ' + k + r'\](.*?)\[end ' + k + r'\]', lambda m: m[1] if on else '', t, flags=re.S)
        t = re.sub(r'\[unless ' + k + r'\](.*?)\[end ' + k + r'\]', lambda m: '' if on else m[1], t, flags=re.S)
    for k in ('operator', 'contact', 'place'): t = t.replace('{' + k + '}', html.escape(cfg[k]))
    if re.search(r'\[(if|unless|end) ', t): sys.exit(f'Unfinished block in {f}')
    (to / f.name).write_text(t, encoding='utf-8')
files = sorted(p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file() and p.name not in ('sw.js', 'index.html', 'LICENSE.txt', '.nojekyll') and 'shots/' not in p.as_posix())
h = hashlib.sha256((here / 'sw.js').read_bytes())
for f in ['index.html'] + files: h.update((site / f).read_bytes())
v = h.hexdigest()[:10]
(site / 'sw.js').write_text((here / 'sw.js').read_text(encoding='utf-8').replace('__VERSION__', v).replace('__FILES__', json.dumps(['./'] + files)), encoding='utf-8')
(root / '.nojekyll').write_text('')
print('Built version', v, '| accounts', 'on' if acc else 'off', '| feedback', 'on' if fb else 'off')
