import json,re,unicodedata as ud,pickle,collections
exec(open('/tmp/ku/g_extract.py').read().split('# 1. Google text blocks')[0])
def known(f):
    lo=f[0].lower()+f[1:]
    if f.rstrip('’') in ELID: return True
    return any(x in freq for x in (f,lo,N(ud.normalize('NFD',f).replace('̀','́')),N(ud.normalize('NFD',lo).replace('̀','́'))))
R=json.load(open('/tmp/ku/hyb.json'))
ELID={'δι','ἀπ','ὑπ','ἐπ','μετ','ἀφ','οὐδ','μήτ','οὔτ','ἀλλ','καθ','μεθ','ὑφ','ἐφ','παρ','ἀντ','κατ','δ','τ','μηδ','Δι','Ἀπ','Ὑπ','Ἐπ','Μετ','Ἀφ','Οὐδ','Ἀλλ','Καθ','Παρ','Κατ','ποτ','οὐκ'}
EL={x for x in ELID}
W=r'[Ͱ-Ͽἀ-῿]+'
def addbr(w):
    d=ud.normalize('NFD',w)
    if d[0].lower() in 'αεηιοωυ' and not any(c in d[:4] for c in '̓̔'):
        # breathing goes on first vowel (or second of diphthong)
        k=strip(w); c=SK.get(k)
        if c: b=max(c)[1]; return b[0].upper()+b[1:] if w[0].isupper() else b
        i=1 if len(d)>1 and d[1] in 'ιυ' and d[0] in 'αεου' else 0
        mark='̔' if d[0].lower()=='υ' else '̓'
        # insert after base letter i
        j=[n for n,ch in enumerate(d) if not ud.combining(ch)][i]
        return N(d[:j+1]+mark+d[j+1:])
    return w
sus=[]
for r in R:
    ns=[]
    for s in r['sents']:
        for _ in range(2):
            s=re.sub(r'('+W+') ('+W+')',lambda m:(m.group(1)+m.group(2)) if ((not known(m.group(1)) or not known(m.group(2))) and strip(m.group(1)+m.group(2)) in SK) or (not known(m.group(1)) and not known(m.group(2)) and len(m.group(1))<=5 and m.group(2)[0].islower()) else m.group(0),s)
        s=re.sub('('+W+') ('+W+')',lambda m:(m.group(1)+m.group(2)) if not known(m.group(2)) and m.group(2)[0].islower() and (len(strip(m.group(2)))<=4 or not known(m.group(1))) and len(strip(m.group(1)))>=2 and not (known(m.group(1)) and len(strip(m.group(2)))>4) else m.group(0),s)
        s=re.sub(W,lambda m:(max(SK[strip(m.group(0))])[1] if not known(m.group(0)) and strip(m.group(0)) in SK else m.group(0)),s)
        s=re.sub(W,lambda m:addbr(m.group(0)),s)
        s=re.sub(r'\b('+'|'.join(sorted(ELID,key=len,reverse=True))+r')(?=\s)(?!’)',lambda m:m.group(1)+'’' if m.group(1) not in('οὐκ',) else m.group(1),s)
        s=re.sub(r',\s*,',',',s).replace(' ,',',').strip(' ,')
        s=re.sub(r'^([Ͱ-Ͽἀ-῿])',lambda m:m.group(1).upper(),s)
        if s and s[-1] not in '.;!?': s+='.'
        ns.append(s)
        bad=[w for w in re.findall(W,s) if not known(w)]
        if bad or re.search(r'[A-Za-z]',s) or re.search(r',\s+[Ͱ-Ͽἀ-῿]+\s*\.$',s): sus.append((r['n'],r['page'],len(ns)-1,s,bad))
    r['sents']=ns
json.dump(R,open('/tmp/ku/post.json','w'),ensure_ascii=False,indent=0)
json.dump(sus,open('/tmp/ku/sus.json','w'),ensure_ascii=False)
print(len(sus),sum(len(r['sents']) for r in R))
