#!/usr/bin/env python3
"""tools/table_check.py (form of a card against the cell of its table): cases that must pass and cases that must be found."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import table_check as t
fails = []; n = 0
def ok(name, x):
    global n; n += 1
    if not x: fails.append(name)
# movable ν: after the endings of Smyth 134 only
for f, c, k, want in (('λύουσιν', 'λύουσι', 'pia5', 1), ('τίθησιν', 'τίθησι', 'pia2', 1), ('ἔλυσεν', 'ἔλυσε', 'aia2', 1), ('λέλυκεν', 'λέλυκε', 'ria2', 1), ('ἐστὶν', 'ἐστί', 'pia2', 1), ('ἐστὶ', 'ἐστίν', 'pia2', 1), ('ᾔειν', 'ᾔει', 'iia2', 1), ('ᾔδειν', 'ᾔδει', 'lia2', 1),
                      ('λύσειεν', 'λύσειε', 'aoa2', 1), ('πᾶσιν', 'πᾶσι', 'm.dat.p', 1), ('φύλαξιν', 'φύλαξι', 'dat.p', 1), ('Ἀθήνησιν', 'Ἀθήνησι', 'dat.p', 1),
                      ('ἔλυσαν', 'ἔλυσα', 'aia0', 0), ('ἔλυσα', 'ἔλυσαν', 'aia5', 0), ('ἐποίειν', 'ἐποίει', 'iia2', 0), ('λύειν', 'λύει', 'pia2', 0), ('ἦν', 'ἦ', 'iia0', 0), ('λύοιμεν', 'λύοιμε', 'poa3', 0), ('ἔλυεν', 'ἔλυε', 'iia4', 0), ('λύουσιν', 'λύουσι', 'pia4', 0),
                      ('ἀρετήν', 'ἀρετή', 'nom.s', 0), ('ἀρετή', 'ἀρετήν', 'acc.s', 0), ('ἄλλο', 'ἄλλον', 'n.acc.s', 0), ('ἄλλον', 'ἄλλο', 'n.nom.s', 0), ('πόλιν', 'πόλι', 'voc.s', 0), ('τισὶν', 'τισί', 'm.dat.p', 1), ('πᾶσιν', 'πᾶσι', 'm.acc.p', 0), ('πᾶσιν', 'πᾶσι', '', 0)):
    ok(f'ν: {f} in a cell with {c} ({k or "cell unknown"})', t.same(f, c, k) == bool(want))
for f, c, k, want in (('εἰσιν', 'εἰσί', 'pia5', 1), ('φησιν', 'φησί', 'pia2', 1), ('ἦν', 'ἦ', 'iia0', 0)): ok(f'enclitic {f} / {c}', t.unaccented(f, c, k) == bool(want))
# the tables themselves (ἄλλο as a vocative was expected here until December 25, 2026, because a generator made it: Smyth 327 and 335 give no vocative, no text of the site has one but ὦ … ἄλλοι)
T = t.Tables(); c = lambda l, p: T.cells(l, p)
for form, l, p, want in (('ἄλλο', 'ἄλλος', 'adjective: nominative singular neuter', 1), ('ἄλλο', 'ἄλλος', 'adjective: accusative singular neuter', 1), ('ἄλλο', 'ἄλλος', 'adjective: vocative singular neuter', 0), ('ἄλλον', 'ἄλλος', 'adjective: accusative singular neuter', 0), ('ἄλλον', 'ἄλλος', 'adjective: nominative singular neuter', 0),
                         ('ἄλλον', 'ἄλλος', 'adjective: accusative singular masculine', 1), ('ἄλλοι', 'ἄλλος', 'adjective: vocative plural masculine', 1), ('ἄλλε', 'ἄλλος', 'adjective: vocative singular masculine', 0), ('ἕτερον', 'ἕτερος', 'adjective: nominative singular neuter', 1),
                         ('ἦν', 'ἠμί', 'verb: imperfect active indicative, 1st person singular', 1), ('ἦ', 'ἠμί', 'verb: imperfect active indicative, 3rd person singular', 1), ('ἦ', 'ἠμί', 'verb: imperfect active indicative, 1st person singular', 0), ('ἦ', 'εἰμί', 'verb: imperfect active indicative, 1st person singular', 1), ('ἦν', 'εἰμί', 'verb: imperfect active indicative, 1st person singular', 1), ('ἦ', 'εἰμί', 'verb: imperfect active indicative, 3rd person singular', 0),
                         ('ἴσθι', 'εἰμί', 'verb: present active imperative, 2nd person singular', 1)):
    C, w = c(l, p); ok(f'{l}, {p}: {form}', any(t.same(form, C.get(k, ''), k) for k in w) == bool(want))
A = T.a['ἄλλος']; ok('ἄλλος: found forms are not grey', A[3][0] == 'a' and A[5][0] == 'a' and A[5][3] == 'a')
ok('ἄλλον stands nowhere in the neuter of ἄλλος', 'ἄλλον' not in A[2].split('|'))
# the voices (table_check.voices): one set of forms where the language has one, two in the aorist and the future
for tn, vc, want in (('present', 'middle', ['m', 'p']), ('imperfect', 'passive', ['m', 'p']), ('perfect', 'middle', ['m', 'p']), ('pluperfect', 'passive', ['m', 'p']), ('aorist', 'middle', ['m']), ('aorist', 'passive', ['p']), ('future', 'middle', ['m']), ('future', 'passive', ['p']), ('aorist', 'middle/passive', ['m', 'p']), ('present', 'active', ['a'])):
    ok(f'{tn} {vc}: {t.voices(tn, vc)}', t.voices(tn, vc) == want)
# nouns, adjectives, pronouns: what is only a spelling, and the class of what is not (tools/nominal_forms.py)
import nominal_forms as nf
for f, l, c, want in (('ὅσπερ', 'ὅς', 'ὅς', '-περ'), ('οὕσπερ', 'ὅς', 'οὕς', '-περ'), ('οὑτοσὶ', 'οὗτος', 'οὗτος', 'deictic -ί'), ('τουτοισί', 'οὗτος', 'τούτοις', 'deictic -ί'), ('τι', 'ὅστις', 'ὅτι/ὅ τι', 'ὅ τι written apart'), ('τινος', 'τις', 'τινός/του', 'enclitic accent'),
                      ('μέλιτται', 'μέλισσα', 'μέλισσαι', 'spelling'), ('θάρρος', 'θάρσος', 'θάρσος', 'spelling'), ('σμικρὸν', 'μικρός', 'μικρόν', 'spelling'), ('ὑόν', 'υἱός', 'υἱόν', 'spelling'), ('ὠγαθέ', 'ἀγαθός', 'ἀγαθέ', 'crasis'), ('τἆλλα', 'ἄλλος', 'ἄλλα', 'crasis'),
                      ('ἄλλον', 'ἄλλος', 'ἄλλο', None), ('ἁπλοῦν', 'ἁπλόος', 'ἁπλόον', None), ('ἕτοιμος', 'ἑτοῖμος', 'ἑτοῖμος', None), ('βασιλῆς', 'βασιλεύς', 'βασιλεῖς', None), ('ἀρετή', 'ἀρετή', 'ἀρετήν', None), ('τοῦτον', 'οὗτος', 'τοῦτο', None), ('ὅς', 'ὅσπερ', 'ὅν', None)):
    ok(f'{f} beside {c}: {nf.explained(f, l, c)}, expected {want}', nf.explained(f, l, c) == want)
for f, c, k, want in (('ἁπλοῦν', 'ἁπλόον', 'ABSENT', 'contracted'), ('ἕτοιμος', 'ἑτοῖμος', 'ABSENT', 'accent'), ('συκῆ', '', 'ABSENT', 'empty table'), ('βασιλῆς', 'βασιλεῖς', 'ABSENT', 'other form'), ('ἄλλον', 'ἄλλο', 'ABSENT', 'other form'), ('πάντες', '', 'CELL', 'other cell')): ok(f'{f}: {nf.kind(f, c, k)}, expected {want}', nf.kind(f, c, k) == want)
r = subprocess.run([sys.executable, os.path.join(H, 'adj', 'build.py'), '--check'], capture_output=True, text=True); ok('tables written by hand (adj/manual.py) are in data/adjs.json: ' + r.stdout[-200:], r.returncode == 0)
# pronouns (second stage of the nominal paradigms, December 25, 2026): what exists and what does not
P_ = T.p; pc = lambda l, g, i: P_[l][g].split('|')[i].split('/') if l in P_ else A_[l][g].split('|')[i].split('/'); A_ = T.a
for l, g, i, want, no in (('ἐγώ', 0, 1, 'μου', 'μοῦ'), ('ἐγώ', 0, 2, 'ἐμοί', 'ἔμοι'), ('σύ', 0, 7, 'ὑμῖν', 'ὑμίν'), ('ἕ', 0, 0, '', 'ἕ'), ('ἕ', 0, 5, 'σφεῖς', ''), ('ἑαυτοῦ', 0, 0, '', 'ἑαυτός'), ('ἑαυτοῦ', 0, 5, '', 'ἑαυτοί'), ('ἐμαυτοῦ', 2, 3, '', 'ἐμαυτό'), ('σεαυτοῦ', 0, 7, 'ὑμῖν αὐτοῖς', 'σεαυτοῖς'),
                          ('ἀλλήλων', 0, 5, '', 'ἄλληλοι'), ('ἀλλήλων', 0, 1, '', 'ἀλλήλου'), ('ἀλλήλων', 2, 8, 'ἄλληλα', 'ἀλλήλα'), ('αὐτός', 2, 3, 'αὐτό', 'αὐτόν'), ('αὐτός', 0, 4, '', 'αὐτέ'), ('οὗτος', 1, 6, 'τούτων', 'ταύτων'), ('οὗτος', 2, 5, 'ταῦτα', 'τοῦτα'), ('ὅδε', 1, 1, 'τῆσδε', 'τήσδε'), ('τοιόσδε', 0, 8, 'τοιούσδε', 'τοίουσδε'),
                          ('τίς', 0, 6, 'τίνων', 'τινῶν'), ('τις', 0, 6, 'τινῶν', 'τίνων'), ('τις', 0, 1, 'του', 'τοῦ'), ('τίς', 0, 1, 'τοῦ', 'του'), ('τις', 2, 5, 'ἄττα', 'ἅττα'), ('ὅστις', 2, 5, 'ἅττα', 'ἄττα'), ('ὅστις', 2, 0, 'ὅ τι', ''), ('ὅστις', 0, 1, 'οὗτινος', 'οὑτινός'), ('ὁστισοῦν', 2, 3, 'ὁτιοῦν', 'ὅτιοῦν'), ('ὅσπερ', 1, 1, 'ἧσπερ', 'ἧςπερ'),
                          ('οὐδείς', 1, 0, 'οὐδεμία', 'οὐδέμια'), ('οὐδείς', 1, 5, '', 'οὐδεμίαι'), ('οὐδείς', 0, 7, 'οὐδέσι', 'οὐδείσι'), ('οὐδείς', 0, 4, '', 'οὐδείς'), ('ἕτερος', 0, 4, '', 'ἕτερε'), ('ἄλλος', 2, 0, 'ἄλλο', 'ἄλλον'), ('οὔτις', 0, 1, 'οὔτινος', 'οὐτινός'), ('δεῖνα', 0, 7, '', 'δεῖσι'), ('δεῖνα', 1, 5, '', 'δεῖνες')):
    x = pc(l, g, i); ok(f'{l} {"mfn"[g]} cell {i}: {x}, expected {want!r}, not {no!r}', (want in x if want else x == ['']) and (not no or no not in x))
for l, g, want in (('ἐγώ', 0, ['νώ', 'νῷν']), ('σύ', 0, ['σφώ', 'σφῷν']), ('οὗτος', 1, ['τούτω', 'τούτοιν']), ('τις', 0, ['τινέ', 'τινοῖν']), ('τίς', 0, ['τίνε', 'τίνοιν']), ('ὅς', 0, ['ὥ', 'οἷν']), ('ἀλλήλων', 0, ['ἀλλήλω', 'ἀλλήλοιν'])): ok(f'dual of {l}: {P_[l][7][g]}', P_[l][7][g].split('|') == want)
for l in ('ἑαυτοῦ', 'ἐμαυτοῦ', 'σεαυτοῦ', 'ἕ', 'σφεῖς', 'νιν', 'μιν', 'δεῖνα'): ok(f'{l} has no dual', len(P_[l]) == 7 or P_[l][7:9] == [0, 0])
ok('οὐδείς, μηδείς: marked as pronouns (no article), but without a dual', all(len(A_[l]) > 7 and not any(x.strip('|') for x in A_[l][7]) for l in ('οὐδείς', 'μηδείς')))
# what is found of each noun form (tools/noun_evidence.py): the same letters in another cell, or of another word, prove nothing. Tables made here, evidence made here; then the real ones
import noun_evidence as ne, collections as co, copy
W_ = ('cards', 'corpus', 'refused', 'other', 'twins', 'given', 'read', 'homonyms', 'dual', 'misread')
def world(cards, corp, **k):
    for x in W_: getattr(ne, x).cache_clear()
    keep = {x: getattr(ne, x) for x in W_}
    ne.cards = lambda: co.defaultdict(co.Counter, {q: co.Counter({(w if len(w) == 3 else (*w, 'a')): 1 for w in v}) for q, v in cards.items()}); ne.corpus = lambda: corp
    ne.dual = lambda: k.get('dual', {}); ne.misread = lambda: k.get('misread', {}); ne.refused = lambda: k.get('no', set()); ne.other = lambda: k.get('names', {}); ne.twins = lambda: k.get('twins', {}); ne.given = lambda: k.get('given', set()); ne.read = lambda: k.get('read', {}); ne.homonyms = lambda: k.get('homonyms', set())
    return keep
def back(keep):
    for x, f in keep.items(): setattr(ne, x, f)
DW = [2, 'δῶρον', 'n', 'δῶρον|δώρου|δώρῳ|δῶρον|δῶρον|δῶρα|δώρων|δώροις|δῶρα|δῶρα', 'a' * 10, 'δώρω|δώροιν', 'aa']; EV_ = lambda *a: {x: [1, 0, ''] for x in a}; AU_ = lambda *a: {x: [0, 1, ''] for x in a}
ON_ = [2, 'λόγος', 'mf', 'ὄνος|||||||||', '-' * 10]; TH_ = [1, '', 'f', 'θάλαττα/θάλασσα|||||||||', '-' * 10]; EF_ = [2, 'λόγος', 'm', 'ἔφοδος|||||||||', '-' * 10]; G9 = 'g' * 9; N9 = '-' * 9; g5 = 'ggggg'; n5 = '-----'
for name, l, v, cards_, corp_, kw, want in (
    ('accusative of a neuter is no nominative and no vocative', 'δῶρον', DW, {}, {'δῶρον': EV_('sna|δῶρον')}, {}, ('gggagggggg', g5, {})),
    ('nominative is no vocative', 'δῶρον', DW, {('δῶρον', 5): [('δῶρα', 'n')]}, {}, {}, ('gggggagggg', g5, {})),
    ('dual: an automatic parse proves none of its cases before reading', 'δῶρον', DW, {}, {'δῶρον': AU_('dng|δώροιν', 'dnn|δώρω', 'dna|δώρω')}, {}, ('gggggggggg', g5, {})),
    ('… the place that was read does, in the case that was read, whatever the parse', 'δῶρον', DW, {}, {'δῶρον': AU_('dng|δώροιν')}, {'dual': {('n', 'δῶρον', 12): [('δώροιν', 'n', 'x 1')]}}, ('gggggggggg', 'ggagg', {})),
    ('… an older confirmation of the form does not let the parse through', 'δῶρον', DW, {}, {'δῶρον': AU_('dnn|δώρω')}, {'read': {('δῶρον', 10, 'δώρω'): ''}}, ('gggggggggg', g5, {})),
    ('… of this very noun and gender', 'δῶρον', DW, {}, {}, {'dual': {('a', 'δῶρον', 12): [('δώροιν', 'n', 'x 1')], ('n', 'δῶρον', 11): [('δώροιν', 'm', 'x 1')], ('n', 'δῶρον', 10): [('δώροιν', 'n', 'x 1')]}}, ('gggggggggg', g5, {})),
    ('dual: a hand annotation counts, unless its word was read as another case', 'δῶρον', DW, {}, {'δῶρον': EV_('dng|δώροιν', 'dnd|δώροιν')}, {'misread': {('n', 'δῶρον', 'dnd|δώροιν'): 1}}, ('gggggggggg', 'gaggg', {})),
    ('… of two hand annotations the right one stays', 'δῶρον', DW, {}, {'δῶρον': {'dnd|δώροιν': [2, 3, 'x']}}, {'misread': {('n', 'δῶρον', 'dnd|δώροιν'): 1}}, ('gggggggggg', 'ggagg', {})),
    ('… a refusal of the whole form does not take the right one with it', 'δῶρον', DW, {}, {'δῶρον': EV_('dnd|δώροιν')}, {'no': {('δῶρον', 12, 'δώροιν')}}, ('gggggggggg', 'ggagg', {})),
    ('dual: genitive is no dative', 'δῶρον', DW, {}, {'δῶρον': EV_('dng|δώροιν')}, {}, ('gggggggggg', 'gaggg', {})),
    ('another lemma', 'δῶρον', DW, {}, {'δωρεά': EV_('sna|δῶρον')}, {}, ('gggggggggg', g5, {})),
    ('another gender', 'δῶρον', DW, {('δῶρον', 0): [('δῶρον', 'm')]}, {'δῶρον': EV_('sma|δῶρον')}, {}, ('gggggggggg', g5, {})),
    ('another accent, another breathing', 'δῶρον', DW, {('δῶρον', 0): [('δώρον', 'n')]}, {}, {}, ('gggggggggg', g5, {})),
    ('grave and the second accent before an enclitic are the same form', 'δῶρον', DW, {('δῶρον', 0): [('δῶρόν', 'n')]}, {}, {}, ('a' + G9, g5, {})),
    ('a card with the capital of a sentence', 'δῶρον', DW, {('δῶρον', 0): [('Δῶρον', 'n')]}, {}, {}, ('a' + G9, g5, {})),
    ('GLAUx: a capital is a name (Ἱππεύς of Samos, Αἰθήρ a dog)', 'δῶρον', DW, {}, {'δῶρον': EV_('snn|Δῶρον')}, {}, ('gggggggggg', g5, {})),
    ('a common noun proves no name', 'Λέων', [3, '', 'm', 'Λέων|||||||||', '-' * 10], {('Λέων', 0): [('λέων', 'm')]}, {'Λέων': EV_('smn|λέων'), 'λέων': EV_('smn|λέων')}, {}, ('g' + N9, n5, {})),
    ('a name proves no common noun', 'λέων', [3, '', 'm', 'λέων|||||||||', '-' * 10], {('Λέων', 0): [('Λέων', 'm')]}, {'Λέων': EV_('smn|Λέων')}, {}, ('g' + N9, n5, {})),
    ('an elided form proves none', 'δῶρον', DW, {('δῶρον', 5): [('δῶρ’', 'n')]}, {}, {}, ('gggggggggg', g5, {})),
    ('refused after reading', 'δῶρον', DW, {}, {'δῶρον': EV_('sna|δῶρον')}, {'no': {('δῶρον', 3, 'δῶρον')}}, ('gggggggggg', g5, {})),
    ('the parse of a program alone', 'δῶρον', DW, {}, {'δῶρον': AU_('sna|δῶρον')}, {}, ('gggugggggg', g5, {})),
    ('the parse of a program, read in its sentence', 'δῶρον', DW, {}, {'δῶρον': AU_('sna|δῶρον')}, {'read': {('δῶρον', 3, 'δῶρον'): ''}}, ('gggagggggg', g5, {})),
    ('only in a study book', 'δῶρον', DW, {('δῶρον', 0): [('δῶρον', 'n', 's')]}, {}, {}, ('s' + G9, g5, {})),
    ('a study book and the parse of a program: an ancient text', 'δῶρον', DW, {('δῶρον', 0): [('δῶρον', 'n', 's')]}, {'δῶρον': AU_('snn|δῶρον')}, {}, ('u' + G9, g5, {})),
    ('one of two forms in a cell', 'θάλασσα', TH_, {('θάλασσα', 0): [('θάλασσα', 'f')]}, {}, {}, ('p' + N9, n5, {'0': 'ga'})),
    ('two forms, one ancient, one of a study book', 'θάλασσα', TH_, {('θάλασσα', 0): [('θάλασσα', 'f', 's'), ('θάλαττα', 'f')]}, {}, {}, ('p' + N9, n5, {'0': 'as'})),
    ('both forms of a cell', 'θάλασσα', TH_, {('θάλασσα', 0): [('θάλασσα', 'f'), ('θάλαττα', 'f')]}, {}, {}, ('a' + N9, n5, {})),
    ('two forms, a dictionary has one of them', 'θάλασσα', TH_, {}, {}, {'given': {('θάλασσα', 0, 'θάλασσα')}}, ('p' + N9, n5, {'0': 'gd'})),
    ('two forms, one found, the other in a dictionary', 'θάλασσα', TH_, {('θάλασσα', 0): [('θάλαττα', 'f')]}, {}, {'given': {('θάλασσα', 0, 'θάλασσα')}}, ('p' + N9, n5, {'0': 'ad'})),
    ('two genders: found as a feminine only', 'ὄνος', ON_, {('ὄνος', 0): [('ὄνος', 'f')]}, {}, {}, ('p' + N9, n5, {'0': 'gag'})),
    ('two genders: found in both', 'ὄνος', ON_, {('ὄνος', 0): [('ὄνος', 'f'), ('ὄνος', 'm')]}, {}, {}, ('a' + N9, n5, {})),
    ('two genders: the source does not tell the gender', 'ὄνος', ON_, {('ὄνος', 0): [('ὄνος', '-')]}, {}, {}, ('p' + N9, n5, {'0': 'gga'})),
    ('two genders: masculine, and once untold: the feminine is not proved', 'ὄνος', ON_, {('ὄνος', 0): [('ὄνος', '-'), ('ὄνος', 'm')]}, {}, {}, ('p' + N9, n5, {'0': 'aga'})),
    ('two genders: each with its own kind of evidence', 'ὄνος', ON_, {('ὄνος', 0): [('ὄνος', 'f', 's')]}, {'ὄνος': AU_('smn|ὄνος')}, {}, ('p' + N9, n5, {'0': 'usg'})),
    ('two genders: read, the sentence shows another gender than the tag', 'ὄνος', ON_, {}, {'ὄνος': AU_('smn|ὄνος')}, {'read': {('ὄνος', 0, 'ὄνος'): 'f'}}, ('p' + N9, n5, {'0': 'gag'})),
    ('two genders: read, the sentence shows none', 'ὄνος', ON_, {}, {'ὄνος': AU_('smn|ὄνος')}, {'read': {('ὄνος', 0, 'ὄνος'): '-'}}, ('p' + N9, n5, {'0': 'gga'})),
    ('homonyms of one gender: a corpus that does not part them proves neither', 'ἔφοδος²', EF_, {}, {'ἔφοδος': EV_('smn|ἔφοδος')}, {'twins': {'ἔφοδος²': {'m'}}}, ('g' + N9, n5, {})),
    ('homonyms of two genders: each has its own', 'ἔφοδος²', EF_, {}, {'ἔφοδος': EV_('smn|ἔφοδος')}, {'twins': {'ἔφοδος²': {'f'}}}, ('a' + N9, n5, {})),
    ('a homonym in LSJ, no index on the site: GLAUx proves nothing before the meaning is read', 'κόρος', [2, 'λόγος', 'm', 'κόρος|||||||||', '-' * 10], {}, {'κόρος': EV_('smn|κόρος')}, {'homonyms': {'κόρος'}}, ('g' + N9, n5, {})),
    ('the same, read in its sentence', 'κόρος', [2, 'λόγος', 'm', 'κόρος|||||||||', '-' * 10], {}, {'κόρος': EV_('smn|κόρος')}, {'homonyms': {'κόρος'}, 'read': {('κόρος', 0, 'κόρος'): ''}}, ('a' + N9, n5, {})),
    ('a plural of another gender: σῖτα', 'σῖτος', [2, 'λόγος', 'm', '|||||σῖτα||||', '-' * 10], {('σῖτος', 5): [('σῖτα', 'n')]}, {}, {}, ('-----a----', n5, {})),
    ('movable ν in the dative plural', 'φύλαξ', [3, '-κ-', 'm', '|||||||φύλαξι||', '-' * 10], {('φύλαξ', 7): [('φύλαξιν', 'm')]}, {}, {}, ('-------a--', n5, {})),
    ('movable ν after an accented -σί, Anab. 5.7.26 κυσὶν', 'κύων', [3, '', 'm', '|||||||κυσί||', '-' * 10], {('κύων', 7): [('κυσὶν', 'm')]}, {}, {}, ('-------a--', n5, {})),
    ('the same in GLAUx', 'νύξ', [3, '-κτ-', 'f', '|||||||νυξί||', '-' * 10], {}, {'νύξ': AU_('pfd|νυξίν')}, {}, ('-------u--', n5, {})),
    ('the same after ψ', 'γύψ', [3, '-π-', 'm', '|||||||γυψί||', '-' * 10], {('γύψ', 7): [('γυψίν', 'm')]}, {}, {}, ('-------a--', n5, {})),
    ('movable ν does not excuse another accent', 'κύων', [3, '', 'm', '|||||||κυσί||', '-' * 10], {('κύων', 7): [('κύσιν', 'm')]}, {'κύων': AU_('pmd|κῦσιν')}, {}, ('-------g--', n5, {})),
    ('movable ν does not excuse another breathing', 'ὗς', [3, '', 'm', '|||||||ὑσί||', '-' * 10], {('ὗς', 7): [('ὐσίν', 'm')]}, {}, {}, ('-------g--', n5, {})),
    ('movable ν, another lemma', 'κύων', [3, '', 'm', '|||||||κυσί||', '-' * 10], {('κύω', 7): [('κυσίν', 'm')]}, {'κύος': AU_('pmd|κυσίν')}, {}, ('-------g--', n5, {})),
    ('movable ν, another case or number', 'κύων', [3, '', 'm', '|||||||κυσί||', '-' * 10], {('κύων', 8): [('κυσίν', 'm')], ('κύων', 2): [('κυσίν', 'm')]}, {'κύων': AU_('smd|κυσίν', 'pma|κυσίν')}, {}, ('-------g--', n5, {})),
    ('movable ν, another gender', 'κύων', [3, '', 'mf', '|||||||κυσί||', '-' * 10], {('κύων', 7): [('κυσὶν', 'f')]}, {}, {}, ('-------p--', n5, {'7': 'gag'})),
    ('ν after a dative singular in -ί is no movable ν', 'κύων', [3, '', 'm', '||κυνί|||||||', '-' * 10], {('κύων', 2): [('κυνίν', 'm')]}, {}, {}, ('--g-------', n5, {})),
    ('ν after another ending of the dative plural is no movable ν', 'λόγος', [2, 'λόγος', 'm', '|||||||λόγοι||', '-' * 10], {('λόγος', 7): [('λόγοιν', 'm')]}, {}, {}, ('-------g--', n5, {})),
    ('movable ν nowhere else', 'πόλις', [3, '', 'f', '||||πόλι|||||', '-' * 10], {('πόλις', 4): [('πόλιν', 'f')]}, {}, {}, ('----g-----', n5, {})),
    ('given by a dictionary, found in no text', 'ὤψ', [3, '', 'f', 'ὤψ|||||||||', '-' * 10], {}, {}, {'given': {('ὤψ', 0, 'ὤψ')}}, ('d' + N9, n5, {})),
    ('the dictionary has another form of the cell', 'ὤψ', [3, '', 'f', 'ὤψ|||||||||', '-' * 10], {}, {}, {'given': {('ὤψ', 0, 'ὄψ')}}, ('g' + N9, n5, {}))):
    k_ = world(cards_, corp_, **kw)
    try: g_ = ne.marks(l, v)
    except Exception as x_: g_ = repr(x_)
    finally: back(k_)
    ok(f'evidence, {name}: {g_}, expected {want}', g_ == want)
for t_, want in (('', 1), ('τέλος. ', 1), ('ἔφη· «', 1), ('τί; ', 1), ('καὶ τῷ ', 0), ('τὸν ἀκόλουθον, ', 0)): ok(f'a capital after {t_!r} is that of a sentence: {want}', ne.starts(t_) == bool(want))
kinds_ = co.Counter(w[2] for v in ne.cards().values() for w in v); ok(f'cards of ancient texts and of study books are told apart: {dict(kinds_)}', kinds_['a'] > 9000 and kinds_['s'] > 3000)
ok('Yanzina: a phrase compared with an open edition is an ancient text, one marked ⚠ is not', ne.compared('yanzina', '2', 1) and not ne.compared('yanzina', *ne.unchecked_phrases()[0]) and not ne.compared('rouse', '1', 1))
# the adjectives (tools/adj_evidence.py): gender, degree, the dual by case, forms of one cell, nouns of the same letters
import adj_evidence as ae, re
AW_ = ('dual', 'misread', 'cards', 'corpus', 'refused', 'other', 'given', 'read', 'homonyms', 'own_noun', 'degree', 'noun_forms', 'degree_tags')
def aworld(cards, corp, **k):
    for x in AW_: getattr(ae, x).cache_clear()
    keep = {x: getattr(ae, x) for x in AW_}; ae.cards = lambda: co.defaultdict(co.Counter, {q: co.Counter({(*w, *('', False, 'a')[len(w) - 2:]): 1 for w in v}) for q, v in cards.items()}); ae.corpus = lambda: corp
    for x, d in (('refused', set()), ('other', {}), ('given', set()), ('read', {}), ('homonyms', set()), ('own_noun', set()), ('degree', {}), ('noun_forms', set()), ('degree_tags', set())): setattr(ae, x, lambda x=x, d=d: k.get(x, d))
    ae.dual = lambda: k.get('dual', {}); ae.misread = lambda: k.get('misread', {})
    return keep
def adj_(m, f, n, kind=0, dual=0): return [x + '|' * (9 - x.count('|')) for x in (m, f, n)] + ['-' * 10] * 3 + [kind] + ([dual, 0] if dual else [])
g9 = 'g' + N9; a9 = 'a' + N9; e9 = '-' * 10; S3 = adj_('σοφός', 'σοφή', 'σοφόν'); S2 = adj_('ἄδικος', 'ἄδικος', 'ἄδικον', 1); SV = adj_('|||σοφόν', '', 'σοφόν|||σοφόν'); DU = adj_('σοφός', '', '', 0, ['σοφώ|σοφοῖν', '|', 'σοφώ|σοφοῖν']); TT2 = adj_('ἄρρην/ἄρσην', 'ἄρρην/ἄρσην', '', 1)
for name, l, v, cards_, corp_, kw, want in (
    ('its own cell', 'σοφός', S3, {('σοφός', 0): [('σοφός', 'm')]}, {}, {}, [a9, g9, g9]),
    ('two endings: the masculine proves no feminine', 'ἄδικος', S2, {('ἄδικος', 0): [('ἄδικος', 'm')]}, {}, {}, [a9, g9, g9]),
    ('two endings: the feminine proves no masculine', 'ἄδικος', S2, {}, {'ἄδικος': AU_('sfn|ἄδικος')}, {}, [g9, 'u' + N9, g9]),
    ('two endings: each with its own evidence', 'ἄδικος', S2, {('ἄδικος', 0): [('ἄδικος', 'm', '', False, 's')]}, {'ἄδικος': EV_('sfn|ἄδικος')}, {}, ['s' + N9, a9, g9]),
    ('the gender not told proves none', 'ἄδικος', S2, {('ἄδικος', 0): [('ἄδικος', '-')]}, {}, {}, [g9, g9, g9, {'c0': {'ἄδικος': 'a'}}]),
    ('the gender not told, the masculine proved: the feminine is not', 'ἄδικος', S2, {('ἄδικος', 0): [('ἄδικος', '-'), ('ἄδικος', 'm')]}, {}, {}, [a9, g9, g9, {'c0': {'ἄδικος': 'a'}}]),
    ('the masculine accusative proves no neuter', 'σοφός', SV, {('σοφός', 3): [('σοφόν', 'm')]}, {}, {}, ['---a------', e9, 'g--g------']),
    ('the neuter accusative proves no nominative', 'σοφός', SV, {}, {'σοφός': EV_('sna|σοφόν')}, {}, ['---g------', e9, 'g--a------']),
    ('a comparative proves no positive', 'σοφός', S3, {('σοφός', 0): [('σοφός', 'm', 'c')]}, {'σοφός': EV_('smnc|σοφός', 'smns|σοφός')}, {}, [g9, g9, g9]),
    ('a table of a comparative', 'πρότερος', adj_('πρότερος', '', ''), {('πρότερος', 0): [('πρότερος', 'm', 'c')]}, {}, {'degree': {'πρότερος': 'c'}}, [a9, e9, e9]),
    ('a superlative proves no comparative', 'πρότερος', adj_('πρότερος', '', ''), {('πρότερος', 0): [('πρότερος', 'm', 's')]}, {'πρότερος': EV_('smns|πρότερος')}, {'degree': {'πρότερος': 'c'}}, [g9, e9, e9]),
    ('a comparative proves no superlative: GLAUx has πρῶτος under πρότερος', 'πρῶτος', adj_('πρῶτος', '', ''), {('πρῶτος', 0): [('πρῶτος', 'm', 'c')]}, {'πρότερος': EV_('smnc|πρῶτος')}, {'degree': {'πρῶτος': 's'}, 'other': {'πρῶτος': ['πρότερος']}}, [g9, e9, e9]),
    ('… unless the tag is named as wrong, with its ground', 'πρῶτος', adj_('πρῶτος', '', ''), {}, {'πρότερος': EV_('smnc|πρῶτος')}, {'degree': {'πρῶτος': 's'}, 'other': {'πρῶτος': ['πρότερος']}, 'degree_tags': {('πρῶτος', 'πρότερος', 'c')}}, [a9, e9, e9]),
    ('… and that for this tag only', 'πρῶτος', adj_('πρῶτος', '', ''), {}, {'πρότερος': EV_('smn|πρῶτος')}, {'degree': {'πρῶτος': 's'}, 'other': {'πρῶτος': ['πρότερος']}, 'degree_tags': {('πρῶτος', 'πρότερος', 'c')}}, [g9, e9, e9]),
    ('no tag under the lemma of the table itself: nobody wrote the degree down', 'πρῶτος', adj_('πρῶτος', '', ''), {}, {'πρῶτος': AU_('smn|πρῶτος')}, {'degree': {'πρῶτος': 's'}}, ['u' + N9, e9, e9]),
    ('no tag under the positive proves no superlative', 'κράτιστος', adj_('κράτιστος', '', ''), {}, {'κρατύς': EV_('smn|κράτιστος')}, {'degree': {'κράτιστος': 's'}, 'other': {'κράτιστος': ['κρατύς']}}, [g9, e9, e9]),
    ('the superlative under its positive', 'κράτιστος', adj_('κράτιστος', '', ''), {}, {'κρατύς': EV_('smns|κράτιστος')}, {'degree': {'κράτιστος': 's'}, 'other': {'κράτιστος': ['κρατύς']}}, [a9, e9, e9]),
    ('reading a sentence does not change the degree', 'σοφός', S3, {}, {'σοφός': AU_('smnc|σοφός')}, {'read': {('σοφός', 'm0', 'σοφός'): ''}}, [g9, g9, g9]),
    ('used as a noun it is still the adjective', 'σοφός', S3, {}, {'σοφός': AU_('smn+|σοφός')}, {}, ['u' + N9, g9, g9]),
    ('… but not where the site has a noun of its own', 'φιλόσοφος', adj_('φιλόσοφος', '', ''), {('φιλόσοφος', 0): [('φιλόσοφος', 'm', '', True, 'a')]}, {'φιλόσοφος': EV_('smn+|φιλόσοφος')}, {'own_noun': {'φιλόσοφος'}}, [g9, e9, e9]),
    ('… unless the sentence was read and has the adjective', 'φιλόσοφος', adj_('φιλόσοφος', '', ''), {}, {'φιλόσοφος': AU_('smn+|φιλόσοφος')}, {'own_noun': {'φιλόσοφος'}, 'read': {('φιλόσοφος', 'm0', 'φιλόσοφος'): ''}}, [a9, e9, e9]),
    ('dual: an automatic parse proves none of its cases before reading', 'σοφός', DU, {}, {'σοφός': AU_('dmg|σοφοῖν', 'dma|σοφώ')}, {}, [g9, e9, e9, [g5, n5, g5]]),
    ('… an older confirmation of the form does not let the parse through', 'σοφός', DU, {}, {'σοφός': AU_('dma|σοφώ')}, {'read': {('σοφός', 'm13', 'σοφώ'): ''}}, [g9, e9, e9, [g5, n5, g5]]),
    ('… the place that was read does, in its case and gender only', 'σοφός', DU, {}, {'σοφός': AU_('dmg|σοφοῖν')}, {'dual': {('a', 'σοφός', 12): [('σοφοῖν', 'n', 'x 1')], ('a', 'σοφός', 13): [('σοφώ', 'm', 'x 1')]}}, [g9, e9, e9, ['gggag', n5, 'ggagg']]),
    ('dual: a hand annotation read as another case proves nothing, not through an old confirmation either', 'σοφός', DU, {}, {'σοφός': EV_('dmd|σοφοῖν')}, {'misread': {('a', 'σοφός', 'dmd|σοφοῖν'): 1}, 'read': {('σοφός', 'm12', 'σοφοῖν'): ''}}, [g9, e9, e9, [g5, n5, g5]]),
    ('… of two the right one stays', 'σοφός', DU, {}, {'σοφός': {'dmd|σοφοῖν': [2, 0, 'x']}}, {'misread': {('a', 'σοφός', 'dmd|σοφοῖν'): 1}}, [g9, e9, e9, ['ggagg', n5, g5]]),
    ('dual: each case for itself', 'σοφός', DU, {('σοφός', 11): [('σοφοῖν', 'm')]}, {'σοφός': EV_('dna|σοφώ')}, {}, ['g' + N9, e9, e9, ['gaggg', n5, 'gggag']]),
    ('two forms of a cell', 'ἄρρην', TT2, {('ἄρρην', 0): [('ἄρρην', 'm')]}, {'ἄρρην': AU_('smn|ἄρσην')}, {}, ['p' + N9, g9, e9, {'m0': 'au'}]),
    ('a dictionary gives one of two forms, for one gender', 'ἄρρην', TT2, {}, {}, {'given': {('ἄρρην', 'm0', 'ἄρσην')}}, ['p' + N9, g9, e9, {'m0': 'gd'}]),
    ('a homonym in LSJ before its meaning is read', 'ἄπειρος', adj_('ἄπειρος', '', ''), {}, {'ἄπειρος': EV_('smn|ἄπειρος')}, {'homonyms': {'ἄπειρος'}}, [g9, e9, e9]),
    ('the same, read', 'ἄπειρος', adj_('ἄπειρος', '', ''), {}, {'ἄπειρος': EV_('smn|ἄπειρος')}, {'homonyms': {'ἄπειρος'}, 'read': {('ἄπειρος', 'm0', 'ἄπειρος'): ''}}, [a9, e9, e9]),
    ('read, the sentence does not show the gender', 'σοφός', adj_('|σοφοῦ', '', '|σοφοῦ'), {}, {'σοφός': AU_('smg|σοφοῦ')}, {'read': {('σοφός', 'm1', 'σοφοῦ'): '-'}}, ['-g--------', e9, '-g--------', {'c1': {'σοφοῦ': 'a'}}]),
    ('a noun of the site has the same form in the same cell: Βυζάντιον, the city', 'Βυζάντιος', adj_('', '', 'Βυζάντιον'), {}, {'Βυζάντιος': EV_('snn|Βυζάντιον')}, {'noun_forms': {('n', 0, 'Βυζάντιον')}}, [e9, e9, g9]),
    ('the same, read and found to be the adjective', 'Βυζάντιος', adj_('', '', 'Βυζάντιον'), {}, {'Βυζάντιος': EV_('snn|Βυζάντιον')}, {'noun_forms': {('n', 0, 'Βυζάντιον')}, 'read': {('Βυζάντιος', 'n0', 'Βυζάντιον'): ''}}, [e9, e9, a9]),
    ('a noun of another gender does no harm', 'Βυζάντιος', adj_('', '', 'Βυζάντιον'), {}, {'Βυζάντιος': EV_('snn|Βυζάντιον')}, {'noun_forms': {('m', 0, 'Βυζάντιον')}}, [e9, e9, a9]),
    ('checked without a gender, by a program with one', 'ἄδικος', S2, {('ἄδικος', 0): [('ἄδικος', '-')]}, {'ἄδικος': AU_('smn|ἄδικος')}, {}, ['u' + N9, g9, g9, {'c0': {'ἄδικος': 'a'}}]),
    ('refused after reading', 'σοφός', S3, {}, {'σοφός': EV_('smn|σοφός')}, {'refused': {('σοφός', 'm0', 'σοφός')}}, [g9, g9, g9]),
    ('crasis, elision, a dialect form, another accent', 'σοφός', adj_('', '', '|||||σοφά'), {('σοφός', 5): [('τἀσοφά', 'n'), ('σόφ’', 'n'), ('σόφα', 'n')]}, {'σοφός': EV_('pnn|σοφὰς')}, {}, [e9, e9, '-----g----']),
    ('movable ν after an accented ending', 'πᾶς', adj_('|||||||πᾶσι', '', '|||||||πᾶσι'), {('πᾶς', 7): [('πᾶσιν', 'm')]}, {'πᾶς': AU_('pnd|πᾶσίν')}, {}, ['-------a--', e9, '-------u--']),
    ('ν after another ending is no movable ν', 'σοφός', adj_('||||σοφέ', '', ''), {('σοφός', 4): [('σοφέν', 'm')]}, {}, {}, ['----g-----', e9, e9]),
    ('a name proves no common adjective, a common one no name', 'μέλας', adj_('μέλας', '', ''), {('Μέλας', 0): [('Μέλας', 'm')]}, {'μέλας': EV_('smn|Μέλας'), 'Μέλας': EV_('smn|Μέλας')}, {}, [g9, e9, e9]),
    ('δύο has no genders: any source counts', 'δύο', adj_('', '', '', 2, ['δύο|δυοῖν'] * 3), {('δύο', 10): [('δύο', '-')], ('δύο', 11): [('δυοῖν', 'f')]}, {}, {}, [e9, e9, e9, ['aaggg'] * 3])):
    k_ = aworld(cards_, corp_, **kw)
    try: q_ = ae.entry(l, v); g_ = [*q_[3:6], *[x for x in q_[7:] if x and x != v[7 if len(v) > 7 else 0]]]
    except Exception as x_: g_ = repr(x_)
    finally:
        for x, f in k_.items(): setattr(ae, x, f)
    ok(f'adjective, {name}: {g_}, expected {want}', g_ == want and q_[:3] == v[:3])
r = subprocess.run([sys.executable, os.path.join(ne.R, 'tools', 'adj_evidence.py'), '--check'], capture_output=True, text=True); ok('every mark of data/adjs.json is the one the evidence gives (adj_evidence.py --check): ' + r.stdout[-300:], r.returncode == 0)
rea_ = json.load(open(os.path.join(ne.R, 'data', 'adjs.json'), encoding='utf8'))
for l, row, at in (('ἀγαθός', 3, 0), ('φιλόφρων', 3, 0), ('ἄδικος', 4, 1), ('σοφός', 5, 6)):      # a mark set wrong by hand, or brought back by an old program, is found
    v = copy.deepcopy(rea_[l]); was = v[row][at]; v[row] = v[row][:at] + ('g' if was != 'g' else 'a') + v[row][at + 1:]; ok(f'{l}, row {row}, cell {at}: {was} set wrong is noticed', ae.entry(l, v) != v and ae.entry(l, v) == rea_[l])
ok('adjectives: a dictionary is named only for forms found in no text', [r[:3] for r in ne.ROW('adj_dict_forms.tsv') if any(e[1] in ('*', r[1][0]) for e in ae.found(r[0], int(r[1][1:]), r[2], rea_[r[0]][6]))] == [])
ok('adjectives: no evidence read or refused without place and reader or ground', all(len(x) >= 6 and re.fullmatch(r'[mfn]\d+', x[1]) and x[3].strip() and x[4].strip() for f in ('read', 'fixes') for x in ne.ROW(f'adj_evidence_{f}.tsv')) and not {tuple(x[:3]) for x in ne.ROW('adj_evidence_read.tsv')} & {tuple(x[:3]) for x in ne.ROW('adj_evidence_fixes.tsv')})
r = subprocess.run([sys.executable, os.path.join(ne.R, 'tools', 'noun_evidence.py'), '--check'], capture_output=True, text=True); ok('every mark of data/nouns.json is the one the evidence gives (noun_evidence.py --check): ' + r.stdout[-300:], r.returncode == 0)
real = json.load(open(os.path.join(ne.R, 'data', 'nouns.json'), encoding='utf8'))
for l, at, wrong in (('λόγος', 0, 'g'), ('δαίμων', 9, 'a'), ('θάλασσα', 4, 'a'), ('ὄνος', 0, 'a'), ('παῖς', 9, 'a')):      # a mark set wrong by hand, or brought back by an old program, is found
    v = copy.deepcopy(real[l]); was = v[4][at]; v[4] = v[4][:at] + wrong + v[4][at + 1:]; ok(f'{l}, cell {at}: {was} set to {wrong} is noticed', was != wrong and ne.entry(l, v) != v and ne.entry(l, v) == real[l])
old = [*real['λόγος'][:4], 'a' * 10, real['λόγος'][5], 'aa']; ok('an entry in the old form (one mark for two cases of the dual) is brought to the rule', ne.entry('λόγος', old) == real['λόγος'])
ok('no refused evidence without place and ground', all(len(x) >= 6 and x[3].strip() and x[4].strip() for x in ne.ROW('noun_evidence_fixes.tsv')))
ok('a reading for a noun of two genders says which gender the sentence shows', [r[:3] for r in ne.ROW('noun_evidence_read.tsv') if real[r[0]][2] == 'mf' and (len(r) < 7 or r[6] not in ('m', 'f', '-'))] == [])
wd_ = {}
for r in ne.ROW('noun_quotations.tsv') + ne.ROW('noun_capitals.tsv'): wd_.setdefault(r[0], json.load(open(os.path.join(ne.R, 'data', r[0] + '.json'), encoding='utf8'))['W'])
ok('the numbered words of the quotations and capitals are those of the texts', [r[:3] for r in ne.ROW('noun_quotations.tsv') + ne.ROW('noun_capitals.tsv') if wd_[r[0]][int(r[1]) - 1][0] != r[2]] == [])
ok("every reading that confirms a form names its place and its reader", all(len(x) >= 6 and x[3].strip() and "AI" in x[4] for x in ne.ROW("noun_evidence_read.tsv")))
# the pronouns (tools/pron_evidence.py): common gender, enclitic and accented forms, two words, crasis, elision
import pron_evidence as pe
PW_ = ('dual', 'misread', 'cards', 'corpus', 'refused', 'other', 'given', 'read', 'homonyms')
def pworld(cards, corp, **k):
    for x in PW_: getattr(pe, x).cache_clear()
    keep = {x: getattr(pe, x) for x in PW_}; pe.cards = lambda: co.defaultdict(co.Counter, {q: co.Counter({(*w, *('a',)[len(w) - 2:]): 1 for w in v}) for q, v in cards.items()}); pe.corpus = lambda: corp
    for x, d in (('refused', set()), ('other', {}), ('given', set()), ('read', {}), ('homonyms', set())): setattr(pe, x, lambda x=x, d=d: k.get(x, d))
    pe.dual = lambda: k.get('dual', {}); pe.misread = lambda: k.get('misread', {})
    return keep
OU3 = adj_('|τούτου', '|ταύτης', '|τούτου'); TIS = adj_('τις|τινός', '', 'τι|τινός', 1); SU = adj_('|σοῦ/σου|σοί/σοι', '', '', 2); g2 = '-g--------'; a2 = '-a--------'; RE_ = adj_('||||||ἡμῶν αὐτῶν', '||||||ἡμῶν αὐτῶν', '')
for name, l, v, cards_, corp_, kw, want in (
    ('the masculine genitive proves no neuter', 'οὗτος', OU3, {('οὗτος', 1): [('τούτου', 'm')]}, {}, {}, [a2, g2, g2]),
    ('three genders: a source without a gender proves none', 'οὗτος', OU3, {('οὗτος', 1): [('τούτου', '-')]}, {}, {}, [g2, g2, g2, {'c1': {'τούτου': 'a'}}]),
    ('τις: the common gender fills the one column of m. and f.', 'τις', TIS, {('τις', 0): [('τις', '-')]}, {}, {}, ['ag--------', e9, 'gg--------']),
    ('τις: the neuter does not', 'τις', TIS, {('τις', 1): [('τινός', 'n')]}, {}, {}, ['gg--------', e9, 'ga--------']),
    ('an enclitic without its accent', 'τις', TIS, {}, {'τις': EV_('scg|τινος')}, {}, ['ga--------', e9, 'gg--------']),
    ('… and with the accent of the next enclitic', 'τις', TIS, {}, {'τις': AU_('scn|τίς')}, {}, ['ug--------', e9, 'gg--------']),
    ('σου proves no σοῦ', 'σύ', SU, {('σύ', 1): [('σου', '-')]}, {}, {}, ['-pg-------', e9, e9, {'m1': 'ga'}]),
    ('σοῦ proves no σου', 'σύ', SU, {('σύ', 1): [('σοῦ', '-')]}, {'σύ': AU_('scd|σοί')}, {}, ['-pp-------', e9, e9, {'m1': 'ag', 'm2': 'ug'}]),
    ('no accent is excused where the pronoun is no enclitic', 'οὗτος', OU3, {('οὗτος', 1): [('τουτου', 'm')]}, {}, {}, [g2, g2, g2]),
    ('crasis, elision, deictic -ί, -γε', 'ἐγώ', adj_('ἐγώ||ἐμοί/μοι|ἐμέ/με', '', '', 2), {('ἐγώ', 2): [('κἀμοί', '-'), ('ἔμοιγε', '-')], ('ἐγώ', 3): [('μ’', '-'), ('ἔμ’', '-')], ('ἐγώ', 0): [('ἐγᾦμαι', '-'), ('ἔγωγε', '-')]}, {}, {}, ['g-gg------', e9, e9]),
    ('two words: the parts prove no reflexive', 'ἐμαυτοῦ', RE_, {('ἐγώ', 6): [('ἡμῶν', '-')], ('αὐτός', 6): [('αὐτῶν', 'm')]}, {}, {}, ['------g---', '------g---', e9]),
    ('two words, read and reflexive, in this gender only', 'ἐμαυτοῦ', RE_, {}, {}, {'read': {('ἐμαυτοῦ', 'm6', 'ἡμῶν αὐτῶν'): 'x'}}, ['------a---', '------g---', e9]),
    ('ὅ τι in two words', 'ὅστις', adj_('', '', 'ὅ τι/ὅτι'), {('ὅστις', 0): [('ὅ τι', 'n')]}, {}, {}, [e9, e9, 'p' + N9, {'n0': 'ag'}]),
    ('… ὅ alone under the lemma ὅστις proves nothing', 'ὅστις', adj_('', '', 'ὅ τι/ὅτι'), {('ὅστις', 0): [('ὅ', 'n'), ('τι', 'n')]}, {'ὅστις': EV_('snn|ὅ')}, {}, [e9, e9, g9]),
    ('an unread card proves no case of the dual', 'οὗτος', adj_('', '', '', 0, ['τούτω|τούτοιν', '|', '|']), {('οὗτος', 12): [('τούτοιν', 'm', 'u')], ('οὗτος', 10): [('τούτω', 'm', 'u')]}, {}, {}, [e9, e9, e9, [g5, n5, n5]]),
    ('… a card that was read does', 'οὗτος', adj_('', '', '', 0, ['τούτω|τούτοιν', '|', '|']), {('οὗτος', 12): [('τούτοιν', 'm', 'a')]}, {}, {}, [e9, e9, e9, ['ggagg', n5, n5]]),
    ('… and in one', 'ὅστις', adj_('', '', 'ὅ τι/ὅτι'), {}, {'ὅστις': EV_('snn|ὅτι')}, {}, [e9, e9, 'p' + N9, {'n0': 'ga'}]),
    ('the relative ὅς beside its homonym', 'ὅς', adj_('ὅς', '', ''), {}, {'ὅς': EV_('smn|ὅς')}, {'homonyms': {'ὅς'}}, [g9, e9, e9]),
    ('an automatic parse proves no case of the dual', 'οὗτος', adj_('', '', '', 0, ['τούτω|τούτοιν', '|', '|']), {}, {'οὗτος': AU_('dmd|τούτοιν', 'dmn|τούτω')}, {}, [e9, e9, e9, [g5, n5, n5]]),
    ('… the sentence that was read does', 'οὗτος', adj_('', '', '', 0, ['τούτω|τούτοιν', '|', '|']), {}, {'οὗτος': AU_('dmd|τούτοιν')}, {'dual': {('p', 'οὗτος', 11): [('τούτοιν', 'm', 'x 1')]}}, [e9, e9, e9, ['gaggg', n5, n5]]),
    ('… an old confirmation of the form does not', 'οὗτος', adj_('', '', '', 0, ['τούτω|τούτοιν', '|', '|']), {}, {'οὗτος': AU_('dmd|τούτοιν')}, {'read': {('οὗτος', 'm12', 'τούτοιν'): 'x'}}, [e9, e9, e9, [g5, n5, n5]]),
    ('… a hand annotation read as another case does not', 'οὗτος', adj_('', '', '', 0, ['τούτω|τούτοιν', '|', '|']), {}, {'οὗτος': EV_('dmd|τούτοιν')}, {'misread': {('a', 'οὗτος', 'dmd|τούτοιν'): 1}}, [e9, e9, e9, [g5, n5, n5]]),
    ('dual of the reciprocal: each case, each gender', 'ἀλλήλων', adj_('', '', '', 0, ['ἀλλήλω|ἀλλήλοιν', 'ἀλλήλα/ἀλλήλω|', '|']), {('ἀλλήλων', 13): [('ἀλλήλω', 'm')], ('ἀλλήλων', 11): [('ἀλλήλοιν', 'm')]}, {'ἀλλήλων': EV_('dfa|ἀλλήλω')}, {}, [e9, e9, e9, ['gagag', 'g--pg', n5], {'f13': 'ga'}])):
    k_ = pworld(cards_, corp_, **kw)
    try: q_ = pe.entry(l, v); g_ = [*q_[3:6], *[x for x in q_[7:] if x and x != v[7 if len(v) > 7 else 0]]]
    except Exception as x_: g_ = repr(x_)
    finally:
        for x, f in k_.items(): setattr(pe, x, f)
    ok(f'pronoun, {name}: {g_}, expected {want}', g_ == want and q_[:3] == v[:3])
# the cards themselves (noun_evidence.site_words), on a text made up for it: ὅ τι only where the two words stand side by side with one parse, the oblique cases of the dual only where the card was read
import tempfile
def site_(words, study=False):
    """words: (form, lemma, parse, review status); every word follows the one before after a space, a form '|' is a comma"""
    T_, W_, L_, P_c, Q_ = '', [], [], [], ''
    for f, l, p, q in words:
        if f == '|': T_ += ','; continue
        T_ += (' ' if T_ else '') + f
        for x, X in ((l, L_), (p, P_c)):
            if [x] not in X: X.append([x])
        W_.append([f, L_.index([l]), P_c.index([p])]); Q_ += q
    keep = ne.R
    with tempfile.TemporaryDirectory() as t_:
        os.mkdir(os.path.join(t_, 'data')); json.dump({'W': W_, 'L': L_, 'P': P_c, 'Q': Q_, 'pages': [[1, [[1, T_, [1, len(W_)]]]]]}, open(os.path.join(t_, 'data', (sorted(ne.STUDY)[0] if study else 'x') + '.json'), 'w', encoding='utf8'))
        ne.R = t_
        try: return sorted((l, i, f, q) for l, (i, g), f, q in ne.site_words(pe.label))
        finally: ne.R = keep
rel_ = 'relative pronoun: nominative singular neuter'; acc_ = 'relative pronoun: accusative singular neuter'; dd_ = 'demonstrative pronoun: dative dual masculine'; dn_ = 'demonstrative pronoun: nominative dual masculine'
for name, words, study, want in (
    ('ὅ τι side by side is one form', [('ὅ', 'ὅστις', rel_, 'r'), ('τι', 'ὅστις', rel_, 'r')], 0, [('ὅστις', 0, 'ὅ τι', 'a')]),
    ('ὅ τί with the accent of an enclitic too', [('ὅ', 'ὅστις', rel_, 'r'), ('τί', 'ὅστις', rel_, 'r')], 0, [('ὅστις', 0, 'ὅ τι', 'a')]),
    ('ὅ with the wrong lemma ὅστις and no τι is no ὅ τι', [('ὅ', 'ὅστις', rel_, 'r'), ('δεῖ', 'δεῖ', 'verb', 'r')], 0, []),
    ('ὅ and τι apart', [('ὅ', 'ὅστις', rel_, 'r'), ('δεῖ', 'δεῖ', 'verb', 'r'), ('τι', 'ὅστις', rel_, 'r')], 0, []),
    ('ὅ, τι with a comma between', [('ὅ', 'ὅστις', rel_, 'r'), ('|', '', '', ''), ('τι', 'ὅστις', rel_, 'r')], 0, []),
    ('ὅ and the indefinite τις', [('ὅ', 'ὅστις', rel_, 'r'), ('τι', 'τις', 'indefinite pronoun: nominative singular neuter', 'r')], 0, [('τις', 0, 'τι', 'a')]),
    ('ὅ and τι in two cases', [('ὅ', 'ὅστις', rel_, 'r'), ('τι', 'ὅστις', acc_, 'r')], 0, []),
    ('ὅ τι where one of the two words was not read', [('ὅ', 'ὅστις', rel_, 'r'), ('τι', 'ὅστις', rel_, 'a')], 0, [('ὅστις', 0, 'ὅ τι', 'u')]),
    ('dual dative, not read', [('τούτοιν', 'οὗτος', dd_, 'a')], 0, []), ('… disputed', [('τούτοιν', 'οὗτος', dd_, 'd')], 0, []), ('… nominative, not read', [('τούτω', 'οὗτος', dn_, 'a')], 0, []), ('… not read, in a study book', [('τούτοιν', 'οὗτος', dd_, 'a')], 1, []),
    ('… read', [('τούτοιν', 'οὗτος', dd_, 'i')], 0, [('οὗτος', 12, 'τούτοιν', 'a')])):
    try: g_ = site_(words, study)
    except Exception as x_: g_ = repr(x_)
    ok(f'cards, {name}: {g_}, expected {want}', g_ == want)
TK_ = [[7, '0001-001', '1.1', 'δώροιν', 'δῶρον', 'n-d---ng-', 0], [8, '0001-001', '1.1', 'δώροιν', 'δῶρον', 'n-d---ng-', 1], [9, '0001-001', '1.2', 'δώρω', 'δῶρον', 'n-d---na-', 0]]; DL_ = ['n', 'δῶρον', 'n', '11', 'δώροιν', '0001-001 1.1', '7', 'dng', 'partitive', 'Claude (AI)', '2026-12-25']
for name, ch, want in (('right', {}, 0), ('the form is not at this place', {4: 'δώρω'}, 1), ('a place where it does not stand', {5: '0001-001 1.2'}, 1), ('a word of the source that does not exist', {6: '70'}, 1), ('no word named', {6: ''}, 1), ('another tag than that of the word', {7: 'dnd'}, 1), ('another word', {1: 'λόγος'}, 1),
                       ('a cell that is no dual', {3: '2'}, 1), ('genitive form as accusative', {3: '13'}, 1), ('no gender', {2: ''}, 1), ('a noun counted without a gender', {2: '-'}, 1), ('open', {3: '-', 2: '-', 8: 'open: x'}, 0), ('open without saying why', {3: '-', 8: 'x'}, 1), ('no ground', {8: ' '}, 1), ('no reader', {9: ''}, 1)):
    l_ = [ch.get(i, x) for i, x in enumerate(DL_)]; g_ = ne.dual_bad([l_], TK_); ok(f'dual_read.tsv, made-up line, {name}: {g_}', len(g_) == want)
ok('dual_read.tsv: one word is read once', len(ne.dual_bad([DL_, DL_], TK_)) == 1); ok('… two equal forms of one section are two words', ne.dual_bad([DL_, [*DL_[:6], '8', *DL_[7:]]], TK_) == [])
bad_ = ne.dual_bad(ne.ROW('dual_read.tsv'), ne.tokens()); ok(f'dual_read.tsv: every line speaks of a word that stands in GLAUx at this place, with this form and tag {bad_[:4]}', not bad_)
ok('open_readings.tsv: place, word in its Greek, question, both arguments, what the site does, readers and date', all(len(r) == 9 and all(x.strip() for x in r) and r[1].split()[0] in r[2] and 'AI' in r[7] for r in ne.ROW('open_readings.tsv')) and len(ne.ROW('open_readings.tsv')) >= 14)
ok('every confirmation or refusal of a dual in the older journals has its words in dual_read.tsv', not (m_ := [(f, r[0], r[1], q) for f in ('noun', 'adj', 'pron') for k in ('read', 'fixes') for r in ne.ROW(f'{f}_evidence_{k}.tsv') if re.fullmatch(r'[mfn]?1[0-4]', r[1]) for q in r[3].split('; ') if not any(ne.norm(x[4]) == ne.norm(r[2]) and x[5] == q for x in ne.ROW('dual_read.tsv'))]))
r = subprocess.run([sys.executable, os.path.join(ne.R, 'tools', 'pron_evidence.py'), '--check'], capture_output=True, text=True); ok('every mark of data/prons.json is the one the evidence gives (pron_evidence.py --check): ' + r.stdout[-300:], r.returncode == 0)
rep_ = json.load(open(os.path.join(ne.R, 'data', 'prons.json'), encoding='utf8'))
for l, row, at in (('οὗτος', 3, 0), ('τις', 3, 1), ('ὅς', 4, 0)):
    v = copy.deepcopy(rep_[l]); was = v[row][at]; v[row] = v[row][:at] + ('g' if was != 'g' else 'a') + v[row][at + 1:]; ok(f'{l}, row {row}, cell {at}: {was} set wrong is noticed', pe.entry(l, v) != v and pe.entry(l, v) == rep_[l])
ok('pronouns: no evidence read or refused without place and reader or ground', all(len(x) >= 6 and re.fullmatch(r'[mfn]\d+', x[1]) and x[3].strip() and x[4].strip() for f in ('read', 'fixes') for x in ne.ROW(f'pron_evidence_{f}.tsv')) and not {tuple(x[:3]) for x in ne.ROW('pron_evidence_read.tsv')} & {tuple(x[:3]) for x in ne.ROW('pron_evidence_fixes.tsv')})
# third stage (nominal-paradigms-3, December 25, 2026): no word of the texts is left without a table or a note; defective words get no invented cells
N_ = T.n; al = lambda v: [x for g in v[:3] for x in g.split('|') if x]
ok('every noun, adjective, pronoun and numeral of the texts has a table or a note', [r for f in sorted(os.listdir(os.path.join(H, '..', 'data'))) if f.endswith('.json') and t.J(f).__class__ is dict and 'W' in t.J(f) and 'pages' in t.J(f) for r in t.check(f[:-5], T)[1] if r[6] == 'NOTABLE' and not r[5].startswith('verb')] == [])
ok('names of letters are indeclinable: a note, no cells', all(N_[l][1] == 'indecl' and N_[l][3] == '' for l in ('ἄλφα', 'λάμβδα', 'μῦ', 'πῖ', 'φῖ', 'οὖ', 'ῥῶ', 'ταῦ', 'Θεύθ')))
for l, d in (('δύο', 'δύο|δυοῖν'), ('ἄμφω', 'ἄμφω|ἀμφοῖν')): ok(f'{l}: the dual and nothing else', al(A_[l]) == [] and A_[l][6] == 2 and A_[l][7][0] == d)
for l in ('ἐπιστατητέος', 'ὑπεικτέος', 'λυπητέος'): ok(f'{l}: impersonal, the neuter only: {al(A_[l])}', len(al(A_[l])) == 2 and set(al(A_[l])) == {A_[l][2].split('|')[0]} and al(A_[l])[0].endswith('τέον'))
for l, g in (('Κολχίς', 1), ('ῥοθιάς', 1), ('ἄλοχος', 1), ('μυλίας', 0)): ok(f'{l}: one gender', all(bool(A_[l][i].strip('|')) == (i == g) for i in range(3)))
for l, g, i, want, no in (('τρεῖς', 0, 7, 'τρισί', 'τρίσι'), ('τρεῖς', 2, 5, 'τρία', 'τρεῖς'), ('τέσσαρες', 0, 6, 'τεττάρων', 'τετταρῶν'), ('εἷς', 1, 1, 'μιᾶς', 'μίας'), ('εἷς', 0, 5, '', 'ἕνες'), ('τριακόσιοι', 1, 6, 'τριακοσίων', 'τριακοσιῶν'), ('τριακόσιοι', 0, 9, '', 'τριακόσιοι'), ('ἄκερως', 2, 5, 'ἄκερα', 'ἄκερω'),
                          ('συνάπας', 1, 6, 'συναπασῶν', 'συναπάσων'), ('τρίπους', 2, 0, 'τρίπουν', 'τρίπους'), ('φιλόφρων', 2, 0, 'φιλόφρον', 'φίλοφρον'), ('φιλόφρων', 0, 4, 'φιλόφρον', 'φίλοφρον'), ('μεγαλόφρων', 2, 3, 'μεγαλόφρον', 'μεγάλοφρον'), ('σώφρων', 2, 0, 'σῶφρον', ''), ('Ἡρακλεῶτις', 1, 3, 'Ἡρακλεῶτιν', 'Ἡρακλεώτιδα'), ('ἴδρις', 0, 2, '', 'ἴδριδι'), ('ἐπανάγκης', 2, 0, 'ἐπάναγκες', ''), ('ἐπανάγκης', 0, 0, '', 'ἐπανάγκης')):
    x = A_[l][g].split('|')[i].split('/'); ok(f'{l} {"mfn"[g]} cell {i}: {x}, expected {want!r}, not {no!r}', (want in x if want else x == ['']) and (not no or no not in x))
for l, g, want in (('φίλος', 0, 'φίλω|φίλοιν'), ('φίλος', 1, 'φίλα|φίλαιν'), ('καλός', 0, 'καλώ|καλοῖν'), ('καλός', 1, 'καλά|καλαῖν'), ('ἐναντίος', 1, 'ἐναντία|ἐναντίαιν'), ('ὑπερήφανος', 1, 'ὑπερηφάνω|ὑπερηφάνοιν'), ('μέγας', 0, 'μεγάλω|μεγάλοιν'), ('σώφρων', 0, 'σώφρονε|σωφρόνοιν')): ok(f'dual of {l}: {A_[l][7][g]}', A_[l][7][g] == want and A_[l][9] == 1)
C, w = T.cells('δύο', 'numeral: accusative dual'); ok('δύο as an accusative stands in its cell', t.same('δύο', C[w[0]], w[0])); C, w = T.cells('δύο', 'numeral: genitive dual'); ok('δύο as a genitive does not', not any(t.same('δύο', C[k], k) for k in w))
C, w = T.cells('τρεῖς', 'numeral: nominative plural'); ok('a numeral without a gender is compared', any(t.same('τρεῖς', C[k], k) for k in w))
ok('no vocative in a pronoun table, but ἄλλοι', [(l, x) for l, v in [*P_.items(), *((l, v) for l, v in A_.items() if isinstance(v, list) and 7 < len(v) < 10)] for g in v[:3] for x in (g.split('|')[4], g.split('|')[9]) if g and x] == [('ἄλλος', 'ἄλλοι')])
for form, l, p, want in (('μου', 'ἐγώ', 'personal pronoun: genitive singular', 1), ('μοι', 'ἐγώ', 'personal pronoun: genitive singular', 0), ('τινων', 'τις', 'indefinite pronoun: genitive plural common', 1), ('τι', 'τις', 'indefinite pronoun: accusative singular neuter', 1), ('τι', 'τις', 'indefinite pronoun: nominative singular masculine', 0),
                         ('νῷν', 'ἐγώ', 'personal pronoun: dative dual', 1), ('τούτω', 'οὗτος', 'demonstrative pronoun: nominative dual (dualis) feminine', 1), ('τούτοιν', 'οὗτος', 'demonstrative pronoun: nominative dual feminine', 0), ('σφίσιν', 'σφεῖς', 'personal pronoun: dative plural', 1), ('οἱ', 'ἕ', 'personal pronoun: dative singular', 1)):
    q = T.cells(l, p); ok(f'{form} on a card {l}, {p}', bool(q) and any(t.same(form, q[0].get(k, ''), k) or t.unaccented(form, q[0].get(k, ''), k) for k in q[1]) == bool(want))
for f, l, cc, want in (('ἔγωγε', 'ἐγώ', 'ἐγώ', '-γε'), ('ἔμοιγ’', 'ἐγώ', 'ἐμοί/μοι', '-γε'), ('ἔμουγ’', 'ἐγώ', 'ἐμοί/μοι', None), ('ἔγωγε', 'ἐγώ', 'ἐμέ/με', None)): ok(f'{f} beside {cc}: {nf.explained(f, l, cc)}', nf.explained(f, l, cc) == want)
# gender of card, table and headword; one lemma for a man and a town (tools/noun_gender.py)
import noun_gender as ng
C1 = {('Νίνος', 'm'): [('cherny-1', '62.13', 'Νίνος')], ('Νίνος', 'f'): [('cherny-1', '62.13', 'Νῖνον')]}; f1 = ng.findings(C1, {'Νίνος': ('Νίνος', 'Ninus (king of Assyria)')}, {'Νίνος': [2, 'λόγος', 'm']}, {'Νῖνος': 'Νίνος'})
ok(f'the state published before December 25, 2026 (city under the lemma of the king) is found: {sorted(f1)}', ('card', 'Νίνος', 'f') in f1 and ('name', 'Νίνος', 'two genders in the dictionary') in f1 and ('name', 'Νίνος', 'joined with Νῖνος') in f1)
f2 = ng.findings({('Νῖνος', 'm'): [('cherny-1', '62.13', 'Νῖνος')], ('Νῖνος²', 'f'): [('cherny-1', '62.13', 'Νῖνον')]}, {'Νῖνος': ('Νῖνος, ου, ὁ', 'Ninus (king of Assyria)'), 'Νῖνος²': ('Νῖνος, ου, ἡ', 'Ninus, i.e. Nineveh (the Assyrian capital)')}, {'Νῖνος': [2, '', 'm'], 'Νῖνος²': [2, '', 'f']}, {'Νίνος': 'Νῖνος'})
ok(f'two lemmas, king and city: nothing is reported: {f2}', not f2)
for x, want in (('γείτων, ονος, ὁ/ἡ', {'m', 'f'}), ('Δελφοί, ῶν, οἱ', {'m'}), ('ὁδός, οῦ, ἡ', {'f'}), ('ἄτρακτος, ἡ', {'f'}), ('ὗς', set()), ('σκότος, ου, ὁ (σκότος, ους, τό)', {'m', 'n'})): ok(f'articles of {x}', ng.articles(x) == want)
for g, tb, want in (('f', 'mf', 1), ('m', 'mf', 1), ('m', 'f', 0), ('', 'f', 1), ('n', 'm', 0), ('f', '', 1)): ok(f'card {g}, table {tb}', ng.agrees(g, tb) == bool(want))
for x, want in (('Corinth (city in the Peloponnese); also Corinthus, son of Zeus, eponym of the city', {'place', 'person'}), ('Ninus (king of Assyria)', {'person'}), ('Corinth (city in the Peloponnese)', {'place'}), ('a Phoenician', set())): ok(f'meaning {x}: {ng.referents(x)}', ng.referents(x) == want)
ok('Κόρινθος, Νῖνος stand under two genders in the dictionaries, Σωκράτης does not', ng.entries('Κόρινθος') == {'m', 'f'} and ng.entries('Νῖνος') == {'m', 'f'} and not ng.entries('Σωκράτης'))
r = subprocess.run([sys.executable, os.path.join(H, 'noun_gender.py'), '--check'], capture_output=True, text=True); ok(f'noun_gender.py --check: {(r.stdout + r.stderr)[-400:]}', r.returncode == 0)
d_ = json.load(open(os.path.join(os.path.dirname(H), 'data', 'cherny-1.json'), encoding='utf8')); nin = [(w[0], d_['L'][w[1]][0], d_['L'][w[1]][3], d_['P'][w[2]][0]) for w in d_['W'] if w[0] in ('Νῖνος', 'Νῖνον', 'Νίνος')]
ok(f'Cherny I 62.13: the king and the city: {nin}', [x[:2] for x in nin] == [('Νῖνος', 'Νῖνος'), ('Νῖνον', 'Νῖνος²')] and 'king' in nin[0][2] and 'Nineveh' in nin[1][2] and nin[0][3].endswith('masculine') and nin[1][3].endswith('feminine') and T.n['Νῖνος'][2] == 'm' and T.n['Νῖνος²'][2] == 'f' and T.n['Νῖνος²'][3].split('|')[3] == 'Νῖνον')
# whole declension tables (nominal paradigms, first stage, Dec 24, 2026)
import re, unicodedata as U
run = lambda *a: subprocess.run([sys.executable, *(os.path.join(H, x) if x.endswith('.py') else x for x in a)], capture_output=True, text=True)
for prog in ('nominal_tables.py', 'nominal_forms.py'): r = run(prog, '--check'); ok(f'{prog} --check: {(r.stdout + r.stderr)[-300:]}', r.returncode == 0)
N, A = T.n, T.a; col = lambda v, i: v.split('|')[i].split('/'); marks = lambda w: sum(x in '\u0301\u0342' for x in U.normalize('NFD', w)); st = lambda w: t.strip(w)
cells = [(l, x) for l, v in N.items() for c_ in (v[3] + ('|' + v[5] if len(v) > 5 else '')).split('|') for x in c_.split('/') if x] + [(l, x) for l, v in A.items() if isinstance(v, list) for g in v[:3] for c_ in g.split('|') for x in c_.split('/') if x]
bad = [(l, x[:40]) for l, x in cells if not re.fullmatch('[\u0370-\u03ff\u1f00-\u1fff\u0313\u0314\u0301\u0342\u0308\u0345]+', x) or marks(x) != 1 and not x.endswith('περ')]; ok(f'every cell is one Greek word with one accent (a note of a maker stood in ἄθροισμα): {bad[:5]}', not bad)
bad = sorted({l for l, v in [(l, v[3] + '|' + (v[5] if len(v) > 5 else '')) for l, v in N.items()] + [(l, '|'.join(v[:3])) for l, v in A.items() if isinstance(v, list)] for c_ in v.split('|') if len(set(c_.split('/'))) < len(c_.split('/'))}); ok(f'no form twice in one cell (second reader, Dec 24): {bad[:5]}', not bad)
bad = [(l, x) for l, x in cells if re.search('[κγχπβφτδθ]σι$', st(x))]; ok(f'no stop before the -σι of the dative plural (γάλαξι, not γάλακσι; Smyth 97-98): {bad[:5]}', not bad)
bad = []
for l, v in N.items():      # the dual against the plural of the same table: third declension like the nominative plural without -ς; contracted first declension -ᾶ, second -ώ
    if len(v) < 6 or not v[5]: continue
    d0 = v[5].split('|')[0].split('/'); np = [x for x in v[3].split('|')[5].split('/') if x]
    if v[0] == 3 and np and all(x.endswith('ες') for x in np[:1]) and np[0][:-1] not in d0: bad.append((l, v[5], np))
    if v[0] == 1 and np and np[0].endswith('αῖ') and col(v[3], 0)[0][-1:] in 'ῆᾶ' and not d0[0].endswith('ᾶ'): bad.append((l, v[5], np))
ok(f'duals: {bad[:5]}', not bad)
for l, i, want in (('συκῆ', 0, 'συκῆ'), ('ἁλιεύς', 5, 'ἁλιῆς'), ('ἄχος', 3, 'ἄχος'), ('Λιξίτης', 4, 'Λιξῖτα'), ('τορύνη', 5, 'τορῦναι'), ('φθοΐς', 4, 'φθοΐ'), ('συκῆ', 6, 'συκῶν'), ('συκῆ', 8, 'συκᾶς'), ('γάλα', 7, 'γάλαξι'), ('Ἐμπεδοκλῆς', 1, 'Ἐμπεδοκλέους'), ('Ἐμπεδοκλῆς', 4, 'Ἐμπεδόκλεις'), ('δρῦς', 3, 'δρῦν'), ('φώς', 3, 'φῶτα'), ('φώς', 5, 'φῶτες'), ('φάος', 1, 'φωτός'), ('γελωτοποιΐα', 2, 'γελωτοποιΐᾳ'),
                   ('ἀνδριαντοποιΐα', 1, 'ἀνδριαντοποιΐας'), ('Πρίαμος', 1, 'Πριάμου'), ('Ναίς', 1, 'Ναΐδος'), ('οἰκήτωρ', 5, 'οἰκήτορες'), ('βασιλεύς', 5, 'βασιλῆς'), ('βασιλεύς', 5, 'βασιλεῖς'), ('ναῦς', 4, 'ναῦ'), ('Θαλῆς', 0, 'Θαλῆς')): ok(f'{l} cell {i}: {col(N[l][3], i)}, expected {want}', want in col(N[l][3], i))
for l, want in (('συκῆ', 'συκᾶ|συκαῖν'), ('υἱός', 'υἱεῖ/ὑεῖ/υἱώ|υἱέοιν/ὑέοιν/υἱοῖν'), ('πόλις', 'πόλει/πόλεε|πολέοιν'), ('δρῦς', 'δρύε|δρυοῖν'), ('ἀκτίς', 'ἀκτῖνε|ἀκτίνοιν')): ok(f'{l}: dual {N[l][5]}', N[l][5] == want)
ok('γάμμα is indeclinable, no dual', len(N['γάμμα']) == 5)
for l, g, i, want, no in (('ἁπλόος', 2, 0, 'ἁπλοῦν', 'ἁπλόον'), ('ἁπλόος', 0, 4, 'ἁπλοῦς', 'ἁπλοῦ'), ('διπλόος', 1, 0, 'διπλῆ', 'διπλόη'), ('χρύσεος', 0, 4, 'χρυσοῦς', 'χρυσοῦ'), ('σῶς', 0, 5, 'σῶοι', 'σώοι'), ('σῶς', 2, 5, 'σᾶ', 'σά'), ('ἐρῆμος', 1, 0, 'ἐρήμη', 'ἔρημη'), ('ἐρῆμος', 0, 0, 'ἔρημος', 'ἐρημός'), ('ἑτοῖμος', 0, 0, 'ἕτοιμος', 'ἑτοιμός'), ('γέλοιος', 2, 0, 'γελοῖον', 'γελοιόν'),
                          ('ἄυπνος', 0, 1, 'ἀύπνου', 'αὔπνου'), ('ἀίδιος', 0, 0, 'ἀίδιος', 'αἴδιος'), ('ἀργός', 1, 3, 'ἀργόν', 'ἀργήν'), ('χρήσιμος', 1, 5, 'χρήσιμοι', 'χρησίμοι'), ('βέβαιος', 1, 0, 'βέβαιος', 'βεβαῖα'), ('πλέως', 1, 0, 'πλέα', 'πλέως'), ('περίπλεως', 0, 2, 'περίπλεῳ', 'περιπλέῳ'), ('ἀγήραος', 0, 3, 'ἀγήρων', 'ἀγήραον'), ('πᾶς', 0, 9, 'πάντες', 'πᾶντες')):
    x = col(A[l][g], i); ok(f'{l} {"mfn"[g]} cell {i}: {x}, expected {want}, not {no}', want in x and no not in x)
for l, v in A.items():
    if isinstance(v, list) and re.search('[ιυ]ής$', U.normalize('NFC', l)): x = col(v[0], 3); ok(f'{l}: accusative in -ᾶ and in -ῆ (Smyth 292 d): {x}', len(x) == 2)
    if isinstance(v, list) and re.search('εής$', U.normalize('NFC', l)): x = col(v[0], 3); ok(f'{l}: accusative only in -ᾶ (Smyth 292 d): {x}', len(x) == 1 and x[0].endswith('ᾶ'))
sys.path.insert(0, os.path.join(H, 'adj'))
try:
    import gen as ag
    ok('generator: χρυσοῦς has its nominative as vocative', ag.s_ous('χρυσοῦς', 'η')['m'][4] == 'χρυσοῦς'); ok('generator: ὑγιῆ/ὑγιᾶ, ἐνδεᾶ', ag.s3_es('ὑγιής')['m'][3] == 'ὑγιῆ/ὑγιᾶ' and ag.s3_es('ἐνδεής')['m'][3] == 'ἐνδεᾶ')
except ImportError: ok('Python package greek_accentuation is missing', False)
V = nf.decided(); ok(f'{len(V)} variants, each with its ground', len(V) > 150 and all(len([y for y in l.rstrip('\n').split('\t') if y.strip()]) == 7 for l in open(os.path.join(H, 'nominal_variants.tsv'), encoding='utf8') if l.strip() and l[0] != '#'))
pend = [l.split('\t')[1:4] for l in open(nf.OUT, encoding='utf8') if l[0] != '#']; ok(f'every form left in the list says why it is open: {[p for p in pend if V.get(tuple(p)) != "OPEN"]}', all(V.get(tuple(p)) == 'OPEN' for p in pend))
for l, f, p in (('ναῦς', 'νῆας', 'noun: accusative plural feminine'), ('ἐκεῖνος', 'κείνων', 'demonstrative pronoun: genitive plural masculine')): ok(f'variant {f}', V.get((l, f, p), 'OPEN') != 'OPEN')
for f in fails: print('FAIL', f)
print(f'tables against cards: {n} cases; FAIL: {len(fails)}'); sys.exit(1 if fails else 0)
