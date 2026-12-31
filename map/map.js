const $=id=>document.getElementById(id),all=(s,r=document)=>[...r.querySelectorAll(s)];
const LENS=['comes_from','reach','travels'],D=K.items,ids=Object.keys(D),SAVE='kit-map-filters',ALL='Outside the path';
const tint=all('.area').map(a=>a.classList[1]),li={};all('.it').forEach(b=>li[b.dataset.id]=b.parentElement);
const PATH=K.steps.map(s=>s[0]),VIEWS=['whole','path','team','subject','role'];
const blank=()=>({q:'',preset:'',traits:null,imp:[],role:'',help:false,comes_from:'',reach:'',travels:''});
/* how it is arranged. box is the box picked in the picture, pick is the team whose handoffs are marked */
const plan=()=>({view:'whole',box:'Choose',pick:'',row:0,words:''});
let S={...blank(),...plan()},sel=null,cur=null,ok=new Set(),laid='';
const keep=()=>({view:S.view,box:S.box,pick:S.pick,row:S.row,words:S.words});
const small=matchMedia('(max-width:700px)');
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}

/* which items show */
function needs(f,T){const a=(f&&f.applies_if)||{};return !(a.all||[]).some(t=>!T.has(t))&&(!(a.any||[]).length||a.any.some(t=>T.has(t)));}
function needText(f){const a=(f&&f.applies_if)||{},n=t=>K.traits[t];return [(a.all||[]).map(n).join(' and '),(a.any||[]).map(n).join(' or ')].filter(Boolean).join(', plus ');}
const text={};for(const id in D){const d=D[id];text[id]=[d.name,d.desc,d.area,...d.tools,...(d.oss||[])].join(' ').toLowerCase();}
function finds(id,q){if(!q)return true;const n=D[id].nid;if(/^\d+\.$/.test(q))return n.startsWith(q);if(/^\d+(\.\d+)?$/.test(q))return n===q||(!q.includes('.')&&n.startsWith(q+'.'));return q.split(/\s+/).every(w=>text[id].includes(w));}
function role(d){return !S.role||d.lead.includes(S.role)||(S.help&&d.ww.includes(S.role));}

/* on a phone the rows start folded; on a wider screen they start open */
function fold(shut){all('.area.row').forEach(a=>a.classList.toggle('shut',shut));}
function said(){const f=document.body.classList.contains('active');all('.area.row').forEach(a=>a.querySelector('.ah').setAttribute('aria-expanded',String(f||!a.classList.contains('shut'))));}
small.addEventListener('change',()=>{fold(small.matches);said();});

/* where an item sits: its step on the path, or 'Outside the path' for everything else. boxOf is its box in the picture */
const team=id=>D[id].team[S.row],place=id=>PATH.includes(D[id].step)?D[id].step:ALL;
const BOXES=[...Object.keys(K.loop),...K.beside.flatMap(b=>b[1])],boxOf=id=>Object.keys(K.loop).find(b=>K.loop[b].includes(D[id].step))||D[id].step;
const ups={};ids.forEach(id=>D[id].deps.forEach(b=>(ups[b]=ups[b]||[]).push(id)));

/* the board. Steps run left to right across the top and stay in view; every item sits under its step. The rows below are one
   path, or one row for each team, subject or role. What is not on the path has no step, so below the path it sits in its own part. A step with many items gets more columns, so the board grows sideways, not down */
const H=$('heads'),G=$('rows');let cols=[],wide=[];
const WIDE=200,total=()=>wide.reduce((a,b)=>a+b,0);
function rows(){const by=(list,key,name,more)=>list.map((v,i)=>({name:name?name(v):v,key:v,ids:ids.filter(id=>key(id)===v),...(more?more(v,i):{})})).filter(r=>r.ids.length);
  if(S.view==='team')return by(K.teams,team,null,()=>({tint:'t4'}));
  if(S.view==='subject')return by(K.areas,id=>D[id].area,null,(v,i)=>({no:i+1,id:'area-'+(i+1),tint:tint[i]}));
  if(S.view==='role')return by(Object.keys(K.roles),id=>D[id].lead[0],r=>K.roles[r],()=>({tint:'t3'})).sort((a,b)=>b.ids.length-a.ids.length);
  return [{path:true,ids:ids.filter(id=>place(id)!==ALL)},...K.beside.flatMap(([head,names])=>by(names,id=>D[id].step,null,()=>({band:true,tint:'t4',head})))];}
