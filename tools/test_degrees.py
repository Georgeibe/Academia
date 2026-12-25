#!/usr/bin/env python3
"""Tests of tools/degree_tables.py: declension of comparatives and superlatives, evidence by degree, the links between the degrees, the cards against the tables. Every rule has a case that must fail."""
import collections as co, copy, glob, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import degree_tables as dt, adj_evidence as ae, noun_evidence as ne
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
def cell(nom, model, neut, g, i): return ae.cells(dt.table(nom, model, neut), 'mfn'.index(g))[i]
for nom, model, neut, want in (
    ('βελτίων', 'ων', 'βέλτιον', 'm0 βελτίων|m1 βελτίονος|m3 βελτίονα/βελτίω|m4 βέλτιον|m5 βελτίονες/βελτίους|m6 βελτιόνων|m7 βελτίοσι|m8 βελτίονας/βελτίους|n0 βέλτιον|n5 βελτίονα/βελτίω|f0 βελτίων|m10 βελτίονε|m11 βελτιόνοιν'),
    ('μείζων', 'ων', 'μεῖζον', 'm4 μεῖζον|n3 μεῖζον|m6 μειζόνων|f8 μείζονας/μείζους'), ('θάττων', 'ων', 'θᾶττον', 'n0 θᾶττον|n1 θάττονος'), ('ῥᾴων', 'ων', 'ῥᾷον', 'm3 ῥᾴονα/ῥᾴω|n0 ῥᾷον|m6 ῥᾳόνων'),
    ('πλέων', 'ων-', 'πλέον', 'm5 πλέονες|m3 πλέονα|n5 πλέονα|m8 πλέονας'),
    ('σοφώτερος', 'τερος', '', 'm0 σοφώτερος|m1 σοφωτέρου|f0 σοφωτέρα|f1 σοφωτέρας|f5 σοφώτεραι|f6 σοφωτέρων|n5 σοφώτερα|m4 σοφώτερε'), ('ἀληθέστατος', 'τατος', '', 'f0 ἀληθεστάτη|f3 ἀληθεστάτην|m7 ἀληθεστάτοις|f8 ἀληθεστάτας'),
    ('παλαίτερος', 'τερος', '', 'm0 παλαίτερος|m1 παλαιτέρου'), ('κάκιστος', 'ιστος', '', 'm1 κακίστου|f0 κακίστη|f5 κάκισται|n0 κάκιστον'), ('ῥᾷστος', 'ιστος', '', 'm1 ῥᾴστου|f0 ῥᾴστη|m5 ῥᾷστοι|n5 ῥᾷστα|m7 ῥᾴστοις'), ('πλεῖστος', 'ιστος', '', 'm2 πλείστῳ|f5 πλεῖσται|m8 πλείστους'), ('πρῶτος', 'ιστος', '', 'f0 πρώτη|m5 πρῶτοι'), ('ἅπλούστερος'.replace('ἅ', 'ἁ'), 'τερος', '', 'm0 ἁπλούστερος|n1 ἁπλουστέρου')):
    for x in want.split('|'): k, y = x.split(' '); g = cell(nom, model, neut, k[0], int(k[1:])); ok(f'{nom} {k}: {g}, expected {y}', g == y)
def world(cards, corp, lines, **k):
    for f in (dt.lines, dt.corpus, ae.cards, ae.homonyms, ae.other): f.cache_clear() if hasattr(f, 'cache_clear') else None
    keep = dt.lines, dt.corpus, ae.cards, ae.homonyms, ae.other
    dt.lines = lambda: lines; dt.corpus = lambda: corp; ae.cards = lambda: co.defaultdict(co.Counter, {q: co.Counter({w: 1 for w in v}) for q, v in cards.items()}); ae.homonyms = lambda: k.get('homonyms', set()); ae.other = lambda: {}
    try: return dt.tables()
    except Exception as x: return repr(x)
    finally: dt.lines, dt.corpus, ae.cards, ae.homonyms, ae.other = keep
