#!/usr/bin/env python3
"""Regression tests for the classes of card errors found when every card of the Anabasis was read (December 23, 2026; tools/stages/error_classes.tsv).
1 adverbial neuters (πρῶτον, ἧττον, κάλλιστα …) carded as adjectives: a neuter that is an adverbial in its sentence (member d) and still an adjective must stand in
  tools/stages/adverbial_neuters.tsv (read and kept: θεῖόν τι … ἐπὶ τὸ βέλτιον); --update adds nothing by itself, a new place is read first
2 a form that stands in its own inflection table, but in another cell than the card says (table_check.py, kind CELL): Anabasis, 0 allowed but the listed ones
3 hidden long vowels in the verb tables (verbs/long_vowels.py), 4 hand corrections of tables and marks applied (table_fix.py, mark_fixes.py)
6 uninflected words that have one class on the site (tools/word_class.tsv) under another class: the planted errors a reading missed on December 23, 2026 (ὡς, μέντοι) were of this kind
7 one class for one use (EDITORIAL.md 15): ἰδίᾳ …, τὸ πρῶτον …, προῖκα, πότερον, as far as a program sees it; places read and right all the same: tools/stages/one_class_read.tsv
5 the reading tool itself (card_read.py): test_card_read.py"""
import glob, json, os, re, subprocess, sys, tempfile, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'verbs')]
import card_read as C, long_vowels as V, table_check as T
bad = n = 0
def ok(name, x):
    global bad, n; n += 1
    if not x: bad += 1; print('FAIL', name)
SG = set('πρῶτον δεύτερον τρίτον ὕστερον πρότερον ταχύ ταχὺ θᾶττον ἧττον πλέον πλεῖον μεῖον μεῖζον ἔλαττον βέλτιον ἄμεινον κάλλιον κρεῖττον χεῖρον ῥᾷον ἥδιον ἀσφαλέστερον'.split())
bare = lambda w: ''.join(x for x in unicodedata.normalize('NFD', w.lower()) if not unicodedata.combining(x)).strip('’')     # ῥᾷόν τι, πρῶτόν γε: a second accent hid them
PL = set('ἥκιστα ἥκιστά τάχιστα κάλλιστα ἄριστα ἥδιστα ῥᾷστα πλεῖστα ἐλάχιστα χείριστα βέλτιστα μέγιστα ὕστατα πρῶτα ἔσχατα ἀσφαλέστατα'.split())
NEUT = {bare(w) for w in SG | PL}
EXTENT = {bare(w) for w in 'μέγιστον μέγιστα πλεῖστον πλεῖστα'.split()}
art = lambda cs, i: bool(i and (cs[i - 1][0] in ('τὸ', 'Τὸ', 'τό', 'τὰ') or i > 1 and cs[i - 1][0] in ('δὲ', 'μὲν', 'γε', 'γὰρ', 'δ’') and cs[i - 2][0] in ('τὸ', 'Τὸ', 'τὰ')))       # the article, also with a particle between
def members(d):
    """the member against the case: a nominative, or a participle in the genitive or dative, marked object. Not a fault: Parmenides 143.3, words quoted as such (τὸ λέγεσθαι «οὐσία»)"""
    for k, _, a, b in C.sections(d):
        cs = C.cards(d, a, b)
        for i, c in enumerate(cs):
            m = re.search(r'(nominative|genitive|dative)', c[2])
            if c[3] == 'o' and m and not re.search('accusative', c[2]) and (m[1] == 'nominative' or 'participle' in c[2]): yield k, C.nth(cs, i), m[1]
def adverbial(d):
    """neuters filed as adjectives although the member says adverbial"""
    for k, _, a, b in C.sections(d):
        cs = C.cards(d, a, b)
        for i, c in enumerate(cs):
            if bare(c[0]) in EXTENT or art(cs, i): continue           # EDITORIAL.md 15, rules 2 and 10: with the article, or as a measure, the neuter stays an adjective, member d
            if bare(c[0]) in NEUT and c[2].startswith('adjective') and 'neuter' in c[2] and c[3] == 'd': yield k, C.nth(cs, i), ' '.join(x[0] for x in cs[max(0, i - 4):i + 4])
F = os.path.join(R, 'tools', 'stages', 'adverbial_neuters.tsv'); KEPT = {tuple(l.rstrip('\n').split('|')[:3]) for l in open(F, encoding='utf8') if l.strip() and l[0] != '#'} if os.path.exists(F) else set(); seen, odd = [], []
for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))):
    d = json.load(open(f, encoding='utf8')); t = os.path.basename(f)[:-5]
    if isinstance(d, dict) and 'W' in d and 'pages' in d and d.get('R'):
        for k, w, ctx in adverbial(d): seen.append((t, k, w, ctx))
        odd += [(t, *x) for x in members(d) if (t, x[0]) != ('parmenides', '143.3')]
