#!/usr/bin/env python3
"""Constructions that only a reading of each sentence tells from a chance neighbourhood of the same words: one register for each, made from the kept answers of the readers; tools/idioms.py takes its marks from here
(those of ἔχω from tools/echo_uses.py, whose sheets and lists of files these share).
  epi       ἐπί + accusative: against somebody, or not (epi_hostile). ἥκω stays "come"; only ἐπί and the context make an attack of it (An. 6.3.25 ἥξειν ἐπὶ τοὺς πολεμίους).
            Smyth 1689.3 d (ἔπλεον ἐπὶ τοὺς Ἀθηναίους, Th. 2.90); Middle Liddell s.v. ἐπί (accusative: in hostile sense, against); Goodwin and White on An. 1.2.1
  oichomai  οἴχομαι + participle that carries the main idea (oichetai_ptc; An. 6.3.26 οἴχεσθαι ἀποδράντας), or a participle that is a circumstance of its own (having heard this he went off).
            Mather s.v. οἴχομαι ("the participle frequently contains the main idea": ᾤχετο ἀπελαύνων "he rode away"); Weisman s.v. (οἴχεται φεύγων, πλέων)
Two readers apart; where they differ on the mark, on its words, or one is in doubt, the third. A new work of Plato or Xenophon goes through the same reading.
usage: read_uses.py                  the registers against the answers, the texts and tools/open_readings.tsv; exit 1 on a fault
       read_uses.py --write NAME     write one anew from the answers"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import echo_uses as e, infinitives as inf
from mark_fixes import at
TEXTS = e.TEXTS; OICH = ('οἴχομαι', 'διοίχομαι', 'παροίχομαι', 'προοίχομαι')
EPI = '''# ἐπί (ἐπ’, ἐφ’) + accusative in Plato and Xenophon, every one: against somebody or not. Two AI readers apart, a third where they differ or doubt. AI review, no person has checked it. Written by tools/read_uses.py --write epi, never by hand.
# text<TAB>section<TAB>the ἐπί (FORM#n)<TAB>code<TAB>verb and object (FORM#n, @SECTION beyond the section)<TAB>sure 1/0<TAB>settled by two readers or the third<TAB>note
# code: H against, hostile (marked if sure) · O anything else: to, towards; for, to fetch; over, upon, extent (no mark: the card of ἐπί has these meanings)
'''
OI = '''# οἴχομαι (and its compounds) in Plato and Xenophon, every form. Two AI readers apart, a third where they differ or doubt. AI review, no person has checked it. Written by tools/read_uses.py --write oichomai, never by hand.
# text<TAB>section<TAB>the form (FORM#n)<TAB>code<TAB>the participles (FORM#n, @SECTION beyond the section)<TAB>sure 1/0<TAB>settled by two readers or the third<TAB>note
# code: K the participle carries the main idea, οἴχομαι adds "off, away" (marked if sure) · P οἴχομαι in its full sense "be gone, go off", the participle a circumstance · N no participle belongs to it
'''
class Use:
    """one construction: name, id of the mark, code of the readers that means the mark, the codes kept in the register (None: all others are O), the codes a reader may give, head, the word asked about, width of the sheets"""
    def __init__(u, name, mark, code, codes, allowed, head, asked, words, right, back): u.name, u.mark, u.code, u.codes, u.allowed, u.head, u.asked, u.words, u.right, u.back = name, mark, code, codes, allowed, head, asked, words, right, back; u.here = os.path.join(e.R, 'tools', 'stages', f'{name}_uses'); u.file = os.path.join(e.R, 'tools', f'{name}_uses.tsv'); u.sheets = {}
    def lines(u): return [l.rstrip('\n').split('\t') for l in open(u.file, encoding='utf8') if l.strip() and l[0] != '#']
    def places(u, t, d):
        if (t, id(d)) not in u.sheets: u.sheets[t, id(d)] = (d, [(*x[:3], max(map(int, re.findall(r'/(\d+)', x[3])))) for x in e.sheet(t, d, u.asked(d), True, u.right, u.back)])   # the last: how many words the reader saw
        return u.sheets[t, id(d)][1]
USES = [Use('epi', 'epi_hostile', 'H', None, 'HDFN', EPI, lambda d: lambda j: d['L'][d['W'][j][1]][0] == 'ἐπί' and (d.get('PC') or {}).get(str(j)) == 'a', ('ἐπί', 'ἐπὶ', 'ἐπ’', 'ἐφ’', 'Ἐπὶ'), 30, 10),
        Use('oichomai', 'oichetai_ptc', 'K', 'KPN', 'KPN', OI, lambda d: lambda j: d['L'][d['W'][j][1]][0] in OICH, None, 45, 10)]
IDS = {u.mark for u in USES}
def marks(u, t, d, rows):
    S = inf.sections(d); return [[sorted([inf.one(d['W'], *S[r[1]], r[2]), *(at(d['W'], S, r[1], f) for f in r[4].split())]), u.mark] for r in rows if r[0] == t and r[3] == u.code and r[5] == '1']
def answers(u):
    out = ({}, {}, {}); now, bad = e.kept(u.here)
    for f in sorted(now):
        m = re.fullmatch(r'(?:r([12])p\d|third)\.ans\.tsv', f)
        if m: bad += e.take(f, u.here, u.allowed, out[int(m[1]) - 1 if m[1] else 2])
    return out, bad
def made(u, D, A):
    """the register that follows from the answers, and what is wrong with them"""
    bad, out, ids = [], [], set(); one, two, third = A; planted = json.load(open(os.path.join(u.here, 'planted_third.json')))
    for t, d in D.items():
        W, S = d['W'], inf.sections(d)
        for i, a, j, size in u.places(t, d):
            ids.add(i); x, y, z = one.get(i), two.get(i), third.get(i); s = i[len(t) + 1:].rsplit('.', 1)[0]
            if not x or not y: bad.append(('not read by two', i)); continue
            odd = [('unusable answer', i, w) for w in (e.fault(q, u.allowed) for q in (x, y, z) if q) if w]
            # the words of every reader are looked at, also of the one who is not followed
            odd = odd or [('a word that is not there', i, c) for q in (x, y, z) if q and q[1] != '-' for c in q[1].split(',') for n, _, f in [c.strip().partition(':')] if int(n) > size or W[a + int(n) - 1][0] != f]
            if odd: bad += odd; continue
            W2 = lambda q: frozenset(c.strip() for c in q[1].split(',') if ':' in c)
            one_ = lambda q: q[0] if u.codes else q[0] == u.code
            differ = one_(x) != one_(y) or x[0] == u.code and W2(x) != W2(y) or '0' in (x[2], y[2])
            if differ and not z: bad.append(('the readers differ and no third decided', i)); continue
            if z and not differ and i not in planted: bad.append(('a third reading that nothing asked for', i))
            q = z if differ else x; js = []
            for c in sorted(W2(q), key=lambda c: int(c.split(':')[0])):
                js.append(a + int(c.split(':')[0]) - 1)
            H = q[0] == u.code; keep = H or u.codes and q[0] == 'P'; out.append([t, s, inf.spot(d, s, [j]), q[0] if u.codes else u.code if H else 'O', ' '.join(inf.spot(d, s, [k]) for k in js) or '-' if keep else '-', q[2], 'third' if differ else 'two', q[3] if keep or q[2] == '0' else ''])
            if H and not js: bad.append(('a mark without its other word', i))
    return out, bad + [('an answer for no place', i) for i in (one.keys() | two.keys() | third.keys()) - ids]
def check(u, rows, D, A, listed):
    want, bad = made(u, D, A); a, b = {tuple(r) for r in rows}, {tuple(r) for r in want}
    bad += [('not what the readers say', *r) for r in sorted(a - b)] + [('missing', *r) for r in sorted(b - a)]
    W = u.words or {r[2].split('#')[0] for r in rows}; U = collections.Counter((f'{r[0]} {r[1]}', r[2].split('#')[0]) for r in rows if r[5] == '0'); O = collections.Counter((r[0], r[1]) for r in listed if r[1] in W and r[0].split(' ')[0] in D)
    return bad + [('unsure, and not in the journal of open readings', *x) for x in sorted(U - O)] + [('open in the journal, sure in the register', *x) for x in sorted(O - U)]
if __name__ == '__main__':
    D = {t: inf.data(t) for t in TEXTS}; fault = 0
    for u in USES:
        A, b = answers(u)
        if '--write' in sys.argv and u.name == sys.argv[-1]:
            rows, w = made(u, D, A); [print(*x) for x in b + w]
            if b or w: sys.exit(1)
            open(u.file, 'w', encoding='utf8').write(u.head + '\n'.join('\t'.join(r) for r in rows) + '\n')
        L = u.lines(); b += check(u, L, D, A, e.opened()); [print(*x) for x in b]; fault += len(b); print(f'{u.name}: {len(L)} places;', dict(collections.Counter(r[3] + r[5] for r in L)), '; wrong:', len(b))
    sys.exit(1 if fault else 0)
