#!/usr/bin/env python3
"""ἐπί "against" in Plato and Xenophon: the register follows from the kept answers of the readers, the marks of the texts (key I) from the register, a doubt stands in the journal of open readings and has no mark; and what is changed is noticed."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import epi_uses as p, echo_uses as e, infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
R = p.lines(); D = {t: inf.data(t) for t in p.TEXTS}; A, wrong = p.answers(); O = e.opened(); ok(f'the kept answers are those that were recorded {wrong[:2]}', not wrong)
z = p.check(R, D, A, O); ok(f'the register follows from the answers {z[:3]}', z == []); ok('every ἐπί with accusative once', len(R) == sum(p.asked(d)(j) for d in D.values() for j in range(len(d['W']))) == len({tuple(r[:3]) for r in R}))
ok('the marks of the texts are those of the register', all(sorted(x for x in d['I'] if x[1] == p.ID) == sorted(p.marks(t, d, R)) for t, d in D.items()))
i = {tuple(r[:3]): r[3:7] for r in R}
for q, want in ((('anabasis-6', '3.25', 'ἐπὶ'), ['H', 'ἥξειν πολεμίους', '1', 'two']), (('anabasis-1', '2.1', 'ἐπὶ'), ['H', 'ἁθροίζει τούτους', '1', 'third']), (('apology', '21.2', 'ἐπὶ'), None), (('cyropaedia-7', '4.1', 'ἐπὶ'), ['O', '-', '0', 'third'])): ok(f'{q}: {i.get(q)}', i.get(q) == want if want else i.get(q, ['O'])[0] == 'O')
P = json.load(open(os.path.join(p.HERE, 'planted_third.json'))); ok('the planted answers of the third reader were put right', all((A[2][k][0] == 'H') == (v == 'H') for k, v in P.items()))
T = json.load(open(os.path.join(e.R, 'data', 'idioms.json'), encoding='utf8'))[p.ID]; ok('explanation in Greek, Russian, English, Georgian', len(T) == 4 and 'против' in T[1] and 'against' in T[2] and 'წინააღმდეგ' in T[3])
def broken(why, rows=None, ans=None, journal=None):
    Q, B, C = [list(r) for r in R], copy.deepcopy(A), list(O)
    if rows: rows(Q)
    if ans: ans(B)
    if journal: C = [x for x in C if not journal(x)]
    ok(f'noticed: {why}', bool(p.check(Q, D, B, C)))
at = next(k for k, r in enumerate(R) if r[:3] == ['anabasis-6', '3.25', 'ἐπὶ']); go = next(k for k, r in enumerate(R) if r[3] == 'O' and r[5] == '1'); un = next(k for k, r in enumerate(R) if r[3] == 'H' and r[5] == '0'); key = next(k for k, v in A[0].items() if v[0] == 'H' and k.startswith('anabasis-6.3.25'))
broken('an attack made a plain direction', lambda Q: Q[at].__setitem__(3, 'O')); broken('a plain direction made an attack', lambda Q: Q[go].__setitem__(3, 'H')); broken('another verb', lambda Q: Q[at].__setitem__(4, 'πολεμίους')); broken('a doubt smoothed over', lambda Q: Q[un].__setitem__(5, '1')); broken('a line left out', lambda Q: Q.pop(at)); broken('a line twice with another code', lambda Q: Q.append([*Q[go][:3], 'H', *Q[go][4:]]))
broken('one reader changed', ans=lambda B: B[0][key].__setitem__(0, 'D')); broken('an answer lost', ans=lambda B: B[1].pop(key)); broken('an answer for no place', ans=lambda B: B[0].__setitem__('meno.1.1.1', ['H', '-', '1', ''])); broken('an open place not in the journal', journal=lambda x: x[0] == 'phaedo 106.2' and x[1] == 'ἐπ’')
print(f'ἐπί with accusative: {len(R)} places, {sum(r[3] == "H" and r[5] == "1" for r in R)} against somebody, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
