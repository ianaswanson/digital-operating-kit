const $=id=>document.getElementById(id),all=(s,r=document)=>[...r.querySelectorAll(s)];
const LENS=['comes_from','reach','travels'],D=K.items,ids=Object.keys(D),SAVE='kit-map-filters',ALL='All the time';
const home=all('.area'),li={};all('.it').forEach(b=>li[b.dataset.id]=b.parentElement);
const PATH=K.steps.map(s=>s[0]),VIEWS=['path','team','subject','role'];
const blank=()=>({q:'',preset:'',traits:null,risk:false,role:'',help:false,comes_from:'',reach:'',travels:''});
/* how it is arranged. pick is the step or team picked, at is one step inside that team */
const plan=()=>({view:'path',pick:'',at:'',row:0,words:''});
let S={...blank(),...plan()},sel=null,cur=null,ok=new Set(),laid='';
const keep=()=>({view:S.view,pick:S.pick,at:S.at,row:S.row,words:S.words});
const small=matchMedia('(max-width:700px)');
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}

/* which items show */
function needs(f,T){const a=(f&&f.applies_if)||{};return !(a.all||[]).some(t=>!T.has(t))&&(!(a.any||[]).length||a.any.some(t=>T.has(t)));}
function needText(f){const a=(f&&f.applies_if)||{},n=t=>K.traits[t];return [(a.all||[]).map(n).join(' and '),(a.any||[]).map(n).join(' or ')].filter(Boolean).join(', plus ');}
const text={};for(const id in D){const d=D[id];text[id]=[d.name,d.desc,d.area,...d.tools,...(d.oss||[])].join(' ').toLowerCase();}
function finds(id,q){if(!q)return true;const n=D[id].nid;if(/^\d+\.$/.test(q))return n.startsWith(q);if(/^\d+(\.\d+)?$/.test(q))return n===q||(!q.includes('.')&&n.startsWith(q+'.'));return q.split(/\s+/).every(w=>text[id].includes(w));}
function role(d){return !S.role||d.lead.includes(S.role)||(S.help&&d.ww.includes(S.role));}

/* on a phone the areas start folded; on a wider screen they start open */
function fold(shut){new Set([...home,...all('.area')]).forEach(a=>a.classList.toggle('shut',shut));}
function said(){const f=document.body.classList.contains('active');all('.area').forEach(a=>a.querySelector('.ah').setAttribute('aria-expanded',String(f||!a.classList.contains('shut'))));}
small.addEventListener('change',()=>{fold(small.matches);said();pack();});

/* where an item sits: its step, or 'All the time' for the five groups underneath */
const team=id=>D[id].team[S.row],place=id=>PATH.includes(D[id].step)?D[id].step:ALL;
const ups={};ids.forEach(id=>D[id].deps.forEach(b=>(ups[b]=ups[b]||[]).push(id)));

/* one card of rows. rows are the page's own list items, moved here; copies are used where an item can show twice */
function card(title,nodes,o){const s=el('section','area '+(o.tint||'t0')),h=el('h2'),b=el('button','ah'+(o.no?'':' plain'));b.type='button';
  if(o.no)b.append(el('span','an',o.no));if(o.tag)b.append(el('span','tag',o.tag));b.append(el('span','at',title),el('span','ac'));h.append(b);const u=el('ul');u.append(...nodes);s.append(h,u);
  const n=nodes.length,hi=nodes.filter(x=>D[x.firstElementChild.dataset.id].level==='High').length;b.lastChild.dataset.all=n+(n===1?' item, ':' items, ')+hi+' high risk';s.classList.toggle('shut',small.matches);return s;}
function word(i){if(!S.words)return '';let n=0;for(const [w,c] of K.words[S.words][1]){n+=c;if(i<n)return w||'No word for this';}}
function some(a){const n=a.map(id=>D[id].name);return n.slice(0,3).join('; ')+(n.length>3?', and '+(n.length-3)+' more':'');}
function noted(node,t){if(t)node.querySelector('.nm').append(el('span','nt',t));return node;}
function copy(id,t,partners){const c=li[id].cloneNode(true),b=c.firstElementChild;b.removeAttribute('id');b.classList.remove('sel');b.dataset.with=partners.join();return noted(c,t);}
/* what the picked team does, what it relies on and what relies on it */
function links(only){const has=id=>!only||ok.has(id),me=ids.filter(id=>team(id)===S.pick&&(!S.at||place(id)===S.at)&&has(id)),inn=new Map(),out=new Map();
  const add=(m,k,v)=>{if(team(k)!==S.pick&&has(k))m.set(k,[...(m.get(k)||[]),v]);};me.forEach(id=>{D[id].deps.forEach(b=>add(inn,b,id));(ups[id]||[]).forEach(b=>add(out,b,id));});return {me,inn,out};}

