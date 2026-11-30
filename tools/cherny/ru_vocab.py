import re,json,unicodedata as ud,sys
sys.path.insert(0,'/tmp/ru')
L=open('/tmp/cherny.txt',encoding='utf8').read().split('\n')
GR=re.compile(r'^[Ͱ-Ͽἀ-῿]')
H=re.compile(r'^([IVXLC]+)\.\s*(\d+)\.?(?:\s*(?:и|—|-)\s*([IVXLC]+)\.\s*(\d+)\.?)?$')
def rom(s):
    v=dict(I=1,V=5,X=10,L=50,C=100);t=0
    for a,b in zip(s,s[1:]+' '):
        x=v[a]; t+= -x if b!=' ' and v.get(b,0)>x else x
    return t
def modern(t):
    t=re.sub(r'(?<=[а-яѣі])аго\b','ого',t); t=re.sub(r'(?<=[а-яѣі])яго\b','его',t)
    t=re.sub(r'(?<=[кгхжшчщ])ія\b','ие',t); t=re.sub(r'(?<=[а-яѣі])ыя\b','ые',t)
    t=t.replace('ѣ','е').replace('Ѣ','Е').replace('і','и').replace('І','И').replace('ѳ','ф').replace('Ѳ','Ф').replace('ѵ','и').replace('\x02','-')
    t=re.sub(r'ъ\b','',t); t=re.sub(r'Ъ\b','',t)
    for a,b in (('без','бес'),('раз','рас'),('из','ис'),('воз','вос'),('Без','Бес'),('Раз','Рас')): t=re.sub(r'\b'+a+r'(?=[сптфкхшщчц])',b,t)
    return t
def clean_gr(s): return ud.normalize('NFC',''.join(c for c in ud.normalize('NFD',s) if c not in '̄̆'))
sec=None; S={}; heads=[]
end=next(i for i in range(5600,6000) if 'ЧАСТЬ ВТОРАЯ' in L[i] or 'Часть вторая' in L[i]) if False else 5666
for i in range(4107,end):
    l=L[i].strip()
    if not l or l.startswith('Слова къ части') or re.match(r'^\d+$',l) or l=='⁓ ⁓ ⁓' or l.startswith('Часть первая ·'): continue
    m=H.match(l)
    if m:
        sec=rom(m.group(1)); S.setdefault(sec,[]); heads.append(l); continue
    if sec is None: continue
    l=re.sub(r'^\d+\s+','',l)
    if GR.match(l): S[sec].append(l)
    elif S[sec]:
        prev=S[sec][-1]
        S[sec][-1]= prev[:-1]+l if prev.endswith('‐') else prev+' '+l
print(len(heads), heads[:60])
V={}
for k,ents in S.items():
    out=[]
    for e in ents:
        mm=re.search(r'[А-Яа-яЁёѢѣІі(]',e)
        if not mm: out.append([clean_gr(e),'']); continue
        out.append([clean_gr(e[:mm.start()].strip().rstrip(',')),modern(e[mm.start():].strip())])
    V[k]=out
json.dump(V,open('/tmp/ru/voc.json','w'),ensure_ascii=False,indent=0)
for k in [1,4,20,50]:
    if k in V: print(k,V[k][:6])
