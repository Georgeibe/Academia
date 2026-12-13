#!/usr/bin/env python3
"""Browser smoke test of the site (needs Python Playwright and Chrome/Chromium).

usage: python3 tools/test_browser.py [--chrome /path/to/chrome]

Starts a local server on a free port and, on a phone-size and a desktop-size page, checks:
  - every reading text (each book) opens, shows words, and a click on a word opens its card;
  - syntax mode marks constructions and a construction card opens;
  - deep links scroll to the section;
  - the handout list opens, search filters it, every handout shows 20 examples with cards and diagrams;
  - no JavaScript errors.
Exit code 1 on any failure; 2 if Playwright or a browser is missing (then the test is skipped by check.sh).
"""
import asyncio, http.server, json, os, re, socket, sys, threading, functools

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
try:
    from playwright.async_api import async_playwright
except ImportError:
    print('SKIP: Python Playwright not installed'); sys.exit(2)

chrome = None
if '--chrome' in sys.argv:
    chrome = sys.argv[sys.argv.index('--chrome') + 1]
else:
    for c in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'):
        if os.path.exists(c):
            chrome = c; break

app = open(os.path.join(ROOT, 'js/app.js'), encoding='utf8').read()
block = app[app.index('const TEXTS = ['):]
block = block[:block.index('\n];')]
routes = []                                   # '#apology', '#anabasis-3' …
for m in re.finditer(r"'data/([\w-]+)\.json'", block):
    routes.append('#' + m.group(1))
idx = json.load(open(os.path.join(ROOT, 'data/handouts/index.json'), encoding='utf8'))
hids = [h['id'] for h in (idx['handouts'] if isinstance(idx, dict) else idx)]

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://localhost:{port}/'
fails = []

async def run(b, vw, name):
    pg = await b.new_page(viewport={'width': vw[0], 'height': vw[1]})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    # reading texts
    for r in routes:
        await pg.goto(BASE + r)
        try:
            await pg.wait_for_selector('#text .w', timeout=15000)
        except Exception:
            fails.append(f'{name} {r}: no words shown'); continue
        if r in ('#apology', '#anabasis-1', '#rouse', '#cherny-1'):
            await pg.locator('#text .w').nth(5).click(); await pg.wait_for_timeout(400)
            if not (await pg.locator('#card').inner_text()).strip():
                fails.append(f'{name} {r}: word card empty')
    # syntax mode (fresh page, so no card is open)
    await pg.goto(BASE + '?s=1#anabasis-1-2'); await pg.wait_for_selector('#text .w')
    await pg.locator('#sxb').click(); await pg.wait_for_timeout(500)
    if await pg.locator('#text .sxh').count() == 0:
        fails.append(f'{name} syntax mode: no constructions marked')
    else:
        await pg.locator('#text .sxh').first.click(); await pg.wait_for_timeout(500)
        if not (await pg.locator('#cx').inner_text()).strip():
            fails.append(f'{name} syntax mode: construction card empty')
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
    await pg.locator('#sxb').click(timeout=5000)
    # deep links
    for h in ('anabasis-1-2-22', 'apology-21-b', 'symposium-9-3'):
        await pg.goto(BASE + '?r=' + h + '#' + h); await pg.wait_for_timeout(1200)
        if not await pg.evaluate("!!document.querySelector('.sec.flash')"):
            fails.append(f'{name} deep link #{h}: section not highlighted')
    # participles: the card of a participle opens its declension (cell of the parse highlighted), Participia, lexicon
    await pg.goto(BASE + '#anabasis-1'); await pg.wait_for_selector('#text .w')
    ok = await pg.evaluate("""()=>{const e=[...document.querySelectorAll('#text .w')].find(x=>x.textContent.normalize('NFC').startsWith('λαβὼν'));if(!e)return false;e.click();return true}""")
    await pg.wait_for_timeout(700)
    if not ok or await pg.evaluate("document.getElementById('par').hidden"): fails.append(f'{name} participle λαβών: no table button')
    else:
        await pg.locator('#par').click(); await pg.wait_for_timeout(800)
        if await pg.locator('#pd table.ptct td.me').count() != 1: fails.append(f'{name} participle λαβών: declension with the current cell not shown')
        await pg.locator('#pd [data-pv=sum]').click(); await pg.wait_for_timeout(400)
        if await pg.locator('#pd table.psum .pbtn').count() < 5: fails.append(f'{name} Participia summary missing')
        await pg.locator('#pd table.psum .pbtn').first.click(); await pg.wait_for_timeout(600)
        if await pg.locator('#pd table.ptct').count() != 1: fails.append(f'{name} Participia → declension failed')
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
    await pg.goto(BASE + '#lexicon/' + 'λύω'); await pg.wait_for_timeout(1500)
    if await pg.locator('#lvb [data-pv=sum]').count():
        await pg.locator('#lvb [data-pv=sum]').click(); await pg.wait_for_timeout(400)
        if await pg.locator('#lvb table.psum').count() != 1: fails.append(f'{name} lexicon Participia missing')
    else: fails.append(f'{name} lexicon λύω: no Participia tab')
    # handouts
    await pg.goto(BASE + '#syntax'); await pg.wait_for_selector('#synq')
    total = await pg.locator('.syn .book').count()
    await pg.fill('#synq', 'genetivus'); await pg.wait_for_timeout(300)
    shown = await pg.locator('.syn .book:not([hidden])').count()
    if not (0 < shown < total):
        fails.append(f'{name} handout search: {shown} of {total} shown for "genetivus"')
    for hid in hids:
        await pg.goto(BASE + '#syntax/' + hid)
        try:
            await pg.wait_for_selector('.ex', timeout=10000)
        except Exception:
            fails.append(f'{name} handout {hid}: did not open'); continue
        n = await pg.locator('.ex').count(); w = await pg.locator('.ex .w').count()
        if n != 20 or w < 20:
            fails.append(f'{name} handout {hid}: {n} examples, {w} words')
    await pg.goto(BASE + '?g=1#syntax/gen_abs'); await pg.wait_for_selector('.ex')
    if await pg.locator('figure.schema').count() == 0:
        fails.append(f'{name} handout gen_abs: no diagram')
    await pg.locator('.ex .w').nth(2).click(); await pg.wait_for_timeout(400)
    if not (await pg.locator('#card').inner_text()).strip():
        fails.append(f'{name} handout word card empty')
    for e in errs:
        fails.append(f'{name} JS error: {e[:200]}')
    await pg.close()

async def main():
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch(executable_path=chrome, args=['--no-proxy-server', '--no-sandbox'])
        except Exception as e:
            print('SKIP: no browser:', str(e).splitlines()[0]); sys.exit(2)
        for vw, name in (((430, 900), 'phone'), ((1280, 900), 'desktop')):
            try:
                await run(b, vw, name)
            except Exception as e:
                fails.append(f'{name}: stopped: {str(e).splitlines()[0]}')
        await b.close()

asyncio.run(main())
srv.shutdown()
for f in fails:
    print('FAIL', f)
print(f'{len(routes)} texts, {len(hids)} handouts, 2 screen sizes; FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
