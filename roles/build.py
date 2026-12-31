"""Render site/roles.html: every role, whether an agent can take it on, and the items it decides, does the work for, approves or helps with."""
import base64, html, json, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import active, load_roles, role_id

E = html.escape
INK, QUIET = "#1F3B33", "#5B6B64"
items = active()
ROLES = load_roles()
GROUPS = ['Team', 'Leadership', 'Partner']
AGENT_CLS = {'Agent can do much of it, human reviews': 'a2', 'Agent assists': 'a1', 'Human only': 'a0'}


def link(d):
    return f'<a href="explain/{d["id"]}.html"><b>{E(d["number"])}</b> {E(d["name"])}</a>'


def on(field):
    """role id -> the items where that role is the answer (alone, as the usual pick, or leading the team)"""
    return {k: [d for d in items if d['roles'][field] and role_id(d['roles'][field]) == k] for k in ROLES}


decides, does, approves = on('decides'), on('does'), on('approves')
helps = {k: [d for d in items if k in d['roles']['works_with']] for k in ROLES}
PARTS = [('Decides', decides, 'decides'), ('Does the work', does, 'does'), ('Gives approval', approves, 'approves'), ('Helps', helps, None)]
KIND = {'pick': 'pick someone, often this role', 'team': 'the team, led by this role'}


def li(d, field):
    kind = KIND.get(d['roles'][field].split(':')[0]) if field and ':' in d['roles'][field] else ''
    return f'<li>{link(d)}' + (f' <span class="by">{kind}</span>' if kind else '') + '</li>'


PICS = ROOT / 'roles/portraits'  # <role id>.webp; a role without one simply shows no picture
shutil.rmtree(ROOT / 'site/portraits', ignore_errors=True)  # older builds copied the pictures here


def portrait(k):
    """The picture says nothing the text does not, so its alt text is empty. It is built into the page (about 7 KB each) to keep the number of files in site/ down."""
    pic = PICS / f'{k}.webp'
    return f'<img src="data:image/webp;base64,{base64.b64encode(pic.read_bytes()).decode()}" alt="" width="112" height="112">' if pic.exists() else ''


rows, secs = [], []
for g in GROUPS:
    secs.append(f'<h2>{E(g)}</h2>')
    for k, r in ROLES.items():
        if r['group'] != g:
            continue
        rows.append(f'<tr><td><a href="#r-{k}">{E(r["name"])}</a></td>' + ''.join(f'<td class="n">{len(m[k]) or ""}</td>' for _, m, _ in PARTS)
                    + f'<td><span class="ag {AGENT_CLS[r["agent"]]}">{E(r["agent"])}</span></td></tr>')
        cols = ''.join(f'<div><h4>{t} ({len(m[k])})</h4><ul>{"".join(li(d, f) for d in m[k])}</ul></div>' for t, m, f in PARTS if m[k])
        secs.append(f'<section class="role" id="r-{k}"><div class="top">{portrait(k)}<div><h3>{E(r["name"])}</h3><p>{E(r["purpose"])}</p>'
                    f'<p class="meta"><span class="ag {AGENT_CLS[r["agent"]]}">{E(r["agent"])}</span></p></div></div><div class="cols">{cols}</div></section>')

