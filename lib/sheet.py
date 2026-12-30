"""Read the Inventory sheet: saved results of the Claude Docs `read` tool (JSON), or the sheet's own .xlsx download."""
import json, re
from pathlib import Path


def plain(c):
    """A cell as plain text, a number or a date. A read of the live sheet wraps dates, people, formulas and styled text in objects."""
    if isinstance(c, list):
        return ', '.join(str(plain(x)) for x in c if plain(x) not in (None, ''))
    if not isinstance(c, dict):
        return c
    if 'markdown' in c:
        return re.sub(r'\\([^\w\s])', r'\1', re.sub(r'(?<!\\)\*{1,2}|~~|</?u>|\[([^\]]*)\]\([^)]*\)', lambda m: m.group(1) or '', c['markdown']))
    for k in ('value', 'date', 'dateTime', 'time', 'name', 'shown', 'number', 'user'):
        if k in c:
            return plain(c[k])
    return c['error'] if 'error' in c else str(c)     # an error shows as the sheet shows it, such as #REF!


def read(files):
    """Return ({row number: [cells]}, {revisions}). Row 1 is the header."""
    rows, revs = {}, set()
    for f in files:
        if str(f).endswith('.xlsx'):
            import openpyxl
            ws = openpyxl.load_workbook(f, data_only=True)['Inventory']
            rows.update({i: list(r) for i, r in enumerate(ws.iter_rows(values_only=True), 1)})
            continue
        data = json.loads(Path(f).read_text())
        for text in ([p['text'] for p in data] if isinstance(data, list) else [json.dumps(data)]):
            if text.lstrip().startswith('{"verdict"'):
                v = json.loads(text)['value']; revs.add(v['revision'])
                rows.update({int(n): [plain(c) for c in r] for n, r in v['rows'].items()})
    return rows, revs
