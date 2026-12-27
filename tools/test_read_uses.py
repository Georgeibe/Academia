#!/usr/bin/env python3
"""ἐπί "against", οἴχομαι + participle in Plato and Xenophon (tools/read_uses.py): each register follows from the kept answers of the readers, the marks of the texts (key I) from the register, a doubt stands in the journal of open readings and has no mark; and what is changed is noticed."""
import copy, json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import read_uses as p, echo_uses as e, infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
D = {t: inf.data(t) for t in p.TEXTS}; O = e.opened(); u, v = p.USES; R = u.lines(); A, wrong = p.answers(u); ok(f'the kept answers are those that were recorded {wrong[:2]}', not wrong)
z = p.check(u, R, D, A, O); ok(f'the register follows from the answers {z[:3]}', z == []); ok('every ἐπί with accusative once', len(R) == sum(u.asked(d)(j) for d in D.values() for j in range(len(d['W']))) == len({tuple(r[:3]) for r in R}))
ok('the marks of the texts are those of the register', all(sorted(x for x in d['I'] if x[1] == u.mark) == sorted(p.marks(u, t, d, R)) for t, d in D.items()))
i = {tuple(r[:3]): r[3:7] for r in R}
for q, want in ((('anabasis-6', '3.25', 'ἐπὶ'), ['H', 'ἥξειν πολεμίους', '1', 'two']), (('anabasis-1', '2.1', 'ἐπὶ'), ['H', 'ἁθροίζει τούτους', '1', 'third']), (('apology', '21.2', 'ἐπὶ'), None), (('cyropaedia-7', '4.1', 'ἐπὶ'), ['O', '-', '0', 'third'])): ok(f'{q}: {i.get(q)}', i.get(q) == want if want else i.get(q, ['O'])[0] == 'O')
P = json.load(open(os.path.join(u.here, 'planted_third.json'))); ok('the planted answers of the third reader were put right', all((A[2][k][0] == 'H') == (v == 'H') for k, v in P.items()))
T = json.load(open(os.path.join(e.R, 'data', 'idioms.json'), encoding='utf8'))[u.mark]; ok('explanation in Greek, Russian, English, Georgian', len(T) == 4 and 'против' in T[1] and 'against' in T[2] and 'წინააღმდეგ' in T[3])
def broken(why, rows=None, ans=None, journal=None, use=None):
    w = use or u; Q, B, C = [list(r) for r in (w.lines() if use else R)], copy.deepcopy(p.answers(w)[0] if use else A), list(O)
    if rows: rows(Q)
    if ans: ans(B)
    if journal: C = [x for x in C if not journal(x)]
    ok(f'noticed: {why}', bool(p.check(w, Q, D, B, C)))
