"""Keep the team's sheet and items/ in step. Rows are matched on the permanent Item ID column, never on row order.

The sheet is where the team records its own assessment. items/ owns everything else.
The group's own decisions and proof (the OWN columns) stay in the sheet: no command here copies them
into items/, or fills them in. The columns are found by their header, so they can be moved; do not rename them.

  python3 scripts/sync_sheet.py pull inventory.xlsx [--write]
                                                       report what the sheet would change; with --write, copy "Is it set up?", Phase, "How sure are we?", the three lens columns, Does and Works with, from the sheet into items/
                                                       and list any reference cells someone edited in the sheet
                                                       (those are reported, not imported: change them in items/)
  python3 scripts/sync_sheet.py rows  out.csv          write the sheet rows from items/ (for new or changed items,
                                                       or to rebuild the sheet), in the sheet's column order

Always update the sheet from items/ before a --write pull. Otherwise an old sheet copies old
values (roles, lens) back over newer ones in items/.

Get inventory.xlsx from the sheet's own download, or ask Claude to export it.
"""
import csv, datetime, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import load_all, active, save, load_roles, load_traits, fit_text

COLS = ['Area', 'Capability', 'Decision to make', 'Our decision', 'Decided by', 'Date decided', 'Is it set up?',
        'One thing to measure', 'How we know it works', 'Last checked', 'Phase', 'Risk level', 'Does (role)',
        # from here on: one collapsed group in the sheet
        'How sure are we?', 'What it means', 'Risk if missing', 'Notes', 'Number', 'Item ID (permanent)', 'Comes from', 'Reaches', 'Travels as',
        'Works with (roles)', 'Applies only if', 'Matters more when',
        'Watch out for', 'Questions to ask', 'Signs it is working', 'Builds on', 'Outside frameworks']
OWN = ['Our decision', 'Decided by', 'Date decided', 'How we know it works', 'Last checked']   # the group's own answers and proof: never copied into items/
ASSESS = {'Is it set up?': 'status', 'Phase': 'phase', 'How sure are we?': 'how_we_know'}
LENSCOL = {'Comes from': 'comes_from', 'Reaches': 'reach', 'Travels as': 'travels'}   # team may change these in the sheet
TN = {t['id']: t['short'] for t in load_traits()['traits']}
REF = {'Applies only if': lambda d: fit_text(d['fit'], TN), 'Matters more when': lambda d: ', '.join(TN[t] for t in d['fit']['matters_more']) or None, 'Area': lambda d: d['area'], 'Decision to make': lambda d: d['card']['decision'], 'Capability': lambda d: d['name'], 'Risk level': lambda d: d['risk']['level'],
 'What it means': lambda d: d['what'],
       'Risk if missing': lambda d: d['risk']['text'], 'Number': lambda d: d['number']}
NUMNAME = {d['id']: d['number'] + ' ' + d['name'] for d in load_all()}
PRACTICE = {
 'Watch out for': lambda d: '; '.join(d['practice']['anti_patterns']) or None,
 'Questions to ask': lambda d: ' '.join(d['practice']['key_questions']) or None,
 'Signs it is working': lambda d: '; '.join(d['practice']['signs']) or None,
 'One thing to measure': lambda d: d['practice']['measure'] or None,
 'Builds on': lambda d: '; '.join(NUMNAME[i] for i in d['practice']['depends_on']) or None,
 'Outside frameworks': lambda d: see_text(d) or None,
}


def see_text(d):
    g = {}
    for x in d.get('see_also', []):
        g.setdefault(x['framework'], []).append(x['item'])
    return '; '.join(f'{k}: {", ".join(v)}' for k, v in g.items())


REF.update(PRACTICE)


def clean(v):
    if v is None:
        return None
    v = str(v).strip()
    return v[1:] if v.startswith("'") else (v or None)


