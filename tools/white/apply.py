import json,re,unicodedata as ud
N=lambda s:ud.normalize('NFC',s)
exec(open('/tmp/wh/corr.py').read())
D=json.load(open('/tmp/wh/draft2.json'))
blocks=[]
for s in D:
    key=(s['lesson'],s['sec'])
    c=C.get(key, C.get(s['sec'],{}))
    if isinstance(c,list): items=c
    else:
        items=[]
        for i,t in enumerate(s['items']):
            if i in c:
                if c[i] is not None: items.append(c[i])
            else: items.append(t)
            if f'{i}+' in c: items.append(c[f'{i}+'])
    title=TITLE.get(key,TITLE.get(s['sec'], s.get('title','') if s['kind']=='rd' else ''))
    if items: blocks.append({'lesson':s['lesson'],'sec':s['sec'],'kind':s['kind'],'title':title,'items':items})
for sec,v in ADD.items():
    lesson,page,items=v[0],v[1],v[2]; title=v[3] if len(v)>3 else ''
    blocks.append({'lesson':lesson,'sec':sec,'kind':'rd' if title else 'ex','title':title,'items':items})
blocks.sort(key=lambda b:(b['lesson'],b['sec']))
def fix(t):
    t=N(t.replace('᾽','’').replace("'",'’').replace('᾿Α','Ἀ').replace('᾿Ε','Ἐ').replace('᾿Ο','Ὀ').replace('᾿Ι','Ἰ'))
    t=re.sub(r'\s+([,.;·])',r'\1',t); t=re.sub(r'\s+',' ',t).strip()
    return t
for b in blocks: b['items']=[fix(t) for t in b['items']]
json.dump(blocks,open('/tmp/wh/final.json','w'),ensure_ascii=False,indent=0)
print(len(blocks),sum(len(b['items']) for b in blocks))
bad=0
for b in blocks:
    for i,t in enumerate(b['items']):
        if re.search(r'[A-Za-z0-9!"“”:\[\]]',t.replace('«','').replace('»','')) or not re.search(r'[.;·»]$',t):
            print(b['lesson'],b['sec'],i,t); bad+=1
print('bad',bad)
def fixgrave(s):
    def r(m):
        return N(ud.normalize('NFD',m.group(1)).replace('̀','́'))+m.group(2)
    return re.sub(r'(\w+)([,.;·;»])',r,s)
for b in blocks: b['items']=[fixgrave(t) for t in b['items']]
json.dump(blocks,open('/tmp/wh/final.json','w'),ensure_ascii=False,indent=0)
rd=[(b['lesson'],b['title']) for b in blocks if b['kind']=='rd']
print(len(rd)); [print(x) for x in rd]
