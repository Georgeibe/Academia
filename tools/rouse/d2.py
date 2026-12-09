import json,re,unicodedata as U,difflib,pickle
exec(open('/tmp/rs/w/diff.py').read().split("a=[x[0] for x in site]")[0])
def base(t): return re.sub(r'[^α-ω]','',U.normalize('NFD',t.lower()).replace('ς','σ'))
a=[x[0] for x in site]; b=[x[0] for x in ocr]
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
out=[]
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': continue
    S=a[i1:i2]; O=b[j1:j2]
    loc=site[i1] if i1<len(site) else site[-1]
    pg=ocr[j1][1] if j1<len(ocr) else 0
    if op=='replace':
        # compare letters only
        sb=' '.join(base(x) for x in S); ob=' '.join(base(x) for x in O)
        if sb==ob: continue
        r=difflib.SequenceMatcher(None,sb,ob).ratio()
        if r<0.5 and len(S)!=len(O): kind='mess'
        else: kind='diff'
        out.append((kind,loc[1],loc[2],pg,' '.join(S),' '.join(O),round(r,2)))
    elif op=='insert':
        kn=[x for x in O if len(base(x))>=3 and x in KN]
        if kn: out.append(('ins',loc[1],loc[2],pg,' '.join(a[max(0,i1-2):i1]),' '.join(O),0))
    else:
        out.append(('del',loc[1],loc[2],pg,' '.join(S),'',0))
json.dump(out,open('/tmp/rs/w/c2.json','w'),ensure_ascii=False)
import collections; print(collections.Counter(x[0] for x in out))