/* put the rows into cards for the arrangement picked */
function arrange(){const g=$('grid'),by=(list,key)=>x=>list.filter(id=>key(id)===x);all('.nt').forEach(n=>n.remove());
  g.className='grid';let cards;
  if(S.view==='path'&&!S.pick){const f=by(ids,id=>D[id].step);
    cards=[...K.steps.map(([n],i)=>card(n,f(n).map(id=>li[id]),{no:i+1,tag:word(i)})),...K.always.map(([n])=>card(n,f(n).map(id=>li[id]),{tint:'t4',tag:ALL}))];
  }else if(S.view==='path'){const f=by(ids.filter(id=>D[id].step===S.pick),id=>D[id].area);
    cards=K.areas.filter(a=>f(a).length).map(a=>card(a,f(a).map(id=>li[id]),{no:K.areas.indexOf(a)+1,tint:home[K.areas.indexOf(a)].classList[1]}));
  }else if(S.view==='role'){const f=by(ids,id=>D[id].lead[0]);
    cards=Object.keys(K.roles).filter(r=>f(r).length).sort((a,b)=>f(b).length-f(a).length).map(r=>card(K.roles[r],f(r).map(id=>li[id]),{tint:'t3'}));
  }else if(S.view==='team'){const {me,inn,out}=links(),other=S.row?0:1,f=by(me,place);g.classList.add('three');
    const lane=(cls,items,none)=>{const s=el('section','lane'),h=el('h2');h.append(el('i',cls),el('span'));s.append(h,...items);if(!items.length)s.append(el('p','',none));return s;};
    const side=(m,tint,say)=>K.teams.map(t=>[t,[...m.keys()].filter(id=>team(id)===t)]).filter(x=>x[1].length).map(([t,x])=>card(t,x.map(id=>copy(id,say+some(m.get(id)),m.get(id))),{tint}));
    cards=[lane('',[...PATH,ALL].filter(p=>f(p).length).map(p=>card(p,f(p).map(id=>noted(li[id],D[id].team[other]===S.pick?'':(other?'Decided by ':'Done by ')+D[id].team[other])),{tint:'t4'})),'Nothing in this row.'),
      lane('in',side(inn,'t0','For '),'Nothing from another team.'),lane('out',side(out,'t1','Needs '),'Nothing in another team.')];
  }else{home.forEach(s=>s.querySelector('ul').append(...by(ids,id=>D[id].area)(s.querySelector('.at').textContent).map(id=>li[id])));cards=home;}
  g.replaceChildren(...cards);
  if(sel){cur=rowOf(sel);if(cur)mark();else shut(false);}}

/* the picture above the cards */
function squares(list,cls){const s=el('span','sqs');s.setAttribute('aria-hidden','true');list.forEach(id=>{const i=el('i',cls(id));i.title=D[id].name;s.append(i);});return s;}
const many=(list,all)=>(list.length===all?all+'':list.length+' of '+all);
function ruler(box,first){if(!S.words)return;const w=K.words[S.words][1];if(first)box.append(el('span'));
  w.forEach(([t,n])=>{const e=el('span','word'+(t?'':' gap'),t||'No word for this');e.style.gridColumn='span '+n;box.append(e);});if(first)box.append(el('span'));}
