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
ok('aci with the subject left out (accp) is sound', P(rows(b=(3, 'aci'), ) [:1] + [['t', '1.1', 'λαβεῖν', 'aci', 'C', 'accp', 'βούλεται', 'added', 'aci C accp', 'aci C accp', '', '']] + rows()[2:], [A, B, N]) == [])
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
SEVEN = [f'anabasis-{n}' for n in range(1, 8)]; ok('all seven books of the Anabasis, in the list, the register and the demand', SEVEN == [t for t in inf.required() if t.startswith('anabasis')] == [t for t in BK if t.startswith('anabasis')] and set(SEVEN) <= {r[0] for r in L} and len(L) >= 2313)
ok('the data holds no further book of a complete work', all(sum(f.startswith(w + '-') and f.endswith('.json') for f in os.listdir(os.path.join(inf.R, 'data'))) in (n, 0 if n == 1 else n) for w, n in inf.COMPLETE.items()))
ok('the Crito and the Euthyphro are demanded too', {'crito', 'euthyphro'} <= set(inf.required()))
for t in inf.required(): ok(f'{t} gone from the register and from the list at once', has(inf.everything([r for r in L if r[0] != t], {k: d for k, d in T.items() if k != t}, ({k: v for k, v in BK.items() if k != t}, FI)), 'gone from the list'))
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
# what the independent review of 26 December 2026 could change without a test noticing it
ok('two readers agree and an older mark says something else', has(P([['t', '1.1', 'ἐλθεῖν', 'aci', 'S', 'acc', 'βούλεται', 'marked before', 'aci C acc', 'aci C acc', '', '']] + rows()[1:]), 'says something else'))
ok('the third reader decided and the line says something else', has(P(rows(a=(10, 'aci S acc'))), 'says something else')); _n = [rows(a=(10, 'aci S acc'))[0][:11] + ['any note']] + rows()[1:]; _k = lambda *v: inf.problems(_n, text([A, N]), {('t', '1.1', 'ἐλθεῖν', 'code', *v): 'x'}); ok('... a free note excuses nothing; only a decision for exactly these two values', has(P(_n), 'says something else') and not has(_k('aci S acc', 'aci C acc'), 'says something else') and has(_k('aci S nom', 'aci C acc'), 'says something else') and has(_k('aci S acc', 'aci O acc'), 'says something else'))
ok('a governing word that is not in the section, or twice', all(has(P(rows(a=(6, g_))), 'no such governing word') for g_ in ('δοκεῖ', 'βούλεται βούλεται', '')))
keep = inf.saved; line = lambda k_, m='aci', f='C', s_='acc': [k_, m, f, s_, '', '', '1', '']
def ans(L_, extra=()):
    inf.saved = lambda f: L_.get(f, [])
    try: return inf.answers({'t': ('t', 'x')}, text([A, N]), extra)
    finally: inf.saved = keep
says = lambda a_, w: any(isinstance(k_[0], str) and w in k_[0] for k_ in a_)
ok('answers: read as they are', ans({'x': [(1, line('t.1.1.4')), (2, line('t.1.1.4'))]}) == {('t', 3): {1: 'aci C acc', 2: 'aci C acc'}})
ok('answers: no such text, section, word', all(says(ans({'x': [(1, line(i_))]}), w_) for i_, w_ in (('u.1.1.4', 'no such text'), ('t.9.9.4', 'no such text'), ('t.1.1.9', 'no such word'), ('t.1.1.0', 'no such word'))))
ok('answers: one reader twice', says(ans({'x': [(1, line('t.1.1.4')), (1, line('t.1.1.4', '-'))]}), 'two answers')); ok('... a further reading does not overrule the first two readers', says(ans({'x': [(1, line('t.1.1.4'))], 'y': [(1, line('t.1.1.4', '-'))]}, [('t', 't', 'y')]), 'two answers'))
ok('... only its third reader decides anew', ans({'x': [(3, line('t.1.1.4'))], 'y': [(3, line('t.1.1.4', '-'))]}, [('t', 't', 'y')]) == {('t', 3): {3: '- C acc'}})
x = next(k for k, r in enumerate(L) if r[0] == 'anabasis-1' and r[5] == 'acc' and r[8] and inf.reread(L[:k] + [r[:5] + ['same'] + r[6:]] + L[k + 1:], T)); ok('a subject expressed according to the second reading, and the register says otherwise', has(inf.reread(L[:x] + [L[x][:5] + ['same'] + L[x][6:]] + L[x + 1:], T), 'second reading'))
x = next(k for k, r in enumerate(L) if r[7] == 'open'); ok('everything() asks for the readings of open places', has(inf.everything(L[:x] + [L[x][:2] + ['ἀγνοεῖν'] + L[x][3:]] + L[x + 1:], T), 'open_readings')); ok('an open note without the readings', has(inf.unasked([L[x][:11] + ['open: ?']], {(f'An. {L[x][0][-1]}.{L[x][1]}', L[x][2].split('#')[0])}), 'without the two readings'))
d1 = copy.deepcopy(T['anabasis-4']); d1['R'] = d1['R'][:d1['C'][next(k for k, c in enumerate(d1['C']) if c[1] == 'aci')][2][0]] + 'o' + d1['R'][d1['C'][next(k for k, c in enumerate(d1['C']) if c[1] == 'aci')][2][0] + 1:]; ok('everything() asks for the agreement of words and members', has(inf.everything(L, {**T, 'anabasis-4': d1}), 'the member of a word'))
x = next(k for k, r in enumerate(L) if r[3] == 'art_inf'); ok('an articular infinitive with another function', has(inf.fit(L[:x] + [L[x][:4] + ['O'] + L[x][5:]] + L[x + 1:], T), 'function and mark')); ok('function A without the article', has(inf.fit([['anabasis-1', '1.1', 'παρεῖναι', 'aci', 'A', 'acc'] + L[0][6:]], T), 'function and mark'))
mark = lambda q: lambda d, i: next(c for c in d['C'] if c[1] == q and i in c[2])
ok('no word of the mark is a subject', has(spoil('anabasis-4', '1.22', 'ἡμᾶς', lambda d, i: d.update(R=''.join('P' if j in mark('aci')(d, i)[2] else m for j, m in enumerate(d['R'])))), 'no word of the mark is a subject'))
ok('the infinitive among its own words', has(spoil('anabasis-4', '1.22', 'ἡμᾶς', lambda d, i: mark('aci')(d, i)[2].append(mark('aci')(d, i)[0])), 'among the words of the mark'))
ok('a genitive among the words', has(spoil('anabasis-5', '7.13', 'τινες', lambda d, i: mark('nci')(d, i)[2].append(i - 1)), 'a genitive'))
ok('the article of a word left out', has(spoil('anabasis-7', '3.29', 'οἰνοχόον', lambda d, i: mark('aci')(d, i)[2].remove(i - 1)), 'the article of a word'))
ok('a text without sentence members is no reason to skip the words', has(inf.fit(L, {**T, 'anabasis-4': {k: v for k, v in d1.items() if k != 'R'} | {'P': [[p[0].replace('accusative', 'nominative')] for p in d1['P']]}}), 'a word in the nominative'))
ok('a folder of the list that is gone is a finding, not a crash', has(inf.files({'infinitives_none/r1.ans.tsv': '0'}), 'or is gone'))
import json, tempfile
with tempfile.TemporaryDirectory() as tmp:
    old, inf.R = inf.R, tmp; q_ = os.path.join(tmp, 'tools', 'stages', 'z', 'sub'); os.makedirs(q_); open(os.path.join(q_, 'r1.ans.tsv'), 'w').close(); deep = inf.on_disk('z', True); flat = inf.on_disk('z'); inf.R = old
ok('an answer file in a subfolder is seen', deep == [os.path.join('sub', 'r1.ans.tsv')] and flat == [])
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, 'tools')); full = ['crito 45.4', 'εἶναι', 'a quotation', 'the question', 'one reading', 'the other', 'the data', 'who', '2026-12-26']; got = []
    for v in (full, full[:5], full[:5] + [''] + full[6:]):
        with open(os.path.join(tmp, 'tools', 'open_readings.tsv'), 'w', encoding='utf8') as f_: f_.write('\t'.join(v) + '\n')
        old, inf.R = inf.R, tmp; got.append(has(inf.unasked([['crito', '45.4', 'εἶναι', '-', 'O', 'acc', '-', 'open', '', '', '', 'open: ' + 'x' * 30]]), 'not in open_readings')); inf.R = old
ok('a line of open_readings.tsv counts only with all its nine fields', got == [False, True, True])
inf.COMPLETE.pop('parmenides'); rq_ = [*inf.required()]; inf.COMPLETE['parmenides'] = 1; ok('another finished work may join the demand', 'parmenides' not in rq_ and [*inf.required()] == [*rq_, 'parmenides'])   # the last finished work, taken out and joined again
# the whole way of another work through infinitives_pack.py, without the tree: two texts whose books and sections have the same numbers
import contextlib, io, infinitives_pack as pk
OW = ['memorabilia-1', 'cyropaedia-1']
# the two texts as they stood before they were read: false marks are drawn only for a work whose infinitives are not yet read, so the marks that the reading added (register: added) are taken out for this whole part, as for the Gorgias below (31 December 2026)
data_ow = inf.data
def before_reading(t_):
    d_ = data_ow(t_)
    if t_ not in OW: return d_
    S_ = inf.sections(d_); a_ = {(inf.one(d_['W'], *S_[r_[1]], r_[2]), q_) for r_ in L if r_[0] == t_ and r_[7] == 'added' for q_ in r_[3].split('+')}
    return {**d_, 'C': [c_ for c_ in d_['C'] if (c_[0], c_[1]) not in a_]}
