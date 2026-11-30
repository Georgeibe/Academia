"""Hand-made Greek keys to Cherny's Russian exercises (tools/cherny/ru_keys/*.txt) -> tools/cherny/ru_keys.json.
Key file format:  'L<lesson>' line, then '<n> <Greek sentence>'; [word] = optional word.
Each word gets lemma and parse from the site's texts (most frequent analysis of that form);
tools/cherny/ru_lex.tsv (form|lemma|parse) adds or overrides analyses. Unknown forms are reported."""
import json,glob,re,os,collections,unicodedata as ud
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def ac(s): return ud.normalize('NFC',ud.normalize('NFD',s).replace('̀','́'))
def one_acc(w):   # σφαῖρά -> σφαῖρα (accent added by a following enclitic)
    d=ud.normalize('NFD',w); idx=[i for i,c in enumerate(d) if c in '́͂']
    if len(idx)>1 and d[idx[-1]]=='́': d=d[:idx[-1]]+d[idx[-1]+1:]
    return ud.normalize('NFC',d)
ELI={'ἀλλ':'ἀλλά','δ':'δέ','ἐπ':'ἐπί','ἐφ':'ἐπί','ἀπ':'ἀπό','ἀφ':'ἀπό','κατ':'κατά','καθ':'κατά','μετ':'μετά','μεθ':'μετά','παρ':'παρά','ὑπ':'ὑπό','ὑφ':'ὑπό','δι':'διά','ἀντ':'ἀντί','ἀνθ':'ἀντί','ἐπειτ':'ἔπειτα','οὐδ':'οὐδέ','μηδ':'μηδέ','τ':'τε','γ':'γε','ταῦτ':'ταῦτα','τοῦτ':'τοῦτο'}
A=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob('data/*.json')):
    try: d=json.load(open(f))
    except Exception: continue
    if not isinstance(d,dict) or 'W' not in d or 'P' not in d: continue
    for w in d['W']:
        x=w[0]; L=d['L'][w[1]][0].rstrip('²')
        if not x: continue
        if x[0].isupper() and not L[:1].isupper(): x=x[0].lower()+x[1:]
        A[ac(x.strip('’'))][(L,d['P'][w[2]][1])]+=1
NOUN={}
for l,v in json.load(open('data/nouns.json')).items():
    cs=['им. п. ед. ч.','род. п. ед. ч.','дат. п. ед. ч.','вин. п. ед. ч.','зват. п. ед. ч.','им. п. мн. ч.','род. п. мн. ч.','дат. п. мн. ч.','вин. п. мн. ч.','зват. п. мн. ч.']
    g={'m':'муж. р.','f':'жен. р.','n':'ср. р.'}.get(v[2],'')
    for i,x in enumerate((v[3] or '').split('|')):
        if x: NOUN.setdefault(ac(x),(l,f'существительное: {cs[i]} {g}'.strip()))
TN={'pres':('настоящее время','настоящего времени'),'impf':('имперфект',''),'fut':('будущее время','будущего времени'),'aor':('аорист','аориста'),'perf':('перфект','перфекта'),'plpf':('плюсквамперфект','')}
VC={'act':('действительный залог','действ.'),'mid':('средний залог','сред.'),'pass':('страдательный залог','страд.'),'mp':('средне-страдательный залог','средне-страд.')}
MD={'ind':'изъявительное наклонение','subj':'сослагательное наклонение (конъюнктив)','opt':'желательное наклонение (оптатив)','imp':'повелительное наклонение'}
CS={'nom':'им. п.','gen':'род. п.','dat':'дат. п.','acc':'вин. п.','voc':'зват. п.'}
NM={'sg':'ед. ч.','pl':'мн. ч.','du':'дв. ч.'}; GN={'m':'муж. р.','f':'жен. р.','n':'ср. р.'}
PR={'n':'существительное','a':'прилагательное','art':'артикль','pd':'указательное местоимение','pp':'личное местоимение','pr':'относительное местоимение','pi':'неопределённое местоимение','pq':'вопросительное местоимение','num':'числительное'}
def _cng(c,n,g=''): return ' '.join(x for x in (CS[c],NM[n],GN.get(g,'')) if x)
def expand(code):
    c=code.split('.')
    if c[0]=='v': pn=c[4]; return f"глагол: {TN[c[1]][0]}, {VC[c[2]][0]}, {MD[c[3]]}, {pn[0]}-е лицо {NM[pn[1:]]}"
    if c[0]=='inf': return f"глагол: инфинитив {TN[c[1]][1]} {VC[c[2]][1]} залога"
    if c[0]=='ptc': return f"глагол: причастие {TN[c[1]][1]} {VC[c[2]][1]} залога, {_cng(c[3],c[4],c[5])}"
    if c[0] in PR:
        r=f"{PR[c[0]]}: {_cng(c[1],c[2],c[3] if len(c)>3 else '')}"
        if len(c)>4: r+={'comp':' (сравнительная степень)','sup':' (превосходная степень)'}[c[4]]
        return r
    return code
