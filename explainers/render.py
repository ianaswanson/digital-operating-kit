import re
"""Render explainer pages from content JSON. Usage: python3 render.py [files...] (default: all)."""
import json, html, re, sys, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lib.items import load_roles, role_text

INK, QUIET, LINE = "#1F3B33", "#4F6159", "#CBD5D0"
TINTS = ["#E2EFF6", "#FBEFD6", "#ECE8F5", "#E2F0E3"]
ACCENT, BALSAM, RED = "#3F8FBF", "#F4C766", "#C8553D"
LINK = "#2F6F98"  # for link text: ACCENT is too pale to read at text sizes
MARK = re.compile(r"\[\[([a-z0-9-]+)\|([^\]]+)\]\]")
E = lambda s: html.escape(s or "", quote=True)

# 24x24 stroke icons
IC = {
 "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
 "people": '<circle cx="9" cy="8" r="3.5"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20c0-3.5 3-5.5 7-5.5s7 2 7 5.5M15 14.5c3 0 7 1.5 7 4.5"/>',
 "laptop": '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
 "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
 "git": '<circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="8" r="2.2"/><path d="M6 7.2v9.6M18 10.2c0 4-6 3-11 7"/>',
 "pipeline": '<rect x="2" y="9" width="5" height="6" rx="1"/><rect x="9.5" y="9" width="5" height="6" rx="1"/><rect x="17" y="9" width="5" height="6" rx="1"/><path d="M7 12h2.5M14.5 12H17"/>',
 "cloud": '<path d="M7 18h10a4 4 0 0 0 .5-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 18z"/>',
 "server": '<rect x="4" y="3" width="16" height="7" rx="1.5"/><rect x="4" y="14" width="16" height="7" rx="1.5"/><path d="M8 6.5h.01M8 17.5h.01"/>',
 "database": '<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8v-13M4.5 12c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8"/>',
 "shield": '<path d="M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z"/>',
 "lock": '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
 "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l3 3M14 9l2 2"/>',
 "doc": '<path d="M6 2h8l5 5v15H6z"/><path d="M14 2v5h5M9 13h7M9 17h7"/>',
 "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
 "alert": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>',
 "chart": '<path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-3"/>',
 "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
 "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="M3 7l9 6 9-6"/>',
 "phone": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "building": '<path d="M4 21V7l8-4 8 4v14M2 21h20M9 21v-5h6v5M8 10h.01M12 10h.01M16 10h.01"/>',
 "money": '<rect x="2" y="6" width="20" height="12" rx="1.5"/><circle cx="12" cy="12" r="3"/>',
 "robot": '<rect x="5" y="8" width="14" height="11" rx="2"/><path d="M12 4v4M9 13h.01M15 13h.01M9 16.5h6"/>',
 "flag": '<path d="M5 21V3M5 4h12l-2 4 2 4H5"/>',
 "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
 "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
 "bug": '<rect x="7" y="7" width="10" height="13" rx="5"/><path d="M12 7v13M7 12H3M21 12h-4M7 16l-3 2M17 16l3 2M9 4l1.5 3M15 4l-1.5 3"/>',
}
def icon(name, x, y, size=28, color=INK):
    s = size / 24
    return (f'<g transform="translate({x - size/2},{y - size/2}) scale({s})" fill="none" stroke="{color}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{IC.get(name, IC["gear"])}</g>')
def icon_svg(name, size=26, color=INK):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC.get(name, IC["gear"])}</svg>')

_FACES = {}
def face(role):
    """The line drawing for a role, by its name. Empty when the label is not a role or has no drawing: the icon is used instead."""
    if not _FACES:
        for k, r in load_roles().items():
            f = ROOT / 'roles/drawings' / f'{k}.svg'
            if f.exists():
                _FACES[r['name']] = f.read_text().strip().replace('<svg ', '<svg aria-hidden="true" ', 1)
    return _FACES.get(role, '')

def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines

ITEMREF = re.compile(r"\((?:item )?(\d{1,2}\.\d{1,2})\)")
_NAMES = {}
def _names():
    if not _NAMES:
        import sys as _s; _s.path.insert(0, str(ROOT))
        from lib.items import load_all as _la
        for d in _la(): _NAMES[d['number']] = (d['id'], d['name'])
    return _NAMES

def body(t):
    t = E(t)
    t = MARK.sub(lambda m: f'<a class="term" href="#g-{m.group(1)}" data-term="{m.group(1)}">{m.group(2)}</a>', t)
    def ref(m):
        hit = _names().get(m.group(1))
        if hit and re.sub(r'<[^>]*>', '', m.string[:m.start()]).rstrip().lower().endswith(E(hit[1]).lower()):
            return f'(<a href="{hit[0]}.html">{m.group(1)}</a>)'  # the sentence already names the item
        return f'(<a href="{hit[0]}.html">{m.group(1)} {E(hit[1])}</a>)' if hit else m.group(0)
    return ITEMREF.sub(ref, t)

