"""Tests for scripts/check_decisions.py on a made-up Larkway sheet. The build runs this; it takes a second or two.

  python3 tests/test_check_decisions.py                      the certain parts: reading, gaps, the guards
  python3 tests/test_check_decisions.py questions DIR        write the questions for a fresh judge (not one who has seen larkway_expected.json)
  python3 tests/test_check_decisions.py score DIR            score the judge's DIR/judgments.json against larkway_expected.json
"""
import contextlib, io, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
import check_decisions as c
from lib.items import active
from sync_sheet import COLS
ANS = json.loads((ROOT / 'tests/larkway_answers.json').read_text())['answers']
KEY = json.loads((ROOT / 'tests/larkway_expected.json').read_text())


def sheet(path, change=None):
    """Save the answers the way a Claude Docs read is saved."""
    rows = {'1': COLS}
    for n, d in enumerate(active(), 2):
        a = {**{'decision': '', 'by': '', 'status': 'Not assessed'}, **ANS.get(d['id'], {}), **(change or {}).get(d['id'], {})}
        v = {'Item ID (permanent)': d['id'], 'Our decision': a['decision'], 'Decided by': a['by'], 'Is it set up?': a['status']}
        rows[str(n)] = [v.get(col) or None for col in COLS]
    path.write_text(json.dumps([{'type': 'text', 'text': json.dumps({'verdict': 'allow', 'value': {'revision': 1, 'rows': rows}})}]))
    return path


def quiet(f, *a):
    """Run f; return the message it stopped with, or None."""
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            f(*a)
        except SystemExit as e:
            return str(e)


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t).resolve()
        assert quiet(c.prepare, [sheet(t / 's.json')], t) is None
        qs = json.loads((t / 'questions.json').read_text()); g = json.loads((t / 'gaps.json').read_text())
        got = {q['pair'] for q in qs}
        assert got == set(KEY['clash'] + KEY['fits'] + KEY['open']), got ^ set(KEY['clash'] + KEY['fits'] + KEY['open'])
        assert len(g['skipped']) == len(KEY['not_checked'])
        gaps = g['gaps']
        # Pipeline identity is marked Missing and the release pipeline, which is set up, rests on it.
        assert gaps['C071']['kind'] == 'missing' and 'C057' in gaps['C071']['for']
        # Staging is set up but has no written decision: not a gap.
        assert 'C056' not in gaps
        # Nobody has answered this one, and a decided capability rests on it.
        assert any(v['kind'] == 'open' for v in gaps.values())
        # Decided, both sides, neither set up yet: planned work, not a gap.
        assert quiet(c.prepare, [sheet(t / 's.json', {'C057': {'status': 'Missing'}, 'C071': {'decision': 'Short-lived sign-in.'}})], t) is None
        assert 'C057' not in json.loads((t / 'gaps.json').read_text())['gaps'].get('C071', {'for': []})['for']
        # An answer the check does not know, or a part of the sheet left out, stops it.
        assert 'Unknown answers' in quiet(c.prepare, [sheet(t / 's.json', {'C057': {'status': 'Maybe'}})], t)
        half = json.loads(sheet(t / 's.json').read_text()); v = json.loads(half[0]['text']); v['value']['rows'].popitem()
        half[0]['text'] = json.dumps(v); (t / 'half.json').write_text(json.dumps(half))
        assert 'Read every row' in quiet(c.prepare, [t / 'half.json'], t)
        # Results may not land in the repo.
        assert 'inside this repo' in quiet(c.out_dir, ['prepare', '--out', str(ROOT / 'tests')])
        # A quote that is not in the answer, and a question left out, are refused.
        js = [{'pair': q['pair'], 'verdict': 'fits', 'quote_a': q['answer_a'], 'quote_b': q['answer_b'], 'why': '<b>ok</b>'} for q in qs]
        assert quiet(c.check_judgments, qs, js) is None
        assert "not in the group's answer" in quiet(c.check_judgments, qs, [{**js[0], 'quote_a': 'We never said this.'}] + js[1:])
        assert 'not judged' in quiet(c.check_judgments, qs, js[1:])
        quiet(c.prepare, [sheet(t / 's.json')], t)
        (t / 'judgments.json').write_text(json.dumps(js)); assert quiet(c.report, t) is None
        page = (t / 'report.html').read_text()
        assert '&lt;b&gt;ok' in page and '<b>ok</b>' not in page
    print('decision check: all tests passed')


def score(d):
    qs = json.loads((d / 'questions.json').read_text())
    by = c.check_judgments(qs, json.loads((d / 'judgments.json').read_text()))
    wrong = [(k, want, by[k]['verdict'], by[k]['why']) for want in ('clash', 'fits') for k in KEY[want] if by[k]['verdict'] != want]
    wrong += [(k, 'clash or unclear', 'fits', by[k]['why']) for k in KEY['open'] if by[k]['verdict'] == 'fits']
    found = sum(by[k]['verdict'] == 'clash' for k in KEY['clash']); false = sum(by[k]['verdict'] == 'clash' for k in KEY['fits'])
    print(f'planted clashes found: {found} of {len(KEY["clash"])} | false alarms: {false} of {len(KEY["fits"])} that only look like clashes')
    for w in wrong:
        print('differs from the key:', *w, sep=' | ')


if __name__ == '__main__':
    if len(sys.argv) == 3:
        d = Path(sys.argv[2]).resolve()
        if sys.argv[1] == 'questions':
            d.mkdir(parents=True, exist_ok=True); c.prepare([sheet(d / 'sheet.json')], d)
        else:
            score(d)
    else:
        main()
