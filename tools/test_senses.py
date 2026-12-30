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
# common words (30 December 2026): rest and being in the Sophist, strife only where the Stranger speaks of the sickness of the soul; the odd numbers of the last proof of the Phaedo
so = [r for r in U if r[:2] == ['στάσις', 'sophist']]; ok(f'στάσις of the Sophist: {len(so)}', len(so) == 22 and {r[2].split('.')[0] for r in so if r[4] == 'S'} == {'228'} and {r[4] for r in so if r[2].split('.')[0] != '228'} == {'R'} and sum(r[4] == 'S' for r in so) == 3)
ok('οὐσία of the Sophist is being', [r[4] for r in U if r[:2] == ['οὐσία', 'sophist']] == ['B'] * 25)
ok('περισσός of the last proof of the Phaedo is odd', {r[4] for r in U if r[:2] == ['περισσός', 'phaedo'] and 103 <= int(r[2].split('.')[0]) <= 106} == {'O'})
ok('the ὕλη of the Oeconomicus is weeds, not wood', {r[4] for r in U if r[:2] == ['ὕλη', 'oeconomicus']} == {'B'})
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
# the sheet the readers had is kept, and an answer counts only for the sentence it was given for
def sheet(change, listed=True):
    """made() on a copy of the answers whose sheet.md is changed"""
    with tempfile.TemporaryDirectory() as tmp:
        h = os.path.join(tmp, 'a'); shutil.copytree(s.HERE, h); o = os.path.join(h, 'names'); q = os.path.join(o, 'sheet.md'); L = change(open(q, encoding='utf8').read().rstrip('\n').split('\n\n'))
        open(q, 'w', encoding='utf8').write('\n\n'.join(L) + '\n') if L is not None else os.remove(q)
        if listed: open(os.path.join(o, 'files.tsv'), 'w', encoding='utf8').write(''.join(f'{g}\t{s.e.digest(open(os.path.join(o, g), "rb").read())}\n' for g in sorted(os.listdir(o)) if g != 'files.tsv'))
        return {z[0] for z in s.made(D, S, h)[1]}
ok('the kept sheet is that of the text', sheet(lambda L: L) == set())
ok('refused: no sheet kept', 'no sheet kept' in sheet(lambda L: None)); ok('refused: a place not on the sheet', 'not on the sheet' in sheet(lambda L: L[1:])); ok('refused: a place twice on the sheet', 'twice on the sheet' in sheet(lambda L: [L[0], *L]))
ok('refused: a sheet changed after it was recorded', 'a kept file changed, is gone or is not in the list' in sheet(lambda L: [L[0] + ' x', *L[1:]], False))
# places read again because the sentence itself changed (again.tsv): the later answers count, and only then
def again(change):
    with tempfile.TemporaryDirectory() as tmp:
        h = os.path.join(tmp, 'a'); shutil.copytree(s.HERE, h); change(h)
        for o in ('life', 'quotes'): o = os.path.join(h, o); open(os.path.join(o, 'files.tsv'), 'w', encoding='utf8').write(''.join(f'{g}\t{s.e.digest(open(os.path.join(o, g), "rb").read())}\n' for g in sorted(os.listdir(o)) if g != 'files.tsv'))
        return {z[:2] for z in s.made(D, S, h)[1]}
P3 = 'cherny-2.101.4.4'
ok('a place read again is taken once', not again(lambda h: None)); ok('refused: in two sets without again.tsv', ('in two sets', P3) in again(lambda h: os.remove(os.path.join(h, 'quotes', 'again.tsv'))))
def same(h):          # the older sheet had the sentence of now: no reason to read again
    q = os.path.join(h, 'life', 'sheet.md'); B = open(q, encoding='utf8').read().strip().split('\n\n'); new = next(b for b in open(os.path.join(h, 'quotes', 'sheet.md'), encoding='utf8').read().strip().split('\n\n') if b.startswith('### ' + P3 + '\n'))
    open(q, 'w', encoding='utf8').write('\n\n'.join(new if b.startswith('### ' + P3 + '\n') else b for b in B) + '\n')
ok('refused: read again though the sentence is the same', ('in two sets', P3) in again(same))
X = copy.deepcopy(S); X['Ἀρίστιππος'] = {'C': S['Ἀρίστιππος']['T'], 'T': S['Ἀρίστιππος']['C']}
ok('refused: the letters of two senses exchanged since the reading', {z[:3] for z in s.made(D, X)[1]} >= {('the letter had another meaning when it was read', 'Ἀρίστιππος', 'C'), ('the letter had another meaning when it was read', 'Ἀρίστιππος', 'T')})
def context(change):
    """made() on a text changed near the first place of the Ion: {(fault, id)}"""
    d = copy.deepcopy(D['ion']); j = next(i for i, w in enumerate(d['W']) if d['L'][w[1]][0] == 'Ἴων'); change(d, j); return {z[:2] for z in s.made({**D, 'ion': d}, S)[1]}
def word(d, j, new):          # the word in the list and in the printed section
    old = d['W'][j][0]; sec = next(k for k, (a, b) in inf.sections(d).items() if a <= j < b); d['W'][j][0] = new
    for q in d['pages']:
        for x in q[1]:
            if f'{q[0]}.{x[0]}' == sec: x[1] = x[1].replace(old, new, 1)
first = next(i for i, p_ in s.places(D, S).items() if p_[1] == 'ion')
ok('noticed: another word in the sentence of a place, the name itself unchanged', ('the context is not the one that was read', first) in context(lambda d, j: word(d, j - 1, 'ἄλλον')))
ok('noticed: the name itself in another case', ('the context is not the one that was read', first) in context(lambda d, j: word(d, j, 'Ἴωνος')))
far = context(lambda d, j: word(d, len(d['W']) - 1, 'ἄλλο')); ok(f'a change elsewhere in the text touches no answer: {sorted(far)[:2]}', first not in {z[1] for z in far})
# an open place reaches the card as open, with what the readers held to be likelier; never as a sense
o_ = [r for r in U if r[4] == '?']; X_ = [(D[t]['L'][D[t]['W'][int(i) - 1][1]][0], v_) for t, q in J['x'].items() for i, v_ in q.items() if v_[0] == '?']
ok(f'open places are handed to the card: {len(X_)}', len(X_) == len(o_) > 0 and all(len(z) > 1 and set(z[1:]) <= set(S[l]) for l, z in X_) and [z for l, z in X_ if l in WHO] == ['?T'])
w, x = spoilt('apart', put(1, 'T')); q_ = next(v_ for i, v_ in s.data(w, D, S)[0]['x']['phaedo'].items() if D['phaedo']['L'][D['phaedo']['W'][int(i) - 1][1]][0] == 'Ἀρίστιππος'); ok(f'two readers apart: both letters, no preference: {q_}', set(q_[1:]) == {'C', 'T'} and q_[0] == '?')
# a verb with one sense in forms of both voices, two senses in forms of one: the program takes it as it is read
T = s.senses([['πείθω', 'P', 'πείθω', 'persuade', 'убеждать', 'x', 'a', 'made up'], ['πείθω', 'O', 'πείθομαι', 'obey', 'слушаться', 'x', 'm', 'made up']]); E = {'crito': D['crito']}; P = s.places(E, T)
R = [[l, t, q, inf.spot(E[t], q, [j]), 'PO'[k % 2], 'made up'] for k, (l, t, q, j) in enumerate(P.values())]; K, z = s.data(R, E, T); ok(f'a verb read place by place: {len(R)}', len(R) > 9 and not z and set(K['x']['crito'].values()) == {'P', 'O'})
print(f'senses by place: {len(U)} places, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
