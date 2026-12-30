"""Render site/roles.html: every role, what it does, whether an agent can take it on, and the items it does or works on."""
import html, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import active, load_roles

E = html.escape
INK, QUIET = "#1F3B33", "#5B6B64"
items = active()
ROLES = load_roles()
GROUPS = ['Team', 'Leadership', 'Organization partner', 'Outside']
AGENT_CLS = {'Agent can do much of it, human reviews': 'a2', 'Agent assists': 'a1', 'Human only': 'a0'}


def link(d):
    return f'<a href="explain/{d["id"]}.html"><b>{E(d["number"])}</b> {E(d["name"])}</a>'


does = {k: [d for d in items if d['roles']['does'] == k] for k in ROLES}
inv = {k: [d for d in items if k in d['roles']['works_with']] for k in ROLES}

rows = []
for g in GROUPS:
    for k, r in ROLES.items():
        if r['group'] != g:
            continue
        rows.append(f'<tr><td><a href="#r-{k}">{E(r["name"])}</a></td><td>{E(g)}</td>'
                    f'<td class="n"><span class="bar" style="width:{len(does[k]) * 3}px"></span>{len(does[k])}</td>'
                    f'<td class="n">{len(inv[k])}</td><td><span class="ag {AGENT_CLS[r["agent"]]}">{E(r["agent"])}</span></td></tr>')

secs = []
for g in GROUPS:
    secs.append(f'<h2>{E(g)}</h2>')
    for k, r in ROLES.items():
        if r['group'] != g:
            continue
        d_list = ''.join(f'<li>{link(d)}</li>' for d in does[k]) or '<li class="none">None</li>'
        i_list = ''.join(f'<li>{link(d)} <span class="by">with {E(ROLES[d["roles"]["does"]]["name"])}</span></li>' for d in inv[k]) or '<li class="none">None</li>'
        secs.append(f'<section class="role" id="r-{k}"><h3>{E(r["name"])}</h3><p>{E(r["purpose"])}</p>'
                    f'<p class="meta"><span class="ag {AGENT_CLS[r["agent"]]}">{E(r["agent"])}</span> Does {len(does[k])} items, works on {len(inv[k])} more.</p>'
                    f'<div class="cols"><div><h4>Does</h4><ul>{d_list}</ul></div><div><h4>Works with others on</h4><ul>{i_list}</ul></div></div></section>')

team_does = sum(len(does[k]) for k in ('dev', 'tl', 'plat'))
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
td.n{{white-space:nowrap}} .bar{{display:inline-block;height:10px;background:#3F8FBF;border-radius:3px;margin-right:8px;vertical-align:middle}}
a{{color:#2F6F98}} .ag{{display:inline-block;border-radius:999px;padding:1px 9px;font-size:12px;font-weight:700}}
.a2{{background:#DDEBF6}} .a1{{background:#FBEFD6}} .a0{{background:#ECEFED}}
.role{{background:#fff;border-radius:12px;padding:16px 18px;margin:12px 0;box-shadow:0 1px 6px rgba(0,0,0,.08)}}
.meta{{color:{QUIET};font-size:14px}} .cols{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
ul{{margin:0;padding-left:18px;font-size:14px}} li a{{text-decoration:none}} li a:hover{{text-decoration:underline}} .by{{color:{QUIET};font-size:12.5px}} .none{{color:{QUIET};font-style:italic}}
.note{{background:#FFF8E6;border-radius:10px;padding:10px 14px;margin:16px 0;font-size:15px}}
@media (max-width:700px){{.cols{{grid-template-columns:1fr}} .sum th:nth-child(2),.sum td:nth-child(2),.sum .bar{{display:none}} .sum th,.sum td{{padding:8px 8px}} .sum .ag{{border-radius:8px}} .sum th:first-child,.sum td:first-child{{padding-left:14px}}}}
html[data-theme=dark] table,html[data-theme=dark] .role{{background:#1A2320}} html[data-theme=dark] th,html[data-theme=dark] td{{border-color:#2C3833}}
html[data-theme=dark] .note{{background:#2A2618}} html[data-theme=dark] .a2{{background:#1E3A4E}} html[data-theme=dark] .a1{{background:#3D3420}} html[data-theme=dark] .a0{{background:#2C3833}}
html[data-theme=dark] .meta,html[data-theme=dark] .by,html[data-theme=dark] h4,html[data-theme=dark] th{{color:#A9B8B1}}
</style></head><body><div class="page">
<h1>Roles: who does what</h1>
<p class="lead">Each item names one role that does the work and the roles that work with it. A role is not a person or a job: one person can hold several roles, and an agent can take on parts of some. {len(ROLES)} roles, {len(items)} items.</p>
<div class="note">The developer, tech lead and platform roles do {team_does} of the {len(items)} items. On a small team, that is a key-person risk to watch (item 9.15), and a good place to look for work agents can help with.</div>
<table class="sum"><thead><tr><th>Role</th><th>Group</th><th>Does</th><th>Works on</th><th>Can an agent take it on?</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
{''.join(secs)}
<p class="meta">Role names are neutral. A team can use its own local names.</p>
<p class="meta">A first draft, 23 December 2026. Your group should move items between roles in the workshop.</p>
</div></body></html>"""
(ROOT / 'site/roles.html').write_text(page)
print('roles page', len(ROLES), 'roles')
import sys as _s; _s.path.insert(0, str(ROOT / "theme")); import apply as _theme; _theme.run()
