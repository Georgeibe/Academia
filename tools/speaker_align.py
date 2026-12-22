#!/usr/bin/env python3
"""Cuts of a translation against the speeches of the Greek: the speeches of both are aligned over the whole dialogue (same
speakers in the same order, similar length), then every Stephanus boundary is looked at.
usage: speaker_align.py TEXT SPEAKERS.json (from burnet_compare.py) [lang …]
speaker_check.py compares the names inside a section; it cannot see a cut that stands in the wrong place without changing them
(Crito 43c: the English section began in the middle of Socrates' speech before). Prints one line per boundary, changes nothing:
  speech   a new speech begins with the section in the Greek; the translation is cut elsewhere (the right place is certain)
  mid      the section begins inside a speech; the translation is cut in another speech (the exact place has to be read)
  none     the translation does not mark this speech (or marks it otherwise): nothing can be said
text, language, section, kind, words the cut has to move (+ = the section must begin earlier), how it starts now, where the speech starts."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speaker_check as S
def align(a, b, la, lb):
    """{i: j}: speech i of the Greek is speech j of the translation; labels must agree, lengths (la, lb) should"""
    n, m = len(a), len(b); r = sum(lb) / max(1, sum(la)); cost = lambda i, j: 1.2 * abs(math.log((lb[j] + 15) / (r * la[i] + 15)))
    B = [bytearray(m + 1) for _ in range(n + 1)]; prev = [-j for j in range(m + 1)]
    for j in range(1, m + 1): B[0][j] = 2
    for i in range(1, n + 1):
        cur = [-i] + [-10 ** 6] * m; B[i][0] = 1
        for j in range(max(1, i - 80), min(m, i + 80) + 1):
            x, t = prev[j - 1] + (2 - min(2.5, cost(i - 1, j - 1)) if a[i - 1] == b[j - 1] else -5), 3
            if prev[j] - 1 > x: x, t = prev[j] - 1, 1
            if cur[j - 1] - 1 > x: x, t = cur[j - 1] - 1, 2
            cur[j], B[i][j] = x, t
        prev = cur
    i, j, M = n, m, {}
    while i or j:
        t = B[i][j] or (1 if i else 2)
        if t == 3:
            if a[i - 1] == b[j - 1]: M[i - 1] = j - 1
            i -= 1; j -= 1
        elif t == 1: i -= 1
        else: j -= 1
    return M
def diagnose(d, spk, lang):
    """[(section, kind, words, starts now, speech starts)], speeches of the Greek, of the translation, aligned"""
    sec = [(f"{p[0]}{'abcde'[s[0] - 1]}", s[2][0]) for p in d['pages'] for s in p[1]]; G, L, st, txt = [], [], {}, ''
    for k, _ in sec:
        for x in spk.get(k, []):
            if not G or G[-1][0] != x[0]: G.append((x[0], x[1]))
        x = ' '.join(str(d['tr'][lang].get(k) or '').split()); txt += ' ' if txt else ''; st[k] = len(txt); txt += x
    for p, n in S.spans(txt):
        if not L or L[-1][0] != n: L.append((n, p))
    dist = lambda q, end: [(q[i + 1][1] if i + 1 < len(q) else end) - q[i][1] for i in range(len(q))]
    M = align([g[0] for g in G], [x[0] for x in L], dist(G, len(d['W']) + 1), dist(L, len(txt))); out = []
    for k, p in sec[1:]:
        g = max((i for i in range(len(G)) if G[i][1] <= p), default=None); c = st[k]
        if g is None: continue
        if g not in M: out.append((k, 'none', 0, txt[c:c + 40], '')); continue
        a = L[M[g]][1]; b = L[M[g] + 1][1] if M[g] + 1 < len(L) else len(txt) + 1; n = lambda x: len(txt[min(c, x):max(c, x)].split()) * (1 if x < c else -1)
        if G[g][1] == p:
            if c != a: out.append((k, 'speech', n(a), txt[c:c + 40], txt[a:a + 40]))
        elif not a < c < b: out.append((k, 'mid', n(a) if c <= a else n(b), txt[c:c + 40], txt[a:a + 40]))
    return out, len(G), len(L), len(M)
def main():
    t, spk = sys.argv[1], json.load(open(sys.argv[2], encoding='utf8'))
    if t in S.NARRATED: narrated = True
    else: narrated = False; S.use(t)
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', t + '.json'), encoding='utf8'))
    n_ = sum(len(p[1]) for p in d['pages']) * len(d['tr'])
    if narrated: print(f'# {t}: narrated, no speeches to align: only tr_align.py --greek and reading help here', file=sys.stderr); print(f'CHECKED\t{n_}'); return
    un = S.uncovered(t, spk, d['tr'])
    if un: sys.exit('NOT COVERED ' + '; '.join(un))
    for l in sys.argv[3:] or [l for l in sorted(d['tr']) if d['tr'][l]]:
        out, g, n, m = diagnose(d, spk, l)
        for r in out: print(t, l, *r, sep='\t')
        print(f'# {t} {l}: speeches in the Greek {g}, in the translation {n}, aligned {m}; cuts in the wrong speech {sum(r[1] != "none" for r in out)}, not decidable {sum(r[1] == "none" for r in out)}', file=sys.stderr)
    print(f'CHECKED\t{n_}')
if __name__ == '__main__': main()
