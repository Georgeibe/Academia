"""Mark hortative τί οὐ questions (code hort_q) in the reader's Syntax mode from the hand-checked list tools/hortative.tsv.
Run after constructions.py (which rewrites C). Idempotent. A form the section has more than once needs #n; one wrong line and nothing is written. Members: τί and the negation (and οὖν/δή/δέ between them are not marked)."""
import json, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from token_select import one_in, write_all
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = lambda s: unicodedata.normalize('NFC', s)
rows = [l.rstrip('\n').split('|') for l in open(os.path.join(ROOT, 'tools/hortative.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')]
bad = []; done = {}
for t, sec, form in rows:
    p = os.path.join(ROOT, 'data', t + '.json')
    if t not in done:
        if not os.path.exists(p): bad.append((t, sec, form, 'no such text')); continue
        done[t] = json.load(open(p, encoding='utf8'))
    d = done[t]; W = d['W']
    try: h = one_in(d, sec, form)
    except ValueError as e: bad.append((t, sec, form, str(e))); continue
    tis = [i for i in range(max(0, h - 40), h) if N(W[i][0]) in ('τί', 'τὶ')]   # τί may stand in the previous section (Plt. 279b–c)
    if not tis: bad.append((t, sec, form, 'no τί before the verb')); continue
    ti = tis[-1]; neg = [i for i in range(ti + 1, h) if N(W[i][0]) in ('οὐ', 'οὐκ', 'οὐχ', 'οὐχί', 'οὐχὶ')]
    if not neg: bad.append((t, sec, form, 'no negation')); continue
    d['C'] = [c for c in d.get('C', []) if not (c[0] == h and c[1] == 'hort_q')] + [[h, 'hort_q', [ti, neg[0]], []]]
for t, d in done.items():
    d.setdefault('C', []).sort(key=lambda c: c[0])
if not bad: write_all({os.path.join(ROOT, 'data', t + '.json'): d for t, d in done.items()})
print(f'hortative: {len(rows) - len(bad)} {'right, nothing written' if bad else 'marked'}; problems: {bad}')
sys.exit(1 if bad else 0)
