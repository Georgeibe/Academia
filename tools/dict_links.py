#!/usr/bin/env python3
"""Dictionary articles that stand under another form of the headword than the site's (αἴρω: LSJ and Krause have the article under ἀείρω): tools/dict_links.json {dictionary: {headword of the site: text}}
is written into data/lsj.json, weisman.json, krause.json, chdict.json. The text is that of the dictionary's own article; it names its headword. Run after lsj_build.py, weisman/build.py, cherny/chdict_build.py, before build_lexicon.py.
usage: dict_links.py [--check]"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = json.load(open(os.path.join(R, 'tools/dict_links.json'), encoding='utf8')); bad = n = 0
for name, E in J.items():
    p = os.path.join(R, 'data', name + '.json'); D = json.load(open(p, encoding='utf8')); new = {k: v for k, v in E.items() if D.get(k) != v}; n += len(E)
    if not new: continue
    if '--check' in sys.argv: bad += len(new); print('FAIL', name, *new); continue
    D.update(new); json.dump(D, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
V = 0
if '--check' in sys.argv:          # the variants of tools/head_variants.tsv lead to their headword and to nothing else, have no entry and no card of their own, and the entry says what they are
    import unicodedata as U
    X = json.load(open(os.path.join(R, 'data/lexicon.json'), encoding='utf8')); H = {h[0]: i for i, h in enumerate(X['h'])}; plain = lambda s: ''.join(c for c in U.normalize('NFD', s) if not U.combining(c)).lower()
    for l in open(os.path.join(R, 'tools/head_variants.tsv'), encoding='utf8'):
        if l[0] == '#' or not l.strip(): continue
        lem, var, note, src = l.rstrip('\n').split('\t')
        for v in var.split():
            V += 1; t = X['f'].get(plain(v))
            if lem not in H or t != [H[lem]] or v in H or X['n'].get(lem) != note.split('|') or len(note.split('|')) != 3 or not src: bad += 1; print('FAIL variant', v, '→', lem, t)
print(f'dictionary articles under another headword: {n}; variants of headwords: {V}; FAIL: {bad}'); sys.exit(1 if bad else 0)