SO = [['σοφός', 'c', 'σοφώτερος', 'τερος', '', 'Smyth 314', 'd'], ['σοφός', 's', 'σοφώτατος', 'τατος', '', 'Smyth 314', 'd']]; g9 = 'g' * 10
for name, cards, corp, lines, k, nom, want in (
    ('its own cell and degree', {('σοφός', 0): [('σοφώτερος', 'm', 'c', False, 'a')]}, {}, SO, {}, 'σοφώτερος', ['a' + 'g' * 9, g9, g9]),
    ('a word called positive proves no comparative', {('σοφός', 0): [('σοφώτερος', 'm', '', False, 'a')]}, {}, SO, {}, 'σοφώτερος', [g9, g9, g9]),
    ('nor one called superlative', {('σοφός', 0): [('σοφώτερος', 'm', 's', False, 'a')]}, {'σοφός': {'smns|σοφώτερος': [1, 0, 'x']}}, SO, {}, 'σοφώτερος', [g9, g9, g9]),
    ('the masculine genitive proves no neuter', {}, {'σοφός': {'smgc|σοφωτέρου': [1, 0, 'x']}}, SO, {}, 'σοφώτερος', ['ga' + 'g' * 8, g9, g9]),
    ('GLAUx, automatic', {}, {'σοφός': {'sfnc|σοφωτέρα': [0, 2, 'x']}}, SO, {}, 'σοφώτερος', [g9, 'u' + 'g' * 9, g9]),
    ('GLAUx calls the adverb σοφώτερον a neuter: no proof', {}, {'σοφός': {'snac|σοφώτερον': [3, 9, 'x'], 'snnc|σοφώτερον': [1, 0, 'x']}}, SO, {}, 'σοφώτερος', [g9, g9, g9]),
    ('nor σοφώτατα a neuter plural', {}, {'σοφός': {'pnas|σοφώτατα': [3, 9, 'x']}}, SO, {}, 'σοφώτατος', [g9, g9, g9]),
    ('but the card of the site, which was read, does', {('σοφός', 3): [('σοφώτερον', 'n', 'c', False, 'a')]}, {}, SO, {}, 'σοφώτερος', [g9, g9, 'gggagggggg']),
    ('the neuter plural of a comparative is no adverb', {}, {'σοφός': {'pnac|σοφώτερα': [0, 1, 'x']}}, SO, {}, 'σοφώτερος', [g9, g9, 'g' * 8 + 'ug']),
    ('a study book', {('σοφός', 5): [('σοφώτεροι', 'm', 'c', False, 's')]}, {}, SO, {}, 'σοφώτερος', ['gggggsgggg', g9, g9]),
    ('a homonym in LSJ: GLAUx does not count', {}, {'σοφός': {'smnc|σοφώτερος': [1, 0, 'x']}}, SO, {'homonyms': {'σοφός'}}, 'σοφώτερος', [g9, g9, g9]),
    ('two words of one positive: βελτίων is no proof of ἀμείνων', {('ἀγαθός', 0): [('βελτίων', 'm', 'c', False, 'a')]}, {}, [['ἀγαθός', 'c', 'ἀμείνων', 'ων', 'ἄμεινον', 'x', 'd'], ['ἀγαθός', 'c', 'βελτίων', 'ων', 'βέλτιον', 'x', 'd']], {}, 'ἀμείνων', [g9, g9, g9]),
    ('a headword of LSJ', {}, {}, [['ἀγαθός', 'c', 'ἀμείνων', 'ων', 'ἄμεινον', 'Smyth 319; LSJ ἀμείνων', 'd']], {}, 'ἀμείνων', ['d' + 'g' * 9, g9, g9]),
    ('a word under two lemmas has one table with the proofs of both', {('ὕστατος', 0): [('ὕστατος', 'm', 's', False, 'a')]}, {}, [['ὕστερος', 's', 'ὕστατος', 'τατος', '', 'x', 'd'], ['ὕστατος', 's', 'ὕστατος', '=', 'ὕστερος', 'x', 'd']], {}, 'ὕστατος', ['a' + 'g' * 9, g9, g9])):
    T = world(cards, corp, lines, **k); g = T[nom][3:6] if isinstance(T, dict) else T; ok(f'{name}: {g}, expected {want}', g == want)
