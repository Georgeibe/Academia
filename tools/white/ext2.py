import re,json,glob
G=re.compile(r'[Ͱ-Ͽἀ-῿]')
def gr(s):
    a=[c for c in s if c.isalpha()]
    return sum(bool(G.match(c)) for c in a)/max(1,len(a))
def garbage(l):
    t=l.strip()
    if not t: return True
    toks=t.split(); letters=sum(c.isalpha() for c in t)
    if letters<=3: return True
    short=sum(len(re.sub(r'\W','',x))<=1 for x in toks)
    if len(toks)>=3 and short/len(toks)>0.6: return True
    return False
secs=[];cur=None;lesson=1;mode=''
for f in sorted(glob.glob('/tmp/wh/ocr/p-*.txt')):
    n=int(f[-7:-4])
    if n<13 or n>227: continue
    L=open(f).read().split('\n'); i=0
    while i<len(L) and not L[i].strip(): i+=1
    for l in L[i+1:]:
        if re.match(r"^\W*LESSON\s+[LXVI1lΧΙxv]+",l): lesson+=1; mode='';cur=None;continue
        if re.match(r'^\W*(NOTES?|Nores|Notss|ΝΟΤΕΒ|Note|Nore)\b',l,re.I) or re.match(r'^\s*No\. \d+\.',l): mode='notes';continue
        m=re.match(r'^\s*(\d{2,3})[.,]\s*(.*)',l)
        if m and int(m.group(1))>=30:
                cur={'sec':int(m.group(1)),'page':n,'pages':[n],'lesson':lesson,'lines':[m.group(2)]};secs.append(cur);mode='';continue
        if cur and mode!='notes':
            if n not in cur['pages']: cur['pages'].append(n)
            cur['lines'].append(l)
def clean(t):
    t=re.sub(r'(?<=[Ͱ-Ͽἀ-῿])[!"®§*†¹²³\d]+','',t)
    t=re.sub(r'(\w)- (\w)',r'\1\2',t)
    return re.sub(r'\s+',' ',t).strip()
out=[]
for s in secs:
    body=[l for l in s['lines'] if not garbage(l)]
    txt=' '.join(body)
    if len(txt)<40 or 'VOCABULARY' in txt[:40] or 'PARADIGM' in txt[:40]: continue
    rest=' '.join(body[1:])
    if gr(txt)<0.7 and not (re.match(r"^[A-Z“\"‘]",s['lines'][0].strip() or 'x') and len(s['lines'][0])<90 and gr(rest)>=0.6 and len(rest)>80): continue
    txt=clean(txt)
    m=re.match(r'^(?:READ ALOUD AND TRANSLATE:\s*)?1[.,]\s',txt)
    if m:
        parts=re.split(r'\s(?:\d{1,2}|8|ὅ|θ|T|Β|Τ)[.,]\s(?=\S)',' '+txt[m.end():])
        items=[p.strip() for p in parts if p.strip()]
        s['kind']='ex'
    else:
        # reading: title = leading non-greek
        m2=re.match(r"^([A-Za-z0-9 ,.;:’'\"“”()\-—!?]+?)\s+(?=[Ͱ-Ͽἀ-῿“])",txt)
        title=m2.group(1).strip() if m2 else ''
        body=txt[m2.end():] if m2 else txt
        body=re.sub(r'\s(5|10|15|20|25|30|35)\s',' ',body)
        items=[x.strip() for x in re.findall(r'[^.;·?]+[.;·?]+[”"]?',body) if x.strip()]
        s['kind']='rd';s['title']=title
    s['items']=items; del s['lines']; out.append(s)
json.dump(out,open('/tmp/wh/draft.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
c=Counter(s['lesson'] for s in out)
print(len(out),sum(len(s['items']) for s in out)); print(sorted(c.items()))
