import json,re,glob,unicodedata as U,difflib,pickle,collections
N=lambda s:U.normalize('NFC',s)
G=r"[Ͱ-Ͽἀ-῿]+"
def norm(t):  # unify grave->acute, apostrophes
    t=N(U.normalize('NFD',t).replace('̀','́'))
    return t
ocr=[]
for f in sorted(glob.glob('/tmp/rs/o/*.txt')):
    p=int(f[-7:-4])
    if p<15: continue
    txt=open(f).read()
    lines=txt.split('\n')
    lines=[l for l in lines if not re.search(r'ΒΟΥ|ΗΟΜΕ|ΒΟΜΕ|ΟΕΒΕΚ|ΟΚΕΕΚ',l)]
    txt='\n'.join(lines)
    txt=re.sub(r'-\s*\n\s*','',txt)
    for m in re.finditer(G,txt):
        w=m.group(0)
        if len(w)>=1: ocr.append((norm(w),p))
T=json.load(open('/tmp/ro/text.json'))
site=[]
for n,title,secs in T['ro']:
    for sn,txt,sp in secs:
        for m in re.finditer(G,txt): site.append((norm(m.group(0)),n,sn))
lex,big=pickle.load(open('/tmp/ch/lex.pkl','rb'))
KN=set(norm(k) for k in lex)|set(norm(l.split('|')[0]) for l in open('/tmp/ro/man.tsv'))
a=[x[0] for x in site]; b=[x[0] for x in ocr]
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
cands=[]
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': continue
    if op=='replace' and (i2-i1)==(j2-j1):
        for k in range(i2-i1):
            s,o=a[i1+k],b[j1+k]
            cands.append((op,s,o,site[i1+k][1],site[i1+k][2],ocr[j1+k][1],o in KN, s in KN))
    else:
        cands.append((op,' '.join(a[i1:i2]),' '.join(b[j1:j2]),site[i1][1] if i1<len(site) else 0,site[i1][2] if i1<len(site) else 0,ocr[j1][1] if j1<len(ocr) else 0,None,None))
print(len(a),len(b),sum(1 for c in cands))
json.dump(cands,open('/tmp/rs/w/cands.json','w'),ensure_ascii=False)
strong=[c for c in cands if c[0]=='replace' and c[6]]
print('ocr-known replacements',len(strong))
import collections
print(collections.Counter(c[0] for c in cands))
