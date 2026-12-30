"""The "This week" tab of the team's sheet: what to fix first. Prints the edits that build it, as JSON.

  python3 scripts/weekly_view.py            edits that add the tab after Inventory
  python3 scripts/weekly_view.py formula    only the list's formula

The list is one live formula. It reads the Inventory tab, whose columns it finds here by their place in COLS
(scripts/sync_sheet.py), so if columns move in COLS, print and write the formula again. In the sheet itself, formulas
follow columns that people move. The month limits are cells the team can change: D4:D6.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sync_sheet import COLS

TAB = 'This week'
GROUPS = ['Decided, but not set up', 'Set up, but no proof', 'Proof is too old or has no date']
SHOWN = ['Risk level', 'Capability', 'Who does the work', 'Our decision', 'Is it set up?', 'One thing to measure', 'How we know it works', 'Last checked']
HEAD = ['What is missing'] + SHOWN
WIDTHS = [210, 90, 270, 170, 320, 120, 300, 320, 110]


def col(name):
    n, s = COLS.index(name) + 1, ''
    while n:
        n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return f'Inventory!${s}$2:${s}'


def formula():
    return ('=LET('
            f'cap, {col("Capability")}, risk, {col("Risk level")}, status, {col("Is it set up?")}, '
            f'decided, TRIM({col("Our decision")})<>"", proof, TRIM({col("How we know it works")})<>"", checked, {col("Last checked")}, '
            'months, IF(risk="High", $D$4, IF(risk="Medium", $D$5, $D$6)), '
            'old, IFERROR(EDATE(checked, months)<TODAY(), TRUE), '
            'kind, IF(cap="", 0, IF(status="Have it", IF(proof, IF(old, 3, 0), 2), IF(decided, 1, 0))), '
            'rank, IF(risk="High", 1, IF(risk="Medium", 2, 3)), '
            f'label, IF(kind=1, "{GROUPS[0]}", IF(kind=2, "{GROUPS[1]}", "{GROUPS[2]}")), '
            f'rows, HSTACK(label, {", ".join(col(c) for c in SHOWN)}), '
            'IF(SUMPRODUCT((kind>0)*1)=0, "Nothing to fix yet. Capabilities show up here once the Inventory tab has decisions in it.", '
            'SORTBY(FILTER(rows, kind>0), FILTER(kind, kind>0), 1, FILTER(rank, kind>0), 1)))')


def edits():
    f = lambda ranges, **k: {'kind': 'formatCells', 'sheet': TAB, 'ranges': ranges, 'format': k}
    limit = lambda r: f'{r} risk: proof is too old after this many months'
    return [
        {'kind': 'addSheet', 'name': TAB},
        {'kind': 'moveSheets', 'sheets': [TAB], 'afterSheet': 'Inventory'},
        {'kind': 'writeCells', 'sheet': TAB, 'topLeft': 'A1', 'rows': [['What to fix first']]},
        {'kind': 'writeCells', 'sheet': TAB, 'topLeft': 'A2', 'rows': [['This list updates itself from the Inventory tab. Change answers there, not here.']]},
        {'kind': 'writeCells', 'sheet': TAB, 'topLeft': 'A4', 'rows': [
            [g, f'=COUNTIF($A$9:$A, A{4 + i})', limit(r), m] for i, (g, r, m) in enumerate(zip(GROUPS, ['High', 'Medium', 'Low'], [3, 6, 12]))]},
        {'kind': 'writeCells', 'sheet': TAB, 'topLeft': 'A8', 'rows': [HEAD]},
        {'kind': 'writeCells', 'sheet': TAB, 'topLeft': 'A9', 'rows': [[formula()]]},
        {'kind': 'setCellTable', 'sheet': TAB, 'cellTable': {'columns': 'A:I', 'headerRows': '8', 'footerRows': None}},
        f(['A1'], font={'bold': True}),
        f(['A8:I8'], fillColor={'kind': 'rgb', 'hex': '#f3f3f3'}),
        f(['D4:D6'], fillColor={'kind': 'standard', 'hue': 'yellow', 'shade': 100}),
        f(['I9:I1000'], numberFormat={'pattern': 'm/d/yyyy'}),
        f(['C4:C6', 'C9:I1000'], alignment={'wrap': 'wrap'}),
        *[{'kind': 'setColumnWidths', 'sheet': TAB, 'columns': chr(65 + i), 'widthInPixels': w} for i, w in enumerate(WIDTHS)],
        {'kind': 'setSheetSettings', 'sheet': TAB, 'settings': {'lastFrozenRow': 8}},
    ]


if __name__ == '__main__':
    print(formula() if sys.argv[1:] == ['formula'] else json.dumps(edits(), indent=1))
