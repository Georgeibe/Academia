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
# present-system forms of regular (uncontracted) ω-verbs
VL=set()
for k,c in A.items():
    for (l,pp) in c:
        if pp.startswith('глагол') and (l.endswith('ω') or l.endswith('ομαι')) and not re.search(r'[αεο]ω$|[αεο]ομαι$',plain(l)): VL.add(l)
try:
    for r in json.load(open('data/cherny-ru.json')).values():
        for v in r['voc']:
            l=v[2]
            if (l.endswith('ω') or l.endswith('ομαι')) and not re.search(r'[αεο]ω$|[αεο]ομαι$',plain(l)): VL.add(l)
except Exception: pass
PREF=['ἀπο','ἀπ','ἐκ','ἐξ','δια','δι','κατα','κατ','μετα','μετ','προ','συμ','συν','ἀνα','ἀν','ἐπι','ἐπ','παρα','παρ','περι','ὑπο','ὑπ','ὑπερ','εἰσ','ἐν','ἐμ','πρὸσ','προσ','ἀντι']
PREFP=sorted({plain(x) for x in PREF},key=len,reverse=True)
def augm(st):
    v={'α':'η','ε':'η','ο':'ω','ι':'ι','υ':'υ','η':'η','ω':'ω'}
    if st[:2] in ('αι','ᾳι'): return ['ῃ'+st[2:],'η'+st[2:]]
    if st[:2]=='οι': return ['ῳ'+st[2:],'ω'+st[2:]]
    if st[:2] in ('ευ','αυ'): return ['ηυ'+st[2:],'ευ'+st[2:]]
    if st[:2]=='ει': return ['ει'+st[2:],'η'+st[2:]]
    if st and st[0] in v: return [v[st[0]]+st[1:]]
    return ['ε'+st, 'ε'+st[0]+st if st[:1]=='ρ' else 'ε'+st]
VSTEM={}
for l in VL:
    pl=plain(l); dep=pl.endswith('ομαι'); st=pl[:-4] if dep else pl[:-1]
    pre=next((p for p in PREFP if st.startswith(p) and len(st)>len(p)+1),'')
    rest=st[len(pre):]
    VSTEM.setdefault(st,set()).add((l,dep,False))
    for a in augm(rest):
        pa=pre[:-1] if pre and pre[-1] in 'αιο' and pre not in ('περι','προ','ἀμφι') else pre
        if pre in ('ἐκ',): pa='ἐξ'
        if pre in ('συμ','συν'): pa='συν'
        if pre in ('ἐμ','ἐν'): pa='ἐν'
        VSTEM.setdefault(plain(pa)+a,set()).add((l,dep,True))
VA=[('ω','pres.act.ind.1sg'),('ω','pres.act.subj.1sg'),('εισ','pres.act.ind.2sg'),('ει','pres.act.ind.3sg'),('ομεν','pres.act.ind.1pl'),('ετε','pres.act.ind.2pl'),('ετε','pres.act.imp.2pl'),('ουσι','pres.act.ind.3pl'),('ουσιν','pres.act.ind.3pl'),
    ('ησ','pres.act.subj.2sg'),('η','pres.act.subj.3sg'),('ωμεν','pres.act.subj.1pl'),('ητε','pres.act.subj.2pl'),('ωσι','pres.act.subj.3pl'),('ωσιν','pres.act.subj.3pl'),
    ('οιμι','pres.act.opt.1sg'),('οισ','pres.act.opt.2sg'),('οι','pres.act.opt.3sg'),('οιμεν','pres.act.opt.1pl'),('οιτε','pres.act.opt.2pl'),('οιεν','pres.act.opt.3pl'),
    ('ε','pres.act.imp.2sg'),('ετω','pres.act.imp.3sg'),('οντων','pres.act.imp.3pl'),('ειν','INF.pres.act')]