at = next(k for k, r in enumerate(R) if r[:3] == ['anabasis-6', '3.25', 'ἐπὶ']); go = next(k for k, r in enumerate(R) if r[3] == 'O' and r[5] == '1'); un = next(k for k, r in enumerate(R) if r[3] == 'H' and r[5] == '0'); key = next(k for k, v in A[0].items() if v[0] == 'H' and k.startswith('anabasis-6.3.25'))
broken('an attack made a plain direction', lambda Q: Q[at].__setitem__(3, 'O')); broken('a plain direction made an attack', lambda Q: Q[go].__setitem__(3, 'H')); broken('another verb', lambda Q: Q[at].__setitem__(4, 'πολεμίους')); broken('a doubt smoothed over', lambda Q: Q[un].__setitem__(5, '1')); broken('a line left out', lambda Q: Q.pop(at)); broken('a line twice with another code', lambda Q: Q.append([*Q[go][:3], 'H', *Q[go][4:]]))
broken('one reader changed', ans=lambda B: B[0][key].__setitem__(0, 'D')); broken('an answer lost', ans=lambda B: B[1].pop(key)); broken('an answer for no place', ans=lambda B: B[0].__setitem__('meno.1.1.1', ['H', '-', '1', ''])); broken('an open place not in the journal', journal=lambda x: x[0] == 'phaedo 106.2' and x[1] == 'ἐπ’')
V = v.lines(); B, wrong = p.answers(v); ok(f'οἴχομαι: the kept answers {wrong[:2]}', not wrong); z = p.check(v, V, D, B, O); ok(f'οἴχομαι: the register follows from the answers {z[:3]}', z == [])
ok('οἴχομαι: every form once', len(V) == sum(v.asked(d)(j) for d in D.values() for j in range(len(d['W']))) == len({tuple(r[:3]) for r in V})); ok('οἴχομαι: the marks of the texts are those of the register', all(sorted(x for x in d['I'] if x[1] == v.mark) == sorted(p.marks(v, t, d, V)) for t, d in D.items()))
i = {tuple(r[:3]): r[3:6] for r in V}
for q, want in ((('anabasis-6', '3.26', 'οἴχεσθαι'), ['K', 'ἀποδράντας', '1']), (('apology', '32.4', 'ᾠχόμην'), ['K', 'ἀπιὼν', '1']), (('anabasis-7', '2.10', 'ᾤχετο'), ['P', 'ἀκούσας#2', '1']), (('anabasis-4', '5.24', 'ᾤχετο'), ['P', 'θηράσων', '1']), (('anabasis-1', '4.8', 'οἴχονται'), ['N', '-', '1']), (('phaedo', '91.3', 'οἰχήσομαι'), ['K', 'ἐγκαταλιπὼν', '0'])): ok(f'{q}: {i.get(q)}', i.get(q) == want)
P = json.load(open(os.path.join(v.here, 'planted_third.json'))); ok('οἴχομαι: the planted answers of the third reader were put right', all(B[2][k][0] == x for k, x in P.items()))
at = next(k for k, r in enumerate(V) if r[:2] == ['anabasis-6', '3.26']); ci = next(k for k, r in enumerate(V) if r[3] == 'P')
broken('οἴχομαι: a circumstance taken for the construction', lambda Q: Q[ci].__setitem__(3, 'K'), use=v); broken('οἴχομαι: φοβηθέντας instead of ἀποδράντας', lambda Q: Q[at].__setitem__(4, 'φοβηθέντας'), use=v); broken('οἴχομαι: a line left out', lambda Q: Q.pop(at), use=v); broken('οἴχομαι: an open place not in the journal', journal=lambda x: x[0] == 'phaedo 91.3', use=v)
# the answer files themselves: a copy of the folder with one line spoilt, its list of files made anew, must be refused, never read as something else
def spoilt(why, change, f='r1p1.ans.tsv', use=None):
    w = use or u
    with tempfile.TemporaryDirectory() as tmp:
        here = os.path.join(tmp, 'a'); shutil.copytree(w.here, here); q = os.path.join(here, f); L = open(q, encoding='utf8').read().rstrip('\n').split('\n'); change(L); open(q, 'w', encoding='utf8').write('\n'.join(L) + '\n')
        now = {g: e.digest(open(os.path.join(here, g), 'rb').read()) for g in os.listdir(here) if g != 'files.tsv'}; open(os.path.join(here, 'files.tsv'), 'w', encoding='utf8').write(''.join(f'{g}\t{h}\n' for g, h in sorted(now.items())))
        old, w.here = w.here, here
        try: B, b = p.answers(w); m = p.made(w, D, B)[1] if not b else []
        except Exception as x: b, m = [], []; print('   stopped:', type(x).__name__, x)
        finally: w.here = old
        ok(f'refused, and by its own fault: {why}: {(b + m)[:2]}', any(x[0] not in ('not read by two', 'the readers differ and no third decided') for x in b + m))
def field(k, v, row=lambda c: True):
    def go(L):
        i = next(i for i, l in enumerate(L) if l[0] not in '#E' and row(l.split('\t'))); c = l = L[i].split('\t'); c[k] = v(c[k]) if callable(v) else v; L[i] = '\t'.join(c)
    return go
