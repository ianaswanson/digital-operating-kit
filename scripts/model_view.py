"""One page that shows a group's digital operating model: what it chose, what is really in place, and what is missing.

  python3 scripts/model_view.py SHEET [SHEET2 ...] --name "Larkway" --group GROUP --out DIR
  python3 scripts/model_view.py sample        builds site/model-sample.html from model/larkway.json (the build runs this)

SHEET is the sheet's .xlsx download, or saved Claude Docs reads of A1:AF80, A81:AF160 and A161:AF260 (see sheet_edits.py).
GROUP says which capabilities apply: the link from the workshop page after the group ticked its answers (it ends in #group=...),
  a preset name from traits/traits.json such as government-team, or the traits with commas between them. Without it, all of them count.
DIR belongs to the group. It must be outside this repo: a group's answers never live here.
--months 3,6,12  how old proof may be for high, medium and low risk. Match D4 to D6 on the sheet's "This week" tab.

The page is a snapshot. The sheet stays the current version: change an answer there and run this again.
Each capability is in one state, the same way the "This week" tab counts:
  proven   marked Have it, with proof that was checked recently enough
  place    marked Have it, but with no proof, or proof that is too old
  chosen   a written decision, but not marked Have it
  open     none of these
A capability counts as not applying if its Notes say "Does not apply to us" and it has no decision.
"""
import calendar, collections, datetime, html, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
from lib.items import active, applies, load_traits, num_key
from lib.sheet import plain, read
from check_decisions import answers, day, out_dir, ruled_out

E = html.escape
STATES = [('proven', 'In place, with recent proof'), ('place', 'In place, no recent proof'), ('chosen', 'Decided, not in place yet'), ('open', 'Not decided')]
RISK = {'High': 0, 'Medium': 1, 'Low': 2}
KEY, GAPS = 2, 5     # decisions shown per area, and gaps per list, on the first page


def to_date(s):
    """A date from the sheet, or None if it cannot be read (which counts as too old)."""
    s = re.sub(r'[T ]\d{1,2}:\d{2}.*$', '', str(s or '').strip())
    if re.fullmatch(r'\d{5}(\.\d+)?', s):      # a day number
        return datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(s)))
    for f in ('%Y-%m-%d', '%Y/%m/%d', '%m/%d/%Y', '%m/%d/%y', '%b %d, %Y', '%B %d, %Y', '%d %b %Y', '%d %B %Y', '%d-%b-%Y'):
        try:
            d = datetime.datetime.strptime(s, f).date()
            return d if 1990 < d.year < 2100 else None
        except ValueError:
            pass


def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    return datetime.date(d.year + y, m + 1, min(d.day, calendar.monthrange(d.year + y, m + 1)[1]))


def traits(arg):
    T = load_traits(); known = [t['id'] for t in T['traits']]
    arg = arg.split('#group=')[-1].strip()
    for p in T['presets']:
        if arg in (p['id'], p['name']):
            return {k for k, v in p['traits'].items() if v}
    on = {t.strip() for t in arg.split(',') if t.strip()}
    if not on or on - set(known):
        sys.exit(f'--group: not known: {", ".join(sorted(on - set(known))) or "(empty)"}. Use a workshop link, one of {", ".join(p["id"] for p in T["presets"])}, or any of {", ".join(known)}')
    return on


def model(ans, on, today, months=(3, 6, 12)):
    """[{item, state, answer, ...}] for each capability that applies, and the ones the group ruled out."""
    limit = dict(zip(RISK, months)); rows, out = [], []
    for d in active():
        a = ans[d['id']]
        said = bool(a['decision'] or a['status'] in ('have it', 'partial', 'partly'))
        if ruled_out(a):
            out.append(d); continue
        if on is not None and not applies(d['fit'], on) and not said:
            continue
        when = to_date(a['checked'])
        fresh = bool(a['proof'] and when and add_months(when, limit[d['risk']['level']]) >= today)
        state = ('proven' if fresh else 'place') if a['status'] == 'have it' else 'chosen' if a['decision'] else 'open'
        rows.append({'d': d, 'state': state, 'when': when, **a})
    needed = collections.Counter(x for r in rows for x in r['d']['practice']['depends_on'])     # only what is on the page
    for r in rows:
        r['rests'] = needed[r['d']['id']]
    return rows, out


