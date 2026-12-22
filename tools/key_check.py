#!/usr/bin/env python3
"""After words were inserted into published texts: does everything still belong to the same word?
Compares the working copy with a commit. The words of the two states are aligned section by section; then, for every word
of the old state, 1) the decision in force for it (last line of token_fixes, role_fixes, alt_context, hortative,
text_notes naming it) must be the same; 2) its card, sentence member, source and review status, preposition mark, syntax
marks, idioms, reading in context and textual note must be the same. A word of the old state may not be lost.
usage: key_check.py REF [--moved] [TEXT …]      --moved = only texts whose number of words changed (publish.sh)
       exit 1 = a word lost, or a difference that is not in tools/stages/changes.tsv as
       text|tied data: WHAT|reason|date"""
import collections, difflib, glob, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from token_select import token_hits, nfc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ('token_fixes.tsv', 'role_fixes.tsv', 'alt_context.tsv', 'hortative.tsv', 'text_notes.tsv')
def old(ref, f):
    r = subprocess.run(['git', 'show', f'{ref}:{f}'], capture_output=True, cwd=ROOT); return r.stdout.decode('utf8') if r.returncode == 0 else ''
def inside(d, k, x, y):
    """[(form, stands in [ ] or ⟨ ⟩)] for the tokens x..y of section k"""
    txt = nfc(next(s[1] for p in d['pages'] if p[0] == k[0] for s in p[1] if s[0] == k[1])); cur = 0; out = []
    for w in d['W'][x - 1:y]:
        w = nfc(w[0]); i = txt.find(w, cur); cur = i + len(w) if i >= 0 else cur; h = txt[:max(i, 0)]
        out.append((w, h.count('[') + h.count('⟨') > h.count(']') + h.count('⟩')))
    return out
def align(a, b):
    """{old token number: new token number}; tokens of a section are aligned within the section"""
    S = lambda d: {(p[0], s[0]): s[2] for p in d['pages'] for s in p[1]}
    A, B, m, lost = S(a), S(b), {}, []
    for k, (x, y) in A.items():
        if k not in B: lost += range(x - 1, y); continue
        u, v = B[k]; f, g = inside(a, k, x, y), inside(b, k, u, v)
        # a word in signs is not the same as one without; words that only got the sign are matched by form afterwards
        sm = [(0, 0, len(f))] if f == g else difflib.SequenceMatcher(None, f, g, autojunk=False).get_matching_blocks()
        i0 = j0 = 0
        for i, j, n in list(sm) + [(len(f), len(g), 0)]:
            if i > i0 and j > j0:
                for p, q, r in difflib.SequenceMatcher(None, [w for w, _ in f[i0:i]], [w for w, _ in g[j0:j]], autojunk=False).get_matching_blocks():
                    for z in range(r): m[x - 1 + i0 + p + z] = u - 1 + j0 + q + z
            if i - i0 == j - j0:                          # as many words as before: a corrected spelling (ἧι → ᾗ) is the same word
                for z in range(i - i0): m.setdefault(x - 1 + i0 + z, u - 1 + j0 + z)
            for z in range(n): m[x - 1 + i + z] = u - 1 + j + z
            i0, j0 = i + n, j + n
        lost += [i for i in range(x - 1, y) if i not in m]
    return m, lost
def decisions(txt, t, d):
    out = {}
    for l in txt.split('\n'):
        c = l.split('|')
        if l.startswith('#') or len(c) < 3 or c[0] != t: continue
        for i in token_hits(d, c[1], c[2]): out[i] = c[3:]
    return out
