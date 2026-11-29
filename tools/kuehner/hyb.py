import re,json,collections,difflib,unicodedata as ud
exec(open('/tmp/ku/g_extract.py').read().split('res=[];stats')[0].split('# 1. Google text blocks')[0])
exec(open('/tmp/ku/g_extract.py').read().split('def restore')[1].join(['def restore','']) if False else 'def restore'+open('/tmp/ku/g_extract.py').read().split('def restore')[1].split('res=[];stats')[0])
G=GW
LM=str.maketrans({'o':'ο','v':'ν','u':'υ','a':'α','i':'ι','e':'ε','p':'ρ','x':'χ','k':'κ','t':'τ','n':'η','w':'ω','A':'Α','B':'Β','E':'Ε','H':'Η','I':'Ι','K':'Κ','M':'Μ','N':'Ν','O':'Ο','P':'Ρ','T':'Τ','X':'Χ','Y':'Υ','Z':'Ζ'})
def gtokens(p):
    t=open(f'/tmp/ku/gtxt/{p}.txt',encoding='utf8').read()
    t=re.sub(r'[Ͱ-Ͽἀ-῿A-Za-z]+',lambda m:m.group(0).translate(LM) if re.search(G,m.group(0)) else m.group(0),t)
    t=re.sub(r'(\w)[-‐]\s*\n\s*(\w)',r'\1\2',t)
    return re.findall(r"[Ͱ-Ͽἀ-῿]+",t)
GT={p:gtokens(p) for p in range(1,139)}
def known(f):
    lo=f[0].lower()+f[1:]
    return any(x in freq for x in (f,lo,N(ud.normalize('NFD',f).replace('̀','́')),N(ud.normalize('NFD',lo).replace('̀','́'))))
ENG=set('the of and to in is a be by or as from with not for his her their this that are was w gen dat acc pl sing see body knee milk wonder ear nose dolphin giant tooth black all every song month nectar also'.split())
blocks=[];cur=None
for p in range(1,139):
    raw=open(f'/tmp/ku/img/p-{p:03d}.txt',encoding='utf8').read().replace('᾽','’').replace('ʼ','’')
    for br,mark in (('᾿','̓'),('῾','̔')):
        raw=re.sub(br+'\s?([ΑΕΗΙΟΥΩ])',lambda m:N(m.group(1)+mark),raw)
    for l in raw.split('\n'):
        s=l.strip()
        if re.search(r'Translate\s+into\s+English',s): cur={'page':p,'lines':[]}; blocks.append(cur); continue
        if re.search(r'Translate\s+into\s+Greek',s) or 'Words to be' in s: cur=None; continue
        if cur is None or not s: continue
        if 'DELECTUS' in s or re.match(r'^[A-Z][A-Z ,.;:\'’-]{8,}\s*\d*$',s): continue
        words=re.findall(r'[A-Za-z]+',s)
        if sum(w.lower() in ENG for w in words)>=2: continue
        if s.startswith('*') or re.match(r'^\d+\)',s): continue
        cur['lines'].append((p,s))
