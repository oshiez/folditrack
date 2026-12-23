ROOT=str(__import__('pathlib').Path(__file__).resolve().parents[1])
import subprocess,sys,time
from playwright.sync_api import sync_playwright
sv=subprocess.Popen([sys.executable,'-m','http.server','8150','-d',ROOT+'/docs'],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL);time.sleep(1);o=ROOT+'/tests/'
def ok(n,c,x=''):print(('ok   ' if c else 'FAIL ')+n,'' if c else x)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();E=[]
    for n,w,h in(('p',1380,860),('m',390,844)):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=n=='m',is_mobile=n=='m');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('response',lambda r:r.status>399 and E.append(r.url));g.clock.install(time=__import__('datetime').datetime(2026,12,23,21,0));g.goto('http://localhost:8150/');g.clock.run_for(600);g.wait_for_timeout(500);g.screenshot(path=o+f'w_{n}0.png');g.screenshot(path=o+f'w_{n}.png',full_page=True)
        g.locator('#lamp').click(position={'x':60 if n=='p' else 30,'y':60 if n=='p' else 30});ok('lamp off',g.evaluate("document.documentElement.className")=='off');g.locator('#cat').click();ok('cat wakes','awake' in g.get_attribute('#cat','class'));g.wait_for_timeout(700);g.screenshot(path=o+f'w_{n}1.png');g.focus('#lamp');g.keyboard.press('Enter');ok('lamp by keyboard',g.evaluate("document.documentElement.className")=='')
        g.click('.fr >> nth=1');ok('folder opens',g.get_attribute('.fr >> nth=1','aria-expanded')=='true');g.wait_for_timeout(500);g.check('#s-spanish input >> nth=0');ok('goal ticks',g.is_checked('#s-spanish input >> nth=0'));g.click('.fr >> nth=0');ok('folder closes',g.get_attribute('.fr >> nth=0','aria-expanded')=='false')
        s=g.inner_text('#sum');g.locator('#days button').nth(9).scroll_into_view_if_needed();g.locator('#days button').nth(9).click();ok('day adds',s!=g.inner_text('#sum') and g.inner_text('#sum').startswith('4 days is 1 hour of'),g.inner_text('#sum'));g.focus('#days button >> nth=9');g.keyboard.press('Space');ok('keyboard removes',g.inner_text('#sum')==s,g.inner_text('#sum'));g.click('#wk');g.clock.run_for(900);ok('weekdays',g.inner_text('#sum').startswith('23 days'),g.inner_text('#sum'));print('    ',g.inner_text('#sum'))
        if n=='p':g.click('#cl');g.clock.run_for(900);a=g.locator('#days button').nth(20).bounding_box();z=g.locator('#days button').nth(24).bounding_box();g.mouse.move(a['x']+30,a['y']+30);g.mouse.down();g.mouse.move(z['x']+30,z['y']+30,steps=12);g.mouse.up();ok('drag stamps',g.inner_text('#sum')[0] in '45',g.inner_text('#sum'))
        g.click('[data-s=stats]');g.clock.run_for(300);g.wait_for_timeout(300);ok('phone switches','stats' in g.get_attribute('#shot','src'));ok('fits',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.screenshot(path=o+f'w_{n}2.png',full_page=True);c.close()
    print(E);b.close()
finally:sv.kill()