def tied(d, mp=None):
    """data tied to each word; mp = old number -> new number"""
    f = (lambda i: mp.get(i, ('lost', i))) if mp is not None else (lambda i: i); W, L, P = d['W'], d['L'], d['P']; o = {}
    lem = lambda w: (L[w[1]][:5] + L[w[1]][6:7]) if w[1] is not None else None
    o['card'] = {f(i): [w[0], lem(w), P[w[2]] if w[2] is not None else None, w[3:]] for i, w in enumerate(W)}
    for n, k in (('sentence member', 'R'), ('source', 'S'), ('review status', 'Q')): o[n] = {f(i): c for i, c in enumerate(d.get(k) or '')}
    o['preposition mark'] = {f(int(i)): v for i, v in (d.get('PC') or {}).items()}
    C = collections.defaultdict(list); [C[f(c[0])].append([c[1], [f(i) for i in c[2]], [f(i) for i in c[3]]]) for c in d.get('C') or []]; o['syntax marks'] = dict(C)
    I = collections.defaultdict(list); [I[f(x[0][0])].append([[f(i) for i in x[0]], x[1]]) for x in d.get('I') or []]; o['idioms'] = dict(I)
    for n, k in (('reading in context', 'AC'), ('textual note', 'TN')): o[n] = {f(int(i) - 1): v for i, v in (d.get(k) or {}).items()}
    return o
def main():
    ref = sys.argv[1]; moved = '--moved' in sys.argv; only = set(sys.argv[2:]) - {'--moved'}; bad = []; tot = [0, 0, 0]; p = os.path.join(ROOT, 'tools/stages/changes.tsv')
    dec = {tuple(l.split('|')[:2]) for l in (open(p, encoding='utf8') if os.path.exists(p) else ()) if '|tied data: ' in l}
    OF = {f: old(ref, 'tools/' + f) for f in FILES}; rd = lambda q: open(q, encoding='utf8').read() if os.path.exists(q) else ''; NF = {f: rd(os.path.join(ROOT, 'tools', f)) for f in FILES}
    for f in sorted(glob.glob(os.path.join(ROOT, 'data/*.json'))):
        t = os.path.basename(f)[:-5]
        if only and t not in only: continue
        b = json.load(open(f, encoding='utf8'))
        if not isinstance(b, dict) or 'W' not in b or 'pages' not in b: continue
        s = old(ref, f'data/{t}.json')
        if not s: continue
        a = json.loads(s)
        if moved and len(a['W']) == len(b['W']): continue
        m, lost = align(a, b); inv = set(m.values()); new = [i for i in range(len(b['W'])) if i not in inv]
        tot[0] += len(a['W']); tot[1] += len(new)
        if lost: bad.append((t, f'{len(lost)} words lost', [a['W'][i][0] for i in lost[:5]]))
        for g in FILES:
            x, y = decisions(OF[g], t, a), decisions(NF[g], t, b); x = {m.get(i, -1): v for i, v in x.items()}; tot[2] += len(x)
            ch = [i for i in x if y.get(i) != x[i]]; add = [i for i in y if i not in x and i in inv]
            if (ch or add) and (t, 'tied data: ' + g) not in dec: bad.append((t, g, [(b['W'][i][0], x.get(i), y.get(i)) for i in (ch + add)[:4]]))
        x, y = tied(a, m), tied(b)
        for k in x:
            ch = [i for i in set(x[k]) | {j for j in y[k] if j in inv} if x[k].get(i) != y[k].get(i)]
            if ch and (t, 'tied data: ' + k) not in dec: bad.append((t, k, len(ch), [(b['W'][i][0] if isinstance(i, int) else i, x[k].get(i), y[k].get(i)) for i in sorted(ch, key=str)[:3]]))
        if new: print(f'{t}: {len(a["W"])} words, {len(new)} inserted: ' + ' '.join(b['W'][i][0] for i in new[:8]) + (' …' if len(new) > 8 else ''))
    print(f'{tot[0]} words of {ref} found again, {tot[1]} inserted, {tot[2]} single decisions still on the same words; differences: {len(bad)}')
    for x in bad[:60]: print('  DIFFERENT', *x)
    return 1 if bad else 0
if __name__ == '__main__': sys.exit(main())
