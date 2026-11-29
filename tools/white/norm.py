import re,json,pickle,itertools,unicodedata as ud
N=lambda s:ud.normalize('NFC',s)
lex,big=pickle.load(open('/tmp/ch/lex.pkl','rb'))
def g2a(s): return N(ud.normalize('NFD',s).replace('̀','́'))
def known(w):
    for x in (w,g2a(w),w[:1].lower()+w[1:],g2a(w[:1].lower()+w[1:])):
        if x in lex: return sum(lex[x].values())
    return 0
OPT={'ᾶ':'ᾶάαὰ','ῖ':'ῖίιὶ','ῦ':'ῦύυὺ','ϊ':'ϊιί','ϋ':'ϋυύ','ΐ':'ΐίι','ῗ':'ῗῖί','ᾷ':'ᾷᾳᾴ'}
def fix(w):
    k0=known(w)
    idx=[i for i,c in enumerate(w) if c in OPT]
    if not idx or len(idx)>4: return w
    best=(k0,w)
    for combo in itertools.product(*[OPT[w[i]] for i in idx]):
        x=list(w)
        for i,c in zip(idx,combo): x[i]=c
        x=''.join(x); k=known(x)
        # require exactly one accent
        d=ud.normalize('NFD',x); acc=sum(ch in '́̀͂' for ch in d)
        if k>max(best[0],3*k0) and acc<=2: best=(k,x)
    return best[1]
TOK=re.compile(r'[Ͱ-Ͽἀ-῿]+')
D=json.load(open('/tmp/wh/draft.json'));ch=0;ex=[]
for s in D:
    for i,t in enumerate(s['items']):
        t=N(t); nt=TOK.sub(lambda m:fix(m.group(0)),t)
        if nt!=t: ch+=1; ex.append((t,nt))
        s['items'][i]=nt
json.dump(D,open('/tmp/wh/draft2.json','w'),ensure_ascii=False,indent=0)
print(ch); 
for a,b in ex[:15]: print(a,'=>',b)
