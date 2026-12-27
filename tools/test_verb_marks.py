#!/usr/bin/env python3
"""Which cell of a verb table the card underlines, for every finite form and infinitive of every text (js/ptc.js, verbMarks): the one the parse of the card names, never another that is only written alike
(An. 6.3.25 ἀπῆλθον, 3rd plural: not the 1st singular), and in the table of the morphological lemma (ἀπῇσαν: ἄπειμι (εἶμι), not ἀπέρχομαι). The cells the parse allows are counted here a second time, by Tables.cells of tools/table_check.py.
A form that its cell writes otherwise (ξυν-, θέλω; ἤθροιζε beside ἥθροιζε) has a broken line and the words "in the text: …"; these must be spellings or by-forms tools/verb_forms.py knows. Participles: tools/test_ptc.py. exit 1 on a failure"""
import collections, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verb_forms as vf
from table_check import Tables, norm
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
RAW = {}
for f in os.listdir(os.path.join(R, 'data/verbs')): RAW.update({k: v for k, v in json.load(open(os.path.join(R, 'data/verbs', f), encoding='utf8')).items() if isinstance(v, dict)})
def marks(jobs):
    use = {l for j in jobs for l in j[0]}; r = subprocess.run(['node', os.path.join(R, 'tools/verb_marks_node.js')], input=json.dumps({'tables': {l: RAW[l] for l in use}, 'jobs': jobs}, ensure_ascii=False), capture_output=True, text=True, check=True); return json.loads(r.stdout)
def tables(L):
    """the tables the card opens for a finite form: that of the morphological lemma, else that of the main entry; each with its by-forms (js/app.js, verbInfo)"""
    for l in (L[0], L[7] if len(L) > 7 else None):
        if l in RAW: return [l, *[b for b in RAW[l].get('+', '').split('|') if b in RAW]]
J = collections.OrderedDict(); lost = collections.Counter()
for t, d in vf.texts():
    for w in d['W']:
        if w[1] is None or w[2] is None: continue
        P, L = d['P'][w[2]][0], d['L'][w[1]]
        if not P.startswith('verb:') or 'participle' in P: continue
        T = tables(L)
        if not T: lost[L[0]] += 1; continue
        J.setdefault((tuple(T), w[0], P, L[0]), [0, t])[0] += 1
keys = list(J); M = marks([[list(k[0]), k[1], k[2]] for k in keys]); T = Tables(); c = collections.Counter(); level = collections.Counter(); wrong, none, other, two, away = [], [], [], [], []; K = vf.known(); X = vf.exceptions()
for k, m in zip(keys, M):
    num = J[k][0]; lem, form, parse = k[3], k[1], k[2]; z = T.cells(lem, parse)
    if not m:
        if z and any(z[0].get(w) for w in z[1]): none.append(k[1:])
        c['no such cell in the table'] += num; continue
    want = {w for w in z[1]} if z else set(); got = {x['g'] + ('' if x['g'][1] == 'n' else str(x['i'])) for x in m}
    if not got <= want: wrong.append((*k[1:], got, want))
    if len(got) > 1: two.append((*k[1:], sorted(got)))
    c['marked'] += num; level[m[0]['as']] += num
    if m[0]['as'] < 2 and vf.judge(form, lem, parse, T) is not None and (lem, norm(form), parse[6:]) not in X and not any(q[:3] == (lem, norm(form), parse[6:]) for q in K): other.append(k[1:])
    if ' (εἶμι)' in lem or lem == 'εἶμι': away += [k[1:]] if k[0][0] != lem else []; c['forms of εἶμι and its compounds, in their own table'] += num
ok(f'no cell but those the parse allows {wrong[:3]}', not wrong); ok(f'a mark wherever the table has the cell {none[:3]}', not none); ok(f'one cell for a word {two[:3]}', not two); ok(f'a cell that writes another form is a known one {other[:3]}', not other); ok(f'εἶμι in its own table {away[:3]}', not away)
def one(L, form, parse): return [[x['s'], x['g'], x['i'], x['v'], x['as']] for x in marks([[L, form, 'verb: ' + parse]])[0]]
A, B = ['ἀπέρχομαι', 'ἄπειμι (εἶμι)'], ['ἄπειμι (εἶμι)']; pl, sg = '3rd person plural', '1st person singular'
ok('ἀπῆλθον, 3rd plural', one(A, 'ἀπῆλθον', 'aorist active indicative, ' + pl) == [[0, 'aia', 5, [0], 5]]); ok('ἀπῆλθον, 1st singular', one(A, 'ἀπῆλθον', 'aorist active indicative, ' + sg) == [[0, 'aia', 0, [0], 5]])
ok('ἀπῇσαν: its cell, the first of two forms', one(B, 'ἀπῇσαν', 'imperfect active indicative, ' + pl) == [[0, 'iia', 5, [0], 5]]); ok('... beside ἀπέρχομαι in the by-form', one(A, 'ἀπῇσαν', 'imperfect active indicative, ' + pl) == [[1, 'iia', 5, [0], 5]])
ok('λέγω indicative and subjunctive', [one(['λέγω'], 'λέγω', f'present active {m}, ' + sg)[0][1] for m in ('indicative', 'subjunctive')] == ['pia', 'psa']); ok('movable ν, elision, grave, enclitic', [one(['λέγω'], f, 'aorist active indicative, 3rd person singular')[0][1:3] for f in ('εἶπε', 'εἶπεν', 'εἶπ’', 'εἶπέ')] == [['aia', 2]] * 4)
ok('δέῃ: active subjunctive', [x[1] for x in one(['δέω'] if 'δέω' in RAW else [next(l for l in RAW if l.startswith('δέω'))], 'δέῃ', 'present active subjunctive, 3rd person singular')] == ['psa'])
ok('no finite form: nothing', one(A, 'ἀπελθών', 'aorist active participle, nominative singular masculine') == [] and one(A, 'ἀπῆλθον', '') == [])
ok('infinitive', one(B, 'ἀπιέναι', 'present active infinitive') == [[0, 'pna', 0, [0], 5]]); ok('a form the cell does not have: the whole cell, said so', one(['συνίημι'], 'ξυνίησι', 'present active indicative, 3rd person singular')[0][4] == 0)
ok('only the accent or the breathing differs: not shown as the form of the text', one(['ἀθροίζω'], 'ἤθροιζεν', 'imperfect active indicative, 3rd person singular')[0][4] == 1 == one(['ἀφίημι'], 'ἀφίῃ', 'present active subjunctive, 3rd person singular')[0][4]); ok('an enclitic is no other form', all(one(['εἰμί'], f, 'present active indicative, 3rd person singular')[0][4] in (3, 4, 5) for f in ('ἐστιν', 'ἐστι', 'ἔστιν', 'ἔστι', 'ἐστὶ', 'ἐστίν')))
print(f'cells marked in the verb tables: {n} cases, {len(keys)} different forms, ' + ', '.join(f'{k} {v}' for k, v in c.items()) + f'; same form {level[5]}, but for ν or an enclitic accent {level[4]}, enclitic without accent {level[3]}, elided {level[2]}; shown with a broken line and the form of the text: other accent or breathing {level[1]}, other spelling or form {level[0]}; no table at all {sum(lost.values())}; FAIL: {bad}'); sys.exit(1 if bad else 0)