LEX={}
if os.path.exists('tools/cherny/ru_lex.tsv'):
    for line in open('tools/cherny/ru_lex.tsv',encoding='utf8'):
        if line.strip() and not line.startswith('#'):
            f,l,p=line.rstrip('\n').split('|'); LEX[ac(f)]=(l,expand(p))
# regular adjectives in -ος (vocabulary lemmas): guess the analyses of a form
def plain(x): return ''.join(c for c in ud.normalize('NFD',x) if not ud.combining(c)).lower()
ADJ=set()
try:
    for r in json.load(open('data/cherny-ru.json')).values():
        for v in r['voc']:
            if v[2].endswith('ος') or v[2].endswith('ός'): ADJ.add(v[2])
except Exception: pass
for k,c in A.items():
    for (l,pp) in c:
        if pp.startswith('прилагательное') and (l.endswith('ος') or l.endswith('ός')): ADJ.add(l)
ADJS={}
for l in ADJ: ADJS.setdefault(plain(l)[:-2].replace('ς','σ'),set()).add(l)
END=[('ος','nom.sg.m'),('ου','gen.sg.m'),('ω','dat.sg.m'),('ον','acc.sg.m'),('ον','nom.sg.n'),('ον','acc.sg.n'),('ε','voc.sg.m'),('οι','nom.pl.m'),('ων','gen.pl.m'),('οις','dat.pl.m'),('ους','acc.pl.m'),('α','nom.pl.n'),('α','acc.pl.n'),
     ('η','nom.sg.f'),('α','nom.sg.f'),('ης','gen.sg.f'),('ας','gen.sg.f'),('η','dat.sg.f'),('α','dat.sg.f'),('ην','acc.sg.f'),('αν','acc.sg.f'),('αι','nom.pl.f'),('ων','gen.pl.f'),('αις','dat.pl.f'),('ας','acc.pl.f'),('ος','nom.sg.f'),('ου','gen.sg.f'),('ω','dat.sg.f'),('ον','acc.sg.f'),('οι','nom.pl.f'),('οις','dat.pl.f'),('ους','acc.pl.f')]
ADJ3=set(ADJ)
try:
    for r in json.load(open('data/cherny-ru.json')).values():
        for v in r['voc']: ADJ3.add(v[2])
except Exception: pass
for k,c in A.items():
    for (l,pp) in c:
        if pp.startswith('прилагательное'): ADJ3.add(l)
CSTEM={}
for l in ADJ3:
    pl=plain(l)
    for suf,rep in (('ος',''),('ης',''),('ων','ον'),('υς',''),('ους',''),('ας','αν')):
        if pl.endswith(suf): CSTEM.setdefault(pl[:-len(suf)]+rep,set()).add(l)
CEND=[(e,c) for e,c in END]
def guess_cmp(w):
    pw=plain(w).replace('ς','σ'); out=[]
    m=re.match(r'^(.*?)(τερ|τατ)(.*)$',pw)
    if not m: return out
    pre,deg,end=m.groups()
    stems=[pre]+[pre[:-k] for k in (1,2,3) if len(pre)>k]
    lems=set()
    for st in stems:
        if len(st)>=2 and CSTEM.get(st): lems=CSTEM[st]; break
    for e,code in CEND:
        if end==e.replace('ς','σ'):
            for l in lems: out.append((l,expand('a.'+code+('.comp' if deg=='τερ' else '.sup'))))
    return out
def guess_adj(w):
    pw=plain(w).replace('ς','σ'); out=[]
    for e,code in END:
        e2=e.replace('ς','σ')
        if pw.endswith(e2):
            for l in ADJS.get(pw[:-len(e2)],set()):
                out.append((l,expand('a.'+code)))
    return out
