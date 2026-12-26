#!/usr/bin/env python3
"""Tests of tools/verbal_adjectives.py: constructions of the verbal adjectives in -τέος, their tables, cards and evidence (Smyth 2149-2152). Every rule has a case that must fail."""
import collections, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import verbal_adjectives as va, adj_evidence as ae
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
F, N, NP = va.forms('ποιητέος'), va.neuter('ποιητέος'), va.neuter('ποιητέος', True); D = '2026-12-25'
ok('the declension', [x.split('|')[i] for x, i in ((F[0], 0), (F[0], 1), (F[0], 4), (F[1], 0), (F[1], 1), (F[1], 5), (F[1], 6), (F[2], 5), (F[2], 8))] == 'ποιητέος ποιητέου ποιητέε ποιητέα ποιητέας ποιητέαι ποιητέων ποιητέα ποιητέα'.split())
ok('the accent never leaves the ε', all('έ' in y for x in F for y in x.split('|'))); ok('only the neuter', N[:2] == ['|' * 9] * 2 and [i for i, y in enumerate(N[2].split('|')) if y] == [0, 3]); ok('… and its plural where a text has it', [i for i, y in enumerate(NP[2].split('|')) if y] == [0, 3, 5, 8])
row = lambda l='ποιητέος', v='ποιέω', g='A', k='found', w='LSJ': [l, v, g, k, w, D]; card = lambda p, l='ποιητέος': [('t', 'x', l, 'adjective: ' + p)]
for what, rows, adjs, words, want in (
    ('a word with an object in the accusative: the whole table', [row()], {'ποιητέος': F}, card('nominative singular feminine'), 0),
    ('possible, though our texts have only the neuter', [row(k='possible')], {'ποιητέος': F}, card('nominative singular neuter'), 0),
    ('… and not cut down to the neuter for that', [row(k='possible')], {'ποιητέος': N}, card('nominative singular neuter'), 1),
    ('no object in the accusative: only the neuter', [row('ὑπεικτέος', 'ὑπείκω', 'D', 'none')], {'ὑπεικτέος': va.neuter('ὑπεικτέος')}, card('nominative singular neuter', 'ὑπεικτέος'), 0),
    ('… and no invented masculine', [row('ὑπεικτέος', 'ὑπείκω', 'D', 'none')], {'ὑπεικτέος': va.forms('ὑπεικτέος')}, [], 1),
    ('open: nothing made up either', [row('ἰτέος', 'εἶμι', '0', 'open')], {'ἰτέος': va.forms('ἰτέος')}, [], 1),
    ('"none" beside an accusative object', [row(k='none')], {'ποιητέος': N}, [], 1),
    ('"possible" without an accusative object', [row(g='D', k='possible')], {'ποιητέος': F}, [], 1),
    ('a personal card of a word that has no such construction', [row('ὑπεικτέος', 'ὑπείκω', 'D', 'none')], {'ὑπεικτέος': va.neuter('ὑπεικτέος')}, card('nominative singular feminine', 'ὑπεικτέος'), 1),
    ('a word of the texts without a line', [row()], {'ποιητέος': F}, card('nominative singular neuter', 'λεκτέος'), 1),
    ('a headword in -τέον', [row()], {'ποιητέος': F}, card('nominative singular neuter', 'λεκτέον'), 1),
    ('a wrong accent in the table', [row()], {'ποιητέος': [F[0].replace('ποιητέου', 'ποιήτεου'), *F[1:]]}, [], 1),
    ('a feminine in -η', [row()], {'ποιητέος': [F[0], F[1].replace('ποιητέας', 'ποιητέης', 1), F[2]]}, [], 1),
    ('an invented plural -τέα beside an impersonal -τέον', [row('ὑπεικτέος', 'ὑπείκω', 'D', 'none')], {'ὑπεικτέος': va.neuter('ὑπεικτέος', True) + ['-' * 10, '-' * 10, 'a--g-g--g-']}, [], 1),
    ('… but one that a text has', [row('ὑπεικτέος', 'ὑπείκω', 'D', 'none')], {'ὑπεικτέος': va.neuter('ὑπεικτέος', True) + ['-' * 10, '-' * 10, 'a--g-u--g-']}, [], 0),
    ('a card without a parse', [row()], {'ποιητέος': F}, [('t', 'x', 'ποιητέος', '')], 1), ('a form in -τέον under its verb', [row()], {'ποιητέος': F}, [('t', 'ποιητέον', 'ποιέω', 'adjective: nominative singular neuter')], 1),
    ('a word twice', [row(), row()], {'ποιητέος': F}, [], 1), ('an unknown kind', [row(k='defective')], {'ποιητέος': F}, [], 1), ('no ground', [row(w=' ')], {'ποιητέος': F}, [], 1), ('no table', [row()], {}, [], 1)):
    g = va.problems(rows, adjs, words); ok(f'{what}: {g}', len(g) == want)