def strip(t):
    return MARK.sub(lambda m: m.group(2), t or "")

# ---------- diagrams ----------
def context_svg(c):
    L = [b for b in c["boxes"] if b["side"] == "left"]; R = [b for b in c["boxes"] if b["side"] == "right"]
    rows = max(len(L), len(R), 1)
    W, BH, BW, GAPY = 900, 64, 230, 20
    H = rows * BH + (rows - 1) * GAPY + 40
    cx, cy, CW, CH = W / 2, H / 2, 220, 74
    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Where {E(c["center"])} sits: '
         + E("; ".join(f'{b["label"]} {b["relation"]}' for b in c["boxes"])) + '" font-family="Public Sans, system-ui, sans-serif">',
         f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>']
    def col(boxes, x0, toward):
        n = len(boxes)
        top = cy - (n * BH + (n - 1) * GAPY) / 2
        for i, b in enumerate(boxes):
            y = top + i * (BH + GAPY)
            ex = x0 + BW if toward > 0 else x0
            tx = cx - CW / 2 if toward > 0 else cx + CW / 2
            by = y + BH / 2
            o.append(f'<path d="M{ex} {by} C {(ex + tx)/2} {by}, {(ex + tx)/2} {cy}, {tx} {cy}" fill="none" stroke="{INK}" stroke-width="1.5" marker-end="url(#ah)"/>')
            o.append(f'<rect x="{x0}" y="{y}" width="{BW}" height="{BH}" rx="10" fill="{TINTS[i % 4]}" stroke="{INK}" stroke-opacity=".4"/>')
            o.append(f'<text x="{x0 + BW/2}" y="{y + 27}" text-anchor="middle" font-size="14.5" font-weight="800" fill="{INK}">{E(b["label"])}</text>')
            o.append(f'<text x="{x0 + BW/2}" y="{y + 46}" text-anchor="middle" font-size="12.5" fill="{QUIET}">{E(b["relation"])}</text>')
    col(L, 20, 1); col(R, W - 20 - BW, -1)
    o.append(f'<rect x="{cx - CW/2}" y="{cy - CH/2}" width="{CW}" height="{CH}" rx="14" fill="{INK}"/>')
    lines = wrap(c["center"], 20)
    for k, ln in enumerate(lines):
        o.append(f'<text x="{cx}" y="{cy + 6 + (k - (len(lines)-1)/2) * 20}" text-anchor="middle" font-size="17" font-weight="800" fill="#fff">{E(ln)}</text>')
    o.append('</svg>')
    return "".join(o)

