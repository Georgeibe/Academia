import json, unicodedata as U, re, collections
from greek_accentuation.accentuation import persistent, recessive, get_accent_type, OXYTONE, PERISPOMENON, make_perispomenon, syllabify
from greek_accentuation.characters import strip_accents
nfc=lambda s:U.normalize('NFC',s)
ACU,CIR,GRV='́','͂','̀'
def strip(w): return nfc(''.join(c for c in U.normalize('NFD',w) if c not in ACU+CIR+GRV))
def nacc(w): return sum(1 for c in U.normalize('NFD',w) if c in ACU+CIR)
CASES=['n','g','d','a','v']
def cells(): return [g+c+n for g in 'mfn' for n in 'sp' for c in CASES]
O2={'m':['ος','ου','ῳ','ον','ε','οι','ων','οις','ους','οι'],'n':['ον','ου','ῳ','ον','ον','α','ων','οις','α','α']}
FH=['η','ης','ῃ','ην','η','αι','ων','αις','ας','αι']; FA=['α','ας','ᾳ','αν','α','αι','ων','αις','ας','αι']
def pers(form,lemma,oxy,i):
    # i: index 0..9 in sg/pl case list; long-alpha forms handled by default_short False for ας? use library
    try: w=persistent(form,lemma)
    except Exception: return None
    if oxy and i in (1,2,6,7) :  # gen/dat oxytone -> circumflex
        try: w=make_perispomenon(strip(w))
        except Exception: pass
    return nfc(w)
def o2(lem,fem):  # fem: 'η','α', or None (two endings)
    st=strip(lem)[:-2]; oxy=get_accent_type(lem)==OXYTONE
    out={}
    for g in 'mn':
        out[g]=[pers(st+e,lem,oxy,i) for i,e in enumerate(O2[g])]
    if fem:
        E=FH if fem=='η' else FA
        f=[]
        for i,e in enumerate(E):
            w=st+e
            if fem=='α' and i in (0,1,2,3,4):  # long alpha
                w=st+{'α':'ᾱ','ας':'ᾱς','ᾳ':'ᾳ','αν':'ᾱν'}.get(e,e)
            if i==8: w=st+'ᾱς'
            r=pers(w,lem,oxy,i)
            if r: r=nfc(r.replace('ᾱ','α').replace('̄',''))
            if i==6: r=out['m'][6]   # gen pl fem = masc
            f.append(r)
        out['f']=f
    else: out['f']=out['m'][:]
    return out
def rec(w):
    try: return nfc(recessive(w))
    except Exception: return None
def s3_es(lem):  # -ής/-ης, -ές/-ες
    st=strip(lem)[:-2]; oxy=get_accent_type(lem)==OXYTONE
    E=strip(st)[-1:] in 'ειυ'
    if lem.endswith('ώδης'):
        m=[lem,st+'ους',st+'ει',st+'η',st+'ες',st+'εις',st+'ων',st+'εσι',st+'εις',st+'εις']
        def ac(w,long):
            b=strip(w); i=b.rfind('ω'); return nfc(b[:i+1]+('\u0301' if long else '\u0342')+b[i+1:])
        m=[lem]+[ac(x,True) for x in m[1:]]; m[4]=ac(st+'ες',False); m[6]=nfc(st+'ῶν')
        n=[ac(st+'ες',False),m[1],m[2],ac(st+'ες',False),ac(st+'ες',False),ac(st+'η',True),m[6],m[7],ac(st+'η',True),ac(st+'η',True)]
        return {'m':m,'f':m[:],'n':n}
    if oxy:
        m=[st+'ής',st+'οῦς',st+'εῖ',st+'ῆ',st+'ές',st+'εῖς',st+'ῶν',st+'έσι',st+'εῖς',st+'εῖς']
        n=[st+'ές',st+'οῦς',st+'εῖ',st+'ές',st+'ές',st+'ῆ',st+'ῶν',st+'έσι',st+'ῆ',st+'ῆ']
        if E:      # Smyth 292 d: εα → ᾱ only (ἐνδεᾶ); ια, υα → ᾱ or η (ὑγιᾶ, ὑγιῆ; εὐφυᾶ, εὐφυῆ)
            x=st+'ᾶ' if strip(st)[-1:]=='ε' else st+'ῆ/'+st+'ᾶ'; m[3]=x; n[5]=n[8]=n[9]=x
    else:
        m=[lem,rec(st+'ους'),rec(st+'ει'),rec(st+'η'),rec(st+'ες'),rec(st+'εις'),None,rec(st+'εσι'),rec(st+'εις'),rec(st+'εις')]
        # gen pl: persistent from lemma accent position
        m[6]=nfc(persistent(st+'ων',lem)) if True else None
        n=[rec(st+'ες'),m[1],m[2],rec(st+'ες'),rec(st+'ες'),rec(st+'η'),m[6],m[7],rec(st+'η'),rec(st+'η')]
    return {'m':[nfc(x) if x else None for x in m],'f':[nfc(x) if x else None for x in m],'n':[nfc(x) if x else None for x in n]}
