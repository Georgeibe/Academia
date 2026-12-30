"""Apply tools/verbs/hand_groups.tsv to data/verbs (run after build_all.py / merge.py; --check only verifies).
A hand form is written without '*' only if it is found in its own cell: a card of the site, or the corpus (att.json.gz) under this verb, with this tense, mood, voice, person and number (participle: nominative
singular of this gender). Any other has '*' (made by the model): the same spelling in another cell or of another verb is no proof (κατακρύψαι: infinitive, optative).
After them the single cells of cell_fixes.tsv, and the second endings of the optative (variants.py) where the verb has them.
Then the by-forms (byforms.tsv; εἶμι and its compounds: eimi.py): a table of their own under the name of the by-form ("#" = heading), named by the verb under "+".
Verbs without a paradigm (attested_tables.tsv): a table with "=", only of the cells whose forms stand in the site's texts. No other form is ever made for them, no second ending, no model."""
import gzip, os, re, sys, json, glob, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def h(s):
    x = 5381
    for c in s: x = (x * 33 + ord(c)) & 0xffffffff
    return x % 64
nfc = lambda s: U.normalize('NFC', s)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import PAIRS, alternatives
from eimi import rows as eimi_rows
import mi
def star(cells, more=None, at=None):
    """more: the forms the corpus has in this very tense and mood (by-forms); at = (verb, group[, person]): the forms found in this very cell (found_in), be it with ν, elided, or with a second accent before an enclitic"""
    ok = (lambda v, i, j: v in more or v + 'ν' in more) if more is not None else (lambda v, i, j: found_in(v, at[0], at[1], at[2] if len(at) > 2 else i, j))
    return '|'.join(','.join('/'.join(v if not v or ok(v, i, j) else '*' + v for v in c.split('/')) for j, c in enumerate(cell.split(','))) for i, cell in enumerate(cells.split('|')))
lines = lambda f: [l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'tools/verbs', f), encoding='utf8') if l.strip() and not l.startswith('#')]
CHECK = '--check' in sys.argv; files = {}; bad = 0
def table(l):
    p = os.path.join(ROOT, 'data/verbs/%d.json' % h(l))
    if p not in files: files[p] = json.load(open(p, encoding='utf8'))
    return files[p]
corpus = json.load(gzip.open(os.path.join(ROOT, 'tools/verbs/att.json.gz'), 'rt', encoding='utf8'))
plain = lambda s: ''.join(c for c in U.normalize('NFD', s) if not U.combining(c)).lower()
for lem, rx, *_ in lines('att_exclude.tsv'):      # forms the corpus gives to the wrong verb, or with a wrong accent: no proof here either (gen.py leaves them out too)
    if lem in corpus: corpus[lem] = {k: n for k, n in corpus[lem].items() if not re.search(rx, plain(k.split('|')[1]))}
NOW = {}     # (verb, group) → its cells as decided here
def cells(lem, g): return NOW[lem, g] if (lem, g) in NOW else table(lem).get(lem, {}).get(g)
CUT = {}     # the same for elided forms, without their last vowel
def seen(v, lem, g, i):
    k = (lem, g if g[1] == 'n' else f'{g}{i}'); v = v.lower(); return bool({v, v + 'ν'} & cards.get(k, set()) or {v[:-1], v[:-2] if v.endswith('αι') else v} & CUT.get(k, set()))
