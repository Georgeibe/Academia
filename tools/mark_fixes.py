#!/usr/bin/env python3
"""Hand corrections of the syntax marks of the treebank texts: tools/mark_fixes.tsv → data[...]['C']. Run after constructions.py (which rebuilds the marks from the trees); --check only verifies.
line: text<TAB>section<TAB>add|drop<TAB>code<TAB>marked word<TAB>members<TAB>governor<TAB>reason.   Words as FORM#n (n-th in the section), members separated by a space. The study texts have tools/syntax_review.tsv instead.
A mark is [marked word, code, members, governors]. Each line must be true of the data afterwards: an added mark stands there exactly, a dropped one does not (unless a later line adds it with other members)."""
import json, os, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'tools', 'mark_fixes.tsv'); nfc = lambda s: unicodedata.normalize('NFC', s)
def word(W, a, e, w):
    f, _, n = w.partition('#'); js = [j for j in range(a, e) if nfc(W[j][0]) == nfc(f)]; n = int(n or 1); return js[n - 1] if len(js) >= n else None
def main(check):
    L = [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']; bad = n = 0
    for t in sorted({r[0] for r in L}):
        p = os.path.join(R, 'data', t + '.json'); d = json.load(open(p, encoding='utf8')); W = d['W']; S = {f'{g[0]}.{x[0]}': (x[2][0] - 1, x[2][1]) for g in d['pages'] for x in g[1]}; C = [list(c) for c in d['C']]; was = json.dumps(C); D, A = [], []
        for r in (x for x in L if x[0] == t):
            r += [''] * (8 - len(r)); n += 1
            if r[1] not in S: print('no such section:', *r[:3]); bad += 1; continue
            a, e = S[r[1]]; tr = word(W, a, e, r[4]); mem = [word(W, a, e, x) for x in r[5].split()]; gov = [word(W, a, e, x) for x in r[6].split()]
            if tr is None or None in mem + gov or r[2] not in ('add', 'drop'): print('no such word:', *r[:7]); bad += 1; continue
            (D if r[2] == 'drop' else A).append([tr, r[3], sorted(mem), sorted(gov)])
        for x in D: C = [c for c in C if not (c[0] == x[0] and c[1] == x[1] and (not x[2] or c[2] == x[2]))]
        for x in A: C = [c for c in C if not (c[0] == x[0] and c[1] == x[1])] + [x]
        C.sort(key=lambda c: (c[0], c[1]))
        if json.dumps(C) != json.dumps(sorted((list(c) for c in d['C']), key=lambda c: (c[0], c[1]))):
            if check: print(t, 'marks differ from tools/mark_fixes.tsv: run tools/mark_fixes.py'); bad += 1
            else: d['C'] = C; json.dump(d, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'mark corrections: {n} lines; FAIL: {bad}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
