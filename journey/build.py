"""Render site/journey.html from journey.py and write data/journey-index.json (display number -> step ids).
Run scripts/build_all.py rather than this file directly."""
import json, html, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import types
J = types.ModuleType('journey')            # read the source every time; a cached copy can go stale after an edit
exec(compile((ROOT / 'journey/journey.py').read_text(), 'journey.py', 'exec'), J.__dict__)

E = html.escape
INV = json.load(open(ROOT / 'data/inventory.json'))
NAME = {r['NID']: r['Capability'] for r in INV}
AREA = {r['NID']: r['Area'] for r in INV}
AREAS = ['Product', 'Design and research', 'Engineering', 'Delivery pipeline', 'Cloud platform', 'Operations and SRE',
         'Security and compliance', 'Data', 'Running the team', 'Organization and public duties', 'AI-native building',
         'AI in the product', 'Quality', 'Data engineering and platform']
TINTS = ["#E2EFF6", "#FBEFD6", "#ECE8F5", "#E2F0E3", "#F1EEE6"]
ZONE_TINT = [0, 1, 2, 3, 4, 3, 4, 1, 0, 3, 2, 1, 4, 3]
TINT = {a: TINTS[ZONE_TINT[i]] for i, a in enumerate(AREAS)}

# Steps reference items by permanent ID. Resolve to current display numbers.
IDS = json.load(open(ROOT / 'data/ids.json'))
bad = []
for c in J.CHAPTERS:
    for s in c['steps']:
        out = []
        for cid, how in s['items']:
            rec = IDS.get(cid)
            if not rec or rec['status'] != 'active':
                bad.append(f"{s['id']}: {cid} is {rec['status'] if rec else 'unknown'}"
                           + (f" (replaced by {', '.join(rec['replaced_by'])})" if rec and rec['replaced_by'] else ''))
                continue
            prev = next((i for i, (n, _) in enumerate(out) if n == rec['number']), None)
            if prev is None:
                out.append((rec['number'], how))
            else:
                out[prev] = (rec['number'], out[prev][1] + ' ' + how)
        s['items'] = out
assert not bad, 'Journey steps point at items that are not active. Run scripts/lifecycle.py or edit journey/journey.py:\n  ' + '\n  '.join(bad)

# number steps and build index
idx, stepno, n = {}, {}, 0
for c in J.CHAPTERS:
    for s in c['steps']:
        n += 1
        stepno[s['id']] = n
        for nid, _ in s['items']:
            idx.setdefault(nid, [])
            if s['id'] not in idx[nid]:
                idx[nid].append(s['id'])
# Items that do not apply to the journey's group (by its traits) are exempt and listed separately.
sys.path.insert(0, str(ROOT))
from lib.items import applies
PROFD = json.load(open(ROOT / 'data/fit.json'))
JT = set(J.TRAITS)   # the traits of the story's group, set in journey.py
NOTHERE = [k for k in NAME if k not in idx and not applies(PROFD['item_fit'].get(k), JT)]
missing = [k for k in NAME if k not in idx and k not in NOTHERE]
unknown = [k for k in idx if k not in NAME]
assert not missing and not unknown, (missing, unknown)
json.dump({k: [{"id": s, "n": stepno[s]} for s in v] for k, v in idx.items()},
          open(ROOT / 'data/journey-index.json', 'w'), indent=1)

PID = {r['NID']: r['ID'] for r in INV}


def link(nid):
    return f'explain/{PID[nid]}.html'


# ---- journey map: steps run left to right, lanes run across ----
def people(s):
    return J.WHO[s['id']]

cols = []          # one per step
bands = []         # chapter spans
col = 0
for ci, c in enumerate(J.CHAPTERS):
    start = col + 1
    for s in c['steps']:
        col += 1
        cols.append((ci, c, s))
    bands.append((ci, c, start, col))
NC = len(cols)
COLW = 300

