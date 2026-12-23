ROOT=str(__import__('pathlib').Path(__file__).resolve().parents[1])
import subprocess,shutil,time,json,sys
from playwright.sync_api import sync_playwright
shutil.rmtree('/tmp/ft',ignore_errors=True);shutil.copytree(ROOT+'/docs','/tmp/ft/folditrack')
sv=subprocess.Popen([sys.executable,'-m','http.server','8123','-d','/tmp/ft'],stderr=subprocess.DEVNULL);time.sleep(1);U='http://localhost:8123/folditrack/app/'
def ok(n,c,x=''):print(('ok   ' if c else 'FAIL ')+n,x if not c else '')
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1100,'height':800},accept_downloads=True);g=c.new_page();bad=[];g.on('pageerror',lambda e:bad.append(str(e)));g.on('console',lambda m:m.type=='error' and bad.append(m.text));g.on('request',lambda r:not r.url.startswith(('http://localhost:8123','data:','blob:')) and bad.append('outside request '+r.url))
    g.goto(U);g.wait_for_selector('#b-ex');g.evaluate('navigator.serviceWorker.ready.then(()=>1)');g.wait_for_timeout(500)
    ok('own font',g.evaluate("document.fonts.check('700 20px Archivo')") and g.evaluate("[...document.fonts].some(f=>f.family==='Archivo'&&f.status==='loaded')"))
    g.click('#b-ex');g.wait_for_timeout(300);c.set_offline(True);sv_off=True;g.reload();g.wait_for_selector('#h-next');ok('opens offline with data',g.locator('#tree .nm').count()==8)
    g.goto(U+'index.html');g.wait_for_selector('#h-next');ok('offline by file name',True);c.set_offline(False)
    g.click('#n-set');g.wait_for_timeout(2700);t=g.inner_text('#main');ok('no mention of Claude','Claude' not in t,t);ok('install help','Install app' in t or 'Install as app' in t,t[:600])
    with g.expect_download() as d:g.click('#x-out')
    j=json.load(open(d.value.path()));ok('backup downloads',len(j['items'])>=8,d.value.suggested_filename)
    # update
    f='/tmp/ft/folditrack/app/index.html';s=open(f).read();open(f,'w').write(s.replace('<title>FoldiTrack','<title>FoldiTrack 2'));w='/tmp/ft/folditrack/app/sw.js';s=open(w).read();import re;open(w,'w').write(re.sub("VERSION = '[^']+'","VERSION = 'next'",s))
    g.click('#n-home');g.click('#h-next');g.wait_for_timeout(200);g.evaluate('navigator.serviceWorker.getRegistration().then(r=>r.update()).then(()=>1)');g.wait_for_selector('#toastb:visible');ok('update offered',g.inner_text('#toastb')=='Update',g.inner_text('#toast'));ok('not forced',g.title()=='FoldiTrack')
    with g.expect_navigation():g.click('#toastb')
    g.wait_for_selector('#main h1');g.wait_for_timeout(300);ok('updated',g.title()=='FoldiTrack 2');ok('data and timer kept',g.locator('#tree .nm').count()==8 and g.is_visible('#n-live'));ok('old copy cleaned',g.evaluate('caches.keys()')==['folditrack-next'])
    g.goto(U+'privacy.html');ok('privacy page',g.inner_text('h1')=='Privacy policy')
    # installed window: notifications
    c2=b.new_context(viewport={'width':1000,'height':800},permissions=['notifications']);h=c2.new_page();h.add_init_script("const m=matchMedia.bind(window);Object.defineProperty(Notification,'permission',{get:()=>window.NP||'default'});Notification.requestPermission=async()=>window.NP='granted';window.SN=[];ServiceWorkerRegistration.prototype.showNotification=async function(t,o){SN.push(o.body)};window.matchMedia=q=>q.includes('display-mode')?{matches:true,addEventListener(){}}:m(q)");h.on('pageerror',lambda e:bad.append(str(e)));h.goto(U);h.wait_for_selector('#b-ex');h.click('#b-ex');h.wait_for_timeout(400);h.click('#n-set');h.wait_for_timeout(300);t=h.inner_text('.app');ok('installed: notifications','Turn on notifications' in t and 'Claude' not in t,t);ok('no hotkeys card','Hotkeys' not in h.inner_text('#main'))
    if h.is_visible('#h-nt'):h.click('#h-nt');h.wait_for_timeout(300)
    if h.is_visible('#h-ts'):h.click('#h-ts');h.wait_for_timeout(500);n=h.evaluate('SN');ok('notification shown',len(n)==1,n)
    c3=b.new_context(viewport={'width':390,'height':800});q=c3.new_page();q.goto(U);q.wait_for_selector('#b-ex');q.evaluate("const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=async()=>{window.PR=1};e.userChoice=Promise.resolve({outcome:'accepted'});dispatchEvent(e)");q.click('#b-ex');q.wait_for_timeout(3000);q.click('#p-set');q.wait_for_timeout(300);q.click('#h-in');q.wait_for_timeout(300);ok('install button',q.evaluate('PR')==1);q.screenshot(path='inst.png')
    c4=b.new_context();z=c4.new_page();z.goto(U+'?open=calendar');z.wait_for_selector('#main h1');z.wait_for_timeout(500);ok('shortcut opens calendar',z.inner_text('h1')=='Calendar',z.inner_text('h1'));z.goto(U+'terms.html');ok('terms page',z.inner_text('h1')=='Terms');z.goto(U);z.wait_for_selector('#main h1');z.evaluate("localStorage.seenv='\"1.0\"'");z.reload();z.wait_for_timeout(2300);ok('what’s new offered','updated' in z.inner_text('#toast'));z.click('#toastb');ok('opens what’s new',z.inner_text('h1')=='Help')
    print('errors:',bad);b.close()
finally:sv.kill()
