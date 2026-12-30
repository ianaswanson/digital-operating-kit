"""The capability map (site/index.html): every item in its area, one search box, two panels (team type, filters)
and a detail panel. Layout is plain HTML so it fits any screen; colors come from the tokens in theme/theme.css."""
import html, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'theme'))


def load(name):
    p = ROOT / 'data' / name
    return json.load(open(p)) if p.exists() else {}


F, RISK, C, PROFD = load('inventory.json'), load('risk.json'), load('cards.json'), load('fit.json')
IROLES, LENS, PRAC, JIDX = load('item-roles.json'), load('lens.json'), load('practice.json'), load('journey-index.json')
from lib.items import load_roles, role_id, role_text
ROLEDEF = load_roles()
AREAS = ['Product', 'Design and research', 'Engineering', 'Delivery pipeline', 'Cloud platform', 'Operations and SRE',
         'Security and compliance', 'Data', 'Running the team', 'Government obligations', 'AI-native building',
         'AI in the product', 'Quality', 'Data engineering and platform']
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
        high = RISK[nid]['level'] == 'High'
        data[pid] = {"nid": nid, "name": r['Capability'], "area": a, "story": c.get('story', ''),
                     "desc": c.get('description', r['What it means']), "tools": c.get('common', c.get('examples', [])),
                     "oss": c.get('open_source'), "decision": c.get('decision', ''), "risk": RISK[nid]['risk'], "level": RISK[nid]['level'],
                     "steps": [[x["n"], x["id"]] for x in JIDX.get(nid, [])], "lens": L, "fit": PROFD['item_fit'].get(nid, {}),
                     "anti": PRAC.get(nid, {}).get('anti_patterns', []), "ask": PRAC.get(nid, {}).get('key_questions', []),
                     "who": [role_text(v, ROLEDEF) for v in who], "note": ir.get('note', ''), "lead": [role_id(v) for v in who if v], "ww": ir['works_with']}
        rows.append(f'<li><button type="button" class="it" id="i-{pid}" data-id="{pid}"><span class="box"></span><span class="no">{nid}</span>'
                    f'<span class="nm">{esc(r["Capability"])}</span>' + ('<span class="hr" title="High risk if missing"><span class="sr">, high risk if missing</span></span>' if high else '')
                    + '<span class="sr more"></span></button></li>')
    hi = sum(RISK[r['NID']]['level'] == 'High' for r in items)
    areas.append(f'<section class="area t{TINT[i]}" id="area-{i + 1}"><h2><button type="button" class="ah" aria-expanded="true"><span class="an">{i + 1}</span>'
                 f'<span class="at">{esc(a)}</span><span class="ac" data-all="{len(items)} items, {hi} high risk">{len(items)} items, {hi} high risk</span></button></h2><ul>{"".join(rows)}</ul></section>')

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
FIELDS['%DATA%'] = js({'items': data, 'roles': {k: r['name'] for k, r in ROLEDEF.items()}, 'traits': {t['id']: t['short'] for t in PROFD['traits']},
                       'presets': {p['id']: {'name': team(p['name']), 'traits': [t for t, v in p['traits'].items() if v]} for p in PROFD['presets']}})
page = (ROOT / 'map/map.html').read_text()
page = page.replace('/*%CSS%*/', (ROOT / 'map/map.css').read_text()).replace('/*%JS%*/', (ROOT / 'map/map.js').read_text())
for k, v in FIELDS.items():
    page = page.replace(k, str(v))
(ROOT / 'site/index.html').write_text(page)
print('map', len(data), 'items', len(areas), 'areas')

import apply as _theme; _theme.run()
