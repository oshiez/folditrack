from h import *
from PIL import Image
def sheet(n,L):
    A=[Image.open(x).convert('RGB') for x in L];W=sum(i.width for i in A)+10*len(A);o=Image.new('RGB',(W,max(i.height for i in A)),'#888');x=0
    for i in A:o.paste(i,(x,0));x+=i.width+10
    o.save(n)
with sync_playwright() as p:
    b=p.chromium.launch()
    for W,H,tag,kw in((1000,760,'p',{}),(390,800,'m',dict(is_mobile=True,has_touch=True))):
        g=page(b,W,H,'window.EMPTY=1;',**kw);w=lambda ms=400:g.wait_for_timeout(ms);L=[]
        def S():
            f=f'{tag}{len(L)}.png';g.screenshot(path=f);L.append(f)
        g.click('#b-first');w(100);g.click('#in-ok');print('needs a name:',g.inner_text('#in-err'));g.click('#in-name-Guitar');S();g.click('#in-ok');g.click('#in-goal-Scales');g.click('#in-ok');g.click('#in-every-wd');S();g.click('#in-ok');w(900)
        n=0;outs=[]
        while g.is_visible('#tour'):
            S();c=g.locator('#tr-card').bounding_box();ok=c['x']>=0 and c['y']>=0 and c['x']+c['width']<=W and c['y']+c['height']<=H;hh=g.locator('#tr-hole').bounding_box();ov=not(c['x']>=hh['x']+hh['width'] or c['x']+c['width']<=hh['x'] or c['y']>=hh['y']+hh['height'] or c['y']+c['height']<=hh['y']);outs.append((g.inner_text('#tr-t'),ok,'covers target' if ov else ''));n+=1
            g.click('#tr-n');w(500)
        print(tag,outs);print('ends in a session:',g.inner_text('.sessh'),[ (d.get('name'),d.get('days'),d.get('mins')) for d in g.evaluate("Object.values(I0).filter(x=>0)")] or g.evaluate("Object.values(S['data/users/u']).filter(x=>x.name).map(x=>[x.name,x.days||'',x.icon])"))
        sheet(f'tour_{tag}.png',L);g.close()
    g=page(b,1000,760);g.click('#n-set');g.locator('#x-vol').scroll_into_view_if_needed();g.focus('#x-vol');g.keyboard.press('ArrowLeft');g.wait_for_timeout(200);print('vol',g.evaluate('I0.settings.vol'),g.inner_text('#x-vol-t'));g.click('#x-tour');g.wait_for_timeout(300);g.keyboard.press('ArrowRight');g.keyboard.press('Escape');print('back in',g.inner_text('h1'));g.close()
    g=page(b,1000,760,'window.EMPTY=1;');g.click('#b-ex');g.wait_for_timeout(600);print(g.inner_text('#toast').replace('\n',' '));g.click('#toastb');g.wait_for_timeout(200);print(g.is_visible('#tour'));b.close()
