#!/usr/bin/env python3
"""What the reader sees: opens the page in a browser, clicks a word and prints the whole card as it is shown (short meaning, expression, dictionaries, government, construction, sentence member).
usage: card_view.py [--root DIR] [--lang ru|en|ka] [--more] [--json OUT] PLACE...      PLACE = text|section|FORM or FORM#n (n-th in the section); - = read places from stdin
--more: the dictionaries opened with their button «ещё…». --root: another working copy (the published one), so that two versions are looked at in the same way. The browser is that of test_browser.py. A form that is not in the section is an error (exit 1)."""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
a = sys.argv[1:]; MORE = '--more' in a; a = [x for x in a if x != '--more']; opt = {'--root': os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'), '--lang': 'ru', '--json': ''}
while a and a[0] in opt: opt[a[0]] = a[1]; a = a[2:]
if a == ['-']: a = [l.strip() for l in sys.stdin if l.strip()]
ROOT = os.path.abspath(opt['--root']); LG = opt['--lang']
if not a: sys.exit(__doc__)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://localhost:{srv.server_address[1]}/'; D = {}
def place(p):
    t, s, f = p.split('|'); f, _, n = f.partition('#'); d = D.setdefault(t, json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8')))
    for pg in d['pages']:
        for x in pg[1]:
            if f'{pg[0]}.{x[0]}' != s: continue
            h = [i for i in range(x[2][0], x[2][1] + 1) if d['W'][i - 1][0] == f]      # numbers of the page: from 1
            if len(h) >= int(n or 1) and (n or len(h) == 1): return t, pg[0], h[int(n or 1) - 1], x[1]
            raise SystemExit(f'{p}: the form stands {len(h)} times in the section')
    raise SystemExit(f'{p}: no such section')
JS = """() => { const o = {}; for (const e of document.querySelectorAll('#card > div')) { if (e.hidden || ['grip', 'ft', 'prov', 'pd', 'dc'].includes(e.id) || e.className === 'ft') continue; const s = (e.id ? '' : 'hd: ') + e.innerText.trim().replace(/\\s*\\n\\s*/g, ' / '); if (s) o[e.id || e.className] = s; } document.querySelectorAll('#prov .tnote, #prov .gcomp').forEach(e => { o['note ' + e.className] = e.innerText.trim(); }); return o; }"""
async def main():
    P = [(p, *place(p)) for p in a]; out = []
    chrome = next((c for c in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(c)), None)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=chrome, args=['--no-proxy-server', '--no-sandbox']); pg = await b.new_page(viewport={'width': 390, 'height': 844}); last = last_ = None
        await pg.goto(BASE); await pg.wait_for_selector('.lang button'); await pg.locator(f'.lang button[data-lang="{LG}"]').first.click()
        for p, t, page, i, text in P:
            if last != (t, page): await pg.goto('about:blank'); await pg.goto(BASE + f'#{t}-{page}'); last = (t, page)
            q = f'#text .w[data-i="{i}"]'; await pg.wait_for_selector(q)
            await pg.evaluate("q => { const e = document.querySelector(q); e.scrollIntoView({block: 'center'}); e.click(); }", q); await pg.wait_for_load_state('networkidle'); await pg.wait_for_timeout(1500 if len(out) < 2 or last_ != last else 500); last_ = last      # a box whose file comes late would look like a box that is not there
            if MORE: await pg.evaluate("() => document.querySelectorAll('#card .lsjm').forEach(x => x.click())")
            o = await pg.evaluate(JS); out.append(dict(place=p, sentence=text, card=o)); print(f'### {p}'); print('\n'.join(f'  {k}: {v[:3000 if MORE else 600]}' for k, v in o.items())); await pg.keyboard.press('Escape')
        await b.close()
    if opt['--json']: json.dump(out, open(opt['--json'], 'w', encoding='utf8'), ensure_ascii=False, indent=1)
asyncio.run(main())
