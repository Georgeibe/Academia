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
# what is spelling in one cell is another form in another cell, or in another verb
B2 = T({'λύω': {'psa': 'λύω|λύῃς|λύῃ|λύωμεν|λύητε|λύωσι', 'psm': 'λύωμαι|λύῃ|λύηται|||', 'pim': 'λύομαι|λύῃ|λύεται|||', 'fim': 'λύσομαι|λύσῃ|λύσεται|||', 'pia': 'λύω|λύεις|λύει|||', 'lia': 'ἐλελύκη|ἐλελύκης|ἐλελύκει|||', 'aim': 'ἐλυσάμην|ἐλύσω|ἐλύσατο|||', 'aip': 'ἐλύθην|ἐλύθης|ἐλύθη|||', 'asp': 'λυθῶ|λυθῇς|λυθῇ|||', 'rim': 'λέλυμαι||λέλυται|||', 'iim': 'ἐλυόμην||ἐλύετο|||'},
        'καίω': {'pna': 'καίειν'}, 'λαλέω': {'pna': 'λαιλεῖν'}, 'εἰσάγω': {'pia': 'εἰσάγω|||||', 'iia': 'εἰσῆγον|||||'}, 'ἐσθίω': {'pia': 'εἰσθίω|||||'}, 'ἐθέλω': {'pia': 'ἐθέλω|||||', 'pma': '|ἔθελε||||'}, 'εὑρίσκω': {'aia': 'εὗρον|||||', 'pia': 'εὑρίσκω|||||'}, 'φιλέω': {'psa': '||φιλῇ|||', 'pim': '|φιλῇ||||'}, 'ἀΐω': {'pia': 'ἀίω|||||'}})
for f, l, p, want in (('λύει', 'λύω', 'present middle/passive indicative, 2nd person singular', None), ('λύσει', 'λύω', 'future middle indicative, 2nd person singular', None), ('φιλεῖ', 'φιλέω', 'present middle/passive indicative, 2nd person singular', None),
                      ('λύει', 'λύω', 'present active subjunctive, 3rd person singular', 'other cell'), ('λύει', 'λύω', 'present middle/passive subjunctive, 2nd person singular', 'other cell'), ('φιλεῖ', 'φιλέω', 'present active subjunctive, 3rd person singular', 'other form'), ('λυθεῖ', 'λύω', 'aorist passive subjunctive, 3rd person singular', 'other form'),
                      ('ἐλελύκειν', 'λύω', 'pluperfect active indicative, 1st person singular', None), ('ἐλελύκεις', 'λύω', 'pluperfect active indicative, 2nd person singular', None), ('ἐλύθειν', 'λύω', 'aorist passive indicative, 3rd person singular', 'other form'), ('λυθεῖς', 'λύω', 'aorist passive subjunctive, 2nd person singular', 'other form'),
                      ('κάειν', 'καίω', 'present active infinitive', None), ('λαλεῖν', 'λαλέω', 'present active infinitive', 'other form'), ('ἐσάγω', 'εἰσάγω', 'present active indicative, 1st person singular', None), ('ἐσῆγον', 'εἰσάγω', 'imperfect active indicative, 1st person singular', None), ('ἐσθίω', 'ἐσθίω', 'present active indicative, 1st person singular', 'other form'),
                      ('θέλω', 'ἐθέλω', 'present active indicative, 1st person singular', None), ('θέλε', 'ἐθέλω', 'present active imperative, 2nd person singular', None), ('ηὗρον', 'εὑρίσκω', 'aorist active indicative, 1st person singular', None), ('ηὑρίσκω', 'εὑρίσκω', 'present active indicative, 1st person singular', 'other form'), ('ἀΐω', 'ἀΐω', 'present active indicative, 1st person singular', None),
                      # the voices: one set of forms in the present, imperfect, perfect, pluperfect; two in the aorist and the future
                      ('λύεται', 'λύω', 'present passive indicative, 3rd person singular', None), ('ἐλύετο', 'λύω', 'imperfect middle indicative, 3rd person singular', None), ('λέλυται', 'λύω', 'perfect passive indicative, 3rd person singular', None), ('ἐλύσατο', 'λύω', 'aorist middle/passive indicative, 3rd person singular', None),
                      ('ἐλύσατο', 'λύω', 'aorist passive indicative, 3rd person singular', 'other cell'), ('ἐλύθη', 'λύω', 'aorist middle indicative, 3rd person singular', 'other cell'), ('λύσεται', 'λύω', 'future passive indicative, 3rd person singular', 'other cell'), ('λυθῇ', 'λύω', 'aorist middle subjunctive, 3rd person singular', 'other cell')):
    r = v.judge(f, l, 'verb: ' + p, B2); ok(f'{l}: {f} as {p} → {r}, expected {want}', (r and r[0]) == want)
