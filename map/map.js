const $=id=>document.getElementById(id),all=(s,r=document)=>[...r.querySelectorAll(s)];
const LENS=['comes_from','reach','travels'],D=K.items,rows=all('.it'),SAVE='kit-map-filters';
const blank=()=>({q:'',preset:'',traits:null,risk:false,role:'',help:false,comes_from:'',reach:'',travels:''});
let S=blank(),sel=null,shown=[];
const small=matchMedia('(max-width:700px)');
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}

/* which items show */
function needs(f,T){const a=(f&&f.applies_if)||{};return !(a.all||[]).some(t=>!T.has(t))&&(!(a.any||[]).length||a.any.some(t=>T.has(t)));}
function needText(f){const a=(f&&f.applies_if)||{},n=t=>K.traits[t];return [(a.all||[]).map(n).join(' and '),(a.any||[]).map(n).join(' or ')].filter(Boolean).join(', plus ');}
const text={};for(const id in D){const d=D[id];text[id]=[d.name,d.desc,d.area,...d.tools,...(d.oss||[])].join(' ').toLowerCase();}
function finds(id,q){if(!q)return true;const n=D[id].nid;if(/^\d+\.$/.test(q))return n.startsWith(q);if(/^\d+(\.\d+)?$/.test(q))return n===q||(!q.includes('.')&&n.startsWith(q+'.'));return q.split(/\s+/).every(w=>text[id].includes(w));}
function role(d){return !S.role||d.lead.includes(S.role)||(S.help&&d.ww.includes(S.role));}

/* on a phone the areas start folded; on a wider screen they start open */
function fold(shut){all('.area').forEach(a=>a.classList.toggle('shut',shut));}
function said(){const f=document.body.classList.contains('active');all('.area').forEach(a=>a.querySelector('.ah').setAttribute('aria-expanded',String(f||!a.classList.contains('shut'))));}
small.addEventListener('change',()=>{fold(small.matches);said();pack();});

function draw(){
  const T=S.traits?new Set(S.traits):null,q=S.q.trim().toLowerCase();let off=0,up=0;shown=[];
  rows.forEach(b=>{const id=b.dataset.id,d=D[id],fits=!T||needs(d.fit,T);if(!fits)off++;
    const ok=fits&&(!S.risk||d.level==='High')&&role(d)&&LENS.every(k=>!S[k]||d.lens[k]===S[k])&&finds(id,q);
    const more=!!T&&fits&&(d.fit.matters_more||[]).some(t=>T.has(t));
    b.parentElement.hidden=!ok;b.classList.toggle('up',more);b.querySelector('.more').textContent=more?', matters more for your team':'';
    if(ok){shown.push(id);if(more)up++;}});
  const nf=(S.risk?1:0)+(S.role?1:0)+LENS.filter(k=>S[k]).length,active=!!(q||T||nf);
  document.body.classList.toggle('active',!!(q||nf));document.body.classList.toggle('narrowed',active);
  all('.area').forEach(a=>{const n=all('li:not([hidden])',a).length,c=a.querySelector('.ac'),t=all('li',a).length;a.hidden=!n;c.textContent=n===t?c.dataset.all:n+' of '+t;});
  $('none').hidden=!!shown.length;
  const c=$('count');c.textContent=active?shown.length+' of '+rows.length+' capabilities':rows.length+' capabilities, grouped into '+all('.area').length+' areas';
  if(q)c.append(' matching \u201c'+S.q.trim()+'\u201d');
  if(off)c.append(', '+off+' not needed by your team');
  if(up)c.append(el('span','up-key'),up+' matter more');
  $('gname').textContent=S.preset?K.presets[S.preset].name:T?'Custom':'Any';$('bgroup').classList.toggle('on',!!T);
  $('fn').hidden=!nf;$('fn').textContent=nf;$('bfilter').classList.toggle('on',!!nf);
  all('[data-show]').forEach(b=>b.textContent='Show '+shown.length);
  chips(T);steps();said();pack();
  try{sessionStorage.setItem(SAVE,JSON.stringify(S));}catch(e){}
}
/* pack the areas so short ones leave no holes: each spans as many 1px rows as it is tall,
   and keeps the column its place in the order gives it, so rows still read 1 2 3 4, 5 6 7 8 */
function pack(){const g=$('grid'),as=all('.area:not([hidden])');if(small.matches){g.classList.remove('packed');as.forEach(a=>a.style.gridRowEnd=a.style.gridColumnStart='');return;}
  g.classList.add('packed');const n=getComputedStyle(g).gridTemplateColumns.split(' ').length;as.forEach((a,i)=>a.style.gridColumnStart=i%n+1);const h=as.map(a=>a.offsetHeight);as.forEach((a,i)=>a.style.gridRowEnd='span '+(h[i]+16));}
