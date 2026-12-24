"""Adjective tables. usage: build.py            all adjectives → /tmp/adj/adj.json, disagreements with frequent forms of the corpus → /tmp/adj/bad.json
       build.py --only LEMMA…   these tables anew from gen.py / manual.py into data/adjs.json; a cell is 'a' (found) if a card of the site or the corpus has the form there, else 'g' (grey)
       build.py --check         every table of manual.py stands in data/adjs.json as it is written there (tables changed by tools/table_fixes.tsv or decided in tools/nominal_tables.tsv excepted)"""
import sys,json,collections,glob,os,re,unicodedata as U
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H)); sys.path.insert(0,H); from gen import *
def g2a(w): return nfc(U.normalize('NFD',w).replace(GRV,ACU))
CN=['nominative','genitive','dative','accusative','vocative']
def site():
    """lemma → cell → forms, from the cards of the site (positive degree)"""
    out=collections.defaultdict(lambda:collections.defaultdict(set))
    for f in glob.glob(os.path.join(R,'data','*.json')):
        d=json.load(open(f,encoding='utf8'))
        if not (isinstance(d,dict) and 'W' in d and 'pages' in d): continue
        for w in d['W']:
            if w[1] is None or w[2] is None: continue
            m=re.search(r'(nominative|genitive|dative|accusative|vocative) (singular|plural) (masculine|feminine|neuter)$',d['P'][w[2]][0])
            if m: out[nfc(d['L'][w[1]][0])][m[3][0]+'ngdav'[CN.index(m[1])]+m[2][0]].add(re.sub('(?<=σι)ν$','',g2a(w[0])))
    return out
def table(r,at):
    F=[];S=[]
    for g in 'mfn':
        F.append('|'.join(w or '' for w in r[g]))
        S.append(''.join('-' if not w else 'a' if any(v in at.get(g+'ngdav'[i%5]+'sp'[i//5],()) for v in w.split('/')) else 'g' for i,w in enumerate(r[g])))
    return F+S+[0]
def main():
    p=os.path.join(R,'data','adjs.json')
    if '--check' in sys.argv:
        D=json.load(open(p,encoding='utf8')); fx={l.split('\t')[1] for f in ('table_fixes.tsv','nominal_tables.tsv') for l in open(os.path.join(R,'tools',f),encoding='utf8') if l.startswith('adjs\t')}
        bad=[l for l,r in MAN.items() if l in D and l not in fx and isinstance(D[l],list) and D[l][:3]!=['|'.join(w or '' for w in r[g]) for g in 'mfn']]
        for l in bad: print('data/adjs.json differs from manual.py:',l)
        print(f'{len(MAN)} tables of manual.py checked; FAIL: {len(bad)}'); return 1 if bad else 0
    if '--only' in sys.argv:
        D=json.load(open(p,encoding='utf8')); at=site(); L={h[0]:h[1] for h in json.load(open(os.path.join(R,'data','lexicon.json'),encoding='utf8'))['h']}
        for l in sys.argv[sys.argv.index('--only')+1:]:
            r=generate(l,L[l])
            if not r: sys.exit(f'no paradigm for {l}')
            D[l]=table(r,at[l]); print(l,D[l])
        json.dump(D,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); return 0
    A=json.load(open('/tmp/adj/attested.json'))
    def att(lem):
        out=collections.defaultdict(collections.Counter)
        for k,c in A.get(lem,{}).items():
            cell,f=k.split('|')
            if '’' in f or "'" in f: continue
            f=g2a(f)
            if nacc(f)!=1: continue
            out[cell][f]+=c
        return out
    res={};stat=collections.Counter();bad=[]
    for h in json.load(open(os.path.join(R,'data','lexicon.json'),encoding='utf8'))['h']:
        if h[2]!='adjective': continue
        lem,disp=h[0],h[1]
        r=generate(lem,disp)
        at=att(lem)
        if not r: stat['nogen']+=1; continue
        out={};st={}
        for g in 'mfn':
            F=[];S=''
            for i in range(10):
                c=g+'ngdav'[i%5]+'sp'[i//5]
                w=r[g][i]
                if not w: F.append(''); S+='-'; continue
                F.append(w)
                ok=at.get(c,{}).get(w,0)>0 or any(at.get(x+c[1:],{}).get(w,0)>0 for x in 'mfn')
                S+='a' if ok else 'g'
                if at.get(c) and not ok:
                    top,n=at[c].most_common(1)[0]
                    if n>=3 and strip(top)!=strip(w) or (n>=3 and top!=w): bad.append((lem,c,w,top,n))
            out[g]='|'.join(F); st[g]=S
        res[lem]={'f':out,'s':st,'two':r['f']==r['m']}
        stat['gen']+=1
    print(stat,len(bad))
    json.dump(res,open('/tmp/adj/adj.json','w'),ensure_ascii=False)
    json.dump(bad,open('/tmp/adj/bad.json','w'),ensure_ascii=False)
if __name__=='__main__': sys.exit(main())