# 24 December 2026, the 636 places of the classes other form, empty cell, accent, no table: spelling that is not another form …
B3 = T({'ἐθέλω': {'pia': 'ἐθέλω|ἐθέλεις|ἐθέλει|||', 'pna': 'ἐθέλειν'}, 'πάσχω': {'lia': '|||ἐπεπόνθεμεν||', 'ria': '|||πεπόνθαμεν||'}, 'οἴομαι': {'iim': 'ᾤμην|ᾤου||||'}, 'ἡσσάομαι': {'pom': '|||ἡσσῴμεθα||', 'psm': '|||ἡσσώμεθα||'},
        'αὐξάνω': {'ppa': 'x'}, 'καίω': {'psa': '||καίῃ|||', 'pia': '|καίεις||||'}, 'λαίω': {'psa': '||λαίῃ|||'}, 'ἀίσσω': {'pia': 'ἀίσσω|||||'}, 'φυλάσσω': {'pia': '||||φυλάσσετε|'}, 'ᾄδω': {'pia': 'ᾄδω|||||'}})
for f, l, p, want in (('’θέλεις', 'ἐθέλω', 'present active indicative, 2nd person singular', None), ('’θέλειν', 'ἐθέλω', 'present active infinitive', None), ('’θέλει', 'ἐθέλω', 'present active indicative, 2nd person singular', 'other cell'),
                      ('’πεπόνθεμεν', 'πάσχω', 'pluperfect active indicative, 1st person plural', None), ('’πεπόνθαμεν', 'πάσχω', 'perfect active indicative, 1st person plural', 'other form'),      # aphaeresis takes ε, and only ε (Smyth 76)
                      ('ὤιμην', 'οἴομαι', 'imperfect middle/passive indicative, 1st person singular', None), ('ὤιου', 'οἴομαι', 'imperfect middle/passive indicative, 2nd person singular', None), ('ὤιου', 'οἴομαι', 'imperfect middle/passive indicative, 1st person singular', 'other cell'),
                      ('ἄιδω', 'ᾄδω', 'present active indicative, 1st person singular', None), ('ἀίσσω', 'ἀίσσω', 'present active indicative, 1st person singular', None), ('ᾄσσω', 'ἀίσσω', 'present active indicative, 1st person singular', 'other form'),      # ι adscript, but two vowels stay two
                      ('ἡττῴμεθ’', 'ἡσσάομαι', 'present middle/passive optative, 1st person plural', None), ('ἡττώμεθ’', 'ἡσσάομαι', 'present middle/passive optative, 1st person plural', 'other form'), ('φυλάττετ’', 'φυλάσσω', 'present active indicative, 2nd person plural', None),      # ττ and elision together
                      ('κάῃ', 'καίω', 'present active subjunctive, 3rd person singular', None), ('λάῃ', 'λαίω', 'present active subjunctive, 3rd person singular', 'other form')):
    r = v.judge(f, l, 'verb: ' + p, B3); ok(f'{l}: {f} as {p} → {r}, expected {want}', (r and r[0]) == want)
