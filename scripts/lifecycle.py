"""Change the list without breaking links. Every command records itself in the item's history.

  python3 scripts/lifecycle.py add     --area "Engineering" --name "Feature flags" [--after 3.4]
  python3 scripts/lifecycle.py merge   3.9 --into 3.4 --reason "Same practice"
  python3 scripts/lifecycle.py split   9.2 --into "Name A" "Name B" --reason "..."
  python3 scripts/lifecycle.py retire  12.6 --reason "No longer applies"
  python3 scripts/lifecycle.py move    3.17 --area "Running the team" [--after 9.4]
  python3 scripts/lifecycle.py renumber          (close gaps in every area; old numbers redirect)
  python3 scripts/lifecycle.py reviewed 3.17 [--by "Tech lead"]   (mark as checked today)

Items can be named by display number (3.17) or permanent ID (C052).
Nothing is deleted: merged, split and retired items keep their file, so their old pages redirect.
New and split items start with a copy of the source's content (or a stub) and must be finished before the build passes.
"""
import argparse, datetime, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import load_all, active, save, next_id, num_key, AREAS

TODAY = datetime.date.today().isoformat()
JOURNEY = ROOT / 'journey/journey.py'


def find(items, ref):
    for d in items:
        if d['id'] == ref or (d['number'] == ref and d['lifecycle']['status'] == 'active'):
            return d
    sys.exit(f'No active item {ref}')


def log(d, change):
    d['lifecycle']['history'].append({'date': TODAY, 'change': change})


def area_index(area):
    if area not in AREAS:
        sys.exit(f'Unknown area {area!r}. Areas: {", ".join(AREAS)}')
    return AREAS.index(area) + 1


def place(items, d, area, after=None):
    """Give d a number in area: right after `after`, or at the end. Later items shift down by one."""
    a = area_index(area)
    peers = [x for x in active(items) if x['area'] == area and x is not d]
    if after:
        pos = int(after.split('.')[1]) + 1
        for x in sorted(peers, key=lambda x: -num_key(x['number'])[1]):
            if num_key(x['number'])[1] >= pos:
                renum(x, f'{a}.{num_key(x["number"])[1] + 1}')
    else:
        pos = max([num_key(x['number'])[1] for x in peers] or [0]) + 1
    old = d.get('number')
    d['area'] = area
    if old and old != f'{a}.{pos}':
        renum(d, f'{a}.{pos}')
    else:
        d['number'] = f'{a}.{pos}'


def renum(d, new):
    if d['number'] == new:
        return
    if d['number'] not in d['previous_numbers']:
        d['previous_numbers'].append(d['number'])
    log(d, f'Renumbered {d["number"]} to {new}')
    d['number'] = new