grid = []
for ci, c, a, b in bands:
    tint = TINTS[ci % len(TINTS)]
    grid.append(f'<div class="band t{ci % len(TINTS)}" id="{c["id"]}" style="grid-column:{a + 1}/{b + 2};--tint:{tint}">'
                f'<span class="bn">{ci + 1}</span><span class="bt">{E(c["title"])}</span><span class="bw">{E(c["when"])}</span>'
                f'<p>{E(c["intro"])}</p></div>')
for i, (ci, c, s) in enumerate(cols):
    x = i + 2
    nn = stepno[s['id']]
    tint = TINTS[ci % len(TINTS)]
    grid.append(f'<div class="cell head{" last" if i == NC - 1 else ""}" style="grid-column:{x};--tint:{tint}" id="{s["id"]}" data-step="{s["id"]}">'
                f'<span class="dot">{nn}</span><h3>{E(s["title"])}</h3></div>')
    grid.append(f'<div class="cell story" style="grid-column:{x}" data-step="{s["id"]}">' + ''.join(f'<p>{E(p)}</p>' for p in s['story']) + '</div>')
    grid.append(f'<div class="cell who" style="grid-column:{x}" data-step="{s["id"]}">' + ''.join(f'<span>{E(p)}</span>' for p in people(s)) + '</div>')
    chips = []
    for nid, how in s['items']:
        others = [stepno[o] for o in idx[nid] if o != s['id']]
        also = (' Also in step ' + ', '.join(map(str, others)) + '.') if others else ''
        chips.append(f'<li data-q="{E((nid + " " + NAME[nid] + " " + AREA[nid]).lower())}">'
                     f'<button type="button" class="chip" style="background:{TINT[AREA[nid]]}" aria-expanded="false">'
                     f'<b>{nid}</b> {E(NAME[nid])}</button>'
                     f'<div class="how">{E(how)}{E(also)} <a href="{link(nid)}">Explainer</a></div></li>')
    grid.append(f'<div class="cell items" style="grid-column:{x}" data-step="{s["id"]}"><div class="cnt">{len(s["items"])} items</div><ul>{"".join(chips)}</ul></div>')

lanes = [("Chapter", 1), ("Step", 2), ("What happens", 3), ("Who's involved", 4), ("Items in play", 5)]
lane_labels = ''.join(f'<div class="lane" style="grid-row:{r}">{E(t)}</div>' for t, r in lanes)

ix = []
for a in AREAS:
    lis = ''.join(f'<li><a href="{link(r["NID"])}"><b>{r["NID"]}</b> {E(r["Capability"])}</a> '
                  + ' '.join(f'<a class="sref" href="#{s}" data-go="{s}">{stepno[s]}</a>' for s in idx[r['NID']]) + '</li>'
                  for r in INV if r['Area'] == a and r['NID'] in idx)
    ix.append(f'<div class="iarea" style="border-top:6px solid {TINT[a]}"><h4>{E(a)}</h4><ul>{lis}</ul></div>')