ok('the state before the reading: marks taken out of both texts', all(len(data_ow(t_)['C']) - len(before_reading(t_)['C']) > 30 for t_ in OW)); inf.data = before_reading
def run(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as o: f(*a)
    return o.getvalue()
with tempfile.TemporaryDirectory() as tmp:
    pk.trees = lambda: {}; run(pk.pack, tmp, OW); I_, by_, D_ = pk.load(tmp)
    ok('each infinitive its own id, though the numbers of book and section are the same', len(by_) == len(I_) and {x['t'] for x in I_} == set(OW) and len({k.split('.', 1)[1] for k in by_}) < len(by_) and all(inf.place(k, {t: t for t in OW}) == (x['t'], x['sec'], x['i'] - pk.inf_sec(x)[0] + 1) for k, x in by_.items()))
    # every infinitive in the sheets of both readers, the controls mostly different
    M_ = [x for x in I_ if x['cls'] == 'M']; key_ = json.load(open(os.path.join(tmp, 'controls.json'))); import re
    import random; sheets = {n_: sum((re.findall(r'^- \[(.*?)\]', open(os.path.join(tmp, f), encoding='utf8').read(), re.M) for f in sorted(os.listdir(tmp)) if re.fullmatch(rf'r{n_}p\d+\.md', f)), []) for n_ in (1, 2)}
    ok(f'both readers get every infinitive once, the {len(M_)} old marks too, in {len(key_["1"]["packs"])} packages', all(sorted(v) == sorted(by_) for v in sheets.values()) and len(M_) > 100 and len(key_['1']['packs']) > 3)
    for kind in ('hidden', 'wrong', 'false'): a_, b_ = (set(key_[n_][kind]) for n_ in ('1', '2')); ok(f'controls "{kind}": as many for each reader ({len(a_)}), some common ({len(a_ & b_)}), most of them not', len(a_) == len(b_) and 0 < len(a_ & b_) <= len(a_) / 3 and a_ & b_ <= set(key_['both']))
    # the sheets themselves show what the key says
    shown_ = {n_: dict(re.findall(r'^- \[(.*?)\] .*? · now: (.*)$', ''.join(open(os.path.join(tmp, f), encoding='utf8').read() for f in os.listdir(tmp) if re.fullmatch(rf'r{n_}p\d+\.md', f)), re.M)) for n_ in (1, 2)}
    num_ = lambda x, js: ','.join(str(j - pk.inf_sec(x)[0] + 1) for j in js) or '-'; mk_ = lambda x: '; '.join(f'{pk.SHORT.get(c[1], c[1])} words {num_(x, c[2])} governor {num_(x, c[3])}' for c in x['marks']) or 'none'
    def fits_(n_, i, t_):
        x = by_[i]; K_ = key_[str(n_)]
        if i in K_['hidden']: return t_ == 'none' != mk_(x)
        if i in K_['wrong']: return f"aci words {num_(x, x['near'])} " in t_ and t_ != mk_(x) and not set(x['near']) & {j for c in x['marks'] for j in c[2]}
        if i in K_['false']: return mk_(x) == 'none' and t_ == f"{x['fk'][0]} words {num_(x, x['fk'][1])} governor {num_(x, x['fk'][2])}"
        return t_ == mk_(x)
    ok('hidden marks are hidden, wrong words wrong, false marks shown, all others as in the data', all(fits_(n_, i, t_) for n_ in (1, 2) for i, t_ in shown_[n_].items()) and all(len(v) == len(by_) for v in shown_.values()))
    tl_, tn_ = pk.tells(tmp); ok(f'no technical trait tells a false mark from a true one {[(k_, v_) for k_, v_ in tl_.items() if abs(v_[0] - v_[1]) > .27]} {tn_}', all(abs(a_ - b_) <= (.15 if k_[0] == 'aci' else .27) for k_, (a_, b_) in tl_.items()) and min(tn_['aci'] + tn_['nci']) >= 10)
    ok('a governing word of a false mark can govern; only an nci is without words', all((not x['fk'][2] or inf.governs(D_[x['t']], x['fk'][2][0])) and (x['fk'][1] or x['fk'][0] == 'nci') for x in I_ if 'fk' in x) and all('fk' in by_[i] for n_ in '12' for i in (*key_[n_]['false'], *key_[n_]['wrong'])))
    nf_ = [dict(x) for x in I_ if x['cls'] == 'N' and 'fk' not in x]; few_ = [pk.traits(nf_[0], D_, [], [])] * 9 + [{**pk.traits(nf_[0], D_, [], []), 'governor': 'a kind that does not exist'}]
    ok('a place that offers no such mark is no control: none of another kind in its stead', pk.like(nf_[:200], [({k_: 'a kind that does not exist' for k_ in few_[0]}, (9, 9, 9, 9))], 5, D_, 'aci', random.Random(1)) == [] and 1 <= len(pk.like([dict(x) for x in nf_[:200]], [t_ for x in M_ for c in x['marks'] if c[1] == 'aci' for t_ in [(pk.traits(x, D_, c[2], c[3]), pk.odds(x, c[2], c[3]))]], 10, D_, 'aci', random.Random(1))) <= 10)
    pk._USUAL.add('οἴομαι'); tr_ = lambda t, sec, w, ws, g: pk.traits(dict(t=t, sec=sec, i=inf.one(T[t]['W'], *inf.sections(T[t])[sec], w)), T, [inf.one(T[t]['W'], *inf.sections(T[t])[sec], v) for v in ws], [inf.one(T[t]['W'], *inf.sections(T[t])[sec], g)]); ok(f"the traits of a mark {tr_('apology', '26.4', 'εἶναι#3', ['αὐτοὺς', 'ἀπείρους'], 'οἴει#2')} {tr_('apology', '26.4', 'εἶναι#2', ['λίθον'], 'οἴει#1')}", tr_('apology', '26.4', 'εἶναι#3', ['αὐτοὺς', 'ἀπείρους'], 'οἴει#2') == {'words': ('more', 'before'), 'words, distance': 'near', 'infinitive': 'be, become', 'stop between word and infinitive': False, 'governor, usual': 'yes', 'governor': 'say', 'governor, form': 'finite', 'governor, place': 'middle', 'between': 'nothing'} and tr_('apology', '26.4', 'εἶναι#2', ['λίθον'], 'οἴει#1')['between'] == 'stop')
    ok('no place is a control of two kinds', all(len(set(key_[n_]['hidden']) | set(key_[n_]['wrong']) | set(key_[n_]['false'])) == sum(len(key_[n_][z]) for z in ('hidden', 'wrong', 'false')) for n_ in ('1', '2')))
    import random; ok('a small pool: fewer controls, not more common ones', [(len(a), len(b), len(c), len({*a, *b, *c})) for a, b, c in (pk.shares(list(range(n_)), 24, random.Random(1)) for n_ in (0, 1, 2, 3, 8, 60))] == [(0, 0, 0, 0), (0, 0, 0, 0), (0, 1, 1, 2), (0, 1, 1, 2), (1, 3, 3, 7), (6, 18, 18, 42)])
    def verb_(x):   # a governing word: the first verb of the section, or the last word that is one before it
        d = D_[x['t']]; lo = pk.inf_sec(x)[0]; return str(next(j - lo + 1 for j in [*pk.inf_sec(x), *range(lo - 1, 0, -1), *range(lo, len(d['W']))] if j != x['i'] and d['W'][j][2] is not None and d['P'][d['W'][j][2]][0].startswith('verb') and 'infinitive' not in d['P'][d['W'][j][2]][0] and abs(j - lo) < 90))
    def reply(k, r):   # an old mark is given back; every third unmarked infinitive with an accusative beside it is called aci, one in fifty is a difference of the readers
        x = by_[k]; lo = pk.inf_sec(x)[0]; m = {pk.SHORT.get(c[1], c[1]): [j - lo + 1 for j in c[2]] for c in x['marks']}; q = pk.near(x, D_); num = sorted(by_).index(k)
        if not m and q and num % 3 == 0 and not (r == 2 and num % 50 == 0): m = {'aci': [q[0] - lo + 1]}
        return '\t'.join((k, '+'.join(sorted(m)) or '-', 'A' if 'art' in m else 'T' if 'pri' in m else 'R' if 'hos' in m else 'C', 'acc' if 'aci' in m else 'nom' if 'nci' in m else 'same', ','.join(str(j) for v in m.values() for j in v), '' if k in (SPEC, TWO) and r < 3 else verb_(x) if not set(m) - {'aci', 'nci'} else '', '1', ''))
    asked = lambda f: re.findall(r'^- \[(.*?)\]', open(os.path.join(tmp, f), encoding='utf8').read(), re.M); put = lambda f, L_: open(os.path.join(tmp, f), 'w', encoding='utf8').write('\n'.join(L_) + '\n')
    both_ = [set().union(*(asked(f) for f in os.listdir(tmp) if f.startswith(f'r{n_}'))) for n_ in (1, 2)]; SPEC = next(k for k, x in by_.items() if k in both_[0] & both_[1] and pk.site(x) == {'aci'} and x['cls'] == 'M')   # an older mark whose governing word both readers leave out
    TWO = next(k for k, x in by_.items() if k in both_[0] & both_[1] and x['cls'] == 'P' and pk.site(x) == {'aci'} and k not in key_['1']['hidden'] + key_['1']['wrong'] + key_['2']['hidden'] + key_['2']['wrong'])   # the same for a mark with ἄν beside it: the third reader is asked for it whatever the draw (29 December 2026: before, a draw could leave none)
    for f in sorted(os.listdir(tmp)):
        if f.endswith('.md'): put(f[:-3] + '.ans.tsv', [reply(k, int(f[1])) for k in asked(f)])
    ok('the answers of both readers are accepted', 'WRONG' not in run(pk.check, tmp)); told = run(pk.third, tmp); ctl = json.load(open(os.path.join(tmp, 'controls_third.json')))
    ok('planted wrong answers for the third reader without a tree', len(ctl['P1']) == len(ctl['P2']) == 6)
    th_ = {i: (a, b) for i, a, b in re.findall(r'^- \[(.*?)\].*\n    A: (.*)\n    B: (.*)$', open(os.path.join(tmp, 'third.md'), encoding='utf8').read(), re.M)}; true_ = {i: [pk.full(pk.line(reply(i, r_).split('\t'))) for r_ in (1, 2)] for i in ctl['P1'] + ctl['P2']}
    ok('a planted answer stands beside the true one of the other reader, now as A, now as B, and has his governing word', all(sum(v_ == w_ for v_, w_ in zip(th_[i], true_[i])) == 1 and th_[i][0].split('governor')[1] == th_[i][1].split('governor')[1] for i in true_) and len({th_[i][0] == true_[i][0] for i in true_}) == 2)
    T3 = [reply(k, 3) for k in asked('third.md')]
    SLIP = next((k, next(j - pk.inf_sec(by_[k])[0] + 1 for j in pk.inf_sec(by_[k]) if not inf.governs(D_[by_[k]['t']], j))) for k in asked('third.md') if k != SPEC and k not in ctl['P1'] + ctl['P2'] and by_[k]['cls'] != 'M' and any(not inf.governs(D_[by_[k]['t']], j) for j in pk.inf_sec(by_[k]))); T3 = ['\t'.join(z[:5] + [str(SLIP[1])] + z[6:]) if (z := l_.split('\t'))[0] == SLIP[0] else l_ for l_ in T3]   # his number falls on a particle or article
    def stops(L_):
        put('third.ans.tsv', L_)
        try: run(pk.take, tmp, 'a test'); return False
        except SystemExit: return True
    ok('take: a line of the third reader missing, of a place not asked, with an unknown code, with a word outside the section', all(stops(v) for v in (T3[1:], T3 + [reply(next(k for k in by_ if k not in asked('third.md')), 1)], [T3[0].replace('\tC\t', '\tQ\t')] + T3[1:], ['\t'.join(T3[0].split('\t')[:4] + ['999'] + T3[0].split('\t')[5:])] + T3[1:])))
    put('third.ans.tsv', T3); run(pk.take, tmp, 'a test'); rg = [l.split('\t') for l in open(os.path.join(tmp, 'reg.tsv'), encoding='utf8').read().rstrip('\n').split('\n')]; fx = [l.split('\t') for l in open(os.path.join(tmp, 'fix.tsv'), encoding='utf8').read().rstrip('\n').split('\n')]
    ok('take: a number that falls on a particle is not taken over', all(r_[6] != pk.wordname(x, SLIP[1], D_) for r_, x in zip(rg, I_) if x['id'] == SLIP[0]))
    ok('take: the governing word of an older mark from the third reader', SPEC in asked('third.md') and next(r_[6] for r_, x in zip(rg, I_) if x['id'] == SPEC) == pk.wordname(by_[SPEC], int(verb_(by_[SPEC])), D_))
    ok('take: one line for each infinitive, each under its own text', [r[0] for r in rg] == [x['t'] for x in I_] and {r[0] for r in fx} == set(OW) and all(r[2] == 'add' and r[3] == 'aci' for r in fx))
    two_ = TWO; ok('a place with ἄν whose governing word both readers leave out goes to the third', TWO in asked('third.md') and TWO not in ctl['P1'] + ctl['P2']); one1 = next(k for k, x in by_.items() if x['cls'] == 'P' and pk.site(x) == {'aci'} and k not in [two_, *ctl['P1'], *ctl['P2']])
    inv_ = json.load(open(os.path.join(tmp, 'inv.json'), encoding='utf8')); inv2 = copy.deepcopy(inv_); [x['marks'].append([x['i'], 'an_inf', [x['i']], []]) for x in inv2 if x['id'] == two_]; json.dump(inv2, open(os.path.join(tmp, 'inv.json'), 'w', encoding='utf8'))   # a second older mark
    put('decide.tsv', [f'{one1}\tan\ta reason in words'] + [f'{two_}\tan\ta reason in words']); run(pk.take, tmp, 'a test'); rows_ = lambda f, k: [r_ for r_ in (l.split('\t') for l in open(os.path.join(tmp, f), encoding='utf8').read().rstrip('\n').split('\n')) if r_[:2] == [by_[k]['t'], by_[k]['sec']] and pk.wordname(by_[k], by_[k]['i'] - pk.inf_sec(by_[k])[0] + 1, D_) == r_[2 if f == 'reg.tsv' else 4]]
    ok('take: a decision names all the marks of the word: aci against an_inf', [r_[2:4] for r_ in rows_('fix.tsv', one1)] == [['add', 'an_inf'], ['drop', 'aci']] and [r_[3] + r_[7] for r_ in rows_('reg.tsv', one1)] == ['an_infadded'])
    ok('take: one of two older marks is wrong, the other stays', [r_[2:4] for r_ in rows_('fix.tsv', two_)] == [['drop', 'aci']] and [r_[3] + r_[7] for r_ in rows_('reg.tsv', two_)] == ['an_infmarked before']); os.remove(os.path.join(tmp, 'decide.tsv')); json.dump(inv_, open(os.path.join(tmp, 'inv.json'), 'w', encoding='utf8'))
    for r in fx: X_ = D_[r[0]]; a, b = inf.sections(X_)[r[1]]; X_['C'].append([inf.one(X_['W'], a, b, r[4]), r[3], [inf.one(X_['W'], a, b, w) for w in r[5].split()], [inf.one(X_['W'], a, b, w) for w in r[6].split()]])
    left = {z[0] for z in inf.problems(rg, D_)}; ok(f'the register takes the new lines; what is left are the older words: {left}', left <= {'the words of the mark do not fit it', 'no such governing word'})
    ok('... and no old mark is left without two readers and a function', all(r[8] and r[9] and '·' not in r[4:6] for r in rg) and not has(inf.fit(rg, D_), 'function or subject not determined'))
    ok('a first book of one work is not taken for that of the other', has(inf.problems([['cyropaedia-1'] + r[1:] if r[0] == 'memorabilia-1' else r for r in rg], D_), 'no such word') and has(inf.missing([r for r in rg if r[0] != 'cyropaedia-1'], {t: (t, 'x') for t in OW}, []), 'no lines'))
inf.data = data_ow   # the real data again
# the older marks: words left out in the data, found by the readers, confirmed by the third, corrected (independent audit, 26 December 2026)
B5 = 'anabasis-5'; REAL = inf.lines, inf.data; X5 = copy.deepcopy(T[B5]); at5 = lambda sec, w: inf.one(X5['W'], *inf.sections(X5)[sec], w)
def lose(sec, w, q, out):   # one mark of the real data loses words; the item id, the words it should have
    i = at5(sec, w); c = next(c for c in X5['C'] if c[0] == i and c[1] == q); full_ = list(c[2]); c[2] = [j for j in c[2] if X5['W'][j][0] not in out]; return inf.ident(B5, sec, i - inf.sections(X5)[sec][0] + 1), full_
R5 = [r[:] for r in L if r[0] == B5]; art = next((r[1], r[2]) for r in R5 if r[3] == 'aci' for c in X5['C'] if c[0] == at5(r[1], r[2]) and c[1] == 'aci' and any(X5['W'][j][0] in ('τὸν', 'τοὺς', 'τὴν') for j in c[2]) and len(c[2]) == 2 and (r[1], r[2]) not in (('2.18', 'ἀνειπεῖν'), ('6.25', 'ἔσεσθαι')))
one_ = [r for r in R5 if r[3] == 'aci' and r[1] not in ('2.18', '6.25', art[0])]
LOST = {'article': lose(*art, 'aci', ('τὸν', 'τοὺς', 'τὴν')), 'attribute': lose('6.25', 'ἔσεσθαι', 'aci', ('καλὴν',)), 'apposition': lose('2.18', 'ἀνειπεῖν', 'aci', ('τὸν', 'κήρυκα'))}; by_id = {v[0]: v[1] for v in LOST.values()}
for r in R5:
    if r[3] != '-' and r[7] in ('added', 'marked before'): r[7:12] = ['marked before', '', '', '', '']
def truth(x): return by_id.get(x['id']) or next((c[2] for c in x['marks'] if c[1] in ('aci', 'nci')), [c[2] for c in x['marks']][0] if x['marks'] else [])
def says5_(x, ws):   # an answer line as the register has it, with these words
    lo = pk.inf_sec(x)[0]; m = '+'.join(pk.SHORT.get(q, q) for q in x['reg'][3].split('+')); return '\t'.join((x['id'], m, x['reg'][4], x['reg'][5], ','.join(str(j - lo + 1) for j in ws if j >= lo), '', '1', ''))
def cycle(differ=None, third=None, over=None, open_=()):
    """old, oldcheck, oldthird, oldtake; differ: {id: words of reader 2}, third: {id: words}; over: {id: (marks, governor[, governor of reader 2])} of all readers; open_: lines of open.tsv"""
    says5 = lambda x, ws, two=False: '\t'.join((z[0], over[z[0]][0], z[2], z[3] if over[z[0]][0] == 'aci' else 'same', z[4], over[z[0]][2 if two and len(over[z[0]]) > 2 else 1], *z[6:]) if (z := says5_(x, ws).split('\t'))[0] in (over or {}) else z)
    inf.lines = lambda: R5; inf.data = lambda t: copy.deepcopy(X5) if t == B5 else REAL[1](t); pk._D.clear()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            run(pk.old, tmp, [B5]); I5 = json.load(open(os.path.join(tmp, 'old.json'), encoding='utf8')); q_ = lambda f: re.findall(r'^- \[(.*?)\]', open(os.path.join(tmp, f), encoding='utf8').read(), re.M); w_ = lambda f, V: open(os.path.join(tmp, f), 'w', encoding='utf8').write('\n'.join(V) + '\n')
            for f in sorted(os.listdir(tmp)):
                if f.endswith('.md'): w_(f[:-3] + '.ans.tsv', [says5(I5[k], (differ or {}).get(k, truth(I5[k])) if f[1] == '2' else truth(I5[k]), f[1] == '2') for k in q_(f)])
            good = 'WRONG' not in run(pk.oldcheck, tmp); run(pk.oldthird, tmp); sent = set(q_('third.md')) - {k for v in json.load(open(os.path.join(tmp, 'controls_third.json'))).values() for k in v}
            w_('third.ans.tsv', [says5(I5[k], (third or {}).get(k, truth(I5[k]))) for k in q_('third.md')]); w_('open.tsv', list(open_)); run(pk.oldtake, tmp, 'a test'); return good, sent, [l.split('\t') for l in open(os.path.join(tmp, 'oldfix.tsv'), encoding='utf8').read().split('\n') if l], [l.split('\t') for l in open(os.path.join(tmp, 'oldreg.tsv'), encoding='utf8').read().split('\n') if l]
    finally: inf.lines, inf.data = REAL; pk._D.clear()
def made(F_, id_):   # the words of the correction for one item
    t, sec, k = inf.place(id_, {B5: B5}); i = inf.sections(X5)[sec][0] + k - 1; g = [r for r in F_ if r[1] == sec and at5(sec, r[4]) == i]; return [r[2] for r in g], [at5(sec, w) for r in g if r[2] == 'add' for w in r[5].split()]
good, sent, F5, G5 = cycle()
ok('older marks: the answers are of the right form', good)
for what, (id_, ws) in LOST.items(): ok(f'older marks: a missing {what} goes to the third reader and is corrected', id_ in sent and made(F5, id_) == (['drop', 'add'], sorted(ws)))
ok(f'older marks: nothing else is sent or corrected {sent - set(by_id)} {[r[1:7] for r in F5]}', sent == set(by_id) and len(F5) == 6 and all(r[7] == 'marked before' for r in G5))
sound = [r for r in one_ if r[7] == 'marked before'][0]; i_ = at5(sound[1], sound[2]); sid = inf.ident(B5, sound[1], i_ - inf.sections(X5)[sound[1]][0] + 1); have = next(c[2] for c in X5['C'] if c[0] == i_ and c[1] == 'aci')
a_id, a_ws = LOST['article']; short = [j for j in a_ws if X5['W'][j][0] not in ('τὸν', 'τοὺς', 'τὴν')]
_, sent, F5, _ = cycle({a_id: short}); ok('the readers differ in an article only: the third is asked and his full words are entered', a_id in sent and made(F5, a_id) == (['drop', 'add'], sorted(a_ws)))
_, sent, F5, _ = cycle({a_id: short}, {a_id: short}); ok('... he keeps the words of the data: asked, nothing corrected', a_id in sent and made(F5, a_id) == ([], []))
x5 = LOST['apposition']; _, sent, F5, _ = cycle({x5[0]: x5[1][:1]}); ok('the readers differ in an apposition only', x5[0] in sent and made(F5, x5[0])[1] == sorted(x5[1]))
gen5 = next(j for j in range(*inf.sections(X5)[sound[1]]) if X5['W'][j][2] is not None and 'genitive' in X5['P'][X5['W'][j][2]][0] and j not in have) if any(X5['W'][j][2] is not None and 'genitive' in X5['P'][X5['W'][j][2]][0] for j in range(*inf.sections(X5)[sound[1]])) else None
ok('a genitive that one reader adds is no difference by the rule', gen5 is None or sid not in cycle({sid: [*have, gen5]})[1])
ga5, gb5 = [j for j in range(*inf.sections(X5)[sound[1]]) if j != i_ and inf.governs(X5, j) and inf.spot(X5, sound[1], [j]) != sound[6]][:2]; dec5 = inf.decisions; k5 = (B5, *sound[1:3], 'governor', f'{inf.spot(X5, sound[1], [ga5])} | {inf.spot(X5, sound[1], [gb5])}', sound[6]); lo5 = inf.sections(X5)[sound[1]][0]
inf.decisions = lambda: {**dec5(), k5: 'x'}; _, sent, F5, G5 = cycle(over={sid: ('aci', str(ga5 - lo5 + 1), str(gb5 - lo5 + 1))}); inf.decisions = dec5; ok('oldtake: where a decision has settled the governing word neither answer is written over it', sid not in sent and next(r[6] for r in G5 if r[1:3] == sound[1:3]) == sound[6] and not [r for r in F5 if r[1] == sound[1] and r[4] == sound[2]])
# two marks on one word: one of them open, one of them refused; a governing word corrected; the wording of the status
row5 = next(r for r in R5 if r[1:3] == sound[1:3]); keep5 = row5[3], len(X5['C']); X5['C'].append([i_, 'an_inf', [i_], []]); row5[3] = 'aci+an_inf'; of = lambda F_, G_: ([r[2:4] for r in F_ if r[1] == sound[1] and r[4] == sound[2]], [(r[3], r[7]) for r in G_ if r[1:3] == sound[1:3]])
_, _, F5, G5 = cycle(open_=[f'{sid}\tone; or the other\taci']); ok('oldtake: only the open one of two marks is taken away', of(F5, G5) == ([['drop', 'aci']], [('an_inf', 'marked before')]) and next(r[11] for r in G5 if r[1:3] == sound[1:3]).count('open: one') == 1)
try: cycle(open_=[f'{sid}\tone; or the other']); st5 = False
except SystemExit: st5 = True
ok('... and open.tsv must say which', st5)
_, sent, F5, G5 = cycle(over={sid: ('an', '')}); ok('oldtake: one of two marks refused by all readers', sid in sent and of(F5, G5) == ([['drop', 'aci']], [('an_inf', 'marked before')]))
row5[3] = keep5[0]; del X5['C'][keep5[1]:]
_, sent, F5, G5 = cycle(over={sid: ('-', '')}); ok('oldtake: the only mark refused is taken out', of(F5, G5) == ([['drop', 'aci']], [('-', 'taken out')]))
lo5 = inf.sections(X5)[sound[1]][0]; gv5 = next(c[3] for c in X5['C'] if c[0] == i_ and c[1] == 'aci'); gn5 = next(j for j in range(*inf.sections(X5)[sound[1]]) if [j] != gv5 and j != i_ and inf.governs(X5, j)); _, _, F5, G5 = cycle(over={sid: ('aci', str(gn5 - lo5 + 1))}); ok('oldtake: another governing word from the readers', [at5(r[1], r[6]) for r in F5 if r[1] == sound[1] and r[4] == sound[2] and r[2] == 'add'] == [gn5] and next(at5(r[1], r[6]) for r in G5 if r[1:3] == sound[1:3]) == gn5)
row5[11:] = ['open: one; or the other']; _, _, _, G5 = cycle(open_=[f'{sid}\tone; or the other']); ok('oldtake: a note does not stand twice', next(r[11] for r in G5 if r[1:3] == sound[1:3]) == 'open: one; or the other'); row5[11:] = ['']
# the rule itself, and the standing comparison of the saved answers with the words of the data
def words5(t, sec, s_): d = T[t]; a, b = inf.sections(d)[sec]; js = [next(j for j in range(a, b - 1) if [w_[0] for w_ in d['W'][j:j + s_.count(' ') + 1]] == s_.split())]; js = range(js[0], js[0] + s_.count(' ') + 1); return ' '.join(d['W'][j][0] for j in inf.rule(d, js))
ok('the rule: prepositional phrases and genitives out, articles and attributes in', [words5(*v) for v in (('anabasis-7', '3.46', 'τοὺς εἰς τριάκοντα ἔτη'), ('anabasis-1', '5.8', 'τοὺς περὶ αὐτὸν Πέρσας τοὺς κρατίστους'), ('anabasis-7', '1.20', 'οἱ ἐν τῇ ἀκροπόλει'), ('anabasis-7', '2.22', 'Τήρης ὁ τούτου πρόγονος'))] == ['τοὺς', 'τοὺς Πέρσας τοὺς κρατίστους', 'οἱ', 'Τήρης ὁ πρόγονος'] and words5('crito', '51.5', 'τὸν μὴ πειθόμενον') == 'τὸν πειθόμενον')
ok('no difference between saved answers and data is left without a decision', inf.composition(T) == []); ok('the finished works', inf.COMPLETE == {'anabasis': 7, 'crito': 1, 'euthyphro': 1, 'apology': 1, 'laches': 1, 'ion': 1, 'charmides': 1, 'meno': 1, 'hippiasmajor': 1, 'alcibiades': 1, 'protagoras': 1, 'xapology': 1, 'phaedo': 1, 'gorgias': 1, 'phaedrus': 1, 'psymposium': 1, 'theaetetus': 1, 'sophist': 1, 'statesman': 1, 'cyropaedia': 8, 'memorabilia': 4, 'symposium': 1, 'oeconomicus': 1, 'parmenides': 1})
OP_ = [r for r in L if r[0] == 'ion' and r[8] == r[9] and not r[10]][0]; ok('two answers that differ in anything, and no third', has(inf.unasked([r if r[:3] != OP_[:3] else r[:9] + ['- E same'] + r[10:] for r in L]), 'no third answer'))
ok('a place left in doubt belongs into open_readings.tsv, whatever its status', has(inf.unasked([r if r[:3] != OP_[:3] else r[:8] + [r[8] + ' ?', r[9] + ' ?'] + r[10:] for r in L]), 'in doubt in the register'))
def cut(t, sec, w, q, out): d = copy.deepcopy(T[t]); i = inf.one(d['W'], *inf.sections(d)[sec], w); c = next(c for c in d['C'] if c[0] == i and c[1] == q); c[2] = [j for j in c[2] if d['W'][j][0] not in out]; return {**T, t: d}
for v in (('anabasis-7', '3.29', 'ὀρέξαι', 'aci', ('τὸν',)), ('anabasis-2', '5.6', 'παύεσθαι', 'aci', ('τοιαύτας',)), ('anabasis-5', '2.18', 'ἀνειπεῖν', 'aci', ('τὸν', 'κήρυκα'))): ok(f'... {v[4]} lost at {v[1]} is noticed, by everything() too', has(inf.composition(cut(*v)), 'not those the readers settled') and (v[1] != '5.6' or has(inf.everything(L, cut(*v)), 'not those the readers settled')))
ok('a difference with a reason is accepted only while it is one', has(inf.composition(T, kept={}), 'not those the readers settled') and has(inf.composition(T, kept={(B5, '1.1', 'x', 'aci', 'y'): 'z'}), 'that nothing needs'))
# a sentence that runs over the cut of a section (Crito): words are numbered on, 0, -1 … backwards and beyond the last word; FORM@SECTION in the tables
import mark_fixes as mf
TC = inf.data('crito'); SC = inf.sections(TC); a_, b_ = SC['43.4']; xc = dict(t='crito', sec='43.4', i=a_ + 1, marks=[], reg=['crito', '43.4', 'τεθνάναι'])
ok('the sheet numbers the words before and after the section', 'δεῖ/0' in pk.numbered(TC, '43.4') and f"{TC['W'][b_][0]}/{b_ - a_ + 1}" in pk.numbered(TC, '43.4').rsplit('(after:', 1)[1])
ok('δεῖ of the section before, there and back', pk.wordname(xc, 0, {'crito': TC}) == 'δεῖ@43.3' and mf.at(TC['W'], SC, '43.4', 'δεῖ@43.3') == a_ - 1 and mf.at(TC['W'], SC, '43.4', 'με') == a_ + 2)
ok('no such section, the own section named, a word that is not there', all(no(lambda: mf.at(TC['W'], SC, '43.4', w_)) for w_ in ('δεῖ@99.9', 'με@43.4', 'δεῖ@43.1', 'με@', 'ὥστε@50.5')))
ok('numbers of an answer', pk.line(['id', 'aci', 'S', 'acc', '3,0,-1', '-', '1'])['w'] == [3, 0, -1] and pk.line(['id', '-', 'S', 'acc', '-', '-', '1'])['g'] == []); ok('a range or a typographic minus is refused', all(not pk.near_by(xc, pk.line(['id', '-', 'S', 'acc', v_, '-', '1'])['w'][0]) for v_ in ('2-5', '−1', '3.4'))); ok('a word far away is refused', pk.near_by(xc, 0) and pk.near_by(xc, -98) and not pk.near_by(xc, -99) and not pk.near_by(xc, b_ - a_ + 100))
z_ = lambda m, w, g, f='A': dict(m=frozenset(m), w=w, g=g, f=f, s='same', sure='1'); ok('marks whose words may stand beyond the cut go to the third reader', pk.beyond(z_(['hos'], [], [])) and pk.beyond(z_(['aci'], [3], [])) and not pk.beyond(z_(['aci'], [3], [0])) and not pk.beyond(z_([], [], [])) and pk.beyond(z_([], [], [], 'C')) and not pk.beyond(z_([], [], [2], 'C')))
TX = inf.data('xapology'); SX = inf.sections(TX); e_ = lambda s, f: mf.at(TX['W'], SX, s, f); eph = SX['1.2'][0] + 23
ok('a governing word far back: only with @@', TX['W'][eph][0] == 'ἔφη' and e_('1.9', 'ἔφη@@1.2') == eph and no(lambda: e_('1.9', 'ἔφη@1.2')) and e_('1.3', 'ἔφη@1.2') == eph)
ok('@@ not for a word near by, nor for one that follows, nor beyond all measure', no(lambda: e_('1.3', 'ἔφη@@1.2')) and no(lambda: e_('1.2', 'φάναι@@1.20')) and no(lambda: e_('1.34', 'ἔφη@@1.2')))
ok('... written back in the same form', inf.spot(TX, '1.9', [eph]) == 'ἔφη@@1.2' and inf.spot(TX, '1.3', [eph]) == 'ἔφη@1.2'); f_ = lambda *l: bool(mf.correct({**TX, 'C': []}, [['xapology', *l, 'a test']])[1])
ok('mark_fixes.py: a place of far_governors.tsv, another place, a word of the mark', not f_('1.9', 'add', 'aci', 'εἰπεῖν', 'αὐτόν', 'ἔφη@@1.2') and f_('1.24', 'add', 'aci', 'εἰπεῖν', 'αὐτόν', 'ἔφη@@1.10') and f_('1.9', 'add', 'aci', 'εἰπεῖν', 'ἔφη@@1.2', ''))
ok('far governors: every line has its reason, and 24, 27 have none', sum(k[0] == 'xapology' for k in mf.far()) == 11 == sum(l.startswith('xapology') for l in open(os.path.join(inf.R, 'tools', 'far_governors.tsv'), encoding='utf8')) and not any(k[0] == 'xapology' and k[1] in ('1.24', '1.27') for k in mf.far()) and len(mf.far()) == sum(l.strip() != '' and l[0] != '#' for l in open(os.path.join(inf.R, 'tools', 'far_governors.tsv'), encoding='utf8')))
C2, w2 = mf.correct({**TC, 'C': []}, [['crito', '43.4', 'add', 'aci', 'τεθνάναι', 'με', 'δεῖ@43.3', 'a test']]); ok('mark_fixes.py: a governor in the section before', C2 == [[a_ + 1, 'aci', [a_ + 2], [a_ - 1]]] and w2 == []); ok('... and in no section', bool(mf.correct({**TC, 'C': []}, [['crito', '43.4', 'add', 'aci', 'τεθνάναι', 'με', 'δεῖ@43.9', 'a test']])[1]))
ok('words of another section count only when a reader named any', pk.same(xc, [3], [3, 0]) and not pk.same(xc, [3, 0], [3]) and pk.same(xc, [3, 0], [3, 0]))
first = dict(t='crito', sec='43.1', i=0); last_ = [*SC][-1]; end = dict(t='crito', sec=last_, i=SC[last_][0])
ok('nothing before the first word of a text and after the last', pk.near_by(first, 1) and not pk.near_by(first, 0) and pk.near_by(end, SC[last_][1] - SC[last_][0]) and not pk.near_by(end, SC[last_][1] - SC[last_][0] + 1) and pk.wordname(first, 0, {'crito': TC}) == '-')
def sent(cls, a, b, marks=()): return pk.differ({1: {'k': a}, 2: {'k': b}}, {'k': dict(cls=cls, marks=[[0, m_, [], []] for m_ in marks])}).get('k', [])
g_ = z_(['hos'], [], [], 'R'); ok('differ: ὥστε beyond the cut, on an older mark and on a new one', sent('M', g_, g_, ['hoste_inf']) == ['words in another section'] == sent('N', g_, g_) and sent('M', z_(['hos'], [2], [], 'R'), z_(['hos'], [2], [], 'R'), ['hoste_inf']) == [])
ok('differ: no mark and no governing word where there must be one', sent('N', z_([], [], [], 'C'), z_([], [], [], 'C')) == ['words in another section'] and sent('N', z_([], [], [2], 'C'), z_([], [], [2], 'C')) == [])
ok('joined: older words of another section stay only where the readers named none', pk.joined(xc, [3], [3, 0]) == {3, 0} and pk.joined(xc, [3, -1], [3, 0]) == {3, -1})
# places a third reader settled before are not asked again; his words, also those of another section, are entered
def bent(sec, w, q, ws): d = copy.deepcopy(T['crito']); i = inf.one(d['W'], *inf.sections(d)[sec], w); next(c for c in d['C'] if c[0] == i and c[1] == q)[2][:] = ws; return d
BC = bent('44.2', 'καλέσαι', 'nci', [])
with tempfile.TemporaryDirectory() as tmp:
    inf.data = lambda t: copy.deepcopy(BC) if t == 'crito' else REAL[1](t); pk._D.clear()
    try:
        run(pk.old, tmp, ['crito']); none = not any(f.endswith('.md') for f in os.listdir(tmp)); run(pk.oldthird, tmp); q3 = re.findall(r'^- \[(.*?)\]', open(os.path.join(tmp, 'third.md'), encoding='utf8').read(), re.M); P3 = json.load(open(os.path.join(tmp, 'controls_third.json'))); IC = json.load(open(os.path.join(tmp, 'old.json'), encoding='utf8'))
        with open(os.path.join(tmp, 'third.ans.tsv'), 'w', encoding='utf8') as f_: f_.write(''.join('\t'.join((k_, 'aci', IC[k_]['reg'][4], 'acc', '1', '1', '1', '')) + '\n' for k_ in q3))
        run(pk.oldtake, tmp, 'a test'); FC = [l.split('\t') for l in open(os.path.join(tmp, 'oldfix.tsv'), encoding='utf8').read().split('\n') if l]; RC = [l.split('\t') for l in open(os.path.join(tmp, 'oldreg.tsv'), encoding='utf8').read().split('\n') if l]
    finally: inf.data = REAL[1]; pk._D.clear()
ok('both readers have answered every older mark: no sheet for them', none); ok('a place settled by a third reader is not asked again', set(q3) == {k_ for v_ in P3.values() for k_ in v_})
ok(f'... and his words are entered {[r[1:7] for r in FC if r[1:4] != ["44.2", "x"]]}', [r[1:6] for r in FC] == [['44.2', 'drop', 'nci', 'καλέσαι', ''], ['44.2', 'add', 'nci', 'καλέσαι', 'τίς@44.1 γυνὴ@44.1 καλὴ@44.1 εὐειδής@44.1']] and next(r[10] for r in RC if r[1:3] == ['44.2', 'καλέσαι']) == 'nci O nom')
ok('composition: words of another section that the readers named are missed', has(inf.composition({**T, 'crito': BC}), 'not those the readers settled')); d7 = copy.deepcopy(T['anabasis-7']); i7 = inf.one(d7['W'], *inf.sections(d7)['3.29'], 'ὀρέξαι'); next(c for c in d7['C'] if c[0] == i7 and c[1] == 'aci')[2].insert(0, inf.sections(d7)['3.29'][0] - 2); ok('... but where no reader named any they are no difference', inf.composition({**T, 'anabasis-7': d7}) == [])
# the governing words
def gov_(t, sec, w, g): return [r if r[:3] != [t, sec, w] else r[:6] + [g] + r[7:] for r in L]
ok('the governing words agree', inf.governed(L, T) == []); ok('a governing word that no reader gave, or none', all(has(inf.everything(gov_('crito', '43.4', 'τεθνάναι', g), T), 'no decision says so') or has(inf.governed(gov_('crito', '43.2', 'τελευτᾶν', g), T), 'no decision says so') for g in ('σιγῇ', '-')))
dg = copy.deepcopy(T['crito']); ig = inf.one(dg['W'], *SC['47.4'], 'ἕπεσθαι'); next(c for c in dg['C'] if c[0] == ig and c[1] == 'aci')[3][:] = [0]; ok('the mark has another governing word than the register', has(inf.everything(L, {**T, 'crito': dg}), 'another governing word'))
ok('a conjunction cannot govern', has(inf.problems(gov_('crito', '46.4', 'προσέχειν', 'ὅτι#1'), T), 'cannot govern')); dh = copy.deepcopy(T['crito']); ih = inf.one(dh['W'], *SC['51.1'], 'ἀντιλέγειν'); next(c for c in dh['C'] if c[0] == ih and c[1] == 'hoste_inf')[2][:] = [next(j for j, w_ in enumerate(dh['W']) if w_[0] == 'ὥστε')]; ok('ὥστε of another sentence', has(inf.fit(L, {**T, 'crito': dh}), 'too far before it'))
# governing words: a note is no decision
KD = inf.decisions(); g53 = [r if r[:3] != ['crito', '53.4', 'φανεῖσθαι'] else r[:6] + ['πρᾶγμα'] + r[7:11] + ['governor: a long free note that explains nothing'] for r in L]
ok('a free note beside another governing word excuses nothing', has(inf.governed(g53, T), 'no decision says so')); ok('the decision holds for its own two words only', has(inf.governed(L, T, kept={k_: v_ for k_, v_ in KD.items() if k_[1] != '53.4'} | {('crito', '53.4', 'φανεῖσθαι', 'governor', 'οὐκ', 'πρᾶγμα'): 'x'}), 'no decision says so') and has(inf.governed(L, T, kept={k_: v_ for k_, v_ in KD.items() if k_[1] != '53.4'} | {('crito', '53.4', 'φανεῖσθαι', 'governor', 'μὲν', 'οἴει@53.3'): 'x'}), 'no decision says so'))
inf.USED.clear(); inf.governed(L, T); inf.problems(L, T); ok('each decision is needed, one more is an error', inf.idle(KD, T) == [] and has(inf.idle({**KD, ('crito', '43.1', 'φοιτᾶν', 'governor', 'a', 'b'): 'x'}, T), 'nothing needs'))
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, 'tools', 'stages')); f7 = ['crito', '53.4', 'φανεῖσθαι', 'governor', 'οὐκ', 'οἴει@53.3', 'the number of the word before']; old, inf.R = inf.R, tmp; got = []
    for v in (f7, f7[:6], f7[:6] + [''], f7[:6] + ['see note'], f7[:5] + ['', f7[6]]):
        with open(os.path.join(tmp, 'tools', 'stages', 'infinitives_decisions.tsv'), 'w', encoding='utf8') as f_: f_.write('\t'.join(v) + '\n')
        got.append(len(inf.decisions()))
    inf.R = old
