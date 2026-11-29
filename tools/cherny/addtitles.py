import json,re,sys
sys.path.insert(0,'/tmp/ch')
exec(open('/tmp/ch/dict.py').read().split('json.dump')[0].split('def modern')[0].split('L=open')[0])
src=open('/tmp/ch/dict.py').read(); i=src.index('def modern'); j=src.index('json.dump',i); exec(src[i:j])
T=json.load(open('/tmp/ch/text.json'))
for k,b in {'p1':1,'p2':2,'fab':3}.items():
    f=f'/home/claude/academia/data/cherny-{b}.json'; D=json.load(open(f))
    tt={}
    for n,title,secs in T[k]:
        t=title.strip().rstrip('.')
        if t and t not in ('Часть вторая','Часть первая') and not re.match(r'^[a-zа-я]\)',t): tt[str(n)]=modern(t).replace('Слитныя','Слитные').replace('(сокращаемыя)','(стяжённые)').replace('существительныя','существительные').replace('прилагательныя','прилагательные')
    D['titles']=tt; json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    print(b,len(tt),list(tt.items())[:3])