function list(items,cls){const u=el('ul',cls);u.append(...items.map(id=>li[id]));return u;}
function cells(items){const c=el('div','cells');cols.forEach((p,i)=>{const mine=items.filter(id=>place(id)===p),e=el('div','cell'+(p===ALL?' u':''));e.style.gridColumn='span '+wide[i];e.style.setProperty('--n',wide[i]);
    if(mine.length)e.append(el('h3','ch',p),list(mine));c.append(e);});return c;}
function arrange(){if(S.view==='whole')return piles();const R=rows();cols=S.view==='path'?PATH:[...PATH,ALL];
  wide=cols.map(p=>{const most=Math.max(...R.filter(r=>!r.band).map(r=>r.ids.filter(id=>place(id)===p).length));return Math.max(1,Math.ceil(most/(S.view==='path'?20:12)));});
  const inner=el('div','inner'),apart=$('always');apart.textContent='';document.body.style.setProperty('--t',total());
  R.forEach(r=>{const s=el('section','area '+(r.path?'main':'row '+r.tint));if(r.id)s.id=r.id;s.dataset.key=r.key||'';
    if(r.path)s.append(cells(r.ids),el('div','back','What you learn decides what you choose next'));
    else{const h=el('h2'),w=el('div','lab'),b=el('button','ah');b.type='button';if(r.no)b.append(el('span','an',r.no));b.append(el('span','at',r.name),el('span','ac'));w.append(b);
      if(S.view==='team'){const f=el('button','hand','Show handoffs');f.type='button';f.onclick=()=>{S.pick=S.pick===r.key?'':r.key;draw();};w.append(f);}
      h.append(w);s.append(h,r.band?list(r.ids,'band'):cells(r.ids));s.classList.toggle('shut',small.matches);}
    if(!r.band)return inner.append(s);let g=apart.lastElementChild;if(!g||g.dataset.head!==r.head){g=el('div','beside');g.dataset.head=r.head;g.append(el('h2','under',r.head));apart.append(g);}g.append(s);});
  G.replaceChildren(inner);G.scrollLeft=0;if(sel){cur=rowOf(sel);if(cur)mark();else shut(false);}}

/* the picture: one list for each box, and only the picked one shows. A search shows every list with a match */
function piles(){const apart=$('always');G.textContent='';apart.textContent='';const back=el('button','go topic','Back to the picture');back.type='button';back.onclick=()=>$('pic').scrollIntoView({behavior:glide()});apart.append(back);
  BOXES.forEach(k=>{const s=el('section','area pile'),h=el('h2');s.dataset.key=k;h.append(el('span','at',k),el('span','ac'));s.append(h,el('p','empty'));
    const parts=K.loop[k]||[k];parts.forEach(p=>{const mine=ids.filter(id=>D[id].step===p);if(!mine.length)return;const e=el('div','part');if(parts.length>1)e.append(el('h3','',p));e.append(list(mine));s.append(e);});apart.append(s);});
  if(sel){cur=rowOf(sel);mark();}}
function paint(narrowed){const q=S.q.trim();if(!BOXES.includes(S.box))S.box=BOXES[0];
  BOXES.forEach(k=>{const s=all('.pile').find(p=>p.dataset.key===k),t=all('li',s).length,n=all('li:not([hidden])',s).length,on=!q&&k===S.box,b=all('.pb').find(p=>p.dataset.box===k);
    s.hidden=!n&&!on;s.classList.toggle('off',!q&&!on);s.querySelector('.empty').textContent=n?'':t?'Nothing here matches.':'Nothing in the kit covers this yet.';
    b.setAttribute('aria-pressed',on);b.classList.toggle('hit',!!q&&n>0);b.classList.toggle('dim',narrowed&&!n);b.querySelector('i').textContent=n===t?t:n+' of '+t;});}
const glide=()=>matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth';
$('pic').addEventListener('click',e=>{const b=e.target.closest('.pb');if(!b)return;shut(false);S.box=b.dataset.box;S.q='';sync();draw();$('always').scrollTop=0;if($('always').offsetTop>$('pic').offsetTop+9)$('always').scrollIntoView({behavior:glide()});});
$('topath').onclick=()=>{shut(false);S.view='path';draw();$('view').scrollIntoView({block:'nearest'});};

