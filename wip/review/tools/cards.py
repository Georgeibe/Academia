import json,sys,glob,os,re
src,dst=sys.argv[1],sys.argv[2]
for p in sorted(glob.glob(src+'/*.json')):
    if p.endswith('index.json'): continue
    h=json.load(open(p)); D=h['D']; out=[]
    for n,e in enumerate(h['examples'],1):
        out.append(f"## ex {n} | {e['ref']} | {e['g']}")
        for i,(wi,r) in enumerate(zip(e['w'],e['r'])):
            w=D['W'][wi]; L=D['L'][w[1]]; P=D['P'][w[2]]
            out.append(f"{i}\t{w[0]}\t{L[0]}\t{P[0]}\t{L[3]}\t{r}")
    open(os.path.join(dst,h['id']+'.cards.tsv'),'w',encoding='utf8').write('\n'.join(out)+'\n')
