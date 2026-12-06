import glob, re, unicodedata, json, collections
rx=re.compile(r'<word [^>]*?form="([^"]*)"[^>]*?lemma="([^"]*)"[^>]*?postag="(a[^"]{8})"')
A=collections.defaultdict(collections.Counter)
for f in [f for f in glob.glob('/tmp/gt/glaux/xml/*.xml') if '/0016-' not in f]:
    for m in rx.finditer(open(f,encoding='utf8').read()):
        form,lem,pt=m.groups()
        num,gen,case,deg=pt[2],pt[6],pt[7],pt[8]
        if num not in 'sp' or case not in 'ngdav' or gen not in 'mfn' or deg not in '-p': continue
        form=unicodedata.normalize('NFC',form); lem=unicodedata.normalize('NFC',lem)
        A[lem][f'{gen}{case}{num}|{form}']+=1
json.dump({k:dict(v) for k,v in A.items()},open('/tmp/adj/attested.json','w'),ensure_ascii=False)
print(len(A))