addEventListener('resize',pack);if(document.fonts)document.fonts.ready.then(pack);
function chips(T){const box=$('chips');box.textContent='';const add=(t,f)=>{const b=el('button','',t+' \u00d7');b.type='button';b.setAttribute('aria-label','Remove: '+t);b.onclick=()=>{f();sync();draw();};box.append(b);};
  if(T)add(S.preset?K.presets[S.preset].name:'Custom team type',()=>{S.preset='';S.traits=null;});
  if(S.risk)add('High risk',()=>S.risk=false);
  if(S.role)add(K.roles[S.role]+(S.help?', including helping':''),()=>{S.role='';S.help=false;});
  LENS.forEach(k=>{if(S[k])add(S[k],()=>S[k]='');});
  if(box.children.length>1){const b=el('button','all','Clear all');b.type='button';b.onclick=clearAll;box.append(b);}}
function clearAll(){S=blank();sync();draw();}

/* controls */
function sync(){if($('q').value!==S.q)$('q').value=S.q;all('[name=preset]').forEach(r=>r.checked=S.traits&&!S.preset?false:r.value===S.preset);
  all('[name=trait]').forEach(c=>c.checked=!!S.traits&&S.traits.includes(c.value));if(S.traits&&!S.preset)$('traits').open=true;
  $('frisk').checked=S.risk;$('frole').value=S.role;$('fhelp').checked=S.help;$('fhelp').disabled=!S.role;
  LENS.forEach(k=>all('[name='+k+']').forEach(r=>r.checked=r.value===S[k]));if(LENS.some(k=>S[k]))$('lens').open=true;}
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
$('fclear').onclick=()=>{S={...blank(),q:S.q,preset:S.preset,traits:S.traits};sync();draw();};
$('clear2').onclick=clearAll;
[['bgroup','dgroup'],['bfilter','dfilter']].forEach(([b,d])=>{$(b).onclick=()=>{shut(false);$(d).showModal();};$(d).addEventListener('click',e=>{if(e.target===$(d))$(d).close();});});
all('.ah').forEach(b=>b.addEventListener('click',()=>{b.closest('.area').classList.toggle('shut');said();pack();}));

/* the detail panel: the decision first, the rest below */
function section(box,title,body){if(!body||(Array.isArray(body)&&!body.length))return;box.append(el('h3','',title));
  if(Array.isArray(body)){const u=el('ul');body.forEach(x=>u.append(el('li','',x)));box.append(u);}else box.append(el('p','',body));}
function open(id,focus){const d=D[id];if(!d)return;if(sel)$('i-'+sel).classList.remove('sel');sel=id;const b=$('i-'+id);b.classList.add('sel');
  const p=$('pb');p.textContent='';$('pa').textContent=d.nid+' \u00b7 '+d.area;const h=el('h2','',d.name);h.id='pt';h.tabIndex=-1;p.append(h);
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
function shut(back){if(!sel)return;const b=$('i-'+sel);b.classList.remove('sel');sel=null;$('panel').hidden=true;document.body.style.overflow='';
  if(back!==false)b.focus({preventScroll:true});try{history.replaceState(null,'',location.pathname+location.search);}catch(e){}}
function steps(){const i=shown.indexOf(sel);$('prev').disabled=i<1;$('next').disabled=i<0||i>=shown.length-1;}
function move(n){const id=shown[shown.indexOf(sel)+n];if(!id)return;$('i-'+id).scrollIntoView({block:'center'});open(id);}
rows.forEach(b=>b.addEventListener('click',()=>sel===b.dataset.id?shut():open(b.dataset.id)));
$('pclose').onclick=()=>shut();$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&sel&&!document.querySelector('dialog[open]'))shut();});

/* start: a link can name a group; otherwise keep what this tab had */
(function(){const g=new URLSearchParams(location.search).get('group');
  if(g&&K.presets[g])preset(g);else{try{const s=JSON.parse(sessionStorage.getItem(SAVE)||'null');if(s)S={...blank(),...s};if(S.preset&&!K.presets[S.preset])preset('');}catch(e){}}
  fold(small.matches);
  sync();draw();const h=location.hash.slice(1);if(D[h]){$('i-'+h).closest('.area').classList.remove('shut');said();pack();$('i-'+h).scrollIntoView({block:'center'});open(h,false);}})();