def poster_svg(h, name):
    steps, zones = h["steps"], h["zones"]
    n, nz = len(steps), len(zones)
    W, TOP, HEADH, ROW = 900, 10, 46, 132
    LW = (W - 20) / nz
    H = TOP + HEADH + n * ROW + 16
    tw = int((LW - 100) / 6.9)
    pos, bottoms, y = [], [], TOP + HEADH + 40
    for i, st in enumerate(steps):
        x = 10 + st["zone"] * LW + 42
        th = 17 * len(wrap(st["title"], max(12, tw - 2))) + 15 * len(wrap(st["detail"], tw + 2)[:3]) + (24 if st.get("person") else 0)
        bot = max(y + 28, y - 14 + th)
        pos.append((x, y)); bottoms.append(bot)
        y = bot + 30 + 28 + 26
    H = y - 26 - 28 + 10
    aria = f"How {name} works: " + " ".join(f'{i+1}. {s["title"]}, {s["detail"]}.' for i, s in enumerate(steps))
    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{E(aria)}" font-family="Public Sans, system-ui, sans-serif">',
         f'<defs><marker id="ph" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for z, zn in enumerate(zones):
        x = 10 + z * LW
        o.append(f'<rect x="{x + 4}" y="{TOP}" width="{LW - 8}" height="{H - TOP - 6}" rx="16" fill="{TINTS[z % 4]}" '
                 f'stroke="{INK}" stroke-opacity=".3" stroke-dasharray="6 5"/>')
        o.append(f'<text x="{x + LW/2}" y="{TOP + 30}" text-anchor="middle" font-size="15.5" font-weight="800" fill="{INK}">{E(zn)}</text>')
    for i in range(1, n):
        (x1, y1), (x2, y2) = pos[i - 1], pos[i]
        sy, ey = (y1 + 29 if x1 == x2 else bottoms[i - 1] + 4), y2 - 29
        if x1 == x2:
            o.append(f'<path d="M{x1} {sy} L{x2} {ey}" stroke="{INK}" stroke-width="2" fill="none" marker-end="url(#ph)"/>')
        else:
            m = (sy + ey) / 2
            o.append(f'<path d="M{x1} {y1 + 29} L{x1} {sy} C {x1} {m + 10}, {x2} {m - 10}, {x2} {ey}" stroke="{INK}" stroke-width="2" fill="none" marker-end="url(#ph)"/>')
    for i, s in enumerate(steps):
        x, y = pos[i]
        o.append(f'<rect x="{x - 28}" y="{y - 28}" width="56" height="56" rx="14" fill="#fff" stroke="{INK}" stroke-opacity=".5" stroke-width="1.5"/>')
        o.append(icon(s["icon"], x, y, 28))
        tl = wrap(s["title"], max(12, tw - 2))
        ty = y - 14
        for k, ln in enumerate(tl):
            o.append(f'<text x="{x + 40}" y="{ty + k * 17}" font-size="14" font-weight="800" fill="{INK}">{E(ln)}</text>')
        ty += len(tl) * 17
        dl = wrap(s["detail"], tw + 2)[:3]
        for k, ln in enumerate(dl):
            o.append(f'<text x="{x + 40}" y="{ty + k * 15}" font-size="12" fill="{QUIET}">{E(ln)}</text>')
        ty += len(dl) * 15
        if s.get("person"):
            pw = len(s["person"]) * 6.6 + 18
            o.append(f'<rect x="{x + 38}" y="{ty - 6}" width="{pw}" height="21" rx="10.5" fill="{BALSAM}"/>'
                     f'<text x="{x + 38 + pw/2}" y="{ty + 8.5}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{INK}">{E(s["person"])}</text>')
    for i, s in enumerate(steps):
        x, y = pos[i]
        if i == 0:
            nx, ny = x - 30, y - 30
        else:
            (x1, y1) = pos[i - 1]
            nx, ny = (x1 + x) / 2, (bottoms[i - 1] + (y - 29)) / 2 + 2
        o.append(f'<circle cx="{nx}" cy="{ny}" r="13" fill="{INK}" stroke="#fff" stroke-width="3"/>'
                 f'<text x="{nx}" y="{ny + 4.5}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{i + 1}</text>')
        if i > 0 and s.get("arrow"):
            right = pos[i][0] >= pos[i - 1][0]
            ax = nx + 20 if right else nx - 20
            aw = len(s["arrow"]) * 6.7 + 10
            rx = ax - 5 if right else ax - aw + 5
            o.append(f'<rect x="{rx}" y="{ny - 10}" width="{aw}" height="20" rx="6" fill="#fff" fill-opacity=".92"/>'
                     f'<text x="{ax}" y="{ny + 4}" text-anchor="{"start" if right else "end"}" font-size="12" font-weight="600" fill="{INK}">{E(s["arrow"])}</text>')
    o.append('</svg>')
    return "".join(o)