def SITE():
    """the finite forms of the site's cards: (lemma, cell) → forms, by the card's own lemma and parse"""
    M = {'indicative': 'i', 'subjunctive': 's', 'optative': 'o', 'imperative': 'm', 'infinitive': 'n'}; T = {'present': 'p', 'imperfect': 'i', 'future': 'f', 'aorist': 'a', 'perfect': 'r', 'pluperfect': 'l', 'future perfect': 't'}
    O = {}
    for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
        d = json.load(open(f, encoding='utf8'))
        if not (isinstance(d, dict) and 'W' in d and 'P' in d): continue
        K = {}
        for i, p in enumerate(d['P']):
            q = re.match(r'verb: (future perfect|\w+) (active|middle|passive|middle/passive) (indicative|subjunctive|optative|imperative|infinitive)(?:, (\d)\w\w person (singular|plural|dual)(?: \(dualis\))?)?$', p[0])
            if q and q[1] in T: K[i] = [T[q[1]] + M[q[3]] + v + (('d' + str(int(q[4]) - 1)) if q[5] == 'dual' else str(int(q[4]) - 1 + 3 * (q[5] == 'plural')) if q[4] else '') for v in {'active': 'a', 'middle': 'm', 'passive': 'p' if q[1] in ('future', 'aorist') else 'm', 'middle/passive': 'm'}[q[2]]]
            q = re.match(r'verb: (future perfect|\w+) (active|middle|passive|middle/passive) participle, (nominative|accusative) singular (.+)$', p[0])
            if q and q[1] in T: K[i] = [T[q[1]] + 'p' + v + str(j) for j, x in ((0, 'masculine'), (1, 'feminine'), (2, 'neuter')) if x in q[4] and (q[3] == 'nominative' or j == 2) for v in {'active': 'a', 'middle': 'm', 'passive': 'p' if q[1] in ('future', 'aorist') else 'm', 'middle/passive': 'm'}[q[2]]]
        for w in d['W']:
            if w[1] is not None and w[2] in K:
                x = re.sub("^[’ʼ'](?=.)", 'ἐ', w[0])      # ’πεπόνθεμεν: the lost ε (Smyth 76)
                for k in K[w[2]]: (CUT if x[-1] in '’ʼ' else O).setdefault((d['L'][w[1]][0], k), set()).add(form(x.rstrip('’ʼ')))
    return O
def form(x):
    x = U.normalize('NFD', x.replace('(ν)', '')).replace('\u0300', '\u0301'); p = [i for i, c in enumerate(x) if c in '\u0301\u0342']
    return nfc(x[:p[1]] + x[p[1] + 1:] if len(p) > 1 else x).lower()
cards = SITE()
def found_in(v, lem, g, i, j):
    """does the form stand in this very cell, on a card of the site or in the corpus? i = person (in a dual group 0-2), j = gender of a participle"""
    b = lem.rstrip('¹²³⁴')
    if b != lem and b in corpus:      # the corpus does not number homonyms (δέω² "bind" stands under δέω): its form counts if no other homonym has it in this group
        if not any(v in re.split(r'[|,/]', (table(o).get(o, {}).get(g[:3]) or '').replace('*', '')) for o in {b, *(b + n for n in '¹²³⁴')} - {lem}) and _in(v.lower(), corpus[b], g, i, j): return True
    v = v.lower()
    return _in(v, corpus.get(lem, {}), g, i, j) or (v in cards.get((lem, f'{g[:3]}{j}'), ()) if g[1] == 'p' else seen(v, lem, g, i))
def _in(v, C, g, i, j):
    p = g[1] == 'p'; C = {nfc(f).lower() for tag, f in (x.split('|') for x in C) if tag[3:5] == g[:2] and tag[5] in {'a': 'a', 'p': 'p', 'm': 'mp'}[g[2]] and (g[1] == 'n' or (tag[2] == 's' and tag[6] == 'mfn'[j] and (tag[7] == 'n' or j == 2 and tag[7] == 'a')) if p or g[1] == 'n' else tag[1:3] == ('123'[i] + 'd' if len(g) == 4 else '123123'[i] + 'sssppp'[i]))}
    return v in C or not p and v + 'ν' in C
def shown(lem, g, i):   # the forms this very cell has in the site's cards or in the corpus
    return cards.get((lem, g if g[1] == 'n' else f'{g}{i}'), set()) | {nfc(f) for tag, f in (x.split('|') for x in corpus.get(lem, {})) if tag[3:5] == g[:2] and (g[1] == 'n' or tag[1] + tag[2] == '123123'[i] + 'sssppp'[i]) and tag[5] in {'a': 'a', 'p': 'p', 'm': 'mp'}[g[2]]}
