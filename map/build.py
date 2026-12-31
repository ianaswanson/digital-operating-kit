"""The capability map (site/index.html): every item, shown on a picture of the whole organization
or arranged by path, team, subject or who decides, with one search box,
two panels (team type, filters) and a detail panel. The page is built arranged by subject; map.js moves the rows. Layout is plain HTML so it fits any screen; colors come from the tokens in theme/theme.css."""
import html, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'theme'))


def load(name):
    p = ROOT / 'data' / name
    return json.load(open(p)) if p.exists() else {}


F, RISK, C, PROFD = load('inventory.json'), load('risk.json'), load('cards.json'), load('fit.json')
IROLES, LENS, PRAC, JIDX = load('item-roles.json'), load('lens.json'), load('practice.json'), load('journey-index.json')
from lib.items import load_roles, role_id, role_text, by_id, AREAS, STEPS, LOOP, SERVE, ROWS, TEAMS, IMPORTANCE
ROLEDEF, ITEMS = load_roles(), by_id()
# The same eight steps in the words of four well-known models: [word, how many steps it covers]. An empty word is a step the model leaves out.
WORDS = {
    'devops': ['DevOps', [['Plan', 3], ['Code, build', 1], ['Test', 1], ['Release, deploy', 1], ['Operate', 1], ['Monitor', 1]],
               'DevOps is about one change going round quickly. It has one word, plan, for the first three steps, and seven for the last five.'],
    'sdlc': ['SDLC', [['Formation', 1], ['Requirements', 1], ['Design', 1], ['Construct', 1], ['Test', 1], ['Release', 1], ['Post implementation', 2]],
             'SDLC, the software development life cycle, is about one project from start to handover. It matches the path almost step for step, but is usually drawn running once instead of looping.'],
    'pdp': ['Product development', [['Framing', 1], ['Insights, focus', 1], ['Ideation, prototype, plan', 1], ['Deliver', 3], ['', 1], ['Evaluate', 1]],
            'Product development is about one idea. It has six words for the first three steps, one word, deliver, for the next three, and nothing for running the service.'],
    'dd': ['Double Diamond', [['Discover, define', 2], ['Develop', 1], ['Deliver', 3], ['', 2]],
           'The Double Diamond is a design and research model. It learns about people first, then chooses which problem to solve, and it stops at delivery.']}
for w in WORDS.values():
    assert sum(n for _, n in w[1]) == len(STEPS), w[0] + ' must cover every step'
TINT = [0, 1, 2, 3, 4, 3, 4, 1, 0, 3, 2, 1, 4, 3]
esc = lambda s: html.escape(str(s), quote=True)
# under the heading "Team type" the workshop's prefix is noise: "Software group: many products" reads "Many products"
team = lambda s: s.removeprefix('Software group: ')[:1].upper() + s.removeprefix('Software group: ')[1:]

data, areas = {}, []
for i, a in enumerate(AREAS):
    items = [r for r in F if r['Area'] == a]
    rows = []
    for r in items:
        nid, pid = r['NID'], r['ID']
        c, ir, L = C.get(nid, {}), IROLES[nid], LENS.get(nid, {})
        who = [ir['decides'], ir['does'], ir['approves']]
        it = ITEMS[pid]
        data[pid] = {"nid": nid, "name": r['Capability'], "area": a, "step": it['step'], "team": [ROLEDEF[role_id(ir[k])]['team'] for k in ('does', 'decides')],
                     "deps": it['practice']['depends_on'], "story": c.get('story', ''),
                     "desc": c.get('description', r['What it means']), "tools": c.get('common', c.get('examples', [])),
                     "oss": c.get('open_source'), "decision": c.get('decision', ''), "risk": RISK[nid]['risk'], "imp": it['importance'],
                     "steps": [[x["n"], x["id"]] for x in JIDX.get(nid, [])], "lens": L, "fit": PROFD['item_fit'].get(nid, {}),
                     "anti": PRAC.get(nid, {}).get('anti_patterns', []), "ask": PRAC.get(nid, {}).get('key_questions', []),
                     "who": [role_text(v, ROLEDEF) for v in who], "note": ir.get('note', ''), "lead": [role_id(v) for v in who if v], "ww": ir['works_with']}
        rows.append(f'<li><button type="button" class="it" id="i-{pid}" data-id="{pid}"><span class="box"></span><span class="no">{nid}</span>'
                    f'<span class="nm">{esc(r["Capability"])}</span>'
                    '<span class="sr more"></span><span class="sr hands"></span></button></li>')
    areas.append(f'<section class="area t{TINT[i]}" id="area-{i + 1}"><h2><button type="button" class="ah" aria-expanded="true"><span class="an">{i + 1}</span>'
                 f'<span class="at">{esc(a)}</span><span class="ac" data-all="{len(items)} items">{len(items)} items</span></button></h2><ul>{"".join(rows)}</ul></section>')

