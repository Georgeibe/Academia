import json,sys,collections,difflib,os,re
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from gen import *
import gzip
_att='/tmp/vb/att.json' if os.path.exists('/tmp/vb/att.json') else os.path.join(os.path.dirname(os.path.abspath(__file__)),'att.json.gz')
A=json.load(gzip.open(_att,'rt',encoding='utf8') if _att.endswith('.gz') else open(_att))
L=json.load(open(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/data/lexicon.json'))['h']
VS={bare(h[0]) for h in L if h[2]=='verb'}|{bare(k) for k in A}
G=[]
for t,moods,voices in [('p','isom','am'),('i','i','am'),('f','io','amp'),('a','isom','amp'),('r','i','am'),('l','i','am')]:
    for v in voices:
        for m in moods: G.append(t+m+v)
        if t in 'pfar': G.append(t+'n'+v); G.append(t+'p'+v)
OK_END={'1s':('ω','ν','α','μαι','μην','μι','η'),'2s':('ς','ου','ῃ','ει','ω','αι','ε','ι','σο','θι','σαι','θα','α','η'),
 '3s':('ι','ε','εν','η','ο','αι','ται','τω','σθω','τι','α','ω','ῃ','ει','ου'),'1p':('μεν','μεθα'),'2p':('τε','σθε'),
 '3p':('σι','σιν','ν','ντο','νται','σαν','ντων','σθων','εν','ντι')}
def att_cell(v,key,pn=None,gc=('m','n')):
    t,m,vo=key[0],key[1],key[2]
    vos={'a':'a','m':'mp' if t in 'pirl' else 'm','p':'p' if t in 'af' else 'mp'}[vo]
    r=collections.Counter()
    for tag,c in v.att.items():
        if tag[3]!=t or tag[4]!=m or tag[5] not in vos: continue
        if m=='p':
            if not (tag[2]=='s' and tag[6]==gc[0] and tag[7]==gc[1]): continue
        elif m!='n':
            if tag[1]+tag[2]!=pn: continue
        r.update(c)
    return r
def other_tense(v,form,t):
    n=0
    for tag,c in v.att.items():
        if tag[3]!=t and form in c: n=max(n,c[form])
    return n
def other_present(gen,top):
    """top belongs to another present stem than the table: ἀποκτείνυμεν (ἀποκτείνυμι) is no form of ἀποκτείνω. GLAUx counts both under one lemma.
    By-forms have a table of their own (byforms.tsv)."""
    ny=lambda w: bool(re.search('νυ(μι|ς|σι|σιν|μεν|τε|ασι|ασιν|ν|σαν|ναι|τω|ντων)?$',bare(w)))
    return ny(top) and not ny(gen)
def choose(v,key,gen,pn=None,gc=('m','n'),tg=False):
    a=att_cell(v,key,pn,gc)
    if gen:
        if a.get(gen,0) or a.get(gen+'ν',0): return gen,'a'
        if a:
            top,n=a.most_common(1)[0]
            r=difflib.SequenceMatcher(None,bare(top),bare(gen)).ratio()
            same=plain(top)[:2]==plain(gen)[:2] or (key[1]=='i' and key[0] in 'ial' and r>=0.75)
            if same and not (key[0] in 'pi' and other_present(gen,top)) and ((n>=2 and r>=0.6 and other_tense(v,top,key[0])<n) or n>=20): return top,'a'
        return gen,'g'
    if not a: return None,None
    top,n=a.most_common(1)[0]
    if other_tense(v,top,key[0])>n: return None,None
    if n>=2: return top,'a'
    if tg or other_tense(v,top,key[0]): return None,None
    s=strip(top)
    if pn and not s.endswith(OK_END[pn]): return None,None
    return top,'a'
from wseeds import seeds as wseeds
WS=json.load(open(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/data/weisman.json'))
OUT={}; st=collections.Counter()
for h in L:
    if h[2]!='verb': continue
    lem=h[0]
    v=Verb(lem,A.get(lem,{}),VS,wseeds(lem,WS.get(lem,''))); o=v.build(); o.pop('_err',None)
    res={}
    dep=strip(lem).endswith('μαι')
    # a verb in -μαι has active forms only in the tenses the corpus attests in the active (ἦλθον, ἐλήλυθα, γέγονα),
    # never in the present system
    dep_act={tag[3] for tag,c in v.att.items() if tag[5]=='a' and tag[3] in 'farl' and sum(c.values())>=2}
    for g in G:
        t,m,vo=g
        if dep and vo=='a' and t not in dep_act: continue
        tg=any(k[0]==t for k in o)
        if m=='n':
            f,s=choose(v,g,o.get(g),tg=tg)
            if f: res[g]=('*' if s=='g' else '')+f
        elif m=='p':
            gen=o.get(g); parts=gen.split(', ') if gen else [None,None,None]
            out=[];stt=[]
            for gc,gf in zip((('m','n'),('f','n'),('n','n')),parts):
                f,s=choose(v,g,gf,gc=gc,tg=tg)
                out.append(f or ''); stt.append(s or '')
            if out[0]:
                res[g]=','.join(('*' if s=='g' else '')+f if f else '' for f,s in zip(out,stt))
        else:
            fs=[];ss=[]
            for pn in PN:
                if m=='m' and pn in ('1s','1p'): fs.append('');ss.append(''); continue
                f,s=choose(v,g,o.get(g+pn),pn=pn,tg=tg)
                fs.append(f or ''); ss.append(s or '')
            if any(fs):
                res[g]='|'.join(('*' if s=='g' else '')+f for f,s in zip(fs,ss))
    if dep:   # a deponent's active tense with few attested forms (impersonal μετεμέλησε, περιγέγονε): no generated forms
        for t in dep_act:
            ks=[g for g in res if g[0]==t and g[2]=='a']
            cells=sum(1 for g in ks for x in re.split('[|,]',res[g]) if x and not x.startswith('*'))
            personal=any(x and not x.startswith('*') and i!=2 for g in ks if g[1] in 'isom' for i,x in enumerate(res[g].split('|')))
            if cells>=3 and personal: continue   # only 3rd singular attested: an impersonal use, nothing generated
            for g in ks:
                sep=',' if g[1]=='p' else '|'
                val=sep.join('' if x.startswith('*') else x for x in res[g].split(sep))
                if val.replace(sep,''): res[g]=val
                else: del res[g]
    if res:
        OUT[lem]=res; st['verbs']+=1
        for x in res.values():
            for y in x.split('|'):
                for z in y.split(','):
                    if z: st['g' if z.startswith('*') else 'a']+=1
print(st)
OUTF=sys.argv[1] if len(sys.argv)>1 else '/tmp/vb/verbs.json'
json.dump(OUT,open(OUTF,'w'),ensure_ascii=False)
print(OUTF, os.path.getsize(OUTF))