ok('one word has one table', 'twice' in str(world({}, {}, SO + [SO[0]])))
for w, f, x in (('μάλιστ’', 'μάλιστα', True), ('Μᾶλλον', 'μᾶλλον', True), ('μάλιστ’', 'μᾶλλον', False), ('ἧττον', 'ἥττων', False), ('βέλτιστ’', 'βέλτιστα', True), ('βέλτιστ', 'βέλτιστα', False), ('βελτίον’', 'βελτίονα', True), ('βελτίον’', 'βελτίονε', True),
                ('μᾶλλο’', 'μᾶλλον', False), ('βέλτιο’', 'βέλτιον', False), ('ἄριστο’', 'ἄριστος', False), ('ἀρίστου’', 'ἀρίστους', False), ('ἀρίστ’', 'ἀρίστη', False), ('ἀρίστ’', 'ἀρίστῳ', False), ('ἀρίστ’', 'ἀρίστῃ', False), ('βελτί’', 'βελτίω', False), ('ἄριστο’', 'ἄριστοι', False), ('ἄρισται’', 'ἄρισταις', False),
                ('σοφωτέρ’', 'σοφωτέρα', False), ('σοφώτερ’', 'σοφώτερα', True), ('φίλταθ’', 'φίλτατε', False)): ok(f'{w} is {f}: {x}', dt.like(w, f) == x)
for w, f, nxt, x in (('φίλταθ’', 'φίλτατε', 'ἑταῖρε', True), ('φίλταθ’', 'φίλτατε', 'Ἑρμῆ', True), ('φίλταθ’', 'φίλτατε', 'αὑτῷ', True), ('φίλταθ’', 'φίλτατε', 'ἄνδρες', False), ('φίλταθ’', 'φίλτατε', 'Σώκρατες', False), ('φίλτατ’', 'φίλτατε', 'ἄνδρες', True), ('φίλτατ’', 'φίλτατε', 'ἑταῖρε', False), ('φίλταφ’', 'φίλτατε', 'ἑταῖρε', False), ('μεῖζον’', 'μείζονα', 'ὅτι', False), ('μείζον’', 'μείζονα', 'ὅτι', True)):
    ok(f'{w} before {nxt} is {f}: {x}', dt.like(w, f, nxt) == x)
ok('the breathing of the next word', [dt.rough(x) for x in ('ἑταῖρε', 'Ὦ', 'ὦ', 'οἱ', '«Ἥ', 'ῥεῖ', '', None, 'υἱός')] == [True, False, False, True, True, False, False, False, True])
for w, first, l, F, c_, x in (('τοὔλαττον', 'ὁ', 'ἐλαχύς', ['ἔλαττον'], 'n3', True), ('ὤριστε', 'ὦ', 'ἀγαθός', ['ἄριστε'], 'm4', True), ('τἀληθέστατα', 'ὁ', 'ἀληθής', ['ἀληθέστατα'], 'n8', True), ('τοὔλαττον', 'ὦ', 'ἐλαχύς', ['ἔλαττον'], 'n3', False), ('τοὔλαττον', 'καί', 'ἐλαχύς', ['ἔλαττον'], 'n3', False),
                            ('τοὔλαττον', 'ὁ', 'ἐλαχύς', ['ἐλάττονος'], 'n1', False), ('ἔλαττον', 'ὁ', 'ἐλαχύς', ['ἔλαττον'], 'n3', False), ('τἀληθέστατα', 'ὁ', 'ἀληθής', ['ἀληθέστατον'], 'n3', False), ('τἀρίστω', 'ὁ', 'ἀγαθός', ['ἀρίστῳ'], 'm2', False), ('τἀρίστῳ', 'ὁ', 'ἀγαθός', ['ἀρίστω'], 'm10', False), ('τἀρίστῳ', 'ὁ', 'ἀγαθός', ['ἀρίστῳ'], 'm2', True),
                            ('τοὔριστον', 'ὁ', 'ἀγαθός', ['ἄριστον'], 'n3', False), ('τἄριστον', 'ὁ', 'ἀγαθός', ['ἄριστον'], 'n3', True), ('τοὔβαφοριστον', 'ὁ', 'ἀγαθός', ['ἄριστον'], 'n3', False), ('τἀλάττω', 'ὁ', 'ἐλαχύς', ['ἐλάττονα', 'ἐλάττω'], 'n8', True), ('τἀλάττω', 'ὁ', 'ἐλαχύς', ['ἐλάττω'], 'm3', False), ('τοὔτερον', 'ὁ', 'ἕτερος', ['ἕτερον'], 'n3', False)):
    ok(f'{w} = {first} + {F}, {c_}: {x}', dt.crased(w, first, l, F, c_) == x)
