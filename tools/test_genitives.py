#!/usr/bin/env python3
"""Genitives that depend on ἄξιος, αἴτιος or a comparative (EDITORIAL.md 15a, 30 December 2026). Usage: test_genitives.py [DIR with data/]
1. every line of tools/gen_comp.tsv means a genitive and a comparative, never a superlative; the genitive is an adverbial (d; an article standing alone keeps t, a participle in the genitive absolute P);
2. the page has exactly these pairs (data GC), so the card can name the comparative; 3. every genitive decided for ἄξιος, αἴτιος in tools/stages/genitives_2026-12-30.tsv is i, with the noun τὸ αἴτιον a, and every word of …_2026-12-31.tsv has the member decided there;
4. every note of tools/text_notes.tsv stands on its card, in a study text too (30 December 2026: they had none)."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); A = sys.argv[1] if len(sys.argv) > 1 else R
from token_select import one_in
import provenance_tables as PT
D = {}; bad = 0; n = [0, 0]; GC = {}
def data(t):
    if t not in D: D[t] = json.load(open(os.path.join(A, 'data', t + '.json'), encoding='utf8'))
    return D[t]
def fail(*a):
    global bad
    bad += 1
    if bad < 40: print('FAIL', *a)
def at(d, sec, w): w, _, s = w.partition('@'); return one_in(d, s or sec, w)
par = lambda d, i: d['P'][d['W'][i][2]][0]
rows = lambda f: [l.rstrip('\n').split('|') for l in open(os.path.join(R, 'tools', f), encoding='utf8') if l.strip() and l[0] != '#']
for t, sec, g, c in rows('gen_comp.tsv'):
    d = data(t); n[0] += 1
    try: i, j = one_in(d, sec, g), at(d, sec, c)
    except ValueError as e: fail(t, sec, g, c, e); continue
    GC.setdefault(t, {}).setdefault(str(i + 1), []).append(j + 1); m = d['R'][i]
    if 'genitive' not in par(d, i) and 'numeral' not in par(d, i): fail('no genitive:', t, sec, g, par(d, i))
    if 'comparative' not in par(d, j) and not re.search('πλάσιος$|πλασίων$', d['L'][d['W'][j][1]][0]): fail('no comparative:', t, sec, c, par(d, j))
    if not (m == 'd' or m == 't' and 'article' in par(d, i) or m == 'P' and 'participle' in par(d, i)): fail('a genitive of comparison is d:', t, sec, g, m)
for f in glob.glob(os.path.join(A, 'data', '*.json')):
    t = os.path.basename(f)[:-5]; d = data(t)
    if isinstance(d, dict) and 'W' in d and (d.get('GC') or {}) != PT.comparison(t, d): fail('the page has other pairs than the register:', t)
    if isinstance(d, dict) and 'W' in d and {k: sorted(v) for k, v in (d.get('GC') or {}).items()} != {k: sorted(v) for k, v in GC.get(t, {}).items()}: fail('GC and the lines read here differ:', t)
for r in rows('stages/genitives_2026-12-31.tsv'):      # the second group and -πλάσιος: each word has the member decided for it
    if 'school book' in r[7]: continue
    for w in re.split('; ', r[7]):
        m = re.fullmatch(r'(\S+) (?:. ?→ ?|)([ida])', w)
        if not m: continue
        i = at(data(r[1]), r[2], m[1]); n[1] += 1
        if data(r[1])['R'][i] != m[2]: fail(f'{m[2]} is decided:', r[1], r[2], m[1], data(r[1])['R'][i])
for r in rows('text_notes.tsv'):
    d = data(r[0]); i = one_in(d, r[1], r[2])
    if (d.get('TN') or {}).get(str(i + 1)) != r[3:6]: fail('a note of text_notes.tsv is not on the card:', *r[:3])
for r in rows('stages/genitives_2026-12-30.tsv'):
    if r[0][0] != 'A' or r[6][-1] not in 'GN': continue
    d = data(r[1]); j = one_in(d, r[2], r[3]); noun = r[6][-1] == 'N' and any(d['W'][k][0].lower() in ('τὸ', 'τό', 'τὰ', 'τά') for k in range(max(0, j - 2), j))
    for w in r[6].rsplit(' ', 1)[0].split(','):
        if w == 'inf': continue
        i = at(d, r[2], w); n[1] += 1; want = 'a' if noun else 'i'
        if d['R'][i] != want and not (d['R'][i] == 't' and 'article' in par(d, i)): fail(f'{want} is decided:', *r[1:4], w, d['R'][i])
for r in [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'stages', 'genitives_diaphoros_2027-01-01.tsv'), encoding='utf8') if l[0] != '#']:
    d = data(r[0]); a_, b_ = (dict(x.rsplit('=', 1) for x in y.replace('?', '').split()) if y != '-' else {} for y in r[5:7])
    for w in a_:
        i = at(d, r[1], w); m = d['R'][i]; n[1] += 1; both = a_[w] == b_[w] == 'D'      # 5. the genitive of difference with διάφορος is i; its article t, its attribute a; a genitive that both readers kept apart from it is never i for that reason
        if both and m not in ('t' if 'article' in par(d, i) else 'ia'): fail('genitive of difference with διάφορος:', *r[:3], w, m)
    if 'D' in a_.values() and not any(d['R'][at(d, r[1], w)] == 'i' for w in a_ if a_[w] == b_[w] == 'D'): fail('no i among the genitives of difference:', *r[:3])
print(f'{n[0]} genitives of comparison, {n[1]} genitives with ἄξιος, αἴτιος; {bad} faults'); sys.exit(1 if bad or min(n) < 200 else 0)