function over(){const o=$('over'),had=o.contains(document.activeElement)&&document.activeElement.dataset.f,left=o.querySelector('.scroll')?.scrollLeft||0;o.textContent='';o.className='no-print'+(S.view==='path'?' p':'');
  if(!ok.size)return;
  if(S.words&&(S.view==='path'||S.view==='team'))o.append(el('p','say',K.words[S.words][2]));
  const press=(b,key,on,f)=>{b.type='button';b.dataset.f=key;b.setAttribute('aria-pressed',on);b.onclick=()=>{f();draw();};};
  if(S.view==='path'){const strip=el('div','strip'),box=([n,say])=>{const mine=ids.filter(id=>D[id].step===n),x=mine.filter(id=>ok.has(id)),hi=x.filter(id=>D[id].level==='High'),b=el('button','b');
      press(b,n,S.pick===n,()=>S.pick=S.pick===n?'':n);b.disabled=!x.length;b.append(el('b','',n),el('small','',say),el('span','n',many(x,mine.length)+', '+hi.length+' high risk'),squares([...hi,...x.filter(id=>!hi.includes(id))],id=>D[id].level==='High'?'r':''));return b;};
    if(S.words){const r=el('div','ruler');ruler(r);strip.append(r);}
    const p=el('div','path'),u=el('div','base'),h=el('h2','','Underneath, all the time ');p.append(...K.steps.map(box));u.append(...K.always.map(box));h.append(el('span','','true whether or not any work is moving'));
    strip.append(p,el('div','back','What you learn decides what you choose next'),h,u);o.append(strip);
  }else if(S.view==='team'){const {me,inn,out}=links(true),sc=el('div','scroll'),t=el('div','bp');ruler(t,true);t.append(el('span'),...[...PATH,ALL].map(p=>el('span','h'+(p===ALL?' u':''),p)));
    K.teams.forEach(n=>{const x=ids.filter(id=>team(id)===n&&ok.has(id)),on=n===S.pick,b=el('button','t'+(on&&!S.at?' on':''),n);b.append(el('small','',x.length||'None'));press(b,n,on&&!S.at,()=>{S.pick=n;S.at='';});b.disabled=!x.length;t.append(b);
      [...PATH,ALL].forEach(p=>{const c=x.filter(id=>place(id)===p);if(!c.length){t.append(el('span','z'+(on&&!S.at?' mine':'')));return;}
        const q=el('button',on?(S.at===p?'on':S.at?'':'mine'):'');press(q,n+p,on&&S.at===p,()=>{S.at=on&&S.at===p?'':p;S.pick=n;});q.setAttribute('aria-label',n+', '+p+': '+c.length);
        q.append(squares(c,id=>[inn.has(id)?'in':'',out.has(id)?'out':''].filter(Boolean).join(' ')));t.append(q);});});
    sc.append(t);o.append(sc);sc.scrollLeft=left;
    all('.lane').forEach((l,i)=>l.querySelector('h2 span').textContent=[(S.row?'Decides ':'Does the work on ')+me.length,'Relies on '+inn.size+' from other teams','Relied on by '+out.size+' in other teams'][i]);}
  if(had)all('button',o).find(b=>b.dataset.f===had)?.focus({preventScroll:true});}
function heading(){const p=$('pick');p.textContent='';p.hidden=!S.pick||!ok.size;if(p.hidden)return;const step=S.view==='path';
  p.append(el('h2','',S.pick+(S.at?', '+S.at.toLowerCase():'')),el('p',step?'':'no-print',step?ids.filter(id=>ok.has(id)&&D[id].step===S.pick).length+' capabilities, grouped by subject.':'Pick a team for its whole row, or one box for a single step.'));
  if(step||S.at){const b=el('button','txt',step?'Show every step':'Show the whole row');b.type='button';b.onclick=()=>{if(step)S.pick='';else S.at='';draw();};p.append(b);}}
/* keep the pick on something that still has matches */
function settle(){if(S.view==='path'){S.at='';if(!ids.some(id=>ok.has(id)&&D[id].step===S.pick))S.pick='';}
  else if(S.view==='team'){const n=t=>ids.some(id=>ok.has(id)&&team(id)===t);if(!K.teams.includes(S.pick)||!n(S.pick)){S.pick=K.teams.find(n)||K.teams[0];S.at='';}
    if(S.at&&!ids.some(id=>ok.has(id)&&team(id)===S.pick&&place(id)===S.at))S.at='';}
  else S.pick=S.at='';}

