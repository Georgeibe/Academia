#!/usr/bin/env python3
"""Expressions settled in the sentence (tools/idiom_uses.tsv, tools/idioms.py settle): the data hold what the register says, the places of the sample check show the right expression, a line whose words or mark are not there is refused.
exit 1 on a failure"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = bad = 0
def ok(what, x):
    global n, bad
    n += 1
    if not x: bad += 1; print('FAIL', what)
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools/idiom_uses.tsv'), encoding='utf8') if l.strip() and l[0] != '#']
ID = json.load(open(os.path.join(R, 'data/idioms.json'), encoding='utf8')); D = {t: json.load(open(os.path.join(R, f'data/{t}.json'), encoding='utf8')) for t in {r[0] for r in rows}}
def words(t, s, W):
    d = D[t]; sec = {f'{p[0]}.{x[0]}': x[2] for p in d['pages'] for x in p[1]}; at = []
    for w in W:
        w, _, z = w.partition('@'); a, b = sec[z or s]; f, _, k = w.partition('#'); at.append([i for i in range(a - 1, b) if d['W'][i][0] == f][int(k or 1) - 1])
    return at
def marks(t, at): return {m[1] for m in D[t]['I'] if set(at) & set(m[0])}
ok('six columns, both readers named', all(len(r) == 6 and r[5] for r in rows)); ok('no place twice', len({(r[0], r[1], r[2], r[3], r[4]) for r in rows}) == len(rows))
for t, s, W, old, new, why in rows:
    M = marks(t, words(t, s, W.split(' ')))
    ok(f'{t} {s} {W}: {new} in the data, {old} gone: {M}', (new == '-' or new in M and all(ID[new][1:4])) and (old == '-' or old not in M))
# the places of the owner's report, by what the sentence says
for t, s, f, yes, no in (('anabasis-1', '2.26', 'χεῖρας', 'eis_cheiras_give', 'eis_cheiras'), ('cyropaedia-7', '4.10', 'χεῖρας', 'eis_cheiras_give', 'eis_cheiras'), ('anabasis-4', '7.6', 'λοιπὸν', 'to_loipon_rest', 'to_loipon'), ('anabasis-2', '2.3', 'ἐγίγνετο#1', 'hiera_gignetai', None),
                          ('alcibiades', '123.3', 'καλοὺς', None, 'kalos_kagathos'), ('protagoras', '361.3', 'πολλάκις', 'me_pollakis', None), ('crito', '48.3', 'αἱρεῖ', 'logos_hairei', None), ('statesman', '295.3', 'δόξαν', 'para_doxan', None)):
    D.setdefault(t, None) or D.__setitem__(t, json.load(open(os.path.join(R, f'data/{t}.json'), encoding='utf8'))); M = marks(t, words(t, s, [f])); ok(f'{t} {s} {f}: {M}', (yes is None or yes in M) and no not in M)
# the program that enters them refuses what does not fit the text
src = open(os.path.join(R, 'tools/idioms.py'), encoding='utf8').read(); g = {}; exec(src[src.index('def settle('):src.index('USES_I = ')], g); d = {'W': [['τὸ'], ['λοιπὸν'], ['τὸ']], 'pages': [[1, [[1, '', [1, 3]]]]]}
def refused(rows, out=()):
    try: g['settle']('t', d, [list(m) for m in out], rows); return False
    except SystemExit: return True
ok('a mark is put in place of another', g['settle']('t', d, [[[0, 1], 'to_loipon']], [('1.1', ['τὸ#1', 'λοιπὸν'], 'to_loipon', 'to_loipon_rest')]) == [[[0, 1], 'to_loipon_rest']]); ok('a mark is taken away', g['settle']('t', d, [[[0, 1], 'to_loipon']], [('1.1', ['λοιπὸν'], 'to_loipon', '-')]) == [])
for why, x in (('an unknown section', ('2.1', ['τὸ#1'], '-', 'to_loipon')), ('a word that stands twice, without number', ('1.1', ['τὸ'], '-', 'to_loipon')), ('a word that is not there', ('1.1', ['καὶ'], '-', 'to_loipon')), ('an old mark that is not there', ('1.1', ['λοιπὸν'], 'to_loipon', '-'))): ok(f'refused: {why}', refused([x]))
print(f'expressions settled in the sentence: {len(rows)} lines, {n} cases; FAIL: {bad}'); sys.exit(1 if bad else 0)
