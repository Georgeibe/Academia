import re,json,unicodedata as ud
L=open('/tmp/cherny.txt',encoding='utf8').read().split('\n')
GR=re.compile(r'[Ͱ-Ͽἀ-῿]'); CY=re.compile(r'[А-Яа-яЁёѢѣІіѲѳѴѵ]')
ROM=re.compile(r'^([IVXLC]+)\.?$')
def rom(s):
    v=dict(I=1,V=5,X=10,L=50,C=100);t=0
    for a,b in zip(s,s[1:]+' '):
        x=v[a]; t+= -x if b!=' ' and v.get(b,0)>x else x
    return t
def clean(t):
    t=ud.normalize('NFC',t)
    t=re.sub(r'(?<=[^\s\d—\-])\d+','',t)   # footnote marks
    t=t.replace('„','“').replace('“','"').replace('"','')
    for a,b in [('Ἐν (ν) τοῖς','Ἐν τοῖς'),('δι δοίη','διδοίη'),('παι δεύειν','παιδεύειν'),('διαφέ ρειν','διαφέρειν'),('ἀνθρ’πων','ἀνθρώπων'),('ἀνθρ’ποις','ἀνθρώποις'),('Αἰδὶς','Αἰδὼς'),('κρυφθέντχ','κρυφθέντα'),('πσεσβύτου','πρεσβύτου'),('ἐτόξευ σαν','ἐτόξευσαν'),('κολυθήσῃ','κωλυθήσῃ'),('ὤμοξε','ὤμωξε'),('σοῦγε','σοῦ γε'),('Ἆρ ὄναιτ’','Ἆρ’ ὄναιτ’')]: t=t.replace(a,b)
    t=re.sub(r'— (\d+) (?=[\u0370-\u03ff\u1f00-\u1fff])',r'— \1. ',t); t=t.replace('scil. ','')
    return re.sub(r'\s+',' ',t).strip()
def exercises(a,b):
    pages=[];cur=None;title=''
    for i in range(a,b):
        l=L[i].strip()
        m=ROM.match(l)
        if m:
            cur={'n':rom(m.group(1)),'title':title,'lines':[]};pages.append(cur);continue
        if re.match(r'^\d+\.$',l): cur=None; continue
        if cur is None:
            continue
        if not l or CY.search(l) or not GR.search(l) or re.match(r'^\d+\)',l): 
            if cur and not cur['lines'] and CY.search(l) and len(l)<80 and not re.match(r'^\d',l): cur['title']=l
            continue
        cur['lines'].append(l)
    out=[]
    for p in pages:
        txt=''
        for l in p['lines']:
            txt = txt[:-1] if txt.endswith('‐') else (txt+' ' if txt else '')
            txt+=l
        txt=clean(txt)
        parts=re.split(r'(?:^|\s—\s*|\s)(\d+)\.\s+(?=[Ͱ-Ͽἀ-῿„"(])',' '+txt)
        secs=[];
        for j in range(1,len(parts)-1,2):
            s=parts[j+1].strip().rstrip('—').strip()
            if s: secs.append([int(parts[j]),s])
        if not secs and txt: secs=[[1,txt]]
        out.append([p['n'],p['title'],secs])
    return out
def fables(a,b):
    out=[];cur=None
    for i in range(a,b):
        l=L[i].strip()
        m=re.match(r'^(\d+)\.\s+([А-ЯЁѢІ].*)$',l)
        if m and CY.search(l) and not GR.search(l):
            cur={'n':int(m.group(1)),'title':m.group(2).rstrip('.'),'lines':[]};out.append(cur);continue
        if cur is None or not l or CY.search(l) or not GR.search(l) or re.match(r'^\d+\)',l): continue
        cur['lines'].append(l)
    res=[]
    for p in out:
        txt=''
        for l in p['lines']:
            txt = txt[:-1] if txt.endswith('‐') else (txt+' ' if txt else '')
            txt+=l
        res.append([p['n'],p['title'],[[1,clean(txt)]]])
    return res
P1=exercises(1100,4107); P2=exercises(5666,8423); F=fables(8423,8776)
json.dump({'p1':P1,'p2':P2,'fab':F},open('/tmp/ch/text.json','w'),ensure_ascii=False)
for k,v in [('p1',P1),('p2',P2),('fab',F)]:
    print(k,len(v),[x[0] for x in v][:5],'...',[x[0] for x in v][-3:],'secs',sum(len(x[2]) for x in v),'words',sum(len(s[1].split()) for x in v for s in x[2]))