# ---------- page ----------
CSS = f"""
*{{box-sizing:border-box}} body{{margin:0;background:#F4F6F5;color:{INK};font-family:'Public Sans',system-ui,sans-serif;font-size:16.5px;line-height:1.6}}
.page{{max-width:980px;margin:0 auto;background:#fff;min-height:100vh;box-shadow:0 0 0 1px #E3E8E5}}
header{{padding:28px 40px 14px}}
.crumb{{font-size:13px;color:{QUIET};display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
.crumb a{{color:{LINK};font-weight:600;text-decoration:none}} .crumb a:hover{{text-decoration:underline}}
h1{{font-size:38px;line-height:1.15;margin:10px 0 8px;font-weight:800}} .lede{{font-size:19px;margin:0 0 16px;color:{INK}}}
nav.jump{{position:sticky;top:0;z-index:5;display:flex;overflow-x:auto;scrollbar-width:none;padding:0 30px;background:#fff;border-bottom:1px solid #E3E8E5}} nav.jump a{{flex:none;font-size:14px;font-weight:600;color:{QUIET};text-decoration:none;padding:13px 10px;border-bottom:3px solid transparent}}
nav.jump a:hover,nav.jump a[aria-current]{{color:{INK};border-bottom-color:{INK}}} section{{scroll-margin-top:48px}}
.turn{{display:flex;justify-content:space-between;gap:16px;padding:20px 40px;border-top:1px solid #E3E8E5;margin-top:20px}} .turn a{{color:{LINK};font-weight:700;text-decoration:none}} .turn a:hover{{text-decoration:underline}} .turn small{{display:block;font-weight:400;color:{QUIET}}} .turn a:last-child{{text-align:right;margin-left:auto}}
section{{padding:30px 40px 10px}} h2{{font-size:25px;margin:0 0 6px;font-weight:800}} h2 .n{{display:inline-block;width:30px;height:30px;border-radius:50%;background:{INK};color:#fff;font-size:15px;text-align:center;line-height:30px;margin-right:10px;vertical-align:3px}}
.answer{{font-size:18px;font-weight:600;margin:0 0 12px}}
.fig{{overflow-x:auto;margin:16px 0 8px;padding-bottom:6px}} .fig svg{{display:block;max-width:none}}
.note{{color:{QUIET};font-size:14.5px}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:12px 0}} @media(max-width:700px){{.cols{{grid-template-columns:1fr}} header,section,.turn,.sources,footer{{padding-left:20px;padding-right:20px}} nav.jump{{padding:0 10px}} h1{{font-size:30px}}}}
.card{{border:1px solid {LINE};border-radius:12px;padding:14px 16px;background:#fff}} .card h4{{margin:0 0 6px;font-size:14px;text-transform:uppercase;letter-spacing:.05em}}
.card ul{{margin:0;padding-left:20px}} .card li{{margin:4px 0}}
.gain{{border-top:4px solid #5B9C6E}} .cost{{border-top:4px solid #D8952B}} .fit{{border-top:4px solid #5B9C6E;background:#F3F9F4}} .nofit{{border-top:4px solid {RED};background:#FCF4F1}}
.ba{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:12px 0}} .ba div{{border-radius:12px;padding:14px 16px}} .ba .b{{background:#FCF4F1}} .ba .a{{background:#F3F9F4}}
.ba b{{display:block;font-size:12.5px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:4px}}
.personas{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin:14px 0}}
.three{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px 24px;margin:14px 0;padding:14px 16px;background:#EEF3F0;border-radius:12px}} .three dt{{font-size:14px;color:{QUIET}}} .three dd{{margin:0;font-weight:800}} .three small{{display:block;font-weight:400;font-size:14px}}
.persona{{border:1px solid {LINE};border-radius:12px;padding:14px 16px;display:grid;grid-template-columns:56px 1fr;gap:4px 14px}}
.persona .ic{{grid-row:span 4;width:56px;height:56px;overflow:hidden;border-radius:14px;background:#EEF3F0;display:flex;align-items:center;justify-content:center}}
.persona .ic svg:not([width]){{width:100%;height:100%}} .persona .ic .p{{fill:#fff}}
.persona .role{{font-weight:800}} .persona .how{{font-weight:600;color:{LINK}}} .persona .freq{{font-size:13px;color:{QUIET}}}
.hub{{text-align:center;margin:8px 0 0;font-size:14px;color:{QUIET}}}
ol.walk{{padding-left:0;list-style:none;counter-reset:s}} ol.walk li{{counter-increment:s;position:relative;padding-left:40px;margin:8px 0}}
ol.walk li:before{{content:counter(s);position:absolute;left:0;top:1px;width:26px;height:26px;border-radius:50%;background:{INK};color:#fff;font-size:13px;font-weight:800;text-align:center;line-height:26px}}
.edge{{background:#F6F7F4;border-radius:12px;padding:12px 16px;margin:12px 0}} .edge b{{display:block;margin-bottom:4px}}
.timeline{{display:flex;gap:0;margin:16px 0 18px;overflow-x:auto;padding:4px 2px 8px}}
.tl{{flex:1 0 150px;position:relative;padding:22px 10px 0 0;border-top:3px solid {INK};margin-top:10px}}
.tl:before{{content:"";position:absolute;top:-9px;left:0;width:15px;height:15px;border-radius:50%;background:#fff;border:3px solid {INK}}}
.tl b{{display:block;font-size:13px}} .tl span{{font-size:14px;color:{QUIET}}}
.story p{{margin:10px 0}}
.card.oss{{border-top:4px solid #5B9C6E}} .profbox{{background:#F2EEF8;border-left:4px solid #8C7AB8;border-radius:0 12px 12px 0;padding:12px 16px;margin:12px 0}} .profbox>b{{display:block;font-size:12.5px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:4px}} .profbox ul{{margin:4px 0 8px}} .profbox p{{margin:4px 0}}
.worked{{background:#F4F1EA;border-radius:10px;padding:10px 14px;font-size:14.5px;color:#4A5852;margin:20px 40px 0}} @media(max-width:700px){{.worked{{margin:16px 20px 0}}}}
html[data-theme=dark] .profbox{{background:#2A2436}} html[data-theme=dark] .worked{{background:#2C2A24;color:#C9D3CE}} .decide{{background:#FFF8E6;border-left:4px solid #F4C766;border-radius:0 12px 12px 0;padding:12px 16px;margin:12px 0}} .decide b{{display:block;font-size:12.5px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:4px}} .decide p{{margin:0}}
.analogy{{border-left:4px solid {BALSAM};padding:4px 14px;margin:12px 0;background:#FFFBEF;border-radius:0 8px 8px 0}}
#setup h3{{font-size:17px;margin:20px 0 6px}} .place,.proof{{list-style:none;margin:0;padding:0}} .place li,.proof li{{border-top:1px solid {LINE};padding:10px 0;display:grid;grid-template-columns:120px 1fr;gap:4px 14px}} .proof li{{grid-template-columns:150px 1fr 130px}}
.kind{{font-weight:700;color:#2F6F98}} .when{{font-size:14px;color:{QUIET}}} .status3{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:8px 0}} .status3 .card p{{margin:0}} .status3 .have{{border-top:4px solid #5B9C6E}} .status3 .partial{{border-top:4px solid #D8952B}} .status3 .missing{{border-top:4px solid {RED}}}
@media(max-width:700px){{.place li,.proof li,.status3{{grid-template-columns:1fr}}}}
#practice a{{color:{LINK}}} #setup a,footer a{{color:{LINK}}} .seealso ul{{margin:4px 0 0;padding-left:20px}} .sources{{font-size:14px;color:{QUIET};padding:18px 40px 8px}} .sources a{{color:{LINK}}}
#glossary dl{{margin:8px 0 30px}} #glossary dt{{font-weight:800;margin-top:14px}} #glossary dd{{margin:2px 0 0;}}
#glossary .ent{{padding:6px 10px;border-radius:8px;transition:background .6s}} #glossary .ent.flash{{background:#FFF3C9}}
#glossary .back{{font-size:13px;margin-left:8px;color:{LINK};font-weight:700;display:none}} #glossary .ent.flash .back,#glossary .ent.hasback .back{{display:inline}}
a.term{{color:inherit;text-decoration:underline dotted {ACCENT};text-decoration-thickness:2px;text-underline-offset:3px;cursor:help}}
#pop{{position:fixed;z-index:20;max-width:320px;background:{INK};color:#fff;border-radius:10px;padding:10px 12px;font-size:14px;line-height:1.45;display:none;box-shadow:0 8px 24px rgba(0,0,0,.25)}}
#pop b{{display:block;margin-bottom:2px}} #pop a{{color:#BFE3F5;font-weight:700;display:none}} #pop.touch a{{display:inline-block;margin-top:6px}}
footer{{padding:10px 40px 40px;font-size:13px;color:{QUIET}}}
"""

