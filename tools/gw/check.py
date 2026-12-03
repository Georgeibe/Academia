#!/usr/bin/env python3
"""Check that the Greek words of each note's lemma occur in its section (accent-insensitive)."""
import json,sys,re,unicodedata as ud,glob
def pl(s): return ''.join(c for c in ud.normalize('NFD',s.lower()) if not ud.combining(c)).replace('ς','σ').replace('’',"'").replace('ʼ',"'")
for f in sys.argv[1:] or sorted(glob.glob('tools/gw/notes/*.json')):
    b,c=re.findall(r'(\d+)\.(\d+)\.json',f)[0]
    D=json.load(open(f'data/anabasis-{b}.json')); p=next(x for x in D['pages'] if x[0]==int(c))
    T={str(vs):pl(t) for vs,t,r in p[1]}
    N=json.load(open(f)); bad=0
    for s,notes in N.items():
        if s not in T: print(f,'no section',s); continue
        for g,t in notes:
            ws=[w for w in re.findall(r"[Ͱ-Ͽἀ-῿'’]+",g)]
            miss=[w for w in ws if pl(w).strip("'") and pl(w).strip("'") not in T[s]]
            if miss: bad+=1; print(f'{b}.{c}.{s}',g,'| missing:',miss)
    print(f, 'notes', sum(map(len,N.values())), 'bad', bad)
