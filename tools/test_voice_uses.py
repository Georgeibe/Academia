#!/usr/bin/env python3
"""διαλέγω "sort" and διαλέγομαι "converse" (tools/voice_uses.py, voice_heads.tsv): the register follows from the answers of the readers, a broken answer is refused, the paradigm holds no form of another verb, the lexicon has both words with their forms, examples and meanings and ties them to each other.
The card and the tables: ONLY_VOICE=1 python3 tools/test_browser.py. exit 1 on a failure"""
import copy, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import voice_uses as v, infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
J = lambda f: json.load(open(os.path.join(v.e.R, 'data', f), encoding='utf8'))
D = {t: inf.data(t) for t in v.TEXTS}; H = v.heads(); A, w = v.answers(); R = v.rows(v.FILE); ok(f'the kept answers {w[:2]}', not w); z = v.check(R, D, A, H); ok(f'the register {z[:3]}', not z)
ok('all the texts of the site are read', {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(v.e.R, 'data', '*.json')) if '"pages"' in open(f, encoding='utf8').read(400000)} <= set(v.TEXTS) | {'cherny-ru', 'compose'} and all(sum(d['L'][x[1]][0] in H for x in d['W'] if x[1] is not None) == sum(r[1] == t for r in R) for t, d in D.items()))
i = {(r[1], r[2], r[3].split('#')[0]): r[4] for r in R}
for q, want in ((('oeconomicus', '8.9', 'διαλέγειν'), 'a'), (('memorabilia-4', '5.12', 'διαλέγοντας'), 'a'), (('memorabilia-4', '5.12', 'διαλέγεσθαι'), 'm'), (('phaedo', '84.3', 'διελεγέσθην'), 'm'), (('sophist', '218.1', 'διείλεγμαι'), 'm'), (('parmenides', '126.3', 'διελέχθησαν'), 'm'), (('protagoras', '335.2', 'διαλέξομαι'), 'm')): ok(f'{q}: {i.get(q)}', i.get(q) == want)
ok('διείπομεν is not a form of διαλέγω', all(d['L'][x[1]][0] == 'διεῖπον' for d in D.values() for x in d['W'] if x[0] == 'διείπομεν'))
for p, k in (('verb: aorist passive infinitive', 'm'), ('verb: present active participle, accusative plural masculine', 'a'), ('verb: present middle/passive infinitive', 'm'), ('verb: future middle indicative, 1st person singular', 'm')): ok(p, v.voice(p) == k)
def broken(why, f): B = copy.deepcopy(A); f(B); ok(f'noticed: {why}', bool(v.check(R, D, B, H)))
k = 'oeconomicus.8.9.28'; broken('one reader says converse', lambda B: B[0][k].__setitem__(0, 'C')); broken('both say converse for an active form', lambda B: [b[k].__setitem__(0, 'C') for b in B]); broken('a true passive', lambda B: [b['phaedo.84.3.35'].__setitem__(0, 'V') for b in B]); broken('no certainty', lambda B: B[1][k].__setitem__(2, '')); broken('an answer lost', lambda B: B[0].pop(k)); broken('another word at the number', lambda B: B[0][k].__setitem__(1, '14:πυροὺς'))
ok('noticed: a line changed', bool(v.check([[*R[0][:4], 'a', *R[0][5:]], *R[1:]], D, A, H))); ok('data/voice.json is made from the headwords', J('voice.json') == H)
V = {}; [V.update(json.load(open(f, encoding='utf8'))) for f in glob.glob(os.path.join(v.e.R, 'data', 'verbs', '*.json'))]; T = V['διαλέγω']; s = json.dumps(T, ensure_ascii=False)
ok('no form of διεῖπον or διαιρέω in the table of διαλέγω', 'διείπομεν' not in s and 'διῄρηντο' not in s and 'διῃρη' not in s)
ok('principal parts of διαλέγομαι', T['fim'].startswith('διαλέξομαι|') and T['aip'].startswith('διελέχθην|') and T['rim'].startswith('διείλεγμαι|') and T['fip'].startswith('διαλεχθήσομαι|') and T['lim'].split('|')[2] == 'διείλεκτο'); ok('the aorist of διαλέγω', T['aia'] == '*διέλεξα|*διέλεξας|*διέλεξε|*διελέξαμεν|*διελέξατε|*διέλεξαν' and T['apa'].startswith('διαλέξας'))
X = J('lexicon.json'); L = {h[0]: h for h in X['h']}; at = lambda f: [X['h'][q][0] for q in X['f'].get(f, [])]
ok('two headwords, tied', L['διαλέγομαι'][1:7] == ['διαλέγομαι', 'verb', *H['διαλέγω']['m'][1:], 245] and L['διαλέγω'][1:7] == ['διαλέγω', 'verb', *H['διαλέγω']['a'][1:], 3] and X.get('v') == {'διαλέγομαι': 'διαλέγω'})
for f, want in (('διελεχθη', ['διαλέγομαι', 'διαλέγω']), ('διειλεγμαι', ['διαλέγομαι', 'διαλέγω']), ('διαλεγοντασ', ['διαλέγω']), ('διαλεγεσθαι', ['διαλέγομαι', 'διαλέγω'])): ok(f'{f}: {at(f)}', at(f) == want)
E_ = J('lexex.json'); ok('examples of each word', E_['διαλέγω'] and all(x[3] in ('διαλέγειν', 'διαλέγοντας') for x in E_['διαλέγω']) and len(E_['διαλέγομαι']) == 8 and all(x[3] not in ('διαλέγειν', 'διαλέγοντας') for x in E_['διαλέγομαι']))
print(f'διαλέγω, διαλέγομαι: {len(R)} forms, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
