#!/usr/bin/env python3
"""Structure checks for the site data (run before every publish, see tools/check.sh).

usage: python3 tools/test_data.py

Checks every reading text listed in js/app.js (TEXTS):
  - the file exists and is valid JSON with W, L, P, pages;
  - every word points to an existing lemma (W[1]) and parse (W[2]);
  - sections (pages) cover the words in order, without gaps or overlaps;
  - lemma entries have 7 fields (8 with a main dictionary entry, which must exist), a headword, part of speech and en / ru / ka meanings
    (a missing meaning is a WARN for rarely used words, a FAIL otherwise);
  - lemma counts (L[5]) match the words;
  - parses have en / ru / ka text;
  - construction marks (C) and fixed expressions (I) point inside the text, idioms exist;
and the shared files:
  - data/lexicon.json lists every lemma used in a text;
  - files named in sw.js and index.html exist.
Exit code 1 if anything FAILs.
"""
import json, os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
N = lambda s: unicodedata.normalize('NFC', s)
NAMED = [l.rstrip('\n').split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stages', 'finite_verbs', 'named.tsv'), encoding='utf8') if l[0] != '#']
FINITE = re.compile(r'(crasis [^·]*· )?verb: .*(indicative|subjunctive|optative|imperative)')
def named_at(d):
    """((section, form or form#n), code) of every finite verb that is no predicate: the place, not only the form (a text has the form ἔστι many times)"""
    import infinitives as inf
    js = [i for i, c in enumerate(d['R']) if c != 'p' and d['W'][i][2] is not None and FINITE.match(d['P'][d['W'][i][2]][0])]; S = inf.sections(d)
    at = {i: next(k for k, (a, b) in S.items() if a <= i < b) for i in js}
    return {((at[i], inf.name(d, '', at[i], i)), d['R'][i]) for i in js}
fails, warns = [], []
def fail(m): fails.append(m)
def warn(m): warns.append(m)

app = open(os.path.join(ROOT, 'js/app.js'), encoding='utf8').read()
block = app[app.index('const TEXTS = ['):]
block = block[:block.index('\n];')]
files = list(dict.fromkeys(re.findall(r"'(data/[^']+\.json)'", block)))
if not files:
    fail('no texts found in js/app.js TEXTS')

used = set()
IDI = json.load(open(os.path.join(ROOT, 'data/idioms.json'), encoding='utf8'))
nwords = 0
for rel in files:
    path = os.path.join(ROOT, rel)
    tid = os.path.basename(rel)[:-5]
    if not os.path.exists(path):
        fail(f'{rel}: missing'); continue
    try:
        d = json.load(open(path, encoding='utf8'))
    except Exception as e:
        fail(f'{rel}: bad JSON {e}'); continue
    if not all(k in d for k in ('W', 'L', 'P', 'pages')):
        fail(f'{rel}: missing W/L/P/pages'); continue
    W, L, P = d['W'], d['L'], d['P']
    nwords += len(W)
    cnt = {}
    for i, w in enumerate(W):
        if not (isinstance(w, list) and len(w) >= 3 and w[0]):
            fail(f'{tid} word {i}: malformed {w!r}'); continue
        if not (0 <= w[1] < len(L)):
            fail(f'{tid} word {i} {w[0]}: lemma index {w[1]} out of range'); continue
        if not (0 <= w[2] < len(P)):
            fail(f'{tid} word {i} {w[0]}: parse index {w[2]} out of range')
        cnt[w[1]] = cnt.get(w[1], 0) + 1
    # sections
    pos = 1
    for pg in d['pages']:
        for sc in pg[1]:
            a, b = sc[2]
            if a != pos:
                fail(f'{tid} {pg[0]}.{sc[0]}: section starts at word {a}, expected {pos}')
            if b < a - 1:
                fail(f'{tid} {pg[0]}.{sc[0]}: empty/reversed range {a}-{b}')
            pos = b + 1
    if pos - 1 != len(W):
        fail(f'{tid}: sections end at word {pos - 1}, text has {len(W)} words')
    # lemmas
    keys = [N(l[0]) for l in L]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        fail(f'{tid}: duplicate lemma keys {" ".join(dup[:5])}')
    for i, l in enumerate(L):
        if len(l) not in (7, 8):
            fail(f'{tid} lemma {i}: {len(l)} fields'); continue
        if len(l) == 8 and not any(m[0] == l[7] for m in L):
            fail(f'{tid} lemma {l[0]}: main dictionary entry {l[7]} missing from the text')
        if not l[0] or not l[1] or not l[2]:
            fail(f'{tid} lemma {i} {l[0]}: empty headword/display/pos')
        if l[5] != cnt.get(i, 0):
            fail(f'{tid} lemma {l[0]}: count {l[5]} but {cnt.get(i, 0)} words')
        if cnt.get(i):
            used.add(N(l[0]))
            missing = [lang for lang, v in (('en', l[3]), ('ru', l[4]), ('ka', l[6])) if not str(v).strip()]
            if missing:
                (fail if cnt[i] >= 5 else warn)(f'{tid} lemma {l[0]} ({cnt[i]}×): no meaning in {",".join(missing)}')
    for i, p in enumerate(P):
        if len(p) < 3 or not all(str(x).strip() for x in p[:3]):
            fail(f'{tid} parse {i}: missing en/ru/ka {p!r}')
    # constructions
    for c in d.get('C', []):
        for x in [c[0]] + list(c[2]) + list(c[3] if len(c) > 3 else []):
            if not (0 <= x < len(W)):
                fail(f'{tid} construction {c[1]}: word {x} out of range'); break
    for key in ('S', 'Q'):   # provenance and review status (tools/provenance.py)
        if key in d and len(d[key]) != len(W):
            fail(f"{tid}: {key} has {len(d[key])} entries for {len(W)} words: rerun tools/provenance.py {tid}")
    if 'I' not in d: fail(f'{tid}: idiom marks missing: run tools/idioms.py')
    caps = [w[0] for w in W if any(c.isupper() and p.islower() for p, c in zip(w[0], w[0][1:]))]   # ζητουΜένων (GLAUx Meno)
    if caps: fail(f'{tid}: capital letter inside a word: {caps[:5]} (tools/text_corrections.tsv)')   # every text, new ones included
    if 'Q' in d and ('AF' not in d or len(d.get('PG', [])) != len(P)):   # other analyses (tools/alt_forms.py, after provenance.py)
        fail(f'{tid}: other analyses missing or stale: rerun tools/alt_forms.py')
    if 'Q' in d and set(d['Q']) - set('mihadr'): fail(f"{tid}: unknown review status {set(d['Q']) - set('mihadr')}")
    for k, rows in d.get('AF', {}).items():
        if any(not (0 <= r[3] < len(d['AP'])) for r in rows): fail(f'{tid}: AF {k}: bad AP index'); break
    if 'R' in d and len(d['R']) == len(W):       # a finite verb is a predicate, also ἔφη inside a speech; only the forms the text names as words (tools/stages/finite_verbs/named.tsv) take the member of a noun (EDITORIAL.md 15a)
        got = named_at(d); want = {((r[1], r[2]), r[3]) for r in NAMED if r[0] == tid}
        if got != want: fail(f"{tid}: finite verbs that are no predicate and not in named.tsv: {sorted(got - want)[:6]}; in named.tsv, but not so in the text: {sorted(want - got)[:6]}; read them, then tools/role_fixes.tsv")
    if 'R' in d and len(d['R']) != len(W):   # sentence members (tools/roles.py) must be rebuilt after any change of the token list
        fail(f"{tid}: sentence-member codes R has {len(d['R'])} entries for {len(W)} words: rerun tools/roles.py {tid}")
    for it in d.get('I', []):
        if not all(0 <= x < len(W) for x in it[0]):
            fail(f'{tid} idiom {it[1]}: word {it[0]} out of text')
        elif it[1] not in IDI:
            fail(f'{tid} idiom {it[1]}: not in data/idioms.json')

# lexicon
try:
    lex = json.load(open(os.path.join(ROOT, 'data/lexicon.json'), encoding='utf8'))
    heads = {N(h[0]) for h in lex['h']}
    miss = sorted(used - heads - {'G', 'Gv'})   # G = gap marker […], Gv = verse quotation breaking off (Burnet's gap in a quoted line); not words
    if miss:
        fail(f'lexicon.json lacks {len(miss)} lemmas used in texts (rerun tools/build_lexicon.py): {" ".join(miss[:10])}')
except Exception as e:
    fail(f'data/lexicon.json: {e}')

# declension tables: every noun / adjective used in a text should have one (data/nouns.json, data/adjs.json)
try:
    NO = json.load(open(os.path.join(ROOT, 'data/nouns.json'), encoding='utf8'))
    AD = json.load(open(os.path.join(ROOT, 'data/adjs.json'), encoding='utf8'))
    nn = sorted(h[0] for h in lex['h'] if h[2] == 'noun' and h[6] and h[0] not in NO)
    na = sorted(h[0] for h in lex['h'] if h[2] == 'adjective' and h[6] and h[0] not in AD)
    if nn or na:
        warn(f'no declension table: {len(nn)} nouns ({" ".join(nn[:8])}…), {len(na)} adjectives ({" ".join(na[:8])}…)')
except Exception as e:
    fail(f'declension tables: {e}')

# files referenced by the shell
sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf8').read()
shell = re.search(r'SHELL\s*=\s*\[([^\]]*)\]', sw)
for f in re.findall(r"'([^']+)'", shell.group(1) if shell else ''):
    if f != './' and not os.path.exists(os.path.join(ROOT, f)):
        fail(f'sw.js SHELL: {f} missing')
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
for f in re.findall(r'(?:src|href)="([^"?#:]+)(?:\?[^"]*)?"', idx):
    if not f.startswith(('http', '//', 'mailto')) and not os.path.exists(os.path.join(ROOT, f)):
        fail(f'index.html: {f} missing')

# mixed alphabets inside one word (Greek with Cyrillic / Latin look-alikes): tools/mixed_script.py
import glob as _g, mixed_script as _MS
for _f in sorted(_g.glob(os.path.join(ROOT, 'data', '*.json')) + _g.glob(os.path.join(ROOT, 'data', 'handouts', '*.json'))
                 + _g.glob(os.path.join(ROOT, 'tools', 'handouts_src', '*.json')) + _g.glob(os.path.join(ROOT, 'tools', 'gloss_*.json'))
                 + [os.path.join(ROOT, 'tools', n) for n in ('handouts_glosses.json', 'handouts_gloss_overrides.json', 'lemma_new.json', 'text_corrections.tsv', 'token_fixes.tsv', 'handouts_token_fixes.tsv', 'gov.tsv')]):
    _m = _MS.check_file(_f)
    if _m: fail(f'mixed alphabets in {os.path.relpath(_f, ROOT)}: {" ".join(_m[:8])} (fix: python3 tools/mixed_script.py fix FILE)')

# syntax marks of the study texts: every mark needs a hand-review line (tools/syntax_review.tsv)
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import constructions_rules as _CR
_un, _stale, _unp = _CR.audit()
if _un: warn(f'syntax: {len(_un)} marks not reviewed yet, e.g. {", ".join(_un[:3])} (list: python3 tools/constructions_rules.py --audit)')
if _stale: warn(f'syntax: {len(_stale)} review lines match no mark (text changed?), e.g. {", ".join(_stale[:3])}')
if _unp: warn(f'syntax: {len(_unp)} sections without a current parse (no aci / gen_abs there; run tools/parse_texts.py), e.g. {", ".join(_unp[:3])}')

# syntax marks left behind when words were inserted: on December 24, 2026 the marks of four dialogues stood 3, 6, 9 and 11 words too early
# (gaps filled before tools/insert_tokens.py moved them). A mark names the form it needs; ten in a row on other forms are a shift, not single errors
FORM_OF_MARK = {'gen_abs': 'participle', 'tygx': 'participle', 'art_inf': 'infinitive', 'aci': 'infinitive', 'nci': 'infinitive', 'hoste_inf': 'infinitive', 'an_inf': 'infinitive', 'pot_opt': 'optative', 'ei_opt': 'optative'}
def shifted(d, run=10):
    """first token of the first ten such marks of which seven or more do not stand on their form (nothing → None)"""
    m = [(c[0], FORM_OF_MARK[c[1]] in d['P'][d['W'][c[0]][2]][0]) for c in sorted(d.get('C') or [], key=lambda c: c[0]) if c[1] in FORM_OF_MARK and d['W'][c[0]][2] is not None]
    return next((m[i][0] for i in range(len(m) - run + 1) if sum(not ok for _, ok in m[i:i + run]) >= 7), None)
_t = {'P': [['verb: present active infinitive'], ['particle']], 'W': [['α', 0, i % 3 and 1] for i in range(90)], 'C': [[i, 'aci', [], []] for i in range(0, 60, 3)]}
if shifted(_t) is not None or shifted({**_t, 'C': [[c[0] + 1, *c[1:]] for c in _t['C']]}) is None: fail('self-test: shifted()')
for _f in sorted(_g.glob(os.path.join(ROOT, 'data', '*.json'))):
    _d = json.load(open(_f, encoding='utf8'))
    if isinstance(_d, dict) and 'W' in _d and 'C' in _d and (_i := shifted(_d)) is not None: fail(f'{os.path.basename(_f)[:-5]}: syntax marks shifted from word {_i} ({_d["W"][_i][0]}) on: constructions.py on the present text shows the right places')

for m in warns[:15]:
    print('WARN', m)
if len(warns) > 15:
    print(f'WARN … {len(warns) - 15} more')
for m in fails[:40]:
    print('FAIL', m)
print(f'{len(files)} texts, {nwords} words; FAIL: {len(fails)}   WARN: {len(warns)}')
sys.exit(1 if fails else 0)
