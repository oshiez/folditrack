import subprocess,sys,time,shutil,os,json
from playwright.sync_api import sync_playwright
R=str(__import__('pathlib').Path(__file__).resolve().parents[1])
shutil.rmtree('/tmp/i',ignore_errors=True);shutil.copytree(R+'/docs','/tmp/i/folditrack')
sv=subprocess.Popen([sys.executable,'-m','http.server','8141','-d','/tmp/i'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
xv=subprocess.Popen(['Xvfb',':79','-screen','0','1300x900x24'],stderr=subprocess.DEVNULL);os.environ['DISPLAY']=':79';time.sleep(1.5)
shot=lambda n:subprocess.run(['import','-window','root','/tmp/'+n])
try:
  with sync_playwright() as p:
    shutil.rmtree('/tmp/prof2',ignore_errors=True)
    c=p.chromium.launch_persistent_context('/tmp/prof2',headless=False,viewport=None,args=['--window-size=1300,900','--window-position=0,0'],ignore_default_args=['--disable-extensions','--disable-component-extensions-with-background-pages','--disable-default-apps'])
    U='http://localhost:8141/folditrack/';g=c.pages[0];B=lambda x:x.locator('[data-install]').first;O=lambda x:x.evaluate("document.getElementById('how').open")
    for n,js in(('browser refuses',"addEventListener('beforeinstallprompt',e=>e.stopImmediatePropagation(),true);Navigator.prototype.install=()=>Promise.reject(new DOMException('no','AbortError'))"),('browser hangs',"addEventListener('beforeinstallprompt',e=>e.stopImmediatePropagation(),true);Navigator.prototype.install=()=>new Promise(()=>{})"),('no install support',"addEventListener('beforeinstallprompt',e=>e.stopImmediatePropagation(),true);Object.defineProperty(Navigator.prototype,'install',{value:undefined})")):
        h=c.new_page();h.add_init_script(js);h.goto(U);h.wait_for_timeout(900);B(h).click();h.wait_for_timeout(2200);print(n,'-> help:',O(h),'| link:',h.locator('.stuck').first.is_visible());(h.locator('.stuck button').first.click() if not O(h) else None);h.wait_for_timeout(200);print('   steps shown:',O(h));shot('h.png');h.close()
    g.goto(U);g.wait_for_timeout(2500);B(g).click();g.wait_for_timeout(3000);print('real window open, no extra help on top:',not O(g));subprocess.run(['xdotool','key','Return']);g.wait_for_timeout(1500);shot('g.png');print('cancelled quietly:',not O(g),B(g).inner_text())
    B(g).click();g.wait_for_timeout(2500);subprocess.run(['xdotool','key','Tab']);subprocess.run(['xdotool','key','Return']);g.wait_for_timeout(4000);print('installed ->',B(g).inner_text());subprocess.run(['xdotool','key','Escape'])
    h=c.new_page();h.goto(U);h.wait_for_timeout(2000);print('next visit ->',B(h).inner_text());B(h).click();h.wait_for_timeout(1500);print('opens',h.url,[x.url for x in c.pages]);c.close()
finally:sv.kill();xv.terminate()
