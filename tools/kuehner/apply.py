import json,re
exec(open('/tmp/ku/corr.py').read())
B=json.load(open('/tmp/ku/post.json'))
def glob(s):
    s=s.replace('’’','’').replace("’’","’")
    s=re.sub(r'^Ἔν ','Ἐν ',s)
    s=re.sub(r'\bεἶσι(ν?)\b',r'εἰσι\1',s)
    s=re.sub(r'^[ἪἫ] ','Ἡ ',s); s=re.sub(r'^Ὃ ','Ὁ ',s)
    s=re.sub(r'\s+([,.;·])',r'\1',s); s=re.sub(r'\s+',' ',s).strip()
    return s
out=[];nc=0
for b in B:
    c=C.get(b['n'],{})
    if isinstance(c,list): ss=c
    else:
        ss=[]
        for i,s in enumerate(b['sents']):
            if i in c:
                if c[i] is not None: ss.append(c[i]);nc+=1
            else: ss.append(glob(s))
            if f'{i}+' in c: ss.append(c[f'{i}+'])
    out.append({'n':b['n'],'page':b['page'],'sents':ss})
json.dump(out,open('/tmp/ku/final.json','w'),ensure_ascii=False,indent=0)
print(sum(len(b['sents']) for b in out),nc)
# suspicious leftovers
import unicodedata
for b in out:
  for i,s in enumerate(b['sents']):
    if re.search(r'[A-Za-z?!:’]{0}[A-Za-z]|\?|!|\(\w+$|^\W|[^.;·!?)]$|\s\S\s|\w’\w',s): print(b['n'],i,s)
import unicodedata as u
def fixgrave(s):
    def r(m):
        w=u.normalize('NFD',m.group(1)).replace('̀','́')
        return u.normalize('NFC',w)+m.group(2)
    return re.sub(r'(\w+)([,.;·)])',r,s)
n=0
for b in out:
    new=[fixgrave(s) for s in b['sents']]
    n+=sum(a!=c for a,c in zip(new,b['sents'])); b['sents']=new
json.dump(out,open('/tmp/ku/final.json','w'),ensure_ascii=False,indent=0)
print('grave fixed',n)
