#!/usr/bin/env python3
"""Whole declension tables decided by hand: tools/nominal_tables.tsv → data/nouns.json, data/adjs.json, data/prons.json (after tools/table_fix.py; --check only verifies).
A line replaces the whole table of its lemma, never a single cell: a wrong cell is a sign that the paradigm was built wrong.
nouns: nouns<TAB>lemma<TAB>declension|model|gender<TAB>10 cells<TAB>dual nom.-acc.|gen.-dat.<TAB>corpus marks<TAB>source
adjs:  adjs<TAB>lemma<TAB>0 three endings, 1 two<TAB>masculine ## feminine ## neuter<TAB>-<TAB>corpus marks m ## f ## n<TAB>source
       0d, 1d: an ordinary adjective whose dual stands in our texts; the fifth column holds the dual like that of a pronoun, and a tenth field of the entry (1) says that it keeps its article.
       2: one form for all genders (δύο, ἄμφω).
       An indeclinable noun (names of letters): 0|indecl|gender and '-' for the cells; the card shows a note, no table.
prons: the same; third column 0 three genders, 1 masculine-feminine and neuter (τίς), 2 no gender (ἐγώ); fifth column the dual, nom.-acc.|gen.-dat. for each gender, and five more corpus marks for it, one for each case (nom gen dat acc voc): one form serves two cases, and to be found in one of them is no proof of the other.
       An adjs line with a dual (οὐδείς, ἕτερος) is a pronominal adjective: shown like a pronoun, without the article.
cells: nom gen dat acc voc singular, then plural, separated by |; second forms after / ; '' = the cell does not exist or nothing is known of it.
corpus marks (prons; for nouns and adjectives the column is history, their evidence is in tools/noun_evidence.py and tools/adj_evidence.py): a = the first or another form of the cell stands in this very cell in the Attic prose of GLAUx (or, for a plural of a name, nowhere: g). A cell is shown plain when it has this mark or a card of the site has the form in this very cell; else grey (EDITORIAL.md §16)."""
import collections, glob, json, os, re, sys, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from noun_evidence import entry as noun_entry; from adj_evidence import entry as adj_entry; from table_check import movable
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
            if m and not p[0].startswith('verb') and 'comparative' not in p[0] and 'superlative' not in p[0]: K[i] = (f'dual{CASE.index(m[1])}' if m[2] == 'dual' else CASE.index(m[1]) + 5 * (m[2] == 'plural'), (m[3] or '')[:1], p[0].startswith('noun'))
        for w in d['W']:
            if w[1] is not None and w[2] in K: c, g, n = K[w[2]]; O[d['L'][w[1]][0], '' if n else g, c].add(form(w[0]))
    return O
def dual_marks(dual, corpus, have):
    """the status of the dual in five marks, nom gen dat acc voc: 'form of nom., acc., voc.|form of gen., dat.', each case by its own evidence"""
    d = dual.split('|'); return marks('|'.join((d[0], d[1], d[1], d[0], d[0])), corpus, have)
def marks(cells, corpus, have):
    """a = found in this very cell, g = made by the model, - = empty"""
    return ''.join('-' if not c else 'a' if corpus[i:i + 1] == 'a' or any(form(x) in have(i) or i == 7 and movable(form(x), 'dat.p') and form(x) + 'ν' in have(i) or form(x).replace(' ', '') in have(i) for x in c.split('/')) else 'g' for i, c in enumerate(cells.split('|')))
ENC = {'τις', 'ἐγώ', 'σύ', 'ἕ', 'σφεῖς', 'νιν', 'μιν'}      # enclitic: in a text their accent may be missing or stand on the word before
NUM = {'τρεῖς', 'τέσσαρες'}      # their cards may name no gender
bare = lambda s: U.normalize('NFC', ''.join(c for c in U.normalize('NFD', s) if c not in '\u0301\u0342'))
def standing(O, lem, t, kind, g):
    """what the cards have in a cell of this table: a function of the cell (0-9, dual0 … dual4: the case)"""
    if t != 'prons' and kind == 2: G = ['', 'm', 'f', 'n']
    elif t != 'prons' or kind == 0: G = ['', g] if lem in NUM else [g]
    else: G = ['', 'm', 'f', 'n'] if kind == 2 else ['n'] if g == 'n' else ['', 'm', 'f']
    L = {'ἕ': ('ἕ', 'σφεῖς'), 'σφεῖς': ('ἕ', 'σφεῖς')}.get(lem, (lem,)); e = lem in ENC      # ἕ and σφεῖς: singular and plural of one pronoun
    def have(c):
        F = set().union(*(O.get((l, x, c), set()) for l in L for x in G)); return F | {bare(x) for x in F} if e else F
    return have
def lines(): return [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']
def main(check):
    D = {t: json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8')) for t in ('nouns', 'adjs', 'prons')}; O = cards(); bad = 0; P = {r[1] for r in lines() if r[0] == 'prons'}; D['prons'] = {k: v for k, v in D['prons'].items() if k in P}; ch = set(); seen = set()
    for r in lines():
        if len(r) != 7 or r[0] not in D or not r[6].strip() or (r[0], r[1]) in seen: print('line not valid:', r[:2]); bad += 1; continue
        t, lem, meta, cells, dual, corp, src = r; seen.add((t, lem))
        if t == 'nouns':
            d, m, g = meta.split('|')
            if m == 'indecl':
                x = [0, m, g, '', '']
                if D[t].get(lem) != x:
                    if check: print('not applied:', t, lem); bad += 1
                    else: D[t][lem] = x; ch.add(t)
                continue
            if cells.count('|') != 9: print('not ten cells:', lem); bad += 1; continue
            x = noun_entry(lem, [int(d), m, g, cells, '-' * 10] + ([dual, ''] if dual not in ('', '-') else []))      # plain or grey: tools/noun_evidence.py, the one place where it is decided for nouns
        else:
            plain_adj = meta.endswith('d'); meta = meta.rstrip('d'); C, K = cells.split(' ## '), corp.split(' ## ')
            if len(C) != 3 or any(c.count('|') != 9 for c in C): print('not three genders of ten cells:', lem); bad += 1; continue
            H = [standing(O, lem, t, int(meta), g) for g in 'mfn']; x = C + [marks(c, k, h) for c, k, h in zip(C, K, H)] + [int(meta)]
            if dual not in ('', '-'):
                Q = dual.split(' ## ')
                if len(Q) != 3 or any(q.count('|') != 1 for q in Q): print('not three duals of two cells:', lem); bad += 1; continue
                x += [Q, [dual_marks(q, k[10:], lambda i, h=h: h(f'dual{i}')) for q, k, h in zip(Q, K, H)]] + ([1] if plain_adj else [])
        if t == 'adjs': x = adj_entry(lem, x)      # the marks of adjectives: tools/adj_evidence.py alone decides
        if len(x) > 7 and t == 'prons' and not any(c.strip('|') for c in x[7]): x = x[:7]
        if D[t].get(lem) == x: continue
        if check: print('not applied:', t, lem); bad += 1; continue
        D[t][lem] = x; ch.add(t)
    for t in ch: json.dump(D[t], open(os.path.join(R, 'data', t + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'whole tables: {len(seen)}; FAIL: {bad}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