def s3_on(lem):  # -ων, -ον (εὐδαίμων)
    st=strip(lem)[:-2]
    m=[lem,rec(st+'ονος'),rec(st+'ονι'),rec(st+'ονα'),rec(st+'ον'),rec(st+'ονες'),None,rec(st+'οσι'),rec(st+'ονας'),rec(st+'ονες')]
    m[6]=nfc(persistent(st+'ονων',lem+'ος') ) if False else None
    try: m[6]=nfc(persistent(st+'ονων',m[1]))
    except Exception: m[6]=None
    n=[rec(st+'ον'),m[1],m[2],rec(st+'ον'),rec(st+'ον'),rec(st+'ονα'),m[6],m[7],rec(st+'ονα'),rec(st+'ονα')]
    def fixc(w):
        if not w: return w
        d=U.normalize('NFD',w)
        i=d.find(CIR)
        if i<0: return w
        j=i-1
        while j>=0 and U.combining(d[j]): j-=1
        if d[j].lower() in 'αιυ' and not (j>0 and d[j-1].lower() in 'αεου' and d[j].lower() in 'ιυ'):
            return nfc(d[:i]+ACU+d[i+1:])
        return w
    m=[fixc(x) for x in m]; n=[fixc(x) for x in n]
    return {'m':m,'f':m[:],'n':n}
def s3_us(lem):  # -ύς, -εῖα, -ύ
    st=strip(lem)[:-2]
    m=[st+'ύς',st+'έος',st+'εῖ',st+'ύν',st+'ύ',st+'εῖς',st+'έων',st+'έσι',st+'εῖς',st+'εῖς']
    f=[st+'εῖα',st+'είας',st+'είᾳ',st+'εῖαν',st+'εῖα',st+'εῖαι',st+'ειῶν',st+'είαις',st+'είας',st+'εῖαι']
    n=[st+'ύ',st+'έος',st+'εῖ',st+'ύ',st+'ύ',st+'έα',st+'έων',st+'έσι',st+'έα',st+'έα']
    return {'m':[nfc(x) for x in m],'f':[nfc(x) for x in f],'n':[nfc(x) for x in n]}
def s_ous(lem,fem):  # χρυσοῦς, -ῆ/-ᾶ, -οῦν; vocative like the nominative (Smyth 290)
    st=strip(lem)[:-3]
    m=['οῦς','οῦ','ῷ','οῦν','οῦς','οῖ','ῶν','οῖς','οῦς','οῖ']
    f=(['ῆ','ῆς','ῇ','ῆν','ῆ'] if fem=='η' else ['ᾶ','ᾶς','ᾷ','ᾶν','ᾶ'])+['αῖ','ῶν','αῖς','ᾶς','αῖ']
    n=['οῦν','οῦ','ῷ','οῦν','οῦν','ᾶ','ῶν','οῖς','ᾶ','ᾶ']
    return {'m':[nfc(st+e) for e in m],'f':[nfc(st+e) for e in f],'n':[nfc(st+e) for e in n]}
from manual import M as MAN
NOGEN={'κρατύς','ἐλαχύς'}
COMP={'κρείσσων','κρείττων','βελτίων','ἐχθίων','πλείων','πλέων','μάσσων','λωΐων','λῴων','μείζων','ἐλάσσων','ἐλάττων','θάσσων','θάττων','χείρων','ἀμείνων','καλλίων','κακίων','αἰσχίων','ἡδίων','ῥᾴων','ταχίων'}
def comp(lem):
    r=s3_on(lem); st=strip(lem)[:-2]
    def alt(a,b): return a+'/'+b if a and b else a or b
    acc_c=nfc(persistent(st+'ω',lem)) if True else None
    pl_c=nfc(persistent(st+'ους',lem))
    for g in 'mf':
        r[g]=r[g][:]; r[g][3]=alt(r[g][3],acc_c); r[g][5]=alt(r[g][5],pl_c); r[g][8]=alt(r[g][8],pl_c); r[g][9]=alt(r[g][9],pl_c)
    r['n'][5]=alt(r['n'][5],acc_c); r['n'][8]=alt(r['n'][8],acc_c); r['n'][9]=alt(r['n'][9],acc_c)
    return r