cast = ''.join(f'<div class="who1"><b>{E(n)}</b><span>{E(r)}</span><small>{E(d)}</small></div>' for n, r, d in J.CAST)
F = J.FEATURE
nsteps = len(stepno)
navs = ''.join(f'<button type="button" data-go="{c["id"]}"><b>{ci + 1}</b> {E(c["title"])}</button>' for ci, c in enumerate(J.CHAPTERS))

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(F['name'])}: one feature through the capability map</title>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{--ink:#1F3B33;--quiet:#4F6159;--line:#CBD5D0;--bg:#EEF1EF;--card:#fff;--link:#2F6F98;--soft:#F6F8F7}}
html[data-theme=dark]{{--ink:#E4ECE8;--quiet:#A9B8B1;--line:#33413B;--bg:#0F1513;--card:#1A2320;--link:#8CC4E6;--soft:#151D1A}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);font-family:'Public Sans',system-ui,sans-serif;color:var(--ink);line-height:1.5}}
a{{color:var(--link)}}
.top{{max-width:1180px;margin:0 auto;padding:26px 20px 6px}}
.back{{font-size:14px;font-weight:700;text-decoration:none}}
h1{{font-size:36px;line-height:1.15;margin:10px 0 8px;font-weight:800}} h1 em{{font-style:normal;color:#3F8FBF}}
.lede{{font-size:18px;max-width:820px;margin:0 0 8px}}
.note{{font-size:14px;color:var(--quiet);margin:0 0 18px}}
.about{{margin:6px 0 14px}} .about summary{{cursor:pointer;font-weight:700;padding:8px 0}}
.trio{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:0 0 14px}}
.trio div{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-size:14.5px}}
.trio b{{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--quiet);margin-bottom:4px}}
.trio .ai{{background:#FFF8E6;color:#1F3B33}} html[data-theme=dark] .trio .ai{{background:#3A3322;color:var(--ink)}}
.cast{{display:grid;grid-template-columns:repeat(8,1fr);gap:8px;margin:0 0 16px}}
.who1{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 10px;display:flex;flex-direction:column;font-size:13.5px}}
.who1 span{{font-weight:600;color:var(--quiet);font-size:12.5px}} .who1 small{{color:var(--quiet);font-size:12px;margin-top:2px}}
.bar{{position:sticky;top:0;z-index:6;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 20px}}
.bar .row{{max-width:1180px;margin:0 auto;display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.bar input[type=search]{{flex:1;min-width:220px;font:inherit;font-size:14.5px;padding:7px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}}
.bar .count{{font-size:13px;color:var(--quiet)}}
.bar label{{font-size:13.5px;font-weight:600;display:flex;gap:6px;align-items:center;cursor:pointer}}
.chapnav{{max-width:1180px;margin:8px auto 0;display:flex;gap:6px;overflow-x:auto;padding-bottom:2px}}
.chapnav button{{flex:none;font:inherit;font-size:12.5px;font-weight:600;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:4px 10px;cursor:pointer}}
.chapnav button b{{display:inline-block;min-width:18px;height:18px;line-height:18px;border-radius:50%;background:var(--ink);color:var(--bg);font-size:11px;text-align:center;margin-right:4px}}
.chapnav button:hover{{border-color:#3F8FBF}}
.mapwrap{{overflow-x:auto;padding:14px 20px 18px 0;scroll-behavior:smooth;scroll-margin-top:112px}}
.map{{display:grid;grid-template-columns:140px repeat({NC},{COLW}px);grid-template-rows:auto auto auto auto auto;column-gap:10px;row-gap:8px;width:max-content;position:relative}}
.lane{{grid-column:1;position:sticky;left:0;z-index:3;background:var(--bg);font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--quiet);padding:8px 8px 0 20px;margin:-4px 0;border-right:2px solid var(--line)}}
.band{{grid-row:1;background:var(--tint);color:#1F3B33;border-radius:12px;padding:10px 14px;display:grid;grid-template-columns:auto auto 1fr;gap:4px 10px;align-items:baseline}}
.band .bn{{grid-row:span 2;width:30px;height:30px;border-radius:50%;background:#1F3B33;color:#fff;font-weight:800;display:flex;align-items:center;justify-content:center;font-size:15px}}
.band .bt{{font-size:18px;font-weight:800}} .band .bw{{font-size:13px;font-weight:600;color:#4F6159;justify-self:end}}
.band p{{grid-column:2/4;margin:0;font-size:13.5px;max-width:{COLW*2}px}}
html[data-theme=dark] .band{{color:#E4ECE8}} html[data-theme=dark] .band .bw{{color:#A9B8B1}} html[data-theme=dark] .band .bn{{background:#E4ECE8;color:#121816}}
html[data-theme=dark] .t0{{background:#1D3240}} html[data-theme=dark] .t1{{background:#3A3020}} html[data-theme=dark] .t2{{background:#2B2740}} html[data-theme=dark] .t3{{background:#1D3324}} html[data-theme=dark] .t4{{background:#2F2C25}}
.cell{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;scroll-margin-left:140px}}
.head{{grid-row:2;position:relative;border-top:5px solid var(--tint)}}
.head:after{{content:"";position:absolute;right:-12px;top:22px;width:14px;border-top:3px solid var(--ink);z-index:1}}
.head.last:after{{display:none}}
.dot{{display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:50%;background:var(--ink);color:var(--bg);font-weight:800;font-size:13px;margin-right:6px;vertical-align:middle}}
.head h3{{display:inline;font-size:15.5px;line-height:1.3;margin:0;vertical-align:middle}}
.story{{grid-row:3;font-size:13.5px}} .story p{{margin:0 0 8px}} .story p:last-child{{margin:0}}
.who{{grid-row:4;display:flex;flex-wrap:wrap;gap:5px;align-content:flex-start;background:var(--soft)}}
.who span{{font-size:12px;font-weight:700;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:2px 8px}}
.items{{grid-row:5;background:var(--soft)}} .items .cnt{{font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--quiet);margin-bottom:6px}}
.items ul{{list-style:none;margin:0;padding:0;display:grid;gap:5px}}
.chip{{width:100%;text-align:left;font:inherit;font-size:13px;font-weight:600;color:#1F3B33;border:0;border-radius:7px;padding:5px 8px;cursor:pointer}}
.chip b{{font-weight:800;margin-right:3px}} .chip:hover{{outline:2px solid #3F8FBF}} .chip:focus-visible{{outline:3px solid #3F8FBF}}
.how{{display:none;font-size:13px;padding:5px 8px 3px;line-height:1.45}}
li.open .how,.showall .how{{display:block}} li.open .chip{{outline:2px solid #3F8FBF}}
li.hit .chip{{box-shadow:0 0 0 3px #E3B23C}}
.dim{{opacity:.28}}
.flash{{outline:3px solid #3F8FBF;outline-offset:2px}}
.hint{{max-width:1180px;margin:0 auto;padding:0 20px;font-size:13px;color:var(--quiet)}}
.index{{max-width:1180px;margin:26px auto 0;padding:0 20px}} .index h2{{margin:0 0 4px;font-size:24px}}
.igrid{{columns:3 280px;column-gap:16px;margin-top:12px}}
.iarea{{break-inside:avoid;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:0 0 14px}}
.iarea h4{{margin:4px 0 6px;font-size:15px}} .iarea ul{{list-style:none;margin:0;padding:0;font-size:13.5px}} .iarea li{{margin:3px 0}}
.iarea li > a:first-child{{color:var(--ink);text-decoration:none}} .iarea li > a:first-child:hover{{text-decoration:underline}}
a.sref{{display:inline-block;min-width:22px;text-align:center;border-radius:999px;background:var(--ink);color:var(--bg);font-size:11.5px;font-weight:800;text-decoration:none;padding:0 6px;margin-left:2px}}
.foot{{max-width:1180px;margin:20px auto 60px;padding:0 20px;font-size:13px;color:var(--quiet)}}
@media (max-width:900px){{.cast{{grid-template-columns:repeat(4,1fr)}} .trio{{grid-template-columns:1fr}} h1{{font-size:28px}}}}
@media (max-width:600px){{.map{{grid-template-columns:6px repeat({NC},270px)}} .lane{{visibility:hidden;padding:0;width:6px;overflow:hidden;height:0}} .cell{{scroll-margin-left:16px}} .cast{{grid-template-columns:1fr 1fr}}}}
</style></head><body>
<div class="top">
<h1>One feature, {len(NAME) - len(NOTHERE)} decisions: {E(F['name'].lower())}</h1>
<p class="lede">{E(F['pitch'])}</p>
<details class="about"><summary>About this example and the people in it</summary>
<p class="note">A worked example set in {E(F['setting'])} It shows where each item on the capability map turns up in real work. The company, people and numbers are made up; vendors are common examples, not recommendations. {nsteps} steps in {len(J.CHAPTERS)} chapters, read left to right; every item that applies to this kind of group appears at least once. {len(NOTHERE)} items apply only to other kinds of group and are listed under the index.</p>
<div class="trio"><div><b>{E(F['moment_title'])}</b>{E(F['moment'])}</div>
<div><b>Why build it</b>{E(F['why'])}</div><div class="ai"><b>The AI part</b>{E(F['ai'])}</div></div>
<div class="cast">{cast}</div></details>
</div>
<div class="bar"><div class="row"><input id="q" type="search" placeholder="Find an item, such as 4.5 or rollback" aria-label="Find an item in the journey">
<span class="count" id="count">{nsteps} steps</span><label><input type="checkbox" id="all"> Show how every item fits</label><a href="#index" style="font-size:13.5px;font-weight:700">Index</a></div>
<div class="chapnav" aria-label="Chapters">{navs}</div></div>
<div class="mapwrap" id="mw"><div class="map" id="map">{lane_labels}{''.join(grid)}</div></div>
<p class="hint">Scroll sideways to follow the journey. Select an item to see how it shows up in that step; the explainer link opens the full page.</p>
<section class="index" id="index"><h2>Every item and where it appears</h2><p>Grouped by area, as on the map. The dark numbers jump to the step; the item name opens its explainer.</p><div class="igrid">{''.join(ix)}</div><h3>Not in this example</h3><p>These items do not apply to this kind of group: {', '.join(f'<a href="explain/{PID[k]}.html">{k} {E(NAME[k])}</a>' for k in NOTHERE)}.</p></section>
<p class="foot">Part of the Digital Operating Kit. {E(F['name'])} and the company in it are fictional and illustrative; tool and vendor names are common choices, not recommendations.</p>
<script>
const mw=document.getElementById('mw'),map=document.getElementById('map');
function go(id){{const el=document.getElementById(id);if(!el)return;
  const x=el.offsetLeft-150;mw.scrollTo({{left:Math.max(0,x),behavior:'smooth'}});
  mw.scrollIntoView({{block:'start',behavior:'smooth'}});
  if(el.classList.contains('head')){{el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),1600);}}
  history.replaceState(null,'','#'+id);}}
document.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',e=>{{e.preventDefault();go(b.dataset.go);}}));
map.addEventListener('click',e=>{{const c=e.target.closest('.chip');if(!c)return;const li=c.parentElement;const o=li.classList.toggle('open');c.setAttribute('aria-expanded',o);}});
document.getElementById('all').addEventListener('change',e=>map.classList.toggle('showall',e.target.checked));
const q=document.getElementById('q'),cnt=document.getElementById('count');
q.addEventListener('input',()=>{{const v=q.value.trim().toLowerCase();const hitSteps=new Set();
  map.querySelectorAll('.items li').forEach(li=>{{const d=li.dataset.q;
    const m=v&&(/^\\d+(\\.\\d*)?$/.test(v)?(d.startsWith(v+' ')||(v.endsWith('.')&&d.startsWith(v))):d.includes(v));
    li.classList.toggle('hit',!!m);if(m)hitSteps.add(li.closest('.cell').dataset.step);}});
  map.querySelectorAll('.cell').forEach(c=>c.classList.toggle('dim',!!v&&!hitSteps.has(c.dataset.step)));
  cnt.textContent=v?(hitSteps.size+' step'+(hitSteps.size==1?'':'s')+' match'):'{nsteps} steps';
  if(v&&hitSteps.size){{const first=[...map.querySelectorAll('.head')].find(h=>hitSteps.has(h.dataset.step));if(first)mw.scrollTo({{left:Math.max(0,first.offsetLeft-150),behavior:'smooth'}});}}}});
if(location.hash)setTimeout(()=>go(location.hash.slice(1)),150);
</script></body></html>"""
(ROOT / 'site/journey.html').write_text(page)
print('steps', nsteps, 'items', len(idx))

import sys as _s; _s.path.insert(0, str(ROOT / "theme")); import apply as _theme; _theme.run()