VAI=[('ον','impf.act.ind.1sg'),('ον','impf.act.ind.3pl'),('εσ','impf.act.ind.2sg'),('ε','impf.act.ind.3sg'),('εν','impf.act.ind.3sg'),('ομεν','impf.act.ind.1pl'),('ετε','impf.act.ind.2pl')]
VM=[('ομαι','pres.mp.ind.1sg'),('η','pres.mp.ind.2sg'),('ει','pres.mp.ind.2sg'),('εται','pres.mp.ind.3sg'),('ομεθα','pres.mp.ind.1pl'),('εσθε','pres.mp.ind.2pl'),('ονται','pres.mp.ind.3pl'),
    ('ωμαι','pres.mp.subj.1sg'),('ηται','pres.mp.subj.3sg'),('ωμεθα','pres.mp.subj.1pl'),('ωνται','pres.mp.subj.3pl'),('οιτο','pres.mp.opt.3sg'),('οιντο','pres.mp.opt.3pl'),
    ('ου','pres.mp.imp.2sg'),('εσθω','pres.mp.imp.3sg'),('εσθαι','INF.pres.mp')]
VMI=[('ομην','impf.mp.ind.1sg'),('ου','impf.mp.ind.2sg'),('ετο','impf.mp.ind.3sg'),('ομεθα','impf.mp.ind.1pl'),('εσθε','impf.mp.ind.2pl'),('οντο','impf.mp.ind.3pl')]
PTC=[('ων','nom.sg.m'),('οντοσ','gen.sg.m'),('οντι','dat.sg.m'),('οντα','acc.sg.m'),('οντεσ','nom.pl.m'),('οντων','gen.pl.m'),('ουσι','dat.pl.m'),('ουσιν','dat.pl.m'),('οντασ','acc.pl.m'),('ουσα','nom.sg.f'),('ουσησ','gen.sg.f'),('ουσαν','acc.sg.f'),('ουσαι','nom.pl.f'),('ον','nom.sg.n')]
PTM=[('ομενοσ','nom.sg.m'),('ομενου','gen.sg.m'),('ομενω','dat.sg.m'),('ομενον','acc.sg.m'),('ομενοι','nom.pl.m'),('ομενων','gen.pl.m'),('ομενοισ','dat.pl.m'),('ομενουσ','acc.pl.m'),('ομενη','nom.sg.f'),('ομενην','acc.sg.f'),('ομεναι','nom.pl.f')]
def vexp(code,dep):
    if dep: code=code.replace('.mp.','.mid.') if False else code
    if code.startswith('INF.'): t,v=code[4:].split('.'); return expand(f'inf.{t}.{v}')
    return expand('v.'+code)
VC2={}
for k,c in A.items():
    for (l,pp) in c:
        if pp.startswith('глагол'):
            m=re.search(r'([αεο])(ω|ομαι)$',plain(l))
            if m: VC2[l]=m.group(1)
try:
    for r in json.load(open('data/cherny-ru.json')).values():
        for v in r['voc']:
            m=re.search(r'([αεο])(ω|ομαι)$',plain(v[2]))
            if m: VC2[v[2]]=m.group(1)