function draw(){
  const T=S.traits?new Set(S.traits):null,q=S.q.trim().toLowerCase(),more=new Set();let off=0;ok=new Set();
  ids.forEach(id=>{const d=D[id],fits=!T||needs(d.fit,T);if(!fits)off++;
    if(fits&&(!S.risk||d.level==='High')&&role(d)&&LENS.every(k=>!S[k]||d.lens[k]===S[k])&&finds(id,q)){ok.add(id);if(T&&(d.fit.matters_more||[]).some(t=>T.has(t)))more.add(id);}});
  settle();const now=[S.view,S.pick,S.at,S.row,S.words].join('|');if(now!==laid){arrange();laid=now;}
  all('#grid .it').forEach(b=>{const id=b.dataset.id,w=b.dataset.with;b.parentElement.hidden=!ok.has(id)||(w&&!w.split(',').some(x=>ok.has(x)));b.classList.toggle('up',more.has(id));b.querySelector('.more').textContent=more.has(id)?', matters more for your team':'';});
  const up=more.size;
  const nf=(S.risk?1:0)+(S.role?1:0)+LENS.filter(k=>S[k]).length,active=!!(q||T||nf);
  document.body.classList.toggle('active',!!(q||nf));document.body.classList.toggle('narrowed',active);
  all('.area').forEach(a=>{const n=all('li:not([hidden])',a).length,c=a.querySelector('.ac'),t=all('li',a).length;a.hidden=!n;c.textContent=n===t?c.dataset.all:n+' of '+t;});
  $('none').hidden=!!ok.size;$('grid').hidden=!ok.size;
  const c=$('count');const on=[...ok].filter(id=>place(id)!==ALL).length;
  c.textContent=(active?ok.size+' of '+ids.length:ids.length)+' capabilities'+(active?'':{path:': '+on+' along the path, '+(ids.length-on)+' all the time',team:', by the team that '+(S.row?'decides':'does the work'),subject:', grouped into '+home.length+' areas',role:', by the role that decides'}[S.view]);
  if(q)c.append(' matching \u201c'+S.q.trim()+'\u201d');
  if(off)c.append(', '+off+' not needed by your team');
  if(up)c.append(el('span','up-key'),up+' matter more');
  $('gname').textContent=S.preset?K.presets[S.preset].name:T?'Custom':'Any';$('bgroup').classList.toggle('on',!!T);
  $('fn').hidden=!nf;$('fn').textContent=nf;$('bfilter').classList.toggle('on',!!nf);
  all('[data-show]').forEach(b=>b.textContent='Show '+ok.size);
  all('#view button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===S.view));$('rowbox').hidden=S.view!=='team';$('wordbox').hidden=S.view!=='path'&&S.view!=='team';
  over();heading();chips(T);steps();said();pack();
  try{sessionStorage.setItem(SAVE,JSON.stringify(S));}catch(e){}
}
/* pack the cards so short ones leave no holes: each spans as many 1px rows as it is tall. Numbered subjects keep the
   column their place in the order gives them, so rows still read 1 2 3 4, 5 6 7 8. Other cards go in the shortest column */
function pack(){const g=$('grid'),as=all('.area:not([hidden])');if(small.matches||S.view==='team'){g.classList.remove('packed');as.forEach(a=>a.style.gridRowEnd=a.style.gridColumnStart='');return;}
  g.classList.add('packed');const n=getComputedStyle(g).gridTemplateColumns.split(' ').length;const h=as.map(a=>a.offsetHeight),tall=Array(n).fill(0);as.forEach((a,i)=>{const c=S.view==='subject'?i%n:tall.indexOf(Math.min(...tall));tall[c]+=h[i]+16;a.style.gridColumnStart=c+1;});as.forEach((a,i)=>a.style.gridRowEnd='span '+(h[i]+16));}
addEventListener('resize',pack);if(document.fonts)document.fonts.ready.then(pack);
function chips(T){const box=$('chips');box.textContent='';const add=(t,f)=>{const b=el('button','',t+' \u00d7');b.type='button';b.setAttribute('aria-label','Remove: '+t);b.onclick=()=>{f();sync();draw();};box.append(b);};
  if(T)add(S.preset?K.presets[S.preset].name:'Custom team type',()=>{S.preset='';S.traits=null;});
  if(S.risk)add('High risk',()=>S.risk=false);
  if(S.role)add(K.roles[S.role]+(S.help?', including helping':''),()=>{S.role='';S.help=false;});
  LENS.forEach(k=>{if(S[k])add(S[k],()=>S[k]='');});
  if(box.children.length>1){const b=el('button','all','Clear all');b.type='button';b.onclick=clearAll;box.append(b);}}
function clearAll(){S={...blank(),...keep()};sync();draw();}

/* controls */
function sync(){if($('q').value!==S.q)$('q').value=S.q;all('[name=preset]').forEach(r=>r.checked=S.traits&&!S.preset?false:r.value===S.preset);
  all('[name=trait]').forEach(c=>c.checked=!!S.traits&&S.traits.includes(c.value));if(S.traits&&!S.preset)$('traits').open=true;
  $('frisk').checked=S.risk;$('frole').value=S.role;$('fhelp').checked=S.help;$('fhelp').disabled=!S.role;
  LENS.forEach(k=>all('[name='+k+']').forEach(r=>r.checked=r.value===S[k]));if(LENS.some(k=>S[k]))$('lens').open=true;$('row').value=S.row;$('words').value=S.words;}
all('#view button').forEach(b=>b.addEventListener('click',()=>{if(S.view===b.dataset.k)return;S.view=b.dataset.k;S.pick=S.at='';draw();}));
$('row').addEventListener('change',e=>{S.row=+e.target.value;draw();});
$('words').addEventListener('change',e=>{S.words=e.target.value;draw();});
function preset(p){S.preset=p;S.traits=p?[...K.presets[p].traits]:null;}
$('q').addEventListener('input',e=>{S.q=e.target.value;draw();});
all('[name=preset]').forEach(r=>r.addEventListener('change',()=>{preset(r.value);sync();draw();}));
all('[name=trait]').forEach(c=>c.addEventListener('change',()=>{const t=all('[name=trait]:checked').map(x=>x.value);S.traits=t.length?t:null;
  const key=a=>[...a].sort().join();S.preset=t.length?Object.keys(K.presets).find(p=>key(K.presets[p].traits)===key(t))||'':'';sync();draw();}));
$('frisk').addEventListener('change',e=>{S.risk=e.target.checked;draw();});
$('frole').addEventListener('change',e=>{S.role=e.target.value;if(!S.role)S.help=false;sync();draw();});
$('fhelp').addEventListener('change',e=>{S.help=e.target.checked;draw();});
LENS.forEach(k=>all('[name='+k+']').forEach(r=>r.addEventListener('change',()=>{S[k]=r.value;draw();})));
$('gclear').onclick=()=>{preset('');sync();draw();};
$('fclear').onclick=()=>{S={...blank(),...keep(),q:S.q,preset:S.preset,traits:S.traits};sync();draw();};
$('clear2').onclick=clearAll;
[['bgroup','dgroup'],['bfilter','dfilter']].forEach(([b,d])=>{$(b).onclick=()=>{shut(false);$(d).showModal();};$(d).addEventListener('click',e=>{if(e.target===$(d))$(d).close();});});
$('grid').addEventListener('click',e=>{const h=e.target.closest('.ah'),b=e.target.closest('.it');if(h){h.closest('.area').classList.toggle('shut');said();pack();}else if(b){if(cur===b)shut();else open(b.dataset.id,true,b);}});

/* the detail panel: the decision first, the rest below */
function section(box,title,body){if(!body||(Array.isArray(body)&&!body.length))return;box.append(el('h3','',title));
  if(Array.isArray(body)){const u=el('ul');body.forEach(x=>u.append(el('li','',x)));box.append(u);}else box.append(el('p','',body));}
const seen=()=>all('#grid .area:not([hidden]) li:not([hidden]) .it'),rowOf=id=>seen().find(b=>b.dataset.id===id)||document.querySelector('#grid .it[data-id="'+id+'"]');
function mark(){all('.it').forEach(b=>b.classList.toggle('sel',b.dataset.id===sel));}
function open(id,focus,b){const d=D[id];if(!d)return;sel=id;cur=b||rowOf(id);mark();
  const p=$('pb');p.textContent='';$('pa').textContent=[d.nid,d.area,PATH.includes(d.step)?d.step+' step':ALL].join(' \u00b7 ');const h=el('h2','',d.name);h.id='pt';h.tabIndex=-1;p.append(h);
  if(S.traits){const T=new Set(S.traits),m=(d.fit.matters_more||[]).filter(t=>T.has(t));
    if(!needs(d.fit,T))p.append(el('p','why','Your team does not need this. It is for teams with: '+needText(d.fit)+'.'));
    else if(m.length)p.append(el('p','why','Matters more for your team because of: '+m.map(t=>K.traits[t]).join(', ')+'.'));}
  p.append(el('p','',d.desc));
  if(d.decision){const x=el('div','dec');section(x,'The decision to make',d.decision);p.append(x);}
  p.append(el('h3','','If it is missing'));const lv=el('p','lv');if(d.level==='High')lv.append(el('span','hr'));lv.append(d.level+' risk');p.append(lv,el('p','',d.risk));
  [['Who decides?',d.who[0]],['Who does the work?',d.who[1]+(d.note?'. '+d.note:'')],['Who gives approval?',d.who[2]]].forEach(([t,v])=>section(p,t,v));
  section(p,'Who helps',d.ww.map(w=>K.roles[w]).join(', '));
  section(p,'Common tools and practices',d.tools);
  if(d.oss)section(p,'Open source options',d.oss.length?d.oss:'None common for this item.');
  const m=el('details');m.append(el('summary','','More about it'));section(m,'User story',d.story);section(m,'Questions to ask',d.ask);section(m,'Watch out for',d.anti);
  if(d.lens.travels)section(m,'Beyond software',['Comes from: '+d.lens.comes_from,'Reaches: '+d.lens.reach,'Travels as: '+d.lens.travels]);p.append(m);
  if(d.steps.length){p.append(el('h3','','In the story'));const s=el('p');d.steps.forEach(([n,i],k)=>{if(k)s.append(', ');const a=el('a','','step '+n);a.href='journey.html#'+i;s.append(a);});p.append(s);}
  $('pmore').href='explain/'+id+'.html';$('panel').hidden=false;p.scrollTop=0;document.body.style.overflow=small.matches?'hidden':'';steps();
  if(focus!==false)h.focus({preventScroll:true});try{history.replaceState(null,'','#'+id);}catch(e){}}
function shut(back){if(!sel)return;const b=cur;sel=cur=null;mark();$('panel').hidden=true;document.body.style.overflow='';
  if(back!==false&&b)b.focus({preventScroll:true});try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}}
