"""Render site/workshop.html: the design workshop, fitted to a group.

A group answers the questions in traits/traits.json. The page then sorts the capabilities that apply to it into three:
  room     decided in the workshop: high risk if missing, or FOUNDATION or more others build on it, or the one everybody decides together
  default  needed before first launch: the usual default stands unless someone objects
  later    everything else, left open on purpose
The build stops if any common kind of group would get more decisions than the two days hold, or if a group with every trait would not fit in three.
"""
import collections, html, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import active, load_roles, load_traits, role_id, role_text

FOUNDATION = 5          # this many others build on it
MINUTES = 6             # average for one decision with a draft already written
DAY1, DAY2 = 255, 75    # minutes of deciding at each table: day 1, then the start of day 2
DAY2_LONG = 165         # day 2 of the three-day plan: the whole morning, less a break
TOGETHER = 'C085'       # the decision everybody makes together at 9:30 on day 1
TECH = {'tl', 'plat', 'sec', 'dev', 'de', 'qa'}   # roles that sit at the technology table

E = html.escape
items, ROLES, T = active(), load_roles(), load_traits()
BY = {d['id']: d for d in items}
PAIRS = json.loads((ROOT / 'conflicts/pairs.json').read_text())['pairs']
needed = collections.Counter(x for d in items for x in d['practice']['depends_on'])


def applies(d, on):
    f = d['fit']['applies_if']
    return all(t in on for t in f.get('all', [])) and (not f.get('any') or any(t in on for t in f['any']))


def tier(d):
    if d['risk']['level'] == 'High' or needed[d['id']] >= FOUNDATION or d['id'] == TOGETHER:
        return 'room'
    return 'default' if d['needed_by'] == 'Before first launch' else 'later'


def table(d):
    return 'tech' if role_id(d['roles']['decides']) in TECH else 'product'


groups = {p['name']: {k for k, v in p['traits'].items() if v} for p in T['presets']}
groups['every trait at once'] = {t['id'] for t in T['traits']}
for name, on in groups.items():
    n = collections.Counter(table(d) for d in items if applies(d, on) and tier(d) == 'room')
    cap = DAY1 + (DAY2_LONG if name == 'every trait at once' else DAY2)
    if max(n.values()) * MINUTES > cap:
        sys.exit(f'{name}: {max(n.values())} decisions at one table do not fit in {cap} minutes. Change the rule or the agenda in workshop/build.py')


def split(text):
    """The choice, then the usual default and the tradeoff."""
    i = text.find('The usual default')
    return (text[:i].strip(), text[i:].strip()) if i > 0 else (text, '')


DATA = []
for d in items:
    a, b = split(d['card']['decision'])
    DATA.append({'id': d['id'], 'n': d['number'], 'name': d['name'], 'area': d['area'], 'risk': d['risk']['level'], 'if': d['fit']['applies_if'],
                 'tier': tier(d), 'table': table(d), 'role': d['owner_role'], 'who': [role_text(d['roles'][k], ROLES) for k in ('decides', 'does', 'approves')],
                 'with': sorted({ROLES[role_id(r)]['name'] for r in [d['roles']['does'], d['roles']['approves'], *d['roles']['works_with']] if r} - {d['owner_role']}),
                 'help': [ROLES[r]['name'] for r in d['roles']['works_with']], 'a': a, 'b': b})
PAIR = [{k: p[k] for k in ('a', 'b', 'question', 'clash')} for p in PAIRS]


def link(i, text=None):
    d = BY[i]
    return f'<a href="explain/{i}.html">{E(text or d["number"] + " " + d["name"])}</a>'


FLOW = [('Describe the group', '12 yes or no questions'), ('Decide', 'the riskiest choices, one by one'), ('Check the fit', 'choices that clash'),
        ('See the gaps', 'decided, but not set up'), ('Plan the setup', 'a name and a date each')]