# an exception holds for its own parse
E0 = v.exceptions; v.exceptions = lambda: {('λύω', 'λυνύασι', 'present active indicative, 3rd person plural'): 'made up'}
D = [('x', {'pages': [], 'W': [['λυνύασι', 0, 0], ['λυνύασι', 0, 1]], 'L': [['λύω']], 'P': [[P3], ['verb: present active subjunctive, 3rd person plural']]})]; c, o = v.survey(B, D)
ok(f'an exception made for one parse does not cover another: {dict(c)}', c['documented exceptions'] == 1 and len(o) == 1)
O0 = v.only_in; v.only_in = lambda: {('λύω', 'λυνύασι', 'present active indicative, 3rd person plural'): 'y'}
c, o = v.survey(B, D); ok(f'an exception made for a misprint of one book does not cover another text: {dict(c)}', c['documented exceptions'] == 0 and len(o) == 2); v.only_in, v.exceptions = O0, E0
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
# εἶμι and its compounds: Smyth 773-775, never the forms of εἰμί
sys.path.insert(0, os.path.join(H, 'verbs')); import eimi; R = {(b, g): c for _, b, _, g, c, _ in eimi.rows()}
for b, g, i, want in (('εἶμι', 'pia', 2, 'εἶσι'), ('εἶμι', 'iia', 5, 'ᾖσαν/ᾔεσαν'), ('ἄπειμι (εἶμι)', 'pia', 2, 'ἄπεισι'), ('ἄπειμι (εἶμι)', 'pia', 5, 'ἀπίασι'), ('ἄπειμι (εἶμι)', 'iia', 2, 'ἀπῄειν/ἀπῄει'), ('ἄπειμι (εἶμι)', 'pma', 1, 'ἄπιθι'), ('ἄπειμι (εἶμι)', 'poa', 0, 'ἀπίοιμι/ἀπιοίην'),
                      ('ἄπειμι (εἶμι)', 'pna', 0, 'ἀπιέναι'), ('πρόειμι (εἶμι)', 'pna', 0, 'προϊέναι'), ('εἴσειμι (εἶμι)', 'pia', 3, 'εἴσιμεν'), ('διέξειμι (εἶμι)', 'pia', 0, 'διέξειμι'), ('διέξειμι (εἶμι)', 'psa', 3, 'διεξίωμεν'), ('ἐπάνειμι (εἶμι)', 'pma', 5, 'ἐπανιόντων')):
    ok(f'{b} {g}{i}: {R[b, g].split("|")[i]}, expected {want}', R[b, g].split('|')[i] == want)
ok('εἶμι has no form of εἰμί, and εἰμί none of εἶμι', not {f.lstrip('*') for g in ('psa', 'poa', 'iia') for x in V['ἄπειμι (εἶμι)'][g].split('|') for f in x.split('/')} & {f.lstrip('*') for g in ('psa', 'poa', 'iia') for x in V['ἄπειμι'][g].split('|') for f in x.split('/')})
ok('the ἔρχομαι verbs lead to them', all(eimi.TAG in V[m].get('+', '') or m == 'ἔρχομαι' and V[m]['+'] == 'εἶμι' for m in eimi.MAIN.values() if m))
from variants import alternatives as alt
for f, g, l, want in (('ἀκούσειας', 'aoa', '', ['ἀκούσαις']), ('λύσειε', 'aoa', '', ['λύσαι']), ('λύσειαν', 'aoa', '', ['λύσαιεν']), ('ποιοίη', 'poa', '', ['ποιοῖ']), ('τιμῴην', 'poa', '', ['τιμῷμι']), ('φανεῖμεν', 'aop', '', ['φανείημεν']), ('διδοῖμεν', 'poa', 'δίδωμι', ['διδοίημεν']),
                      ('διδοίη', 'poa', 'δίδωμι', []), ('λύοι', 'poa', '', []), ('λάβοι', 'aoa', '', []), ('φανείη', 'aop', '', []), ('ἀκούσειας', 'psa', '', [])): ok(f'second ending of the optative: {f} → {alt(f, g, l)}', alt(f, g, l) == want)
