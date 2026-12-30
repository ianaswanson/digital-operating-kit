import asyncio, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'scripts/screenshots'; OUT.mkdir(exist_ok=True)
from playwright.async_api import async_playwright
async def main(name):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1100,'height':900})
        await pg.goto((ROOT / 'site/explain' / f'{name}.html').as_uri()); await pg.wait_for_timeout(400)
        await pg.screenshot(path=str(OUT / f'{name}-full.png'),full_page=True)
        n=await pg.locator('a.term').count(); t=pg.locator('a.term').nth(min(2,n-1)); await t.scroll_into_view_if_needed(); await t.hover(); await pg.wait_for_timeout(200)
        await pg.screenshot(path=str(OUT / f'{name}-pop.png'))
        await t.click(); await pg.wait_for_timeout(900)
        await pg.screenshot(path=str(OUT / f'{name}-gl.png'))
        await b.close()
asyncio.run(main(sys.argv[1]))
