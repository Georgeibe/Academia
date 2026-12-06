import glob, re, unicodedata, json, collections
rx=re.compile(r'<word [^>]*?form="([^"]*)"[^>]*?lemma="([^"]*)"[^>]*?postag="(v[^"]{8})"')
A=collections.defaultdict(collections.Counter); T=collections.Counter()
for f in [f for f in glob.glob('/tmp/gt/glaux/xml/*.xml') if '/0016-' not in f]:
    for m in rx.finditer(open(f,encoding='utf8').read()):
        form,lem,pt=m.groups()
        form=unicodedata.normalize('NFC',form); lem=unicodedata.normalize('NFC',lem)
        A[lem][pt+'|'+form]+=1; T[pt[3:6]]+=1
json.dump({k:dict(v) for k,v in A.items()},open('att.json','w'),ensure_ascii=False)
print(len(A)); print(T.most_common(60))
