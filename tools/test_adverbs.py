#!/usr/bin/env python3
"""Adverbs in the lexicon: an adverb whose word card belongs to an adjective (La. 194a ἀνδρείως, card ἀνδρεῖος) has a headword of its own with meanings in three languages (tools/adverbs.tsv), is tied to its adjective both ways,
and nothing of the adjective is lost; the cards of the texts keep their lemma and parse. The search itself: ONLY_LEX=1 python3 tools/test_browser.py. exit 1 on a failure"""
import collections, glob, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda f: json.load(open(os.path.join(R, 'data', f), encoding='utf8')); n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
def plain(s): return ''.join(c for c in U.normalize('NFD', s) if not U.combining(c)).lower().replace('ς', 'σ').replace('ϲ', 'σ')
X = J('lexicon.json'); H = X['h']; I = {h[0]: h for h in H}; F, A = X['f'], X['a']; T = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools/adverbs.tsv'), encoding='utf8') if l.strip() and l[0] != '#']; EX = J('lexex.json')
ok('five fields, none empty', all(len(r) == 5 and all(r) for r in T)); ok('no adverb twice', len({r[1] for r in T}) == len(T) == len({(r[0], plain(r[1])) for r in T}))
ok('each language in its own letters', all(not re.search('[а-яёა-ჰ]', r[2].lower()) and re.search('[а-яё]', r[3].lower()) and not re.search('[a-zა-ჰ]', r[3].lower()) and re.search('[ა-ჰ]', r[4]) and not re.search('[a-zа-яё]', r[4].lower()) for r in T))
key = lambda r: r[1] if I.get(r[1], ['', '', ''])[2] == 'adverb' else r[1] + ' (adv.)'
ok('every one is a headword, an adverb, in use', all(key(r) in I and I[key(r)][2] == 'adverb' and I[key(r)][6] > 0 for r in T)); ok('tied to its adjective', all(A.get(key(r)) == r[0] and r[0] in I for r in T if key(r) != r[0])); ok('examples from the texts', all(EX.get(key(r)) for r in T))
lost, cards = collections.Counter(), collections.Counter()
for f in sorted(glob.glob(os.path.join(R, 'data/*.json'))):
    d = json.load(open(f, encoding='utf8'))
    if not (isinstance(d, dict) and 'W' in d and 'pages' in d): continue
    for w in d['W']:
        if w[1] is None or w[2] is None: continue
        P, L = d['P'][w[2]][0], d['L'][w[1]]
        if not P.startswith('adverb') or L[2] != 'adjective': continue
        p = plain(w[0]); cards[P] += 1; hit = [H[i] for i in F.get(p, [])] + [h for h in (I.get(L[0]),) if h and plain(h[0]) == p]
        if not any(h[0] == L[0] for h in hit): lost['adjective not found by the form', w[0], L[0]] += 1
        if P == 'adverb' and p.endswith('ωσ') and not any(h[2] == 'adverb' and h[4] and h[5] for h in hit): lost['no adverb', w[0], L[0]] += 1
ok(f'every adverb in -ως finds its own entry and its adjective {list(lost)[:5]}', not lost)
h = I['ἀνδρείως']; ok('ἀνδρείως', h[2] == 'adverb' and 'храбро' in h[4] and 'bravely' in h[3] and 'მამაცურად' in h[5] and A['ἀνδρείως'] == 'ἀνδρεῖος' and I['ἀνδρεῖος'][2:6] == ['adjective', 'brave', 'храбрый', 'მამაცი'])
ok('an adverb that was a headword before keeps its meanings', I['ὁμοίως'][3:6] == ['in like manner, likewise', 'подобным образом, так же', 'მსგავსად, ასევე'] and A['ὁμοίως'] == 'ὅμοιος'); ok('εὐθύς: the adjective and the adverb', I['εὐθύς'][2] == 'adjective' and I['εὐθύς (adv.)'][1:3] == ['εὐθύς', 'adverb'])
ok('a comparative leads to adverb and adjective', {'ταχέως', 'ταχύς'} <= {H[i][0] for i in F['θαττον']})
for f, w in (('μειζον', 'μέγας'), ('πλειστα', 'πολύς'), ('θαττον', 'ταχέως')): ok(f'{f}: the entry most of its places belong to comes first: {w}', H[F[f][0]][0] == w)
# one part of speech for a headword: the entry of an adjective is never called an adverb because its first word in a text is one (χαρίεις, ἀνδρικός)
POS = collections.defaultdict(set); ADJ = re.compile(r', (α|η|ά|ή|εσσα|εῖα|εια|υῖα|ᾶ|ῆ), \S+$|, (ον|όν|ές|ες|ουν)$')
for f in sorted(glob.glob(os.path.join(R, 'data/*.json'))):
    d = json.load(open(f, encoding='utf8'))
    if isinstance(d, dict) and 'W' in d and 'pages' in d:
        for k in {w[1] for w in d['W'] if w[1] is not None}: POS[d['L'][k][0], d['L'][k][1]].add(d['L'][k][2])
# an "adverb" whose headword is not the adverb of its own words: προσποίητος (Tht. προσποιήτως)
FORM = collections.defaultdict(set)
for f in sorted(glob.glob(os.path.join(R, 'data/*.json'))):
    d = json.load(open(f, encoding='utf8'))
    if isinstance(d, dict) and 'W' in d and 'pages' in d:
        for w in d['W']:
            if w[1] is not None and d['L'][w[1]][2] == 'adverb' and w[2] is not None and d['P'][w[2]][0] == 'adverb': FORM[d['L'][w[1]][0]].add(plain(w[0]))
odd = sorted(l for l, q in FORM.items() if any(x.endswith('ωσ') for x in q) and not re.search('ωσ?$', plain(l))); ok(f'no adverb in -ως under a headword that is no adverb {odd}', not odd)
# not decided yet (TODO.md): the lexicon calls each of them by one of its two uses
OPEN = {'ἀδελφός', 'πάρεργος', 'ὑπόλογος', 'τηλικοῦτος', 'μέχρι', 'ἐκτός', 'καταντικρύ', 'ἀτάρ', 'περ', 'εἴθε', 'ἄγε', 'τῷ', 'προὔργου'}
wrong = sorted(l for (l, h), p in POS.items() if l not in OPEN and 'adverb' in p and (ADJ.search(h.split(' (')[0]) or 'adjective' in p)); ok(f'no adjective is called an adverb {wrong[:9]}', not wrong)
two = {l for (l, h), p in POS.items() if len(set.union(*(q for (m, _), q in POS.items() if m == l))) > 1}; ok(f'one part of speech in every text {sorted(two - OPEN)[:9]}, open {sorted(OPEN - two)}', two <= OPEN)
# 45, not 46: ἀτέχνως "unskilfully", Yanzina 7.18, stands under ἄτεχνος (30 December 2026)
ok('ἀτεχνῶς keeps its number and has examples', I['ἀτεχνῶς'][6] == 45 and len(EX['ἀτεχνῶς']) > 3); ok('χαρίεις, ἀνδρικός in the lexicon', I['χαρίεις'][2] == I['ἀνδρικός'][2] == 'adjective' and I['ἀνδρικῶς'][2] == 'adverb')
print(f'adverbs of adjectives: {len(T)} headwords, {sum(cards.values())} words of the texts, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
