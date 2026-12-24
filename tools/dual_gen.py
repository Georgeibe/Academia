import json,re,unicodedata as U,sys
from greek_accentuation.accentuation import persistent,syllabify
N=json.load(open('/home/claude/academia/data/nouns.json'))
ATT=json.load(open('/tmp/vb/dual_att.json'))
def strip(w):  # remove accents, keep breathing/iota
    d=U.normalize('NFD',w); d=re.sub('[́̀͂]','',d); return U.normalize('NFC',d)
def nacc(w): return len(re.findall('[́̀͂]',U.normalize('NFD',w)))
def plain(w): return re.sub('[^α-ω]','',U.normalize('NFD',w).lower())
def accpos(w):
    s=syllabify(w)
    for i,x in enumerate(s):
        if nacc(x): return i-len(s)
def ends(w,*e):
    for x in e:
        if strip(w).endswith(strip(x)) and plain(w).endswith(plain(x)): return x
def setacc(stem_end, ref):
    return persistent(stem_end, ref)
def gen(lem,v):
    d,m,g,F,st=v[:5]; F=F.split('|')
    if lem[0].isupper(): return None
    if lem in OV: return list(OV[lem])
    nom,gs,ds=F[0].split('/')[0],F[1].split('/')[0],F[2].split('/')[0]
    gp,dp=F[6].split('/')[0],F[7].split('/')[0]
    npl=F[5].split('/')[0]; acs=F[3].split('/')[0]
    if d==2 and not (gs and dp):
        src=[x for x in (nom,npl,dp,F[8]) if x]
        for x in src:
            for e in ('ος','ον','οι','α','οις','ους'):
                if ends(x,e) and len(strip(x))>len(e)+1:
                    b=strip(x)[:-len(e)]; ref=nom or x
                    return [setacc(b+'ω',ref), setacc(b+'οιν',ref)]
        return None
    if d==3 and not gs:
        for x,e in ((npl,'ες'),(acs,'α'),(ds,'ι'),(F[8].split('/')[0],'ας')):
            if x and ends(x,e):
                gs=strip(x)[:-len(e)]+'ος'; break
        if not gs or not nom: return None
    if d==1 and not dp:
        if not gs: return None
        for e in ('ας','ης','ου'):
            if ends(gs,e): dp=gs[:-len(e)]+('αῖς' if gs[-2:] in('ῆς','ᾶς','οῦ') else 'αις'); break
        else: return None
    if not gs or not dp and d!=3: return None
    if d==2:
        if m=='νεώς': b=strip(gs)[:-1]; return [b+'ώ', b+'ῴν']
        if not ends(gs,'ου') or not ends(dp,'οις'): return None
        if gs.endswith('οῦ'): nav=gs[:-2]+'ώ'
        else: nav=gs[:-2]+'ω'
        gd=dp[:-1]+'ν'
        return [nav,gd]
    if d==1:
        if not ends(dp,'αις'): return None
        b=dp[:-3]
        if dp.endswith('αῖς'): return [b+('ᾶ' if nom[-1:] in 'ῆᾶ' or nom[-2:] in ('ῆς','ᾶς') else 'ά'), b+'αῖν']      # contracted: συκᾶ (Smyth 227)
        return [b+'α', b+'αιν']
    if d==3:
        if m=='πόλις': b=strip(gs)[:-3]; return [setacc(b+'ει',nom), setacc(b+'εοιν',nom)]
        if m=='βασιλεύς': b=strip(gs)[:-3]; return [b+'ῆ', b+'έοιν']
        if m=='πῆχυς': b=strip(gs)[:-3]; return [setacc(b+'ει',nom), setacc(b+'εοιν',nom)]
        if m=='γένος' or m=='τριήρης':
            b=strip(gs)[:-3]; return [setacc(b+'ει',nom), b+'οῖν' if m=='γένος' else setacc(b+'οιν',nom)]
        if m=='κέρας': return None
        if m in('Σωκράτης','Περικλῆς','Ἠχώ'): return None
        if not ends(gs,'ος'): return None
        b=strip(gs)[:-2]
        mono=len(syllabify(strip(nom)))==1
        nav=npl[:-1] if ends(npl,'ες') else setacc(b+'ε',nom)      # like the nominative plural without -ς: δρύε, ἀκτῖνε, γῦπε (not the accent of the nominative singular)
        if m=='πατήρ' or (acs and ends(gs,'τρος') and ends(acs,'ερα')):
            b=strip(acs)[:-1]; return [setacc(b+'ε',acs), setacc(b+'οιν',acs)]
        if gs.endswith('ός') and mono: gd=b+'οῖν'
        else: gd=setacc(b+'οιν',nom)
        return [nav,gd]
    return None
OV={'ναῦς':('νῆε','νεοῖν'),'ἄστυ':('ἄστει','ἀστέοιν'),'νεώς':('νεώ','νεῴν'),'νόος':('νώ','νοῖν'),'θάλασσα':('θαλάττα','θαλάτταιν'),
'κέρας':('κέρα','κεροῖν'),'κρέας':('κρέα','κρεοῖν'),'γῆρας':('γήρα','γηροῖν'),'πῆχυς':('πήχει','πηχέοιν'),'γυνή':('γυναῖκε','γυναικοῖν'),
'παῖς':('παῖδε','παίδοιν'),'οὖς':('ὦτε','ὤτοιν'),'ἰχθύς':('ἰχθύε','ἰχθύοιν'),'ὀστέον':('ὀστώ','ὀστοῖν'),'βοῦς':('βόε','βοοῖν'),
'πατήρ':('πατέρε','πατέροιν'),'μήτηρ':('μητέρε','μητέροιν'),'θυγάτηρ':('θυγατέρε','θυγατέροιν')}
out={};miss=[]
for lem,v in N.items():
    if not isinstance(v,list): continue
    r=gen(lem,v)
    if not r: miss.append((lem,v[0],v[1])); continue
    st=''
    att=ATT.get(lem,[])
    for i,(f,cs) in enumerate(zip(r,('nav','gd'))):
        A={}
        for c,fm,n in att:
            if c in cs and nacc(fm)==1 and plain(fm)[:2]==plain(lem)[:2]: A[fm]=A.get(fm,0)+n
        if f in A: st+='a'
        elif A and max(A.values())>=2: r[i]=max(A,key=A.get); st+='a'
        else: st+='g'
    out[lem]=r+[st]
json.dump(out,open('/tmp/du/dual.json','w'),ensure_ascii=False)
print(len(out),len(miss))
for k in ['ὀφθαλμός','λόγος','χώρα','τιμή','στρατιώτης','θάλαττα','ἀλήθεια','νεανίας','πόλις','βασιλεύς','γένος','ὄνομα','χείρ','πούς','ἀνήρ','πατήρ','παῖς','ἵππος','δῶρον','νοῦς','γυνή','μήτηρ','θυγάτηρ','ἰχθύς','ὀστοῦν','νεώς','λιμήν','ῥήτωρ','χάρις','ἐλπίς','γέρων','ὀδούς','φύλαξ','σῶμα','τεῖχος','ναῦς','βοῦς']:
    print(k,out.get(k))
import collections;print(collections.Counter((a,b) for _,a,b in miss).most_common(20))
