#!/usr/bin/env python3
"""The vase paintings (vase/<text>.html): every text with `vase: true` in TEXTS of js/app.js has its page, program, steps, picture of the
amphora and step tool; and the files that change with a publication carry the stamp of the site (?v= of js/app.js in index.html), so that
tools/publish.sh renews it there too (it renews the stamp in index.html and js/*.js): steps and word cards must arrive together.

usage: python3 tools/test_vase.py        exit 1 on a failure
(The steps themselves are compared with the text by tools/vase/<text>_steps.py --check, the pages are walked by tools/test_browser.py.)"""
import os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf8').read()
fails = []
def fail(m): fails.append(m); print('FAIL', m)
app, idx = rd('js/app.js'), rd('index.html')
ids = re.findall(r"^\s*\{ id: '(\w+)', vase: true,", app, re.M)
if not ids: fail("js/app.js: no text with `vase: true` in TEXTS (or the entry is written another way than { id: '…', vase: true, …)")
for i in ids:
    for f in (f'vase/{i}.html', f'js/vase-{i}.js', f'data/vase/{i}.json', f'img/vase/{i}.webp', f'tools/vase/{i}_steps.py'):
        if not os.path.exists(os.path.join(ROOT, f)): fail(f'{i}: {f} is missing')
    if os.path.exists(os.path.join(ROOT, f'vase/{i}.html')):
        for s in ('vase-core.js', f'vase-{i}.js'):
            if f'../js/{s}?v=' not in rd(f'vase/{i}.html'): fail(f'vase/{i}.html does not load js/{s}')
for f in sorted(os.listdir(os.path.join(ROOT, 'vase'))):
    if f.endswith('.html') and f[:-5] not in ids: fail(f"vase/{f}: no text '{f[:-5]}' with `vase: true` in TEXTS, so no amphora leads to it")
# the languages stand in the order of the main pages, and before the program runs the page is in the default one, the first
bar = lambda h, a: re.findall(rf'<button[^>]*{a}="(\w\w)" aria-pressed="(\w+)">(\w\w)</button>', h); main = bar(idx, 'data-lang')
if not main: fail('index.html: the language switcher was not found')
for i in ids:
    h = rd(f'vase/{i}.html')
    if bar(h, 'data-l') != main: fail(f'vase/{i}.html: languages {bar(h, "data-l")}, on the main pages {main}')
    if f'<html lang="{main[0][0] if main else "en"}">' not in h: fail(f'vase/{i}.html: lang of the page is not that of the default language')
    if re.search('[А-Яа-яЁё]', re.sub(r'<style>.*?</style>|<script.*?</script>|<!--.*?-->', '', h, flags=re.S)): fail(f'vase/{i}.html: Russian words stand in the page before the program has run')
st = re.search(r'js/app\.js\?v=([^"]+)"', idx)
for f, pat, what in (('js/vase-core.js', r"data/[\w/${}.]+\.json\?v=([\w]+)", 'data'), ('js/app.js', r"img/vase/[^?'\"`]+\?v=([\w]+)", 'the picture of the amphora'), ('index.html', r'js/amphora\.js\?v=([^"]+)"', 'js/amphora.js')):
    vs = re.findall(pat, rd(f))
    if not vs: fail(f'{f}: no ?v= on {what}')
    for v in vs:
        if not st or v != st.group(1): fail(f'{f}: {what} has the stamp {v}, the site has {st.group(1) if st else None}: tools/publish.sh would not renew it')
print(f'{len(ids)} vase paintings ({", ".join(ids)}): pages, programs, steps, pictures, stamp of the site; FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