# verbs without a paradigm: only their attested cells ("="); built anew each time, left alone by everything below
ONLY = {}; ORDER = {'1s': 0, '2s': 1, '3s': 2, '1p': 3, '2p': 4, '3p': 5}
for lem, cell, c, ref in lines('attested_tables.tsv'):
    lem, c, g, pn = nfc(lem), nfc(c), cell[:3], cell[3:]; T = ONLY.setdefault(lem, {'=': '1'})
    k = (lem, g if g[1] == 'n' else f'{g}{ORDER.get(pn, "?")}')
    if not ref or g[1] == 'p' or (g[1] == 'n') != (not pn) or pn and pn not in ORDER: print('attested cell not valid:', lem, cell); bad += 1; continue
    if '=' not in table(lem).get(lem, {'=': 1}): print('this verb has a paradigm (cell_fixes.tsv is the place):', lem); bad += 1; continue
    here = cards.get(k, set())
    for f in c.split('/'):
        if f not in here and f + 'ν' not in here: print('not a form of the texts in this cell:', lem, cell, f); bad += 1
    if pn: x = T.get(g, '|||||').split('|'); x[ORDER[pn]] = c; T[g] = '|'.join(x)
    else: T[g] = c
for p in glob.glob(os.path.join(ROOT, 'data/verbs/*.json')):      # one that is no longer on the list goes
    for lem in [l for l, v in json.load(open(p, encoding='utf8')).items() if '=' in v and l not in ONLY]:
        if CHECK: print('table no longer on the list:', lem); bad += 1
        else: table(lem).pop(lem)
for lem, T in ONLY.items():
    now = table(lem).get(lem) or {}; plus = {k: v for k, v in now.items() if k == '+'}      # the name of a by-form is written and checked below
    if now == {**T, **plus}: continue
    if CHECK: print('attested table not applied:', lem); bad += 1
    else: table(lem)[lem] = {**T, **plus}
# verbs in -μι (mi.py): the paradigm of the model, a second form ("?") only where the verb has it; hand_groups.tsv after it
models = 0
for lem in sorted({l for p in glob.glob(os.path.join(ROOT, 'data/verbs/*.json')) for l in json.load(open(p, encoding='utf8'))} - set(ONLY)):
    m = mi.table(lem, table(lem)[lem]) if not lem.endswith('(εἶμι)') and lem not in ('εἰμί', 'εἶμι', 'ἔξεστι') and '#' not in table(lem)[lem] else None
    if not m: continue
    models += 1
    for g, x in m[0].items():
        y = []
        for i, c in enumerate(x.split('|')):
            have = shown(lem, g, i) if c else (); in_ = lambda f: f in have or mi.nfc(f + 'ν') in have
            y.append('/'.join(f if in_(f) else '*' + f for f in c.split('/') if f and (f[0] != '?' or in_(f[1:])) for f in [f.lstrip('?')]))
        NOW[lem, g] = '|'.join(y)
rows = lines('hand_groups.tsv')
for lem, g, c, *_ in rows:
    lem = nfc(lem)
    if lem not in table(lem) or lem in ONLY: print('no table for', lem); bad += 1; continue
    NOW[lem, g] = None if c == '-' else star(nfc(c), at=(lem, g))
# single cells (cell_fixes.tsv)
PN = {'1s': 0, '2s': 1, '3s': 2, '1p': 3, '2p': 4, '3p': 5}; fixes = lines('cell_fixes.tsv')
for lem, cell, c, _, ref in fixes:
    lem, g, pn = nfc(lem), cell[:3], cell[3:]; x = cells(lem, g) if lem not in ONLY else None
    if lem in ONLY: ref = ''
    if x is None and lem in table(lem) and ref: x = '' if g[1] == 'n' else '|||||'      # a tense or mood the table did not have: only the cells decided here, nothing made beside them
    if x is None or not ref or pn and pn not in PN or g[1] == 'p': print('cell fix not valid:', lem, cell); bad += 1; continue
    if pn: x = x.split('|'); x[PN[pn]] = star(nfc(c), at=(lem, g, PN[pn])); x = '|'.join(x)
    else: x = star(nfc(c), at=(lem, g))
    NOW[lem, g] = x