except Exception: pass
CT={'α':dict(act=[('ω','pres.act.ind.1sg'),('ασ','pres.act.ind.2sg'),('α','pres.act.ind.3sg'),('ωμεν','pres.act.ind.1pl'),('ατε','pres.act.ind.2pl'),('ατε','pres.act.imp.2pl'),('ωσι','pres.act.ind.3pl'),('ωσιν','pres.act.ind.3pl'),('α','pres.act.imp.2sg'),('ατω','pres.act.imp.3sg'),('ωντων','pres.act.imp.3pl'),('αν','INF.pres.act'),('ωμεν','pres.act.subj.1pl')],
               ia=[('ων','impf.act.ind.1sg'),('ων','impf.act.ind.3pl'),('ασ','impf.act.ind.2sg'),('α','impf.act.ind.3sg'),('ωμεν','impf.act.ind.1pl'),('ατε','impf.act.ind.2pl')],
               mid=[('ωμαι','pres.mp.ind.1sg'),('αται','pres.mp.ind.3sg'),('ωμεθα','pres.mp.ind.1pl'),('ασθε','pres.mp.ind.2pl'),('ωνται','pres.mp.ind.3pl'),('ασθαι','INF.pres.mp'),('ω','pres.mp.imp.2sg')],
               im=[('ωμην','impf.mp.ind.1sg'),('ατο','impf.mp.ind.3sg'),('ωμεθα','impf.mp.ind.1pl'),('ασθε','impf.mp.ind.2pl'),('ωντο','impf.mp.ind.3pl')],
               pa='ων ωντοσ ωντι ωντα ωντεσ ωντων ωσι ωντασ ωσα ωσησ ωσαν ωσαι ων'.split(),pm='ωμεν'),
    'ε':dict(act=[('ω','pres.act.ind.1sg'),('εισ','pres.act.ind.2sg'),('ει','pres.act.ind.3sg'),('ουμεν','pres.act.ind.1pl'),('ειτε','pres.act.ind.2pl'),('ειτε','pres.act.imp.2pl'),('ουσι','pres.act.ind.3pl'),('ουσιν','pres.act.ind.3pl'),('ει','pres.act.imp.2sg'),('ειτω','pres.act.imp.3sg'),('ουντων','pres.act.imp.3pl'),('ειν','INF.pres.act'),('ωμεν','pres.act.subj.1pl'),('η','pres.act.subj.3sg'),('οιησ','pres.act.opt.2sg'),('οιη','pres.act.opt.3sg'),('οιμι','pres.act.opt.1sg')],
               ia=[('ουν','impf.act.ind.1sg'),('ουν','impf.act.ind.3pl'),('εισ','impf.act.ind.2sg'),('ει','impf.act.ind.3sg'),('ουμεν','impf.act.ind.1pl'),('ειτε','impf.act.ind.2pl')],
               mid=[('ουμαι','pres.mp.ind.1sg'),('ειται','pres.mp.ind.3sg'),('ουμεθα','pres.mp.ind.1pl'),('εισθε','pres.mp.ind.2pl'),('ουνται','pres.mp.ind.3pl'),('εισθαι','INF.pres.mp'),('ου','pres.mp.imp.2sg'),('ωμεθα','pres.mp.subj.1pl')],
               im=[('ουμην','impf.mp.ind.1sg'),('ειτο','impf.mp.ind.3sg'),('ουμεθα','impf.mp.ind.1pl'),('εισθε','impf.mp.ind.2pl'),('ουντο','impf.mp.ind.3pl')],
               pa='ων ουντοσ ουντι ουντα ουντεσ ουντων ουσι ουντασ ουσα ουσησ ουσαν ουσαι ουν'.split(),pm='ουμεν'),
    'ο':dict(act=[('ω','pres.act.ind.1sg'),('οισ','pres.act.ind.2sg'),('οι','pres.act.ind.3sg'),('ουμεν','pres.act.ind.1pl'),('ουτε','pres.act.ind.2pl'),('ουτε','pres.act.imp.2pl'),('ουσι','pres.act.ind.3pl'),('ουσιν','pres.act.ind.3pl'),('ου','pres.act.imp.2sg'),('ουτω','pres.act.imp.3sg'),('ουν','INF.pres.act')],
               ia=[('ουν','impf.act.ind.1sg'),('ουν','impf.act.ind.3pl'),('ουσ','impf.act.ind.2sg'),('ου','impf.act.ind.3sg'),('ουμεν','impf.act.ind.1pl'),('ουτε','impf.act.ind.2pl')],
               mid=[('ουμαι','pres.mp.ind.1sg'),('ουται','pres.mp.ind.3sg'),('ουμεθα','pres.mp.ind.1pl'),('ουσθε','pres.mp.ind.2pl'),('ουνται','pres.mp.ind.3pl'),('ουσθαι','INF.pres.mp')],
               im=[('ουμην','impf.mp.ind.1sg'),('ουτο','impf.mp.ind.3sg'),('ουμεθα','impf.mp.ind.1pl'),('ουσθε','impf.mp.ind.2pl'),('ουντο','impf.mp.ind.3pl')],
               pa='ων ουντοσ ουντι ουντα ουντεσ ουντων ουσι ουντασ ουσα ουσησ ουσαν ουσαι ουν'.split(),pm='ουμεν')}