function steps(){const a=seen(),i=a.indexOf(cur);$('prev').disabled=i<1;$('next').disabled=i<0||i>=a.length-1;}
function show(b){b.closest('.area').classList.remove('shut');said();pack();b.scrollIntoView({block:'center'});}
function move(n){const a=seen(),b=a[a.indexOf(cur)+n];if(!b)return;show(b);open(b.dataset.id,true,b);}
$('pclose').onclick=()=>shut();$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&sel&&!document.querySelector('dialog[open]'))shut();});

/* start: a link can name a group (?group=), an arrangement (?view=), a subject (#area-3) or an item (#C052); otherwise keep what this tab had */
(function(){const url=new URLSearchParams(location.search),g=url.get('group'),v=url.get('view'),h=location.hash.slice(1);
  if(g&&K.presets[g])preset(g);else{try{const s=JSON.parse(sessionStorage.getItem(SAVE)||'null');if(s)S={...blank(),...plan(),...s};if(!K.words[S.words])S.words='';S.row=S.row?1:0;if(S.preset&&!K.presets[S.preset])preset('');}catch(e){}}
  if(VIEWS.includes(v)&&v!==S.view){S.view=v;S.pick=S.at='';}if(!VIEWS.includes(S.view))S.view='path';if(/^area-\d+$/.test(h))S.view='subject';
  if(D[h]&&S.view==='team'){S.pick=team(h);S.at='';}if(D[h]&&S.view==='path')S.pick='';
  fold(small.matches);sync();draw();const a=$(h);if(a&&a.classList.contains('area')){a.classList.remove('shut');said();pack();a.scrollIntoView();}
  if(D[h]){const b=rowOf(h);if(b)show(b);open(h,false,b);}})();