for k, x in NOW.items():
    if x is not None and not x.strip('|'): NOW[k] = None      # nothing left in the group
# the second endings of the optative (variants.py), where the verb has them in this very cell
second = 0
for V in [table_ for p in sorted(glob.glob(os.path.join(ROOT, 'data/verbs/*.json'))) for table_ in [json.load(open(p, encoding='utf8'))]]:
    for lem in V:
        if lem in ONLY: continue
        for g in PAIRS:
            x = cells(lem, g) if g in V[lem] or (lem, g) in NOW else None
            if not x: continue
            y = x.split('|')
            for i, c in enumerate(y):
                have = [f.lstrip('*') for f in c.split('/')]; seen = None
                for f in list(have):
                    for o in alternatives(f, g, lem) if f else ():
                        if o in have: continue
                        seen = shown(lem, g, i) if seen is None else seen
                        if o in seen or o + 'ν' in seen: have.append(o); y[i] += '/' + o; second += 1
            y = '|'.join(y)
            if y != x: NOW[lem, g] = y
for (lem, g), want in NOW.items():
    V = table(lem)[lem]
    if V.get(g) == want: continue
    if CHECK: print('decided cells not applied:', lem, g); bad += 1
    elif want is None: V.pop(g, None)
    else: V[g] = want
BY = {}      # verb → by-form → {"#": heading, group: cells}
ALONE = {}   # a table of its own, no verb of the lexicon leads to it
for l in lines('byforms.tsv') + list(eimi_rows()):
    lem, by, head, g, c, ref = map(nfc, l)
    if g in ('+', '#') or len(g) != 3 or g[1] == 'p' or not ref: print('by-form line not valid:', lem, by, g); bad += 1; continue
    if lem == '-': ALONE.setdefault(by, {})[g] = c
    else: BY.setdefault(lem, {}).setdefault(by, {'#': head})[g] = c
def found(lem, by, g):
    """the forms of a by-form the corpus has under the verb (or the by-form's own name, never a homonym's: ἄπειμι is also "be away"), or a card of the site under it"""
    return {nfc(f) for l in (lem, by) for tag, f in (x.split('|') for x in corpus.get(l, {})) if tag[3:5] == g[:2]} | {f for (l, k), F in cards.items() if l in (lem, by) and k[:3] == g for f in F}
for lem, forms in BY.items():
    V = table(lem).get(lem)
    if V is None: print('no table for', lem); bad += 1; continue
    want = {by: {k: v if k == '#' else star(v, found(lem, by, k)) for k, v in t.items()} for by, t in forms.items()}
    for by, t in [*want.items(), (None, '|'.join(want))]:
        now = table(by).get(by) if by else V.get('+')
        if now == t: continue
        if CHECK: print('by-form not applied:', lem, by or '+'); bad += 1
        elif by: table(by)[by] = t
        else: V['+'] = t
for by, t in ALONE.items():
    want = {g: star(c, found(by, by, g)) for g, c in t.items()}
    if table(by).get(by) == want: continue
    if CHECK: print('table not applied:', by); bad += 1
    else: table(by)[by] = want
n = len(rows), len(fixes), second, sum(map(len, BY.values())) + len(ALONE), len(ONLY)
if not CHECK:
    for p, d in files.items(): json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('%d verbs in -μι by their model,' % models, '%d hand groups, %d single cells, %d second optative endings, %d by-forms, %d tables of attested cells only' % n, 'checked' if CHECK else 'applied', '; problems:', bad)
sys.exit(1 if bad else 0)
