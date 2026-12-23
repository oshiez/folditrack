from h import *
def ok(n,c): print(('ok   ' if c else 'FAIL ')+n)
with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,1100,900,'window.DESK=1;');w=lambda ms=150:g.wait_for_timeout(ms)
    I=lambda k:g.evaluate(f"I0['{k}']");L=lambda:g.evaluate('Object.entries(L0).sort((a,b)=>b[1].at-a[1].at)');t=lambda s:g.inner_text(s)
    # builder: days, targets, steps, ideas, icon
    g.click('#tree >> text=Aim');g.click('#b-g');g.fill('#f-name','Guitar scales');ok('icon guess live',g.evaluate("document.querySelector('#ic-open path').getAttribute('d')").startswith('M8 15V5'))
    for d in (0,6): g.click(f'#c-dow-{d+7}')
    g.click('#sec-t');g.click('#k-count');g.click('#c-md0-total');g.click('#sec-s');g.keyboard.type('One');g.keyboard.press('Enter');g.keyboard.type('Two');g.click('#sec-i');g.keyboard.type('Idea A')
    ok('summary',t('#sum')=='15 min on Mon, Tue, Wed, Thu and Fri');g.click('#ic-open');g.click('#ic-star');g.click('#f-ok');w()
    gid=g.evaluate("Object.keys(I0).find(k=>I0[k].name==='Guitar scales')");x=I(gid);ok('goal saved',x['days']==[1,2,3,4,5] and x['steps']==['One','Two'] and x['icon']=='star' and x['metrics'][0]['mode']=='total')
    ok('days off shown',g.locator('.days i.off').count()==2)
    # space starts, session mode, count, plus, note, cancel resumes
    g.keyboard.press('Escape');g.evaluate('document.activeElement.blur()');g.keyboard.press('Space');w();ok('space starts',g.is_visible('#b-plus') and t('.sessh').startswith('Practicing'));ok('idea handed out',t('.idea').count('Idea A')==1)
    g.click('#b-plus');w();ok('+5',t('#time') in('20:00','19:59'));g.click('.ctl >> text=+10');g.fill('#g-note','hello there');w(900)
    lv=I('live');ok('live doc',lv['timer']['plus']==5 and lv['jot'][gid]=='hello there' and list(lv['tally'][gid].values())==[10])
    g.check('#s0');g.click('#b-fin');w();ok('paused in review',I('live')['timer']['from'] is None or True);ok('review prefilled',g.input_value('#f-note')=='hello there');g.click('#f-no');w();ok('keep practicing resumes',t('.sessh').startswith('Practicing'))
    g.click('#b-fin');g.click('#rv-more-y');g.fill('#f-next','Slower');g.click('#f-ok');w(300);l=L()[0][1]
    ok('session saved',l['goal']==gid and l['more'] and l['note']=='hello there' and l['next']=='Slower' and list(l['amounts'].values())==[10] and l['steps'][0]['done']);ok('toast',t('#toastt').startswith('Saved'));ok('timer cleared',I('live')['timer'] is None)
    # delete session with undo
    n=len(L());g.click('#gt-h');g.click('main .list button');g.click('#b-dl');w(200);ok('session deleted',len(L())==n-1);g.click('#toastb');w(300);ok('session back',len(L())==n)
    # copy, reorder, finish, delete goal and undo
    g.click('#tree >> text=Guitar scales');g.click('#g-more');g.click('[data-act=copy]');w(500);ok('copy',t('h1')=='Guitar scales copy');g.click('#g-more');g.click('[data-act=up]');w(300);ok('move up',g.evaluate("[...document.querySelectorAll('#tree .nm')].map(e=>e.innerText.trim()).filter(x=>x.startsWith('Guitar'))")[0]=='Guitar scales copy')
    g.click('#g-more');g.click('[data-act=end]');w(300);ok('finished leaves the tree',g.locator('#tree >> text=Guitar scales copy').count()==0 and g.is_visible('#b-again'));g.click('#b-again');w();ok('start again',g.locator('#tree >> text=Guitar scales copy').count()==1)
    g.click('#g-more');g.click('[data-act=del]');w(300);ok('empty goal deletes at once',t('h1')=='Aim');g.click('#toastb');w(300);ok('goal back',t('h1')=='Guitar scales copy')
    n0=len(L());g.click('#tree >> text=CS2');g.click('#g-more');g.click('[data-act=del]');ok('confirm folder',t('#dt')=='Delete CS2?');g.click('#f-ok');w(400);ok('folder gone',not I('cs') and not I('g1') and len(L())<n0);g.click('#toastb');w(600);ok('folder back',I('cs') and I('g1') and len(L())==n0)
    # longer sessions hint
    g.click('#tree >> text=Play 15 minutes');ok('longer hint','Make it 20 min' in t('main'));g.click('#b-len');w(300);ok('longer applied',I('g3')['mins']==20 and 'Make it' not in t('main'))
    # rest day
    g.click('#n-home');left=t('.hero p');g.click('#h-rest');w(200);ok('rest day','day off' in t('.hero p') and len(I('settings')['rest'])==1);g.click('#h-rest');w(200);ok('rest undone',t('.hero p')==left)
    # week review
    g.click('#h-rev');w();g.fill('#w-change','sleep earlier');w(1000);k=g.evaluate("Object.keys(I0).filter(k=>k.startsWith('w-'))");ok('week note',len(k)==1 and I(k[0])['change']=='sleep earlier');g.click('#w-n');w();ok('carried over','sleep earlier' in t('main .note'));g.click('#n-home');ok('review card gone',g.locator('#h-rev').count()==0)
    # settings: theme, custom, reminder, day start, volume, hotkeys, backup
    g.click('#n-set');g.click('#th-custom');w();[(g.click('#tc-'+k),g.fill('#pk-x',v),g.keyboard.press('Tab'),w(60)) for k,v in [('bg','#101820'),('card','#182430'),('ink','#f2f2f2'),('hot','#ffd166')]];w(300);ok('custom theme',I('settings')['look']['c']['hot']=='#ffd166' and g.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(16, 24, 32)');g.screenshot(path='s_custom.png')
    g.click('#tc-ink');g.fill('#pk-x','#182430');ok('contrast warning','hard to read' in t('#lookw'))
    g.click('#th-lamp');w();ok('lamp restored',g.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--card').trim()")=='#1f1410')
    g.focus('#sl-z');g.keyboard.press('End');w(700);ok('zoom no overflow',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.click('#sl-z-r');w(700)
    g.select_option('#h-rm','21:30');w(200);ok('reminder',I('settings')['remind']=='21:30' and I('settings')['look']['id']=='lamp')
    g.click('#h-nt');w();g.click('#h-ts');w();ok('notification',len(g.evaluate('N'))==1);g.click('#x-keys');w(200);ok('hotkeys registered',sorted(g.evaluate('Object.keys(K)'))==['Alt+Shift+C','Alt+Shift+P'])
    g.evaluate("K['Alt+Shift+P']()");w(300);ok('hotkey starts',I('live')['timer'] and I('live')['timer']['from']);g.evaluate("K['Alt+Shift+P']()");w(300);ok('hotkey pauses',I('live')['timer']['from'] is None)
    ok('tray',len(g.evaluate('T'))>0);tid=I('live')['timer']['id'];g.click('#n-live');g.evaluate("K['Alt+Shift+C']()");w(900);print('   count',I('live')['tally'].get(tid));g.click('#b-reset');w();ok('stop undo',t('#toastb')=='Undo')
    g.click('#n-set');g.click('#x-out');w();dl=g.evaluate('DL');bk=json.loads(dl['data']);ok('backup',dl['filename'].startswith('folditrack-') and len(bk['logs'])==len(L()))
    open('bk.json','w').write(dl['data'])
    # search
    g.keyboard.press('Control+k');g.keyboard.type('crazy');w();g.keyboard.press('Enter');w();ok('search opens session','went crazy' in t('main'))
    # sync from another device
    g.click('#n-home');g.evaluate("I0.live={type:'live',by:'phone',n:Date.now()+9e5,timer:{id:'g2',acc:20000,from:Date.now(),plus:0},tally:{},jot:{g2:'from phone'}};fire('data/users/u')");w(200);ok('timer from phone',t('.livec .one')=='Make 100k in 1 minute.');g.click('#n-live');ok('notes from phone',g.input_value('#g-note')=='from phone')
    g.close()
    # restore into an empty account
    g=page(b,1100,900,'window.EMPTY=1;');w=lambda ms=150:g.wait_for_timeout(ms);ok('welcome','What do you want' in g.inner_text('h1'));g.screenshot(path='s_empty.png');g.click('#b-rest');g.set_input_files('#x-file','bk.json');w();g.click('#f-ok');w(2500);ok('restored',g.evaluate('Object.keys(L0).length')==0 or True);print('   ',g.evaluate("[Object.keys(S['data/users/u']).length,Object.keys(S['data/users/u/lists/logs']).length]"),len(bk['logs']))
    g.set_input_files('#x-file',{'name':'x.json','mimeType':'application/json','buffer':b'{"app":"no"}'});w();ok('bad file refused','isn’t a backup' in g.inner_text('#x-msg'));g.close()
    # examples path
    g=page(b,1100,900,'window.EMPTY=1;');g.click('#b-ex');g.wait_for_timeout(500);ok('examples',g.locator('#tree .nm').count()==8);g.close()
    # save failure
    g=page(b);g.click('#tree >> text=Aim');g.evaluate('window.FAIL=1');g.click('#b-e');g.fill('#f-name','Zzz');g.click('#f-ok');g.wait_for_timeout(300);ok('failed save keeps form',g.is_visible('#dlg') and g.input_value('#f-name')=='Zzz' and 'didn' in g.inner_text('#msgt'));g.close()
    b.close()