ok('a decision without its seven fields, or without a real reason, decides nothing', got == [1, 0, 0, 0, 0])
# holes found by the audit of the Euthyphro
def lost(t, sec, w, q):   # a settled mark gone from the data and from the register together
    d = copy.deepcopy(T[t]); i = inf.one(d['W'], *inf.sections(d)[sec], w); d['C'] = [c for c in d['C'] if not (c[0] == i and c[1] == q)]; R_ = []
    for r in L:
        if r[:3] == [t, sec, w]: m_ = [v for v in r[3].split('+') if v != q]; r = r[:3] + ['+'.join(m_) or '-'] + r[4:7] + ['no mark' if not m_ else r[7]] + r[8:11] + ['a free note']
        R_.append(r)
    return inf.everything(R_, {**T, t: d})
for v in (('euthyphro', '11.2', 'εἶναι', 'nci'), ('euthyphro', '9.3', 'λέγειν', 'nci'), ('anabasis-1', '7.5', 'δύνασθαι', 'an_inf')): ok(f'a mark both readers gave, gone from data and register: {v[:3]}', has(lost(*v), 'says something else'))
TE = T['euthyphro']; SE = inf.sections(TE); we = lambda sec, w: inf.one(TE['W'], *SE[sec], w)
ok('what cannot govern: article, preposition, conjunction, particle, negative; what can: verb, adjective, noun', not any(inf.governs(TE, we(*v)) for v in (('10.5', 'τὸ#1'), ('10.5', 'διὰ#1'), ('10.5', 'ὅτι#1'), ('10.5', 'μὲν#1'), ('10.5', 'οὐ'))) and all(inf.governs(TE, we(*v)) for v in (('10.5', 'ὁμολογοῦμεν'), ('4.4', 'πρᾶξαι')) if v[1] in [w_[0] for w_ in TE['W'][slice(*SE[v[0]])]]))
xe = dict(t='euthyphro', sec='10.5', i=we('10.5', 'φιλεῖσθαι#1'), cls='M', id='k', marks=[c for c in TE['C'] if c[0] == we('10.5', 'φιλεῖσθαι#1')]); ne = lambda w: we('10.5', w) - SE['10.5'][0] + 1; pk._D.clear(); DE = {'euthyphro': TE}
an_ = lambda w=('τὸ#1', 'ὅσιον#1'), g='ὁμολογοῦμεν': dict(m=frozenset({'aci'}), f='O', s='acc', w=[ne(z) for z in w], g=[ne(g)], sure='1', note=''); df = lambda a, b, x=xe: pk.differ({1: {'k': a}, 2: {'k': b}}, {'k': x}, DE).get('k', [])
ok('first round: an older mark as in the data is no question', df(an_(), an_()) == []); ok('... a miscounted governor is, for an older mark and for a new one', df(an_(g='ὅτι#1'), an_(g='ὅτι#1')) == ['governor miscounted'] and 'governor miscounted' in df(an_(g='ὅτι#1'), an_(g='ὅτι#1'), {**xe, 'cls': 'N'}))
ok('... both readers have a word that the data lack', df(an_(('τὸ#1', 'ὅσιον#1', 'ὅσιον#2')), an_(('τὸ#1', 'ὅσιον#1', 'ὅσιον#2'))) == ['words'] == df(an_(('ὅσιον#1',)), an_(('ὅσιον#1',)), {**xe, 'cls': 'P'}))
no_ = dict(m=frozenset(), f='O', s='same', w=[], g=[ne('ὁμολογοῦμεν')], sure='1', note=''); ok('... both readers refuse an older mark, also one with ἄν near it', all('an old mark refused' in df(no_, no_, {**xe, 'cls': c_}) for c_ in 'MP'))
def adv(t, sec, s_): d = T[t]; a, b = inf.sections(d)[sec]; k_ = s_.split(); j = next(j for j in range(a, b) if [w_[0] for w_ in d['W'][j:j + len(k_)]] == k_); return ' '.join(d['W'][z][0] for z in sorted(inf.loose(d, list(range(j, j + len(k_))))))
ok('loose: the adverb of a participle, no other', adv('anabasis-7', '7.27', 'τὰ νῦν πεπραγμένα') == 'τὰ πεπραγμένα' and adv('anabasis-4', '5.34', 'πλησίον χώραν') == 'πλησίον χώραν')
KD2 = {k_: v_ for k_, v_ in KD.items() if k_[3] != 'governor of the mark'}; k_ = next(k_ for k_ in KD if k_[3] == 'governor of the mark'); ok('the governor of a mark: a decision for its two words only', has(inf.governed(L, T, kept={**KD2, (*k_[:4], 'x', 'y'): 'z'}), 'another governing word') and inf.governed(L, T, kept=KD) == [])
_dec = inf.decisions; inf.decisions = lambda: {**KD, ('crito', '43.1', 'φοιτᾶν', 'governor', 'a', 'b'): 'x'}; ok('everything() names an idle decision', has(inf.everything(L, T), 'nothing needs')); inf.decisions = _dec
# a governing word lost from the mark; words named by their place (second audit, 26 December 2026)
def nogov(t, sec, w): d = copy.deepcopy(T[t]); i = inf.one(d['W'], *inf.sections(d)[sec], w); next(c for c in d['C'] if c[0] == i and c[1] in ('aci', 'nci'))[3][:] = []; return {**T, t: d}
for v in (('anabasis-1', '1.1', 'παρεῖναι'), ('crito', '47.4', 'ἕπεσθαι'), ('euthyphro', '11.2', 'εἶναι')): ok(f'the governing word lost from the mark alone: {v}', has(inf.everything(L, nogov(*v)), 'another governing word'))
none_ = [r for r in L if r[6] == '-' and set(r[3].split('+')) & {'aci', 'nci'} and r[7] != 'open']; ok(f'{len(none_)} marks have no governing word on purpose, and the register says so', none_ and inf.governed(none_, T) == [])
f3 = lambda bad_: {**{q_: v_ for q_, v_ in KD.items() if q_[1:3] != ('53.4', 'φανεῖσθαι')}, ('crito', '53.4', 'φανεῖσθαι', 'governor', bad_, 'οἴει@53.3'): 'x'}
ok('a decision names the place: οὐκ of 53.3, not another οὐκ', inf.governed(L, T, kept=f3('οὐκ@53.3')) == [] and all(has(inf.governed(L, T, kept=f3(b_)), 'no decision says so') for b_ in ('οὐκ', 'οὐκ#1@53.3', 'οὐκ@53.2')))
two = [j for j in range(*SC['52.1']) if inf.unicodedata.normalize('NFC', TC['W'][j][0]) == inf.unicodedata.normalize('NFC', 'σέ')]; ok('the same form twice in a section: two places, two names', [inf.spot(TC, '52.1', [j]) for j in two] == [inf.unicodedata.normalize('NFC', v_) for v_ in ('σέ#1', 'σέ#2')] and inf.spot(TC, '53.4', [SC['53.4'][0] - 3]) == 'οἴει@53.3' and [inf.spot(TC, '52.2', [j]) for j in two] == [inf.unicodedata.normalize('NFC', v_) for v_ in ('σέ#1@52.1', 'σέ#2@52.1')])
KW = inf.excepted(); ok('an exception for words names their places too', has(inf.composition(T, kept={((*v[:4], v[4].replace('#2', '#1')) if v[1] == '4.21' else v): z for v, z in KW.items()}), 'not those the readers settled'))
ok('... and what the answers have: other answers later are not covered', has(inf.composition(T, kept={v: z + ' x' if v[1] == '4.21' else z for v, z in KW.items()}), 'not those the readers settled') and inf.composition(T, kept=KW) == [])
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, 'tools', 'stages')); f7 = ['t', '1.1', 'x', 'aci', 'a b', 'a', 'a reason in words']; old, inf.R = inf.R, tmp; got = []
    for v in (f7, f7[:6], f7[:6] + ['see note'], f7[:5] + ['', f7[6]]):
        with open(os.path.join(tmp, 'tools', 'stages', 'infinitives_words.tsv'), 'w', encoding='utf8') as f_: f_.write('\t'.join(v) + '\n')
        got.append(len(inf.excepted()))
    inf.R = old
