"""Check items/ before a build. Exit code 1 on any error, so CI blocks the change.

Errors (block):  missing fields, bad values, duplicate display numbers, replaced_by pointing nowhere,
                 TODO left in an active item. (Journey coverage is checked by journey/build.py.)
Warnings (report): items due for review, facts flagged to recheck.

  python3 scripts/check_items.py              errors and a one-line freshness summary
  python3 scripts/check_items.py --due        list every item due for review (for the quarterly review)
  python3 scripts/check_items.py --due --md   the same as a markdown checklist (CI posts it as an issue)
"""
import datetime, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import load_all, active, AREAS, STEPS, ALWAYS, TEAMS, IMPORTANCE, STATUSES, NEEDED, LEVELS, LENS, SETUP_KINDS, num_key, load_roles, load_traits, role_id

REQ = ['id', 'number', 'previous_numbers', 'area', 'name', 'what', 'needed_by', 'owner_role', 'notes', 'risk', 'card',
       'explainer', 'lifecycle', 'stewardship', 'assessment']


def months_between(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month) - (b.day < a.day)


def main():
    due_mode, md = '--due' in sys.argv, '--md' in sys.argv
    today = datetime.date.today()
    items = load_all()
    ids = {d.get('id') for d in items}
    errs, due = [], []
    ROLES = load_roles()
    errs += [f'roles/roles.json: {r["id"]} needs a team, one of {TEAMS}' for r in ROLES.values() if r.get('team') not in TEAMS]
    TRAITS = {t['id'] for t in load_traits()['traits']}
    for d in items:
        tag = f"{d.get('id')} ({d.get('number')})"
        miss = [k for k in REQ if k not in d]
        if miss:
            errs.append(f'{tag}: missing {", ".join(miss)}'); continue
        if d['_path'].stem != d['id']:
            errs.append(f'{tag}: file name must match id')
        lc = d['lifecycle']
        if lc['status'] not in STATUSES:
            errs.append(f'{tag}: bad status {lc["status"]}')
        for r in lc['replaced_by']:
            if r not in ids:
                errs.append(f'{tag}: replaced_by {r} does not exist')
        if lc['status'] in ('merged', 'split') and not lc['replaced_by']:
            errs.append(f'{tag}: {lc["status"]} items need replaced_by')
        if lc['status'] != 'active':
            continue
        if d['area'] not in AREAS:
            errs.append(f'{tag}: unknown area {d["area"]}')
        elif not d['number'].startswith(f'{AREAS.index(d["area"]) + 1}.'):
            errs.append(f'{tag}: number {d["number"]} does not match area {d["area"]}')
        if d.get('step') not in {**STEPS, **ALWAYS}:
            errs.append(f'{tag}: step must be one of {[*STEPS, *ALWAYS]}, not {d.get("step")!r}')
        if d['needed_by'] not in NEEDED:
            errs.append(f'{tag}: bad needed_by {d["needed_by"]}')
        fit = d.get('fit')
        if not isinstance(fit, dict):
            errs.append(f'{tag}: needs fit {{applies_if, matters_more}}')
        else:
            used = (fit.get('applies_if') or {}).get('any', []) + (fit.get('applies_if') or {}).get('all', []) + fit.get('matters_more', [])
            bad = [t for t in used if t not in TRAITS]
            if bad:
                errs.append(f'{tag}: unknown traits in fit: {bad}')
        ro = d.get('roles') or {}
        for k in ('decides', 'does'):
            v = ro.get(k) or ''
            if role_id(v) not in ROLES or v.split(':')[:-1] not in ([], ['pick'], ['team']):
                errs.append(f'{tag}: roles.{k} must be a role id from roles/roles.json, or pick:<id> or team:<id>')
        lead = [role_id(ro.get(k) or '') for k in ('decides', 'does', 'approves')]
        if ro.get('approves') is None or (ro['approves'] and ro['approves'] not in ROLES):
            errs.append(f"{tag}: roles.approves must be one role id, or '' when nobody can stop the choice")
        elif ro['approves'] and ro['approves'] == lead[0]:
            errs.append(f'{tag}: the role that decides cannot also give approval')
        bad = [w for w in ro.get('works_with', []) if w not in ROLES]
        if bad:
            errs.append(f'{tag}: unknown roles in works_with: {bad}')
        if set(lead) & set(ro.get('works_with', [])):
            errs.append(f'{tag}: a role that decides, does the work or gives approval should not also be in works_with')
        if lead[0] in ROLES and d['owner_role'] != ROLES[lead[0]]['name']:
            errs.append(f'{tag}: owner_role must be the name of the role that decides ({ROLES[lead[0]]["name"]})')
        for k, vals in LENS.items():
            if d.get('lens', {}).get(k) not in vals:
                errs.append(f'{tag}: lens.{k} must be one of {vals}')
        if d.get('lens', {}).get('reach') == 'Software only' and d['lens'].get('travels') != 'Stays in software':
            errs.append(f'{tag}: a Software only item must travel as Stays in software')
        if d['risk']['level'] not in LEVELS:
            errs.append(f'{tag}: bad risk level')
        if d.get('importance') not in IMPORTANCE:
            errs.append(f'{tag}: importance must be one of {", ".join(IMPORTANCE)}')
        elif d['importance'] == 'Essential' and d['needed_by'] != 'Before first launch':
            errs.append(f'{tag}: an Essential item must be needed before first launch')
        elif d['risk']['level'] == 'High' and d['importance'] not in ('Essential', 'Important'):
            errs.append(f'{tag}: a High risk item must be Essential or Important')
        if '"TODO"' in json.dumps({k: d[k] for k in ('what', 'owner_role', 'risk', 'card', 'explainer')}):
            errs.append(f'{tag}: still has TODO text')
        st = d['stewardship']
        if not st.get('owner') or st['owner'] == 'TODO':
            errs.append(f'{tag}: no owner')
        elif st['owner'] not in {r['name'] for r in ROLES.values()}:
            errs.append(f'{tag}: stewardship.owner must be a role name from roles/roles.json')
        lr = st.get('last_reviewed')
        age = months_between(datetime.date.fromisoformat(lr), today) if lr else 999
        if age >= st.get('review_every_months', 6) or st.get('facts_to_recheck'):
            due.append((d, age))
    nums = [d['number'] for d in active(items)]
    for n in {n for n in nums if nums.count(n) > 1}:
        errs.append(f'display number {n} is used twice')
    ids = {d['id'] for d in active(items)}
    for d in active(items):
        p = d.get('practice')
        if not p:
            errs.append(f'{d["id"]} has no practice notes')
            continue
        for k in ('anti_patterns', 'key_questions', 'signs'):
            if not p.get(k):
                errs.append(f'{d["id"]} practice.{k} is empty')
        if not p.get('measure'):
            errs.append(f'{d["id"]} practice.measure is empty')
        su = d.get('setup')
        if su is not None:
            if not 3 <= len(su.get('in_place', [])) <= 5 or any(x.get('kind') not in SETUP_KINDS or not x.get('text') for x in su.get('in_place', [])):
                errs.append(f'{d["id"]} setup.in_place needs 3 to 5 entries, each with a kind from SETUP_KINDS and text')
            if any(not su.get('status', {}).get(k) for k in ('have', 'partial', 'missing')):
                errs.append(f'{d["id"]} setup.status needs have, partial and missing')
            if not 1 <= len(su.get('proof', [])) <= 3 or any(not x.get(k) for x in su.get('proof', []) for k in ('look_at', 'how', 'when')):
                errs.append(f'{d["id"]} setup.proof needs 1 to 3 entries, each with look_at, how and when')
            if not su.get('proof_example'):
                errs.append(f'{d["id"]} setup.proof_example is empty')
        for dep in p.get('depends_on', []):
            if dep not in ids:
                errs.append(f'{d["id"]} depends on {dep}, which is not an active item')
            if dep == d['id']:
                errs.append(f'{d["id"]} depends on itself')
        for s in d.get('see_also', []):
            if not (s.get('framework') and s.get('item') and s.get('url')):
                errs.append(f'{d["id"]} has an incomplete see_also entry')
    for e in errs:
        print('ERROR', e)
    over = [x for x in due if x[1] >= x[0]['stewardship'].get('review_every_months', 6)]
    flagged = [x for x in due if x[0]['stewardship'].get('facts_to_recheck')]
    print(f'{len(active(items))} active items, {len(items) - len(active(items))} merged, split or retired. '
          f'{len(over)} overdue for review, {len(flagged)} with facts to recheck.')
    if due_mode:
        due.sort(key=lambda x: num_key(x[0]['number']))
        if md:
            print(f'\n## Capability map review, {today:%d %B %Y}\n')
        for d, age in due:
            st = d['stewardship']
            why = []
            if age >= st.get('review_every_months', 6):
                why.append('never reviewed' if age == 999 else f'last reviewed {age} months ago')
            why += st.get('facts_to_recheck', [])
            line = f'{d["number"]} {d["name"]} (owner: {st["owner"]}): ' + '; '.join(why)
            print(f'- [ ] {line}' if md else '  ' + line)
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
