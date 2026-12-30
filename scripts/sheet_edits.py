"""Compare the live sheet with items/ and print the edits that bring the sheet in line. Changes nothing itself.

  python3 scripts/sheet_edits.py READ.json [READ2.json ...] [--out edits.json]

READ.json is the saved result of the Claude Docs `read` tool on the Inventory sheet, payload
{"kind": "readCells", "sheet": "Inventory", "range": "A1:AD80"}, then "A81:AD160" and "A161:AD260". Read all rows, in as many files as needed.
Run it before an update to get the edits, and again on a fresh read afterward: it must say "differences 0".

How to apply the edits (Claude Docs `update`, engine "workbook", payload {"kind": "applyEdits", "base": <revision>, "edits": [...]}):
- At most 64 edits a call. Each call returns the new revision, which is the base of the next one.
- "Is it set up?", Phase and "How sure are we?" belong to the team. They are listed separately and are never in the edits.
- Our decision, Decided by, Date decided, How we know it works and Last checked are the group's own answers. They are only counted, never compared or edited.
- A Notes cell where the group wrote "Does not apply to us" is left alone.
- New rows go in as one writeCells below the last row. Copy columns G, K:L, N and T:V from existing rows onto them first
  (copyCells), or they will have no drop-down lists.
- Delete the row of a merged or retired item last, and only after checking that the team has recorded nothing in it.
"""
import csv, json, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
from lib.sheet import read
from sync_sheet import COLS, OWN as OWN_COLS, ASSESS
N = len(COLS)
L = [(chr(64 + i // 26) if i >= 26 else '') + chr(65 + i % 26) for i in range(N)]
TEAM = {COLS.index(c) for c in ASSESS}
OWN = {COLS.index(c) for c in OWN_COLS}
ID = COLS.index('Item ID (permanent)')


def main(argv):
    out = argv[argv.index('--out') + 1] if '--out' in argv else None
    files = [a for a in argv if a != '--out' and a != out]
    if not files:
        sys.exit(__doc__)
    rows, revs = read(files)
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, str(ROOT / 'scripts/sync_sheet.py'), 'rows', d + '/r.csv'], check=True, stdout=subprocess.DEVNULL)
        with open(d + '/r.csv') as fh:
            want = {r[ID]: r for r in csv.reader(fh) if r[ID].startswith('C')}
    if [str(c) for c in rows.get(1, [])] != COLS:
        sys.exit(f'The header row does not match COLS in sync_sheet.py. Fix that first, or the edits land in the wrong columns.\nSheet: {rows.get(1)}')
    have, decided = {}, 0
    for n, r in rows.items():
        r = ['' if c is None else str(c) for c in r] + [''] * N
        if n > 1 and r[ID]:
            have[r[ID]] = (n, r[:N])
            decided += bool(r[COLS.index('Our decision')])
    edits, team, cells = [], [], 0
    for cid, (n, r) in have.items():
        if cid not in want:
            continue
        run = []
        for i in range(N):
            if i in OWN or r[i] == want[cid][i] or (COLS[i] == 'Notes' and 'does not apply to us' in r[i].lower()):
                continue
            cells += 1
            if i in TEAM:
                team.append((f'{L[i]}{n}', cid, r[i], want[cid][i])); continue
            if run and run[-1][-1] == i - 1:
                run[-1].append(i)
            else:
                run.append([i])
        edits += [{'kind': 'writeCells', 'sheet': 'Inventory', 'topLeft': f'{L[x[0]]}{n}', 'rows': [[want[cid][i] or None for i in x]]} for x in run]
    print('sheet revisions read', sorted(revs), '| rows', len(have), 'of', len(want), 'items | differences', cells)
    print('decisions the group has recorded (left alone):', decided)
    print('rows to delete (check them first):', [(k, have[k][0]) for k in have if k not in want])
    print('items to add:', sorted(k for k in want if k not in have))
    for t in team:
        print('team column differs, decide by hand:', *t)
    if out:
        Path(out).write_text(json.dumps({'edits': edits, 'new_rows': [[c or None for c in want[k]] for k in sorted(want) if k not in have]}, ensure_ascii=False, indent=1))
        print(len(edits), 'edits written to', out)


main(sys.argv[1:])
