import sys,json,re,os,unicodedata as u
sys.path.insert(0,'/tmp/wvp')
from parse import entries, join, head, clean, p
from rapidfuzz.distance import Levenshtein as Lv
pages=sorted(int(f.split('.')[0]) for f in os.listdir('/tmp/wv/ocr2') if f.endswith('.r.tsv') and os.path.exists('/tmp/wv/ocr2/'+f.split('.')[0]+'.g.tsv'))
import ru,csv
csv.field_size_limit(10**7)
words=set()
for n in pages:
    for k in 'gr':
        for line in open(f'/tmp/wv/ocr2/{n}.{k}.tsv',encoding='utf-8'):
            t=line.rstrip('\n').split('\t')[-1]
            if re.search('[а-яё]',t): words.add(t)
cores=set()
for w in words:
    m=re.match(r'^([^а-яёА-ЯЁ]*)(.*?)([^а-яёА-ЯЁ]*)$',ru.modern(w)); c=m.group(2)
    if c and re.fullmatch(r'[а-яёА-ЯЁ-]+',c):
        cores|={c,re.sub(r'ыя$','ые',c),re.sub(r'ия$','ие',c),re.sub(r'ыя$','ой',c)}
ru.check_valid(cores); ru.SUGGEST_OFF=True; print('checked',len(cores),'valid',len(ru.VALID))
E=[]
for n in pages:
    for e in entries(n):
        j=join(e); h=head(j)
        if h: E.append((p(h),h,j,n))
print('entries',len(E))
# keep only entries whose headword fits the alphabetical order of its neighbours (drops continuation lines taken for headwords)
def k2(x): return x[:2]
keep=[]
for i,e in enumerate(E):
    prv=[E[j][0] for j in range(max(0,i-3),i)]; nxt=[E[j][0] for j in range(i+1,min(len(E),i+4))]
    a=sorted(prv)[len(prv)//2] if prv else e[0]; c=sorted(nxt)[len(nxt)//2] if nxt else e[0]
    if k2(a)<=k2(e[0])<=k2(c) or len(e[0])>2 and (k2(e[0])==k2(a) or k2(e[0])==k2(c)): keep.append(e)
print('alphabetical',len(keep),'of',len(E)); E=keep
X=json.load(open('/home/claude/academia/data/lexicon.json'))
lem=[h[0] for h in X['h'] if h[6]>0]
lp={l:re.sub(r'[\d²³¹]','',p(l)) for l in lem}
by={}
for ph,h,j,n in E: by.setdefault(ph,[]).append((h,j,n))
out={}; fuzzy=0; META={}
V='αεηιουω'
def variants(h):
    vs={h}
    h2=h[0]+h[1:-1].replace('σ','σ')+h[-1] if len(h)>2 else h
    for x in list(vs):
        if len(x)>3 and x[0]==x[1] and x[0] in V: vs.add(x[1:])
        for a_,b_ in (('ξω','ζω'),('ξομαι','ζομαι')):
            if x.endswith(a_): vs.add(x[:-len(a_)]+b_)
    return vs
lset=set(lp.values()); inv={}
for l,k in lp.items():
    if len(k)>2: inv.setdefault(k,[]).append(l)
lset=set(inv)
cand={}
for ph,h,j,n in E:
    for v in variants(ph):
        if v in lset: cand.setdefault(v,[]).append((v!=ph,h,j,n))
# second pass: lemmas still unmatched, looked up between the two nearest matched neighbours in book order
import bisect
GW=set(json.load(open('/tmp/wvp/G.json')))
pos={}
for i,(ph,h,j,n) in enumerate(E):
    for v in variants(ph):
        if v in lset and v not in pos: pos[v]=i
ak=sorted(pos); 
for k in sorted(lset):
    if k in cand or len(k)<4: continue
    i=bisect.bisect_left(ak,k)
    if i==0 or i>=len(ak): continue
    lo,hi=pos[ak[i-1]],pos[ak[i]]
    if not (0<hi-lo<=12): continue
    lim=1 if len(k)<10 else 2
    capk=any(l[:1].isupper() for l in inv.get(k,[]))
    best=None;bd=99
    for jx in range(lo+1,hi):
        ph=E[jx][0]
        if ph[:1]!=k[:1] and ph[1:2]!=k[:1]: continue
        if ph.replace('ξ','ζ')[-2:]!=k.replace('ξ','ζ')[-2:]: continue
        if capk != E[jx][1][:1].isupper(): continue
        if ph in GW: continue                      # the OCR headword is itself a real (different) word      # same ending: drops look-alike neighbours (-ια/-εω, -ος/-ης)
        d=Lv.distance(ph,k,score_cutoff=lim)
        if d<=lim and d<bd: best,bd=jx,d
    if best is not None:
        cand.setdefault(k,[]).append((True,E[best][1],E[best][2],E[best][3])); fuzzy+=1
need=[]
for k,lst in cand.items():
    exact=[x for x in lst if not x[0]]
    use=exact or lst
    need.append((k,use))
bad=set()
for k,use in need:
    for _,h,j,_n in use[:3]:
        for t in j.split():
            m=re.match(r'^([^а-яёА-ЯЁ]*)(.*?)([^а-яёА-ЯЁ]*)$',ru.modern(t)); c=m.group(2)
            if c and c in ru.KNOWN and c not in ru.VALID: bad.add(c)
print('suggest for',len(bad))
ru.prefill(bad); ru.savecache(); ru.SUGGEST_OFF=False
for k,use in need:
    for l in inv[k]:
        u2=[x for x in use if x[1][:1].isupper()==l[:1].isupper()] or use
        out[l]=' ‖ '.join(clean(j) for _,h,j,_n in u2[:3])
        META[l]=[(h,_n,f) for f,h,j,_n in u2[:3]]
print('matched',len(out),'fuzzy',fuzzy,'of',len(lem))
json.dump(out,open('/tmp/wvp/weisman.json','w'),ensure_ascii=False,separators=(',',':'))

json.dump(META,open('/tmp/wvp/meta.json','w'),ensure_ascii=False)