JS = """
const G=window.GLOSS;const pop=document.getElementById('pop');let last=null;
function place(a){const r=a.getBoundingClientRect();pop.style.display='block';const w=pop.offsetWidth,h=pop.offsetHeight;
let x=Math.min(Math.max(8,r.left),innerWidth-w-8);let y=r.bottom+8;if(y+h>innerHeight-8)y=r.top-h-8;pop.style.left=x+'px';pop.style.top=Math.max(8,y)+'px';}
function showPop(a,touch){const g=G[a.dataset.term];if(!g)return;pop.innerHTML='';const b=document.createElement('b');b.textContent=g.term;
const t=document.createElement('div');t.textContent=g.def;const l=document.createElement('a');l.href='#g-'+a.dataset.term;l.textContent='See in glossary';
l.addEventListener('click',e=>{e.preventDefault();go(a);});pop.append(b,t,l);pop.classList.toggle('touch',!!touch);place(a);}
function hidePop(){pop.style.display='none';}
function go(a){last=a;hidePop();const ent=document.getElementById('g-'+a.dataset.term);if(!ent)return;
document.querySelectorAll('.ent.hasback').forEach(x=>x.classList.remove('hasback'));ent.classList.add('flash','hasback');
ent.scrollIntoView({behavior:'smooth',block:'center'});setTimeout(()=>ent.classList.remove('flash'),1600);}
let touchMode=false;addEventListener('touchstart',()=>{touchMode=true;},{passive:true,once:true});
document.querySelectorAll('a.term').forEach(a=>{
 a.addEventListener('mouseenter',()=>{if(!touchMode)showPop(a);});a.addEventListener('mouseleave',()=>{if(!touchMode)hidePop();});
 a.addEventListener('focus',()=>showPop(a));a.addEventListener('blur',()=>setTimeout(()=>{if(!pop.matches(':hover'))hidePop();},150));
 a.addEventListener('click',e=>{e.preventDefault();if(touchMode&&pop.style.display!=='block'){showPop(a,true);return;}go(a);});});
document.querySelectorAll('#glossary .back').forEach(b=>b.addEventListener('click',e=>{e.preventDefault();if(last){last.scrollIntoView({behavior:'smooth',block:'center'});last.focus({preventScroll:true});}
b.closest('.ent').classList.remove('hasback');}));
addEventListener('keydown',e=>{if(e.key==='Escape')hidePop();});
document.addEventListener('click',e=>{if(!e.target.closest('a.term')&&!e.target.closest('#pop'))hidePop();});
addEventListener('scroll',hidePop,{passive:true});
const jump=document.querySelector('nav.jump'),links=[...jump.querySelectorAll('a')];let now=null;
function mark(){let c=null;links.forEach(a=>{const s=document.getElementById(a.hash.slice(1));if(s&&s.getBoundingClientRect().top<120)c=a;});
if(c===now)return;now=c;links.forEach(a=>a===c?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
if(c)jump.scrollLeft=c.offsetLeft-jump.clientWidth/2+c.offsetWidth/2;}
addEventListener('scroll',mark,{passive:true});mark();
"""

