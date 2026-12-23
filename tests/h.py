ROOT=str(__import__('pathlib').Path(__file__).resolve().parents[1])
from playwright.sync_api import sync_playwright
import sys,json
INIT=r"""
(()=>{
const now=Date.now(),H=36e5,D=864e5;
const S={'data/users/u':{
 cs:{type:'folder',name:'CS2',parent:null,order:1,about:'Get to Faceit 5'},aimf:{type:'folder',name:'Aim',parent:'cs',order:2},pk:{type:'folder',name:'Parkour Legacy',parent:null,order:3},cpp:{type:'folder',name:'C++',parent:null,order:4},
 g1:{type:'goal',name:'Clearing corners',parent:'aimf',mins:15,daily:true,steps:['Warm up','Clear every corner','Watch the demo'],order:now-9*D,metrics:[{id:'mr',kind:'rating',mode:'avg',target:4,unit:''},{id:'mc',kind:'count',mode:'period',target:20,unit:'kills'}],next:'Pre-aim head height'},
 g2:{type:'goal',name:'Make 100k in 1 minute.',parent:'pk',mins:1,every:'week',times:3,steps:[],order:now-8*D,metric:{target:100000,unit:'dollars made',mode:'best'}},
 g3:{type:'goal',name:'Play 15 minutes of CS2',parent:'cs',mins:15,every:'day',steps:[],order:now-20*D,ideas:['Tower route','Roof gap']},
 g4:{type:'goal',name:'C++ training',parent:'cpp',goal:'Pick a challenge to do and write it yourself.',mins:60,every:'month',times:4,steps:[],order:now-7*D},
 settings:{type:'settings',dayStart:5,remind:''}},
'data/users/u/lists/logs':{}};
const L=S['data/users/u/lists/logs'];let n=0;const A=(goal,ago,mins,x)=>L['l'+n++]={goal,at:now-ago,mins,note:'',next:'',...x};
A('g2',6e5,1,{amount:100000,unit:'dollars made',note:'went crazy'});A('g1',15e5,1,{amounts:{mr:5},ms:[{id:'mr',kind:'rating',unit:''}],note:'textbook'});A('g1',16e5,1,{amounts:{mr:3},note:'eh kept forgetting fundamentals'});A('g2',22e5,1,{amount:5,note:'trash'});A('g3',30e5,15,{note:'Went well. Had a few deaths where i couldve improved, but overall, i had good crosshair placement most of the time',more:true});
for(let i=1;i<24;i++){if(i%3)A('g3',i*D+H,15+i%4*5,{more:i<8,note:i%2?'solid':''});if(i%4==1)A('g1',i*D+2*H,12,{amounts:{mr:i%5+1,mc:6}});if(i%6==2)A('g4',i*D,60,{note:'loops'})}
if(window.EMPTY){S['data/users/u']={};S['data/users/u/lists/logs']={}}
const subs={};const col=p=>({p,orderBy(){return this},limit(){return this},where(){return this},get:async()=>({docs:[]}),onSnapshot(cb){(subs[p]??=[]).push(cb);setTimeout(()=>fire(p),50)},doc:id=>({set:async d=>{if(window.FAIL||window.VIEWER)throw {code:'unavailable'};S[p][id]=JSON.parse(JSON.stringify(d));fire(p)},delete:async()=>{delete S[p][id];fire(p)}})});
const fire=p=>{let a=Object.entries(S[p]).map(([id,d])=>({id,data:()=>d}));if(p.endsWith('logs'))a.sort((x,y)=>y.data().at-x.data().at);subs[p]?.forEach(f=>f({docs:a,empty:!a.length,metadata:{fromCache:false}}))};
window.S=S;window.fire=fire;window.I0=S['data/users/u'];window.L0=L;window.N=[];window.T=[];window.K={};let P={notifications:'prompt','menu-bar':'prompt',shortcuts:'prompt'};
const D2=window.DESK?{install:{state:async()=>'installed'},window:{show:async()=>{}},app:{dock:{setIcon:async u=>{window.IC=u}}},permissions:{state:async()=>P,request:async a=>P={...P,...Object.fromEntries(a.map(x=>[x,'granted']))}},notification:{show:async o=>{N.push(o.body)}},tray:{set:async o=>{T.push(o);return true}},globalShortcut:{register:async(k,f)=>{K[k]=f;return true},unregisterAll:async()=>{K={}}}}:{install:{state:async()=>'available',request:async()=>'installed'}};
window.claude={use:async n=>n==='db'?{collection:col}:n==='user'?{id:async()=>'u',canEdit:async()=>!window.VIEWER,can:async()=>null}:n==='desktop'?D2:n==='downloads'?{save:async o=>{window.DL=o}}:null};
})();
"""
# always a Tuesday afternoon, so results don't depend on when you run this
INIT="{const R=Date,o=new R(2026,11,22,14,30)-R.now();window.Date=class extends R{constructor(...a){a.length?super(...a):super(R.now()+o)}static now(){return R.now()+o}}}\n"+INIT
U='file://'+ROOT+'/app.html'
def page(b,w=1100,h=900,pre='',**k):
    c=b.new_context(viewport={'width':w,'height':h},**k);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and print('CONSOLE',m.text))
    g.add_init_script(pre+INIT);g.goto(U,wait_until='domcontentloaded');g.wait_for_selector('#main h1');g.wait_for_timeout(150);return g
