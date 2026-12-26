#!/usr/bin/env python3
"""Tests of tools/infinitives.py: a small text of its own, each fault once, then the real register."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
# βούλεται τὸν παῖδα ἐλθεῖν καὶ τὴν πόλιν λαβεῖν | δοκεῖ φίλος εἶναι
W = 'βούλεται τὸν παῖδα ἐλθεῖν καὶ τὴν πόλιν λαβεῖν δοκεῖ φίλος εἶναι'.split(); PA = ['verb: present indicative', 'adjective: accusative singular masculine', 'noun: accusative singular masculine', 'verb: aorist infinitive active', 'conjunction', 'adjective: nominative singular masculine']
IX = [0, 1, 2, 3, 4, 1, 2, 3, 0, 5, 3]; LE = [['x'], ['ὁ']]
def text(C): return {'t': {'pages': [[1, [[1, '', [1, 8]], [2, '', [9, 11]]]]], 'W': [[w, 1 if w in ('τὸν', 'τὴν') else 0, k] for w, k in zip(W, IX)], 'P': [[p] for p in PA], 'L': LE, 'C': C}}
A = [3, 'aci', [1, 2], [0]]; N = [10, 'nci', [9], [8]]
def rows(**k):
    r = {'a': ['t', '1.1', 'ἐλθεῖν', 'aci', 'C', 'acc', 'βούλεται', 'added', 'aci C acc', 'aci C acc', '', ''], 'b': ['t', '1.1', 'λαβεῖν', '-', 'C', 'same', 'βούλεται', 'no mark', '- C same', '- C same', '', ''], 'c': ['t', '1.2', 'εἶναι', 'nci', 'O', 'nomp', 'δοκεῖ', 'added', 'nci O nomp', 'nci O nomp', '', '']}
    for x, (i, v) in k.items(): r[x] = r[x][:i] + [v] + r[x][i + 1:]
    return list(r.values())
P = lambda R, C=(A, N): inf.problems(R, text(list(C))); has = lambda g, w: any(w in x[0] for x in g)
ok('the sound text', P(rows()) == [])
ok('an infinitive without a line', has(P(rows()[:1] + rows()[2:]), 'without a line'))
ok('a mark lost in the text', has(P(rows(), [N]), 'not that of the text'))
ok('a mark in the text that the register does not have', has(P(rows(), [A, N, [7, 'aci', [5, 6], [0]]]), 'not that of the text'))
ok('object taken for a subject: aci with "same"', has(P(rows(a=(5, 'same'))), 'aci without a subject'))
ok('a subject in the accusative left without a mark', has(P(rows(b=(5, 'acc'))), 'no mark'))
ok('nci of a verb of will', has(P(rows(c=(4, 'C'))), 'nci without'))
ok('nci with an accusative', has(P(rows(), [A, [10, 'nci', [2], [8]]]), 'words of the mark'))
ok('aci whose words have no accusative', has(P(rows(), [[3, 'aci', [4], [0]], N]), 'words of the mark'))
ok('status against mark', all(has(P(rows(**k)), 'status against mark') for k in (dict(b=(7, 'added')), dict(a=(7, 'no mark')), dict(a=(7, 'taken out')))))
ok('not read by two', has(P(rows(b=(9, ''))), 'not read by two')); ok('open without the two readings', has(P(rows(b=(7, 'open'))), 'open without'))
ok('unknown code', has(P(rows(b=(4, 'Q'))), 'unknown code')); ok('the same word twice', has(P(rows() + rows()[:1]), 'twice')); ok('a word that is not there', has(P(rows(a=(2, 'ἐλθεῖν#2'))), 'no such word'))
ok('a word that is no infinitive', has(P(rows(b=(2, 'πόλιν'))), 'no infinitive'))
# an accusative predicate or participle shows a subject that is left out: aci with the note accp
B = [7, 'aci', [6], [0]]
ok('aci with the subject left out (accp) is sound', P(rows(b=(3, 'aci'), ) [:1] + [['t', '1.1', 'λαβεῖν', 'aci', 'C', 'accp', 'βούλεται', 'added', '- C accp', '- C accp', '', '']] + rows()[2:], [A, B, N]) == [])
ok('accp with an article among the words', has(P([rows()[0], ['t', '1.1', 'λαβεῖν', 'aci', 'C', 'accp', 'βούλεται', 'added', '- C accp', '- C accp', '', ''], rows()[2]], [A, [7, 'aci', [5, 6], [0]], N]), 'no agreeing predicate'))
ok('both readers agree, the code of the line is another', has(P(rows(b=(5, 'dat'))), 'two readers agree'))
ok('accp of two readers without a mark', has(P(rows(b=(5, 'accp'))), 'left out and no mark'))
ok('accp where another mark stands (πρίν, ὥστε, article) needs no aci', not has(inf.problems([['t', '1.1', 'λαβεῖν', 'art_inf', 'A', 'accp', '-', 'marked before', '- A accp', '- A accp', '', '']], {'t': text([[7, 'art_inf', [5], []]])['t']}), 'left out'))
# the list of finished books stands apart from the register: a book that vanishes there is an error, and the other way round
BK = {'t': ('9', 'dir')}
ok('a finished book is gone from the register', has(inf.missing([], BK), 'finished book has no lines'))
ok('a book in the register that is not in the list', has(inf.missing(rows(), {}), 'not in the list of finished books'))
ok('register and list agree', inf.missing(rows(), BK) == [])
# the reader columns must say what the saved answers say
AN = {('t', 3): {1: 'aci C acc', 2: 'aci C acc'}, ('t', 7): {1: '- C same', 2: '- C same'}, ('t', 10): {1: 'nci O nomp', 2: 'nci O nomp'}}
T1 = text([A, N]); ch = lambda **k: {x: {**v, **k.get(f'w{x[1]}', {})} for x, v in AN.items()}
ok('columns as answered', inf.unlike(rows(), T1, AN) == [])
ok('a reader said something else', has(inf.unlike(rows(), T1, ch(w7={2: 'aci C acc'})), 'not the saved answer'))
ok('a reader was not sure, the register is silent about it', has(inf.unlike(rows(), T1, ch(w7={1: '- C same ?'})), 'not the saved answer'))
ok('a column without an answer', has(inf.unlike(rows(), T1, {k: v for k, v in AN.items() if k[1] != 7}), 'not the saved answer'))
ok('an answer without a line', has(inf.unlike(rows()[:2], T1, AN), 'answer without a line'))
ok('an answer of the third reader left out', has(inf.unlike(rows(), T1, ch(w10={3: '- O imp'})), 'not the saved answer'))
# other works: the number of a book is no name of a text
def no(f):
    try: f(); return False
    except ValueError: return True
ok('three first books in one folder, each under its own name', inf.names({t: (t, 'x') for t in ('anabasis-1', 'memorabilia-1', 'cyropaedia-1', 'crito')}) == {'x': {t: t for t in ('anabasis-1', 'memorabilia-1', 'cyropaedia-1', 'crito')}})
ok('the bare number 1 for Memorabilia I is refused', no(lambda: inf.names({'memorabilia-1': ('1', 'infinitives_9')})))
ok('... also in a folder of the Anabasis', no(lambda: inf.names({'anabasis-1': ('1', 'infinitives_1'), 'memorabilia-1': ('1', 'infinitives_1')})))
ok('one prefix for two texts is refused, by a further reading too', no(lambda: inf.names({'crito': ('crito', 'x')}, [('ion', 'crito', 'x')])))
ok('ids: Anabasis, a Stephanus page, a page with a letter', [inf.place(k, {'4': 'anabasis-4', 'crito': 'crito', 'memorabilia-1': 'memorabilia-1'}) for k in ('4.5.20.11', 'crito.45.4.3', 'memorabilia-1.1.1.2', 'ion.530.1.1')] == [('anabasis-4', '5.20', 11), ('crito', '45.4', 3), ('memorabilia-1', '1.1', 2), None] and inf.ident('crito', '45.4', 3) == 'crito.45.4.3')
ok('an open place of another work needs its line too', has(inf.unasked([['memorabilia-1', '1.1', 'εἶναι', '-', 'O', 'acc', '-', 'open', '', '', '', '']]), 'open_readings'))
# the real register
L = inf.lines(); BK, FI = inf.books(); T = {t: inf.data(t) for t in BK}; g = inf.everything(L, T); ok(f'the real register: {g[:3]}', g == [])
SEVEN = [f'anabasis-{n}' for n in range(1, 8)]; ok('all seven books of the Anabasis, in the list, the register and the demand', SEVEN == inf.required() == [t for t in BK if t.startswith('anabasis')] and set(SEVEN) <= {r[0] for r in L} and len(L) >= 2313)
ok('the data holds no further book of a complete work', all(sum(f.startswith(w + '-') and f.endswith('.json') for f in os.listdir(os.path.join(inf.R, 'data'))) in (n, 0 if n == 1 else n) for w, n in inf.COMPLETE.items()))
for t in SEVEN: ok(f'{t} gone from the register and from the list at once', has(inf.everything([r for r in L if r[0] != t], {k: d for k, d in T.items() if k != t}, ({k: v for k, v in BK.items() if k != t}, FI)), 'gone from the list'))
ok('the register without book II', has(inf.everything([r for r in L if r[0] != 'anabasis-2'], T), 'finished book has no lines'))
ok('the list names a book of which the register has nothing', has(inf.missing(L, {**BK, 'anabasis-8': ('8', '-')}), 'finished book has no lines'))
x = next(k for k, r in enumerate(L) if r[8] and r[9]); ok('one reader column of the real register changed', has(inf.everything(L[:x] + [L[x][:8] + ['aci S acc ?'] + L[x][9:]] + L[x + 1:], T), 'not the saved answer'))
x = next(k for k, r in enumerate(L) if r[5] == 'accp'); ok('an open place that open_readings.tsv does not know', has(inf.unasked([['anabasis-1', '1.1', 'παρεῖναι', '-', 'C', 'acc', '-', 'open', '', '', '', '']]), 'open_readings')); # words, forms and members of the marks agree; one word of the real data changed is noticed
import copy
def spoil(t, sec, w, f):
    d = copy.deepcopy(T[t]); a, b = inf.sections(d)[sec]; i = inf.one(d['W'], a, b, w); f(d, i); return inf.fit(L, {**T, t: d})
ok('words, forms and members of all marks agree', inf.fit(L, T) == [])
ok('a subject called object', has(spoil('anabasis-4', '1.22', 'ἡμᾶς', lambda d, i: d.update(R=d['R'][:i] + 'o' + d['R'][i + 1:])), 'the member of a word'))
ok('the nominative of a personal construction called S', has(spoil('anabasis-6', '3.19', 'στράτευμα', lambda d, i: d.update(R=d['R'][:i] + 'S' + d['R'][i + 1:])), 'the member of a word'))
ok('a nominative in an aci', has(spoil('anabasis-4', '1.22', 'ἡμᾶς', lambda d, i: d['P'].__setitem__(d['W'][i][2], ['personal pronoun: nominative plural'])), 'a word in the nominative'))
ok('a conjunction among the words', has(spoil('anabasis-4', '1.22', 'ἡμᾶς', lambda d, i: next(c for c in d['C'] if c[1] == 'aci' and i in c[2])[2].append(i + 1)), 'a conjunction'))
ok('ὥστε with a second word', has(spoil('anabasis-2', '4.26', 'Πέρσην', lambda d, i: next(c for c in d['C'] if c[1] == 'hoste_inf' and abs(c[0] - i) < 3)[2].append(i)), 'alone for its word'))
x = next(k for k, r in enumerate(L) if r[7] == 'marked before'); ok('a function not determined', has(inf.fit(L[:x] + [L[x][:4] + ['·'] + L[x][5:]] + L[x + 1:], T), 'not determined'))
ok('CP of the data emptied', has(inf.everything(L, {t: {**d, 'CP': []} for t, d in T.items()}), 'CP of the data'))
ok('a settled accp turned into something else', has(inf.reread(L[:x] + [L[x][:5] + ['same'] + L[x][6:]] + L[x + 1:], T), 'second reading'))
ok('an answer file changed since it was recorded', has(inf.files({k: '0' * 12 for k in FI}), 'changed since')); ok('an answer file that is not in the list', has(inf.files({}), 'not in the list'))
K = {tuple(r[:3]): r for r in L}
for k, m, s in ((('anabasis-1', '1.1', 'παρεῖναι'), 'aci', 'acc'), (('anabasis-1', '2.9', 'οἰκοδομῆσαι'), 'nci', 'nom'), (('anabasis-1', '3.11', 'εἶναι#2'), '-', 'imp'), (('anabasis-1', '6.3', 'ὑποδέχεσθαι'), '-', 'dat'), (('anabasis-3', '3.16', 'σφενδονᾶν'), '-', 'same'), (('anabasis-2', '4.3', 'μένειν'), '-', 'obj')): ok(f'{k}: {K.get(k, ["none"])[3:6]}', K.get(k) and K[k][3] == m and K[k][5] == s)
print(f'infinitives: {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
