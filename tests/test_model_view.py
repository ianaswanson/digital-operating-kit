"""Tests for scripts/model_view.py on made-up answers. The build runs this; it takes a second or two."""
import contextlib, datetime, io, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
import model_view as m
from lib.items import active
from sync_sheet import COLS

TODAY = datetime.date.today()
AGO = lambda days: {'date': (TODAY - datetime.timedelta(days=days)).isoformat()}     # the way a live read gives a date


def sheet(path, cells):
    rows = {'1': COLS}
    for n, d in enumerate(active(), 2):
        v = {'Item ID (permanent)': d['id'], 'Is it set up?': 'Not assessed', **cells.get(d['id'], {})}
        rows[str(n)] = [v.get(c) for c in COLS]
    path.write_text(json.dumps([{'type': 'text', 'text': json.dumps({'verdict': 'allow', 'value': {'revision': 7, 'rows': rows}})}]))
    return str(path)


def run(*a):
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            m.main(list(a))
        except SystemExit as e:
            return str(e.code)


def state(page, i):
    if f'<span id="{i}">' in page:
        return 'open'
    return page.split(f'<tr id="{i}">')[1].split('class="s ')[1].split('"')[0] if f'<tr id="{i}">' in page else None


high = next(d['id'] for d in active() if d['id'] == 'C036' and d['risk']['level'] == 'High')
with tempfile.TemporaryDirectory() as t:
    t = Path(t).resolve(); D, S, P, L = 'Our decision', 'Is it set up?', 'How we know it works', 'Last checked'
    s = sheet(t / 's.json', {
        'C036': {D: {'markdown': '**One** approval <script>x</script>'}, 'Decided by': {'user': 'u', 'name': 'Omar'}, S: 'Have it', P: 'The log', L: AGO(30)},
        'C054': {D: 'Tests first.', S: 'Have it', P: 'Checks', L: AGO(120)},          # high risk: too old after 3 months
        'C057': {D: 'Ship when green.', S: 'Have it', P: 'Log', L: 'last spring'},      # a date nobody can read is too old
        'C035': {S: 'Have it'},
        'C070': {D: 'Work sign-in.', S: 'Partial'},
        'C101': {S: 'Missing'},
        'C139': {'Notes': 'Does not apply to us: no website'},
        'C221': {D: 'We do this anyway.', S: 'Missing'}})
    assert run(s, '--name', 'A & B', '--group', 'https://x/workshop.html#group=staff_users', '--out', str(t)) is None
    page = (t / 'model.html').read_text()
    assert [state(page, i) for i in ('C036', 'C054', 'C057', 'C035', 'C070', 'C101')] == ['proven', 'place', 'place', 'place', 'chosen', 'open']
    assert '<script>x' not in page and 'One approval &lt;script&gt;' in page and 'Decided by Omar' in page and 'How A &amp; B works' in page
    assert state(page, 'C139') is None and 'Does not apply to us' in page
    # Traits leave capabilities out, but never one the group has answered.
    off = [d['id'] for d in active() if not m.applies(d['fit'], {'staff_users'})]
    assert len(off) > 20 and all(state(page, i) is None for i in off if i != 'C221') and state(page, 'C221') == 'chosen'
    # The kit's own notes never rule anything out, and error cells and retired items are reported.
    kit = sheet(t / 'k.json', {d['id']: {'Notes': d.get('notes') or ''} for d in active()})
    assert run(kit, '--name', 'A', '--out', str(t)) is None and 'Does not apply to us' not in (t / 'model.html').read_text()
    # A longer limit, set by the group, brings old proof back.
    assert run(s, '--name', 'A', '--months', '6,6,12', '--out', str(t)) is None
    assert state((t / 'model.html').read_text(), 'C054') == 'proven'
    # Bad input stops it, and nothing lands in the repo.
    assert 'not known' in run(s, '--name', 'A', '--group', 'big_team', '--out', str(t))
    assert 'inside this repo' in run(s, '--name', 'A', '--out', str(ROOT / 'tests'))
    if Path(str(ROOT).upper()).exists():      # a Mac ignores capitals in a path; Linux does not
        assert 'inside this repo' in run(s, '--name', 'A', '--out', str(ROOT / 'tests').upper())
    assert 'three numbers' in run(s, '--name', 'A', '--months', '3', '--out', str(t))
assert m.to_date('46096') == m.to_date('2026-03-15') == m.to_date('3/15/2026 10:00') == m.to_date('15 March 2026') == m.to_date('3/15/26') == datetime.date(2026, 3, 15) and m.to_date('soon') is None and m.to_date('9999-01-01') is None
assert m.add_months(datetime.date(2026, 11, 30), 3) == datetime.date(2027, 2, 28)
assert m.plain({'markdown': r'Pay \$3 \(max\) *now*'}) == 'Pay $3 (max) now' and m.plain([None, {'user': 'u', 'name': 'A'}]) == 'A'
print('model view: all tests passed')