A9 = 'adjective: '
for w, l, p, nxt, x in (('βελτίστη', 'ἀγαθός', A9 + 'nominative singular feminine (superlative)', None, 'βέλτιστος'), ('βελτίστη', 'ἀγαθός', A9 + 'nominative singular masculine (superlative)', None, None), ('ἄριστον', 'ἀγαθός', A9 + 'accusative singular masculine (superlative)', None, 'ἄριστος'), ('ἄριστον', 'ἀγαθός', A9 + 'nominative singular masculine (superlative)', None, None),
                        ('ἄριστον', 'ἀγαθός', A9 + 'accusative singular neuter (comparative)', None, None), ('ἀρίστω', 'ἀγαθός', A9 + 'nominative dual (dualis) masculine (superlative)', None, 'ἄριστος'), ('ἀρίστω', 'ἀγαθός', A9 + 'accusative singular masculine (superlative)', None, None), ('ἀρίστοιν', 'ἀγαθός', A9 + 'nominative dual (dualis) masculine (superlative)', None, None),
                        ('τοὐλάχιστον', 'ἐλαχύς', 'crasis of ὁ + ἐλαχύς · adjective: accusative singular neuter (superlative)', None, 'ἐλάχιστος'), ('τοὐλάχιστον', 'ἐλαχύς', 'crasis of ὁ + ἐλαχύς · adjective: genitive singular neuter (superlative)', None, None), ('τοὐλάχιστον', 'ἐλαχύς', 'crasis of ὁ + ἐλαχύς · adjective: accusative singular neuter (comparative)', None, None), ('τοὐλάττονα', 'ἐλαχύς', 'crasis of ὁ + ἐλαχύς · adjective: accusative singular neuter (superlative)', None, None)):
    g = dt.stands(w, l, p, nxt); ok(f'{w}, {p}: {g}, expected {x}', g == x)
