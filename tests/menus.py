from h import *
def ok(n,c,x=''): print(('ok   ' if c else 'FAIL ')+n,x if not c else '')
with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,1100,900);w=lambda ms=250:g.wait_for_timeout(ms);t=lambda s:g.inner_text(s);I=lambda k:g.evaluate(f"I0['{k}']||null")
    g.click('#n-aimf',button='right');w();ok('menu on folder',g.is_visible('#ctx') and 'Delete' in t('#ctx') and t('#ctx p')=='Aim',t('#ctx'));g.screenshot(path='m1.png')
    ok('stays on page',g.evaluate("document.querySelector('nav .item.on').innerText.trim()")=='Home')
    g.click('#ctx [data-act=del]');w();ok('asks once',t('#dt')=='Delete Aim?');print('    ',t('#frm p').replace('\n',' '));g.screenshot(path='m2.png');g.click('#f-keep');w(400);ok('kept inside',I('aimf') is None and I('g1')['parent']=='cs');ok('still on Home',g.evaluate("document.querySelector('nav .item.on').innerText.trim()")=='Home');g.click('#toastb');w(400);ok('undo keep',I('aimf') and I('g1')['parent']=='aimf')
    g.hover('#n-cpp');w(100);g.click('#m-cpp');w(150);ok('dots open',t('#ctx p')=='C++');g.keyboard.press('Escape');w(80);ok('esc closes, focus back',not g.is_visible('#ctx') and g.evaluate('document.activeElement.id')=='m-cpp')
    g.click('#m-cpp');w(50);g.click('#m-cpp');ok('second click closes',not g.is_visible('#ctx'))
    g.focus('#n-g4');g.keyboard.press('Delete');w();ok('Delete key',t('#dt').startswith('Delete C++ training'));g.keyboard.press('Enter');w(400);ok('deleted by Enter',I('g4') is None);g.click('#toastb');w(400);ok('back',I('g4'))
    g.focus('#n-cs');g.keyboard.press('F2');w();ok('F2 edits',g.is_visible('#f-name') and g.input_value('#f-name')=='CS2');ok('delete in edit',g.is_visible('#f-del'));g.click('#f-del');w();ok('from edit to confirm',t('#dt')=='Delete CS2?');g.click('#f-no');w()
    g.focus('#n-cs');g.keyboard.press('Shift+F10');w();ok('keyboard menu',g.is_visible('#ctx'));g.keyboard.press('ArrowDown');g.keyboard.press('Enter');w();ok('new goal in here',g.is_visible('#dlg') and g.input_value('#f-parent')=='cs',g.evaluate("document.querySelector('#f-parent')?.value"));g.click('#f-no');w()
    g.mouse.click(900,880,button='right');w();ok('blank page menu','Search' in t('#ctx') and 'New folder' in t('#ctx'),t('#ctx'));g.mouse.click(600,20);w(80);ok('click away closes',not g.is_visible('#ctx'))
    g.click('#n-ses');w();g.locator('#sesb .list button').first.click(button='right');w();ok('session menu','Go to its goal' in t('#ctx'));g.screenshot(path='m3.png');n=g.evaluate('Object.keys(L0).length');g.click('#ctx [data-act=del]');w(400);ok('session deleted in place',g.evaluate('Object.keys(L0).length')==n-1 and t('h1')=='Sessions');g.click('#toastb');w(300)
    g.click('#s-q',button='right');w(80);ok('own menu not in text boxes',not g.is_visible('#ctx'))
    # filters
    ok('filters hidden',not g.is_visible('#s-f'));g.click('#s-fb');w();ok('filters open',g.is_visible('#s-f'));g.select_option('#s-f','aimf');g.select_option('#s-r','month');w(100);g.screenshot(path='m4.png');ok('chips and count',t('#s-fn')=='2' and g.locator('#s-fc button').count()==2);ok('panel stays open',g.is_visible('#s-f'))
    g.keyboard.press('Escape');w();ok('esc closes panel',not g.is_visible('#s-f') and g.evaluate('document.activeElement.id')=='s-fb');g.click('#s-fc button >> nth=0');w();ok('chip removes',g.locator('#s-fc button').count()==1);g.click('#s-x');w();ok('clear',g.locator('#s-fc button').count()==0 and not g.is_visible('#s-fn'));g.screenshot(path='m5.png')
    g.click('#n-cal');w();g.click('#c-fb');w();g.select_option('#c-d','day');g.fill('#c-q','solid');w(200);ok('calendar filters',t('#c-fn')=='2');g.screenshot(path='m6.png');g.mouse.click(700,850);w();ok('click away closes panel',not g.is_visible('#c-d'));g.click('#c-x');w()
    g.click('#n-stats');w();g.click('#st-r-month');w();ok('range',g.get_attribute('#st-r-month','aria-pressed')=='true');g.click('#st-fb');w();g.select_option('#st-f','cs');w();ok('panel survives update',g.is_visible('#st-f') and t('#st-fn')=='1');g.screenshot(path='m7.png');g.click('#st-fp .go');w();ok('done',not g.is_visible('#st-f'))
    # page change: usable at once, pill moves
    g.click('#n-home');w(300);g.evaluate("window.A=[];window.TT=performance.now()");g.click('#n-set');r=g.evaluate("[document.querySelector('#main').getAnimations().length,document.querySelector('nav .item.on [data-go]').getAnimations({subtree:true}).length,document.querySelector('#main h1').innerText]");ok('page animates',r[0]==1 and r[1]>=1,r);w(300);ok('ends clean',g.evaluate("document.querySelector('#main').getAnimations().length")==0)
    g.click('#n-home');w(300);g.evaluate("document.querySelector('#n-set').click()");
    for i in range(4):g.screenshot(path=f'an{i}.png')
    for q in ['ses','cal','stats','home','set']:g.click(f'#n-{q}')
    ok('fast clicking',t('h1')=='Settings')
    # color picker
    g.click('#th-custom');w();g.click('#tc-hot');q=g.locator('#pk-pad').bounding_box();g.mouse.move(q['x']+20,q['y']+20);g.mouse.down();g.mouse.move(q['x']+q['width']*.6,q['y']+10,steps=5);g.mouse.up();g.focus('#pk-h');[g.keyboard.press('ArrowRight') for _ in range(4)];w(300);c=I('settings')['look']['c'];ok('picker',c['hot']==g.input_value('#pk-x') and g.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--hot').trim()")==c['hot'],c)
    ok('pad where clicked',abs(g.evaluate('parseFloat(document.querySelector("#pk-pad i").style.left)')-60)<2);g.click('[data-dot="#5b9dff"]');w(200);ok('dot',I('settings')['look']['c']['hot']=='#5b9dff');g.locator('.pk2').scroll_into_view_if_needed();g.screenshot(path='m8.png');g.close()
    # phone
    g=page(b,390,800,is_mobile=True,has_touch=True);c=g.context.new_cdp_session(g);g.tap('#n-folder');w();g.screenshot(path='n1.png');q=g.locator('#mn-aimf').bounding_box();x,y=q['x']+60,q['y']+20
    c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});w(650);ok('hold opens menu',g.is_visible('#ctx'));c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});w(300);ok('menu stays after letting go',g.is_visible('#ctx') and t('h1')=='Folders');g.screenshot(path='n2.png');g.tap('#ctx [data-act=edit]');w();ok('edit from hold',g.is_visible('#f-name'));g.tap('#f-no');w()
    g.tap('#mm-cs');w();ok('dots on phone',g.is_visible('#ctx'));g.touchscreen.tap(200,30);w();g.tap('#n-ses');w();g.tap('#s-fb');w();g.screenshot(path='n3.png');g.tap('#s-fp .go');w();g.tap('#n-stats');w();g.screenshot(path='n4.png');ok('no overflow',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.close();b.close()