ok('an exception for words without its seven fields, or without a real reason, excuses nothing', got == [1, 0, 0, 0])
# open and doubtful places prove nothing about a reader
with tempfile.TemporaryDirectory() as tmp:
    open(os.path.join(tmp, 'open.tsv'), 'w').write('t.1.1.1\tone; or the other\n'); U_ = pk.unsure(tmp, {1: {'t.1.1.2': {'sure': '0'}, 't.1.1.3': {'sure': '1'}}, 2: {}}, {'t.1.1.4': {'sure': '0'}})
ok('open and doubtful places', U_ == {'t.1.1.1': 'open', 't.1.1.2': 'in doubt', 't.1.1.4': 'in doubt'}); ok('two counts: as answered, and without them, whether they were held or not', pk.tally({'t.1.1.1': True, 't.1.1.2': False, 't.1.1.3': True, 't.1.1.5': False}, U_) == 'as answered 2 of 4; counted 1 of 2, left out t.1.1.1 (open), t.1.1.2 (in doubt)')
U3 = pk.settled({'a': dict(t='apology', sec='31.5', i=inf.one(T['apology']['W'], *inf.sections(T['apology'])['31.5'], 'γίγνεσθαι'), marks=[[0, 'aci', [], []]]), 'b': dict(t='apology', sec='32.5', i=inf.one(T['apology']['W'], *inf.sections(T['apology'])['32.5'], 'διαγενέσθαι'), marks=[[0, 'aci', [], []]])}, {'apology': T['apology']}); ok('a control whose old mark was wrong itself proves nothing', U3 == {'a': 'the key was wrong'})
with tempfile.TemporaryDirectory() as tmp:
    open(os.path.join(tmp, 'open.tsv'), 'w').write('p1\tone; or the other\n'); a3 = lambda m: dict(m=frozenset(m), sure='1'); said = pk.planted(tmp, {'P1': ['p1', 'p2', 'p3'], 'P2': ['q1', 'q2']}, {'p1': a3(['aci']), 'p2': a3([]), 'p3': a3(['aci']), 'q1': a3(['aci']), 'q2': {**a3([]), 'sure': '0'}}, {})
    ok('planted answers: what was put right, what was not, and what does not count', said[1] == 'as answered 2 of 3; counted 1 of 2, left out p1 (open)' and said[3] == 'as answered 1 of 2; counted 0 of 1, left out q2 (in doubt)')
    pk.load, pk.answers, old_ = lambda D: ([], {}, {}), lambda D, by, *a: ({1: {}, 2: {}}, {'both': []}, []), (pk.load, pk.answers, pk.verdicts); pk.verdicts = lambda *a: {(1, 'shown'): {'p1': True, 'p2': True}}; pk_by = {'p2': 0}; told = run(pk.check, tmp); pk.load, pk.answers, pk.verdicts = old_
    ok('the printed controls leave the open places out', 'as answered 2 of 2; counted 1 of 1, left out p1 (open)' in told)