PCODES='nom.sg.m gen.sg.m dat.sg.m acc.sg.m nom.pl.m gen.pl.m dat.pl.m acc.pl.m nom.sg.f gen.sg.f acc.sg.f nom.pl.f nom.sg.n'.split()
MEND=[('οσ','nom.sg.m'),('ου','gen.sg.m'),('ω','dat.sg.m'),('ον','acc.sg.m'),('οι','nom.pl.m'),('ων','gen.pl.m'),('οισ','dat.pl.m'),('ουσ','acc.pl.m'),('η','nom.sg.f'),('ην','acc.sg.f'),('αι','nom.pl.f')]
CSTEMV={}
for l,cls in VC2.items():
    pl=plain(l); dep=pl.endswith('ομαι'); st=pl[:-5] if dep else pl[:-2]
    pre=next((p for p in PREFP if st.startswith(p) and len(st)>len(p)+1),'')
    rest=st[len(pre):]
    CSTEMV.setdefault(st,set()).add((l,cls,dep,False))
    for a in augm(rest):
        pa=pre[:-1] if pre and pre[-1] in 'αιο' and pre not in ('περι','προ') else pre
        if pre in ('συμ','συν'): pa='συν'
        CSTEMV.setdefault(pa+a,set()).add((l,cls,dep,True))
def guess_contract(w):
    pw=plain(w).replace('ς','σ'); out=[]
    for st,ls in CSTEMV.items():
        if not pw.startswith(st): continue
        end=pw[len(st):]
        for (l,cls,dep,aug) in ls:
            T=CT[cls]
            tabs=(T['im'] if dep else T['ia']+T['im']) if aug else (T['mid'] if dep else T['act']+T['mid'])
            for e,code in tabs:
                if end==e: out.append((l,vexp(code,dep)))
            if not aug:
                if not dep:
                    for e,c in zip(T['pa'],PCODES):
                        if end==e: out.append((l,expand(f'ptc.pres.act.{c}')))
                for e,c in MEND:
                    if end==T['pm']+e: out.append((l,expand(f'ptc.pres.mp.{c}')))
    return out
def sstems(pst,cls=None):
    if cls=='α': return [pst+'ησ',pst+'ασ']
    if cls=='ε': return [pst+'ησ',pst+'εσ']
    if cls=='ο': return [pst+'ωσ']
    if pst.endswith('πτ'): return [pst[:-2]+'ψ']
    if pst.endswith('ττ') or pst.endswith('σσ'): return [pst[:-2]+'ξ']
    if pst[-1:] in 'πβφ': return [pst[:-1]+'ψ']
    if pst[-1:] in 'κγχ': return [pst[:-1]+'ξ']
    if pst.endswith('ζ'): return [pst[:-1]+'σ',pst[:-1]+'ξ']
    if pst[-1:] in 'τδθ': return [pst[:-1]+'σ']
    if pst[-1:] in 'λρμν': return []
    return [pst+'σ']