CSS = """:root{--bg:#EEF1EF;--card:#fff;--ink:#1F3B33;--soft:#54645D;--line:#D3DCD7;--c1:#174E3E;--c2:#5A9C85;--edge:#174E3E;--no:#75857D;--link:#2F6F98}
html[data-theme=dark]{--bg:#0F1513;--card:#1A2320;--ink:#E4ECE8;--soft:#A9B8B1;--line:#33423B;--c1:#A6E3CC;--c2:#4C8C75;--edge:#A6E3CC;--no:#75857D;--link:#8CC4E6}
@media(prefers-color-scheme:dark){html:not([data-theme]){--bg:#0F1513;--card:#1A2320;--ink:#E4ECE8;--soft:#A9B8B1;--line:#33423B;--c1:#A6E3CC;--c2:#4C8C75;--edge:#A6E3CC;--no:#75857D;--link:#8CC4E6}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 'Public Sans',system-ui,sans-serif}main{max-width:1240px;margin:0 auto;padding:26px 24px 80px}
a{color:var(--link)}h1{font-size:32px;line-height:1.15;margin:0}h2{font-size:24px;margin:44px 0 6px}h3{font-size:15px;line-height:1.25;margin:0}.soft{color:var(--soft)}.small{font-size:14px}p{margin:6px 0 12px}
.po{display:none}.note{background:var(--card);border-left:4px solid #F4C766;padding:10px 14px;border-radius:0 10px 10px 0;margin:0 0 18px}
.nums{display:flex;gap:26px;flex-wrap:wrap;margin:14px 0 12px}.nums div{font-size:14px;color:var(--soft)}.nums b{display:block;font-size:30px;line-height:1.1;color:var(--ink)}
.legend{display:flex;flex-wrap:wrap;gap:6px 20px;margin:0 0 12px;font-size:14px}.legend span{display:flex;align-items:center;gap:7px}
.s{display:block;width:13px;height:13px;border-radius:3px;border:2px solid var(--edge);flex:none}.s.proven{background:var(--c1)}.s.place{background:var(--c2);border-color:var(--c2)}.s.chosen{background:transparent}.s.open{border:1.5px dashed var(--no)}
.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}.area{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:11px 12px;min-width:0}
.sq{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0 4px;padding:0;list-style:none}.sq a{display:block;border-radius:3px}.sq a:hover,.sq a:focus-visible{outline:2px solid var(--link);outline-offset:2px}
.cnt{font-size:12.5px;color:var(--soft);margin:0 0 6px}.kd{margin:0 0 7px;font-size:13px;line-height:1.35}.kd b{display:flex;gap:6px;align-items:flex-start;font-size:12.5px}.kd .s{width:10px;height:10px;margin-top:3px;border-radius:2px}.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.skip:not(:focus){position:absolute;left:-999px}.area{position:relative}.kd>span{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.gaps{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:10px}.gaps ol{margin:6px 0 0;padding-left:20px;font-size:13.5px;line-height:1.4}.gaps li{margin:2px 0}
table{width:100%;border-collapse:collapse;background:var(--card);font-size:15px;margin:8px 0}th,td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid var(--line)}th{font-size:13px;color:var(--soft)}
td:nth-child(1){width:23%}td:nth-child(3){width:14%}td:nth-child(4){width:27%}.st{display:flex;gap:7px;align-items:flex-start}.st .s{margin-top:5px}p span:target,tr:target td{background:var(--line)}
@media screen and (max-width:1000px){.grid{grid-template-columns:repeat(2,1fr)}}
@media screen and (max-width:640px){.grid,.gaps{grid-template-columns:1fr}thead{display:none}tr{display:block;border-bottom:1px solid var(--line);padding:8px 0}td,td:nth-child(n){display:block;width:auto;border:0;padding:3px 12px}}
@page{size:letter landscape;margin:9mm}
@media print{html:root{--bg:#fff;--card:#fff;--ink:#000;--soft:#444;--line:#bbb;--c1:#1F5F4C;--c2:#5A9C85;--edge:#1F5F4C;--no:#777;--link:#000}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
#themebtn,.noprint,.skip{display:none!important}.po{display:inline}main{max-width:none;padding:0}body{font-size:11px}h1{font-size:19px}.one{break-after:page}.nums{margin:5px 0;gap:22px}.nums b{font-size:18px}.nums div,.legend{font-size:10px}.legend{margin:0 0 6px}p{margin:2px 0 4px}.small{font-size:10px}
.s{width:9px;height:9px;border-width:1.5px;border-radius:2px}.grid,.gaps{gap:5px}.gaps{margin-top:5px}.area{padding:5px 7px;border-radius:5px;break-inside:avoid}h3{font-size:10.5px}.sq{gap:2.5px;margin:4px 0 2px}.cnt{font-size:8.5px;margin:0 0 3px}.kd{font-size:8.8px;line-height:1.25;margin:0 0 3px}.kd b{font-size:8.8px;gap:4px}.kd .s{width:7px;height:7px;margin-top:2px}
.gaps ol{font-size:9px;line-height:1.3;margin:2px 0 0;padding-left:14px}.gaps li{margin:0}h2{font-size:15px;margin:12px 0 2px;break-after:avoid}table{font-size:10px}th,td{padding:4px 6px}th{font-size:9px}tr{break-inside:avoid}a{text-decoration:none;color:inherit}}
"""