/* the steps across the top, with the words another model uses for them */
const many=(n,all)=>(n===all?all+'':n+' of '+all);
function heads(){const had=H.contains(document.activeElement)&&document.activeElement.dataset.f,box=el('div','inner'),g=el('div','path');
  if(S.words){let i=0;K.words[S.words][1].forEach(([t,n])=>{const e=el('span','word'+(t?'':' gap'));e.append(el('span','',t||'No word for this'));e.style.gridColumn='span '+wide.slice(i,i+n).reduce((a,b)=>a+b,0);i+=n;g.append(e);});if(cols.length>PATH.length){const e=el('span');e.style.gridColumn='span '+wide[i];g.append(e);}}
  cols.forEach((p,i)=>{const mine=ids.filter(id=>place(id)===p),x=mine.filter(id=>ok.has(id)).length,b=el('button','b'+(p===ALL?' u':'')),w=el('span','stay'),t=el('b','',p);b.type='button';b.dataset.f=p;b.style.gridColumn='span '+wide[i];
    t.append(el('span','n',many(x,mine.length)));w.append(t,el('small','',p===ALL?'Customers, money, people and shared setup':K.steps[i][1]));b.append(w);b.onclick=()=>go(i);g.append(b);});
  box.append(g);H.replaceChildren(box);follow(H,G);if(had)all('button',H).find(b=>b.dataset.f===had)?.focus({preventScroll:true});}

/* sideways scrolling: the steps and the rows move as one, whichever of them is being moved */
/* where to stop for a step: a little early, so the arrow button does not cover its name */
const at=i=>Math.max(0,wide.slice(0,i).reduce((a,b)=>a+b,0)*G.firstElementChild.offsetWidth/total()-30);
function go(i){G.scrollTo({left:at(i),behavior:glide()});}
function edges(){const x=G.scrollLeft,end=G.scrollWidth-G.clientWidth;$('left').hidden=x<2;$('right').hidden=x>end-2;}
/* one follows the other. want is where we put it, so its own scroll event is not taken for a person moving it */
function follow(a,b){a.scrollLeft=b.scrollLeft;a.want=a.scrollLeft;}
[[H,G],[G,H]].forEach(([a,b])=>a.addEventListener('scroll',()=>{if(Math.abs(a.scrollLeft-(a.want??-9))>1)follow(b,a);a.want=null;edges();},{passive:true}));
$('left').onclick=()=>{const x=G.scrollLeft-2;let i=cols.length-1;while(i>0&&at(i)>=x)i--;go(i);};
$('right').onclick=()=>{const x=G.scrollLeft+2,i=cols.findIndex((c,k)=>at(k)>x);go(i<0?cols.length-1:i);};
function fit(){document.documentElement.style.setProperty('--bar',document.querySelector('.tools').offsetHeight+'px');edges();}
addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);

/* handoffs: what the picked team relies on, and what relies on it */
function links(){const inn=new Set(),out=new Set();if(S.pick)ids.forEach(id=>{if(!ok.has(id)||team(id)!==S.pick)return;
    D[id].deps.forEach(b=>{if(ok.has(b)&&team(b)!==S.pick)inn.add(b);});(ups[id]||[]).forEach(b=>{if(ok.has(b)&&team(b)!==S.pick)out.add(b);});});return {inn,out};}
function over(){const o=$('over'),{inn,out}=links();o.textContent='';
  if(S.words&&S.view!=='whole')o.append(el('p','say',K.words[S.words][2]));
  if(S.pick){const p=el('p','say');[['in',S.pick+' relies on '+inn.size+' from other teams'],['out',out.size+' in other teams rely on '+S.pick],['in out','Both']].forEach(([c,t])=>{const s=el('span','kk');s.append(el('i',c),t);p.append(s);});o.append(p);}
  all('#grid .it').forEach(b=>{const id=b.dataset.id;b.classList.toggle('in',inn.has(id));b.classList.toggle('out',out.has(id));b.querySelector('.hands').textContent=[inn.has(id)?', '+S.pick+' relies on this':'',out.has(id)?', relies on '+S.pick:''].join('');});
  all('.hand').forEach(b=>{const on=b.closest('.area').dataset.key===S.pick;b.setAttribute('aria-pressed',on);b.textContent=on?'Hide handoffs':'Show handoffs';});}