def suspect(t, d): old_ = inf.data; inf.data = lambda x_: d if x_ == t else old_(x_); g_ = inf.suspects(t); inf.data = old_; return g_
for v in (('anabasis-1', '7.1', 'ἡγεῖσθαι', 'aci', ('Μένωνα', 'τὸν', 'Θετταλὸν')), ('anabasis-7', '1.39', 'εἶναι#1', 'aci', ('Ξενοφῶντα',)), ('anabasis-3', '5.12', 'εἶναι', 'nci', ('ἔργον', 'ἀδύνατον')), ('euthyphro', '9.5', 'εἶναι', 'aci', ('ἐναντίον', 'ἀνόσιον')), ('anabasis-2', '5.29', 'ἰέναι', 'aci', ('στρατηγοὺς',)), ('anabasis-4', '3.26', 'ἰέναι', 'aci', ('ἐνωμοτάρχους',)), ('anabasis-6', '2.10', 'εἶναι#1', 'aci', ('Ἀχαιούς',)), ('anabasis-7', '7.18', 'ἀπιέναι', 'aci', ('ἡμᾶς',)), ('anabasis-3', '2.10', 'εἶναι', 'aci', ('συμμάχους',)), ('anabasis-2', '5.29', 'πιστεύειν', 'aci', ('λοχαγοὺς', 'στρατηγοὺς'))):
    ok(f'the search finds the second subject that a mark lacks: {v[:3]}', any(x_[2:4] == v[1:3] for x_ in suspect(v[0], cut(*v)[v[0]])) and not any(x_[2:4] == v[1:3] for x_ in inf.suspects(v[0])))
