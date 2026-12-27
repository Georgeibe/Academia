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
for p, code, mark, w in ((('meno', '70.1', 'ἔχεις'), 'I', 'echo_inf', 'εἰπεῖν'), (('phaedrus', '257.3', 'ἔχω'), 'R', 'echo_ptc', 'θαυμάσας'), (('gorgias', '490.5', 'ἔχων'), 'E', 'echo_echon', 'φλυαρεῖς'), (('laches', '193.1', 'ἔχει'), 'P', '-', '-')):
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
print(f'uses of ἔχω: {len(R)} places, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
