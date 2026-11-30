import re,json,unicodedata as ud
L=open('/tmp/cherny.txt',encoding='utf8').read().split('\n')
GR=re.compile(r'[Ͱ-Ͽἀ-῿]'); CY=re.compile(r'[А-Яа-яЁёѢѣІіѲѳѴѵ]')
ROM=re.compile(r'^([IVXLC]+)\.?$')
def rom(s):
    v=dict(I=1,V=5,X=10,L=50,C=100);t=0
    for a,b in zip(s,s[1:]+' '):
        x=v[a]; t+= -x if b!=' ' and v.get(b,0)>x else x
    return t
def ru_ex(a,b):
    ex=[];cur=None;greek=None
    for i in range(a,b):
        l=L[i].strip()
        m=ROM.match(l)
        if m: greek=rom(m.group(1)); cur=None; continue
        m=re.match(r'^(\d+)\.+$',l)
        if m: cur={'n':int(m.group(1)),'after':greek,'lines':[]}; ex.append(cur); continue
        if cur is None: continue
        if not l or re.match(r'^\d+\)',l) or re.match(r'^\d+$',l) or l.startswith('III. Примѣры') or re.match(r'^Часть (первая|вторая) ·',l) or l=='⁓ ⁓ ⁓': continue
        if GR.search(l) and not CY.search(l): continue
        cur['lines'].append(l)
    return ex
EX=ru_ex(1100,4107)
print(len(EX)); 
for e in EX[:3]+EX[-2:]: print(e['n'],e['after'],' | '.join(e['lines'])[:300])
json.dump(EX,open('/tmp/ru/ex_raw.json','w'),ensure_ascii=False)

def ru_ex2(a,b):
    ex=[];cur=None;greek=None;skip=False
    for i in range(a,b):
        l=L[i].strip()
        if re.match(r'^\d+$',l) or l.startswith('III. Примѣры') or re.match(r'^Часть (первая|вторая) ·',l): skip=False; continue
        m=ROM.match(l)
        if m: greek=rom(m.group(1)); cur=None; skip=False; continue
        m=re.match(r'^(\d+)\.+$',l)
        if m: cur={'n':int(m.group(1)),'after':greek,'lines':[]}; ex.append(cur); skip=False; continue
        if cur is None: continue
        if re.match(r'^\d+\)',l): skip=True
        if skip or not l or l=='⁓ ⁓ ⁓': continue
        if GR.search(l) and not CY.search(l): continue
        if re.match(r'^(\d+\.\s+)?(\S ){3,}',l) or (l.upper()==l and len(re.findall(r'[А-ЯЁѢІ]',l))>4): continue
        if not cur['lines'] and re.match(r'^1, ',l): l='1. '+l[3:]
        cur['lines'].append(l)
    return ex
def modern(t):
    t=re.sub(r'(?<=[а-яѣі])аго\b','ого',t); t=re.sub(r'(?<=[а-яѣі])яго\b','его',t)
    t=re.sub(r'(?<=[кгхжшчщ])ія\b','ие',t); t=re.sub(r'(?<=[а-яѣі])ыя\b','ые',t); t=re.sub(r'(?<=[кгх])ия\b','ие',t)
    t=t.replace('ѣ','е').replace('Ѣ','Е').replace('і','и').replace('І','И').replace('ѳ','ф').replace('Ѳ','Ф').replace('ѵ','и').replace('\x02','-')
    t=re.sub(r'ъ\b','',t); t=re.sub(r'Ъ\b','',t)
    t=re.sub(r'\bея\b','её',t)
    t=re.sub(r'\bбез(?=[сптфкхшщчц])','бес',t); t=re.sub(r'\bраз(?=[сптфкхшщчц])','рас',t); t=re.sub(r'\bиз(?=[сптфкхшщчц])','ис',t); t=re.sub(r'\bвоз(?=[сптфкхшщчц])','вос',t)
    t=re.sub(r'\bБез(?=[сптфкхшщчц])','Бес',t)
    return t
def parse(e):
    txt=''
    for l in e['lines']:
        txt = txt[:-1] if txt.endswith('‐') else (txt+' ' if txt else '')
        txt+=l
    txt=re.sub(r'(?<=[^\s\d—\-(,])\d+','',txt); txt=re.sub(r'(?<=\s)\d+(?=[А-ЯЁЀ-ӿ])','',txt)   # footnote markers
    txt=re.sub(r'\s+',' ',txt)
    parts=re.split(r'(?:^|\s—\s*|\s)(\d+)\.\s+(?=[^\d])',' '+txt)
    secs=[]
    for j in range(1,len(parts)-1,2):
        s=parts[j+1].strip().rstrip('—').strip()
        if s: secs.append([int(parts[j]),modern(s)])
    return secs
EX=ru_ex2(1100,4107)
OUT=[{'n':e['n'],'after':e['after'],'s':parse(e)} for e in EX]
json.dump(OUT,open('/tmp/ru/ex.json','w'),ensure_ascii=False,indent=0)
for e in OUT[:2]+OUT[40:41]+OUT[-1:]:
    print(e['n'],e['after'],len(e['s']))
    for s in e['s']: print('   ',s)
bad=[(e['n'],[s[0] for s in e['s']]) for e in OUT if [s[0] for s in e['s']]!=list(range(1,len(e['s'])+1))]
print('BAD',bad)