CARDS = {}
STEW = {}
PRAC = {}
def three(nid):
    """Who decides, who does the work and who gives approval, from the item's roles."""
    r = ROLES.get(nid)
    if not r:
        return ''
    names = load_roles()
    rows = [('Who decides?', r['decides'], ''), ('Who does the work?', r['does'], r.get('note', '')), ('Who gives approval?', r['approves'], '')]
    return '<dl class="three">' + ''.join(f'<div><dt>{q}</dt><dd>{E(role_text(v, names))}{f"<small>{E(n)}</small>" if n else ""}</dd></div>' for q, v, n in rows if v) + '</dl>'


SETUP = {}
ROLES = {}
def _group(sa):
    g = {}
    for x in sa:
        g.setdefault((x['framework'], x['url']), []).append(x['item'])
    return [(fw, u, ns) for (fw, u), ns in g.items()]
ORDER, NAMES = [], {}
def turn(nid):
    """Links to the capabilities before and after this one, in map order."""
    if nid not in ORDER:
        return ''
    i = ORDER.index(nid)
    def one(k, word):
        s2 = STEW.get(ORDER[k]) if 0 <= k < len(ORDER) else None
        return f'<a href="{E(s2["id"])}.html"><small>{word}</small>{E(ORDER[k])} {E(NAMES[ORDER[k]])}</a>' if s2 else '<span></span>'
    return f'<nav class="turn" aria-label="Previous and next">{one(i - 1, "Previous")}{one(i + 1, "Next")}</nav>'