ok('no grey form of the by-form is shown as found', '*ἀποκτείνυμι/*ἀποκτίννυμι' in N['pia'] and N['pma'].split('|')[5] == '*ἀποκτεινύντων/*ἀποκτιννύντων')
# the cause: the generator took a commoner form of the corpus for the cell (ἀποκτείνυμεν for ἀποκτείνομεν, πλάττομεν under πλήσσω, δύνησθε under δύω)
src = open(os.path.join(H, 'verbs/build_all.py'), encoding='utf8').read(); g = {'collections': __import__('collections'), 'CUR': ['x'], 'UNDECIDED': [], 'DECIDED': {('y', 'pia1p')}}
exec(re.search(r'def choose.*?(?=\nfrom wseeds)', src, re.S)[0], g); C = __import__('collections').Counter
for name, corpus, gen, want in (('a commoner form of another verb', {'πλάττομεν': 50}, 'πλήσσομεν', ('πλήσσομεν', 'g')), ('its own form, rarer', {'πλάττομεν': 50, 'πλήσσομεν': 1}, 'πλήσσομεν', ('πλήσσομεν', 'a')), ('with ν', {'λύουσιν': 3}, 'λύουσι', ('λύουσι', 'a'))):
    g['att_cell'] = lambda *a, c=corpus: C(c); r = g['choose'](None, 'pia', gen, '1p'); ok(f'choose(): {name}: {r}', r == want)
ok('the form it did not take is listed for a decision', g['UNDECIDED'] == [('x', 'pia1p', 'πλήσσομεν', 'πλάττομεν', 50)])
g['CUR'][0] = 'y'; g['att_cell'] = lambda *a: C({'πλάττομεν': 50}); g['choose'](None, 'pia', 'πλήσσομεν', '1p'); ok('a decided cell is not listed again', len(g['UNDECIDED']) == 1)
c, out = v.survey(S); K = v.known(); new = [k for k in out if k not in K]; gone = [k for k in K if k not in out]
ok(f'{len(new)} forms are not in their paradigm and not in form_known.tsv: {new[:6]}', not new); ok(f'{len(gone)} lines of form_known.tsv are no longer true (verb_forms.py --update): {gone[:6]}', not gone)
ok('no finite form of ἀποκτείνω is left on the list', not any(k[0] in ('ἀποκτείνω', 'ἀποκτείνυμι') for k in K))
# 24 December 2026: 49 words stood in another cell of their table; each was read, and since then none may (a wrong parse, a table under the wrong heading, or the comparison itself)
other = [k for k in out if k[3] == 'other cell']; ok(f'{len(other)} words stand in another cell of their table: read the sentence, then correct the card or the table, or enter an exception for this parse: {other[:4]}', not other)
for f, l, p, want in (('αἴσθηται', 'αἰσθάνομαι', 'aorist middle subjunctive, 3rd person singular', None), ('αἴσθηται', 'αἰσθάνομαι', 'present middle/passive subjunctive, 3rd person singular', 'other cell'), ('αἰσθάνηται', 'αἰσθάνομαι', 'present middle/passive subjunctive, 3rd person singular', None),
                      ('ἐσπείσαμεν', 'σπένδω', 'aorist middle indicative, 1st person plural', 'other cell'), ('ἄπεισιν', 'ἄπειμι', 'present active indicative, 3rd person singular', 'other cell'), ('ἄπεισιν', 'ἄπειμι', 'present active indicative, 3rd person plural', None),
                      ('συνίσασι', 'σύνοιδα', 'perfect active indicative, 3rd person plural', None), ('συνέφασαν', 'σύμφημι', 'imperfect active indicative, 3rd person plural', None), ('ἄγασαι', 'ἄγαμαι', 'present middle/passive indicative, 2nd person singular', None), ('ὑπόσχες', 'ὑπέχω', 'aorist active imperative, 2nd person singular', None),
                      ('ὑπόσχες', 'ὑπέχω', 'aorist active indicative, 2nd person singular', 'other cell'), ('ἔοικ’', 'ἔοικα', 'perfect active indicative, 3rd person singular', None), ('ἔοικ’', 'ἔοικα', 'perfect active indicative, 1st person singular', None)):
    r = v.judge(f, l, 'verb: ' + p, S); ok(f'{l}: {f} as {p} → {r}, expected {want}', (r and r[0]) == want)
