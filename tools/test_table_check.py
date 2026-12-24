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
# the tables themselves
T = t.Tables(); c = lambda l, p: T.cells(l, p)
for form, l, p, want in (('ἄλλο', 'ἄλλος', 'adjective: nominative singular neuter', 1), ('ἄλλο', 'ἄλλος', 'adjective: accusative singular neuter', 1), ('ἄλλο', 'ἄλλος', 'adjective: vocative singular neuter', 1), ('ἄλλον', 'ἄλλος', 'adjective: accusative singular neuter', 0), ('ἄλλον', 'ἄλλος', 'adjective: nominative singular neuter', 0),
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
for f in fails: print('FAIL', f)
print(f'tables against cards: {n} cases; FAIL: {len(fails)}'); sys.exit(1 if fails else 0)
