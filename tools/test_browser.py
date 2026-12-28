#!/usr/bin/env python3
"""Browser smoke test of the site (needs Python Playwright and Chrome/Chromium).

usage: python3 tools/test_browser.py [--chrome /path/to/chrome]

Starts a local server on a free port and, on a phone-size and a desktop-size page, checks:
  - every reading text (each book) opens, shows words, and a click on a word opens its card;
  - syntax mode marks constructions and a construction card opens;
  - deep links scroll to the section;
  - the handout list opens, search filters it, every handout shows 20 examples with cards and diagrams;
  - reading options and the word card (fresh browser profile): default text size 90% on the first visit, a chosen
    size kept after reload, folding the controls, colours off, meaning language independent of the translation,
    other analyses (αὐτόν Anab. 1.2.20: reading in context and the breathing variant αὑτόν; ἔλεγον 1st sg./3rd pl.),
    source and review status line, and no stale paradigm after a fast switch between cards;
  - the start page: one row per reading text with icon, title and extent in the three languages, one column on a phone and two on
    a wide screen, nothing wider than a 360 px screen; the cards of the study materials with icon, title in the interface language
    first and Greek name second (ONLY_LIBRARY=1 runs this part alone);
  - the way to the vase painting: a turning amphora in the top bar beside the language switcher, only in a dialogue that has
    one, leading to the same page and back, fitting a 360 px screen, with a plain outline if it cannot be painted (ONLY_VASE=1);
  - the button for the translation in the vase paintings, in every language of the interface; the reading ruler (ONLY_RULER=1: these two);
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
    # the vase painting: amphora in the top bar → same place of the dialogue → word card → back to the same section
    for dlg, sec, n, ends in (('sophist', '236', 624, (267, 268)), ('meno', '85', 337, (99, 100))):
        await pg.goto(BASE + f'?v={sec}#{dlg}-{sec}')
        try:
            await pg.wait_for_selector('.top .vasesw', timeout=15000); await pg.click('.top .vasesw'); await pg.wait_for_selector('#gr .w', timeout=15000)
            if not (await pg.inner_text('#ref')).startswith(sec): fails.append(f'{name} vase {dlg}: opens at {await pg.inner_text("#ref")}, not {sec}')
            await pg.click('#gr .w')
            if not await pg.inner_text('#cm'): fails.append(f'{name} vase {dlg}: empty word card')
            for i in range(0, n, 13): await pg.evaluate(f"document.getElementById('bar').value={i};document.getElementById('bar').dispatchEvent(new Event('input'))"); await pg.wait_for_timeout(20)
            await pg.click('#back'); await pg.wait_for_selector('#text .w', timeout=15000)
            if not any(f'#{dlg}-{e}-' in pg.url for e in ends): fails.append(f'{name} vase {dlg}: the way back leads to {pg.url}')
        except Exception as e: fails.append(f'{name} vase {dlg}: {str(e)[:120]}')
    await pg.goto(BASE + '#lexicon/' + 'λύω'); await pg.wait_for_timeout(1500)
    if await pg.locator('#lvb [data-pv=sum]').count():
        await pg.locator('#lvb [data-pv=sum]').click(); await pg.wait_for_timeout(400)
        if await pg.locator('#lvb table.psum').count() != 1: fails.append(f'{name} lexicon Participia missing')
    else: fails.append(f'{name} lexicon λύω: no Participia tab')
    # the participle of the future perfect has its row in Participia and its declension (Dec 24, 2026)
    for lem, form in (('μιμνῄσκω', 'μεμνησόμενος'), ('θνῄσκω', 'τεθνήξων')):
        await pg.goto(BASE + '#lexicon/' + lem); await pg.wait_for_timeout(1500)
        if not await pg.locator('#lvb [data-pv=sum]').count(): fails.append(f'{name} lexicon {lem}: no Participia tab'); continue
        await pg.locator('#lvb [data-pv=sum]').click(); await pg.wait_for_timeout(400)
        b = pg.locator('#lvb table.psum .pbtn', has_text=form)
        if await b.count() < 1 or 'Futurum exactum' not in (await pg.locator('#lvb table.psum').inner_text()): fails.append(f'{name} lexicon {lem}: no {form} under Futurum exactum'); continue
        await b.first.click(); await pg.wait_for_timeout(600)
        if await pg.locator('#lvb table.ptct').count() != 1 or 'μένου' not in (await pg.locator('#lvb table.ptct').inner_text()) and 'ξοντος' not in (await pg.locator('#lvb table.ptct').inner_text()): fails.append(f'{name} {form}: no declension')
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

JS_TOKEN = """([sec, form]) => { const D0 = window.__D || null; const el = [...document.querySelectorAll('#text .w')]
  .find(x => x.textContent.normalize('NFC') === form && x.closest('[data-s]') && x.closest('[data-s]').dataset.s === sec); return el ? +el.dataset.i : 0 }"""
async def click_word(pg, form, nth=0):
    i = await pg.evaluate("""([f, n]) => { const els = [...document.querySelectorAll('#text .w')].filter(x => x.textContent.normalize('NFC') === f);
      const e = els[n]; if (!e) return 0; e.scrollIntoView({block: 'center'}); e.click(); return +e.dataset.i }""", [form, nth])
    await pg.wait_for_timeout(700); return i

async def adverbs(pg, F):
    """The lexicon finds an adverb of its own by Greek, Latin letters, Russian, English and Georgian, whatever the language of the interface; the entry shows examples and the way to the adjective, which shows the way back."""
    for lang in ('ru', 'en', 'ka'):
        await pg.goto(BASE); await pg.wait_for_selector(f'.lang button[data-lang={lang}]', timeout=10000); await pg.locator(f'.lang button[data-lang={lang}]').click(); await pg.goto(BASE + '#lexicon'); await pg.wait_for_selector('#lq', timeout=10000)
        for q, want, top in (('храбро', 'ἀνδρείως', 3), ('bravely', 'ἀνδρείως', 3), ('მამაცურად', 'ἀνδρείως', 3), ('ἀνδρείως', 'ἀνδρείως', 2), ('ανδρειως', 'ἀνδρείως', 2), ('andreios', 'ἀνδρείως', 3), ('храбрый', 'ἀνδρεῖος, α, ον', 3), ('справедливо', 'δικαίως', 4), ('θᾶττον', 'ταχέως', 4), ('σαφέστερον', 'σαφῶς', 2), ('εὐθύς', 'εὐθύς', 2), ('ἀτεχνῶς', 'ἀτεχνῶς', 1), ('atechnos', 'ἀτεχνῶς', 1), ('μεῖζον', 'μέγας, μεγάλη, μέγα', 1), ('храбро', 'ἀνδρεῖος, α, ον', 12)):
            await pg.fill('#lq', q)
            try: await pg.wait_for_function("([q, w]) => document.getElementById('lq').value === q && [...document.querySelectorAll('#lres .lexr b')].some(b => b.textContent === w)", arg=[q, want], timeout=6000)
            except Exception: F(f'lexicon ({lang}): {q} does not find {want}: {(await pg.locator("#lres .lexr b").all_inner_texts())[:5]}'); continue
            got = await pg.locator('#lres .lexr b').all_inner_texts()
            if want not in got[:top]: F(f'lexicon ({lang}): {q}: {want} is only number {got.index(want) + 1}: {got[:5]}')
        await pg.goto(BASE + '#lexicon/ἀνδρείως'); await pg.wait_for_selector('#lex .lexex', timeout=10000); box = await pg.locator('#lent').inner_text()
        if 'ἀνδρεῖος' not in await pg.locator('#lent .lexkin').inner_text() or 'La. ' not in box and 'Tht. ' not in box: F(f'lexicon ({lang}): the entry of ἀνδρείως {box[:200]!r}')
        await pg.locator('#lent .lexkin a').click(); await pg.wait_for_function("document.querySelector('#lent h2').textContent.startsWith('ἀνδρεῖος')", timeout=6000)
        if 'ἀνδρείως' not in await pg.locator('#lent .lexkin').inner_text(): F(f'lexicon ({lang}): ἀνδρεῖος does not lead to ἀνδρείως')
        await pg.goto(BASE + '#lexicon/ἀτεχνῶς')
        try: await pg.wait_for_function("document.querySelector('#lent h2').textContent === 'ἀτεχνῶς' && document.querySelector('#lex .lexex')", timeout=6000)
        except Exception: F(f'lexicon ({lang}): ἀτεχνῶς has no examples')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'lexicon ({lang}): wider than the screen')
    await pg.goto(BASE); await pg.wait_for_selector('.lang button[data-lang=en]'); await pg.locator('.lang button[data-lang=en]').click()
    await pg.goto(BASE + '#laches-194'); await pg.wait_for_selector('#text .w')      # the card of the text is what it was
    if not await click_word(pg, 'ἀνδρείως'): F('La. 194: ἀνδρείως not found')
    elif not (await pg.locator('#lem').inner_text()).startswith('ἀνδρεῖος') or 'adverb' not in await pg.locator('#ps').inner_text(): F('La. 194 ἀνδρείως: the card has another lemma or parse')
    await pg.keyboard.press('Escape')

voice_of = lambda p: 'a' if re.search(r'\bactive\b', p) else 'm' if re.search('middle|passive', p) else None
async def senses_by_place(pg, F):
    """tools/senses.py: the card shows the bearer of the name who stands at this place and names the other one; a place without a sense shows the short meaning of the lemma; a verb with senses by place does not ask the voice of its parse (made-up data)."""
    G = {'ru': ('рапсод', 'иониец', 'ассириец', 'персидский', 'Кирен', 'фессалиец', 'муз', 'Афродит'), 'en': ('rhapsode', 'an Ionian', 'Assyrian', 'Persian', 'Cyrene', 'Thessalian', 'Muses', 'Aphrodite'), 'ka': ('რაფსოდი', 'იონიელი', 'ასურელი', 'სპარსელი', 'კირენელი', 'თესალიელი', 'მუზა', 'აფროდიტე')}
    for lang, (rh, io, assy, pers, cyr, thes, muse, aphr) in G.items():
        await pg.goto(BASE); await pg.wait_for_selector(f'.lang button[data-lang={lang}]', timeout=10000); await pg.locator(f'.lang button[data-lang={lang}]').click()
        for route, word, yes, no in (('#ion-535', 'Ἴων', rh, io), ('#psymposium-220', 'Ἰώνων', io, rh), ('#cyropaedia-5-2', 'Γωβρύας', assy, pers), ('#anabasis-1-7', 'Γωβρύας', pers, assy), ('#memorabilia-2-1', 'Ἀρίστιππος', cyr, thes), ('#phaedo-59', 'Ἀρίστιππος', cyr, thes), ('#meno-70', 'Ἀρίστιππος', thes, cyr), ('#phaedrus-259', 'Οὐρανίᾳ', muse, aphr), ('#psymposium-187', 'Οὐρανίας', muse, aphr), ('#psymposium-181', 'Οὐρανίας', aphr, muse)):
            await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
            if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
            await pg.wait_for_timeout(250); gl = await pg.locator('#gl').inner_text(); vi = pg.locator('#voxi'); other = await vi.inner_text() if await vi.is_visible() else ''
            if yes not in gl or (no and (no in gl or no not in other)) or (no is None and other): F(f'{lang} {route} {word}: {gl!r}, other: {other!r}')
            await pg.keyboard.press('Escape')
        # White 62.3: the sentence does not say who it is: the card says so, names both, the likelier first
        await pg.goto(BASE + '#white-62'); await pg.wait_for_selector('#text .w'); ok_ = await click_word(pg, 'Ἀρίστιππος'); await pg.wait_for_timeout(250); vi = pg.locator('#voxi'); t_ = await vi.inner_text() if await vi.is_visible() else ''
        open_, likely = {'ru': ('не установлено', 'вероятнее'), 'en': ('not established', 'more likely'), 'ka': ('დაუდგენელია', 'უფრო სავარაუდოა')}[lang]
        if not ok_ or open_ not in t_ or likely not in t_ or cyr not in t_ or thes not in t_ or t_.index(thes) > t_.index(cyr) or await pg.locator('#voxi .vopen').count() != 1: F(f'{lang} White 62.3: the open place is not shown as open: {t_!r}')
        await pg.keyboard.press('Escape')
        await pg.goto(BASE + '#lexicon/Γωβρύας')
        try: await pg.wait_for_function("document.querySelectorAll('#lsen li').length === 2", timeout=6000)
        except Exception: F(f'lexicon ({lang}): Γωβρύας has no two bearers')
    await pg.goto(BASE); await pg.wait_for_selector('.lang button[data-lang=en]'); await pg.locator('.lang button[data-lang=en]').click()
    for route, word, head in (('#phaedrus-258', 'τέττιγες', 'τέττιξ, ιγος, ὁ'), ('#oeconomicus-17', 'εἰκόνας', 'εἰκών, όνος, ἡ'), ('#anabasis-1-7', 'Ἀρβάκης', 'Ἀρβάκης, ου, ὁ (also Ἀρβάκας)'), ('#theaetetus-203', 'βῆτα', 'βῆτα, τό (нескл.)')):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        await pg.wait_for_timeout(200)
        if await pg.locator('#lem').inner_text() != head: F(f"{word}: {await pg.locator('#lem').inner_text()!r}, expected {head!r}")
    # the handouts have the cards of today: the word by its voice, both bearers of a name, the variant of a name
    for route, word, head, gl_ in (('#syntax/causal', 'διαλέγεσθαι', 'διαλέγομαι', ('converse',)), ('#syntax/an', 'Γωβρύας', 'Γωβρύας', ('Assyrian', 'Persian')), ('#syntax/gen_mat', 'φοίνικος', 'φοῖνιξ, ικος, ὁ', ())):
        await pg.goto(BASE + route); await pg.wait_for_selector('.exs .w', timeout=8000); q = pg.locator('.exs .w', has_text=word).first
        if not await q.count(): F(f'{route}: {word} not found'); continue
        await q.click(); await pg.wait_for_timeout(300); lm, gl = await pg.locator('#lem').inner_text(), await pg.locator('#gl').inner_text()
        if lm.split(',')[0] != head.split(',')[0] or ('ῖκος' in lm) or any(x not in gl for x in gl_): F(f'{route} {word}: {lm!r} {gl!r}')
        await pg.keyboard.press('Escape')
    # one passive form with the sense of the active and the whole table, the next with that of the middle
    c2 = await pg.context.browser.new_context(service_workers='block'); p2 = await c2.new_page()
    async def made(r): await r.fulfill(status=200, content_type='application/json', body=json.dumps({'s': {'πείθω': {'P': ['πείθω', 'PERSUADE', 'x', 'x', '*'], 'O': ['πείθομαι', 'OBEY', 'x', 'x', 'm']}}, 'x': {'crito': {str(a): 'P', str(b): 'O'}}}))
    d = json.load(open(os.path.join(ROOT, 'data', 'crito.json'), encoding='utf8')); q = [i + 1 for i, w in enumerate(d['W']) if d['L'][w[1]][0] == 'πείθω' and voice_of(d['P'][w[2]][0]) == 'm']; a, b = q[0], q[1]
    await p2.route('**/data/senses.json*', made); await p2.goto(BASE); await p2.wait_for_selector('.lang button[data-lang=en]'); await p2.locator('.lang button[data-lang=en]').click()
    for i, head, gl, act in ((a, 'πείθω', 'PERSUADE', True), (b, 'πείθομαι', 'OBEY', False)):
        page = next(p[0] for p in d['pages'] for s in p[1] if s[2][0] <= i <= s[2][1]); await p2.goto(BASE + f'#crito-{page}'); await p2.wait_for_selector(f'#text .w[data-i="{i}"]'); await p2.locator(f'#text .w[data-i="{i}"]').click(); await p2.wait_for_timeout(400)
        got = [await p2.locator(x).inner_text() for x in ('#lem', '#gl')]; await p2.locator('#par').click(); await p2.wait_for_timeout(400)
        tabs = await p2.evaluate("(() => { let s = ''; const n = document.querySelectorAll('#pd .vtab').length; for (let i = 0; i < n; i++) { const b = document.querySelectorAll('#pd .vtab')[i]; if (b && !b.classList.contains('ptab')) b.click(); s += document.querySelector('#pd').innerText } return s })()")
        if got != [head, gl] or ('πείθομεν' in tabs) != act: F(f'πείθω by place, word {i}: {got}, active in the table: {"πείθομεν" in tabs}')
        await p2.keyboard.press('Escape')
    # a true passive with a sense of its own is not called "passive in form, not in meaning"; one file that does not load leaves the other rule at work
    d = json.load(open(os.path.join(ROOT, 'data', 'alcibiades.json'), encoding='utf8')); c = next(i + 1 for i, w in enumerate(d['W']) if w[2] is not None and d['L'][w[1]][0] == 'πείθω' and 'aorist passive' in d['P'][w[2]][0])
    async def made2(r): await r.fulfill(status=200, content_type='application/json', body=json.dumps({'s': {'πείθω': {'P': ['πείθω', 'PERSUADE', 'x', 'x', '*'], 'O': ['πείθομαι', 'OBEY', 'x', 'x', 'm']}}, 'x': {'alcibiades': {str(c): 'O'}}}))
    await c2.close(); c2 = await pg.context.browser.new_context(service_workers='block'); p2 = await c2.new_page(); await p2.route('**/data/senses.json*', made2); await p2.goto(BASE); await p2.wait_for_selector('.lang button[data-lang=en]'); await p2.locator('.lang button[data-lang=en]').click(); page = next(p[0] for p in d['pages'] for s in p[1] if s[2][0] <= c <= s[2][1])
    await p2.goto(BASE + f'#alcibiades-{page}'); await p2.wait_for_selector(f'#text .w[data-i="{c}"]'); await p2.locator(f'#text .w[data-i="{c}"]').click(); await p2.wait_for_timeout(400); vi = await p2.locator('#voxi').inner_text()
    if 'PERSUADE' not in vi or 'not in meaning' in vi: F(f'πείθω by place, aorist passive: {vi!r}')
    await c2.close(); c2 = await pg.context.browser.new_context(service_workers='block'); p2 = await c2.new_page(); await p2.route('**/data/senses.json*', lambda r: r.abort()); await p2.goto(BASE + '#apology-19'); await p2.wait_for_selector('#text .w')
    if not await click_word(p2, 'διαλεγομένου') or await p2.locator('#lem').inner_text() != 'διαλέγομαι': F('without senses.json the card of διαλέγομαι loses its headword')
    await c2.close()

async def voices(pg, F):
    """διαλέγομαι "converse" and διαλέγω "sort" (tools/voice_heads.tsv): the card shows the headword and the meaning of the word that is used, the table its paradigm with the cell of the parse, the other word one tap away; the lexicon has both."""
    G = {'ru': ('беседовать', 'разбирать'), 'en': ('converse', 'sort'), 'ka': ('საუბარი', 'დახარისხება')}
    for lang, (mid, act) in G.items():
        await pg.goto(BASE); await pg.wait_for_selector(f'.lang button[data-lang={lang}]', timeout=10000); await pg.locator(f'.lang button[data-lang={lang}]').click()
        for route, word, head, gl, mark, tabs in (('#apology-19', 'διαλεγομένου', 'διαλέγομαι', mid, 'διαλεγομένου', 0), ('#parmenides-126', 'διελέχθησαν', 'διαλέγομαι', mid, 'διελέχθησαν', 2), ('#sophist-218', 'διείλεγμαι', 'διαλέγομαι', mid, 'διείλεγμαι', 2), ('#protagoras-335', 'διαλέξομαι', 'διαλέγομαι', mid, 'διαλέξομαι', 2), ('#memorabilia-4-5', 'διαλέγοντας', 'διαλέγω', act, 'διαλέγοντας', 0), ('#oeconomicus-8', 'διαλέγειν', 'διαλέγω', act, 'διαλέγειν', 1)):
            await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
            if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
            await pg.wait_for_timeout(500); c = [await pg.locator(q).inner_text() for q in ('#lem', '#gl', '#voxi')]
            if c[0] != head or gl not in c[1] or ('διαλέγω' if head != 'διαλέγω' else 'διαλέγομαι') not in c[2]: F(f'{lang} {word}: the card says {c}')
            await pg.locator('#par').click(); await pg.wait_for_timeout(500); box = await pg.locator('#pd').inner_text(); me = await pg.evaluate("[...document.querySelectorAll('#pd .me')].map(e => e.textContent)")
            if not me or not all(mark in m for m in me): F(f'{lang} {word}: marked {me}')
            if tabs:
                if 'διείπομεν' in box or (head == 'διαλέγομαι') == ('διαλέγειν' in box): F(f'{lang} {word}: the table is not that of {head}: {box[:150]!r}')
                b = pg.locator('#pd [data-vbalt]')
                if await b.count() != 1: F(f'{lang} {word}: no way to the other word')
                else:
                    await b.click(); await pg.wait_for_timeout(200); box2 = await pg.locator('#pd').inner_text()
                    if (head == 'διαλέγομαι') != ('διαλέγειν' in box2): F(f'{lang} {word}: the other table: {box2[:150]!r}')
            await pg.keyboard.press('Escape')
        await pg.goto(BASE + '#lexicon'); await pg.wait_for_selector('#lq', timeout=10000)
        for q, want in (('беседовать', 'διαλέγομαι'), ('converse', 'διαλέγομαι'), ('διαλέγομαι', 'διαλέγομαι'), ('διελέχθη', 'διαλέγομαι'), ('dialegomai', 'διαλέγομαι'), ('διαλέγω', 'διαλέγω'), ('დახარისხება', 'διαλέγω'), ('сортировать', 'διαλέγω')):
            await pg.fill('#lq', q)
            try: await pg.wait_for_function("([q, w]) => document.getElementById('lq').value === q && [...document.querySelectorAll('#lres .lexr b')].slice(0, 3).some(b => b.textContent === w)", arg=[q, want], timeout=6000)
            except Exception: F(f'lexicon ({lang}): {q}: {want} is not among the first: {(await pg.locator("#lres .lexr b").all_inner_texts())[:4]}')
        for lem, yes, no in (('διαλέγομαι', 'διελέχθην', 'διαλέγειν'), ('διαλέγω', 'διαλέγειν', 'διελέχθην')):
            await pg.goto(BASE + '#lexicon/' + lem)
            try: await pg.wait_for_function("w => document.querySelector('#lent h2').textContent === w && document.querySelector('#lvb .cjt') && document.querySelector('#lex .lexex') && document.querySelector('#lwsm').textContent && document.querySelector('#llsj').textContent", arg=lem, timeout=8000)
            except Exception: F(f'lexicon ({lang}) {lem}: table, examples or dictionaries are missing'); continue
            tx = await pg.evaluate("async () => { let s = ''; for (let i = 0; i < 9; i++) { const b = document.querySelectorAll('#lvb .vtab:not(.ptab)')[i]; if (!b) break; b.click(); s += document.querySelector('#lvb').innerText } return s + document.querySelector('#lvb').innerText }")
            if yes not in tx or no in tx: F(f'lexicon ({lang}) {lem}: another table: {tx[:200]!r}')
            if ('διαλέγω' if lem != 'διαλέγω' else 'διαλέγομαι') not in await pg.locator('#lent .lexkin').inner_text(): F(f'lexicon ({lang}) {lem}: no way to the other word')
            if (await pg.locator('#lgov .govr').count() > 0) != (lem == 'διαλέγομαι'): F(f'lexicon ({lang}) {lem}: government of the wrong word')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'voices ({lang}): wider than the screen')
    await pg.goto(BASE); await pg.wait_for_selector('.lang button[data-lang=en]'); await pg.locator('.lang button[data-lang=en]').click()      # the language the checks after this one expect
    # the number of the card and "the same word" are those of the word, not of the lemma (Mem. 4: two of thirteen are "sort"); the participle is «διαλέγομαι» with its own meaning, no arrow to διαλέγω
    await pg.goto(BASE + '#memorabilia-4-5'); await pg.wait_for_selector('#text .w'); await click_word(pg, 'διαλέγοντας'); await pg.wait_for_timeout(300)
    if not re.search(r'\b2\b', (await pg.locator('#cnt').inner_text()).split('\n')[0]): F(f"διαλέγοντας: {await pg.locator('#cnt').inner_text()!r}, expected 2")
    await pg.locator('#same').click(); await pg.wait_for_timeout(300); mk = await pg.evaluate("[...document.querySelectorAll('#text .w.same')].map(e => e.textContent)")
    if not mk or any('διαλέγοντα' not in x for x in mk): F(f'the same word as διαλέγοντας: {mk}')
    # a text that the examples of a participle have fetched before any text was opened
    c2 = await pg.context.browser.new_context(); p2 = await c2.new_page(); await p2.goto(BASE + '#lexicon/διαλέγομαι'); await p2.wait_for_selector('#lvb .cjt', timeout=10000)
    await p2.locator('#lvb .ptab').nth(1).click(); await p2.locator('#lvb .psum .pbtn').first.click(); await p2.wait_for_selector('#lvb .pocc', timeout=8000); hd = await p2.locator('#lvb .phd').inner_text()
    if '→' in hd or 'διαλέγομαι' not in hd: F(f'the participle of διαλέγομαι: {hd!r}')
    await p2.locator('#lvb .pocc').first.click(); await p2.locator('#lvb .ptr').first.click(); await p2.wait_for_timeout(1200); await p2.locator('#lvb .pex .lexa').first.click(); await p2.wait_for_selector('#text .w', timeout=8000)
    i = await p2.evaluate("(() => { const e = [...document.querySelectorAll('#text .w')].find(x => /^διαλεγομέν|^διαλεγόμεν/.test(x.textContent.normalize('NFC'))); if (e) e.click(); return !!e })()"); await p2.wait_for_timeout(500)
    if not i or await p2.locator('#lem').inner_text() != 'διαλέγομαι': F(f"after an example of the lexicon: {i} {await p2.locator('#lem').inner_text()!r}")
    await c2.close()

async def verb_cells(pg, F):
    """The table marks the one cell the parse of the card names (An. 6.3.25: ἀπῆλθον 3rd plural, not the 1st singular as well), in the table of the morphological lemma (ἀπῇσαν: ἄπειμι (εἶμι),
    the table of ἀπέρχομαι one tap away); a verb of motion with ἐπί "against" keeps its meaning, and the construction is explained beside it."""
    WHERE = "() => [...document.querySelectorAll('#pd .cjt .me')].map(e => [e.textContent, e.closest('.cjt').querySelector('.cjh').textContent, (e.parentElement.querySelector('.pr') || { textContent: '' }).textContent, e.closest('.cjg').previousElementSibling.querySelector('small').textContent].join('|'))"
    for route, word, nth, want in (('#anabasis-6-3', 'ἀπῆλθον', -1, 'ἀπῆλθον|Aorist|3 pl.|indicative'), ('#anabasis-6-3', 'ἀπῇσαν', -1, 'ἀπῇσαν|Imperfect|3 pl.|indicative'), ('#anabasis-6-3', 'ἥξειν', 0, 'ἥξειν|Future||infinitive'), ('#apology-17', 'λέγω', 0, 'λέγω|Present|1 sg.|indicative'),
                                   ('#anabasis-1-3', 'εἶπεν', 0, 'εἶπεν|Aorist|3 sg.|indicative'), ('#anabasis-1-1', 'ἦν', 0, 'ἦν|Imperfect|3 sg.|indicative'), ('#apology-20', 'ἔστιν', 0, 'ἐστίν|Present|3 sg.|indicative'), ('#cyropaedia-4-2', 'θέλωσιν', 0, None), ('#white-16', 'ἤθροιζε', 0, None)):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        i = await pg.evaluate("([f, n]) => { const E = [...document.querySelectorAll('#text .w')].filter(x => x.textContent.normalize('NFC') === f), e = n < 0 ? E[E.length + n] : E[n]; if (!e) return 0; e.scrollIntoView({ block: 'center' }); e.click(); return +e.dataset.i }", [word, nth]); await pg.wait_for_timeout(700)
        if not i:
            F(f'{route}: {word} not found'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = await pg.evaluate(WHERE)
        if len(me) != 1 or want and me != [want]: F(f'{word}: the table marks {me}, expected {want}')
        n_ = await pg.locator('#pd .mept').all_inner_texts()
        if n_ and not await pg.locator('#pd .me.mep').count() or bool(n_) != (word in ('θέλωσιν', 'ἤθροιζε')): F(f'{word}: the note on another spelling: {n_}')
        if word == 'ἀπῇσαν':
            if 'ἀπέρχομαι' not in await pg.locator('#pd .vbalt').inner_text() or 'ἀπῆλθον' in await pg.locator('#pd').inner_text(): F('ἀπῇσαν: not the table of ἄπειμι (εἶμι), or no way to that of ἀπέρχομαι')
            if 'ἀπέρχομαι' not in await pg.locator('#mainent').inner_text(): F('ἀπῇσαν: the main dictionary entry is gone')
            await pg.locator('#pd [data-vbalt]').click(); await pg.wait_for_timeout(300); box = await pg.locator('#pd').inner_text()
            if 'ἀπῆλθον' not in box or 'ἀπῇσαν' not in box: F('ἀπῇσαν: the button does not open the table of ἀπέρχομαι')
            await pg.locator('#pd [data-vbalt]').click(); await pg.wait_for_timeout(300)
            if await pg.evaluate(WHERE) != [want]: F('ἀπῇσαν: the way back does not lead to the marked cell')
        if word == 'ἥξειν':
            box = await pg.locator('#idm').inner_text(); gl = await pg.locator('#gl').inner_text()
            if 'against' not in box or 'ἐπὶ' not in box or 'πολεμίους' not in box or re.search('attack|against', gl): F(f'ἥξειν: construction {box[:120]!r}, meaning {gl!r}')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'{word}: the page is wider than the screen')
        await pg.keyboard.press('Escape')

async def features(b, vw, name):
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]})   # empty localStorage: a first visit
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    F = lambda m: fails.append(f'{name} {m}')
    await pg.goto(BASE + '#anabasis-1'); await pg.wait_for_selector('#text .w')
    fs = await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--fs').trim()")
    if fs != '0.9': F(f'first visit: text size {fs!r}, expected 0.9')
    await pg.locator('#gear').click(); await pg.locator('#fsup').click(); await pg.locator('#fsup').click()
    await pg.reload(); await pg.wait_for_selector('#text .w')
    fs = await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--fs').trim()")
    if fs != '1.1': F(f'chosen text size not kept after reload: {fs!r}')
    # folding the controls
    await pg.locator('#fold').click(); await pg.wait_for_timeout(200)
    if not await pg.evaluate("document.querySelector('.bar').classList.contains('folded') && getComputedStyle(document.querySelector('.bar .ctrl') || document.querySelector('.bar .pages')).display === 'none'"):
        F('fold: controls still shown')
    await pg.reload(); await pg.wait_for_selector('#text .w')
    if not await pg.evaluate("document.querySelector('.bar').classList.contains('folded')"): F('fold not kept after reload')
    await pg.locator('#fold').click(); await pg.wait_for_timeout(200)
    if await pg.evaluate("document.querySelector('.bar').classList.contains('folded')"): F('unfold failed')
    # colours off
    vb = "getComputedStyle(document.querySelector('#text .vb:not(.off)')).color"
    plainc = "getComputedStyle(document.querySelector('#text .w:not(.vb)')).color"
    if await pg.evaluate(vb) == await pg.evaluate(plainc): F('verbs not coloured by default')
    await pg.locator('#gear').click(); await pg.locator('#mcol').uncheck(); await pg.wait_for_timeout(200)
    if await pg.evaluate(vb) != await pg.evaluate(plainc): F('colours off: verbs still coloured')
    await pg.locator('#mcol').check(); await pg.wait_for_timeout(200)
    if await pg.evaluate(vb) == await pg.evaluate(plainc): F('colours on again: verbs not coloured')
    # meaning language, independent of the translation (no translation chosen)
    for lg, rx in (('ka', '[\u10D0-\u10FF]'), ('ru', '[\u0400-\u04FF]'), ('en', '^[^\u0400-\u04FF\u10D0-\u10FF]*$')):
        if await pg.evaluate("document.getElementById('marks').hidden"): await pg.locator('#gear').click()
        await pg.select_option('#mgll', lg); await pg.keyboard.press('Escape'); await click_word(pg, 'Κῦρον')
        gl = await pg.locator('#gl').inner_text()
        if not re.search(rx, gl): F(f'meaning language {lg}: card shows {gl!r}')
        await pg.keyboard.press('Escape')
    if await pg.evaluate("document.getElementById('marks').hidden"): await pg.locator('#gear').click()
    await pg.select_option('#mgll', 'auto'); await pg.keyboard.press('Escape')
    # Burnet's signs: Ἀγάθων⟨ος⟩ (Smp. 176b) is one word with one card; a restored word in [ ] has its own card (Phd. 57a)
    for pg_, idx, shown, lem in (('psymposium-176', 1373, 'Ἀγάθων⟨ος⟩', 'Ἀγάθων'), ('phaedo-57', 47, 'πολιτῶν', 'πολίτης')):
        await pg.goto(BASE + '#' + pg_); await pg.wait_for_selector(f'#text .w[data-i="{idx}"]')
        n = await pg.evaluate("(i) => { const e = document.querySelector(`#text .w[data-i=\"${i}\"]`); e.scrollIntoView({block:'center'}); e.click(); return e.textContent }", idx); await pg.wait_for_timeout(500)
        if n != shown: F(f'{pg_}: token {idx} is {n!r}, expected {shown!r}')
        elif lem not in await pg.evaluate("document.body.innerText"): F(f'{pg_}: no card with {lem}')
        await pg.keyboard.press('Escape')
    # αὐτόν, Anab. 1.2.20 (B. Crowell's example): source line, folded other analyses
    await pg.goto(BASE + '#anabasis-1-2'); await pg.wait_for_selector('#text .w')
    n = await pg.evaluate("""() => { const e = document.querySelector('#text .w[data-i="1543"]'); if (!e) return ''; e.scrollIntoView({block:'center'}); e.click(); return e.textContent }""")
    await pg.wait_for_timeout(700)
    if n != 'αὐτόν': F(f'Anab. 1.2.20: token 1543 is {n!r}')
    else:
        if not await pg.locator('#alts details').count(): F('αὐτόν 1.2.20: no other analyses')
        elif await pg.evaluate("document.querySelector('#alts details').open"): F('αὐτόν: other analyses not folded by default')
        else:
            await pg.locator('#alts summary').click()
            if not await pg.locator('#alts [data-k=ctx]').count(): F('αὐτόν 1.2.20: reading in context missing')
            br = await pg.locator('#alts [data-k=br]').inner_text() if await pg.locator('#alts [data-k=br]').count() else ''
            if 'ἑαυτ' not in br: F(f'αὐτόν: breathing variant αὑτόν (ἑαυτοῦ) missing: {br!r}')
            if await pg.locator('#alts [data-k=par]').count(): F('αὐτόν: false same-paradigm alternative')
            await pg.locator('#alts summary').click()
        prov = await pg.locator('#prov').inner_text()
        if 'Gorman' not in prov or 'ambiguous' not in prov: F(f'αὐτόν: source line {prov!r}')
    # an ambiguous finite verb: ἔλεγον (1st sg. / 3rd pl.)
    for r in ('#anabasis-1', '#anabasis-2', '#anabasis-3', '#cyropaedia-1'):
        await pg.goto(BASE + r); await pg.wait_for_selector('#text .w')
        if await click_word(pg, 'ἔλεγον'): break
    else: F('ἔλεγον not found')
    txt = await pg.locator('#alts [data-k=par]').text_content() if await pg.locator('#alts [data-k=par]').count() else ''
    if not re.search('1st person singular|3rd person plural', txt): F(f'ἔλεγον: other person not offered: {txt!r}')
    await pg.keyboard.press('Escape')
    # status of a text checked as a whole (recorded review) and of an unchecked automatic card
    await pg.goto(BASE + '#phaedo'); await pg.wait_for_selector('#text .w'); await pg.locator('#text .w').nth(3).click(); await pg.wait_for_timeout(500)
    if 'recorded review' not in await pg.locator('#prov').inner_text() and 'hand annotation' not in await pg.locator('#prov').inner_text(): F('Phaedo: review status not shown')
    await pg.keyboard.press('Escape')
    await pg.goto(BASE + '#rouse'); await pg.wait_for_selector('#text .w'); await pg.locator('#text .w').nth(3).click(); await pg.wait_for_timeout(500)
    if 'no treebank' not in await pg.locator('#prov').inner_text(): F('Rouse: own tagging not named')
    await pg.keyboard.press('Escape')
    # a gap the editor marks: the sign has a card with its own headword and the note; no analysis of a word is pretended
    for r in ('#anabasis-5-8', '#anabasis-6-6', '#anabasis-7-8'):
        await pg.goto(BASE + r); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, '[…]') and not await click_word(pg, '…'): F(f'{r}: the gap sign cannot be tapped'); continue
        c = await pg.locator('#card').inner_text()
        if '[…]' not in c or 'lacuna' not in c or 'a gap in the transmitted text' not in c: F(f'{r}: card of the gap sign: {c[:200]!r}')
        await pg.keyboard.press('Escape')
    # the word supplied at the gap of An. 6.6.28 is explained under the two translations that supply it, not under Brownson
    await pg.goto(BASE + '#anabasis-6-6'); await pg.wait_for_selector('#text .w')
    for lang, n in (('ru', 1), ('ka', 1), ('en', 0)):
        await pg.evaluate("l => { const e = document.getElementById('tr'); e.value = l; e.dispatchEvent(new Event('change', { bubbles: true })); }", lang); await pg.wait_for_timeout(300)
        x = await pg.locator('#text .tradd').all_inner_texts()
        if len(x) != n or n and 'τοιοῦτος' not in x[0]: F(f'An. 6.6.28 {lang}: note under the translation: {x}')
    # sections of a translation added by an AI say so (tools/tr_added.tsv); the others do not, nor does Brownson
    await pg.goto(BASE + '#anabasis-4-1'); await pg.wait_for_selector('#text .w')
    for lang, n in (('ru', 4), ('ka', 4), ('en', 0)):
        await pg.evaluate("l => { const e = document.getElementById('tr'); e.value = l; e.dispatchEvent(new Event('change', { bubbles: true })); }", lang); await pg.wait_for_timeout(300)
        k = await pg.locator('#text .tradd').count(); shown = await pg.locator('#text .tr').count()
        if k != n or shown < 5: F(f'An. 4.1 {lang}: {k} sections marked as added by an AI instead of {n} ({shown} translated)')
        if k and await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F('the mark of an added section makes the page wider than the screen')
    await pg.evaluate("() => { const e = document.getElementById('tr'); e.value = 'none'; e.dispatchEvent(new Event('change', { bubbles: true })); }")
    # sources and licences: the page in three languages, reached from the foot; every link https; the withdrawn translations are not offered
    SRC = json.load(open(os.path.join(ROOT, 'data', 'sources.json'), encoding='utf8'))
    if any(not all(r[k].get(l) for l in ('en', 'ru', 'ka')) for r in SRC for k in ('title', 'licence', 'changes')) or any(q['url'] and not q['url'].startswith('https://') for r in SRC for q in r['sources']): F('sources.json: a language or an https link is missing')
    for lang in ('en', 'ru', 'ka'):
        await pg.goto(BASE + '#'); await pg.locator(f'.lang [data-lang={lang}]').click(); await pg.locator('#foot a').click(); await pg.wait_for_selector('.srce')
        if await pg.locator('.srce').count() != len(SRC) or await pg.locator('.srcp a[href="https://creativecommons.org/licenses/by-sa/4.0/"]').count() < 5: F(f'sources page {lang}: {await pg.locator(".srce").count()} of {len(SRC)} entries, or the licence is not linked')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'sources page {lang}: wider than the screen')
    await pg.goto(BASE + '#'); await pg.locator('.lang [data-lang=en]').click()
    # an aci whose subject is left out (data CP, tools/infinitives.py): the card and the syntax mode say so in three languages and name the agreeing word; an aci with its subject does not say it
    AB = json.load(open(os.path.join(ROOT, 'data', 'anabasis-1.json'), encoding='utf8')); a_, b_ = next(x[2] for g in AB['pages'] if g[0] == 2 for x in g[1] if x[0] == 11); i0 = next(i for i in AB['CP'] if a_ <= i + 1 <= b_); i1 = next(c[0] for c in AB['C'] if c[1] == 'aci' and c[0] not in AB['CP'] and any(x[2][0] <= c[0] + 1 <= x[2][1] for g in AB['pages'] if g[0] == 2 for x in g[1]))
    for lang, say in (('ru', 'подлежащее подразумевается'), ('ka', 'ქვემდებარე იგულისხმება'), ('en', 'subject understood')):
        await pg.goto(BASE + '#'); await pg.locator(f'.lang [data-lang={lang}]').click(); await pg.goto(BASE + '#anabasis-1-2'); await pg.wait_for_selector('#text .w'); got = []
        for i in (i0, i1): await pg.evaluate("i => document.querySelector(`#text [data-i='${i + 1}']`).click()", i); await pg.wait_for_timeout(400); got.append(await pg.locator('#cx').inner_text())
        if say not in got[0] or 'ἔχοντα' not in got[0] or 'accusativus cum infinitivo' not in got[0].lower() or say in got[1] or not got[1].strip(): F(f'aci with the subject left out, {lang}: {got}')
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300); await pg.locator('#sxb').click(timeout=5000); await pg.wait_for_timeout(300); tt = await pg.evaluate("i => document.querySelector(`#text [data-i='${i + 1}']`).title", i0)
        if say not in tt: F(f'syntax mode, aci with the subject left out, {lang}: {tt!r}')
        await pg.locator('#sxb').click(timeout=5000)
    for r in ('#laches-178', '#memorabilia-1-1'):
        await pg.goto(BASE + r); await pg.wait_for_selector('#text .w'); o = pg.locator('#tr option[value=en]')
        if not await o.is_disabled() or re.search('Lamb|Marchant|Todd', await o.inner_text()) or re.search('Lamb|Todd|translation: E. C. Marchant', await pg.content()): F(f'{r}: the withdrawn English translation is still offered')
    # articles in the declension tables (24 December 2026): gender, number and case; grave before the noun; the dual τὼ, τοῖν; ὦ marked as the interjection;
    # nouns of two genders, adjectives of two endings; no article in an empty cell or with a pronoun. The dual and the future perfect in the verb tables
    R_ = await pg.evaluate("""() => { const arts = h => { const d = document.createElement('div'); d.innerHTML = h;
        return [...d.querySelectorAll('td')].map(td => { const a = td.querySelector('.art'); return (a ? a.textContent + (a.classList.contains('voc') ? '!' : '') : '-'); }); };
      const N = (g, f, du) => arts(paradigmHTML([2, '', g, f, 'aaaaaaaaaa', ...(du ? [du, 'aa'] : [])], ''));
      return { m: N('m', 'λόγος|λόγου|λόγῳ|λόγον|λόγε|λόγοι|λόγων|λόγοις|λόγους|λόγοι'), n: N('n', 'δῶρον|δώρου|δώρῳ|δῶρον|δῶρον|δῶρα|δώρων|δώροις|δῶρα|δῶρα', 'δώρω|δώροιν'),
        mf: N('mf', 'θεός|θεοῦ|θεῷ|θεόν|θεέ|θεοί|θεῶν|θεοῖς|θεούς|θεοί'), empty: N('f', 'χώρα||χώρᾳ|χώραν|χώρα|χῶραι|χωρῶν|χώραις|χώρας|'),
        adj2: arts(adjParHTML(['ἄδικος|ἀδίκου|ἀδίκῳ|ἄδικον|ἄδικε|ἄδικοι|ἀδίκων|ἀδίκοις|ἀδίκους|ἄδικοι', '', 'ἄδικον|ἀδίκου|ἀδίκῳ|ἄδικον|ἄδικον|ἄδικα|ἀδίκων|ἀδίκοις|ἄδικα|ἄδικα', 'aaaaaaaaaa', '', 'aaaaaaaaaa', 1], '')),
        pron: arts(adjParHTML(['οὗτος|τούτου|τούτῳ|τοῦτον||οὗτοι|τούτων|τούτοις|τούτους|', 'αὕτη|ταύτης|ταύτῃ|ταύτην||αὗται|τούτων|ταύταις|ταύτας|', 'τοῦτο|τούτου|τούτῳ|τοῦτο||ταῦτα|τούτων|τούτοις|ταῦτα|', 'aaaa-aaaa-', 'aaaa-aaaa-', 'aaaa-aaaa-', 0], '', true)),
      }; }""")
    want_ = {'m': ['ὁ', 'οἱ', 'τοῦ', 'τῶν', 'τῷ', 'τοῖς', 'τὸν', 'τοὺς', 'ὦ!', 'ὦ!'], 'n': ['τὸ', 'τὰ', 'τὼ', 'τοῦ', 'τῶν', 'τοῖν', 'τῷ', 'τοῖς', 'τοῖν', 'τὸ', 'τὰ', 'τὼ', 'ὦ!', 'ὦ!', 'ὦ!'],
             'mf': ['ὁ/ἡ', 'οἱ/αἱ', 'τοῦ/τῆς', 'τῶν', 'τῷ/τῇ', 'τοῖς/ταῖς', 'τὸν/τὴν', 'τοὺς/τὰς', 'ὦ!', 'ὦ!'], 'empty': ['ἡ', 'αἱ', '-', 'τῶν', 'τῇ', 'ταῖς', 'τὴν', 'τὰς', 'ὦ!', '-']}
    for k_, v_ in want_.items():
        if R_[k_] != v_: F(f'articles of the {k_} noun table: {R_[k_]}')
    if R_['adj2'][:4] != ['ὁ, ἡ', 'τὸ', 'τοῦ, τῆς', 'τοῦ'] or 'ὦ!' not in R_['adj2']: F(f'articles of an adjective of two endings: {R_["adj2"][:6]}')
    if any(x not in ('-',) for x in R_['pron']): F(f'a pronoun table has articles: {R_["pron"]}')
    if not re.search(r"const PDU = \['τὼ', 'τοῖν'\]", open(os.path.join(ROOT, 'js/app.js'), encoding='utf8').read()): F('the dual article of the participle tables is not τὼ, τοῖν')
    # a by-form: An. 6.3.5 ἀποκτιννύασι stands in the paradigm of ἀποκτείνω, in its own block, and is the form marked; the card names its source and the reading by AI apart
    await pg.goto(BASE + '#anabasis-6-3'); await pg.wait_for_selector('#text .w')
    if not await click_word(pg, 'ἀποκτιννύασι'): F('An. 6.3.5: ἀποκτιννύασι not found')
    else:
        prov = await pg.locator('#prov').inner_text(); lem = await pg.locator('#card').inner_text()
        if 'GLAUx (automatic)' not in prov or 'two AI readers' not in prov or 'by a person' in prov or 'not further checked' in prov: F(f'ἀποκτιννύασι: source and check {prov!r}')
        if 'ἀποκτίννυμι' not in lem or 'ἀποκτέννω' in lem: F('ἀποκτιννύασι: the heading does not name the by-form')
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = await pg.locator('#pd .cjt .me').all_inner_texts(); box = await pg.locator('#pd').inner_text()
        if me != ['ἀποκτιννύασι'] or 'ἀποκτείνομεν' not in box or 'ἀποκτείνυμεν' not in box or '*' in box: F(f'ἀποκτιννύασι: marked {me}')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F('the by-form makes the page wider than the screen')
        await pg.screenshot(path=f'/tmp/w4/byform_{vw[0]}.png') if os.environ.get('SHOT') else None
        await pg.keyboard.press('Escape')
    # other analyses: a form of another word only if this very form is found, not the one beside it in the cell; the word's own paradigm in full (Pl. Ap. 28c σῷ, Anab. 1.7.3 ἐλευθερίαν)
    for route, word, need, no in (('#apology-28', 'σῷ', ['dative singular neuter'], ['σῶς']), ('#anabasis-1-7', 'ἐλευθερίαν', [], ['ἐλευθέριος']), ('#anabasis-1-1', 'παῖδες', [], [])):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        box = await pg.evaluate("(() => { const e = document.querySelector('#alts'); return e.hidden ? '' : e.textContent; })()"); await pg.keyboard.press('Escape')
        if any(x not in box for x in need) or any(x in box for x in no): F(f'{word}: other analyses {box[:300]!r}')
    # ἄλλος: the neuter is ἄλλο, in the table the card opens
    await pg.goto(BASE + '#anabasis-1'); await pg.wait_for_selector('#text .w')
    if not await click_word(pg, 'ἄλλο'): F('Anab. I: ἄλλο not found')
    else:
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = await pg.locator('#pd .me').all_inner_texts(); rows = await pg.locator('#pd tr').all_inner_texts()
        if not me or any(not x.endswith('ἄλλο') for x in me) or any(re.search('ἄλλον.*ἄλλην.*ἄλλον', x, re.S) for x in rows): F(f'ἄλλο: table {me} {rows[:5]}')
        await pg.screenshot(path=f'/tmp/w4/allos_{vw[0]}.png') if os.environ.get('SHOT') else None
        await pg.keyboard.press('Escape')
    # whole declension tables (tools/nominal_tables.tsv): contracted, once empty, Attic declension, three stems; the form of the card is marked in its cell
    for route, word, need, no in (('#laches-188', 'ἁπλοῦν', ['ἁπλῆν', 'ἁπλᾶ'], ['ἁπλόον', 'ἁπλόος']), ('#rouse-5', 'συκῆ', ['συκῶν', 'συκᾶ'], ['—']), ('#anabasis-2-2', 'σῷοι', ['σῶς', 'σῶν'], []), ('#apology-20', 'ὑεῖ', ['υἱέος', 'υἱῷ'], [])):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = await pg.locator('#pd .me').all_inner_texts(); box = ' '.join(await pg.locator('#pd table').all_inner_texts())
        if not any(word in x for x in me) or any(x not in box for x in need) or any(x in box for x in no): F(f'{word}: marked {me}, in the table {[x for x in need if x not in box]} missing, {[x for x in no if x in box]} wrong')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'{word}: the table makes the page wider than the screen')
        await pg.keyboard.press('Escape')
    # pronouns: the one cell of the parse is marked, of two forms in it the one of the text; no article; dual where there is one
    for route, word, marked, need, no in (('#laches-184', 'σοῦ', ['σοῦ'], ['σφώ', 'σφῷν'], []), ('#laches-186', 'σου', ['σου'], ['ὑμεῖς'], []), ('#laches-184', 'ἔμοιγε', ['ἐμοί'], ['ἐμοί/μοι', 'νῷν'], ['ἐμός']), ('#laches-186', 'ἀλλήλοιν', ['ἀλλήλοιν'], ['ἀλλήλω', 'ἄλληλα'], ['ἄλληλοι', 'ἀλλήλου\n']),
                                          ('#anabasis-1-1', 'οὐδὲν', ['οὐδέν'], ['οὐδεμιᾶς', 'οὐδέσι'], ['ὦ', 'οὐδεμίαι']), ('#anabasis-1-9', 'ὅτου', ['ὅτου'], ['οὗτινος', 'ὅ τι'], []), ('#meno-98', 'αὐτοῖν', ['αὐτοῖν'], ['αὐταῖν'], ['αὐτέ']), ('#laches-179', 'οὗτος', ['οὗτος'], ['τούτω'], []), ('#anabasis-1-2', 'τις', ['τις'], ['τι'], []),
                                          # γε, crasis, elision, movable ν, περ: the one form of the cell that the text has; τοι is neither σοί nor σοι, σ’ is both: then the whole cell
                                          ('#alcibiades-107', 'ἔγωγε', ['ἐγώ'], [], []), ('#anabasis-3-1', 'σύγε', ['σύ'], [], []), ('#rouse-43', 'ἔμουγ’', ['ἐμοῦ'], ['ἐμοῦ/μου'], []), ('#anabasis-2-3', 'κἀμοὶ', ['ἐμοί'], [], []), ('#alcibiades-126', 'μ’', ['με'], ['ἐμέ/με'], []),
                                          ('#anabasis-1-3', 'ὅ', ['ὅ τι'], [], []), ('#statesman-263', 'ὅτουπερ', ['ὅτου'], [], []), ('#ion-537', 'τοι', ['σοί/σοι'], [], []), ('#charmides-175', 'σ’', ['σέ/σε'], [], []), ('#alcibiades-127', 'οἷστισιν', ['οἷστισι'], [], []), ('#alcibiades-124', 'σαυτόν', ['σαυτόν'], [], [])):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = await pg.locator('#pd .me').evaluate_all("E => E.map(e => { const c = e.cloneNode(true); c.querySelectorAll('sup.ev').forEach(x => x.remove()); return c.textContent; })"); box = ' '.join(await pg.locator('#pd table').all_inner_texts()); art = await pg.locator('#pd .art').count()
        if me != marked or art or any(x not in box for x in need) or any(x in box for x in no): F(f'{word}: marked {me}, expected {marked}; articles {art}; in the table {[x for x in need if x not in box]} missing, {[x for x in no if x in box]} wrong')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'{word}: the table makes the page wider than the screen')
        await pg.screenshot(path=f'/tmp/w8/{word}_{vw[0]}.png') if os.environ.get('SHOT') else None
        await pg.keyboard.press('Escape')
    # the dual row names only the cases that the word has: ἀλλήλων has no nominative; a pronoun with all its cases keeps both. A model dual is not shown for a noun without a plural (Ἅιδης, δικαιότης), but an ordinary noun has it
    CASES, DUAL = ('Nom.', 'Gen.', 'Dat.', 'Acc.'), 'Dual'
    for route, word, heads in (('#laches-186', 'ἀλλήλοιν', [CASES[3], f'{CASES[1]} {CASES[2]}']), ('#laches-179', 'οὗτος', [f'{CASES[0]} {CASES[3]}', f'{CASES[1]} {CASES[2]}']), ('#apology-29', 'Ἅιδου', None), ('#anabasis-2-6', 'δικαιότητι', None), ('#anabasis-1-1', 'παῖδες', 0)):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700)
        got = await pg.evaluate("d => { const T = [...document.querySelectorAll('#pd table')], x = T.find(q => q.rows[0].cells[0].textContent === d); return x ? [...x.rows].slice(1).map(r => r.cells[0].textContent) : T.some(q => [...q.rows[0].cells].some(c => c.textContent === d)) ? 0 : null; }", DUAL)
        if got != heads: F(f'{word}: dual headings {got}, expected {heads}')
        await pg.keyboard.press('Escape')
    # degrees of comparison (data/degs.json): the card opens the table of its own degree and word, marks its form there, and the others are one press away; adverbs are not declined; a word of its own that serves two positives says so
    for route, word, on, me_, tabs, need in (('#anabasis-3-2', 'κρείττονα', 'κρείττων', None, ['κρείττων', 'κρείσσων', 'κράτιστος'], ['κρεῖττον', 'κρείττονα/κρείττω']), ('#alcibiades-104', 'ἀρίστους', 'ἄριστος', 'ἀρίστους', ['ἀγαθός', 'βελτίων', 'ἀμείνων', 'κρείττων', 'λῴων', 'ἄριστος', 'βέλτιστος', 'κράτιστος', 'λῷστος'], ['ἄριστοι'])):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'degrees {route}: {word} not found'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); T_ = await pg.locator('#pd [data-dg]').all_inner_texts(); O_ = await pg.locator('#pd [data-dg].on').all_inner_texts(); box = ' '.join(await pg.locator('#pd table').all_inner_texts())
        if T_ != tabs or O_ != [on] or any(x not in box for x in need): F(f'degrees {word}: tabs {T_}, open {O_}, missing {[x for x in need if x not in box]}')
        m_ = await pg.locator('#pd .me').all_inner_texts()
        if not any(word in x for x in m_): F(f'degrees {word}: marked {m_}')
    if await pg.locator('#pd [data-dv="βελτίων"]').count() != 1: F('degrees: no way from ἄριστος to βελτίων')
    else:
        await pg.locator('#pd [data-dv="βελτίων"]').click(); box = await pg.locator('#pd').inner_text(); f_ = await pg.evaluate("document.activeElement.dataset.dv")
        if 'βελτίονες' not in box or 'ἀρίστων' in box or await pg.locator('#pd table .me').count() or f_ != 'βελτίων': F(f'degrees: βελτίων pressed on the card of ἄριστος, focus {f_}')
        await pg.locator('#pd [data-dv=""]').click(); box = await pg.locator('#pd').inner_text()
        if 'ἀγαθοῖς' not in box or 'βελτίονες' in box or await pg.locator('#pd table .me').count(): F('degrees: back to the positive ἀγαθός')
        await pg.locator('#pd [data-dv="=κρατύς:κρείττων"]').click(); box = await pg.locator('#pd').inner_text()
        if 'κρατύς' not in box or 'κρεῖττον' not in box: F('degrees: κρείττων under ἀγαθός does not say that it is a word of its own')
    g_ = await pg.evaluate('''async () => { const J = f => fetch('data/' + f + '.json').then(r => r.json()), [G, A_] = await Promise.all([J('degs'), J('adjs')]), P = { a: A_['ἀγαθός'] }, degName = x => x.slice(x.indexOf(':') + 1); const D = f => { const d = document.createElement('div'); d.innerHTML = f; return d; }; const out = {};
      const card = (k, lem, form, parse, a, next) => { degSet('t', { a: a || null, form, pron: false, parse, lem, G, next }); const d = D(degBoxHTML('t')); out[k] = { on: [...d.querySelectorAll('.on')].map(x => x.textContent), me: [...d.querySelectorAll('.me')].map(x => x.textContent.trim()), tables: d.querySelectorAll('table').length, text: d.textContent }; };
      card('adv', 'ἀγαθός', 'βέλτιον', 'adverb (comparative)', P.a); card('mala', 'μάλα', 'μᾶλλον', 'adverb (comparative)'); card('neut', 'ἀγαθός', 'βέλτιον', 'adjective: accusative singular neuter (comparative)', P.a); card('pos', 'ἀγαθός', 'ἀγαθοῦ', 'adjective: genitive singular masculine', P.a);
      card('protos', 'πρῶτος', 'πρῶτος', 'adjective: nominative singular masculine', A_['πρῶτος']); card('encl', 'κακός', 'κακίονές', 'adjective: nominative plural masculine (comparative)', A_['κακός']); card('elid', 'ἀγαθός', 'βέλτιστ’', 'adjective: accusative plural neuter (superlative)', P.a);
      card('elad', 'μάλα', 'μάλιστ’', 'adverb (superlative)'); card('eggys', 'ἐγγύς', 'ἐγγὺς', 'adverb'); card('dtat', 'φέρτατος', null, null, A_['φέρτατος']); card('tachy', 'ταχύς', 'ταχύ', 'adverb', A_['ταχύς']); card('pleist', 'πλειστάκις', 'πλειστάκις', 'adverb (superlative)');
      const as_ = 'adjective: ', el = (w, y, x) => degLike(w, y, x);
      card('gen', 'ἀγαθός', 'ἄριστον', as_ + 'accusative singular masculine (superlative)', P.a); card('fem', 'ἀγαθός', 'βελτίστη', as_ + 'nominative singular feminine (superlative)', P.a); card('du', 'μέγας', 'μεγίστω', as_ + 'nominative dual (dualis) masculine (superlative)', A_['μέγας']);
      card('wrong', 'ἀγαθός', 'ἄριστον', as_ + 'genitive singular masculine (superlative)', P.a); card('ph', 'φίλος', 'φίλταθ’', as_ + 'vocative singular masculine (superlative)', A_['φίλος'], 'ἑταῖρε'); card('phno', 'φίλος', 'φίλταθ’', as_ + 'vocative singular masculine (superlative)', A_['φίλος'], 'ἄνδρες');
      card('cras', 'ἀγαθός', 'ὤριστε', 'crasis of ὦ + ἀγαθός · ' + as_ + 'vocative singular masculine (superlative)', P.a); card('voc', 'μέγας', 'μεγίστω', as_ + 'vocative dual (dualis) masculine (superlative)', A_['μέγας']);
      card('hetairos', 'ἑταῖρος', 'ἑταιροτάτους', as_ + 'accusative plural masculine (superlative)'); card('low', 'κατώτατος', 'κατώτατον', as_ + 'accusative singular neuter (superlative)', A_['κατώτατος']); card('soph', 'σοφός', 'σοφωτέρας', as_ + 'genitive singular feminine (comparative)', A_['σοφός']); card('kad', 'ἄδικος', 'κἀδικώτατος', 'crasis of καί + ἄδικος · ' + as_ + 'nominative singular masculine (superlative)', A_['ἄδικος']);
      out.like = [el('μᾶλλο’', 'μᾶλλον'), el('ἄριστο’', 'ἄριστος'), el('ἀρίστ’', 'ἀρίστη'), el('ἄριστο’', 'ἄριστοι'), el('σοφωτέρ’', 'σοφωτέρα'), el('φίλταθ’', 'φίλτατε', 'ἄνδρες'), el('φίλτατ’', 'φίλτατε', 'ἑταῖρε'), el('φίλταθ’', 'φίλτατε', 'ἑταῖρε'), el('μάλιστ’', 'μάλιστα'), el('σοφώτερ’', 'σοφώτερα')];
      out.bad = Object.entries(G.deg).flatMap(([l, x]) => x.flat().filter(y => !G.tab[degName(y)] || y[0] === '=' && !(G.deg[y.slice(1, y.indexOf(':'))] || []).flat().includes(degName(y)))); return out; }''')
    for k_, on_, me_ in (('protos', ['πρῶτος'], 'πρῶτος'), ('encl', ['κακίων'], 'κακίονες'), ('elid', ['βέλτιστος'], 'βέλτιστα'), ('elad', [], 'μάλιστα'), ('eggys', [], 'ἐγγύς'), ('dtat', ['φέρτατος'], None), ('tachy', ['ταχύς'], 'ταχύ'), ('pleist', [], 'πλειστάκις')):
        r_ = g_[k_]
        if r_['on'] != on_ or (me_ is None) != (not r_['me']) or me_ and not any(me_ in x for x in r_['me']): F(f'degrees, {k_}: open {r_["on"]}, marked {r_["me"]}, expected {on_} {me_}')
    # gender, number and case decide which cell is marked, and only that one; a card whose form stands in no such cell gets no table called its own
    for k_, on_, me_ in (('gen', ['ἄριστος'], 'ἄριστον'), ('fem', ['βέλτιστος'], 'βελτίστη'), ('du', ['μέγιστος'], 'μεγίστω'), ('ph', None, 'φίλτατε'), ('cras', ['ἄριστος'], 'ἄριστε'), ('voc', ['μέγιστος'], 'μεγίστω'), ('pos', ['ἀγαθός'], 'ἀγαθοῦ'), ('hetairos', ['ἑταιρότατος'], 'ἑταιροτάτους'), ('low', ['κατώτατος'], 'κατώτατον'), ('soph', ['σοφώτερος'], 'σοφωτέρας'), ('kad', ['ἀδικώτατος'], 'ἀδικώτατος')):
        r_ = g_[k_]
        if on_ and r_['on'] != on_ or len(r_['me']) != 1 or me_ not in r_['me'][0]: F(f'degrees, {k_}: open {r_["on"]}, marked {r_["me"]}, expected {on_} and one {me_}')
    for k_, on_, say_ in (('wrong', [], 'none of these tables'), ('phno', ['φίλτατος'], 'does not stand in this table')):
        if g_[k_]['on'] != on_ or g_[k_]['me'] or bool(g_[k_]['tables']) != bool(on_) or say_ not in g_[k_]['text']: F(f'degrees, {k_}: a table is given out as that of the form: {g_[k_]}')
    if any(x in g_['low']['text'] for x in ('Positive', 'Положительная')): F('degrees: a positive made up for κατώτατος')
    if g_['like'] != [False] * 7 + [True] * 3: F(f'degrees, elision: {g_["like"]}')
    # every comparative and superlative of the texts: the table that the card opens is the one tools/degree_tables.py finds
    import degree_tables as dt_
    E_ = dt_.expected(); r_ = await pg.evaluate('''async E => { const G = await fetch('data/degs.json').then(r => r.json()); return E.filter(([l, w, p, n, y]) => { const [x, s] = degPick(G, l, w, p, n); return (s === null ? null : x.slice(x[0] === '=' ? x.indexOf(':') + 1 : 0)) !== y; }).slice(0, 5); }''', E_)
    if r_ or len(E_) < 1400: F(f'degrees: table of the card, {len(E_)} different cards: {r_}')
    if 'Positive' in g_['pleist']['text'] or 'Положительная' in g_['pleist']['text']: F('degrees: πλειστάκις called its own positive')
    if g_['bad']: F(f'degrees: words without a table {g_["bad"][:5]}')
    if g_['mala']['tables'] or 'μάλιστα' not in g_['mala']['text'] or g_['mala']['me'] != ['μᾶλλον']: F(f'degrees: μᾶλλον {g_["mala"]}')
    if g_['adv']['me'] != ['βέλτιον'] or g_['neut']['on'] != ['βελτίων'] or not any('βέλτιον' in x for x in g_['neut']['me']) or g_['pos']['on'] != ['ἀγαθός'] or not any('ἀγαθοῦ' in x for x in g_['pos']['me']): F(f'degrees: βέλτιον adverb {g_["adv"]["me"]} {g_["adv"]["on"]}, neuter {g_["neut"]["on"]} {g_["neut"]["me"]}, positive {g_["pos"]["on"]}')
    # words that had no table (nominal-paradigms-3): marked form, forms that must and must not be there, the note of a defective word
    for route, word, marked, need, no in (('#anabasis-3-3', 'αἰχμαλώτους', None, ['αἰχμαλώτοις'], ['αἰχμαλώτη']), ('#anabasis-1-1', 'δύο', ['δύο'], ['δυοῖν', 'Dual', 'Declined in the dual only'], ['Singular', 'Plural', 'δύω']), ('#anabasis-2-6', 'ἄμφω', ['ἄμφω'], ['ἀμφοῖν', 'one form for the three genders'], ['Singular']),
                                          ('#gorgias-487', 'φίλω', ['τὼ φίλω'], ['φίλοιν', 'φίλαιν'], []), ('#cyropaedia-7-5', 'συνεκτέον', ['τὸ συνεκτέον'], ['συνεκτέος', 'συνέχω', 'No personal form was found', 'object in the accusative'], ['Only impersonal', 'is open']),
                                          ('#crito-51', 'ὑπεικτέον', ['ὑπεικτέον'], ['ὑπείκω', 'Only impersonal', 'object in the dative'], ['ὑπεικτέος', 'ὑπεικτέου', 'τὸ', 'Personal:']), ('#crito-51', 'λειπτέον', ['τὸ λειπτέον'], ['λειπτέος', 'No personal form was found'], []), ('#euthyphro-15', 'ἀφετέος', ['ὁ ἀφετέος'], ['ἀφετέα', 'Personal:'], ['No personal form', 'is open']),
                                          ('#alcibiades-132', 'ἐπιμελητέον', ['ἐπιμελητέον'], ['is open', 'object in the genitive'], ['ἐπιμελητέος', 'Only impersonal']), ('#memorabilia-4-2', 'ἄλφα', [], ['Indeclinable', 'τοῦ'], ['Nom.']), ('#anabasis-4-8', 'Κολχίδα', None, ['Κολχίδος', 'Feminine only'], ['Κολχός']),
                                          ('#anabasis-1-2', 'τέτταρας', None, ['τεττάρων', 'τέτταρα'], ['Dual'])):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        if await pg.locator('#par').is_hidden(): F(f'{word}: no button for the table'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = [x.strip() for x in await pg.locator('#pd .me').all_inner_texts()]; box = await pg.locator('#pd').inner_text()
        if marked is not None and (me if 'τέο' in word else me[:1]) != marked or marked is None and not any(word in x.replace('ὰ', 'ά') for x in me) or any(x not in box for x in need) or any(x in box for x in no): F(f'{word}: marked {me}, in the box {[x for x in need if x not in box]} missing, {[x for x in no if x in box]} wrong')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'{word}: the table makes the page wider than the screen')
        await pg.screenshot(path=f'/tmp/w9/{word}_{vw[0]}.png') if os.environ.get('SHOT') else None
        await pg.keyboard.press('Escape')
    # the table follows the parse of the word, not the part of speech of an entry shared with another word: ἕως "dawn" beside the conjunction; ἱκανός beside its adverb; πρεσβύτατοι, whose positive has no adjective's table, the superlative (data/degs.json)
    for route, word, need in (('#anabasis-2-4', 'ἕως', 'ἕῳ'), ('#sophist-243', 'ἀρχηγοῦ', 'ἀρχηγοῖς'), ('#anabasis-3-3', 'πρεσβύτατοι', 'πρεσβυτάτοις')):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        if await pg.locator('#par').is_hidden(): F(f'{word}: no button for the table'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); box = await pg.locator('#pd').inner_text(); await pg.keyboard.press('Escape')
        if need not in box: F(f'{word}: not the table of this word: {box[:80]!r}')
        if word == 'ἀρχηγοῦ' and 'n.' not in box: F('ἀρχηγοῦ: an adjective here, but the table is the noun’s')
    # one cell for two genders (m./f.) or two cases (the dual): each says for itself what was found. All tables of data/adjs.json and data/prons.json, every form of the page (its class, its sign) against the marks of the data
    TT_ = {f: json.load(open(os.path.join(ROOT, 'data', f + '.json'), encoding='utf8')) for f in ('adjs', 'prons')}; CL_ = {'a': 'at', 'u': 'au', 's': 'sb', 'd': 'di', 'g': 'rc'}; SG_ = {'s': ' tb.', 'd': ' dict.'}; CN_ = ('nom.', 'gen.', 'dat.', 'acc.', 'voc.')
    def said_(a):
        '''what each cell must show, from the data alone: [form, class, sign] for each form in it'''
        k, F, X = a[6], [x.split('|') for x in a[:3]], a[10] if len(a) > 10 else {}; D = [x.split('|') for x in a[7]] if len(a) > 7 and a[7] else None
        cols = [[('', 0)]] if k == 2 else [[('m.', 0), ('f.', 1)], [('n.', 2)]] if k == 1 else [[('', 0)], [('', 1)], [('', 2)]]; cols = [c for c in cols if any(F[c[0][1]]) or D and len(a[7][c[0][1]]) > 1]; out = []
        def form_(y, gs, cells, w):      # gs = [(name, gender)], cells = the cells of the table (0-14) that this place stands for
            def m_(g, i): m = a[3 + g][i] if i < 10 else a[8][g][i - 10]; return X['mfn'[g] + str(i)][w.split('/').index(y)] if m == 'p' else m
            L_ = []
            for n, g in gs:
                q = [m_(g, i) for i in cells]
                L_ += [(n if len(gs) > 1 else '', q[0])] if len(set(q)) == 1 else [(((n + ' ') if len(gs) > 1 else '') + CN_[i % 5], x) for i, x in zip(cells, q)]
            un = min((X[f'c{i}'][y] for i in cells if y in X.get(f'c{i}', {})), key='ausdg'.index, default='g')
            if 'ausdg'.index(un) < min('ausdg'.index(q) for _, q in L_): L_ = [('gender?', un)] + [(n or ('m.', 'f.', 'n.')[gs[0][1]], q) for n, q in L_]      # then the gender of the column is named too
            best = min((q for _, q in L_), key='ausdg'.index)
            return [y, CL_[best], SG_.get(best, '').strip() if all(q == best for _, q in L_) else ' '.join(n + SG_.get(q, '') for n, q in L_ if q != 'g')]
        one = lambda c, of: [x for x in c if of(x[1]) == of(c[0][1])]; forms_ = lambda w: w.split('/')
        for off in (0, 5):
            for c in range(5):
                if any(F[q[0][1]][off + c] for q in cols):
                    for q in cols: w = F[q[0][1]][off + c]; gs = one(q, lambda g: F[g][off + c]); out.append([form_(y, gs, [off + c], w) for y in forms_(w)] if w else [])
        if D and any(any(x) for x in D):
            none = not any(any(f) for f in F)
            for k_, cs in ((0, (0, 3)), (1, (1, 2))):
                cs = [c for c in cs if none or any(f[c] or f[c + 5] for f in F)]
                for q in cols: w = D[q[0][1]][k_]; gs = one(q, lambda g: D[g][k_]); out.append([form_(y, gs, [10 + c for c in cs], w) for y in forms_(w)] if w else [])
        return out
    seen_ = await pg.evaluate('''T => Object.fromEntries(Object.entries(T).map(([f, X]) => [f, Object.fromEntries(Object.entries(X).filter(([l, a]) => Array.isArray(a)).map(([l, a]) => { const d = document.createElement('div'); d.innerHTML = adjParHTML(a, null, f === 'prons', null, l);
        return [l, { c: [...d.querySelectorAll('td')].map(x => [...x.children].filter(e => e.matches('span.at,span.au,span.sb,span.di,span.rc')).map(e => [e.textContent, e.className, e.nextElementSibling && e.nextElementSibling.matches('sup.ev') ? e.nextElementSibling.textContent : ''])),
            n: [...d.querySelectorAll('.note')].map(x => (/ev-(\\w)/.exec(x.className) || ['', ''])[1]).join('') }]; }))]))''', TT_)
    al_ = []
    for f_ in TT_:
        for l_, a_ in TT_[f_].items():
            if not isinstance(a_, list): continue
            w_, g_ = said_(a_), seen_[f_][l_]; z_ = [x for c in w_ for x in c]; al_ += z_
            if g_['c'] != w_: F(f'{f_} {l_}: the page says {[x for x in g_["c"] if x not in w_][:3]}, the data {[x for x in w_ if x not in g_["c"]][:3]}')
            for k_, c_ in (('s', 'tb.'), ('d', 'dict.')):
                if any(c_ in x[2] for x in z_) != (k_ in g_['n']): F(f'{f_} {l_}: the note on {c_} does not fit the cells')
            if any(x[1] == 'rc' for x in z_) != ('g' in g_['n']) or any(x[2].replace('tb.', '').replace('dict.', '').replace('gender?', '').strip() for x in z_) and 'm' not in g_['n']: F(f'{f_} {l_}: the notes {g_["n"]!r} do not fit the cells')
    if any(x[1] in ('sb', 'di') and not x[2] for x in al_): F('an adjective form of a study book or a dictionary is told by its colour alone')
    for w_, sg_, least_ in (('at', '', 5000), ('au', '', 3000), ('sb', 'tb.', 200), ('di', 'dict.', 500), ('at', 'm.', 50), ('at', 'f.', 30), ('at', 'gender?', 1)):
        if sum(x[1] == w_ and x[2] == sg_ for x in al_) < least_: F(f'adjective tables: fewer than {least_} forms of class {w_} with the sign {sg_!r}')
    B_ = lambda m, f, *t: ['ἄδικος' + '|' * 9, 'ἄδικος' + '|' * 9, '|' * 9, m + '-' * 9, f + '-' * 9, '-' * 10, 1, *t]
    for bad_, need_ in ((B_('a', 'g'), ['at', 'm.']), (B_('g', 'a'), ['at', 'f.']), (B_('a', 'a'), ['at', '']), (B_('g', 'g'), ['rc', '']), (B_('s', 's'), ['sb', 'tb.']), (B_('u', 's'), ['au', 'm. f. tb.']), (B_('d', 'g'), ['di', 'm. dict.']), (B_('g', 'g', 0, 0, 0, {'c0': {'ἄδικος': 'a'}}), ['at', 'gender?']), (B_('u', 'g', 0, 0, 0, {'c0': {'ἄδικος': 'a'}}), ['at', 'gender? m.'])):
        g_ = await pg.evaluate("a => { const d = document.createElement('div'); d.innerHTML = adjParHTML(a, null, false, null, 'x'); const e = d.querySelector('td > span:not(.art)'), s = d.querySelector('sup.ev'); return [e.className, s ? s.textContent : '']; }", bad_)
        if g_ != need_: F(f'two genders in one cell: {g_}, expected {need_}')
    await pg.goto(BASE + '#memorabilia-3-1'); await pg.wait_for_selector('#text .w')      # φιλόφρων: nominative found only as a feminine, accusative only as a masculine
    if not await click_word(pg, 'φιλόφρονά'): F('X. Mem. 3.1: φιλόφρονά not found')
    else:
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); r_ = [x.strip() for x in await pg.locator('#pd td:has(sup.ev)').all_inner_texts()]
        if r_ != ['ὁ, ἡ φιλόφρωνf. m. dict.', 'τὸν, τὴν φιλόφροναm.'] and r_ != ['ὁ, ἡ φιλόφρωνm. dict. f.', 'τὸν, τὴν φιλόφροναm.']: F(f'φιλόφρων: {r_}')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F('φιλόφρων: the table makes the page wider than the screen')
        await pg.screenshot(path=f'/tmp/w9/philophron_{vw[0]}.png') if os.environ.get('SHOT') else None
        await pg.keyboard.press('Escape')
    # the form of the card is marked in its table also with movable ν, but only in the dative plural (κυσὶν, Anab. 5.7.26; φύσιν is no vocative φύσι)
    nn_ = json.load(open(os.path.join(ROOT, 'data', 'nouns.json'), encoding='utf8'))
    for l_, f_, want_ in (('κύων', 'κυσὶν', ['κυσί']), ('φύλαξ', 'φύλαξιν', ['φύλαξι']), ('φύσις', 'φύσιν', ['φύσιν']), ('κύων', 'κύσιν', []), ('κύων', 'κυνίν', [])):
        got_ = await pg.evaluate('''([n, f]) => { const d = document.createElement('div'); d.innerHTML = paradigmHTML(n, f); return [...d.querySelectorAll('td.me')].map(x => [...x.children].filter(e => !e.matches('.art, sup')).map(e => e.textContent).join('/')); }''', [nn_[l_], f_])
        if got_ != want_: F(f'{f_}: marked in the table {got_}, expected {want_}')
    # the noun tables: every form of the page has the class and the sign of its own mark (data/nouns.json: a u s d g, p with marks for each form; of a noun of two genders three for each form)
    NN_ = json.load(open(os.path.join(ROOT, 'data', 'nouns.json'), encoding='utf8'))
    def nsaid_(n):
        F_, X_ = n[3].split('|'), n[7] if len(n) > 7 else {}; D_ = (n[5] if len(n) > 5 and n[5] else '|').split('|'); ds_ = n[6] if len(n) > 6 and n[6] else '-----'; pl_ = any(F_[5:]); both_ = any(F_[:5]) and pl_; out = []
        CL_ = {'a': 'at', 'u': 'au', 's': 'sb', 'd': 'di', 'g': 'rc'}; SG_ = {'s': 'tb.', 'd': 'dict.'}
        def form_(y, k):
            if len(k) == 1: return (y, CL_[k], SG_.get(k, ''))
            m, f, c = k; best = min(k, key='ausdg'.index)
            if best in 'gd' or m == f == best: return (y, CL_[best], SG_.get(best, ''))
            L_ = [(c, 'm./f.?')] * (c == best and best not in (m, f)) + [(q, g) for q, g in ((m, 'm.'), (f, 'f.')) if q != 'g']; return (y, CL_[best], ' '.join(g + (' tb.' if q == 's' else '') for q, g in L_))
        def one(w, s, i):
            if not w: return []
            Y = w.split('/'); z = 3 if n[2] == 'mf' else 1; return [list(form_(y, s if s != 'p' else X_[str(i)][z * j:z * j + z])) for j, y in enumerate(Y)]
        W = [D_[int(c in (1, 2))] for c in range(5)]; W = [w if w and (ds_[c] != 'g' or both_ and (F_[c] or F_[c + 5])) else '' for c, w in enumerate(W)]
        for c in range(5): out += [one(F_[c], n[4][c], c)] + ([one(F_[c + 5], n[4][c + 5], c + 5)] if pl_ else []) + ([one(W[c], ds_[c], 10 + c)] if any(W) else [])
        return out
    nseen_ = await pg.evaluate('''T => Object.fromEntries(Object.entries(T).map(([l, n]) => { const d = document.createElement('div'); d.innerHTML = paradigmHTML(n, '');
        return [l, { c: [...d.querySelectorAll('td')].map(x => [...x.children].filter(e => e.matches('span.at,span.au,span.sb,span.di,span.rc')).map(e => [e.textContent, e.className, e.nextElementSibling && e.nextElementSibling.matches('sup.ev') ? e.nextElementSibling.textContent : ''])),
            n: [...d.querySelectorAll('.note')].map(x => x.className.replace('note ev-', '')).join('') }]; }))''', {l: n for l, n in NN_.items() if n[1] != 'indecl'})
    bad_ = [(l, nseen_[l]['c'], nsaid_(NN_[l])) for l in nseen_ if nseen_[l]['c'] != nsaid_(NN_[l])]
    if bad_: F(f'noun tables whose page does not say what the data say: {len(bad_)}, {bad_[:2]}')
    al_ = [(l, x) for l in nseen_ for t_ in nseen_[l]['c'] for x in t_]
    for w_, sg_, least_ in (('sb', 'tb.', 500), ('di', 'dict.', 5), ('au', '', 1500), ('at', 'm./f.?', 1), ('at', 'm.', 5)):
        if sum(x[1] == w_ and (x[2] == sg_) for _, x in al_) < least_: F(f'noun tables: fewer than {least_} forms of class {w_} with the sign {sg_!r}')
    if any(x[1] in ('sb', 'di') and not x[2] for _, x in al_): F('a form of a study book or a dictionary is told by its colour alone')
    nb_ = [l for l in nseen_ if any((k_ in nseen_[l]['n']) != any(x[1] == c_ for t_ in nseen_[l]['c'] for x in t_) for k_, c_ in (('g', 'rc'), ('d', 'di')))]
    if nb_: F(f'grey forms without the note under the table: {nb_[:5]}')
    # which of two forms of a cell is marked (proForm): by rules for the very lemma, never by cutting off letters; null = the whole cell
    PF = [('ἔμοιγε', 'ἐγώ', 'ἐμοί/μοι', 'ἐμοί'), ('ἔμοιγ’', 'ἐγώ', 'ἐμοί/μοι', 'ἐμοί'), ('ἔμεγε', 'ἐγώ', 'ἐμέ/με', 'ἐμέ'), ('κἄμ’', 'ἐγώ', 'ἐμέ/με', 'ἐμέ'), ('σοίγε', 'σύ', 'σοί/σοι', 'σοί'), ('σὲ', 'σύ', 'σέ/σε', 'σέ'), ('σε', 'σύ', 'σέ/σε', 'σε'), ('σ’', 'σύ', 'σέ/σε', None), ('τοι', 'σύ', 'σοί/σοι', None),
          ('ἄττ’', 'τις', 'τινά/ἄττα', 'ἄττα'), ('ἅττ’', 'ὅστις', 'ἅτινα/ἅττα', 'ἅττα'), ('ὅτιπερ', 'ὅστις', 'ὅ τι/ὅτι', 'ὅτι'), ('ἕθεν', 'ἕ', 'οὗ/οὑ', None), ('ἔμοιγε', 'ἐμός', 'ἐμοί/μοι', None), ('ὅγε', 'ὅς', 'ὅ/ὅν', None), ('λόγε', 'ἐγώ', 'ἐμοί/μοι', None)]
    for f_, l_, c_, w_ in PF:
        g_ = await pg.evaluate("([f, l, c]) => proForm(f, l, c.split('/'))", [f_, l_, c_])
        if g_ != w_: F(f'proForm {f_} ({l_}) in {c_}: {g_}, expected {w_}')
    # εἶμι supplies the present of ἀπέρχομαι: the card of ἄπιμεν opens the table of ἄπειμι (εἶμι), its morphological lemma, never that of ἄπειμι "be away"; λέγω shows both aorists
    for route, word, need, no in (('#anabasis-1-3', 'ἄπιμεν', ['ἀπίασι', 'ἀπέρχομαι'], ['ἄπεστι', 'ἄπεσμεν', 'ἀπῆλθον']), ('#anabasis-1-2', 'ἐπῇσαν', ['ἐπῄεσαν', 'ἐπίασι'], ['ἐπῆσαν']), ('#anabasis-1-3', 'ἔλεξε', ['εἶπεν', 'λέξω'], [])):
        await pg.goto(BASE + route); await pg.wait_for_selector('#text .w')
        if not await click_word(pg, word): F(f'{route}: {word} not found'); continue
        await pg.locator('#par').click(); await pg.wait_for_timeout(700); me = await pg.locator('#pd .cjt .me').all_inner_texts(); box = await pg.locator('#pd').inner_text()
        if me != [word] or any(x not in box for x in need) or any(x in box for x in no) or '*' in box: F(f'{word}: marked {me}, in the box {[x for x in need if x not in box]} missing, {[x for x in no if x in box]} wrong')
        if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): F(f'{word}: the paradigm is wider than the screen')
        await pg.screenshot(path=f'/tmp/w4/eimi_{vw[0]}_{word}.png') if os.environ.get('SHOT') else None
        await pg.keyboard.press('Escape')
    await verb_cells(pg, F); await adverbs(pg, F); await voices(pg, F); await senses_by_place(pg, F)
    await pg.goto(BASE + '#anabasis-1-1'); await pg.wait_for_selector('#text .w')      # the text remembers its page: back to the first
    # a hand annotation that was also read by AI shows both, and stays a hand annotation
    await pg.goto(BASE + '#crito-43'); await pg.wait_for_selector('#text .w'); D_ = json.load(open(os.path.join(ROOT, 'data/crito.json'), encoding='utf8')); i_ = D_['Q'].index('m')
    await pg.evaluate("i => { const e = document.querySelector(`#text .w[data-i='${i}']`); e.scrollIntoView({block: 'center'}); e.click(); }", i_ + 1); await pg.wait_for_timeout(500); prov = await pg.locator('#prov').inner_text()
    if 'hand annotation' not in prov or 'two AI readers' not in prov: F(f'Crito: hand annotation and reading by AI: {prov!r}')
    await pg.keyboard.press('Escape')
    # drag bar: the card moves right, stays there for the next card, double-tap brings it back
    await pg.goto(BASE + '#anabasis-1'); await pg.wait_for_selector('#text .w'); await click_word(pg, 'παῖδες')
    x1 = (await pg.locator('#card').bounding_box())['x']; gb = await pg.locator('#grip').bounding_box()
    await pg.mouse.move(gb['x'] + gb['width'] / 2, gb['y'] + gb['height'] / 2); await pg.mouse.down()
    await pg.mouse.move(gb['x'] + gb['width'] / 2 + 120, gb['y'] + gb['height'] / 2, steps=5); await pg.mouse.up()
    x2 = (await pg.locator('#card').bounding_box())['x']
    if not 100 <= x2 - x1 <= 140: F(f'drag bar: card moved {x2 - x1:.0f} px instead of 120')
    if not await pg.evaluate("document.getElementById('card').classList.contains('on')"): F('drag bar: dragging closed the card')
    await click_word(pg, 'γίγνονται')
    if abs((await pg.locator('#card').bounding_box())['x'] - x2) > 2: F('drag bar: position not kept for the next card')
    await pg.locator('#grip').dblclick(); await pg.wait_for_timeout(200)
    if abs((await pg.locator('#card').bounding_box())['x'] - x1) > 2: F('drag bar: double-tap did not bring the card back')
    await pg.keyboard.press('Escape')
    # fast switch: a noun card whose table is still loading, then a verb card — the noun table must not appear
    async def slow(route): await asyncio.sleep(1.5); await route.continue_()
    await ctx.route('**/data/nouns.json*', slow); await ctx.route('**/data/adjs.json*', slow)
    pg2 = await ctx.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)))
    await pg2.goto(BASE + '#anabasis-1'); await pg2.wait_for_selector('#text .w')
    await click_word(pg2, 'παῖδες'); await click_word(pg2, 'γίγνονται'); await pg2.wait_for_timeout(2500)
    if await pg2.evaluate("document.getElementById('lem').textContent") != 'γίγνομαι': F('fast switch: wrong card')
    elif await pg2.evaluate("document.getElementById('par').hidden"): F('fast switch: verb table button missing')
    else:
        await pg2.locator('#par').click(); await pg2.wait_for_timeout(600)
        if not await pg2.locator('#pd .cjt').count(): F('fast switch: the earlier noun table replaced the verb table')
    for e in errs: F(f'JS error: {e[:200]}')
    await ctx.close()

# ---------- the start page: contents list of the tab "Texts" ----------
ENTRIES = [block[a:b] for a, b in zip([m.start() for m in re.finditer(r"\{ id: '", block)], [m.start() for m in re.finditer(r"\{ id: '", block)][1:] + [len(block)])]
NREAD = sum('study: true' not in e for e in ENTRIES)
STUDY = [re.match(r"\{ id: '(\w+)'", e).group(1) for e in ENTRIES if 'study: true' in e]
NAUTH = len({re.search(r"author: \{ en: '([^']+)'", e).group(1) for e in ENTRIES if 'study: true' not in e})
async def library_page(b, vw, name):
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]})   # empty localStorage: a first visit
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    F = lambda m: fails.append(f'{name} start page: {m}')
    await pg.goto(BASE)
    try:
        await pg.wait_for_selector('.tocrow', timeout=10000)
    except Exception:
        F('no contents list (.tocrow)'); await ctx.close(); return
    ext = lambda h: pg.evaluate("h => { const a = document.querySelector(`.tocrow[href='${h}'] .ext`); return a ? a.textContent : null }", h)
    async def lang(l): await pg.locator(f'.lang button[data-lang={l}]').click(); await pg.wait_for_selector('.tocrow')
    rows = await pg.locator('.tocrow').count()
    if rows != NREAD: F(f'{rows} rows, {NREAD} reading texts in TEXTS')
    heads = await pg.locator('.toc h2').count()
    if heads != NAUTH: F(f'{heads} author headings, {NAUTH} authors in TEXTS')
    bad = await pg.evaluate("[...document.querySelectorAll('.tocrow')].filter(a => !a.querySelector('svg.ic path') || !a.querySelector('.ext').textContent.trim() || !a.querySelector('.tt b').textContent.trim()).map(a => a.getAttribute('href'))")
    if bad: F(f'rows without icon, title or extent: {bad}')
    if '[' in (await pg.evaluate("document.querySelector(\".tocrow[href='#xapology'] .tt b\").textContent")): F('Apology of Xenophon: the bracketed part of the title is shown in the list')
    for l, want in (('en', {'#apology': '17a–42a', '#anabasis-1': '7 books', '#symposium': '9 chapters', '#xapology': '34 sections'}),
                    ('ka', {'#anabasis-1': '7 წიგნი', '#symposium': '9 თავი', '#xapology': '34 პარაგრაფი'}),
                    ('ru', {'#apology': '17a–42a', '#anabasis-1': '7 книг', '#memorabilia-1': '4 книги', '#xapology': '34 параграфа', '#symposium': '9 глав', '#oeconomicus': '21 глава'})):
        await lang(l)
        for h, w in want.items():
            got = await ext(h)
            if got != w: F(f'{l} {h}: extent {got!r}, expected {w!r}')
        # the page still says that a translation can be shown (the sentence moved from the heading to "How to read")
        said = {'en': 'Translations can be shown under each section', 'ru': 'Перевод можно показать под каждым разделом', 'ka': 'ყოველი მონაკვეთის ქვეშ შეგიძლიათ თარგმანის ჩვენება'}[l]
        if said not in await pg.evaluate("document.getElementById('app').innerText"): F(f'{l}: the start page no longer says that translations can be shown')
    sub = await pg.evaluate("[...document.querySelectorAll('.tocsub span:last-child')].map(x => x.textContent)")
    if sub != ['18 сочинений', '6 сочинений'] and NREAD == 24: F(f'ru: numbers of works {sub}')
    pl = re.search(r"const plRu = (.*?);\n", app)
    if not pl: F('plRu: not found in js/app.js')
    else:
        got = await pg.evaluate(f"[21, 22, 25, 11, 1, 3, 112].map(n => ({pl.group(1)})(n, 'сочинение', 'сочинения', 'сочинений'))")
        if got != ['сочинение', 'сочинения', 'сочинений', 'сочинений', 'сочинение', 'сочинения', 'сочинений']: F(f'plRu: {got}')
    if await pg.evaluate("icon('nosuchtext') !== icon('_roll') || !icon('nosuchtext').includes('<path')"): F('a text without an icon does not get the neutral roll')
    gap = await pg.evaluate("document.querySelector('.howto').getBoundingClientRect().top - document.querySelector('.tocs').getBoundingClientRect().bottom")
    if gap > 1: F(f'{round(gap)} px of an empty block between the list and "How to read"')
    cols = await pg.evaluate("new Set([...document.querySelectorAll('.toc')[0].querySelectorAll('.tocrow')].map(a => Math.round(a.getBoundingClientRect().left))).size")
    if cols != (2 if vw[0] >= 1000 else 1): F(f'{cols} columns of rows at width {vw[0]}')
    if vw[0] < 1000:
        await pg.set_viewport_size({'width': 360, 'height': 800}); await pg.wait_for_timeout(200)
        over = await pg.evaluate("[document.documentElement.scrollWidth > innerWidth ? 'page' : '', ...[...document.querySelectorAll('.tocrow')].filter(a => a.scrollWidth > a.clientWidth + 1 || a.getBoundingClientRect().right > innerWidth).map(a => a.getAttribute('href'))].filter(Boolean)")
        if over: F(f'wider than a 360 px screen: {over}')
        await pg.set_viewport_size({'width': vw[0], 'height': vw[1]})
    # a choice of author saved by the old start page is ignored
    await pg.evaluate("localStorage.setItem('anagnosis', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('anagnosis') || '{}'), { auth: 'Plato' })))")
    await pg.reload(); await pg.wait_for_selector('.tocrow')
    if await pg.locator('.tocrow').count() != NREAD or await pg.locator('.toc h2').count() != NAUTH: F('with an author saved by the old page not all works are shown')
    # the tab of the study materials: cards, each with an icon, the title in the interface language first and the Greek name second
    await pg.locator('[data-tab=study]').click(); await pg.wait_for_timeout(200)
    n = await pg.locator('.shelf .book').count()
    if n != len(STUDY) + 3 or await pg.locator('.tocrow').count(): F(f'tab "Study materials": {n} cards ({len(STUDY)} study texts and 3 pages expected), or the contents list is shown there')
    bad = await pg.evaluate("[...document.querySelectorAll('.shelf .book')].filter(a => { const t = a.querySelector('.ti'), g = a.querySelector('.grs'); return !a.querySelector('svg.ic path') || !t || !g || !t.textContent.trim() || !g.textContent.trim() || !(t.compareDocumentPosition(g) & Node.DOCUMENT_POSITION_FOLLOWING); }).map(a => a.getAttribute('href'))")
    if bad: F(f'study cards without an icon, or without the title first and the Greek name second: {bad}')
    roll = await pg.evaluate(f"{json.dumps(STUDY + ['lexicon', 'luo', 'syntax'])}.filter(k => icon(k) === icon('_roll'))")
    if roll: F(f'study materials without an icon of their own: {roll}')
    for l, want in (('en', {'#cherny-1': ('Book of Exercises in Greek Etymology', 'Βιβλίον ἀσκήσεων'), '#lexicon': ('Lexicon', 'Λεξικόν')}),
                    ('ka', {'#cherny-1': ('სავარჯიშოების წიგნი ბერძნულ ეტიმოლოგიაში', 'Βιβλίον ἀσκήσεων')}),
                    ('ru', {'#cherny-1': ('Книга упражнений в греческой этимологии', 'Βιβλίον ἀσκήσεων'), '#lexicon': ('Лексикон', 'Λεξικόν'), '#syntax': ('Пособия по синтаксису', 'Συντακτικά')})):
        await pg.locator(f'.lang button[data-lang={l}]').click(); await pg.wait_for_selector('.shelf .book')
        for h, w in want.items():
            got = await pg.evaluate("h => { const a = document.querySelector(`.shelf .book[href='${h}']`); return a && a.querySelector('.ti') && a.querySelector('.grs') ? [a.querySelector('.ti').textContent, a.querySelector('.grs').textContent] : null }", h)
            if got != list(w): F(f'{l} study card {h}: {got}, expected {list(w)}')
    if vw[0] < 1000:
        await pg.set_viewport_size({'width': 360, 'height': 800}); await pg.wait_for_timeout(200)
        over = await pg.evaluate("[document.documentElement.scrollWidth > innerWidth ? 'page' : '', ...[...document.querySelectorAll('.shelf .book')].filter(a => a.scrollWidth > a.clientWidth + 1 || a.getBoundingClientRect().right > innerWidth).map(a => a.getAttribute('href'))].filter(Boolean)")
        if over: F(f'study cards wider than a 360 px screen: {over}')
        await pg.set_viewport_size({'width': vw[0], 'height': vw[1]})
    await pg.locator('[data-tab=texts]').click(); await pg.wait_for_selector('.tocrow')
    await pg.locator('.tocrow').first.click()
    try:
        await pg.wait_for_selector('#text .w', timeout=15000)
        if await pg.evaluate('location.hash') != '#apology': F(f"first row opens {await pg.evaluate('location.hash')}")
    except Exception:
        F('a click on the first row does not open the text')
    for e in errs: F(f'JS error: {e[:200]}')
    await ctx.close()
    # the icons are an ornament: if js/icons.js does not arrive, the list is still there
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]})
    await ctx.route('**/js/icons.js*', lambda r: r.abort())
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(BASE); await pg.wait_for_timeout(1500)
    rows = await pg.locator('.tocrow').count()
    if rows != NREAD or errs: F(f'without js/icons.js: {rows} rows of {NREAD}, errors {[e[:80] for e in errs]}')
    await ctx.close()

async def vase_switch(b, vw, name):
    """The way to the vase painting: a small turning amphora in the top bar, beside the language switcher, only inside a dialogue
    that has a vase painting; in the vase painting a link leads back to the same page of the plain text."""
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]})   # empty localStorage: a first visit, interface in English
    pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    F = lambda m: fails.append(f'{name} vase switch: {m}')
    BOX = "s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom, w: r.width, h: r.height } }"
    box = lambda s: pg.evaluate(BOX, s)
    painted = "() => { const c = document.querySelector('.top .vasesw canvas'); return !!c && c.getContext('2d').getImageData(c.width >> 1, c.height >> 1, 1, 1).data[3] > 0 }"
    try:
        await pg.goto(BASE); await pg.wait_for_selector('.tocrow', timeout=10000)
        if await pg.locator('.vasesw').count(): F('an amphora on the start page')
        top0 = (await box('.top'))['h']
        await pg.goto(BASE + '#apology'); await pg.wait_for_selector('#text .w', timeout=15000)
        if await pg.locator('.vasesw').count(): F('an amphora in the Apology, which has no vase painting')
        await pg.goto(BASE + '#sophist-236'); await pg.wait_for_selector('#text .w', timeout=15000)
        if await pg.locator('#app .vase').count(): F('the block with the amphora still stands above the text')
        if await pg.locator('.top .vasesw').count() != 1:
            F('no amphora in the top bar of the Sophist'); await ctx.close(); return
        s, l, br, bm, top = [await box(q) for q in ('.top .vasesw', '.top .lang', '.top .brand', '#bm', '.top')]
        if s['w'] < 40 or s['h'] < 40: F(f"the amphora is {s['w']:.0f} x {s['h']:.0f} px, too small to tap")
        if not (0 <= l['l'] - s['r'] <= 24 and abs((s['t'] + s['b']) - (l['t'] + l['b'])) <= 12): F(f'the amphora is not just left of the language switcher: {s} / {l}')
        if br['r'] > s['l'] + 1: F('the amphora overlaps the name of the site')
        if bm['l'] < l['r'] - 1: F('the bookmark no longer stands right of the language switcher')
        if abs(top['h'] - top0) > 1: F(f"the top bar grew from {top0:.0f} to {top['h']:.0f} px")
        if not (await pg.get_attribute('.top .vasesw', 'href') or '').endswith('vase/sophist.html#236'): F(f"it leads to {await pg.get_attribute('.top .vasesw', 'href')}")
        if await pg.get_attribute('.top .vasesw', 'aria-label') != 'Read the dialogue as a vase painting': F(f"English label: {await pg.get_attribute('.top .vasesw', 'aria-label')}")
        try:
            await pg.wait_for_function(painted, timeout=10000)
            a = await pg.evaluate("document.querySelector('.top .vasesw canvas').toDataURL()"); await pg.wait_for_timeout(1500)
            if a == await pg.evaluate("document.querySelector('.top .vasesw canvas').toDataURL()"): F('the amphora does not turn')
        except Exception: F('the amphora is not painted')
        if await pg.locator('.top .vasesw.plain').count(): F('the plain outline is shown although the amphora is painted')
        # another page of the dialogue: the same amphora (not painted anew), leading to the new page; another language: its label
        await pg.evaluate("document.querySelector('.top .vasesw canvas').dataset.k = 1")
        await pg.goto(BASE + '#sophist-240'); await pg.wait_for_function("document.querySelector('.pages [aria-current=true][data-p]').textContent === '240'", timeout=15000)
        if not await pg.locator('.top .vasesw canvas[data-k]').count(): F('the amphora is made anew on every page')
        if not (await pg.get_attribute('.top .vasesw', 'href') or '').endswith('#240'): F('on page 240 it does not lead to 240')
        await pg.locator('.lang button[data-lang=ru]').click(); await pg.wait_for_timeout(400)
        if await pg.get_attribute('.top .vasesw', 'aria-label') != 'Прочитать диалог в формате вазописи': F(f"Russian label: {await pg.get_attribute('.top .vasesw', 'aria-label')}")
        if await pg.locator('.top .vasesw').count() != 1: F('two amphoras after a change of language')
        # straight from one dialogue with a vase painting to another: one amphora, with the picture and the address of the new dialogue;
        # then straight to a dialogue without one: no amphora; and back
        cur = "p => { const e = document.querySelector('.pages [aria-current=true][data-p]'); return !!e && e.textContent === p }"
        await pg.goto(BASE + '#meno-85'); await pg.wait_for_function(cur, arg='85', timeout=15000); await pg.wait_for_function("location.hash.startsWith('#meno') && document.querySelector('#text .w')", timeout=15000)
        if await pg.locator('.top .vasesw').count() != 1: F(f"from the Sophist to the Meno: {await pg.locator('.top .vasesw').count()} amphoras")
        elif 'img/vase/meno.webp' not in (await pg.get_attribute('.top .vasesw canvas', 'data-skin') or '') or not (await pg.get_attribute('.top .vasesw', 'href') or '').endswith('vase/meno.html#85'):
            F(f"in the Meno the amphora is still that of the Sophist: {await pg.get_attribute('.top .vasesw canvas', 'data-skin')}, {await pg.get_attribute('.top .vasesw', 'href')}")
        else:
            try: await pg.wait_for_function(painted, timeout=10000)
            except Exception: F('the amphora of the Meno is not painted')
        await pg.goto(BASE + '#apology'); await pg.wait_for_function("location.hash === '#apology' && !document.querySelector('.pages [aria-current=true][data-p]')?.textContent.startsWith('85')", timeout=15000); await pg.wait_for_timeout(600)
        if await pg.locator('.vasesw').count(): F('from the Meno to the Apology: the amphora stays in the top bar')
        await pg.goto(BASE + '#sophist-240'); await pg.wait_for_function(cur, arg='240', timeout=15000)
        if await pg.locator('.top .vasesw').count() != 1 or 'sophist' not in (await pg.get_attribute('.top .vasesw canvas', 'data-skin') or ''): F('back in the Sophist: its amphora is not there')
        # narrow phones (360 and 320 px): nothing wider than the screen, nothing on top of anything else, neither the name of the site
        # nor the language buttons squeezed or cut off
        for w, lw in ((360, 40), (320, 36)):
            await pg.set_viewport_size({'width': w, 'height': 780}); await pg.wait_for_timeout(300)
            s, l, br, bm = [await box(q) for q in ('.top .vasesw', '.top .lang', '.top .brand', '#bm')]
            if await pg.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth'): F(f'{w} px: the page is wider than the screen')
            if s['l'] < 0 or bm['r'] > w + .5 or br['r'] > s['l'] + 1 or s['r'] > l['l'] + 1 or bm['l'] < l['r'] - 1: F(f'{w} px: the top bar does not fit: name {br}, amphora {s}, languages {l}, bookmark {bm}')
            cut = await pg.evaluate("lw => { const l = document.querySelector('.top .lang').getBoundingClientRect(); return [...document.querySelectorAll('.top .lang button')].filter(b => { const r = b.getBoundingClientRect(); return r.right > l.right + .5 || r.left < l.left - .5 || r.width < lw }).map(b => b.textContent) }", lw)
            if cut: F(f'{w} px: the language buttons {cut} are squeezed or cut off beside the amphora')
            if await pg.evaluate("(() => { const b = document.querySelector('.top .brand'); return b.scrollWidth > b.clientWidth + 1 })()"): F(f'{w} px: the name of the site is squeezed beside the amphora')
            if s['w'] < 30: F(f"{w} px: the amphora is only {s['w']:.0f} px wide")
        await pg.set_viewport_size({'width': vw[0], 'height': vw[1]})
        # into the vase painting at the same page, and back to the same page of the plain text
        await pg.click('.top .vasesw'); await pg.wait_for_selector('#gr .w', timeout=15000)
        if not (await pg.inner_text('#ref')).startswith('240'): F(f"the vase painting opens at {await pg.inner_text('#ref')}, not at 240")
        if not (await pg.inner_text('#back')).strip() or not await pg.locator('#back').is_visible(): F('no way back to the plain text in the vase painting')
        await pg.click('#back'); await pg.wait_for_selector('#text .w', timeout=15000)
        if '#sophist-240' not in pg.url: F(f'the way back leads to {pg.url}')
        if await pg.locator('.top .vasesw').count() != 1: F('no amphora after coming back')
        await pg.goto(BASE + '#'); await pg.wait_for_selector('.tocrow', timeout=10000)
        if await pg.locator('.vasesw').count(): F('the amphora stays in the top bar after leaving the dialogue')
    except Exception as e: F(str(e).splitlines()[0][:160])
    if errs: F(f'JavaScript errors: {errs[:2]}')
    await ctx.close()
    # the amphora cannot be painted (its program or its picture did not arrive): a plain outline of an amphora leads the same way
    for what, pat in (('js/amphora.js', '**/js/amphora.js*'), ('the picture', '**/img/vase/*')):
        ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page()
        await pg.route(pat, lambda r: r.abort())
        try:
            await pg.goto(BASE + '#sophist-236'); await pg.wait_for_selector('#text .w', timeout=15000)
            await pg.wait_for_selector('.top .vasesw.plain', timeout=10000)
            s = await box('.top .vasesw')
            mark = await pg.evaluate("(() => { const c = getComputedStyle(document.querySelector('.top .vasesw'), '::before'); return c.content !== 'none' && parseFloat(c.width) >= 20 && parseFloat(c.height) >= 28 })()")
            if not mark or s['w'] < 40 or s['h'] < 40: F(f'without {what}: nothing to see or to tap ({s})')
            if not (await pg.get_attribute('.top .vasesw', 'href') or '').endswith('vase/sophist.html#236'): F(f'without {what}: the outline leads nowhere')
        except Exception as e: F(f'without {what}: {str(e).splitlines()[0][:140]}')
        await ctx.close()
    # a copy of the site behind an address that sends pictures on to another one (a preview of a branch): the amphora is painted all the same
    class Far(Quiet):                                                    # the other address answers any site
        def end_headers(self): self.send_header('Access-Control-Allow-Origin', '*'); super().end_headers()
    far = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Far, directory=ROOT))
    class Near(Quiet):
        def do_GET(self):
            if self.path.startswith('/img/vase/'): self.send_response(302); self.send_header('Location', f'http://127.0.0.1:{far.server_port}{self.path}'); self.end_headers()
            else: super().do_GET()
    near = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Near, directory=ROOT))
    for s in (far, near): threading.Thread(target=s.serve_forever, daemon=True).start()
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page()
    try:
        await pg.goto(f'http://localhost:{near.server_port}/#sophist-236'); await pg.wait_for_selector('#text .w', timeout=15000)
        await pg.wait_for_function(painted, timeout=8000)
    except Exception: F('the picture of the amphora comes from another address: the amphora is not painted')
    await ctx.close(); near.shutdown(); far.shutdown()

async def vase_translation(b, vw, name):
    """Vase paintings: the button for the translation is there in every language of the interface; where the text has no translation into
    that language (Meno: none into English) it gives those there are, with a choice between them, and says so in the lang attribute."""
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}, reduced_motion='reduce'); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    F = lambda m: fails.append(f'{name} vase translation: {m}')
    st = lambda: pg.evaluate("() => { const q = i => document.getElementById(i), t = q('tr'); return { tog: !q('tog').hidden && q('tog').getBoundingClientRect().height > 30, on: q('tog').getAttribute('aria-pressed'), tr: t.hidden ? '' : t.textContent, lang: t.lang, ch: q('trl').hidden ? '' : [...q('trl').children].map(x => x.textContent + (x.getAttribute('aria-pressed') === 'true' ? '*' : '')).join(' '), wide: document.documentElement.scrollWidth > innerWidth } }")
    CY = lambda s: bool(re.search('[а-я]', s)); GE = lambda s: bool(re.search('[ა-ჰ]', s))
    try:
        await pg.goto(BASE + 'vase/meno.html'); await pg.wait_for_selector('#gr .w', timeout=15000)
        z = await st()
        if not z['tog'] or z['on'] != 'false' or z['tr']: F(f'Meno in English, first visit: the button must be there, not pressed, no translation: {z}')
        await pg.click('#tog'); z = await st()
        if z['on'] != 'true' or not CY(z['tr']) or z['lang'] != 'ru' or z['ch'] != 'RU* GE': F(f'Meno in English, button pressed: {z}')
        await pg.click('#trl [data-tr=ka]'); z = await st()
        if not GE(z['tr']) or z['lang'] != 'ka' or z['ch'] != 'RU GE*': F(f'Meno in English, Georgian chosen: {z}')
        await pg.reload(); await pg.wait_for_selector('#gr .w', timeout=15000); z = await st()
        if not GE(z['tr']): F(f'the choice is not kept after a reload: {z}')
        await pg.click('#tog'); z = await st()
        if z['on'] != 'false' or z['tr'] or z['ch']: F(f'switched off: {z}')
        await pg.click('#tog'); await pg.click('#l-ru'); z = await st()
        if not CY(z['tr']) or z['ch'] != 'RU* GE': F(f'Russian interface: the translation follows it: {z}')
        await pg.click('#l-en'); z = await st()
        if not CY(z['tr']): F(f'from Russian to English the Russian translation stays: {z}')
        await pg.goto(BASE + 'vase/sophist.html'); await pg.wait_for_selector('#gr .w', timeout=15000); z = await st()
        if not z['tog'] or z['on'] != 'true' or z['lang'] != 'en' or CY(z['tr']) or GE(z['tr']) or not z['tr'] or z['ch'] != 'EN* RU GE': F(f'Sophist in English: {z}')
        await pg.set_viewport_size({'width': 320, 'height': 700}); await pg.wait_for_timeout(200); z = await st()
        if z['wide']: F('wider than a screen of 320 px')
        if errs: F(f'JavaScript errors: {errs[:2]}')
    except Exception as e: F(f'stopped: {str(e).splitlines()[0][:160]}')
    await ctx.close()

async def ruler(b, vw, name):
    """The reading ruler: off on a first visit, switched on beside the gear, across the whole window, moved by mouse and keys, kept
    after a reload and on another page, never over the controls or the word card, not on the start page."""
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    F = lambda m: fails.append(f'{name} ruler: {m}')
    box = lambda s: pg.evaluate("s => { const e = document.querySelector(s); if (!e || e.hidden) return null; const r = e.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom } }", s)
    try:
        await pg.goto(BASE + '#anabasis-6-3'); await pg.wait_for_selector('#text .w', timeout=15000)
        if await box('#rule'): F('shown on a first visit')
        g, l = await box('#gear'), await box('.rulerl')
        if l['l'] < g['r'] - 1 and l['t'] < g['b'] - 1: F(f'the switch does not stand after the gear: {g} {l}')
        await pg.check('#ruler'); r = await box('#rule'); w = await pg.evaluate('document.documentElement.clientWidth')
        if not r or r['l'] > 0 or r['r'] < w: F(f'not across the whole window: {r}')
        await pg.mouse.move(w / 2, r['t'] + 10); await pg.mouse.down(); await pg.mouse.move(w / 2, r['t'] + 130, steps=4); await pg.mouse.up(); q = await box('#rule')
        if abs(q['t'] - r['t'] - 120) > 2: F(f"dragged by 120 px it moved by {q['t'] - r['t']}")
        await pg.focus('#rule'); await pg.keyboard.press('ArrowUp'); k = await box('#rule')
        if abs(q['t'] - k['t'] - 8) > 1: F('the arrow key does not move it')
        await pg.reload(); await pg.wait_for_selector('#text .w', timeout=15000); z = await box('#rule')
        if not z or abs(z['t'] - k['t']) > 1: F(f'its place is not kept after a reload: {k} {z}')
        await pg.evaluate('scrollTo(0, 900)'); await pg.wait_for_timeout(300)
        await pg.mouse.move(w / 2, z['t'] + 10); await pg.mouse.down(); await pg.mouse.move(w / 2, 1, steps=4); await pg.mouse.up(); u, bar = await box('#rule'), await box('.bar')
        if u['t'] < bar['b'] - 1: F(f'it goes over the controls: {u} {bar}')
        await pg.evaluate("[...document.querySelectorAll('#text .w')].find(e => { const r = e.getBoundingClientRect(); return r.top > innerHeight * .55 && r.bottom < innerHeight - 40 }).click()"); await pg.wait_for_selector('#card.on'); await pg.wait_for_timeout(300)
        if not await pg.evaluate("() => { const c = document.getElementById('card').getBoundingClientRect(), r = document.getElementById('rule'); r.style.top = c.top + 20 + 'px'; return !!document.elementFromPoint(c.left + c.width / 2, c.top + 30).closest('#card') }"): F('it lies over the word card')
        await pg.goto(BASE + '#'); await pg.wait_for_selector('.tocrow', timeout=10000)
        if await box('#rule'): F('shown on the start page')
        await pg.goto(BASE + '#meno-70'); await pg.wait_for_selector('#text .w', timeout=15000)
        if not await box('#rule'): F('not shown in another text')
        await pg.uncheck('#ruler')
        if await box('#rule'): F('cannot be switched off')
        if errs: F(f'JavaScript errors: {errs[:2]}')
    except Exception as e: F(f'stopped: {str(e).splitlines()[0][:160]}')
    await ctx.close()

async def ruler_touch(b, vw, name):
    """The reading ruler under a finger (touch events of the browser, not mouse events): switched on by a tap, it follows the finger, the page
    stays where it is meanwhile; a swipe over the text scrolls the page and leaves the ruler; a tap, a second finger and a gesture the
    system breaks off do no harm; the line below it can still be tapped."""
    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}, has_touch=True, is_mobile=vw[0] < 600); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    F = lambda m: fails.append(f'{name} ruler by touch: {m}'); cdp = await ctx.new_cdp_session(pg)
    async def send(kind, *p): await cdp.send('Input.dispatchTouchEvent', {'type': 'touch' + kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(p)]})
    async def drag(x, y, y2, end='End', steps=8):
        await send('Start', (x, y))
        for k in range(1, steps + 1): await send('Move', (x, y + (y2 - y) * k / steps)); await pg.wait_for_timeout(16)
        await send(end); await pg.wait_for_timeout(250)
    st = lambda: pg.evaluate("() => { const r = document.getElementById('rule'), q = r && !r.hidden && r.getBoundingClientRect(); return { y: scrollY, t: q ? q.top : null, b: q ? q.bottom : null, kept: JSON.parse(localStorage.getItem('anagnosis') || '{}').rulerY } }")
    try:
        await pg.goto(BASE + '#anabasis-6-3'); await pg.wait_for_selector('#text .w', timeout=15000)
        c = await pg.evaluate("() => { const r = document.querySelector('.rulerl').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, h: r.height } }")
        if c['h'] < 36: F(f"the switch is {c['h']:.0f} px high")
        await pg.touchscreen.tap(c['x'], c['y']); a = await st()
        if a['t'] is None: F('a tap does not switch it on'); await ctx.close(); return
        await pg.evaluate('scrollTo(0, 700)'); await pg.wait_for_timeout(300); a = await st(); x = vw[0] / 2
        await drag(x, a['t'] + 15, a['t'] + 135); q = await st()
        if abs(q['t'] - a['t'] - 120) > 3: F(f"the finger went 120 px, the ruler {q['t'] - a['t']:.0f}")
        if abs(q['y'] - a['y']) > 1: F(f"the page scrolled by {q['y'] - a['y']:.0f} px while the ruler was moved")
        if q['kept'] != round(q['t']): F(f'its place is not kept: {q}')
        await drag(x, q['t'] - 7, q['t'] - 67); z = await st()                # taken a little above the band
        if abs(q['t'] - z['t'] - 60) > 3: F(f"taken just above its upper edge it moved by {q['t'] - z['t']:.0f}, not 60")
        await drag(x, z['b'] + 120, z['b'] - 60); w = await st()              # a swipe that starts on the text
        if w['y'] - z['y'] < 60: F('a swipe over the text does not scroll the page')
        if abs(w['t'] - z['t']) > 1: F('a swipe over the text moves the ruler')
        await pg.touchscreen.tap(x, w['t'] + 15); v = await st()
        if abs(v['t'] - w['t']) > 1: F('a tap moves it')
        await send('Start', (x, v['t'] + 15)); await send('Move', (x, v['t'] + 55)); await send('Move', (x, v['t'] + 55), (x + 60, v['t'] + 300)); await send('Move', (x, v['t'] + 65), (x + 60, v['t'] + 420)); await send('End'); await pg.wait_for_timeout(200); u = await st()
        if not 40 <= u['t'] - v['t'] <= 60: F(f"a second finger on the screen: the ruler went {u['t'] - v['t']:.0f} px, the first finger 50")
        await drag(x, u['t'] + 15, u['t'] + 55, end='Cancel'); await pg.wait_for_timeout(100); k = await st(); await send('Start', (3, k['b'] + 90)); await send('Move', (3, k['b'] + 95)); await send('End')   # in the margin: a tap on the text would open a card
        if (await st())['t'] != k['t'] or k['kept'] != round(k['t']): F('after a gesture broken off by the system it hangs on the finger or forgets its place')
        await drag(x, k['t'] + 15, vw[1] - 2); m = await st()
        if m['b'] > vw[1]: F('it can be drawn out of the window')
        await drag(x, m['t'] + 15, m['t'] - 200)
        p = await pg.evaluate("() => { const r = document.getElementById('rule').getBoundingClientRect(); for (const e of document.querySelectorAll('#text .w')) { const q = e.getBoundingClientRect(); if (q.top > r.bottom && q.top < r.bottom + 60 && q.left > 40) return { x: q.left + q.width / 2, y: q.top + q.height / 2, i: e.dataset.i } } return null }")
        if p:
            await pg.touchscreen.tap(p['x'], p['y']); await pg.wait_for_timeout(400)
            if not await pg.locator('#card.on').count(): F('a word just below the ruler cannot be tapped right after the ruler was moved')
        else: F('no word below the ruler: the test shows nothing')
        if errs: F(f'JavaScript errors: {errs[:2]}')
    except Exception as e: F(f'stopped: {str(e).splitlines()[0][:160]}')
    await ctx.close()

async def main():
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch(executable_path=chrome, args=['--no-proxy-server', '--no-sandbox'])
        except Exception as e:
            print('SKIP: no browser:', str(e).splitlines()[0]); sys.exit(2)
        for vw, name in (((430, 900), 'phone'), ((1280, 900), 'desktop')):
            try:
                if os.environ.get('ONLY_RULER'): await ruler(b, vw, name); await ruler_touch(b, vw, name); await vase_translation(b, vw, name); continue
                if os.environ.get('ONLY_LEX'):
                    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page(); await adverbs(pg, lambda m: fails.append(f'{name} {m}')); await ctx.close(); continue
                if os.environ.get('ONLY_VOICE'):
                    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page(); await voices(pg, lambda m: fails.append(f'{name} {m}')); await ctx.close(); continue
                if os.environ.get('ONLY_SENSES'):
                    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page(); await senses_by_place(pg, lambda m: fails.append(f'{name} {m}')); await ctx.close(); continue
                if os.environ.get('ONLY_CELLS'):
                    ctx = await b.new_context(viewport={'width': vw[0], 'height': vw[1]}); pg = await ctx.new_page(); await verb_cells(pg, lambda m: fails.append(f'{name} {m}')); await ctx.close(); continue
                if os.environ.get('ONLY_VASE'): await vase_switch(b, vw, name); await vase_translation(b, vw, name); continue
                await library_page(b, vw, name)
                if os.environ.get('ONLY_LIBRARY'): continue
                await vase_switch(b, vw, name); await vase_translation(b, vw, name); await ruler(b, vw, name); await ruler_touch(b, vw, name)
                if not os.environ.get('ONLY_FEATURES'): await run(b, vw, name)
                await features(b, vw, name)
            except Exception as e:
                fails.append(f'{name}: stopped: {str(e).splitlines()[0]}')
        await b.close()

asyncio.run(main())
srv.shutdown()
for f in fails:
    print('FAIL', f)
print(f'{len(routes)} texts, {len(hids)} handouts, 2 screen sizes; FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
