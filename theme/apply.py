"""Put the shared menu, color tokens and night mode into every built page. Idempotent; run after the page builders."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / 'theme/theme.css').read_text()
JS = (ROOT / 'theme/theme.js').read_text()
BLOCK = f'<!--theme--><style id="theme-css">{CSS}</style><script id="theme-js">{JS}</script><!--/theme-->'

MENU = [('index.html', 'Map'), ('workshop.html', 'Workshop'), ('journey.html', 'Story'), ('roles.html', 'Roles'), ('model-sample.html', 'Example')]


def menu(p):
    """The menu for one page. Explainer pages belong to the map."""
    deep = p.parent.name == 'explain'
    up, here = ('../', 'index.html') if deep else ('', p.name)
    cur = ' aria-current="true"' if deep else ' aria-current="page"'
    li = ''.join(f'<li><a href="{up}{f}"{cur if f == here else ""}>{t}</a></li>' for f, t in MENU)
    return f'<!--kitnav--><nav id="kitnav" aria-label="Main"><a class="home" href="{up}index.html">Digital Operating Kit</a><ul>{li}</ul></nav><!--/kitnav-->'


CREDIT = ('<!--kitcredit--><p id="kitcredit">Digital Operating Kit by Ian Swanson. Text and diagrams: '
          '<a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a>. Code: MIT.</p><!--/kitcredit-->')


def run():
    n = 0
    for p in [*ROOT.glob('site/*.html'), *ROOT.glob('site/explain/*.html')]:
        s = p.read_text()
        if '<!--theme-->' in s:
            a, b = s.index('<!--theme-->'), s.index('<!--/theme-->') + len('<!--/theme-->')
            s = s[:a] + s[b:]
        s = re.sub(r'<!--kitnav-->.*?<!--/kitnav-->', '', s, flags=re.S)
        s = re.sub(r'<!--kitcredit-->.*?<!--/kitcredit-->', '', s, flags=re.S)
        if 'http-equiv="refresh"' not in s:
            a, b, c = s.rpartition('</body>')
            s = a + CREDIT + b + c if b else s + CREDIT
            s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + menu(p), s, count=1)
        s = s.replace('</head>', BLOCK + '</head>', 1)
        p.write_text(s); n += 1
    print('theme applied to', n, 'pages')

if __name__ == '__main__':
    run()
