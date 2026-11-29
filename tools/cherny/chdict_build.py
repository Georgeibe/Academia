"""Build data/chdict.json: Cherny's Greek-Russian dictionary (modern spelling) keyed by site lemma.
Input: tools/cherny/cdict.json (from dict.py). Compound verbs listed under a prefix entry (κατα: -βαίνω ...) are expanded."""
import json,re,glob,unicodedata as ud
D=json.load(open('tools/cherny/cdict.json'))
G='Ͱ-Ͽἀ-῿'
def strip(s): return ''.join(c for c in ud.normalize('NFD',s) if not ud.combining(c)).lower().replace('ς','σ')
def clean(t):
    t=re.sub(r'\((?:[^()]*?)(?:синт\.|Эт\.)[^()]*\)','',t)
    t=re.sub(r'(?:;|,)?\s*(?:см\.\s*)?синт\.\s*\d+[^;.]*','',t)
    t=re.sub(r'(?<=[бвгдзклмнпрстфх])аго\b','ого',t); t=re.sub(r'(?<=[жшчщ])аго\b','его',t)
    for a,b in [('безраз','безрас'),('разсуд','рассуд'),('безсил','бессил'),('безстыд','бесстыд'),('чрез ','через '),('Р. Хр.','Р. Х.')]: t=t.replace(a,b)
    t=re.sub(r'\s+',' ',t).strip(' ,;'); t=re.sub(r'\s+([,.;])',r'\1',t)
    return t
ent={}  # stripped key -> list of (headword, text)
def show(hw,t):
    t=clean(t)
    if re.match(r'(ου|ης|ας|ος|εως|ων|ατος|ιδος|ους|ονος|ωνος|εκος|οπος|ακος|ορος|ηρος|ντος|α|ον|ές|ά|όν|εια|ὁ|ἡ|τό|ῆς|οῦ|ᾶς)[\s,]',t): return hw.replace('-','')+', '+t
    if re.match(r'\d\.',t): return hw+' '+t
    return t
def add(hw,txt):
    if txt.strip().startswith('или '): return
    ent.setdefault(strip(hw),[]).append((hw,show(hw,txt)))
VOW='αεηιουω'
def joins(pre,root):
    p,r=strip(pre),strip(root); out={p+r}
    if r[0] in VOW and p[-1] in 'αοι' and p not in('περι','προ'): out.add(p[:-1]+r)
    if p=='εκ' and r[0] in VOW: out.add('εξ'+r)
    if p in('συν','εν'):
        for a,b in [('π','μ'),('β','μ'),('φ','μ'),('μ','μ'),('ψ','μ'),('γ','γ'),('κ','γ'),('χ','γ'),('ξ','γ'),('λ','λ'),('ρ','ρ')]:
            if r[0]==a: out.add(p[:-1]+b+r)
        if p=='συν' and r[0] in 'σζ': out.add('συ'+r)
    if '̔' in ud.normalize('NFD',root)[:3]:   # rough breathing: ἀπό+ἵημι -> ἀφίημι
        for a,b in [('απ','αφ'),('επ','εφ'),('κατ','καθ'),('μετ','μεθ'),('υπ','υφ'),('αντ','ανθ')]:
            for o in list(out):
                if o.startswith(a) and o[len(a):len(a)+1]==r[0]: out.add(b+o[len(a):])
    return out
for hw,vals in D.items():
    for v in vals:
        subs=re.split(r'(?:^|\s)-(?=['+G+'])',v)
        if v.lstrip().startswith("-"):
            for s in subs[1:]:
                m=re.match('(['+G+']+)\\s*(.*)',s)
                if not m: continue
                for k in joins(hw,m.group(1)): ent.setdefault(k,[]).append((hw+m.group(1),show(hw+'-'+m.group(1),m.group(2))))
        else: add(hw,v)
site={}
for f in glob.glob('data/*.json'):
    d=json.load(open(f))
    for l in d.get('L',[]): site[l[0]]=1
out={}
for lem in site:
    c=ent.get(strip(lem))
    if not c: continue
    exact=[t for h,t in c if h==lem]
    texts=exact or [t for h,t in c]
    if len(texts)>3: continue
    out[lem]=' ‖ '.join(dict.fromkeys(t for t in texts if t))
out={k:v for k,v in out.items() if v}
# homonyms (see tools/apply_glosses.py): δέω² = bind; δέω = need (Cherny's δέομαι)
if 'δέω' in out and 'δέομαι' in out:
    out['δέω²']=out['δέω']; out['δέω']='δέομαι '+out['δέομαι']
json.dump(out,open('data/chdict.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(site),len(out))