# the three units of the statistics
G1 = world({('ἀγαθός', 3): [('βελτίω', 'm', 'c', False, 'a')]}, {}, [['ἀγαθός', 'c', 'βελτίων', 'ων', 'βέλτιον', 'x', 'd']]); Z = dt.stats(G1); z = {u: (sum(c.values()), c['a']) for u, c in Z.items()}
ok(f'βελτίων: 30 cells, 41 variants in them, 11 spellings; βελτίω found in one: {z}', z == {'cells': (30, 1), 'variants': (41, 1), 'spellings': (11, 1)})
G2 = world({('μέγας', 10): [('μεγίστω', 'm', 's', False, 'a')]}, {}, [['μέγας', 's', 'μέγιστος', 'ιστος', '', 'x', 'd']]); z = {u: (sum(c.values()), c['a']) for u, c in dt.stats(G2).items()}; ok(f'the dual is counted, five cases in each gender: {z}', z['cells'][0] == 45 and z['cells'][1] >= 1)
# the real lines
R_ = dt.lines(); T = {r[2]: r for r in R_ if r[3] not in ('adv', '=')}; import re
ok('every line: lemma, degree, word, declension, source, date', [r[:3] for r in R_ if len(r) != 7 or r[1] not in 'cs' or r[3] not in ('τερος', 'τατος', 'ιστος', 'ων', 'ων-', 'adv', '=') or not r[5].strip() or not re.fullmatch(r'\d{4}-\d\d-\d\d', r[6])] == [])
ok('the declension is that of the word', [r[2] for r in T.values() if not r[2].endswith({'ων-': 'ων', 'ιστος': 'στος' if r[2] != 'πρῶτος' else 'τος'}.get(r[3], r[3])) or (r[3][:2] == 'ων') != bool(r[4])] == [])
ok('= names a table that its owner has, of the same degree', [r[:5] for r in R_ if r[3] == '=' and not (r[2] in T and T[r[2]][0] == r[4] and T[r[2]][1] == r[1])] == [])
ok('no lemma has a word twice', [k for k, v in co.Counter((r[0], r[1], r[2], r[3] == 'adv') for r in R_).items() if v > 1] == [])
M_ = ne.ROW('degree_meanings.tsv'); ok('meanings in three languages, of words that have a table', [r[0] for r in M_ if len(r) != 4 or not all(x.strip() for x in r) or r[0] not in T] == []); ok('the words that are not formed from their positive have a meaning of their own', [n_ for n_, r in T.items() if r[3] in ('ων', 'ων-', 'ιστος') and n_ not in {m[0] for m in M_}] == [])
c, b, old = dt.cards(); ok(f'every comparative and superlative of the cards in the cell of its parse ({c} words): {b[:5]} {old}', c > 7000 and not b and not old)
r = subprocess.run([sys.executable, os.path.join(dt.R, 'tools', 'degree_tables.py'), '--check'], capture_output=True, text=True); ok('data/degs.json is what the lines and the evidence give: ' + r.stdout[-300:], r.returncode == 0)
B = json.load(open(os.path.join(dt.R, 'data', 'degs.json'), encoding='utf8')); A = json.load(open(os.path.join(dt.R, 'data', 'adjs.json'), encoding='utf8'))
ok('a lemma that is itself a comparative or superlative has its own word among its degrees (λωΐων: the texts have the Attic λῴων)', [l for l, d in B['own'].items() if l != 'λωΐων' and isinstance(A.get(l), list) and A[l][0].split('|')[0] not in [x.split(':')[-1] for x in B['deg'].get(l, [[], []])[d == 's']] and l not in B['adv']] == [])
ok('a table that stands in adjs.json too has the same forms there (but for the vocative, left out there in ἥττων and μείων)', [l for l, v in A.items() if isinstance(v, list) and v[0].split('|')[0] in B['tab'] and any(x and x != y for g in range(3) for x, y in zip(v[g].split('|'), B['tab'][v[0].split('|')[0]][g].split('|')))] == [])
# ο or ω before -τερος, -τατος: by the last syllable of the stem (Smyth 314). Where the letters hide the quantity (α, ι, υ before one consonant), the long ones are named here (LSJ); any other long one is an error, and so is a short one with ο
import unicodedata as U
LONG = set('ἰσχυρός πρόθυμος ἔντιμος εὔθυμος φιλότιμος ἀκίνδυνος ἄτιμος ἄθυμος ἄλυπος ἄκυρος ἀνεπαφρόδιτος ἀνιαρός ἐπικίνδυνος μανός ῥᾴθυμος φιλοκίνδυνος'.split())
OTHER = {'πρότερος': 'from πρό', 'στενότερος': 'Smyth 314 b', 'στενότατος': 'Smyth 314 b', 'πρᾳότερος': 'ᾱ before ο', 'πρᾳότατος': 'ᾱ before ο', 'πρωιμώτατος': 'πρώϊμος, two syllables', 'τελεώτερος': 'from τέλεος', 'τελεώτατος': 'from τέλεος'}
def quantity(lem, nom):
    """None where the rule does not speak, else is the vowel right"""
    bare_ = lambda x: ''.join(c for c in U.normalize('NFD', x.lower()) if c not in '\u0300\u0301\u0342\u0313\u0314\u0308'); x = bare_(nom)[-6]; m = re.search('([αειουηω]+\u0345?)([^αειουηω\u0345]*)ος$', bare_(lem))
    if x not in 'οω' or not m: return None
    v, c = m[1], m[2]; heavy = len(c) > 1 or c != '' and c in 'ζξψ' or v[-1] in 'ηω\u0345' or v[-2:] in ('αι', 'ει', 'οι', 'ευ', 'αυ', 'ου') or lem in LONG
    return x == ('ο' if heavy else 'ω')
