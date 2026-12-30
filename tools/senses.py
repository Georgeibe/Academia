#!/usr/bin/env python3
"""The meaning of a word chosen for each place, apart from its parse: tools/senses.tsv (the senses of a lemma) and tools/sense_uses.tsv (which one stands where) give data/senses.json for js/app.js.
Now: names with two bearers. A verb whose meaning does not follow its voice (πείθω, ἄρχω) goes the same way: its senses here, every place read; the rule by voice (tools/voice_heads.tsv) must not hold the same lemma.
A set of answers of two readers is kept in tools/stages/sense_uses/SET (rN.ans.tsv: id, code, sure, ground; sheet.md: the sentences as they were given to the readers; codes.tsv: what each letter meant; files.tsv). An answer counts only while the text shows the very sentence that was read; another word in it, and the place is read again (new sheet, new answers). The comparison covers the sentence on the sheet (up to 45 words before, 25 after), not what a reader looked up beyond it. `--write` makes sense_uses.tsv from them: a doubled, incomplete or unknown answer stops it; where the readers differ or one is unsure the place gets `?`: the card shows the short meaning of the lemma, says that the sense here is not established, and names all of them, first the one both readers held to be likelier.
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
def shown(folder):
    """{id: sentence} of the sheet the readers of a set had, kept as it was given to them (sheet.md: a line ### id, then the sentence); faults"""
    q = os.path.join(folder, 'sheet.md')
    if not os.path.exists(q): return {}, [('no sheet kept', os.path.basename(folder))]
    B = [b.split('\n') for b in open(q, encoding='utf8').read().strip().split('\n\n')]; out = {}; bad = []
    for b in B:
        if len(b) != 2 or not b[0].startswith('### '): bad.append(('unreadable sheet', b[0])); continue
        if b[0][4:] in out: bad.append(('twice on the sheet', b[0][4:]))
        out[b[0][4:]] = b[1]
    return out, bad
def codes(folder, S):
    """faults where a letter of senses.tsv no longer means what it meant to the readers of the set (codes.tsv: lemma, letter, headword, English meaning)"""
    q = os.path.join(folder, 'codes.tsv')
    if not os.path.exists(q): return [('no codes kept', os.path.basename(folder))]
    return [('the letter had another meaning when it was read', l, c) for l, c, w, g in (r.rstrip('\n').split('\t') for r in open(q, encoding='utf8')) if S.get(l, {}).get(c, [None])[:2] != [w, g]]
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
    out, bad, P = [], [], places(D, S); A = {}; READ = {}
    for s in sorted(os.listdir(folder)):
        B, b = answers(os.path.join(folder, s)); bad += b; T, b = shown(os.path.join(folder, s)); bad += b + codes(os.path.join(folder, s), S); READ0 = dict(READ); READ.update(T)
        g = os.path.join(folder, s, 'again.tsv'); AG = {l.split('\t')[0].strip() for l in open(g, encoding='utf8') if l.strip() and l[0] != '#'} if os.path.exists(g) else set()
        if set(B) != {'1', '2'}: bad.append(('two readers are needed', s)); continue
        for i in sorted(set(B['1']) | set(B['2'])):
            if i in A and not (i in AG and READ0.get(i) and READ0[i] != T.get(i)): bad.append(('in two sets', i))      # again.tsv: read anew because the sentence itself changed; the older answers stay where they are
            A[i] = (B['1'].get(i), B['2'].get(i))
    now = {i: line for d, Q in SHEET.values() if any(d is z for z in D.values()) for i, a, j, line in Q}
    for i, (lem, t, s, j) in P.items():
        if i in A and i not in READ: bad.append(('not on the sheet', i))
        elif i in A and READ[i] != now[i]: bad.append(('the context is not the one that was read', i, READ[i], now[i]))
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
        else:          # the card says that it is open: ?T both readers held T likelier, ?CT they were apart
            m = re.match(r'open: ([A-Z]), ([A-Z]):', r[5])
            if not m or {m[1], m[2]} - set(S[r[0]]): bad.append(('an open place without the answers of the readers', *r[:5])); continue
            x[r[1]][n] = '?' + ''.join(sorted({m[1], m[2]}))
    return {'s': S, 'x': {t: dict(sorted(q.items(), key=lambda z: int(z[0]))) for t, q in x.items()}}, bad + [('a place without a sense', *k) for k in P if k not in {tuple(r[:4]) for r in rows}]
if __name__ == '__main__':
    D = {t: inf.data(t) for t in v.TEXTS}; S = senses(); W, bad = made(D, S)
    if '--write' in sys.argv:
        if bad: [print(*b) for b in bad]; sys.exit(1)
        open(USES, 'w', encoding='utf8').write(HEAD + '\n'.join('\t'.join(r) for r in W) + '\n'); open(OUT, 'w', encoding='utf8').write(json.dumps(data(W, D, S)[0], ensure_ascii=False, separators=(',', ':')))
    U = v.rows(USES); J, b = data(U, D, S); bad += b + ([] if U == W else [('sense_uses.tsv is not what the readers say',)]) + ([] if json.load(open(OUT, encoding='utf8')) == J else [('data/senses.json is not made from the two files',)])
    [print(*b) for b in bad]; print(len(U), 'places;', dict(collections.Counter((r[0], r[4]) for r in U)), '; wrong:', len(bad)); sys.exit(1 if bad else 0)
