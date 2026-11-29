import unicodedata as ud,collections,json
def strip(s):
    d=ud.normalize('NFD',s.lower()); return ''.join(c for c in d if not ud.combining(c)).replace('ς','σ').replace('’','')
class Analog:
    def __init__(s,lex,cdict):
        s.idx=collections.defaultdict(list)
        for f,c in lex.items():
            fs=strip(f)
            if len(fs)<3: continue
            for an,n in c.items(): s.idx[fs[-3:]].append((fs,an,n))
        s.dict={}
        for h in cdict: s.dict.setdefault(strip(h),h)
    def guess(s,f):
        fs=strip(f); votes=collections.Counter(); best={}
        for k in range(min(7,len(fs)-1),2,-1):
            sfx=fs[-k:]
            for gs,(lem,pt),n in s.idx.get(fs[-3:],[]):
                if not gs.endswith(sfx): continue
                ls=strip(lem); c=0
                while c<min(len(gs),len(ls)) and gs[c]==ls[c]: c+=1
                cut=len(gs)-c
                if cut>=len(fs): continue
                if not fs.endswith(gs[c:]) : continue
                cand=fs[:len(fs)-cut]+ls[c:]
                if cand in s.dict:
                    votes[(s.dict[cand],pt)]+=n*k
            if votes: return votes.most_common(1)[0][0]
        if fs[0]=='ε' and len(fs)>4:   # syllabic augment: ἔ-παιδευον -> παιδεύω
            for k in range(min(7,len(fs)-2),2,-1):
                sfx=fs[-k:]
                for gs,(lem,pt),n in s.idx.get(fs[-3:],[]):
                    if pt[0]!='v' or pt[3] not in 'ial' or not gs.endswith(sfx) or gs[0]!='ε': continue
                    ls=strip(lem)
                    if ls[0]=='ε': continue
                    g2=gs[1:]; c=0
                    while c<min(len(g2),len(ls)) and g2[c]==ls[c]: c+=1
                    cut=len(g2)-c
                    if c<2 or cut>=len(fs)-1 or not fs.endswith(g2[c:]): continue
                    cand=fs[1:len(fs)-cut]+ls[c:]
                    if cand in s.dict: votes[(s.dict[cand],pt)]+=n*k
                if votes: return votes.most_common(1)[0][0]
        return None
