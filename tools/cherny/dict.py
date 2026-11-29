import re,json,unicodedata as ud
L=open('/tmp/cherny.txt',encoding='utf8').read().split('\n')
GRS=re.compile(r'^[Ͱ-Ͽἀ-῿]')
ents=[];cur=None
for l in L[10569:16066]:
    l=l.strip()
    if not l or l.startswith('VI. Греческо') or re.fullmatch(r'\d+',l) or re.fullmatch(r'[А-ЯѲ]',l) or l.startswith('⁓'): continue
    G='[\u0370-\u03ff\u1f00-\u1fff]+'
    newp = re.match('^'+G+r'( [23]\.| [а-яёѣіѳ(]| adv| conj| praep| dep)',l) or re.match('^'+G+r', ?(ου|ης|ας|ος|εως|ων|ατος|ιδος|ους|ωνος|ορος|ηρος|ντος|ακος|ικος|ῆς|οῦ|ᾶς|έως)\b',l)
    if GRS.match(l) and (cur is None or cur.rstrip().endswith('.') or newp):
        cur=l; ents.append(cur)
    else:
        ents[-1]=ents[-1]+(l[:-1] if ents[-1].endswith('‐') else ' '+l) if ents else None
        cur=ents[-1]
D={}
for e in ents:
    e=ud.normalize('NFC',e.replace('‐',''))
    m=re.match(r'^([Ͱ-Ͽἀ-῿]+)',e)
    hw=ud.normalize('NFC',''.join(c for c in ud.normalize('NFD',m.group(1)) if c not in '\u0304\u0306')); rest=e[len(m.group(1)):].strip()
    cy=re.search(r'[А-Яа-яЁёѢѣІі]+',rest)
    if hw[0].isupper() and cy and cy.group(0)[0].islower():
        hw=hw[0].lower()+hw[1:]
    D.setdefault(hw,[]).append(rest)
def modern(s):
    s=s.replace('ѣ','е').replace('Ѣ','Е').replace('і','и').replace('І','И').replace('ѳ','ф').replace('Ѳ','Ф').replace('Ө','Ф').replace('ө','ф').replace('ѵ','и')
    s=re.sub(r'ъ\b','',s); s=re.sub(r'(?<=[аеиоуыюя])аго\b','ого',s)
    s=re.sub(r'\bаго\b','ого',s); s=re.sub(r'ыя\b','ые',s); s=re.sub(r'(?<=[кгх])iя','ие',s)
    return s
json.dump({k:[modern(x) for x in v] for k,v in D.items()},open('/tmp/ch/cdict.json','w'),ensure_ascii=False)
print(len(D)); import itertools
for k in list(D)[:8]+list(D)[1000:1006]: print(k,'|',modern(D[k][0])[:90])