ok('the search names a predicate in the accusative where the subject is that of the governing verb', any(x_[0].startswith('predicate in the accusative') and x_[2:4] == ('40.1', 'εἶναι') for x_ in inf.suspects('apology')))
# the governing word of every kind of infinitive (work on the Laches and the Ion, 26 December 2026)
ok('differ: another governing word is a question whatever the mark', all(sent('N', z_(m_, [2], [3], f_), z_(m_, [2], [4], f_)) == ['governor'] for m_, f_ in (([], 'C'), (['art'], 'A'), (['hos'], 'R'), (['pri'], 'T'), (['an'], 'O'), (['aci'], 'O'), ([], 'E'))) and sent('N', z_(['art'], [2], [3], 'A'), z_(['art'], [2], [], 'A')) == ['governor'])
ok('... also for an older mark', all('governor' in df(dict(a_, m=frozenset(m_)), dict(a_, m=frozenset(m_), g=[ne('ὅσιον#1')]), {**xe, 'marks': [[xe['i'], l_, [], []]]}) for a_ in [an_()] for m_, l_ in ((['art'], 'art_inf'), (['hos'], 'hoste_inf'))))
GX = [z for z in inf.more() if z[0] in inf.books()[0] and z[2] != 'infinitives_6']; g6 = inf.governed(L, T, extra=GX); two_ = [z for z in g6 if 'nobody decided' in z[0]]
ok(f'two readers name different words and nobody has decided: each is named ({len(two_)}), also where one names none', len(two_) == 53 and {z[1] for z in two_} > {'anabasis-1', 'crito', 'apology'} and any('-' in z[-2:] for z in two_)); ok('... a third reader settles them', inf.governed(L, T) == [])
z1 = two_[0]; kd_ = {**KD, (*z1[1:4], 'governor', f'{z1[-2]} | {z1[-1]}', z1[4]): 'x'}; ok('... or a decision with both words and the one taken', z1[1:4] not in [z[1:4] for z in inf.governed(L, T, extra=GX, kept=kd_) if 'nobody' in z[0]] and z1[1:4] in [z[1:4] for z in inf.governed(L, T, extra=GX, kept={**KD, (*z1[1:4], 'governor', 'a | b', z1[4]): 'x'}) if 'nobody' in z[0]])
rO = next(r for r in L if r[:3] == ['crito', '49.3', 'ποιεῖν#1']); iO = inf.one(TC['W'], *SC['49.3'], 'ποιεῖν#1'); xO = dict(t='crito', sec='49.3', i=iO, reg=rO[:10] + ['', ''], marks=[c for c in TC['C'] if c[0] == iO]); gO = inf.one(TC['W'], *SC['49.3'], 'διαφέρει') - SC['49.3'][0] + 1
aO = lambda g: dict(m=frozenset({'art'}), f=rO[4], s=rO[5], w=[1], g=g, sure='1', note=''); oO = lambda a, b, **k: pk.olddiffer({'k': xO}, {'crito': TC}, {'k': {1: aO(a), 2: aO(b), **k}}).get('k', []); _dec = inf.decisions
ok('olddiffer: another governing word of an older mark is asked too, whatever the mark; the same one, or a place with a third reader, is not', oO([gO], [gO + 1]) == ['governor'] == oO([gO], []) and oO([gO], [gO]) == [] and pk.olddiffer({'k': xO}, {'crito': TC}, {'k': {1: aO([gO]), 2: aO([]), 3: aO([gO])}}) == {})
inf.decisions = lambda: {('crito', '49.3', 'ποιεῖν#1', 'governor', 'διαφέρει | -', rO[6]): 'x'}; o1, o2 = oO([gO], []), oO([], [gO]); inf.decisions = _dec; ok('... nor one that a decision settles, and only for its two words', o1 == [] and o2 == ['governor'])
def govmark(t, sec, w, q, g): d = copy.deepcopy(T[t]); i = inf.one(d['W'], *inf.sections(d)[sec], w); next(c for c in d['C'] if c[0] == i and c[1] == q)[3][:] = g(inf.sections(d)[sec][0], i); return {**T, t: d}
for v in (('anabasis-4', '5.19', 'διελθεῖν', 'prin'), ('anabasis-4', '2.27', 'ἀποφεύγειν', 'hoste_inf'), ('anabasis-6', '1.18', 'ὑστερίζειν', 'an_inf'), ('crito', '49.3', 'ποιεῖν#1', 'art_inf')):
    ok(f'a mark {v[3]} may leave its governing word out, but may not name another: {v[:3]}', inf.governed(L, govmark(*v, lambda a, i: [])) == [] and has(inf.governed(L, govmark(*v, lambda a, i: [a + 1 if a + 1 != i else a + 2])), 'another governing word'))