/* keep the picked team on something that still has matches */
function settle(){if(S.view!=='team'||!ids.some(id=>ok.has(id)&&team(id)===S.pick))S.pick='';}

function draw(){
  const T=S.traits?new Set(S.traits):null,q=S.q.trim().toLowerCase(),more=new Set();let off=0;ok=new Set();
  ids.forEach(id=>{const d=D[id],fits=!T||needs(d.fit,T);if(!fits)off++;
    if(fits&&(!S.imp.length||S.imp.includes(d.imp))&&role(d)&&LENS.every(k=>!S[k]||d.lens[k]===S[k])&&finds(id,q)){ok.add(id);if(T&&(d.fit.matters_more||[]).some(t=>T.has(t)))more.add(id);}});
  settle();const now=[S.view,S.row].join('|');if(now!==laid){arrange();laid=now;}
  all('#grid .it').forEach(b=>{const id=b.dataset.id;b.parentElement.hidden=!ok.has(id);b.classList.toggle('up',more.has(id));b.querySelector('.more').textContent=more.has(id)?', matters more for your team':'';});
  const up=more.size;
  const nf=(S.imp.length?1:0)+(S.role?1:0)+LENS.filter(k=>S[k]).length,active=!!(q||T||nf);
  document.body.classList.toggle('active',!!(q||nf));document.body.classList.toggle('narrowed',active);
  all('.area').forEach(a=>{const n=all('li:not([hidden])',a).length,c=a.querySelector('.ac'),t=all('li',a).length;a.hidden=!n;if(c)c.textContent=many(n,t);});
  all('.beside').forEach(g=>g.hidden=!all('li:not([hidden])',g).length);
  all('.cell,.part').forEach(c=>c.classList.toggle('bare',!all('li:not([hidden])',c).length));
  $('none').hidden=!!ok.size;$('grid').hidden=!ok.size;const whole=S.view==='whole';$('grid').classList.toggle('whole',whole);$('pic').hidden=!whole;if(whole)paint(active);
  $('flow').hidden=whole||S.view==='path'&&![...ok].some(id=>place(id)!==ALL);$('always').hidden=!whole&&![...ok].some(id=>place(id)===ALL);
  const c=$('count');const on=[...ok].filter(id=>place(id)!==ALL).length;
  c.textContent=(active?ok.size+' of '+ids.length:ids.length)+' capabilities'+(active?'':{whole:'. Pick a box to see what is in it.',path:': '+on+' along the path, '+(ids.length-on)+' outside it',team:', by the team that '+(S.row?'decides':'does the work'),subject:', grouped into '+K.areas.length+' areas',role:', by the role that decides'}[S.view]);
  if(q)c.append(' matching \u201c'+S.q.trim()+'\u201d');
  if(off)c.append(', '+off+' not needed by your team');
  if(up)c.append(el('span','up-key'),up+' matter more');
  $('gname').textContent=S.preset?K.presets[S.preset].name:T?'Custom':'Any';$('bgroup').classList.toggle('on',!!T);
  $('fn').hidden=!nf;$('fn').textContent=nf;$('bfilter').classList.toggle('on',!!nf);
  all('[data-show]').forEach(b=>b.textContent='Show '+ok.size);
  all('#view button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===S.view));$('rowbox').hidden=S.view!=='team';$('wordbox').hidden=whole;
  over();if(!whole)heads();chips(T);steps();said();fit();
  try{sessionStorage.setItem(SAVE,JSON.stringify(S));}catch(e){}
}
function chips(T){const box=$('chips');box.textContent='';const add=(t,f)=>{const b=el('button','',t+' \u00d7');b.type='button';b.setAttribute('aria-label','Remove: '+t);b.onclick=()=>{f();sync();draw();};box.append(b);};
  if(T)add(S.preset?K.presets[S.preset].name:'Custom team type',()=>{S.preset='';S.traits=null;});
  S.imp.forEach(v=>add(v,()=>S.imp=S.imp.filter(x=>x!==v)));
  if(S.role)add(K.roles[S.role]+(S.help?', including helping':''),()=>{S.role='';S.help=false;});
  LENS.forEach(k=>{if(S[k])add(S[k],()=>S[k]='');});
  if(box.children.length>1){const b=el('button','all','Clear all');b.type='button';b.onclick=clearAll;box.append(b);}}
function clearAll(){S={...blank(),...keep()};sync();draw();}

/* controls */
function sync(){if($('q').value!==S.q)$('q').value=S.q;all('[name=preset]').forEach(r=>r.checked=S.traits&&!S.preset?false:r.value===S.preset);
  all('[name=trait]').forEach(c=>c.checked=!!S.traits&&S.traits.includes(c.value));if(S.traits&&!S.preset)$('traits').open=true;
  all('[name=imp]').forEach(c=>c.checked=S.imp.includes(c.value));$('frole').value=S.role;$('fhelp').checked=S.help;$('fhelp').disabled=!S.role;
  LENS.forEach(k=>all('[name='+k+']').forEach(r=>r.checked=r.value===S[k]));if(LENS.some(k=>S[k]))$('lens').open=true;$('row').value=S.row;$('words').value=S.words;}
all('#view button').forEach(b=>b.addEventListener('click',()=>{if(S.view===b.dataset.k)return;S.view=b.dataset.k;S.pick='';draw();}));
$('row').addEventListener('change',e=>{S.row=+e.target.value;draw();});
$('words').addEventListener('change',e=>{S.words=e.target.value;draw();});
function preset(p){S.preset=p;S.traits=p?[...K.presets[p].traits]:null;}
$('q').addEventListener('input',e=>{S.q=e.target.value;draw();});
all('[name=preset]').forEach(r=>r.addEventListener('change',()=>{preset(r.value);sync();draw();}));
all('[name=trait]').forEach(c=>c.addEventListener('change',()=>{const t=all('[name=trait]:checked').map(x=>x.value);S.traits=t.length?t:null;
  const key=a=>[...a].sort().join();S.preset=t.length?Object.keys(K.presets).find(p=>key(K.presets[p].traits)===key(t))||'':'';sync();draw();}));
all('[name=imp]').forEach(c=>c.addEventListener('change',()=>{S.imp=all('[name=imp]:checked').map(x=>x.value);draw();}));
$('frole').addEventListener('change',e=>{S.role=e.target.value;if(!S.role)S.help=false;sync();draw();});
$('fhelp').addEventListener('change',e=>{S.help=e.target.checked;draw();});
LENS.forEach(k=>all('[name='+k+']').forEach(r=>r.addEventListener('change',()=>{S[k]=r.value;draw();})));
$('gclear').onclick=()=>{preset('');sync();draw();};
$('fclear').onclick=()=>{S={...blank(),...keep(),q:S.q,preset:S.preset,traits:S.traits};sync();draw();};
$('clear2').onclick=clearAll;
[['bgroup','dgroup'],['bfilter','dfilter']].forEach(([b,d])=>{$(b).onclick=()=>{shut(false);$(d).showModal();};$(d).addEventListener('click',e=>{if(e.target===$(d))$(d).close();});});
$('grid').addEventListener('click',e=>{const h=e.target.closest('.ah'),b=e.target.closest('.it');if(h){h.closest('.area').classList.toggle('shut');said();}else if(b){if(cur===b)shut();else open(b.dataset.id,true,b);}});

/* the detail panel: the decision first, the rest below */
function section(box,title,body){if(!body||(Array.isArray(body)&&!body.length))return;box.append(el('h3','',title));
  if(Array.isArray(body)){const u=el('ul');body.forEach(x=>u.append(el('li','',x)));box.append(u);}else box.append(el('p','',body));}
const seen=()=>all('#grid .area:not([hidden]):not(.off) li:not([hidden]) .it'),rowOf=id=>seen().find(b=>b.dataset.id===id)||document.querySelector('#grid .it[data-id="'+id+'"]');
function mark(){all('.it').forEach(b=>b.classList.toggle('sel',b.dataset.id===sel));}
function open(id,focus,b){const d=D[id];if(!d)return;if(S.view==='whole'&&!S.q.trim()&&S.box!==boxOf(id)){S.box=boxOf(id);draw();}sel=id;cur=b||rowOf(id);mark();
  const p=$('pb');p.textContent='';$('pa').textContent=[d.nid,d.area,PATH.includes(d.step)?d.step+' step':d.step].join(' \u00b7 ');const h=el('h2','',d.name);h.id='pt';h.tabIndex=-1;p.append(h);
  if(S.traits){const T=new Set(S.traits),m=(d.fit.matters_more||[]).filter(t=>T.has(t));
    if(!needs(d.fit,T))p.append(el('p','why','Your team does not need this. It is for teams with: '+needText(d.fit)+'.'));
    else if(m.length)p.append(el('p','why','Matters more for your team because of: '+m.map(t=>K.traits[t]).join(', ')+'.'));}
  p.append(el('p','',d.desc));
  if(d.decision){const x=el('div','dec');section(x,'The decision to make',d.decision);p.append(x);}
  section(p,'If it is missing',d.risk);section(p,'How important is it?',d.imp+'. '+K.importance[d.imp]);
  [['Who decides?',d.who[0]],['Who does the work?',d.who[1]+(d.note?'. '+d.note:'')],['Who gives approval?',d.who[2]]].forEach(([t,v])=>section(p,t,v));
  section(p,'Who helps',d.ww.map(w=>K.roles[w]).join(', '));
  section(p,'Relies on',d.deps.map(i=>D[i].name));section(p,'Relied on by',(ups[id]||[]).map(i=>D[i].name));
  section(p,'Common tools and practices',d.tools);
  if(d.oss)section(p,'Open source options',d.oss.length?d.oss:'None common for this item.');
  const m=el('details');m.append(el('summary','','More about it'));section(m,'User story',d.story);section(m,'Questions to ask',d.ask);section(m,'Watch out for',d.anti);
  if(d.lens.travels)section(m,'Beyond software',['Comes from: '+d.lens.comes_from,'Reaches: '+d.lens.reach,'Travels as: '+d.lens.travels]);p.append(m);
  if(d.steps.length){p.append(el('h3','','In the story'));const s=el('p');d.steps.forEach(([n,i],k)=>{if(k)s.append(', ');const a=el('a','','step '+n);a.href='journey.html#'+i;s.append(a);});p.append(s);}
  $('pmore').href='explain/'+id+'.html';$('panel').hidden=false;document.body.classList.add('open');p.scrollTop=0;document.body.style.overflow=small.matches?'hidden':'';steps();if(cur&&!small.matches){cur.scrollIntoView({block:'nearest',inline:'nearest'});}edges();
  if(focus!==false)h.focus({preventScroll:true});try{history.replaceState(null,'','#'+id);}catch(e){}}
function shut(back){if(!sel)return;const b=cur;sel=cur=null;mark();$('panel').hidden=true;document.body.classList.remove('open');document.body.style.overflow='';edges();
  if(back!==false&&b)b.focus({preventScroll:true});try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}}