hostile = lambda c: c[1] == 'H'; first = lambda L: next(i for i, l in enumerate(L) if l[0] not in '#E')
def twice(L): c = L[first(L)].split('\t'); L.insert(len(L) - 1, '\t'.join([c[0], 'H' if c[1] != 'H' else 'D', *c[2:]])); L[-1] = f'END\t{int(L[-1].split(chr(9))[1]) + 1}'
spoilt('a place answered twice', twice); spoilt('a place answered twice alike', lambda L: (L.insert(first(L), L[first(L)]), L.__setitem__(-1, 'END\t240'))); spoilt('no word on certainty', field(3, '')); spoilt('certainty neither 0 nor 1', field(3, '2')); spoilt('certainty "yes"', field(3, 'yes')); spoilt('an unknown code', field(1, 'X')); spoilt('no code', field(1, '')); spoilt('a code in small letters', field(1, 'h', hostile))
spoilt('a line cut off', lambda L: L.__setitem__(first(L), '\t'.join(L[first(L)].split('\t')[:3]))); spoilt('the last line missing', lambda L: L.pop()); spoilt('fewer answers than the last line says', lambda L: L.__setitem__(-1, 'END\t240'))
spoilt('another word at this number', field(2, lambda v: v.split(',')[0].split(':')[0] + ':ἀνήρ', hostile)); spoilt('number 0', field(2, lambda v: '0:' + v.split(',')[0].split(':')[1], hostile)); spoilt('a negative number', field(2, lambda v: '-1:' + v.split(',')[0].split(':')[1], hostile)); spoilt('a number beyond the text', field(2, lambda v: '999999:' + v.split(',')[0].split(':')[1], hostile))
spoilt('a word without number', field(2, lambda v: v + ',πολεμίους', hostile)); spoilt('a number that is none', field(2, lambda v: 'x:' + v.split(',')[0].split(':')[1], hostile)); spoilt('the third reader without certainty', field(3, ''), 'third.ans.tsv')
def far(L):      # the right word, but in another sentence
    t = 'anabasis-6'; W = D[t]['W']; pl = {x[0]: x for x in u.places(t, D[t])}
    for i, l in enumerate(L):
        c = l.split('\t')
        if c[0] in pl and c[1] == 'H':
            f = c[2].split(',')[0].split(':')[1]; _, a, j = pl[c[0]][:3]; k = next((k for k in range(j + 80, len(W)) if W[k][0] == f), None)
            if k: c[2] = f'{k - a + 1}:{f}'; L[i] = '\t'.join(c); return
    raise KeyError('no such answer')
spoilt('a number beyond the sentence shown', far, next(f for f in sorted(os.listdir(u.here)) if f.startswith('r1p') and any(l.startswith('anabasis-6.') and l.split('\t')[1] == 'H' for l in open(os.path.join(u.here, f), encoding='utf8'))))
K = lambda c: c[1] == 'K'
spoilt('οἴχομαι: a place answered twice alike', lambda L: (L.insert(first(L), L[first(L)]), L.__setitem__(-1, 'END\t111')), use=v); spoilt('οἴχομαι: no word on certainty', field(3, ''), use=v); spoilt('οἴχομαι: a code of the other register', field(1, 'H'), use=v); spoilt('οἴχομαι: another word at this number', field(2, lambda x: x.split(':')[0] + ':ἀνήρ', K), use=v); spoilt('οἴχομαι: number 0', field(2, lambda x: '0:' + x.split(',')[0].split(':')[1], K), use=v); spoilt('οἴχομαι: the last line missing', lambda L: L.pop(), use=v)
print(f'ἐπί with accusative: {len(R)} places, {sum(r[3] == "H" and r[5] == "1" for r in R)} against somebody; οἴχομαι: {len(V)}, {sum(r[3] == "K" and r[5] == "1" for r in V)} with the participle of the construction; {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