for v in (('anabasis-5', '3.13', 'ἐπισκευάζειν', 'aci', ('καρπούμενον',), 'second'), ('anabasis-5', '5.11', 'σκηνοῦν', 'aci', ('ἐνίους',), 'an accusative'), ('anabasis-6', '6.20', 'χρῆσθαι', 'aci', ('σὲ',), 'an accusative')):
    ok(f'the three that the search missed before: {v[:3]}', any(x_[0].startswith(v[5]) and x_[2] == v[1] and any(w_ in x_[-1] for w_ in v[4]) for x_ in suspect(v[0], cut(*v[:5])[v[0]])) and not any(x_[0].startswith(v[5]) and x_[2] == v[1] and any(w_ in x_[-1] for w_ in v[4]) for x_ in inf.suspects(v[0])))
import infinitives_missed as im
ok('an infinitive filed as something else: what makes a candidate', [im.judge(*v) for v in ((False, None, 'can', 'can', 'ἐᾶν'), (False, False, 'can', 'can', 'ζῆν'), (False, False, 'no', 'can', 'ἦν'), (False, False, 'can', 'no', 'ποδῶν'), (False, True, 'can', 'can', 'καλέσαι'), (False, False, 'only', 'no', 'x'), (False, None, 'no', 'only', 'x'), (False, False, 'can', 'no', 'κλῖναι'), (False, False, 'can', 'no', 'δίκην'), (False, False, 'no', 'unknown', 'x'), (True, False, 'can', 'can', 'x'), (True, True, 'only', 'no', 'x'), (True, None, 'can', 'unknown', 'x'))] == ['form', 'form', 'doric', 'doric', 'strong', 'strong', 'strong', 'form', 'doric', None, 'refused', 'refused', None])
ok('... the form as the dictionaries have it', im.beta('καλέσαί') == im.beta('καλέσαι') == 'kale/sai' and im.beta('εἶναί') == 'ei)=nai' and im.beta('τιμὰν') == 'tima/n' and im.say([True, False]) == 'can' and im.say([]) == 'unknown')
# controls for a text without tree and sentence members, and for a large work. Five study books and not Cherny I alone: since its marks are complete (30 December 2026) too few of its infinitives without a mark have a twin among the true ones
with tempfile.TemporaryDirectory() as tmp:
    pk.trees = lambda: {}; pk._D.clear(); run(pk.pack, tmp, ['cherny-1', 'cherny-1', 'cherny-2', 'cherny-3', 'rouse', 'white']); kc = json.load(open(os.path.join(tmp, 'controls.json'))); ok('a text without sentence members has false marks among the questions, a text named twice stands once', len(kc['1']['false']) > 5 and len(kc['1']['packs']) == len({f for f in os.listdir(tmp) if f.startswith('r1p')}))
with tempfile.TemporaryDirectory() as tmp:
    CY = [f'cyropaedia-{k_}' for k_ in (1, 2, 3, 4)]; pk._D.clear(); told = run(pk.pack, tmp, CY); kc = json.load(open(os.path.join(tmp, 'controls.json'))); np_ = len(kc['1']['packs']); ids_ = [set(re.findall(r'^- \[(.*?)\]', open(os.path.join(tmp, f'r1p{p_}.md'), encoding='utf8').read(), re.M)) for p_ in range(1, np_ + 1)]; c1 = {*kc['1']['hidden'], *kc['1']['wrong'], *kc['1']['false']}
    ok(f'a large work: {np_} packages, {len(c1)} controls, none without', np_ > 12 and all(v & c1 for v in ids_) and 'NO CONTROLS' not in told and len(kc['1']['false']) >= 12)
