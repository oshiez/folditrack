from h import *
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':800});g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.add_init_script('window.VIEWER=1;window.EMPTY=1;'+INIT);g.goto(U,wait_until='domcontentloaded');g.wait_for_selector('#b-first');g.wait_for_timeout(300);print(g.inner_text('#msgt'));g.screenshot(path='guest.png')
    g.click('#msgx');g.click('#b-ex');g.wait_for_timeout(300);g.reload();g.wait_for_selector('#h-next');g.wait_for_timeout(300);print('kept after reload',g.inner_text('.hero p'),'| message again:',g.is_visible('#msg'));b.close()