ok('which words are meant', [va.verbal(x) for x in ('ποιητέος', 'μελητέον', 'τεός', 'ὀστέον', 'πλατύς', 'σκυτεύς')] == [True, True, False, False, False, False])
# the real data
r = subprocess.run([sys.executable, os.path.join(va.R, 'tools', 'verbal_adjectives.py'), '--check'], capture_output=True, text=True); ok('lines, tables, cards and data/teos.json agree: ' + r.stdout[-400:], r.returncode == 0)
A = json.load(open(os.path.join(va.R, 'data', 'adjs.json'), encoding='utf8')); K = {x[0]: x for x in va.lines()}; W = list(va.cards()); has = lambda l, G: any(set(A[l][3 + g]) - set('g-') for g in G)
ok(f'every line has a word in the texts and every word a line ({len(K)}, {len(W)} words)', set(K) == {w[2] for w in W} and len(W) > 500)
ok('"possible" means that no personal form is found', [l for l, x in K.items() if x[3] == 'possible' and has(l, (0, 1))] == [])
ok('"found" has its form: a mark in the masculine or feminine, or a neuter plural read as personal', [l for l, x in K.items() if x[3] == 'found' and not has(l, (0, 1)) and A[l][5][5] != 'd' and not any((w[0], w[2]) == (m, l) and w[3].endswith('plural neuter') for m in re.findall(r'([a-z]+(?:-\d)?) \d+\.\d+ \S+τέα', x[4]) for w in W)] == [])
ok('no table under a headword in -τέον is left', [l for l in A if l.endswith('τέον')] == [])
P = [w for w in W if not w[3].endswith('neuter')]; ok(f'the personal cards of the texts ({len(P)}) are all of words with a personal construction', len(P) >= 25 and all(K[w[2]][3] == 'found' for w in P))
L = {h[0]: h for h in json.load(open(os.path.join(va.R, 'data', 'lexicon.json'), encoding='utf8'))['h']}
ok('the headword line says what there is: -τέος, α, ον or -τέον', [l for l, x in K.items() if L[l][1] != (l + ', α, ον' if x[3] in ('found', 'possible') else l[:-1] + 'ν')] == [])
ok('a word that is only impersonal has no meaning "to be …"', [l for l, x in K.items() if x[3] == 'none' and L[l][3].startswith('to be ')] == [])
neg = re.compile(r"\bnot\b|\bnever\b|\bне\b|\bнельзя\b|(?<![ა-ჰ])(არ|ნუ|ვერ)(?![ა-ჰ])"); C2 = json.load(open(os.path.join(va.R, 'data', 'cherny-2.json'), encoding='utf8'))['L']
no = lambda h: [x for x in h if isinstance(x, str) and neg.search(x)]; ok('the pattern finds a negation in three languages', [bool(no([x])) for x in ('one must not delay', 'не надо медлить', 'არ უნდა დაყოვნდეს', 'one must delay', 'надо медлить', 'უნდა დაყოვნდეს')] == [True] * 3 + [False] * 3)
ok('μελλητέος "one must delay": the οὐ of Cherny 114.10 is no part of the meaning', no(L['μελλητέος'][3:6]) == [] and all(no(x) == [] for x in C2 if x[0] == 'μελλητέος') and any(x[0] == 'μελλητέος' for x in C2))
print(f'verbal adjectives: {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