def journey_replace(old_id, new_ids):
    """Point journey steps at the replacement item. Returns the steps touched, for a human to reread."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('journey_tmp', JOURNEY)
    J = importlib.util.module_from_spec(spec); spec.loader.exec_module(J)
    touched = [st['id'] for c in J.CHAPTERS for st in c['steps'] if any(cid == old_id for cid, _ in st['items'])]
    JOURNEY.write_text(JOURNEY.read_text().replace(f'("{old_id}", ', f'("{new_ids[0]}", '))
    return touched


def blank_like(src, cid, name):
    d = json.loads(json.dumps({k: v for k, v in src.items() if not k.startswith('_')}))
    d.update({'id': cid, 'name': name, 'previous_numbers': [],
              'lifecycle': {'status': 'active', 'date': None, 'reason': None, 'replaced_by': [],
                            'history': [{'date': TODAY, 'change': f'Created from {src["id"]} ({src["number"]})'}]},
              'stewardship': {**src['stewardship'], 'last_reviewed': None, 'facts_to_recheck': ['New item: content copied from ' + src['id'] + ', rewrite before review']}})
    d['explainer']['name'] = name
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['add', 'merge', 'split', 'retire', 'move', 'renumber', 'reviewed'])
    ap.add_argument('ref', nargs='?')
    ap.add_argument('--into', nargs='+')
    ap.add_argument('--area'); ap.add_argument('--name'); ap.add_argument('--after')
    ap.add_argument('--reason', default=''); ap.add_argument('--by')
    a = ap.parse_args()
    items = load_all()

    if a.cmd == 'add':
        tmpl = active(items)[0]
        d = blank_like(tmpl, next_id(items), a.name)
        d.update({'step': 'TODO', 'importance': 'TODO', 'what': 'TODO', 'notes': '', 'needed_by': 'First 90 days', 'owner_role': 'TODO',
                  'risk': {'level': 'Medium', 'text': 'TODO'},
                  'card': {k: ('TODO' if isinstance(v, str) else []) for k, v in tmpl['card'].items()}})
        d['lifecycle']['history'] = [{'date': TODAY, 'change': 'Added to the inventory'}]
        d['stewardship'].update({'owner': 'TODO', 'facts_to_recheck': ['New item: write card, risk and explainer']})
        d['roles'] = {'decides': 'TODO', 'does': 'TODO', 'approves': '', 'works_with': []}
        d['see_also'] = []  # filled from the crosswalk by refresh_see_also.py
        d['practice'] = {k: ('TODO' if isinstance(v, str) else []) for k, v in d['practice'].items()}
        d['fit'] = {'applies_if': {}, 'matters_more': []}
        d['lens'] = {'comes_from': 'TODO', 'reach': 'TODO', 'travels': 'TODO'}
        d['explainer'] = {'name': a.name, 'TODO': 'Copy the shape of any item\'s explainer and write it. See explainers/SCHEMA.md.'}
        d['number'] = None
        items.append(d); place(items, d, a.area, a.after)
        print(f'Added {d["id"]} as {d["number"]}. Fill in items/{d["id"]}.json, then add it to a journey step.')
    elif a.cmd == 'merge':
        d, tgt = find(items, a.ref), find(items, a.into[0])
        d['lifecycle'].update({'status': 'merged', 'date': TODAY, 'reason': a.reason, 'replaced_by': [tgt['id']]})
        log(d, f'Merged into {tgt["id"]} ({tgt["number"]}): {a.reason}')
        log(tgt, f'Absorbed {d["id"]} ({d["number"]} {d["name"]})')
        tgt['stewardship']['facts_to_recheck'].append(f'Absorbed {d["name"]} on {TODAY}: check the card and explainer cover it')
        steps = journey_replace(d['id'], [tgt['id']])
        print(f'Merged {d["number"]} into {tgt["number"]}. Journey steps now pointing at {tgt["id"]}: {", ".join(steps) or "none"}. Reread their wording.')
    elif a.cmd == 'split':
        d = find(items, a.ref)
        new = []
        for i, nm in enumerate(a.into):
            n = blank_like(d, next_id(items), nm); n['number'] = None
            items.append(n); place(items, n, d['area'], d['number'] if i == 0 else new[-1]['number']); new.append(n)
        d['lifecycle'].update({'status': 'split', 'date': TODAY, 'reason': a.reason, 'replaced_by': [n['id'] for n in new]})
        log(d, f'Split into {", ".join(n["id"] for n in new)}: {a.reason}')
        steps = journey_replace(d['id'], [new[0]['id']])
        print(f'Split {d["number"]} into {", ".join(n["number"] + " " + n["id"] for n in new)}. Journey steps {", ".join(steps) or "none"} now point at {new[0]["id"]}; move any that belong to the other half.')
    elif a.cmd == 'retire':
        d = find(items, a.ref)
        if not a.reason:
            sys.exit('--reason is required to retire an item')
        d['lifecycle'].update({'status': 'retired', 'date': TODAY, 'reason': a.reason, 'replaced_by': []})
        log(d, f'Retired: {a.reason}')
        print(f'Retired {d["number"]}. Remove or reword its journey references; the build lists them.')
    elif a.cmd == 'move':
        d = find(items, a.ref)
        old = d['number']; place(items, d, a.area, a.after); log(d, f'Moved from {old} to {a.area}')
        print(f'Moved {old} to {d["number"]}.')
    elif a.cmd == 'renumber':
        for area in AREAS:
            for i, d in enumerate([x for x in active(items) if x['area'] == area], 1):
                renum(d, f'{area_index(area)}.{i}')
        print('Renumbered. Old numbers redirect.')
    elif a.cmd == 'reviewed':
        d = find(items, a.ref)
        d['stewardship']['last_reviewed'] = TODAY
        if a.by:
            d['stewardship']['owner'] = a.by
        log(d, 'Reviewed' + (f' by {a.by}' if a.by else ''))
        print(f'{d["number"]} marked reviewed {TODAY}.')

    for d in items:
        save(d)


if __name__ == '__main__':
    main()
