#!/usr/bin/env python3
"""The meaning of a word chosen for each place, apart from its parse: tools/senses.tsv (the senses of a lemma) and tools/sense_uses.tsv (which one stands where) give data/senses.json for js/app.js.
Now: names with two bearers. A verb whose meaning does not follow its voice (πείθω, ἄρχω) goes the same way: its senses here, every place read; the rule by voice (tools/voice_heads.tsv) must not hold the same lemma.
A set of answers of two readers is kept in tools/stages/sense_uses/SET (rN.ans.tsv: id, code, sure, ground; files.tsv). `--write` makes sense_uses.tsv from them: a doubled, incomplete or unknown answer stops it; where the readers differ or one is unsure the place gets `?` and the card shows the short meaning of the lemma, which names all senses.
usage: senses.py [--write]      exit 1 on a fault"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import echo_uses as e, infinitives as inf, voice_uses as v
R = e.R; SENSES = os.path.join(R, 'tools', 'senses.tsv'); USES = os.path.join(R, 'tools', 'sense_uses.tsv'); OUT = os.path.join(R, 'data', 'senses.json'); HERE = os.path.join(R, 'tools', 'stages', 'sense_uses')
HEAD = '''# Which sense of tools/senses.tsv stands at each place. From the answers of two AI readers (tools/stages/sense_uses); no person has checked it. Written by tools/senses.py --write.
# lemma<TAB>text<TAB>section<TAB>form (FORM#n)<TAB>sense, or ? = open<TAB>ground
'''
def senses(rows=None):
    S = collections.defaultdict(dict); V = v.heads()
    for r in rows or v.rows(SENSES):
        if len(r) != 8 or not all(r) or not re.fullmatch('[A-Z]', r[1]) or r[1] in S[r[0]] or r[6] not in ('a', 'm', '*', '-'): raise SystemExit(f'senses.tsv: {r[:3]}')
        if r[0] in V: raise SystemExit(f'{r[0]} stands in voice_heads.tsv too: one rule for a lemma')
        S[r[0]][r[1]] = r[2:7]
    return dict(S)
SHEET = {}
def places(D, S):
    """{id: (lemma, text, section, token)} of every word that needs a sense; ids as in the sheets of the readers"""
    out = {}
    for t, d in D.items():
        if not any(l[0] in S for l in d['L']): continue
        k = (id(d), tuple(sorted(S)))
        if k not in SHEET: SHEET[k] = (d, e.sheet(t, d, lambda j: d['L'][d['W'][j][1]][0] in S, True, 30, 25))
        for i, a, j, line in SHEET[k][1]: out[i] = (d['L'][d['W'][j][1]][0], t, i[len(t) + 1:].rsplit('.', 1)[0], j)
    return out
def answers(folder):
    A = collections.defaultdict(dict); now, bad = e.kept(folder)
    for f in sorted(now):
        m = re.fullmatch(r'r([12])\.ans\.tsv', f)
        if not m: continue
        L = [l.rstrip('\n').split('\t') for l in open(os.path.join(folder, f), encoding='utf8') if l.strip()]
        if L[-1] != ['END', str(len(L) - 1)]: bad.append(('incomplete', f))
        for r in L[:-1] if L[-1][0] == 'END' else L:
            if len(r) != 4 or not re.fullmatch('[A-Z]', r[1]) or r[2] not in ('0', '1'): bad.append(('unusable answer', f, *r))
            elif r[0] in A[m[1]]: bad.append(('answered twice', f, r[0]))
            else: A[m[1]][r[0]] = r[1:]
    return A, bad
def made(D, S, folder=HERE):
    out, bad, P = [], [], places(D, S); A = {}
    for s in sorted(os.listdir(folder)):
        B, b = answers(os.path.join(folder, s)); bad += b
        if set(B) != {'1', '2'}: bad.append(('two readers are needed', s)); continue
        for i in sorted(set(B['1']) | set(B['2'])):
            if i in A: bad.append(('in two sets', i))
            A[i] = (B['1'].get(i), B['2'].get(i))
    for i, (lem, t, s, j) in P.items():
        x, y = A.get(i) or (None, None)
        if not x or not y: bad.append(('not read by two', i))
        elif {x[0], y[0]} - set(S[lem]): bad.append(('no such sense', i, x[0], y[0]))
        elif x[0] != y[0] or '0' in (x[1], y[1]): out.append([lem, t, s, inf.spot(D[t], s, [j]), '?', f'open: {x[0]}, {y[0]}: {x[2]}'])
        else: out.append([lem, t, s, inf.spot(D[t], s, [j]), x[0], x[2]])
    return out, bad + [('an answer for no place', i) for i in A if i not in P]
def data(rows, D, S):
    """data/senses.json, with every place of the lemmas covered once; faults"""
    x, bad, seen, P = collections.defaultdict(dict), [], set(), {(p[0], p[1], p[2], inf.spot(D[p[1]], p[2], [p[3]])): p[3] for p in places(D, S).values()}
    for r in rows:
        k = tuple(r[:4])
        if len(r) != 6 or k not in P: bad.append(('no such place', *r[:5])); continue
        if r[4] not in [*S[r[0]], '?']: bad.append(('no such sense', *r[:5])); continue
        n = str(P[k] + 1)
        if k in seen: bad.append(('twice', *r[:5]))
        seen.add(k)
        if r[4] != '?': x[r[1]][n] = r[4]
    return {'s': S, 'x': {t: dict(sorted(q.items(), key=lambda z: int(z[0]))) for t, q in x.items()}}, bad + [('a place without a sense', *k) for k in P if k not in {tuple(r[:4]) for r in rows}]
if __name__ == '__main__':
    D = {t: inf.data(t) for t in v.TEXTS}; S = senses(); W, bad = made(D, S)
    if '--write' in sys.argv:
        if bad: [print(*b) for b in bad]; sys.exit(1)
        open(USES, 'w', encoding='utf8').write(HEAD + '\n'.join('\t'.join(r) for r in W) + '\n'); open(OUT, 'w', encoding='utf8').write(json.dumps(data(W, D, S)[0], ensure_ascii=False, separators=(',', ':')))
    U = v.rows(USES); J, b = data(U, D, S); bad += b + ([] if U == W else [('sense_uses.tsv is not what the readers say',)]) + ([] if json.load(open(OUT, encoding='utf8')) == J else [('data/senses.json is not made from the two files',)])
    [print(*b) for b in bad]; print(len(U), 'places;', dict(collections.Counter((r[0], r[4]) for r in U)), '; wrong:', len(bad)); sys.exit(1 if bad else 0)
