ROOT=str(__import__('pathlib').Path(__file__).resolve().parents[1])
import subprocess,sys,time,shutil,os,json
from playwright.sync_api import sync_playwright
shutil.rmtree('/tmp/i',ignore_errors=True);shutil.copytree(ROOT+'/docs','/tmp/i/folditrack');shutil.rmtree('/tmp/prof',ignore_errors=True)
sv=subprocess.Popen([sys.executable,'-m','http.server','8140','-d','/tmp/i'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
xv=subprocess.Popen(['Xvfb',':78','-screen','0','1300x900x24'],stderr=subprocess.DEVNULL);os.environ['DISPLAY']=':78';time.sleep(1.5)
shot=lambda n:subprocess.run(['import','-window','root',n])
try:
  with sync_playwright() as p:
    c=p.chromium.launch_persistent_context('/tmp/prof',headless=False,viewport=None,args=['--window-size=1300,900','--window-position=0,0'],ignore_default_args=['--disable-extensions','--disable-component-extensions-with-background-pages','--disable-default-apps'])
    g=c.pages[0];E=[];g.on('console',lambda m:E.append(m.type+': '+m.text));g.goto('http://localhost:8140/folditrack/');g.wait_for_timeout(2500)
    print(g.evaluate('navigator.userAgent')[-60:],'| navigator.install:',g.evaluate('typeof navigator.install'))
    s=c.new_cdp_session(g);print('installability',s.send('Page.getInstallabilityErrors'));print('id',s.send('Page.getAppId'))
    b=g.locator('[data-install]').first;b.click();g.wait_for_timeout(3000);shot(ROOT+'/tests/i1.png');print('page dialog open:',g.evaluate("document.getElementById('how').open"),g.inner_text('#how')[:100])
    subprocess.run(['xdotool','key','Return']);g.wait_for_timeout(1500);print('after cancel:',b.inner_text(),g.evaluate("document.getElementById('how').open"))
    b.click();g.wait_for_timeout(2500);shot(ROOT+'/tests/i1.png');subprocess.run(['xdotool','mousemove','795','523','click','1']);g.wait_for_timeout(5000);shot(ROOT+'/tests/i2.png');print('button now:',b.inner_text(),'| windows:',[x.url for x in c.pages]);print(E);c.close()
    q=p.chromium.launch()
    for n,ua,w in(('ios','Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1',390),('android','Mozilla/5.0 (Linux; Android 16) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Mobile Safari/537.36',390),('firefox','Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:146.0) Gecko/20100101 Firefox/146.0',900)):
        g=q.new_page(user_agent=ua,viewport={'width':w,'height':760});g.add_init_script("window.addEventListener('beforeinstallprompt',e=>e.stopImmediatePropagation(),true);"+("Object.defineProperty(Navigator.prototype,'install',{value:undefined})" if n!='android' else ''));g.goto('http://localhost:8140/folditrack/');g.wait_for_timeout(400);g.locator('[data-install]').first.click();g.wait_for_timeout(400);print(n,g.inner_text('#how').replace('\n',' | '),g.evaluate('document.documentElement.scrollWidth-innerWidth'));g.screenshot(path=f'"+ROOT+"/tests/i_{n}.png')
    q.close()
finally:sv.kill();xv.terminate()
