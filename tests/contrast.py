from h import *
JS="""()=>{const L=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},P=s=>{const m=s.match(/[\\d.]+/g)?.map(Number)||[0,0,0,0];return s.startsWith('color(srgb')?[m[0]*255,m[1]*255,m[2]*255,m[3]??1]:[m[0],m[1],m[2],m[3]??1]};
const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){const n=w.currentNode,e=n.parentElement;if(!n.data.trim()||!e.checkVisibility({opacityProperty:true,visibilityProperty:true})||e.closest('svg,option,script,style,:disabled,.vh,.hero')||e.closest('.item.on'))continue;let b=e,bg=null;while(b){const c=P(getComputedStyle(b).backgroundColor);if(c[3]>.9){bg=c;break}b=b.parentElement}if(!bg)continue;const f=P(getComputedStyle(e).color),a=L(f),z=L(bg),r=(Math.max(a,z)+.05)/(Math.min(a,z)+.05);if(r<4.5)out.push([n.data.trim().slice(0,24),r.toFixed(2),e.className||e.tagName])}return out}"""
with sync_playwright() as p:
    b=p.chromium.launch();g=page(b,1100,900);seen=set()
    g.click('#n-set');ids=g.evaluate("[...document.querySelectorAll('.sw')].map(x=>x.id)")
    for th in ids[:-1]:
        g.click('#n-set');g.click('#'+th)
        for q in ['#n-home','#n-ses','#n-cal','#n-stats','#n-week','#n-set','#n-g1','#n-cs']:
            g.click(q);g.wait_for_timeout(260)
            for x in g.evaluate(JS):
                k=(th,x[2],x[1])
                if k not in seen:seen.add(k);print(th,q,x)
        g.click('#n-cs',button='right');g.wait_for_timeout(200)
        for x in g.evaluate(JS):print(th,'menu',x)
        g.keyboard.press('Escape')
    print('themes',len(ids)-1,'problems',len(seen));b.close()