def pull(path, write=False):
    import openpyxl
    ws = openpyxl.load_workbook(path, data_only=True)['Inventory']
    rows = list(ws.iter_rows(values_only=True))
    head = [clean(h) for h in rows[0]]
    if 'Item ID (permanent)' not in head:
        sys.exit('The sheet has no "Item ID (permanent)" column')
    col = {h: i for i, h in enumerate(head) if h}
    gone = [c for c in COLS if c not in col]
    if gone:
        sys.exit(f'The sheet is missing these columns, or they were renamed: {gone}. Nothing read.')
    items = {d['id']: d for d in load_all()}
    today = datetime.date.today().isoformat()
    changed, drift, unknown, seen = 0, [], [], set()
    for r in rows[1:]:
        cid = clean(r[col['Item ID (permanent)']])
        if not cid:
            continue
        d = items.get(cid)
        if not d:
            unknown.append(cid); continue
        seen.add(cid)
        new = {k: clean(r[col[c]]) for c, k in ASSESS.items() if c in col}
        lens = {k: clean(r[col[c]]) for c, k in LENSCOL.items() if c in col and clean(r[col[c]])}
        dirty = False
        if any(d['assessment'].get(k) != v for k, v in new.items()):
            d['assessment'].update(new); d['assessment']['updated'] = today; dirty = True
        if any(d['lens'].get(k) != v for k, v in lens.items()):
            for k, v in lens.items():
                if d['lens'].get(k) != v:
                    d['lifecycle']['history'].append({'date': today, 'change': f'Lens {k} changed in the sheet: {d["lens"].get(k)} to {v}'})
            d['lens'].update(lens); dirty = True
        # roles: the team may change who does an item, and who it works with, in the sheet
        BYNAME = {r['name']: k for k, r in load_roles().items()}
        if 'Does (role)' in col and clean(r[col['Does (role)']]):
            nm = clean(r[col['Does (role)']])
            if nm not in BYNAME:
                unknown.append(f'{cid}: unknown role {nm!r} in Does')
            elif BYNAME[nm] != d['roles']['does']:
                d['lifecycle']['history'].append({'date': today, 'change': f'Does changed in the sheet: {d["owner_role"]} to {nm}'})
                d['roles']['does'] = BYNAME[nm]; d['owner_role'] = nm; dirty = True
        if 'Works with (roles)' in col:
            names = [x.strip() for x in (clean(r[col['Works with (roles)']]) or '').split(',') if x.strip()]
            bad = [x for x in names if x not in BYNAME]
            if bad:
                unknown.append(f'{cid}: unknown roles {bad} in Works with')
            else:
                ids_ = [BYNAME[x] for x in names if BYNAME[x] != d['roles']['does']]
                if ids_ != d['roles']['works_with']:
                    d['lifecycle']['history'].append({'date': today, 'change': 'Works with changed in the sheet'})
                    d['roles']['works_with'] = ids_; dirty = True
        if dirty:
            changed += 1
            if write:
                save(d)
            else:
                print('WOULD CHANGE:', cid, [x['change'] for x in d['lifecycle']['history'][-3:] if x['date'] == today] or 'assessment')
        for c, f in REF.items():
            if c in col and clean(r[col[c]]) != f(d):
                drift.append(f'{cid} {c}: sheet says {clean(r[col[c]])!r}, items/ says {f(d)!r}')
    decided = sum(1 for r in rows[1:] if clean(r[col['Item ID (permanent)']]) and clean(r[col['Our decision']]))
    proof = sum(1 for r in rows[1:] if clean(r[col['Item ID (permanent)']]) and clean(r[col['How we know it works']]))
    print(f'{decided} decisions and {proof} proofs recorded in the sheet. They stay there and are never copied into items/.')
    missing = [d['id'] + ' ' + d['number'] for d in active(list(items.values())) if d['id'] not in seen]
    print(f'{changed} items {"took" if write else "would take"} new values from the sheet.' + ('' if write else ' Nothing written; add --write to apply.'))
    for x in drift:
        print('EDITED IN SHEET (not imported):', x)
    for x in unknown:
        print('UNKNOWN in sheet:', x)
    for x in missing:
        print('NOT IN SHEET:', x, '(add it with the rows command)')


def rows(out):
    with open(out, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(COLS)
        for d in active():
            a = d['assessment']
            v = {c: f(d) for c, f in REF.items()}
            v.update({c: a.get(k) for c, k in ASSESS.items()})
            v.update({c: d['lens'][k] for c, k in LENSCOL.items()})
            v.update({'Does (role)': d['owner_role'], 'Notes': d['notes'], 'Number': "'" + d['number'], 'Item ID (permanent)': d['id'],
                      'Works with (roles)': ', '.join(load_roles()[x]['name'] for x in d['roles']['works_with'])})
            w.writerow([v.get(c) or '' for c in COLS])   # the OWN columns stay blank
    print('wrote', out)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) not in (2, 3) or a[0] not in ('pull', 'rows') or (len(a) == 3 and a[2] != '--write'):
        sys.exit(__doc__)
    if a[0] == 'pull':
        pull(a[1], write=len(a) == 3)
    else:
        rows(a[1])
