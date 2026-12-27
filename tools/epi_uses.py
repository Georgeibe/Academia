#!/usr/bin/env python3
"""ἐπί with the accusative in Plato and Xenophon: against somebody, or not. ἥκω stays "come", πορεύομαι "march": only ἐπί and the context make an attack of it (An. 6.3.25 ἥξειν ἐπὶ τοὺς πολεμίους), so every one was read in its sentence.
tools/epi_uses.tsv has one line for each; tools/idioms.py takes its marks (epi_hostile) from here, as those of ἔχω from tools/echo_uses.py, whose sheets and lists of files it shares.
The register is made from the kept answers (tools/stages/epi_uses): two readers apart; where they differ on H, on its words, or one is in doubt, the third. Smyth 1689.3 d (ἔπλεον ἐπὶ τοὺς Ἀθηναίους, Th. 2.90); Middle Liddell s.v. ἐπί (accusative: in hostile sense, against); Goodwin and White on An. 1.2.1.
usage: epi_uses.py            the register against the answers, the texts and tools/open_readings.tsv; exit 1 on a fault
       epi_uses.py --write    write it anew from the answers"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import echo_uses as e, infinitives as inf
from mark_fixes import at
HERE = os.path.join(e.R, 'tools', 'stages', 'epi_uses'); FILE = os.path.join(e.R, 'tools', 'epi_uses.tsv'); TEXTS = e.TEXTS; ID = 'epi_hostile'; CODES = 'HDFN'
HEAD = '''# ἐπί (ἐπ’, ἐφ’) + accusative in Plato and Xenophon, every one: against somebody or not. Two AI readers apart, a third where they differ or doubt. AI review, no person has checked it. Written by tools/epi_uses.py --write, never by hand.
# text<TAB>section<TAB>the ἐπί (FORM#n)<TAB>code<TAB>verb and object (FORM#n, @SECTION beyond the section)<TAB>sure 1/0<TAB>settled by two readers or the third<TAB>note
# code: H against, hostile (marked if sure) · O anything else: to, towards; for, to fetch; over, upon, extent (no mark: the card of ἐπί has these meanings)
'''
def lines(): return [l.rstrip('\n').split('\t') for l in open(FILE, encoding='utf8') if l.strip() and l[0] != '#']
def asked(d): return lambda j: d['L'][d['W'][j][1]][0] == 'ἐπί' and (d.get('PC') or {}).get(str(j)) == 'a'
def marks(t, d, rows):
    S = inf.sections(d); return [[sorted([inf.one(d['W'], *S[r[1]], r[2]), *(at(d['W'], S, r[1], f) for f in r[4].split())]), ID] for r in rows if r[0] == t and r[3] == 'H' and r[5] == '1']
def answers():
    out = ({}, {}, {}); now, bad = e.kept(HERE)
    for f in sorted(now):
        m = re.fullmatch(r'(?:r([12])p\d|third)\.ans\.tsv', f)
        if m: bad += e.take(f, HERE, CODES, out[int(m[1]) - 1 if m[1] else 2])
    return out, bad
SHEETS = {}
def places(t, d):
    if (t, id(d)) not in SHEETS: SHEETS[t, id(d)] = (d, [(*x[:3], max(map(int, re.findall(r'/(\d+)', x[3])))) for x in e.sheet(t, d, asked(d), True, 30, 10)])   # the last: how many words the reader saw
    return SHEETS[t, id(d)][1]
def made(D, A):
    """the register that follows from the answers, and what is wrong with them"""
    bad, out, ids = [], [], set(); one, two, third = A; planted = json.load(open(os.path.join(HERE, 'planted_third.json')))
    for t, d in D.items():
        W, S = d['W'], inf.sections(d)
        for i, a, j, size in places(t, d):
            ids.add(i); x, y, z = one.get(i), two.get(i), third.get(i); s = i[len(t) + 1:].rsplit('.', 1)[0]
            if not x or not y: bad.append(('not read by two', i)); continue
            odd = [(i, w) for w in (e.fault(q, CODES) for q in (x, y, z) if q) if w]
            if odd: bad += [('unusable answer', *o) for o in odd]; continue
            # the words of every reader are looked at, also of the one who is not followed
            odd = [('a word that is not there', i, c) for q in (x, y, z) if q and q[1] != '-' for c in q[1].split(',') for n, _, f in [c.strip().partition(':')] if int(n) > size or W[a + int(n) - 1][0] != f]
            if odd: bad += odd; continue
            W2 = lambda q: frozenset(c.strip() for c in q[1].split(',') if ':' in c)
            differ = (x[0] == 'H') != (y[0] == 'H') or x[0] == 'H' and W2(x) != W2(y) or '0' in (x[2], y[2])
            if differ and not z: bad.append(('the readers differ and no third decided', i)); continue
            if z and not differ and i not in planted: bad.append(('a third reading that nothing asked for', i))
            q = z if differ else x; js = []
            for c in sorted(W2(q), key=lambda c: int(c.split(':')[0])):
                js.append(a + int(c.split(':')[0]) - 1)
            H = q[0] == 'H'; out.append([t, s, inf.spot(d, s, [j]), 'H' if H else 'O', ' '.join(inf.spot(d, s, [k]) for k in js) if H else '-', q[2], 'third' if differ else 'two', q[3] if H or q[2] == '0' else ''])
            if H and not js: bad.append(('against whom?', i))
    return out, bad + [('an answer for no place', i) for i in (one.keys() | two.keys() | third.keys()) - ids]
def check(rows, D, A, listed):
    want, bad = made(D, A); a, b = {tuple(r) for r in rows}, {tuple(r) for r in want}
    bad += [('not what the readers say', *r) for r in sorted(a - b)] + [('missing', *r) for r in sorted(b - a)]
    U = collections.Counter((f'{r[0]} {r[1]}', r[2].split('#')[0]) for r in rows if r[5] == '0'); O = collections.Counter((r[0], r[1]) for r in listed if r[1] in ('ἐπί', 'ἐπὶ', 'ἐπ’', 'ἐφ’', 'Ἐπὶ') and r[0].split(' ')[0] in D)
    return bad + [('unsure, and not in the journal of open readings', *x) for x in sorted(U - O)] + [('open in the journal, sure in the register', *x) for x in sorted(O - U)]
if __name__ == '__main__':
    D = {t: inf.data(t) for t in TEXTS}; A, b = answers()
    if '--write' in sys.argv:
        rows, w = made(D, A); b += w; [print(*x) for x in b]
        if b: sys.exit(1)
        open(FILE, 'w', encoding='utf8').write(HEAD + '\n'.join('\t'.join(r) for r in rows) + '\n')
    L = lines(); b += check(L, D, A, e.opened()); [print(*x) for x in b]; print(len(L), 'ἐπί with accusative;', dict(collections.Counter(r[3] + r[5] for r in L)), '; wrong:', len(b)); sys.exit(1 if b else 0)