def render(d, area, areanum):
    c = CARDS.get(d['nid'], {})
    gl = sorted(d["glossary"], key=lambda g: g["term"].lower())
    gloss = {g["slug"]: {"term": g["term"], "def": g["def"] + ((" For example, " + re.sub(r"^(for example|e\.g\.|such as)[,:]?\s*", "", g["example"].strip(), flags=re.I).rstrip(".") + ".") if g.get("example") else "")} for g in gl}
    w, y, who, h, wh, ex = d["what"], d["why"], d["who"], d["how"], d["when"], d["example"]
    P = []
    P.append(f'<header><div class="crumb"><a href="../index.html">Map</a><span aria-hidden="true">&#8250;</span><a href="../index.html#area-{E(d["nid"].split(".")[0])}">{E(area)}</a><span aria-hidden="true">&#8250;</span><span>{E(d["nid"])}</span></div>'
             f'<h1>{E(d["name"])}</h1><p class="lede">{body(w["answer"])}</p></header><nav class="jump" aria-label="On this page">'
             + "".join(f'<a href="#{k}">{t}</a>' for k, t in [("what", "What is it?"), ("why", "Why do it?"), ("who", "Who does it affect?"),
                                                              ("how", "How does it work?"), ("when", "When do you use it?"), ("tools", "Tools and decision")] + ([("setup", "Setting it up")] if SETUP.get(d['nid']) else []) + [("example", "Example")] + ([("practice", "Doing it well")] if PRAC.get(d['nid']) else []) + [("glossary", "Glossary")])
             + '</nav>')
    fit = FIT.get(d['nid'])
    if fit is not None:
        ap = fit_text(fit, TN)
        mm = ', '.join(TN[t] for t in fit.get('matters_more', []))
        P.append('<p class="worked"><b>Which groups need this:</b> ' + E('every group' if ap == 'Every group' else 'only groups that say yes to: ' + ap)
                 + (' · <b>Matters more for:</b> ' + E(mm) if mm else '') + '.</p>')
    # What
    s = [f'<section id="what"><h2><span class="n">1</span>What is it?</h2><p>{body(w["category"])}</p>']
    if w.get("analogy"):
        s.append(f'<div class="analogy"><p>{body(w["analogy"])}</p>' + (f'<p class="note">Where it breaks: {body(w["analogy_breaks"])}</p>' if w.get("analogy_breaks") else "") + '</div>')
    s.append(f'<div class="fig">{context_svg(d["context"])}</div></section>'); P.append("".join(s))
    # Why
    s = [f'<section id="why"><h2><span class="n">2</span>Why do it?</h2><p class="answer">{body(y["answer"])}</p>']
    s += [f'<p>{body(p)}</p>' for p in y["paragraphs"]]
    if y.get("before") and y.get("after"):
        s.append(f'<div class="ba"><div class="b"><b>Without it</b>{body(y["before"])}</div><div class="a"><b>With it</b>{body(y["after"])}</div></div>')
    s.append('<div class="cols"><div class="card gain"><h4>What you gain</h4><ul>' + "".join(f'<li>{body(x)}</li>' for x in y["gains"])
             + '</ul></div><div class="card cost"><h4>What it costs</h4><ul>' + "".join(f'<li>{body(x)}</li>' for x in y["costs"]) + '</ul></div></div></section>')
    P.append("".join(s))
    # Who
    s = [f'<section id="who"><h2><span class="n">3</span>Who does it affect?</h2><p class="answer">{body(who["answer"])}</p>{three(d["nid"])}<div class="personas">']
    for p in who["personas"]:
        s.append(f'<div class="persona"><div class="ic">{face(p["role"]) or icon_svg(p["icon"])}</div><div class="role">{E(p["role"])}</div>'
                 f'<div class="how">{body(p["interaction"])}</div><div>{body(p["cares"])}</div><div class="freq">How often: {E(p["frequency"])}</div></div>')
    made_up = '<p class="note">The people in the drawings are made up and drawn with AI. Anyone can hold any role.</p>' if any(face(p["role"]) for p in who["personas"]) else ''
    s.append(f'</div>{made_up}</section>'); P.append("".join(s))
    # How
    s = [f'<section id="how"><h2><span class="n">4</span>How does it work?</h2><p class="answer">{body(h["answer"])}</p>',
         f'<div class="fig">{poster_svg(h, d["name"])}</div><ol class="walk">' + "".join(f'<li>{body(x)}</li>' for x in h["walk"]) + '</ol>']
    if h.get("edge_cases"):
        s.append('<div class="edge"><b>What if...</b>' + "".join(f'<p>{body(x)}</p>' for x in h["edge_cases"]) + '</div>')
    s.append('</section>'); P.append("".join(s))
    # When
    P.append(f'<section id="when"><h2><span class="n">5</span>When do you use it?</h2><p class="answer">{body(wh["answer"])}</p>'
             '<div class="cols"><div class="card fit"><h4>Good fit</h4><ul>' + "".join(f'<li>{body(x)}</li>' for x in wh["fit"])
             + '</ul></div><div class="card nofit"><h4>Poor fit</h4><ul>' + "".join(f'<li>{body(x)}</li>' for x in wh["nofit"])
             + f'</ul></div></div><p class="note">{body(wh["alternative"])}</p></section>')
    # Tools and decision
    if c.get('decision') or c.get('common'):
        oss = c.get('open_source')
        P.append('<section id="tools" class="toolbox"><h2>Tools and the key decision</h2><div class="cols">'
                 '<div class="card"><h4>Common tools and practices</h4><ul>' + "".join(f'<li>{E(x)}</li>' for x in c.get('common', [])) + '</ul></div>'
                 '<div class="card oss"><h4>Open source options</h4>' + ('<ul>' + "".join(f'<li>{E(x)}</li>' for x in oss) + '</ul>' if oss else '<p class="note">None common for this item.</p>') + '</div></div>'
                 + (f'<div class="decide"><b>The decision to make</b><p>{body(c["decision"])}</p></div>' if c.get('decision') else '')
                 + '<p class="note">Common choices, not recommendations or endorsements. Check licenses and current status before adopting.</p></section>')
    # Setting it up: what has to be in place, how to answer "Is it set up?", and the proof
    su = SETUP.get(d['nid'])
    if su:
        P.append('<section id="setup"><h2>Setting it up</h2><p class="answer">What has to be in place, how to tell whether it is, and the proof to expect.</p>'
                 '<h3>What has to be in place</h3><ul class="place">' + "".join(f'<li><span class="kind">{E(x["kind"])}</span><span>{body(x["text"])}</span></li>' for x in su['in_place']) + '</ul>'
                 + (f'<p class="note"><b>On a small team:</b> {body(su["small_team"])}</p>' if su.get('small_team') else '')
                 + '<h3>Is it set up?</h3><div class="status3">' + "".join(f'<div class="card {k}"><h4>{t}</h4><p>{body(su["status"][k])}</p></div>' for k, t in (('have', 'Have it'), ('partial', 'Partial'), ('missing', 'Missing'))) + '</div>'
                 '<h3>Proof that it works</h3><ul class="proof">' + "".join(f'<li><b>{E(x["look_at"])}</b><span>{body(x["how"])}</span><span class="when">{E(x["when"])}</span></li>' for x in su['proof']) + '</ul>'
                 f'<div class="decide"><b>What a team might write under &ldquo;How we know it works&rdquo;</b><p>{E(su["proof_example"])}</p></div></section>')
    # Example
    P.append(f'<section id="example"><h2><span class="n">6</span>Example</h2><p class="answer">{body(ex["answer"])}</p>'
             '<div class="timeline">' + "".join(f'<div class="tl"><b>{E(t["when"])}</b><span>{E(t["what"])}</span></div>' for t in ex["timeline"])
             + '</div><div class="story">' + "".join(f'<p>{body(p)}</p>' for p in ex["story"]) + '</div></section>')
    # Doing it well: practice notes
    pr = PRAC.get(d['nid'])
    if pr:
        def link(x):
            s2 = STEW.get(x['number'])
            return f'<a href="{E(s2["id"])}.html">{E(x["number"])} {E(x["name"])}</a>' if s2 else E(x['number'] + ' ' + x['name'])
        ul = lambda xs: '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in xs) + '</ul>'
        P.append('<section id="practice"><h2>Doing it well</h2><p class="answer">What going wrong usually looks like, what to ask, and how to tell it is working.</p><div class="cols">'
                 f'<div class="card"><h4>Watch out for</h4>{ul(pr["anti_patterns"])}</div>'
                 f'<div class="card"><h4>Questions to ask</h4>{ul(pr["key_questions"])}</div>'
                 f'<div class="card"><h4>Signs it is working</h4>{ul(pr["signs"])}</div>'
                 f'<div class="card"><h4>One thing to measure</h4><p>{E(pr["measure"])}</p></div></div>'
                 + (('<p><b>Builds on:</b> ' + ', '.join(link(x) for x in pr['depends_on']) + '.</p>') if pr['depends_on'] else '')
                 + (('<div class="seealso"><b>Outside frameworks that cover this</b><ul>' + ''.join(f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(fw)}</a>: {E(", ".join(ns))}</li>' for fw, u, ns in _group(pr['see_also'])) + '</ul><p class="note">Listed for comparison, not as endorsements.</p></div>') if pr['see_also'] else '')
                 + '</section>')
    # Sources and glossary
    st = STEW.get(d['nid'])
    if st:
        when = 'Not yet reviewed'
        if st['last_reviewed']:
            y, m, dd = st['last_reviewed'].split('-')
            mon = ['January','February','March','April','May','June','July','August','September','October','November','December'][int(m) - 1]
            when = f'Last reviewed {int(dd)} {mon} {y}'
        P.append(f'<div class="sources">Item {E(st["id"])}. Owner: {E(st["owner"])}. {when}.</div>')
    P.append('<div class="sources">' + E(d["source_note"]) + ' Sources: ' + "; ".join(f'<a href="{E(x["url"])}" target="_blank" rel="noopener">{E(x["title"])}</a>' for x in d["sources"]) + '.</div>')
    P.append('<section id="glossary"><h2>Glossary</h2><dl>' + "".join(
        f'<div class="ent" id="g-{E(g["slug"])}"><dt>{E(g["term"])}<a class="back" href="#">&#8617; Back</a></dt><dd>{E(gloss[g["slug"]]["def"])}</dd></div>' for g in gl) + '</dl></section>')
    P.append(turn(d['nid']))
    P.append(f'<footer>Part of the Digital Operating Kit, a planning resource for groups that build and run digital products. <a href="../index.html">Back to the map</a>.</footer>')
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(d["name"])}: explainer</title>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><div class="page">{''.join(P)}</div><div id="pop" role="tooltip"></div>
<script>window.GLOSS={json.dumps(gloss, ensure_ascii=False)};{JS}</script></body></html>"""

FIT, TN = {}, {}
sys.path.insert(0, str(ROOT))
from lib.items import fit_text

if __name__ == "__main__":
    F = json.load(open(ROOT / 'data/inventory.json'))
    area_of = {r['NID']: r['Area'] for r in F}
    ORDER.extend(r['NID'] for r in F)
    NAMES.update({r['NID']: r['Capability'] for r in F})
    CARDS.update(json.load(open(ROOT / 'data/cards.json')))
    PD = json.load(open(ROOT / 'data/fit.json'))
    FIT.update(PD['item_fit'])
    TN.update({t['id']: t['short'] for t in PD['traits']})
    if (ROOT / 'data/stewardship.json').exists():
        STEW.update(json.load(open(ROOT / 'data/stewardship.json')))
    if (ROOT / 'data/practice.json').exists():
        PRAC.update(json.load(open(ROOT / 'data/practice.json')))
    if (ROOT / 'data/setup.json').exists():
        SETUP.update(json.load(open(ROOT / 'data/setup.json')))
    ROLES.update(json.load(open(ROOT / 'data/item-roles.json')))
    files = sys.argv[1:] or sorted(glob.glob(str(ROOT / 'explainers/content/*.json')))
    for f in files:
        d = json.load(open(f))
        out = str(ROOT / 'site/explain' / (STEW[d['nid']]['id'] + '.html'))
        open(out, 'w').write(render(d, area_of.get(d["nid"], ""), 0))
        print(out)

    import sys as _s; _s.path.insert(0, str(ROOT / "theme")); import apply as _theme; _theme.run()