ATT={'ἔκπλεος':'ἔκπλεως','σύμπλεος':'σύμπλεως','κατάπλεος':'κατάπλεως','ἔμπλεος':'ἔμπλεως','πλέως':'πλέως','ἵλαος':'ἵλεως','ἀξιόχρεως':'ἀξιόχρεως'}
def attic(lem):
    w=ATT[lem]; st=strip(w)[:-2]
    acc=U.normalize('NFD',w)
    P=lambda e: nfc(w[:-2]+e)
    m=[w,P('ω'),P('ῳ'),P('ων'),w,P('ῳ'),P('ων'),P('ῳς'),P('ως'),P('ῳ')]
    n=[P('ων'),m[1],m[2],P('ων'),P('ων'),P('α'),m[6],m[7],P('α'),P('α')]
    return {'m':m,'f':m[:],'n':n}
def contract(lem,disp):
    L=strip(lem); st=L[:-3]
    two=',' in disp and disp.split(',',1)[1].strip().split(',')[0].strip() in ('ον','ουν')
    if two:
        base=nfc(recessive(st+'ους'))
        P=lambda w: nfc(persistent(w,base))
        m=[P(st+x) for x in ['ους','ου','ῳ','ουν','ου','οι','ων','οις','ους','οι']]
        n=[P(st+x) for x in ['ουν','ου','ῳ','ουν','ουν','οα','ων','οις','οα','οα']]
        return {'m':[nfc(x) for x in m],'f':[nfc(x) for x in m],'n':[nfc(x) for x in n]}
    return s_ous(st+'ους','α' if st[-1:] in 'ρ' or L.endswith('εος') and st[-1:] in 'ρι' else 'η')
def generate(lem,disp):
    if lem in MAN: return MAN[lem]
    if lem in NOGEN: return None
    if lem in ATT:
        try: return attic(lem)
        except Exception: return None
    if lem in COMP:
        try: return comp(lem)
        except Exception as e: return None
    L0=strip(lem)
    if (L0.endswith('όος') or L0.endswith('οος') or (L0.endswith('εος') and not L0.endswith('τεος') and lem[-4:-3] not in 'έ' and get_accent_type(lem)!=OXYTONE and disp.split(',')[0].strip()!=lem)) :
        pass
    if (L0.endswith('οος') or L0.endswith('εος')) and (re.search(r'ο[υῦ][ςν]', disp) or lem in ('χρύσεος','χάλκεος','σιδήρεος','ἀργύρεος','πορφύρεος','φοινίκεος','λίνεος','ἐρέεος','κεράμεος','ὀστέινος')):
        try: return contract(lem,disp)
        except Exception: return None
    if ',' not in disp and L0.endswith('ος'):
        disp=lem+(', α, ον' if L0[-3:-2] in 'ειρ' else ', η, ον')
    if disp.split(',')[1:2]==[' αι'] and L0.endswith('οι'):
        r=o2(lem[:-2]+'ος' if False else lem,'α') if False else None
        st=L0[:-2]; base=lem[:-1]+'ς'
        r=o2(base,'α')
        if r:
            for g in 'mfn': r[g]=['']*5+r[g][5:]
        return r
    tail=disp.split(',',1)[1].strip() if ',' in disp else ''
    t=[x.strip() for x in tail.split(',')]
    L=strip(lem)
    try:
        if L.endswith('ος') and t[:2] in (['ή','όν'],['η','ον']): return o2(lem,'η')
        if L.endswith('ος') and t[:2] in (['ά','όν'],['α','ον'],['α','ος']): return o2(lem,'α')
        if L.endswith('ος') and len(t)>=2 and t[1] in ('σόν','ὸν') : return o2(lem,'η')
        if L.endswith('ος') and t[:1] in (['ον'],['όν']): return o2(lem,None)
        if L.endswith('ης') and t[:1] in (['ές'],['ες']): return s3_es(lem)
        if L.endswith('ων') and t[:1] in (['ον'],['ονος'],['ον (ονος)']) or (L.endswith('ων') and '(ονος)' in disp): return s3_on(lem)
        if L.endswith('υς') and t[:2]==['εῖα','ύ']: return s3_us(lem)
        if L.endswith('ους') and t[:2] in (['ῆ','οῦν'],['ᾶ','οῦν']): return s_ous(lem,'η' if t[0]=='ῆ' else 'α')
    except Exception as e:
        return None
    return None
