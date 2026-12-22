#!/usr/bin/env python3
"""Hand corrections of the noun and adjective tables: tools/table_fixes.tsv → data/nouns.json, data/adjs.json (run after any rebuild of the tables; --check only verifies).
line: table<TAB>lemma<TAB>cell<TAB>old<TAB>new<TAB>reason.   cell: nom.s … voc.p, dual0 (nom.-acc.), dual1 (gen.-dat.), gender; adjectives with m. f. n. before it. The cell must hold old or new: anything else is an error."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = ['nom', 'gen', 'dat', 'acc', 'voc']
def main(check):
    T = {t: json.load(open(os.path.join(R, 'data', t + '.json'), encoding='utf8')) for t in ('nouns', 'adjs')}; bad = n = 0; ch = set()
    for ln in open(os.path.join(R, 'tools', 'table_fixes.tsv'), encoding='utf8'):
        r = ln.rstrip('\n').split('\t')
        if len(r) < 6 or ln[0] == '#': continue
        t, lem, cell, old, new = r[:5]; x = T[t].get(lem)
        if x is None: print('no table:', t, lem); bad += 1; continue
        if cell == 'gender': j, i, L = 2, None, None
        elif cell.startswith('dual'): j, i = 5, int(cell[4])
        else: *g, k, z = cell.split('.'); j = 'mfn'.index(g[0]) if t == 'adjs' else 3; i = C.index(k) + 5 * (z == 'p')
        now = x[j] if i is None else x[j].split('|')[i]; n += 1
        if now == new: continue
        if check or now != old: print('not applied:' if check else 'the cell holds something else:', t, lem, cell, repr(now)); bad += 1; continue
        if i is None: x[j] = new
        else: L = x[j].split('|'); L[i] = new; x[j] = '|'.join(L)
        ch.add(t)
    for t in ch: json.dump(T[t], open(os.path.join(R, 'data', t + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'table corrections: {n} cells; FAIL: {bad}'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
