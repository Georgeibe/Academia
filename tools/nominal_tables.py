#!/usr/bin/env python3
"""Whole declension tables decided by hand: tools/nominal_tables.tsv → data/nouns.json, data/adjs.json, data/prons.json (after tools/table_fix.py; --check only verifies).
A line replaces the whole table of its lemma, never a single cell: a wrong cell is a sign that the paradigm was built wrong.
nouns: nouns<TAB>lemma<TAB>declension|model|gender<TAB>10 cells<TAB>dual nom.-acc.|gen.-dat.<TAB>corpus marks<TAB>source
adjs:  adjs<TAB>lemma<TAB>0 three endings, 1 two<TAB>masculine ## feminine ## neuter<TAB>-<TAB>corpus marks m ## f ## n<TAB>source        (prons: the same)
cells: nom gen dat acc voc singular, then plural, separated by |; second forms after / ; '' = the cell does not exist or nothing is known of it.
corpus marks: a = the first or another form of the cell stands in this very cell in the Attic prose of GLAUx (or, for a plural of a name, nowhere: g). A cell is shown plain when it has this mark or a card of the site has the form in this very cell; else grey (EDITORIAL.md §16)."""
import collections, glob, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'tools', 'nominal_tables.tsv'); CASE = ['nominative', 'genitive', 'dative', 'accusative', 'vocative']
def form(s):
    s = U.normalize('NFD', s).replace('\u0300', '\u0301').replace('\u2019', ''); p = [i for i, c in enumerate(s) if c in '\u0301\u0342']; return U.normalize('NFC', s[:p[1]] + s[p[1] + 1:] if len(p) > 1 else s).lower()
def cards():
    """(lemma, gender or '', cell 0-9 or dual) → forms, from the cards of the site"""
    O = collections.defaultdict(set)
    for f in glob.glob(os.path.join(R, 'data', '*.json')):
        d = json.load(open(f, encoding='utf8'))
        if not (isinstance(d, dict) and 'W' in d and 'P' in d): continue
        K = {}
        for i, p in enumerate(d['P']):
            m = re.search(r'(nominative|genitive|dative|accusative|vocative) (singular|plural|dual)(?: \(dualis\))?(?: (masculine|feminine|neuter))?', p[0])
            if m and not p[0].startswith('verb') and 'comparative' not in p[0] and 'superlative' not in p[0]: K[i] = ('dual' + '01'[m[1] in ('genitive', 'dative')] if m[2] == 'dual' else CASE.index(m[1]) + 5 * (m[2] == 'plural'), (m[3] or '')[:1], p[0].startswith('noun'))
        for w in d['W']:
            if w[1] is not None and w[2] in K: c, g, n = K[w[2]]; O[d['L'][w[1]][0], '' if n else g, c].add(form(w[0]))
    return O
def marks(cells, corpus, have):
    """a = found in this very cell, g = made by the model, - = empty"""
    return ''.join('-' if not c else 'a' if corpus[i:i + 1] == 'a' or any(form(x) in have(i) or form(x) + 'ν' in have(i) for x in c.split('/')) else 'g' for i, c in enumerate(cells.split('|')))
def lines(): return [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']
def main(check):
    D = {t: json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8')) for t in ('nouns', 'adjs', 'prons')}; O = cards(); bad = 0; ch = set(); seen = set()
    for r in lines():
        if len(r) != 7 or r[0] not in D or not r[6].strip() or (r[0], r[1]) in seen: print('line not valid:', r[:2]); bad += 1; continue
        t, lem, meta, cells, dual, corp, src = r; seen.add((t, lem))
        if t == 'nouns':
            d, m, g = meta.split('|'); have = lambda i: O[lem, '', i]
            if cells.count('|') != 9: print('not ten cells:', lem); bad += 1; continue
            x = [int(d), m, g, cells, marks(cells, corp, have)]
            if dual not in ('', '-'): x += [dual, marks(dual, '', lambda i: O[lem, '', f'dual{i}'])]
        else:
            C, K = cells.split(' ## '), corp.split(' ## ')
            if len(C) != 3 or any(c.count('|') != 9 for c in C): print('not three genders of ten cells:', lem); bad += 1; continue
            x = C + [marks(c, k, lambda i, g=g: O[lem, g, i]) for c, k, g in zip(C, K, 'mfn')] + [int(meta)]
        if D[t].get(lem) == x: continue
        if check: print('not applied:', t, lem); bad += 1; continue
        D[t][lem] = x; ch.add(t)
    for t in ch: json.dump(D[t], open(os.path.join(R, 'data', t + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'whole tables: {len(seen)}; FAIL: {bad}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
