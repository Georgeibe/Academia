#!/usr/bin/env python3
"""Exact Stephanus sections: add the sections that the GLAUx text lacks (it merged them into the one before),
at the word where the Perseus Greek text (canonical-greekLit, milestones unit="section") starts them.
Run after export_site.py and before the translations are checked: the translations are keyed by section.
usage: stephanus_split.py data/TEXT.json PERSEUS_GRC.xml"""
import json, re, sys, unicodedata as U

dataf, xmlf = sys.argv[1:3]
d = json.load(open(dataf, encoding='utf8'))
x = open(xmlf, encoding='utf8').read()
x = x[x.find('<body'):]
x = re.sub(r'<note.*?</note>', ' ', x, flags=re.S)
x = re.sub(r'<milestone(?=[^>]*unit="section")[^>]*\bn="(\d+[a-e])"[^>]*/>', r' @@\1@@ ', x)
x = re.sub(r'<[^>]+>', ' ', x)
P = lambda w: ''.join(c for c in U.normalize('NFD', w.lower()) if c.isalpha() and not U.combining(c)).replace('ς', 'σ')
starts = {}
for m in re.finditer(r'@@(\d+[a-e])@@', x):
    ws = [P(w) for w in x[m.end():m.end() + 400].split()]
    starts[m.group(1)] = [w for w in ws if w][:4]
have = {f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]}
added = []
for pg in d['pages']:
    for sec in sorted([k for k in starts if k not in have and re.match(rf'{pg[0]}[a-e]$', k)]):
        v = 'abcde'.index(sec[-1]) + 1
        prev = max((s for s in pg[1] if s[0] < v), key=lambda s: s[0], default=None)
        if not prev: continue
        r0, r1 = prev[2]
        toks = [P(d['W'][i][0]) for i in range(r0 - 1, r1)]
        want = starts[sec]
        hit = next((j for j in range(1, len(toks)) if toks[j:j + len(want)] == want), None)
        if hit is None: print('not found', sec, want); continue
        # the character position of that word in the section text
        txt, pos = prev[1], 0
        for j in range(hit):
            f = d['W'][r0 - 1 + j][0]
            pos = txt.find(f, pos) + len(f) if any(c.isalpha() for c in f) else pos
        k = txt.find(d['W'][r0 - 1 + hit][0], pos)
        new = [v, txt[k:].strip(), [r0 + hit, r1]]
        prev[1], prev[2] = txt[:k].rstrip(), [r0, r0 + hit - 1]
        pg[1].append(new); pg[1].sort(key=lambda s: s[0]); added.append(sec)
json.dump(d, open(dataf, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(dataf, 'sections added:', added)