for l_, n_, x_ in (('σοφός', 'σοφώτερος', True), ('σοφός', 'σοφότερος', False), ('δεινός', 'δεινότερος', True), ('δεινός', 'δεινώτερος', False), ('πικρός', 'πικρότατος', True), ('πικρός', 'πικρώτατος', False), ('ἀθάνατος', 'ἀθανατώτερος', True), ('ἀθάνατος', 'ἀθανατότερος', False), ('ἀνιαρός', 'ἀνιαρώτατος', False), ('ἄξιος', 'ἀξιότερος', False)): ok(f'{l_}, {n_}: {x_}', quantity(l_, n_) == x_)
ok('ο or ω in every formation', [(r[0], r[2]) for r in R_ if r[3] in ('τερος', 'τατος') and r[2] not in OTHER and quantity(r[0], r[2]) is False] == []); ok('the exceptions are still there', set(OTHER) <= set(T))
# no degree is made for a word that has none in the texts: every table and adverb is that of a card (two are dictionary words that a card of another degree leads to)
S_ = set(); 
for _, _, _, w_, l_, p_, x_ in dt.degreed(): S_.add(dt.stands(w_, l_, p_, x_))
ok('every table belongs to a formation that stands in the texts', set(T) - S_ == ONLY) if (ONLY := {'φέρτατος', 'ὑπέρτατος'}) else None      # φέρτερος leads to the one; the other stands in a Doric quotation (degree_known.tsv)
ok('a word without a positive gets none: it is itself a comparative or superlative, or an adverb', all(l_ in ae.degree() for l_ in ('κατώτατος', 'φέριστος', 'πρῶτος', 'ὕστατος', 'κύντερος')))
LX = {h[0]: h for h in json.load(open(os.path.join(dt.R, 'data', 'lexicon.json'), encoding='utf8'))['h']}; X_ = {l: [[y.split(':')[-1] for y in z] for z in v] for l, v in B['deg'].items()}
ok('πρότερος, πρῶτος, ὕστερος, ὕστατος are headwords of the lexicon, each with the way to the other degree (Smyth 320); "first" is still a meaning of πρῶτος', all(l in LX for l in ('πρότερος', 'πρῶτος', 'ὕστερος', 'ὕστατος')) and 'first' in LX['πρῶτος'][3] and all('πρότερος' in X_[l][0] and 'πρῶτος' in X_[l][1] for l in ('πρότερος', 'πρῶτος')) and all(X_[l] == [['ὕστερος'], ['ὕστατος']] for l in ('ὕστερος', 'ὕστατος')))
W_ = [(l, p) for f in glob.glob(os.path.join(dt.R, 'data', '*.json')) for d in [json.load(open(f, encoding='utf8'))] if isinstance(d, dict) and 'W' in d and 'P' in d for w in d['W'] if w[1] is not None and w[2] is not None for l, p in [(d['L'][w[1]][0], d['P'][w[2]][0])] if l in ('πρῶτος', 'ὕστατος', 'ὕστερος')]
ok('every card of πρῶτος and ὕστατος is a superlative, every one of ὕστερος a comparative', len(W_) > 800 and all(p.endswith('(comparative)' if l == 'ὕστερος' else '(superlative)') for l, p in W_))
print(f'degrees of comparison: {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