CARD = {(t, d['L'][w[1]][0], w[0]): d['P'][w[2]][0] for t, d in v.texts() if t in ('rouse', 'yanzina') for w in d['W'] if w[1] is not None and w[0] in ('αἴσθηται', 'ἐσπείσαμεν', 'ἧκε')}
ok(f'cards: {CARD}', CARD.get(('rouse', 'αἰσθάνομαι', 'αἴσθηται'), '').startswith('verb: aorist middle subj') and CARD.get(('rouse', 'σπένδω', 'ἐσπείσαμεν'), '').startswith('verb: aorist active') and ('yanzina', 'ἵημι', 'ἧκε') not in CARD)
# 24 December 2026: the 636 places of the classes other form, empty cell, accent, no table, each read in its sentence (tools/stages/paradigms_audit_3_2026-12-24.md)
left = {k: [x for x in out if x[3] == k] for k in ('other form', 'empty cell', 'accent', 'no table')}
ok(f'these classes hold only the places whose text is not certain: {left}', sorted((x[0], x[1]) for l in left.values() for x in l) == [('ὑπανίημι', 'ὑπανεῖτε')])      # ἀπῄει, ἐξῄτουν corrected after the page (fourth audit); ὑποκεῖνται, τελέοις, ἡγοράσαντο corrected after the page (30 December 2026); so ἐστήκει (ἑστήκει, an exception); ὤμωξε at Cherny I 79.7 (page ᾤμοξε) is ᾤμωξε by the owner's word, 30 December 2026
# 24 December 2026, fourth audit (tools/stages/paradigms_audit_4_2026-12-24.md): the 662 words of a missing tense, mood or voice decided; what is left is doubtful Greek, waiting for the page
ng = sorted((x[0], x[1]) for x in out if x[3] == 'no group')
ok(f'the class "no group" holds only the doubtful Greek of TODO.md row 39: {ng}', ng == sorted([('εἰσωθέω', 'εἰσεώθησαν'), ('ἀμφιέννυμι', 'ἀμφιέννυντο')]))
for f, l, p, want in (('καταλελύσεται', 'καταλύω', 'future perfect middle/passive indicative, 3rd person singular', None), ('κεκλείσονται', 'κλείω', 'future perfect passive indicative, 3rd person plural', None),
                      ('ἐστόν', 'εἰμί', 'present active indicative, 3rd person dual', None), ('ἐγενέσθην', 'γίγνομαι', 'aorist middle indicative, 3rd person dual', None), ('ἐστέ', 'εἰμί', 'present active indicative, 3rd person dual', 'other cell')):
    r = v.judge(f, l, 'verb: ' + p, S); ok(f'future perfect and dual: {l} {f} as {p} → {r}, expected {want}', (r and r[0]) == want)
for l, k, want in (('θνῄσκω', 'asa3s', 'θάνῃ'), ('ἐφοράω', 'iia3s', 'ἐφεώρα'), ('ἐχθαίρω', 'iia3p', 'ἤχθαιρον'), ('κλαίω', 'fim1s', 'κλαύσομαι'), ('κλέπτω', 'aip3s', 'ἐκλάπη'), ('σφάζω', 'aip3s', 'ἐσφάγη'), ('κλίνω', 'anp', 'κλιθῆναι'), ('ὑπεροράω', 'fim3s', 'ὑπερόψεται'), ('προσκνάομαι', 'pnm', 'προσκνῆσθαι'),
                   ('συνάγω', 'ria2s', 'συνῆχας'), ('συγκαθείργω', 'aia1s', 'συγκατεῖρξα'), ('ὕω', 'iia3s', 'ὗε'), ('διακονέω', 'iia3s', 'ἐδιακόνει'), ('ἐκπληρόω', 'aia3p', 'ἐξεπλήρωσαν'), ('διαπορέω', 'psm1s', 'διαπορῶμαι'), ('διαπορέω', 'iia1p', 'διηποροῦμεν'), ('συνδέω', 'pim3p', 'συνδοῦνται'), ('χρίω', 'lim3s', 'ἐκέχριτο'),
                   ('δηϊόω', 'pia1p', 'δῃοῦμεν'), ('ληΐζομαι', 'pom3s', 'λῄζοιτο'), ('λούω', 'pim3s', 'λοῦται'), ('ὁράω', 'lia3s', 'ἑωράκει'), ('ἔξεστι', 'psa3s', 'ἐξῇ'), ('ἔξεστι', 'psa1p', ''), ('καταψάω', 'iia3s', 'κατέψη'), ('τίνω', 'aia1s', 'ἔτεισα'), ('ἀποκαθαίρω', 'iia1p', 'ἀπεκαθαίρομεν'), ('διατάττω', 'iia3s', 'διέταττε'), ('ἀμφιίσχω', 'pia1s', 'ἀμπίσχω')):
    c_ = V[l].get(k[:3], '').split('|'); x = c_[0] if len(k) == 3 else c_[['1s', '2s', '3s', '1p', '2p', '3p'].index(k[3:])]; ok(f'{l} {k}: {x}, expected {want}', x.replace('*', '') == want)