out={}; unknown=collections.Counter(); amb=[]
for fn in sorted(glob.glob('tools/cherny/ru_keys/*.txt')):
    les=None
    for line in open(fn,encoding='utf8'):
        line=line.strip()
        if not line: continue
        m=re.match(r'^L(\d+)$',line)
        if m: les=m.group(1); out[les]={'gr':[],'tg':[]}; continue
        n,g=line.split(' ',1); n=int(n)
        while len(out[les]['gr'])<n-1: out[les]['gr'].append(''); out[les]['tg'].append([])
        out[les]['gr'].append(re.sub(r'\{[^}]*\}','',re.sub(r'\[([^\]]+)\]',r'(\1)',g)))
        toks=re.findall(r"\[?[^\s\[\]]+\]?",g); T=[]
        for tok in toks:
            opt=tok.startswith('['); code=None
            m2=re.search(r'\{([^}]+)\}',tok)
            if m2: code=m2.group(1); tok=tok.replace(m2.group(0),'')
            w=tok.strip('[]').strip('.,;·:!?«»"—')
            if not w or not re.search(r'[Ͱ-Ͽἀ-῿]',w): continue
            if w.endswith('’') or w.endswith("'"):
                b2=w.rstrip("’'"); w=ELI.get(b2[0].lower()+b2[1:],b2)
            w=one_acc(ac(w)); lw=w[0].lower()+w[1:]
            a=LEX.get(lw) or LEX.get(w); cands=[]
            if code: lem=(a or (A.get(lw) or A.get(w) or collections.Counter({(lw,''):1})).most_common(1)[0][0])[0] if not a else a[0]; cands=[(lem,expand(code))]
            elif a: cands=[a]
            else:
                c=A.get(lw) or A.get(w)
                if c:
                    top=c.most_common(1)[0][0]; cands=[top]+[k for k,_ in c.most_common() if k[0]==top[0] and k!=top]
                elif NOUN.get(lw) or NOUN.get(w): cands=[NOUN.get(lw) or NOUN.get(w)]
                else: cands=guess_adj(lw) or guess_cmp(lw)
            if not cands: unknown[(les,lw)]+=1; cands=[('?','?')]
            T.append({'w':w,'lw':lw,'opt':opt,'c':cands,'pick':cands[0],'fixed':bool(code)})
        def cn(x):
            m3=re.search(r'(им|род|дат|вин|зват)\. п\. (ед|мн|дв)\. ч\.',x); return m3.group(0) if m3 else None
        def cng(x):
            m3=re.search(r'(им|род|дат|вин|зват)\. п\. (ед|мн|дв)\. ч\.( (муж|жен|ср)\. р\.)?',x); return m3.group(0) if m3 else None
        nominal=lambda t: t['pick'][1].split(':')[0] in ('существительное','прилагательное','указательное местоимение') 
        for i,t in enumerate(T):     # nouns/adjectives: agree with a preceding article (case+number)
            if t['fixed'] or len(t['c'])<2 or not nominal(t): continue
            if i and T[i-1]['lw']=='ὦ':
                v=[k for k in t['c'] if 'зват' in k[1]]
                if v: t['pick']=v[0]; continue
            arts=[k for u in T[max(0,i-4):i][::-1] if u['pick'][1].startswith('артикль') for k in u['c']]
            for k2 in arts:
                m=[k for k in t['c'] if cn(k[1]) and cn(k[1])==cn(k2[1])]
                if m: t['pick']=m[0]; break
        for i,t in enumerate(T):     # articles: agree with the following noun (case+number+gender)
            if t['fixed'] or len(t['c'])<2 or not t['pick'][1].startswith('артикль'): continue
            for u in T[i+1:i+6]:
                if u['pick'][1].split(':')[0] in ('существительное','прилагательное'):
                    m=[k for k in t['c'] if cng(k[1])==cng(u['pick'][1])] or [k for k in t['c'] if cn(k[1])==cn(u['pick'][1])]
                    if m: t['pick']=m[0]; break
        tg=[]
        for i,t in enumerate(T):
            a=t['pick']; p=a[1]
            if len(t['c'])>1 and not t['fixed'] and not p.startswith('артикль'):
                voc=i and T[i-1]['lw']=='ὦ'
                c=[k for k in t['c'] if (voc or 'зват' not in k[1]) and k[1]!='наречие']
                if a in c:
                    same=[k for k in c if k[1].split(':')[0]==p.split(':')[0]]
                    keys={(cn(k[1]),('наклонение' in k[1] and k[1].split(', ')[2]),('причастие' in k[1])) for k in same}
                    if len(keys)>1 and not (cn(p) and any(cn(p)==cn(u['pick'][1]) for u in T[max(0,i-4):i] if u['pick'][1].startswith('артикль'))):
                        seen=[];
                        for k in [a]+[k for k in same if k!=a]:
                            if k[1] not in seen: seen.append(k[1])
                        p=' или '.join([seen[0]]+[x.split(': ',1)[1] if ': ' in x else x for x in seen[1:]])
                        amb.append((les,n,t['lw'],p,[]))
            f=t['lw'] if not a[0][:1].isupper() else t['w']
            tg.append([f,a[0],p]+([1] if t['opt'] else []))
        out[les]['tg'].append(tg)
json.dump(out,open('tools/cherny/ru_keys.json','w'),ensure_ascii=False,indent=0)
print('lessons',len(out),'sentences',sum(len(v['gr']) for v in out.values()))
for (l,w),c in sorted(unknown.items(),key=lambda x:int(x[0][0])): print('UNKNOWN',l,w)

for a in amb: print('AMB',a[0],a[1],a[2],'->',a[3][:60],'| alt:',[x[:45] for x in a[4]][:3])
