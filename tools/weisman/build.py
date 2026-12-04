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
E=[]; cont=0
for n in pages:
    for e,st in entries(n):
        j=join(e)
        if not st and E:                       # continues the last entry of the previous page
            ph_,h_,j_,n_=E[-1]
            E[-1]=(ph_,h_, (j_[:-1]+j) if j_.endswith('-') and j[:1].islower() else j_+' '+j, n_); cont+=1; continue
        h=head(j)
        if h: E.append((p(h),h,j,n))
print('continuations joined',cont)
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
        if ph in GW: continue
        br=lambda s: ''.join(c for c in u.normalize('NFD',s)[:3] if c in '\u0313\u0314')
        if any(br(E[jx][1])!=br(l) for l in inv.get(k,[])): continue      # ἁλυκός (rough) is not ἄλυπος (smooth)                      # the OCR headword is itself a real (different) word      # same ending: drops look-alike neighbours (-ια/-εω, -ος/-ης)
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
def acc(s):
    s=u.normalize('NFD',s.replace('-','')).replace('\u0300','\u0301').replace('\u0304','').replace('\u0306','')
    return u.normalize('NFC',re.sub(r'[\d²³¹]','',s)).lower()
KA=set()
for l in lem: KA.add(acc(l))
for f in ('lsj','chdict'):
    for x in json.load(open(f'/home/claude/academia/data/{f}.json')): KA.add(acc(x))
CHOSEN={}
for k,use in need:
    for l in inv[k]:
        c=[x for x in use if x[1][:1].isupper()==l[:1].isupper()]          # case must agree: Ὅμηρος ≠ ὅμηρος
        ex=[x for x in c if acc(x[1])==acc(l)]
        if ex: c=ex
        else: c=[x for x in c if acc(x[1]) not in KA]                       # a differently accented known word is another word: πειθώ ≠ πείθω
        if c: CHOSEN[l]=c[:3]
# page consistency: an entry must lie where its neighbours in alphabetical order lie (ἔκδηλος read as "ἔχω" on p.204)
order=sorted(CHOSEN,key=lambda l:(lp[l],l))
pg0={l:sorted(x[3] for x in CHOSEN[l])[0] for l in order}
drop=0
for i,l in enumerate(order):
    nb=[pg0[order[j]] for j in range(max(0,i-6),min(len(order),i+7)) if j!=i]
    if not nb: continue
    med=sorted(nb)[len(nb)//2]
    ok=[x for x in CHOSEN[l] if abs(x[3]-med)<=5]
    drop+=len(CHOSEN[l])-len(ok)
    CHOSEN[l]=ok
print('dropped by page position',drop)
GPL=set(json.load(open('/tmp/wvp/G.json')))
CAPS=re.compile(r'^[^\wА-ЯЁ]*[А-ЯЁ]{2,}[^\wа-яё]*$')
JUNK=re.compile(r'[#@®©$%&*{}|<>~^_]|[а-яё]\d|\d[а-яё]|[a-zA-Z][а-яё]|[а-яё][a-zA-Z]|[а-яёА-ЯЁ][\u0370-\u03FF\u1F00-\u1FFF]|[\u0370-\u03FF\u1F00-\u1FFF][а-яёА-ЯЁ]',re.I)
def tidy(s):
    """drop unreadable OCR tokens; returns (text, share of unreadable Russian words)"""
    out=[];bad=0;n=0
    for t in s.split(' '):
        if JUNK.search(t) or CAPS.match(t): bad+=1; n+=1; continue
        c=re.sub(r'^[^а-яёА-ЯЁ]+|[^а-яёА-ЯЁ]+$','',t)
        if re.fullmatch(r'[а-яё]{3,}',c):
            n+=1
            if c in ru.KNOWN and c not in ru.VALID and not ru.hs(c)[0]: bad+=1
        g=re.sub(r'[^\u0370-\u03FF\u1F00-\u1FFF]','',t)
        if len(g)>=4:
            n+=1
            if p(g) not in GPL and acc(g) not in KA: bad+=1
        out.append(t)
    s=re.sub(r'\s+',' ',' '.join(out)).strip()
    return s, (bad/n if n else 0)
lowq=0
for l,c in CHOSEN.items():
    parts=[]
    for _,h,j,_n in c:
        t,r=tidy(clean(j))
        if r<=0.25 and len(t)>len(h)+3: parts.append(t)
        else: lowq+=1
    if parts:
        out[l]=' ‖ '.join(parts); META[l]=[(h,_n,f) for f,h,j,_n in c]
print('dropped as unreadable',lowq)
print('matched',len(out),'fuzzy',fuzzy,'of',len(lem))
json.dump(out,open('/tmp/wvp/weisman.json','w'),ensure_ascii=False,separators=(',',':'))

json.dump(META,open('/tmp/wvp/meta.json','w'),ensure_ascii=False)
