#!/usr/bin/env python3
"""Checks of the start page (the contents list of the tab "Texts") that need no browser.

usage: python3 tools/test_library.py

  - js/icons.js is what tools/icons/build.py makes from tools/icons/glyphs.py;
  - every icon belongs to a text of js/app.js (TEXTS) or to one of the three pages of the study materials (lexicon, luo,
    syntax); the icon of a reading text has a line in tools/icons/subjects.tsv; the neutral roll (_roll) exists. A text or
    page without an icon of its own is a NOTE, not a failure: it is shown with the roll;
  - what an icon shows stands in the work: the Greek words of its line in subjects.tsv are in the site's text at the
    reference given there;
  - the extent shown in a row: `range` of a Stephanus text is the first and the last section of its data, `n` of a
    one-file work is its number of chapters (of sections, when it has one chapter). A failure prints the value to write.
Exit code 1 if anything FAILs.
"""
import json, os, re, subprocess, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
N = lambda s: unicodedata.normalize('NFC', s)
fails, notes = [], []
def fail(m): fails.append(m)

def texts():
    """The entries of TEXTS in js/app.js: id, study, files, range, n."""
    app = open(os.path.join(ROOT, 'js/app.js'), encoding='utf8').read()
    block = app[app.index('const TEXTS = ['):]
    block = block[:block.index('\n];')]
    out = []
    starts = [m.start() for m in re.finditer(r"\{ id: '", block)]
    for a, b in zip(starts, starts[1:] + [len(block)]):
        e = block[a:b]
        r = re.search(r"\brange: '([^']*)'", e); n = re.search(r"\bn: (\d+)", e)
        out.append({'id': re.match(r"\{ id: '(\w+)'", e).group(1), 'study': 'study: true' in e,
                    'files': re.findall(r"'(data/[^']+\.json)'", e), 'range': r.group(1) if r else None, 'n': int(n.group(1)) if n else None})
    return out

def data(rel):
    return json.load(open(os.path.join(ROOT, rel), encoding='utf8'))

def section(t, ref):
    """The text of the section a reference names: 30e, 4.7.24 (book.chapter.section), 2.1 (chapter.section), 23 (section)."""
    files = t['files']
    m = re.fullmatch(r'(\d+)([a-e])', ref)
    if m:
        page, sec, d = int(m.group(1)), 'abcde'.index(m.group(2)) + 1, data(files[0])
    else:
        p = [int(x) for x in ref.split('.')]
        if len(files) > 1:
            if len(p) != 3: return None
            f = [x for x in files if x.endswith(f'-{p[0]}.json')]
            if not f: return None
            d, page, sec = data(f[0]), p[1], p[2]
        else:
            d = data(files[0])
            if len(p) == 1: page, sec = d['pages'][0][0], p[0]
            elif len(p) == 2: page, sec = p
            else: return None
    for pg in d['pages']:
        if pg[0] == page:
            for s in pg[1]:
                if s[0] == sec: return s[1]
    return None

T = texts()
reading = {t['id']: t for t in T if not t['study']}
study = {t['id']: t for t in T if t['study']}
PAGES = ('lexicon', 'luo', 'syntax')          # the three pages of the tab "Study materials" that are not texts

# ---------- icons ----------
build = os.path.join(ROOT, 'tools/icons/build.py')
if not os.path.exists(build):
    fail('tools/icons/build.py: missing')
else:
    r = subprocess.run([sys.executable, build, '--check'], capture_output=True, text=True)
    if r.returncode: fail('js/icons.js is not what tools/icons/build.py makes: run it. ' + (r.stdout + r.stderr).strip()[-200:])
icons = set()
p = os.path.join(ROOT, 'js/icons.js')
if not os.path.exists(p):
    fail('js/icons.js: missing')
else:
    icons = set(re.findall(r"^  (\w+): '", open(p, encoding='utf8').read(), re.M))
    if '_roll' not in icons: fail('js/icons.js: the neutral roll (_roll) is missing')
    for k in sorted(icons - {'_roll'} - set(reading) - set(study) - set(PAGES)): fail(f'js/icons.js: icon {k} is neither a text of TEXTS nor a page of the study materials')
    for k in sorted((set(reading) | set(study) | set(PAGES)) - icons): notes.append(f'{k}: no icon of its own yet (shown with the roll); draw one in tools/icons/glyphs.py')
subjects = {}
p = os.path.join(ROOT, 'tools/icons/subjects.tsv')
if not os.path.exists(p):
    fail('tools/icons/subjects.tsv: missing')
else:
    for i, ln in enumerate(open(p, encoding='utf8').read().splitlines(), 1):
        if not ln.strip() or ln.startswith('#'): continue
        c = ln.split('\t')
        if len(c) != 4 or not all(x.strip() for x in c): fail(f'subjects.tsv line {i}: 4 filled columns expected (id, subject, Greek words, reference)'); continue
        tid, subj, greek, ref = (x.strip() for x in c)
        if tid in subjects: fail(f'subjects.tsv line {i}: {tid} twice')
        subjects[tid] = (subj, greek, ref)
        if tid not in reading: fail(f'subjects.tsv line {i}: {tid} is not a reading text of TEXTS'); continue
        s = section(reading[tid], ref)
        if s is None: fail(f'subjects.tsv {tid}: no section {ref} in the data')
        elif N(greek) not in N(s): fail(f'subjects.tsv {tid}: «{greek}» does not stand in {ref}')
    for k in sorted((icons & set(reading)) - set(subjects)): fail(f'subjects.tsv: no line for the icon {k} (what it shows, the Greek words, the reference)')
    for k in sorted(set(subjects) - icons): fail(f'subjects.tsv: {k} has a line but no icon')

# ---------- extent of a work, as the rows show it ----------
for t in reading.values():
    if not t['files'] or len(t['files']) > 1: continue          # a work in books shows the number of its books
    d = data(t['files'][0]); pages = d['pages']
    if d.get('scheme') == 'stephanus':
        want = f"{pages[0][0]}{'abcde'[pages[0][1][0][0] - 1]}–{pages[-1][0]}{'abcde'[pages[-1][1][-1][0] - 1]}"
        if t['range'] != want: fail(f"{t['id']}: TEXTS has range {t['range']!r}, the data go from {want}: write range: '{want}' into its entry in js/app.js")
    else:
        want = len(pages) if len(pages) > 1 else len(pages[0][1])
        if t['n'] != want: fail(f"{t['id']}: TEXTS has n {t['n']!r}, the data have {want} {'chapters' if len(pages) > 1 else 'sections'}: write n: {want} into its entry in js/app.js")

for m in notes: print('NOTE', m)
for m in fails[:40]: print('FAIL', m)
print(f'{len(reading)} reading texts, {len(study)} study texts and {len(PAGES)} pages, {len(icons - {"_roll"})} icons, {len(subjects)} subjects checked in the text; FAIL: {len(fails)}   NOTE: {len(notes)}')
sys.exit(1 if fails else 0)