from lib.items import LENS as LV
MEANS = {'Software': 'Born in software development.', 'General practice': 'Born in general management.', 'Government': 'Born in public-sector law and duty.',
         'Any team': 'Every team in the organization could use it.', 'Technical teams': 'IT, data and other technical teams could use it.', 'Software only': 'Only people building software need it.',
         'Stays in software': 'Only makes sense when building software. Example: feature flags.',
         'Practice travels': 'A habit that helps other work too. Example: blameless postmortems.',
         'As code: reviewed text': 'Keep it as text, changed by reviewed edits with full history. Example: the team handbook.',
         'As code: machine-enforced': 'Write it as rules a machine checks. Example: records retention.',
         'Human work': 'Judgment and relationships. Example: executive sponsor.'}


def radios(key, legend, vals):
    n = lambda v: sum(x.get(key) == v for x in LENS.values())
    return (f'<fieldset><legend>{legend}</legend><label class="opt"><input type="radio" name="{key}" value="" checked><span><b>Any</b></span></label>'
            + ''.join(f'<label class="opt"><input type="radio" name="{key}" value="{esc(v)}"><span><b>{esc(v)}</b> <i>{n(v)}</i><small>{esc(MEANS.get(v, ""))}</small></span></label>' for v in vals) + '</fieldset>')


FIELDS = {
    '%N%': len(F), '%A%': len(AREAS), '%AREAS%': ''.join(areas),
    '%PRESETS%': ''.join(f'<label class="opt"><input type="radio" name="preset" value="{p["id"]}"><span><b>{esc(team(p["name"]))}</b></span></label>' for p in PROFD['presets']),
    '%TRAITS%': ''.join(f'<label class="opt"><input type="checkbox" name="trait" value="{t["id"]}"><span>{esc(t["question"])}</span></label>' for t in PROFD['traits']),
    '%ROLES%': ''.join(f'<option value="{k}">{esc(r["name"])}</option>' for k, r in ROLEDEF.items()),
    '%LENS%': radios('comes_from', 'Where it comes from', LV['comes_from']) + radios('reach', 'Who else could use it', LV['reach']) + radios('travels', 'How it carries over to other work', LV['travels']),
}
js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
many = lambda v: sum(d['imp'] == v for d in data.values())
FIELDS['%IMPORTANCE%'] = ''.join(f'<label class="opt"><input type="checkbox" name="imp" value="{k}"><span><b>{k}</b> <i>{many(k)}</i><small>{esc(v)}</small></span></label>' for k, v in IMPORTANCE.items())
FIELDS['%WORDS%'] = ''.join(f'<option value="{k}">{esc(w[0])}</option>' for k, w in WORDS.items())
FIELDS['%DATA%'] = js({'items': data, 'areas': AREAS, 'steps': list(STEPS.items()), 'loop': {k: ss for k, (_, ss) in LOOP.items()}, 'beside': [['The people you serve', list(SERVE)], *([k, list(v)] for k, v in ROWS.items())], 'teams': TEAMS, 'words': WORDS, 'importance': IMPORTANCE, 'roles': {k: r['name'] for k, r in ROLEDEF.items()}, 'traits': {t['id']: t['short'] for t in PROFD['traits']},
                       'presets': {p['id']: {'name': team(p['name']), 'traits': [t for t, v in p['traits'].items() if v]} for p in PROFD['presets']}})
# the picture the map opens on: two loops, then three rows. map.js fills in the counts and shows what is in the picked box
ARROW = '<svg viewBox="0 0 24 24"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
arrow = lambda c='': f'<span class="ar {c}" aria-hidden="true">{ARROW}</span>'
pbox = lambda k, sub: f'<button type="button" class="pb" data-box="{esc(k)}"><b>{esc(k)}</b><i></i><small>{esc(sub)}</small></button>'


def loop(boxes):
    a, b, c, d = (pbox(k, v) for k, v in boxes)      # clockwise from the top left
    return f'<div class="loop">{a}{arrow()}{b}{arrow("up")}<span></span>{arrow("down")}{d}{arrow("back")}{c}</div>'


FIELDS['%PICTURE%'] = (f'<div class="loops"><section class="pg offer"><h2>Your product or service <button type="button" class="go" id="topath">See steps</button></h2>{loop([(k, v[0]) for k, v in LOOP.items()])}</section>'
                       f'<div class="both">{arrow("out")}{arrow("back")}</div><section class="pg serve"><h2>The people you serve</h2>{loop(SERVE.items())}</section></div>'
                       + ''.join(f'<section class="pg line"><h2>{esc(k)}</h2><div class="three">{"".join(pbox(*g) for g in v.items())}</div></section>' for k, v in ROWS.items()))
page = (ROOT / 'map/map.html').read_text()
page = page.replace('/*%CSS%*/', (ROOT / 'map/map.css').read_text()).replace('/*%JS%*/', (ROOT / 'map/map.js').read_text())
for k, v in FIELDS.items():
    page = page.replace(k, str(v))
(ROOT / 'site/index.html').write_text(page)
print('map', len(data), 'items', len(areas), 'areas', sum(d['step'] in STEPS for d in data.values()), 'on the path')

import apply as _theme; _theme.run()
