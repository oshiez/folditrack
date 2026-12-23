import json,re,html,os,subprocess
from playwright.sync_api import sync_playwright
U='http://localhost:8130/app/'
def ok(n,c,x=''):print(('ok   ' if c else 'FAIL ')+n,'' if c else str(x)[:400])
mail=lambda:[json.loads(l) for l in open('/tmp/be/mail.txt')]
link=lambda m:html.unescape(re.search(r'href="([^"]+)"',m['html'])[1])
sql=lambda q:subprocess.run(['psql','-h','/tmp/be','-p','5499','-U','postgres','-tAc',q],capture_output=True,text=True).stdout.strip()
with sync_playwright() as p:
    b=p.chromium.launch();E=[]
    def dev(w=1100,h=850,**k):
        c=b.new_context(viewport={'width':w,'height':h},**k);g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));g.on('console',lambda m:m.type=='error' and 'Failed to load' not in m.text and E.append(m.text));g.goto(U);g.wait_for_selector('#main h1');g.wait_for_timeout(300);return g
    st=lambda g:(g.click('#n-set' if g.viewport_size['width']>560 else '#p-set'),g.wait_for_timeout(200))
    names=lambda g:sorted(g.evaluate("Object.values(JSON.parse(localStorage['ft:data/users/me']||'{}')).filter(x=>x.name).map(x=>x.name)"))
    nl=lambda g:g.evaluate("Object.keys(JSON.parse(localStorage['ft:data/users/me/lists/logs']||'{}')).length")
    A=dev();A.click('#b-ex');A.wait_for_timeout(300);A.click('#n-home');A.click('#h-next');A.wait_for_timeout(200);A.click('#b-fin');A.fill('#f-note','first one');A.click('#f-ok');A.wait_for_timeout(300)
    st(A);A.click('[data-acc=signup]');A.screenshot(path='ac1.png')
    A.fill('#ac-email','kid@example.com');A.fill('#ac-pass','short');A.click('#ac-go');ok('short password stopped',A.is_visible('#acct') and not mail())
    A.fill('#ac-pass','correct horse battery');A.click('#ac-go');ok('must accept terms',not mail());A.check('#ac-ok13');A.click('#ac-go');A.wait_for_selector('text=Check your email');ok('email sent',len(mail())==1 and 'kid@example.com' in mail()[0]['to'],mail());A.screenshot(path='ac2.png')
    A.click('#ac-go');A.wait_for_timeout(500);ok('not confirmed yet','isn’t confirmed' in A.inner_text('#ac-err'),A.inner_text('#ac-err'))
    # confirm by opening the link somewhere else (like a phone's mail app), then press the button
    M=dev(390,800);M.goto(link(mail()[0]));M.wait_for_selector('#main h1');M.wait_for_timeout(2500);ok('link logs in there','Your account is ready' in M.inner_text('body') and 'token' not in M.url,M.url)
    A.click('#ac-go');A.wait_for_timeout(3500);ok('logged in',A.locator('#ac-st').count()==1 and 'synced' in A.inner_text('#ac-st'),A.inner_text('#main')[:300]);A.screenshot(path='ac3.png')
    ok('uploaded',int(sql('select count(*) from docs'))>=9,sql('select count(*) from docs'));M.reload();M.wait_for_timeout(3000);ok('phone has it all',names(M)==names(A) and nl(M)==1,(names(M),nl(M)))
    # change on phone shows on pc, both ways
    M.click('#n-folder');M.click('#m-new');M.fill('#f-name','From phone');M.click('#f-ok');M.wait_for_timeout(2500);A.evaluate("document.dispatchEvent(new Event('visibilitychange'))");A.wait_for_timeout(1500);ok('phone to pc','From phone' in names(A))
    A.click('#tree >> text=From phone',button='right');A.click('#ctx [data-act=del]');A.wait_for_timeout(2500);M.evaluate("document.dispatchEvent(new Event('visibilitychange'))");M.wait_for_timeout(1500);ok('delete reaches phone','From phone' not in names(M),names(M))
    # offline edits
    M.context.set_offline(True);M.click('#n-folder');M.click('#m-new');M.fill('#f-name','Made offline');M.click('#f-ok');M.wait_for_timeout(2500);ok('works offline','Made offline' in names(M));st(M);ok('says offline','offline' in M.inner_text('#ac-st'),M.inner_text('#ac-st'))
    A.click('#n-new');A.fill('#f-name','Made on pc meanwhile');A.click('#f-ok');A.wait_for_timeout(2200);M.context.set_offline(False);M.wait_for_timeout(4000);A.evaluate("document.dispatchEvent(new Event('visibilitychange'))");A.wait_for_timeout(1500);ok('both kept after offline','Made offline' in names(A) and 'Made on pc meanwhile' in names(M),(names(A),names(M)))
    # timer follows
    A.click('#n-home');A.click('#h-next') if A.is_visible('#h-next') else None;A.wait_for_timeout(3000);M.evaluate("document.dispatchEvent(new Event('visibilitychange'))");M.wait_for_timeout(1500);ok('timer shows on phone',M.is_visible('#p-live'))
    # server down
    open('/tmp/be/down','w').close();A.click('#n-new');A.fill('#f-name','While down');A.click('#f-ok');A.wait_for_timeout(2500);st(A);ok('server trouble is calm','keep trying' in A.inner_text('#ac-st'),A.inner_text('#ac-st'));os.remove('/tmp/be/down');A.click('[data-acc=sync]');A.wait_for_timeout(2500);ok('recovers','synced' in A.inner_text('#ac-st') and sql("select count(*) from docs where data->>'name'='While down'")=='1')
    # someone else can't see it
    C=dev();st(C);C.click('[data-acc=signup]');C.fill('#ac-email','other@example.com');C.fill('#ac-pass','another long phrase');C.check('#ac-ok13');C.click('#ac-go');C.wait_for_selector('text=Check your email');C.goto(link(mail()[-1]));C.wait_for_timeout(3000);ok('other person starts empty',names(C)==[],names(C))
    tok=C.evaluate("JSON.parse(localStorage['ft-acc']).at");uid=A.evaluate("JSON.parse(localStorage['ft-acc']).uid")
    R=C.evaluate("""async([t,u])=>{const h={Authorization:'Bearer '+t,'Content-Type':'application/json',Prefer:'return=representation'},f=(p,o)=>fetch('/rest/v1/'+p,{headers:h,...o}).then(async r=>[r.status,await r.text()]);return [await f('docs?select=id'),await f('docs',{method:'POST',body:JSON.stringify({user_id:u,col:'items',id:'hack',data:{}})}),await f('docs?user_id=eq.'+u,{method:'PATCH',body:'{"data":{"x":1}}'}),await f('docs?user_id=eq.'+u,{method:'DELETE'}),await fetch('/rest/v1/docs?select=id').then(async r=>[r.status,await r.text()])]}""",[tok,uid])
    ok('can’t read, add, change or delete others’',R[0][1]=='[]' and R[1][0]==403 and R[2][1]=='[]' and R[3][0]==403 and R[4][0]==401,R)
    # wrong password, reset
    N=dev();st(N);N.click('[data-acc=login]');N.fill('#ac-email','kid@example.com');N.fill('#ac-pass','wrong password');N.click('#ac-go');N.wait_for_timeout(700);ok('wrong password','don’t match' in N.inner_text('#ac-err'),N.inner_text('#ac-err'));N.screenshot(path='ac4.png')
    N.click('[data-acc=forgot]');ok('email carried over',N.input_value('#ac-email')=='kid@example.com');N.click('#ac-go');N.wait_for_selector('text=has an account');N.goto(link(mail()[-1]));N.wait_for_selector('text=Set a new password');N.wait_for_timeout(2500);N.fill('#ac-pass','brand new phrase here');N.click('#ac-go');N.wait_for_timeout(900);ok('password changed',not N.is_visible('#acct') and names(N)==names(A),N.inner_text('body')[-200:])
    N.goto(link(mail()[-1]));N.wait_for_timeout(1200);ok('used link explained','expired' in N.inner_text('body').lower(),N.inner_text('body')[-300:])
    # log out clears this device, others keep
    if N.is_visible('#acct'):N.keyboard.press('Escape')
    st(N);N.click('[data-acc=logout]');N.wait_for_timeout(2500);ok('logout clears device',names(N)==[] and N.is_visible('#b-first'));ok('account still has it',int(sql(f"select count(*) from docs where user_id='{uid}' and data is not null"))>9)
    # signing in on a device that already has things keeps both
    N.click('#b-first');N.click('#in-name-Coding');N.click('#in-ok');N.fill('#in-goal','Local goal');N.click('#in-ok');N.click('#in-ok');N.wait_for_timeout(600);N.keyboard.press('Escape');st(N);N.click('[data-acc=login]');N.fill('#ac-email','kid@example.com');N.fill('#ac-pass','brand new phrase here');N.click('#ac-go');N.wait_for_timeout(3500);ok('merged',{'Local goal','While down'}<=set(names(N)),names(N))
    # feedback
    got=[];N.route('https://api.web3forms.com/**',lambda r:(got.append(json.loads(r.request.post_data)),r.fulfill(status=200 if len(got)>1 else 500,json={'success':True})));N.click('#x-fb');N.click('#acct [data-kind=Problem]');N.fill('#ac-msg','The thing broke');N.screenshot(path='ac5.png');N.click('#ac-go');N.wait_for_timeout(300);ok('failed send keeps message',N.input_value('#ac-msg')=='The thing broke' and 'still here' in N.inner_text('#ac-err'));N.click('#ac-go');N.wait_for_timeout(300);ok('feedback sent','Thank you' in N.inner_text('#acct') and got[1]['kind']=='Problem' and got[1]['email']=='kid@example.com',got);print('    ',got[1]);N.click('#ac-go')
    # delete
    N.click('[data-acc=manage]');N.screenshot(path='ac6.png');N.click('[data-acc=delete]');N.fill('#ac-pass','nope nope nope');N.click('#ac-go');N.wait_for_timeout(700);ok('delete needs the password','don’t match' in N.inner_text('#ac-err'));N.fill('#ac-pass','brand new phrase here');N.click('#ac-go');N.wait_for_timeout(2500);ok('account gone',sql(f"select (select count(*) from docs where user_id='{uid}')+(select count(*) from auth.users where id='{uid}')")=='0' and names(N)==[],sql('select count(*) from auth.users'))
    A.evaluate("const a=JSON.parse(localStorage['ft-acc']);a.exp=0;localStorage['ft-acc']=JSON.stringify(a)");st(A);A.click('[data-acc=sync]');A.wait_for_timeout(1500);ok('other device told, keeps data',A.locator('[data-acc=login]').count()==1 and len(names(A))>5,A.inner_text('#main')[:200])
    print('errors:',E);b.close()
