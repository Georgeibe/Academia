#!/usr/bin/env python3
"""The uses of ἔχω in Plato and Xenophon: tools/echo_uses.tsv has one line for every form (codes in its head). tools/idioms.py takes from here the marks of ἔχω for these texts, instead of looking for εὖ, κακῶς + ἔχω by pattern; the textbooks keep the pattern.
Sources of the classes: LSJ s.v. ἔχω A.III (have means or power, be able; know), B (with adverbs of manner; ἔχων with a present); Smyth 1438, 1441 (adverb, with genitive), 599 b, 1963 (aorist participle; a: in Attic prose ἔχω usually keeps its own force), 2062 a (ἔχων, persistently).
usage: echo_uses.py        checks the register against the texts; exit 1 on a fault"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf; from mark_fixes import at
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTS = 'apology euthyphro crito phaedo alcibiades hippiasmajor laches charmides ion protagoras meno gorgias phaedrus psymposium theaetetus sophist statesman parmenides'.split() + \
    [f'anabasis-{k}' for k in range(1, 8)] + [f'cyropaedia-{k}' for k in range(1, 9)] + [f'memorabilia-{k}' for k in range(1, 5)] + ['oeconomicus', 'symposium', 'xapology']
MARK = {'I': {'echo_inf'}, 'A': {'echo_adv', 'eu_echein', 'kakos_echein'}, 'S': {'echo_houtos'}, 'R': {'echo_ptc'}, 'Q': {'echo_q'}, 'E': {'echo_echon'}, 'M': set(), 'N': set(), 'F': set(), 'P': set()}
IDS = {m for v in MARK.values() for m in v}
OLD = {'eu_echein', 'kakos_echein'}   # marks that stood before the register: with τὸ σῶμα as object they may stay, though the code is P and the place is open (tools/open_readings.tsv)
def lines(): return [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', 'echo_uses.tsv'), encoding='utf8') if l.strip() and l[0] != '#']
def words(d, S, r): return [at(d['W'], S, r[1], f) for f in r[5].split() if f != '-']
def marks(t, d, rows=None):
    """[[words, id], …] of one text, as in data/TEXT.json"""
    S = inf.sections(d); return [[sorted([inf.one(d['W'], *S[r[1]], r[2]), *words(d, S, r)]), r[4]] for r in (lines() if rows is None else rows) if r[0] == t and r[4] != '-']
def check(rows, D):
    bad = []; seen = set()
    for r in rows:
        no = lambda why, *x: bad.append((why, *r[:3], *x))
        if len(r) != 9: no('not nine fields'); continue
        t, s, f, code, mark, w, sure, who, note = r
        if t not in D or code not in MARK or sure not in ('0', '1') or who not in ('two', 'third'): no('unknown text, code, certainty or reader'); continue
        d = D[t]; W, S = d['W'], inf.sections(d); par = lambda j: d['P'][W[j][2]][0] if W[j][2] is not None else ''
        try: j = inf.one(W, *S[s], f); js = words(d, S, r)
        except (KeyError, ValueError) as e: no('no such place', str(e)); continue
        if (t, j) in seen: no('twice')
        seen.add((t, j))
        if d['L'][W[j][1]][0] != 'ἔχω': no('no form of ἔχω'); continue
        want = MARK[code]
        if mark == '-':
            if want and (sure == '1' or code == 'R'): no('a sure place without its mark')
        elif mark not in want and not (code == 'P' and mark in OLD and ' or A' in note): no('the mark is not that of the code', mark)
        elif sure == '0' and code != 'R' and not (code == 'P' and mark in OLD): no('unsure, and marked')
        if code == 'I' and any('infinitive' not in par(k) for k in js): no('a word that is no infinitive')
        if code == 'R' and (not js or any('participle' not in par(k) for k in js)): no('no participle')
        if code == 'E' and ('participle' not in par(j) or not js): no('no participle ἔχων, or no verb')
        if code in 'ISAQ' and not js and len(note) < 5: no('the word to be understood is not named in the note')
    for t, d in D.items():
        S = inf.sections(d); left = [k for k, w in enumerate(d['W']) if d['L'][w[1]][0] == 'ἔχω' and (t, k) not in seen]
        bad += [('an ἔχω without a line', t, inf.spot(d, next(s for s, (a, b) in S.items() if a <= k < b), [k])) for k in left]
    return bad
if __name__ == '__main__':
    import collections
    L = lines(); b = check(L, {t: inf.data(t) for t in TEXTS}); [print(*y) for y in b]; print(len(L), 'forms of ἔχω;', dict(collections.Counter(r[3] for r in L)), '; wrong:', len(b)); sys.exit(1 if b else 0)