for l, k, want in (('ἄγαμαι', 'pim3s', 'ἄγαται'), ('ἀναβαίνω', 'asa3p', 'ἀναβῶσι'), ('προσέρχομαι', 'aia2s', 'προσῆλθες'), ('παρέχω', 'aom3p', 'παράσχοιντο'), ('πάσχω', 'lia1p', 'ἐπεπόνθεμεν'), ('τάσσω', 'pia2p', 'τάττετε/*τάσσετε'), ('συμμείγνυμι', 'iia1s', '*συνεμείγνυν')):      # a form of the texts is not grey because it is written there with ν, elided or before an enclitic
    x = V[l][k[:3]].split('|')[['1s', '2s', '3s', '1p', '2p', '3p'].index(k[3:])]; ok(f'{l} {k}: {x}, expected {want}', x == want)
# control of the fourth audit (Dec 24, 2026)
for l, w in (('κεράννυμι', 'κέκρανται'), ('κλαίω', 'κέκλαυνται')): x = V[l]['rim'].replace('*', '').split('|')[5].split('/'); ok(f'{l}: a vowel stem has the simple 3rd plural of the perfect: {x}', w in x and w[:2] + 'κρα' + 'μένοι εἰσί' not in x and 'κεκλαυμένοι εἰσί' not in x)
ok('ἔοικα: no dual ἔοικτον (in no text, no grammar)', 'ἔοικτον' not in json.dumps(V['ἔοικα'], ensure_ascii=False) and 'ἐοίκατον' in V['ἔοικα']['riad'])
red = [(l, g) for l in ('μιμνῄσκω', 'πιπράσκω') for g in ('fim', 'fom', 'fnm', 'fpm') if g in V[l]]; ok(f'a reduplicated future is a future perfect, not a future: {red}', not red and all(g in V[l] for l in ('μιμνῄσκω', 'πιπράσκω') for g in ('tim', 'tom', 'tnm')))
fpp = {(l, g) for l, X in V.items() for g in X if g in ('tpa', 'tpm')}; ok(f'future perfect participles: only those found in a text: {sorted(fpp)}', fpp == {('θνῄσκω', 'tpa'), ('δέω²', 'tpm'), ('μιμνῄσκω', 'tpm')})
src = [x.rstrip('\n').split('\t') for x in open(os.path.join(H, 'verbs', 'hand_groups.tsv'), encoding='utf8') if x.strip() and x[0] != '#']; bad_ = [x[0] for x in src if len(x) > 3 and re.search(r'LSJ s\.v\. (διαβουλεύομαι|παρασκηνέω|περισκέπτομαι|προσάρχω|χαρίζομαι|ἀντιπαρατάσσω|ἐγκοιμάω|ἐμπίπλημι|ἐπᾴδω|ὑπανίστημι)(?!\w)|Veitch', x[3])]; ok(f'no reference to an entry that LSJ has not, none to Veitch (not seen): {bad_}', not bad_)
add = [x.rstrip('\n').split('\t') for x in open(os.path.join(H, 'verbs', 'added_forms.tsv'), encoding='utf8') if x.strip() and x[0] != '#']
gone, plain_ = [], []; PL = dict(zip('1s 2s 3s 1p 2p 3p 1d 2d 3d m f n'.split(), [0, 1, 2, 3, 4, 5, 0, 1, 2, 0, 1, 2]))
for l, g, p_, f, kind, *_ in add:
    x = V.get(l, {}).get(g, ''); x = (x.split(',') if g[1] == 'p' else x.split('|')); x = x[PL.get(p_, 0)].split('/') if len(x) > PL.get(p_, 0) else []
    if f not in x and '*' + f not in x: gone.append((l, g, p_, f))
    elif (kind == 'corpus') != (f in x): plain_.append((l, g, p_, f, kind))