BEFORE = [
    ('Two weeks before', [
        'Pick the lead: the person who will own the result. Usually that is the group\'s own manager, product lead or tech lead.',
        'Agree what you count as a product, and list them. A product is one built thing that someone uses. A large product can have parts that different teams work on, and all your products together are your portfolio. Where you draw the line is your choice, but keep to it: the decisions say "each product", and they mean the things on this list.',
        'Pick a timekeeper who has no stake in the answers. Someone from a neighboring team is fine. They run the clock and ask the questions, so the lead is free to argue.',
        'Answer the 12 questions above with the sponsor. If you disagree on one, answer yes. A capability you do not need is easy to skip on the day.',
        'Get your own copy of the inventory sheet from whoever gave you this guide, and keep it where your group keeps its records. Your answers never go back into the kit.',
        'Add a tab to it called "First ten fixes", with five columns: capability, who, by when, first step, done.',
        'Read the names in the second and third lists. Move up to five into the room if they are live questions for you, such as pricing, or rules that central IT sets.',
        'Invite the people listed under "Who needs to be there", and give each one the decisions their role makes. The lists can show one role at a time.']),
    ('In those two weeks', [
        'Each owner drafts an answer in the sheet, under "Our decision". One or two sentences is enough: the usual default, or what they would do instead and why.',
        'Allow about ten minutes for each, so 25 decisions take about four hours. The choice and the usual default are on this page. Open the full page only if you are unsure.',
        'They also mark "Is it set up?": Have it, Partial, Missing or Not sure. The "Setting it up" part of the full page says what each one means. A brand new group can mark everything Missing and skip this.',
        'Ask security, legal and records people which decisions they must see before they are final. Book them for those only.',
        'Check that most drafts are in, two days ahead. If fewer than half are, move the date. Without drafts, the days turn into reading time.']),
    ('The room', ['Two tables, a screen for each, and a clock everyone can see.', 'One person at each table types straight into the sheet. Nobody writes up notes afterward.']),
]
DAYS = [
    ('Day 1: decide', 'By the end, most of the decisions are written in the sheet, each with a name beside it.', [
        ('9:00', 30, 'Open', 'The sponsor says why the group is doing this and which calls are theirs alone. The lead reads out the 12 answers and the list of products, and corrects any that are wrong.',
         '"We are not writing a policy. We are choosing how we will work, and writing it down so we can tell whether we do it."'),
        ('9:30', 45, 'Make one decision together', f'Everyone decides {link(TOGETHER)}. It shows the method, and other answers depend on it.',
         '"Which hours do we promise? Who gets the call? What happens outside those hours?"'),
        ('10:15', 15, 'Break', '', ''),
        ('10:30', 120, 'Decide, at two tables', 'Each table works down its own list. See "How to make one decision" below.', '"Whose draft is it? Read it out. Who would do something different?"'),
        ('12:30', 45, 'Lunch', '', ''),
        ('1:15', 75, 'Decide, continued', 'Swap one person between the tables if both would gain from it.', ''),
        ('2:30', 15, 'Break', '', ''),
        ('2:45', 60, 'Decide, continued', 'A table that finishes early starts on the usual defaults for its own roles.', ''),
        ('3:45', 30, 'Read back', 'Each table reads out only what differs from the usual default, and what it parked. The other table asks questions.',
         '"What did you choose that would surprise a new person here?"'),
        ('4:15', 15, 'Close', 'Give each parked decision a person who will bring an answer in the morning. Tonight, everyone reads the usual defaults in section 7 and marks at most one they would do differently.', ''),
    ]),
    ('Day 2: check, see the gaps, plan', 'By the end, the group can see its first operating model, what is missing, and who fixes what first.', [
        ('9:00', 75, 'Finish the list', 'Parked decisions first, then anything left. Whatever is still open gets an owner and a date.', ''),
        ('10:15', 15, 'Break', '', ''),
        ('10:30', 30, 'Settle the usual defaults', 'Collect the marks from last night. Decide the five with the most marks, together. The rest stand.',
         '"Which of these would hurt us if we just took the default?"'),
        ('11:00', 60, 'Do the choices fit together?', 'Read both answers for each question in "Do your choices fit together?" below. If a row is blank, use the usual default. If two answers clash, change one. If you have this kit\'s files and use Claude, ask it to run the decision check at lunch. It compares the written answers and lists what is still unanswered.',
         '"If we follow both of these on a bad Friday night, what happens?"'),
        ('12:00', 45, 'Lunch', 'If you have this kit\'s files and use Claude, ask it now for <a href="model-sample.html">the one-page view</a> of your sheet.', ''),
        ('12:45', 45, 'Is it set up?', 'Owners marked this while drafting. Go through the ones where people disagree, and the ones marked Have it that surprise somebody. Leave what nobody knows as Not sure.',
         '"Which of the three descriptions fits us today?"'),
        ('1:30', 45, 'Look at the first model', 'Filter the sheet to rows with a decision: that is the group\'s operating model. Then open the "This week" tab, which lists what is decided but not set up, with high risk first.',
         '"What here would worry the sponsor most?"'),
        ('2:15', 15, 'Break', '', ''),
        ('2:30', 45, 'Plan the setup', 'From the high risk rows in "This week", each person names the three that would hurt most if they went wrong next month. Take the ten named most often. The rows are in map order, not order of urgency, so do not just take the first ten. Write them in the "First ten fixes" tab, each with one person, one date and a first step that takes under a day.', '"Who will do this, and what will they stop doing to make room?"'),
        ('3:15', 30, 'Show the sponsor', 'The lead shows the five decisions that matter most, the first ten fixes, and what the group needs from the sponsor.', ''),
        ('3:45', 15, 'Close', 'Put the two follow-ups below in the calendar before anyone leaves.', ''),
    ]),
]
AFTER = [
    ('Two weeks later', 'Each owner has written the usual defaults they accepted into the sheet, in their own words. A blank row means nobody has decided.'),
    ('30 days later, one hour', 'Open "First ten fixes". Which are done? For each one, mark the capability Have it, then write how you know it works and the date you checked. Then pick the next few from "This week".'),
    ('Every three months, two hours', 'Compare what the group decided with what it does. Where they differ, change one of them on purpose. Then take the next few capabilities from the later list.'),
]
STUCK = [
    ('Nobody drafted anything', 'Read the usual default aloud and ask who objects. No objection means it is decided.'),
    ('Two people cannot agree', 'At ten minutes, stop. The person whose role decides makes the call, and writes down what would change their mind. If it is the sponsor\'s call, park it for the sponsor.'),
    ('"It depends"', 'Ask what it depends on, and write that down as the rule: this for payments, that for everything else.'),
    ('It does not apply to us', 'Leave "Our decision" blank. Under Notes, write "Does not apply to us" and the reason. Look at it again at the three-month review.'),
    ('Another group decides this', 'Write who decides, what they provide and who your contact is. That is your decision. If you do not know, park it and ask them.'),
    ('The answer describes a hope', 'Write what the group will do from now on. "Is it set up?" shows that it is not true yet.'),
    ('The right person is missing', 'Write the draft, mark it as waiting for them, and move on. Do not decide for them.'),
    ('You are far behind at lunch on day 1', 'Take only High risk decisions for the rest of the day. The others join the usual defaults.'),
]
li = lambda xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
for title, _, rows in DAYS:     # the times must add up
    for (t, m, *_), (nxt, *_) in zip(rows, rows[1:]):
        mins = lambda s: (int(s.split(':')[0]) + (12 if int(s.split(':')[0]) < 8 else 0)) * 60 + int(s.split(':')[1])
        assert mins(t) + m == mins(nxt), f'{title}: {t} plus {m} minutes is not {nxt}'
