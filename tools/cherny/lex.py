import re,glob,collections,pickle,unicodedata as ud
N=lambda s:ud.normalize('NFC',s)
lex=collections.defaultdict(collections.Counter); big=collections.defaultdict(collections.Counter)
for f in glob.glob('/tmp/gt/glaux/xml/*.xml'):
    x=open(f,encoding='utf8').read()
    prev=None
    for a in re.findall(r'<word ([^>]*)/>',x):
        w=dict(re.findall(r'(\w+)="([^"]*)"',a))
        if 'artificial' in w or 'postag' not in w or not w.get('form'): continue
        fo=N(w['form']); an=(N(re.sub(r'\d+$','',w['lemma'])),w['postag'])
        lex[fo][an]+=1
        if prev is not None: big[(prev,fo)][an]+=1
        prev=fo
pickle.dump((dict(lex),dict(big)),open('/tmp/ch/lex.pkl','wb'))
print(len(lex),sum(sum(c.values()) for c in lex.values()))
