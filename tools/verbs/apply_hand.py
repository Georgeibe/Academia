"""Apply tools/verbs/hand_groups.tsv to data/verbs (run after build_all.py / merge.py; --check only verifies).
A hand form found in the site's texts is written without '*', any other with '*' (generated = not attested).
Then the by-forms (byforms.tsv): a table of their own under the name of the by-form ("#" = heading), named by the verb under "+"."""
import gzip, os, sys, json, glob, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def h(s):
    x = 5381
    for c in s: x = (x * 33 + ord(c)) & 0xffffffff
    return x % 64
nfc = lambda s: U.normalize('NFC', s)
ATT = set()
for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
    try: d = json.load(open(f, encoding='utf8'))
    except Exception: continue
    if isinstance(d, dict) and 'W' in d: ATT.update(nfc(U.normalize('NFD', w[0]).replace('̀', '́')) for w in d['W'])
def star(cells, more=None):
    """more: the forms the corpus has in this very tense and mood (by-forms); else any word of the site's texts"""
    def one(v): return v if not v or (v in ATT if more is None else v in more or v + 'ν' in more) else '*' + v
    return '|'.join(','.join('/'.join(one(v) for v in c.split('/')) for c in cell.split(',')) for cell in cells.split('|'))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'tools/verbs/hand_groups.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')]
files = {}; bad = 0
for lem, g, cells, *_ in rows:
    lem = nfc(lem); p = os.path.join(ROOT, 'data/verbs/%d.json' % h(lem))
    if p not in files: files[p] = json.load(open(p, encoding='utf8'))
    V = files[p].get(lem)
    if V is None: print('no table for', lem); bad += 1; continue
    want = None if cells == '-' else star(nfc(cells))
    if V.get(g) != want:
        if '--check' in sys.argv: print('hand group not applied:', lem, g); bad += 1
        elif want is None: V.pop(g, None)
        else: V[g] = want
BY = {}      # verb → by-form → {"#": heading, group: cells}
for l in open(os.path.join(ROOT, 'tools/verbs/byforms.tsv'), encoding='utf8'):
    if not l.strip() or l.startswith('#'): continue
    lem, by, head, g, cells, ref = map(nfc, l.rstrip('\n').split('\t'))
    if g in ('+', '#') or len(g) != 3 or g[1] == 'p' or not ref: print('by-form line not valid:', lem, by, g); bad += 1; continue
    BY.setdefault(lem, {}).setdefault(by, {'#': head})[g] = cells
corpus = json.load(gzip.open(os.path.join(ROOT, 'tools/verbs/att.json.gz'), 'rt', encoding='utf8')) if BY else {}
def table(l):
    p = os.path.join(ROOT, 'data/verbs/%d.json' % h(l))
    if p not in files: files[p] = json.load(open(p, encoding='utf8'))
    return files[p]
for lem, forms in BY.items():
    V = table(lem).get(lem); more = lambda g: {nfc(f) for tag, f in (x.split('|') for x in corpus.get(lem, {})) if tag[3:5] == g[:2]}
    if V is None: print('no table for', lem); bad += 1; continue
    want = {by: {k: v if k == '#' else star(v, more(k)) for k, v in t.items()} for by, t in forms.items()}
    for by, t in [*want.items(), (None, '|'.join(want))]:
        now = table(by).get(by) if by else V.get('+')
        if now == t: continue
        if '--check' in sys.argv: print('by-form not applied:', lem, by or '+'); bad += 1
        elif by: table(by)[by] = t
        else: V['+'] = t
rows += [(l, b) for l, f in BY.items() for b in f]
if '--check' not in sys.argv:
    for p, d in files.items(): json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'hand groups', 'checked' if '--check' in sys.argv else 'applied', '; problems:', bad)
sys.exit(1 if bad else 0)