new = [x for x in seen if x[:3] not in KEPT]
if '--list' in sys.argv: print('\n'.join('|'.join(x) for x in new)); sys.exit()
for x in new[:20]: print('  adverbial neuter carded as an adjective, not read yet:', *x)
for x in odd[:20]: print('object in another case:', *x)
ok('no nominative and no genitive or dative participle is an object', not odd); ok('adverbial neuters', not new); ok('the list of kept neuters is up to date', not KEPT - {x[:3] for x in seen})
fake = {'pages': [['1', [['1', 'πρῶτον μὲν ἦλθε', [1, 3]]]]], 'W': [['πρῶτον', 0, 0], ['μὲν', 1, 1], ['ἦλθε', 1, 1]], 'L': [['πρῶτος'], ['x']], 'P': [['adjective: accusative singular neuter'], ['particle']], 'R': 'd--'}
ok('detector sees πρῶτον', len(list(adverbial(fake))) == 1); fake['R'] = 'a--'; ok('an attribute is no suspect', not list(adverbial(fake)))
# 2
KNOWN = {('anabasis-2', '6.9', 'ἔσθ’')}   # ἔστι elided: the letters fit three other cells too
TB = T.Tables(); hits = [(f'anabasis-{b}', r[1], r[3], r[7]) for b in range(1, 8) for r in T.check(f'anabasis-{b}', TB)[1] if r[6] == 'CELL']
hits = [h for h in hits if h[:3] not in KNOWN]
for h in hits[:20]: print('  the card does not fit its table:', *h)
ok('cards against tables, Anabasis', not hits)
# 3
for g, a, b in (('ppa', '*κατακλίνων,*κατακλίνουσα,*κατακλίνον', '*κατακλίνων,*κατακλίνουσα,*κατακλῖνον'), ('ana', 'κρίναι', 'κρῖναι'), ('ppa', 'πράττων,πράττουσα,πράττον', 'πράττων,πράττουσα,πρᾶττον'), ('pma', '|πίπτε|πιπτέτω||πίπτετε|πιπτόντων', '|πῖπτε|πιπτέτω||πίπτετε|πιπτόντων'),
                ('pma', '|ἀπόκρινε|||ἀποκρίνετε|', '|ἀπόκρινε|||ἀποκρίνετε|'), ('ppa', 'νομίζων,νομίζουσα,νομίζον', 'νομίζων,νομίζουσα,νομίζον'), ('ana', 'ὑβρίσαι', 'ὑβρίσαι'), ('ppa', 'φθίνων,φθίνουσα,φθίνον', 'φθίνων,φθίνουσα,φθίνον'), ('ppa', 'τάττων,τάττουσα,τάττον', 'τάττων,τάττουσα,τάττον'), ('ana', 'ἐάσαι', 'ἐάσαι')):
    ok(f'long vowel {a} → {b}', V.cell(g, a) == b)
for prog in ('verbs/long_vowels.py', 'table_fix.py', 'mark_fixes.py'):
    r = subprocess.run([sys.executable, os.path.join(R, 'tools', prog), '--check'], capture_output=True, text=True); ok(prog + ' --check: ' + r.stdout.strip()[-200:], r.returncode == 0)
# 7 one class for one use (EDITORIAL.md 15): what a program can see of it
DAT = {bare(w) for w in 'ἰδίᾳ δημοσίᾳ κοινῇ πεζῇ'.split()}
ORD = {bare(w) for w in 'πρῶτον πρότερον δεύτερον τρίτον ὕστερον'.split()}
def onecls(d):
    for k, _, a, b in C.sections(d):
        cs = C.cards(d, a, b)
        for i, c in enumerate(cs):
            w = bare(c[0].rstrip(',.;·'))
            if w in DAT and c[2].startswith('adjective') and c[3] == 'd': yield k, C.nth(cs, i), 'alone it is an adverb (rule 1)'
            if w in ORD and art(cs, i) and 'τὰ' not in (cs[i - 1][0], cs[i - 2][0]) and c[2].startswith('adverb') and i + 1 < len(cs) and not re.search('infinitive|participle', ' '.join(x[2] for x in cs[i + 1:i + 5])): yield k, C.nth(cs, i), 'with the article it is an adjective, member d (rule 2)'
            if w == bare('προῖκα') and c[2].startswith('noun') and c[3] == 'd': yield k, C.nth(cs, i), '"for nothing" is an adverb (rule 11)'
            if w in (bare('πότερον'), bare('πότερα')) and c[2].startswith('adverb'): yield k, C.nth(cs, i), 'a question word is a particle, "which of two" a pronoun (rule 9)'
