import json,re,sys,itertools
sys.path.insert(0,'/tmp/wvp'); import ru
src,dst=sys.argv[1],sys.argv[2]
W=json.load(open(src))
LAT=str.maketrans('aceopxykHBMTAEOPCX','асеорхукНВМТАЕОРСХ')
AB=set('позд поэт эп ион дор атт ат ср пр стр наст прош буд ао вм соб напр ок сокр прил нар зн мн ед им род дат вин зв пов усл неопр прич см ст сущ особ перен гр лат рим др нов безл страд действ возвр перех неперех непер субст част отриц вопр относ относит указ сравн срав превосх собир уменьш увел вр пер употр ионич дорич эол поздн наз дв обл подр вооб вообщ преим преимущ отгл нескл мест сосл повел изъяв опт неопред прич собств вм напр ук бол оз Ζ напр'.split())
def valid(w): return ru.hs(w)[0] or ru.hs(w.lower())[0]
SUBS={'ф':'е','Ф':'е','Б':'е','В':'е','Ъ':'е','ё':'е','Ё':'е','%':'е','&':'е','$':'е','®':'е','ь':'е','ш':'ни','щ':'ци','ы':'ы','б':'е','8':'в','З':'з','0':'о','1':'и'}
def cands(c):
    out=[]
    c1=c.translate(LAT); out.append(c1)
    base=[c1]
    if c1.endswith(('ь','ъ')) and len(c1)>3: base.append(c1[:-1])
    for b in list(base):
        pos=[i for i,ch in enumerate(b) if ch in SUBS and 0<i and (i<len(b)-1 or ch in 'фФБВЪёЁ')]
        for r in (1,2):
            for comb in itertools.combinations(pos,r):
                t=list(b)
                for i in comb: t[i]=SUBS[b[i]]
                out.append(''.join(t))
        out.append(b)
    # я read as а (причинать → причинять)
    for b in list(base):
        for i,ch in enumerate(b):
            if ch=='а' and i>1: out.append(b[:i]+'я'+b[i+1:])
    # missing и before final е/я (движене→движение)
    for b in list(base):
        for m in re.finditer(r'(?<=[нт])(е|я|ю|ем)$',b): out.append(b[:m.start()]+'и'+b[m.start():])
    return out
fixed={};changes=0;left=0
def fixtok(m):
    global changes,left
    pre,c,post=m.group(1),m.group(2),m.group(3)
    if len(c)<=2 or valid(c) or c[0].isupper() and not re.search('[фБВЪёЁ]',c[1:]): return m.group(0)
    if c.rstrip('.') in AB or (post.startswith('.') and c in AB): return m.group(0)
    for t in cands(c):
        if t!=c and len(t)>2 and valid(t):
            t=t[0]+t[1:].lower(); changes+=1; fixed[c]=t; return pre+t+post
    # hunspell suggestions, one OCR-like letter
    left+=1; return m.group(0)
rx=re.compile(r'(^|[\s(«„"\'—-])([а-яёА-ЯЁфФБВЪ%&$®aceopxykHBMT]*[а-яё][а-яёА-ЯЁфФБВЪ%&$®aceopxyk]*)(?=([.,;:)!?»"\s]|$))')
OUT={}
for k,v in W.items():
    OUT[k]=rx.sub(fixtok,v)
ru.savecache()
json.dump(OUT,open(dst,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(fixed,open('/tmp/wfix/auto_map.json','w'),ensure_ascii=False,indent=0)
print('changes',changes,'left',left,'distinct',len(fixed))
