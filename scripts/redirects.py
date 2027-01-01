"""Write small redirect pages so no old link breaks.

  explain/3-17.html  -> explain/C052.html        current display number (links shared before 22 Dec 2026)
                     Items added after that date never had a number link, so they get none.
  explain/3-9.html   -> the item that holds 3.9 now, or the one it moved to
  explain/C031.html  for a merged, split or retired item: a short note, with links to what replaced it
"""
import html, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import load_all, active, page_name

E = html.escape
OUT = ROOT / 'site/explain'
NUMBER_LINKS_UNTIL = '2026-12-22'


def redirect(target, label):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{E(label)}</title>'
            f'<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}"></head>'
            f'<body style="font-family:system-ui;padding:2rem"><p>This page moved. <a href="{target}">{E(label)}</a></p></body></html>')


def note(d, by_id):
    lc = d['lifecycle']
    links = ''.join(f'<li><a href="{r}.html">{E(by_id[r]["number"])} {E(by_id[r]["name"])}</a></li>' for r in lc['replaced_by']
                    if by_id[r]['lifecycle']['status'] == 'active')
    word = {'merged': 'was merged into the item below', 'split': 'was split into the items below', 'retired': 'was retired'}[lc['status']]
    when = ''
    if lc['date']:
        y, m, dd = lc['date'].split('-')
        when = f" on {int(dd)} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(m)-1]} {y}"
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(d["name"])} ({lc["status"]})</title></head><body style="font-family:\'Public Sans\',system-ui;max-width:640px;margin:3rem auto;padding:0 1rem;color:#1F3B33">'
            f'<p><a href="../index.html">&#8592; Back to the capability map</a></p><h1>{E(d["name"])}</h1>'
            f'<p>This item {word}{when}.' + (f' Reason: {E(lc["reason"])}' if lc['reason'] else '') + '</p>'
            + (f'<ul>{links}</ul>' if links else '') + f'<p style="color:#666">Item {E(d["id"])}, formerly {E(d["number"])}.</p></body></html>')


def resolve(d, by_id, seen=()):
    """Follow replaced_by until an active item. Returns the active item, or None for retired."""
    if d['lifecycle']['status'] == 'active':
        return d
    if not d['lifecycle']['replaced_by'] or d['id'] in seen:
        return None
    return resolve(by_id[d['lifecycle']['replaced_by'][0]], by_id, seen + (d['id'],))


def main():
    items = load_all()
    by_id = {d['id']: d for d in items}
    # Number links were shared only before 22 Dec 2026. An item added later has none to keep alive.
    act = [d for d in active(items) if d['lifecycle']['history'][0]['date'] <= NUMBER_LINKS_UNTIL]
    taken = {page_name(d['number']) for d in act}
    n = 0
    for d in act:                                     # current number -> canonical page
        (OUT / page_name(d['number'])).write_text(redirect(d['id'] + '.html', f'{d["number"]} {d["name"]}')); n += 1
    for d in items:
        if d['lifecycle']['status'] != 'active':      # retired, merged or split: explain what happened
            (OUT / (d['id'] + '.html')).write_text(note(d, by_id)); n += 1
        tgt = resolve(d, by_id)
        for old in d['previous_numbers'] + ([d['number']] if d['lifecycle']['status'] != 'active' else []):
            f = page_name(old)
            if f in taken:                            # that number belongs to a different item now
                continue
            dest = (tgt['id'] if tgt else d['id']) + '.html'
            (OUT / f).write_text(redirect(dest, f'{tgt["number"]} {tgt["name"]}' if tgt else d['name'])); taken.add(f); n += 1
    print(f'wrote {n} redirect and notice pages')


if __name__ == '__main__':
    main()