READ7 = {tuple(l.rstrip('\n').split('|')[:3]) for l in open(os.path.join(R, 'tools', 'stages', 'one_class_read.tsv'), encoding='utf8') if l.strip() and l[0] != '#'}
o7 = [(t, *x) for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))) for t in [os.path.basename(f)[:-5]] for d in [json.load(open(f, encoding='utf8'))] if isinstance(d, dict) and 'W' in d and 'pages' in d and d.get('R') for x in onecls(d)]
for x in [x for x in o7 if x[:3] not in READ7][:20]: print('  one class for one use:', *x)
ok('one class for one use', not [x for x in o7 if x[:3] not in READ7]); ok('the list of places read is up to date', not READ7 - {x[:3] for x in o7})
P7 = ['definite article: accusative singular neuter', 'adjective: accusative singular neuter', 'adverb', 'adjective: dative singular feminine', 'adjective: accusative singular neuter (comparative)', 'verb: present active infinitive']
mk = lambda W, r: {'pages': [['1', [['1', ' '.join(w[0] for w in W), [1, len(W)]]]]], 'W': [[w, 0, p] for w, p in W], 'L': [['x']], 'P': [[p] for p in P7], 'R': r}
for W, r, want in (([('τὸ', 0), ('πρῶτον', 1), ('ἦν', 5)], '-d-', 0), ([('τὸ', 0), ('πρῶτον', 2), ('καὶ', 2)], '-d-', 1), ([('ἰδίᾳ', 3)], 'd', 1), ([('ἰδίᾳ', 2)], 'd', 0), ([('ἰδίᾳ', 3)], 'a', 0), ([('πότερα', 2)], 'd', 1)): ok(f'one class: {W} {r}', len(list(onecls(mk(W, r)))) == want)
ok('τὸ πρότερον, member d, is no adverbial neuter to be read', not list(adverbial(mk([('τὸ', 0), ('πρότερον', 4)], '-d')))); ok('πρότερον without the article is', len(list(adverbial(mk([('πρότερον', 4)], 'd')))) == 1)
# 6
from word_class import wrong
wc = [(os.path.basename(f)[:-5], d['W'][i][0], i, d['P'][d['W'][i][2]][0], c) for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))) for d in [json.load(open(f, encoding='utf8'))] if isinstance(d, dict) and 'W' in d for i, c in wrong(d)]
for x in wc[:20]: print('  word of another class (tools/word_class.tsv):', *x)
ok('uninflected words have their class', not wc)
fake = {'L': [['x'], ['οἷος']], 'P': [['conjunction'], ['particle'], ['adverb']], 'W': [['μέντοι', 0, 0], ['τε', 0, 1], ['τὲ', 0, 2], ['ὡς', 0, 1], ['Γε,', 0, 2]]}
ok('class detector: μέντοι, τέ, γε found; τε as a particle (οἷός τε) and ὡς left to the reader', [i for i, _ in wrong(fake)] == [0, 2, 4])
fake = {'L': [['x'], ['οἷος']], 'P': [['conjunction'], ['particle']], 'W': [['οἷός', 1, 1], ['τ’', 0, 0], ['ὤν', 0, 1], ['οἷοί', 1, 1], ['τε', 0, 0], ['ὑμεῖς', 0, 1], ['οἵ', 0, 1], ['τε', 0, 0]]}
ok('οἷός τε "able": τε is a particle; where it joins (listed) and elsewhere it is a conjunction', list(wrong(fake)) == [(1, 'particle')])
def said(d):   # ἠμί "I say" lives only in ἦ δ’ ὅς, ἦν δ’ ἐγώ: ἦ without δέ is εἰμί (οἷός τ’ ἦ, Theaetetus 142a, 155c, found on December 23, 2026)
    for i, w in enumerate(d['W'][:-1]):
        if w[1] is not None and d['L'][w[1]][0] == 'ἠμί' and w[0].lower() in ('ἦ', 'ἦν') and not d['W'][i + 1][0].startswith('δ'): yield i
hm = [(os.path.basename(f)[:-5], i) for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))) for d in [json.load(open(f, encoding='utf8'))] if isinstance(d, dict) and 'W' in d for i in said(d)]
for x in hm[:20]: print('  ἦ of ἠμί without δέ:', *x)
ok('ἦ δ’ ὅς only: no other ἦ under ἠμί', not hm)
ok('detector: ἦ before εὑρεῖν found, ἦ δ’ ὅς not', list(said({'L': [['ἠμί'], ['x']], 'W': [['ἦ', 0, 0], ['εὑρεῖν', 1, 0], ['ἦ', 0, 0], ['δ’', 1, 0], ['ὅς', 1, 0]]})) == [0])
def pl(d):   # πλήν is a preposition only with a genitive: before another case, a clause, an infinitive or a preposition it is a conjunction
    for i, w in enumerate(d['W'][:-1]):
        if w[0].lower() in ('πλὴν', 'πλήν') and w[2] is not None and d['P'][w[2]][0] == 'preposition':
            q = next((d['P'][x[2]][0] for x in d['W'][i + 1:i + 5] if x[2] is not None and x[0].strip(',') not in ('γε', 'γ’', 'δὴ', 'ἴσως', 'ὦ', 'πάνυ')), '')
            if 'genitive' not in q: yield i
pp = [(os.path.basename(f)[:-5], i, ' '.join(x[0] for x in d['W'][i:i + 5])) for f in sorted(glob.glob(os.path.join(R, 'data', '*.json'))) for d in [json.load(open(f, encoding='utf8'))] if isinstance(d, dict) and 'W' in d for i in pl(d)]
for x in pp[:20]: print('  πλήν without a genitive carded as a preposition:', *x)
ok('πλήν', not pp)
print(f'cards: {n} cases, {len(seen)} neuters read and kept as adjectives; FAIL: {bad}'); sys.exit(1 if bad else 0)
