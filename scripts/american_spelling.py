"""Turn British spellings into American ones, the house rule in explainers/SCHEMA.md.

Run: python3 scripts/american_spelling.py           list what would change
     python3 scripts/american_spelling.py --write   change it
     python3 scripts/american_spelling.py --check   fail if anything would change (the build runs this)
Source titles, web addresses and official names (KEEP) are never touched.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lib.items import load_all, save

W = {'licence': 'license', 'licences': 'licenses', 'defence': 'defense', 'defences': 'defenses', 'catalogue': 'catalog',
     'catalogues': 'catalogs', 'programme': 'program', 'programmes': 'programs', 'centre': 'center', 'centres': 'centers',
     'centred': 'centered', 'theatre': 'theater', 'metres': 'meters', 'kilometres': 'kilometers', 'judgement': 'judgment',
     'judgements': 'judgments', 'acknowledgement': 'acknowledgment', 'practise': 'practice', 'practises': 'practices',
     'practised': 'practiced', 'practising': 'practicing', 'cheques': 'checks', 'artefact': 'artifact', 'artefacts': 'artifacts',
     'rota': 'rotation', 'rotas': 'rotations', 'cancelled': 'canceled', 'cancelling': 'canceling', 'traveller': 'traveler',
     'travellers': 'travelers', 'travelled': 'traveled', 'travelling': 'traveling', 'labelled': 'labeled', 'labelling': 'labeling',
     'relabelled': 'relabeled', 'levelling': 'leveling', 'modelling': 'modeling', 'modelled': 'modeled', 'fulfil': 'fulfill',
     'enrol': 'enroll', 'enrolment': 'enrollment', 'analyse': 'analyze', 'analysed': 'analyzed', 'analysing': 'analyzing',
     'summariser': 'summarizer', 'grey': 'gray', 'learnt': 'learned', 'whilst': 'while', 'sceptical': 'skeptical',
     'organisation': 'organization', 'organisations': 'organizations'}
STEMS = ['colour', 'behaviour', 'favour', 'neighbour', 'labour', 'harbour', 'rumour', 'honour']
ISE = ['recogn', 'optim', 'minim', 'organ', 'reorgan', 'summar', 'synthes', 'capital', 'author', 'priorit', 'standard', 'item',
       'popular', 'special', 'union', 'real', 'unoptim', 'normal', 'personal', 'central', 'custom', 'categor', 'maxim', 'anonym',
       'pseudonym', 'final', 'util', 'visual', 'digit', 'apolog', 'emphas', 'initial', 'local', 'token', 'container', 'memor']
KEEP = ['National Cyber Security Centre', 'Security Centre', 'Cyber Centre', 'User-centred design', 'Non-Deterministic Behaviour']
words = '|'.join(sorted(W, key=len, reverse=True))
PAT = re.compile(rf"\b(?P<w>{words})\b|\b(?P<o>\w*?(?:{'|'.join(STEMS)})\w*)\b|\b(?P<i>(?:{'|'.join(ISE)})(?:is)(?P<e>e|ed|es|ing|ation|ations|er|ers))\b", re.I)
seen = Counter()

def case(src, new):
    return new.upper() if src.isupper() else new[0].upper() + new[1:] if src[0].isupper() else new

def fix(s):
    keep = [m.span() for k in KEEP for m in re.finditer(re.escape(k), s)] + [m.span() for m in re.finditer(r'(?:https?://|www\.)\S+', s)]
    def sub(m):
        if any(a <= m.start() < b for a, b in keep): return m[0]
        if m['w']: new = case(m[0], W[m[0].lower()])
        elif m['o']: new = re.sub('our', 'or', re.sub('OUR', 'OR', m[0]), count=1) if 'our' in m[0].lower() else m[0]
        else: new = m[0][:-len(m['e']) - 1] + 'z' + m['e']
        if new != m[0]: seen[f'{m[0]} -> {new}'] += 1
        return new
    return PAT.sub(sub, s)

def walk(o, key=''):
    if isinstance(o, dict): return {k: (v if k in ('sources', 'url', 'id') else walk(v, k)) for k, v in o.items()}
    if isinstance(o, list): return [walk(v, key) for v in o]
    return fix(o) if isinstance(o, str) else o

write = '--write' in sys.argv
for d in load_all():
    n = walk(d)
    if n != d and write: save(n)
for f in ['journey/journey.py', 'map/build.py', 'roles/roles.json', 'roles/build.py', 'traits/traits.json', 'explainers/render.py',
          'explainers/SCHEMA.md', 'docs/LARKWAY.md', 'docs/CHANGING.md', 'docs/card-fields.md']:
    p = ROOT / f
    if p.exists():
        t = p.read_text(); n = fix(t)
        if n != t and write: p.write_text(n)
p = ROOT / 'references/crosswalk.json'   # official names stay as published; only our notes change
t = p.read_text(); n = re.sub(r'("note": ")((?:[^"\\]|\\.)*)', lambda m: m[1] + fix(m[2]), t)
if n != t and write: p.write_text(n)
print(', '.join(f'{k} {v}' for k, v in seen.most_common()) or 'nothing to change')
print('written' if write else 'dry run', sum(seen.values()))
if '--check' in sys.argv and seen: sys.exit('British spelling found. Run: python3 scripts/american_spelling.py --write')
