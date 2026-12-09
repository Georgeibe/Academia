import re,glob,json
pages=sorted(glob.glob('/tmp/gw/n/*.txt'))
txt=''
for p in pages:
    ls=open(p).read().split('\n'); i=0
    while i<len(ls) and not ls[i].strip(): i+=1
    txt+='\n'.join(ls[i+1:])+'\n'
txt=re.sub(r'-\n\s*','',txt); txt=re.sub(r'\s+',' ',txt)
parts=re.split(r'BOOK (?:FIRST|SECOND|THIRD|FOURTH)\.',txt)[1:]
G=r'(?:G|Gt|Gi|Gr|Ga|C|ὦ|Ὁ|Τ)'
REF=re.compile(G+r'\. ?(\d{1,3})((?:,? ?(?:[IVX]+\.|N\. ?\d+|n\. ?\d+|\d{1,2}|[a-d]\b|N\.|Rem\.?|and)\s?)*)')
STOP=set('the and with that this for from but not which see note his are was its one also are has have him had they were cf sc ib'.split())
import unicodedata as U
def gpl(s): return re.sub(r'[^α-ω ]','',U.normalize('NFD',s.lower()).replace('ς','σ'))
def gw(s): return set(w for w in gpl(s).split() if len(w)>=2)
def words(s): return set(w for w in re.findall(r'[a-z]{3,}',s.lower()) if w not in STOP)
def clean(r):
    n,rest=r.groups(); rest=rest.strip(' ,')
    if n=='191': rest=re.sub(r'^(111|11|1)(?:\.\s*|\s+|$)',lambda q:{'111':'III. ','11':'II. ','1':'I. '}[q.group(1)],rest)
    rest=re.sub(r'\bn\.','N.',rest).strip(' ,')
    rest=re.sub(r'\s*,?\s*and\s*$','',rest)
    return ('G. '+n+(', '+rest if rest else '')).strip()
res={}; stats=[]
for b,part in enumerate(parts,1):
    frs=[y for x in re.split(r' ?(?:—|–|---|--) ?| (?=\d{1,2}\. [^\d])',part) for y in re.split(r'(?<=\))[.;]?\s+(?=[^\s()]{0,3}[\u0370-\u03ff\u1f00-\u1fff]{3,}[^()]{0,40}?:)',x)]
    F=[(words(f),[clean(m) for m in REF.finditer(f)],f,gw(re.split(r'[:,(]',f)[0][:60] if True else f)) for f in frs]
    N=json.load(open(f'/home/claude/academia/data/notes/anabasis-{b}.json'))
    E=[(k,i,words(t),gw(g)) for k,v in N.items() for i,(g,t) in enumerate(v)]
    n,m=len(E),len(F)
    def sim(a,b):
        if not a or not b: return 0
        x=len(a&b); return x/ (len(a)**.5*len(b)**.5) if x>=1 else 0
    import array
    # DP monotone alignment
    W=[[0.0]*(m+1) for _ in range(n+1)]; B=[[0]*(m+1) for _ in range(n+1)]
    for i in range(1,n+1):
        ei=E[i-1][2]; Wi=W[i]; Wp=W[i-1]; Bi=B[i]
        for j in range(1,m+1):
            fj=F[j-1]; s=sim(ei,fj[0])
            if E[i-1][3] and fj[3]: s+= len(E[i-1][3]&fj[3])/len(E[i-1][3])
            a=Wp[j-1]+s; bb=Wp[j]; c=Wi[j-1]
            if a>=bb and a>=c and s>0.45: Wi[j]=a; Bi[j]=1
            elif bb>=c: Wi[j]=bb; Bi[j]=2
            else: Wi[j]=c; Bi[j]=3
    i,j=n,m; match={}
    while i and j:
        if B[i][j]==1: match[i-1]=j-1; i-=1; j-=1
        elif B[i][j]==2: i-=1
        else: j-=1
    used=set(match.values())
    refsF=[j for j,f in enumerate(F) if f[1]]
    out={}
    for ei,fj in match.items():
        if F[fj][1]: out.setdefault(E[ei][0],{})[E[ei][1]]=F[fj][1]
    from wordfreq import zipf_frequency as zf
    from spellchecker import SpellChecker; SPK=SpellChecker()
    T=json.load(open(f'/home/claude/academia/data/anabasis-{b}.json'))
    ST={f'{c}.{x[0]}':x[1] for c,secs in T['pages'] for x in secs}
    order=list(ST)
    inv={fj:ei for ei,fj in match.items()}
    keyAt=[None]*m; last=None
    for j in range(m):
        if j in inv: last=E[inv[j]][0]
        keyAt[j]=last
    nxt=[None]*m; last=None
    for j in range(m-1,-1,-1):
        if j in inv: last=E[inv[j]][0]
        nxt[j]=last
    lost=[]; added={}
    for j in refsF:
        if j in used: continue
        f=F[j][2]; f2=re.sub(r'^\d{1,2}\. ','',f)
        head=re.split(r'[:,(]',f2)[0]
        hw=[w for w in gpl(head).split() if len(w)>=2]
        a,z=keyAt[j] or order[0], nxt[j] or order[-1]
        if a not in ST or z not in ST or not hw or max(map(len,hw))<3: lost.append(f[:80]); continue
        ia,iz=order.index(a),order.index(z)
        if iz<ia: ia,iz=iz,ia
        got=None
        for k in order[ia:iz+1]:
            toks=ST[k].split(); P=[gpl(t).strip() for t in toks]
            idx=[]
            for w in hw:
                c=[i for i,p in enumerate(P) if p==w and (not idx or i>idx[-1])]
                if not c: break
                idx.append(c[0])
            else:
                if idx[-1]-idx[0]<=12:
                    if idx==list(range(idx[0],idx[-1]+1)): lem=' '.join(toks[idx[0]:idx[-1]+1])
                    else: lem=' … '.join(toks[i] for i in idx)
                    got=(k,re.sub(r'[,.·;:]+$','',lem.replace(',','').replace('·','')) if False else lem.strip(',.·;:’'));break
        if not got: lost.append(f[:80]); continue
        rest=f2[len(head):]
        m2=re.match(r'^[:,]\s*([a-zA-Z ]+?)\s*\(',rest)
        desc=''
        if m2:
            ws=m2.group(1).split()
            if 0<len(ws)<=6 and all(zf(w.lower(),'en')>3.2 and w.lower() in SPK for w in ws): desc=m2.group(1).strip()
        refs=F[j][1]
        note=(desc+' ' if desc else '')+'('+'; '.join(refs)+')'
        added.setdefault(got[0],[]).append([got[1],note])
    res.setdefault('add',{})[b]=added
    stats.append(('added',b,sum(map(len,added.values()))))
    stats.append((b,n,len(match),len(refsF),sum(1 for j in refsF if j in used)))
    res[b]=out
    json.dump(lost,open(f'/tmp/gw/w/lost{b}.json','w'),ensure_ascii=False,indent=0)
json.dump(res,open('/tmp/gw/w/refs.json','w'),ensure_ascii=False)
print(stats)
