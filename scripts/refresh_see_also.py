"""Rebuild every item's see_also list from references/crosswalk.json. Run after changing the crosswalk.

Usage: python3 scripts/refresh_see_also.py [--write | --check]
--check fails when an item does not match the crosswalk; the build runs it.
Entries marked "gap" are left out, because the page lists see_also as frameworks that cover the item.
"""
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from lib.items import load_all, save

cw = json.loads((R / 'references/crosswalk.json').read_text())
fws = {f['id']: f for f in cw['frameworks']}
see = {}
for e in cw['map']:
    if e['match'] == 'gap':
        continue
    for iid in e['ours']:
        see.setdefault(iid, []).append({'framework': fws[e['fw']]['name'], 'item': e['name'],
                                        'url': fws[e['fw']]['url'], 'match': e['match']})
changed = 0
for it in load_all():
    new = sorted(see.get(it['id'], []), key=lambda x: (x['framework'], x['item']))
    if it.get('see_also', []) != new:
        changed += 1
        print(it['id'], len(it.get('see_also', [])), '->', len(new))
        if '--write' in sys.argv:
            it['see_also'] = new
            save(it)
print(f'{changed} items', 'updated' if '--write' in sys.argv else 'would change')
if '--check' in sys.argv and changed:
    sys.exit('Item cross-references do not match the crosswalk. Run: python3 scripts/refresh_see_also.py --write')
