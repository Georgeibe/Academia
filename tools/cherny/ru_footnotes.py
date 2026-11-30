import re,json
L=open('/tmp/cherny.txt',encoding='utf8').read().split('\n')
GR=re.compile(r'[Ͱ-Ͽἀ-῿]'); ROM=re.compile(r'^([IVXLC]+)\.?$')
def rom(s):
    v=dict(I=1,V=5,X=10,L=50,C=100);t=0
    for a,b in zip(s,s[1:]+' '):
        x=v[a]; t+= -x if b!=' ' and v.get(b,0)>x else x
    return t
cur=0; infn=False; FN={}
for i in range(1100,4107):
    l=L[i].strip()
    m=ROM.match(l)
    if m: cur=rom(m.group(1)); continue
    if re.match(r'^\d+\)',l): infn=True
    elif re.match(r'^\d+$',l) or not l: infn=False
    if infn:
        for part in re.split(r'(?:^|\s—\s)\d+\)\s*',l):
            if GR.search(part) and not re.search(r'синт|Эт\.',part[:6]):
                FN.setdefault(cur,[]).append(part.strip())
json.dump(FN,open('/tmp/ru/fn.json','w'),ensure_ascii=False,indent=0)
for k in list(FN)[:8]: print(k,FN[k])
print(sum(len(v) for v in FN.values()))