# the journal: a status is backed by its line, an open place cannot be closed in silence (review of the Charmides and Meno)
import copy as cp_
J_ = lambda R, **k: inf.journal(R, **k); ok('the journal of the real register', J_(L) == [])
xo_ = next(k_ for k_, r in enumerate(L) if r[:3] == ['meno', '84.3', 'λέγειν']); no_ = lambda k_, *v: L[:k_] + [[*L[k_][:7], v[0], *L[k_][8:11], *v[1:]]] + L[k_ + 1:]
ok('an open place closed in silence', has(J_(no_(xo_, 'no mark', '')), 'open_readings.tsv leaves it open')); xt_ = next(k_ for k_, r in enumerate(L) if r[7] == 'taken out')
ok('taken out without a line that says so', has(J_(L, fixes={}), 'taken out without')); ok('added without a line that enters it', has(J_(L, fixes={}), 'added without'))
ok('two readings that are one', has(J_(L, opened=[['meno 84.3', 'λέγειν', 'x', 'q', 'the same', 'the same', 'no infinitive mark', 'w', 'd']]), 'the same reading twice')); ok('a mark twice', has(P(rows(), [A, A, N]), 'the same mark twice'))
# controls that a reader accepted: a third reader sees them; without him the register cannot excuse the reader
xk_ = dict(id='k', t='charmides', sec='169.3', i=inf.one(T['charmides']['W'], *inf.sections(T['charmides'])['169.3'], 'εἶναι'), marks=[], cls='N', fk=['nci', [], []], sbj=[], obj=[], form='εἶναι', reg=['charmides', '169.3', 'εἶναι'])
zk_ = lambda m: dict(m=frozenset(m), f='O', s='nomp', w=[], g=[1], sure='1', note=''); AK_ = {1: {'k': zk_({'nci'})}, 2: {'k': zk_({'nci'})}}; KK_ = {str(r): dict(hidden=[], wrong=[], false={'k': 'nci'}, shown=[]) for r in (1, 2)}
ok('verdicts: an accepted false mark is not held, a refused one is', pk.verdicts({'k': xk_}, AK_, KK_)[1, 'false'] == {'k': False} and pk.verdicts({'k': xk_}, {1: {'k': zk_(())}, 2: {}}, KK_)[1, 'false'] == {'k': True})
ok('... and it goes to the third reader', pk.misled({'k': xk_}, AK_, KK_) == {'k'}); ok('... nobody but a third reader or a decision makes a false mark a right one', 'k' not in pk.settled({'k': xk_}, T, AK_, KK_) and pk.settled({'k': xk_}, T, AK_, KK_, {'k': zk_({'nci'})}) == {'k': 'the key was wrong'} and pk.settled({'k': xk_}, T, {1: AK_[1], 2: {'k': zk_({'nci'})}}, {'1': KK_['1'], '2': dict(KK_['2'], false={})}) == {'k': 'the key was wrong'})
xw_ = {**xk_, 'marks': [[xk_['i'], 'aci', [xk_['i'] + 1], []]], 'cls': 'M', 'near': [xk_['i'] + 2]}; no_ = xk_['i'] - pk.inf_sec(xk_)[0] + 1; KW_ = {str(r): dict(hidden=[], wrong=['k'], false={}, shown=[]) for r in (1, 2)}; aw_ = lambda *w_: {1: {'k': {**zk_({'aci'}), 'w': list(w_)}}, 2: {}}
ok('verdicts: the words of the object accepted, the true words, no mark', [pk.verdicts({'k': xw_}, v_, KW_)[1, 'wrong']['k'] for v_ in (aw_(no_ + 2), aw_(no_ + 1), {1: {'k': zk_(())}, 2: {}})] == [False, True, False])
da_ = T['alcibiades']; ia_ = inf.one(da_['W'], *inf.sections(da_)['115.1'], 'συμφέρειν'); xa_ = dict(id='k', t='alcibiades', sec='115.1', i=ia_, form='συμφέρειν', cls='M', near=[ia_ + 1], marks=[[ia_, 'aci', [ia_ - 2], []]])
ok('words shown as wrong that proved to belong to the mark: the key was wrong; other words: not', pk.settled({'k': xa_}, T, AK_, KW_) == {'k': 'the key was wrong'} and pk.settled({'k': {**xa_, 'near': [ia_ + 3]}}, T, AK_, KW_) == {})
# the kinds of false marks
IV_ = pk.inventory(['charmides', 'meno']); DV_ = {t_: T[t_] for t_ in ('charmides', 'meno')}; FV_ = [(x_, f_) for x_ in IV_ if x_['cls'] == 'N' for q_ in ('aci', 'nci') for f_ in pk.fakes(x_, DV_, q_)]; lm_ = lambda x_, j_: DV_[x_['t']]['L'][DV_[x_['t']]['W'][j_][1]][0]
ok(f'{len(FV_)} false marks: the infinitive and its governing word are no words of it; no stop between', len(FV_) > 100 and all(x_['i'] not in f_[1] and not set(f_[1]) & set(f_[2]) and not any(pk.re.search('[.;·!]', pk.gap(x_, DV_, *sorted((j_, x_['i'])))) for j_ in f_[1] if f_[0] == 'nci') for x_, f_ in FV_))
ok('no false mark whose governing word stands beyond a full stop', all(f_[2][0] not in pk.inf_sec(x_) or not pk.re.search('[.;·!]', pk.gap(x_, DV_, *sorted((f_[2][0], x_['i'])))) for x_, f_ in FV_ if f_[2]))
ok('no false nci after a verb that gives itself away', all(lm_(x_, f_[2][0]) in pk.NEAR for x_, f_ in FV_ if f_[0] == 'nci' and f_[2]))
ok('the person of πείθω, κωλύω is among the words, as object', all(any(DV_[x_['t']]['R'][j_] == 'o' for j_ in f_[1]) for x_, f_ in FV_ if f_[0] == 'aci' and f_[2] and lm_(x_, f_[2][0]) in pk.PERSON))
# the two texts as they stood before the Gorgias was read: false marks are drawn only for a work whose infinitives are not yet read, so the marks that its reading added (register: added) are taken out again; with them the places without a mark are too few (31 December 2026)
PG_ = {t_: inf.data(t_) for t_ in ('protagoras', 'gorgias')}; gd_ = PG_['gorgias']; ga_ = {(inf.one(gd_['W'], *inf.sections(gd_)[r_[1]], r_[2]), q_) for r_ in L if r_[0] == 'gorgias' and r_[7] == 'added' for q_ in r_[3].split('+')}; PG_['gorgias'] = {**gd_, 'C': [c_ for c_ in gd_['C'] if (c_[0], c_[1]) not in ga_]}; ok('the state before the reading: marks taken out', len(ga_) > 100 and len(gd_['C']) - len(PG_['gorgias']['C']) == len(ga_))
data_ = inf.data; inf.data = lambda t_: PG_[t_] if t_ in PG_ else data_(t_); IP_ = pk.inventory(list(PG_)); inf.data = data_; KV_, _ = pk.controls(IP_, PG_, 19); by_ = {x_['id']: x_ for x_ in IP_}; TV_ = [pk.traits(x_, PG_, c_[2], c_[3]) for x_ in IP_ if x_['cls'] == 'M' for c_ in x_['marks'] if c_[1] == 'aci']; FA_ = [by_[i_]['tr'] for i_ in {*KV_[1]['false'], *KV_[2]['false']} if by_[i_]['fk'][0] == 'aci']
ok(f'{len(FA_)} false aci: cut down to the shares of the true ones', len(FA_) > 15 and max(sum(t_[k_] == v_ for t_ in FA_) / len(FA_) - sum(t_[k_] == v_ for t_ in TV_) / len(TV_) for k_ in TV_[0] for v_ in {t_[k_] for t_ in FA_}) < .2)
twin_ = lambda x_: min(sum(t_[k_] != x_['tr'][k_] for k_ in t_) for t_ in TV_)
ok('every false aci has a true twin that differs in one trait at the most', all(twin_(by_[i_]) <= 1 for i_ in {*KV_[1]['false'], *KV_[2]['false']} if by_[i_]['fk'][0] == 'aci'))
# what the review of the Charmides and Meno changed on purpose and nothing noticed
one_of = lambda f_: next(k_ for k_, r in enumerate(L) if f_(r)); put_ = lambda k_, i_, v_: L[:k_] + [[*L[k_][:i_], v_, *L[k_][i_ + 1:]]] + L[k_ + 1:]
ok('a status changed in silence', all(inf.counted(put_(one_of(lambda r: r[7] == a_), 7, b_)) for a_, b_ in (('marked before', 'added'), ('added', 'marked before'), ('taken out', 'no mark')))); ok('a note or a third answer lost', inf.counted(put_(one_of(lambda r: r[10] and r[11]), 11, '')) and inf.counted(put_(one_of(lambda r: r[10]), 10, ''))); ok('the numbers of the real register', inf.counted(L) == [])
ok('open_readings.tsv calls a mark certain where the register is open', has(J_(L, opened=[['meno 89.4', 'λέγεσθαι', 'x', 'q', 'the one', 'the other', 'mark aci, certain', 'w', 'd']]), 'has a certain mark') and not J_(L, opened=[['meno 89.4', 'λέγεσθαι', 'x', 'q', 'the one', 'the other', 'no infinitive mark', 'w', 'd']]))
with tempfile.TemporaryDirectory() as tmp:
    import shutil
    ev_, F_ = {'meno': BK['meno'], 'charmides': BK['charmides']}, 'infinitives_charmides_meno'; shutil.copytree(os.path.join(inf.R, 'tools', 'stages', F_), f'{tmp}/{F_}'); E_ = lambda: inf.evidence(L, ev_, T, tmp); rd_ = lambda x: open(f'{tmp}/{F_}/{x}', encoding='utf8').read(); ok('the evidence of the Charmides and the Meno', E_() == [])
    for x_, f_, w_ in (('decide.tsv', lambda s_: '\n', 'empty file'), ('open.tsv', lambda s_: s_.split('\n', 1)[1], 'not in open.tsv'), ('controls.json', lambda s_: json.dumps({**json.loads(s_), '1': {**json.loads(s_)['1'], 'false': {}}}), 'without a false mark')):
        s_ = rd_(x_); open(f'{tmp}/{F_}/{x_}', 'w', encoding='utf8').write(f_(s_)); ok(f'evidence: {x_} spoiled', has(E_(), w_)); open(f'{tmp}/{F_}/{x_}', 'w', encoding='utf8').write(s_)
print(f'infinitives: {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
