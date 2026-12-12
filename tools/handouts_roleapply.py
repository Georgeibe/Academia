import sys,json
sys.path.insert(0,'/tmp/ho')
from roleprep_lib import wordtoks, wjs
ids=sys.argv[1:]
for i in ids:
    P=f'/tmp/ho/out/{i}.json'; H=json.load(open(P))
    ex=open(f'/tmp/ho/roles/{i}.tsv').read().split('## ex ')[1:]
    assert len(ex)==len(H['examples']),i
    for blk,e in zip(ex,H['examples']):
        L=[l.split('\t') for l in blk.split('\n')[1:] if l.strip()]
        wt=wordtoks(e['g']); assert len(L)==len(wt),(i,e['ref'])
        e['r']=[c[3] for c in L]
        kw=[wjs(t) for t,_ in wt]; used=set()
        for p in e['parts']:
            rs=[]
            for w in p[0].split():
                c=[q for q,k in enumerate(kw) if k==wjs(w) and q not in used]
                if not c: continue
                q=next((q for q in c if wt[q][1]),c[0]); used.add(q); rs.append(e['r'][q])
            main=[r for r in rs if r not in ('art','conj','-')]
            if rs: p[2]=(main or rs)[0]
    json.dump(H,open(P,'w'),ensure_ascii=False,indent=1)
    print(i,'ok')
