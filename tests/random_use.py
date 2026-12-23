from h import *
import random,sys
def run(b,seed,W,H,pre='',steps=260,**k):
    random.seed(seed);g=page(b,W,H,pre,**k);errs=[];g.on('pageerror',lambda e:errs.append(str(e)));last=[]
    for i in range(steps):
        els=g.evaluate("""()=>{const top=document.querySelector('dialog[open]')||(document.getElementById('tour').hidden?document:document.getElementById('tour'));document.querySelectorAll('[data-mk]').forEach(e=>delete e.dataset.mk);return [...top.querySelectorAll('button:not(:disabled),summary,input,textarea,select')].map((e,i)=>{e.dataset.mk=i;const r=e.getBoundingClientRect();return r.width&&!e.closest('[inert]')&&!e.closest('dialog:not([open])')&&e.checkVisibility()?[i,e.tagName,e.type||'',e.id,(e.innerText||e.getAttribute('aria-label')||'').slice(0,30)]:null}).filter(Boolean)}""")
        if not els: errs.append('nothing to click');break
        i_,tag,ty,id,tx=random.choice(els);last=(last+[f'{tag}#{id} {tx!r}'])[-6:];sel=f'[data-mk="{i_}"]'
        try:
            if ty in('file','color') or id in('h-in','h-op'):continue
            if tag=='SELECT':g.evaluate("([s,r])=>{const e=document.querySelector(s);const o=[...e.options].filter(x=>!x.disabled);e.value=o[Math.floor(r*o.length)].value;for(const t of['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}))}",[sel,random.random()])
            elif tag in('INPUT','TEXTAREA') and ty not in('checkbox','range'):
                v=random.choice(['','0','7','-3','1e9','abc <b>x</b> "\'','1:30','https://a.b/c','ééé 日本']);g.evaluate("([s,v])=>{const e=document.querySelector(s);e.focus();e.value=v;for(const t of['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}))}",[sel,v])
            elif ty=='range':g.evaluate("([s,r])=>{const e=document.querySelector(s);e.value=+e.min+r*(e.max-e.min);for(const t of['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}))}",[sel,random.random()])
            else:g.evaluate("s=>document.querySelector(s).click()",sel)
        except Exception as e:errs.append(str(e)[:200])
        if random.random()<.12:g.evaluate("s=>document.querySelector(s)?.dispatchEvent(new PointerEvent('contextmenu',{bubbles:true,cancelable:true,button:2,clientX:200,clientY:300}))",sel)
        if random.random()<.05:g.keyboard.press(random.choice(['Escape','Enter','Tab','Control+k','Space','Delete','F2']))
        g.wait_for_timeout(random.choice([0,5,60]))
        if g.evaluate('document.documentElement.scrollWidth>innerWidth+1'):errs.append('overflow '+g.evaluate("document.querySelector('h1')?.innerText+' z='+getComputedStyle(document.documentElement).getPropertyValue('--fs')"))
        t=g.inner_text('body')
        for w in('undefined','NaN','[object','Infinity','Invalid Date'):
            if w in t:errs.append(f'text has {w}: '+t[max(0,t.index(w)-60):t.index(w)+30].replace('\n',' | '))
        if errs:break
    g.close();return errs[:2],last
with sync_playwright() as p:
    b=p.chromium.launch();bad=0
    for s in range(int(sys.argv[1]),int(sys.argv[2])):
        m=s%3;e,l=run(b,s,*((1000,800,'window.DESK=1;') if m==0 else (390,800,'') if m==1 else (640,800,'window.EMPTY=1;')))
        if e:bad+=1;print(s,m,e,l)
    print('runs with problems',bad);b.close()
