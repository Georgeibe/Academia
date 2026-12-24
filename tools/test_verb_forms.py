#!/usr/bin/env python3
"""Verb forms of the texts against the paradigms (tools/verb_forms.py): its own cases, the family of ἀποκτείνω, and the list of what is known.
A form that is new and not in its paradigm stops here: look it up, then correct the card, the table, a by-form (tools/verbs/byforms.tsv) or, if the
paradigm is right without it, write it into tools/verbs/form_exceptions.tsv with its source."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import verb_forms as v
fails = []; n = 0
def ok(name, x):
    global n; n += 1
    if not x: fails.append(name)
class T(v.Tables):
    """tables made up for the cases"""
    def __init__(t, V): t.n, t.a, t.p, t.v = {}, {}, {}, V
B = T({'λύω': {'pia': 'λύω|λύεις|λύει|λύομεν|λύετε|λύουσι', 'iia': 'ἔλυον|ἔλυες|ἔλυε|ἐλύομεν|ἐλύετε|ἔλυον', 'pna': 'λύειν', 'aia': 'ἔλυσα|ἔλυσας|ἔλυσε|||'},
       'συλλέγω': {'pia': 'συλλέγω|συλλέγεις|συλλέγει|συλλέγομεν|συλλέγετε|συλλέγουσι'}, 'πράσσω': {'pna': 'πράσσειν'}, 'εἰμί': {'pia': 'εἰμί|εἶ|ἐστί|ἐσμέν|ἐστέ|εἰσί'}, 'βούλομαι': {'pim': 'βούλομαι|βούλει|βούλεται|||'}})
P3 = 'verb: present active indicative, 3rd person plural'
for name, a, want in (
    ('its cell', ('λύουσι', 'λύω', P3), None), ('movable ν', ('λύουσιν', 'λύω', P3), None), ('elision', ('λύουσ’', 'λύω', P3), None),
    ('accent thrown back by an enclitic', ('ἔλυσάς', 'λύω', 'verb: aorist active indicative, 2nd person singular'), None), ('old Attic ξυν-', ('ξυλλέγουσι', 'συλλέγω', P3), None),
    ('ττ for σσ', ('πράττειν', 'πράσσω', 'verb: present active infinitive'), None), ('ἔσθ’', ('ἔσθ’', 'εἰμί', 'verb: present active indicative, 3rd person singular'), None),
    ('2nd singular -ῃ', ('βούλῃ', 'βούλομαι', 'verb: present middle/passive indicative, 2nd person singular'), None),
    ('dual', ('λύετον', 'λύω', 'verb: present active indicative, 2nd person dual'), 'dual'), ('another person', ('λύει', 'λύω', P3), 'other cell'), ('another accent', ('λυούσι', 'λύω', P3), 'accent'),
    ('another stem', ('λυνύασι', 'λύω', P3), 'other form'), ('no such person', ('ἔλυσαν', 'λύω', 'verb: aorist active indicative, 3rd person plural'), 'empty cell'),
    ('no such tense', ('λέλυκα', 'λύω', 'verb: perfect active indicative, 1st person singular'), 'no group'), ('no paradigm', ('φέρει', 'φέρω', 'verb: present active indicative, 3rd person singular'), 'no table')):
    r = v.judge(*a, B); ok(f'{name}: {a[0]} → {r}, expected {want}', (r and r[0]) == want)
# a by-form counts for its verb and only for it
S = v.Tables(); J = lambda f, l, p: v.judge(f, l, 'verb: ' + p, S)
for f, p in (('ἀποκτιννύασι', 'present active indicative, 3rd person plural'), ('ἀποκτεινύασιν', 'present active indicative, 3rd person plural'), ('ἀπεκτίννυσαν', 'imperfect active indicative, 3rd person plural'), ('ἀποκτείνυμεν', 'present active indicative, 1st person plural'),
             ('ἀποκτείνομεν', 'present active indicative, 1st person plural'), ('ἀποκτείνυσιν', 'present active indicative, 3rd person singular'), ('ἀποκτιννύναι', 'present active infinitive'), ('ἀποκτεινύοι', 'present active optative, 3rd person singular'),
             ('ἀποκτείναιεν', 'aorist active optative, 3rd person plural'), ('ἀπεκτόνοι', 'perfect active optative, 3rd person singular')): ok(f'ἀποκτείνω has {f}', J(f, 'ἀποκτείνω', p) is None)
ok('a form of the by-form in the wrong tense is found', J('ἀποκτιννύασι', 'ἀποκτείνω', 'imperfect active indicative, 3rd person plural'))
ok('a form nobody has is found', J('ἀποκτείνυομεν', 'ἀποκτείνω', 'present active indicative, 1st person plural'))
V = {k: x for f in os.listdir(os.path.join(v.R, 'data/verbs')) for k, x in json.load(open(os.path.join(v.R, 'data/verbs', f), encoding='utf8')).items()}
A = V['ἀποκτείνω']; N = V['ἀποκτείνυμι']; ok('the by-form has a table of its own, named by the verb', A['+'] == 'ἀποκτείνυμι' and N['#'] == 'ἀποκτείνυμι, ἀποκτίννυμι')
ok('the paradigm of ἀποκτείνω has -ομεν, and no -νυ- outside the participle', A['pia'].split('|')[3] == '*ἀποκτείνομεν' and not any(re.search('νυ|νύ', x) for k, x in A.items() if len(k) == 3 and k[1] != 'p'))
ok('no grey form of the by-form is shown as found', '*ἀποκτείνυμι/*ἀποκτίννυμι' in N['pia'] and N['pma'].split('|')[5] == '*ἀποκτεινύντων/*ἀποκτιννύντων')
# the cause: the generator took a -νυ- form of the corpus for the cell of an -ω verb
src = open(os.path.join(H, 'verbs/build_all.py'), encoding='utf8').read(); g = {}
exec('import re, unicodedata as U\nbare = lambda w: "".join(c for c in U.normalize("NFD", w) if not U.combining(c)).lower()\n' + re.search(r'def other_present.*?(?=\ndef )', src, re.S)[0], g)
for a, b, w in (('ἀποκτείνομεν', 'ἀποκτείνυμεν', True), ('ἀπέκτεινον', 'ἀπεκτίννυσαν', True), ('δείκνυμεν', 'δείκνυμεν', False), ('αὐξάνει', 'αὔξει', False), ('ἔσεται', 'ἔσται', False), ('ἐλαύνομεν', 'ἐλαύνομεν', False)): ok(f'generator: {b} for {a}', g['other_present'](a, b) is w)
ok('the generator asks this question', 'not (key[0] in \'pi\' and other_present(gen,top))' in src)
# the whole site
c, out = v.survey(S); K = v.known(); new = [k for k in out if k not in K]; gone = [k for k in K if k not in out]
ok(f'{len(new)} forms are not in their paradigm and not in form_known.tsv: {new[:6]}', not new); ok(f'{len(gone)} lines of form_known.tsv are no longer true (verb_forms.py --update): {gone[:6]}', not gone)
ok('no finite form of ἀποκτείνω is left on the list', not any(k[0] in ('ἀποκτείνω', 'ἀποκτείνυμι') for k in K))
for l, f in v.exceptions(): ok(f'form_exceptions.tsv: {l} {f} has no reason', v.exceptions()[l, f].strip())
for f in fails: print('FAIL', f)
print(f'verb forms: {n} cases; {c["tokens"]} forms compared, {c["in their cell"]} in their cell, {sum(x[0] for x in out.values())} known differences; FAIL: {len(fails)}'); sys.exit(1 if fails else 0)
