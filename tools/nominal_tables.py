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
corpus marks: history (what was looked up in GLAUx when the line was written). The marks in data/ come only from tools/noun_evidence.py, adj_evidence.py and pron_evidence.py (EDITORIAL.md §16)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from noun_evidence import entry as noun_entry; from adj_evidence import entry as adj_entry; from pron_evidence import entry as pron_entry
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'tools', 'nominal_tables.tsv')
def lines(): return [l.rstrip('\n').split('\t') for l in open(F, encoding='utf8') if l.strip() and l[0] != '#']
def main(check):
    D = {t: json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8')) for t in ('nouns', 'adjs', 'prons')}; bad = 0; P = {r[1] for r in lines() if r[0] == 'prons'}; D['prons'] = {k: v for k, v in D['prons'].items() if k in P}; ch = set(); seen = set()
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
            plain_adj = meta.endswith('d'); meta = meta.rstrip('d'); C = cells.split(' ## ')
            if len(C) != 3 or any(c.count('|') != 9 for c in C): print('not three genders of ten cells:', lem); bad += 1; continue
            x = C + ['-' * 10] * 3 + [int(meta)]
            if dual not in ('', '-'):
                Q = dual.split(' ## ')
                if len(Q) != 3 or any(q.count('|') != 1 for q in Q): print('not three duals of two cells:', lem); bad += 1; continue
                x += [Q, 0] + ([1] if plain_adj else [])
        if len(x) > 7 and t == 'prons' and not any(c.strip('|') for c in x[7]): x = x[:7]
        if t != 'nouns': x = (adj_entry if t == 'adjs' else pron_entry)(lem, x)      # the marks: tools/adj_evidence.py, pron_evidence.py alone decide
        if D[t].get(lem) == x: continue
        if check: print('not applied:', t, lem); bad += 1; continue
        D[t][lem] = x; ch.add(t)
    for t in ch: json.dump(D[t], open(os.path.join(R, 'data', t + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'whole tables: {len(seen)}; FAIL: {bad}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