busy = sum(len(decides[k]) for k in ('pl', 'tl', 'plat'))
approved = sum(1 for d in items if d['roles']['approves'])
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Roles, who does what: Digital Operating Kit</title>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;800&display=swap" rel="stylesheet">
<style>
body{{margin:0;background:#EEF1EF;font-family:'Public Sans',system-ui,sans-serif;color:{INK};line-height:1.5}}
.page{{max-width:1080px;margin:0 auto;padding:28px 24px 60px}}
h1{{font-size:34px;margin:8px 0 6px}} h2{{margin:36px 0 8px;font-size:24px}} h3{{margin:0 0 4px;font-size:19px}} h4{{margin:10px 0 4px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:{QUIET}}}
.lead{{font-size:17px;max-width:760px}} .crumb a{{color:#2F6F98;font-weight:700;text-decoration:none}}
table{{border-collapse:collapse;width:100%;background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 6px rgba(0,0,0,.08);font-size:14px}}
th,td{{padding:7px 12px;border-bottom:1px solid #E3E8E5;text-align:left}} th{{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:{QUIET}}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}} .sum th:not(:first-child):not(:last-child){{text-align:right}} .wide{{overflow-x:auto}} .three{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:16px 0}} .three div{{background:#fff;border-radius:12px;padding:14px 16px}} .three dt{{font-weight:800;font-size:17px}} .three dd{{margin:4px 0 0;font-size:15px}}
a{{color:#2F6F98}} .ag{{display:inline-block;border-radius:999px;padding:1px 9px;font-size:12px;font-weight:700}}
.a2{{background:#DDEBF6}} .a1{{background:#FBEFD6}} .a0{{background:#ECEFED}}
.role{{background:#fff;border-radius:12px;padding:16px 18px;margin:12px 0;box-shadow:0 1px 6px rgba(0,0,0,.08)}}
.top{{display:flex;gap:18px;align-items:center}} .top img{{flex:none;border-radius:14px;background:#D6E8E4}} .top p{{margin:6px 0}}
.meta{{color:{QUIET};font-size:14px}} .cols{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
ul{{margin:0;padding-left:18px;font-size:14px}} li a{{text-decoration:none}} li a:hover{{text-decoration:underline}} .by{{color:{QUIET};font-size:12.5px}} .none{{color:{QUIET};font-style:italic}}
.note{{background:#FFF8E6;border-radius:10px;padding:10px 14px;margin:16px 0;font-size:15px}}
@media (max-width:700px){{.top{{align-items:flex-start;gap:14px}} .top img{{width:80px;height:80px}} .cols{{grid-template-columns:1fr}} .three{{grid-template-columns:1fr}} .sum th,.sum td{{padding:8px 8px}} .sum .ag{{border-radius:8px}} .sum th:first-child,.sum td:first-child{{padding-left:14px}}}}
html[data-theme=dark] table,html[data-theme=dark] .role,html[data-theme=dark] .page .three div{{background:#1A2320}} html[data-theme=dark] th,html[data-theme=dark] td{{border-color:#2C3833}}
html[data-theme=dark] .note{{background:#2A2618}} html[data-theme=dark] .a2{{background:#1E3A4E}} html[data-theme=dark] .a1{{background:#3D3420}} html[data-theme=dark] .a0{{background:#2C3833}}
html[data-theme=dark] .meta,html[data-theme=dark] .by,html[data-theme=dark] h4,html[data-theme=dark] th{{color:#A9B8B1}}
</style></head><body><div class="page">
<h1>Roles: who does what</h1>
<p class="lead">Each capability answers three questions. A role is not a person or a job: one person can hold several roles, and an agent can take on parts of some. {len(ROLES)} roles, {len(items)} capabilities.</p>
<dl class="three"><div><dt>Who decides?</dt><dd>Makes the choice. It is one role, or the team with one role leading it.</dd></div><div><dt>Who does the work?</dt><dd>The one role with it on its to-do list. "Pick someone" means it matters that one person has it, not which role.</dd></div><div><dt>Who gives approval?</dt><dd>Can stop the choice, but does not pick the answer. Only {approved} capabilities need one.</dd></div></dl>
<div class="note">The product, tech and platform leads decide {busy} of the {len(items)}. On a small team those may be one or two people, which is a key-person risk to watch (item 9.15).</div>
<div class="wide"><table class="sum"><thead><tr><th>Role</th><th>Decides</th><th>Does the work</th><th>Gives approval</th><th>Helps</th><th>Can an agent take it on?</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="meta">The people in the pictures are made up and drawn with AI. Anyone can hold any role.</p>
{''.join(secs)}
<p class="meta">Role names are neutral. A team can use its own local names.</p>
<p class="meta">Agreed 30 December 2026. These are starting points: a group can change who decides in the workshop.</p>
</div></body></html>"""
(ROOT / 'site/roles.html').write_text(page)
print('roles page', len(ROLES), 'roles')
import sys as _s; _s.path.insert(0, str(ROOT / "theme")); import apply as _theme; _theme.run()