assert sum(r[1] for r in DAYS[0][2] if r[2].startswith('Decide')) == DAY1 and DAYS[1][2][0][1] == DAY2
END = {'Day 1: decide': '4:30', 'Day 2: check, see the gaps, plan': '4:00'}

flow = ''.join(f'<li><b>{E(a)}</b><span>{E(b)}</span></li>' for a, b in FLOW)
before = ''.join(f'<div class="card"><h3>{E(h)}</h3>{li(E(x) for x in xs)}</div>' for h, xs in BEFORE)
days = ''.join(
    f'<h3 class="day">{E(t)}</h3><p>{E(goal)}</p><table class="run"><thead><tr><th>Time</th><th>What happens</th><th>Ask or say</th></tr></thead><tbody>'
    + ''.join(f'<tr class="{"rest" if w in ("Break", "Lunch") else ""}"><td><b>{at}</b><br><span class="q">{m} min</span></td><td><b>{E(w)}</b>{"<br>" + what if what else ""}</td><td>{E(say)}</td></tr>' for at, m, w, what, say in rows)
    + f'</tbody></table><p class="q">Ends at {END[t]}.</p>' for t, goal, rows in DAYS)
after = ''.join(f'<div class="card"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in AFTER)
stuck = ''.join(f'<tr><td><b>{E(a)}</b></td><td>{E(b)}</td></tr>' for a, b in STUCK)
presets = ''.join(f'<option value="{p["id"]}">{E(p["name"])}</option>' for p in T['presets'])
traits = ''.join(f'<label class="tr"><input type="checkbox" value="{t["id"]}"><span>{E(t["question"])}</span></label>' for t in T['traits'])
js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')

CSS = """
body{margin:0;background:#EEF1EF;font-family:'Public Sans',system-ui,sans-serif;color:#1F3B33;line-height:1.55;font-size:16px}
.page{max-width:1000px;margin:0 auto;padding:28px 24px 80px}
h1{font-size:34px;line-height:1.15;margin:8px 0 8px} h2{margin:48px 0 8px;font-size:25px} h3{margin:0 0 6px;font-size:18px} h3.day{margin-top:26px;font-size:20px}
.lead{font-size:18px;max-width:760px;margin:0 0 12px} .q{color:#5B6B64;font-size:14px} a{color:#2F6F98} .crumb a{font-weight:700;text-decoration:none}
.page>p,.page>ol,.page>ul:not(.two){max-width:76ch} .flow{max-width:none!important;list-style:none;counter-reset:s;display:grid;grid-template-columns:repeat(5,1fr);gap:10px;padding:0;margin:22px 0}
.flow li{counter-increment:s;background:#fff;border-radius:12px;padding:14px;border-top:4px solid #2F6F98} .flow li:before{content:counter(s);font-weight:800;color:#2F6F98;font-size:20px;display:block}
.flow b,.flow span{display:block} .flow span{color:#5B6B64;font-size:14px}
.card,.panel{background:#fff;border-radius:12px;padding:18px 20px} .cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:14px 0} .card ul{margin:0;padding-left:18px} .card li{margin:0 0 8px} .card p{margin:0}
.tr{display:flex;gap:10px;align-items:flex-start;padding:6px 0} .tr input{width:18px;height:18px;margin:3px 0 0;flex:none} .trs{display:grid;grid-template-columns:1fr 1fr;gap:2px 26px;margin-top:10px}
select{max-width:100%} select,button.act{font:inherit;font-weight:600;padding:8px 12px;border-radius:8px;border:1px solid #8FA39A;background:#fff;color:#1F3B33} button.act{cursor:pointer}
.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:14px 0} .nums div{background:#fff;border-radius:12px;padding:16px 18px} .nums strong{display:block;font-size:34px;line-height:1.1}
table{border-collapse:collapse;width:100%;background:#fff;border-radius:12px;overflow:hidden;font-size:15px;margin:10px 0} th,td{padding:10px 14px;border-bottom:1px solid #DDE4E0;text-align:left;vertical-align:top}
th{font-size:13px;color:#5B6B64} .run td:first-child{white-space:nowrap;width:70px} .run td:last-child{width:32%} tr.rest td{color:#5B6B64;padding-top:6px;padding-bottom:6px}
.steps{padding-left:22px} .steps li{margin:0 0 8px} .eg{border-left:4px solid #F4C766;background:#FFF8E6;padding:14px 18px;border-radius:0 12px 12px 0;margin:16px 0} .eg p{margin:0 0 8px} .eg p:last-child{margin:0}
.area{font-size:15px;margin:18px 0 6px;color:#5B6B64;font-weight:700} details.d{background:#fff;border-radius:10px;margin:6px 0;padding:10px 14px} details.d summary{cursor:pointer} details.d p{margin:8px 0 0}
.hi{display:inline-block;background:#F9E3DD;color:#7E2B1A;border-radius:999px;padding:0 9px;font-size:13px;font-weight:700}
.two{columns:2;column-gap:30px;padding-left:18px;font-size:15px} .two li{break-inside:avoid;margin:0 0 5px}
fieldset{border:0;padding:0;margin:14px 0 0}legend{font-weight:700;padding:0}.only-print{display:none}
@media screen and (max-width:760px){.flow{gap:6px}.flow li{display:grid;grid-template-columns:28px 1fr;padding:10px 14px;border-top:0;border-left:4px solid #2F6F98}.flow li:before{grid-row:span 2}.flow,.cards,.nums,.trs{grid-template-columns:1fr}.two{columns:1}.run thead{display:none}.run td,.run td:last-child{display:block;width:auto;border:0;padding:4px 14px}.run tr{display:block;border-bottom:1px solid #DDE4E0;padding:8px 0}}
html[data-theme=dark] .card,html[data-theme=dark] .panel,html[data-theme=dark] .flow li,html[data-theme=dark] .nums div,html[data-theme=dark] table,html[data-theme=dark] details.d{background:#1A2320}
html[data-theme=dark] th,html[data-theme=dark] td,html[data-theme=dark] .run tr{border-color:#2C3833} html[data-theme=dark] .eg{background:#2A2618} html[data-theme=dark] .hi{background:#4A2219;color:#F6C9BD}
html[data-theme=dark] select,html[data-theme=dark] button.act{background:#24312C;color:#E4ECE8} html[data-theme=dark] .q,html[data-theme=dark] .flow span,html[data-theme=dark] th,html[data-theme=dark] .area,html[data-theme=dark] tr.rest td{color:#A9B8B1}
html[data-theme=dark] .flow li:before{color:#8CC4E6}
@media print{body,html[data-theme=dark] body{background:#fff;color:#000}.noprint,#themebtn{display:none!important}.only-print{display:block}.page{max-width:none;padding:0}details.d,tr{break-inside:avoid}h2{break-after:avoid}}
"""
JS = """
const $=i=>document.getElementById(i),boxes=[...document.querySelectorAll('.tr input')];
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const link=d=>{const a=el('a','',d.n+' '+d.name);a.href='explain/'+d.id+'.html';return a};
const on=()=>new Set(boxes.filter(b=>b.checked).map(b=>b.value));
const applies=(d,s)=>(d.if.all||[]).every(t=>s.has(t))&&(!(d.if.any||[]).length||d.if.any.some(t=>s.has(t)));
const hours=m=>{const h=Math.round(m/30)/2;return h+(h===1?' hour':' hours')};
function card(d){const x=el('details','d'),s=el('summary');s.append(el('b','',d.n+' '+d.name),document.createTextNode(' '));if(d.risk==='High')s.append(el('span','hi','High risk'));s.append(el('div','',d.a),el('div','q','Who decides? '+d.who[0]));
 x.append(s);if(d.b)x.append(el('p','',d.b));const f=el('p'),fa=link(d);fa.textContent='Read the full page';fa.setAttribute('aria-label','Read the full page on '+d.name);f.append(fa);x.append(el('p','q','Who does the work? '+d.who[1]));if(d.who[2])x.append(el('p','q','Who gives approval? '+d.who[2]));if(d.help.length)x.append(el('p','q','Who helps: '+d.help.join(', ')));x.append(f);return x}
function fill(id,list){const b=$(id);b.textContent='';let a='';for(const d of list){if(d.area!==a){a=d.area;b.append(el('h4','area',a))}b.append(card(d))}if(!list.length)b.append(el('p','q','None for this role.'))}
function draw(){const s=on(),mine=ITEMS.filter(d=>applies(d,s)),room=mine.filter(d=>d.tier==='room'),def=mine.filter(d=>d.tier==='default'),later=mine.filter(d=>d.tier==='later');
 $('nroom').textContent=room.length;$('ndef').textContent=def.length;$('nlater').textContent=later.length;
 const P=room.filter(d=>d.table==='product'),Q=room.filter(d=>d.table==='tech');
 $('fit').textContent=(s.size?'':'Nothing ticked yet, so this is what every group needs. ')+mine.length+' of '+ITEMS.length+' capabilities apply. At '+MIN+' minutes each, the product table has about '+hours(P.length*MIN)+' of deciding and the technology table about '+hours(Q.length*MIN)+'. The two days hold '+hours(CAP)+' at each table. '+(Math.max(P.length,Q.length)*MIN>CAP?'That is more than two days hold, so use the three-day plan below.':'With four people or fewer, use one table and the three-day plan below.');
 const sel=$('role'),keep=sel.value,names=[...new Set(room.concat(def).map(d=>d.role))].sort();sel.textContent='';sel.append(new Option('every role',''));names.forEach(r=>sel.append(new Option(r,r)));sel.value=names.includes(keep)?keep:'';
 const F=l=>sel.value?l.filter(d=>d.role===sel.value):l;fill('tp',F(P));fill('tt',F(Q));fill('ld',F(def));$('open').textContent='Open all';
 $('ticked').textContent=boxes.filter(b=>b.checked).map(b=>SHORT[b.value]).join(', ')||'none ticked';
 $('cp').textContent=F(P).length;$('ct').textContent=F(Q).length;
 for(const[id,list]of[['ll',later]]){const u=$(id);u.textContent='';for(const d of list){const i=el('li');i.append(link(d),el('span','q',' '+d.role));u.append(i)}}
 const own={},wit={};for(const d of room){own[d.role]=(own[d.role]||0)+1;for(const w of d.with)wit[w]=(wit[w]||0)+1}
 const w=$('who');w.textContent='';for(const[r,n]of Object.entries(own).sort((a,b)=>b[1]-a[1])){const t=el('tr');t.append(el('td','',r),el('td','',String(n)),el('td','',(room.find(d=>d.role===r).table==='tech')?'Technology':'Product'));w.append(t)}
 $('call').textContent=Object.entries(wit).filter(([r])=>!own[r]).sort((a,b)=>b[1]-a[1]).map(([r,n])=>r+' ('+n+')').join(', ')+'.';
 const ids=new Set(room.concat(def).map(d=>d.id)),by=Object.fromEntries(ITEMS.map(d=>[d.id,d])),t=$('pairs');t.textContent='';let n=0;
 for(const p of PAIRS){if(!ids.has(p.a)||!ids.has(p.b))continue;n++;const r=el('tr'),c=el('td');c.append(link(by[p.a]),el('br'),link(by[p.b]));r.append(c,el('td','',p.question),el('td','',p.clash));t.append(r)}
 $('np').textContent=n;
 const m=Object.entries(PRESETS).find(([k,v])=>Object.keys(v).filter(x=>v[x]).length===s.size&&[...s].every(x=>v[x]));$('preset').value=m?m[0]:'';
 try{history.replaceState(null,'',s.size?'#group='+[...s].join(','):location.pathname+location.search)}catch(e){}}
boxes.forEach(b=>b.addEventListener('change',draw));$('role').addEventListener('change',draw);
$('preset').addEventListener('change',e=>{const v=PRESETS[e.target.value]||{};boxes.forEach(b=>b.checked=!!v[b.value]);draw()});
$('open').addEventListener('click',()=>{const d=[...document.querySelectorAll('details.d')],o=d.some(x=>!x.open);d.forEach(x=>x.open=o);$('open').textContent=o?'Close all':'Open all'});
try{const m=location.hash.match(/^#group=(.*)$/);if(m){const v=m[1].split(',');boxes.forEach(b=>b.checked=v.includes(b.value))}}catch(e){}
draw();
"""
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The design workshop: Digital Operating Kit</title>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><div class="page">
<h1>The design workshop</h1>
<p class="lead">Two days in which a group decides how it will build, run and look after its digital products. It leaves with its first operating model: the decisions written down, the gaps in view, and a person and a date for the first ten fixes.</p>
<p><a href="model-sample.html">See an example</a>, from a fictional company.</p>
<ol class="flow">{flow}</ol>
<p>It works for a new group and for one that has been running for years. A new group decides ahead of time. An older one finds out which decisions it never made.</p>
<p>A <b>capability</b> is something a group has to be able to do, such as restore a backup. The <b>Digital Operating Kit</b> is this guide, the <a href="index.html">map</a> of {len(items)} capabilities with a page for each, and a sheet where the group writes its answers.</p>
<p>A <b>product</b> is one built thing that someone uses, such as a booking app or a staff scheduling tool. A <b>service</b> is everything that works together so that someone gets something done: products, people, steps and suppliers. Renewing a permit is a service, and the permits website is one product inside it. Both can be for your own staff or for people outside.</p>

<h2 id="group">1. Describe your group</h2>
<p>The lists on this page change to fit your answers.</p>
<div class="panel noprint"><label for="preset"><b>Start from a common kind of group:</b></label> <select id="preset"><option value="">Choose, or tick below</option>{presets}</select><fieldset><legend>Tick what is true:</legend><div class="trs">{traits}</div></fieldset></div>
<p class="only-print"><b>Fitted to a group with these answers:</b> <span id="ticked"></span></p>
<div class="nums" aria-live="polite"><div><strong id="nroom"></strong>to decide in the room: high risk if missing, or many others build on them</div><div><strong id="ndef"></strong>where the usual default stands unless someone objects</div><div><strong id="nlater"></strong>left for later, on purpose</div></div>
<p id="fit"></p>

<h2 id="who-h">2. Who needs to be there</h2>
<p>Each decision names who decides. That is one role, or the team with one role leading it. A role is not a job: one person can hold several. The card also says who does the work afterward and, on a few, who gives approval. An approver can stop a choice but does not pick the answer, so bring them in before it is final. See <a href="roles.html">what each role does</a>. In a small company, the technology executive is usually the founder or the head of technology.</p>
<p><b>If nobody holds a role,</b> that is the first gap you have found. Name a stand-in before the workshop, someone who knows the subject. If the role has more than ten decisions, share them between two people. The lead answers only if nobody else can.</p>
<table><thead><tr><th>Role</th><th>Decisions they make</th><th>Table</th></tr></thead><tbody id="who"></tbody></table>
<p><b>On call for part of it,</b> with the number of decisions they do the work for, approve or help with: <span id="call"></span></p>
<p><b>The executive sponsor</b> opens day 1 and comes back for the last hour of day 2.</p>

<h2 id="before">3. Before the workshop</h2>
<div class="cards">{before}</div>
<p><b>Who should run it?</b> This guide is written for the group's own lead, with a timekeeper from outside the group. The lead has to live with the answers, so the lead should own them. The tradeoff: a lead can steer the room without meaning to. Bring in an outside facilitator if the group is in conflict, or if the lead is also the most senior person there.</p>

<h2 id="days">4. The days</h2>
{days}
<p><b>Only one table, or more decisions than two days hold?</b> Take three days. Day 1 runs as written. On day 2, keep deciding: until about noon with two tables, or about 2:00 with one. Then settle parked decisions, the usual defaults and anything left. Day 3 starts at "Do the choices fit together?" and follows day 2 from there.</p>

<h2 id="one">5. How to make one decision</h2>
<ol class="steps">
<li>The owner reads their draft aloud. If there is no draft, read the usual default.</li>
<li>Ask: "Who would do something different, and why?" If nobody would, it is decided.</li>
<li>If someone would, talk for up to ten minutes. Then the owner decides or parks it.</li>
<li>Type three things into the sheet before moving on: our decision, who decided, and the date.</li>
</ol>
<p>A good answer is one a new person could follow without asking. It says who, what and when.</p>
<div class="eg"><p><b>An example from Larkway, a fictional ride-hailing app.</b> The question was {link('C085', 'support hours')}.</p>
<p><b>Too vague:</b> "We provide good support for business customers."</p>
<p><b>Good:</b> "For business bookings, someone is on call on weekdays from 3am to midnight. Weekends are covered only when agreed ahead. The invoice portal is covered on weekdays from 8am to 6pm."</p>
<p><b>What it changed:</b> on day 2 the group put this beside its answer on {link('C057', 'releases')}. A release late on a Friday would have nobody to fix it over the weekend. So they wrote a second line: a release of business bookings on a Friday is checked again that evening, while someone is still on call.</p></div>
<h3>When it gets stuck</h3>
<table><tbody><tr><th scope="col">What happens</th><th scope="col">What to do</th></tr>{stuck}</tbody></table>

<h2 id="list">6. What to decide in the room</h2>
<p>Open a line to see the usual default and the tradeoff. Printing keeps closed lines short, so open what you want on paper. <span class="noprint"><label for="role">Show</label> <select id="role"><option value="">every role</option></select></span> <button class="act noprint" id="open" type="button">Open all</button> <button class="act noprint" type="button" onclick="print()">Print</button></p>
<h3 class="day">Product table: <span id="cp"></span> decisions</h3><div id="tp"></div>
<h3 class="day">Technology table: <span id="ct"></span> decisions</h3><div id="tt"></div>

<h2 id="defaults">7. Where the usual default stands</h2>
<p>These are needed before a first launch, but a poor choice does less harm. Everyone reads them after day 1 and marks at most one. Afterward, each owner writes the choice into the sheet.</p>
<div id="ld"></div>

<h2 id="fits">8. Do your choices fit together?</h2>
<p>Each pair below can be sensible alone and still clash. Read both answers, then ask the question. There are <span id="np"></span> for your group.</p>
<table><thead><tr><th>Read these two answers</th><th>Then ask</th><th>It is a clash if</th></tr></thead><tbody id="pairs"></tbody></table>

<h2 id="after">9. After the workshop</h2>
<div class="cards">{after}</div>

<h2 id="later">10. Left for later</h2>
<p>These apply to your group and can wait. Leave them blank in the sheet, so everyone can see they are open. Take a few at each three-month review.</p>
<ul class="two" id="ll"></ul>
</div>
<script>const ITEMS={js(DATA)},PAIRS={js(PAIR)},PRESETS={js({p['id']: p['traits'] for p in T['presets']})},SHORT={js({t['id']: t['short'] for t in T['traits']})},MIN={MINUTES},CAP={DAY1 + DAY2};{JS}</script>
</body></html>"""
(ROOT / 'site/workshop.html').write_text(page)
print('workshop page:', ', '.join(f'{n} {sum(applies(d, on) and tier(d) == "room" for d in items)}' for n, on in groups.items()))