FA=[(e,c.replace('pres.','fut.')) for e,c in VA if '.subj.' not in c and '.imp.' not in c]
FM=[(e,c.replace('pres.mp','fut.mid')) for e,c in VM if '.subj.' not in c and '.imp.' not in c]
AA=[('α','aor.act.ind.1sg'),('ασ','aor.act.ind.2sg'),('ε','aor.act.ind.3sg'),('εν','aor.act.ind.3sg'),('αμεν','aor.act.ind.1pl'),('ατε','aor.act.ind.2pl'),('αν','aor.act.ind.3pl')]
AAn=[('αι','INF.aor.act'),('ον','aor.act.imp.2sg'),('ατω','aor.act.imp.3sg'),('ατε','aor.act.imp.2pl'),('ω','aor.act.subj.1sg'),('ησ','aor.act.subj.2sg'),('η','aor.act.subj.3sg'),('ωμεν','aor.act.subj.1pl'),('ωσι','aor.act.subj.3pl'),('ωσιν','aor.act.subj.3pl'),('αιμι','aor.act.opt.1sg'),('αισ','aor.act.opt.2sg'),('αι','aor.act.opt.3sg'),('ειε','aor.act.opt.3sg'),('ειεν','aor.act.opt.3sg'),('αιεν','aor.act.opt.3pl'),('ειαν','aor.act.opt.3pl')]
AM=[('αμην','aor.mid.ind.1sg'),('ω','aor.mid.ind.2sg'),('ατο','aor.mid.ind.3sg'),('αμεθα','aor.mid.ind.1pl'),('ασθε','aor.mid.ind.2pl'),('αντο','aor.mid.ind.3pl')]
AMn=[('ασθαι','INF.aor.mid'),('αι','aor.mid.imp.2sg'),('ωμαι','aor.mid.subj.1sg'),('ηται','aor.mid.subj.3sg'),('ωμεθα','aor.mid.subj.1pl'),('αιτο','aor.mid.opt.3sg'),('αιντο','aor.mid.opt.3pl')]
APT=[('ασ','nom.sg.m'),('αντοσ','gen.sg.m'),('αντι','dat.sg.m'),('αντα','acc.sg.m'),('αντεσ','nom.pl.m'),('αντων','gen.pl.m'),('ασι','dat.pl.m'),('ασιν','dat.pl.m'),('αντασ','acc.pl.m'),('ασα','nom.sg.f'),('ασησ','gen.sg.f'),('ασαν','acc.sg.f'),('ασαι','nom.pl.f'),('αν','nom.sg.n')]
FS={}
for l in set(VL)|set(VC2):
    pl=plain(l); dep=pl.endswith('ομαι'); cls=VC2.get(l)
    st=pl[:-5 if cls else -4] if dep else pl[:-2 if cls else -1]
    pre=next((p for p in PREFP if st.startswith(p) and len(st)>len(p)+1),'')
    rest=st[len(pre):]
    for ss in sstems(rest,cls):
        FS.setdefault(pre+ss,set()).add((l,dep,'f'))
        pa=pre[:-1] if pre and pre[-1] in 'αιο' and pre not in ('περι','προ') else pre
        if pre in ('ἐκ',): pa='ἐξ'
        if pre in ('συμ','συν'): pa='συν'
        for a in augm(ss): FS.setdefault(pa+a,set()).add((l,dep,'a'))
        FS.setdefault(pre+ss,set()).add((l,dep,'an'))
def guess_fa(w):
    pw=plain(w).replace('ς','σ'); out=[]
    for st,ls in FS.items():
        if not pw.startswith(st): continue
        end=pw[len(st):]
        for (l,dep,kind) in ls:
            if kind=='f':
                tabs=FM if dep else FA+FM
                ptc=[] if dep else [(e,f'ptc.fut.act.{c}') for e,c in PTC]
                ptc+= [(e,f'ptc.fut.mid.{c}') for e,c in PTM]
            elif kind=='a': tabs=AM if dep else AA+AM; ptc=[]
            else:
                tabs=AMn if dep else AAn+AMn
                ptc=([] if dep else [(e,f'ptc.aor.act.{c}') for e,c in APT])+[('α'+e[1:],f'ptc.aor.mid.{c}') for e,c in PTM]
            for e,code in tabs:
                if end==e: out.append((l,vexp(code,dep)))
            for e,code in ptc:
                if end==e: out.append((l,expand(code)))
    return out
def guess_verb(w):
    pw=plain(w).replace('ς','σ'); out=[]
    for st,ls in VSTEM.items():
        if not pw.startswith(st): continue
        end=pw[len(st):]
        for (l,dep,aug) in ls:
            tabs=(VMI if dep else VAI+VMI) if aug else (VM if dep else VA+VM)
            for e,code in tabs:
                if end==e: out.append((l,vexp(code,dep)))
            if not aug:
                for e,c in ([] if dep else PTC):
                    if end==e: out.append((l,expand(f'ptc.pres.act.{c}')))
                for e,c in PTM:
                    if end==e: out.append((l,expand(f'ptc.pres.mp.{c}')))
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
                else: cands=guess_adj(lw) or guess_cmp(lw) or guess_verb(lw) or guess_contract(lw) or guess_fa(lw)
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
