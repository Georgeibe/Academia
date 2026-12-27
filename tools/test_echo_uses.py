#!/usr/bin/env python3
"""ἔχω in Plato and Xenophon: the register tools/echo_uses.tsv is complete and true of the texts, the marks of data/TEXT.json (key I) are those of the register, the explanations stand in three languages; and the check notices what is changed."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import echo_uses as e, infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
R = e.lines(); D = {t: inf.data(t) for t in e.TEXTS}; b = e.check(R, D); ok(f'the register is true of the texts {b[:3]}', b == [])
ok('every ἔχω once', len(R) == sum(d['L'][w[1]][0] == 'ἔχω' for d in D.values() for w in d['W']) == len({tuple(r[:3]) for r in R}))
M = {t: sorted(x for x in d['I'] if x[1] in e.IDS) for t, d in D.items()}; ok('the marks of the texts are those of the register', M == {t: sorted(e.marks(t, d, R)) for t, d in D.items()})
i = {(r[0], r[1], r[2]): r for r in R}
for p, code, mark, w in ((('meno', '70.1', 'ἔχεις'), 'I', 'echo_inf', 'εἰπεῖν'), (('phaedrus', '257.3', 'ἔχω'), 'R', 'echo_ptc', 'θαυμάσας'), (('gorgias', '490.5', 'ἔχων'), 'E', 'echo_echon', 'φλυαρεῖς'), (('laches', '193.1', 'ἔχει'), 'P', '-', '-'),
    (('anabasis-7', '7.27', 'ἔχεις'), 'H', 'echo_ptc_own', 'καταστρεψάμενος'), (('anabasis-1', '3.14', 'ἔχομεν'), 'H', 'echo_ptc_open', 'ἀνηρπακότες'), (('cyropaedia-8', '8.24', 'εἶχε'), 'P', '-', '-')):
    ok(f'{p}: {i.get(p)}', p in i and i[p][3:6] == [code, mark, w])
T = json.load(open(os.path.join(inf.R, 'data', 'idioms.json'), encoding='utf8')); ok('explanations in Greek, Russian, English, Georgian', all(len(T.get(k, [])) == 4 and all(len(z) > 5 for z in T[k]) for k in e.IDS))
ok('... each in its own language', all(any('а' <= c <= 'я' for c in T[k][1]) and not any('а' <= c <= 'я' for c in T[k][0] + T[k][2] + T[k][3]) and any('ა' <= c <= 'ჰ' for c in T[k][3]) for k in e.IDS))
for k in e.IDS: ok(f'{k} is used', any(r[4] == k for r in R))
def broken(why, f):
    Q = [list(r) for r in R]; f(Q); ok(f'noticed: {why}', e.check(Q, D))
m = next(k for k, r in enumerate(R) if r[:3] == ['meno', '70.1', 'ἔχεις'])
def put(k, v): return lambda Q: Q[m].__setitem__(k, v)
broken('a line left out', lambda Q: Q.pop(m)); broken('a line twice', lambda Q: Q.append(Q[m])); broken('a word that is not there', put(5, 'λέγειν')); broken('a word that is no infinitive', put(5, 'μοι')); broken('another mark than the code has', put(4, 'echo_adv'))
broken('a form that is no ἔχω', put(2, 'εἰπεῖν')); broken('an unknown code', put(3, 'Z')); broken('unsure and marked', put(6, '0')); broken('an unknown text', put(0, 'nosuch')); broken('possession with a mark', put(3, 'P')); broken('a mark left out', put(4, '-'))
# the register follows from the kept answers of the readers and the decisions
A, wrong = e.answers(); DEC = e.rd('decisions.tsv'); O = e.opened(); ok(f'the kept answers are those that were recorded {wrong[:2]}', wrong == [])
z = e.against(R, D, A, DEC); ok(f'every line follows from the answers or from a decision with its reason {z[:3]}', z == []); z = e.journal(R, D, O); ok(f'the unsure lines are those of the journal of open readings {z[:3]}', z == [])
ok('both readers have all places, the third only the disputed and the planted ones', len(A[0]) - ('END' in A[0]) == len(A[1]) - ('END' in A[1]) == len(R))
import copy
def strays(why, rows=None, ans=None, dec=None, word=None):
    Q, B, C = [list(r) for r in R], copy.deepcopy(A), [list(r) for r in DEC]
    if rows: rows(Q)
    if ans: ans(B)
    if dec: dec(C)
    z = e.against(Q, D, B, C); ok(f'noticed: {why} {z[:1]}', bool(z) and (word is None or any(word in x[0] for x in z)))
at = lambda *p: next(k for k, r in enumerate(R) if r[:3] == [*p])
own, third = at('anabasis-7', '7.27', 'ἔχεις'), next(k for k, r in enumerate(R) if r[7] == 'third' and r[3] in 'IS' and r[6] == '1')
strays('possession turned into another code that is sound in itself', lambda Q: Q[at('laches', '193.1', 'ἔχει')].__setitem__(3, 'N'), word='code')
strays('another infinitive of the same sentence', lambda Q: Q[at('apology', '20.1', 'εἴχομεν')].__setitem__(5, 'λαβεῖν'), word='words')
strays('a doubt smoothed over', lambda Q: Q[at('anabasis-1', '3.14', 'ἔχομεν')].__setitem__(6, '1'), word='sure')
strays('the third reader said to be two who agree', lambda Q: Q[third].__setitem__(7, 'two'), word='who')
strays('own force turned back into periphrasis', lambda Q: Q[own].__setitem__(3, 'R'), word='code')
strays('the answer of one reader changed', ans=lambda B: B[0]['meno.70.1.1'].__setitem__(0, 'P'), word='no third')
strays('an answer lost', ans=lambda B: B[1].pop('meno.70.1.1'), word='not read by two')
strays('the answer of the third lost', ans=lambda B: B[2].pop('cyropaedia-1.3.17.79'), word='no third')
strays('a third reading nobody needed', ans=lambda B: B[2].__setitem__('meno.70.1.1', ['I', '-', '1', '']), word='nothing asked')
strays('a decision left out', dec=lambda C: C.pop(0)); strays('a decision without a reason', dec=lambda C: C[0].__setitem__(4, 'so'), word='reason')
strays('a decision that repeats the answers', dec=lambda C: C.append(['meno.70.1.1', 'I', 'εἰπεῖν', '1', 'a reason that is long enough to pass']), word='decides nothing')
strays('a decision for a place that does not exist', dec=lambda C: C.append(['meno.70.1.99', 'I', 'εἰπεῖν', '1', 'a reason that is long enough to pass']), word='for no place')
U = [x for x in O if x[0] == 'anabasis-1 3.14' and x[1] == 'ἔχομεν']; ok('noticed: an open place not in the journal, one that is there but sure in the register', len(U) == 1 and e.journal(R, D, [x for x in O if x not in U]) and e.journal([[*r[:6], '1', *r[7:]] if k == at('anabasis-1', '3.14', 'ἔχομεν') else r for k, r in enumerate(R)], D, O))
broken('own force without its participle', lambda Q: Q[own].__setitem__(5, '-')); broken('an open participle shown as settled', lambda Q: Q[at('anabasis-1', '3.14', 'ἔχομεν')].__setitem__(4, 'echo_ptc_own'))
good = ['P', '-', '1', '']   # what a reader left out is never filled in for him
for why, q in (('no certainty', ['P', '-', '', '']), ('certainty 2', ['P', '-', '2', '']), ('unknown code', ['X', '-', '1', '']), ('no code', ['', '-', '1', '']), ('two letters', ['IA', '-', '1', '']), ('three fields', ['P', '-', '1']), ('a word without number', ['I', 'λέγειν', '1', '']), ('a negative number', ['I', '-2:λέγειν', '1', ''])): ok(f'refused: {why}', e.fault(q, e.MARK, 0) and not e.fault(good, e.MARK, 0))
print(f'uses of ἔχω: {len(R)} places, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