res=[];stats=collections.Counter();flags=[]
for bi,b in enumerate(blocks):
    text=''
    for p,s in b['lines']:
        if re.search(r'[Ͱ-Ͽἀ-῿A-Za-z]-{1,3}$',text): text=re.sub(r'-+$','',text)+s
        else: text=(text+' '+s) if text else s
    text=re.sub(r'\*\)|\d\)','',text)
    text=re.sub(r'\s*[-—–]{2,}\s*|\s+[—–-]\s+',' — ',text)
    pages=sorted({p for p,_ in b['lines']}); pages=list(range(b['page'],pages[-1]+2))
    gtxt='\n'.join(open(f'/tmp/ku/gtxt/{p}.txt',encoding='utf8').read() for p in pages if p<=138)
    m=re.search(r'Translate\s+into\s+English',gtxt)
    if m: gtxt=gtxt[m.end():]
    m=re.search(r'Translate\s+into\s+Greek|Words to be',gtxt)
    if m: gtxt=gtxt[:m.start()]
    gl=[]
    for l in gtxt.split('\n'):
        ws=re.findall(r'[A-Za-z]+',l)
        if sum(w.lower() in ENG for w in ws)>=1 or l.strip().startswith('*') or re.match(r'^\s*\d+\)',l) or 'DELECTUS' in l: continue
        gl.append(l)
    gtxt='\n'.join(gl)
    gtxt=re.sub(r'[\u0370-\u03ff\u1f00-\u1fffA-Za-z]+',lambda m:m.group(0).translate(LM) if re.search(G,m.group(0)) else m.group(0),gtxt)
    gtxt=re.sub(r'(\w)[-‐]\s*\n\s*(\w)',r'\1\2',gtxt)
    gt=re.findall(r"[\u0370-\u03ff\u1f00-\u1fff]+",gtxt); gk=[strip(x) for x in gt]
    toks=re.findall(r"[Ͱ-Ͽἀ-῿A-Za-z]+(?:’)?|—|[.,;·:!?()]",text)
    wi=[j for j,x in enumerate(toks) if re.match(r'[Ͱ-Ͽἀ-῿A-Za-z]',x)]
    tk=[strip(toks[j].translate(LM)) for j in wi]
    sm=difflib.SequenceMatcher(None,tk,gk,autojunk=False)
    repl={}   # tess word index -> list of output words ; ins_before
    prev=[None]
    def R(g,t):
        r,how=restore(g,t,prev[0]); stats['g-'+how]+=1
        if how in('raw','tess~'): flags.append((bi+1,t,r,how))
        prev[0]=r; return r
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for d in range(i2-i1):
                t=toks[wi[i1+d]].rstrip('’')
                if re.search(G,t) and not re.search('[A-Za-z]',t) and known(t): repl[i1+d]=[t]; prev[0]=t; stats['ok']+=1
                else: repl[i1+d]=[R(gt[j1+d],t if re.search(G,t) else None)]
        elif tag=='replace' and i2-i1==j2-j1:
            for d in range(i2-i1):
                t=toks[wi[i1+d]].rstrip('’'); isg=bool(re.search(G,t)) and not re.search('[A-Za-z]',t)
                if isg and known(t): repl[i1+d]=[t]; stats['ok2']+=1
                else: repl[i1+d]=[R(gt[j1+d],t if isg else None)]
        elif tag in('replace','insert'):
            gws=[R(gt[j],None) for j in range(j1,j2)]
            if tag=='replace':
                repl[i1]=gws
                for d in range(i1+1,i2): repl[d]=[]
            else:
                if i1<len(wi): repl.setdefault(('ins',i1),[]).extend(gws)
                else: repl.setdefault(('ins',i1),[]).extend(gws)
            stats['gtext']+=len(gws)
        elif tag=='delete':
            for d in range(i1,i2):
                t=toks[wi[d]].rstrip('’'); isg=bool(re.search(G,t)) and not re.search('[A-Za-z]',t)
                repl[d]=[t] if isg and known(t) else []
                if not repl[d]: flags.append((bi+1,t,'',''+'del'))
    out=[]
    for j,t in enumerate(toks):
        if j in wi:
            k=wi.index(j)
            out.extend(repl.get(('ins',k),[]))
            ws=repl.get(k,[])
            if ws and t.endswith('’') and not ws[-1].endswith('’'): ws=ws[:-1]+[ws[-1]+'’']
            out.extend(ws)
        elif re.fullmatch(r'[.,;·:!?()—]',t): out.append(t)
    out.extend(repl.get(('ins',len(wi)),[]))
    s2=''
    for t in out: s2+=('' if (not s2 or re.match(r'[.,;·:!?)\]’]',t)) or s2.endswith(('(','[')) else ' ')+t
    s2=re.sub(r'\s*([,.;:])(?:\s*[,.;:΄])+',r'\1',s2); s2=re.sub(r'(?<=\s)[ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩα-ω](?=[\s,.])','',s2)
    s2=re.sub(r'\s{2,}',' ',s2).replace(' ,',',').replace('—,','—').replace(')','')
    parts=re.split(r'\s+—\s+|(?<=[.;!])\s+—?\s*(?=[ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩἈ-ἏἘ-ἝἨ-ἯἸ-ἿὈ-ὍὙ-ὟὨ-Ὧ])',s2)
    sents=[]
    for x in parts:
        x=x.strip(' —-’'); x=re.sub(r'^Ἢ(?=\s)','Ἡ',x); x=re.sub(r'^Ὃ(?=\s)','Ὁ',x)
        if x.strip(' .'): sents.append(x)
    res.append({'n':bi+1,'page':b['page'],'sents':sents})
json.dump(res,open('/tmp/ku/hyb.json','w'),ensure_ascii=False,indent=0)
open('/tmp/ku/hflags.txt','w').write('\n'.join('|'.join(map(str,x)) for x in flags))
print(len(res),sum(len(r['sents']) for r in res),stats)
