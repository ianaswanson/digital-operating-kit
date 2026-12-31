"""The single source of truth: one JSON file per capability in items/.

Each file is named by its permanent ID (C001.json ... ) and never renamed.
The display number (for example 3.17) lives inside the file and may change.

Fields
  id              permanent ID, never reused
  number          display number, area.position, unique among active items
  previous_numbers display numbers this item has had, so old links redirect
  area, name      as shown on the map
  step            where it does its job: one of STEPS (making the product), one of SERVE (the people it is for) or one of the nine
                  groups in ROWS (the rule: "Where an item sits" in docs/CHANGING.md)
  what            one-line meaning
  needed_by       suggested timing: Before first launch | First 90 days | First year
  owner_role      the name of the role that decides (the role inside roles.decides)
  notes           free text
  risk            {level: High|Medium|Low, text}; what each level means: "Risk levels" in docs/CHANGING.md
  importance      what comes first if a group cannot do everything: one of IMPORTANCE (the rule: "Importance" in docs/CHANGING.md)
  card            {story, description, examples, common, open_source, decision}
  explainer       explainer page content (see explainers/SCHEMA.md), without nid/name
  lifecycle       {status: active|merged|split|retired, date, reason, replaced_by: [ids], history: [{date, change}]}
  stewardship     {owner, last_reviewed, review_every_months, facts_to_recheck: [..]}
  assessment      team's own view, imported from the sheet: {status, phase, how_we_know, updated}
  fit             when the item applies, from group traits in traits/traits.json:
                  {applies_if: {any: [trait ids], all: [trait ids]}, matters_more: [trait ids]}
                  empty applies_if means it applies to every group
  setup           optional, being added item by item: what being set up looks like and the proof to expect
                  {in_place: [{kind, text}], status: {have, partial, missing}, proof: [{look_at, how, when}],
                  proof_example, small_team (optional)}; kinds in SETUP_KINDS below
  roles           {decides, does, approves, works_with: [role ids], note (optional)}; roles are defined in roles/roles.json
                  decides and does are 'tl' (that role), 'pick:tl' (pick someone, often the tech lead) or
                  'team:tl' (the team, led by the tech lead). approves is a role id, or '' when nobody can stop the choice
  lens            how the item relates to work beyond software: {comes_from, reach, travels} (values in LENS below)
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ROOT / 'items'
AREAS = ['Product', 'Design and research', 'Engineering', 'Delivery pipeline', 'Cloud platform', 'Operations and SRE',
         'Security and compliance', 'Data', 'Running the team', 'Organization and public duties', 'AI-native building',
         'AI in the product', 'Quality', 'Data engineering and platform']
# What an organization has to do, as the map draws it: two loops, then three rows of three.
# The first loop is your product or service. Its eight steps are the path one piece of work takes, in order
STEPS = {'Choose': 'What is worth doing, and in what order', 'Understand': 'The users, the problem, what success means',
         'Design': 'How it will work, look and read', 'Build': 'Make it', 'Check': 'Prove it works and is safe',
         'Release': 'Put it in front of people', 'Run': 'Keep it working and supported', 'Learn': 'See what happened, then improve or retire it'}
# The same loop in four boxes: what the box says, and the steps inside it
LOOP = {'Choose': ('Decide what to do', ['Choose', 'Understand']), 'Build': ('Design, make, test', ['Design', 'Build', 'Check', 'Release']),
        'Run': ('Keep it working', ['Run']), 'Learn': ('See what worked', ['Learn'])}
# The second loop is the people you serve
SERVE = {'Hear about it': 'Marketing, website', 'Get started': 'Sales, pricing', 'Use it': 'Help and support', 'Stay or leave': 'Renew or cancel'}
# The rows hold for the whole organization, whether or not any work is moving
ROWS = {'What guides the work': {'Leadership': 'Who decides', 'Money': 'Budgets and funding', 'Laws and policies': 'Rules you follow'},
        'Who does the work': {'People': 'Roles, hiring, skills', 'AI agents': 'AI that does tasks', 'Suppliers': 'Companies you pay'},
        'What the work uses': {'Hosting and systems': 'Where it all runs', 'Security': 'Logins and access', 'Data and documents': 'What you store'}}
PLACES = [*STEPS, *SERVE, *(g for row in ROWS.values() for g in row)]     # every value `step` may have
assert [s for _, ss in LOOP.values() for s in ss] == list(STEPS) and len(set(PLACES)) == len(PLACES)
# The rows of "Steps by team". Each role in roles/roles.json belongs to one
TEAMS = ['Product', 'Design and research', 'Engineering', 'Operations', 'Security', 'Data', 'Leaders and partners']
STATUSES = {'active', 'merged', 'split', 'retired'}
NEEDED = {'Before first launch', 'First 90 days', 'First year'}
LEVELS = {'High', 'Medium', 'Low'}
# Most important first, with what each level means. Shown in the map's side panel and filter, never as marks on the map
IMPORTANCE = {'Essential': 'Needed before launch, and a lot rests on it.', 'Important': 'A gap could cause serious harm that is hard to undo.',
              'Useful': 'A gap costs time, money or trust, but you recover.', 'Extra': 'Without it, work is a bit slower or messier.'}
SETUP_KINDS = {'Written rule', 'Setting', 'People', 'Routine', 'Tool', 'Record'}
LENS = {'comes_from': ['Software', 'General practice', 'Government'],
        'reach': ['Any team', 'Technical teams', 'Software only'],
        'travels': ['Stays in software', 'Practice travels', 'As code: reviewed text', 'As code: machine-enforced', 'Human work']}


def load_traits():
    return json.loads((ROOT / 'traits/traits.json').read_text())


def applies(fit, on):
    """True if an item with this fit applies to a group whose true traits are the set `on`."""
    a = (fit or {}).get('applies_if') or {}
    if a.get('all') and not all(t in on for t in a['all']):
        return False
    if a.get('any') and not any(t in on for t in a['any']):
        return False
    return True


def fit_text(fit, names):
    """Plain words for a fit, for the sheet and pages. names: trait id -> short name."""
    a = (fit or {}).get('applies_if') or {}
    parts = []
    if a.get('all'):
        parts.append(' and '.join(names[t] for t in a['all']))
    if a.get('any'):
        parts.append(' or '.join(names[t] for t in a['any']))
    return ', plus '.join(parts) if parts else 'Every group'


def load_roles():
    return {r['id']: r for r in json.loads((ROOT / 'roles/roles.json').read_text())['roles']}


def role_id(v):
    """The role inside an answer: 'pick:tl' and 'team:tl' both give 'tl'."""
    return v.split(':')[-1]


def role_text(v, roles):
    """An answer in plain words. roles: what load_roles returns."""
    if not v:
        return ''
    n = roles[role_id(v)]['name']
    low = n if n == 'Central IT' else n[0].lower() + n[1:]
    art = 'a' if role_id(v) in ('dev', 'de') else 'the'     # a team has several developers and data engineers
    return f'Pick someone, often {art} {low}' if v.startswith('pick:') else f'The team, led by the {low}' if v.startswith('team:') else n


def num_key(n):
    if not n:                      # an item not yet placed sorts last
        return (999, 999)
    a, b = n.split('.')
    return (int(a), int(b))


def load_all():
    out = []
    for p in sorted(ITEMS.glob('C*.json')):
        d = json.loads(p.read_text())
        d['_path'] = p
        out.append(d)
    return out


def active(items=None):
    items = items if items is not None else load_all()
    return sorted([d for d in items if d['lifecycle']['status'] == 'active'], key=lambda d: num_key(d['number']))


def by_id(items=None):
    return {d['id']: d for d in (items if items is not None else load_all())}


def save(d):
    d = {k: v for k, v in d.items() if not k.startswith('_')}
    (ITEMS / (d['id'] + '.json')).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')


def next_id(items=None):
    ids = [int(d['id'][1:]) for d in (items if items is not None else load_all())]
    return 'C%03d' % (max(ids) + 1 if ids else 1)


def page_name(number):
    return number.replace('.', '-') + '.html'
