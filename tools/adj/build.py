import sys,json,collections,unicodedata as U
sys.path.insert(0,'/tmp/adj'); from gen import *
A=json.load(open('/tmp/adj/attested.json'))
L=json.load(open('/home/claude/academia/data/lexicon.json'))['h']
def g2a(w): return nfc(U.normalize('NFD',w).replace(GRV,ACU))
def att(lem):
    out=collections.defaultdict(collections.Counter)
    for k,c in A.get(lem,{}).items():
        cell,f=k.split('|')
        if '’' in f or "'" in f: continue
        f=g2a(f)
        if nacc(f)!=1: continue
        out[cell][f]+=c
    return out
IDX={g+c+n:None for g in 'mfn' for n in 'sp' for c in 'ngdav'}
res={};stat=collections.Counter();bad=[]
for h in L:
    if h[2]!='adjective': continue
    lem,disp=h[0],h[1]
    r=generate(lem,disp)
    at=att(lem)
    if not r: stat['nogen']+=1; continue
    out={};st={}
    for g in 'mfn':
        F=[];S=''
        for i in range(10):
            c=g+'ngdav'[i%5]+'sp'[i//5]
            w=r[g][i]
            if not w: F.append(''); S+='-'; continue
            F.append(w)
            ok=at.get(c,{}).get(w,0)>0 or any(at.get(x+c[1:],{}).get(w,0)>0 for x in 'mfn')
            S+='a' if ok else 'g'
            if at.get(c) and not ok:
                top,n=at[c].most_common(1)[0]
                if n>=3 and strip(top)!=strip(w) or (n>=3 and top!=w): bad.append((lem,c,w,top,n))
        out[g]='|'.join(F); st[g]=S
    res[lem]={'f':out,'s':st,'two':r['f']==r['m']}
    stat['gen']+=1
print(stat,len(bad))
json.dump(res,open('/tmp/adj/adj.json','w'),ensure_ascii=False)
json.dump(bad,open('/tmp/adj/bad.json','w'),ensure_ascii=False)
