#!/usr/bin/env python3
"""The sense chosen place by place (tools/senses.py): the kept answers give the register, spoilt ones are refused, the two bearers of a name stand where they were read, no lemma has two rules, and the choice does not ask the voice.
The card: ONLY_SENSES=1 python3 tools/test_browser.py. exit 1 on a failure"""
import copy, json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import senses as s, voice_uses as v, infinitives as inf
n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
S = s.senses(); D = {t: inf.data(t) for t in v.TEXTS}; W, b = s.made(D, S); U = v.rows(s.USES); J, c = s.data(U, D, S)
ok(f'answers and register {b[:2]}', not b and U == W and not c); ok('data/senses.json is made from them', json.load(open(s.OUT, encoding='utf8')) == J)
at = {}
for r in U: at.setdefault((r[0], r[1]), set()).add(r[4])
for k, want in ((('Ἴων', 'ion'), {'R'}), (('Ἴων', 'psymposium'), {'I'}), (('Γωβρύας', 'cyropaedia-5'), {'A'}), (('Γωβρύας', 'anabasis-1'), {'P'}), (('Ἀρίστιππος', 'phaedo'), {'C'}), (('Ἀρίστιππος', 'meno'), {'T'}), (('Ἀρίστιππος', 'memorabilia-2'), {'C'}), (('Οὐρανία', 'phaedrus'), {'M'}), (('Οὐρανία', 'psymposium'), {'M', 'V'})): ok(f'{k}: {at.get(k)}', at.get(k) == want)
ok('Smp. 187 is the Muse, 180 Aphrodite', {(r[2].split('.')[0], r[4]) for r in U if r[:2] == ['Οὐρανία', 'psymposium']} == {('180', 'V'), ('181', 'V'), ('187', 'M')})
# the bearer in every text, as the works themselves have it, so that a mistake of both readers is seen too
WHO = {'Γωβρύας': lambda t: {'P'} if t.startswith('anabasis') else {'A'}, 'Ἴων': lambda t: {'R'} if t == 'ion' else {'I'}, 'Ἀρίστιππος': lambda t: {'C'} if t.startswith('memorabilia') or t == 'phaedo' else {'T', '?'} if t == 'white' else {'T'}}
for k, x in at.items():
    if k[0] in WHO: ok(f'{k}: {x}', x <= WHO[k[0]](k[1]))
def spoilt(why, change):
    with tempfile.TemporaryDirectory() as tmp:
        h = os.path.join(tmp, 'a'); shutil.copytree(s.HERE, h); q = os.path.join(h, 'names', 'r1.ans.tsv'); L = open(q, encoding='utf8').read().rstrip('\n').split('\n'); change(L); open(q, 'w', encoding='utf8').write('\n'.join(L) + '\n')
        o = os.path.join(h, 'names'); open(os.path.join(o, 'files.tsv'), 'w', encoding='utf8').write(''.join(f'{g}\t{s.e.digest(open(os.path.join(o, g), "rb").read())}\n' for g in sorted(os.listdir(o)) if g != 'files.tsv')); w, x = s.made(D, S, h); return w, x
def put(k, y):
    def go(L): c = L[0].split('\t'); c[k] = y; L[0] = '\t'.join(c)
    return go
for why, f in (('doubled', lambda L: (L.insert(0, L[0]), L.__setitem__(-1, f'END\t{len(L) - 1}'))), ('no last line', lambda L: L.pop()), ('one missing', lambda L: (L.pop(0), L.__setitem__(-1, f'END\t{len(L) - 1}'))), ('no certainty', put(2, '')), ('unknown sense', put(1, 'Z')), ('small letter', put(1, 'r'))): ok(f'refused: {why}', spoilt(why, f)[1])
w, x = spoilt('unsure', put(2, '0')); ok('an unsure answer leaves the place open', not x and sum(r[4] == '?' for r in w) == sum(r[4] == '?' for r in U) + 1)
ok('noticed: a place without a sense', s.data(U[1:], D, S)[1]); ok('noticed: a sense the lemma does not have', s.data([[*U[0][:4], 'Z', 'x'], *U[1:]], D, S)[1]); ok('noticed: twice', s.data([U[0], *U], D, S)[1]); ok('noticed: twice, the first line open', s.data([[*U[0][:4], '?', 'x'], *U], D, S)[1])
try: s.senses([['διαλέγω', 'A', 'x', 'x', 'x', 'x', 'a', 'x']]); ok('a lemma with a rule by voice too is refused', False)
except SystemExit: ok('a lemma with a rule by voice too is refused', True)
# a verb with one sense in forms of both voices, two senses in forms of one: the program takes it as it is read
T = s.senses([['πείθω', 'P', 'πείθω', 'persuade', 'убеждать', 'x', 'a', 'made up'], ['πείθω', 'O', 'πείθομαι', 'obey', 'слушаться', 'x', 'm', 'made up']]); E = {'crito': D['crito']}; P = s.places(E, T)
R = [[l, t, q, inf.spot(E[t], q, [j]), 'PO'[k % 2], 'made up'] for k, (l, t, q, j) in enumerate(P.values())]; K, z = s.data(R, E, T); ok(f'a verb read place by place: {len(R)}', len(R) > 9 and not z and set(K['x']['crito'].values()) == {'P', 'O'})
print(f'senses by place: {len(U)} places, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
