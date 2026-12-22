#!/usr/bin/env python3
"""Where the Greek section begins in an old Russian translation: words aligned with the site's own Russian version (ru2).
For dialogues whose speeches carry no speaker names (Parmenides: narrated), where speaker_check.py sees nothing.
usage: tr_align.py TEXT [CUTS.json]   prints, per section, the shift in words, the proposed cut ‖ and the start of the section in ru2.
Changes no data: the proposals are read first; applied moves are logged in tools/tr_section_moves.tsv."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(R, 'data', sys.argv[1] + '.json'), encoding='utf8')); T = d['tr']; ks = list(T['ru2'])
def toks(D):
    t=[];b={}
    for k in ks:
        b[k]=len(t); t+=[(m.group(0)) for m in re.finditer(r'\S+',D[k])]
    return t,b
KT,KB=toks(T['ru']); NT,NB=toks(T['ru2'])
import unicodedata as U
SYN={'одно':'един','одни':'един','одну':'един','одного':'един','сред':'сере','инаг':'друг','ино':'друг','иное':'друг','сущн':'быти','образ':'очер'}
def st(w):
    w=U.normalize('NFD',w.lower()); w=''.join(c for c in w if c.isalpha()).replace('ё','е')
    s=w[:4]; return SYN.get(w,SYN.get(s,s))
a=[st(w) for w in KT]; b=[st(w) for w in NT]
import collections; cf=collections.Counter(a)+collections.Counter(b)
import math
n,m=len(a),len(b); INF=-1e9
BAND=400
val=lambda s:0 if len(s)<2 else min(3.0,6.0/ (1+math.log(1+cf[s])))
prev=[0.0]*(m+1); back=[]
for i in range(1,n+1):
    c=int(i*m/n); lo=max(1,c-BAND); hi=min(m,c+BAND); cur=[INF]*(m+1); bk=bytearray(hi-lo+1)
    if lo==1: cur[0]=0
    v=val(a[i-1]); s=a[i-1]
    for j in range(lo,hi+1):
        x=prev[j]; t=1
        y=cur[j-1]
        if y>x: x=y;t=2
        if v and b[j-1]==s:
            z=prev[j-1]+v
            if z>x: x=z;t=3
        cur[j]=x; bk[j-lo]=t
    back.append((lo,bk)); prev=cur
i,j=n,m; M=[]
while i>0 and j>0:
    lo,bk=back[i-1]
    if j<lo or j-lo>=len(bk): 
        i-=1; continue
    t=bk[j-lo]
    if t==3: M.append((j-1,i-1)); i-=1;j-=1
    elif t==1: i-=1
    else: j-=1
M.reverse(); print(len(M),n,m,file=sys.stderr)
import bisect
xs=[p[0] for p in M]
def mp(j):
    q=bisect.bisect_left(xs,j); lo=M[max(0,q-1)]; hi=M[min(len(M)-1,q)]
    if hi[0]==lo[0]: return hi[1]
    return lo[1]+(hi[1]-lo[1])*(j-lo[0])/(hi[0]-lo[0])
out=[]
for k in ks[1:]:
    e=mp(NB[k]); best=None
    for p in range(max(1,int(e)-9),min(n,int(e)+10)):
        w=KT[p-1]; pen=0 if KT[p]=='—' or re.search(r'[.?!»]$',w) else 1.2 if re.search(r'[;:]$',w) else 2 if w[-1:]==',' or w=='—' else 6
        # same kind of opening as the new translation
        nw=NT[NB[k]]; pn=NT[NB[k]-1]
        if (nw=='—')!=(KT[p]=='—'): pen+=1.5
        if re.search(r'[.?!]$',pn) != re.search(r'[.?!]$',w) and bool(re.search(r'[.?!]$',pn))!=bool(re.search(r'[.?!]$',w)): pen+=1.5
        s=abs(p-e)+pen*1.5
        if best is None or s<best[0]: best=(s,p)
    out.append((k,KB[k],best[1],e))
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'))
mv=[o for o in out if abs(o[2]-o[1])>0]
print(len(mv),sum(abs(o[2]-o[1])>5 for o in mv),sum(abs(o[2]-o[1])>15 for o in mv))
for k,o_,p,e in out:
    j=NB[k]; print(k,p-o_,'|',' '.join(KT[p-7:p]),'‖',' '.join(KT[p:p+7]),'\n      N',' '.join(NT[j-6:j]),'‖',' '.join(NT[j:j+6]))