def render(name, rows, ruled_out, today, revs=(), base='', note='', fitted=True):
    order = sorted(rows, key=lambda r: num_key(r['d']['number']))
    areas = list(dict.fromkeys(r['d']['area'] for r in order))
    n = collections.Counter(r['state'] for r in rows)
    first = lambda r: (RISK[r['d']['risk']['level']], -r['rests'], num_key(r['d']['number']))
    word = dict(STATES)
    title = lambda r: E(r['d']['number'] + ' ' + r['d']['name'])

    def area(a):
        mine = [r for r in order if r['d']['area'] == a]
        c = collections.Counter(r['state'] for r in mine)
        sq = ''.join(f'<li><a href="#{r["d"]["id"]}" title="{title(r)}: {word[r["state"]].lower()}" aria-label="{title(r)}: {word[r["state"]].lower()}"><span class="s {r["state"]}"></span></a></li>' for r in mine)
        key = sorted((r for r in mine if r['decision']), key=first)[:KEY]
        kd = ''.join(f'<p class="kd"><b><i class="s {r["state"]}" title="{word[r["state"]]}"></i><span class="nm">{E(r["d"]["name"])}<span class="vh"> ({word[r["state"]].lower()})</span></span></b><span>{E(r["decision"])}</span></p>' for r in key) or '<p class="kd soft">Nothing decided here yet.</p>'
        return f'<div class="area"><h3>{E(a)}</h3><ul class="sq">{sq}</ul><p class="cnt">{c["proven"] + c["place"]} of {len(mine)} in place</p>{kd}</div>'

    def gaps(state, h, sub, none):
        hit = sorted((r for r in rows if r['state'] == state and r['d']['risk']['level'] == 'High'), key=first)
        li = ''.join(f'<li><a href="#{r["d"]["id"]}">{title(r)}</a>' + (f' <span class="soft">(supports {r["rests"]} other{"s" if r["rests"] > 1 else ""})</span>' if r['rests'] else '') + '</li>' for r in hit[:GAPS])
        more = f' Showing {GAPS} of {len(hit)}.' if len(hit) > GAPS else ''
        return f'<div class="area"><h3>{h}</h3><p class="cnt">{sub}{more}</p>' + (f'<ol>{li}</ol>' if hit else f'<p class="kd">{none}</p>') + '</div>'

    def name_of(r):
        return f'<a href="{E(base)}explain/{r["d"]["id"]}.html">{title(r)}</a>' if base is not None else title(r)

    def line(r):
        d = r['d']; nm = name_of(r)
        proof = E(r['proof']) + (f'<br><span class="soft small">Checked {day(r["when"].isoformat())}</span>' if r['proof'] and r['when'] else '<br><span class="soft small">No date</span>' if r['proof'] else '')
        text = E(r['decision']) or '<span class="soft">' + 'In place, but nobody has written down the choice' + '</span>'
        by = f'<br><span class="soft small">Decided by {E(r["by"])}</span>' if r['by'] and r['decision'] else ''
        high = ' <span class="soft small">High risk</span>' if d['risk']['level'] == 'High' else ''
        return f'<tr id="{d["id"]}"><td><b>{nm}</b>{high}</td><td>{text}{by}</td><td><span class="st"><span class="s {r["state"]}"></span>{word[r["state"]]}</span></td><td>{proof}</td></tr>'

    def table(a):
        mine = [r for r in order if r['d']['area'] == a and r['state'] != 'open']
        left = [r for r in order if r['d']['area'] == a and r['state'] == 'open']
        rest = ', '.join(f'<span id="{r["d"]["id"]}">{name_of(r)}{" (high risk)" if r["d"]["risk"]["level"] == "High" else ""}{" (partly there)" if r["status"] in ("partial", "partly") else ""}</span>' for r in left)
        rest = f'<p class="small"><b>Not decided:</b> {rest}.</p>' if left else ''
        if not mine:
            return f'<h2>{E(a)}</h2>{rest}'
        return f'<h2>{E(a)}</h2><table><thead><tr><th>Capability</th><th>What we decided</th><th>Where it stands</th><th>How we know it works</th></tr></thead><tbody>{"".join(line(r) for r in mine)}</tbody></table>{rest}'

    decided = sum(bool(r['decision']) for r in rows)
    ver = f', version {", ".join(map(str, revs))}' if revs else ''
    gone = f'<h2>Does not apply to us</h2><p>{E(", ".join(d["number"] + " " + d["name"] for d in ruled_out))}.</p>' if ruled_out else ''
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>How {E(name)} works</title>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;700;800&display=swap" rel="stylesheet"><style>{CSS}</style></head><body><a class="skip" href="#all">Skip to the full list</a><main><section class="one">{note}
<h1>How {E(name)} works</h1><p class="soft small">Our digital operating model on {day(today.isoformat())}, taken from the sheet{ver}. The sheet is the current version.</p>
<div class="nums"><div><b>{len(rows)}</b>capabilities {'apply to us' if fitted else 'in the full list'}</div><div><b>{decided}</b>have a written decision</div><div><b>{n['proven'] + n['place']}</b>are in place</div><div><b>{n['proven']}</b>have recent proof that they work</div></div>
<div class="legend">{''.join(f'<span><span class="s {k}"></span>{v}</span>' for k, v in STATES)}</div>
<p class="soft small">One square is one capability. Each area shows {KEY} of its decisions: high risk first, then the ones that support the most others. The full list <span class="noprint">is further down</span><span class="po">follows</span>.</p>
<div class="grid">{''.join(area(a) for a in areas)}</div>
<div class="gaps">{gaps('chosen', 'Decided, but not in place yet', 'High risk only. The ones that support the most others come first.', 'None right now.')}{gaps('place', 'In place, but no recent proof', 'High risk only. Nobody has shown lately that these work.', 'None right now.')}{gaps('open', 'Not decided', 'High risk only. The ones that support the most others come first.', 'None. Every high-risk capability is decided or in place.')}</div></section>
<div id="all">{''.join(table(a) for a in areas)}{gone}</div></main></body></html>"""


def sample():
    g = json.loads((ROOT / 'model/larkway.json').read_text())
    known = {d['id'] for d in active()}
    if set(g['answers']) - known:
        sys.exit(f'model/larkway.json: not active items: {sorted(set(g["answers"]) - known)}')
    blank = {'decision': '', 'by': '', 'status': '', 'proof': '', 'checked': '', 'notes': ''}
    ans = {i: {**blank, **g['answers'].get(i, {})} for i in known}
    for a in ans.values():
        a['status'] = a['status'].lower()
    today = datetime.date.fromisoformat(g['as_of'])
    rows, out = model(ans, set(g['traits']), today)
    note = '<p class="note noprint"><b>This is a sample.</b> Larkway is a fictional ride-hailing app, about four months after a big launch. A group gets a page like this from its own sheet after <a href="workshop.html">the design workshop</a>.</p>'
    (ROOT / 'site/model-sample.html').write_text(render(g['group'], rows, out, today, note=note))
    print('model sample:', dict(collections.Counter(r['state'] for r in rows)))


def main(argv):
    if argv == ['sample']:
        return sample()
    opt = {}
    rest = list(argv)
    for k in ('--name', '--group', '--months', '--out'):
        if k in rest:
            i = rest.index(k)
            if i + 1 >= len(rest):
                sys.exit(f'{k} needs a value')
            opt[k] = rest[i + 1]; del rest[i:i + 2]
    if not rest or '--name' not in opt or any(a.startswith('--') for a in rest):
        sys.exit(__doc__)
    out = out_dir(argv)
    try:
        months = [int(x) for x in opt.get('--months', '3,6,12').split(',')]
        assert len(months) == 3
    except (ValueError, AssertionError):
        sys.exit('--months takes three numbers, such as 3,6,12')
    on = traits(opt['--group']) if '--group' in opt else None
    cells, revs = read(rest)
    ans = answers(cells)
    lost = sorted({d['id'] for d in active()} - set(ans))
    if lost:
        sys.exit(f'{len(lost)} items are not in what was read (first: {lost[0]}). Read every row of the sheet.')
    today = datetime.date.today()
    label = lambda i: f'{i} ({ans[i]["decision"][:60] or ans[i]["status"]})'
    known = {d['id'] for d in active()}
    for i in sorted(set(ans) - known):
        print('Not shown, because the kit no longer lists it:', label(i))
    for i, a in sorted(ans.items()):
        if a['checked'] and not to_date(a['checked']):
            print(f'{i}: cannot read the date "{a["checked"]}" under Last checked, so its proof counts as old')
        if a['decision'].startswith('#'):
            print(f'{i}: "Our decision" shows an error, {a["decision"]}')
    rows, ruled = model(ans, on, today, months)
    (out / 'model.html').write_text(render(opt['--name'], rows, ruled, today, sorted(revs), base=None, fitted=on is not None))
    n = collections.Counter(r['state'] for r in rows)
    print(f'{len(rows)} capabilities | {", ".join(f"{n[k]} {v.lower()}" for k, v in STATES)} | {out}/model.html')


if __name__ == '__main__':
    main(sys.argv[1:])
