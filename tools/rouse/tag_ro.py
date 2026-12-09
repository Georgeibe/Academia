import re,json,pickle,unicodedata as ud,collections
N=lambda s:ud.normalize('NFC',s)
lex,big=pickle.load(open('/tmp/ch/lex.pkl','rb'))
NS=json.load(open('/home/claude/academia/data/nouns.json'))
for lem,(dc,like,g,par,att,*_) in NS.items():
    for i,f in enumerate(par.split('|')):
        if not f: continue
        for ff in f.split('/'):
            ff=N(ff.strip())
            if ff and ff not in lex: lex[ff]=collections.Counter({(lem,'n-'+'sp'[i//5]+'---'+g+'ngdav'[i%5]+'-'):1})
import sys; sys.path.insert(0,'/tmp/ch'); from analog import Analog
AN=Analog(lex,json.load(open('/tmp/ch/cdict.json')))
T=json.load(open('/tmp/ro/text.json'))
TOK=re.compile(r"[Ͱ-Ͽἀ-῿]+(?:[’'ʼ])?|[^\sͰ-Ͽἀ-῿]")
def grave2acute(s):
    d=ud.normalize('NFD',s).replace('̀','́'); return N(d)
def variants(f):
    v=[f, grave2acute(f)]
    lo=f[0].lower()+f[1:]; v+= [lo, grave2acute(lo)]
    v+= [x.replace('’','') for x in v if '’' in x]+[x.replace('’',"'") for x in v]
    for x in list(v):
        if x.endswith('ν'): v.append(x[:-1])
        else: v.append(x+'ν')
    # enclitic accent: drop final acute if word has two accents
    for x in list(v):
        d=ud.normalize('NFD',x)
        if sum(ch in '\u0301\u0342\u0300' for ch in d)>=2:
            i=d.rfind('\u0301'); v.append(N(d[:i]+d[i+1:]))
    # strip second accent (enclitic accent e.g. ἄνθρωπός)
    seen=[];[seen.append(x) for x in v if x not in seen]; return seen
FW={'οὔτε':('οὔτε','c--------'),'οὐδέ':('οὐδέ','d--------'),'μήτε':('μήτε','c--------'),'μηδέ':('μηδέ','d--------'),'οὔτ’':('οὔτε','c--------'),'οὔθ’':('οὔτε','c--------'),'οὐδ’':('οὐδέ','d--------'),'μήτ’':('μήτε','c--------'),'μήθ’':('μήτε','c--------'),'μηδ’':('μηδέ','d--------')}
LOWFIX={k:k[0].lower()+k[1:] for k in 'Ἄνθρωπος Ἀρετή Γνώμη Δίκαιος Δίκη Εὖ Μακάριος Ὀργή Πενία Πρῶτος Σύ Ὕβρις'.split()}
LOWFIX.update({'εὔχομαί':'εὔχομαι','μίγνυμί':'μείγνυμι','φείδομαί':'φείδομαι','σώζω':'σῴζω','ῥάδιος':'ῥᾴδιος','τῦφοι':'τῦφος','οἵαπερ':'οἷόσπερ','ἀννίβας':'Ἀννίβας','ἄρης':'Ἄρης','ἀθηναῖος':'Ἀθηναῖος','ῥωμαῖος':'Ῥωμαῖος','συρακούσιος':'Συρακούσιος','κλέοβις':'Κλέοβις','θάμυρις':'Θάμυρις','θεσπιεύς':'Θεσπιεύς','θρᾶττα':'Θρᾷττα','μεθυμναῖος':'Μηθυμναῖος','νεανίης':'νεανίας','καθαρ́νω':'καθαίρω','ἔσθος':'ἐσθής','λύκων':'λύκος'})
MAN0={l.split('|')[0]:tuple(l.strip().split('|')[1:]) for l in open('/tmp/ch/man.tsv') if '|' in l}
MAN=dict(MAN0)
import os
for _p in ('/tmp/ku/man.tsv','/tmp/wh/man.tsv','/tmp/ro/man.tsv'):
  if os.path.exists(_p): MAN.update({l.split('|')[0]:tuple(l.strip().split('|')[1:]) for l in open(_p) if '|' in l})
def analyze(prev,f):
    if f in MAN: return f,MAN[f]
    for x in variants(f):
        if x in FW: return x,FW[x]
    for x in variants(f):
        if x in lex:
            b=big.get((prev,x))
            c=b if b and sum(b.values())>=2 else lex[x]
            return x,c.most_common(1)[0][0]
    return None,None
out={}; guessed={}; unk=collections.Counter(); tot=0
for k in T:
    out[k]=[]
    for n,title,secs in T[k]:
        P=[]
        for sn,txt,sp in secs:
            toks=[[sp,None,'punct']] if sp else [];prev=None
            for t in TOK.findall(txt):
                if re.match(r'[Ͱ-Ͽἀ-῿]',t):
                    tot+=1; x,an=analyze(prev,t)
                    if an is None:
                        g=AN.guess(t)
                        if g: an=g; x=t; guessed[t]=g
                        else: unk[t]+=1
                    if an and an[0] in LOWFIX: an=(LOWFIX[an[0]],an[1])
                    toks.append([t,an[0] if an else None,an[1] if an else None]); prev=x or t
                else: toks.append([t,None,'punct'])
            P.append([sn,toks])
        out[k].append([n,title,P])
json.dump(out,open('/tmp/ro/tagged.json','w'),ensure_ascii=False)
json.dump(guessed,open('/tmp/ro/guessed.json','w'),ensure_ascii=False)
print(tot,sum(unk.values()),len(unk),'guessed',len(guessed)); print(unk.most_common(400))
