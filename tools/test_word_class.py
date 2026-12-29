#!/usr/bin/env python3
"""Words whose class the sentence decides (EDITORIAL.md 15a, "Words of two classes"; 29 December 2026). Usage: test_word_class.py [DIR with data/]
1. every place in tools/stages/word_class_places_2026-12-29.tsv has on its card the class decided there; 2. every ἅμα, ἐγγύς, ξένος, νεκρός, στρεπτός, οὐδέ, μηδέ, and every ὡς, ὅτι straight before
a superlative stands in that register: a new place is read before it gets a class; 3. every form of ὅς with -περ has the headword ὅσπερ; 4. the dictionary finds καθάπερ, ἐπείπερ, ὅπερ and their like by the full spelling."""
import glob, json, os, sys, unicodedata as ud
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1] if len(sys.argv) > 1 else R; nf = lambda s: ud.normalize('NFC', s); bad = 0; n = [0] * 5
plain = lambda s: ''.join(c for c in ud.normalize('NFD', s) if not ud.combining(c)).lower().replace('ς', 'σ')
REG = {}
for l in open(os.path.join(R, 'tools/stages/word_class_places_2026-12-29.tsv'), encoding='utf8'):
    if l[0] != '#': r = l.rstrip('\n').split('\t'); REG[r[1], r[2], r[3]] = r[4]
def fail(*a):
    global bad
    bad += 1
    if bad < 40: print('FAIL', *a)
seen = set()
for f in sorted(glob.glob(os.path.join(A, 'data', '*.json'))):
    d = json.load(open(f, encoding='utf8')); t = os.path.basename(f)[:-5]
    if not isinstance(d, dict) or not {'W', 'P', 'L', 'pages'} <= d.keys(): continue
    W, P, L = d['W'], d['P'], d['L']
    for p in d['pages']:
        for s in p[1]:
            a, b = s[2][0] - 1, s[2][1]; forms = [nf(W[i][0]) for i in range(a, b)]; tot = {x: forms.count(x) for x in forms}; at = {}
            for i in range(a, b):
                if L[W[i][1]][0] in ('οὐδέ', 'μηδέ') and plain(nf(W[i][0])) in ('δε', 'δ’') and (i == a or P[W[i][2]][0] != P[W[i - 1][2]][0]): fail('the two halves of οὐδέ, μηδέ differ in class:', t, f'{p[0]}.{s[0]}', i - a)
                x = nf(W[i][0]); at[x] = at.get(x, 0) + 1; w = x if tot[x] == 1 else f'{x}#{at[x]}'; k = (t, f'{p[0]}.{s[0]}', w); lem = L[W[i][1]][0]; par = P[W[i][2]][0]; q = par.split(':')[0]
                if k in REG:
                    seen.add(k); n[1] += 1
                    if q != REG[k]: fail('class of the card is not the one decided:', *k, q, '|', REG[k])
                else:
                    nxt = P[W[i + 1][2]][0] if i + 1 < b else ''
                    if lem in ('ἅμα', 'ἐγγύς') and '(' not in par or lem in ('ξένος', 'νεκρός', 'στρεπτός') or lem in ('οὐδέ', 'μηδέ') and plain(x) not in ('δε', 'δ’') or x.lower() in ('ὡς', 'ὅτι') and 'superlative' in nxt and lem in ('ὡς', 'ὅτι'):
                        fail('a place nobody has read for its class:', *k, q)
                if lem == 'ὅς' and plain(x).endswith('περ'): fail('form in -περ under ὅς:', *k)
                n[3] += lem == 'ὅσπερ'
for k in sorted(set(REG) - seen): fail('a place of the register that is not in the texts:', *k)
X = json.load(open(os.path.join(A, 'data/lexicon.json'), encoding='utf8')); H = [h[0] for h in X['h']]
for form, lem in (('καθάπερ', 'καθά'), ('ἐπείπερ', 'ἐπεί'), ('ὅπερ', 'ὅσπερ'), ('ἅπερ', 'ὅσπερ'), ('ὧνπερ', 'ὅσπερ'), ('οὕσπερ', 'ὅσπερ'), ('ὅσπερ', 'ὅσπερ')):
    n[4] += 1; got = [H[i] for i in X['f'].get(plain(form), [])] or [h for h in H if plain(h) == plain(form)]
    if lem not in got or 'ὅς' in got: fail('search of the dictionary:', form, got)
print(f'words of two classes: {n[1]} places as decided, {n[3]} forms of ὅσπερ, {n[4]} searches; FAIL: {bad}'); sys.exit(bad > 0)
