import csv,json,re,sys,subprocess,unicodedata as u,os
csv.field_size_limit(10**7)
G=set(json.load(open('/tmp/wvp/G.json')))
def p(s): return ''.join(c for c in u.normalize('NFD',s) if not u.combining(c)).lower().replace('ς','σ')
GR=re.compile(r'[Ͱ-Ͽἀ-῿]'); CY=re.compile(r'[Ѐ-ӿ]')
def rows(f):
    out=[]
    with open(f,encoding='utf-8') as fh:
        r=csv.reader(fh,delimiter='\t',quoting=csv.QUOTE_NONE)
        next(r,None)
        for x in r:
            if len(x)<12 or x[0]!='5' or not x[11].strip(): continue
            out.append(dict(wn=int(x[5]),b=int(x[2]),pa=int(x[3]),ln=int(x[4]),l=int(x[6]),t=int(x[7]),w=int(x[8]),h=int(x[9]),c=float(x[10]),s=x[11]))
    return out
def ov(a,b):
    x=max(0,min(a['l']+a['w'],b['l']+b['w'])-max(a['l'],b['l'])); y=max(0,min(a['t']+a['h'],b['t']+b['h'])-max(a['t'],b['t']))
    return x*y/max(1,min(a['w']*a['h'],b['w']*b['h']))
def page(n, ruok):
    g=rows(f'/tmp/wv/ocr2/{n}.g.tsv'); r=rows(f'/tmp/wv/ocr2/{n}.r.tsv')
    used=set()
    for w in g:
        core=re.sub(r'^[^\w]+|[^\w]+$','',w['s'])
        if not GR.search(w['s']) or w['wn']==1: continue
        if p(core) in G and len(core)>2: continue
        best=max(r,key=lambda x:ov(w,x),default=None)
        if best and ov(w,best)>0.5 and CY.search(best['s']) and not GR.search(best['s']):
            bc=re.sub(r'^[^\w]+|[^\w]+$','',best['s'])
            if ruok(bc) and best['c'] >= w['c']:
                if id(best) in used: w['s']=''; continue
                used.add(id(best)); w['s']=best['s']; w['sub']=1
    # rebuild lines
    lines=[]; key=None
    for w in g:
        k=(w['b'],w['pa'],w['ln'])
        if k!=key: lines.append([]); key=k
        if w['s']: lines[-1].append(w)
    return [(' '.join(x['s'] for x in L), L[0]['l'], min(x['t'] for x in L)) for L in lines if L]
