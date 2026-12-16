"""Mark hortative τί οὐ questions (code hort_q) in the reader's Syntax mode from the hand-checked list tools/hortative.tsv.
Run after constructions.py (which rewrites C). Idempotent. Members: τί and the negation (and οὖν/δή/δέ between them are not marked)."""
import json, os, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = lambda s: unicodedata.normalize('NFC', s)
rows = [l.rstrip('\n').split('|') for l in open(os.path.join(ROOT, 'tools/hortative.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')]
bad = []; done = {}
for t, sec, form in rows:
    p = os.path.join(ROOT, 'data', t + '.json')
    d = done.get(t) or json.load(open(p, encoding='utf8')); done[t] = d
    W = d['W']; f, n = (form.split('#') + ['1'])[:2]; n = int(n)
    rng = [ab for pg, vs in d['pages'] for v, g, ab in vs if f'{pg}.{v}' == sec]
    if not rng: bad.append((t, sec, form, 'no section')); continue
    a, b = rng[0]; hits = [i for i in range(a - 1, b) if N(W[i][0]) == N(f)]
    if len(hits) < n: bad.append((t, sec, form, 'form not found')); continue
    h = hits[n - 1]
    tis = [i for i in range(max(0, h - 40), h) if N(W[i][0]) in ('τί', 'τὶ')]   # τί may stand in the previous section (Plt. 279b–c)
    if not tis: bad.append((t, sec, form, 'no τί before the verb')); continue
    ti = tis[-1]; neg = [i for i in range(ti + 1, h) if N(W[i][0]) in ('οὐ', 'οὐκ', 'οὐχ', 'οὐχί', 'οὐχὶ')]
    if not neg: bad.append((t, sec, form, 'no negation')); continue
    d['C'] = [c for c in d.get('C', []) if not (c[0] == h and c[1] == 'hort_q')] + [[h, 'hort_q', [ti, neg[0]], []]]
for t, d in done.items():
    d.setdefault('C', []).sort(key=lambda c: c[0])
    json.dump(d, open(os.path.join(ROOT, 'data', t + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(f'hortative: {len(rows) - len(bad)} marked; problems: {bad}')
sys.exit(1 if bad else 0)