function steps(){const a=seen(),i=a.indexOf(cur);$('prev').disabled=i<1;$('next').disabled=i<0||i>=a.length-1;}
function show(b){b.closest('.area').classList.remove('shut');said();b.scrollIntoView({block:'center',inline:'center'});}
function move(n){const a=seen(),b=a[a.indexOf(cur)+n];if(!b)return;show(b);open(b.dataset.id,true,b);}
$('pclose').onclick=()=>shut();$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&sel&&!document.querySelector('dialog[open]'))shut();});

/* start: a link can name a group (?group=), an arrangement (?view=), a subject (#area-3) or an item (#C052); otherwise keep what this tab had */
(function(){const url=new URLSearchParams(location.search),g=url.get('group'),v=url.get('view'),h=location.hash.slice(1);
  if(g&&K.presets[g])preset(g);else{try{const s=JSON.parse(sessionStorage.getItem(SAVE)||'null');if(s)S={...blank(),...plan(),...s};if(!K.words[S.words])S.words='';S.imp=Array.isArray(S.imp)?S.imp.filter(v=>K.importance[v]):[];S.row=S.row?1:0;if(S.preset&&!K.presets[S.preset])preset('');}catch(e){}}
  if(VIEWS.includes(v)&&v!==S.view){S.view=v;S.pick='';}if(!VIEWS.includes(S.view))S.view='whole';if(/^area-\d+$/.test(h))S.view='subject';
  sync();draw();const a=$(h);if(a&&a.classList.contains('area')){a.classList.remove('shut');said();a.scrollIntoView();}
  if(D[h]){open(h,false);if(cur)show(cur);}})();
