import csv,glob,re,json
found={}; H={}; LN={}
for f in sorted(glob.glob('/tmp/gw/g/*.tsv')):
    p=int(f[-7:-4]); rows=list(csv.DictReader(open(f),delimiter='\t',quoting=csv.QUOTE_NONE))
    ph=max((int(r['top'])+int(r['height']) for r in rows if r['level']=='1'),default=1)
    pw=max((int(r['width']) for r in rows if r['level']=='1'),default=1)
    lines={}
    for r in rows:
        if r['level']=='5' and r['text'].strip():
            lines.setdefault((r['block_num'],r['par_num'],r['line_num']),[]).append(r)
    for k,ws in lines.items():
        t=[w['text'] for w in ws]
        s=' '.join(t[:3])
        y=int(ws[0]['top'])/ph
        LN.setdefault(p,[]).append((y,s,int(ws[0]['left'])/pw))
        if y<0.08:
            m=re.search(r'[§8$S]\s?(\d{1,3})\.',s)
            if m: H[p]=int(m.group(1))
            continue
        m=re.match(r'^(?:§|8|\$|S|§§)\s?(\d{1,3})[.,](?:\s|$)',s)
        if m and int(ws[0]['left'])<pw*0.25:
            n=int(m.group(1)); found.setdefault(n,[]).append((p,round(max(y-0.01,0),3)))
# monotone selection
def ok(n,p):
    lo=max([H[q] for q in H if q<=p and q>=p-3],default=None); hi=min([H[q] for q in H if q>=p and q<=p+3],default=None)
    if lo is None and hi is None: return False
    return (lo is None or n>=lo-1) and (hi is None or n<=hi+1)
C=sorted((n,p,y) for n,v in found.items() for p,y in v if ok(n,p))
# LIS: strictly increasing n, non-decreasing (p,y)
best=[1]*len(C); par=[-1]*len(C)
for i in range(len(C)):
    for j in range(i):
        if C[j][0]<C[i][0] and (C[j][1],C[j][2])<=(C[i][1],C[i][2]) and C[i][0]-C[j][0]<=40 and best[j]+1>best[i]: best[i]=best[j]+1; par[i]=j
i=max(range(len(C)),key=lambda k:best[k]); ch=[]
while i>=0: ch.append(C[i]); i=par[i]
secs={n:(p,y) for n,p,y in ch}
print('cand',len(C),'chain',len(secs))
# fill gaps from headers
mx=max(secs); miss=[]
for n in range(1,mx+1):
    if n in secs: continue
    prev=max([k for k in secs if k<n],default=None); nxt=min([k for k in secs if k>n],default=None)
    if prev and nxt:
        hit=None
        for p in range(secs[prev][0],secs[nxt][0]+1):
            for y,t,x in LN.get(p,[]):
                if (p,y)<=secs[prev] or (p,y)>=secs[nxt]: continue
                if re.match(r'^(?:[§8$S]\s?)?'+str(n)+r'[.,](\s|$)',t) and x<0.3: hit=(p,round(max(y-0.01,0),3)); break
            if hit: break
        if hit: secs[n]=hit; miss.append((n,'t')); continue
    pages=[p for p,h in H.items() if h==n]
    if pages: secs[n]=(min(pages),0.0); miss.append((n,'h'))
    elif prev: secs[n]=(secs[prev][0],secs[prev][1]); miss.append((n,'p'))
secs=dict(sorted(secs.items()))
# sanity: non-decreasing pages
bad=[n for n in secs if n>1 and n-1 in secs and secs[n][0]<secs[n-1][0]]
print(len(secs),mx,len(miss),[x for x in miss if x[1]=='p'],bad[:20]); json.dump(miss,open('/tmp/gw/w/miss.json','w'))
print({k:secs[k] for k in (1,26,87,109,129,141,159,160,161,191,200,226,247,277,288,300) if k in secs})
json.dump({'s':{str(k):list(v) for k,v in secs.items()}},open('/tmp/gw/w/gmap.json','w'))
