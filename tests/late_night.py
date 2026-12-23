from h import *
import datetime
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1000,'height':800},timezone_id='America/Los_Angeles');q=c.new_page();q.on('pageerror',lambda e:print('ERR',e));q.clock.install(time=datetime.datetime(2026,12,24,9,30,tzinfo=datetime.timezone.utc))
    q.add_init_script('window.EMPTY=1;window.DESK=1;'+INIT);q.goto(U,wait_until='domcontentloaded');q.clock.run_for(500);q.click('#b-ex');q.clock.run_for(500)
    q.click('#tree >> text=Learn new words');q.click('#b-run');q.clock.fast_forward(60000*7+30000);q.wait_for_timeout(700);print('time',q.inner_text('#time'));q.click('#b-fin');q.click('#f-ok');q.clock.run_for(400)
    print(q.inner_text('.tags'));q.click('#n-ses');print(q.inner_text('#sesb').replace('\n',' | '));q.click('#n-cal');print('cell',q.evaluate("document.querySelector('.grid .y').id"))
    q.click('#n-home');print(q.inner_text('.hero p'));q.click('#n-set');q.click('#h-nt');q.clock.run_for(100);q.select_option('#h-rm','05:15');q.keyboard.press('Tab');q.clock.run_for(200);q.click('#n-home');q.clock.fast_forward(4*3600*1000);q.wait_for_timeout(1500);q.clock.run_for(100);print('after 5am',q.inner_text('.hero h1'),q.inner_text('.hero p'),q.evaluate('N'))
    b.close()