for l, g, i_, f, star_ in (('κατακρύπτω', 'aoa', 2, 'κατακρύψαι', True), ('ἕπομαι', 'pimd', 1, 'ἕπεσθον', True), ('ὁρμέω', 'iia', 0, 'ὥρμουν', True), ('δέω²', 'anp', 0, 'δεθῆναι', False), ('θνῄσκω', 'riad', 2, 'τέθνατον', False)):
    x = V[l][g].split('|')[i_].split('/'); ok(f'{l} {g}: {f} {"grey, only another cell or word has it" if star_ else "plain, this cell is attested"}: {x}', ('*' if star_ else '') + f in x)
ok(f'added_forms.tsv: every form is in its group: {gone[:5]}', not gone); ok(f'shown plain exactly when this very cell is attested: {plain_[:5]}', not plain_)
# a compound's augment never stands before the preverb, and the accent never before the augment
PRE = {'κατα': 'κατ', 'παρα': 'παρ', 'απο': 'απ', 'περι': 'περι', 'προσ': 'προσ', 'υπο': 'υπ', 'επι': 'επ', 'μετα': 'μετ', 'αντι': 'αντ', 'υπερ': 'υπερ'}; bare = lambda s: v.strip(s).lower().lstrip('*'); wrong = []
for l, X in V.items():
    pv = next((p for p in PRE if bare(l).startswith(p)), None)
    if pv and l not in ('μεταλλεύω', 'περισσεύω'): wrong += [(l, f) for g, x in X.items() if g in ('iia', 'iim', 'aia', 'aim', 'aip') for c_ in x.split('|') for f in c_.split('/') if re.match('ε' + pv, bare(f))]
ok(f'augment before the preverb: {wrong[:5]}', not wrong)
# a verb without a paradigm shows the cells its forms have in the texts, and nothing made: no star, no second ending, never beside a real paradigm
part = {l: X for l, X in V.items() if '=' in X}; ok(f'{len(part)} tables of attested cells only', len(part) > 140)
ok('nothing made in them', not [l for l, X in part.items() if '*' in ''.join(X.values()) or [k for k in X if k not in ('=', '+') and not re.fullmatch('[pifarl][isomn][amp]', k)]])
# a second present stem beside such a table (καταστρώννυμι under καταστόρνυμι, Cyr. 3.3.64) is attested cells only, too: nothing made in it, and it has no table of another kind
second = {l: X['+'].split('|') for l, X in part.items() if '+' in X}; made = [(l, b) for l, B in second.items() for b in B if not V.get(b) or '#' not in V[b] or '*' in ''.join(x for k, x in V[b].items() if k != '#') or not any(x.strip('|') for k, x in V[b].items() if k != '#')]
ok(f'the by-forms beside such tables have attested cells only: {second}; {made}', second == {'καταστόρνυμι': ['καταστρώννυμι']} and not made)
hand = {x.split('\t')[0] for f in ('hand_groups.tsv', 'cell_fixes.tsv') for x in open(os.path.join(H, 'verbs', f), encoding='utf8') if x.strip() and x[0] != '#'}; ok(f'and none of them is decided elsewhere: {sorted(hand & set(part))}', not hand & set(part))
ok('ἀνέλκω: ἀνέλκουσι and ἀνελκύσαι, no other cell', part.get('ἀνέλκω') == {'=': '1', 'pia': '|||||ἀνέλκουσι', 'ana': 'ἀνελκύσαι'}); ok('another person of such a verb is not taken for right', J('ἀνέλκει', 'ἀνέλκω', 'present active indicative, 3rd person singular'))
js = open(os.path.join(v.R, 'js/app.js'), encoding='utf8').read(); ok('the card says that it is not the whole paradigm', js.count("only: '") == 3 and "if (V['=']) h +=" in js)
for k, x in v.exceptions().items(): ok(f'form_exceptions.tsv: {k} has no reason or no parse', x.strip() and re.match('[a-z]', k[2]))
for f in fails: print('FAIL', f)
print(f'verb forms: {n} cases; {c["tokens"]} forms compared, {c["in their cell"]} in their cell, {sum(x[0] for x in out.values())} known differences; FAIL: {len(fails)}'); sys.exit(1 if fails else 0)
