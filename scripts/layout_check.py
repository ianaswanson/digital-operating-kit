"""Check every explainer page: diagram text overlaps, text outside diagram, glossary wiring."""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[1]
JS = """() => {
 const out = [];
 for (const sel of ['#what .fig svg', '#how .fig svg']) {
  const svg = document.querySelector(sel); if (!svg) { out.push(sel + ' missing'); continue; }
  const W = svg.viewBox.baseVal.width;
  const ts = [...svg.querySelectorAll('text')].map(t => ({t: t.textContent, b: t.getBBox()}));
  for (const x of ts) if (x.b.x < 0 || x.b.x + x.b.width > W + 1) out.push(sel + ' off edge: ' + x.t);
  for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
   const a = ts[i].b, c = ts[j].b;
   const ox = Math.min(a.x + a.width, c.x + c.width) - Math.max(a.x, c.x);
   const oy = Math.min(a.y + a.height, c.y + c.height) - Math.max(a.y, c.y);
   if (ox > 2 && oy > 2) out.push(sel + ' overlap: "' + ts[i].t + '" / "' + ts[j].t + '"');
  }
 }
 const terms = [...document.querySelectorAll('a.term')];
 const missing = terms.filter(a => !document.getElementById('g-' + a.dataset.term));
 if (missing.length) out.push('terms without glossary entry: ' + missing.length);
 if (!terms.length) out.push('no glossary terms marked');
 return out;
}"""
async def main(files):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox'])
        found = {}
        async def tab(mine):
            pg = await b.new_page(viewport={'width': 1100, 'height': 900})
            for f in mine:
                await pg.goto(f.as_uri()); await pg.wait_for_timeout(80)
                found[f.stem] = await pg.evaluate(JS)
        await asyncio.gather(*(tab(files[i::4]) for i in range(4)))  # four tabs at once
        assert len(found) == len(files)
        bad = {k: found[k] for k in sorted(found) if found[k]}
        await b.close()
    json.dump(bad, open(ROOT / 'scripts/layout_report.json', 'w'), indent=1)
    print(f'{len(files)} pages checked, {len(bad)} with issues')
    for k, v in list(bad.items())[:40]: print(k, v[:3])
    if bad: sys.exit(1)
# Only active items' pages; number-named redirects and lifecycle notices have no diagrams.
ids = json.load(open(ROOT / 'data/ids.json'))
files = sorted(ROOT / 'site/explain' / (k + '.html') for k, v in ids.items() if v['status'] == 'active')
asyncio.run(main(files))
